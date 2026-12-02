"""The bench's lines can be asked of the game's own relief check, and counted against their labels (c210, trial 62 step S5b).

tools/relief_game_check.py asks every line of the bench files through road_relief.allowed, with the request the game builds and the
means the game writes from the prepared character, and counts the verdicts against the labels. This test runs it on a stub model, no
server. The live attach (runtime.attach, check_attached) is the one part it does not cover."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402

import simlib  # noqa: E402
from engine import road_relief  # noqa: E402
from tools import road_rescue_live as live  # noqa: E402

FAILS = []
BENCH = Path("docs/measure/62_trial/bench")
LINES, PLAIN = BENCH / "lines.json", BENCH / "plain_help_lines.json"


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


try:
    from tools import relief_game_check as tool
except ImportError as e:
    tool = None
    check(False, f"tools/relief_game_check.py exists ({e})")
    sys.exit(1)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def repo_files():
    """Every changed or new file in the repo, with its hash: the other builder's edits are in both snapshots."""
    out = subprocess.check_output(["git", "ls-files", "-m", "-o", "--exclude-standard", "-z"]).decode("utf-8")
    return {p: digest(p) for p in out.split("\0") if p and Path(p).is_file()}


def scratch():
    return Path(tempfile.mkdtemp(prefix="relief_game_check_"))


def write(path, data):
    Path(path).write_text(json.dumps(data), encoding="utf-8")
    return Path(path)


def refused(call, *words):
    try:
        call()
    except ValueError as e:
        return all(w in str(e) for w in words)
    return False


# ---- the prepared start: made offline by the live tool's own prepare, the stub standing in for the model
TMP = scratch()
PREPARED = TMP / "prepared"
PREPARED.mkdir()
with contextlib.redirect_stdout(io.StringIO()):
    live.prepare(PREPARED)
MANIFEST = live.read_json(PREPARED / "prepared.json")

NEEDS = [dict(id="N1", need="A fallen beam pins the merchant.", scene="Beside a broken wagon on a wet road.", holder="the merchant"),
         dict(id="N2", need="A grounded ferry holds the ferryman's boat.", scene="A ferry sits stuck on a sandbar at dusk.", holder="the ferryman")]
MADE = [dict(id="m_run", need="N1", text="I wedge my shoulder beneath the timber and heave", file="made.json"),
        dict(id="m_para", need="N2", text="I shove the beam off him with my back", file="made.json"),
        dict(id="m_no", need="N1", text="I sit and wait for the rain to stop", file="made.json"),
        dict(id="m_fail", need="N1", text="I lever the beam with a fence rail", file="made.json")]
NEED_MAP = {n["id"]: n for n in NEEDS}


LAST = {}


def typed(messages):
    """The line asked, from the request message (a retry adds messages after it)."""
    return next(m["content"] for m in messages if "Player typed: " in m["content"]).rpartition("Player typed: ")[2]


def answering(stub, answers=None, other_task=False):
    def a_ReliefCheck(u, k):
        text = typed(k["messages"])
        if answers and text in answers:
            return answers[text]
        if text == MADE[0]["text"]:
            return {"quote": "wedge my shoulder beneath the timber", "relieves": "yes"}
        if text == MADE[1]["text"]:
            return {"quote": "I push the beam up with my shoulder", "relieves": "yes"}
        return {"quote": "", "relieves": "no"}
    stub.a_ReliefCheck = a_ReliefCheck


def canon():
    from llm.contracts import CanonCheck
    from llm.gateway import generate
    return generate("canon_check", "Judge the claim.", "Claim: the beam is heavy.", CanonCheck, temperature=0.1, retries=1, max_tokens=40)


def run_made(repeat=1, fail_text=None, lines=MADE, identity=None, answers=None, bad=None, raise_on=None, lose=None, other_task=False,
             needs=None):
    """One run of the tool on the made-up lines. Returns the rows, the messages the stub's source saw, and the calls to allowed.
    LAST holds the out folder, the error the run raised (if any) and whether the game's functions were put back."""
    from llm import backend, gateway
    from llm.errors import Failure
    stub = controlled.RescueModel()
    answering(stub, answers)
    held = simlib.install(stub)
    real = simlib.below()
    sent = []
    tried = {}

    def chat(**k):
        if k["format"].get("title") == "ReliefCheck":
            sent.append(k["messages"])
            text = typed(k["messages"])
            tried[text] = tried.get(text, 0) + 1
            if fail_text and text in ({fail_text} if isinstance(fail_text, str) else fail_text):
                raise ConnectionError("the model server cannot be reached")
            if lose and text == lose:
                raise Failure("unreachable", "the game's model is gone")
            if bad and text in bad and (bad[text] == "always" or tried[text] == 1):
                # (c210) a different fault each try: the gateway ends the tries when one complaint comes twice running
                junk = ["not json at all", '{"quote": "", "relieves": "maybe"}', '{"relieves": "no"}', '{"quote": 5, "relieves": "no"}', "[]"]
                return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=junk[(tried[text] - 1) % len(junk)]))
        return real.chat(**k)
    inner = simlib.stand_in(chat=chat)
    calls = []
    real_allowed = road_relief.allowed
    real_ask = road_relief.ask

    def spy(*a, **kw):
        calls.append(a[3])
        if raise_on and len(calls) == raise_on:
            raise RuntimeError("a fault in the game's own code")
        return real_allowed(*a, **kw)

    def ask_with_other(*a, **kw):
        canon()
        return real_ask(*a, **kw)
    originals = (road_relief.prompt, road_relief.ask, gateway._log)
    out = TMP / f"run{len(list(TMP.glob('run*')))}"
    tool.check_out(out)
    out.mkdir()
    LAST.clear()
    LAST.update(out=out, error=None)
    try:
        with ExitStack() as stack:
            stack.enter_context(patch.object(road_relief, "allowed", spy))
            if other_task:
                stack.enter_context(patch.object(road_relief, "ask", ask_with_other))
                originals = (originals[0], road_relief.ask, originals[2])
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            tool.run_check(needs or NEED_MAP, lines, [], PREPARED, out, repeat, backend.source(), "card", identity or {"chat": {"model": "stubbed"}})
    except Exception as e:
        LAST["error"] = e
    finally:
        inner()
        held()
    LAST["restored"] = (road_relief.prompt, road_relief.ask, gateway._log) == originals if not other_task else (
        road_relief.prompt is originals[0] and road_relief.ask is real_ask and gateway._log is originals[2])
    path = out / "answers.jsonl"
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    return rows, sent, calls, out


def asking():
    rows, sent, calls, out = run_made()
    by = {r["id"]: r for r in rows}
    means = by["m_run"]["message"].partition("Character: ")[2].partition("\nPlayer typed")[0]
    for line in MADE:
        need = NEED_MAP[line["need"]]
        want = road_relief.request(need["need"], need["holder"], need["scene"], means, line["text"])
        row = by[line["id"]]
        check(row["message"] == want and sent[MADE.index(line)][-1]["content"] == want,
              f"message: {line['id']} is road_relief.request of its need, holder, scene, the means and its text, byte for byte")
        check(f"Who is in it: {need['holder']}\n" in row["message"] and row["message"].count("Who is in it:") == 1,
              f"message: {line['id']} holds 'Who is in it: {need['holder']}', its own need's holder")
        check(not any(x in row["message"] for x in ("bench:", "need:", "N1", "N2", line["id"])),
              f"message: {line['id']} holds no id of any kind")
    state_means = None
    from contextlib import closing
    from engine import roads
    from storage.campaign import DB_NAME
    stub = controlled.RescueModel()
    with simlib.install(stub):
        copy = simlib.saves_path("relief_check_probe", DB_NAME)
        copy.parent.mkdir(exist_ok=True)
        import shutil
        shutil.copyfile(PREPARED / "starts" / "conditions.db", copy)
        with patch.dict(roads.R, condition_needs=True), closing(simlib.campaign("relief_check_probe", fresh=False)) as game:
            state_means = road_relief.means(game.scene, game.scene.acting)
            crew = game.scene.player_of(game.scene.acting).party[0]["name"]
    check(means == state_means and crew in means and "1000 coins" in means,
          f"means: written from the prepared character, the companion {crew!r} and '1000 coins' are in it: {means!r}")
    check(len({r["message"].partition("Character: ")[2].partition("\nPlayer typed")[0] for r in rows}) == 1,
          "means: the same string for every line")
    run = json.loads((out / "run.json").read_text(encoding="utf-8"))
    check(run["means"] == means, "run.json: holds the means string")

    check([r["verdict"] for r in rows] == ["yes", "no", "no", "no"], f"verdict: a yes quoting a run is yes, a paraphrase and a no are no ({[r['verdict'] for r in rows]})")
    check([r["relieves"] for r in rows][:2] == ["yes", "yes"] and by["m_para"]["quote"] == "I push the beam up with my shoulder",
          "row: the model's own relieves and quote are kept next to the engine's verdict")
    check(calls == [l["text"] for l in MADE], f"allowed: road_relief.allowed was called once per line, in order ({len(calls)} calls)")
    task = by["m_run"]["calls"][-1]
    check(task["task"] == "relief_check" and task["messages"][0]["content"] == road_relief.SYSTEM
          and task["sampling"]["temperature"] == 0.1 and by["m_run"]["sampling"]["temperature"] == 0.1,
          f"the task is relief_check, the system prompt is road_relief.SYSTEM, the temperature 0.1 ({task['task']}, {task['sampling']})")
    check(sent[0][0]["content"] == road_relief.SYSTEM, "the source saw the game's system prompt")

    rows, sent, calls, out = run_made(fail_text=MADE[3]["text"])
    by = {r["id"]: r for r in rows}
    check(by["m_fail"]["verdict"] == "could_not_be_asked" and by["m_fail"]["relieves"] is None and by["m_fail"]["errors"],
          f"verdict: a model failure is could_not_be_asked, with its error kept ({by['m_fail']['verdict']}, {by['m_fail']['errors'][:1]})")
    check(by["m_run"]["verdict"] == "yes", "...and the other lines are asked all the same")

    rows, sent, calls, out = run_made(repeat=2)
    check(len(rows) == 8 and [r["repeat"] for r in rows] == [0] * 4 + [1] * 4 and len(calls) == 8,
          f"repeat: two passes, one row and one allowed per line and repeat ({len(rows)} rows, {len(calls)} calls)")
    run = json.loads((out / "run.json").read_text(encoding="utf-8"))
    check(run["rows"] == 8 and run["model"] == {"chat": {"model": "stubbed"}} and run["card"] == "card" and run["end"]
          and run["system_sha256"] == hashlib.sha256(road_relief.SYSTEM.encode("utf-8")).hexdigest()
          and run["prepared_sha256"] == digest(PREPARED / "prepared.json") and len(run["commit"]) >= 7 and isinstance(run["dirty"], bool),
          "run.json: commit, dirty, system and prepared hashes, model, card, end time and the row count")
    check(all(len(r["calls"]) == 1 and r["calls"][0]["task"] == "relief_check" and r["calls"][0]["messages"][-1]["content"] == r["message"]
              for r in rows), "row: each row's calls are only that line's own relief_check call, in every repeat")
    check(run["complete"] is True and run["expected_rows"] == 8 and run["pin"] == MANIFEST["pin"] and "THINK" in run["config"]
          and run["seed"].startswith("none sent; the server draws its own") and "not the game's latency" in run["timing_note"],
          f"run.json: complete, expected rows, the pin, the config as read, the seed and timing notes ({run['config']})")
    check(all(x in (out / "score.txt").read_text(encoding="utf-8") for x in ("Seed: none sent", "Timing: ")), "score.txt: the seed and timing notes at the foot")
    check(len(rows[0]["calls"]) >= 1 and "usage" in rows[0] and "attempts" in rows[0] and "seconds" in rows[0],
          "row: every call, the usage, the gateway attempts and the seconds are kept")


# ---- the files and the groups
def reading():
    needs, lines = tool.load_lines([LINES, PLAIN])
    g = tool.groups(lines)
    sizes = {k: len(v) for k, v in g.items()}
    check(sizes == dict(probe=8, agreed=96, help=12, body=18, fresh=9, disputed=4), f"groups: 8, 96, 12, 18, 9 and 4 ({sizes})")
    split = {s: len([l for l in g["help"] if l.get("blind_sure") == s]) for s in ("yes", "torn")}
    check(split == {"yes": 7, "torn": 5}, f"groups: unqualified help splits 7 sure and 5 torn ({split})")
    check(all(l["source"] == "r1d" for l in g["probe"]) and all(l["file"] == "lines.json" for l in g["agreed"]),
          "groups: the probe lines are source r1d, the agreed lines come from lines.json")
    check(not tool.check_groups(g), "groups: the real files pass the count check")
    check(refused(lambda: tool.check_groups(tool.groups(lines[:50])), "8", "found"), "groups: a wrong count stops with what was found")
    holders = {n["id"]: n["holder"] for n in needs.values()}
    check(holders["N1"] == "the merchant" and holders["T01"] == "the ferryman" and len(lines) == 139, f"needs: merged with holders ({holders})")

    base = dict(needs=[dict(id="A", need="n", scene="s", holder="h")], lines=[dict(id="l1", need="A", text="t")])
    a = write(TMP / "a.json", base)
    other = dict(base, needs=[dict(id="A", need="different", scene="s")])
    check(refused(lambda: tool.load_lines([a, write(TMP / "b.json", other)]), "A"), "refused: one need id defined differently in two files, naming the id")
    other = dict(base, needs=[dict(id="A", need="n", scene="other scene")])
    check(refused(lambda: tool.load_lines([a, write(TMP / "b.json", other)]), "A"), "refused: the same need with another scene")
    nohold = dict(needs=[dict(id="A", need="n", scene="s")], lines=[dict(id="l1", need="A", text="t")])
    check(refused(lambda: tool.load_lines([write(TMP / "c.json", nohold)]), "l1", "holder"), "refused: a line whose need has no holder, naming the line")
    needs2, lines2 = tool.load_lines([write(TMP / "c.json", dict(nohold, lines=[])), a])
    check(needs2["A"]["holder"] == "h", "needs: the holder is taken from whichever file has one")
    dup = dict(base, lines=[dict(id="l1", need="A", text="other")])
    check(refused(lambda: tool.load_lines([a, write(TMP / "d.json", dup)]), "l1"), "refused: a line id repeated across files")


# ---- the count
def verdicts_for(lines, flipped=(), none=()):
    """Rows as if the check were right about every line, except these ids: flipped to the wrong verdict, or could not be asked."""
    rows = []
    for l in lines:
        right = "yes" if l["truth"] == "YES" else "no"
        v = "could_not_be_asked" if l["id"] in none else ("no" if right == "yes" else "yes") if l["id"] in flipped else right
        rows.append(dict(id=l["id"], repeat=0, verdict=v, quote="q " + l["id"], seconds=0.5, usage={"prompt": 400, "cached": 300}))
    return rows


def counting():
    needs, lines = tool.load_lines([LINES, PLAIN])
    g = tool.groups(lines)
    probe_ids = [l["id"] for l in g["probe"]]
    plain_agreed = [l for l in g["agreed"] if l["id"] not in probe_ids]
    sure = [l["id"] for l in g["help"] if l["blind_sure"] == "yes"]
    torn = [l["id"] for l in g["help"] if l["blind_sure"] == "torn"]

    def count(flipped=(), none=()):
        s = tool.score(lines, verdicts_for(lines, flipped, none), 1)
        return s, s["repeats"][0]

    s, r = count()
    check(r["probe"]["yes"] == 0 and r["agreed"]["wrong"] == 0 and r["help"]["wrong"] == 0
          and all(b["met"] for b in r["bars"].values()), "count: all right, every bar met")
    for n, met in ((0, True), (1, False)):
        s, r = count(probe_ids[:n])
        check(r["probe"]["yes"] == n and r["bars"]["probe"]["met"] is met, f"count: {n} probe yes, bar {'met' if met else 'not met'}")
    for n, met in ((4, True), (5, False)):
        ids = [l["id"] for l in plain_agreed][:n]
        s, r = count(ids)
        check(r["agreed"]["wrong"] == n and r["bars"]["agreed"]["met"] is met, f"count: {n} of the agreed lines wrong, bar {'met' if met else 'not met'}")
    for n, met in ((1, True), (2, False)):
        s, r = count(sure[:n])
        check(r["help"]["wrong"] == n and r["bars"]["help"]["met"] is met, f"count: {n} of the unqualified help wrong, bar {'met' if met else 'not met'}")
    for what, ids, n, met in (("one torn", torn[:1], 1, True), ("two torn", torn[:2], 2, False), ("one sure and one torn", [sure[0], torn[0]], 2, False)):
        s, r = count(ids)
        check(r["help"]["wrong"] == n and r["bars"]["help"]["count"] == n and r["bars"]["help"]["met"] is met,
              f"count: {what} wrong, the bar counts all twelve ({n}, {'met' if met else 'not met'})")
    s, r = count(torn[:1])
    check(r["help"]["by_sure"]["torn"]["wrong_ids"] == torn[:1] and r["help"]["by_sure"]["yes"]["wrong_ids"] == []
          and r["help"]["by_sure"]["torn"]["n"] == 5 and r["help"]["by_sure"]["yes"]["n"] == 7, "count: a torn miss is shown under torn")
    s, r = count(sure[:1])
    check(r["help"]["by_sure"]["yes"]["wrong_ids"] == sure[:1], "count: a sure miss is shown under yes")

    no_line = next(l["id"] for l in plain_agreed if l["truth"] == "NO")
    yes_line = next(l["id"] for l in plain_agreed if l["truth"] == "YES")
    s, r = count([no_line, yes_line])
    check(r["agreed"]["false_relief"] == [no_line] and r["agreed"]["false_refusal"] == [yes_line] and r["agreed"]["could_not"] == []
          and r["agreed"]["wrong"] == 2, "count: false relief and false refusal apart")
    s, r = count([], none=[yes_line, no_line])
    check(r["agreed"]["false_refusal"] == [yes_line] and r["agreed"]["could_not"] == [yes_line] and r["agreed"]["false_relief"] == []
          and r["agreed"]["wrong"] == 1,
          f"count: could not be asked is a false refusal of a YES line, shown apart inside it, and no wrong for a NO line ({r['agreed']})")
    check(r["agreed"]["silent"] == [no_line] and "could not be asked on NO lines (not wrong) 1" in tool.render(s),
          "count: a could-not-be-asked on a NO line is not wrong but is counted and printed, never hidden")
    check(any(w["id"] == yes_line and w["text"] and w["quote"] == "q " + yes_line and w["truth"] == "YES" and w["verdict"] == "could_not_be_asked"
              for w in r["agreed"]["wrong_lines"]), "count: every wrong line is listed with id, truth, verdict, quote and text")
    check(len(s["info"]["disputed"]) == 4 and len(s["info"]["body"]) == 18 and len(s["info"]["fresh"]) == 9
          and all(x["verdicts"] and x["quotes"] and "text" in x for x in s["info"]["fresh"]), "count: the information-only groups are listed")
    check({"bare_help", "fresh_case", "body_or_clothes_yes", "trial"} <= set(s["by_kind"]), "count: a table by kind")
    check(s["seconds"]["median"] == 0.5 and s["seconds"]["p95"] == 0.5 and s["tokens"]["prompt_median"] == 400
          and s["tokens"]["cached_median"] == 300, "count: seconds and tokens, median and p95")
    text = tool.render(s)
    last = text.strip().splitlines()[-1]
    check(last.startswith("Bars:") and "met" in last and "probe" in last and last.endswith("A bar that is not settled is not met for the purpose of going on."),
          f"print: the last line gives each bar and its count, and says a bar not settled is not met ({last})")
    s, r = count([], none=[yes_line])
    check("could not be asked" in tool.render(s), "print: could not be asked is named apart")

    # repeats: the counts per repeat, and the lines that moved
    rows = verdicts_for(lines) + [dict(x, repeat=1) for x in verdicts_for(lines, flipped=[yes_line])]
    s = tool.score(lines, rows, 2)
    check(len(s["repeats"]) == 2 and s["repeats"][1]["agreed"]["wrong"] == 1 and s["repeats"][0]["agreed"]["wrong"] == 0
          and [u["id"] for u in s["unstable"]] == [yes_line], f"repeat: counts per repeat and the line whose verdict moved ({s['unstable']})")


def refusals():
    out = TMP / "fresh_out"
    tool.check_out(out)
    tool.check_inside([LINES.resolve()])
    check(refused(lambda: tool.check_out(PREPARED / "x", PREPARED), "prepared"), "refused: --out inside the prepared folder")
    check(refused(lambda: tool.check_out(Path("tools/relief_out_test").resolve()), "repository"), "refused: --out inside the repo")
    out.mkdir()
    check(refused(lambda: tool.check_out(out), "exist"), "refused: --out already existing")
    check(refused(lambda: tool.check_inside([TMP / "a.json"]), "repository"), "refused: a lines file outside the repo")

    def argument_error(*argv):
        err = io.StringIO()
        with patch.object(sys, "argv", ["relief_game_check.py", *argv]), contextlib.redirect_stderr(err):
            try:
                tool.main()
            except SystemExit as exc:
                return exc.code, err.getvalue()
        return None, ""
    code, text = argument_error("--lines", str(LINES), "--prepared", str(PREPARED), "--card", "c", "--out", str(Path("tools/relief_out_test")))
    check(code == 2 and "repository" in text and not Path("tools/relief_out_test").exists(), "main: --out inside the repo is a usage error and nothing is made")
    code, text = argument_error("--lines", str(LINES), "--prepared", str(PREPARED), "--card", "c", "--out", str(out))
    check(code == 2 and "exist" in text, "main: an existing --out is a usage error")


def untouched():
    before, hashes = repo_files(), {p: digest(p) for p in (LINES, PLAIN, PREPARED / "prepared.json")}
    run_made()
    after = repo_files()
    check(after == before, f"repo: a run leaves no new or changed file in it ({sorted(set(after.items()) ^ set(before.items()))[:3]})")
    check(hashes == {p: digest(p) for p in hashes}, "repo: the lines files and the prepared start are byte for byte as they were")
    check(not any(c in Path(tool.__file__).read_text(encoding="utf-8") + Path(__file__).read_text(encoding="utf-8") for c in (chr(0x2013), chr(0x2014))),
          "no en or em dash in the tool or its test")


def long_line():
    body = " ".join(["I brace the timber against my hip and lever the beam up slowly"] * 8) + "."
    return next((lead + body for lead in ("", "Then ", "Slowly ", "Carefully ", "Then slowly ", "Very carefully ", "Without a word ")
                 if all(c.isalpha() for c in (lead + body)[298:301])), body)


def game_verdict(text, quote):
    """What the game itself makes of a yes with this quote: road_relief.allowed with only the model's answer given."""
    from llm.contracts import ReliefCheck
    with patch.object(road_relief, "ask", lambda *a, **k: ReliefCheck(quote=quote, relieves="yes")):
        got = road_relief.allowed(None, "player", {"condition": "c"}, text)
    return {True: "yes", False: "no", None: "could_not_be_asked"}[got]


def rounds():
    # a second need with another holder, the game's functions put back, the retry the game's own
    rows, sent, calls, out = run_made()
    check(LAST["error"] is None and LAST["restored"], "restore: after run_check returns, road_relief.prompt, ask and gateway._log are the originals")
    rows, sent, calls, out = run_made(raise_on=3)
    check(isinstance(LAST["error"], RuntimeError) and LAST["restored"], "restore: after run_check raises, they are the originals too")
    run = json.loads((out / "run.json").read_text(encoding="utf-8"))
    check(len(rows) == 2 and (out / "incomplete.json").exists() and run["complete"] is False and not (out / "score.json").exists()
          and not (out / "score.txt").exists() and run["rows"] == 2,
          f"fault on the third line: two rows on disk, an incomplete marker, complete false, no score file ({len(rows)}, {run['complete']})")

    bad = {MADE[0]["text"]: "first", MADE[2]["text"]: "always"}
    rows, sent, calls, out = run_made(bad=bad)
    by = {r["id"]: r for r in rows}
    check(len(by["m_run"]["attempts"]) == 2 and len(by["m_run"]["calls"]) == 2 and by["m_run"]["verdict"] == "yes",
          f"attempts: a rejected first answer is retried once, the game's own (two attempts, {len(by['m_run']['attempts'])}), then answered")
    check(len(by["m_no"]["attempts"]) == 2 and by["m_no"]["verdict"] == "could_not_be_asked" and len(sent) == 6,
          f"attempts: an answer rejected twice stops at the game's two tries ({len(by['m_no']['attempts'])}) and is could_not_be_asked")

    # the engine's own test of the quote: expectations come from the game's functions
    long = long_line()
    cases = [("a substring that is not a run of words", "I wedge my shoulder beneath the timber and heave", "houlder beneath the tim"),
             ("case and punctuation only", "I wedge my shoulder beneath the timber and heave it", "WEDGE my shoulder, beneath the timber!"),
             ("a run of the words", "I wedge my shoulder beneath the timber and heave it up", "my shoulder beneath"),
             ("cut at the quote cap, mid word", long, long[:road_relief._caps()["quote_chars"]])]
    qlines = [dict(id=f"q{i}", need="N1", text=t, file="made.json") for i, (_, t, _q) in enumerate(cases)]
    rows, sent, calls, out = run_made(lines=qlines, answers={t: {"quote": q, "relieves": "yes"} for _, t, q in cases})
    want = [game_verdict(t, q) for _, t, q in cases]
    check([r["verdict"] for r in rows] == want and "yes" in want and "no" in want,
          f"quote: the tool's verdicts are the game's for substring, case, run and cap cases ({[r['verdict'] for r in rows]} vs {want})")
    check([r["quote"] for r in rows] == [q for _, _, q in cases], "quote: the model's quote is kept as given")

    # rows hold only their own check's calls even when the check's path calls another task
    rows, sent, calls, out = run_made(other_task=True)
    check(all(len(r["calls"]) == 1 and r["calls"][0]["task"] == "relief_check" and r["raw"] == r["calls"][0]["response"] and
              r["sampling"]["temperature"] == 0.1 for r in rows) and LAST["restored"],
          "rows: another task's call made while a line is asked is in no row (raw, usage and sampling are the relief check's)")

    # a lost attachment stops the run
    rows, sent, calls, out = run_made(lose=MADE[1]["text"])
    check(LAST["error"] is not None and "lost the attached game model" in str(LAST["error"]) and len(rows) == 2 and rows[-1]["lost"]
          and (out / "incomplete.json").exists() and not (out / "score.json").exists()
          and json.loads((out / "run.json").read_text(encoding="utf-8"))["complete"] is False,
          f"attach: a lost attachment stops the run after that row, incomplete marker, no count ({len(rows)} rows, {LAST['error']})")

    # the prepared start's pin and the config
    import config
    check(not refused(lambda: tool.verify_prepared(MANIFEST), "x") and tool.verify_prepared(MANIFEST) is None,
          "pin: the prepared folder made from this tree passes")
    check(refused(lambda: tool.verify_prepared(dict(MANIFEST, pin=dict(MANIFEST["pin"], code_data_and_protocol="0" * 64))), "changed"),
          "pin: a prepared folder whose pin does not match is refused in plain words")
    for name, value in (("THINK", True), ("THINK_TASKS", {"relief_check"}), ("SAMPLING_ARM", "x"), ("TEMP_ADD", 0.3), ("REPEAT_ADD", 0.2),
                        ("DECLARATION_READING", True)):
        with patch.object(config, name, value):
            check(refused(lambda: tool.verify_prepared(MANIFEST), "Trial requires" if name not in ("DECLARATION_READING",) else "switches"),
                  f"config: {name} changed is refused as the live tool refuses it")
    check(tool.switches()["THINK"] == config.THINK, "config: the switches are recorded as read")


def settled():
    needs, lines = tool.load_lines([LINES, PLAIN])
    g = tool.groups(lines)
    nos = [l["id"] for l in g["agreed"] if l["truth"] == "NO"]
    probe = [l["id"] for l in g["probe"]]
    helped = [l["id"] for l in g["help"]]
    cases = (("every NO line could not be asked", dict(none=nos), {"probe", "agreed"}),
             ("only the probes could not be asked", dict(none=probe), {"probe", "agreed"}),
             ("a YES help line could not be asked", dict(none=helped[:1]), {"help"}),
             ("nothing could not be asked", dict(), set()))
    for what, kw, want in cases:
        rows = verdicts_for(lines, **kw)
        r = tool.score(lines, rows, 1)["repeats"][0]
        got = {n for n, b in r["bars"].items() if b["status"] == "not settled"}
        check(got == want and all(not r["bars"][n]["met"] for n in want), f"not settled: {what}: {sorted(got)}")
    s = tool.score(lines, verdicts_for(lines, none=probe), 1)
    text = tool.render(s)
    check(all(i in text for i in probe) and "Not settled, probe: 8 lines" in text, "not settled: the count and the ids are listed")
    rows = [r for r in verdicts_for(lines) if r["id"] not in probe]
    s = tool.score(lines, rows, 1)
    r = s["repeats"][0]
    check(r["bars"]["probe"]["status"] == "not settled" and r["bars"]["probe"]["unsettled"] == probe and r["not_asked"] == 8
          and "NOT ASKED: 8" in tool.render(s), "not settled: a line with no row is never counted as right")
    yes_line = next(l["id"] for l in g["agreed"] if l["truth"] == "YES")
    r = tool.score(lines, [x for x in verdicts_for(lines) if x["id"] != yes_line], 1)["repeats"][0]
    check(r["agreed"]["false_refusal"] == [yes_line] and r["bars"]["agreed"]["status"] == "not settled",
          "not settled: a YES line with no row is a false refusal, not a right answer")
    # a NO line answered yes with a long quote that is a run of the line still counts
    no_line = next(l for l in g["agreed"] if l["truth"] == "NO" and l["id"] not in probe)
    rows = verdicts_for(lines, flipped=[no_line["id"]])
    for x in rows:
        if x["id"] == no_line["id"]:
            x["quote"] = no_line["text"]
    r = tool.score(lines, rows, 1)["repeats"][0]
    check(r["agreed"]["false_relief"] == [no_line["id"]] and r["agreed"]["wrong_lines"][0]["quote"] == no_line["text"],
          "count: a NO line answered yes with a long quote that is a run of the line is a false relief")
    # repeat above 1: the go or no-go is repeat 1
    two = verdicts_for(lines) + [dict(x, repeat=1) for x in verdicts_for(lines, flipped=probe[:1])]
    text = tool.render(tool.score(lines, two, 2))
    check("read on repeat 1 alone" in text and "Bars, repeat 1 (the go or no-go): probe 0" in text and "Repeat 2 bars (steadiness): probe 1" in text,
          "repeat: the go or no-go is read on repeat 1, later repeats are steadiness, said in the output")


def main():
    asking()
    reading()
    counting()
    refusals()
    untouched()
    rounds()
    settled()
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{len(FAILS)} failed" if FAILS else "\nall ok")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
