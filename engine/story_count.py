"""(f1197) The story check in play: what an input showed the player, read against what the engine recorded in that input.

`position` is called as an input opens and as it ends (scenes/world.py play). Opened, it notes what the acting character carried; ended,
it puts the input's record together from what the engine already keeps (the ledger's rows, the operations' transfers, the pack, the fight,
the place's fallen), has each passage and each person's reply read (engine/story_reader.py), and leaves the finds in
logs/story_check.jsonl, beside the turn log. It counts only: it writes nothing to the save or the ledger, sends nothing back and shows the
player nothing. A fault in it is carried.

(f1219) The game's own model does the reading, on a background thread, once the player has the passage. The next input stops it, so it
never takes the card from a turn: what was not read by then is counted as not read. Where no model of the game's is there to ask (a
replay, a recording, a test's stand-in) nothing is read."""
from __future__ import annotations

import copy
import re
import threading
import time
from collections import Counter

import config
from engine import actor, along, battlefield, combat, crashlog, ledger, memory, money, presence, quests

LOG = "story_check.jsonl"                                                # beside the turn log

_COUNTED = re.compile(r"\s+x(\d+)$")
_SAID = [re.compile(rf'(?m)^([^\n:"]{{1,60}}): (?={first})') for first in ('"', r"\S")]      # how the turn log writes a person's words, quoted or (f1217) not (engine/turnlog.py)


def position(ws, phase: str) -> None:
    from engine import turnlog
    playing = actor.registers().open_turn
    if phase == "before":
        stop(ws.session, ws.acting)                 # (f1226) whether or not this input is read in its turn
    if playing is None or not turnlog.enabled() or config.STORY_CHECK == "off":
        return
    with crashlog.carried("story_count"):
        if phase == "before":
            if reader().here() and gives_way():
                playing["story_before"] = opened(ws, ws.acting)
        elif before := playing.pop("story_before", None):
            before["fight"] = playing.pop("story_fight", None)
            before["line"] = next((str(r["text"]) for r in playing["rows"] if r.get("text") and not str(r["text"]).startswith("#")), "")      # (f1210)
            told = [s for s in playing["shown"] if s["kind"] in turnlog.PROSE]
            if told:
                begin(ws, told, record(ws, ws.acting, before))


def reader():
    from engine import story_reader
    return story_reader


def gives_way() -> bool:
    """(f1226) Whether a call under way can be ended for the player's turn: a server started by hand has nobody to do it (llm/worker.py)."""
    from llm import backend
    return backend.facts().get("gives_way", True)


def begin(ws, told: list[dict], rec: dict) -> None:
    """(f1219) Read what this input told, on a thread of the session's own; `stop` ends it at the next input. (f1220) What it reads, where
    its row goes and what its calls are held under are settled here: a reading that ends late touches nothing of a later input's."""
    from engine import turnlog
    job = {"stop": threading.Event(), "lane": f"{getattr(ws.session.store, 'root', '') or ''}:story:{time.perf_counter_ns()}",
           "row": {**turnlog._head(), "turn": ws.store.meta.turn, "shown": len(told), "read": 0, "pack_read": 0, "finds": []}}
    passages, rec, to, began = [words_of(s) for s in told], copy.deepcopy(rec), turnlog.beside(LOG), time.perf_counter()
    job["thread"] = threading.Thread(target=_read, args=(job, passages, rec, to, began), name="story check", daemon=True)
    ws.session.story_reading[ws.acting] = job
    job["thread"].start()
    ws.session.own(job["thread"])
    if ws.session.closed:                           # (f1226) closed from another thread meanwhile: nobody else would stop it
        stop(ws.session)


def _read(job: dict, passages: list[tuple[str, str]], rec: dict, to, began: float) -> None:
    from engine import turnlog
    from llm import backend
    from llm.errors import Cancelled, Failure
    row = job["row"]
    try:
        with crashlog.carried("story_count.read", quiet=Failure), backend.lane("background", session=job["lane"]):
            for i, (text, speaker) in enumerate(passages, 1):
                found = reader().read(text, rec, speaker, stopped=job["stop"].is_set)
                if found is not None:               # an answer cut off leaves its passage unread
                    row["read"] += 1
                    row["finds"] += [{"passage": i, "speaker": speaker, **f} for f in found]      # (f1222) which of the turn's row's passages
            for i, (text, speaker) in enumerate(passages, 1):        # (f1227) after all of the rest, so that it costs none of it its reading
                known = [f for f in row["finds"] if f["passage"] == i]
                had = reader().holding(text, rec, speaker, known=known, stopped=job["stop"].is_set)
                if had is not None:
                    row["pack_read"] += 1
                    row["finds"] += [{"passage": i, "speaker": speaker, **f} for f in had]
    except Cancelled:
        pass
    finally:
        turnlog.add_beside(to, {**row, "seconds": round(time.perf_counter() - began, 2)})
        backend.reopen_session(job["lane"])         # last (f1226): nothing asks under it again, and the worker need not remember it


def stop(session, who: str | None = None) -> None:
    """This character has moved on, or the campaign closes (everyone's): the reading ends where it is, and its call with it."""
    from llm import backend
    for one in [who] if who else list(session.story_reading):
        job = session.story_reading.pop(one, None)
        if job:
            job["stop"].set()                       # (f1227) set even where its thread has yet to start, which then ends at its first question
            if job["thread"].is_alive():
                backend.cancel_session(job["lane"])


def fight_ended(fight) -> None:
    """A fight is over (scenes/combat_scene.py ended): the scene lets go of it, and the input's record still wants how it left everyone."""
    if (playing := actor.registers().open_turn) is not None:
        playing["story_fight"] = fight


def opened(ws, who: str) -> dict:
    """What an input finds: what this character carries, and where the ledger stands."""
    return {"pack": _pack(ws, who), "fight": None, "rows": len(ledger.this_turn()), "last": ledger.last(), "untold": [say for _, say, _ in ws.earlier_lines(who)]}


def words_of(shown: dict) -> tuple[str, str]:
    """A thing shown, as the reader takes it: the text, and who speaks ("" for the narrator)."""
    text = shown["text"]
    if shown["kind"] == "speech" and (said := _SAID[0].search(text) or _SAID[1].search(text)):
        words = text[said.end():]
        return text[:said.start()] + (words if '"' in words else f'"{words}"'), said[1]      # (f1217) a companion's line comes with no marks
    return text, ""


def record(ws, who: str, before: dict) -> dict:
    """What the engine recorded of this character in the input that ends now, in the shape the check reads."""
    rows = ledger.last() if ledger.last() is not before["last"] else ledger.this_turn()[before["rows"]:]     # a line's rows are the last turn's by now
    rows = [r for r in (_named(r) for r in rows if r.get("of", who) == who) if any(r.get(k) for k in ("say", "why", "what", "step", "amount"))]
    pack, party = _pack(ws, who), _party(ws, who)
    return {"party": party, "player_line": before.get("line", ""), "rows": rows, "moves": _moves(ws, who, before["pack"], pack),
            "pack": [name if n == 1 else f"{name} x{n}" for name, n in pack.items()], "held": _held(ws, who), "fight": _fight(ws, who, before), "scene": _scene(ws, who) + _known(ws, who, before, party)}


def _named(row: dict) -> dict:
    """The row in words: a step not done says what it was after in its own words, or only as the thing it was after, and (f1220) a row the
    engine keeps without a sentence, as a sighting, says what its fields hold."""
    of = lambda key: str(row.get(key) or "").replace("_", " ")
    after, what = row.get("after") or {}, of("what") or of("attempt")
    thing = str(after.get("item") or after.get("ware") or (row.get("facts") or {}).get("what") or of("species"))
    what = " ".join(x for x in (what, "" if thing.lower() in what.lower() else thing, of("quarry_stage")) if x)
    return {**row, **({"what": what} if what else {})}


def _pack(ws, who: str) -> Counter:
    from engine import items, objects
    sheet, out = ws.player_of(who).character, Counter()
    for item in (*sheet.inventory, *sheet.equipment.values()):
        out[items.display_name(item)] += item.quantity
    out.update(k.name for k in sheet.key_items)
    out.update(o.name for o in objects.carried(ws.store, who))
    return out


def _held(ws, who: str) -> list[str]:
    """(f1227) What this character has in use that no pack lists: what their weapons shoot, which the game keeps no count of, and a light
    they lit below ground (scenes/field_actions.py ensure_light)."""
    from engine import items
    me = ws.player_of(who)
    lit, delve = me.field.get("lit"), me.delve
    mine = [(i, items.CATALOG.get(i.base)) for i in (*me.character.inventory, *me.character.equipment.values())]
    shot = [f"what the {items.display_name(i)} shoots (arrows, bolts or stones), and the quiver or pouch for it" for i, b in mine if b and b.reach == "ranged" and b.damage == "physical"]
    return shot + (["a burning torch or other light, lit earlier, in hand"] if lit and delve and delve.get("dungeon") == lit["dungeon"] and lit["until"] > ws.minutes else [])


def _moves(ws, who: str, had: Counter, has: Counter) -> list[dict]:
    """What came, went and was left lying: by the operations' own transfers, and by the pack where a way in or out writes none."""
    from engine import items
    moved, sheet = Counter(), ws.player_of(who).character
    named = {i.uid: items.display_name(i) for i in (*sheet.inventory, *sheet.equipment.values())}
    for op in ws.line_ops:
        for of, flow, what, row in op.transfers:
            if of == who:
                n = _COUNTED.search(what)
                now = named.get((row or {}).get("item")) if flow == "in" else None                 # (f1226) a find may be given its name after it was taken
                moved[flow, now or _COUNTED.sub("", what)] += int(n[1]) if n else 1
    for name in had.keys() | has.keys():
        more = has[name] - had[name] - moved["in", name] + moved["out", name]
        if more:
            moved["in" if more > 0 else "out", name] += abs(more)
    return [{"flow": flow, "what": what, "count": n} for (flow, what), n in moved.items() if n > 0]


def _state(f, duel: bool = False, died=()) -> str:
    """(f1220) One of the player's own is down, not dead, until the engine says that they died (`died`: those it has said it of)."""
    return ("down" if duel or f.side == "ally" and not f.counters.get("dead") and f.id not in died else "dead") if not f.alive else "yielded" if f.surrendered else "fled" if f.fled else "down" if f.unconscious_round else "standing"


def _fight(ws, who: str, before: dict) -> dict | None:
    """The fight as the input left it: the one still on, or the one that ended in it."""
    fight = ws.combat.fight if ws.combat else before["fight"]
    if not fight:
        return None
    died = {f"ally_{m['id']}" for m in ws.player_of(who).party if m.get("fallen")}
    row = lambda side: [{"name": combat.who(f), "state": _state(f, fight.duel, died)} for f in fight.fighters if f.side == side]
    return {"over": not ws.combat, "foes": row("enemy"), "allies": row("ally")}


def _place(ws, who: str):
    return ws.store.load_place(ws.player_of(who).location)


def _scene(ws, who: str) -> list[str]:
    """Who and what is here, so that nobody and nothing the game holds is taken for made up."""
    place = _place(ws, who)
    fallen = [b["name"] for b in place.bodies] + [str(c["creature"]).replace("_", " ") for c in place.carcasses]
    out = [f"Place: {ws.world.places[place.id].name}." if place.id in ws.world.places else "",
           "People here: " + ", ".join(n.label(who) for n in ws.present) + "." if ws.present else "",
           "Lying here, dead: " + ", ".join(fallen) + "." if fallen else "",
           f"In view: {ws.wildlife[0].name}." if ws.wildlife else ""]
    held = [n.label(who) for n in ws.present if n.id in ws.player_of(who).prisoners]
    out.append("Captives, bound: " + ", ".join(held) + "." if held else "")
    if ws.combat:
        out += [f"{combat.who(f)} is {combat.condition(f)}." for f in ws.combat.fight.fighters if battlefield.is_foe(f) and _state(f) == "standing"]
    return [line for line in out if line]


def _party(ws, who: str) -> list[str]:
    """(f1223) Who travels with this character, by name."""
    kept = along.kept(ws.store, who)
    party = [m["name"] for m in presence.hires(ws, who) if m.get("name")] + [c.name for c in ws.player_of(who).character.companions if c.active and c.name]
    return party + [n.label(who) for n in ws.present if n.id in kept]


def _known(ws, who: str, before: dict, party: list[str]) -> list[str]:
    """(f1220) What the game holds from before this input that a passage may well speak of: who travels with this character, how far their
    jobs have come, the room they have, what the people here have lived with them, and what happened that no passage had told yet."""
    me = ws.player_of(who)
    out = ["With the player: " + ", ".join(party) + "." if party else ""]
    out.append(f"In the player's purse: {money.words(me.character.coins)}.")
    out += [f"The player's job: {quests.progress_line(q, me.character.inventory, ws.minutes, me.quests)}." for q in me.quests]
    out.append("The player has a room here, paid for, until mid-morning." if me.room == me.location and me.room_until > ws.minutes else "")
    for n in ws.present:
        lived = [memory.render(m.text).strip() for m in n.memories if m.kind in memory.FIRST_HAND and memory.of(m, who)][-3:]
        out += [f"What {n.label(who)} remembers of the player: {' '.join(lived)}"] if lived else []
    return [line for line in out if line] + [f"Shortly before: {say}" for say in before.get("untold") or []]
