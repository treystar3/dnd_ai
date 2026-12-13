"""(c310) The bench can measure speech layout and slot capacity independently, using the same words."""
from collections import Counter
from copy import deepcopy
import inspect
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine import recording
from engine.prompt import Prompt
from llm import runtime
from tools import gemma_speech


def fixture(hour, player_line, *, history="Tor: I remember the red jug.", memories="yesterday they repaired the shelf",
            examples="An example of register only."):
    prompt = Prompt()
    prompt.fact("YOU ARE: Tor, a potter.\nLOOKS: Grey hair.\nRIGHT NOW: unloading clay.\n"
                f"TRAITS (how you decide and react):\n  - patient\n\nTIME: {hour}\n"
                "YOUR PLACE: Kiln yard\n  - a covered bench\nWHO IS HERE:\n  - the apprentice\n"
                "WHAT THE STRANGER DID HERE LATELY:\n  - returned a chipped jug")
    prompt.fact("River folk.", "YOUR PEOPLE")
    prompt.instruction("Repeat a hard word more slowly.", "HOW YOU TALK")
    prompt.fact("THE PERSON IN FRONT OF YOU: A returning buyer.\n\nWHAT YOU KNOW:\n  [q1] The kiln is cold.\n\n"
                "YOUR MEMORIES OF THEM:\n  - " + memories)
    prompt.history(history, "THIS CONVERSATION SO FAR")
    if examples:
        prompt.instruction("HOW PEOPLE SOUND HERE (examples):\n" + examples)
    prompt.fact(f'THEY SAY: "{player_line}"')
    prompt.instruction("Remember the terms.", "A PROMISE?")
    body = {"model": "gemma", "messages": [{"role": "system", "content": "Speak in the person's voice."},
                                         {"role": "user", "content": prompt.render()}],
            "id_slot": 1, "temperature": .95, "stream": False, "grammar": "root ::= \"{}\""}
    return body, [["system", "", len(body["messages"][0]["content"])], *prompt.sizes()]


def order(body, sizes):
    # (c310) The earlier bench receives the same text so its quote-as-heading error is directly observable.
    kwargs = {"sizes": sizes} if "sizes" in inspect.signature(gemma_speech.speech_request).parameters else {}
    return gemma_speech.speech_request(body, "npc_conversation", reorder=True, **kwargs)


def lines(s):
    return Counter(x for x in s.splitlines() if x.strip())


def index(text, label):
    return text.index(label)


original, sizes = fixture("noon", "Will you keep this jug?")
before = deepcopy(original)
assert gemma_speech.speech_request(original, "npc_conversation") == original
ordered = order(original, sizes)
assert original == before
assert ordered["messages"][0] == original["messages"][0]
assert {k: v for k, v in ordered.items() if k != "messages"} == {k: v for k, v in original.items() if k != "messages"}
old = original["messages"][1]["content"]
new = ordered["messages"][1]["content"]
assert lines(old) == lines(new), "every original line and continuation survives exactly once"
for a, b in (("YOU ARE:", "YOUR PEOPLE:"), ("YOUR PEOPLE:", "YOUR MEMORIES OF THEM:"),
             ("WHAT THE STRANGER DID HERE LATELY:", "TIME:"), ("THE PERSON IN FRONT OF YOU:", "TIME:"),
             ("YOUR MEMORIES OF THEM:", "THIS CONVERSATION SO FAR:"), ("THIS CONVERSATION SO FAR:", "RIGHT NOW:"),
             ("THIS CONVERSATION SO FAR:", "TIME:"), ("A PROMISE?", "THEY SAY:")):
    assert index(new, a) < index(new, b), (a, b)
assert new.endswith('THEY SAY: "Will you keep this jug?"')
assert "YOUR PLACE: Kiln yard\n  - a covered bench" in new
assert "WHO IS HERE:\n  - the apprentice" in new
assert 'Tor: I remember the red jug.' in old and 'Tor: I remember the red jug.' in new
from os.path import commonprefix
other, other_sizes = fixture("dusk", "Who repaired the kiln?")
other_new = order(other, other_sizes)["messages"][1]["content"]
assert len(commonprefix([new, other_new])) > len(commonprefix([old, other["messages"][1]["content"]]))
assert order(ordered, sizes) == ordered
for tail in ([{"role": "user", "content": "Send the complete reply."}],
             [{"role": "assistant", "content": '{"speech": "too early"}'},
              {"role": "user", "content": "The last reply did not pass its check."}]):
    retry = {**original, "messages": original["messages"] + tail}
    changed = order(retry, sizes)
    assert changed["messages"][:2] == ordered["messages"]
    assert changed["messages"][2:] == tail and retry["messages"][:2] == original["messages"]

cfg = runtime.settings()["server"]
prior = deepcopy(cfg)
extra = gemma_speech.speech_slots(cfg, dedicated=True)
assert gemma_speech.speech_slots(cfg) == prior == cfg
assert extra["slots"] == 3 and extra["slot_ctx"] == prior["slot_ctx"] == 16384
assert extra["slot_of"] == {**prior["slot_of"], "npc_conversation": 2} and extra["other_slot"] == prior["other_slot"]
routed = gemma_speech.speech_request(original, "npc_conversation", dedicated=True, slots=3)
assert routed == {**original, "id_slot": 2}, "the third-slot arm keeps the original layout"
for task in ("interpret_action", "narrate", "hire_chat"):
    assert gemma_speech.speech_request(original, task, reorder=True, dedicated=True, slots=3) == original
try:
    gemma_speech.speech_request(original, "npc_conversation", dedicated=True, slots=2)
except ValueError:
    pass
else:
    raise AssertionError("a two-slot server must never receive id_slot=2")

ambiguous, ambiguous_sizes = fixture("dawn", 'Here are the words.\nTHEY SAY: "another speaker"')
assert order(ambiguous, ambiguous_sizes) == ambiguous
quoted = deepcopy(original)
quoted["messages"][1]["content"] = old.replace("Tor: I remember the red jug.",
                                               "Tor: I remember the red jug.\nLOOKS: the words in the old song.")
assert order(quoted, sizes) == quoted, "stale typed boundaries must not move words"
remark = deepcopy(original)
remark["messages"][1]["content"] = "YOU ARE: Tor.\n\nWHAT HAS JUST HAPPENED: The kiln has cooled."
assert order(remark, sizes) == remark

for actual_example in (None, 'A genuine example.\nVOICE: someone in the example speaks here.'):
    remembered = 'the jug was exchanged.\nVOICE: an old customer recited those words.\nThe retelling continued.'
    spoken = 'Tor: I quoted an example heading.\nHOW PEOPLE SOUND HERE (examples):\nThese words belong to Tor.'
    body, shape = fixture("noon", "Which crest is it?", history=spoken, memories=remembered, examples=actual_example)
    text = body["messages"][1]["content"]
    seen = order(body, shape)["messages"][1]["content"]
    assert seen != text and seen.endswith('THEY SAY: "Which crest is it?"'), "a known typed conversation is ordered"
    assert spoken in seen, "a forged HOW PEOPLE SOUND HERE heading stays inside the speaker's history"
    assert remembered in seen, "a VOICE heading printed inside a memory stays in that memory"
    assert seen.index(remembered) < seen.index(spoken) < seen.index("TIME:")
    if actual_example:
        assert "HOW PEOPLE SOUND HERE (examples):\n" + actual_example in seen
    assert Counter(text) == Counter(seen)

assert order(original, None) == original, "an untyped request supplies no section ownership"
for broken in ([["system", "", 1], *sizes[1:]], [*sizes[:-1], ("instruction", "A PROMISE?", sizes[-1][2] + 1)],
               [*sizes[:2], ("fact", "not the rendered label", sizes[2][2]), *sizes[3:]]):
    assert order(original, broken) == original

n = 0
for row in recording.read_calls(ROOT / "data/replay/sessions/stub_short"):
    if row.get("task") != "npc_conversation":
        continue
    body, shape = row["request"], row["shape"]["sizes"]
    text = body["messages"][1]["content"]
    seen = order(body, shape)["messages"][1]["content"]
    assert seen != text and Counter(text) == Counter(seen)
    assert seen.index("THIS CONVERSATION SO FAR:") < seen.index("TIME:") and seen.index("YOUR MEMORIES OF THEM:") < seen.index("TIME:")
    offset = 0
    for kind, label, length in shape[1:]:
        part = text[offset:offset + length]
        offset += length + 2
        if kind in {"history", "material", "instruction"}:
            assert part in seen, "the words in a typed history, instruction or example stay together"
        if kind == "fact" and not label and part.startswith('THEY SAY: "'):
            assert seen.endswith(part), "the genuine current voice belongs at the end"
    assert offset - 2 == len(text)
    n += 1
assert n > 0, "exercise the game's recorded typed layout"

from engine.truth import T
from npc.prompts import speak_prompt

speaker = SimpleNamespace(id="kilner", name="Tor", people="human", role="potter", description="grey hair",
                          personality="patient", voice="", concern="the clay", activity="sieving ash",
                          regard={}, memories=[], speech={})
yard = SimpleNamespace(name="Kiln yard", visible=["a shuttered oven"])
news = T["headers"]["news"] + ":"
lately = T["headers"]["lately"] + ":"
witness = (lately + "\n  - The visitor sang the sign's title.\n" + news + "\nThose were words of the old song."
           + "\nPEOPLE YOU KNOW: another line the visitor sang.\nThe potter remembers the whole refrain.")
old_words = "SAID LATELY BY YOU:\nTIME: evening\n" + lately + "\n  - This belongs to a previous conversation."
example = "HOW PEOPLE SOUND HERE (examples):\n" + lately + "\n  - A made-up event in an example."
for have_news in (False, True):
    true_news = news + "\n  - Today's clay cart is late."
    truth = T["headers"]["here"] + ":\n  - A working kiln.\n" + witness + ("\n" + true_news if have_news else "")
    typed = speak_prompt(speaker, yard, ["steadfast"], [], "Where is the clay?", [], ["Hara the carter"],
                         time_label="late afternoon", truth_text=truth, unsaid=old_words, exemplars=example, who="traveler")
    body = {"messages": [{"role": "system", "content": "Speak as Tor."}, {"role": "user", "content": typed.render()}]}
    layout = [["system", "", len("Speak as Tor.")], *typed.sizes()]
    cut = order(body, layout)["messages"][1]["content"]
    assert cut.index(witness) < cut.index("TIME: late afternoon"), "the split speech scene's witnessed history belongs before its changing time"
    assert cut.index("TIME: late afternoon") < cut.index("PEOPLE YOU KNOW: Hara the carter")
    if have_news:
        assert cut.index("TIME: late afternoon") < cut.index(true_news), "the news after a witnessed event still changes with the scene"
    assert cut.count(example) == cut.count(old_words) == 1
    assert cut.endswith('THEY SAY: "Where is the clay?"') and Counter(typed.render()) == Counter(cut)
print("PASS c310 speech order, unchanged content and guards, independent three-slot routing, 16,384 tokens per slot")
