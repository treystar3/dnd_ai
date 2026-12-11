"""(f913) A stage direction never reaches the player as speech, and no spoken line goes unquoted (docs/design/84 A7).
Found in the owner's play: "(Osnard presses a heavy wax seal onto the parchment.)" then his words reached the page as one spoken line, and a
companion's or mentor's line printed with no quotation marks where everyone else's had them.
Held: one decision in engine/quirks.py (stage_parts) used by the console's say and the interpreter's context; a bracketed span leading words
that begin a sentence, or trailing words that end one, is what the speaker does; a bracket inside a sentence stays speech; a wholly
bracketed paragraph is narration as before; every spoken line is shown as Name: "words", whichever door it came through.
Run: python tools/sim/speech_shown_913_test.py"""
import contextlib
import io
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 913))
import ui.console as console
from engine import quirks

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def shown(fn) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn()
    return buf.getvalue()


def flat(t: str) -> str:
    return " ".join(t.split())


SEAL = "Osnard presses a heavy wax seal onto the parchment with an authoritative thud"
SEALED = SEAL + "."

t = flat(shown(lambda: console.say(f"({SEAL}) There. That should be enough for them.", "Osnard Fairmere")))
check("a leading bracket then words: the direction is shown, the words are quoted speech", SEALED in t and '"There. That should be enough for them."' in t, t)
check("the direction is outside the quotation marks", t.count('"') == 2 and t.index(SEALED) < t.index('Osnard Fairmere: "'), t)
check("quirks decides it: narration then speech", quirks.stage_parts(f"({SEAL}) There.") == [("narration", SEALED), ("speech", "There.")],
      quirks.stage_parts(f"({SEAL}) There."))

t = flat(shown(lambda: console.say("That works. (She settles back against the hull)", "Thyrun Kilegehr")))
check("a trailing bracketed span after a finished sentence is what she does, not what she says",
      '"That works."' in t and "She settles back against the hull." in t and "hull\"" not in t, t)
check("quirks decides the trailing span", quirks.stage_parts("That works. (She nods)") == [("speech", "That works."), ("narration", "She nods.")])

check("a span without a subject is framed with the speaker's name and a full stop", quirks.stage_parts("(laughs) Fine.", "Bram Voss")
      == [("narration", "Bram Voss laughs."), ("speech", "Fine.")], quirks.stage_parts("(laughs) Fine.", "Bram Voss"))
t = flat(shown(lambda: console.say("(laughs) Fine.", "Bram Voss")))
check("...and on the page", 'Bram Voss laughs. Bram Voss: "Fine."' in t, t)

t = flat(shown(lambda: console.say('(sighs) "Fine."', "Bram Voss")))
check("a rest that starts with a quote is not quoted twice", 'Bram Voss: "Fine."' in t and t.count('"') == 2, t)
check("a line already in a pair of quotes is quoted once", quirks.stage_parts('"Fine, then."') == [("speech", "Fine, then.")]
      and quirks.stage_parts('"A," he said, "B"') == [("speech", '"A," he said, "B"')])

check("a numbered bracket is no stage direction", quirks.stage_parts("(1) We go north.") == [("speech", "(1) We go north.")])
check("a first-person aside after a sentence is speech", quirks.stage_parts("I'll pay you back. (I promise)") == [("speech", "I'll pay you back. (I promise)")]
      and quirks.stage_parts("(we shall see) Fine.") == [("speech", "(we shall see) Fine.")])
t = flat(shown(lambda: console.say("( ) Fine.", "Bram Voss")))
check("an empty span is dropped, not shown", t == 'Bram Voss: "Fine."', t)

t = flat(shown(lambda: console.say("Fine (and I mean it), then.", "Bram Voss")))
check("a bracket inside a sentence stays speech, quoted whole", '"Fine (and I mean it), then."' in t, t)
check("quirks keeps it whole, as page_words_848 pins", quirks.stage_parts("Fine (and I mean it), then.") == [("speech", "Fine (and I mean it), then.")]
      and quirks.stage_parts("(a) and (b)") == [("speech", "(a) and (b)")])

t = flat(shown(lambda: console.say("(He looks away from the fire)", "Bram Voss")))
check("a wholly bracketed paragraph is narration, no speech, no quotes", "He looks away from the fire" in t and '"' not in t and "Bram Voss" not in t, t)

# (f913) hygiene.STAGE (f449) still deletes a punctuated sentence at the gate; the unpunctuated one is shown
t = flat(shown(lambda: console.say("(He looks away.) Fine.", "Bram Voss")))
check("a punctuated bracketed sentence is still taken out at the gate (f449)", t == 'Bram Voss: "Fine."', t)
t = flat(shown(lambda: console.say("(He looks away) Fine.", "Bram Voss")))
check("...and the unpunctuated one is shown as what he does", t == 'He looks away. Bram Voss: "Fine."', t)

t = flat(shown(lambda: console.say("The yarrow sounds like a poor bargain.", "Thyrun Kilegehr", gesture="shrugs", named=True)))
check("a companion's frameless line is quoted like anyone's", 'Thyrun Kilegehr: "The yarrow sounds like a poor bargain."' in t, t)
t = flat(shown(lambda: console.say("Mind the step.", "The Goddess")))
check("a mentor or any other speaker's line is quoted too", 'The Goddess: "Mind the step."' in t, t)
d = flat(shown(lambda: console.dialogue("", "Morm Redden", "Morm Redden.", "")))
check("the quoted form is the one dialogue uses", d == 'Morm Redden: "Morm Redden."', d)

t = shown(lambda: console.say("One.\nTwo."))
check("a line with no speaker is quoted as well", '"One."' in t and '"Two."' in t, t)

# (f913) the send-back and the page agree
check("a span leading or trailing words is sent back, as a wholly bracketed paragraph is", quirks.acts_in(f"({SEAL}) There.")
      and quirks.acts_in("That works. (She nods)") and quirks.acts_in("(laughs)") and not quirks.acts_in("Fine (and I mean it), then.")
      and not quirks.acts_in("(1) We go north.") and not quirks.acts_in("I'll pay you back. (I promise)"))
from llm.contracts import GoddessLine
try:
    GoddessLine.model_validate({"speech": f"({SEAL}) There."}, context={})
    sent_back = False
except Exception as e:
    sent_back = "brackets" in str(e)
check("a contract refuses a leading span once, with its reason", sent_back)

# (f913) the widened bracket check is for speech contracts only; the world's own prose keeps the old rule
from llm import contracts as C
from llm.contracts import ThreadTelling, ThreadProposal, CataclysmProposal
check("every contract whose words are put in a mouth is marked SPEECH, a thread's or a cataclysm's telling is not",
      all(getattr(getattr(C, n), "SPEECH", False) for n in ("GoddessLine", "NPCReply", "NPCSpeech", "NPCRemark", "Parting", "MentorReply", "CompanionReply", "Exchange"))
      and not any(getattr(c, "SPEECH", False) for c in (ThreadTelling, ThreadProposal, CataclysmProposal)))
check("prose is refused only for a paragraph wholly in brackets, as before", not quirks.acts_in("(retold) A rite is to be held.", spans=False)
      and quirks.acts_in("(A rite is to be held.)", spans=False) and quirks.acts_in("(retold) A rite is to be held."))

# (f913) the interpreter's context shows the same split
from engine import interpreter_context
seen = interpreter_context.page([("say", (f"({SEAL}) There.", "Osnard Fairmere"), {})])
check("the interpreter's page() reads the same split as the console, speech in the reader's old unquoted form", seen == [("narration", SEALED), ("speech", "Osnard Fairmere: There.")], seen)

# (f913) the record matches the page
from engine import turnlog
rec = turnlog._shown_text("say", ("Fine.", "Bram Voss"), {})
check("the turn's record keeps a say line quoted as the page shows it", rec == 'Bram Voss: "Fine."', rec)

# (f913) fixed text that is told, not said, goes through narrate
import inspect
from scenes import orenna_actions, quirk_actions
src = inspect.getsource(orenna_actions.OrennaActions.orenna_finish)
check("Odrin Kesh's morning in the street is narration, not a quoted line", "orenna_say(\"Odrin Kesh\"" not in src and "console.narrate(line)" in src, src)
check("a hire's refused errand ('shrugs. ...') is narration, not a quoted line", 'console.narrate(quirks.errand_text(m, "no_line"' in inspect.getsource(quirk_actions), "")

print()
print("FAILED:" if bad else "all ok", bad if bad else "")
sys.exit(1 if bad else 0)
