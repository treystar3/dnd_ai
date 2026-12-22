"""(f940) The looser last try keeps the facts the speaker was given. The gateway (llm/gateway.py generate) makes one last try under the
caller's relaxed_context, and that context is what the speech check reads `given_also` from (f486: the town's list, given to the checks
whether or not it was in the prompt). Three callers build their relaxed context from scratch (npc/life.py reply_request, speak,
converse_many), so on that try the town's list was gone: a resident whose every draft put a smithy in a town
that has none was refused twice and then shown on the looser try. Held here, through gateway.generate on simlib's stub:
- a townsperson's reply (npc_conversation) whose every draft names the smithy the town lacks is refused on the looser try too, and the
  call ends as any refused line does (LLMError, a fallback counted); the complaint on the last try names the town's line;
- a second kind: a remark (npc_remark) whose every draft puts a shrine in a town without a temple, the relaxed context holding only
  what remark's caller gives it ("known"), is refused the same way;
- a relaxed context that carries its own given_also is used as the caller gave it: its list, not the first one's, nor both;
- a line naming a place the speaker was given only in given_also (Lethoria), sent back on the guarded tries for repeating itself, is
  taken on the looser try (the last try is no stricter for such a line than the guarded ones).
Run: python tools/sim/relaxed_given_940_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import llm.gateway as gw
from llm import contracts

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


SYSTEM = "You are a townsperson. Speak plainly."
PROMPT = "THE PERSON IN FRONT OF YOU: a stranger.\nTHEY SAY: \"Where can I get this blade mended?\""
TOWN = ["smithy: no smithy building in Parth; the nearest is in Lethoria", "temple: none in Parth"]


def ask(task, contract, hook, speech, ctx, relaxed):
    """One call through the gateway with every draft the same: (what came back or None, the requests sent, whether it raised)."""
    seen = []

    def answer(u, k):
        seen.append(k["messages"])
        return {"speech": speech}
    setattr(stub, hook, answer)
    before = len(gw.FALLBACKS)
    try:
        got = gw.generate(task, SYSTEM, PROMPT, contract, retries=2, validation_context=ctx, relaxed_context=relaxed)
        raised = False
    except gw.LLMError:
        got, raised = None, True
    setattr(stub, hook, None)
    return got, seen, raised, len(gw.FALLBACKS) > before


def last_complaint(seen):
    return str(seen[-1][-1]["content"]) if seen and len(seen[-1]) > 2 else ""


# ---- 1. the case that found it: a townsperson's reply, the relaxed context as npc/life.py speak builds it
line = "Take it to the smithy by the well, they will see you right."
got, seen, raised, counted = ask("npc_conversation", contracts.NPCSpeech, "speech_extra", line,
                                 {"known": frozenset(), "recent": [], "given_also": list(TOWN)}, {"known": frozenset()})
check("a reply whose every draft names a smithy the town lacks is refused on the looser try too", raised and got is None,
      getattr(got, "speech", got))
check("...the looser try was made (more requests than the guarded tries alone)", len(seen) >= 3, len(seen))
check("...its complaint names the town's line, as the guarded tries' did", "the town has none" in last_complaint(seen)
      and "smithy: no smithy building in Parth" in last_complaint(seen), last_complaint(seen)[:300])
check("...and the call ends as any refused line does: a fallback counted", counted)

# ---- 2. a second kind: a remark, another building, the relaxed context as reply_request builds it
line = "Ask at the shrine yonder, the priest there knows blades."
got, seen, raised, counted = ask("npc_remark", contracts.NPCRemark, "remark_extra", line,
                                 {"known": frozenset(), "recent": [], "given_also": list(TOWN)}, {"known": frozenset()})
check("a remark whose every draft puts a shrine in a town without a temple is refused on the looser try too", raised and got is None,
      getattr(got, "speech", got))
check("...its last complaint names the temple's line", "temple: none in Parth" in last_complaint(seen), last_complaint(seen)[:300])

# ---- 3. a relaxed context with its own given_also is used as the caller gave it
own = ["temple: no temple building in Parth"]
got, seen, raised, _ = ask("npc_conversation", contracts.NPCSpeech, "speech_extra", "Take it to the smithy by the well, they will see you right.",
                           {"known": frozenset(), "given_also": list(TOWN)}, {"known": frozenset(), "given_also": own})
check("a caller's own given_also on the looser try is its list, not the first one's: the smithy line it does not forbid is taken",
      not raised and got is not None and "smithy" in got.speech, (raised, getattr(got, "speech", got)))
line = "Ask at the shrine yonder, the priest there knows blades."
got, seen, raised, _ = ask("npc_conversation", contracts.NPCSpeech, "speech_extra", line,
                           {"known": frozenset(), "recent": [line], "given_also": ["smithy: no smithy building in Parth"]},
                           {"known": frozenset(), "given_also": own})
check("...and what its list forbids is refused there, though the first list did not (its tries sent back for repeating)",
      raised and got is None and "temple: no temple building in Parth" in last_complaint(seen), (getattr(got, "speech", got), last_complaint(seen)[:200]))

# ---- 4. a name given only in given_also still passes on the looser try
line = "The smith in Lethoria could mend that, if you can stand the walk."
got, seen, raised, _ = ask("npc_conversation", contracts.NPCSpeech, "speech_extra", line,
                           {"known": frozenset(), "recent": [line], "given_also": list(TOWN)}, {"known": frozenset()})
check("a line naming Lethoria, given only in the town's list, sent back for repeating itself, is taken on the looser try",
      not raised and got is not None and "Lethoria" in got.speech, (raised, getattr(got, "speech", got), last_complaint(seen)[:200]))
check("...after the guarded tries refused it for the repetition alone, never for the name", seen and all(
    "Lethoria' is no one" not in str(m[-1]["content"]) for m in seen if len(m) > 2), [str(m[-1]["content"])[:120] for m in seen if len(m) > 2])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
