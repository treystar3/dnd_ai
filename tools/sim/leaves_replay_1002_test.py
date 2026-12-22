"""(f1002) With standing facts out of play nothing of the act's ruling is changed, and a replay asks as its recording did (engine/act.py
protocol, tools/rerun.py ruling_protocol). TODAY holds what the ruling was asked in, taken on the commit before (d3527ac) by running this
file there with --print: the instructions, the request, the grammar and the rows of an improvised line, with the world's own lists (roles,
checks, change words) taken out, so new content moves nothing here. Played by the first character and by the second.
Run: python tools/sim/leaves_replay_1002_test.py"""
import hashlib
import json
import re
import sys
import tempfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish
import rerun
from engine import act, checks, features, inventory, lasting, recording, ruling, targets

TODAY = {"instructions": "4bc634baaedaf65f",
         "grammar": "0d0f685607c1748b",
         "request": "182bfc78de5190d8",
         "line first": "192d8c760b2687f1",
         "kept first": "dfe304e2a1320c4f",
         "line rowan": "18bbe17e6073f933",
         "kept rowan": "dfe304e2a1320c4f"}


def digest(value) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    for name, words in (("ROLES", ws.world.invented_roles()), ("CHECKS", sorted(checks.CHECKS)), ("POWERS", list(ruling.C)),
                        ("BECOMES", list(features.F["becomes"])), ("FAILS", list(act.A["fails"]))):
        text = text.replace(json.dumps(words)[1:-1], name).replace(", ".join(words), name)
    text = re.sub(r"CAPABILITIES:\n(?:  .*\n)+|CHANGES:\n(?:  .*\n)+|THE LAST PASSAGE: .*\n", "", text.replace(act._kit_names(), "KIT"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def by_hand(ws):
    """A list of targets of each kind, so the grammar is the same whoever is about."""
    T = targets.Target
    return targets.Targets([T("p1", "person", "nobody", "the innkeeper, here"), T("f1", "part", room.doors.ref, "the double doors: A pair of doors."),
                            T("o1", "object", room.dog.ref, "the stray dog"), T("r1", "road", "a_road", "the north road"), T("s1", "situation", "t", "a feud"),
                            T("s1.1", "person", "t#0", "a smith"), T("s1.2", "condition", "t#1", "a blocked way")])


room = Room("leaves_replay_1002")
ws = room.ws
LINE = "I prop a loose board against the double doors."
YES = lambda u: {"sense": "yes", "why": "easy enough", "needs": [{"kind": "thing", "name": "a loose board", "what": "off a shelf"}], "requires": [], "uses": [],
                 "changes": [], "works": "You prop it there."}
now = {}
with KEY(False):
    T = by_hand(ws)
    now["instructions"], now["grammar"] = digest(act.SYSTEM), digest(act.shape(ws, T).model_json_schema())
    now["request"] = digest(act.request(ws, ws.acting, T, "prop a board", LINE))
    for who in ("", SECOND):
        t = room.say(LINE, YES, who=who)
        assert t.rows and t.states[0] == "committed", t.failures
        rows = [{k: v for k, v in r.items() if k not in ("op", "at", "id", "minute", "seq", "ref", "visible_to", "of")} for r in t.rows]
        event = re.search(r"THE GAME HAS DECIDED.*?\n", t.told[0])[0] if t.told else ""      # the second finds the board there already
        now[f"line {who or 'first'}"] = digest([rows, t.minutes, event, act.A["unsettled"] in t.shown, list(t.asked[0].schema["anyOf"][0]["properties"])])
        kept = room.store.load_act_rulings()[room.scenes[who].acting][-1]
        now[f"kept {who or 'first'}"] = digest([kept["key"], sorted(kept), sorted(kept["ruling"])])
if "--print" in sys.argv:
    print(json.dumps(now, indent=1), file=sys.__stdout__)
    sys.exit()
for what, value in now.items():
    check(f"with the key off, the act's ruling is changed: {what}", TODAY.get(what) == value, (TODAY.get(what), value))
check("...or a fact is left", room.facts() == [])

# ---- one notion of the protocol
live = act.RULING_PROTOCOL
with KEY():
    check("the key is on and the ruling is asked in the old form", act.protocol() == 3 and room.say("I hum.", None).asked[0].schema["anyOf"][0]["required"][0] == "reads")
    t = room.say("I whistle.", None, who=SECOND)
    check("...or for one character alone", t.asked[0].schema["anyOf"][0]["required"][0] == "reads" and "YOUR THINGS" in t.asked[0].request)
check("the key is off and it is asked in the new", act.protocol() == live == 2 and "sense" == room.say("I hum again.", None).asked[0].schema["anyOf"][0]["required"][0])

# ---- a replay sets the key from its recording, whatever the data says
KEPT = sorted((Path("data/replay/sessions")).glob("*/meta.json"))
metas = [json.loads(p.read_text(encoding="utf-8")) for p in KEPT]
check("the kept recordings are read as made with standing facts", len(metas) == 3 and all(m.get("act_ruling_protocol", 1) < 3 for m in metas))
for data in (False, True):
    with KEY(data):
        for meta, protocol, on in (({}, 1, False), ({"act_ruling_protocol": 2}, 2, False), ({"act_ruling_protocol": 3}, 3, True), (None, 3 if data else live, data)):
            with rerun.ruling_protocol(meta):
                check(f"a recording marked {meta} replays by the data (now {data}) and not by its own mark", (act.protocol(), lasting.enabled()) == (protocol, on),
                      (act.protocol(), lasting.enabled()))
            check("...and the key is not put back after", lasting.enabled() is data and act.RULING_PROTOCOL == live)
with KEY(), tempfile.TemporaryDirectory() as scratch, closing(recording.Recorder(room.store, folder=Path(scratch) / "r")):
    check("a recording made with the key on does not say so", json.loads((Path(scratch) / "r" / "meta.json").read_text(encoding="utf-8"))["act_ruling_protocol"] == 3)

# ---- the runner of unintended inputs turns the key for its own run
from tools import unintended_run
well = [sc for sc in unintended_run.load_script() if sc["steps"]][:1]
with tempfile.TemporaryDirectory() as scratch, KEY(False):
    for key in (True, False):
        out = Path(scratch) / str(key)
        rows = unintended_run.run(well, out, say=lambda *a: None, key=key)
        asked = [json.loads(line) for line in next((out / well[0]["id"]).glob("*.jsonl")).read_text(encoding="utf-8").splitlines()]
        new = ["YOUR THINGS" in json.dumps(c) for c in asked if c.get("task") == "act_ruling"]
        check(f"a run with --key {key} is played with it the other way, or its record does not say", all(x is key for x in new)
              and json.loads((out / "run.json").read_text(encoding="utf-8"))["lasting"] is key and not rows[0]["crashed"] and not lasting.enabled(), (new, rows))

# ---- whole recordings, last: a replay takes the console and the model's place
room.audit.stop()
import nightbot


def improvises(bot):
    bot.stub.plan = [{"kind": "other", "summary": "whistle an old marching tune"}]
    return "I whistle an old marching tune.", "other"


with KEY():
    out = rerun.replay(rerun.golden("stub_party"))
check("a recording made before parts once standing facts are in play", out["parted"] is None and out["matched"] == out["of"] > 0, out)
with tempfile.TemporaryDirectory() as scratch:
    with KEY(), patch.object(nightbot.Bot, "decide", improvises):
        folder = rerun.make_stub_recording(Path(scratch) / "f1002_made", n=5)
    rec = rerun.load(folder)
    asked = [c for c in rec["calls"] if c.get("title") == "ActRuling"]
    with KEY(False):
        out = rerun.replay(folder)
check("a recording made with standing facts in play parts once they are out of play", rec["meta"]["act_ruling_protocol"] == 3 and asked
      and out["parted"] is None and out["matched"] == out["of"] > 0, (len(asked), out))
finish()
