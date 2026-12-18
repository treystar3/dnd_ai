"""(f794) The measuring tools read a plain-text answer (docs/design/36_b3_plain_prose.md, its row f794). With the switch on, a
narration task's answer is the bare passage: the call log and the audit are told the call was plain (the row's `plain`, the page's
`text` fence), and every tool that reads a logged or recorded answer reads it through one reader, llm/plain.py read, so the prose
measure, the acceptance table, the consistency table, the training data and the card's re-timing read a plain answer as they read
a JSON one. With the switch off nothing moves: a row gains no key, a page keeps its `json` fence and its re-indent, a re-timed
body keeps its keys in their order.
The case that found it: the prose measure read a plain passage as no prose, so the on arm would score as empty. Second cases of
the kind: the consistency table, the training data, the audit page, the re-timed request, and a wrapper of the call log.
Run: python tools/sim/plain_read_794_test.py"""
import ast
import json
import shutil
import sys
import tempfile
import types
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1)
simlib.install(stub)
sys.path.insert(0, "tools")

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else str(x)[:400])
    if not ok:
        bad.append(n)


import config                                                   # noqa: E402
from llm import audit, backend, gateway, plain                  # noqa: E402
from llm.contracts import Narration                             # noqa: E402
from llm.sampling import Sampling                               # noqa: E402
from pydantic import BaseModel                                  # noqa: E402
from scenes import world_prompts                                # noqa: E402
import latency                                                  # noqa: E402
import lora_dataset                                             # noqa: E402
import prose_measure as pm                                      # noqa: E402

SCRATCH = Path(tempfile.mkdtemp(prefix="plain_read_794_")).resolve()
audit.FOLDER = SCRATCH / "audit"                                 # the call log and the audit here, never in the project's logs/
for key, fn in (("LOG_PATH", "llm_calls.jsonl"), ("TURN_LOG_PATH", "turns.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl"), ("CRASH_LOG_PATH", "crash.log")):
    setattr(config, key, str(SCRATCH / "logs" / fn))
audit._path = None; audit._count = 0; audit._system_seen.clear(); audit._first_attempt.clear(); audit._full = False
config.AUDIT_LOG = True
LOG = Path(config.LOG_PATH)
SYSTEM = world_prompts.NARRATOR_SYSTEM
PASSAGES = ["You stand at the edge of the square, rain on the cobbles.", "The gate creaks open and a cart rolls through the mud.",
            "Smoke hangs over the smithy; the hammer has gone quiet."]


def rows_now() -> list[dict]:
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()] if LOG.exists() else []


def pages_now() -> list[str]:
    p = audit.path()
    return p.read_text(encoding="utf-8").split("\n## #")[1:] if p.exists() else []


def answer_with(script):
    """A stand-in that answers in turn: a string (stop), ("length", text) cut off, or an exception raised."""
    def chat(**k):
        a = script.pop(0) if script else "You look around."
        if isinstance(a, BaseException):
            raise a
        finish, text = a if isinstance(a, tuple) else ("stop", a)
        return types.SimpleNamespace(done_reason=finish, message=types.SimpleNamespace(content=text))
    return chat


def ask(script, task="narrate", schema=Narration, on=True, retries=2):
    """One call through the gateway; the call log's rows and the audit's pages it wrote."""
    r0, p0 = len(rows_now()), len(pages_now())
    held = simlib.stand_in(chat=answer_with(list(script)))
    plain.RULES["plain_text"] = sorted(plain.RULES["can_be_plain"]) if on else []
    try:
        out = gateway.generate(task, SYSTEM, "GAME EVENT: the player looks around.", schema, retries=retries)
    except Exception as e:
        out = e
    finally:
        plain.RULES["plain_text"] = []
        held()
    return out, rows_now()[r0:], pages_now()[p0:]


# ---- the call log and the audit with the switch off: nothing moves
JSON_ANSWER = json.dumps({"text": PASSAGES[0]})
out, rows, pages = ask([JSON_ANSWER], on=False)
check("off: a call-log row has no plain key", len(rows) == 1 and "plain" not in rows[0], rows)
check("...and its audit page fences the answer json, re-indented as before", len(pages) == 1
      and "**Answer:**\n\n```json\n" + json.dumps(json.loads(JSON_ANSWER), ensure_ascii=False, indent=2) + "\n```\n" in pages[0], pages[-1:])

# ---- with the switch on, a plain call is marked, and the next JSON call is not
out, rows, pages = ask([PASSAGES[0]])
check("on: a narrate call's row carries plain: text", isinstance(out, Narration) and len(rows) == 1 and rows[0].get("plain") == "text", rows)
check("...and its audit page fences the passage text", len(pages) == 1 and "**Answer:**\n\n```text\n" + PASSAGES[0] + "\n```\n" in pages[0], pages[-1:])


class Phrasing(BaseModel):
    text: str


out, rows, pages = ask([json.dumps({"text": "a plain phrase"})], schema=Phrasing)
check("...and the next call, a narrate asked with another contract (JSON), carries none", len(rows) == 1 and "plain" not in rows[0]
      and "```json\n" in pages[0], rows)

# ---- every try is marked, not only the one taken
tree = ast.parse(Path("llm/gateway.py").read_text(encoding="utf-8"))
gen = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_generate")
logs = [c for c in ast.walk(gen) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "_log"]
recs = [c for c in ast.walk(gen) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "record"
        and isinstance(c.func.value, ast.Name) and c.func.value.id == "audit"]
marked = lambda calls: [c.lineno for c in calls if not any(k.arg == "plain" for k in c.keywords)]
check("every call of _log in _generate passes plain= (six: failed, full slot, thought out, cut off, taken, sent back)",
      len(logs) == 6 and not marked(logs), (len(logs), marked(logs)))
check("...and every call of audit.record", len(recs) == 6 and not marked(recs), (len(recs), marked(recs)))

LABEL = "Here is the narration: You walk in."
SHAPE = plain.shape_problem(LABEL)
out, rows, pages = ask([LABEL, PASSAGES[1]])
check("a try sent back for its shape carries the mark, in its row and its page", len(rows) == 2 and rows[0].get("error") == SHAPE
      and rows[0].get("plain") == "text" and "```text\n" + LABEL + "\n```" in pages[0], rows)
out, rows, pages = ask([("length", "You walk in and the"), PASSAGES[1]])
check("...so does a try cut off", len(rows) == 2 and rows[0].get("error") and rows[0].get("plain") == "text" and "```text\n" in pages[0], rows)
out, rows, pages = ask([ConnectionError("the server went away"), PASSAGES[1]])
check("...and a call that failed", rows and rows[0].get("error") and rows[0].get("plain") == "text" and "```text\n(no answer)\n```" in pages[0], rows)

# ---- a passage is shown as written, even one that parses as JSON
out, rows, pages = ask(["1.50", PASSAGES[1]])
check("a plain answer that parses as JSON (one number) is shown as written in the audit", pages and "```text\n1.50\n```" in pages[0], pages[:1])

# ---- the prose measure reads a plain call log and a plain recording as the same log written as JSON
TASKS = ["narrate", "combat_opening", "combat_narrate", "combat_aftermath", "narrate"]
TEXTS = [PASSAGES[0], "Steel rings in the clearing as the wolf circles.", "You cut low and the wolf yelps. [h1]",
         "The clearing falls still; the wolf lies in the bracken.", PASSAGES[2]]
log_json, log_plain, rec_plain = SCRATCH / "json.jsonl", SCRATCH / "plain.jsonl", SCRATCH / "recorded_rows.jsonl"
log_json.write_text("".join(json.dumps({"task": t, "attempt": 0, "raw": json.dumps({"text": x}), "error": None}) + "\n" for t, x in zip(TASKS, TEXTS)),
                    encoding="utf-8")
log_plain.write_text("".join(json.dumps({"task": t, "attempt": 0, "raw": x, "error": None, "plain": "text"}) + "\n" for t, x in zip(TASKS, TEXTS)),
                     encoding="utf-8")
req = backend.ChatRequest(messages=[{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], schema=Narration,
                          sampling=Sampling(temperature=0.7), max_tokens=300, plain="text")
rec_plain.write_text("".join(json.dumps({"i": i, "input": i, "kind": "chat", "title": "Narration", "task": t, "request": backend.neutral_request(req),
                                         "answer": x, "finish": "stop", "usage": {}}) + "\n" for i, (t, x) in enumerate(zip(TASKS, TEXTS))), encoding="utf-8")
want = pm.load([str(log_json)])
check("the prose measure reads a plain call log's passages as the same log written as JSON", want and pm.load([str(log_plain)]) == want,
      pm.load([str(log_plain)]))
check("...and a recording's rows with request.plain", pm.load([str(rec_plain)]) == want, pm.load([str(rec_plain)]))
check("...and splits the fights the same way", pm.load_fights([str(log_plain)]) == pm.load_fights([str(log_json)]) != [],
      pm.load_fights([str(log_plain)]))
read = getattr(plain, "read", lambda *a: "no plain.read")
check("plain.read: a JSON answer as its fields, a plain one as its field, nothing else as nothing",
      read(JSON_ANSWER) == {"text": PASSAGES[0]} and read(" A passage. ", "text") == {"text": "A passage."}
      and read("A passage.") == {} and read(None) == {} and read("[1]") == {} and read({"a": 1}, "text") == {"a": 1})

# ---- the acceptance table counts plain first tries and shape send-backs
acc_log = SCRATCH / "acc" / "llm_calls.jsonl"
acc_log.parent.mkdir(parents=True)
acc_rows = [{"task": "narrate", "attempt": 0, "raw": LABEL, "error": SHAPE, "plain": "text"},
            {"task": "narrate", "attempt": 1, "raw": PASSAGES[0], "error": None, "plain": "text"},
            {"task": "narrate", "attempt": 0, "raw": PASSAGES[1], "error": None, "plain": "text"},
            {"task": "narrate", "attempt": 0, "raw": "```\nx\n```", "error": plain.shape_problem("```\nx\n```"), "plain": "text", "relaxed": True},
            {"task": "narrate", "attempt": 0, "raw": JSON_ANSWER, "error": None}]
acc_log.write_text("".join(json.dumps(r) + "\n" for r in acc_rows), encoding="utf-8")
acc = pm.acceptance([str(acc_log)])["narrate"]
check("acceptance counts a plain first try under plain (a relaxed last try is no new call)", acc.get("plain") == 2 and acc["calls"] == 3, acc)
check("...and a row whose error is a shapes reason under that reason", acc.get("shape") == {SHAPE: 1, plain.shape_problem("```\nx\n```"): 1}, acc)
table = pm.acceptance_table(pm.acceptance([str(acc_log)]))
head = [c.strip() for c in table[0].strip("|").split("|")]
check("the table's two columns stand before name errors, and its last cell is still names mended",
      "as plain text" in head and "sent back for its shape" in head and head.index("sent back for its shape") < head.index("name errors")
      and head[-1] == "names mended" and len(table[2].strip("|").split("|")) == len(head), table)

# ---- the consistency table reads a plain row's passage
got = latency._prose([{"turn": 3, "task": "narrate", "raw": PASSAGES[2], "error": None, "plain": "text"},
                      {"turn": 4, "task": "narrate", "raw": JSON_ANSWER, "error": None}])
check("latency._prose returns the passage of a plain row, and a JSON row's as before", got == [(3, "narrate", PASSAGES[2]), (4, "narrate", PASSAGES[0])], got)

# ---- the training data leaves the plain calls out under their own reason, and keeps the JSON calls as they were
msgs = lambda s, u: [{"role": "system", "content": s}, {"role": "user", "content": u}]
SYS_J, SYS_P = "You narrate. " + plain.RULES["json_lines"][0], "You narrate. " + plain.RULES["plain_line"]
json_rows = [{"time": "2026-12-01T00:00:00", "task": "narrate", "attempt": 0, "messages": msgs(SYS_J, "PLACE: the yard"),
              "raw": json.dumps({"text": "The yard is empty. Rain falls."}), "error": None, "prompt_version": "aaaa1111.000001"},
             {"time": "2026-12-01T00:01:00", "task": "narrate", "attempt": 0, "messages": msgs(SYS_J, "PLACE: the gate"),
              "raw": '{"text": "The', "error": "cut off", "prompt_version": "aaaa1111.000001"},
             {"time": "2026-12-01T00:01:05", "task": "narrate", "attempt": 1, "messages": msgs(SYS_J, "PLACE: the gate"),
              "raw": json.dumps({"text": "The gate stands open."}), "error": None, "prompt_version": "aaaa1111.000001"}]
plain_rows = [{"time": "2026-12-02T00:00:00", "task": "narrate", "attempt": 0, "messages": msgs(SYS_P, "PLACE: the inn"),
               "raw": "The fire is low. Nobody looks up.", "error": None, "prompt_version": "bbbb2222.000001", "plain": "text"},
              {"time": "2026-12-02T00:01:00", "task": "narrate", "attempt": 0, "messages": msgs(SYS_P, "PLACE: the well"),
               "raw": LABEL, "error": SHAPE, "prompt_version": "bbbb2222.000001", "plain": "text"},
              {"time": "2026-12-02T00:01:05", "task": "narrate", "attempt": 1, "messages": msgs(SYS_P, "PLACE: the well"),
               "raw": LABEL, "error": SHAPE, "prompt_version": "bbbb2222.000001", "plain": "text"}]


def built(name, rows):
    run = SCRATCH / "lora" / name / "run"
    run.mkdir(parents=True)
    (run / "llm_calls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    out = SCRATCH / "lora" / name / "out"
    counts = lora_dataset.build([run], [], out, prompts="full", tasks=["narrate"])
    files = {str(p.relative_to(out)): p.read_text(encoding="utf-8") for p in sorted(out.rglob("*.jsonl"))}
    return counts["train"]["narrate"], files


alone, alone_files = built("json", json_rows)
mixed, mixed_files = built("mixed", json_rows + plain_rows)
check("the training data counts the plain calls, a failed one among them, under their own reason",
      mixed.get("dropped: answered as plain text") == 2 and not mixed.get("dropped: an older prompt version"), dict(mixed))
check("...writes them to no file", mixed_files and not any("Nobody looks up" in t or "Here is the narration" in t for t in mixed_files.values()), mixed_files)
check("...and the JSON calls' examples are what they are without the plain rows", mixed_files == alone_files
      and {k: v for k, v in mixed.items() if k != "dropped: answered as plain text"} == dict(alone), (dict(alone), dict(mixed)))
check("a plain row never sets a task's newest version", lora_dataset.newest_versions([SCRATCH / "lora" / "mixed" / "run" / "llm_calls.jsonl"], ["narrate"])
      == {"narrate": "aaaa1111"})

# ---- the card's re-timing sends a recorded plain row with stop and no grammar; a JSON row's body is what it was
import rerun                                                    # noqa: E402
from fake_llama import FakeLlama                                # noqa: E402
from llm import llama                                           # noqa: E402
from llm.sampling import BASE                                   # noqa: E402
card = FakeLlama(script=lambda p, b, n: {"content": "{}"})
TIMED = SCRATCH / "timed"
TIMED.mkdir()
on_call = rerun.timer(TIMED, card.url)
jreq = backend.ChatRequest(messages=req.messages, schema=Narration, sampling=Sampling(temperature=0.7), max_tokens=300)
for i, r in enumerate((jreq, req, backend.neutral_request(req))):
    on_call({"i": i, "input": i, "kind": "chat", "title": "Narration"}, {}, r)
bodies = [json.loads(c["raw"].decode("utf-8")) for c in card.chats()]
card.close()
neutral = backend.neutral_request(jreq)
sampling = {**BASE, **neutral["sampling"]}
was = {"model": neutral.get("model"), "messages": neutral["messages"], "grammar": llama.grammar_of(Narration.model_json_schema()),
       **{k: sampling[k] for k in llama.SAMPLER_KEYS if k in sampling},
       "n_predict": int(neutral["max_tokens"]), "chat_template_kwargs": {"enable_thinking": bool(neutral.get("think"))},
       "cache_prompt": True, "stream": False}
check("rerun.timer: a JSON row's body is what it was, key for key and in order", len(bodies) == 3 and bodies[0] == was
      and list(bodies[0]) == list(was), (list(bodies[0]) if bodies else None, list(was)))
as_plain = [k if k != "grammar" else "stop" for k in was]
check("...and a recorded plain row is sent with stop and no grammar, in the grammar's place", len(bodies) == 3
      and all("grammar" not in b and b.get("stop") == list(plain.RULES["stop"]) and list(b) == as_plain for b in bodies[1:])
      and all({k: v for k, v in b.items() if k != "stop"} == {k: v for k, v in was.items() if k != "grammar"} for b in bodies[1:]),
      [list(b) for b in bodies[1:]])

# ---- a wrapper of the call log, as tools/road_rescue_live.py wraps it, still passes the mark on
real_log, kept = gateway._log, []


def attempt_log(task, attempt, elapsed, messages, raw, error, *args, **kw):
    kept.append(dict(task=task, raw=raw))
    return real_log(task, attempt, elapsed, messages, raw, error, *args, **kw)


gateway._log = attempt_log
try:
    out, rows, pages = ask([PASSAGES[2]])
finally:
    gateway._log = real_log
check("a stand-in that wraps gateway._log still gets a row with plain", kept and len(rows) == 1 and rows[0].get("plain") == "text", rows)

shutil.rmtree(SCRATCH, ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
