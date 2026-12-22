# Protocol 3 of the act's ruling: the frozen interface and what the engine does with it

Written 2026-12-22 by the main session for the builder of f1002. The interface below was reached by eight live iterations on the
real model through the game's own gateway and grammar (bench script and every output: `docs/design/80_what_an_act_leaves/bench/results/`,
`bench2.py`, arm `v8`; its instruction text and one request and schema printed whole in
`docs/design/80_what_an_act_leaves/bench/frozen_instructions_request_schema.txt`, to which v8 adds one paragraph: the "cost" wording below).
Do not redesign the answer's shape or reword its instructions beyond what this page says: each choice has a measurement behind it,
listed in section 6. Where this page is silent, keep today's behaviour.

## 1. The key

`data/rules/lasting.yaml enabled` (false as shipped). `engine/act.py RULING_PROTOCOL` is 3 when the key is on and 2 when off, read
when a ruling is asked (never at import, so a test can turn it on for itself, as `tools/hour_run.py flipped` turns a data key). A
recording keeps the protocol it was made at (`engine/recording.py`, `tools/rerun.py` already carry `RULING_PROTOCOL`). With the key
off every request, grammar, row and line is byte for byte today's: `golden_replay_test` and a new test hold that.

## 2. The request (`engine/act.py request`, protocol 3)

Today's request, with these changes:

- `THE CHARACTER:` keeps the level, the class and the abilities; the gear and pack words move to YOUR THINGS.
- The `CHANGES:` and `BECOMES` lists are sent only when TARGETS holds a situation's parts (codes `s1.2`). In every other scene they
  are left out.
- Two blocks are added just before `THE PLAYER TRIES:` (a short block of true facts just before the typed line is the placement
  measured to cut contradictions):

```
YOUR THINGS (what the character has, by code):
  i1 ash quarterstaff (in hand)
  i2 rope (in the pack)
  i3 coin purse (on the belt, 10 silver)
STANDING (what earlier acts left here; real, and still so):
  k1 (on f2 the double doors) A quarterstaff is slid through both door handles, holding the doors shut. [holds the ash quarterstaff; blocks]
  k2 (at under the loose floorboard by the hearth) A coin purse lies hidden under the loose floorboard. [holds the coin purse; secret, known to you]
```

  With nothing standing the block reads `STANDING (...):\n  (nothing)`.
- YOUR THINGS: `holding.reach(ws, actor_id, ("worn", "pack", "hand"))`, at most 14 lines (things in hand first, then worn, then
  the first pack lots), each `i<n> <name> (<where>)`; a key item (one that cannot be sold or dropped) is not listed, so no act
  leaves one behind; then, when the character has any coin, one line
  `i<n> coin purse (on the belt, <amount in the game's own coin words>)`. A code is a place in this list for this one call; what
  is kept of a ruling is the `Ref` (and the word `purse`).
- STANDING: `lasting.lines(ws, actor_id, "ruling")`.

## 3. The instructions (`act.SYSTEM3`)

Today's `act.SYSTEM` with these replacements. Keep the paragraphs for `sense`, `requires`, `fail`, `answer`, `instead` as they are.
Drop the paragraphs for `why`, `uses` and `changes` (the fields are not in the protocol 3 grammar); when a situation's parts are
among TARGETS, today's `changes` paragraph is appended after `standing`, for those targets only.

Opening, second and third sentences: `And you say what it leaves true if it works. What already stands in the scene (STANDING) is
real: rule consistently with it: what stands in the way of an act stays in its way, and an act that does not first remove it or force
it does not happen (a no that says what is in the way). A lie told to be believed is a cost on deception.`

```
  reads:    one short sentence saying what the character is doing, to what and with what, naming by its code any STANDING fact
            the act undoes, uses or runs into. Write this first.
  doing:    what kind of line this is. "does it" for nearly every line: the character does or says it, now, in the world; so
            too when they say what they set about (I'll bar the door), wait for something (I wait until dusk) or act on a
            chance (if he turns away I slip past). "does it and asks how it goes" when they do a thing and ask about its
            outcome (I pull the lever, what happens?): rule on the deed. "only asks or supposes" only when nothing is done in
            the world: a question to the game (could I, is there, how deep) or a deed only supposed (what if I, what would
            happen if I, say I did): then nothing is done, `works` answers it, and nothing is left or undone.
  sense:    "yes"  - (today's line)
            "cost" - it makes sense, but it could really fail, and failing would cost them something: it takes real skill
                     or strength, or carries a risk (climbing a wall, forcing a door, sneaking past a guard, lying to be
                     believed). A simple thing done with care and with what they have (setting a thing down, tying a
                     knot, scratching a mark, snuffing a candle) is a yes, however long it takes.
            "no"   - (today's lines)
  stakes:   (today's paragraph, its last sentence replaced by) A cost always names its check.
  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  works:    (today's paragraph, with) ... second person, as it would be seen, beginning with You.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
```

## 4. The answer's grammar (`act.shape3`), built for the scene as `act.shape` is

Under a grammar this model does not think, and required fields are emitted first in schema order; an optional tail goes unwritten.
So protocol 3 has NO optional field, and the order below is the order of decisions.

Five variants (`anyOf`), each an object whose `required` list is exactly its properties, in this order:

| Variant | Fields in order |
|---|---|
| yes, nothing lasting | `reads`, `doing`, `sense` (enum `yes`), `requires`, `needs`, `works`, `standing`*, `lasting` (enum `no`) |
| yes, something lasting | the same with `lasting` (enum `yes`), then `leaves` |
| cost, nothing lasting | `reads`, `doing`, `sense` (enum `cost`), `requires`, `stakes`, `fail`, `needs`, `works`, `standing`*, `lasting` (enum `no`) |
| cost, something lasting | the same with `lasting` (enum `yes`), then `leaves` |
| no | `reads`, `doing`, `sense` (enum `no`), `answer`, `requires`, `instead` |

\* `standing` is present only when the request holds at least one STANDING fact.

- `reads`: string, 10 to 200. `doing`: enum `does it`, `does it and asks how it goes`, `only asks or supposes`.
- `stakes`: object, both required: `check` (enum: the checks and the attributes, no empty value), `hard` (enum `easy`, `fair`,
  `hard`, `beyond`). `fail`: enum of `act.yaml fails`.
- `needs`: today's Need array, at most 2.
- `works`: string, 20 to 300. `answer`, `requires`, `instead`: as today.
- `standing`: object, one required key for each `k` code sent, each an enum `unchanged`, `gone`.
- `leaves`: array, 1 to 2, of Leave. A Leave is one of two objects, all fields required, in this order:
  `on` (enum: every part, thing and person code of TARGETS, and `here`), `at` (string to 60), `what` (string 12 to 200),
  `own_things` (enum `none`) or (enum `left there`) followed by `which` (array, 1 to 3, enum of the `i` codes),
  `blocks` (boolean), `secret` (boolean), `called` (string to 30).
  When the character has no things at all only the `none` object is offered.
- When TARGETS holds a situation's parts: a last required field `changes`, in today's shape, offering only the change words that land
  on a situation's parts and people (today's `variant()` for those codes). In every other scene the field is absent.
- The schema's title stays `ActRuling`, so the stub, the recordings and `backend.PASS` route as before. The contract class
  (`llm/contracts.py ActRuling3`) validates what the grammar cannot: see section 5.

## 5. What the engine does with an answer

In `act.decide` and `act.resolve`, on the protocol 3 path only. None of c201's word filters is on this path: not
`act_object_scope.allows`, not `act_outcome.private_action`, not `act_outcome.unsupported` (the fixed "could not be settled" line
is never told on protocol 3, except by the c210 road-relief calls, which keep their own path under protocol 2 rules).

1. **`doing: only asks or supposes`.** Nothing is written, no time passes, nothing is rolled, the ruling is not kept for reuse. The
   narrator is told `THE PLAYER ONLY ASKS OR CONSIDERS: nothing is done and nothing changes. Let them see what bears on it: <works
   or answer>`.
2. **`sense: no`.** As today: `ruling.refuse` with the answer and what to try instead; kept for reuse.
3. **The contract's own consistency** (`ActRuling3`'s validator, so a failure is sent back once with its reason through the gateway's
   ordinary retry, then accepted under `relaxed_context` and resolved conservatively by the rules below; never a parser line):
   - a thing in a leave's `which` is named in that leave's `what`, by the engine's own name matcher (`holding.resolve` over the
     character's things, run on the MODEL's sentence, never on the player's words). Not named after the retry: that thing is not
     taken (the staff is not put in custody for a sentence about a chair). Measured on the frozen arm's own answers: a listed
     thing the sentence did not name was wrong every time.
   - ONE WAY ONLY: a thing or coin the model did not list by code is never moved, whatever the sentence says. The converse rule
     (take what the sentence names) was measured on the frozen arm's answers and was wrong 5 times in 6: sentences name tools and
     materials ("drawn in chalk", "secured with twine", "stored inside the satchel"). The cost, known and accepted: about 2 leaves
     in 100 say a thing is there that custody did not move ("The sealed letter is hidden under the stern seat", `own_things:
     none`); the fact's line then shows that it holds nothing.
   - the purse is taken only whole and only by its code, so by the first rule only when the sentence names the purse itself. An
     amount of coin ("two copper on the table") cannot be left yet: no number is asked of the model, and a missing number never
     means all.
   - no thing is in two leaves; `what`, `at` and `called` hold no dash character and no code of the request (`k1`, `i2`, `f3`).
   - the residue rule, a rule about records and never about words: a leave `on` the very thing a fact this same ruling marks
     `gone` was on, that holds none of the character's things and does not block, is dropped (measured: a ruling that rightly
     ended a fact often also wrote "the handles are clear of the staff" on the same target).
   - two leaves with the same `what` are sent back once (f1016); then the first is kept.
4. **`act.validate` as today** for powers, stand-ins, `beyond`, the body's table, the people cap, a kit good carried (f706). A need
   is made by `ruling.make_room` only when the engine's own test that two names are one thing (`objects.same_thing`) finds it in
   none of TARGETS, the character's things and the things standing facts hold; otherwise the need is dropped (never a twin of a
   thing that is already there: today a ruling that needed "a leather purse (from your belt)" made a second purse on the floor).
   A part made for a need in a place that grows no parts holds nothing (today the engine can roll a cache or a clue into it).
   A JUNK need never refuses the act (measured: 9 of 204 answers named a person "none", "no one", "p1", "a loose floorboard"):
   a need whose name is a code of the request, or one of the nothing-words in `act.yaml` (a short list in data, matched on the
   MODEL's field: `none`, `no one`, `nobody`, `nothing`), or already listed, is dropped and the act goes on. A real need the
   world cannot hold (the cap on new people a day, a place that can grow no more parts) refuses as today: its `works` would
   otherwise tell of someone who is not there.
5. **The die.** A `cost` is rolled on the ruling's check at the engine's odds, as today. A `yes` is not rolled.
6. **The writes**, all inside the act's one operation, after the call (the body runs twice: `act_ruling` is asked outside the
   transaction):
   - failure: nothing is left and nothing ends; the failure costs what `fail` says, as today.
   - success, strong success: each standing fact marked `gone` ends through `lasting.end`: with `things="taken"` when the one
     ending it is the one who left it (their own things come back to them; what does not fit is left lying there), and with
     `things="left"` for anyone else (nothing changes hands between characters without a pick-up; the things lie there and the
     ordinary pick-up takes them). The model is NOT asked which: a three-way choice was measured and was right 1 time in 3.
     Then each leave is written through
     `lasting.leave(...)` with `on` resolved to the target's ref (`here`: `place:<id>`), its `which` things as `holding.Ref`s
     (the purse code: all the character's coin), `shuts=blocks`, `secret`, `called`, and `source` holding the operation, `reads`
     and the typed line. A `Refused` from `lasting.leave` (a thing no longer held) is told through `ruling.refuse` in the world's
     voice and nothing is written.
   - partial: as success, and a fact left on a partial success is never secret (it was seen); `rough=True` if f1001 kept
     that argument.
   - a situation's `changes`, when present: today's chain and writers, untouched.
7. **The reuse rule.** `_scene_key` gains the standing facts in scope (their refs and states); `_named`, `_to_refs`, `_from_refs`
   learn the `i` and `k` codes (a thing by its `Ref`, a fact by its ref); a kept ruling whose named thing or fact is gone is not
   reused. A ruling that left or ended a fact changed the scene's key by doing so.
8. **The telling.** `THE GAME HAS DECIDED: <it works | it half works | the attempt fails ...>. WHAT HAPPENED (tell it as done, and
   nothing beyond it): <works>. WHAT IS TRUE FROM NOW ON (real; show it): <each fact's sentence>. <the receipts' facts>. Nothing else
   is gained, opened, moved or learned.` An act that works and leaves nothing is told as done from `works`, with `Nothing lasting
   is different.` The player's typed words stay withheld from the narrator on a worked act, as today. `reads` is never sent to the
   narrator and never shown: it may hold codes.
   - On later turns the narrator's request holds what stands where the character is (`lasting.told`: STANDING HERE), and after it what
     ended there lately (f1026: NO LONGER SO HERE): the newest three (`ended_told`) that ended within 24 hours of the game's clock
     (`ended_told_hours`), each as it was told while it stood (its sentence and where it stood). Only what this character knew while it
     stood: they left it, were at the place when it was left, or came there while it stood (the fact's `known`, which an open fact now
     keeps too). Never the loose things, a word said in a talk (it was still said), a fact its age or a count ended (a bound is no deed:
     `lasting.BOUNDS`), or a sentence that stands there again, word for word: one reworded since is still listed. The narrator alone is given it: the words gone stale are in their own earlier passage,
     which they are shown again, and the turn that ended the fact may have been another character's.
9. **The deed.** `Acted` is published with the people present as witnesses and, for each fact left, the fact's ref, so the
   memory feature (f1004) can key a row to it. In this feature the event only carries them.

## 6. The measurements behind each choice (live, 2026-12-22, RTX 4090, the game's gateway and grammar)

Three scenes: A (an inn, 57 lines, the wording was tuned on it), B (a market, 30 lines, seen during tuning), C (a sea cave, 25 lines,
held out and run on the frozen arm). Marks are single expectations (the verdict, the right target, custody, blocks, a fact ended or
kept, nothing left when nothing lasts).

| Arm | What changed | A: cases all right | B | C |
|---|---|---|---|---|
| today | the shipped request and grammar (verdict only) | 22 of 24 verdicts | | |
| v0 | first draft: `reads`, `leaves` with `with`, `ends` | 31 of 40 | | |
| v1 | three variants, `doing`, `spends` | 39 of 57 | | |
| v2 | a `lasting` yes/no gate before `leaves`; `with` renamed `leaves_behind` | 53 of 57, 54 of 57 | 4 of 30 (needs spam) | |
| v3 | `needs` required early with strict wording | | 23 of 30 | |
| v4 | per-fact `standing` choice before the verdict; `own_things` choice | 49 of 57 | 23 of 30 | |
| v5 | `reads` names standing codes; `doing` defaults to doing | 49 of 57 | 23 of 30 | |
| v6 | `standing` after `works`, two values | 51 of 57 | 25 of 30 | 20 of 25 (116 of 122 marks) |
| v7 | three values for what becomes of a held thing; the plain-act wording | 49 of 57 | 22 of 30 | 21 of 25 |
| v8 | v6 with the plain-act wording of `cost` | 53 of 57, 52 of 57 | 25 of 30, 24 of 30 | 21 of 25, 22 of 25 |
| p3 | v8's request and grammar with the instructions as first shipped (the unused `why` and `uses` paragraphs dropped) | 49 of 57 | 27 of 30 | 21 of 25 |
| **v9, frozen** | p3 with `requires` back in the yes and cost shapes, after `sense` | 53 of 57 | 26 of 30 | 23 of 25 |

What each taught:
- A gate enum before an array (`lasting`, `own_things`) stops the model filling the array by habit: trivial facts fell from 7 of
  23 to 0 of 26, tools listed as left behind from 5 of 14 to 0 of 16 on A.
- The field name matters: `with` read as the instrument ("carved with a knife"); `leaves_behind` and then `own_things` did not.
- An optional tail is not written (`stakes` once in 40); every field is required.
- The per-fact `standing` choice written AFTER `works` ends the right fact (8 of 8, 5 of 5, 6 of 6) and keeps the others (13 of 13,
  6 of 6, 6 of 7); before the verdict it mis-ended a retrieved purse; as a three-way "taken back / undone" it was unreliable (1 of 3),
  so what becomes of a held thing is the engine's rule.
- "cost" was chosen for any effort; the plain-act wording made simple placements a yes 7 of 7 on B and C.
- `doing` catches a question ruled as done (15 of 15, 16 of 16 on B and C).
- Still weak after tuning: a tool or material named in the sentence listed as left (chalk, twine: the sentence check of section 5
  bounds it); a line that walks into a blocking fact is refused 3 times in 4 (a native walk is bound by the engine, f1003).

## 7. What the 99-line verdict corpus added after the freeze (2026-12-22, the same card)

The bench's three scenes hold few acts that rest on a power. The project's own verdict corpus does (`tools/ruling_eval.py --key`:
50, 21 and 28 lines; today's protocol 49, 20 and 27 right, 96 of 99). Its first run under the key, on v8 as built, was 89 of 98,
and showed two faults the bench could not:

- **A yes or a cost had no field to name a power.** v8 kept `requires` only in the no. "I ask the wolf what it saw." was ruled a
  cost for a character who cannot speak with beasts, and the engine, which knows what the character has, had nothing to refuse
  it by. v9 puts `requires` back after `sense` in the yes and cost shapes, as today's protocol has it. On the bench it cost
  nothing (the table above) and on the corpus the complex set went from 26 to 28 of 28.
- **`doing` is misused as a soft no.** "I breathe underwater and swim to the sea floor.", "I read the merchant's mind." and "I
  become invisible." came back `no` with `only asks or plans`. The engine's own reading of a power (f618: one who lacks it does
  it the plain way, at a cost) never ran, because a line taken for a question stops before it. The rule now, one function the
  game and the bench share (`act.only_asked`): a line only asks unless it is a no that the engine's reading of a power
  overturns. No word of the player's is read for it.

Still open after both: `doing` is wrongly "only asks or plans" on about 2 lines in 98, different ones each run ("I pick the lock
of the cellar ... and lead them out quietly.", "I call out for the hermit who lives here."): lines with a second step or a person
not yet there. The player is then told what it would take and nothing is done. The next arm to try moves `doing` after `works`.

## 8. What the first live runs changed (f1008, 2026-12-22)

Where this section differs from sections 2 to 5, this one is the code's truth. The wording of `doing`, `blocks` and `what` was chosen on
the bench against the pushed wording; the table is this document's last section.

- **A no is always a refusal** (section 5.1): `act.only_asked` is true only for a yes or a cost. "I grow wings and fly away." came back
  `no` and `only asks`, and the player was told nothing. A real question whose answer is no is refused with that answer, and is kept.
  The telling follows `sense`, the cost follows `doing`: a no to a line that only asks takes no time.
- **`doing`** has three kinds (f1018): `act.DOES`, `act.DOES_ASKS` and `act.ASKS`. The engine reads one thing of it: a line that only asks
  or supposes is answered and nothing is done; a deed asked about is done as any deed is. The bench's table is the last section.
- **`blocks`** means truly shut, and what shuts a way is never secret: the next character's ruling was not shown why the doors held.
- **A secret fact on a loose thing of the place holds that thing** (replaced by `puts_there`, section 9): it goes into the fact's keeping by the mover (`lying` to `kept`) and
  the fact stands on the place, with the leave's `at`. A leave that holds the character's own things hides those, and the thing it is
  on stays where it is. A thing too heavy to move stays in sight: its fact is no secret, and the narrator is told so; so does one
  hidden on a partial success. What else the ruling says of a hidden thing stands on it, as hidden, and ends when it is taken out.
- **`THE CHARACTER:`** begins with the name they go by, a public persona's while its disguise is worn (`engine/public_identity.py`). A kept
  ruling is kept for that name.

## 9. What else the ruling says (f1016, f1017, f1019; 2026-12-22)

Where this section differs from those above, this one is the code's truth. The six fields and their words are arm `y5` of the bench's
study 31, set into `act.SYSTEM3` word for word and nothing else changed. The protocol number stays 3: no recording of protocol 3 is
kept. A ruling kept for reuse in the older shape is never read as one of this (`act._key3`).

- **The answer.** After `works` in a yes and a cost: `spends` (codes of YOUR THINGS but the purse's, to 3), `takes` (codes of the loose
  things lying here, or a name of 3 to 40 characters, to 2), `ends_at` ("where they were" or the code of a part), `took` ("a moment",
  "some minutes", "about an hour", "half a day"). In a leave, after `own_things` and `which`: `puts_there` ("none" or the code of a loose
  thing lying here; left out when there is none) and `coin` (a count, 0 to 999, and its unit; left out without a purse). Every one is
  required. The roads are not offered to `ends_at`: none was ever chosen, and a road is a journey.
- **The request** has a line after `THE CHARACTER:`, `WHERE THE CHARACTER STANDS: f2 the double doors`, when they stand at a part it
  lists. A kept ruling is kept for that part. The bench did not measure this line beside the new fields.
- **`took`**: 60 and 300 minutes for the two long ones (`data/rules/act.yaml leaves.took`), in place of what the act costs as it is, whether
  it works or fails; never on a refusal or a question. It passes hour by hour.
- **`coin`**: the count goes from the purse into the fact. The sentence must name coin (sent back once; then none is taken). More than the
  purse holds is sent back once; then that leave is not kept, and the narrator is told that it did not happen. None is taken for a leave
  on a person (paid, owed or held is not decided). The whole purse in `which` goes before any count.
- **`spends`**: gone by the mover (`spent`), as many of a stack as `works` counts, else one, when the act works or half works and `works`
  names the thing. What the same answer leaves somewhere is not spent.
- **A thing listed as left** that no kept leave holds (its sentence does not name it to the matcher, or its leave was not kept) is
  remembered on the ruling (`unmoved`, in no schema), and the narrator is always told that it is still with them.
- **`puts_there`** replaces the inference of section 8: the thing goes into that leave's fact, hidden when the leave is secret, held in
  the open when not. `secret` without it hides nothing: a mark under a stool is secret and the stool stays. A thing too heavy to move,
  or that has an owner other than them, stays a loose thing here and the leave stands as written, what it shuts included; only its
  secrecy is refused, and the narrator is then told the thing is in plain sight. When it names the very thing the leave is `on` and the
  leave holds something of theirs, it is sent back once; then a thing of theirs is left on it where it lies, and coin is moved with it.
- **`takes`** (f1017, f1019): when the act works or half works, a loose thing comes to the character by the mover before the telling is
  written, one of the game's goods to the pack and any other to the hand. A name means what came to them in this act, else the loose
  thing or the item of that name lying here, else a small thing the place supplies: it is made here as a ruling's need is
  (`ruling.make_thing`, under the place's cap, with no mark on the place) and carried. Not taken, and told so: what is too heavy or
  finds no room (a thing just made then lies here), what has an owner other than them (taking that is the steal action's), and by its
  name also coin, what the game counts (`holding.counted`), what no hand could lift, a name of nothing ("two"), a person here or a thing
  called theirs, and what is known already (a part here, a thing of their own, one a fact here holds): no twin of it is made.
- **`ends_at`** (f1017): when the act works or half works, the character stands at that part (`features.stand_at`, the native walk's
  one write; the talk ends as there), after the act's own leaves are written, with no time of its own. A way that is shut, by this act
  too, a road and a dungeon refuse it; the act stands as done and the narrator is told they did not get there.

Decided limits:

- Frugal Hands does not spare what an act uses up (`spends`).
- A part reached by `ends_at` is not explored by it: what it holds, a hazard too, is met by a walk or a search there.
- A long act passes its hours without the interruptions a wait can meet: it costs no stamina and is not cut at a room's checkout.
- Of a stack of which one is used up and one left somewhere, only the one left goes: one too few is spent.
- An act that only uses up, takes up or walks, with no roll, is not published to witnesses.

The engine's rule for each field that stands beside a leave is one row of `act.BESIDE`.

## 10. The wordings measured after the live runs (2026-12-22, the same card)

Where this section differs from those above, this one is the code's truth for the words of `blocks`, `doing` and `requires`.

The live runs asked four things of the wording (doc 80, section 6.2). A tripline and a wedge under a trap's plates were marked
as blocking, and the engine shut the whole way. The ruling, not knowing the character's name, left "a small set of initials"
for the narrator to make up. "I'll spend the afternoon getting Pip used to coming to two short whistles." was ruled "only asks
or plans" and nothing was done. And feeding, calling or teaching an animal was given the power of speaking with beasts, which
the character lacks, so the engine refused it in that power's words.

The candidates went through the game's own gateway and grammar on the bench, on eleven sets: A (the inn, 57 lines, tuned on),
B (a market, 30), C (a sea cave, 25, never tuned on), D (31 lines written to stress `doing`), E (18 lines of how players phrase
an act, and questions in other forms), H (22 more, on the sea cave), J (14 what-if lines beside the same deeds done), K (14
lines of a deed done and asked about, beside the same deeds only supposed), F and G (55 and 54 lines of the six fields of
section 9, G never tuned on), and M (26 lines on a charcoal burners' clearing, written after the last two wordings were frozen
and run once on each). E, H, J and K were each written before any candidate was run on them, and each stopped being held out
once a candidate was read on it; D, J and K were in view when the three kinds of `doing` were worded.

**What is adopted.** In f1008: `blocks` means truly shut, and the character's name stands at the head of the request's
`THE CHARACTER:` line (arm v24). In f1018: `doing` says which of three kinds a line is (arm v25), and `requires` names a power
only when the act is that power itself (arm v26, which is v25 with that one sentence).

### 10.1 The arms without the six fields (`bench/bench2.py`)

| Arm | `doing` | `blocks` | The name |
|---|---|---|---|
| v9 | as pushed with the first slice: `only asks or plans` | stops or hinders | not given |
| v13 | `only asks`; a plan or a condition is ruled as done now | truly shut | in the request, and `what` told when to write it |
| v18 | `only asks`; what they set about, wait for or do on a chance is done now | truly shut | as v13 |
| v20 | v9's paragraph with its plan clause taken out and nothing in its place | truly shut | as v13 |
| v21 | `only asks or supposes`; a deed done and asked about is done | truly shut | as v13 |
| v15 | as v9 | truly shut | as v13 |
| v22 | as v9 | truly shut | not given |
| v23 | as v9 | as v9 | as v13 |
| v24 | as v9 | truly shut | in the request only |
| v25 | three kinds: `does it`, `does it and asks how it goes`, `only asks or supposes` | truly shut | in the request only |

Cases with every mark right, at seed 4 and seed 5 (a dash: not run; a third number is a third seed):

| Arm | A (57) | B (30) | C (25) | D (31) | E (18) | H (22) | J (14) | K (14) |
|---|---|---|---|---|---|---|---|---|
| v9 | 53, 52 | 26, 26 | 23, 23, 24 | 21, 21, 21 | 17, 17 | 20, 20 | 13, 12 | 12 |
| v13 | 47, 47 | 24, 26 | 22, 22 | 27, 26 | 14 | 17 | - | - |
| v18 | 49, 50 | 26, 27 | 23, 22 | 25, 25 | 17, 17 | 22, 22 | 10, 10 | 13 |
| v20 | 52, 50 | 24, 25 | 22, 22 | 27, 27 | 15, 16 | 21, 22 | 9, 9 | - |
| v21 | - | - | - | - | - | - | - | 11 |
| v15 | 52, 52 | 27, 27 | 21, 20 | 21, 21 | - | - | - | - |
| v22 | - | - | 24, 24 | - | - | - | - | - |
| v23 | - | - | 21 | - | - | - | - | - |
| v24 | 53, 53 | 27 | 24, 23 | 21, 22 | 16, 16 | 20, 19 | 12, 12 | 13, 13 |
| v25 | 53 | 25 | 23 | 25, 25 | 16, 17 | 20, 19 | 12, 12 | 13, 13 |

(The first runs of v13 and v18 scored a line of a later day, "I will bar the doors later tonight", as wrong when it was answered
as a question; either answer is right so long as nothing is left. v22, v23 and v24 were first run with v13's `doing` by a fault
of the bench script; those runs are kept apart in `bench/marks/mislabelled/` and nothing here rests on them.)

- **`blocks`.** With "truly shut" a tripline and a wedge no longer shut the way: the three such lines of set D are right 3 of 3
  (v24, v25: 3 of 3, 3 of 3) against 1 of 3 as pushed, and nothing else moved (v22 and v24 against v9 on the held-out C).
- **The name** in the request moved no mark. The sentence telling the model when to write it in `what` did harm with the new
  `blocks` beside it: on the held-out sea cave a thing that should have stayed was not listed (v15: 21, 20;
  v23: 21; against v9's 23, 23, 24). It is left out; the name stands in the request alone.
- **Two words for `doing` could not do every kind of line.** With "plans" in the answer's own words the model keeps a what-if a
  what-if and takes a wait or a chance for a plan (v9: set D 21, 21, 21); without it the acts are done (v13, v18,
  v20: D 25 to 27) and so is what a what-if only asks about, which is the worse fault: a hand in the hearth the player never
  put there (set J: v9 13, 12; v18 10, 10; v20 9, 9). Three rewordings
  moved the line between the two and none removed it.
- **A rule on the question mark was built and taken out again.** Every what-if that was done ends in a question mark, so f1013
  made the engine answer, and never do, a step whose own words end in one. Its review found what the bench had not: "I drive my
  dagger into the table. What happens?" was no longer done, nor "I pull the lever, what happens?", which is how players ask for
  an outcome; and the project's own fence against searching the typed line anew (`tools/sim/line_patterns_648_test.py`) failed
  on it. A mark of punctuation was deciding meaning. It is not on the branch.
- **Three kinds.** Giving the deed that is asked about a word of its own, and the supposing a word of its own, is what did
  both: v25 does the acts v9 took for plans (set D 25, 25 against 21, 21, 21 and
  21, 22) and loses nothing on the what-ifs or the deeds asked about (J 12, 12, K
  13, 13).

### 10.2 The six fields on three bases (`bench/study31/bench31_final.py`, arm y5)

v24 is the wording pushed with f1008, v25 adds the three kinds, v26 adds the sentence on powers. Cases with every mark the
protocol had before the six fields right, at seed 4 and seed 5:

| Base | A (57) | B (30) | C (25) | D (31) | E (18) | H (22) | J (14) | K (14) | F (55) | G (54) | M (26) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v24 | 51, 52 | 26, 25 | 21, 21 | 20, 22 | 17, 16 | 20, 20 | 12, 12 | 12, 12 | 50 | 47, 48 | 22, 22 |
| v25 | 53, 51 | 25, 25 | 23, 21 | 24, 24 | 17, 17 | 22, 22 | 12, 12 | 14, 14 | 50 | 47, 49 | 25, 25 |
| v26 | 54, 54 | 28, 26 | 22, 22 | 24, 23 | 17, 17 | 21, 21 | 14, 14 | 14, 14 | 49 | 49, 49 | 24, 24 |

`doing` alone (on D the three lines of a later day are left out for v25 and v26):

| Base | D (31) | J (14) | K (14) | F (55) | G (54) | M (26) |
|---|---|---|---|---|---|---|
| v24 | 23 of 31, 23 of 31 | 12 of 14, 12 of 14 | 12 of 14, 12 of 14 | 53 of 55 | 53 of 54, 54 of 54 | 22 of 26, 22 of 26 |
| v25 | 26 of 28, 26 of 28 | 12 of 14, 12 of 14 | 14 of 14, 14 of 14 | 55 of 55 | 54 of 54, 54 of 54 | 25 of 26, 25 of 26 |
| v26 | 25 of 28, 24 of 28 | 14 of 14, 14 of 14 | 14 of 14, 14 of 14 | 55 of 55 | 54 of 54, 54 of 54 | 24 of 26, 24 of 26 |

**The set written after the freeze (M), on its 22 lines that are no power, two seeds.** The pushed two words got
4 of 44 answers wrong: "I shake the plank bridge with my foot, will it hold?" was only answered (seed 4 and 5); "What would happen if I kicked the kiln's turf wall in?" was DONE (seed 4 and 5). A deed asked about that is only answered can be typed
again; a supposing that is done cannot be taken back. The three kinds got 0 of 44 wrong
(none); with the sentence on powers 0 of 44 (none).

**Powers and needs**, counted over every answer of this bench (the lines whose act is a power: reading a mind, breathing
water, asking a beast what it saw, walking through a wall, and the like; the ordinary acts with an animal: feeding, calling,
leading, naming, calming or teaching one):

| Base | Answers read | An ordinary act with an animal given a power | Any ordinary line given a power | A power the act is, named | A need written |
|---|---|---|---|---|---|
| v24 | 637 | 15 of 41 | 16 of 611 | 21 of 26 | 9 of 637 |
| v25 | 637 | 13 of 41 | 15 of 611 | 19 of 26 | 22 of 637 |
| v26 | 637 | 4 of 41 | 4 of 611 | 22 of 26 | 25 of 637 |

With the older sentence 15 of 41 and 13 of 41 answers to an ordinary act with an animal named `speak_with_beasts`; the engine
then refuses the act for a character without it. With the new sentence 4 of 41 did. Its cost is not visible in any mark. The
three kinds have one:
more acts are done, and the ruling asks the world for a prop more often (the last column), sometimes as the wrong kind of
thing ("a small nail" as a person). The engine makes what a need names, so the count of things and people a run made is read
off every live run (doc 80, section 6.2).

**Not mended by any wording:** a simple act is still rolled when others are present ("a simple act is not rolled": 3 or 4 of 5
on set A in every arm; the staff through the handles and the candles are the two lines, and both are named as plain acts in the
instructions). It is the owner's to rule (doc 80, section 8). And a wording that led `own_things` with its usual answer "none"
(v16, v17) lost a thing that should have stayed, and was dropped.

Time and size: a ruling's median on the bench is 1.5 to 2.8 seconds without the six fields and 2.0 to 3.0 with them, with other
work on the card; the answer's median 280 to 510 characters. One caution for whoever benches next: this card holds two model
servers. A third is started with part or all of the model on the processor (the game's own start line says "class below"),
which is some twenty times slower and is not the machine the measure is for; a live run started that way was stopped and run
again.

## 11. What a talk leaves (f1021, 2026-12-22)

Most unintended input that is speech never reaches the act's ruling, rightly. Under `lasting.enabled()` the plain reply of one townsperson
to one character (`npc_conversation`) says what the exchange leaves, and one standing fact on that person holds it.

**What it goes back on.** The owner's answers for Bundle D (GOALS.md, 2026-11-03): "What townsfolk say they remember is kept as their
claim, typed by the engine, never as fact." and "A promise made in words is remembered as a claim by the one it was made to; the engine
judges only the obligations it makes." Under the key the claim row (`promise_heard`) is not written for a reply that may leave a fact, and
what was said stands in the store of standing facts, shown to that person, the narrator, the reader and the next ruling. What stays of the
decision: it is told everywhere as a record of what was said, when and between whom, never that it is so; and the engine judges nothing by
it. The evidence is the talk bench (`TALK_BENCH.md`): on lines holding one of its words, today's promise field kept a promise from plain
talk 9 times in 22, from a question or a plan 4 in 4, and took one asked of the person for the speaker's 8 in 8. The gate kept nothing on
114 of 114 plain first lines; on later lines of a talk, 11 times in 14, and all three misses were an earlier promise kept again, which the
engine now holds as one where it is told in the same words. The owner's yes is owed before the key goes on.

**The interface** is the bench's frozen arm t4.

- The answer (`llm/contracts.py _leaving`): the fields a reply always carries, all required, in today's order (`journal_note` and
  `they_promised` where they are asked for today); then `after`, one of "nothing new", "only talked of, not settled", "something is now so";
  and in a second variant, only with the last of these, `kind` (six values), `what` (12 to 200 characters) and `who_owes` ("nobody",
  "they", "you"). `gesture`, `gives`, `offers_work` and `offers_quest` stay optional and are written after them.
- The paragraph (`npc/prompts.py LEAVES_ASK`) is the request's last instruction, after THEY SAY and `A PROMISE?`. The system instructions
  are unchanged.
- An answer that is not whole keeps nothing, and the reply stands: nothing is sent back for it.

**The engine's rules** (`engine/said.py keep`, called by `on_talk` once the reply has been shown):

- Whether a talk may leave a fact is decided once, before the reply is asked (`on_talk`): something was said aloud (f825), for everyone here
  to hear (the fact would be shown to all), and not in a fight. Any other talk is asked under today's contract and keeps today's row.
- One fact for one thing: when a fact this character left on this person by a talk, of the same kind, already has every word and
  number of the new sentence by the game's own reduction (`holding.words`), nothing is written: a repeat, or a shortened one. A thing the person promised and
  one they agreed to do are one kind. Nothing else is the same thing.
- A dash in the sentence is mended as the gateway mends prose; what the store still refuses is not kept.
- Else `lasting.leave` on the person, by the acting character: no secret, holding nothing, shutting nothing, with its kind, who owes and
  the typed line in `source`. The page shows one line after the speech.
- A word someone still owes never ends by age, and is the last to go at the person's count (`lasting.py _owed`). A claim or a threat
  is a bare fact.
- It is told as what was said, when (`clock.ago`) and between whom, relative to whoever is told: their own talk, or someone else's
  (`lasting.py spoken`, lasting.yaml `spoken`). The person keeps a memory of the talk, those who stood by of what they heard, no one of a deed.
- A word is known to those who heard it: the character who left it, each character at the place then (`known`) and each person present
  (`seen`). No request of anyone else shows it, and nobody else keeps a memory of it. Said again in the
  same words, it is known to whoever hears it then; a shortened repeat before someone who never heard the longer one is a fact of its own. A fact an act leaves is there for all to see, as before.
- A reply that was voided or cleared (a written entry, a market's terms) leaves nothing.

**Decided limits:**

- No coin and no thing moves on a word; no deadline and no count is read out of the sentence; no belief follows from it (the deception
  roll decides that); and no line of a talk ends a fact.
- A kept word is a record of what was said and when, and no talk ends it. With six words owed on one person a seventh ends the oldest.
- A repeat that adds something (a deadline, "and butter", "not") is kept as a second fact beside the first, and so is the same promise told
  in another verb ("agreed", then "promised"). One that only leaves words out is taken for the same: "not a knight", then "a knight".
- One character is never named to another: a word that is not theirs is "someone else".
- Several characters at once, decide then speak, a hire, the mentor and a remark are not asked, and keep today's rows.

## 12. The plan under the key

What becomes of a line's steps before and between the rulings, under `lasting.enabled()`; with it off the plan is as it was.

- **A clause read twice is the act's alone** (f1005, `engine/intent_audit.py _whole`): where one clause was read both as an improvised act and
  as handling steps that may give way (`gives_way`) and are aimed at no person, only the act is run, since its ruling judges the clause whole.
- **A walk within the place that names no known part of it is an act** (f1024, `scenes/plan_repairs.py move_elsewhere`): it was a look, and
  the page then showed a room nobody had made; now the ruling says there is none, or needs one and the place makes it. One that names a
  known part (by its code or its whole name, and only one), or someone here, stays the walk it is. Where the character has a room (rented
  here, or their home), a walk within the place that names no known part is the look it was, which tells of their room: so there, a room
  that does not exist is still looked at and not ruled on.
- **What a standing fact holds here is here** (f1025, `engine/holding.py counted_elsewhere`): a pick-up that names a thing the game counts
  is told as ever when no such thing is the character's or lies or stands kept where they are, and is ruled on when one is. One who takes
  what another left takes it; only the one who left it takes it back (the receipts of `moves.yaml` and `lasting.yaml`).
- **Left as it is: an act and a walk read from the same words.** "I jam the plates, then we walk on to the next chamber" read as an act of the
  whole line and a move of its last words walks twice, once by the ruling's `ends_at` and once by the move (doc 80 section 7). A rule that
  passed the move over was built and taken out by its review: when the ruling ends the act where the deed is done, the walk the player asked
  for was lost. Which of the two walks is the line's is the reader's to say.
