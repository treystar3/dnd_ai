# Survey: how a new mechanism is tested and measured in Meravia (area "tests")

Checkout: /home/user/dnd_ai, HEAD 51223b4 (f921), branch claude/trusting-albattani-ihr2uf. Read-only: nothing in the repository
was edited, created or deleted by this reader. Line numbers are as of this checkout.

Marks used below. READ: I read the lines cited. RAN: I ran it in this session (commands given). DOC: a document says so and I did
not re-derive it (documents go stale here, 00_start_here.md section 6). MEMORY: from the session's stored note, not from the repo.

Working words (as given): UNINTENDED INPUT, HONOR, REMEMBER.

What I ran (all with saves and logs in scratch folders, `MERAVIA_NO_SERVER=1`, no bytecode written):
- the three kept recordings: `python3 tools/rerun.py --golden stub_short|stub_party|stub_fight` -> "all 41 / 15 / 20 inputs
  matched (101 / 86 / 62 model calls served)", 6 s, 4 s, 6 s. The goldens are green at this checkout.
- `python3 tools/acceptance.py` (the 17 acceptance scenes on the stand-in): 15 ok, 2 "todo" (slice 3), 6.3 s. Output kept at
  session-scratch/survey/tests_probe/acceptance_stub.out.
- five scratch tests written in the house style, kept at session-scratch/survey/tests_probe/
  (recipe_a_test.py to recipe_e_test.py), each run from the repository root; results are quoted in sections 2 and 4.
- a scratch copy of the committed tree (git archive) with one row added to data/rules/budget.yaml, to see what a data change does
  to a replay and a re-bless (section 2b). The copy was deleted afterwards.
- not run: the full suite (another process holds it; that process's own result, in
  session-scratch/suite_baseline.txt, reads "997/999 passed in 1564s", failing phone_lan_c140_test.py and
  server_522_test.py), anything against a real model.

---

## 1. What this area does today with an UNINTENDED INPUT

### 1.1 The stand-in model: every test's model answers are scripted by schema title

- `simlib.Stub.chat` (simlib.py:93-105) reads the request's schema title (`k["format"]["title"]`) and calls the method
  `a_<Title>` if the stub has one, else `_fill` (simlib.py:58-79), which returns a minimal valid instance of the schema: the first
  enum value, the string "x", empty lists unless `minItems`, `False`, the numeric minimum. READ.
- The reader: `a_ActionPlan` returns `{"actions": self.plan or [{"kind": "look"}]}` (simlib.py:108-109). A test sets `stub.plan`
  to the steps the line "is read as". The same plan answers every reader call of the turn, a second reading included.
- The dungeon master: `a_ActRuling` (simlib.py:145-159) returns `stub.act_ruling` if set, else `stub.ruling` (the old shape)
  translated, a part named by name mapped to its code by a regex over the request's own target list, else the default
  `{"sense": "cost", "why": "", "needs": [], "requires": [], "uses": [], "changes": []}`. So an improvised line under the default
  stub "makes sense, at a cost, and changes nothing".
- People: `a_NPCReply` (simlib.py:252-260) merges `stub.reply_extra`; `a_NPCDecision` and `a_NPCSpeech` take `decide_extra` and
  `speech_extra` (simlib.py:262-273). The narrator: `a_Narration` returns `"[scene N]"` (simlib.py:308-310).
- Any other title can be scripted the same way: `setattr(stub, "a_" + title, lambda u, k: answer)`; tools/action_inference.py:185
  does exactly this for "controlled secondary responses".
- `simlib.install(stub)` (simlib.py:664-678) puts the stub in as the model's source through llm/backend.py `use` (a stack of
  sources, backend.py:387-400), and turns the audit log and the refusals log off. `simlib.stand_in(chat=..., embed=...)`
  (simlib.py:650-661) lays a spy or a failure over it; `simlib.below()` (simlib.py:641-647) is the stub underneath, for the spy to
  call through to. A spy that returns `backend.PASS` (backend.py:115) sends that one request on to the source beneath
  (backend.py:264-277): this is how every `--live` tool mixes a real model with the stub.
- There is no embedder under the stub unless a test passes one (`simlib.FakeEmbedder`, simlib.py:1095-1114).

### 1.2 The path of one improvised line in a test (RAN, recipe_a_test.py)

Typed line "I slide the ash staff through the handles of the double doors." with `stub.plan = [{"kind": "other", ...}]` and a
scripted `stub.act_ruling`, through `ws.turn(text)` (scenes/world.py:2899):

- model calls made, in order: `ActionPlan, AuditMeaning, AuditVerdict, ActionPlan, ActRuling, Narration`. Six calls under the stub
  for one "other" line (the audit's two calls and a second reading are answered by `_fill` and the same plan).
- operations committed for the input: `action:other` (rows: `changed`), `passage`, `world`, `arrival`, `law`, `tail`.
- the entry points a test can use: `ws.turn(text)` returns True, False or "part" (world.py:2899-2906) and writes no turn-log row;
  `ws.play(text)` (world.py:1590-1647) is the game loop's one path for an input (it opens the turn log at world.py:1631 and
  closes it in `close_input`, world.py:1729); `ws.run()` (world.py:1287-1315) is the whole loop fed by `console.ask(main=True)`;
  `ws.handle(text)` is the reading path alone (tools/interp_eval.py:342 uses it).
- a second character's line goes through `store.input_outcomes.reserve(who, key, words) == "accepted"` and
  `scene.play(AcceptedInput(words, key, words))` on a scene made for that character
  (tools/sim/physical_placement_c201_test.py:15-28). RAN (recipe_d_test.py): calling `opening()` then `turn()` on a guest scene
  made by hand rolled the turn back ("That didn't happen. Give it another try."); the accepted-input path works.

### 1.3 What the suite does around every test

- `tools/run_suite.py` runs every `tools/sim/*_test.py` (999 files now) as its own process with `MERAVIA_NO_SERVER=1`, every
  `DND_*` variable removed, its own saves and logs folders, and `MERAVIA_CHECK_TURNS` pointing at a faults file
  (run_suite.py:329-343). A test that prints a line starting `FAIL` fails even with exit 0 (run_suite.py:361-367).
- (c306) every input played in a test is checked afterwards for item and purse faults by tools/turn_state.py `check_world`; a
  fault first seen after an input fails the test (turn_state.py:76-108; run_suite.py:368-378). simlib switches it on for any
  script named `*_test.py` (simlib.py:40-41).
- One OS lock for every run (saves/.suite_running, run_suite.py:390-436). A `--only` run still takes it and waits up to 1200 s
  (run_suite.py:510). A test run by hand takes no lock and gets fresh temp folders for saves and logs (simlib.py:15-41).
- Under `MERAVIA_NO_SERVER` the default source raises "unreachable" on any call (backend.py:208-235): no test reaches a real
  model by accident.

---

## 2. The four recipes asked for

### 2a. A tools/sim test that plays several typed lines with scripted model answers and asserts on world state, on the next turn's prompt, and after a save and load

House style (the `feature` skill, .claude/skills/feature/SKILL.md step 5): a plain script `tools/sim/<name>_<NNN>_test.py`, the
simlib stub, `check(name, ok, detail)`, exit 1 on failure. A working skeleton, RAN as recipe_a_test.py (3.3 s, ALL PASS):

```python
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)                         # before any game import that could reach a model
SHOWN = simlib.quiet_console()               # collects (kind, text) for narrate, say, note, ledger
from engine import checks, features, objects, targets

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

g = simlib.campaign("my_feature_922", seed=7, location="trading_square")   # fresh scratch save, level 1 warrior, Maren kept away
ws, store = g.scene, g.store
ws.enter("trading_square")

real = simlib.below()                        # the stub answering now
SEEN = []
def chat(**k):                               # a spy: every request's title and messages (0 system, 1 user)
    SEEN.append((k["format"].get("title"), [m["content"] for m in k["messages"]]))
    return real.chat(**k)
spy = simlib.stand_in(chat=chat)

with ws.operation("test", "stage"):          # staging through the engine's own writers, inside an operation
    doors = features.register(ws, "trading_square", "the double doors", "tunnel", "A pair of tall doors.", "known", "authored")
staff = objects.make(store, "trading_square", "the ash staff", "A long staff.", "authored", ws.minutes)
code = next(t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == doors.ref)   # "f1": what a ruling names

stub.plan = [{"kind": "other", "summary": "slide the ash staff through the handles of the double doors"}]
stub.act_ruling = {"sense": "cost", "why": "the staff fits", "stakes": {"check": "strength", "hard": "fair"}, "fail": "time_lost",
                   "works": "The doors will not part.", "changes": [{"n": 1, "target": code, "becomes": "state", "state": "barred"}]}
real_roll, checks.roll = checks.roll, (lambda odds, rng=None, c=None: ("success", 1))        # the die, fixed
stood = ws.turn("I slide the ash staff through the handles of the double doors.")
checks.roll = real_roll
check("the line stood and the doors are shut in engine state", stood is True and not features.open_now(store.load_entity(doors.ref), ws.minutes)[0])

SEEN.clear()                                 # the NEXT turn's prompts
stub.plan, stub.act_ruling = [{"kind": "look"}], None
ws.turn("I look around.")
narr = [m for t, m in SEEN if t == "Narration"]
check("the next passage's request names the doors as closed", bool(narr) and "double doors" in narr[-1][-1])

store.save_player(ws.player_of(ws.acting))   # save and load
minutes = ws.minutes
ws = g.reopen(opening=False)                 # simlib.py:865-879: session closed, a new one over the same save, a new scene
store = g.store
check("after a save and load the doors are still shut", not features.open_now(store.load_entity(doors.ref), minutes)[0])
spy(); g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
```

Run it:
```
cd /home/user/dnd_ai
python tools/sim/my_feature_922_test.py                               # by hand: its own temp saves and logs (simlib.py:15-41)
python tools/run_suite.py --only my_feature_922 --outdir /tmp/meravia_one   # through the suite: waits for the suite's lock
MERAVIA_SAVES=/tmp/x/saves MERAVIA_LOGS=/tmp/x/logs MERAVIA_NO_SERVER=1 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 python3 FILE   # as I ran the scratch copies
```

Parts of the kit, each with where it lives:

| Need | Use | Where |
|---|---|---|
| open a campaign | `simlib.campaign(name, cls, seed, minutes, turn, location, never_mentor, fresh, char_seed)` | simlib.py:961-982 |
| close and open the save again | `game.reopen(opening=True, record=None)`; the scene's opening runs as main.py's does | simlib.py:865-879 |
| crash between commit and telling | `game.crash_after_commit(kind)` | simlib.py:859-863 |
| the reading of a line | `stub.plan = [ActionIntent dicts]` | simlib.py:108-109 |
| the act's ruling | `stub.act_ruling = {...}` (targets by code from `targets.targets_for(ws, ws.acting).rows`) | simlib.py:145-159 |
| a person's reply | `stub.reply_extra = {"speech":..., "they_promised":..., "remember":..., "offers_work":...}` | simlib.py:252-273 |
| any other title | `stub.a_<Title> = lambda u, k: {...}` | simlib.py:98-101 |
| the die | `checks.roll = lambda odds, rng=None, c=None: ("success", 1)` or `patch("engine.checks.roll", return_value=...)` | act_switch_603_test.py:52-58, improv_outcome_c201_test.py:45 |
| see every request | `simlib.stand_in(chat=spy)` over `simlib.below()` | simlib.py:641-661; prepared_470_test.py:46-58 |
| a model failure | the spy raises `ConnectionError(...)` or `llm.errors.Failure("server", ...)` for a title | prepared_470_test.py:52-55 |
| what the player was shown | `SHOWN = simlib.quiet_console()`; or the turn log's `shown` when the line went through `ws.play` | simlib.py:991-998; engine/turnlog.py:110-176 |
| what a line committed, generically | `statehash.changes(statehash.dump(store) before, after)`: per table, rows added, gone, changed | storage/statehash.py:278-312 |
| the input's operations and rows | `store.load_operations()["ops"]` filtered by `steps == store.meta.steps`; or `store.input_outcomes.get(who, key)["operations"]` | act_switch_603_test.py:71-73; physical_placement_c201_test.py:19-20 |
| what a person remembers | `simlib.remembered(store, npc_id, kind=, about=, source=)` | simlib.py:1024-1053 |
| what is owed | `simlib.obligation(store, npc_id)`, `simlib.offered(...)` | simlib.py:1056-1075, 1177-1181 |
| a second character | `simlib.copy_for_guest(player, id)` saved with `store.save_player(p, id)`, a scene from `game.session.scene(catalog, store.load_player(id), out=console.channel())`, lines through `input_outcomes.reserve` + `play(AcceptedInput(...))` | simlib.py:1130-1137; physical_placement_c201_test.py:15-28 |
| time passing | `ws.advance(minutes)` | tools/acceptance.py:124-125 |
| a switch for the test only | `patch.object(config, "X", True)` or set the data dict in memory | physical_placement_c201_test.py:52; hour_run.py:202-211 |

Three representative tests read in full, and what each shows:
- tools/sim/act_switch_603_test.py: improvised lines driven through `ws.operation("action:other", text)` + `ws.on_other(...)`
  with `stub.act_ruling`; asserts a barred gate's state and reopening time, the saved receipt row naming actor and gate, a
  failure making nothing true, a "no" counted as refused and told with what to try instead.
- tools/sim/improv_outcome_c201_test.py: 42 typed lines through `ws.play(AcceptedInput(...))`, each with the same kind of ruling,
  then `game.reopen(opening=False)` and asserts on the saved entity. It pins that a ruling's change lands only when the typed
  words bind it (tags `unbound=True`: "I dust the ivory plaque" with a ruling that breaks it is refused, improv_outcome_c201_test.py:131).
- tools/sim/promise_493_test.py: a talk with a planted `they_promised`, a spy that reads the reply's format and request, and
  `simlib.remembered(store, npc.id, kind="promise_heard")`.
- also read: tools/sim/physical_placement_c201_test.py (three characters, `game.reopen`, a patched reader), approaches_826_test.py
  (first 260 lines: a fixture script for tools/approaches.py), prepared_470_test.py (first 90 lines), golden_replay_test.py.

### 2b. Adding a new model task so that the goldens still replay

What a new task must register (each READ):

1. A contract in llm/contracts.py. Its schema title is the routing key for the stub (`a_<Title>`) and for a replay
   (tools/rerun.py:314-316 parts when the title differs).
2. A call with a literal task name: `gateway.generate("my_task", system, user, MyContract, ...)` (llm/gateway.py:184-197).
   `engine/data_check.py task_literals` (data_check.py:172-200) finds every `generate("...")` and `fresh("...")` literal.
3. A row in data/rules/budget.yaml `tasks:` (`need: required | optional | tool`, `answer_tokens`, and `later` for an optional
   one): `budget_problems` refuses a task the code calls that the table lacks, and a row nothing calls
   (data_check.py:283-295). An unknown task is priced as required (engine/budget.py:74-77).
4. A reason in data/rules/audit_log.yaml `tasks:` (data_check.py:308-310: "no reason is given for ...").
5. If an operation needs the call: name the task in budget.yaml `asked_outside` (budget.yaml:31-41), so the operation stands
   down, the call is made with no transaction open, and the operation runs again with the answer (llm/gateway.py:204-211,
   engine/asked.py). CLAUDE.md: "A new model call goes before its transaction, never inside (f470)". The ratchet:
   tools/sim/prepared_470_test.py:29-35 lists the 17 tasks still called inside a transaction (`RECORDED`); a new one fails the
   suite; `engine/operation.py note_legacy` (operation.py:140-147) is what records them.
6. Optional: data/rules/sampling.yaml `tasks:` (in the data hash), data/rules/hygiene.yaml `narrator_tasks` if it writes prose.
7. A stub answer: `a_<Title>` on simlib.Stub, or rely on `_fill`.

What moves the data hash (storage/statehash.py:212-238, READ): every byte of every file under data/ except the folders
`replay`, `measured`, `runtime`, `tools` (NOT_GAME, statehash.py:186-191), with the strings data/rules/wording.yaml lists taken
out into a second hash ("words"); plus `config.MODEL` and the save schema number `migrations.CURRENT` (22 today,
storage/migrations.py:434). Steps 3 and 4 above are game data, so a new task always moves "data".

What a moved data hash breaks, and what it does not (RAN on a scratch copy with one row added under budget.yaml `tasks:`):
- the replay still matches: `python3 tools/rerun.py --golden stub_short` printed "warning: this recording was made on other
  rules or content (its data hash differs); differences may be that" and then "all 41 inputs matched (101 model calls served)",
  exit 0 (the warning is tools/rerun.py:379-382).
- tools/sim/golden_replay_test.py:31-32 fails on that warning line; tools/sim/budget_data_459_test.py:94 and
  tools/sim/isolation_456_test.py:127 fail on `golden["data"] == statehash.data_hash()`.
- the cure is a re-bless of each of the three: `python tools/rerun.py --golden stub_short --rebless` (then stub_party,
  stub_fight). RAN on the copy: 7 s, output "inputs whose state differs from the kept recording: none; calls 101 -> 101 ...
  calls whose request differs: 0 ... call rows written anew: 0 of 101; the start save kept as it was". Only meta.json changed
  (calls.jsonl, inputs.jsonl, turns.jsonl, start.db byte for byte the same: engine/recording.py keep_unchanged, 192-212).
- then the fight fixtures' headers: with `MERAVIA_SAVES` and `MERAVIA_LOGS` set to scratch folders,
  `python tools/sim/fight_fixtures.py` to compare and `--record` to refresh (.claude/skills/rebless/SKILL.md step 6).
- the `rebless` skill's rule: a golden is re-recorded only when every changed line is explained by the feature; the commit lists
  the changes (SKILL.md steps 1-5). CLAUDE.md: "Don't re-record a golden to make a test pass."

What makes a golden's content move (tools/rerun.py:304-326 and 440-467, READ):
- a call the recording does not have, or one of another kind or title, at that point (rerun.py:310-316);
- the same call asked "in other words": the request's fingerprint covers the messages, the schema's title and a hash of the whole
  schema, every sampler, the answer's ceiling, thinking, voice and the model id (llm/backend.py:181-205; rerun.py:317-318). Adding
  a field to a contract changes its `schema_sha` and parts every recorded call of that title;
- after each input: the state digest over the eleven tables of statehash.TABLES (statehash.py:20-33), the turn's ledger rows whole,
  the input's operations (id, kind, rows), how each reached the page, and the hash of the shown lines (rerun.py:446-465).
- `--loose` serves answers by order and kind where a prompt's words changed and compares only state and outcomes (rerun.py:4-5).

What the three goldens exercise (counted from data/replay/sessions/*/calls.jsonl and turns.jsonl, RAN):

| Recording | Inputs | Calls | Tasks of interest |
|---|---|---|---|
| stub_short | 41 | 101 | interpret_action 31, narrate 19, npc_conversation 4, act_ruling 3, audit 3+3 |
| stub_party | 15 | 86 | embed 41, interpret_action 11, npc_conversation 8, canon_extract 5, hire_chat 4 |
| stub_fight | 20 | 62 | combat_interpret 15, combat_narrate 13, hire_chat 9 |

- The only improvised lines in any golden are stub_short inputs 27 ("I call out to see if anyone is here."), 33 ("I try my luck
  at a game of dice.") and 34 ("I whistle an old marching tune."). Each ruling recorded is the stub's default
  (`"changes": []`) and each `action:other` operation committed an empty row list. The goldens pin nothing about an improvised
  act that changes the world.
- So: a mechanism that makes a new call, changes the ActRuling contract or its prompt, or writes a row on every "other" line,
  parts stub_short at input 27. A mechanism that acts only when a ruling carries changes, or only behind a key that ships off,
  moves no golden's content and needs only the meta re-stamp above.
- Flags a recording carries so its replay repeats them: `act_ruling_protocol`, `improvised_effect_choices`,
  `lodging_agreements`, `typed_trades`, `verify_purchase_authority`, `shop_scope`, `think_tasks`, `sampling_arm`
  (engine/recording.py:245-263; tools/rerun.py:57-71, 535-538). The kept goldens carry none of the first two, so they replay,
  and are re-blessed, with `act.RULING_PROTOCOL = 1` while the code ships 2 (engine/act.py:25; rerun.py:65, 754). The two
  protocols differ only under `config.IMPROVISED_EFFECT_CHOICES` (engine/act.py:233, 295), which ships off.

A new store and the replay:
- the state digest reads exactly eleven tables; three tests pin that list (isolation_456_test.py:124-125,
  operation_record_462_test.py:172, tables_live_640_test.py:107). Tables that exist in the save and are outside it today:
  `input_outcomes`, `action_steps`, `contract_pages` (storage/input_outcomes.py:11, storage/action_programs.py:27,
  storage/contract_pages.py:8). Rows kept in `entities` or `kv` are inside it.
- a migration raises `migrations.CURRENT`, which is in the data hash (statehash.py:237); `--as-schema N` replays a recording made
  before a move of rows (rerun.py:725-726, statehash.py:96).

### 2c. A scripted multi-turn scenario against the REAL model on a Linux pod, from a fresh clone

Needs on the box: an NVIDIA driver, Python 3.12 or newer (CLAUDE.md "Python 3.12+ (nested f-strings)"; e.g.
tools/approaches.py:1701 nests the same quote inside an f-string), a 30 GB container disk (tools/HOSTED.md:26-31), and about
11.2 GB of card memory for each server run at once (10,262 MiB chat + 892 MiB embedder, HOSTED.md:12-14). Outbound reach to
github.com (the llama.cpp clone), the model registry named in data/runtime/server.yaml (the three model files, data/runtime/server.yaml:45-63), PyPI, and the
NVIDIA apt repository if the image's nvcc is older than 12.8 (tools/runpod_night.sh:60-70).

One command sets the box up and then runs any command in place of a night (`THEN`, runpod_night.sh:19, 102-107):

```bash
git clone https://<read-only token>@github.com/treystar3/dnd_ai.git && cd dnd_ai     # private repository (HOSTED.md:36-38)
python3 --version                                                                     # must say 3.12 or newer
THEN='python3 tools/approaches.py --live --out out/appr_1' bash tools/runpod_night.sh
```

What the script does before `THEN` (runpod_night.sh, READ): reads the container's CPU quota and sets `DND_NUM_THREAD` and a
`taskset` pin (lines 39-55); installs the CUDA 12.8 compiler if absent and puts it first on PATH with `CUDACXX` (60-68); installs
cmake if absent and `pip install -r requirements.txt` (69-71: pydantic, pyyaml, pywebview, cryptography, segno); fetches with
retries `python3 tools/fetch_runtime.py --models` (7,381,383,680 + 465,109,152 + 274,290,656 bytes into models/, each checked
against its sha256) and `--build cuda --from-source` (84-89), which clones ggml-org/llama.cpp, checks out commit 39febd2a, runs
cmake with `-DGGML_CUDA=ON` and builds the `llama-server` target with as many jobs as the CPU quota (tools/fetch_runtime.py:100-142)
into runtime/cuda/; then checks `runtime.runtime_problems(check_files=True)` (90-99).

By hand, the same steps:
```bash
python3 -m pip install -q -r requirements.txt cmake
export PATH=/usr/local/cuda-12.8/bin:$PATH CUDACXX=/usr/local/cuda-12.8/bin/nvcc      # after: apt-get install -y cuda-nvcc-12-8 cuda-cudart-dev-12-8 libcublas-dev-12-8 cuda-nvrtc-dev-12-8
python3 tools/fetch_runtime.py --models
python3 tools/fetch_runtime.py --build cuda --from-source
python3 -c "from llm import runtime; print(runtime.runtime_problems(check_files=True))"   # [] when every file is in place
export DND_NUM_THREAD=<quota cores divided by the servers run at once>
```

How long (DOC, docs/measure/2026-11-12_phase2_pod.md section 9): the whole setup took 28 minutes on one session and 73 minutes on
another where the build ran 96 jobs on a quota of about 10 cores; f614 fixed the job count. A server loads in about 8 s from the
pod's own disk (data/runtime/server.yaml:104). Two passes of 198 act rulings took 8 minutes on a 4090 (same document). On the
owner's 4070 Ti Super a scripted turn took a median 6.7 s and 14.1 s at the 95th percentile over 42 lines
(docs/measure/2026-11-17_live_gate.md). Past pod sessions cost $0.70 to $4.32 at $0.69 to $0.89 an hour (phase2 pod document).

The scripted tools that take `--live` (each starts the game's own llama-server through tools/runtime_cli.py load, lines 99-148,
and stops it at the end; `--attach` uses a running game's):

```bash
python3 tools/approaches.py --live --out out/appr_1                          # the kept script: staging, lines, save and reopen, recall
python3 tools/approaches.py --live --script my.yaml --only NAME --out out/appr_2
python3 tools/hour_run.py my_hour.yaml --live --out out/hour_1 --kept out/kept   # segments of lines, expected readings, facts after a line
python3 tools/hour_run.py my_hour.yaml --live --pairs 3 --out out/hour_ab        # a data key flipped off, on, off, on per pair
python3 tools/nightrun.py --script my_lines.yaml --start green --party 0 --seed 719 --class warrior --out out/script_1
python3 tools/ruling_eval.py --live --cases data/replay/ruling_cases_act.yaml    # one ruling per case, scored
python3 tools/interp_eval.py --live                                              # the reading corpus
python3 tools/acceptance.py --live                                               # reader live; the act's ruling stays the stub's (see 3.2)
```

`nightrun.py --script` takes a YAML of `setup: {seed, cls, start, party}` and `lines: [{say, shape}]`
(tools/live_gate.py:108-116; nightrun.py:715-721); it stages nothing and probes nothing.

Environment variables that matter:

| Variable | Effect | Where |
|---|---|---|
| `MERAVIA_NO_SERVER` | must be unset for a live run; the suite sets it | llm/runtime.py:80-81; run_suite.py:329 |
| `MERAVIA_RUNTIME`, `MERAVIA_MODELS`, `MERAVIA_RUN` | other folders for runtime/, models/, run/ | core/paths.py:20-22 |
| `MERAVIA_SAVES`, `MERAVIA_LOGS` | the saves and logs folders | simlib.py:29-39; core/paths.py:26-36 |
| `DND_NUM_THREAD` | the server's `-t` | config.py:48; llm/runtime.py:238-240 |
| `DND_BACKEND=llama`, `DND_LLAMA_URL`, `DND_LLAMA_KEY`, `DND_LLAMA_EMBED_URL`, `DND_LLAMA_SLOT_CTX` | a llama-server started by hand on the loopback address; the tool waits for it and starts nothing | config.py:71; llm/llama.py:494-503; runtime_cli.py:110-113 |
| `DND_THINK_TASKS`, `DND_THINK_ROOM`, `DND_SAMPLING_ARM`, `DND_TEMP_ADD`, `DND_REPEAT_ADD` | measuring arms, outside the data hash | config.py:38-56, 120 |
| `DND_KEEP_FULL_LOGS` | default "1": every prompt whole in llm_calls.jsonl | config.py:76; llm/gateway.py:507-520 |
| `DND_RECORD=1` | record the session for tools/rerun.py | config.py:86 |
| the 25 `DND_*` trial switches | Codex trials, all off unless set to "1" | config.py:2-26, 124 |

Where transcripts and prompts land:

| Tool | Files under `--out` |
|---|---|
| approaches.py | results.jsonl (a row a turn: line, read, plan, fates, act rulings kept and dropped, memory rows written, claims, shown, calls, seconds; a row a load with both snapshots), summary.md, meta.json (the server's report), key.json, pack/pack_1.md, campaigns/ (the saves, one copy per recall arm), logs/turns.jsonl, logs/llm_calls.jsonl, server/ (approaches.py:40-44, 1393-1411) |
| nightrun.py | turns.jsonl, transcript.md, errors.log, run.json, summary.md, llm_calls.jsonl, turns_game.jsonl, pulse.jsonl, refusals.jsonl, crash.log, sessions.jsonl, audit/ (prompts, answers and verdicts as Markdown), llama-server.log; `--record` adds recording/ (nightrun.py:97-99, 601-625, 729-731) |
| hour_run.py | `<segment>/<arm>/record.jsonl`, arm_saves/, arm_logs/ (turns_game.jsonl, llm_calls.jsonl, stdout.txt), summary.json, server/ (hour_run.py:26-39, 580-612) |

A call-log row holds task, attempt, seconds, the messages, the raw answer, the rejection reason, token counts and the seed
(llm/gateway.py:584-619). A turn-log row holds the typed text, what handled it, the raw reading and the final plan, repairs, what
was shown by kind, operations and how each ended (engine/turnlog.py:62-176).

Several at once: one process per scenario, each with its own `--out`. Each process starts its own server on a free port
(llm/runtime.py:212-215) with its run files under `<out>/run` or `<out>/server` (runtime_cli.py:131-133), so a 24 GB card holds
two, an A100 40 GB three (HOSTED.md:16-21). Set `DND_NUM_THREAD` to the quota's cores divided by the count.
```bash
export DND_NUM_THREAD=6
python3 tools/approaches.py --live --only granary --out out/a1 > out/a1.log 2>&1 &
python3 tools/hour_run.py my_hour.yaml --live --out out/h1 > out/h1.log 2>&1 &
wait
```
`nightrun.py --runs N --parallel K` does this itself for bot runs only ("--script plays one run", nightrun.py:658-661).
approaches.py fails its exit code when the repository's own saves/, logs/, recordings/, data/measured or run/ changed while it
ran, since it cannot tell whose write it was (approaches.py:1727-1738): keep every `--out` outside those folders.

Driving a Runpod pod without SSH: `python tools/runpod_jupyter.py --pod ID night --then '<command>'` uploads `git archive HEAD`
(committed files only, runpod_jupyter.py:159-163) and starts tools/runpod_night.sh detached with `THEN` (166-173, 202-214);
`status`, `tail`, `exec`, `download` watch it. HOSTED.md:96-126 has the pod lessons: read each run's llama-server.log for
"offloaded 49/49 layers to GPU", and `run.json` server section for `class: minimum`; `--mss-proxy` for a path that drops large
packets.

MEMORY (the session's note, 2026-12-22, not verified by me): the model registry named in data/runtime/server.yaml could not be reached from a cloud session; Docker
Hub's `ai/gemma4:12b-q4_K_M` is the same model at the same quantisation but not the same bytes. If that is the only file at hand,
fetch_runtime.py refuses it (pinned sha256, fetch_runtime.py:70-73) and runtime_cli refuses to start (runtime_cli.py:127-129);
the way round is a llama-server started by hand and `DND_BACKEND=llama DND_LLAMA_URL=http://127.0.0.1:PORT`, and every report
then carries the warning that the model and build were not checked (runtime_cli.py:74-76).

### 2d. The existing live tool closest to "play N scripted scenarios with probes and score honor and remember"

Closest: tools/approaches.py (f826). What it already does (READ, approaches.py:1-44, 916-1002, 1022-1080, 1257-1345):
stages a scene through the engine's own writers (people with rows they hold, parts of the place, things, a situation's thread
and parts); plays each scripted line through `scene.play()`; writes a row a turn with the reading judged against the script's
expectation, each step's fate (stood, refused, not done, rolled back), what each ruling kept and dropped, the memory rows
written, the claims written, what was shown, calls and seconds; snapshots the live game, saves, reopens and diffs the snapshot
(thread, effects, deeds, parts and things with their states, who is present, memories, regard, the character's record); plays
`after_load` lines each judged against `expect_after` (refused, moved, stood, changed, said: true or false); asks a witness a
recall line on a copy of the save per arm, with a data key switched per arm, and writes a pack of cards for a reader's marks
(F, W, I, A, M, N) with `--score`.

What it lacks for the job:
1. No probe on engine state after a line. A line's only expectation is its reading (`expect`); state is compared only as
   "live against reopened", never against what the script says should now be true. tools/acceptance.py has that vocabulary
   (`then`: place, spot, knows, note_has, told_has, facade, refused, made, entity {kind, name, state}, present, has, coins_spent,
   fight; acceptance.py:152-201) and `storage/statehash.changes` gives a generic per-line diff; neither is wired into approaches.
2. Staging is heavy and fixed: a situation must have a witness, a thread, parts and a recall line (approaches.py:190).
3. No step for time passing, leaving and coming back, a mid-script reopen, or a second character's line. acceptance.py has `wait`
   and `reopen` steps (acceptance.py:122-127); declaration_trial.py has `reopen_before` and seats (declaration_trial.py:243-259).
4. HONOR is not scored. The shown words are kept per turn and nothing judges them against the committed rows. The instrument for
   that exists apart: tools/judge_sheet.py builds cards of "the facts the game settled" and "the words shown" from an hour_run
   or night folder, marked C (contradicts), K (borne out), U (says nothing) by a person or an AI reader (judge_sheet.py:1-31).
5. REMEMBER is scored only by hand marks on recall replies. There is no automatic judge; the one model judge in the tools is
   tools/live_check.py's `Judgement` for companion speech (live_check.py:156-206, with `--judge-url` for a second server).
6. All or nothing on the model: `--stub` or `--live` (approaches.py:1372-1373). The mixed mode (`backend.PASS` by title) that
   isolates which call failed is in acceptance.py, ruling_eval.py and interp_eval.py only.
7. Its kept script holds one situation, two approaches of one line each, no follow-up and nothing held by the witness
   (data/replay/approaches.yaml). The header says the owner reads every player line before it goes in.
8. It has been run live once, as a smoke run on 2026-11-24, "never a measure" (docs/design/42_the_playable_hour.md:1011, 1022-1036).

The others, in one line each:
- tools/acceptance.py + data/replay/scenes.yaml: the right script shape (say, reads, ruling, wait, reopen, then) and it runs in
  the suite (tools/sim/scenes_test.py); `--live` passes only the titles ActionPlan and Ruling to the model (acceptance.py:62)
  while the act's ruling is the title ActRuling (engine/act.py:316; RAN: the call's title is "ActRuling"), so live it no longer
  measures the dungeon master; no memory or talk probes; 17 scenes; `BUILT = 2`.
- tools/hour_run.py: scripted lines live, pairs with a data key flipped in memory (hour_run.py:202-211), a run thrown out when it
  leaves its route; probes are six facts (place, level, party, fight, round, present; hour_run.py:108-110); scores misreads,
  seconds and send-backs. No script is in the repository (data/replay/hour_saves does not exist; doc 42 row 3b: the hour's script
  is "a draft the owner has not read, outside the repository").
- tools/ruling_eval.py + data/replay/ruling_cases*.yaml: one ruling call per case, scored for false acceptances, false
  rejections, no ruling, and `moves` (what the act should leave each target as); nothing is committed (`Dry`,
  ruling_eval.py:190-209), nothing is told, nothing persists.
- tools/interp_eval.py + data/replay/interp_cases.yaml (326 cases, 22 with an `other` step): the reading alone.
- tools/live_gate.py: reading corpus plus a played script; its script data/replay/gate_script.yaml is not in the repository, so
  the tool returns 2 before playing (live_gate.py:407-409).
- tools/nightrun.py + tools/page_measures.py + tools/blind_review.md: bot-driven hours with regex counts (Consistency, and
  Continuity C1 to C8: time spoken of, strangers and friends, what is owed, the false name, a companion who left, deeds spoken
  of by non-witnesses; page_measures.py:300-517) and a blind reader's report.
- tools/action_inference.py + tools/turn_evidence_pack.py (Codex): one isolated campaign per case with an optional follow-up
  after a reopen; traces with stages input, interpretation, committed, brief, draft, page, reopened; attaches only to a running
  game's server; "Running a case does not grade its semantic correctness".
- tools/declaration_trial.py (Codex): four seats, JSON-pointer checks on a per-turn trace with before and after snapshots, and an
  assertion that the final snapshot equals the reopened one (declaration_trial.py:179-197, 258); its snapshot is of its own
  trial's objects only (folios, ferries, orders, seats).
- blind plays (docs/play/2026-11-24_blind_six/): a Sonnet agent plays the real window in a browser with a brief ("always by
  your assigned way"); `serve_page.py` starts `main.py --gui` served as a page with `MERAVIA_SAVES`, `MERAVIA_LOGS`,
  `MERAVIA_RUN` of its own. The owner asked for these (GOALS.md decisions, 2026-11-24).

---

## 3. What the area measured, and what it shows about HONOR and REMEMBER

### 3.1 Scratch probes at HEAD, default switches, the stand-in model given a correct ruling (RAN)

These show what the engine can commit today when the reading and the ruling are right. They say nothing about what the real
model reads or rules. Scripts: tests_probe/recipe_b_test.py to recipe_e_test.py.

Line "I slide the ash staff through the handles of the double doors." with a ruling `uses: [the staff]`,
`changes: [the doors -> state blocked]`:
- committed: `entities feature:trading_square:double_doors` data `now: {"blocked": 2040}` (minute 600 + 24 h), one event_log row
  "acted (The double doors is blocked now, for a while.) - success", one kept ruling in kv `act_rulings`, one deed `acted`.
  (data/rules/features.yaml:108-118: ten state words; `blocked` lasts 24 hours, `barred` until undone.)
- the staff: still `state here`, owner empty, `part` empty. Nothing ties it to the doors.
- next line "I pick up the ash staff.": stood; the staff is carried; the doors are still "blocked; it should be passable again in
  about 23 hours 45 minutes". The bar is in the pack and the doors stay shut.
- next line "I go through the double doors.": the move is refused with that note. A later action is mechanically bound.
- a second character (a saved guest row) walking at doors ruled `barred`: operation `action:move` with a row `closed`, note "The
  way to the double doors is barred." Another character is bound too.
- anyone's later line with a ruling `opened` or `cleared` undoes it ("The double doors is opened now.").
- 25 hours later a `blocked` gate is open again by the clock; a `barred` one is not.
- memory rows written for anyone in four lines: 0.
- after `game.reopen`, the state is there.
- the next turn's narrator request lists "the double doors: ... Closed now: The way to the double doors is blocked ..." under
  "THE PARTS OF THIS PLACE" and "the ash staff" under "LYING ON THE GROUND HERE".

Line 'I tell Heth, "I promise you ten bars of ore by the week's end."' with a reply carrying `they_promised`:
- committed: one `npc_memory` row, kind `promise_heard`, source the character, text "{them} promised me: to bring ten bars of
  ore by the week's end". `simlib.obligation(store, npc)` is empty: nothing is owed in the engine's registry and nothing is due
  at the week's end.
- after a reopen the row is there, and the person's next reply's request shows "YOUR MEMORIES OF THEM: - earlier today: The
  stranger promised me: to bring ten bars of ore by the week's end". It is words handed to the speaker. (GOALS.md, Bundle D row
  of 2026-11-03: "A promise made in words is remembered as a claim by the one it was made to; the engine judges only the
  obligations it makes.")

### 3.2 Measurements on the real model that bear on this (DOC unless marked)

- The act ruling, corpus of 99 cases, 2026-11-12/13 (docs/measure/2026-11-12_phase2_pod.md sections 7 to 9): after the grammar
  made for the call (f606), 198 of 198 rulings valid in each session, none cut off. Sense right in 47 of 50, 26 or 27 of 28, 21 of
  21. What stays wrong in every pass: "the guild hall jump (read as a climb); the dark tunnel without darkvision, now a no; the
  king and the hoard, a cost that makes a crowd; the granary's stallholder never made safe". Before f606, on 2026-11-12, "one
  improvised act in four found no ruling in play".
- The reader, 2026-11-17 (docs/measure/2026-11-17_reading_baseline.md and 2026-11-17_live_gate.md): 216 of 252 lines read right
  live (86%); kind `other` 13 or 14 of 20; "The repairs changed the model's reading about 120 times in 252 lines"; "Lines nobody
  has typed yet will do worse."
- The smoke run of approaches.py, 2026-11-24 (docs/design/42_the_playable_hour.md:1022-1036): "No memory row was written for
  anyone in either approach's turn"; asked after the load, the witness said "I haven't seen you before today." The cause named
  there holds at HEAD (READ): `acted` in data/rules/reactions.yaml:86-88 has `ledger: true` and `heat` and no `memory` entry.
  GOALS.md's decision row of 2026-11-23 records "Not taken: witnesses remembering an act first hand from its applied effects".
  The same run "reproduced the two misreads the corpus already records": both approach lines marked as force, and the pull into
  cover read as a talk.
- The acceptance scenes on the stand-in today (RAN): slices 0 to 2 pass (15 scenes); the two slice 3 scenes, "the world hears",
  fall short: "I play a song to lure the sahuagin to me." gives no fight, and "I shout for the watch!" gives the note "Your
  action could not be settled. Nothing was spent or moved." (the line is data/rules/act.yaml:24). `BUILT = 2`
  (tools/acceptance.py:36).

### 3.3 HONOR gaps in this area (the measuring side)

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | No tool plays a scripted line live and scores whether prose and state agree. The pieces exist apart: per-turn rows (approaches.py), fact-against-words cards marked by hand (judge_sheet.py), a model judge for speech only (live_check.py) | READ, section 2d | high |
| H2 | `tools/acceptance.py --live` leaves the act's ruling on the stub: it passes the titles ActionPlan and Ruling, and the act path's title is ActRuling | acceptance.py:62; engine/act.py:316; RAN | high |
| H3 | The ruling corpus scores one call: sense and `moves`. It commits nothing, tells nothing, and never plays the reading and the ruling together, so a line misread before the ruling is outside it | ruling_eval.py:190-209, 447-464 | high |
| H4 | The stand-in's default ruling changes nothing and every golden's improvised line used it, so neither the suite's default nor the goldens cover an improvised act that changes the world; only tests that script a ruling do | simlib.py:152-153; stub_short inputs 27, 33, 34 (RAN) | medium |
| H5 | The reading corpus is the lines repairs were written against ("the best case"); 22 of 326 cases have an `other` step; none of the eight example inputs of this task is in it | docs/measure/2026-11-17_reading_baseline.md; RAN count | medium |
| H6 | The live gate cannot run from the repository: data/replay/gate_script.yaml is absent; no floor is set in data/replay/gate.yaml | live_gate.py:43, 407-409; gate.yaml | medium |
| H7 | The night bot chooses from what the engine supports and its lines are written by the same model that reads them ("Gemma reading Gemma hides misreadings"); doc 10's screen-only player agent, probes and referee are not built (no tools/playeragent.py, no data/test) | docs/design/10_human_like_testing.md; RAN ls | medium |
| H8 | Acceptance slice 3 ("the world hears") is unbuilt and its two scenes fail on the stand-in | RAN | low |

### 3.4 REMEMBER gaps in this area

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | No scripted tool has a later-time or later-scene probe: no wait, no leave and return, no second character, in approaches.py or hour_run.py. acceptance.py has `wait` and `reopen` but no memory or talk probe | section 2d | high |
| R2 | REMEMBER is scored by hand marks only (approaches.py pack) or by regex counts over a bot night (page_measures.py C1 to C8) | approaches.py:66-72; page_measures.py:300-517 | high |
| R3 | The one live recall measurement found nothing to recall: an act writes no first hand row for those it is done to or before | doc 42:1022-1031; data/rules/reactions.yaml:86-88 | high |
| R4 | With a correct ruling the instrument of an act is not bound to its effect, and `blocked` ends on a clock | RAN, section 3.1 | high |
| R5 | A spoken promise is a memory row shown in the person's next prompt, never an obligation with a due time | RAN, section 3.1; simlib.obligation empty | medium |
| R6 | The load comparison in approaches.py leaves out the hires, other threads, the open conversation and question, and the scene's own state | doc 42:996-1002 | low |
| R7 | The goldens' state digest covers eleven tables; three newer tables are outside it, so a store kept there is never compared by a replay | statehash.py:20-33; storage/input_outcomes.py:11 | low |

---

## 4. State this area writes

| Store | Written by | Read by | Survives a load | Cap | Binds later actions |
|---|---|---|---|---|---|
| data/replay/sessions/{stub_short, stub_party, stub_fight}: start.db, meta.json, inputs.jsonl, calls.jsonl, turns.jsonl | `tools/rerun.py --golden NAME --rebless`; scripts in data/replay/scripts/ | golden_replay_test.py, budget_data_459_test.py:94, isolation_456_test.py:127, latency gate | in git | three recordings | it binds the code: any change of call order, request, state, outcome or shown word parts a replay |
| tools/sim/fixtures/fights/*.json.gz | `tools/sim/fight_fixtures.py --record` | the fight fixture tests | in git | grows with the data's grid | every fight number |
| data/measured/* (card_profile.yaml, prompt_ceilings.yaml, answers.yaml, baselines) | tools only (CLAUDE.md) | engine/budget.py pricing, data_check | in git, outside the data hash | n/a | the budget's prices |
| logs/turns.jsonl, logs/llm_calls.jsonl, logs/audit/, logs/refusals.jsonl, logs/crash.log | engine/turnlog.py, llm/gateway.py `_log`, llm/audit.py, engine/refusals.py | latency.py, interp_eval --promote, judge_sheet, page_measures | not part of a save | whole while `KEEP_FULL_LOGS` (default on, config.py:76), else 5 MB / 300 entries; crash log 50 | no |
| recordings/NAME (with `DND_RECORD=1` or `session.record`) | engine/recording.py Recorder | tools/rerun.py | apart from the save | `RECORD_KEEP = 5` (config.py:87) | no |
| tools/sim/.ran.json, .full_passed.json; .claude/.suite_passed | run_suite.py; .claude/hooks/known.py | `--changed`, `--passed`, the push hook | ignored by git | one each | the push hook blocks a push without a full pass on HEAD (.claude/hooks/before_bash.py) |

What the game itself wrote for the probe lines is in section 3.1 (a feature's `now` map in `entities`; kv `act_rulings`, capped at
64 a character and 60 days unused, data/rules/act.yaml:8-10; event_log; deeds; `npc_memory` rows capped per kind by
data/rules/memory.yaml through engine/memory.py cap, memory.py:48-51; the operations record, 200 kept, and input receipts, 64 a
character for 7 days, data/rules/budget.yaml:16-22).

---

## 5. Prior attempts in this area: measuring tools and what became of them

| What | Where | Outcome | Lesson |
|---|---|---|---|
| Acceptance scenes for the goal (f393) | tools/acceptance.py, data/replay/scenes.yaml | kept and in the suite on the stand-in; slices 0 to 2 pass, slice 3 never built; `--live` stale since the act path took over (f603) | a script format with state probes and `reopen` already exists and is cheap (17 scenes in 6 s) |
| The ruling corpus (f395, f601, f616) | tools/ruling_eval.py, data/replay/ruling_cases*.yaml | kept; run live on pods on 2026-11-12/13; decided the switch f603 | cheap and decisive for one call (198 rulings in 8 minutes), blind to everything after the call; "the corpus records what the owner rules fair; it never stands in for the engine change" (GOALS.md) |
| The reading corpus and its live pass rate (f648, f818) | tools/interp_eval.py, data/replay/interp_cases.yaml | kept; baseline 86% on 2026-11-17; misreads marked with a `misread` field, never repaired in the plan | the owner stopped fix rounds for misread lines (GOALS.md, 2026-11-17) |
| The live gate (f719) | tools/live_gate.py, data/replay/gate.yaml | run whole once (2026-11-17); floors never set; its script is not in the repository | a gate nobody set floors for holds nothing |
| The hour's runner and the judge's sheet (f819, f820, f830) | tools/hour_run.py, tools/judge_sheet.py, tools/turn_counts.py | built, "tried on the stand-in model only" (doc 42 row 3b); the card session that would run it is "planned" (doc 42 row 3) | paired arms with a pair thrown out when it leaves its route is built and unused |
| The counting tool for two approaches and recall (f826, f827) | tools/approaches.py, data/replay/approaches.yaml; arm key memory.yaml `recall.attributed` | built; one live smoke run; the R6 key ships `false` (data/rules/memory.yaml:47) | the smoke run showed the witness holds nothing of an act, so the recall arm had nothing to attribute |
| Night runs with consistency and continuity counts, blind readings (f361 to f474) | tools/nightrun.py, nightbot.py, page_measures.py, latency.py, blind_review.md | kept; the main long-run measure | finds what tests cannot, at hours of card time a run, with a bot that stays inside what the engine supports |
| Testing the way people play (doc 10) | docs/design/10_human_like_testing.md | not built (state "unclear" in 00_start_here.md) | its probes (improviser, boundary tester, continuity checker, facade hunter) and a turn referee are the unbuilt design for exactly this measure |
| Blind plays by Sonnet players in the real window | docs/play/2026-11-24_blind_six/ (brief.md, start.sh, serve_page.py), doc 46 | done on the owner's machine, six plays; produced doc 42's H rows | the only measure where a non-Gemma player types unintended inputs; by hand, not repeatable as a number |
| Codex trial harnesses (c153 to c210) | tools/action_inference.py, turn_evidence_pack.py, declaration_trial.py, support_inference_trial.py, road_rescue_live.py, relief_game_check.py | built per trial, each behind an environment switch in config.py that ships off | each harness is fitted to its own trial's fixtures; the reusable ideas are one isolated campaign per case, a follow-up after a reopen, JSON-pointer checks on a trace, and source-hidden cards |
| Blind readers scoring a design against twelve goals | docs/measure/66_goal_scores/report.md | done 2026-12-02 on a proposal, nothing run | a design can be scored before it is built; the owner's bar for a design is doc 70 section 0.2 (a touch list by search, tests named by the fault they catch, a fact check, one fresh reader) |

Switches in this area and how they ship (checked in data or config, not in prose):

| Switch | Where | Ships | Effect |
|---|---|---|---|
| `MERAVIA_NO_SERVER` | environment; run_suite.py:329 | set by the suite, unset in play | no default source reaches a server |
| `MERAVIA_CHECK_TURNS` | environment; simlib.py:41; run_suite.py:341 | on for tests | item and purse faults after every input fail the test |
| `config.KEEP_FULL_LOGS` | config.py:76 | on | prompts whole in the call log |
| `config.RECORD` | config.py:86 | off | record a session for replay |
| `config.AUDIT_LOG` | config.py:92 | on in play; simlib.install and approaches.py turn it off | Markdown audit of every call |
| memory.yaml `recall.attributed` | data/rules/memory.yaml:47 | false | approaches.py arm `attributed` |
| `acceptance.BUILT` | tools/acceptance.py:36 | 2 | scenes of later slices are reported, not failed |
| `config.IMPROVISED_EFFECT_CHOICES` | config.py:17 | off | act_switch_603_test.py:13 turns it on for itself |
| `config.PHYSICAL_PLACEMENT` | config.py:5 | off | the c201 placement tests patch it on |
| `config.DECLARATION_READING` | config.py:6 | "" | declaration_trial.py's arms |
| `act.RULING_PROTOCOL` | engine/act.py:25 | 2; goldens replay at 1 | the ruling's request contract a recording saw |
| interpret.yaml `ways_out_shown`, `audit_sees_whole_plan` | data/rules/interpret.yaml:6, 28 | false, true | reader arms for interp_eval and hour_run |
| combat.yaml `move_names_zone` | data/rules/combat.yaml:9 | false | a fight reading arm |

---

## 6. Hard constraints a new design must respect, from this area

1. Every change gets a test in tools/sim and the full suite passes before a push (GOALS.md "How it is built"; the push hook
   .claude/hooks/before_bash.py blocks `git push` unless .claude/.suite_passed names HEAD).
2. The goldens replay exactly, or are re-blessed with every changed line explained (rebless skill; CLAUDE.md "Don't re-record a
   golden to make a test pass"). What parts them is in section 2b.
3. Any game data change moves the data hash and needs the three goldens' meta and the fight fixtures' headers re-stamped;
   data/replay, data/measured, data/runtime and data/tools are outside it (statehash.py:186-191).
4. A new model call is made before its transaction (f470; budget.yaml `asked_outside`; prepared_470_test.py's list only shrinks)
   and is a row in budget.yaml and audit_log.yaml.
5. The turn's budget: 60 seconds of model time for the longest turn, priced on the owner's card for now (GOALS.md f459, f811;
   budget.yaml:11-14). An improvised line already makes six calls under the stub (section 1.2).
6. A measured change ships behind a key in data with a control, its keep bar written before it is measured (GOALS.md, doc 42
   row: "every measured change ships behind a key in data with a control"); "an experiment goes behind a switch on main"
   (CLAUDE.md). The Codex pattern of an environment switch in config.py is outside the data hash and is dropped by the suite
   (run_suite.py:331-332), so a test must patch it on itself.
7. Tests' second case is a second character (doc 45 section 2, rule 8; GOALS.md checklist 8); the kit for it is in section 2a.
8. Every input a test plays is checked for item and purse faults (c306); a mechanism that moves things or coin outside the one
   purse and the lot ids fails tests that never mention it.
9. The state digest's table list is pinned by three tests; a new table inside it re-records every golden.
10. No hosted model in the game, ever (GOALS.md, 2026-11-12); as test players the owner asked for Sonnet blind testers on
    2026-11-24, and doc 10's question 1 (a hosted model as test player and judge) has no recorded general answer.
11. The owner reads every player line before it goes into a kept script (data/replay/approaches.yaml:4-6; live_gate.py:408).
12. data/measured is written by tools only (CLAUDE.md). A tool's output folder must be outside the repository's saves/, logs/
    and data/measured (hour_run.py:82-89; approaches.py:1727-1738).

---

## 7. SEAMS: where a general measure would attach with the least rewriting

1. tools/approaches.py `play_line` (916-1002) and `snapshot` (680-719). Add per-line probes on state and on the row itself; make
   `witness`, `thread`, `parts` and `recall` optional in `load_script` (177-233); add step kinds for a wait, a walk away and back,
   a reopen and a second character. The row already carries reading, fates, rulings kept and dropped, memory rows written and
   shown words, so an HONOR score per line (the ruling stood, a row was written, the shown words do not contradict it) and a
   REMEMBER score per probe (state present after reopen, a later line refused or changed by it, the witness's request shows it)
   can be computed from fields that exist.
2. tools/acceptance.py `Table.expect` (152-201): the probe vocabulary to reuse, and the one-line fix that makes its live mode
   measure the dungeon master again (pass the title ActRuling at line 62). Its scenes file is the natural home for the eight
   example inputs as offline cases, since it already runs in the suite.
3. `storage/statehash.changes(before, after)` (statehash.py:278-312): a generic "what did this line commit" probe that needs no
   knowledge of the mechanism under test. A scenario can assert "this line changed at least one row outside kv campaign, story
   and players" as the weakest form of "committed real state".
4. llm/backend.py `wrap` (403-419) and `StandIn` with `PASS` (238-300): a counting or recording layer for any run, and a
   per-title choice of real model or scripted answer. This is how to run "reading scripted, ruling live" and "reading live,
   ruling scripted" to locate a failure.
5. tools/judge_sheet.py: cards of settled facts against shown sentences already exist; an automatic judge would take the same
   cards. tools/live_check.py `judge` (189-206) shows a judge call as a `tool` task with its own server.
6. tools/hour_run.py `flipped` (202-211) and `run_script` (1102-1171): paired arms for any data key, with the pair rejected when
   the arms began from different states; reuse it for "new mechanism off against on".
7. tools/runpod_night.sh `THEN` and tools/runpod_jupyter.py `night --then`: the set-up of a pod is already one command.
8. data/replay/ is outside the data hash: a new corpus or script there moves no golden.

---

## 8. Open questions

1. Which Python does the pod image carry? The code needs 3.12 or newer and tools/HOSTED.md does not say.
2. Can the pod reach the model registry named in data/runtime/server.yaml for the pinned model files (MEMORY says a cloud session could not)?
3. May a hosted model act as the judge of honor and remember in a measuring tool (doc 10 question 1)?
4. Who reads the scenario lines before they are kept (constraint 11), given a 24 hour session without the owner?
5. Was tools/hour_run.py ever run with `--live`? Doc 42 says "tried on the stand-in model only"; I found no record of a live run.
6. Why does "I shout for the watch!" end in "Your action could not be settled" under a stub ruling of `yes` with no needs? I did
   not trace it; it is the act path's, outside this area.

---

## 9. Worth remembering (new facts, with where each was learned)

- A single test can be run while another process holds the suite's lock: run the file by hand with `MERAVIA_SAVES` and
  `MERAVIA_LOGS` set to scratch folders and `MERAVIA_NO_SERVER=1` (learned by running it here; simlib.py:15-41, run_suite.py:510).
- A second character's line in a test must go through `store.input_outcomes.reserve` and `scene.play(AcceptedInput(...))`;
  `opening()` then `turn()` on a guest scene made by hand rolls back (learned by running recipe_c_test.py and recipe_d_test.py).
- `tools/acceptance.py --live` does not send the act's ruling to the model (acceptance.py:62, read).
- The kept recordings hold three improvised lines, each with an empty ruling and no rows (counted from
  data/replay/sessions/stub_short).
- A re-bless after a data-only change takes about 7 s a recording and changes meta.json alone (learned on a scratch copy).
- In this cloud container the full suite took 1564 s with two failures (phone_lan_c140_test.py, server_522_test.py), by the
  other process's own result file; I did not look into the two.
- One fact in section 2c is from the session's stored note and not from the repository: the model registry could not be reached
  from a cloud session, and a Docker Hub file of the same model is not the same bytes. The note asks for nothing outside this task.

## Not read

- simbot.py beyond its first 40 lines (the balance bot from level 1 to 75 on the stand-in).
- tools/nightbot.py beyond its outline, constants and the `Scripted` class (lines 1388-1397).
- tools/nightrun.py: read whole. tools/hour_run.py: read whole. tools/approaches.py: read whole. tools/rerun.py: read whole.
- tools/interp_eval.py beyond its docstring, `Bench.__init__` head, `run` and the function outline.
- tools/declaration_trial.py: read whole. tools/event_trial.py and tools/event_eval.py: docstrings only. tools/tune_trial.py: read
  whole (rank balance, not relevant).
- tools/replay.py beyond line 60 (the intent audit's case replayer).
- tools/sim/approaches_826_test.py beyond line 260; tools/sim/recall_827_test.py, witness_ruling_c158_test.py,
  chalk_door_c119_test.py, exact_placement_c209_test.py, placement_pilot_c201_test.py, placement_reader_c201_test.py: not opened.
- docs/design/27_infrastructure_plan.md beyond line 120 (f720 to f722); docs/design/70_engine_map/S08_history.md beyond the parts
  quoted; S06_record_and_page.md beyond sections 6 and 7.
- llm/runtime.py beyond chat_argv, embed_argv, the game lock and attach; llm/launch.py; llm/llama.py beyond from_env.
- tools/latency.py, tools/card_profile.py, tools/night_measure.py, tools/turn_counts.py, tools/judge_sheet.py beyond their
  docstrings and marks; tools/road_rescue_live.py and the other Codex trial tools beyond their docstrings.
- docs/measure/gm_stage1_c153 and gm_stage2_c154 beyond their first paragraphs; docs/measure/66_goal_scores beyond the report's
  first 80 lines; docs/measure/62_trial, 65_*: not opened.
- docs/play/2026-11-24_blind_six: only brief.md (first 50 lines), start.sh and serve_page.py.
- The scratchpad file session-scratch/bench/results/jtoken: not opened (a credential).

Changes
2026-12-22 02:40 +0000 | claude fable 5.2 | written: the survey of how a new mechanism is tested and measured, for the designer of the unintended-input architecture
2026-12-22 02:48 +0000 | claude fable 5.2 | line numbers corrected after a second check; section 9 added
