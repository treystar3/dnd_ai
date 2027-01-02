"""(f1237) The answer door: a question that stands with its printed answers is answered in the player's own words. Three questions stand
at it (data/rules/questions.yaml door): the watch's, the new rolls of a reforged piece, and whether to press the Executioner. A word in
the line used to decide: "pay?" paid the fine, "no time for this" went to jail, and a third line nobody understood kept the old rolls
for good. Held here, each through the game's own line (WorldScene.play) unless it says otherwise, and read from the save:
 1. each option of each menu by its number, its printed words with and without the cost, and its code alone, and what the engine did;
 2. "pay?", "1?" and a number past the list press nothing;
 3. each answer the model reads: for good, it is held and the sure line asked; then a yes, a no, another number, a yes in other words,
    and another answer altogether;
 4. a typed 1 while a bribe waits for a yes pays the fine;
 5. a condition; an answer that is none of them, once, twice and three times at the watch, and ten times at the rolls;
 6. a pick that fails and one outside the list change nothing; 7. a save closed on the question, and on a waiting yes;
 8. a fight with the question open; 9. the Executioner, and nothing asked over a question that stands; 10. the pick asked outside the
    line's operation; 11. two characters;
12. the purse that cannot pay, one that changed since it was asked, and above the law; 13. the request word for word, and a recorded line
    played again;
14. the data broken each way the startup check names; 15. the model's reading switched off.
Run: python tools/sim/answer_door_1237_test.py"""
import copy
import json
import re
import shutil
import subprocess
import sys
import traceback
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
shown = simlib.quiet_console()
import config
from ui import console
for quiet in ("status_block", "combat_state", "combat_panel"):
    console.put(quiet, lambda *a, **k: None)
from core.models import ItemProperty
from engine import asked as asked_mod
from engine import checks, clock, forge, items, law, loot, money, questions
from llm.backend import Failure, Reply
from llm.contracts import ActionIntent as A
from npc.models import NPC
import random

LOGS = simlib.saves_path("answer_door_1237_logs")
LOGS.mkdir(parents=True, exist_ok=True)
config.TURN_LOG_PATH, config.CRASH_LOG_PATH = str(LOGS / "turns.jsonl"), str(LOGS / "crash.log")
config.LOG_PATH = str(LOGS / "calls.jsonl")
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def case(name, fn):
    """One part of the test; a part that cannot run is a failure of its own, and the rest still run."""
    try:
        fn()
    except Exception as e:
        check(f"{name}: runs", False, "".join(traceback.format_exception(e)[-3:])[-900:])


# ---- the model's side: the picks to come, and what each was asked
PICKS, PICKED = [], []


def chat(**k):
    if k["format"].get("title") != "Pick":
        return stub.chat(**k)
    PICKED.append({"system": k["messages"][0]["content"], "user": k["messages"][-1]["content"], "pick": k.get("pick"), "n": len(k["messages"])})
    got = PICKS.pop(0) if PICKS else "nothing was to be asked"
    if isinstance(got, Exception):
        raise got
    return Reply(text=got)


simlib.stand_in(chat=chat)
READ = []


def reader(text, hint=""):
    READ.append(text)
    return [A(kind="look", summary="look around")]


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(one) for one in p.read_text(encoding="utf-8").splitlines() if one.strip()] if p.exists() else []


class Table:
    """A campaign with a guard the character knows by name, and one line played at a time."""

    def __init__(self, name, seed=5):
        self.g = simlib.campaign(name, cls="warrior", seed=seed, minutes=600, location="parth")
        self.take(self.g.scene)
        self.ws.enter("parth")
        self.guard = NPC(id="tam", name="Tam Reed", people="human", role="guard", location="parth", traits=[])
        simlib.view(self.guard).name_known = True
        self.store.save_npc(self.guard)
        simlib.notes_seen(self.ws)

    def take(self, scene):
        self.ws, self.store = scene, self.g.store
        scene.interpret = reader
        return scene

    @property
    def me(self):
        return self.ws.player_of(self.ws.acting)

    def row(self):
        return self.store.load_question(self.ws.acting) or {}

    def door(self):
        return (self.row().get("data") or {}).get("door") or {}

    def state(self):
        c = self.me.character
        return {"coins": c.coins, "minutes": self.ws.minutes, "heat": self.ws.heat_here(), "fight": self.ws.combat is not None,
                "rolls": [(p.modifies, p.magnitude) for i in c.inventory if i.uid == "blade" for p in i.properties],
                "reforged": any(i.reforged for i in c.inventory if i.uid == "blade")}

    def stopped(self, arrested=False, coins=100000, heat=45):
        """The watch's question, newly asked of a character wanted for `heat`, with `coins` in the purse."""
        ws = self.ws
        ws.combat = None
        self.store.save_combat(None)
        while self.store.load_question(ws.acting):
            self.store.clear_question(ws.acting)
        self.me.character.coins = coins
        self.me.heat.clear()
        self.me.confronted.clear()
        self.guard.looks_away_until = -1
        law.set_heat(self.me, "parth", heat, clock.day(ws.minutes))
        ws.present = [self.guard]
        self.store.save_npc(self.guard)
        self.store.save_player(self.me, ws.acting)
        shown.clear()
        with simlib.acts(ws):
            (ws.arrest if arrested else ws.law_confront)(self.guard, "parth")
        return self.state()

    def rolled(self):
        """A piece with a roll kept and the rest rolled anew to something else: the question of the new rolls, through the line that
        names the roll kept."""
        for _ in range(20):
            was = self.reforging()
            if [(p["modifies"], p["magnitude"]) for p in self.row()["data"]["fresh"]] != was["rolls"]:
                break
        return was

    def reforging(self):
        ws = self.ws
        while self.store.load_question(ws.acting):
            self.store.clear_question(ws.acting)
        blade = items.make("longsword", "rare", 20, rng=random.Random(4))
        loot.roll_gear(blade, random.Random(9))
        blade.uid = "blade"
        c = self.me.character
        c.inventory[:] = [i for i in c.inventory if i.uid != "blade"] + [blade]
        self.store.save_player(self.me, ws.acting)
        assert forge.reforge_problem(blade) is None
        with simlib.acts(ws):
            ws.ask_next("reforge_keep", "Which roll do you keep?", item="blade", ability="", tries=0)
        self.play("1")
        return self.state()

    def met(self):
        """The Bound Executioner's question."""
        ws = self.ws
        ws.combat = None
        self.store.save_combat(None)
        while self.store.load_question(ws.acting):
            self.store.clear_question(ws.acting)
        self.me.heat.clear()
        self.me.confronted.clear()
        self.me.orenna.update(stage="", executioner=False, trails_done=[])
        ws.present = [self.guard]
        self.store.save_player(self.me, ws.acting)
        shown.clear()
        with simlib.acts(ws):
            ws.orenna_executioner()
        return self.state()

    def play(self, line, *picks):
        """One line played as the game plays it, the model's picks for it given. Returns the line's rows in the turn log."""
        PICKS[:], n = list(picks), len(rows())
        PICKED.clear()
        READ.clear()
        shown.clear()
        self.ws.play(line)
        return rows()[n:]


def notes():
    return [t for k, t in shown if k in ("note", "ledger")]


def page():
    return [t for _, t in shown]


def door_of(got):
    return next((r["door"] for r in got if r.get("door")), {})


def by(got):
    return [r["handled_by"] for r in got if r.get("handled_by")]


checks.roll = lambda odds, rng=None, c=None: ("success", 50)           # the guard is talked round, the bribe is taken
DAY = 1440
FINE = law.fine(45)
SAID_FINE = money.words(FINE)
JAIL = round(FINE * law.H["jail_fine_share"])
CONFRONTED = [f"The watch wants {SAID_FINE}.", f"  1. Pay the fine ({SAID_FINE})", f"  2. Talk your way out (if it fails, {SAID_FINE} or arrest)",
              f"  3. Offer a bribe ({SAID_FINE} if they take it, arrest if they don't)", "  4. Run (and be wanted for more)"]
ARRESTED = ["You're under arrest.", f"  1. Pay the fine ({SAID_FINE})", f"  2. Serve time in jail (2 days, and {money.words(JAIL)})",
            f"  3. Offer a bribe ({SAID_FINE}, if they take it)", "  4. Run (and be wanted for more)"]
PRESS = ["Will you press him, and see if he will be taken?", "  1. Press him (it will come to a fight)", "  2. Leave him be"]
MORE = " Say yes, or pick another number."
SURE = {"pay": f"You pay Tam Reed the fine, {SAID_FINE}?" + MORE, "talk": f"You try to talk Tam Reed round? If it fails, it's {SAID_FINE} or arrest." + MORE,
        "bribe": f"You offer Tam Reed a bribe of {SAID_FINE}?" + MORE, "jail": f"You go to jail: 2 days, and {money.words(JAIL)}?" + MORE,
        "new": "You take the new rolls? The old ones are gone for good." + MORE, "old": "You keep the old rolls? The new ones are gone for good." + MORE,
        "press": "You press him? It will come to a fight." + MORE}
ONE_OF, WAITS = "It has to be one of these as it stands.", "The guard waits for a straight answer."
HE_WAITS = "He waits for your answer."
LEAVES = "He rises, bows his head to the dead, and walks out. He does not look back."
WARNS = "You may try. I would rather you did not."


def did(t, code, was):
    """What the engine did for this answer of the watch's, and only that."""
    now = t.state()
    spent, took, hotter = was["coins"] - now["coins"], now["minutes"] - was["minutes"], now["heat"] - was["heat"]
    return {"pay": spent == FINE and took < DAY and now["heat"] == law.H["after_paid"],
            "talk": spent == 0 and took < DAY and hotter == -law.H["talk_relief"]["success"],
            "bribe": spent == FINE and took < DAY and hotter == -law.H["bribe_relief"] and t.ws.present[0].looks_away_until > t.ws.minutes,
            "run": spent == 0 and took < DAY and hotter > 0,
            "jail": spent == JAIL and took >= 2 * DAY}[code]


def forms(lines, codes):
    """Every way to press each option of a menu: (its code, the words typed)."""
    for i, code in enumerate(codes, 1):
        whole = re.sub(r"^\s*\d+\.\s", "", lines[i])
        for said in dict.fromkeys((str(i), f"{i}.", re.sub(r" \(.*\)$", "", whole), whole.upper(), code)):
            yield code, said


t = Table("answer_door_1237")
ws = t.ws


def rolls():
    """The question of the rolls that stands, as it is to be printed: each answer with what it is."""
    item = next(i for i in t.me.character.inventory if i.uid == "blade")
    new = [ItemProperty(**p) for p in t.row()["data"]["fresh"]]
    said = [", ".join(forge.prop_text(item, p) for p in props) for props in (new, item.properties)]
    return ["Take the new rolls, or keep the old ones? Either way it can't be reforged again.", f"  1. Take the new rolls ({said[0]})", f"  2. Keep the old ones ({said[1]})"]


# ---------- 1. and 2. pressed, and what is not
def pressed_watch():
    for arrested, lines, codes in ((False, CONFRONTED, ("pay", "talk", "bribe", "run")), (True, ARRESTED, ("pay", "jail", "bribe", "run"))):
        where = "arrested" if arrested else "confronted"
        t.stopped(arrested)
        check(f"(1) the watch's answers are printed under its question, numbered, each a line of its own ({where})", notes() == lines, notes())
        for code, said in forms(lines, codes):
            was = t.stopped(arrested)
            got = t.play(said)
            check(f"(1) {where}: {said!r} is {code}, with no model asked", did(t, code, was) and not PICKED and not t.row() and by(got) == ["answer:law"],
                  (was, t.state(), PICKED, t.row(), by(got), notes()))
            check(f"(1) ...and the turn log says it was pressed ({where}, {said!r})", door_of(got).get("by") == "pressed"
                  and door_of(got).get("code") == code and not door_of(got).get("picks"), door_of(got))


def pressed_rolls():
    was = t.rolled()
    check("(1) the rolls' question: its two answers numbered, each with the rolls it means", notes() == rolls() and "+" in notes()[1] and "+" in notes()[2]
          and notes()[1].partition("(")[2] != notes()[2].partition("(")[2], notes())
    fresh = [(p["modifies"], p["magnitude"]) for p in t.row()["data"]["fresh"]]
    check("(the case can tell: the new rolls differ from the old)", fresh != was["rolls"], (fresh, was))
    for n in range(len(list(forms(rolls(), ("new", "old"))))):
        was = t.rolled()
        code, said = list(forms(rolls(), ("new", "old")))[n]
        fresh = [(p["modifies"], p["magnitude"]) for p in t.row()["data"]["fresh"]]
        got = t.play(said)
        now = t.state()
        check(f"(1) the rolls: {said!r} is {code}, with no model asked", now["reforged"] and now["rolls"] == (fresh if code == "new" else was["rolls"])
              and not PICKED and not t.row() and by(got) == ["answer:reforge_take"], (now, PICKED, t.row(), by(got)))


def pressed_press():
    t.met()
    check("(1) the Executioner's question: the line of his own, no (y/n), and its two answers", notes()[-3:] == PRESS, notes())
    for code, said in [*forms(PRESS, ("press", "leave")), ("leave", "no"), ("leave", "No, thanks.")]:
        t.met()
        got = t.play(said)
        now, lines = t.state(), page()
        check(f"(1) the Executioner: {said!r} is {code}, with no model asked, and spends the line", not PICKED and not READ and not t.row()
              and by(got) == ["answer:executioner"] and (now["fight"] and WARNS in lines if code == "press" else not now["fight"] and LEAVES in lines),
              (now, PICKED, READ, t.row(), by(got), lines[:4]))


def plain_yes():
    for said in ("yes", "Yes, please.", "ok", "go on"):
        t.met()
        t.play(said)
        check(f"(1) the Executioner: {said!r} begins no fight; it is said back and waits for a yes, with no model asked", not t.state()["fight"] and not PICKED
              and notes() == [SURE["press"]] and t.door()["meant"]["code"] == "press", (t.state(), notes(), PICKED))
    t.play("yes")
    check("(1) ...which begins it", t.state()["fight"] and WARNS in page(), (t.state(), page()))


def not_pressed():
    for said in ("pay?", "1?", "Pay the fine?", "run?", "pay\uff1f", "-1", "1 silver", "+1", "$1"):
        was = t.stopped()
        t.play(said, "none")
        check(f"(2) {said!r} presses nothing", t.state() == was and t.row().get("kind") == "law", (was, t.state(), t.row()))
        check(f"(2) ...the model is asked what it means ({said!r})", len(PICKED) == 1, PICKED)
    for said in ("5", "0", "12"):
        was = t.stopped()
        t.play(said)
        check(f"(2) {said!r}, past the list, presses nothing and the question is printed again", t.state() == was and notes() == CONFRONTED and not PICKED
              and t.row().get("kind") == "law", (t.state(), notes(), PICKED))
    t.rolled()
    was = t.state()
    for said in ("new?", "new\uff1f"):
        t.play(said, "none")
        check(f"(2) {said!r} takes no rolls", t.state() == was and t.row().get("kind") == "reforge_take" and len(PICKED) == 1, (was, t.state()))
    for said in ("\uff11", "1)", " 1 . ", "1. pay the fine", "1. " + CONFRONTED[1][5:], "PAY THE FINE!"):
        was = t.stopped()
        t.play(said)
        check(f"(2) {said!r} is the first answer, a phone's figure and the row copied whole among them", did(t, "pay", was) and not PICKED, (t.state(), PICKED))
    for said in ("OK, Tam, you pay the fine.", "yes, you pay", "yes\uff1f"):
        was = t.stopped()
        t.play("here, take what I owe you", "1")
        t.play(said, "2", "none")
        check(f"(2) {said!r} is no plain yes to paying: the model is asked, and nothing is paid", t.state() == was and len(PICKED) == 2, (was, t.state(), PICKED))
    for said in ("yes, if he will be taken", "yes, and see to the dead", "no, tell me his name first", "Yes, I press him.", "yes\uff1f"):
        t.met()
        t.play(said, "if")
        check(f"(2) {said!r} is no plain yes or no: the model is asked", len(PICKED) == 1 and not t.state()["fight"] and LEAVES not in page()
              and t.row().get("kind") == "executioner", (PICKED, t.state(), page()))
    t.met()
    t.play("yes?", "none")
    check("(2) 'yes?' presses nobody", not t.state()["fight"] and t.row().get("kind") == "executioner", (t.state(), t.row()))


case("(1) pressed at the watch", pressed_watch)
case("(1) pressed at the rolls", pressed_rolls)
case("(1) pressed at the Executioner", pressed_press)
case("(1) a plain yes to him", plain_yes)
case("(2) not pressed", not_pressed)


# ---------- 3. and 4. read: held, asked for sure, and every way on from there
WATCH_READ = (("pay", "here, take what I owe you", False, "1"), ("talk", "come now, officer, we can surely be reasonable about this", False, "2"),
              ("bribe", "maybe this purse finds its way into your pocket", False, "3"), ("jail", "I suppose I'll sit in your cell", True, "2"))


def read_watch():
    for code, line, arrested, n in WATCH_READ:
        was = t.stopped(arrested)
        got = t.play(line, n)
        check(f"(3) {code}, read: held, nothing spent, the sure line shown alone", t.state() == was and notes() == [SURE[code]] and t.row().get("kind") == "law"
              and t.door().get("meant") == {"code": code, "words": line} and t.door().get("tries") == 0, (was, t.state(), notes(), t.door()))
        check(f"(3) ...asked once, and the log says so ({code})", len(PICKED) == 1 and by(got) == ["answer:law"] and door_of(got).get("picks"),
              (PICKED, by(got), door_of(got)))
        was = t.state()
        got = t.play("yes")
        check(f"(3) ...then a plain yes does it, with no model asked ({code})", did(t, code, was) and not PICKED and not t.row()
              and door_of(got).get("by") == "yes" and door_of(got).get("code") == code, (was, t.state(), PICKED, t.row(), door_of(got)))
        for said in ("no", "No, thanks."):
            was = t.stopped(arrested)
            t.play(line, n)
            t.play(said)
            check(f"(3) ...{said!r} takes it back and the question is printed again ({code})", t.state() == was and not PICKED and t.door().get("meant", 0) is None
                  and notes() == (ARRESTED if arrested else CONFRONTED), (t.state(), t.door(), notes(), PICKED))
        was = t.stopped(arrested)
        t.play(line, n)
        t.play("go on then, get it over with", "1")
        check(f"(3) ...a yes in other words, read as one, does it ({code})", did(t, code, was) and len(PICKED) == 1 and not t.row(), (t.state(), PICKED, t.row()))
        was = t.stopped(arrested)
        t.play(line, n)
        t.play("4")
        check(f"(3) ...another number does that one instead ({code})", did(t, "run", was) and not PICKED and not t.row(), (was, t.state(), PICKED))
    was = t.stopped()
    t.play("maybe this purse finds its way into your pocket", "3")
    t.play("how about i pay the fine instead", "2", "1")
    check("(3) a bribe waiting, then 'how about i pay the fine instead': a payment proposed, nothing spent", t.state() == was and len(PICKED) == 2
          and notes() == [SURE["pay"]] and t.door().get("meant") == {"code": "pay", "words": "how about i pay the fine instead"},
          (t.state(), PICKED, notes(), t.door()))
    t.play("yes")
    check("(3) ...and its yes pays the fine", did(t, "pay", was), (was, t.state()))
    was = t.stopped()
    t.play("here, take what I owe you", "1")
    t.play("yes?", "none", "none")
    check("(3) 'yes?' is no yes: nothing is paid, and the question is back", t.state() == was and t.row().get("kind") == "law" and len(PICKED) == 2, (t.state(), PICKED))
    was = t.stopped()
    got = t.play("catch me if you can!", "4")
    check("(3) running is not for good: read, it is done at once", did(t, "run", was) and not t.row() and door_of(got).get("by") == "read"
          and door_of(got).get("code") == "run", (was, t.state(), t.row(), door_of(got)))


def read_others():
    for code, line, n in (("new", "out with the worn edge, in with the fresh one", "1"), ("old", "I liked it better before", "2")):
        was = t.rolled()
        fresh = [(p["modifies"], p["magnitude"]) for p in t.row()["data"]["fresh"]]
        t.play(line, n)
        check(f"(3) the rolls, read as {code}: held, the piece as it was, the sure line shown", t.state() == was and notes() == [SURE[code]]
              and t.door().get("meant") == {"code": code, "words": line}, (t.state(), notes(), t.door()))
        t.play("yes")
        check(f"(3) ...then yes: {code}", t.state()["reforged"] and t.state()["rolls"] == (fresh if code == "new" else was["rolls"]) and not t.row(), t.state())
        was = t.rolled()
        t.play(line, n)
        t.play("no")
        check(f"(3) ...or no: nothing is done, asked again ({code})", t.state() == was and notes() == rolls() and t.door().get("meant", 0) is None, (t.state(), notes()))
    t.met()
    t.play("I seize him by the collar", "1")
    check("(3) the Executioner, read as pressed: held, no fight yet", not t.state()["fight"] and notes() == [SURE["press"]] and not READ
          and t.door().get("meant") == {"code": "press", "words": "I seize him by the collar"}, (t.state(), notes(), t.door(), READ))
    t.play("yes")
    check("(3) ...then yes: the fight begins", t.state()["fight"] and WARNS in page() and not t.row(), (t.state(), page()[:3], t.row()))
    t.met()
    t.play("I seize him by the collar", "1")
    t.play("no")
    check("(3) ...or no: he is asked about again, and nothing is pressed or left", not t.state()["fight"] and notes() == PRESS and LEAVES not in page()
          and t.door().get("meant", 0) is None and not READ, (t.state(), notes(), t.door()))


def one_pays():
    was = t.stopped()
    t.play("maybe this purse finds its way into your pocket", "3")
    got = t.play("1")
    check("(4) a typed 1 while a bribe waits for a yes pays the fine", did(t, "pay", was) and not PICKED and door_of(got).get("code") == "pay", (was, t.state(), door_of(got)))


case("(3) read at the watch", read_watch)
case("(3) read at the other two", read_others)
case("(4) a number over a waiting yes", one_pays)


# ---------- 5. conditions, and what is none of them
def neither():
    was = t.stopped()
    t.play("I'll pay, if you let my friend go first", "if")
    check("(5) a condition: said in a line, the question printed again, nothing done", t.state() == was and notes() == [ONE_OF, *CONFRONTED]
          and t.door().get("meant", 0) is None, (t.state(), notes()))
    was = t.stopped()
    for n in (1, 2):
        got = t.play("nice weather for it", "none")
        check(f"(5) none of them, {n} of 3: the guard waits, asked again", t.state() == was and notes() == [WAITS, *CONFRONTED] and t.door().get("tries") == n
              and door_of(got).get("did") == "no answer", (t.state(), notes(), t.door(), door_of(got)))
    got = t.play("have you eaten?", "none")
    check("(5) ...the third in a row is running", did(t, "run", was) and not t.row() and by(got) == ["answer:law"] and door_of(got).get("code") == "run",
          (was, t.state(), t.row(), door_of(got)))
    was = t.stopped()
    for pick in ("none", "if", "none", "none"):
        t.play("hm", pick)
    check("(5) none, a condition, none, none is not running", t.state() == was and t.row().get("kind") == "law" and t.door().get("tries") == 2, (t.state(), t.door()))
    was = t.stopped()
    for line, picks in (("hm", ["none"]), ("hm", ["none"]), ("99", []), ("hm", ["none"])):
        t.play(line, *picks)
    check("(5) ...nor with a number past the list between them", t.state() == was and t.door().get("tries") == 1, (t.state(), t.door()))
    t.stopped()
    was = t.state()
    for line, picks in (("hm", ["none"]), ("hm", ["none"]), ("here, take what I owe you", ["1"]), ("oh, I don't know", ["none", "none"])):
        t.play(line, *picks)
    check("(5) an answer meant and then doubted counts as no silence", t.state() == was and t.door().get("tries") == 0 and t.door().get("meant", 0) is None
          and notes() == [WAITS, *CONFRONTED], (t.state(), t.door(), notes()))
    was = t.rolled()
    for _ in range(10):
        t.play("what do you think?", "none")
    check("(5) ten lines that answer nothing at the rolls change nothing", t.state() == was and t.row().get("kind") == "reforge_take" and notes() == rolls(),
          (t.state(), t.row().get("kind"), notes()))


# ---------- 6. a pick that did not come
def failed():
    from engine import refusals
    for what, got, kind in (("a pick that failed", Failure("unreachable", "no server"), "model_down"), ("a pick outside the list", "7", "bad_answer"),
                            ("an empty pick", "", "bad_answer")):
        counted = len(refusals.SESSION)
        was = t.stopped()
        saved = t.row()
        log = t.play("here, take what I owe you", got)
        check(f"(6) {what}: nothing changed, the question as it was in the save and printed again", t.state() == was and t.row() == saved
              and notes() == CONFRONTED and by(log) == ["answer:law"] and door_of(log) == {"kind": "law", "picks": ["which:failed"], "did": "failed"},
              (t.state(), t.row() == saved, notes(), by(log), door_of(log)))
        check(f"(6) {what} is counted with the night's refusals, once", [(r["kind"], r["text"]) for r in refusals.SESSION[counted:]] == [(kind, "answer_pick")],
              refusals.SESSION[counted:])
        t.play("here, take what I owe you", "1")
        saved = t.row()
        t.play("get on with it", got)
        check(f"(6) {what} while a yes is waited for: what was meant still stands, its line printed again", t.state() == was and t.row() == saved
              and notes() == [SURE["pay"]], (t.state(), t.row() == saved, notes()))
        t.play("or the bribe", "2", got)
        check(f"(6) {what} at the second of two: the question and the waiting line again, nothing changed", t.state() == was and t.row() == saved
              and notes() == [*CONFRONTED, SURE["pay"]], (t.state(), t.row() == saved, notes()))
    t.stopped()
    t.play("here, take what I owe you", Failure("server", "a hiccup"), "1")
    check("(6) a hiccup of the server's is asked once more, and the second answer taken", len(PICKED) == 2 and (t.door().get("meant") or {}).get("code") == "pay",
          (PICKED, t.door()))
    t.stopped()
    t.play("here, take what I owe you", Failure("server", "a hiccup"), Failure("server", "a hiccup"), "1")
    check("(6) ...never a third time", len(PICKED) == 2 and t.door().get("meant", 0) is None, (len(PICKED), t.door()))


# ---------- 7. the save closed and opened
def reopened():
    global ws
    t.stopped()
    shown.clear()
    ws = t.take(t.g.reopen())
    check("(7) a save opened on the question prints it whole", notes()[-len(CONFRONTED):] == CONFRONTED and t.row().get("kind") == "law", notes())
    t.play("maybe this purse finds its way into your pocket", "3")
    shown.clear()
    ws = t.take(t.g.reopen())
    check("(7) ...on a waiting yes, the question and then the line that waits", notes()[-len(CONFRONTED) - 1:] == [*CONFRONTED, SURE["bribe"]], notes())
    was = t.state()
    ws.present = [t.guard]
    t.play("yes")
    check("(7) ...whose yes is taken", did(t, "bribe", was) and not t.row(), (was, t.state(), t.row()))
    was = t.stopped()
    gone = {**t.row(), "data": {**t.row()["data"], "guard": "nobody"}}
    with simlib.acts(ws):
        t.store.save_question(gone, ws.acting)
    got = t.play("1")
    check("(7) a guard who is nobody any more: the question is let go, nothing is paid, the line is read", t.state()["coins"] == was["coins"] and not t.row()
          and READ == ["1"] and any(n in questions.Q["dropped_open"] for n in notes()) and door_of(got).get("did") == "let go", (t.state(), t.row(), READ, notes()))
    was = t.stopped()
    ws.present, t.guard.gone = [], "left for Riverhaven"
    t.store.save_npc(t.guard)
    t.play("1")
    check("(7) ...and the same for one who has left the story, whose row is still there", t.state()["coins"] == was["coins"] and not t.row() and READ == ["1"], (t.state(), t.row(), READ))
    t.guard.gone = ""
    t.store.save_npc(t.guard)
    t.rolled()
    c = t.me.character
    c.inventory[:] = [i for i in c.inventory if i.uid != "blade"]
    t.store.save_player(t.me, ws.acting)
    t.play("new")
    check("(7) a piece no longer carried: the same", not t.row() and READ == ["new"] and any(n in questions.Q["dropped_open"] for n in notes()), (t.row(), READ, notes()))
    t.stopped()
    old = {**t.row(), "question": "The watch wants it all.", "data": {k: v for k, v in t.row()["data"].items() if k != "door"}}
    with simlib.acts(ws):
        t.store.save_question(old, ws.acting)
    was = t.state()
    t.play("pay")
    check("(7) a question of an older save, without its answers: let go, and the line read", t.state()["coins"] == was["coins"] and not t.row() and READ == ["pay"]
          and any(n in questions.Q["dropped_open"] for n in notes()), (t.state(), t.row(), READ, notes()))


case("(5) neither", neither)
case("(6) a failed pick", failed)
case("(7) a save opened on it", reopened)


# ---------- 8. a fight with the question open
def fight():
    global ws
    from engine import combat
    from scenes.combat_scene import CombatScene
    for meant in (False, True):
        t.stopped()
        if meant:
            t.play("maybe this purse finds its way into your pocket", "3")
        saved, was = t.row(), t.state()
        wolf = ws.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "the wolf", "near")
        foe.hp = foe.max_hp = 10 ** 6
        with simlib.acts(ws):
            ws.combat = CombatScene.begin(ws, wolf, [foe], "A wolf comes at you.")
        stub.a_CombatIntent = lambda u, k: {"kind": "defend"}
        got = t.play("pay")
        check(f"(8) a fight with the question open: the line is the fight's, the question untouched ({'a yes waited for' if meant else 'no answer yet'})",
              by(got) == ["combat"] and t.row() == saved and t.state()["coins"] == was["coins"] and not PICKED, (by(got), t.row() == saved, PICKED))
    from scenes import character_controls
    fighter = ws.combat.service.fighter_of(ws.combat.fight, ws.acting)
    real, character_controls.martial.ground_aim = character_controls.martial.ground_aim, lambda move: True
    bow, character_controls.martial.in_bowshot = character_controls.martial.in_bowshot, lambda *a: True
    try:
        with_it = len(character_controls.choices(ws, ws.acting))
        row = t.row()
        with simlib.acts(ws):
            t.store.clear_question(ws.acting)
        without = len(character_controls.choices(ws, ws.acting))
        with simlib.acts(ws):
            t.store.save_question(row, ws.acting)
    finally:
        character_controls.martial.ground_aim, character_controls.martial.in_bowshot = real, bow
    check("(8) ...the fight's own buttons are there all the same", with_it == without and (without or not fighter.moves or not ws.combat.fight.battlefield), (with_it, without))
    shown.clear()
    ws = t.take(t.g.reopen())
    check("(8) ...a save opened in the fight does not ask what cannot be answered there", t.ws.combat is not None and t.row() == saved
          and not any(n in CONFRONTED for n in notes()), (t.ws.combat is not None, notes()))

    with t.ws.input("I strike", "line"):
        t.ws.combat = None
        with simlib.acts(t.ws):
            t.store.save_combat(None)
    check("(8) ...the fight over, the question is asked again, and the yes that waited", notes()[-len(CONFRONTED) - 1:] == [*CONFRONTED, SURE["bribe"]], notes())
    t.ws.present = [t.guard]
    was = t.state()
    t.play("1")
    check("(8) ...and it is answered once the fight is over", did(t, "pay", was) and not t.row(), (was, t.state(), t.row()))


# ---------- 9. the Executioner, and nothing asked over a question that stands
def he_waits():
    was = t.met() or t.state()
    for line in ("I look at the body on the floor", "who holds your seal?", "I go out by the south gate"):
        got = t.play(line, "none")
        check(f"(9) none of his answers ({line}): he is asked about again, nothing is read or told over him, and he has not left", not READ
              and page() == [HE_WAITS, *PRESS] and t.state() == was and t.row().get("kind") == "executioner", (READ, page(), t.state()))
    check("(9) ...the log says what the door made of it", door_of(got).get("picks") and not door_of(got).get("code"), door_of(got))
    t.play("I seize him by the collar", "1")
    t.play("what was his name, I wonder", "none", "none")
    check("(9) ...a waiting yes that got another line is let go of", t.door().get("meant", 0) is None and page() == [HE_WAITS, *PRESS] and not READ, (t.door(), page(), READ))
    t.play("if he comes quietly", "if")
    check("(9) a condition at his question: said, and asked again", notes() == [ONE_OF, *PRESS] and not READ, (notes(), READ))

    t.met()
    got = t.play("let him go", "2")
    check("(9) read as leaving him: told so once, and the line is not read a second time with nobody there", page() == [LEAVES] and not READ
          and not t.row() and by(got) == ["answer:executioner"], (page(), READ, t.row(), by(got)))

    t.met()
    with simlib.acts(ws):
        t.me.location = "south_fields"
        t.store.save_player(t.me, ws.acting)
    t.play("yes")
    check("(9) a yes typed in another place presses nobody, and nothing is said of it", not t.state()["fight"] and READ == ["yes"] and not t.row()
          and not any(x in page() for x in [LEAVES, *questions.Q["dropped"], *questions.Q["dropped_open"]]), (t.state(), READ, t.row(), page()))
    with simlib.acts(ws):
        t.me.location = "parth"
        t.store.save_player(t.me, ws.acting)


def one_at_a_time():
    """What the world asks at a line's end waits for the line after the question that stands is answered."""
    def wanted(heat=45):
        t.guard.looks_away_until = -1
        t.store.save_npc(t.guard)
        ws.present = [t.guard]
        t.me.confronted.clear()
        law.set_heat(t.me, "parth", heat, clock.day(ws.minutes))
        t.store.save_player(t.me, ws.acting)

    for name, asks in (("the rolls", t.rolled), ("the Executioner", t.met)):
        asks()
        wanted()
        row = t.row()
        with simlib.acts(ws):
            ws.law_check()
        check(f"(9) the watch does not ask over {name}", t.row() == row and not t.me.confronted and not any(x in page() for x in CONFRONTED), (t.row().get("kind"), page()))
    t.stopped()
    o, kept = t.me.orenna, dict(t.me.orenna)
    o.update(stage="trails", trails=["parth"], trails_done=[], executioner=False, meeting="parth", evidence=0.0)
    t.store.save_player(t.me, ws.acting)
    row, asked = t.row(), []
    real = type(ws).orenna_trail
    type(ws).orenna_trail = lambda self, i: (asked.append(i), self.orenna_executioner())
    settled = type(ws).orenna_settled
    type(ws).orenna_settled = lambda self: True
    try:
        with simlib.acts(ws):
            ws.orenna_tick()
        check("(9) the quest's next step does not ask over the watch", t.row() == row and not asked, (t.row().get("kind"), asked))
        was = t.state()
        shown.clear()
        got = t.play("1")
        check("(9) ...so a 1 typed for the watch pays the watch, and nobody is pressed", did(t, "pay", was) and not t.state()["fight"], (was, t.state(), by(got)))
        check("(9) ...and the quest's step comes once it is answered", asked == [0] and t.row().get("kind") == "executioner", (asked, t.row().get("kind")))
    finally:
        type(ws).orenna_trail, type(ws).orenna_settled = real, settled
        o.clear()
        o.update(kept)
        t.store.save_player(t.me, ws.acting)


def over_and_around():
    """A question asked over one that stands gives it back; the panes neither walk nor trade around it; a companion asks another day."""
    t.stopped()
    row, was = t.row(), t.state()
    t.me.character.unspent_points = 1
    t.store.save_player(t.me, ws.acting)
    t.play("#allocate str 1")
    check("(9) a point to spend is asked about over the watch", t.row().get("kind") == "allocate" and t.row().get("under") == row, t.row())
    t.play("no")
    check("(9) ...and that one answered, the watch's stands as it was and is printed again", t.row() == row and notes()[-len(CONFRONTED):] == CONFRONTED, (t.row(), notes()))
    t.play("1")
    check("(9) ...and is answered", did(t, "pay", was) and not t.row(), (was, t.state()))
    for asks, lines in ((t.stopped, CONFRONTED), (t.met, PRESS)):
        asks()
        row, was, here = t.row(), t.state(), t.me.location
        for click in ("#goto lethoria", "#mapgo lethoria", "#shopsell qm b 1 6", "#shopbuy a b c 1"):
            t.play(click)
            check(f"(9) {click.split()[0]} while a question stands: nobody walks or trades, and it is asked again", t.row() == row and t.state() == was
                  and t.me.location == here and page()[-len(lines):] == lines, (t.row() == row, t.me.location, page()))
        t.play("#stats")
        check("(9) ...what only shows something is shown", t.row() == row and not any(x in page() for x in lines), page())
    was = t.stopped(arrested=True)
    row, here = t.row(), t.me.location
    t.me.character.unspent_points = 1
    t.store.save_player(t.me, ws.acting)
    t.play("#allocate str 1")
    t.play("#goto lethoria")
    check("(9) under another question it holds all the same: no walk", t.me.location == here and t.row().get("kind") == "allocate", (t.me.location, t.row().get("kind")))
    t.play("I walk off to the temple", "none")
    check("(9) ...and a line that lets the other go does nothing else: the watch's is asked again, once", not READ and not PICKED and t.state() == was
          and t.row() == row and notes()[-len(ARRESTED):] == ARRESTED and sum(n == ARRESTED[0] for n in notes()) == 1, (READ, t.row(), notes()))

    which = "Which one: 1. A hide or 2. A torn hide?"

    def which_one():
        ws.ask_next("lot_which", which, actor=ws.acting, lots=["a", "b"], labels=["A hide", "A torn hide"], step={"kind": "use", "item": "hide"}, text="use hide",
                    first="use hide")

    def allocate():
        t.me.character.unspent_points = 1
        t.store.save_player(t.me, ws.acting)
        t.play("#allocate str 1")

    def another_way():
        ws.ask_next("site_investigation", "Pick up the trail another way (2 days)? (y/n)", actor=ws.acting, site="nowhere", line="legwork")

    watch, rolls, he = (lambda: t.stopped(arrested=True)), t.rolled, t.met
    for name, asks, first, over, line in (
            ("the watch", watch, "", which_one, "I leave by the south gate"), ("the watch", watch, "", which_one, "here, take what I owe you"),
            *(("the watch", watch, "", which_one, said) for said in ("3", "3.", "3)", "３", "use 3", "take 4", "the third one", "pay", "Pay the fine")),
            ("the watch", watch, "", allocate, "1"), ("the watch", watch, "", another_way, "3"),
            *(("the watch's yes", watch, "here, take what I owe you", over, said) for over, said in
              ((another_way, "yes please"), (another_way, "yes, do it"), (which_one, "use 1"), (which_one, "option 1"), (which_one, "yes"), (which_one, "ok"))),
            ("the rolls' yes", rolls, "the new one has my name on it", another_way, "yes please"),
            ("the Executioner", he, "", another_way, "no, thanks"), ("the Executioner", he, "", which_one, "use 2"), ("the Executioner", he, "", which_one, "leave")):
        was = asks() or t.state()
        if first:
            t.play(first, "1")
        kept = t.row()
        over()
        t.play(line, "1", "1")
        check(f"(9) {name} under another question, and {line!r} typed at that one: no answer to the one under it, which is asked again as it stood",
              t.state() == was and not READ and not PICKED and t.row() == kept and notes()[1:1 + len(kept["question"].split(chr(10)))] == kept["question"].split(chr(10)),
              (was, t.state(), READ, PICKED, notes()))
    watch()
    allocate()
    got = t.play("I walk off")
    check("(9) ...and the turn's row is the question's it was typed at, not the watch's", [(r.get("handled_by"), r.get("let_go"), r.get("door")) for r in got[-1:]]
          == [("answer:allocate", "allocate", None)], got[-1:])
    for said in ("2", "Keep the old ones"):
        t.stopped(arrested=True)
        kept = t.row()
        t.rolled()
        row = t.row()
        t.store.clear_question(ws.acting)
        t.store.save_question({**row, "under": kept}, ws.acting)
        was = t.state()
        t.play(said)
        check(f"(9) two of these, one over the other: the one on top is answered ({said!r}), and the one under it asked again as it stood", t.state() == {**was, "reforged": True,
              "minutes": t.state()["minutes"]} and t.row() == kept and notes()[-len(ARRESTED):] == ARRESTED and not PICKED, (was, t.state(), t.row().get("kind"), notes()))
    was = watch()
    allocate()
    for _ in range(questions.TRIES):
        t.play("yes, put it in strength", "1")
    check("(9) ...nor is a yes with a doubt, the last time it is taken", t.state() == was and not PICKED and not READ and t.row().get("kind") == "law", (t.state(), PICKED, t.row()))
    t.play("1")
    check("(9) ...and the next line is the watch's: 1 pays", t.state()["coins"] < was["coins"] and not t.row(), (t.state(), t.row()))

    def elsewhere(place):
        with simlib.acts(ws):
            t.me.location = place
            t.store.save_player(t.me, ws.acting)
    for asks, lines in ((t.stopped, CONFRONTED), (t.met, PRESS)):
        asks()
        was = t.state()
        elsewhere("south_fields")
        shown.clear()
        with simlib.acts(ws):
            ws.door_again()
        check(f"(9) carried to another place ({lines[0]}): it is not asked there, and goes", not page() and not t.row(), (page(), t.row()))
        elsewhere("parth")
        asks()
        was = t.state()
        elsewhere("south_fields")
        t.play("1", "none")
        check(f"(9) ...and a 1 typed there answers nobody ({lines[0]})", t.state()["coins"] == was["coins"] and not t.state()["fight"] and READ == ["1"], (t.state(), READ))
        elsewhere("parth")
    asked, real = [], type(ws).quirk_crew
    type(ws).quirk_crew = lambda self: asked.append(1) or []
    try:
        t.met()
        ws.errands()
        check("(9) a companion asks nothing over a question that stands", not asked)
        t.play("2")
        ws.errands()
        check("(9) ...and may once it is answered", asked)
    finally:
        type(ws).quirk_crew = real


# ---------- 10. the pick and the line's operation
def outside():
    tasks = asked_mod.tasks()
    check("(10) the pick is asked outside the operation that needs it", "answer_pick" in tasks, sorted(tasks))
    from engine import operation
    seen = []
    real = stub.chat

    def watched(**k):
        if k["format"].get("title") == "Pick":
            seen.append(operation.current() is not None)
        return chat(**k)
    held = simlib.stand_in(chat=watched)
    try:
        was = t.stopped()
        t.play("maybe this purse finds its way into your pocket", "3")
        t.play("how about i pay the fine instead", "2", "1")
        check("(10) each question of the line is asked once, with no operation open, and the line stands", len(seen) == 3 and not any(seen) and ws.stood is True
              and not ws.last_crash and t.state() == was, (seen, ws.stood, ws.last_crash))
    finally:
        held()
    was = t.stopped()
    saved = t.row()
    real_settle = type(ws).settle

    def broken(self, *a, **k):
        real_settle(self, *a, **k)
        raise RuntimeError("the line fails after the answer was read")
    type(ws).settle = broken
    try:
        t.play("catch me if you can!", "4")
        failed_, after, row = ws.stood, t.state(), t.row()
    finally:
        type(ws).settle = real_settle
    check("(10) the line that fails after the pick: nothing of it stands, the question as it was", failed_ is False and after == was and row == saved, (failed_, was, after, row == saved))
    t.play("1")
    check("(10) ...and it can be answered still", did(t, "pay", was) and not t.row(), (was, t.state()))


case("(8) a fight", fight)
case("(9) the Executioner", he_waits)
case("(9) one question at a time", one_at_a_time)
case("(9) over and around it", over_and_around)
case("(10) asked outside", outside)


# ---------- 11. two characters
def two():
    host, store = t.ws, t.store
    t.stopped()
    guest_rec = simlib.stood_beside(host, "erlen")
    del host.player_of
    store.save_player(guest_rec, "erlen")
    guest = t.g.session.scene(t.g.catalog, store.load_player("erlen"))
    guest.interpret = reader
    t.play("maybe this purse finds its way into your pocket", "3")
    mine = t.row()
    from engine import actor
    with store.character_rows("erlen"), actor.bind(guest.actor):
        law.set_heat(guest.player_of("erlen"), "parth", 45, clock.day(guest.minutes))
        guest.present = [t.guard]
        with guest.operation("test", "the watch asks the second") as op:
            guest.law_confront(t.guard, "parth")
    assert op.state == "committed", op.failure
    hers = lambda: store.load_question("erlen") or {}
    check("(11) each has a question of their own", t.row() == mine and hers().get("kind") == "law" and hers()["data"]["door"]["meant"] is None, (t.row() == mine, hers()))
    PICKS[:] = ["1"]
    guest.play("here, take what I owe you")
    check("(11) ...and a waiting yes of their own", (t.door().get("meant") or {}).get("code") == "bribe" and hers()["data"]["door"]["meant"]["code"] == "pay", (t.door(), hers()))
    purse = lambda who: store.load_player(who).character.coins
    was = purse("player"), purse("erlen")
    guest.play("yes")
    check("(11) the second's yes pays from her purse, and the first's question stands as it was", purse("player") == was[0] and purse("erlen") == was[1] - FINE
          and not hers() and t.row() == mine, (was, purse("player"), purse("erlen"), hers(), t.row() == mine))
    t.stopped(arrested=True)
    with store.character_rows("erlen"), actor.bind(guest.actor):
        with guest.operation("test", "the watch takes the second") as op:
            guest.arrest(t.guard, "parth")
    was = purse("player"), purse("erlen")
    fine = hers()["data"]["fine"]
    guest.present = [t.guard]
    guest.play("jail")
    check("(11) the second in the cells pays her own way out", purse("player") == was[0] and purse("erlen") == was[1] - round(fine * law.H["jail_fine_share"]) and not hers(),
          (was, purse("player"), purse("erlen"), fine, hers()))


# ---------- 12. what the purse cannot pay
def purse_now(coins):
    with simlib.acts(ws):
        t.me.character.coins = coins
        t.store.save_player(t.me, ws.acting)


def short():
    half = money.words(JAIL)
    for coins, jail, took in ((JAIL + 100, f"2 days, and {half}", JAIL), (40, "2 days, and 40 copper", 40), (0, "2 days", 0)):
        was = t.stopped(coins=coins)
        check(f"(12) a purse of {coins} copper: paying says it means jail, a bribe that it can't be covered",
              notes() == [CONFRONTED[0], f"  1. Pay the fine ({SAID_FINE}; you can't cover it, so it means jail)",
                          f"  2. Talk your way out (if it fails, jail or arrest; you can't cover {SAID_FINE})",
                          f"  3. Offer a bribe ({SAID_FINE}; you can't cover it, so it means arrest)", CONFRONTED[4]], notes())
        t.play("here, take what I owe you", "1")
        check(f"(12) ...the sure line says what it will be ({coins})", notes() == [f"You can't cover the fine, so it means jail: {jail}?" + MORE], notes())
        t.play("yes")
        now = t.state()
        check(f"(12) ...and that is what is taken ({coins})", was["coins"] - now["coins"] == took and now["minutes"] - was["minutes"] >= 2 * DAY, (was, now))
        was = t.stopped(arrested=True, coins=coins)
        check(f"(12) under arrest the cell's cost is what is taken ({coins})", f"  2. Serve time in jail ({jail})" in notes(), notes())
        t.play("2")
        check(f"(12) ...taken ({coins})", was["coins"] - t.state()["coins"] == took, (was, t.state()))
    t.stopped(coins=40)
    check("(12) talking says what a failure means for this purse, and a bribe what it means", notes()[2:4] == [
        f"  2. Talk your way out (if it fails, jail or arrest; you can't cover {SAID_FINE})",
        f"  3. Offer a bribe ({SAID_FINE}; you can't cover it, so it means arrest)"], notes())
    t.play("here, take what I owe you", "1")
    purse_now(70)
    was = t.state()
    t.play("yes")
    check("(12) a purse still short, but with more in it: the yes to the smaller sum takes nothing, and it is asked anew", t.state() == was and t.door()["meant"] is None
          and notes()[0] == CONFRONTED[0], (was, t.state(), notes()))
    t.stopped(coins=40)
    t.play("come on, we both know I did nothing", "2")
    check("(12) ...and so does its sure line", notes() == ["You try to talk Tam Reed round? You can't cover the fine, so if it fails it's jail or arrest." + MORE], notes())
    t.stopped(arrested=True, coins=40)
    check("(12) ...already under arrest, a bribe says only that it can't be covered", f"  3. Offer a bribe ({SAID_FINE}, and you can't cover it)" in notes(), notes())

    SHORT = f"  1. Pay the fine ({SAID_FINE}; you can't cover it, so it means jail)"
    for typed in ("1", "yes", "here, take what I owe you"):
        t.stopped()
        if typed == "yes":
            t.play("here, take what I owe you", "1")
        purse_now(JAIL)
        was = t.state()
        t.play(typed)
        check(f"(12) a purse gone short since it was asked ({typed}): nothing is done, and it is asked anew with what it costs now", t.state() == was and SHORT in notes()
              and not PICKED and t.door()["meant"] is None and t.row()["data"]["fine"] == FINE, (was, t.state(), notes(), PICKED))
        t.play("1")
        check(f"(12) ...and then the number does what is printed ({typed})", was["coins"] - t.state()["coins"] == JAIL and t.state()["minutes"] - was["minutes"] >= 2 * DAY, (was, t.state()))
    t.stopped(coins=JAIL)
    purse_now(100000)
    t.play("1")
    check("(12) ...a purse filled since is asked anew too", notes() == CONFRONTED, notes())
    was = t.state()
    t.play("1")
    check("(12) ...and pays", did(t, "pay", was), (was, t.state()))
    was = t.stopped(coins=JAIL)
    t.play("maybe this purse finds its way into your pocket", "3")
    check("(12) a bribe the purse can't cover means arrest: said, and it waits for a yes", t.state() == was and t.door()["meant"]["code"] == "bribe"
          and notes() == [f"You offer Tam Reed a bribe of {SAID_FINE}? You can't cover it, so it means arrest." + MORE], (t.state(), notes()))
    t.play("yes")
    check("(12) ...then refused, and asked again under arrest", t.state()["coins"] == was["coins"]
          and t.row().get("kind") == "law" and [o["code"] for o in t.door()["options"]] == ["pay", "jail", "bribe", "run"], (t.state(), t.door()))


def above():
    real = type(ws).owns
    type(ws).owns = lambda self, mid: mid == "above_the_law" or real(self, mid)
    try:
        t.stopped(arrested=True)
        lines = ["You're under arrest, but your kind don't go to jail.",
                 f"  1. Pay the fine ({SAID_FINE}; what your purse can't cover comes out of your good name here)",
                 f"  2. Offer a bribe ({SAID_FINE}, if they take it)", "  3. Run (and be wanted for more)"]
        check("(12) above the law: no cell among the answers, and where the rest comes from", notes() == lines, notes())
        was = t.stopped(arrested=True)
        t.play("2")
        check("(12) ...2 is the bribe there", did(t, "bribe", was), (was, t.state()))
        was = t.stopped(arrested=True, coins=100)
        t.play("pay")
        now = t.state()
        check("(12) ...a purse too small pays what it can, and no day is spent in a cell", now["coins"] == 0 and now["minutes"] - was["minutes"] < DAY, (was, now))
        t.stopped(coins=100)
        check("(12) ...and nobody above the law is told that paying means jail", not any("jail" in n for n in notes()), notes())
        for words, pick, sure in (("here, take what I owe you", "1", f"You pay Tam Reed the fine, {SAID_FINE}? What your purse can't cover comes out of your good name here."),
                                  ("come on, we both know I did nothing", "2", f"You try to talk Tam Reed round? If it fails, it's {SAID_FINE}, out of your good name where "
                                                                               "your purse can't cover it, or arrest.")):
            t.stopped(coins=100)
            t.play(words, pick)
            check(f"(12) ...the line that waits for a yes says it too ({pick})", notes() == [sure + MORE], notes())
    finally:
        type(ws).owns = real


case("(11) two characters", two)
case("(12) a short purse", short)
case("(12) above the law", above)


# ---------- 13. the request, word for word, and a recorded line
TESTED_SYSTEM = (
    "A text game has asked its player something and printed the answers. The player typed a line. Say which printed answer the line gives.\n"
    "Judge what the player decides, in whatever words, jokes or deeds: doing the thing is an answer too. A line can use an answer's word and refuse it, ask about it, or mean something else.\n"
    "if: they agree only on a condition, for part of it, or to something other than what is printed.\n"
    "none: a question back, a refusal that picks nothing else, talk, or some other deed.")


def tested(asks, answers, line, who=""):
    """The request as it was tested on the real model (meravia-evidence/2027-01-01_answer_door/test), written out here."""
    return (f"ASKED{' BY ' + who if who else ''}: {asks}\n" + "".join(f"{i}. {a}\n" for i, a in enumerate(answers, 1))
            + "if. One of these, with a condition, a limit or a change\nnone. None of these\n\n"
            + f'THE PLAYER TYPED: "{line}"\n\nWhich? Answer ' + ", ".join(str(i) for i in range(1, len(answers) + 1)) + ", if or none.")


def request():
    line = 'Keep your hands off me, "friend"'
    GO = lambda verb: [f"Yes: go ahead and {verb}", "No: do not, or do something else instead"]
    TAM = "Tam Reed, a guard"
    arrest = [f"Pay the fine ({SAID_FINE})", "Serve time in jail", "Offer a bribe", "Run"]
    for name, ask, first, n, second in (
            ("the watch", lambda: t.stopped(), (f"The watch wants {SAID_FINE}.", ["Pay the fine", "Talk your way out", "Offer a bribe", "Run"], TAM), "1",
             (f"Pay the fine of {SAID_FINE}?", GO("pay the fine"), TAM)),
            ("a bribe", lambda: t.stopped(), (f"The watch wants {SAID_FINE}.", ["Pay the fine", "Talk your way out", "Offer a bribe", "Run"], TAM), "3",
             (f"Offer a bribe of {SAID_FINE}?", GO("offer the bribe"), TAM)),
            ("talking", lambda: t.stopped(), (f"The watch wants {SAID_FINE}.", ["Pay the fine", "Talk your way out", "Offer a bribe", "Run"], TAM), "2",
             ("Talk your way out?", GO("talk your way out"), TAM)),
            ("a fine not covered", lambda: t.stopped(coins=0), (f"The watch wants {SAID_FINE}.", ["Pay the fine", "Talk your way out", "Offer a bribe", "Run"], TAM), "1",
             ("Serve time in jail?", GO("serve time in jail"), TAM)),
            ("an arrest", lambda: t.stopped(True), ("You are under arrest.", arrest, TAM), "2", ("Serve time in jail?", GO("serve time in jail"), TAM)),
            ("the rolls", lambda: t.rolled(), ("Take the new rolls, or keep the old ones?", ["Take the new rolls", "Keep the old ones"], ""), "1",
             ("Take the new rolls? The old ones are gone for good.", GO("take the new rolls"), "")),
            ("the old rolls", lambda: t.rolled(), ("Take the new rolls, or keep the old ones?", ["Take the new rolls", "Keep the old ones"], ""), "2",
             ("Keep the old rolls? The new ones are gone for good.", GO("keep the old rolls"), "")),
            ("the Executioner", lambda: t.met(), ("Will you press him, and see if he will be taken?",
                                                  ["Yes: press him, lay hands on him, fight him", "No: leave him be"], ""), "1",
             ("Press him? It means a fight to the death.", GO("press him, and fight"), ""))):
        ask()
        t.play(line, n)
        want = tested(first[0], first[1], line, first[2])
        got = PICKED[0] if PICKED else {}
        grammar = "root ::= " + " | ".join(f'"{w}"' for w in [*(str(i) for i in range(1, len(first[1]) + 1)), "if", "none"])
        check(f"(13) {name}: the request is the tested one, word for word", (got.get("system"), got.get("user"), got.get("pick"), got.get("n")) == (TESTED_SYSTEM, want, grammar, 2), got)
        t.play("get on with it", "none", "none")
        got = PICKED[0] if PICKED else {}
        check(f"(13) ...and so is the second question ({name})", (got.get("system"), got.get("user"), got.get("pick"))
              == (TESTED_SYSTEM, tested(second[0], second[1], "get on with it", second[2]), 'root ::= "1" | "2" | "if" | "none"'), got)
    while t.store.load_question(ws.acting):
        t.store.clear_question(ws.acting)


def recorded():
    r = simlib.campaign("answer_door_1237_rec", cls="warrior", seed=3, minutes=600, location="parth")
    w = r.scene
    guard = NPC(id="tam", name="Tam Reed", people="human", role="guard", location="parth", traits=[])
    simlib.view(guard).name_known = True
    r.store.save_npc(guard)
    w.player.character.coins = 100000
    law.set_heat(w.player, "parth", 45, clock.day(w.minutes))
    r.store.save_player(w.player)
    w.present = [guard]
    with simlib.acts(w):
        w.law_confront(guard, "parth")
    OUT = Path("saves/answer_door_1237_rec_out")
    shutil.rmtree(OUT, ignore_errors=True)
    w = r.reopen(opening=False)                                # played from a scene as new as the replay's
    script = ["keep your hands off me", "here, take what I owe you", "get on with it", "quit"]      # no die: the replay's are its own
    PICKS[:] = ["none", "1", "1"]
    before = console.channel().get("ask")
    console.put("ask", lambda *a, **k: script.pop(0) if script else "quit")
    r.session.record(folder=OUT, rows=True)
    try:
        w.run()
        coins = w.player.character.coins
    finally:
        r.close()
        console.put("ask", before)
    check("(13) (the recorded lines: a silence, a payment read, and its yes read)", coins == 100000 - FINE and not PICKS, (coins, PICKS))
    out = subprocess.run([sys.executable, "tools/rerun.py", str(OUT)], capture_output=True, text=True, timeout=600)
    last = (out.stdout.strip().splitlines() or [""])[-1]
    check("(13) ...and they play again from their recording, to the same state", out.returncode == 0 and last.startswith("all ") and "inputs matched" in last,
          (out.returncode, out.stdout[-400:], out.stderr[-600:]))
    shutil.rmtree(OUT, ignore_errors=True)


case("(13) the request", request)
case("(13) a recording", recorded)


# ---------- 14. the data
def data():
    check("(14) the data is clean at startup", questions.problems() == [], questions.problems())
    if "door" not in questions.Q:
        return check("(14) there is a door in the data", False, sorted(questions.Q))

    def broken(change):
        d = copy.deepcopy(questions.Q)
        change(d["door"])
        return " | ".join(questions.problems(d))
    K = lambda d, kind="law": d["kinds"][kind]
    for what, change, word in (
            ("a menu of one answer", lambda d: K(d)["menus"]["confronted"].update(options=["pay"]), "two"),
            ("a menu of ten", lambda d: K(d)["menus"]["confronted"].update(options=["pay"] * 10), "9"),
            ("an answer there twice", lambda d: K(d)["menus"]["confronted"].update(options=["pay", "pay", "run"]), "twice"),
            ("an answer nobody wrote", lambda d: K(d)["menus"]["confronted"].update(options=["pay", "hide"]), "hide"),
            ("a place nothing fills", lambda d: K(d)["options"]["pay"].update(cost="{price}"), "price"),
            ("a place nothing fills, in the question", lambda d: K(d)["menus"]["arrested"].update(ask="Hands up, {name}."), "name"),
            ("a place another kind's", lambda d: K(d, "reforge_take")["options"]["new"].update(printed="Take {fine}"), "fine"),
            ("a sure line with no question for the model", lambda d: K(d)["options"]["jail"].pop("sure_asks"), "sure"),
            ("a sure line half taken away", lambda d: K(d)["options"]["bribe"]["short"].update(verb="offer the bribe"), "sure"),
            ("a dash", lambda d: K(d)["options"]["run"].update(printed="Run - now"), "dash"),
            ("a dash in the line on a condition", lambda d: d.update({"if": "One of these \u2014 as it stands."}), "dash"),
            ("an answer with no words", lambda d: K(d)["options"]["run"].update(printed=""), "printed"),
            ("a kind read that is not there", lambda d: d.update(reads=["law", "fork"]), "fork"),
            ("a kind the scene cannot settle", lambda d: d["kinds"].update(fork=copy.deepcopy(K(d, "reforge_take"))), "fork"),
            ("a yes that is no answer", lambda d: K(d, "executioner").update(yes="brawl"), "brawl"),
            ("a field nobody reads", lambda d: K(d)["options"]["run"].update(prined="Run"), "prined"),
            ("a case nothing asks in", lambda d: K(d)["options"]["pay"].update(broke={"cost": "all of it"}), "broke")):
        got = broken(change)
        check(f"(14) {what} is named", word in got and "questions.yaml door" in got, got)
    check("(14) the door's kinds keep no deed row, and are kinds of question still", not set(questions.Q["door"]["kinds"]) & set(questions.Q["deed"])
          and questions.is_open("law") and questions.is_open("reforge_take"), sorted(questions.Q["deed"]))
    from scenes.law_actions import LawActions
    from scenes.world import WorldScene
    check("(14) no word test is left for the three", not any(hasattr(WorldScene, f"on_answer_{k}") for k in ("law", "reforge_take", "executioner"))
          and not hasattr(LawActions, "WORDS"))


# ---------- 15. the switch
def switched_off():
    D = questions.Q["door"]
    reads, D["reads"] = D["reads"], []
    try:
        was = t.stopped()
        t.play("here, take what I owe you")
        check("(15) with the reading off, other words are no answer and no model is asked", not PICKED and t.state() == was and notes() == [WAITS, *CONFRONTED]
              and t.door()["tries"] == 1, (PICKED, t.state(), notes()))
        t.play("Pay the fine")
        check("(15) ...printed words still are", did(t, "pay", was) and not PICKED, (was, t.state()))
        was = t.stopped()
        t.play("4")
        check("(15) ...and numbers", did(t, "run", was) and not PICKED, (was, t.state()))
        t.met()
        t.play("who are you?")
        check("(15) ...the Executioner waits, asked about again", not PICKED and not READ and page() == [HE_WAITS, *PRESS], (PICKED, READ, page()))
        t.play("yes")
        t.play("yes")
        check("(15) ...and a plain yes, and another, presses him", t.state()["fight"] and not PICKED, (t.state(), PICKED))
        t.met()
        t.play("no")
        check("(15) ...a plain no leaves him", LEAVES in page() and not t.row() and not PICKED and not READ, (page(), t.row()))
        t.rolled()
        was = t.state()
        D["reads"] = reads
        t.play("out with the worn edge", "1")
        D["reads"] = []
        t.play("yes please")
        check("(15) ...a yes waited for when it was switched off is still taken", t.state()["reforged"] and not was["reforged"] and not PICKED, (was, t.state()))
    finally:
        D["reads"] = reads


case("(14) the data", data)
case("(15) the reading off", switched_off)
ws.combat = None
t.store.save_combat(None)
t.g.close()
check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())

print("\nALL PASS" if not bad else f"\n{len(bad)} FAILED", file=sys.__stdout__)
sys.exit(1 if bad else 0)
