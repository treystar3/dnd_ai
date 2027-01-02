"""(f1237) The answer door: a question that stands with its answers printed under it, answered in the player's own words. Before it, a
word in the line decided: "pay?" paid the fine, "no time for this" went to jail, and the third line nobody understood kept the old rolls
for good. Now what is printed is taken at once (a number of the list, an answer's words, its code), and any other line is put to the
model in a question of its own: which printed answer does it give, if any? An answer that is done for good is then said back, and waits
for a yes. Nothing is done on a pick that failed, on a condition, or on a line that answers nothing (the watch alone takes the third such
line in a row for running, as it always has).

The questions, their answers and every line shown are in data/rules/questions.yaml door. A kind has here, on the scene, its asking
(ask_door), stands_<kind>(asked), whether it can still be answered, and settle_<kind>(asked, code, words), what its answers do. The
question is kept in the save with its answers as they were printed, and what was meant while a yes is waited for (data.door)."""
from __future__ import annotations

import unicodedata

from engine import questions
from llm.gateway import LLMError, choose
from ui import console

# The request, word for word as it was tested on the game's model (meravia-evidence/2027-01-01_answer_door/test): a word moved is a new test.
SYSTEM = ("A text game has asked its player something and printed the answers. The player typed a line. Say which printed answer the line gives.\n"
          "Judge what the player decides, in whatever words, jokes or deeds: doing the thing is an answer too. A line can use an answer's word and refuse it, ask about it, or mean something else.\n"
          "if: they agree only on a condition, for part of it, or to something other than what is printed.\n"
          "none: a question back, a refusal that picks nothing else, talk, or some other deed.")


def request(who: str, asks: str, answers: list[str], line: str) -> tuple[str, list[str]]:
    """What the model is asked of this line, and the words it may answer with."""
    places = [str(i) for i in range(1, len(answers) + 1)]
    listed = "\n".join(f"{i}. {a}" for i, a in zip(places, answers))
    return (f"ASKED{f' BY {who}' if who else ''}: {asks}\n{listed}\nif. One of these, with a condition, a limit or a change\n"
            f"none. None of these\n\nTHE PLAYER TYPED: \"{line}\"\n\nWhich? Answer {', '.join(places)}, if or none."), [*places, "if", "none"]


def printed(option: dict) -> str:
    return option["printed"] + (f" ({option['cost']})" if option["cost"] else "")


def typed(text: str) -> str:
    """A line as it is held against what is printed: its case, spacing, closing stop and a phone's own apostrophe and figures set aside,
    and nothing else, so "-1" and "new?" are neither 1 nor new."""
    return " ".join(unicodedata.normalize("NFKC", text or "").replace("’", "'").split()).casefold().rstrip(" .,!)")


def pressed(options: list[dict], text: str) -> str | None:
    """The code of the answer this whole line is: its number, its printed words with or without the number and the cost, or its code; ""
    for a number past the list; None for any other line."""
    said = typed(text)
    for i, option in enumerate(options, 1):
        whole = option["printed"], printed(option)
        if said in (str(i), option["code"], *map(typed, whole), *(f"{i}. {typed(w)}" for w in whole)):
            return option["code"]
    return "" if said.isascii() and said.isdigit() else None


class AnswerDoor:
    def door_of(self, kind: str, filled: dict, menu: str, when: tuple | list = ()) -> tuple[str, dict]:
        """A question of questions.yaml door by one of its menus, as printed and as kept: the places in its words filled from `filled`, an
        answer's words being those of the cases that hold (`when`)."""
        row = questions.door_kind(kind)
        asked, options = row["menus"][menu], []
        for code in asked["options"]:
            option = dict(row["options"][code])
            for case in when:
                option.update(option.get(case) or {})
            options.append({"code": code, **{key: option.get(key, "").format(**filled) for key in questions.DOOR_WORDS}})
        ask = asked["ask"].format(**filled)
        door = {"asks": asked["asks"].format(**filled) if "asks" in asked else ask, "who": row.get("who", "").format(**filled),
                "place": self.player_of(self.acting).location, "options": options, "meant": None, "tries": 0}
        return "\n".join([ask, *(f"  {i}. {printed(o)}" for i, o in enumerate(options, 1))]), door

    def ask_door(self, kind: str, filled: dict, menu: str, when: tuple | list = (), **data) -> None:
        """Ask it: printed and kept through ask_next, `data` what settle_<kind> needs."""
        ask, door = self.door_of(kind, filled, menu, when)
        self.ask_next(kind, ask, **data, door=door)

    def sure_line(self, door: dict) -> str:
        """The line that waits for a yes to what was meant."""
        return next(o["sure"] for o in door["options"] if o["code"] == door["meant"]["code"]) + questions.Q["door"]["confirm"]

    def door_pick(self, kind: str, door: dict, which: str, asks: str, answers: list[str], text: str) -> str:
        """The model's pick for this line: a number of `answers`, "if" or "none"; "" when none came. A kind it is not to read: "none"."""
        if kind not in questions.Q["door"]["reads"]:
            return "none"
        user, words = request(door["who"], asks, answers, text)
        try:
            got = choose("answer_pick", SYSTEM, user, words)
        except LLMError as e:
            console.debug(f"the answer to {kind} could not be read: {e}")
            got = ""
        self.door_read["picks"].append(f"{which}:{got or 'failed'}")
        return got

    def door_keep(self, asked: dict, **changed) -> dict:
        """The question kept with this changed of its door; the row as it is now."""
        asked = {**asked, "data": {**asked["data"], "door": {**asked["data"]["door"], **changed}}}
        self.store.save_question(asked, self.acting)
        return asked

    def door_ends(self, kind: str, text: str, spent: bool, **did) -> bool:
        """The line's end at the door: what it did goes with its row in the turn log (handled), and `spent`, the turn passes."""
        self.door_read = {**self.door_read, **did}
        if spent:
            self.took(text, f"answer:{kind}")
        return spent

    def door_settles(self, asked: dict, code: str, words: str, text: str, by: str) -> bool:
        """The question goes and its answer is done."""
        self.store.clear_question(self.acting)
        getattr(self, f"settle_{asked['kind']}")(asked, code, words)
        return self.door_ends(asked["kind"], text, True, did="settled", by=by, code=code)

    def door_means(self, asked: dict, option: dict, text: str) -> bool:
        """An answer that is done for good, meant and not pressed: said back, and it waits for a yes."""
        asked = self.door_keep(asked, meant={"code": option["code"], "words": text}, tries=0)
        console.note(self.sure_line(asked["data"]["door"]))
        return self.door_ends(asked["kind"], text, True, did="asked if sure", code=option["code"])

    def answer_door(self, asked: dict, text: str) -> bool:
        """A line typed while this question stands, and no fight is on. True when the line was spent here, False when it is read on."""
        kind, row, door = asked["kind"], questions.door_kind(asked["kind"]), (asked.get("data") or {}).get("door")
        self.door_read = {"kind": kind, "picks": []}
        how = getattr(self, f"stands_{kind}")(asked) if door else "let go"       # a row without its answers: an older save's
        if how == "asked anew":                                                  # what it costs has changed since it was printed
            return self.door_ends(kind, text, True, did=how)
        if how != "stands":
            self.store.clear_question(self.acting)
            if how == "let go":
                console.note(questions.dropped(self.rng, open_=questions.is_open(kind)))
            return self.door_ends(kind, text, how == "spent", did=how)
        options, meant = door["options"], door["meant"]
        code, plain = pressed(options, text), questions.plain_word(text)
        if code is None and plain is False and not meant:
            code = row.get("no")
        if code:
            return self.door_settles(asked, code, text, text, "pressed")
        if code == "":
            self.ask_again(self.door_keep(asked, tries=0))
            return self.door_ends(kind, text, True, did="past the list")
        if plain and not meant and "yes" in row:
            return self.door_means(asked, next(o for o in options if o["code"] == row["yes"]), text)
        if meant:
            option = next(o for o in options if o["code"] == meant["code"])
            if plain:
                return self.door_settles(asked, meant["code"], meant["words"], text, "yes")
            if plain is False:
                self.ask_again(self.door_keep(asked, meant=None))
                return self.door_ends(kind, text, True, did="taken back")
            pick = self.door_pick(kind, door, "sure", option["sure_asks"],
                                  [f"Yes: go ahead and {option['verb']}", "No: do not, or do something else instead"], text)
            if pick == "1":
                return self.door_settles(asked, meant["code"], meant["words"], text, "read")
            if not pick:
                console.note(self.sure_line(door))
                return self.door_ends(kind, text, True, did="failed")
        pick = self.door_pick(kind, door, "which", door["asks"], [o["means"] for o in options], text)
        if not pick:
            self.ask_again(asked)                                        # nothing changed: a yes that was waited for still is
            return self.door_ends(kind, text, True, did="failed")
        if pick.isdigit():
            option = options[int(pick) - 1]
            if not option["sure"]:
                return self.door_settles(asked, option["code"], text, text, "read")
            return self.door_means(asked, option, text)
        if pick == "if":
            asked = self.door_keep(asked, meant=None, tries=0)
            console.note(questions.Q["door"]["if"])
        else:
            tries = door["tries"] + (not meant)
            if "at_last" in row and tries >= questions.TRIES:
                return self.door_settles(asked, row["at_last"], text, text, "no answer")
            asked = self.door_keep(asked, meant=None, tries=tries)
            if row.get("none"):
                console.note(row["none"])
        self.ask_again(asked)
        return self.door_ends(kind, text, True, did="a condition" if pick == "if" else "no answer")

    # ---------- while it stands ----------

    def door_asked(self) -> dict | None:
        """The door's question that stands for the acting character, also under one asked over it. The panes neither walk nor trade around
        it meanwhile (WorldScene.command)."""
        asked = self.store.load_question(self.acting) or {}
        return asked if questions.at_door(asked) else asked.get("under")

    def question_stands(self) -> bool:
        """(f1260) Whether the acting character has a question to answer, of any kind, a companion's errand among them: the world asks
        nothing over it (law_check, orenna_tick, errands), for the next line can answer only one."""
        return bool(self.store.load_question(self.acting) or getattr(self, "_errand", None))

    def door_hidden(self) -> dict | None:
        """The door's question out of sight for now: a fight is on, or another question was asked over it."""
        asked = self.store.load_question(self.acting) or {}
        return asked.get("under") or (asked if self.combat and questions.at_door(asked) else None)

    def door_back(self, hidden: dict | None) -> None:
        """As a line ends: the question that was out of sight before it, asked again now that it stands alone."""
        if hidden and self.store.load_question(self.acting) == hidden:
            self.door_again()

    def door_again(self) -> None:
        """The question that stands asked again, as a fight ends or a save opens; one that can no longer be answered goes unsaid. In a fight
        it waits."""
        asked = self.store.load_question(self.acting)
        if self.combat:
            return
        how = getattr(self, f"stands_{asked['kind']}")(asked) if "door" in (asked.get("data") or {}) else "gone"
        if how == "stands":
            self.ask_again(asked)
        elif how != "asked anew":
            self.store.clear_question(self.acting)
