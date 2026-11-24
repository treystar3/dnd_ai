"""(f835) Lines of the sale's refusals (f822) and of the fight pane (f816) reworded: two blind readers marked doc 42's Phase 1 wording
as a person's or a machine's, the flagged lines were rewritten and read blind again (the marks are with the owner, not yet in the tree),
and the owner chose these on 2026-11-24.

- Each reworded template of data/rules/told.yaml and data/rules/pane.yaml holds the approved words exactly, the lines beside them kept.
- None of the old wording is left anywhere under data/, scenes/ or engine/, but for note_held, the ask's note the owner has not read
  in its new form: it keeps "holds the line", pinned as the one place left so that changing it is done knowingly.
- Each renders with `you` and with a name in every slot the game can fill with them, in its lead where it has one ("As things stand:",
  the cover line's own outcome), and a sale's line comes out capitalised whatever the name's first letter.
- The startup checks still pass: the same slots in each template, no dash.
Run: python tools/sim/wording_835_test.py"""
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
simlib.install(simlib.Stub("warrior", 3))
simlib.quiet_console()
from engine import data_check as dc, ground_words as GW, told     # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


SALE = {
    "sale_no_such": ["There's no one here by that name to sell to.", "No one here goes by that name.", "Nobody here answers to that name."],
    "sale_not_here": ["{name} isn't here to sell to.", "{name} isn't here.", "You'd have to find {name} first."],
    "sale_unlike": ["Those aren't the same piece. Sell them one at a time.", "They're different pieces. One at a time.",
                    "Those don't match. Pick one to sell."],
}
PANE = {
    "now.out_of_reach": "it can't reach {taker} and misses",
    "now.taken": "it lands on {taker} instead of {meant}",
    "coming_escapable": "Take a move that escapes it and it misses.",
    "leave_held": "Leaving: no blow as you go. {name} has your back.",
    "unsure": "Unsure: a roll at the start of your turn may change this.",
    "coming_cover": "The cover from {cover} won't last until the blow. Renew it and {outcome}.",
}
OLD = ["No one here goes by that name, so nothing is sold.", "Nobody here answers to that name. Nothing is sold.",
       "{name} is not here, so nothing is sold.", "Nothing is sold: {name} is not here.",
       "Those are not the same piece, so they sell one at a time.", "They differ from each other, so each is sold on its own. Name one.",
       "Only identical pieces sell together, and these are not. Sell them one at a time.",
       "it misses, out of reach of {taker}", "it is taken by {taker} in place of {meant}", "A listed move that escapes it makes it miss.",
       "Leaving: no blow as you go, {name} holds the line.",
       "Unsure: a roll at the start of your turn decides how it begins, so what follows may change.",
       "Cover from {cover} ends before the blow unless renewed. If renewed: {outcome}."]
FRAGMENTS = ["so nothing is sold", "Nothing is sold:", "differ from each other", "Only identical pieces", "out of reach of {",
             "in place of {", "A listed move", "decides how it begins", "unless renewed"]
HELD = "as you go, {name} holds the line"                      # (f835) note_held: kept until the owner reads a fragment form

# ---- the words, exactly
for kind, lines in SALE.items():
    check(f"told.yaml {kind} holds the approved lines, in order", told.T[kind] == lines, told.T[kind])
check("...and 'Nothing is sold.' stays the first answer to a sale declined", told.T["sale_declined"][0] == "Nothing is sold.", told.T["sale_declined"])
flat = GW.flat(GW.P)
for key, line in PANE.items():
    check(f"pane.yaml {key} holds the approved words", flat[key] == line, flat[key])

# ---- none of the old wording is left in the game's words or code
hits, held = [], []
for top in ("data", "scenes", "engine"):
    for path in (ROOT / top).rglob("*"):
        if not path.is_file() or path.suffix not in (".py", ".yaml", ".js", ".html", ".json", ".txt") or "replay" in path.parts or "measured" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        hits += [(str(path.relative_to(ROOT)), s) for s in OLD + FRAGMENTS if s in text]
        held += [(path.relative_to(ROOT).as_posix(), line.strip()) for line in text.splitlines() if HELD in line]
check("no old line nor its distinctive words is left under data/, scenes/ or engine/", not hits, hits)
check("...but note_held, which keeps 'holds the line' as the one place left, its words as they were",
      held == [("data/rules/pane.yaml", 'note_held: "no blow as you go, {name} holds the line"')]
      and flat["note_held"] == "no blow as you go, {name} holds the line", held)

# ---- rendered with `you` and with a name, where the game can put each
said = {
    "out_of_reach, you": GW.say("coming_now", outcome=GW.say("now.out_of_reach", taker="you")),
    "out_of_reach, a name": GW.say("coming_now", outcome=GW.say("now.out_of_reach", taker="Fenette")),
    "taken by you": GW.say("coming_now", outcome=GW.say("now.taken", taker="you", meant="Fenette")),
    "taken for you": GW.say("coming_now", outcome=GW.say("now.taken", taker="Fenette", meant="you")),
    "taken, two names": GW.say("coming_now", outcome=GW.say("now.taken", taker="Pae", meant="Fenette")),
}
check("the blow's outcomes read in their lead with `you` and with a name in each slot", said == {
    "out_of_reach, you": "As things stand: it can't reach you and misses.",
    "out_of_reach, a name": "As things stand: it can't reach Fenette and misses.",
    "taken by you": "As things stand: it lands on you instead of Fenette.",
    "taken for you": "As things stand: it lands on Fenette instead of you.",
    "taken, two names": "As things stand: it lands on Pae instead of Fenette."}, said)
covered = [GW.say("coming_cover", cover="Fenette", outcome=GW._outcome(now, lambda i: {"player": "you"}.get(i, i), t, m))
           for now in GW.NOW for t, m in (("Fenette", "player"), ("player", "Fenette"))]
check("the cover line reads with each outcome after 'Renew it and', for you and for a name (its holder is always one of the hired side)",
      "The cover from Fenette won't last until the blow. Renew it and it lands on Fenette instead of you." in covered
      and "The cover from Fenette won't last until the blow. Renew it and it can't reach you and misses." in covered
      and "The cover from Fenette won't last until the blow. Renew it and it finds nothing, its target gone." in covered
      and all(s.startswith("The cover from Fenette won't last until the blow. Renew it and it ") and s.endswith(".") and "{" not in s for s in covered), covered)
check("held by an ally: the line says who has your back, the ask's note who holds the line (its words as they were)",
      GW.say("leave_held", name="Fenette") == "Leaving: no blow as you go. Fenette has your back."
      and GW.say("ask_line", head="Fall back", notes=GW.P["note_sep"].join([GW.say("note_held", name="Fenette"), GW.say("note_cost", cost="uses action")]))
      == "Fall back: no blow as you go, Fenette holds the line; uses action", GW.say("leave_held", name="Fenette"))
sales = [told.say(k, n, name="the smith") for k in ("sale_not_here",) for n in range(3)] + [told.say(k, n) for k in ("sale_no_such", "sale_unlike") for n in range(3)]
check("a sale's refusals come out capitalised, a lowercase name inside them as it is", sales[:3] == [
    "The smith isn't here to sell to.", "The smith isn't here.", "You'd have to find the smith first."] and all(s[0].isupper() for s in sales), sales)

# ---- the startup checks
check("pane.yaml passes its startup check (the same slots in each template, no dash)", GW.problems() == [], GW.problems())
check("told.yaml passes its startup check", told.problems() == [], told.problems())
check("no dash in any of the new lines", not any(dc.DASHED.search(s) for s in [*PANE.values(), *(l for ls in SALE.values() for l in ls)]))
check("no person's pronoun in any of them", not any(re.search(r"\b(he|she|him|her|his|hers)\b", s, re.I)
                                                    for s in [*PANE.values(), *(l for ls in SALE.values() for l in ls)]))

if bad:
    print("\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
