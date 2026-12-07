# Design D

## 1. The idea

A closed set of about forty kinds of action, each with its own hand-written rule. One model call reads the typed line into
steps: it picks each step's kind from the set and names, in words, what the step acts on. A line that fits no kind is the
kind "other" and goes to one open ruling. There the model says whether the act works and which changes follow, choosing
each change from a fixed list of names, and the engine checks every change before it is written.

The thought behind it: a rule that a person wrote and tested can be trusted, so the model's part is kept to choosing among
such rules, and the open ruling's vocabulary is closed so that the engine can check all of it.

## 2. What the engine keeps

- **Records:** people (each with a window of memory), places, items, quests, situations and their parts.
- **Objects with an id and a state:** the parts of a place (unseen, known, explored, changed, gone) and loose things made
  in play (here, broken, hidden, destroyed, carried, gone).
- **Items** in a pack, in a stash and on the ground are shown to the reader by their words only, and a step is bound to one
  by matching words.
- **A road stop** is kept in the travelling character's own record. A person met there is an ordinary person record, who
  goes when the character walks on.
- **Lasting effects** are kept in separate stores. Each has its own shape, its own writer and its own readers:

```
fight effects         a table of kinds; each has a family, an expiry and a stacking rule
states of a part      lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled, marked; each with hours
a situation's parts   that situation's own states (wary, hostile, flees, joins, lifted ...)
world effects         a road closed, danger, prices; each with an end time
a person's mood       with a cause and a clock; and the beliefs a person holds
afflictions           burning, poisoned, bleeding (in a fight)
marks                 a place keeps its most recent dozen marks; each is one short line of text
```

- **A mark** is the home for a lasting fact that fits none of the other stores. The narrator is shown a place's marks. The
  reader is not. No rule reads a mark as state.

## 3. One turn

```
turn(actor, line):

    # A. Lines that are taken before the reader
    if the world asked this character a question last turn:
        if the line answers it:   return answer_rule[question.kind](actor, line)    # each kind of question has its rule
        if the line is a deed of the player's own, or a bare command: the question is let go; read on as a new line
        # a question the audit asked (below) is answered by the reader, which reads the old line and the new one together
    if actor is in a fight:
        move = MODEL.read_fight_line(line, zones, foes)       # the fight's own reader; its answer is one move
        return fight.round(actor, move)
    for claimer in [an errand, a trial, the party, camp, the teacher, a spell book, hiring, a farewell, leaving]:
        if claimer.claims(actor, line):                       # 13 claimers in a fixed order (the teacher and hiring
            return claimer.handle(actor, line)                # come up more than once). Each has its own test: the
                                                              # teacher and hiring by who the line addresses and
                                                              # tests of its words; an errand, a trial, a spell book,
                                                              # a farewell and leaving by tests of its words; camp
                                                              # and the party by a small model call

    # B. The reader: one model call, made before any transaction
    lists = lists_for(actor, line)                            # below
    plan  = MODEL.read(line, the kinds, lists, the last 3 turns)
            # the answer is held to a grammar: a list of steps, and for each step
            #   kind      a closed choice: move, look, search, talk, buy, sell, use, pick_up, give, equip, craft,
            #             attack, steal, unlock, wait ... other
            #   slots     free text: target, destination, ware, item, ability, how many, how long, what is said,
            #             whether force is used, a mark to leave
            #   summary   the step in the model's own words
            # the first 15 steps are taken; the player is told of any left undone
    # two scenes swap the shape of the answer: a creature in view or on its trail, a traveler in need at a road stop
    plan = repair(plan)                                       # engine rules that correct known reading errors
    plan = audit(plan, line)                                  # below
    if no plan stands:
        the line is not taken; the world asks the player one question, or says so in its own voice

    # C. Each step in order, each one its own transaction
    for step in plan.steps:
        things = bind(step.slots, lists)                      # by id where the list gave one; otherwise by matching names
        rule   = on_<step.kind>                               # a hand-written rule for each kind; "other" goes to open_ruling
        result = operation(rule, actor, step, things)         # the rule's own checks, dice, time cost and writes
        record(result)
        if the step failed and its kind is one the rest of a line leans on (a move, a purchase, a pick-up, an attack ...):
            the rest of the line is not done, and the narrator is told so
        # after a failed look, use, wait or "other" the next step runs; the link is by kind, not from step to step

    tell(record)                                              # the shared telling
    world_moves()
```

```
audit(plan, line):
    runs only on a flagged plan. The engine flags: two or more steps; any step of the kind "other"; words about
    money or force that the plan does not account for; a verb no step covers; a step that cannot happen
    (the flags are engine tests of the plan and of the line's words)
    call 1: the model says in one sentence what the player wants
    call 2: the model says whether the plan matches that
    if not: the reader is asked again, up to twice
    if it does not hold after that: one more call writes a question to the player, and the turn ends on that question
```

```
lists_for(actor, line):
    people here              all, with ids
    people met elsewhere     at most 8: those the line names, then a few nearest in meaning
    places                   always: this town and what is in it, the ways out, any the line names, the nearest of any
                             kind the line names. The rest are cut so the list comes to about thirty, a few of them
                             chosen as nearest in meaning
    parts of this place      those known and in sight, with ids (none on a road or in a dungeon)
    wares, abilities, pack, stash, recipes, who buys what
                             each of these lists goes in whole when it is short (a handful of entries), or when the
                             line is about that kind of thing: a meaning score against one sentence, or a longer word
                             shared with an entry. Otherwise the list is left out, and the reader is
                             told it may still name such a thing as the player did; it is then matched by name
    things on the ground     as text, without ids (a loose thing that a mark already tells of is left out)
    the board (where its clerk is), contracts held, key items
    never listed             objects held in the hand; roads as roads; situations; marks
# "nearest in meaning" is a score from the embedder, with a floor
```

## 4. A line nobody planned for

```
open_ruling(actor, step):                                     # the kind "other"
    targets = what is in reach, as numbered codes: people (p1 ...), companions (c1 ...), parts of the place (f1 ...),
              loose things here or carried (o1 ...), roads (r1 ...), situations and their parts (s1, s1.2 ...)
    if a ruling for this same act was kept: use it            # the model is not asked twice; the die is rolled each time
    ruling = MODEL.rule(step's words, targets, the change names, the character's gear, pack and abilities,
                        the last passage, the steps of this line already refused)
             # one wide answer:
             #   works     yes | at a cost | no, with why, and what could be tried instead
             #   check     which test, and how hard: easy, fair, hard, beyond
             #   uses      up to 4 codes: what the act is done with
             #   changes   up to 8, each {a code, a change name, what brings it about}
             #   needs     up to 2 things the act needs that are not here: a part of the place, a way onward,
             #             a person, a thing
             #   fail      what failure costs: time, noise, being noticed, being left in plain view, a little health,
             #             the thing relied on breaking
    for change in ruling.changes:
        keep it only if the target exists, is in reach, the name is allowed for that kind of target,
        and any earlier change it leans on was kept
    make what is needed: a part, a way, a person or a thing, each through the rule that owns it
        # ordinary kit such as rope must be carried, never conjured
    roll the check, if one is named
    apply the changes that stand, each through the rule that owns that state
        # on a partial result only a part's state is kept, for a shorter time
    if nothing in the ruling maps to a change:
        a private act (a sound, a gesture, a look) is told, with nothing lasting
        any other act: "could not be settled; nothing was spent or moved"
```

The change names, about 30 in all:

```
a part of the place    one of its ten states, with hours; or its access open or closed
a loose thing          broken, mended, found, destroyed, hidden, moved to a part of the place
a person               believes, doubts, warmer, colder, afraid, angry, grateful (never a companion)
a situation's part     that situation's own names
```

The open ruling has no change name for: the items in a pack or coin; a character's own numbers or abilities; a companion;
the map. It cannot start a fight. It cannot act on anything that is not in the numbered list for that place.

## 5. How an effect lasts

A change goes into the store its name belongs to: a part's state with its hours, a thing's state, a person's mood with its
clock, a belief. Each store is read by the rules written for it, and each has its own cap or clock. A step may also leave
a mark on the place: one line of text, shown to the narrator on later turns, read by no rule as state.

## 6. What the model is asked in a turn

- The reader: 1 call. Its prompt is long (the instructions, the kinds and the lists, about 4,000 tokens) and most of it is
  reused from the cache between turns. Its answer also carries a summary, any speech and counts for each step.
- The audit: none on a plain line of one step; 2 to 5 on a flagged line. Every line with an "other" step is flagged.
- The step's own call where its rule needs one (a person's reply, the open ruling): 0 to 2.
- The narrator: 1, and 1 more if the passage is sent back.

A typical turn is 4 to 7 calls. A line of many steps takes more, where steps need calls of their own.

## 7. Several players

Rules take the acting character's id. A scene has one acting character at a time. The reader's lists are built for the
acting character. What a person remembers of a character is kept under that character's id. A road stop belongs to the
character who is travelling.

## 8. Adding something new

- A new kind of action needs: an entry in the table of kinds, its description for the reader, its slots, its hand-written
  rule, and any list it needs added to the reader's request.
- A new kind of lasting effect needs: a new change name, a store or a field for it, and each rule that should read it.
- A new kind of scene that needs its own reading (as the fight and the road stop have) needs its own claimer or its own
  shape of answer.

## 9. What the design cannot do or leaves open

- A thing the reader was not shown can only be named in the player's own words and matched by name afterwards. An object
  held in the hand, a road as a road and a situation are never shown to the reader.
- Whether a list is shown rests on a meaning score or on a shared word.
- A line typed in a fight or taken by a claimer does not pass through the reader. Most claimers decide by tests of the
  line's words.
- The open ruling can use only the listed change names, on the listed kinds of target.
- An act whose result no change name fits is not settled, unless it is a private act, which is told with nothing lasting.
- A lasting fact that fits no store is a mark, which no rule reads as state.
