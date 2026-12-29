"""(f1051) Everyone's speech has one look, the speech card (the owner, 2026-12-26: "I like the visuals of how marens is done let's use
that for everyone"). Held:
- a passage a person speaks in (f1033) goes to the page as speech: what is done before the first words, the name, then words and deeds in
  their order, the deeds in round brackets; every word and mark of it is there, once, in order, whatever its shape;
- a piece that goes on with the sentence before it stays on its line; a passage with no speaker is the narrator's, as before;
- the turn's record, and so what the next request is told, holds the passage as it was written: only the look changed;
- a save opened on such a passage shows the card, one kept before this feature too;
- a hire's line with a gesture has the same card, (f913) its words in quotation marks as a townsperson's are.
Run: python tools/sim/speech_card_1051_test.py"""
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1051))
from engine import interpreter_context, turnlog     # noqa: E402
from ui import console                              # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


class Page(console.Channel):
    """A window's page: it wraps for itself, and is told the kind of each line."""
    width = 100000

    def __init__(self):
        super().__init__()
        self.got, self.now = [], ""

    def kind(self, name):
        import contextlib

        @contextlib.contextmanager
        def inside():
            before, self.now = self.now, name
            try:
                yield
            finally:
                self.now = before
        return inside()

    def emit(self, args, sep, end, flush):
        line = sep.join(str(a) for a in args).strip()
        if line:
            self.got.append((self.now, line))


def shown(call):
    page = Page()
    with console.use(page):
        call()
    return page.got


NAME = "Odile Marsh"
CASES = {
    "words first": ('"Fresh this morning." She turns a crab over.', [f"{NAME}:", '"Fresh this morning."', "(She turns a crab over.)"]),
    "a deed first": ('Odile lifts the lid. "Look in."', ["(Odile lifts the lid.)", f"{NAME}:", '"Look in."']),
    "several of each": ('Odile lifts the lid. "Look in." She counts four. One is missing. "Five, there were." She looks at the door.',
                        ["(Odile lifts the lid.)", f"{NAME}:", '"Look in."', "(She counts four. One is missing.)", '"Five, there were."', "(She looks at the door.)"]),
    "parted inside a sentence": ('"Well," she says, and shuts the lid, "that is that." She sits.',
                                 [f"{NAME}:", '"Well," (she says, and shuts the lid,) "that is that."', "(She sits.)"]),
    "curly marks": ("“It’s late.” He bolts the door.", [f"{NAME}:", None, "(He bolts the door.)"]),
    "words alone": ('"No."', [f"{NAME}:", '"No."']),
    "a mark after the closing quote": ('"Ask at the mill". She points up the lane.', [f"{NAME}:", '"Ask at the mill".', "(She points up the lane.)"]),
    "...a comma, and a mark at the very end": ('"Fish", she says. "Cheap".', [f"{NAME}:", '"Fish", (she says.)', '"Cheap".']),
    "a mark that opens the next sentence": ('"Go on." ...and then she sits.', [f"{NAME}:", '"Go on."', "(...and then she sits.)"]),
    "a mark before the first words": ('... "Well."', [f"{NAME}:", '... "Well."']),
    "a deed already in brackets": ('"Wait." (she frowns.)', [f"{NAME}:", '"Wait."', "(she frowns.)"]),
    "a word quoted in a deed": ('She taps the board marked "Fresh". Then she waits. "Well?"',
                                [f"{NAME}:", '(She taps the board marked) "Fresh".', "(Then she waits.)", '"Well?"']),
    "brackets inside a deed": ('She weighs it (twice). "Two pounds."', ["(She weighs it (twice).)", f"{NAME}:", '"Two pounds."']),
    "a deed in two paragraphs": ('She sits.\n\nShe stands. "Out."', ["(She sits.)", "(She stands.)", f"{NAME}:", '"Out."']),
    "two quotations side by side": ('"No." "Not today."', [f"{NAME}:", '"No."', '"Not today."']),
}
flat = lambda t: re.sub(r"\s+", " ", re.sub(r"[()]", "", t).replace("“", '"').replace("”", '"').replace("’", "'")).strip()
for what, (text, want) in CASES.items():
    got = shown(lambda: console.narrate(text, speaker=NAME))
    lines = [t for _, t in got]
    check(f"{what}: one card, in order", {k for k, _ in got} == {"speech"} and len(lines) == len(want) and all(w is None or w == t for w, t in zip(want, lines)), got)
    check("...nothing lost, added or moved", flat(" ".join(t for t in lines if t != f"{NAME}:")) == flat(text), lines)
for text in ('Odile nods. "Come in.', "Odile nods."):
    got = shown(lambda: console.narrate(text, speaker=NAME))
    check("a passage in which no quotation closes stays prose, whole", got == [("narration", text)], got)
got = shown(lambda: console.narrate('Rain. A boy calls "Fish!" twice.'))
check("a passage with no speaker is the narrator's", [k for k, _ in got] == ["narration"], got)

got = shown(lambda: console.say("Mind the step.", "Bram Voss", gesture="drops his pack", named=True))
check("a hire's gesture and words: the same card", got == [("speech", "(Bram drops his pack.)"), ("speech", "Bram Voss:"), ("speech", '"Mind the step."')], got)
got = shown(lambda: console.say("One.", "Bram Voss", gesture="sits", more=(("stands", "Two."),), named=True))
check("...several of each, in order", [t for _, t in got] == ["(Bram sits.)", "Bram Voss:", '"One."', "(Bram stands.)", '"Two."'] and {k for k, _ in got} == {"speech"}, got)

P = CASES["several of each"][0]
check("the turn's record keeps the passage as written", turnlog._shown_text("narrate", (P,), {"speaker": NAME}) == P)
from engine import recording                        # noqa: E402
check("...a recording keeps the words alone, so one made before still replays", recording.told_words("narrate", (P,), {"speaker": NAME}) == P)
check("...and what the reader is told of it is what it was", interpreter_context.page([("narrate", (P,), {"speaker": NAME})]) == interpreter_context.page([("narrate", (P,), {})]))

# ---- the game: a reply shown, kept in the save and shown again when it opens
from contextlib import closing                      # noqa: E402
with closing(simlib.campaign("c1051", seed=7, location="trading_square")) as game:
    ws = game.scene
    from npc.models import NPC
    npc = NPC(id="odile_marsh", name="Odile Marsh", people="human", role="fisher", location="trading_square", gender="female", epithet="the woman with the scale")
    ws.store.save_npc(npc)
    label = npc.label(ws.acting)
    text = 'The scale tips. "Two pounds." The other pan is empty. "Near enough."'
    got = shown(lambda: ws.show_passage(label, NS(passage=text, speech="Two pounds. Near enough."), npc))
    check("a townsperson's reply is shown in the card, under what the player calls them",
          [t for _, t in got] == ["(The scale tips.)", f"{label}:", '"Two pounds."', "(The other pan is empty.)", '"Near enough."'], got)
    kept = ws.store.load_story()[1]
    check("...kept as any passage, with who speaks", kept == {"type": "narration", "text": text, "speaker": label, "speech": "Two pounds. Near enough."}, kept)
    first = got
    got = shown(lambda: ws.opening())
    check("...and the save opens on the card", "\n".join(map(str, first)) in "\n".join(map(str, got)), got[:8])

web = open("ui/gui/web/app.js", encoding="utf-8").read()
check("the page draws what stands in round brackets in the card as a deed", re.search(r'mode === "main" && kind === "speech"', web) and 'class="beat"' in web)
print()
print("FAILED: " + "; ".join(bad) if bad else "all held", file=sys.__stdout__)
sys.exit(1 if bad else 0)
