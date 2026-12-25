"""(f993) The word for somebody set against the player says so. It was `committed`, and the model took it for loyalty: a person just
given what they had waited for was marked with it, and from then on nothing they could agree to counted for the player. It is
`firmly_opposed` where a model picks it, and "firmly opposed" where it is read.
Held here: the judge's instructions, a typed act's list and both grammars offer the new word alone; one so marked is shown and told in
words, and one won over as before; words, goods, coin and a favour move no one so marked, while a found proof and force do; the mark
holds toward one character only; the start-up checks name the word when the lists come apart; an old mark holds no one.
Run: python tools/sim/firmly_opposed_993_test.py"""
import json
import random
import re
import sys
import types
import typing
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import act, checks, pulse, pulse_prompts, situation_parts, situations, targets
from llm import contracts
from llm.gateway import LLMError

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


OLD, NEW = "committed", "firmly_opposed"
has = lambda text, w: re.search(rf"(?<!\w){w}(?!\w)", text) is not None
RU, R = situations.S["rulings"], situations.S["reasons"]
g = simlib.campaign("firmly_opposed_993", seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
world, by = ws.world, ws.acting
town = pulse.town_of(world, "trading_square")
HERE = (list(ws.present) or list(ws.residents))[:2]
keeper, smith = HERE
checks.roll = lambda odds, rng=None, c=None: ("success", 1)              # the dice are not what is under test
told, asked = [], []
ws.narrate = lambda event, text="": told.append(str(event))
real = stub.a_JudgeVerdict
stub.a_JudgeVerdict = lambda u, k: asked.append(u) or real(u, k)


def trouble(**stands):
    """A trouble of its own in the square: `keeper` lays a danger on it, `smith` is harmed by it, both here, and a letter is found that
    tells on the keeper. `stands`: how either stands toward the character. Returns (the state, the thread)."""
    with ws.operation("test", "trouble") as op:
        st = store.load_world_state() or {}
        for k, v in pulse.empty_state(ws.minutes).items():
            st.setdefault(k, v)
        th = {"id": "th993", "title": "Hired blades", "tier": "rare", "place": "trading_square", "times": [ws.minutes, ws.minutes + 9 * 1440],
              "status": "active", "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "Blades for hire.",
              "effects": []}], "kind": "unrest", "groups": ["everyone"], "fallout": {"description": "", "effects": []}}
        st["threads"], st["effects"] = [th], []
        prop = {"people": [{"who": keeper.id, "stake": "blocks", "want": "left_alone"}, {"who": smith.id, "stake": "harmed", "want": "safety"}],
                "conditions": [{"on": "trading_square", "kind": "danger", "label": "hired blades in the square", "by": keeper.id,
                                "by_kind": "person"}],
                "evidence": [{"label": "a forged letter", "holder": "trading_square", "points_to": keeper.id, "certainty": "sure"}]}
        acc, _ = situations.check(contracts.SituationParts.model_validate(prop), store, world, "rare", random.Random(7), town=town, ways=False,
                                  now=ws.minutes, players=(by,))
        situation_parts.register(store, world, st, th, acc, ws.minutes, catalog=ws.catalog, ways=False)
        th["clues"][th["parts"][num(th, "evidence") - 1]["clue"]]["found"] = True
        for who, word in stands.items():
            th["parts"][num(th, "person", {"keeper": keeper, "smith": smith}[who].id) - 1]["willing"] = {by: word}
        store.save_world_state(st)
    assert op.state == "committed", op.state
    return st, th


def num(th, kind, who=""):
    return next(i + 1 for i, a in enumerate(th["parts"]) if a["kind"] == kind and (not who or a.get("who") == who))


def deed(kind, npc=keeper.id, **k):
    return {"kind": kind, "by": by, "npc": npc, "witnesses": sorted(n.id for n in HERE), "place": "trading_square", "coin": 0, "item": "",
            "count": 1, "degree": "success", "words_only": kind in RU["words_only_acts"], **k}


st, th = trouble(keeper=NEW, smith="open")
K, S, EV, DANGER = num(th, "person", keeper.id), num(th, "person", smith.id), num(th, "evidence"), num(th, "condition")

# ---- the word a model may pick
RULES = pulse_prompts.JUDGE_PARTS_SYSTEM
check("the judge's instructions never offer the word that reads as loyal", not has(RULES, OLD))
check("...they offer the new one, and say which way it and `open` point", has(RULES, NEW)
      and "open: willing to help the player. firmly_opposed: set against the player, even after persuasion or gifts." in RULES)
check("...and name every word a ruling may pick", all(has(RULES, w) for w in RU["changes"]), [w for w in RU["changes"] if not has(RULES, w)])
T = targets.targets_for(ws, by)
listed = act.request(ws, by, T, "speak up", "I speak up.").split("\nCHANGES:\n")[1].split("\nBECOMES ")[0]
check("a typed act's list offers the new word and not the old", has(listed, NEW) and not has(listed, OLD), listed)
for whose, shape in (("a typed act's", act.shape(ws, T)), ("the judge's", contracts.JudgeVerdict)):
    grammar = json.dumps(shape.model_json_schema())
    check(f"...and {whose} answer can be written with the new word alone", has(grammar, NEW) and not has(grammar, OLD))

# ---- how one so marked is shown
row = lambda k: next(t for t in T.rows if t.ref == f"{th['id']}#{k - 1}")
lines = situation_parts.parts_lines(store, world, th, by)
for whom, line in (("the judge", lines[K - 1]), ("a typed act's ruling", row(K).line)):
    check(f"one set against the player is shown to {whom} in words, with no underscore", "Now: firmly opposed toward the player." in line, line)
check("one won over is shown to both as before", all("Now: open toward the player." in x for x in (lines[S - 1], row(S).line)), lines[S - 1])
check("how either stands toward one character is shown to no other", not any("toward the player" in x for x in
                                                                            situation_parts.parts_lines(store, world, th, "second")))


# ---- what moves them
def moved(kind, because, about=0, becomes="wary", **k):
    kept, dropped = situation_parts.ruled(store, th, deed(kind, **k), [{"n": 1, "part": K, "who": 0, "becomes": becomes, "because": because,
                                                                       "about": about, "needs": []}], world=world)
    return [c["becomes"] for c in kept], [r for _, r in dropped]


HOW = (("nothing said", "persuade", "words", {}), ("nothing given", "gift", "goods", {"item": "salt"}), ("no coin", "gift", "coin",
       {"coin": 10 ** 6}), ("no favour done", "quest_done", "words", {}))
for how, kind, because, k in HOW:
    got = moved(kind, because, **k)
    check(f"{how} moves one firmly opposed", got == ([], [R["still_committed"]]), got)
got = moved("persuade", "words", becomes="refusing")
check("nor do words soften them into one who only refuses, whom a gift would move", got == ([], [R["still_committed"]]), got)
got = moved("persuade", "evidence", EV)
check("...the found letter shown to them does", got == (["wary"], []), got)
got = moved("assault", "force")
check("...and so does force", got == (["wary"], []), got)
check("the reason kept for it names them by the new word", R["still_committed"].endswith("one who is firmly opposed"), R["still_committed"])
kept, dropped = situation_parts.ruled(store, th, deed("persuade", smith.id), [{"n": 1, "part": S, "who": 0, "becomes": "wary", "because": "words",
                                                                              "about": 0, "needs": []}], world=world)
check("one won over is still moved by what is said", [c["becomes"] for c in kept] == ["wary"], dropped)
st, th = trouble(keeper="refusing")
got = [moved(kind, because, **k)[0] for _, kind, because, k in HOW]
check("...and one who only refuses, by all of these but the words", got == [[], ["wary"], ["wary"], ["wary"]], got)

# ---- the end, with its keeper fled: a grudge turns it into something else, good will ends it
for word, ending in ((NEW, "transformed"), ("wary", "achieved")):
    st, th = trouble(keeper=word)
    th["parts"][K - 1]["now"] = "fled"
    situation_parts.keep_changes(ws, st, th, deed("assault"), [{"n": 1, "part": DANGER, "who": 0, "becomes": "lifted", "because": "force",
                                                               "about": 0, "needs": []}])
    end = situation_parts.reading(store, world, st, th, ws.minutes)
    check(f"the danger lifted and its keeper gone {word.replace('_', ' ')}: {ending}", (end.over, end.ending) == (True, ending), end)


# ---- the judge marks one, and is shown the mark the next time
def judged(*changes):
    stub.changes = list(changes)
    with ws.operation("test", "the judge") as op:
        st = store.load_world_state()
        th = pulse.thread_of(st, "th993")
        try:
            kept = situation_parts.rule(ws, st, th, deed("persuade", smith.id))[1]
        except LLMError as e:
            kept = [{"becomes": f"no ruling: {str(e)[:160]}"}]
        store.save_world_state(st)
    assert op.state == "committed", op.state
    return th, [c["becomes"] for c in kept]


trouble()
th, kept = judged({"part": S, "becomes": NEW, "because": "words"})
check("the judge's mark is kept, and their yes then counts for nothing", kept == [NEW] and situation_parts.set_against(th, smith.id, by), kept)
check("...toward the one who acted, and no other character", not situation_parts.set_against(th, smith.id, "second"))
judged()
parts = asked[-1].split("\nPARTS:\n")[1].split("\nTHE ACT:")[0].split("\n")
check("...and the next request says it in words", "firmly opposed toward the player" in parts[S - 1] and not has(asked[-1], NEW), parts[S - 1])


# ---- a typed act that sets one against the player, told to the narrator and written on the page
def typed(what, becomes, **ruling):
    trouble()
    ws.present = list(HERE)
    T = targets.targets_for(ws, by)
    code = next(t.code for t in T.rows if t.ref == f"th993#{S - 1}")
    stub.act_ruling = {"why": "before everyone", "works": "It is done.",
                       "changes": [{"target": code, "becomes": becomes, "because": "skill"}], **ruling}
    told.clear(), shown.clear()
    text = f"I {what} before the whole square."
    with ws.operation("action:other", text) as op:
        ws.on_other(types.SimpleNamespace(kind="other", summary=what), text)
    assert op.state == "committed", op.state
    stands = pulse.thread_of(store.load_world_state(), "th993")["parts"][S - 1].get("willing")
    return stands, " ".join(told), " ".join(t for kind, t in shown if kind == "note")


ROLLED = {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"}}
for becomes, words, rolled, plain in ((NEW, "(firmly opposed)", "kick the stall over", "spit on the stall"),
                                      ("open", "(open)", "set the stall upright", "sweep the stall clean")):   # an act said twice keeps its ruling
    stands, narrator, page = typed(rolled, becomes, **ROLLED)
    check(f"an act that leaves one {words[1:-1]} tells the narrator so in words", stands == {by: becomes} and words in narrator
          and NEW not in narrator, (stands, narrator, page))
    stands, narrator, page = typed(plain, becomes, sense="yes")
    check("...and one that needs no roll writes the same on the page", stands == {by: becomes} and words in page and NEW not in page + narrator,
          (stands, narrator, page))

# ---- the lists cannot come apart unseen
fields = contracts.RulingChange.model_fields
swap = {NEW: OLD}
apart = types.SimpleNamespace(RulingChange=types.SimpleNamespace(model_fields={**fields, "becomes": types.SimpleNamespace(
    annotation=typing.Literal[tuple(swap.get(w, w) for w in typing.get_args(fields["becomes"].annotation))])}))
said = [x for x in situations.rulings_problems(apart) if "RulingChange.becomes" in x]
check("start-up says so when the contract keeps the old word and the data the new one", not situations.rulings_problems()
      and len(said) == 1 and OLD in said[0] and NEW in said[0], said)
C = {**targets.CH, "changes": {swap.get(w, w): v for w, v in targets.CH["changes"].items()}}
said = targets.problems(C)
check("...and when the list for a typed act keeps it", not targets.problems() and any(f"'{NEW}' is missing" in x for x in said)
      and any(f"changes.{OLD}:" in x for x in said), said)

# ---- a mark from a save made before
st, th = trouble(keeper=OLD)
got = moved("persuade", "words")
check("words move someone marked in an older save", not situation_parts.set_against(th, keeper.id, by)
      and got == (["wary"], []), got)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
