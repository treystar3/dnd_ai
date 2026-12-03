# 72. The engine plan

**What this is.** One plan for the engine's rewrite. It ties together the direction (doc 67), the map of what exists
(doc 70) and the survey of the two trees (doc 71), and carries the plan a step further: each commitment now names the
code it grows from, how it is held in place once built, and what it replaces.

**Status.** A proposal, written on 2026-12-03 at the owner's request ("I want to tie in your engine plan and refine it
further"). Nothing in it is approved, built or measured. It changes no code. It has had a fact check (section 10) and
no fresh reader.

**Where it stands among the others.** Doc 67 says what a player should be able to do. Doc 70 is the evidence: what
the code holds, part by part. Doc 71 is the evidence about the two trees. **This is the plan.** Where it differs from
the plan sections of doc 70 (its sections 2, 4 to 7 and 9), this stands.

---

## 0. Read this first

### 0.1 The plan on one page `[mine]`

1. **The engine is not replaced. Seven commitments are added to it,** and the handlers are moved onto them one kind
   of action at a time.
2. **None of the seven is new machinery.** Each grows from something the code already does in one corner: the list an
   improvised act is given, the read-only step before an operation, the one function coin moves through, the plain
   line the game shows when the narrator fails, the fence that keeps a fight's effects in one module.
3. **Each is held in place by a fence,** in the way the project already fences a fight's effects: a test that names
   the one module allowed to write, or a count that may only fall. A kind that has been moved cannot slide back.
4. **The trial branch is where it stands,** if the owner accepts the 45 Codex features that run for every player
   (doc 71). Of those, a third are forerunners of the commitments, most are game content to carry through unchanged,
   and three need a ruling.
5. **The 50 features that are off or tools-only come out first.** Where the review of 2026-12-01 judged an idea among
   them worth building, the idea is kept and built once, inside a commitment (section 4).
6. **The work is smaller than the files suggest.** The 41 handlers' own bodies are about 2,000 lines, spread over
   eleven files; 960 of them are in the 7,000-line main file, and the rest of that file is the turn and shared
   helpers.
7. **Three later changes are the test of the plan** (section 1): adding a kind of action, adding a store or a kind of
   lasting fact, and replacing the reader. Each must be a tweak when the plan is done.

### 0.2 How claims are marked

- `[checked]` read or counted by me on 2026-12-03; section 10 gives the command or the lines.
- `[counted: KINDS]` from the script whose output is `docs/design/72_engine_plan/KINDS.md`.
- `[read: S03]`, `[read: T4]` read by the survey of that name in doc 70's or doc 71's folder.
- `[owner]` the owner's words or decision, with its date.
- `[mine]` my judgment. Every "what the plan does" is `[mine]`.

The code claims are about the trial branch, `codex/trial-62`, unless a line says otherwise.

---

## 1. What the engine is for, and the test of this plan

**The aim, in the owner's words.**
- "It shouldn't be that anything is possible but that the game responds and feels alive" `[owner, 2026-12-01]`.
- "The infrastructure the game is built on should be scalable and easily modifiable" (`GOALS.md`, "How it is built").
- "I want this iteration to require more tweaks and refinement not a full rewrite" `[owner, 2026-12-03]`.
- Several players in one game later; everything built now compatible with it `[owner, 2026-12-02]`.

**The limits.** The engine decides every number and every change of state. The model is Gemma 4 12B on the player's
own card, 60 seconds of model time for the longest turn. No regex or word list decides meaning. No patch for a single
scenario.

**The test `[mine]`.** A plan that aims at "tweaks, not a rewrite" should name the changes it expects and show each is
small. Three are certain to come:

| A later change | What it must cost when the plan is done |
|---|---|
| A new kind of action | One row in the table of kinds and one rule of three parts. No other handler is opened. |
| A new store for things, or a new kind of lasting fact | One line in the list of what a character can reach, and one row in the mover's table. No handler is opened. |
| A different reader of the typed line | A new `read()`. No rule is opened, because a rule receives references, not words. |

Today the second opens many handlers: a new store means another finder in each handler that looks things up
`[read: S03]`. And the trial readers were added as branches inside the turn: about twenty sit in front of the
handler `[read: S01]`.

---

## 2. The seven commitments

Each has five parts: what it is; what it grows from; what it replaces; how it is held in place; the first build.

### 2.1 One list of what a character can reach (commitments 1 and 2)

**What it is.**

```
reach(actor) -> [Ref]                    # everything this character holds or can act on, where they stand
    Ref = (store, id, name, state)       # store: pack, hand, worn, key item, lying here, fixed here, person here,
                                         #        way out, ware for sale, ...
bind(actor, step) -> bound step | refusal | question
    for each slot the step's kind declares:
        resolve(actor, the slot's words or code, among = the stores this kind may act on) -> Ref | none | several
resolve(...)                             # one scoring rule, one way of reducing a word to its stem
```

**What it grows from `[checked]`.** Two lists are built today, for two readers, and they cover different things.

| | The reader of the typed line (`world_prompts.interpret_request`) | An improvised act (`targets.targets_for`) |
|---|---|---|
| People here | yes, by id | yes, by code |
| Places and ways out | places, by id | roads, by code |
| Pack, key items, things on the ground, the item box | by name only; the pack and the box only when the words are about them or the list is short | the pack as words (its first twelve) with **no code**, so no change can land on a pack item |
| Wares, abilities, recipes, the board | wares and abilities with an id, the board by number, recipes by name; each only when the words are about it or it is short | abilities as words, **no code** |
| Loose things lying here | by name only, and only those the place's marks do not already tell | yes, by code |
| Things in a hand | **no** (two trial readers show them) | yes, by code |
| Parts of the place | some, listed among the places | yes, by code |
| Situations and their parts | **no** | yes, by code |

So the shipped reader of a line is not shown a thing in the character's hand, and an improvised act sees the pack
only as words: it cannot name a pack item, so nothing it rules can land on one. That gap is doc 68's c218 and half of
the fleece fault. `reach()` is the union of the two, built once, and both requests are made from it, so every name a
model is shown has a reference behind it.

Binding has a place to live as well. Before a step's operation the turn already runs `prepare_step`, outside any
operation and with the write fence armed: a write made there directly is a fault `[checked]`. What a prepare must
change first (the talk's walk to someone elsewhere, a hand-in) it does as an operation of its own. Three kinds have a
prepare of their own (talk, give, ability); move and buy are prepared by code inside `prepare_step`. Eight blocks of
trial branches sit in front of them.

**What it replaces.**
- The 56 look-ups of a typed name in a pack, in gear or among carried things, 22 of them in the handlers' own bodies
  and the rest in their helpers `[counted: S03, KINDS]`; about thirty finders and four plural rules `[read: S03]`.
- Doc 68's c218. Doc 39's typed slots are what `bind` fills.
- In time, the repairs that bind by word pattern after the reading (a near-miss target, the one person the line
  names, an item the line must name) `[read: S02]`.
- It absorbs two Codex features that run for every player: the check of an improvised ruling's changes to carried
  things against the player's own words (c201), and the settling of each person an act names before anyone appears
  (c100) `[read: T1, T5]`.

**How it is held in place.** A counting test: calls to a finder outside the resolver may only fall. The project has
this pattern already for word patterns in the turn and for `self.player` `[read: S09]`.

**The first build.** `reach()` and `resolve()` with no caller changed, and a tool that runs the 307 recorded readings
and the kept recordings through the old finders and the new one and lists every difference. Each difference is then
ruled a fix or a fault before any handler uses it.

### 2.2 One mover (commitment 3)

**What it is.**

```
move(actor, ref, to, n, why) -> row
    refuse unless data allows this pair of stores for this kind of thing     # one table in data/rules
    change the stores                                                         # the only code that does
    return result(row(kind by the table, of=actor, thing, n, from, to, why))
```

**What it grows from.** Coin already moves through one function, `purse.move`, at 40 call sites, with its row written
inside `[read: S06]`. Most things enter a pack through `to_pack`. `operation.transfer` (c102) records a move for the
passage check, at 13 sites. Lots are moved by id in `move_lots`. A gift is kept in the receiver's possessions with
its giver (c169), and gear is claimed from the saved shelf inside the paying transaction (c179) `[read: T4]`.

**What it replaces.** About 45 places that move, make or destroy a thing, many of which write no row `[read: S03]`.
Doc 68's c217. A sale that destroys the item and a gift to a hire that becomes a label are moves with no receiver
today; the table gives each a named end ("sold on", "used up") so nothing leaves without a row.

**How it is held in place `[checked]`.** The project has a rule of exactly this shape for a fight. `tools/purity.py`
names the one file allowed to write a fighter's effects (`EFFECT_ALLOWED_FILES`), the one allowed to write health,
with nineteen named exemptions, and the one allowed to write position, with one. Tests fail on any other writer. The
mover gets the same: the stores of things are written in the mover's module and nowhere else.

A stronger check exists and is optional. `storage/material_writes.py` (c182) watches the rows the database actually
changed during an operation, and `engine/road_aid_writes.py` (c210) compares them with what the step was allowed to
change `[checked]`. The review of 2026-12-01 ranked that idea first of sixteen: three injected faults rolled back and
no honest action lost `[read: doc 64, 6.2]`. It can be pointed at the mover in tests without being in a player's
turn.

**The first build.** `move()` and its table with no caller changed, then the purity rule set to list today's writers
as exemptions. The list of exemptions is the work left, in plain sight, and it may only shrink.

### 2.3 A result is declared (commitment 4)

**What it is.**

```
result(row) -> row
    add the row to the turn's record
    hold the engine's own line for it, ahead of this step's prose
    # the narrator is sent the row; the checks on its passage read the row
```

**What it grows from `[checked]`.** The game already has a plain line for every kind of row. `data/rules/failures.yaml`
holds a list of lines under `stood` for each of the 24 kinds ("gained", "paid", "left", "refused" and the rest),
written in the owner's line pass, and `failures.stood_lines` fills one from a row's facts. Today it is called at
seven places: when the narrator cannot write the passage and the player is shown those lines alone; when a step that
was never shown is recovered at load; and in five special cases. It is never shown as a matter of course. The plan
uses the same lines for every result, first, and the prose after.

So doc 69's four features are one idea already half built:
- **the result before the prose** is the stood line shown first;
- **the result alone** is today's stand-in, unchanged;
- **a step that does not happen leaves a row** follows from commitment 6;
- **a passage held to counts and sums** reads the same rows.

**What it needs that is missing.** A stood line is filled from a row's `facts`. 44 of the 62 calls that write a row
give it none, and 12 give it neither facts nor a line of its own (counted by the fact check). The row for a gain into
a pack is among them. Every row that changes what a player holds must carry facts.

**What it replaces.** Results printed as notes: 558 `console.note` calls, of which nobody can say how many are
results `[counted: S06]`. Doc 69's `settle_page` is not needed: the order comes from `result()`, not from reordering
what a step printed. It builds on `console.action_result` (c138), which already stores a step's result and its facts
on the operation at 84 call sites, and on the saved receipt of each step (c175) `[read: T3, T4]`.

**How it is held in place.** Two counts that may only fall: notes printed inside a handler that has been moved, and
rows of a kind in the protected list written without facts.

**The first build.** `result()`, the list of protected kinds in data, and the facts added to the rows `to_pack` and
`purse.move` write. Those two functions cover about 70 call sites between them, so most results gain their line
before any handler is opened.

### 2.4 One view of what holds on a person or thing (commitment 5)

**What it is.**

```
holds_on(id, viewer) -> [{kind, since, until, source, known_to}]     # read only, over the homes that exist
place(holder, kind, until, source, known_to) -> result(row)          # a lasting fact made by an act
end(hold, why) -> result(row)
```

**What it grows from.** The registry of entities, with states checked against data and every change published; its
field for "a condition and the minute it ends" has no reader `[read: S04]`. A fight's effects are rows whose kinds
are data, written by one fenced module. A creature can already carry an identity of its own from one fight to the
next (c121), which is the start of one id for a fighter inside and outside a fight `[read: T2]`.

**What it replaces.** Nothing is merged. The view reads the eight groups of homes as they are `[read: S04]`.
Trial 62's hold moves from the acting player's record onto the one it is about (doc 70, section 3.9).

**What it settles.** c181 removed what an improvised act did to the world by itself on a success: bar a way, make a
place safer, spread news `[read: T4]`. Under this commitment those are holds. An act's ruling names one from the list
of changes; the engine checks it as it checks any change; `place()` writes it with a row and an end. That is neither
the old automatic effect nor Codex's question to the player. Section 8 asks the owner which of the three is wanted.

**How it is held in place.** The same rule as the mover: holds outside a fight are written by `place` and `end` only.

**The first build.** `holds_on()` as a read with no caller, and a tool that prints it for every person and thing in
the kept recordings, to see what the eight homes hold between them.

### 2.5 A rule in three parts (commitment 6)

**What it is.**

```
prepare_<kind>(actor, step)        # bind, and refuse what can be refused before any model is asked.
                                   # Returns a bound step, a refusal or a question.
ask                                # a model call, made outside the transaction, as today (engine/asked.py)
on_<kind>(actor, bound, answers)   # check the answers first; then apply.
                                   # Writes only through move, purse.move, place, end. Looks nothing up.
```

**What it grows from `[checked]`.** The three parts exist as phases of the turn: `prepare_step` under the write
fence, then the operation, with a model call that must not sit in a transaction asked outside it. What is missing is
that only three kinds have a `prepare` of their own, so every other handler binds, checks and writes in one body. The
improvised act already keeps its parts apart, in this order: it asks outside the transaction, or reuses a kept
ruling; then checks the answer; then resolves `[read: S05]`. So a rule's check has two halves, as above: one before
the model, one on its answer.

**What it replaces.** The second half of doc 69's c222: a check that refuses writes its row because refusing is
`result()` of a refused row. No handler has to remember to.

**How it is held in place.** The fence already faults a write inside `prepare`. For a moved kind, a test fails if its
`on_<kind>` calls a finder, and the mover's rule fails if it writes a store directly.

**The first build.** One kind, end to end, as the rehearsal doc 70 asked for: `drop`, 23 lines today with two finders,
one move and two saves `[counted: KINDS]`.

### 2.6 The acting character's id throughout (commitment 7)

**What it grows from.** An actor context for each character; saved state already kept by character, place or
campaign `[read: S07]`. On the trial branch also: one screen holds a character (c137), each typed line is a receipt
(c138), a kept view for each character (c139), rulings read the acting character's real neighbours (c177), and a
scene can be opened for each character (c178) `[read: T3, T4]`.

**What it replaces.** 792 uses of `self.player` in the scenes, 88 of them in the handlers' own bodies
`[counted: S07, KINDS]`.

**How it is held in place.** The counting test that exists: `actor_632_test` pins the count of `self.player` in the
scenes.

**The first build.** None of its own. Every other commitment takes `actor`, so each kind moved stops assuming one
player.

---

## 3. How the 45 Codex features that run for every player sit with the plan

Doc 71 lists them. Set against the commitments they fall into three kinds `[mine, from read: T1 to T6]`.

| | Features | What the plan does |
|---|---|---|
| **Forerunners of a commitment** | c100, c201 (binding); c102, c169, c179 (moves); c138, c175 (results); c121 (one id); c137, c139, c140, c177, c178, c180 (the acting character); c159, c160 (the reader) | Built on. Each is absorbed into its commitment when the kinds that use it are moved. |
| **Game content** | Hunting and the wild (c104, c105, c107, c108, c110, c111, c112); the starting gifts (c114, c118, c119, c122); gear (c133 to c136); c101, c103, c106, c109, c171, c172, c202, c207; the inert halves of c130, c131, c132, c170 | Carried through unchanged. The safety net of stage 1 records what each does before the kind it lives in is moved. |
| **Needs a ruling** | c181 (took away an act's effects on the world). Two listed above need one too: c202 (a quest site no longer searches by itself) and c169 (a gift costs one more model call and can be refused) | Section 8. |

That is 16 forerunners, 27 of game content and c181. The forty-fifth is c210, trial 62 itself: a forerunner of
commitment 5, rewritten in part (section 2.4).

---

## 4. How the 50 that are off or tools-only sit with the plan

All 50 leave the tree in stage 0. The review of 2026-12-01 judged sixteen approaches across the whole sandbox, on and
off `[read: doc 64, 6.2]`. Where the verdict was to build or keep, the idea is built once inside a commitment. Which
features carry which approach is my matching, except where the review names them.

| The review's verdict | The approach | What the plan does |
|---|---|---|
| 1. Build | The engine checks what was written against what the rule may change (c182) | Kept as the mover's fence, with c182's watcher as an optional test-time check (2.2). The purchase-only code leaves. |
| 2. Build next | One reader given the engine's real options, bound to the same rule a button uses | Commitments 1 and 2: one list, and a button and a typed line bind to the same reference (2.1). |
| 3. Build | Each deed owned by its character | Already on (c175, c177 to c180; c176 is off). Commitment 7. |
| 4. Build the pattern | Consequences stored where later rules read them | Commitments 3 and 5: a thing and a lasting fact each have one holder and one reader. |
| 5. Build | Rich context for the narrator and an exact account of the outcome | Commitment 4: the narrator is sent the rows. |
| 6. Keep, narrowly | An exact offer with confirmation for a consequential choice | c181's preview. The owner's ruling (section 8). |
| 7. Keep | Separate permission for lasting effects, judged from the change | `place()` checks the change itself (2.4). |
| 8. Keep as a record | The whole statement kept with each act | Already on (c175). |
| 9. Research branch | A trained reader | Stage 5, after the formats stop changing. |
| 10. Shelve | A backward planner | Leaves. |
| 11 to 15. Drop | Other readers; second opinions and vetoes; strict word-span front doors (c200, c208, c209); a reader for each domain; a narrator composer | Leave. |
| 16. Offline only | A page checker in line | Stays a tool. |

The lessons doc 62 drew from that review are the plan's in other words: "Checks that read the committed change kept fulfillment;
checks that judge from words or action kinds lost it", and "the reader needs the engine's real options"
`[read: doc 64, 6.2]`.

---

## 5. One turn, after the plan

The outer function is today's `turn()`. `prepare_step` and the operation are today's.

```
turn(actor, line):
    plan = read(actor, line, shown = reach(actor))    # MODEL. Today's reader first; the one reader later
    for step in plan, in order:
        bound = prepare_step(actor, step)             # today's read-only phase; it now calls prepare_<kind>
        if bound is a refusal:  result(its row); halt or go on, as the kind says today
        if bound is a question: ask the player, as today
        with operation("action:" + step.kind):        # today's: one transaction, one record
            answers = ask(...)                        # model calls, asked outside, as today
            on_<kind>(actor, bound, answers)          # writes only through move, purse.move, place, end
    tell(actor)                                       # each step's stood lines, then its prose
    # if the prose cannot be written, or contradicts a row: the stood lines stand alone, as today
```

---

## 6. The order of work `[mine]`

Each stage gets its own design, taken to the bar (doc 70, section 0.2), before it is built. No stage adds a switch.

| Stage | What | Deletes |
|---|---|---|
| **0. The tree** | The owner accepts or strikes the 45. The 50 leave, the largest groups first: the contract pilot, purchase authority, investigation, lodging, declarations, support, journeys, deed first, compound routing `[counted: S02]`. With them go the eight branches in front of `prepare_step` and about twenty in front of the handler `[checked; read: S01]`. The working line's f867 and uncommitted work come in; the save version is renumbered. | About 17,800 lines; 25 switches |
| **1. The safety net** | A re-stamp that says what changed and refuses what was not named. A recording of what each kind does today on each of its branches. | |
| **2. The commitments, built once** | `reach` and `resolve`; `move`; `result` with facts on the rows of `to_pack` and `purse.move`; `holds_on`. No handler is opened. Each fence is set at today's count. | The finder nothing calls and the four tags no code reads by name |
| **3. Kinds moved** | A few at a time. Each feature names the behaviour it changes. | That kind's look-ups, moves, notes and saves |
| **4. Holds** | `place` and `end`; the improvised act's list of changes opened to them and to `move`; trial 62 re-homed. | The older ruler; three odds formulas of four |
| **5. The one reader** | Measured in a bench outside the game first. | The intercepts, repairs and audit, as each is shown unneeded |
| **6. Asking the world as one mechanism; the party's round** | Doc 67, sections 6 and 11. | |

**The size of stage 3 `[counted: KINDS]`.** The 41 handlers' own bodies are 1,999 lines. `talk` is 363 of them and
`wait` 180; 33 of the 41 are under 60 lines. The bodies hold 22 finder calls, 16 moves, 37 notes, 68 refusals, 32
saves and 88 uses of `self.player`. These are floors: a handler does more through the helpers it calls. About 110
test files call a handler directly.

**The order inside stage 3 `[mine]`.** The kinds that handle things first, because two commitments pay off there and
the bodies are small: drop, pick up, store, retrieve, show, discard, use, equip, sell, give, then buy, craft, forage
and commission. `talk` last, as a design of its own.

**Stages 0 to 3 have no model in them.**

---

## 7. What paper cannot settle

| Unknown | The check | Needs |
|---|---|---|
| Whether the suite passes on the trial branch | Run it, with the stand-in model | The owner's word. Asked on 2026-12-03; the answer was "not yet". |
| Which thing a line picks, old finders against `resolve` | The tool of section 2.1 | Nothing |
| Whether every result has facts for its line | A search of the calls that write a protected row | Nothing |
| What the 45 do in play, kind by kind | The recordings of stage 1 | Nothing |
| Whether a moved handler is smaller and plainer | The rehearsal on `drop` (2.5), in a throwaway copy | The owner's word: this session changes no code |
| Whether the model fills typed slots well enough | A bench outside the game, bars first | A window on the owner's card |
| The time on the least card | Price the new requests with the budget's own estimate; then one real run | Paper first; then a card |

---

## 8. Yours to decide

These gather the open decisions of docs 70 and 71. The first three shape everything after.

1. **The tree: do you accept the 45 features of doc 71, section 2, as part of the game,** with any you name struck
   out? If yes, the engine stands on the trial branch.
2. **What an improvised act may do to the world by itself on a success** (c181). Three courses: as it was before
   c181, the effect lands whenever the old path would have made it; as Codex built it, the player is asked first,
   which ships off, so today nothing lands and nobody is asked; or as section 2.4 has it, the ruling names the change,
   the engine checks it and places it as a hold with a row and an end. I recommend the third. Your row for f603
   stands until you say.
3. **May a change still be built as a second path behind a switch?** I recommend no: a change replaces what it changes
   in the same feature, and a model is measured in a tool outside the game.
4. **Are the handlers moved onto the commitments now** (stages 2 and 3)? I recommend yes.
5. **c202 and c169:** is a quest site searched only when the player chooses, and does a gift cost a model call and
   allow a refusal? Each is on today with no decision of yours behind it.
6. **Are the three records of a thing merged?** I recommend not now (doc 70, section 3.3).
7. **Does feature work on the working line pause** while kinds are moved?
8. **The suite on the trial branch:** you said not yet. It stays the first check of stage 0.
9. **A window on your card** for the reader's bench, when stage 5 nears.

Doc 70's question about `settle_page` as a bridge is withdrawn: section 2.3 needs no bridge.

---

## 9. What changed from doc 70, and why

| Doc 70 said | This says | Why |
|---|---|---|
| A new `bind` step in the turn | `bind` is the read-only `prepare_step` that exists | I read it: the phase and its fence are there; only three kinds use it |
| A new function declares a result and gives it a line | The line is the stood line the game already has for each kind of row | I read `failures.stood_lines`; doc 69's four features are that one path used always |
| `settle_page` as a possible bridge | No bridge | The order comes from `result()` |
| The commitments are "held" by counting tests | Each has a named fence, two of them write-path rules as in `tools/purity.py` | The project already fences a fight this way |
| Trial paths are removed | The 50 leave; the ideas the review judged worth building are built once inside commitments | The review of 2026-12-01 |
| In its first draft, a lean to the working line | The trial branch, if the 45 are accepted | Doc 71 |
| The cost of moving the handlers is "41 kinds" | The handlers' own bodies are 1,999 lines, 33 of 41 under 60 | Counted by script |
| An improvised act's lost effects were not mentioned | They return as holds (2.4), subject to the owner | Doc 71 found c181 |

---

## 10. How far to trust this

- **It is a plan on paper.** No part of it has been built or rehearsed.
- **What I read myself for this document `[checked]`:** `prepare_step` and `prepare_talk` (`scenes/world.py` 2198 to
  2262); every `def prepare_` under `scenes/` and `engine/`; `failures.stood_lines` (`engine/failures.py` 78 to 100)
  and the keys under `stood` in `data/rules/failures.yaml`; the head of `tools/purity.py` and its rule names; the
  head of `storage/material_writes.py` and of `engine/road_aid_writes.py`; `targets.targets_for`
  (`engine/targets.py` 60 to 128); `world_prompts.interpret_request` (`scenes/world_prompts.py` 79 to 125).
- **The sizes of the kinds** are from `docs/design/72_engine_plan/KINDS.md`, made by a script that reads each
  `on_<kind>` body. It does not follow the helpers a handler calls.
- **The matching of Codex's features to the review's sixteen approaches (section 4) is mine,** except c182 and the
  three the review names for approach 13.
- **I have not designed any stage.** Each needs its own design to the bar. The first is stage 0, and it waits on
  decision 1.
- **The fact check, 2026-12-03.** Two helpers checked about 145 claims against the code and the earlier documents.
  Their reports are `FC_P1.md` and `FC_P2.md` beside the table of kinds.

  | | Right | Close | Wrong | Could not be checked |
  |---|---|---|---|---|
  | Sections 0.1, 1 and 2 (61 rows) | 36 | 14 | 4 | 7 |
  | Sections 3 to 9 (about 85 rows) | about 68 | 11 | 1 | 2 |

  **Four of the five wrong claims were things I had marked as read by me.** I wrote that an improvised act is never
  shown the pack (it is shown it as words, with no code to act on it); that the stood lines are used only when the
  narrator fails (seven call sites, one of them that); that the improvised act validates, then asks (it asks, then
  checks the answer); and I named the wrong counting test. The fifth was a range of features written one too wide.
  All five and the 25 close ones are corrected above. None overturns a commitment, but the second and third changed
  how sections 2.3 and 2.5 are worded, and the count of rows without facts rose from 20 to 44. My own reading is no
  substitute for the check.
- **By the bar this is not yet concrete.** It has been edited since the check, and no fresh reader has read it.
