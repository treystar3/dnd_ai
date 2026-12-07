"""(c152) Travel prose uses the clock interval the acting traveler actually walked."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import clock, roads


class Reader(simlib.Stub):
    def __init__(self):
        super().__init__("warrior", 152)
        self.pages = []
        self.road_pages = []
        self.requests = []

    def a_Narration(self, u, k):
        self.requests.append(("arrival", k["messages"][1]["content"], u))
        return {"text": self.pages.pop(0) if self.pages else "Wagon wheels rattle on the stones."}

    def a_RoadEvent(self, u, k):
        first = k["messages"][1]["content"]
        self.requests.append(("stop", first, u))
        answer = super().a_RoadEvent(first, k)
        if self.road_pages:
            answer["journey"], answer["scene"] = self.road_pages.pop(0)
        return answer


reader = Reader()
simlib.install(reader)
failed = []
packets = []


def check(name, passes, details=None):
    print(("PASS " if passes else "FAIL ") + name, file=sys.__stdout__)
    if not passes:
        print(details, file=sys.__stdout__)
        failed.append(name)


def arrive(tag, mode, pages, start=849):
    roads.R.update(journey_clock=mode, chance_per_leg=0)
    game = simlib.campaign("journey_clock_" + tag + "_c152_test", seed=152, minutes=start, location="parth")
    ws = game.scene
    ws.enter("parth")
    shown = simlib.quiet_console()
    ws.maybe_encounter = lambda *a, **k: None
    reader.requests.clear()
    reader.pages = list(pages)
    reader.plan = [{"kind": "move", "destination": "greyhollow"}]
    words = "I set out for Greyhollow."
    ws.play(words)
    actual = [(k, t) for k, t in shown if k == "narrate"]
    asked = [r for r in reader.requests if "player arrives at Greyhollow" in r[1]]
    result = (ws.player_of(ws.acting).location, ws.minutes, actual, asked)
    packets.append((tag, words, [t for k, t in actual], start, ws.minutes, asked))
    game.close()
    return result


bad = "By midday, the trees stand close against the road."
good = "The last stars fade behind you. Pale light glints on the cart tracks as the road bends into town."
check("the live comparison ships off", roads.R.get("journey_clock") == "off")
result = arrive("baseline", "off", [bad, good])
check("control retains the existing writer and a single draft", len(result[3]) == 1 and ("narrate", bad) in result[2])
result = arrive("count", "count", [bad, good])
check("counting preserves the shown passage and supplies both ends of the trip",
      len(result[3]) == 1 and ("narrate", bad) in result[2] and "10:09 PM" in result[3][0][1]
      and clock.clock_time(result[1]) in result[3][0][1] and "before dawn" in result[3][0][1], result[:2])
result = arrive("repair", "retry", [bad, good])
check("the typed walk arrives exactly as in control and a contradictory first try is rewritten once",
      result[0] == "greyhollow" and result[1] == packets[0][4] and len(result[3]) == 2
      and ("narrate", good) in result[2] and ("narrate", bad) not in result[2], result[:3])
result = arrive("second", "retry", [bad, bad])
check("two mistaken drafts keep the second under the ordinary prose policy", len(result[3]) == 2 and ("narrate", bad) in result[2])
result = arrive("crossing", "retry", [bad, good], start=80)
check("the very same midday sentence is allowed when that part of the day occurred",
      len(result[3]) == 1 and ("narrate", bad) in result[2])

from engine.journey_clock import Span

night = Span(849, 1599)
check("the clock supplies exactly the overnight phases with midnight folded into deep night",
      [name for _, name in night.periods()] == ["night", "deep night", "before dawn", "dawn", "morning"])
check("midday belongs to the new interval at exactly 11:00",
      bool(Span(130, 179).issue(bad)) and not Span(130, 180).issue(bad))
check("noon is the specific clock hour, including on a walk already in midday",
      bool(Span(181, 239).issue("At noon, the market bell rings.")) and not Span(238, 240).issue("At noon, the bell rings."))
check("night can lead into dawn, but a later sentence cannot run the same walk backward",
      not night.issue("At midnight, owls call. Dawn breaks over the hill.") and bool(night.issue("At dawn, mist rises. At midnight, owls call.")))
check("an arrival claim belongs to the endpoint even when the road did cross the claimed phase",
      bool(night.issue("On arrival, it is night.")) and not night.issue("On arrival, it is morning."))
check("the following day's midday is valid on a trip long enough to cross it",
      not Span(849, 1990).issue("At dawn, frost rims your sleeves. By midday, the ruts have thawed."))
check("a night scene may call the hours after midnight night", not Span(1020, 1050).issue("At night, lamps hang in every arch."))
check("dialogue, plans, memories, negation and sensory detail do not move the clock", all(not night.issue(s) for s in (
    'The porter calls, “At noon, the gates close.”', "By midday tomorrow, the carts will be here.",
    "By midday, you hope to see the pass.", "You remember the midday bells.", "It is not midday yet.",
    "Night lifts. Pale light finds the cart tracks.", "A blade of light, bright as noon, rests on the window.")))

def on_road(tag, mode, kind):
    roads.R.update(journey_clock=mode, chance_per_leg=1, hostile=0, hostile_max=0, kinds={kind: 1},
                   min_trip_hours=1, leg_hours=1, max_per_trip=1)
    game = simlib.campaign("journey_clock_" + tag + "_c152_test", seed=152, minutes=80, location="parth")
    ws = game.scene
    ws.enter("parth")
    ws.maybe_encounter = lambda *a, **k: None
    return game, ws, simlib.quiet_console()


game, ws, shown = on_road("interrupt", "retry", "find")
reader.requests.clear()
reader.pages = []
first = "At dusk, the hedges close over the lane."
second = "You follow the rutted lane between the hedges."
event = "A strip of faded cloth flutters in the grass beside the road."
reader.road_pages = [(first, event), (second, event)]
word = "I set out for Greyhollow."
reader.plan = [{"kind": "move", "destination": "greyhollow"}]
ws.play(word)
stops = [r for r in reader.requests if r[0] == "stop"]
stop = ws.here_stop() or {}
check("the real road stop ends its own span, retries the journey field and commits the find once",
      stop.get("kind") == "find" and ws.minutes < 180 and len(stops) == 2 and clock.clock_time(ws.minutes) in stops[0][1]
      and clock.clock_time(80) in stops[0][1] and ("narrate", second) in shown and ("narrate", first) not in shown
      and len(ws.ground_here()) == 1, (stop.get("kind"), ws.minutes, stops))
previous = ws.minutes
road_id = ws.player_of(ws.acting).location
game.close()
game = simlib.campaign("journey_clock_interrupt_c152_test", fresh=False)
ws = game.scene
ws.restore(road_id)
roads.R["chance_per_leg"] = 0
reader.requests.clear()
shown = simlib.quiet_console()
ws.maybe_encounter = lambda *a, **k: None
ws.play(word)
after = [r for r in reader.requests if r[0] == "arrival" and "player arrives at Greyhollow" in r[1]]
check("a resumed walk after reloading departs from the stop at its actual clock",
      ws.player_of(ws.acting).location == "greyhollow" and len(after) == 1
      and f"{clock.clock_time(previous)} to" in after[0][1], (ws.player_of(ws.acting).location, ws.minutes, previous))
game.close()

game, ws, shown = on_road("passing", "retry", "sight")
reader.requests.clear()
reader.road_pages = [(second, "By nightfall, the wheel turns in the ditch."), (second, event)]
ws.play(word)
stops = [r for r in reader.requests if r[0] == "stop"]
after = [r for r in reader.requests if r[0] == "arrival" and "player arrives at Greyhollow" in r[1]]
check("a passing sight checks its scene time and the remaining travel starts where that sight was told",
      len(stops) == 2 and len(after) == 1 and ("narrate", event) in shown and ws.player_of(ws.acting).location == "greyhollow"
      and stops[0][1].split("JOURNEY CLOCK: ")[1].split(" to ")[1].split(". Light")[0]
      in after[0][1].split("JOURNEY CLOCK: ")[1].split(" to ")[0], len(stops))
game.close()

from engine import exits, pulse

game, ws, shown = on_road("barrier", "retry", "sight")
roads.R["chance_per_leg"] = 0
reader.requests.clear()
reader.pages = [bad, good]
state = pulse.empty_state(ws.minutes)
road = ws.world.road_between("parth", "greyhollow")
pulse.apply_one(ws.store, ws.world, ws.catalog, state,
                {"kind": "closed", "place": road.id, "days": 5, "text": "a bridge has washed out"},
                "normal", ws.minutes, "test", ways=True)
ws.store.save_world_state(state)
ws.play(word)
barriers = [r for r in reader.requests if r[0] == "arrival" and "the way on cannot" in r[1].lower()]
check("the barrier is timestamped at the physical stop and the real town is still unreached",
      (ws.here_stop() or {}).get("kind") == "barrier" and barriers and clock.clock_time(ws.minutes) in barriers[0][1]
      and ws.minutes - 80 < ws.world.travel_minutes("parth", "greyhollow"), (ws.minutes, len(barriers)))
game.close()

game, ws, shown = on_road("fork", "retry", "sight")
roads.R["chance_per_leg"] = 0
reader.pages = []
reader.requests.clear()
fork = next(group for group in exits.groups(ws.world, "parth") if len(group["members"]) > 1)
ws.leave_by(fork, f"I head {fork['dir']}.")
forks = [r for r in reader.requests if "the road forks" in r[1]]
check("the direction fork carries the traveled stretch to its own decision point",
      forks and clock.clock_time(80) in forks[0][1] and clock.clock_time(ws.minutes) in forks[0][1]
      and ws.minutes == 80 + fork["fork_minutes"], (len(forks), ws.minutes))
game.close()

game, ws, shown = on_road("held", "count", "sight")
roads.R["chance_per_leg"] = 0
reader.requests.clear()
reader.pages = []
ws.buffering = True
ws.travel_route("greyhollow", word)
arrived = ws.minutes
ws.advance(300)
ws.narrate("The player waits to meet the carter.", "I wait here.")
ws.buffering = False
ws.flush("I walk and then wait.")
walks = [r for r in reader.requests if "player arrives at Greyhollow" in r[1]]
waits = [r for r in reader.requests if "waits to meet the carter" in r[1]]
check("a later action in a buffered line cannot change the travel evidence or the ordinary narrator's time",
      len(walks) == 1 and waits and f"TIME: {clock.period(arrived)}" in walks[0][1]
      and f"TIME: {clock.period(ws.minutes)}" in waits[0][1] and "JOURNEY CLOCK:" not in waits[0][1],
      (len(walks), len(waits), arrived, ws.minutes))
game.close()

if failed:
    sys.exit(1)
