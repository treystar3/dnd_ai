"""(f353) Two things the five-hour run showed about the pulse: the re-telling call failed every time (the model left the stage list out), so
its lists are required and the request ends with the exact shape to fill; and the event budget counted the engine's own situations, which
cost no call, so a long absence started at most two things in the whole world. (f354) The engine's own roll keeps a situation or two
within reach of the player. (f355) The world log is saved, the player's meetings with it are marked, and tools/world_report.py reads it."""
import random, re, shutil, sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
import config
import os, tempfile
SCRATCH = tempfile.mkdtemp(prefix="pulse_budget_")                    # (f932) a folder of this run's own: two suites never share the log
LOGP = os.path.join(SCRATCH, "pulse_test.jsonl")
config.PULSE_LOG_PATH = LOGP
from engine import pulse, pulselog, threads
from llm.contracts import ThreadTelling
from npc.life import populate_place
from npc.traits import load_traits
from pydantic import ValidationError
from storage.campaign import CampaignStore
from world.loader import load_world
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

def telling(payload, stages=1, clues=1):
    try:
        ThreadTelling.model_validate(payload, context={"stages": stages, "clues": clues, "known": frozenset()}); return ""
    except ValidationError as e:
        return str(e)
check("a re-telling without its lists is refused by the schema itself, not only by the count", "stages" in telling({"reveal": "x", "resolution": "y"}) and "required" in telling({"reveal": "x"}).lower())
check("...one with the lists, counted right, passes", telling({"stages": ["a"], "clues": ["b"], "fallout": "", "truth": "", "reveal": "", "resolution": ""}) == "")
check("...and the wrong count is still sent back with the instruction", "write exactly 2 stages" in telling({"stages": ["a"], "clues": ["b"]}, stages=2))

world = load_world(); catalog = load_traits()
shutil.rmtree("saves/pulse_budget_test", ignore_errors=True)
store = CampaignStore.open_or_create("pulse_budget_test"); store.meta.seed = 5; store.save_meta()
populate_place(store, world, "parth", catalog)
start = 5 * 1440
store.save_world_state(pulse.empty_state(start))
th = {"id": "t1", "title": "Wolves out of the Greywood", "place": "parth", "tier": "normal", "kind": "threat", "stage": 0, "status": "active",
      "stages": [{"description": "Wolves at the pens.", "effects": []}], "fallout": {"description": "The wolves had their fill.", "effects": []},
      "resolution": "Thin the wolves.", "truth": "Something pushed them out.", "clues": [{"text": "Count the tracks.", "holder": "farmer", "npc": "", "found": False}],
      "reveal": "", "door": "board", "made_by": "engine", "told": False, "words": {"town": "Parth", "wild": "the Greywood"}, "times": [start, start + 1440], "groups": ["everyone"]}
state = store.load_world_state(); state["threads"].append(th)
asked = []
real = simlib.below()                   # (f518) the stub answering now, which the spy calls through to
class Spy:
    def chat(self, *a, **k):
        asked.append(k.get("messages") or (a[1] if len(a) > 1 else None))
        return real.chat(*a, **k)
spy = simlib.stand_in(chat=Spy().chat, embed=None)       # (f518) the spy as the model's source, over the stub
ok = threads.tell(store, world, state, th, start + 60)
spy()
req = next((m["content"] for m in (asked[-1] or []) if m.get("role") == "user"), "") if asked else ""
check("the request ends with the exact shape to fill: one slot per stage and per clue", '"stages": ["<STAGE 1 re-told>"]' in req and '"clues": ["<CLUE 1 re-told>"]' in req, req[-400:])
check("...and the stand-in re-tells it", ok and th["told"] and th["stages"][0]["description"].startswith("(retold)"))

# the budget
old = dict(pulse.P)
pulse.P["eventful_chance"] = 1.0
pulse.P["kinds"] = {"thread": 1}
state = pulse.empty_state(start); store.save_world_state(state)
pulse.catch_up(store, world, catalog, start + 10 * 1440)          # ten days away in one action
st = store.load_world_state()
mine = [t for t in st["threads"] if t.get("made_by") == "engine"]
check("ten days away: the engine's own situations are not held to the two-call budget", len(mine) > 2 and len(mine) <= pulse.P.get("max_engine_events_per_action", 8), len(mine))
pulse.P.clear(); pulse.P.update(old)

# ---- (f354) the engine's own roll: within reach of the player (who must exist, and be somewhere)
import copy
from storage.campaign import PlayerState
char, _ = simlib.make_character("warrior", random.Random(2))
store.save_player(PlayerState(character=char, location="parth"))
old = copy.deepcopy(pulse.P)
pulse.P["eventful_chance"] = 0.0                                  # the model-priced roll off: only the engine's own
pulse.P["engine_roll"] = {"chance": 1.0, "bands": {"here": 55, "near": 45}, "quiet_hours": 24, "most_live": 2}
state = pulse.empty_state(start); store.save_world_state(state)
pulse.catch_up(store, world, catalog, start + 5 * 1440)
st = store.load_world_state()
live = pulse.within_reach(store, world, st, start + 5 * 1440)
check("with the engine's roll every tick, live situations within reach of the player sit at the cap, never above", 1 <= len(live) <= 2, (len(live), [t["place"] for t in st["threads"]]))
reach_ids = {x["id"] for x in live}
check("...and every one it started is within reach (the here and near bands)", all(t["id"] in reach_ids or t["status"] != "active" for t in st["threads"])
      and sum(1 for t in st["threads"] if t.get("made_by") == "engine") >= 2, [(t["place"], t["status"]) for t in st["threads"]])
pulse.P["engine_roll"]["chance"] = 0.0                            # no roll at all: only the quiet-day floor
state = pulse.empty_state(start); store.save_world_state(state)
pulse.catch_up(store, world, catalog, start + 2 * 1440 + 60)
st = store.load_world_state()
check("with no roll, a quiet day within reach still starts one (the floor), and only one", len(pulse.within_reach(store, world, st, start + 2 * 1440 + 60)) == 1, len(st["threads"]))
pulse.P.clear(); pulse.P.update(old)

# ---- (f355) the world log
rows = [__import__("json").loads(l) for l in open(LOGP, encoding="utf-8")]
kinds = {r["kind"] for r in rows}
check("every pulse event is a saved row with its kind and its place", "thread" in kinds and all("t" in r and "kind" in r for r in rows) and any(r.get("tier") and r.get("town") and "reach" in r for r in rows if r["kind"] == "thread"), sorted(kinds))
pulselog.mark("stay", "Rain starts.", start + 10, place="parth")
rows = [__import__("json").loads(l) for l in open(LOGP, encoding="utf-8")]
check("what the player meets is marked and saved too", rows[-1]["kind"] == "stay" and rows[-1]["place"] == "parth")
sys.path.insert(0, "tools")
import world_report
text = world_report.summarise(LOGP)
check("the world report reads it per game day: the totals, the table, the situations", text.startswith("## The world") and "| Day |" in text and "situations started" in text and "Situations started:" in text, text[:300])
check("...a started row carries its tag once", "] [" not in text, [l for l in text.splitlines() if "] [" in l][:2])
pulselog.mark("end", "Wolves out of the Greywood - ended by Tam Reed: by way of 'Find the den'", start + 20, how="player", place="parth", tier="normal")
check("...and the situations the player ended are counted as theirs", "1 by the player" in world_report.summarise(LOGP), world_report.summarise(LOGP)[:400])
check("a situation's row names its place once", pulse.thread_row_text("normal", True, "A wedding at Kelpmoor", "Kelpmoor", 2, 1) == "[normal, engine-built] A wedding at Kelpmoor - starts, 2 days, 1 stages"
      and pulse.thread_row_text("rare", False, "Wolves", "Parth", 7, 3) == "[rare] Wolves at Parth - starts, 7 days, 3 stages")
check("...and says nothing for an empty log", world_report.summarise(LOGP + ".missing") == "")

# ---- (f356) the window turns over: a sign a day, and news drawn by freshness
from engine import clock as _clock
th2 = {"id": "t2", "title": "Wolves out of the Greywood", "place": "parth", "tier": "normal", "kind": "threat", "template": "threat", "stage": 0, "status": "active",
       "stages": [{"description": "Wolves at the pens.", "effects": []}], "fallout": {"description": "x", "effects": []}, "made_by": "engine", "told": True,
       "words": {"town": "Parth", "wild": "the Greywood", "creatures": "wolves", "role": "shepherd"}, "times": [start, start + 4 * 1440], "groups": ["everyone"], "made": start}
state = pulse.empty_state(start); state["threads"].append(th2); store.save_world_state(state)
d1 = pulse.happenings_at(store, world, "parth", start + 60)
d2 = pulse.happenings_at(store, world, "parth", start + 1440 + 60)
d3 = pulse.happenings_at(store, world, "parth", start + 2 * 1440 + 60)
check("on a situation's first day the happening is its stage line alone; from the second a sign of it joins, a different one each day",
      d1 == ["Wolves at the pens."] and len(d2) == 2 and len(d3) == 2 and d2[1] != d3[1] and "Parth" in d2[1] + d3[1], (d1, d2, d3))
check("every kind has signs, and the signs pass the data check", threads.problems() == [] and all(threads.T["signs"].get(k) for k in threads.T["kind_weights"]), threads.problems()[:3])
news = [{"text": f"News item {i}.", "origin": "parth", "minute": start - i * 600, "groups": ["everyone"]} for i in range(30)]
state["news"] = list(reversed(news)); store.save_world_state(state)
w1 = pulse.news_window(state, world, "parth", start, 8, key="a")
w2 = pulse.news_window(state, world, "parth", start + 1440, 8, key="a")
w3 = pulse.news_window(state, world, "parth", start, 8, key="b")
check("the news window holds the newest two always, and the rest drawn by freshness, differently by the day and by the speaker",
      len(w1) == 8 and w1[0]["text"] == "News item 0." and w1[1]["text"] == "News item 1." and [n["text"] for n in w1] != [n["text"] for n in w2]
      and [n["text"] for n in w1] != [n["text"] for n in w3] and all(n["minute"] >= w1[i + 1]["minute"] for i, n in enumerate(w1[2:-1], 2)), [n["text"] for n in w1])
check("a tale told twice says so for two days, then is just the tale", pulse.news_text({"text": "T.", "times": 2, "minute": start}, start + 600) == "T. Again."
      and pulse.news_text({"text": "T.", "times": 2, "minute": start}, start + 3 * 1440) == "T.")
# ---- (f366) a tick while the player stands on a road made for one journey measures from the road's nearer town
from engine import roads as _roads
stop = _roads.make_stop(world, "parth", "greywood", 0.3, 100, "a fallen tree", "", "a fallen tree")
world.places[stop["id"]] = type(world.places["parth"])(**stop["place"])
check("the pulse's town for a road stop is the end it is nearer", pulse.home_town(world, stop["id"]) == "parth" and pulse.home_town(world, "greywood") == pulse.town_of(world, "greywood"))
stop2 = _roads.make_stop(world, stop["id"], "greywood", 0.5, 60, "a ford", "", "a ford")
check("a stop made from a stop is named after the towns", "between the way" not in stop2["place"]["name"] and "Parth" in stop2["place"]["name"] and "Greywood" in stop2["place"]["name"], stop2["place"]["name"])
del world.places[stop["id"]]
shutil.rmtree("saves/pulse_budget_test", ignore_errors=True)
shutil.rmtree(SCRATCH, ignore_errors=True)
print("\nFAILED: " + ", ".join(bad) if bad else "\nALL PASS")
sys.exit(1 if bad else 0)
