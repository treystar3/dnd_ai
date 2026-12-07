"""(f851) A note that teaches a rule is shown once to each character, from a table in data (docs/design/48 row M2a; the owner,
2026-11-25: "What a player must be told to play is the game's note, shown once to each character"). The table is
data/rules/notes.yaml: a row hangs on a Deed by its class name or on a moment of a fight read for one fighter (the opening, a
round's end, the fight's end), names the reading in engine/notes.py that must hold, and holds its words with the slots that reading
fills. What a character has been shown is theirs, by id, in the campaign's row, written in the operation that shows the note.
Held here, through the real turn where the game has one:
- a note of the test's own on a deed published through notice: shown once, in the turn's record, through the gate; a second deed
  shows nothing; after a save and a reopen it is still not shown again; the operation rolled back leaves it owed;
- a note of the test's own on each of the three fight moments; a round's end rolled back leaves its note owed;
- a reading that does not hold shows nothing and marks nothing;
- the skinning note: in the table word for word, shown on the first win that leaves something to work, not on the second such win,
  not on a win with nothing to work, and not on a trial;
- the startup check refuses an unknown hang, an unknown reading, a slot the reading does not fill, a dash, two rows with one text;
- an id the table no longer holds is dropped from the row when it is next written, and the skinning note's id is kept;
- rule 8 (doc 45): a deed by a second character shows the note for them, the row holds it under their id and nothing new under the
  scene's own, and the note is still owed to the scene's own character; a fight given a second character owes each fighter's
  character the fight's notes apart, at the opening, a round's end and the end.
Run: python tools/sim/first_notes_851_test.py"""
import json
import sys
from dataclasses import dataclass, field
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 851)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config                                                                                        # noqa: E402
from core import paths                                                                               # noqa: E402
from ui import console                                                                               # noqa: E402
console.put("status_block", lambda *a, **k: None)
console.put("combat_state", lambda *a, **k: False)
console.put("combat_panel", lambda *a, **k: None)
from engine import actor, combat, domain_events as de, loot                                         # noqa: E402
from llm.gateway import LLMError                                                                     # noqa: E402
from scenes import combat_scene as cs                                                                # noqa: E402
config.TURN_LOG = True
config.TURN_LOG_PATH = "turns_851.jsonl"
LOG = paths.written(config.TURN_LOG_PATH)

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


try:
    from engine import notes
except ImportError as e:
    notes = None
    check("the first-time notes have their module (engine/notes.py) and their table (data/rules/notes.yaml)", False, e)
    print("\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)


@dataclass(frozen=True)
class Rang851(de.Deed):
    """A deed of the test's own, which no reaction takes."""
    kind: str = field(init=False, default="rang_851")


T_DEED = "A note of the test's own, on the_test_deed."
T_DEED_PAGE = "A note of the test's own, on the test deed."      # as the gate mends it
T_DEED2 = "A second note of the test's own, on a deed."
T_NEVER = "A note whose reading never holds."
T_OPEN = "A note of the test's own, as a fight opens."
T_ROUND = "A note of the test's own, at a round's end."
T_END = "A note of the test's own, at a fight's end."
T_BOTH = "A note owed to both, as a fight opens."
T_ROUND2 = "A second note of the test's own, at a round's end."
T_PRUNE = "A note that writes the row again."
SKIN_TODAY = "The fallen can be {remains}. Say so if you want to."      # scenes/combat_scene.py before f851, word for word

notes.READINGS["never_851"] = (lambda *a, **k: None, ())
for _nid in [k for k in notes.NOTES if k != "skinning"]:      # (f854) the table's other notes are first_time_notes_854_test's
    del notes.NOTES[_nid]


def plant(nid, hang, text, reads="always"):
    notes.NOTES[nid] = {"hangs": hang, "reads": reads, "text": text}


def shown_notes(n0=0):
    return [t for k, t in SHOWN[n0:] if k == "note"]


def row():
    return W["ws"].store.load_notes_shown()


def rows():
    return [json.loads(x) for x in LOG.read_text(encoding="utf-8").splitlines() if x.strip()] if LOG.exists() else []


# ---- the table and its check
real = notes.NOTES.get("skinning") or {}
check("the skinning note is a row of the table, its words as they were, hung on a fight's end and read by what can be worked",
      real.get("text") == SKIN_TODAY and real.get("hangs") == "fight_end" and real.get("reads") == "can_be_worked", real)
check("...and the reading fills its one slot", notes.READINGS.get("can_be_worked", (None, ()))[1] == ("remains",), notes.READINGS.get("can_be_worked"))
from engine import data_check                                                                        # noqa: E402
check("the table passes the startup check, which check() runs", hasattr(data_check, "notes_problems") and data_check.notes_problems() == []
      and "notes_problems()" in open("engine/data_check.py", encoding="utf-8").read())
ok_row = {"hangs": "Harvested", "reads": "always", "text": "A fine note."}
for label, T, word in (("an unknown hang", {"a": {**ok_row, "hangs": "Juggled"}}, "hang"),
                       ("an unknown reading", {"a": {**ok_row, "reads": "guessed"}}, "reading"),
                       ("a slot the reading does not fill", {"a": {**ok_row, "text": "The fallen can be {remains}."}}, "remains"),
                       ("a dash", {"a": {**ok_row, "text": "A note — with a dash."}}, "dash"),
                       ("an empty text", {"a": {**ok_row, "text": " "}}, "text"),
                       ("two rows with one text", {"a": dict(ok_row), "b": dict(ok_row)}, "same"),
                       ("a hang that is a list", {"a": {**ok_row, "hangs": ["Harvested"]}}, "hang"),
                       ("a reading that is a mapping", {"a": {**ok_row, "reads": {"always": 1}}}, "reading")):
    got = data_check.notes_problems({"notes": T}) if hasattr(data_check, "notes_problems") else []
    check(f"the startup check refuses {label}", bool(got) and any(word in g for g in got), got)
check("...and passes a row that hangs on a Deed class that exists, read by a reading that exists",
      hasattr(data_check, "notes_problems") and data_check.notes_problems({"notes": {"a": ok_row}}) == [])
check("the table's words are wording (a reword moves the words digest alone)",
      "rules/notes.yaml" in open("data/rules/wording.yaml", encoding="utf-8").read())

# ---- 1. a note on a deed: shown once, through the gate, in the turn's record
W = {}
g = simlib.campaign("first_notes_851", cls="warrior", seed=851, location="parth")
W["ws"] = ws = g.scene
ws.enter("parth")
plant("t_deed", "Rang851", T_DEED)
plant("t_never", "Rang851", T_NEVER, reads="never_851")


def with_deed(ws, by=""):
    """The scene's look, which also publishes the test's deed through notice: a deed inside the real turn."""
    real_look = type(ws).on_look

    def look(intent, text):
        real_look(ws, intent, text)
        ws.notice(Rang851(minute=ws.minutes, place=ws.player.location, by=by))
    ws.on_look = look


with_deed(ws)
stub.plan = [{"kind": "look"}]
n0, r0 = len(SHOWN), len(rows())
ws.play("I look around.")
got = shown_notes(n0)
rec = [s.get("text") for x in rows()[r0:] for s in x.get("shown") or [] if s.get("kind") == "note"]
check("a note on a deed is shown as the deed is done, through the gate (a code made a word)", got.count(T_DEED_PAGE) == 1 and T_DEED not in got, got)
check("...in the turn's record as the page had it", T_DEED_PAGE in rec, rec)
check("...and kept as shown, under the scene's own character's id", row() == {ws.acting: ["t_deed"]}, row())
check("a reading that does not hold shows nothing and marks nothing", T_NEVER not in got and "t_never" not in json.dumps(row()), (got, row()))
n0 = len(SHOWN)
ws.play("I look around again.")
check("a second such deed shows nothing", T_DEED_PAGE not in shown_notes(n0), shown_notes(n0))

# the operation rolls back: the note is owed again
plant("t_deed2", "Rang851", T_DEED2)
n0 = len(SHOWN)
with actor.bind(ws.actor):
    with ws.operation("test", "rolled back") as op:
        ws.notice(Rang851(minute=ws.minutes, place=ws.player.location))
        raise LLMError("the model failed")
check("an operation rolled back shows its note nowhere and leaves the row as it was",
      op.state == "rolled_back" and T_DEED2 not in shown_notes(n0) and row() == {ws.acting: ["t_deed"]}, (op.state, shown_notes(n0), row()))
with actor.bind(ws.actor):
    with ws.operation("test", "stands") as op:
        ws.notice(Rang851(minute=ws.minutes, place=ws.player.location))
check("...so the note is owed, and the next such deed that stands shows it", op.state == "committed" and shown_notes(n0).count(T_DEED2) == 1
      and row() == {ws.acting: ["t_deed", "t_deed2"]}, (shown_notes(n0), row()))
plant("t_deed3", "Rang851", "A third note of the test's own, on a deed.")
n0, before = len(SHOWN), row()
with actor.bind(ws.actor):
    with ws.operation("test", "no one's deed") as op:
        ws.session.bus.publish(Rang851(minute=ws.minutes, place=ws.player.location))
check("a deed that names no character (published past notice) shows nothing and marks nothing",
      not shown_notes(n0) and row() == before, (shown_notes(n0), row()))

# ---- rule 8: a deed by a second character
n0 = len(SHOWN)
with actor.bind(ws.actor):
    with ws.operation("test", "the second's deed") as op:
        ws.notice(Rang851(minute=ws.minutes, place=ws.player.location, by="second"))
r = row()
check("rule 8: a deed by a second character shows the notes owed to them, each once",
      shown_notes(n0).count(T_DEED_PAGE) == 1 and shown_notes(n0).count(T_DEED2) == 1 and shown_notes(n0).count("A third note of the test's own, on a deed.") == 1,
      shown_notes(n0))
check("...the row holds them under the second's id, and nothing new under the scene's own",
      r.get("second") == ["t_deed", "t_deed2", "t_deed3"] and r.get(ws.acting) == ["t_deed", "t_deed2"], r)
n0 = len(SHOWN)
with actor.bind(ws.actor):
    with ws.operation("test", "the first's deed") as op:
        ws.notice(Rang851(minute=ws.minutes, place=ws.player.location))
check("...and the note is still owed to the scene's own character: shown when read for them, and for them alone",
      shown_notes(n0) == ["A third note of the test's own, on a deed."] and row().get(ws.acting) == ["t_deed", "t_deed2", "t_deed3"]
      and row().get("second") == ["t_deed", "t_deed2", "t_deed3"], (shown_notes(n0), row()))

# ---- after a save and a reopen, it is still not shown again
g.store.save_player(ws.player)
W["ws"] = ws = g.reopen()
with_deed(ws)
n0 = len(SHOWN)
ws.play("I look around once more.")
check("after a save and a reopen the deed's note is not shown again", T_DEED_PAGE not in shown_notes(n0) and row().get(ws.acting) == ["t_deed", "t_deed2", "t_deed3"],
      (shown_notes(n0), row()))

# ---- 2. the fight's moments; the trial; the skinning note
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": next((e.id for e in W["ws"].combat.fight.enemies()), "")}
from engine import leveling                                                                          # noqa: E402
leveling.level_up(ws.player.character, 5)
ws.store.save_player(ws.player)


def begin(ws, kind="wolf", n=1, hp=None, duel=""):
    beast = ws.world.bestiary[kind]
    foes = [combat.fighter_from_creature(beast, 2, "normal", f"e{i}", f"{beast.name} {i}", "near") for i in range(1, n + 1)]
    for e in foes:
        e.behaviors["fearless"] = 1
        if hp is not None:
            e.hp = e.max_hp = hp
    ws.combat = cs.CombatScene.begin(ws, beast, foes, "It is on you:", duel=duel)
    ws.store.save_combat(ws.combat.to_json())
    return ws.combat.fight


def finish_off(ws, line="I strike at it."):
    """The foes one blow from the end, and rounds typed until the fight is over: (over, the fight as its last round left it)."""
    for e in ws.combat.fight.enemies():
        e.hp = 1
    ws.store.save_combat(ws.combat.to_json())
    W.pop("won", None)
    for _ in range(30):
        if ws.combat is None:
            break
        ws.play(line)
    return ws.combat is None, W.get("won") or W.get("ended")


real_victory, real_close = cs.CombatScene.victory, cs.CombatScene.finish_duel


def victory(self, *a, **k):                                  # the fight as its won end found it, for the test to read
    W["won"] = self.fight
    return real_victory(self, *a, **k)


def finish_duel(self, *a, **k):
    W["ended"] = self.fight
    return real_close(self, *a, **k)


cs.CombatScene.victory, cs.CombatScene.finish_duel = victory, finish_duel


plant("t_open", "fight_opening", T_OPEN)
plant("t_end", "fight_end", T_END)

# the trial first: its opening is a fight's opening, its end is no fight's end
n0 = len(SHOWN)
f = begin(ws, duel="A trial of rank, to the first clean blow.", hp=400)
check("a note on a fight's opening is shown as it opens (a trial's too)", shown_notes(n0).count(T_OPEN) == 1 and "t_open" in row().get(ws.acting, []),
      (shown_notes(n0), row()))
won, f = finish_off(ws)
check("(the trial is over)", won and f is not None and f.duel, ws.combat)
check("a trial shows no note of a fight's end: not the test's own, not the skinning note",
      T_END not in shown_notes(n0) and not any(t.startswith("The fallen can be") for t in shown_notes(n0)) and "t_end" not in row().get(ws.acting, []),
      shown_notes(n0))

# a fight with nothing to work: its end shows the test's own note, never the skinning note; a round's end rolled back
n0 = len(SHOWN)
f = begin(ws, "bandit", hp=400)
check("a fight's opening note is not shown at the next opening", T_OPEN not in shown_notes(n0), shown_notes(n0))
plant("t_round", "round_end", T_ROUND)
real_show = cs.CombatScene.show
FAIL = {"n": 1}


def failing_show(self, *a, **k):
    if FAIL["n"]:
        FAIL["n"] -= 1
        raise RuntimeError("a fault after the round's end (f851 test)")
    return real_show(self, *a, **k)


cs.CombatScene.show = failing_show
n1 = len(SHOWN)
ws.play("I strike at it.")
cs.CombatScene.show = real_show
check("(the round failed on the game's own fault after its end was read)", bool(ws.line_failed) and FAIL["n"] == 0, [o.kind for o in ws.line_ops])
check("a round's end rolled back shows its note nowhere and leaves it unmarked", T_ROUND not in shown_notes(n1) and "t_round" not in row().get(ws.acting, []),
      (shown_notes(n1), row()))
n1 = len(SHOWN)
ws.play("I strike at it.")
check("...so it is owed, and the next round's end shows it, once", shown_notes(n1).count(T_ROUND) == 1 and "t_round" in row().get(ws.acting, []),
      (shown_notes(n1), row()))
n1 = len(SHOWN)
ws.play("I strike at it.")
check("...and the round after shows it no more", T_ROUND not in shown_notes(n1), shown_notes(n1))
n1 = len(SHOWN)
won, f = finish_off(ws)
check("(the fight with the bandit is won, and nothing of the fallen can be worked)", won and f.over == "victory"
      and not any(loot.has_remains(e) for e in f.fighters if e.side == "enemy" and not e.alive), f.over)
check("a note on a fight's end is shown as a fight is won", shown_notes(n1).count(T_END) == 1 and "t_end" in row().get(ws.acting, []), (shown_notes(n1), row()))
check("...a win with nothing to work shows no skinning note", not any(t.startswith("The fallen can be") for t in shown_notes(n1)), shown_notes(n1))
check("...and marks none", "skinning" not in row().get(ws.acting, []), row())

# wolves: the first win that leaves something to work shows the skinning note, with its words of today
n1 = len(SHOWN)
f = begin(ws, "wolf", n=2)
won, f = finish_off(ws)
fallen = [e for e in f.fighters if e.side == "enemy" and not e.alive and loot.has_remains(e)]
want = SKIN_TODAY.format(remains=loot.remains_words(fallen))
check("(the wolves are won, and something is left to work)", won and fallen, [(e.name, e.alive) for e in f.fighters])
check("the first win that leaves something to work shows the skinning note, in its words of today", shown_notes(n1).count(want) == 1, (want, shown_notes(n1)))
check("...marked as shown for the character, and the fight's end note not again", "skinning" in row().get(ws.acting, []) and T_END not in shown_notes(n1),
      (row(), shown_notes(n1)))
n1 = len(SHOWN)
f = begin(ws, "wolf", n=1)
won, f = finish_off(ws)
check("(a second wolf is won, something left to work)", won and any(loot.has_remains(e) for e in f.fighters if e.side == "enemy" and not e.alive))
check("the second such win by the same character shows no skinning note (once to each character, the owner's change)",
      not any(t.startswith("The fallen can be") for t in shown_notes(n1)), shown_notes(n1))

# ---- 3. rule 8 in a fight: a second character fights beside the first
second = simlib.stood_beside(ws, "second")              # the scene serves the second's record by id, as a fight's line needs
c2 = second.character
c2.name = "Vessa"
real_service_of = cs.service_of


def two_fighters(ws_, dice=None):
    s = real_service_of(ws_, dice)
    s.characters = [ws_.player.character, c2]
    return s


plant("t_both", "fight_opening", T_BOTH)
plant("t_round2", "round_end", T_ROUND2)
cs.service_of = two_fighters
try:
    first0 = list(row().get(ws.acting, []))
    n1 = len(SHOWN)
    f = begin(ws, "wolf", n=2, hp=400)
    check("(the fight holds a fighter for each character)", [c.id for c, _ in ws.combat.service.cast(f)] == [ws.acting, "second"], f.players)
    r = row()
    check("rule 8, the opening: a note owed to the second alone is shown for them, and marked for them alone",
          shown_notes(n1).count(T_OPEN) == 1 and "t_open" in r.get("second", []), (shown_notes(n1), r))
    check("...a note owed to both is shown once on the page, and marked for each",
          shown_notes(n1).count(T_BOTH) == 1 and "t_both" in r.get("second", []) and "t_both" in r.get(ws.acting, []), (shown_notes(n1), r))
    check("...and the scene's own character's row gained only what was owed to them", r.get(ws.acting) == first0 + ["t_both"], (r.get(ws.acting), first0))
    n1 = len(SHOWN)
    ws.combat.turn("I strike at the wolf.", who="second")
    r = row()
    check("rule 8, a round's end: the second's line shows the round's notes owed to them, marked for them",
          shown_notes(n1).count(T_ROUND) == 1 and shown_notes(n1).count(T_ROUND2) == 1 and "t_round2" in r.get("second", []) and "t_round" in r.get("second", []),
          (shown_notes(n1), r))
    check("...the scene's own character's row as it was, the note still owed to them", "t_round2" not in r.get(ws.acting, []), r)
    n1 = len(SHOWN)
    ws.combat.turn("I strike at the wolf.")
    check("...and their own line's round shows it for them, once", shown_notes(n1).count(T_ROUND2) == 1 and T_ROUND not in shown_notes(n1)
          and "t_round2" in row().get(ws.acting, []), (shown_notes(n1), row()))
    n1 = len(SHOWN)
    for e in ws.combat.fight.enemies():
        e.hp = 1
    for _ in range(30):
        if ws.combat is None:
            break
        ws.combat.turn("I strike at the wolf.")
    r = row()
    check("rule 8, the end: the second is shown the fight's end notes owed to them (the test's own and the skinning note), once each",
          ws.combat is None and shown_notes(n1).count(T_END) == 1 and sum(t.startswith("The fallen can be") for t in shown_notes(n1)) == 1
          and "t_end" in r.get("second", []) and "skinning" in r.get("second", []), (shown_notes(n1), r))
finally:
    cs.service_of = real_service_of
    del ws.player_of

# ---- 4. an id the table no longer holds is dropped when the row is next written; the skinning note's is kept
del notes.NOTES["t_deed"]
plant("t_prune", "Rang851", T_PRUNE)
with actor.bind(ws.actor):
    with ws.operation("test", "prune") as op:
        ws.notice(Rang851(minute=ws.minutes, place=ws.player.location))
r = row()
check("an id the table no longer holds is dropped from every character's row when it is next written",
      "t_prune" in r.get(ws.acting, []) and not any("t_deed" in ids for ids in r.values()), r)
check("...and the skinning note's id, the game's own, is kept", "skinning" in r.get(ws.acting, []) and "skinning" in r.get("second", []), r)
check("the row holds only ids of the table", all(i in notes.NOTES for ids in r.values() for i in ids), r)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
