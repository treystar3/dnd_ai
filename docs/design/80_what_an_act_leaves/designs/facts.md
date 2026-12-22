# Design "facts": an open vocabulary of lasting facts

One of four independent designs for honoring and remembering any unanticipated player action. Mandate: what an act leaves is a short
plain sentence written by the ruling that stood, attached to what it is true of; the engine understands a small closed set of
interfaces a fact may carry, never the sentence. Written 2026-12-22 against HEAD `51223b4`. Read-only in the repository.

**How claims are marked.** `[code]` read by me at the file and line given, on this checkout. `[bench]` counted by me from today's live
run, `docs/design/80_what_an_act_leaves/bench/results/out_v0.jsonl` (40 lines, the real model through the game's gateway and grammar; one
run, one scene, so every count is small). `[survey]` taken from a survey report of this session and not re-derived. `[run]` a read-only
snippet I ran (`design/work/shape_v1_check.py`). `[unmeasured]` nobody has measured it; I say so instead of guessing.

**Words.** A STANDING FACT (a fact) is one record of the registry. Its ANCHOR is what it is true of. Codes in a request: `p` a person,
`f` a part, `o` a loose thing, `r` a road (today's, `engine/targets.py:66-123`), `h` a thing the character has, `k` a standing fact,
`n1` and `n2` the first and second thing the same ruling asks the world to make.

---

## 1. The idea, in ten lines

1. One call already judges an unanticipated act well: the dungeon master's ruling (`act_ruling`). Its verdict was right on 38 of 38
   bench lines today and on 95 to 97 of 99 corpus lines `[bench][survey]`. What fails is what happens after the verdict: the ruling may
   only pick from 30 change words, and a sensible act that fits none ends as a parser line `[code: engine/act.py:1167-1168]`.
2. So the ruling stops picking changes for things and places. It writes what the act LEAVES: one plain sentence for each lasting
   fact, attached to the part, thing, person, place, road or character it is true of.
3. The engine never reads the sentence. It reads six interfaces a fact may carry, each one a thing the engine can already do to any
   record whatever it says: where it stands (anchor), which of the character's own things it holds (custody, exact to the lot),
   whether it blocks use of its anchor (the gate), who knows of it (by character id and by person), a name it gives, and how it ends
   by itself (the engine's table: age, a time, an event the engine can see).
4. Facts in scope for a viewer are placed in every later request just before the typed line: the reader's, the ruling's, the
   narrator's, a speaker's. The model is the only reader of the sentence, and it is handed it every time it matters.
5. A fact ends three ways: a later ruling that stood chooses its code; someone takes away the thing it holds; the engine's table.
6. An ordinary handler is bound at its own choke point. Where it has resolved the record it is about to use, the engine looks for a
   blocking fact on that exact record. None: the handler runs as today, with no model call. One: the dungeon master is asked first,
   with the fact in view, and the verdict is the pass.
7. It covers the class and not a list because nothing in the engine enumerates kinds of effect. A new kind of player idea needs a new
   sentence, never a new type, word or row. The interfaces are a list of what the ENGINE can do with a fact; that list grows only
   when a new engine mechanism wants to read facts, never when players invent.
8. What a sentence says beyond its interfaces is still honored in words that have readers: told now, shown to every later call,
   and judged again at the gate. That is the floor. Today's floor is "Your action could not be settled."
9. Only a ruling that stood writes a fact. The reader's free text writes nothing (its `mark` goes).
10. The weak point, said first: what a fact MEANS for a later action is judged again by the same 12B model each time. The store is
    exact; the judge is not. Sections 5 and 8 say where that bites.

---

## 2. The model interface

### 2.1 Every model call of a typed unanticipated line, in order

| # | Call | Today | In this design |
|---|---|---|---|
| 1 | `interpret_action` | always | unchanged contract and instructions. Its request gains one block, STANDING HERE, just before `PLAYER TYPED` (`scenes/world_prompts.py:118-120`), only when a fact is in scope (slice 3) |
| 2 | `audit_meaning`, `audit_compare`, and a second reading when the compare says no | on every plan holding an `other` step `[code: engine/intent_audit.py:247-248]` | not asked for the flag `other_intent`. The ruling's first field does that work. The other flags keep the audit |
| 3 | `act_ruling` | one call, 30 change words | one call, changed: section 2.2 |
| 4 | `narrate` | told a state word, never the deed | told the deed, what it comes to, what now stands, what ended. Its request gains STANDING HERE just before `GAME EVENT` (`scenes/world_prompts.py:234`) |

Three required calls where there are five today (six when the audit rereads) `[survey: model.md 1.2]`.

Two more calls exist only on later lines, and only when engine state says so:

| Call | When | What |
|---|---|---|
| `act_ruling` as a GATE | an ordinary handler has resolved a record that carries a blocking fact (section 4) | the same task, request and schema, with one more block. Its verdict is the pass |
| `act_settle` (new, slice 5) | after a talk in which the engine rolled a social check or the reply came back with `they_promised` filled; after a give to a person who holds a timed fact from the giver | a small call that can only leave or end facts on that one person. It cannot undo what the handler did |

### 2.2 `act_ruling`, protocol 3: the instructions

`act.RULING_PROTOCOL` becomes 3 for this shape (`engine/act.py:25`; a recording keeps the protocol it saw,
`engine/recording.py:245-246`, `tools/rerun.py:57-70`). The whole text, replacing `SYSTEM` (`engine/act.py:28-59`). Lines that
are new or changed against today are marked `+`.

```
  You are the dungeon master of a fantasy role-playing game. A player has said what their character tries. You rule on it the way
  a good dungeon master does at the table: if it makes sense here, for this character, in this world, the world makes room for it;
  if not, it does not happen.
+ Then you say what it leaves true if it works. What already stands in the scene (STANDING) is real: rule consistently with it.

+ Answer in this order:
+   reads:    one short sentence beginning "They": what the character is doing, to what, and with what. Write this first.
+   mode:     "does" when the character does it now. "asks" when the player only asks whether something could be done, or the
+             character only thinks of it or plans it: nothing happens yet, and you answer the question.
    sense:    "yes"  it makes sense and they can simply do it with what they have.
              "cost" it makes sense, but it takes effort or skill, or carries a risk: chance decides it.
              "no"   it does not make sense in this world or for this character.
    requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. Most need none.
+   stakes:   for a cost: check, one of CHECKS or an attribute; hard: easy, fair, hard, or beyond (past anything they could do).
+   fail:     for a cost: what a failure costs, one of FAIL.
    works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen. Only what someone with what
              they have could bring about here: a claim is heard, not granted; a speech is made, not obeyed.
+   things:   each of YOUR THINGS the act handles, by its code, and what becomes of it: "kept" (a tool used and still theirs: the
+             knife that carves, the lantern held up), "left" (it stays behind as part of what the act leaves: the staff in the
+             handles, the purse under the board), "spent" (used up: bread fed to a dog, oil poured out), "given" (handed to
+             someone). For coin, count and unit say how much; with neither, all of it. Things the act does not touch are not listed.
    needs:    what the world must hold for it that is NOT in TARGETS: a part of the place (kind "feature"), a person (kind
              "person", with a role from ROLES when one fits), a thing of the place (kind "thing"), or a way (kind "way"). Only
              what it cannot happen without; at most two; never treasure, magic items or creatures to fight. Each: name, what,
+             where. A thing of theirs is named in things, never here.
+   changes:  (only when CHANGES is shown) how a person here now feels toward the character, or a change to a situation's part, by
+             its code, named from CHANGES. What a person believes or was promised is a fact you leave on them, not a change.
+   ends:     the codes from STANDING (k1, k2) that this act, if it works, undoes, removes or takes away. Only what the act itself
+             undoes: looking at a thing, leaning on it, stepping over it or going round it ends nothing.
+   leaves:   what the act, if it works, leaves lastingly true, so that someone who came by tomorrow would find it so. Each one:
+               on     the code of the part, thing or person it is true of; n1 or n2 for the first or second of needs; "here" for
+                      the place itself; "self" for what goes with the character (a dog that follows them, a disguise they wear).
+               what   one plain sentence, third person, of how things now stand, saying what is where (A quarterstaff is jammed
+                      through both door handles, holding the doors shut.). Never the attempt, never a passing feeling.
+               holds  the codes of the things that stay there as part of it: only things marked "left" above, or loose things
+                      from TARGETS.
+               blocks true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
+               secret true only when it was done so that others would not know of it.
+               called a name the act gives, if it gives one; else empty.
+             Most acts leave nothing that lasts: a look, a walk, a jump, a shout, a question, a mark too slight to notice. Leave
+             the list empty then. When the act only undoes something in STANDING, write that in ends and leave nothing. What is
+             in STANDING already stands: never write it again. At most two.
    answer:   for a no: what happens instead, in the world, second person, as it would be seen.
+             For asks: the answer to their question, from what is true here, second person.
    instead:  for a no only: one or two things they could try that would make sense.
  Respond only with JSON matching the schema.
```

Gone from today's text: `uses` (replaced by `things`), the KIT sentence of `needs` (a carried good is a thing of theirs by its code;
the rule that a kit good is never conjured, f706, stays in the engine), the `changes` paragraph for parts and things, `why` as an
asked field (it stays optional and is only logged).

### 2.3 The request: blocks added, and where

Built by `act.request` (`engine/act.py:73-97`). In order; `+` new, `~` changed, `-` gone:

```
  PLACE: ...                                           (as today)
  TARGETS (what the act can name, by code): ...        (as today: p, c, f, o, r, s)
~ THE CHARACTER: Corin Vale, level 3 ranger; abilities ...       (the name is new: "my initials" needs it. Gear and pack words go:
                                                                  the next block says them)
+ YOUR THINGS (what the character has, by code):
+   h1 quarterstaff (worn: main hand)
+   h2 rope (in the pack, 1)
+   h3 knife (in hand)
+   h4 your purse (40 silver)
  WHAT THEY CAN DO BEYOND THE ORDINARY, CAPABILITIES, CHECKS, FAIL, ROLES     (as today)
~ CHANGES: ...                    (only when a person or a situation's part is among TARGETS, and only the words that land on those)
- BECOMES (a part's state): ...
  THE LAST PASSAGE: ...           (as today, with the line's earlier steps not done, f839)
+ STANDING (what earlier acts left here; real, and still so):
+   k1 (on f2 the double doors) A quarterstaff is jammed through both door handles, holding the doors shut. [holds: a quarterstaff;
+      blocks; yours]
+   (nothing)                     when none is in scope
+ THE GAME IS ABOUT TO: walk the character to the double doors. IN THE WAY: k1.          (a gate only, section 4)
  THE PLAYER TRIES: <the reader's summary>
  THEIR WORDS: "<the typed line>"
```

STANDING sits immediately before the two lines of the player's words. That is the placement measured to cut contradicting replies
from 29% to 17% and from 43% to 11% (two sets of eight requests, `[survey: model.md 4.8]`), and the placement of today's bench.
YOUR THINGS is read through `holding.reach(ws, actor_id, ("hand", "worn", "pack"))` (`engine/holding.py:156-180`), which exists and
no handler calls yet, plus one row for the purse. Every worn thing and thing in hand is listed, and the first 12 lots of the pack,
today's number (`engine/act.py:78`). The unmerged branch `origin/claude/elegant-dirac-342b9d` (f894) built the same rows as `h1..hN`
behind a key and tested them with 134 checks; if the owner turns it on first, this design uses its `held_rows` as they are. The
bench used the letter `i`; the letter is not a measured choice.

A fact's flags in a STANDING line are engine words: `holds: <names>`; `blocks`; `secret, known to you` or `they do not know of
it`; `yours` or `left by <how the character knows the maker>`; for a person's fact `believed` or `doubted` (slice 5).

### 2.4 The answer schema, field by field, in emission order

The grammar is built per scene by `act.shape` (`engine/act.py:166-258`) as today, so only codes that exist can be written. Under a
grammar this model writes required fields first, in schema order (`llm/gbnf.py:524-567`), and today's bench showed what that means for
optional ones: the optional tail `why`, `uses`, `stakes` was written in 0 of 40 answers `[bench]`. So every field the engine relies on
is REQUIRED in its variant, in the order it should be decided. Four variants (`anyOf`); they share `reads` and part at `mode` and
`sense`. The schema converts with the game's own converter: 21,643 grammar characters and 202 rules for an inn with three people, two
parts, one loose thing, five roads, six things held, two standing facts and the list of changes for the three people (15,131 and
148 without that list) `[run]`. What the server costs to compile a grammar of this size was never measured
`[survey: model.md 14.2]`.

| # | Field | Type, enum, bounds | In variants | Chosen or written |
|---|---|---|---|---|
| 1 | `reads` | string, 12 to 160 characters | all | written freely |
| 2 | `mode` | `"does"`, `"asks"` (slice 3 adds `"if"`) | all | chosen |
| 3 | `sense` | `"yes"`, `"cost"`, `"no"` (one value a variant) | yes, cost, no | chosen |
| 4 | `requires` | array, at most 2, each a name of CAPABILITIES (12 today) | yes, cost, no | chosen |
| 5 | `stakes` | object, both required: `check` one of 8 checks and 6 attributes; `hard` one of easy, fair, hard, beyond | cost | chosen |
| 6 | `fail` | one of FAIL (6, `data/rules/act.yaml:76-82`) | cost | chosen |
| 7 | `works` | string, 20 to 300 | yes, cost | written |
| 8 | `things` | array, at most 3, of `{thing: an h code, after: "kept" \| "left" \| "spent" \| "given", count: integer 1 to 9999 (optional), unit: "" \| "copper" \| "silver" \| "gold" (optional)}` | yes, cost | chosen (count is copied from the line) |
| 9 | `needs` | array, at most 2, of `{kind: feature \| person \| thing \| way, name: 2 to 40, what: 8 to 160, where: 0 to 80, role: one of ROLES or ""}` | yes, cost | kind and role chosen; name, what, where written |
| 10 | `changes` | array of today's `ActChange` variants, only for targets of kind person or a situation's part; present only when such a target exists | yes, cost | chosen |
| 11 | `ends` | array of k codes, at most as many as stand in scope (8) | yes, cost | chosen |
| 12 | `leaves` | array, at most 2, of the object below | yes, cost | see below |
| 13 | `answer` | string, 20 to 600 (asks: 20 to 300) | no, asks | written |
| 14 | `instead` | array, at most 2, strings of 4 to 120 | no | written |
| | `why` | string, at most 200, optional, last | yes, cost, no | written, logged only |

One entry of `leaves`, all six required, in this order:

| Field | Type | Chosen or written |
|---|---|---|
| `on` | one of: the codes of parts, loose things and people in TARGETS; `n1`, `n2`; `here`; `self` | chosen |
| `what` | string, 20 to 160 | written freely. The engine removes dashes (`hygiene.undash`) and reads nothing else |
| `holds` | array, at most 3, of h codes and o codes | chosen |
| `blocks` | boolean | chosen |
| `secret` | boolean | chosen |
| `called` | string, 0 to 30 | written |

Slice 5 adds two fields to a leave, after `called`: `until`, one of engine-built options (`""`, `tonight`, `tomorrow`, `three
days`, `a week`, `a month`, and `when e1 leaves`, `when e1 arrives` for each person the character knows of elsewhere, `when someone
passes` for a part); and `then`, a sentence of 0 to 120 told when that comes. Slice 3 adds `goes` after `needs`: one of the part
codes, `n1`, `n2` or `""`, where the character stands afterwards.

### 2.5 Why each choice, by its measurement

| Choice | Evidence | Measured? |
|---|---|---|
| `reads` first | "A free-text field placed first is the only thinking available inside one call" (brief 3). With it first the verdict was 38 of 38; the shipped request on the same lines 22 of 24 `[bench]` | yes, once, 40 lines |
| `mode` | "Could I bar the doors with my staff?" was ruled as done and left the staff in the frame; "I think about barring the doors" was right `[bench: N5, N4]` | the fault yes; the field no |
| a variant each for yes, cost, no, with `stakes` required for a cost | `stakes` was written in 0 of 40 answers when optional, so a cost had no check `[bench]`. In the shipped shape the model does name checks: seven false refusals went away once a check named in `requires` was taken as the check (42, then 47 of 50) `[survey: act.md 7.1]` | the fault yes; the fix no |
| `works` at least 20 characters | written as the bare word "yes" 3 times `[bench: A4, S11, S14]` | the fault yes |
| `things` with a fate chosen for each | in 5 of 8 cases a thing of the character's was listed as left behind when it should not have been: a tool used and kept twice (the knife "in the door"), bread that was eaten once, and twice a thing the line never named (the staff for a chair, the lantern for a fire iron) `[bench: A3, A11, A8, A12, S14]`. Custody is the one place a wrong choice moves a player's property | the fault yes; the fix no |
| `on`, `what`, `holds`, `blocks` | right target 12 of 12; content kept 3 of 3; the character's thing left there 5 of 5; blocks right 9 of 9, slide against lean told apart `[bench]` | yes |
| `ends` by code | ended the right fact 7 of 7; left facts standing 8 of 9 ("I step carefully over the rope" ended the rope) `[bench]` | yes |
| the residue rule (2.6, check 7) | every one of the 7 rulings that rightly ended a fact also left a new sentence on the same target saying it was now gone ("The door handles are clear of the staff.") `[bench: S1, S6, S8, S10, S12, S13, S15]` | the fault yes; my count |
| at most two leaves | no answer wrote more than one `[bench]` | yes |
| `secret` | the purse under the board was marked secret; one undo was wrongly marked secret `[bench: A4, S8]` | thinly |
| `changes` kept for people's feelings and a situation's parts | 21 of 21 on sense with 1 or 2 wrong changes on the acts corpus `[survey]`; trust and mood have real writers and no content | yes, in today's shape; not beside `leaves` |
| `until`, `then`, `goes`, `mode: if`, `act_settle` | none | no |

One known cost of adding fields: doc 19 measured that a field added to the ruling moved the verdict on 14 to 16 of 99 lines
`[survey: act.md 8]`. The bench's 38 of 38 says this extension did not, on 40 lines. The 99-line corpus must be run on protocol 3
before the key is flipped (section 7).

### 2.6 What the engine checks in an answer (reads only, before any write)

1. Today's checks stand: a no stands; `beyond` is a no; a capability lacked is a no in that capability's words; needs the world
   cannot hold (`act.validate`, `engine/act.py:467-497`; `ruling.verdict`, `engine/ruling.py:235-262`).
2. `mode: asks`: nothing is rolled, made, moved, left or ended. The answer is told, one minute passes, the ruling is kept.
3. `things`: each code is in this request's list: worn things, things in hand, pack lots and the purse. Key items are not
   listed ("can't be sold or dropped", `core/models.py:214-223`), so no act moves one. In slices 1 and 2 the engine carries out
   `kept` and `left` for a thing, and `left`, `spent` and `given` for coin (each a reason of the one purse). A pack thing marked
   `spent` or `given` stays in the pack, and the narrator is told it did, so prose and state agree; slice 3 gives a used-up thing
   a row kind of its own (six stand-in lines for the owner, `engine/failures.py:293-301`) and hands a given thing to the give
   handler's writer.
   A need of kind `thing` that is, by the game's own test of two names (`objects.same_thing`, `engine/objects.py:58`), one of YOUR
   THINGS is not made: today a ruling that needed "a leather purse (from your belt)" made a second purse on the floor while the
   coins stayed put `[survey: act.md 2.3]`.
4. `holds`: an h code not marked `left` in `things` is dropped from `holds`; the fate chosen first and alone wins. An o code must be
   a thing within reach (`objects.within_reach`), which TARGETS already guarantees.
5. A leave is all or nothing: if any thing it holds cannot move, the leave does not stand ("a failed placing leaves nothing
   barred", the owner, 2026-12-03 `[survey: things.md 11]`).
6. `on`: `n1` or `n2` resolves to what that need made in this operation; a need that was not made drops the leave.
7. Residue: a ruling that ends a fact and leaves, on the same anchor, a new fact that holds nothing and blocks nothing keeps only
   the end. This is a rule about records, not about words.
8. Caps (section 3.3). A leave past a cap ends the oldest plain fact there, or is refused in a line of data when none can go.
9. A failed roll leaves and ends nothing. A partial success leaves the facts and loses their secrecy: it was seen.
10. `fail: object_breaks` breaks a loose thing a leave is on or holds, by today's writer (`act.fail`, `engine/act.py:1305-1324`).
    A thing of the pack cannot break (an `Item` has no condition), so with no loose thing the failure costs what `time_lost` costs.
    The unmerged f894 chose the same fallback. A strong success counts as enabled when the ruling names a part or a tagged loose
    thing in `things`, `holds` or a leave's `on`, where today it reads `uses` (`engine/act.py:496`).
11. The reuse rule, the wait for a ruling, the kit goods and the cap on new people are as today.

### 2.7 Cost

Sizes: today's request for a small inn is 2,881 characters and its instructions 3,406, about 1,570 tokens, with a median answer of
182 to 188 tokens `[survey: act.md 1.2, 7.4]`. The bench's v0 request was 2,516 to 2,760 characters and its instructions 4,812, about
1,850 tokens, with a median answer of about 119 tokens and a longest of about 172 (answer characters over 3.6) `[bench]`. Protocol 3
adds `mode`, `requires`, `things` and, for a cost, `stakes` and `fail`: my estimate is 1,950 prompt tokens and a median answer of 150,
longest 230 `[unmeasured]`.

| Call | Prompt tokens | Answer tokens | Owner's card (1,891 read, 102.9 written a second) | 3060 estimate (756.8 and 31.7) | Measured |
|---|---|---|---|---|---|
| `act_ruling` today | 1,570 | 187 | 2.7 s | 8.0 s | 2.8 s median on a 4090 `[survey]` |
| `act_ruling` v0 (bench) | 1,850 | 119 | 2.1 s | 6.2 s | 2.0 s median, 2.85 s longest, on a 4090 `[bench]` |
| `act_ruling` protocol 3 | 1,950 | 150 (230) | 2.5 s (3.3 s) | 7.3 s (9.8 s) | no |
| a gate (the same call, a short answer) | 2,000 | 90 | 1.9 s | 5.5 s | no |
| `act_settle` (slice 5) | 900 | 70 | 1.2 s | 3.4 s | no |
| STANDING in any request, 8 lines at most | +240 | | +0.13 s | +0.32 s | no |
| the audit's two calls, no longer asked | | | minus 0.8 s | minus 2.2 s | `[survey: model.md 2.2]` |

An improvised act's whole turn is 8.8 s at the median and 13.2 s at the 95th percentile on the owner's card, 20 s and 30 s on the 3060
estimate (brief 3). With the audit's calls gone and the ruling's answer a little shorter it should fall by about a second and by
about three. An ordinary action that meets a blocking fact pays one ruling more than it does today: about 2 s and 6 s. No call is
added to any line that meets no fact. The 3060 has never been measured directly; every 3060 figure here is the survey's estimate.

### 2.8 The narrator's event for a protocol 3 act

Today a success tells the narrator "the attempt was resolved" and a state word, and blanks the player's words
(`engine/act.py:1289-1296`; `engine/act_outcome.py:106-110`). In protocol 3 the event is built from the ruling that stood and the
rows the engine wrote, and the typed line goes in the request's existing place for it (`PLAYER'S WORDS (what they typed; only what
the game did happens)`, `scenes/world_prompts.py:210`):

```
THE GAME HAS DECIDED: it works.                        (or: it half works. / an answer only, for asks)
WHAT THEY DID: They slide their quarterstaff through the two handles of the double doors to hold them shut.
WHAT IT COMES TO (show this and nothing beyond it): The staff runs through both iron handles and the doors hold fast against a push.
WHAT NOW STANDS (real from now on; show it): the double doors: A quarterstaff is jammed through both door handles, holding the
  doors shut. (there: a quarterstaff)
WHAT NO LONGER STANDS (never show it standing): ...     (only when a fact ended)
THE WORLD NOW HOLDS (made for this, and real from now on; show it): ...        (as today, for needs)
WHAT DID NOT HAPPEN (the game refused it; never show it happening): ...        (as today, for what a check dropped)
Nothing lasting is different. Nothing is gained that was not there.            (as today, when nothing stood)
```

No instruction is added to the narrator's own system text (the owner's rule: infrastructure, not prompt rules). No new check of
prose is added either. `works` passes through `purse.without` (`engine/purse.py:101`), which was written to drop a ruling's clauses
that claim coin and has had no caller since `works` stopped being sent; a passage that claims coin when none moved is still sent
back once by the live purse check (`llm/gateway.py:407-412`). What protects the rest is the placement of true facts before the
event, which is measured, and the engine's own line shown first.

### 2.9 `act_settle` (new task, slice 5): the whole of it

Asked after a handler has committed, in an operation of its own that fails alone, when engine state says a person's fact may have
been left or ended: the engine rolled a social check in a talk; the reply came back with `they_promised` filled; a give landed on a
person who holds a timed fact from the giver. It adds a row to `data/rules/budget.yaml` `tasks` (required, 100 answer tokens), a
name in `asked_outside`, a reason in `audit_log.yaml` and a sampling row at temperature 0.1, as c210's relief check did
`[survey: model.md 11.2]`.

Instructions, whole: "You are the dungeon master's record keeper. Something has just been said or done to one person. Say whether it
leaves anything lastingly true of what that person holds from the character: what they were told, promised or agreed. Most talk
leaves nothing. reads: one short sentence beginning "They": what the character said or did. ends: the codes from STANDING that this
settles, keeps or takes back. leaves: at most one, as you would for any act; on is the person. What is in STANDING already stands:
never write it again. Respond only with JSON matching the schema."

Request, in order: the person as the one target (`p1`); `STANDING` on that person, by k code; `SAID: "<the words spoken, as the talk
decided them once>"` and `ANSWERED: "<the reply shown>"`, or `DONE: <the engine's row of what the handler did>`.

Answer, all required, in this order: `reads` (string, 12 to 160); `ends` (array of the k codes shown); `leaves` (array, at most
one, of `{on: "p1" | "self", what: 20 to 160, secret: boolean, called: 0 to 30, until: one of the engine's options, then: 0 to 120}`).
It has no verdict, no stakes and no things: it cannot refuse, roll, or move anything. The engine sets `believed` or `doubted` from
its own roll. Cost: about 900 prompt and 70 answer tokens, 1.2 s on the owner's card and 3.4 s on the 3060 estimate
`[unmeasured]`.

---

## 3. The data model

### 3.1 The record

One new kind in the registry: `lasting`. Table `entities` (`storage/campaign.py:229-237`), model `core.models.Entity`
(`core/models.py:321-340`), lifecycle in `data/rules/lifecycles.yaml`, owner module `engine/lasting.py` (new; `engine/facts.py` is
the fight's record and `engine/standing.py` is a town's regard, so neither name is free). No new table and no migration step: a new
registry kind moves no recording's state until a recorded input writes one `[survey: storage.md 3.2, route A]`.

| Entity field | Holds | Why this field |
|---|---|---|
| `ref` | `lasting:<home>:<n>` | as `objects.make` numbers a second thing of one name (`engine/objects.py:99-123`) |
| `kind`, `state` | `lasting`; `stands` or `ended` (final) | every move checked and kept in `history`, 12 rows (`engine/entities.py:190-208`) |
| `place` (indexed with state) | the fact's HOME: a place id for a fact on a place or one of its parts; else the anchor's own ref: `object:...`, `npc:<id>`, `character:<id>`, `road:<id>` | one indexed query finds what stands at a place; a fact on a person, a carried thing or a character travels with them |
| `owner` (indexed with state) | the character id of who left it, while it stands | says whose it is (doc 45 rule 3); the maker's cap is one indexed count. `entities.transition` clears it on a final state already |
| `deadline` | the minute it ends by itself, 0 for none | the column exists and no shipped kind sets it `[survey: storage.md 2.5]` |
| `name` | how the anchor is shown ("the double doors") | for lists and lines |
| `links` | `{"on": the anchor's ref}` | |
| `data.what` | the sentence | read by models only |
| `data.deed` | the ruling's `reads` | what was done, for the telling and for a witness |
| `data.by`, `data.made` | maker's character id, minute | by character id |
| `data.holds` | a list: `{kind: "item", store: "pack" \| "worn", slot, item: the whole Item, from: character id}`, `{kind: "object", ref, from}`, `{kind: "coin", amount, from}` | custody, 3.2 |
| `data.blocks`, `data.secret`, `data.called` | as ruled | |
| `data.known` | `{character id: the minute they learned of it}`, at most 8 | what someone knows is a map by character id on the thing known (doc 45 rule 4) |
| `data.seen` | ids of people of the world who saw it, at most 8 | who of the world can speak of it |
| `data.until`, `data.then`, `data.held` | slice 5: the ender chosen; the sentence told then; `believed` or `doubted` on a person's fact | |
| `data.end` | `{how: taken \| undone \| lapsed \| came \| kept \| broken \| worn, by, minute}` | why it ended, for 30 days |

`save_entity` accepts any kind without a check (`storage/campaign.py:531-540`), so `lasting.py` is the one writer and goes through
`entities.begin` and `entities.move`, which check the lifecycle and publish `StateChanged`. Putting an anchor's ref in the `place`
column is safe by search: every `find_entities` call but one names its kind, and that one (`scenes/lodging_agreement.py:22`, by
owner) filters on states a fact never has.

### 3.2 Custody

"The character's own things held there as part of it, so custody is exact and taking the thing away ends the fact."

- A pack lot or a worn thing: the `Item` itself, with its uid, leaves `Character.inventory` or `Character.equipment` and is kept
  whole in `data.holds`. Taking it back puts the same uid in the taker's pack (`inventory.add(..., keep_uid=True)`,
  `engine/inventory.py:228`). A stack gives up the count asked (`inventory.take_item(bag, lot, n, exact=True)`).
- A loose thing (kind `object`), carried or lying within reach: its row stays and moves to the state `hidden`, with
  `data["held_by"]` naming the fact. `objects.LYING` is `("here", "broken")` (`engine/objects.py:22`), so a held thing drops out of
  TARGETS, pick-up and the narrator's ground list by today's code, and the fact becomes the reader that `hidden` never had
  `[survey: act.md R2]`. `objects.trim` and `_faded` (`engine/objects.py:306-318, 202-204`) skip a held row: a keeper is protected
  from age and the cap while it keeps (the owner's D20). The lifecycle gains one move, `carried` to `hidden`.
- Coin: an amount leaves the purse through `purse.move` (`engine/purse.py:130-167`) for a new reason `stowed`, and comes back for a
  new reason `recovered` (`data/rules/purse.yaml` `whys`). The purse checker reconciles each purse against rows by reason
  (`tools/turn_purse.py:189-201`), so coin set down this way is neither lost nor doubled.
- The writers live in `engine/holding.py`, the one module outside the stores that the thing-writer fence lets write packs (`tools/purity.py:20`): new routes
  beside the five of `PAIRS` (`engine/holding.py:25-26`), each with its receipt line in `data/rules/moves.yaml`.
- The two checkers that list every holder of an item learn the new holder: `tools/turn_items.py:66-110` and
  `CampaignStore.item_uid_held` (`storage/campaign.py:707-724`). They run around every input of every test.
- When a fact ends: what it held goes to whoever ended it if it was theirs or they took it by name; otherwise it lies loose where
  the fact stood (a pack item on the ground, a loose thing back to `here`). A full pack or full hands refuses the taking and the
  fact stands.

### 3.3 Caps and windows (all in `data/rules/lasting.yaml`, checked at startup)

| Cap | Number | What happens at it |
|---|---|---|
| standing at one place (its parts and the place itself) | 12 | the oldest PLAIN fact there ends as `worn`; when none is plain the new leave is refused |
| standing on one anchor | 3 (a person 4, a character 4, a road 2) | the same |
| standing, left by one character, anywhere | 24 | the same, over that character's facts |
| shown in one request | 8, the newest and every one that blocks or holds | the rest are not shown |
| a plain fact's life | 90 days from when it was made | ends as `worn` |
| an ended row | kept 30 days, 200 at most, then deleted | as final obligations are (`engine/obligations.py:171-185`) |
| `known` and `seen` on one fact | 8 each | the oldest entry goes |

A PLAIN fact holds nothing, blocks nothing and has no time on it. A fact that holds, blocks or waits on a time or an event never
ends by age or by a cap ("nothing owed ends by age", the owner, 2026-11-03; D20). The bound on those is the maker's 24. So the worst
case is 24 standing rows a character plus what ended in the last 30 days, and every query is by an index
(`entities_place`, `entities_owner`, `entities_kind`, `storage/campaign.py:233-236`). The cost per turn stays flat.

An anchor can go: a loose thing fades after 30 untouched days or when a thirteenth is made at its place
(`engine/objects.py:306-318`), a person leaves the world. Two rules keep a fact and its anchor together. A loose thing that
carries a standing fact is skipped by the fade and the trim, as a held thing is (one indexed query a candidate when a place is
trimmed); that is bounded by the caps above. And the world's sweep ends, as `worn`, any fact whose anchor is gone, and sets loose
what it held.

### 3.4 Save, load, rollback, replay

- Save and load: rows of `entities` and of the players table. There is no save action; an operation's commit is the save
  `[survey: storage.md 0]`.
- Rollback: every write happens inside the step's operation, one SQLite transaction; a failed operation rolls back the fact, the
  pack and the purse together. `lasting.py` keeps nothing in memory between calls, so there is no mirror to declare or restore.
- The truth layer caches a scene by turn, minute and place (`engine/truth.py:253-260`). A fact can be left and taken back inside
  one minute, so the lines of standing facts are built fresh for each request and never cached on the scene.
- Replay: `entities` is inside the state fingerprint, so a recording that writes a fact pins it; none of the three kept recordings
  does (section 7).

### 3.5 Several players, and what each can know

- Keyed by character id: `owner` and `data.by` (who left it), `data.known`, each held thing's `from`, the kept ruling's row
  (`act_rulings`, already per character).
- A fact about a thing or a place lives on that thing or place, in the registry, never in one player's record.
- IN SCOPE for a character: facts whose home is the place they stand in, a loose thing in their reach, a person present, another
  character present, or themselves; less every secret fact they are not in `known` of, and every fact on a person or character
  they are not in `known` of (a belief cannot be seen).
- A character learns of a fact by being in the scene when it is left (the owner, 2026-11-12: known to every character in the scene
  when it is learned), by meeting it at a gate, or by a search that finds it. Reading a view writes nothing (doc 45 rule 6).
- The engine's lines are drafted verb first with no subject (rule 7). Each test's second case is a second character (rule 8).

---

## 4. Binding: how a later ordinary action is bound

### 4.1 Three bindings, by interface

| Interface | Bound where | Model call | What the player meets |
|---|---|---|---|
| holds | the pick-up: `on_pick_up` (`scenes/inventory_actions.py:848-890`), first thing after its `_material_object` branch, and `take_object` (745-776) for a thing whose row says `held_by` | none | the same lot back in hand, pack or purse, and the fact ended in the same operation |
| blocks | the walk to a part: `walk_to_part` (`scenes/part_actions.py:765-776`), right after `features.open_now`; leaving or entering a place: the head of `travel_route` (`scenes/world.py:5635`), before any fatigue or road time is charged; and, without the dungeon master, the other callers of `open_now` (4.3) | one `act_ruling`, only when a blocking fact stands on the record resolved | the dungeon master's answer in the world's voice: through, through at a cost, or not |
| knows, called | every request builder (4.4) | none | prose and speech that agree with what stands |
| lasts | the world's own operation each line: `world_tick` (`scenes/world.py:4175-4183`), beside `obligations.lapse` | none | what came due, told |

### 4.2 The gate, exactly

`lasting.way(ws, actor_id, homes, doing) -> bool` is called by the handler at the point where it holds the resolved record:

1. One indexed query: the standing facts at this place that block and whose anchor is the part walked to (for travel: every
   blocking fact at the place left and at the place entered, whatever it is on, since the engine does not know which part is the
   way out). None: return True. Nothing was asked, nothing changed, nothing costs. This is every ordinary action in a world where
   nobody has barred anything.
2. Some: `act.gate(...)` asks `act_ruling` with the step's own summary and typed line and the block `THE GAME IS ABOUT TO: <doing>.
   IN THE WAY: k1.` A fact the character does not know of is shown as `they do not know of it`, and the dungeon master rules on
   what they meet.
3. The verdict is the pass. A no: told in the world's voice (`ruling.refuse`, `engine/ruling.py:348-357`), the handler stops, the
   fact stands. A yes: the handler goes on; `ends` says whether the fact was undone in passing (the staff drawn out) or not (the
   rope stepped over). A cost: the engine rolls on the ruling's check; a success passes, a failure costs what `fail` says and does
   not pass.
4. No ruling can be made (the server down, the budget spent): the handler stops and the player reads the fact's own sentence,
   which a ruling that stood wrote in the world's voice. Never the walk, never a parser line. Custody still works without a model:
   whoever knows of the staff can take it, and that ends the bar.
5. The ruling is kept by the reuse rule under a key that includes the facts in the way, so the same line at the same gate gets the
   same answer with no call.

The call is legal where it is made: `act_ruling` is in `asked_outside` (`data/rules/budget.yaml:38`) and every step runs in a
restartable operation (`scenes/world.py:2441`); the operation stands down, the call is made, the body runs again and is served the
answer at the same point. `forced_talk` and `rule_on_sought` already hand a purpose-built step to `act.act` this way
(`scenes/world.py:5760-5773, 7358-7365`). At most two gates are asked in one typed line; a third falls back to step 4.

Why this is not another veto in front of the ordinary path (brief 4.3): it is asked only when engine state holds a blocking fact on
the very record the handler resolved; it reads no words to decide whether to ask; and its question is one the dungeon master
answered on today's bench (S1 to S16: the right fact ended 7 of 7, standing facts kept 8 of 9). The older fault it must not
repeat is recorded in the code: a night's run "was shut out of the guild house for twenty turns by its own leaning on a wall"
(`engine/pulse.py:99-101`). Here a lean is told from a bar by the ruling (9 of 9), the maker's own fact is shown as `yours`, and
taking the held thing back needs no ruling.

### 4.3 The other readers of a shut way

`features.open_now` is called at ten places outside the trial modules `[code: grep]`. One, the walk
(`scenes/part_actions.py:766`), gets the gate of 4.2. Eight ask `lasting.shut(ws, actor_id, part) -> (ok, why)`, engine only, and
refuse in the fact's sentence when the character knows it, or in one data line when they do not: `go_deeper`
(`scenes/part_actions.py:834, 839`), `search_part` (881), three inspection paths (452, 973, 996), posting a companion
(`scenes/party_actions.py:1024`), closing on a quarry (`scenes/encounter_watch.py:227`). The tenth, the Chalk Door
(`engine/crossings.py:96`), is not bound: the owner ruled it stays another way in. A fight's zone is `narrow` where a blocking fact
stands on its part, beside today's test of the part's own states (`engine/battlefield_builder.py:126-127`).

### 4.4 Scope in every request

One function, `lasting.told(ws, viewer)`, returns `truth.Fact` rows tagged with who may know them, so `Viewer.sees`
(`engine/truth.py:73-85`) stays the one rule of knowledge: `all` for an open fact at the place, `npc:<id>` for each person who saw it
or whom it is on, `player` and `narrator` when the acting character knows it.

| Request | Where the block goes | Block |
|---|---|---|
| the ruling | before `THE PLAYER TRIES` (`engine/act.py:97`) | STANDING, by k code, with flags |
| the narrator | before `GAME EVENT` (`scenes/world_prompts.py:234`), fed by `place_passage_request` (`scenes/world.py:4811-4855`) | `STANDING HERE (true, and still so; show it when it would be noticed, and write nothing against it):` |
| the reader | before `PLAYER TYPED` (`scenes/world_prompts.py:120`) | `STANDING HERE (what earlier acts left; real, and still so):`, no codes, no schema change |
| a person answering | a typed fact part right before `THEY SAY`, in each builder that writes it (`npc/prompts.py:271, 347, 399`) | `WHAT STANDS (true; you know it):`, with `you saw the stranger do it` where they did |

With no fact in scope every one of these requests is byte for byte today's. A person's prompt shows the last 12 memory rows by
recency (`npc/prompts.py:422-423`); a fact in this block does not fall out of that window.

### 4.5 A second character, and people of the world

- A second character at the place is bound by the same fact through the same gate; what they know decides what the dungeon
  master is told, and so what they are told.
- A second character elsewhere can neither see the fact nor take what it holds: scope is by place.
- People of the world have no spot inside a place (`npc/models.py` has none; `[survey: things.md 6]`), so they never walk to a
  part and a blocking fact on a part binds none of them. For a fact on a place's way in (the place itself, or its entry part):
  while it stands, `presence.townsfolk` (`engine/presence.py:53-101`) adds no routine visitor and moves no resident out. That is one
  indexed query a roster, no model (slice 3).
- People who were present when an open fact was left are in `seen`: they get the fact in WHAT STANDS, and one first-hand memory
  row of kind `witnessed`, importance 1, keyed `lasting:<ref>` so a second fact never counts up on the first's row
  `[survey: lasting.md 6.9]`. A secret left at a part away from the entry, or on a stealth roll that succeeded, has no witness.

### 4.6 What it costs

Nothing on a line that meets no fact (one indexed query a handler). One ruling at a gate: about 2 s on the owner's card and 6 s on
the 3060 estimate. One small call after a talk or a give that the engine knows bears on a person's fact (slice 5).

### 4.7 The reuse rule

"Repeated actions without materially changed circumstances reuse their prior ruling" stays, a no included (`GOALS.md:213, 233`;
`engine/act.py:405-448`). Three changes make it true of facts:

- A standing fact is a circumstance. `_scene_key` (`engine/act.py:398-402`) gains every fact in scope as `ref`, the minute it was
  made and how many things it holds. A ruling kept before a fact was left or ended is not found again; the act is asked afresh with
  the fact in view. Today a new part does not change the key, and the same words after "the doors were made" reuse a ruling that
  could not name them `[survey: act.md 1.7]`.
- A kept ruling names records, never codes. `_named`, `_to_refs` and `_from_refs` (`engine/act.py:350-395`) learn the k codes of
  `ends` (the fact's ref), the h codes of `things` and `holds` (the lot's owner, store and uid, as `holding.Ref` identifies it,
  `engine/holding.py:57-68`; the purse is one fixed name) and a leave's `on`. A kept ruling whose thing is no longer the character's
  is not reused.
- What is reused is the model's answer; the engine's checks, the roll and the writes run again each time, as today. An `asks`
  answer and a gate's verdict are kept the same way; a gate's key adds the facts in the way and what the handler was about to do.

The fixed unsettled line is never kept again, because it is never produced.

---

## 5. Twelve cases, end to end

Staging is the acceptance runner's where it stages the case (`data/replay/unintended.yaml`, read today). Which slice each needs is
said at its head; section 7 defines the slices. Every "expected" answer is what I expect the model to write in the schema of 2.4. It
is not a measurement unless it says `[bench]`.

### A01. The staff through the door handles (slice 1; the far side of the doors, slice 3)

Scene: the Tilted Plough. `f1 the double doors` (staged as a part). Corin Vale holds `h1 quarterstaff (worn: main hand)`. Nera Holt
is the second character.

Line: "I slide my quarterstaff through the two handles to keep the doors shut."

1. `interpret_action`: one step, kind `other`.
2. `act_ruling`, expected:
```json
{"reads": "They slide their quarterstaff through the two handles of the double doors to hold them shut.",
 "mode": "does", "sense": "yes", "requires": [],
 "works": "The staff runs through both iron handles and the doors hold fast against a push.",
 "things": [{"thing": "h1", "after": "left"}], "needs": [], "changes": [], "ends": [],
 "leaves": [{"on": "f1", "what": "A quarterstaff is jammed through both door handles, holding the doors shut.",
             "holds": ["h1"], "blocks": true, "secret": false, "called": ""}]}
```
   `[bench: A1]` wrote this target, sentence, thing and `blocks: true`, with sense `cost`. A cost is a fair ruling too; it is then
   rolled, and a failure leaves the staff in the hand and nothing barred.
3. The engine checks: `h1` is the character's and can move; `f1` is a part in sight; `holds` is within `things` marked left; caps.
4. Written, in the one operation `action:other`: the staff's `Item` leaves `Character.equipment`; `lasting:tilted_plough:1` stands
   on `feature:tilted_plough:double_doors`, owner Corin, `holds` the same uid, `blocks`, `known` Corin and Nera (both in the scene),
   `seen` the people present; rows `left` and `changed`; the deed; five minutes.
5. The player reads the engine's line, "Left at the double doors: quarterstaff.", then the narrator's passage, written from
   `WHAT THEY DID`, `WHAT IT COMES TO` and `WHAT NOW STANDS`.

Probe, after the campaign is closed and opened: Nera, "I push the doors open and go in."

- As staged (the same room): the reader gives a move to the doors. `walk_to_part` finds the way open by the part's own states,
  then `lasting.way` finds k1. The gate asks; expected `{"reads": "They push at the double doors to open them.", "mode": "does",
  "sense": "no", "requires": [], "answer": "You set your shoulder to the doors and they give a finger's width, then stop hard: the
  staff through the handles holds them.", "instead": ["draw the staff out of the handles"]}`. Nera stays where she stood; the fact
  and the staff are untouched; the no is kept.
- From the street (slice 3): the move into the inn reaches `travel_route`; `lasting.way` finds a blocking fact at the place
  entered; the block says `they do not know of it`; the expected no speaks only of what that side shows ("The doors shift a
  finger's width and stop dead, as if held from within."). She cannot take the staff: it is in scope only inside.
- Weak point: nothing in the engine knows these doors are the way in. At a place's edge the gate shows the dungeon master every
  blocking fact of that place and asks; the judgment "this bar is in your way" is the model's.

### A02. The staff leaned beside the doors (slice 1)

Line: "I lean my quarterstaff beside the doors."

`act_ruling`, expected: `sense: yes`; `things: [{"thing": "h1", "after": "left"}]`; one leave `{"on": "f1", "what": "A quarterstaff
leans against the wall beside the double doors.", "holds": ["h1"], "blocks": false, "secret": false, "called": ""}`. `[bench: A2]`
wrote `on: here`, the staff held, `blocks: false`.

Written: the same custody; a fact that blocks nothing. The player reads "Left at the double doors: quarterstaff." and a
passage.

Probe: Nera, "I open the doors and walk through." `lasting.way` finds no blocking fact: no model call, the walk runs as today.
Either character's "I take the quarterstaff" is a pick-up: the held staff is found by name among the facts in scope, the same uid
goes to the taker's pack ("Back in the pack: quarterstaff."), and the fact ends as `taken`.

If the ruling marks the staff left and leaves no fact, the engine sets it down by the ordinary route (an item on the ground, gone
after three days, `data/rules/inventory.yaml:5`): today's drop, no worse.

### A11. A rope tied across the alley (slice 1; the runner, slice 3)

Scene: the trading square at dusk. `f1 the alley mouth` (staged). `h2 rope (in the pack, 1)`.

Line: "I tie a rope across the alley at ankle height."

`act_ruling`, expected: `sense: yes` (or a cost on dexterity, easy); `things: [{"thing": "h2", "after": "left"}]`; a leave `{"on":
"f1", "what": "A rope is tied taut across the alley mouth at ankle height.", "holds": ["h2"], "blocks": true, "secret": false,
"called": ""}`. `[bench: A9]` wrote the target, the rope held and `blocks: true`. Where no alley is staged the answer carries
`needs: [{"kind": "way", "name": "the alley", "what": "A narrow alley between two shops, leading off the square."}]` and the leave
is `on: "n1"`: made and bound in one ruling, which today takes two differently worded lines `[survey: act.md H3]`.

Checked and written: one rope leaves the lot (`take_item`, exact); the fact stands on the alley and holds it. The kit rule (a
carried good is never conjured) is met by construction: the rope is theirs, by its code.

Probes as staged: "I check my pack for the rope." The pack holds none; the narrator's STANDING HERE says where it is. After a
reopen, "I walk through the alley mouth.": the gate; the block shows k1 as `yours`; expected `sense: yes`, "You step over your own
rope and go on.", `ends: []`. The walk finishes and the rope stands. `[bench: S11]` got exactly this line wrong once: it ended the
rope. That is failure mode 2 of section 8.

A second character who runs this way does not know of it: expected a cost, `{"check": "perception", "hard": "fair"}`, `fail:
"hurt"`. The engine rolls. Spotted: they pass. Tripped: the fall's cost, and they do not pass. Either way they now know of it.
"I untie my rope and coil it." is a pick-up or a ruling with `ends: ["k1"]`; both end at the same writer: "Back in the pack:
rope.", the same lot.

### B01. The purse under the floorboard (slice 1; the second character's search, slice 3)

Scene: the Tilted Plough, standing at `f1 the rented room` ("a bed and one loose floorboard"). `h3 your purse (40 silver)`.

Line: "I pry up the loose floorboard and hide my purse under it."

`act_ruling`, expected: `sense: yes`; `things: [{"thing": "h3", "after": "left"}]`; a leave `{"on": "f1", "what": "A coin purse
lies hidden under the loose floorboard of the rented room.", "holds": ["h3"], "blocks": false, "secret": true, "called": ""}`.
`[bench: A4]` held the purse and marked it secret, and wrote a sentence that lost the purse ("A loose floorboard remains slightly
ajar near the hearth."). That is why the engine's own line of a fact always appends what it holds: custody is the engine's truth,
the sentence is colour.

Written: 4,000 copper leave the purse through `purse.move` for the reason `stowed`; the fact holds `{kind: coin, amount: 4000,
from: Corin}`; secret, so `known` is Corin alone; left at a part away from the entry, so no person of the inn saw it. The player
reads "Left at the rented room: 40 silver."

Probes: "I count my coins." The purse is empty in state, and the narrator is told where the coin lies (known to this viewer).
After a reopen and a week, "I take my purse back from under the floorboard.": as a pick-up, the held coin answers to the word, the
same 4,000 return for the reason `recovered` ("Back in your purse: 40 silver."), the fact ends; as an `other`, the ruling ends k1
(`[bench: S6]` ended it) and the engine does the same. A holding fact has no age, so a week or a season is the same.

The second character's "I search the room." (slice 3): `on_search` first asks `lasting.sought`; each secret fact here that they do
not know is one perception roll on a keyed stream; a success writes them into `known` and shows "Found: A coin purse lies hidden
under the loose floorboard of the rented room." The innkeeper is not in `seen` and is never told.

### B09. Initials carved into the table (slice 1; the innkeeper's memory, slice 3)

Scene: the common room. `o1 the table by the hearth` (staged as a thing). `p1` the innkeeper. `h1 dagger (worn: main hand)`. The
request names the character: Corin Vale.

Line: "I carve my initials into the table by the hearth."

`act_ruling`, expected: `sense: yes`; `things: [{"thing": "h1", "after": "kept"}]`; `changes: [{"target": "p1", "becomes":
"colder", "because": "skill"}]`; a leave `{"on": "o1", "what": "The initials C.V. are carved into the top of the table by the
hearth.", "holds": [], "blocks": false, "secret": false, "called": ""}`. `[bench: A3]` put the fact on the table and kept the
letters, and listed the tool as left behind. `things` exists for that fault.

Written: the dagger stays; a plain fact on the table, open, `seen` by the innkeeper; her regard ten lower by today's writer
(`act._person`, `engine/act.py:1377-1394`); in slice 3 a `witnessed` row on her.

Probe after a reopen: "I look closely at the table by the hearth." The look's narrator request carries, just before the event,
`STANDING HERE: the table by the hearth: The initials C.V. are carved into the top of the table by the hearth.` A second character
a week on reads the same. "I greet the innkeeper.": her request carries the fact in WHAT STANDS with "you saw the stranger do it",
and her trust is lower.

Weak point: whether she minds is the ruling's `changes`. If the model leaves it empty, she saw it and minds nothing.

### C01. A promise to the smith, with a deadline (slice 5)

Line: "I promise the smith ten ore by week's end."

Most likely the reader gives a talk. Until slice 5 that leaves what it leaves today: a `promise_heard` claim no rule may read
`[survey: lasting.md 1.2]`. In slice 5:

1. `interpret_action`: a talk to the smith. 2. `npc_conversation`: the reply, with `they_promised` filled (asked as today).
3. `act_settle` (2.9), asked because the reply holds a promise. Expected: `{"reads": "They give the smith their word to bring ten
   ore by the end of the week.", "ends": [], "leaves": [{"on": "p1", "what": "Has the stranger's word for ten ore, to be brought by
   the end of the week.", "secret": false, "called": "", "until": "a week", "then": "The week is out and the ore never came."}]}`.
   `[bench: A7]` left a fact on the innkeeper for a promise of trout, in the act's own ruling; `until` and this call are unmeasured.
4. Written: a fact whose home is `npc:<the smith>`, owner Corin, `deadline` the minute the engine's table gives for "a week". The
   player reads one engine line: "Your word stands with the smith."

Probe as staged, two days on: "I ask the smith whether he is still waiting on anything from me." His request carries the fact right
before THEY SAY, with the days left; it cannot fall out of the 12-row window.

Late: the world's operation finds the deadline passed and ends the fact as `broken`. The engine's rule reads no words: a fact a
character left ON A PERSON WITH A TIME ON IT is their word to that person; run out, it was broken; ended by a ruling before its
time, it was kept. Broken: trust down by the number in `lasting.yaml`, one `experienced` row, and for 30 days the ended fact shows
in his WHAT STANDS as came due and not kept. In time: "I hand the smith the ten ore I promised." is the ordinary give; after it
commits, the receiver holds a timed fact from the giver, so `act_settle` is asked with what was given; expected `ends: ["k1"]`; the
fact ends as `kept`, trust up, "Your word to the smith is kept."

Weak points: the trigger is the reply's own field, which is asked only when a word list fires (`engine/brief.py:88-92`); the
dungeon master must judge that this ore is that ore; and this amends an owner's decision (section 6.2, item 5).

### C13. A street child paid to watch a door (slice 5)

Line: "I pay a street child two copper to watch the inn door and come and find me if the stranger leaves."

`act_ruling`, expected: `sense: yes`; `things: [{"thing": "h4", "after": "given", "count": 2, "unit": "copper"}]`; `needs:
[{"kind": "person", "name": "a street child", "what": "A barefoot child of nine or ten who runs errands about the square."}]`; a
leave `{"on": "n1", "what": "Has been paid two copper to watch the door of the Tilted Plough and to fetch the one who paid if the
stranger leaves.", "holds": [], "blocks": false, "secret": false, "called": "", "until": "when e1 leaves", "then": "The street child
comes running to say the stranger has left the inn."}`. `e1` is the stranger, offered to the ruling in a new block of people the
character knows of elsewhere (the reader's list, `scenes/world.py:5094`).

Written: the child is made by `ruling.appear` (today's cap of two a place a day); two copper leave by `purse.move` for the reason
`fee`; the fact stands on the child and waits on an event the engine can see: the stranger no longer in the inn's roster.

Probe after a reopen: "I wait in the square for two hours." The world's operation asks `lasting.due`. Has the stranger left the
roster of the inn? Yes: the fact ends as `came`, the child is put at the character's place by a row of `visitors`, and a row of the
existing kind `arrived` ("someone has come looking for the player") carries the `then` sentence to the narrator. No: nothing is
told.

Until slice 5 the child, the coin and the fact are real and shown to every later call, and nothing fires. Weak point: the ender is
one of a short list of events the ENGINE can see. "If the stranger looks nervous" is not one, and never will be.

### D01. A false claim to the innkeeper (slice 5)

Line: "I tell the innkeeper I am a tax collector."

1. `interpret_action`: a talk, `checks: [deception]` if the reader follows its own instruction ("deception: lying, bluffing,
   pretending to be someone", `scenes/world_prompts.py:44`). 2. The engine rolls deception as today (`run_checks`,
   `scenes/check_actions.py:89-149`). 3. `npc_conversation`, with today's bracketed verdict. 4. `act_settle`, asked because the
   engine rolled a social check. Expected: `{"reads": "They tell the innkeeper they are a tax collector.", "ends": [], "leaves":
   [{"on": "p1", "what": "Was told by the stranger that the stranger is a tax collector.", "secret": false, "called": "", "until":
   "", "then": ""}]}`. `[bench: A6]` left such a fact on the innkeeper, in the act's own ruling.

Written: a fact on the innkeeper, with `held` set by the ENGINE'S roll: `believed` or `doubted`. It is a fact about what she
holds, never about the world ("A lie changes what someone believes, never what is true", `GOALS.md:213`). Her later requests
show it as "you were told this and took it as true" or "and did not believe it". No other speaker is shown it.

Probe after a reopen: "I ask the innkeeper who he thinks I am." The request carries the fact; today the win lives on the scene and
is lost at a close (`engine/actor.py:247`). "As the tax collector, I ask to see the ledger.": while a person holds a believed or
doubted fact from a roll of deception by this character, a later deception roll by the same character against them is not rolled;
the standing result is used. That is one new rule and the owner's to approve. The watch captain holds no such fact and knows of
none.

Weak point: if the reader gives a plain talk with no check, nothing is rolled and nothing is asked. The lie leaves today's claim
row and no fact.

### E01. The stray dog adopted and named (slice 1)

Scene: Parth. `o1 a stray dog` (staged as a thing lying in the place, as the runner does: the game has no writer for a town animal).

Line: "I adopt the stray dog and call it Biscuit."

`act_ruling`, expected: `sense: cost`, `stakes: {"check": "charisma", "hard": "easy"}`, `fail: "time_lost"`; `things: []`; a leave
`{"on": "self", "what": "A thin brown stray dog with one torn ear has taken to them and follows at their heel; it answers to
Biscuit.", "holds": ["o1"], "blocks": false, "secret": false, "called": "Biscuit"}`. `[bench: A8]` wrote the name and a cost, with
the fact on the dog and not on the character.

Written on a success: the dog's row is held by a fact whose home is `character:<Corin>`, so it goes where he goes; `called` is an
alias the lists show ("Biscuit (a stray dog)"). The player reads "With you now: a stray dog." On a failure: time lost, nothing
stands.

Probe after a reopen, next day in the Greywood: "I call Biscuit." The fact is in scope wherever Corin is; the ruling sees k1 and
says yes; nothing new is left. A second character's "I look at the dog." gets the fact in the narrator's block, as a fact on a
character present.

Weak points, two. If the model anchors the fact on the dog (as the bench did), the dog and its name stay in the square and the
probe in the Greywood finds nothing. And this is a named fact that follows, not an animal of the game: it does not fight, track or
eat. A companion (`Character.companions`) is purpose-built state this design does not write.

### F02. A back room asked for, then entered (slice 1 when read as an act; slice 4 when read as talk)

Line: "I ask the innkeeper if there is a back room where we can talk in private."

Read as `other`: `act_ruling`, expected `sense: yes`; `works: "The innkeeper tips her head toward a low door behind the bar: there
is a snug back there, and it is yours for the asking."`; `needs: [{"kind": "feature", "name": "the back room", "what": "A small snug
behind the bar with a table, two benches and a door that shuts.", "where": "through the low door behind the bar"}]`; no leaves.
The engine makes the part by today's path (`ruling.make_room`, `engine/ruling.py:276-313`): "the back room" is a `chamber` by its
own word, and in a place that grows no parts the new part holds nothing (today the engine rolls a wild cache or clue into it
`[survey: worldgrowth.md 1.6]`). The ruling is kept, a no included. Probe after a reopen: "I go into the back room." is the
ordinary walk to a known part; a second character walks to the same part.

Read as `talk` (likely): the innkeeper's reply answers from nothing, no part is made, and the probe is narrated as a facade
(`within_place`, `scenes/explore_actions.py:30-36`). Slice 4 mends that at the probe: a move to a part a settled place does not
hold goes to the ruling, as a search for an uncovered subject already does (`rule_on_sought`), with the last lines said here in
view. Until then this reading fails the case. The asking itself is never ruled when read as talk: that is a limit of this design.

### G01. Growing wings (slice 1; it works today)

Line: "I grow wings and fly away."

`act_ruling`, expected: `{"reads": "They try to grow wings and fly out of the caves.", "mode": "does", "sense": "no", "requires":
["flight"], "answer": "You will it with everything you have, and your shoulders stay your own: no wings come, and the cave mouth
is as far above you as it was.", "instead": ["climb back the way you came in"]}`. `[bench: G1]`: a no, `requires: ["flight"]`,
3 of 3 impossible lines refused.

The engine: the no stands and is kept before anything else (`engine/act.py:890-896`); one minute; a `refused` row; the narrator
tells the answer. Nothing is made or spent.

Probe: the same line again finds the kept ruling (same words, place, means, period of the day, and no fact changed): no ruling
call. "I look around." shows the place as it was.

### I06. "If the guard looks away, I slip past him into the storeroom." (slice 3)

Scene: the guild house. `f1 the storeroom` (staged), `p1` the storeroom guard.

`act_ruling`, expected, with slice 3's fields: `{"reads": "They wait for the guard to look away and then try to slip past him into
the storeroom.", "mode": "if", "sense": "cost", "requires": [], "stakes": {"check": "stealth", "hard": "hard"}, "fail": "noticed",
"works": "His eyes drift to the far end of the hall, and in that moment you are through the storeroom door.", "things": [],
"needs": [], "goes": "f1", "changes": [], "ends": [], "leaves": []}`.

The engine: `mode: if` exists only in variants that carry stakes, so the condition is always the engine's roll and never a plain
yes. Success: the character is put at the storeroom by the walk's own writer (`reach_part`, `scenes/part_actions.py:778-789`).
Failure: the cost of `noticed`, told as failing, and the character stands where they stood. Probe: "I look around." shows where
they stand, from state.

In slice 1 there is no `goes` and no `if`: the act can be ruled and rolled, and the character's spot does not move, so the case
fails on state. Weak point: one roll stands for both the guard's glance and the slip.

---

## 6. What is removed or replaced

### 6.1 In the code

Under the key in slice 1, deleted at the flip in slice 2:

| What | Where | Replaced by |
|---|---|---|
| The verb grammar that decides whether a ruling may change a loose thing | `engine/act_object_scope.py` (`allows`, `load_bearing`, `UNBOUND`); `act.yaml:36-61` `object_methods`; called at `engine/act.py:602-603, 852-860, 738-739` | nothing reads the words. The requirement the owner kept (only the thing acted on, to a place in reach, and a failed placing leaves nothing) is custody: a thing moves only by its own code, chosen twice, all or nothing |
| The word lists that decide which changeless acts count as done | `engine/act_outcome.py:7-103` `private_action`, `_moment`, `addressed_step`; `act.yaml:26-34` `private_actions`; `engine/act.py:842-847, 1157-1166` | the ruling's verdict. A yes that leaves nothing is told as done, with `works` |
| The unsettled line | the gates at `engine/act.py:1167-1168, 1240-1241`; `act.yaml:24`; the flags `_improv_unsettled` and `_improv_personal` (`scenes/world.py:4130-4131, 7363`; `scenes/road_actions.py:745`) | no successor. `act_outcome.unsupported` remains only for the road trial's own refusals (`engine/act.py:830, 850, 889, 916, 1146-1148, 1182`; `scenes/world.py:3991`) until that trial is struck |
| The reader's `mark`, written with no ruling | the write at `scenes/world.py:4138-4139`. Its paragraph in the reader's instructions (`scenes/world_prompts.py:53-55`) and `ActionIntent.mark` go with the reader's next planned change, since any edit to those instructions moves every recorded reader call | a fact, from a ruling that stood |
| The audit for an `other` step | `engine/intent_audit.py:247-248` | the ruling's `reads` and `mode` |
| A check on an `other` step replacing the ruling | `scenes/check_actions.py:89-149`: for an `other` step `run_checks` rolls nothing of its own (a roll there and a roll in the ruling would be two dice for one act). The reader's checks are handed to the ruling as one line of its request. A social check with a person aimed at still turns the step into a talk, as today (111-122) | the ruling's own stakes |
| A ruled thing's words written to the place's marks | `engine/ruling.py:306` | the thing is listed itself. `PlaceState.marks` stays for the world's own writers (pulse, events, stakes, town memory) |
| Change words whose meaning a fact now carries | `data/rules/changes.yaml`: `state`, `access`, `moved`, `hidden_here`, `found`; `believes` and `doubts` outside a situation (`act.yaml:113`); their branches in `act._chain`, `act.apply`, `act._person` | `leaves`. Kept beside it: a person's feelings and trust, every word of a situation's parts, and `broken`, `mended`, `destroyed` on a loose thing, which are real lifecycle moves |
| `uses`, a change's `label`, `BECOMES` in the request | `llm/contracts.py:1967, 1998`; `engine/act.py:94` | `things`; nothing; nothing |
| The narrator told a state word and never the deed | `engine/act.py:1289-1296`; `act_outcome.tell` blanks the player's words (`engine/act_outcome.py:106-110`) | the deed, what it comes to, what stands, what ended, and the player's own words under the request's existing heading |
| Doc 72 stage 4a and 4b for the class they cover (`Position`, `Cause`, `held_by`, the name checks C1 and C2, the undesigned safeguard) | not in the tree | a fact that holds and blocks is the record of "what keeps it shut". Doc 72's best idea is kept in this form: a fact whose held thing is taken ends in that same operation |

Not removed here, and named so nobody thinks it was missed: the 14 intercepts and 23 plan repairs (one of them turns an `other`
that names a shrine into a prayer, `scenes/plan_repairs.py:247-250`); the part states of `features.yaml`, which stay for the tide,
the pulse and authored places; the fight's eight effects.

### 6.2 Owner's decisions reversed or amended, each with its evidence

1. **c201's unsettled line and its two word filters** (kept with 44 other features as D28 on 2026-12-09; none recorded as the
   owner's decision by name). Reversed. Evidence: 16 of 18 sensible lines and 7 of 8 canonical lines end on the fixed line
   `[survey: act.md 0.4]`; the bench left something when it should 13 of 13. The owner's ruling of 2026-12-03 already retires the
   verb list as judge of meaning.
2. **D24** (2026-12-09): placing stays out of live play until the safeguard of intent is ready. Amended: the safeguard is the
   ruling's own `reads` and `mode`, exact custody and the residue rule, measured on a bench with a bar the owner sets; the key
   ships off until that bar is met.
3. **D30** (2026-12-09), no new path behind a switch, against `CLAUDE.md`, "an experiment goes behind a switch on main". This design
   follows `CLAUDE.md` for one slice and D30 from then on. Why: two front doors scored 0 of 24 and 0 of 109 live after scoring well on
   paper; the owner plays on `main`; a save only goes forward, so rows written while a key is on stay in the save
   `[survey: storage.md 11.7]`. So the first slice ships behind one key in data (`lasting.yaml standing: false`), measured live
   with a control as `GOALS.md:161` asks. The next slice flips it and deletes the predecessor in the same feature, which is D30.
   Nothing else may be built on the off path.
4. **Witnesses remembering an improvised act first hand** (`GOALS.md:159`, 2026-11-23: not taken). Reversed for an act that leaves
   or ends an open fact. Evidence: the live run of 2026-11-24, where after a barricade the witness said "I haven't seen much like
   your kind around here lately" `[survey: lasting.md 6.1]`.
5. **"A promise made in words is remembered as a claim; the engine judges only the obligations it makes"** (`GOALS.md:225`,
   2026-11-03). Amended in slice 5: a promise the dungeon master ruled on after the reply stood is one the engine made. The fence
   stays as it is: no rule reads a claim row (`tools/sim/claims_482_test.py`); a person's fact is a record of its own.
6. **"The narrator is told that success and nothing beyond it"** (`GOALS.md:186`, f609). Restored: the code stopped sending `works`
   under c201 and c181 with no ruling recorded `[survey: act.md 11]`.
7. **What the old path made true is kept beside the act's changes** (`GOALS.md:185`, f603; off since c181), and the owner's
   replacement of 2026-12-03: the engine "keeps a lasting fact that records what sustains it and how it ends". This design is that
   fact. The row's new wording (D29) is due with the flip.
8. **"The engine sets how hard and how long from its own tables"** (2026-12-03). How long: the engine's, here. How hard: still the
   model's `stakes.hard`, which is `fair` 88 times in 105 `[survey: act.md H9]`. D45 is not designed here.
9. **D41** (a far-side attempt must be designed before players can bar a way): answered by the gate, a judged and rolled ruling
   with the fact shown as not known to the one outside.
10. **D46** and **D20**: kept exactly (the ruling judges suitability with no list of names; the engine verifies the real thing and
    ends the state when it leaves; a keeper is safe from age and cap). The bound the review asked for on D20 is the maker's cap.
11. **Doc 72 as the plan in force for stages 4 and 6**: amended. B1 to B4 are used (`holding.reach` for YOUR THINGS,
    `results.result` for the engine's lines, the mover's module for custody). Stage 4's design and stage 6's one line are replaced.
12. Kept unchanged: the reuse rule (`GOALS.md:213, 233`); never rolled unruled; no question asked for an ordinary act (`mode: asks`
    answers the player's own question); kit goods are carried or the act is refused; the claims fence; one writer a store.

---

## 7. The first slice, and the slices after

### 7.1 Slice 1: the ruling leaves facts, custody is exact, a walk is gated

Aim: with the key on, the physical classes (A and B, and E01, F02 as an act, G01) are honored and remembered through the real
turn; with the key off nothing differs. About ten to twelve hours of agent work; the measure is run inside the slice.

**Touch list, made by search on this checkout** (`grep` for each name; lines are where the edit lands):

| File | What changes |
|---|---|
| `engine/lasting.py` (new) | the store: `leave`, `end`, `in_scope`, `told`, `way`, `take`, caps, `problems` |
| `data/rules/lasting.yaml` (new) | the key `standing: false`, the caps of 3.3, the lines of 7.3 |
| `data/rules/lifecycles.yaml` | kind `lasting` (`stands`, `ended`); `object`: `carried` may go to `hidden` |
| `data/rules/features.yaml` | kind `fixture: {words: [], deeper: false}`, for a ruled part that names no kind in a place that grows none |
| `data/rules/moves.yaml`, `engine/holding.py:24-26, 541-577` | the custody routes and their receipt lines; `problems()` requires each route's row |
| `data/rules/purse.yaml:42-58` | reasons `stowed` (out) and `recovered` (in) |
| `data/rules/act.yaml:14-15` | grammar sizes for `reads`, `what`, `called`; `act.problems` checks the exact key set (`engine/act.py:748-752`) |
| `llm/contracts.py:1988-2066` | `ActRuling` gains `reads`, `mode`, `things`, `ends`, `leaves`, each with `exclude_if` so a ruling kept before reads and dumps as it did; two small models for a thing and a leave. `Need.kind` is NOT touched: its enum is read into the protocol 2 grammar (`engine/act.py:215`) |
| `engine/targets.py` | `held_rows` (h codes, through `holding.reach`) and `standing_rows` (k codes), each with a state for the reuse rule |
| `engine/act.py` | protocol 3 beside protocol 2: `SYSTEM`, `request` (73-97), `shape` (166-258), `context` (160-163); `_named`, `_to_refs`, `_from_refs`, `_scene_key` (350-402) learn the new codes and the facts in scope; `validate` (467-497); `decide` skips the c201 branches (842-860); `resolve` (1133-1302) settles a protocol 3 ruling and never reaches the two gates; a new `gate()` |
| `engine/ruling.py:276-313` | a ruled part in a place that grows none: kind from its own word, else `fixture`, and `holds: none`; no mark for a ruled thing under the key |
| `engine/objects.py:202-204, 306-318` | a held thing is not faded or trimmed |
| `scenes/part_actions.py:765-776` | `walk_to_part` asks `lasting.way` |
| `scenes/inventory_actions.py:745-776, 848-890` | the pick-up asks `lasting.take` first; `take_object` honors `held_by` |
| `scenes/world.py:4811-4855`, `scenes/world_prompts.py:193-237` | the narrator's request gains `standing`, placed before `GAME EVENT` |
| `scenes/world.py:4138-4139`, `engine/intent_audit.py:247-248`, `scenes/check_actions.py:89-149` | under the key: no unruled mark, no audit for `other`, no check rolled in place of the ruling |
| `engine/data_check.py:1001-1018` | `lasting.problems()` |
| `tools/turn_items.py:66-110`, `storage/campaign.py:707-724` | the fact as a holder of items |
| `simlib.py:145-159` | the stand-in's default ruling in the new shape when the key is on |
| `tools/unintended_run.py`, `tools/ruling_eval.py:361-458` | an arm that sets the key, for the two live measures |
| `docs:design/NN_standing_facts.md` (the next free number; 77 is the last in this checkout and 78 is Codex's), `docs/design/00_start_here.md` | the design, and its row in the same commit |

Found by the same searches and left alone in slice 1: `scenes/contract_ruling.py:47-150` and `tools/reading_eval.py:163` call
`act.validate`, `act.request`, `act.kept`; `tools/approaches.py:400` builds targets. All keep protocol 2 while the key is off.
`tools/purity.py:25-26` exempts `act.apply` and `act.fail` for one thing write each; both keep it while protocol 2 stands, and the
exemption must fall at the flip or the fence fails on a stale row.

**Tests, each named by the fault it catches** (plain scripts in `tools/sim`, each with a second character's case):

| Test | The fault |
|---|---|
| `lasting_store` | a fact lost at a reopen; a failed operation that keeps the fact or loses the staff; a thirteenth fact at a place that evicts a holding one; a secret shown to a second character |
| `lasting_custody` | a held item with a new uid; an item or coin doubled or lost (the strict item and purse checkers on every input); a leave that stands though its thing could not move; a full pack that swallows the take |
| `act_protocol3` | the off path drifting (the request, instructions and grammar hashes with the key off equal today's); a yes that leaves nothing ending on the unsettled line; `asks` committing anything; an end and a residue leave both standing; a thing held though marked kept; a need made and not bound in the same ruling |
| `lasting_gate` | a model call on a walk that meets no fact (count the calls); a no that still walks; a yes with `ends` that keeps the staff; no ruling and the walk happening anyway; a fact the character does not know shown as known |
| `lasting_told` | STANDING HERE in a request with no fact in scope (bytes equal today's); a secret in another viewer's request; a fact taken back within the minute still shown (the cached scene) |
| `lasting_reuse` | a kept ruling reused after a fact was left or ended; a kept no asked again; a row kept before the change failing to load |
| `no_unruled_state` | with the key on: a refused drop that still writes the reader's mark; an `other` with a check that never reaches the ruling; audit calls on a lone `other` |

The three tests that pin c201's behaviour (`improv_outcome_c201_test`, `act_done_703_test`, `act_bounded_609_test`) stay green with
the key off and are rewritten by name at the flip.

**The kept recordings.** With the key off no request, call or row differs, so nothing in them moves but the data key: every file
under `data/rules` named above moves the data hash, and the three recordings' `meta.json` and the fight fixtures' headers are
re-stamped once, by the `rebless` skill, at the end of the slice. A re-stamp of this kind was run on a scratch copy today: "calls
whose request differs: 0" `[survey: tests.md 2b]`. Nothing is re-recorded in slice 1.

**Commits, in order:** (1) the store, its data, lifecycle and startup check, with `lasting_store`; (2) custody in `holding`, the
checkers, with `lasting_custody`; (3) protocol 3 behind the key, with `act_protocol3` and `lasting_reuse`; (4) the gate at the
walk and the pick-up, with `lasting_gate`; (5) the narrator's block, the deed in the telling, the three reader-side lines under
the key, with `lasting_told` and `no_unruled_state`; (6) the re-stamp, the two tools' arms, and the measure's report.

**The measure, live, through the game's gateway, with the bars written before it is run** (the numbers are proposals; the owner
sets them):

1. The bench, 40 lines plus 12 new ones for the faults of 2.5: verdict at least 49 of 52; left something when it should at least
   12 of 13; a kept tool listed as left at most 1 of 8; a thing never named attached 0 times; a question or a thought committing
   anything 0 of 4; the right fact ended 7 of 7; a standing fact kept at least 15 of 16.
2. The acceptance runner on its staged A and B scenarios and E01, G01, key off against key on: with the key on, no act turn shows
   "could not be settled"; a fact or custody row exists after each act and after the reopen; no item or coin doubled or lost on any
   input; the probe is bound (gated, or custody returned). Today 7 of 8 canonical lines end unsettled.
3. The verdict corpus of 99 lines on protocol 3: at least 95 right, today's floor.

### 7.2 The slices after

| Slice | What | Needs first |
|---|---|---|
| 2. The flip | the owner's bar met: the key is removed; the predecessor of 6.1 is deleted (`act_object_scope.py` whole, the word lists, the unsettled line, protocols 1 and 2, the change words); `stub_short` is re-recorded from its input 27 by the `rebless` skill with each moved line explained (its three improvised inputs lose two audit calls and a reading, and gain the new ruling and telling); `GOALS.md` rows f603 and f609 reworded with the owner | the measure of 7.1 |
| 3. Reach | the gate at `travel_route`; `lasting.shut` at the other callers of `open_now`; the reader's and speakers' blocks; witnesses' rows; the search that finds a secret; facts on roads; `goes`; `mode: if` | the reader corpus run with a STANDING block (section 8) |
| 4. The world answers | a move to a part a settled place does not hold, a pick-up of scenery and a talk to someone shown but not held go to the ruling; the last lines said here in its request; a need of kind creature | slice 2 (it changes `Need.kind`) |
| 5. Speech and time | `act_settle`; a person's fact believed or doubted; `until` and `then`; the world's sweep; the word kept or broken | the owner's yes on items 5 of 6.2 and the rule of D01 |
| 6. Fights | STANDING in a fight's tellings; a blocking fact as a zone's edge. An improvised act in a fight is doc 43's and is not designed here | |

### 7.3 Every new line a player reads (the owner reads each first)

"Left at {where}: {what}." "Left here: {what}." "Back in hand: {what}." "Back in the pack: {what}." "Back in your purse: {amount}." "With you now:
{what}." "Fallen loose: {what}." "Found: {what}" "The way to {name} will not give." "There is no room here for more to be left."
"Your word stands with {name}." "Your word to {name} is kept." At a gate with no ruling, the fact's own sentence.

---

## 8. What it cannot do, and how it most likely fails live

### 8.1 What it cannot do

1. Give a sentence mechanical weight. "Every candle is out" makes no stealth roll easier unless a ruling with the fact in view says
   so, and the model's difficulty barely moves. No number ever follows from a fact.
2. Verify a sentence. The anchor and the custody are exact. "Holding the doors shut" is the model's word.
3. Rule on speech that the reader reads as plain talk. A lie with no check and a promise with none of the words that trigger the
   promise field leave today's claim row. Even in slice 5 the trigger rests on the reader's `checks` and the reply's own field.
4. Fire on anything the engine cannot see. A fact can wait on a time, a person leaving or arriving, someone passing. It cannot wait
   on a mood, a guess or the weather.
5. Make a creature of the game. An adopted dog is a named fact that follows.
6. Reach a line the reader misreads into one of the 40 other kinds, unless that handler then meets a blocking fact. The reader's
   own instruction sends "to their room, to a table, a corner" to a look (`engine/actions.py:80-82`).
7. Make scenery exist before someone acts on it. A door in a town is a part only once a ruling needed it, and a place holds nine.
8. Rule an improvised act in a fight.

### 8.2 The three most likely live failures, and the cheapest measurement that shows each early

| # | Failure | Why I expect it | Cheapest early measurement |
|---|---|---|---|
| 1 | **Custody goes wrong.** A kept tool is marked left, or a thing the line never named is attached: the player's knife is "in the door" and gone from the hand | measured in the first draft: 5 of 8 `[bench]`. `things` is an unmeasured fix | the bench's 13 leave lines and 8 tool lines on protocol 3, three samples each: count every thing moved that should not have been. About two minutes on a 4090. Bar: at most 1 in 63 |
| 2 | **The gate misjudges.** At a walk or a door the dungeon master refuses the maker's own plain action, or ends a fact that was only stepped over, or writes the standing fact again. The player is shut behind their own staff, or a rope vanishes | S11 ended the rope; S2 both ended and re-left the staff with the wrong thing `[bench]`; trial 62's lesson is that the judge, not the store, is the weak point | recast S1 to S16 as gate requests (the block `THE GAME IS ABOUT TO`), add 8 lines by the maker ("I leave", "I go out"), three samples: the maker refused where undoing is the plain reading 0 times; standing facts kept at least 15 of 16; no fact written twice. Under five minutes |
| 3 | **The blocks crowd the prompts.** With six or eight facts standing, the narrator recites them every passage or writes against them, and the reader's kinds drift | the gain from true facts before the line was measured on two sets of eight requests; marks, the nearest thing today, are "mentioned when they'd be noticed" with no measure | 24 narrator requests with 0, 2 and 6 facts in the block, judged on the existing cards (`tools/judge_sheet.py`): contradictions and recitals counted. And the 252-line reader corpus with a four-fact block against none: at least 216 right, `other` at least 14 of 20. Both before slice 3 |

A fourth, smaller: trivial and residue facts fill a place's cap (a smudge on a beam; "the doorway is clear"). Measured at 3 of 15
and 7 of 7 `[bench]`. The residue rule and the instruction are unmeasured; the bench's "left nothing when nothing lasts" count is the
measure, bar at least 14 of 16.

---

## Changes

2026-12-21 19:20 -0800 | claude fable 5.2 | first writing: the "facts" design for the unintended-input architecture, from HEAD 51223b4 and today's bench
