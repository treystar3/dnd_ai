"""(f977) The guild board takes down the postings of situations that are over, and keeps those of situations that still stand.
refresh_board kept every posting that came from a situation whatever became of it, and cut what it kept by its place in the list: in
time the board was seven jobs nobody needed and never changed again, while a live situation's own job was cut for room.
Held here: the posting of an ended situation goes, and so does one whose record is no longer kept; a live one stays, last on a full
board or among more than the board holds; an ordinary posting is still rolled for; new work fills what is freed.
Run: python tools/sim/board_situations_977_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import clock, pulse, quests

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


HALL = "guild_house"
g = simlib.campaign("board_situations_977_test", seed=7, location=HALL)
ws, store = g.scene, g.store
ws.player.guild_rank = "F"
SIZE = quests.G["board_size"] + ws.guild_perks()["board"] + quests.hall_tier(ws.world, HALL)["size"]
KEEP = quests.G["board_keep"]


def refreshed(postings, threads, keep=KEEP):
    """The titles on the board after a day, begun from (title, thread) postings and situations {id: status}."""
    world_state = store.load_world_state() or pulse.empty_state(ws.minutes)
    world_state["threads"] = [{"id": i, "status": s} for i, s in threads.items()]
    store.save_world_state(world_state)
    place = store.load_place(HALL)
    place.board = [quests._quest("hunt", "F", t, ws.minutes, creature=f"c{n}", place="greywood", **({"thread": th} if th else {}))
                   for n, (t, th) in enumerate(postings)]
    day = clock.day(ws.minutes)
    place.board_day = day - 1
    quests.G["board_keep"] = keep
    try:
        ws.refresh_board(HALL, place, day, stakes=False)
    finally:
        quests.G["board_keep"] = KEEP
        world_state["threads"] = []
        store.save_world_state(world_state)
    return [q["title"] for q in store.load_place(HALL).board]


over = [(f"over {n}", f"t{n}") for n in range(SIZE)]
board = refreshed(over, {f"t{n}": ("resolved" if n % 2 else "ended") for n in range(SIZE)})
check("a board of ended situations' postings is cleared", not any(t.startswith("over") for t in board), board)
check("...and new work takes their place", len(board) > 0, board)
check("a situation whose record is no longer kept: its posting goes", not any(t.startswith("over") for t in refreshed(over, {})))
plain = [(f"plain {n}", "") for n in range(SIZE)]
board = refreshed(plain + [("live", "t")], {"t": "active"}, keep=1.0)
check("a live situation's posting last on an overfull board stays", "live" in board and len(board) == SIZE, board)
check("...and an ordinary one gives up its place", sum(t.startswith("plain") for t in board) == SIZE - 1, board)
many = [(f"live {n}", f"t{n}") for n in range(SIZE + 2)]
check("more live ones than the board holds: every one stays", len(refreshed(many, {t: "active" for _, t in many})) == SIZE + 2)
check("an ordinary posting is still rolled for", not any(t.startswith("plain") for t in refreshed(plain, {}, keep=0.0)))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
