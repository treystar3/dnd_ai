# Fact-check of `tests.md` (how a new mechanism is tested and measured)

Checked against `/home/user/dnd_ai` at HEAD `51223b4`, 2026-12-22. Every cited line was opened. Behaviour was settled by
runs where a run could settle it. Nothing was committed. One slip of mine, put right: reading the kept recordings'
`start.db` with sqlite3 (read-only) left `start.db-shm` and `start.db-wal` beside `stub_party` and `stub_fight` at 03:21
UTC. I removed the four files; the three `start.db` blobs match the index (`git hash-object` against `git ls-files -s`),
and `git status --short` is back to the three untracked files another session wrote (`data/replay/unintended.yaml`,
`tools/unintended_run.py`, `tools/sim/unintended_run_1000_test.py`).

**Runs** (all with `MERAVIA_SAVES`, `MERAVIA_LOGS` in scratch, `MERAVIA_NO_SERVER=1`, no bytecode; outputs kept under
`session-scratch/survey/tests_fc_work/`):
- the report's five probes `recipe_a_test.py` to `recipe_e_test.py`: each reproduced (`a/out.txt` to `e/out.txt`);
- `python3 tools/rerun.py --golden stub_short | stub_party | stub_fight` at this checkout (`g_*/out.txt`);
- `python3 tools/acceptance.py` (15 ok, 2 todo, as the report says);
- a scratch copy of the committed tree (`git archive HEAD`) with one comment line added to `data/rules/budget.yaml`
  (the hash moves, no parsed value does): the replay, four tests before and after a re-bless of the three recordings,
  eleven more tests that name the data hash (`copy_run/*/out.txt`). The copy is deleted; the outputs are kept;
- eleven probes of my own in the house style, `probe/*.py` with `probe/out_*.txt`. Same stand as the report's: the
  stand-in gives the reading and the ruling and the die is fixed, so a run shows what the engine does with a ruling,
  never what Gemma would read or rule.
- not run: the full suite, anything against a real model, anything on the pod.

**Verdict in one line.** No load-bearing claim is wrong. Three are stated more strongly than the code allows (5, 8 and
9), and each is one a design would lean on. Two statements in the report's body outside the fourteen are wrong (what the
default stand-in ruling does to an improvised line, and "one deed" for the first probe line). Trust: medium.

---

## 1. The fourteen claims

| # | Claim (short) | Verdict | What I found |
|---|---|---|---|
| 1 | The stand-in routes by schema title to `a_<Title>`, else a minimal valid instance; default act ruling is sense cost, no changes | confirmed | `simlib.py:93-105`, `58-79`, `145-159` (default at 152-153). Two details: a title `Observed...` falls to the plain handler (99-100); `_fill` fills required properties only and answers a boolean with False, so `AuditVerdict` is always `matches: false` under the stand-in (section 5) |
| 2 | One improvised line through `ws.turn` makes six calls in that order and commits those six operations | confirmed | Re-ran `recipe_a_test.py`: the same six titles, the same six operations (`action:other` rows `changed`). It holds for a line whose act stands with a passage. See section 5 for when it is five or four |
| 3 | The three kept recordings replay: 41, 15, 20 inputs; 101, 86, 62 calls | confirmed | Re-ran each: "all 41 / 15 / 20 inputs matched (101 / 86 / 62 model calls served)", no hash warning, 3.9 s, 2.3 s, 3.4 s |
| 4 | The only improvised lines in any kept recording are stub_short inputs 27, 33, 34; each ruling has `changes: []`; each `action:other` has no rows | confirmed | Counted from `calls.jsonl` and `turns.jsonl`: three `ActRuling` rows (calls 58, 76, 82), three `action:other` operations with `rows: []`, no reader answer with an `other` step in the other two. Each of the three was rolled and failed ("Attempt: failure") and each still wrote a kept ruling, an `acted` event and a deed row |
| 5 | A replay parts on kind, title, or (unless `--loose`) fingerprint; the fingerprint holds a hash of the whole schema, so a field added to a contract parts every recorded call of that title | **partly** | The mechanism is as said (`tools/rerun.py:310-318`, `llm/backend.py:181-205`, `schema_sha` at 191). The inference fails for `ActRuling`, the one title this work is most likely to touch (section 2) |
| 6 | The data hash covers data/ but replay, measured, runtime, tools, wording strings out, plus `config.MODEL` and `migrations.CURRENT` | confirmed | `storage/statehash.py:186-191`, `212-238`; `storage/migrations.py:434` (22). "Every byte" is loose in two small ways: a file listed in wording.yaml is read as data, so its comments are in neither hash; CRLF is read as LF (236) |
| 7 | A new `generate("task")` literal needs a budget.yaml row and an audit_log.yaml reason or the startup check fails; both files are in the hash | confirmed | `engine/data_check.py:172-200`, `283-295`, `308-310`; `check()` runs it (1203) and `main.py:119-122` exits on it. Called with a planted literal it answered "the code calls tasks the table does not know: honor_new_act", then "no reason is given for honor_new_act"; a row nothing calls is refused too. Neither file is listed in `data/rules/wording.yaml` |
| 8 | A data-only change leaves the replay matching but fails three tests until re-blessed; a re-bless changes meta.json alone | **partly** | Four tests, not three (section 3). The rest reproduced: warning plus "all 41 inputs matched"; after `--rebless` of each recording only meta.json differs (keys commit, data, made), the other four files byte for byte the same |
| 9 | A new model call must be made outside its operation's transaction; asked_outside tasks are asked with no transaction open; the test's list may only shrink | **partly** | The rule and the mechanism are as said. The test that is meant to hold the rule holds nothing at this checkout (section 4) |
| 10 | `tools/acceptance.py --live` sends only ActionPlan and Ruling to the real model; the act path's title is ActRuling | confirmed | `tools/acceptance.py:62`; `engine/act.py:316` with the title set at 239 and 257. The old title `Ruling` is asked from one place only, pressing on past a road obstacle (`scenes/road_actions.py:776`, `engine/ruling.py:227`). The tool's own docstring (line 5) still says the ruling is the real model's |
| 11 | In `tools/approaches.py` a line's expectation is its reading only; state is compared only live against reopened; outcome keys refused, moved, stood, changed, said; stub or live, never mixed | confirmed | `98-106`, `680-739`, `971` and `983` (the judge), `997-1000`, `1372-1373` |
| 12 | A ruling `blocked` writes `now: {blocked: minute + 1440}`, refuses a later walk with a note, leaves the object used as it was; picking it up leaves the part blocked; `barred` has no end and refuses a second character | confirmed | Re-ran `recipe_b`, `recipe_c`, `recipe_d`: `{"blocked": 2040}` at minute 600; `{"barred": 0}`; the second character's `action:move` row `closed`. `data/rules/features.yaml:108-118`. Two notes in section 5 |
| 13 | A promise with `they_promised` writes one `promise_heard` row, source the character, no obligation, shown after a reopen under YOUR MEMORIES OF THEM | confirmed | Re-ran `recipe_e`; `tools/sim/promise_493_test.py` passes (24 checks); `simlib.py:1056-1075`. True for a line that holds one of eighteen listed words only (section 6, miss 4) |
| 14 | On Linux the CUDA build is made from source by `tools/fetch_runtime.py`; the three model files come from the model registry named in data/runtime/server.yaml; `tools/runpod_night.sh` runs any command after set-up through `THEN` | confirmed | `tools/fetch_runtime.py:100-142`; `data/runtime/server.yaml:32-35` and `45-63`; `tools/runpod_night.sh:19`, `84-89`, `102-107`; "73 minutes against 28" is `docs/measure/2026-11-12_phase2_pod.md:236`. Read, not run. One note in section 5 |

---

## 2. Claim 5: a field added to the ActRuling contract parts nothing and reaches no model

The act ruling's request does not carry the contract class's schema. `engine/act.py shape` (166-258) builds the schema by
hand for each scene (the targets' codes, the change words that land on each kind, the limits of `act.yaml grammar`) and
returns a class whose `model_json_schema` is that hand-built schema, titled `ActRuling` (239, 253-257). It reads the
class only for three enum lists (175, 191, 215, 224).

Run `probe/schema_probe_test.py` (`probe/out_schema_probe_test.txt`):
- for every title in the three recordings but one, the recorded `schema_sha` is the contract class's own, so the claim
  holds for them (NPCReply, ActionPlan, Narration and the rest);
- `ActRuling` is the one title whose recorded schema is not the class's (two shapes over its three calls);
- with a field `remembered_as` added to the class in memory: the class's schema moved, the act ruling's request schema
  did not (`c261097f45950c1f` both times), the grammar's yes branch does not hold the field (its properties: changes,
  fail, instead, needs, requires, sense, stakes, uses, why, works), and a stand-in answer carrying the field validates.

So the report's line in 2b, "a mechanism that ... changes the ActRuling contract ... parts stub_short at input 27", is
right only for a change made in `shape`, in `act.yaml grammar`, or in a list `shape` reads (changes.yaml, the part
states, checks, capabilities, roles). A field added in `llm/contracts.py` alone: no golden parts, every stub test that
scripts it passes, and the live model cannot write it. The other direction is true too: the stand-in's rulings are
checked by the class, never by the grammar. The report's own probe rulings give a change no `because`; the class
defaults it to `skill` (`llm/contracts.py:1975`) while the grammar requires it written (`engine/act.py:189`), and they
give `n`, which the grammar has no word for (`contracts.py:1968`).

## 3. Claim 8: four tests hold the recordings to the tree's hash

On the scratch copy with the hash moved and nothing else:
- `tools/sim/golden_replay_test.py` failed (31-32, and 29-30 too, since the warning is the output's last line);
- `tools/sim/budget_data_459_test.py:94` failed;
- `tools/sim/isolation_456_test.py:127` failed;
- `tools/sim/datahash_split_718_test.py:102-105` failed for each of the three recordings ("was made on these rules"),
  and its three wording replays failed on the warning. The report does not name this test.

All four passed after the re-bless. Of eleven other tests that mention the data hash, none failed for the hash
(`names_vocab_786_test` failed only because the copy is no git checkout). The fight fixtures' header is a warning, not a
failure (`tools/sim/fight_fixtures.py:422-423`, `526`). "Data-only" must also mean "changes nothing the recordings
play": a number a recording draws on parts the replay itself.

## 4. Claim 9: the ratchet test sees no call at all

`tools/sim/prepared_470_test.py` checks `set(operation.legacy()) <= RECORDED` (130-133) over the session the test itself
plays: seven lines (read the board, look, buy, talk, look, attack twice), none improvised. At this checkout that
session makes no model call inside any operation that counts. A probe copy of the test printing every call with its
operation (`probe/out_prepared_470_probe_test.txt`):
`ActionPlan None 8, AuditMeaning None, AuditVerdict None, Clarify None, NPCProfile None, NPCReply None, DialogueFrame
None, EncounterPlan None, CombatIntent None, Narration None 3, Narration passage 3`, and the test's own line
"legacy tasks this session: []". The check passes on the empty set. Its line 80-81 ("the stakes' calls were made inside
the board operation") is `all()` over an empty list: no `BoardStakes` call is made.

So "a new one fails the suite" (report 2b, step 5) is not so: a call added inside the `action:other` transaction is
noted by `engine/operation.py note_legacy` (140-147) and read by nothing that plays an improvised line. The rule
stands by CLAUDE.md and the reviewer; a builder who wants it held writes the check into the feature's own test, as
`tools/sim/step_rulings_885_test.py:296` and `hunt_rules_847_test.py:481` do.

One more constraint on a task named in `asked_outside`, not in the report: the operation is run again from its start
for each answer, and the request must read the same on the second run or the operation stops as `Drift` and the line
is not taken (`engine/asked.py:136-139`; the key is the task, both messages and the schema's name, 100-101). A new
call whose prompt holds anything that moves between the two runs loses the player's line. At most 48 asks an
operation (`data/rules/budget.yaml:42`).

## 5. Notes on confirmed claims

**Claim 2, the count of six.** Six is the stand-in's count for an act that stands. (a) The fourth call is a second
reading that the stand-in itself causes: no `a_AuditVerdict` exists, `_fill` answers `{"matches": false}` (recorded so
in stub_short, calls 74 and so on), and the audit then asks the reader again. With the verdict scripted true the same
line makes five (`probe/out_audit_probe_test.txt`). Every audited line in every stub test takes the disagreeing branch. (b) A line told "could not be
settled" makes five and no passage. (c) The same words again in the same scene make four: the kept ruling answers
with no call (miss 5). (d) With a quarry near, the reader's title is `EncounterPlan` (stub_short input 27).

**Claim 12.** (a) The object is untouched in the world, as said. The save does tie it to the act in one place the
report does not name: the kept ruling in kv `act_rulings` holds `uses: ["@object:trading_square:ash_staff"]` and
`read: {staff: "here", doors: "known"}`, and the `acted` event row holds the player's typed line whole. The reuse rule
reads the first and nothing else does that I saw; I looked for no reader of the second. (b) An operation's `rows` are not the whole of what a line changed: a ruling that made a person present
afraid changed that person's row, wrote an event and a deed, and left `action:other` with `rows: []`
(`probe/out_calls_probe_test.txt`, third line). `statehash.changes` is the complete probe.

**Claim 14.** `runpod_night.sh` fetches the model files before anything else (84) under `set -e`: on a box that
cannot reach the model registry named in data/runtime/server.yaml the six tries take about seven minutes and `THEN` never runs. From this cloud
session at 03:24 UTC the registry did answer: a HEAD on the pinned chat file returned 200 with content-length
7381383680 and on the embedder 274290656, the pinned sizes. So the report's MEMORY paragraph (from the stored note:
"the model registry named in data/runtime/server.yaml could not be reached from a cloud session") is not true of this session now. What is refused here
is `https://github.com/ggml-org/llama.cpp` (403 from the session's proxy: "GitHub access to this repository is not
enabled for this session"), which is what `--from-source` clones; the release download URL answers 302. None of this
says anything about the pod.

---

## 6. What the report missed or has backwards

### Miss 1. Under a ruling that changes nothing, most improvised lines are refused, not narrated (HONOR)

The report, 1.1: "an improvised line under the default stub makes sense, at a cost, and changes nothing". At default
switches that is true only of lines whose words fit a closed word list.

`engine/act.py resolve` 1157-1168: an act with no change, nothing made, no feat of body and no "moment" returns
`act_outcome.unsupported`, which tells the player `act.yaml unsettled` (line 24): "Your action could not be settled.
Nothing was spent or moved." A moment is what `engine/act_outcome.py private_action` (7-38) reads from the typed words
with regexes and the lists in `data/rules/act.yaml:27-34`. The same return stands at 1240-1241 when every change was
dropped. No switch guards any of it (`RULING_PROTOCOL 2`, every trial switch off in my runs).

Runs `probe/unsettled_probe_test.py` and `probe/unsettled2_probe_test.py`, each line on a fresh campaign for the second:
- the stand-in's default ruling, a plain `yes` with `works`, and a `cost` rolled on a check with `works`, all with no
  change: "I shout for the watch!", "I juggle three apples to draw a crowd.", "I do a handstand.", "I carve my initials
  into the well's rim with my knife.", "I pour my waterskin over the cobbles ...", "I tie my cloak to the signpost ..."
  are all told "could not be settled": operation `action:other` row `refused`, no passage, 0 minutes, no `acted`
  event (the return comes before the event is raised, so no deed either);
- "I whistle an old marching tune." stands, with a passage and 10 minutes;
- "I shout for the watch." stands and "I shout for the watch!" does not: the exclamation mark fails the pattern at
  `act_outcome.py:24`. That is the report's open question 6 and the acceptance scene `shout_watch`
  (`data/replay/scenes.yaml:189-197`).

What this does to the measures:
- the three improvised lines in the kept recordings are three lines the patterns at `act_outcome.py:19-23` and `53-57`
  accept word for word ("call out to see if anyone is here", "try my luck at a game of dice", "whistle an old marching
  tune"), so the recordings cannot show this path;
- of the night bot's eight town lines (`tools/nightbot.py:113-115`) only those two fit; the other six do not
  (`probe/out_bot_lines_probe.txt`);
- a tools/sim test that leaves the ruling at the stand-in's default gets a refusal for almost any line. A scripted
  ruling needs a change, a need that is made, or words from the lists, or it measures the refusal.

The sibling fact-check of things.md confirms the outcome itself (its claim 5). I found no owner ruling for it in
GOALS.md or `docs/design/00_start_here.md` by search; the checkout is shallow, so blame gives no date.

### Miss 2. The stand-in is not held to the grammar the live model writes in

Section 2 above. For the tests area the point is the recipe: a ruling scripted in a test is a ruling the class takes,
which is wider than what the model can write (no `because`, an `n`, any field added to the class). A test that
passes on such a ruling proves the engine's half only. Before a design leans on a new ruling field it has to be put
into `engine/act.py shape`, and that is the change that parts stub_short at input 27.

### Miss 3. The first act of a campaign opened the tests' way leaves no deed (REMEMBER)

The report, 3.1, lists "one deed `acted`" among what the first probe line committed. It did not. `recipe_b`'s own
change list for line 1 has no `deeds` entry; the one deed printed at the end is line 4's (minute 610, "The double doors
is cleared now.").

Cause: `engine/deeds.py log` (35-46) reads the world state and returns without writing when the save has none
("Never raises: the ledger is a convenience"; it also swallows every exception, 44-45). A `simlib.campaign` entered
with `ws.enter` has no world state row until the first turn's own `world` operation writes one, after the act.
Runs `probe/worldstate_probe_test.py`, `probe/deeds_probe_test.py`, `probe/deeds2_probe_test.py`:
- entered by hand: no world state before the line, the act stands, the doors are barred, 1 `acted` event, 0 deed rows;
- opened as the game opens a save (`g.reopen()` straight after `simlib.campaign`): world state there, 1 deed row.

Every skeleton in the report's 2a and all five of its probes open the first way. A test or a measure of what is
remembered that plays its act as the first line counts one deed too few, and the report's `g.reopen(opening=False)`
load skips the game's own opening as well. In play the opening runs first, so this is the harness's trap, not the
player's; the silent return in `deeds.log` is the engine's.

### Miss 4. A spoken promise is asked for only when the line holds a listed word (REMEMBER)

`data/rules/brief.yaml:46-54`: the reply's `they_promised` field exists only when what was said holds one of eighteen
phrases (promise, swear, vow, my word, i'll, i will, we'll, count on me, leave it to me, consider it done and so on;
`engine/brief.py:89-93`). Otherwise the contract is the plain `NPCReply`, which drops a promise the answer carries
(`tools/sim/promise_493_test.py:54-63`). What is kept is the first clause, at most 16 words, and a townsperson keeps 8
such rows (`data/rules/memory.yaml:16`).

Run `probe/promise_probe_test.py`, the reply carrying `they_promised` every time:
- "You'll have ten bars of ore from me by the week's end.", "Ten bars of ore, by the week's end. You have it.",
  "Expect ten bars of ore from me before the week is out.": no field in the request's format, no row kept;
- "I promise you ten bars ..." and "I'll bring ten bars ...": the field, and one `promise_heard` row.

The report's kit table gives `they_promised` as a key of `reply_extra` with no word of the gate. A scenario whose
promise is worded off the list measures nothing but the gate.

### Miss 5. The reuse rule answers a repeated line with no call (owner's ruling; a trap for tests and for live counts)

`data/rules/act.yaml:4-10`, the owner on 2026-11-08: "Repeated actions without materially changed circumstances reuse
their prior ruling". A ruling is kept per character (64, 60 days unused) and found again by the words with filler and
punctuation dropped (`engine/act.py:325-327`), the place, the time of day, the things lying here and the states of what
it read (405-420). A no is kept, and so is a ruling whose act was then told "could not be settled" (`keep` at 891 runs
before `resolve`).

Runs: in `probe/out_calls_probe_test.txt` the same line typed again made four calls, no `ActRuling`, and was refused
again. In `probe/out_unsettled_probe_test.txt` a second pass over the same eight lines with a different scripted
ruling asked `ActRuling` for none of them: the second ruling was never read. The report's `recipe_c` saw the model
asked again only because its first act had changed a state the ruling read.

For a test: one campaign per ruling, or change what the ruling read. For a live measure: a line repeated in one save
measures the kept ruling, not the model, and two arms that share a save share its rulings.

### Miss 6. The two script formats the report offers as seams cannot say what the act path needs

- `tools/acceptance.py` gives the stand-in the old shape (`stub.ruling`, line 134). `simlib.Stub.a_ActRuling` carries
  over sense, why, needs, requires, stakes, answer, instead, and a change only on a part named by its name
  (`simlib.py:154-159`). No `works`, `uses`, `fail` or `because`, and no change on a person or a thing. It also plays
  with the audit off (`tools/acceptance.py:82`), which play does not.
- `tools/approaches.py` takes `sense, why, check, hard, changes{who, becomes}, answer` (`101-103`, `396-416`): no
  `needs`, `works`, `uses`, `fail`.

With miss 1, a scene whose ruling is a plain yes with no need and no change ends "could not be settled" unless its
words fit the lists: that is `shout_watch` today. The eight example inputs can go into scenes.yaml (report, seam 2)
only after the script can carry a full act ruling.

---

## 7. Smaller things

- Report 2b: "Tables that exist in the save and are outside it today: input_outcomes, action_steps, contract_pages". A
  save made at default switches holds twelve tables: the eleven of the digest and `input_outcomes`. The other two were
  in none of the four saves I listed. And three kv keys are outside the digest: operations, presentation, telling
  (`storage/statehash.py:35-36`), so "rows kept in kv are inside it" has those three exceptions.
- Report 2c: "the 25 `DND_*` trial switches ... all off unless set to 1". `config.py:3` `ACTION_CONTRACT_DISCOVERY` is
  on unless set to 0 (it acts only under the pilot switch, `storage/campaign.py:402-407`); lines 6 and 8 are strings.
- The switch table's rows were each checked in the file named: all as the report says (config.py 5, 6, 17, 76, 86,
  92; memory.yaml:47 false; acceptance.py:36; act.py:25; interpret.yaml:6 false and :28 true; combat.yaml:9 false).
- `tools/sim/act_switch_603_test.py:13` turns `IMPROVISED_EFFECT_CHOICES` on for the whole file, so the test named
  for the shipped switch plays a path that ships off.
- The push hook refuses any Bash command whose text holds the words for a push while `.claude/.suite_passed` does not
  name HEAD. A grep for those words was refused here.
- The kept recordings' meta: commit `cbec232`, made 2026-12-09, data hash `dd9b6395...`, equal to the tree's today.

## 8. Not checked

- The report's sections 2c and 2d beyond claims 10, 11 and 14: the tools' flags and output files, HOSTED.md, the
  times and costs quoted from docs/measure, `tools/hour_run.py`, `judge_sheet.py`, `live_check.py`, `nightrun.py`.
- Section 3.2 (measurements on the real model): documents, not re-derived.
- Section 5 (prior attempts) and section 7 (seams), except where a claim above rests on them.
- The three tests said to pin the digest's table list beyond `isolation_456_test.py:124-125`.
- Whether the pod can reach the registry.
- The untracked `tools/unintended_run.py` and its script: another session's work in progress, written after the report.

## 9. Worth remembering (new facts, with where each was learned)

- Reading a kept recording's `start.db` with sqlite3, even with `mode=ro`, leaves `-shm` and `-wal` files beside it in
  the repository. Copy it to scratch first or open it with `immutable=1` (learned by doing it here).
- A fresh `simlib.campaign` entered by hand has no world state, and the first act's deed is dropped without a word;
  `g.reopen()` first opens it as the game does (run here).
- the model registry named in data/runtime/server.yaml answered this cloud session with the pinned sizes at 03:24 UTC on 2026-12-22, against the stored
  note that says cloud sessions cannot reach it; the llama.cpp repository itself is refused by the session's proxy
  (checked here with two HEAD requests). The stored note is from memory, not from the repository.
- The f470 ratchet test prints "legacy tasks this session: []" at this checkout (run here).

## Changes

2026-12-22 03:29 +0000 | claude fable 5.2 | first writing: fact-check of the tests survey at HEAD 51223b4, fourteen claims and six misses, with runs
2026-12-22 03:29 +0000 | claude fable 5.2 | three wordings made exact after a re-read (no deed claimed from a confounded run; who reads the kept ruling); the audit probe added
