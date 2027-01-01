"""(c273) Ordinary typed actions spend the named lot, including after a confirmation or a reopen."""
import sys
from contextlib import closing
from functools import partial
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.models import Passive, PowerTier
from engine import inventory as inv, items, objects, quests
from llm.contracts import ActionIntent

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
page = simlib.quiet_console()
PLACE = "tilted_plough"


def lot(uid, family="", count=1, good="hearty_meal", **attributes):
    return inv.make_good(good, count).model_copy(update={"uid": uid, "origin": family, **attributes})


def families(count=1):
    return [lot("prey", "prey_animal", 2), lot("brute", "brute_beast", count)]


def stage(game, pack, stash=()):
    scene = game.scene
    scene.enter(PLACE)
    simlib.notes_seen(scene)
    actor = scene.player_of(scene.acting)
    actor.character.inventory = pack
    actor.stash = list(stash)
    game.store.save_player(actor, scene.acting)
    return scene


def play(scene, words, kind, item, *, count=1, target="", earlier=(), later=()):
    stub.plan = [*earlier, dict(kind=kind, item=item, target=target, count=count), *later]
    scene.play(words)
    assert not scene.last_crash, (words, scene.last_failure)


def saved(game):
    scene = game.reopen(opening=False)
    player = scene.player_of(scene.acting)
    return player, inv.ground_items(game.store.load_place(PLACE), scene.minutes)


def stock(items_):
    return [(it.uid, it.origin, it.quantity) for it in items_]


def one_serving(game, words, good):
    scene = stage(game, [lot("one", good=good, count=2)])
    play(scene, words, "use", inv.GOODS[good].name)
    committed = [op.result_facts for op in scene.line_ops if (op.result_facts or {}).get("consumed")]
    player, ground = saved(game)
    assert stock(player.character.inventory) == [("one", "", 1)] and not ground, (words, stock(player.character.inventory))
    assert len(committed) == 1 and committed[0]["good"] == good and committed[0]["consumer"] == scene.acting, committed


def cooked_pronoun(game):
    scene = stage(game, [lot("meat", "brute_beast", good="boar_meat")])
    play(scene, "I cook a hearty meal and eat it", "use", "hearty meal", earlier=[dict(kind="craft", item="hearty meal")])
    player, ground = saved(game)
    assert not player.character.inventory and not ground, stock(player.character.inventory)


def no_food(game, gear):
    initial = [items.make_raw(next(iter(items.MATERIALS))), inv.make_good("healing_draught")] if gear else []
    scene = stage(game, initial)
    start = len(page)
    play(scene, "I eat.", "use", "food")
    player, ground = saved(game)
    assert stock(player.character.inventory) == stock(initial) and not ground
    assert ("note", "You have nothing like that you can use.") in page[start:], page[start:]


def material_action(game, kind):
    goods = families(2)
    scene = stage(game, [] if kind == "retrieve" else goods, goods if kind == "retrieve" else ())
    line = {"store": "I store the boar meal.", "retrieve": "I retrieve the brute beast one.",
            "drop": "I drop the boar meal."}[kind]
    play(scene, line, kind, "hearty meal")
    player, ground = saved(game)
    pack = player.character.inventory
    source, destination = {"store": (pack, player.stash), "retrieve": (player.stash, pack),
                           "drop": (pack, ground)}[kind]
    assert stock(source) == [("prey", "prey_animal", 2), ("brute", "brute_beast", 1)], (line, stock(source))
    assert len(destination) == 1 and destination[0].origin == "brute_beast" and destination[0].quantity == 1
    assert destination[0].uid not in {"prey", "brute"}
    assert (kind == "drop" or not ground) and (kind != "drop" or not player.stash)


def later_rope(game, wrong_read=False, earlier=False, plural=False):
    scene = stage(game, [lot("rope", good="rope")])
    noun = "my ropes" if plural else "the rope"
    look = [dict(kind="look", item="rope")]
    if earlier:
        play(scene, f"I examine {noun}, then I drop the lamp.", "drop", "rope", earlier=look)
    else:
        play(scene, f"I drop the lamp, then examine {noun}.", "drop", "rope" if wrong_read else "", later=look)
    player, ground = saved(game)
    assert stock(player.character.inventory) == [("rope", "", 1)] and not ground, (stock(player.character.inventory), stock(ground))


def titled_gear(game):
    scene = stage(game, [lot("brown", good="torch", title="Candlewick"),
                         lot("black", good="torch", title="Rain and Fire")])
    play(scene, 'I drop the torch called "Rain and Fire".', "drop", "torch")
    actor, ground = saved(game)
    assert [i.uid for i in actor.character.inventory] == ["brown"] and [i.uid for i in ground] == ["black"]
    assert ground[0].title == "Rain and Fire"


def titled_codex(game):
    import random
    from engine import spells
    books = []
    for uid, title, element in (("first", "Ash", "fire"), ("second", "Rime", "cold")):
        book = spells.make_codex(1, random.Random(1), element)
        book.uid, book.title = uid, title
        book.spell["name"] = title
        books.append(book)
    scene = stage(game, books)
    scene.play("I read the codex called Rime.")
    actor, ground = saved(game)
    assert [it.uid for it in actor.character.inventory] == ["first"] and not ground, stock(actor.character.inventory)
    assert any(a.named and a.name == "Rime" for a in actor.character.actives)


def recipient_title(game):
    scene = stage(game, families())
    npc = next(n for n in scene.present if n.role == "innkeeper")
    first = npc.name.split()[0]
    simlib.view(npc).name_known = True
    scene.store.save_npc(npc)
    actor = scene.player_of(scene.acting)
    actor.character.inventory[1].title = first
    scene.store.save_player(actor)
    stub.gift_addressee = first
    start = len(page)
    play(scene, f"I give a hearty meal to {first}.", "give", "hearty meal", target=npc.id)
    actor, ground = saved(game)
    assert stock(actor.character.inventory) == stock(families()) and not ground and not game.store.load_npc(npc.id).possessions
    assert any(k == "note" and v.startswith("Which one: ") and first in v for k, v in page[start:]), page[start:]


def refusal_handoff(game):
    scene = stage(game, families())
    start = len(page)
    with patch.object(stub, "a_Narration", wraps=stub.a_Narration) as told:
        play(scene, "I eat the hearty meal, then look around.", "use", "hearty meal", later=[dict(kind="look")])
    rows = [r for op in scene.line_ops for r in op.rows if r["kind"] == "refused"]
    assert len(rows) == 1, "two distinct lots require a refusal"
    refused = rows[0]
    assert refused["why"].startswith("Which one: ") and page[start:].count(("note", refused["why"])) == 1
    assert "NOT DONE" in refused["say"] and "hearty meal (" not in refused["say"] and "?." not in refused["say"], refused
    assert not told.call_args_list, "(f1235) the question ends the line: the look after it is not done, and nothing is told"
    scene = stage(game, families())
    with patch.object(stub, "a_Narration", wraps=stub.a_Narration) as told:
        play(scene, "I look around, then eat the hearty meal.", "use", "hearty meal", earlier=[dict(kind="look")])
    prompt = "\n".join(call.args[0] for call in told.call_args_list)
    refused, = [r for op in scene.line_ops for r in op.rows if r["kind"] == "refused"]
    assert refused["say"] in prompt and "hearty meal (" not in prompt, (refused, prompt)


def wrong_contract_recipient(game, absent=False, hire=False):
    scene = stage(game, families())
    actor = scene.player_of(scene.acting)
    payer = next(n for n in scene.present if n.role == "innkeeper")
    other = next(n for n in scene.present if n.id != payer.id)
    for npc in (payer, other):
        simlib.view(npc).name_known = True
        scene.store.save_npc(npc)
    job = quests._quest("gather", "F", "Bring a meal", scene.minutes, good="hearty_meal", count=1)
    job.update(guild=False, issuer=payer.id, issuer_name=payer.name)
    if hire:
        actor.party = [dict(id="odly", name="Odly Garth", role="fighter", level=2, permanent=True, rank="F", bond=12,
                            hp_frac=0.4, hp_at=0, memories=[], said=[], talk=[], blurb="a fighter", pronoun="she")]
        actor.party_mode = "with"
    else:
        actor.quests = [job]
    scene.store.save_player(actor)
    coins = actor.character.coins
    addressee = "Jenissa" if absent else other.name.split()[0]
    play(scene, f"I give the boar meal to {addressee}.", "give", "hearty meal", target="hire:odly" if hire else payer.id)
    actor, ground = saved(game)
    assert stock(actor.character.inventory) == stock(families()) and not ground, stock(actor.character.inventory)
    assert actor.character.coins == coins and [q["id"] for q in actor.quests] == ([] if hire else [job["id"]])
    if hire:
        assert actor.party[0]["hp_frac"] == 0.4 and actor.party[0]["bond"] == 12
    assert all(not game.store.load_npc(n.id).possessions for n in (other, payer))
    assert not game.store.load_question(scene.acting)


def choose_line(game, kind):
    goods = families()
    scene = stage(game, [] if kind == "retrieve" else goods, goods if kind == "retrieve" else ())
    npc = next(n for n in scene.present if n.role == "innkeeper")
    first = npc.name.split()[0]
    simlib.view(npc).name_known = True
    scene.store.save_npc(npc)
    stub.gift_addressee = first
    words = f"I give the hearty meal to {first}." if kind == "give" else f"I {kind} the hearty meal."
    start = len(page)
    play(scene, words, kind if kind != "eat" else "use", "hearty meal", target=npc.id if kind == "give" else "")
    expect = "Which one: 1. hearty meal (prey animal) or 2. hearty meal (brute beast)?"
    assert page[start:].count(("note", expect)) == 1, page[start:]
    player, ground = saved(game)
    assert stock(player.stash if kind == "retrieve" else player.character.inventory) == stock(families())
    assert game.store.load_question(scene.acting)["question"] == expect, "(f1235) the question is kept: the next line answers it"
    assert not ground and not game.store.load_npc(npc.id).possessions


def gift(game, *, same=False, authorize=True):
    goods = families()
    if same:
        goods[1].origin = goods[0].origin
    scene = stage(game, goods)
    person = next(n for n in scene.present if n.role == "innkeeper")
    first = person.name.split()[0]
    simlib.view(person).name_known = True
    scene.store.save_npc(person)
    stub.gift_addressee = first if authorize else None
    description = "hearty meal" if same else "boar meal"
    play(scene, f"I give the {description} to {first}.", "give", "hearty meal", target=person.id)
    player, ground = saved(game)
    held = game.store.load_npc(person.id)
    if not authorize:
        assert stock(player.character.inventory) == stock(families()) and not held.possessions
    elif same:
        assert [it.quantity for it in player.character.inventory] == [1, 1]
        assert len(held.possessions) == 1 and held.possessions[0].origin == "prey_animal" and held.possessions[0].uid not in {"prey", "brute"}
    else:
        assert stock(player.character.inventory) == [("prey", "prey_animal", 2)], stock(player.character.inventory)
        assert stock(held.possessions) == [("brute", "brute_beast", 1)]
        assert held.possession_givers["brute"] == scene.acting
    assert not ground


def contract(game, recipient, direct=False):
    scene = stage(game, [*families(), lot("other", good="salt")])
    actor = scene.player_of(scene.acting)
    payer = next(n for n in scene.present if n.role == "innkeeper")
    person = payer if recipient == "payer" else next(n for n in scene.present if n.id != payer.id)
    for npc in (payer, person):
        simlib.view(npc).name_known = True
        scene.store.save_npc(npc)
    for good in ("hearty_meal", "salt"):
        job = quests._quest("gather", "F", "Bring " + good, scene.minutes, good=good, count=1)
        job.update(guild=False, issuer=payer.id, issuer_name=payer.name)
        actor.quests.append(job)
    scene.store.save_player(actor, scene.acting)
    first = person.name.split()[0]
    words = f"I give the boar meal to {first}."
    before = actor.character.coins
    stub.gift_addressee = first
    if direct:                                                 # (f985) the give handler alone settles it, with no reader before it
        intent = ActionIntent(kind="give", item="hearty meal", count=1, target=person.id)
        scene.asked_operation("action:give", words, lambda op: scene.on_give(intent, words))
        assert scene.store.load_question(scene.acting) is None
    else:
        play(scene, words, "give", "hearty meal", target=person.id)
        if person.id != payer.id:
            question = scene.store.load_question(scene.acting) or {}
            assert question.get("kind") == "give_wanted" and question["data"].get("source_item") == "brute", question
            scene = game.reopen(opening=False)
            scene.enter(PLACE)
            scene.play("yes")
    actor, ground = saved(game)
    assert not ground and stock(actor.character.inventory) == [("prey", "prey_animal", 2), ("other", "", 1)], stock(actor.character.inventory)
    if person.id == payer.id:
        assert actor.character.coins > before and [q["good"] for q in actor.quests] == ["salt"], actor.quests
        given = [r for op in game.store.load_operations()["ops"] for r in op["rows"] if r["kind"] == "given" and r.get("contract")]
        assert len(given) == 1 and given[0]["lots"] == ["brute"] and given[0]["to"] == payer.id, given
    else:
        assert actor.character.coins == before and len(actor.quests) == 2
        assert stock(game.store.load_npc(person.id).possessions) == [("brute", "brute_beast", 1)]
        assert not game.store.load_npc(payer.id).possessions


def sized_contract(game):
    scene = stage(game, families(2))
    actor = scene.player_of(scene.acting)
    payer = next(n for n in scene.present if n.role == "innkeeper")
    simlib.view(payer).name_known = True
    scene.store.save_npc(payer)
    for count in (1, 2):
        job = quests._quest("gather", "F", f"Bring {count} meals", scene.minutes, good="hearty_meal", count=count)
        job.update(guild=False, issuer=payer.id, issuer_name=payer.name)
        actor.quests.append(job)
    scene.store.save_player(actor)
    play(scene, f"I give the two boar meals to {payer.name.split()[0]}.", "give", "hearty meal", count=2, target=payer.id)
    actor, ground = saved(game)
    assert [q["count"] for q in actor.quests] == [1] and not game.store.load_question(scene.acting)
    assert stock(actor.character.inventory) == [("prey", "prey_animal", 2)] and not ground
    rows = [r for op in game.store.load_operations()["ops"] for r in op["rows"] if r["kind"] == "given" and r.get("contract")]
    assert len(rows) == 1 and rows[0]["count"] == 2 and rows[0]["lots"] == ["brute"]


def counted_gift(game):
    scene = stage(game, families(2))
    person = next(n for n in scene.present if n.role == "innkeeper")
    simlib.view(person).name_known = True
    scene.store.save_npc(person)
    stub.gift_addressee = person.name.split()[0]
    play(scene, f"I give two hearty meals from the boar to {stub.gift_addressee}.", "give", "hearty meal", target=person.id, count=2)
    actor, ground = saved(game)
    assert stock(actor.character.inventory) == [("prey", "prey_animal", 2)] and not ground
    assert stock(game.store.load_npc(person.id).possessions) == [("brute", "brute_beast", 2)]


def counted_use(game, recipient):
    scene = stage(game, [lot("reserve", count=3, good="bandage", title="Reserve"),
                         lot("field", count=2, good="bandage", title="Field")])
    actor = scene.player_of(scene.acting)
    if recipient == "hire":
        actor.party = [dict(id="odly", name="Odly Garth", role="fighter", level=2, permanent=True, rank="F", bond=12,
                            hp_frac=0.4, hp_at=scene.minutes, memories=[], said=[], talk=[], blurb="", pronoun="she")]
        actor.party_mode = "with"
        scene.store.save_player(actor, scene.acting)
        name, target = "Odly", "hire:odly"
    else:
        npc = next(n for n in scene.present if n.role == "innkeeper")
        simlib.view(npc).name_known = True
        scene.store.save_npc(npc)
        name, target = npc.name.split()[0], npc.id
    play(scene, f"I use two bandages called Field on {name}.", "use", "bandage", count=2, target=target)
    actor, ground = saved(game)
    assert stock(actor.character.inventory) == [("reserve", "", 3)] and not ground, stock(actor.character.inventory)
    if recipient == "hire":
        assert actor.party[0]["hp_frac"] >= 0.4 + 2 * inv.GOODS["bandage"].restores["health"] / 100
    else:
        assert stock(game.store.load_npc(target).possessions) == [("field", "", 2)]


def ground_choice(game, words, read, expected, *, empty=False):
    goods = [] if empty else families(1)
    scene = stage(game, goods)
    if not empty:
        play(scene, "I drop the deer meal.", "drop", "hearty meal")
        play(scene, "I drop the boar meal.", "drop", "hearty meal")
    other = objects.make(game.store, PLACE, "hearty meal", minute=scene.minutes)
    scene = game.reopen(opening=False)
    start = len(page)
    play(scene, words, "pick_up", read)
    actor, ground = saved(game)
    assert game.store.load_entity(other.ref), (words, "unrelated loose object was spent")
    if empty:
        assert not ground and not actor.character.inventory
        return
    assert [it.origin for it in ground] == (["prey_animal"] if expected == "brute_beast"
                                            else ["prey_animal", "brute_beast"]), (words, stock(ground))
    assert [(it.origin, it.quantity) for it in actor.character.inventory] == (
        [("prey_animal", 1), ("brute_beast", 1)] if expected == "brute_beast" else [("prey_animal", 1)])
    if expected == "choice":
        assert sum("Which one" in msg for _, msg in page[start:]) == 1, page[start:]


def food_request(game, words, read, held, expected):
    scene = stage(game, held)
    actor = scene.player_of(scene.acting)
    actor.character.passives = [Passive(id="gift", mechanic="symbiosis", value=1, name="Symbiosis",
                                        description="gift", tier=PowerTier.LIGHT)]
    scene.store.save_player(actor, scene.acting)
    start = len(page)
    play(scene, words, "use", read)
    consumed = [op.result_facts["source_item"] for op in scene.line_ops if (op.result_facts or {}).get("consumed")]
    actor, _ = saved(game)
    assert consumed == ([expected] if expected in {"brute", "raw"} else []), (words, consumed)
    assert [it.uid for it in actor.character.inventory] == [it.uid for it in held if it.uid != expected]
    assert bool(actor.character.gift) == (expected == "brute"), (words, actor.character.gift)
    if expected == "choice":
        assert sum("Which one" in msg for _, msg in page[start:]) == 1, page[start:]


def repeat_named_lot(game, field):
    title = field == "title"
    kind, wanted, other = ("torch", "Ember", "Rain") if title else ("rope", "North Quay", "South Mill")
    qualifier = "called" if title else "from"
    scene = stage(game, [lot("keep", good=kind, **{field: other}), lot("asked", good=kind, **{field: wanted})])
    name = f"{kind} {qualifier} {wanted}"
    for turn in range(2):
        play(scene, f"I drop the {name}.", "drop", name)
        scene = game.reopen(opening=False)
        assert [it.uid for it in scene.player_of(scene.acting).character.inventory] == ["keep"], (field, turn)
        assert [it.uid for it in inv.ground_items(game.store.load_place(PLACE), scene.minutes)] == ["asked"]


def loose_lookalike(game, kind, available=False):
    sword = items.make("shortsword", name="iron shortsword").model_copy(update={"uid": "blade", "title": "Harbour"})
    scene = stage(game, [sword] if available else [])
    hilt = objects.make(game.store, PLACE, "shortsword hilt", minute=scene.minutes)
    if kind != "pick_up":
        objects.take(game.store, hilt, scene.acting, scene.minutes)
    verb = "pick up" if kind == "pick_up" else kind
    play(scene, f"I {verb} the shortsword called Harbour.", kind, "shortsword called Harbour")
    actor, ground = saved(game)
    assert [it.uid for it in ground] == (["blade"] if available else [])
    assert not actor.character.inventory
    still_carried = [obj.ref for obj in objects.carried(game.store, scene.acting)]
    assert (hilt.ref in still_carried) == (kind != "pick_up"), (kind, still_carried)


def hilt_among_swords(game, pickup):
    blades = [items.make("shortsword", name="iron shortsword").model_copy(update={"title": title})
              for title in ("Harbour", "Orchard")]
    scene = stage(game, list(blades))
    if pickup:
        for blade in blades:
            play(scene, "I drop the shortsword called " + blade.title + ".", "drop", "shortsword")
    hilt = objects.make(game.store, PLACE, "loose shortsword hilt", minute=scene.minutes)
    if not pickup:
        objects.take(game.store, hilt, scene.acting, scene.minutes)
    verb = "pick up" if pickup else "drop"
    play(scene, "I " + verb + " the loose shortsword hilt.", "pick_up" if pickup else "drop", "loose shortsword hilt")
    actor, ground = saved(game)
    kept = [(it.uid, it.title) for it in (ground if pickup else actor.character.inventory)]
    assert kept == [(it.uid, it.title) for it in blades], (kept, page[-3:])
    hands = {it.ref for it in objects.carried(game.store, scene.acting)}
    assert (hilt.ref in hands) == pickup, (hands, page[-3:])


def put_titled_lot_down(game):
    scene = stage(game, [lot("a", good="torch", title="First Light"), lot("b", good="torch", title="Last Light")])
    play(scene, "Put the torch called Last Light down.", "drop", "torch")
    actor, ground = saved(game)
    assert [it.uid for it in ground] == ["b"] and [it.uid for it in actor.character.inventory] == ["a"]


brute = lot("brute", "brute_beast")
raw = lot("raw", good="venison")
cases = {
    "pickup_named": partial(ground_choice, words="I pick up the boar meal.", read="hearty meal", expected="brute_beast"),
    "pickup_choice": partial(ground_choice, words="I pick up the hearty meal.", read="hearty meal", expected="choice"),
    "pickup_missing": partial(ground_choice, words="I pick up the wolf meal.", read="hearty meal", expected="missing"),
    "pickup_missing_no_piles": partial(ground_choice, words="I pick up the wolf meal.", read="hearty meal", expected="missing", empty=True),
    "absent_food": partial(food_request, words="I eat the sweetroll.", read="food", held=[brute], expected="missing"),
    "absent_venison": partial(food_request, words="I eat the venison.", read="food", held=[brute], expected="missing"),
    "generic_food_choice": partial(food_request, words="I eat some food.", read="food", held=[brute, raw], expected="choice"),
    "generic_food_reverse": partial(food_request, words="I eat some food.", read="food", held=[raw, brute], expected="choice"),
    "generic_one_food": partial(food_request, words="I eat.", read="food", held=[brute], expected="brute"),
    "named_one_food": partial(food_request, words="I wolf down the venison.", read="food", held=[brute, raw], expected="raw"),
    "repeat_title": partial(repeat_named_lot, field="title"), "repeat_source": partial(repeat_named_lot, field="source"),
    "missing_gear_ground": partial(loose_lookalike, kind="pick_up"),
    "missing_gear_hand": partial(loose_lookalike, kind="drop"),
    "named_gear_hand": partial(loose_lookalike, kind="drop", available=True),
    "missing_discard_hand": partial(loose_lookalike, kind="discard"),
    "pickup_actual_hilt": partial(hilt_among_swords, pickup=True), "drop_actual_hilt": partial(hilt_among_swords, pickup=False),
    "nonliteral_use": partial(food_request, words="Finish the venison.", read="hearty meal", held=[brute], expected="missing"),
    "generic_have": partial(food_request, words="I'll have some food.", read="venison", held=[raw, brute], expected="choice"),
    "food_from_pack": partial(food_request, words="I eat some food from my pack.", read="venison",
                              held=[raw, brute], expected="choice"),
    "put_titled_down": put_titled_lot_down,
    "generic_overread": partial(food_request, words="I eat some food.", read="venison", held=[brute, raw], expected="choice"),
    "misread_named_food": partial(food_request, words="I eat the venison.", read="hearty meal", held=[brute], expected="missing"),
    "ingredient_missing": partial(food_request, words="I eat the meal made with boar.", read="hearty meal",
                                  held=[lot("prey", "prey_animal")], expected="missing"),
    "ingredient_present": partial(food_request, words="I eat the meal made with boar.", read="hearty meal",
                                  held=[lot("prey", "prey_animal"), brute], expected="brute"),
    "hunt_source": partial(food_request, words="I eat the meal from my giant boar hunt.", read="hearty meal",
                           held=[lot("prey", "prey_animal"), brute], expected="brute"),
    "polite_food": partial(food_request, words="I'd like to eat something.", read="food", held=[brute, raw], expected="choice"),
    "named_ground_at_inn": partial(ground_choice, words="I pick up the boar meal from the floor of the inn.",
                                   read="hearty meal", expected="brute_beast"),
    "adverb": partial(one_serving, words="I eat the hearty meal slowly", good="hearty_meal"),
    "preamble": partial(one_serving, words="I'm starving, I eat the hearty meal", good="hearty_meal"),
    "venison": partial(one_serving, words="I wolf down the venison", good="venison"),
    "purpose": partial(one_serving, words="I eat a hearty meal for dinner", good="hearty_meal"),
    "before": partial(one_serving, words="I eat the hearty meal before we leave", good="hearty_meal"),
    "aside": partial(one_serving, words="I eat the hearty meal, not at the table", good="hearty_meal"),
    "cook_then_eat": cooked_pronoun, "empty": partial(no_food, gear=False), "gear": partial(no_food, gear=True),
    **{k: partial(material_action, kind=k) for k in ("drop", "store", "retrieve")}, "later_rope": later_rope,
    "later_rope_wrong_read": partial(later_rope, wrong_read=True),
    "earlier_rope": partial(later_rope, earlier=True), "later_ropes": partial(later_rope, wrong_read=True, plural=True),
    "titled_torch": titled_gear, "titled_codex": titled_codex, "recipient_title": recipient_title,
    **{"ambiguous_" + k: partial(choose_line, kind=k) for k in ("eat", "drop", "store", "retrieve", "give")},
    "gift": gift, "equivalent_gift": partial(gift, same=True), "withheld_gift": partial(gift, authorize=False),
    "wrong_contract_recipient": wrong_contract_recipient, "refusal_handoff": refusal_handoff,
    "absent_recipient": partial(wrong_contract_recipient, absent=True), "wrong_hire": partial(wrong_contract_recipient, hire=True),
    "sized_contract": sized_contract, "counted_gift": counted_gift,
    "counted_hire_use": partial(counted_use, recipient="hire"), "counted_npc_use": partial(counted_use, recipient="npc"),
    "contract_payer": partial(contract, recipient="payer"), "contract_other": partial(contract, recipient="other"),
    "contract_direct": partial(contract, recipient="payer", direct=True),
}
failed = []
for label, case in cases.items():
    if len(sys.argv) > 1 and label not in sys.argv[1:]:
        continue
    with closing(simlib.campaign("lot_actions_c273_" + label, seed=7, location=PLACE)) as game:
        try:
            case(game)
            print("ok", label)
        except AssertionError as e:
            print("FAIL", label, e)
            failed.append(label)
        finally:
            stub.plan = None
            stub.gift_addressee = None
assert not failed, failed
