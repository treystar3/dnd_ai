# Judgment of the four designs through one lens: the model

One of four judges. Lens: can Gemma 4 12B, under a grammar, thinking off, do what each design asks of it, at the stated cost, as
reliably as the design needs. Nothing else is judged here (not the storage, not the plan of commits, not the owner's decisions).
Read-only in the repository. Written 2026-12-22 against `/home/user/dnd_ai` (HEAD `c6c66c7`, the designs' `51223b4` plus the f1000
runner; the lines I cite did not move).

How claims are marked. `[file]` I counted it myself from a result file named here. `[code]` I read the lines. `[reported]` a number
from `design/PROTOCOL3.md` section 6 (bench arms v6 to v8 and scene C) whose result files are not in the folder I could read.
`[arith]` my arithmetic with the budget's formula and the token sizes of the live baseline.

## 0. Evidence the designs did not use

All four designs cite one run, `pod/out_v0.jsonl`. Three more bodies of live evidence were on disk when I read, and they change
several verdicts.

1. **Later arms of the same bench**, the real model through the gateway and grammar: `pod/out_v1.jsonl`, `out_v2.jsonl` (57 lines,
   the inn the wording was tuned on) and `pod/o2_v2_B.jsonl`, `o2_v3_B.jsonl`, `o2_v4_A.jsonl`, `o2_v4_B.jsonl`, `o2_v5_A_s4.jsonl`,
   `o2_v5_B_s4.jsonl` (set B is a market with other things and verbs, 30 lines). The script is `pod/bench2.py`.
2. **The live baseline of the acceptance runner**, `runs/base1` (14 scenarios, the real model, the whole turn, judged twice):
   0 pass, 10 partial, 18 fail of 28 judgments `[file: judged.json]`. It holds the real reader's kind for every line and the real
   sizes and seconds of every call.
3. **`design/PROTOCOL3.md`**, the main session's frozen answer shape after eight arms, with its own table of results `[reported]`.

## 1. What the model was measured to do (the yardstick)

| Ask | Result | Source |
|---|---|---|
| Verdict yes, cost, no | 38 of 38, 49 of 50, 49 of 50, 49 of 50, 48 of 50 on A; 27 of 27, 27 of 27, 26 of 26, 26 of 26 on B | `[file]` v0 to v5 |
| Target by code, when the target is already a part or thing of the scene | 12 of 12, 11 of 12, 14 of 14 (three runs); B 10 of 10, 9 of 10, 9 of 9, 10 of 10 | `[file]` |
| The character's own thing that stays, when the line names it | 5 of 5, 6 of 6, 5 of 6, 6 of 6, 6 of 6; B 4 of 4 (three runs), 3 of 3 | `[file]` |
| `blocks` as true or false | 9 of 9, 10 of 10 (four runs), 5 of 5 (four runs on B). One unscored miss: a chalk X marked as blocking (v2 B28) | `[file]` |
| Takes nothing it should not (a tool kept, a thing of the place) | v0 3 of 8; v1 with the rule written in the instructions 9 of 14; A after tuning 16 of 16, 14 of 16, 15 of 16; **B 8 of 10, 6 of 10, 5 of 9, 7 of 10** | `[file]` |
| Leaves nothing when nothing lasts | v0 12 of 15; **v1, a required `leaves` list and the instruction alone, 16 of 23**; with a `lasting` yes or no enum before the list 22 of 23, 26 of 26, 26 of 26, B 13 of 13 (four runs) | `[file]` |
| Done or only asked, three values `does`, `asks`, `considers` (v1) | Every line that asks, tells, promises to or hires a PERSON was tagged `asks`: A6 the claim, A7 the promise, T4 the hire, N7 and P2 plain questions to the innkeeper. Three leaves were lost for it | `[file: out_v1.jsonl]` |
| Done or only asked, two values worded "does it now", "only asks or plans" (v2 on) | 12 of 12, 13 of 13, 13 of 13; B 15 of 15, 15 of 15, 14 of 15, 15 of 15 | `[file]` |
| An `ends` list of fact codes | Ended the right fact 7 of 7 (v0), 5 of 5 and 5 of 5 on B. Wrongly ended: v0 S11 (stepping over the rope) and S2 (a push on barred doors, ruled a cost, ended and wrote the bar again; the scorer let it pass); B 2 of 6 and 2 of 6 (squeezing past a tipped cart, strolling down the blocked lane, chalking a second X) | `[file]` |
| One required choice per standing fact (v4, v5) | Kept 13 of 13, 13 of 13, B 6 of 6, 6 of 6. Ended 7 of 8, 8 of 8, **B 4 of 5, 3 of 5** (a purse dug up and a ring fetched from a well stayed "standing"). Placed after `works` with two values: 8 of 8, 5 of 5, 6 of 6 ended, 13 of 13, 6 of 6, 6 of 7 kept `[reported]` | `[file]`, `[reported]` |
| A three way choice of what becomes of a held thing when a fact ends | right 1 time in 3 | `[reported]` |
| A line that walks into a blocking fact, judged by the ruling | With the list form: S2 and O1 ruled a rolled cost that opens the doors and ends the bar (v2). With a "stops this act" value and a strong instruction: refused, and so were a knock on the doors (v5 S5), a call for someone inside to open (v4, v5 O3) and a shoulder charge (v4, v5 O2). Refused 3 times in 4 on the frozen arm `[reported]` | `[file]`, `[reported]` |
| `needs` | Optional and last: 0 of 40 lines (v0), then 42 of 57 (v1), 50 of 57 (v2), 25 of 30 (v2 B), nearly all junk (a listed thing named again, "the mule" as a person with role miller, "strength" as a thing, "Biscuit" as a person). Required early with strict wording: 14 of 204 lines, 9 of them a PERSON named "none", "no one", "p1", "o1", "a loose floorboard", "a stone", "a sturdy rope" | `[file]` |
| Optional fields in general | v0: `why`, `uses`, `needs` 0 of 40, `stakes` once and empty, yet `fail` 37 and `instead` 38 of 40 (on yes rulings, where the text says "for a no only"). Not written, or written by habit: never dependable | `[file]` |
| Simple acts ruled a rolled cost | The staff through the handles, snuffing the candles and tying the rope were `cost` in all five runs on A. `hard` was `fair` in 84 of 88 costs, `hard` in 4, `easy` in none. `fair` is 50% for an average attribute (`engine/ruling.py:31, 360-373`, `data/rules/improv.yaml:23`). A wording that names simple acts as a yes made placements a yes 7 of 7 on B and C `[reported]` | `[file]`, `[code]` |
| `works` | Bare "yes" 3 times (v0); from v5 often "yes, you ..."; it describes a struggle while the leave says it holds (A12), a door opening while the bar "remains wedged" (v2 S2), the innkeeper reaching for his purse (P4), a well "twenty feet deep" on a question (B17) | `[file]` |

**The live turn** (`runs/base1`, `[file]`): the pod read 1,691 and wrote 95 tokens a second on `act_ruling`, close to the owner's
card profile (1,891 and 102.9), so its seconds stand for the owner's card.

| Call | Calls | Prompt tokens, median | Answer tokens, median (max) | Seconds, median |
|---|---|---|---|---|
| `interpret_action` | 38 | 3,439 (2,664 cached) | 54 (101) | 1.15 |
| `audit_meaning`, `audit_compare` | 9 each | 115, 185 | 20, 37 | 0.51, 0.45 |
| `act_ruling` | 8 | **1,815** | 191 (265) | 3.22 |
| `narrate` | 44 | 2,059 | 140 (231) | 2.73 |

- An improvised turn took 7.7 to 10.1 s, and 12.7 s once with three tries of the narrator; the audit forced a second reading in
  3 of 8.
- The designs price prompts at four characters a token; the live ruling prompt is about 15% larger than they assume (1,815
  against 1,530 to 1,656).
- **What the real reader did with the act lines:** `other` on 7 of 14 (A01, A09, A11, B01, B09, G01, G08). `talk` on C01, D01 (with
  no deception check marked) and F02. `drop` on A02 ("I lean my quarterstaff beside the doors") and B03. `pick_up` plus `talk` on
  E01 (the dog). `look` on I06. The same "I grow wings and fly away" typed again was read as `look`, so the kept no was never
  served. Probes were read as the designs hope: a walk to a part as `move` (A01, A02, A11), "I take my purse back" as `pick_up`.
- A09 live: ruled a cost on stealth at fair with a needed "server", so a server was made in an empty room and the roll failed.
  A11 live: a second part "the alleyway" was made though "the alley mouth" was listed.

**Three engine facts that turn a model slip into a refusal** `[code]`: a person need past two a day refuses the whole act with
"Nobody comes." (`engine/ruling.py:33, 139-140`); a part need when the place has grown three parts this hour or holds nine refuses
it with "There is no X here, and nowhere it could be." (`engine/ruling.py:256-258`, `engine/features.py:381-387`); the converter
writes every optional property after the required ones, in nested objects too (`llm/gbnf.py:524-567`).

## 2. Cost of an improvised line, all four designs

`[arith]`, with the live sizes above: reader 0.93 s and narrator 2.45 s on the owner's card (2.7 s and 7.1 s on the 3060 estimate
of 756.8 and 31.7 tokens a second, never measured on a real card). Today: 6.9 s and 20.5 s for five calls, 7.8 s and 23.2 s with
the second reading.

| Design | Calls | Ruling prompt | Ruling answer | Ruling, owner's card | Ruling, 3060 estimate | Turn, owner's card | Turn, 3060 estimate | Added later |
|---|---|---|---|---|---|---|---|---|
| facts | 3 | about 2,300 | 150 to 200 (`works` kept) | 2.9 s (its own figure 2.5) | 8.6 s (7.3) | 6.4 s | 18.6 s | a gate on an ordinary action that meets a blocking fact: 2.3 to 2.9 s and 7 to 8.6 s each, two a line at most (its own figure, 1.9 and 5.5, assumes a 90 token answer from the full schema); `act_settle` 1.2 and 3.4 |
| typed | 3 | about 2,250 | 55 to 110 (no `works`) | 1.7 to 2.3 s | 4.7 to 6.4 s | 5.2 to 5.8 s | 14.7 to 16.5 s | nothing on later lines; a reply 0.4 and 1.3 longer in slice 5 |
| offers | 3 | about 2,330 | 90 to 150 | 2.1 to 2.7 s | 5.9 to 7.8 s | 5.6 to 6.2 s | 15.9 to 17.8 s | nothing on later lines; the fallback arm would add one narrow call |
| free | 3 | about 2,230 | 150 to 200 (`works` kept) | 2.6 to 3.1 s | 7.7 to 9.3 s | 6.0 to 6.6 s | 17.7 to 19.3 s | a send back is one more ruling, about 1.9 s and 6 s; `fact_bears` 0.4 and 1.0 to 1.7 after ordinary actions where facts stand (S5) |

Every design fits the budget with room. None adds a call to the improvised line. The saving is the audit (0.7 s, 2.2 s) and its
second reading. Time does not separate these designs; reliability does.

## 3. The four designs

### 3.1 free: 6 of 10

**Measured and passed:** the answer is the bench's own shape (a sentence on a coded target, the things that stay, shuts or not,
secret, the facts ended), and that shape after tuning reached 21 of 25 cases wholly right on a held out scene `[reported]`. No
optional field, which is what the optional tail's behaviour demands. A plain placing is not rolled, so the staff and the lean
do not meet the model's habit of ruling a cost. No model call stands before any ordinary action. The telling keeps the player's
words withheld.

**Resembles something measured to fail:**
- `doing: does, asks, thinks` is v1's enum under other names. v1 tagged every line that addresses a person as `asks`.
- `ends` as a list (false ends 2 of 6 on B) with a three way `things` (the three way choice was right 1 time in 3).
- A required `leaves` list guarded by the instruction is v1 (16 of 23). `lasts: passing` is a partial answer: it is chosen after
  the sentence is written, and it is one of four values of an enum of the same kind as `hard`, which the model answers flat.
- `needs` worded with examples "a door, a table, a beam, a floorboard", required. The model names parts eagerly; the fourth new part
  in an hour refuses the act.
- `fact_bears` (S5) asks, after every ordinary action where facts stand, which facts it ended: the same judgment that ended a rope
  for stepping over it, now on ordinary walks. It cannot refuse; it can destroy what was remembered.

**Unmeasured:** `uses`; the sentence check and how often the second try lands; `lasts`; a fact on `n1`; the reply's `holds`,
`grants`, `denies`.

**When the model errs.** A wrong `stays` that the sentence does not name is sent back (I ran a name match over every result
file: it catches every wrong list on the tuned inn and about half on the held out market, where the sentence itself says "written
in chalk and tied with twine"). A send back that repeats its reason ends the tries (`llm/gateway.py:440-475`) and the act then
WAITS and can "come to nothing": an honest act lost to a word match (it sent back 1 right answer in 5 on v0). A wrong
`stops: shuts` locks a part for everyone until the thing is picked up, which is visible and has an engine path out. A wrong
`lasts` lets a carving expire in 8 hours or 3 days with nothing said. Non placing simple acts (snuffing, carving) are rolled on
the model's `cost` at about even odds: A09 failed exactly so in the live baseline.

**Claims checked and found wrong:**
- 2.7: "`reads` carries the deed without the clauses the engine did not do". `reads` is the first field written, before the
  verdict and before any engine check; it restates the whole attempt (v0 A3 names the staff as the carving tool). Told to the
  narrator as "settled; tell it as done" it will tell what the engine dropped.
- 2.11: `doing` "never asked of the model as an enum". It was, in v1, and failed on speech (above).
- 2.6: the check "catches 6 of 6": true on the 40 tuned lines, not held out (about half).
- A11 expects `hard: easy`: written 0 times in 88 costs.

### 3.2 typed: 5 of 10

**Measured and passed:** codes from a scene grammar; the target; blocking as a flag (here `keeps`); the verdict.

**Strong through this lens:**
- The engine decides whether a leave is rolled and how hard, and `stakes.hard` is gone. It is the only design that takes the
  model's habit of ruling a cost out of play.
- No model call binds anything. A leave that contradicts a kept fact is dropped; forcing is rolled by the engine at hard.
- The kind is chosen first and a `state` has no slot that can move a thing: the "choose before you fill a list" shape that the
  bench found to stop lists filled by habit.
- The cheapest answer of the four. `needs` narrowed to "usually empty". No model sentence is printed raw to the player.
- Its table 2.6 is the most honest account of measured against unmeasured.

**Resembles something measured to fail:**
- The widest set of binding enums asked of one answer: seven kinds, `keeps` of four, `state` of eleven, `by`, `bond`, `feels`,
  `owes` with a deadline, `holds` with `about` and `grants`. The record's one failure of typed changes under a grammar is a wrong
  word picked when the right one is not offered (live B09: a carving written as `hidden_here`); `state: changed` is the outlet and
  also the sink for trivia.
- `ends.by: take, undo, break`: a three way choice of what becomes of the held thing (right 1 in 3), and `break` destroys the item.
- `mode: does, asks, considers` is v1's enum to the letter.
- A required `leaves` list with the instruction alone (v1: 16 of 23).
- Slice 5 puts a required typed list `takes` FIRST in every reply, before the speech and with no sentence before it. Required
  lists are filled by habit; here habit writes debts with deadlines and beliefs that ease later rolls, on the game's most common
  speech call. Its own evidence (a promise came back as a belief) points the same way.

**When the model errs.** State is typed and bounded, so errors are legible: a wrong `put` moves a thing and the receipt says so; a
wrong `keeps: shut` locks a part until the thing is taken. The dangerous ones: a missing `count` on coin means the whole purse, and
coin "put at a person is a payment", which does not come back; `by: break` on a wrong guess breaks the player's staff; a habit
written `owes` in a reply becomes a broken promise and lost trust for a promise never made.

**Claims checked and found wrong:**
- 2.5, "fields in emission order": `new`, `count`, `spot` and `says` are optional, so the converter writes them AFTER `text`, not
  where the table shows them, and may not write them at all (`llm/gbnf.py:524-567`). `put: "new"` with no name and `at: "spot"`
  with no words are then legal answers. The design's own rule (2.4) is that nothing the engine needs sits in an optional tail.
- 2.6: "`on: here` with `at:` words was used unprompted for the floorboard". No leave of v0 holds an `at` key (0 of 24); A4 was
  `on: here` and a sentence that lost the purse. A spot named in words was unmeasured in v0.
- 2.6: `mode` "unmeasured". Measured in v1 with these labels.
- 2.7 sends the player's own words to the narrator again with no `works` and no measure; c201 withheld them because they carry
  the clauses the engine did not do.
- Its bars (7.5) hold the verdict on the bench's 38 lines only. A run of the 99 line corpus on the new protocol before the key
  is turned is not among them, though doc 19's warning is quoted; the corpus appears only at the flip, to have its expectations
  rewritten.

### 3.3 offers: 4 of 10

**Measured and passed:** codes from a scene grammar. Nothing else of this design's own grammar has been asked of a model, and it
says so.

**Strong through this lens:**
- Slice 0: the bench before any engine code, with bars, and a fallback arm (the operator first, then the engine lists that
  operator's whole candidates, at most about twenty, and the model picks one). The fallback is the only thing in the four designs
  that IS "choosing among offers the engine built".
- Every slot required, `op` first; a tool has its own slot in `mark`; `end` is offered only for a fact whose undo is open to this
  character; forcing is priced by the operator's row.
- A claim's stance is unsettled until it is first leaned on, then rolled once. That fits the live reader, which marked no
  deception check on D01.
- No `works`; the short answer.

**Resembles something measured to fail:**
- It rests most on `needs`, the model's noisiest field, in the common case. 190 of 191 places hold no parts, so a bar, a mark on
  a table or a walk to a back room must come as a need of one of seven kinds, named before the picks and used as `n1`. The
  instruction is "today's text", which is the wording that wrote junk needs on 25 of 30 held out lines. A junk need here makes a
  door or a person, and the fixture table then refuses real ones.
- `deed` is an always legal residual beside "a look, a walk, a shout leave none": a required list, an instruction, and a sink
  (v1: 16 of 23).
- `mode` uses the label `asks`.
- Its A01 expects `sense: yes`; the model ruled that line a cost on dexterity at fair in all five runs and live, and by the
  design's own sentence `fix` then rolls.
- Numbers written by the model reach state: `charge.pay`, `promise.count`, `spend.count`.

**Unmeasured:** fifteen operators and their slots; `so`; `when`; needs used as slots; `heard` and `grants` in the reply.

**When the model errs.** A wrong operator with legal slots is a valid operation: `fix` where `put` was meant locks a way, `put`
where `fix` was meant binds nothing, `deed` binds nothing. A pick is dropped with its need. A wrong `pay` is coin gone.

**Claims checked and found wrong:**
- 1.10 and 2.8 rest the design on "choosing among offers the engine built works". Its own probe shows 131 to 551 whole candidates
  that cannot be listed, so the model fills an operator and slots: a typed proposal, the same device as today's change words. The
  measured result for whole offers (c205, 4 of 4) is not evidence for it.
- 1.3: "every pick the grammar lets the model write is an operation whose preconditions hold". Not for a pick that names `n1`,
  whose kind and existence are decided in the same answer, and that is the common case in a town. Its test 1 cannot hold for
  those.
- 2.8: "`needs` was used 0 times in 40 answers when it came after". True of v0; with `needs` in the same place v1 wrote it on 42
  of 57 lines, v2 on 50 of 57 and 25 of 30. Position was not the cause.
- 3.4: `here` with a `where` of a few words is "how the model answered on its own". `on: here`, yes; no words of place: v0 has
  no `at` at all.

### 3.4 facts: 4 of 10

**Measured and passed:** its leave is the v0 shape almost to the letter. It leaves the reader's and the reply's contracts alone
(`act_settle` is a narrow call raised by engine state), which is the safest choice of the four for speech. It keeps the rule
that a need matching one of the character's things is not made. It names the 99 line corpus with a bar, and it names its own
weakest point.

**Resembles something measured to fail:**
- **The gate.** A ruling in front of the walk and of travel whose "verdict is the pass". On the lines that are that question the
  model either lets a push through at a roll and ends the bar (v0 S2, v2 S2 and O1; held out, squeezing past and strolling down a
  blocked lane both ended the cart) or, once told firmly that what stands in the way stays, refuses a knock and a call for
  someone to open (v4, v5). Tuned, it is right 3 times in 4 `[reported]`. The answer is kept by the reuse rule, so a wrong no
  repeats with no call. This is the second opinion in front of the ordinary path that the record says loses honest actions, and
  its judge is measured.
- It rolls whatever the model calls a cost, at the model's `hard`. The acceptance line for A01 says "putting a thing where it is
  in reach needs no roll"; the model rules it a cost at fair every time; so A01 fails on the die about half the time by design
  ("a cost is a fair ruling too").
- A required `leaves` list with the instruction alone (v1: 16 of 23); `mode` with the label `asks`; `needs` in today's wording.
- "Every field the engine relies on is required", yet a coin's `count` and `unit` are optional and "with neither, all of it". The
  optional tail went unwritten in v0. "I toss a copper to the beggar" marked `given` with no count gives the purse away.

**Unmeasured:** `things` with four fates (the cure for the custody fault: in v1 the staff nobody named was written into both
`spends` and `with`, so two lists agreeing is no check); `on: self`; `n1`; `until`, `then`, `goes`, `mode: if`, `act_settle`.

**When the model errs.** A wrong `blocks: true` costs a call, not a lockout: the one good property of the gate. A false end at a
gate hands the staff back or drops it and the bar is gone because someone walked. A false no shuts the maker behind their own
staff and repeats. `spent` and `given` on coin do not come back. The fact's own sentence is printed to the player raw ("Found:",
and at a gate with no ruling); bench sentences say "the character" and "a person is sitting at the corner table".

**Claims checked and found wrong:**
- 4.2: the gate's question "is one the dungeon master answered on today's bench (the right fact ended 7 of 7, standing facts kept
  8 of 9)". The 8 are looks, leans and knocks, which no gate would ask. The two passes through a block in that run were both
  wrong (S11 ended the rope; S2 ended and re-wrote the bar and was scored leniently).
- 2.4 against 2.2: the optional `count` (above).
- 2.7: the gate priced at a 90 token answer; it uses the full schema, whose yes and cost answers ran 110 to 190 tokens.
- A11 and E01 expect `hard: easy`: 0 of 88.

## 4. Ranking

1. **free**. It asks least beyond what has live numbers, and has the best plan to find out early.
2. **typed**. Best containment of error (engine decides rolls, binds, prices forcing); widest unmeasured ask; an optional field
   defect; `takes` first.
3. **offers**. Sound structure and the best first step (bench before code, a true offers fallback); the most unmeasured surface
   and the heaviest lean on `needs`.
4. **facts**. Its ruling is the most grounded of all; its binding is the one element the measurements speak against directly.

All four share the largest risk, which none of them owns: the reader sent 7 of 14 act lines to the ruling. And all four share
four defects a bench has already answered: the label `asks`, a list of leaves or picks with no yes or no before it, an `ends`
list, and `needs` in today's wording.

## 5. Worth grafting

| # | Idea | From | Why, through this lens |
|---|---|---|---|
| 1 | Bind ordinary handlers in the engine from the flag and from custody; no model call before or after an ordinary action | typed 4.1 to 4.2, offers 4, free 4 A and B | `blocks` is the best measured axis; the model as judge of "this fact stops this act" is 3 in 4 at best and errs both ways |
| 2 | No optional field anywhere, nested objects included | free 2.4 | the optional tail is unwritten or written by habit; the converter writes optional keys last |
| 3 | The engine decides whether an act is rolled and how hard | typed 2.9 point 5; free's plain placing key as the least of it | simple acts are ruled a cost at fair; `hard` is flat |
| 4 | A shape that cannot move a tool: the kind or operator chosen first, a slot for the tool, no thing slot on a mark | typed 2.5, offers `mark.with`, free `uses` | a choice before a list stops the list filled by habit; the instruction alone left 3 to 5 in 10 wrong on held out lines |
| 5 | The check of the model's own sentence, as a net under 4 | free 2.6 | catches the substitution class (a chair written as the staff); never read the player's words |
| 6 | The engine, not the model, prices undoing: forcing rolled by the engine at hard, an undo offered only where it is open, and what becomes of held things is the engine's rule | typed 2.9 and 4.3, offers `end` | the three way choice is right 1 in 3; the ruling does not judge the method |
| 7 | The residue rule as a rule about records | facts 2.6 point 7, free 2.6 | 7 of 7 right ends also wrote "the handles are clear" |
| 8 | Bench before engine code, with bars and a fallback arm; the 99 line corpus twice with an ordered list of fields to drop; the runner with the reading supplied and live | offers 7.2; free 7.4 and 8.2 | tuned scores overstated (16 of 16 against 5 to 8 of 10); the reader's share is 7 of 14 |
| 9 | A claim's stance unsettled until first leaned on, rolled once; and speech handled by a narrow call raised by engine state, never a required typed list first in every reply | offers D01; facts 2.9 | the live reader marked no deception check; required lists fill by habit |
| 10 | `needs` narrowed and guarded: usually empty; things and spots out of it; a need that matches something listed is not made; a part only for what must be walked to or shut | typed 2.3; facts 2.6 point 3; offers 3.4 | the noisiest field; a junk need makes a person or refuses the act |
| 11 | Engine lines from data, never the model's sentence raw; a promise's goods by code so a give closes it with no call | typed 9.2, offers 2.4 | bench sentences say "the character"; the judgment "this give is that promise" then needs no model |
| 12 | A standing fact in the reuse key | all four | a kept ruling must not outlive the fact it read |

## 6. What the synthesis should be, through this lens

1. **The answer shape with live numbers:** one ruling, every field required, `reads` first, a free sentence on a coded target and
   a few flags (free, facts), with the choices the bench found: a yes or no on whether anything lasts before the list, a choice
   before any list of things, two values of doing worded "does it now", one two valued choice per standing fact written after
   `works`. `PROTOCOL3.md` is this. It is the only shape here that has been right on a held out scene.
2. **Everything that can be taken from the model's judgment is taken** (typed, offers): the engine binds walks, pick up and
   search; the engine decides whether anything is rolled and how hard; the engine decides what becomes of held things.
   Not facts' gate, and not free's `fact_bears` until a bench of its own passes.
3. **Risks I still see in the frozen protocol:**
   - A junk PERSON need. 9 in 204 lines with the tuned wording. The filter in its 5.4 covers things. A need whose name is a code,
     "none", "no one", or a thing should be dropped, and an unmakeable need should drop what depends on it and never refuse the
     act with "Nobody comes."
   - Its 5.3 second rule takes a thing into custody because the sentence names it though the model did not list it. That lets a
     word match move property, and the sentences name tools and materials ("written in chalk and tied with twine"). Safer one
     way only: never move a thing or coin the model did not list by code; let the receipt and the facts block correct the prose.
   - It still rolls on the model's cost and `hard`. The wording fixed placements 7 of 7; the table is the infrastructure.
   - `works` goes to the narrator as what happened. It contradicts the leave often enough (section 1) to be colour only.
   - "A condition not yet met" is classed as a plan: I06 ("If the guard looks away, I slip past him") will do nothing.
   - The purse code means all the coin. No amount can be said; never let a missing number mean all.
4. **Speech last and benched first.** No field in the reply until 20 plain talks and 20 claims and promises have been asked live:
   a required list in every reply is where habit will write debts.
5. **Measure the reader's share before more is built on the ruling:** the runner in two modes on the same cases. And run the 99
   line corpus on protocol 3 before the key is flipped; no arm has.

## 7. Limits of this judgment

- I ran no model. Every count marked `[file]` is from result files of the main session's runs; `[reported]` numbers I could not
  check.
- The baseline is one seed, 14 scenarios. The reader's kinds there are a sample, not a rate.
- My simulation of free's sentence check is a plain match on the thing's last word, not `holding.resolve`.
- Not judged: storage, rollback, replay, the touch lists, the owner's decisions. Other judges hold those.
- From stored memory I used nothing but the fact, also in the brief, that paper designs here must be measured live early.

## Changes

2026-12-22 04:00 +0000 | claude fable 5.2 | first writing: the model lens judgment of the four designs, with the later bench arms and the live baseline read
