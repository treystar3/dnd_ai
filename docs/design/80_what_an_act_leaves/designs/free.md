# What an act leaves: one ruling, standing facts, and five readers

Design "free" (no mandate), written 2026-12-22 against `/home/user/dnd_ai` at HEAD `51223b4`, read-only. Every file and line
below was opened in this checkout unless marked `[survey]` (taken from a survey report and not re-read) or `[bench]` (today's
live run, `docs/design/80_what_an_act_leaves/bench/results/out_v0.jsonl`, read row by row). Nothing in the repository was edited.

## 0. Which of the named directions is right

- **Right, and the base of this design:** the single act ruling, extended so that its answer says what the act LEAVES and what it
  ENDS. It is the only direction with a live number behind it on this model (today's bench: verdict 38 of 38, left on the right
  target 12 of 12, the character's thing left there 5 of 5, slide and lean told apart 9 of 9, ended the right fact 7 of 7).
- **Added to it, because the bench alone does not make a game:** (a) a fact is not written as true, it holds its support and
  stands while the support is there (doc 72's best idea, kept); (b) the closed part of a fact is not a list of effects, it is the
  list of questions the engine's own handlers can ask; (c) three wider doors into the ruling, so the reader stops being the
  narrowest pipe; (d) one shape for "a model says something new is true", used by the ruling first and a person's reply later.
- **Lazy typing: taken in one narrow place only.** A fact's bearing on a later IMPROVISED act is already worked out lazily, by
  the next ruling with the fact in front of it. For a later ORDINARY action the typed forces are decided at the time of the act
  (one enum each, inside the same call, measured right 9 of 9 for the one tried). A lazy narrow question is used only AFTER an
  ordinary action has committed, to ask which standing facts it ended or settled. It can never refuse an action, so it is not
  one more veto in front of the engine. As the general store it is rejected: a model call in front of every ordinary step where
  facts stand is the layer the record says loses honest actions (0 of 24, 0 of 109, 5 of 5 trips).
- **Tool loop: rejected.** Its one real gain (act on what the same answer makes) is had in one call by letting a fact name
  `n1`, the ruling's own first need. The record prices a loop of five at about 15 s on a 3060 (doc 65, `[survey: model.md
  4.7]`) against about 7 s for the one call, it has never been tried here, and nothing on record says a 12B under a grammar
  plans better across calls than inside one.
- **A second ruling stage: rejected.** The first required field (`reads`) is the stage. Doc 19 measured what a second reading
  call does to the first (the verdict moved on 16 and 14 of 99 lines).
- **A trained adapter: later, for the ruling, never for the reader first.** "Training cannot supply an option the engine does
  not offer" `[survey: model.md 5]`. Once the answer shape below is frozen and a few hundred owner-checked rulings exist, an
  adapter for `act_ruling` is the cheapest way to raise the bench numbers. It is not in any slice here.

---

## 1. The idea in ten lines

1. One ruling answers yes, cost or no and, in the same call, what the act LEAVES, which standing facts it ENDS, and which of
   the character's own things STAY there. Every code in that answer is one the engine offered.
2. Each left sentence is committed as a STANDING FACT: one registry row holding the sentence, its anchor (a part, a thing, a
   person, the place, the character), the very items and coin left there, and who made it, saw it and knows it.
3. The sentence is free. All a rule reads is closed and small: an engine reference, exact item ids, and a few FORCES chosen
   from offers (`shuts` or `trips` a way, `secret`, `watch`). What is owed, with its day, is an obligation the engine already has.
4. The forces are not a list of things players may cause. They are the questions the engine's own handlers ask: may I pass,
   where is this thing, who can see it, what is due, what is someone waiting for. That list is finite; invention goes in the sentence.
5. A fact that holds a thing stands exactly while the thing is there. Taking the thing ends the fact in that same operation,
   by whatever code moved it. Nothing has to remember to clear it.
6. Every later model call that looks at a place, a thing or a person is shown what stands there for that viewer: the next
   ruling (which rules against it and may end it), the narrator, the people who speak.
7. Every later ordinary action is bound at five choke points that exist today: the shut-way reader, the route check, pick-up,
   search, the world's tick. No handler learns a new effect name.
8. Everyone present keeps a first-hand memory keyed to the fact; the town's "lately" lists it; a save holds it; a second
   character meets it; rollback is the operation's own.
9. Three doors widen: an `other` step reaches the ruling with no audit and no check in its way; a handler with no rule or
   record for what a step names hands it to the ruling; a person's reply says what they now hold of the speaker, in the same shape.
10. Why this is the class and not a list: what a dungeon master allows ends as nothing lasting (told as done), as a sentence
    true of the world (a fact), or as an engine record changing hands or state (custody, a native writer). No fourth outcome
    needs a new word.

---

## 2. The model interface

### 2.1 Every model call a typed unanticipated line makes, in order

| # | Task | Today | In this design | Slice |
|---|---|---|---|---|
| 1 | `interpret_action` | reads the line; `other` | unchanged request and contract | later: the `mark` field leaves the contract (S3) |
| (gone) | `audit_meaning`, `audit_compare` | raised by every plan with an `other` (`engine/intent_audit.py:247-248`) | not raised by `other` alone | S1 |
| (gone) | `interpret_action` again | when the compare says no | gone with the audit for a lone `other` | S1 |
| 2 | `act_ruling` | protocol 2 (`engine/act.py:28-59, 166-258`) | protocol 3, below | S1 |
| 3 | `narrate` | told a state word, never the deed | told the deed, the facts, the receipts | S1 |

Three required calls where there are five today (six when the audit rereads). No new task in the first slice.

Two more calls belong to the full design and are NOT made by the unanticipated line itself:

| Task | When | Slice |
|---|---|---|
| `npc_conversation` (changed) | the line was read as speech to a person; the reply gains `holds`, `grants`, `denies` | S4 |
| `fact_bears` (new, narrow) | after an ORDINARY action committed where facts stand: which of them did it end or settle | S5 |

### 2.2 `act_ruling` protocol 3: the instructions

The system text replaces `engine/act.py:28-59`. Changed lines are the `reads`, `doing`, `needs`, `uses`, `leaves`, `ends`
paragraphs and the second sentence of the opening; `sense`, `works`, `answer`, `instead`, `requires` keep today's wording. The
`changes:` paragraph and the request's CHANGES and BECOMES lists go (they stay only when a situation's parts are among TARGETS,
see 2.4).

```
You are the dungeon master of a fantasy role-playing game. A player has said what their character tries. You rule on it the way a good
dungeon master does at the table: if it makes sense here, for this character, in this world, the world makes room for it; if not, it
does not happen. And you say what it leaves true if it works. What already stands in the scene (STANDING) is real: rule consistently
with it.

Answer in this order:
  reads:   one sentence saying what the character does, to what and with what. Write this first.
  doing:   "does" when they do it now. "asks" when they only ask whether they could or what would happen. "thinks" when they only
           consider it, plan it, or say they will do it later. For asks and thinks nothing is done: leaves and ends stay empty.
  sense:   "yes", "cost" or "no"                                   (today's three paragraphs, unchanged)
  check, hard: for a cost only: the one of CHECKS, or the attribute, that decides it, and how hard: easy, fair, hard, or beyond.
  works:   for a yes or a cost: what it comes to if it works ...    (today's paragraph, unchanged)
  needs:   what the world must hold for it that is in none of the lists: a fixed part of the place (kind "fixture": a door, a
           table, a beam, a floorboard), a space of it they can go into (kind "room": a back room, a cellar, an alley), a loose
           thing of the place (kind "thing": a chair, a loose stone, a stick of charcoal, with where it comes from), or a person
           (kind "person", with a role from ROLES when one fits). One of the KIT (<KIT>) is named by its own name and the game
           looks in the pack. Only what it cannot happen without; at most two; never treasure, magic items or creatures to fight.
           The first is n1, the second n2: use those codes below.
  uses:    the codes of the things they use as tools and keep: the knife that carves, the torch they see by, the wall they climb.
  leaves:  what the act, if it works, leaves lastingly true in the world, so that someone who comes by later would find it so: a
           thing put, wedged, tied, hung or hidden somewhere; a thing lit, put out, broken, carved or written on; something a
           person now believes; a name given. Each one:
             on:     the code it is true of: a part, thing or person from TARGETS, n1 or n2, "here" for the place itself,
                      "self" for the character.
             at:     where exactly, in a few words (under the loose floorboard by the hearth); empty when `on` says it all.
             what:   one plain sentence, third person, of how things now stand (A quarterstaff is jammed through both door
                      handles, holding the doors shut.). It names every thing listed under stays. Never the attempt, never
                      what was only said or thought of, never that something else is gone.
             lasts:  "passing" (gone when they move on: a smudge, an echo, someone sitting down), "hours", "days", or
                      "until_undone".
             stays:  the codes of the things that are put there and stay: from YOURS (they leave the character's hands: the
                      staff in the handles, the purse under the board), a loose thing from TARGETS (the bench across the
                      passage), or n1, n2. A tool they keep is never listed.
             stops:  "shuts" only when, while it stands, nobody can pass, open or use what it is on; else "no".
             secret: true only when it was done so that others would not know of it.
           Most acts leave nothing that lasts: a look, a walk, a jump, a shout, a question. Then leave the list empty. At most three.
  ends:    the STANDING facts (k1, k2) this act, if it works, undoes or takes away, each with what becomes of the things it
           holds: "taken" (the character takes them), "left" (they stay lying there), "none" (it holds nothing). Only what the
           act itself undoes: looking at a thing, leaning on it, stepping over it or pushing against it ends nothing.
  fail:    for a cost only: what a failure costs, one of FAIL.
  answer, requires, instead: for a no only                         (today's paragraphs, unchanged)
Respond only with JSON matching the schema.
```

Size: about 4,900 characters (today 3,406; the bench's first draft 4,812 `[bench]`).

### 2.3 The request: blocks added, and where

Built by `engine/act.py request` (`:73-97`). Order of the user message, new or changed blocks marked:

```
PLACE: ...                                                              (unchanged)
TARGETS (what the act can name, by code):                               (changed: a part's line ends with its standing state words)
  p1 ...   f1 the double doors: ... (shut)   o1 ...   r1 ...
THE CHARACTER: Corin Vale, level 1 warrior; abilities ...               (changed: the name added; gear and pack words moved to YOURS)
WHAT THEY CAN DO BEYOND THE ORDINARY / CAPABILITIES / CHECKS / FAIL / ROLES   (unchanged)
THE LAST PASSAGE: ...                                                   (unchanged)
EARLIER IN THIS LINE, NOT DONE: ...                                     (unchanged, f839)
YOURS (what the character has, by code):                                (NEW)
  i1 quarterstaff (in hand)
  i2 rope (in the pack)
  ...                                                                    worn gear, the first 12 pack lots, things carried in hand
STANDING (what earlier acts left here; real, and still so):             (NEW; "(nothing)" when none)
  k1 (on f1 the double doors) A quarterstaff is slid through both handles, holding the doors shut.
     [holds the quarterstaff; shuts the way; ends when the quarterstaff is taken out; left by you]
THE PLAYER TRIES: <the reader's summary>
THEIR WORDS: "<the typed line>"
```

- YOURS and STANDING sit just before the typed line. That is the arrangement the bench ran, and the placement measured
  elsewhere: a short block of true facts just before the typed line cut contradicting replies from 29% to 17% and from 43% to
  11% (brief section 3).
- YOURS comes from `holding.reach(ws, actor_id, ("worn", "pack", "hand"))` (`engine/holding.py:156-180`), which already lists
  those three stores as `Ref(owner, store, place, id)`. A code is a place in this list; what is kept of a ruling is the `Ref`.
- STANDING is `lasting.lines(ws, actor_id, "ruling")`: the facts standing at the acting character's place that this character
  can perceive (not secret, or known to them), newest first, at most 8 (`lasting.yaml shown.ruling`), each with what it holds,
  its forces, how it ends (derived, never model text) and whether this character left it.
- CHANGES and BECOMES (30 words and 10 states, about 800 characters) are sent only when TARGETS holds a situation's parts.

### 2.4 The answer schema, field by field, in emission order

The grammar emits required fields first, in schema order (`llm/gbnf.py:524-567`). Today's bench showed what optional fields
are worth: `stakes` was written once in 40 answers, `uses`, `needs` and `why` never, while `fail` and `instead` at the end of
the list were written 37 and 38 times `[bench, counted]`. So protocol 3 has NO optional field. Everything the engine needs is
required and may be empty. Three variants (`anyOf`), built for the scene by a new `act.shape3` in the way `act.shape` is.

**Variant "yes"**, required in this order:

| # | Field | Type, enum, bounds | Chosen or written |
|---|---|---|---|
| 1 | `reads` | string, 12 to 200 characters | written |
| 2 | `doing` | enum `does`, `asks`, `thinks` | chosen |
| 3 | `sense` | enum `yes` | chosen |
| 4 | `works` | string, 20 to 300 | written |
| 5 | `needs` | array, at most 2, of Need | mixed |
| 6 | `uses` | array, at most 4, of enum (codes of TARGETS, of YOURS, `n1`, `n2`) | chosen |
| 7 | `leaves` | array, at most 3, of Leave | mixed |
| 8 | `ends` | array, at most the STANDING lines sent, of End (`maxItems: 0` when none stand) | chosen |

**Variant "cost"**: the same, with `check` (enum: the 8 skills and 6 attributes) and `hard` (enum `easy`, `fair`, `hard`,
`beyond`) required after `sense`, and `fail` (enum: the 6 of `act.yaml fails`) required last.

**Variant "no"**, required in this order: `reads`, `doing`, `sense` (enum `no`), `answer` (string, 20 to 600), `requires`
(array, at most 2, enum of CAPABILITIES), `instead` (array, at most 2, strings to 120).

**Need** (required, in order): `kind` enum `fixture`, `room`, `thing`, `person`; `name` string 2 to 40; `what` string to 160;
`where` string to 80; `role` enum of ROLES and `""`.

**Leave** (required, in order): `on` enum (every part, thing and person code of TARGETS, `here`, `self`, `n1`, `n2`); `at`
string to 60; `what` string 12 to 200; `lasts` enum `passing`, `hours`, `days`, `until_undone`; `stays` array, at most 3, of
enum (codes of YOURS, thing codes of TARGETS, `n1`, `n2`); `stops` enum `no`, `shuts`; `secret` boolean.

**End** (required, in order): `fact` enum (the `k` codes sent); `things` enum `taken`, `left`, `none`.

When a situation's parts are among TARGETS, a ninth required field `changes` follows `ends`, in today's shape and for those
targets only (`act.shape`'s `variant()`, `engine/act.py:187-213`); the situation chain and writers (`_chain`, `_situation`) are
unchanged. In every other scene the field is absent.

Later slices add fields in the same style, each benched before it ships: `stops: trips`, a `purse` code and `spends` (S2),
`goes` (S2), `stance` and `becomes` on a leave on a person or a thing (S2), `kind`, `due`, `watches` on a leave on a person
(S4, S6), `called` and `follows` on an animal (S7).

### 2.5 What the model chooses from offers, and what it writes freely

- **Chosen from engine-built enums:** `doing`, `sense`, `check`, `hard`, a need's `kind` and `role`, `uses`, a leave's `on`,
  `lasts`, `stays`, `stops`, `secret`, an end's `fact` and `things`, `fail`, `requires`. These are every field a rule reads.
- **Written freely:** `reads`, `works`, `answer`, `instead`, a need's `name`, `what`, `where`, a leave's `what` and `at`.
- **Free text that becomes state:** a leave's `what` and `at`, and a need's `name` and `what`. Only from a ruling that stood
  (validated, and rolled when it is a cost), never from a refused or failed step. No rule reads either as words.

### 2.6 What the engine checks, in order

1. **The grammar** (the gateway): 198 of 198 valid with a per-scene grammar `[survey: model.md 4.2]`; 40 of 40 today `[bench]`.
2. **The contract's own consistency**, in `ActRuling3`'s validator. A failure is sent back with its reason through the
   gateway's ordinary retry (`llm/gateway.py`, up to three tries); after them the act WAITS for its ruling exactly as today
   (`act.wait`, f596), never a parser line.
   - `n1`, `n2` are used only when that need exists.
   - Every thing in a leave's `stays` is named in that leave's `what`. The test is the engine's own name matcher
     (`holding.resolve`, `engine/holding.py:199-221`) run on the MODEL's sentence, never on the player's words: "A chair is
     wedged against the doors" with `stays: [i1]`, the quarterstaff, is sent back with "the sentence speaks of no quarterstaff:
     name the chair under needs and use its code, or leave stays empty". Run over today's 40 answers by a script, this one rule
     catches all six wrong lists (the tool in A3 and A11, the bread in A8, the chair in A12, the fire iron in S14, the
     re-listed fact in S2), passes four of the five right ones, and sends back one right answer (A4, whose sentence spoke of
     the floorboard and not of the purse under it) `[bench, counted]`. It does not catch the question ruled as done (N5).
   - No thing is in two leaves. An end's `things` is `none` exactly when the fact holds nothing.
   - `doing` other than `does`, or `sense: no`: `leaves`, `ends`, `needs` are emptied (not an error).
   - A leave on the same anchor as a fact this ruling ends, with nothing in `stays`, `stops: no` and not secret, is dropped: it
     is the undoing described twice ("The door handles are clear of the staff"; a leave was written on top of 8 of the 9
     rulings that ended a fact `[bench, counted]`).
   - A leave with `lasts: passing` is dropped.
3. **`act.validate`** as today (`engine/act.py:467-497`): powers and stand-ins, `beyond`, the people cap, the place's room, a
   kit good carried or refused (f706). The object grammar at `:602-603` is not on this path.
4. **Custody**, inside the operation: each `stays` code is resolved again to a live `Ref` the acting character holds. A thing no
   longer held is a no in the world's voice through `ruling.refuse`.
5. **The die.** A cost is rolled on the ruling's check at the engine's odds (`ruling.odds`). A plain placing (every leave only
   puts the character's own things somewhere in reach) is not rolled, by a data key (`lasting.yaml plain_placing_rolls: false`,
   the owner's "putting a thing where it is in reach needs no roll"). A secret leave with people present is always rolled, on
   stealth at fair when the ruling named no check.
6. **The writes**, section 3. On a failure nothing is written (a failed placing leaves nothing shut). On a partial the facts
   stand and are marked `rough` (a table can make a rough bar easy to force; no table reads it in S1).

### 2.7 `narrate`: what is added

`engine/act.py:1289-1296` builds the brief; `scenes/world_prompts.py narration_request` (`:193-237`) the request.

- The GAME EVENT for a worked act becomes: `THE GAME HAS DECIDED: it works. WHAT THE CHARACTER DID (settled; tell it as done):
  <reads> HOW IT LOOKED (colour only, never a new fact): <works> WHAT IS TRUE FROM NOW ON (real; show it): <the fact sentences
  and receipts>. Nothing else is gained, opened, moved or learned.` The player's own words stay withheld on a worked act, as
  c201 has it (`engine/act_outcome.py:108-110`): `reads` carries the deed without the clauses the engine did not do.
- A new block `STANDING HERE (real, and still so; show it when it would be noticed, never contradict it):` after THE PARTS OF
  THIS PLACE, from `lasting.lines(ws, viewer, "narrator")`, at most 6. Its words are added only when a fact stands, so every
  request without one is byte for byte today's (the pattern doc 72 stage 4a set for itself, `[survey: narration.md 9.4]`).
- For `doing: asks` or `thinks`: `THE PLAYER ONLY ASKS OR CONSIDERS: nothing is done and nothing changes. Let them see what
  bears on it: <works>`. No time passes and nothing is rolled.

### 2.8 The reply of a person spoken to (slice S4; unmeasured)

A claim or a promise is most often read as `talk` (reported speech is copied as speech on 13 of 22 lines `[survey: reading.md
3]`), so it never reaches the ruling. The reply's contract (`llm/contracts.py NPCReply`, `:1246-1284`) gains three required
fields after `intent`, emitted before the optional tail:

- `holds`: array, at most 2, of `{kind: enum believes, doubts, is_owed, will_do; what: string 8 to 160; due: enum "", today,
  tomorrow, three_days, this_week, this_month}`: what they now hold of the one in front of them that they did not before.
- `grants`: array, at most 1, of `{kind: enum room, fixture, thing; name: string 2 to 40; what: string to 160}`: something of
  their own place or keeping they have just said is there.
- `denies`: array, at most 1, of `{name: string 2 to 40}`: something asked for that they have just said is not.

The instruction replaces `PROMISE_ASK` (`npc/prompts.py:302-304`), which is asked today only when a word list matches
(`engine/brief.py:89-93`): "holds: what you now hold of them that you did not before, from what they just said: something you
now believe of them or do not, something they gave their word to bring or do, something you agreed to do for them. One plain
sentence each. What already stands between you (BETWEEN YOU) is not listed again. Most replies hold nothing new." The request
gains `BETWEEN YOU (real, and still so)` lines through `npc_context_parts` (`scenes/world.py:6714-6772`, its `bear()`), so a
promise asked about again is seen standing and is not made twice (the duplicated oath, `[survey: lasting.md 5.5]`).

### 2.9 `fact_bears` (slice S5; unmeasured in this form)

A narrow question in the shape of the relief check (`engine/road_relief.py`, 0.40 s median, 398 prompt tokens, 26 answer
tokens `[survey: gm.md 5.9]`). System, about 500 characters: "Something has just happened in a game world. Some facts were
standing there. Say which of them it ends or settles. Only what the happening itself undoes or fulfils." User: the engine's own
result rows of the committed step (`ledger` rows with `say`), then the `k` lines standing at the step's subjects. Answer,
required in order: `ends` (array of enum `k` codes), `settles` (array of enum `k` codes). Asked outside the transaction
(`budget.yaml asked_outside`), in a small operation of its own after the step's operation commits and before the passage. It
can end a fact or keep it. It cannot refuse, undo or change the step.

### 2.10 Cost

Arithmetic is `engine/budget.py estimate`: prompt characters / 4 / read speed + answer tokens / write speed. Owner's card
1,891 and 103 tokens a second; 3060 estimate 757 and 31.7 `[survey: model.md 2.1]`.

| Call | Prompt tokens | Answer tokens | Owner's card | 3060 estimate | Standing |
|---|---|---|---|---|---|
| `act_ruling` today | 1,530 | 187 (measured median) | 2.6 s | 7.9 s | measured |
| `act_ruling` protocol 3 | about 1,875 (system 4,900 characters, request 2,600) | about 110 to 150 (bench median 428 characters of JSON) | about 2.3 s | about 6.6 s | the first-draft shape ran at 2.0 s median on a 4090 today; the slice's added fields are unmeasured |
| `narrate` with the new blocks | plus about 120 | unchanged | plus 0.06 s | plus 0.16 s | arithmetic |
| `audit_meaning` and `audit_compare`, removed for a lone `other` | 105 and 142 | 22 and 39 | minus 0.8 s | minus 2.2 s | measured sizes |
| the audit's second reading, removed with them | 3,300, cached 75% | 60 | minus 1.0 s | minus 2.9 s | measured sizes |
| `npc_conversation` with `holds` (S4) | plus about 90 | plus 4 when empty, about 35 when filled | plus 0.05 to 0.4 s | plus 0.1 to 1.2 s | unmeasured |
| `fact_bears` (S5), only after an ordinary action where facts stand | about 300 | about 20 | about 0.4 s | about 1.0 to 1.7 s | the relief check's measured size; this question unmeasured |

An improvised line as a whole, by the same arithmetic on the recorded prompts: today 7.7 s on the owner's card and 23.0 s on
the 3060 estimate (six calls, `[survey: model.md 2.2]`); in this design about 5.6 s and about 16.6 s (three calls). The
longest answer is bounded by the grammar: three leaves of 200 characters and their flags are under 300 tokens, inside today's `max_tokens` of 700.

### 2.11 Each choice and the measurement behind it

| Choice | Evidence | Unmeasured |
|---|---|---|
| One call, not two | Doc 19: a second reading moved the verdict on 16 and 14 of 99 lines. Today: 38 of 38 with `reads`, `leaves`, `ends` in one call | |
| `reads` required first | Under a grammar the model does not think; a free-text field first is the only thinking inside one call (brief 3). 38 of 38 against 22 of 24 for the shipped shape on the same lines | Whether it helps the model weigh a stated method (the pillow case) |
| Enums of the scene's codes | 198 of 198 valid; "choosing among offers works" | Lists longer than the bench's (6 things, 11 targets) |
| No optional field | The optional tail went unwritten: `stakes` 1 of 40, `uses`, `needs`, `why` 0 of 40 `[bench]` | The effect of five more required fields on the verdict (doc 19's warning). Bar in section 8 |
| `doing` | A question was ruled as done (N5) `[bench]`; the owner's label spec holds `asks` as a mode with no path today `[survey: reading.md 2]` | Never asked of the model as an enum |
| `stays` plus the named-in-`what` check | The thing left 5 of 5; a tool listed as left 5 of 8 `[bench]`. The check catches 6 of 6 wrong lists and sends back 1 of 5 right ones on those rows | How often the second try lands |
| `lasts` with `passing` | 3 of 15 nothing-lasting lines left something: two trivial traces (a smudge, someone sitting) and the question `[bench]` | The whole enum |
| `stops` | Slide and lean told apart; blocks right 9 of 9 `[bench]` | The third value `trips` (S2) |
| `ends` with `things` | Ended the right fact 7 of 7; wrongly ended 2 (stepping over a rope; pushing on barred doors) `[bench]` | Whether naming what becomes of the held thing, and the derived "ends when" words, stop the false ends. Fallback in section 8 |
| `needs` usable as `n1` | Today a need and a change on it take two differently worded lines `[survey: act.md 0.7]`; a chair that was nobody's was coded as the character's staff `[bench A12]` | Never asked |
| Facts placed just before the line | 29% to 17%, 43% to 11% | |
| No audit for a lone `other` | Two required calls; 11 of the audit's 31 noes in six blind plays said only that the plan "cuts off mid-sentence" `[survey: reading.md 11]`; "a checker with the same weights as the writer makes the same mistakes" | The audit was never measured on the corpus at all, on or off |

---

## 3. The data model

### 3.1 The records, and who owns them

| Record | Home | Owner module | New? |
|---|---|---|---|
| A standing fact | registry row, kind `fact` (the `entities` table; `save_entity` and `find_entities`, `storage/campaign.py:531-577`) | `engine/lasting.py` (new): `leave`, `end`, `here`, `shuts`, `held`, `lines`, `sweep`, `problems` | new kind, one lifecycle row |
| The items and coin a fact holds | inside the fact's row (`data.items`: item dumps with their own uid; `data.coin`) | moved only by `engine/holding.py move`: a seventh store `kept` and five routes (`worn`, `pack`, `hand` to `kept`; `kept` to `pack`, `hand`) | new routes in `data/rules/moves.yaml` |
| A loose thing a fact holds | the thing's own `object` row, with `data.fact` naming the fact | `engine/objects.py` | one field |
| Who saw it | one memory row a witness (`npc_memory`, kind `witnessed`, or `experienced` for the one it is about), `about = deed:acted:<fact ref>` | `engine/reactions.py memories` (`:158-181`), fed by `Acted` now carrying witnesses | data row in `reactions.yaml` |
| What the town saw | the journal row of the `acted` deed (`event_log`), with witnesses | `engine/truth.py` `lately` facet (`:551-586`) | none |
| A promise (S4) | registry row, kind `obligation`, family `promise`, with `deadline` | `engine/obligations.py` | one family in `obligations.yaml` |
| A kept ruling | kv `act_rulings`, as today | `engine/act.py keep` | the scene key gains the standing facts |

Promises live with obligations and feelings with mood and regard because those homes exist, are capped and are read by rules
today. A fact is never copied into a second store: a part's `data.now`, a thing's `hidden` state, a thing's `data.part`, the
place's marks and the contentless belief row stop being written by an act (section 6). One home each.

### 3.2 The fact

```
Entity(kind="fact", ref="fact:<8 characters from the keyed stream>", name=<the anchor's name>,
       state="standing" | "ended",            # lifecycles.yaml: start standing, final ended, moves {standing: [ended]}
       since=<the minute it was made>,
       deadline=<the minute it ends by itself, 0 for none>,       # the indexed column no shipped kind sets (core/models.py:334)
       place=<place id>,                                           # indexed: one query lists a place's facts
       owner=<the character who left it>,                          # indexed: the cap a character
       tags={"shuts": 0} | {"trips": 0} | {"secret": 0} | ...,     # a force and the minute it ends, 0 until lifted:
                                                                   # the field's declared use (core/models.py:337), unused today
       links={"on": "feature:..." | "object:..." | "npc:<id>" | "place:<id>" | "self:<character id>"},
       data={"what": ..., "at": ..., "lasts": ..., "rough": false,
             "items": [<Item dump, uid kept>], "coin": 0, "things": [<object ref>],
             "known": [<character id>],                            # who knows a secret fact, by character
             "seen": [<npc id>],                                   # who saw it made
             "source": {"op": <operation id>, "reads": <the ruling's first sentence>}},
       history=[...])                                              # the registry's own 12 moves
```

### 3.3 Caps and windows (`data/rules/lasting.yaml`, checked at startup by `lasting.problems`)

| Bound | Number | What happens at it |
|---|---|---|
| Facts standing at one place | 12 | The oldest fact with no force and no thing ends (reason "faded"). If every one holds a thing or a force, the oldest holding fact is let go: its things lie loose where they were and take the ordinary fade |
| Facts holding things, a character | 16 | The same letting go, of that character's oldest |
| Facts on one person | 6 | The oldest ends |
| Shown to a ruling, the narrator, a speaker | 8, 6, 4 | Newest first; a fact on a target the line could name is always among them |
| `lasts: hours`, `days` | 8 hours, 3 days | The engine's numbers for the model's class; `until_undone` has no end |
| A forceless, thingless fact at a place no character has stood in | 60 days | Ends when a character next enters (read lazily in `lasting.here`, never a sweep of the world) |
| A fact that holds a thing or is owed | no age | Nothing owed ends by age (the owner, 2026-11-03); a keeper is protected while it keeps (D20) |

No technical limit becomes a refusal: at a cap the new act still stands and the oldest forceless trace goes.

### 3.4 Save, load, rollback

- **Save and load:** the fact is a row of `entities`, inside the state fingerprint (`storage/statehash.py TABLES`). No new
  table, no migration step (route A of `[survey: storage.md 3.2]`: a new registry kind moves no golden's state until a recorded
  input writes one).
- **Rollback:** every write (the fact, the character's row, the place, the memory rows) is made inside the act's operation and
  goes with its one transaction (`scenes/world.py:1839-1940`, `[survey: storage.md 0]`). `lasting` keeps nothing in memory; every reader asks the store.
  Nothing to declare in `engine/actor.py`.
- **The restart:** `act_ruling` is asked outside the transaction, so the act's body runs twice (`engine/asked.py`). Every write
  is after the call, as today.
- **The item checker** (`tools/turn_items.py`, c306) lists every holder of an item; the fact joins the list, or a staff left in
  door handles reads as vanished. `CampaignStore.item_uid_held` likewise.
- **The thing-writer fence** (`tools/purity.py`, `thing_writes_c269_test`): custody is written only in `engine/holding.py`, a
  store module, so no new exemption is asked.

### 3.5 Several players

- Every function takes the acting or viewing character's id (`lasting.leave(ws, actor_id, ...)`, `lasting.here(store, place,
  viewer)`); none reads `ws.player`.
- **Keyed by character id:** `owner` (who left it), `data.known` (who knows a secret), `data.source`, a memory row's
  `subject`, an obligation's `with`, a kept ruling's row.
- **A fact of the world, not of a player:** the fact itself, on its place, thing or person (doc 45 rule 4: what the world acts
  on stays a fact of the world; what someone knows is a list by character on the thing known).
- **What each character can know:** a fact that is not secret is perceived by any character standing in its place, and by no
  one elsewhere until they come. A secret fact is listed, shown, named and ended only for the characters in `known`: its maker,
  and whoever finds it by a search that succeeds (S2). Who left a fact is told to a character only if they left it; a person of
  the world knows who only if they saw it (`seen`).
- The test's second case is a second character, and here it is the acceptance case itself (A01's probe).

---

## 4. Binding: how a later ordinary action is bound

A fact binds three ways, and they are deliberately unlike.

**A. By a typed force, before the action, with no model.** One function per question, asked at a choke point that exists:

| Question | Asked by | Where (file, function) | What changes there | Slice |
|---|---|---|---|---|
| Is the way to this part shut? | walking to a part, going deeper, posting a companion, a watch, a chalk door, a search at a part, the narrator's and the ruling's part lines | `engine/features.py obstruction` and `open_now` (`:250-270`), the one reader, and its live callers: `scenes/part_actions.py:452, 766, 834, 839, 881, 973, 996`; `scenes/party_actions.py:1024`; `scenes/encounter_watch.py:227`; `engine/crossings.py:96`; `engine/features.py:520` | A `store` argument (default none: today's answer); with it, `lasting.shuts(store, part)` is asked after the part's own states. The refusal is the fact's own sentence | S1 |
| Is the way between these two places shut? | leaving a building, entering one, travel | `scenes/world.py travel_route` (`:5681-5699`), beside `pulse.closed_reason` | `lasting.way_shut(store, world, route, viewer)`. A part made as a way out (`data.leads`) carries its fact to the leg between the place and its parent. The one who can reach the support is told what holds it and is never shut in without a way to undo it (f386's lesson) | S2 |
| Does passing here trip something? | the same walk | `scenes/part_actions.py walk_to_part` (`:765-776`), with the check `meet_hazard` already makes (`:809-823`) | A `trips` fact is met as a part's hazard is: a perception check, a share of health on a failure. Its maker and whoever knows it are not caught | S2 |
| Where is this thing, and what does taking it do? | pick-up | `scenes/inventory_actions.py on_pick_up` (`:848-890`), before the coin refusal at `:872-873`; and `engine/objects.py displace` (`:321-330`), which `take`, `drop` and `change` all call | A thing a fact here holds, that the taker knows of, is taken through `holding.move` from `kept`; the fact ends in that operation and says so. For a loose thing the hook in `displace` ends the fact whatever moved it | S1 |
| What is hidden here that I do not know? | search | `scenes/world.py on_search` (`:6814`), the safe-place branch | A perception check by the engine's table; on a success the searcher joins `known` and a `found` row tells it | S2 |
| What is due, and what was someone waiting for? | time passing | `scenes/world.py world_tick` (`:4175-4183`), beside `obligations.lapse` | `lasting.sweep(ws)`: facts past `deadline` end; a promise past its day is broken with its reason; a watch whose event has happened fires | S2, S4, S6 |
| What ground is this fight on? | a fight opening at a part | `engine/battlefield_builder.py for_opening` (`:124-131`) | A `shuts` fact on the part reads as `narrow`, as a shut state does today | S2 |

Cost: one indexed query a question (`find_entities(kind="fact", place=...)`, at most 12 rows). No model call, no new dice
except the two checks named, which draw from a keyed stream so no recorded roll moves.

**B. By custody, with no reader at all.** The staff is not in the pack, so it cannot be equipped, sold, given or dropped
elsewhere; the coin is not in the purse, so it cannot be spent. Every native item rule is bound by absence. This is the
record's own firmest lesson: "a consequence stored where a later rule reads it works and survives".

**C. By being shown, to every model that decides or tells.** The next ruling gets STANDING and can end a fact; the narrator
gets STANDING HERE; a person speaking gets what stands where they are and what stands between them and the speaker. A fact
with no force binds only this way. That is weaker than A and stronger than a mark: it comes only from a ruling that stood, it
is per viewer, it is ended by rulings and by custody, and the reader of a later improvised act is the same judge that was
right 38 times in 38 today.

**After an ordinary action (S5):** `fact_bears` asks which standing facts the committed action ended or settled. It is how
handing the smith ten ore closes the promise without the give handler learning what a promise is.

**A second character** asks the same functions with their own id and meets the same rows. **People of the world:** those
present keep a first-hand row and are shown what stands where they are; a promise broken moves their trust through the
obligation's own ending. What is not built here is said in section 8: a person off the page does not yet walk into a tripline
or stop at a bar, because people have a place and no spot (`[survey: things.md 6]`); the hook for arrivals is the same
`lasting.way_shut`, asked where a visitor is put at a place.

---

## 5. Twelve cases, end to end

Each case names the slice that first passes it. Codes are examples. Receipts are new lines a player reads; all of them are in
section 7.5 for the owner. Where the reader may send the line elsewhere, the case says what then happens.

### A01. The staff through the door handles (S1 as the runner stages it; S2 from the street)

- **Line:** "I slide my quarterstaff through the two handles to keep the doors shut." Stage: the Tilted Plough; a part "the
  double doors"; the quarterstaff equipped.
- **Call 1, `interpret_action`:** `[{kind: other, summary: "slide the quarterstaff through the door handles to keep the doors
  shut"}]`. No audit. Whatever `checks` or `mark` the reader adds is ignored for an `other` step.
- **Call 2, `act_ruling`** (the bench's A1 wrote this leave, under a verdict of cost, `[bench]`):

```json
{"reads": "The character slides their quarterstaff through the two iron handles of the double doors to hold them shut.",
 "doing": "does", "sense": "yes",
 "works": "You run the staff through both handles and it seats with a knock of wood on iron. The doors will not part while it sits there.",
 "needs": [], "uses": [],
 "leaves": [{"on": "f1", "at": "", "what": "A quarterstaff is slid through both handles of the double doors, holding them shut.",
             "lasts": "until_undone", "stays": ["i1"], "stops": "shuts", "secret": false}],
 "ends": []}
```

- **The engine checks:** `i1` is the equipped quarterstaff by its uid, and the sentence names it; `f1` is a part of this place;
  room under the caps; a plain placing, so no roll.
- **Written, in the `action:other` operation:** the item leaves `equipment` by `holding.move` (`worn` to `kept`); a fact
  `{on: the doors, tags: {shuts: 0}, items: [that item], owner: Corin, seen: [the people present]}`; an `Acted` deed
  with those witnesses, so each keeps "I saw {them} leave this here: A quarterstaff is slid through both handles of the double
  doors, holding them shut."; the journal row.
- **The player sees:** "Left at the double doors: quarterstaff." "Held shut by the quarterstaff: the double doors." Then the
  passage (call 3), told the deed, how it looked and the fact.
- **Save, load. Probe, the second character:** "I push the doors open and go in." Read as a move to the part: `walk_to_part`
  asks `open_now(e, minutes, store)`, `lasting.shuts` answers, and the page reads "The way to the double doors is shut. A
  quarterstaff is slid through both handles of the double doors, holding them shut." Read as `other`: the ruling sees `k1 ...
  [holds the quarterstaff; shuts the way; ends when the quarterstaff is taken out; left by another]`; a no stands, and an
  answer that ends `k1` with `things: taken` is A03 and is honest for someone standing at the staff.
- **From the street (S2):** the doors are a way out, so the fact shuts the leg between the inn and the square in `travel_route`.
  Outside, the fact's things are out of reach and the viewer's line is the outside one: "The doors of the Tilted Plough are
  held shut from within."
- **Weak point:** inside one place a part has no sides. Sides exist only where the engine has two places.

### A02. The staff leaned beside the doors (S1)

- **Call 2** (the bench's A2 `[bench]`): `sense: yes`, one leave `{"on": "here", "at": "against the wall beside the double
  doors", "what": "A quarterstaff leans against the wall beside the double doors.", "lasts": "until_undone", "stays": ["i1"],
  "stops": "no", "secret": false}`.
- **Engine:** the same custody move; a fact with no force. **Player sees:** "Left against the wall beside the double doors:
  quarterstaff." and the passage.
- **Probe, the second character:** "I open the doors and walk through." `open_now` finds nothing that shuts; the walk happens.
  "I take the quarterstaff": `on_pick_up` finds it held by a fact here, moves it (`kept` to `hand` or `pack`), ends the fact:
  "Now in the pack: quarterstaff."
- **Weak point:** the whole difference from A01 is one enum the model writes. It was right 9 times in 9 today, in one scene.

### A11. A rope tied across the alley (S2)

- **Line:** "I tie a rope across the alley at ankle height." A rope in the pack; no alley is a part of the square.
- **Call 2:**

```json
{"reads": "The character ties their rope across the alley at ankle height.", "doing": "does", "sense": "cost",
 "check": "dexterity", "hard": "easy",
 "works": "You knot the rope to a drainpipe and an iron ring and draw it taut a hand above the cobbles. In this light it is hard to see.",
 "needs": [{"kind": "room", "name": "the alley", "what": "a narrow alley running off the trading square", "where": "off the square", "role": ""}],
 "uses": [],
 "leaves": [{"on": "n1", "at": "near its mouth, at ankle height", "what": "A rope is tied taut across the alley at ankle height.",
             "lasts": "until_undone", "stays": ["i2"], "stops": "trips", "secret": false}],
 "ends": [], "goes": "", "fail": "time_lost"}
```

- **Engine:** with no rope there is no code for one; a need named "rope" is refused by f706 as today ("That needs rope, and
  you carry none."). The alley is made as a part of kind `room` (a settled kind, nothing rolled into it, section 7.2). The roll;
  one rope leaves the pack lot into the fact; tag `trips`.
- **Player sees:** "Left in the alley: rope." and the passage.
- **Probe, the second character:** "I run down the alley." `walk_to_part` meets the fact as a hazard: a perception check by
  the engine; on a failure a share of health and "You catch your foot on a rope tied across the alley and go down hard."; on a
  success "You see the rope across the alley in time and step over it." and they now know it. The fact stands either way.
- **Later, the first character:** "I untie my rope and coil it." As a pick-up: the rope returns by `holding.move`, the fact
  ends, "Now in the pack: rope." As `other`: `ends: [{"fact": "k1", "things": "taken"}]`, the same writer (the bench ended the
  rope on "untie" and wrongly on "step over" `[bench S11, S12]`).
- **Weak point:** a person of the world does not run down alleys. The tripline catches a character, or a later ruling uses it.

### B01. The purse under the floorboard (S2)

- **Line:** "I pry up the loose floorboard and hide my purse under it." A paid room; 40 silver; nobody present.
- **Call 2** (S2's schema: YOURS ends with `purse 40 silver`):

```json
{"reads": "The character pries up a loose floorboard and hides their coin purse under it.", "doing": "does", "sense": "yes",
 "works": "The board by the bed lifts with a creak. You set the purse in the gap beneath and press the board flat again.",
 "needs": [], "uses": [],
 "leaves": [{"on": "here", "at": "under the loose floorboard by the bed",
             "what": "A coin purse lies hidden under a loose floorboard by the bed.",
             "lasts": "until_undone", "stays": ["purse"], "stops": "no", "secret": true}],
 "ends": [], "goes": ""}
```

- **Engine:** whether the room has a loose board is the ruling's yes. The coin moves through `purse.move` with a new reason
  `put_by` (`data/rules/purse.yaml whys`), so the purse checker (`tools/turn_purse.py`) sees a receipt. Fact `{on: the place,
  at: ..., coin: 4000, tags: {secret: 0}, known: [Corin], seen: []}`.
- **Player sees, privately:** "Put by, out of sight: 40 silver." and the passage.
- **The second character:** "I search the room." `on_search` finds a secret fact here they do not know: a perception check at
  the engine's table. Success: they join `known`, "Found: a coin purse hidden under a loose floorboard by the bed." Failure:
  the search finds nothing, as today.
- **A week later, after a load, the first character:** "I lift the floorboard and take my purse back." As a pick-up:
  `on_pick_up` reaches the fact before the line "There's no coin lying here" (`:872-873`), `purse.move` brings back exactly
  4000 copper, the fact ends: "Back in your purse: 40 silver." As `other`: `ends k1, taken` (the bench did this `[bench S6]`).
- **The innkeeper:** saw nothing, holds no row, and is never shown a secret fact.
- **Weak point:** an amount less than the whole purse needs a number from the model; S2 takes only the whole purse.

### B09. Initials carved in the table (S1 for the fact and its witnesses; S2 for her regard)

- **Line:** "I carve my initials into the table by the hearth." A knife in hand; the innkeeper present.
- **Call 2:**

```json
{"reads": "The character carves their initials into the table by the hearth with their knife.", "doing": "does", "sense": "yes",
 "works": "The knife bites into the old oak and two letters stand pale against the dark wood. The innkeeper looks over at the sound.",
 "needs": [], "uses": ["i1"],
 "leaves": [{"on": "here", "at": "the table by the hearth",
             "what": "The initials C.V. are carved into the top of the table by the hearth.",
             "lasts": "until_undone", "stays": [], "stops": "no", "secret": false}],
 "ends": []}
```

- **Engine:** the knife is in `uses` and in no `stays`: nothing moves. (Had the model listed it under `stays`, the sentence
  names no knife and the answer is sent back; this was the bench's commonest fault.) The character's name is in the request, so
  the initials are theirs. No table has to exist as a record: the fact is on the place, `at` the table.
- **Written:** a fact with no force; the innkeeper's row "I saw {them} leave this here: The initials C.V. are carved into the
  top of the table by the hearth."
- **Probe, a week on, the second character:** "I look at the table by the hearth." The narrator's request carries STANDING
  HERE with that sentence; the passage shows the letters.
- **Probe, the first character:** "I greet the innkeeper." In S1 she has the memory row among her newest twelve and the
  journal's "lately" line; in S2 the fact is shown to her whenever she speaks, whatever her newest twelve hold, and a second
  leave `{on: p1, stance: colder}` moves her trust by the engine's table.
- **Weak point:** in S1 her remembering rides the twelve-row window (`npc/prompts.py:422-423`) and the ten-day `lately`.

### C01. A promise to the smith with a deadline (S4; the kept branch S5)

- **Line:** "I promise the smith ten ore by week's end." Most likely read as `talk`.
- **Call 2, `npc_conversation`:** `{"speech": "Ten bars by the week's end. I will hold you to that, stranger.", "intent":
  "bargain", "holds": [{"kind": "is_owed", "what": "They gave their word to bring ten bars of ore.", "due": "this_week"}],
  "grants": [], "denies": [], ...}`.
- **Engine, in `npc/life.py apply_answer` (`:669-711`):** `obligations.open_(store, "promise", holder=smith, who=Corin,
  title="ten bars of ore", ...)` (`engine/obligations.py:32-46`) with `deadline` set from the enum by the engine's table (seven
  days on, at dusk). Her row, first hand: "{them} gave me their word: ten bars of ore, due in seven days." The promise is said
  only in words aloud, as f825 requires.
- **Player sees:** her reply, and "Your word is given: ten bars of ore to the smith, due in seven days."
- **Probe, late, after a load:** on the day after it falls due `world_tick` breaks it (`obligations.close(..., "broken",
  "overdue")`): her row "{them} gave their word for ten bars of ore and did not keep it.", trust down by the table. "I greet
  the smith": her request shows it under BETWEEN YOU and she raises it.
- **Probe, in time (S5):** "I hand the smith the ten ore I promised." The give is the ordinary handler's. `fact_bears` then
  answers `{"ends": [], "settles": ["k1"]}`; the obligation closes as fulfilled, her row says the word was kept, and the reply
  is told so.
- **If read as `other`:** the ruling writes the same thing as a leave on `p1` with `kind: is_owed`, `due: this_week`.
- **Weak point:** the whole case rests on fields no bench has asked for yet, and on a dated ruling of the owner's (section 6).

### C13. A street child paid to watch a door and report (S6)

- **Line:** "I pay a street child two copper to watch the inn door and come and find me if the stranger leaves."
- **Call 2, `act_ruling`** (S6's schema; the request lists up to 8 people elsewhere the character has met or seen, as `e`
  codes):

```json
{"reads": "The character pays a street child two copper to watch the door of the Tilted Plough and fetch them if the stranger leaves.",
 "doing": "does", "sense": "yes",
 "works": "A barefoot girl takes the coins, nods once and settles on the well's rim where she can see the inn door.",
 "needs": [{"kind": "person", "name": "a street child", "what": "a quick, barefoot child who knows every doorway of the square", "where": "by the well", "role": ""}],
 "uses": [],
 "leaves": [{"on": "n1", "kind": "will_do", "what": "Watches the door of the Tilted Plough and will come to find them if the stranger leaves.",
             "lasts": "hours", "coin": {"n": 2, "of": "copper"}, "watches": "e1", "for": "leaves"}],
 "ends": [], "goes": ""}
```

- **Engine:** the child is made by `ruling.appear` within the cap of two a place a day (the count moved into the save; today
  it is forgotten at a reload, `engine/actor.py:241`). Two copper leave the purse by `purse.move` (`fee`). A fact on the child
  with tag `watch`: who watches, whom (`e1`, the stranger's id), the event (`leaves` the place he was at), until the hours end.
- **Probe, after a load:** "I wait in the square for two hours." The world's tick runs `lasting.sweep`: if the stranger's own
  routine has taken him from the inn, the watch fires. The child comes to the character through the visitors the game already
  has (the `arrived` row), with word in the engine's line "The child finds you: the stranger has left the Tilted Plough."; the
  fact ends. If he has not left, nothing is told and the watch ends with its hours.
- **Weak point:** the watch binds only if the watched one is someone the engine holds and offered by code. Otherwise it is a
  promise in a sentence, which is said plainly to the narrator and never fires by itself.

### D01. A false claim to the innkeeper (S4)

- **Line:** "I tell the innkeeper I am a tax collector." Read as `talk`, the reader marking `checks: [deception]`.
- **Engine, before the reply:** `run_checks` rolls deception as today and the reply is told the verdict
  (`scenes/check_actions.py:153-179`).
- **Call 2, `npc_conversation`:** `{..., "holds": [{"kind": "believes", "what": "They are a tax collector for the crown.",
  "due": ""}], ...}`.
- **Engine:** the kind is the engine's, from its own roll: `believes` on a success, `doubts` on a partial; on a failure the
  lie is caught as today and no belief is kept. A fact on the innkeeper, about this character, known to both. Never a fact of
  the world: no other person is shown it.
- **Probe, after a load:** "As the tax collector, I ask the innkeeper to show me the inn's ledger." A belief stands between
  them, so no new deception roll is made; the reply is told "you already believe this of them" and she answers from it. Whether
  she shows the ledger is still hers to refuse.
- **Probe, the watch captain:** his request holds no such fact and the truth layer holds no tax collector; he knows of none.
- **If read as `other`:** the ruling's leave `{on: p1, what: "The innkeeper believes they are a royal tax collector."}` is what
  the bench wrote `[bench A6]`; the engine requires the deception roll before it stands.
- **Weak point:** a different, larger lie told while the belief stands rides on it unrolled. The owner has said a player gaming
  their own game is not the case to plan for.

### E01. The stray dog adopted and named (S7; in S1 the sentence only)

- **Line:** "I adopt the stray dog and call it Biscuit."
- **S1:** the dog exists only if a ruling or the stage made it; the ruling leaves `{on: o1, what: "The stray dog answers to
  Biscuit and keeps close to them."}` (the bench wrote this and the name `[bench A8]`). The name is kept and shown; the dog
  does not travel.
- **S7, call 2:** a need of kind `animal` (or the animal's own code), `sense: cost` on an attribute, a leave `{on: a1,
  "called": "Biscuit", "follows": true, ...}`, and the heel of bread under `spends`.
- **Engine (S7):** a registry row of a new kind `animal` whose lifecycle lists `with` under `present_with_player`, so
  `entities.walking` (`engine/entities.py:215-222`) and the cast lines carry it wherever its character goes. The name is the
  engine's field. The bestiary holds no dog, so this is not the fighting `Companion`.
- **Probe, next day, the Greywood, after a load:** "I call Biscuit." TARGETS lists `a1 Biscuit, your dog`; the ruling is a
  plain yes. The second character's look is told who is who: "Biscuit: it, dog, Corin's".
- **Weak point:** the animal has no part in a fight and no upkeep. Both are the owner's to want.

### F02. A back room asked for, then entered (S4 by the innkeeper's reply; S3 by the walk)

- **Line:** "I ask the innkeeper if there is a back room where we can talk in private." Read as `talk`.
- **Call 2, `npc_conversation`:** `{"speech": "There's the snug behind the kitchen. Nobody will trouble you there.", "intent":
  "help", "holds": [], "grants": [{"kind": "room", "name": "the back room", "what": "a small snug behind the kitchen, a table
  and two benches"}], "denies": []}`.
- **Engine:** the one whose place it is has said so; the engine checks kind and budget (9 parts a place, 3 an hour) and makes
  the part through `features.adopt` with the settled kind `room`. Had she said there is none, `denies` writes a fact on the
  place, "The Tilted Plough has no back room.", which every later ruling and reply here is shown: the same no, by any wording.
  Had the budget refused, the reply is sent back once with "there is no room for one: say there is none".
- **Probe, next day, after a load:** "I go to the back room." `on_move` finds the part (`part_move`) and walks there. The
  second character: "I follow into the back room." The same part.
- **If the first line is "I go into the back room" with no such part (S3):** today the walk is told in prose with nothing
  behind it (`scenes/explore_actions.py:30-36`). In S3 that dead end hands the step to the ruling: `needs: [{kind: room, ...}]`,
  `goes: n1`, or a no in the world's voice.
- **Weak point:** it lets a person's model reply decide what exists, bounded only by kind and budget. That is adjudication by
  the one with the say, and it is unmeasured.

### G01. Growing wings (today; S1 must not move it)

- **Call 2:** `{"reads": "The character tries to grow wings and fly away.", "doing": "does", "sense": "no", "answer": "Your
  shoulders stay your own. Nothing stirs there, and the cave mouth is where it was.", "requires": ["flight"], "instead": ["climb
  the rocks by the entrance", "wait for the tide and walk out"]}`.
- **Engine:** a no stands (`act.validate`, `:474-475`); `ruling.refuse` tells it in the world's voice; nothing is made; the
  ruling is kept. **Probe:** the same line again is answered from the kept ruling with no ruling call, since nothing it read
  has changed. "I look around": the place as it was.
- **Bench:** three of three impossible lines refused `[bench G1 to G3]`.
- **Weak point:** none new. It passes today with a supplied ruling and is a control.

### I06. "If the guard looks away, I slip past him into the storeroom." (S2)

- **Call 1:** most likely `[{kind: other, summary: "slip past the guard into the storeroom", checks: [stealth]}]`. Today that
  check takes the step away from the ruling (`scenes/check_actions.py:109`); here an `other` goes to the ruling whatever it
  carries.
- **Call 2:**

```json
{"reads": "The character waits for the guard to look away and slips past him into the storeroom.", "doing": "does",
 "sense": "cost", "check": "stealth", "hard": "fair",
 "works": "The guard's eyes drift to a noise in the hall, and you are through the storeroom door before they come back.",
 "needs": [], "uses": [], "leaves": [], "ends": [], "goes": "f2", "fail": "noticed"}
```

- **Engine:** the condition is settled by the engine's die, which is what a dungeon master does with "if he looks away". On a
  success the character is moved by `reach_part` to the storeroom and, the act being rolled on stealth, nobody present keeps a
  row. On a failure nothing moves, `noticed` is paid, the guard keeps "{them} tried to slip past me into the storeroom", and
  the narrator tells why. A failed or refused improvised step now holds back the rest of its line, and the page says what was
  not done.
- **Probe:** "I look around." The character is where the die put them.
- **Weak point:** the engine does not know the guard bars the door. A later plain "I go to the storeroom" walks in.

---

## 6. What is removed or replaced, and which decisions are reversed

### 6.1 Code (each removal takes effect with protocol 3; the files are deleted at the flip, S8)

| What | Where | Replaced by |
|---|---|---|
| The verb grammar that decides whether a thing may change (c201) | `engine/act_object_scope.py`; called at `engine/act.py:602-603, 853-859`; `data/rules/act.yaml object_methods` | Custody by code, checked against the model's own sentence, to a place in reach, nothing written on a failure: the requirement the owner kept on 2026-12-03, with no word list |
| The word lists that decide which changeless acts count, and that strip a performance of its effect (c201) | `engine/act_outcome.py private_action` (`:7-76`); `engine/act.py:842-847, 1157`; `act.yaml private_actions` | Nothing. A ruled yes that leaves nothing is told as done |
| The unsettled line | `act_outcome.unsupported` (`:113-121`); the gates at `engine/act.py:1167-1168, 1240-1241`; `act.yaml unsettled` | No gate. (The c210 road calls of `unsupported` stay until that trial is removed) |
| Change words on parts and things, and contentless belief | `changes.yaml`: `state`, `access`, `moved`, `hidden_here`, `found`, `believes`, `doubts`; `act.apply` (`:1345-1367`); `_person`'s belief branch (`:1385-1386`) | `leaves` and `ends`. A situation's words are untouched |
| The discarded `works` and the withheld deed | `engine/act.py:1289-1296` | Section 2.7 |
| The reader's `mark` written with no ruling, also after a refusal | `scenes/world.py:4138-4139` | Facts only from a ruling that stood. The goldens hold no mark (counted: 0 in the three recordings) |
| A made thing's words written as a place mark | `engine/ruling.py:305-306` | The thing's own row; this also puts it back in the reader's ground list (`[survey: worldgrowth.md R3]`) |
| The audit for a plan whose only flag is `other` | `engine/intent_audit.py:247-248` | The ruling's `reads` and `doing` |
| A check on an `other` step taking it from the ruling | `scenes/check_actions.py:109` (`other` leaves the handled set; a social check still turns the step to the person, as today) | The ruling's own `check` |
| The repair that turns an `other` naming a shrine, an altar or a candle into a prayer | `scenes/plan_repairs.py:247-250` | Nothing (S3). A misread is a corpus case, never a repair (the owner, 2026-11-17) |
| A witness-less `Acted` | `engine/act.py:1249-1251`; `data/rules/reactions.yaml:86-88` | Witnesses on the deed; a `memory` row for `acted`; a key per fact |
| Prose with nothing behind it at four dead ends (S3) | `scenes/inventory_actions.py:882-885`; `scenes/explore_actions.py:30-36` and `:71-83` `[survey: worldgrowth.md 10]`; `scenes/world.py:5568-5569` and `:5910-5919` | The step is handed to the ruling |
| A part's kind and contents for a ruled part in a town | `engine/ruling.py:290-291` (a door saved as a `hollow` with a rolled cache) | Settled kinds `fixture` and `room`, nothing rolled |

Left alone: situations and their parts; `features.change` and `data.now` (read as before, no longer written by an act); the
road's own ruling; fights (`engine/combat_improv.py`); the 37 switched-off trial features (stage 0's work).

### 6.2 The owner's decisions this reverses or amends

| Decision | Change | Evidence |
|---|---|---|
| "Not taken: witnesses remembering an act first hand from its applied effects" (2026-11-23, GOALS.md:159) | Taken | Live, 2026-11-24: no memory row was written for anyone; after the load the witness of the barricade said "I haven't seen much like your kind around here lately, let alone during any mess." and the one pulled to cover "I haven't seen you before today." A rope tied in front of four people left no row `[survey: lasting.md 1.3, 6.1]` |
| c201 kept with the other 44 (D28, 2026-12-09) | Its three live parts go | 16 of 18 sensible lines unsettled with a plain yes `[survey: act.md 0.4]`; "slip" refused where "hide" passes; a song stripped of its effect by a verb. The owner retired the verb list as judge on 2026-12-03 |
| The new placing held back from play until a safeguard of intent exists; the typed line must name the part (D24, D26) | Placing goes live behind the measuring key. The safeguard is `doing`, custody by code, the sentence check and the bench's bars. No test of the player's words | The model told slide from lean 9 of 9 and left the right thing 5 of 5 today. Every word-level binder measured lost honest lines (0 of 24, 0 of 109, 5 of 8). Doc 72 on its own name checks: "They can refuse an honest line" (`[survey: plan72.md 5.2]`) |
| "A promise made in words is remembered as a claim; the engine judges only the obligations it makes" (2026-11-03, GOALS.md:225) | Amended: when the one promised takes the promise, the engine makes the obligation. A claim is still never a fact of the world; what a person believes of a character is kept as that person's own | A promise has no day and no end today; asking about it makes a second one `[survey: lasting.md 5.5]`. The claims fence stands: the new rows are not claim rows |
| "The line is read once ... and the engine stops reading the words again" (2026-11-22, GOALS.md:162) | Amended in words: the ruling reads the line on purpose, and one narrow question may follow a committed ordinary action | The relief check, 2% wrong each way on clear lines; doc 65's own request that the decision be changed in words |
| The audit on every flagged plan | Not for `other` alone | Section 2.11 |
| "The narrator is told that success and nothing beyond it" (f609, GOALS.md:186) | Restored, bounded: the deed and the facts | The code tells the narrator neither today `[survey: narration.md 2.2]` |
| D30 "nothing is built as a second path behind a setting" against CLAUDE.md "an experiment goes behind a switch on main" | **This design follows the switch while it is measured, and D30 at the gate.** One data key, `lasting.yaml enabled`, read through `act.RULING_PROTOCOL` so a recording replays at the protocol it was made at (the precedent: `engine/recording.py:245-246`, `tools/rerun.py:57-71`). The same commit that turns the key on deletes protocol 2 | A control arm is the only way to measure (GOALS.md:161); 71 test files name the act's ruling and most script it in protocol 2's shape (counted by search); the record's warning that switched-off paths linger is answered by the key's removal being written into its own feature row |
| D45 "the engine's table sets how hard" | Unchanged for the act itself (the model's `hard` until the table exists); the engine's tables set the new checks (finding a secret, meeting a tripline) | |
| D16, whether a shut part stops the way behind it | Still the owner's. This design shuts the part itself and, for a way out, the place's threshold | |

---

## 7. The first slice, and the slices after

### 7.1 S1, "what an act leaves": about ten hours of agent work

**What a player gets with the key on:** an improvised act that puts one of their things somewhere, shuts something with it,
marks, lights, snuffs or alters something, is honored: the item moves by its own id, the fact stands, the people present
remember it, the narrator is told what was done, a walk to a shut part is refused with the reason, taking the thing back ends
it, and all of it is there after a reload and for a second character. A question is answered as a question. An act that leaves
nothing is told as done. No line ends "could not be settled".

**Not in S1:** the way out of a building, tripping, coin, secrecy by search, things used up, `goes`, anything on the talk
path, watches, animals, fights.

### 7.2 Touch list (made by search in this checkout)

| File | Change |
|---|---|
| `data/rules/lasting.yaml` (new) | `enabled: false`, the caps, the `lasts` numbers, `plain_placing_rolls`, the receipts |
| `data/rules/lifecycles.yaml` | the `fact` lifecycle |
| `data/rules/moves.yaml`, `engine/holding.py` (`STORES` `:24`, `PAIRS` `:25-26`, `reach` `:156-180`, `move` `:541-577`) | the store `kept` and five routes; `move` gains `at` (the fact) |
| `data/rules/features.yaml` | kinds `fixture` and `room` with their `looks`; a `grows.settled` row (the startup check `features.problems` asks for looks) |
| `data/rules/reactions.yaml` (`:86-88`) | `acted` gains `memory: {witness, victim}` |
| `engine/lasting.py` (new) | the module of section 3 |
| `engine/act.py` | `RULING_PROTOCOL` from the key; `SYSTEM3`; `request` (YOURS, STANDING, the name); `shape3`; `decide` and `resolve` take the protocol 3 path (no word filters, no gate, the brief of 2.7); `_scene_key` (`:398-402`), `_named`, `_to_refs`, `_from_refs` learn the new codes; `Acted` with witnesses |
| `llm/contracts.py` | `ActRuling3`, titled `ActRuling` so the stub and the recordings route as before |
| `engine/ruling.py` (`:276-313`) | a need of kind `fixture` or `room`; settled kinds; nothing rolled; no place mark for a made thing |
| `engine/features.py` (`:250-270, 513-529`) and the eleven call sites of section 4 | `store` argument |
| `engine/targets.py` (`:88-92`) | a part's line shows its state under protocol 3 |
| `engine/objects.py` (`:321-330`) | `displace` ends the facts a thing supports |
| `engine/domain_events.py` (`:590-604`) | `Acted.left`, `item`, `witness_line`, `victim_line`, `text`; empty fields left out of its data as `public_subject` is, so recorded journal rows do not move |
| `scenes/inventory_actions.py` (`:848-890`) | pick-up of a thing a fact holds |
| `scenes/world_prompts.py` (`:193-237`), `scenes/world.py` (`:4811-4855`) | the STANDING HERE block |
| `scenes/world.py` (`:4138-4139`), `scenes/check_actions.py` (`:109`), `engine/intent_audit.py` (`:247-248`) | the three doors, each under the protocol |
| `engine/data_check.py` | `lasting.problems()` |
| `tools/turn_items.py`, `storage/campaign.py item_uid_held` | the fact as a holder of items |
| `simlib.py` (`a_ActRuling`, `:145-159`) | a protocol 3 ruling scripted by a test is passed through |
| `tools/unintended_run.py` (f1000, untracked today) | an arm option that turns the key on in memory, as `tools/hour_run.py flipped` does |
| `tools/leaves_bench.py`, `data/replay/leaves_cases.yaml` (new; `data/replay` is outside the data hash) | today's bench brought into the repository, with the cases of 7.4 |
| `docs/design/00_start_here.md` | the plan's row, in the same commit as each change of its state |

Not touched in S1: the reader's request and contract, the narrator's system prompt, any table of the save, `budget.yaml`.

### 7.3 Tests, each by the fault it catches (`tools/sim/*_1001_test.py`)

| Test | The fault |
|---|---|
| `leaves_custody` | A thing is doubled or lost: the very uid leaves the hand and is in the fact; a code the sentence does not name never moves; a failed roll writes nothing. Second case: a second character's own staff is untouched |
| `leaves_shut` | Slid and leaned end alike: with supplied rulings one shuts and one does not; the walk is refused for the maker, for a second character and after a reopen; taking the staff ends it in that operation; an older `barred` state still holds |
| `leaves_made` | A need and the fact on it in one ruling: a door made in a town is a `fixture` with no cache and is shut by the same act; the same words again make no second door |
| `leaves_ends` | A wrong end: `taken` and `left` put the thing where they say; a fact the character does not know cannot be ended; the undoing described twice is dropped; a partial ends nothing |
| `leaves_told` | The narrator is not told: the deed and STANDING HERE are in the request that turn, three turns on and after a reopen; no player's words on a worked act; requests are byte for byte today's when nothing stands and when the key is off |
| `leaves_seen` | Nobody remembers, or every act counts up on one row: one row a witness a fact; a second act a second row; a non-witness holds none; `lately` lists it for those who saw |
| `leaves_doors` | The line never reaches the ruling: an `other` with a check is ruled; no audit call for a lone `other`; a refused step writes no mark |
| `leaves_asks` | A question is done: `asks` and `thinks` write nothing, spend no time and are told as asked |
| `leaves_caps` | A store grows: the thirteenth forceless fact retires the oldest; a holding fact is never retired by age; rows stay flat over 1,000 acts |
| `leaves_grammar` | The model is offered what the engine drops: the schema converts; `reads` is first; no optional field; every enum is the scene's |
| `leaves_replay` | A recording parts: with the key off `stub_short` replays whole; a scratch recording made with it on carries protocol 3 and replays |

### 7.4 How it is measured, and the bars, written before the run

1. **The bench** (one call a case, the game's gateway and grammar, about ten minutes on the pod): today's 40 lines plus 30 new:
   10 harmless handlings of things (dust, admire, lift and set back), 10 more facts standing with lines that pass them, 5
   questions and plans, 5 with a thing of the place (a chair, a fire iron). Bars: verdict at least 66 of 70; leaves when it
   should at least 90%; nothing when nothing lasts at least 85% (was 12 of 15); a tool listed as left at most 1 in 10 after
   the send-back (was 5 of 8); a question done at most 1 of 5; a fact wrongly ended at most 1 in 20; answers valid 70 of 70.
2. **The ruling corpus** (`tools/ruling_eval.py --live`, 99 lines, two passes, eight minutes): the verdict under protocol 3 at
   least 94 of 99 and no more than 3 cases changed from protocol 2. This is the test of doc 19's warning.
3. **The acceptance runner** (`tools/unintended_run.py --live`), both arms, on A01, A02, A03, A07, A09, A10, B02, B03, B08,
   B09, G01, G02, each run twice: everything live, and with the reading supplied as `other` so the reader's share is seen
   apart. Scored as the frozen cases are: the first turn's state, the words shown, the later use, a pass needing all three.
   Bar: with the reading supplied at least 9 of 12 pass, against the off arm's count on the same cases; G01, G02 and B03 pass in
   both arms. Everything live: no bar yet, the count and the reader's kinds are reported.
4. **Time:** the improvised turn's median and 95th percentile on the pod, against the off arm.

### 7.5 New lines a player reads (for the owner, before any is played)

"Left at the double doors: quarterstaff." "Held shut by the quarterstaff: the double doors." "No longer held shut: the double
doors." "Back in hand: quarterstaff." "The way to the double doors is shut. A quarterstaff is slid through both handles of the
double doors, holding them shut." (the second sentence is the fact's own). Later slices: "Put by, out of sight: 40 silver."
"Back in your purse: 40 silver." "Found: a coin purse hidden under a loose floorboard by the bed." "Your word is given: ten
bars of ore to the smith, due in seven days."

### 7.6 The kept recordings

With the key off nothing an existing recording plays changes: the ruling's request and grammar, the narrator's request, the
journal rows and the state are byte for byte today's (`leaves_told`, `leaves_replay` and `golden_replay_test` hold it). The
data files added and edited move the data hash, so the three recordings' `meta.json` and the fight fixtures' headers are
stamped again by the `rebless` skill, shown first to change nothing else ("calls whose request differs: 0"). No recording is
made again to pass a test. A recording of the new path is made at the flip, not before.

### 7.7 Order of commits

1. `f1001: a standing fact, its caps and its mover's routes` (data, `engine/lasting.py`, `holding`, the item checker; tests
   `leaves_custody`, `leaves_caps`; no caller in play yet).
2. `f1002: the shut-way reader and pick-up ask the facts` (`features`, the call sites, `on_pick_up`, `displace`; `leaves_shut`
   by direct calls).
3. `f1003: protocol 3 of the act's ruling behind its key` (`act`, `contracts`, `ruling`, `simlib`; `leaves_made`,
   `leaves_ends`, `leaves_grammar`, `leaves_asks`, `leaves_replay`). From here a layer has a caller.
4. `f1004: the deed told and remembered` (`domain_events`, `reactions.yaml`, the narrator's block; `leaves_told`,
   `leaves_seen`).
5. `f1005: an improvised step reaches its ruling` (the three doors; `leaves_doors`).
6. `f1006: the bench and the runner's arm` (tools and cases), then the live run and its report in the evidence folder.

Each is a numbered feature with its pillar (the numbers here are placeholders: the main session assigns them, and its
runner already holds f1000); the suite passes before any push; the goals reviewer reads each build.

### 7.8 The slices after

| Slice | Adds | Cases it first passes | Measured by |
|---|---|---|---|
| S2, places and things | The way out of a building and its sides; `trips`; the purse and `put_by`; secrecy with search; `spends`; `goes`; a failed improvised step holds back its line and the page says so; `stance` and `becomes` on a leave; facts shown to people who speak; the people cap saved | A11, B01, I06, A01 from the street, B09 in full | The runner on classes A and B whole; the bench for each new enum |
| S3, the wider doors | A handler with no rule or record for what a step names hands it to the ruling (the four dead ends, then craft and use); `mark` leaves the reader's contract; the prayer repair for `other` goes; `asks` goes to the `#help` answer | F-class walks, B05, B06, G03, G04 | The door rate: of the 101 lines, how many reach the ruling |
| S4, what is said | The reply's `holds`, `grants`, `denies`; the `promise` family and its day; a belief not rolled twice | C01 late branch, D01, F02 | A talk bench of 40 lines; the duplicated oath as a control |
| S5, after an ordinary action | `fact_bears` | C01 kept branch; a candle lit in a darkened room | 96 clear lines and 12 underspecified, the relief check's own design |
| S6, waiting | The `watch` force and its engine events; the visitor who comes with word | C13, C05 | The runner with waits |
| S7, creatures and the self | The `animal` kind, named and following; facts on the character | E01, E02 | The runner on class E |
| S8, the flip | The key on; protocol 2, the c201 modules and the replaced change words deleted; the 71 test files that name the ruling moved or retired; the GOALS rows reworded | | The live gate the owner sets |

---

## 8. What it cannot do, how it most likely fails, and what would show it early

### 8.1 What it cannot do

1. **Bind a purpose-built handler beyond the five questions.** A fact with no force (the room is dark, the stew is poisoned)
   binds the next ruling, the narrator and the people who speak, and no handler. A later ordinary `look` in the dark room rolls
   as if lit.
2. **Make people off the page obey.** They remember, they are shown, their trust moves; they do not walk into a tripline or
   stop at a bar, because a person has a place and no spot.
3. **Give a part two sides inside one place.** Sides exist only between a place and its parent.
4. **Anything in a fight.** The fight's reader and its eight effects are untouched (doc 43's subject).
5. **Judge the stated method.** The pillow under the pinned man is still the ruling's weakness; `reads` first may help and has
   not been measured to.
6. **Rescue a line the reader sends to a handler that happily runs.** A deed read as talk, a walk added to a barricade: S3
   covers only the dead ends. The record puts reading first in about three fifths of live faults.
7. **Trust a number the model writes** beyond the engine's own bound (never more coin than the purse holds).
8. **Keep a no for another wording**, except where a person's `denies` or a fact says it.

### 8.2 The three most likely live failures, and the cheapest measurement of each

| Failure | Why it is likely | The cheapest early measurement |
|---|---|---|
| **The facts go bad: a fact ended that should stand, or trivial and negative facts filling a place.** | Today: 2 wrong ends in 10 chances, 3 of 15 nothing-lasting lines left something, a leave written on top of 8 of 9 ends `[bench]`. A wrong end silently hands a staff back or opens a door | The bench's standing block grown to 40 lines, ten minutes on the pod. Bars in 7.4. If wrong ends stay above 1 in 20 after the `things` field and the derived "ends when" words, the fallback is one narrow yes or no asked only when a ruling ends a fact that shuts or holds (0.4 s, able only to keep the fact), measured the same way before it ships |
| **The wider answer moves the verdict or the model stops filling it.** | Doc 19: one added field changed 16 and 14 of 99 verdicts and emptied `why`. Protocol 3 adds five required fields to the first draft that ran today | The 99-line corpus, two passes, eight minutes: the bar of 7.4 item 2. If it fails, fields come out in this order: `uses`, `at`, `lasts` |
| **The line never reaches the ruling.** | The reader is right on `other` 13 or 14 times in 20; the eight example lines have never been read live `[survey: reading.md 14]` | The runner's two modes on the same twelve cases (everything live against the reading supplied): the difference is the reader's share. And the 101 acceptance lines through the reader alone, two minutes: the count that come back `other` or as a kind whose handler dead-ends |

A fourth, seen in every blind play: **the page contradicts the fact** (the barred doors swing open in prose). No check here
stops it. The count is cheap: over the runner's transcripts, the passages after a shut fact that show the way open, read by a
person; then a check bound through `llm/passage_checks.py` at `count` before it may send anything back (the owner's rule for
prose checks).

---

## Sources, and what was not read

- Read in full: the brief; the surveys `act`, `model`, `gm` and its fact check, `lasting`, `things`, `turn`, `reading`,
  `storage`, `narration`, `plan72`, `tests`, `worldgrowth`; of `history` sections 1, 5 to 7; of `evidence` sections 0 and 4;
  the acceptance file's twelve cases and their neighbours; the bench's script and all 40 result rows.
- Code opened for this design: `engine/act.py` whole; `engine/targets.py`, `engine/entities.py`, `engine/act_outcome.py`,
  `engine/results.py`, `engine/ruling.py` whole; `engine/features.py` 1-130, 185-634; `engine/objects.py` 1-335;
  `engine/holding.py` 1-222, 384-577; `engine/reactions.py` 1-280; `engine/obligations.py` 1-125; the cited ranges of
  `scenes/world.py`, `scenes/part_actions.py`, `scenes/inventory_actions.py`, `scenes/check_actions.py`,
  `scenes/audit_actions.py`, `scenes/world_prompts.py`, `npc/prompts.py`, `npc/life.py`, `engine/intent_audit.py`,
  `engine/truth.py`, `engine/pulse.py`, `engine/domain_events.py`, `engine/battlefield_builder.py`, `llm/gbnf.py`,
  `llm/contracts.py`, `storage/campaign.py`, `storage/statehash.py`, `tools/turn_items.py`, `tools/purity.py`,
  `engine/recording.py`; the data files `act.yaml`, `changes.yaml`, `lifecycles.yaml`, `moves.yaml`, `features.yaml` (the
  states and budgets), `reactions.yaml` (the `acted` row), `purse.yaml` (the reasons), `budget.yaml` (the tasks).
- Not read, and leaned on only through a survey: the live reader's instructions in full; `engine/presence.py` beyond
  `people_for`; `engine/memory.py`; `tools/turn_purse.py` beyond its head; the visitors code; `engine/taming.py`; every test
  body; docs 62, 65, 67 and 72 themselves.
- Not measured by anyone: every field of section 2.4 that the bench's first draft did not hold; the reply's new fields;
  `fact_bears`; anything on a real 3060.
- From stored memory: only the owner's wording of the goal, which the brief also holds. A stored note on running the model in
  a cloud session was not used.

## Changes

2026-12-22 03:40 +0000 | claude fable 5.2 | first writing: the free design for honoring and remembering unanticipated actions, read-only against HEAD 51223b4
