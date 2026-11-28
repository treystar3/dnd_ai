"""(c102) A lock or item a player failed to get stays that way through the shown passage and its rewrite."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import inventory, law, ledger, locks, turnlog

stub = simlib.Stub("warrior", 102)
simlib.install(stub)
shown = simlib.quiet_console()
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "matches"}
game = simlib.campaign("outcome_prose_c102", seed=102, location="tilted_plough", minutes=60)
ws = game.scene
place = ws.player_of(ws.acting).location
lock_name = "the iron strongbox"
site = game.store.load_place(place)
site.locks = [locks.make(lock_name, "", "valuable", [])]
game.store.save_place(site)
real_attempt = law.attempt
degree = "failure"
law.attempt = lambda *a, **kw: {**real_attempt(*a, **kw), "degree": degree}
law.notices = lambda *a, **kw: False
stub.a_ObjectVerdict = lambda u, k: {"plausible": False, "reason": "no such item"}
answers, calls = [], []
rewrites = []
record_rewrite = turnlog.rewrite


def rewrite(task, why, kept, cause=""):
    rewrites.append({"task": task, "why": why, "shown": kept, "cause": cause})
    record_rewrite(task, why, kept, cause)


turnlog.rewrite = rewrite


def narration(request, options):
    calls.append(request)
    return {"text": answers[min(len(calls) - 1, len(answers) - 1)]}


stub.a_Narration = narration


def turn(words, plan, *passages):
    calls.clear()
    rewrites.clear()
    answers[:] = passages
    stub.plan = plan
    start = len(shown)
    ws.turn(words)
    assert not ws.last_failure, ws.last_failure
    return [line for _, line in shown[start:]]


unlock = {"kind": "unlock", "item": "strongbox", "summary": "open the iron strongbox"}
look = {"kind": "look", "summary": "look inside"}
failed_draft = "The air hangs heavy. The teeth of the lock hold fast against your wire."
false_open = "The machinery groans before clicking open. Inside lies a silk purse."
page = turn("I work the strongbox lock with a wire and look inside.", [unlock, look], failed_draft, false_open)
assert len(calls) >= 2 and any("Lock: failure" in line for line in page), (len(calls), page)
assert failed_draft in page and false_open not in page, page
assert rewrites[-1]["shown"] == "draft", rewrites
assert false_open not in ws.recent_narration and not locks.is_open(game.store.load_place(place).locks[0])

false_draft = "The iron strongbox springs open, revealing a paper crown."
page = turn("I try the iron strongbox again.", [unlock], false_draft)
assert len(calls) == 2 and false_draft not in page and false_draft not in ws.recent_narration and any("Lock: failure" in line for line in page), page
from tools import turn_counts
assert turn_counts.events({"sent_back": {"rewrites": rewrites}})[-1]["ending"] == "stand_in", rewrites
corrected = "The teeth bind. You ease the wire free."
page = turn("I try the strongbox lock.", [unlock], false_draft, corrected)
assert len(calls) == 2 and lock_name in calls[1].rsplit("YOUR DRAFT", 1)[-1] and corrected in page, (page, len(calls))
assert rewrites[-1]["shown"] == "rewrite", rewrites

true_draft = "The window swings open. The iron strongbox does not open."
page = turn("I try to unlock the strongbox once more.", [unlock], true_draft)
assert true_draft in page, page
other_container = "The strongbox stays locked. The open picnic basket is beside it; inside sits a pear."
page = turn("I try the iron strongbox.", [unlock], other_container)
assert other_container in page, page

invented = "The air hangs heavy. The lock sticks. Its contents are revealed through the gap: inside lie three ruby rings."
page = turn("I work the lock and peer inside.", [unlock, look], invented, false_open)
assert invented not in page and invented not in ws.recent_narration and false_open not in page, page

site = game.store.load_place(place)
silverleaf = inventory.make_good("silverleaf")
inventory.leave_on_ground(site, silverleaf, ws.minutes)
game.store.save_place(site)
take_herb = {"kind": "pick_up", "item": "silverleaf", "summary": "pick up the silverleaf"}
page = turn("I try the strongbox and pick up the silverleaf from the floor.", [unlock, take_herb], false_draft)
assert false_draft not in page and any("silverleaf" in line.lower() for line in page), page
assert any(i.good == "silverleaf" for i in ws.player_of(ws.acting).character.inventory)

steal = {"kind": "steal", "item": "brass brooch", "summary": "take the brass brooch"}
false_take = "You pocket the brass brooch and slip away."
page = turn("I try to steal the brass brooch.", [steal], false_take)
assert any(r.get("step") == "steal" and r["kind"] == "failed" for r in ledger.last()), ledger.last()
assert false_take not in page and false_take not in ws.recent_narration, page
honest = "You pocket your wire. The brass brooch stays where it is."
page = turn("I reach for the brass brooch once more.", [steal], honest)
assert honest in page, page
for false_take in ("You cannot hear the guard as you pocket the brass brooch.", "The brass brooch is now in your pack."):
    page = turn("I try to steal the brass brooch.", [steal], false_take)
    assert false_take not in page and false_take not in ws.recent_narration, page
for honest in ("You take the brass brooch?", "You pocket the brass brooch case.", "If you take the brooch, the guard will hear you."):
    page = turn("I reach for the brass brooch.", [steal], honest)
    assert honest in page, page

for action, verb in (("give", "hand"), ("drop", "drop"), ("sell", "sell")):
    outgoing = {"kind": action, "item": "brass brooch", "summary": f"{action} the brass brooch"}
    claim = f"You {verb} the brass brooch to the guard."
    page = turn(f"I look around and {action} my brass brooch.", [look, outgoing], claim)
    assert any(r.get("step") == action and r["kind"] == "refused" for r in ledger.last()), (page, ledger.last())
    assert calls and claim not in page and claim not in ws.recent_narration and page, (calls, page)

site = game.store.load_place(place)
inventory.leave_on_ground(site, inventory.make_good("silverleaf"), ws.minutes)
game.store.save_place(site)
steal_herb = dict(steal, item="silverleaf", summary="steal silverleaf")
got = "You pocket the silverleaf."
page = turn("I try to steal silverleaf and then pick up the silverleaf on the floor.", [steal_herb, take_herb], got)
assert any(r["kind"] == "failed" for r in ledger.last()) and any(r["kind"] == "gained" for r in ledger.last()), (ledger.last(), page)
assert got in page, page

site = game.store.load_place(place)
inventory.leave_on_ground(site, inventory.make_good("torch"), ws.minutes)
game.store.save_place(site)
drop_torch = {"kind": "drop", "item": "torch", "summary": "drop a torch"}
take_torch = {"kind": "pick_up", "item": "torch", "summary": "pick up a torch"}
torch_dropped = "You drop the torch."
page = turn("I try dropping my wooden torch, pick up the torch on the floor and drop it by the door.",
            [dict(drop_torch, item="wooden torch"), take_torch, drop_torch], torch_dropped)
assert any(r.get("step") == "drop" and r["kind"] == "refused" for r in ledger.last()), (page, ledger.last())
assert torch_dropped in page and any(i.good == "torch" for i in ws.ground_here()), (page, ledger.last())

ws = game.reopen(opening=False)
assert not locks.is_open(game.store.load_place(place).locks[0])
assert not any(item.name == "brass brooch" for item in ws.player_of(ws.acting).character.inventory)
page = turn("I look at the strongbox.", [look], false_draft)
assert false_draft not in page and any("locked" in line.lower() for line in page), page
shortened = "The strongbox springs open and you pocket the brass tax seal."
page = turn("I look inside the strongbox.", [look], shortened)
assert shortened not in page and any("locked" in line.lower() for line in page), page
site = game.store.load_place(place)
other_lock = locks.make("the silver strongbox", "", "ordinary", site.locks)
other_lock["state"] = "open"
site.locks.append(other_lock)
game.store.save_place(site)
ambiguous = "The strongbox stands open."
page = turn("I look around.", [look], ambiguous)
assert ambiguous in page, page
false_contents = "Inside the iron strongbox lie three ruby rings."
page = turn("I look at the still locked strongbox.", [look], false_contents)
assert false_contents not in page and any("locked" in line.lower() for line in page), page
page = turn("I look around the room.", [look], "Someone shifts a stool.")
assert calls and all("three ruby rings" not in request for request in calls), calls
degree = "success"
opened = "The iron strongbox springs open."
page = turn("I give the lock one more turn.", [unlock], opened)
assert locks.is_open(game.store.load_place(place).locks[0]) and opened in page, page
character = ws.player_of(ws.acting).character
character.inventory[:] = [inventory.make_good("trail_ration", 10) for _ in range(ws.pack_slots())]
game.store.save_player(ws.player_of(ws.acting))
false_pack = "You pocket the torch."
page = turn("I pick up the torch.", [take_torch], false_pack)
assert any(r["kind"] == "left" for r in ledger.last()) and false_pack not in page and any("No room" in line for line in page), page
assert any(i.good == "torch" for i in ws.ground_here()) and not any(i.good == "torch" for i in character.inventory)
game.close()
print("PASS c102 the lock and failed transfer agree with the shown passage")
