"""The mentor: an adventurer who takes a new character for one of her own late party, and goes along on their first contract, a wolf hunt
in the Greywood that a troll interrupts. She is a person of the world like any other; what is hers alone is here and in
data/world/mentor.yaml: when she comes over, what she says of her own accord and when (moment_of), what she hands over, what she saw of a
fight, and the sheets of the two set fights. The engine owns every step and every figure; nothing the model says can add or change one.

A character's stage, on their own record: "" -> met (she came over once, f859) -> board (her hunt is on the board) -> hunt (taken: she
goes along) -> harvest (the wolves are dead) -> done (handed in, or she is gone, or they took other work)."""
from __future__ import annotations

import random
import re
import zlib
from collections import Counter
from pathlib import Path

from core import yamlio

import config

from core.models import KeyItem
from engine import battlefield, clock, combat, inventory, money, noticing, party, quests, slots
from engine.facts import decided
from npc import letters, unasked, voiced

M = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "world" / "mentor.yaml").read_text(encoding="utf-8"))
NAME = M["name"]
ID = M["npc"]["id"]
G = quests.G


def state(player) -> dict:
    return player.mentor


def stage(player) -> str:
    return player.mentor.get("stage", "")


def set_stage(player, name: str) -> None:
    player.mentor["stage"] = name


def may_appear(player, minutes: int, location: str, parent: str | None) -> bool:
    """May she come over to this character? Neither skipped nor `never`, not met yet, still new (no higher than the gate's level, no
    contract ever handed in), and in Parth or a part of it. (f859) Whether she is about and free is hers (about_and_free)."""
    if player.mentor.get("skipped") or player.mentor.get("never") or stage(player):
        return False
    if player.character.level > M["gate"]["max_level"] or player.guild_done:
        return False
    return M["gate"]["place"] in (location, parent)


WALKS = ("hunt", "harvest")                  # (f1056) the stages at which she goes along, from the taking to the hand-in
MOVED_ON = "mentor_moved_on"                 # (f859) the world state's key: set when her record left alive at the lesson's end (moved_on)


def about_and_free(npc, minutes: int, world) -> bool:
    """(f859) Her record's own reading: she stands in a place, not gone, not stepped away, and within her role's hours."""
    return (npc is not None and bool(npc.location) and not npc.gone and npc.away_until <= minutes
            and clock.in_hours(minutes, world.roles[npc.role].hours))


# (f1055) what a row's `when` may ask for: the words of now(), and (f1056) those that an event brings with it, by event
NOW = ("stage", "badge", "armed", "draught", "place", "desk", "troll", "owed", "through", "days", "last_day", "keepsake", "close", "answered")
EVENTS = {"approach": (), "signed": (), "taken": (), "arrived": (), "fight": ("fight",), "round": ("fight", "phase", "quiet", *noticing.NOTICES),
          "refused": ("fight", "how"), "won": ("fight", "short", "alone", "gave_draught"), "rested": (), "hall": (), "paid": ()}
WHEN = ("event", "handed", *NOW, *dict.fromkeys(word for brings in EVENTS.values() for word in brings))
# what her texts may name, and what the `when` must then say, one value or any of several
SLOTS = {"who": {}, "fee": {}, "weapon": {"armed": True}, "weapon_a": {"armed": True}, "left_things": {"event": ("fight", "round", "refused")},
         "times": {"held": (True, 2)}, "blow": {"first_down": True}, "left": {"first_down": True}, "unused": {"unused": True},
         "rounds": {"unused": True}, "bites": {"open": True}, "spared_things": {"short": True},
         **{k: {"event": "won", "fight": "wolves"} for k in ("best", "best_words", "best_line", "worst", "worst_words", "worst_line")},
         **{k: {"handed": "keepsake"} for k in ("animal", "animal_a", "animal_why", "animal_words", "animal_line")}}
# (f1055) what a row of what she knows may ask for: the words of now(), those of the fight she stands by, `fight` no by none, what is kept of the
# hunt, and whether the board has work for them; and what it may name
KNOWS_WHEN, FIGHTS = (*NOW, *EVENTS["round"], "gave_draught", "downs", "posted"), ("wolves", "troll", "other")
KNOWS_SLOTS = {"fee": {}, "pay": {"stage": ("board", *WALKS)}, "best": {"stage": "harvest"}, "worst": {"stage": "harvest"},
               "left_things": {"fight": FIGHTS}, "hurt": {"fight": FIGHTS}, "unused": {"unused": True}, "rounds": {"unused": True}, "bites": {"open": True},
               "posted": {"posted": True}, **dict.fromkeys(("animal", "animal_a", "animal_why"), {"keepsake": True}),
               **dict.fromkeys(("e_level", "e_done", "board_active", "hire", "lands"), {})}
# (f1058) what a line of her letter may ask for: the words of now(), what she has told them, and what is kept of the hunt; and what it may name
LETTER_WHEN = (*NOW, "told", "gave_draught", "downs")
LETTER_SLOTS = {"times": {"downs": True}, "buy": {"answered": "buy"}}


def now(player, seen, npc, world, minute: int) -> dict:
    """(f1055) What is true for this character where they stand, read from the records and never stored: `seen` her regard for them, `npc`
    her record. A word is no or yes, a number (at least so many), or one of a few."""
    m, st = player.mentor, stage(player)
    paid = m.get("paid")
    return {"stage": st or "new", "badge": bool(player.guild_rank), "armed": not empty_handed(player.character),
            "draught": any(i.good == M["hunt"]["potion"] for i in player.character.inventory),
            "place": _ground(world, player.location), "desk": "open" if clock.in_hours(minute, world.roles["guild_clerk"].hours) else "shut",
            "troll": bool(m.get("troll_done")), "owed": st == "harvest" and has_contract(player),
            "through": paid is not None, "days": 0 if paid is None else (minute - paid) // clock.MINUTES_PER_DAY,
            "last_day": 0 < npc.stays_until - minute <= clock.MINUTES_PER_DAY, "keepsake": bool(m.get("keepsake")),
            "close": seen.trust >= M["close"], "answered": {i: (minute - a["minute"]) // clock.MINUTES_PER_DAY for i, a in seen.answers.items()}}


def true_of(event: str, seen, npc, world, minute: int, *players, **brought) -> dict:
    """(f1054) What is true at `event` for the characters `players` at once: what is so for the first of them (now), and what the event
    brings with it (EVENTS); but they are armed only when none of them is empty-handed (f859)."""
    return {**now(players[0], seen, npc, world, minute), "armed": not any(empty_handed(p.character) for p in players), **brought, "event": event}


def moment_of(true: dict, who: str, seen, player):
    """(f1054) What she says unasked when this is `true` (true_of) to a character who knows her as `who`: the first row of mentor.yaml `day`
    that holds and that she has not said to them yet, as a moment (npc/unasked.py), or None. `seen`: her regard for them."""
    row = unasked.pick(M["day"], true, seen.told)
    return row and unasked.moment(row, slots_of(true, who, seen, player))


def slots_of(true: dict, who: str, seen, player) -> dict[str, str]:
    """(f1056) What her texts may name of this character: what they answered her, what the event brings in words, what she saw them do, the
    animal it comes to, the fee, and what they hold to draw."""
    weapon, saw = weapon_in_hand(player.character), player.mentor.get("saw")
    return {**{i: a["words"] for i, a in seen.answers.items()}, **{k: v for k, v in true.items() if isinstance(v, str)},
            **seen_in(M["saw"]["best"], saw), **seen_in(M["saw"]["worst"], saw), **animal_of(player),
            "who": who, "fee": money.words(G["joining_fee"]), "weapon": weapon, "weapon_a": a(weapon)}


def seen_in(rows: list[dict], saw: dict | None) -> dict[str, str]:
    """(f1056) The texts of the first of these rows that is true of how they fought (`saw`, a review of engine/noticing.py), filled. Of one whose
    fights she saw nothing of, the last row's, which asks nothing."""
    seen = noticing.words(saw) if saw else {}
    row = next(r for r in rows if unasked.holds(r, seen))
    figures = {"times": times(seen.get("downs", 0)), "killed_with": seen.get("killed_with") or "", "unused": seen.get("unused", "")}
    return {k: unasked.fill(v, figures) for k, v in row.items() if k != "when"}


def animal_of(player) -> dict[str, str]:
    """(f1056) The animal she cuts for this character, and why that one (mentor.yaml keepsakes)."""
    cut = seen_in(M["keepsakes"], player.mentor.get("saw"))
    return {**cut, "animal_a": a(cut["animal"])}


def keepsake(player, minute: int) -> KeyItem:
    """(f1056) The animal itself, for this character to keep."""
    cut, K = animal_of(player), M["keepsake_item"]
    return KeyItem(id=f"{ID}_keepsake", name=unasked.fill(K["name"], cut), description=unasked.fill(K["description"], cut), source=NAME, day=clock.day(minute))


def seen_through(player) -> bool:
    """(f1058) Whether she saw this character through their first contract: she was there to the end of it, the troll's, and it is paid."""
    return bool(player.mentor.get("troll_done")) and player.mentor.get("paid") is not None


def letter_to(player, seen, npc, world) -> letters.Letter:
    """(f1058) What her letter has to say to this character (mentor.yaml letter), by what was true the morning she wrote it and left, however
    late it is found. `seen`: her regard for them."""
    downs = player.mentor.get("saw", noticing.UNSEEN)["downs"]
    true = {**now(player, seen, npc, world, npc.stays_until), "gave_draught": bool(player.mentor.get("gave_draught")), "downs": downs}
    return letters.written(M["letter"], true, seen.told, {"times": times(downs), **{i: a["words"] for i, a in seen.answers.items()}})


def letter_item(words: str, minute: int) -> KeyItem:
    """(f1058) The letter itself, for this character to keep and to read again."""
    L = M["letter"]["item"]
    return KeyItem(id=f"{ID}_letter", name=L["name"], description=f"{L['description']}\n\n{words}", source=NAME, day=clock.day(minute))


def doing(player, fight=None) -> str:
    """(f1056) What she is at while she goes along with this character (mentor.yaml activities): by the fight there is, else by where they
    stand and how far the lesson has gone."""
    if fight is not None:
        key = "troll" if fight.mentor_troll else "fight"
    elif player.location != M["hunt"]["place"]:
        key = "walk"
    else:
        key = "hunt" if stage(player) == "hunt" else "rest" if player.mentor.get("troll_done") else "harvest"
    return M["activities"][key]


def _ruled() -> dict[str, str]:
    """(f1055) The figures of the rules that she can teach."""
    first, hit = G["ranks"]["E"]["requires"], combat.RULES["hit"]["base"]
    return {"e_level": in_words(first["level"]), "e_done": in_words(first["completed"]), "board_active": in_words(G["base_active"]),
            "hire": money.words(party.P["hire_base"]), "lands": in_words(round(hit / 10))}


def kept_of_hunt(player) -> dict:
    """(f1058) What is kept of a character's hunt with her: whether they got the draught into her, and how often she caught them."""
    return {"gave_draught": bool(player.mentor.get("gave_draught")), "downs": (player.mentor.get("saw") or noticing.UNSEEN)["downs"]}


def knows(line: str, player, seen, npc, world, minute: int, beside=None, posted=()):
    """(f1055) What she has of her own to answer `line` with, said by this character (npc/authored.py lines_for): the rows of mentor.yaml
    npc.knows that bear on it and are true now, and what each condition of a fight does; those that ail them in the fight she stands `beside`
    (it, and their fighter in it) whatever is said; and where the two of them stand. One she has not met, or meets masked, has no lesson with
    her. `posted`: what the board has for them."""
    from npc import authored
    fight, me = beside or (None, None)
    true = {**dict.fromkeys(KNOWS_WHEN, False), **now(player, seen, npc, world, minute), **kept_of_hunt(player), "fight": "", "posted": bool(posted), **({} if seen.met else {"stage": "new"}),
            **(round_facts(fight, me, player) if me else {})}
    hunt = next((q for q in (*player.quests, player.mentor.get("posting")) if q and q.get("mentor")), None)
    slots = {**slots_of(true, "", seen, player), **_ruled(), "pay": money.words(hunt["coins"]) if hunt else "", "hurt": combat.condition(me) if me else "",
             "posted": posted[0] if posted else ""}
    T = M["conditions"]
    does = {**conditions(), **T["says"]}
    ails = [k for k in does if me and k in me.statuses]
    taught = [{"id": k, "asked": [T["asked"].format(status=k)], "text": T["text"].format(status=k, does=does[k])} for k in does if k not in ails]
    own = authored.known_lines({"knows": [*M["npc"]["knows"], *taught]}, line, true, seen.told, slots)
    return own._replace(rows=(*(("", T["ails"].format(status=k, does=does[k])) for k in ails), *own.rows), stands=tuple(stands(player, seen, minute)))


def stands(player, seen, minute: int) -> list[str]:
    """(f1055) Where she stands with this character (mentor.yaml stands), by the records and the first that is true: `seen` is her regard for
    the face they show. Then how long she has known them, and what she sees of one who is not masked."""
    from engine import look, public_identity, truth
    st, c, S = stage(player), player.character, M["stands"]
    states = {"new": not seen.met, "hunt": st == "hunt", "harvest": st == "harvest", "board": st == "board" and not has_contract(player),
              "done": st == "done" and bool(player.mentor.get("troll_done") or player.mentor.get("paid")), "met": not player.guild_rank, "without": True}
    shown = look.at_a_glance(c.people, truth.player_pronoun(c)) if public_identity.visible_ref(player, c.id) == c.id else ""
    also = {"since": seen.met and seen.first_met >= 0 and {"when": ago(clock.day(minute) - clock.day(seen.first_met))},
            "looks": shown and {"people_a": shown}, "armed": shown and not empty_handed(c) and {"weapon_a": a(weapon_in_hand(c))}}
    return [S[next(k for k, true in states.items() if true)], *(S[k].format(**slots) for k, slots in also.items() if slots)]


# ---------- what an event of a fight brings (f1056)

def owed(player) -> int:
    """How many wolves the contract they hold of hers still asks for."""
    return next((max(0, q["count"] - q["progress"]) for q in player.quests if q.get("mentor")), 0)


def fight_facts(fight, me) -> dict:
    """Which fight it is, one of the lesson's two or any other, and the foes of `me`, a fighter of it, as somebody beside it would say them."""
    return {"fight": "troll" if fight.mentor_troll else "wolves" if fight.mentor else "other",
            "left_things": things([combat.kind_word(_world().bestiary, x) or combat.plain_name(x.name) for x in fight.foes_of(me)])}


def round_facts(fight, me, player) -> dict:
    """What the round just decided brings for the character `player`, `me` their fighter: of the troll, how far it has gone; of any other
    fight what is worth a word (engine/noticing.py), and whether she kept quiet in the round before and nothing was held in this one."""
    out = fight_facts(fight, me)
    if fight.mentor_troll:
        return {**out, "phase": "held" if fight.waits_on_word else "hurt" if fight.mentor_phase == 1 else ""}
    seen = noticing.notices(fight, me, [i for i in player.character.inventory if i.good == M["hunt"]["potion"]])
    out |= {**dict.fromkeys(seen, True), "quiet": "held" not in seen and str(decided(fight) - 1) not in fight.mentor_beats}
    if "held" in seen:
        out["held"] = player.mentor.get("saw", noticing.UNSEEN)["downs"] + seen["held"]["times"]
        out["times"] = times(out["held"])
    if down := seen.get("first_down"):
        out |= {"blow": f"your {down['what'] or weapon_in_hand(player.character) or 'fists'}", "left": "one is" if down["left"] == 1 else f"{in_words(down['left'])} are"}
    if "unused" in seen:
        out |= {"unused": seen["unused"]["ability"], "rounds": in_words(decided(fight))}
    if "open" in seen:
        out["bites"] = times(seen["open"]["bites"])
    return out


def won_facts(fight, me, short: int) -> dict:
    """What a fight won brings for `me`, a character's fighter in it: how many wolves the contract is still `short` of, whether they fought it
    alone, and whether they got a healing draught into her."""
    draught = inventory.GOODS[M["hunt"]["potion"]].name
    return {"fight": fight_facts(fight, me)["fight"], "short": bool(short), "spared_things": things([M["hunt"]["creature"]] * short),
            "alone": not any(x.id != me.id and not battlefield.hostile(me, x) for x in fight.fighters),
            "gave_draught": any((f.kind, f.by, f.on, f.what) == ("item", me.id, combat.MENTOR, draught) for f in fight.facts)}


# ---------- how a figure or a thing is said (f1056)

def in_words(n: int) -> str:
    return next((word for word, k in WORD_NUM.items() if k == n), str(n))


def times(n: int) -> str:
    return {1: "once", 2: "twice"}.get(n) or f"{in_words(n)} times"


def ago(days: int) -> str:
    return {0: "today", 1: "yesterday"}.get(days) or f"{in_words(days)} days ago"


def a(thing: str) -> str:
    """A thing with the article it takes: a spear, an arbalest, paired stilettos, and none before a name."""
    return ("" if thing.endswith("s") or thing[:1].isupper() else "an " if thing[:1] in "aeiou" else "a ") + thing


def things(names: list[str]) -> str:
    """Things by their names, counted: "two wolves and a bandit"."""
    said = [a(name) if n == 1 else f"{in_words(n)} {quests.plural(name)}" for name, n in Counter(names).items()]
    return " and ".join(x for x in (", ".join(said[:-1]), *said[-1:]) if x)


def _ground(world, place_id: str) -> str:
    """Where they stand, as her rows part it: the hunt's wood, the guild house, a room, the streets of her town, or anywhere else."""
    from engine import pulse, stay
    if place_id == M["hunt"]["place"]:
        return "wood"
    place = world.places.get(place_id)
    if place is None or pulse.town_of(world, place_id) != M["gate"]["place"]:
        return "afield"
    return "hall" if place.type == "guild" else "room" if stay.indoors(place) else "street"


def hall_of(world) -> str | None:
    """(f859) The guild hall of her town: the one place she goes back to (the guild-type place whose parent is the gate's place)."""
    return next((p.id for p in world.places.values() if p.type == "guild" and p.parent == M["gate"]["place"]), None)


def journal_text(player) -> str:
    """(f859) Her journal line for this character, from their own record: the lesson running, from the signing to the hand-in, the lesson run
    to its end with the troll, or a character who knows her and took no lesson."""
    J = M["journal"]
    if stage(player) in ("board", *WALKS):
        return J["lesson"]
    if stage(player) == "done" and player.mentor.get("troll_done"):
        return J["after"]
    return J["known"]


def rank_lines() -> list[str]:
    """What it takes to climb the ranks, straight from the guild's rules so it can never drift."""
    out = []
    for letter, r in G["ranks"].items():
        req = r.get("requires")
        if req:
            out.append(f"{letter}: level {req['level']} and {req['completed']} contracts")
    return out


def topic_text(topic: str) -> list[str]:
    if topic == "ranks":
        return [f"{M['approach']['topic_ranks_intro']}\n" + "; ".join(rank_lines()) + ".", M["approach"]["topic_ranks_outro"]]
    if topic == "board":
        return [M["approach"]["topic_board"].format(active=G["base_active"])]
    if topic == "joining":
        return [M["approach"]["topic_joining"].format(fee=money.words(G["joining_fee"]))]
    return []


def pick_topic(text: str) -> str:
    """Which of the three guild subjects a line asks about, so the exact answer is given; '' when it is about something else."""
    from llm import embed
    if len((text or "").split()) >= 2:
        sims = embed.whole(text, [TOPIC_ABOUT[t] for t in ("ranks", "board", "joining")])
        if sims is not None:
            best = max(range(3), key=lambda i: sims[i])
            return ("ranks", "board", "joining")[best] if sims[best] >= config.SIM_TOPIC + 0.05 else ""
    words = set(w.strip(".,!?'\"").lower() for w in (text or "").split())
    for topic, keys in M["approach"]["topic_words"].items():
        if words & set(keys):
            return topic
    return ""


def make_contract(now: int) -> dict:
    """The first contract: three wolves in the Greywood, still there if the player has to try again (f491: no contract runs out)."""
    H = M["hunt"]
    q = quests._quest("hunt", "F", H["title"], now, place=H["place"], creature=H["creature"], count=H["count"])
    q["mentor"] = True
    return q


def has_contract(player) -> bool:
    return any(q.get("mentor") for q in player.quests)


TUTORIAL_STAGES = ("board", "hunt")


def tutorial_on(player) -> bool:
    """While she is teaching, the guild's board shows only her hunt, and the hunt cannot be put down."""
    return stage(player) in TUTORIAL_STAGES


def board_hers(player, free: bool) -> bool:
    """(f859) The board holds her one posting from the approach on (doc 48 beat 1), (f1056) while she is `free` to go along, and nothing
    else until the wolves of it are dead."""
    return stage(player) == "hunt" or free and stage(player) in ("met", "board")


def tutorial_board(player, minutes: int) -> list[dict]:
    """The only posting on the board during the lesson: the wolf hunt, until the player has taken it."""
    if has_contract(player):
        return []
    post = player.mentor.get("posting")
    if not post:
        post = player.mentor["posting"] = make_contract(minutes)
    return [post]


def combat_facts() -> str:
    """How hitting works, from the combat rules themselves, so she can teach it without ever inventing a number."""
    r = combat.RULES
    h = r["hit"]
    st = r["statuses"]
    return (f"HIT CHANCE: against an enemy of equal footing an attack lands about {h['base']} times in 100. It rises with the attribute your weapon "
            f"draws on (it is listed on your character sheet) and falls with the enemy's Dexterity. Gear and passives that add accuracy raise it; "
            f"anything that adds evasion to the enemy lowers it. Being blinded costs {-st['blinded']['accuracy']} points of accuracy, being "
            f"frightened or slowed {-st['frightened']['accuracy']}. Fighting from higher ground than the enemy adds {r['elevated_accuracy']}. A bow "
            f"loses {h['point_blank']} points against an enemy already on top of you, so step back first. It is never below {h['min']} or above "
            f"{h['max']}. The last {h['graze_band']} points under it are grazes, which only do half damage. To land more: raise the weapon's "
            f"attribute when you level, wear gear that adds accuracy, choose passives that add it, and fight from the high ground.")


def conditions() -> dict[str, str]:
    """What each condition in a fight does, by its name, from the combat rules: nothing of it is invented."""
    st = combat.RULES["statuses"]
    pct = lambda k, f: st[k][f]
    return {"burning": f"an ignite, half the blow that set it, burned over {combat.RULES['ignite']['rounds']} turns; only the strongest burn counts.",
            "bleeding": f"an open wound, sized by the blow that made it; it does nothing by itself, but every weapon blow it takes after that, from anyone, makes it bleed again, armor or not. Only the biggest wound counts. It closes after {combat.RULES['bleed']['rounds']} turns, or when healed or bandaged; the dead and the bloodless cannot bleed.",
            "poisoned": f"every dose is a stack that hurts each turn, and each new dose keeps all of them going for {combat.RULES['poison']['rounds']} more turns.",
            "slowed": f"{-pct('slowed', 'evasion')} points harder to dodge with and {-pct('slowed', 'accuracy')} points worse at hitting.",
            "prone": f"knocked down, it loses its next turn getting up, and is {-pct('prone', 'evasion')} points easier to hit.",
            "stunned": "it loses its next turn.",
            "frightened": f"{-pct('frightened', 'accuracy')} points worse at hitting, and an afraid enemy hangs back instead of closing in.",
            "blinded": f"{-pct('blinded', 'accuracy')} points worse at hitting.",
            "weakened": f"it hits {-pct('weakened', 'power')}% softer.",
            "exposed": f"its protection is {-pct('exposed', 'protection')}% lower.",
            "marked": f"it takes {pct('marked', 'taken')}% more damage.",
            "befuddled": "its next attack goes at a random fighter, friend or foe.",
            "grappled": f"held fast, {-pct('grappled', 'evasion')} points easier to hit."}


def status_facts() -> str:
    return "CONDITIONS IN A FIGHT (each lasts only a few rounds): " + " ".join(f"{k}: {does}" for k, does in conditions().items())


def _world():
    """(f434) The authored world, parsed once for the whole run (world/loader.py authored)."""
    from world.loader import authored
    return authored()


BUILDS = ("melee", "ranged", "caster", "support")


def build_of(character) -> str:
    """How this player fights, for the wording of her lessons: melee, ranged, caster or support."""
    from core.models import Archetype
    from engine import items
    arch = getattr(character, "archetype", None)
    if arch == Archetype.MAGE:
        return "caster"
    if arch == Archetype.SUPPORT:
        return "support"
    weapon = (character.equipment or {}).get("main_hand")
    try:
        if weapon and items.base_of(weapon).reach == "ranged":
            return "ranged"
    except Exception:
        pass
    return "melee"


def weapon_in_hand(character) -> str:
    """(f1054) What they hold to draw, by the name of its kind ("spear"): "" for nothing, or for wraps on their fists."""
    from engine import items
    weapon = (character.equipment or {}).get("main_hand")
    if weapon is None:
        return ""
    base = items.CATALOG.get(weapon.base)
    if base is None:
        return weapon.name
    return "" if "unarmed" in (base.tags or []) else base.name


def empty_handed(character) -> bool:
    """(f385) Nothing in their hands to draw: no weapon, or wraps on their fists."""
    return not weapon_in_hand(character)


def line(player, key: str, seed=0, minute: int | None = None) -> str:
    """One of the phrasings of a lesson, for this build. The same advice each time, said a little differently on a retry. minute: the game
    minute, for what a slot may name (engine/slots.py)."""
    L = M["lessons"][key]
    build = build_of(player.character)
    if build == "melee" and isinstance(L, dict) and L.get("unarmed") and empty_handed(player.character):
        build = "unarmed"                                   # (f385) "Draw. Now." to someone with nothing to draw
    options = L[build] if isinstance(L, dict) else L
    options = slots.fit(options, player.character, minute)     # (f836) the slots filled from their own record; a line nothing fills is not said
    seen = {build}
    while not options and isinstance(L, dict) and M["slot_fallback"].get(build) not in (None, *seen):    # (f836) none left: another build's lines
        build = M["slot_fallback"][build]
        seen.add(build)
        options = slots.fit(L[build], player.character, minute)
    said = player.mentor.setdefault("said", {})
    n = said.get(key, 0)
    said[key] = n + 1
    return slots.pick(options, n + zlib.crc32(f"{seed}:{key}".encode()), f"mentor.yaml lessons.{key}.{build}")


_STOP = {"the", "and", "his", "her", "with", "small", "tall", "old", "young", "big", "little"}


def addresses(text: str, npc) -> bool:
    """Does the player's line name this person - their name, their role or a word of how they are described?"""
    low = (text or "").lower()
    words = set()
    for src in (npc.name, npc.epithet or ""):
        words |= {w for w in src.lower().replace("-", " ").replace("'", " ").split() if len(w) > 2 and w not in _STOP}
    role = npc.role.replace("_", " ").lower()
    words |= {role, role.split()[-1]}                  # (f420) "guild clerk" or "clerk", never "guild" alone: "the guild hall" named her
    return any(re.search(rf"\b{re.escape(w)}\b", low) for w in words if w)          # whole words: "Wren" is not in "wrench"


TOPIC_WORDS = {
    "ranks": ["rank", "ranks", "promote", "promotion", "promoted", "letter", "letters", "climb", "rise"],
    "board": ["board", "contract", "contracts", "quest", "quests", "job", "jobs", "bounty", "posting"],
    "joining": ["join", "joining", "sign", "signed", "fee", "register", "clerk", "badge", "member"],
    "combat": ["hit", "miss", "missed", "chance", "accuracy", "aim", "crit", "critical", "dodge", "evasion", "armor", "armour", "ward", "damage", "attack", "fight", "fighting", "strike"],
    "status": ["burning", "burn", "bleeding", "bleed", "stunned", "stun", "slowed", "poisoned", "poison", "befuddled", "frozen", "chilled", "weakened", "condition", "conditions", "effect", "effects"],
    "commands": ["type", "command", "commands", "button", "pane", "how do i", "what do i", "how to", "#"],
}


TOPIC_ABOUT = {
    "ranks": "a question about the adventurers' guild ranks, what each rank needs, and how to be promoted to a higher rank",
    "board": "a question about the guild's contract board, taking contracts and jobs, and how many contracts one may hold",
    "joining": "a question about joining the guild, signing the register with the clerk, the joining fee and the guild badge",
    "combat": "a question about fighting: hitting and missing, hit chance, aiming, critical hits, dodging, armour, ward and damage",
    "status": "a question about conditions in a fight, such as burning, bleeding, poison, being stunned, slowed or frozen",
    "commands": "a question about how to do something: what to type or say, which command or button to use",
}


def topics_in(text: str) -> set[str]:
    """Which of her subjects a line touches, so only those are given in full: by meaning when the helper model is there, else by words."""
    from llm import embed
    if text and len(text.split()) >= 2:
        names = list(TOPIC_ABOUT)
        sims = embed.whole(text, [TOPIC_ABOUT[t] for t in names])
        if sims is not None:
            top = max(sims)
            return {n for n, v in zip(names, sims) if v >= config.SIM_TOPIC and v >= top - 0.05}
    return topics_by_words(text)


def topics_by_words(text: str) -> set[str]:
    """(f833) Which of her subjects a line touches by TOPIC_WORDS alone, never the embedder: topics_in's fallback, and her claim."""
    low = (text or "").lower()
    words = set(re.findall(r"[a-z#]+", low))
    out = set()
    for topic, keys in TOPIC_WORDS.items():
        if any((" " in k and k in low) or (k in words) for k in keys):
            out.add(topic)
    return out


def facts(player, where: str, about: str = "", objective: bool = False, minute: int | None = None) -> str:
    """The fact sheet for her replies: who she is, where things stand, how she feels about the player, and a compact index of what she knows.
    Only the subjects `about` touches (what the player said, or the lines she is about to say) are given in full, so a personal question is
    not buried under the hit-chance table."""
    A = M["approach"]
    st = stage(player)
    S_ = M["chat"]["stages"].get(st)
    if S_:                                              # what she is waiting for comes in only when the talk is about it, or in a beat of hers
        wanted = objective or wants_objective(about)
        now = S_["state"] + (" " + S_["objective"] if wanted else "")
    else:
        now = {"hunt": "You are travelling with the player on their first contract: three wolves in the Greywood, no time limit.",
               "harvest": M["chat"]["harvest_state"] if player.mentor.get("troll_done") else M["chat"]["skin_state"]}.get(st, "")
    if st in ("hunt", "harvest") and player.mentor.get("troll"):
        now = M["chat"]["troll_state"]
    elif st == "harvest" and player.mentor.get("spared_troll"):
        now = "The wolf contract is complete. The player left the troll alive. You will walk back to Parth together."
    elif st == "harvest" and player.mentor.get("spared_wolves") and not player.mentor.get("troll_done"):
        now = "The wolf contract is complete. Some wolves were spared. You keep watch while the player skins the dead wolves."
    elif st == "hunt" and player.mentor.get("found"):
        now = "You are in the Greywood fighting the wolves alongside the player. Wolves cannot be run from or talked to."
    elif st == "hunt" and player.mentor.get("briefed"):
        now = "You are in the Greywood with the player. You have just told them to search for the wolves."
    elif st == "hunt" and where == M["hunt"]["place"]:
        now = "You have just reached the Greywood with the player."
    c = player.character
    weapon = (c.equipment or {}).get("main_hand")
    safe = "" if st in ("hunt", "harvest") else "HOW THINGS STAND: Parth is a guarded town and nothing threatens here right now; you have no reason to put the player on guard unless something happens.\n"
    want = topics_in(about) if about else set()
    full = {
        "ranks": f"GUILD RANKS: F at the bottom to S at the top; everyone starts at F. To rise you need a character level and a number of finished contracts: {'; '.join(rank_lines())}.\nGUILD: {A['topic_ranks_outro']}",
        "board": f"BOARD: {A['topic_board'].format(active=G['base_active'])}",
        "joining": f"JOINING: {A['topic_joining'].format(fee=money.words(G['joining_fee']))}",
        "combat": combat_facts(),
        "status": status_facts(),
    }
    if "commands" in want:                              # (f836) filled only when asked for: each slotted line builds a fighter
        full["commands"] = "COMMANDS:\n" + "\n".join(f"  - {x}" for x in slots.fit(M["chat"]["commands"], c, minute))
    index = ("YOU KNOW EXACTLY, and are given in full only when asked: the ranks, the board, joining, how a fight's hits work, the conditions, "
             "the commands. Asked about one not given here, say you will explain it properly if they ask plainly; never guess a figure.")
    told_you = [t for who, t in player.mentor.get("chat", []) if who == "Player" and len(t.split()) >= 5][-3:]
    lines = [f"STATE: {now}",                                   # (f315) where she is comes with her truth view, like everyone's
             f"ATTITUDE: {M['chat']['attitude'].get(st if st in M['chat']['attitude'] else 'default')}",
             f"THE PLAYER: level {c.level}, fights as {build_of(c)}" + (f", carrying a {weapon.name}" if weapon else ", unarmed"),
             "YOU: you hold the A rank, the second highest the guild gives.",
             index]
    from engine import relevance
    if about and relevance.pick(about, [M["chat"]["motivation_about"]], 1):      # why she helps: when that is what the talk is about
        lines.append("MOTIVATION (yours, private): you have seen too many newcomers hurt or killed over things nobody bothered to show them, and "
                     "helping the capable ones has become a habit you do not make a sentimental thing of. If asked why you help, put it your own way, "
                     "and wave off thanks.")
    if about:
        mine = about_her(player, about)
        if mine:
            lines.append("ABOUT YOU (true; tell it only if the player asks about it or about you, never unprompted): " + " ".join(mine))
    if told_you:
        lines.append("THINGS THEY HAVE TOLD YOU (you remember details; bring one back when it fits, unprompted): " + " | ".join(told_you))
    lines += [full[t] for t in ("ranks", "board", "joining", "combat", "status", "commands") if t in want]
    return safe + "\n".join(lines)


def her_records(player) -> list[dict]:
    """What is true of her, tagged for the scene builder (engine/context.py): her authored details and what she has said in play."""
    from engine import canon, quirks
    return [{"kind": "detail", "text": d} for d in quirks.Q["maren"]["details"]] + canon.records(player.mentor)


GIVEN = ["I am an A-rank adventurer of the guild.", "I am helping a newcomer through their first contract."]


def about_her(player, about: str) -> list[str]:
    """The records this conversation carries, chosen the same way as for every other speaker."""
    import random as _r
    from engine import context
    chosen, _ = context.select(player.mentor, her_records(player), "talk", about, 0, _r.Random(about))
    return chosen[:2]


def read_claims(player, said: str, asked: str, day: int):
    """What her draft would add to what is true of her, like anyone else's (engine/canon.py), not yet kept."""
    from engine import canon, quirks
    return canon.read(player.mentor, NAME, said, asked, day, details=quirks.Q["maren"]["details"], given_facts=GIVEN)


def chat_system() -> str:
    C = M["chat"]
    from engine import quirks
    return (chat_system_persona() + "\n\nHOW YOU SPEAK:\n" + "\n".join(f"- {b}" for b in quirks.Q["maren"]["blueprint"]) +
            "\n\n" + quirks.style_block() +
            "\n\nRULES:\n" + "\n".join(f"- {r}" for r in C["rules"]) +
            "\n\nGESTURE: " + __import__("engine.quirks", fromlist=["GESTURE_RULE"]).GESTURE_RULE +
            "\n\nAlso say whether the player is moving on: moves_on is true only when what they said means they are ready to go on or get "
            "moving (go to the hall, sign up, set out, carry on), not when they ask or tell you something."
            "\n\nWhatever specific thing you say about yourself becomes true of you for good, so choose it with care, and never contradict "
            "anything given as true of you."
            "\n\nRespond only with JSON matching the schema: {\"speech\": \"what you say\", \"gesture\": \"\", \"moves_on\": false}.")


def rules_for(about: str) -> str:
    """The rules for this kind of question only (mentor.yaml chat.rules_when): how to tell them what to type when it is about what to do or
    the commands; how to explain a fight when it is about fighting. Nothing for a question about her."""
    want = topics_in(about) if about else set()
    R = M["chat"]["rules_when"]
    out = []
    if want & {"commands", "board", "joining"} or (about and wants_objective(about)):
        out.append(R["commands"])
    if want & {"combat", "status"}:
        out.append(R["combat"])
    return "\n".join(f"- {r}" for r in out)


def wants_objective(about: str) -> bool:
    """Is the talk about what to do next (by meaning, mentor.yaml chat.objective_about)?"""
    from engine import relevance
    return bool(about and relevance.pick(about, [M["chat"]["objective_about"]], 1))


def chat_prompt(player, where: str, text: str, scene: str = "", unsaid: str = "", props: str = "", leaned: str = "", again: str = "",
                again_how: str = "", fix: str = "", truth_text: str = "", minute: int | None = None, about: str | None = None):
    """Her request in typed parts (engine/prompt.py), like every other speaker's. truth_text is her view of the moment from the truth layer
    (engine/truth.py, f315): where she is, who is here, what the town has, the board as it really is. (f863) about: what of the fight
    her subjects are read from (the names, conditions and statuses in `scene`, never its engine-written words); `scene` when None."""
    from engine.prompt import Prompt
    recent = player.mentor.get("chat", [])[-8:]
    talk = "\n".join(f"  {who}: {said}" for who, said in recent) or "  (nothing yet)"
    seen = text + " " + (scene if about is None else about)
    p = Prompt()
    p.fact(facts(player, where, seen, minute=minute), "FACTS")
    p.fact(truth_text)
    p.instruction(rules_for(seen), "FOR THIS QUESTION")
    p.fact(scene, "RIGHT NOW IN THE FIGHT")
    p.fact(fix)
    p.fact(again, "ASKED BEFORE")
    p.instruction(again_how)
    p.history(unsaid)
    p.fact(props)
    p.history(leaned)
    p.history(talk, "WHAT WAS SAID LATELY")
    p.fact(text, "THE PLAYER SAYS TO YOU")
    return p


def chat_request(player, where: str, text: str, scene: str = "", unsaid: str = "") -> str:
    recent = player.mentor.get("chat", [])[-8:]
    talk = "\n".join(f"  {who}: {said}" for who, said in recent) or "  (nothing yet)"
    now = f"\n\nRIGHT NOW IN THE FIGHT: {scene}" if scene else ""
    more = f"\n\n{unsaid}" if unsaid else ""
    return f"FACTS:\n{facts(player, where, text + ' ' + scene)}{now}{more}\n\nWHAT WAS SAID LATELY:\n{talk}\n\nTHE PLAYER SAYS TO YOU: {text}"


def record_owed(store) -> bool:
    """(f857) Her record is owed to the campaign: it holds none, and at least one of its characters does not carry `never` (none: none owed)."""
    return not store.npc_exists(M["npc"]["id"]) and any(not c.mentor.get("never") for c in store.characters())


def own_voice(npc, player=None):
    """(f374) Her record keeps the voice she was written with (mentor.yaml npc): her personality told of her rather than to her, her voice,
    her rank, and a speech profile that marks her as written by hand (no kit habits, no rolled stance: engine/voices.py, voice_rules.py)
    with lines she has said to this player (the lesson's talk, the conversational ones) or, when there are few, lines written in her voice."""
    from engine import voices
    N = M["npc"]
    npc.personality = " ".join(N["personality"].split())
    npc.voice = N["voice"]
    npc.rank = N.get("rank", "")
    said = [t for who, t in (player.mentor.get("chat", []) if player is not None else []) if who == NAME.split()[0]]
    said = [" ".join(t.split()) for t in said if "#" not in t and not re.search(r"(?<![A-Za-z])'[^']{3,60}'(?![A-Za-z])", t)   # not a command taught
            and 8 <= len(t.split()) <= 45]
    samples = (said[-4:] + [s for s in N.get("samples", []) if s not in said])[:5]
    npc.speech = {"own_voice": True, "kit": {axis: voices.unmarked(axis) for axis in voices.AXES}, "samples": samples}
    return npc


def maren_fighter(level_mentor: int | None = None):
    """Her fighting sheet: a veteran far above the troll, with a greatsword worth several plain ones."""
    T = M["troll_sheet"]
    me = combat.fighter_from_creature(_world().bestiary[T["stand_in"]], level_mentor or T["level_mentor"], "normal", combat.MENTOR, NAME, "near")
    me.side = "ally"
    me.ally_role = "mentor"                              # not a bonded companion: her gear and passives are her own
    me.weapon_name = T["weapon"]
    me.weapon_damage *= T.get("weapon_mult", 1.0)
    return me


def troll_fighter(band: str = "engaged"):
    T = M["troll_sheet"]
    return combat.fighter_from_creature(_world().bestiary[T["creature"]], T["level"], "normal", "e1", "troll", band)


def troll_fight(seed, level_mentor: int | None = None) -> dict:
    """Her blow against the troll worked out on its own (for the tests and the balance check): she does not miss the troll, so the
    first stroke that lands kills it. Returns {"max": troll health, "blows": [damage], "left": [troll health after each blow]}."""
    rng = random.Random(f"{seed}:mentor:troll")
    me = maren_fighter(level_mentor)
    me.side = "player"                                  # the fight engine needs someone on the player's side to act
    troll = troll_fighter("near")
    fight = combat.Combat(fighters=[me, troll], record=False)
    blows, left = [], []
    for _ in range(30):
        before = troll.hp
        combat.act_attack(fight, me, troll, rng)
        if troll.hp >= before:                          # she does not miss the troll: swing again
            continue
        blows.append(round(before - troll.hp))
        left.append(max(0, round(troll.hp)))
        if not troll.alive:
            break
    return {"max": troll.max_hp, "blows": blows, "left": left}


# ---------- her tables, as the game starts (f1056)

SEEN = {"killed_with": {"killed_with": True}, "unused": {"unused": True}, "times": {"downs": True}}     # what a text of what she saw may name
TEXTS = {"keepsake_item.name": {"animal"}, "keepsake_item.description": {"animal_a", "because"},         # the texts filled by the engine itself
         "conditions.ails": {"status", "does"}, **{f"conditions.says.{k}": set() for k in M["conditions"]["says"]}, "conditions.text": {"status", "does"}, "conditions.asked": {"status"},
         **{f"activities.{k}": set() for k in ("walk", "hunt", "fight", "troll", "harvest", "rest")},
         "remembers.wolves": {"them"}, "remembers.caught": {"them", "times"}, "remembers.spared": {"them", "spared_things"},
         "remembers.draught": {"them"}, "remembers.paid": {"them", "animal"}, "arrive.found_narrate": {"wolves"}, "arrive.fight_how": {"wolves"},
         "troll.narrate_arrive": {"opening"}, **{f"troll.openings.{k}": set() for k in ("skinned", "leaving", "resting", "searching")},
         **{f"troll_combat.{k}": set() for k in ("how", "hurt_narrate", "held_narrate", "strike_narrate", "shove_narrate")},
         **{f"letter.{k}": set() for k in ("found", "item.name", "item.description")}}                    # (f1058) what it says is npc/letters.py's to check
COUNTS = {"stays": ("met", "done"), "troll_combat": ("waits",)}                                          # days, and rounds


def problems(D: dict) -> list[str]:
    """What is wrong with what she says unasked, knows, hands over, saw and keeps (mentor.yaml): a row asks only for words its event brings, and
    names only what is filled then; what is handed over is a good, or the keepsake; the last row of what she saw is always true."""
    day, gives, out = D["day"], D["gives"], []
    out += [f"day {x}" for x in unasked.table_problems(day, SLOTS, WHEN) + _event_problems(day or [], gives)]
    out += [f"npc knows {x}" for x in unasked.conditions_problems(D["npc"]["knows"], KNOWS_SLOTS, KNOWS_WHEN, day)]
    out += [f"gives {x}" for x in unasked.conditions_problems(gives, {"who": {}, "animal": {}}, WHEN) + _event_problems(gives, gives)]
    out += [f"gives {g.get('id')}: needs its {k}" for g in gives for k in ("id", "note") if not g.get(k)]
    out += [f"gives {g.get('id')}: there is no good '{g.get('item')}'" for g in gives if g.get("item") not in ("keepsake", *inventory.GOODS)]
    for name, rows, texts in (("saw.best", D["saw"]["best"], ("best", "best_words", "best_line")), ("saw.worst", D["saw"]["worst"], ("worst", "worst_words", "worst_line")),
                              ("keepsakes", D["keepsakes"], ("animal", "animal_why", "animal_words", "animal_line", "because"))):
        out += [f"{name} {x}" for x in unasked.conditions_problems(rows, SEEN, noticing.words(noticing.UNSEEN))]
        out += [f"{name} {i}: needs its {k}" for i, r in enumerate(rows, 1) for k in texts if not r.get(k)]
        out += [f"{name}: its last row is for when no other is true, and asks for nothing"] if rows[-1].get("when") else []
    D = {**D, "letter": {k: v for k, v in D["letter"].items() if k not in ("know", "says")}}
    there = {f"{table}.{at}": line for table in dict.fromkeys(k.split(".")[0] for k in TEXTS) for at, line in voiced.strings(D[table])}
    out += [f"{k}: needs its words" for k in TEXTS if not there.get(k, "").strip()] + [f"{k}: nothing reads it" for k in there if k not in TEXTS]
    out += [f"{k}: nothing fills {{{m[2]}}}" for k, line in there.items() for m in unasked.SLOT.finditer(line) if m[2] not in TEXTS.get(k, ())]
    out += [f"{k}: a dash" for k, line in there.items() if voiced.DASH.search(line)]
    return out + [f"{table}.{k}: needs a whole number above 0" for table, keys in COUNTS.items() for k in keys if type(n := D[table].get(k)) is not int or n < 1]


def _event_problems(rows: list[dict], gives: list[dict]) -> list[str]:
    """What is wrong with the events of these rows: one there is no such event of, a word it does not bring, a thing not handed over at it."""
    handed, out = {(g["when"].get("event"), g.get("id")) for g in gives}, []
    for i, r in enumerate(rows, 1):
        when = r.get("when") or {}
        event = when.get("event")
        asked = [*when, *(w for k in r.get("know") or () if isinstance(k, dict) for w in k["when"])]
        wrong = ([f"there is no event '{event}'"] if event not in EVENTS else
                 [f"'{w}' is no word that {event} brings" for w in asked if w in WHEN and w not in ("event", "handed", *NOW, *EVENTS[event])]
                 + [f"nothing named '{x}' is handed over at {event}" for x in [when.get("handed")] if x and (event, x) not in handed])
        out += [f"{i} ({r.get('id')}): when: {x}" for x in wrong]
    return out


# ---------- her words, from the model, inside limits ----------

NUMBER_WORDS = {"two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty", "fifty",
                "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "dozen", "half", "twice", "double"}
WORD_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
            "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000}


def same_figures(text: str) -> set[str]:
    """The other way of writing each figure in this text: '3' also allows 'three', and 'three' also allows '3'. Said aloud, a figure may be
    spelt either way; only a different amount is a change."""
    low = text.lower()
    out = {w for w, n in WORD_NUM.items() if re.search(rf"(?<!\d){n}(?!\d)", low)}
    out |= {str(WORD_NUM[w]) for w in re.findall(r"[a-z]+", low) if w in WORD_NUM}
    return out


def new_figures(text: str, given: str) -> list[str]:
    """(f1055) The figures of a text that are not in `given`, in either way of writing them."""
    have = {*re.findall(r"\w+", given.lower()), *same_figures(given)}
    return [w for w in re.findall(r"\w+", text.lower()) if (w.isdigit() or w in NUMBER_WORDS) and w not in have]


BANNED_WORDS = {"game", "player", "npc", "ai", "model", "prompt", "interface", "program", "engine", "stats"}


def _facts_of(line: str) -> tuple[set, set, set]:
    low = line.lower()
    digits = set(re.findall(r"\d+", low))
    commands = set(re.findall(r"#\w+", low))
    quoted = {q.strip().lower() for q in re.findall(r"(?<![A-Za-z])'([^']{3,40}?)'(?![A-Za-z])", line)}
    return digits, commands, quoted


def check_voice(source: list[str], out: list[str]) -> str:
    """Why her reworded lines can't be used, or '' if they can: the same number of lines, every figure, command and quoted phrase kept,
    nothing new in the way of numbers, no talk of a game, and a question stays a question. The reason is shown to the model on a retry."""
    if len(out) != len(source):
        return f"give exactly {len(source)} lines, one for each line given, in the same order (you gave {len(out)})"
    for n, (src, new) in enumerate(zip(source, out), 1):
        if not new.strip():
            return f"line {n} is empty"
        digits, commands, quoted = _facts_of(src)
        got_digits, got_commands, _ = _facts_of(new)
        low = new.lower()
        for d in sorted(digits):
            if d not in got_digits:
                return f"line {n} must keep the figure {d}"
        for c in sorted(commands):
            if c not in got_commands:
                return f"line {n} must keep the command {c}"
        for q in sorted(quoted):
            if q not in low:
                return f"line {n} must keep the words '{q}' exactly"
        if got_digits - digits:
            return f"line {n} adds a number that is not in the original"
        said = set(re.findall(r"[a-z]+", low))
        if (said & NUMBER_WORDS) - (set(re.findall(r"[a-z]+", src.lower())) | same_figures(src)):
            return f"line {n} changes how many or how much: use only the amounts in the original"
        if (said & BANNED_WORDS) - set(re.findall(r"[a-z]+", src.lower())):
            return f"line {n} must not talk about a game or its parts: say it as something that is simply so in the world"
        if "*" in new or '"' in new:
            return f"line {n} must be plain speech: no asterisks and no quotation marks"
        if src.rstrip().endswith("?") != new.rstrip().endswith("?"):
            return f"line {n} must {'be a question' if src.rstrip().endswith('?') else 'not be a question'}, as in the original"
    return ""


RULE_UNITS = r"(?:level|levels|contract|contracts|at a time|silver|gold|copper|coin|coins)"
_RULE_FIG = re.compile(rf"\b(?:level\s+(\d+|[a-z]+)|(\d+|[a-z]+)\s+(?:finished\s+|more\s+)?{RULE_UNITS})\b")


def rule_figures(text: str) -> set[str]:
    """The figures a line states in the guild's own units - a level, a count of contracts, how many at a time, a sum of coin - as digits.
    'Eleven years' is not one; 'level 30' and 'five contracts' are."""
    out = set()
    for a, b in _RULE_FIG.findall(text.lower()):
        w = a or b
        if w.isdigit():
            out.add(w)
        elif w in WORD_NUM:
            out.add(str(WORD_NUM[w]))
    return out


def check_figures(asked: str, reply: str) -> str:
    """A rules question answered in her own words may state levels, contract counts and sums only as the guild really has them: why the
    draft cannot be used, or '' if it can. Figures in any other unit (years, wolves, miles) are hers to invent."""
    want = topics_in(asked) & {"ranks", "board", "joining"}
    if not want:
        return ""
    allowed = {d for t in want for line in topic_text(t) for d in _facts_of(line)[0]}
    wrong = rule_figures(reply) - allowed
    if wrong:
        return f"the figure {sorted(wrong, key=int)[0]} is not one of the guild's: use only the real levels, contract counts and sums given in FACTS, or give none"
    return ""


def check_reply(reply: str) -> str:
    """Her answer to what the player just said, in plain speech, with no rules, figures or talk of a game."""
    low = reply.lower()
    if not reply.strip():
        return "give a 'reply' answering what the player just said"
    if re.search(r"\d", reply):
        return "the reply must not state any numbers"
    if set(re.findall(r"[a-z]+", low)) & BANNED_WORDS:
        return "the reply must not talk about a game or its parts"
    if "*" in reply or '"' in reply or "#" in reply:
        return "the reply must be plain speech: no asterisks, quotation marks or commands"
    return ""


def voice_system(player) -> str:
    V = M["voice"]
    return (chat_system_persona() + "\n\nYOUR JOB: you are given lines Maren is going to say next. Say them as Maren would, in your own words, "
            "keeping everything in them.\nRULES:\n" + "\n".join(f"- {r}" for r in V["rules"]) +
            "\n\nRespond only with JSON matching the schema: {\"reply\": \"your answer to what the player just said, or empty if they said nothing\", "
            "\"lines\": [\"first line\", \"second line\"]}.")


def chat_system_persona() -> str:
    from llm.prompts import WORLD_RULES
    return M["chat"]["persona"].strip() + "\n\n" + WORLD_RULES


def voice_request(player, where: str, beat: str, lines: list[str], reply_to: str = "", minute: int | None = None) -> str:
    recent = player.mentor.get("chat", [])[-6:]
    talk = "\n".join(f"  {who}: {said}" for who, said in recent) or "  (nothing yet)"
    numbered = "\n".join(f"{n}. {x}" for n, x in enumerate(lines, 1))
    ask = ""
    if reply_to:
        ask = (f"\n\nTHE PLAYER JUST SAID: \"{reply_to[:300]}\"\n{M['voice']['reply_rule']}")
    return (f"FACTS:\n{facts(player, where, ' '.join(lines) + ' ' + reply_to, objective=True, minute=minute)}\n\nWHAT WAS SAID LATELY:\n{talk}\n\n"
            f"WHAT THIS IS: {beat or 'what Maren says next'}{ask}\n\nLINES TO SAY ({len(lines)}):\n{numbered}")


def check_speech(paragraphs: list[str], ctx: dict) -> str:
    """Why a speech she wrote freely can't be used, or '': something said, every required phrase word for word, no
    figure or amount that is not in the material, no talk of a game, no name as her first word, and the ending the beat asks for."""
    if not paragraphs:
        return "write what Maren says, in paragraphs of natural speech"
    whole = " ".join(paragraphs)
    low = " ".join(whole.lower().split())
    for n, p in enumerate(paragraphs, 1):
        if "*" in p or '"' in p:
            return f"paragraph {n} must be plain speech: no asterisks and no quotation marks"
    for phrase in ctx.get("must", []):
        if " ".join(phrase.lower().split()) not in low:
            return f"you must include the words '{phrase}' exactly as written"
    material = " ".join(ctx.get("material", []) + ctx.get("must", [])).lower()
    if set(re.findall(r"\d+", whole)) - (set(re.findall(r"\d+", material)) | same_figures(material)):
        return "you used a number that is not in the material: use only the figures given"
    mwords = set(re.findall(r"[a-z]+", material)) | same_figures(material)
    said = set(re.findall(r"[a-z]+", low))
    if (said & NUMBER_WORDS) - mwords:
        return "you gave an amount that is not in the material: use only the figures and amounts given"
    if (said & BANNED_WORDS) - mwords:
        return "do not talk about a game or its parts: say it as something simply true of the world and the guild"
    if re.match(r"\s*maren\b", paragraphs[0].lower()):
        return "do not begin by saying your own name"
    if ctx.get("ends_question") and not paragraphs[-1].rstrip().endswith("?"):
        return "end with the question"
    return ""


def speech_system(player) -> str:
    V = M["voice"]
    from engine import quirks
    return (chat_system_persona() + "\n\nHOW YOU SPEAK:\n" + "\n".join(f"- {b}" for b in quirks.Q["maren"]["blueprint"]) +
            "\n\nSTYLE:\n" + "\n".join(f"- {r}" for r in quirks.Q["style_rules"]) +
            "\n\nYOUR JOB: write what Maren says next, as natural speech in paragraphs: group related sentences "
            "together instead of putting each sentence on its own line.\nRULES:\n" + "\n".join(f"- {r}" for r in V["speech_rules"]) +
            "\n\nRespond only with JSON matching the schema: {\"paragraphs\": [\"first paragraph\", \"second paragraph\"]}.")


def speech_request(player, where: str, beat: str, points: list[str], must: list[str], reply_to: str = "", ends: str = "",
                   minute: int | None = None) -> str:
    recent = player.mentor.get("chat", [])[-6:]
    talk = "\n".join(f"  {who}: {said}" for who, said in recent) or "  (nothing yet)"
    pts = "\n".join(f"{n}. {x}" for n, x in enumerate(points, 1))
    musts = "\n".join(f"  - {x}" for x in must) or "  (none)"
    heard = f"\n\nTHE PLAYER JUST SAID: \"{reply_to[:300]}\"\n{V_REPLY()}" if reply_to else ""
    end = f"\n\nHOW IT ENDS: {ends}" if ends else ""
    return (f"FACTS:\n{facts(player, where, ' '.join(points) + ' ' + ' '.join(must) + ' ' + reply_to, objective=True, minute=minute)}\n\nWHAT WAS SAID LATELY:\n{talk}\n\nWHAT THIS IS: {beat}{heard}\n\n"
            f"POINTS TO COVER, in this order. They are how Maren might put it; say it in your own words and your own order of sentences, "
            f"but cover every point:\n{pts}\n\nWORD FOR WORD: these must appear exactly as written, inside your own sentences:\n{musts}{end}")


def V_REPLY() -> str:
    return M["voice"]["speech_reply"]
