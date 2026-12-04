# 73. Stage 4: the first unfamiliar action. A staff through the doors' handles

**What this is.** The design of stage 4 of the engine plan (doc 72, section 7.1) for the case the owner gave on
2026-12-03: what the engine does when a correct ruling says a staff is slid through a door's handles, and when it
says the staff is leaned beside the doors. It is a second draft. The first is commit `f7ddc66`.

**What changed since the first draft.** A builder review found faults in it
(`73_first_unfamiliar_action/BUILDER_REVIEW.md`, not in git yet). I checked its claims against the code and agreed
with nearly all. The owner then ruled twice: doors get two sides, and tying intent to the player's words comes
later. So this draft covers the engine's half only, with the ruling supplied. And every block of pseudocode below
was typed into a scratch copy and played before it was written here. The record is
`73_first_unfamiliar_action/RUN.md`, and the code as it ran is `RUN_CODE.md` beside it.

**Status.** A proposal. Nothing is approved or built. It is still not at the bar for a build sheet: no fresh
reader has read it, and section 9 holds decisions that are the owner's. It was fact-checked once (section 11).

**How claims are marked.** `[run]` played on the scratch build of this design. `[measured]` played on today's
code, the trial branch as it stands (`72_engine_plan/ACTS_TODAY.md`). `[read]` read in the code. `[owner]` the
owner's words. `[mine]` my judgment.

---

## 1. The case, and what is in scope

The owner's words are in doc 72, sections 7.1 and 9. In short:

1. "I slide my quarterstaff through the two handles to keep the doors shut." The staff leaves the hand and is at
   the doors: the same thing, with a position there.
2. The doors are shut by it, and still are after a save and a load.
3. Another character meets the shut doors and is told why.
4. Whoever can reach the staff can take it, and the doors stop being shut by it in that same action.
5. Anything else that shuts the doors is untouched by that.
6. "I lean my quarterstaff beside the doors." The staff leaves the hand and rests there. Nothing is shut.

**Ruled since `[owner]`.** Doors get two sides. And: "the intent tying those things to a player's clause is
something that will come later. For now, we need to make sure that this engine rewrite can take a supplied
correct ruling and demonstrate that the engine handles sliding and leaning differently in those situations."

**So in scope:** given a correct ruling, the engine moves the staff, keeps what it sustains, reads it for another
character on either side, ends it when the staff goes, and tells each character what their side can know.
**Out of scope here:** whether the model reads the two lines rightly, and what takes the verb list's place as the
judge of what the player meant. Section 9 says what that leaves exposed in between.

---

## 2. What the review changed, and where each answer was run

| The review found `[read, and checked by me]` | What this draft does | Run |
|---|---|---|
| A bar that stops only a walk to the doors keeps nobody out: the cellar behind them can still be walked to | Two sides, by the links parts already have. A shut way stops the crossing; taking a thing needs the side it lies on (5.2) | W3, W4, E7 |
| The field `holds` on a part is taken: it is the string that says what a part holds (a cache, a lair) | The causes are kept in a field of their own, `sustained` (5.1) | all |
| A record nobody cleared, plus the same staff leaned at the same doors, bars them again | Every placing gets an id of its own, and a cause is tied to that id (5.1) | E9 |
| The two forms of a ruling come apart on a partial result | Both are made one form before anything is checked or rolled (5.6) | E2 to E5 |
| The staff would not come back as the same item; taking it off its slot by the old writer puts it in the pack first | One debit from the slot to the ground; gear keeps its id when picked up (5.4) | W1, W5, W8 |
| An attempt to open the doors could clear a separate blockage while the staff masked it | Nothing is opened while a thing still keeps the way shut (5.6) | W4, W5 |
| A lit tunnel would be told as dark and lit at once; the release asked about passage to describe a light | A kept state masks the plain states it undoes; the release tells by the states that ended and came back (5.3, 5.5) | E13 |
| A thing past its age is hidden before it is removed, so a bar could be kept by a staff nobody can find | One rule, in one place, for age, the cap, being seen and being taken (5.5) | E12 |
| How hard the act is was left to the model, against the owner's ruling | Putting a thing in reach, and a state it keeps, need no roll: the engine's own word (5.6) | E18 |
| The first draft's tests contradicted its own answer on the cap | Removed: a thing that keeps a state is outside the cap | E12 |

Two of the review's points are not answered here, by the owner's ruling on scope: how the engine knows which thing
and which relation the player meant, and what a bare ruling on the slide line should do (section 9, R1 and R2).

---

## 3. What today's game does with the two lines `[measured]`

The full table is in the first draft and in `ACTS_TODAY.md`, part 2. In short: the slide line is refused when the
ruling says where the staff goes, and bars the doors for good with the staff still in the hand when it does not.
The lean line is refused. A second character can take a staff from anywhere in the place. Barred doors do not stop
a walk to the cellar behind them. A worn weapon cannot be named by an act at all.

---

## 4. What the design stands on `[read unless marked]`

- **Two kinds of thing.** Gear and goods are items: worn, in the pack, or an entry in a place's ground list that
  vanishes after three days (`engine/inventory.py`). Loose things are records of their own: in the hand or lying
  in a place, fading after thirty days, with a cap for each place (`engine/objects.py`). A quarterstaff is gear
  (`data/world/items.yaml`).
- **Taking gear off a slot puts it in the pack** (`engine/equipment.py`, `unequip`). The pack gives a new id to
  whatever it is credited with (`engine/inventory.py`, `add`), so gear dropped and picked up comes back under
  another id today.
- **A position exists only for a loose thing** (`data["part"]`), has seven writers, and nothing clears it.
- **A part's states** are `data["now"]`, written by `features.change` alone. A part also has a field `holds`: a
  word for what it holds, rolled when the part is made (`engine/features.py`, `roll_holds`).
- **Parts know what they link to and how deep they lie** (`links`, `depth`). Walking asks only about the part
  walked to (`scenes/part_actions.py`, `walk_to_part`). The Chalk Door gift already keeps a wall as two ends, each
  a place and a spot (`engine/crossings.py`, `Wall`); it is live code.
- **An act's partial result** refuses every change that is not a state, and keeps a state unless it needs a
  refused change (`engine/act.py`, in `resolve`). **How hard** an act is comes from the model's ruling (`stakes`).
- **An act with no roll** prints what changed as a note. A receipt printed first would be said twice.
- **A second character** is a second scene on the same save. A step of theirs must be entered as the game enters
  it, with their actor bound and the save's rows theirs (`actor.bind`, `store.character_rows`). In my first run it
  was not, and their record was written into the first character's row `[run: a fault of the script, mended]`.
- **A thing past its age** is left out by `objects.here` before `trim` deletes it.

---

## 5. The design, as it ran

### 5.1 Records

```
Position        where a thing set down is, inside its place. Four keys, on a loose thing's data and on a ground entry alike.
    part        the part's ref, or "" for the open place
    face        "near" or "far": which side of the part it lies on. "" when part is ""
    placed      a number from the save's own counter, new at every placing, never used twice
    holds_until absent: it keeps nothing. 0: it keeps a state with no end. A minute: it keeps a state until then

Cause           one cause that keeps a part in a state, with what sustains it.
                Kept on the part in data["sustained"], a list. The names are trial 62's where the meaning is the same.
    id          "cause:<the part's ref>:<a count kept on the part>"
    holder      the part's ref
    state       a state of features.yaml `becomes` that is marked `held`           # barred and lit, at first
    by          (store, place, id) of the thing: store is "ground" or "lying"
    placed      the id of the very placing it was attached to
    face        the side that placing is on
    what        the thing's name, for the telling
    lasts       "while_supported"
    until       0, or the minute the state's own hours end                          # from the engine's table
    text        the ruling's few words for it. Kept; nothing reads it yet
    perceptible "present". Kept; nothing reads it yet: who can perceive a cause is worked out from the route (5.2)
    source      {"kind": "act", "operation": the operation's id, "actor": the character's id}
```

A kept state is never also written into `data["now"]`. One cause is one record.

**Where this differs from trial 62's hold `[mine]`.** There, freeing a hold is an attempt that is judged, rolled
and checked. Here nothing is judged or rolled when the cause ends: the thing is taken and it is over. The record
has one shape for both and `lasts` says which. By the owner's definition, a fact no existing rule owns, the shut
state is no hold: a rule owns it. What no rule owned is the link from the state to the thing, and that is what
this record keeps.

### 5.2 Two sides

A part's **far side** is the parts it links to that lie deeper. Its **near side** is the part itself: a character
standing at the doors is before them. The open place, where a character with no spot stands, leads to every part
that is an entry, lies at depth 0, or has no links.

```
beyond(part)            the parts it links to that lie deeper
far_region(part)        every part reached from beyond(part) without passing through the part
side(part, spot)        "far" if the spot is in far_region(part) and the open place is not; else "near"

route(place, minute, start, goal, far=false) -> (ok, where stopped, what stops)
    # can a character standing at `start` get to `goal`, or with far=true to the far face of `goal`
    if goal is no part of this place: return (false, start, none)
    goals = beyond(goal) if far else {goal}
    if far and nothing lies beyond the goal: return (false, start, none)                      # it has no far face
    a step from a to b is stopped when
        one of them has a standing cause that shuts its way and the other lies beyond it      -> ("way", that part)
        or b is a part shut in itself: a plain shut state, the tide, a closed panel             -> ("part", b)
    if a path exists that is never stopped: return (true, none, none)
    else walk the shortest path there is and return (false, the last part before the stop, what stops)
    if the links give no path at all: return (true, none, none)                                 # as before stage 4
```

Two kinds of shut, and what each stops `[run]`:

| | Standing at the part | Passing through it | Told as |
|---|---|---|---|
| A plain shut state on the part (blocked, barred with no thing, flooded, collapsed) | Refused, as today | Refused: new | "The way to the doors is blocked..." (today's line) |
| A state a thing keeps there (a staff through the handles) | Allowed, from the near side | Refused both ways | "The way through the doors is barred..." |

**One rule for getting to things, seeing them and taking them:** a character gets to a thing set down when a route
exists to the face it lies at. With the doors open that is everyone in the place, as today. With the way shut it
is one side only.

**What this changes in ordinary play `[mine]`.** Only where something is shut and the links say what lies behind
it. Then a part behind it can no longer be walked to by name, and things on the other side can be neither seen nor
taken. A place whose parts have no links plays as before. And a walk that is stopped now brings the walker up to
what stops them, on their own side, at the cost of a step's minutes.

### 5.3 The one view

```
plain_now(part, minute)         the states written on the part that still hold. Today's now_of, renamed
live(store, part, minute)       plain_now, plus every cause that has not run out and that stands
effective(store, part, minute)  live, less each plain state that a standing cause's state undoes     # lit masks dark
now_of(part, minute, store)     the names and ends of effective: what the part is now
way_shut(store, part, minute)   the standing causes whose state shuts: they shut the way across, not the part

stands(store, cause, part)      the thing is still lying at that part, on that face, in that very placing
    position(store, cause.by) == (part.ref, cause.face, cause.placed)
```

`obstruction` and `open_now` keep their meaning and their callers: they answer for the part itself, from plain
states, the tide and a panel's position. They need no store. `now_of` gains the store. The list of things an act
is shown and the narrator's list of parts pass it; four more callers must (section 7).

**Why whether a cause stands is worked out and not written.** It is read from where the thing really is, each
time. The moment the staff is taken, broken or gone, the doors are no longer shut by it, whoever moved it. A
writer that forgets to clear the record leaves a dead record. Because a cause is tied to one placing by its id, a
dead record cannot come back to life when the same staff is put at the same doors again `[run: E9]`.

### 5.4 The mover gains a position

```
move(ws, actor_id, ref, to, n=1, reach_to="like", room=none, at="", face="") -> Transfer
    at      a part's ref. Only when `to` is "ground" or "lying"; otherwise raise
    face    "" for the side the character stands on
    after doc 72c's checks at entry:
        was = position of ref, if it lies on the ground or is a loose thing lying here
        if was and the character cannot get to that face:            return nothing(want, "out_of_reach")
        if to is "ground" or "lying":
            if at: the part must be a known part of this place, and the character must get to the face
                   else return nothing(want, "out_of_reach")
            pos = {part: at, face, placed: a new number}
    ... the branch for the pair ...
    every credit to "ground" or "lying" is given pos
    if was and anything was debited: the rows of released(...) join the transfer's rows            # 5.5
```

Three pairs are added. Their rows of doc 72c's table:

| Pair | Today's writer it calls | What `asked` is | Why it can fall short | The id where it ends | The line |
|---|---|---|---|---|---|
| worn to ground | None: the item is taken from its slot and `leave_on_ground` is called. One debit, never by way of the pack | `n`; one thing moves | "gone"; "out_of_reach"; "short" | The item's own id | "Left at {part}: {what}." With no part, today's "Left here" line |
| ground to ground | None: the entry is given a new position | The entry's quantity; `n` is not read. The whole entry moves, and its three days start again | "gone"; "out_of_reach" | The same id | "Now at {part}: {what}." |
| lying to lying | `objects.displace` | `n`; one thing moves | "gone"; "heavy"; "out_of_reach" | The thing's own ref | "Now at {part}: {what}." |

**One change to a pair of doc 72b `[mine; an amendment it would need]`.** Ground to pack: a piece of gear is put
in the pack as itself, under its own id. Only goods that stack go through `inventory.add`. Without this the staff
of line 1 is not "the same one" after it is taken back `[run: W5, W8]`.

`objects.take` clears a position. `objects.drop` writes an empty one, and the mover writes the real one after.

### 5.5 Ending, age and the cap

```
released(ws, actor_id, store, place, id, placed) -> rows
    for each part of the place with causes tied to that placing:
        take those causes off the part
        for each that had not run out by itself:
            if the part is still in that state, by another cause or a plain state:
                                                        "{What} is free. Still {shows}: {part}."
            else: "No longer {shows}: {part}."
                  + for each plain state it was masking: " {Shows} again: {part}."
                  + if the state shuts and the part is shut another way: that reason
            a row `changed`, to "freed", of the actor, with the line
```

It is called by the mover after any debit from the ground or of a loose thing lying, and by the act after it
breaks, hides or destroys a loose thing. It runs inside the operation that moved the thing: a rollback takes the
removal and the rows with it `[run: E14]`.

**Age and the cap.** `holds_until` on the position is the one fact that says a thing is keeping a state. While it
says so the thing does not age, is not counted by the cap and is not taken by it; and it is seen and can be taken
like anything else. When the state runs out by its own hours, the thing ages from that minute. The rule sits in
`objects.keeps`, read by `objects._faded`, `objects.trim` and `inventory.ground_items`, so the four questions
(seen, taken, aged, evicted) cannot disagree `[run: E12]`.

### 5.6 The act, with the ruling supplied

**What the model is shown** (facts in its list of things, no rule added to the prompt):

- the character's own gear, and gear on the ground they can get to, that the typed line speaks of by a word of
  its name: `i1 ash quarterstaff (worn, main hand)`. This is the name rule of doc 72a. It offers things; it does
  not judge what the player meant to do with them.
- a part's line gains what a thing keeps there, in the words that side can know:
  `f1 the doors: ... Barred: the ash quarterstaff keeps it so.` or `... Barred from the other side.`
- a loose thing's line gains where it is, among its other notes: `o1 the boat pole (long, iron shod; at the doors)`.

**What a ruling may say.** `moved`, of a thing that is worn, in the pack, in the hand, on the ground or lying, to a
part. And a state on a part with `held_by`, the code of a thing.

```
own(T, ruling)                    # before anything is checked or rolled
    a state that rests on an earlier move of a thing to that same part (needs it, because "earlier"), is a state
        marked `held`, and names no held_by: gets held_by = that thing                      # one form
    if every change is a thing put at a part or a state with held_by:
        sense = "yes", stakes cleared                                                        # the engine: no roll

check(change, target)             # in the chain of checks, before the roll. "" lets the older checks decide
    moved, of an item or a loose thing:
        to a part of this place, the thing still there, in view, not too heavy, the part's face in reach     -> "ok"
        (the verb list is not asked. The rule that only a thing lying here is moved is gone.)
    a state on a part with held_by:
        the holder a thing; the state marked `held`; then the same checks as a move                           -> "ok"
    any other change to an item:                                                             "an act only moves an item of the pack"
    opened, on a part whose way a thing still keeps shut:                                    "a thing holds it shut"
    a state marked `held: required` with no held_by:                                         "it needs the thing that keeps it so"

on a partial result: a state with held_by is refused with the moves ("it only half worked")

apply, for each change kept:
    moved t to p:           tr = move(t, at=p)                       # once for each thing
    state s on p, held_by t:
        tr = the move of t made above, or move(t, at=p) now          # the short form: the engine does the placing
        if tr did not come off whole, or t is not at p: nothing more. Nothing is shut
        else attach a Cause to tr's credit; stamp the thing's position with holds_until; a row `changed`
    broken, hidden or destroyed, of a loose thing: as today, then released(...)
```

**What the verb list still does.** It is no longer asked for a move. It still judges breaking, destroying, mending,
hiding and finding (`data/rules/act.yaml`, `object_methods`) and the breaking failure, until what replaces it is
designed with the intent stage (the review's answer on D4, which I took).

### 5.7 Walking and picking up

```
walk_to_part(part)
    if the part is shut in itself: refuse, as today
    ok, stopped, what = route(spot -> part)
    if not ok: come up to `stopped` if that is somewhere new (a step's minutes); refuse with the line for what stops them
               the row `closed` is the walker's own
pick_up
    refs = what lies on the ground or loose here, that this character can get to
    found = resolve(refs, the name, or the whole line)                                       # doc 72a
    if found: move it (gear and goods to the pack, another loose thing to the hand); tell the narrator what
              taking it ended
    else if the name fits a thing they cannot get to: "Nothing of that kind is within your reach here."
    else the old answers for coin, a good that is not here, and scenery
```

`pick_up` is moved onto the mover in this stage. It has to be: it is the ordinary action that takes away what
sustains the cause. The two finders this handler called before, `inventory.pick_up` and `take_object`, are no
longer called by it: they take anything in the place, whichever side it lies on.

### 5.8 The lines `[the owner's to read before they are played]`

**On the page.** "Left at {part}: {what}." "Now at {part}: {what}." "Now lying apart: {what}." "{Shows}: {part}.
{What} keeps it so." "No longer {shows}: {part}." "{What} is free. Still {shows}: {part}." "{Shows} again:
{part}." "The way through {part} is {shows}. {What} keeps it so." "The way through {part} is {shows} from the
other side." "Nothing of that kind is within your reach here." "{What} is far too heavy to carry off." "Your
hands are full." "You cannot get to that from here." The last four are written in the handler in the rehearsal;
in a build they go into the data with the rest.

**In the list an act's model is shown.** "{Shows}: {what} keeps it so." "{Shows} from the other side."

**To the narrator.** "{What} is at {part} now.", and the lines above for what was made and what ended.

No verb in them has to agree with a part's name, which today's line does not manage ("The doors is barred now.").

---

## 6. What was run `[run]`

One build: the scratch copy of builds B1 to B5 (doc 72b's `RUN.md`) with this design typed into it. Twelve files
were edited, by 46 exact replacements and one function cut out, and one was added; the new source is 624 lines. The stand-in
gave every ruling. No model, no card and no game were started, and none of the project's own tests was run.

**The walk-through: one save, two characters, each in a scene of their own.**

| Step | What happened |
|---|---|
| W1. The first character, staff worn, plays the slide line. Ruling: the doors barred, `held_by` the staff | "Left at the doors: ash quarterstaff." "Barred: the doors. The ash quarterstaff keeps it so." The staff is off the slot and on the ground at the doors, near face, placing 1. One cause on the doors. Their own list then shows "the doors: ... Barred: the ash quarterstaff keeps it so." and the staff on the ground at the doors. No roll is asked for: E18 shows it |
| W2. The game is closed and opened | The same position and the same cause |
| W3. The second character, standing in the cellar: what their list of things an act may name shows; then they walk to the doors, and try to take the staff | Their list shows "the doors: ... Barred from the other side." and no staff. "The way through the doors is barred from the other side." They stay in the cellar. "Nothing of that kind is within your reach here." Each row is theirs |
| W4. The first character walks to the cellar; piles crates against the doors (a ruling: blocked); then heaves the doors open (a ruling: opened) | Stopped at the doors: "The way through the doors is barred. The ash quarterstaff keeps it so." The doors are blocked as well. The heave is refused whole, and the blockage stays |
| W5. The first character pulls the staff free, by the ordinary pick-up | "Now in the pack: ash quarterstaff." "No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours." One operation. The staff has its own id still |
| W6. The second character walks to the doors | Refused by the blockage, in today's words |
| W7. The crates are cleared. The first character plays the lean line. Ruling: the staff moved to the doors | "Left at the doors: ash quarterstaff." The staff is at the doors, placing 2. No cause. The doors are open |
| W8. The second character walks to the doors and takes the staff | They arrive. Their list now shows the staff at the doors. "Now in the pack: ash quarterstaff." It is in their pack under the same id |

**The edge cases, each in a fresh campaign.**

| Case | Result |
|---|---|
| E1. The longer form of the ruling, with a loose pole lying in the place | The same outcome as the short form, for the other kind of thing: "Now at the doors: the boat pole." and the bar |
| E2, E3. A ruling that also marks the cellar, so it is rolled; the roll is a partial; short form, then longer | Both the same: the staff stays worn, the doors open, the cellar marked |
| E4, E5. The same, the roll a failure | Both the same: nothing moved |
| E6. Crates before the doors; then the slide line | Refused whole ("could not be settled"). The staff stays worn. The reason is the check's, that the doors cannot be got to; the page does not print it |
| E7. The first character stands in the cellar and bars the doors from within | The staff lies on the far face. The script then sets the character back outside by a direct write. From there: "barred from the other side", and the staff cannot be found |
| E8. The staff and a pole both keep the doors barred; one is taken, then the other | "The ash quarterstaff is free. Still barred: the doors." Then "No longer barred: the doors." |
| E9. A raw write puts the staff back in the pack and clears nothing; the same staff is then leaned at the same doors | The record is dead and the doors are open, before and after the lean. A walk to the cellar goes through: the walker ends in the cellar |
| E10. The staff that bars the doors is leaned beside them without being picked up | "Now at the doors: ash quarterstaff." "No longer barred: the doors." |
| E11. The pack is full when the staff is pulled | "No room in your pack..." The staff and the bar stay |
| E12. Five days on, for the staff; forty days and ten more things, for a pole barring the tunnel | Both still there and both ways still barred. Six of the ten things are kept, and the pole beside them. Set down plainly afterwards and left 31 days, the pole is gone |
| E13. A dark tunnel; a lantern hung, taken, hung again; nine hours pass | Lit, and told only as lit. Taken: "No longer lit: the old tunnel. Dark again: the old tunnel." Hung again: lit for eight hours. Nine hours on it is dark, the lantern still hangs, and taking it tells nothing more |
| E14. The operation that takes the staff fails after the move | Rolled back: the staff is on the ground at the doors and they are barred |
| E15. A pole that bars the doors is broken where it lies | "No longer barred: the doors." and the pole is broken |
| E16, E17. A ruling that says only that the doors are barred, with the data saying a thing is optional, then required | Optional: the doors are barred with no end and the staff stays worn, as today. Required: refused whole |
| E18. The die is made to raise an error if it is asked for. The slide line, then the lean line, each ruled as hard and at a cost | Both go through, and the die is asked for nothing |
| E19. No staff. Crates are piled against the doors (a plain blocked state), and the first character walks to the cellar | Refused, in today's words for the doors. The walker stays where they were |

**Three faults found by running, all mine, all mended before these tables.** A receipt and the act's own note
said the same thing twice on the page. The row for a stopped walk named no character. And my script did not enter
the second character's steps as the game does, so their record overwrote the first character's row.

---

## 7. What it changes in the code

| File | What changes `[run, in the scratch copy]` |
|---|---|
| `engine/features.py` | `plain_now`, `live`, `effective`, `way_shut`, `beyond`, `far_region`, `side`, `route`, `blocked_line`; `now_of` takes the store; `obstruction` reads `plain_now`; `change` opens nothing while a thing keeps the way shut |
| `engine/holding.py` | `move` gains `at` and `face`, three pairs, the reach check and the release; `position`, `stands`, `gets_to`, `in_view`, `sustain`, `released`, `told_of` |
| `engine/objects.py` | `take` and `drop` clear the position; `keeps`; `_faded` and `trim` read it; `within_reach` reads the route |
| `engine/inventory.py` | `leave_on_ground` takes a position; `ground_items` reads `keeps` |
| `engine/act.py`, `engine/placing.py` (new) | `own`, `check`, the applying of 5.6; the partial rule; `held_by` in the three places a ruling's codes are kept and read back; the note that skips what a receipt said |
| `llm/contracts.py` | `ActChange` gains `held_by`, and the two checks of a ruling's codes read it |
| `engine/targets.py` | The gear the line speaks of; a part's kept states by side; a thing's position, also in what a kept ruling is checked against |
| `scenes/part_actions.py`, `scenes/inventory_actions.py` | `walk_to_part` reads the route; `on_pick_up` on the mover |
| `data/rules/features.yaml`, `moves.yaml`, `changes.yaml` | `held` on barred and lit, and the lines; three pairs and `line_at`; the kind `item` |

**Not touched by the runs, and they must be `[read]`.** Four callers of `now_of` that do not pass the store yet:
`engine/battlefield_builder.py` line 127, `engine/road_rescue.py` line 107, and two tools. The scratch build
records any read of a part with causes that passes no store; in these runs there was none. The project's tests
call `now_of` without the store in eleven places, which is right for a part that has no causes.

**Three builds, each with a sheet of its own `[mine]`:** positions, sides and the view (a player sees a change
only where something is shut); `pick_up` on the mover; then the act's half.

---

## 8. What is not rehearsed, and what it does not do

- **Not rehearsed:** the grammar the model is given for `held_by`; a kept ruling read back with an item in it;
  "go deeper" from a part whose way is shut; the narrator's own list of parts for a second character; a thing
  hidden while it keeps a state; a fight at barred doors; and every one of the project's tests.
- **It does not read intent.** A wrong ruling is carried out. Section 9, R1.
- **It gives no door a lock,** teaches no resident to walk, and adds no trap.
- **Doors between two places** (a house and its street) are not covered: only parts of one place.
- **It does not merge the two kinds of thing.** It lets a cause name either.

---

## 9. Yours to decide

**R1. What live play does between this stage and the intent stage.** After this build the verb list no longer
stops a move. With the real model ruling, a wrong ruling would then move or place a thing the player only spoke
of. Three ways: (a) accept that until the intent stage; (b) keep the verb list's check on moves in live play
until then, and prove this stage by tests with rulings supplied, which needs a switch; (c) build this stage and
the intent stage before either reaches a player. *I would take (c):* (a) ships a known fault, and (b) is the
second path behind a switch that item 3 of doc 72's section 9 asks about.

**R2. A ruling that says only "barred" on the slide line.** With the data as today, the doors are barred for good
and the staff stays worn `[run: E16]`. With barred marked as needing a thing, it is refused `[run: E17]`, and so
would be "I bar the door" at a door with a bar of its own, since no part says it has one. *I would mark it
required when the intent stage lands,* and not before.

**R3. The parts behind a shut part.** By 5.2 every shut state, old and new, now stops the way to what lies behind
it where the links say what that is. *I would keep that:* one rule for what shut means. It is a change to play
the owner did not ask for by name.

**R4. Gear keeps its id when taken from the ground** (5.4). It amends doc 72b, which is frozen.

**R5. The five answers both reviews agree on,** still unruled: gear stays an item with a position (D1); a second
thing and a separate blockage stand in for a lock (D3); the pilots' code goes and their ideas stay (D5); a thing
that keeps a state does not age (D6); "another character" is another player's character (D7).

**R6. A stopped walk brings the walker up to what stops them.** *I would keep it:* it is how they "meet" it.

**R7. The lines** of 5.8.

**R8. May the project's own tests be run on this scratch copy?** The ones that touch what it changes: the act,
the parts, loose things, the mover's rehearsal scripts. They need your word.

---

## 10. What paper cannot settle

| Unknown | The check | Needs |
|---|---|---|
| Whether Gemma rules the slide line and the lean line differently, and writes `held_by` | A bench outside the game: lines that bar, prop, hang, wedge and lean, each ruled several times | A window on the owner's card |
| Whether the reader sends "I pull the staff free" to `pick_up` | The same bench, the reader's half | The same |
| Whether the longer list of things slows the ruling past its share of the 60 seconds | Timed on the card | The same |
| What else in the suite the two-sided rule moves | Run it on the scratch copy | The owner's word (R8) |

---

## 11. Before this is a build sheet

1. The owner rules on section 9.
2. With R8, the project's tests are run on the scratch copy and each failure is traced.
3. The three builds are cut into sheets of their own, each fact-checked and read by one fresh reader, then frozen.

**The fact check of this draft.** A helper checked the tables of section 6 against the recorded output, section 5
against the code that ran, and sections 2, 4 and 7 against the code: 65 statements right, 22 close, none wrong,
one it could not check. The close ones are corrected above. Three of them said "run" for something only the code
showed, and for those a run was added: E18, E19, and the first character's own list in W1. Its report is
`73_first_unfamiliar_action/FC_DRAFT2.md`; the first draft's is `FC_DRAFT.md`. The text was edited after the
check, so by the owner's bar it still needs a check of the text as it stands.
