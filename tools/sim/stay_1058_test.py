"""(f1058) Someone placed in a town for a time leaves for good by the place's clock, and the town hears of it (docs/design/48_maren_refined.md
rows M24 and M25). The class is anyone with a date (npc/models.py stays_until; engine/pulse.py stay_for, end_stays, leave_town): a made-up
buyer put up in Parth's square for three days, with no words of her own in data; then two people written in the test's own data; then
Maren's record. Held here, by the fault each check catches:
1. someone leaves before the hour, or only in part (a place's row, the journal, the news), or twice; an earlier date takes a later one's place;
2. the news is as old as the character's return and not as the leaving, or is heard down the road before it has walked there;
3. someone vanishes from beside a character: at their own place, on their routine, placed by a situation, come looking for the character;
   or stays on past the morning after they part; or a rest beside them and the walk away, in one line, count as time apart;
4. someone leaves who goes along with a character, waits for one, is held bound or fights beside one;
5. after a night slept, or a long road walked (typed or by command), past the date, they are there still at the waking or the arrival;
6. what they had offered stands after them, for the character here or for one elsewhere;
7. with two characters, one beside them is not enough to keep them; with neither, they leave twice;
8. a rollback keeps a part of the leaving, or an operation run again after an ask says it twice; drift walks a staying trade on; someone in
   no place leaves from nowhere; someone with no date leaves, or a save from before there were dates does not read;
9. a written person's own words are not used; Maren's record stays for being protected, or is marked as the old lesson's end marks it;
10. a fault in the data (pulse.yaml stays) goes unseen at start-up.
Run: python tools/sim/stay_1058_test.py"""
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
from engine import along, asked, clock, data_check, drift, entities, mentor, obligations, pulse, quests, roads, routines, threads
from npc import authored
from npc.models import NPC
from storage import saves
from storage.campaign import PlayerState

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


if not hasattr(pulse, "stay_for"):
    check("a stay in a town is given a date (engine/pulse.py stay_for)", False, "no such function")
    sys.exit(1)

NAME = "stay_1058"
HOME, SQUARE, INN, TEMPLE, NEXT_TOWN, FAR = "parth", "trading_square", "tilted_plough", "parth_temple", "willowmead", "riverhaven"
NOON, DATE, DAY = 240, 4200, clock.MINUTES_PER_DAY         # the first day at noon; six in the morning, three days on; a day
PETRA = "Petra Lunn"
pulse.P.update(max_new_events_per_action=0, max_engine_events_per_action=0)      # the world starts nothing of its own: only its clocks run
roads.R["chance_per_leg"] = 0.0
TRAVEL = drift.rules()["travellers"]
TRAVEL["chance"] = 0.0
g = None


def fresh(at=INN, minutes=NOON):
    global g
    if g:
        g.close()
    g = simlib.campaign(NAME, seed=7, location=at, minutes=minutes)
    g.scene.enter(at)
    g.store.save_player(g.scene.player)
    return g.scene, g.store


def placed(ws, name=PETRA, at=SQUARE, days=3, role="merchant", npc=None) -> str:
    """Someone put up at a place, for so many days on from the first day's noon (for good when none)."""
    npc = npc or NPC(id=name.split()[0].lower(), name=name, gender="female", people="human", role=role, location=at, description="In a travelling cloak.")
    npc.location = at
    if days:
        pulse.stay_for(npc, days, NOON)
    ws.store.save_npc(npc)
    p = ws.store.load_place(at)
    p.residents.append(npc.id)
    ws.store.save_place(p)
    ws.people_of(ws.player.location)
    return npc.id


def second(store, at, **fields) -> PlayerState:
    """A second character's saved row, standing at `at`."""
    other, _ = simlib.make_character("mage", random.Random(2))
    other.id = "vessa"
    row = PlayerState(character=other, location=at, mentor={"never": True}, **fields)
    store.save_player(row, "vessa")
    return row


def until(ws, minute) -> None:
    """The clock comes to this minute in one step, and the world moves, as it does after any line."""
    with ws.operation("test:hours", "time passes", world=True) as op:
        ws.advance(minute - ws.minutes)
        ws.run_pulse()
    if op.state != "committed":
        raise SystemExit(f"the hours did not pass: {op.failure}")


def play(ws, line, *steps) -> list:
    stub.plan = list(steps)
    ws.play(line)
    return [f"{o.kind}: {o.failure}" for o in ws.line_failed + ws.line_world_failed]


def news(store, name) -> list:
    return [n for n in (store.load_world_state() or {}).get("news", []) if name in n["text"]]


def facts(store, nid) -> tuple:
    """What the save says of them: their date, how they are gone, where they are among the residents, the journal's rows and the town's news."""
    n = store.load_npc(nid)
    return (n.stays_until, n.gone, [p for p in (HOME, SQUARE, FAR) if nid in store.load_place(p).residents],
            [(r["minute"], r["data"]["dead"]) for r in store.journal_tail(50, kind="npc_gone", target=nid)],
            [(x["minute"], x["origin"], x.get("times", 1)) for x in news(store, n.name)])


def left(store, nid, minute, town=HOME) -> bool:
    """They left for good at this minute, once: in no place, alive in the journal, and the town's news, all of that minute."""
    _, gone, homes, rows, told = facts(store, nid)
    return bool(gone) and not homes and rows == [(minute, False)] and told == [(minute, town, 1)]


def stays(store, nid, date, at=SQUARE) -> bool:
    """Nothing of a leaving: they are where they were, until this date."""
    return facts(store, nid) == (date, "", [at] if at else [], [], [])


try:
    # ---------------------------------------------------------------- 1, 2. the hour, once; the town's news and its age
    ws, store = fresh()
    petra = placed(ws)
    check("(three days on from the first day's noon is the fourth day, at the hour people set out)",
          clock.day(DATE) == 4 and clock.hour(DATE) == 6 and stays(store, petra, DATE), facts(store, petra))
    until(ws, DATE - 1)
    check("1. nobody leaves before the hour", stays(store, petra, DATE), facts(store, petra))
    until(ws, DATE)
    check("1. at the hour they are gone for good: in no place, alive in the journal, and the town's news", left(store, petra, DATE), facts(store, petra))
    said = [store.load_npc(petra).gone, *(n["text"] for n in news(store, PETRA))]
    check("1. one with no words of her own leaves in the general ones, which name her as the town knew her",
          len(said) == 2 and "Parth" in said[0] and all(w in said[1] for w in (PETRA, "merchant", "Parth")) and not any(c in t for t in said for c in "{}\u2013\u2014"), said)
    heard = lambda at, now: PETRA in str(pulse.news_window(store.load_world_state(), ws.world, at, now, limit=300))
    walks = pulse.travel_delay(ws.world, HOME, FAR)
    check("2. the town hears it at once, and down the road once it has walked there",
          heard(SQUARE, DATE) and walks and not heard(FAR, DATE + walks - 1) and heard(FAR, DATE + walks), walks)
    until(ws, DATE + 3 * DAY)
    check("1. nobody leaves twice", left(store, petra, DATE), facts(store, petra))

    ws, store = fresh()
    petra, dead = placed(ws, days=10), placed(ws, "Edda Vole")
    n = store.load_npc(petra)
    pulse.stay_for(n, 3, NOON)
    kept = n.stays_until
    pulse.stay_for(n, 12, NOON)
    check("1. an earlier date never takes a later one's place, and a later one does", (kept, n.stays_until) == (DATE + 7 * DAY, DATE + 9 * DAY),
          (kept, n.stays_until))
    pulse.remove_npc(store, ws.world, store.load_npc(dead), "killed on the road", DATE - DAY, dead=True, live=())
    until(ws, DATE + 60)
    check("1. one who was gone another way before the date does not leave again", facts(store, dead)[3:] == ([(DATE - DAY, True)], []), facts(store, dead))

    # ---------------------------------------------------------------- 3. never from beside a character
    ws, store = fresh(SQUARE)
    petra = placed(ws)
    until(ws, DATE + 90)
    check("3. nobody vanishes from beside a character: the date is the next morning's", stays(store, petra, DATE + DAY), facts(store, petra))
    failed = play(ws, "I walk to the Tilted Plough.", {"kind": "move", "destination": INN})
    check("(they part)", not failed and ws.player.location == INN and stays(store, petra, DATE + DAY), (failed, ws.player.location))
    until(ws, DATE + DAY + 90)
    check("3. ...and they leave the morning after they part", left(store, petra, DATE + DAY), facts(store, petra))

    ws, store = fresh(SQUARE, DATE - 240)
    petra = placed(ws)
    failed = play(ws, "I sleep here for eight hours, then walk to Willowmead.", {"kind": "wait", "wait_minutes": 480}, {"kind": "move", "destination": NEXT_TOWN})
    check("3. a sleep beside them past the hour, and the walk away in the same line: the hours beside them are not the road's",
          not failed and ws.player.location == NEXT_TOWN and ws.minutes > DATE + 600 and stays(store, petra, DATE + DAY), (failed, ws.player.location, facts(store, petra)))

    ws, store = fresh(TEMPLE)
    routines.R["roles"] = {**routines.R["roles"], "ferryman": 1.0, "tinker": 0.0}
    routines.R["slots"] = [{"when": "dawn", "where": "temple", "weight": 1}]
    habit, put, came, far = (placed(ws, name, role=role) for name, role in (("Wynne Hale", "ferryman"), ("Osk Marl", "tinker"), ("Gerda Pell", "tinker"),
                                                                            ("Ivo Stark", "tinker")))
    street_now, threads.street_now = threads.street_now, lambda state, world, at, now: (None, {put: TEMPLE})
    try:
        with ws.operation("test:visit", "someone comes looking", world=True):
            ws.visit(store.load_npc(came), DATE + 120)
        until(ws, DATE + 30)
    finally:
        threads.street_now = street_now
    here = {n.id for n in ws.present}
    for who, how in ((habit, "on their routine"), (put, "where a situation has them"), (came, "come looking for the character")):
        check(f"3. nor from beside a character elsewhere in town, {how}", who in here and stays(store, who, DATE + DAY), (here, facts(store, who)))
    check("3. ...while one in the town, not beside them, leaves", left(store, far, DATE), facts(store, far))

    # ---------------------------------------------------------------- 4. nor while a character has a hold on them
    ws, store = fresh()
    goes, waits, bound, fights = (placed(ws, name) for name in ("Wynne Hale", "Osk Marl", "Gerda Pell", "Ivo Stark"))
    rows = [along.begin(store, ws.world, store.load_npc(nid), "vessa", [HOME], SQUARE, NOON) for nid in (goes, waits)]
    along.set_down(store, rows[1], NOON)
    rows.append(entities.begin(store, "captive", f"captive:{bound}", "Gerda Pell", NOON, initial="held", owner="vessa", place=SQUARE, links={"npc": bound}))
    vessa = second(store, FAR, party=[{"id": f"npc_{fights}", "name": "Ivo Stark", "role": "fighter", "npc": fights}])
    until(ws, DATE + 90)
    HELD = ((goes, "goes along with a character"), (waits, "waits for one"), (bound, "is held bound by one"), (fights, "fights beside one"))
    for who, how in HELD:
        check(f"4. nobody leaves who {how}, wherever the character is", stays(store, who, DATE + DAY), facts(store, who))
    for e in rows[:2]:
        along.end(store, ws.world, e, ws.minutes)
    entities.move(store, rows[2], "released", ws.minutes)
    vessa.party.clear()
    store.save_player(vessa, "vessa")
    until(ws, DATE + DAY)
    check("4. ...and each leaves the morning after they are let go", all(left(store, who, DATE + DAY) for who, _ in HELD), [facts(store, who) for who, _ in HELD])

    # ---------------------------------------------------------------- 5. the hours of one long step
    ws, store = fresh(NEXT_TOWN, DATE - 240)
    petra = placed(ws)
    failed = play(ws, "I lie down and sleep for eight hours.", {"kind": "wait", "wait_minutes": 480})
    check("5. a night slept past the date, elsewhere: they left at the date, not at the waking, and the news is that old",
          not failed and ws.minutes >= DATE + 240 and left(store, petra, DATE), (failed, ws.minutes, facts(store, petra)))

    def job(giver, who) -> dict:
        """A hunt this character holds from the giver, its contract open."""
        q = quests._quest("hunt", "F", "Hunt a wolf", NOON, False, creature="wolf", issuer=giver, issuer_name=PETRA)
        obligations.open_(store, "contract", giver, who, q["title"], NOON, terms={"quest": q["id"]}, key=str(q["id"]))
        return q

    for how, line, steps in (("typed", "I set out for Parth.", [{"kind": "move", "destination": HOME}]), ("by command", f"#goto {HOME}", [])):
        ws, store = fresh(FAR, DATE - DAY)
        petra, behind = placed(ws, at=HOME), placed(ws, "Osk Marl", at=FAR)
        ws.player.visited.append(HOME)
        ws.player.quests.append(job(petra, ws.acting))
        store.save_player(ws.player)
        vessa = second(store, INN, quests=[job(petra, "vessa")])
        for who in (ws.acting, "vessa"):
            simlib.offer(store, petra, "work", {"task": "carry wool", "coins": 10, "minutes": 60}, who=who)
            simlib.offer(store, petra, "request", {"title": "Find a lost bale"}, who=who)
        arrived, narrate = [], ws.narrate
        ws.narrate = lambda *a, **k: (arrived.append((ws.player.location, petra in {n.id for n in ws.present}, bool(store.load_npc(petra).gone))), narrate(*a, **k))[1]
        failed = play(ws, line, *steps)
        check(f"5. a long road back, {how}: they are gone before the arrival is told, since the date",
              not failed and arrived and arrived[0] == (HOME, False, True) and left(store, petra, DATE), (failed, arrived, ws.minutes, facts(store, petra)))
        check(f"5. ...and so is one they walked away from, a day before it ({how})", left(store, behind, DATE, FAR), facts(store, behind))
        check(f"6. ...and nothing they had offered or were owed stands, for the one who walked or the one elsewhere ({how})",
              not obligations.open_ones(store, holder=petra) and not ws.player.quests and not any(p.quests for p in store.characters())
              and all("came to nothing" in str(p.character.item_history) for p in store.characters()),
              ([(e.ref, e.state) for e in obligations.open_ones(store, holder=petra)], [(p.character.id, p.quests, p.character.item_history) for p in store.characters()]))

    # ---------------------------------------------------------------- 7. two characters
    ws, store = fresh()
    petra = placed(ws)
    vessa = second(store, SQUARE)
    until(ws, DATE + 90)
    check("7. a second character beside them is enough to keep them, the scene's own elsewhere", stays(store, petra, DATE + DAY), facts(store, petra))
    vessa.location = FAR
    store.save_player(vessa, "vessa")
    until(ws, DATE + DAY)
    until(ws, DATE + 3 * DAY)
    check("7. ...and with neither beside them they leave, once", left(store, petra, DATE + DAY), facts(store, petra))

    # ---------------------------------------------------------------- 8. rolled back; drift; in no place; no date
    ws, store = fresh()
    petra = placed(ws)
    simlib.offer(store, petra, "work", {"task": "carry wool", "coins": 10, "minutes": 60})
    with ws.operation("test:fails", "the hours pass, and then it fails", world=True) as op:
        ws.advance(DATE + 90 - ws.minutes)
        ws.run_pulse()
        inside = store.load_npc(petra).gone
        raise RuntimeError("the operation fails at its end")
    check("8. a leaving rolled back leaves nothing of it", inside and op.state == "rolled_back" and stays(store, petra, DATE) and simlib.offered(store, petra, "work"),
          (inside, op.state, facts(store, petra)))
    asks = []

    def hours_then_ask(op):
        ws.advance(DATE + 90 - ws.minutes)
        ws.run_pulse()
        return asked.call("f1058", "a call after they have left", lambda: asks.append(1) or "answered", outside=True)

    op, got = ws.asked_operation("test:asked", "the hours pass, and something is asked", hours_then_ask, world=True)
    check("8. ...and in an operation that stands down to ask and runs again, they leave once", op.state == "committed" and got == "answered" and asks == [1]
          and left(store, petra, DATE), (op.state, got, asks, facts(store, petra)))

    ws, store = fresh()
    here, there = placed(ws, "Osk Marl", role="ferryman"), placed(ws, "Gerda Pell", role="ferryman", days=0)
    keep = dict(TRAVEL)
    TRAVEL.update(roles=["ferryman"], chance=1.0, every_days=0)
    moved = [drift.travellers(store, ws.world, pulse.empty_state(NOON), NOON, random.Random(i)) for i in range(8)]
    TRAVEL.update(keep)
    check("8. a trade that travels is not walked on while they stay, and one with no date is",
          stays(store, here, DATE) and store.load_npc(there).location not in (HOME, SQUARE), moved)

    ws, store = fresh()
    petra, lives = placed(ws), placed(ws, "Edda Vole", days=0)
    pulse.take_out(store, store.load_npc(petra))
    raw = store._db.execute("SELECT json FROM npcs WHERE id = ?", (lives,)).fetchone()[0]
    until(ws, DATE + 90)
    check("8. one taken out of every place leaves from nowhere: they stay on", stays(store, petra, DATE + DAY, at=""), facts(store, petra))
    pulse.move_npc(store, store.load_npc(petra), SQUARE)
    until(ws, DATE + 40 * DAY)
    check("8. ...and, back in one, leave the next morning", left(store, petra, DATE + DAY), facts(store, petra))
    check("8. a record without the field, as every save before it has, reads, and lives there for good",
          "stays_until" not in raw and stays(store, lives, 0), facts(store, lives))
    ws, store = fresh()
    check("8. ...and a save that never had a date has nobody to ask after", store.stays_over(DATE + 1000 * DAY) == [], store.stays_over(DATE + 1000 * DAY))

    # ---------------------------------------------------------------- 9. people written in data, then Maren
    BRAM = {"id": "bram", "name": "Bram Oakley", "gone": "took the east road with his wagon mended",
            "news": "Bram Oakley has taken the east road, his wagon mended at last."}
    LISS = {"id": "liss", "name": "Liss Yarrow", "gone": "went home to the coast"}
    written, authored.written = authored.written, lambda: [(BRAM, None), (LISS, None)]
    try:
        ws, store = fresh()
        bram, liss = placed(ws, BRAM["name"]), placed(ws, LISS["name"])
        until(ws, DATE + 90)
    finally:
        authored.written = written
    check("9. one written in data leaves in the words of their own block", left(store, bram, DATE)
          and (store.load_npc(bram).gone, news(store, BRAM["name"])[0]["text"]) == (BRAM["gone"], BRAM["news"]), (facts(store, bram), news(store, BRAM["name"])))
    check("9. ...and what the block has no words for is said in the general ones",
          left(store, liss, DATE) and store.load_npc(liss).gone == LISS["gone"], facts(store, liss))

    HERS, her = mentor.M["npc"], mentor.M["npc"]["id"]
    ws, store = fresh()
    placed(ws, npc=authored.make(HERS, ws.world), days=mentor.M["stays"]["met"])
    ends = store.load_npc(her).stays_until
    until(ws, ends + 90)
    check("9. Maren's record leaves as anyone's does, protected or not, in her own block's words", ends == DATE + 7 * DAY and store.load_npc(her).protected
          and left(store, her, ends) and (store.load_npc(her).gone, news(store, HERS["name"])[0]["text"]) == (HERS["gone"], HERS["news"]), (ends, facts(store, her)))
    check("9. ...and it is no end of the old lesson", mentor.moved_on_at(store) is None, mentor.moved_on_at(store))
    ws, store = fresh(SQUARE)
    for _ in range(2):
        with ws.operation("test:settle", "the old lesson ends", world=True) as op:
            ws.mentor_settle()
    check("9. the old lesson's end is the same leaving, once, from beside the character, and its mark is read", op.state == "committed"
          and left(store, her, NOON) and mentor.moved_on_at(store) == NOON, (op.failure, facts(store, her), mentor.moved_on_at(store)))

    # ---------------------------------------------------------------- 10. the data held at start-up
    load, shipped = data_check._load, pulse.P["stays"]

    def found(stays) -> list:
        """What the start-up check says of the stays, with this section in the pulse's file."""
        data_check._load = lambda rel: {**load(rel), "stays": stays} if rel == "data/rules/pulse.yaml" else load(rel)
        try:
            return [x for x in data_check.check() if "stays" in x]
        finally:
            data_check._load = load

    check("10. the start-up check finds nothing wrong with the stays as shipped", not found(shipped), found(shipped))
    PLANTED = {"an hour no day has": {"leaves_at": 25}, "an hour that is no number": {"leaves_at": "six"}, "no words for the news": {"news": " "},
               "a word nothing fills": {"gone": "left for {place}"}, "a brace left open": {"news": "{name has left"}}
    for fault, change in PLANTED.items():
        got = found({**shipped, **change})
        check(f"10. ...and finds {fault}", len(got) == 1 and next(iter(change)) in got[0], got)
    check("10. ...and the section missing", len(found(None)) == 1, found(None))
finally:
    if g:
        g.close()
    saves.drop(NAME)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
