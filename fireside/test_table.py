"""python -m unittest fireside.test_table   No model: a scripted one answers, and only what the real one's grammar would have let it write.
With FIRESIDE_URL set to a server that is up, it is also asked whether it takes every one of those shapes."""
import json
import os
import re
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from random import Random
from unittest.mock import patch

from fireside import mind, rules, shape
from fireside.__main__ import text_game
from fireside.scene import outlook, said, scene, story, when
from fireside.server import Game, serve
from fireside.table import Table
from fireside.view import view
from fireside.words import Names, newcomers, own, says_as_much, strangers
from fireside.world import AWAY, YOU, World


DONE, HANDED = "You do it, and there is nobody about who minds.", "She hands you the cleaver and looks somewhere else."
PLAIN: dict = {"at": None, "carried off to": shape.NOWHERE, "in hand": "nothing", shape.LEARNED: shape.NO_NEWS, "lying there": [],
               shape.CHANGED: shape.AS_IT_WAS, shape.KNOWS: shape.NO_WISER, "thinks of Rook": shape.BEFORE, shape.WANTS_NOW: shape.SAME,
               "from now on": shape.NO_MORE, "so no longer": "nothing"}


def accepts(grammar: str, text: str) -> bool:
    """Whether the model could have written it. No shape here refers to itself, so each is a regular expression spelt another way."""
    named = dict(line.split(" ::= ", 1) for line in grammar.splitlines())

    def spelt(body: str) -> str:
        parts = re.findall(r'("(?:\\.|[^"\\])*")|(\[(?:\\.|[^\]\\])*\])|([a-z]\w*)|(\{\d+,\d+\}|[()|?*+])', body)
        return "(?:" + "".join(re.escape(json.loads(quoted)) if quoted else spelt(named[name]) if name else letters or sign
                               for quoted, letters, name, sign in parts) + ")"
    return bool(re.fullmatch(spelt(named["root"]), text))


def could(w: World, wanted: str, answer: dict) -> bool:
    """Whether the model could have answered that. Here whatever it points to goes by its code, and there it is named as it is listed."""
    return accepts(shape.grammar(wanted), spelt(w, filled(w, wanted, answer)))


def spelt(w: World, answer: dict) -> str:
    """As the model would have written it. Whoever is new goes by what it called them, with their code behind it."""
    new = {f"n{n}": name for n, name in enumerate(answer["not listed"] if "not listed" in answer else (), 1)}
    return re.sub(r'(?<=: )"(n\d)"', lambda code: shape.word(f"{new.get(code[1], 'nobody')} ({code[1]})"), shape.written(w, answer))


def filled(w: World, wanted: str, answer: dict) -> dict:
    """A ledger, with the plain answer to whatever it is asked and says nothing of: all is where it was, and as before."""
    if "as it ends" not in answer:
        return answer
    keys: list[str] = re.findall(r'"\\"([^"\\]+)\\": "', wanted)
    code = lambda key: re.sub(r".*\((\w+)\)$", r"\1", key)                                      # noqa: E731
    asked: dict[str, list[str]] = {}
    for key in keys[keys.index("as it ends") + 1:keys.index("silver")]:
        if key in PLAIN:
            asked[[*asked][-1]].append(key)
        elif key.endswith(")"):
            asked[code(key)] = []
    place = next(id for id in asked if id[0] == "l")                                            # of all the places, that is asked after first
    names = [key for key in keys[keys.index("not listed") + 1:keys.index("as it ends")] if key[0].isupper()]
    new = {row["name"] if row["name"] in names else row["code"]: row for row in answer["who that is"]}
    for n, met in enumerate(re.findall(r'"\\"([^"\\]+)" \(" " run', wanted.partition("as it ends")[0]), 1):                    # and whoever it brought in
        new.setdefault(f"n{n}", {"name": met, "is": shape.NO_ONE})
    new = dict(sorted(new.items()))
    who = {code: {k: v for k, v in row.items() if k not in ("code", "name")} for code, row in new.items()}

    def at(t):
        if t.at == YOU:
            return shape.WITH_YOU if t.kind == "person" else shape.STILL
        return t.at if t.at != w.things[YOU].at and t.at != place and t.id != YOU else "here" if t.kind == "person" else shape.LYING

    left = {id: {k: at(w.things[id]) if k == "at" else PLAIN[k] for k in asks} for id, asks in asked.items()}
    for id, said in answer["as it ends"].items():
        id = place if id == "here" else id
        left[id] = said if said.get("at") in (shape.DEAD, shape.FELL) else left.get(id, {}) | said          # the dead are asked nothing else
    whole = {**answer, "not listed": [row["name"] for code, row in new.items() if code not in names],
             "who that is": {name: {"is": shape.A_WORD} for name in names} | who | answer["names"], "as it ends": left}
    if time := re.search(rf'{shape.TIME}\\": " \("\\"([^"\\]+)', wanted):                                  # the first is what it was going to be
        whole[shape.TIME] = answer[shape.TIME] or time[1]
    return {k: v for k, v in whole.items() if k != "names" and (v or k in keys and k != "who that is")}


class Script:
    """A mind that says what it is told to, in order."""
    def __init__(self, *lines, world=None):
        self.lines, self.world, self.talks, self.asked, self.stop = list(lines), world, [], [], threading.Event()

    def ask(self, talk, wanted, **_):
        if isinstance(self.lines[0], dict):
            self.lines[0] = filled(self.world, wanted, self.lines[0])
        return self.next(talk, shape.grammar(wanted), lambda answer: spelt(self.world, answer))

    def break_off(self):
        self.stop.set()

    def tell(self, talk, **_):
        yield from re.findall(r"\S+\s*", self.next(talk, shape.PROSE, str))

    def next(self, talk, grammar, spelt):
        self.talks.append(talk)
        self.asked.append(talk[-1]["content"])
        line = self.lines.pop(0)
        assert accepts(grammar, spelt(line)), f"no model could have written {line}"
        return line


def guild_house(path=None) -> World:
    w = World(path)
    with w.together():
        hall, mill = w.new("place", "the guild house", look="an old granary", seen=True), w.new("place", "the mill", seen=True, ways=["l1"])
        w.set(hall.id, ways=[mill.id])
        w.new(YOU, "Rook", look="slight and young", at=hall.id, grit=rules.GRIT, coins=7)
        w.new("trait", "good with small tools", at=YOU, rank=2)
        oda = w.new("person", "Oda the butcher", look="broad, floury with bone dust", at=hall.id, coins=5, tough=1)
        w.fact(w.new("item", "a cleaver", at=oda.id).id, "dull and nicked")
        w.fact(oda.id, "waters the guild's meat", hidden=True, role="secret")
        wolves = w.new("matter", "wolves in the Greywood", at=hall.id, tough=4, size=6, pace=10, signs=["a ewe is found", "a shepherd is found"],
                       then="They come into the street.")
        w.fact(wolves.id, "Tobit feeds them", hidden=True, role="truth")
        w.new("matter", "the low well", at=mill.id, tough=4, size=6, pace=30)
        w.close(0, seed="s", tongue="salt", line="A tinker's boy.", passage="It begins.", gist="Rook came to Parth.", notes=[], at=hall.id,
                met=[oda.id], **{"with": [oda.id]})
    return w


def tried(**more):
    return {"tries": "You do it.", "with": "nothing", "needs": "someone who can do it", "can they": "anybody can"} | more


def sure(well="It is done.", takes="a while", to="nowhere"):
    return tried(**{"leaves for": to}, against="nothing", badly="nothing", well=well, takes=takes)


def risky(to="nowhere", **more):
    return tried(**{"leaves for": to}, against="nothing", badly="It bites.", cost="something else", trait="t1", helps=[], hinders=[], well="It works.",
                 takes="a while") | more


WARRANT, FEW = "not listed: the king's warrant", {shape.COMMON: shape.RARE}


def using(ruling, thing, **where):
    """The same, with something they use for it."""
    return {"tries": "You do it.", "with": thing, **where, **{k: v for k, v in ruling.items() if k not in ("tries", "with")}}


def why(code, text="it is so"):
    return {"why": text, "is": code}


def kept(*left, new=(), names=None, silver=(), out=(), coming=(), ended=(), gist="It happened.", heard="", time=""):
    """A ledger, as far as there is anything to say."""
    ends: dict[str, dict] = {}
    for id, said_of_it in (pair for one in left for pair in one.items()):
        ends[id] = ends.get(id, {}) | said_of_it
    return {"gist": gist, shape.TIME: time, "not listed": [], "who that is": [*new], "names": names or {}, "as it ends": ends, "silver": [*silver],
            "to come": [*coming], "ended": [*ended], "found out": [*out], "heard": heard}


def elsewhere(told, *left, heard="nothing", **more):
    ledger = kept(*left, heard=heard, **more)
    del ledger["gist"], ledger[shape.TIME]
    return {"told": told, **ledger}


def thing(name):
    return {"name": name, "look": "plain"}


def somebody(name, at="here", code="n1"):
    return {"code": code, "name": name, "is": "alive", "pronoun": "she", "look": f"plain, for {name}", "at": at, "wants": "wants to be let alone", "manner": "short",
            "secret": "was here before", "tough": "ordinary", "purse": "thin"}


def dead(name, at="here", code="n1"):
    return {"code": code, "name": name, "is": "dead", "look": "plain", "at": at}


def now(of, what, instead="nothing"):
    return {of: {shape.CHANGED if of[0] == "l" else "from now on": what} | ({"so no longer": instead} if instead != "nothing" else {})}


def over(of, fact, what="another thing now"):
    return now(of, what, fact)


def thinks(who, what):
    return {who: {"thinks of Rook": what}}


WARY = thinks("p1", "that he is somebody to look out for")


def wants(who, what):
    return {who: {shape.WANTS_NOW: f"wants to {what}"}}


def moved(thing, to):
    return {thing: {"at": to}}


def carried(to):
    return {YOU: {"carried off to": to}}


def gone(id):
    return moved(id, shape.DEAD if id[0] == "p" else shape.GONE)


def holds(what):
    return {YOU: {"in hand": what}}


def learns(what, who=YOU):
    return {who: {shape.LEARNED: what} if who == YOU else {shape.KNOWS: f"that {what}"}}


def lies(name, at="here"):
    return {at: {"lying there": [thing(name)]}}


def paid(giver, taker, silver, what=shape.PAID):
    return {"silver": silver, "is": what, "from": giver, "to": taker}


def spoken_of(*names):
    """Places a passage has a name for."""
    return {name: {"is": shape.A_PLACE, "look": "plain"} for name in names}


def comes(who, will, within="hours", to=shape.ALONE):
    return {"who": who, "will": will, "has to find": to, "within": within}


def trouble(name, at, truth="Ann did it"):
    return {"name": name, "truth": truth, "what": "It is gone", "then": "It never comes back", "signs": ["a mark", "a bigger one"], "at": at,
            "pace": "days", "tough": "hard"}


def place(look="mud", thing="a pail", way="new: the lane"):
    return {"look": look, "facts": ["a gate, shut"], "things": [{"name": thing, "look": "empty"}], "ways": [way]}


def table(w, *lines):
    return Table(w, Script(*lines, world=w), lambda *_, **__: None)


def play(w, ruling, *rest, grade="well", line="I do it."):
    """One turn, with the dice falling as they are told to. A script that ends in its ledger, and what it tells speaks of all that is in that."""
    if "as it ends" in rest[0]:
        ends = rest[0]["as it ends"]
        put = [x for left in ends.values() for x in (left.get("in hand"), *left.get("lying there", ())) if isinstance(x, dict)]
        spoken = (*names([*rest[0]["who that is"], *put]), *(w.things[id].name for id in ends if id in w.things),
                  *(f.text if (f := w.facts.get(id)) else w.things[id].name for id in rest[0]["found out"] if id != shape.ELSE))
        rest = " ".join([DONE, *(f"They speak of {name}." for name in rest[0]["names"]), ", ".join(spoken)]), *rest
    t = table(w, ruling, *rest)
    with patch.object(rules, "roll", return_value=rules.Roll((6,), grade)):
        t.turn(line)
    return t


def names(things):
    return [t["name"] if isinstance(t, dict) else t.name for t in things]


def facts(w, id):
    return [f.text for f in w.of(id)]


class Worlds(unittest.TestCase):
    def test_a_save_is_the_world(self):
        with tempfile.TemporaryDirectory() as d:
            w = guild_house(Path(d) / "w.jsonl")
            with w.together():
                w.fact("l1", "a sign, in\u2028two lines\x85or three")
            again = World(w.path)
            self.assertEqual((again.things, again.facts, again.turns), (w.things, w.facts, w.turns))

    def test_what_breaks_off_never_was(self):
        with tempfile.TemporaryDirectory() as d:
            w = guild_house(Path(d) / "w.jsonl")
            play(w, sure(), kept(now("i1", "keen as a razor", instead="f1")))
            before, saved = list(w.events), w.path.read_bytes()
            for half in (lambda: table(w, sure(), DONE).turn("I hone it."), lambda: table(w).again()):  # the model goes away in the middle
                with self.assertRaises(IndexError):
                    half()
                self.assertEqual((w.events, w.path.read_bytes()), (before, saved))

    def test_a_story_that_went_on_in_another_window_is_not_written_over(self):
        with tempfile.TemporaryDirectory() as d:
            w = guild_house(Path(d) / "w.jsonl")
            other, before = World(w.path), list(w.events)
            play(other, sure(), kept())
            with self.assertRaisesRegex(RuntimeError, "another window"):
                play(w, sure(), kept())
            self.assertEqual((w.events, len(World(w.path).turns)), (before, 2))

    def test_taking_back_forgets_all_that_came_of_it(self):
        w = guild_house()
        things, true = deepcopy(w.things), deepcopy(w.facts)
        play(w, sure(), kept(over("i1", "f1"), moved("i1", YOU)), line="I take it.")
        self.assertEqual(w.things["i1"].at, YOU)
        self.assertEqual(w.back()["line"], "I take it.")
        self.assertEqual((w.things, w.facts, len(w.turns)), (things, true, 1))
        self.assertIsNone(w.back())


class Turns(unittest.TestCase):
    def test_where_nobody_got_to_nobody_is(self):
        """The 12B's own: it had ruled that they would vanish into the fog, to the next village, and its ledger sent everybody there."""
        for grade, open in (("badly", False), ("well", True)):                                              # it failed, or she has not given way yet
            w = guild_house()
            w.set("p1", tough=4 if open else 1)
            t = play(w, risky(to="l2", against="p1"), kept(WARY), grade=grade)
            self.assertIn("You are still at the guild house.", t.mind.asked[1])
            self.assertEqual(w.here.id, "l1")

    def test_whoever_nobody_could_place_is_not_here(self):
        w, tam = guild_house(), {k: v for k, v in somebody("Tam", "Michaelmas").items() if k not in ("code", "name")}
        play(w, sure(), "“You ask Tam, come Michaelmas,” she says, and that is all.", kept(names={"Tam": tam, "Michaelmas": {"is": shape.A_WORD}}))
        self.assertEqual((names(w.people()), w.others()[0].at), (["Oda the butcher"], AWAY))

    def test_what_stays_where_it_was_is_no_news(self):
        """The 12B's own: it wrote down five times over that the sea-glass was with her, where it had been all evening."""
        w = guild_house()
        w.new("item", "a piece of sea-glass", at=YOU)
        play(w, sure(), kept(moved("i2", shape.STILL), moved("i1", "p1"), moved("p1", "here"), now("p1", "as before.")))
        self.assertEqual(w.turns[-1]["notes"], [])

    def test_whoever_stays_behind_stays_behind(self):
        for carried_off in (False, True):                                                                   # by the ruling, or by the passage itself
            w = guild_house()
            w.set("p1", at=YOU)
            told = "You are out and away to the mill, and Oda stays with her back to the door."
            play(w, sure(to="nowhere" if carried_off else "l2"), told, kept(*[carried("l2")] * carried_off, moved("p1", "l1")))
            self.assertEqual((w.here.id, w.things["p1"].at), ("l2", "l1"))
        w = guild_house()                                                                                   # and so can somebody who has only just come
        told = "Two hands take you by the collar and you are out in the wet, all the way to the mill. The reeve's man bars the door behind you."
        play(w, sure(), told, kept(carried("l2"), new=[somebody("The reeve's man", "l1")]))
        self.assertEqual((w.here.id, names(w.people()), names(w.at("l1", "person"))), ("l2", [], ["Oda the butcher", "The reeve's man"]))

    def test_what_is_told_is_so(self):
        """The recorded fault this game exists to end: the offal was handed over in the prose and never reached the pack."""
        w = guild_house()
        play(w, risky(well="She lets you have the offal."), "You put an edge on the cleaver, and she hands you the sack.",
             kept(now("i1", "honed to a fine edge", instead="f1"), holds(thing("a sack of offal"))))
        self.assertEqual(names(w.at(YOU, "item")), ["a sack of offal"])
        self.assertEqual(facts(w, "i1"), ["honed to a fine edge"])
        self.assertEqual(w.turns[-1]["notes"],
                         ["new: a sack of offal, with you", "no longer: dull and nicked", "a cleaver: honed to a fine edge"])

    def test_what_a_telling_brings_in_can_be_spoken_of_at_once(self):
        w = guild_house()
        play(w, sure(), kept(moved("i1", "n1"), lies("a ham"), new=[somebody("a boy"), dead("his dog", code="n2")], silver=[paid(YOU, "n1", 2)],
                             names=spoken_of("Ness")))
        self.assertEqual((names(w.people()), names(w.at("p2")), names(w.at("l1", "item"))), (["Oda the butcher", "a boy"], ["a cleaver"], ["his dog, dead", "a ham"]))
        self.assertEqual((w.you.coins, names(w.things[x] for x in w.here.ways)), (5, ["the mill", "Ness"]))

    def test_the_same_name_within_reach_is_the_same_thing(self):
        w = guild_house()
        play(w, sure(), kept(moved("i1", YOU), holds(thing("the cleaver"))))
        self.assertEqual((w.things["i1"].at, len(w.at(YOU, "item"))), (YOU, 1))

    def test_what_you_hold_is_yours(self):
        w = guild_house()
        play(w, sure(), kept(holds("i1")))                                                                  # though its own line has it where it was
        self.assertEqual((w.things["i1"].at, w.turns[-1]["notes"]), (YOU, ["a cleaver: with you"]))
        play(w, sure(), kept(holds("i1"), moved("i1", shape.LAID)))                                         # and here that line has the news
        self.assertEqual(w.things["i1"].at, "l1")

    def test_two_of_a_kind_are_two_and_later_each_is_one_of_them(self):
        w = guild_house()
        play(w, sure(), kept(new=[somebody("a guard"), somebody("a guard", code="n2")]))
        play(w, sure(), kept(new=[somebody("The guard")]))
        self.assertEqual(names(w.people()), ["Oda the butcher", "a guard", "a guard"])

    def test_what_is_somewhere_else_than_this_one_is_another(self):
        w = guild_house()
        play(w, sure(), "She keeps her cleaver, and gives you a cleaver from the wall.", kept(holds(thing("a cleaver"))))
        self.assertEqual((names(w.at("p1")), names(w.at(YOU, "item"))), (["a cleaver"], ["a cleaver"]))
        w.new("person", "a guard", at="l1")
        play(w, sure(), "The guard falls. One more of them comes in at the noise.", kept(gone("p2"), new=[somebody("a guard")]))
        self.assertEqual((names(w.people()), names(w.at("l1", "item"))), (["Oda the butcher", "a guard"], ["a guard, dead"]))

    def test_things_stay_where_they_were_put(self):
        w = guild_house()
        w.new("item", "a sack", at=YOU)
        w.new("item", "a loaf", at=YOU)
        play(w, sure(), "You put the loaf in the sack and leave the cleaver, and she throws you out to the mill.",
             kept(moved("i1", shape.LAID), moved("i3", "i2"), carried("l2")))
        self.assertEqual((w.here.id, w.things["i1"].at, w.things["i3"].at, w.things["i2"].at), ("l2", "l1", "i2", YOU))

    def test_somebody_only_spoken_of_is_somebody(self):
        w = guild_house()
        play(w, sure(), kept(new=[somebody("Kaelen", AWAY)]))
        kaelen = w.others()[0]
        self.assertIn("Kaelen (p2), she, nobody here could say where: plain", scene(w))
        play(w, sure(), kept(moved("p2", "l1"), now("p2", "has a limp")))
        self.assertEqual((kaelen.id, w.here.id), (next(p.id for p in w.people() if p.name == "Kaelen"), w.things[kaelen.id].at))
        self.assertEqual(facts(w, kaelen.id), ["wants to be let alone", "was here before", "has a limp"])
        self.assertIn("Kaelen (p2), she: plain", scene(w))                                                   # nobody has to guess, ever after

    def test_who_leaves_takes_what_they_carry_and_who_dies_leaves_it(self):
        w = guild_house()
        play(w, sure(), kept(moved("p1", "l2")))
        self.assertEqual((w.things["p1"].at, w.things["i1"].at, w.people()), ("l2", "p1", []))
        play(w, sure(to="l2"), kept(gone("p1")))
        self.assertEqual((w.people(), w.turns[-1]["notes"]), ([], ["you are at the mill", "Oda the butcher: dead"]))
        self.assertIn("Oda the butcher, dead (p1): broad, floury with bone dust\n   HIDDEN: waters the guild's meat (f2)\n   has a cleaver (i1)\n     dull and nicked (f1)\n",
                      scene(w))                                                                             # they lie there, with what they had on them
        play(w, sure(), kept(moved("i1", YOU), silver=[paid("p1", YOU, 5)]), line="I go through Oda's pockets for the cleaver.")
        self.assertEqual((w.you.coins, names(w.at(YOU, "item"))), (12, ["a cleaver"]))
        play(w, sure(to="l1"), kept())
        for told in ("Oda!", "Nobody says a word of Oda."):                                                 # and nobody brings them back by saying their name
            self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), told), kept(new=[somebody("Oda")])))

    def test_what_somebody_wants_can_change(self):
        """The 12B's own: asked what else is so of them now, it gave what they wanted all along, and so gave it away."""
        w = guild_house()
        w.fact("p1", "wants to hang the beef", hidden=True, role="want")
        for want in ("hang the beef", "see Rook out of the hall"):                                         # as hidden as it was before
            play(w, sure(), kept(wants("p1", want)))
            self.assertEqual((facts(w, "p1"), w.turns[-1]["notes"]), (["waters the guild's meat", f"wants to {want}"], []))
        self.assertTrue([f for f in w.of("p1") if f.role == "want" and f.hidden])
        play(w, sure(), kept(out=[[*w.facts][-1]]))
        play(w, sure(), kept(wants("p1", "have a quiet morning")))
        self.assertEqual((facts(w, "p1"), w.turns[-1]["notes"]),
                         (["waters the guild's meat", "wants to have a quiet morning"], ["Oda the butcher: wants to have a quiet morning"]))

    def test_what_you_wanted_can_be_over(self):
        w = guild_house()
        want = w.fact(YOU, "wants to see the guild pay", role="want")
        self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), "They pay."), kept(wants(YOU, "go home"))))      # what next is for the player
        play(w, sure(), kept(over(YOU, want.id, "has been paid by the guild")))
        self.assertEqual(facts(w, YOU), ["has been paid by the guild"])

    def test_what_they_never_knew_ends_without_a_word(self):
        w = guild_house()
        secret = w.fact("p1", "sells the offal twice", hidden=True)
        play(w, sure(), kept(now("p1", "sells it to nobody", instead=secret.id)))
        self.assertNotIn("sells the offal twice", facts(w, "p1"))
        self.assertEqual(w.turns[-1]["notes"], ["Oda the butcher: sells it to nobody"])

    def test_a_confession_is_a_secret_found_out(self):
        w = guild_house()
        play(w, sure(), "“I water the guild's meat,” says Oda. “Who does not?”", kept(now("p1", "Waters the guild's meat.")))
        self.assertEqual((facts(w, "p1"), w.turns[-1]["notes"]), (["waters the guild's meat"], ["you know now: waters the guild's meat"]))
        w.fact("p1", "moved the bodies", hidden=True, role="deed")
        play(w, sure(), kept(out=[[*w.facts][-1]]))
        w.fact("p1", "washed the cart", hidden=True, role="deed")                                          # what they do next takes nothing from you
        self.assertEqual(facts(w, "p1"), ["waters the guild's meat", "moved the bodies", "washed the cart"])

    def test_what_you_are_told_is_yours_to_keep(self):
        """The 12B's own: she asked whose name was on the paper, was told, and nowhere was it written down."""
        w = guild_house()
        play(w, sure(), "“The name on it is Tobit,” she says, and folds it up.", kept(learns("Tobit's name is on the warrant.")))
        self.assertEqual((facts(w, YOU), w.turns[-1]["notes"]),
                         (["learned: Tobit's name is on the warrant"], ["you know now: Tobit's name is on the warrant"]))
        play(w, sure(), kept(learns("Tobit's name is on the warrant.")))
        self.assertEqual(w.turns[-1]["notes"], [])                                                          # nothing new in that
        play(w, sure(), kept(over(YOU, w.of(YOU)[0].id, "Tobit cannot be on it, he is dead.")))
        self.assertEqual(facts(w, YOU), ["Tobit cannot be on it, he is dead"])                              # and it can turn out not to be so
        play(w, sure(), "“Water and meat,” she says. “It is the same everywhere.”", kept(learns("Oda waters the guild's meat."), out=["f2"]))
        self.assertEqual(w.turns[-1]["notes"], ["you know now: waters the guild's meat"])                   # a secret told is one thing, not two
        play(w, sure(), "“Tobit feeds them,” she says, “and at dusk he will be at the mill.”", kept(learns("Tobit will be at the mill at dusk."), out=["f3"]))
        self.assertEqual(w.turns[-1]["notes"], ["you know now: Tobit feeds them", "you know now: Tobit will be at the mill at dusk"])
        play(w, sure(), kept(learns("Rook has learned that Halloran Pike was paid.")))
        self.assertEqual(w.turns[-1]["notes"], ["you know now: Halloran Pike was paid"])
        for said_so, stands in (("Nobody knows that Oda is ill.", "Nobody knows that Oda is ill"), ("You now know about the hole in the wall.", "the hole in the wall"),
                                ("Rook found out from Oda who paid.", "Rook found out from Oda who paid"), ("They know who paid.", "They know who paid")):
            play(w, sure(), kept(learns(said_so)))
            self.assertEqual(w.turns[-1]["notes"], [f"you know now: {stands}"])

    def test_what_comes_with_a_secret_is_not_lost_with_it(self):
        w = guild_house()
        w.fact("p1", "hid the reeve's ring", hidden=True, role="secret")
        play(w, sure(), "“The reeve's ring? I hid it. In the well, under the third stone.”",
             kept(learns("Oda hid the reeve's ring in the well under the third stone."), out=["f4"]))
        self.assertEqual(w.turns[-1]["notes"], ["you know now: hid the reeve's ring", "you know now: Oda hid the reeve's ring in the well under the third stone"])
        w.set("m1", worn=2)
        play(w, risky(against="m1"), kept(learns("Tobit feeds the wolves."), heard="nothing"))
        self.assertEqual(w.turns[-1]["notes"].count("you know now: Tobit feeds them"), 1)                    # it came out with the end of the trouble
        self.assertNotIn("you know now: Tobit feeds the wolves", w.turns[-1]["notes"])
        f = w.fact("p1", "learned: the ring is gone", hidden=True, role="learned")
        play(w, sure(), kept(out=[f.id]))
        self.assertEqual(w.turns[-1]["notes"], ["you know now: the ring is gone"])

    def test_only_what_has_nothing_new_in_it_was_said_already(self):
        for what, already in (("Bo hid a ring.", True), ("The ring is one that Bo hid", False), ("Bo hid no ring", False), ("Ida hid the ring", False),
                              ("Bo hid the ring in the churn", False), ("Bo hid the ringer", False)):
            self.assertIs(says_as_much("Bo hid the ring", what), already, what)
        for told, what in (("Ida says the bridge is not safe", "The bridge is safe"), ("Ida lent Bo a mule", "Bo lent Ida a mule")):
            self.assertFalse(says_as_much(told, what), what)

    def test_what_somebody_is_told_is_theirs_to_keep(self):
        w = guild_house()
        play(w, sure(), "You tell Oda that Tobit feeds the wolves, and she puts down the knife.", kept(learns("Tobit feeds the wolves", "p1")))
        self.assertEqual((facts(w, "p1")[1:], w.turns[-1]["notes"]),
                         (["learned: Tobit feeds the wolves"], ["Oda the butcher learned: Tobit feeds the wolves"]))
        tobit = w.new("person", "Tobit", at="l2").id
        for who, may in (("p1", True), (tobit, False)):                                                      # and whoever was not there heard nothing
            self.assertIs(could(w, shape.kept(w, shape.codes(w, w.here), "“Tobit did it,” says Oda."), kept(learns("Rook knows", who))), may, who)
        play(w, sure(), kept(thinks("p1", "a thief"), now("p1", "has a cut thumb")))
        w.set(tobit, at="l1")
        for what in ("Tobit feeds the wolves", "thinks of Rook", "has a cut thumb"):                        # and nobody else knows, but for what they see
            self.assertEqual([what in outlook(w, w.here, w.things[who]) for who in ("p1", tobit)], [True, what == "has a cut thumb"], what)

    def test_what_you_are_after_is_yours_to_say(self):
        w = guild_house()
        w.fact(YOU, "wants to be called back by name", role="want")
        loose = w.fact(YOU, "a pump took a boy's hand off", role="unfinished")
        for said_of_you in ("wants to go home and forget the guild", "Rook wants to leave", "You now want to see the sea.", "Now wants a drink",
                            "wants to ask Oda for work", "wants to be with Oda", "wants to get away from her"):
            play(w, sure(), kept(now(YOU, said_of_you)), line="I look what she has in that sack, and what Oda wants with it.")
            self.assertEqual((facts(w, YOU), w.turns[-1]["notes"]), (["wants to be called back by name", "a pump took a boy's hand off"], []))
        play(w, sure(), kept(over(YOU, loose.id, "has told the boy's mother")))                             # but it can be over
        self.assertEqual(facts(w, YOU), ["wants to be called back by name", "has told the boy's mother"])
        play(w, sure(), kept(now(YOU, "Rook wants to see the sea before the frost")), line="Enough of the guild. I want to see the sea.")
        self.assertEqual((facts(w, YOU), w.turns[-1]["notes"]),                                             # and here they do say it
                         (["wants to be called back by name", "has told the boy's mother", "wants to see the sea before the frost"],
                          ["you: wants to see the sea before the frost"]))

    def test_nothing_is_nothing_by_any_word(self):
        w = guild_house()
        play(w, sure(), kept(learns("Nothing."), learns("None", "p1"), now("p1", "nothing"), holds(thing("nothing")), new=[somebody("nobody")]))
        self.assertEqual((w.turns[-1]["notes"], facts(w, YOU), names(w.people())), ([], [], ["Oda the butcher"]))
        self.assertFalse(accepts(shape.grammar(shape.text()), '"..."'))                                     # as an example has it
        play(w, sure(), kept(coming=[comes("p1", "none")]))
        self.assertEqual(len(w.matters()), 2)
        nobody = {k: v for k, v in somebody("No one").items() if k not in ("code", "is", "at")}
        with patch.object(Random, "choice", lambda self, options: options[1]):                              # there is one person there, it says
            made = {"look": "mud", "facts": ["Nothing."], "people": [nobody], "things": [thing("None")], "ways": ["l2", "new: Nowhere else."]}
            play(w, sure(to="new: the yard"), made, DONE, kept())
        self.assertEqual((w.here.name, w.people(), w.at(w.here.id, "item"), w.of(w.here.id), w.here.ways), ("the yard", [], [], [], ["l1", "l2"]))
        w.set("m2", worn=3)
        play(w, risky(against="m2"), kept(heard="None."))
        self.assertFalse([f for f in w.facts.values() if f.role == "news"])

    def test_the_dead_want_nothing(self):
        w = guild_house()
        ledger = kept(wants("p1", "see the guild pay"), thinks("p1", "a thief"), learns("Tobit is here", "p1"))["as it ends"]["p1"]
        play(w, sure(), kept(gone("p1")))
        for what in ({"wants now": ledger["wants now"]}, {"thinks of Rook": "a thief"}, {shape.KNOWS: "that Tobit is here"}):
            row = {"gist": "", "not listed": [], "as it ends": {"p1": {"at": "here"} | what}, "silver": []}     # not that a model could write it
            self.assertEqual((Table(w, Script(), lambda *_, **__: None).ledger.write(row, w.here), len(w.of("p1"))), ([], 1))

    def test_what_was_done_to_a_place_is_asked_after_at_once(self):
        """The 12B's own: the gate was tied shut, in one line it said so, and eight times "as before" later the place was as before."""
        w = guild_house()
        wanted = shape.kept(w, shape.codes(w, w.here), "You wedge the bench under the latch.")
        order = sorted(("Oda the butcher (p1)", "Rook (you)", "the guild house (l1)"), key=lambda who: wanted.index(rf'\"{who}\": '))
        self.assertEqual(order, ["Rook (you)", "the guild house (l1)", "Oda the butcher (p1)"])
        play(w, sure(), kept(now("l1", "The back door is wedged shut with a bench.")))
        self.assertEqual((facts(w, "l1"), w.turns[-1]["notes"]),
                         (["The back door is wedged shut with a bench"], ["the guild house: The back door is wedged shut with a bench"]))
        self.assertEqual(len({*shape.NO}), 6)                                                                # no two questions share a no

    def test_whoever_the_turn_is_about_is_asked_after_first(self):
        """The 12B's own: Marta believed it, in one line it said so, and behind somebody who was as before she was as before."""
        w = guild_house()
        for name in ("Tobit", "Marta", "a man"):
            w.new("person", name, at="l1")

        def asked(told, done="", against=""):
            return [*dict.fromkeys(re.findall(r'"\\"[^"\\]+ \((p\d)\)\\": "', shape.kept(w, shape.codes(w, w.here), told, done, against=against)))]

        self.assertEqual(asked("Oda laughs, not for many days.", "I tell Marta that Oda has been laughing."), ["p3", "p1", "p2", "p4"])
        self.assertEqual(asked("Oda laughs.", "I tell Marta that Oda has been laughing.", "p4"), ["p4", "p3", "p1", "p2"])
        self.assertEqual(asked("She laughs."), ["p1", "p2", "p3", "p4"])

    def test_whoever_is_somewhere_else_is_there_still(self):
        """The 12B's own: somebody was only spoken of, and was "away", and so was gone from the village they live in."""
        w = guild_house()
        tobit = w.new("person", "Tobit", at="l2").id
        wanted = shape.kept(w, shape.codes(w, w.here), "“Tobit did it,” says Oda.")
        for who, to, may in ((tobit, AWAY, False), (tobit, "l2", True), (tobit, "l1", True), (tobit, "here", False), ("p1", AWAY, True)):
            self.assertIs(could(w, wanted, kept(moved(who, to))), may, (who, to))

    def test_whoever_you_leave_behind_is_there_still(self):
        """The 12B's own: she had walked on to the next village, and the man she had asked the way was "away" ever after."""
        w = guild_house()
        listed = shape.codes(w, w.here)
        w.set(YOU, at="l2")
        wanted = shape.kept(w, listed, "You walk to the mill, and Oda looks after you.", came=True)
        for to, may in ((AWAY, False), ("here", False), ("l1", True), ("l2", True), ("dead", True)):
            self.assertIs(could(w, wanted, kept(moved("p1", to))), may, to)

    def test_the_ledger_lets_no_secret_out(self):
        """The 12B's own: she wants the cleaver back by Friday, it wrote, and will keep the meat watered, of which no word had been said."""
        for told, secret in (("“By Friday,” says Oda, and turns to the block.", True), ("“The guild's meat?” says Oda. “I water it. So do they all.”", False)):
            w = guild_house()
            play(w, sure(), told, kept(learns("Oda waters the meat"), now("p1", "goes on watering the meat"), now("l1", "the meat stands in water"),
                                       learns("Rook knows about the watered meat", "p1"),
                                       coming=[comes("p1", "water the meat again"), comes("p1", "want the cleaver back", "days")]))
            self.assertEqual("to come: Oda the butcher will want the cleaver back" in w.turns[-1]["notes"], True)
            self.assertIs("water" in json.dumps([view(w), w.turns[-1]["notes"]]), not secret, told)
            self.assertIn("HIDDEN: goes on watering the meat" if secret else "goes on watering the meat", scene(w))

    def test_whoever_was_there_for_any_of_it_remembers(self):
        w = guild_house()
        play(w, sure(), kept(moved("p1", "l2"), new=[somebody("Hob")]))
        self.assertEqual((w.turns[-1]["with"], w.turns[-1]["met"]), (["p2"], ["p1", "p2"]))

    def test_a_friend_walks_with_you(self):
        """And nobody else. The 12B's own: it wrote of the men who were after her that they were at `you`, and meant that they stood there."""
        w = guild_house()
        self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), "Oda!"), kept(moved("p1", YOU))))
        play(w, sure(), kept(moved("p1", shape.WITH_YOU), new=[somebody("Hob", shape.WITH_YOU)]))
        self.assertEqual((w.things["p1"].at, w.things["p2"].at), (YOU, YOU))
        play(w, sure(), kept(moved("p2", "l1")))                                                            # who stays here
        play(w, sure(to="l2"), kept())
        self.assertEqual((w.here.id, names(w.people()), scene(w).count("Oda the butcher")), ("l2", ["Oda the butcher"], 1))       # and is listed once

    def test_nobody_joins_you_without_a_word_of_them(self):
        """The 12B's own: a man she had left behind on a pass walked with her from then on, in a passage that never spoke of him."""
        w = guild_house()
        girl = w.new("person", "a girl with a goat", at="l1").id
        joins = kept(moved(girl, shape.WITH_YOU))
        for told, may in (("A girl throws a stone at you from the wall.", False), ("Nobody is on the road.", False), ("The girl comes too.", True), ("“Wait,” she says.", False)):
            self.assertIs(could(w, shape.kept(w, shape.codes(w, w.here), told), joins), may, told)
        w.set(girl, at=YOU)
        self.assertTrue(could(w, shape.kept(w, shape.codes(w, w.here), "Nobody is on the road."), joins))    # who walks with you does so without a word

    def test_what_somebody_has_on_them_is_put_down_or_it_is_theirs(self):
        """The 12B's own: she slept in her cloak, and it wrote that the cloak was lying there."""
        w = guild_house()
        for at, lies in (("l1", True), (YOU, False), ("p1", False)):
            w.set("i1", at=at)
            for where, may in ((shape.LYING, lies), (shape.LAID, not lies), (shape.STILL, at == YOU), (YOU, at != YOU)):
                self.assertIs(could(w, shape.kept(w, shape.codes(w, w.here), "The cleaver is wet."), kept(moved("i1", where))), may, (at, where))
        play(w, sure(), "Oda lays the cleaver on the block, and looks at you.", kept(moved("i1", shape.LAID)))
        self.assertEqual((w.things["i1"].at, w.turns[-1]["notes"]), ("l1", ["a cleaver: at the guild house"]))

    def test_nobody_pays_more_than_they_have(self):
        w = guild_house()
        play(w, sure(), kept(silver=[paid("p1", YOU, 900)]))
        self.assertEqual((w.you.coins, w.things["p1"].coins), (12, 0))

    def test_silver_that_is_asked_for_is_not_paid(self):
        """The 12B's own: "Forty silver," said the man whose cart it was, and the ledger had him pay it."""
        w = guild_house()
        play(w, sure(), kept(silver=[{"silver": 5, "is": shape.SPOKEN_OF}, paid(YOU, "p1", 3, shape.OWED)]))
        self.assertEqual((w.you.coins, w.things["p1"].coins, w.turns[-1]["notes"]), (7, 5, ["you: owes Oda the butcher 3 silver"]))
        play(w, sure(), kept(now(YOU, "has paid Oda what was owed", instead=w.of(YOU)[-1].id), silver=[paid(YOU, "p1", 3)]))
        self.assertEqual((w.you.coins, w.things["p1"].coins, facts(w, YOU)[-1]), (4, 8, "has paid Oda what was owed"))
        self.assertNotIn("owes Oda the butcher 3 silver", facts(w, YOU))

    def test_the_impossible_does_not_happen(self):
        w = guild_house()
        t = play(w, tried(**{"can they": "You have no wings."}), kept())
        self.assertEqual((w.turns[-1]["roll"], w.here.id), (None, "l1"))
        self.assertIn("It does not happen: You have no wings. Tell", t.mind.asked[1])

    def test_that_somebody_minds_is_no_reason_why_not(self):
        """The 12B's own: asked whose men they are, the men in sharp coats "do not speak to the locals", so the question could not be asked."""
        w = guild_house()
        wanted = shape.ruling(w)
        for missing, may in (("There is no such man here.", True), ("You have no key to it.", True), ("They do not speak to the likes of you.", False),
                             ("anybody can", False)):
            self.assertIs(could(w, wanted, tried(**{"can they": missing})), may, missing)
        self.assertTrue(could(w, wanted, risky(against="p1", badly="They remember your face.")))

    def test_what_they_say_they_have_is_asked_after(self):
        """The 12B's own: a king's warrant that nobody ever gave her was held up to be read, and anybody could."""
        w = guild_house()
        w.new("item", "a lamp", at=YOU)
        wanted, common = shape.ruling(w), {shape.COMMON: "such things lie about here"}
        for ruling in (sure(), risky(), tried(**{"can they": "You have no wings."})):
            for used, more, may in (("i1", {}, True), ("i2", {}, True), ("nothing", {}, True), ("i2", common, False),
                                    ("not listed: a stone", {}, False), ("not listed: a stone", common, True), (WARRANT, FEW, True)):
                self.assertIs(could(w, wanted, using(ruling, used, **more)), may, (used, more))

    def test_what_few_have_and_the_story_never_showed_they_do_not_have(self):
        w = guild_house()
        for thing, how, has in ((WARRANT, shape.RARE, False), ("not listed: a stone", "such things lie about here", True)):
            ruling = using(sure(), thing, **{shape.COMMON: how})
            self.assertEqual(table(w, ruling).rule("I hold it up."), ruling if has else using({}, thing, **FEW))
        self.assertIn("It does not happen: You do not have the king's warrant. Tell", play(w, using(sure(), WARRANT, **FEW), kept()).mind.asked[1])
        play(w, sure(), "Oda laughs, and gives you a warrant with half a seal on it.", kept())                              # and it was never written down
        self.assertEqual(table(w, using(sure(), WARRANT, **FEW)).rule("I hold it up."), using(sure(), WARRANT, **FEW))

    def test_a_named_place_can_be_gone_to_and_is_imagined_once(self):
        w = guild_house()
        with patch.object(Random, "choice", lambda self, options: options[0]):                                    # nobody down there
            t = play(w, sure(to="new: the cellar"), place(thing="a barrel"), "You go down it slowly, one hand on the wall.", kept())
            self.assertEqual((w.here.name, names(w.at(w.here.id, "item"))), ("the cellar", ["a barrel"]))
            self.assertTrue(w.here.id in w.things["l1"].ways and "l1" in w.here.ways)
            t.mind.lines = ["You go down it again, one hand on the wall.", kept()]             # and nothing for the cellar
            t.again()
        self.assertEqual((w.turns[-1]["passage"], names(w.at(w.here.id, "item"))), ("You go down it again, one hand on the wall.", ["a barrel"]))

    def test_people_and_places_named_together_stay_together(self):
        w = guild_house()
        play(w, sure(), "“Yrsa has the ring, over at Tarn Head,” says Oda, and is off there herself.",
             kept(moved("p1", "Tarn Head"), names={"Yrsa": {k: v for k, v in somebody("Yrsa", "Tarn Head").items() if k not in ("code", "name")}, **spoken_of("Tarn Head")}))
        self.assertEqual((names(w.at("l3")), w.turns[-1]["notes"]),
                         (["Oda the butcher", "Yrsa"], ["new: Tarn Head", "new: Yrsa, at Tarn Head", "Oda the butcher: at Tarn Head"]))

    def test_whoever_is_with_somebody_new_is_where_they_are(self):
        w = guild_house()
        new = {name: {k: v for k, v in somebody(name, at).items() if k not in ("code", "name")} for name, at in (("Yrsa", "Tam"), ("Tam", "l2"))}
        play(w, sure(), "“Yrsa is with Tam, and Tam is at the mill,” says Oda.", kept(names=new))
        self.assertEqual(sorted(names(w.at("l2"))), ["Tam", "Yrsa", "the low well"])

    def test_a_place_that_went_by_no_name_gets_one(self):
        w = guild_house()
        play(w, sure(), "“The mill?” she says. “We call it Kettle End, here.”", kept(names={"Kettle End": {"is": "l2"}}))
        self.assertEqual((w.things["l2"].name, w.turns[-1]["notes"]), ("Kettle End, the mill", ["the mill is Kettle End"]))
        self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), "“Or Ness.”"), kept(names={"Ness": {"is": "l2"}})))      # one is enough
        for name in ("Kettle End", "the mill"):                                                             # and it is that place by either
            play(w, sure(to=f"new: {name}"), kept())
            self.assertEqual((w.here.id, len([t for t in w.things.values() if t.kind == "place"])), ("l2", 2))
            play(w, sure(to="l1"), kept())

    def test_a_place_leads_nowhere_that_was_taken_back(self):
        w = guild_house()
        t = play(w, sure(), kept(names=spoken_of("Pump Lane")))
        t.mind.lines = [sure(), "Behind the other door, she says, lies Ness.", kept(names=spoken_of("Ness")), place(way="l4")]
        with patch.object(Random, "choice", lambda self, options: options[0]):
            t.turn("I look about.")
            t.elsewhere.goes_on()                                                                           # the lane is made, and leads to Ness
            self.assertIn("l4", w.things["l3"].ways)
            w.back()
            t.mind.lines = [sure(to="l3"), place(thing="a rake"), "You go down into the lane, and it is empty.", kept()]
            t.turn("I go to the lane.")
        self.assertEqual((w.here.name, names(w.at("l3", "item"))), ("Pump Lane", ["a rake"]))

    def test_a_place_they_know_is_the_place_they_know(self):
        w = guild_house()
        ness = w.new("place", "Ness", ways=["l2"], seen=True)
        w.set("l2", ways=["l1", ness.id])
        self.assertIn("FURTHER OFF\nNess (l3), not seen yet, by way of the mill", scene(w))
        play(w, sure(to="l3"), kept())
        play(w, sure(to="new: the mill"), kept())
        self.assertEqual((w.here.id, len([t for t in w.things.values() if t.kind == "place"])), ("l2", 3))
        play(w, sure(to="l3"), kept())
        with patch.object(Random, "choice", lambda self, options: options[0]):
            t = table(w, sure(to="new: the guild house"), place(), DONE, kept())                            # there may be another guild house here
            t.turn("I go to the guild house here.")
        self.assertEqual((w.here.id, "l1" in w.here.ways), ("l4", False))

    def test_whoever_the_line_speaks_of_is_kept_in_mind(self):
        w = guild_house()
        for n in range(30):
            w.new("person", f"Guest {n:03}", at="l2", acted=n)
        far = w.new("person", "Edby the smith", at="l2").id
        self.assertNotIn(far, shape.codes(w, w.here))
        self.assertIn(far, shape.codes(w, w.here, "I ask her about the smith."))
        self.assertIn("Edby the smith (p32), at the mill", scene(w, "I ask her about the smith."))

    def test_story_and_world_never_part_ways_about_where_you_are(self):
        w = guild_house()
        with patch.object(Random, "choice", lambda self, options: options[0]):
            t = play(w, sure(), "She throws you out into the yard. There's a dog.",
                     kept(carried("new: the yard"), now("p1", "is cross"), new=[somebody("a dog")]), place())
        self.assertEqual((w.here.name, names(w.at(w.here.id, "item")), w.turns[-1]["with"]), ("the yard", ["a pail"], ["p2"]))
        self.assertEqual(w.turns[-1]["notes"], ["you are at the yard", "new: a dog", "Oda the butcher: is cross"])
        self.assertIn("She throws you out into the yard.", t.mind.asked[-1])                         # so what fills it fits what was told

    def test_a_new_truth_takes_the_place_of_an_old_one_only_about_the_same_thing(self):
        w = guild_house()
        w.fact("l1", "the door sticks")
        wanted = shape.kept(w, shape.codes(w, w.here), "The cleaver is done.")
        for of, old, may in (("i1", "f1", True), ("i1", "nothing", True), ("i1", "f4", False), ("p1", "f2", False), ("l1", "f4", True)):
            self.assertIs(could(w, wanted, kept(now(of, "swept, oiled and honed", instead=old))), may, (of, old))
        self.assertFalse(could(w, wanted, kept(over("i1", "f1", shape.BEFORE))))                           # no longer dull, and then what?

    def test_what_they_think_of_you_is_theirs_to_keep(self):
        w = guild_house()
        play(w, sure(), kept(thinks("p1", "a thief")))
        play(w, sure(), kept(thinks("p1", "a thief who gives things back"), now("p1", "has a cut thumb")))
        self.assertEqual(facts(w, "p1")[1:], ["thinks of Rook: a thief who gives things back", "has a cut thumb"])     # one mind at a time
        self.assertEqual(w.turns[-1]["notes"], ["Oda the butcher: thinks of Rook: a thief who gives things back", "Oda the butcher: has a cut thumb"])
        play(w, sure(), kept(thinks("p1", "Oda the butcher trusts Rook with her knives.")))
        self.assertEqual(facts(w, "p1")[1:], ["has a cut thumb", "trusts Rook with her knives"])            # and that says by itself of whom
        w.new("person", "Tobit", at="l2")
        self.assertNotIn("thinks of Rook", shape.meanwhile(w, w.things["l2"]))                              # nor while you are not there

    def test_nobody_who_had_to_give_way_thinks_as_before(self):
        """The 12B's own: robbed of the deed, Rosmond thought of the thief as before."""
        for ruling, may in ((sure(), True), (risky(), True), (risky(against="m1"), True), (risky(against="p1"), False)):
            w = guild_house()
            if may:
                play(w, ruling, kept(thinks("p1", shape.BEFORE)))
            else:
                with self.assertRaisesRegex(AssertionError, "no model could have written"):
                    play(w, ruling, kept(thinks("p1", shape.BEFORE)))
                for what in ("that he will not be back", "that Rook is a thief"):
                    w = guild_house()
                    play(w, ruling, kept(thinks("p1", what)))
                    self.assertIn(f"thinks of Rook: {what}", facts(w, "p1"))

    def test_only_who_is_not_listed_is_new(self):
        w = guild_house()
        wanted = shape.kept(w, shape.codes(w, w.here), "Oda the butcher tells Rook it was that tall one, and Oda's boy.")
        for name, may in (("that tall one", True), ("Oda's boy", True), ("Oda", False), ("Oda the butcher", False), ("Rook", False)):
            self.assertIs(could(w, wanted, kept(new=[somebody(name, AWAY)])), may, name)
        for new, may in (([somebody("that tall one"), somebody("Oda's boy", code="n2")], True), ([somebody("that tall one", code="n2")], False)):
            self.assertIs(could(w, wanted, kept(new=new)), may)

    def test_whoever_it_brings_in_without_a_name_is_asked_after(self):
        """The 12B's own: asked who is not listed it says nobody, with a man in a barrow and a landlord in the passage. And asked who those two are,
        "nobody else" while it could say so."""
        for told, known, there in (
                ("A girl with a goat waits by the well. The girl looks up.", (), ["a girl"]), ("“An old, half blind tinker told me,” she says.", (), ["an old, half blind tinker"]),
                ("The ferryman spits. A ferryman is never wrong, and the ferryman knows it.", (), ["the ferryman", "a ferryman"]),
                ("The butcher laughs, and the ferryman does not.", ("Oda the butcher",), ["the ferryman"]), ("The four women go on. One of the women sings.", (), []),
                ("There is a guard's cap on the nail, and a man-high heap of nets.", (), []), ("Two sullen drovers push in behind another boy.", (), ["two sullen drovers", "another boy"])):
            self.assertEqual(newcomers(told, known), there, told)
        w = guild_house()
        told = "A girl with a goat waits by the door, still as a woman in a painting. The carter who brought her takes your coin."
        wanted, girl, carter = shape.kept(w, shape.codes(w, w.here), told), somebody("a girl with a goat"), somebody("the carter who brought her", code="n3")
        painted = {"code": "n2", "name": "a woman in a painting", "is": shape.NO_ONE}
        for new, may in (([girl, painted, carter], True), ([girl | {"name": "a goat"}, painted, carter], False), ([girl | {"is": "p1"}, painted, carter], False)):
            self.assertIs(could(w, wanted, kept(new=new)), may)
        play(w, sure(), told, kept(new=[girl, painted, carter], silver=[paid(YOU, "n3", 2), paid(YOU, "n3", 2)]))
        self.assertEqual(names(w.people()), ["Oda the butcher", "a girl with a goat", "the carter who brought her"])
        self.assertEqual((w.you.coins, w.turns[-1]["notes"][-1]), (5, "2 silver from you to the carter who brought her"))      # told of twice, and paid once

    def test_a_thing_is_nobody_and_whoever_looks_just_like_somebody_is_them(self):
        """The 12B's own: asked who was new, it said a bucket, and gave it the looks and the secret of the woman who carried it."""
        for ladle in ({"code": "n1", "name": "the long ladle", "is": shape.A_THING}, somebody("the long ladle") | {"look": "Broad, with flour to the elbows."}):
            w = guild_house()
            w.set("p1", look="broad, with flour to the elbows")
            play(w, sure(), "Oda takes the long ladle off its nail. “Out,” she says, and the cat goes out.", kept(new=[ladle]))
            self.assertEqual((names(w.people()), w.turns[-1]["notes"]), (["Oda the butcher"], []))

    def test_a_stranger_who_gives_their_name_is_still_the_one_you_met(self):
        w = guild_house()
        w.new("person", "the old woman", look="bent", at="l1")
        play(w, sure(), "“Yrsa,” says the old woman. “And the drowned boy is Hob, or was.”", kept(names={"Yrsa": {"is": "p2"}}, new=[dead("Hob")]))
        self.assertEqual((names(w.people()), names(w.at("l1", "item"))), (["Oda the butcher", "Yrsa, the old woman"], ["Hob, dead"]))
        self.assertEqual(w.turns[-1]["notes"], ["the old woman is Yrsa", "new: Hob, dead"])
        w.new("person", "a guard", at="l1")
        wanted = shape.kept(w, shape.codes(w, w.here), "“Edda,” says the guard, and an old fool looks up.")
        for whose, may in (("p4", True), ("p1", True), ("i1", False), (shape.A_WORD, True)):
            self.assertIs(could(w, wanted, kept(names={"Edda": {"is": whose}})), may, whose)
        play(w, sure(), "“Edda,” says the guard, and nothing else at all.", kept(names={"Edda": {"is": "p1"}}))
        self.assertEqual((names(w.people()), w.turns[-1]["notes"]), (["Oda the butcher", "Yrsa, the old woman", "a guard"], []))     # who has a name keeps it

    def test_whoever_is_somebodys_has_not_got_their_name(self):
        w = guild_house()
        boy = w.new("person", "Old Reeve Aldous's boy", at="l1").id
        play(w, sure(), "“You want Reeve Aldous?” says Oda. “He drowned, at the mill.”", kept(names={"Reeve Aldous": {"is": "dead", "look": "wet", "at": "l2"}}))
        self.assertEqual((names(w.people()), names(w.at("l2", "item"))), (["Oda the butcher", "Old Reeve Aldous's boy"], ["Reeve Aldous, dead"]))
        play(w, sure(), "“I'm Hob,” says the boy, and wipes his nose on his arm.", kept(names={"Hob": {"is": boy}}))
        self.assertEqual(w.things[boy].name, "Hob, Old Reeve Aldous's boy")
        for name, its in (("the widow of Reeve Aldous", set()), ("the ferryman at Kettle End", set()), ("Edby from the Reach", {"Edby", "Reach"}),
                          ("Tower of Ash", {"Tower", "Ash"}), ("Lady of the Fens", {"Lady", "Fens"})):
            self.assertEqual(own(name), its, name)

    def test_a_thing_is_spoken_of_by_what_it_is(self):
        """The 12B's own: asked after a long bench, as something else had been long, it moved it out of the story."""
        w = guild_house()
        w.new("item", "a long bench", at="l1")
        w.new("item", "a piece of sea-glass", at=YOU)
        asked = lambda told: [x for x in ("i1", "i2", "i3", "l2") if f'{w.things[x].listed}\\": ' in shape.kept(w, shape.codes(w, w.here), told)]  # noqa: E731
        for told, about in (("His shadow is long and thin.", []), ("You sit down on the bench.", ["i2"]), ("Oda has the cleavers out.", ["i1"]),
                            ("The sea-glass is gone, they say at the mill.", ["i3", "l2"])):
            self.assertEqual(asked(told), about, told)

    def test_every_name_that_was_spoken_is_asked_after(self):
        """The 12B's own: told that the body on the litter was Elian's, it wrote down that there was nobody new. And asked what Slush was, it
        put a place of that name on the map. What only opens a sentence is a name when it is one elsewhere, or one the dice could have dealt."""
        w = guild_house()
        told = "He leans in. \"It's Elian,\" he breathes. \"The boy from the southern reach.\" Oda and Rook look at the River Gate. Then nobody speaks."
        self.assertEqual(strangers(told, names(w.things.values())), ["Elian", "River Gate"])
        for told, asked in (("“Yrsa,” she says.", ["Yrsa"]), ("“Nobody. Yrsa was here.”", ["Yrsa"]), ("Straw. A stool, and more straw. I'm cold.", []),
                            ("Slush and gray shale crunch underfoot.", []), ("Marta comes in out of the rain. She shakes herself.", []),
                            ("Marta comes in out of the rain. “Sit, Marta.”", ["Marta"]), ("“You,” he says. “Well, wait. No?”", []),
                            ("The inn is called The Goose. The cook is out.", ["The Goose"]), ("It is Captain Hale.", ["Captain Hale"]),
                            ("Then Marta laughs. Old Hob does not.", ["Marta", "Hob"]),
                            ("He swears by the Lady of the Fens and by Old Hob.", ["Lady of the Fens", "Old Hob"]), ("It is Oda's knife.", []),
                            ("He came up from Queen's Ferry on foot.", ["Queen's Ferry"]), ("They drink at the Ploughman's Rest.", ["Ploughman's Rest"])):
            self.assertEqual(strangers(told, ["Oda the butcher", "Captain Merric", "the Weaver's Rest"]), asked, told)
        play(w, sure(), "You ask, and it is Elian who lies there, from the Reach.", kept(new=[dead("Elian")], names=spoken_of("Reach")))
        self.assertEqual((names(w.at("l1", "item")), names(w.things[x] for x in w.here.ways)), (["Elian, dead"], ["the mill", "Reach"]))
        play(w, sure(), "You swear by the Lady, and nobody hears.", kept(silver=[paid(YOU, "Lady", 2)], coming=[comes("Lady", "hear of it")]))
        self.assertEqual((w.you.coins, w.turns[-1]["notes"]), (7, []))                                      # she is nobody

    def test_who_was_dead_already_was_never_alive(self):
        """The 12B's own: it had the dead boy on the litter down as somebody who lives in the next village and wants nothing."""
        w = guild_house()
        play(w, sure(), kept(gone("p1"), new=[dead("Elian")]))
        self.assertEqual((w.people(), w.others(), w.things["p2"].name, w.things["p2"].at), ([], [], "Elian, dead", "l1"))
        play(w, sure(), kept(holds("p2")))
        play(w, sure(to="l2"), kept())                                                                      # and you have him in your arms
        self.assertEqual((w.ground("p2"), w.people()), ("l2", []))

    def test_the_dead_are_asked_nothing_more(self):
        """Nor what they think of whoever they had to give way to."""
        w = guild_house()
        w.new("person", "Tobit", at="l2", tough=1)
        wanted = shape.kept(w, shape.codes(w, w.here), "Oda falls, and Tobit is dead too, they say.")
        for id, at, may in (("p1", shape.DEAD, True), ("p1", shape.FELL, False), ("p2", shape.DEAD, True), ("p2", shape.FELL, True)):
            self.assertIs(could(w, wanted, kept(moved(id, at))), may, (id, at))
        play(w, sure(to="l2"), kept(moved("p1", shape.FELL)))                                               # behind your back
        play(w, risky(against="p2"), kept(moved("p2", shape.DEAD)))
        self.assertEqual([(w.things[x].kind, w.things[x].at) for x in ("p1", "p2")], [("item", "l1"), ("item", "l2")])

    def test_whoever_turns_up_dead_is_not_the_one_who_lives(self):
        w = guild_house()
        w.new("person", "a guard", at="l1")
        play(w, sure(), kept(new=[dead("a guard")]))
        self.assertEqual((names(w.people()), names(w.at("l1", "item"))), (["Oda the butcher", "a guard"], ["a guard, dead"]))

    def test_a_name_can_be_anybodys_who_is_listed(self):
        w = guild_house()
        play(w, sure(), kept(new=[dead("a drowned boy"), somebody("a ferryman", "l2", code="n2")]))
        play(w, sure(), "“It's Elian,” she says. “Tora told me, at the ferry.”", kept(names={"Elian": {"is": "p2"}, "Tora": {"is": "p3"}}))
        self.assertEqual(names(w.things[x] for x in ("p2", "p3")), ["Elian, a drowned boy, dead", "Tora, a ferryman"])

    def test_a_thing_can_be_left_where_nobody_has_been(self):
        w = guild_house()
        play(w, sure(), kept(moved("i1", "Blackwater"), names=spoken_of("Blackwater")))
        self.assertEqual(w.things[w.things["i1"].at].name, "Blackwater")

    def test_the_dead_lie_where_they_were_said_to_lie(self):
        w = guild_house()
        w.new("item", "a ring", at=w.new("person", "Hob", at="l2").id)
        lies = lambda: (w.things["p2"].name, w.things["p2"].at, names(w.at("p2")), w.turns[-1]["notes"])                                # noqa: E731
        play(w, sure(), "Two men carry Hob in, dead and dripping.", kept(gone("p2")))
        self.assertEqual(lies(), ("Hob, dead", "l1", ["a ring"], ["Hob: dead", "Hob, dead: at the guild house"]))
        told = "Hob is dead, says Oda, and you might as well be, Rook."
        for name in ("Hob", "Oda", "Rook"):                                                                 # nobody dies twice, and you never do
            self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), told), kept(new=[dead(name)])), name)
        w.new("person", "Edda", at="l2")
        play(w, sure(), "Edda is dead, says Oda, and lies in the wheel race at the mill.", kept(moved("p3", shape.FELL)))
        self.assertEqual((w.things["p3"].at, w.turns[-1]["notes"]), ("l2", ["Edda: dead"]))
        self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), told), kept(moved("p1", shape.FELL))))

    def test_whoever_is_no_more_can_be_spoken_of(self):
        w = guild_house()
        w.new("person", "Kaelen", at="l2")
        table(w).strike("p2", "Kaelen")
        play(w, sure(), "She has not seen Kaelen since the spring, she says, nor his brother.",
             kept(new=[somebody("Kaelen", AWAY), somebody("his brother", AWAY)]))
        self.assertEqual([(p.name, p.at) for p in w.others()], [("his brother", AWAY)])

    def test_what_is_lost_is_found_again(self):
        w = guild_house()
        w.fact(w.new("item", "a sack of offal", look="it drips", at=YOU).id, "has a split seam")
        play(w, sure(), "Somebody has made off with the sack of offal.", kept(moved("i2", AWAY)))
        self.assertEqual(w.turns[-1]["notes"], ["a sack of offal: somewhere else"])
        self.assertNotIn("offal", scene(w))
        lost = "THINGS ELSEWHERE\na sack of offal (i2), nobody here could say where: it drips\n   has a split seam (f4)"
        self.assertIn(lost, scene(w, "I ask about the offal."))
        self.assertIn("i2", shape.codes(w, w.here, "I ask about the offal."))
        play(w, sure(to="l2"), "There is a sack of offal under the wheel, the same as ever, and you take it up.", kept(moved("i2", YOU)))
        self.assertEqual((names(w.at(YOU, "item")), facts(w, "i2")), (["a sack of offal"], ["has a split seam"]))
        play(w, sure(to="l1"), "You leave the sack of offal at the mill.", kept(moved("i2", "l2")))
        self.assertIn("a sack of offal (i2), at the mill", scene(w, "I go back for the sack."))

    def test_what_was_never_there_is_not_taken_for_what_is(self):
        """The 12B's own: her boots crunched on loose shale, and a shard of shale she had never seen was there out of the next valley."""
        w = guild_house()
        w.new("item", "a bucket of tar", at="l1")
        w.new("item", "a crust of bread", at="l1")
        w.set("i2", at="l2")
        w.new("item", "a ladder", at="l2")                                                                  # which Rook has never seen, and knows nothing of
        for told, *there in (("The boards are black with tar, and there is flour in all the bread.", False, True, False),
                             ("Her bucket is empty, and so is the ladder.", True, False, False)):
            asked = shape.kept(w, shape.codes(w, w.here), told)
            self.assertEqual([rf'\"{x}\": ' in asked for x in ("a bucket of tar (i2)", "a crust of bread (i3)", "a ladder (i4)")], there)
        self.assertEqual(["ELSEWHERE\na " + x in scene(w, "I climb up the ladder with the bucket.") for x in ("bucket", "ladder")], [True, False])
        drover = w.new("person", "a drover", at="l1").id
        w.new("item", "a tin whistle", at=drover)
        play(w, sure(), "A drover takes the road to the mill, and is no loss to anybody.", kept(moved(drover, "l2")))
        self.assertIn("THINGS ELSEWHERE\na tin whistle (i5), at the mill", scene(w, "I go after that whistle."))      # it went with him, and Rook had seen it
        play(w, sure(to="l2"), kept())
        play(w, sure(to="l1"), kept())
        self.assertEqual(names(w.left("the ladder")), ["a ladder"])

    def test_whoever_is_new_is_paid_by_what_they_are_called(self):
        """The 12B's own: `the owner, a man with a lined face, takes your coin`, and it was a man with a staff who was a silver richer."""
        w, told = guild_house(), "The girl with the ladle holds out her hand, and you put two silver in it."
        w.new("person", "a girl with a goose", at="l1", coins=1)
        play(w, sure(), told, kept(new=[somebody("The girl with the ladle")], silver=[paid(YOU, "n1", 2)]))
        self.assertEqual((w.things["p2"].coins, w.turns[-1]["notes"][-1]), (1, "2 silver from you to The girl with the ladle"))
        wanted = shape.grammar(shape.kept(w, shape.codes(w, w.here), told))
        self.assertNotIn(r'\"n1\"', wanted.replace(r'\"n1\": ', ""))                                        # the bare code is nothing to choose

    def test_as_before_but_is_what_comes_after_the_but(self):
        w = guild_house()
        play(w, sure(), kept(thinks("p1", "as before, a liar"), now("l1", "all is as it was, but the shutters are off")))
        self.assertEqual(w.turns[-1]["notes"], ["the guild house: the shutters are off", "Oda the butcher: thinks of Rook: a liar"])
        play(w, sure(), kept(now("l1", "the same smell as the tannery")))
        self.assertIn("the same smell as the tannery", facts(w, "l1"))
        for since in ("she has seen his hands shake", "she is tired of him"):
            play(w, sure(), kept(thinks("p1", f"as before, but {since}")))
            self.assertEqual(facts(w, "p1")[1:], [f"thinks of Rook: a liar, but {since}"])                  # and what stands before it still does

    def test_another_of_the_same_name_is_not_the_one_that_was_lost(self):
        w = guild_house()
        w.fact(w.new("item", "a key", look="brass", at=YOU).id, "opens the kiln")
        play(w, sure(), "The key is out of your hand and down the well.", kept(moved("i2", AWAY)))
        play(w, sure(), "She hands you a key, iron, and as long as your hand.", kept(holds({"name": "a key", "look": "iron"})))
        self.assertEqual([(t.look, facts(w, t.id)) for t in w.at(YOU, "item")], [("iron", [])])
        self.assertEqual((w.things["i2"].at, facts(w, "i2")), (AWAY, ["opens the kiln"]))

    def test_the_truth_is_for_those_to_tell_who_know_it(self):
        w = guild_house()
        self.assertIn("HIDDEN: Tobit feeds them (f3)", scene(w))
        w.new("person", "Tobit the miller", at="l2")
        self.assertIn("HIDDEN, and only Tobit the miller could tell: Tobit feeds them (f3)", scene(w))

    def test_whatever_was_spoken_of_is_asked_after(self):
        """The other half of that fault: a man drags the sack off, and it is still in the pack."""
        w = guild_house()
        w.new("item", "a sack of offal", at=YOU)
        man, told = somebody("a tall man", AWAY), "A tall man drags the sacks off, and he does not look round."
        wanted = shape.kept(w, shape.codes(w, w.here), told)
        for id, to, may in (("i2", "n1", True), ("i2", "l2", True), ("i2", "i2", False), ("i1", "p1", False), ("p1", "i2", False)):
            self.assertIs(could(w, wanted, kept(moved(id, to), new=[man])), may, (id, to))
        play(w, sure(), told, kept(moved("i2", "n1")))
        self.assertEqual((w.things["i2"].at, w.turns[-1]["notes"]), (YOU, []))                               # there is no such man, it says
        play(w, sure(), told, kept(moved("i2", "n1"), moved("p1", "l2"), new=[man]))
        self.assertEqual((names(w.at(YOU, "item")), names(w.at("p2")), w.things["p1"].at), ([], ["a sack of offal"], "l2"))
        self.assertEqual(w.turns[-1]["notes"],
                         ["new: a tall man, somewhere else", "Oda the butcher: at the mill", "a sack of offal: with a tall man"])
        w = guild_house()
        play(w, sure(), "The cleaver breaks, and half of it stays in the bone.", kept(gone("i1")))
        self.assertEqual(w.turns[-1]["notes"], ["a cleaver: gone"])

    def test_whoever_hides_nothing_has_no_secret(self):
        w = guild_house()
        for name, secret, n in (("Hob", "None.", 1), ("Marta", "nothing", 1), ("Edby", "nothing he would tell his wife", 2)):
            play(w, sure(), kept(new=[somebody(name) | {"secret": secret}]))
            self.assertEqual(len(w.of([*w.things][-1])), n, name)

    def test_a_secret_comes_out(self):
        """The 12B's own: she had the parchment in her fist, unread, and it wrote down that she knew what was on it. What there were no words
        for cannot have come out."""
        w = guild_house()
        ask = lambda told, done="": shape.kept(w, shape.codes(w, w.here), told, done)                       # noqa: E731
        for told, may in (("“There is water in it, and meat,” she says.", "f2"), ("“Tobit,” she says. “He is feeding them.”", "f3")):
            for what in ("f1", "f2", "f3", "something else"):
                self.assertIs(could(w, ask(told), kept(out=[what])), what in (may, "something else"), (told, what))
        self.assertNotIn("found out", ask("Oda the butcher says nothing of the guild."))
        self.assertIn("found out", ask("She nods, and will not look at you.", "I ask her if she puts water in the meat."))
        play(w, sure(), "“Water and meat,” she says. “It is the same everywhere.”", kept(out=["something else"]))
        self.assertEqual(w.turns[-1]["notes"], [])
        thimble = w.new("item", "a thimble", look="with a wreath of ivy round it and the letters of a name worn almost flat", at=YOU, hidden=True)
        play(w, sure(), "There is a thimble in the lining of your coat, and you never put it there.", kept(out=[thimble.id]))
        self.assertEqual(w.turns[-1]["notes"], ["you know now: a thimble, with you"])
        w.fact("p1", "wants to find her glove", hidden=True, role="want")
        self.assertTrue(could(w, ask("“You did not see a glove?” she says."), kept(out=[[*w.facts][-1]])))
        same = [w.fact(p, "wants the mill", hidden=True).id for p in ("p1", w.new("person", "Tobit", at="l2").id)]
        play(w, sure(), kept(out=[same[0]]))
        self.assertEqual([id in w.facts for id in same], [False, True])                                    # hers, and not his, word for word the same

    def test_nobody_is_written_down_whom_the_passage_never_named(self):
        w = guild_house()
        wanted = shape.kept(w, shape.codes(w, w.here), "“That’s Hob’s rope,” says the woman with the eel-basket.")
        for name, told in (("the woman with the eel-basket", True), ("Hob", True), ("hob’s rope", True), ("Edby", False), ("the man", False)):
            self.assertIs(could(w, wanted, kept(new=[somebody(name)])), told, name)
        self.assertFalse(could(w, shape.kept(w, ["l1"], "..."), kept(new=[somebody("Edby")])))

    def test_a_large_letter_is_no_name(self):
        w = guild_house()
        wanted = shape.kept(w, shape.codes(w, w.here), "The tall man by the stove looks up. Both of them come in.")
        for name, may in (("the tall man", True), ("The tall man", True), ("The Tall Man", False), ("Both of them", True), ("both of them", True)):
            self.assertIs(could(w, wanted, kept(new=[somebody(name)])), may, name)
        play(w, sure(), "Two men come in out of the rain and sit down.", kept(new=[somebody("two men")]))
        play(w, sure(to="l2"), "Two women are waiting at the gate. Two men are not.", kept(new=[somebody("two women"), somebody("two men", code="n2")]))
        self.assertEqual((names(w.people("l1")), names(w.people())), (["Oda the butcher", "two men"], ["two women", "two men"]))
        w.fact("m1", "The priest saw Tobit do it", hidden=True, role="truth")
        for name in ("The guard", "Tobit"):
            w.new("person", name, at="l2")
        self.assertIn("HIDDEN, and only Tobit could tell: ", scene(w))

    def test_what_you_struck_out_never_was(self):
        w = guild_house()
        t = play(w, sure(), kept(now("p1", "owes Rook a pig")))
        id = w.of("p1")[-1].id
        t.strike(id, "something else that has this code by now")
        self.assertIn("owes Rook a pig", facts(w, "p1"))
        t.strike(id, "owes Rook a pig")
        self.assertNotIn("owes Rook a pig", facts(w, "p1"))
        self.assertIn("THE PLAYER SAYS THIS NEVER WAS, whatever the story told\nowes Rook a pig", scene(w))
        t.strike("p1", "Oda the butcher")                                                               # or nobody of that name was there
        self.assertEqual((w.people(), names(w.at("l1", "item"))), ([], ["a cleaver"]))
        self.assertIn("\nOda the butcher", scene(w))
        for id in (YOU, "l1", "m1"):
            t.strike(id, w.things[id].name)
        self.assertEqual((w.here.id, len(w.matters())), ("l1", 2))
        w.back()                                                                                        # and it stays so, whatever else is taken back
        self.assertEqual((w.people(), names(w.at("l1", "item")), len(w.turns)), ([], ["a cleaver"], 1))
        self.assertEqual(w.new("item", " a pail. ", at="l1").name, "a pail")                             # a name is kept as a fact is, or it could not be found

    def test_a_death_that_never_was_leaves_them_alive(self):
        w = guild_house()
        w.set("p1", tough=4)
        w.fact("p1", "wants to sell the hall", hidden=True, role="want")
        play(w, sure(), kept(coming=[comes("p1", "ask Rook to supper")]))
        t = play(w, sure(), "“She went under the ice,” says the carter, who was never there.", kept(gone("p1")))
        t.strike("p1", "Oda the butcher, dead")
        self.assertEqual((names(w.people()), w.things["p1"].tough, facts(w, "p1")), (["Oda the butcher"], 4, ["waters the guild's meat", "wants to sell the hall"]))
        self.assertIn("Oda the butcher will ask Rook to supper", names(w.matters()))
        self.assertIn("THE PLAYER SAYS THIS NEVER WAS, whatever the story told\nOda the butcher, dead", scene(w))
        play(w, sure(), kept(gone("p1")))                                                                   # she can still die, and be nobody at all
        play(w, sure(), "You take Oda the butcher over your shoulder, and she is no weight at all.", kept(moved("p1", YOU)))
        t.strike("p1", "Oda the butcher, dead")
        self.assertEqual(w.things["p1"].at, "l1")                                                           # on her own feet again
        t.strike("p1", "Oda the butcher")
        self.assertEqual((w.people(), names(w.at("l1", "item"))), ([], ["a cleaver"]))

    def test_a_death_struck_out_and_taken_back_is_neither(self):
        for at, turns_since in (("l1", 0), ("l1", 1), (YOU, 0), (YOU, 1)):
            w = guild_house()
            w.set("p1", at=at)
            t = play(w, sure(), kept(gone("p1")))
            for _ in range(turns_since):
                play(w, sure(), "It rains on the roof all that while, and nobody says a word.", kept())
            t.strike("p1", "Oda the butcher, dead")
            for _ in range(2):
                self.assertEqual((names(w.people()), w.things["p1"].at), (["Oda the butcher"], at))          # beside you, if she was
                w.back()
            self.assertEqual([f.text for f in w.struck], ["Oda the butcher, dead"])

    def test_a_secret_struck_out_was_none_before_it_came_out_either(self):
        w = guild_house()
        t = play(w, sure(), "“So I water it. The meat,” says Oda. “What of it?”", kept(out=["f2"]))
        t.strike(w.of("p1")[-1].id, "waters the guild's meat")
        w.back()
        self.assertEqual((facts(w, "p1"), [f.text for f in w.struck]), ([], ["waters the guild's meat"]))

    def test_whoever_never_was_never_was_by_any_name(self):
        w = guild_house()
        carter = w.new("person", "the carter", at="l1").id
        t = play(w, sure(), "“It's Hob,” says the carter, and spits into the straw.", kept(names={"Hob": {"is": carter}}))
        t.strike(carter, "Hob, the carter")
        w.back()
        self.assertEqual(names(w.people()), ["Oda the butcher"])

    def test_what_was_struck_stays_struck_wherever_it_has_got_to(self):
        """A drover dies and turns out to be Bo, and the truth of a trouble that is over lies where it was: struck out there, and the turn taken back."""
        w = guild_house()
        drover = w.new("person", "a drover", at="l1").id
        t = play(w, sure(), "The drover is under the cart, and he does not get up.", kept(gone(drover)))
        play(w, sure(), "“Bo,” says Oda, and shuts his eyes for him. “He was called Bo.”", kept(names={"Bo": {"is": drover}}))
        t.strike(drover, w.things[drover].name)
        w.back()
        self.assertEqual((names(w.people()), w.things[drover].kind), (["Oda the butcher", "a drover"], "person"))
        w.set("m1", worn=3)
        t = play(w, risky(against="m1"), kept(heard="the wolves are gone"))
        truth = next(f for f in w.of("l1") if f.text == "Tobit feeds them")
        t.strike(truth.id, truth.text)
        w.back()
        self.assertNotIn("Tobit feeds them", [f.text for f in w.facts.values()])

    def test_what_only_the_last_telling_made_up_is_struck_out_of_the_next(self):
        w = guild_house()
        t = play(w, sure(), "A dog called Biter lies across your feet.", kept(now("p1", "is Rook's aunt"), new=[somebody("Biter")]))
        t.strike("p2", "Biter")
        t.strike(w.of("p1")[-1].id, "is Rook's aunt")
        t.mind.lines = ["You sit down, and nobody lies across your feet.", kept()]
        self.assertIsNone(t.again())                                                                        # by the same ruling: that did not rest on it
        told = "\n".join(said["content"] for said in t.mind.talks[-2])                                      # what the teller has before them
        self.assertIn("THE PLAYER SAYS THIS NEVER WAS, whatever the story told\nBiter\nis Rook's aunt", told)
        self.assertEqual((names(w.people()), len(w.struck)), (["Oda the butcher"], 2))

    def test_what_is_struck_out_of_a_place_does_not_come_back_with_it(self):
        w = guild_house()
        dog = {k: v for k, v in somebody("Biter").items() if k not in ("code", "is", "at")}
        there = sure(to="new: the lane"), "You come into the lane, and it is as quiet there as it ever was.", kept()
        with patch.object(Random, "choice", lambda self, options: options[1]):                               # there is somebody
            lane = place(way="l2")
            t = play(w, there[0], {"look": lane.pop("look"), "facts": lane.pop("facts"), "people": [dog], **lane}, *there[1:])
            self.assertEqual(names([*w.at("l3", "item"), *w.people()]), ["a pail", "Biter"])
            for id, text in (("i2", "a pail"), ("p2", "Biter"), (w.of("l3")[0].id, "a gate, shut")):
                t.strike(id, text)
            w.back()
            t.mind.lines = [*there]
            t.turn("I go to the lane.")
        self.assertEqual((w.here.name, w.at("l3", "item"), w.people(), w.of("l3")), ("the lane", [], [], []))

    def test_what_was_ruled_on_something_struck_out_is_ruled_on_again(self):
        for struck, name in (("f1", "dull and nicked"), ("p1", "Oda the butcher")):
            w = guild_house()
            t = play(w, risky(against="p1", helps=[why("f1")]), kept(WARY), line="I ask for the cleaver.")
            t.strike(struck, name)
            t.mind.lines = [risky(badly="It bites harder.")]
            self.assertEqual(t.again(), ("I ask for the cleaver.", risky(badly="It bites harder.")), name)      # and the dice are theirs to roll
            self.assertEqual(len(w.turns), 1)
        t = play(w, risky(helps=[why("f3")]), kept(), line="I follow the tracks.")
        t.strike("f3", "Tobit feeds them")
        t.mind.lines = [sure(), "There are none. You follow them all the same.", kept()]
        self.assertIsNone(t.again())
        self.assertEqual((w.turns[-1]["roll"], w.turns[-1]["line"]), (None, "I follow the tracks."))


class Stakes(unittest.TestCase):
    def test_nothing_is_sure_while_somebody_minds_or_it_could_go_wrong(self):
        w = guild_house()
        wanted = shape.ruling(w)
        for ruling, may in ((sure(), True), (risky(), True), (risky(against="p1"), True), (sure() | {"against": "p1"}, False),
                            (sure() | {"badly": "It bites."}, False), (risky(badly="nothing"), False), (sure() | {"can they": "You have no knife."}, False)):
            self.assertIs(could(w, wanted, ruling), may, ruling)

    def test_what_you_have_not_noticed_is_not_given_away(self):
        w = guild_house()
        helps = [why("i1", "it is heavy"), why("something else", "she looks away.")]
        s = table(w).stakes(risky(helps=helps, hinders=[why("f2", "she waters it")]))
        self.assertEqual((s["price"], s["against"]), ("", None))
        self.assertEqual(s["because"], ["+1 trying", "+2 good with small tools", "+1 nobody stands in your way", "+1 it is heavy", "+1 she looks away",
                                        "-1 something you have not noticed"])
        self.assertEqual(s["dice"], "5 dice")
        self.assertEqual(table(w).stakes(risky(against="p1", hinders=[why("p1", "she is strong")]))["dice"], "3 dice")     # how tough she is counts already

    def test_what_was_begun_behind_your_back_is_not_named(self):
        w = guild_house()
        w.new("matter", "the kiln", at="l1", hidden=True, size=6, pace=3)
        self.assertEqual(table(w).stakes(risky(helps=[why("m3")]))["because"][-1], "+1 something you have not noticed")
        self.assertFalse(could(w, shape.ruling(w), risky(cost="m3")))
        play(w, sure(), kept(ended=["m3"]))
        self.assertEqual(w.turns[-1]["notes"], [])
        w.new("matter", "the kiln", at="l1", hidden=True, size=6, pace=3)
        play(w, sure(), kept(out=["m4"]))
        self.assertEqual((w.turns[-1]["notes"], w.things["m4"].hidden), (["you know now: the kiln"], False))

    def test_the_price_is_named_before_it_is_paid(self):
        t = table(guild_house())
        price = lambda **r: tuple(t.stakes(risky(**r))[k] for k in ("price", "part"))                             # noqa: E731
        self.assertEqual([price(cost="death"), price(cost="time"), price(cost="m1")],
                         [("5 of your 10 grit", "3 grit"), ("an hour or more", "twice as long"), ("closer to coming about: wolves in the Greywood", "")])
        t.world.set(YOU, grit=2)
        self.assertEqual(price(cost="a wound"), ("all your grit, and you go down", "1 grit"))
        self.assertEqual(t.stakes(risky(against="p1"))["against"], {"name": "Oda the butcher", "worn": 0, "tough": 1})
        self.assertEqual([t.stakes(risky(cost=cost))["deadly"] for cost in ("a wound", "death")], [False, True])
        self.assertEqual((t.stakes(sure()), t.stakes(tried(**{"can they": "You have no wings."}))), ({}, {}))

    def test_what_goes_badly_costs(self):
        w = guild_house()
        play(w, risky(cost="death"), kept(), grade="badly")
        self.assertEqual(w.you.grit, rules.GRIT - 5)
        play(w, risky(cost="a wound"), kept(), grade="at a cost")
        self.assertEqual(w.you.grit, rules.GRIT - 6)
        play(w, risky(cost="time"), kept(), grade="badly")
        self.assertEqual(w.turns[-1]["minutes"], 60)
        play(w, risky(cost="m1"), kept(), grade="badly")
        self.assertEqual(w.things["m1"].run, 1)
        play(w, sure(), kept(moved("i1", YOU)))
        for cost, minutes in (("m1", 20), ("i1", 20), ("time", 40)):                                             # there is no half of a cleaver
            play(w, risky(cost=cost), kept(), grade="at a cost")
            self.assertEqual((w.things["m1"].run, names(w.at(YOU, "item")), w.turns[-1]["minutes"]), (1, ["a cleaver"], minutes))
        play(w, risky(cost="i1"), kept(), grade="badly")
        self.assertEqual(w.at(YOU, "item"), [])

    def test_going_badly_is_not_having_it(self):
        w = guild_house()
        for grade, has_it in (("badly", False), ("at a cost", True)):
            asked = play(w, risky(), kept(), grade=grade).mind.asked[1]
            self.assertEqual(("they do not have what they were after: It bites." in asked, "It works." in asked), (not has_it, has_it))

    def test_they_can_wait_until_a_time_of_day(self):
        w = guild_house()
        w.set(YOU, grit=2)
        for until, hour, grit in (("afternoon", "day 1, afternoon", 2), ("night", "day 1, night", rules.GRIT), ("dawn", "day 2, dawn", rules.GRIT)):
            t = play(w, sure(takes=f"until {until}"), kept())
            self.assertEqual((when(w.minutes), w.you.grit), (hour, grit))                                   # seven hours of quiet mend you
            self.assertIn(f"It is {hour} as this ends.", t.mind.asked[1])
        self.assertFalse(could(w, shape.ruling(w), sure(takes="until dawn")))                               # it is that already
        self.assertNotIn("as this ends", play(w, sure(), kept()).mind.asked[1])

    def test_when_the_story_lets_the_day_go_by_it_has_gone_by(self):
        """The 12B's own: she walked to the village, and in the same breath slept until dawn, and the clock said forty minutes."""
        w = guild_house()
        w.set(YOU, grit=2)
        play(w, sure(takes="a while"), "You count nails until the sun has gone round to the other window.", kept(time="day 1, afternoon"))
        self.assertEqual((when(w.minutes), w.minutes, w.you.grit), ("day 1, afternoon", 4 * 60, 2))
        play(w, risky(takes="an hour", cost="time"), "You sit up with her until the cocks crow.", kept(time="day 2, dawn"), grade="at a cost")
        self.assertEqual((when(w.minutes), w.minutes, w.you.grit), ("day 2, dawn", 20 * 60, 2))              # that was no rest
        play(w, sure(takes="a while"), "You sleep the whole day away in the straw, and nobody comes.", kept(time="day 2, evening"))
        self.assertEqual((when(w.minutes), w.you.grit), ("day 2, evening", rules.GRIT))
        self.assertGreater(w.things["m1"].run, 0)
        wanted = shape.kept(w, shape.codes(w, w.here), DONE, minutes=rules.MINUTES["a night"])
        self.assertTrue(could(w, wanted, kept()) and could(w, wanted, kept(time="day 3, dawn")))
        self.assertFalse(could(w, wanted, kept(time="day 4, dawn")))
        play(w, sure(takes="half a day"), "The lamps are still being lit as you come in.", kept(time="day 2, evening"))
        self.assertEqual(w.turns[-1]["minutes"], rules.MINUTES["half a day"])                               # no time was ever given back

    def test_a_night_ends_at_the_next_dawn(self):
        """To bed after midnight and up with the sun is one day, and not two. But that is not for the question to say: told with every passage when a
        night in it would end, the 12B ended a walk of a few minutes there."""
        w = guild_house()
        for until in ("night", "deep in the night"):
            play(w, sure(takes=f"until {until}"), kept())
            wanted = shape.kept(w, shape.codes(w, w.here), "You lie down on the bench and sleep until the cocks crow.")
            self.assertEqual([could(w, wanted, kept(time=f"day {day}, dawn")) for day in (1, 2, 3)], [False, True, False])
            self.assertNotIn("day ", play(w, sure(takes="a moment"), kept()).mind.asked[2])

    def test_with_nothing_left_you_go_down_and_live(self):
        w = guild_house()
        w.set(YOU, grit=2)
        t = play(w, risky(cost="death"), kept(), grade="badly")
        self.assertEqual((w.you.grit, w.minutes), (3, 500))
        self.assertIn("You live.", t.mind.asked[1])

    def test_a_push_is_paid_for(self):
        w = guild_house()
        t = table(w, risky(), DONE, kept())
        t.turn("I do it.", push=True)
        self.assertEqual((w.you.grit, len(w.turns[-1]["roll"]["dice"]), w.turns[-1]["roll"]["because"][-1]), (rules.GRIT - 1, 5, "+1 pushed"))

    def test_the_tough_are_worn_down(self):
        w = guild_house()
        w.set("p1", tough=4)
        t = play(w, risky(against="p1", takes="an hour", to="l2"), kept(WARY))
        self.assertEqual((w.things["p1"].worn, w.here.id), (2, "l1"))                         # it took an hour, and they are not past her yet
        self.assertIn("nearer to this, which they do not have yet: It works.", t.mind.asked[1])
        self.assertIn("has not given way yet", t.mind.asked[1])
        t = play(w, risky(against="p1"), kept(WARY))
        self.assertIn("Oda the butcher gives way, because of what you just did", t.mind.asked[1])
        play(w, sure(takes="an hour"), kept())
        self.assertEqual(w.things["p1"].worn, 0)                                             # and an hour later they are themselves again

    def test_a_night_mends_you_when_it_is_a_quiet_one(self):
        w = guild_house()
        w.set(YOU, grit=2)
        play(w, risky(takes="a night"), kept())
        self.assertEqual(w.you.grit, 2)
        play(w, sure(takes="a night"), kept())
        self.assertEqual(w.you.grit, rules.GRIT)
        for takes in ("until night", "an hour", "an hour"):
            play(w, sure(takes=takes), kept())
        w.set(YOU, grit=2)
        play(w, sure(takes="until dawn"), kept())                                   # to bed at ten, and it is dawn before the night has been a whole one
        self.assertEqual((when(w.minutes).split(", ")[1], w.you.grit), ("dawn", rules.GRIT))
        w.set(YOU, grit=2)
        play(w, sure(takes="half a day"), kept())
        self.assertEqual(w.you.grit, 2)


class Matters(unittest.TestCase):
    """What is unsettled."""
    def test_time_moves_it_and_it_shows(self):
        w = guild_house()
        for _ in range(3):
            play(w, sure(takes="a night"), kept())
        self.assertEqual(w.things["m1"].run, 2)
        self.assertIn("a ewe is found", facts(w, "l1"))

    def test_what_somebody_means_to_do_comes_about(self):
        w = guild_house()
        play(w, sure(takes="a night"), kept(coming=[comes("p1", "ask Rook to supper")]))
        self.assertEqual((w.things["m3"].name, w.things["m3"].run), ("Oda the butcher will ask Rook to supper", 0))         # not before it was begun
        self.assertIn("left alone, it comes about (0 of 6 of the way there)", scene(w))
        for _ in range(3):
            t = play(w, sure(takes="a night"), kept())
        self.assertIn("what nobody stopped comes about: Oda the butcher will ask Rook to supper.", t.mind.asked[1])
        self.assertEqual(w.things["m3"].at, "")

    def test_a_promise_kept_does_not_come_due(self):
        w = guild_house()
        supper = comes("p1", "ask Rook to supper")
        self.assertFalse(could(w, shape.kept(w, shape.codes(w, w.here), DONE), kept(coming=[comes("l1", "pay for ears")])))      # only people do
        play(w, sure(), kept(coming=[supper]))
        play(w, sure(), kept(ended=["m3"]))
        self.assertEqual(names(w.matters()), ["wolves in the Greywood", "the low well"])
        play(w, sure(), kept(coming=[supper, supper]))
        play(w, sure(), kept(coming=[supper, comes("Tora", "ask them too")], new=[somebody("Tora")]))        # once is enough
        self.assertEqual(names(w.matters()[2:]), ["Oda the butcher will ask Rook to supper", "Tora will ask them too"])

    def test_what_somebody_means_to_do_goes_where_they_go(self):
        w = guild_house()
        tora = w.new("person", "Tora", at="l1").id
        play(w, sure(), "“That cart is mine by the frost,” says Tora. “Ask Edda.”",
             kept(names={"Edda": {k: v for k, v in somebody("Edda", AWAY).items() if k not in ("code", "name")}},
                  coming=[comes(tora, "come for the cart"), comes("Edda", "say whose cart it is")]))
        self.assertEqual([w.where(m) for m in w.matters()[2:]], ["l1", "l1"])
        play(w, sure(), "Tora goes off to the mill in a temper, and does not look round.", kept(moved(tora, "l2")))
        self.assertIn("Tora will come for the cart (m3), at the mill", scene(w))
        self.assertIn("Edda will say whose cart it is (m4), at the guild house", scene(w))                  # nobody could say where she is
        for _ in range(4):
            t = play(w, sure(takes="a night"), kept())
        self.assertNotIn("Tora will", t.mind.asked[1])
        self.assertIn("Edda will say whose cart it is", t.mind.asked[1])
        table(w, elsewhere("Tora took the wrong cart from the mill.")).elsewhere.goes_on()
        self.assertIn("Tora took the wrong cart from the mill", facts(w, "l2"))
        self.assertEqual(names(w.matters()), ["wolves in the Greywood", "the low well"])

    def test_what_somebody_means_to_do_to_you_finds_you(self):
        w = guild_house()
        tam = w.new("person", "Tam", at="l1").id
        play(w, sure(), "“I'll have that purse off you yet,” says Tam, and he is gone, up the road to the mill.",
             kept(moved(tam, "l2"), coming=[comes(tam, "have that purse by the frost", to=YOU), comes("p1", "tell the miller what Rook did", to="l2")]))
        play(w, sure(to="new: the lane"), place(way="new: nowhere"), "You go down the lane, and it is as wet as it ever was.", kept())
        self.assertIn("Tam will have that purse by the frost (m3), at the lane", scene(w))
        self.assertIn("Oda the butcher will tell the miller what Rook did (m4), at the mill", scene(w))    # it speaks of you, and is not for you to hear
        w.set(tam, at=AWAY)
        while w.things["m3"].at:
            t = play(w, sure(takes="a night"), kept())
        self.assertIn("here, around you, what nobody stopped comes about: Tam will have that purse by the frost", t.mind.asked[1])
        self.assertIn("Tam", names(w.people()))

    def test_nothing_comes_of_what_the_dead_meant_to_do(self):
        for end, note in ((lambda w: play(w, sure(), kept(gone("p1"))), True), (lambda w: w.strike("p1", "Oda the butcher"), False)):
            w = guild_house()
            play(w, sure(), kept(coming=[comes("p1", "salt the well")]))
            end(w)
            self.assertEqual((names(w.matters()), "no longer: Oda the butcher will salt the well" in w.turns[-1]["notes"]),
                             (["wolves in the Greywood", "the low well"], note))
        play(w := guild_house(), sure(), kept(gone("p1"), coming=[comes("p1", "salt the well")]))
        self.assertEqual((len(w.matters()), w.turns[-1]["notes"]), (2, ["Oda the butcher: dead"]))

    def test_nobody_has_more_hanging_over_them_than_they_can_mind(self):
        w = guild_house()
        for n in range(rules.THREADS):
            w.new("matter", f"Tobit will do them in, {n}", at="l2", size=6, pace=30, hidden=True)            # what they do not know of crowds out nothing
        for n in range(rules.THREADS):
            self.assertTrue(could(w, shape.kept(w, shape.codes(w, w.here), "It is done."), kept(coming=[comes("p1", f"come {n} times")])))
            play(w, sure(), kept(coming=[comes("p1", f"come {n} times")]))
        self.assertNotIn("to come", shape.kept(w, shape.codes(w, w.here), "It is done."))

    def test_what_nobody_stopped_comes_about_around_you(self):
        w = guild_house()
        w.set("m1", run=6)
        t = play(w, sure(), kept())
        self.assertIn("what nobody stopped comes about: wolves in the Greywood. They come into the street.", t.mind.asked[1])
        self.assertIn("HIDDEN: Tobit feeds them", scene(w))                                                # and it can still be found out
        self.assertEqual(names(w.matters()), ["the low well"])
        w.set("m2", run=6)
        t = play(w, sure(to="l2"), kept())                                                                  # they come there just as it happens
        self.assertIn("comes about: the low well", t.mind.asked[1])
        self.assertIn("This is what is there:\nWHERE\nthe mill (l2)", t.mind.asked[1])

    def test_what_you_end_is_heard_of_and_what_was_behind_it_comes_out(self):
        w = guild_house()
        w.set("m1", worn=2)
        w.fact("m1", "the reeve owes ten silver to whoever ends it")
        t = play(w, risky(against="m1"), kept(heard="the wolves are gone, and good riddance"))
        self.assertEqual(names(w.matters()), ["the low well"])
        self.assertIn("it comes out what was really behind it: Tobit feeds them", t.mind.asked[1])
        self.assertIn("\"heard\": what people elsewhere", t.mind.asked[2])
        self.assertIn("Tobit feeds them", json.dumps(view(w)))
        self.assertIn("the reeve owes ten silver to whoever ends it", facts(w, "l1"))                       # what was promised is still owed
        self.assertNotIn("Tobit feeds them", outlook(w, w.here, w.things["p1"]))                            # and nobody but you was told of it
        play(w, sure(to="l2"), kept())
        self.assertNotIn("good riddance", scene(w))                                                         # with nobody at the mill to say it
        play(w, sure(), kept(new=[somebody("Hob")]))
        self.assertIn("people here say: the wolves are gone, and good riddance", scene(w))

    def test_what_nobody_saw_is_no_news(self):
        w = guild_house()
        w.set("m1", worn=2)
        play(w, risky(against="m1"), kept(gist="Rook drowned Tobit, and no living soul knows.", heard="nothing"))
        self.assertNotIn("Rook drowned Tobit", str(w.facts))

    def test_the_truth_is_a_good_part_of_the_way(self):
        w = guild_house()
        w.set("m1", worn=2)
        play(w, sure(), kept(out=["f3"]))
        self.assertEqual((w.things["m1"].worn, w.things["m1"].open), (3, True))
        self.assertIn("Tobit feeds them", json.dumps(view(w)))


class WhileTheyRead(unittest.TestCase):
    """What the world does by itself."""
    def setUp(self):
        self.w = w = guild_house()
        self.tobit = w.new("person", "Tobit", at="l2").id
        w.fact(self.tobit, "wants the mill", hidden=True, role="want")

    def table_of(self, *lines):
        return table(self.w, *lines)

    def goes_on(self, *lines):
        self.table = self.table_of(*lines)
        return self.table.elsewhere.goes_on()

    def waits(self):
        play(self.w, sure(takes="half a day"), kept())

    def test_nobody_acts_before_they_would(self):
        self.assertFalse(self.goes_on())

    def test_whoever_goes_off_goes_on_living(self):
        """By the fourth turn of the 12B's evening half of those it had begun with had walked off, and had no place left to take a step in."""
        play(self.w, sure(), kept(moved("p1", AWAY)))
        self.waits()
        self.assertEqual(self.w.things["p1"].at, AWAY)
        for told in ("Tobit counted the sacks.", "Oda sold her cleaver at the mill."):
            self.assertTrue(self.goes_on(elsewhere(told)))
        self.assertEqual((self.w.things["p1"].at, facts(self.w, "p1")[-1]), ("l2", "Oda sold her cleaver at the mill"))
        self.w.set("p1", at=AWAY, acted=-1000)
        self.w.set(YOU, at="l2")
        self.w.set("l1", seen=False)
        self.assertFalse(self.table.elsewhere.haunts(self.w.things["p1"]))                                  # there is nowhere else she could be

    def test_people_out_of_sight_act_and_it_is_heard_of(self):
        self.waits()
        self.assertTrue(self.goes_on(elsewhere(
            "Tobit carried the sacks to the kiln.", now("l2", "flour on the back step"), lies("a dropped glove"),
            coming=[comes(self.tobit, "burn them")], heard="there was a light at the mill")))
        self.assertFalse(self.goes_on())
        self.assertEqual((facts(self.w, "l2")[0], names(self.w.at("l2", "item"))), ("flour on the back step", ["a dropped glove"]))
        self.assertIn("people here say: there was a light at the mill", scene(self.w))
        self.assertIn("HIDDEN: Tobit carried the sacks to the kiln", scene(self.w))
        for secret in ("Tobit carried", "burn them", "wants the mill"):
            self.assertNotIn(secret, json.dumps(view(self.w)))

    def test_what_they_did_unseen_you_do_not_know(self):
        self.waits()
        self.goes_on(elsewhere("Tobit hurt his hand.", now(self.tobit, "has a burnt hand"), now("l2", "smells of smoke")))
        self.assertIn("HIDDEN: has a burnt hand", scene(self.w))
        play(self.w, sure(to="l2"), kept())
        for text, shows in (("smells of smoke", True), ("burnt hand", False)):
            self.assertIs(text in json.dumps(view(self.w)), shows, text)

    def test_what_they_took_unseen_you_do_not_know_they_have(self):
        self.w.new("item", "a hymn book", look="black", at="l2")
        self.waits()
        self.goes_on(elsewhere("Tobit put the hymn book inside his coat.", moved("i2", self.tobit)))
        play(self.w, sure(to="l2"), kept())
        self.assertIn("HIDDEN: has a hymn book (i2)", scene(self.w))
        self.assertNotIn("hymn book", json.dumps(view(self.w)["people"]))
        play(self.w, sure(), "His coat falls open. There is a hymn book in it, a black one.", kept(out=["i2"]))
        self.assertEqual(self.w.turns[-1]["notes"], ["you know now: a hymn book, with Tobit"])
        self.assertIn("hymn book", json.dumps(view(self.w)["people"]))
        self.w.set("i2", hidden=True)
        self.w.strike(self.tobit, "Tobit")
        self.assertEqual([(i.name, i.hidden) for i in self.w.at("l2", "item")], [("a hymn book", False)])      # left lying there, for all to see

    def test_a_name_given_behind_your_back_is_not_given_to_you(self):
        self.w.new("person", "a drover", at="l2")
        self.waits()
        self.goes_on(elsewhere("Tobit asked the drover's name. It was Tam.", new=[{"code": "n1", "name": "Tam", "is": "p3"}]))
        play(self.w, sure(to="l2"), kept())
        self.assertEqual(names(self.w.people()), ["Tobit", "a drover"])

    def test_nobody_is_taken_from_your_side_while_you_are_not_looking(self):
        self.waits()
        self.goes_on(elsewhere("Tobit saw Rook and Oda.", new=[somebody("Oda"), somebody("Rook", AWAY, "n2")]))
        self.assertEqual((names(self.w.people()), self.w.here.id, len(self.w.others())), (["Oda the butcher"], "l1", 1))

    def test_whoever_or_whatever_is_of_somewhere_is_the_only_one(self):
        """There is one smith of Kettle End, and one chapel at Stow, however far from there they are spoken of."""
        w = self.w
        stow = w.new("place", "the chapel at Stow", ways=["l2"], seen=True).id
        w.set("l2", ways=["l1", stow])
        smith = w.new("person", "the smith of Kettle End", at=stow).id
        self.waits()
        w.set(smith, acted=w.minutes)                                                                       # it is Tobit's turn
        self.goes_on(elsewhere("Tobit found the smith of Kettle End in the race, drowned.", new=[dead("the smith of Kettle End")]))
        self.assertEqual([(t.id, t.kind, t.at) for t in w.things.values() if "smith" in t.name], [(smith, "item", "l2")])
        play(w, sure(to="new: the chapel at Stow"), kept())
        self.assertEqual(w.here.id, stow)

    def test_talk_of_you_out_of_your_sight_is_only_talk(self):
        for with_you in (False, True):
            self.setUp()
            self.w.set("p1", at=YOU if with_you else "l1")
            self.waits()
            self.goes_on(elsewhere("Tobit swore that Oda was dead, and that Rook had paid him for it.", new=[dead("Oda"), somebody("Rook", AWAY, "n2")],
                                   silver=[paid("n2", self.tobit, 4), paid("n1", self.tobit, 2)], coming=[comes("n2", "pay the rest")]))
            self.assertEqual((names(self.w.people()), self.w.things["p1"].coins, self.w.you.coins, len(self.w.matters())), (["Oda the butcher"], 5, 7, 2))

    def test_whoever_lies_where_you_are_lies_there_still(self):
        for at in ("l1", YOU):
            self.setUp()
            hob = self.w.new("dead", "Hob", at=at).id
            self.waits()
            self.goes_on(elsewhere("Tobit told the reeve's man of Hob, dead in the mill race.", new=[dead("Hob")]))
            self.assertEqual(self.w.things[hob].at, at)

    def test_your_company_is_what_they_were_doing(self):
        play(self.w, sure(to="l2"), kept())
        self.waits()
        play(self.w, sure(to="l1"), kept())
        self.assertFalse(self.goes_on())                                         # Tobit was with you all those hours, and Oda is with you now

    def test_they_act_on_what_they_know(self):
        play(self.w, sure(to="l2"), kept())
        play(self.w, sure(), kept(learns("Oda is leaving", self.tobit), gist="Rook told Tobit a lie about Oda."))
        play(self.w, sure(to="l1"), kept(gist="Rook gave Tobit his word that nobody would hear of it."))
        self.waits()
        self.goes_on(elsewhere("Tobit sat down."))
        self.assertIn("Tobit feeds them", self.table.mind.asked[0])                                              # it is about them
        self.assertIn("remembers day 1, morning: Rook gave Tobit his word", self.table.mind.asked[0])
        self.assertEqual(["Oda is leaving" in self.table.mind.asked[0], "a lie" in self.table.mind.asked[0]], [True, False])       # to him it is none
        self.assertNotIn("waters the guild's meat", self.table.mind.asked[0])
        self.assertNotIn("people here say", scene(self.w))

    def test_that_you_know_of_it_tells_nobody_else(self):
        w = self.w
        marta = w.things[w.new("person", "Marta", at="l1").id]
        w.fact("p1", "wants Marta gone", role="want")                                                       # all of this has come out to the player
        w.fact("p1", "sold Marta's boat", role="secret")
        w.fact("p1", "has sunk Marta's skiff", hidden=True)                                                 # and this has not
        w.fact("p1", "walked to the kiln by night", hidden=True, role="deed")
        play(w, sure(), "“Tobit feeds them,” Oda says in your ear, “and I walked to the kiln, that night, and I will have Marta out by the frost.”",
             kept(out=["f3", [*w.facts][-1]], coming=[comes("p1", "have Marta out of the hall")], gist="Oda whispered to Rook that she will have Marta out."))
        for _ in range(9):
            play(w, sure(), kept(gist="Rook waits."))
        hers, others = outlook(w, w.here, w.things["p1"]), outlook(w, w.here, w.things[w.new("person", "Yrsa", at="l1").id])
        for what in ("wants Marta gone", "sold Marta's boat", "sunk Marta's skiff", "walked to the kiln", "will have Marta out of the hall", "Oda whispered to Rook"):
            self.assertEqual((what in hers, what in others, what in outlook(w, w.here, marta).replace("remembers day 1, morning: Oda whispered to Rook", "")),
                             (True, False, False), what)
        self.assertNotIn("Tobit feeds them", others)                                                        # it is for him to tell, still
        self.assertIn("Tobit feeds them", outlook(w, w.things["l2"], w.things[self.tobit]))
        self.assertIn("wolves in the Greywood", others)                                                     # what everybody talks of, they do too

    def test_ideas_come_out_of_what_you_know(self):
        self.w.fact(self.w.new("item", "a box", at=YOU).id, "has a false bottom", hidden=True)
        self.goes_on()
        self.table = self.table_of(["I run.", "I hide.", "I sing."])
        self.table.ideas()
        for text, shows in (("Oda the butcher", True), ("a cleaver", True), ("wolves in the Greywood", True), ("Rook (you)", True), ("HIDDEN", False),
                            ("a box", True), ("false bottom", False),
                            ("waters the guild's meat", False), ("Tobit", False)):
            self.assertIs(text in self.table.mind.asked[0], shows, text)

    def test_somebody_who_comes_in_is_noticed(self):
        self.waits()
        self.goes_on(elsewhere("Tobit went to the hall.", moved(self.tobit, "l1")))
        self.assertIn("has just come in", scene(self.w))
        play(self.w, sure(), kept())
        self.assertNotIn("has just come in", scene(self.w))

    def test_what_they_want_is_never_forgotten_and_news_does_not_pile_up(self):
        for n in range(8):
            self.waits()
            self.goes_on(elsewhere(f"Tobit turned {n} times.", now(self.tobit, f"has turned {n} times"), heard=f"word number {n}"))
        self.assertIn("wants the mill", scene(self.w))
        self.assertEqual([f for f in facts(self.w, "l1") if f.startswith("people")],
                         ["people here say: word number 6", "people here say: word number 7"])
        self.assertNotIn("Tobit turned 6", scene(self.w))

    def test_what_nobody_stopped_comes_about(self):
        self.w.set("m2", run=6)
        self.assertTrue(self.goes_on(elsewhere("The well gave out.", heard="they are fetching water from the river")))
        self.assertIn("The well gave out", facts(self.w, "l2"))
        self.assertIn("people here say: they are fetching water from the river", facts(self.w, "l1"))
        self.assertEqual(names(self.w.matters()), ["wolves in the Greywood"])

    def test_what_comes_about_ends_only_once(self):
        wager = self.w.new("matter", "the wager", at="l2", size=6, run=6, pace=10, then="Tobit pays.").id
        self.w.fact(wager, "the stake is a mule")
        self.goes_on(elsewhere("Tobit paid.", ended=[wager]))                               # and so says the ledger
        self.assertEqual((facts(self.w, "l2").count("the stake is a mule"), facts(self.w, "")), (1, []))

    def test_new_trouble_grows_out_of_people(self):
        self.w.gone("m2")
        self.assertTrue(self.goes_on(trouble("the short weight", "l2", truth="Tobit pays Oda to look away")))
        self.assertIn("wants the mill", self.table.mind.asked[0])
        self.assertEqual(names(self.w.matters()), ["wolves in the Greywood", "the short weight"])

    def test_places_ahead_are_ready_before_you_come(self):
        self.w.set("l1", ways=["l2", self.w.new("place", "the lane", ways=["l1"]).id])
        with patch.object(Random, "choice", lambda self, options: options[0]):
            self.assertTrue(self.goes_on(place()))
        self.assertEqual(names(self.w.at("l3")), ["a pail"])
        self.assertEqual([x["seen"] for x in view(self.w)["ways"]], [False, False])                          # and you still have not been there

    def test_a_place_is_made_to_go_with_what_is_known_of_it(self):
        self.w.set("l1", ways=["l2", self.w.new("place", "the lane", look="as wide as a cart", ways=["l1"]).id])
        self.w.fact("l3", "the cart stands there")
        with patch.object(Random, "choice", lambda self, options: options[0]):
            self.goes_on(place(way="l2"))
        self.assertIn("the lane (l3): as wide as a cart\n   the cart stands there (f5)", self.table.mind.asked[0])
        self.assertEqual((self.w.things["l3"].ways, len(self.w.at("l3"))), (["l1", "l2"], 1))

    def test_what_is_too_much_to_keep_in_mind_is_kept_in_short(self):
        self.w.fact("p1", "owes Rook a pig")
        self.w.fact("p1", "counted the knives", hidden=True)
        for n in range(rules.CROWDED):
            self.w.fact("p1", f"sneezed {n} times")
        for never in (["f10", "f7", "f8", "f6"], ["f10", "f7", "f8", "f8"]):                                  # a secret, or one of them twice
            loose = [f.id for f in self.table_of().elsewhere.loose(self.w.things["p1"])]
            self.assertFalse(could(self.w, shape.fold(self.w, loose), {"these": never, "so": "has a cold"}))
        self.assertTrue(self.goes_on({"these": ["f10", "f7", "f8", "f9"], "so": "has a cold"}))
        self.assertEqual((len(self.w.of("p1")), facts(self.w, "p1")[-1]), (1 + 2 + rules.CROWDED - 4 + 1, "has a cold"))
        self.assertTrue({"waters the guild's meat", "counted the knives", "owes Rook a pig"} < {*facts(self.w, "p1")})
        self.assertIn("has a cold", json.dumps(view(self.w)))
        for n in range(2 * rules.CROWDED):
            self.w.fact("p1", f"rode out {n} times", role="deed")
        rides = [f.id for f in self.table_of().elsewhere.loose(self.w.things["p1"])]
        self.assertTrue(self.goes_on({"these": rides[:4], "so": "rode out a good deal"}))
        self.assertEqual([(f.text, f.role) for f in self.w.of("p1")][-1], ("rode out a good deal", "deed"))    # what nobody saw is still for nobody to know

    def test_what_is_over_is_not_kept_in_short(self):
        self.w.fact("m1", "kept off by a fire")
        for n in range(rules.CROWDED + 1):
            self.w.fact("m1", f"heard {n} times")
        self.table_of().ledger.conclude(self.w.things["m1"])
        self.w.new("matter", "another", at="l1", tough=4, size=6, pace=10)
        self.assertEqual((self.w.of("m1"), "kept off by a fire" in facts(self.w, "l1")), ([], True))              # it is all the place's now
        self.assertTrue(self.goes_on({"these": [f.id for f in self.table_of().elsewhere.loose(self.w.things["l1"])[:4]], "so": "kept off by a fire"}))

    def test_what_you_ended_leaves_its_mark(self):
        self.w.set("m1", worn=4)
        self.w.gone("m1")
        self.w.new("matter", "another", at="l1", tough=4, size=6, pace=10)
        self.assertTrue(self.goes_on(["walks like a wolf", "smells smoke first", "is owed by shepherds"]))
        self.table.grow("smells smoke first")
        self.assertEqual((names(self.w.at(YOU, "trait"))[-1], self.w.you.offers), ("smells smoke first", []))
        self.assertFalse(self.goes_on())


class Beginnings(unittest.TestCase):
    def test_a_world_is_made_round_whoever_sits_down(self):
        w = World()
        who = lambda at: {"pronoun": "he", "look": "plain", "at": at, "wants": "wants to see the other gone", "manner": "short",                    # noqa: E731
                          "secret": "was here before", "tough": "ordinary", "purse": "fair"}
        t = table(w, {"name": "Rook", "pronoun": "they", "look": "slight", "traits": ["quick", "sly", "kind"], "carries": ["a file", "a key", "a loaf"],
                      "wants": "wants to have a home", "loose": "a fire"},
                  {"places": [{"name": n, "look": "old", "fact": "it leans"} for n in ("Ness", "Wick", "Ford")],
                   "people": [{"name": n, **who(at)} for n, at in (("Ann", "1"), ("Bo", "1"), ("Cy", "1"), ("Di", "3"))],
                   "matters": [trouble("the bell", "2"), trouble("the boat", "2")], "now": "Ann is shouting."},
                  opening := "Ann is shouting at you from the top of the stairs, and there is a bell in her arms, and the lamps are lit.",
                  kept(lies("a bell"), gist="Rook was shouted at.", time="day 1, evening"))
        t.begin("I'm Rook.", "seed")
        self.assertEqual((w.here.name, names(w.people()), names(w.others()), w.you.grit), ("Ness", ["Ann", "Bo", "Cy"], ["Di"], rules.GRIT))
        self.assertEqual([(t.name, t.rank) for t in w.at(YOU, "trait")], [("quick", 2), ("sly", 1), ("kind", 1)])
        self.assertEqual(({m.at for m in w.matters()}, w.here.ways, w.turns[0]["passage"]), ({"l2"}, ["l2", "l3"], opening))
        self.assertEqual([word in t.mind.talks[-2][0]["content"] for word in ("TELLING.", "RULING.", "THE LEDGER.")], [True, False, False])
        self.assertEqual((names(w.at("l1", "item")), w.turns[0]["gist"], when(w.minutes)), (["a bell"], "Rook was shouted at.", "day 1, evening"))
        self.assertIn("HIDDEN: wants to see the other gone (f6)", scene(w))
        self.assertNotIn("Ann did it", json.dumps(view(w)))
        di = w.others()[0]
        self.assertTrue(-rules.RESTLESS < di.acted <= 0)                                                    # and she is in the middle of something


class AtTheTable(unittest.TestCase):
    """The game as a page hears it."""
    def sit(self, *script, world=None):
        world = world or guild_house()
        self.game = Game(world, Script(*script, world=world))
        self.heard = self.game.listen()
        return self.stands(self.heard)

    def stands(self, page) -> dict:
        """What a page is told as it comes."""
        return {e["kind"]: e for e in (page.get(timeout=5) for _ in range(page.qsize()))}

    def do(self, what, **asked) -> list[dict]:
        self.game.hear({"what": what, **asked})
        events: list[dict] = []
        while not events or events[-1] != {"kind": "busy", "busy": False}:
            events.append(self.heard.get(timeout=5))
        return events

    def test_the_stakes_come_before_the_dice(self):
        stands = self.sit(risky(tries="You put the edge back on it."), HANDED, kept(over("i1", "f1")))
        self.assertEqual(len(stands["story"]["turns"]), 1)
        *_, stakes, _ = self.do("line", text="I hone it.")
        self.assertEqual([stakes[k] for k in ("line", "tries", "badly", "deadly")],
                         ["I hone it.", "You put the edge back on it.", "It bites.", False])
        self.assertEqual(self.stands(self.game.listen())["stakes"], stakes)
        events = self.do("roll")
        self.assertEqual([e["kind"] for e in events], ["busy", "settled", *["words"] * len(HANDED.split()), "world", "story", "stakes", "busy"])
        self.assertEqual((events[-3]["turns"][-1]["notes"], events[-2]), (["no longer: dull and nicked", "a cleaver: another thing now"], {"kind": "stakes"}))

    def test_they_may_think_better_of_it(self):
        self.sit(risky(), sure(), "You wait, and the rain goes on waiting with you.", kept(), risky())
        self.do("line", text="I bite the dog.")
        waited = self.do("line", text="I wait.")
        self.assertEqual(([t["line"] for t in waited[-3]["turns"]], waited[-2]), (["A tinker's boy.", "I wait."], {"kind": "stakes"}))
        self.do("line", text="I bite the dog.")
        for turns, back in ((2, ["I bite the dog."]), (1, [])):                           # first what has not happened yet, then what has
            events = self.do("back")
            self.assertEqual((len(events[-3]["turns"]), events[-2]), (turns, {"kind": "stakes"}))
            self.assertEqual([e["line"] for e in events if e["kind"] == "yours"], back)   # and they have their words back

    def test_what_they_mean_to_do_waits_while_they_look_about(self):
        self.sit(risky(helps=[why("f1")]), ["a", "b", "c"], risky(badly="It bites harder."))
        self.do("line", text="I bite the dog.")
        self.assertEqual(self.do("ideas")[-2]["line"], "I bite the dog.")
        *_, stakes, _ = self.do("strike", id="f1", text="dull and nicked")                # what spoke for it never was: it is ruled on again
        self.assertEqual((stakes["line"], stakes["badly"]), ("I bite the dog.", "It bites harder."))

    def test_the_last_turn_is_theirs_to_roll_again_when_it_rested_on_something_struck_out(self):
        self.sit(risky(helps=[why("f1")]), HANDED, kept(), risky(), risky(badly="It bites harder."))
        self.do("line", text="I bite the dog.")
        self.do("roll")
        self.do("line", text="I run.")
        self.game.table.mind.lines.insert(0, risky())
        self.do("strike", id="f1", text="dull and nicked")
        events = self.do("again")
        self.assertEqual((events[-2]["line"], events[-2]["badly"], len(events[-3]["turns"])), ("I bite the dog.", "It bites harder.", 1))
        self.assertEqual([e["line"] for e in events if e["kind"] == "yours"], ["I run."])                    # one thing at a time

    def test_nothing_moves_while_they_read(self):
        w = guild_house()
        w.set("l1", ways=["l2", w.new("place", "the lane", ways=["l1"]).id])
        with patch.object(Random, "choice", lambda self, options: options[0]):
            self.sit(place(), world=w)
            while self.game.idle or not w.things["l3"].seen:
                threading.Event().wait(.01)
        self.assertEqual([self.heard.get()["kind"] for _ in range(self.heard.qsize())], [])

    def test_a_page_that_comes_late_has_all_that_was_told(self):
        self.sit(sure(), HANDED, kept())
        ask, pages = self.game.table.mind.ask, []

        def looking(talk, *more, **asked):
            pages.append(self.stands(self.game.listen()))                                 # each time the model is asked for a form
            return ask(talk, *more, **asked)

        with patch.object(self.game.table.mind, "ask", looking):
            self.do("line", text="I wait.")
        late = pages[-1]
        self.assertEqual((late["settled"]["line"], late["words"]["text"], late["busy"]["busy"]), ("I wait.", HANDED, True))
        self.assertNotIn("words", self.stands(self.game.listen()))

    def test_whoever_looked_away_misses_nothing(self):
        self.sit(["I run.", "I hide.", "I sing."], risky(), risky(), risky())
        self.do("ideas")
        self.assertEqual(self.stands(self.game.listen())["ideas"]["ideas"], ["I run.", "I hide.", "I sing."])
        self.do("line", text="I hone it.")
        self.assertNotIn("ideas", self.stands(self.game.listen()))
        with patch("traceback.print_exc"):
            self.game.table.mind.lines = []                                                                  # and the model goes away
            self.do("line", text="I run.")
        late = self.stands(self.game.listen())
        self.assertEqual((late["yours"]["line"], "nothing has changed" in late["lost"]["why"]), ("I run.", True))
        self.do("back")
        self.assertTrue({"yours", "lost"}.isdisjoint(self.stands(self.game.listen())))

    def test_when_the_model_goes_away_it_says_so_and_nothing_has_changed(self):
        self.sit(sure(), "She hands you")
        with patch("traceback.print_exc"):
            events = self.do("line", text="I hone it.")
        lost = next(e for e in events if e["kind"] == "lost")
        self.assertEqual(lost["why"], "The table lost its thread, and nothing has changed: the window it was started from says more.")
        self.assertEqual(([e["line"] for e in events if e["kind"] == "yours"], len(events[-3]["turns"])), (["I hone it."], 1))

    def test_it_says_when_another_is_at_that_table(self):
        self.sit()
        with ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler) as other, self.assertRaisesRegex(SystemExit, "already"):
            serve(self.game, other.server_address[1])

    def test_a_story_begins_once(self):
        self.sit()
        self.assertEqual(len(self.do("begin", text="I'm somebody else.")[-3]["turns"]), 1)

    def test_it_plays_in_a_terminal(self):
        lines = iter(["I hone the cleaver.", "push", "undo"])
        w = guild_house()
        game = Game(w, Script(risky(), HANDED, kept(over("i1", "f1")), world=w))
        with redirect_stdout(StringIO()) as page, patch("builtins.input", lambda _: next(lines)), self.assertRaises(StopIteration):
            text_game(game)
        in_order = (r"It begins\.", r"If it goes badly: It bites\.", r"4 dice: \+1 trying", r"\[\d \d \d \d \d\]", HANDED,
                    "no longer: dull and nicked", r"It begins\.")
        self.assertRegex(page.getvalue(), "(?s)" + ".*".join(in_order))


class Numbers(unittest.TestCase):
    def test_dice(self):
        class Loaded(Random):
            def randint(self, a, b):
                return faces.pop(0)

        def grade(pool, *fall):
            faces[:] = fall
            return rules.roll(Loaded(), pool).grade

        faces = []
        self.assertEqual([grade(1, 3), grade(2, 2, 4), grade(3, 6, 1, 2), grade(3, 6, 1, 6)], ["badly", "at a cost", "well", "better than well"])
        self.assertEqual([grade(0, 6, 2), grade(0, 6, 6)], ["badly", "well"])              # nothing left to roll: two dice, the worse one
        faces[:] = [5, 2]
        self.assertEqual(rules.roll(Loaded(), 0).dice, (2, 5))                             # and the one that counts is shown first
        self.assertEqual((rules.pool(0, 0, 3), rules.pool(2, 1, 0)), (0, 4))               # so pushing yourself always buys a die

    def test_the_odds_are_what_the_dice_do(self):
        rng = Random(1)
        for pool in (0, 1, 3):
            grades = [rules.roll(rng, pool).grade for _ in range(20000)]
            for grade, share in rules.odds(pool).items():
                self.assertAlmostEqual(sum(g.endswith(grade) for g in grades) / len(grades), share, delta=.02)

    def test_failing_teaches(self):
        rank, marks = 1, 0
        for _ in range(3):
            rank, marks = rules.lesson(rank, marks)
        self.assertEqual((rank, marks), (2, 0))


class Waking(unittest.TestCase):
    def test_the_models_files_are_found_from_a_worktree(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ):
            os.environ.pop("MERAVIA_RUNTIME", None)
            game, tree = Path(d, "game"), Path(d, "tree")
            for file in ("runtime/cpu/llama-server", "runtime/cuda/llama-server", "models/gemma4-12b-draft-1.gguf", "models/gemma4-12b-2.gguf"):
                (game / file).parent.mkdir(parents=True, exist_ok=True)
                (game / file).touch()
            tree.mkdir()
            (tree / ".git").write_text(f"gitdir: {game}/.git/worktrees/tree\n")
            with patch.object(mind, "ROOT", tree):
                self.assertEqual(mind._first("runtime", "llama-server"), game / "runtime/cuda/llama-server")
                self.assertEqual(mind._first("models", "gemma4-12b-*.gguf"), game / "models/gemma4-12b-2.gguf")
                with self.assertRaisesRegex(SystemExit, "Run play.bat once"):
                    mind._first("models", "another.gguf")


    def test_what_is_not_wanted_any_more_is_broken_off_while_the_server_still_reads(self):
        reading, done = threading.Event(), threading.Event()

        class Slow(BaseHTTPRequestHandler):
            def do_GET(self):
                self.say({"total_slots": 2})

            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                if self.path == "/tokenize":
                    return self.say({"tokens": []})
                reading.set()
                done.wait(20)                                                                 # and not a word yet

            def say(self, answer):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(answer).encode())

            def log_message(self, *_):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Slow)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            asked = mind.Mind(f"http://127.0.0.1:{server.server_port}")
            self.assertTrue(asked.awake())
            asked.break_off()                                                                 # with nobody asking, that is nothing
            asked.stop.clear()
            threading.Thread(target=lambda: reading.wait(5) and asked.break_off(), daemon=True).start()
            began = time.monotonic()
            with self.assertRaises(mind.Stopped):
                asked.ask([said("user", "Go on.")], shape.THREE, aside=True)
            self.assertLess(time.monotonic() - began, 5)
        finally:
            done.set()
            server.shutdown()
            server.server_close()
        asked.stop.clear()
        self.assertFalse(asked.awake())


class Pages(unittest.TestCase):
    def test_when_every_name_has_been_somebodys_they_have_two(self):
        tongue = Names.tongues()[0]
        every = Names(tongue, ()).people
        first, second = Names(tongue, [*every[1:], f"{every[0]} the smith"]).deal(Random(1), "people", 1).split()
        self.assertTrue(first != second and {first, second} <= {*every})

    def test_old_turns_are_told_in_a_line_and_people_remember(self):
        w = guild_house()
        for n in range(20):
            play(w, sure(), f"Passage {n}, in which nothing much comes about.", kept(gist=f"Gist {n}."))
        talk = story(w, "Table.")
        for there in ("A tinker's boy.", "Gist 3."):
            self.assertIn(there, talk[0]["content"])
        self.assertNotIn("Passage 3,", json.dumps(talk))
        self.assertIn("Passage 19,", talk[-1]["content"])
        self.assertIn("remembers", scene(w))

    def test_a_long_story_stays_within_the_models_room(self):
        w, most = guild_house(), 0
        for n in range(60):
            said_it, mark = (now(of, f"{what}, the {n}th") for of, what in (("p1", "said a thing of some length"), ("l1", "has a new mark on it")))
            guests = [somebody(f"Guest{n}")] if n % 5 == 0 else []
            t = play(w, sure(takes="an hour"), f"You talk to Oda and Guest{n}. " * 120,
                     kept(said_it, mark, new=guests, gist=f"They talked of a good many things, {n}."))
            while crowded := next((x for x in w.things.values() if len(t.elsewhere.loose(x)) > rules.CROWDED), None):
                t.mind.lines = [{"these": [f.id for f in t.elsewhere.loose(crowded)[:4]], "so": f"has said things of some length before the {n}th"}]
                t.elsewhere.folds(crowded)
            most = max(most, sum(len(x["content"]) for x in t.asked("I do it.")))
        self.assertLess(most / 3.5, 13000)                           # letters to a token, and what is left of 16,384 is for the answers

    def test_a_place_can_be_as_crowded_as_it_likes(self):
        """The recordings of the main game: in a story that stays somewhere, somebody new comes every eighth turn, and seldom goes."""
        w, most = guild_house(), []
        for n in range(80):
            w.fact(w.new("person", f"Bet{n}", at="l1", look="a broad man, sawdust in his beard", tough=1).id, "wants his boat back", True, "want")
            w.new("item", f"a stool{n}", at="l1", look="broken")
            w.set("l1", ways=[*w.here.ways, w.new("place", f"the lane{n}", ways=["l1"]).id])
            asked = table(w).asked("I look for Bet3, and for the stool3.")[-1]["content"]
            most.append(len(asked) + len(shape.kept(w, shape.codes(w, w.here), "They all talk at once.")))
        self.assertLess(max(most), 1.1 * most[20])
        for name in ("Bet3 (", "a stool3 (", "Bet79 (", "the lane79 ("):                                   # whoever they speak of, and the last who came
            self.assertIn(name, asked)
        self.assertEqual(len(w.people()), 81)
        play(w, sure(), "Bet5 falls off his stool, and everybody in the hall roars.", kept(now("p7", "has broken his neck, nearly")))
        self.assertEqual(facts(w, "p7"), ["wants his boat back", "has broken his neck, nearly"])            # and whoever a passage speaks of
        play(w, sure(to="l2"), "You go up to the mill, out of the noise.", kept(), line="I go to the mill.")
        t = play(w, sure(to="l1"), "You push the door open, and nobody looks round.", kept(), line="I go back to the guild house, for Bet4.")
        self.assertIn("Bet4 (", t.mind.asked[1])                                                            # and whoever they came for is there

    def test_a_pack_can_be_as_full_as_it_likes(self):
        w = guild_house()
        for n in range(90):
            w.fact(w.new("item", f"a button{n}", at=YOU, look="horn, with a chip out of it").id, "came off somebody's coat, one night, on the river")
        asked, throws = scene(w, "I throw button3 at her."), shape.ruling(w, "I throw button3 at her.")
        self.assertIn("a button3 (i5)", asked)
        self.assertIn("has 78 more things, of which nobody has spoken lately", asked)
        self.assertEqual((asked.count("came off somebody's coat"), throws.count("(i5)") > 0, throws.count("(i9)")), (12, True, 0))

    def test_the_hours(self):
        self.assertEqual((when(0), when(12 * 60), when(24 * 60)), ("day 1, morning", "day 1, night", "day 2, morning"))

    def test_no_dash_can_be_written(self):
        for dash in ("so \u2013 no", "so\u2014no", "so - no", "so -- no", "so\u2212no", "so- no"):
            self.assertFalse(accepts(shape.PROSE, dash), dash)
            self.assertFalse(accepts(shape.grammar(shape.text()), f'"{dash}"'), dash)
        self.assertTrue(accepts(shape.PROSE, "A well-kept thing, and somebody has kept it well."))

    def test_a_name_cannot_break_the_next_shape(self):
        for name, may in (("a sign, [open]", True), ("a sign, ⟨open⟩", False)):
            self.assertIs(accepts(shape.grammar(shape.text(80)), shape.word(name)), may)

    def test_a_passage_is_a_sentence_at_the_least(self):
        for label in ("RULING.", "RULING. {", "```"):                                       # an opening the 12B once gave
            self.assertFalse(accepts(shape.PROSE, label), label)
        self.assertTrue(accepts(shape.PROSE, f'{HANDED} {{"gist": "It is done."'))                      # and the ledger that follows ends it


@unittest.skipUnless(os.environ.get("FIRESIDE_URL"), "FIRESIDE_URL names no server")
class Server(unittest.TestCase):
    def test_it_takes_every_shape(self):
        w, server = guild_house(), mind.Mind(os.environ["FIRESIDE_URL"])
        for wanted in (shape.ruling(w), shape.kept(w, shape.codes(w, w.here), "She hands you the cleaver."), shape.meanwhile(w, w.things["l2"]),
                       shape.place(w, 0, []), shape.place(w, 2, ["l1"]), shape.trouble(shape.one(w, "l1")), shape.HERO, shape.beginning(), shape.THREE):
            first = next(server._say([said("user", "Go on.")], shape.grammar(wanted), shape.DASHES, {}))
            self.assertIn(first.strip()[:1], ("{", "["))


if __name__ == "__main__":
    unittest.main()
