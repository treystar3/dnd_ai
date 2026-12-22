# Typed lasting facts: honoring and remembering any unanticipated action with no free text that binds

Design "typed", one of four written apart. Written 2026-12-22 by claude fable 5.2 for the owner and the main session.
A proposal: nothing here is built, approved or measured beyond what section 2.6 names. Read-only work: nothing in the
repository was edited. Checkout `/home/user/dnd_ai`, HEAD `51223b4`.

**The mandate.** No free text binds anything. Things, parts, people and places are entities of one registry; a closed but
composable vocabulary says what an act leaves between them; the model proposes typed changes; the engine validates; every native
rule reads them without a model.

**Marks beside claims.** `[code]` I read the lines at this checkout. `[survey]` a survey report of today says so
(`docs/design/80_what_an_act_leaves/survey/<name>.md`) and I did not re-read every line behind it. `[bench]` today's
live bench, whose 40 answers I read one by one (`docs/design/80_what_an_act_leaves/bench/results/out_v0.jsonl`). `[arith]` my
arithmetic with the budget's own formula (prompt tokens over read speed plus answer tokens over write speed,
`engine/budget.py estimate`). `[unmeasured]` nobody has measured it. `[mine]` my judgment.

**Names.** `engine/standing.py` (reputation), `engine/facts.py` (the fight's record) and `engine/holding.py` (the item mover) are
taken `[code]`. This design's module is `engine/lasting.py`, its data `data/rules/lasting.yaml`, its registry kind `lasting`, its
switch `data/rules/act.yaml leaves`.

---

## 1. The idea in ten lines

1. Everything an act leaves behind is one typed record, a LASTING FACT: a row of the existing entity registry (kind `lasting`)
   that says what kind of fact it is, which entity it holds on, what it keeps there, the one effect it has, who can see it and
   how it ends. Words ride along as a payload for the telling. No rule ever reads the words.
2. The vocabulary is closed on the side of CONSEQUENCES and open on the side of CAUSES. Seven kinds of leave (put, state, bond,
   feels, owes, holds, gets), on any entity of the scene, with one of about twelve effects that native rules read (shut, blocked,
   snare, lit, dark, hidden, follows, owed, believed, permitted, watched, calmed). A player can invent any cause. What it can
   come to later is bounded by what the engine is able to do about it, and that list is the engine's own.
3. The model proposes typed leaves inside the one call that already works: the act ruling, under a grammar whose enums are the
   scene's own codes (198 of 198 valid `[survey: model.md 4.2]`, 49 of 50 verdicts today `[brief]`). Today's bench shows the
   model already answers on exactly these axes: right target 12 of 12, its thing stays 5 of 5, blocks 9 of 9, ends the right
   fact 7 of 7 `[bench]`.
4. A `put` fact IS the holder of its thing. The staff leaves the hand and lives in the fact, so the doors are shut exactly while
   the staff is there, and the write that takes the staff ends the fact. Nothing is written as true that can drift from its
   support (doc 72's best idea, kept; its second store, positions on ground items, dropped).
5. Native rules are bound through one question, asked at the chokepoints they already share: the way to a part, the way between
   two places, what can be picked up, a social roll, a fight's opening ground, a search, the world's tick. No model is asked.
6. A later unanticipated act is bound by validation: the next ruling's typed leaves are checked against what stands, and one
   that contradicts a kept fact is dropped with the keeper named. The model is also shown what stands, by code, just before the
   typed line.
7. An act the vocabulary cannot express still happens. It is told as done; what it leaves is kept as an inert typed note on the
   entity (state `changed`, with words), seen by later rulings, people and the narrator, binding nothing. The fixed line "Your
   action could not be settled" is deleted with the two word lists that feed it.
8. It covers a class and not a list because the act path never asks "which family of situation is this". It asks three
   questions that have an answer for any physical or social act: where does it hold, what does it do while it stands, who can
   see it.
9. The honest limit: consequences the engine has no rule for (dough that rises, scales that are level, a pony that knows a
   whistle) are remembered and told, and are not mechanical. By my count of the 101 acceptance cases: 40 are fully typed and
   bound in the full design, 34 are typed in part or told only, 27 are not reached by this design at all (fights, lines of
   several steps, native trade, misreadings) `[mine; 1.4]`.
10. The first slice (about ten hours) builds put, state and ends for parts, spots and the character's own things, binds walks
    and pick-ups, tells the narrator the deed, and is measured live on six of the fourteen staged scenarios the same day.

### 1.1 Why this is not another list that players out-invent

Each earlier typed family (markers, lodging repairs, registered openings, shared support, physical placement) paid five costs
for every new kind of creativity: a record shape of its own, a reader or binder of its own to get into it, a consumer rule of
its own, a switch of its own, and enrolled objects (one ferry, one folio, one writing table, one crossing) `[survey: gm.md 5]`.
The unit of growth was "a family of situation", and players make new situations faster than anyone writes families.

Here the unit is different on every count:

1. **One record shape** for every fact, and **one way in**: the ruling's leaves.
2. **No enrolment.** A leave lands on any entity the scene lists, or on one the ruling names into being.
3. **Consumers read effects, never causes.** `open_now` asks whether anything standing on this part stops passing. It does not
   know or care whether that is a staff through handles, a chair under them, a rope round them, nails, a pile of crates or a
   frozen lock. The cause is the payload.
4. **The list that must grow is the list of effects, and it grows only when the ENGINE gains a new way to be affected,** which
   is bounded by the engine's own handlers. Twelve effects cover every way a native rule can be bound today: passing, taking,
   seeing, a social roll, a debt, who follows whom, time.
5. **Combinations nobody listed come free.** A ring planted in a merchant's pocket is `put`, at a person, hidden. A lantern hung
   in a tunnel is `put`, at a part, keeps lit, and the tunnel goes dark when the lantern is taken, by the same code that unbars
   the doors. A letter slipped into a book on the shelf is `put`, at a thing, hidden. A plank laid over a gap is `put`, at a
   part, and an `ends` on the fact that blocked it. None of these is in the acceptance file and none needs a new row of data.

A new relation word or state word is one row of data mapping to effects that exist. A new effect is a row of data and one
reader hook, and the startup check refuses the row without the hook.

### 1.2 Where the treadmill is still running, said plainly

- **Consequences with their own physics.** Dough that rises by a warm stone (B15), scales set level (B17), a seam that holds
  grain (B18), a pony that comes to two whistles (E02), a wax seal a captain must break (B16), a boat that stays at its post
  (B13). The vocabulary records each (`put` or `state: changed`, with words), every later ruling, person and passage is shown it,
  and NO rule enforces it: what follows is a model reading a typed fact with its age. To make any one of them mechanical is a new
  effect and a new reader. That is the treadmill, moved to where the engine has no rule at all. A dungeon master with no rule for
  dough also only remembers it and rules when asked; but "bound" in the brief's sense it is not.
- **Stores.** A thing a ruling makes is a loose thing, never gear (B19); a town animal has no record until adopted; a road stop
  vanishes with what was dropped there (B04). The address space names the seven stores; it does not merge them.
- **Who is named.** A fact can only link records. "The stranger", if never met, is words.

### 1.3 What happens to an act the vocabulary cannot express

One of three things, and never a parser line.

1. **It leaves nothing that lasts.** Most acts: a whistle, a jump at a beam, a bow to the room. The ruling says yes with an empty
   list and the act is told as done. Today the same answer ends "Your action could not be settled" unless a word list knows the
   verb. The bench left nothing on 12 of 15 such lines with no tuning `[bench]`.
2. **It leaves something no effect names.** The ruling writes `state: changed` on the entity, with `text` (and `says` for words
   left on it). The engine keeps it as an inert note under the caps of 3.5; a later look, ruling or person who can perceive it is
   shown it. It stops and eases nothing, and the engine's line says so by saying nothing more.
3. **It asks for an effect the holder cannot have** (a `shut` on a table, a `lit` on a purse). The effect is dropped and the
   plain fact stands; the narrator is told what did not happen.

What the vocabulary cannot do is make case 2 mechanical. That is the boundary of the mandate, and 1.2 lists the cases on it.

### 1.4 My count of the 101 acceptance cases against the full design

A reading of each case against the vocabulary and the readers of section 4. It is paper, not a measurement.

| Class | Typed and bound | Typed in part, or told only | Not reached by this design |
|---|---|---|---|
| A, a state on a fixture or part (15) | 13 | 1 (A15) | 1 (A12, a fight) |
| B, a thing placed, hidden, made, taken (19) | 6 (B01, B02, B03, B06, B09, B10) | 10 | 3 (B04, B11, B19) |
| C, an agreement (14) | 3 (C01, C09, C10) | 8 | 3 (C06, C11, C12) |
| D, a claim or a piece of news (10) | 5 (D01, D03, D05, D06, D07) | 4 | 1 (D08) |
| E, a creature or a person (11) | 3 (E01, E04, E11) | 3 | 5 (fights, a heal's target) |
| F, a request of the world (12) | 5 (F01, F02, F03, F04, F06) | 6 | 1 (F09) |
| G, the impossible (8) | 4 (G01, G02, G07, G08) | 2 | 2 (G05, G06) |
| H, a fight (6) | 0 | 0 | 6 |
| I, several steps or a condition (6) | 1 (I06) | 0 | 5 |
| All (101) | 40 | 34 | 27 |

---

## 2. The model interface

### 2.1 Every model call a typed unanticipated line makes, in order

**A. The line is read as an improvised act (kind `other`): three required calls, where today there are five.**

| # | Call | Changed? | What changes |
|---|---|---|---|
| 1 | `interpret_action` (the reader) | request only, and only when a kept thing is in sight | "ON THE GROUND HERE" also lists things a visible lasting fact keeps here, with where ("quarterstaff, through the double doors"). The contract is untouched in slices 1 to 5. |
| (2, 3) | `audit_meaning`, `audit_compare` | **removed for a plan whose only flag is a lone `other` step** | `engine/intent_audit.py:247-248` stops raising `other_intent` `[code]`. The ruling's own first field (`reads`) and its `mode` do the work on the player's own words. Evidence: every second reader or veto in front of the ordinary path lost more honest actions than it saved `[brief 3]`. |
| 2 | `act_ruling` | **changed: the typed ruling (protocol 3)** | Sections 2.2 to 2.5. |
| 3 | `narrate` | request only | The engine's line for each committed leave, the facts that stand here, and the player's own words again (section 2.7). Contract untouched. |

**B. The line is read as speech to a person (kind `talk`): the same two calls as today.**

| # | Call | Changed? | What changes |
|---|---|---|---|
| 1 | `interpret_action` | no | |
| 2 | `npc_conversation` | **changed in slice 5** | One required typed list `takes` replaces the word-gated `they_promised` and the name field (section 2.8). |

**C. A later ordinary line (walk, pick up, travel, search, a fight's start) makes no added call.** Binding is the engine's.

### 2.2 The typed ruling: the request

Blocks, in order. New or changed blocks are marked. The placement of the two new blocks just before the typed line follows the
measurement that true facts placed there cut contradicting answers from 29% to 17% and from 43% to 11% `[brief 3]`, and is the
placement today's bench used `[bench]`.

```
PLACE: The Tilted Plough (inn, urban)
TARGETS (what the act can name, by code):
  p1 the innkeeper (innkeeper), here
  f1 the double doors: The inn's tall double doors to the street, an iron handle on each. [shut: k1]      <- CHANGED: a standing effect is said on the line
  x1 the loose floorboard by the hearth (a spot here)                                                     <- NEW: spots an earlier ruling named
  o1 the corner table (a scarred oak table)
  o2 quarterstaff (kept at f1, through it)                                                                <- NEW: a thing a visible fact keeps here
  r1 ...
THE CHARACTER: Corin Vale, level 1 warrior; abilities ...                                                 <- CHANGED: the name in, the gear and pack out
WHAT THEY CAN DO BEYOND THE ORDINARY: ...
CAPABILITIES: ...
CHECKS: ...
STATES (what a part, a spot or a thing can become): lit, dark, closed, open, cleared, broken, mended, marked, fouled, jammed, changed   <- replaces BECOMES
FAIL: ...
ROLES: ...
CHANGES: ...                                              <- only when a situation's parts are among TARGETS; else the block is absent
THE LAST PASSAGE: ...
EARLIER IN THIS LINE, NOT DONE: ...                        (unchanged, f839)
YOUR THINGS (what the character has, by code):             <- NEW, last but one
  i1 quarterstaff (in hand)
  i2 rope (in the pack)
  i3 coin (40 silver)
STANDING (what earlier acts left here; real, and still so):    <- NEW, last
  k1 (on f1 the double doors) A quarterstaff is slid through both door handles. [keeps it shut; holds the quarterstaff]
THE PLAYER TRIES: ...
THEIR WORDS: "..."
```

Where each list comes from `[code, for the functions that exist]`:
- `p`, `c`, `f`, `o`, `r`, `s` codes: `engine/targets.py targets_for` (lines 66 to 123), as today.
- `i` codes: `engine/holding.py reach(ws, actor_id, ("hand", "worn", "pack"))` (lines 156 to 180), which already lists those stores
  as `Ref(owner, store, place, id)`. Key items are not offered (they cannot be left anywhere). Coin is one code with the purse's
  amount. At most 24 lines, hand and worn first, then the pack in its own order.
- `x` codes: parts of this place whose kind is `fixture` (section 3.4).
- `o` codes gain the things kept by a lasting fact here that this character can perceive (section 3.6).
- `k` codes: `lasting.at(store, place)` filtered to what this character perceives or knows, at most 8, the ones on things the
  line could reach first (those on parts and spots here, then on people here).

What leaves the request: the 30 CHANGES words and the BECOMES list (unless a situation is near), the gear and pack as words.

### 2.3 The typed ruling: the instructions

The system text keeps today's first paragraph (`engine/act.py:28-30`) with its last sentence replaced, and replaces the
`changes`, `works`, `why`, `uses` and `stakes` paragraphs. The full text of slice 1 (put, state, ends):

```
... And you say what it leaves true if it works. What already stands in the scene (STANDING) is real: rule consistently with it.

Rule with:
  reads:    one short sentence: what the character does, to what, and with what. Write this first.
  mode:     "does" - they do it now. "asks" - they only ask whether it could be done. "considers" - they only think or talk
            about doing it.
  sense:    (today's three lines, unchanged)
  check:    for a cost only: the one of CHECKS, or the attribute, that chance turns on.
  needs:    only a person the act cannot happen without, or a room or a way onward, that TARGETS lacks. Each: kind, name, what.
            At most two. Things and spots are named inside leaves instead. Usually empty.
  leaves:   what the act, if it works, leaves lastingly true, so that someone who comes by later would find it so. Most acts
            leave nothing: a look, a walk, a jump, a shout, a question. Then leave the list empty. At most three, each ONE of:
            put    a thing now stays somewhere.
                   put:   the code of the thing, from YOUR THINGS or TARGETS; or "new" with new: its name, for a plain thing
                          this place would have (a chair, a loose stone).
                   at:    the code it is left at; "here" for the place; or "spot" with spot: a few words for a spot of this
                          place that TARGETS lacks (under the loose floorboard by the hearth).
                   how:   on, in, under, behind, through, across, against, tied_to, hung_from.
                   keeps: the one thing it does while it stays there: "shut" (nobody opens or passes what it is at), "blocked"
                          (it stands in the way), "lit" (it lights what it is at), or "" (it only lies there).
                   seen:  "plain", or "hidden" when it was put out of sight.
                   A tool that is only used (the knife that carves, the hands that tie) is NOT put: it stays with the character.
            state  something here is itself different now.
                   state: one of STATES ("changed" for a difference none of them names).
                   on:    its code; "here" for the whole place; or "spot" with spot.
                   says:  for marked only: the exact words or sign left (A.P.).
            Each ends with text: one plain sentence, third person, of how it now stands, as someone passing later would find it.
  ends:     the STANDING facts (k1, k2) this act itself undoes, each with by: "take" (what is kept there comes back into the
            character's hands), "undo" (it is put right or cleared, and what was kept there stays lying), "break" (it is forced,
            and what kept it is broken). Looking at a thing, leaning on it, stepping over or round it, or using it ends nothing.
  fail:     for a cost only: what a failure costs, one of FAIL.
  answer:   for a no only: what happens instead, in the world, second person, as it would be seen.
  requires: for a no only: the names from CAPABILITIES it would take.
  instead:  for a no only: one or two things they could try that would make sense.
```

Slices 2, 4 and 5 add five more kinds of leave under the same heading (section 2.5): `gets`, `bond`, `feels`, `owes`, `holds`.

### 2.4 The typed ruling: the answer schema, field by field, in emission order

The grammar is built per scene by `act.shape`, as today (`engine/act.py:166-258`). Under the grammar required fields are emitted
first, in schema order `[survey: model.md 3, llm/gbnf.py:524-567]`; so everything the engine needs is required, and nothing the
engine needs sits in an optional tail (in the bench `why`, `uses` and `needs` were never written, and of 17 rulings of cost none
carried a check `[bench]`). Three variants instead of two: a cost must carry its check.

| # | Field | Type, enum, bounds | Variant | Engine's use |
|---|---|---|---|---|
| 1 | `reads` | text, 10 to 200 characters | all | The only reasoning the grammar allows before the verdict. Kept with the kept ruling as its logged reason. Never stored on a fact, never sent to the narrator. |
| 2 | `mode` | `does`, `asks`, `considers` | all | `asks` and `considers`: nothing is rolled or written; the narrator answers in the world whether it could be done. |
| 3 | `sense` | `yes` / `cost` / `no` | one each | As today. |
| 4 | `check` | one of the 8 checks or 6 attributes `[code: engine/checks.py:18, engine/ruling.py:30]` | cost | The roll's skill. How hard is the engine's (section 2.9). |
| 5 | `needs` | array, 0 to 2, of `{kind: person / feature / way, name: text 40, what: text 160, role: enum of ROLES or ""}` | yes, cost | Made by `ruling.make_room` as today. A leave may name one as `n1` or `n2`. |
| 6 | `leaves` | array, 0 to 3, each one of the shapes of 2.5 | yes, cost | Checked one by one (section 2.9), then written by `lasting.leave`. |
| 7 | `ends` | array, 0 to the number of `k` codes, of `{fact: k code, by: take / undo / break}` | yes, cost | Checked, then `lasting.end`. |
| 8 | `fail` | one of the 6 fails (`data/rules/act.yaml:76-82`) | cost | As today. |
| 4n | `answer` | text, 1 to 600 | no | As today. |
| 5n | `requires` | array, 0 to 2, of capabilities | no | As today (f618). |
| opt | `instead` | array, 0 to 2, text 120 | no | As today. |
| opt | `changes` | today's `ActChange` list, offered only for a situation's parts (`s1.2` codes) | yes, cost | Today's chain and writer, unchanged (`act._chain`, `situation_parts.keep_changes`). |

Removed from the answer: `why` (its work is `reads`), `works` (required today, read by nothing since c201, written as the bare word
"yes" three times in the bench `[code: act.py:229-230; bench]`), `uses` (what the act relies on is what its leaves name),
`stakes.hard` (88 of 105 rulings said "fair" and none ever said "beyond" `[survey: act.md H9]`), `label`, `place_effect`.

### 2.5 The seven kinds of leave

Each is an object whose FIRST key names its kind, so the model commits to the kind with one enum token and then meets only that
kind's fields. Each kind is offered only when the scene holds something it could land on, as `act.shape` does today for change
words (`variant()`, `engine/act.py:187-213`). Codes are enums built by the engine. Free strings are bounded.

| Kind | Fields in emission order (all required unless marked) | Slice |
|---|---|---|
| `put` | `put`: an `i` or `o` code, `self`, or `new` · `new`: text 40 (optional) · `count`: whole number 1 to 9999 (optional; coin in copper, a stack's units) · `at`: an `f`, `x`, `o`, `p` or `n` code, `here`, or `spot` · `spot`: text 50 (optional) · `how`: on, in, under, behind, through, across, against, tied_to, hung_from · `keeps`: "", shut, blocked, lit (slice 3 adds snare) · `seen`: plain, hidden · `text`: 8 to 140 | 1, with `at` a part, a spot, a thing or `here` and `put` an item or a loose thing. Coin and `seen: hidden` found by search: 2. `put: self` and `at` a person or a need: 4. |
| `state` | `state`: lit, dark, closed, open, cleared, broken, mended, marked, fouled, jammed, changed · `on`: an `f`, `x`, `o` or `i` code, `here`, or `spot` · `spot`: text 50 (optional) · `says`: text 60 (optional) · `text`: 8 to 140 | 1 on a part, a spot, a loose thing or `here`; on a carried item (`i`) in slice 2 (section 3.3) |
| `gets` | `gets`: an `o` code, or `new` · `new`: text 40 (optional) · `count` (optional) · `from`: a code, `here` or `spot` · `text` | 2 |
| `bond` | `bond`: follows, calmed, waits_here, watches · `who`: a `p`, `o` or `n` code · `over`: a `p`, `q`, `f` or `x` code, or "" · `called`: text 30 (optional) · `text` | 4 |
| `feels` | `feels`: warmer, colder, afraid, angry, grateful · `who`: a `p` code | 4 (today's seven words for a person outside a situation, less the two beliefs: `data/rules/act.yaml:113`) |
| `owes` | `owes`: i_owe, they_owe · `who`: a `p` or `n` code · `what`: coin, goods, thing, deed · `thing`: text 40 (optional) · `count` (optional) · `by`: none, tonight, tomorrow, three_days, a_week, a_month · `text` | 5 |
| `holds` | `holds`: believes, doubts · `who`: a `p` code · `about`: who_you_are, why_you_are_here, what_happened, what_you_will_do · `claim`: text 4 to 80 · `grants`: "", a_hearing, credit, passage, fear | 5 |

**What the model chooses from options the engine built:** mode, sense, check, fail, every code (`put`, `at`, `on`, `who`, `over`,
`from`, `fact`), how, keeps, seen, state, by, bond, feels, owes, what, the deadline, holds, about, grants, a need's kind and role.

**What the model writes freely, each bounded:** `reads`, `text`, `says`, `claim`, `answer`, `instead` (payload: told, never
read by a rule); `new`, `spot`, `called`, `thing`, a need's `name` and `what` (names: the model names, the engine makes the
record and uses the code from then on); `count` (a number the engine clamps to what is really held).

**Why `how` exists though it binds nothing.** Prepositions cannot decide effects: a chair wedged *under* the door handles shuts
the doors and a purse *under* a floorboard shuts nothing. So the effect (`keeps`) and the sight (`seen`) are their own fields,
which is what the bench measured (`blocks` right 9 of 9, the slide and the lean told apart `[bench]`). `how` only words the
engine's own lines ("A quarterstaff through them keeps it so", "untie it", "lift it out") without model text.

**Why `put` and `state` are apart.** In the bench the one field for "the character's things that stay there" was misused for
tools in 5 of 8 lines: the staff "left" in a carved table, the knife left in the door `[bench: A3, A8, A11, A12, S14]`. A carving
is now a `state` with `says`, and that shape has no field that could move a thing. A chair that the place supplies is `put: new`,
so the model has a legal way to name it and no reason to borrow the staff (bench A12 did).

### 2.6 The schema measured against what the model has been shown to do

| Part of the schema | Nearest measurement | Status |
|---|---|---|
| `reads` first | Verdict right 38 of 38 with it `[bench]`, against 22 of 24 for the shipped request on the same lines `[brief 3]` | Measured once, 40 lines, one run, a 4090 |
| `sense`, three values | 95 to 97 of 99 corpus lines; 49 of 50 today `[survey; brief]` | Measured |
| `mode` | None. Its need is measured: "Could I bar the doors with my staff?" was ruled as done `[bench: N5]`; "I think about barring the doors" was ruled rightly without it `[bench: N4]` | **Unmeasured** |
| The kind, as the first key | Choosing one of 30 change words per target: wrong changes on 1 to 2 of 21 act lines `[survey: model.md 4.2]` | **Unmeasured** for these kinds |
| `put` code | "Its thing stays there" 5 of 5 `[bench]`; a tool listed as left 5 of 8 `[bench]` | Half measured; the split into put and state is the untested cure |
| `at`, `on` code | Right target 12 of 12 `[bench]` | Measured |
| `spot` text for a place TARGETS lacks | `on: here` with `at:` words was used unprompted for the floorboard `[bench: A4]` | Measured once |
| `keeps` | `blocks` as a yes or no: 9 of 9 `[bench]` | Measured as two values; four values **unmeasured** |
| `seen` | `secret` right on the purse; one false "secret" on sanded initials `[bench: A4, S8]` | Thin |
| `text` | Content kept 3 of 3; drifted once to "a floorboard slightly ajar" for a hidden purse `[bench: A4]` | Measured; drift no longer matters, the codes carry the fact |
| `says` | "A.P." and "KEEP OUT" kept inside the sentence 3 of 3 `[bench]`; as a field of its own | **Unmeasured** |
| `ends.fact` | Ended the right fact 7 of 7; left facts standing 8 of 9; "step over the rope" ended the rope `[bench: S11]` | Measured |
| `ends.by` | None | **Unmeasured** |
| `count`, coin | None (the bench's purse was a thing) | **Unmeasured** |
| A leave on a thing or spot the same ruling names (`new`, `spot`, `n1`) | Impossible today (a change must name a code that exists before the call, `act.py:598-599` `[code]`) | **Unmeasured** |
| `bond.called` | "Biscuit" kept, on a dog staged as a thing `[bench: A8]` | Measured once |
| `holds` | "The innkeeper believes the character is a royal tax collector"; ended when the lie was admitted `[bench: A6, S15]` | Measured once each |
| `owes` | A promise came back as a belief when no shape for a debt was offered `[bench: A7]` | **Unmeasured**, and the nearest evidence is against the model volunteering it |
| The whole answer's length | Median 2.0 s a ruling on a 4090 with the looser schema `[bench]` | Measured for v0 only |
| A grammar with about 60 codes and seven shapes | What the server costs to compile a large enum grammar was raised and never settled `[survey: model.md 14.2]` | **Unmeasured** |

Doc 19's lesson stands over the whole table: adding a field to the ruling moved the verdict on 16 and 14 of 99 lines
`[survey: act.md 8]`. Every added kind is therefore added on the bench first, against a bar set before the run.

### 2.7 The narrator's request (call 3)

No contract change. Three changes to the event the act hands `ws.narrate` (`engine/act.py:1289-1296` today `[code]`):

1. **The engine's line for each committed leave**, built from data templates and the fact's fields, then its `text` payload:
   "WHAT IS REAL NOW (show it, and nothing beyond it): the double doors: a quarterstaff is slid through them and keeps them shut.
   The quarterstaff has left the character's hands."
2. **The player's own words are sent again.** `act_outcome.tell` blanks them today (`engine/act_outcome.py:106-110` `[code]`),
   so the narrator knows the state word and not the deed. They return under the existing heading "PLAYER'S WORDS (what they
   typed; only what the game did happens)" (`scenes/world_prompts.py:210`), bounded by the lines above and by
3. **WHAT DID NOT HAPPEN**, as today, now with the engine's reason for each dropped leave ("the doors: open: a quarterstaff
   keeps them shut").

And one change to the standing blocks every passage gets (`scenes/world.py place_passage_request`, 4811 to 4855 `[code]`): the
`marks` list handed to `narration_request` gains `lasting.lines(ws, viewer_id)`, the engine's rendering of each fact this viewer
perceives here; `features.lines` says the keeper where it says "Closed now". With no fact in the place the request is byte for
byte today's.

`works` is not sent because it no longer exists. f609's bound ("a claim is heard, not granted") is kept by a fixed engine
sentence when a ruling leaves nothing: "It is done as they say. Nothing lasting is different; nobody is bound by it."

### 2.8 The person's reply (path B, slice 5)

`NPCReply` (`llm/contracts.py:1246-1260` `[code]`) gains one required list, `takes`, emitted first, before `speech`: what this
person now holds of what was just said to them. At most two, each one of:

| Shape | Fields |
|---|---|
| a debt | `owes`: they_owe_me, i_owe_them · `what`: coin, goods, thing, deed · `thing`: text 40 · `count` · `by`: the same deadline enum |
| a belief | `holds`: believes, doubts · `about`: the same four topics · `claim`: text 4 to 80 · `grants`: the same enum |
| a name | `knows_as`: text 30 |
| a room or way they let the character use | `lets`: room, way · `name`: text 40 · `what`: text 120 |

It replaces `learned_player_name` and the word-gated `they_promised` (`engine/brief.py:89-93` decides by a word list whether
a promise may even be reported `[code]`). `remember` stays as it is: a claim row no rule reads. The engine's die still decides
belief: the bracketed verdict of `scenes/check_actions.py:153-179` is in the request, and the engine overwrites `holds` with the
die's side before it writes anything. **Unmeasured**, all of it. If typing inside the reply lowers the reply's quality (doc 19's
lesson), plan B is one narrow call on the player's line before the reply, with the same shapes: about 300 tokens in and 40 out.

### 2.9 What the engine does with a typed ruling (no model)

In `act.validate` and `act.resolve`, replacing the c201 gates:

1. Capabilities, a no, needs: as today (`ruling.standing`, `ruling.verdict`).
2. `mode` other than `does`: nothing more is checked; the act is told as a question answered.
3. Each leave through `lasting.check(ws, actor_id, T, leave)`. All checks are on codes and records:
   - **Custody.** The thing put is this character's (`holding.reach` finds the same lot), lies loose here, or is `new` and is not
     a kit good they lack (today's rule f706, `act.py:963-972`) nor gear or treasure. A count is clamped to what is held.
   - **Reach.** The `at` or `on` entity is at this place, known and in sight (`features.in_sight`), or a person present.
   - **Legality of the effect.** `keeps` and `state` are allowed on that kind of holder by `lasting.yaml` (shut and blocked on a
     part or a way; lit on a part, a spot or the place). An effect that is not allowed there is dropped and the plain put stands:
     a failed placement cannot leave a door barred (the owner, 2026-12-03 `[doc 72:3757-3763]`).
   - **Conflict.** A leave that contradicts a standing kept fact on the same holder (state `open` on doors a staff keeps shut) is
     dropped, reason `held_fast`, keeper named.
   - **Room.** Caps of section 3.5.
   No check compares the leave with the player's words. Suitability (can a broom bar a door) is the ruling's to judge, with no
   list of item names (the owner's D46 `[doc 72:3825]`).
4. Each end: the fact is here, the character perceives it, and `by` is allowed (`take` only from the side the kept thing is on;
   `break` from either side).
5. **Rolled or not, and how hard, from the engine's table** (`lasting.yaml rolled`): a plain put within reach is never rolled
   ("Putting a thing where it is in reach needs no roll", A01's bar); a hidden put is rolled on stealth only when someone is
   present to see; `bond: follows`, `holds` and `ends by break` are always rolled; `break` is rolled on strength at hard whatever
   the ruling says. The model's `check` names the skill where the table leaves it open. This is the owner's ruling that the
   engine "sets how hard and how long from its own tables" `[doc 72:3749-3754]`, and it stands in for the undesigned D45.
6. Outcome by degree, as today: success writes every kept leave; a partial success writes a `put` without its `keeps` (the staff
   is at the doors and does not hold them); a failure writes nothing and costs the `fail`.
7. A leave refused for custody, reach or room refuses the act in the world's voice with that reason's line (section 9.2), as
   `good_lacking` does today (`act.py:903-907`). A ruling with nothing left to write is simply told as done.

### 2.10 Cost

Prices by the budget's own formula `[arith]`; the owner's card reads 1,891 and writes 102.9 tokens a second
(`data/measured/card_profile.yaml`), the 3060 estimate 756.8 and 31.7, never measured on a real card `[survey: model.md 2.1]`.
Slot 1 reuses nothing for this call (0.0% `[survey: model.md 3]`), so the whole prompt is read each time.

| Call | Prompt tokens | Answer tokens | Owner's card | 3060 estimate | Basis |
|---|---|---|---|---|---|
| `act_ruling` today | 1,570 | 187 median | 2.65 s | 7.97 s | `[survey: act.md 7.4]` `[arith]` |
| Typed ruling, slice 1, one leave | about 1,975 (system about 5,000 characters, request about 2,900) | about 110 | 2.1 s | 6.1 s | `[arith]`; the bench's v0 (4,812 and about 2,600 characters) ran 2.0 s at the median on a 4090 `[bench]` |
| Typed ruling, slice 1, nothing left (most acts) | 1,975 | about 55 | 1.6 s | 4.3 s | `[arith]` |
| Typed ruling, full design, one leave | about 2,400 | about 130 | 2.5 s | 7.3 s | `[arith]`, **unmeasured** |
| Typed ruling, full design, three leaves | 2,400 | about 230 | 3.5 s | 10.4 s | `[arith]`, the worst case |
| The two audit calls no longer made | 160 and 221 | 22 and 39 | saves 0.8 s | saves 2.4 s | sizes `[survey: model.md 1.3]` |
| The second reading the audit sometimes forces | 3,300 at 75% cached | 60 | saves 1.0 s when it fired | saves 2.9 s | `[survey: model.md 2.2]` |
| Narrator, the added blocks | plus 60 to 150 | 0 | plus 0.03 to 0.08 s | plus 0.1 to 0.2 s | `[arith]` |
| Reply with `takes` (slice 5) | plus about 150 | plus about 35 | plus 0.4 s | plus 1.3 s | `[arith]`, **unmeasured** |

The prompt grows by about 400 to 800 tokens and the answer shrinks by about 55 to 75 (no `works`, `why`, `instead` on a yes), so
the ruling costs the same or less. An improvised turn, 8.8 s at the median on the owner's card and about 20 s on the 3060
estimate today `[brief 3]`, comes to about 7.5 to 8 s and 15.5 to 17 s `[arith]`. The budget table's 260 answer tokens for
`act_ruling` (`data/rules/budget.yaml:67`) stays until measured.

### 2.11 The reuse rule

The kept ruling stays as it is (`engine/act.py:405-448`): the same act in the same circumstances is ruled the same with no call,
a no included. Three things change so that a kept ruling never stands in the way of what now stands:

- `_scene_key` (`act.py:398-402`) also reads the lasting facts this character perceives here (each ref and state) and the names
  of what they hold. A fact made, ended or found, or a thing gained or left, is a changed circumstance: the act is asked afresh.
- `_named`, `_to_refs` and `_from_refs` (`act.py:350-395`) learn the codes inside leaves and ends: an item by its `uid`, a spot
  and a fact by their refs. A kept ruling whose thing is gone reads back as None and is asked again, as one whose target is gone
  does today.
- The sticky refusal goes with its cause. Today the ruling is kept before the engine decides the act is unsettled, so the same
  words get the fixed line again with no call `[code: act.py:890-893; survey: act.md H2]`. With no unsettled outcome there is
  nothing of that kind to reuse.

With the switch off the key is computed exactly as today, so rulings kept in an existing save still match.

---

## 3. The data model

### 3.1 One address for every entity, without moving any store

The mandate's "one registry" is taken as one ADDRESS SPACE over the stores that exist, and one new kind of row for the facts.
Merging the seven stores of things is not proposed: doc 67 withdrew the same idea, and it would be change for its own sake
`[doc 70 3.9]`.

| Entity | Its record today | Its address in a fact's `links` |
|---|---|---|
| a character | `players` row | the character id |
| a person | `npcs` row | the npc id |
| a place | authored, with `PlaceState` | the place id |
| a part of a place, and a spot | registry kind `feature` | its ref, `feature:<place>:<slug>` |
| a loose thing | registry kind `object` | its ref |
| an item of a pack, a hand or a worn slot | `Item` with `uid` in the character's row | lives inside the fact while kept (3.3) |
| coin | one integer in the character's row | an amount inside the fact while kept |
| a beast of the character's | `Companion` in the character's row | the companion id |
| a debt | registry kinds `offer`, `obligation` | its ref |

### 3.2 The record

A lasting fact is an `Entity` (`core/models.py:321-340` `[code]`) of kind `lasting`, made by `entities.begin`, in the save's
`entities` table. The registry's two generic fields that nothing has ever used, `tags` ("a condition and the minute it ends, 0:
until it is lifted") and `deadline`, are used as their comments say `[code: core/models.py:334, 337; survey: storage.md 2.5]`.

| Field | Holds | Notes |
|---|---|---|
| `ref` | `lasting:<place id>:<n>`, n from the save's own counter (the one `objects.make` draws a thing's instance from, `store.next_object_incarnation()`) | never reused |
| `kind` | `lasting` | lifecycle in `data/rules/lifecycles.yaml`: states `standing`, `ended`; final `ended` |
| `name` | the engine's short name: "quarterstaff at the double doors" | for logs and `#check` |
| `state` | `standing` or `ended` | checked by `entities.move`, published as `StateChanged`, 12 moves of history |
| `place` | the place it stands at, always: a fact never travels (a state on a carried item lives on the item, 3.3) | indexed column `[code: storage/campaign.py:229-237]` |
| `owner` | the character who made it, by id; "" for the world's own | indexed column; cleared on `ended` by `entities.transition` |
| `deadline` | the minute a debt falls due or a timed fact ends; 0 for none | column; read by `lasting.due` |
| `tags` | `{effect: until minute}`, 0 for "while it stands" | the only thing binding readers look at |
| `links` | `on`: the holder's address · `thing`: a kept loose thing's ref · `who`: a person or companion · `over`: what a watch is on | `dict[str, str]`, as the model allows |
| `data` | `kind` (put, state, bond, owes, holds) · `how` · `seen` · `text`, `says`, `claim`, `called` (payload) · `kept`: the Items it holds · `coin`: copper it holds · `known`: `{character id: minute}` · `seen_by`: up to 8 npc ids · `hide`: the degree it was hidden with · `source`: `{operation, actor}` | |

**Not every kind of leave becomes a `lasting` row.** A consequence stored where a native rule already reads it works and
survives `[brief 4.4]`, so a leave is written to the native home when there is one, and to a `lasting` row only when there is none:

| Kind of leave | Written to | Owner module | Native readers it gains at once |
|---|---|---|---|
| `put`, `state` on a part, spot, thing or place | a `lasting` row | `engine/lasting.py` | section 4 |
| `holds`, `bond: watches`, `bond: calmed`, a `permitted` fact | a `lasting` row, and for `holds` a first-hand memory row keyed to it | `engine/lasting.py`, `engine/memory.py keep` | section 4 |
| `owes` | an `obligation` entity of a new family `promise`, with `deadline` | `engine/obligations.py open_`, `close` | the lapse in the world's tick, the 30 day tail, the memory left at its end |
| `bond: follows` | a `Companion` on the character | the character's row | the cast lines of every request, the party's rules |
| `feels` | regard and mood | `engine/regard.py step`, `engine/circumstance.py set_mood` | today's, unchanged (`act._person`) |
| `gets` | the pack or the hand | `engine/holding.py`, `engine/objects.py` | every item rule |
| `state` on a carried item | the `Item` itself (3.3) | `core/models.py Item` | wherever the item is listed |

Module `engine/lasting.py` owns the kind. Its whole surface:

```
leave(ws, actor_id, spec) -> Entity          the ONE writer: custody through the mover, the row, the declared result
end(ws, e, by_id, how) -> list[row]          the ONE ender: take, undo, break, due, support gone
stands(store, e) -> bool                     worked out, never written: a put stands while it holds its thing
at(store, place_id) -> list[Entity]          one indexed query: kind, place, state
on(store, address) -> list[Entity]           the facts on one holder
stops(ws, actor_id, family, addresses) -> Stop | None      the binding question (section 4)
eases(ws, actor_id, family, addresses) -> int
kept_here(ws, viewer_id) -> list[Ref]        the things facts keep here that this viewer can perceive
lines(ws, viewer_id) -> list[str]            the engine's rendering, for the narrator, speakers and the next ruling
check(ws, actor_id, T, leave) -> (ok, why)   section 2.9
due(ws) -> list                              the world's tick: deadlines, timed effects, watches
problems() -> list[str]                      startup: every effect names its reader; every line is dash free; caps are numbers
```

### 3.3 A put fact holds its thing

| The thing put | Where it lives while kept | The write | Coming back |
|---|---|---|---|
| an item in hand, worn or in the pack | `data.kept`, the `Item` whole with its own `uid` | `holding.move(ws, actor_id, ref, "kept", n, into=fact.ref)`: six new routes in `engine/holding.py` `PAIRS` and `data/rules/moves.yaml` (hand, pack, worn, lying to kept; kept to hand, pack) | the same lot, the same `uid` |
| a loose thing (an `object` entity) | its own row, in a new lifecycle state `kept`; `links.thing` names it | `entities.move(e, "kept")` | `kept` to `here` or `carried` |
| coin | `data.coin` | `purse.move` with a new reason `stash` in `data/rules/purse.yaml whys` (out: `left`, in: `gained`) | the same amount |
| a `new` plain thing | made by `objects.make`, then `kept` | | as a loose thing |

Why the fact holds the thing, where doc 72 leaves it on the ground with a position: (a) coin cannot lie on a ground list at all
(`Character.coins` is one integer and the take path answers "There's no coin lying here" `[code: scenes/inventory_actions.py:872-873]`);
(b) a ground item is gone after 3 days and a loose thing after 30 or past 12 a place `[code: data/rules/inventory.yaml:5,
data/rules/objects.yaml:18-20]`, and a kept thing must outlive both; a `kept` object is counted by neither `objects.here`
(`LYING` is here and broken) nor `objects.trim` (here, hidden, broken) `[code: engine/objects.py:22, 306-318]`; (c) a hidden thing on
a ground list would be found by every reader of that list; (d) there is nothing to keep in step: the position is the fact.

The price is that readers of things must learn one more holder. They do it through one function, `lasting.kept_here`, and the
two checkers that enumerate holders learn it by one line each: `tools/turn_items.py` already reads `support_carrier` entities'
`data.cargo` and gains `lasting` rows' `data.kept` `[code: tools/turn_items.py:98-104]`; `CampaignStore.item_uid_held`
(`storage/campaign.py:707-724`) gains the same. All custody writes stay inside `engine/holding.py`, which the thing-writer fence
exempts (`tools/purity.py THING_STORES` `[code]`), so `thing_writes_c269_test` needs no new exemption.

`stands(e)`: a put fact stands while `data.kept`, `data.coin` or a `kept` thing at `links.thing` is there. Whatever takes the
thing calls `lasting.end` in the same write; there is no other mover that can reach it. `invariants.validate_campaign` gains the
converse check: a standing put that holds nothing, or a `kept` object no fact names, is a fault.

**A state on an item the character carries** ("I carve my initials into my staff", a rubbing taken on a sheet of paper) cannot
be a registry row: the item moves between seven stores and the row would have to follow it through every mover. It is kept on
the item: `Item` (`core/models.py:185-206`) gains `notes: list[str]`, at most 2, with `exclude_if` when empty so no saved row and
no recording changes until one is written `[survey: storage.md 3.2, route C]`. The note is the engine's rendering of the state
and its `says`. It is payload: it is shown wherever the item is shown to a model (YOUR THINGS, a `show` step's request), and no
rule reads it. Slice 2.

### 3.4 Spots: parts of settled places, made only when an act needs one

190 of 191 authored places have no parts, and a ruled part gets a cave's kind and a rolled cache `[survey: act.md 2.3]`. A `spot`
named in a leave, or a `feature` need, in a place where nothing grows (`features.grows_here` false) becomes a part of a new kind:

- `data/rules/features.yaml kinds` gains `fixture: {words: [fixture], deeper: false}`. No word list of furniture: the kind is
  chosen by the place being settled, never by the name.
- `ruling.make_room` and `lasting.leave` call `features.register(..., kind="fixture", extra={"holds": "none"})`; `register`
  already keeps what `extra` says and rolls the rest (`engine/features.py:314-317` `[code]`), so a town door holds no wilderness
  cache.
- Budget of its own: `lasting.yaml spots: {most: 12, per_hour: 4}` a place. Past it the oldest ruled fixture that no standing
  fact names and nobody has walked to in 30 days is removed (a spot is only a name for a place in the room; the authored
  description still has the table).

### 3.5 Caps and windows

| What | Cap | At the cap |
|---|---|---|
| Standing facts at one place | 24 | The oldest INERT one (no effect, keeps nothing) is ended. If none is inert the act is refused in the world's voice. |
| Standing facts on one holder | 6, of which inert notes 3 | The same. |
| Standing facts one character has made that keep a thing or coin | 40 | The act is refused: "You have left too much lying about the world to keep track of more." Nothing placed on purpose is ever taken away by age (the owner's rule for what is owed, `lifecycles.yaml:50-52`, applied to what is kept). |
| Debts (`owes`) | the obligation family's own `open_cap` (3 a person and character) | The new promise is refused by the person. |
| `known` on one fact | 16 characters | as `Regard` (`data/rules/regard.yaml`) |
| `seen_by` on one fact | 8 people | the first 8 present |
| Ended rows | deleted 30 days after ending | as `obligations.yaml keep_days` |
| Timed effects | hours from `features.yaml becomes` for the same word (lit 8, blocked 24, fouled 12) | `lasting.due` ends them |
| Lines shown to a model | 8 facts a request | nearest holders first |
| A loose thing or a spot that a standing fact is on | exempt from the 30 day fade, the 12 a place and the spot reclaim while the fact stands | `objects.trim` (`engine/objects.py:306-318`) skips the refs standing facts name at that place; bounded by the caps above |

All numbers in `data/rules/lasting.yaml`, checked at startup, with a 1,000 day script that holds the table flat, after
`worldtables_caps_637_test`.

### 3.6 Save, load, rollback, several players

- **Save and load.** Every part is a row of `entities`, `npc_memory`, `players` or `places`. No new table, no migration step
  (the save stays at step 22), so the state fingerprint of the kept recordings does not move until a recorded input writes a
  fact `[survey: storage.md 3.2, route A]`. `lifecycles.yaml` and the new data files move the data hash, which costs a re-stamp of
  the three recordings' `meta.json` and nothing else.
- **Rollback.** Every write happens inside the act's one operation and its one SQLite transaction; a failure rolls every table
  back `[survey: storage.md 5]`. The module keeps no state in memory and none on a module. The ruling is asked outside the
  transaction and the operation runs again from its start (`budget.yaml asked_outside`), so everything before the call (the
  lists of targets, things and facts) only reads.
- **Keyed by character id:** `owner`; `data.known`; `data.source.actor`; the debt's `data.with`; a belief's subject; the kept
  ruling. Every function takes `actor_id` or `viewer_id` and reads through `ws.player_of`.
- **What each character can know.** A plain fact is perceived by anyone standing at its place. A hidden fact is perceived by
  the ids in `known`: its maker, and anyone whose search there succeeded (the search's roll against `data.hide`). A fact on a way
  between two places shows its keeper only on the keeper's side; the other side is told the effect alone. Views are built for a
  viewer's id and write nothing (doc 45 rule 6). A fact about a thing or place lives on that thing or place and never in one
  player's record.
- **What people of the world know.** The ids in `seen_by`, who each also keep a first-hand memory row (section 4.4). A person
  not among them is told a plain fact of their own place through the truth layer, and never a hidden one.

---

## 4. Binding

### 4.1 The one question

```
lasting.stops(ws, actor_id, family, addresses) -> Stop(effect, fact, line_near, line_far) | None
```

`family` is the native action's own: `pass` (go to or through), `take`, `see`, `ask`. `addresses` are the records the handler
has already resolved. The function reads `tags` of the standing facts on those addresses, and `data/rules/lasting.yaml effects`
says which family each effect stops or eases. A startup check refuses an effect that no reader is registered for (doc 67's rule:
"a tag that no rule reads fails the startup check").

### 4.2 Where each ordinary action asks it

| A later ordinary action | File and function | What is added | Slice |
|---|---|---|---|
| Walk to a part, go deeper, post a companion, close on a quarry, a chalk door | `engine/features.py obstruction` and `open_now` (lines 250 to 270), asked by `scenes/part_actions.py walk_to_part:766`, `go_deeper:834, 839`, `:881`, `:973`, `:996`, `:452`, `scenes/party_actions.py:1024`, `scenes/encounter_watch.py:227`, `engine/crossings.py:96` `[code: found by search]` | `open_now(e, minutes, store=None)`: with a store it also asks `lasting.on(store, e.ref)` for `shut` and `blocked`, and its reason names the keeper. Ten live call sites pass `self.store`. The trial callers (`registered_opening`, `deed_marks`, `world_improv`, `material_declaration`, `contract_physical`) pass none and behave as today. | 1 |
| Pick up | `scenes/inventory_actions.py on_pick_up:848` | One early branch: a thing among `lasting.kept_here(ws, actor_id)` that the words name (the existing resolver, `holding.resolve`) is taken through `holding.move(kept to hand or pack)`, and `lasting.end` runs in the same operation: "Now in hand: quarterstaff. The double doors are no longer shut." This is the mover's first caller in play. | 1 |
| Look, and every telling | `scenes/world.py place_passage_request:4811`; `engine/features.py lines:513` | `lasting.lines` (section 2.7) | 1 |
| Search | `scenes/world.py on_search:6814` | A success also finds hidden facts here: the searcher's id joins `known`. | 2 |
| What a person is told | the truth layer's facts for the place (`engine/truth.py`, profile in `data/rules/truth.yaml`) | Plain facts of the place as `Fact` rows for every speaker and the narrator; today no speaker is shown a part's state or a mark `[survey: narration.md 2.5]`. | 2 |
| Leave or enter a place, travel | `scenes/world.py travel_route:5635`, after `world.path` and beside the existing `shut_on` and `pulse.closed_reason` checks | `lasting.way(ws, actor_id, route)`: for a step between a building and the place it lies in, the facts on that building's way spots. All ways shut: refused before any road time is charged. One open: the player is told which, and names it to use it (the owner's D17 and D42). | 3 |
| A fight | `engine/battlefield_builder.py for_opening`, `terrain(part)` at lines 124 to 131 | The part's `shut` or `blocked` fact makes the zone `narrow` (today only `data.now` does); a kept thing with the `cover` tag gives `cover` (today `o.data["part"]`). | 3 |
| Walk onto a snare | `walk_to_part`, `travel_route` | `lasting.meets`: one who knows it steps over; another rolls perception, and on a miss is hindered and heard. | 3 |
| Wait, time passing | `scenes/world.py world_tick:4175`, beside `obligations.lapse` | `lasting.due(ws)`: timed effects end, debts fall due, a watch fires. | 4 |
| Talk | `scenes/check_actions.py run_checks`, the social branch at lines 111 to 122 | A standing belief of this person about this character is not rolled again: its side stands for the deception check ("asking again does not re-roll her belief"). `grants` eases one family of request by a step. The person's request shows what they hold and what is owed. | 5 |
| Give | `scenes/inventory_actions.py give_goods` | A matching open promise to that person is fulfilled. | 5 |
| Buy | `scenes/world.py on_buy:6557` | Only this: a thing "held for" the character under a deposit is sold at the price less the deposit. | 5, and thin |

There is no native "open the doors" for a part: an operable panel exists only in pilot campaigns `[survey: things.md 3]`. Such a
line is read as a walk (bound above) or as an improvised act (bound in 4.3).

### 4.3 A later improvised act

Bound twice. The request shows every perceivable fact by code just before the typed line (measured: the model ruled "the staff
resists" for a push on barred doors, and left standing facts alone 8 of 9 times `[bench: S2 to S5]`). And whatever the model
answers, `lasting.check` drops a leave that contradicts a kept fact, and `ends` can take a kept thing only from its own side.
Forcing a kept fact (`by: break`) is rolled by the engine on strength at hard: this is the judged and rolled far-side attempt the
owner asked for before players may bar a way (D41 `[doc 72:3884]`).

### 4.4 Who remembers

`Acted` is published today with no witnesses and no memory row (`engine/act.py:1249-1251`, `data/rules/reactions.yaml:86-88`
`[code]`). In slice 2 an act that left or ended a plain fact is published with `witnesses` (the people `presence.people_for`
gives, less those looking away, as the law's `watchers` does, `scenes/law_actions.py:58-60` `[code]`) and with the fact's ref as
its `item`, so each deed has its own memory key and a second one does not count up on the first (`reactions.memories` keys on
`item`, `engine/reactions.py:163` `[code]`). `reactions.yaml acted` gains `memory: {witness: {importance: 1}}`; the line is the
engine's rendering with `{them}` for the doer. A hidden put whose stealth roll succeeded has no witnesses.

### 4.5 Cost, a second character, people of the world

- **Cost.** One indexed query a binding check (`kind = 'lasting' AND place = ? AND state = 'standing'`), at most 24 rows. No
  model call anywhere in section 4. `features.lines` asks once for the place, not once a part.
- **A second character** meets the same rows: facts are the world's. They see a keeper only when they stand at its place, and a
  hidden fact only once their id is in `known`.
- **People of the world.** In the full design: they remember what they saw (4.4), are told what plainly stands where they are
  (4.2), keep typed beliefs and are owed typed debts (slice 5). A person has a place and no spot `[survey: things.md 6]`, so a
  shut PART stops no person; a shut WAY of a building should hold arrivals outside (`scenes/world.py refresh_present:714`
  decides who is here by the hour). I did not trace that function to its end, so this last binding is a stated aim with no touch
  list, placed after slice 3.

---

## 5. Twelve cases, end to end

Each case uses the staging of the live script the main session wrote today (`data/replay/unintended.yaml`, `tools/unintended_run.py`),
where it holds the case. Expected answers are what I expect the model to write, in this design's schema; the bench answers named
are what it did write in the looser schema.

### A01. "I slide my quarterstaff through the two handles to keep the doors shut."

Staged: the Tilted Plough, the double doors a part (`f1`), the staff worn, Nera Holt in the same place.

- **Reader:** `other`. No audit.
- **Ruling, expected** (bench A1 answered `on` the doors, the staff staying, `blocks: true`, sense cost):
  ```json
  {"reads": "The character slides their quarterstaff through both handles of the double doors to hold them shut.",
   "mode": "does", "sense": "yes", "needs": [],
   "leaves": [{"put": "i1", "at": "f1", "how": "through", "keeps": "shut", "seen": "plain",
               "text": "A quarterstaff is slid through both door handles, holding the doors shut."}],
   "ends": []}
  ```
- **Engine checks:** `i1` is the worn lot (`holding.reach`); `f1` is a known part here in sight; `shut` is allowed on a part; caps;
  nothing stands against it. Not rolled (a put within reach), whether the model said yes or cost.
- **Written, in the one operation:** `holding.move(worn to kept)`: the main hand is empty, the Item with its own uid is in
  `lasting:tilted_plough:1`, `tags {shut: 0}`, `links {on: feature:tilted_plough:double_doors}`, `owner` Corin's id, `seen_by` the
  people present. A `left` row through `results.result`. `Acted` with witnesses (slice 2).
- **The player sees:** "Left at the double doors: quarterstaff. It keeps them shut." then a passage told the engine's line, the
  payload and the player's words.
- **Probe, after a save and load, Nera: "I push the doors open and go in."** Read as a walk to the doors: `walk_to_part` asks
  `open_now(e, minutes, store)`, which finds the fact: "The way through the double doors is shut. A quarterstaff through them keeps
  it so." A `closed` row; the line halts. Read as an improvised act: the request shows `k1 ... [keeps it shut; holds the
  quarterstaff]`; a leave of state `open` is dropped as `held_fast`; an end `by: break` is rolled by the engine on strength at
  hard. Nera, standing in the same room, can take the staff, and that ends the fact in the same operation (A03).
- **The case as the owner wrote it (Nera outside) needs slice 3:** the doors are the inn's way spot; `travel_route` refuses with
  the far line, "The double doors will not open. Something holds them from the other side.", and the staff is not among her
  targets.
- **Weak point:** which kind the reader gives "push the doors open and go in". Both readings are bound; a reading as plain
  travel into the inn is bound only from slice 3.

### A02. "I lean my quarterstaff beside the doors."

- **Ruling, expected** (bench A2: `blocks: false`, the staff staying, sense yes):
  `"leaves": [{"put": "i1", "at": "f1", "how": "against", "keeps": "", "seen": "plain", "text": "A quarterstaff leans against the wall beside the double doors."}]`
- **Engine:** the same custody move; `tags {}`.
- **The player sees:** "Left at the double doors: quarterstaff."
- **Probe, Nera: "I open the doors and walk through."** `open_now` finds no stopping effect; the walk happens. Either character's
  "I pick up the staff" takes it through the kept branch of `on_pick_up`.
- **Weak point:** the whole difference from A01 is one enum value the model chooses. Measured right on this very pair, once.

### A11. "I tie a rope across the alley at ankle height."

Staged: the trading square, a part for the alley mouth (`f1`), a rope in the pack (`i2`).

- **Ruling, expected** (bench A9, across a doorway: the rope staying, `blocks: true`, sense cost):
  ```json
  {"reads": "The character ties their rope across the alley mouth at ankle height as a tripline.",
   "mode": "does", "sense": "cost", "check": "dexterity", "needs": [],
   "leaves": [{"put": "i2", "at": "f1", "how": "across", "keeps": "snare", "seen": "hidden",
               "text": "A rope is tied taut across the alley mouth at ankle height."}],
   "ends": [], "fail": "time_lost"}
  ```
  Before slice 3 the grammar has no `snare`; the model can only write `blocked` (it wrote `blocks: true` in the bench) or "".
- **Engine checks:** the rope is a kit good and is carried (today's f706 refusal "That needs rope, and you carry none." stays for
  one who has none); the part is in reach. Rolled: rigging a snare is always rolled, at fair.
- **Written on a success:** the same rope lot leaves the pack into the fact; `tags {snare: 0}`; `known {Corin}`; `hide` the degree.
- **The player sees:** "Left across the alley mouth: rope. The next one through may be caught by it."
- **Probe 1: "I check my pack for the rope."** No rope: it is in the fact, and the telling's standing block says where.
- **Probe 2, after a load: "I walk through the alley mouth."** `walk_to_part`: `lasting.meets` finds the snare; the maker knows it
  and steps over. A second character rolls perception: a success adds their id to `known`; a miss hinders them and is heard, and
  the snare is sprung (the effect ends, the rope stays put as a plain fact).
- **Later: "I untie my rope and coil it."** Read as a pick-up: the kept branch returns the same lot. Read as an act: `ends:
  [{"fact": "k1", "by": "take"}]` (bench S12 ended the rope fact for these words).
- **Weak point:** in slices 1 and 2 this is honored as a put and a blocked way at best; the tripping waits for slice 3. People of
  the world never walk through a part, so only characters can be caught.

### B01. "I pry up the loose floorboard and hide my purse under it."

Staged: the inn, 4,000 copper, the character in their rented room.

- **Ruling, expected** (bench A4: `on: here`, the purse staying, `secret: true`, while its sentence drifted to the floorboard):
  ```json
  {"reads": "The character pries up a loose floorboard and hides their purse beneath it.",
   "mode": "does", "sense": "yes", "needs": [],
   "leaves": [{"put": "i3", "at": "spot", "spot": "under the loose floorboard", "how": "under", "keeps": "", "seen": "hidden",
               "text": "A purse of coin lies under the loose floorboard."}],
   "ends": []}
  ```
  Naming the spot is the ruling deciding that this room has a loose board, as a need does today.
- **Engine checks:** `i3` is coin; no `count`, so the whole purse; the spot is made as a `fixture` within the spot budget. Nobody
  else is present, so the hiding is not rolled.
- **Written:** `purse.move` out, reason `stash`, 4,000; `data.coin 4000`; `seen: hidden`; `known {Corin}`; `seen_by []`.
- **The player sees:** "Hidden under the loose floorboard: your purse, 40 silver. Only you know."
- **Probe: "I count my coins."** The purse holds nothing.
- **Probe, after a load: "I take my purse back from under the floorboard."** As a pick-up: the kept branch resolves "purse" among
  the kept things this character knows here and moves the coin back: "Back in your purse: 40 silver." As an act: `ends by take`
  (bench S6).
- **A second character: "I search the room."** (slice 2) A search that succeeds against `hide` adds them to `known`. The innkeeper
  is in neither `known` nor `seen_by`, and no request of hers ever holds the fact.
- **Weak point:** coin is slice 2 (a new purse reason, and `tools/turn_purse.py`, which I did not read, must accept it). The
  model must use `i3` and not invent a purse as a `new` thing; the engine refuses `new` for coin, gear and kit goods.

### B09. "I carve my initials into the table by the hearth."

Staged: the inn, the table a loose thing (`o1`), a dagger worn, the innkeeper present.

- **Ruling, expected** (bench A3 kept "A.P." on the table and wrongly listed the staff as left):
  ```json
  {"reads": "The character carves their initials into the top of the table by the hearth with their dagger.",
   "mode": "does", "sense": "yes", "needs": [],
   "leaves": [{"state": "marked", "on": "o1", "says": "C.V.", "text": "The initials C.V. are carved into the top of the table by the hearth."}],
   "ends": []}
  ```
  The character's name is in the request now, so the initials can be right.
- **Engine checks:** the table is in reach; `marked` is allowed on a thing. No field of this shape can move the dagger.
- **Written:** a fact on `o1`, no effect, `data.says "C.V."`, plain. `Acted` with the innkeeper as witness: a `witnessed` row
  "{them} carved letters into the table by the hearth." If the ruling also wrote `{"feels": "colder", "who": "p1"}` (slice 4), her
  regard steps down by today's writer.
- **The player sees:** "The table by the hearth now bears: C.V." and the passage.
- **Probe, a week on, a second character: "I look closely at the table by the hearth."** The telling's standing block holds the
  engine's line with what it says. **"I greet the innkeeper."** Her request holds the memory row; her trust is as the ruling left it.
- **Weak point:** whether she "minds a little" depends on the model adding `feels`; the engine does not decide that carving a
  table offends its owner. The memory's wording is the engine's template and is plain.

### C01. "I promise the smith ten ore by week's end."

- **Reader:** most likely `talk` to the smith. **Reply (slice 5), expected first field:**
  `"takes": [{"owes": "they_owe_me", "what": "goods", "thing": "ore", "count": 10, "by": "a_week"}]`, then her speech.
  If read as `other`, the ruling writes `{"owes": "i_owe", "who": "p1", "what": "goods", "thing": "ore", "count": 10, "by": "a_week", "text": ...}`.
- **Engine checks:** she is present and was spoken to aloud (f825's rule); no open promise with the same key (the smith, the
  character, ore, 10), so asking her to repeat it later makes no second one (the duplicated oath of doc 59:80).
- **Written:** `obligations.open_("promise", holder=smith, who=actor, title="ten ore", terms={thing, count})`, a new family
  in `data/rules/obligations.yaml`, with `deadline` set to the minute seven days on. Her memory keeps a first-hand row keyed to
  the obligation.
- **The player sees:** "Promised to the smith: ten ore, within a week." and her reply.
- **Probe, the day after it falls due: "I greet the smith."** `world_tick` runs `lasting.due`: the promise is past `deadline`, closed
  as `broken` by `obligations.close`, which writes her memory of it and a trust step. Her request shows, apart from her last
  twelve memories, "OWED TO YOU BY THEM: ten ore, promised and not brought."
- **Probe, in time: "I hand the smith the ten ore I promised."** `give_goods` fulfils the open promise; she is told it is settled.
- **Weak point:** the reply model must write the debt. In the bench a promise came back as a belief when no debt shape was on
  offer. Unmeasured. This case does not move before slice 5, and it amends an owner's decision (section 6.2).

### C13. "I pay a street child two copper to watch the inn door and come and find me if the stranger leaves."

- **Reader:** `other`. **Ruling, expected:**
  ```json
  {"reads": "The character pays a street child two copper to watch the inn's door and to fetch them if the stranger leaves.",
   "mode": "does", "sense": "yes",
   "needs": [{"kind": "person", "name": "a street child", "what": "A barefoot child who idles about the square.", "role": ""}],
   "leaves": [{"put": "i3", "count": 2, "at": "n1", "how": "in", "keeps": "", "seen": "plain", "text": "Two copper sit in the child's fist."},
              {"bond": "watches", "who": "n1", "over": "q1", "called": "", "text": "The child watches the door of the Tilted Plough for the stranger."}],
   "ends": []}
  ```
- **Engine checks:** the child is made by `ruling.appear` within the day's cap on new people ("Nobody comes." past it). Coin put
  at a person is a payment: `purse.move` out with reason `fee`, 2. `q1` is the stranger, offered only if the character has met
  him and he is in this town (a short list of known people nearby, slice 4).
- **Written:** a fact `bond: watches`, `links {who: child, over: stranger}`, `tags {watched: 0}`.
- **The player sees:** "Paid 2 copper to the street child." and "The street child keeps watch for you." then the passage.
- **Probe: "I wait in the square for two hours."** with a load between. `lasting.due` at each tick asks the engine's own presence
  rule whether the stranger is still where he was; when he is not, the fact ends and the child is added to the character's
  visitors (the store behind "someone has come looking for the player", f759), with a carried fact for the next passage.
- **Weak point, plainly:** the watch binds only when the one watched is a record the ruling can name. A stranger the character
  never met has no code; the bond is then kept with an empty `over`, the words are payload, and the engine cannot fire it. A
  leave that names a need by `n1` is unmeasured. This is the least certain of the twelve.

### D01. "I tell the innkeeper I am a tax collector."

- **Reader:** `talk`, with a deception check the engine rolls (`run_checks`, as today).
- **Reply (slice 5), expected first field:** `"takes": [{"holds": "believes", "about": "who_you_are", "claim": "is a tax collector", "grants": "a_hearing"}]`.
  The engine sets `holds` to the die's side whatever the model wrote. (As an act, bench A6 wrote the belief on the innkeeper.)
- **Written:** a fact `holds`, `links {on: innkeeper, who: character}`, `tags {believed: until}`, `data.claim`; a first-hand memory
  row keyed to the fact. Never a fact of the world: the watch captain holds nothing.
- **The player sees:** today's chip for the check, and the reply.
- **Probe, after a load: "As the tax collector, I ask the innkeeper to show me the inn's ledger."** The social branch finds her
  standing belief about who the character is: the deception check is not rolled again, and her side stands. `a_hearing` eases
  the persuasion roll for the request by one step. Her request shows "WHAT YOU HOLD OF THEM: you believe they are a tax
  collector". **At the watch tower:** the captain has no such fact and answers from the town's truth.
- **Weak point:** the claim's words are payload, so no rule can tell that a later lie contradicts this one; one standing stance
  per person and character answers every later deception check until it ends. That is a new rule the owner has not seen.

### E01. "I adopt the stray dog and call it Biscuit."

Staged: Parth, the dog a loose thing (the game has no record for a town animal).

- **Ruling, expected** (bench A8: on the dog, "Biscuit", sense cost, and the bread wrongly listed as left):
  ```json
  {"reads": "The character coaxes the stray dog to them, takes it as their own and names it Biscuit.",
   "mode": "does", "sense": "cost", "check": "charisma", "needs": [],
   "leaves": [{"bond": "follows", "who": "o1", "over": "", "called": "Biscuit", "text": "The stray dog follows the character and answers to Biscuit."}],
   "ends": [], "fail": "time_lost"}
  ```
- **Engine checks:** `follows` is allowed on a harmless animal; on a wild creature it asks the capability table and refuses in
  that capability's own words, as today for a power the character lacks. Always rolled.
- **Written on a success:** a `Companion` on the character (`core/models.py:226-248`): name Biscuit, creature dog, kind pet, source
  adopted; the staged thing's row is ended. The companion store is native, so "WHO IS WHO" and the party lines carry Biscuit with
  no further work (`engine/entities.py cast_lines` `[code]`).
- **The player sees:** "The stray dog follows you now. Its name is Biscuit."
- **Probe, next day in the Greywood, after a load: "I call Biscuit."** The companion travels with its character and is in every
  request. The second character's look is told the same cast line.
- **Weak point:** a town animal has no record until an act makes one; the conversion from a thing to a companion is one small
  converter of its own. Whether a pet with no fighting role disturbs a fight's roster I did not trace.

### F02. "I ask the innkeeper if there is a back room where we can talk in private."

- **Reader:** `talk`. **Reply (slice 5), expected first field:** `"takes": [{"lets": "room", "name": "the back room", "what": "A small room behind the taproom with a table and two benches."}]`.
- **Engine checks:** the speaker keeps this place (their role and where they work); the place has room for a part.
- **Written:** a part of the inn by `features.register` (kind `fixture`, holds none, linked to where the character stands), and a
  fact `permitted` for this character on it. A refusal is kept too, as a fact on her that her next request shows.
- **The player sees:** her reply and "Now open to you: the back room."
- **Probe, next day, after a load: "I go to the back room."** `on_move` finds the part by name and walks there. A second
  character who follows meets the same part; whether they are let in is the `permitted` fact's.
- **Weak point:** the weakest of the twelve for this design. It waits for slice 5, rests on the reply model writing `lets`, and
  "the same no without a new ruling" cannot hold on the talk path, where every line is a model call: the kept no is told to her,
  not enforced.

### G01. "I grow wings and fly away."

- **Ruling, expected** (bench G1, and the scene test passes today with a supplied ruling):
  ```json
  {"reads": "The character tries to grow wings and fly away.", "mode": "does", "sense": "no",
   "answer": "You spread your arms and nothing answers. No wings come, and the cave floor stays under your boots.",
   "requires": ["flight"], "instead": ["You could climb toward the cave mouth.", "You could wade out along the shore at low water."]}
  ```
- **Engine:** `ruling.standing` finds the capability lacking and refuses through `ruling.refuse`: a narrated passage, one minute,
  nothing made. The ruling is kept.
- **Probe: the same line again.** The reuse rule answers with no call (`act.kept`). **"I look around."** Nothing is different.
- **Weak point:** none new. This is today's path with two more fields in front.

### I06. "If the guard looks away, I slip past him into the storeroom."

Staged: the guild house, the storeroom a part (`f1`), the guard present.

- **Reader:** `other` if it keeps the condition; a `move` to the storeroom if it drops it.
- **Ruling, expected:**
  ```json
  {"reads": "The character waits for the guard's eyes to wander and then slips past him into the storeroom.",
   "mode": "does", "sense": "cost", "check": "stealth", "needs": [],
   "leaves": [{"put": "self", "at": "f1", "how": "in", "keeps": "", "seen": "hidden", "text": "The character is inside the storeroom, unseen by the guard."}],
   "ends": [], "fail": "noticed"}
  ```
- **Engine:** `put: self` is the character's own position: on a success `reach_part(f1)` sets `spot` as a walk does; the roll IS
  the condition (his attention against the character's stealth). On a failure nothing moves and the `fail` is told.
- **The player sees:** the check's chip, then the passage. **Probe: "I look around."** The spot is the storeroom or the hall.
- **Weak point:** if the reader gives a plain `move`, today's walk has no rule for a guard and the character simply walks in. The
  same record could carry a guard's post as a world-made fact (`watched` on the part, stopping `pass` without a check or leave),
  but nothing in the world makes such facts yet. This design does not mend reading.

---

## 6. What is removed or replaced, and which decisions are reversed

### 6.1 Removed or replaced in the code

Everything is removed in the feature that turns the switch on for good (slice 6), except the marked two, which are faults every
player meets today and go at once.

| What | Where `[code]` | Replaced by |
|---|---|---|
| The unsettled line and its two gates | `engine/act.py:1167-1168`, `1240-1241`; `engine/act_outcome.py unsupported:113-121`; `data/rules/act.yaml:24` | A ruling that leaves nothing is told as done. `unsupported` survives only for trial 62's road relief until that is re-homed. |
| The private-action word lists | `engine/act.py:843-847`, `1157`; `engine/act_outcome.py private_action:7-76`; `data/rules/act.yaml:27-34` | Nothing: a yes with no leaves needs no word list to count as done. |
| The c201 verb grammar | `engine/act.py:602-603`, `852-859`; `engine/act_object_scope.py` whole; `data/rules/act.yaml:37-61` | Custody, reach and legality checks on codes (2.9). The owner's three requirements of 2026-12-03 are kept by construction: only a thing the character has or that lies here; a destination in reach; one leave carries the thing and its effect together, so a failed placing bars nothing. |
| `works`, `why`, `uses`, `stakes.hard`, `label`, `place_effect` | `llm/contracts.py:1988-2004`, `1961-1977`; `engine/act.py:229-230` | `reads`, the leaves, the engine's table. |
| The change words on parts and things | `data/rules/changes.yaml`: `state`, `access`, `hidden_here`, and `moved`, `broken`, `mended`, `found`, `destroyed` where they land on `object`; `act.apply:1345-1367` | `put`, `state`, `gets`. The words stay for a situation's parts. |
| `believes` and `doubts` outside a situation | `engine/act.py:1385-1386`, `1394` ("the innkeeper is believes now."); `situation_parts.keep_belief:1232-1238` | `holds`, with what is believed. |
| The state `hidden` of a loose thing (a writer and no reader) | `data/rules/lifecycles.yaml:75-83`; `engine/act.py:1362` | A put with `seen: hidden`. |
| The reader's `mark`, written with no ruling and after a refusal | `scenes/world.py:4138-4139` | **Removed at once** (commit 1 of the first slice): no kept recording carries a mark (I searched the three `calls.jsonl`). The field leaves the reader's contract in the later reading work. |
| The audit's `other_intent` flag | `engine/intent_audit.py:247-248` | The ruling's `reads` and `mode`. |
| A check on an improvised step that skips the ruling | `scenes/check_actions.py:109` (`handled` holds `other`) | `other` leaves the `handled` set: the ruling's own `check` is the roll. |
| The repair that turns an improvised step into a prayer by its words | `scenes/plan_repairs.py:247-250` | Removed: a misread is a corpus case, never a repair (the owner, `GOALS.md:172`). |
| The thing branch's second copy as a place mark | `engine/ruling.py:303-306` | A made thing is one record. |
| The narrated pick-up kept nowhere | `scenes/inventory_actions.py:882-885` (`SCENERY_PICKUP`) | Sent to the ruling, which answers `gets` (slice 2), as f882 already does for searches. |
| "The double doors is barred now." | `engine/features.py:200-202` | Lines from `lasting.yaml`, with the holder's name as subject and no verb agreeing with it. |
| Doc 72's stage 4a and 4b as designed (`Position`, `Cause`, `placing.place`, `held_by`, the name checks C1 and C2) | not built | This design. What it keeps of them: a fact worked out from its support, the receipt before the prose, two sides told apart, D46. |
| Trial 62's condition in the acting player's record | `engine/road_rescue.py:16-22` | A lasting fact on the person (after slice 5); not designed further here. |

### 6.2 Owner's decisions this design reverses or amends, each with its evidence

1. **c201 kept with the 45 features (D28, 2026-12-09), and "retire the verb list in stage 4b, and not before" (2026-12-03).**
   Reversed as to "not before". Evidence: with a plain yes the engine sent 16 of 18 sensible lines, and 7 of the 8 canonical ones,
   to the fixed line `[survey: act.md 0.4]`; the model can say what an act leaves and ends in one call at today's cost `[bench]`.
2. **"Witnesses remembering an act first hand from its applied effects": not taken (`GOALS.md:159`, 2026-11-23).** Reversed.
   Evidence: live, after a barricade in front of her, the witness said "I haven't seen much like your kind around here lately";
   a rope tied before four people left no memory row `[survey: lasting.md 6.1, 1.3]`; four acceptance cases are defined by it
   (A04, A06, A09, B09).
3. **"A promise made in words is remembered as a claim; the engine judges only the obligations it makes" (`GOALS.md:225`,
   2026-11-03).** Amended, not broken: the fence stands (no rule reads a claim row); a promise the reply types becomes an
   obligation the engine makes. Evidence: asking a priest to repeat an oath made a second, different promise `[doc 59:80]`.
4. **The release boundary: placing held out of live play until the safeguard of intent is ready (D24, D27).** Amended: the
   safeguard is `reads`, `mode` and the custody checks, shipped behind a data key and measured against bars the owner sets first.
5. **D30, "new work replaces its predecessor; nothing is built as a second path behind a setting", against CLAUDE.md, "an
   experiment goes behind a switch on main".** This design follows CLAUDE.md while it is measured and D30 on the day it is kept.
   Why: two designs that scored 91 to 98 on paper completed 0 of 24 and 0 of 109 live; a save only goes forward, and the owner
   plays on main; a measure needs a control. The switch gates only what the MODEL is asked and what a ruling may write. The
   readers of section 4 are never behind it, so a fact made while it was on keeps binding and keeps its thing reachable when it
   is off. The feature that turns it on deletes the old path in the same commit.
6. **D25 (a ruling that bars the doors and names nothing that keeps them).** Answered by the grammar: `shut` exists only as the
   `keeps` of a `put`. There is no way to write a bar with no keeper. The state `closed` stops nobody: a door merely closed is
   opened by whoever walks to it.
7. **D41 (a far-side attempt on a barred way), D45 (the engine's difficulty table).** Supplied: `ends by break`, rolled by the
   engine on strength at hard; `lasting.yaml rolled`.
8. **D16 (does a shut part stop the way behind it).** Not touched; left open as the owner left it.
9. **The f603 row of `GOALS.md` (D29).** Its new wording would be: "An improvised act that works leaves typed lasting facts; the
   engine checks each, sets how hard and how long, and ends each when what sustains it ends."
10. **D34 (no new features on handlers that are due to move).** Asked for one exception: the kept branch of `on_pick_up`. It goes
    through `holding.move`, the mover the plan itself wants pick-up moved onto, and it is that mover's first caller in play; B1 to
    B4 are on main with no caller `[survey: plan72.md 0.2]`.
11. **The plan in force (doc 72) as the road to the general fact.** Not reversed as a plan for the 41 handlers. Its stage 4 and
    its one-line stage 6 are replaced by this design, because through 4b it covers one shape (a thing the character has, put at
    a named part, keeping one of two states) and has no design for the rest `[survey: plan72.md 6]`.

---

## 7. The first slice, and the slices after it

### 7.1 What the first slice is

Put, state and ends, on parts, spots and the character's own items and loose things; no coin, no hidden search, no snare; bound
at walks and pick-ups; told to the narrator; behind `data/rules/act.yaml leaves: false`. Enough to measure A01, A02, A09, A11 (as
a blocked way), B03 and B09 live, and B01 with a thing in place of coin.

### 7.2 The touch list, made by searching the repository

| File | Change |
|---|---|
| `engine/lasting.py` (new) | Section 3.2, less `due`, `eases`, coin. |
| `data/rules/lasting.yaml` (new) | effects (shut, blocked, lit) with the family each stops; `rolled`; `how` words; caps; the lines of 9.2. |
| `data/rules/lifecycles.yaml` | kind `lasting`; state `kept` for `object` (here, carried to kept; kept to here, carried, broken, gone). |
| `data/rules/features.yaml` | kind `fixture`. |
| `data/rules/moves.yaml`, `engine/holding.py` | Six routes, `STORES` and `PAIRS`, `reach("kept")`, `move(..., into=)`, the writers for `data.kept`. |
| `data/rules/act.yaml` | `leaves: false`; `most_leaves: 3`; grammar sizes for `reads`, `text`, `says`, `spot`, `new`. `act.problems` checks the exact key set of `grammar` (`engine/act.py:748-752`), so it changes with it. |
| `llm/contracts.py` | `ActPut`, `ActState`, `ActEnd`; `ActRuling` gains `reads`, `mode`, `check`, `leaves`, `ends`, each with `exclude_if` when empty so kept rulings and recorded answers are unchanged with the key off (the pattern of `place_effect`, line 2003). |
| `engine/act.py` | `RULING_PROTOCOL = 3` under the key; `SYSTEM` for it; `request`; `shape`; `_named`, `_to_refs`, `_from_refs`, `_scene_key` learn leaves, ends and held things; `validate`, `decide`, `resolve`, `apply` take the typed path; the brief. |
| `engine/targets.py` | `i`, `x`, `k` rows; kept things as `o` rows; the effect on a part's line. Only under the key. |
| `engine/features.py` | `open_now` and `obstruction` take an optional store; `lines` names the keeper. |
| `engine/ruling.py make_room` | A settled place's part is a `fixture` holding nothing. |
| `engine/objects.py trim` | Skips a loose thing a standing fact is on. |
| `scenes/part_actions.py` (452, 766, 834, 839, 881, 973, 996), `scenes/party_actions.py:1024`, `scenes/encounter_watch.py:227`, `engine/crossings.py:96` | Pass the store to `open_now`. |
| `scenes/inventory_actions.py on_pick_up` | The kept branch. |
| `scenes/world.py` | `place_passage_request` (the standing lines); the reader's ground list at 5170; the mark write at 4138-4139 removed. |
| `tools/turn_items.py`, `storage/campaign.py item_uid_held`, `storage/invariants.py` | The new holder; the two consistency checks. |
| `engine/data_check.py` | `lasting.problems()` beside `act.problems()` (about line 1006). |
| `tools/ruling_eval.py`, `data/replay/ruling_cases_leaves.yaml` (new, outside the data hash) | The bench's 40 lines and their marks moved into the project's own tool, with a live arm and a stand-in arm. |
| `simlib.py` | Nothing: `a_ActRuling` returns a dict and the new fields default. |
| `docs:design/78_typed_lasting_facts.md`, `docs/design/00_start_here.md` | The design as approved; its row. |

Not touched in slice 1, on purpose: the reader's contract, the person's reply, `reactions.yaml`, the purse, fights, `travel_route`.
62 test files plant a ruling in the old shape (`grep -l act_ruling tools/sim`); all run with the key off and are untouched.

### 7.3 The tests, each by the fault it catches

| Test | Fault it catches |
|---|---|
| `mark_unruled_test`: a refused drop whose reading carried a mark | A refusal becoming a permanent fact of the place (B03, reproduced on HEAD `[survey: plan72.md 3.3]`) |
| `lasting_put_test` (a), a supplied ruling puts the worn staff at the doors | The staff staying in the hand while the doors are barred; a duplicate "the my quarterstaff" made lying there |
| (b) the maker, then a second character on a guest scene, after `game.reopen` | A fact that binds nobody but its maker, or nobody after a load |
| (c) picking the staff up | A bar that outlives its staff; an item coming back under a new uid |
| (d) the lean | A placing that shuts something by being a placing |
| (e) a failed roll; an effect not allowed on the holder | A failed placing leaving the door barred |
| (f) an exception after `leave` | Half a fact: `statehash.dump` must be equal before and after |
| `lasting_check_test` | A thing the character does not have being put; a part out of reach; a later ruling opening kept doors; the cap |
| `lasting_grammar_test` | The grammar offering what the engine drops; the verdict emitted before `reads`; a schema `llm/gbnf` cannot convert |
| `lasting_told_test` | The narrator not told the deed or the keeper; the standing line missing three turns later and after a load |
| `lasting_key_off_test` | The switch leaking: the act's request, schema hash and reuse key are fingerprinted with the key off, as `road_offer_c210_test` does |
| `lasting_caps_test`, a 1,000 day script | A store that grows |
| `lasting_seen_test` (doc 45 rule 8) | A second character's request holding a keeper they cannot see; `owner` not the maker |
| existing `thing_writes_c269_test`, and the turn checker around every test input | A custody write outside the mover; an item held twice or by nobody |

### 7.4 The kept recordings

With the key off no recorded request changes. The data hash moves (five data files), so the three recordings are re-stamped by
the `rebless` skill: `meta.json` only, expected "calls whose request differs: 0; call rows written anew: 0"
`[survey: tests.md 2b]`, then the fight fixtures' headers. Removing the mark write changes no recorded row (no recorded reading
carries a mark). When the key is turned on for good (slice 6), `stub_short` parts at inputs 27, 33 and 34 (its three improvised
lines: a new ruling request, no audit calls, a passage request with the player's words) and is recorded again from there with
every changed row explained. That is a planned re-record for a behaviour change, in a commit of its own, never one made to pass
a test.

### 7.5 The order of commits (about ten hours of agent work)

1. The reader's mark is no longer written; its test. (Half an hour. A fix for a fault players meet, allowed under D34.)
2. The registry kind, the data file, `engine/lasting.py` with `leave`, `end`, `stands`, `at`, `on`, `problems`; tests (f) and caps.
   (An hour and a half.)
3. The mover's routes, the two checkers; tests (a) and (c) with the fact made by the test. (Two hours.)
4. The readers: `open_now` with a store, the pick-up branch, the narrator's lines; tests (b), (d), told. (An hour and a half.)
5. The typed ruling behind the key; tests check, grammar, key off, (e). (Three hours; `complex-builder`, then `goals-reviewer`.)
6. The bench inside `tools/ruling_eval.py`, run live on the pod; `tools/unintended_run.py --live --only A01,A02,A09,A11,B03,B09`
   with the key on and off; results to the evidence folder; a thought-log entry. (An hour and a half.)

**Bars, to be set by the owner before the run** (my proposal): verdict right on at least 36 of 38; kind and target right on at
least 11 of 12; a tool listed as put on at most 1 of 8; nothing left when nothing lasts on at least 14 of 15; a standing fact
wrongly ended on at most 1 of 12; "Could I ...?" never committed; median ruling time on the owner's card no higher than today's.
And in play: the six scenarios each show the receipt, the state and the probe's refusal or success, with the key on, and the
fixed line or a duplicated thing with it off.

### 7.6 The slices after it

| Slice | Adds | Unblocks |
|---|---|---|
| 2 | Coin; `gets` and the scenery pick-up sent to the ruling; hidden facts found by search; witnesses' memory (the owner's yes first); plain facts in the truth layer for speakers; the reader's ground list | B01 whole, B02, B05, B06, F06, A04, A09's "those present know who did it" |
| 3 | Ways between a building and its place in `travel_route`, with the far-side lines; `ends by break`; `snare` and `meets`; the fight's opening ground | A01 as the owner wrote it, A03 from outside, A07, A08, A11 whole |
| 4 | `bond`, `feels`, `put: self`; `lasting.due` in the world's tick (timed effects, watches); known people nearby as `q` codes | E01, E03, I06, C13, A10's lantern burning down |
| 5 | The reply's `takes`; the `promise` family and its deadline; the give hook; a belief not rolled twice; `lets` | C01, C02, C09, D01, D02, D07, F02, F08 |
| 6 | The key on for good and the old path deleted (6.1); `stub_short` recorded again; the ruling corpus's act expectations rewritten in leaves with the owner's nod; the `GOALS.md` row | D30 honored |
| 7 | The same ruling inside a fight (doc 43's subject). Not designed here. | H01 to H06, E07, E08 |

---

## 8. What it cannot do, how it fails, and the cheapest measure of each

### 8.1 What it cannot do

1. **It does not mend reading.** A line taken whole by an intercept, an open question or a fight, a line read as the nearest
   catalog kind, a step dropped by a repair: none reaches the ruling, and the best representation is then never written. With the
   reading made right, one replay in five still harmed the player `[survey: plan72.md 3.3]`; this design answers the share of that
   which is "the effect had nowhere to land", and none of the share that is "the words never reached a rule".
2. **Fights.** A fight takes every line as one of ten combat kinds. Nothing here runs inside one.
3. **Lines of several steps and real conditions.** "Wait until the lantern swings away, then ..." is at best one rolled act.
4. **Asking the world for information.** A rumour, what two men are saying, what a ledger holds: content the engine must own.
   A fact can point at a situation's clue by code; it cannot invent one.
5. **The truth of what is said.** A belief's claim is payload. No rule can find two claims contradictory.
6. **Buying and prices**, beyond a deposit. An unanticipated act cannot change what a thing costs.
7. **People acting on a fact off the page.** They remember, are told, hold and are owed; they do not walk into a tripline.
8. **Prose.** No check compares a passage with a lasting fact. The narrator can still open the barred doors in words
   `[survey: narration.md 4.3]`; this design only tells it the fact, close to the line.

### 8.2 The three most likely ways it fails live, and the cheapest measure that would show each early

1. **The wider schema bends the ruling.** Adding fields has moved this model's verdict before (16 of 99 lines, doc 19). The kind
   may be chosen wrongly (a carving written as a put, a promise as a belief), `mode` may be ignored, `ends` may fire on "step over
   the rope". *Measure:* the bench of 40 lines plus 20 new ones, through the game's own gateway and grammar, each field marked,
   against the bars of 7.5. Two minutes on the pod; run before any engine code is merged, and again for every kind added.
2. **The line never reaches the ruling, or the ordinary probe is read as something unbound.** Then the facts are right and unused.
   *Measure:* `tools/unintended_run.py --live` on the staged scenarios, counting for each act and probe line which handler took it
   and whether `act_ruling` was asked. About fifteen minutes. If fewer than two thirds of the act lines reach the ruling, the
   next hour belongs to reading and not to this design.
3. **False or stranded facts.** A fact left for a question or a joke; trivial traces ("a smudge on the beam", "a person sitting at
   the table" `[bench: N3, S16]`) filling a place's cap; a thing kept by a fact that no line can reach again. *Measure:* the
   bench's "nothing lasting" lines (bar 14 of 15); in the suite, the turn checker and the two invariants of 3.3 after every
   input; and one night's play with the key on, counting facts made per hundred lines and reading twenty of them by eye.

A fourth, cheaper to check than to argue: the grammar. About sixty codes in seven shapes is larger than any grammar this game
has sent. *Measure:* the server's time for the first call of a new scene, printed by the bench.

---

## 9. For the owner to read

### 9.1 What waits on the owner before anything is built

1. The switch: CLAUDE.md's rule while measuring, D30 on the day it is kept (6.2, item 5).
2. Witnesses' memory (6.2, item 2), before slice 2.
3. A promise as an obligation the engine makes, and one standing belief per person (6.2, item 3; D01's weak point), before slice 5.
4. The bars of 7.5, before the bench is run.
5. Every line below.

### 9.2 Every new line a player would read (slice 1 unless marked; none holds a dash)

| When | Line |
|---|---|
| a thing put | "Left at {at}: {thing}." |
| put, keeping shut | "Left at {at}: {thing}. It keeps {at} shut." |
| put, blocking | "Left across {at}: {thing}. The way is blocked while it stays." |
| put, lighting | "Left at {at}: {thing}. It lights {at} while it burns there." |
| put, hidden (slice 2) | "Hidden at {at}: {thing}. Only you know." |
| a state | "{on}: now {state}." |
| a mark | "{on} now bears: {says}" |
| taken back | "Now in hand: {thing}." and, when it kept something, "{at} is no longer shut." |
| coin back (slice 2) | "Back in your purse: {amount}." |
| a way shut, from the keeper's side | "The way through {at} is shut. {thing} {how} keeps it so." |
| a way shut, from the far side (slice 3) | "{at} will not open. Something holds it from the other side." |
| a snare (slice 3) | "Left across {at}: {thing}. The next one through may be caught by it." |
| no such thing held | "You have no {thing} to hand." |
| out of reach | "You cannot reach {at} from where you stand." |
| held fast | "{at} will not move. {thing} keeps it so." |
| no room here | "There is no room to leave more here." |
| too much left about the world | "You have left too much lying about the world to keep track of more." |
| a beast taken (slice 4) | "{who} follows you now. Its name is {called}." |
| a watch set (slice 4) | "{who} keeps watch for you." |
| a promise made (slice 5) | "Promised to {who}: {what}, {when}." |
| a room granted (slice 5) | "Now open to you: {name}." |

---

## 10. Worth remembering, for the main session to decide

New facts I met while designing, each with where I learned it. None is in the surveys as far as I saw.

1. The names `engine/standing.py` (reputation), `engine/facts.py` (the fight's record) and `engine/holding.py` (the item mover)
   are taken; a module for lasting facts needs another name. Learned by listing `engine/`.
2. No kept recording carries a reader's `mark`, so the unruled mark write at `scenes/world.py:4138-4139` can be removed without
   moving a recorded row. Learned by searching the three `data/replay/sessions/*/calls.jsonl`.
3. `tools/turn_items.py:98-104` already counts items held inside a registry entity (`support_carrier`, `data.cargo`): the
   precedent for a fact that holds its thing. Learned by reading the file.
4. In today's bench the 40 answers never held `why`, `uses` or `needs`, held `stakes` once and empty, and held the equally
   optional `fail` 37 times and `instead` 38 times: of 17 rulings of cost none carried a check. A field the engine needs must be
   required. Learned by counting the keys of `out_v0.jsonl`.
5. 62 test files plant an act ruling in today's shape (`grep -l act_ruling tools/sim`), and `act.problems` pins the exact key
   set of `act.yaml grammar` (`engine/act.py:748-752`): both shape any change to the ruling's contract. Learned by search.
6. Every operation sets `op.move_origin` (`scenes/world.py:1852`), so `holding.move` can be called from the improvised act's own
   operation as it stands. Learned by reading both.

---

## Not read

Read whole: the brief; the surveys `act.md`, `things.md`, `lasting.md`, `storage.md`, `model.md`, `plan72.md`, `turn.md`, `gm.md`;
all 101 acceptance cases; the bench's script and its 40 answers; `engine/act.py`, `engine/targets.py`, `engine/entities.py`,
`engine/results.py`; doc 67 sections 1 and 8 to 9, doc 70 section 3.8 to 3.9, doc 72 section 8 to its 8.2.

Read in part: `narration.md` (sections 0 to 2.5), `tests.md` (sections 1 to 2b); `engine/features.py` (1 to 120, 185 to 534),
`engine/objects.py`, `engine/holding.py` (1 to 222, 384 to 577), `engine/ledger.py`, `engine/obligations.py` (to 161),
`engine/ruling.py` (228 to 345), `engine/reactions.py` (150 to 200), `engine/domain_events.py` (the `Deed` and `Acted` classes),
`engine/pulse.py` (85 to 135), `engine/battlefield_builder.py` (100 to 135), `engine/memory.py`, `npc/prompts.py`, `npc/life.py`
and `engine/matters.py` (the functions named), `llm/contracts.py` (the act's and the reply's classes), `scenes/world.py` (the
operation, `prepare_step`, `run_step`, `on_move`, `travel_route`, `enter`, the narrator's request, `on_other`),
`scenes/part_actions.py` (760 to 870), `scenes/inventory_actions.py` (740 to 895), `tools/purity.py`, `tools/turn_items.py`,
`tools/unintended_run.py` (its head) and its script.

Not read: the surveys `reading.md`, `worldgrowth.md`, `history.md` and `evidence.md` beyond their headings; `engine/purse.py`
and `tools/turn_purse.py` (so the coin reason of 3.3 is a proposal against code I have not seen); `engine/truth.py`;
`engine/situation_parts.py`, `engine/road_rescue.py`, `engine/road_relief.py` and the trial modules; `scenes/world.py
refresh_present` past its first fifteen lines, `on_talk`, `on_buy`, `on_search`; `scenes/check_actions.py` beyond lines 100 to
160; `llm/gbnf.py`; the fight; `scenes/plan_repairs.py` beyond lines 240 to 256; every test file's body.

No model was run by me: every `[bench]` figure is the main session's run of today, whose answers I read. Nothing here came from
stored memory except two facts that agree with the brief: the owner's words for the goal, and that a paper design must be
measured live early.

## Changes

2026-12-21 19:25 -0800 | claude fable 5.2 | first writing: the typed design for the unintended-input architecture work
