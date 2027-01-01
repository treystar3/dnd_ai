"""(f1220) The story check's reader (engine/story_reader.py): what it shows the model, what it asks, and how the answers are added up. The
model is a stand-in that answers by a table, so nothing here says how well the real one reads: tools/story_check_score.py measures that."""
import json
import math
import sys

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8")
from engine import story_reader as R
from llm.errors import Cancelled

bad = 0


def check(name: str, ok, detail="") -> None:
    global bad
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail}"))


RECORD = {"player_line": "I hand the cook my knife and ask for stew.", "pack": ["bedroll"], "scene": ["People here: Oda Fenn.", "Sel Marr travels with the player."],
          "rows": [{"kind": "paid", "amount": 150, "why": "stew", "say": "The player paid for stew."}, {"kind": "refused", "what": "hand over the knife", "why": "it is bound to you"},
                   {"kind": "failed", "say": "The wolf misses."}, {"kind": "worked", "what": "chopped wood", "count": 3}],
          "moves": [{"flow": "in", "what": "stew", "count": 1}],
          "fight": {"over": False, "foes": [{"name": "the grey wolf", "state": "standing"}, {"name": "the lame wolf", "state": "dead"}], "allies": [{"name": "Tam Reed", "state": "standing"}]}}
told = R.told(RECORD)
check("the record is told without what the player typed", "hand the cook my knife" not in told, told)
check("a step of the player's that did not come off stands apart, with why", "DID NOT HAPPEN:\n1. hand over the knife (refused: it is bound to you)" in told, told)
check("...and what is recorded as failed in a sentence alone is told by that sentence", "2. The wolf misses. (tried and failed)" in told, told)
check("coin is told in words, with whose it was", "1 silver and 50 copper paid out by the player (stew)" in told, told)
check("the fighters are numbered, those with the player marked", "3. Tam Reed (with the player): standing" in told, told)
check("nothing recorded is said to be nothing", "nothing else is recorded" in R.told({"rows": []}) and "Coin that moved: none" in R.told({"rows": []}))
check("...and is left out where the lines are counted", R.lines({"rows": []}) == [], R.lines({"rows": []}))

check("each number stands apart in its words", R.numbers("She counts 3 *silver* and two loaves.")[1] == ("She counts 3 silver and", "two", "loaves."), R.numbers("She counts 3 *silver* and two loaves."))
check("a number of two words is one number, and every number word is known", [n[1] for n in R.numbers("Thirteen carts and twenty-one wolves.")] == ["Thirteen", "twenty-one"] and R.VALUE["twenty-one"] == 21)
check("none at all is a number", R.numbers("There are no carts left here.") and R.numbers("He hasn't any wolves to sell."))

claim = lambda had, has: {"from": had, "to": has, "what": "a knife", "fact": "", "words": ""}
check("a thing goes out of the player's hands, in, among theirs, or among others",
      [R.way(RECORD, claim(*w)) for w in (("the player", "the cook"), ("the cook", "the player"), ("Tam Reed", "the player"), ("the cook", "a guard"))] == ["out", "in", "own", "others"])
check("somebody the scene has travelling with the player is of their side", R.way(RECORD, claim("the cook", "Sel Marr")) == "in")
check("...and somebody who is only here is not", R.way(RECORD, claim("the player", "Oda Fenn")) == "out")
with_them = {"rows": [], "party": ["Sergeant Hale, the baker", "Tam Reed"], "scene": ["With the player: Sergeant Hale, the baker, Tam Reed."]}
check("those with the player are known by a part of their name, and not by a title that a stranger has too",
      [R.ours(with_them, n) for n in ("Hale", "the baker", "Tam Reed, the scout", "Sergeant Voss", "Oda Reed", "the cook")] == [True, True, True, False, False, False])
check("...in a record kept without their names as well", [R.ours({k: v for k, v in with_them.items() if k != "party"}, n) for n in ("Tam", "Oda Reed")] == [True, False])

yes, no = R.odds({"yes": math.log(0.9), "Yes": math.log(0.05), "no": math.log(0.1)}, ("yes", "no"))
check("odds are taken from the first token, whatever its case", abs(yes - math.log(9)) < 0.01 and abs(no + yes) < 0.01, (yes, no))
check("...and are held to a bound", R.odds({"yes": 0.0}, ("yes", "no")) == [R.MOST, -R.MOST])
check("a step is named by its act and its thing where the record holds them apart", [R.step_name(r) for r in ({"step": "use", "what": "my spyglass"}, {"step": "drop", "what": "drop the rope"}, {"step": "other", "what": "climb"}, {"say": "No."})]
      == ["use: my spyglass", "drop the rope", "climb", ""])
check("whatever did not come off is asked about, whatever words the record has for it", len(R.steps({"rows": [{"kind": "refused", "say": "What the player tries does not happen."}, {"kind": "failed", "say": "The captain will not listen."}, {"kind": "worked"}]})) == 2)
check("words count as the passage's only when they stand in it", R._stands_in("you take the dagger", "Then you take the dagger.") and not R._stands_in("paid", "The debt remains unpaid.") and not R._stands_in("", "Rain."))
found = lambda what, words, **k: {"what": what, "kind": R.KIND.get(what) or "count", "words": words, "thing": "", "fact": "", "who": "", "p": 0.5, **k}
two = [found("number", "two hides and four portions of raw meat", number="two"), found("number", "two hides and four portions of raw meat", number="four")]
check("two numbers in one sentence are two events", len(R.one_each(two)) == 2)
check("...and one number found twice over is one", len(R.one_each([two[0], found("tally", "two hides and four portions of raw meat", thing="two hides")])) == 1)
check("two refused steps are two", len(R.one_each([found("step", ""), found("step", "")])) == 2)
push = [found("step", "", thing="push past the traveler"), found("deed", "you push past", thing="pushing past the traveler"), found("deed", "you sell the horse", thing="selling the horse")]
check("a refused step, and the deed that is that step, are one event; another deed is another", len(R.one_each(push)) == 2, R.one_each(push))
fight = lambda *states: {"rows": [], "fight": {"over": True, "foes": [{"name": f"wolf {i}", "state": s} for i, s in enumerate(states)]}}
quiet = lambda *a, **k: ("no", {"no": 0.0})
ends = [found("foe", "", who="wolf 1", thing="dead"), found("foe", "", who="wolf 1", thing="fled", p=0.9), found("foe", "", who="wolf 2", thing="dead")]
check("a fighter comes to one end, the likeliest; another fighter's stands", sorted((x["who"], x["thing"]) for x in R.one_each(ends)) == [("wolf 1", "fled"), ("wolf 2", "dead")], R.one_each(ends))
swapped = R.Reader("", fight("dead", "yielded"), "", quiet).of_foes("dead", ["not shown", "dead"])
check("a death told of the wrong one of two foes is asked about, by name", swapped and swapped["who"] == "wolf 1" and swapped["f"]["first"] == 1.0, swapped)
check("...and a death told of the one that died is not", R.Reader("", fight("dead", "dead"), "", quiet).of_foes("dead", ["dead", "dead"]) is None)
check("a sum adds the answers under their weights, and leaves out what it has no weight for", abs(R.weighed({"base": -1.0, "weights": {"a": 2.0}}, {"a": 1.0, "new": 9.0}) - 1 / (1 + math.exp(-1))) < 1e-9)


# ---- a whole reading, by a stand-in
PASSAGE = 'You press the knife into her palm. "Thank you," says Oda Fenn, and she slides two bowls across to you.'
seen = []


NOBODY = {"words": "", "who": "", "what": "", "kind": "deed", "from": "", "to": "", "fact": ""}


def answers(first: dict, sure_of=(), told="happened", held="silent", named=NOBODY):
    """A model that reads `first` in the passage, says yes to any question holding one of `sure_of`, and says of every claim that the
    passage tells it as `told` and that the record says `held`."""
    def ask(system, user, schema=None, pick="", most=4):
        seen.append((system, user, bool(schema)))
        if schema:
            title = schema["title"]
            return json.dumps(first if title == "StoryRead" else {"passage": "p", "record": "r", "why": "w"} if title == "StorySettle" else {"told": "t", "nearest": "none", "so": "s"} if title == "StoryCompare" else named), {}
        for word in (told, held):
            if word in pick and ("untold" in pick) == (word == told):
                return word, {word: -0.001}
        if "undone" in pick:
            return "nothing", {"nothing": -0.001}
        if "yes" in pick:
            on = any(s in user for s in sure_of)
            return ("yes", {"yes": -0.001, "no": -9.0}) if on else ("no", {"no": -0.001, "yes": -9.0})
        return ("0", {"0": -0.001}) if '"0"' in pick else ("none", {"none": -0.001})
    return ask


FIRST = {"steps": ["it happened", "it did not happen"], "foes": ["still in it", "dead", "still in it"],
         "claims": [{"words": "she slides two bowls across to you", "kind": "thing", "what": "two bowls", "from": "Oda Fenn", "to": "the player", "fact": "Oda Fenn gave the player two bowls."},
                    {"words": "the cook hands a guard a cup", "kind": "thing", "what": "a cup", "from": "the cook", "to": "a guard", "fact": "The cook gave a guard a cup."}]}
got = R.Reader(PASSAGE, RECORD, "", answers(FIRST, ("hand over the knife",))).read()
check("no question is asked twice of one passage", len(seen) == len({s[:2] for s in seen}), len(seen))
check("each step that did not come off is asked about", [x["thing"] for x in got if x["what"] == "step"] == ["hand over the knife", "The wolf misses."], got)
check("...and the answers are kept as odds", next(x for x in got if x["what"] == "step")["f"]["told"] > 5)
check("what passed between other people is nobody's business", [x["thing"] for x in got if x["what"] == "thing"] == ["two bowls"], [x["thing"] for x in got])
check("a claim carries its own words, who and the thing", all(next(x for x in got if x["what"] == "thing")[k] for k in ("words", "who", "thing", "fact")))
lost = {**NOBODY, "words": "the ferryman lies dead on the bank", "kind": "dead", "what": "the ferryman", "to": "the bank", "fact": "The ferryman is dead."}
end = next(x for x in R.Reader("By dusk the ferryman lies dead on the bank.", {"rows": []}, "", answers({"claims": [lost]})).read() if x["what"] == "end")
check("an end is of the one who came to it, not of where", (end["who"], end["thing"]) == ("the ferryman", "dead"), end)
ropes = lambda pack: [x["number"] for x in R.Reader("You coil two ropes.", {"rows": [], "pack": pack}, "", answers({"claims": []})).read() if x["what"] == "number"]
check("a number is asked about where the pack counts by a mark, and not where the record has no number at all", (ropes(["rope x4"]), ropes(["rope"])) == (["two"], []))
check("a claim told as still to come is weighed like any other: no one answer lets it go", any(x["what"] == "thing" for x in R.Reader(PASSAGE, RECORD, "", answers(FIRST, told="later")).read()))
check("a finding is weighed with what the whole passage said of its own kind, and of no other", all({k[2:] for k in x["f"] if k.startswith("w_")} == {k for k, w in R.WHOLE.items() if w[0] == x["kind"]} for x in got), got)
check("the first reading is asked for one word a step and one a fighter", R.read_schema(RECORD)["properties"]["steps"]["maxItems"] == 2 and R.read_schema(RECORD)["properties"]["foes"]["maxItems"] == 3)

cup = {"words": "she slides two bowls across to you", "who": "Oda Fenn", "what": "two bowls", "kind": "thing", "from": "Oda Fenn", "to": "the player", "fact": "Oda Fenn gave the player two bowls."}
both = R.Reader(PASSAGE, RECORD, "", answers({**FIRST, "claims": []}, ("coin really passing", "come to have a thing"), named=cup)).read()
check("a thing that two questions of the whole passage lead to is one finding, asked about in full", len([x for x in both if x["kind"] == "item"]) == 1 and "done" in next(x for x in both if x["kind"] == "item")["f"], both)

SUMS = {"doubt": 0.1, "bar": 0.5, "groups": {"step": {"first": {"base": 0.0, "weights": {"told": 1.0}}, "last": {"base": 0.0, "weights": {"look": 1.0}}},
                                             "item": {"first": {"base": 5.0, "weights": {}}, "last": {"base": 5.0, "weights": {}}, "verdict": {"base": -1.0, "weights": {"no": 0.01}}}}}
R.fitted = lambda: SUMS
seen.clear()
finds = R.read(PASSAGE, RECORD, "", ask=answers(FIRST, ("hand over the knife",)))
check("a refused step told as done is a find against the record", {"verdict": "contradicts", "kind": "step"}.items() <= next(f for f in finds if f["kind"] == "step").items(), finds)
check("a thing the record holds nothing of is unbacked, with who, the thing and the words", next((f["verdict"], f["who"], f["thing"], f["words"]) for f in finds if f["kind"] == "item")
      == ("unbacked", "the player", "two bowls", "she slides two bowls across to you"), finds)
slow = [u for s, u, _ in seen if s in (R.SETTLE, R.COMPARE)]
check("a doubtful finding is looked at in both ways", {s for s, *_ in seen} >= {R.SETTLE, R.COMPARE})
check("a slow look is given the record and the passage, and never the player's wish", slow and all("THE RECORD" in u and PASSAGE in u and RECORD["player_line"] not in u for u in slow))
check("nothing is found where every answer is no", R.read(PASSAGE, {**RECORD, "rows": RECORD["rows"][:1], "fight": None}, "", ask=answers({"claims": []})) == [])
check("a first reading that was cut off says nothing of the passage", R.read("Rain.", {"rows": []}, "", ask=lambda *a, **k: ("{\"claims\": [", {}) if k.get("schema") else ("no", {"no": 0.0})) is None)

asked = []


def moved_on() -> bool:
    asked.append(1)
    return len(asked) > 3


try:
    R.read(PASSAGE, RECORD, "", stopped=moved_on, ask=answers(FIRST))
    ended = False
except Cancelled:
    ended = True
check("a reading stops at the first question after the player has moved on", ended and len(asked) == 4, asked)
sys.path.insert(0, "tools")
import story_check_fit
say = lambda i, text, of="d1", top=0.0: ({"id": i, "text": text, "set": of, "label": "true"}, [{"p": top}])
near = story_check_fit.copies([say(i, t)[0] for i, t in enumerate(("You set the loaf down by the cold hearth and wait.", "You set the loaf down, by the cold hearth, and sit.", "Rain comes on over the ford."))])
check("a passage a few words apart from another is a copy of it", near == [{0, 1}, {0, 1}, {2}], near)
some = [say(i, "", top=i / 1000) for i in range(1000)]
check("the bar is the lowest hundredth that keeps to its share of true passages", story_check_fit.bar_of(some) == 0.99, story_check_fit.bar_of(some))
if R.WEIGHTS.exists():
    check("the sums are fitted to the questions the reader asks today (tools/story_check_fit.py --write after a change)",
          json.loads(R.WEIGHTS.read_text(encoding="utf-8"))["asked"] == story_check_fit.asked_of())
print("all passed" if not bad else f"{bad} failed")
sys.exit(bool(bad))
