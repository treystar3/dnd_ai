"""(f924) Accepting a NAMED contract never takes another request (audit fault P2). With no clerk in the scene the board is not offered, and
a step whose item names a posting on this hall's board fell through to requests[0]. Held now: an item that matches a contract the
game knows but cannot offer here (this hall's board, no clerk) takes nothing and gets the line main already has for that; an item that
matches a standing contract takes that one; an item that matches no known contract goes the way main takes it, byte for byte (table 4).
Run: python tools/sim/named_contract_f924_test.py        (RECORD=1 prints table 4 as literal data, to be run on a copy of main)"""
import os
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 924)
simlib.install(stub)
from engine import clock, quests
from llm.contracts import ActionIntent
from ui import console

bad = []
RECORD = bool(os.environ.get("RECORD"))


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    if not ok:
        bad.append(name)


lines = []
console.put("note", lambda m: lines.append(str(m)))
console.put("panel", lambda name, data: True)
simlib.quiet_console(("narrate", "say", "ledger"))

CLERK_LINE = "You take contracts from the board, and the clerk has to be here to record them."
MEMBERS_LINE_START = "Only guild members can take contracts."
OGRES = {"id": "q924a", "kind": "hunt", "title": "Hunt 4 ogres in the red badlands", "letter": "F", "guild": False, "count": 4,
         "progress": 0, "coins": 100, "xp": 10, "reason": ""}
WOLVES = {"id": "q924b", "kind": "hunt", "title": "Hunt 8 wolves near the tannery", "letter": "F", "guild": False, "count": 8,
          "progress": 0, "coins": 100, "xp": 10, "reason": ""}
COUNTER = [0]


def post(ws, gid, *titles):
    """The hall's stored board is exactly these postings, fresh today."""
    state = ws.store.load_place(gid)
    state.board = [quests._quest("hunt", "F", t, ws.minutes, creature=t.split()[-1].rstrip("s"), count=3) for t in titles]
    state.board_day = clock.day(ws.minutes)
    ws.store.save_place(state)
    return [q["id"] for q in state.board]


def fresh(hall=0, member=True, titles=("Hunt three boars",), b_name=None, real=False):
    COUNTER[0] += 1
    g = simlib.campaign(f"named_contract_f924_{COUNTER[0]}", cls="warrior", seed=924)
    ws = g.scene
    gid = [p.id for p in ws.world.places.values() if p.type == "guild"][hall]
    ws.enter(gid)
    ws.player.guild_rank = "F" if member else ""
    people = [n for n in ws.present if n.role != "guild_clerk"]
    a, b = people[0], people[1]
    if b_name:
        b.name = b_name
    ws.present = [a, b]                                    # no clerk: the board is not offered
    ids = [q["id"] for q in ws.ensure_board()] if real else post(ws, gid, *titles)      # real: the game's own board, every kind
    ws.store.save_player(ws.player)
    return g, ws, a, b, gid, ids


def stand(ws, npc, posting, who=None):
    simlib.offer(ws.store, npc.id, "request", dict(posting, issuer=npc.id, issuer_name=npc.name), who=who or ws.acting)


def held(ws):
    return sorted(q["id"] for q in ws.player.quests)


def standing(ws, npc, who=None):
    return simlib.offered(ws.store, npc.id, "request", who=who or ws.acting) is not None


def run(ws, item, text="", target=""):
    lines.clear()
    ws.on_accept_quest(ActionIntent(kind="accept_quest", item=item, target=target), text)
    return list(lines)


# ---- (4) PINNED AS MAIN: items that name no contract go the way main takes them
ITEMS = ["", "it", "yes", "sure", "okay", "help", "the request", "your request", "the quest", "your trouble", "count me in", "the job",
         "I will help", "the old contract", "zorblax frumious", "2"]
KIND_ITEMS = ["bring them", "the delivery", "the gathering", "the hunt", "deliver it", "gather some"]      # a posting's kind verb alone
SECOND_NAME = {"I will help": "Will Barrow", "the old contract": "Old Tom"}
RUTH = {"id": "req_ruth", "kind": "hunt", "title": "Hunt a wolf", "letter": "F", "guild": False, "count": 1, "progress": 0, "coins": 50,
        "xp": 5, "reason": ""}
TAM = {"id": "req_tam", "kind": "materials", "title": "Bring 4 iron ore", "letter": "F", "guild": False, "count": 4, "progress": 0,
       "coins": 50, "xp": 5, "reason": ""}


def row(item, many, target, real):
    """real: the hall's board is a real posted one (ensure_board, every kind of posting); else the single posting 'Hunt three boars'."""
    g, ws, a, b, gid, ids = fresh(titles=("Hunt three boars",), b_name=SECOND_NAME.get(item, "Bram Hollin"), real=real)
    stand(ws, a, RUTH if real else OGRES)
    if many:
        stand(ws, b, TAM if real else WOLVES)
    text = "take number 2" if item == "2" else (item or "yes")
    who = (b if many else a).id if target else ""            # the second requester when there is one: a target is not requests[0]
    out = run(ws, item, text, target=who)
    day = ws.store.load_place(gid).board_day
    return (tuple(held(ws)), standing(ws, a), standing(ws, b) if many else None, tuple(out), day)


keys = [(i, m, t, r) for r in (False, True) for i in ITEMS + (KIND_ITEMS if r else []) for m in (False, True) for t in (False, True)]
if RECORD:
    print("MAIN = {")
    for k in keys:
        print(f"    {k!r}: {row(*k)!r},")
    print("}")
    sys.exit(0)

# ---- (1) the audit's case: a posting on this hall's board, no clerk, another person's request standing
g, ws, a, b, gid, ids = fresh()
stand(ws, a, WOLVES)
out = run(ws, "Hunt three boars")
check("(1) a posting named from the hall's board, no clerk: no request taken", held(ws) == [], held(ws))
check("(1) ...the request still stands and is still offered", standing(ws, a) and ws.request_of(a) is not None)
check("(1) ...the posting is untouched", [q["id"] for q in ws.store.load_place(gid).board] == ids)
check("(1) ...refused with the clerk line", out == [CLERK_LINE], out)

# ---- (2) a second case of the class: another hall, a non-member, another posting, two standing requests
g, ws, a, b, gid, ids = fresh(hall=3, member=False, titles=("Hunt five ravens",))
stand(ws, a, OGRES)
stand(ws, b, WOLVES)
out = run(ws, "Hunt five ravens", "I take the raven contract")
check("(2) another hall, a non-member, two requests: nothing taken", held(ws) == [], held(ws))
check("(2) ...both requests still stand", standing(ws, a) and standing(ws, b))
check("(2) ...the guild members line", len(out) == 1 and out[0].startswith(MEMBERS_LINE_START), out)

# ---- (3) the item names a standing request by its title while another stands first
g, ws, a, b, gid, ids = fresh()
stand(ws, a, OGRES)
stand(ws, b, WOLVES)
run(ws, "Hunt 8 wolves near the tannery")
check("(3) a named standing request is the one taken, the first stands", held(ws) == ["q924b"] and standing(ws, a) and not standing(ws, b),
      (held(ws), standing(ws, a), standing(ws, b)))

# ---- (3b) the tie rule: the board's posting wins only when it matches strictly better than a standing request
g, ws, a, b, gid, ids = fresh(titles=("Hunt 8 wolves in the Greywood",))
stand(ws, a, WOLVES)
out = run(ws, "Hunt 8 wolves in the Greywood")
check("(3b) the board's posting names better than the standing request: refused, the request stands",
      held(ws) == [] and standing(ws, a) and out == [CLERK_LINE], (held(ws), out))
g, ws, a, b, gid, ids = fresh(titles=("Hunt 8 wolves in the Greywood",))
stand(ws, a, WOLVES)
run(ws, "Hunt 8 wolves near the tannery")
check("(3b) a standing request that matches better wins over the board's posting", held(ws) == ["q924b"], held(ws))
g, ws, a, b, gid, ids = fresh(titles=("Hunt 8 wolves near the tannery",))
stand(ws, a, WOLVES)
run(ws, "Hunt 8 wolves near the tannery")
check("(3b) an equal match goes to the standing request", held(ws) == ["q924b"], held(ws))

# ---- (4) the table, against what main did (recorded)
# recorded from main 2b8fc042 by running this table (RECORD=1) on a plain file copy of main
MAIN = {
    ('', False, False, False): (('q924a',), False, None, (), 1),
    ('', False, True, False): (('q924a',), False, None, (), 1),
    ('', True, False, False): (('q924a',), False, True, (), 1),
    ('', True, True, False): (('q924b',), True, False, (), 1),
    ('it', False, False, False): (('q924a',), False, None, (), 1),
    ('it', False, True, False): (('q924a',), False, None, (), 1),
    ('it', True, False, False): (('q924a',), False, True, (), 1),
    ('it', True, True, False): (('q924b',), True, False, (), 1),
    ('yes', False, False, False): (('q924a',), False, None, (), 1),
    ('yes', False, True, False): (('q924a',), False, None, (), 1),
    ('yes', True, False, False): (('q924a',), False, True, (), 1),
    ('yes', True, True, False): (('q924b',), True, False, (), 1),
    ('sure', False, False, False): (('q924a',), False, None, (), 1),
    ('sure', False, True, False): (('q924a',), False, None, (), 1),
    ('sure', True, False, False): (('q924a',), False, True, (), 1),
    ('sure', True, True, False): (('q924b',), True, False, (), 1),
    ('okay', False, False, False): (('q924a',), False, None, (), 1),
    ('okay', False, True, False): (('q924a',), False, None, (), 1),
    ('okay', True, False, False): (('q924a',), False, True, (), 1),
    ('okay', True, True, False): (('q924b',), True, False, (), 1),
    ('help', False, False, False): (('q924a',), False, None, (), 1),
    ('help', False, True, False): (('q924a',), False, None, (), 1),
    ('help', True, False, False): (('q924a',), False, True, (), 1),
    ('help', True, True, False): (('q924b',), True, False, (), 1),
    ('the request', False, False, False): (('q924a',), False, None, (), 1),
    ('the request', False, True, False): (('q924a',), False, None, (), 1),
    ('the request', True, False, False): (('q924a',), False, True, (), 1),
    ('the request', True, True, False): (('q924b',), True, False, (), 1),
    ('your request', False, False, False): (('q924a',), False, None, (), 1),
    ('your request', False, True, False): (('q924a',), False, None, (), 1),
    ('your request', True, False, False): (('q924a',), False, True, (), 1),
    ('your request', True, True, False): (('q924b',), True, False, (), 1),
    ('the quest', False, False, False): (('q924a',), False, None, (), 1),
    ('the quest', False, True, False): (('q924a',), False, None, (), 1),
    ('the quest', True, False, False): (('q924a',), False, True, (), 1),
    ('the quest', True, True, False): (('q924b',), True, False, (), 1),
    ('your trouble', False, False, False): (('q924a',), False, None, (), 1),
    ('your trouble', False, True, False): (('q924a',), False, None, (), 1),
    ('your trouble', True, False, False): (('q924a',), False, True, (), 1),
    ('your trouble', True, True, False): (('q924b',), True, False, (), 1),
    ('count me in', False, False, False): (('q924a',), False, None, (), 1),
    ('count me in', False, True, False): (('q924a',), False, None, (), 1),
    ('count me in', True, False, False): (('q924a',), False, True, (), 1),
    ('count me in', True, True, False): (('q924b',), True, False, (), 1),
    ('the job', False, False, False): (('q924a',), False, None, (), 1),
    ('the job', False, True, False): (('q924a',), False, None, (), 1),
    ('the job', True, False, False): (('q924a',), False, True, (), 1),
    ('the job', True, True, False): (('q924b',), True, False, (), 1),
    ('I will help', False, False, False): (('q924a',), False, None, (), 1),
    ('I will help', False, True, False): (('q924a',), False, None, (), 1),
    ('I will help', True, False, False): (('q924a',), False, True, (), 1),
    ('I will help', True, True, False): (('q924b',), True, False, (), 1),
    ('the old contract', False, False, False): (('q924a',), False, None, (), 1),
    ('the old contract', False, True, False): (('q924a',), False, None, (), 1),
    ('the old contract', True, False, False): (('q924a',), False, True, (), 1),
    ('the old contract', True, True, False): (('q924b',), True, False, (), 1),
    ('zorblax frumious', False, False, False): (('q924a',), False, None, (), 1),
    ('zorblax frumious', False, True, False): (('q924a',), False, None, (), 1),
    ('zorblax frumious', True, False, False): (('q924a',), False, True, (), 1),
    ('zorblax frumious', True, True, False): (('q924b',), True, False, (), 1),
    ('2', False, False, False): (('q924a',), False, None, (), 1),
    ('2', False, True, False): (('q924a',), False, None, (), 1),
    ('2', True, False, False): (('q924b',), True, False, (), 1),
    ('2', True, True, False): (('q924b',), True, False, (), 1),
    ('', False, False, True): (('req_ruth',), False, None, (), 1),
    ('', False, True, True): (('req_ruth',), False, None, (), 1),
    ('', True, False, True): (('req_ruth',), False, True, (), 1),
    ('', True, True, True): (('req_tam',), True, False, (), 1),
    ('it', False, False, True): (('req_ruth',), False, None, (), 1),
    ('it', False, True, True): (('req_ruth',), False, None, (), 1),
    ('it', True, False, True): (('req_ruth',), False, True, (), 1),
    ('it', True, True, True): (('req_tam',), True, False, (), 1),
    ('yes', False, False, True): (('req_ruth',), False, None, (), 1),
    ('yes', False, True, True): (('req_ruth',), False, None, (), 1),
    ('yes', True, False, True): (('req_ruth',), False, True, (), 1),
    ('yes', True, True, True): (('req_tam',), True, False, (), 1),
    ('sure', False, False, True): (('req_ruth',), False, None, (), 1),
    ('sure', False, True, True): (('req_ruth',), False, None, (), 1),
    ('sure', True, False, True): (('req_ruth',), False, True, (), 1),
    ('sure', True, True, True): (('req_tam',), True, False, (), 1),
    ('okay', False, False, True): (('req_ruth',), False, None, (), 1),
    ('okay', False, True, True): (('req_ruth',), False, None, (), 1),
    ('okay', True, False, True): (('req_ruth',), False, True, (), 1),
    ('okay', True, True, True): (('req_tam',), True, False, (), 1),
    ('help', False, False, True): (('req_ruth',), False, None, (), 1),
    ('help', False, True, True): (('req_ruth',), False, None, (), 1),
    ('help', True, False, True): (('req_ruth',), False, True, (), 1),
    ('help', True, True, True): (('req_tam',), True, False, (), 1),
    ('the request', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the request', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the request', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the request', True, True, True): (('req_tam',), True, False, (), 1),
    ('your request', False, False, True): (('req_ruth',), False, None, (), 1),
    ('your request', False, True, True): (('req_ruth',), False, None, (), 1),
    ('your request', True, False, True): (('req_ruth',), False, True, (), 1),
    ('your request', True, True, True): (('req_tam',), True, False, (), 1),
    ('the quest', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the quest', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the quest', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the quest', True, True, True): (('req_tam',), True, False, (), 1),
    ('your trouble', False, False, True): (('req_ruth',), False, None, (), 1),
    ('your trouble', False, True, True): (('req_ruth',), False, None, (), 1),
    ('your trouble', True, False, True): (('req_ruth',), False, True, (), 1),
    ('your trouble', True, True, True): (('req_tam',), True, False, (), 1),
    ('count me in', False, False, True): (('req_ruth',), False, None, (), 1),
    ('count me in', False, True, True): (('req_ruth',), False, None, (), 1),
    ('count me in', True, False, True): (('req_ruth',), False, True, (), 1),
    ('count me in', True, True, True): (('req_tam',), True, False, (), 1),
    ('the job', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the job', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the job', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the job', True, True, True): (('req_tam',), True, False, (), 1),
    ('I will help', False, False, True): (('req_ruth',), False, None, (), 1),
    ('I will help', False, True, True): (('req_ruth',), False, None, (), 1),
    ('I will help', True, False, True): (('req_ruth',), False, True, (), 1),
    ('I will help', True, True, True): (('req_tam',), True, False, (), 1),
    ('the old contract', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the old contract', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the old contract', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the old contract', True, True, True): (('req_tam',), True, False, (), 1),
    ('zorblax frumious', False, False, True): (('req_ruth',), False, None, (), 1),
    ('zorblax frumious', False, True, True): (('req_ruth',), False, None, (), 1),
    ('zorblax frumious', True, False, True): (('req_ruth',), False, True, (), 1),
    ('zorblax frumious', True, True, True): (('req_tam',), True, False, (), 1),
    ('2', False, False, True): (('req_ruth',), False, None, (), 1),
    ('2', False, True, True): (('req_ruth',), False, None, (), 1),
    ('2', True, False, True): (('req_tam',), True, False, (), 1),
    ('2', True, True, True): (('req_tam',), True, False, (), 1),
    ('bring them', False, False, True): (('req_ruth',), False, None, (), 1),
    ('bring them', False, True, True): (('req_ruth',), False, None, (), 1),
    ('bring them', True, False, True): (('req_tam',), True, False, (), 1),
    ('bring them', True, True, True): (('req_tam',), True, False, (), 1),
    ('the delivery', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the delivery', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the delivery', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the delivery', True, True, True): (('req_tam',), True, False, (), 1),
    ('the gathering', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the gathering', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the gathering', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the gathering', True, True, True): (('req_tam',), True, False, (), 1),
    ('the hunt', False, False, True): (('req_ruth',), False, None, (), 1),
    ('the hunt', False, True, True): (('req_ruth',), False, None, (), 1),
    ('the hunt', True, False, True): (('req_ruth',), False, True, (), 1),
    ('the hunt', True, True, True): (('req_ruth',), False, True, (), 1),
    ('deliver it', False, False, True): (('req_ruth',), False, None, (), 1),
    ('deliver it', False, True, True): (('req_ruth',), False, None, (), 1),
    ('deliver it', True, False, True): (('req_ruth',), False, True, (), 1),
    ('deliver it', True, True, True): (('req_tam',), True, False, (), 1),
    ('gather some', False, False, True): (('req_ruth',), False, None, (), 1),
    ('gather some', False, True, True): (('req_ruth',), False, None, (), 1),
    ('gather some', True, False, True): (('req_ruth',), False, True, (), 1),
    ('gather some', True, True, True): (('req_tam',), True, False, (), 1),
}

for k in keys:
    got = row(*k)
    check(f"(4) as main: item {k[0]!r} {'several' if k[1] else 'one'} request, {'with' if k[2] else 'no'} target, {'real' if k[3] else 'single'} board",
          got == MAIN[k], (got, MAIN[k]))

# ---- (7) a stale board: the check reads it as stored and writes nothing
def stale(titles):
    g, ws, a, b, gid, ids = fresh(titles=titles)
    state = ws.store.load_place(gid)
    state.board_day = clock.day(ws.minutes) - 50
    ws.store.save_place(state)
    stand(ws, a, WOLVES)
    return ws, a, gid, state.board_day


ws, a, gid, day = stale(("Hunt three boars",))
out = run(ws, "yes")
after = ws.store.load_place(gid)
check("(7) an item that names nothing leaves a stale board and its day untouched, as main",
      after.board_day == day and [q["title"] for q in after.board] == ["Hunt three boars"] and held(ws) == ["q924b"], (after.board_day, held(ws)))
ws, a, gid, day = stale(("Hunt three boars",))
out = run(ws, "Hunt three boars")
after = ws.store.load_place(gid)
check("(7) an item that names a posting on the stale board takes nothing and leaves the board as stored",
      held(ws) == [] and standing(ws, a) and out == [CLERK_LINE] and after.board_day == day and len(after.board) == 1, (held(ws), out, after.board_day))

# ---- (8) the item names a standing request though the line adds words that match nothing: that request, not requests[0]
g, ws, a, b, gid, ids = fresh()
stand(ws, a, OGRES)
stand(ws, b, WOLVES)
run(ws, "wolves", "I'll take the wolves contract posted for the Greywood hunters.")
check("(8) a named standing request is taken though the line adds unmatched words", held(ws) == ["q924b"] and standing(ws, a), held(ws))
g, ws, a, b, gid, ids = fresh(titles=("Hunt 3 wolves in the Greywood",))
stand(ws, a, OGRES)
stand(ws, b, WOLVES)
run(ws, "wolves", "I'll take the wolves contract posted for the Greywood hunters.")
check("(8) ...and on a tie with the board's posting, the standing request wins", held(ws) == ["q924b"] and standing(ws, a), held(ws))

# ---- (9) the item names request A; the raw text also holds words of request B's title: the item decides, A is taken, B stands
g, ws, a, b, gid, ids = fresh()
stand(ws, a, OGRES)
stand(ws, b, WOLVES)
run(ws, "Hunt 4 ogres in the red badlands", "Hunt 8 wolves near the tannery, but the ogres first")
check("(9) the item names A though the text holds B's words: A is taken, B stands", held(ws) == ["q924a"] and standing(ws, b) and not standing(ws, a),
      (held(ws), standing(ws, a), standing(ws, b)))

# ---- (10) the mentor's board is hers and holds no posting yet: the no-clerk naming check writes nothing to the player
import copy
from engine import mentor
g, ws, a, b, gid, ids = fresh()
stand(ws, a, WOLVES)
mentor.set_stage(ws.player, "met")
before = copy.deepcopy(ws.player.mentor)
run(ws, "Hunt three boars")
check("(10) a no-clerk accept with the mentor's board and no posting set leaves player.mentor unchanged", ws.player.mentor == before,
      (before, ws.player.mentor))

# ---- (5) a board click with no clerk takes no request (a typed 2 is the row "2" above)
g, ws, a, b, gid, ids = fresh()
stand(ws, a, OGRES)
stand(ws, b, WOLVES)
lines.clear()
ws.board_click(f"#boardaccept {ids[0]}")
check("(5) a board click with no clerk takes no request", held(ws) == [] and standing(ws, a) and standing(ws, b), held(ws))
check("(5) ...and says the clerk line", CLERK_LINE in lines, lines[-2:])        # the board is redrawn after it

# ---- (6) a second character: the named accept takes their offer; the host's offer row still stands in the store
g, ws, a, b, gid, ids = fresh()
host = ws.acting
second = simlib.copy_for_guest(ws.player, "second")
second.quests = []
stand(ws, a, OGRES, who=host)
stand(ws, a, WOLVES, who="second")
ws.player = second                                                   # the second's line, read by their id
run(ws, "Hunt 8 wolves near the tannery")
check("(6) the second character's named accept takes the second's offer", ws.acting == "second" and [q["id"] for q in second.quests] == ["q924b"],
      [q["id"] for q in second.quests])
check("(6) ...their offer is closed and the host's offer row still stands in the store",
      not standing(ws, a, "second") and standing(ws, a, host))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
