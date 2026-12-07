"""The complete player input authorizes one exchange of real work for a real shop reward."""
import sys
sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, operation, regard, situation_parts


class Reader(simlib.Stub):
    willing = True
    outside = []

    def a_BarterWorkDecision(self, request, kwargs):
        self.outside.append(operation.current() is None)
        return {"willing": self.willing}

    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The customer asks for the work or its reward."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The steps match."}


reader = Reader("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
failed = []


def check(label, yes):
    print(("PASS " if yes else "FAIL ") + label, file=sys.__stdout__)
    if not yes:
        failed.append(label)


def start(case, fresh=True):
    game = simlib.campaign("work_barter_" + case + "_c130_test", seed=8, minutes=600, location="tilted_plough", fresh=fresh)
    ws = game.scene
    ws.enter("tilted_plough")
    npc = next(n for n in ws.present if n.role == "innkeeper")
    regard.meet(npc, ws.acting, ws.minutes)
    ws.store.save_npc(npc)
    simlib.quiet_console()
    return game, ws, npc


def play(ws, npc, text, *kinds):
    reader.plan = [{"kind": kind, "target": npc.id, "summary": text} for kind in kinds]
    ws.play(text)


def wallet(ws):
    c = ws.store.load_player().character
    return c.coins, sum(it.quantity for it in c.inventory if it.good == "wine")


def current(ws, npc):
    return obligations.current(ws.store, "work", npc.id, ws.acting)


game, ws, npc = start("conditional")
before = wallet(ws)
start_time = ws.minutes
play(ws, npc, "Could I earn another jar by washing the mugs when everyone goes home?", "talk")
job = current(ws, npc)
check("a counteroffer is a saved term from this employer, without labor or payout",
      bool(job and job.data["terms"].get("reward") and wallet(ws) == before and ws.minutes - start_time < 15))
play(ws, npc, "I wash the mugs for the matron. When I finish I ask for the jar of wine we talked about.", "work", "talk")
check("changing the player's proposed time requires assent before spending their hour",
      wallet(ws) == before and ws.minutes - start_time < 15)
game.close()
game, ws, npc = start("conditional", fresh=False)
before_time = ws.minutes
play(ws, npc, "I accept the work now.", "talk")
check("the changed terms can be taken after reopen; one jar paid for the work without using the purse",
      wallet(ws) == (before[0], before[1] + 1) and ws.minutes - before_time >= 15 and current(ws, npc) is None)
rows = [e for e in ws.store.find_entities(kind="offer", state="taken") if e.data.get("family") == "work"]
check("the job has one terminal receipt", len(rows) == 1)
before_time = ws.minutes
play(ws, npc, "I accept the work now.", "work")
check("a repeated acceptance costs no labor and pays nothing twice",
      wallet(ws) == (before[0], before[1] + 1) and ws.minutes - before_time < 15)
game.close()

game, ws, npc = start("natural")
before = wallet(ws)
play(ws, npc, "Could I earn a jar of wine by washing the mugs when the customers leave?", "talk")
play(ws, npc, "I'll wash the mugs now for the jar.", "talk")
check("stating the actual task, present time and reward accepts the employer's counter",
      wallet(ws) == (before[0], before[1] + 1) and current(ws, npc) is None)
game.close()

game, ws, npc = start("decline")
before = wallet(ws)
play(ws, npc, "Could I earn a jar of wine by washing the mugs?", "talk")
play(ws, npc, "I turn down the work.", "talk")
play(ws, npc, "I accept the work.", "work")
check("turning down the job releases the offer and a later acceptance cannot settle it",
      wallet(ws) == before and current(ws, npc) is None)
game.close()

game, ws, npc = start("competing_wages")
cook = next(n for n in ws.present if n.role == "cook")
regard.meet(cook, ws.acting, ws.minutes)
ws.store.save_npc(cook)
obligations.open_(ws.store, "work", cook.id, ws.acting, "carry the plates", ws.minutes,
                  {"task": "carry the plates", "pay": 20, "minutes": 60})
play(ws, npc, "Could I earn a jar of wine by cleaning the counter?", "talk")
before, start_time = wallet(ws), ws.minutes
play(ws, cook, "I accept the work.", "work")
check("bare acceptance between a cash job and work for goods cannot choose either",
      wallet(ws) == before and ws.minutes == start_time and current(ws, npc) and current(ws, cook))
play(ws, npc, "I accept the work from the cook.", "work")
check("the explicitly named cook pays the cash job even when the reading guessed the innkeeper",
      wallet(ws) == (before[0] + 20, before[1]) and current(ws, npc) and not current(ws, cook))
play(ws, cook, "I accept the work from the innkeeper.", "talk")
check("the innkeeper's unspent offer can be accepted separately",
      wallet(ws) == (before[0] + 20, before[1] + 1) and not current(ws, npc))
game.close()

game, ws, npc = start("conditional_pay")
start_time = ws.minutes
play(ws, npc, "I will help unload the casks for a room only if it has a window.", "work")
check("conditional compensation cannot silently become an unpaid hour", ws.minutes == start_time and not ws.store.load_player().room)
play(ws, npc, "Could I earn a jar of wine by cleaning the counter?", "talk")
play(ws, npc, "I am not offering to volunteer for free.", "work")
check("negating unpaid help cannot volunteer the character", ws.minutes == start_time and current(ws, npc))
game.close()

game, ws, npc = start("cash_terms")
before = wallet(ws)
obligations.open_(ws.store, "work", npc.id, ws.acting, "mend the shutters", ws.minutes,
                  {"task": "mend the shutters", "pay": 20, "minutes": 60})
play(ws, npc, "I’ll mend the shutters in exchange for twenty copper.", "work")
check("restating an existing job's exact cash terms takes only that job",
      wallet(ws) == (before[0] + 20, before[1]) and current(ws, npc) is None)
game.close()

game, ws, npc = start("beneficiary")
cook = next(n for n in ws.present if n.role == "cook")
ws.partner = npc
play(ws, cook, "Could I earn a hot meal by bringing the cook clean spoons?", "talk")
check("a person helped by the task cannot replace the employer being addressed",
      bool(current(ws, npc)) and current(ws, cook) is None)
other = ws.on_other
private_tasks = []
def private(intent, text):
    private_tasks.append(text)
    return other(intent, text)
ws.on_other = private
play(ws, npc, "I mend my own boots while the inn is quiet.", "work")
check("a personal task uses the improvisation handler and keeps the job open",
      bool(private_tasks) and current(ws, npc))
for line in ("I stitch a patch onto my jacket.", "I rub oil into my boots.", "I help the porters lift their trunk."):
    count = len(private_tasks)
    play(ws, npc, line, "work")
    check(line + " reaches independent adjudication while the employer waits",
          len(private_tasks) > count and current(ws, npc))
from scenes import work_barter
from llm.contracts import ActionIntent
talk = ActionIntent(kind="talk", target=npc.id, speech="Where is the guild?")
plan = work_barter.prepare(ws, ws.acting, "I clean my coat. Then I ask where the guild is.",
                           [ActionIntent(kind="work", summary="clean the coat"), talk])
check("a separate question survives personal work alongside a standing job", [step.kind for step in plan] == ["other", "talk"]
      and plan[1] is talk)
obligations.open_(ws.store, "work", cook.id, ws.acting, "carry the plates", ws.minutes,
                  {"task": "carry the plates", "pay": 20, "minutes": 60})
before = wallet(ws)
play(ws, npc, "I accept the cook's job.", "talk")
check("the named employer in a possessive acceptance overrides the partner",
      wallet(ws) == (before[0] + 20, before[1]) and current(ws, npc) and not current(ws, cook))
game.close()

game, ws, npc = start("held_stock")
situation_parts.give_stock(ws.store, npc, "bandage", 1, "bandage_barter", ws.minutes)
play(ws, npc, "Could I earn a bandage by scrubbing the floors?", "talk")
ws.pack_slots = lambda: 0
play(ws, npc, "I accept the work now.", "work")
ground = [i for i in ws.ground_here() if i.good == "bandage"]
check("a finite seller reward leaves their stock and has real ground custody when the worker's pack is full",
      not situation_parts.held(ws.store, npc.id, "bandage") and len(ground) == 1 and current(ws, npc) is None)
game.close()

game, ws, npc = start("missing_stock")
situation_parts.give_stock(ws.store, npc, "bandage", 1, "bandage_barter", ws.minutes)
play(ws, npc, "Could I earn a bandage by scrubbing the floors?", "talk")
situation_parts.take_stock(ws.store, npc.id, "bandage", 1, ws.minutes)
start_time = ws.minutes
play(ws, npc, "I accept the work.", "work")
check("stock lost after the offer cannot cost work time or create an item",
      ws.minutes == start_time and not any(i.good == "bandage" for i in ws.store.load_player().character.inventory)
      and current(ws, npc) is None)
game.close()

game, ws, npc = start("guard_cash")
before = wallet(ws)
obligations.open_(ws.store, "work", npc.id, ws.acting, "mend the shutters", ws.minutes,
                  {"task": "mend the shutters", "pay": 20, "minutes": 60})
play(ws, npc, "I volunteer to dry the dishes for free.", "work")
check("volunteering while an unrelated wage job stands neither takes its pay nor spends its offer",
      wallet(ws) == before and current(ws, npc))
privately = ws.on_other
private_tasks = []
def private_mending(intent, text):
    private_tasks.append(text)
    return privately(intent, text)
ws.on_other = private_mending
play(ws, npc, "I repair my own boots.", "work")
check("the presence of a cash job does not turn a personal repair into paid employment",
      bool(private_tasks) and wallet(ws) == before and current(ws, npc))
play(ws, npc, "I mend the shutters for twenty copper.", "work")
check("carrying out the actual task for its actual wage works in ordinary wording",
      wallet(ws) == (before[0] + 20, before[1]) and not current(ws, npc))
game.close()

for label, phrase, kinds in (
        ("mugs", "I accept your offer and start washing the mugs now.", ("talk", "work")),
        ("counter", "I agree to the job and begin cleaning the counter now.", ("other",))):
    game, ws, npc = start("joined_" + label)
    before = wallet(ws)
    task = "washing the mugs" if label == "mugs" else "cleaning the counter"
    play(ws, npc, f"Could I earn a jar of wine by {task} after closing?", "talk")
    minute = ws.minutes
    play(ws, npc, phrase, *kinds)
    check("assent followed by starting the actual job completes it once: " + label,
          current(ws, npc) is None and wallet(ws) == (before[0], before[1] + 1)
          and ws.minutes - minute == 75)
    game.close()

game, ws, npc = start("service")
coins, wine = wallet(ws)
play(ws, npc, "Could I earn a room for the night by sweeping the floor?", "talk")
check("a service the keeper actually offers can be remuneration without reserving a room at proposal",
      bool(current(ws, npc)) and not ws.store.load_player().room)
play(ws, npc, "I sweep the floor.", "work")
check("room service is delivered by the real room mechanic without coin",
      ws.store.load_player().room == "tilted_plough" and ws.store.load_player().room_until > ws.minutes and wallet(ws) == (coins, wine))
game.close()

game, ws, npc = start("unagreed")
before, start_time = wallet(ws), ws.minutes
reader.willing = False
play(ws, npc, "Could I earn a jar of wine by cleaning the counter?", "talk")
check("the employer can decline", current(ws, npc) is None)
calls = reader.calls.get("BarterWorkDecision", 0)
reader.willing = True
play(ws, npc, "Could I earn a jar of wine by cleaning the counter?", "talk")
check("the same employer remembers the refusal on unchanged terms",
      current(ws, npc) is None and reader.calls.get("BarterWorkDecision", 0) == calls)
play(ws, npc, "I clean the counter. When I finish I ask for the jar of wine we talked about.", "work", "talk")
check("without the employer's agreement a request for payment cannot run as an unpaid shift",
      ws.minutes - start_time < 15 and wallet(ws) == before)
reader.willing = True
play(ws, npc, "I volunteer to help for free.", "work")
check("explicit voluntary help still takes time without payment", ws.minutes - start_time >= 60 and wallet(ws) == before)
check("every employer decision called the model outside the action transaction", reader.outside and all(reader.outside))
game.close()
sys.exit(bool(failed))
