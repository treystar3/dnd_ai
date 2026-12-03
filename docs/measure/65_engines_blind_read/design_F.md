# Design F

## 1. The idea

For each character, at each moment, the engine builds one list of what is here and what can be done with it. Every rule
publishes its offers into that list, and so does every lasting effect. The model reads the typed line by choosing offers
from the list by code, under a grammar that allows only the codes on the list. The same list is used to check the choice
and to brief the narrator. Everything that lasts is a row in one store. The model does not write state: it chooses from
lists, and it answers narrow questions that have a few named answers.

The thought behind it: if the reading, the check and the telling all work from one list, then a thing that can be named
can be chosen, and what was chosen is what is checked and told.

## 2. What the engine keeps

- **Records:** people (each with a window of memory), places, items, quests, situations and their parts.
- **Ids:** everything that can be named has an id from the moment it exists: people, places, parts of a place, roads, loose
  things, each item in a pack, in a stash or on the ground, situations and their parts, and every lasting effect.
- **One store for everything that lasts.** A row has:

```
holder       the id of the person, thing, part, place or fighter it is on
label        a short free text ("foot caught in a snare"); shown to the narrator, never read by a rule
kind         from a closed list: modifier, blocks, enables, hides, reveals, trigger, need
bears on     tags from a closed list, which rules and offers read: movement, sight, a passage, a named action ...
ways out     up to three, from a closed list of kinds of attempt: force, deftness, wits, persuasion, time ...
how hard     a band from a closed list: easy, even, hard, very hard
ends         from a closed list: when the scene ends, at a game minute, when freed, at a named event
slot         a key; a new row in the same slot on the same holder replaces the old one
placed by    the operation and the character
known to     which characters know it, and how it can be perceived
```

- Fight effects, afflictions, a person's mood, the states of a part of a place and world effects are rows of this same
  store, each family with its own kinds and endings. A row can also carry a fact that no rule owns: its label is free
  text. This summary calls such a row a **hold**.
- **Caps:** a fixed number of rows on one holder and in one place (the numbers are not set). A row ends with its scene
  unless its kind says otherwise.
- Rules read a row by its kind and its tags, never by its label. A fact that no rule and no offer reads is not a row: it
  is kept as a mark, which is text for the narrator only.

## 3. One turn

```
turn(actor, line):

    offers = offers_for(actor)                                # below; built from state, for this character, now
    plan   = MODEL.read(line, offers, the last 3 turns)       # one model call, made before any transaction
             # the answer is held to a grammar built from this list: up to 15 steps, and for each step
             #   words    the part of the line this step stands for
             #   offer    the code of one offer on the list
             #   with     up to 2 more codes from the list: what it is done with, or to whom
             # a code that is not on the list cannot be written
    if the plan is empty:
        the game asks one question, or answers in the world's voice

    # Each step in order, each one its own transaction
    for step in plan.steps:
        offer = offers[step.offer]                            # a code stands for an id; the id is what is kept
        if a step this one needs has failed:
            hold it back; continue
        if the offer is gone as the world now stands:
            bind the step again: one narrow model call, shown the step's words and the list as it now is;
            its answer is a code on that list, or "none", and on "none" the step is held back
        if offer.state is not open:
            refuse in the world's voice, with the offer's own reason; continue
        if not offer.fits(actor, step.with):                  # the aim check, made before anything is charged
            ask one question; continue
        result = operation(offer.rule, actor, ids)            # the rule that published the offer runs it;
        record(result)                                        # inside the transaction its writes are compared
                                                              # with what that rule may change

    tell(record, the names on the list)                       # section 6
    world_moves()
```

A line typed in a fight, at an open question or beside a companion takes this same path. A fight publishes its moves as
offers, an open question publishes its answers, and a companion publishes what can be asked of them.

```
offers_for(actor):
    for each thing this character can perceive or knows of:
            people here, parts of this place, things here and carried, ways out, places known, wares, abilities,
            situations and their parts, rows of the store this character knows
        for each rule that owns something about that thing:
            the rule publishes its offers for it, each with
                code     short, for this one call; it stands for the thing's id
                what     a few words: "take", "buy for 12 copper", "block", "free from the snare, by force"
                aim      who or what it may be aimed at (a healing song: an ally, never a foe)
                state    open | blocked, with the reason | in sight but out of reach
    and the general offers:
        say something to a person; look closer at a thing; something else, aimed at up to 3 codes
    order    kept the same from turn to turn, so that most of the prompt can be reused from the cache
    size     a few dozen entries in a bare place; 200 or more where many places, wares and abilities are in reach;
             about 15 tokens an entry
```

What is on the list is decided by the state alone, not by the wording of the line.

## 4. A line nobody planned for, and freeing a hold

```
something_else(actor, step, targets):                         # the reader chose "something else" and its codes
    a1 = MODEL.narrow(step.words, targets)                    # one short call
         # the answers are a closed list:
         #   the kind of attempt: force, deftness, wits, persuasion, patience ...
         #   "this does not act on it"
         #   "this only says it happened"
    if a1 is one of the last two:
        no roll; it is told as such in the world's voice
    how_hard = the band of the row it acts on, when it acts on a row;
               otherwise a default from a data table, by kind of attempt and kind of target
    roll                                                      # full, partial or failed;
                                                              # a failure costs time or the thing relied on
    if it worked, in full or in part:
        a2 = MODEL.narrow(step.words, the result)             # one short call
             # every answer comes from a closed list: kind, bears on, ways out, how hard, ends; or "nothing lasts"
        engine checks: the holder is in reach; it is not a fact a rule owns; the cap; the slot
        write one row; its label is the step's own words
    # the answers are kept with the act, so the model is not asked twice; the die is rolled each time
```

```
free(actor, step, row):
    # the row published one offer for each of its ways out ("free from the snare, by force"), and one "another way"
    if the reader chose one of the row's own ways:
        way = that way                                        # no model call
    else:
        way = MODEL.narrow(step.words, row.label, row.ways_out)
              # answers: one of the row's ways | another way that could work |
              #          "this does not act on it" | "this only says it happened"
    the check and the size of the effect = set by the engine, from the way and the row's band
    roll
    on success: end the row, recording who freed it and how
```

## 5. How an effect lasts, and who reads it

A row stays in the store until its ending comes. While it lasts:

- it publishes its offers into the list of every character who knows it, with the row's id behind the code;
- rules read it by kind and tags: a row that blocks a passage makes the offer to go that way show as blocked, with the
  row's label as the reason; a row on a fighter is read by the fight as a fight effect of the matching family;
- the narrator is told it, under its holder, for the viewers who can perceive it.

## 6. The telling, and what the model is asked in a turn

The narrator is given the names it may use (from the list) and the record of what changed and what did not. After its
prose it lists any new name it used. The engine gives each new name an id as scenery with no weight, so that it is on the
next turn's list, or sends the passage back once. The narrator cannot make anything that has weight.

- The reader: 1 call. Its prompt is its instructions and the list (about 1,000 to 5,000 tokens by the size of the list).
  Its answer is short: words and codes.
- Narrow questions: 0 to 2 short calls, on a turn that improvises, places a row or frees one.
- A person's reply when one is spoken to: 0 or 1.
- The narrator: 1, and 1 more if the passage is sent back. Its answer is a little longer, for the list of new names.

A typical turn is 2 to 5 calls, and one more if the reader has to choose in two steps (section 9). A line of many steps
takes more, where steps improvise. The line is read once: the checks on a reading are the grammar, the offer's own state
and the aim check.

## 7. Several players

The list is built for one viewer, so a row a character does not know is not on that character's list. Every row says who
holds it, who placed it and who knows it. The engine keeps the whole row; a character who does not know it is given only
what can be perceived. The acting player's own card answers the model calls, the host commits, and the model's answers are
recorded in the operation. One character acts at a time; the host orders the commits.

## 8. Adding something new

- A new kind of action needs: a rule; the offers it publishes (what each does, what it may be aimed at, when it is open);
  its check; and what it may write. Each rule is written in this form.
- A new kind of lasting effect needs nothing new when the closed lists of kinds, tags and endings cover it. A new kind,
  tag or ending needs an entry in its list and, in each rule that should read it, the code that reads it.
- A new kind of scene (a fight, a road stop) publishes its offers into the same list.

## 9. What the design cannot do or leaves open

- The reader has to pick the right codes from one list that can pass 200 entries. Whether a model of this size can do
  that is not known. If it cannot, the choice has to be made in two steps (a family of offers first, then within it).
- The model can choose a wrong offer from a right list. The aim check catches only what an offer's aim rules out.
- Whether an improvised method works is the model's judgment, given as its answer to a narrow question. Nothing checks
  that answer.
- How hard an improvised attempt is comes from a band or a table, not from the particular thing: two things of one kind
  are equally hard unless a row says otherwise.
- An improvised act leaves at most one row. It cannot make a new thing, and several changes at once need offers that
  rules have published.
- Each rule has to be written to publish its offers, their aims and what it may write. An offer no rule publishes can be
  reached only as "something else".
- Building the list takes engine time every turn, and the grammar grows with the list. How long a prompt and a grammar
  of 200 or more codes take on the smallest card is not known. The cache is reused only while the list's order holds
  from one turn to the next.
- The narrator has to list the names it adds. A thing it names and does not list is unknown to the engine, and nothing
  in the design detects that.
