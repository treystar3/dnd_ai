"""(f915) A repair drops only what it emptied (docs/design/84_phone_trial_fixes.md, B2). On a marked line, scrub_markup takes the
player's *asterisk* actions out of the words said, and a talk left with no words by that goes: its words were only an action. It used
to drop every wordless talk on a marked line, so a talk the reader left without speech, its words in quotes on the line, was lost
before anyone heard it (the owner's phone play of 2026-12-10: a whispered question to the guild master went, and the other man
answered). A talk that was wordless before the scrub is left as read; at speaking time markup.spoken gives it the line's quoted words,
each quoted span said once: a span another step of the line says is that step's, and a talk with none left is wordless.
Held, away from the owner's line, with the inn's own people (who stay while the line's time passes): a line speaking to two people,
the second's words only in quotes, once in straight quotes and once in curly; the second talk survives the repairs, wordless as read,
and in the turn each listener is asked to answer their own words, in order; a talk whose speech was only an *asterisk action* is still
dropped, with or without its asterisks, and only the other is answered; both talks quoted, the wordless one second and then first,
each listener asked to answer only their own words and the step's record of what was said (scenes/world.py said_aloud) holding only
those; a wordless talk whose only quoted span another step says is wordless; and a wordless talk marked force on a marked line of
several steps, pinned as it runs now: it reaches forced_talk, spends one act ruling, and when the ruling changes nothing shows
act.yaml's unsettled line and is not answered.
Run: python tools/sim/repair_emptied_915_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 915)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import act, law
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


law.fights_back = lambda *a, **k: False
PLACE = "tilted_plough"
game = simlib.campaign("repair_emptied_915", seed=915, location=PLACE, minutes=700)
ws, store = game.scene, game.store
ws.enter(PLACE)
ROLE = {n.role: n.id for n in ws.present}
check("(the inn has its innkeeper, server and cook here)", {"innkeeper", "server", "cook"} <= set(ROLE), ROLE)
K, S, C = ROLE["innkeeper"], ROLE["server"], ROLE["cook"]
NAME = {pid: store.load_npc(pid).name.split()[0] for pid in (K, S, C)}

SAID: list = []                                       # (target, the words the step's record says were said), in order
HEARD: list = []                                      # (who, the words they are asked to answer)
FORCED: list = []                                     # the targets of talks that reached forced_talk
real_said, real_request, real_forced = type(ws).said_aloud, type(ws).talk_request, type(ws).forced_talk


def said_aloud(intent, text):
    out = real_said(ws, intent, text)
    SAID.append((getattr(intent, "target", None), out))
    return out


def talk_request(npc, who, speech, **k):
    HEARD.append((npc.id, speech))
    return real_request(ws, npc, who, speech, **k)


def forced_talk(intent, text):
    FORCED.append(intent.target)
    return real_forced(ws, intent, text)


ws.said_aloud, ws.talk_request, ws.forced_talk = said_aloud, talk_request, forced_talk


def once(rows):
    """One entry per step: a step's operation runs again after each model answer asked outside it (engine/asked.py), asking the same."""
    return [x for k, x in enumerate(rows) if k == 0 or rows[k - 1] != x]


def gather():
    ws.refresh_present()
    ws.end_conversation()


def repaired(text, plan):
    """The table's repairs on a fresh reading of the plan: the steps kept, each (kind, target, speech), and the rules that changed it."""
    gather()
    out = ws.repair(text, [A(**p) for p in plan])
    return [(a.kind, a.target, a.speech) for a in out], [r["rule"] for r in ws.repairs]


def played(text, plan):
    """The line through the real turn, the reader stood in for by the plan: (the step records of what was said, who was asked to
    answer what), one entry per step."""
    gather()
    SAID.clear(); HEARD.clear(); FORCED.clear(); SHOWN.clear()
    stub.plan = [dict(p) for p in plan]
    ws.turn(text)
    stub.plan = None
    return once(SAID), once(HEARD)


# ---- two people spoken to, the second's words only in quotes, the reader leaving that talk wordless
for quotes, (first, second), text, plan, words in (
        ("straight", (K, S),
         f'Evening, {NAME[K]}. I lean over to {NAME[S]} and keep my voice low "Is the mill road safe after dark?"',
         [{"kind": "talk", "target": K, "speech": f"Evening, {NAME[K]}."},
          {"kind": "talk", "target": S, "summary": f'Leaning in to ask {NAME[S]} "Is the mill road safe after dark?"'}],
         "Is the mill road safe after dark?"),
        ("curly", (C, K),
         f"Good to see you, {NAME[C]}. Then I bend close to {NAME[K]} so nobody else hears “Did you see who took the cart?”",
         [{"kind": "talk", "target": C, "speech": f"Good to see you, {NAME[C]}."},
          {"kind": "talk", "target": K, "summary": f"whispering to {NAME[K]} about the cart"}],
         "Did you see who took the cart?")):
    steps, rules = repaired(text, plan)
    check(f"{quotes} quotes: the talk the reader left wordless survives the repairs, after the first and as read (no words put in)",
          [(k, t) for k, t, _ in steps] == [("talk", first), ("talk", second)] and steps[1][2] == "", (steps, rules))
    said, heard = played(text, plan)
    check(f"...and in the turn each is asked to answer in order, the second the line's quoted words alone ({quotes})",
          [t for t, _ in heard] == [first, second] and heard[1][1] == words and words not in heard[0][1] and said == heard,
          (said, heard))

# ---- a talk whose speech was only an asterisk action is still dropped: the scrub emptied it
text = f'*I wave to {NAME[S]} across the room* "{NAME[C]}, is the ferry still running?"'
for how, action in (("with its asterisks", f"*I wave to {NAME[S]} across the room*"), ("without them", f"I wave to {NAME[S]} across the room")):
    plan = [{"kind": "talk", "target": S, "speech": action},
            {"kind": "talk", "target": C, "speech": f"{NAME[C]}, is the ferry still running?"}]
    steps, rules = repaired(text, plan)
    check(f"a talk whose words were only the line's asterisk action, {how}, is still dropped by scrub_markup",
          steps == [("talk", C, f"{NAME[C]}, is the ferry still running?")] and "scrub_markup" in rules, (steps, rules))
said, heard = played(text, plan)
check("...and in the turn only the other is answered, its own words", heard == said == [(C, f"{NAME[C]}, is the ferry still running?")],
      (said, heard))

# ---- each quoted span said once, to the step that carries it: both talks quoted, the wordless one second, then first
for order, text, plan, want in (
        ("second", f'"Evening, {NAME[S]}." I lean over to {NAME[C]} and keep my voice low "Who keeps the key to the granary?"',
         [{"kind": "talk", "target": S, "speech": f"Evening, {NAME[S]}."},
          {"kind": "talk", "target": C, "summary": f"asking {NAME[C]} about the granary key"}],
         [(S, f"Evening, {NAME[S]}"), (C, "Who keeps the key to the granary?")]),
        ("first", f"“Hold the door for me, {NAME[C]}.” Then I nod to {NAME[S]} “Is the miller in today?”",
         [{"kind": "talk", "target": C, "summary": f"asking {NAME[C]} to hold the door"},
          {"kind": "talk", "target": S, "speech": "Is the miller in today?"}],
         [(C, f"Hold the door for me, {NAME[C]}."), (S, "Is the miller in today?")])):
    said, heard = played(text, plan)
    check(f"both talks quoted, the wordless one {order}: each listener is asked to answer only their own words", heard == want, heard)
    check(f"...and the step's record of what was said holds only those ({order})", said == want, said)

from scenes import markup
got = markup.spoken(A(kind="talk"), '"Yes." I turn to the cook "Yes, the road is open."', ["Yes"])
check("a span is another step's only when that step says all of it: a short 'Yes' keeps no claim on a longer span it begins",
      got == "Yes, the road is open.", got)
said, heard = played(f'"Evening, {NAME[K]}." I nod to {NAME[S]} as well',
                     [{"kind": "talk", "target": K, "speech": f"Evening, {NAME[K]}."}, {"kind": "talk", "target": S}])
check("a wordless talk whose only quoted span another step says is wordless: nothing recorded as said to them, never the line's plain "
      "words", said == [(K, f"Evening, {NAME[K]}"), (S, "")], said)

# ---- (pinned as it runs now) a wordless talk marked force on a marked line of several steps
calls = stub.calls.get("ActRuling", 0)
said, heard = played(f"Morning, {NAME[C]}. I draw {NAME[S]} aside so the others can't hear “Who owns the grey mare?”",
                     [{"kind": "talk", "target": C, "speech": f"Morning, {NAME[C]}."},
                      {"kind": "talk", "target": S, "force": True, "summary": f"drawing {NAME[S]} aside to ask “Who owns the grey mare?”"}])
check("a wordless talk marked force on a marked line survives the repairs and reaches forced_talk, after the first is answered",
      once(FORCED) == [S] and heard[:1] == [(C, f"Morning, {NAME[C]}")], (FORCED, said, heard))
check("...it spends one act ruling, and a ruling that changes nothing shows act.yaml's unsettled line; nobody answers the deed",
      stub.calls.get("ActRuling", 0) - calls == 1 and any(act.A["unsettled"] in str(t) for _, t in SHOWN) and [w for w, _ in heard] == [C],
      (stub.calls.get("ActRuling", 0) - calls, SHOWN, heard))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
