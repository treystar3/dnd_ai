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

import re
import threading
import time
from collections import Counter

from engine import actor, combat, crashlog, ledger, operation

LOG = "story_check.jsonl"                                                # beside the turn log

_COUNTED = re.compile(r"\s+x(\d+)$")
_SAID = re.compile(r'(?m)^([^\n:"]{1,60}): (?=\S)')                     # how the turn log writes a person's words, quoted or not (engine/turnlog.py)


def position(ws, phase: str) -> None:
    from engine import turnlog
    playing = actor.registers().open_turn
    if playing is None or not turnlog.enabled():
        return
    with crashlog.carried("story_count"):
        if phase == "before":
            stop(ws.session)
            playing["story_before"] = opened(ws, ws.acting)
        elif before := playing.pop("story_before", None):
            before["fight"] = playing.pop("story_fight", None)
            before["line"] = next((str(r["text"]) for r in playing["rows"] if r.get("text") and not str(r["text"]).startswith("#")), "")      # (f1210)
            told = [s for s in playing["shown"] if s["kind"] in turnlog.PROSE]
            if told and reader().here():
                begin(ws, told, record(ws, ws.acting, before))


def reader():
    from engine import story_reader
    return story_reader


def begin(ws, told: list[dict], rec: dict) -> None:
    """(f1219) Read what this input told, on a thread of the session's own; `stop` ends it at the next input."""
    from llm import backend
    job = {"stop": threading.Event(), "row": {**turn_head(ws), "shown": len(told), "read": 0, "finds": []}}
    began = time.perf_counter()
    backend.reopen_session(_lane(ws.session))

    def run() -> None:
        from llm.errors import Cancelled, Failure
        try:
            with crashlog.carried("story_count.read", quiet=Failure), backend.lane("background", session=_lane(ws.session)):
                for text, speaker in map(words_of, told):
                    found = reader().read(text, rec, speaker, stopped=job["stop"].is_set)
                    job["row"]["read"] += 1
                    job["row"]["finds"] += found
        except Cancelled:
            pass
        write(job["row"], round(time.perf_counter() - began, 2))

    job["thread"] = threading.Thread(target=run, name="story check", daemon=True)
    ws.session.story_reading = job
    job["thread"].start()
    ws.session.own(job["thread"])


def stop(session) -> None:
    """The player has moved on, or the campaign closes: the reading ends where it is, and its call with it."""
    from llm import backend
    job, session.story_reading = session.story_reading, None
    if job and job["thread"].is_alive():
        job["stop"].set()
        backend.cancel_session(_lane(session))


def _lane(session) -> str:
    """Whose calls the worker holds the reading's to be: this campaign's readings and nothing else of its."""
    return f"{getattr(session.store, 'root', '') or ''}:story"


def turn_head(ws) -> dict:
    from engine import turnlog
    return {**turnlog._head(), "turn": ws.store.meta.turn}


def write(row: dict, seconds: float) -> None:
    from engine import turnlog
    turnlog.beside(LOG, {**row, "seconds": seconds})


def fight_ended(fight) -> None:
    """A fight is over (scenes/combat_scene.py ended): the scene lets go of it, and the input's record still wants how it left everyone."""
    if (playing := actor.registers().open_turn) is not None:
        playing["story_fight"] = fight


def opened(ws, who: str) -> dict:
    """What an input finds: what this character carries, and where the ledger stands."""
    return {"pack": _pack(ws, who), "fight": None, "rows": len(ledger.this_turn()), "last": ledger.last()}


def words_of(shown: dict) -> tuple[str, str]:
    """A thing shown, as the reader takes it: the text, and who speaks ("" for the narrator)."""
    text = shown["text"]
    if shown["kind"] == "speech" and (said := _SAID.search(text)):
        words = text[said.end():]
        return text[:said.start()] + (words if '"' in words else f'"{words}"'), said[1]      # (f1217) a companion's line comes with no marks
    return text, ""


def record(ws, who: str, before: dict) -> dict:
    """What the engine recorded of this character in the input that ends now, in the shape the check reads."""
    rows = ledger.last() if ledger.last() is not before["last"] else ledger.this_turn()[before["rows"]:]     # a line's rows are the last turn's by now
    rows = [_named(r) for r in rows if r.get("of", who) == who]
    pack = _pack(ws, who)
    return {"player_line": before.get("line", ""), "rows": rows, "moves": _moves(ws, who, before["pack"], pack),
            "pack": [name if n == 1 else f"{name} x{n}" for name, n in pack.items()], "fight": _fight(ws, before), "scene": _scene(ws, who)}


def _named(row: dict) -> dict:
    """A step not done says what it was after in its own words, or only as the thing it was after."""
    after = row.get("after") or {}
    thing = str(after.get("item") or after.get("ware") or "")
    what = str(row.get("what") or "")
    return row if not thing or thing.lower() in what.lower() else {**row, "what": f"{what} {thing}".strip()}


def _pack(ws, who: str) -> Counter:
    from engine import items, objects
    sheet, out = ws.player_of(who).character, Counter()
    for item in (*sheet.inventory, *sheet.equipment.values()):
        out[items.display_name(item)] += item.quantity
    out.update(k.name for k in sheet.key_items)
    out.update(o.name for o in objects.carried(ws.store, who))
    return out


def _moves(ws, who: str, had: Counter, has: Counter) -> list[dict]:
    """What came, went and was left lying: by the operations' own transfers, and by the pack where a way in or out writes none."""
    moved = Counter()
    for op in ws.line_ops:
        for of, flow, what, _ in op.transfers:
            if of == who:
                n = _COUNTED.search(what)
                moved[flow, _COUNTED.sub("", what)] += int(n[1]) if n else 1
    for name in had.keys() | has.keys():
        more = has[name] - had[name] - moved["in", name] + moved["out", name]
        if more:
            moved["in" if more > 0 else "out", name] += abs(more)
    return [{"flow": flow, "what": what, "count": n} for (flow, what), n in moved.items() if n > 0]


def _state(f, duel: bool = False) -> str:
    return ("down" if duel else "dead") if not f.alive else "yielded" if f.surrendered else "fled" if f.fled else "down" if f.unconscious_round else "standing"


def _fight(ws, before: dict) -> dict | None:
    """The fight as the input left it: the one still on, or the one that ended in it."""
    fight = ws.combat.fight if ws.combat else before["fight"]
    if not fight:
        return None
    row = lambda side: [{"name": combat.who(f), "state": _state(f, fight.duel)} for f in fight.fighters if f.side == side]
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
        out += [f"{combat.who(f)} is {combat.condition(f)}." for f in ws.combat.fight.fighters if f.side == "enemy" and _state(f) == "standing"]
    return [line for line in out if line]
