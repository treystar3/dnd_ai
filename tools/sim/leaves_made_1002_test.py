"""(f1002) An improvised act leaves what it was ruled to leave (engine/act.py protocol 3, engine/lasting.py), through the real turn with
the stand-in handing the ruling. Each check is named by the fault it catches: a result with no home in state, a thing doubled or taken on
the model's slip, a failure that leaves something. The second character stands beside the first with the same things of their own.
Run: python tools/sim/leaves_made_1002_test.py"""
from dataclasses import replace
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from engine import act, domain_events, holding, lasting, objects
from llm.contracts import ActRuling3
from llm.gateway import LLMError

SLID = "An ash quarterstaff is slid through both handles, holding the doors shut."
room = Room("leaves_made_1002")
with KEY():
    # ---- the staff in the doors
    t = room.say("I slide my quarterstaff through the two door handles.",
                 ruling(works="You slide the staff through both iron rings, and the doors will not part.",
                        leaves=[leave("the double doors", SLID, ["ash quarterstaff"], at="through the handles", blocks=True)]))
    fact = next(iter(room.facts()), None)
    check("the act's result has no home: a fact stands on the doors and shuts them", fact is not None and fact.links["on"] == room.doors.ref
          and fact.data["shuts"] and fact.data["what"] == SLID and lasting.shuts(room.store, room.doors.ref).ref == fact.ref, (t.states, t.failures, fact))
    check("the staff is doubled, or never left the hand: the very one is in the fact and nowhere else", room.where("STAFFA") == ["fact standing"]
          and room.where("STAFFB") == ["second worn"] and room.sound() == [], (room.where("STAFFA"), room.sound()))
    check("the receipt is not told", "Left at the double doors: ash quarterstaff." in t.shown, t.shown)
    said = t.told[0] if t.told else ""
    check("a thing the game did take is told as still with them", "STILL WITH THEM" not in said, said[-700:])
    check("the narrator is not told the deed as ruled, or what is true from now on", len(t.told) == 1
          and "do not name, leave that out): You slide the staff" in said
          and f"WHAT IS TRUE FROM NOW ON (real; show it): {SLID}" in said and "Nothing else is gained" in said, said[-900:])
    check("the narrator is handed the model's own reading, which may hold codes, or the typed line", "The character does what the line says" not in said
          and "I slide my quarterstaff" not in said.partition("THE GAME HAS DECIDED")[2])
    check("the old line that nothing was settled is told", not any(act.A["unsettled"] in x for x in t.shown + t.told))
    deed = next(e for e in reversed(domain_events.RECENT) if e.kind == "acted")
    check("the deed does not say what it left, who did it or who saw", deed.left == (fact.ref,) and deed.ledger_row()["left"] == [fact.ref]
          and "ended" not in deed.data() and "ended" not in deed.ledger_row() and deed.by == room.ws.acting
          and set(deed.witnesses) == {n.id for n in room.ws.present}, (deed, deed.witnesses))
    plain = domain_events.Acted(what="an attempt", degree="success").data()
    check("an act that left nothing writes new empty keys into the journal", not {"left", "ended"} & set(plain), plain)
    check("the fact forgets what was read and typed", fact.data["source"]["line"].startswith("I slide") and fact.data["source"]["reads"], fact.data)

    # ---- after a load
    before = fact.model_dump()
    room.reopen()
    check("after a load the fact or the staff is gone", room.facts()[0].model_dump() == before and room.where("STAFFA") == ["fact standing"])

    # ---- the second character, the same line their own way, sees what stands
    t = room.say("I hang my dagger from the door handle.", ruling(leaves=[leave("the double doors", "A dagger hangs from the door handle.", ["dagger"])]),
                 who=SECOND)
    check("the second character's ruling is shown the first's things, or not what stands", "ash quarterstaff (in hand)" in t.asked[0].request
          and f"k1 (on f" in t.asked[0].request and SLID in t.asked[0].request and "[holds the ash quarterstaff; blocks]" in t.asked[0].request
          and "left by" not in t.asked[0].request, t.asked[0].request[-900:])
    check("another's thing is taken: the second character's own dagger hangs there, the first keeps theirs", room.where("DAGGERB") == ["fact standing"]
          and room.where("DAGGERA") == ["first pack"], (room.where("DAGGERB"), room.where("DAGGERA"), t.failures))

    # ---- what the model lists and its sentence does not name
    wedged = ruling(leaves=[leave("the corner table", "An oak chair is wedged under the edge of the table.", ["dagger"], blocks=True)])
    t = room.say("I wedge a chair under the table.", wedged)
    check("a thing listed that the sentence does not name is taken all the same", room.where("DAGGERA") == ["first pack"]
          and any(f.data["what"].startswith("An oak chair") and not f.data["items"] for f in room.facts()), (room.where("DAGGERA"), t.failures))
    check("...and the disagreement is not sent back once with its reason", len(t.asked) == 3 and any(a.retry for a in t.asked), len(t.asked))
    staff = next(x for x in room.seen_by(SECOND).things if "quarterstaff" in x.name)
    purse = next(x for x in room.seen_by().things if x.name == act.PURSE)
    check("a word shared with another kind of thing names it (an ash table is no ash quarterstaff; two coins are no purse)",
          not staff.named_in("An ash table stands by the door.") and staff.named_in("A staff is jammed in the door.")
          and not purse.named_in("Two silver coins lie on the table.") and purse.named_in("A leather purse lies under the board."))
    sword = replace(staff, ref=replace(staff.ref, name="copper longsword"))
    check("a piece of a thing's word names it (a long limb of driftwood is no longsword; the sword is, and so is the longsword)",   # (f1015) live: the sword left the hand
          not sword.named_in("A long limb of driftwood is wedged across the opening, blocking entry.") and not staff.named_in("A quarter of the door is ash.")
          and sword.named_in("The sword is wedged across the opening.") and sword.named_in("A copper longsword bars the way."))
    as_a = lambda name: replace(staff, ref=replace(staff.ref, name=name))
    check("a short head does not name its thing, or a tail too close to the whole does (the axe is the battleaxe, the bow the longbow; oak is no cloak, a pear no spear)",
          as_a("steel battleaxe").named_in("The axe is wedged through the door handles.") and as_a("yew longbow").named_in("The bow hangs on the peg.")
          and as_a("iron handaxe").named_in("Two axes are sunk in the stump.") and as_a("warbow").named_in("A bow leans in the corner.")
          and not as_a("grey cloak").named_in("An oak chair is tipped against the table.") and not as_a("short spear").named_in("A pear lies on the sill."))

    check("the narrator is not told that a thing the ruling listed never left them", "): dagger." in t.told[0].partition("STILL WITH THEM")[2], t.told[0][-400:])   # (f1016) always
    claimed = ruling(works="You leave the quarterstaff leaning on the table and walk off without your purse.",
                     leaves=[leave("the corner table", "A chair is tipped against the table.", ["ash quarterstaff"])])
    t = room.say("I lean my staff on the table.", claimed, who=SECOND)
    check("...by the ruling's own words, when the game did not take it", room.where("STAFFB") == ["second worn"]
          and "STILL WITH THEM (the game did not move these; never show them left, given, lost or put anywhere): ash quarterstaff, coin purse." in t.told[0],
          t.told[0][-900:])
    ring = "You pull a silver ring from the mud and pocket it."
    t = room.say("I feel about in the mud.", ruling(works=ring))
    said = t.told[0].partition("THE GAME HAS DECIDED")[2]
    check("a gain the ruling only claims is told as done", "tell it as done" not in said and f"where it shows anything gained, taken, opened or learned that the lines after it do not name, leave that out): {ring}" in said
          and said.index(ring) < said.index("Nothing lasting is different.") < said.index("Nothing else is gained"), said[:900])

    # ---- a stack: one of it, or as many as the sentence counts
    t = room.say("I tie a rope across the doorway.", ruling(leaves=[leave("the double doors", "A rope is tied across the doorway.", ["rope"], blocks=True)]))
    held = next(f for f in room.facts() if f.data["what"].startswith("A rope"))
    mine = [(i.uid, i.quantity) for i in room.character().inventory if i.good == "rope"]
    check("one rope tied there takes the whole coil's stack", mine == [("ROPEA", 1)] and [d["quantity"] for d in held.data["items"]] == [1], (mine, held.data["items"]))

    # ---- the purse, whole and in secret
    t = room.say("I hide my purse under the loose board.", ruling("cost", leaves=[leave("here", "A coin purse lies hidden under the loose floorboard.",
                 [act.PURSE], at="under the loose floorboard by the hearth", secret=True)], stakes={"check": "stealth", "hard": "easy"}))
    hid = next(f for f in room.facts() if f.data["secret"])
    check("a purse left there stays on the belt, or is only half gone", hid.data["coin"] == 1000 and room.character().coins == 0
          and room.character(SECOND).coins == 1000 and "Attempt: success" in t.shown, (hid.data, room.character().coins, t.shown))
    t = room.say("I look at the floor and count the boards.", None, who=SECOND)
    check("a secret is shown to someone who does not know it", "hidden under the loose" not in t.asked[0].request)
    t = room.say("I count the boards.", None)
    check("...or kept from the one who does", "(at under the loose floorboard by the hearth) A coin purse lies hidden" in t.asked[0].request
          and "[holds the coin purse; secret, known to you]" in t.asked[0].request, t.asked[0].request[-1200:])
    check("...and an act that leaves nothing is told as if it had", "Nothing lasting is different." in t.told[0]
          and "WHAT IS TRUE FROM NOW ON" not in t.told[0], t.told[0][-500:])

    # ---- the die
    n = len(room.facts())
    t = room.say("I balance my dagger on the door handle.", ruling("cost", leaves=[leave("the double doors", "A dagger is balanced on the handle.", ["dagger"])],
                                                               fail="noise"), roll="failure")
    check("a cost that fails leaves something, or costs nothing", len(room.facts()) == n and room.where("DAGGERA") == ["first pack"]
          and act.A["fails"]["noise"]["text"] in t.told[0] and t.minutes >= act.A["fails"]["noise"]["minutes"], (len(room.facts()), t.told, t.minutes))
    t = room.say("I tuck my dagger out of sight behind the table.", ruling("cost", leaves=[leave("the corner table", "A dagger is tucked behind the table.",
                 ["dagger"], secret=True)]), roll="partial")
    tucked = next((f for f in room.facts() if "tucked behind" in f.data["what"]), None)
    check("a partial success leaves nothing, or keeps its secret", tucked is not None and not tucked.data["secret"] and tucked.data["rough"]
          and "it half works: it is done roughly, it took longer, and it was seen." in t.told[0], (tucked, t.told[0][-600:] if t.told else t.failures))

    # ---- a need that is there already
    n = len(objects.here(room.store, room.place))
    rows = [{"kind": "thing", "name": "a leather purse (from your belt)"}, {"kind": "person", "name": "none"}]
    t = room.say("I juggle my purse.", ruling(needs=rows), who=SECOND)
    check("a need that names what they already carry makes a twin", len(objects.here(room.store, room.place)) == n and "it works" in t.told[0], t.told)
    people = len(room.store.list_npcs())
    t = room.say("I hum to nobody.", ruling(needs=[{"kind": "person", "name": "p1"}, {"kind": "person", "name": "Nobody"}]))
    check("a need for no one brings someone, or refuses the act", len(room.store.list_npcs()) == people and "it works" in t.told[0], t.told)

    # ---- the model down, and the act taken up at the next line
    def down(u):
        raise LLMError("the model is down")
    room.say("I set my dagger on the table.", down, who=SECOND)
    waiting = room.store.load_act_pending().get(SECOND)
    before = len(room.facts())
    laid = ruling(leaves=[leave("the corner table", "A length of rope lies coiled on the table.", ["rope"])])
    t = room.say("I hum.", laid, who=SECOND)
    check("an act that waited for its ruling is taken up in the old form, or leaves nothing", len(waiting or []) == 1 and len(room.facts()) > before
          and all("YOUR THINGS" in a.request for a in t.asked) and any("the attempt they began a moment ago, it works" in x for x in t.told), (waiting, t.told[:1], t.failures))

    # ---- a thing that is not to hand any more
    S = room.seen_by()
    rope = next(x for x in S.things if "rope" in x.name)
    given = {"reads": "The character ties the rope.", "doing": act.DOES, "sense": "yes", "works": "You tie the rope to the table leg.",
             "standing": {c: "unchanged" for c, _, _ in S.facts}, "lasting": "yes",
             "leaves": [leave(next(c for c, ref in S.anchors().items() if ref == room.table.ref), "A rope is tied to the table leg.", [rope.code])]}
    known = ActRuling3.model_validate(given, context={**act.context(room.ws, S), "strict": True})
    n = len(room.facts())

    def too_late(ws):
        holding.move(ws, ws.acting, rope.ref, "ground", rope.ref.n)
        return act.decide3(ws, ws.acting, S, known, True, "tie the rope", "I tie the rope to the table.")
    out, op = room.inside(too_late)
    check("a thing no longer held is left there all the same", out == "" and len(room.facts()) == n and op.state == "committed"
          and any(r["kind"] == "refused" and "not there to be left" in r["say"] for r in op.rows), (out, op.failure, op.rows))
    check("anything is doubled or lost by the end", room.sound() == [], room.sound())
finish()
