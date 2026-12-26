"""(f999) An accent does not give a temper. The Sunscar tongue's manner said its speaker "is warm and courteous", and that line goes
into every reply of anyone from the south who does not speak Common as a native, whatever their own traits.
Held here: no tongue of either file says a temper, in the data or in the line a speaker is given; the startup check refuses one by
name, read by whole words; its list of words is data, and a missing or empty one fails the check.
Run: python tools/sim/accent_temper_999_test.py"""
import copy
import re
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 4)
simlib.install(stub)
from engine import data_check, quirks, voice_profile as vp

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


# the plan's words, held here apart from the data's list, so a word dropped from it shows
TEMPERS = ("warm", "courteous", "kind", "cold", "friendly", "cheerful", "polite", "proud", "humble", "generous")
TONGUES = {**quirks.Q["tongues"], **vp.S["tongues"]}
says = lambda line: [w for w in TEMPERS if re.search(rf"\b{w}\b", line, re.I)]

found = {t: says(s["manner"]) for t, s in TONGUES.items() if says(s["manner"])}
check(f"no tongue of either file gives a temper in its manner ({len(TONGUES)} tongues)", not found, found)

given = {}
for tid in TONGUES:
    culture = next((c for c, s in vp.S["cultures"].items() if s.get("tongue") == tid), None)
    for fluency in ("learner", "fluent"):
        if culture:
            given[(tid, fluency)] = vp.manner({"speech": {"culture": culture, "fluency": fluency}})
told = {k: says(v) for k, v in given.items() if says(v)}
check("...nor does the line any speaker with that tongue is given in a reply", given and all(given.values()) and not told,
      (told, [k for k, v in given.items() if not v]))


def refused(tid, word):
    wrong = copy.deepcopy(TONGUES)
    wrong[tid]["manner"] = wrong[tid]["manner"] + f"; is {word} with strangers"
    return data_check.voice_problems(wrong)


missed = [(t, w) for t in TONGUES for w in TEMPERS if not any(f"'{t}'" in p and w in p for p in refused(t, w))]
check("a tongue given any word for a temper, in either file, is refused by name and word", not missed, missed[:5])
check("...capitals too", any("'rime'" in p for p in refused("rime", "Warm")), refused("rime", "Warm"))
check("...read by whole words: 'warmly', 'kindle', 'coldness', 'unkind' are not refused",
      all(refused("ironvein", w) == [] for w in ("warmly", "kindle", "coldness", "unkind")),
      [p for w in ("warmly", "kindle", "coldness", "unkind") for p in refused("ironvein", w)])
check("the data's own tongues pass the startup check", data_check.voice_problems() == [], data_check.voice_problems())

real_load = data_check._load
for label, value in (("missing", None), ("empty", []), ("no list of words", "warm")):
    def load(rel, value=value):
        d = real_load(rel)
        if str(rel).endswith("speech.yaml"):
            d = {k: v for k, v in d.items() if k != "temper_words"}
            if value is not None:
                d["temper_words"] = value
        return d
    data_check._load = load
    try:
        got = data_check.voice_problems()
    finally:
        data_check._load = real_load
    check(f"the list of words {label}: the check fails", any("temper_words" in p for p in got), got)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
