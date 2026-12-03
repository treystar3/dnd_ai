# Design N

## 1. The idea

A closed set of about forty kinds of action, each with its own hand-written rule, and one open ruling for a line that fits
no kind. Beside them, **holds**. A hold is a fact that no rule owns ("pinned under a fallen beam", "a rope tied to the low
branch"), kept on a person or a thing, with a weight chosen from a small menu. A hold ends when it is **freed**: the
player's attempt, in the player's own words, is judged by one narrow question to the model, rolled, and checked.

The thought behind it: a rule that a person wrote and tested is trusted for the state it owns, and a fact no rule owns
gets a small, bounded home of its own, so that a new kind of creativity needs no new typed effect. Rules that own a
state come first: if a rule owns the state (health, coin, where an item is, a door open or shut), the change goes through
that rule and no hold is made.

## 2. What the engine keeps

- **Records:** people (each with a window of memory), places, items, quests, situations and their parts.
- **Objects with an id and a state:** the parts of a place and loose things made in play.
- **Items** in a pack, in a stash and on the ground are shown to the reader by their words only, and a step is bound to one
  by matching words.
- **A road stop** is kept in the travelling character's own record. A person met there is an ordinary person record, who
  goes when the character walks on.
- **Lasting effects that a rule owns** are kept in separate stores, each with its own shape, writer and readers: fight
  effects; the states of a part of a place (lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled,
  marked; each with hours); a situation's parts; world effects with an end time; a person's mood with a cause and a
  clock; afflictions.
- **Marks:** a place keeps its most recent dozen marks, each one short line of text. The narrator is shown them. The reader
  is not. No rule reads a mark as state.
- **Holds,** for the lasting facts no rule owns. A hold has:

```
id            stable
holder        the person, creature, thing, part of a place or scene it is on, by id; if its holder is unmade, it dies
text          a short plain phrase, written by the model: "winded and wary of you", "pinned under a fallen beam"
weight        one or more entries from a fixed menu in data (below); never a free number
perceptible   who can perceive it: anyone present, only on inspection, only the holder
source        the operation, the character and the attempt that made it
lasts         until removed, until a time, or until an event
```

The weight menu:

```
modifier        a bounded bonus or penalty to named kinds of check, for or against the holder
blocks          one named kind of action is impossible for the holder, or against it, while the hold lasts
enables         one kind of action becomes possible that the rules otherwise refuse
hides, reveals  changes what perception reports
trigger         fires on an event from a fixed list: opened, closed, entered, left, picked up, put down, attacked,
                spoken to, a time reached. It has a subject, a guard, an effect from a small list, and once or repeating
need            a situation that wants resolving, read by the rule that owns it (a traveler in need on the road)
```

A hold never states what a rule owns. A hold whose weights nothing reads is allowed as description only.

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
            #             attack, steal, unlock, wait ... other; and two general kinds:
            #             overcome (free a hold) and create an advantage (place one)
            #   slots     free text: target, destination, ware, item, ability, how many, how long, what is said,
            #             whether force is used; for an overcome, the player's own words for the method, and
            #             whether it is plain help or an unusual method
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
        if step.kind is overcome:
            result = free(actor, step, hold)                  # section 4
        else:
            rule   = on_<step.kind>                           # a hand-written rule for each kind; "other" and
            result = operation(rule, actor, step, things)     # "create an advantage" go to open_ruling
        fire_triggers(result.events)                          # section 5
        record(result)
        if the step failed and its kind is one the rest of a line leans on (a move, a purchase, a pick-up, an attack ...):
            the rest of the line is not done, and the narrator is told so
        # after a failed look, use, wait or "other" the next step runs; the link is by kind, not from step to step

    tell(record, the holds this viewer can perceive)          # the shared telling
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
    holds                    every hold this character can perceive: its text, its holder, what it enables
    never listed             objects held in the hand; roads as roads; situations; marks
# "nearest in meaning" is a score from the embedder, with a floor
```

## 4. A line nobody planned for, placing a hold, and freeing one

```
open_ruling(actor, step):                                     # the kinds "other" and "create an advantage"
    targets = what is in reach, as numbered codes: people, companions, parts of the place, loose things here or
              carried, roads, situations and their parts
    if a ruling for this same act was kept: use it            # the model is not asked twice; the die is rolled each time
    ruling = MODEL.rule(step's words, targets, the change names, the weight menu, the character's gear, pack and
                        abilities, the last passage, the steps of this line already refused)
             # one wide answer:
             #   works     yes | at a cost | no, with why, and what could be tried instead
             #   check     which test, and how hard: easy, fair, hard, beyond
             #   changes   up to 8, each {a code, a change name from a fixed list of about 30}: a part's state, a loose
             #             thing broken, mended, found, hidden or moved, a person's belief or feeling
             #   uses      up to 4 codes: what the act is done with
             #   needs     up to 2 things the act needs that are not here: a part of the place, a way onward,
             #             a person, a thing (ordinary kit such as rope must be carried, never conjured)
             #   fail      what failure costs: time, noise, being noticed, being left in plain view, a little health,
             #             the thing relied on breaking
             #   holds     to add: {text, the holder's code, weights from the menu, lasts}
    the engine keeps a change only if its target exists, is in reach, and the name is allowed for that kind of target
    the engine keeps a hold only if:
        the holder is present and in reach; every weight is on the menu and within the band its entry sets;
        the attempt is resolved by the engine's own check and can fail;
        nothing in it states what a rule owns; it does not contradict a hold that stands, unless it removes that hold;
        its holder is not another player's character
    roll the check, if one is named; apply what stands, each change through the rule that owns that state
    if nothing in the ruling maps to a change or a hold:
        a private act (a sound, a gesture, a look) is told, with nothing lasting
        any other act: "could not be settled; nothing was spent or moved"
```

The open ruling has no change name for: the items in a pack or coin; a character's own numbers or abilities; a companion;
the map. It cannot start a fight. It cannot act on anything that is not in the numbered list for that place.

The engine's own events place holds too: a road event places a need on a traveler, with its text written by the model.

```
free(actor, step, hold):
    # hold = the hold the step names, among those this character perceives on the step's target
    the step must name the holder and carry a run of the player's own words for the method
    verdict = MODEL.narrow(the typed line, the hold, its holder, the scene, what the character has to hand)
              # one short call, asked before any die, with no transaction open
              # answer: a quote from the line, and yes or no: does this attempt act to relieve the hold
    if verdict is no, or the quote is not a run of the player's own words:
        no relief and no die; time is spent; the attempt is told as it was, and the hold stands
        # this call can only withhold
    if the reader marked the method as plain help and the place has a default check (strength, at a road stop):
        check = that default
    else:
        check = from the open ruling, which is told the hold and may answer only: this removes it, the check, how hard
    roll
    on success:
        remove the hold, recording its cause: this character's attempt
        inside the transaction, compare the writes with what is allowed: this hold removed, what its removal
        earns paid out (a rescue's reward), and nothing else
        credit goes to each character whose own attempt helped remove it, and to no one standing by
```

## 5. How an effect lasts, and who reads it

```
the fight       reads blocks and modifier on a fighter
the road        reads need, and the cause of its removal, to settle a rescue and to credit it
perception      reads hides, reveals and perceptible
the reader      is shown the holds this character can perceive
the narrator    is told the holds this viewer can perceive, and the exact outcome of this turn

on an event E on a subject S:
    for each hold on S with a trigger weight for E whose guard holds (the hold is still on the same thing):
        run its effect through the rule that owns it: add or remove a hold, move an item, make something perceptible
        the event, the effect, and the using up of a one-shot trigger commit together
```

A hold lasts until it is freed, until its time, or until its event. Removal records its cause: an attempt by a named
character, a rule's change, a trigger, time, or cleanup. Only an attempt earns credit. An action that takes time can be
interrupted by a threat that is present; what was done so far becomes a hold ("grass doll, half-made").

## 6. What the model is asked in a turn

- The reader: 1 call, with a long prompt (about 4,000 tokens) mostly reused from the cache between turns.
- The audit: none on a plain line of one step; 2 to 5 on a flagged line. Every line with an "other" step is flagged.
- The step's own call where its rule needs one (a person's reply, the open ruling): 0 to 2.
- The narrow question, on a turn that tries to free a hold: 1 short call (a few hundred tokens in, a few dozen out),
  and the open ruling as well when the method is unusual or the place has no default check.
- The narrator: 1, and 1 more if the passage is sent back.

A typical turn is 4 to 7 calls, and one more when a hold is being freed. A line of many steps takes more, where steps
need calls of their own. Keeping a hold and reading one cost no call.

## 7. Several players

Rules take the acting character's id. A scene has one acting character at a time. The reader's lists are built for the
acting character. What a person remembers of a character is kept under that character's id. A road stop belongs to the
character who is travelling.

A hold says who can perceive it, and three kinds of knowing are kept apart: the fact itself (the thimble is on the
floor), who perceived the event (only those present when it fell), and who knows the cause. When two characters try the
same hold, the host orders the commits and the second attempt checks again, inside its transaction, that the hold
stands. A character may put a hold on themselves but not on another player's character.

## 8. Adding something new

- A new unplanned effect needs nothing new when a weight on the menu covers it.
- A new weight needs a menu entry and, in each rule that should read it, the code that reads it.
- A new kind of place that carries holds shows its holds to the reader, binds an attempt to them, and checks its own
  writes when one is removed.
- A new kind of action needs: an entry in the table of kinds, its description for the reader, its slots, its hand-written
  rule, and any list it needs added to the reader's request.

## 9. What the design cannot do or leaves open

- A thing the reader was not shown can only be named in the player's own words and matched by name afterwards. An object
  held in the hand, a road as a road and a situation are never shown to the reader. A hold is one more thing the reader
  has to reach.
- Whether a list is shown rests on a meaning score or on a shared word.
- A line typed in a fight or taken by a claimer does not pass through the reader. Most claimers decide by tests of the
  line's words.
- The model writes a hold's text and proposes its weights inside the same wide answer that settles whether the act works.
- Whether an attempt frees a hold is a yes or no from the model on the player's words.
- Weights are read only by the rules written to read them (the fight, the road, perception). A rule that was not written
  to read holds does not see them.
- How strong a modifier may be, how long a hold lasts by default, and how many holds one holder or one place may carry are
  not set.
