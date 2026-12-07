"""Every kind of action the interpreter may read a line into, declared once. The typed contract (llm/contracts.ActionIntent), the
dispatch in scenes/world.py (on_<kind>), the audit's list of targeted kinds (engine/intent_audit.py) and how long each takes are all
derived from this table, and data_check verifies at start-up that every kind here has a handler on the scene, that the interpreter's
instructions describe every kind and no other, and that nothing is declared twice. Adding an action is one line here, one on_<kind>
method, and one line of description in the interpreter's instructions; forgetting any of the three is caught before play.

Fields:
  minutes   how long the action takes when it does not say itself (None: the handler decides, or it takes no time)
  targeted  the action is aimed at a person who must be here (the audit checks the target against the scene)
  verbs     the player's words that mean this kind surely enough that a plan without it is suspect: the audit
            (engine/intent_audit.py) flags a line with such a verb and no step of its kind. A verb may belong to several kinds
            ("give" is give, show or sell), and a kind may claim a verb that usually means another ("sleep" is wait, or buying a room)
  words     looser words that still mark a line as an action rather than talk ("go", "look", "drink"). With the verbs they are the one
            list that tells the mentor's and a hire's intercepts (scenes/world.py, scenes/party_actions.py) that a line naming someone
            is not said to them. Too loose to audit: "go" is in half of what a player types
  prompt    what the interpreter is told this kind is: the kinds block of its instructions (scenes/world_prompts.py INTERPRET_SYSTEM) is
            written from these, so it can never describe a kind nobody declared, or miss one
  needed_by_rest  (f416) when the game says no to a step of this kind, the steps after it are not done either: they were meant for
            where it would have taken the player, or for what it would have given them. False for a step nothing later rests on (a
            look, a draught, a prayer): 'I lie down on my cot and sleep till dawn' still sleeps when the cot cannot be used
  fills     (f646) the fields of the reading the interpreter is told to fill for this kind, by the field entries of its instructions
            and by this kind's own prompt: beyond those every kind has (summary, checks, mark, force), and beyond the target of a
            targeted kind. tools/sim/intent_fields_646_test.py holds this list to the instructions, and each field to being read
            by on_<kind>
  unread    (f646) those of them (the target among them) that on_<kind> does not read: a count where one is made, taken, shown
            or worn at a time, a person where the handler finds its own. The player is not yet told; the list only shrinks
  takes     (f845) what a step of this kind takes: "coin", the player's coin (a price, a fee, a stake); "goods", another's goods; "" nothing.
            The audit's "no" stands on a second reading that keeps such a step (engine/intent_audit.py TAKES)
  told_when (f888) a true/false key of data/rules/interpret.yaml: the reader is told this kind (its row, its schema) only while the key
            is on; the game knows it always (dispatch, clauses, ledger). "" for a kind told always
  item_in_pack  (f888) False: a step's item is no thing of the pack, so the clauses show it as read (scenes/world.py thing_named)
  note      what it is, for anyone reading this table"""
from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass

from engine import clock


@dataclass(frozen=True)
class Action:
    kind: str
    note: str
    minutes: int | None = None
    targeted: bool = False
    verbs: tuple[str, ...] = ()
    words: tuple[str, ...] = ()
    prompt: str = ""
    needed_by_rest: bool = True
    fills: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()
    audit_adds: bool = False       # (f699) the audit may add it where the first reading had none, when the line's own words ask for it
    takes: str = ""                # (f845) "coin" or "goods": what a step of this kind takes, declared (TAKING)
    told_when: str = ""            # (f888) an interpret.yaml key: the reader is told this kind only while it is on; the game knows it always
    item_in_pack: bool = True      # (f888) False: thing_named shows the step's item as read, with no pack lookup


TAKING = ("", "coin", "goods")

# (c108) The encounter reader offers the physical action in the same slot as every other deed.
QUARRY_ACTIONS = {
    "follow_the_groups_tracks": ("search", "", "follow the signs to see what made them; stop at the first sighting"),
    "observe_the_group_from_here": ("look", "inspect_quarry", "check what can be seen from here, including simply considering a future action"),
    "shadow_the_group": ("look", "shadow", "remain concealed and keep watching or following over time; fill stop with what ends the watch"),
    "approach_the_group": ("other", "close_in", "the hunter tries to get within reach of the group"),
    "draw_the_group_toward_me": ("other", "draw_closer", "the hunter tries now to attract the quarry to them, by an imitation, a signal or a named power; include a named power's id in ability"),
    "withdraw_from_the_group": ("other", "withdraw", "the hunter leaves the group without engaging"),
    "attack_the_group_from_cover": ("attack", "from_cover", "strike or shoot from hiding, trying to catch the group unaware"),
    "attack_the_group": ("attack", "", "attack openly"),
    "use_another_ability_on_the_group": ("ability", "", "use a named ability for a purpose OTHER than attracting the group; fill ability"),
}
QUARRY_STOPS = {
    "check_now": "one immediate look from here",
    "on_first_sight": "the maker of the tracks is seen",
    "when_the_group_rests": "the quarry beds down or falls asleep; the hunter stays awake",
    "after_the_stated_time": "a duration or time of day given by the player; fill wait_minutes or wait_until",
    "after_a_short_watch": "the player sets no end condition or duration",
}


ACTIONS: tuple[Action, ...] = (
    Action("move", "go to a place, or to a person elsewhere", fills=("destination",), words=("go", "walk", "head", "travel", "ride", "set out", "set off"),
           prompt="""they want to go to one of the PLACES, or to a person listed under PEOPLE ELSEWHERE.
               Moving within the current place - upstairs, to their room, to a table, a corner, the bar,
               across the street - is look, not move. Going up to, approaching or walking over to someone
               in PEOPLE HERE is never move: it is part of talking to them."""),
    Action("explore", "set out to find somewhere not on the map", fills=("seek",), words=("explore",),
           prompt="""they set out to find somewhere NOT on the PLACES list: follow a stream or trail to see where it leads,
               look for a shortcut or a hidden way, hunt for a cave, ruin or spring, wander off the path.
               Put what they look for in seek. Naming a place from PLACES is move, never explore."""),
    Action("look", "look around, or at something here", clock.LOOK_MINUTES, words=("look", "examine", "inspect", "listen"),
           needed_by_rest=False, prompt="""they look around or take in their surroundings, or think aloud with no one to answer"""),
    Action("search", "search this place", fills=("seek",), words=("search",),
           prompt="""they search, hunt, track, explore, scout or look for creatures, game, enemies or signs of them
               (fishing is other; herbs are forage)"""),
    Action("talk", "speak to someone here", clock.TALK_MINUTES, fills=("speech",), targeted=True,
           prompt="""they speak to, ask, whisper to, greet, approach or look for a PERSON in PEOPLE HERE,
               or keep talking in the current conversation. Any spoken words count as talk. Handing in, reporting or
               turning in finished work (a contract, a request) is talk to the clerk or to whoever asked for it."""),
    Action("leave_conversation", "end the conversation", 0,
           needed_by_rest=False, prompt="""they end the current conversation without going anywhere (a goodbye can include spoken words)"""),
    Action("buy", "buy a ware from someone here", takes="coin", fills=("ware", "item", "count"), targeted=True, verbs=("buy", "purchase", "sleep", "rest"), words=("order", "rent"),
           prompt="""they pay for, buy, rent, order or accept the price of something listed under FOR SALE.
               Handing someone money for something they offered ("I hand him the silver") is buy, not give."""),       # sleep, rest: a room
    Action("sell", "sell something to someone here", fills=("item", "count"), targeted=True, verbs=("sell", "give", "hand"),
           prompt="""they sell something from YOUR PACK to a person here who BUYS it"""),
    Action("ability", "use one of the character's abilities", fills=("ability",), verbs=("attack", "stab", "shoot", "kill", "cast", "heal"),
           needed_by_rest=False, prompt="""outside a fight, they use one of YOUR ABILITIES - only when they name it or plainly describe
               doing exactly what it does. Watching, noticing, studying or reading someone is look."""),
    Action("use", "use an item they carry", fills=("item", "count"), words=("use", "drink", "eat", "quaff"),
           needed_by_rest=False, prompt="""they drink, eat, apply or use a consumable or food from YOUR PACK"""),
    Action("drop", "drop an item here", fills=("item", "count"), verbs=("drop", "discard"),
           needed_by_rest=False, prompt="""they drop, leave or set down something from YOUR PACK"""),
    Action("pick_up", "pick something up from the ground", fills=("item", "count"), unread=("count",), words=("pick up", "loot"),
           prompt="""they pick up or take something listed ON THE GROUND HERE"""),
    Action("give", "give an item or coin to someone here", fills=("item", "count"), targeted=True, verbs=("give", "hand", "bribe"), words=("offer",),
           prompt="""they give or hand something from YOUR PACK or KEY ITEMS to a person here"""),
    Action("show", "show someone an item or key item", fills=("item", "count"), unread=("count",), targeted=True, verbs=("give", "hand", "show"), words=("present",),
           needed_by_rest=False, prompt="""they show, present or display something (usually from KEY ITEMS) to a person here"""),
    Action("discard", "throw an item away for good", fills=("item", "count"), verbs=("discard", "drop"),
           needed_by_rest=False, prompt="""they throw away, get rid of, burn or destroy something from KEY ITEMS"""),
    Action("store", "put an item in the item box", fills=("item", "count"), words=("stow",),
           needed_by_rest=False, prompt="""they put something into their ITEM BOX (only if one is here)"""),
    Action("retrieve", "take an item out of the item box", fills=("item", "count"),
           prompt="""they take something out of their ITEM BOX (only if one is here)"""),
    Action("equip", "wear or wield an item", fills=("item", "count"), unread=("count",), verbs=("equip", "wield", "wear"),
           prompt="""they equip, wield, wear, draw or put on gear from YOUR PACK"""),
    # (f888) no verbs or words: they feed the audit and the intercepts at import, which would change the game with the key off
    Action("put_away", "put away gear held or worn", fills=("item",), needed_by_rest=False, item_in_pack=False, told_when="put_away_read",
           prompt="""they put away, sheathe, sling or take off gear listed under WORN AND HELD, into their own pack, one
               step for each thing; item = the thing's name exactly as WORN AND HELD lists it. Into the ITEM BOX is store."""),
    Action("forage", "forage for herbs and materials", verbs=("harvest", "forage"),
           prompt="""they gather, forage, pick or collect herbs or plants"""),
    Action("craft", "make something from materials", fills=("item", "count"), unread=("count",), verbs=("craft", "forge"),
           prompt="""they make, brew, cook, forge, sew or craft something themselves - a RECIPE, or gear such as a
               jerkin, helm, spear or shield from materials in YOUR PACK"""),
    Action("work", "take, do or finish paid work for someone", targeted=True, words=("haul", "labour", "labor", "chop", "dig"),
           prompt="""they do work or labor for or with a person here: help them, haul, load, carry, dig, chop,
               tend - including taking up a job that person offered ("I'll take the job you mentioned")"""),
    Action("harvest", "skin or butcher a carcass", verbs=("harvest", "skin", "butcher"),
           prompt="""they skin, butcher, gut or harvest the bodies of creatures they killed. "Skin it and harvest what I can"
               is ONE harvest, never a harvest plus an other"""),
    Action("join_guild", "pay the fee and sign the register", takes="coin", verbs=("buy", "purchase", "join", "register"),
           prompt="""they join, sign up for or pay to enter the adventurers' guild, or say they want or hope to join it
               or its register (not a question about how)"""),
    Action("board", "read or ask about the contract board", unread=("target",), targeted=True, verbs=("buy", "join", "board"),
           needed_by_rest=False, prompt="""they read or look over the guild's contract board"""),
    Action("accept_quest", "take a contract or request", fills=("item",), verbs=("join",), words=("accept", "contract"),
           prompt="""they take a contract from the board (item = its number or name; "the delivery one", "I'll do this" and
               "I want to take this job" all count, with the CONTRACT BOARD below to pick from), or say yes to a request
               a person here just asked of them"""),
    Action("abandon_quest", "give a contract or request up", fills=("item",), verbs=("abandon",),
           needed_by_rest=False, prompt="""they give up a contract or request they hold (item = which)"""),
    Action("train", "train with a teacher", takes="coin", fills=("item",), unread=("target",), targeted=True, verbs=("train", "learn"),
           prompt="""they ask for or pay for training: drills, lessons in a skill, or to be taught a new ability
               (item = what they want to train or learn, in their words)"""),
    Action("learn_ability", "learn a taught ability", fills=("item",), verbs=("train", "learn"),
           prompt="""they choose one of the abilities an instructor just offered (item = its number or name)"""),
    Action("delve", "go down into a dungeon", words=("delve", "descend"),
           prompt="""at a dungeon: they go down, enter, press on, go deeper or continue to the next chamber"""),
    Action("leave_dungeon", "leave the dungeon",
           prompt="""in a dungeon: they turn back, climb out or leave"""),
    Action("commission", "order gear from a crafter", takes="coin", fills=("item", "count"), unread=("count", "target"), targeted=True, verbs=("buy", "purchase", "craft", "forge"),
           prompt="""they ask or pay a person here to make gear for them ("forge me a spear", "make me boots
               from these hides")"""),
    Action("wait", "wait, rest or sleep", fills=("wait_minutes", "wait_until"), verbs=("sleep", "rest", "wait"),
           needed_by_rest=False, audit_adds=True, prompt="""they wait, rest, linger, pass time or skip ahead"""),
    Action("attack", "attack someone or something", targeted=True, verbs=("attack", "stab", "shoot", "kill"), words=("hit", "fight"),
           prompt="""they attack a creature (in PEOPLE HERE with id wildlife) or start a fight. Killing, executing or
               finishing off a captive prisoner in PEOPLE HERE is attack, with that prisoner's id as target."""),
    Action("release", "release a captive", verbs=("release",),
           prompt="""they let a captive prisoner in PEOPLE HERE go free, spare them, or send them away unharmed - or
               release a tamed companion back into the wild"""),
    Action("hand_over", "hand a captive over", fills=("target",), verbs=("arrest", "surrender"),
           prompt="""they hand a captive prisoner over to the watch / a guard / the authorities (target = the prisoner)"""),
    Action("steal", "steal from someone here", 5, takes="goods", fills=("item",), targeted=True, words=("steal", "rob"),
           prompt="""they secretly take something that is not theirs: pick a pocket, lift or swipe an item from a stall, shelf,
               desk or person, slip something away unseen, or look through someone's things to take what they find.
               Item = what they take, in their words. Target = the person they take it from or whose it is, if any.
               Paying for something is buy, never steal. Asking for something is talk."""),      # the audit's theft words come from law.yaml
    Action("unlock", "pick or force a lock", fills=("item",), targeted=True,
           prompt="""they open a lock that is not theirs to open: pick it, jimmy it, break into a locked room, chest or door, or open
               one with a key they hold. Item = what is locked, in their words ("the back room", "the strongbox").
               Target = the person it belongs to, if any. Opening an ordinary unlocked door is move or look, never unlock."""),
    Action("pray", "pray, or keep a small rite, at a temple or anywhere", words=("pray", "kneel", "worship"),
           prompt="""they pray, kneel, light a candle, give thanks or keep a small rite - at a temple or shrine, or anywhere.
               Coins into a tithe box are give, not pray.""", needed_by_rest=False),
    Action("gamble", "stake coin on dice or cards with someone here", takes="coin", fills=("item",), targeted=True, verbs=("gamble", "wager", "bet"), words=("dice", "cards"),
           prompt="""they gamble: dice, cards or a wager with someone here. target: who they play with, if named. item: the stake
               as they named it ("2 silver"), else empty.""", needed_by_rest=False),
    Action("haggle", "bargain a price down before buying", takes="coin", fills=("ware",), targeted=True, verbs=("haggle", "bargain"),
           prompt="""they haggle, bargain or try to beat down the price of something listed under FOR SALE before buying it:
               ware and target as for buy. A plain purchase is buy."""),
    Action("other", "anything else: narrated as an attempt", clock.OTHER_MINUTES, verbs=("bribe",),
           prompt="""anything else they attempt, done where they stand: fishing, climbing onto a roof or a wall, barring a door,
               rigging a snare, swimming, carving a mark. Never a journey (move) or a hunt for creatures (search), and
               never a restatement of another action in the same line.""", needed_by_rest=False),
)

BY_KIND: dict[str, Action] = {a.kind: a for a in ACTIONS}
KINDS: tuple[str, ...] = tuple(a.kind for a in ACTIONS)
TARGETED: tuple[str, ...] = tuple(a.kind for a in ACTIONS if a.targeted)
TIME_COST: dict[str, int] = {a.kind: a.minutes for a in ACTIONS if a.minutes is not None}

VERB_KINDS: dict[str, tuple[str, ...]] = {}          # verb -> the kinds it may mean, from the rows above
for _a in ACTIONS:
    for _v in _a.verbs:
        VERB_KINDS[_v] = VERB_KINDS.get(_v, ()) + (_a.kind,)
ACTION_WORDS: frozenset[str] = frozenset(w for _a in ACTIONS for w in _a.verbs + _a.words)

# (f886) the forage row as the reader is told it with interpret.yaml forage_seek_told on: what is gathered goes in seek
FORAGE_SEEK = dataclasses.replace(BY_KIND["forage"], fills=("seek",), prompt=BY_KIND["forage"].prompt + ". Put what they gather in seek.")


def table(forage_seek: bool, on: frozenset[str] = frozenset()) -> tuple[Action, ...]:
    """(f886) The table the reader is told: as declared, or with the forage row that asks for seek (interpret.yaml forage_seek_told).
    (f888) `on`: the told_when keys that are on; a row keyed to one that is not is left out."""
    return tuple(FORAGE_SEEK if forage_seek and a.kind == "forage" else a for a in ACTIONS if not a.told_when or a.told_when in on)


def forage_seek_told() -> bool:
    """(f886) interpret.yaml forage_seek_told as it is now: which table, and which text, the reader is told."""
    from engine import candidates
    return candidates.I.get("forage_seek_told") is True


def keys_on() -> frozenset[str]:
    """(f888) The told_when keys of the table that interpret.yaml has on now."""
    from engine import candidates
    return frozenset(a.told_when for a in ACTIONS if a.told_when and candidates.I.get(a.told_when) is True)


def is_told(kind: str) -> bool:
    """(f888) Whether the reader is told this kind now: always, unless its row is keyed to a key that is off."""
    key = BY_KIND[kind].told_when
    return key == "" or key in keys_on()


def told(kind: str) -> Action:
    """(f886) A kind's row in the table the reader is told now, so what is read of a step is what it was asked to fill. (f888) A kind
    not told now keeps its declared row."""
    return {a.kind: a for a in table(forage_seek_told(), keys_on())}.get(kind) or BY_KIND[kind]


STATIVE = ("am", "'m", "was", "were", "do", "don't", "did", "didn't", "have", "'ve", "had", "haven't", "hadn't", "will", "'ll", "won't", "would", "wouldn't",
           "'d", "can", "can't", "cannot", "could", "couldn't", "should", "shouldn't", "might", "may", "must", "think", "thought", "know", "knew", "guess",
           "suppose", "hope", "see", "saw", "understand", "mean", "meant", "want", "wanted", "need", "reckon", "agree", "disagree", "like", "feel", "felt",
           "remember", "believe", "trust", "owe", "hear", "heard", "wonder", "doubt", "bet", "got", "get", "prefer", "expect", "imagine", "figure", "say",
           "said", "tell", "told", "thank", "promise", "swear", "admit", "confess", "apologise", "apologize", "hate", "love", "miss", "appreciate", "wish",
           "fear", "suspect", "assume", "insist", "mind", "care", "dare", "intend", "plan", "forgot", "forget", "wasn't", "weren't", "ain't", "hadn't",
           "be")                                                       # (f420) "I'll be fine" is how they are, not a deed
_NOT_STATIVE = r"(?!(?:" + "|".join(re.escape(w) for w in STATIVE) + r")\b)"
FIRST_PERSON = re.compile(r"^(?:i|we)\s+" + _NOT_STATIVE + r"([a-z]+)\b")
# (f420) what the player says they are about to do: "I'll check these woods", "I am going to scan the trees", "I'm taking the bounty"
INTENDING = re.compile(r"^(?:i|we)(?:'ll|\s+will|\s+shall|'m going to|'m gonna|\s+am going to|'re going to|\s+are going to)\s+" + _NOT_STATIVE
                       + r"([a-z]+)\b|^(?:i|we)(?:'m|\s+am|'re|\s+are)\s+(?!(?:thinking|wondering|hoping|feeling|guessing|wanting|needing|going|getting|"
                       r"sorry|fine|good|okay|ok|ready|here|not|just|still)\b)([a-z]+ing)\b")


def first_person_action(text: str, addressee_present: bool = False) -> bool:
    """(f369) 'I whistle an old tune', 'I take the road to Eldervale', 'I practise sword forms': a line that opens on the player doing
    something is an action, whatever words follow, and never an answer to the hire who spoke last. 'I think so', 'I don't know, Bram' and
    'I'm fine' open on what the player thinks or is, and stay answers. (f420) So does what they say they are about to do ("I'll check
    these woods for any more black bears", "I'm going to scan the trees"): those went to the hire as chat, and the woods were never
    searched. But said to someone who is here ("I'll take the contract", to the clerk), it is words said to them (addressee_present):
    five contracts taken that way lost their words, and the clerk never answered."""
    low = (text or "").strip().lower().lstrip("\"'").replace("\u2019", "'")
    if low.rstrip().endswith("?"):
        return False
    if INTENDING.match(low):
        return not addressee_present
    return bool(FIRST_PERSON.match(low))


def action_re(extra: tuple[str, ...] = ()) -> re.Pattern:
    """A pattern that matches any action word as a whole word (longest first, so "set out" wins over "out"). `extra` adds a caller's own
    words: the party's hire and dismiss, which scenes/party_actions.py reads itself and which are not action kinds."""
    words = sorted(set(ACTION_WORDS) | set(extra), key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")\b")


ACTION_RE: re.Pattern = action_re()

# (f373) set phrases of assent that carry an action word ('go ahead', 'go for it'): an answer, not a step. (f846) Here, read by the party
# and by the question rule's bare command (engine/questions.py)
ASSENT = re.compile(r"\b(go ahead|go for it|go on then|go on(?=\s*[,.!]|\s*$)|do it|do so|do that|sounds good|good to go)\b")
# (f386) the words of going in a proposal to the party. (f846) Here, the one list: read by the party and by the question rule's deed
# of going (engine/questions.py moving)
GO_WORDS = re.compile(r"\b(go|going|head|heading|move|moving|move out|push on|push ahead|pushing|press on|set out|set off|make (?:our|my) way|"
                      r"travel|travell?ing|walk|walking|return|returning|get back|get going|keep going|carry on|continue|march|ride|riding|"
                      r"leave|leaving|cross|onward|onwards|forward)\b", re.I)


def prompt_block(compact: tuple[str, ...] = (), rows: tuple[Action, ...] | None = None) -> str:
    """(c108, c160) A quarry reading shortens overlapping examples. Each offered kind still has its own instruction. (f886) rows: the
    table told (table()); (f888) when not given, table(False), every keyed kind off: today's block."""
    lines = []
    for action in table(False) if rows is None else rows:
        instructions = action.note if action.kind in compact else action.prompt or action.note
        lines.append(f"  {action.kind} - {' '.join(instructions.split())}")
    return "\n".join(lines)


def problems(scene_class, interpreter_text: str, rows: tuple[Action, ...] | None = None) -> list[str]:
    """What does not agree: a kind with no on_<kind> on the scene, a kind the interpreter's instructions do not describe (or describe
    without declaring here), a kind declared twice, a field told to a kind that the reading does not have. (f886) rows: the table
    told with that text (table()); (f888) table(False) when not given. Every kind of ACTIONS has its handler, told or not."""
    rows = table(False) if rows is None else rows
    out = []
    seen = set()
    for a in rows:
        if a.kind in seen:
            out.append(f"action '{a.kind}' is declared twice")
        seen.add(a.kind)
        if a.takes not in TAKING:
            out.append(f"action '{a.kind}' takes '{a.takes}', which is none of {list(TAKING)}")      # (f845)
    for a in ACTIONS:                                     # (f888) the game dispatches every kind, told now or not
        if not hasattr(scene_class, f"on_{a.kind}"):
            out.append(f"action '{a.kind}' has no on_{a.kind} handler on the scene")
    import re
    block = interpreter_text.split("\nkind:\n", 1)[-1].split("\nchecks:", 1)[0]          # the kinds, not the checks listed after them
    described = set(re.findall(r"^  ([a-z_]+) +- ", block, re.M))
    kinds = [a.kind for a in rows]
    for k in kinds:
        if k not in described:
            out.append(f"action '{k}' is not described in the interpreter's instructions")
    for k in described - set(kinds):
        out.append(f"the interpreter's instructions describe '{k}', which is not a declared action")
    from llm.contracts import ActionIntent                              # (f646) here: the contract's kinds are written from this table
    fields = set(ActionIntent.model_fields)
    for a in rows:
        told = set(a.fills) | ({"target"} if a.targeted else set())
        out += [f"action '{a.kind}' is told to fill '{f}', which the reading does not have" for f in sorted(set(a.fills) - fields)]
        out += [f"action '{a.kind}' declares '{f}' as not read, which it is not told to fill" for f in sorted(set(a.unread) - told)]
    return out


TAKEN_ONESELF = re.compile(r"\bi(?:'ll|'d|\u2019ll|\u2019d)?(?:\s+\w+)?\s+(?:drink|eat|quaff|swallow|sip|gulp|chew|down|swig)\b|\bmyself\b")


def takes_oneself(text: str) -> bool:
    """(f645) Does the line say, in the first person, that its speaker takes a thing themself ("I drink", "I quickly eat", "on
    myself")? "I have Odly drink it" does not."""
    return bool(TAKEN_ONESELF.search(text.lower()))
