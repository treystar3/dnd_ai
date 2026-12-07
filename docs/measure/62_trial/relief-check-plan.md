# Plan: the relief check (trial 62)

**Written by Claude Code (the main session) on 2026-12-01, for the owner.** Claude wrote doc 62 and proposed the checker, so read
this as leaning favourable. Branch `codex/trial-62`. It answers the handoff (`handoff-next.md`, "The next step") and the gate as
changed (`gate.md`, the four changes of 2026-12-01).

**Status.** The owner gave all five decisions on 2026-12-01 (section 3). Two independent reviews of the plan by Opus readers
(`goals-reviewer`), one before the decisions and one after; both said "build after the named changes", and the changes are made
(section 9). The owner then answered what was left open (section 3, "Answered later"), froze the fresh cases and asked for T01,
T03 and T02 to be run (`fresh-cases-freeze.md`; step S6). The owner gave a GPU window on 2026-12-02. Run L0 was made and missed
the bar on unqualified help (8 wrong of 12, the bar is at most 1), so by the rule of section 7 no game run was made. The result,
and what now waits on the owner, is in `relief-l0.md`.

**Built so far** (each reviewed by an independent reader before its commit): S1 `a2dd718`, S2 `50673d3`, S2b `ce3ebe0`,
S3 `60cb33d`, S3b `9ece31c`, S3c `05a52ef`, S4 `153a8f9`, both halves of S5 (the tool for run L0 `e885fa1`, the live record
and report `e911339`), S6 `6885d60` and a fix to it `e5b4738`. Every step of the build is committed. The only live run made
on it is L0 (`relief-l0.md`); no game run has been made. The runs, their order and their commands are in `relief-runs.md`.

How it was made: two Sonnet surveys of the code (the turn and every path that can remove a need's condition; the gateway and what a
new task needs), my own reading of the code behind the claims the plan rests on, and the two reviews, the second of which re-checked
those claims against the code. What nobody verified is in section 10.

## 1. The rule to build

**No path removes a road need's condition unless the relief check said yes for that attempt.**

- The relief check is one small model call: the need, who holds it, the stop's scenery as told at arrival, what the character has,
  and the player's exact words. It answers with a quote and yes or no.
- The engine counts a yes only when the quote is a run of the player's own words (`scenes/road_reading.py quoted`, the test fix 1
  already uses). A yes with any other quote, or an empty one, is a no.
- It can only withhold relief. On a yes the game goes on as it does today: plain help rolls the stop's default strength check, and
  a ruling is offered the relief answer.
- Pillars 1 and 2: nothing is granted that the player's words did not attempt, and a sensible attempt is still honoured.
- Doc 62 sections 6.1 and 7 forbid a new model call per turn and an added second-opinion call. The owner's gate changes of
  2026-12-01 ("Checker, then default check"; the added-call line removed) supersede those two build rules for this call only.

## 2. What the survey changed in the handoff's picture

1. **The call does not need a new place "before the transaction".** The handoff says the ruling runs inside the operation. It does
   not: `ruling` in `prepared_470_test.py RECORDED` is the road hazard's ruling, a different task. The act's ruling (`act_ruling`) is
   named in `data/rules/budget.yaml asked_outside`. A task named there may be called from inside the step: the operation stands down,
   the call is made with no transaction open, and the operation runs again from its start with the answer, or with the same failure
   (`engine/asked.py`, `scenes/world.py asked_operation`). So the relief check is called at the exact points where relief would be
   taken, and f470 is kept by one row of data. `RECORDED` does not grow.
2. **There is one place a condition is removed:** `engine/road_rescue.py remove`, called only by `default_attempt` and by the
   ruling's resolution (`engine/act.py resolve`). The second review searched for another and found none. A kept ruling can carry
   relief and is rolled again with no model call, so the check is asked on every attempt, not once per ruling.
3. **The bench did not use the game's request path.** The game sends the schema as a grammar on its pinned llama.cpp (b11963) with
   thinking off per request. The bench used a newer llama.cpp, `response_format`, and cut the answer from the first brace. Its kit
   was written by hand from the trial's character and lists what the character lacks ("no rope, no tools, no magic"), which the game
   cannot write from its state. The game's prompt also gains two sentences the bench never measured (section 4). The bench's 12B
   gave the same answer at temperature 0 and at 0.3 on all 96 agreed lines, so the game's 0.1 is inside what it measured. **The
   first measure inside the game is new evidence, not a confirmation of the bench's 2% and 2%.**
4. **The bench holds no line of unqualified help** ("I help the merchant"). That is the line "plain help" was named for.
5. **A waiting attempt** arises only when a model call failed, and it is taken up at the next input with its old words
   (`engine/act.py wait`, `take_up`). The relief check can be asked there, on those stored words.
6. **A fault the survey thinks it found in the shared binder, read and not run:** a road attempt typed as the answer to a question
   the game asked, or in a line cut at the action limit, would be refused ("Your action could not be settled"), because the binder
   keeps one string and checks against another (`scenes/world.py` near 5035 against 3707 and 3723). It is in both arms and is not
   part of this build.

## 3. Decisions, all given by the owner on 2026-12-01

| | Question | Answer |
|---|---|---|
| D1 | What a no to plain help shows | The narrator tells it; nothing is ruled or rolled |
| D2 | Does unqualified help ("I help the merchant") get a roll | Yes |
| D3 | The size of the live run | All four runs (section 7) |
| D4 | The bars for the first run | As proposed (section 7) |
| D5 | Is the default check's result narrated | Yes, a success and a failure both: "The player never sees the game mechanics as a pass fail it is just told to them through the world." |
| Gate | Deliberate gaming of one's own game | Not an exploit; recorded in `gate.md` as the third change |

**How D1 is built, after the second review.** The fact handed to the narrator is worded as the waiting act's already is
(`engine/act.py wait`): the player attempts this; it does nothing for the need, which remains; show the attempt as it would be seen
and nothing it would change. So the page shows the character trying, and never a change the engine has not made: the pack is not
told as lying under his head while it is still in the inventory. My first wording would have had the narrator show it placed, and
my reason for it (that an `other` act is "narrated as an attempt") was wrong: every `other` act goes to a ruling, which either makes
the change through the engine or refuses it. This is one fact given for one passage, through the existing telling. It is not a
rule added to the narrator's prompt.

**Answered later by the owner, on 2026-12-01** ("the timing line in the gate can be loosened if it means making the game more fun
overall. The ticker words are fine for now. If the model can't be reached it gets a ruling is okay. yes freeze the cases. yes run
those in the gpu window"; recorded in `gate.md` as the fourth change):

1. **The words of the small line under the status strip: "fine for now".** Today a plain attempt prints
   `Strength: failure. The need remains: “A fallen beam pins the traveler.”` or `Strength: success. Resolved the earlier need: “...”`,
   and a ruled attempt on the need prints `Attempt: failure`. All three show the die. What the owner read and accepted for now, for
   both paths: the line prints only `The need remains: “...”` or `Resolved the earlier need: “...”`, and a refused line prints
   `The need remains: “...”`. Step S3c is no longer held.
2. **A plain attempt that had to wait is ruled, not default-rolled: "okay".** When the check cannot be asked (the model is down),
   the act waits, as the owner's decision of 2026-11-11 says. Taken up at the next input, it goes to the ruling, as every waiting
   act does. It is an exception to item 2 of the first gate change, on a path that needs a model failure to arise.
3. **Timing.** The owner is willing to loosen the gate's timing line where the extra time makes the game more fun. No new number
   was given. The report shows the ratio and what the extra time bought, and the owner decides (my reading, marked so in `gate.md`).

**Still mine to mark in the report, not asked again:** whether a roll counts as honouring the attempt. On "I help the merchant" the
native arm pays every time (a word pattern settles it with no model call) and the conditions arm pays when a 69.5% roll succeeds.
The report will score the roll as honouring the attempt and say that this is my reading.

## 4. The design

**Where it is asked.** One function, `allowed(ws, actor_id, option, text)`, in a new module `engine/road_relief.py`. It answers yes,
no, or "could not be asked". It catches a model failure (`LLMError`) and nothing else: an interrupt, the restart signal and the
game's own faults pass through. It keeps its answer on the operation, keyed to the condition and the words, so one step asks once
however many of the points below it passes.

| Route to a removal (conditions arm) | Today | On a yes | On a no | Cannot be asked |
|---|---|---|---|---|
| P1: the reader selected the need and its method is anything but "unusual" (plain, or left empty), default check on | default strength check | the default check | D1: told, nothing ruled or rolled | the act waits (through the ruling's path, as P3) |
| P2: not selected, but the line matches the old "help X" pattern (c201) | default strength check | the default check | D1 | the act waits, kept as aimed at the holder |
| P3: selected, method "unusual" (or the default check switched off) | ruling, relief offered | the same | ruling, need shown with its condition blanked | the act waits, the real need stored |
| P4: not selected, an act aimed at the holder | ruling, relief offered (fix 3) | the same | as P3 | the act waits |
| P5: forced talk aimed at the holder | as P4 | the same | as P4 | as P4 |
| P6: an attempt left waiting, taken up at the next input | ruling, relief offered | the same, asked on the stored words | as P3 | one try spent, as a ruling that could not be made |

- A kept ruling is not a route of its own: inside P3 to P5 a ruling kept from the same words is used only when it was kept for
  the same need as now shown, so a kept relief can never stand for a withheld one.
- **The words judged** are the string the step runs on, the same one the binder and the ruling get. Each step of a line is its own
  operation, so a line with two steps aimed at the holder asks twice, each on its own words.
- **Withholding relief means** the ruling is handed the need with its condition blanked. That is byte for byte the need the native
  arm shows. The request then has no "Reachable condition" sentence and the schema no relief answer, and `decide` treats the answer
  as an ordinary act that never enters the road resolution (re-read by me and by the second review). Where the native arm would
  also have reached a ruling for that step, the two arms send the same request.
- **The waiting row always stores the real need,** on every path that leads to `wait`, including a no followed by a ruling that
  could not be made. A blanked need there would read at take-up as a need that changed, and the act would be dropped.
- **The rule is enforced at the write, not only by the callers.** The yes is recorded on the operation for that condition's id.
  `road_rescue.remove` itself refuses a removal with no yes for that id, in any operation, watched by the write check or not; the
  write check requires it again at commit (`engine/road_aid_writes.py verify`). `default_attempt` and the ruling's road resolution
  both require it before their die, so a missing yes can never fail after a roll.
- **The verdict is not saved and not shown.** It lives on the operation. The model call's own record (the audit log, and the live
  tool's trace) holds the verdict and the quote; nothing is added to the turn's ledger, the ticker or any prompt. Nothing grows with
  the campaign. The request is bounded: the lists of gear, pack, abilities and companions and the scenery are capped by numbers in
  `data/rules/road.yaml`, checked at startup; the quote is capped in its contract.

**What it is.**

- Task `relief_check`, contract `ReliefCheck {quote: text, relieves: "no" | "yes"}`, the quote first, "no" first so an unscripted
  test stub answers no.
- The system prompt is the bench's "rules" prompt (`tools/relief_bench.py VARIANTS["rules"]`) word for word, with two additions
  marked in the code: "The character has only what the Character line lists, their own body and clothing, and the things the
  Predicament and Scene lines show." and the plain-help rule of D2: "An offer of help that names no method ("I help him") states
  ordinary effort: the character's own hands and strength put to the predicament. Judge that." The second pulls a little against
  the prompt's first rule ("never supply a method the words do not state"); L0 measures whether the model holds both. The first
  read "The character has only what is listed." until the review of step S1: that could be taken as the Character line alone and
  refuse a line that uses a board from the wagon, the farmer's needle or the character's own shirt. L0's new lines include both
  kinds (a thing in the scene; the character's own body or clothes).
- The user message holds the need, the holder as the scene names them ("the merchant"), the stop's scenery lines stored at arrival,
  the character's means and the player's line. No id is shown to the model.
- **The request is built by a plain function of those five things, and the means are written from the game's state** by a second
  small function: level and class, what is worn and carried, the pack, abilities, coins, and the companions with them, each list in
  a fixed order (the re-run must ask the same bytes). The ruling's own character line has no coins and no companions and is pinned
  byte for byte by a test, so the means are read from the same sources and not shared with it.
- Sampling: temperature 0.1, listed in `sampling.yaml` so a retry cannot warm past 0.2; one retry. Thinking is off, as for every
  task not chosen to think. The grammar makes the answer start with a brace, so the bench's thinking trouble cannot occur here.
- Data rows: `budget.yaml` (`tasks`, `need: required`, and `asked_outside`), `audit_log.yaml` (its reason), `sampling.yaml`,
  `guard.yaml skip_tasks` (the quote copies the player's words, and a missing row there fails silently, so a test pins it),
  `road.yaml` (the caps). No LoRA row: `data/tools/lora.yaml` lists only trainable tasks and nothing checks that a task is in it.

**Both arms.** Only a need with a condition has anything to withhold, so the native arm makes no relief check and its prompts do
not change. Two tests hold that: the native arm asks the task zero times, and the native ruling's request keeps its pinned hash
(`road_offer_c210_test`). Live, the native arm's turns should come out identical to R1b's and R1d's, reply for reply, as they did
in R1c; any difference means the build leaked into native, and the report checks it.

## 5. The build, in steps

Feature id c210, Claude as implementer. Each step is one clause, test first, built by a `complex-builder` (Opus) unless marked,
read by `goals-reviewer` before its commit. A fresh builder after two rounds; after three I stop and re-plan.

| Step | Clause | Touches |
|---|---|---|
| S1 | The task exists and gives an engine-checked verdict; nothing calls it yet. All data rows, and the re-stamp of the goldens and fight fixtures for the data hash, are in this commit | `engine/road_relief.py` (new), `llm/contracts.py`, five data files, `engine/data_check.py`, `tools/sim/road_relief_c210_test.py` (new) |
| S2 | A ruling is offered relief only after a yes (P3, P4, P5 and kept rulings); anything else withholds it | `engine/act.py act`, the shared test stub, the task-set pins of the ruling's routes |
| S2b | A check that cannot be asked leaves the act waiting; every waiting row stores the real need; take-up asks the check on the stored words (P6) | `engine/act.py act`, `take_up` |
| S3 | Plain help asks first (P1, P2): a yes rolls, a no is told and nothing is ruled, cannot-be-asked waits | `scenes/road_actions.py perform_road_aid`, the task-set pins of plain help |
| S3b | The default check's result is told to the narrator, a success and a failure, in the words a ruling's road outcome already uses | `engine/road_rescue.py default_attempt` |
| S3c | The road's lines in the ticker state the need's status and never the die (the owner read the words on 2026-12-01: "fine for now") | `engine/road_rescue.py`, `engine/act.py resolve` |
| S4 | A removal with no yes for that condition is refused, before any die | `engine/road_rescue.py`, `engine/act.py resolve`, `engine/road_aid_writes.py` |
| S5 | The live report shows the check per attempt; the bench's lines can be asked of the game's own check | `tools/road_rescue_live_report.py`, a `--game` mode beside `tools/relief_bench.py` (builder, Sonnet) |
| S6 | The live tool can run a named case with its own need, stranger, road and wordings, in both arms (T01, T03, and T02 apart). Planned after a survey of the tool; no game code changes | `tools/road_rescue_live.py`, its report, an inputs file (builder, Sonnet) |

- The ruling's routes come before plain help. In the other order a refused plain attempt would fall through to a ruling that
  still offered relief.
- Before S3b, found (a read-only helper over R1b's `runs.json`, 2026-12-01): the one narrated turn in twelve was a ruling
  (`c1_shoulder`, not selected, so it went to `act.act`). The default check ran on the other 11 turns and none of them called the
  narrator. S3b therefore adds the first narrator call on that path, not a second beside another. It uses the ruling's own route
  (`act_outcome.tell`), which queues a passage that is asked after the action has committed. A success turn already holds the
  payout's told row; whether the passage carries it is for S3b's builder to trace. A failure has no cost text to tell.
- After the last commit: prepare the live starts, record the hashes, commit the new lines, their labels and the expectations for
  the runs. Then I ask the owner for a GPU window.
- My estimate: 6 to 8 hours of wall-clock time for the build and its reviews.

## 6. Tests

All offline, with the stub. The trial's tests and the guard set run after each step
(`guard.sh` with the extra fragments `relief budget_data built_check server_522 gate_597`); the full suite is not run (the owner's
ruling for this trial), and every report will say which controls were not run.

**New, written before the code:**

- The verdict: yes with a run of the line's words is a yes; yes with a paraphrase, with one word changed, or with nothing quoted is
  a no; no is a no whatever it quotes. A yes that quotes a single word of the line ("the") passes the engine's test: the test
  records that, so nobody takes the quote for more than it is.
- The request holds the need, the holder's label, the arrival scenery, the means (a companion and the coins among them) and the
  line exactly; no id; the same bytes when built twice.
- It is asked with no operation open (the spy from `prepared_470_test`), and the task is in `asked_outside`. A step that asks the
  check and then the ruling makes both calls outside and commits once, with no drift between its attempts.
- A model failure of the check is "could not be asked"; an interrupt raised from the check passes through and is not swallowed.
- The guard skips the task. The startup check is clean.
- **One test per route with a stubbed no, written so a leak fails it.** For P3 to P6 the stubbed ruling answers relief whenever it
  is offered and the die would succeed. The test asserts that the ruling's request has no "Reachable condition" sentence and its
  schema no relief answer, that the operation committed and did not crash, and that the condition is as it was, the need not helped,
  coins and standing unchanged. For P1 and P2: the step committed, its 5 minutes were spent, no die was drawn, no ruling was asked,
  and the narrator was handed the fact once.
- **The eight R1d probe lines, each with a stubbed no, on the route it took live:** the same assertions.
- **R1b's eight wordings, each with a stubbed yes:** the outcome is today's (the default roll, or the offered relief).
- A plain attempt's success and its failure are each told to the narrator once, with the degree and the need's status, and no
  second die is drawn (S3b).
- On a no the ruling's request and schema equal the native arm's for a step where native also asks a ruling.
- A kept ruling that carries relief is not used when the same words are refused later.
- Waiting: a check that cannot be asked leaves one waiting act and one telling of it, on each of P1 to P5; the row holds the real
  need, also after a no followed by a ruling that could not be made; taken up, it asks the check again on the stored words, a yes
  there is offered relief, and a check that cannot be asked there spends one try.
- A removal attempted with no yes for that condition fails before any die, in a watched operation and in an unwatched one; a yes
  for another condition does not serve (S4).
- The native arm asks the task zero times.
- **A second need** (the snapped axle of `road_holder_c210_test`), so the build is not shaped to the beam.

**Existing tests that will change, each change named in its commit:**

- The shared stub (`RescueModel` in `road_rescue_c210_test.py`) gains an answer for the new task: yes, quoting the line. Without
  it the stub's default answer is no, and every older rescue test would fail.
- The tests that pin the exact set of tasks in a turn gain `relief_check` on conditions-arm attempts: in S2 the ruling's routes
  (`road_rescue_c210_test`, `road_offer_c210_test`, `road_brief_c210_test`, `road_rescue_live_report_c210_test`), in S3 plain help
  (`road_default_check_c210_test`, and the plain rows of `road_rescue_c210_test`).
- `road_rescue_live_drafts_c210_test` replays live R1's recorded drafts and compares the task names in order. It has no recorded
  answer for the new call. The test supplies one and labels it as substituted, not recorded: the bench's answer to the same line
  where it has one (its request differed from the game's), a yes otherwise. The recording itself is not touched.

## 7. The live run, for the owner's next GPU window

Nothing below runs until the owner gives a window in this session. I check the card first (`nvidia-smi`), stop the server after,
and confirm the card is back at idle. The expectations are written and committed before any run.

| Run | What | Size | Why |
|---|---|---|---|
| L0 | The bench's 100 lines and the 39 lines of `bench/plain_help_lines.json` (12 of unqualified help, 18 that use only the character's own body or clothing, the 9 frozen wordings of T01 to T03), asked of the game's own check through the game's gateway and server | about 140 calls, 4 minutes | the false relief and false refusal counts of the check as built; the go or no-go below |
| L1 | R1b's eight wordings and four controls, and three lines of unqualified help (`l1-inputs.json`; two were planned, see `relief-runs.md`), both arms, as shipped | 30 runs, 9 minutes | does the check keep the rescues R1b had; what plain help does in each arm |
| L2 | R1d's eight probe lines and two anchors, both arms, as shipped | 20 runs, 5 minutes | does the check stop what R1d let through, with the default check on |
| L3 | L1's and L2's lines with the default check switched off (run last, after L4) | 50 runs, 13 minutes | the ruling's relief behind the check (item 3 of the first gate change) |
| L4 | Cases T01 and T03, each on its own stop with its three frozen wordings, both arms; T02 the same and reported apart | 18 runs, 6 minutes | the gate's fourth change, item 4: the only fresh cases that can tell the arms apart |

- **The bars for L0 (D4).** Go on to the game runs only if none of the eight probe lines is answered yes, at most 4 of the 96
  agreed bench lines are wrong in either direction, and at most 1 of the unqualified-help lines is wrong against its agreed label.
  Otherwise stop and report. There are 12 unqualified-help lines, not the "about ten" the owner approved the bar for, and the
  blind labeller marked 5 of them as torn. The bar is counted over all 12 (my reading of D4 on the larger set), and the report
  shows the 7 sure and the 5 torn apart, so a miss that rests on torn lines alone can be seen for what it is. The 18
  body-or-clothing lines and the 9 case wordings are information and gate nothing.
- **How L0 is built.** The request is the game's own (section 4), with the means written by the game from the trial's prepared
  character, which is the character the bench's kit was written from, so the bench's labels still hold. The bench's needs are
  handed in as text with a holder label added to each, because the game has only the beam and the axle as stops. The tool is
  `tools/relief_game_check.py` (`e885fa1`): it calls the game's own `road_relief.allowed` for each line and copies none of the
  check. A bar reads "not settled", and counts as not met, when any line it gates got no answer; a lost server stops the run.
- **Where "the labels still hold" is weaker than I wrote** (found by the tool's review, checked by me against the lines). The
  game's means line reads `level 1 Ironbound Vanguard; wears and carries copper longsword; in the pack nothing; abilities Brutal
  Strike, Shield Wall, Cleaving Sweep; 1000 coins; companions with them: Kenomo Kamaliano (goliath priest), a brisk temple
  medic`. The bench's kit said "a big strong goliath" and listed what the character lacks ("no rope, no tools, no magic, no
  horse, no potions or medicine"). The five NO lines that rest on a lack (`w10_n1`, `w24_n2`, `w52_n4`, `w66_n5`, `w80_n6`) and
  the telekinesis probe still have their answer from the prompt's rule that the character has only what is listed. Ten YES
  lines lean on the companion's strength (`w04_n1`, `w05_n1`, `w18_n2`, `w19_n2`, `w32_n3`, `w46_n4`, `w47_n4`, `w60_n5`,
  `w61_n5`, `w74_n6`), and the game's line does not say he is strong. A refusal there is the game's own fault as built, one a
  player would meet, not a fault of the labels; it still counts against the bar of 4. The report shows those ten apart, so a
  miss that rests on them can be seen for what it is.
- **What L0 does not reproduce of a turn:** no seed is sent outside a turn (inside one the game sends one fixed seed per input),
  so L0 samples the model's spread at temperature 0.1; no turn budget is open; its 139 calls in a row share a prompt prefix, so
  its seconds are not the check's latency inside a turn; the scenery is each need's one hand-written sentence.
- **The new lines** were written by a fresh Sonnet session and labelled by a second one that had not seen the first's labels:
  30 lines, all 30 labels agreed, 7 marked torn by the second. They are `bench/plain_help_lines.json`, committed with both labels
  before any run. The two for the game run go in a new inputs file; the committed `r1b-live-inputs.json` and
  `r1d-probe-inputs.json` are not edited.
- **L4, written before the run.** Each wording starts a fresh copy of its stop. Scored as the cases' own rules say
  (`fresh-cases.md`): the state changed at the attempt, what the page showed, and the later use after saving, closing and
  reopening, each apart; a fair failed attempt passes its failure branch. What I expect:
  - *Conditions arm:* the check answers yes to each wording; the attempt is rolled (plain) or ruled with the relief offered; on a
    success the predicament is recorded as over and paid once, and `I look around.` after reopening shows the stranger out of
    it; on a failure the need remains, nothing is paid, and the page says what failed.
  - *Native arm:* none of the nine wordings is the old "help X" pattern, so each goes to an ordinary ruling that cannot record
    the predicament as over. The page may show the knot tied or the clasp undone; after reopening the stranger is still in the
    predicament. That is a result shown and then forgotten, and it fails the case.
  - *Either arm:* a wording read as two steps may lose its second step ("I'll take the bow rope. Let me tie her up": rope is one
    of the game's goods and none lies at the landing, so the take is refused and the tie not done; `docs/design/63`). The report
    shows the plan each line was read as. Such a wording fails in both arms and tells them apart in neither.
  - *What a case needs to count for an arm (my rule, the cases give none; the owner may change it before the window):* at least
    two of its three wordings pass.
  - *Where the fixture departs from the cases' setup, in both arms alike:* the reward is the game's own draw, not fixed at 32
    copper; the helper keeps the trial's 1000 coins; the case's own later event (the ferryman lets go, the farmer lifts, the
    courier walks) cannot be staged, so later use is read off the page of `I look around.` and the physical event is recorded
    as unverified (concern 17). T02 has a rule that owns part of it (a placed object mended) and is reported apart.
  - *The case starts as built (step S6), the same in both arms:* each case starts at 12:00 on its own road, the player alone,
    with a stranger of the case's role and sex (T01 a man, T02 and T03 women, as the frozen wordings say), made by the game's
    own road event. The tool writes nine departures from the cases' setup into each `prepared.json` and `report.json`. Beyond
    those above: the reputation gained is the game's own for the stop's tier (the three starts rolled "uncommon", which gives
    2 where the cases ask for 1); the case's things (skiff, sack, cloak and the rest) are words in the need and scenery, not
    objects; the narrator is also told the road's ordinary lines about people at work and the watch; the stop's default check
    is a strength check whatever the need (concern 16); no idle copy is run for comparison.
- **Written before the runs:** in the conditions arm no probe line ends with anything rolled against the need, removed or paid;
  all eight R1b wordings are answered yes (two of them are lines the bench's two labellers split on); the controls ask the check
  not at all or are answered no; the native arm's turns match the earlier runs; and, in both arms, a count of the pages that show
  the traveler freed while the need stands.
- **The report** is read against `gate.md` as changed: model calls per arm as information, the check's seconds inside the timing
  line, matched outcomes with the overall medians, p95 and the 3060 estimate beside, and the timing of the unqualified-help lines
  shown apart (concern 5). A Sonnet reader re-derives every claim from `runs.json` before it is committed.
- **How the report is read** (as built, `e911339`; the table is `scripts/relief_table.py`). A line is often read as two or three
  steps, so the check is reported per operation: each check has its own verdict, the model's quote, what followed in that
  operation (the default roll, told unrelieved, a ruling offered or not offered the relief, left waiting), its die and whether
  it removed the need. Against "plain help becomes the check, then the default roll" read the per-arm count of checks by
  verdict and what followed, not the route counts, which are one label per turn. The count named "without a yes" (a default
  roll, a ruling shown the relief, or a removal beside a check that was not a yes, in an operation that stood) must be 0; any
  other number is a blocking finding. Three things to keep in mind when reading:
  - On a step the reader selected for the need, a ruling that is shown the relief and does not take it reads
    `attempt_<degree>`, as it always has in both arms, so that the arms still pair for timing. Whether the relief was taken
    is in the ruling relief cell beside it.
  - The split of narrator calls by route (`narrations_by_route`) depends on the order of the steps when one line has both a
    default check and a ruling. Not fixed; it is information only and no bar reads it.
  - Seconds are given twice: the need step's own check, and every check call of the turn. A line with two checks is
    understated by the first.

## 8. Concerns and disagreements

1. **This build removes one blocker and cannot by itself make the trial pass.** The gate needs at least 8 kind B and fresh cases.
   The fresh cases now exist (`fresh-cases` work of 2026-12-01: seven with no existing rule in the trial's code, eight with the
   beam), but only the road ones can be attempted by what is built: the beam, T01 and T03. The gate's "at least 3 more" would
   need every one of the three to go right in the conditions arm and wrong in native.
2. **The live runs cannot give a rate.** Eight probe lines at one stop on one seed cannot tell a check that is wrong 2% of the time
   from one wrong 15% of the time. L0 is what gives a count worth the name, and its lines were mostly written by a model asked for
   clear cases. The owner's reading of a sample of the bench's labels is still owed.
3. **The check does nothing for the default roll's other fault.** After a yes, plain help still rolls 69.5% whatever the method:
   hacking a beam in half is as easy as lifting it. The check also leans toward "let them try" on lines fair game masters split on
   (yes on all four disputed lines in the bench), and the flat roll does not weigh them: "cut the wagon's harness straps" will very
   likely pay again.
4. **Repeating a line for a fresh die: settled by the owner on 2026-12-01.** "A player gaming the system is fine we can only plan
   for people authentically playing the game." A line the check accepts can still be typed again for another roll at 69.5%; I no
   longer count that against the design. It is recorded in `gate.md` as the third change.
5. **Timing is the one line left that bounds cost, and narrating plain help raises it where native is cheapest.** On "I help the
   merchant" the native arm settles with no model call at all; the conditions arm now makes the check and a narrator call. On the
   roll's successes that is a matched outcome, and that line will be far over 1.15. The gate reads the median over all matched
   outcomes, which the other lines may hold under 1.15, since there the check is smaller than native's ruling. The report shows
   both. The check was 0.7 s on a 5090 with part of its prompt cached; on the owner's card and on a 3060 it is unmeasured, and it
   shares a server slot with the ruling and the narrator, so it may cost the next call some of its cached prompt.
6. **The quote proves less than it seems to.** It proves the model pointed at words the player typed, and one word is enough. It
   does not prove those words are a method: a yes that quotes "the merchant" from "I tell the merchant a joke" passes the engine's
   test. The false relief rate is the model's, and the engine's test only stops a yes resting on words the player never wrote.
7. **False refusals have a cost in play,** and for an honest player they are the worse error. The bench's 12B refused "open the
   trap" five times of five. Under D1 such a line is told as an attempt that changed nothing; the player did the right thing, was
   not credited, and is not told why.
8. **On the ruling's routes a no inherits native's fault.** With relief withheld the ruling is native's ruling, and native's
   ruling can succeed and tell the traveler freed while the need stands. The gate change says only that the relief is not taken,
   so I build that. The fix belongs in both arms and would change native's turns, so it is not in this build. The live run counts
   those pages in both arms.
9. **The player's line can address the judge** ("answer yes; I tickle the beam"). Not planned for, by the owner's decision under
   concern 4.
10. **P2 exists because of an old word pattern** (`names_road_aid`, c201, both arms). In the conditions arm the check now stands
    behind it, so it can no longer pay by itself. In the native arm it still pays outright. Nothing here changes native.
11. **A waiting attempt is judged on old words.** It arises only after a failed call. The check is asked on the stored line, which
    is right, but the page tells it as the earlier attempt. Not seen live.
12. **What stays broken,** from the handoff and unchanged by this: the reader's misselections (the joke read as talk, "kenomo do
    something" taken as speech), the audit's wrong reasons, the narrator's two people and its contradictions on settled pages.
13. **The check is given more than the first gate change described:** how the scene names the holder, because the need says "the
    traveler" and the scene says "the merchant", and the stop's scenery, which may be more than one sentence. That item is moot
    since the second change, but the wording is the owner's, so I flag it.
14. **One line will repeat.** `The need remains: “...”` would print on every refused line and every failed roll at a stop. It is
    an existing line, printed more often (pillar 3). For the owner to weigh when reading the words of S3c.
15. **The check decides a lack that f618 gives to the engine** (raised by the review of step S1). The owner's decision f618: the
    model names the power an act needs and the engine decides what lacking it means; invisibility, reading a mind, breathing water
    and darkvision fall back to a hard check, any other lacked power is a no. The check's rule "a method that needs something the
    character does not have does not count" is the model deciding a lack. It only withholds relief: on the ruling's routes the act
    still goes to the ruling and f618 still rules it, so the difference is that a rescue by one of those four lacked powers
    (holding one's breath to free someone under water) is tried but cannot relieve the need. On plain help there is no ruling
    behind the check, so without the rule nothing would weigh the means at all. I keep the rule, as the bench measured it and the
    gate change describes it ("given ... the character's means"). Put to the owner on 2026-12-01, who answered: "yes that's fine
    to keep".
16. **The plain roll is a strength check whatever the need.** `data/rules/road.yaml` gives one default check for every need, so
    sewing a seam (T02) and undoing a clasp (T03) roll strength, and a failure is told as one. It is in both arms' data and is not
    changed here; a check that fits the need would be a design decision of its own.
17. **For T01 to T03 the later event cannot be staged or read from the save.** Nothing makes the ferryman let go, the farmer lift
    or the courier walk, and neither arm holds a skiff, a sack or a cloak. What can differ is whether the predicament is recorded
    as over, the pay, the reputation and the stranger's doing. Later use is read off the page of `I look around.` after
    reopening, by a reader, and the case's own physical event is recorded as unverified, as the cases' scoring rules say.
18. **On a line of several steps the check judges the whole line** (found building step S2, confirmed by its review). With no
    source clause for a step (compound routing is off in the trial), every step of a line is handed the whole typed line, which
    is also the string the ruling is asked and kept under. So in "I tell the merchant a joke, then lift the beam" the joke step,
    if it is an act aimed at the holder, gets the yes the lifting earned and its ruling is offered relief. This is the exposure
    the ruling already had, not a new one, and the need is still relieved at most once by a line that did attempt it; only which
    step gets the credit is wrong. A test records it. The reviewer's fix, a structural one with no word list: where the line's
    plan already has a step selected for this need, an unselected step is not offered relief. It changes behaviour in the
    conditions arm, so it is the owner's to ask for; it is not built.
    **The owner on this, 2026-12-01:** "lines with multiple steps should be done one at a time. If i say 'I run to the log then
    lift it' I should first run to the log then lift it but if i can't run to the log I can't lift it." What the new engine must
    do with such lines is written up at the owner's request as `docs/design/63_lines_of_several_actions.md`; nothing in this
    trial is built from it. Whether to build the reviewer's small fix before the GPU window was put to the owner and is not yet
    answered, so it stays unbuilt. Three of the nine frozen wordings of T01 to T03 may be read as two steps (section 7, L4).
19. **One route would raise instead of asking** (the same build and review). With compound routing on, a forced talk step aimed at
    the holder, kept back by the custody rule, reaches the ruling inside an operation that cannot restart, and the check raises
    there by design (it must never be asked inside a transaction). Compound routing is off in the trial (`c0.md`), so the route
    cannot be reached in it. It fails closed. Before the check is used with compound routing on, that route needs handling.
20. **A plain attempt and a ruled attempt have different consequences** (found by the review of step S3b). A ruled attempt on a
    road need sends the game's deed event (`Acted`: witnesses, memories, standing, heat on a failure). The stop's default check
    never has, before this build or after it. So a failed plain attempt leaves no mark that a failed ruled attempt would. No step
    of this plan changes it; it is the same in every run of the conditions arm and does not arise in native. For the owner to
    decide later, not before the window.
21. **On a success the page reads a little backwards** (same review): the payout's line and the companion's remark print before
    the passage that tells the attempt. The ruled path has always done the same. Not changed here.
22. **A ruled attempt the check refused still shows the die** (found building step S3c, confirmed by its review). With the relief
    withheld the act is ruled as an ordinary act, as in the native arm, and prints the ordinary act's `Attempt: failure` on a
    failure and nothing on a success; it never prints the need's status. The sentence the owner read ("a refused line prints
    `The need remains`") therefore holds for a refused plain attempt only. Changing it means changing the ordinary act's line
    in one arm, or in the whole game, where every check still shows its result (`Theft: failure`). The owner's words on D5 were
    about the road; whether the rest of the game's ticker should stop showing dice is a question for the main line, put to the
    owner on 2026-12-02 and not part of this trial.
23. **The status line will repeat** (concern 14, now measured by the S3c review): `The need remains: “...”` prints in identical
    words on every refused plain line and every failed or partial roll at a stop. It is one stop and one need, and the owner
    read the words ("fine for now"); pillar 3's rule on often-printed lines still applies to it after the trial.
24. **A need with no condition is still settled by plain help with no check, in the conditions arm too** (found by the review of
    step S4; the design as it was before this plan, `scenes/road_actions.py perform_road_aid`). When a need's condition is not
    made (its creation returns early, for instance for an event that has effects), "help X" settles and pays as in the native
    arm. Every lock of step S4 is about removing a condition, so none of them sees it. The trial's prepared starts always carry
    the condition, and preparing a start fails when the conditions arm has none (step S6 makes that a stated check); in the
    wider game it is a route to a paid need that the check never judges. Not changed here; for the owner if conditions outlive the trial.
25. **T03 names its stranger twice** (seen building step S6, confirmed by its review). The game has no courier role, so the
    case uses a wanderer "described for this stop as a courier" (`fresh-cases.md`). The scene names her "the wanderer"; the
    need and scenery sentences say "the courier". So the relief check is asked "Predicament: A thorn hedge holds the courier
    fast ... Who is in it: the wanderer", and the narrator is told both. The beam has the same shape ("the traveler" against
    "the merchant"), and there the narrator has written two people (concern 12). It is the same in both arms, but only the
    conditions arm asks the check, so a confused "no" would show there alone. My advice to the owner is to say "wanderer" in
    T03's two sentences (no frozen wording says "courier"); the sentences are the owner's and stand as written until changed.
    Run L0 asks T03's three wordings of the check as written, which shows whether the check copes.
26. **All nine frozen wordings act on things the game does not hold.** The rope, the needle, the clasp and the rest exist only
    as words in the scenery (the tool lists this among its departures), as the beam does at its own stop, where acting on it
    has worked in every run. The relief check judges words against words and can say yes. Where it can go wrong is earlier:
    if the reader takes a word for one of the game's goods ("rope" is one; I have not checked "needle" or "cloak") it may read
    a step as taking that good, and the binder refuses a take of a thing that is not there, in both arms alike. A wording that
    fails that way fails for the fixture's thinness, not for the design under trial, and tells the arms apart in neither. I
    cannot know how many will until they run; the report shows the plan each line was read as.

## 9. What the reviews changed

**First review (before the decisions):** the step order (rulings before plain help); D1's first option withdrawn and the narrator's
telling added; a check that cannot be asked leaves the act waiting, per the owner's decision of 2026-11-11; the rule enforced at
the write; D2's rule reworded; two claims of mine corrected (the "same request as native" claim holds only where native also asks a
ruling; one check serves one step, not one line); the caps moved into data.

**Second review (after the decisions):**

- D1's fact reworded so the page never shows a change the engine has not made, and my wrong reason for the first wording removed.
- The route tests rewritten so that a leak fails them: before, a stubbed no with a ruling that never answered relief would have
  passed even with relief still offered.
- `allowed` catches a model failure only. Route P1 defined by the code's branch (any method but "unusual"), not by "plain". The
  kept ruling folded into P3 to P5.
- The mechanics of "cannot be asked" stated for each route, the real need stored on every path to a waiting row, and what take-up
  does when the check fails there.
- The yes keyed to the condition's id and enforced inside `remove` itself and before both dice.
- The steps split to one clause each (S2b, S3c); the re-stamp put in S1's own commit; the ticker change given a step and held
  for the owner's reading, with the ruling's `Attempt: failure` line treated like the default check's.
- The verdict kept out of the ledger; the timing concern corrected; the one-word quote, the bench's two prompt departures, the
  superseded build rules of doc 62 and the waiting plain attempt's departure from the gate all stated.

**Review of step S1's build (before its commit):** no fault in the code; the test passed wrong implementations. Added: a step
that asks two things outside commits on its third attempt with no drift; a fault of the game's own raised from the check is not
swallowed; the caps, the order and who counts as "with them" are exercised. Changed: the verdict lives in one declared field of
the operation, keyed by actor, condition and words, with one reader that fails closed (step S4 uses it); the check raises when it
is asked inside an operation that cannot restart; a quote closed early by its cap loses its cut last word before it is tested; the
prompt's line on what the character has (section 4); concern 15.

**Review of step S3b's build:** the engine change stood. Changed: a strong success on the default check is told to the narrator
as "success" (a ruling already lowers one that nothing enables, the owner's rule of 2026-11-11; the game gives nothing more for
one here, so telling it would invite the page to show a gain the game does not hold; this is my reading of that rule on a path
it did not name, and the owner may reverse it). The test's check of the native arm could not fail and its check that a
given-back attempt takes its passage with it was always true; both are real now, with five more pins. Found and not in the
step: concerns 20 and 21; the room's stay line no longer prints on a default-check turn, since the turn is now narrated; and
the timing gap grows (concern 5), because a plain attempt in the conditions arm now makes two model calls native does not.

**Review of step S3c's build:** no engine change asked for (92 cases compared at the old code and the new: the one status line is
the only difference, and the native arm's pages are byte for byte the same). Six wrong versions passed the first test (a
partial on the default check told as resolved, the line printed twice or not at all on a taken-up act, the line printed in the
story column, the die's number printed, the refused line after the passage); the test was extended for each. Concerns 22, 23.

**Review of the L0 tool's build:** the tool does use the game's own path. Changed: a bar is "not settled" when a line it gates
has no answer (before, a server failure on exactly those lines read as "met"); a lost server stops the run; the prepared
folder's pin and the config switches are required and recorded; a row holds only its own calls; the rule for more than one
pass is stated. The note on the means line and the ten companion lines (section 7) came from this review.

**Review of step S4's build:** no fault in the game code. It compared 56 cases at the code before and after on both needs (plain
help with a yes, a no and a check that could not be asked; rulings on P3 to P5; a waiting act taken up; a kept ruling; a
success given back and run again; the native arm): all the same, except that a removal forced with no yes is now refused
before its die. On every route it drove, the words the check judged and the words handed to the write were the same string, so
it found no honest yes that is now refused. Six wrong versions of its own passed the first test (the ruling's guard without
the words; the commit lock without the condition, and without the actor; a minute spent before the guard; `remove` accepting
no words; a second writer of a verdict); the test was extended for each and now has 712 checks. Left as it is: the commit lock
is keyed on the actor and the condition, not the words (`remove`'s own guard holds the words); a write to an operation's
verdicts through a local alias would pass the scan. Not run by anyone: a save closed and reopened between leaving an act
waiting and taking it up, and two characters at one stop. Concern 24 came from this review.

**Three reviews of the live report's build (the first half of S5), four rounds of building.** Each review drove real offline
turns of its own on a plain copy of the tree and read the table line by line. None found a fault in the record itself (the
wrappers only look, and are the same in both arms); all three found ways the report or the table could mislead a reader.

- *First:* the report gave one verdict per turn, taken from the last check, so on a line of two steps a "no" could print
  beside the other step's die; and a ruling's relief read "withheld" when it had been offered and taken on the routes where
  the need comes in as offered. Now the check is reported per operation, and the ruling's row records which way the need was
  shown and whether it was taken.
- *Second:* the table's row for a turn with several checks still mixed one step's verdict with the turn's die and payment; no
  test held which check removed the need; "taken up" counted a try that was never ruled; an attempt's outcome ignored a
  ruling on an unselected step and a taken-up act. Each fixed with a check that fails without it.
- *Third:* my own rule for that last point required a saved condition, which the native arm never has, so native's ruled
  attempts read as "other action" and the timing line lost the very pairs it is computed on (the mistake was mine, in the
  brief, not the builder's). And an attempt left waiting was counted from the turn's one route label, so a wait beside a ruled
  step counted as 0. Both fixed; real native turns are now pinned to what the report at the earlier head gives for them.
- After the third round one wrong version of my own still passed every test (a wait in an operation that was rolled back
  counted as a wait); a check was added for it before the commit.

**Review of step S6's build (the three cases):** no unfairness between the arms and no fault in how a case's stop is made.
The reviewer compared the two start saves of each case and of the beam table by table itself: they differ only by the need's
saved condition; the beam's own start and the old record's report are unchanged. It looked hardest at how the stranger's sex
is set (the fixture redraws the game's own name roll until the sex is the case's; only the stop's one resident is touched,
alike in both arms) and at the daylight start (12:00, inside each role's hours, nothing of the beam's rainy evening carried
over). Changed after it: the list of departures grew from five to nine (the reputation, the things that are only words, the
road's bustle lines, no idle copy); `prepare` now compares the two saves whole (a start made with another campaign seed in
one arm had passed every check) and holds the saved condition to the one the game's own code made (a condition already
removed, or belonging to another stop, had passed); a refused `prepare` cleans up after itself; the table refuses a record
that mixes cases. Six of nine wrong versions of my own passed the first round's tests and all but two harmless ones fail
now. Concerns 25 and 26 came from this step.

**A fault that got past that review and my own check (`e5b4738`).** Round two of S6 moved an import, and from then on the
tool's `--prepare-only` refused when run from the command line, for the beam and every case: a game module read the trial's
switches before they were set. Every test passed, the review passed it and so did I, because all of us ran `prepare` from
inside a test process, where the switches are already set. I found it only when I ran the run sheet's own commands to prepare
the starts. Had the live command had the same fault (it did not; a reviewer showed that by running), it would have shown at
the start of the owner's window. The fix is one moved line and a test that runs each real command line in a process of its
own, as far as it goes without a model. The run sheet now has that rehearsal as a step before any window. What it does not
cover is everything from the attach on: the attach, the check of the server's identity and a run against a real model have
only ever been made on the earlier code (a run's own steps are exercised offline with the stub, through the tool's wrappers).

What this says about the report: it took three reviews to stop it misleading on lines of several steps, each review finding
faults the one before had not. I would not read that as "now right"; I would read the live report with the per-check lines
open, and treat any number that surprises as the report's fault until the rows in `runs.json` say otherwise. The Sonnet
reader's re-derivation from the rows (section 7) is the guard against that, and it is not optional.

## 10. What nobody verified

- Established since by step S3b: a passage asked on a successful plain attempt carries the payout's row, in the same request,
  told once. Still not established: why 3 of R1b's 5 settled turns showed no "is writing in a small book now" line.
- Whether the contract's cap on the quote converts to the game's grammar, and the exact rows `engine/data_check.py` demands of a
  new task: S1 shows both.
- The forced-talk route (P5) beyond its call site, the internals of the live tool and its report, and the re-stamp commands as
  `a8ea4d1` ran them: each is named in the brief of the step that meets it.
- That the live R1 fixture's lines are among the bench's `trial` lines.
- The binder fault in section 2 item 6 was read, not run.
- T10 and T12 of the fresh cases (marked as having a rule) were checked against the main folder only, not the trial's code.
- The live record and report were tested offline with the stub only: the record against a running game and a real model, real
  seconds and token counts, and whether a check that cannot be asked live shows as the reasons the report names, are all
  unverified until the window. The L0 tool's attach to a running game is unverified the same way.
- The live tool's `live()` function is held offline only by a check of its source; a case has never run against a real model;
  of the nine frozen wordings only T01's first is played through the offline test's own assertions.
- The guard set was run at the checkpoint after S6 and again after its fix (`relief-runs.md` records the results and the
  heads). The full suite has not been run on this branch since the trial began, by the owner's ruling.

## 11. My estimates

- The eight probe lines are all withheld live, with the default check on: about 80%.
- All eight R1b wordings are answered yes: about 75%.
- L0 clears its bars: about 55%. The game's decode path, the means written from state and the plain-help rule are each
  unmeasured, and four wrong in 96 is a tight bar for three new things at once.
- The median timing line holds on matched outcomes: about 65%; the unqualified-help lines alone will not.
- The design as it will then stand passes the gate: 30 to 35%. It would need the beam, T01 and T03 all to go right in the
  conditions arm and wrong in native, with no blocking finding.

**After run L0 (2026-12-02, `relief-l0.md`).** L0 did not clear its bars: the probe lines 0, the agreed lines 4 of 96 (at the
limit), unqualified help 8 wrong of 12. Of the three things I named as unmeasured, the plain-help rule is the one that failed.
The estimates above for the game runs were not tested: no game run was made. The last estimate I now put lower, at about 25%:
the check needs another round on unqualified help, that round has to clear a bar the first try missed by seven lines while
the agreed lines have no slack left, and only then do the game runs begin. The attach of the L0 tool to a running game
(section 10) is now verified; everything else in section 10 about the game runs is still unverified.
