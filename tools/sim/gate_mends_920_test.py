"""(f920) A word the model joined with an underscore never costs the passage. The owner's phone play of 2026-12-10 lost a whole fight
opening to "wing_can": the gate (engine/hygiene.py problem) refused it as the game's label, the retry wrote it again and stopped on the
same reason, and the written fallback stood, though the screen's own mend (hygiene.clean) makes exactly such a word plain words. Now
the gateway mends those words in a taken answer, over the fields the dash and escape mends walk, before the gate reads it, as clean()
writes them, or as the request writes them when it writes them as a whole name: the passage is kept with one call, and the mend
counted under its own kind, "joined", apart from the screen's "id". What is the game's own is left as written for the gate to refuse
as before: a code and all of it, a placeholder, a joined word whose form is a code's (a digit, capitals, a part of one letter that is
no word, a machinery word: the one rule a situation's label is read by too), a field of the answer's own contract at any depth, a
field of the game's own records (a fighter's max_hp, f920's review), and a word the request writes as a key. A #command is never touched, and the close of a markdown emphasis is never half mended. A
townsperson's words reach the gate too: their contracts, a reply to two characters among them, refuse only the markdown the gate
neither mends nor names (an asterisk, '_softly_'). Planted in a narration (as JSON and as plain text), a fight's opening (through the
gateway, and in a whole turn where it is asked outside its operation) and the spoken lines of five speech contracts, with words other
than "wing_can" beside it.
Run: python tools/sim/gate_mends_920_test.py"""
import json
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 41)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from pydantic import BaseModel
import llm.gateway as gw
from engine import combat, crashlog, hygiene
from llm.contracts import CompanionReply, Narration, NPCRemark, NPCReply, Parting, many_reply

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def say(*texts):
    """A stand-in model answering these raw texts in turn (the last again after them), and the requests it was sent."""
    sent = []
    def chat(**k):
        sent.append(k["messages"])
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=texts[min(len(sent), len(texts)) - 1]))
    return chat, sent


def ask(task, schema, *texts, user="The road north.", system="You narrate.", context=None, turns=None):
    chat, sent = say(*texts)
    held = simlib.stand_in(chat=chat, embed=None, name="gate_mends_920")
    try:
        return gw.generate(task, system, user, schema, validation_context=context, **({"turns": turns} if turns else {})), sent, None
    except Exception as e:
        return None, sent, e
    finally:
        held()


def raw(**fields) -> str:
    return json.dumps(fields)


def ids() -> int:
    """The gate's mends of joined words, counted under their own kind (a mend at the screen is 'id', a leak past the gate)."""
    return hygiene.REPAIRS["joined"]


def mend(*a) -> str:
    """The gate's mend of one line, or the line as written where there is none (the code before f920)."""
    f = getattr(hygiene, "unjoin", None)
    return f(*a) if f else a[0]


def fields_of(schema) -> frozenset:
    f = getattr(hygiene, "field_names", None)
    return f(schema) if f else frozenset()


def back(sent) -> str:
    """What the gate told the model when it sent the first answer back."""
    return sent[1][-1]["content"] if len(sent) > 1 else ""


# ---- (a) a narration: an underscore-joined word is mended, the answer taken the first time, the mend counted
n0, screen0 = ids(), hygiene.REPAIRS["id"]
got, sent, err = ask("narrate", Narration, raw(text="The old_stone bridge leans over the river, and moss creeps up its arches_."))
check("(a) a narration keeps its passage: the joined words are written as words", got is not None
      and got.text == "The old stone bridge leans over the river, and moss creeps up its arches.", (got, err))
check("...with one call, never sent back", len(sent) == 1, len(sent))
check("...and the mend counted under 'joined', one for the line as clean() counts it", ids() - n0 == 1, ids() - n0)
check("...never under the screen's 'id', so a night's count still tells a mend at the gate from a leak past it",
      hygiene.REPAIRS["id"] == screen0, (screen0, dict(hygiene.REPAIRS)))

got, sent, err = ask("narrate", Narration, raw(text="Right_Nickkelly waits by the window_pane_ with a lamp."))
check("a name run together and a word with a trailing underscore after another are words too", got is not None and len(sent) == 1
      and got.text == "Right Nickkelly waits by the window pane with a lamp.", (got, len(sent), err))

from llm import plain
plain.RULES["plain_text"] = ["narrate"]
try:
    got, sent, err = ask("narrate", Narration, "You walk in. The mud_track gleams.")
finally:
    plain.RULES["plain_text"] = []
check("...and in a passage answered as plain text (doc 36), wrapped into its contract", got is not None and len(sent) == 1
      and got.text == "You walk in. The mud track gleams.", (got, len(sent), err))

# ---- (b) a fight's opening, its own contract and task, through the gateway
n0 = ids()
OPENING = "The shrub tears its roots from the furrow, and its branches sway the way a wing_can sway in a gust."
got, sent, err = ask("combat_opening", Narration, raw(text=OPENING), user="THE ODDS: one awakened shrub.")
check("(b) a fight's opening with the word that cost the owner's ('wing_can') is kept, written as words", got is not None
      and got.text == OPENING.replace("wing_can", "wing can") and len(sent) == 1, (got, len(sent), err))
check("...and counted", ids() - n0 == 1, ids() - n0)

# ...and in a whole turn: the opening is asked outside its operation, and the player reads it, not the written stand-in
game = simlib.campaign("gate_mends_920_fight", cls="warrior", seed=3, location="south_fields")
ws = game.scene
ws.enter("south_fields")
below = simlib.below()
TOLD = []
FIGHT_OPENING = "The shrub heaves itself out of the soil_bed, leaves hissing, and its branches swing the way a wing_can swing."
def fight_chat(**k):
    if k["format"].get("title") == "Narration":
        TOLD.append(k["messages"])
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=raw(text=FIGHT_OPENING)))
    return below.chat(**k)
creature = ws.world.bestiary["awakened_shrub"]
foe = combat.fighter_from_creature(creature, 1, "normal", "e1", "awakened shrub", "near")
foe.hp = foe.max_hp = 600
ws.wildlife = (creature, [foe])
held = simlib.stand_in(chat=fight_chat, embed=None, name="gate_mends_920_fight")
stub.plan = [{"kind": "attack", "target": "awakened shrub"}]
SHOWN.clear()
n0 = ids()
try:
    stood = ws.turn("I attack the shrub.")
finally:
    stub.plan = None
    held()
told = [t for k, t in SHOWN if k == "narrate"]
check("(b) in a turn: the fight begins and its opening is what the player reads, mended, not the written stand-in for an opening",
      stood is True and ws.combat is not None and any("soil bed" in t and "wing can swing" in t for t in told), (stood, told))
check("...asked once: one Narration call, no send-back", len(TOLD) == 1, len(TOLD))
check("...no underscore reaches the page", not any("_" in t for t in told), told)
check("...and the mend is counted once, for the one line", ids() - n0 == 1, ids() - n0)
WORLD = ws.world
game.close()

# ---- (c) spoken lines of speech contracts
n0 = ids()
got, sent, err = ask("hire_chat", CompanionReply, raw(speech="Keep your eyes on the tree_line and walk soft.", gesture="glances back_over a shoulder"))
check("(c) a companion's spoken line is kept, its joined word written as words", got is not None and len(sent) == 1
      and got.speech == "Keep your eyes on the tree line and walk soft.", (got, len(sent), err))
check("...its gesture too", got is not None and got.gesture == "glances back over a shoulder", got and got.gesture)
check("...two lines mended, two counted", ids() - n0 == 2, ids() - n0)

Many = many_reply(["c1", "c2"])
ctx = {"to": ["c1", "c2"]}
n0 = ids()
got, sent, err = ask("npc_conversation", Many, raw(speech="The ferry_man left at dawn, both of you missed him.", intent="share",
                                                   reveals=["ferry_crossing"], answers=[{"to": "c1"}, {"to": "c2"}]), context=ctx)
check("(c) a townsperson answering two characters: the spoken line is kept, written as words", got is not None and len(sent) == 1
      and got.speech == "The ferry man left at dawn, both of you missed him.", (got, len(sent), err))
check("...what the answer names for the engine (its ids, each block's character) is no prose and is left alone",
      got is not None and got.reveals == ["ferry_crossing"] and [a.to for a in got.answers] == ["c1", "c2"], got)
check("...counted once", ids() - n0 == 1, ids() - n0)
TWO = [{"to": "c1"}, {"to": "c2"}]
for marked, what in (("*sighs* The ferry left at dawn.", "an asterisk"), ("The ferry left _early_ today.", "an emphasis in underscores")):
    got, sent, err = ask("npc_conversation", Many, raw(speech=marked, intent="share", answers=TWO),
                         raw(speech="The ferry left at dawn.", intent="share", answers=TWO), context=ctx)
    check(f"...and {what} in its speech is refused by its contract, the one check a single reply's speech has", got is not None
          and len(sent) == 2 and "plain speech only" in back(sent) and got.speech == "The ferry left at dawn.", (got, len(sent), back(sent), err))
try:
    Many.model_validate_json(raw(speech="*sighs* The ferry left.", intent="share", answers=TWO))
    unchecked = True
except Exception as e:
    unchecked = "plain speech only" not in str(e)
check("...even read with no characters named in its context", not unchecked)

# a townsperson's own contracts refused any underscore in speech before the gate's mend could run: now only the markdown it cannot mend
for task, schema, extra in (("npc_conversation", NPCReply, {"intent": "small_talk"}), ("npc_remark", NPCRemark, {}), ("npc_parting", Parting, {})):
    n0 = ids()
    got, sent, err = ask(task, schema, raw(speech="Mind the mill_race on your way, it runs fast this time of year.", **extra))
    check(f"(c) {schema.__name__}: a townsperson's spoken line with a joined word is kept with one call, written as words", got is not None
          and len(sent) == 1 and got.speech == "Mind the mill race on your way, it runs fast this time of year." and ids() - n0 == 1,
          (got, len(sent), err, ids() - n0))
    for marked, what in (("Mind the river, _softly_ now.", "an emphasis in underscores"), ("Mind the river, __now__.", "a strong one"),
                         ("*sighs* Mind the river.", "an asterisk")):
        got, sent, err = ask(task, schema, raw(speech=marked, **extra), raw(speech="Mind the river.", **extra))
        check(f"...{what} in its speech is still refused by its contract", got is not None and len(sent) == 2
              and "plain speech only" in back(sent) and got.speech == "Mind the river.", (got, len(sent), back(sent), err))

check("the contracts' test: an underscore the gate neither mends nor names is markdown", all(hygiene.loose_underscore(s) for s in (
    "_softly_", "__so__", "a _word", "a _ b", "go to the mud_r_{road}")) if hasattr(hygiene, "loose_underscore") else False)
check("...and a joined word, a word ending on one or a code is the gate's", not any(hygiene.loose_underscore(s) for s in (
    "the tree_line", "its arches_.", "the window_pane_ there", "silks_1827359406-bdcc", "UNKNOWN_PERSON", "#goto trading_square"))
      if hasattr(hygiene, "loose_underscore") else False)
check("the close of an emphasis is never half mended: '_soft words_' stays as written for the gate", hasattr(hygiene, "unjoin")
      and hygiene.unjoin("She says it _soft words_ now.", "") == "She says it _soft words_ now."
      and hygiene.unjoin("By the _old well_stone_ there.", "") == "By the _old well_stone_ there.",
      getattr(hygiene, "unjoin", lambda *a: None)("She says it _soft words_ now.", ""))
got, sent, err = ask("narrate", Narration, raw(text="The wind says it _soft words_ now."), raw(text="The wind drops."))
check("...and the gate sends such a narration back as before", got is not None and len(sent) == 2 and "(not 'words_')" in back(sent), back(sent))

# ---- still sent back, as today: what is the game's own
def refused(label, text, found, user="The road north.", system="You narrate.", why="game's label"):
    n0 = ids()
    got, sent, err = ask("narrate", Narration, raw(text=text), raw(text="The road runs on under a grey sky."), user=user, system=system)
    told = back(sent)
    check(f"{label} is sent back as before, named", got is not None and len(sent) == 2 and f"(not '{found}')" in told and why in told,
          (len(sent), told, err))
    check("...the draft it was shown is the answer as written", len(sent) == 2 and sent[1][-2]["content"] == raw(text=text),
          sent[1][-2]["content"] if len(sent) > 1 else sent)
    check("...and the second answer taken, nothing counted for the first", got is not None and got.text == "The road runs on under a grey sky."
          and ids() == n0, (got, ids() - n0))

refused("a placeholder", "You see {name} by the gate.", "{name}", why="braces")
refused("a placeholder on a joined word ('mud_r_{road}')", "Carts rut the mud_r_{road} by the well.", "{road}", why="braces")
refused("a code", "You stand by the silks_1827359406 and wait.", "silks_1827359406")
refused("...and all of a code with a tail ('silks_1827359406-bdcc_')", "The stall keeper folds the silks_1827359406-bdcc_ away.",
        "silks_1827359406-bdcc")
refused("a joined word holding a digit", "The clerk turns to ledger_page_02 and frowns.", "ledger_page_02")
refused("a joined word in capitals", "A figure marked UNKNOWN_PERSON stands at the door.", "UNKNOWN_PERSON")
refused("a joined word holding a machinery word", "The npc_marker by the well does not move.", "npc_marker")

# (a) a part of one letter that is no word is a code's tag, never words run together; 'a' and 'i' inside a run are words
refused("(a) a joined word with a letter alone inside it ('mud_r_road')", "Carts rut the mud_r_road by the well.", "mud_r_road")
refused("(a) ...one of letters alone ('x_y_z')", "Someone has chalked x_y_z on the door.", "x_y_z")
refused("(a) ...and one ending on a letter alone, as a foe's tag does ('wolf_a')", "The wolf_a circles to your left.", "wolf_a")
check("(a) ...while 'a' and 'i' inside a run are words, mended as any other",
      mend("It floods once_a_year, and I_think it will again.", "") == "It floods once a year, and I think it will again.",
      mend("It floods once_a_year, and I_think it will again.", ""))

# (b) a field of the answer's own contract, at any depth, is its machinery though the request never names it
got, sent, err = ask("npc_conversation", NPCReply, raw(speech="I will keep your learned_player_name in mind.", intent="small_talk"),
                     raw(speech="I will keep you in mind.", intent="small_talk"))
check("(b) a field of the reply's contract ('learned_player_name') in its speech is sent back as before, named", got is not None
      and len(sent) == 2 and "(not 'learned_player_name')" in back(sent) and got.speech == "I will keep you in mind.", (got, len(sent), back(sent), err))
got, sent, err = ask("npc_conversation", NPCReply, raw(speech="That one is for_whom I please.", intent="small_talk"),
                     raw(speech="That one is for whoever I please.", intent="small_talk"))
check("(b) ...one of a model held inside it ('for_whom', of the gift it may propose)", got is not None and len(sent) == 2
      and "(not 'for_whom')" in back(sent), (got, len(sent), back(sent), err))
got, sent, err = ask("npc_conversation", Many, raw(speech="Your trust_change is earned, both of you.", intent="share", answers=TWO),
                     raw(speech="You have earned it, both of you.", intent="share", answers=TWO), context=ctx)
check("(b) ...and one of each block in a list of them ('trust_change', a reply to two characters)", got is not None and len(sent) == 2
      and "(not 'trust_change')" in back(sent), (got, len(sent), back(sent), err))
check("(b) ...while a field of one word is a word: 'to_' is mended though each block has a field 'to'",
      mend("Go to_ the well.", "", fields_of(Many)) == "Go to the well." and "to" in fields_of(Many),
      (mend("Go to_ the well.", "", fields_of(Many)), sorted(fields_of(Many))))

# (c) a word the request writes as a key is the game's: '"word":' anywhere, or 'word:' opening a line or after '{' or ','
for word, user in (("max_hp", 'THE FOE: {"name": "the troll", "max_hp": 40}'), ("to_hit", "THE FOE: the troll\nto_hit: +4"),
                   ("is_boss", "THE FOE: {name: the troll, is_boss: true}")):
    refused(f"(c) a word the request writes as a key ('{word}')", f"The troll's {word} shows as it lumbers closer.", word, user=user)
# (d) a field of the game's own records is the game's though neither the request nor the answer's contract names it (f920's review:
# 'max_hp' was written as "max hp" and taken). Found on a fighter's max_hp; held on a place's and a creature's fields as well.
for word, record in (("max_hp", "a fighter's"), ("trade_level", "a place's"), ("cooldown_days", "an ability's")):
    check(f"(d) ('{word}' is a field of {record} record)", word in getattr(hygiene, "game_fields", lambda: frozenset())(),
          sorted(getattr(hygiene, "game_fields", lambda: frozenset())())[:5])
    refused(f"(d) a field of the game's records ('{word}'), named by neither the request nor the contract",
            f"The troll's {word} shows as it lumbers closer.", word, user="THE FOE: the troll, lumbering closer.")
    check(f"(d) ...and the mend leaves '{word}' as written", mend(f"Its {word} shows.", "", fields_of(Narration)) == f"Its {word} shows.",
          mend(f"Its {word} shows.", "", fields_of(Narration)))
for word in ("stone_cold", "half_asleep"):
    got, sent, err = ask("narrate", Narration, raw(text=f"The troll's {word} shows."), user="THE FOE: the troll, lumbering closer.")
    check(f"(c) ...while '{word}', a field of no record of the game's and named by neither the request nor the contract, reads as words, "
          "as any pair the form cannot tell from 'wing_can'", got is not None and len(sent) == 1
          and got.text == f"The troll's {word.replace('_', ' ')} shows.", (got, len(sent), err))
check("(d) ...and 'wing_can' is a field of no record, so the owner's passage is still kept", "wing_can" not in
      getattr(hygiene, "game_fields", lambda: frozenset())() and mend("Its wing_can fold.", "", fields_of(Narration)) == "Its wing can fold.")

# (e) the blind check of f920's fix: a field of any record of the game is the game's, wherever the record is written (a townsperson's,
# the campaign's, a pool's), not only the four modules first listed
for word in ("name_known", "guild_rank", "regen_per_hour"):
    check(f"(e) '{word}', a field of a record outside the first four modules, is a field of the game's records",
          word in getattr(hygiene, "game_fields", lambda: frozenset())())
    check(f"(e) ...and the mend leaves '{word}' as written", mend(f"Her {word} shows.", "", fields_of(Narration)) == f"Her {word} shows.",
          mend(f"Her {word} shows.", "", fields_of(Narration)))

# (e) ...and no record is left out: every module of the game's code holding a class with a joined field is in hygiene.RECORDS, and each
# such field, read here from the source (the built game has none to read), is in game_fields(). A class made inside a function (a
# contract built for one call) is not reachable by import: as the answer's own contract its fields are read by field_names(schema)
import ast
from pathlib import Path


def classes(body):
    for node in body:
        if isinstance(node, ast.ClassDef):
            yield node
            yield from classes(node.body)


held, missed = set(), set()
sys.path.insert(0, "tools/sim")
from game_files import game_files                                     # (f788) the game's own code, one definition for every fence
for path in game_files():
    for cls in classes(ast.parse(path.read_text(encoding="utf-8")).body):
        for n in cls.body:
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and "_" in n.target.id.strip("_"):
                held.add(".".join(path.with_suffix("").parts))
                if n.target.id.lower() not in getattr(hygiene, "game_fields", lambda: frozenset())():
                    missed.add(f"{path}:{n.lineno} {n.target.id}")
check("(e) every module holding a record class with a joined field is in hygiene.RECORDS",
      held <= set(getattr(hygiene, "RECORDS", ())), sorted(held - set(getattr(hygiene, "RECORDS", ()))))
check("(e) ...and every such field is in game_fields()", not missed, sorted(missed)[:10])

# (f) nothing inside braces or square brackets is mended: a placeholder and a fact's id cited in brackets stay as written, so the gate
# refuses them as before (the blind check: '{place_name}' became '{place name}', which no check caught, and clean() showed it bare)
for text in ("Meet {place_name} by the well.", "You read the [tithe_boxes] note.", "The {item_name} lies here."):
    check(f"(f) '{text}' is left as written by the mend", mend(text, "", fields_of(Narration)) == text, mend(text, "", fields_of(Narration)))
for text, found in (("Meet {place_name} by the well.", "{place_name}"), ("You read the [tithe_boxes] note.", "tithe_boxes")):
    got, sent, err = ask("narrate", Narration, raw(text=text), raw(text="The road runs on under a grey sky."))
    check(f"(f) ...and through the gateway '{found}' is sent back, the second answer taken", got is not None and len(sent) == 2
          and got.text == "The road runs on under a grey sky.", (got, len(sent), back(sent), err))
check("(f) ...while a joined word beside a bracket is mended as any other", mend("The old_stone [h1] bridge.", "") == "The old stone [h1] bridge.",
      mend("The old_stone [h1] bridge.", ""))

# a code beside an ordinary joined word: the word is mended on the copy, the code left, so the answer is sent back for the code alone
got, sent, err = ask("narrate", Narration, raw(text="The stall_keeper folds the silks_1827359406 away."), raw(text="The keeper folds the silks away."))
check("an ordinary joined word beside a code: the answer is sent back for the code, never for the word", got is not None and len(sent) == 2
      and "(not 'silks_1827359406')" in back(sent), back(sent))

# an id copied from the request is mended too: sent back, it is the word most likely written again, and the passage lost
for user, system, where in (("THE BOARD: find_the_sinkhole (posted by the guild).", "You narrate.", "its request"),
                            ("The road north.", "You narrate. Jobs open: find_the_sinkhole.", "its system prompt")):
    got, sent, err = ask("narrate", Narration, raw(text="The notice says find_the_sinkhole in a clerk's hand."), user=user, system=system)
    check(f"an id the model copied from {where} is written as words, with one call", got is not None and len(sent) == 1
          and got.text == "The notice says find the sinkhole in a clerk's hand.", (got, len(sent), err))
got, sent, err = ask("narrate", Narration, raw(text="osnard_vell waves you over, and you pass the watch_tower on the way."),
                     user="PEOPLE HERE: osnard_vell (Osnard Vell, a ferryman).\nPLACES: watch_tower (the Watch Tower).")
check("joined words the request writes as a name take its capitals", got is not None and len(sent) == 1
      and got.text == "Osnard Vell waves you over, and you pass the Watch Tower on the way.", (got, len(sent), err))
got, sent, err = ask("narrate", Narration, raw(text="Kenmund_Penn nods to you from the stall."), user="PEOPLE HERE: kenmund_penn (Kenmund Penn).")
check("...a name the model capitalised itself is the same name", got is not None and len(sent) == 1
      and got.text == "Kenmund Penn nods to you from the stall.", (got, len(sent), err))
# (f1064) with earlier exchanges before it (f1033) the request is still the last message: its names are known, and written as it writes them
from llm.contracts import NPCVoice
spoke = 'He points with his spear_butt. "Go and see osnard_vell at Harrowgate."'
got, sent, err = ask("npc_voice", NPCVoice, raw(passage=spoke), user="PEOPLE: Osnard Vell, a ferryman, at Harrowgate.\nThey asked who runs the ferry.",
                     turns=(("They asked for bread.", json.dumps({"passage": '"Two coppers." He wraps it.'})),))
check("a passage asked for after sample exchanges is mended from its own request, in one call", got is not None and len(sent) == 1
      and got.passage == 'He points with his spear butt. "Go and see Osnard Vell at Harrowgate."', (got, len(sent), err))
got, sent, err = ask("narrate", Narration, raw(text="You cross the old_stone bridge to the high_ground beyond."),
                     user="Old stone bridges cross the river here.\nZONES: HIGH GROUND (high_ground), the ford.")
check("...but never a run capitalised only by a sentence's start, or a heading's capitals", got is not None and len(sent) == 1
      and got.text == "You cross the old stone bridge to the high ground beyond.", (got, len(sent), err))
check("...nor part of a longer name: 'the_old' takes no capitals from 'The Old Mill'",
      mend("you pass the_old mill", "Go past The Old Mill.") == "you pass the old mill"
      and mend("you pass the_old_mill", "Go past The Old Mill.") == "you pass The Old Mill",
      (mend("you pass the_old mill", "Go past The Old Mill."), mend("you pass the_old_mill", "Go past The Old Mill.")))

# a #command is never touched
check("a #command and what it takes are left as written by the mend", hygiene.unjoin("Type #goto trading_square to go there.", "")
      == "Type #goto trading_square to go there." if hasattr(hygiene, "unjoin") else False, "no hygiene.unjoin")
got, sent, err = ask("narrate", Narration, raw(text="Type #goto trading_square to go there."), raw(text="The road runs on."))
check("...so the gate sends it back as before", got is not None and len(sent) == 2 and "(not 'trading_square')" in back(sent), back(sent))
check("...while a word outside the #command beside it is mended",
      hasattr(hygiene, "unjoin") and hygiene.unjoin("The stall_keeper says: #goto trading_square", "") == "The stall keeper says: #goto trading_square")


# ---- only where the gate reads the answer, and only its prose
class Said(BaseModel):
    speech: str = ""
    gesture: str = ""
    reveals: list[str] = []          # not a prose field: an id list the game reads


class Many2(BaseModel):
    text: str = ""
    news: list[str] = []
    said: list[Said] = []
    inner: Said | None = None
    topic: str = ""                  # not a prose field


got, sent, err = ask("clarify", Many2, raw(text="The stone_arch.", topic="stone_arch"))
check("a task the gate does not read (one that only reads the player's line) is not mended", got is not None and got.text == "The stone_arch."
      and len(sent) == 1, (got, err))
got, sent, err = ask("npc_conversation", Many2, raw(text="The stone_arch.", topic="stone_arch", said=[{"speech": "By the mill_race.",
                                                                                                     "reveals": ["mill_race"]}]))
check("a field that is no prose is left as written", got is not None and got.topic == "stone_arch" and got.said[0].reveals == ["mill_race"]
      and got.text == "The stone arch." and got.said[0].speech == "By the mill race.", got)

m = Many2.model_validate_json(raw(text="ab_cd — c", news=["de_ef — f"], said=[{"speech": "gh_hi — i", "reveals": ["jk_kl — l"]}],
                                  inner={"gesture": "mn_no — o"}, topic="pq_qr — r"))
dashed, joined = m.model_copy(deep=True), m.model_copy(deep=True)
hygiene.undash_answer("narrate", dashed)
if hasattr(hygiene, "unjoin_answer"):
    hygiene.unjoin_answer("narrate", joined, "")
def touched(a, b):
    da, db = a.model_dump(), b.model_dump()
    out = []
    def walk(x, y, path):
        if isinstance(x, dict):
            for k in x:
                walk(x[k], y[k], f"{path}.{k}")
        elif isinstance(x, list):
            for i, (p, q) in enumerate(zip(x, y)):
                walk(p, q, f"{path}[{i}]")
        elif x != y:
            out.append(path)
    walk(da, db, "")
    return out
check("the mend reaches exactly the fields the dash and escape mends reach", touched(m, dashed) == touched(m, joined)
      and touched(m, joined) == [".text", ".news[0]", ".said[0].speech", ".inner.gesture"], (touched(m, dashed), touched(m, joined)))

# ---- the screen's mend and the gate's agree on an ordinary word
for line in ("The old_stone bridge.", "Its arches_ hold.", "Right_Nickkelly waits.", "By the window_pane_ there.", "a wing_can sway"):
    check(f"the gate's mend writes {line!r} as the screen's does", hasattr(hygiene, "unjoin") and hygiene.unjoin(line, "") == hygiene.clean(line),
          (getattr(hygiene, "unjoin", lambda *a: None)(line, ""), hygiene.clean(line)))
check("the gate itself is unchanged: it still refuses a joined word it is handed", hygiene.problem("narrate", {"text": "a wing_can sway"})[0] == "id")

# ---- one rule of a code's form: the gate's mend and a situation's label (engine/situations.py plain) keep the same words as written
from engine import situations
FORMS = ("flooded_field_owner", "wing_can", "once_a_year", "mud_r_road", "x_y_z", "wolf_a", "UNKNOWN_PERSON", "npc_marker", "old_well_02")
check("a word's form is the one rule for both: what the gate's mend keeps, a situation's label keeps",
      all((situations.plain(w, WORLD) == w) == (mend(w, "") == w) for w in FORMS),
      [(w, situations.plain(w, WORLD), mend(w, "")) for w in FORMS])
check("...a letter alone inside a label as well ('mud_r_road', 'wolf_a' stay machinery), and ordinary words read as words",
      situations.plain("mud_r_road", WORLD) == "mud_r_road" and situations.plain("wolf_a", WORLD) == "wolf_a"
      and situations.plain("once_a_year", WORLD) == "once a year", [situations.plain(w, WORLD) for w in ("mud_r_road", "wolf_a", "once_a_year")])

# ---- a fault in the mend leaves the answer as written, for the gate to refuse as before
real = getattr(hygiene, "unjoin", None)
hygiene.unjoin = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("a fault inside the joined-word mend"))
crashlog.CARRIED.clear()
try:
    got, sent, err = ask("narrate", Narration, raw(text="The old_stone bridge."), raw(text="The old bridge."))
finally:
    if real is None:
        del hygiene.unjoin
    else:
        hygiene.unjoin = real
wheres = [w for w, _ in crashlog.CARRIED]
check("a fault in the mend is written down under its name ('ids') and the answer is refused as it stood",
      any("ids" in w and "narrate" in w for w in wheres) and len(sent) == 2 and "(not 'old_stone')" in back(sent), (wheres, back(sent)))
crashlog.CARRIED.clear()

# ---- a mend on a try the gate then sends back for something else is not counted
n0 = ids()
got, sent, err = ask("narrate", Narration, raw(text="The old_stone bridge by the mud_r_{road}."), raw(text="The old bridge."))
check("a joined word mended on a try sent back for a placeholder is not counted", got is not None and len(sent) == 2 and ids() == n0,
      (got, len(sent), ids() - n0))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
