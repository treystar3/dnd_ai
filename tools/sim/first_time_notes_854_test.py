"""(f854) The first-time notes N0 to N6 are in the table (docs/design/48 row M2b; the owner, 2026-11-25: "What a player must be told
to play is the game's note, shown once to each character"). Each is a row of data/rules/notes.yaml read by a named reading of
engine/notes.py, for the character by id, and every character here carries `never`: nothing read here is Maren's. Held here, through
the real turn where the game has one, each note word for word with its slots filled, shown once, and not again after a reopen:
- N0 at the end of a turn in a guild hall with no rank, and at the end of a pane's command there (f987); not in the town's square
  or inn, not in a village with no hall; not for a member; the fee it names is the fee the clerk then takes;
- N1 on taking a contract whose place is elsewhere, in the window's words and the terminal's; the walk's words never say the means
  twice; a contract in the town itself leaves it owed;
- N2 at the end of a turn in the place of a hunt held, and on taking a hunt while standing there (a personal request: board hunts
  are in wild places); the phrase typed back, read by the stub as a search for that word, finds the quarry's kind, and the rule
  for the word finds every creature of the bestiary;
- N3 at a first fight's opening, naming a foe of the fight by its kind;
- N4 only when hurt, carrying, a foe standing, not in a trial; its phrase played as an item costs no round;
- N5 only with an ally the hand-over finds; its line typed hands the item to that ally at no round;
- N6 only with someone who takes orders; its line typed lands as their order at no round; in a fight of two kinds with the
  character's focus on the second, N6 names the first foe's kind and its line lands on a foe of that kind, not on the focus;
- N5 and N6 never name a word two allies share (two smiths never named): owed until an ally with a word of their own is there;
- an ally never named to the character: N5 and N6 give the look, and the lines typed with the look work (row M4);
- no note of the seven is shown twice to one character across two fights and two towns;
- the startup check passes, and refuses a terminal's text with a slot its reading does not fill, and a list of hangs that is not
  moments each once;
- doc 45 rule 8: a fight given a second character owes each their N3 apart; N4 and N5 are told only to the character whose pack an
  item's use reads (the scene's own, services/fight.py item_for), so a second is never told to drink from the first's pack; two
  characters who know one ally by different words are each shown their own N6 on one page; N0 is not shown for a second character
  with a rank, nor for one with none who stands in a village with no hall;
- a fight's viewer asked for an acting character its cast does not hold records the fault (crash log) and falls back.
Run: python tools/sim/first_time_notes_854_test.py"""
import io
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 854)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from ui import console                                                                               # noqa: E402
console.put("status_block", lambda *a, **k: None)
console.put("combat_state", lambda *a, **k: False)
console.put("combat_panel", lambda *a, **k: None)
from engine import actor, clock, combat, crashlog, data_check, encounters, inventory, money, quests, regard   # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from scenes import combat_scene as cs                                                                # noqa: E402
sys.stdout = io.StringIO()                                # the round's summary, printed as plain text under the stand-in

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


from engine import notes                                                                             # noqa: E402

N = {"N0": "guild_hall", "N1": "contract_walk", "N2": "hunt_search", "N3": "fight_words", "N4": "item_free", "N5": "item_handed",
     "N6": "order_free"}
TEXT = {
    "N0": "Anyone can read the board, but the guild keeps its contracts for members. It costs {fee} to join, tin badge included.",
    "N1": "{place} is {walk} from {town}. Contracts held are under Quests.",
    "N1t": "{place} is {walk} from {town}. Type #quests to see the contracts held.",
    "N2": "What a contract hunts has to be found first. Say \"search for {quarry}\".",
    "N3": "A fight is played in plain words, such as \"attack the nearest {foe}\", \"guard\" or \"step back\". An ability is used by its name.",
    "N4": "Using an item does not spend the turn. Say \"use the {item}\".",
    "N5": "An item can be handed to someone fighting alongside. Say \"give {name} a {item}\". It counts as an item used, and does not spend the turn.",
    "N6": "Someone fighting alongside can be given one order each turn, and it does not spend the turn. Say \"{name}, attack the {foe}\".",
}
HANGS = {"N0": "turn_end", "N1": "ContractTaken", "N2": "turn_end", "N3": "fight_opening", "N4": "round_end", "N5": "round_end",
         "N6": ["fight_opening", "round_end"]}

# ---- the table, word for word, and its check
missing = [k for k, nid in N.items() if notes.NOTES.get(nid, {}).get("text") != TEXT[k] or notes.NOTES[nid].get("hangs") != HANGS[k]]
check("the seven notes are rows of the table, word for word, each on its hang", not missing, missing)
if missing:
    print("\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)
check("N1 has the terminal's words beside the window's", notes.NOTES[N["N1"]].get("text_terminal") == TEXT["N1t"], notes.NOTES[N["N1"]])
check("no note holds a semicolon", not any(";" in t for t in TEXT.values()))
check("the table passes the startup check", data_check.notes_problems() == [], data_check.notes_problems())
ok_row = {"hangs": "ContractTaken", "reads": "contract_afar", "text": "{place} is far."}
for label, T, word in (("a terminal's text with a slot its reading does not fill", {"a": {**ok_row, "text_terminal": "{quarry} is far."}}, "text_terminal"),
                       ("a terminal's text with a dash", {"a": {**ok_row, "text_terminal": "{place} is far — very."}}, "dash"),
                       ("an empty terminal's text", {"a": {**ok_row, "text_terminal": " "}}, "text_terminal"),
                       ("a list of hangs naming a deed", {"a": {**ok_row, "hangs": ["round_end", "ContractTaken"]}}, "moments"),
                       ("a list of hangs naming one moment twice", {"a": {**ok_row, "hangs": ["round_end", "round_end"]}}, "moments"),
                       ("an empty list of hangs", {"a": {**ok_row, "hangs": []}}, "moments")):
    got = data_check.notes_problems({"notes": T})
    check(f"the startup check refuses {label}", bool(got) and any(word in g for g in got), got)
check("...and passes a list of moments, and a terminal's text its reading fills",
      data_check.notes_problems({"notes": {"a": {**ok_row, "hangs": ["round_end", "turn_end"], "reads": "always", "text": "A note."},
                                           "b": {**ok_row, "text_terminal": "{town} to {place}."}}}) == [])
check("the terminal's words are wording too", "notes.*.text_terminal" in open("data/rules/wording.yaml", encoding="utf-8").read())


def page(n0=0):
    return [t for k, t in SHOWN[n0:] if k == "note"]


def row():
    return W["ws"].store.load_notes_shown()


def forget(nid, who=""):
    """The note taken out of the character's row, as if never shown: a second case of one note for one character."""
    r = row()
    who = who or W["ws"].acting
    r[who] = [i for i in r.get(who, []) if i != nid]
    W["ws"].store.save_notes_shown({k: v for k, v in r.items() if v})


def play(text, plan=None):
    stub.plan = plan or [{"kind": "look"}]
    n0 = len(SHOWN)
    W["ws"].play(text)
    return page(n0)


def resident(npc, place):
    """A person of the test's own living in this place, there when the character comes (their trade's hours permitting)."""
    ws_ = W["ws"]
    ws_.enter(place)
    ws_.store.save_npc(npc)
    st = ws_.store.load_place(place)
    st.residents = list(dict.fromkeys([*(st.residents or []), npc.id]))
    ws_.store.save_place(st)
    ws_.enter(place)


def until_here(test):
    """The clock moved on, half an hour at a time, until someone the test needs is here (their trade's hours and their day)."""
    ws_ = W["ws"]
    for _ in range(14 * 48):
        ws_.refresh_present()
        if any(test(n) for n in ws_.present):
            return True
        ws_.store.meta.minutes += 30
    return False


def inside(fn):
    """One operation of the scene's own, as the game opens one: the notes it shows are held to its commit."""
    ws = W["ws"]
    n0 = len(SHOWN)
    with actor.bind(ws.actor):
        with ws.operation("test", "f854") as op:
            fn()
    return page(n0), op.state


W = {}
g = simlib.campaign("first_time_notes_854", cls="warrior", seed=854, location="parth")
W["ws"] = ws = g.scene
ws.enter("parth")
ME = ws.acting
world = ws.world
check("(the character carries never: no lesson)", bool(ws.player.mentor.get("never")) and not ws.player.guild_rank, ws.player.mentor)
FEE = money.words(quests.G["joining_fee"])
N0_PARTH = TEXT["N0"].format(fee=FEE)

# ---- N0
got = play("I look around.")
check("N0: not in the square of a town with a hall", N0_PARTH not in got and N["N0"] not in row().get(ME, []), got)
ws.enter("tilted_plough")
got = play("I look around.")
check("N0: not in the town's inn", N0_PARTH not in got and N["N0"] not in row().get(ME, []), got)
ws.enter("willowmead")
got = play("I look around.")
check("N0: not in a village with no hall", N0_PARTH not in got and N["N0"] not in row().get(ME, []), got)
ws.player.guild_rank = "F"
ws.enter("guild_house")
got = play("I look around the hall.")
check("N0: not for a member", N0_PARTH not in got and N["N0"] not in row().get(ME, []), got)
ws.player.guild_rank = ""
ws.store.save_player(ws.player)
check("(the clerk is at the hall)", until_here(lambda n: n.role == "guild_clerk"), [(n.id, n.role) for n in ws.present])
got = play("I look around the hall.")
check("N0: in the hall itself, with no rank: shown word for word", got.count(N0_PARTH) == 1, got)
check("...marked as shown for the character, by id", N["N0"] in row().get(ME, []), row())
got = play("I look around the hall again.")
check("...and the next turn there shows it no more", N0_PARTH not in got, got)
coins0 = ws.player.character.coins
play("I join the guild.", [{"kind": "join_guild"}])
paid = coins0 - ws.player.character.coins
check("N0: the fee it names is the fee the clerk then takes", ws.player.guild_rank == "F" and money.words(paid) == FEE, (paid, FEE, ws.player.guild_rank))

# ---- N0 through a pane's command
ws.player.guild_rank = ""
ws.store.save_player(ws.player)
forget(N["N0"])
ws.enter("guild_house")
n0 = len(SHOWN)
ws.play("#quests")
got = page(n0)
ops = [o for o in ws.line_ops if o.kind.startswith("command:")]
check("N0: a pane's command run in the hall shows it at its end, marked in the command's own operation",
      got.count(N0_PARTH) == 1 and N["N0"] in row().get(ME, []) and ops and ops[-1].state == "committed", (got, [o.kind for o in ws.line_ops]))
got = play("I look around the hall.")
check("...and the next typed line shows it no more", N0_PARTH not in got, got)
ws.player.guild_rank = "F"
ws.store.save_player(ws.player)

# ---- N1
greywood = world.places["greywood"]
walk = clock.walk_words(world.path("parth", "greywood")[1])


def post(title, place, kind="hunt", creature="wolf", count=3):
    q = quests._quest(kind, "F", title, ws.minutes, place=place, creature=creature, count=count)
    gs = ws.store.load_place("guild_house")
    gs.board, gs.board_day = [q], clock.day(ws.minutes)
    ws.store.save_place(gs)
    return q


def take(title, place, **k):
    q = post(title, place, **k)
    got = play(f"I take the contract {title}.", [{"kind": "accept_quest", "item": "1"}])
    return got, any(str(x["id"]) == str(q["id"]) for x in W["ws"].player.quests)


in_town = next(p.id for p in world.places.values() if p.parent == "parth" and p.id != "guild_house")
got, held = take("Rats in the cellar", in_town)
check("(a contract in the town itself is taken)", held, got)
check("N1: a contract in the town itself shows nothing, and leaves it owed", not any("Contracts held" in t or "#quests" in t for t in got)
      and N["N1"] not in row().get(ME, []), (got, row()))
ws.player.quests = []
ws.store.save_player(ws.player)
got, held = take("Hunt 3 wolves in the Greywood", "greywood")
want = TEXT["N1t"].format(place="The Greywood", walk=walk, town="Parth")
check("(the hunt in the Greywood is taken)", held, got)
check("N1: a contract elsewhere shows it in the terminal's words, the place opening with a capital", got.count(want) == 1, (want, got))
check("...marked, and the next contract taken shows it no more", N["N1"] in row().get(ME, []), row())
ws.player.quests = [q for q in ws.player.quests if q.get("place") == "greywood"]
ws.store.save_player(ws.player)
forget(N["N1"])
console.channel().windowed = True
got, held = take("Hunt 2 boars in the Greywood", "greywood", creature="boar" if "boar" in world.bestiary else "wolf", count=2)
console.channel().windowed = False
want_w = TEXT["N1"].format(place="The Greywood", walk=walk, town="Parth")
check("N1: in the window, the window's words", held and got.count(want_w) == 1, (want_w, got))
doubled = [m for m in range(0, 30000, 5) if sum(TEXT[k].format(place="X", walk=clock.walk_words(m), town="Y").count(w)
                                                  for k in ("N1", "N1t") for w in ("on foot", "on the road")) > 2]
check("N1: the walk's words say the means once at most, for every distance", not doubled, doubled[:3])
ws.player.quests = [q for q in ws.player.quests if q["title"] == "Hunt 3 wolves in the Greywood"]
ws.store.save_player(ws.player)

# ---- N2
SOUGHT = []
real_roll = encounters.roll


def no_fight(store, world_, place_id, chance, rng, seek="", *a, **k):
    SOUGHT.append(seek)
    return None


encounters.roll = no_fight
quarry = notes.quarry_word(world, "wolf")
ws.enter("greywood")
got = play("I look around.")
want = TEXT["N2"].format(quarry=quarry)
check("N2: a turn that ends in the hunt's place, holding the hunt, shows it", got.count(want) == 1, (want, got))
got = play("I look around again.")
check("...once", want not in got, got)
SOUGHT.clear()
play(f"search for {quarry}", [{"kind": "search", "seek": quarry}])
roster = encounters.ensure_roster(ws.store, world, "greywood")
check("N2: its phrase typed back is a search for that word, and the search's matching finds the quarry's kind",
      SOUGHT and SOUGHT[-1] == quarry and "wolf" in encounters.matching(world, roster, SOUGHT[-1]), (SOUGHT, roster))
lost = [c for c in world.bestiary if c not in encounters.matching(world, [c], notes.quarry_word(world, c))]
check("N2: for every creature a hunt or bounty can name, the word the note gives finds it", not lost, lost)
# taking the hunt while standing there: a personal request, the one way to take a hunt in its place
forget(N["N2"])
ws.player.quests = []
ws.store.save_player(ws.player)
hunter = NPC(id="hunter854", name="Wenna Pike", people="human", role="hunter", location="greywood", tier="known")
resident(hunter, "greywood")
until_here(lambda n: n.id == hunter.id)
asked = quests._quest("hunt", "F", "Wolves at my traps", ws.minutes, guild=False, issuer=hunter.id, issuer_name=hunter.name,
                      place="greywood", creature="wolf", count=2)
simlib.offer(ws.store, hunter.id, "request", dict(asked), who=ME)
here = any(n.id == hunter.id for n in ws.present)
got = play("Yes, I'll take care of the wolves.", [{"kind": "accept_quest", "target": hunter.id}])
check("(the hunter is here and her request is taken)", here and any(q["title"] == "Wolves at my traps" for q in ws.player.quests),
      ([n.id for n in ws.present], [q["title"] for q in ws.player.quests]))
check("N2: taking a hunt while standing in its place shows it at that turn's end", got.count(want) == 1, got)
check("...and a personal request shows no N1 (it publishes no ContractTaken)", not any("Contracts held" in t or "#quests" in t for t in got), got)
encounters.roll = real_roll

# ---- the fights
STATE = {"intent": {"kind": "defend"}}
stub.a_CombatIntent = lambda u, k: STATE["intent"]
from engine import leveling                                                                          # noqa: E402
leveling.level_up(ws.player.character, 5)
oda = NPC(id="mill854", name="Oda Brennan", people="human", role="miller", location="greywood", epithet="an aproned woman", tier="known")
ws.store.save_npc(oda)
BRAM = {"id": "h854", "name": "Bram Voss", "role": "fighter", "level": 3}
ODA = {"id": f"npc_{oda.id}", "name": oda.name, "role": "fighter", "level": 3, "blurb": "Oda Brennan, miller", "npc": oda.id, "event": "t854"}
LOOK = "an aproned woman"


def pack(n=0):
    ws_ = W["ws"]
    inv = ws_.player.character.inventory
    inv[:] = [i for i in inv if i.good not in ("healing_draught", "bandage")]
    if n:
        inv.append(inventory.make_good("healing_draught", n))
    ws_.store.save_player(ws_.player)


def drafts():
    return inventory.count_of(W["ws"].player.character.inventory, good="healing_draught")


def fx():
    return W["ws"].combat.fight


def put(fn):
    """A change to the fight as it stands, saved as the game saves it, so the next line reads it."""
    ws_ = W["ws"]
    fn(ws_.combat.fight)
    ws_.store.save_combat(ws_.combat.to_json())


def hurt(fid, share=0.5):
    put(lambda f: setattr(f.get(fid), "hp", f.get(fid).max_hp * share))


def begin(party=(), duel="", kind="wolf", second=""):
    ws_ = W["ws"]
    ws_.player.party = [dict(m) for m in party]
    ws_.store.save_player(ws_.player)
    beast = world.bestiary[kind]
    kinds = [beast, world.bestiary[second or kind]]
    foes = [combat.fighter_from_creature(b, 2, "normal", f"e{i}", f"{b.name} {i}", "near") for i, b in zip((1, 2), kinds)]
    for e in foes:
        e.behaviors["fearless"] = 1
        e.hp = e.max_hp = 10 ** 5
        e.always_miss = True
    n0 = len(SHOWN)
    ws_.combat = cs.CombatScene.begin(ws_, beast, foes, "It is on you:", duel=duel)
    ws_.store.save_combat(ws_.combat.to_json())
    for a in ws_.combat.fight.allies():
        a.max_hp = a.hp = 10 ** 4
    ws_.store.save_combat(ws_.combat.to_json())
    return ws_.combat.fight, page(n0)


def round_(line="I guard.", intent=None, who=""):
    """A line played in the fight: (the notes shown, whether a round passed)."""
    ws_ = W["ws"]
    STATE["intent"] = intent or {"kind": "defend"}
    f = ws_.combat.fight
    r0, n0 = f.round, len(SHOWN)
    if who:
        ws_.combat.turn(line, who=who)
    else:
        ws_.play(line)
    return page(n0), ws_.combat is not None and ws_.combat.fight.round != r0


def end_fight():
    ws_ = W["ws"]
    if ws_.combat is not None:
        ws_.combat = None
        ws_.store.save_combat(None) if hasattr(ws_.store, "save_combat") else None


def clear_round_items():
    def clear(f):
        f.item_round = 0
        f.player.counters.pop("items_used", None)
        f.player.counters.pop("items_round", None)
    put(clear)


# ---- N3, N4: a first fight, no one beside the character
pack(0)
f, got = begin()
want3 = TEXT["N3"].format(foe="wolf")
check("N3: the opening of a first fight shows it, naming a foe of the fight by its kind", got.count(want3) == 1
      and "wolf" in encounters.matching(world, [e.creature for e in f.enemies()], "wolf"), got)
check("N6: not with no one beside the character", not any(t.startswith("Someone fighting alongside") for t in got), got)
got, passed = round_()
check("(a round passes and the character is unhurt)", passed and fx().player.hp == fx().player.max_hp, (fx().player.hp, fx().player.max_hp))
check("N4: not when unhurt", not any(t.startswith("Using an item") for t in got), got)
hurt("player")
got, _ = round_()
check("(the character is hurt at the round's end)", fx().player.hp < fx().player.max_hp)
check("N4: not when hurt and carrying nothing that heals", not any(t.startswith("Using an item") for t in got), got)
pack(2)
got, _ = round_()
want4 = TEXT["N4"].format(item="healing draught")
check("N4: hurt, carrying, a foe standing: shown with the item in the pack", got.count(want4) == 1 and inventory.fight_healer(ws.player.character.inventory)
      is not None, got)
clear_round_items()
hp0, r0 = fx().player.hp, fx().round
got, passed = round_("use the healing draught", {"kind": "item", "item": "healing draught"})
check("N4: its phrase played as an item uses the draught and costs no round", not passed and fx().round == r0 and fx().player.hp > hp0
      and drafts() == 1, (fx().round, r0, fx().player.hp, hp0, drafts()))
hurt("player")
got, _ = round_()
check("...and is not shown again", want4 not in got, got)
for good in [g for g in inventory.GOODS.values() if g.combat and "health" in g.restores]:
    low = f"use the {good.name}"
    check(f"N4: 'use the {good.name}' holds an item verb and names a consumable (the words the fight looks for past an item; a lone "
          "line is routed by the model's reading, unmeasured here)", bool(__import__("re").search(cs.CombatScene.ITEM_VERBS, low))
          and ws.combat.names_consumable(low), low)
end_fight()

# the trial: no item note
forget(N["N4"])
f, got = begin(duel="A trial of rank, to the first clean blow.")
pack(2)
hurt("player")
got, _ = round_()
check("N4: not in a trial (a trial allows no items), hurt and carrying", not any(t.startswith("Using an item") for t in got)
      and N["N4"] not in row().get(ME, []), got)
check("N3: not at a second opening", want3 not in got)
end_fight()
f, got = begin()
hurt("player")
got, _ = round_()
check("...so it is owed, and the next fight's hurt round shows it", got.count(want4) == 1, got)
end_fight()

# ---- N5, N6: a hire beside the character, and a companion
f, got = begin([BRAM])
BR = "ally_h854"
want6 = TEXT["N6"].format(name="Bram", foe="wolf")
check("(Bram fights beside the character)", fx().get(BR) is not None)
check("N6: the opening of a fight beside someone who takes orders shows it, by the first name", got.count(want6) == 1, got)
got, passed = round_("Bram, attack the wolf")
check("N6: its line typed lands as Bram's order, at no round", fx().get(BR).order == "focus"
      and fx().get(BR).order_target in {e.id for e in fx().enemies()} and not passed, (fx().get(BR).order, passed))
comp = combat.fighter_from_creature(world.bestiary["wolf"], 2, "normal", "comp854", "Grey", "near")
comp.side = "ally"
comp.max_hp = comp.hp = 10 ** 4
put(lambda f: combat.enters(f, comp))
check("(the companion takes orders and cannot be handed an item)", combat.takes_orders(fx().get("comp854")) and not combat.takes_items(fx().get("comp854")))
pack(2)
hurt("comp854")
got, _ = round_()
check("N5: not for a hurt companion, whom the hand-over does not find", fx().get("comp854").hp < fx().get("comp854").max_hp
      and not any(t.startswith("An item can be handed") for t in got), got)
hurt(BR)
got, _ = round_()
want5 = TEXT["N5"].format(name="Bram", item="healing draught")
check("N5: a hurt hire, the pack holding a draught: shown by the first name", got.count(want5) == 1, got)
clear_round_items()
hp0, r0 = fx().get(BR).hp, fx().round
got, passed = round_("give Bram a healing draught", {"kind": "item", "item": "healing draught", "buff_for": BR})
check("N5: its line typed hands the draught to Bram, counts as the item used, at no round", fx().get(BR).hp > hp0 and not passed
      and fx().round == r0 and fx().player.counters.get("items_used") == 1 and drafts() == 1, (fx().get(BR).hp, hp0, passed, drafts()))
check("N6: not again at the next opening or round", not any(t.startswith("Someone fighting alongside") for t in got), got)
end_fight()

# ---- the look: an ally never named to the character
forget(N["N5"])
forget(N["N6"])
f, got = begin([ODA])
OD = "ally_npc_mill854"
want6 = TEXT["N6"].format(name="An aproned woman", foe="wolf")
check("N6 by look: the ally never named is given by the look, opening the line", got.count(want6) == 1 and not any("Oda" in t for t in got), got)
got, passed = round_("An aproned woman, attack the wolf")
check("...and the line typed with the look lands as her order, at no round", fx().get(OD).order == "focus" and not passed, (fx().get(OD).order, passed))
pack(2)
hurt(OD)
got, _ = round_()
want5 = TEXT["N5"].format(name=LOOK, item="healing draught")
check("N5 by look: given by the look, never the name", got.count(want5) == 1 and not any("Oda" in t for t in got), got)
clear_round_items()
hp0, r0 = fx().get(OD).hp, fx().round
got, passed = round_(f"give {LOOK} a healing draught", {"kind": "item", "item": "healing draught", "buff_for": OD})
check("...and the line typed with the look hands her the draught, at no round", fx().get(OD).hp > hp0 and not passed and drafts() == 1,
      (fx().get(OD).hp, hp0, passed))
end_fight()

# ---- N6 in a fight of two kinds: the kind it names is the kind the order goes to
forget(N["N6"])
f, got = begin([BRAM], second="boar")
put(lambda f: setattr(f, "focus", "e2"))
want6 = TEXT["N6"].format(name="Bram", foe="wolf")
check("(a wolf and a boar, the character's focus on the boar)", [combat.kind_word(world.bestiary, e) for e in fx().enemies()] == ["wolf", "boar"]
      and fx().focus == "e2", fx().focus)
check("N6 in a fight of two kinds names the first foe's kind", got.count(want6) == 1, got)
got, passed = round_("Bram, attack the wolf")
b = fx().get(BR)
check("...and its line typed lands the order on a foe of that kind, not on the focus", b.order == "focus" and b.order_target == "e1" and not passed,
      (b.order, b.order_target))
end_fight()

# ---- a look two allies share is no one's: N5 and N6 wait for an ally with a word of their own
forget(N["N5"])
forget(N["N6"])
smiths = [NPC(id=f"smith854{x}", name=n, people="human", role="blacksmith", location="greywood", tier="known")
          for x, n in (("a", "Hale Morrow"), ("b", "Jory Fenn"))]
for n_ in smiths:
    ws.store.save_npc(n_)
SMITHS = [{"id": f"npc_{n_.id}", "name": n_.name, "role": "fighter", "level": 3, "blurb": n_.name, "npc": n_.id, "event": "t854"} for n_ in smiths]
pack(2)
f, got = begin(SMITHS)
words = [combat.called(fx(), "player", a, short=True) for a in fx().allies()]
check("(two smiths never named, known by one word)", len(words) == 2 and words[0] == words[1], words)
check("N6: not shown with a word two allies share", not any(t.startswith("Someone fighting alongside") for t in got), got)
for a in list(fx().allies()):
    hurt(a.id)
got, _ = round_()
check("N5: nor for two hurt allies of one word", not any(t.startswith(("An item can be handed", "Someone fighting alongside")) for t in got)
      and N["N5"] not in row().get(ME, []) and N["N6"] not in row().get(ME, []), got)
end_fight()
f, got = begin(SMITHS + [BRAM])
check("N6: shown once an ally with a word of their own is there, naming that one", got.count(TEXT["N6"].format(name="Bram", foe="wolf")) == 1, got)
for a in list(fx().allies()):
    hurt(a.id)
got, _ = round_()
check("N5: likewise, naming that one", got.count(TEXT["N5"].format(name="Bram", item="healing draught")) == 1, got)
end_fight()

# ---- a reopen: nothing shown again
ws.player.party = []
g.store.save_player(ws.player)
W["ws"] = ws = g.reopen()
stub.a_CombatIntent = lambda u, k: STATE["intent"]
before = list(row().get(ME, []))
check("(every note of the seven has been shown to the character)", all(nid in before for nid in N.values()), before)
seen = []
ws.player.guild_rank = ""
ws.player.quests = [dict(asked)]
ws.store.save_player(ws.player)
encounters.roll = no_fight
for place in ("parth", "eldervale", "greywood"):
    ws.enter(place)
    seen += play("I look around.")
encounters.roll = real_roll
ws.player.guild_rank = "F"
ws.enter("guild_house")
until_here(lambda n: n.role == "guild_clerk")
seen += take("Hunt 3 wolves in the Greywood", "greywood")[0]
ws.enter("greywood")
for party in ([BRAM], [ODA]):
    pack(3)
    f, got = begin(party)
    seen += got
    hurt("player")
    for a in fx().allies():
        hurt(a.id)
    seen += round_()[0]
    end_fight()
OPENS = ("Anyone can read the board", "Contracts held", "#quests to see", "What a contract hunts", "A fight is played", "Using an item",
         "An item can be handed", "Someone fighting alongside")
again = [t for t in seen if any(o in t for o in OPENS)]
check("after a save and a reopen, across two towns, a hunt's place, a contract and two fights: none of the seven is shown again",
      not again and row().get(ME) == before, (again, row().get(ME), before))

# ---- doc 45 rule 8
ws.enter("guild_house")
second = simlib.stood_beside(ws, "second", guild_rank="F", location="guild_house")
forget(N["N0"])
ws.player.guild_rank = ""
got, state = inside(lambda: notes.at_turn_end(ws, "second"))
check("rule 8, N0: not shown for a second character with a rank, in the hall", state == "committed" and not got and "second" not in row(), (got, row()))
got, state = inside(lambda: notes.at_turn_end(ws, ME))
check("...and owed to the scene's own character, who has none: shown for them alone", got.count(N0_PARTH) == 1 and N["N0"] in row().get(ME, [])
      and "second" not in row(), (got, row()))
second.guild_rank, second.location = "", "willowmead"
forget(N["N0"])
got, state = inside(lambda: notes.at_turn_end(ws, "second"))
check("rule 8, M: a second with no rank in a village with no hall, the first in the hall: not shown for the second", not got and "second" not in row(),
      (got, row()))
del ws.player_of
forget(N["N0"])
ws.player.guild_rank = "F"
ws.store.save_player(ws.player)

second = simlib.stood_beside(ws, "second", mentor={"never": True}, guild_rank="F")
c2 = second.character
c2.name = "Vessa Moor"
c2.inventory = [inventory.make_good("healing_draught", 2)]
real_service_of = cs.service_of


def two_fighters(ws_, dice=None):
    s = real_service_of(ws_, dice)
    s.characters = [ws_.player.character, c2]
    return s


rec = ws.store.load_npc(oda.id)
regard.own(rec, ME).name_known = True                      # the first has her name; the second never had it
ws.store.save_npc(rec)
forget(N["N6"])
ws.enter("greywood")
cs.service_of = two_fighters
try:
    pack(2)
    f, got = begin([ODA])
    check("(the fight holds a fighter for each character)", [c.id for c, _ in ws.combat.service.cast(f)] == [ME, "second"], f.players)
    mine6, theirs6 = TEXT["N6"].format(name="Oda", foe="wolf"), TEXT["N6"].format(name="An aproned woman", foe="wolf")
    r = row()
    check("rule 8, N3: owed to the second apart: shown once for them, marked for them alone",
          got.count(want3) == 1 and N["N3"] in r.get("second", []) and r.get(ME, []).count(N["N3"]) == 1, (got, r))
    check("rule 8, M: two characters who know one ally by different words are each shown their own N6, on the one page",
          got.count(mine6) == 1 and got.count(theirs6) == 1 and N["N6"] in r.get("second", []) and N["N6"] in r.get(ME, []), got)
    hurt("second")
    hurt(OD)
    got, _ = round_("I guard.", who="second")
    r = row()
    check("rule 8, N4 and N5: the second, hurt beside a hurt ally with a draught of their own, is told neither: an item's use reads the "
          "scene's own character's pack", not any(t.startswith(("Using an item", "An item can be handed")) for t in got)
          and N["N4"] not in r.get("second", []) and N["N5"] not in r.get("second", []), (got, r))
    forget(N["N4"])
    forget(N["N5"])
    hurt("player")
    hurt(OD)
    got, _ = round_("I guard.")
    check("...while the scene's own character, hurt, is told both from their own pack, the ally by the name they have",
          got.count(want4) == 1 and got.count(TEXT["N5"].format(name="Oda", item="healing draught")) == 1, got)
    # the viewer, asked for an acting character the cast does not hold
    n0 = len(crashlog.SESSION)
    cs.service_of = lambda ws_, dice=None: (lambda s: (setattr(s, "characters", [c2]), s)[1])(real_service_of(ws_, dice))
    seen_by = ws.combat.viewer()
    rec_ = [e for e in crashlog.SESSION[n0:] if e.get("where") == "fight viewer"]
    check("P: a viewer asked for an acting character the cast does not hold records the fault, and falls back to the first fighter",
          len(rec_) == 1 and seen_by == f.players[0], (seen_by, [e.get("where") for e in crashlog.SESSION[n0:]]))
finally:
    cs.service_of = real_service_of
    del ws.player_of
end_fight()

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
