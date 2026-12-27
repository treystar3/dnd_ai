"""(f941) A question asked before a goodbye is asked and answered, then the parting happens. one_goodbye (scenes/plan_repairs.py) joined
a talk and a following leave_conversation to the one the player was talking with into one parting, and kept the leaving step's words
when it had any: "I ask Osric where to find work. Goodbye.", read as [talk: the question] + [leave_conversation: "Goodbye."], lost the
question, and nobody answered it (found reviewing the Expedition branch, c347).
Held here: when both steps carry words, different words, and together they are more than a goodbye (engine/partings.is_goodbye, with
the partner's name and the label the acting character knows them by), both steps stand as read, in order. Every other merge is as
before, where no words are lost ([pinned]: each passes on the code before f941 too): a goodbye split in two keeps the leaving step's
words; a talk before a wordless leaving moves its words onto the leaving step, said in parting; the same words on both are said
once; a talk to someone other than the partner is untouched. Played through a whole turn: the partner is asked to answer the
question, then to part.
Run: python tools/sim/question_then_goodbye_941_test.py"""
import os
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from llm.contracts import ActionIntent as A

NAME = "question_then_goodbye_941"
PEOPLE = ("NPCReply", "NPCDecision", "NPCSpeech", "NPCVoice", "NPCReplyMany")

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


class Capture(simlib.Stub):
    """The stub, keeping each request as (title, its messages' text)."""
    def __init__(self, *a):
        super().__init__(*a)
        self.seen = []

    def chat(self, **k):
        self.seen.append((k["format"].get("title", "?"), "\n".join(str(m.get("content", "")) for m in k["messages"])))
        return super().chat(**k)


stub = Capture("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
g = simlib.campaign(NAME, cls="warrior", seed=7, minutes=1500, location="parth")
ws = g.scene
ws.enter("parth")
for npc in ws.present:
    simlib.view(npc, ws.acting).met = True
    g.store.save_npc(npc)
simlib.notes_seen(ws)
partner, other = ws.present[0], ws.present[1]
name = partner.label(ws.acting)
QUESTION = "Where can I find work?"


def steps(out) -> list[tuple]:
    return [(a.kind, a.target, a.speech) for a in out]


def repaired(text, plan) -> list[tuple]:
    ws.partner = partner
    return steps(ws.repair(text, [A(**s) for s in plan]))


def parting(words) -> list[tuple]:
    return [("leave_conversation", partner.id, words)]


# ---- 1. [red] the case that found it: a question, then a goodbye
line = f"I ask {name} where to find work. Goodbye."
got = repaired(line, [{"kind": "talk", "target": partner.id, "speech": QUESTION}, {"kind": "leave_conversation", "speech": "Goodbye."}])
check("[red] a question then a goodbye: both steps stand, in order, the question's words on the talk step",
      got == [("talk", partner.id, QUESTION), ("leave_conversation", "", "Goodbye.")], got)
got = repaired(line, [{"kind": "talk", "speech": QUESTION}, {"kind": "leave_conversation", "target": partner.id, "speech": "Goodbye."}])
check("[red] ...and with the talk aimed at no one named (the partner by default)", [k for k, _, _ in got] == ["talk", "leave_conversation"]
      and got[0][2] == QUESTION, got)

# ---- 2. [red] a second kind: a message left before leaving is not swallowed
got = repaired("Tell Maren I will be back at dusk. Farewell.", [{"kind": "talk", "target": partner.id, "speech": "Tell Maren I will be back at dusk."},
                                                                {"kind": "leave_conversation", "speech": "Farewell."}])
check("[red] a message left before a farewell: both steps stand, the message on the talk step",
      got == [("talk", partner.id, "Tell Maren I will be back at dusk."), ("leave_conversation", "", "Farewell.")], got)

# ---- 3. [pinned] every merge that loses no words, as before
got = repaired("Thanks, that's all. Goodbye.", [{"kind": "talk", "target": partner.id, "speech": "Thanks, that's all."},
                                                {"kind": "leave_conversation", "speech": "Goodbye."}])
check("[pinned] 'Thanks, that's all.' + 'Goodbye.' is one parting to the partner, the leaving step saying 'Goodbye.'", got == parting("Goodbye."), got)
for called in (partner.name, name):
    got = repaired(f"Thanks, {called}. Goodbye.", [{"kind": "talk", "target": partner.id, "speech": f"Thanks, {called}."},
                                                   {"kind": "leave_conversation", "speech": "Goodbye."}])
    check(f"[pinned] ...the partner called '{called}' inside the goodbye is still one parting", got == parting("Goodbye."), got)
got = repaired(f"I ask {name} where to find work and leave.", [{"kind": "talk", "target": partner.id, "speech": QUESTION},
                                                              {"kind": "leave_conversation"}])
check("[pinned] a question and a wordless leaving: one parting, the question on the leaving step (said in parting)", got == parting(QUESTION), got)
got = repaired("Thanks for your help.", [{"kind": "talk", "target": partner.id, "speech": "Thanks for your help."}, {"kind": "leave_conversation"}])
check("[pinned] 'Thanks for your help.' and a wordless leaving: one parting with those words", got == parting("Thanks for your help."), got)
got = repaired("Goodbye, then.", [{"kind": "talk", "target": partner.id, "speech": "Goodbye, then."},
                                  {"kind": "leave_conversation", "speech": "Goodbye, then."}])
check("[pinned] the same words read onto both steps: one parting, said once", got == parting("Goodbye, then."), got)
got = repaired(f"I nod to {name} and go.", [{"kind": "talk", "target": partner.id}, {"kind": "leave_conversation"}])
check("[pinned] a wordless talk and a wordless leaving: one quiet parting", got == parting(""), got)
got = repaired(f"I wave to {other.label(ws.acting)}. Goodbye.", [{"kind": "talk", "target": other.id, "speech": "Good to see you!"},
                                                                 {"kind": "leave_conversation", "speech": "Goodbye."}])
check("[pinned] a talk to someone other than the partner, then a goodbye: both steps stand as read",
      got == [("talk", other.id, "Good to see you!"), ("leave_conversation", "", "Goodbye.")], got)

got = repaired("Thanks, that's all. I turn away from him.", [{"kind": "talk", "target": partner.id, "speech": "Thanks, that's all."},
                                                             {"kind": "leave_conversation", "speech": "I turn away from him"}])
check("[pinned] thanks, then leaving words that only narrate: one quiet parting", got == parting(""), got)
got = repaired("Thanks. See you at the mill at dusk.", [{"kind": "talk", "target": partner.id, "speech": "Thanks."},
                                                        {"kind": "leave_conversation", "speech": "See you at the mill at dusk."}])
check("[pinned] thanks, then parting words of substance: one parting, the leaving step's words said in parting",
      got == parting("See you at the mill at dusk."), got)

# ---- 3b. [red] a question before leaving words that only narrate: the question keeps its step
got = repaired(f"I ask {name} where to find work, then turn away.", [{"kind": "talk", "target": partner.id, "speech": QUESTION},
                                                                    {"kind": "leave_conversation", "speech": "I turn away from him"}])
check("[red] a question, then leaving words that only narrate: the question stands and the leaving is quiet",
      got == [("talk", partner.id, QUESTION), ("leave_conversation", "", "")], got)

# ---- 3c. what is told of a leaving is no speech, and what is said at one is
SAID = ("Go home, Tobin. It's late.", "Stop by the mill tomorrow.", "Leave the lamp burning for me.", "We thank you for the bread.")
check("(f1055) words said at a leaving that open with a parting verb of their own, or tell of no leaving, are said",
      all(repaired(x, [{"kind": "leave_conversation", "target": partner.id, "speech": x}]) == parting(x) for x in SAID),
      [repaired(x, [{"kind": "leave_conversation", "target": partner.id, "speech": x}]) for x in SAID])
TELLS = ("I wave and go.", "We step back from the counter", "I try to leave quietly")
check("...and what only tells of it is not", all(repaired(x, [{"kind": "leave_conversation", "target": partner.id, "speech": x}]) == parting("") for x in TELLS),
      [repaired(x, [{"kind": "leave_conversation", "target": partner.id, "speech": x}]) for x in TELLS])

# ---- 4. [red] the whole turn: the question is put to the partner and answered, then the parting
ws.partner = partner
ws.last_spoken = partner.id
stub.plan = [{"kind": "talk", "target": partner.id, "speech": QUESTION}, {"kind": "leave_conversation", "speech": "Goodbye."}]
stub.seen.clear()
k = len(shown)
ws.play(line)
print("the turn showed:", shown[k:])
titles = [t for t, _ in stub.seen]
asked = [i for i, (t, text) in enumerate(stub.seen) if t in PEOPLE and QUESTION in text]
parted = [i for i, (t, _) in enumerate(stub.seen) if t == "Parting"]
check("[red] played through a turn: the partner is asked to answer the question", bool(asked), titles)
check("[red] ...and then asked to part, after the answer", bool(parted) and bool(asked) and asked[0] < parted[0], titles)
check("[pinned] ...and the conversation has ended", ws.partner is None, ws.partner)

g.close()
print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
