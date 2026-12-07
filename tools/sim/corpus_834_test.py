"""(f834) The 21 lines of the blind plays are in the reading corpus (data/replay/interp_cases.yaml), the owner having read them (2026-11-24).

Held here: each of the 21 is in the corpus once (by name and by the line typed), with its `source`; 10 said outside a fight, 11 in one,
the fight's lines read by the fight's own reader; the corpus offline reads right as a whole; no pending file is read by default; and
--also still adds a staged file's cases beside the corpus, with a small fixture of this test's own.
Run: python tools/sim/corpus_834_test.py"""
import contextlib
import io
import subprocess
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
simlib.install(simlib.Stub("warrior", 1))
simlib.quiet_console()
import yaml
from tools import interp_eval

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


OUTSIDE = ("a_tip_pressed_into_the_landladys_hand_is_a_gift_not_a_room", "a_tip_said_not_to_be_a_room_is_still_a_gift",
           "a_copper_flipped_to_a_companion_goes_to_the_companion", "gather_more_silverleaf_is_the_work_not_an_order_to_a_companion",
           "setting_out_along_the_road_is_a_move_not_words_to_a_companion", "a_walk_to_a_named_inn_is_a_move_to_that_inn",
           "a_blow_named_for_a_foe_not_here_is_not_aimed_at_a_companion", "an_ability_opening_the_line_at_wisps_is_not_words_to_a_companion",
           "asking_what_the_chandler_sells_is_talk_not_a_haggle", "a_stake_put_on_the_tray_is_a_gamble_not_a_gift")
IN_FIGHT = ("climbing_the_rocky_rise_in_a_fight_is_a_move_to_that_zone", "backing_into_a_fissure_in_a_fight_is_a_move_to_that_zone",
            "scrambling_onto_a_high_shelf_in_a_fight_is_a_move_to_that_zone", "guarding_a_named_companion_is_an_order_from_who_is_addressed",
            "standing_ground_behind_a_companions_shield_is_a_guard", "holding_ground_and_guarding_is_the_players_own_guard",
            "a_companion_named_in_the_players_own_blow_is_no_order", "stepping_in_front_of_a_companion_to_strike_is_no_order_to_guard_the_player",
            "charging_the_bear_with_a_named_blow", "striking_with_a_lit_torch", "a_blow_on_the_named_foe_is_not_moved_to_another")
ALL21 = OUTSIDE + IN_FIGHT

cases = interp_eval.load_cases()
names = [c["name"] for c in cases]
by_name = {c["name"]: c for c in cases}
texts = [c["text"] for c in cases]

check("the 21 names are 21 and distinct", len(ALL21) == 21 and len(set(ALL21)) == 21)
missing = [n for n in ALL21 if names.count(n) != 1]
check("each of the 21 is a case of the corpus, once by name", not missing, missing)
check("...and its line is typed in one case only", all(texts.count(by_name[n]["text"]) == 1 for n in ALL21 if n in by_name))
check("...each has its `source`, a play of docs/play", all(str((by_name.get(n) or {}).get("source", "")).startswith("docs/play/") for n in ALL21))
check("...10 said outside a fight and 11 in one", sum(1 for n in OUTSIDE if n in by_name and not interp_eval.fight_case(by_name[n])) == 10
      and sum(1 for n in IN_FIGHT if n in by_name and interp_eval.fight_case(by_name[n])) == 11)
check("...the corpus's fight cases are those 11 and no others", sorted(c["name"] for c in cases if interp_eval.fight_case(c)) == sorted(IN_FIGHT))
check("...the one mark among them is the account of the road line, and none is owed",
      [c["name"] for c in cases if c.get("misread") and c["name"] in ALL21] == ["setting_out_along_the_road_is_a_move_not_words_to_a_companion"]
      and not [c for c in cases if c.get("owed")])
check("the corpus has no problem", interp_eval.problems(cases) == [], interp_eval.problems(cases)[:3])

# ---- offline, the whole corpus, the fight's lines read by the fight's own reader
out = interp_eval.evaluate(cases, quiet=True, save="corpus_834")
check("the corpus offline reads right, every case", out["wrong"] == [] and out["owed"] == [] and out["cases"] == len(cases), (out["wrong"], out["cases"]))
check("...the fight's lines among them: 8 read right and 3 that name a zone", out["by_kind"].get("fight") == "8/8" and out["by_kind"].get("fight:zone") == "3/3", out["by_kind"])
b = interp_eval.Bench(save="corpus_834")
try:
    asked = 0
    for n in IN_FIGHT:
        before = b.stub.calls.get("CombatIntent", 0)
        b.run(by_name[n])
        asked += b.stub.calls.get("CombatIntent", 0) - before
finally:
    b.close()
check("...each of the 11 reaches the fight's own reader once", asked == 11, asked)

# ---- no pending file by default; --also stays the way to stage future lines
src = Path("tools/interp_eval.py").read_text(encoding="utf-8")
check("the tool names no pending file, and the corpus is the one file", "interp_cases_pending" not in src and interp_eval.CASES.name == "interp_cases.yaml")
ran = subprocess.run([sys.executable, "tools/interp_eval.py"], capture_output=True, text=True, encoding="utf-8")
check("the tool's default run reads the corpus alone", ran.returncode == 0 and f"{len(cases)}/{len(cases)} right" in ran.stdout, (ran.returncode, ran.stdout[-300:], ran.stderr[-300:]))
road = by_name["road_question_is_talk"]
staged = dict(road, name="staged_by_834_test", text="Is the road to Parth safe tonight, do you think?")
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "staged.yaml"
    f.write_text(yaml.safe_dump([staged], allow_unicode=True), encoding="utf-8")
    ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--also", str(f)], capture_output=True, text=True, encoding="utf-8")
    dup = Path(tmp) / "dup.yaml"
    dup.write_text(yaml.safe_dump([dict(staged, name=ALL21[0])], allow_unicode=True), encoding="utf-8")
    again = subprocess.run([sys.executable, "tools/interp_eval.py", "--also", str(dup)], capture_output=True, text=True, encoding="utf-8")
same_line = Path(tempfile.mkdtemp(prefix="corpus_834_")) / "line.yaml"
same_line.write_text(yaml.safe_dump([dict(staged, name="a_new_name_834", text=by_name[ALL21[0]]["text"])], allow_unicode=True), encoding="utf-8")
line_run = subprocess.run([sys.executable, "tools/interp_eval.py", "--also", str(same_line)], capture_output=True, text=True, encoding="utf-8")
check("--also adds a staged file's cases beside the corpus", ran.returncode == 0 and f"{len(cases) + 1}/{len(cases) + 1} right" in ran.stdout and "staged_by_834_test" in ran.stdout,
      (ran.returncode, ran.stdout[-300:], ran.stderr[-300:]))
check("...and refuses a staged case that repeats the corpus's name", again.returncode != 0 and ALL21[0] in (again.stderr + again.stdout), (again.returncode, again.stderr[-300:]))

check("...and refuses a staged case that repeats only a line of the corpus under a new name", line_run.returncode != 0 and "a_new_name_834" in (line_run.stderr + line_run.stdout), (line_run.returncode, line_run.stderr[-300:], line_run.stdout[-200:]))

# ---- the zone key off: one rule offline and live (a case that names a zone is held out, not counted, the exit decided by the rest)
ZONE = sorted(c["name"] for c in cases if interp_eval.names_zone(c))
off = interp_eval.evaluate(cases, quiet=True, save="corpus_834", zone_key=False)
check("the zone key off, offline: the 3 that name a zone are held out by name, and the 285 offered all read right", len(ZONE) == 3 and sorted(off["not_offered"]) == ZONE
      and off["cases"] == len(cases) - 3 and off["wrong"] == [] and "fight:zone" not in off["by_kind"] and off["by_kind"].get("fight") == "8/8", (off["not_offered"], off["cases"], off["wrong"]))
key_on = interp_eval.evaluate(cases, quiet=True, save="corpus_834", zone_key=True)
check("...the key on: 288 of 288, none held out", key_on["cases"] == len(cases) and key_on["wrong"] == [] and key_on["not_offered"] == [] and key_on["by_kind"].get("fight:zone") == "3/3", key_on["not_offered"])
ran_off = subprocess.run([sys.executable, "tools/interp_eval.py", "--zone-key", "off"], capture_output=True, text=True, encoding="utf-8")
check("...the tool with --zone-key off says so, counts 285/285 and leaves 0", ran_off.returncode == 0 and f"{len(cases) - 3}/{len(cases) - 3} right" in ran_off.stdout
      and "not offered with the key off: 3" in ran_off.stdout, (ran_off.returncode, ran_off.stdout[-500:]))
ran_on = subprocess.run([sys.executable, "tools/interp_eval.py", "--zone-key", "on"], capture_output=True, text=True, encoding="utf-8")
check("...and with --zone-key on, 288/288 and 0", ran_on.returncode == 0 and f"{len(cases)}/{len(cases)} right" in ran_on.stdout, (ran_on.returncode, ran_on.stdout[-300:]))

# ---- the two lines both blind readers marked as machine-made in style stay as the plays typed them
check("two lines two blind readers marked as machine-made in style are kept word for word, as the plays typed them",
      by_name[OUTSIDE[4]]["text"] == "After breakfast we set out along the River Road for the Willowmead wetlands."
      and by_name[IN_FIGHT[2]]["text"] == "I scramble up onto the high shelf carved into the wall, out of the jelly's reach")

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
