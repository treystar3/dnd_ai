"""A worker can start the employer's offered task in ordinary words on the terms that actually stand."""
import sys
sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from llm.contracts import ActionIntent
from scenes import work_barter


class Reader(simlib.Stub):
    def a_BarterWorkDecision(self, request, kwargs):
        return {"willing": True}

    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The visitor discusses work."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "Read the visitor's action."}


reader = Reader("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
failures = []


def check(name, condition):
    print(("PASS " if condition else "FAIL ") + name, file=sys.__stdout__)
    if not condition:
        failures.append(name)


def start(name):
    game = simlib.campaign("work_consent_" + name + "_c147_test", seed=8, location="tilted_plough")
    ws = game.scene
    ws.enter("tilted_plough")
    keeper = next(n for n in ws.present if n.role == "innkeeper")
    cook = next(n for n in ws.present if n.role == "cook")
    for npc in (keeper, cook):
        regard.meet(npc, ws.acting, ws.minutes)
        ws.store.save_npc(npc)
    simlib.quiet_console()
    return game, ws, keeper, cook


def play(ws, guessed, line, *steps):
    reader.plan = [{"kind": kind, "target": guessed.id, "summary": line} for kind in steps]
    ws.play(line)


def open_job(ws, npc):
    return obligations.current(ws.store, "work", npc.id, ws.acting)


def jars(ws):
    return sum(i.quantity for i in ws.store.load_player(ws.acting).character.inventory if i.good == "wine")


game, ws, keeper, cook = start("standing")
play(ws, keeper, "Could I earn a jar of wine by polishing the benches?", "talk")
minute, before = ws.minutes, jars(ws)
play(ws, cook, "I start polishing the benches.", "work")
check("starting the offered task earns its real reward from the right employer",
      jars(ws) == before + 1 and ws.minutes == minute + 75 and not open_job(ws, keeper))
game.close()

game, ws, keeper, cook = start("accept_and_start")
play(ws, keeper, "Could I earn a jar of wine by polishing the benches after closing?", "talk")
minute, before = ws.minutes, jars(ws)
for question in ("I do the work?", "I finish the job?!", "I accept your offer and start polishing the benches now?"):
    play(ws, keeper, question, "talk")
    check("a question about acting cannot authorize labor: " + question,
          bool(open_job(ws, keeper)) and jars(ws) == before and ws.minutes - minute < 75)
line = "I accept your offer and start polishing the benches now."
steps = [ActionIntent(kind="work"), ActionIntent(kind="talk", target=keeper.id, speech="I accept your offer")]
prepared = work_barter.prepare(ws, ws.acting, line, steps)
check("a second assent clause from the reading is consumed by the same accepted job",
      len(prepared) == 1 and getattr(prepared[0], "_work_bargain", None) is not None)
game.close()

game, ws, keeper, cook = start("shared_task")
play(ws, keeper, "Could I earn a jar of wine by polishing the benches after closing?", "talk")
obligations.open_(ws.store, "work", cook.id, ws.acting, "polish the benches", ws.minutes,
                  {"task": "polish the benches", "pay": 20, "minutes": 60})
minute = ws.minutes
play(ws, cook, "I polish the benches.", "work")
check("identical tasks from two employers need a choice even when one has countered on time",
      ws.minutes == minute and open_job(ws, cook) and open_job(ws, keeper))
game.close()

game, ws, keeper, cook = start("conditions")
minute = ws.minutes
play(ws, keeper, "Could I earn a jar of wine by polishing the benches provided my brother gets a meal too?", "talk")
check("a condition on the reward cannot become an offer about a different start time",
      not open_job(ws, keeper) and ws.minutes == minute and jars(ws) == 0)
play(ws, keeper, "Could I earn a jar of wine by polishing the benches after closing?", "talk")
pending = open_job(ws, keeper)
play(ws, cook, "I start polishing the benches after closing.", "work")
check("repeating the proposed later start preserves the counter and spends no work time",
      pending and open_job(ws, keeper) and open_job(ws, keeper).ref == pending.ref and ws.minutes == minute and jars(ws) == 0)
play(ws, cook, "I start polishing the benches.", "work")
check("an explicit present start takes the counter without a special acceptance phrase",
      jars(ws) == 1 and ws.minutes == minute + 75 and not open_job(ws, keeper))
game.close()

game, ws, keeper, cook = start("two_employers")
play(ws, keeper, "Could I earn a jar of wine by polishing the benches?", "talk")
obligations.open_(ws.store, "work", cook.id, ws.acting, "carry the plates", ws.minutes,
                  {"task": "carry the plates", "pay": 20, "minutes": 60})
ws.partner = cook
minute = ws.minutes
play(ws, cook, "I polish the benches for the innkeeper.", "work")
check("a task and named employer select one offer despite another job and an incorrect model target",
      jars(ws) == 1 and ws.minutes == minute + 75 and not open_job(ws, keeper) and open_job(ws, cook))
game.close()

game, ws, keeper, cook = start("workers")
primary_id = ws.acting
primary = ws.player_of(primary_id)
second = simlib.stood_beside(ws, "second_worker")
del ws.player_of
ws.store.save_player(second, second.character.id)
obligations.open_(ws.store, "work", keeper.id, primary_id, "wash the pans", ws.minutes,
                  {"task": "wash the pans", "pay": 20, "minutes": 60})
line = "I accept the job."
first_read = work_barter.prepare(ws, primary_id, line, [ActionIntent(kind="work")])[0]
ws.player = second
regard.meet(keeper, ws.acting, ws.minutes)
ws.store.save_npc(keeper)
obligations.open_(ws.store, "work", keeper.id, ws.acting, "sort the spoons", ws.minutes,
                  {"task": "sort the spoons", "pay": 10, "minutes": 30})
minute, balance = ws.minutes, second.character.coins
work_barter.handle(ws, ws.acting, first_read._work_bargain, line)
check("one worker's prepared assent cannot take a second worker's job",
      open_job(ws, keeper) and ws.minutes == minute and ws.store.load_player(ws.acting).character.coins == balance)
play(ws, cook, "I start sorting the spoons.", "work")
check("working pays the second worker's agreed wage only",
      not open_job(ws, keeper) and obligations.current(ws.store, "work", keeper.id, primary_id)
      and ws.store.load_player(ws.acting).character.coins == balance + 10
      and ws.store.load_player(primary_id).character.coins == primary.character.coins and ws.minutes == minute + 30)
game.close()

game, ws, keeper, cook = start("no_job")
private = []
ws.on_other = lambda intent, text: private.append(text)
minute = ws.minutes
play(ws, cook, "I stitch a patch onto my own coat.", "work")
check("a personal chore never becomes a donated work shift in the absence of a job",
      private and ws.minutes - minute < 60)
game.close()

game, ws, keeper, cook = start("replacement")
obligations.open_(ws.store, "work", keeper.id, ws.acting, "repair the handles", ws.minutes,
                  {"task": "repair the handles", "pay": 20, "minutes": 60})
line = "I accept the work."
step = work_barter.prepare(ws, ws.acting, line, [ActionIntent(kind="work")])[0]
obligations.close(ws.store, open_job(ws, keeper), "withdrawn", "other_work", ws.minutes, remember=False)
replacement = obligations.open_(ws.store, "work", keeper.id, ws.acting, "oil the hinges", ws.minutes,
                                {"task": "oil the hinges", "pay": 10, "minutes": 30})
minute = ws.minutes
work_barter.handle(ws, ws.acting, step._work_bargain, line)
check("an acceptance prepared against a replaced offer cannot perform the replacement",
      open_job(ws, keeper) and open_job(ws, keeper).ref == replacement.ref and ws.minutes == minute)
game.close()

game, ws, keeper, cook = start("finished_claim")
play(ws, keeper, "Could I earn a jar of wine by sorting the corks?", "talk")
minute = ws.minutes
play(ws, cook, "I sort the corks for the innkeeper. When I finish I ask for a room.", "work", "talk")
check("an incompatible claim cannot start the job or deliver a different service",
      ws.minutes == minute and open_job(ws, keeper) and not ws.store.load_player(ws.acting).room)
play(ws, cook, "I sort the corks for the innkeeper. When I finish I ask for the jar we agreed on.", "work", "talk")
check("carrying out an unchanged agreement and asking for its reward is one job",
      not open_job(ws, keeper) and ws.minutes == minute + 75 and jars(ws) == 1)
game.close()

game, ws, keeper, cook = start("legacy")
pending = {"task": "sorting the corks", "pay": 0, "minutes": 75, "reward": "wine", "reward_name": "a jar of wine",
           "place": keeper.location, "counter": True, "condition": "provided my brother gets a meal", "shift_end": ws.minutes + 120}
obligations.open_(ws.store, "work", keeper.id, ws.acting, pending["task"], ws.minutes, pending)
minute = ws.minutes
play(ws, keeper, "I accept the work now.", "work")
check("a counter from an older save with uncompensated extra conditions cannot settle",
      ws.minutes == minute and not open_job(ws, keeper) and jars(ws) == 0)
game.close()
sys.exit(bool(failures))
