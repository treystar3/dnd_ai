# 73. Stage 4: the first unfamiliar action. A staff through the doors' handles

**What this is.** The design of stage 4 of the engine plan (doc 72, section 7.1), for the case the owner gave on
2026-12-03. It says what today's game does with that case, what the code already has, what the owner must rule on
first, and then the design under my recommended answers, in pseudocode.

**Status.** A first draft and a proposal. Nothing in it is approved or built. It does not meet the bar for a build
sheet and does not claim to: its pseudocode has not been run in a scratch copy, no fresh reader has read it, and it
is not frozen. It cannot meet the bar yet, because three of the rulings asked for in section 4 change its records.
Its facts were checked once by a helper against the code (section 10).

**How claims are marked.** `[measured]` played on a scratch clone of the trial branch, with the stand-in model
giving each ruling and every roll a success; the scripts and their output are in `72_engine_plan/ACTS_TODAY.md`.
`[read]` read in the code, at the path given. `[owner]` the owner's words. `[mine]` my judgment.

---

## 1. The case

The owner's words are in doc 72, section 7.1. They ask for six things:

1. "I slide my quarterstaff through the two handles to keep the doors shut." The staff leaves the hand and is at
   the doors: one thing, the same one, with a position there.
2. The doors are shut by it, and still are after the game is saved and loaded again.
3. Another character meets the shut doors and is told why.
4. Whoever can reach the staff can take it, and the doors stop being shut by it in that same action.
5. Anything else that shuts the doors, such as a lock, is untouched by that.
6. "I lean my quarterstaff beside the doors." The staff leaves the hand and rests at the doors. Nothing is shut.

On the trial feature c201 the owner ruled the same day: its list of verbs stops judging what the player meant.
What it enforced is kept: an act moves only the thing the player acted on, only to where the character can reach,
and a placement that fails leaves nothing shut. The rule that an act moves only a thing lying on the ground goes.

---

## 2. What today's game does with it `[measured]`

In these runs the staff was a loose thing made for the test and picked up, not a weapon from the pack. Section 3.1
says why that matters. Four more limits of the runs: every case calls the act's handler directly with the ruling
supplied, and none plays a whole turn through the reader; the second character is the test library's stand-in
record acting in the first character's scene, not a scene of their own; the second cause on the doors was written
directly, not by an act; and the pack was empty, so only worn gear was tried.

| What was played | What today's game did |
|---|---|
| The first line, word for word. Ruling: the staff goes to the doors, and the doors are barred on that | Refused: "Your action could not be settled. Nothing was spent or moved." The verb list dropped the first change and the second fell with it |
| The first line again in a fresh game. Ruling: the doors are barred, and no more | The doors are barred with no end. The staff is still in the hand |
| The second line, word for word. Ruling: the staff goes to the doors | Refused in the same words |
| "I put my quarterstaff on the doors." with the staff lying on the ground. The first ruling | Both changes land: the staff is at the doors and the doors are barred |
| Then the game is closed and opened again | The doors are still barred and the staff is still at the doors |
| Then a second character walks to the doors | Refused: "The way to the doors is barred." |
| Then the second character picks the staff up, having stood nowhere near it | Allowed. The doors stay barred. The staff, now carried, still records the doors as where it is |
| Then another cause is added (the doors also blocked) and the first character plays "I heave the doors open." Ruling: opened | Both causes are cleared by the one change |
| Doors barred, and a cellar behind them, one step deeper and linked to them. Walk to the cellar | Allowed. The bar stops a walk to the doors and nothing else |
| The character's own weapon, worn in the main hand | No act can name it. "I drop my copper longsword" answers "You aren't carrying that." |

One small fault seen on the way: the line for a change reads "The doors is barred now." The line is built as name,
"is", state, and a name in the plural breaks it.

---

## 3. What the design stands on

**3.1 There are two kinds of thing, and the staff is the other kind `[read; measured]`.** Gear and goods are items.
An item is in the pack or worn. Set down, it becomes an entry in its place's ground list, which is the item and the
minute it was left, and it vanishes after three days (`engine/inventory.py`, `leave_on_ground`, `ground_items`).
Loose things are records of their own (kind `object`): carried in the hand or lying in a place, fading after
thirty days, with a cap on how many a place keeps (`engine/objects.py`). A quarterstaff is gear: a two-handed
weapon for the main hand (`data/world/items.yaml`). So in play the staff of the owner's line is worn or in the
pack. Today an act can name neither: measured here for a worn weapon, and in part 1 of `ACTS_TODAY.md` for a
pack item (a rope picked up became one and could no longer be named). I found nothing that turns an item into a
loose thing `[read; the search was not exhaustive]`.

**3.2 A position exists only for a loose thing, and nothing clears it `[read]`.** It is `data["part"]` on the
thing's record. It is written in seven places: `objects.make` (line 113), `objects.drop` (line 266, in the pilot
only), the act's `moved` change (`engine/act.py`, line 1329), `markers.place_marker` (line 202), and three times
in the pilots (`engine/physical_placement.py`, lines 134 and 396; `scenes/contract_physical.py`, line 365).
`objects.take`, `objects.displace` and `objects.change` do not touch it. That is the stale record the owner named.
A ground entry has no position at all.

**3.3 A part's shut state has one writer `[read]`.** It is `data["now"]` on the part, a table of state and the
minute it ends (0 for no end). `features.change` is the only code that changes it (`engine/features.py`, line
235); one line of a pilot writes it back as a copy of itself (`scenes/contract_physical.py`, line 340). It is read
through three functions, `now_of`, `obstruction` and `open_now`, from about twelve files, and once directly
(`engine/world_improv.py`, line 305). Nothing in it says what holds a state up. An act's `access closed` is stored
as `barred` (`engine/act.py`, line 1299).

**3.4 The game has no sides and no way through `[read; measured]`.** A part is somewhere a character can stand. A
shut state on a part means nobody can walk to that part; `walk_to_part` asks about the part walked to and nothing
else (`scenes/part_actions.py`, line 765). Parts know which parts they link to and how deep they lie, and that is
used to pick the next part "further in", not to stop anyone. A pick-up takes any loose thing in the place, wherever
the character stands (`scenes/inventory_actions.py`, `take_object`).

**3.5 There is no lock on a door `[read]`.** A lock belongs to a place: a record of a locked room or container
there, made when a search finds something behind one (`engine/locks.py`; `PlaceState.locks`). It is no state of a
part, and nothing that walks reads it. The state `opened` ends three causes at once:
blocked, barred and collapsed (`data/rules/features.yaml`).

**3.6 The model that rules an act is not shown what it would need `[read]`.** Its list of things it may name gives
a part as name and description, without its state, and a loose thing as name and description, without where it is
(`engine/targets.py`, lines 86 to 98). So it cannot know the doors are barred, or that a staff is through the
handles. The narrator is told a part's state (`features.lines`).

**3.7 A ruling is kept and used again `[read; measured]`.** The same line typed again in the same place, with the
things it named in the same state, gets the ruling kept from the first time and no new call (`engine/act.py`,
`kept`, `keep`). A part's state is part of that key. A thing's position is not.

**3.8 The verb list is entered at three calls, and there is no switch for it `[read]`.** `allows` drops a change to
a thing when the line does not fit one of the patterns for that change; it covers six changes: broken, destroyed,
mended, moved, hidden and found (`engine/act.py`, line 598). `load_bearing` ends an act unsettled when a failure
would break the thing relied on and the line fits no "load" pattern (lines 828 to 831). The startup check reads
the patterns (line 735). The words of its refusal are read again in two places: `engine/act.py`, lines 599 and
833, and a pilot's `scenes/contract_ruling.py`, lines 8 and 48.

**3.9 The trial branch already holds three switched-off pilots near this case `[read]`.** A physical placement
pilot keeps, for a thing, which support it is on and how (on the floor, fixed, on the moving face, or "pinched" in
the gap of a closed door), with a count that goes up at each change so a stale offer cannot act
(`engine/physical_placement.py`). A registered opening pilot gives a few authored doors, cupboards and hatches a
position, open or closed, that a bar or a collapse still blocks (`engine/registered_opening.py`, c183). A marker
pilot lets a thing mark a spot until it or its anchor is moved (c151). None of them makes a placed thing hold
anything shut. The first two work only on fixtures enrolled for the pilot, and the opening pilot decides what the
player meant from copied verb words and patterns. By the plan, stage 0 takes the switched-off features out.

**3.10 What trial 62 calls a hold today `[read]`.** A record named a condition, kept in the character's road
record under the stop's call for aid: `id`, `holder` (the person in need), `incarnation`, `text`, `weight`,
`perceptible`, `lasts`, and `source` (its kind, the stop, the operation that made it, and the actor). It is freed
by an attempt that is judged, rolled and checked (`engine/road_rescue.py`). No general way to keep a hold on a
thing or a part exists.

**3.11 A second character is a second scene on the same save `[read]`.** One scene holds one character. Parts and
loose things are rows both scenes read; a character's place, the part they stand at and their pack are their own
(`engine/session.py`, `scene`; `tools/sim/chalk_door_c119_test.py`, lines 63 to 71).

---

## 4. Yours to decide first

Each of these changes what is built. I give the facts, the choices and what I would do. None is assumed below
without being named.

**D1. The staff is a weapon. Where does gear lie when it is put at the doors?** By 3.1 the staff of your line is
gear. So stage 4 must let an act name and place gear, or the case only works for a branch picked up off the ground.
Two ways:
(a) the staff stays an item, and its ground entry gains a position;
(b) the staff becomes a loose thing while it is set in the world, and becomes the same item again when taken.
*I would take (a):* it adds one field and no new kind of record, and a reference (doc 72a) already names both kinds
the same way. Its cost: a ground entry at a part must be shown to the model and the narrator, which today show
loose things only. Either way the design covers both kinds of thing, so a pole found on the ground works too.

**D2. Who can reach the staff, and what does the bar stop?** By 3.4 the game cannot say what is behind a door or
which side anyone is on.
(a) As the game is: the bar stops a walk to the doors, and anyone in the same place can take the staff. This shows
all six lines of your case. Said plainly, such a bar keeps out nobody who thinks to take the staff.
(b) Teach the game first that a door stands between parts, so a bar stops the way through and only someone on the
staff's side can reach it. That is a change to how every character moves inside every place.
*I would take (a) for stage 4,* and make (b) a decision of its own afterwards. Stage 4 is there to prove one fact
kept, read, ended and told. It should not also change walking.

**D3. What stands in for "an independent lock"?** By 3.5 no door has a lock. *I would show line 5 two ways:* the
same doors held by a second thing, and the same doors also blocked by another act. And I would change one rule:
`opened` no longer clears a state that a thing is holding. To open doors a staff holds, the staff must go: taken,
moved or broken. A lock on a door would be a feature of its own, not part of stage 4.

**D4. How far does the retirement of the verb list go?** You ruled on moving a thing. The same list judges
breaking, destroying, mending, hiding and finding, and the breaking failure (3.8). *I would retire all of it in
the same build, at each of its calls,* with one check for every change to a thing: the thing must be one the
player's line speaks of, and one the character can reach. A check that covers only `moved` would leave the other
five on the list.

*What that gives up, said plainly.* The list also catches a ruling that changes a thing the player spoke of but
did not act on. One test pins it today: with the model wrongly ruling "broken", "I point out the hazel cane"
breaks nothing and "I break the hazel cane" breaks it (`tools/sim/ruling_source_c201_test.py`) `[read]`. A check
of names cannot tell those two lines apart, so the wrong ruling would stand. Two ways to answer that without a
list: trust the model's ruling, or ask the model a second small question about the line, as trial 62 does before
it frees a need (`engine/road_relief.py`), at the cost of a call. *I would start with the name check alone,
measure how often the model rules a change nobody asked for (section 9), and add the second question only if the
count says so.*

**D5. The three switched-off pilots (3.9).** The plan removes them at stage 0. *I would keep none of their code*
and take three of their ideas: a position kept on the thing, the position cleared whenever the thing is displaced,
and a count that lets a stale offer be refused. Your case reads close to the placement pilot, so say now if you
want any of it kept.

**D6. Does a thing that is holding something up fade?** Gear on the ground vanishes after three days. A loose
thing fades after thirty and can be taken by the cap. *I would exempt a thing while it holds something,* so doors
do not come unbarred on a clock nobody was told about. This sits beside the open question on doc 72b's A50.

**D7. "Another character" is another player's character.** That is my reading, and the design is written for it:
a second scene on the same save. It does not promise that residents walk up to the doors and are turned back; doc
72, section 7.1, says why they cannot be yet.

**D8. How the ruling says what holds the change.** *I would add one optional field to a change, `held_by`,* the
code of the thing that holds it, and let the engine do the placing. I would also accept the longer form the model
may write (the thing moved to the part, and the state resting on that move) and read it as the same thing. Which
form Gemma writes more reliably is not known; section 9 says how it would be measured.

---

## 5. The design, under those answers

### 5.1 Records

```
Position        where a thing that was set down is, inside its place
    a loose thing    entity.data["part"]     the part's ref, or ""       # exists; gains one rule: every move writes it
    a ground entry   entry["part"]           the part's ref, or ""       # new, beside "item" and "minute"

Hold            one cause that keeps a part in a state, with what sustains it.
                Kept on the part: part.data["holds"], a list. The names are trial 62's where the meaning is the same.
    id          "hold:<the part's ref>:<a count kept on the part>"
    holder      the part's ref
    state       a state of features.yaml `becomes` marked `held: true`     # barred and lit, at first
    by          what sustains it: (store, place, id)       # store is "lying" or "ground"; a reference's key less its owner
    lasts       "while_supported"
    until       0, or the minute the state's own hours end                  # a hung lantern still burns out
    text        the ruling's few words for it. For the telling only
    perceptible "present"                                  # a character in the place can see it
    source      {"kind": "act", "operation": the operation's id, "actor": the character's id}
```

A held state is never also written into `data["now"]`. One cause is one record (doc 72, section 7.1, item 2).

**Where this differs from trial 62's hold `[mine]`.** There, freeing a hold is an attempt that is judged, rolled
and checked. Here nothing is judged or rolled when the hold ends: the thing that sustains it is taken, and it is
over. That is right for a staff, and it means the word now covers two things: a need that an attempt frees, and a
state that stands while a thing stays put. I keep one shape of record for both and let `lasts` say which it is.
And by the owner's own definition, a fact no existing rule owns, the shut state itself is no hold, since a rule
owns it already. What no rule owned is the link from that state to the thing. The link is what this record keeps.

### 5.2 The one view

```
features.live(store, part, minute) -> list of (state, until, hold or none)
    out = [ (k, u, none) for k, u in part.data.get("now", {}) if k is in becomes and (u == 0 or u > minute) ]   # as today
    for h in part.data.get("holds", []):
        if h["until"] and h["until"] <= minute: continue
        if holding.stands(store, h, part, minute): out.append((h["state"], h["until"], h))
    return out

holding.stands(store, h, part, minute) -> bool        # is the thing still where the hold says it is
    kind, place, id = h["by"]
    if place != part.place: return false
    if kind == "lying":
        e = store.load_entity(id)
        return e is not none and e.state == "here" and e.place == place and e.data.get("part") == part.ref
    if kind == "ground":
        g = the entry of store.load_place(place).ground whose item's uid is id, if it has not vanished by `minute`
        return g is not none and g.get("part") == part.ref
    return false
```

`now_of`, `obstruction` and `open_now` read `live` and nothing else. They gain the store as a parameter, and
their callers pass it (3.3). The one direct reader is moved onto `now_of`.

**Why the state is worked out and not written.** Whether a hold stands is read from where the thing really is,
each time. So the moment the staff is taken, broken, hidden or gone, the doors are no longer shut by it, whoever
moved it and by whatever code. A writer that forgets to end the hold can leave a dead record, and cannot leave the
doors shut. That is the difference from the stale position of 3.2.

`features.change(part, "opened")` undoes what `data["now"]` holds, as today, and no hold (D3).

### 5.3 Placing: the mover gains a position

```
move(ws, actor_id, ref, to, n=1, reach_to="like", room=none, at="")
    at          a part's ref, or "". Allowed only when `to` is "ground" or "lying"; otherwise raise ValueError.
    added to the checks at entry, after the pair:
        if at: the part must be of the actor's place, known, and in reach (D2: in the same place and in sight);
               else return nothing(want, "out_of_reach")          # a new reason
    in each branch:
        what is credited to "ground" or "lying" gets position `at`
        what is debited from "ground" or "lying" has its position cleared, and holding.released is called (5.4)
```

Two pairs are added. Their rows of the table in doc 72c, section 4, come first, as that sheet asks:

| Pair | Today's writer it calls | What `asked` is | Why it can fall short | The id where it ends | The line |
|---|---|---|---|---|---|
| worn to ground | The writer that takes an item off its slot today, then `leave_on_ground` | `n`; one thing moves | "gone"; "out_of_reach"; "short" when `n` is above one | The item's own id | "Left at {part}: {what}." or today's "Left here" line when no part is named |
| lying to lying | `objects.displace`, then the position | `n`; one thing moves | "gone"; "heavy"; "out_of_reach" | The thing's own ref | "Now at {part}: {what}." |

`objects.take` clears the position. `objects.drop` writes it: `at`, or "". Those two lines are the whole mend of
3.2 for every loose thing, held or not.

### 5.4 Ending, and telling it

```
holding.released(ws, actor_id, key) -> list of rows       # key: (store, place, id) of a thing just debited or changed
    rows = []
    for part in the parts of that place whose holds name `key` in `by`:
        take those holds out of part.data["holds"]; save the part
        open, why = features.open_now(store, part, minute)             # other causes still count
        rows.append(result("changed", {"ref": part.ref, "name": part.name, "to": "freed", "state": the hold's state,
                                       "still": "" if open else why}, of=actor_id, line=the line for it))
    return rows
```

It is called by the mover after any debit from "ground" or "lying", and by `objects.change` when a loose thing is
broken, hidden, destroyed or gone. All of it happens inside the operation that moved the thing, so a rollback
takes the rows and the removal with it. By 5.2 the doors are right even where a call is missed; the call is for
the telling and for clearing the record. A test at the end of every operation of the suite's own runs finds any
hold that does not stand (section 7).

### 5.5 What the act's model is shown, and what it may write

**Shown** (facts from the engine in the list of things it may name, no new rule in the prompt):

- a part's line gains its live states: `f1 the doors: tall oak doors with two iron handles. Barred: a quarterstaff
  holds the way shut.`
- a thing's line gains where it is: `o1 a quarterstaff (ash; at the doors, holding them shut)`
- the character's own gear and pack items get codes, but only the ones the typed line speaks of (the check below),
  so the list stays short: `i1 quarterstaff (worn, main hand)`

**May write.** The change `moved` may be made to a thing in the hand, worn or in the pack as well as to one lying
here. A change of state on a part may carry `held_by`, the code of a thing.

**Checked by the engine, before any roll** (this replaces `act_object_scope.allows`, D4):

```
spoken(ws, actor_id, line, t) -> bool              # is t a thing the player's own line speaks of
    r = the reference of reach(ws, actor_id, ("hand", "worn", "pack", "lying", "ground")) with t's key
    return r is not none and (words(line) shares a whole word with words(r.name) | words(r.extra)     # doc 72a
                              or r was credited in the step just before this one)                     # "it" (72b A55)

for each change, in order:
    a change to a thing t, of any kind:    if not spoken(...): drop it, "the line does not speak of that thing"
    moved t to part p:                     if p is not in reach: drop it
    state s on part p with held_by t:      if s is not marked `held`: drop it
                                           if not spoken(t), or p is not in reach: drop it
    state s on p that rests on an earlier `moved t to p` and names no held_by:   read it as held_by t
    a change that needs a dropped change is dropped too                          # as today
```

This is name matching by the rule of doc 72a. It does not judge the verb, the manner or the intent. It can
refuse a line that names its thing by a word the thing does not have ("the pole" for "a boat hook"); that is the
same limit the item actions have.

**Applied, after a success:**

```
for state s on part p with held_by t:
    tr = move(ws, actor_id, ref of t, "ground" or "lying" by t's kind, at=p.ref)        # the placing comes first
    if tr.status != "all": drop this change and whatever needs it; continue             # nothing is shut
    append a Hold to p.data["holds"] with by = the key of tr.credits[0]; save p
    row: result("changed", {ref, name, to: s, held_by: that key}, of=actor_id, line=...)
for moved t to p with no state resting on it:
    move(ws, actor_id, ref of t, ..., at=p.ref)                                         # the leaning staff
```

### 5.6 The two lines, and what follows, written out

**"I slide my quarterstaff through the two handles to keep the doors shut."** The staff is worn.

1. The engine finds what the line speaks of: the staff (by "quarterstaff") and offers it as `i1`. The doors are `f1`.
2. The model rules. The careful ruling is: it makes sense, at a cost; one change, `f1` becomes barred, `held_by i1`.
3. The checks pass: the staff is spoken of, the doors are in reach, barred may be held.
4. The roll succeeds. `move` takes the staff off the main hand and leaves it on the ground with position "the
   doors". Row `left`, line "Left at the doors: quarterstaff."
5. The hold is added to the doors. Row `changed`. The narrator is told both facts and writes the passage.
6. On a failed roll nothing moves: the staff is still worn and the doors are open.

**"I lean my quarterstaff beside the doors."** Steps 1 to 4 with one change, `i1` moved to `f1`. No hold is made.
The doors open as before. The staff lies at the doors and can be taken.

**The game is closed and opened.** The position is in the place's record and the hold in the part's. Nothing is
kept in memory `[measured for today's bar and today's position, section 2]`.

**Another character walks to the doors.** `walk_to_part` asks `open_now`, which reads the hold, sees the staff is
still there, and refuses: "The way to the doors is barred. A quarterstaff holds it shut." The row is theirs. Their
own list of things shows the doors' state and the staff, because they are in the place and it can be seen.

**Someone takes the staff.** `pick_up` binds "staff" to the ground entry and calls `move` to the pack. The entry
goes; `released` takes the hold out and adds a row: "No longer barred: the doors." All in that one operation. If
the doors are also blocked by another cause, the row says so instead: "The quarterstaff is free. The way to the
doors is blocked."

**A second cause.** A second staff through the same handles is a second hold; taking one leaves the other. A
blocked state from another act is in `data["now"]`; taking the staff does not touch it.

### 5.7 The second case, unlike the first

"I hang my lantern from the hook at the tunnel's mouth." One change: the tunnel becomes lit, `held_by` the
lantern. The hold's `until` is eight hours on, from the table. The tunnel is lit while the lantern hangs there and
the eight hours last, whichever ends first. A rule built for doors and tested only on doors would be a patch; this
is the case that shows it is not.

---

## 6. What changes in the code

A sketch for the build sheets that follow, not yet a list of exact edits.

| File | What changes |
|---|---|
| `engine/holding.py` | `move` gains `at` and two pairs; new `stands`, `released`, `spoken` |
| `engine/features.py` | New `live`; `now_of`, `obstruction`, `open_now` read it and take the store; `change` leaves holds alone |
| `engine/objects.py` | `take` clears the position, `drop` writes it; `change` calls `released`; `trim` skips a thing that holds (D6) |
| `engine/inventory.py` | `leave_on_ground` takes a position; `ground_items` keeps an entry that holds (D6) |
| `engine/targets.py` | A part's line shows its live states; a thing's line shows where it is; codes for the items the line speaks of; a thing's position joins what a kept ruling is checked against |
| `engine/act.py` | The checks of 5.5 in place of the call at line 598 and the rule at line 624; the applying of 5.5; the call at line 829 by the same check |
| `llm/contracts.py` | `ActChange` gains `held_by`; the grammar offers it |
| `data/rules/features.yaml` | `held: true` on barred and lit |
| `data/rules/moves.yaml`, `data/rules/told.yaml` | The two pairs' rows; the new lines |
| `scenes/inventory_actions.py` | `on_pick_up` moved onto the mover, in the shape of doc 72b, section 5 |
| `engine/act_object_scope.py`, `data/rules/act.yaml` `object_methods` | Deleted, with the two places in `engine/act.py` that read its refusal (lines 599 and 833). A pilot's `scenes/contract_ruling.py` reads it too, and goes at stage 0 |
| About twelve callers of the three reading functions | They pass the store |

`engine/holding.py` and `data/rules/moves.yaml` are not in the tree today. Builds B1 and B3 make them (docs 72a to
72c), and stage 4 comes after those builds.

**Three builds, each with a sheet of its own** `[mine]`: positions and holds with the view (no player sees a
change); `pick_up` on the mover; then the act: what it is shown, `held_by`, the checks, and the verb list out.

**New lines, the owner's to read before they are played:** "Left at {part}: {what}." "Now at {part}: {what}."
"Barred: {what} holds the way shut." "The way to {part} is barred. {What} holds it shut." "No longer barred:
{part}." "{What} is free. The way to {part} is {state}." They are written so that no verb has to agree with a
part's name (the fault in section 2).

---

## 7. Tests the builds will carry

Each row is played, not asserted from reading. The first six are the owner's six lines.

| Row | Shows |
|---|---|
| The slide line with the staff worn | The staff leaves the slot, lies at the doors with its own id, the doors are barred, one hold names it |
| The same, then the game closed and opened | The same answers from the save |
| A second character, in a scene of their own, walks to the doors | Refused, with the reason, in a row of their own |
| The second character takes the staff | The doors open in that operation; the row says so; no hold is left |
| The same with a second staff holding, and again with the doors also blocked | The other cause still shuts the doors, and the line names it |
| The lean line | The staff lies at the doors; no hold; the doors open |
| The slide line with a loose pole from the ground | The same as the first row, for the other kind of thing |
| The lantern | Lit while it hangs and for eight hours at most |
| The placing fails (the thing gone at the second look; the part out of reach) | No hold, nothing shut, the dependent change dropped |
| The roll fails | Nothing moved |
| A ruling that moves a thing the line never speaks of | Dropped, in words that say why |
| The staff broken, hidden or destroyed where it lies; taken by the cap | The doors open; no dead hold |
| The operation that takes the staff is rolled back | The staff is back and the doors are barred again |
| "I heave the doors open", ruling: opened, while a staff holds them | The doors stay barred |
| After every operation in these tests | No hold anywhere fails `stands` |
| The same line typed again after the staff has moved | A new ruling is asked for, not the kept one |
| Six lines today's verb list refuses and six it lets through | What each does under the new check, side by side |

---

## 8. What it does not do

- It does not teach the game what is behind a door (D2). Under (a) a bar is a fact that is kept, met and ended,
  and it keeps nobody out who takes the staff.
- It does not make residents walk to the doors or obey the bar (D7).
- It adds no lock (D3) and no trap. A snare needs a kind of change the game does not have; `ACTS_TODAY.md` says so.
- It does not merge the two kinds of thing (D1). It lets a hold name either.
- It does not let an act take a thing into the hand. Taking is the item action `pick_up`. Whether the reader sends
  "I yank the staff out" there is a question for the live model.
- It moves no kind but `pick_up`.

---

## 9. What paper cannot settle

| Unknown | The check | Needs |
|---|---|---|
| Whether Gemma writes `held_by`, or the longer form, or neither, for lines like the two of the case | A bench outside the game: thirty or so lines that bar, prop, hang, wedge and lean, each ruled several times, counted by which form came back and whether the right thing was named | A window on the owner's card |
| Whether the reader sends "I pull the staff free" to `pick_up` | The same bench, the reader's half | The same |
| How often the model rules a change to a thing the line speaks of but does not act on (D4) | The same bench, with lines that only mention a thing | The same |
| Whether the longer list of things an act may name slows the ruling past its share of the 60 seconds | Timed on the card, with the list at its longest | The same |
| What the new check refuses that an honest player types | The side-by-side row of section 7, then the lines of play that the recordings hold | Nothing: it can be run with the stand-in |

---

## 10. Before this is a build sheet

1. The owner rules on section 4.
2. The facts still missing are gathered by script: the writer that takes an item off a slot; every place a ground
   entry is read or shown; the exact callers of the three reading functions, each with the store it has to hand.
3. The pseudocode is typed out in a scratch copy on top of the rehearsal of B1 to B5 and played, the six lines
   first, on today's code and on the copy, side by side.
4. Each of the three builds gets its own sheet, checked for facts and read by one fresh reader, then frozen.

**The fact check of this draft.** A helper checked sections 2 and 3, and what sections 4 to 6 say of today's
code, against the code and against the scripts' output: 61 statements right, 4 close, 1 wrong, 3 it could not
check. The wrong one was mine: I wrote that the verb list is read in three places, and its refusal is read in two
more. That one, the four close ones and three rows of section 2 that claimed a little more than the scripts did
are corrected in the text above. Its report is `73_first_unfamiliar_action/FC_DRAFT.md`. The text has been edited
since that check, so by the owner's bar it is not yet a text with a clean fact check.
