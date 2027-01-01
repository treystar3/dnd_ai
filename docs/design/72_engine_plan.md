# 72. The engine plan

**What this is.** The one document a builder is handed for the engine's rewrite. With this file and the repository
a builder can find where to start, build each milestone that is ready, and see exactly where a design or a decision
of the owner's is still missing.

**The rewrite is under way.** Its method is holds and freeing holds. A hold is a fact that no existing rule owns,
kept on a person or a thing. Freeing a hold is the player's attempt, judged, rolled and checked. That method is
built so far in trial 62 (feature c210). Its hold, its check and its roll sit behind
a switch that ships off, and its gate is not passed (doc 71, section 2). This document is how the rest of the
engine is brought onto shared pieces that the method can stand on. B1 (c267) and B2 (c268) are on `main`.
Game actions still use their existing item lookups and receipts.

**Status.** Third draft, 2026-12-03, with the owner's three rulings of 2026-12-04 recorded (8.15) and the
corrections of a blind evaluation and a review of the same day made (12). B1 and B2 landed on 2026-12-08. On 2026-12-09 the owner set B3's combined landing order, approved B4 once B3 lands, and approved B5 after B4 lands, Stage 0 and the receipt repairs (§4.6). The owner's decisions are listed in 11.1
and marked `[owner]` where they are used. Everything else is the author's proposal, and the choices in it that
change what a player sees are gathered for the owner in 11.3.

**Which document governs.** This one. Docs 72a, 72b, 72c and 73, and the files in their folders (`CHECKS.md`,
`RUN.md`, `RUN_CODE.md`, `SUITE.md`, `FACTS.md`), are evidence: what was run, checked and read on the way here.
Their rules are written out in this document with every amendment already applied, so a builder never has to join
an old paragraph to a later amendment. Where one of them says something different from this document, this
document stands. For the December 9 owner rulings on stage 4a, the numbered amendment linked in §8 governs the older rehearsal passages until its text is folded in after B3.

---

## 0. Start here

### 0.1 Where to start

1. **Start each task branch from `main`.** The owner chose the `codex/trial-62` engine on 2026-12-03. That line
   is now in `main` under the owner's one-line setup (see `00_start_here.md`, section 2).
2. **The owner approves each build by name (D1).** The owner approved B1 and then B2 on 2026-12-08. Before starting another,
   check its named approval, its predecessors in the build order and the decisions listed for it in 0.2 and 11.3.
   Earlier builds bring their own decisions. D16 is open by choice. D41 requires a far-side attempt design before 4b reaches players.
3. **Do not merge the branch and do not push it** without the owner's word. The project's rule is that the whole
   suite passes before a push (`CLAUDE.md`).
4. **Take a baseline first.** Install what the branch asks for (`pip install -r requirements.txt`; the trial branch
   added the packages `cryptography` and `segno`, c140). Then run the suite on the branch before you change anything
   (`python tools/run_suite.py`; on Windows set `PYTHONUTF8=1`). Expect every file to pass: 948 of 948 passed on the
   branch itself on 2026-12-04, at commit `f6fc7b7` `[suite, on the branch]`. That commit (f871) mended the five
   failures of upkeep that the run behind the owner's choice of tree had found (`72_engine_plan/SUITE.md`; 11.1,
   item 19). Run it from a folder whose path does not hold the word "scratch": `questions_gone_860` leaves out every
   file under such a path, so it reads no game code there, and fails. `python tools/run_suite.py --passed` answers
   at once whether a full run has passed on the files as they are now. A failure on the branch is yours to explain
   before you build.
5. **Build in this order:** B1, B2, combined B3, B4, B5 (section 4), then stage 4a (section 8). Stage 0 belongs after B3 lands and before B5. Integrate c272 and settle its two behavioral findings before B5 uses receipts (§4.6). The tool B6 (5.2) depends
   on none of them and may be built at any point. Stage 4b (section 9) cannot be built yet. Section 7 has the
   whole order, with the stages that are not designed.
6. **Follow the ground rules of section 3 in every build,** and the project's own rules (`CLAUDE.md`, `AGENTS.md`,
   `GOALS.md`).
7. **Number the build when it starts.** A build by Claude takes the next `fNNN`, one by Codex the next `cNNN`, as
   `AGENTS.md` says: first check the commit subjects on every branch, the work in progress, and the reservation
   notes in the shared git folder (`info/cNNN.md`), and the numbers design briefs have named. On 2026-12-04: f868
   was work in progress on the working line; f871 was taken on this branch; c211 to c215 were reserved; and an
   unbuilt plan, doc 66a, names c216 and c217 for its two features, which would be f869 and f870 on the working
   line. So the next free numbers were f872 and c218 `[read]`. They move: check again.
8. **What a build's commit carries.** Commit only when the owner asks (`AGENTS.md`, among the rules that hold for
   every agent). Before it: the suite in full (ground rule 8) and a review of the diff against `GOALS.md` (for
   Claude, the `goals-reviewer`, `CLAUDE.md`). The subject is `fNNN: <what> (pillar N)`, or `cNNN: ...`, with the
   eight checklist items of `GOALS.md` in the body. A build that shows a player nothing names no pillar: it writes
   `(infrastructure; checklist ...)`, as f871 and f791 do `[read: git log]`. A commit that changes the state of a
   plan changes its row in `docs/design/00_start_here.md` in the same commit (`CLAUDE.md`): the first build of doc
   72 makes doc 72's row in that page's section 5 "part built", naming the builds built, and brings that page's row
   for the rewrite (its section 3.2) up to date. Never push without the owner's word (item 3).

### 0.2 What can be built from this document, and what cannot

"Ready" means: the section gives the records, the pseudocode, the existing functions it calls, the files it
touches, the tests, and every difference a player would see. It does not mean approved (0.1, item 2). The last
column names only the decisions a build adds. B5 needs B1 to B4 built, and so every decision in their rows too;
stage 4a needs B1 to B5 built, and so every decision in theirs.

| Milestone | Specified in | State | The owner's decisions it waits on (11.3) |
|---|---|---|---|
| **B1 (c267)** one way to reduce a word, one list, one resolver | 4.2 | Integrated into `main` on 2026-12-08 from `codex/doc72-b1` (base `fd9f6cc`) | D1 approved 2026-12-08 |
| **B2 (c268)** a result is declared | 4.3 | Integrated into `main` on 2026-12-08. Its follow-up c272 (4.3) integrated (2026-12-21) in `receipt_facts_c272_test`: gate 1 met and pinned in `test_sayless_fact_named_once`; gate 2 met under the standalone rule (a deal reads the same alone and beside an unrelated shown receipt) and pinned in `test_shop_receipts_agree`, the owner ruled on 2026-12-21 that this rule stands | D1, D2 and D3 approved 2026-12-08 |
| **B3 (c269 with c270/c273)** one mover | 4.4 | Five routes on the uncommitted candidate. Land the three together after the full suite on the exact landing tree and a Claude re-check of the changed lines, then owner approval. | D1 and D4–D8 settled |
| **B4** binding | 4.5 | Owner approved construction once B3 lands. | D1, D9 and D10 settled |
| **B5** `drop` and `discard` moved | 4.6 | Built as f1176 (2026-12-30). c272 integrated (2026-12-21): gate 1 met and pinned in `test_sayless_fact_named_once`; gate 2 met under the standalone rule (a deal reads the same alone and beside an unrelated shown receipt) and pinned in `test_shop_receipts_agree`, the owner ruled on 2026-12-21 that this rule stands (§4.6). | D1 and D11–D14 settled |
| **The fences** | 5.1 (each is specified with its build) | Ready with B1, B3 and B5 | None of their own |
| **B6** a read-only tool that lists lasting facts | 5.2 | Built as f922: `tools/holds_report.py`, test `holds_report_f922_test`. Its scope, its read-only opening and its tests were written out on 2026-12-04, after a review | D1 |
| **Stage 4a** the first unfamiliar action, the ruling supplied | Section 8 | Earlier scratch rehearsals and the December 9 amendment exercise the engine with supplied rulings. Ordinary pickup and the receipt/identity gates are in §8.7. 4a places no typed action on the new placing path. | D1 for this build. D15, D17–D24, D42–D44 and D46 ruled December 9. D16 remains open by choice. |
| **Stage 4b** the same for an ordinary player | Section 9 | **Not ready.** The interface and the engine's checks are designed and run. The safeguard of intent is not designed, nothing was measured with a model, and about twelve existing code paths would ignore a bar (8.14) | D25, D27 and the owner’s model window. D26 and D45 have directions. D41 requires the far-side attempt design before 4b reaches players. See §8 for the D46 amendment and the separate roll question. |
| **Stage 0** the 50 switched-off features come out | 6.3 | After B3 lands and before B5. Each removal's lines are located when it is built. Finished with f1175 (2026-12-30). | D36 settled 2026-12-09 |
| **Stage 1** the safety net | Section 7, one line | **Not designed** | A design |
| `store` and `retrieve` moved | 5.3 | Their particulars are listed. Each needs a touch list made first | D31 |
| **Stages 5 to 8** the other kinds, the rest of holds, the one reader, the party's round | Section 7, an outline | **Not designed** | A design each |

### 0.3 The plan on one page `[mine]`

1. **The engine is not replaced. Seven commitments are added to it,** and the handlers are moved onto them one
   kind of action at a time (section 2).
2. **None of the seven is new machinery.** Each grows from something the code already does in one corner.
3. **Each is held in place by a fence:** a test that names the one module allowed to write, or a count that may
   only fall. The project already fences a fight this way.
4. **What a player sees change, build by build.** B1 and B2 leave existing item lookup and receipts in place. B2 also preserves
   an explicitly empty NPC audience when a fact is saved (4.3). The first commands to use the result and binding APIs are in B5. **Combined B3** keeps the loose thing just made or set down when its place reaches the cap of 12 (D4). The paired inventory changes retain distinct lots in separate slots, let a player choose between their outcomes, and identify the actual lot credited to a pack (§4.4, §11.1). B5 changes what `drop` and `discard` do
   in thirty-six listed ways (4.6). Stage 4a changes what picking a thing up shows, and makes the lists a
   model is sent of what lies in a place say where each thing lies; with those go four listed changes in when a
   model is asked (8.12). Nothing else in play. Stage 4b is where the new placing reaches players.
5. **The work is smaller than the files suggest.** The 41 handlers' own bodies are about 2,000 lines over ten
   files `[counted: KINDS]`.
6. **After the first kind is moved, one unfamiliar action is taken end to end, before the other kinds** `[owner,
   2026-12-03]`. It leaves a lasting fact that a native rule reads and an ordinary item action can end. It is the
   first test of whether these shared pieces carry more than items. It has two milestones, kept apart `[owner]`:
   4a proves the engine's half with a correct ruling supplied; 4b is the same chain from an ordinary typed line,
   and only then does it reach players.

### 0.4 Words, pseudocode and marks

**Words.** A **kind** is a kind of action the reader can give a step (`drop`, `pick_up`, `talk`); each has a
handler `on_<kind>`. A **handler** is that function. A **part** is a named part of a place (the doors, the cellar),
kept as an entity of kind `feature`. A **loose thing** (the code says "object") is a thing with a record of its
own that lies at a place or is carried in a hand. An **item** is gear or goods in a pack, on a slot, or on the
ground. The **stand-in** is the test model (`simlib`), which answers in place of the real one. A **ruling** is the
model's answer to an improvised act: what the act changes, and how hard it is. A **receipt** is the engine's short
line for a result ("Left here: torch x3."). Section 4 defines store, lot, row, operation, passage and marker.
A place's **entry part** is the part an arriving character is put at (`features.entry_of`: the part marked
`entry`, else the first part at depth 0).

**Pseudocode.** It is not any one language. `x = f(y)` names a result; indented lines belong to the line above.
`# today:` names the existing function a line calls, with its file; a builder calls that function and does not
write a second one. `NEW` marks what does not exist yet. `ws` is the scene object every handler has. `actor_id` is
the acting character's id (`ws.acting` today).

**Marks.**

- `[run]` shown by a scratch run of 2026-12-03 or 2026-12-04: a scratch copy of this branch with the build typed into the real
  code and played with the project's harness and the stand-in. The evidence file is named beside it.
- `[suite]` shown by the project's own test suite run on that scratch copy. `[suite, on the branch]`: run on the
  branch itself.
- `[read]` read in today's code, with the path. `[counted: KINDS]` from the script whose output is
  `docs/design/72_engine_plan/KINDS.md`.
- `[owner]` the owner's words or decision, with its date.
- `[mine]` the author's judgment. `[proposed]` a choice of the author's that waits on the owner.
- `[not run]` specified here and not played anywhere. `[unmeasured]` depends on the real model and was not measured.

### 0.5 Where the evidence is

A builder does not need these to build B1 to B5 or stage 4a. They are where a claim marked `[run]` or `[suite]`
can be checked. Two lists are pointed to and not repeated here: the 50 switched-off features, which stage 0 needs
(doc 71, and doc 70's survey S02, both in this repository); and the homes of lasting facts in doc 70's survey S04,
which is background for the tool B6 (its pseudocode in 5.2 already names them).

| File | What it holds |
|---|---|
| `72a_b1_one_resolver.md`, `72a_b1_one_resolver/FACTS.md`, `CHECKS.md` | B1 as first specified; the 190 names, the census of finder calls; its amendments and blind reads |
| `72b_b2_to_b5_amended.md`, `72b_b2_to_b5_amended/FACTS.md`, `CHECKS.md`, `RUN.md`, `RUN_CODE.md` | B2 to B5 as first specified; amendments A10 to A61; the scratch run's scripts, their output and the code as it ran; the forty scenarios |
| `72c_build_sheet.md` | An earlier gathering of B1 to B5. Section 4 of this document replaces it |
| `73_first_unfamiliar_action.md` | Stage 4a's earlier drafts. Sections 8 and 9 of this document replace it. Three of its rules are superseded: its rule for reach, its "two forms made one", and its rule that every shut part stops the way behind it |
| `73_first_unfamiliar_action/RUN.md`, `RUN_CODE.md`, `SUITE.md` | Stage 4's scratch runs: scripts, output, the code as it ran, and the suite on it |
| `72_engine_plan/ACTS_TODAY.md`, `SUITE.md`, `KINDS.md` | What today's game does with the stage 4 cases; the trial branch's own suite; the count of handlers |
| `72_engine_plan/BLIND_READ.md` | The four blind reads of this document, and what was done with each finding |
| `72_engine_plan/PATHS_PARTS.md`, `PATHS_THINGS.md`, `PATHS_STANDING.md` | The three surveys behind 8.14: every existing code path that touches a part's states, a thing lying in a place, or where a character stands |

---

## 1. What the engine is for, and the test of this plan

**The aim, in the owner's words.**
- "It shouldn't be that anything is possible but that the game responds and feels alive" `[owner, 2026-12-01]`.
- "I want this iteration to require more tweaks and refinement not a full rewrite" `[owner, 2026-12-03]`.
- Several players in one game later; everything built now compatible with it `[owner, 2026-12-02]`.

**The limits.** The engine decides every number and every change of state. The model is Gemma 4 12B on the
player's own card (an RTX 3060 with 12 GB at the least), with 60 seconds of model time for the longest turn. No
regex or word list decides meaning. No patch for a single scenario.

**The test `[mine]`.** Three later changes are certain to come. When the plan is done each must be a tweak.

| A later change | What it must cost |
|---|---|
| A new kind of action | One row in the table of kinds and one rule of three parts. No other handler is opened. |
| A new store for things, or a new kind of lasting fact | One branch in `reach`. In the mover as section 4.4 has it, a new pair of stores is three things kept in step by hand: a row of `moves.yaml`, its entry in `PAIRS`, and a branch of `move`; and its row of the table of what a pair promises is written first. A new holder, such as a resident, may also need leave, a save of its own and a reply. No handler is opened. |
| A different reader of the typed line | A new `read()`. No rule is opened, because a rule receives references, not words. |

---

## 2. The seven commitments, in brief

Section 4 builds the first four. This table is the whole set.

| | The commitment | What it grows from | How it is held in place |
|---|---|---|---|
| 1 | **A step is bound before it acts.** Every name in it becomes a reference the engine holds. A handler binds when it starts, inside its operation, and hands a choice on as an argument (4.5) | `prepare_step`, run before each operation and outside it, under the write fence `[read]` | A moved handler that calls a finder fails a test (4.6) |
| 2 | **One list of what a character can reach, and one resolver** (4.2). | Two lists built today: the reader's request and an improvised act's targets `[read]` | A count of finder calls that may only fall (59 on the B1 base, 4.2) |
| 3 | **One mover** (4.4). Only it changes who holds a thing, and it writes the row. | `purse.move` for coin; `to_pack` into a pack; `move_lots` `[read]` | A write-path rule, as `tools/purity.py` has for a fight's effects (4.4) |
| 4 | **A result is declared** (4.3). One call writes the row and holds the engine's line ahead of the prose. | `ledger.add`; `console.action_result` (c138); the stood lines of `failures.yaml` `[read]` | Notes and ledger lines printed inside a moved handler: none (4.6) |
| 5 | **One view of what holds on a person or thing.** Its first form is a tool (5.2); its first use in play is the view of a part's states (8.4) | The registry of entities; a fight's effect rows `[read]` | A cause on a part is written by `holding.sustain` and taken off by `holding.released` alone (8.6, 8.8). A test that holds every lasting fact to two such functions is stage 6's |
| 6 | **A rule in three parts:** bind, ask, apply. | `prepare_step`, `engine/asked.py`, `on_<kind>` `[read]` | The fences of rows 1 and 4 |
| 7 | **The acting character's id throughout.** | The actor context; `ws.player_of` `[read]` | `actor_632_test`, which pins the count of `self.player` |

**The two lists of commitment 2 `[read]`.** They cover different things, which is why neither can serve alone.

| | The reader of the typed line (`world_prompts.interpret_request`) | An improvised act (`targets.targets_for`) |
|---|---|---|
| People here | yes, by id | yes, by code |
| Places and ways out | places, by id | roads, by code |
| Pack, key items, things on the ground, the item box | by name only; the pack and the box only when the words are about them or the list is short | the pack as words (its first twelve) with **no code**, so no change can land on a pack item |
| Wares, abilities, recipes, the board | wares and abilities with an id, the board by number, recipes by name | abilities as words, **no code** |
| Loose things lying here | by name only, and only those the place's marks do not already tell | yes, by code |
| Things in a hand | **no** (two trial readers show them) | yes, by code |
| Parts of the place | some, listed among the places | yes, by code |
| Situations and their parts | **no** | yes, by code |

---

## 3. Ground rules for every build

1. **No switch.** A build replaces what it changes in the same feature. Nothing is built as a second path behind
   a setting (D30, owner, 2026-12-09).
2. **No wording changes unless listed.** A line a handler prints today is kept word for word. Every new line is in
   appendix A, for the owner to read before it is played.
3. **Every new function that acts for a character or reads one takes the character's id, in a parameter named
   `actor_id`,** and reads that character only through `ws.player_of(actor_id)`. That name puts the function under
   `acting_character_630_test`, which fails any function with such a parameter (or one named `char_id` or
   `character_id`) that reads the scene's own player, its place or its acting id. Each such function's own test
   stands a second character beside the first with `simlib.stood_beside` and checks the first is untouched. A
   function that reads only a place or a record takes no character (`route`, `with_it`, `way_out`, `position`); one
   handed a character's record reads only that record (`spot_pos`); a method of the scene reads `self.acting`
   (`stopped_leaving`).
4. **Tests first, each named by the fault it catches.** Each build's table of tests is in its section.
5. **Rows change shape** (they gain `of` and `facts`). The kept recordings compare rows whole, so they are
   re-stamped in the build that changes a row, and only after the builder has shown that nothing but the named
   fields differs. A build that adds or edits a file under `data/` (B3 adds `data/rules/moves.yaml`; stage 4a
   edits it and `data/rules/features.yaml`) also moves the key the recordings and the fight fixtures are stamped with
   (`storage/statehash.py`), so they are re-stamped last in that build. Never re-record a recording to make a
   test pass (`CLAUDE.md`).
6. **A module keeps no state written after import** (`owned_state_633_test` scans the whole tree for it).
7. **A new model call goes before its transaction, never inside** (`CLAUDE.md`, f470). No build of this document
   adds a kind of model call. Stage 4a changes when two existing ones are made (8.12).
8. **Each build ends with the suite run in full,** and its result compared with the baseline of 0.1.

---

## 4. Builds B1 to B5: a thing named, moved and told

This section specifies builds B1 to B5: how a typed name is matched to a thing, how a thing is moved between the
places that hold things, and how the result is shown to the player. It is written as the builds stand on
2026-12-03 with every amendment already applied. A builder needs this section and the repository, and nothing else.

**Words used throughout.**

- A **store** is one place a thing can be held. There are six: `hand` (loose things a character carries in hand),
  `pack` (the character's pack items), `worn` (equipment, by slot), `key` (key items and quest items), `ground`
  (pack-style items lying at a place) and `lying` (loose things, "objects", lying at a place).
- A **lot** is one entry in a store: one stack of items in a pack, one ground entry, one loose thing.
- `ws` is the scene object every handler has. `actor_id` is the acting character's id (`ws.acting` today). Every new
  function that acts for a character takes that id in a parameter named `actor_id` and reads the character only
  through `ws.player_of(actor_id)`. (`stem`, `words` and `resolve` act for no character and take none; `result` is
  told whose row it writes by `of`.)
- A **row** is one entry of the turn's record, a dict written by `ledger.add` (`engine/ledger.py`). Its **facts** are a
  small dict of labels (`what`, `who`, `amount`), never ids.
- An **operation** is the transaction one step of a turn runs in (`engine/operation.py`). While it is open, every
  line the game says is **held** on it, and shown when it commits. If it rolls back, its rows and held lines go.
- A **passage** is the narrator's prose for a step or for a line of several steps. A **marker** is an entry in the
  operation's held list that says where a passage will be told.
- A **line of several steps** is one typed line the reader split into several steps; each step runs in its own
  operation, and the line gets one passage.

**How the pseudocode reads.** Indented lines belong to the line above. `# today:` names the existing function a line
calls, with its file; a builder calls it and does not write a second one. `NEW` marks what does not exist yet.

**How claims are marked.** `[run]` shown by the scratch runs of 2026-12-03 (a scratch copy of the trial branch with
B1 to B5 typed into the real code and played with the project's harness and its stand-in model). `[read]` read in
today's code, with the path. `[owner]` the owner's decision, with its date. `[mine]` the author's judgment.
Evidence is cited as "(evidence: <file>, <part>)".

**Status.** B1 (c267) and B2 (c268) are on `main`. The B3 candidate includes all five routes. The owner approved
B4 after B3 lands and B5 after B4 lands. Stage 0 and c272 precede B5. Claude reviewed c272 on December 9. Its exact landing tree must pass the full suite, and §4.6 lists the two additional preconditions for B5's receipt callers.

### 4.1 The records

Six records pass between the builds. All are frozen dataclasses: they cannot be changed after they are made.

```
Ref                                   # one thing a character holds or can reach
    owner    whose store it is: the character's id for "hand", "pack", "worn" and "key";
             "" for "ground" and "lying" (a thing lying at a place is nobody's)
    store    "hand" | "pack" | "worn" | "key" | "ground" | "lying"
    place    for "ground" and "lying", the id of the place it lies at; else ""
    id       the thing's own id in that store: Item.uid (pack, worn, ground), KeyItem.id (key),
             Entity.ref (hand, lying)
    # ---- two Refs are equal, and hash alike, when the four fields above are equal. The five below record what was
    # ---- seen when reach() ran and take no part in comparing or hashing.
    name     its own name: an item's `name` without title or count; a key item's or a loose thing's `name`
    extra    other words it answers to: for an item, its title, good, material and base name joined by spaces; else ""
    n        how many: an item's quantity; 1 for anything else
    thing    the record as loaded when reach() ran. For reading only (see "Ref.thing" in 4.2)
    slot     for a worn thing, the slot it is worn in; else ""      (default "")
    # A loose thing's id is its Entity.ref, and a ref can be used again: a thing that ends is deleted
    # (engine/objects.py:301), and objects.make gives the next thing of that name at that place the same ref
    # (:106). So the mover also checks a loose thing's instance number (4.4). The four fields stay as they are.

Found                                 # what resolve() returns
    ref      the Ref meant, or none
    also     a tuple (default empty): the other Refs that ranked exactly the same as `ref`, in the order listed,
             less any that is another lot of the same thing (same_lot) as `ref` or as one already in `also`

Debit                                 # units that left a store
    owner    whose store, or "" for "ground" and "lying"
    store    as in Ref; also "possessions" for what a resident holds (no pair of B3 uses it)
    place    the place id for "ground" and "lying"; else ""
    id       the id the lot had there
    n        how many units
Credit                                # units that arrived in a store; the same five fields. `id` is the id the lot
                                      # has there now

Transfer                              # what one call of move() did
    asked      the caller's positive integer `n` on every route, including an expired or missing source
    delivered  how many units reached the store asked for
    debits     a tuple of Debit, the chosen lot first
    credits    a tuple of Credit. Each names a lot that is there when move() returns
    things     a tuple: the records now at the store asked for, one for each credit there
                                      # left out of comparing and hashing
    why        "" | "gone" | "heavy" | "full" | "no_room" | "short"     (default ""). Stage 4a adds "out_of_reach" (8.5)
    rows       a tuple: the rows move() wrote (default empty). Left out of comparing and hashing
    status     worked out, not stored:  "none" if delivered == 0;  "all" if delivered == asked;  else "part"
    # A Transfer is always built through a helper that turns each list it is given into a tuple.

nothing(asked, why) = Transfer(asked, 0, (), (), (), why, ())          # a move that moved nothing

Bound                                 # what bind() returns (B4)
    ref, also  as in Found
    how        "by name" | "nothing" in B4. Stage 4a adds "handed on" for recorded credits (§8.7).
    refusal    B3's shared LotSelection refusal when distinct lots remain unresolved, otherwise empty

key(x) = (x.owner, x.store, x.place, x.id)          # of a Ref, a Debit or a Credit (B4)
```

Why these fields `[owner, 2026-12-03]`: the owner ruled "Yes a reference should carry its owner and place." Without
`owner`, "pack" and an id do not say whose pack; without `place`, "ground" and an id do not say which place; with
several players, two characters' torches would be taken for one lot. Why only four fields compare: with `name`,
`extra`, `n` or `slot` in the comparison, the same thing seen twice could compare unequal, and `thing` and a row
cannot be hashed `[run]` (evidence: 72b CHECKS.md, A41, A42; 72a CHECKS.md, A19, A25).

`Found.ref` and `Found.also` give B1's best reference and distinct equally ranked alternatives. B3's ordinary
pack handlers use `inventory.select_lot` to identify materially different outcomes. Its one-line refusal carries
the actual choices. Equivalent entries take the ordinary first eligible match. Migrating a caller to `Bound`
must preserve this result. Empty stores and stale exact choices still take the caller's own no-item path.
D44 gives 4a a separate rule for two equally reachable loose things at different parts.

### 4.2 Build B1: one way to reduce a word, one list, one resolver

**What it is.** One new module, `engine/holding.py`, with a way to reduce a word to the key it is matched by, a list
of what a character holds or can reach, and a rule that picks the thing a phrase means. Two test files exercise it.
Game actions continue to use their existing item lookups.

**Why.** Today a typed name is matched to a thing by whichever function the handler calls, and they disagree
`[read]`:

| Function | Where | How it reduces a word | How it matches |
|---|---|---|---|
| `inventory.find` | `engine/inventory.py:246` | Strips every trailing "s" | The word anywhere inside the item's text, even inside another word; first best score wins |
| `inventory._stem` | `engine/inventory.py:76` | "-ves" to "-f"; drops "es" after ch, sh, ss, x; else drops a final "s" on a word over three letters not ending "ss" | A word rule only; `find` does not use it |
| `objects.find` | `engine/objects.py:226` | Strips trailing "s" from a word over three letters | Whole words of the name, three points each; of the field `data["what"]`, one each; three points needed |
| `find_key` | `scenes/inventory_actions.py:134` | Strips every trailing "s" | The word anywhere inside the key item's name |

On a pack holding one of each of the game's 190 goods, base items and raw materials, named by base ("longsword"),
today's `inventory.find` picks the right item for 188 of 190 names and 165 of 173 plurals; the rule below picks 190
and 173. On the same 190 made by the game's own functions ("copper longsword"), today's picks 186 and 163, and the
rule still 190 and 173: today's count moves with how the pack is named `[run]` (evidence: 72a FACTS.md, sections 3
and 5; 72b RUN.md, script 7). Today's two misses by name: "torc" picks the torch, "raw iron" picks raw bog iron.

#### The pseudocode

```
# engine/holding.py  (NEW)

SMALL = {"the","a","an","of","some","my","that","this","it","up","pick","take","grab","lift","and","to","from",
         "leave"}                         # a constant (a frozenset). today: objects._STOP (engine/objects.py:25), 17 words,
                                          # and one more, "leave", because stem() turns "leave" into the key of "leaf"
STORES = ("hand", "pack", "worn", "key", "ground", "lying")

stem(w) -> str                            # the key a word is matched by. Never shown to anyone.
    if len(w) > 4 and w ends in "ies":  w = w without its last three letters, then "y"       # "reliquaries"
    r = inventory._stem(w)                # today: engine/inventory.py:76. "torches" -> "torch", "leaves" -> "leaf"
    if len(r) >= 4 and r ends in "ve":    r = r without its last two letters, then "f"     # "glaive" -> "glaif"
    else if len(r) >= 4 and r ends in "ff": r = r without its last letter                  # "staff" -> "staf"
    return r

words(text) -> set of str                 # the one way a name or a phrase is reduced
    low = lower(text or "") with "_" and "-" turned to spaces
    return { stem(w) for w in every run of the letters a to z in low
             if len(w) > 1 and w not in SMALL and stem(w) not in SMALL }
             # a one-letter word goes: it is what a possessive leaves ("seer's" gives "seer" and "s").
             # a word whose key is a small word goes: "picks" goes as "pick" does. "leaves" stays: its key is "leaf".
             # punctuation never sticks to a word: only letters are read.

reach(ws, actor_id, among) -> list of Ref # in the order of `among`. Reads only; writes nothing anywhere.
    player = ws.player_of(actor_id)       # today: scenes/world.py:230. Raises ValueError for an id the scene holds no
    c = player.character                  # character for.
    out = []
    for store in among:
        if store not in STORES: raise ValueError              # a misspelt store is a fault, not an empty store
        if store == "hand":   out += [ Ref(actor_id, "hand", "", e.ref, e.name, "", 1, e, "")
                                       for e in objects.carried(ws.store, actor_id) ]   # today: engine/objects.py:221
        if store == "pack":   out += [ item_ref(actor_id, "pack", "", it, "") for it in c.inventory ]
        if store == "worn":   out += [ item_ref(actor_id, "worn", "", it, slot) for slot, it in c.equipment.items() ]
        if store == "key":    out += [ Ref(actor_id, "key", "", k.id, k.name, "", 1, k, "") for k in c.key_items ]
        if store == "ground": out += [ item_ref("", "ground", player.location, it, "")
                                       for it in inventory.ground_items(ws.store.load_place(player.location),
                                                                        ws.minutes) ]
                                       # today: engine/inventory.py:413, storage/campaign.py:1125. ground_items drops
                                       # what has lain past ground_days from the loaded copy only; nothing is saved.
        if store == "lying":  out += [ Ref("", "lying", player.location, e.ref, e.name, "", 1, e, "")
                                       for e in objects.here(ws.store, player.location, ws.minutes) ]
                                       # today: engine/objects.py:208 (seen, not faded)
    return out

item_ref(owner, store, place, it, slot) = Ref(owner, store, place, it.uid, it.name,
                                              it.title + " " + it.good + " " + it.material + " " + items.base_of(it).name,
                                              it.quantity, it, slot)
                                       # today: items.base_of, engine/items.py:182. These are the texts inventory.find
                                       # reads today, but the title is kept out of the name.

same_lot(a, b) = a.store == b.store and a.owner == b.owner and a.place == b.place
                 and a.thing and b.thing are both Items (core.models.Item)
                 and (inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing))
                                       # today: engine/inventory.py:239 (two stacks one can stand for the other, the
                                       # test inventory.find(unambiguous=True) uses) and :279 (two pieces of gear the
                                       # same in all but their id)

resolve(refs, phrase, whole_words=false) -> Found
    asked = words(phrase)
    best_ref = none;  best_rank = none;  also = []
    for r in refs, in order:
        own  = words(r.name)
        more = own | words(r.extra)
        shared = { w in asked : w is in more,
                               or (not whole_words and len(w) >= 3 and w is inside some word of more) }
        if shared is empty: continue
        full = own is not empty and own <= asked            # the phrase says every word of the thing's own name
        rank = (1 if full else 0,  size(own) if full else 0,  size(shared))
        if best_rank is none or rank > best_rank:
            best_ref = r;  best_rank = rank;  also = []
        else if rank == best_rank and not same_lot(best_ref, r) and no x in also is same_lot with r:
            also.append(r)                                  # the earlier one keeps the place
    return Found(best_ref, tuple(also))
```

**The six stores, and what each lists.** `hand`: loose things the character carries (`objects.carried`). `pack`: the
character's `inventory`. `worn`: each `(slot, item)` of the character's `equipment`. `key`: the character's
`key_items`. `ground`: the items lying at the character's place, loaded afresh, less those past `ground_days` (3 days,
`data/rules/inventory.yaml`). `lying`: the loose things at the character's place that can be seen and have not faded
(`objects.here`). `reach` does not list the item box, people, parts of a place, roads, situations or a shop's wares.
The box needs `ws.can_store`, which takes no character, reads the scene's own player and is not a pure read; it
lands with the `store` and `retrieve` kinds, which first need it `[read: scenes/inventory_actions.py, can_store]`.

**`Ref.thing` is for reading.** For the pack, worn things and key items it is the live record. For things in hand,
on the ground and lying loose it is a copy made when `reach` ran, and a rollback replaces the character's record whole.
So a mover acts on the store, place and id and looks the thing up again, and never changes `Ref.thing`.

**Loose things are listed as today's handler reads them.** `take_object` reads `objects.here`, and so does `reach`.
The reader's own list (`targets.targets_for`) reads them through `objects.within_reach`, which hid the placement
trial's things until f984 and hides none now. Stage 4a's `on_pick_up` reads `reach` and leaves out what the character is not with (8.7).

**The rank, in words.** A thing whose whole own name is said beats one that only shares words; of two said in full,
the longer own name wins; then the more words shared; then the earlier in the list. So "the rope" means the rope and
not the rope ladder, and "the longsword" means the plain longsword, not an iron longsword listed before it. A title
is not part of the name: "Dawnbreaker, Bane of Wyrms" is said in full by "Dawnbreaker", and its title and base count
as shared words only, so "Dawnbreaker longsword" picks it over a plain longsword and "the longsword" picks the plain
one `[run]` (evidence: 72a FACTS.md, section 8).

**A word inside a longer word counts from three letters up** (unless `whole_words`). Today `inventory.find` counts any
typed word found anywhere in an item's text, so "axe" finds a battleaxe and "bow" a crossbow, and a stray "i" finds raw
iron in "I look around". The floor keeps the first two and drops the third `[run]`.

**`whole_words`, and how a whole typed line is matched when the reader named no thing.** A handler today matches
`intent.item or text`: the name the reader gave, or else the whole typed line `[read: scenes/inventory_actions.py,
on_drop]`. Most words of a whole line are not about the thing. With `whole_words=true` a typed word counts only when
it is a whole word of the thing's name or extra words. With silverleaf in the pack, "she leaves it" picks the
silverleaf through a word inside a word, and finds nothing with `whole_words` `[run]`. The cost, also measured: a
short word that is only the end of a longer name then finds nothing; "I drop my sword" finds no longsword, and the same
holds for "bow", "axe", "wood" and "leaf". The cost is paid only when the reader names no thing: handed "sword" as a
name, `resolve` finds the longsword. Punctuation narrows the cost: today's finders split a line at spaces and keep a
full stop on the last word, so "I drop my sword." finds nothing today either, and "I drop the torch." finds nothing
today but finds the torch under `words`, which reads only letters `[run]` (evidence: 72b RUN.md, scenarios S16a to
S16e). B1 supplies both matcher modes. For a blank reader item B4 first requires the complete own name in the step's own clause under D9 (§4.5). A single word shared with a longer name is insufficient.

**Three plurals are found only as part of a word:** handaxes, battleaxes, greataxes reduce to a key one letter
shorter than their singulars. Named, they are still found (the shorter key sits inside the longer); with
`whole_words` they are not. A rule for them was tried and removed: it stopped "the axe" from finding a battleaxe
`[run]` (evidence: 72a FACTS.md, section 10).

**What B1 does not do.** It moves no handler. It does not read a loose thing's `data["what"]`, which `objects.find`
scores at a third of a name word, so a thing found today only by those words will not be found. It does not refuse on
a tie (a caller that must refuse reads `also`). A name made only of small words is never found (none of the 190 is;
`objects.find` has the same limit). It does not read how `equipment.find` and `ware_asked` match; each is read when
its kind moves. The old scratch B4/B5 path dropped raw griffon down for “I set down the lamp” `[run: s4a_5, R1]`. D9 corrects that fallback and accepts the accompanying loss of shorthand when the reader supplies no item.

#### Files

- **New:** `engine/holding.py` with `SMALL`, `STORES`, `stem`, `words`, `Ref`, `Found`, `reach`, `item_ref`,
  `same_lot`, `resolve`. `SMALL` and `STORES` are constants; the module keeps no cache (`owned_state_633_test` fails a
  module-level name written after import).
- **New:** `tools/sim/holding_c267_test.py` exercises the resolver and all six stores.
  `tools/sim/finder_census_c267_test.py` counts the existing finder calls.
- **Design status updated:** this plan and `00_start_here.md`.
- **Existing functions it calls, all reads:** `inventory._stem`, `inventory.ground_items`,
  `inventory.interchangeable_lots`, `inventory.alike`, `items.base_of`, `objects.carried`, `objects.here`,
  `ws.player_of`, `ws.minutes`, `ws.store.load_place`.

#### Tests, each named by the fault it catches

Set-up `[read]`: `simlib.campaign(...)` gives a scene and its store, as `acting_character_630_test` does. `resolve` and
`words` need no scene. The save's digest is `storage/statehash.py digest(store)`. A second character is stood beside
the scene's own with `simlib.stood_beside(ws, "another", location=...)` (`simlib.py:1128`) and removed with
`del ws.player_of`.

**The pack of 190 names** `[run]` (evidence: 72a FACTS.md, section 3 and the script at its end). One item of each,
in this order, each with an id of its own (`uid`, which `Item` requires): the 30 goods of `inventory.GOODS`, in their order, each
`Item(base="goods", name=<the good's name>, good=<its id>)`; the 78 bases of `items.CATALOG`, in their order,
leaving out the two stand-in bases `goods` and `raw_material`, each `Item(base=<its id>, name=<the base's name>)`
with no material; and the 82 materials of `items.MATERIALS`, in their order, each `Item(base="raw_material",
name="raw <the material's name>", material=<its id>)`, as `items.make_raw` names them. A name is typed as
`items.display_name(item)`. Its plural is the game's plural (`quests.plural`) of the part of the name before
the word "of", with the rest kept; a name whose part before "of" already ends in "s" has no plural row, which
leaves 173 of the 190. The order matters: on a tie `resolve` keeps the earlier, and the counts of 4.2 hold for
this order. The words of the third row are every run of the letters a to z in the lowered names that is not in
`SMALL` and has three letters or more: 230 words. The rows assert that every name picks its item, not the counts,
so a good or base added to `data/` later is tested as it lands. The Refs are made with `item_ref` directly (store
"pack", any one owner); `resolve` needs no scene. The third row's list of exceptions is held equal to what the
rule gives (`==`), so a word that is mended comes off it; the list is only ever edited to take a word off.

| Test | The fault it catches |
|---|---|
| Every good, base item and raw material the game has, in one pack: each name typed as itself picks that item | A name that picks another thing (today: "torc", "raw iron") |
| The same pack: each name typed as its plural picks that item | A plural not found, or finding another thing (today: eight of 173); a new name that breaks a `stem` rule, such as one ending in "ie" |
| Each word of those names and its plural reduce to the same key, but for a list of exceptions kept in the test (three today: handaxe, battleaxe, greataxe), which may only shrink | Two word rules that disagree |
| Each verb the game's kinds of action answer to (`actions.BY_KIND[kind].verbs`) whose key under `stem` differs from its key under `inventory._stem` (today one: "give" becomes "gif") has a key that is not the key of a word of the 190 names, nor inside the key of one such word (when the verb's key has three letters or more) | A verb given a new key by a rule of `stem` that collides with a name. A verb whose key is today's is left out: "hand" is a word of "hand wraps" and "heal" lies inside "healing draught" under both rules, so a row over every verb fails on the tree as it is `[run]` |
| `words("leave")` is empty, `words("leaves")` is the key of "leaf", and `words("picks")` is empty | A small word's other forms let through, or a word that only shares a key with one dropped |
| The fuller name wins when both are said ("the rope ladder", with a rope ladder and a rope) | The rope taken for the rope ladder |
| A phrase that says a shorter name whole does not pick the longer ("the rope"; "the longsword" with an iron longsword listed first) | The reverse of it |
| A titled item: "Dawnbreaker longsword" picks it over a plain longsword, and "the longsword" picks the plain one | A title counted as part of the name |
| "my old longsword" picks an iron longsword that is the only sword held | A thing no longer found through its base name |
| Of two things neither named in full, the one that shares more words wins | The third step of the rank lost |
| "pick up the stone" and "picks up the stone" do not match a pickaxe | A verb in the typed line read as part of a name |
| "axe" finds a battleaxe and "bow" a crossbow; a word of two letters inside a name finds nothing; "I look around" finds nothing in a pack that holds raw iron | The floor on a word inside a word set too high, too low, or left out |
| "the seer's cowl" finds nothing in a pack that holds an archmage's raiment and traveler's clothes | A possessive's "s" counted as a word |
| With `whole_words`: "she leaves it" finds nothing in a pack that holds silverleaf; "I drop the torch by the door" finds the torch | A whole line matched by a part of one of its words |
| Two different things that rank the same: the first listed is returned and the other is in `also` | A tie settled silently, or by something other than the order |
| Two stacks of the same thing, and two plain longswords: the first is returned and `also` is empty | The same thing reported as a tie with itself |
| One thing, then two stacks of another that ties with it: `also` names the other thing once | A stack listed twice in a tie |
| "wolf-hide" finds raw wolf hide | A joined word read as one word |
| "sword" finds a longsword without `whole_words`, and finds nothing with it | The two ways of matching confused |
| A phrase sharing no word with anything, an empty phrase, and a phrase of small words only: `ref` is none and `also` is empty | Something picked for a line that names nothing held |
| `reach` lists each store asked for, in the order asked, and no other; each Ref carries the owner, store, place, the thing's own id, its count and the record, and a worn thing its slot | A store read that the handler never reads; a Ref a later move could not act on |
| `reach` with a store name that is not one of the six raises `ValueError` | A misspelt store read as an empty one |
| `reach` changes nothing: before the digest is taken, the place holds a ground item older than `ground_days` and a loose thing that has faded; the save's digest and `ws.player.model_dump()` are equal before and after | A list that tidies as it reads, in the save or in memory |
| `reach` for a second character stood beside the first and standing elsewhere: the copy's `inventory`, `equipment` and `key_items` are emptied and given its own (`stood_beside` copies the whole record, ids and all); a ground item and a loose thing are put at the other place inside `ws.operation`, with `inventory.leave_on_ground` and `store.save_place`, and with `objects.make`. It lists that character's things and what lies where that character stands, and none of the first's | State read from the one player |
| `reach` for an id the scene holds no character for raises `ValueError`, as `ws.player_of` does | A character invented for an unknown id |

No document names a test that two characters' lots are never `same_lot`, the fault the owner's ruling on `owner` and
`place` prevents. A builder adds one: two characters each holding a torch, and `same_lot` of the two is false.

Existing tests that read every game file and must still pass `[run]`: `owned_state_633`, `acting_character_630`
(`reach` takes `actor_id`, so it falls under this test, and reads the character only through `ws.player_of`),
`determinism_439`, `channel_580`, `built_check_775`, and `imports_514`, whose import checks passed on the scratch
copy (its one other failure there, a line of a tool's file, was mended on the branch by f871: 0.1).
`line_patterns_648` counts every search over the typed line, file by file; in B1 nothing hands `words` a typed
line, so no count is expected to move; the builder runs it to confirm (expected, not run on B1 alone).

#### The finder fence

```
finder_census_<number>_test  (NEW)
    files = game_files(), less engine/holding.py        # today: tools/sim/game_files.py, the project's own list
    count = the calls in those files of
            find, take or pick_up of engine/inventory.py, find of engine/equipment.py, find of engine/objects.py,
                under whatever name the file imports the module,
            and of any method named find_key, carried_named or ware_asked
    assert count == CENSUS                              # 59 on the B1 base, lowered in the test by each kind moved.
```

The test requires an exact total. An addition or removal on its own fails it. Replacing one call with another
in the same change preserves the total.
B1 counted 59 calls in 13 files on `fd9f6cc`, including
37 in `scenes/inventory_actions.py` and 6 in `scenes/shop_actions.py`. The archived trial counted 57 in 13 files
(72a FACTS.md, section 2).
Not counted: a store module's calls inside itself (`take` calls `find`). A finder imported by its bare name (`from
engine.inventory import find`) would not be seen; no file does that today. B1 does not lower the count.

#### What a player sees change

Nothing. No handler, model call or save calls the new module; only its tests do.

#### What waits on the owner

The owner approved B1 on 2026-12-08 and settled D9 and the B5 name cases (D11) on 2026-12-09. Sections 4.5 and 4.6 apply them.

### 4.3 Build B2: a result is declared

**What it is.** One call, `result`, writes a row, shows the engine's short line for it, and marks the row as shown, so
that nothing else tells the player that row again. The line is placed ahead of the passage by the code that owns the
turn's held output. Nothing calls `result` in an ordinary handler until migration. The mover uses it in direct operation tests from c269 onward.

#### How the turn's output is held today `[read: scenes/world.py]`

While an operation is open, each thing the game says goes through a closure, `held`, set up by `hold`
(`scenes/world.py:1898`) for each name in `HELD` (`:1705`). It appends each call to `op.held` (the calls made again
when the operation commits) and its text to `op.lines` (saved; read again only for a saved entry with no `calls` key).
Three kinds of entry in `op.held` have no line: a marker, a `waited` entry, and the fight pane's two calls (`PANE =
("combat_state", "combat_panel")`, `:1707`). Markers and `waited` entries are put there by `owe_place`, `mark_passage`
and `show_waiting`. When the operation commits, `release` (`:1934`) shows what stands before the first marker at once;
what follows a marker waits behind that passage. In a line of several steps, while an earlier step's passage is still
to tell, `hold` calls `owe_place` (`:1921`) so a later step begins with the line's marker and everything it says
follows the line's one passage. Rows are saved with the operation when it commits, as the same dicts the ledger holds,
so a key put on a row before the commit is saved with it.

#### The pseudocode

```
# engine/operation.py: class Operation gains two fields, beside `relief` (engine/operation.py:78). Neither is saved.
    first_next: bool = False                          # the next `ledger` line held goes ahead of the passage. Set only
                                                      # by result()
    moved: list = field(default_factory=list)         # the Transfers made in this operation, in order (B3)

# engine/results.py  (NEW)
result(kind, facts, *, of, line="", note="", cause="", **fields) -> row
    if line and note: raise ValueError                    # give a line or a note, not both
    row = ledger.add(kind, facts, of=of, **fields)        # today: engine/ledger.py:87. Raises ValueError for a kind it
                                                          # does not declare; returns the row it keeps
    if cause: row["cause"] = cause                        # why, when one kind of row has several: "set_down", "no_room"
    if line:
        op = operation.current()                          # today: engine/operation.py:229
        if op is not none: op.first_next = True
        try:
            console.ledger(line)                          # today: ui/console.py, the game's small mechanical line
        finally:
            if op is not none: op.first_next = False      # whether or not anything held it
        row["shown"] = line
    else if note:
        console.note(note)                                # today: a bracketed note. It is NOT moved: it stays where said
        row["shown"] = note
    return row                                            # no line and no note: nothing printed, no "shown" key

# scenes/world.py: the closure inside hold(). Lines marked "unchanged" are today's.
held(*a, _name=name, **k):
    first = _name == "ledger" and op.first_next
    if first: op.first_next = False
    m = first_marker(op) if first else none
    if m is none:  op.held.append((_name, a, k))
    else:          op.held.insert(m, (_name, a, k))
    op.repairs.update(console.take_tally())               # unchanged
    if _name in PANE: return <as today>                   # unchanged: the pane's data is no line of the page
    text = turnlog._shown_text(_name, a, k) if _name in turnlog.SHOWN_KINDS else " ".join(str(x) for x in a)
    if m is none:  op.lines.append(text)
    else:          op.lines.insert(lines_before(op, m), text)

first_marker(op) -> int or none                           # NEW, a static method of the scene class
    return the index of the first entry of op.held named "marker", of any kind, or none
                                    # today's line_mark (:1917) finds only the line's own marker; release stops at the
                                    # first marker of any kind. So the line also goes ahead of a fight round's or an
                                    # aftermath's marker in the same operation.

lines_before(op, m) -> int                                # NEW, a method of the scene class
    return how many entries of op.held[:m] are not named "marker" or "waited" and are not in PANE
```

**Where an engine line stands relative to the line's one passage.** A line given to `result` is held ahead of the
first marker of any kind in its operation's held list. In a later step of a line of several steps, the step's
operation begins with the line's marker, so the line is shown before the line's one passage. This is the owner's
decision of 2026-12-02 `[owner]`: in a line of several steps, an engine line that names a protected row comes before
the line's one passage. In a single action, the handler calls `move` (and so `result`) before it narrates, so no marker
is held yet: the line is appended in order, and stands before the passage the narration later marks. When the passage
is told at once rather than marked, a line said after it comes after it. Only `result` sets `first_next`: a
`console.ledger` printed directly by a kind not yet moved, and every `console.note` (the note of `result` included),
keep today's place. Two cautions `[read]`: `op.lines` and `op.held` are already in different orders after `flush`
has run in the same operation, and `lines_before` cannot mend that; and if the game closes after an operation's lines
were shown and before the line's passage was told, recovery at load makes every saved call again, so what stood before
the marker, a placed line included, is shown a second time, as anything before a marker is today.

**A second way to order a mixed line, ready and not applied.** While kinds are moved one at a time, a moved kind's
line goes ahead of the passage and an unmoved kind's line still waits behind it, so a later step's line can show above
an earlier step's own result line. The alternative: a result's line goes ahead only when no earlier step still has a
line waiting behind the passage. In the closure, `first` gains one more condition, `and not lines_wait()`, where
`lines_wait()` is true when any entry of `self.waiting` or `self.passages` holds calls (`e[3]`). Both orders were played
`[run]` (evidence: 72b RUN.md, script 10):

```
as built:      ["A1 (first step's line, before its passage is asked for)", "Left here: torch. Items left behind vanish
                after 3 days.", "(passage)", "A2 (first step's own result line, said after)"]
in step order: ["A1 ...", "(passage)", "A2 ...", "Left here: torch. Items left behind vanish after 3 days."]
nothing late:  both orders read ["Left here: torch. ...", "(passage)"]
```

The scratch run used a switch (`in_step_order`) to show both. Under D3 the owner approved the first order for B2 on
2026-12-08. Older handlers keep their placement until the separate change recorded in doc 76a, section 12.

#### The readers that skip a row already shown

Five readers turn untold rows into plain lines for the player. They skip a result whose receipt has already appeared.
The row's `say` remains available to the narrator. A request collects the receipt rows it includes. The operation
that shows the accepted passage marks those rows told. A fallback can still report other outcomes in the same turn.

**Carry across an interruption (c268, owner, 2026-12-08).** A receipt with a narrator fact eligible for f875 is
saved in its character's existing bounded `carried` list when the action commits. Its entry uses the existing
operation ID and row index and adds `receipt: true`. A narration that actually uses the fact clears it when that
narration commits. Preparing a passage, rejecting its draft or rolling it back leaves the fact owed. The current
input can still offer all the earlier facts it began with and reports a new receipt as a fact of this turn. After
an interruption, the next eligible passage reads the outstanding fact from the saved character. The existing
town, audience and cap rules apply. An explicit empty audience stays empty across a save. Omitting the audience
allows any NPC to receive the fact. This also corrects the shared carry writer for an older row with an empty audience.
Walking within a town keeps its outstanding receipt. Leaving the town drops it. Returning leaves it discharged.

**B2 follow-up (c272).** In any input, a specific fallback settles the row it names (a payment, a watch's find), with a say or without. When a shop already reports
the same payment, its price line covers the exact purse row in a rejected draft; a lost passage names it as it would
alone (f923). A generic stand-in leaves an otherwise unreported payment
available. The declared receipt keeps its own narrator fact. An accepted fight aftermath settles the acting character’s
finds under the kept and left headings. If the naming operation changes a find's name, its outstanding fact follows
the committed name. A receipt can expire on an intermediate town crossing. Other carried facts follow their usual
end-of-input rule. The regression test is `tools/sim/receipt_facts_c272_test.py`. [Repair and evidence](C:/Users/tstil/Projects/meravia-evidence/2026-12-08_doc72_b2_receipt_repair/CODEX-HANDOFF.md)

| Reader | File and line today | What it does today | Where the condition goes |
|---|---|---|---|
| `stood_standin` | `scenes/world.py:2066` | When a passage cannot be written: one line for each row of the turn with facts not told; with none, one line that the deed stands | The filter of `rows` (`:2069`), and the change below |
| `line_standin` | `scenes/world.py:2545` | The same for a line's passage; returns nothing when a step failed and no such row is left, so the part-done line speaks alone | The filter in its first `if` (`:2548`) |
| `recover_unshown` | `scenes/world.py:1175` | At load, makes the saved calls again, then one line per saved row with facts when the passage was never written | The filter of `rows` (`:1259`) |
| `receipt_with_rows` | `scenes/trade_narration.py:383` | When a purchase's written draft failed: one line for each row with facts that is not the purchase's own | Skip a shown row before handling a refusal or accounting for a purchase. The trade receipt still accounts for its ordinary stock and payment rows. |
| `read` | `engine/outcome_prose.py:121` | Collects untold rows at two places, said plainly when a draft contradicted the engine | Both places: the `passage_only` branch (`:143`), and `if row and not row.get("told") and not row.get("shown")` (`:156`), which tests the transfer's own row, not the dict built from it |

#### `stood_standin`, and what the page shows when the passage cannot be written

```
stood_standin(self, rng, plain=True) -> list of str        # scenes/world.py, B2 with c272
    pending = untold rows with labels                      # f923: a shop payment as alone, whatever else was declared
    if pending is empty: return [stood_any(rng)] if plain else []
    for each pending row, in order:
        if it has a declared receipt: keep its narrator fact and skip the stand-in
        otherwise: emit the ordinary stand-in, drawing once
        mark this row told if the stand-in named its facts or the actor has no declared receipt this turn
    return the emitted lines
```

So when the passage is lost: a row with facts and no line still gets its own stand-in line; a step with no row at all
still gets one plain line that the deed stands; and a step whose only rows with facts are already shown gets no added
line, so the page is the engine's line alone `[run]` (evidence: 72b RUN.md, scripts 9 and 10). The owner approved
this last branch under D2 on 2026-12-08.

**A line of two steps, one standing and one refused, with its passage lost** `[run: s4a_5, R8, on the build of B1
to B5 with 4a]`. "I pick up the silverleaf, then drop the brooch", no brooch held: the page is "Now in the pack:
silverleaf." then "You aren't carrying that.", the same as with the passage written but for the passage (both
pages then show the first-visit note on the town's guild). No stand-in line is added, and nothing says the attempt
came to nothing.

#### Files

- **New:** `engine/results.py`.
- **Edited files.** `engine/operation.py` holds the output flag, the mover's list and the original carry list for
  this input in memory. `scenes/world.py` orders held output, recovers it, and saves the narrator obligation with
  its action. `engine/ledger.py` and `scenes/combat_scene.py` distinguish preparing narration from showing it.
  `scenes/trade_narration.py` and `engine/outcome_prose.py` account for which results the player has already seen.

#### Tests, each named by the fault it catches

Existing tests that pin this machinery, to copy from: `executor_463_test`, `page_order_722_test`,
`part_line_715_test`, `gargoyle_467_test`. All four pass unchanged on the scratch build `[run]`.

| Test | The fault it catches |
|---|---|
| In a later step of a line of several steps, `result` with a line: the line is shown before the line's passage | The engine's line told after the prose |
| The same: the entry stands before the first marker in `op.held`, and its text at the matching place in `op.lines` | The second list left in the old order |
| The same, with a `waited` entry held before the marker: a later step calls `ws.flush()` inside its own operation with nothing said before it, then narrates | The count into `op.lines` off by one |
| In a line being collected, a step that narrates first and then calls `result`: the line still comes first | Order depending on which the handler called first |
| A single action whose narration is told at once: a result line said after it comes after it | A line moved where no marker holds the passage |
| `result` with no operation open prints the line at once; with no line and no note it prints nothing | A crash, or a blank line, where nothing holds output |
| After `result` with a line, a `note` held next is appended as today, and `op.first_next` is false | The mark left set, so an unrelated line jumps the passage |
| The row has `shown`, and the operation's saved record has it too | A mark lost at the commit |
| The passage cannot be written: the stand-in gives no line for a shown row; when a shown row with facts stands and no other row is left, it gives no line at all; with no row at all it still gives one plain line | The result said twice; a part said as if all was done |
| A step failed and the only row with facts is shown: `line_standin` returns nothing | The part-done line doubled |
| The game closes after the commit and before anything is shown (the harness's `crash_after_commit`): at load the held line is shown once and no line is made from the shown row | The result said twice at recovery |
| A row written by `ledger.add` with facts and no line still gets its stand-in line | Rows never shown going silent |
| `ledger.told()` still returns the `say` of a shown row | The narrator losing a fact because the player was shown it |
| `result(..., cause="no_room")` puts `cause` on the row | A cause dropped |

#### What a player sees change after B2 alone

Ordinary commands keep their existing receipts. The closure's new branch runs only when `op.first_next` is true, which only `result` sets, and nothing calls
`result` until B5 calls the mover. The five readers and the new branch of `stood_standin` act only on a row with a
`shown` key, which only `result` writes; no existing code writes a row key named `shown` `[read: a search of engine/,
scenes/, services/, npc/, storage/, core/, ui/, llm/, character/ and world/ for "shown"]`. `to_pack` is not touched
by B2. The first commands to use the new receipts are scheduled for B5 (4.6, rows 1, 5 and 6). The shared carry
writer also preserves an explicitly empty audience on reopening, as described above.

#### B2 build and verification

Codex implements B2 as **c268**. `tools/sim/declared_result_c268_test.py` exercises the output order, rollback and
recovery on reopening. `tools/sim/result_narration_c268_test.py` covers a misleading draft after a mixed result,
the wholly unsuccessful control, and a sale receipt whose fact still belongs in the correct character's next eligible
narration after failure and reopening. The interruption cases stop after the action, after the passage and at the
end of the turn. They include discarded place and fight requests, empty and named audiences, a full carried list,
and travel within a town, to another town and back. Production actions first use the result declaration in B5.

### 4.4 Build B3: one mover

**What it is.** One function, `move`, is the only new way a thing changes holder. It debits the lot that was chosen,
returns a `Transfer` naming the lots really debited and credited, is handed the pack's size by its caller, saves to the
named character's own row, and writes each row through `result`. The approved interface covers five routes. The first ordinary caller is B5.

The following three results describe the pre-c270 baseline rehearsed in 72b FACTS.md §1. They explain the defect that led to the shared selector and allocator in combined B3.

- `inventory.take_item` (`engine/inventory.py:347`), on its default path, does not take from the stack that was
  chosen: it takes from the first stack the pack would stack it with, and returns a record carrying the chosen stack's
  id. Pack A torch x3, B torch x3, one of B asked: the pack ends A x2, B x3. Five of B from venison A (wolf) and B
  (boar): B x1 is left, and the record says "B x5, from a boar" though three were the wolf's. `inventory.take`, and so
  today's `on_drop`, `on_store` and `on_retrieve`, use that path. With `exact=True` it takes from the chosen lot only,
  gives a part of a lot a new id, keeps a whole lot's id, and takes nothing when asked for more than the lot holds. It
  also refuses a lot whose good is not in the game's data, gear whose quantity is not one, and any take from a pack
  holding two lots under one id.
- `inventory.add` (`:209`) tops up a stack that is there, under that stack's id, puts the rest in new stacks under new
  ids, and returns what did not fit. Its `credited` map says which stacks got how many. It tops up a stack from
  elsewhere, so a boar's venison added to a wolf's becomes a wolf's.
- `inventory.move_lots` (`:320`) takes from the chosen lot first, reaches only to lots that can stand for it, keeps
  each lot's record, and changes nothing unless all can move. A gift uses it today. No pair of B3 uses it.


#### Approved c269 amendment 1 · December 9

The owner approved the reviewed c269 brief and assigned the build to Codex. The acceptance text is
`meravia-evidence/2026-12-08_b3_trade_review/CLAUDE-REVIEW_B3_PROPOSAL.md`, SHA-256
`36115bacf4131e65db0f04df6200558856bd83fbb57aac65b06314a87107b9ad`. This section applies its decisions
to the canonical plan. The task branch is `codex/doc72-b3-mover`, based on `cbec232`. c270 and c273 have separate
briefs. The December 9 repair instruction supersedes the earlier two-release sequence. Land c270, c273 and c269 together on one candidate after the exact-tree suite, Claude's changed-lines check and owner approval. The mover needs c270's allocator on both incoming pack routes.
The ordinary drop and pickup handlers move in B5 and stage 4a respectively.

#### The data file and its startup check

`data/rules/moves.yaml` declares the five routes below. Startup calls `holding.problems()`. Check missing,
unknown and duplicate routes and require the named fields in each shown line. Reject invalid format fields,
conversions, format specs, unmatched braces and story dashes. Literal braces may be escaped.

| From | To | Successful receipt |
|---|---|---|
| Pack | Ground pile | `Left here: {what}. Items left behind vanish after {days} days.` |
| Ground pile | Pack | `Now in the pack: {what}.` |
| Loose object | Hand | `Now in hand: {what}.` |
| Hand | Loose object | `Left here: {what}.` |
| Loose catalogue good | Pack | `Now in the pack: {what}.` |

#### `move`

```text
move(scene, actor_id, selection, to, n=1, reach_to="like", room=None)
    require a supported pair and reach, and a positive integer n
    require the same live scene, actor and physical save row that opened this operation
    for a pack destination require the acting character's nonnegative integer slot limit
    re-read the selected owner, store, place and ID
    if absent or replaced, return Transfer(asked=n, delivered=0, why="gone")
    validate the stock to be debited before the first write
    apply actual debits and credits, save them and declare the rows inside this operation
    append the transfer to op.moved only when it has credits
```

Use `actor.bind(seat.actor)` and `store.character_rows(actor_id)` around the entire `seat.operation(...)` in direct
tests. Verify the player's private saved-row snapshot before moving and before the outer save. If another scene has
committed against this character, roll back, reload that seat, and retry against its current stock. A local edit in
the current operation survives this check. A neutral or bare operation, the wrong scene, a different actor, or temporarily selecting a guest row inside
a host operation all fail before a transfer. A renamed first character may still own the physical first-player slot.
Check a separate saved guest before and after rollback, retry, delivery of its pending receipt and reopening.

#### What each pair of stores promises

- **Pack to ground.** Take from the selected ID first. `none` stops there. Under D13 and the owner's Q2 default, `like` and `same` reach only other lots the pack would actually combine with the chosen lot (`inventory.interchangeable_lots`). Additional eligible lots are visited in pack order. Reject duplicate pack IDs,
  invalid contributing stock, unknown goods and a nonstackable quantity other than one before clipping it.
  Use `inventory.take_item(..., exact=True)`. Record each source debit. Group only pieces interchangeable under
  all their saved fields. Append each group as a new ground entry. Its first piece keeps a free whole ID.
  A split leaves the remainder under the original ID. Allocate a free arriving ID for a split or collision.
  Preserve other unexpired piles, the origin of each group and the actual units on each receipt.
- **Loose object to hand and hand to ground.** Select and re-read the stable identity as a field name and a positive
  integer. Prefer `data.instance`. When absent, use `data.incarnation` from folio enrollment.
  A missing, invalid, changed or differently named tag yields `gone`. Ordinary `objects.make` assigns a fresh
  `instance` in its creation transaction. Keep the pilot's own tags. Use `objects.take` or `objects.drop`.
  Heavy objects and full hands deliver zero and produce no success row. The caller handles the refusal.
  A successful one-object route asked for more delivers one with `why="short"`.
- **Ground pile to pack, after c270/c273.** Check a unique ground ID and the receiving pack. Offer
  `min(n, live_quantity)` to c270's actual allocation once. Its ordered increments are the credits.
  Withdraw their sum from the stored `PlaceState.ground` entry, keeping the original ID and minute on a remainder.
  Abort the operation on a debit mismatch. A whole stackable lot entering one new slot as its sole credit
  keeps a free ID. Partial pickups, split allocations and collisions require fresh IDs for new slots.
  Absorption keeps the receiving ID. Gear receives a new pack ID under B3. D19 remains with stage 4a.
- **Loose catalogue good to pack, after the same release.** Verify the kind, fit the full unit through the same
  allocator, and only then consume the original entity in the operation. No room leaves it untouched.
  Both pack entries use actual credited IDs, total count, ordered `lots` and `quantities` for the `gained` row.

All fresh IDs avoid surviving source and destination IDs plus IDs already allocated in the move.
If six are requested, four exist and two fit, the transfer is `asked=6, delivered=2, why="no_room"`.
The capacity row accounts for the two offered units that could not fit. With room for four, the result
is `delivered=4, why="short"` with no capacity row. A deliberate two-of-five pickup leaves three by choice.

Shown rows carry `of=actor_id`, `facts.what` and the actual line. A `left` row has the corresponding cause,
`set_down` or `no_room`. Use a completed-action `say` with `carry=True` on a shown move that earns a fact.
B2 keeps that obligation with the action until the character's eligible narration commits. The operation's
presentation belongs to that actor. `op.moved` and the input's `line_ops` carry exact debits and credits
between steps. They end with the input. The save keeps the items, entities, results and eligible narrator fact.

#### The cap for loose things, and what B3 changes when a place is full

Today's `objects.trim` (`engine/objects.py:307`) `[read]`:

```
def trim(store, place: str, minute: int) -> int:
    """Unowned, unauthored things at a place: those untouched past fade_days go, then the oldest untouched past per_place. Returns how
    many went."""
    rows = [e for e in store.find_entities(kind="object", state=("here", "hidden", "broken"), place=place)
            if not e.owner and e.data.get("made_by") != "authored"]
    gone = [e for e in rows if _faded(e, minute)]
    keep = sorted((e for e in rows if e not in gone), key=lambda e: (int(e.data.get("touched", e.since)), e.ref))
    gone += keep[:max(0, len(keep) - int(O["per_place"]))]
    for e in gone:
        change(store, e, "gone", minute, "faded")
    return len(gone)
```

`per_place` is 6 and `fade_days` 30 (`data/rules/objects.yaml:18, 20`). A thing that goes is changed to "gone",
and `change` deletes its record.

**Today.** `objects.make` (`engine/objects.py:101`) calls `trim(store, place, minute)` after it makes a thing (`:123`),
and `objects.drop` (`:259`) after it sets one down (`:272`). Both set the new thing's `touched` to the current minute,
so it sorts last by minute. It is removed in the same call only when, among the other unowned, unauthored things at the
place, at least `per_place` were touched in the same minute and sort after it by ref `[mine, from reading trim]`. That
is what the run built: six loose things made in one minute and a seventh set down whose ref sorted first. The seventh
was gone at once, while the `Transfer`, the row and the line said it lay there `[run]` (evidence: 72b RUN.md, script 9,
finding 1).

**What B3 changes (amendment A50).** `trim` gains a parameter `keep` and never removes the thing named in it, neither as
faded nor for the cap; `drop` and `make` pass the thing they placed. Another goes in its stead: the first of the rest by
minute and ref.

```
trim(store, place, minute, keep="") -> int                        # engine/objects.py, after B3
    rows = <as today>
    gone = [ e for e in rows if _faded(e, minute) and e.ref != keep ]
    stay = sorted((e for e in rows if e not in gone), key=(touched, ref))
    gone += [ e for e in stay if e.ref != keep ][ : max(0, len(stay) - per_place) ]
    <change each of gone to "gone", "faded", as today>;  return len(gone)
# in make:  trim(store, place, minute, keep=ref)        # engine/objects.py:123
# in drop:  trim(store, place, minute, keep=e.ref)      # engine/objects.py:272
```

After it, a thing set down at a place at its cap lies there, and a thing made there is there; one of the others went
`[run]` (evidence: 72b RUN.md, script 9, finding 1).

**The existing callers it affects** `[read: a search of engine/ and scenes/ for objects.make, objects.drop and trim]`:

| Caller | Path and line | What it does |
|---|---|---|
| `make` calls `trim` | `engine/objects.py:123` | Edited: passes `keep=ref` |
| `drop` calls `trim` | `engine/objects.py:272` | Edited: passes `keep=e.ref` |
| `station_offcut` calls `make` | `engine/objects.py:139` | A workshop offcut, made once per place; reached from `features.ensure` (`engine/features.py:344`) only when the store's `contract_pilot` was set (gone with f962) |
| `place_marker` calls `make` and `drop` | `engine/markers.py:196`, `:198` | Placing a marker. Its preparation already refuses with "full" when the place holds `per_place` or more such things (`engine/markers.py:183` to `:186`), so this path should not push a place past its cap `[mine, from reading]` (gone with f1151) |
| placing a carried thing calls `drop` | `engine/physical_placement.py:391` | A thing in hand placed on a support (gone with f984) |
| a ruling's new thing calls `make` | `engine/ruling.py:308` | A thing a ruling names is made at the place, with a `made` row and the line "<name> is here: ..." |
| `drop_object` calls `drop` | `scenes/inventory_actions.py:445` | Today's set-down from the hand. Deleted in B5; the hand to lying pair calls `drop` instead |

`trim` has no caller outside `engine/objects.py`. Outside `engine/` and `scenes/`, `tools/approaches.py:1059` and
`tools/ruling_eval.py:280`, `:282` call `make`; they are tools, not play.

**What a player could notice, rarely.** Today: a thing just set down, or just made by a ruling, can vanish in the same
call though the line says it is there. After B3: it stays, and a different unowned thing at that place, the one first by
minute and ref, vanishes instead. This change is visible after B3 alone, because two of the callers above run in play
for every player: today's set-down from the hand (`drop_object`) and a ruling's new thing (`engine/ruling.py:308`).
`station_offcut` ran only under the contract pilot (out with f962), and `engine/physical_placement.py:391` only on a trial path (out with f984).

D4 was approved on 2026-12-09. The cap of twelve includes the protected object. Later trims can remove it normally.

#### The fence on where a thing may be written

Following `tools/purity.py`, which names the one file allowed to write a fighter's effects (`EFFECT_ALLOWED_FILES`,
`tools/purity.py:42`) and fails a test on any other writer `[read]`:

```
# tools/purity.py  (NEW rule beside EFFECT_ALLOWED_FILES)
THING_ALLOWED_FILES = ("engine/holding.py",)
THING_STORE_FILES   = ("engine/inventory.py", "engine/objects.py", "engine/equipment.py")     # the stores themselves
THING_WRITES =
    a call, in any other file, of one of these functions of a store file, under whatever name that file imports the
    module (the scenes write `inv.`; others write `inventory.`):
        inventory: add, take, take_item, move_lots, remove_goods, leave_on_ground, pick_up, take_from_ground
        objects:   take, drop, change, make
        equipment: equip, unequip
    and a direct write, in any other file, to one of a character's lists: `.inventory`, `.stash`, `.key_items`,
    `.equipment`, and the scene's own name for the pack, `.pack` (an assignment to it, or append, remove, pop, insert,
    extend, clear, or an item set on it)
THING_SCAN_DIRS = today's WRITE_SCAN_DIRS (engine, scenes, npc, services) and character
                  # character/kit.py fills a new character's pack. simbot.py and simlib.py are test harness.
THING_EXEMPT = every (file, function) that does one of those today, with how many such writes it holds
                  # written out in full by the builder from the scan's own first run. It may only shrink: an entry goes
                  # when its function is clean, and its number may only fall, so an exempt function cannot gain a write
                  # unseen. Keyed by function, not line.
thing_writes() -> report new, larger, smaller or missing exemptions
thing_writes_c269_test.py checks those four cases and the scanned production tree.
```

The scan must read each file's imports to learn which name is the store module, because `add` and `take` are common
names. Written as a scratch scan of this rule before `.pack` was added to it, the first run on the trial branch found
50 calls of those functions in 21 files and 18 direct writes to a character's lists in 9 files: 50 exemptions by file
and function `[run]` (evidence: 72b RUN.md, script 5). The c269 scan on `cbec232` counts 72 writes in 52 functions with `.pack` included.

**The fence is a tripwire for the forms it names, not a count of every writer.** Three forms it cannot see, with the
eleven such writes found today `[run]` (evidence: 72b RUN.md, script 11): a write through `.pack` (2:
`scenes/field_actions.py` `field_salvage`, `scenes/spell_actions.py` `read_codex`; the rule above now names `.pack`); a
write through a bare name that is a pack or a bag (5: `engine/crafting.py` `use_material`, `engine/folio_seal.py`
`stock` (gone with f1049), `scenes/inference_frame.py` `build`, `scenes/inventory_actions.py` `on_use`, `scenes/shop_actions.py`
`settle_sale`); and a count changed on an item, `x.quantity` (4: `engine/crafting.py` `use_material`, `engine/loot.py`
`found_materials`, `scenes/field_actions.py` `field_salvage`, `scenes/inventory_actions.py` `on_use`). Not every one
moves a thing between holders. Each kind, when it is moved, lists the writes it is allowed: which are a transfer,
which use a thing up, which make one, which throw one away.

#### The check of what a move means

The fence checks where a write is made, not whether it is right. So the mover also has these tests:

```
for every drop and pick-up case of the table below, and every pair, on a scene:
    before = every lot, with its id and count, in every store the move reads or writes
             # for the hand and for loose things: each thing there, by its ref, counted as one
    t = move(...)
    after = the same
    assert the units debited equal the units credited
    # a move that puts a thing elsewhere in the place, its Debit and its Credit naming one lot (8.5: a whole ground
    # entry, or lying to lying), leaves that lot's count as it was: the two asserts below skip such a pair
    assert each Debit names a lot that was there before, and that lot holds that many fewer after (or is gone)
    assert each Credit names a lot that is there after, and it holds exactly that many more than before (a lot
           # that was not there before counts from 0): a lot that already held enough and got nothing fails
    assert the first Debit, when there is one, is the chosen lot
    assert no other lot changed, but for what the place's cap for loose things or the ground's days remove
           # a place at its cap is a case of its own (two rows below); the thing placed is never what goes
    assert t.delivered counts only credits to the store asked for
```

The historical 72b FACTS.md §2 examples below have two updates for this build. D13/Q2 governs the two cross-origin drop rows. Pickup rows show the older whole-pile request. The current explicit-count contract and both incoming routes are specified above.

| Move | Before | Asked | After | Transfer |
|---|---|---|---|---|
| drop | A: torch x3, B: torch x3 | 1 of B, like | A x3, B x2; ground new1 x1 | 1, 1, all; debit B x1; credit new1 x1 |
| drop | A: venison x3 (wolf), B: venison x3 (boar) | 1 of B, like | A x3, B x2; ground new1 x1 (boar) | 1, 1, all |
| drop | A: torch x3, B: torch x3 | 5 of B, like | A x1; ground B x5 | 5, 5, all; debits B x3, A x2; credit B x5 |
| drop | venison A (wolf) x3, B (boar) x3 | 5 of B, same | A x3; ground B x3 (boar) | 5, 3, part, short |
| drop | venison A (wolf) x3, B (boar) x3 | 5 of B, like | A x3 stays in the pack. Ground B x3 (boar). | 5, 3, part, short. Only B is debited (D13/Q2). |
| drop | A: torch x3 | 5 of A, like | pack empty; ground A x3 | 5, 3, part, short |
| drop | S: longsword x1 | 1 of S | pack empty; ground S x1 | 1, 1, all |
| drop | A: torch x3 | 1 of Z (gone) | unchanged | 1, 0, none, gone |
| pick up | ground G: torch x4; pack P: torch x2, 20 slots | G | P x6; ground bare | 4, 4, all; credit P x4 |
| pick up | ground G: torch x5; pack P: torch x8, 1 slot | G | P x10; ground G x3 | 5, 2, part, no_room |
| pick up | ground G: torch x5; pack S: longsword, 1 slot | G | unchanged | 5, 0, none, no_room |
| pick up | ground G: longsword x1; pack empty | G | pack new1 x1; ground bare | 1, 1, all |
| pick up | ground G: torch x5 | Z (gone) | unchanged | 1, 0, none, gone |
| pick up | ground G: torch x5, lain past its days | G | ground bare | 1, 0, none, gone |

#### Files

The five routes use `engine/holding.py`, `engine/inventory.py`, `engine/objects.py`, `engine/operation.py` and `scenes/world.py`.
`storage/campaign.py` and `storage/playerstable.py` retain the exact physical player row in memory for comparison.
The database and player-record formats stay compatible.
The data declaration is checked in `engine/data_check.py` and the writer fence lives in `tools/purity.py`.
Run `tools/sim/holding_move_c269_test.py` and `tools/sim/thing_writes_c269_test.py`, followed by the strict
replays and full suite. Both incoming routes use the c270 allocator. A partial withdrawal from a stored ground
entry preserves its minute and ID. A rejected or interrupted transfer rolls back in its original character's seat.

#### Tests, each named by the fault it catches

| Test | The fault it catches |
|---|---|
| Two stacks alike, the second chosen, one dropped: the second loses it | The first like stack debited for the chosen one |
| Venison of two origins, the boar's chosen, one dropped: a boar's unit lies on the ground and the wolf's lot is whole | A unit that changes what it is in transit |
| Five requested of the named boar lot, with three wolf and three boar. Both `like` and `same` drop three boar, leave all three wolf, and report part/short. Repeat with interchangeable torches and take five from the two stacks. | A drop silently spending a different origin, or failing to reach compatible stock |
| Reach "none": only the chosen lot is debited | A move past the chosen lot when none was allowed |
| Five torches from two stacks: one entry of five on the ground | Like lots left as scattered entries |
| A part of a stack dropped: the ground entry has an id the pack does not hold | Two things under one id |
| The check of meaning, over every case | A wrong debit or credit inside the allowed file |
| `(ground, pack)` with room for part: the pack is credited, the rest lies under its old id with its old minute, one `gained` and one `left` row, `status` "part", `why` "no_room" | The remainder bounced and its days restarted; a part told as the whole |
| `(ground, pack)` with no room: nothing moved, a `left` row with cause "no_room" and the note, no line "Now in the pack", `status` "none" | The overflow told as taken |
| The `gained` row's `item` is the id of a stack in the pack; a `left` row's `item` is the id of an entry on the ground | A row naming an id the destination never held |
| `(lying, hand)` with full hands or a heavy thing: nothing moved, no row, `why` returned | A failed taking recorded as a taking |
| `(lying, pack)` with a full pack: the thing still lies there and the pack is unchanged | A loose thing destroyed for a good that did not fit |
| `(lying, pack)`, the plain case: the thing is gone, the pack holds the good, the `gained` row's `item` is a pack stack, and the shown line is "Now in the pack: {what}." | A credited good taken with no receipt |
| `(lying, pack)` for a loose thing that is not a good (a raw material is one): raises `ValueError`, nothing changed | A handler routing a thing to a pair that cannot take it |
| Two asked for and one moved, for each of `(lying, hand)`, `(hand, lying)` and `(lying, pack)`: `asked` 2, `delivered` 1, "part", "short"; asked for one: "all" and no `why` | A part reported as the whole |
| A thing gone since it was chosen, and a ground thing chosen at another place: `status` "none", `why` "gone", nothing written | A stale choice acted on |
| A loose thing chosen; it ends, and another of the same name is made at the same place, under the same ref, before the move: `status` "none", `why` "gone", and the new thing is untouched `[run: s4a_4, E]` | A replacement taken for the thing chosen |
| A `Ref` whose `owner` is another character: `move` raises `ValueError` | A thing in someone else's store moved |
| An unknown reach raises before anything changes, in `take_lots` and in `move`, even when the pack holds one lot | A typo in a reach passing unseen |
| A pair not in `moves.yaml` raises `ValueError` | A handler inventing a move |
| `holding.problems()` on the file as it is: no fault. Handed rows: a fault for a pair not in `PAIRS`; a pair given twice; a pair of `PAIRS` with no row; a missing receipt field; an unclosed brace; a fact its pair does not pass; a bare `{}`; a format spec or a conversion; a dash. Doubled braces pass and print as one | A table that says more than the code does; a line that fails only in play |
| A pack holding two lots under one id: `move` raises, and does not answer "gone" | A fault in the save told as a thing not carried |
| `move` for a character the save does not hold (one stood beside the first with `simlib.stood_beside`) raises before anything changes | A write for a character that cannot be saved |
| A pair into the pack with no `room` raises; the source of `move` reads neither `ws.acting` nor `ws.pack_slots` | A pack sized from the wrong character |
| Five dropped when three are held: three lie there, `status` "part", `why` "short" | A part told as the whole |
| `save`: a second character stood beside the first, given a saved row of its own; a thing moved into its pack: its row changes and the first character's does not | A save through the wrong row |
| A move for a second character inside an operation the acting character opened raises; an operation with no bound character is also rejected before a write | A line on the wrong character's page |
| Each move that credited something adds one `Transfer` to `op.moved`; one that credited nothing adds none | A later step told of a move that did not happen |
| Each row a move writes has `of`, `facts.what`, `shown` when it has a line or a note, and `cause` on a `left` row | A row the stand-in or the narrator cannot read truly |
| A thing set down at a place at its cap, the others touched in the same minute: it lies there after, and every `Credit` names a thing that is there | The cap taking the thing just placed |
| A thing made at a place at its cap is there after it is made | The same, for a thing made |
| `thing_writes()` reports no new, changed or missing exemptions, in a test file of this build's own | A new writer outside the mover |

The historical 72b run used its former whole-pile contract. Its additional observations follow `[run]` (evidence: 72b RUN.md, script 9): a
count below one raises for a thing in hand; a refusal states what was asked for (two asked for and too heavy: asked 2,
delivered 0, "heavy"; two asked for and a full pack: asked 2, "no_room"); an entry of four gone from the ground
since it was chosen: asked 4, "gone". A builder may add them.

Existing tests `[run]`: `told_661`, `data_check_once_776`, `datahash_tools_785`, `row_keys_622`, `recorder_440` and
`console_bytes_579` pass. `budget_data_459` and `isolation_456` fail on the data key until the re-stamp, and on
nothing else. `imports_514` failed before and after on the scratch copy, on one line of a tool's file that is not
this build's; f871 has since mended that line on the branch (0.1).

#### What a player sees change after B3 alone

The cap correction is visible through existing make and drop actions. Combined B3 also distinguishes inventory lots and lets the player select the one used or transferred. Ordinary handlers use the shared lot rule, while B5's drop is the first scheduled ordinary caller of `move`. The startup validator checks the five receipts.

#### What waits on the owner

D4–D8 are settled for c269. c270/c273 set the slot cost and shared choice among materially different lots. B5 uses D13 as implemented under Q2. D19 preserves a qualifying gear ID in 4a. D23 sends loose raw material to hand.

### 4.5 Build B4: binding

B3 landed on `main` at `0d45291`. Codex built B4 (c307) on `codex/doc72-b4-binding` from that tree. The binder
is available for a caller to test. B5 supplies its first ordinary handler. Stage 4a adds references to an earlier
transfer with the first ordinary pickup caller (D10, §8.7).

A handler will bind inside its operation against the named character's reachable stores. The scene records
`line_read_steps` when it first has the reader's plan, before material checks, repair or audit. An aligned step
gets its own clause. If a repair leaves one step of an originally compound reading with no declared clause,
that step still has no attributable words. This also holds when dispatch supplies the entire input as its text.
A reader-named torch can bind there. A blank item needs the complete own name in attributable words (D9).
A withheld deed or an item named only by a sibling cannot authorize the binding.
When the reader's step order puts an action verb in a different clause, position alone cannot supply the
blank item's name. A uniquely identifiable conditional deed still withholds its item on an unaligned split.
The sibling check recognizes B1's word forms, including a reader's “staves” for a sibling's “ash quarterstaff.”

`InventoryActions.step_words(intent, text, *, with_recipient=False, stock=None)` returns a frozen
`Said(text, how, negated=(), split_object=None, line="", held_back=False)`.
`line` (f928, pick 3) is set only for `"none"`: the object words of the line's pieces that carry the step's verb (the
whole line less its subjects' verbs and the action words, when no piece carries it), or empty when the line holds an
if, unless or holding-back word. `held_back` (f930, pick 5) is true when the step's own words are a denial of its own verb (f955: also through a closed list of auxiliaries of intention, wanting, obligation, permission, ability and readiness between them, as in "not going to drop", "don't want to drop", "not allowed to drop"; "only", "merely", "simply" or "solely" after "not" does not deny the deed) or a "without <verb>ing" it
forgoes, and also for any match of the older withholding pattern ("consider", "rather than", "instead of", "never",
"do not", "will not", "don't", "won't", "nor", "neither"), whatever verb follows; a condition is no denial. The
"without <verb>ing" reading is unchanged by f955: "without wanting to drop" is reluctance, not a forgone drop.
`"own"` means the words belong to the step, `"none"` means no clause can be tied to it, and `"withheld"` means
the step withholds the deed or its words conflict with the reading. Its `text` preserves B3's existing
`lot_clause` result, including recipient handling. For example, B3 still gets its former string for a repaired
singleton. The binder consults `text` only for `"own"`.

**Owner ruling A, 2026-12-11.** “I fish; don't drop the torch” and the reverse clause order both bind nothing.
A directly negated deed survives the loss of its source during repair. The step still has no affirmative
clause of its own. Its `negated` field carries the object words after the negated action verb, including
objects and verbs coordinated under the same negative subject. A fresh explicit subject ends that scope.
The binder accepts direct negatives, refusals and decisions against an action at the beginning of a
masked clause. It recognizes an optional first-person subject, “please,” adverbs ending in “ly,” and the
action table's verb or its progressive form. A match against the reader's B1 candidates vetoes that
binding. A bare or pronominal object in such a prohibition also vetoes it. An affirmative survivor still
accepts the reader's torch. A conditional, a contemplated deed or a negative about fishing or a different
item keeps its previous treatment. This recognition does not infer an unstated refusal from narrative
context or an unregistered paraphrase.

**Owner ruling B, 2026-12-11.** A step's own words that identify a different item through B1 veto the
reader's choice. B1 checks the object words after the action verb, so the verb in “drop it” cannot name
gear called “Dewdrop.” With “put,” “set” and “lay down,” `split_object` preserves the object before B3
shortens its clause. A particle after the object closes its name before a location, recipient or manner
such as “with care.” The action's “down” cannot name griffon down. The object's own “down” survives in
“set down the griffon down.” The object ends before its location. A family, title or supplier can narrow its
B1 candidates. A general reading can agree through a tied B1 candidate. For example, “boar meal” agrees
with a reading of “hearty meal” that includes both families. It conflicts with a reading of “deer meal”.
Plurals use B1's existing ranking and a missing object or “it” keeps its ordinary fallback.
The standalone “I drop the lamp” read as “rope” binds nothing even when only rope is reachable. The game
already names “lamp” among the loose light sources in `data/rules/objects.yaml`. When the typed object
has no reachable B1 candidate, B4 checks the existing names of goods, equipment, materials, gems and
loose-object tag terms. Over names alone B1 finds a candidate exactly when its normalized word comparison
succeeds for at least one label. Such evidence can veto the reader's choice. Every physical binding still
comes from the actor's requested stores. Words unknown both in reach and among the public names keep the
previous reader fallback. B5 supplies the first ordinary caller.

#### The pseudocode

```
# engine/holding.py (c307)
key(x) = (x.owner, x.store, x.place, x.id)        # Ref, Debit or Credit
Bound(ref=None, also=(), how="nothing", refusal="")  # frozen
Said(text, how, negated=(), split_object=None, line="", held_back=False)      # frozen; line f928, held_back f930
by_name(refs, item, clause) -> Found
    if strip(item or ""): return resolve(refs, item)             # B1's ordinary named-item ranking
    if there are no eligible words for this step: return Found(none)
    eligible = refs whose complete own name occurs as whole words in clause, using B1's word normalization
    return resolve(eligible, clause, whole_words=true)           # extra fields may rank, never qualify a name

bind(ws, actor_id, kind, item, said, among) -> Bound
    if said.how == "withheld": return Bound()
    clause = None unless the step owns its words. Use said.text for a named read, or just split_object or words after the verb up to a place or exception for a blank read.
    refs = reach(ws, actor_id, among)
    ref, also = by_name(refs, item, clause)'s winner and ties
    if ref is None: return Bound()
    if a directly negated object is unnamed or resolves to a reader candidate: return Bound()
    typed = B1's winning and tied reachable object candidates for an own clause with a nonblank reader item
    if the typed object has no reachable candidate and matches a public name by whole words: return Bound()  # Vague words such as “one” and “all” name nothing.
    if ref.thing is an inventory Item:
        lots = reachable inventory refs in ref.store with the same inventory.kind_key as ref.thing
        if typed finds an item but shares no reader candidate in these lots: return Bound()
        choice = inventory.select_lot([lot.thing for lot in lots], ref.thing.name, clause=clause, world=ws.world)
        if choice.refusal: return Bound(refusal=choice.refusal)
        if choice.unavailable or choice.item is None: return Bound()
        ref = the ref in lots whose thing is choice.item
        also = by_name's equally ranked alternatives of other kinds, in their original order
    if typed finds an item and the resulting lot agrees with none of its candidates: return Bound()
    return Bound(ref, also, "by name")
```

**Plural names (D11, §4.6 rows 15–16).** B1 decides which kind the reader named. Its `staves` and `quarterstaves`
match an ash quarterstaff, and `the leaves` matches silverleaf. B3 receives the matched item's full own name and
uses the step's attributable words to select the lot. Two staves from different suppliers keep B3's existing
choice refusal. The known limit is a supplier together with an irregular plural. “The staves from Old Tam”
still asks which one. B4 uses B3's existing lot-matching rules.

Use the same name rule for all lookups by a migrated handler, including the lookup into hidden stores in §8.7.
Respect B3's shared lot choice when candidates would give different origins, families or titles. A failed
selection cannot authorize a second search against another clause. The old scratch path took raw griffon down for
“I set down the lamp.” A later resolver probe selected rope for “I drop the lamp, then examine the rope.” D9
allows neither selection. [B4 resolver check](C:/Users/tstil/Projects/meravia-evidence/2026-12-08_doc72_b2_receipt_repair/B4_READINESS.md)

#### The shape every moved handler has

```
on_<kind>(self, intent, text, *, chosen=none)                  # called inside the step's operation, as today
    ref = chosen                                               # a choice handed on by another handler
    if ref is none:
        said = self.step_words(intent, text)
        b = holding.bind(self, self.acting, "<kind>", intent.item, said, among=<its stores>)
        if b carries a shared lot refusal: self.refuse(its refusal); return
        if b.ref is none: self.refuse(<the words this handler uses today>);  return
        ref = b.ref
    <refuse, in today's words, a thing this kind cannot act on>
    t = holding.move(self, self.acting, ref, to=..., n=..., reach_to=..., room=<self.pack_slots() when to is the pack>)
    if t.status == "none": <say why not, by t.why, in this kind's own words>;  return
    <what else this kind does, reading t: a perk's hook, a clock, a deed>
    self.narrate(...)                                          # last. The engine's line is already ahead of it.
```

Why so `[read]`: today `on_use` sets `intent.item` and calls `on_give`, and `give_goods` sets `intent.target` and calls
`on_talk`, so a binding kept on the intent would ride along into another action. Binding only reads, so a handler does
it for itself; each step runs after the steps before it have committed, so it binds against what they really left. The
handler reads `intent.item` itself and passes it, because `intent_fields_646_test` reads each handler's source for the
intent fields it uses. The handlers are called by name with two arguments (`scenes/world.py`), so a keyword argument
with a default changes no caller. When the mover returns "gone", the handler says so and does not bind again: a second
look by name could pick a different thing, or fall into a branch for scenery. No `prepare_<kind>` is written for these
kinds; a kind that settles its thing there would hand the `Ref` to its handler as `chosen`, and the mover still looks
again.

#### Tests, each named by the fault it catches

| Supplied step, reachable stores and expected binding | Fault caught |
|---|---|
| The reader names torch, then names lantern, with only a torch in the pack. The first selects that torch, the second selects nothing. A reader-supplied “sword” can still match a longsword under B1. In a compound with no own clause, a reader-named torch still binds and a blank name binds nothing. Repeat the blank case after a repair leaves only that step. | Losing existing named-item behavior or treating a surviving step as a single-step input |
| Blank reader item, one step, “I drop the torch.” with a torch. It binds. “I set down the lamp” with only raw griffon down binds nothing. “I take the quarterstaff” with only an ash quarterstaff binds nothing. | Accepting a shared word as a whole item name, or losing a full name to punctuation |
| “I drop the lamp, then examine the rope” with only rope. With the drop clause aligned, it binds nothing. With the compound drop clause absent, it also binds nothing. A torch named completely in its own aligned clause binds the torch. | Reading a sibling clause or refusing every compound fallback |
| A reader names “hearty meal” in a clause that identifies one of two families. The matching lot binds. The same clause with only the shared name gets the existing choice refusal. | B5 reintroducing the B3 cross-family debit or an uninformative no-item refusal |
| Blank item, “drop it”, with a reachable torch, on the B4 interface. It binds nothing. Two equivalent pack entries for a named item still use the ordinary selection. | Treating earlier stock as a pronoun referent in B4 or changing interchangeable matches |

B4's `tools/sim/by_name_c307_test.py` observes `step_words` and `bind` inside actual scene dispatch with a stub
reader (single step, aligned compound, unaligned compound and a repaired plan). The first playable by-name use is B5. Its two-step test
checks the second step against the pack as the first left it. Earlier-transfer tests belong to §8.7.

#### Files

`engine/holding.py` supplies the records, binder and shared name lookup. `engine/inventory.py` exposes B3's
`kind_key`. `scenes/inventory_actions.py` supplies step words and the existing `lot_clause` string interface.
`scenes/world.py` holds the initial count with the line's reading, declared with `line_text` in `engine/actor.py`.
The existing shop, mount and property code calls its purchase-specific helper `purchase_words`. The
`line_patterns_648` census records the resumed-source check and the step's use of B1 word normalization. `earlier`,
`previous_step`, priority for earlier credits and the handoff itself are specified and tested in §8.7.

### 4.6 Build B5: drop and discard moved

**What it is.** `drop` is the first kind moved onto B1 to B4. `discard` is not a moved kind; only its use of the
functions B5 deletes changes. The owner approved its start once B4 lands, subject to the following prerequisites.

*Built as f1176 (2026-12-30, test `drop_moved_1176_test`).* Main had moved since this was written, and the build keeps what
it had gained: gear answers a count, told as one (f980), so S17 below now sets two longswords down; a key item is meant only
by its name (f919, f1064); the page's line names the lot's origin. The binder gained eight rules from 1,551 lines played
before and after and 572 read by the real model, and §4.5's `bind` below lacks them:
- words after "as" or "while" name nothing dropped;
- with a blank item, a deed "without" holds back ("without wanting to drop it") names nothing, and "without a word I drop it" does;
- a denial in the step's own words that reaches its object, key items included, says "You hold off for now.";
- the reader's own shorter word finds the thing ("the axe", a battleaxe), so row 19 holds only for a blank reader item;
- a longer name the step (or, for a step that names nothing but "it", the line) holds in full stands for the reader's shorter one ("the silver longsword", read as "longsword"), also
  where the shorter one is another held thing's whole name: with a rope and a rope ladder held, the real model read "rope
  ladder" as "rope" every time, and `by_name_c307_test` had expected a refusal there;
- "take out the lamp, look at it and leave it on the ground": a drop whose object is "it" is the thing named last before
  it, steps that say "it" and do not name it passed over;
- "draw the silver longsword and drop it" never drops another blade: what the reader names is worn, so nothing is chosen (before,
  the iron longsword in the pack was dropped). Setting down a weapon in use stays refused, as before;
- a blank item whose verb no list holds ("throw away the torch") takes D9's whole own clause.
Known and as before: two deeds read as one step, the drop under a verb no list holds ("I keep the rope ladder and throw away the
coil", read as "rope"), still set the ladder down; and a denial shared by two steps ("I'm not going to
stand here and drop the torch, then I look around.") is still told as a thing not carried.

*Corrected 2026-12-21 (f930):* "Today" now reads `on_drop` and `on_discard` as they are, and "After" has the scene save
its own player after the salvage hook with no `holding.save` (the owner's pick 9, approved 2026-12-13), answers a step
held back by its own words "You hold off for now." while a thing not carried keeps "You aren't carrying that." (pick 5,
ruled 2026-12-13), and names picks 2, 3 and 4 (f927 to f929) where it binds. The separate "corrected section 4.6" text
the decision sheet refers to was not found on disk, so the correction is written from the sheet's sentence. No row of
the tables below changes: none of them is a line held back or a line the three binder rulings decide.
The sheet's pick 9 says: "today on_drop saves the place and the player itself after the salvage perk runs. The
corrected text keeps that and adds no holding.save." "After" does something different: it saves only the player after
the hook and relies on holding.move having saved the place before it, because of row 32 (the overflow fault): saving a
copy of the place loaded before the hook would write over what the hook's overflow put on the ground. The owner
confirmed this on 2026-12-21: only the player is saved after the hook.

#### Conditions before B5 starts

- B1 through B4 have landed. Stage 0 has finished on the tree B5 will use (D36). Verify removal of the trial
  producer of `_material_object` and its conditional consumers before counting B5's finder or writer removals.
  A normal discard still passes its deliberately chosen item to drop.
- Integrate c272 under the owner's condition. Claude reviewed it on December 9. The suite on its exact landing
  tree must pass. Before B5 uses shown receipts, settle **both** behavioral findings in that review. First, a
  real ledger row with facts and no `say` that a specific fallback already named must appear only once across
  two rejected drafts. Test a receipt alongside a payment or an attentive-watch `found` row. Second, the shop
  must apply its `own_receipt` rule consistently to purchases and sales, both alone and with an unrelated
  shown receipt. Compare rejected drafts, an unavailable narrator and any fact still owed on the next input.
  Changing today's standalone purchase page is an owner decision. Pin the chosen result in
  `receipt_facts_c272_test` and check `budget_data_459_test`. A real combat-win test is a separate review
  suggestion. [Claude's c272 review](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_c272_review/CLAUDE-REVIEW.md)
  c272 integrated (2026-12-21). Gate 1 is met and pinned in `test_sayless_fact_named_once`. Gate 2 is met under a rule
  the builder chose and the owner confirmed on 2026-12-21: a deal reads the same alone and beside an unrelated shown receipt (a
  lost passage names a shop payment as it does alone, and the shop's till line covers the payment only in a rejected
  draft, f923), pinned in `test_shop_receipts_agree`, which keeps today's standalone purchase and sale pages; a purchase
  and a sale still read differently from each other, as they do today. The other consistent rule, not built, is that the
  shop's till line covers its payment in every input, which would change today's standalone pages: the owner ruled on
  2026-12-21 that the built rule stands. `test_real_win_names_its_rows` is the combat-win test. In `show_conflict`'s encounter
  branch beside a receipt a creature could be named twice: closed by f1176, which tells the sighting once.
- At B5's start, inventory every still-reachable ground writer. B5's outgoing drop must preserve a separate,
  addressable ID for each new split pile (D8), including two successive one-unit drops from one stack. Reopen
  and identify both. Record any remaining duplicate-ID producer for 4a's S3 gate. B5 exposes only outgoing
  routes. Incoming duplicates (S3), the denied-transfer narration check (S4), and the two loose-object
  routes (D44; what protected a trial's thing on them went out with f984) have acceptance cases before 4a starts (§8.7). [B3 review](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_b3_claude_review/CLAUDE-REVIEW.md)

#### Today `[read: scenes/inventory_actions.py on_drop and on_discard, as f930 leaves them on claude/binder-gaps]`

`on_drop`, with `clause = self.lot_clause(intent, text)` (the step's own words, B3) and `words = intent.item or clause`:

```
1. (gone with f983: a trial path's mark, intent._material_object, was acted on here)
2. if self.held_off(intent, text): return            # (f930) the step's own words hold it back: "You hold off for now.",
                                                    # nothing looked for, no time, the rest of the line goes on
3. if not clause: refuse "You aren't carrying that."
4. choice = inv.select_lot(pack, intent.item, clause=clause)    # B3's lot choice; c312's guard and f929's log inside
   if a loose thing in hand is named by the clause: drop_object(words, text, bound_ref=<it>);  return
   if choice.refusal: refuse it;  return                         # the shared lot refusal
   if choice.unavailable or choice.choices: refuse "You aren't carrying that.";  return
5. if choice is not qualified and carried_named(words) is not none: drop_object(words, text);  return
       # carried_named accepts a thing in hand when every word said is a word of its name: "the ladder" and "the rope"
       # both name a rope ladder in hand. drop_object: objects.drop; operation.transfer(out); a `left` row with facts
       # and no `of`; narrate. No engine line.
6. item = inv.take_item(pack, choice.item, max(1, intent.count))
   if no item and (self.refuse_key(words, "drop") or drop_object(words, text)): return
       # a key item: "<Name> is a key item. You can't drop it." (or "quest item"); else a thing in hand matched loosely
7. if no item: refuse "You aren't carrying that."
8. state = load the place; leave the item on the ground in state; operation.transfer(out); self.salvage(item)
   save the place (state, the copy loaded before the perk ran: row 32) and the player
   console.ledger("Left here: <label>. Items left behind vanish after <N> days.")
   narrate "The player sets down <label> and leaves it here."     # no row for the item dropped
```

`on_discard`: a step its own words hold back gets "You hold off for now." (f930). A key item named is asked about
("<Name> is a key item. Discard it for good? (y/n)"). Otherwise it calls `on_drop` with "You don't have that." as
that handler's refusal for a thing it cannot find.

#### After

```
on_drop(self, intent, text, *, chosen=none)
    ref = chosen
    if ref is none:
        if self.held_off(intent, text): return                  # the step's own words hold it back (pick 5, f930):
                                                                # "You hold off for now.", once; nothing looked for, no time
        said = self.step_words(intent, text)
        b = holding.bind(self, self.acting, "drop", intent.item, said, among=("hand", "pack", "key"))
            # pick 2 (f927): can't, cannot, would rather not and "without dropping" bind nothing when the step's own verb
            #   follows them ("can't drop"); "can't wait to", "can't help but drop" and "can't hold on and drop" still bind
            # pick 3 (f928): a step with no words of its own takes the reader's item only from a line whose object words
            #   name it, with no if, unless or holding-back word anywhere in the line
            # pick 4 (f929): a typed noun no item name knows lets the reader's item stand, and the case is logged
        if b carries a shared lot refusal: self.refuse(its refusal); return
        if b.ref is none:
            self.refuse("You aren't carrying that.");  return    # the same words as today: the thing is not carried
        ref = b.ref
    if ref.store == "key":
        k = ref.thing                                           # the same words as today
        self.refuse(cap_first(k.name) + " is a " + ("quest" if k.kind == "quest" else "key")
                    + " item. You can't drop it.");  return      # cap_first: engine/names.py
    to = "lying" if ref.store == "hand" else "ground"
    t = holding.move(self, self.acting, ref, to, n=max(1, intent.count), reach_to="like")
    if t.status == "none":
        self.refuse("You aren't carrying that.");  return        # gone since it was chosen
    if to == "ground":
        for piece in t.things: self.salvage(piece)              # the perk's hook, as today (scenes/passive_hooks.py:285)
        self.store.save_player(self.player_of(self.acting))     # the scene saves its own player after the hook, as today
        # the place: holding.move saved it before the hook, and the hook's overflow (to_pack) loads and saves it itself, so no
        # copy loaded before the hook is written over it (row 32). No holding.save.
    what = ref.name if to == "lying" else " and ".join(inventory.label(piece) for piece in t.things)
    self.narrate("The player sets down " + what + " and leaves it here.", text)

on_discard(self, intent, text)
    if self.held_off(intent, text): return                      # "You hold off for now." (pick 5, f930), before any key is asked about
    said = self.step_words(intent, text)
    key = self.find_key(intent.item) if strip(intent.item or "")
    otherwise use D9's by_name over keys with this step's eligible words, or no key if there are none
    if not key:
        b = holding.bind(self, self.acting, "discard", intent.item, said, among=("hand", "pack"))   # picks 2, 3, 4 as in on_drop
        if b carries a shared lot refusal: self.refuse(its refusal); return
        if b.ref is none:
            self.refuse("You don't have that.");  return         # the same words: the thing is not carried
        self.on_drop(intent, text, chosen=b.ref);  return        # handed on in the open
    <the question "Discard it for good?", unchanged>
```

A "part" Transfer is not refused or told apart: the line and the narration name what really went ("torch x3" when
five were asked for and three held). The handler does not tell the player how many were missing.

#### What is deleted

`drop_object` (`scenes/inventory_actions.py:437`) and `carried_named` (`:431`). After B5 neither has a caller
`[read: a search of the repository; no test in tools/sim names either]`. `refuse_key` (`:143`) stays: `on_store`
(`:1086`) and the sale (`:1417`) still call it.

#### Every difference from today's behaviour

The scenario numbers and “Before” column are the earlier rehearsal (72b RUN.md, “The forty scenarios”).
D11 accepted the “After” name cases in rows 8–25, with D9 controlling the blank-item fallback. D12 accepted the
other changes in rows 2–6 and 26–36. D13/Q2 now limits multi-lot examples to the lots c270 would actually
stack. D14 retained silence for the retired trial case in row 7. B5 compares the live, landed B3 tree to these outcomes.

*On the page.*

| | A player could, before | After | Proposed, and status |
|---|---|---|---|
| 1 | In a later step of a line of several steps, see "Left here: ..." after the line's passage (S10, S22) | The same words, before it | Decided by the owner, 2026-12-02 |
| 2 | Set a thing in hand down and see no engine line (S07, S09, S12a, S12c, S20a) | "Left here: <name>." | D5 approved 2026-12-09 |
| 3 | With the salvage perk, see "Salvaged: ..." then "Left here: ..." (S18) | "Left here: ..." then "Salvaged: ...". In a later step, "Left here" goes ahead of the passage and "Salvaged" still waits behind it (S18b) | D12. The perk's own line retains its place. |
| 4 | Drop five venison from two differently sourced lots and see one line for five (old S03). | With three of the chosen origin, a move takes those three and the receipt names three. A request that leaves materially different lots unresolved gets the shared choice refusal. | D12, limited by D13/Q2 after c270 |
| 5 | Drop from the pack on a turn whose passage cannot be written and see "Left here" then a plain line such as "You get it done." (S13a) | "Left here" alone | B2's last stand-in branch. The owner approved D2 on 2026-12-08. |
| 6 | Set a thing in hand down on a turn whose passage cannot be written and see a line made from its row, e.g. "You leave the rope ladder where it is." (S13b) | "Left here: the rope ladder." alone | The same; and row 2 |
| 7 | Have a thing marked by a trial path that is not carried, with no pack match and a key item of a like name, and be told "<Name> is a key item. You can't drop it." (S20b); otherwise nothing is said | Nothing is said either way | D14 accepted the silence. The marked trial branch is retired by Stage 0. |

*Which thing is meant.* These come from the one rule of B1 replacing today's three finders. Each is a change a player
would see, now that `drop` uses the rule.

| | Typed (as) | Held | Before | After | Proposed, and status |
|---|---|---|---|---|---|
| 8 | "the rope" (name) | A rope ladder in hand, a rope in the pack | The rope ladder set down (S08; `discard`: S12b) | The rope dropped from the pack | Fix (author). D11 approved |
| 9 | "torches" (name) | Torches in the pack | "You aren't carrying that." (S02, S04) | The torches dropped | Fix (author). D11 approved |
| 10 | "the longsword" (name) | An iron longsword, then a longsword | The iron longsword | The longsword | Fix (author). D11 approved |
| 11 | "the longsword" (name) | Dawnbreaker, Bane of Wyrms (a longsword), and a plain longsword | Dawnbreaker | The plain longsword | Fix (author). D11 approved |
| 12 | "the torc" (name) | A torch, then a torc | The torch | The torc | Fix (author). D11 approved |
| 13 | "the raw iron" (name) | Raw bog iron, then raw iron | Raw bog iron | Raw iron | Fix (author). D11 approved |
| 14 | "reliquaries" (name) | A reliquary | Nothing | The reliquary | Fix (author). D11 approved |
| 15 | "staves", "quarterstaves" (name) | A quarterstaff | Nothing | The quarterstaff | Fix (author). D11 approved |
| 16 | "the leaves" (name) | Silverleaf | Nothing | The silverleaf | Either way (author). D11 approved |
| 17 | "I look around" (whole line) | Raw iron | Raw iron | Nothing | Fix (author). D11 approved |
| 18 | "I leave the rest here" (whole line) | Silverleaf | The silverleaf | Nothing | Fix (author). D11 approved |
| 19 | "I drop the axe" (whole line, no full stop) | A battleaxe | The battleaxe | Refused | D9 and D11. A blank reader item and the shorthand “axe” cannot bind battleaxe |
| 20 | "I drop my sword" (whole line, no full stop) | A longsword | The longsword dropped (S16c) | "You aren't carrying that." | The same |
| 21 | "I drop my sword." (whole line, full stop) | A longsword | Refused (S16a) | Refused | No difference |
| 22 | "I drop the torch." (whole line, full stop) | A torch | Refused (S16d) | The torch dropped | Fix: punctuation no longer sticks to a word. D11 approved |
| 23 | A name that fits a key item and a thing in hand equally (S14) | Brass key, brass lamp in hand | "Brass key is a key item. You can't drop it." | The lamp set down | D11 approved |
| 24 | A name that fits a key item better than a pack item: "the silver amulet" (S15) | Silver amulet (key item), silverleaf | The silverleaf dropped | "Silver amulet is a key item. You can't drop it." | D11 approved |
| 25 | `discard` of a thing in hand matched only loosely | A thing in hand, no pack match | Set down inside `on_discard`'s own test, and only when the pack holds no match | Hand and pack ranked together by the one rule | D11 approved |

*In the record, the save and the model's prompts.*

| | Before | After | Proposed, and status |
|---|---|---|---|
| 26 | A pack item dropped leaves no row | A `left` row with facts, `of`, cause "set_down", the ground entry's id and the count | D12 |
| 27 | A thing in hand set down leaves a `left` row with no `of` | The same row with `of` and cause | D12 |
| 28 | The unit comes off the first like stack in the pack, whichever was meant | Off the chosen lot | D12 |
| 29 | Five from two lots of different origin lie as five of the chosen lot's origin | Only the chosen origin is debited. When three are eligible, three lie there and the other origin stays in the pack. | D12, D13/Q2 |
| 30 | The narrator is told "venison x5" for that drop | The actual chosen three, with the plain item name and delivered count. | Row 29 under D13/Q2 |
| 31 | A part of a stack lies under the id its stack still has in the pack | Under a new id | D8 and D12 |
| 32 | With the perk, a salvaged unit that does not fit the pack is laid on the ground and then lost: the place is saved from a copy loaded before it | It is kept: the place is saved before the perk runs | A fault of today's, mended in passing. Rare: it needs a pack already over its size |
| 33 | The reader's recent turns hold nothing for a pack drop | They hold the row's `say`, as for a thing set down from the hand today | Follows from row 26 |
| 34 | The narrator is told of a pack drop once, as the event; a person replying in the same turn is not told | The narrator's prompt holds it twice, as the game's fact and as the event; a person replying is told | D12, as for a thing set down from the hand in the rehearsal |
| 35 | Ids drawn later in the turn | Differ after a part of a stack is dropped | Follows from row 31 |
| 36 | (Gone with f983: no trial path marks a thing now.) A thing a trial path marked, in hand, is set down after the key-item check has run | It is set down without that check | The marked thing is in hand, so no key item is in question |

Gear asked for in a number (S17, "two longswords, drop two"): one piece is set down before and after; the page is the
same, and the Transfer reads "part", "short".

When the game closes after the commit and before the telling (S19a, S19b), the "Left here" line is shown once at load
and nothing is added, before and after.

#### Tests, each named by the fault it catches

| Test | The fault it catches |
|---|---|
| Each step of today's `on_drop` but the trial path's: the stores and words expected are recorded from today's code before the edit, and asserted after, the same but for the rows of the table above | The move changing what `drop` does |
| Search for the retired trial producer and conditional consumers after Stage 0. Keep the explicit `chosen` delegation case below. | An obsolete marker reintroduced in B5 |
| A line of two steps, "drop the torch, then head north": the walk still happens | A refusal or a binding that halts a line it did not halt |
| In a line of two steps, step 2 binds against the pack as step 1 left it, played as a typed line | A step bound against the turn's start |
| "drop the amulet" where it is a key item: refused, nothing moved | The key refusal lost |
| The same thing dropped by a typed `drop`, and by `discard` handing it on: the same stores, row and line after | A handler that works through one door only |
| `on_drop` handed `chosen` does not bind again; reached by a typed `drop`, it binds | A choice bound twice, or a delegation lost |
| After `on_drop` and after `on_discard`, the intent has no attribute it did not have before | A choice left riding on the intent |
| A thing chosen, then gone before the move: "You aren't carrying that.", and no second look by name | Another thing substituted |
| "discard the torch" with no key item of that name: dropped as by `drop`; with nothing of that name: "You don't have that."; a key item: the question | `discard` losing its way when `drop_object` goes |
| `on_discard` hands `drop` a thing in hand; `drop` never looks at key items for it | A delegation that widens what may be chosen |
| A pack item dropped on a turn whose passage cannot be written: the page says "Left here" once and makes no second line of it | The result said twice |
| The same, with the game closed after the commit: at load it is shown once | The same, at recovery |
| The body of `on_drop` holds no finder call and no `console.ledger` | The kind sliding back |
| Dropping gear with the salvage perk: one unit of its material is in the pack, and it is saved | The perk's hook lost, or its gain unsaved |
| Five dropped from two lots: the narration names what really lies there | A passage told from what was asked, not what was done |
| More asked for than held: what is held is dropped, the line names it, `status` "part" | A part refused, or told as the whole |
| Gear asked for with a count above one: one piece is set down | Gear dropped in a number it does not have |
| Blank reader item: “I drop my sword” with only a longsword binds nothing. “I drop the lamp, then examine the rope” with only rope moves nothing in the drop, both with an aligned drop clause and without one. | Violating D9 or borrowing a sibling clause |

The fence of commitments 1 and 4, in its general form (B5 starts it with one kind):

```
moved_kinds_<number>_test
    MOVED = ["drop"]                          # grows by one with each kind moved
    for kind in MOVED:
        body = the source of on_<kind> and prepare_<kind>
        assert body holds none of the finder calls of the census, no `console.ledger(` and no `console.note(`
        # a refusal goes through self.refuse, which prints its own note; that is not counted
```

#### Existing tests whose numbers or tables must change

| Test | Change | Status |
|---|---|---|
| `actor_632_test` | It holds the count of `self.player` in `scenes/` equal to a number. Today's `on_drop` and `drop_object` read `self.player`; the new code does not. Lower 792 to 789 | `[run]`: fails until lowered |
| `line_patterns_648_test` | Add one line to its `RAISED` table for `engine/holding.py` (the search in `words`, now handed the typed line by `bind`), beginning with the feature's number. No file's number is lowered: the searches today's `on_drop` reached are in files other handlers still reach | `[run]`: fails until the line is added |
| The finder census of B1 | The trial projected nine removals from `on_drop` (2), `on_discard` (4, with its `find_key` retained), `carried_named` (1) and `drop_object` (2), taking its 57 to 48. B1 counted 59 on its base. The B5 builder checks the actual removals and lowers the test by that count. | `[mine]`, from the census's own list of lines (evidence: 72a FACTS.md, section 2: `scenes/inventory_actions.py` lines 242, 242, 244, 244, 434, 442, 442, 457, 460) |
| The fence's `THING_EXEMPT` (B3) | Remove the entries for `on_drop` (`inventory.leave_on_ground`, `inventory.take`) and `drop_object` (`objects.drop`), or `thing_exempt_missing()` fails | `[run]` on the scratch scan: 50 exemptions before, 48 after |
| `intent_fields_646_test` | None: the new `on_drop` reads `intent.item` and `intent.count` in its own body | `[run]`: passes |
| `objects_592`, `questions_460`, `outcome_prose_c102` | None | `[run]`: pass unchanged. These three play a drop or a discard; the builder makes the full list by a search for the actions and reads each hit |

No kept recording holds a drop or a `left` row today, so none is re-stamped for the rows.

#### What waits on the owner

D11 through D14 were ruled on 2026-12-09 (§11.1). D9 limits blank-item fallback to a complete own name in the step's own clause. D2 lets a receipt stand alone. The B5 start conditions are at the beginning of §4.6.

### 4.7 One turn written out: five torches asked for, three held

The player types "I drop five torches." The reading is supplied by the harness: one step, kind `drop`, item "torch",
count 5. No model read the line. `[run]` throughout (evidence: 72b RUN.md, scripts 9 and 10; 72b RUN_CODE.md).

1. **Before.** The pack holds one stack: torch x3, id A. The ground at the place is bare.
2. **What the reader gives.** `intent.kind = "drop"`, `intent.item = "torch"`, `intent.count = 5`; `text` is the typed
   line. The step runs in its own operation, opened by the acting character.
3. **The binding.** `on_drop` has no `chosen` and no trial path mark, so it calls
   `bind(ws, actor, "drop", "torch", text, among=("hand", "pack", "key"))`. `named` is "torch", so the phrase is "torch"
   and the ordinary named lookup applies. `reach` lists stack A. `resolve`: `words("torch")`
   is {"torch"}; A's own name says it whole, so A ranks first and `also` is empty. `Bound(A, (), "by name")`.
4. **Not a key item,** so `to = "ground"`.
5. **The call.** `move(ws, actor, A, "ground", n=5, reach_to="like")`. The checks at entry pass (the owner is this
   character; the pair has a row and a branch; not into the pack; 5 is at least one; "like" is a reach; the operation's
   actor is this character; the save holds it). The second look finds A in the pack. `want` is 5.
6. **The pack to ground branch.** `take_lots(pack, A, 5, "like")`: A is the first lot and there are no others; it takes
   `min(3, 5) = 3` with `take_item(exact=True)`, the whole lot, so the piece keeps the id A. `got` is one piece, A x3.
   The debit is `Debit(actor, "pack", "", A, 3)`. `merged` leaves one piece. The place is loaded, the piece left on the
   ground at this minute, the place saved, then the character's row saved.
7. **After.** The pack is empty. The ground holds one entry, torch x3, id A.
8. **The row** (through `result`, inside the operation):

   ```
   {"kind": "left", "facts": {"what": "torch x3"}, "of": <actor>, "cause": "set_down", "item": "A", "count": 3,
    "say": "The player set down torch x3.", "carry": true, "op": <the operation's id>,
    "shown": "Left here: torch x3. Items left behind vanish after 3 days."}
   ```

   `operation.transfer(actor, "out", "torch x3")` is recorded on the operation first.
9. **The Transfer returned.** `asked 5`, `delivered 3`, `status "part"`, `why "short"`; `debits (A x3 from the pack)`;
   `credits (Credit("", "ground", <place>, A, 3))`; `things` the piece; `rows` the one row. It is appended to `op.moved`.
10. **The line held.** `result` set `op.first_next`, so `console.ledger("Left here: torch x3. Items left behind vanish
    after 3 days.")` went through the closure as a first line. This is a single action and the handler has not yet
    narrated, so no marker is held: the line is appended, and it stands before the passage.
11. **What the handler tells the narrator.** The status is "part", not "none", so nothing is refused. Torches are a
    good, so `salvage` does nothing; the character is saved again. `what` is "torch x3".
    `narrate("The player sets down torch x3 and leaves it here.", text)`. The narrator is also handed the row's `say`
    when its prompt is built (`ledger.told()`). Neither says that two of the five asked for were not there.
12. **The page, when the passage is written.** "Left here: torch x3. Items left behind vanish after 3 days.", then
    the passage.

**When the passage cannot be written.** The `left` row is shown, so `stood_standin` makes no line of it. What it adds
then depends on the ruling left to the owner by amendment A52:

- **If the owner accepts A52 (as built):** a shown row with facts stands and no other row is left to tell, so it
  returns no line. The page is "Left here: torch x3. Items left behind vanish after 3 days." alone
  `[run: scratch build, scripts 9 and 10]`.
- **If the owner rejects A52:** `stood_standin` falls to its last branch and adds one plain line that the deed stands,
  chosen at random from `stood_any`, such as "You get it done." This is what today's page shows for the same turn:
  `['Left here: torch x3. Items left behind vanish after 3 days.', 'You get it done.']` `[run: today's copy, script
  10]`. The reading against it: after five asked for and three dropped, that line reads as if all was done. The other
  way A52 names, a line that says how much was done, needs new words that nobody has written.

**The two-step case: drop two torches, then pick it back up** `[run]` (evidence: 72b RUN.md, script 2). The pack holds
two stacks, A and B, torch x3 each. The line is read as two steps: `drop`, item "torches", count 2; then `pick_up`,
item "it". D10 assigns that handoff and the ordinary pickup migration to §8.7. This historical run used a supplied reading and a rehearsal handler.

1. Step 1 binds "torches" to A by name; `also` is empty, because B is the same thing (`same_lot`).
2. `move(A, "ground", n=2)` takes two from A as a part, which gets a new id, new1. Row: `left`, what "torch x2", cause
   "set_down", item new1, count 2. Line: "Left here: torch x2. Items left behind vanish after 3 days." Transfer: asked 2,
   delivered 2, "all"; debit A x2; credit the ground here, new1 x2. Pack: A x1, B x3.
3. Step 2 binds "it": `words("it")` is empty, so nothing is named; the step just before credited one entry on the
   ground here, new1, listed by `reach` among ground and lying, so it is handed on.
4. `move(new1, "pack", room=<pack size>)`: `asked` is the entry's quantity, 2. `inventory.add` tops up stack A.
   Row: `gained`, what "torch x2", item A, count 2, lots [A], quantities {A: 2}. Line: "Now in the pack: torch x2."
5. After: pack A x3, B x3; ground bare. Both engine lines are shown ahead of the line's one passage.

With a step in between that moves nothing ("drop the torch, look at the lamp, then pick it up"), nothing is handed on,
and the pick-up refuses in its own words `[run: script 9]`.

### 4.8 Approvals and dependencies for builds B1 to B5

The owner's decisions for these builds are in §11.1. The implementation order is:

| Build | Ruling and prerequisites |
|---|---|
| B1 | The owner approved B1 under D1 on 2026-12-08. D9 and D11 first affect handlers that use the resolver. |
| B2 | Approved 2026-12-08. D2 lets a complete receipt stand alone. D3 puts a new protected receipt before pending shared narration. |
| B3 | Land c270/c273/c269 together, with the full suite on the exact landing tree, then a Claude check of the changed lines and owner approval. |
| B4 | Approved after B3 lands. The by-name binder uses D9. D10 gives the preceding-transfer handoff to 4a. |
| B5 | Built as f1176. Approved after B4 lands. Finish Stage 0, integrate c272 and meet §4.6's two behavioral receipt conditions before its first callers. D11–D14 are recorded in §11.1. |

**Already decided** `[owner]`: a reference carries its owner and its place (2026-12-03); in a line of several steps
an engine line that names a protected row comes before the line's one passage (2026-12-02); the builds stand on the
trial engine (2026-12-03), now in `main`, where each task branch starts (0.1).

**Two things earlier documents left in conflict, as this document settles them.**

1. *Whether B3 changes anything a player sees.* It does: the cap for loose things (4.4). The earlier promise that
   B1 to B4 change nothing a player sees was wrong for B3, and 0.3 now says so.
2. D10 puts `earlier`, `previous_step` and the preceding-transfer binding in §8.7 with ordinary pickup. §4.5 supplies the by-name binder.

---

## 5. The fences, the tool, and the two kinds that follow

### 5.1 The fences, as tests

Each fence is specified with the build that adds it. This table is where to find them.

| Fence | Commitment | Added by | Specified in | What it holds |
|---|---|---|---|---|
| `finder_census_c267_test` | 2 | B1 | 4.2, "The finder fence" | The count of finder calls outside `engine/holding.py` equals the baseline (59 for B1), lowered in the test by each kind moved |
| `thing_writes_c269_test` | 3 | B3 | 4.4, "The fence on where a thing may be written" | No writer of a thing outside the mover but the exempt list, which may only shrink |
| `moved_kinds_<number>_test` | 1 and 4 | B5 | 4.6, "Tests" | A moved handler holds no finder call, no `console.ledger(` and no `console.note(` |
| No caller of `placing.place` in play | The release boundary of stage 4 | 4a | 8.13 | Nothing in the game's own folders calls the placing until 4b |

### 5.2 Build B6: what holds on a person or thing, as a tool first

```
# tools/holds_report.py  (NEW, read-only). The first form of commitment 5.
for each person and thing in a save:
    print its id, and what each home holds on it now:
        the person's own record: gone, away_until, mood and its end, concern, looks_away_until
        the registry: the entity's state, since, deadline, tags; for a part of a place, its "now" states
        the character's record, where the subject is a character: heat, standing, room and its end, field powers
        the place's record, where the subject is a place: its locks
        the world's effect rows whose place is this one
        a fight under way: the fighter's effect rows, matched by the id rules of the fight
```

The homes are listed in doc 70's survey S04 (`docs/design/70_engine_map/`). The tool shows, on the kept recordings
and on any save, what a single view would have to return, before `holds_on` is designed. It changes nothing a
player sees. After stage 4a it also prints, for a part, the causes of 8.2.

**Its scope, written out after a review (2026-12-04)** `[not run]`. It reports the homes listed above and trial 62's
own holds: the condition kept in a character's `road["aid"]` (doc 70's survey S04, which also gives the id rules of
a fight). "Holds now" means a fact whose own end (`deadline`, `until`, `away_until` and the like) has not passed at
the save's minute; one that has passed is printed apart, marked ended. It opens the save's database read-only
(SQLite's `mode=ro`), never through `CampaignStore`, whose opening runs the migrations and sets the journal mode
(`storage/campaign.py:354`). Its tests: two characters, each with facts of their own, reported apart; an ended fact;
and the save file's digest the same before and after.

### 5.3 The kinds `store` and `retrieve`

They are moved in stage 5, after stage 4. `pick_up` is not here: it is moved in stage 4a (8.7). Each follows the
handler shape of 4.5 and needs its own touch list before it is built: who calls the handler, and what reads the
rows it starts to write. The item box is not one of the mover's stores yet; both directions land with these two
kinds, with their rows of the table of 4.4 written first. What is particular to each, read from today's code
`[read: scenes/inventory_actions.py, on_store and on_retrieve]`:

| Kind | `among` | The move | Today's line, kept | Known particulars |
|---|---|---|---|---|
| `store` | pack, key | pack to box | "Stored: <label>. Item box <used>/<cap>." | Refused with "There's no item box here." when `ws.can_store()` is false. A full box keeps the rest in the pack, with a note. A count of 0 means all (`intent.count or 99`). It has no narration today. **It waits on six stand-in sentences** for the new `stored` row (D31). Differences to rule: today the line names all that was taken out even when part came back, and it is printed even when nothing fitted, while `move` names the part that went in and prints nothing when none did; in a line of several steps the "Stored" line is placed ahead of the full-box note, the reverse of today. The row's `item` is the id the stack had in the pack; the box gives it a new one. `ws.can_store` takes no character and reads the scene's own player; it must take `actor_id` first |
| `retrieve` | box, pack | box to pack | "Took from the item box: <label>." | When the reader named a thing that is in the pack and not in the box, a note says "<Label> is already in your pack." and nothing moves. It is a note, not a refusal. A difference to rule: today the line is printed, naming the whole stack, even when the pack was full and the thing ended on the ground; `move` prints it only for what went into the pack |

---

## 6. The Codex features, and stage 0

### 6.1 The 45 features that run for every player

Doc 71 lists them (`docs/design/71_two_trees.md`, section 2) `[mine, from its surveys T1 to T6]`.

| | Features | What the plan does |
|---|---|---|
| **Forerunners of a commitment** | c100, c201 (binding); c102, c169, c179 (moves); c138, c175 (results); c121 (one id); c137, c139, c140, c177, c178, c180 (the acting character); c159, c160 (the reader) | Built on. Each is absorbed into its commitment when the kinds that use it are moved. |
| **Game content** | Hunting and the wild (c104, c105, c107, c108, c110, c111, c112); the starting gifts (c114, c118, c119, c122); gear (c133 to c136); c101, c103, c106, c109, c171, c172, c202, c207; the inert halves of c130, c131, c132, c170 | Carried through unchanged. The safety net of stage 1 records what each does before the kind it lives in is moved. |
| **Owner rulings** | c181's act effects are ruled in §11.1. Keep c202's player-initiated quest-site search and c169's gift call and possible refusal. | D28 and D32, 2026-12-09. |

That is 16 forerunners, 27 of game content and c181. The forty-fifth is c210, trial 62 itself: the method of holds
and freeing holds as built so far, and the forerunner of commitment 5. It runs in part for every player; its hold,
its check and its roll are behind a switch that ships off. It is re-homed when the rest of holds is built (stage
6).

**c201, by the owner's ruling `[owner, 2026-12-03]`.** Its list of verbs is retired as the judge of what the
player meant. What it was enforcing is kept: an act moves only the thing the player acted on, only to where the
character can reach, and a placement that fails leaves nothing shut. The list is taken out in stage 4b, in the
build that puts something in its place, and not before (9.1).

### 6.2 The 50 that are off or tools-only

All 50 leave the tree in stage 0. The review of 2026-12-01 judged sixteen approaches across the whole sandbox, on
and off (doc 64, section 6.2). Where the verdict was to build or keep, the idea is built once inside a commitment.
Which features carry which approach is my matching, except where the review names them.

| The review's verdict | The approach | What the plan does |
|---|---|---|
| 1. Build | The engine checks what was written against what the rule may change (c182) | Kept two ways: the mover's fence, which checks where a write is made, and the mover's check of meaning, which checks what the move did (4.4). The purchase-only code leaves. |
| 2. Build next | One reader given the engine's real options, bound to the same rule a button uses | Commitments 1 and 2: one list, and a button and a typed line bind to the same reference. |
| 3. Build | Each deed owned by its character | Already on (c175, c177 to c180; c176 is off). Commitment 7. |
| 4. Build the pattern | Consequences stored where later rules read them | Commitments 3 and 5: a thing and a lasting fact each have one holder and one reader. |
| 5. Build | Rich context for the narrator and an exact account of the outcome | Commitment 4: the narrator is sent the rows. |
| 6. Keep, narrowly | An exact offer with confirmation for a consequential choice | c181's preview, taken out by f1174. Ruled by the owner (11.1): no question for an ordinary act. |
| 7. Keep | Separate permission for lasting effects, judged from the change | The check made when a lasting fact is placed (stages 4 and 6). |
| 8. Keep as a record | The whole statement kept with each act | Already on (c175). |
| 9. Research branch | A trained reader | Stage 7, after the formats stop changing. Codex's trainer (c192, c193) is out, f963: it taught the trial's own answer format. `tools/lora_train.py` stays. |
| 10. Shelve | A backward planner | Leaves. |
| 11 to 15. Drop | Other readers; second opinions and vetoes; strict word-span front doors (c200, c208, c209); a reader for each domain; a narrator composer | Leave. |
| 16. Offline only | A page checker in line | Out, f963 (Stage 0, D36). |

### 6.3 Stage 0: taking the 50 out

D36 schedules these removals after B3 lands and before B5. Doc 71 counts 37 disabled features and 13 tools/test-only features. D28 keeps all 45 wholly or partly active features. The working plan locates current modules and tests and distinguishes the separate D30 decisions for f894–f897. [Stage 0 plan](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_b3_fixes/STAGE0_PLAN.md)

```
for each switch S, the largest group first:
    reads = every line that reads S: by its name, and by any small function that wraps it
    only  = the modules that nothing imports except code behind S
            # found by walking the import graph, as the survey S02 did (doc 70's folder)
    tests = the test files that set S on, or that import a module in `only`
            # a test that sets S off only to test what stays (road_rescue_c210_test sets 23 such switches off and
            # unsets two more) keeps its cases: only S's name in its list goes
    preserve ordinary, mixed and negative-control assertions, and retained tools' dependencies
    remove the exclusive modules and only those tests whose behavior is wholly retired
    at each line in `reads`: delete the branch taken when S is on; keep the other
    delete S from config.py or from data/rules, and its line in engine/data_check.py
    then: the suite passes, and the kept recordings replay with no row and no line changed
          # the feature could not be reached, so nothing may change. A difference is a finding:
          # the feature was not as unreachable as it looked. c198 is the known case (doc 71, section 3).
```

**The order `[counted: S02]`:** the contract pilot (out, f962), the tools and tests nothing in the game calls (first part out,
f963), purchase authority, investigation, lodging, declarations,
support, journeys, deed first, compound routing, then the smaller ones. With them go the eight blocks of trial
branches in front of `prepare_step` and about twenty in front of the handler `[read]`. Finished with f1175 (2026-12-30), which took the settings the others left in `data/`.

**What stays from them.**

- `storage/material_writes.py` (c182) is used by trial 62's check of what was written at a road stop where someone
  needs help. That check runs for every player, on travel, waiting and the turn's tail. It stays until holds are
  built.
- `objects.displace` (`engine/objects.py`) was written for a switched-off feature (c151), but `objects.take` and
  `objects.drop` call it in play today, and stage 4a's mover calls it (8.5). It stays.
- The trial path's mark on an intent, `_material_object`, is read by `on_drop` (4.6) and `on_pick_up` (8.7) as
  rehearsed before cleanup. Remove the producer and its conditional consumers together. B5 and 4a take the resulting tree.
  Done by f983 (2026-12-25).

The former tree-joining task is complete. `storage/migrations.py` already assigns v21 to c138 input outcomes and v22 to f867's posting title. Preserve both. Early development permits fresh campaigns across builds.

---

## 7. The order of work `[mine; reordered at the owner's word, 2026-12-03]`

| Stage | What | Where it is specified | Ready to build |
|---|---|---|---|
| **0. The tree** | Remove 37 switched-off and 13 tools/test-only features while retaining the live halves of the other 45 | 6.3 and the linked Stage 0 plan | Finished with f1175 (2026-12-30). |
| **1. The safety net** | A re-stamp that says what changed and refuses what was not named. A recording of what each kind does today on each of its branches | Not specified beyond this line | **No:** it needs a design of its own |
| **2. The commitments, built once** | Builds B1 to B4, the tool B6 and the fences | 4.2 to 4.5, 5.1, 5.2 | Yes, once the decisions each build names in 0.2 are ruled |
| **3. The first kind moved** | `drop` and `discard` (B5) | 4.6 | Approved after B4 lands. Stage 0 and c272 with its two receipt follow-ups must also be ready (§4.6). B6 is independent. |
| **4a. The first unfamiliar action, with the ruling supplied** | Positions, two sides, part states, ordinary pickup and the placing. A typed command cannot reach the placing. | Section 8 and the December 9 amendment | B1–B5 landed, §8.7 gates met, and named start approval (D1). D15, D17–D24, D42–D44 and D46 were ruled December 9. D16 intentionally remains open. |
| **4b. The same, for an ordinary player** | The typed line, the real model, the ruling let through to the placing | Section 9 | **No.** The engine's checks are designed and run; the safeguard of intent is not designed, and it needs a window on the card |
| **5. The other kinds moved** | `store` and `retrieve` (5.3), then the rest, a few at a time | 5.3 for the first two | With a touch list made first for each kind |
| **6. Holds, the rest** | Placing and ending a lasting fact that no rule owns; trial 62 (c210) re-homed onto the same records | Not designed | **No** |
| **7. The one reader** | The reader given codes from `reach`, measured in a bench outside the game first | Not designed | **No** |
| **8. Asking the world as one mechanism; the party's round** | | Not designed | **No** |

**`pick_up` is moved in stage 4a and nowhere else.** It is the ordinary action that takes away what a placing
keeps, so stage 4a cannot be shown without it (8.7). `discard` is handled with `drop` in stage 3 (4.6).

D36 places Stage 0 between the B3 landing and the start of B5. B4 may proceed after B3. Stage 1 was absent from the early rehearsals and is wanted before the bulk of stage 5. Those rehearsals do not override D36.

**The size of stages 3 and 5 `[counted: KINDS]`.** The 41 handlers' own bodies are 1,999 lines. `talk` is 363 of
them and `wait` 180; 33 of the 41 are under 60 lines. The bodies hold 22 finder calls, 37 notes, 68 refusals, 32
saves and 88 uses of `self.player`. These are floors: a handler does more through the helpers it calls. About 110
test files call a handler directly.

**The order inside stage 5.** The kinds that handle things first, because two commitments pay off there and the
bodies are small: store, retrieve, show, use, equip, sell, give, then buy, craft, forage and commission. `talk`
last, as a design of its own.

**Where a model is involved.** The removal checks and the engine mechanics through 4a run with the stand-in and supplied readings. D30 uses the existing study and keep criteria for each recent fix. The separate c271 source-clause study needs an owner-approved model window. Building 4b needs a real reader and ruling for a typed placing.

**Why one unfamiliar action comes before the other kinds `[owner: "yes reorder it", 2026-12-03]`.** In the earlier
order, lasting facts came after every kind had been moved. Three facts made the case for moving one forward
`[read]`. The earlier design's record of a lasting effect had no field for what sustains it, so a later move of
the thing could not end the effect. Today's game already keeps "this way is shut" on a part of a place
(`data/rules/features.yaml`: `barred`, `blocked`), with no link to a supporting thing either. And under the
earlier order, the first time an ordinary item action met a lasting fact came after about forty kinds had been
moved onto the mover's interface: a fault in that boundary would have been found last.

**What stage 4 does not promise.** People off the page obeying the fact. A person's place is where a running
situation has put them, or else worked out from the clock and their routine (`routines.where_now`); they do not
walk through the ways between.

**D37, owner, 2026-12-09.** After stage 4, take one native action that changes several
things at once through the same shared pieces: a contract's hand-in, which moves goods, pays, ends the contract
and may then draw a reply. It tests what the item slice cannot: that a shared mover does not decide whether the
whole deed stood.

---

## 8. Stage 4a: the first unfamiliar action, with the ruling supplied

**What 4a is.** An act that fits no kind of action leaves a lasting fact. A native rule reads that fact for a
character who did not see it made. An ordinary item action then takes away what sustains it, and the fact ends in
that same operation. 4a builds the engine's half of that and proves it with a correct ruling supplied by a test.
It does not read what a player meant. That is 4b (section 9).

**The release boundary `[owner, 2026-12-03]`.** The new placing is held back from live play until the safeguard
of intent is ready. So in 4a no typed line can reach it.

**How 4a keeps that boundary (D24, owner, 2026-12-09).** Two rules.

1. **Nothing in play calls the placing.** The engine's entry is one function, `placing.place` (8.8). In 4a only
   tests call it. A test asserts that no file of the game's own folders does (8.13).
2. **No contract, grammar or instruction of any request to a model changes in 4a.** The supplied ruling is given in
   the engine's own form, a `Placing` record (8.8): this thing, at this part, keeping this state or none. The
   model's contract gains the field that lets a ruling say the same thing only in 4b (9.1). What 4a does change
   for a model is one fact in the lists of what lies in the place (where each thing lies), and, through that fact
   and through the moved pick-up, when a model is asked (8.12: rows P7, P10, P11 and P12).

So an improvised act in play does in 4a what it does today `[run: s4a_1, part 2]`: the slide line, ruled
by the stand-in as "the doors barred", bars the doors plainly and for good, the staff stays worn, and the cellar
can still be walked to. That is today's fault, left standing until 4b replaces it.

**What 4a does change in play** is listed in 8.12: what picking a thing up shows, and lists that now say where
a loose thing lies.

**Status and evidence.** A design, played before it was written here. Two scratch builds were made on top of the
scratch build of B1 to B5:

- **Stage 4 whole,** with the act's own path let through to the placing and the stand-in giving each ruling: the
  scripts `s4_1` (a walk-through, W1 to W9), `s4_2` (edge cases E1 to E20), `s4_3` (a second way in, S1 to S3) and
  `s4_4` (cases A to D). The project's suite on it: 925 of 948 test files pass; the 18 that fail on the build of B1
  to B5 fail here too, and five more fail because the act's request to the model changed `[suite]`.
- **Stage 4a alone,** as this section specifies it: the scripts `s4a_1` (parts 1 to 13), `s4a_2` (the cellar of
  8.15, ten cases) and `s4a_3` (a part named beside the cellar, 8.3), and the project's suite (8.13).

The scripts, their output and the code as it ran are in `73_first_unfamiliar_action/RUN.md` and `RUN_CODE.md`.
The owner settled D15, D17–D24, D42–D44 and D46 on December 9. D16 stays open by choice. Named approval to start 4a and the §8.7 prerequisites still apply. The December 9 amendment takes precedence over older rehearsal text in §§8–9 and Appendix A where it differs. In particular, a player has to name the alternate route at a bar (D17 and D42). Keeper suitability is judged without a list of item names (D46). The physical checks remain. The separate question of rolling a placing is for 4b. Apply the numbered amendment after B3 and before building 4a. Its scratch results use supplied rulings. [Current amendment and rehearsal record](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_doc72_4a_amendment/AMENDMENT.md)

### 8.1 The case `[owner, 2026-12-03]`

The owner's words:

> the case should be "I slide my quarterstaff through the two handles to keep the doors shut." The staff leaves
> my hand. After a save and reload, another character encounters the obstruction. Someone who can reach the staff
> can pull it free. That removes the obstruction in the same action, and any independent lock still holds.
>
> "I lean my quarterstaff beside the doors." The staff leaves my hand and rests there. The doors still open.

And on a doorway with a second way in:

> The outside player should be able to approach the barred face, discover that crossing fails, walk around by the
> other entrance, and then pull the staff from the inside. Their ability to walk around must not let them take
> the staff while they are still standing outside.

Read as what 4a must show:

1. The staff leaves the character and is at the doors: the same thing, with a position there.
2. The doors are shut by it, and still are after a save and a load.
3. Another character meets the shut doors and is told why, in what their side can know.
4. Whoever is with the staff can take it, and the doors stop being shut by it in that same action.
5. Anything else that shuts the doors is untouched by that.
6. The lean puts the staff at the doors and shuts nothing.
7. Doors have two sides `[owner: "Yes, two sides"]`, and a way round grants nothing until the character stands
   inside.

**Facts of today's game that shape the design `[read; measured in 72_engine_plan/ACTS_TODAY.md]`.**

- A quarterstaff is gear (`data/world/items.yaml`), so in play it is worn or in the pack. Gear set down is an
  entry in its place's ground list (`engine/inventory.py`, `leave_on_ground`): the item and the minute, no
  position, gone after three days. A loose thing (`engine/objects.py`) is a record of its own, in the hand or
  lying, with a `data["part"]` that seven writers set and nothing clears. No act can name gear today.
- Taking gear off a slot puts it in the pack (`engine/equipment.py`, `unequip`). And whatever is credited to a
  pack through `inventory.add` as a new stack gets a new id (`engine/inventory.py`): every piece of gear does,
  and that is how today's pick-up credits it.
- A part's states are `data["now"]`, written by `features.change` alone. A part also has a field `holds`, a word
  for what it holds (a cache, a lair), rolled when the part is made. That name is taken.
- Parts know what they link to and how deep they lie (`data["links"]`, `features.depth`). A walk asks only whether
  the part walked to is open (`scenes/part_actions.py`, `walk_to_part`). A pick-up takes anything in the place.
- Barred doors do not stop a walk to the cellar behind them `[run]`. No door has a lock: `PlaceState.locks` guard
  hidden things.

### 8.2 Records and data

The December 9 amendment 4a-3 removes the keeper lists from the data below. Its 4a-4 supplies the approved move and fade lines.

```
Position        where a thing set down is, inside its place. Four keys, written on a loose thing's `data` and on a
                ground entry (a dict of the place's `ground` list) alike.
    part        the part's ref, or "" for the open place
    face        "near" or "far": which side of the part it lies on. "" when part is ""
    placed      a number from the save's own counter (store.next_object_incarnation()), new at every placing
    holds_until absent: it keeps nothing. 0: it keeps a state with no end. A minute: it keeps a state until then

Cause           one cause that keeps a part in a state, with what sustains it. A dict.
                Kept on the part in data["sustained"], a list. Never in data["holds"], which is taken.
    id          "cause:<the part's ref>:<n>", n counted on the part in data["causes_made"]
    holder      the part's ref
    state       a state of data/rules/features.yaml `becomes` that is marked `held`      # barred and lit, at first
    by          [store, place, id] of the thing: store is "ground" (gear, goods) or "lying" (a loose thing)
    placed      the `placed` of the very placing it was attached to
    face        the side that placing is on
    what        the thing's name, for the telling
    lasts       "while_supported"
    until       0, or the minute the state's own hours end: now + 60 * the state's `hours` in features.yaml
    text        the ruling's few words for it. Kept; nothing reads it yet
    perceptible "present". Kept; nothing reads it yet
    source      {"kind": "act", "operation": the operation's id, "actor": the character's id}

features.causes(part) = list(part.data.get("sustained") or [])
```

A kept state is never also written into `data["now"]`. One cause is one record.

**A cause is made only by `placing.place` with `keeps` set** (8.8). A state that merely follows from an earlier
move is a plain state in `data["now"]`, and no thing keeps it (9.3, the crate and the lamp).

**The data files.**

```
# data/rules/features.yaml: two states gain `held`, and one block of lines is added
becomes:
  lit:    {hours: 8, shows: "lit",    undoes: [dark], held: optional, kept_by: light}
  barred: {hours: 0, shows: "barred", shuts: true, undoes: [], held: optional, kept_by: brace}
# `kept_by`: a list of the block `keepers`. `place` and 4b's `check` refuse a thing none of whose own words is on it
# (8.8); `sustain` does not check it, so a test may call `sustain` itself
keepers:                                # (D46) read by can_keep alone: no tag of objects.yaml, which the act reads
  light: [torch, lantern, candle, brazier, lamp]
  brace: [staff, quarterstaff, runestaff, pole, spear, pike, halberd, glaive, plank, beam, bar, rod, oar, broom,
          crowbar, branch, log, post, stave, club, cudgel]                # long and rigid: what can keep a way barred
# `held: optional`: a thing set down may keep a part in that state. `held: required` is not used in 4a (D25).
held:                                   # {part} the part's name; {shows} the state as told; {what} the thing
  made:    "{shows}: {part}. {what} keeps it so."
  freed:   "No longer {shows}: {part}."
  still:   "{what} is free. Still {shows}: {part}."
  again:   "{shows} again: {part}."
  way:     "The way through {part} is {shows}. {what} keeps it so."
  way_far: "The way through {part} is {shows} from the other side."
  sensed:  "{what} is sensed, not seen: they do not know just where it lies or what it touches, and cannot reach it from where they stand."      # 8.15

# data/rules/moves.yaml: three rows are added, and a second line, `line_at`, for a thing put at a part
moves:
  - {from: hand,   to: lying,  line: "Left here: {what}.", line_at: "Left at {part}: {what}."}
  - {from: pack,   to: ground, line: "Left here: {what}. Items left behind vanish after {days} days.",
                               line_at: "Left at {part}: {what}."}
  - {from: worn,   to: ground, line: "Left here: {what}. Items left behind vanish after {days} days.",
                               line_at: "Left at {part}: {what}."}                                       # new pair
  - {from: ground, to: ground, line: "Now lying apart: {what}.", line_at: "Now at {part}: {what}."}       # new pair
  - {from: lying,  to: lying,  line: "Now lying apart: {what}.", line_at: "Now at {part}: {what}."}       # new pair
  - {from: lying,  to: hand,   line: "Now in hand: {what}."}
  - {from: lying,  to: pack,   line: ""}
  - {from: ground, to: pack,   line: "Now in the pack: {what}."}

# engine/holding.py, in step with it
PAIRS = { ("hand","lying"): ("what","part"),  ("pack","ground"): ("what","days","part"),
          ("worn","ground"): ("what","days","part"),  ("ground","ground"): ("what","part"),
          ("lying","lying"): ("what","part"),  ("lying","hand"): ("what",),  ("lying","pack"): none,
          ("ground","pack"): ("what",) }
problems(): a row's `line` and `line_at` are checked as one string, the two joined end to end, by the checks 4.4
            gives for `line`: so each may name only the facts its pair passes
line_of(rule, at=false, **facts) = (rule.line_at if at and the row has one, else rule.line).format(**facts), or ""
```

**The startup check `[not run]`.** `features.problems` (today: `engine/features.py:591`, the startup check of this
file) gains four faults: a state's `held` that is neither "optional" nor "required"; a block `held` whose keys
are not exactly the seven above (`made`, `freed`, `still`, `again`, `way`, `way_far`, and `sensed` of 8.15); a held
state's `kept_by` that names no list of `keepers`; and a
line of that block that names anything but `{part}`, `{shows}` and `{what}`,
or uses a format spec, or holds a dash. The rehearsal added no such check.

**How this differs from trial 62's hold.** There a hold is freed by an attempt that is judged, rolled and checked
(`engine/road_rescue.py`). Here nothing is judged when a cause ends: the thing is taken and it is over. The record
has one shape for both, and `lasts` says which kind it is; stage 6 brings trial 62's holds onto it.

### 8.3 Two sides: where a walk goes, and what a character is with

The original route rehearsal follows. Amendment 4a-1 supplies the D17 rule for a barred shortest route, including the case with an equally short open route.

A part's **far side** is the parts it links to that lie deeper. Its **inside** is those parts and every part
reached from them by links in any direction, through parts that all lie deeper than the part itself. So a part named into being
beside the cellar, at the cellar's own depth, is inside the doors as the cellar is `[run: s4a_3]`.
A character with no spot stands in **the open place**. In play that happens only in a place that has no
parts: where a place has parts, arrival puts a character at its entry part, and only a walk or the Chalk Door
gift moves them on (8.14).
So in a place with parts the open place is where things with no recorded part lie, and it is outside every way a
thing keeps shut. The rows below for a character standing in the open place come from tests that emptied the spot
by hand; they show what the rule gives, not a place a player stands.

```
# engine/features.py  (NEW)
HUB = ""                                      # the open place

_graph(store, place) -> (parts, edges)
    parts = { e.ref: e for e in features.here(store, place) }          # today: the parts of a place
    edges = { HUB: {} };  for each part e: its links that are parts of this place, both ways
    for each part e: if depth(e) == 0, or e.data["entry"], or e has no edge at all:
        the open place and e are joined                                # the open place leads to it

beyond(parts, e)   = [ l for l in e.data["links"] if l in parts and depth(parts[l]) > depth(e) ]
inside(parts, e)   = start from beyond(parts, e); from each part reached, follow every link of it, in any
                     direction, that leads to a part in `parts` deeper than e, and go on from there (a set). A
                     link to a part not in `parts` (one that is gone) is not followed; a part at e's depth or
                     above is never stepped on. So a part named at the cellar's own depth beside it is inside
                     the doors too [run: s4a_3]
standing_face(store, e, spot) = "far" if spot is in inside(parts, e) else "near"     # the face a thing is put on;
                                                                                     # parts from _graph(store, e.place)

route(store, place, minute, start, goal) -> (ok, where stopped, ("way", part) or none)            # WALKING
    # `where stopped` is a part's ref, or HUB. The `part` of ("way", part) is the record of the part whose way
    # is shut, as blocked_line (8.9) reads it
    start = start if it is a part of this place, else HUB
    if goal is neither a part of this place nor HUB: return (false, start, none)
    if start == goal: return (true, none, none)
    shut = the parts with causes for which way_shut (8.4) is not empty
    if shut is empty: return (true, none, none)                    # nothing kept shut: today's walk
    a step between a and b is stopped by part x when x is a or b, x is in shut, and the other is in beyond(x)
    a part may be stepped through only when it is known: its state is not "unseen" (the start, the goal and HUB
        always may)                                                # the same rule as way_out's (8.15)
    dist = how many steps each part is from start, over the edges and the known parts (breadth first,
           neighbours taken in the sorted order of their ref strings)
    if goal has no dist: count dist again over every part, unseen ones too, as before this stage
        if goal still has no dist: return (true, none, none)       # the links give no way at all: as today
    if the same search, taking no stopped step, reaches goal in dist[goal] steps: return (true, none, none)
    back = the same distances, counted from goal
    walk the first shortest way: from start, each step to the neighbour b, in sorted order, with
        dist[b] == dist[a] + 1 and dist[b] + back[b] == dist[goal]. At its first stopped step, a the part the
        walker is at before it and x the part that stops it: return (false, a, ("way", x))
    # A longer way round is never taken by itself: a character who is stopped chooses another way.
    # Three searches of the place's parts, and no list of every shortest way: the first shortest way is the one
    # the list gave first, so where a walk stops is unchanged [run: s4_1 to s4_4, s4a_1 to s4a_3, unchanged]

with_it(store, place, minute, spot, part, face) -> bool                                  # SEEING AND TAKING
    # Is a character standing at `spot` where a thing lying at this face of this part can be seen and taken?
    # `part` is "" for a thing lying in the open place. No walking is counted.
    # "A part of this place" here and in _graph is one that features.here lists: a part in state "gone" is none.
    s = spot if it is a part of this place, else HUB
    if part and part is not a part of this place: part = "";  face = ""    # the part it lay at is gone, or it is
                                                                           # of another place: it lies in the open place
    for every part D of the place with causes for which way_shut is not empty:
        me = s is in inside(D)
        it = (face == "far") if part == D.ref else (part is in inside(D))
        if me != it: return false                # the shut way has them on opposite sides
    return true

# engine/holding.py  (NEW)
gets_to(ws, actor_id, part, face) = with_it(ws.store, me.location, ws.minutes, me.spot or "", part, face)
                                    # me = ws.player_of(actor_id)
in_view(ws, actor_id, ref) = position(...) of ref is not none, and gets_to(its part, its face)
                             # a Ref of any store but "ground" and "lying" has no position, so it is never "in view":
                             # the question is asked only of things set down
```

**Walking.** A walk is stopped only by a way that a thing keeps shut. The walker is told why in the words their
side can know (8.9). If the part they are stopped at is not where they already stand, and that part is open in
itself, they come up to it and a step's minutes pass (`features.yaml`, `budget.step_minutes`) `[proposed; D18]`.
If that part is also shut in itself (doors a staff bars that are blocked by crates as well), they stay where they
are and no time passes: a walk never ends at a part that a walk to it would be refused at `[run: s4a_1, part
11]`. Coming up to a part is an arrival like any other: `reach_part` runs as it does today, with its `moved` row
and whatever arriving at that part sets off.
The text of the part's sign, which `reach_part` returns, is not shown, and no passage is asked for. Then the
refusal follows as today's does: the note, the row `closed` (theirs, `of` the walker; its `ref` is the part they
were walking to, as today), and the line halted. A talk under way is not ended, as a refused walk does not end it
today. So the page shows the refusal, and before it only what arriving at that part itself prints today (a hazard
met on a first arrival is checked as on any arrival: it prints its own line, and hurts the walker if the check
fails). A later passage learns where
the walker stands from the list of parts, which marks the part "where the player stands"; the turn's rows are gone
by then `[run: s4a_1, part 1: the rows are moved, then closed]`.

```
walk_to_part(self, e)                                          # scenes/part_actions.py, edited
    ok, why = features.open_now(e, self.minutes)               # today, unchanged: is the part walked to open in itself
    if ok:
        me = self.player_of(self.acting)
        ok, stopped, blocker = features.route(self.store, me.location, self.minutes, me.spot or "", e.ref)
        if not ok and blocker is not none:
            at = the part `stopped`, when it is a part
            if at is not none and at.ref != me.spot and features.open_now(at, self.minutes) is ok:
                self.advance(features.F["budget"]["step_minutes"]);  self.reach_part(at)
                # never up to a part that is shut in itself: then the walker stays where they are
            why = features.blocked_line(self, self.acting, blocker)        # 8.9; told from where they now stand.
                                       # Not played. Start and stop lie on one side unless the walk crosses a seam
                                       # (8.3); with every part at depth 0 joined to the open place, no shortest walk
                                       # was found that does [mine]
        else if not ok:
            why = features.F["refused"]["unknown"]             # the goal is no part of this place
    if not ok: <as today: the note `why`, the row `closed`, the line halted>; the row gains of=self.acting
    <the rest as today>
# When the part walked to is shut in itself, `route` is not asked: today's refusal stands as it is.
```

**What a bar closes.** A bar a thing keeps closes the crossing from its part to the parts beyond it (`beyond`). A
part with nothing beyond it has no crossing to close, and a placing that would keep it shut is refused (8.8)
`[run: s4a_4, F]`. On authored maps every part but the entry lies at depth 1 (`engine/features.py:363`), so a
part there that leads only to parts at its own depth has no far side, and no bar can be made on it (8.14).

**A part nobody has found** `[run: s4a_4, D]`. A walk never steps through a part whose state is "unseen", as
leaving never does (8.15). With the doors barred from outside and a chute nobody has found between the cellar and a
yard, "I go to the yard" from the cellar is refused at the doors ("The way through the doors is barred from the
other side."), and travel is refused too; once the chute is found, the walk goes. "Unseen" is a state of the part
itself, shared by every character in the place: a chute one character found is known to all. Knowledge held by each
character is an open debt of doc 45, not built here. When the parts a character knows give no way to the goal at all,
the walk is searched over every part, as before this stage, so it is still stopped at a bar `[read; not run]`.

**A part shut in itself is left as today `[the owner left this open; D16]`.** A part that is blocked, flooded,
collapsed, or barred with nothing keeping it stops a walk to that part and nothing else: `walk_to_part` asks
`open_now` of the part walked to, and the parts behind it can still be walked to `[run: s4_2, E17]`.

**Reach `[proposed; the owner's to settle, D15]`.** The owner has not ruled on reach where nothing is shut. The
owner's words fix two points only: whoever "can reach the staff" can pull it free, and walking round must not
grant a pick-up from outside.

*The rule proposed, and specified above:* each way that a thing keeps shut splits the place into its inside and
the rest. A character sees and can take a thing when no shut way has the two of them on opposite sides. A thing at
a face of a shut way is on that face's side. Where nothing is shut that is the whole place, as today.

*Why I recommend it.* It keeps today's promise that anything in the place can be picked up, so 4a takes nothing
away from a player where no way is shut. It needs no path, so a way round can never grant reach. And it is one
sentence a player can be told.

*The other rule,* which an earlier rehearsal ran: a thing at a doorway can be seen and taken only from the
doorway's own two sides (the part it is at and what leads to it; and the parts just beyond it, one step in). It
refuses a pick-up from the corridor even with every door open. **It is not specified in this document.** If the
owner chooses it, its rule is written out and run again before 4a is built; the form that ran is in this
repository's history (commit `62c3b0e`, `73_first_unfamiliar_action/RUN_CODE.md`, `with_it`).

*How the maps below were made.* The tests registered each part with the depth given (`features.register(...,
depth_=...)`). In play, authored parts lie at depth 0 or 1 and deeper parts are grown `[read: engine/features.py]`;
the rules read `links` and `depth` and do not care which.

**The map doors, cellar, corridor: everything open, the staff leaning at the doors** `[run: s4_4, C1]`. The doors
are at depth 0; the cellar links to the doors; the corridor links to the cellar.

| Standing at | Sees the staff | Can take it | A walk to the doors, the cellar, the corridor |
|---|---|---|---|
| The open place | yes | yes | goes, goes, goes |
| The doors | yes | yes | (here), goes, goes |
| The cellar | yes | yes | goes, (here), goes |
| The corridor | yes | yes. The game's own pick-up was run from here: "Now in the pack: ash quarterstaff." | goes, goes, (here) |

Under the other rule the corridor's row reads: no, no ("Nothing of that kind is within your reach here."), and the
other three rows are the same.

**The same map with a coal chute into the cellar, and the doors barred from within** (the staff on the far face)
`[run: s4_4, C2; s4_3, S1 to S3; s4a_1, part 3]`. The chute is at depth 0; the cellar links to the doors and the
chute.

| Standing at | Sees the staff | Can take it | A walk to the doors, the chute, the cellar, the corridor |
|---|---|---|---|
| The open place | no | no | goes; goes; goes, by the chute, which is as short a way as the doors; goes |
| The doors (outside) | no | no | (here); goes; **stopped at the doors**; stopped at the doors |
| The coal chute (outside) | no | no | goes; (here); goes; goes |
| The cellar | yes | yes | **stopped in the cellar**; goes; (here); goes |
| The corridor | yes | yes | stopped in the cellar; goes; goes; (here) |

So the outside character comes up to the barred face, is refused the crossing ("The way through the doors is
barred from the other side."), cannot take the staff from the doors or from the chute ("Nothing of that kind is
within your reach here."), walks to the cellar by the chute, and takes it there ("Now in the pack: ash
quarterstaff." "No longer barred: the doors."). Being able to walk round grants nothing until they stand inside.
Under the other rule for reach the first four rows are the same, and the corridor's row would read no, no: the
corridor is two steps beyond the doors `[by that rule's definition; not run on this map]`.

**Where a second way in joins the inside, the split has a seam that no bar crosses** `[mine; traced by a blind
reader, not run]`. The step across it is walked freely, and a thing on its other side is not seen until the step
is taken. Which step is the seam follows the depths. In the map above the chute lies at depth 0, so the seam is
the step from the chute to the cellar. With a chute at depth 1 that links to the cellar and to a yard at depth
0, the chute is inside the doors and the seam is the step from the yard to the chute: a character at the chute
does not see a thing lying in the yard. It follows from the rule proposed for reach, and so from D15.

**D17, owner ruling of December 9.** In the earlier rehearsal the walker used the chute automatically. With equally short routes and one barred, the walk now stops at the barred way. The player can name the chute to use it. Amendment 4a-1 gives the route and tests.

### 8.4 The one view of a part's states

```
# engine/features.py
plain_now(e, minute)            the states written in data["now"] that still hold: {state: until}. Today's now_of,
                                renamed. No cause is read
live(store, e, minute)          [(state, until, none) for each plain state]
                                + [(c.state, c.until, c) for each cause c that has not run out (until is 0 or
                                   later than minute) and for which holding.stands(store, c, e)]
effective(store, e, minute)     live, less each plain state that a standing cause's state `undoes`    # lit masks dark
now_of(e, minute, store=none)   with no causes on the part: plain_now. Else {state: until} of effective, where an
                                until of 0 wins and otherwise the latest. A part with causes is read through the
                                store. When none is passed, the current actor's own is used
                                (actor.current().clock._store): that works inside a bound actor and raises outside
                                one, so every caller in the game passes the store (8.11)
way_shut(store, e, minute)      the standing causes of effective whose state has `shuts`: they shut the way across
                                the part, not the part itself

# engine/holding.py
position(store, kind, place, id) -> (part, face, placed) or none
    "lying":  the loose thing's record, if it lies there whole or broken (its state is one of objects.LYING: "here",
              "broken"), its place is this place and nobody owns it
    "ground": the entry of the place's ground list with that item id, read raw (no clean-up on the way)
    a missing key reads as "" (part, face) or 0 (placed)
stands(store, cause, part) = cause.by's place is part.place
                             and position(store, *cause.by) == (part.ref, cause.face, cause.placed)
                             and, for a loose thing, its state is "here": a broken thing keeps nothing

# engine/objects.py, change(store, e, to, ...): one line more, before it calls displace
    if to != "here": remove `placed` and `holds_until` from e.data      # it is no longer as it was put
```

**A broken thing is still seen and taken, and keeps nothing** `[run: s4a_1, part 8]`. A pole that keeps the doors
barred and is then broken stops keeping them at once, whether or not the code that broke it called `released`: the
way is open, though the record may still be on the doors. It lies there broken, is listed, and can be picked up as
today ("Now in hand: the boat pole."). Because `objects.change` takes the placing's number off a thing that stops
lying whole, mending it where it lies does not bring the bar back.

**The limit of that.** It holds for every change of a loose thing's state that goes through `objects.take`,
`objects.drop` or `objects.change`. That is every one that runs for every player today `[read]`. Three
switched-off trials wrote `data["part"]` by a road of their own, and are gone: the contract pilot (f962), the placement
trial (f984) and the markers (f1151). Such a writer leaves
`placed` and `holds_until` behind. The bar still ends at once, because `stands` reads the thing's state and its
part. But the thing would not age though it keeps nothing, and putting it back the same way (mending it, or
writing the same part again) would bring the bar back. Nothing in this design catches that, and the fence of 4.4
does not see it either: it names calls of the store's own functions, not a state set by `entities` or a write of
`data["part"]`. The markers' path too is removed in stage 0 before B5 (D36). Verify their writer inventory on the landed tree before 4a.

`features.obstruction` and `features.open_now` keep their meaning and their callers: they answer for the part
itself, from plain states (`obstruction` reads `plain_now`), the tide and a panel's position, and need no store.

**Whether a cause stands is worked out, not written.** It is read from where the thing really is, each time. The
moment the staff is taken, broken or gone, the doors are no longer shut by it, whoever moved it and by whatever
code. A writer that forgets to clear the record leaves a dead record; because a cause is tied to one placing by
`placed`, the dead record cannot come back to life when the same staff is put at the same doors again `[run: s4_2,
E7]`.

**What a thing keeps is not hidden or undone by a plain change.** `features.change`, the one writer of a part's
plain states, gains a guard at its start:

```
change(ws, e, becomes, ...)                    # engine/features.py, edited: after its first check, before any write
    spec = F["becomes"].get(becomes)
    if spec is not none and the part has causes:
        for each (k, until, c) of effective(ws.store, e, ws.minutes) with a cause c:
            if becomes is one of the states k undoes:                 return ""    # it would lie hidden under the
                                                                                   # kept state: "dark" under a kept "lit"
            if spec has no `shows` and k is one of the states it undoes: return "" # a word that only undoes cannot undo
                                                                                   # what a thing keeps: "opened"
                                                                                   # against a kept "barred"
    <the rest as today>
```

So doors a staff keeps barred are not opened by a ruling, and a tunnel a lantern keeps lit is not made dark by
one. With no thing there it is today's rule, untouched. Two things follow from the rule and were `[not run]`: a
real state that undoes a kept one still lands (a tunnel can collapse while a lantern lights it, and it is then
collapsed and lit); and a blockage beside a kept bar can still be cleared by itself, since "cleared" does not undo
"barred". An act whose only change is refused this way ends as today's
unsettled act does: "Your action could not be settled. Nothing was spent or moved." `[run: s4a_1, parts 2 and
10]`. Which of today's checks turns the empty result into that line was not traced; the outcome is what ran.

### 8.5 The mover gains a position

Apply positions to the count, ID and actor rules of §4.4. A partial pickup keeps the ground remainder's minute and
position. D19 concerns ground gear. A qualifying intact stackable lot already retains its ID under B3.

Section 4.4 has the mover. Stage 4a adds this to it `[run]`.

```
move(ws, actor_id, ref, to, n=1, reach_to="like", room=none, at="", face="") -> Transfer
    at      a part's ref. Only when `to` is "ground" or "lying"; otherwise raise ValueError (with the entry checks)
    face    "" for the face the character stands at
    want    = n  # the caller chooses the requested count, including for pickup and a one-unit placing
    after the second look of 4.4 (a thing not found is still nothing(want, "gone")):
        was = position(store, ref.store, here, ref.id), if ref.store is "ground" or "lying"; else none
        if was and not gets_to(ws, actor_id, was.part, was.face):      return nothing(want, "out_of_reach")
        pos = none
        if to is "ground" or "lying":
            where = at;  f = face
            if at: p = the entity `at`. It must be a part (kind "feature") of the place the character is in, in a
                   state that is neither "unseen" nor "gone"; f = face or standing_face(store, p, spot); and
                   gets_to(ws, actor_id, at, f) must hold.        Else: return nothing(want, "out_of_reach")
            else if the character's spot is a part of this place, neither "unseen" nor "gone":
                   where = that spot;  f = standing_face(store, <the spot>, spot)        # always "near"
            pos = {part: where, face: f if where else "", placed: store.next_object_incarnation()}
    ... the branch for the pair, as 4.4 or as below. A line is line_of(rule, at=bool(at), part=<the part's name>, ...):
        the words "at {part}" are used only when the caller named a part
    if pos: every credit to "ground" or "lying" has its four position keys removed and `pos` written
            (a loose thing: on its data, saved; a ground entry: on the entry, the place saved)
    if was and anything was debited and position(store, ref.store, here, ref.id) != was:    # its placement is no more
        t = replace(t, rows = t.rows + released(ws, actor_id, ref.store, here, ref.id, was.placed))   # 8.6
        # a Transfer is frozen: a new one is made. Taking part of a lot that keeps a state leaves the rest keeping it
    op.moved and the return: as 4.4
```

**A thing set down with no part named lies where the character stands.** So an ordinary `drop` by a character
standing in the cellar leaves the thing at the cellar, on their side of any barred way; a character with no spot
leaves it in the open place. The line is still today's "Left here: ...". Without this rule a torch dropped inside
a barred cellar was recorded in the open place, outside the doors; the first run of 4a had that fault. With it:
the one who dropped it is shown "torch (at the wine cellar)" and takes it back, and a character outside is
refused ("Nothing of that kind is within your reach here.") `[run: s4a_1, part 6]`. A thing set down before
stage 4a has no position and counts as lying in the open place.

**The same holds for a thing left on the ground for a character by code that is not the mover** `[run: s4a_1,
part 12]`. Two ordinary paths do that today (8.14): what a full pack leaves (`to_pack`,
`scenes/inventory_actions.py`, a purchase's too) and a find at a road stop (`scenes/road_actions.py`); a third,
`engine/purchase_writes.py`, went with f1086. Each passes a position to `leave_on_ground`:

```
# engine/holding.py  (NEW). They read only, and draw no number: a thing left this way keeps no state.
spot_pos(store, player) -> {part, face}
    if player.spot is a part of the place player.location, neither "unseen" nor "gone":
        return {part: player.spot, face: standing_face(store, <that part>, player.spot)}      # "near"
    return {part: "", face: ""}
where(ws, actor_id) = spot_pos(ws.store, ws.player_of(actor_id))

# the two callers: one argument more; to_pack also lays what did not fit under a fresh id when its own lies there
to_pack:            inv.leave_on_ground(state, leftover, self.minutes, holding.where(self, self.acting))
                    # and before it: when an entry on that ground already has leftover's id, leftover gets a fresh
                    # one (streams.new_id(10), drawn again until no entry there holds it), so its row, its returned
                    # Stowed and its pile name the same id. One id, one pile: what an
                    # item box's lot leaves, taken twice into a full pack, lay as two piles under the lot's id
                    # [run: s4a_5, R2, the mended build; the branch as it is was measured by a probe not kept here]
the road stop:      inv.leave_on_ground(state, prize, self.minutes, holding.where(self, self.acting))
```

A loot event of the world (`engine/pulse.py`) has no character, and its drop is left with no position: the open
place. A loose thing a ruling makes (`objects.make` from `engine/ruling.py`) is given the part the character
stands at and no face or placing, which reads as the near face.

The three pairs added, as rows of 4.4's table of what a pair promises:

| Pair | Today's writer it calls | What `asked` is | Why it can fall short | The id where it ends | What is saved | The line |
|---|---|---|---|---|---|---|
| worn to ground | None exists. The branch: the item at `c.equipment[ref.slot]` must have the id `ref.id` (else "gone"); it is deleted from the slot and `leave_on_ground(state, item, now, pos)` is called. One debit, never by way of the pack. Row `left`, cause "set_down" | `n`; one thing moves | "gone"; "out_of_reach"; "short" when `n` is above one | The item's own id | The place, then the character's own row | With a part: "Left at {part}: {what}." Without: "Left here: {what}. Items left behind vanish after {days} days." |
| ground to ground | None exists. The branch: `n` of the entry is put at the part (below). Row `left`, cause "put", a completed placement fact naming the actual destination | `n`, one for a placing. When `n` is less than the entry, a new lot of `n` with an id of its own is put there and the rest keeps its id, its place and its minute; else the whole entry moves and its three days start again | "gone"; "out_of_reach"; "short" when `n` is above the entry | The new lot's id, or the same id when the whole entry moves | The place | "Now at {part}: {what}." Without a part: "Now lying apart: {what}." |
| lying to lying | `objects.displace`; `touched` is set to now; the thing is saved. Row `left`, cause "put" | `n`; one thing moves | "gone"; "out_of_reach"; "short". A heavy thing may be shoved: no weight rule here `[suite: act_595]` | The thing's own ref | The thing's own record | The same two lines |

The three branches, as they ran. Each sits beside the branches of 4.4 and ends the same way (the position
written on the credit, `released`, `op.moved`):

```
if pair == ("worn", "ground"):
    item = c.equipment.get(ref.slot)
    if item is none or item.uid != ref.id: return nothing(n, "gone")
    delete c.equipment[ref.slot]
    state = store.load_place(here);  inventory.leave_on_ground(state, item, now, pos)
    store.save_place(state);  save(ws, actor_id)
    operation.transfer(actor_id, "out", inventory.label(item))
    row = result("left", {"what": inventory.label(item)}, of=actor_id, cause="set_down", item=item.uid, count=1,
                 line=<the pair's line>, say="The player set down " + inventory.label(item) + ".", carry=True)
    t = Transfer(n, 1, [Debit(actor_id, "worn", "", item.uid, 1)], [Credit("", "ground", here, item.uid, 1)],
                 [item], "" if n == 1 else "short", [row])

if pair == ("ground", "ground"):
    state = store.load_place(here);  g = the raw entry of state.ground whose item has the id ref.id
    if g is none: return nothing(n, "gone")
    q = g's quantity;  k = min(n, q)
    if k < q:                                   # n of a pile: a new lot; the rest keeps its id, its place and its age
        g's quantity = q - k
        piece = held.thing with quantity k and a new id (streams.new_id(10), one no entry here holds)
        append {item: piece, minute: now, and the keys of pos} to state.ground
    else:
        take the four position keys off g;  write pos on g;  g["minute"] = now;  piece = held.thing
    store.save_place(state)
    what = inventory.label(piece)
    row = result("left", {"what": what}, of=actor_id, cause="put", item=piece.uid, count=k, line=<the pair's line>,
                 say=<completed placement of what at the actual part, or here>, carry=True)
    t = Transfer(n, k, [Debit("", "ground", here, ref.id, k)], [Credit("", "ground", here, piece.uid, k)],
                 [piece], "" if k == n else "short", [row])    # no operation.transfer: nothing changed holder

if pair == ("lying", "lying"):
    objects.displace(store, held.thing);  held.thing.data["touched"] = now;  store.save_entity(held.thing)
    row = result("left", {"what": ref.name}, of=actor_id, cause="put", ref=ref.id, line=<the pair's line>,
                 say=<completed placement of ref.name at the actual part, or here>, carry=True)
    t = Transfer(n, 1, [Debit("", "lying", here, ref.id, 1)], [Credit("", "lying", here, ref.id, 1)],
                 [held.thing], "" if n == 1 else "short", [row])              # no operation.transfer
```

`Transfer.why` (4.1) gains one value with this stage: "out_of_reach". A position is written on every thing set
down, in the open place too, and each one draws a number from `store.next_object_incarnation()`, which needs the
open operation that every handler already runs in. `was` and `pos`
are read here by name for clearness; `position` returns a plain tuple (part, face, placed) or none. `held.thing` in
these branches is the record of the mover's own second look, not the caller's `Ref.thing`; and `Transfer.things`
holds that record as it was read, before the position was written on it.

**A placing moves one thing** `[run: s4a_4, B]`. One torch of a pile of five on the ground, hung to light a dark
tunnel, lies there as a lot of its own ("Now at the old tunnel: torch."); the other four keep their id, their place
and their minute (printed). Taking that one torch darkens the tunnel again. A debit that leaves a placement as it was (part of a
lot that keeps a state) frees nothing; a placing puts one unit, so 4a never meets that case `[not run]`.

Two existing pairs gain the line "Left at {part}: {what}." when a part is named: pack to ground, and hand to lying.
`leave_on_ground(state, item, now, pos=none)` gains the position and writes its keys on the entry.

**Two changes to pairs of 4.4.**

- **Ground to pack under D19.** The proposed 4a change lets a whole piece of gear retain its free ground ID
  when one unit fits a new slot. Use c270's allocation and collision checks for the credit. §4.4 supplies
  the actual-source debit, original minute on any remainder, credited IDs, counts and shown receipt.
- **The note for what did not fit** reads "No room in your pack, so you leave {what} where it lies." in place of
  "... on the ground here.", since a thing may now lie at a part `[proposed; D21]`.

`objects.take` clears a position: it sets `data["part"]` to "" and removes `face`, `placed` and `holds_until`.
This also mends a fault of today's, where a thing picked up kept pointing at the part it had lain at.
`objects.drop` writes an empty position the same way, and the mover writes the real one after.

**What the rows say.** A shown set-down carries the completed action for the acting character. A placement
fact names what the actor placed and where they placed it. Its `say` can still be true after the thing moves again.
Pass `carry=True` with the shown receipt. Each item row records `item` and `count`, each loose object records `ref`,
and each `left` row records `of` and `cause` as in §4.4.

### 8.6 Ending, age and the cap

```
# engine/holding.py  (NEW)
released(ws, actor_id, store, place, id, placed) -> rows
    for each part of the place with causes whose `by` is [store, place, id] and whose `placed` is this one:
        take those causes off the part, and every other cause on it that no longer stands or has run out; save it
        after = features.now_of(part, now, ws.store)
        for each cause c taken off that had not run out by itself (until is 0 or later than now):
            if c.state is in after:                          # another cause, or a plain state, still keeps it
                line = "{What} is free. Still {shows}: {part}."
            else:
                line = "No longer {shows}: {part}."
                for each state u that c.state undoes, that is in after and has a word to show:
                    line += " {Shows of u} again: {part}."
                if c.state shuts:
                    if another standing cause shuts the way: line += " {What} is free. Still {its shows}: {part}."
                    else if the part is shut in itself (open_now is false): line += " " + open_now's own reason
            result("changed", {what: c.what, state: c.state}, of=actor_id, ref=part.ref, name=part.name,
                   to="freed", line=line, say=line)
```

These lines are lines of the block `held` in `features.yaml` (8.2), filled as 8.8 says; `{What}` is always the
thing that was freed. It is called by the mover when a debit ends the placement a cause is tied to (8.5): its rows
join the transfer's rows. It is also called at the three places where the act's existing code changes a loose thing
(`engine/act.py`: two in `apply`, and one in `fail`):

- where a ruling's change breaks, hides or destroys a thing (its call of `objects.change(..., "an act", ...)`);
- where a thing the act used gives way (`objects.change(..., "broken", ..., "gave way")`, in `fail`, near line
  1292);
- where a ruling's change moves a thing lying here to a part, which today's code does by writing `data["part"]`
  itself. That branch stays as it is in 4a, with two lines more: it also takes `face`, `placed` and `holds_until`
  off the thing, since it is no longer as it was put.

At each: read the thing's position before the change, and call `released` after, only when it had one (a thing
not lying in this place has none, and keeps nothing). The act does nothing with the rows
it returns in 4a: each row was written and its line shown by `result`. Its `say` is in the turn's record, which a
narrator's request draws on (`ledger.told()`); the act's own event text does not carry it in 4a. The line is a
receipt, so it stands where 4.3 puts a receipt, ahead of the act's passage; the act's
own note keeps today's place after it. As played: "No longer barred: the doors." then today's note "the boat pole
is at the rain barrel now." `[run: s4a_1, part 9]`. It runs inside the operation
that moved the thing: a rollback takes the removal and the rows with it `[run: s4_2, E12]`. The part's state is
right without this call (8.4); the call clears the record and tells what changed.

**More than one thing may keep a part in one state.** Each adds a cause of its own and none is evicted; each ends
with its own thing (moved, broken, hidden or gone) or by its own hours (8.13, E6). How many there are follows what
players put there, as with any lasting fact; records that no longer stand are dropped (8.8).

**Four things `released` does not do, as run.** A cause whose hours have run out stops counting at that minute, and
nobody is told, as nobody is told today when a plain "lit" runs out; its record stays on the part until `sustain` or
`released` next writes that part: both drop every record that no longer stands or has run out (8.6, 8.8). A second
thing put to keep a state the part already has is told like the first ("Barred: the doors. The boat pole keeps it
so."). On a pick-up the freed line reaches the narrator twice, in the handler's event and as the row's `say`. And a
placing moves one thing: of a stack, one unit (8.5).

**Age and the cap `[proposed; D20]`.** `holds_until` on the position is the one fact that says a thing is keeping
a state. `sustain` (8.8) writes it.

```
objects.keeps(data, now) = data has holds_until, and it is 0 or later than now          # engine/objects.py, NEW
objects._faded(e, now):  false while keeps(e.data, now). When holds_until is a minute that has passed, the thirty
                         days count from the later of `touched` and that minute
objects.trim(...):       its rows leave out every thing for which keeps(...) holds, so the cap neither counts it
                         nor takes it
inventory.ground_items:  an entry stays while keeps(entry, now); otherwise its days count from the later of its
                         `minute` and a passed holds_until
```

While it keeps a state a thing does not age, is not counted by the cap for loose things and is not taken by it,
and it is seen and can be taken like anything else. When the state has run out by its own hours, the thing ages
from that minute. Ageing and the cap read this one fact, which `sustain` writes and which `take`, `drop`,
`change`, the mover and the act's own move clear. Being seen and being taken read where the thing is (8.4). The
two agree as long as a thing is moved and changed only through those functions (the limit named in 8.4) `[run:
s4_2, E10]`. A staff that is only leaned at the doors keeps nothing and is gone after three days, as any gear left
on the ground. One part of this is `[not run]`: a thing ageing from the minute its state ran out. The bar has no
end, and the lantern's run stops at nine hours with the lantern still lying.

### 8.7 `pick_up` is moved onto the mover here

#### Conditions before stage 4a starts

- B1 through B5 have landed. Use the December 9 amendment to §8 for D17, D42 and D46 and the other recorded
  rulings, including D24's supplied-ruling boundary. See the introduction to §8. Its scratch trials demonstrate
  engine behavior with a supplied ruling. A typed placement from an ordinary player belongs to 4b.
- **S3, ground identity** (met by f1177: a second pile with an ID already there gets one of its own, `inventory.ground_items`). The reviewed `holding._into_pack` raises on two piles with the selected ID. The reviewed
  ordinary drop could create them. Test two ordinary one-unit drops from one stack and two full-pack withdrawals
  from the item box, then reopen before pickup. Either every surviving producer allocates unique IDs, or a
  duplicate selection yields a clean gone/ambiguous result with no debit, credit or claimed pickup. Test the latter
  outcome if that is the chosen repair. Test a unique selected pile beside unrelated stock as a control.
- **S4, room for zero** (met by f1177, `pick_up_moved_1177_test`; a pick-up that got nothing is also never kept as done). Verify incoming ground and loose-good moves with no free pack space. The source remains,
  the pack has no increment and the acting character records `operation.transfer(who, "left", ...)` as in
  `to_pack`. An empty pack credit cannot authorize narration that the player pocketed the thing. Test the fact
  sent to the narrator and the check that rejects a contradictory draft, alongside a positive pickup. Check the
  ordinary caller's note separately from the rejected draft.
- **D44 and both loose-object routes.** `take_object`'s private refusal for a physical item went out with the trial
  that made such things (f984; the owner approved it 2026-12-25): one left in an old trial save is an ordinary thing
  (`placement_save_984_test`), so neither `lying → hand` nor `lying → pack` needs a protection for it. For ordinary loose
  items at different parts, ask on a genuine tie and never take a keeper by chance. Pin the spare and brace in
  both listing orders and an explicit, reachable brace.
- Verify the reader's count against a working preceding-transfer binder before enabling ordinary pickup. The
  c271 measurement brief calls for a supplied-reading rehearsal and a separate agreed live window. The 4a caller
  owns a combined receipt and the per-ID limits for several credits. The box's exact two-way transfer remains
  with stage 5 and deal-card custody with doc 76. [B3 review and reproductions](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_b3_claude_review/CLAUDE-REVIEW.md)

#### The rule for "it"

Stage 4a extends B4's binder with D10. A reference such as “it” or “them” in the step's own clause can recover
what that same character's immediately preceding committed action in this input actually credited. Demand the
same place, live identity, the kind's permitted stores and present reach. A named lantern that is absent never
takes a recently moved torch. An intervening look, different actor, different place, new input or reopened game
breaks the reference. A delegated `chosen` is still an explicit handler argument.

```
# engine/holding.py, 4a
earlier(ws, actor_id) = committed action transfers by this actor in this input, in order
previous_step(ws, actor_id) = transfers of the immediately preceding action only if it committed for this actor

bind(ws, actor_id, kind, item, clause, among, only=none) -> Bound
    refs = reach(ws, actor_id, among), restricted by only when present
    if the step's own words refer to what the preceding action moved:
        step = previous_step(ws, actor_id)
        select the exact credits of its last transfer, within refs at this place and the units still available
        if there are no eligible credits: return nothing
        return the credited reference, or the exact credited set for pickup, as "handed on"
    put earlier reachable credits first only for otherwise equal named matches, subject to D44
    use B4's by-name and shared lot selection on these refs and this step's attributable words
```

A single credit of two into five permits recovering at most two. A fresh same-name replacement is ineligible.
On a drop that appended two beside an older three, “pick them up” refers only to the two. One transfer that
credited several IDs authorizes only those precise units. Apply the current amount and remaining pack room
to each in transfer order, preserve any remainder under its source ID, and give one combined receipt. Distinct,
unrelated candidates without an attributable transfer never supply a guessed referent. Check the player's
clause even when a supplied reader expanded “them” to the good's name.

Tests use a bound action operation and its actor's physical row. Cover one credit, none, two exact credited
lots with enough and with partial room, two separate drops, an intervening non-move, another actor/world
operation, a credited lot gone or reduced, and an ordinary named lookup with a tie. Run the normal pickup
after an ordinary two-torch drop and compare the interpreted action, transfer, shown receipt, narrator facts
and reopened quantities. The old scratch run passed supplied “it”. The later binder-only recheck failed
“them” and “the pair”. Neither measured the live reader. [Count and reference rehearsal](C:/Users/tstil/Projects/meravia-evidence/2026-12-08_b3_trade_review/CLAUDE-REVIEW_C271_PICKUP_COUNTS.md)

#### The pickup handler

```
# engine/holding.py: stage 4a gives a Ref where a thing set down lies
Ref gains  at     the part a thing on the ground or lying loose lies at; "" otherwise. Not compared (default "")
           where  that part's name and, while the thing holds it, the word of each state it keeps and the ruling's
                  own words for it ("the doors barred through the handles"); "" otherwise. Not compared
           holds  true while it keeps that part in a state. Not compared (default false)
kept(store, part, r, now) = the causes on part whose by is r's and that stand (8.4) and have not run out
with_place(store, r, now) -> Ref           # NEW. reach ends: return [ with_place(ws.store, r, ws.minutes) for r in out ]
    for a Ref of "ground" or "lying" whose position (8.4) names a part of its place that is not gone:
        r with at = that part's ref, where = its name and the shows and text of kept(...), holds = kept(...) is not empty
    else: r
kept_words(store, r, now) = r.at's name + " " + the shows of kept(...), each once, joined by " and "
same_lot(a, b): two conditions more, a.at == b.at, and neither holds     # lots that lie apart, or hold, are not one
resolve: one line more, after `if shared is empty: continue`:
    shared = shared | { w in asked : w is a word of words(r.where) }     # where it lies counts beside a word of its
                                                                          # own, never alone
  and a fourth step of the rank, last: 1 for a thing that holds nothing, 0 for one that holds   # a holder is taken
                                                       # only when the phrase says more of it than of any other

on_pick_up(self, intent, text, *, chosen=none)                  # scenes/inventory_actions.py
    seen = the test: holding.in_view(self, self.acting, r)
    ref = chosen
    if ref is none:
        b = holding.bind(self, self.acting, "pick_up", intent.item, this step's attributable words, among=("ground", "lying"), only=seen)
        if b carries a shared lot refusal: self.refuse(its refusal); return
        if b is handed on from a set of credits in the immediately preceding drop:
            collect this actor's exact credited ground IDs from that step, in order
            for each ID, cap its units at the credited amount and its live reachable quantity
            apply the validated request limit and the actual remaining pack capacity across that set
            stage all actual source debits and destination increments together in this operation
            present one combined receipt and carry the actual outcome once for this actor
            return  # stage 4a owns this set path and its wording review before pickup is enabled
        ref = b.ref     # a named selection or a single ID handed on from the preceding step
        if ref is not none, b.also is not empty, and ref and the Refs in b.also do not all have the same `at`:  # D44
            self.refuse("Which one: " + each, as "<objects.name_of(its name)> that keeps <kept_words>" when it
                        holds, "<...> at <its part's name>", or "<...> in the open" when it lies at no part,
                        joined by ", or ", + "?");  return
    if ref is not none:
        # (gone with f984: the refusal of a trial's thing, one whose data holds `physical_item`)
        good = ref.store == "lying" and inv.is_good(ref.name) in inv.GOODS
        to = "pack" if ref.store == "ground" or good else "hand"
        n = the validated explicit count, or the live pile quantity for an unstated/all pickup (one for a loose object)
        for a reference to the immediately preceding drop, also cap n at the units it credited
        t = holding.move(self, self.acting, ref, to, n=n, room = self.pack_slots() if to == "pack" else none)
        if t.status == "none":
            self.failed(self.acting, why=t.why)                 # a `failed` row, as take_object writes today
            if t.why == "heavy": narrate "The player tries to lift {name}, but it is far too heavy to carry off; it
                                          stays where it lies."                                    # today's words
            else if t.why == "full": narrate "The player's hands are already full ({what they carry}); {name} stays
                                              where it lies."                                      # today's words
            else if t.why != "no_room": self.refuse("You cannot get to that from here.")
            else if t has no rows: note "No room in your pack, so you leave {objects.name_of(ref.name)} where it lies."
                                                # a loose good: (lying, pack) writes no row, so the handler says it
            return                              # "no_room": the ground's own row has said it; no passage is asked
        freed = the `shown` of each row of t.rows whose `to` is "freed", joined by spaces
        what = ref.name for a loose thing; for a thing from the ground, the `what` of the transfer's `gained` row
               (the label of what went into the pack, "torch x2", as today's narration names it)
        narrate "The player picks up {what}." (with " and carries it" before the full stop when `to` is "hand")
                + " " + freed, when there is any
        return
    hidden = [ r for r in holding.reach(self, self.acting, ("ground", "lying")) if not seen(r) ]
    if by_name(hidden, intent.item, this step's attributable words).ref is not none:
        self.refuse("Nothing of that kind is within your reach here.");  return     # it does not say where it is
    then today's three answers, in today's order and words: a coin word (the purse's sum); one of the game's
    goods with none lying here (told.say("none_here")); else the taking of a bit of scenery, narrated and kept
    nowhere
```

**Which thing a pick-up means where things lie apart** `[run: s4a_4, A and B; s4a_5, R3 and R3b]`. A thing that
holds something up ranks after a thing that holds nothing, so it is never taken by chance: with a staff barring the
doors and another at the barrel, "I take the quarterstaff" takes the one at the barrel and the doors stay barred,
whichever is listed first; with a brace and a spare at the same doors, it takes the spare, in either order. The
brace is taken when the phrase says more of it, while the spare still lies there: "I take the quarterstaff from the
handles" (the ruling's own words). Two things that hold nothing and lie at different parts are asked about: "Which
one: the ash quarterstaff at the doors, or the ash quarterstaff at the barrel?" (D44), and "the quarterstaff at the
barrel" takes that one. Two at the same part are one lot, or for loose things the first listed, as today `[read; not
run]`. A phrase that names only where finds nothing there: "I take the cup at the barrel", with a staff lying at the
barrel and no cup, takes nothing, and the handler narrates scenery as it does today. The words of where reach
`resolve` in the reader's named item ("quarterstaff from the handles"), or in the D9 fallback when the
step's own clause contains the thing's whole own name. Whether the real reader keeps them is `[unmeasured]`.

`{name}` in the two failed tellings is `ref.name`. The two finders this handler calls today, `inv.pick_up` and
`take_object`, are replaced in this handler after their eligibility checks are preserved. The old searches take anything in the place, whichever
side it lies on. The census of finder calls falls by what leaves the handler, and `"pick_up"` joins `MOVED` in the
fence of 4.6. The heavy thing and the full hands are told as today `[suite: objects_592]`.

The original supplied “it” rehearsal is recorded in `s4a_1`, part 7. The D10 tests above extend it to ordinary
pickup, plural references, actual credit amounts and a reopened save. A missing referent earns no transfer.

**The last branch is the fleece fault, left as it is:** when nothing at all is found, the handler narrates the
taking of a bit of scenery and keeps nothing. Moving the kind does not mend it. It waits on asking the world
(stage 8).

### 8.8 Placing: the engine's entry

Amendment 4a-3 replaces the keeper-list test in this rehearsal with a ruling on suitability and the engine's physical checks. Amendment 4a-4 supplies the move wording.

```
# engine/placing.py  (NEW)
Placing         a frozen record: what a ruling asks of the engine, once it has been checked
    thing       a Ref (4.1): worn, in the pack, on the ground, in the hand or lying
    part        the part's ref
    keeps       "" (the thing is put there and keeps nothing: the lean),
                or a state of features.yaml marked `held` (the slide: "barred").       Default ""
    text        the ruling's few words.                                                Default ""

place(ws, actor_id, p: Placing) -> list of rows          # inside the acting character's own operation
    if p.keeps and the state p.keeps is not marked `held`: raise ValueError     # the checks in this order; the
    part = the entity p.part;  if none, or not a part (kind "feature"): raise ValueError     # words of an error are free
    if p.keeps and p.thing is a loose thing (hand or lying) whose state is neither "here" nor "carried":
        raise ValueError                        # a broken thing keeps nothing; checked before anything moves
    if p.keeps and not holding.can_keep(p.thing, p.keeps): raise ValueError     # not of a kind that can keep it
    if the state p.keeps shuts and beyond(the parts of the place, part) is empty: raise ValueError
                                            # nothing lies beyond it: no crossing to shut (8.3)
    to = "ground" if p.thing.store is "worn", "pack" or "ground" else "lying"
                                            # a key item gives ("key", "lying"), which has no branch: move
                                            # raises ValueError (4.4). A key item is never set down
    tr = holding.move(ws, actor_id, p.thing, to, at=p.part)             # the placing comes first
    rows = list(tr.rows)
    if tr.status != "all" or tr has no credit or not p.keeps: return rows
                                            # nothing is shut by a placing that did not come off whole
    credit = tr.credits[0]
    pos = position(store, credit.store, credit.place, credit.id)
    if pos is none or pos.part != p.part: return rows
    part = the entity p.part, read again        # the move may have taken a cause off this very part (8.14)
    cause, row = holding.sustain(ws, actor_id, part, p.keeps, credit, text=p.text)
    return rows + [row]

# engine/holding.py  (NEW)
can_keep(r, state) -> bool
    need = the state's `kept_by` in features.yaml;  if none: true
    text = a loose thing's name and data["what"]; an item's display name, its base's name and its good
    return words(text) shares a key with the stems of features.yaml keepers[need]       # words and stem: 4.2
sustain(ws, actor_id, part, state, credit, text="") -> (cause, row)
    (part_ref, face, placed) = position(store, credit.store, credit.place, credit.id)
    if part_ref != part.ref: raise ValueError
    until = now + 60 * hours if the state's `hours` in features.yaml is not 0, else 0
    n = part.data["causes_made"] (0 when absent) + 1
    cause = the Cause of 8.2, with id "cause:<part.ref>:<n>", by = [credit.store, credit.place, credit.id],
            placed, face, what = the thing's name: an item's `name` (no title, no count), or a loose thing's name
    alive = the causes on part that still stand (stands, 8.4) and have not run out
    if not stands(store, cause, part): raise ValueError        # no line is said for a cause that would not stand
    mine  = the causes of alive, and this one, with this cause's `by` and `placed`
    holds = 0 if any of mine has until 0, else the latest until of mine      # one thing may keep two states (9.1)
    part.data["causes_made"] = n;  part.data["sustained"] = alive + [cause];  save the part
                                            # a record that no longer stands goes whenever sustain or released
                                            # writes the part
    write the thing's position again with holds_until = holds
    line = "{Shows}: {part}. {What} keeps it so."            # features.yaml held.made; the name with its article
    row = result("changed", {what: the thing's name, state: state}, of=actor_id, ref=part.ref, name=part.name,
                 to=state, held_by=cause.by, line=line, say=line)
    return (cause, row)
```

**What may keep a part in a state** `[run: s4a_4, C, F and H; s4a_5, R5]`. A thing must be of a kind that can keep
that state: features.yaml's `kept_by` names a list of its own block `keepers` ("light" for "lit", "brace" for
"barred"), matched against the thing's own words. Salt or a staff put to keep a dark tunnel lit is refused; a
lantern lights it. The lists are the owner's to settle (D46). They read words, so a name can fool them, and they say
nothing of size or strength. They are not tags of `objects.yaml`: a tag there is stored on every loose thing made,
and the act reads tags when it judges how well an act goes, so a new tag would change acts in play. A broken pole
put through the handles is refused before anything moves, and leaning it there still goes ("Now at the doors: the
boat pole."); mended where it lies, it bars nothing. Doors with nothing beyond them cannot be barred. One staff made
to keep the doors barred (no end) and lit (eight hours) keeps without end, whichever cause came first: ten days on
it has not aged. That case calls `sustain` itself: no thing in the run is on both lists, and `place` would refuse
the staff for "lit".

`place` and `sustain` ran as written here `[run: s4a_1, s4a_4]`. A test calls `place` as the game enters a step: inside
`ws.operation(...)`, with the acting character's actor bound (`actor.bind(scene.actor)`) and the save's rows theirs
(`store.character_rows(scene.acting)`); the save's counter needs the open operation. A cause's `source.kind` is
"act" whoever called.

**How a thing and a part are named in the new lines.**

- `{part}` is the part's own name as it is registered: "the doors".
- `{what}` in a line of `moves.yaml` is the label its pair passes (4.4): `inventory.label(item)` for an item ("ash
  quarterstaff", "torch x2"), and a loose thing's own name as it is ("the ivory plaque").
- `{what}` in a line of the block `held`, and in the endings of 8.9, is `objects.name_of(<the thing's name>)`
  (today: `engine/objects.py:91`): "the" and the name, with any article or count it came with taken off. So "the
  ash quarterstaff".
- `{What}` is the same with its first letter made a capital; `{Shows}` is the state's `shows` word with its first
  letter made a capital; `{shows}` is the word as it is.
- The data file writes every field in small letters (8.2). The code passes the capital form where a sentence
  begins with the field: `shows` and `what` in `made`; `what` in `still` and in `way`; `shows` in `again`. Every
  other use is the small form.

**The slide, supplied** `[run: s4a_1, part 1]`. The staff is worn. `place(ws, actor, Placing(<the worn staff>,
<the doors>, "barred", ...))`. The page: "Left at the doors: ash quarterstaff." then "Barred: the doors. The ash
quarterstaff keeps it so." The rows: `left` (cause "set_down") and `changed` (to "barred"), both `of` the actor.
The staff is a ground entry with part the doors, face "near", placed 1, holds_until 0. The doors carry one cause;
their plain states are empty; `now_of` gives barred; the way is shut. After the game is closed and opened: the
same.

**The lean, supplied.** `Placing(<the staff>, <the doors>, "", ...)`. The page: "Left at the doors: ash
quarterstaff." One row, `left`. The staff is a ground entry at the doors, near face, with no `holds_until`. The
doors carry no cause and the way is open. After a close and an open: the same, and the second character walks
through and takes the staff ("Now in the pack: ash quarterstaff.").

**Placings that fail leave nothing shut** `[run: s4a_1, part 4]`.

| The placing | What `place` does | After |
|---|---|---|
| The thing is no longer where it was seen (a stale Ref) | `move` returns "gone"; no rows | The doors carry no cause |
| The part is on the other side of a way a thing keeps shut | `move` returns "out_of_reach"; no rows | The thing stays where it lay, at no part |
| `keeps` is a state no thing may keep ("blocked") | Raises `ValueError` before anything moves | Nothing changed |
| The pack to ground move delivers less than asked | Cannot happen for one thing (`n` is 1) | |

### 8.9 What each character is told, and what the narrator is sent

The engine knows everything: the cause on the doors and where the staff lies. What a character can perceive is
decided by one rule, `gets_to` (8.3), applied in five places.

| Where | For a character who is with the staff | For one who is not |
|---|---|---|
| The list of things an act of theirs may name (`engine/targets.py`, `targets_for`) | The doors' line ends " Barred: the ash quarterstaff keeps it so." | The doors' line ends " Barred from the other side." |
| The narrator's list of parts, "THE PARTS OF THIS PLACE" (`features.lines`) | The same ending on the doors' line | " Barred from the other side." |
| The narrator's and the reader's "LYING ON THE GROUND HERE" (`ground_lines`, `objects.lying_unmarked`) | "ash quarterstaff (at the doors)" | The staff is absent |
| A walk that is stopped (the page's note, and the row's `say`) | "The way through the doors is barred. The ash quarterstaff keeps it so." | "The way through the doors is barred from the other side." |
| A pick-up | It is taken | "Nothing of that kind is within your reach here." |

One list is not decided by this rule, by the owner's ruling of 2026-12-04: what the detect-magic ability names. It
senses a magic thing on either side of a bar, and the narrator is told that the thing is sensed and not seen (8.15).

```
# engine/holding.py  (NEW)
told_of(ws, actor_id, part) -> str                      # what a thing keeps at this part, as this character's side knows
    out = ""
    for each (state, until, cause) of features.effective(store, part, minute) that has a cause, in that list's
            order (a part with no causes gives ""):
        if gets_to(ws, actor_id, part.ref, cause.face): piece = " {Shows}: {what} keeps it so."
        else:                                            piece = " {Shows} from the other side."
        add piece to out unless that same piece is in it already     # two bars seen from behind are told once
    return out                              # each piece begins with a space; nothing joins them
    # These two endings are written in this function, as run. They are not in the block `held`.

# engine/features.py
kept_line(ws, actor_id, e) = holding.told_of(ws, actor_id, e)      # lines(ws), today's, passes ws.acting
blocked_line(ws, actor_id, ("way", e)) -> str            # why a walk is stopped
    cs = way_shut(store, e, minute);  shows = the `shows` of cs[0].state
    c = the first of cs for which gets_to(ws, actor_id, e.ref, c.face)
    if there is one: held.way, with {what} that cause's thing
    else:            held.way_far
lines(ws):      today a part's line lists, after " Now ", the `shows` word of each of its states that does not shut.
                That stays, with one condition more: the state is a plain one that is in effective (so a kept "lit"
                hides a plain "dark", and a kept state is told by kept_line and not here). A plain state that shuts
                is still told only by today's " Closed now: {why}". kept_line(ws, ws.acting, e) is added at the very end of the
                part's line, after " Closed now: {why}" when that is there

# engine/targets.py, targets_for: a part's line ends with holding.told_of(ws, actor_id, e), and its states are read
#   with the store (now_of(e, minute, store)). A loose thing lying whole at a part has "at {the part's name}" as the
#   last of the words in its brackets: "the boat pole (long, iron shod; at the doors)". A thing lying broken does not
#   get those words here. A thing's state signature gains its part, face and placed, after the three it has today:
#   _state(e.state, e.owner, instance, e.data.get("part"), e.data.get("face"), e.data.get("placed")). engine/act.py keys a kept ruling
#   by the signatures of the loose things in the scene and of the targets it named, so the kept rulings of a place
#   are asked afresh once a loose thing there has been put somewhere else
# engine/objects.py: within_reach(ws, actor_id) leaves out a thing for which gets_to(ws, actor_id, its part, its
#   face) is false. lying_unmarked(store, place, now, *, viewer=none) does the same when it is given a viewer
#   (gets_to(viewer, viewer.acting, ...)), and leaves out nothing when it is given none. It ends a thing's words, after
#   its name, its condition and its ": {what}", with " (at {the part's name})" for each loose thing it lists by its
#   plain name whose data["part"] is a part, whoever wrote it and whether it lies whole or broken (not for a thing
#   the place's marks already tell, a marker, or a pilot's thing)
# scenes/inventory_actions.py
ground_here(self):  today's list, less each item for which gets_to(self, self.acting, its part, its face) is false.
                    The item ground_items returns does not carry its part and face: read them with
                    holding.position(self.store, "ground", the place, item.uid), which reads the raw entry (8.4).
                    An entry with no position keys reads as part "" and face "": the open place
ground_lines(self): [ inv.label(i) + (" (at {the part's name})" if it lies at a part) for i in self.ground_here() ]
                    A part that is gone gives no such words: the thing is listed by its label alone
# scenes/world_prompts.py, narration_request: one parameter more, parts_shut (default false). Its list of parts
#   is headed "THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):" when it is
#   true, and as today ("... the player can go to each; ...") when it is false. scenes/world.py passes
#   features.shut_here(store, the acting character's place, minute) (NEW): whether a thing keeps any way of it shut.
#   So with nothing kept shut every request is today's, byte for byte [run: s4a_1, s4_4]
# scenes/world.py: the two requests that list the ground call self.ground_lines() where they build
#   [inv.label(i) for i in self.ground_here()] today: the narrator's (place_passage_request, near line 4555) and
#   the reader's (near line 4872)
```

`lying_unmarked` reaches a request through the scene's `lying_here`, which two other narrator requests also read
(`scenes/world.py`, near lines 499 and 525); they gain the same words for a loose thing.

`ground_here` has other callers, and each now gets the list as the acting character can see it: in
`scenes/inference_frame.py`, `scenes/material_declaration.py`,
`scenes/part_actions.py` (two) and `scenes/world.py` (two more). That is intended. With nothing shut the list is
today's.

**One scene, one character.** All of this was run with each character in a scene of their own
(`session.scene(catalog, player)`), as the game makes them today. The lists above read the acting character
(`ws.acting`); the rest of a narrator's request (the place, where the player stands, their gear) reads the scene's
own player, as today. One scene serving several characters is the party work of doc 45, not this stage's.

**A later turn after a reload, for a second character who only looks** `[run: s4a_1, part 5; s4_4, D]`. The first
character slid the staff from outside (the near face). The game was closed and opened. A second character, in a
scene of their own, typed "I look at the doors." The handler is `on_look` (`scenes/world.py`), which sends the
ordinary narrator one request and writes no row. These are the recorded lines of that request, as the stand-in
received them.

| | Standing outside, in the open place | Standing inside, in the cellar |
|---|---|---|
| The engine holds | One cause on the doors: barred, by the ash quarterstaff, near face. The staff on the ground at the doors, near face | The same |
| The character can perceive | The doors barred, and the staff that does it | The doors barred, and not what does it |
| THE PARTS OF THIS PLACE | "- the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so." | "- the doors: tall oak doors with two iron handles Barred from the other side." |
| LYING ON THE GROUND HERE | "ash quarterstaff (at the doors)" | The line is absent: nothing lies where they are |
| GAME EVENT | "The player looks closely, focusing on what their words ask about. Answer that directly first, from what can actually be seen: ..." | The same |
| PLAYER'S WORDS | "I look at the doors." | The same |
| WHAT THE GAME DID THIS TURN | Absent: the look wrote no row | Absent |
| The word "quarterstaff" anywhere in the request | Yes | No |

**What this is and is not.** The table is the narrator's input, recorded. It is not what a model writes from that
input: no model ran, and the page in the run is the stand-in's "[scene N]". A model could still invent a staff
for the character inside; the engine's part is that the word is not in what it was sent, and that the checks on
what a narrator writes (`llm/contracts.py`) run as they do today. Whether the real model keeps to it is
`[unmeasured]`.

**What the player may be told** is what their side perceives: the refusal line of a stopped walk or a refused
pick-up, and prose written from the request above. The second character's page never carries the first
character's receipts ("Left at the doors: ...", "Barred: the doors. ..."): those rows are the first character's
own (`of`), and the second character's scene has its own channel.

**Before this design** `features.lines` listed only states that do not shut and asked `open_now` for the rest, so
a bar kept by a thing would have been left out of the narrator's list on every side.

### 8.10 The lines

Every new line of stage 4a is in appendix A, for the owner to read before it is played (D21). No verb in them has
to agree with a part's name. Today's line for an act does not manage that: "The doors is barred now."

### 8.11 What changes in the code

| File | What changes in 4a `[run: the scratch build of 4a alone]` |
|---|---|
| `engine/features.py` | New: `HUB`, `causes`, `plain_now`, `live`, `effective`, `way_shut`, `_graph`, `beyond`, `inside`, `standing_face`, `route`, `with_it`, `blocked_line`, `kept_line`, `way_out` (8.15), `shut_here` (8.9). `now_of` takes the store. `obstruction` reads `plain_now`. `change` gains the guard of 8.4. `lines` as in 8.9. `problems` gains the checks of 8.2 |
| `engine/holding.py` | `move` gains `at` and `face`, the three pairs, the two changes to pairs of 4.4 (8.5), the reach check and the release. `bind` gains `only`, `earlier`, `previous_step` and its D10 handoff (§8.7). `PAIRS`, `problems`, `line_of` as in 8.2. New: `position`, `stands`, `gets_to`, `in_view`, `spot_pos`, `where` (8.5), `with_place`, `Ref.at`, `Ref.where`, `Ref.holds`, `kept`, `kept_words`, `same_lot`'s conditions and `resolve`'s line and fourth step (8.7), `can_keep` (8.8), `sustain`, `released`, `told_of`, `cap` (8.8, 8.15) |
| `engine/objects.py` | `take` and `drop` clear the position; `change` takes the placing's number off a thing that stops lying whole (8.4). New `keeps`; `_faded` and `trim` read it. `within_reach` and `lying_unmarked` as in 8.9 |
| `engine/inventory.py` | `leave_on_ground` takes a position; `ground_items` reads `objects.keeps` |
| `engine/placing.py` (new) | `Placing`, `place` |
| `engine/act.py` | Three calls of `released`, and the act's own move of a lying thing also clearing its face, placing and `holds_until`; nothing else (8.6) |
| `engine/targets.py` | A part's kept states by side; where a loose thing lies, in its words and in its state signature; `now_of` given the store |
| `scenes/part_actions.py` | `walk_to_part` reads `route`; the `closed` row names its walker; new `stopped_leaving` (8.15) |
| `scenes/world.py` (`travel_route`), `scenes/exit_actions.py` (`leave_by`), `scenes/explore_actions.py` (`on_explore`) | One check each (an `if` and its `return`): the departure check, before any time or roll (8.15) |
| `engine/magic_sense.py`, `scenes/field_actions.py` | New `apart`; `field_detect_magic` adds one sentence to what the narrator is given for a magic thing sensed across a bar (8.15). `sources` is not changed |
| `scenes/world_prompts.py` | `narration_request` gains `parts_shut` and the header it chooses (8.9) |
| `scenes/inventory_actions.py`, `scenes/world.py` | `on_pick_up` on the mover, with its question on a tie and its note for a loose good (8.7); `world.py` passes `parts_shut`; `ground_here` and the new `ground_lines`; the two requests that list the ground call it; `to_pack` passes where the character stands for what did not fit, under a fresh id when its own already lies there (8.5) |
| `scenes/road_actions.py` | One argument: the position of what is left on the ground for a character (8.5) |
| `engine/battlefield_builder.py`, `engine/road_rescue.py` | One argument each: the store, to `now_of` |
| `data/rules/features.yaml`, `data/rules/moves.yaml` | As in 8.2 (with `kept_by` and the block `keepers`), and the line `held.sensed` (8.15). The data key moves, so the recordings and fight fixtures are re-stamped last |

Not touched in 4a: `llm/contracts.py`, the act's grammar and checks, `data/rules/changes.yaml`. Those are 4b (9.1).

**Who passes the store to `now_of` `[read; the two edits ran in the suite]`.** In the game: `features.lines`,
`targets_for`, `released`, and the two callers that passed none before, `engine/battlefield_builder.py` (near line
127) and `engine/road_rescue.py` (near line 107). Two tools still pass none (`tools/action_inference.py`,
`tools/approaches.py`) and are changed with the build. The project's tests call it without the store in eleven
places, which is right for a part with no causes.

**`road_rescue`'s one call, in two stages.** In 4a, `native_effect_fits` passes the store to `now_of`, as run. In
4b the same call becomes `plain_now` (8.14, the rows to settle before 4b). While nothing in play makes a cause,
the two give the same answer.

**Tree-wide tests a builder must run for 4a:** `owned_state_633` (a module keeps no state written after import;
the rehearsal first failed it), `acting_character_630`, `act_595`, `act_grammar_606`, `objects_592`,
`night_crashes_492`, `data_check_once_776`, `row_keys_622`.

**The order to build it in** `[mine; the scratch copy had all of 4a at once, so this order was not run step by
step]`. Each step needs only what the steps before it bring. Steps 1 to 4 and 6 to 8 change nothing a player sees,
since nothing in play makes a cause. Step 5 changes one thing: every thing set down now records its part, so a thing
tagged as cover gives its part cover when it was set down there (8.12, P13). Steps 9 and 10 bring the rest of 8.12.
Until step 6 a test of steps 2 to 5 makes a cause by writing the record of 8.2 into a part's `data["sustained"]`
itself, with the thing's position written to match; from step 6 the rows of 8.13 call `place`. Each step can be its
own feature and commit, under the owner's one word for 4a. Then each step that a kept recording or fight fixture
sees re-stamps them as its own last act, once the builder has shown that nothing but the named fields differs
(ground rule 5), so that every commit passes the suite in full. Steps 1 and 5 move the data key; steps 8 to 10
change rows and requests that a recording would show if it held a refused walk, a pick-up or a place's lists.
Today's three kept recordings hold none of those `[read by a checker, 2026-12-04]`, so a re-stamp is expected at
steps 1 and 5 only; the replay test says. Built as one commit, 4a re-stamps once, at step 11.

1. `features.yaml` (8.2): `held` and `kept_by` on two states, the block `held` with its seven lines and the block
   `keepers`; the four faults of `features.problems`.
2. Where a thing lies, read only (8.4): `holding.position`, `stands`; and `cap` (8.15).
3. One view of a part's states (8.4): `causes`, `plain_now`, `live`, `effective`, `now_of` with the store,
   `way_shut`, and `obstruction` on `plain_now`. The callers that pass the store are changed here:
   `features.lines`, `targets_for`, `battlefield_builder`, `road_rescue` and the two tools (`released`, written
   at step 5, passes it from the start). With no cause anywhere, each answer is today's.
4. The map (8.3): `HUB`, `_graph`, `beyond`, `inside`, `standing_face`, `with_it`, `route`; `holding.gets_to`,
   `in_view`, `spot_pos` and `where` (8.5; `spot_pos` asks `standing_face`).
5. The mover and what stands round it (8.2, 8.5, 8.6): the three new rows of `moves.yaml` and `line_at`;
   `PAIRS`, `problems`, `line_of`; `move` with `at` and `face`, the three pairs, the two changes to pairs of 4.4
   (8.5: gear comes back as itself; the note "where it lies"), the reach check, one unit of a pile, and the
   release when a placement ends;
   `sustain`, `released`; `objects.take`, `drop`, `change`, `keeps`, `_faded`, `trim`;
   `inventory.leave_on_ground` and `ground_items`; the three paths that leave a thing for a character, with
   `to_pack`'s fresh id; where a thing lies, as reach reports it (8.7): `with_place`, `Ref.at`, `Ref.where`,
   `Ref.holds`, `kept`, `kept_words`, `same_lot`'s conditions and `resolve`'s line and fourth step; in the
   act, the three calls of `released` and its own move clearing `face`, `placed` and `holds_until`.
6. `placing.place` (8.8), with its checks, `can_keep` among them, and with no caller in play.
7. The guard on plain changes (8.4, `features.change`).
8. `walk_to_part` asks `route` (8.3), with `blocked_line` (8.9) for its words and `of` on its `closed` row.
9. `pick_up` on the mover, with its question on a tie and its note for a loose good, and `bind`'s reach filter and D10 handoff (§8.7). With it go the changed numbers of 8.7 and 8.13: the
   finder census, `MOVED`, `THING_EXEMPT` and `actor_632`.
10. What each character is told and what the narrator is sent (8.9): `told_of`, `kept_line`, `features.lines`,
    `targets_for`, `within_reach`, `lying_unmarked`, `ground_here`, `ground_lines`, the two requests, `shut_here`
    and the header of the list of parts. Then 8.15: `way_out`, `stopped_leaving` and its three checks;
    `magic_sense.apart` and the sentence.
11. If 4a is one commit, the recordings and fight fixtures are re-stamped here, once the builder has shown that
    nothing but the named fields differs (ground rule 5). Then the suite in full.

### 8.12 What a player could do before, and what happens after

Under c269, asking for two of five takes at most two. Capacity applies to those two. A successful catalogue good
taken loose uses the same pack receipt as a ground item. Ordinary input sees these changes when 4a enables pickup.

**After 4a, in play.** Nothing in play calls the placing, so no cause can be made, no way is ever kept shut, and
none of the rows of the second table below can be met. What does change is what picking a thing up shows, and the
lists a model is sent of what lies in the place.

| | Before | After 4a | The rule | Ruling |
|---|---|---|---|---|
| P1 | A thing taken from the ground into the pack shows no engine line | "Now in the pack: {what}." | 4.4, the ground to pack pair | D5 |
| P2 | A loose thing taken in hand shows no engine line | "Now in hand: {what}." | 4.4, the lying to hand pair | D5 |
| P3 | A stack that does not wholly fit: the whole entry is taken up, and the rest laid down again as a new entry with a new start to its days. Note: "No room in your pack, so you leave {what} on the ground here." | The rest stays where it lay, under its id and its minute `[run in the build of B1 to B5: 4.4, the table of cases]`. Note: "... so you leave {what} where it lies." | 4.4; 8.5 | D22; the note's words, D21 |
| P4 | Gear dropped and taken back has a new id (seen in nothing a player reads, but it is another record) | It comes back as itself | 8.5 | D19 |
| P5 | The ground is searched first, and loose things only when the ground has no match | Ground and loose things are ranked together by the one rule of 4.2: on a tie the ground comes first, as today; a fuller name among the loose things now wins | 4.2, `resolve` | D22 |
| P6 | With no reader item, the older handler could use words from the whole input | Only a complete own name in this step's own clause can supply a missing reader item. A compound step without a clause can still bind an item the reader named for that step. | 4.5 and 8.7 | D9, ruled 2026-12-09 |
| P7 | A loose thing whose name is a coin word ("a silver coin") cannot be taken: the coin refusal comes first | It is taken, as a thing | 8.7: a thing found is taken before the coin test | D22 |
| P8 | A loose good that does not fit the pack is turned into a pack item and then left on the ground as an item | It stays a loose thing, and a note says so: "No room in your pack, so you leave the torch where it lies." `[run: s4a_4, G]` | 4.4, the lying to pack pair | D22 |
| P9 | The `gained` and `carried` rows have no `of`; a `gained` row has no `lots` | They have `of`; `gained` has `lots` and `quantities` | 4.4 | None: a record's shape |
| P10 | A thing set down while the character stands at a part, or left there for them (what a full pack leaves, what a purchase could not hold, a find at a road stop), or a loose thing an act put at a part: the lists a model is sent do not say where it lies, and a loose thing picked up still points at the part it lay at | The lists a model is sent of what lies in the place say where it lies: the narrator's and the reader's ("torch (at the wine cellar)"), and the list of things an act may name ("at the wine cellar" among a loose thing's words). Picking a thing up clears where it lay | 8.5, 8.9 | D21 |
| P11 | "I drop the torch, then pick it up": the second step names nothing, and the handler narrates the taking of a bit of scenery; the torch stays on the ground | The torch just set down is taken back: "Now in the pack: torch." | 8.7, the rule for "it" | D10 |
| P12 | A pick-up from the ground where only part fits, or nothing: the narrator is still asked for a passage of the whole being picked up ("The player picks up torch x5."), beside the note | Part fits: the passage names what went in ("torch x2"). Nothing fits: no passage is asked, and the page is the note alone | 8.7 | D22 |
| P13 | A loose thing tagged as cover gives its part cover in a fight only when a ruling made it there | It also does when it was set down there, since every thing set down now records its part. Whether any thing that can be carried has that tag was not checked | 8.5; `engine/battlefield_builder.py` | D22 |
| P14 | Two things a pick-up could mean, equally, lie at different parts of the place; or one of them holds something up: the first listed is taken | "Which one: the ash quarterstaff at the doors, or the ash quarterstaff at the barrel?", and nothing is taken; a phrase that says where ("the quarterstaff at the barrel") takes that one. A thing that holds something up is taken only when the phrase says more of it ("the quarterstaff from the handles"); "the quarterstaff" takes one that holds nothing | 8.7 | D44 |

Row P10 is the only fact 4a adds to what a model is sent: the lists of what lies in the place say where. No
contract, grammar or instruction changes. Four rows change when a model is asked, or with what words: P7 and P11
(a thing is taken, and its taking narrated, where today a refusal or a passage about scenery came); P12; and P10's
other side, that the kept rulings of a place are asked afresh once a loose thing there has been put somewhere else
(8.9). With nothing shut, where a thing lies decides nothing: it can be taken from anywhere in the
place (D15). The departure check and the narrator's sentence of 8.15 are in 4a's code, and neither changes anything in
play before 4b: where no thing keeps a way shut, both give today's answer.

**After 4b, when a ruling can reach the placing.** "Before" is today's game.

| | Before | After | The rule |
|---|---|---|---|
| 1 | A thing you hold, wear or carry in the pack could not be put at a part: refused | It is put there, under its own id | 8.8 |
| 2 | Anything in the place could be taken from anywhere | Where a thing keeps a way shut, a thing on the other side of it is neither seen nor taken | 8.3, `with_it` |
| 3 | You could walk to the cellar past barred doors | Where a thing keeps the doors shut, the walk is stopped at them, and a step's minutes pass | 8.3, `route` |
| 4 | One act could force doors and undo a bar, a blockage and a collapse together | While a thing keeps the way shut, an act that opens it is refused whole: the bar, the blockage and the collapse all stay. A blockage can still be cleared by itself | 8.4 |
| 5 | Placing was rolled as hard as the model ruled | A placing, and a state a thing keeps, need no roll | 9.1 |
| 6 | Gear left on the ground was gone after three days, a loose thing after thirty or by the cap | Not while it keeps a part in a state | 8.6 |
| 7 | Nothing said what taking a thing ended | "No longer barred: the doors." | 8.6 |
| 8 | The narrator was told of a bar only as a closed way to that part | Each side is told what it can know | 8.9 |
| 9 | Doors barred by an act stayed barred for good, wherever the thing went | They are barred while the thing stays as it was put | 8.4 |
| 10 | You could travel out of a place from any part of it | From behind a way a thing keeps shut, ordinary travel is refused, with no time passed, until there is a way out you know and can use. A Word of Recall and a Chalk Door work as before | 8.15 |
| 11 | Detect Magic named every magic thing on the ground of the place | It still does, on either side of a bar. The narrator is also told when a thing is sensed and not seen | 8.15 |
| 12 | A Chalk Door could be drawn beside any doors | It still can: it is another way in, the bar stands, and reach is decided once the traveller is across | 8.15 |

### 8.13 The tests 4a carries

Each row was played. In the runs named `s4a_1` to `s4a_4` the ruling, where there is one, was supplied as a
`Placing`, as 4a's tests do it (in `s4a_4`, E and G make no placing, and H calls `move` and `sustain` itself). In
the runs named `s4_1` to `s4_4` the same engine code was reached through the act's path with the stand-in's ruling.

The walk-through `s4_1` prints no labels. W1 to W9 name its plays in order: W1 the slide; W2 the close and the
open; W3 the second character's list, their walk to the doors and their pick-up; W4 the first character's walk to
the cellar, then the crates piled against the doors, then the attempt to heave the doors open; W5 the first
character's pick-up, and the second character's walk after it; W6 the crates cleared; W7 the lean; W8 the close
and the open; W9 the second character walks through and takes the staff.

| Row | Shows | Run |
|---|---|---|
| The slide, the staff worn | The staff leaves the slot and lies at the doors under its own id; one cause; the two lines of 8.8 | s4a_1 part 1; s4_1 W1 |
| The same after a close and an open | The same position and cause | s4a_1 part 1; W2 |
| A second character, in a scene of their own, in the cellar | Their list: "Barred from the other side.", no staff. Their walk to the doors stopped where they stand; their pick-up: "Nothing of that kind is within your reach here." | s4a_1 part 1; W3 |
| The first character walks to the cellar | Stopped at the doors, having come up to them: "The way through the doors is barred. The ash quarterstaff keeps it so." | s4a_1 part 1; W4 |
| A typed act tries to open the doors while the staff holds them | "Your action could not be settled. Nothing was spent or moved."; the cause stands | s4a_1 part 2 |
| The staff is taken by the ordinary pick-up | "Now in the pack: ash quarterstaff." "No longer barred: the doors." One operation. The same id. The second character then walks to the doors and on to the cellar | s4a_1 part 2 |
| A plain blocked state on the doors as well, then the staff taken | "No longer barred: the doors." and the blockage's own reason; the blockage stays, and the second character's walk to the doors is still refused for it | W4, W5 |
| The lean, then a close and an open, then the second character takes it | At the doors, no cause, the way open, the same after the reload | s4a_1 part 2; W7 to W9 |
| A doorway with a second way in, barred from within | The second table of 8.3, walked by the second character step by step | s4a_1 part 3; s4_3 S1 to S3; s4_4 C2 |
| Everything open, a pick-up from the corridor | It is taken (under the rule proposed for D15) | s4_4 C1 |
| The placings that must fail | The table of 8.8 | s4a_1 part 4 |
| The staff already bars the doors, and the same placing is made again without lifting it | "Now at the doors: ash quarterstaff." "No longer barred: the doors." "Barred: the doors. The ash quarterstaff keeps it so."; the doors' record holds one cause, the new one | s4a_1 part 13 |
| The doors barred from outside; a character in the cellar drops a torch the ordinary way | The torch lies at the cellar, near face. They are shown "torch (at the wine cellar)" and take it back; the character outside is shown only the staff and is refused the torch | s4a_1 part 6 |
| A character with no spot drops a thing | It lies in the open place: no part, no face | s4a_1 part 6 |
| Behind barred doors, a character with a full pack is handed a torch (`to_pack`) | Today's note "No room in your pack, so you leave torch on the ground here."; the torch lies at the cellar, near face, with no placing; they are shown "torch (at the wine cellar)" and the character outside is not | s4a_1 part 12 |
| "I drop two torches, then pick it up" | "Left here: torch x2. ..." then "Now in the pack: torch x2."; the pack holds four again | s4a_1 part 7 |
| "I drop a torch, look at the doors, then pick it up" | Nothing is handed on past the step between; the torch stays on the ground | s4a_1 part 7 |
| A typed slide line in play | Today's behaviour, unchanged: the doors plainly barred for good, the staff still worn | s4a_1 part 2 |
| The narrator's request for a second character who looks, on each side, after a reload | The table of 8.9 | s4a_1 part 5; s4_4 D |
| A loose pole from the place keeps the doors barred | The same as the staff, for the other kind of thing | s4_2 E1 |
| Barred from within | The staff on the far face; from outside neither seen nor taken | E5 |
| Two things keep one state; one is taken, then the other | "The ash quarterstaff is free. Still barred: the doors." Then "No longer barred: the doors." | E6 |
| A raw write removes the staff and clears nothing; the same staff is leaned at the same doors | The record is dead and the doors stay open | E7 |
| The staff is put elsewhere at the doors without being lifted (ground to ground) | "Now at the doors: ash quarterstaff." "No longer barred: the doors." | E8 |
| The pack is full when the staff is pulled | The staff and the bar stay | E9 |
| Five days for the staff; forty days and ten more things for a pole | Both still there; six of the ten things kept beside the pole. A pole set down plainly, keeping nothing, is gone after 31 days as any thing | E10 |
| A lantern hung in a dark tunnel, taken, hung again, nine hours. The lantern is a loose thing the test makes: the game's data has no lantern item | Lit while it hangs, told only as lit; "No longer lit: the old tunnel. Dark again: the old tunnel."; dark after eight hours with the lantern still there | E11; s4a_1 part 10 |
| A lantern keeps the tunnel lit; a typed act's ruling says the tunnel is dark | Refused: "Your action could not be settled. Nothing was spent or moved."; the tunnel is still lit and its line still ends "Lit: the lantern keeps it so." | s4a_1 part 10 |
| The doors barred by a staff and a pole, and blocked in themselves; the first character walks to the cellar | Stays in the open place; no minutes pass; "The way through the doors is barred. The ash quarterstaff keeps it so." | s4a_1 part 11 |
| The same doors, listed for a character in the cellar | The doors' line ends "Barred from the other side." once | s4a_1 part 11 |
| The pole is taken, then the staff | "The boat pole is free. Still barred: the doors." Then "No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours." (the last sentence is today's own reason for a blocked part) | s4a_1 part 11 |
| The operation that takes the staff is rolled back | The staff and the bar are back | E12 |
| A pole that keeps the doors barred is broken where it lies by an act | "No longer barred: the doors." | E13 |
| Nothing in the game's own folders calls `placing.place` | A scan of `engine`, `scenes`, `npc`, `services`, `llm`, `ui`, `storage`, `core` finds no call outside `engine/placing.py` | s4a_1, last line |
| A pole keeps the doors barred; a test breaks it with `objects.change` and calls no `released` | The way is open at once; the record on the doors is dead; the pole is listed as broken | s4a_1 part 8 |
| The broken pole is mended where it lies; broken again; picked up | The bar does not come back; "Now in hand: the boat pole." | s4a_1 part 8 |
| A pole keeps the doors barred; a typed act of today's kind moves it to another part (the act's own path, the stand-in's ruling) | "No longer barred: the doors." then today's note "the boat pole is at the rain barrel now."; the cause is gone and the pole has no placing | s4a_1 part 9 |
| The same act puts the pole back at the doors | Today's note alone; nothing is barred | s4a_1 part 9 |
| Detect Magic used outside doors barred from within, and inside them | The table of 8.15: the page is the same on both sides; outside, the narrator is given one sentence more and the pick-up is refused | s4a_2 case 2 |
| A chalk door drawn by the test beside barred doors and crossed inward; another crossed outward from the cellar | The doors stay barred and the staff stays. Inside, the staff is listed and taken. Outward, the traveller stands at the doors and travels | s4a_2 cases 3, 4 |
| A travel command, a road that forks, a walk to a sight seen before and a search for somewhere new, from behind doors barred from within | Each refused with the stopped walk's line, a `closed` row and no minute passed. After the pick-up one travel command goes | s4a_2 case 5 |
| The same with a coal chute known and usable; with one not known; with one blocked, then cleared by an act | Goes; refused; refused, then goes | s4a_2 cases 6, 9 |
| The pack is full when the staff that bars the way out is wanted back | The staff and the bar stay and travel is refused; after one thing is dropped the staff is taken and travel goes | s4a_2 case 7 |
| A character with neither ability, shut in from the other side | Refused: travel, the walk to the doors, the pick-up, an act on the doors, a search for somewhere new, travel from a part named into being, travel after four days (the last two from that part, behind the doors). It goes once the other character takes the staff | s4a_2 case 8 |
| The same, and the character in the cellar names a spring there, at the cellar's own depth, walks to it and tries | The spring is inside the doors: the doors' line ends "Barred from the other side." and nothing is listed on the ground; the pick-up is refused ("Nothing of that kind is within your reach here."); travel is refused ("The way through the doors is barred from the other side.", a `closed` row, no minute passed) | s4a_3 |
| Two plain staffs, one keeping the doors barred and one at the barrel, in either order; "I take the quarterstaff at the barrel"; then, on a fresh map, "I take the quarterstaff" and "I take the cup at the barrel" | The barrel staff is taken and the doors stay barred, whichever is listed first; "the quarterstaff" alone also takes the one at the barrel, the other holding the doors; with no cup, nothing is taken, the barrel staff being gone by then (R3b plays it with the staff there) | s4a_4 A |
| One torch of a pile of five placed to keep a dark tunnel lit; "I take the torches"; "I take the torch at the old tunnel" | "Now at the old tunnel: torch.", and four keep their id, place and minute in the open; then the four are taken, not the one that holds; then that one, and "No longer lit: the old tunnel. Dark again: the old tunnel." | s4a_4 B |
| A broken pole put through the handles; then leaned there; then mended where it lies | Refused before anything moves; the lean goes ("Now at the doors: the boat pole."); mended, it bars nothing | s4a_4 C |
| Doors barred from outside and a chute nobody has found between the cellar and a yard: "I go to the yard" from the cellar; travel; then the chute found | Refused at the doors ("The way through the doors is barred from the other side."); travel refused with the same line; once the chute is found, the walk goes | s4a_4 D |
| A loose pole chosen; it ends and another is made under the same ref; the choice carried out | The same ref, instance numbers 1 and 2; the move takes nothing ("gone") and the new pole stays | s4a_4 E |
| Doors with nothing beyond them, barred by a placing | Refused: nothing lies beyond | s4a_4 F |
| A loose torch and a full pack: "I take the torch." | "No room in your pack, so you leave the torch where it lies."; the torch still lies there, a loose thing | s4a_4 G |
| One staff keeping the doors barred (no end) and lit (eight hours), the causes attached in either order | Kept without end both ways: ten days on it has not aged | s4a_4 H |
| “I set down the lamp”, blank reader item, with only raw griffon down in the pack | The down stays put. The step never supplied its complete own name (D9). | s4a_5 R1 reproduced the old wrong drop. Test the corrected fallback on B4 and its ordinary B5 caller. |
| One torch, then two, taken from one box lot into a full pack | Two piles, each under an id of its own (on the branch as it is they share the lot's id: measured by a probe not kept here) | s4a_5 R2 |
| A brace through the handles and a spare leaning at the same doors, in either order, each phrase on a fresh map: "I take the quarterstaff"; "I take the quarterstaff from the handles" | The spare is taken and the doors stay barred; the brace is taken while the spare lies there, and "No longer barred: the doors." | s4a_5 R3 |
| A staff barring the doors and one at the barrel, in either order: "I take the cup at the barrel", then "I take the quarterstaff" | Nothing taken, then the barrel staff; the doors stay barred | s4a_5 R3b |
| Two staffs that hold nothing, at the doors and at the barrel; "I take the quarterstaff"; "I take the quarterstaff at the barrel" | "Which one: the ash quarterstaff at the doors, or the ash quarterstaff at the barrel?", nothing taken; then the one at the barrel | s4a_5 R3 |
| Salt, a lantern and a staff, each put to keep a dark tunnel lit | Salt and the staff refused before anything moves; the lantern lights it | s4a_5 R5 |
| A line of two steps, a pick-up that stands and a drop of a thing not held, with its passage lost | The receipt and the refusal, no stand-in line | s4a_5 R8 |
| Nothing kept shut; then the doors plainly blocked | Travel goes, as today | s4a_2 case 10 |
| A helper of these tests, called after each operation they play: every cause on every part of the place that has not run out by its hours passes `stands`, but for the rows above that leave a dead record on purpose | A cause left behind by a writer that forgot it | `[not run]`: to be written |

**The project's suite on the scratch build of 4a alone `[suite]`:** 930 of 948 test files
pass, and the 18 that fail are the same 18 that fail on the scratch build of B1 to B5. So 4a breaks no test
that B1 to B5 had not already. One limit: the tests that replay a kept recording fail on both builds, at the
data key or at a page where B2 and B5 put a receipt, so what the recordings show row by row after a re-stamp
is not known from this run. The suite was run again after each change to the scratch code, fifteen times in all, the
last after the corrections a review handoff turned up (2026-12-04), and gave the same 18 each time but twice. In one
run a nineteenth file failed, `town_memory_484`, on a comparison of two timings; run alone on the same copy it
passed three times, and it passed in the full run after. In one, two tests of switched-off pilots failed on the key
the review's first change used for the instance number; it has a key of its own now
(`73_first_unfamiliar_action/SUITE.md`). Every change of the scratch code before the review's was run with the
scripts, and the last of them, two one-line changes, with the tests nearest them only (19 and 11 test files, all
passing); the review's changes were run with the whole suite on both builds: 930 of 948 on 4a alone and 925 on stage
4 whole, failing the very files they failed before; and so were the handoff's, with the same result on both builds.
Of the 18, five are mended on the branch since (f871) and three fail only in a scratch folder; the other ten wait on
the counts and the re-stamp a real build makes, so a build of 4a on the branch is expected to end with every file
passing `[expected]`.

**The form of these tests.** In 4a the act cannot reach the placing, so each row above is written as a test that
calls `place`. Only the rows marked `s4a_1` to `s4a_4` ran in that form.
The rows marked only E or W ran through the act's
path with the stand-in's ruling: the engine code they reach is the same, but as tests of 4a they are `[not run]`.

**Existing tests whose numbers change in 4a `[not run: the scratch copy changed no test]`.** As B5 does for `drop`
(4.6): the finder census falls by the finder calls that leave `on_pick_up`; `"pick_up"` joins `MOVED`; the fence's
`THING_EXEMPT` loses the entries for the writes `on_pick_up` no longer makes; and `actor_632`'s count of
`self.player` falls by what leaves the handler. Each number is the one its test counts when the build is made.
Whether `line_patterns_648` or `intent_fields_646` moves was not seen: the builder runs both. The builder also
makes, by search, the list of test files that play a pick-up (about twenty under `tools/sim`) and reads each;
`objects_592` is the one the rehearsal's first pick-up failed.

**Not rehearsed:** "go deeper" from a part whose way is shut; a thing hidden while it keeps a state; a fight at
barred doors; a doorway between two places (a house and its street), which this design does not cover; the
startup check of the new data (8.2); a thing ageing after its state ran out (8.6); the pilot's private refusal in
the pick-up with the pilot on (8.7); a thing whose recorded part is gone (8.3: it counts as lying in the open
place); a part collapsing while a thing keeps it lit, and a blockage cleared beside a kept bar (8.4). Not traced:
whether the passage an act asks for on its own turn already lists a thing at the part the act just moved it to.

### 8.14 Every existing code path, checked against these rules

**Why this table.** Four blind reads each found a fault of one shape: an existing code path meets a kept state, or
a thing's place, and this section had not said what happens. Reading by scenario finds such paths one at a time.
So the branch's own code was surveyed for all of them at once, read only: every path that reads or writes a
part's states (51 rows), every path that lists, moves, changes, makes or removes a thing lying in a place (78), and
every path that changes or reads where a character stands (58). The three surveys, with file and line for each
row, are `72_engine_plan/PATHS_PARTS.md`, `PATHS_THINGS.md` and `PATHS_STANDING.md`. Sections 8.1 to 8.13 had
named about 60 of the 187 rows. The judgment of each row against the rules is the author's `[mine]`; the surveys'
own analysis is a reading of code, and nothing in it was run but what is marked `[run]`.

**Four facts of today's code that the judgment leans on `[read: PATHS_STANDING.md, facts F1 to F11]`.**

- Only two functions write where a character stands inside a place: `arrive_parts` (on entering a place) and
  `reach_part` (called by `walk_to_part` and by the chalk door). Arrival puts a character at the place's entry
  part, which lies at depth 0, so nobody arrives behind a way a thing keeps shut.
- **In a place that has parts, a character who has entered it always stands at a part.** A character with no spot
  stands in a place that has no parts. So "the open place" of 8.3 is where things with no recorded part lie; the
  rows of 8.3 for a character standing there came from tests that emptied the spot by hand. (One writer,
  `stand_on_map`, changes a location and leaves the spot as it was; such a spot is no part of the new place and
  reads as the open place.)
- People and companions have no spot. A companion can have a station, written in one place only, the chalk door.
- No player or person acts on a thing outside the player's own turn: nothing picks up, moves, breaks or opens
  anything then. The world itself does two things: its loot events leave an item at a place, and things fade.
  No code makes a part "gone".

**Fixed in stage 4a by this check, typed into the scratch copy and run.**

| What the survey found | What 4a now does | Where | Run |
|---|---|---|---|
| Two ordinary paths leave an item on the ground for a character without going through the mover (a third, `engine/purchase_writes.py`, went with f1086): what a full pack leaves (`to_pack`, about thirty callers), and a find at a road stop (`scenes/road_actions.py`). With no position such a thing counted as lying in the open place, so a character inside a barred way could not see what their own pack had just left | Each passes the position of where that character stands. A loot event of the world has no character, and its drop lies in the open place | 8.5 | s4a_1 part 12 |
| `now_of` with no store fell back to the current actor's store, and the text said it could not fail. It raises when no actor is bound | The two callers in play that passed no store pass it: `engine/battlefield_builder.py` and `engine/road_rescue.py` | 8.4, 8.11 | The suite |
| A part is saved whole, from whatever copy the code holds. `place` read the part, then moved the thing, then attached the cause to its first copy. If the move itself took a cause off that same part (a staff that already bars the doors is slid again), the first copy wrote the dead record back | `place` reads the part again after the move and before it attaches the cause. The rule for every writer: read a part afresh after any call that may have changed it (the mover, `released`) | 8.8 | s4a_1 part 13 |

**Rows that need nothing.** The rule already gives the right answer, or the path does not meet a kept state.

| Path | Why nothing is needed |
|---|---|
| `arrive_parts`; waking in the place one died in; loading a save | Entry parts are at depth 0; a spot that is kept is where the character already stood |
| `stand_on_map`, the one writer of a location that leaves the spot alone | A spot that is no part of this place counts as the open place (8.3) |
| `search_part`, hazards, signs, inspection of the part stood at | They act on the part the character stands at. A bar shuts the way across a part, not the part |
| `features.register`, `ensure`, `grow`, `adopt`: making parts | A new part has a new ref; no cause is copied or overwritten. A part named from a part inside a barred way is linked to it and lies at its depth or deeper, so it is inside too (8.3, `inside`) `[run: s4a_3]` |
| Backups, migrations and copies of a save | The whole database is copied: a cause and its thing travel together |
| A part's "lit", "dark", "fouled" and "marked" | None of them shuts a way or changes what a character may do. They are told, and a later change may undo them |
| The other writers that save a part from a copy read earlier in the same handler (`features.change`, `reach_part`, a hazard met, a search, an inspection) | Each reads the part and saves it within one step in which no placing is made and no thing is moved. In an act, `apply` reads the part again for each change |
| A fight, a flight from one, being knocked out | They write no position. Fighters stand in zones, not parts (but see the next table for how the zones are built) |
| A road stop taken away with what lies in it | Its ground entries, its things and any cause on its parts are left behind in the save, and its id is never read again |
| A thing removed without `released` by a path the pick-up no longer uses (`inv.pick_up` and `take_object` on the trial path, a faded thing) | The cause stops at once, because `stands` reads where the thing is. Only the line that says so is missing, and the record is left dead |
| The list of the parts of a place, sent to every character | Knowing that a part exists is not crossing to it |

**Rows to settle before stage 4b. None can be reached in play during 4a,** because nothing in play makes a kept
state until 4b. Once a player can bar a door, each of these would ignore the bar. They are part of what 4b needs
(9.5), beside the model's reading. The rule proposed for all of them is the one 4a already uses, asked in two
forms: **whatever moves someone to a part asks `route`; whatever lists, hands over or uses a thing asks
`gets_to`** `[proposed; not run]`.

| Path, as it is today (it runs for every player unless said) | What it would do at doors a thing keeps barred | Proposed |
|---|---|---|
| `party_post` (`scenes/party_actions.py`): "I post my companion at the cellar" | Accepts a post at a part behind the bar | Refuse a post the character could not walk to: `route` |
| `battlefield_builder.for_opening`: a fight's zones are chained along the parts' links; a thing tagged "cover" at a part gives the part cover | Zones run across the bar to an ally posted behind it; cover is counted from the far side | Chain zones only along ways no thing keeps shut; count cover only for a thing the character is with. With the store passed, a kept bar already makes its part "narrow" |
| `go_deeper`; and `adopt` of a kind that lies deeper, named while standing at the barred part | Grows a new part behind the bar, then the walk to it is refused | Ask `route` to the part before growing beyond it |
| `quarry_flight`: a fleeing creature's next part; the hunter's bearing words | The creature flees across the bar; the bearing says "toward the cellar" | The flight picks only a part `route` allows. The bearing is left: it is a direction, not a walk |
| `maybe_encounter`, `watch_group` | Time passes, or a roll is made, and then the walk is refused | Ask `route` before the time and the roll |
| The act's own move of a lying thing (`engine/act.py`) | Moves a thing to any known part, across the bar too | Replaced in 4b by the check of 9.1, which asks `gets_to` of the part |
| `kit_held`, `_to_make` (`engine/act.py`): is a tool "to hand" for an act | A tool lying across the bar counts as to hand | Read through `within_reach` |
| The place's `marks`: the words of a thing a ruling made are kept on the place and sent to every narrator request whole | A marked thing put behind the bar is still told to a character outside | The placing unmarks the thing it puts somewhere, so that the list filtered by side tells it |
| `work_actions` (harvest or pick up), `ordinary_inspection_subject` | They read every thing in the place | Read through `ground_here` and `within_reach` |
| `material_declaration`: a condition "if the doors are reachable". Not for every player: it is reached only under trial flags that ship off (`DND_INVESTIGATION_EVIDENCE` among them) | True for a part behind the bar | Ask `route` as well as `open_now`, if the trial is kept |
| `road_rescue.native_effect_fits` (trial 62's road code) | With the store passed it sees a kept bar as a state that "opened" could undo, and lets the act through; the guard of 8.4 then refuses it | Ask `plain_now` there: only a plain state can be undone |
| An act's "closed" access (`act.feature_state`) | Writes a plain "barred" with no end beside the kept one; after the thing is taken the doors are still barred | D25 |
| Talking to the people of the place (`walk_over`, `go_to_person`); sleepers and captives | People have no spot: anyone present can be talked to from any part, across a bar too. A sleeper or a captive is reached only from the very part they fell at | Left as today: people off the page do not obey a bar (section 7). `walk_over` (to someone present) gets no check. `go_to_person` to another place of the town goes through `travel_route`, and since the ruling of 8.15 it meets the departure check there |
| Authored places: every part but the entry lies at depth 1 (`engine/features.py:363`) | A part other than the entry that leads only to parts at its own depth has no far side, so a bar on it is refused (8.8). The entry, at depth 0, can be barred | Give authored parts depths, or links that say which way is in, before 4b lets a player bar an authored door |

**Ruled by the owner on 2026-12-04.** Three rows of this table were choices a player would feel, and were the
owner's. They are ruled (11.1, items 16 to 18), specified in 8.15, and built with stage 4a `[run: s4a_2]`.

| Path | The ruling | What is built |
|---|---|---|
| The Chalk Door gift (`cross_chalk_door`, `crossings.send_companion`), which reaches a part with no walk | It stays another way in. The bar stands, the staff stays, and reach is decided once the traveller is across. The gift's own restrictions are kept | Nothing: today's code already does this |
| Leaving the place (`enter` and its callers), which no code stopped from behind a bar | Ordinary travel needs a way out the character knows and can use. A Word of Recall and the other relocations keep their own rules | `way_out` and `stopped_leaving`, asked in three places before any time passes |
| The detect-magic ability (`engine/magic_sense.py`), which names every magic item on the ground on either side | It senses through a bar as today. That tells the thing is there, not what it touches, and not that it can be taken | `sources` unchanged; `apart`, and one sentence for the narrator |

The check that came with the second ruling showed one thing more for the owner: a character shut in from the
other side has no way out by ordinary play (8.15; 11.3, D41).

**Switched-off pilots and trials.** These were present in the original 4a rehearsal. D36 removes their pilot paths before B5. Verify their absence at the 4a gate. The historical switches were
`[read]`:

- the contract pilot (taken out by f962, 2026-12-24; `DND_ACTION_CONTRACT_PILOT`; `scenes/contract_physical.py`, `scenes/contract_ruling.py`): it
  sets a thing's state by its own road, and it checks what `objects.take`, `drop` and `change` wrote against its
  own account of them, which 8.4 and 8.5 change;
- the physical placement pilot (taken out by f984, 2026-12-25; `DND_PHYSICAL_PLACEMENT`; `engine/physical_placement.py`,
  `scenes/placement_play.py`) and the sealed folio (taken out by f1049, 2026-12-26;
  `DND_DECLARATION_READING`; `engine/folio_seal.py`);
- markers (taken out by f1151; its setting in `data/rules/objects.yaml` by f1175; `engine/markers.py`);
- registered openings (taken out by f1085; `DND_REGISTERED_OPENING`), whose refusal at kept doors would be silent;
- the deed-first and prepared-offer trials (taken out by f985; `DND_DEED_FIRST_TRIAL`, `DND_PREPARED_OFFER_TRIAL`;
  `scenes/deed_first.py`), whose page would call a barred way open. `engine/deed_marks.py`, which ran for every
  player on arrival and did nothing without the trial's data, went with them;
- improvised effect choices (taken out by f1174; `DND_IMPROVISED_EFFECT_CHOICES`; `engine/world_improv.py`), which would write a
  plain "blocked" beside a kept bar and whose check for a stale offer reads only plain states;
- lodging agreements (taken out by f1030, 2026-12-25; `DND_LODGING_AGREEMENTS`);
- and five trial readers that list every thing in a place.

Three of them test reach by "the thing's part is the part I stand at", which disagrees with 8.3 once every thing
set down has a part.

**What this check does not show.** It is a survey by reading, by three helpers, of the folders `engine`, `scenes`,
`npc`, `services`, `storage`, `core`, `llm` and `ui`. The helpers named what they did not read: the road journey's
code in full, `engine/movement.py`, the dungeon scene, nineteen of the field abilities, and some trial flags. A
path they missed is still possible.

### 8.15 Three rulings of 2026-12-04: the Chalk Door, leaving, and magic sensed across a bar

For departure, amendment 4a-2 applies D42 to the December 4 cases below. A shorter barred exit stops travel until the player names a usable way round. The known exit and physical reach checks still apply.

Three rows of 8.14 were the owner's to settle. They are ruled `[owner, 2026-12-04]`; the owner's words are in
11.1, items 16 to 18 (they were D38, D39 and D40 of 11.3). This section is what a builder builds from them, with
one cellar carried through all three `[run: s4a_2]`.

**When it is built: with stage 4a.** It is engine code, and it is tested as 4a tests everything, by a test that
supplies the placing. In play it changes nothing before 4b. The check and the sentence below are asked every
time, and where no thing keeps a way shut they give today's answer: `way_out` says yes and `apart` is empty.
Nothing in play makes a kept state until 4b.

**The cellar.** One place with three parts: the doors (depth 0), the wine cellar behind them (depth 1, linked to
the doors) and, in some cases, a coal chute (depth 0, linked to the cellar). A wall beside the doors has the
cellar beyond it (the doors' `data["walls"]`). The staff is a magic one. One and Two are two characters, each in a
scene of their own. Every bar is made by a placing the test supplies. A chalk door is staged the same way: the
test draws it with `crossings.draw`, and the ability's own gate, cost and casting are not played. A line the game
shows as a note is quoted here without the square brackets the second character's page puts round it.

#### The Chalk Door: an alternate passage (was D38)

**No code changes.** Today's code already gives the ruling, and a builder leaves it alone
`[read: engine/crossings.py, scenes/field_actions.py; run: s4a_2, cases 3 and 4]`:

- `crossings._blocking` asks `features.open_now` of the part beyond the wall. In stage 4a `open_now` reads only
  the plain states of that part (8.4, `obstruction`). A bar a thing keeps shuts the way across the doors. It does
  not shut the cellar, and it does not shut the doors as a part to stand at. So a wall with the cellar beyond it
  may be opened while the doors are barred, and so may a wall with the barred doors beyond it.
- `cross_chalk_door` puts the traveller at the far part with `reach_part` when that part is in the same place
  (when the wall leads to another place it calls `enter`). It does not call `walk_to_part`, so `route` is not
  asked. That is now by ruling, and not an oversight.
- Nothing in the crossing touches the staff or the cause. The doors stay barred and the staff stays where it is.
- Once across, the traveller stands in the cellar, and the one rule of reach (8.3, `gets_to`) says what they are
  with. The staff on the far face is then seen and can be taken by the ordinary pick-up.

**The gift's restrictions, all kept as they are `[read]`.** Not in a fight, in a dungeon or on the road. A warded
wall refuses ("A ward on this wall holds the chalk outline shut."). A wall whose far part is gone is no wall. A
far part that is not open in itself (a plain state that shuts, the tide, a closed part that opens and shuts)
refuses with that part's own reason. A place holds at most 48 chalk doors, and a door lasts 15 minutes. While it
lasts, a character standing at either end may cross it, the one who drew it or another.

**A companion sent through** (`crossings.send_companion`) is stationed beyond the wall as today. A companion has
no spot and acts on no thing (8.14), so no rule of this section reads them.

#### Leaving the place: ordinary travel needs a usable way out (was D39)

**The rule.** A character who sets out from a place by ordinary travel must be able to walk out of it. They can
when some part that joins the open place can be reached from the part they stand at, through parts they know,
without crossing a way that a thing keeps shut, and that part is open in itself (or is the part they already stand
at). When they cannot, the travel is refused with the line a stopped walk shows (8.9), before any time passes and
before any roll of the road.

```
# engine/features.py  (NEW)
way_out(store, place_id, minute, spot) -> (ok, the part whose way stops them (its record, not its ref), or none)
    parts, edges = _graph(store, place_id)                                   # 8.3
    shut = { ref of each part e that has causes and for which way_shut(store, e, minute) is not empty }
    s = spot if spot is a part of this place else HUB
    if shut is empty or s == HUB: return (true, none)        # nothing kept shut, or no part stood at: as today

    stopped(a, b): the record parts[x] of the part x of (a, b), in either order, with x in shut and the other in
                   beyond(parts, parts[x]); or none
                                                             # the same test as route's (8.3)
    seen = {s};  todo = [s];  first = none
    while todo is not empty:
        a = take the first of todo
        if HUB is in edges[a] and (a == s or open_now(parts[a], minute) is open):
            return (true, none)                              # a is a way out
        for b in sorted(edges[a]), leaving out HUB and what is in seen:
            why = stopped(a, b)
            if why is not none: first = first or why;  continue      # that way is kept shut
            if parts[b].state == "unseen": continue                  # a part they do not know of
            add b to seen and to the end of todo
    if first is not none: return (false, first)
    return (true, none)                                      # the links name no kept-shut way before them: as today

# scenes/part_actions.py  (NEW)
stopped_leaving(self) -> bool
    me = self.player_of(self.acting)
    ok, part = features.way_out(self.store, me.location, self.minutes, me.spot or "")
    if ok: return false
    why = features.blocked_line(self, self.acting, ("way", part))             # 8.9: the words their side can know
    console.note(why)
    ledger.add("closed", of=self.acting, ref=part.ref, say=why)                # the row a stopped walk writes
    self.halted = true
    return true
```

**How it differs from `route`, and why `[mine]`.** A walk takes only a shortest way (8.3, D17). Leaving takes any
way, however long: the owner's words are that a known, usable coal chute "gives the player another way to leave".
"Known" is read as: no part stepped to on the way is still `unseen` (the part stood at is not asked). "Usable"
is read as: no way a thing keeps shut is crossed, and the part that joins the open place is open in itself. A
spot that names a part that is gone reads as no spot, since `_graph` leaves such a part out. Whether leaving
should take any way, or only a shortest as a walk does, is put to the owner (11.3, D42).

**Where it is asked: three places, each before anything is charged `[run: s4a_2, case 5]`.**

| Where | The check added (an `if` and its `return`) | What it covers |
|---|---|---|
| `scenes/world.py`, `travel_route`, its first statement | `if not already and self.stopped_leaving(): return` | Every journey that sets out: a place named in a typed move (`on_move`), walking to someone elsewhere in the town (`go_to_person`, and the two calls in `prepare_talk` and `on_talk`), a road with one branch (`leave_by`), and a sight seen before (`go_landmark`, which makes its stop before this call and takes it away again when the walk did not arrive, as today: a refusal leaves no stop, run in case 5) |
| `scenes/exit_actions.py`, `leave_by`, before `fork = gp["fork_minutes"]` | `if self.stopped_leaving(): return` | A road that forks. The walk to the fork (`fork_walk`) charges time and rolls the road's events before `travel_route` is reached, so the check stands in front of it |
| `scenes/explore_actions.py`, `on_explore`, after `explore_parts` has said the search is not inside the place | `if self.stopped_leaving(): return` | Looking for somewhere new beyond the place |

`travel_route` is also called with a stretch already walked (`already`, from `leave_by` after the fork and from
`on_answer_fork` on a later turn). The character set out earlier and was asked then, so the check is skipped
whenever `already` is not 0. A fork of no length passes 0, is asked again, and gets the same answer. A bar made
in the place between the fork's question and its answer is not asked about: the character set out when the
walk to the fork began `[mine; not run]`.

**The two panes.** The road pane's command (`goroad_click`, `scenes/exit_actions.py`) and the places pane's
(`places_click`, `scenes/world.py`) call `leave_by` or `walk_to`, then clear `halted` and write the road's
result facts whether or not the character set out. After a refused departure those facts say the character is
where they started, which is true, and the refusal's note is already on the page. Left as today `[read; not
run]`.

**Where it is not asked `[read: PATHS_STANDING.md, P17 to P20]`.** The owner: "Put the physical check in ordinary
departure, since the shared arrival function also serves recall and other relocations." So `enter` is not changed,
and these keep their own rules: a Word of Recall (`field_word_of_recall`); a chalk door into another place; a knock
that lets a character in elsewhere (`engine/invitations.py`); waking after a death (`threshold`); the two escorts
of the Orenna story (`scenes/orenna_actions.py`); a save's first opening; and `stand_on_map`, which moves a
character whose place has left the map (8.14). Naming the two escorts here is the author's reading of "other
relocations" `[mine]`; it is put to the owner as D43.

**Where the map does not say, travel is as today** `[owner]`. That is three cases in `way_out`: nothing in the
place keeps a way shut; the character has no spot, or a spot that is no part of this place; and the search ends
without a way out and without having met a way that a thing keeps shut.

**A part that is plainly shut does not stop travel, as today.** With the doors blocked by nothing a thing keeps,
"I go to the doors" is refused and "I travel to the guild house" goes `[run: s4a_2, case 10]`. That is today's
game, and it is the same question the owner left open as D16; the ruling speaks of bars, so it is left. A plainly
blocked part counts against leaving only as a way out that is not usable, and only where a bar is also in the way
(case 9).

#### Magic sensed across a bar (was D40)

**The player's side does not change.** `magic_sense.sources` is left exactly as it is: it names every magic item
on the ground of the place, "the {name} on the ground", on either side of a bar. It must not be moved onto
`ground_here`. This is the one list of 8.9 that is not filtered by side, and it is so by ruling.

**What the sense tells, and what it does not `[run: s4a_2, case 2]`.** That the staff is there. Not that it runs
through the handles: the doors' line for that character still ends "Barred from the other side.", and no list
names the staff as what keeps them. Not that it can be taken: the pick-up is refused as in 8.9. The engine has one
kind of further evidence, which is to be with the staff (8.3) `[mine]`.

**The narrator is given the same distinction.** A field ability's handler returns what the narrator is given
(`field_apply`). For each magic thing on the ground that the character senses and is not with, one sentence is
added to that return, and only there. The line the player reads is not changed.

```
# engine/magic_sense.py  (NEW)
apart(ws, actor_id) -> list of str
    if ws.player_of(actor_id) is in a dungeon or on the road (its delve or road): return []
    return [ objects.name_of(r.name) for r in holding.reach(ws, actor_id, ("ground",))     # "the ash quarterstaff" (8.8)
             if carries_magic(r.thing) and not holding.in_view(ws, actor_id, r) ]

# scenes/field_actions.py, field_detect_magic: today it ends `console.note(result); return result`
    console.note(result)                                    # unchanged: what the player reads
    for name in magic_sense.apart(self, self.acting):
        result = result + " " + held.sensed with {what} = holding.cap(name)
    return result

# engine/holding.py  (NEW)
cap(text) = text with its first letter made a capital: "the ash quarterstaff" -> "The ash quarterstaff" (the {What}
            of 8.8)

# data/rules/features.yaml, block `held`: one line more
sensed: "{what} is sensed, not seen: they do not know just where it lies or what it touches, and cannot reach it
         from where they stand."
```

| | Two, outside the doors | One, in the cellar with the staff |
|---|---|---|
| The page | "You sense magic coming from the ash quarterstaff on the ground." | The same |
| The narrator is given | That line, then: "The ash quarterstaff is sensed, not seen: they do not know just where it lies or what it touches, and cannot reach it from where they stand." | That line alone |
| The doors' line in their lists | "Barred from the other side." | "Barred: the ash quarterstaff keeps it so." |
| LYING ON THE GROUND HERE | The staff is absent | "ash quarterstaff (at the doors)" |
| "I take the quarterstaff." | "Nothing of that kind is within your reach here." | It is taken (played in case 5) |

The sentence states what the engine knows. It is not a rule of writing. Whether the real narrator keeps to it is
`[unmeasured]`; the words are new and the owner reads them first (appendix A, D21). One weakness is left as it
is, by the ruling's "current level of detail": the player's line says "on the ground" for a thing that lies out
of sight.

#### The cellar, case by case `[run: s4a_2]`

| Case | What is played | What happens |
|---|---|---|
| 1 | One, in the cellar, slides the staff through the handles. Two stands outside, at the doors | "Left at the doors: ash quarterstaff." "Barred: the doors. The ash quarterstaff keeps it so." The staff lies at the doors' far face |
| 2 | Two senses magic, then tries to take the staff. One senses magic | The table above |
| 3 | Two draws a chalk door on the wall toward the cellar and steps through | "Lea stepped through the chalk door into the wine cellar." The doors are still barred and the staff has not moved. Two's lists now show the staff and what it keeps. Two takes it: "Now in the pack: ash quarterstaff." "No longer barred: the doors." |
| 4 | The other way: One bars the doors from outside. Two is in the cellar, and a chalk door is drawn on the wall toward the doors | Two's travel is refused first. The crossing puts Two at the doors ("... into the doors.", today's words). The doors stay barred. Two's travel then goes: a character whose spot is the doors stands outside them, at a part that joins the open place |
| 5 | One, in the cellar, has barred the doors from within. No other way out. One types a travel command, takes a road that forks, walks back to a sight seen before, and looks for somewhere new | Each is refused with "The way through the doors is barred. The ash quarterstaff keeps it so.", a `closed` row, and no minute passed; the refused walk to the sight leaves the map with as many places as before. One takes the staff ("No longer barred: the doors.") and one travel command then goes: 5 minutes |
| 6 | The same, with a coal chute One knows and can use | One travel command goes. The staff still bars the doors behind them |
| 7 | As 5, with One's pack full | The pick-up: "No room in your pack, so you leave ash quarterstaff where it lies." The bar stands and travel is still refused. One drops a dagger, takes the staff, and travels |
| 8 | One bars the doors from outside. Two is in the cellar and has neither ability | See the next table, last row |
| 9 | As 8, with a coal chute Two does not know of; then with one Two knows of that is blocked by crates | Unknown: travel refused. Blocked: travel refused; the walk to the chute refused ("The way to the coal chute is blocked; it should be passable again in about 24 hours."); an act clears it ("The coal chute is cleared now."); travel goes, the doors still barred |
| 10 | Nothing kept shut. Then the doors plainly blocked, with no thing keeping them | Travel goes both times, as today. The walk to the blocked doors is refused |

#### What a character with neither ability can do when the only known way out is shut

The owner asked for this so that any risk of stranding a player is seen before release.

| The way out is | What they can do `[run: s4a_2]` |
|---|---|
| Barred by a thing on their own side: they put it there, or came round to it | Take it, then travel: two lines (case 5). With a full pack, drop one thing first (case 7) |
| Barred, and they know a second way out that is open | Travel at once (case 6) |
| Barred, and the second way out is plainly blocked | Clear it with an act, where the ruling allows it (case 9). Or wait: the blockage of the run was to pass in 24 hours `[read in its line; the wait was not played]` |
| Barred from the other side, with no second way out they know | **Nothing that gets them out.** Travel, the walk to the doors, the pick-up, an act that forces the doors ("Your action could not be settled. Nothing was spent or moved."), a search for somewhere new, and four days of waiting all leave them behind the doors (case 8). A part they name beside the cellar, at its depth, is behind the doors as the cellar is: from "the cold spring" the pick-up and travel are refused too (`s4a_3`). They leave when someone on the other side takes the thing away (played: One takes the staff, and Two's travel goes), or by an ability |

**Two reasons the last row is as hard as it is.**

- *A way out the narrator names is not a way out.* A part named into being (`features.adopt`) is linked to the
  part the character stands at and lies at its depth or deeper. Named from behind a bar, it never joins the open
  place, and it is inside the bar as the part it was named from is (8.3). In the run a "coal hatch" named in
  the cellar was kept at depth 2; Two walked to it, and travel was still refused `[run: case 8]`. A spring named
  there lies at the cellar's own depth. Until `inside` followed links sideways it counted as outside the doors,
  and from it Two took the staff and travelled; now both are refused `[run: s4a_3; read: features.adopt,
  _graph]`. The page can say a chute climbs to the yard while the engine holds a dead end.
- *A bar cannot be forced.* While a thing keeps a way shut, every act that would open it is refused whole (8.4),
  from either side. Taking the thing away is the only ending a character can cause, and from the other side they
  cannot reach it. Dying gets them out only by where they last rested: a character whose last rest was in this
  place wakes at the part where they stood, and one who last rested elsewhere, or never rested, wakes outside
  `[read: PATHS_STANDING.md, P20; not run]`.

**How a character comes to be on the wrong side `[mine, from the facts of 8.14]`.**

- *In stage 4a:* never, in play. Nothing in play makes a bar.
- *In stage 4b, with one player:* only by their own doing, and not in one step. The placing puts a thing at the
  face its owner stands at, so they are with it. To be shut in they must reach the other side by a way that does
  not pass the bar, and that way must then shut for good: a second way in that is later blocked with no end and
  that no ruling lets them clear. No person, companion or creature acts on things, so nobody else can bar a door
  on them or take a staff away.
- *Losing a thing, in stage 4b with one player:* one step. A character who bars the doors from within and then
  leaves by a way that ignores the bar (a Word of Recall to an eligible town, by its own rules; a chalk door to
  another place; or a death that wakes them elsewhere) leaves the staff behind the doors and the doors barred. With
  no second way in and no Chalk Door, nobody can reach the staff again, and while it keeps the bar it does not age
  (D20), so the cellar stays shut to everyone for good `[mine, from 8.6 and the rulings; not run]`.
- *With two players in one place:* one ordinary action. One bars the doors from outside while Two is in the
  cellar, and walks away. Two can do nothing until One comes back.

So the ruling adds no risk to stage 4a. To stage 4b as a game for one player it adds a narrow risk of being shut
in and a plain one of losing a thing and a room; to the party work, a plain risk of both. What to do about it is
the owner's (11.3, D41): leave it, or let a barred way be forced by a judged and rolled attempt. The second is
nearer the method's own words (freeing a hold is the player's attempt, judged, rolled and checked) and is not
designed.

**Not played for this section:** the Chalk Door ability itself, cast by a character who has it; a companion sent
through a chalk door beside a bar; a chalk door into another
place from behind a bar; a Word of Recall, a knock and a death from behind a bar (they are unchanged code, read
and not run); a wait that lets a blockage pass; the fork walked first and the road chosen on a later turn; any of
it with the real model.

---

## 9. Stage 4b: the same, for an ordinary player

**What 4b is.** A typed line is read by the real reader, ruled by the real model, checked by the engine, and
carried through `placing.place` to the page. **Only then does the new placing reach players** `[owner]`.

**Status. Not ready to build.** The interface between a ruling and the placing is designed, and the engine's half
of it was played in the scratch copy with the stand-in giving the rulings. The safeguard of intent is **not
designed** beyond what the engine can check by names. Nothing here was measured with a model.

### 9.1 The interface: what 4b adds between a ruling and `place`

4a ends with `placing.place` and no caller. 4b adds the way from a model's ruling to it. These are the pieces, as
they ran in the scratch build of stage 4 whole `[run]`:

```
# llm/contracts.py: ActChange gains one field
    held_by: str = ""        # the code of the thing that keeps this state in place, when one does
  The two checks of a ruling's codes read it (the map from a model's code to the engine's, and the check that
  every code a ruling uses was offered).

# engine/act.py
  the grammar the model writes against (`shape`) offers `held_by` on a change of state: one of the codes of the
      loose things and items offered; on any other change it must be ""          [suite: act_grammar_606]
  the three places a kept ruling's codes are turned into records and back (_named, _to_refs, _from_refs) carry it
  the request lists the gear the typed line speaks of: targets.targets_for(ws, actor_id, text)

# data/rules/changes.yaml: the kind of target `item` is added, and `moved` may land on it

# engine/targets.py, targets_for(ws, actor_id, line=""): gear is offered with a code when the line names it
    spoken = holding.words(line)
    for r in holding.reach(ws, actor_id, ("worn", "pack", "ground")), when spoken is not empty:
        if spoken shares no word with words(r.name) | words(r.extra): skip it
        if r lies on the ground and the character is not with it (gets_to): skip it
        offer it: code "i<k>", kind "item", ref "item:<store>:<id>",
                  line "<name> (worn, <slot> | in your pack | on the ground | on the ground, at <part>)"
                  # the slot is written with its underscore turned to a space: "worn, main hand"
                  state signature: _state(its store, and its part, face and placed when it lies on the ground)

# engine/placing.py: the door. Called once for each change of a ruling whose target exists, in the act's chain of
# checks (engine/act.py, _chain), before the older checks of that change and before any roll
check(ws, actor_id, T, ch, t, line) -> "" | "ok" | why not
    # T: the targets offered. ch: one change. t: its target. line: the player's own typed words, as today's chain
    # is handed them (`source`): none for a ruling no typed line stands behind (a marker's, markers.reading, a
    # trial path); then C1 and C2 are not asked.
    # "": none of stage 4's, and the older checks of the chain decide as today.
    # "ok": it may stand, and the older checks of that change are not asked (the weight rule, the verb list, and
    #       "a thing lying here is moved to a part" among them).
    # anything else: why not. The change is dropped.
    if ch.becomes == "moved" and t is an item or a loose thing:
        p = T.get(ch.to);  if p is none or not a part: return "a thing is moved to a part of this place"
        return thing(t, p) or "ok"
    if t is an item: return "an act only moves an item of the pack"
    if t is a part and ch.becomes is "state" or "access":           # an access is stored as barred or opened
        state = act.feature_state(ch)
        if ch.held_by:              # the grammar lets held_by be set on a change of state only, so this arm is
                                    # reached for "state" and never for "access"
            s = T.get(ch.held_by);  if s is none or not an item or a loose thing: return "what keeps it so must be a thing"
            if the state is not marked `held`: return "nothing set down keeps a part <state>"
            if s is a loose thing that is not whole: return "a thing that is not whole keeps nothing"
            if the Ref of s is found and not can_keep(it, the state):        # a thing gone: thing(s, t) says so
                return "<its name> is not a thing that can keep a part <state>"
            if the state shuts and the part has nothing beyond it: return "nothing lies beyond that part"   # 8.3, 8.8
            return thing(s, t) or "ok"
        if state == "opened" and way_shut(store, the part, minute): return "a thing holds it shut"
        if the state is marked `held: required`: return "it needs the thing that keeps it so"       # D25
    return ""

    thing(t, p) -> why not, or ""                                    # C1 to C3 of 9.2
        ref = the Ref of t (found again by reach);  if none: return "the thing is gone"
        if line is not none and words(line) shares no word with words(ref.name) | words(ref.extra):
            return "the line does not name that thing"                                              # C1
        part = the entity p.ref;  if none: return "that part is gone"
        if line is not none and words(line) shares no word with words(part.name):
            return "the line does not name that part"                                               # C2
        if ref lies on the ground or loose and not in_view(ref): return "the thing is out of reach"
        if not gets_to(part.ref, standing_face(part, spot)): return "that part is out of reach"     # C3
        return ""

  A change that `check` refuses is dropped, with every change that needs it, as today's chain drops a change.
  The same holds for a change whose write does not land in `apply` (a plain state the guard of 8.4 refuses, a
  placing that is refused or keeps nothing): every later change that needs it is skipped, with its line for the
  narrator. Today's `apply` writes each change on its own (`engine/act.py:1302`), and its chain drops a change's
  dependants only before anything is written `[not run]`.
  For a move, the list of verbs (c201's) is no longer asked: `check` answers first               [owner, 2026-12-03]
  The rule that an act moves only a thing lying on the ground is gone: a thing in the hand, worn or packed may be
  put at a part.

# engine/placing.py: how hard, after the checks                      [owner: the engine sets how hard]
no_roll(T, ruling) -> ruling
    if the ruling has at least one change left, and every one is either an item or a loose thing moved to a part,
       or a change of state (becomes "state") with held_by:
        return the ruling with sense "yes" and its stakes set back to the empty default     # no roll is asked
    return the ruling as it was ruled
  It runs after the checks, because a ruling whose only change was a move must not lose its roll when that move
  is dropped [suite: act_595]. A ruling with any other change beside them keeps its roll: the crate and the lamp
  of 9.3 is rolled if the model ruled a roll. On a partial result of a roll, today's rule refuses every change
  that is not a state ("it only half worked"); stage 4 adds states with held_by to those refused. What time an
  act takes is today's rule for an act and is not changed. How hard such a mixed ruling is stays the model's, as
  today's odds read it (`engine/ruling.py:360`), though the owner's ruling says the engine sets how hard (11.1,
  item 5). Which governs is the owner's (D45).

# engine/act.py, apply: each change that stood becomes a call of place (8.8)
    a thing moved to a part:            place(ws, actor_id, Placing(<its Ref>, <the part>, "", ch.label))
        the narrator is told, in what the act says is different now: "{What} is at {part} now."
    a state on a part with held_by:     place(ws, actor_id, Placing(<the Ref of held_by>, <the part>, state, ch.label))
        the narrator is told: "{What} is at {part} now. " and then the cause's own line (held.made)
        # if an earlier change of the same ruling already put that thing at that part, the thing is not moved again:
        # the cause is attached to that placing; sustain then works out how long it keeps from all its causes (8.8)
    a state with no held_by:            features.change, as today: a plain state, and no thing keeps it
    a loose thing broken, hidden or destroyed: the `say` of each row released() returns joins what the narrator is told
  The act's own note: apply keeps a list, `receipts`, of each sentence above that a receipt has already shown on
  the page; the note the act prints at its end is today's list of what it tells, less the sentences in `receipts`.
  So no line is shown twice.
```

In the rehearsal the last piece ran as two functions, `placing.put` (a move) and `placing.hold` (a state with
`held_by`), sharing each thing's transfer within one ruling; 4a's `place` is the same code with the ruling's
record taken out of it. Folding them into calls of `place` is 4b's to do and is `[not run]` in that exact form.

**Why this is one clean boundary.** Everything in 4b either changes a request to a model (the contract, the
grammar, the list of changes, the gear offered) or lets a ruling through (`check`, `no_roll`, `apply`). The suite
shows the line: on the scratch build of 4a alone the same 18 test files fail as on the build of B1 to B5; with
4b's pieces added, five more fail, each because the act's model is asked in other words `[suite]`. Four of them
replay the kept recording `stub_short`, which parts at its first act ruling (`budget_cached_538`,
`narrow_reads_641`, `stand_in_518`, `think_ab_533`); that recording is made again in 4b by the project's `rebless`
procedure, and only for that reason. The fifth, `road_offer_c210`, pins eight fingerprints of a request or a
grammar; how its numbers are brought up to date is for 4b's build to say `[mine]`.

### 9.2 What the engine can check, and what it cannot

**It can check names, by the one rule for words (4.2, `words`).** These ran `[run: s4_4, A; s4_2, E20]`:

```
C1  the thing a ruling moves, or names in held_by, is one the typed line names:
    words(line) shares a word with words(the thing's name) or words(its other names)
    else the change is dropped: "the line does not name that thing"
C2  the part a ruling puts it at is one the typed line names: words(line) shares a word with words(the part's name)
    else the change is dropped: "the line does not name that part"                                  [proposed; D26]
C3  the physical checks: the thing is there and the character is with it; the part's face is where they stand;
    the state is one a thing may keep
C4  only held_by makes a cause. A state that follows from an earlier move is a plain state           (8.2)
```

C1 and C2 are not a list of verbs or of words that carry meaning: they ask only whether the player's line and the
ruling speak of the same named things. They can refuse an honest line. "I shove the boat pole through the
handles." names no part, so a ruling that bars "the doors" with it is refused whole `[run: s4_2, E20]`. How often
an honest player's line fails C2 is `[unmeasured]`.

**It cannot check meaning.** No list of verbs or of small words is used, by the owner's limit and ruling. So these
rest on the model's reading, and how often the model gets each right is `[unmeasured]`:

```
M1  the relation: through the handles, or beside the doors. Both lines name the same staff and the same doors.
    A ruling that bars the doors on the lean line passes C1 to C4.
M2  done, or only spoken of: "I point out the plaque by the door" names the plaque and the door. A ruling that
    moves it there passes C1 to C4. Today's test for this is tools/sim/ruling_source_c201_test.py.
M3  the means and the keeper: a crate used to reach a lamp is not what keeps the lamp lit. Since `kept_by` (8.8) a
    ruling that names the crate in held_by is refused, a crate being no light; a means of the right kind (a torch
    held up to light the lamp) still passes C1 to C4, and the lamp would go dark when the torch is taken.
M4  the direction between two parts the line names: "from the shelf to the door".
```

### 9.3 Four lines worked through

**"I move the ivory plaque to the door." The ruling moves it to the slate slab.** This is the measured failure
the design starts from: with the verb list gone and nothing in its place, the project's own test fails
(`tools/sim/improv_outcome_c201_test.py`, case "wrong_place") `[suite: the first run of stage 4 whole]`. The place
has a part named the slate slab and none named the door. The plaque is a loose thing lying in the place.

| | Today | Stage 4 with no check of names | With C2 `[run: s4_4, A]` |
|---|---|---|---|
| Where it is caught | The verb list: the part in the ruling is not the part in the line | Nowhere | In the act's chain of checks, before any roll: `check` returns "the line does not name that part", because the line holds no word of "the slate slab" |
| The plaque | Stays where it lies | Is moved to the slab | Stays where it lies, at no part. `place` is never called |
| The page | "Your action could not be settled. Nothing was spent or moved." | Not recorded for that run; the line a move to the slab shows is "Now at the slate slab: the ivory plaque." | "Your action could not be settled. Nothing was spent or moved." Today's line, word for word |
| The narrator's event | Told what did not happen | Told the plaque is at the slab | "WHAT DID NOT HAPPEN (the game refused it; never show it happening): the ivory plaque: moved." |
| Time, cost, rows | None; a `refused` row | | None; a `refused` row |

With the same ruling and the line "I move the ivory plaque to the slate slab." the plaque is moved: "Now at the
slate slab: the ivory plaque." `[run]`. With C2 in place the project's test passes again `[suite]`.

**"I slide my quarterstaff through the two handles to keep the doors shut."** The line names the staff and the
doors. The correct ruling is one change: the doors barred, `held_by` the staff. C1 to C4 pass; no roll; `apply`
calls `place` with `keeps` "barred": the staff is put at the doors and the cause attached (8.8) `[run: s4_1, W1]`.
*What rests on the model:* that it writes `held_by` at all. If it writes only "barred", the doors are plainly
barred for good and the staff stays worn, as today `[run: s4_2, E14]`; unless barred is marked as needing a
thing, and then that ruling is refused `[run: E15]` (D25).

**"I lean my quarterstaff beside the doors."** The correct ruling is one change: the staff moved to the doors.
C1 to C4 pass; `apply` calls `place` with `keeps` "": the staff lies there and keeps nothing `[run: s4_1, W7]`.
*What rests on the model:* M1. The engine cannot tell this line from the slide: a ruling that adds `held_by` here
passes every check and bars the doors.

**"I push the crate under the wall lamp, climb up and light it."** The correct ruling is two changes: the crate
moved to the lamp, and the lamp lit, the second needing the first, with no `held_by`. C1 and C2 pass (the crate,
the lamp). Because the second change is a plain state, `no_roll` does not apply: the act is rolled if the model
ruled a roll (in the run the ruling asked for none). The crate is heavy and is shoved, not carried (the lying to
lying pair has no weight rule). The lamp is lit as a plain state for its eight hours. "I drag the crate over to
the doors." then moves the crate, and the
lamp is still lit `[run: s4_4, B]`. *What rests on the model:* M3, now in part the engine's: a ruling that names the
crate in `held_by` is refused by `kept_by` (8.8), so the lamp is lit as a plain state or not at all `[read; not run]`.

### 9.4 What reaches the page when a ruling is refused

As rehearsed: the change is dropped before any roll. If nothing else of the ruling stands, the act ends as today's
unsettled act does. The page shows "Your action could not be settled. Nothing was spent or moved." The narrator
is sent the event "WHAT DID NOT HAPPEN (the game refused it; never show it happening): ..." and writes a passage
from it. Nothing is spent, no time passes, and no row but the `refused` row is written. No line is new. The
reason `check` gave ("the line does not name that part") goes into the chain's list of dropped changes, as any
dropped change's reason does today (`engine/act.py`, `_chain` returns the kept and the dropped). Nothing shows it
to the player today, and stage 4 does not change that.

**Asking the model again `[read; proposed, not run]`.** The game already asks a model again when its answer breaks
the contract: the next try is sent "That answer was rejected: {reason}", up to three tries, stopping when the same
complaint comes twice (`llm/gateway.py`, `generate`; an act's ruling is asked with `retries` at its default of 2,
or 0 when the call is scoped). C1 and C2 could be raised there, so the model is told "the player's words do not
name that part" and may correct itself. It costs model time on the turn it happens. I would build the refusal
first and add this only if the bench of 9.5 shows the model corrects itself more often than it repeats.

### 9.5 What 4b still needs before it can be built

1. **A safeguard for M1 to M4. Not designed.** Two candidates, both a second reading by the model and both
   `[unmeasured]`: comparing the reader's own reading of the step with the ruling, and refusing when they differ;
   or one small question asked after the ruling ("does the line say the thing is put so that it keeps the part
   shut?"), as trial 62 asks before it frees a need (`engine/road_relief.py`). Today the reader gives an improvised
   step only a summary of the line (`llm/contracts.py`, `ActionIntent`; `scenes/world.py`, `on_other`), so the
   first candidate needs the reader's contract to grow. Either adds a model call, which goes before the act's
   transaction (ground rule 7), and its time counts against the 60 seconds.
2. **A bench on the owner's card,** with the bars set by the owner before anything is measured (D27): pairs of
   lines that differ only in the relation (slide and lean; hang and set down), lines that only speak of a thing,
   lines with a wrong or unnamed part, lines where a thing is a means, and lines that name two parts, from one to
   the other, each beside its reverse ("from the shelf to the door"; M4). Each line is played through the
   ordinary controls from a situation a player can reach, and the record keeps the typed line, the ruling, where
   the thing ended, what each side is told and the page. Counted: which ruling came back, whether `held_by` was
   written, which way a thing moved, and what C1 and C2 refused that an honest player typed.
3. **The owner's rulings D25 and D26.**
4. **The kept recordings made again,** for the reason given in 9.1.
5. **The existing paths that would ignore a bar** (8.14, the table of rows to settle before 4b): posting a
   companion, a fight's zones and cover, going deeper, a quarry's flight, an encounter's walk, tools to hand, a
   thing's mark on its place, and more. Each asks `route` or `gets_to` under the rule proposed there; none of it
   is run. Three further rows were the owner's and are ruled; they are built with stage 4a (8.15). Until the
   rest are built, a player who bars a door would meet a game that half ignores it.
6. **Not needed to build 4b, and proposed to be ruled before 4b reaches players:** whether a way a thing keeps
   shut can be forced from the side the thing is not on (D41). As specified it cannot: a character shut in from
   the other side stays there, and a thing left behind a bar its owner made can be lost for good (8.15).

### 9.6 The engine's half of 4b, as played

Each row ran through the act's path with the stand-in's ruling `[run]`.

| Row | Shows | Run |
|---|---|---|
| A ruling whose roll is a partial; a failure | Nothing placed, nothing kept | s4_2 E2, E3 |
| Crates piled against the doors (a plain blocked state), then the slide | The staff is placed and the bar kept; the blockage is its own | E4 |
| A ruling that bars with no `held_by`, barred marked optional; marked required | Plainly barred for good, the staff still worn; refused | E14, E15 |
| No roll is asked for a placing ruled as hard and at a cost | The die is never asked | E16 |
| The longer form: the pole moved to the doors, and the doors barred as a state that needs that move, with no `held_by` | The pole lies at the doors; the doors are plainly barred and stay barred after the pole is taken (optional), or nothing is barred (required) | E18, E19 |
| A line that names the thing and no part | Refused whole | E20 |
| The plaque and the wrong part; the crate and the lamp | 9.3 | s4_4 A, B |
| The first character heaves at doors a staff keeps shut | Refused whole: "a thing holds it shut"; a blockage beside it is kept | s4_1 W4 |

**Not rehearsed for 4b:** a kept ruling read back from the record with an item in it; any line with the real
model.

---

## 10. What paper cannot settle

| Unknown | The check | Needs |
|---|---|---|
| Whether the model reads the relation in a line (through, or beside), writes `held_by` when a thing keeps a state, and leaves it out when a thing is only a means | The bench of 9.5, bars first | A window on the owner's card; D27 |
| What the name checks C1 and C2 refuse that an honest player typed | The same bench | The same |
| What a real narrator writes from the request of 8.9 for a character on the far side | Play on the owner's card, read against the request | The same |
| What a real narrator writes when a magic thing is sensed across a bar: whether it keeps the thing out of sight and out of reach (8.15) | The same play | The same |
| Which thing a line picks in real play, old finders against `resolve` | On the game's own 190 item names it is measured (4.2). On real play: a comparison on kept recordings, which hold no drop today | The first build that moves a handler |
| Where the startup check wants a new kind of row declared | Add `stored` and run it | The build that moves `store`. B3 and 4a add no kind of row: `left`, `gained`, `carried`, `changed`, `closed` and `failed` exist |
| What the 45 features do in play, kind by kind | The recordings of stage 1 | Stage 1's design |
| What the kept recordings show row by row after B3 and 4a | A re-stamp that names every changed field. Every test that replays a kept recording fails on every scratch build, at the data key or at a page where B2 and B5 put a receipt, so the runs here do not show it | The build itself |
| Whether a moved handler is smaller and plainer | B5 itself. Rehearsed: the new `on_drop` is one function where today there are three (evidence: 72b `RUN_CODE.md`) | Nothing |

---

## 11. Decisions

### 11.1 Made by the owner

**Inventory receiving and meal choice, 2026-12-09 (c270 and c273).** After Claude's review the owner requested one landing with c269.
Different saved origins and other differences in a lot's saved properties cost separate slots. An award records the actual
receiving IDs and how many units went into each. Sale pricing keeps its existing groups. A tagged serving shows its
saved family, for example `hearty meal (brute beast)`. For a character with Symbiosis, inspection shows
`Symbiosis: thunderous until you sleep` for that serving. A plain serving keeps its ordinary name. The player can use
the displayed row or name the food, saved title, family or meat source in the eating clause. The earlier meal-only refusal in decision row 16 is superseded by Q1 in the B3 repair request. Materially distinct unresolved choices receive one line naming the choices. The owner will review the final wording in the question queue. Q3 limits family labels to the pane and terminal. Prompts use the plain name and a separate fact for a gift actually earned. Tests are
`tools/sim/inventory_credit_c270_test.py` and `tools/sim/meal_choice_c273_test.py`.

The owner chose to check offered lots against current terms at Settle (doc 76). Store and retrieve still need exact
movement through the mover when their routes land. Their ordinary B3 debits must already follow the selected lot. The marked-item path on f897 needs the same ID if the branches meet.
The ruling is recorded in `meravia-evidence/2026-12-09_b3_b5_decisions/DECISIONS.md`, rows 2, 13–16 and 23.

All on 2026-12-03 unless a date is given. Items 16 to 19 are of 2026-12-04.

1. **The tree.** The engine stands on the trial branch, `codex/trial-62`. The choice was conditional on its whole
   suite running on a scratch copy with each failure explained; 941 of 948 passed and the seven were explained
   (`72_engine_plan/SUITE.md`). On reading them: "Yes, tree is final". On December 9 the owner retained all 45 wholly or partly active features (D28).
2. **A reference to a thing carries its owner and its place** ("Yes a reference should carry its owner and
   place."). Used in 4.1.
3. **In a line of several steps, an engine line that names a protected row comes before the line's one passage**
   (2026-12-02). Used in 4.3.
4. **After the first kind is moved, one unfamiliar action is taken end to end before the other kinds** ("yes
   reorder it"). Section 7.
5. **What an improvised act may change by itself on a success.** Its ruling names the change and what it is done
   to. The engine checks that against the world, sets how hard and how long from its own tables, and keeps a
   lasting fact that records what sustains it and how it ends. No question is asked for an ordinary act. It
   replaces, for these effects, the working line's effect picked from the act's words by a list of patterns (the
   f603 row of `GOALS.md`) and the trial branch's question to the player (c181, taken out by f1174). `GOALS.md` is not changed until
   its new wording has been put to the owner (D29).
6. **The first case for stage 4,** and its control: the quarterstaff slid through the two handles, and the
   quarterstaff leaned beside the doors. The owner's words are in 8.1.
7. **On the trial feature c201.** In the owner's words: "I'd retire the verb-pattern check as the judge of what
   the player meant. I'd keep the requirement it was trying to enforce: the action may move only the object the
   player acted on, to a destination they can reach, and a failed placement cannot leave the door barred.
   Removing the word check alone still leaves a separate rule that only moves an object already lying on the
   ground. B5's mover preserves the staff's identity from hand to ground; Stage 4 needs to establish its exact
   position at the door and clear that position when it's taken. The probe found that an oar picked up normally
   still pointed back to the cellar door." Used in 6.1, 8.5 and 9.1.
8. **Doors get two sides in stage 4** ("Yes, two sides"). Section 8.3.
9. **Intent comes later.** "As for the intent tying those things to a player's clause is something that will come
   later. For now, we need to make sure that this engine rewrite can take a supplied correct ruling and
   demonstrate that the engine handles sliding and leaning differently in those situations."
10. **Two milestones, kept apart,** and **the new placing is held back from live play until the safeguard of
    intent is ready.** 4a is the supplied ruling; 4b is the ordinary player. Sections 8 and 9.
11. **A doorway with a second way in** must play as the owner set out (the words are in 8.1): approach the barred
    face, be refused, walk round, take the staff from inside; and never from outside. Section 8.3.
12. **Left open by the owner:** whether a part that is shut in itself also stops the way to the parts behind it
    (D16). Until it is ruled, stage 4a leaves it as today.
13. **`pick_up` belongs to stage 4a.** In the owner's words, on the earlier draft of this document: "Put pick_up in
    4a, where it is needed to release the brace, and remove the conflicting instructions assigning its migration
    to Stage 5." Sections 7 and 8.7.
14. **The project's tests may be run on the scratch copies,** with assertions and recordings kept as they are.
15. **Old saves need no migration** (2026-12-01).
16. **The Chalk Door stays another way in** (2026-12-04; it was D38). In the owner's words: "Keep the Chalk Door as
    an alternate passage. If the gift can open a valid, unwarded wall and the traveler can land on the other side,
    let them cross. The staff stays in place and the original doors stay barred. Once the traveler is physically
    on the staff's side, ordinary reach determines whether they can pull it free. Preserve the gift's existing
    restrictions." Section 8.15.
17. **Ordinary travel needs a usable exit** (2026-12-04; it was D39). "Ordinary travel needs a usable exit. Word of
    Recall keeps its own rules. If the only physical way out of the cellar goes through the barred doors, typing
    'travel to town' should encounter the same obstruction as walking out. A known, usable coal chute gives the
    player another way to leave. When the way out is clear, a single travel command is enough. Check departure
    before charging road time or starting an encounter. Word of Recall can still take the character to an eligible
    town from inside the cellar. Put the physical check in ordinary departure, since the shared arrival function
    also serves recall and other relocations. Where the map doesn't establish which exit a bar controls, preserve
    existing travel." Section 8.15.
18. **Detect Magic senses through barred doors** (2026-12-04; it was D40). "Keep Detect Magic working through the
    barred doors at its current level of detail. An outside character can sense the magic staff on the ground.
    That tells them the staff is present. Learning that it runs through the handles requires further evidence,
    and taking it requires physical reach. Give the narrator the same distinction." Section 8.15.
19. **The five failing test files are mended before the branch is pushed** (2026-12-04; it was D35). "Yes, mend
    them." Done in f871 (commit `f6fc7b7`): the whole suite then passed on the branch, 948 of 948, and at the
    owner's "Yes, push it" the branch was pushed. That fix is now an ancestor of main. Section 0.1.

With items 16 to 18 the owner asked for one cellar carried through all three, and, for the second: "also show
what a character without either magical ability can do when the only known exit is blocked. That makes any risk
of stranding a player visible before release." Both are in 8.15.

**Mover rulings, 2026-12-09.** The owner set the loose-object cap at 12 and accepted D4–D8 with the receipt
wording in §4.4. An explicit pickup count is honored. Bound operations enforce the character's seat. A loose object
needs an identity tag. A whole stackable ground lot entering one free slot keeps its free ID. Partial and split
pickups use fresh IDs for the new pack stacks. The existing pack ID survives absorption. Gear gets a new pack ID.
D19 gives picked-up gear its own ID in stage 4a when the ID is free. The B3 behavior above applies until then.

**Binding, drop and discard, 2026-12-09.** B4 may start once B3 lands. B5 may start after B4 lands, Stage 0 and the c272 receipt work (§4.6).

| Decision | Owner's ruling |
|---|---|
| D9 | When the reader supplies no item, accept only a thing whose complete own name is in that step's own clause. A compound step with no attributable clause gets no fallback. |
| D10 | B4 contains the short by-name binder. Implement “it” and “them” from the previous action with `pick_up` in stage 4a (§8.7). |
| D11 | Adopt the “After” name fixes in §4.6 rows 8–25. The two whole-line losses follow D9. |
| D12 | Adopt the “After” outcomes in §4.6 rows 2–6 and 26–36. Apply D13 to the quantity and receipt in multi-lot examples. |
| D13 | A drop can reach any other stack the pack would stack with the chosen one. Under c270 and the owner's Q2 default, `interchangeable_lots` supplies that test. A different origin, family or title that costs its own slot cannot supplement the chosen lot. |
| D14 | Say nothing when a pilot-marked object is no longer carried. The marker producer and its conditional consumers retire at Stage 0. |

**Stage 4a, 2026-12-09.** The owner settled its mechanical choices. A distinct named approval starts the build.

- D15 permits place-wide reach split by a way a thing keeps shut. D17 stops at the barred shortest route until the player names another, and D18 advances to what stops the character and spends a step's minutes. D42 applies D17 to ordinary departure. D43 leaves the two Orenna escorts as relocations.
- D19 retains a picked-up piece of gear's free ID. D20 protects a keeper from age and the cap while it keeps its state. D21 accepts Appendix A with the fade note on “Left at” when the item keeps nothing and the change to “Now in the open”. D22 takes the §8.12 “After” column for P3, P5, P7, P8, P12 and P13. D23 routes loose raw material to the hand.
- D24 keeps placing out of play until 4b. D44 asks on a true pickup tie and protects a keeper from accidental pickup. D46 drops the keeper lists. The ruling judges suitability, and the engine verifies the real thing at the part and ends the state when that support ends. The amendment distinguishes the question of rolling a placing in 4b. D16 remains open by choice.
- D47, put and ruled the same day (the amendment's 4a-5): a placing that keeps a state is never rolled on its own. "mundane tasks like this shouldn't be rolled. It wouldn't make sense for actions like this to be failable". Mixed with another change, a ruling keeps its roll.

**Stage 4a cut, 2026-12-31 and 2027-01-01.** The owner: "word matching is not to be added any more to the game whenever it can be helped". So 4a is built in part, and the thing a pick-up means is still chosen by the handler's older finders, never by `holding.bind`, whose rule takes parts of words ("I pick up a stick" took a brass candlestick). Of §8.12's rows:

| Built | Waits for Codex's report on how the player's meaning reaches the engine | Held |
|---|---|---|
| P1, P2, P3, P4, P8, P9, P12 (f1177); P10 and P13 (f1178) | P5, P6, P7 (ranking the ground and loose things together), P11 ("it" and "them", D10), P14 ("Which one" between two parts, D44) | positions, reach (D15), two sides, part states and the placing (8.2 to 8.6, 8.8, 8.9, 8.15) |

In `_into_pack` a count past the chosen pile goes on to the piles just like it: gear from anywhere in the place, as before, and a stack only from the same part. The count is the one the reader gives, which is sent the piles; the handler guesses none. P10 is told to the narrator, the people there and the rulings on acts. The reader of the player's line is sent what it was, because told where things lie the real model stopped adding piles up ("take both daggers" read as one); what a townsperson can lay hands on (`reach_of`) and the list `engine/sought.py` reads name no part either. Known limit: a loose thing that an older save had carried and set down again within one place still names the part it was made at, until it is next picked up.

**The binder's gaps, the receipt gates and B6, 2026-12-21.** The owner confirmed, as built: a denial of a step's own verb holds the step off (f927, wider than the four phrases of pick 2 of 2026-12-13); pick 3 is read literally, so a holding-back word anywhere in the line stops the reader's item when the step's own words cannot be told, in the binder only (f928); "consider" holds a step off, as the older pattern has it (f930); a held-back step does not stop the rest of the line (f930); for pick 9, only the player is saved after the salvage hook (§4.6); c272's second receipt gate keeps the rule built, so today's standalone purchase and sale pages stand (f923, §4.6); and B6 was approved by name by the owner's "Start all five" (f922, §5.2).

**Project order, 2026-12-09.** D28 keeps all 45 ordinary or mixed features, including c202 and c169 under D32. D30 requires a single path for new work, with f894–f897 turned on or removed. D34 pauses new features on handlers due to move while ordinary fault repairs continue. D36 puts Stage 0 after B3 lands and before B5. D37 puts a contract hand-in after stage 4. [Owner's December 9 decision record](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_b3_b5_decisions/DECISIONS.md)

### 11.2 Proposed by the author, not approved

The owner approved the passive B1 build on 2026-12-08. For later builds the choices outside 11.1 remain proposals.
The proposals in sections 4, 8 and 9 that change what a
player sees are the rows of 11.3, each with what a player would see either way. The rest are choices of
engineering, set out where they are used: the rank rule of `resolve` (4.2); `Transfer`, its debits and credits
(4.1, 4.4); the two fields on an operation (4.3); the shape of a moved handler (4.5); the records `Position` and
`Cause`, and a cause tied to one placing by a number (8.2); that whether a cause stands is worked out from where
the thing is (8.4); `Placing` and `place` as the one entry (8.8); the name checks C1 and C2 (9.2); the three
fences (5.1); that a part's inside reaches sideways, at the depth of the parts behind it (8.3); and, in building
the owner's rulings of 8.15, how two of the owner's words are read: "known" as a part whose state is not
`unseen`. The original rehearsal allowed an exit by any open known route. D17 and D42 now require the player to name the other route when a bar stops the shortest way. D43 keeps the Orenna escorts as relocations. D21 settled the new lines. The additional engineering choices include loose-object instance numbers (§4.4), one unit off a pile (§8.5), ending a cause only with its placing, bounded searches over a place's parts and the narrator's header. D44 governs pickup ties and D46 drops the earlier keeper word lists. D45 selects the engine's own difficulty table once available. The numbered amendment linked from §8 identifies the earlier rehearsal passages it replaces.

### 11.3 Decision register and open questions

One list. A build is not started while a row that names it is open, except D16, which the owner left open on
purpose and which is built as today until ruled. The last column names the first build a row holds; a later build
that rests on that build is held with it. So every row that holds one of B1 to B4 also holds B5, and every row
that holds one of B1 to B5 also holds stage 4a (0.2). "Recommended" is the author's view.

**Before any build.**

| | The question | Option one, and what a player sees | Option two, and what a player sees | Recommended | Blocks |
|---|---|---|---|---|---|
| D1 | May work begin on this build? | B1 and B2 approved December 8. B3 and its paired inventory work approved December 9. | B4 approved after B3 lands and B5 after B4 lands, with §§4.6 and 6.3 prerequisites. Stage 4a needs its own start approval. | See §0.2 | Per build |

**Builds B2 to B5.**

| | The question | Option one, and what a player sees | Option two, and what a player sees | Recommended | Blocks |
|---|---|---|---|---|---|
| D2 | When a passage cannot be written and the result's line is already on the page, does that line stand alone? | Alone (as specified): after "I drop five torches" with three held, the page is "Left here: torch x3. Items left behind vanish after 3 days." and no more | With a plain line, as today: that line, then one such as "You get it done." | Approved 2026-12-08. The accurate receipt stands alone. | B2 |
| D3 | In a line of several steps that mixes a kind already moved and one not yet moved, where does a receipt stand? | As specified: always ahead of the line's one passage, so a later step's receipt can stand above an earlier step's late line | In step order: ahead only when no earlier step still has a line waiting behind the passage. This amends the owner's ruling 11.1 item 3, which puts such a line before the passage | Approved 2026-12-08. New receipts precede the passage. Older handlers keep their current placement. | B2 |
| D4 | How many loose objects may remain at a place? | Keep the object just placed and trim the oldest other unowned object. | Unbounded player drops. | Approved 2026-12-09 with a cap of 12. | B3 |
| D5 | Which receipts should B3 present? | "Left here: {what}.", "Now in hand: {what}.", "Now in the pack: {what}." | A different receipt for each caller. | Owner approved these words on 2026-12-09. | B3 (first seen in B5 and 4a) |
| D6 | A loose good taken into the pack: a receipt? | None, as today | Reuse "Now in the pack: {what}." | Approved 2026-12-09. Reuse the shown pack receipt. | B3 |
| D7 | Gear whose quantity is not one (a fault in a save) | A fault: the step fails as a fault of the game | It is dropped whole, as today | Approved 2026-12-09. Reject the malformed lot. | B3 |
| D8 | Does every entry on the ground get a fresh id? | A whole lot keeps its ID if free. A split leaves the source ID with the remainder and gives the arriving piece a fresh one. | Giving every lot a fresh ID prevents its later return as itself under D19. | Approved 2026-12-09. Retain a free whole ID. | B3 |

D9 through D14 were settled on December 9. Their operative wording is in §11.1 and the tests in §§4.5–4.6.

*(2026-12-10, doc 84 C3, f919)* Ahead of D11, for key items only: `find_key` keeps a key item when every word of the reader's item phrase is a word of its name, then ranks by `holding.resolve`. D11's ruling replaces it.

**Stage 4a.**

| | The question | Option one, and what a player sees | Option two, and what a player sees | Recommended | Blocks |
|---|---|---|---|---|---|
| D16 | A part shut in itself (blocked, flooded, collapsed, or barred with nothing keeping it): does it stop the way to the parts behind it? | No, as today (as specified): the cellar behind blocked doors can be walked to | Yes: a walk to the cellar is stopped at the blocked doors | Left open by the owner; built as today until ruled. Since the ruling on leaving it has a second face: travel out past a part plainly shut goes today, though a walk to that part is refused (8.15, case 10), and is built so | Nothing |

D15, D17–D24, D42–D44 and D46 were ruled on December 9 (§11.1). The December 9 amendment and the prerequisites in §8.7 govern their implementation.

**Stage 4b.**

| | The question | Option one, and what a player sees | Option two, and what a player sees | Recommended | Blocks |
|---|---|---|---|---|---|
| D25 | A ruling that bars the doors and names nothing that keeps them so | Allowed, as today: the doors are barred for good and the staff stays worn | Refused: "Your action could not be settled. Nothing was spent or moved.", until a ruling names the thing | None until the bench shows how often the model leaves `held_by` out. I lean to refused: a bar that nothing keeps can never be taken away by an ordinary action | 4b |
| D26 | Must the typed line name the part a thing is put at (C2)? | Yes (as specified): "I move the ivory plaque to the door", ruled as the slate slab, is refused. So is "I shove the pole through the handles", which names no part | Only a contradiction is refused: then the plaque line is carried out when no part there is called "the door", and the plaque goes to the slab | Owner December 9: yes for now. Revisit with the bench's refusal count. | 4b |
| D27 | The safeguard of intent, and the bars of its bench (9.5) | | | The design comes first; then the owner sets the bars before anything is measured | 4b |
| D41 | A way a thing keeps shut, tried from the side the thing is not on (8.15). It came out of the check the owner asked for with the ruling on leaving | As specified: every act that would open it is refused ("Your action could not be settled. Nothing was spent or moved."). A character shut in from the other side, with no second way out they know and neither ability, stays until someone on the other side takes the thing away. One player alone can lose a thing and a room this way: bar the doors from within, then leave by a Word of Recall, a chalk door to another place, or a death that wakes them elsewhere; with no second way in, the staff and the cellar are shut to everyone for good, since it does not age while it keeps the bar (D20) | The attempt is judged and rolled, and on a success the thing that keeps the way gives and the way opens. Not designed: what the ruling names, where the engine gets how hard, and what becomes of the thing | The second, before 4b reaches players: one player cannot be shut in by another, but can lose their own thing in one step, and two players are one ordinary action from being shut in. It is not designed, so it adds design work before 4b. Either way that refusal wants a line of its own: today's does not say why | Design the judged and rolled far-side attempt before 4b reaches players (owner December 9). |
| D45 | How hard a ruling is that mixes a placing with another change (9.1) | The model's roll and hardness, as today's odds read them (as specified; `engine/ruling.py:360`) | The engine's own table, as the owner's ruling on improvised acts says (11.1, item 5) | Owner December 9: the engine's table when it exists. Its design is still due. | 4b |

D47, whether an isolated placing ever rolls, was ruled the same day: it never does (§11.1). D46's approved removal of keeper lists stands independently of that decision.

D38, D39 and D40 stood here. The owner ruled them on 2026-12-04: they are items 16 to 18 of 11.1, and 8.15 is
what is built from them. D35 stood in the table below; it was ruled the same day (11.1, item 19).

**Not tied to a build of this document.**

| | The question | What turns on it | Recommended |
|---|---|---|---|
| D28 | Which of the 45 wholly or partly active features are struck? | See §6.1 | None, owner December 9. |
| D29 | The new wording of the `GOALS.md` row that f603 holds, and whether anything stands in for the old effects before 4b: nothing does (owner, 2026-12-30: wait for 4b) | Today nothing lands one: `world_improv.land` is called by nothing in the game | Wording put to the owner with 4b |
| D30 | New work as a parallel path behind a switch? | Older experiments are reviewed individually. | Owner December 9: new work replaces its predecessor. Turn on or remove f894–f897. |
| D31 | Words nobody has written: six stand-in sentences for a new `stored` row; and `stood.left`, which serves a thing set down by choice and a thing that did not fit with the same six lines | `store` cannot be moved without the first | The owner reads them first |
| D32 | c202's player-initiated quest search and c169's gift call/refusal | Both run ordinarily. | Keep both, owner December 9. |
| D33 | Are the three records of a thing merged? | Doc 70, section 3.3 | Not now |
| D34 | Work on handlers due to move | New features would create competing implementations. | Owner December 9: pause new features there. Continue fixes for faults players meet. |
| D36 | When does stage 0 remove the 50 switched-off features? | The trial path's mark then falls out of `on_drop` and `on_pick_up` (6.3). | After B3 lands and before B5, approved 2026-12-09. |
| D37 | After stage 4, is a contract's hand-in the next slice (section 7)? | It tests that a shared mover does not decide whether a whole deed stood | Approved December 9. |

### 11.4 Noted, and needing no ruling now

- Combined B3 preserves the origin when stock enters the pack. D13/Q2 uses that same stacking rule when reaching past a chosen lot. Wolf and boar venison cannot silently replace one another.
- `move` takes the pack's size from its caller (`room`). A function of the character would be better once a
  pack's size can be worked out for any character.
- B3's `inventory.select_lot(..., unambiguous=True)` selects the first eligible entry when the matching stacks are interchangeable or the pieces of gear differ only by ID. Materially distinct candidate lots keep their shared refusal. B4 preserves this result in a moved handler.

---

## 12. How far to trust this

- **What is built.** Trial 62 (c210) is built on this branch. Part of it runs for every player; its hold, its
  check and its roll sit behind a switch that ships off, and its gate is not passed (doc 71, section 2). None of
  the builds this document specifies is built.
- **What was run.** Builds B1 to B5 were typed into a scratch copy of the branch as real code and played with the
  project's harness and the stand-in: forty scenarios side by side with today's code, and the project's suite
  (930 of 948 test files pass; the 18 failures are five of upkeep that f871 has since mended on the branch (0.1),
  three for the scratch folder's own sake, and
  ten that wait on the counts and the re-stamp a real build makes: evidence `73_first_unfamiliar_action/SUITE.md`).
  Stage 4 was typed in on top of that twice: whole, with the act's path let through (925 of 948), and as 4a alone
  (930 of 948, the same 18). A scratch run is not a build: it had no review, no startup checks for its new data,
  and no re-stamped recordings.
- **What was read blind.** B1 was read blind as doc 72a and B2 to B5 as doc 72b, each until a fresh reader had no
  must-fix; their `CHECKS.md` files have the verdicts. This document was then given whole to a fresh reader with no
  history, told to open no other document and to trace four scenarios. Every trace came out as intended and matched
  the tables. Its verdicts on that first assembly: B1 yes; B2, B3, B4 and B5 yes with small questions; stage 4a no,
  chiefly because the pick-up was specified two ways. It listed eleven choices it had to guess, eight contradictions
  and ten things not defined well enough. Each is mended in this text; the pick-up was typed into the scratch copy
  again and run. Its findings, and what was done with each, are in `72_engine_plan/BLIND_READ.md`. The parts that
  changed were then read three times more, each time by another fresh reader, on stage 4a alone and with scenarios
  of its own. In all three, every trace came out as intended. The second and third readers' verdict on stage 4a was
  yes, with questions; the fourth's, on the committed text, was no, for three narrow gaps where a kept state meets a
  plain one. Each of the three found a real fault in the design: that a thing lying broken could no longer be picked
  up; that today's own act code could move a thing that keeps a bar without the engine noticing; and that a ruling
  could write "dark" under a lantern's "lit", or a stopped walk could end at doors that were also blocked. All are
  mended, typed into the scratch copy and run, and answered in this text; all four reads are in that file. A fifth
  read, in the evaluation of 2026-12-04 below, found a fault of design too; a sixth, of the parts corrected after
  it, found faults in the text only. By the owner's bar stage 4a is not yet "concrete": five blind reads in a row found
  a fault of design in it, and a review after them found four more (below).
- **What was checked against the code.** Four fresh checkers with the code open read the first assembly, one part
  each: about 530 claims, of which six were false and twenty-seven inexact. All are corrected here. The false
  ones: the handlers' bodies lie in ten files, not eleven; stage 0 was said to wait on a decision that is about
  something else; appendix B said `take_item` takes from one stack only; a cross-reference in 4.3 named the wrong
  rows; 4.4 sent a question to the wrong decision; and a test row of 8.13 said both characters walk through after
  the pick-up. The checker of sections 8 and 9 also listed seventeen details the pseudocode left to a builder's
  guess; each is now written out.
  The lines changed after those checks were checked three times more, each time by a fresh checker on the
  diff alone. The first: 73 claims, one false (it said `result` takes no character, where it is told whose row it
  writes) and ten inexact. The second: 69 claims, two false (a count of lists that differed in four places, and a
  partial list of the decisions that gate a build) and five inexact. The third, on the committed text: 47 claims,
  three false and six inexact; the one that mattered said every writer of a loose thing's state goes through three
  functions, where three switched-off pilots write by other roads (8.4 now names them). All are corrected. The
  lines changed after that last check, among them the fourth read's corrections, have been checked by nobody.
- **What was checked against every existing path.** After the fourth read, three helpers surveyed the branch's
  code for every path that touches a part's states, a thing lying in a place, or where a character stands: 187
  rows, of which sections 8.1 to 8.13 had named about 60. Section 8.14 has the judgment of each group. It found
  three more faults in stage 4a, all mended and run, and about fifteen ordinary paths that would ignore a bar once
  a player can make one; those are listed as part of what 4b needs. Three of them were choices of the owner's.
  A checker then read 8.14 against the code: 55 claims, two false and seven inexact, corrected. The survey is a
  reading of code by helpers, and they named what they did not read.
- **The three rulings of 2026-12-04.** The owner ruled those three (11.1, items 16 to 18). Section 8.15 was typed
  into both scratch builds and played as one cellar in ten cases before it was written. The project's
  suite then passed 930 of 948 test files on stage 4a alone and 925 on stage 4 whole, each failing the very files
  it failed before. One checker read the new and changed lines against the code and the run: about 78 claims, none
  false and nine inexact, all corrected, and the cellar was played once more after. Reading every caller of a
  journey, and not only the function they share, showed that a road that forks charged its walk before the check;
  the check now stands in front of that walk. Section 8.15 was first read blind in the evaluation below.
- **A blind evaluation, 2026-12-04.** Two fresh readers with no history were given this document and the repository:
  one to plan day one and build B1, one to plan stage 4a and trace six situations the text does not work through.
  Both said yes, with small questions, but for one gap. Every finding was checked in the code or run before it was
  mended. The gap: `inside` followed only links that go deeper, so a part named beside the cellar at its own depth
  counted as outside the doors, and from it a character shut in took the staff and travelled (`s4a_3`). It is mended
  (8.3), typed into both scratch builds and run: the beside case is refused, and the output of the other six scripts
  did not change by a line. Also mended: a baseline of five failures the branch no longer has (0.1); a test row of
  B1 that failed as written, on "hand" and "heal"; the test pack of 190 names, never specified; the numbering and
  the commit; the seventh line of the block `held`; `cap`, never defined; an order to build 4a in; the loss of a
  thing behind one's own bar (8.15, D41); and two choices a player would see, listed as engineering (now D42, D43).
  The changed parts were then read blind again, and every added line was checked against the code: about 100 claims,
  one false (the next free Codex number is c218, not c216) and four inexact. The reader traced five situations and
  found no fault in what the engine does. It found four steps of the new build order that needed a later step, the
  rule for a part's inside written two ways, the seam a second way in leaves (8.3), `kept_line` reading the acting
  id against ground rule 3, and smaller gaps. All are corrected; `kept_line` was changed in both scratch builds too,
  and the seven scripts replayed unchanged. A last fresh reader checked those corrections on their own lines: every
  step now needs only what earlier steps bring, and the two readings of `inside` agree. Its remaining points (two
  changes of 8.5 in no step, the re-stamp, two section labels, the words of D15) are corrected, and those last
  corrections have been read by nobody.
- **A review, 2026-12-04.** A reviewer read this text as a builder, with the code open, and probed the rehearsal's
  functions. Each of its eight findings was checked here, and the four about what 4a's engine does were played on
  the scratch build first, where each failed as described: a pick-up took the staff that kept the doors barred when
  the player named the one at the barrel; a placing of one torch moved the whole pile, and taking part of it freed
  the bar; a broken pole could be placed to keep the doors barred, its line said so, and mending it barred them; a
  walk went out through a chute nobody had found while travel was refused. Each is mended and played again
  (`s4a_4`, eight cases), with the review's other findings: a loose thing's instance number (4.4), a bar on a part
  with nothing beyond it refused (8.3, 8.8), how long a thing keeps from all its causes and dead records dropped
  (8.8), the narrator's header (8.9), the note for a loose good (8.7), dependent changes in 4b (9.1), the reversed
  pair on the bench (9.5), B6's scope (5.2), stage 0's tests (6.3), and the D3 amendment. Two choices go to the
  owner as D44 and D45. Where the author disagreed with the review, the text says so: its two examples are tests of
  4a and of B3, not of B1, which has no positions and moves nothing. A fresh reader then checked those changes
  against the code that ran. It found two faults (two of 4b's checks in the wrong branch; `released`'s pseudocode
  short of its code), a walk that a part nobody has found could let through a bar, a thing found by where it lies
  alone, and claims marked run that no output showed. All are corrected; the two code faults were typed in and the
  scripts played again, and the whole suite was run on both builds after: the same files fail as before the review
  (8.13). The corrections after that last check have been read by nobody.
- **A review handoff, 2026-12-04.** A handoff written to have the reviews checked (kept outside git) listed 23
  findings: 14 about this plan and 9 about today's game outside it. Each of the 14 was checked here against the code
  and the scratch build, and the 9 by three read-only helpers, the worst three read again here. Played on the
  scratch build (`s4a_5`; each fault was first measured on the code before its change, in output not kept here): two
  piles taken from one box lot into a full pack lay under one id, so a move would take from the wrong one (now
  `to_pack` lays such a pile under a fresh id, 8.5); a brace and a spare at the same doors were one lot, and the
  first listed was taken (now a thing that holds something is never one lot with another and ranks after one that
  holds nothing, 8.7); salt could keep a tunnel lit (the rehearsal added a keeper list, superseded by D46);
  and "I set down the lamp" dropped raw griffon down. The owner settled the last case with D9 on December 9.
  The stop line is now told from where the walker stands (8.3; not played). One
  predicted fault did not happen when played: a line of two steps with its passage lost does not say nothing came of
  it (4.3). The author disagreed in part with two findings and says why: that live supports must be bounded (each is
  a thing a player chose to put there; 8.6), and that a walk through a part nobody has found can pass a bar (it
  falls back to every part only when the known ones give no way at all, and is stopped at a bar as before). A fresh
  reader then checked the first form of these corrections against the code that ran, and found that a tag put in
  `objects.yaml` would have changed acts in play (the act reads those tags), that the question for a brace and a
  spare could not be answered, that the whole-line rule refused ordinary lines, and that the build order and several
  quotes were wrong. The corrections were reworked as written above, typed in again, the scripts played and the
  whole suite run on both builds: the same files fail as before the handoff. The 9 findings outside the plan (an
  item box's receipts, history lost on arrival, finished work handed in by showing anything to the payer, the price
  of Blood Summons, a question that lets the narrator show an absent wolf, a failed discovery told as a dead end, a
  lesson bought by a question or a stale offer, abilities that do not cool down, and fifteen cards made again for
  one bad one) are reported to the owner and not built here; doc 42 governs that work. The reworked corrections were
  checked once more by a fresh reader: the pseudocode can be built from, and the claims that said more than the
  printed output were either played (R3 on fresh maps, R3b) or marked as measured on the code before the change.
  Those last corrections have been read by nobody.
- **Where earlier drafts of this failed.** At the exact behaviour of code the pseudocode calls. Three accounts of
  today's behaviour written from reading were wrong until they were run: the helper that debits a pack, a gift
  whose reply fails, and the cap for loose things. Stage 4's first draft was written before it was run, and a
  builder review found five faults in it. Since then nothing here is specified that was not run first, except
  what is marked `[not run]`.
- **What is not known** is in section 10. Everything about the real model's reading is `[unmeasured]`.
- **Line numbers will drift.** The names of functions will not. Each build's own touch list, made by search when
  it is built, settles counts and lists of callers.

**What this revision changed** (2026-12-03, after a blind read of the earlier draft).

| The earlier draft | Now |
|---|---|
| Told a builder to ask which tree to use | 0.1: the tree is chosen; whether building is authorized is a separate question |
| Put `pick_up` in stage 5 in three places and in stage 4 in one | Stage 4a only (7, 8.7) |
| Promised that B1 to B4 change nothing a player sees | 0.3 and 4.4: B3 changes the cap for loose things; its callers and the open ruling are listed |
| Promised place-wide pick-up in prose while its function refused one from the corridor | 8.3: one rule, specified and run, with both maps written out; the owner's to settle (D15) |
| Told the act's own list of the bar, and left it out of the narrator's general list | 8.9: one rule in five places, and the narrator's request recorded for each side after a reload |
| Left a builder to join docs 72a, 72b and 72c with sixty amendments | Section 4: the records, the rules, the contracts and the receipts as they stand, with the five-torches turn written out |
| Had no interface between 4a and 4b | 8 (the placing with no caller), 9.1 (what 4b adds), 9.3 (four lines worked through), with the suite showing the line between them |

---

## Appendix A. Every new line, for the owner to read

Every other line in this document is one the game prints today, kept word for word. These name no person, so a
shared log can put a name in front (doc 45, rule 7).

**Builds B3 and B5 (D5, approved 2026-12-09).** Kept in `data/rules/moves.yaml` (4.4).

| When | Proposed words |
|---|---|
| A thing in hand is set down | "Left here: {what}." |
| A loose thing is taken in hand | "Now in hand: {what}." |
| A thing on the ground goes into the pack | "Now in the pack: {what}." |

Kept word for word from today's `on_drop`: "Left here: {what}. Items left behind vanish after {days} days."

**Stage 4a (D21).** Kept in `data/rules/moves.yaml` and in `data/rules/features.yaml`, block `held` (8.2).

| When | Proposed words |
|---|---|
| A thing is put at a part, from the hand, the pack or a slot | "Left at {part}: {what}." |
| A thing lying in the place is put at a part without being lifted | "Now at {part}: {what}." |
| The same, put away from any part | "Now lying apart: {what}." |
| A thing set down starts to keep a part in a state | "{Shows}: {part}. {What} keeps it so." As played: "Barred: the doors. The ash quarterstaff keeps it so." |
| What kept it is taken, broken or gone | "No longer {shows}: {part}." As played: "No longer barred: the doors." |
| The same, and a state it was masking shows again | "{Shows} again: {part}." As played: "Dark again: the old tunnel." |
| One of two things that kept it is taken | "{What} is free. Still {shows}: {part}." |
| A walk is stopped, for a character who is with the thing | "The way through {part} is {shows}. {What} keeps it so." |
| A walk is stopped, for a character who is not | "The way through {part} is {shows} from the other side." |
| A pick-up of a thing on the other side of a shut way | "Nothing of that kind is within your reach here." |
| A pick-up the mover refuses for any other cause but weight, full hands or a full pack | "You cannot get to that from here." |
| A magic thing is sensed across a way a thing keeps shut (8.15). Sent to the narrator only; the player does not read it | "{What} is sensed, not seen: they do not know just where it lies or what it touches, and cannot reach it from where they stand." |
| Two things a pick-up could mean, equally, lie at different parts (8.7; D44) | "Which one: " and each thing as "{what} that keeps {part} {shows}" when it holds something (two such at different parts: not played), "{what} at {part}", or "{what} in the open" when it lies at no part, joined by ", or ", and "?". As played: "Which one: the ash quarterstaff at the doors, or the ash quarterstaff at the barrel?" |
| A loose good the pack cannot take (8.7) | "No room in your pack, so you leave {what} where it lies.", the words the ground's row already uses (8.5) |
| The narrator's list of parts while a thing keeps any way of the place shut (8.9). Sent to the narrator only | "THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):" in place of "... the player can go to each; ..." |
| What did not fit the pack (a change to today's note, which ends "on the ground here.") | "No room in your pack, so you leave {what} where it lies." |

In the lists a model is sent: " {Shows}: {what} keeps it so." and " {Shows} from the other side." at the end of a
part's line; " (at {part})" at the end of a thing's words in the narrator's and the reader's lists; "at {part}" as
the last of a loose thing's words in an act's list, as in "the boat pole (long, iron shod; at the doors)".

One thing to weigh: "Left at {part}: {what}." does not say that items left behind vanish after three days, though
a thing that keeps nothing still does.

**Not written yet (D31).** Six stand-in sentences for a new `stored` row (`data/rules/failures.yaml`), needed
before `store` is moved. And `stood.left` has six lines ("You leave {what} where it is.", "You set down {what}.",
"You put {what} down and leave it.", "You leave {what} behind.", "You don't take {what}.", "You let {what} be.")
that serve a thing set down by choice and a thing that did not fit alike; a `left` row now says why it was left
(its `cause`), so a line could be chosen by it once the lines are written.

---

## Appendix B. Existing functions the pseudocode calls

Read on 2026-12-03 in the trial branch. Line numbers will drift; the names will not.

| Function | Where | What it does, as read |
|---|---|---|
| `inventory._stem` | `engine/inventory.py` 76 | "-ves" to "-f"; drops "es" after ch, sh, ss, x; drops a final "s" when the word is over three letters and does not end in "ss" |
| `inventory.find` | `engine/inventory.py` 246 | Scores an item by how many of the asked words are inside its display name, good, material and base name; "the, my, a, an, some, of" are dropped and each asked word has its trailing "s" letters stripped; the first best wins, or none on a tie when `unambiguous` is set |
| `inventory.take`, `take_item` | `engine/inventory.py` 268, 347 | `take` is `find` then `take_item`. For goods, `take_item` on its default path draws the count across the stacks the pack would stack the chosen one with, in the pack's order, starting from the first of them and not from the chosen one; for gear it removes the one piece. With `exact=True` it takes from the chosen lot only (4.4) |
| `inventory.add` | `engine/inventory.py` 209 | Tops up like stacks, then new stacks while the bag has room; returns what did not fit, or none; `credited` says which stacks got how many |
| `inventory.move_lots` | `engine/inventory.py` 320 | Moves an exact quantity between two bags by lot id |
| `inventory.stack_size`, `fits`, `interchangeable_lots`, `same_stack`, `alike` | `engine/inventory.py` (combined B3) | Stack size, capacity for a new item, and whether lots stack with all material properties intact. `same_stack` is an alias for `interchangeable_lots`. `alike` compares gear ignoring its ID. |
| `inventory.ground_items`, `leave_on_ground`, `pick_up` | `engine/inventory.py` 413, 420, 425 | The items lying at a place, less those there longer than `ground_days`; append one; find one by name and take it off the list |
| `inventory.label`, `make_good`, `is_good` | `engine/inventory.py` 188, 171, 119 | A name with " xN" for a stack; a new item of a good; the good a name is, or "" |
| `objects._STOP`, `_words`, `same_thing` | `engine/objects.py` 25, 28, 60 | The small words; a name's words with a trailing "s" stripped from words over three letters; whether two names are one thing |
| `objects.here`, `carried`, `find` | `engine/objects.py` 208, 221, 226 | The things lying at a place that can be seen and have not faded; loose things a character carries; the one a phrase means, needing one word of its name |
| `objects.take`, `drop`, `change`, `make` | `engine/objects.py` 240, 259, 275, 101 | Take in hand, returning "", "heavy" or "full"; set down where they stand; change a thing's state, deleting it when gone; make a loose thing at a place |
| `objects.trim`, `_faded`, `displace` | `engine/objects.py` 307, 203, 320 | The cap for loose things at a place; whether a thing has lain past `fade_days`; a thing stops marking a spot when it is moved |
| `objects.within_reach`, `lying_unmarked` | `engine/objects.py` 214, 158 | The loose things an act of this character may name; the loose things the place's marks do not already tell, as the narrator is given them |
| `equipment.unequip` | `engine/equipment.py` 75 | Takes an item off a slot and puts it in the pack. The mover's worn to ground pair does not call it |
| `to_pack` | `scenes/inventory_actions.py` 61 | Adds to the pack; writes a `gained` row with `say` and no facts; what does not fit is left on the ground with a note and a `left` row |
| `find_key`, `refuse_key` | `scenes/inventory_actions.py` 134, 143 | The key item a name means; refuse an act on a key item when the pack has no match |
| `carried_named`, `drop_object`, `take_object` | `scenes/inventory_actions.py` 431, 437, 398 | The thing in hand whose name holds every word said; set it down; pick up a loose thing, into the pack if it is a good, else in hand |
| `on_drop`, `on_discard`, `on_pick_up`, `on_store`, `on_retrieve` | `scenes/inventory_actions.py` 451, 239, 475, 1085, 1102 | As set out in 4.6, 8.7 and 5.3 |
| `ledger.add`, `ledger.told` | `engine/ledger.py` 87, 132 | Writes a row of a declared kind, with facts when given, stamped with the open operation; hands each row's `say` to the narrator once |
| `console.ledger`, `console.note`, `console.action_result` | `ui/console.py` 496, 475, 480 | A small mechanical line; a bracketed note; a note that also records the step's result on the operation |
| `refuse`, `refuse_for`, `failed` | `scenes/world.py` 2851, 2858, 2892 | A `refused` row, the note, and the line halted when the kind says the rest needs this step; a `failed` row for a step that was tried and not got, with no note |
| `operation.transfer`, `operation.current` | `engine/operation.py` 188, 229 | Appends (actor, flow, name, row) to the open operation's list of moves; the open operation, or none |
| `prepare_step`, `execute_deed` | `scenes/world.py` 2198, 2155 | Calls `prepare_<kind>` outside any operation; then the step's operation |
| `hold`, `owe_place`, `line_mark`, `release` | `scenes/world.py` 1898, 1921, 1917, 1934 | Keep each line an operation says; put a line's marker first in a later step; find it; show what stands before the first marker at commit and queue the rest behind the passage |
| `stood_standin`, `failures.stood_lines`, `stood_any` | `scenes/world.py` 2066; `engine/failures.py` 84, 98 | The plain lines shown when a passage cannot be written |
| `told.say` | `engine/told.py` 12 | The n-th line of a key in `told.yaml`, with facts filled in |
| `features.here`, `depth`, `now_of`, `change`, `obstruction`, `open_now`, `register`, `lines` | `engine/features.py` 76, 80, 195, 205, 250, 265, 303, 513 | The parts of a place; how deep a part lies; a part's states that still hold; an act's change to a part; whether the part is shut in itself, and why; a new part; the narrator's list of parts |
| `targets.targets_for` | `engine/targets.py` 66 | The list of people, parts, things and roads an improvised act may name, each with a code |
| `walk_to_part`, `reach_part` | `scenes/part_actions.py` 765, 778 | A walk to a part of the place, refused when the part is closed; the character arrives at a part |
| `advance`, `narrate`, `place_passage_request` | `scenes/world.py` 635, 4488, 4528 | Minutes pass; the narrator is asked for a passage; the request it is sent is built |
| `on_look`, `on_other` | `scenes/world.py` 5429, 7029 | The handler of a look; the handler of an improvised act |
| `act.shape`, `ask`, `validate`, `_chain`, `apply`, `feature_state` | `engine/act.py` 166, 288, 463, 565, 1302, 1298 | The grammar a ruling is written against; the request; the checks of a ruling; the chain that drops changes; the writes of the changes that stood; the state a change names |
| `ActChange`, `ActRuling`, `ActionIntent` | `llm/contracts.py` 1960, 1987, 470 | One change of a ruling; a ruling; the reader's reading of a step |
| `gateway.generate` | `llm/gateway.py` 184 | Asks a model, and asks again with the reason when the answer breaks its contract |
| `ws.player_of`, `ws.can_store`, `ws.pack_slots` | `scenes/world.py` 230, `scenes/inventory_actions.py`, `scenes/passive_hooks.py` 186 | The saved record of a character; whether an item box is here; the pack's size, for the scene's own character |
| `store.load_place`, `save_place`, `save_player`, `character_rows`, `next_object_incarnation` | `storage/campaign.py` 1125, 1130, 737, 661, 520 | Load and save a place's state; save a character's record; the save's own way from a character's id to its row; the next number of the save's counter |
| `tools/purity.py` `EFFECT_ALLOWED_FILES` | `tools/purity.py` 42 | The one file allowed to write a fighter's effects; a test fails on any other writer |
| `features.entry_of` | `engine/features.py` 498 | The part an arriving character is put at: the part marked `entry`, else the first part at depth 0 (read 2026-12-04) |
| `objects.name_of` | `engine/objects.py` 91 | "the" and the name, with any article or count it came with taken off: "some salt" is "the salt" (read 2026-12-04) |
| `items.display_name`, `items.make_raw` | `engine/items.py` 178, 228 | The name an item is shown by; a raw material made as an item, named "raw <material>" (read 2026-12-04) |
| `quests.plural` | `engine/quests.py` 134 | The game's plural of a name. It turns any final "f" into "ves", so it is wrong for "staff" ("stafves") (read 2026-12-04) |
