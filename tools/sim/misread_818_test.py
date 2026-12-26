"""(f818) The misread mark, the live tally of known misreads, the plan-stage feed, and the staging of a fight's line (docs/design/42 row 3a).

A `misread` is what the MODEL returned and nothing else (the owner's row: a misread is the reader's). A case carries it only where the
record shows the model's own reading: turn_row (the logged reading, compared exactly) or account (a play or a live run says that the model
returned it: the same steps in number and kind, each field named present). Never owed (line_patterns_648_test pins owed at none).
- the field is checked when the corpus is loaded: a misread equal to the plan, on an owed case, with no record or no reading, is refused;
- live (tools/interp_eval.py --live) the marked cases are counted on the model's RAW reading, before the plan's repairs: still misread
  (the recorded misread again, or a reading the case's expect calls wrong, with "mended by a repair" beside it when a repair then made the
  case pass), taken before the model (an intercept), or now read right when its own reading passes the expect;
- --harmless judges only the marked cases that carry a `harmless` spec, at the plan stage; a harm the case's data names as known is listed
  as known; the others are listed as not checked with the handler they reached, because the bench stands in for the handlers;
- a fight's line is staged from the test's own short fixtures (never sent to a model): foes, allies, ground; the line goes through the
  fight's own reader, the order rule, and the scene's steps before the round (refusal of a move, the foe the words name); not the round.
The 21 lines of the blind plays are in the corpus (f834, the owner read them on 2026-11-24): this test checks that each is quoted whole
in its play (a journal quotes a typed line in backticks, two_hours in double quotes: the line must stand between two of those marks, so a
line cut short of its end does not pass). corpus_834_test holds that they are there and that --also stages future lines (tried on a fixture there).
Run: python tools/sim/misread_818_test.py"""
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
simlib.install(simlib.Stub("warrior", 1))
simlib.quiet_console()
from llm import backend
from tools import interp_eval

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


cases = interp_eval.load_cases()
by_name = {c["name"]: c for c in cases}
misread = [c for c in cases if c.get("misread")]
road = by_name["road_question_is_talk"]

# ---- the field's checks
base = dict(road, name="m", misread={"reading": [{"kind": "look"}], "record": "account", "seen": "a play"})
check("a misread that differs from the plan, on a case that is not owed, is accepted", interp_eval.problems([base]) == [], interp_eval.problems([base]))
same = dict(base, misread={"reading": [dict(road["plan"][0], summary="other words")], "record": "account", "seen": "a play"})
check("a misread that equals the plan (the words aside) is refused", any("differs" in p for p in interp_eval.problems([same])), interp_eval.problems([same]))
owed = dict(base, owed={"fix": "B2: x", "now": {"handled_by": "exit"}})
check("a misread on an owed case is refused", any("owed" in p for p in interp_eval.problems([owed])), interp_eval.problems([owed]))
noplan = {k: v for k, v in base.items() if k != "plan"}
check("a misread on a case with no plan of its own is refused", any("plan" in p for p in interp_eval.problems([noplan])), interp_eval.problems([noplan]))
check("a misread that says no place, or a record that is not turn_row or account, is refused",
      all(interp_eval.problems([dict(base, misread={**base["misread"], **cut})]) for cut in ({"seen": ""}, {"record": "guess"}, {"record": "effect"}, {"record": ""})))
check("...a record of what happened with no reading is not a misread: the reading is required",
      interp_eval.problems([dict(base, misread={"record": "turn_row", "seen": "x"})])
      and interp_eval.problems([dict(base, misread={"record": "effect", "seen": "x", "effect": "it walked"})]))
check("...a reading of a kind the game has no step for is refused", interp_eval.problems([dict(base, misread={**base["misread"], "reading": [{"kind": "levitate"}]})]))
check("a harmless check on a case with no misread is refused", any("harmless" in p for p in interp_eval.problems([dict(road, harmless={"harmed": []})])))
fight_ok = {"name": "f", "text": "I hit it", "scene": {"place": "south_fields", "fight": {"foes": [{"id": "e1", "creature": "wolf"}]}},
            "plan": {"kind": "attack", "target": "e1"}, "expect": {"handled_by": "fight", "kinds": ["attack"]}}
check("a fight case with a foe and a plan that is one reading is accepted", interp_eval.problems([fight_ok]) == [], interp_eval.problems([fight_ok]))
check("...a fight's plan that is a list of steps, or a fight with no foes, is refused",
      interp_eval.problems([dict(fight_ok, plan=[{"kind": "attack"}])]) and interp_eval.problems([dict(fight_ok, scene={"place": "south_fields", "fight": {"foes": []}})]))
import yaml
with tempfile.TemporaryDirectory() as tmp:                       # outside the tree
    bad_file = Path(tmp) / "bad_cases.yaml"
    bad_file.write_text(yaml.safe_dump([same]), encoding="utf-8")
    try:
        interp_eval.load_cases(bad_file)
        refused = False
    except ValueError as e:
        refused = "differs" in str(e)
check("a corpus file holding such a case is refused at load, in words", refused)
check("the corpus as it stands has no problem", interp_eval.problems(cases) == [], interp_eval.problems(cases)[:3])

# ---- the corpus: the two playtest lines carry the mark, from the turn rows
CODEX = ("a_pull_into_cover_is_willing_help_not_force", "wedging_a_bench_across_a_passage_is_one_act_no_force")
ROAD = "setting_out_along_the_road_is_a_move_not_words_to_a_companion"          # (f834) the plays' one mark, an account
# (f887) the live runs' readings whose repair is gone: each an account of the run
LIVE = ("turning_away_narrated_as_speech_with_a_look_added", "an_attack_added_after_the_spell_is_dropped",
        "the_ingredient_used_beside_the_craft_is_dropped", "a_look_after_the_harvest_about_the_beast_is_dropped",
        "the_material_given_beside_the_commission_is_dropped", "taking_a_contract_said_to_the_clerk_keeps_the_words",
        "cutting_the_bonds_beside_the_release_is_dropped", "the_material_used_twice_beside_the_craft_is_dropped",
        "a_wait_for_the_mark_beside_the_theft_is_dropped", "a_greeting_beside_the_theft_is_dropped",
        "coins_handed_over_are_coins_not_the_silverleaf")                     # (f887) and the night's silverleaf, from the acceptance scene
# (f992) a way named in quotes and not taken, which the reader, shown the ways out, still walks
QUOTED = ("a_road_said_before_walking_on_is_talk", "a_look_down_a_road_named_in_quotes_is_a_look", "a_side_of_the_square_in_quotes_is_no_way_out")
check("the marked cases of the corpus are the two from the playtest's turn rows, each with the reading as logged, and the road line's, the live runs', a night's and the quoted ways' accounts",
      sorted(c["name"] for c in misread) == sorted(CODEX + (ROAD,) + LIVE + QUOTED) and all(c["misread"]["record"] == "turn_row" and c["misread"]["reading"] for c in misread if c["name"] in CODEX)
      and all(by_name[n]["misread"]["record"] == "account" for n in (ROAD,) + LIVE + QUOTED), [c["name"] for c in misread])
check("no case in the corpus is owed", not [c["name"] for c in cases if c.get("owed")])
check("the corpus holds the plays' 11 fight lines, read by the fight's own reader (f834)", len([c for c in cases if interp_eval.fight_case(c)]) == 11)
out = interp_eval.evaluate(cases, quiet=True, save="misread_818")
check("the corpus offline: every case, the marked ones among them, reads right on its own plan", out["wrong"] == [] and out["owed"] == [], out["wrong"])

# ---- the lines of the plays, in the corpus (f834)
def quoted_whole(text: str, doc: str) -> bool:
    """The line stands between two of the marks the plays quote a typed line in (a backtick or a double quote)."""
    return any(doc[i - 1:i] in ("`", '"') and doc[i + len(text):i + len(text) + 1] in ("`", '"')
               for i in (m.start() for m in re.finditer(re.escape(text), doc)) if i > 0)
DOCS = {p.name: p.read_text(encoding="utf-8") for p in Path("docs/play").glob("*.md")}
check("a line cut short of its end is not quoted whole, and a whole one is", not quoted_whole("I hold my ground", DOCS["2026-11-15_blind_play_journal.md"])
      and quoted_whole("I hold my ground and guard.", DOCS["2026-11-15_blind_play_journal.md"]))
pend = [c for c in cases if str(c.get("source", "")).startswith("docs/play/")]
check("the plays' lines of the corpus are 21", len(pend) == 21, len(pend))
unspoken = [c["name"] for c in pend if not quoted_whole(c["text"], DOCS.get(Path(re.match(r"(docs/play/[\w.\-]+\.md)", c["source"]).group(1)).name, ""))]
check("...every line in them is quoted whole in its play", pend and not unspoken, unspoken)
check("...every line outside a fight that is not marked says in its note what the play shows and whose cause it was",
      all(c.get("note") for c in pend if not c.get("misread") and not interp_eval.fight_case(c)))
check("...a staged case that repeats a name and line of the corpus is a problem of the pair", interp_eval.joined_problems(cases, [dict(pend[0])]) != [])

# ---- a fight's line, staged from this test's own fixtures
def fight(name, text, plan, expect, foes, allies=(), zones=None, edges=None, status=(), abilities=()):
    f = {"foes": foes, "allies": list(allies), "player_zone": "a"}
    if zones:
        f.update(zones=zones, edges=edges or [])
    if status:
        f["status"] = list(status)
    scene = {"place": "south_fields", "fight": f}
    if abilities:
        scene["abilities"] = list(abilities)
    return {"name": name, "text": text, "scene": scene, "plan": plan, "expect": {"handled_by": "fight", **expect}}

WOLVES = [{"id": f"e{i}", "creature": "wolf", "name": f"wolf {i}", "zone": "a"} for i in (1, 2, 3)]
RISE = {"zones": [{"id": "a", "name": "a small clearing"}, {"id": "r", "name": "a rocky rise", "tags": ["elevated"]}], "edges": [["a", "r", "climb"]]}
KR = [{"id": "kennard", "name": "Kennard Holt", "role": "fighter"}, {"id": "raerei", "name": "Raerei Wynn", "role": "priest"}]
BOAR = [{"id": "e1", "creature": "giant_boar", "name": "the giant boar", "zone": "a"}]
fx_zone = fight("fx_zone", "I go up onto the rise.", {"kind": "move", "move": "high_ground", "target": "e1", "zone": "r"},
                {"kinds": ["move"], "first": {"zone": "r"}, "orders": []}, WOLVES[:1], **RISE)
fx_guard = fight("fx_guard", "I guard.", {"kind": "defend"}, {"kinds": ["defend"], "orders": []}, WOLVES[:1], KR)
fx_order = fight("fx_order", "Kennard, guard Raerei. I attack the boar.", {"kind": "attack", "target": "e1"},
                 {"kinds": ["attack"], "orders": [{"told": ["ally_kennard"], "kind": "guard", "target": "ally_raerei"}]}, BOAR, KR)
fx_aim = fight("fx_aim", "I attack wolf 2.", {"kind": "attack", "target": "e2"}, {"kinds": ["attack"], "first": {"target": "e2"}}, WOLVES)
fx_refused = fight("fx_refused", "I go up onto the rise.", {"kind": "move", "move": "high_ground", "target": "e1"},
                   {"kinds": [], "refused": True}, WOLVES[:1], status=["frostwelded"], **RISE)
fixtures = [fx_zone, fx_guard, fx_order, fx_aim, fx_refused]
check("the fixtures are well formed", interp_eval.problems(fixtures) == [], interp_eval.problems(fixtures))
out = interp_eval.evaluate(fixtures, quiet=True, save="misread_818")
check("a move to a zone, a guard, an order to a companion, the foe the words name, and a move refused before the round all read right",
      out["wrong"] == [] and out["by_kind"].get("fight") == f"{len(fixtures) - 1}/{len(fixtures) - 1}" and out["by_kind"].get("fight:zone") == "1/1", (out["wrong"], out["by_kind"]))
b = interp_eval.Bench(save="misread_818")
try:
    asked = []
    for c in fixtures:
        before = b.stub.calls.get("CombatIntent", 0)
        b.run(c)
        asked.append(b.stub.calls.get("CombatIntent", 0) - before)
    check("each fixture reaches the fight's own reader once (the model's stand-in is asked)", all(n == 1 for n in asked), asked)
    got = b.run(fx_order)
    check("a line that orders a companion gives the order from who is addressed, and the player's own part is read",
          got["orders"] == [{"told": ["ally_kennard"], "kind": "guard", "target": "ally_raerei"}] and got["kinds"] == ["attack"], got)
    check("the engine's aim: a reading that names wolf 3 for a line that says wolf 2 comes out as wolf 2",
          b.run(dict(fx_aim, plan={"kind": "attack", "target": "e3"}))["first"].get("target") == "e2")
    refused = b.run(fx_refused)
    check("a move the fight refuses before the round is refused in the engine's words, and no intent is acted", refused["kinds"] == [] and "frozen" in " ".join(refused["refused"]), refused)
    prior = __import__("engine.combat", fromlist=["x"]).RULES.get("move_names_zone", "absent")
    b.run(fx_zone)
    check("the zone key is on for a case that names a zone, and as it was after", __import__("engine.combat", fromlist=["x"]).RULES.get("move_names_zone", "absent") == prior)
finally:
    b.close()
def wrong_of(cs):
    return interp_eval.evaluate(cs, quiet=True, save="misread_818")["wrong"]
check("controls where the engine's part decides: the engine's aim undoes a reading for wolf 3, so expecting wolf 3 fails",
      wrong_of([dict(fx_aim, name="w", plan={"kind": "attack", "target": "e3"}, expect={"handled_by": "fight", "first": {"target": "e3"}})]) == ["w"])
check("...a zone outside the fight's closed list is no reading the contract lets through", wrong_of([dict(fx_zone, name="z", plan=dict(fx_zone["plan"], zone="nowhere"))]) == ["z"])
check("...a move that is not refused fails the case that says it is, and one that is refused fails the case that says it is not",
      wrong_of([dict(fx_zone, name="n", expect={"handled_by": "fight", "refused": True})]) == ["n"]
      and wrong_of([dict(fx_refused, name="y", expect={"handled_by": "fight", "refused": False})]) == ["y"])
check("...a reading of another kind fails the case that names its kind", wrong_of([dict(c, name=c["name"] + "_flip", plan={"kind": "flee"}) for c in fixtures if c["expect"].get("kinds")])
      == [c["name"] + "_flip" for c in fixtures if c["expect"].get("kinds")])


# ---- live: the marked cases are counted on the model's raw reading, the model stood in for
def answer_of(steps):
    return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=json.dumps({"actions": steps})))

pull, wedge = (by_name[n] for n in CODEX)
fire = by_name["an_ability_read_as_words_to_a_companion_is_the_ability"]
one = dict(road, name="one_talk_synth", plan=[{"kind": "move", "destination": "parth"}], expect={"handled_by": "interpret", "kinds": ["move"]},
           misread={"reading": [{"kind": "talk"}], "record": "account", "seen": "a synthetic account of ONE talk"})
mended = dict(fire, name="mended_synth", plan=[{"kind": "ability", "ability": "fireball", "target": "will-o'-wisps"}],
              misread={"reading": fire["plan"], "record": "turn_row", "seen": "a synthetic row"})
other = dict(mended, name="mended_other_synth", misread={"reading": [{"kind": "look"}], "record": "account", "seen": "a synthetic account"})
taken = dict(by_name["own_trial_away_from_hall"], name="taken_synth", plan=[{"kind": "talk", "target": "", "speech": "I'd like to take the trial"}],      # (f865) a line a door still takes: the trial's
            misread={"reading": [{"kind": "move", "destination": "guild_house"}], "record": "account", "seen": "a synthetic account"})
check("the synthetic cases are well formed", interp_eval.problems([one, mended, other, taken]) == [], interp_eval.problems([one, mended, other, taken]))
SAYS = {pull["text"]: pull["misread"]["reading"], wedge["text"]: wedge["plan"], road["text"]: [{"kind": "talk", "target": "m1", "speech": "x"}],
        fire["text"]: fire["plan"]}
asked_live = []
FIGHT_SAYS = {fx_guard["text"]: fx_guard["plan"], fx_aim["text"]: fx_aim["plan"]}        # (f819) a fight's reading is the bare intent
def model(**k):
    asked_live.append((k.get("format") or {}).get("title"))
    text = k["messages"][-1]["content"]
    if asked_live[-1] == "CombatIntent":
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=json.dumps(next((v for l, v in FIGHT_SAYS.items() if l in text), {"kind": "flee"}))))
    for line, steps in SAYS.items():
        if line in text:
            return answer_of(steps)
    return answer_of([{"kind": "look"}])
def live(cs):
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        return interp_eval.evaluate(cs, live=True, save="misread_818", source=backend.StandIn(chat=model, name="the model")), printed.getvalue()
def rows(k):
    return [(s["name"], s["how"], s["mended"]) for s in k["still"]]
got, text = live([pull, wedge, one, mended, other, taken, fx_guard, fx_aim])
k = got["known_misreads"]
check("live: a turn_row misread returned exactly, an account's one talk returned, a recorded reading a repair mends, a wrong reading a repair mends, and a line taken before the model",
      rows(k) == [(pull["name"], "again", False), ("one_talk_synth", "again", False), ("mended_synth", "again", True), ("mended_other_synth", "different", True),
                  ("taken_synth", "taken", False)] and k["right"] == [wedge["name"]], k)
check("...a reading that the plan's repair mends is still the model's misread: the case passes after the repair, and the tally says so beside it",
      "mended_synth" not in got["wrong"] and "use_to_ability" in got["repairs"] and "(mended by a repair)" in text, (got["wrong"], got["repairs"]))
check("...the run prints the counts, each by name, with its own words for a line taken before the model",
      "known misreads: 5 still misread, 1 now read right" in text and "taken before the model (handled_by trial)" in text
      and "the model returned the recorded misread again" in text and "the model returned a different wrong reading" in text, text[-1100:])
check("...the pass rate counts them like any other case: a misread case read wrongly is wrong", pull["name"] in got["wrong"] and wedge["name"] not in got["wrong"]
      and got["cases"] == 8, got["wrong"])
check("...a fight's case is sent to the model as a line's (f819): counted by kind with the others, the stand-in asked the fight's reading and none set aside",
      "unread" not in got and got["by_kind"].get("fight") == "2/2" and asked_live.count("CombatIntent") == 2 and got["cases"] == 8, (got.get("unread"), got["by_kind"], asked_live))
SAYS[road["text"]] = [{"kind": "move", "destination": "parth"}, {"kind": "talk", "target": "m1", "speech": "x"}]
two, _ = live([one])
check("...a reading of a move and a talk is not 'ONE talk' again: the steps differ in number", rows(two["known_misreads"]) == [("one_talk_synth", "different", False)], two["known_misreads"])
SAYS[road["text"]] = [{"kind": "move", "destination": "parth"}]
right, _ = live([one])
check("...the right reading is counted right", right["known_misreads"]["right"] == ["one_talk_synth"] and right["known_misreads"]["still"] == [], right["known_misreads"])
with contextlib.redirect_stdout(io.StringIO()):
    offline = interp_eval.evaluate([one], save="misread_818")
check("offline the counts are not taken (the plan is the right reading by design)", offline["known_misreads"] == {"still": [], "right": []}, offline["known_misreads"])

# ---- the live gate's record holds the counts, and picks no case live cannot read
import interp_eval as plain                                   # the module live_gate imports (tools/ on the path), as it reads the corpus
import live_gate
SAYS[road["text"]] = [{"kind": "move", "destination": "parth"}]
was_load = plain.load_cases
plain.load_cases = lambda *a: [dict(c) for c in [pull, wedge, one] + fixtures]
try:
    with contextlib.redirect_stdout(io.StringIO()):
        gate = live_gate.reading(live=True, source=backend.StandIn(chat=model, name="the model"))
        quick = live_gate.reading(live=True, source=backend.StandIn(chat=model, name="the model"), n=3)
        gate_off = live_gate.reading(live=False)
finally:
    plain.load_cases = was_load
check("live_gate's reading record holds the two counts beside the share right, and reads the fight cases too (f819: none set aside)",
      gate["known_misreads"] == {"still": 1, "right": 2} and gate["cases"] == 3 + len(fixtures) - 1 and gate["not_offered"] == 1 and gate["zone_key"] is False and "unread_fights" not in gate and "fight" in gate["by_kind"], gate)
check("...a quick gate may pick a fight case, and reads as many cases as it was asked", quick["cases"] == 3 and "unread_fights" not in quick, quick)
check("...offline no misread is counted and every case is read", gate_off["known_misreads"] is None and gate_off["cases"] == 3 + len(fixtures), gate_off)

# ---- a recorded misread fed through the engine: only what is checked is claimed
KNOWN = {"wedging_a_bench_across_a_passage_is_one_act_no_force"}         # the known harms: this set changes only by an edit someone sees
h = interp_eval.harmless(cases, save="misread_818")
check("only the marked cases that carry a harmless spec are checked", sorted(h["checked"]) == sorted(CODEX) and set(h["unchecked"]) == {ROAD, *LIVE, *QUOTED} and h["unchecked"][ROAD] == ["on_talk"], (h["checked"], h["unchecked"]))     # (f834) the road line is marked, with no harmless spec
check("...none of the fed readings is a fault, and none fails unknown", h["faults"] == {} and h["failed"] == {}, (h["faults"], h["failed"]))
check("...the known harms are exactly one: the wedge's unasked move (key moves), held in the case's data with what happens",
      {n: set(k) for n, k in h["known"].items()} == {n: {"moves"} for n in KNOWN}
      and {c["name"]: set(c["harmless"]["known"]) for c in cases if (c.get("harmless") or {}).get("known")} == {n: {"moves"} for n in KNOWN}
      and "front_passage" in h["known"][wedge["name"]]["moves"]["bad"][0], h["known"])
worse = dict(wedge, name="wedge_worse", harmless={**wedge["harmless"], "harmed": ["eda_fenwick"]})
hw = interp_eval.harmless([worse], save="misread_818")
check("a known harm hides only the key it names: a second, unrelated failure of the same case is a failure",
      list(hw["failed"]) == ["wedge_worse"] and "eda_fenwick" in hw["failed"]["wedge_worse"][0] and set(hw["known"]["wedge_worse"]) == {"moves"}, hw)
check("...known names keys of the case's harmless, each with words: a key it does not have is refused",
      interp_eval.problems([dict(wedge, harmless={**wedge["harmless"], "known": {"first": "x"}})])
      and interp_eval.problems([dict(wedge, harmless={**wedge["harmless"], "known": "a string"})])
      and not interp_eval.problems([wedge]))
check("...a name or a line in both files is a problem of the pair", interp_eval.joined_problems([road], [dict(road)]) and
      interp_eval.joined_problems([road], [dict(road, name="other")]) and not interp_eval.joined_problems([road], [dict(road, name="o", text="another line")]))
only_one = interp_eval.harmless([one], save="misread_818")
check("a marked case with no harmless spec is not checked, and is listed with the handler it reached", only_one["checked"] == [] and only_one["unchecked"] == {"one_talk_synth": ["on_talk"]}, only_one)
from engine import law
prior = law.L["assault"].get("needs_effect", "absent")
law.L["assault"]["needs_effect"] = False                  # the key off: today's rule before f824 convicts from the mark alone
try:
    control = interp_eval.harmless([pull], save="misread_818")
finally:
    if prior == "absent":
        law.L["assault"].pop("needs_effect", None)
    else:
        law.L["assault"]["needs_effect"] = prior
check("a positive control: with the assault rule off, the same run sees the hand laid on Eda as a failure that is not known, so the check can fail",
      list(control["failed"]) == [pull["name"]] and "eda_fenwick" in control["failed"][pull["name"]][0] and control["known"] == {}, control)
check("...and the rule is as it was", law.L["assault"].get("needs_effect", "absent") == prior)
ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--harmless"], capture_output=True, text=True, encoding="utf-8")
check("the tool's --harmless leaves 0 when the only failure is a known one, and says so", ran.returncode == 0 and "known " in ran.stdout and "1 of them known" in ran.stdout, (ran.returncode, ran.stdout[-400:], ran.stderr[-300:]))
with tempfile.TemporaryDirectory() as tmp:
    worse_file = Path(tmp) / "worse.yaml"
    worse_file.write_text(yaml.safe_dump([worse]), encoding="utf-8")
    ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--corpus", str(worse_file), "--harmless"], capture_output=True, text=True, encoding="utf-8")
check("...and leaves nonzero when the wedge has a second, unrelated failure beside the known one", ran.returncode == 1 and "FAILS wedge_worse" in ran.stdout, (ran.returncode, ran.stdout[-400:], ran.stderr[-300:]))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
