"""(f946) An article before a slot agrees with the word put there: the threat sign read 'A innkeeper of Parth'. fill (engine/threads.py,
the one filling function of every thread template: signs, news, titles, abouts, doings) gives 'an' before a vowel and 'a' before a
consonant, keeping the article's capital. Cases: the sign that found it (innkeeper, herbalist), a lower-case article mid-line through
fill, an article already written 'an' before a consonant word, a slot with no article, a capital vowel, a word that merely ends in
'a' before a slot ('sea {thing}'), and a missing slot still making the line unusable. Every role of the world's residents is checked.
Run: python tools/sim/article_slot_946_test.py"""
import os
import re
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


import yaml  # noqa: E402
from engine import threads  # noqa: E402

W = {"town": "Parth", "wild": "the Greywood", "creatures": "wolves", "role": "innkeeper", "role2": "herbalist", "season": "autumn",
     "road": "the Red Road", "neighbour": "Hollin"}


def sign(role: str) -> str:
    th = {"made_by": "engine", "template": "threat", "words": {**W, "role": role}}
    return threads.signs_for(th, 3)                 # the third line of the threat signs is the one with {role}


s = sign("innkeeper")
check("1. the sign that found it: an innkeeper", s.startswith("An innkeeper of Parth"), s)
s = sign("herbalist")
check("2. a consonant role keeps 'A': a herbalist", s.startswith("A herbalist of Parth"), s)
check("3. a lower-case article in the middle of a line, through fill",
      threads.fill("They say {town} lost a {season} and an {role2} to it, and a {role} too.", W)
      == "They say Parth lost an autumn and a herbalist to it, and an innkeeper too.")
check("4. 'an' written before a consonant word is made 'a' (the slot decides, not the template)",
      threads.fill("an {role2} came", W) == "a herbalist came", threads.fill("an {role2} came", W))
check("5. a slot with no article is unchanged", threads.fill("The {role} of {town} and {Creatures}", W)
      == "The innkeeper of Parth and Wolves")
check("6. a capital slot with a vowel, {Role}, after an article", threads.fill("a {Role}", W) == "an Innkeeper")
check("7. a value that begins with a capital vowel", threads.fill("a {town}", {"town": "Embervale"}) == "an Embervale")
check("8. a word ending in 'a' before a slot is left alone", threads.fill("sea {role} and Ana {role2}", W) == "sea innkeeper and Ana herbalist",
      threads.fill("sea {role} and Ana {role2}", W))
check("9. an apostrophe before the article letter is not an article", threads.fill("Ma'a {role}", W) == "Ma'a innkeeper")
check("10. a slot the place could not fill still makes the line unusable", threads.fill("a {role} at {road}", {"role": "elder"}) == "")
check("11. a title template through fill: 'A {role}'s debt' with innkeeper", threads.fill("A {role}'s debt", W) == "An innkeeper's debt",
      threads.fill("A {role}'s debt", W))
check("11b. ...and the real title of data/rules/threads.yaml, whichever template holds it",
      any(threads.fill(t, W) == "An innkeeper's debt" for tpl in threads.T["templates"].values() for t in tpl.get("titles", [])
          if t == "A {role}'s debt"))

roles = set()                                       # every role the world can name: residents of places, and the roles file
for f in Path("data/world").rglob("*.yaml"):
    for m in re.finditer(r"residents: *\{([^}]*)\}", f.read_text(encoding="utf-8")):
        roles |= {k.strip() for k in re.findall(r"([a-z_]+):", m.group(1))}
roles |= {r["id"] for r in yaml.safe_load(Path("data/world/roles.yaml").read_text(encoding="utf-8")) if isinstance(r, dict) and "id" in r}
seasons = yaml.safe_load(Path("data/rules/pulse.yaml").read_text(encoding="utf-8"))["seasons"]["order"]
words = sorted({r.replace("_", " ") for r in roles} | set(seasons))
odd = [(w, threads.fill("a {x}", {"x": w})) for w in words
       if threads.fill("a {x}", {"x": w}) != ("an " if w[0] in "aeiou" else "a ") + w]
check(f"12. every role of the world and every season ({len(words)} words) is given the article its first letter asks",
      not odd and len(roles) > 40 and len(seasons) == 4, odd)
SILENT_H = ("hour", "honest", "honour", "honor", "heir")        # herb is not one here: 'a herbalist'
needs = [w for w in words if w[0] == "u" or any(x.startswith(h) for x in w.split() for h in SILENT_H)]
check("13. no word that can fill a slot after an article needs an exception (no leading u, no silent h)", not needs, needs)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
