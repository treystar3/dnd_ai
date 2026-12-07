# 70. The engine we have, the engine we want, and what to change now

**What this is.** A map of the whole engine as it stands, set against the long-term design of doc 67. Each part gets a
verdict: keep, extend, or replace now. It was made on 2026-12-03 at the owner's request, from ten surveys of the code.

**Status.** A proposal, in its first draft. Nothing in it is approved, built or measured. It changes no code. Its code
claims were fact-checked once (section 10).

**It does not replace doc 67.** Doc 67 says what the engine should do for a player. This says what the code already
does toward that, what stands in the way, and in what order to change it.

**Its plan is carried forward in doc 72.** Sections 2, 4 to 7 and 9 here are the first form of the plan. Doc 72 ties
in doc 71 and refines them, and where the two differ doc 72 stands. Sections 1 and 3, the map, are not repeated there.

---

## 0. Read this first

### 0.1 The owner's words `[owner, 2026-12-03]`

- "We have done a few iterations of building then rebuilding because planning fell short. I want to really drill down
  and make sure that we have a concrete plan before moving on."
- "Please make the emphasis be on the long term vision of the engine we are building. I want this iteration to require
  more tweaks and refinement not a full rewrite. I would rather spend a longer time planning now then another rewrite
  later."
- "If a past part of this project needs to be rewritten as well to fix the long term vision of this project I would
  want to do that now when it is least expensive. I don't want to make changes to make changes but if certain parts
  of the code are holding the rest back I want that fixed."

### 0.2 The bar a design must pass before it is built `[owner approved, 2026-12-03]`

1. **A touch list made by search.** Every function the design changes or calls, every caller, and everyone who reads
   what it writes. For each, the design says: changed, or unchanged and why.
2. **No "nothing else reads this" without the list that proves it.**
3. **Every test named by the fault it catches.** A test that cannot fail is cut.
4. **A freeze.** Once a design passes, its text changes only by a numbered amendment that passes 1 to 3 again.
5. **Concrete means:** a fact checker finds no false code claim, and one fresh reader finds no must-fix, on text not
   edited since.

### 0.3 How claims are marked

- `[counted: S03]` a count made by search; the survey named gives the pattern, so it can be repeated.
- `[read: S03]` read in the code by that survey.
- `[checked]` checked by me on 2026-12-03 with a command given in section 10.
- `[mine]` my own judgment. Every verdict is `[mine]`.

The surveys are kept word for word in `docs/design/70_engine_map/`. Each lists what it did not cover.

| | Survey | File |
|---|---|---|
| S01 | The turn: from a typed line to saved state | `S01_turn.md` |
| S02 | Every reader of a typed line | `S02_readers.md` |
| S03 | Things and who holds them | `S03_things.md` |
| S04 | Lasting facts on people and things, and fights | `S04_lasting_facts.md` |
| S05 | Improvised acts and the world's answers | `S05_improvised_and_world.md` |
| S06 | The turn's record and the page | `S06_record_and_page.md` |
| S07 | One player or several | `S07_several_players.md` |
| S08 | History, switches and tests | `S08_history.md` |
| S09 | The earlier audits and plans, against today's code | `S09_prior_audits.md` |
| S10 | Every model call | `S10_model_calls.md` |

The surveys read the trial branch (`codex/trial-62`). Section 1.2 says why that matters.

### 0.4 The whole of it on one page `[mine]`

1. **Most of the engine's machinery is sound and stays.** The turn, operations, the turn's record, the model layer,
   the fight's effects, the registry of entities and the improvised act were each built with care, and the improvised
   act already does much of what doc 67 designs as new.
2. **Five things hold the rest back.** Each is shown by counts, not by taste.
   - Handlers do everything themselves: they find things by name, move them, print results and save.
   - A thing has three unlike records and about thirty finders that disagree.
   - A step's result is whichever of 558 notes a handler printed.
   - The typed line is read by word patterns before and after the model, and sixteen trial readers sit beside the one
     that ships (sixteen more calls, in fifteen files).
   - Close to three lines in ten of the trial branch are code the working line does not have, and about 17,800 of
     them sit in modules that only a switch that ships off can reach.
3. **The cure is seven commitments, not a new engine.** They are the few things that every handler touches, so they
   are the only things that would cost a rewrite to change later (section 2). Each has a small working forerunner in
   the code already.
4. **Handlers are then moved onto them one kind of action at a time,** each move deleting the code it replaces. That
   is the rewrite of a past part. I recommend it, and section 3.2 gives the evidence.
5. **Two decisions come before any design:** which tree the engine stands on, and whether a change may still be built
   as a second path behind a switch (section 9).
6. **Docs 68 and 69 do not survive as they are.** Seven of their nine features are absorbed by the commitments, and
   the two documents rest on three pieces of code that the working line does not have (sections 1.2 and 6).
7. **This is the newest plan in a line of plans that were left part-built** (section 5). What is different is in
   section 10, and you should hold me to it.

---

## 1. What the surveys found

### 1.1 The numbers

| | Count | Source |
|---|---|---|
| Python outside the tools, trial branch | 132,551 lines | `[checked]` |
| Python outside the tools, working line `play/faults` | 94,283 lines | `[checked]` |
| `scenes/world.py`: trial branch, working line | 7,052 lines; 5,181 lines | `[checked]` |
| Commits since 2026-10-09 | 909 | `[counted: S08]` |
| Commits that touched `scenes/world.py` | about 225, one in four | `[counted: S08]` |
| Commit subjects that read as a correction of earlier behaviour | 165 to 207, by how the word pattern is drawn | `[counted: S08; checked again]` |
| Feature numbers with more than one commit | 47 of 379; c210 has 25, f545 has 15 | `[counted: S08]` |
| Bases of the one scene class; its methods | 34; 292 | `[counted: S09]` |
| Kinds of action | 41 | `[counted: S02]` |
| Call sites that ask a model to read the typed line; shipped | 17; 1 | `[counted: S10]` |
| Intercepts that can take a line before the reader; repairs after it | 13; 28 | `[counted: S02]` |
| Settings `config.py` reads from the environment: trial branch, working line | 35; 10. The 25 more are feature switches. | `[checked]` |
| Switches in `data/rules` that ship off | 15 on-off and 3 set to "off", picked by reading; not all are trials | `[counted: S08]` |
| Stores a thing can be in | about 20 | `[read: S03]` |
| Finders and word helpers for things | about 30 | `[read: S03]` |
| Direct look-ups of a typed name in a pack, in gear or among carried things | 56, through seven finder calls | `[counted: S03]` |
| Places that move, make or destroy a thing | about 45 | `[read: S03]` |
| Call sites of `console.note`; `action_result`; `console.ledger` | 558; 84; 61 | `[counted: S06]` |
| Kinds of row in the turn's record; calls that write one | 24; 62 | `[counted: S06]` |
| Homes of a lasting fact about a person or thing | eight groups of them | `[read: S04]` |
| Model task names; call sites | 63; 150 | `[counted: S10]` |
| `self.player` in `scenes/` | 792 | `[counted: S07]` |
| Test files; their lines; kept recordings | 948; 167,514; 3 | `[counted: S08; checked again]` |

### 1.2 There are two trees, and the designs were fitted to the larger one

The working line is `play/faults`. The trial branch left it on 2026-11-27 and is 80 commits ahead: 53 are documents,
25 are c210, one unites Codex's worktrees (c171), and one pins "the c172-c209 sandbox for the doc 62 comparison"
`[counted: S08]`. `main` is not the base: it is 126 commits behind the working line and has 8 of its own
`[counted: S08]`.

The trial branch adds about 40,480 lines of code outside the tools, in about 270 files of which 137 are new
`[counted: S08]`. These do not exist on the working line `[checked]`:

- `console.action_result`, `operation.transfer` and `llm/passage_checks.py`. Rounds three and four of the readers told
  me I was building a second of each, and docs 68 and 69 were rebuilt on them.
- `engine/outcome_prose.py`, `engine/interpreter_context.py`, `scenes/compound_turn.py`. Three of the four readers of
  a `failed` row that I found on 2026-12-03 are in these files.
- A scene for each character (guests), the receipts of inputs, the road need of c210 and everything it stands on.

So docs 68 and 69 cannot be built on the working line as written, and nobody has decided that the trial branch is the
base. Your rule for Codex branches is that they are a sandbox, merged only after your approval. This is decision 1.

### 1.3 The same faults have been named before

Earlier audits named the faults this map names, and the plans made for them were left part-built `[read: S09]`.

| The complaint | Named in | What became of the fix |
|---|---|---|
| A typed line is read several times, by patterns and by the model | Docs 26, 32, 33, 39, 41, 61, 64, 65 | Doc 39 (one reader) was approved on 2026-11-22. Nothing of it is built. |
| The narrator says what the game does not hold | Docs 26, 32, 40, 41, 58, 61, 64, 65 | Doc 40 was approved on 2026-11-22. Its step 0 is built; steps 1 to 6 are not recorded as built. |
| Features are wired by hand for each case | Docs 26, 33, 39, 64, 65 | Doc 26's items 6 to 10 have no plan of their own. Doc 33 has related features; none is recorded as built. |
| An open act lands in a closed list of changes | Docs 01, 41, 64, 65 | Trial 62, behind a switch that ships off |
| The code assumes one player | Docs 12, 26, 64, 65 | Part built (f630 to f633, the ratchets) |

Doc 41 said on 2026-11-22: "Plans are being written faster than they are closed." Doc 33 planned 341 features in 22
phases; four phases are built `[read: S09]`. Doc 26 judged on 2026-11-17 that replacing the scene class was "high risk
for little gain", when its main file was 4,450 lines `[read: S09]`. Two weeks later that file is 5,181 lines on the
working line and 7,052 on the trial branch `[checked]`.

---

## 2. What is costly to change later

**The principle `[mine]`.** A plan cannot be right about everything. It can be right about the few things every
handler touches, and leave the rest cheap to change. A thing is costly to change later when hundreds of call sites
depend on its shape. The counts in section 1.1 say which things those are.

**Seven commitments.** If these are right, later work is tweaks. Each has a forerunner in the code.

| | The commitment | Why it is costly later | Its forerunner today |
|---|---|---|---|
| 1 | **A step is bound before it runs.** Reading gives a step. Binding turns every name in it into a reference the engine holds, or refuses. A rule never looks a name up. | 56 look-ups inside handlers, through seven finder calls `[counted: S03]` | The act's targets by code, `engine/targets.py` `[read: S05]` |
| 2 | **One resolver, one way to reduce a word.** Words or a code go in; a reference (which store, which id) comes out. | About 30 finders, four plural rules `[read: S03]` | `objects.same_thing`; `inventory._stem` |
| 3 | **One mover for each kind of change.** Only it changes who holds a thing, and it writes the row. | About 45 places move a thing; many write no row `[read: S03]` | `purse.move` for coin (40 call sites); `to_pack` into a pack (28 to 30, by three counts) `[counted: S03]` |
| 4 | **A result is declared, not printed.** One function takes the row and holds the engine's line for it. | 558 notes `[counted: S06]` | `console.action_result` (84 call sites, trial branch only) |
| 5 | **One view of what holds on a person or thing, by one id.** | Eight groups of homes, three id schemes for one hire `[read: S04]` | `truth._present_people`; the registry of entities |
| 6 | **A rule has three parts in a fixed order:** check (reads only, may refuse), ask (the model, outside the transaction), apply (writes only through 3 and 4). It runs inside today's operation. | 41 kinds, 292 methods `[counted: S02, S09]` | `engine/act.py`: ask outside, check the answer, resolve `[read: S05]` |
| 7 | **Everything takes the acting character's id.** Nothing is remembered on the scene object or on a module. | 792 uses of `self.player` `[counted: S07]` | The actor context (f631 to f633); `player_of` |

**Cheap to change later, so the plan may be rough about them `[mine]`:** which kinds of action exist; every wording;
every number; what the model is asked and how; which model call reads the line; the caps; what a tag means.

**What follows for doc 67 `[mine]`.** Doc 67 designed a new operation, a new store for holds and a new list of what a
character can do. None of the three is needed as new machinery:

- Its `operation(rule, ...)` is commitment 6 run inside today's operation. There is no second operation model to
  bridge to.
- Its general store for holds is a kind of entity on the registry that exists (section 3.9).
- Its list of what a character can reach grows out of `targets.targets_for`, which already builds one for every
  improvised act (section 3.8).

---

## 3. The map

| | Part | Verdict `[mine]` |
|---|---|---|
| 3.1 | The turn's machinery | **Keep.** Three small repairs. |
| 3.2 | The scene class and its handlers | **Replace now, in place:** one kind at a time onto the commitments. Not a new engine beside it. |
| 3.3 | Things: finders and moves | **Replace now:** one resolver, one mover. The stores stay, behind them. |
| 3.4 | The page: how a result is shown | **Extend:** results declared through one function. Keep the door and the hold. |
| 3.5 | The turn's record | **Keep.** |
| 3.6 | The recordings | **Extend:** a re-stamp that says what changed, and a wider recording. |
| 3.7 | The readers of a line | **Replace,** behind commitment 1, once measured. |
| 3.8 | Improvised acts and the world's answers | **Keep and extend.** It is doc 67's sections 6 and 8 already. |
| 3.9 | Lasting facts and fights | **Keep the fight. Add** the view, and holds on the registry. |
| 3.10 | Trial paths behind switches | **Remove** (decision 1). |
| 3.11 | Several players | **Keep the base.** It comes with each kind moved. |
| 3.12 | The model layer | **Keep.** |
| 3.13 | The startup check and the tests | **Keep.** Their cost is counted in every design. |

### 3.1 The turn's machinery: keep

**What exists `[read: S01]`.** An input arms a fence: any save outside an operation is a fault. An operation is one
database transaction and one record. What an operation says is held and shown after it commits. A model call that must
not sit inside a transaction is asked outside: the operation stands down, the call is made, and the operation runs
again with the answer (`engine/asked.py`). What a failed operation puts back in memory is declared in a table
(`engine/actor.py`, f720) `[read: S09]`.

**Why keep `[mine]`.** It was built for exactly the faults it prevents, it is pinned by tests, and nothing in four
rounds of reading traced a fault to it.

**Three repairs.**
- The rule "a model call goes before its transaction" is counted by a list that misses some calls: a call made inside
  a restartable operation, for a task not on the asked-outside list, is made inside the transaction and never counted
  (`llm/gateway.py` 204 to 213) `[read: S01]`.
- Memory is put back after a failure in three ways, and the one named `reload_after_rollback` is used only by tools
  `[read: S01]`.
- A second driver of a whole line, `handle()`, runs with no operation and no fence, for tests and tools `[read: S01]`.

### 3.2 The scene class and its handlers: replace now, in place

**What exists.** One class of 34 bases and 292 methods `[counted: S09]`. A step reaches its handler through one line,
but about twenty branches take a step before that line, most of them trial paths, and about 50 places call a handler
directly `[read: S01]`. Inside, each handler finds its own things, moves them, prints its own result and saves: 513
calls that save, in 85 files `[counted: S01]`.

**The evidence that it holds the rest back.**
- One commit in four touches `scenes/world.py`, and it leads the correction commits with 40 `[counted: S08]`.
- Every reason a design of mine was sent back, in four rounds, was a fact about what a handler does or who calls it.
- Doc 26 named it and judged it not worth replacing; doc 64 records a later split into services as partly done. It
  has grown since (section 1.3) `[read: S09]`.

**Why not a new engine beside it `[mine]`.** That has been tried here several times as a second path behind a switch,
and the paths were left (section 3.10). The class's size is the symptom. The cause is that it has no commitments 1 to
4 to call, so every handler grows its own.

**What changes.** A handler is rewritten in the three-part shape of commitment 6, one kind of action at a time. The
feature that moves a kind deletes that kind's look-ups, its own moves and its result notes. A counting test holds each
total and may only fall, as `line_patterns_648_test` and `first_player_748_test` do today `[read: S09]`.

**Its cost, honestly `[mine]`.** 41 kinds, and tests that call handlers directly on about 255 lines in about 110 files
`[counted: S01]`. I cannot give a time. Section 7 orders it so that the game stays playable after every feature.

### 3.3 Things: replace the finders and the moves now

**What exists `[read: S03]`.**
- Three unlike records of a thing. An item with an id: in a pack, worn, in the item box, on the ground, in a
  merchant's stock, given to a person. A loose thing kept as an entity: lying in a place, or carried in a hand, at
  most four. A key item with an id made from its name. Hidden things are bare records on a place or a person.
- "Lying here" is two stores, tried one after the other.
- A sale destroys the item; nobody holds it after. A person has no coin.
- About thirty finders. `inventory.find("rope ladder")` returns the rope. `objects.find("rope")` returns a rope
  ladder. "Torches" does not find the torch in a pack. The survey works each case by hand from the code.
- Into a pack most things go through one function, `to_pack`; five other places put an item in a pack themselves. Out
  of a pack there is no such function: dropping, storing, wearing, using, a gift to a hire, and a fight's use of an
  item each do it themselves, and several write no row.
- One finder has no caller at all, and four tags are never read by name.

**The evidence that it holds the rest back.** The fleece fault (a thing told as pocketed and kept nowhere) and every
fault doc 68 sets out to mend come from here: a thing cannot cross from one record to another, and two finders
disagree about which thing was meant.

**What changes `[mine]`.** One resolver and one mover (commitments 2 and 3), with a table in data of which moves are
allowed between which stores. Handlers stop naming a store. The three records stay as they are behind the two
functions, so merging them later would be a change in one place. Whether to merge them at all is question 4.

### 3.4 The page: declare results

**What exists `[read: S06]`.** One door cleans the words of the story (debug lines, start-up lines and the credits are
exempt), and operations hold their output until they commit. Both are sound. What is said is scattered: 558 notes,
of which nobody can say which are results.

**What changes `[mine]`.** Commitment 4. A row of the turn's record and the engine's line for it are made by one call.
Then "the result comes before the prose" (your decision of 2026-11-23) is a property of that call, the narrator is sent
the same rows, and the checks on a passage read the same rows.

**Until every kind is moved,** doc 69's `settle_page` would do it by reordering what a step printed. That is a bridge
that the finished work removes. Question 5 asks whether you want the bridge.

### 3.5 The turn's record: keep

24 kinds of row, each declared; coin written by one function `[read: S06]`. What it lacks is that the other changes
have no single writer, which commitments 3 and 4 supply. Three kinds have no writer and no reader. Most readers read a
row by its fields, not its kind; `refused` has the most readers by kind, and `failed` has four `[read: S06]`.

### 3.6 The recordings: extend

**What exists `[read: S06]`.** A replay compares every row of the turn's record as whole text, every operation's rows,
how each reached the page, and a hash of what was shown. A new field on a row, or a reworded line, stops every
recording that holds such a row or line; an added operation or model call stops each recording it happens in. They
hold 24 rows between them, of 8 of the 24 kinds. They have been
re-stamped 40 to 50 times each by correction commits `[counted: S08]`.

**Why it matters now `[mine]`.** Every step of this plan changes rows. A gate that fires on every feature and covers a
third of the kinds will be re-stamped by habit, which is no gate.

**What changes `[mine]`.** Two tools and no change to the game. A re-stamp that prints what differs by class (a new
field on rows of one kind; wording only; state) and refuses anything not named beforehand. And before a kind is moved,
a recording of what that kind does today on each of its branches, to compare after.

### 3.7 The readers of a line: replace, once measured

**What exists `[read: S02]`.** As shipped: 13 intercepts that can take a line before the reader (by word patterns, in
those the survey read); then one model call whose slots are free strings; then 28 repairs with no model; then an audit
of two to four more model calls when a flag is raised, for example by two steps or more, an improvised step, or money
words. Read, not run: in a town the exit intercept takes "I buy a torch, then head north" before any model sees it,
and nothing reads the purchase. Beside the shipped reader, sixteen more calls in fifteen files read the line behind
switches; their modules come to about 13,800 lines, with some counted twice `[counted: S02]`.

**The evidence that it holds the rest back.** It is the oldest complaint (section 1.3), its approved cure was never
built, and your limit "no regex or word list deciding meaning" is broken at three stages.

**What changes `[mine]`.** Doc 39's one reader, with doc 67's codes: each kind declares its slots, and the model may
only pick from what is on offer. But the engine must not depend on it. Commitment 1 is the seam: a rule receives bound
references, whoever read the line. Today's reader can feed the binder with words; the one reader later feeds it codes.
So the reader can be replaced, measured and replaced again without touching a rule.

**This is the part paper cannot settle** (section 8). The kinds table (`engine/actions.py`) is sound and is what the
slots are added to.

### 3.8 Improvised acts and the world's answers: keep and extend

**What exists `[read: S05]`.** `engine/act.py` already:
- builds a list of what the character can act on, each with a code, and a schema so the model can pick only those;
- asks its one ruling outside the transaction;
- checks the ruling, rolls the engine's die, and writes;
- keeps the ruling for the same act in the same circumstances (64 for each character, 60 days);
- cuts a great success to a plain one unless something real enabled it (your ruling of 2026-11-11);
- makes what an act needs (a part of the place, a person, a thing) with caps, and keeps an act waiting when the model
  cannot be asked.

**What it cannot do.** Its changes come from a closed list. It never touches coin or a pack, and a thing it makes is a
loose thing, never an item. That is the fleece hole.

**What changes `[mine]`.** Doc 67's sections 6 and 8 are rewritten as changes to this module. The closed list gains the
general changes the commitments make possible: a thing taken or handed over (through the mover), a hold placed or
freed (section 3.9). The older ruler in `engine/ruling.py`, still asked inside a transaction for one case on a road, is
folded in. Four formulas for the odds become one. The cap on new people, kept on the scene object and not saved,
moves to the save.

### 3.9 Lasting facts and fights: keep the fight, add the view

**What exists `[read: S04]`.** A fight keeps its effects as rows whose kinds are data, written only by
`engine/effects.py` behind a fence, saved with every operation. It is the best-fenced part of the engine. Outside a
fight a lasting fact has eight groups of homes and no function answers "what holds on this person now". A registry of
entities exists, with states checked against data and every change published; its field for "a condition and the
minute it ends" has no reader. c210 did not use it: its condition sits in the acting player's own record, with a copy
as text on the person.

**What changes `[mine]`.**
- One read-only view over the homes (commitment 5), with one id for a person inside and outside a fight.
- A hold is a kind of entity on the registry. c210's condition moves there, onto the one it is about. As built, a fact
  about a carter lives in one player's record, which cannot be right for several players.
- The homes are not merged. I found no fault that merging them would mend, and that would be change for its own sake.

### 3.10 Trial paths behind switches: remove

**What exists.** `config.py` reads 35 settings from the environment on the trial branch against 10 on the working
line; the 25 more are feature switches `[checked]`. 18 switches in data ship off `[counted: S08]`. Behind them: sixteen
more reading calls and their modules, about 13,800 lines; trade paths, about 4,200 lines, part of them inside the
13,800; and branches inside the turn and the improvised act `[counted: S02; read: S03]`. Model task names are reused
for unlike jobs: 45 of the 54 call sites of two tasks are calls that only a trial switch reaches, by the survey's
count of which modules import them `[counted: S10]`.

**Why it holds the rest back `[mine]`.** Every touch list has to cover paths that never run for a player. Three of
the four readers that broke my latest correction are trial code.

**What changes.** Decisions 1 and 2.

### 3.11 Several players: keep the base

The working pieces exist: an actor context for each character, saved state already kept by character, by place or by
campaign `[read: S07]`. What assumes one player is 792 uses of `self.player`, one fight for a campaign, and no round
that gathers lines from several players. Two faults for later: `ledger.told()` ignores whose a row is, and the one
caller that asks for a viewer's rows passes a person's id where every writer uses a character's `[read: S07]`.

**What changes `[mine]`.** Nothing of its own now. Each commitment takes the acting character's id, so each kind moved
onto them stops assuming one player, and the existing counting test falls.

### 3.12 The model layer: keep

One door for every call that asks the model for text (embeddings go another way), a budget that prices a call before
it is made, contracts checked at the door, and one place where most checks on what the model wrote are made before a
player sees it `[read: S10]`. The 60 seconds is an estimate priced from a
card's measured speeds, not a clock, and the card on file is the 4070 Ti Super `[read: S10]`.

### 3.13 The startup check and the tests: keep

`engine/data_check.py` is the second most changed code file, and its main function is 690 lines `[counted: S08]`. The tests
are larger than the game. By one rough count 199 test files hold a check on exact prose `[counted: S06]`. Neither blocks the
design. Both are a cost on every feature, so every touch list counts the tests it will move.

---

## 4. One turn, after the plan

Nothing here is a new engine. The outer function is today's `turn()`; the inner block is today's operation.

```
turn(actor, line):
    plan = read(actor, line)                    # MODEL. Today's reader at first; the one reader later (3.7)
    for step in plan, in order:
        bound = bind(actor, step)               # commitment 1
        if bound is a refusal: result(its row); halt or go on, as the kind says today
        with operation("action:" + step.kind):  # today's: one transaction, one record
            rule = RULES[step.kind]             # commitment 6
            no = rule.check(actor, bound)       # reads only
            if no: result(no)                   # a refused or failed row, written by construction
            else:
                answers = rule.ask(actor, bound)        # model calls, asked outside as today
                rule.apply(actor, bound, answers)       # writes only through move, purse.move, place, end
    tell(actor)                                 # the engine's lines of each step, then its prose

bind(actor, step):
    for each slot the kind declares:            # engine/actions.py, with typed slots (doc 39)
        ref = resolve(actor, the slot's words or code, among = what this kind may act on)
        none      -> a refused row: nothing by that name
        several   -> a question back to the player, as today
    return the step with references where the words were

resolve(actor, words, among):                   # commitment 2
    candidates = what this character holds or can reach, from the stores named in `among`:
                 pack, hands, worn, key items, lying here, fixed here, people here, ways out
    one scoring rule and one way of reducing a word, for all of them
    return Ref(store, id) | none | several

move(actor, ref, to, n, why):                   # commitment 3
    refuse unless data allows this pair of stores for this kind of thing
    change the stores                           # the only code that does
    result(row(kind by the table, of=actor, thing, n, from, to, why))

result(row):                                    # commitment 4
    add the row to the turn's record
    hold the engine's line for it, ahead of this step's prose
    # the narrator is sent the row; the checks on its passage read the row

holds_on(id, viewer):                           # commitment 5
    for each home of lasting facts: yield what it holds on id, as {kind, since, until, source, known_to}
```

**What a later change looks like under this `[mine]`.** A new kind of action is a row in the kinds table and a rule of
three parts. A new store for things is a line in the resolver and a row in the mover's table. A new reader is a new
`read()`. None of them touches another handler.

---

## 5. What becomes of the earlier plans

| Plan | What becomes of it `[mine]` |
|---|---|
| Doc 39, one reader (approved, unbuilt) | Absorbed. Its typed slots are what `bind` fills; its reader is section 3.7. |
| Doc 40, what the turn did (approved, step 0 built) | Absorbed. `result()` is its one record. Its steps 1 to 6 are re-listed against this map before any is built. |
| Doc 33, 18 phases unbuilt | Not absorbed. Each phase is re-read against this map first: much of it concerns code that section 3.2 replaces. I have not read it phase by phase. |
| Doc 26, items 6 to 10 | Item 9 (a narrow contract for the scene) is the commitments. The rest stay open. |
| Docs 58 and 61 | Superseded. Their paths are among the trial paths of section 3.10. |
| Trial 62, c210 | Its method stays: a hold, and a freeing that is judged, rolled and checked. Where the hold is kept changes (3.9). |
| Doc 67 | Stays as the direction for what a player can do. It must be rewritten where section 2 differs from it. Not done here. |
| Docs 68 and 69 | Section 6. |

---

## 6. Where the nine features land

| Feature | What becomes of it `[mine]` |
|---|---|
| c216, a thing with no slot is not equipped | Stands. Small, and independent of everything here. Not checked on the working line. |
| c219, a keepsake is an item | Stands. It is what a loose thing becomes when the mover puts it in a pack. |
| c217, every move leaves a row | Absorbed by `move()`. The row is written by the one function, not added at some sites while the others stay as they are. |
| c218, a thing in hand | Absorbed by `resolve()` and the mover's table. The hand is one of the stores it looks in, for every kind of action, with no guard of its own. |
| c220, a loose bit of the place is kept | Recast. "Pick up" of a thing nobody listed asks the world through the improvised act's own path for a needed thing (3.8), then moves it. No new question, contract or store. This needs its own design. |
| c221, the result before the prose | Absorbed by `result()`. `settle_page` only if you want the bridge (question 5). |
| c222, a step that does not happen leaves a row | Absorbed by commitment 6: a check that refuses writes its row by construction. The readers of those rows that I found on 2026-12-03 are listed in that design. |
| c223 and c224, a passage held to counts and sums | Stand as designs, since they read rows. But they rest on `llm/passage_checks.py`, which the working line does not have. They wait on decision 1. |

---

## 7. The order of work `[mine]`

Each stage gets its own design, taken to the bar of section 0.2, before any of it is built. No stage adds a switch.

| Stage | What | Model? | What it deletes |
|---|---|---|---|
| 0 | Decisions 1 and 2. The survey of what the trial branch does with every switch off is doc 71. If the trial branch is chosen, the 50 features that are off or tools-only are removed here. | No | Those 50 features |
| 1 | The safety net: the re-stamp tool, and a recording of what each kind does today (3.6). | No | |
| 2 | The commitments, each built once: the one way to reduce a word and `resolve`; `move`; `result`. No handler is changed yet, so no behaviour changes. | No | The finder and the tags that nothing uses |
| 3 | Kinds moved onto them, a few at a time, the most played first. Each feature states the behaviour it changes, by name. | No | That kind's look-ups, moves and result notes |
| 4 | The view of lasting facts; holds on the registry; the improvised act's list of changes opened; c210 re-homed (3.8, 3.9). | The act's ruling, as today | The older ruler; three of four odds formulas |
| 5 | The one reader, measured outside the game first (3.7). | Yes | The intercepts, the repairs and the audit, as each is shown to be unneeded |
| 6 | Asking the world as one mechanism; the party's round (doc 67 sections 6 and 11). | Yes | |

**Stages 1 to 3 have no model in them.** They can be designed, checked and built without a graphics card, and each
leaves the game playable.

---

## 8. What paper cannot settle, and the check for each

| Unknown | The check | Needs |
|---|---|---|
| Whether the model fills typed slots with codes well enough | A bench outside the game, bars written first. c209's 0 of 109 was a different front door and does not answer it. | A window on your card |
| The time on the minimum card for the reader and an act | Price the new requests at the minimum card's speeds with the budget's own estimate; then one real run. | Paper first; then a 3060 or a rented one |
| Which thing a line picks, old finders against the one resolver | Run the 307 recorded readings and the recordings through both, and list every difference. | A tool, no model |
| What the tests pin, kind by kind | A search: the tests that reach each handler. It is part of every touch list. | Nothing |
| What the trial branch does with every switch off | The survey of stage 0. | Nothing |
| Whether a moved handler is smaller and plainer | A rehearsal: one kind moved in a throwaway copy, its findings kept and the code thrown away. | Your say, since this session changes no code |

---

## 9. Yours to decide

1. **Which tree does the engine stand on?** Surveyed later on 2026-12-03 in doc 71, which replaces this question with
   three. In the first form of this draft I leaned to the working line, believing the trial branch added mostly
   switched-off trials and a short list of pieces worth carrying over. The survey says otherwise: 45 of Codex's 95
   built features run for every player, two of them are the owner's own decisions, and nothing can be carried across
   piece by piece. I now recommend the trial branch, with the 50 features that are off or tools-only removed first
   (doc 71, section 7).
2. **May a change still be built as a second path behind a switch?** I recommend no: a change replaces what it changes
   in the same feature, and measuring a model is done in a tool outside the game. This would be a rule in GOALS.md. I
   will propose exact wording only if you say yes.
3. **Is the scene's handler layer moved onto the commitments now** (stages 2 and 3)? This is the rewrite of a past
   part. I recommend yes, on the evidence of section 3.2. The other course is to build the commitments and use them
   only for new work, which leaves the 56 look-ups and 558 notes in place.
4. **Are the three records of a thing merged into one?** I recommend not now. Behind the resolver and the mover it can
   be done later in one place, and I found no fault that needs it first.
5. **Do you want `settle_page` as a bridge,** so the result comes first for every kind at once, before the kinds are
   moved? It is small and is removed at the end. Without it the result comes first kind by kind.
6. **The trial readers and trade paths:** removed whole, or is any of them something you want kept?
7. **Does feature work on the working line pause** while kinds are moved? Two lines changing the same handlers will
   drift, and 53 files are uncommitted in the main folder today.
8. **When stage 5 nears, a window on your card** for the reader's bench.

Still open from before: doc 67's nine questions, doc 68's eleven and doc 69's eight. Most lose their subject if this
map is taken; I will say which once you have answered 1 to 3.

---

## 10. How far to trust this

- **It is one day's work.** Ten helpers surveyed the code by search and count, on a smaller model, with no advice
  asked of them. I read six of their reports in full and the main sections of the other four. Each report lists what
  it did not cover, and those lists are long.
- **The verdicts are my judgment.** The surveys give facts; "holds the rest back" is a reading of them.
- **Counts marked "about" are not exact.**
- **Nothing here is measured in play.** Whether the model can do its part of section 3.7 is unknown.
- **I have not costed the conversion.** 41 kinds is the only size I can give.
- **I did not survey what the trial branch does with every switch off.** Decision 1 rests on that.
- **This is the newest plan in a line of plans** (section 1.3). What I think is different: it mostly says keep; its
  core is three functions with no model in them and no switch; it says what happens to every earlier plan; and each
  stage deletes what it replaces. Whether that is enough is yours to judge, and the first test is whether stage 2's
  design passes the bar of section 0.2.
- **The fact check, 2026-12-03.** Two more helpers checked every claim about the code in sections 0.4 to 3 and 5 to 7
  against the code itself, 170 claims in all. Their reports are kept beside the surveys as `FC_A.md` and `FC_B.md`.

  | | Right | Close | Wrong | Could not be checked |
  |---|---|---|---|---|
  | Sections 0.4, 1 and 2 (60 claims) | 45 | 12 | 2 | 1 |
  | Sections 3, 5, 6 and 7 (110 claims) | 87 | 16 | 1 | 6 |

  The three wrong ones were mine, each a count worded more strongly than the code supports: that a third of the trial
  branch sits behind switches (it is about 13 percent; three lines in ten is what the working line lacks); "56
  look-ups, each with its own finder" (seven finder calls); and "into a pack there is one function" (five other places
  put an item in a pack). All three and the 28 close ones are corrected above. Seven rows, six claims, could not be
  checked again and stand on the surveys or on my own reading alone: how often the recordings were re-stamped, the 40
  correction commits on the scene's main file, the number of homes of a lasting fact (in both halves), the 199 test
  files, that nothing gathers several players into a round, and that three of the four readers of a `failed` row are
  trial code.
- **By the bar of section 0.2 this draft is not yet concrete.** It has been edited since the check, and no fresh reader
  has read it. It is here for your decisions first, because decisions 1 to 3 change what a reader would be reading.

**The commands behind `[checked]`,** run in the trial worktree:
- lines of Python outside the tools: `git ls-files '*.py'`, without `tools/`, through `wc -l`; for the working line,
  the same list from `git ls-tree -r play/faults` with `git show play/faults:<file> | wc -l`;
- whether a file is on the working line: `git cat-file -e play/faults:<file>`;
- whether a name is: `git grep -c <name> play/faults -- <file>` (no output means none);
- settings read from the environment: `grep -c 'environ.get("DND_' config.py`, and the same on
  `git show play/faults:config.py`.
