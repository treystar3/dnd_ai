"""(f1189) The owner, of the first time she is seen: "the armored woman" makes no sense there, "an armored woman" does. Whoever is told of for the first
time is told of as a stranger is."""
import sys
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check, line, stub                                                                 # noqa: E402
from engine import names, regard                                                                             # noqa: E402

A, B = "an armored woman", "the flour-dusted baker"
for said, by, want in (
        ("The armored woman moves through the crowd toward you. The armored woman waves.", [A], "An armored woman moves through the crowd toward you. The armored woman waves."),
        ("Wool brushes past as the armored woman comes over.", [A], "Wool brushes past as an armored woman comes over."),
        ("The woman moves toward you from across the square.", [A], "A woman moves toward you from across the square."),
        ("A broad-shouldered woman moves toward you. The woman's hand is up.", [A], "A broad-shouldered woman moves toward you. The woman's hand is up."),
        ("Beside the well, the flour-dusted baker scores her loaves.", [B], "Beside the well, a flour-dusted baker scores her loaves."),
        ("A stout woman leans over a table. The flour-dusted baker scores her loaves.", [B], "A stout woman leans over a table. The flour-dusted baker scores her loaves."),
        ("The baker scores her loaves.", [B], "The baker scores her loaves."), ("The baker scores her loaves.", ["the baker"], "The baker scores her loaves."),
        ("The other woman looks up.", [A], "The other woman looks up."), ("The armored woman nods.", [], "The armored woman nods.")):
    got = names.first_told(said, by)
    check(f"1. {said}", got == want, got)

g, ws = m.game("first_told_1189")
her = next((n for n in ws.present if n.id == HER), None) or ws.store.load_npc(HER)
ws.present, ws.first_arrival = [her], False
regard.own(her, ws.acting).met = False
regard.own(her, ws.acting).name_known = False
ws.recent_narration = ["Carts queue along the bridge."]
check("2. in the game, the first time", ws.first_told("The armored woman moves toward you.") == "An armored woman moves toward you.", ws.first_told("The armored woman moves toward you."))
stub.a_Narration = lambda *a, **k: {"text": "The armored woman moves toward you."}
ws._narrate_now("A woman comes over.")
check("...on the page too", "An armored woman moves toward you." in ws.recent_narration[-1], ws.recent_narration[-1])
check("...and once she has been told of, she is the one", ws.first_told("The armored woman waits.") == "The armored woman waits.")
ws.recent_narration = []
regard.own(her, ws.acting).met = True
check("...nor of one they have met", ws.first_told("The armored woman waits.") == "The armored woman waits.")
regard.own(her, ws.acting).met = False
her.epithet = "the weary tinker"
check("3. one of the townspeople, in a place they have been before", ws.first_told("The weary tinker nods.") == "The weary tinker nods.")
ws.first_arrival = True
check("...and where they never were", ws.first_told("The weary tinker nods.") == "A weary tinker nods.", ws.first_told("The weary tinker nods."))
g.close()
m.finish()
