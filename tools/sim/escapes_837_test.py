"""(f837) A backslash is never the story's. Two blind plays met the model's escapes written as characters: one tester read
"... where the wood meets skin.\\ The air ..." (the first answer had a written backslash and n, the second a backslash before a real
line break, which no gate tested), and one lost the whole arrival at Parth to the fallback "You get it done." because every answer
carried "boot.\\n\\nBeyond them". Now an escape the model wrote into a prose field is mended in the gateway, beside the dash mend and
over the same fields, before any check reads the answer, so the passage is kept; the output gate refuses a backslash left in a prose
field; and the screen takes one out of the story's lines that reached it by a path with no mend."""
import contextlib, io, json, sys, types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 37)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from pydantic import BaseModel
import llm.gateway as gw
from engine import crashlog, failures, hygiene
from llm.contracts import Narration

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

BS = "\\"


def say(*texts):
    """A stand-in model answering these raw texts in turn (the last again after them), and the requests it was sent."""
    sent = []
    def chat(**k):
        sent.append(k["messages"])
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=texts[min(len(sent), len(texts)) - 1]))
    return chat, sent


def ask(task, schema, *texts, user="The road north."):
    chat, sent = say(*texts)
    held = simlib.stand_in(chat=chat, embed=None, name="escapes_837")
    try:
        return gw.generate(task, "You narrate.", user, schema), sent, None
    except Exception as e:
        return None, sent, e
    finally:
        held()


def raw(**fields) -> str:
    return json.dumps(fields)


# ---- the two recorded ones, through the gateway
T5_FIRST = "Moisture seeps through your tunic where the wood meets skin." + BS + "nThe air here smells less of pine."
T5_SECOND = "Moisture seeps through your tunic where the wood meets skin." + BS + "\nThe air here smells less of pine."
got, sent, err = ask("narrate", Narration, raw(text=T5_FIRST), raw(text=T5_SECOND))
check("t5: a written backslash and n is mended and the first answer kept, never sent back", got is not None and len(sent) == 1
      and BS not in got.text and got.text == "Moisture seeps through your tunic where the wood meets skin. The air here smells less of pine.",
      (got, len(sent), err))
got, sent, err = ask("narrate", Narration, raw(text=T5_SECOND))
check("t5: a backslash before a real line break is gone from the answer", got is not None and BS not in got.text
      and got.text == "Moisture seeps through your tunic where the wood meets skin. The air here smells less of pine.", (got, err))
out = io.StringIO()
from ui import console
real_narrate = console.now("narrate")
console.put("narrate", console._PLAIN["narrate"])
with contextlib.redirect_stdout(out):
    console.narrate(got.text if got else T5_SECOND)
console.put("narrate", real_narrate)
check("...and from what is shown", BS not in out.getvalue() and "skin. The air" in out.getvalue(), out.getvalue())

T6 = "The dirt track runs on past the toe of your boot." + BS + "n" + BS + "nBeyond it, the roofs of the town sit low under a grey sky."
got, sent, err = ask("narrate", Narration, raw(text=T6))
check("t6: a passage whose every answer carries the written escape is kept, mended into its two paragraphs", got is not None
      and got.text == "The dirt track runs on past the toe of your boot.\n\nBeyond it, the roofs of the town sit low under a grey sky."
      and len(sent) == 1, (got, len(sent), err))

# ...and in a turn: the arrival is told, never the written fallback
g = simlib.campaign("escapes_837_turn", cls="warrior", seed=37, location="parth")
ws = g.scene
below = simlib.below()
def chat(**k):
    if k["format"].get("title") == "Narration":
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=raw(text=T6)))
    return below.chat(**k)
held = simlib.stand_in(chat=chat, embed=None, name="escapes_837_turn")
stub.plan = [{"kind": "look"}]
SHOWN.clear()
stood = ws.turn("I look around.")
held()
told = [t for k, t in SHOWN if k == "narrate"]
check("t6 in a turn: the passage is what the player reads, not a stand-in", stood is True and any("Beyond it, the roofs" in t for t in told)
      and not any(t in failures.F["stood_any"] for t in told) and not ws.line_untold, (stood, told, [o.kind for o in ws.line_untold]))
check("...with no backslash in it", not any(BS in t for t in told), told)
g.close()


# ---- others of the kind, not the ones that found it
class Said(BaseModel):
    speech: str = ""
    gesture: str = ""
    reveals: list[str] = []          # not a prose field: an id list the game reads


class Many(BaseModel):
    text: str = ""
    paragraphs: list[str] = []
    said: list[Said] = []
    inner: Said | None = None
    topic: str = ""                  # not a prose field


ANSWER = raw(text="The fire" + BS + " burns low.",
             paragraphs=["She waits." + BS + "tThe rain keeps on.", "First light." + BS + "n" + BS + "nThe road is empty."],
             said=[{"speech": "She told me " + BS + '"no" and left.', "reveals": ["road" + BS + "north"]}],
             inner={"gesture": "nods" + BS + "r" + BS + "nslowly"},
             topic="road" + BS + "nnorth")
r0, d0 = hygiene.REPAIRS["backslash"], hygiene.REPAIRS["dash"]
got, sent, err = ask("npc_conversation", Many, ANSWER)
check("a lone backslash in the middle of a sentence is taken out", got is not None and got.text == "The fire burns low.", (got, err))
check("a written tab is a space", got is not None and got.paragraphs[0] == "She waits. The rain keeps on.", got and got.paragraphs)
check("a backslash before a quotation mark inside speech leaves the mark alone", got is not None and got.said[0].speech == 'She told me "no" and left.',
      got and got.said)
check("an escape inside a list field is mended", got is not None and got.paragraphs[1] == "First light.\n\nThe road is empty.", got and got.paragraphs)
check("...and inside a nested field the dash mend walks (a written backslash r and n is a line break, joined as a lone one is)",
      got is not None and got.inner.gesture == "nods slowly", got and got.inner)
check("a field the dash mend does not walk is not touched by this one either", got is not None and got.topic == "road" + BS + "nnorth"
      and got.said[0].reveals == ["road" + BS + "north"], got and (got.topic, got.said[0].reveals))
check("...and the answer was taken the first time", len(sent) == 1, len(sent))
check("the mend is counted under its own name where the dash mend is counted", hygiene.REPAIRS["backslash"] - r0 >= 1
      and hygiene.REPAIRS["dash"] == d0, dict(hygiene.REPAIRS))
plain = raw(text="The fire burns low.", paragraphs=["She waits."])
r0 = hygiene.REPAIRS["backslash"]
got, sent, err = ask("npc_conversation", Many, plain)
check("...and not counted for an answer with none", got is not None and hygiene.REPAIRS["backslash"] == r0, dict(hygiene.REPAIRS))

# the dash mend and this one walk the same fields: one walk, every field either reaches
m = Many.model_validate_json(raw(text="a" + BS + "b — c", paragraphs=["d" + BS + "e — f"], said=[{"speech": "g" + BS + "h — i", "reveals": ["j" + BS + "k — l"]}],
                                 inner={"gesture": "m" + BS + "n — o"}, topic="p" + BS + "q — r"))
dashed, escaped = m.model_copy(deep=True), m.model_copy(deep=True)
hygiene.undash_answer("narrate", dashed)
hygiene.unescape_answer("narrate", escaped)
def touched(a, b):
    da, db = a.model_dump(), b.model_dump()
    out = []
    def walk(x, y, path):
        if isinstance(x, dict):
            for k in x:
                walk(x[k], y[k], f"{path}.{k}")
        elif isinstance(x, list):
            for i, (p, q) in enumerate(zip(x, y)):
                walk(p, q, f"{path}[{i}]")
        elif x != y:
            out.append(path)
    walk(da, db, "")
    return out
check("the escape mend reaches exactly the fields the dash mend reaches", touched(m, dashed) == touched(m, escaped)
      and touched(m, dashed) == [".text", ".paragraphs[0]", ".said[0].speech", ".inner.gesture"], (touched(m, dashed), touched(m, escaped)))

# a mend that fails is written down under its own name, and the answer stands as it was, for the gate to refuse
real_unescape = hygiene.unescape
hygiene.unescape = lambda s: (_ for _ in ()).throw(RuntimeError("a fault inside the escape mend"))
crashlog.CARRIED.clear()
try:
    got, sent, err = ask("npc_conversation", Many, raw(text="The fire" + BS + " burns low."))
finally:
    hygiene.unescape = real_unescape
wheres = [w for w, _ in crashlog.CARRIED]
check("the mend is made through the gateway's one way of mending a taken answer, named 'escapes' where a fault in it is written down",
      any("escapes" in w and "npc_conversation" in w for w in wheres) and got is None and err is not None, (wheres, got, err))
check("...and the gate refuses the unmended answer, told why in words true of any backslash",
      len(sent) >= 2 and "never a backslash" in sent[1][-1]["content"], sent[1][-1]["content"] if len(sent) > 1 else sent)
crashlog.CARRIED.clear()

# the count is the dash's: an answer taken, never a try sent back
r0 = hygiene.REPAIRS["backslash"]
got, sent, err = ask("npc_conversation", Many, raw(text="The fire" + BS + " burns in the mud_r_{road}."), raw(text="The fire burns low."))
check("an escape mended on a try the gate then sends back for something else is not counted", got is not None and len(sent) == 2
      and hygiene.REPAIRS["backslash"] == r0, (got, len(sent), dict(hygiene.REPAIRS)))

# ---- a written unicode escape is its character, read before the rest
got, sent, err = ask("npc_conversation", Many, raw(text="I don" + BS + "u2019t know.",
                                                   said=[{"speech": "Wait" + BS + "u2014 not yet."}]))
check("a written apostrophe is the apostrophe", got is not None and got.text == "I don\u2019t know.", got and got.text)
check("...a written em dash is a dash, and the dash mend handles it as any other dash", got is not None and "\u2014" not in got.said[0].speech
      and got.said[0].speech == hygiene.undash("Wait\u2014 not yet.", count=False) and BS not in got.said[0].speech, got and got.said)
check("...a pair of halves is one character", hygiene.unescape("smiles " + BS + "ud83d" + BS + "ude42") == "smiles \U0001F642",
      repr(hygiene.unescape("smiles " + BS + "ud83d" + BS + "ude42")))
check("...and a written one alone, through the screen's last resort too", hygiene.clean("don" + BS + "u2019t", story=True) == "don\u2019t"
      and hygiene.unescape("a" + BS + "u0041b") == "aAb", (hygiene.clean("don" + BS + "u2019t", story=True), hygiene.unescape("a" + BS + "u0041b")))

# ---- letters: a backslash before a word is no escape, and two words are never joined
for written, meant in ((BS + "then he left.", "then he left."), ("and" + BS + "or", "and or"), ("The " + BS + "road north", "The road north"),
                       ("path" + BS + "to the gate", "path to the gate"), ("Maren" + BS + "said nothing.", "Maren said nothing."),
                       ("She waits." + BS + "rThe door opens.", "She waits.\nThe door opens."), ("waits" + BS + "tThen", "waits Then"),
                       ("skin." + BS + "nthe air", "skin.\nthe air")):
    check(f"{written!r} is {meant!r}", hygiene.unescape(written) == meant, repr(hygiene.unescape(written)))

# ---- the gates agree with it
check("the output gate refuses any backslash left in a prose field: a lone one", hygiene.problem("narrate", {"text": "The gate" + BS + " creaks."})[0] == "escape")
check("...one before a real line break", hygiene.problem("narrate", {"text": "skin." + BS + "\nThe air"})[0] == "escape")
check("...one before a quotation mark in speech", hygiene.problem("npc_conversation", {"speech": "She said " + BS + '"no".'})[0] == "escape")
check("...a written tab", hygiene.problem("npc_conversation", {"gesture": "nods" + BS + "tslowly"})[0] == "escape")
check("...but not one in a field that is no prose", hygiene.problem("narrate", {"text": "Fine.", "topic": "a" + BS + "b"}) == ("", ""))

# ---- the screen's last resort: the story's lines reach it by a path with no mend
for name in ("narrate", "npc_says", "note"):
    console.put(name, console._PLAIN[name])
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    console.narrate("The gate" + BS + " creaks." + BS + "tThe yard is still." + BS)
    console.npc_says("Osric", "Don't" + BS + ' say "never".', "He shrugs" + BS + ".")
    console.note("Reported. Saved in logs" + BS + "reports" + BS + "20261124_turn5.json.")
shown = buf.getvalue()
check("the screen takes every backslash out of the story's lines, narration and speech", "The gate creaks. The yard is still." in " ".join(shown.split())
      and "Don't say" in shown and "He shrugs." in shown and BS not in shown.split("Reported")[0], shown)
check("...and the game's own notes keep a path's", "logs" + BS + "reports" + BS in shown, shown)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
