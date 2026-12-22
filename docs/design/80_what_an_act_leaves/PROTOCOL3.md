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

## 9. What else the ruling says (f1016, 2026-12-22)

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
  it works or fails; never on a refusal or a question. It passes hour by hour, as a wait does.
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
