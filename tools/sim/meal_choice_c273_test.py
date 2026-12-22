"""(c273) The next serving is chosen from the acting player's own pack through ordinary controls."""
import sys
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.models import Passive, PowerTier
from engine import inventory as inv, world_perks
from ui import console

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
messages = simlib.quiet_console()
PLACE = "guild_house"


def food(uid, origin, n=1, good="hearty_meal", title=""):
    return inv.make_good(good, n).model_copy(update={"uid": uid, "origin": origin, "title": title})


def fixture(game, *, meat=False, reverse=False, frugal=False):
    ws = game.scene
    ws.enter(PLACE)
    simlib.notes_seen(ws)
    player = ws.player_of(ws.acting)
    c = player.character
    c.passives = [Passive(id="gift", mechanic="symbiosis", value=1, name="Symbiosis", description="gift", tier=PowerTier.LIGHT)]
    if frugal:
        c.passives.append(Passive(id="save", mechanic="frugal_hands", value=100, name="Frugal Hands", description="save", tier=PowerTier.LIGHT))
    a = food("prey_1", "prey_animal", 2)
    b = food("brute_2", "brute_beast", 1, "boar_meat" if meat else "hearty_meal")
    c.inventory = [b, a] if reverse else [a, b]
    game.store.save_player(player)
    return ws


def typed(game):
    ws = fixture(game)
    stub.plan = [{"kind": "use", "item": "hearty meal"}]
    assert ws.turn("I eat the boar meal.") is True
    p = game.reopen(opening=False).store.load_player()
    assert p.character.gift.get("mechanics") == world_perks.gift_for("brute_beast"), "typed choice spent the first prey meal"
    assert [(i.uid, i.quantity) for i in p.character.inventory] == [("prey_1", 2)]


def panel(game):
    ws = fixture(game)
    who = ws.acting
    view, terminal = console.inventory_snapshot(ws.player_of(who).character, [])
    a, b = view["items"]
    assert a["name"] == "hearty meal (prey animal)" and b["name"] == "hearty meal (brute beast)"
    assert "Symbiosis: thunderous until you sleep" in b["detail"] and "Symbiosis: sure footed until you sleep" in a["detail"]
    assert b["detail"] in terminal or "Symbiosis: thunderous until you sleep" in terminal
    assert view["actor"] == who and b["uid"] == "brute_2"
    assert ws.play(f"#useitem @lot {who} {b['uid']}") is True
    p = game.reopen(opening=False).store.load_player(who)
    assert p.character.gift.get("family") == "brute_beast" and [(i.uid, i.quantity) for i in p.character.inventory] == [("prey_1", 2)]


def compound(game):
    ws = fixture(game, meat=True)
    stub.plan = [{"kind": "craft", "item": "hearty meal"}, {"kind": "use", "item": "hearty meal"}]
    assert ws.turn("I cook the boar, then eat the boar meal.") is True
    p = game.reopen(opening=False).store.load_player()
    assert p.character.gift.get("family") == "brute_beast" and [(i.uid,i.quantity) for i in p.character.inventory] == [("prey_1", 2)]


def selectors(game):
    ws = fixture(game)
    from llm.contracts import ActionIntent
    pack = ws.player_of(ws.acting).character.inventory
    pack[0].title = "Orchard"
    pack[1].title = "Ember"
    for text, read, uid in (
            ("I eat the giant boar meal.", "meal", "brute_2"),
            ("I eat the deer meal.", "hearty meal", "prey_1"),
            ("Eat the brute beast meal called Ember.", "hearty meal", "brute_2"),
            ("Eat the prey animal meal called Ember.", "hearty meal", None),
            ("I eat the hearty meal.", "boar meal", None),
            ("Eat the wolf meal.", "meal", None), ("Eat the wyvern meal.", "meal", None),
            ("Eat the one from the elk I hunted.", "meal", "prey_1"),
            ("I don't eat the boar meal.", "meal", None),
            ('She says "eat the boar meal".', "meal", None),
            ("If Rowan returns, I eat the boar meal.", "meal", None),
            ("I eat a hearty meal.", "meal", None)):
        action = ActionIntent(kind="use", item=read)
        it = ws.lot_for_action(pack, action, text).item
        assert (it.uid if it else None) == uid, text
    for title, request in (("Fire and Ash", "I eat Fire and Ash."), ("First Light", "I eat hearty meal (brute beast), First Light.")):
        pack[1].title = title
        action = ActionIntent(kind="use", item="hearty meal")
        assert ws.lot_for_action(pack, action, request).item is pack[1], request
    look, eat = ActionIntent(kind="look"), ActionIntent(kind="use", item="hearty meal")
    ws.plan_now = [look, eat]
    ws.line_text = "I inspect the boar meal, then eat a hearty meal."
    assert ws.lot_for_action(pack, eat, ws.line_text).choices
    ws.line_text = "I inspect a hearty meal, then eat the boar meal."
    assert ws.lot_for_action(pack, eat, ws.line_text).item.uid == "brute_2"
    a, b = (ActionIntent(kind="use", item="hearty meal") for _ in range(2))
    ws.plan_now = [a, b]
    ws.line_text = "I eat the boar meal, then eat the deer meal."
    assert [ws.lot_for_action(pack, p, "").item.uid for p in (a, b)] == ["brute_2", "prey_1"]
    talk = ActionIntent(kind="talk")
    ws.plan_now = [talk, eat]
    ws.line_text = 'I say "good morning", then eat the boar meal.'
    assert ws.lot_for_action(pack, eat, ws.line_text).item.uid == "brute_2"
    ws.plan_now = [look, eat, ActionIntent(kind="wait")]
    ws.line_text = 'I inspect the inscription "breathe, then eat the boar meal, then wait".'
    assert ws.lot_for_action(pack, eat, ws.line_text).item is None
    for quote in [("‘", "’"), ("'", "'")]:
        ws.line_text = f"I inspect the inscription {quote[0]}don't move, then eat the boar meal, then wait{quote[1]}."
        assert ws.lot_for_action(pack, eat, ws.line_text).item is None
    assert not ws.names_aid_recipient("I feed the wolf meal.", "wolf")
    assert ws.names_aid_recipient("I feed the wolf meal to the unconscious wolf.", "wolf")


def unresolved(game):
    ws = fixture(game, meat=True)
    stub.plan = [{"kind": "craft", "item": "hearty meal"}, {"kind": "use", "item": "hearty meal"}]
    start = len(messages)
    ws.play("I cook the boar, then consider eating the meal.")
    line = "You hold off for now."  # (f930) a contemplated deed is held back by the player's words, pick 5
    assert messages[start:].count(("note", line)) == 1, messages[start:]
    refusal, = [r for op in ws.line_ops for r in op.rows if r["kind"] == "refused"]
    assert refusal["of"] == ws.acting and line.rstrip(".") == refusal["why"] and "NOT DONE" in refusal["say"]
    ws = game.reopen(opening=False)
    c = ws.player_of(ws.acting).character
    assert sorted((it.origin, it.quantity) for it in c.inventory) == [("brute_beast", 1), ("prey_animal", 2)] and not c.gift
    stub.plan = [{"kind": "use", "item": "hearty meal"}]
    ws.play("Eat the boar meal.")
    assert [(it.uid, it.quantity) for it in game.reopen(opening=False).store.load_player().character.inventory] == [("prey_1", 2)]


def stale_and_frugal(game):
    ws = fixture(game, frugal=True)
    p = ws.player_of(ws.acting)
    unusual = "Brute_ II/か%"
    p.character.inventory[1].uid = unusual
    p.character.inventory[1].quantity = 2
    p.character.inventory.reverse()
    game.store.save_player(p)
    click = "#useitem @lot {} " + quote(unusual, safe="")
    for wrong in ("absent", "playerx"):
        ws.play(click.format(wrong))
        assert not game.store.load_player().character.gift
    ws.play(click.format(ws.acting))
    c = game.reopen(opening=False).store.load_player().character
    assert c.gift["family"] == "brute_beast" and [(i.uid, i.quantity) for i in c.inventory] == [(unusual, 2), ("prey_1", 2)]
    ws = game.scene
    p = ws.player_of(ws.acting)
    p.character.inventory = [p.character.inventory[-1]]
    game.store.save_player(p)
    ws.play(click.format(ws.acting))
    assert [(it.uid, it.quantity) for it in game.store.load_player().character.inventory] == [("prey_1", 2)]
    guest = simlib.copy_for_guest(p, "rowan")
    guest.character.gift = {}
    guest.character.inventory = [food(unusual, "brute_beast")]
    game.store.save_player(guest, "rowan")
    seat = game.session.scene(game.catalog, game.store.load_player("rowan"), out=console.channel())
    seat.play(click.format(ws.acting))
    assert not game.store.load_player("rowan").character.gift
    seat.play(click.format("rowan"))
    assert game.store.load_player("rowan").character.gift["family"] == "brute_beast"


def preview_and_receipt(game):
    ws = fixture(game)
    p = ws.player_of(ws.acting)
    p.character.inventory.extend([food("raw", "prey_animal", good="venison"), food("plain", "")])
    assert ws.sold_together(p.character.inventory[0], p.character.inventory[1])
    view, _ = console.inventory_snapshot(p.character, [])
    assert view["items"][2]["name"] == "venison (prey animal)" and view["items"][3]["name"] == "hearty meal"
    assert all("Symbiosis" not in row["detail"] for row in view["items"][2:])
    before = p.character.model_dump()
    p.character.passives = []
    plain, _ = console.inventory_snapshot(p.character, [])
    assert all("Symbiosis" not in row["detail"] for row in plain["items"])
    p.character.passives = type(p.character).model_validate(before).passives
    p.character.inventory[1].quantity = 2
    game.store.save_player(p)
    stub.plan = [{"kind": "use", "item": "hearty meal"}]
    with patch.object(ws, "narrate", wraps=ws.narrate) as narration:
        ws.play("I eat the boar meal.")
    fact, = [o.result_facts for o in ws.line_ops if (o.result_facts or {}).get("consumer")]
    assert fact["source_item"] == "brute_2" and fact["item"] not in {"prey_1", "brute_2"} and fact["consumed"]
    assert fact["consumer"] == ws.acting and fact["gift"]["family"] == "brute_beast"
    event = next(call.args[0] for call in narration.call_args_list if "thunderous" in call.args[0])
    assert "brute beast" in event and "restoring stamina" not in event, event


def food_identity(game):
    ws = fixture(game)
    p = ws.player_of(ws.acting)
    p.character.inventory.insert(0, food("raw", "prey_animal", good="venison"))
    p.character.inventory.append(inv.make_good("healing_draught"))
    game.store.save_player(p)
    stub.plan = [{"kind": "use", "item": "healing draught"}]
    ws.play("I eat the boar meal.")
    assert not p.character.gift and any(it.good == "healing_draught" for it in p.character.inventory)
    stub.plan = [{"kind": "use", "item": "boar meal", "target": "stray_dog"}]
    ws.play("I feed the boar meal to a stray dog.")
    assert not p.character.gift and any(it.uid == "brute_2" for it in p.character.inventory)
    stub.plan = [{"kind": "use", "item": "venison meal"}]
    ws.play("I eat my venison meal.")
    assert p.character.gift["family"] == "prey_animal" and any(it.uid == "raw" for it in p.character.inventory)
    for good in ("venison", "boar_meat"):
        p.character.inventory = [inv.make_good(good)]
        p.character.gift = {}
        game.store.save_player(p)
        stub.plan = [{"kind": "use", "item": inv.GOODS[good].name}]
        ws.play(f"I eat {inv.GOODS[good].name}.")
        assert not game.store.load_player().character.inventory and not p.character.gift, good


def recipients(game):
    ws = fixture(game)
    p = ws.player_of(ws.acting)
    hire = {"id": "h1", "name": "Odly Garth", "role": "fighter", "level": 2, "permanent": True, "rank": "F",
            "bond": 12, "pronoun": "she", "hp_frac": 0.4, "hp_at": 0, "memories": [], "said": [], "talk": [], "blurb": "a sellsword"}
    p.party, p.party_mode = [hire], "with"
    game.store.save_player(p)
    stub.plan = [{"kind": "use", "item": "hearty meal", "target": "hire:h1"}]
    ws.play("I feed Odly the boar meal.")
    ws = game.reopen(opening=False)
    p = ws.player_of(ws.acting)
    assert not p.character.gift and p.party[0]["hp_frac"] > 0.4 and all(it.uid != "brute_2" for it in p.character.inventory)
    ws.enter(PLACE)
    npc = next(n for n in ws.present if n.id)
    simlib.view(npc).name_known = True
    game.store.save_npc(npc)
    p.character.inventory.append(food("brute_npc", "brute_beast"))
    game.store.save_player(p)
    stub.plan = [{"kind": "use", "item": "hearty meal", "target": npc.id}]
    ws.play(f"I use the boar meal on {npc.name.split()[0]}.")
    ws = game.reopen(opening=False)
    assert not ws.player_of(ws.acting).character.gift
    assert [(i.uid, i.quantity) for i in ws.player_of(ws.acting).character.inventory] == [("prey_1", 2)]
    assert any(it.uid == "brute_npc" and it.origin == "brute_beast" for it in ws.store.load_npc(npc.id).possessions)


def combat_button(game):
    import random
    from engine import combat
    from scenes import combat_scene
    from services.fight import FightSpec
    ws = fixture(game)
    p = ws.player_of(ws.acting)
    p.character.inventory.extend([inv.make_good("healing_draught").model_copy(update={"uid": uid}) for uid in ("first", "second")])
    game.store.save_player(p)
    wolf = ws.world.bestiary["wolf"]
    foe = combat.fighter_from_creature(wolf, 1, "normal", "enemy", "wolf", "near")
    fight, _ = combat_scene.service_of(ws, random.Random(4)).begin(FightSpec(creature=wolf, enemies=[foe]))
    ws.combat = combat_scene.CombatScene(ws, fight, wolf.name)
    ws.play(f"#useitem @lot {ws.acting} brute_2")
    assert not p.character.gift and fight.player.counters.get("items_used", 0) == 0
    ws.play(f"#useitem @lot {ws.acting} second")
    assert [it.uid for it in p.character.inventory if it.good == "healing_draught"] == ["first"]
    assert fight.player.counters.get("items_used") == 1


def stale_typed(game):
    a = fixture(game)
    b = game.session.scene(game.catalog, game.store.load_player(), out=console.channel())
    stub.plan = [{"kind": "use", "item": "hearty meal"}]
    a.play("Eat the boar meal.")
    p = game.store.load_player()
    p.character.gift = {}
    p.character.coins += 17
    game.store.save_player(p)
    stub.plan = [{"kind": "look"}, {"kind": "use", "item": "hearty meal"}]
    b.play("I look around, then eat the boar meal.")
    fresh = game.reopen(opening=False).store.load_player().character
    assert not fresh.gift and fresh.coins == p.character.coins and all(it.uid != "brute_2" for it in fresh.inventory)


def two_cooks(game):
    ws = fixture(game)
    p = ws.player_of(ws.acting)
    p.character.inventory = [food("wolf", "pack_hunter", good="wolf_meat"), food("boar", "brute_beast", good="boar_meat")]
    game.store.save_player(p)
    stub.plan = [{"kind": "craft", "item": "hearty meal"}]
    start = len(messages)
    ws.play("I cook a hearty meal.")
    ws.play("I cook a hearty meal.")
    assert ("ledger", "Made: 1 hearty meal (brute beast).") in messages[start:]
    ws = game.reopen(opening=False)
    p = ws.player_of(ws.acting)
    wolf, boar = p.character.inventory
    assert [(it.good, it.origin) for it in (wolf, boar)] == [("hearty_meal", "pack_hunter"), ("hearty_meal", "brute_beast")]
    stub.plan = [{"kind": "use", "item": "hearty meal"}]
    ws.play("I eat the giant boar meal.")
    ws = game.reopen(opening=False)
    c = ws.player_of(ws.acting).character
    assert c.gift["family"] == "brute_beast" and [(it.uid, it.origin) for it in c.inventory] == [(wolf.uid, "pack_hunter")]
    ws.play(f"#useitem @lot {ws.acting} {wolf.uid}")
    c = game.reopen(opening=False).store.load_player().character
    assert c.gift["mechanics"] == world_perks.gift_for("pack_hunter") and not c.inventory


CASES = (typed, panel, compound, selectors, unresolved, stale_and_frugal, preview_and_receipt, food_identity, two_cooks,
         recipients, combat_button, stale_typed)
for case in CASES:
    if len(sys.argv) > 1 and case.__name__ not in sys.argv[1:]:
        continue
    game = simlib.campaign(f"meal_choice_{case.__name__}_c273", seed=7, location=PLACE)
    try:
        case(game)
        print("ok", case.__name__)
    finally:
        stub.plan = None
        game.close()
print("ALL PASS")
