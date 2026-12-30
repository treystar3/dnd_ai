"""(f1165) "need a hand with anything Maren?" was near to "Goodbye, Maren.", so she was handed that she is in Parth some days yet, and said it to whoever
used her name. A name that only calls to the one spoken with asks for nothing."""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib                                                                                                # noqa: E402
simlib.quiet_console()
from llm import embed                                                                                        # noqa: E402
from npc import authored                                                                                     # noqa: E402

FAILS = []


def check(n, ok, x=""):
    print("ok  " if ok else "FAIL", n, "" if ok else x)
    ok or FAILS.append(n)


for line, name, left in (("need a hand with anything Maren?", "Maren Holt", "need a hand with anything?"), ("Maren, are you all right?", "Maren Holt", "are you all right?"),
                         ("maren you got a bit of cord on you", "Maren Holt", "you got a bit of cord on you"), ("bloody hell Maren", "Maren Holt", "bloody hell"), ("Goodbye, Joss.", "Joss Tern", "Goodbye."),
                         ("Well, Joss, is it safe?", "Joss Tern", "Well, is it safe?"), ("Maren Holt!", "Maren Holt", "!"), ("Is that Maren's sword?", "Maren Holt", "Is that Maren's sword?"),
                         ("So you are Maren?", "Maren Holt", "So you are Maren?"), ("Who is Joss?", "Joss Tern", "Who is Joss?"), ("I came to see Ansa", "Maren Holt", "I came to see Ansa"), ("Hello", "", "Hello")):
    check(f"1. {line}", authored.uncalled(line, name) == left, authored.uncalled(line, name))

FERRY = {"id": "joss", "name": "Joss Tern", "knows": [{"id": "stays", "asked": ["Goodbye, Joss."], "text": "He is on the landing every morning."},
                                                     {"id": "plank", "asked": ["Is your boat sound?"], "text": "The boat has sprung a plank."}]}
known = lambda line: authored.known_lines(FERRY, line)
embed.whole = lambda line, others: [1.0 if line.lower() == x.lower() else 0.9 if {w.strip(".,!?").lower() for w in line.split()} & {"joss"} & {w.strip(".,!?").lower() for w in x.split()} else 0.1 for x in others]
for line in ("need a hand Joss?", "joss got any cord", "bloody hell, Joss"):
    check(f"2. his name alone brings up nothing he knows: {line}", not known(line).asked and not [i for i, _ in known(line).rows if i], known(line))
check("3. and what is asked, with his name or without, is asked", {"stays"} == known("Goodbye.").asked == known("Goodbye, Joss.").asked and known("Joss, is your boat sound?").asked == {"plank"}, known("Joss, is your boat sound?"))

print("\nALL PASS" if not FAILS else f"\nFAILED: {len(FAILS)}")
sys.exit(bool(FAILS))
