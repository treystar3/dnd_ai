"""(f1032) The check for sentences in spoken words that only judge the listener's trouble or state a general truth (engine/verdicts.py,
data/rules/verdicts.yaml; docs/design/86_townsfolk_voices.md step 1), and the cut that drops them.

Held here, on sentences the trial never marked:
- the shape rule alone catches each form (a verdict on "that", a hard-to line, a general truth) when there is no embedder, or it fails;
- fine sentences stay, a question and a sentence of two words or fewer are never judged, and nothing outside quotation marks is read;
- with an embedder a sentence near the bad bank is caught at the data's two thresholds, and not below either;
- the general-truth pattern can be asked alone;
- plain facts about a particular person, place, thing or event stay (a false catch loses a fact, a miss only costs style);
- a shape hit stands whatever the embedder makes of it;
- the cut drops the sentences and a judging clause that ends a sentence, keeps paragraphs, never leaves an empty pair of quotation
  marks, and answers "" when no spoken words are left or a tag or colon would be left broken;
- the start-up check refuses a broken table.
Run: python tools/sim/verdicts_1032_test.py"""
import copy
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from engine import data_check, verdicts
from llm import embed

bad: list[str] = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def said(*lines):
    return " She waits. ".join(f'"{x}"' for x in lines)


# ---- the shape rule alone (the stub has no embedder)
embed.reset()
check("the stub has no embedder", not embed.available())
JUDGING = ["That's a dreadful business.", "Oh, that's a cruel blow.", "What a miserable fate for you.", "Well, this sounds like a sorry pity.",
           "That must have been awful for you.", "It's difficult to bear.", "That is a sad thing!",
           "Grief does strange things to us all.", "Every man has a debt somewhere.", "We all lose something.", "But sometimes a soul needs quiet."]
for s in JUDGING:
    got = verdicts.found(said(s))
    check(f"caught by shape: {s}", got == [s], got)
FINE = ["That's a heavy barrel.", "He was a bad customer.", "Bring your boots by the fire.", "A man came by asking after you.",
        "The oven smokes when the wind turns.", "I lost my brother to that river.", "It's difficult clay, but it fires well."]
for s in FINE:
    got = verdicts.found(said(s))
    check(f"left alone: {s}", got == [], got)
check("a question is never judged", verdicts.found(said("Is that a hard thing to carry?", "Do we all lose something?")) == [])
check("two words or fewer are never judged", verdicts.found(said("Terrible business.", "Such pity.", "Life is.")) == [])
check("words outside quotation marks are not read", verdicts.found('That is a sad thing. "Sit down by me."') == [])
check("curly quotation marks and apostrophes are read", verdicts.found("“That’s a dreadful business.” He nods.") == ["That’s a dreadful business."])
two = '"Sit down. That\'s a dreadful business." He nods. "We all lose something."'
check("each judging sentence of a passage, in order", verdicts.found(two) == ["That's a dreadful business.", "We all lose something."], verdicts.found(two))

# ---- plain facts stay, and more judging lines than the bank or the trial hold; the misses are listed so a change to them is seen
PLAIN = ["That's the only way across the river.",
    'That is my business, not yours.',
    "It's difficult to reach the mine in snow.",
    'A man named Tobin saw your sister.',
    'Some men took the north road.',
    'We all saw the fire.',
    'The road is washed out past the mill.',
    'Every one of these costs two silver.',
    "That's the way the carter went.",
    "It's a short walk to the smithy.",
    'That is our well, by the oak.',
    "It's a hard frost this morning.",
    "That's a heavy cart for one mule.",
    'It was a rough crossing last spring.',
    "That's the business I told you about.",
    'A woman is waiting by the door.',
    'A man came asking about the horse.',
    'Some people from Redstone bought the lot.',
    'Every man in the watch has a lantern.',
    'We all have to be at the gate by noon.',
    'Grief took my mother that winter.',
    'Death came to Parth in the spring.',
    'The world ends at those hills, they say.',
    "That's a strange mark on your sleeve.",
    "It's too heavy to lift alone.",
    "That's a sad excuse for a fence.",
    'This is the thing I found in the well.',
    'Life is cheaper here than in Redstone.',
    'Time is up for the Miller boy.',
    'That sounds like the night watch.',
    'It seems the bridge toll has doubled.',
    'A soul could get lost in the north wood.',
    'Some folk say the ferryman drinks.',
    'Fear of the wolves keeps Old Bett indoors.']
OTHERS = ["That's a cruel thing to go through.",
    'What a lonely way to live.',
    'That is a terrible weight for anyone.',
    "It's a shame, to be sure.",
    'That must be a heavy burden.',
    'Such a sorry business for all of us.',
    'That sounds awful.',
    'That must have been terrible for you.',
    "It's a sad thing to lose.",
    'Oh, what a tragedy.',
    'Grief has a long reach.',
    'Fear makes fools of everyone.',
    'Every soul needs a place to rest.',
    'We all carry something.',
    'Some things never mend.',
    'Time changes all of us.',
    'A person can only bear so much.',
    'Loss is the price of loving.',
    "That's a lot for one heart.",
    'Nobody should have to face that alone.',
    "You've had a rotten run of it."]
MISSED = ['What a lonely way to live.',
    'Loss is the price of loving.',
    "That's a lot for one heart.",
    'Nobody should have to face that alone.',
    "You've had a rotten run of it."]
caught = [s for s in PLAIN if verdicts.found(said(s))]
check(f"none of {len(PLAIN)} plain lines is caught", caught == [], caught)
missed = [s for s in OTHERS if verdicts.found(said(s)) != [s]]
check(f"{len(OTHERS) - len(MISSED)} of {len(OTHERS)} judging lines are caught by shape, the rest as listed", missed == MISSED, missed)
check('"Mr." does not end a sentence', verdicts.cut('"I saw Mr. Hale. That\'s a dreadful business."', ["That's a dreadful business."]) == '"I saw Mr. Hale."')

# ---- what a verdict runs on to: a thing, a person, a number or a place told of makes it a fact
RUNS_ON = ["That's a heavy thing to carry onto my doorstep.", "It's a cruel thing to live with every night.", "What a dreadful thing to say to anybody.", "That's a bit of a pity for ya.", "That's a lot for one person to carry around.",
           "Oh, that's a cruel thing for any man to bear, especially one who looks out for his kin.", "That doesn't sound right at all.", "Most folks find their way by following what they know best."]
missed = [s for s in RUNS_ON if verdicts.found(said(s)) != [s]]
check("a verdict that runs on with nothing told is caught", missed == [], missed)
TELLS = ["It's a shame to lose the north field.", "It's a terrible thing to say about the reeve.", "It's a terrible thing to say about Breth.", "It's a pity to lose two mules.", "It's a shame to lose 3 boats.",
         "It's a hard thing to carry over there.", "It's a sorry thing to happen at market.", "That's a sad thing to hear about your mother.", "It's a sad thing to know he hanged himself.",
         "It's a terrible thing to happen to a miller.", "It's a pity to lose our best hand.", "It's a shame she left.", "That's a lot of flour.", "That doesn't sound like the bell.", "Most folks here stay busy with the orchards."]
caught = [s for s in TELLS if verdicts.found(said(s))]
check("one that tells of a thing, a person, a number or a place is not", caught == [], caught)

# ---- the general-truth pattern alone
mixed = said("That's a dreadful business.", "Every man has a debt somewhere.", "Would we all lose something?")
check("general_only is the general truth alone", verdicts.general_only(mixed) == ["Every man has a debt somewhere."], verdicts.general_only(mixed))

# ---- nearness in meaning, on vectors the test sets: dot with the bad bank and with the fine bank
V = verdicts.V
NEAR = {"The hearth keeps no promises to anybody.": (0.75, 0.20),     # near the bad bank
        "Ovens remember who fed them last.": (0.70, 0.20),            # below 0.72
        "Barley wants a dry floor beneath it.": (0.75, 0.72),         # not 0.05 nearer than fine
        "Candles burn down whether watched.": (0.77, 0.70)}           # just over both
sent: list[str] = []


def fake(texts):
    sent.extend(texts)
    out = []
    for t in texts:
        if t in V["bad"]:
            out.append([1.0, 0.0, 0.0])
        elif t in V["fine"]:
            out.append([0.0, 1.0, 0.0])
        else:
            a, b = NEAR.get(t, (0.0, 0.0))
            out.append([a, b, math.sqrt(max(0.0, 1 - a * a - b * b))])
    return out


got = verdicts.found(said(*NEAR), embed=fake)
check("near the bad bank and nearer it than the fine one is caught, not below either line",
      got == ["The hearth keeps no promises to anybody.", "Candles burn down whether watched."], got)
four = list(NEAR)
NEAR["That's a heavy thing to carry."] = (0.50, 0.60)                 # the fine bank's heavy barrel is nearer
check("a shape hit stands though the fine bank is nearer", verdicts.found(said("That's a heavy thing to carry."), embed=fake)
      == ["That's a heavy thing to carry."])
check("without an embedder the same sentences pass", verdicts.found(said(*four)) == [])
check("an embedder that answers nothing leaves the shape rule to decide",
      verdicts.found(said("That's a dreadful business.", *four), embed=lambda t: None) == ["That's a dreadful business."])
sent.clear()
verdicts.found(said("Is it far?", "Aye, far."), embed=fake)
check("nothing to judge, nothing embedded", sent == [], sent[:3])
h = simlib.stand_in(embed=lambda model, input, keep_alive=None: {"embeddings": fake([t.removeprefix("clustering: ") for t in input])},
                    name="fake embedder")
check("the game's own embedding path is the default", verdicts.found(said("The hearth keeps no promises to anybody.")) ==
      ["The hearth keeps no promises to anybody."])
h()


def broken(**kwargs):
    raise ConnectionError("gone")


embed._cache.clear()
h = simlib.stand_in(embed=broken, name="broken embedder")
check("a failing embedder: the shape rule decides", verdicts.found(said("That's a dreadful business.", "Ovens smoke in autumn."))
      == ["That's a dreadful business."])
h()
embed.reset()

# ---- the cut
text = '"Sit down. That\'s a dreadful business." He pulls out a stool. "Have you eaten?"'
out = verdicts.cut(text, verdicts.found(text))
check("the sentence goes, the rest stays", out == '"Sit down." He pulls out a stool. "Have you eaten?"', out)
out = verdicts.cut('"That\'s a dreadful business." She sets down the jar. "Sit."', ["That's a dreadful business."])
check("a quote with nothing left goes with its marks", out == 'She sets down the jar. "Sit."', out)
for t in ('"That\'s a dreadful business." She looks away.', "“That’s a dreadful business.”", '"" She shrugs.', "She shrugs."):
    out = verdicts.cut(t, verdicts.found(t))
    check(f"no spoken words left is nothing: {t}", out == "", out)
for t in ('"Sit," she says, "that\'s a dreadful business."', 'He says: "That\'s a dreadful business." Then he nods. "Sit."',
          '"That\'s a dreadful business!" she cries. "Sit."', '"That\'s a dreadful business," she says. "Sit."',
          '"Sit." She says, "That\'s a dreadful business."', '"Sit. That\'s a dreadful business!" she cries.'):
    out = verdicts.cut(t, verdicts.found(t))
    check(f"a tag would be left broken, so nothing: {t}", out == "", out)
t = '"Sit down. That\'s a dreadful business," she says.'
out = verdicts.cut(t, verdicts.found(t))
check("the words kept take the comma the tag needs", out == '"Sit down," she says.', out)
t = '"Sit down."\n\nShe pours.  "That\'s a dreadful business."\n\n"Eat."'
out = verdicts.cut(t, verdicts.found(t))
check("paragraph breaks stay", out == '"Sit down."\n\nShe pours.\n\n"Eat."', repr(out))
t = '"Take the pass, but it\'s a rough way after rain, so bring rope."'
check("a clause that does not end the sentence stays, with what follows it", verdicts.cut(t, []) == t, verdicts.cut(t, []))
t = '"My boat sank off the point, and it was a hard time for all of us." He coils the rope.'
out = verdicts.cut(t, verdicts.found(t))
check("a judging clause hung on a sentence's end is dropped", out == '"My boat sank off the point." He coils the rope.', out)
t = '"The mill burned, but that\'s a cruel way to lose it," he says.'
out = verdicts.cut(t, [])
check("the clause goes before a tag, the comma stays", out == '"The mill burned," he says.', out)
t = '"The mill burned, and it was a hard thing, was it not?" "The mill burned, and it took the barn."'
check("a question and an ordinary clause stay", verdicts.cut(t, []) == t, verdicts.cut(t, []))
t = 'He nods. "Sit by the fire."'
check("a clean passage is unchanged", verdicts.cut(t, []) == t)

# ---- the start-up check
check("the table as it stands passes", data_check.verdicts_problems() == [], data_check.verdicts_problems())


def broke(change):
    D = copy.deepcopy(V)
    change(D)
    return data_check.verdicts_problems(D)


CONFIDED = ["Oh, that's a heavy thing to have seen happen.", "That's no small thing to be worrying about so late at night.", "That ain't a pleasant thought for any man, or elf, to carry around these parts.",
            "That's a heavy thing to carry around with you, friend.", "That's a worrying thing to hear on such a night.", "Oh, that's a shame for him."]
check("told of the listener's own life, \"that\" with such a word judges it when nothing told follows; elsewhere it stands",
      verdicts.found(said(*CONFIDED), embed=lambda t: None, confided=True) == CONFIDED and verdicts.found(said(*CONFIDED), embed=lambda t: None) == []
      and verdicts.found(said("That's a good barrel.", "That's a hard road in winter, take the ferry.", "That's a strange thing to do, the bridge is out.", "That's a hard thing to mend, ask Pell.", "That's a troubling thing, and wolves took two men there.",
                               "That's a strange thing to do with the bridge out.", "That's a shame with the inn full tonight.", "That's a pity, wolves.", "That's a nasty business, go by day, not at night.", "That's a serious business, go to him.", "That's a small thing, have it.",
                               "That's a strange thing to say, and not so.", "That's a serious worry, say no."), embed=lambda t: None, confided=True) == [])
check("an empty bank is refused", broke(lambda D: D.update(bad=[])))
check("a threshold out of range is refused", broke(lambda D: D.update(near=1.5)) and broke(lambda D: D.update(margin="a bit")))
check("a pattern that does not compile is refused", broke(lambda D: D["patterns"].update(hard="(")))
check("a pattern missing is refused", broke(lambda D: D["patterns"].pop("general")))
check("an empty noun list is refused", broke(lambda D: D.update(nouns=[])))
check("an empty adjective list is refused", broke(lambda D: D.update(adjectives=[])))

print(f"{len(bad)} failed" if bad else "all passed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
