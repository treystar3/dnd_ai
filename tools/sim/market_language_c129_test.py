"""Terms, addressees, and other deeds remain the player's through the ordinary market turn."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard


class Reading(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The steps match."}


reader = Reading("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
failed = []


def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        failed.append(label)


def start(label, place="tilted_plough", role="innkeeper", meet_all=False, partner=False):
    game = simlib.campaign("market_language_" + label + "_c129_test", seed=8, minutes=120, location=place)
    ws = game.scene
    ws.enter(place)
    npc = next(n for n in ws.present if n.role == role)
    for person in ws.present if meet_all else [npc]:
        regard.meet(person, ws.acting, ws.minutes)
        ws.store.save_npc(person)
    ws.partner = npc if partner else None
    me = ws.player_of(ws.acting)
    me.character.coins = 1000
    me.character.stamina = 1
    me.character.inventory.append(inventory.make_good("wine", 3))
    ws.store.save_player(me)
    return game, ws, npc


def turn(ws, text, *steps):
    reader.plan = list(steps)
    shown = simlib.quiet_console()
    ws.play(text)
    check("turn stands: " + text, ws.stood and not ws.world_failures())
    return shown


def order(npc, ware="meal"):
    return {"kind": "buy", "target": npc.id, "ware": ware}


def quotes(ws):
    return [r.data["terms"]["listing"] for r in obligations.open_ones(ws.store, "shop_quote", who=ws.acting)]


for label, line, steps in (("eat", "I buy the meal and eat it.", []),
                           ("look", "I buy the meal and look around.", [{"kind": "look"}])):
    game, ws, npc = start(label)
    turn(ws, line, order(npc), *steps)
    me = ws.store.load_player(ws.acting)
    check(label + " one paid meal", me.character.coins == 985 and me.character.stamina > 1)
    if steps:
        check("independent look also ran", "look" in ws.ran)
    game.close()

game, ws, npc = start("already_served")
turn(ws, "I order a mug of ale and drink it.", order(npc, "ale"), {"kind": "use", "item": "wine"})
check("served drink is consumed once even if reader reaches for a carried wine",
      ws.store.load_player(ws.acting).character.coins == 995 and
      sum(i.quantity for i in ws.store.load_player(ws.acting).character.inventory if i.good == "wine") == 3)
game.close()

game, ws, npc = start("conditional_suffix")
turn(ws, "I buy a jar of wine and look around only if you reserve a room.",
     order(npc, "wine"), {"kind": "look"})
check("an unbound condition attached to a combined order cannot cost coin", ws.store.load_player(ws.acting).character.coins == 1000)
game.close()

for label, tail, misread in (
        ("coat", "you wash my coat", [{"kind": "buy"}, {"kind": "work"}]),
        ("wait", "you wait an hour", [{"kind": "wait", "minutes": 60}])):
    game, ws, npc = start("contingent_" + label, partner=True)
    minute, stamina = ws.minutes, ws.player_of(ws.acting).character.stamina
    turn(ws, "I buy the jar of wine if " + tail + ".", *misread)
    customer = ws.store.load_player(ws.acting).character
    check("a seller's condition cannot become a deed for the player: " + tail,
          customer.coins == 1000 and ws.minutes == minute and customer.stamina == stamina
          and len(quotes(ws)) == 1 and quotes(ws)[0]["key"] == "wine")
    game.close()

for label, line in (
        ("future", "I would buy a jar of wine if you polish my boots."),
        ("understanding", "I buy a jar of wine on the understanding that you polish my boots."),
        ("novel", "I might pay for a jar once you're through with my boots.")):
    game, ws, npc = start("joint_" + label, partner=True)
    minute, stamina = ws.minutes, ws.player_of(ws.acting).character.stamina
    turn(ws, line, order(npc, "wine"), {"kind":"work", "target":npc.id})
    check("an unresolved multi-action trade cannot authorize labor: " + label,
          minute == ws.minutes and ws.player_of(ws.acting).character.stamina == stamina
          and ws.store.load_player(ws.acting).character.coins == 1000)
    game.close()

for follow, extra, kind in (
        ("ask the innkeeper where the ferry lands", {"kind": "talk", "speech":"Where does the ferry land?"}, "talk"),
        ("leave the inn", {"kind":"move", "destination":"greywood"}, "move")):
    game, ws, npc = start("after_" + kind, partner=True)
    turn(ws, "I buy a jar of wine, then " + follow + ".", order(npc, "wine"), dict(extra, target=npc.id))
    customer = ws.store.load_player(ws.acting)
    check("a separately requested " + kind + " follows one purchase", customer.character.coins == 975
          and sum(i.quantity for i in customer.character.inventory if i.good == "wine") == 4
          and kind in ws.ran and (kind != "move" or customer.location == "parth"))
    game.close()

game, ws, npc = start("condition", partner=True)
turn(ws, "I will buy a jar of wine only if you include a room for the night.",
     {"kind": "haggle", "target": npc.id, "ware": "wine"},
     {"kind": "talk", "target": npc.id, "speech": "Would you include a room for the night?"})
me = ws.store.load_player(ws.acting)
check("condition has a real answer without lodging or charge",
      me.character.coins == 1000 and not me.room and len(quotes(ws)) == 1 and quotes(ws)[0]["key"] == "wine")
turn(ws, "I accept the price.", order(npc, "room"))
check("accepting the actual counter buys only the wine", ws.store.load_player(ws.acting).character.coins == 975
      and not ws.store.load_player(ws.acting).room)
game.close()

game, ws, npc = start("conditional_price")
turn(ws, "I'll take the meal for one copper provided you include a room.",
     {"kind": "haggle", "target": npc.id, "ware": "meal"})
entry, = obligations.open_ones(ws.store, "shop_quote", who=ws.acting)
check("a conditional bid never becomes an unconditional bid", entry.data["terms"]["offered"] is None
      and entry.data["terms"]["listing"]["unit_price"] == 15 and ws.store.load_player(ws.acting).character.coins == 1000)
turn(ws, "I offer one copper for a mug of ale if you reserve a room.", order(npc, "ale"))
entry, = obligations.open_ones(ws.store, "shop_quote", who=ws.acting)
check("an explicit conditional offer receives only actual listed terms", entry.data["terms"]["offered"] is None
      and entry.data["terms"]["listing"]["unit_price"] == 5 and ws.store.load_player(ws.acting).character.coins == 1000)
game.close()

for line, is_order in (("A bowl of stew, please.", False), ("A hot meal, please.", True)):
    game, ws, npc = start("menu_" + str(is_order))
    turn(ws, line, order(npc))
    check("menu terms: " + line, ws.store.load_player(ws.acting).character.coins == (985 if is_order else 1000)
          and (is_order or (len(quotes(ws)) == 1 and quotes(ws)[0]["key"] == "meal")))
    game.close()

game, ws, npc = start("conversation", meet_all=True, partner=True)
cook = next(n for n in ws.present if n.role == "cook")
turn(ws, "I buy the meal.", order(cook))
check("active seller binds ambiguous meal despite model substitution", ws.store.load_player(ws.acting).character.coins == 985)
turn(ws, "How much for the meal from " + cook.label(ws.acting) + "?", order(npc))
check("explicit seller overrides conversation", len(quotes(ws)) == 1 and quotes(ws)[0]["seller"] == cook.id)
game.close()

game, ws, npc = start("refused_pickup", partner=True)
shown = turn(ws, "I take the jar of wine the matron set on the counter for me.", order(npc, "wine"))
story = " ".join(s for k, s in shown if k == "narrate").casefold()
check("unbacked pickup concerns this seller and item, never a new purchase",
      ws.store.load_player(ws.acting).character.coins == 1000 and npc.label(ws.acting).casefold() in story
      and "wine" in story)
game.close()

for label, why, given in (
        ("thanks", "as thanks for grinding my grain", True), ("thanks2", "in gratitude for mending my boots", True),
        ("conditionally", "as thanks for grinding my grain if the smith agrees", False),
        ("tomorrow", "as thanks for mending my boots tomorrow", False)):
    game, ws, smith = start(label, place="parth", role="smith")
    turn(ws, f"I give my wine to the miller {why}.", {"kind": "give", "target": smith.id, "item": "wine"})
    me = ws.store.load_player(ws.acting)
    check("gift: " + why, sum(i.quantity for i in me.character.inventory if i.good == "wine") == (2 if given else 3)
          and (not given or ws.partner.role == "miller"))
    game.close()

sys.exit(bool(failed))
