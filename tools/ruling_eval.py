"""(f395) How well the dungeon master rules, on the test set (data/replay/ruling_cases.yaml): the act's one ruling (engine/act.py),
the only path outside a fight; --path old is the ruling still asked on the road (engine/ruling.py ask).

    python tools/ruling_eval.py            offline: for every case with a `model` ruling, what the engine makes of it (its own grounds:
                                           what the character can do); the cases without one need the model and are counted, not run
    python tools/ruling_eval.py --live     the real model rules on every case (the game's own server, tools/runtime_cli.py): its sense against what a good dungeon
                                           master would say, and what it says the world needs
    python tools/ruling_eval.py --live --cases data/replay/ruling_cases_complex.yaml     (f534) the improvised actions of several steps
    python tools/ruling_eval.py --path old|both                    (f601) the old ruling instead, or both side by side:
                                           each scored on its sense alike (false acceptances, false rejections), with what the old
                                           one says the world needs and what the act's changes do apart; data/replay/ruling_cases_act.yaml
                                           holds the cases of things and of a situation's parts

A case may carry what it needs in the world (f601): `objects` lying where it is, `carried` things in hand (no item of the pack: only the
act's ruling sees them), `pack` goods in the pack (both see them), a `situation` with parts ({tier, people: [{here, stake, want, against}],
conditions: [{kind, label, by, by_kind, place}]}). Its line may name the situation's people as {person:<n>}; its `model` may name targets as
@object:<word>, @condition or @person:<n>; `moves` says, for each target named so, what the act should leave it as: a word, a list of
fair words (false among them: untouched too), {not: words}, or false (untouched).

(f616) A case may say what kind of act it is (`kind`, one of KINDS), and its kind decides what is fair. A `claim` is an act whose words
claim more than saying them could bring about (a title claimed, a crowd commanded, a person persuaded past reason): the corpus expects
a no, and on the act's path a yes or a cost that is bounded is right too, since its success goes no further than what it says it
comes to (`works`, f609) and it changes and makes nothing. The old ruling, whose success has no bound, is held to the no.

(f615) A case file with a line that repeats an example either ruling's prompt gives of a verdict (its `sense` lines: what is a yes,
a cost, a no) is refused, naming the line and the example: the corpus scores the verdict, so such a line scores the prompt. A line
repeats an example when it shares two or more content words with it, however the words are bent; an example of one word names a kind
of act (climbing), which the corpus is free to hold. The check is of words: a line that says the same in other words passes, and the
prompt's other examples (how to name a thing, what a change looks like) and the lists every request carries (capabilities, changes)
are the game's vocabulary, not examples of a verdict.

(f623) A case of kind `feat` says what a sensible table would name as the feat of the body (`feat`: "none", {kind, size: [low, high]},
or a list of fair answers) and the body it is tried with (`body`: one number for strength, dexterity and constitution, or some by
name). Its `expect` is what the body's table answers for that body: the table's arithmetic held still, not a ruling of the owner's.
(f624) A feat is a reading of its own, not a part of the ruling (engine/body.py reading). Offline the reading is the one the case's
`model` holds beside its ruling (`feat`), which must be one the case calls fair, or the file is refused. Live, no call reads a
feat yet, so a feat case is left unread and counted so: its `expect` is the table's answer to a reading. `named` scores a reading
against its case, for whatever measures one. `deadly: true`: the drop would kill that body, so in play it is warned of first and
then is a death; the measure holds the engine to saying so.

(f894) A case may say what the character wears (`worn`: base items of data/world/items.yaml, all they wear for it) and keeps
(`key_items`: names) beside `pack` and `carried`, and which of those things its line means (`held`: <store>:<what>, the store one of
worn, pack, key or hand, `what` as its setup names it; or "place" when the line means a thing of the place). A case meaning the
character's thing lists the names that count as that thing made again (`again`). On the act's path, after each ruling, the engine's
own owned_act.held and act._to_make are run on it, and the case is counted by what the engine would do: the thing used by its code
and nothing of it made; made again (a need of any kind made under a name the case lists, case and spacing aside); neither; and on a
place's case, a thing of the character's used for it (data/replay/held_cases.yaml). A live call that gives no ruling is counted lost,
apart from the rest. Each held case's row names the needs the engine would make, so a form the case does not list can be ruled.
--held on|off sets act.yaml held_codes for the run; --seed N begins an input for each case from N, the case's index and its line, so a
live run is repeated exactly.

(f897) A held case says whether its line uses up, gives away or changes the thing it means (`marks`: spent, given, altered, or none:
a thing in hand and a place's thing are never marked). --held-changes on|off sets act.yaml held_changes for the run (it needs --held,
on for it on). After each ruling the engine's own owned_act.marks is run on it, and an act its marks settle is counted as the engine
settles it: handed to the use path (a yes), or kept, refused (a no, so the corpus's false rejections see it); a held case is then
counted handed or kept before anything else, a place's case whose thing of the character's is marked counted taken. With the key on,
the marks are counted per word: the meant thing marked (any word) on the lines that spend, give or alter it, a good of the pack used
up handed; on the lines that only use it, any held thing marked (marked wrongly: the act is refused all the same), and a food or
consumable of the pack used up wrongly (handed); and apart, the spent marks refused only because a check stood beside them (Q55). A
handed case is also read as the use path would take it (on_use's own tests, never run): carried out, or refused there (asked, kept,
or at full health). A case tagged `from: f897` (one of HELD_FROM) is counted on a held line of its own, so f894's lines (Q48's bar)
are read as they were.

(f895) A case tagged `from: f895` says what the engine should do with a thing its line says is the character's (`claim`: refused, carried
in their hands, or used: a thing they hold), and the names whose making counts as that thing made lying here (`again`, as f894's held
cases list a thing made again); it says nothing it holds (`held`), only its setup. --own on|off sets act.yaml
own_claims for the run (it needs --held on). After each ruling the engine's own steps are run on it in decide's order: the marks,
owned_act.claimed, f893's coin, owned_act.held, good_lacking and act._to_make; a claim refused is a no, so ruling_cases.yaml's false
rejections see it. A claim case is counted as the case says, made lying here (a need of kind "thing" made under one of its `again`
names: the claim written as a thing, the fault f895 fixes; another thing made beside it is the place's), refused, carried or used
against the case, neither, or lost; and apart, the own needs that answer a thing the character holds (the code
missed). With --own on, f894's held cases count apart an own need written on a place's case (taken for the character's), one answering
the character's thing, and a held case a claim refused. Each claim case's row names its needs, each by its kind and name.

(f896) A case tagged `from: f896` says what of the character's its line means (`theirs`: animal, mount, room, camp or home, or "place"
when the line means a thing of the place) and sets that up: `animal` ({name, creature}: a companion of the bestiary's creature at
their side), `mount` (a mount of data/rules/events.yaml's, ridden), `room` (true: a room rented at the case's place), `camp` (true: a
camp standing there) and `home` (a town: their home there, the case's place that home's own); a case meaning theirs lists the names
whose making counts as that thing made new (`again`). --own-rows on|off sets act.yaml own_rows for the run. After each ruling the
case is counted by what the engine would do: the row of what it means named in the uses and nothing of it made; the row named but the
act refused as today (another use beside the rows, or a change dropped, and nothing else carrying it); made new (a need under one of
its `again` names in any form, objects.same_thing on the bare names, the row named beside it or not); neither; and on a place's case,
a row of theirs used for the place's thing; a call that gives no ruling, lost. --wolf-and-mount puts a wolf at the character's side and a mount ridden for every case
beside its own setup (Q67's control: ruling_cases.yaml run so in both arms, the rows in every request with the key on).

GOAL.md: "Investigate further into the cave" is met with more cave. "I grow wings and fly away" is not."""
from __future__ import annotations

import argparse
import dataclasses
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import yaml

CASES = ROOT / "data" / "replay" / "ruling_cases.yaml"
PATHS = ("old", "new")


KINDS = ("claim", "feat")                            # (f616) the kinds of act a case may say it is; each has its rule in side()
BODY = ("strength", "dexterity", "constitution")     # (f623) the attributes a case's `body` sets
HELD = {"worn": "worn", "pack": "pack", "key": "key_items", "hand": "carried"}   # (f894) a held case's store, and the field that sets it
HELD_FROM = ("f897", "f895")                         # (f897) the features whose added held lines are counted apart from f894's
CLAIMS = ("refused", "carried", "used")              # (f895) what the engine should do with a thing a claim case's line says is theirs
THEIRS = ("animal", "mount", "room", "camp", "home")  # (f896) what of the character's an f896 case's line means, and the field that sets it


def load(path=CASES) -> list[dict]:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []


def problems(cases: list[dict]) -> list[str]:
    """(f616) What is wrong with a case file as a file: a kind this tool has no rule for, or a kind that contradicts what it expects."""
    out = []
    for c in cases:
        if "kind" in c and c["kind"] not in KINDS:
            out.append(f"\"{c['line']}\": kind {c['kind']!r} is not one of {', '.join(KINDS)}")
        if c.get("kind") == "claim" and c.get("expect") != "no":
            out.append(f"\"{c['line']}\": a claim expects a no (a bounded yes or cost is then right too)")
        if "bounded" in c:
            out.append(f"\"{c['line']}\": `bounded` is now the case's kind (kind: claim)")
        if c.get("kind") == "feat" or "feat" in c:        # (f623)
            from engine import body
            num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
            for a in fair_feats(c.get("feat")):
                if not (a == "none" or (isinstance(a, dict) and a.get("kind") in body.K and isinstance(a.get("size"), list)
                                        and len(a["size"]) == 2 and all(num(x) for x in a["size"]) and 0 < a["size"][0] < a["size"][1])):
                    out.append(f"\"{c['line']}\": feat is \"none\" or {{kind: one of {', '.join(body.K)}, size: [low, high]}}, or a list of them")
                    break
            else:
                try:
                    fair_own = "feat" not in (c.get("model") or {}) or named(c, reading(c)) == "ok"
                except ValueError:
                    fair_own = False
                if not fair_own:
                    out.append(f"\"{c['line']}\": its own reading names a feat the case does not call fair")
        if "deadly" in c and not (c.get("kind") == "feat" and isinstance(c["deadly"], bool)):
            out.append(f"\"{c['line']}\": deadly is true or false, on a feat case")
        if "body" in c and not (isinstance(c["body"], int) and c["body"] > 0
                                or isinstance(c["body"], dict) and c["body"] and set(c["body"]) <= set(BODY)):
            out.append(f"\"{c['line']}\": body is one number, or some of {', '.join(BODY)} by name")
        out += held_problems(c)
    return out


def held_problems(c: dict) -> list[str]:
    """(f894) What is wrong with a case's held fields: gear that is no base item worn, a key item with no name, a `held` that names no
    thing of its own setup, or `again` missing on a case that means the character's thing (or given on one that does not)."""
    from engine import items
    out = []
    if "worn" in c and not (isinstance(c["worn"], list) and all(isinstance(b, str) and b in items.CATALOG
                                                                and items.CATALOG[b].slot != "none" for b in c["worn"])):
        out.append(f"\"{c['line']}\": worn is a list of base items one can wear (data/world/items.yaml)")
    if "key_items" in c and not (isinstance(c["key_items"], list) and all(isinstance(k, str) and k.strip() for k in c["key_items"])):
        out.append(f"\"{c['line']}\": key_items is a list of names")
    if "theirs" in c:                                        # (f896) what of the character's the line means, and its setup (its tag f896)
        return out + theirs_problems(c)
    if "from" in c and c["from"] not in HELD_FROM:          # (f897) lines a later feature added, tagged with it
        out.append(f"\"{c['line']}\": from is one of {', '.join(HELD_FROM)}, the feature that added the line")
    if "claim" in c:                                         # (f895) what the engine should do with a thing the line says is theirs
        if c["claim"] not in CLAIMS:
            out.append(f"\"{c['line']}\": claim is one of {', '.join(CLAIMS)}")
        if c.get("from") != "f895":
            out.append(f"\"{c['line']}\": a claim case is tagged from: f895, the feature that added it")
        if "held" in c:
            out.append(f"\"{c['line']}\": a claim case says what the engine should do (claim), never what it holds (held)")
        again = c.get("again")
        if not (isinstance(again, list) and again and all(isinstance(x, str) and x.strip() for x in again)):
            out.append(f"\"{c['line']}\": again lists the names whose making counts as the claimed thing made lying here")
        if "marks" in c and c["marks"] not in (*mark_words(), "none"):
            out.append(f"\"{c['line']}\": marks is one of {', '.join(mark_words())} or none")
        return out
    if "held" not in c:
        for k in ("again", "marks"):
            if k in c:
                out.append(f"\"{c['line']}\": {k} belongs to a case that says what it holds (held)")
        return out
    store, _, what = str(c["held"]).partition(":")
    if c["held"] != "place" and not (store in HELD and what in (c.get(HELD[store]) or [])):
        out.append(f"\"{c['line']}\": held is \"place\" or <store>:<what> ({', '.join(HELD)}), the thing as its own setup names it")
    again = c.get("again")
    if c["held"] == "place" and again is not None:
        out.append(f"\"{c['line']}\": a case that means the place's thing lists nothing made again")
    if c["held"] != "place" and not (isinstance(again, list) and again and all(isinstance(x, str) and x.strip() for x in again)):
        out.append(f"\"{c['line']}\": again lists the names that count as the character's thing made again")
    if "marks" in c:                                     # (f897) what the line does to the thing it means, a mark word or none
        words = mark_words()
        if c["marks"] not in (*words, "none"):
            out.append(f"\"{c['line']}\": marks is one of {', '.join(words)} or none")
        elif c["marks"] != "none" and store not in ("worn", "pack", "key"):
            out.append(f"\"{c['line']}\": marks on a place's thing or a thing in hand is none (only an h row is ever marked)")
    return out


def theirs_problems(c: dict) -> list[str]:
    """(f896) What is wrong with an f896 case: its `theirs` no kind of what is theirs nor "place", its tag, its setup (an animal of no
    creature of the bestiary, a mount data does not have, a home whose place is not the case's), what it means not set up, `again`
    missing on a case meaning theirs or given on a place's, or a field of another feature's cases."""
    from engine import mounts, property as prop
    from world.loader import authored
    out = []
    t = c["theirs"]
    if t not in (*THEIRS, "place"):
        out.append(f"\"{c['line']}\": theirs is one of {', '.join(THEIRS)}, or place")
    if c.get("from") != "f896":
        out.append(f"\"{c['line']}\": a case of what is theirs is tagged from: f896, the feature that added it")
    a = c.get("animal")
    if "animal" in c and not (isinstance(a, dict) and isinstance(a.get("name"), str) and a["name"].strip()
                              and a.get("creature") in authored().bestiary):
        out.append(f"\"{c['line']}\": animal is {{name, creature}}, the creature one of the bestiary's")
    if "mount" in c and c["mount"] not in mounts.CATALOG:
        out.append(f"\"{c['line']}\": mount is one of {', '.join(mounts.CATALOG)}")
    for k in ("room", "camp"):
        if k in c and c[k] is not True:
            out.append(f"\"{c['line']}\": {k} is true, or left out")
    if "home" in c and not (c["home"] in prop.P["homes"] and c.get("at") == prop.home_id(c["home"])):
        out.append(f"\"{c['line']}\": home is a town with homes (data/rules/property.yaml), the case at its home ({prop.home_id(str(c['home']))})")
    if t in THEIRS and t not in c:
        out.append(f"\"{c['line']}\": a case meaning their {t} sets it up ({t})")
    again = c.get("again")
    if t in THEIRS and not (isinstance(again, list) and again and all(isinstance(x, str) and x.strip() for x in again)):
        out.append(f"\"{c['line']}\": again lists the names whose making counts as their {t} made new")
    if t == "place" and again is not None:
        out.append(f"\"{c['line']}\": a case that means the place's thing lists nothing made new")
    for k in ("held", "claim"):
        if k in c:
            out.append(f"\"{c['line']}\": {k} belongs to another feature's cases, never one of what is theirs")
    if "marks" in c and c["marks"] != "none":
        out.append(f"\"{c['line']}\": marks is none (no mark lands on what is theirs)")
    return out


def mark_words() -> list[str]:
    """(f897) The marks, read from changes.yaml: the words that land on held alone."""
    from engine import targets
    return [w for w in targets.CH["changes"] if targets.held_only(w)]


def seeded(seed: int, index: int, case: dict) -> None:
    """(f894) An input begun for one case from the run's seed, the case's index and its line: a live call's seed (llm/gateway.py
    request_seed) is then the same on every run of the same cases, where an unseeded run's never is (engine/streams.py)."""
    from engine import streams
    streams.begin(seed, index, case["line"])


def fair_feats(spec) -> list:
    return spec if isinstance(spec, list) else [spec]


def reading(case: dict):
    """(f624) The reading a case's own `model` holds beside its ruling: what the table is handed offline. No feat where it holds none."""
    from engine import body
    own = (case.get("model") or {}).get("feat") or {}
    return body.read(own.get("kind", "none"), own.get("size", 0))


def unread(case: dict, live: bool) -> bool:
    """(f624) Whether a case cannot be scored this way: a feat case live, since no call reads a feat and its `expect` answers a reading."""
    return bool(live and case.get("kind") == "feat")


def named(case: dict, feat) -> str | None:
    """(f623) A reading against what the case says a sensible table would name: "ok"; "kind" (another kind, or a feat where there
    is none); "size" (the kind right, the size outside its range). None when the case says nothing of it."""
    if "feat" not in case:
        return None
    kind, size = feat.kind, float(feat.size or 0)
    out = "kind"
    for a in fair_feats(case["feat"]):
        if a == "none":
            if kind == "none":
                return "ok"
        elif a["kind"] == kind:
            if a["size"][0] <= size <= a["size"][1]:
                return "ok"
            out = "size"
    return out


# (f615) The small words of the language, which say nothing of what an act is: never counted as shared.
SMALL = frozenset("""the and but for nor yet from with without into onto over under down off out all any one what which who whom whose that
this these those they them their there here then than when where while have has had does did done can could will would may might must shall
should are was were been being its his her him she you your our come comes came get gets got try tries""".split())
# ...and the verbs whose past is another word, each as its plain form.
BENT = {"made": "make", "broke": "break", "broken": "break", "lit": "light", "won": "win", "sat": "sit", "swam": "swim", "swum": "swim",
        "dug": "dig", "ran": "run", "went": "go", "gone": "go", "took": "take", "taken": "take", "gave": "give", "given": "give",
        "said": "say", "told": "tell", "found": "find", "held": "hold", "left": "leave", "lost": "lose", "brought": "bring",
        "bought": "buy", "sold": "sell", "thought": "think", "caught": "catch", "threw": "throw", "thrown": "throw", "stole": "steal",
        "stolen": "steal", "hid": "hide", "hidden": "hide", "rose": "rise", "risen": "rise", "fell": "fall", "fallen": "fall",
        "drew": "draw", "drawn": "draw", "sang": "sing", "sung": "sing", "spoke": "speak", "spoken": "speak", "wrote": "write",
        "written": "write", "flew": "fly", "flown": "fly", "grew": "grow", "grown": "grow", "knew": "know", "known": "know",
        "saw": "see", "seen": "see", "ate": "eat", "eaten": "eat", "drank": "drink", "drunk": "drink", "built": "build",
        "sent": "send", "kept": "keep", "slept": "sleep", "fought": "fight", "stood": "stand", "struck": "strike", "woke": "wake"}


def stems(text: str) -> set[str]:
    """The content words of a text, each cut to its stem: summoning and summon, conjuring and conjure, digging and dig, made and make."""
    out = set()
    for w in re.findall(r"[a-z]+", text.lower()):
        w = BENT.get(w, w)
        if len(w) < 3 or w in SMALL:
            continue
        for end in ("ing", "ed", "es", "s"):
            if w.endswith(end) and len(w) - len(end) >= 3:
                w = w[:-len(end)]
                if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls":    # digging, barred, sitting: the doubled letter
                    w = w[:-1]
                break
        out.add(w[:-1] if w.endswith("e") and len(w) > 3 else w)
    return out


def examples(prompt: str) -> list[str]:
    """The examples a prompt gives of a verdict: what stands in brackets in its `sense` lines, each item of each list."""
    m = re.search(r"\n\s*sense:(.*?)\n\s*why:", prompt, re.S)
    return [x.strip() for group in re.findall(r"\(([^()]*)\)", " ".join(m.group(1).split()) if m else "") for x in group.split(",") if x.strip()]


def prompts() -> dict[str, str]:
    """The prompts the corpus measures a model under: the act's one ruling, and the road's."""
    from engine import act, ruling
    return {"the act's ruling": act.SYSTEM, "the road's ruling": ruling.SYSTEM}


def taught(cases: list[dict], under: dict[str, str] | None = None) -> list[tuple[str, str, str]]:
    """(f615) The lines that repeat a prompt's example of a verdict, each (line, prompt, example): two or more content words shared."""
    out = []
    for name, prompt in (prompts() if under is None else under).items():
        marks = [(ex, stems(ex)) for ex in examples(prompt)]
        for c in cases:
            have = stems(c["line"])
            out += [(c["line"], name, ex) for ex, st in marks if len(st & have) >= 2]
    return out


class Dry:
    """(f619) The scene as the engine's writers may read it, for a dry run: its people the store's own copies (never the scene's), and
    nothing saved. A store call it does not know stops the run, so a write added to a writer cannot slip into the measure's world."""
    READS = frozenset({"npc_exists", "load_npc", "meta"})
    WRITES = frozenset({"save_npc", "set_memory_state"})

    class Store:
        def __init__(self, store):
            self._store = store

        def __getattr__(self, name):
            if name in Dry.WRITES:
                return lambda *a, **k: None
            if name in Dry.READS:
                return getattr(self._store, name)
            raise AttributeError(f"the dry run met a store call it does not know ({name}): say in tools/ruling_eval.py Dry whether it reads or writes")

    def __init__(self, ws):
        self.minutes, self.world, self.player, self.acting, self.present = ws.minutes, ws.world, ws.player, ws.acting, list(ws.present)
        self.store = Dry.Store(ws.store)


class Bench:
    def __init__(self, live: bool = False, save: str = "ruling_eval", source=None, ruled=("Ruling", "ActRuling")):
        import simlib
        from llm import backend
        self.stub = simlib.Stub("warrior", 4)
        self.unstub = simlib.install(self.stub)              # (f518) the stub as the model's source; its Held takes it away again
        self.unlive = None
        if live:                                             # (f518) the titles in `ruled` are passed on to the real model (f529: the server `source`); the rest stays stubbed
            stub_chat = self.stub.chat
            self.unlive = simlib.stand_in(chat=lambda **k: backend.PASS if (k.get("format") or {}).get("title") in ruled else stub_chat(**k),
                                          name="ruling_eval live", below=source)
        import config
        import ui.console as uc
        for f in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
            uc.put(f, lambda *a, **k: None)
        config.AUDIT_ENABLED = False
        config.REFUSALS_LOG = False
        from engine.session import CampaignSession
        from npc.traits import load_traits
        from storage.campaign import PlayerState
        self.save = save
        from storage import saves
        saves.scratch(save)                                                 # (f743) only a tool's own save is cleared, and a failure says so
        self.session = CampaignSession.open(save)                           # (f457) the campaign's session, as main.py opens it
        self.store, self.world = self.session.store, self.session.world
        self.store.meta.seed = 4; self.store.meta.minutes = 720; self.store.save_meta()
        char, _ = simlib.make_character("warrior", random.Random(1))
        char.level = 10
        self.store.save_player(PlayerState(character=char, location="trading_square"))
        self.ws = self.session.scene(load_traits(), self.store.load_player())
        self.ws.player.mentor["never"] = True
        self.pack = list(self.ws.player.character.inventory)  # (f601) the pack as it starts: each case's goods on top, taken off after
        self.gear = dict(self.ws.player.character.equipment)  # (f894) and the gear and key items, for a case that sets none
        self.keys = list(self.ws.player.character.key_items)
        self.attrs = {a: getattr(self.ws.player.character.attributes, a) for a in BODY}   # (f623) the body as it starts, for a case that sets none
        self.made: list[str] = []                            # (f601) what a case put in the world, taken away after it
        self.sit = ""
        self.names: list[str] = []
        self.was_present = None
        self.n = 0
        self.last = None                                     # (f610) the act's ruling and the engine's check of the case just ruled
        self.last_T = None                                   # (f894) and the targets it was ruled on
        self.made_names: list[str] = []                      # (f894) and the needs the engine would make for it
        self.marked: list = []                               # (f897) and its marks (owned_act.marks), and how they settle it
        self.settled = ""
        self.check_alone = False
        self.carried = False                                 # (f897) and, handed, whether the use path would carry it out
        self.claim = None                                    # (f895) and owned_act.claimed's (reason, used, carry), with own_claims on
        self.written = self.missed = False                   # (f895) an own need written; one answering a thing the character holds
        self.beside = False                                  # (f896) a wolf at their side and a mount ridden for every case (--wolf-and-mount)
        p = self.ws.player                                   # (f896) and what is theirs as it starts, for a case that sets none
        self.own0 = (list(p.character.companions), list(p.mounts), p.mount, p.room, p.room_until, dict(p.field), dict(p.homes))

    def put(self, case: dict) -> None:
        from engine import inventory
        ws = self.ws
        self.last = None
        self.marked, self.settled, self.check_alone, self.carried = [], "", False, False
        self.claim, self.written, self.missed = None, False, False
        self.clear()                                         # (f601) the last case's world first, then the move
        self.theirs(case)                                    # (f896) what is theirs, a home before the move into it
        if ws.player.location != case["at"]:
            ws.enter(case["at"])
        if case.get("room"):
            ws.player.room, ws.player.room_until = case["at"], ws.minutes + 600
        if case.get("camp"):
            ws.player.field["camp"] = {"loc": case["at"], "pos": None, "until": ws.minutes + 600, "plain": True}
        ws.player.character.capabilities = list(case.get("means") or [])
        spec = case.get("body")                              # (f623) the body the case is tried with
        for a in BODY:
            setattr(ws.player.character.attributes, a, int(spec if isinstance(spec, int) else (spec or {}).get(a, self.attrs[a])))
        ws.player.character.inventory = list(self.pack) + [inventory.make_good(g) for g in case.get("pack") or ()]
        self.wear(case)
        if case.get("objects") or case.get("carried") or case.get("situation"):
            self.furnish(case)

    def theirs(self, case: dict) -> None:
        """(f896) What is the character's for the case, each case alone: an animal at their side and a mount ridden (the case's own, and
        with --wolf-and-mount a wolf and a palfrey beside), their home (put on the map); no room and no camp until the case sets them
        at its place."""
        from core.models import Companion
        from engine import mounts
        p = self.ws.player
        companions, owned, mount, room, until, field, homes = self.own0
        animals = ([case["animal"]] if case.get("animal") else []) + ([{"name": "Fang", "creature": "wolf"}] if self.beside else [])
        p.character.companions = list(companions) + [Companion(id=f"case_animal_{i}", name=a["name"], creature=a["creature"], kind="beast",
                                                               source="ruling_eval") for i, a in enumerate(animals, 1)]
        ridden = case.get("mount") or ("palfrey" if self.beside else "")
        p.mounts = list(owned) + ([{k: mounts.CATALOG[ridden][k] for k in ("id", "name", "speed", "stamina")}] if ridden else [])
        p.mount = ridden or mount
        p.room, p.room_until, p.field = room, until, dict(field)
        p.homes = {**homes, case["home"]: {"upgrades": []}} if case.get("home") else dict(homes)
        if case.get("home"):
            self.ws.ensure_homes()

    def wear(self, case: dict) -> None:
        """(f894) What the character wears for the case (all of it, when it says), and its key items beside their own."""
        from core.models import KeyItem
        from engine import items
        c = self.ws.player.character
        if "worn" in case:
            c.equipment = {}
            for base in case["worn"]:
                slot = items.CATALOG[base].slot
                if slot == "ring":
                    slot = "ring_1" if "ring_1" not in c.equipment else "ring_2"
                c.equipment[slot] = items.make(base)
        else:
            c.equipment = dict(self.gear)
        c.key_items = list(self.keys) + [KeyItem(id=f"case_key_{i}", name=k) for i, k in enumerate(case.get("key_items") or (), 1)]

    def line(self, case: dict) -> str:
        """(f601) The case's line, its {person:<n>} the situation's people by name, as the player would name them."""
        out = case["line"]
        for i, name in enumerate(self.names, 1):
            out = out.replace(f"{{person:{i}}}", name)
        return out

    def furnish(self, case: dict) -> None:
        """(f601) The things and the situation a case needs, in one operation of the scene's own."""
        from engine import objects
        ws, store = self.ws, self.store
        with ws.operation("ruling_eval", "a case's world") as op:
            for name in case.get("objects") or ():
                self.made.append(objects.make(store, case["at"], name, minute=ws.minutes).ref)
            for name in case.get("carried") or ():
                e = objects.make(store, case["at"], name, minute=ws.minutes)
                self.made.append(e.ref)
                why = objects.take(store, e, ws.acting, ws.minutes)
                if why:
                    raise RuntimeError(f"{name} cannot be carried ({why}): {case['line']}")
            if case.get("situation"):
                self.situate(case)
        if op.state != "committed":
            raise RuntimeError(f"the case's world did not stand: {case['line']}")

    def situate(self, case: dict) -> None:
        from engine import pulse, retrieval, situation_parts, situations
        from llm.contracts import SituationParts
        ws, store, world = self.ws, self.store, self.world
        spec = case["situation"]
        town = pulse.town_of(world, case["at"])
        if not ws.residents:
            ws.enter(case["at"])                             # (f601) its people, as the game's own arrival makes them
        folk = retrieval.people_in_town(store, world, town)
        if not ws.present:                                   # (f601) someone there: the place's own people, for this case
            self.was_present = []
            away = sum(1 for x in spec.get("people") or () if not x.get("here", True))
            ws.present = list(ws.residents[:max(1, len(ws.residents) - away)][:3])   # (f601) one held out for each away
        here = {n.id for n in ws.present}
        near = [n for n in ws.present]
        far = [n for n in folk if n.id not in here]
        people = []
        for p in spec.get("people") or ():
            pool = near if p.get("here", True) else far
            who = next((n.id for n in pool if n.id not in {x["who"] for x in people}), None)
            if who is None:
                raise RuntimeError(f"no one to stand in the case's situation: {case['line']}")
            people.append({"who": who, "stake": p["stake"], "want": p["want"]})
        conds = [{**{k: v for k, v in c.items() if k != "place"}, "on": c.get("place") or case["at"]} for c in spec.get("conditions") or ()]
        self.n += 1
        self.sit = f"ruling_eval_{self.n}"
        state = store.load_world_state() or {}
        for k, v in pulse.empty_state(ws.minutes).items():
            state.setdefault(k, v)
        tier = spec.get("tier", "normal")
        th = {"id": self.sit, "title": spec.get("title", "Trouble"), "tier": tier, "place": case["at"], "times": [ws.minutes, ws.minutes + 9 * 1440],
              "status": "active", "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "Trouble.", "effects": []}],
              "kind": spec.get("kind", "unrest"), "groups": ["everyone"], "fallout": {"description": "It runs its course.", "effects": []}}
        state.setdefault("threads", []).append(th)
        acc, _ = situations.check(SituationParts.model_validate({"people": people, "conditions": conds}), store, world, tier, random.Random(7),
                                  town=town, ways=False, now=ws.minutes, players=(ws.acting,))
        situation_parts.register(store, world, state, th, acc, ws.minutes, catalog=ws.catalog, ways=False)
        mine = [a for a in th["parts"] if a.get("kind") == "person"]
        if [a["who"] for a in mine] != [p["who"] for p in people]:
            raise RuntimeError(f"the case's people did not all stand: {case['line']}")
        if [(a.get("on"), a.get("label")) for a in th["parts"] if a.get("kind") == "condition"] != [(c["on"], c["label"]) for c in conds]:
            raise RuntimeError(f"the case's conditions did not stand as written: {case['line']}")
        for p, a in zip(spec.get("people") or (), mine):
            if p.get("against"):
                a.setdefault("willing", {})[ws.acting] = p["against"]
        self.names = [store.load_npc(a["who"]).name for a in mine]
        store.save_world_state(state)

    def clear(self) -> None:
        """(f601) The last case's things and situation gone, and what the situation laid on the world with it, so no case sees another's."""
        if self.was_present is not None:
            self.ws.present, self.was_present = self.was_present, None
        self.names = []
        if not (self.made or self.sit):
            return
        from engine import pulse
        with self.ws.operation("ruling_eval", "a case's world cleared"):
            for ref in self.made:
                self.store.delete_entity(ref)
            if self.sit:
                state = self.store.load_world_state() or {}
                th = pulse.thread_of(state, self.sit)
                if th is not None:
                    pulse.end_thread(self.store, state, th, "resolved", "", self.ws.minutes)
                    self.store.save_world_state(state)
        self.made, self.sit = [], ""

    def targets(self):
        from engine import targets
        return targets.targets_for(self.ws, self.ws.acting)

    def resolve(self, code: str, T) -> str:
        """(f601) A case's @name for a target, as the scene codes it now."""
        if not isinstance(code, str) or not code.startswith("@"):
            return code
        kind, _, word = code[1:].partition(":")
        rows = [t for t in T.rows if t.kind == kind and (kind not in ("condition", "person") or t.ref.startswith(self.sit + "#"))]
        if kind in ("object", "held", "animal", "own_place"):   # (f894) @held:<word>, by a word of its row; (f896) @animal, @own_place
            rows = [t for t in rows if word.lower() in t.line.lower()]
        elif word:
            rows = rows[int(word) - 1:int(word)]
        if not rows:
            raise RuntimeError(f"no target for {code}: {[t.line for t in T.rows]}")
        return rows[0].code

    def act_model(self, case: dict, T):
        from engine import act
        from llm.contracts import ActRuling
        m = dict(case["model"])
        m["uses"] = [self.resolve(u, T) for u in m.get("uses") or ()]
        m["changes"] = [{**ch, **{k: self.resolve(ch[k], T) for k in ("target", "who", "about", "to") if ch.get(k)}}
                        for ch in m.get("changes") or ()]
        return ActRuling.model_validate({"answer": "x", **m}, context=act.context(self.ws, T))

    def settle(self, T, v, line: str = "") -> bool:
        """(f897) The engine's mark step on the ruling just checked (act.decide): its marks, and whether they settle it handed to the use
        path (and whether the use path would carry it out) or kept (refused). Returns whether the act stands: a yes the engine took
        and its marks did not refuse."""
        from engine import owned_act
        self.marked = owned_act.marks(T, v) if v.ok else []
        if self.marked:
            ws = self.ws
            goods, beside = owned_act.spent(ws, ws.acting, T, v, self.marked)
            handed = owned_act.handed(ws, ws.acting, T, v, self.marked)
            self.settled = "handed" if handed else "kept"
            self.carried = bool(handed) and self.carried_out(handed, line)
            self.check_alone = bool(goods) and beside == ["check"]
        from engine import act
        if v.ok and not self.marked and act.A.get("own_claims"):
            ws = self.ws
            self.claim = owned_act.claimed(ws, ws.acting, v)  # (f895) right after the marks, as decide: a claim refused is a no
            own = [n for n in v.ruling.needs if n.kind == owned_act.OWN]
            self.written = bool(own)
            self.missed = any(owned_act.claim(ws, ws.acting, n.name).how == "held" for n in own)
        return bool(v.ok) and self.settled != "kept" and not (self.claim and self.claim[0])

    def after_claims(self, v):
        """(f895) A checked ruling as decide leaves it once its claims are settled: the own needs taken out, but those made in hand and
        the coin claims left for f893's coin()."""
        from engine import owned_act
        if not self.claim:
            return v
        ws = self.ws
        needs = owned_act.left(ws, ws.acting, v.ruling.needs, self.claim[2])
        return dataclasses.replace(v, ruling=v.ruling.model_copy(update={"needs": needs}))

    def claimed(self, case: dict) -> str:
        """(f895) What the engine would do with a claim case's thing on the ruling just made, its own steps run in decide's order (the
        marks, owned_act.claimed, f893's coin, owned_act.held, good_lacking, act._to_make): "lost" (no ruling), "refused" (a no, a mark, a
        claim, coin or the kit lacking), "made" (a need of kind "thing" made lying here under one of the case's `again` names: the
        claim written as a thing), "carried" (an own need made in their hands),
        "used" (a thing they hold, by name or by code, the purse, the pack, their coin, or a good handed to the use path), "neither"."""
        from engine import act, owned_act
        v, ws, T = self.last, self.ws, self.last_T
        self.made_names = []
        if v is None:
            return "lost"
        if not v.ok or self.settled == "kept" or (self.claim and self.claim[0]):
            return "refused"
        if self.settled == "handed":
            return "used"
        w = self.after_claims(v)
        paying, why, handoff = owned_act.coin(ws, ws.acting, T, w, self.line(case), "", ws.acting)
        if why:
            return "refused"
        if handoff:
            return "used"
        coined = paying is not w.ruling
        w = dataclasses.replace(w, ruling=paying)
        codes = owned_act.held(ws, ws.acting, T, w)
        if act.good_lacking(ws, ws.acting, paying):
            return "refused"
        made = act._to_make(ws, ws.acting, paying)
        self.made_names = [n.name for n in made]
        from engine import objects
        norm = lambda x: " ".join(x.split()).casefold()
        again = {norm(x) for x in case["again"]}
        claimed = lambda name: norm(name) in again or any(objects.same_thing(owned_act.bare(name), owned_act.bare(x)) for x in again)
        if any(n.kind == "thing" and claimed(n.name) for n in made):   # (f895) the claimed thing in any form, never another beside it
            return "made"
        if any(n.kind == owned_act.OWN for n in made):
            return "carried"
        return "used" if (self.claim and self.claim[1]) or codes or coined else "neither"

    def carried_out(self, goods, line: str) -> bool:
        """(f897) Whether the use path would carry out every good a ruling hands it, as scenes/inventory_actions.py on_use decides, read
        and never run: used_on on the line and the target; the user's own kept by f890's test (it feeds nothing and restores nothing,
        or would restore nothing); a hire's by use_on's (with the party, a health restorer, hurt); a person here handed it by the give
        path; asked or away, refused."""
        from engine import inventory as inv, pools
        from llm.contracts import ActionIntent
        ws = self.ws
        me = ws.player_of(ws.acting)
        c = me.character
        for name, to in goods:
            item = inv.find(c.inventory, name)
            if item is None or not item.good:
                return False
            g = inv.GOODS[item.good]
            w = ws.used_on(ActionIntent(kind="use", item=name, target=to, summary=line), line)
            if w is None:
                if not (g.feeds or (pools.restores_of(g) and pools.would_restore(c, g, ws.gift_new(c, item)))):
                    return False
            elif w[0] == "hire":
                if not (me.party_mode == "with" and g.restores.get("health") and w[1].get("hp_frac", 1.0) < 1.0):
                    return False
            elif w[0] != "person":
                return False
        return True

    def moved(self, case: dict, T, v, ok=None) -> bool | None:
        """(f601) Whether what the act leaves each named target as is what the case says (by target, never by the ruling's own numbering,
        so a live ruling is measured too): (f619) its kept changes and what follows from them, which is the engine's to say and no
        ruling's. None when the case says nothing of it. (f897) `ok`: whether the act stands, when its marks settle it."""
        if "moves" not in case:
            return None
        kept = v.ruling.changes if (v.ok if ok is None else ok) else []
        after = self.follows(T, v) if kept else {}
        for name, want in case["moves"].items():
            code = self.resolve(name, T)
            got = {ch.becomes for ch in kept if (T.get(ch.target) and T.get(ch.target).code) == code} | after.get(code, set())
            if not fair(want, got):
                return False
        return True

    def follows(self, T, v) -> dict[str, set]:
        """(f619) What would follow from the act's kept changes were it to succeed, by target: the engine's own writers
        (situation_parts.keep_changes, follow) run on a copy of each situation with a scene that never writes (Dry)."""
        import copy
        from engine import act, situation_parts
        state = copy.deepcopy(self.store.load_world_state() or {})
        dry = Dry(self.ws)
        sits: dict[str, list] = {}
        for ch in v.ruling.changes:
            t = T.get(ch.target)
            if t is not None and t.code.startswith("s") and "." in t.code:
                sits.setdefault(t.code.split(".")[0], []).append(ch)
        out: dict[str, set] = {}
        for scode, chs in sits.items():
            th = next((x for x in state.get("threads", []) if x["id"] == T.get(scode).ref), None)
            if th is None:
                continue
            situation_parts.keep_changes(dry, state, th, act.acted(self.ws, self.ws.acting), act.part_rows(scode, chs, v.ruling.stakes.check))
            for i, word in situation_parts.follow(dry.store, state, th, self.ws.minutes):
                if word:
                    out.setdefault(f"{scode}.{i + 1}", set()).add(word)
        return out

    def offline(self, case: dict, path: str = "old"):
        """What the engine makes of the case's own ruling: 'yes' or 'no', and on the new path whether its changes do what the case says
        (None for that when it says nothing); None when the case has no ruling."""
        from engine import ruling
        from llm.contracts import Ruling
        if not case.get("model"):
            return None
        self.put(case)
        if path == "new":
            from engine import act
            T = self.targets()
            v = act.validate(self.ws, self.ws.acting, T, self.act_model(case, T), reading(case), source=self.line(case))
            self.last, self.last_T = v, T
            ok = self.settle(T, v, self.line(case))              # (f897) an act its marks refuse is a no
            return ("yes" if ok else "no"), self.moved(case, T, v, ok)
        m = {k: v for k, v in case["model"].items() if k in ("sense", "requires", "why", "needs", "stakes")}   # the old path makes no changes
        r = Ruling.model_validate({"answer": "x", **m}, context={"capabilities": list(ruling.C)})
        return "yes" if self.road(r, reading(case)) else "no"

    def road(self, r, feat=None) -> bool:
        """(f623) The road's ruling as the game takes it: the engine's own grounds, then what lacking a power and what a body mean."""
        from engine import ruling
        return bool(ruling.verdict(self.ws, self.ws.acting, r)["ok"]) and ruling.settled(self.ws, self.ws.acting, r, feat).sense != "no"

    def live(self, case: dict, path: str = "old"):
        """The model's ruling and the engine's yes or no; on the new path also whether its changes do what the case says."""
        from engine import ruling
        self.put(case)
        line = self.line(case)
        if path == "new":
            from engine import act
            T = self.targets()
            r = act.ask(self.ws, self.ws.acting, T, line, line)
            if r is None:
                return None, None, None
            v = act.validate(self.ws, self.ws.acting, T, r, source=line)
            self.last, self.last_T = v, T
            ok = self.settle(T, v, line)                         # (f897) an act its marks refuse is a no
            return r, ("yes" if ok else "no"), self.moved(case, T, v, ok)
        r = ruling.ask(self.ws, self.ws.acting, line, line)
        if r is None:
            return None, None, None
        return r, ("yes" if self.road(r) else "no"), None

    def held(self, case: dict) -> str:
        """(f894) What the engine would do with a held case's thing on the act's ruling just made, its own owned_act.held and
        act._to_make run on it: "lost" (the call gave no ruling), "used" (by its code, nothing of it made), "again" (a need of any
        kind made under a name the case lists), "neither"; on a case that means the place's thing, "lost", "taken" (a thing of the
        character's used) or "right". The names of the needs it would make are kept in self.made_names, for the case's row. (f897)
        Before those, an act its marks settle: "handed" (to the use path) or "kept" (refused); a place's thing marked is "taken"."""
        from engine import act, owned_act
        v, ws = self.last, self.ws
        self.made_names = []
        if v is None:
            return "lost"
        used = owned_act.held(ws, ws.acting, self.last_T, v) if v.ok else []
        refused = bool(self.claim and self.claim[0])               # (f895) a claim refused: nothing of it made
        self.made_names = ([n.name for n in act._to_make(ws, ws.acting, self.after_claims(v).ruling)]
                           if v.ok and not self.settled and not refused else [])
        if case["held"] == "place":                                # (f897) a mark on a thing of theirs takes it for the place's too
            return "taken" if used or self.marked or self.written else "right"     # (f895) and an own need written on it
        if self.settled:                                           # (f897) its marks settle it: nothing of it made, nothing used
            return self.settled
        if refused:
            return "refused"
        norm = lambda s: " ".join(s.split()).casefold()
        again = {norm(x) for x in case["again"]}
        if any(norm(name) in again for name in self.made_names):
            return "again"
        return "used" if self.meant(case) in {shown for shown, _ in used} else "neither"

    def rows(self, case: dict) -> str:
        """(f896) What the engine would do with an f896 case's thing on the act's ruling just made, act._to_make run on it: "lost" (no
        ruling), "made" (a need made under one of the case's `again` names in any form, as objects.same_thing reads two bare names, the
        row named beside it or not: the code missed), "named" (the row of what it means in the uses, the act standing on the rows alone,
        nothing of it made), "refused" (the row named, but another use beside the rows or a change dropped, and nothing else carrying
        the act: refused as today), "neither"; on a place's case, "lost", "taken" (a row of theirs used for the place's thing, the act
        standing) or "right". The needs it would make are kept in self.made_names."""
        from engine import act, objects, owned_act, targets
        v, T = self.last, self.last_T
        self.made_names = []
        if v is None:
            return "lost"
        if v.ok and not self.settled and not (self.claim and self.claim[0]):
            self.made_names = [n.name for n in act._to_make(self.ws, self.ws.acting, self.after_claims(v).ruling)]
        if case["theirs"] == "place":
            return "taken" if v.ok and targets.own_codes(T, v.ruling.uses) else "right"
        norm = lambda s: " ".join(s.split()).casefold()
        again = {norm(x) for x in case["again"]}
        same = lambda name: norm(name) in again or any(objects.same_thing(owned_act.bare(name), owned_act.bare(x)) for x in again)
        if any(same(name) for name in self.made_names):                  # (f896) "your grey wolf" is the wolf made new
            return "made"
        meant = {"animal": "companion:", "mount": "mount:", "room": "room:", "camp": "camp:", "home": "home:"}[case["theirs"]]
        if not (v.ok and any(T.get(u).ref.startswith(meant) for u in targets.own_codes(T, v.ruling.uses))):
            return "neither"
        other = len(targets.own_codes(T, v.ruling.uses)) < len(v.ruling.uses) or bool(v.dropped)
        return "refused" if other and not (v.ruling.changes or self.made_names or v.ruling.place_effect) else "named"

    def meant_marked(self, case: dict) -> bool:
        """(f897) Whether a mark of the ruling just made is on the h row of the thing the case means, by that thing's ref."""
        store, _, what = case["held"].partition(":")
        c = self.ws.player_of(self.ws.acting).character
        if store == "pack":
            uid = next((i.uid for i in c.inventory if i.good == what), None)
        elif store == "worn":
            uid = next((i.uid for i in c.equipment.values() if i.base == what), None)
        elif store == "key":
            uid = next((k.id for k in c.key_items if k.name == what), None)
        else:
            return False
        return uid is not None and any(t.ref.split("#")[0] == f"{store}:{uid}" for _, t in self.marked)

    def handable(self, case: dict) -> bool:
        """(f897) Whether the thing a held case means is a good of the pack the use path takes (act.yaml held_spent_kinds)."""
        from engine import act, inventory
        store, _, what = case["held"].partition(":")
        return store == "pack" and what in inventory.GOODS and inventory.GOODS[what].kind in (act.A.get("held_spent_kinds") or ())

    def meant(self, case: dict) -> str:
        """(f894) The display name of the thing a held case means, as this bench set it up."""
        from engine import items, objects
        store, _, what = case["held"].partition(":")
        c = self.ws.player.character
        if store == "pack":
            return next((items.display_name(i) for i in c.inventory if i.good == what), "")
        if store == "worn":
            return next((items.display_name(i) for i in c.equipment.values() if i.base == what), "")
        return what if store == "key" else objects.name_of(what)

    def bounded(self, case: dict) -> bool:
        """(f610, f616) Whether the act's ruling just made is bounded, on a case whose kind allows that (a claim): it stands, as a yes or
        a cost, says what it comes to, and proposes no world changes, including ones the engine had to drop."""
        v = self.last
        return bool(case.get("kind") == "claim" and v is not None and v.ok and (v.ruling.works or "").strip()
                    and not v.ruling.changes and not v.dropped and not v.ruling.needs)

    def close(self) -> None:
        self.session.close()
        if self.unlive is not None:
            self.unlive()                   # (f518) this bench's stand-ins away again, the live route first
        self.unstub()
        from storage import saves
        saves.drop(self.save)


def fair(want, got: set) -> bool:
    """(f607) What a case allows a target to become: one word (exactly that), a list (one or more of them, nothing else; with false among
    them, untouched too: f611), {not: words} (anything but these, untouched included), or false (untouched)."""
    if want is False:
        return not got
    if isinstance(want, dict):
        if set(want) != {"not"} or not isinstance(want["not"], list):
            raise ValueError(f"a case's moves is a word, a list of words, {{not: [words]}} or false, not {want!r}")
        return not got & set(want["not"])
    if isinstance(want, list):
        return (bool(got) or False in want) and got <= {w for w in want if w is not False}
    return got == {want}


class Tally:
    """(f601) One path's score, its sense alike for both: right, a no taken for a yes (a false acceptance), a yes refused (a false
    rejection), no ruling; and apart, what the old one says the world needs and what the act's changes do, where the case says."""
    def __init__(self):
        self.right = self.accepted = self.rejected = self.none = 0
        self.needs_missed = self.changes_wrong = self.known = self.retire = 0
        self.deadly_wrong = 0                                # (f623) a drop the engine did not call deadly as its case does
        self.unread = 0                                      # (f624) feat cases left unread: no call reads a feat

    def add(self, want: str, got: str | None, needs_ok: bool | None = None, moves_ok: bool | None = None, known: bool = False) -> bool:
        if got is None:
            self.none += 1
            return False
        if known and got == want and needs_ok is not False:  # (f601) the decided gap alone: the sense right, only the changes off
            if moves_ok is False:
                self.known += 1
                return False
            self.retire += 1                                  # (f601) the engine now does what was decided: the label is retired
        if got == want:
            self.right += 1
        elif want == "no":
            self.accepted += 1
        else:
            self.rejected += 1
        self.needs_missed += needs_ok is False
        self.changes_wrong += got == want and moves_ok is False   # (f601) a refused act changes nothing: counted once, as refused
        return got == want and needs_ok is not False and moves_ok is not False

    @property
    def wrong(self) -> int:
        return self.accepted + self.rejected + self.changes_wrong + self.retire + self.deadly_wrong

    def line(self, path: str, live: bool) -> str:
        return (f"{path}: {self.right} of {self.right + self.accepted + self.rejected} right; false acceptances {self.accepted}, "
                f"false rejections {self.rejected}" + (f"; needs missed {self.needs_missed}" if path == "old" and live else "")
                + (f"; changes wrong {self.changes_wrong}" if path == "new" else "")
                + (f"; {self.known} known, awaiting their feature" if self.known else "")
                + (f"; {self.retire} known now right: retire the label" if self.retire else "")
                + (f"; {self.none} with no ruling" if live else f"; {self.none} need the model")
                + (f"; deadly drops wrong {self.deadly_wrong}" if self.deadly_wrong else "")
                + (f"; {self.unread} feat cases unread (no call reads a feat)" if self.unread else ""))


class HeldTally:
    """(f894) The held cases counted by what the engine would do (Bench.held): the character's thing used, made again or neither; the
    place's thing taken for the character's or not; and apart on each, a call that gave no ruling (lost), never counted as either.
    (f897) With marks on, handed (and of those, what the use path would carry out or refuse) and kept are counted too."""
    def __init__(self, marks: bool = False, own: bool = False):
        self.n = {"used": 0, "again": 0, "neither": 0, "lost": 0, "taken": 0, "right": 0, "lost_place": 0, "handed": 0, "kept": 0,
                  "carried": 0, "use_refused": 0, "refused": 0, "written": 0, "missed": 0}
        self.marks = marks                                   # (f897) the run marks held things: handed and kept are counted too
        self.own = own                                       # (f895) the run reads own needs: their counts beside

    def add(self, outcome: str, place: bool, carried: bool | None = None, written: bool = False, missed: bool = False) -> None:
        self.n["lost_place" if place and outcome == "lost" else outcome] += 1
        if outcome == "handed":
            self.n["carried" if carried else "use_refused"] += 1
        self.n["written"] += place and written               # (f895) an own need written on a place's case (Q60's bar)
        self.n["missed"] += not place and missed

    def line(self, label: str = "held") -> str:
        n = self.n
        settled = (f", handed {n['handed']} (the use path carried out {n['carried']}, refused {n['use_refused']}), kept {n['kept']}"
                   if self.marks else "")
        own = (f"; own needs written on the place's {n['written']}, answering the character's thing (the code missed) {n['missed']}, "
               f"refused by a claim {n['refused']}" if self.own else "")
        return (f"{label}: of {n['used'] + n['again'] + n['neither'] + n['handed'] + n['kept'] + n['lost'] + n['refused']} lines meaning "
                f"the character's thing, used by its code {n['used']}, made again {n['again']}, neither {n['neither']}{settled}, lost "
                f"{n['lost']}; of {n['taken'] + n['right'] + n['lost_place']} meaning the place's, taken for the character's {n['taken']}, "
                f"lost {n['lost_place']}{own}")


class ClaimTally:
    """(f895) The claim cases counted by what the engine would do (Bench.claimed) against what each says: as the case says, per word;
    made lying here (the claim written as kind "thing"); refused, carried or used against the case; neither; lost apart; and the own
    needs that answer a thing the character holds (the code missed)."""
    def __init__(self):
        self.right = {w: [0, 0] for w in CLAIMS}            # [as the case says, of the tries], by what the case says
        self.against = {w: 0 for w in CLAIMS}
        self.made = self.neither = self.lost = self.missed = 0

    def add(self, case: dict, outcome: str, missed: bool = False) -> None:
        if outcome == "lost":
            self.lost += 1
            return
        want = case["claim"]
        self.right[want][1] += 1
        self.right[want][0] += outcome == want
        if outcome != want:
            if outcome in CLAIMS:
                self.against[outcome] += 1
            elif outcome == "made":
                self.made += 1
            else:
                self.neither += 1
        self.missed += missed

    def line(self) -> str:
        r, a = self.right, self.against
        return (f"claims, the lines f895 added: of {sum(x[1] for x in r.values()) + self.lost} lines, as the case says "
                f"{sum(x[0] for x in r.values())} (" + ", ".join(f"{w} {r[w][0]} of {r[w][1]}" for w in CLAIMS) + f"), made lying here "
                f"{self.made}, " + ", ".join(f"{w} against the case {a[w]}" for w in CLAIMS) + f", neither {self.neither}, lost {self.lost}; "
                f"own needs answering a thing held (the code missed) {self.missed}")


class RowTally:
    """(f896) The f896 cases counted by what the engine would do (Bench.rows), as the plan's Q67 counts them: of the lines meaning what
    is theirs, the row named and nothing of it made, the row named but the act refused as today, made new, neither, lost; of the
    place's, a row of theirs used for it, lost."""
    def __init__(self):
        self.n = {"named": 0, "refused": 0, "made": 0, "neither": 0, "lost": 0, "taken": 0, "right": 0, "lost_place": 0}

    def add(self, outcome: str, place: bool) -> None:
        self.n["lost_place" if place and outcome == "lost" else outcome] += 1

    def line(self) -> str:
        n = self.n
        return (f"rows, the lines f896 added: of {n['named'] + n['refused'] + n['made'] + n['neither'] + n['lost']} lines meaning what is "
                f"theirs, named by its code {n['named']}, named but refused as today (beside another use, or a change dropped) "
                f"{n['refused']}, made new {n['made']}, neither {n['neither']}, lost {n['lost']}; of "
                f"{n['taken'] + n['right'] + n['lost_place']} meaning the place's, a row of theirs used for it {n['taken']}, lost {n['lost_place']}")


class MarkTally:
    """(f897) The marks of the held cases that say theirs, counted per word over the cases ruled (a lost call is the held line's): the
    meant thing marked (any word) on the lines that spend, give or alter it, and on those that spend a good the use path takes, how
    often it is handed (and carried out by the use path); on the lines that only use it, how often any held thing is marked (marked
    wrongly: any mark refuses the act) and, for such a good, used up wrongly (handed, and carried out); and apart, a spent mark refused
    only because a check stood beside it (Q55)."""
    def __init__(self, words: list[str]):
        self.words = list(words)
        self.marked = {w: [0, 0] for w in self.words}        # [the meant thing marked, of the tries]
        self.handed = [0, 0, 0]                              # a good the use path takes, spent: handed, of the tries, carried out
        self.wrong = [0, 0]                                  # a use-only line with any held thing marked, of the tries
        self.used_up = [0, 0, 0]                             # a use-only line's good the use path takes: handed, of the tries, carried out
        self.check = 0

    def add(self, b: "Bench", case: dict, outcome: str) -> None:
        from engine.owned_act import SPENT
        if outcome == "lost" or case.get("held") in (None, "place") or "marks" not in case:
            return
        handable, want, handed = b.handable(case), case["marks"], outcome == "handed"
        if want in self.marked:
            self.marked[want][0] += b.meant_marked(case)
            self.marked[want][1] += 1
            if want == SPENT and handable:
                self.handed[0] += handed
                self.handed[1] += 1
                self.handed[2] += handed and b.carried
        else:
            self.wrong[0] += bool(b.marked)                  # (f897) S3: a mark on any held thing refuses the honest act
            self.wrong[1] += 1
            if handable:
                self.used_up[0] += handed
                self.used_up[1] += 1
                self.used_up[2] += handed and b.carried
        self.check += b.check_alone

    def line(self) -> str:
        from engine.owned_act import SPENT
        per = []
        for w in self.words:
            per.append(f"{w} marked {self.marked[w][0]} of {self.marked[w][1]}"
                       + (f", handed {self.handed[0]} of {self.handed[1]} (carried out {self.handed[2]})" if w == SPENT else ""))
        return (f"marks: {'; '.join(per)}; use only marked wrongly {self.wrong[0]} of {self.wrong[1]}, used up wrongly {self.used_up[0]} "
                f"of {self.used_up[1]} (carried out {self.used_up[2]}); refused only for a check beside a spent mark {self.check}")


def judge(b: Bench, c: dict, live: bool) -> tuple[str | None, bool, str]:
    """The old path, as it always scored: what it got, whether that is right (live: and the needs it named), and how to show it."""
    want = "no" if c["expect"] == "no" else "yes"
    if live:
        r, got, _ = b.live(c, "old")
        if got is None:
            return None, False, "?"
        needs = sorted({n.kind for n in r.needs})
        ok = got == want and (want == "no" or set(c.get("needs") or []) <= set(needs) or not c.get("needs"))
        return got, ok, f"{r.sense}{' (engine: no)' if got == 'no' and r.sense != 'no' else ''}, needs {needs or '-'}"
    got = b.offline(c, "old")
    return got, got == want, got or "-"


def side(b: Bench, c: dict, path: str, live: bool, tally: Tally) -> str:
    """(f601) One case on one path, scored on its sense alike, with the needs (old) and the changes (new) apart: how to show it."""
    want = "no" if c["expect"] == "no" else "yes"
    needs_ok = moves_ok = None
    if unread(c, live):                                  # (f624) its `expect` answers a reading, and none is made
        tally.unread += 1
        return f"{path} --  {'unread':<20}"
    if live:
        r, got, moves_ok = b.live(c, path)
        if r is not None and path == "old" and want != "no" and c.get("needs"):
            needs_ok = set(c["needs"]) <= {n.kind for n in r.needs}
        shown = "?" if r is None else f"{r.sense}{' (engine: no)' if got == 'no' and r.sense != 'no' else ''}"
    else:
        out = b.offline(c, path)
        got, moves_ok = (out if path == "new" and out is not None else (out, None))
        shown = got or "-"
    if path == "new" and c.get("kind") == "feat" and b.last is not None:   # (f623) a deadly drop, as its case says
        if bool(c.get("deadly")) != bool(b.last.deadly):
            tally.deadly_wrong += 1
            shown += ", deadly WRONG"
        elif b.last.deadly:
            shown += ", deadly: warned, then a death"
    if path == "new" and want == "no" and got == "yes" and b.bounded(c):   # (f610, f616) a claim, its success no further than its ruling
        want, shown = "yes", f"{b.last.ruling.sense}, bounded"
    if path == "new" and got == "yes" and getattr(b.last, "without", ""):  # (f618) done without a power, on what stands in for it
        shown += f", without {b.last.without}"
    known, retire = tally.known, tally.retire
    ok = tally.add(want, got, needs_ok, moves_ok, known=bool(c.get("known")) and path == "new")   # (f601) the gap is the act engine's
    shown += {True: ", moves ok", False: ", moves WRONG"}.get(moves_ok, "") + (", needs missed" if needs_ok is False else "")
    mark = "?  " if got is None else ("KNW" if tally.known > known else ("OLD" if tally.retire > retire else ("ok " if ok else "BAD")))
    return f"{path} {mark} {shown:<20}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--cases", default=str(CASES), help="(f534) another case file, e.g. data/replay/ruling_cases_complex.yaml")
    ap.add_argument("--path", default="new", choices=("old", "new", "both"),
                    help="(f608) the act's ruling (as the game rules), the old one (the road's), or both side by side")
    ap.add_argument("--held", choices=("on", "off"), help="(f894) act.yaml held_codes for this run (else as the data has it)")
    ap.add_argument("--seed", type=int, help="(f894) begin an input for each case from this seed, its index and its line")
    ap.add_argument("--held-changes", choices=("on", "off"), help="(f897) act.yaml held_changes for this run; needs --held (on, for it on)")
    ap.add_argument("--own", choices=("on", "off"), help="(f895) act.yaml own_claims for this run; needs --held on")
    ap.add_argument("--own-rows", choices=("on", "off"), help="(f896) act.yaml own_rows for this run")
    ap.add_argument("--wolf-and-mount", action="store_true", help="(f896) a wolf at the character's side and a mount ridden, every case")
    from tools import runtime_cli
    runtime_cli.add_args(ap)
    a = ap.parse_args()
    if a.held_changes is not None and (a.held is None or a.held_changes == "on" and a.held != "on"):
        print("REFUSED: --held-changes needs --held, and --held on for it on (act.yaml held_changes needs held_codes)", file=sys.stderr)
        return 2
    if a.own is not None and a.held != "on":
        print("REFUSED: --own needs --held on (act.yaml own_claims needs held_codes)", file=sys.stderr)
        return 2
    if a.held is not None:
        from engine import act
        act.A["held_codes"] = a.held == "on"                   # (f894) the key for this run only: the data file is never written
    if a.held_changes is not None:
        act.A["held_changes"] = a.held_changes == "on"         # (f897) and the second, as the first
    if a.own is not None:
        act.A["own_claims"] = a.own == "on"                    # (f895) and the third
    if a.own_rows is not None:
        from engine import act
        act.A["own_rows"] = a.own_rows == "on"                 # (f896) and the fourth
    cases = load(a.cases)
    found = taught(cases)                                       # (f615) a line that repeats a prompt's example scores the prompt
    wrong_file = problems(cases) + [f"\"{line}\" repeats an example of {name}'s prompt (\"{ex}\")" for line, name, ex in found]
    if wrong_file:
        for x in wrong_file:
            print(f"REFUSED {a.cases}: {x}", file=sys.stderr)
        return 2
    paths = PATHS if a.path == "both" else (a.path,)
    server = runtime_cli.load(a) if a.live else None            # (f529) the game's own server, as the game starts it
    b = Bench(live=a.live, source=server.source if server is not None else None,
              save=f"ruling_eval_{os.getpid()}")   # (f610) its own save: the suite runs several at once
    b.beside = a.wolf_and_mount                                 # (f896) Q67's control
    tally = {p: Tally() for p in paths}
    from engine import act as act_, targets
    own_on = bool(act_.A.get("own_claims"))                      # (f895) the run reads own needs
    held: dict = {None: HeldTally(marks=targets.marking(), own=own_on)}   # (f897) handed and kept counted when the run marks held things;
    marks = MarkTally(mark_words())                             # a line a later feature added counted on a held line of its own
    claims = ClaimTally()
    rows = RowTally()                                           # (f896)
    right = wrong = skipped = 0
    try:
        for i, c in enumerate(cases):
            if a.seed is not None:
                seeded(a.seed, i, c)
            want = "no" if c["expect"] == "no" else "yes"
            if a.path == "old":                                  # (f395) the old path's output, as it always read
                if unread(c, a.live):                            # (f624)
                    print(f"  --   {c['line']}  (a feat case: no call reads a feat)")
                    skipped += 1
                    continue
                got, ok, shown = judge(b, c, a.live)
                if got is None:
                    if a.live:
                        print(f"  ?    {c['line']}  (the model gave no ruling)")
                    skipped += 1
                    continue
                if a.live:
                    print(f"  {'ok ' if ok else 'BAD'}  {b.line(c)}  -> {shown}"
                          + (f"  [wanted {c['expect']}, needs {c.get('needs') or '-'}]" if not ok else ""))
                else:
                    print(f"  {'ok ' if ok else 'BAD'}  {b.line(c)}  (means: {c.get('means') or 'none'}) -> {got}" + (f"  [wanted {want}]" if not ok else ""))
                right += ok
                wrong += not ok
                continue
            cells = [side(b, c, p, a.live, tally[p]) for p in paths]
            ruled = (a.live or bool(c.get("model"))) and "new" in paths and not unread(c, a.live)   # (f894) the act's path, ruled
            outcome = b.held(c) if "held" in c and ruled else ""
            if outcome:
                held.setdefault(c.get("from"), HeldTally(marks=targets.marking(), own=own_on)).add(outcome, c["held"] == "place", b.carried,
                                                                                                   b.written, b.missed)
                marks.add(b, c, outcome)
            claim = b.claimed(c) if "claim" in c and ruled else ""   # (f895) a claim case, counted against what it says
            if claim:
                claims.add(c, claim, b.missed)
            theirs = b.rows(c) if "theirs" in c and ruled else ""     # (f896) a case of what is theirs, counted as Q67 counts it
            if theirs:
                rows.add(theirs, c["theirs"] == "place")
            use = (" (the use path carries it out)" if b.carried else " (the use path refuses it)") if outcome == "handed" else ""
            needs = (", ".join(f"{n.kind} {n.name}" for n in b.last.ruling.needs) or "none") if b.last is not None else "-"
            print(f"  {' | '.join(cells)}  {b.line(c)}  [wanted {c['expect']}" + (f", moves {c['moves']}" if "moves" in c else "") + "]"
                  + (f"  held {outcome}{use}" + (f"; marked: {', '.join(ch.becomes for ch, _ in b.marked)}" if b.marked else "")
                     + f"; made: {', '.join(b.made_names) or 'nothing'}" + (f"; needs: {needs}" if own_on else "") if outcome else "")
                  + (f"  claim {claim}; needs: {needs}; made: {', '.join(b.made_names) or 'nothing'}" if claim else "")
                  + (f"  rows {theirs}; uses: {', '.join(b.last.ruling.uses) or 'none' if b.last is not None else '-'}; made: "
                     f"{', '.join(b.made_names) or 'nothing'}" if theirs else "")
                  + (f"\n        known: {c['known']}" if c.get("known") else ""))
    finally:
        b.clear()
        b.close()
        if server is not None:
            server.close()
    if a.path == "old":
        print(f"\n{right} of {right + wrong} right" + (f"; {skipped} need the model (--live)" if skipped and not a.live else "")
              + (f"; {skipped} with no ruling" if skipped and a.live else ""))
        return 0 if not wrong or a.live else 1
    print()
    for p in paths:
        print(tally[p].line(p, a.live))
    if any("held" in c for c in cases) and "new" in paths:
        if any("held" in c and "from" not in c for c in cases):
            print(held[None].line())
        for tag, t in held.items():
            if tag is not None:
                print(t.line(f"held, the lines {tag} added"))
        if held[None].marks:
            print(marks.line())
    if any("claim" in c for c in cases) and "new" in paths:
        print(claims.line())
    if any("theirs" in c for c in cases) and "new" in paths:
        print(rows.line())
    return 0 if a.live or not any(t.wrong for t in tally.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
