"""A paid change needs source-grounded support for the property that distinguishes two real offers (c200)."""
import sys
from types import SimpleNamespace

sys.path.insert(0, ".")
from engine import declaration_effect as proof


def check(source, quote, intended, purpose, verdict):
    options = {"tamper_evidence", "decoration"}
    node = SimpleNamespace(words=source, effect_words=quote, property=intended, purpose=purpose)
    assert proof.assess(node, options) == verdict, (source, intended, verdict)


source = "I lay the cord across the jar so I can tell if it was opened."
check(source, "so I can tell if it was opened", "tamper_evidence", "Detect a later opening.", "supported")
check(source, "so I can tell if it was opened", "decoration", "Detect a later opening.", "disputed")
check(source, "", "tamper_evidence", "Detect a later opening.", "disputed")
check(source, "look pretty", "decoration", "Display an ornament.", "disputed")
source = "Tie the strips on the case to make it look pretty."
check(source, "to make it look pretty", "decoration", "Leave a pretty ornament.", "supported")
check(source, "to make it look pretty", "tamper_evidence", "Leave a pretty ornament.", "disputed")
source = "Lay the horsehair in wax across the dispatch folio so a later opening will show."
check(source, "a later opening will show", "tamper_evidence", "a later opening will show", "supported")
source = "I put a flower on the tin so it will look pretty, but only until the lid comes off."
check(source, "look pretty", "decoration", "Permanent decoration.", "unrepresented")
source = "I bind the tin without trying to tell if it was opened."
check(source, "tell if it was opened", "tamper_evidence", "Detect opening.", "unrepresented")
source = "I want to recognize who opened the tin."
check(source, "who opened the tin", "tamper_evidence", "Identify the opener.", "unrepresented")
source = 'Mila said "decorate this case".'
check(source, "decorate", "decoration", "Remember a quotation.", "unrepresented")
source = "Tie my cord to the jar."
check(source, "Tie my cord", "decoration", "Make it beautiful.", "disputed")
print("c200 distinguishing paid effects: independent affirmative source, opposed cases and missing evidence")
