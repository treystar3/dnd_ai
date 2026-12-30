"""The mentor: an adventurer who takes a new character for one of her own late party, and goes along on their first contract, a wolf hunt
in the Greywood that a troll interrupts. She is a person of the world like any other; what is hers alone is here and in
data/world/mentor.yaml: when she comes over, what she says of her own accord and when (moment_of), what she hands over, what she saw of a
fight, and the sheets of the two set fights. The engine owns every step and every figure; nothing the model says can add or change one.

A character's stage, on their own record: "" -> met (she came over once, f859) -> board (her hunt is on the board) -> hunt (taken: she
goes along) -> harvest (the wolves are dead) -> done (handed in, or she is gone, or they took other work)."""
from __future__ import annotations

import re
from pathlib import Path

from core import yamlio
from core.models import KeyItem
from engine import battlefield, clock, combat, combat_perks, inventory, money, noticing, party, quests, streams
from engine.facts import decided
from engine.figures import a, ago, in_words, things, times
from npc import authored, letters, unasked, voiced

M = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "world" / "mentor.yaml").read_text(encoding="utf-8"))
NAME = M["name"]
ID = M["npc"]["id"]
G = quests.G


def stage(player) -> str:
    return player.mentor.get("stage", "")


def set_stage(player, name: str) -> None:
    player.mentor["stage"] = name


def may_appear(player) -> bool:
    """May she come over to this character? Neither skipped nor `never`, not met yet, and still new (no higher than the gate's level, no
    contract ever handed in). (f859) Whether she is about and free is hers (about_and_free)."""
    return not (player.mentor.get("skipped") or player.mentor.get("never") or stage(player)
                or player.character.level > M["gate"]["max_level"] or player.guild_done)


WALKS = ("hunt", "harvest")                  # (f1056) the stages at which she goes along, from the taking to the hand-in


def about_and_free(npc, minutes: int, world) -> bool:
    """(f859) Her record's own reading: she stands in a place, not gone, not stepped away, and within her role's hours."""
    return (npc is not None and bool(npc.location) and not npc.gone and npc.away_until <= minutes
            and clock.in_hours(minutes, world.roles[npc.role].hours))


# (f1055) what a row's `when` may ask for: the words of now(), and (f1056) those that an event brings with it, by event
NOW = ("stage", "badge", "armed", "draught", "place", "desk", "troll", "fresh", "owed", "paid", "days", "last_day", "keepsake", "close", "hushed", "drew", "answered")
EVENTS = {"approach": (), "signed": (), "taken": (), "arrived": (), "fight": ("fight",), "round": ("fight", "phase", "quiet", "spent", "in_way", "gave_draught", "drank_draught", "had_draught", *noticing.NOTICES),
          "refused": ("fight", "how"), "won": ("fight", "short", "alone", "gave_draught", "drank_draught", "had_draught"), "beside": ("stretch", "opened", "several", "gave_draught", "drank_draught", "downs", "touched"), "hall": (), "paid": ()}
AT_PEACE = ("paid", "hall")                          # (f1127) the events nobody is in danger at: what she says at one is told apart for somebody who asked her for quiet
WHEN = ("event", "handed", *NOW, *dict.fromkeys(word for brings in EVENTS.values() for word in brings))
# what her texts may name, and what the `when` must then say, one value or any of several
SLOTS = {"who": {}, "fee": {}, "weapon": {"armed": True}, "weapon_a": {"armed": True}, "left_things": {"event": ("fight", "round", "refused")},
         "times": {"held": (True, 2)}, "blow": {"first_down": True}, "left": {"first_down": True}, "unused": {"unused": True},
         "rounds": {"unused": True}, "bites": {"open": True}, "spared_things": {"short": True},
         **{k: {"event": "won", "fight": "wolves"} for k in ("best", "best_words", "best_line", "worst", "worst_words", "worst_line")},
         **{k: {"handed": "keepsake"} for k in ("animal", "animal_a", "animal_why", "animal_words", "animal_line")}}
# (f1055) what a row of what she knows may ask for: the words of now(), those of the fight she stands by, `fight` no by none, what is kept of the
# hunt, and whether the board has work for them; and what it may name
KNOWS_WHEN, FIGHTS = (*NOW, *EVENTS["round"], "downs", "touched", "posted"), ("wolves", "troll", "other")
KNOWS_SLOTS = {"who": {}, "fee": {}, "pay": {"stage": ("board", *WALKS)}, **dict.fromkeys(("best", "best_line", "worst", "worst_line"), {"stage": "harvest"}),
               "left_things": {"fight": FIGHTS}, "hurt": {"fight": FIGHTS}, "unused": {"unused": True}, "rounds": {"unused": True}, "bites": {"open": True},
               "posted": {"posted": True}, **dict.fromkeys(("animal", "animal_a", "animal_why", "animal_line"), {"keepsake": True}),
               **dict.fromkeys(("e_level", "e_done", "board_active", "hire", "lands", "draught_price"), {})}
# (f1058) what a line of her letter may ask for: the words of now(), what she has told them, and what is kept of the hunt; and what it may name
LETTER_WHEN = (*NOW, "told", "gave_draught", "downs")
# (f1094) what a line of what they have just been through may ask for, and name
LATELY_WHEN, LATELY_SLOTS = (*NOW, "gave_draught", "drank_draught", "had_draught", "downs", "touched"), {"times": {"downs": True}}
LETTER_SLOTS = {"times": {"downs": True}, "buy": {"answered": "buy"}}


def now(player, seen, npc, world, minute: int) -> dict:
    """(f1055) What is true for this character where they stand, read from the records and never stored: `seen` her regard for them, `npc`
    her record. A word is no or yes, a number (at least so many), or one of a few."""
    m, st = player.mentor, stage(player)
    paid = m.get("paid")
    return {"stage": st or "new", "badge": bool(player.guild_rank), "armed": not empty_handed(player.character),
            "draught": any(i.good == M["hunt"]["potion"] for i in player.character.inventory),
            "place": _ground(world, player.location), "desk": "open" if clock.in_hours(minute, world.roles["guild_clerk"].hours) else "shut",
            "troll": bool(m.get("troll_done")), "fresh": 0 <= minute - m.get("troll_at", minute + 1) <= M["fresh"], "owed": st == "harvest" and has_contract(player),
            "paid": paid is not None, "days": 0 if paid is None else clock.day(minute) - clock.day(paid),
            "last_day": 0 < npc.stays_until - minute <= clock.MINUTES_PER_DAY, "keepsake": bool(m.get("keepsake")),
            "close": seen.trust >= M["close"], "hushed": ID in player.hushed, "drew": seen.drew, "answered": {i: clock.day(minute) - clock.day(a["minute"]) for i, a in seen.answers.items()}}


def true_of(event: str, seen, npc, world, minute: int, *players, **brought) -> dict:
    """(f1054) What is true at `event` for the characters `players` at once: what is so for the first of them (now), and what the event
    brings with it (EVENTS); but they are armed only when none of them is empty-handed (f859)."""
    return {**now(players[0], seen, npc, world, minute), "armed": not any(empty_handed(p.character) for p in players), **brought, "event": event}


def moment_of(true: dict, who: str, seen, player):
    """(f1054) What she says unasked when this is `true` (true_of) to a character who knows her as `who`: the first row of mentor.yaml `day`
    that holds and that she has not said to them yet, as a moment (npc/unasked.py), or None. `seen`: her regard for them."""
    row = unasked.pick(M["day"], true, seen.told)
    if row and "often" in row and streams.keyed("often", ID, player.character.id).randrange(100) >= row["often"]:
        return None                                       # (f1111) left alone this time: what she may say at a quiet moment is no appointment
    if row and "lets_out" in row and not (row := lets_out(row, true, seen, player)):
        return None
    return row and unasked.moment(row, slots_of(true, who, seen, player))


def lets_out(row: dict, true: dict, seen, player) -> dict | None:
    """(f1095) The row with one thing in it that she knows and this character has not heard, of those it may let out, drawn; None when she has
    none left."""
    has = [k for k in M["npc"]["knows"] if k["id"] in row["lets_out"] and k["id"] not in seen.told and unasked.holds(k, true, seen.told)]
    if not has:
        return None
    fact = streams.keyed("lets_out", ID, player.character.id).choice(has)
    return {**row, "know": [*row["know"], fact["text"]], "tells": [{**row["tells"][0], "says": fact["shown"]}], "lets_out": fact["id"]}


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
    figures = {"times": often(seen.get("downs", 0)), "killed_with": seen.get("killed_with") or "", "unused": seen.get("unused", "")}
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
    kept = kept_of_hunt(player)
    true = {**now(player, seen, npc, world, npc.stays_until), **kept}
    return letters.written(M["letter"], true, seen.told, {"times": times(kept["downs"]), **{i: a["words"] for i, a in seen.answers.items()}})


def letter_item(words: str, minute: int) -> KeyItem:
    """(f1058) The letter itself, for this character to keep and to read again."""
    L = M["letter"]["item"]
    return KeyItem(id=f"{ID}_letter", name=L["name"], description=f"{L['description']}\n\n{words}", source=NAME, day=clock.day(minute))


def doing(player, fight=None, beside: bool = False) -> str:
    """(f1056) What she is at while she goes along with this character (mentor.yaml activities): by the fight there is, else (f1094) by whether
    they sit `beside` her, else by where they stand and how far the lesson has gone."""
    if fight is not None:
        key = "troll" if fight.mentor_troll else "fight"
    elif not beside and ID in player.left_be:                   # (f1141) she keeps her word to see them there and back, and her distance
        key = "apart"
    elif beside:
        key = "beside"
    elif player.location != M["hunt"]["place"]:
        key = "walk"
    else:
        key = "hunt" if stage(player) == "hunt" else "harvest" if not player.mentor.get("troll_done") else "after_draught" if player.mentor.get("gave_draught") else "after"
    return M["activities"][key]


def _ruled() -> dict[str, str]:
    """(f1055) The figures of the rules that she can teach."""
    first, hit = G["ranks"]["E"]["requires"], combat.RULES["hit"]["base"]
    return {"e_level": in_words(first["level"]), "e_done": in_words(first["completed"]), "board_active": in_words(G["base_active"]),
            "hire": money.words(party.P["hire_base"]), "draught_price": money.words(inventory.GOODS[M["hunt"]["potion"]].price),
            "lands": in_words(round(hit / 10))}


def kept_of_hunt(player) -> dict:
    """(f1058) What is kept of a character's hunt with her: whether they got the draught into her, (f1107) or anybody did, (f1094) whether they
    drank one while she held the troll, how often she caught them, and how hard the wolves had been on them."""
    saw = noticing.words(player.mentor.get("saw") or noticing.UNSEEN)
    return {**{k: bool(player.mentor.get(k)) for k in ("gave_draught", "drank_draught")}, "had_draught": bool(player.mentor.get("had_draught") or player.mentor.get("gave_draught")), **{k: saw[k] for k in ("downs", "touched")}}


def notes(player, seen, npc, world, minute: int, beside) -> dict[str, str]:
    """(f1110) What the game itself says of the fight she stands `beside`, of what she knows and is true now, by the row's id."""
    true = {**dict.fromkeys(KNOWS_WHEN, False), **now(player, seen, npc, world, minute), **round_facts(*beside, player)}
    return authored.notes(M["npc"], true, seen.told, slots_of(true, npc.label(player.character.id), seen, player))


def knows(line: str, player, seen, npc, world, minute: int, beside=None, posted=(), talk=(), here=()):
    """(f1055) What she has of her own to answer `line` with, said by this character (npc/authored.py lines_for): the rows of mentor.yaml
    npc.knows that bear on it and are true now, and what each condition of a fight does; those that ail them in the fight she stands `beside`
    (it, and their fighter in it) whatever is said; and where the two of them stand. One she has not met, or meets masked, has no lesson with
    her. `posted`: what the board has for them. `talk`: what has been said in this talk. `here`: the names of whoever else is by."""
    from engine import public_identity
    c, (fight, me) = player.character, beside or (None, None)
    if not seen.met or public_identity.visible_ref(player, c.id) != c.id:
        player = player.model_copy(update={"mentor": {}})
    true = {**dict.fromkeys(KNOWS_WHEN, False), **now(player, seen, npc, world, minute), **kept_of_hunt(player), "fight": "", "posted": bool(posted),
            **(round_facts(fight, me, player) if me else {})}
    hunt = next((q for q in (*player.quests, player.mentor.get("posting")) if q and q.get("mentor")), None)
    slots = {**slots_of(true, npc.label(c.id), seen, player), **_ruled(), "pay": money.words(hunt["coins"]) if hunt else "", "hurt": combat.condition(me) if me else "",
             "posted": posted[0] if posted else ""}
    T = M["conditions"]
    does = {**conditions(), **T["plainer"]}
    ails = [k for k in does if me and k in me.statuses]
    taught = [{"id": k, "asked": [T["asked"].format(status=k)], "text": T["text"].format(status=k, does=does[k]), "when": {"fight": true["fight"]}} for k in does if k not in ails]
    own = authored.known_lines({**M["npc"], "knows": [*M["npc"]["knows"], *taught]}, line, true, seen.told, slots, talk, here)
    return own._replace(rows=(*(("", T["ails"].format(status=k, does=does[k])) for k in ails), *own.rows), stands=(*stands(player, seen, minute, true["last_day"]), *lately(true)))


def often(n: int) -> str:
    """(f1152) How often she caught them, as she says it: a long fight is no tally."""
    return M["uncounted"]["text"] if n >= M["uncounted"]["from"] else times(n)


def lately(true: dict) -> list[str]:
    """(f1094) What this character has just been through with her (mentor.yaml lately), every line of it that is `true`: her answers, whatever
    is asked, are those of somebody who was there."""
    return [unasked.fill(r["text"], {"times": often(true.get("downs") or 0)}) for r in M["lately"] if unasked.holds(r, true)]


def stands(player, seen, minute: int, last_day: bool = False) -> list[str]:
    """(f1055) Where she stands with this character (mentor.yaml stands), by the records and the first that is true: `seen` is her regard for
    the face they show. Then how long she has known them, and what she sees of one who is not masked."""
    from engine import look, public_identity, truth
    st, c, S = stage(player), player.character, M["stands"]
    states = {"new": not seen.met, "hunt": st == "hunt", "harvest": st == "harvest", "board": st == "board" and not has_contract(player),
              "done": st == "done" and bool(player.mentor.get("troll_done") or player.mentor.get("paid")), "met": not player.guild_rank, "without": True}
    shown = look.at_a_glance(c.people, truth.player_pronoun(c)) if public_identity.visible_ref(player, c.id) == c.id else ""
    also = {"since": seen.met and seen.first_met >= 0 and {"when": ago(clock.day(minute) - clock.day(seen.first_met))},
            "looks": shown and {"people_a": shown}, "armed": shown and not empty_handed(c) and {"weapon_a": a(weapon_in_hand(c))}}
    return [S[next(k for k, true in states.items() if true)], *([S["last_day"]] if last_day else []), *(S[k].format(**slots) for k, slots in also.items() if slots)]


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
    out = fight_facts(fight, me) | {"spent": combat_perks.item_spent(fight, me)}
    if fight.mentor_troll:
        return {**out, **drinks(fight, me), "in_way": fight.waits_on_word and me in combat.in_the_way(fight), "phase": "held" if fight.waits_on_word else "hurt" if fight.mentor_phase == 1 else ""}
    seen = noticing.notices(fight, me, [i for i in player.character.inventory if i.good == M["hunt"]["potion"]])
    out |= {**dict.fromkeys(seen, True), "quiet": "held" not in seen and str(decided(fight) - 1) not in fight.mentor_beats}
    if "held" in seen:
        out["held"] = kept_of_hunt(player)["downs"] + seen["held"]["times"]
        out["times"] = times(out["held"])
    if down := seen.get("first_down"):
        out |= {"blow": f"your {down['what'] or weapon_in_hand(player.character) or 'fists'}", "left": "one is" if down["left"] == 1 else f"{in_words(down['left'])} are"}
    if "unused" in seen:
        out |= {"unused": seen["unused"]["ability"], "rounds": in_words(decided(fight))}
    if "open" in seen:
        out["bites"] = times(seen["open"]["bites"])
    return out


def drinks(fight, me) -> dict:
    """Whether `me`, a character's fighter in it, got a healing draught into her once she was hurt, whether anybody did (f1107), and whether they
    drank one themselves then."""
    from engine import facts
    draught = inventory.GOODS[M["hunt"]["potion"]].name
    # (c1146) Only a draught after the hit answers her request, (f1107) hers or theirs. A remaining dose tells us nothing about that choice.
    hurt = facts.last(fight, 0, "blow", on=combat.MENTOR, results=("hit", "crit", "graze"), first=True)
    uses = [f for f in fight.facts if (f.kind, f.result, f.what) == ("item", "used", draught) and hurt is not None and f.n > hurt.n]
    given = {f.by for f in uses if f.on == combat.MENTOR}
    return {"gave_draught": me.id in given, "drank_draught": any(f.by == f.on == me.id for f in uses), "had_draught": bool(given)}


def won_facts(fight, me, short: int) -> dict:
    """What a fight won brings for `me`, a character's fighter in it: how many wolves the contract is still `short` of, whether they fought it
    alone, and who used a healing draught on whom."""
    return {"fight": fight_facts(fight, me)["fight"], "short": bool(short), "spared_things": things([M["hunt"]["creature"]] * short),
            "alone": not any(x.id != me.id and not battlefield.hostile(me, x) for x in fight.fighters), **drinks(fight, me)}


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
    """What the help says of the ranks, or of joining (ui/help_reference.py)."""
    if topic == "ranks":
        return [f"{M['approach']['topic_ranks_intro']}\n" + "; ".join(rank_lines()) + ".", M["approach"]["topic_ranks_outro"]]
    return [M["approach"]["topic_joining"].format(fee=money.words(G["joining_fee"]))]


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


def board_hers(player, free: bool, here: bool) -> bool:
    """(f859) The board of her own guild house (`here`) holds her one posting from the approach on (doc 48 beat 1), (f1056) while she is `free`
    to go along, and nothing else until the wolves of it are dead."""
    return here and (stage(player) == "hunt" or free and stage(player) in ("met", "board"))


def tutorial_board(player, minutes: int) -> list[dict]:
    """The only posting on the board during the lesson: the wolf hunt, until the player has taken it."""
    if has_contract(player):
        return []
    post = player.mentor.get("posting")
    if not post:
        post = player.mentor["posting"] = make_contract(minutes)
    return [post]


def combat_facts() -> str:
    """What the help says of hitting (ui/help_reference.py), from the combat rules themselves."""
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
    """What the help says of the conditions in a fight (ui/help_reference.py)."""
    return "CONDITIONS IN A FIGHT (each lasts only a few rounds): " + " ".join(f"{k}: {does}" for k, does in conditions().items())


def _world():
    """(f434) The authored world, parsed once for the whole run (world/loader.py authored)."""
    from world.loader import authored
    return authored()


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


def record_owed(store) -> bool:
    """(f857) Her record is owed to the campaign: it holds none, and at least one of its characters does not carry `never` (none: none owed)."""
    return not store.npc_exists(M["npc"]["id"]) and any(not c.mentor.get("never") for c in store.characters())


def maren_fighter():
    """Her fighting sheet: a veteran far above the troll, with a greatsword worth several plain ones."""
    T = M["troll_sheet"]
    me = combat.fighter_from_creature(_world().bestiary[T["stand_in"]], T["level_mentor"], "normal", combat.MENTOR, NAME, "near")
    me.side = "ally"
    me.ally_role = "mentor"                              # not a bonded companion: her gear and passives are her own
    me.weapon_name = T["weapon"]
    me.weapon_damage *= T.get("weapon_mult", 1.0)
    return me


def troll_fighter(band: str = "engaged"):
    T = M["troll_sheet"]
    return combat.fighter_from_creature(_world().bestiary[T["creature"]], T["level"], "normal", "e1", "troll", band)


# ---------- her tables, as the game starts (f1056)

SEEN = {"killed_with": {"killed_with": True}, "unused": {"unused": True}, "times": {"downs": True}}     # what a text of what she saw may name
TEXTS = {"keepsake_item.name": {"animal"}, "keepsake_item.description": {"animal_a", "because"},         # the texts filled by the engine itself
         "conditions.ails": {"status", "does"}, **{f"conditions.plainer.{k}": set() for k in M["conditions"]["plainer"]}, "conditions.text": {"status", "does"}, "conditions.asked": {"status"},
         **{f"activities.{k}": set() for k in ("walk", "hunt", "fight", "troll", "harvest", "after", "after_draught", "beside", "apart")},
         "remembers.wolves": {"them"}, "remembers.caught": {"them", "times"}, "remembers.spared": {"them", "spared_things"},
         "remembers.draught": {"them"}, "remembers.drank": {"them"}, "remembers.paid": {"them", "animal"}, "arrive.found_narrate": {"wolves"}, "arrive.fight_how": {"wolves"},
         "troll.narrate_arrive": {"opening"}, **{f"troll.openings.{k}": set() for k in ("skinned", "leaving", "resting", "searching")},
         **{f"troll_combat.{k}": set() for k in ("how", "hurt_narrate", "held_narrate", "strike_narrate", "shove_narrate")},
         **{f"letter.{k}": set() for k in ("found", "item.name", "item.description")}}                    # (f1058) what it says is npc/letters.py's to check
COUNTS = {"": ("fresh",), "uncounted": ("from",), "stays": ("met", "done"), "troll_combat": ("waits", "takes")}                                 # days, rounds, and a share of her health


def problems(D: dict) -> list[str]:
    """What is wrong with what she says unasked, knows, hands over, saw and keeps (mentor.yaml): a row asks only for words its event brings, and
    names only what is filled then; what is handed over is a good, or the keepsake; the last row of what she saw is always true."""
    day, gives, knows, out = D["day"], D["gives"], D["npc"]["knows"], []
    out += [f"day {x}" for x in unasked.table_problems(day, SLOTS, WHEN, knows) + _event_problems(day or [], gives)]
    hers = {k.get("id") for k in knows if k.get("shown")}
    out += [f"day {i} ({r.get('id')}): lets_out: some of what she knows that has its `shown`, and one thing to tell" for i, r in enumerate(day or (), 1)
            if "lets_out" in r and not (hers >= {*unasked.each(r["lets_out"])} != set() and len(unasked.each(r.get("tells"))) == 1)]
    out += [f"day {i} ({r.get('id')}): often: a whole number of times in a hundred" for i, r in enumerate(day or (), 1)
            if "often" in r and not (type(r["often"]) is int and 0 < r["often"] <= 100)]
    out += [f"npc knows {x}" for x in unasked.conditions_problems(knows, KNOWS_SLOTS, KNOWS_WHEN, [*(day or ()), *knows])]
    out += [f"lately {x}" for x in unasked.conditions_problems(D["lately"], LATELY_SLOTS, LATELY_WHEN)]
    out += [f"lately {i}: needs its text" for i, r in enumerate(D["lately"], 1) if not unasked.is_text(r.get("text"))]
    out += [f"gives {x}" for x in unasked.conditions_problems(gives, {"who": {}, "animal": {}}, WHEN) + _event_problems(gives, gives)]
    out += [f"gives {g.get('id')}: needs its {k}" for g in gives for k in ("id", "note") if not g.get(k)]
    out += [f"gives {g.get('id')}: there is no good '{g.get('item')}'" for g in gives if g.get("item") not in ("keepsake", *inventory.GOODS)]
    for name, rows, texts in (("saw.best", D["saw"]["best"], ("best", "best_words", "best_line")), ("saw.worst", D["saw"]["worst"], ("worst", "worst_words", "worst_line")),
                              ("keepsakes", D["keepsakes"], ("animal", "animal_why", "animal_words", "animal_line", "because"))):
        out += [f"{name} {x}" for x in unasked.conditions_problems(rows, SEEN, noticing.words(noticing.UNSEEN))]
        out += [f"{name} {i}: needs its {k}" for i, r in enumerate(rows, 1) for k in texts if not r.get(k)]
        out += [f"{name}: its last row is for when no other is true, and asks for nothing"] if rows[-1].get("when") else []
    D = {**D, "letter": {k: v for k, v in D["letter"].items() if k not in ("know", "lines")}}
    there = {f"{table}.{at}": line for table in dict.fromkeys(k.split(".")[0] for k in TEXTS) for at, line in voiced.strings(D[table])}
    out += [f"{k}: needs its words" for k in TEXTS if not there.get(k, "").strip()] + [f"{k}: nothing reads it" for k in there if k not in TEXTS]
    out += [f"{k}: nothing fills {{{m[2]}}}" for k, line in there.items() for m in unasked.SLOT.finditer(line) if m[2] not in TEXTS.get(k, ())]
    out += [f"{k}: a dash" for k, line in there.items() if voiced.DASH.search(line)]
    return out + [f"{table}.{k}: needs a whole number above 0".lstrip(".") for table, keys in COUNTS.items() for k in keys if type(n := (D[table] if table else D).get(k)) is not int or n < 1]


def _event_problems(rows: list[dict], gives: list[dict]) -> list[str]:
    """What is wrong with the events of these rows: one there is no such event of, a word it does not bring, a thing not handed over at it."""
    handed, out = {(g["when"].get("event"), g.get("id")) for g in gives}, []
    for i, r in enumerate(rows, 1):
        when = r.get("when") or {}
        event = when.get("event")
        asked = [*when, *(w for k in r.get("know") or () if isinstance(k, dict) for w in k["when"])]
        wrong = ([f"there is no event '{event}'"] if event not in EVENTS else
                 [f"'{w}' is no word that {event} brings" for w in asked if w in WHEN and w not in ("event", "handed", *NOW, *EVENTS[event])]
                 + [f"nothing named '{x}' is handed over at {event}" for x in [when.get("handed")] if x and (event, x) not in handed]
                 + ["it does not say whether it is for one who has asked her for quiet (hushed)"] * ("happened" in r and event in AT_PEACE and "hushed" not in when))      # (f1127)
        out += [f"{i} ({r.get('id')}): when: {x}" for x in wrong]
    return out
