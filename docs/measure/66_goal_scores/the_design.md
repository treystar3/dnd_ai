# The design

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
  things, each item, situations and their parts, and every lasting effect.
- **One way of holding things.** A thing is in exactly one place: with a character, in a place, on a part of a place, with
  a person, or inside another thing. One set of verbs works on all of them: take, drop, give, show, put on or in, store.
- **Three kinds of thing,** set by the data:

```
the game's own goods   whatever the data lists (gear, goods, kit, coin, herbs, materials). They have numbers. They come
                       only from the engine's own tables: a keeper's stock, a find the engine rolled, a body's loot,
                       what grows here, a listed yield, a recipe
crude goods            a poor version of one family of goods, made or taken by an improvised act from real things:
                       a branch as a club, braided reeds as poor cord. The data gives each family that allows one a
                       single crude grade, with numbers the engine sets. The player's words are its name
trifles                everything else: a name and a size, no price, no stats. Kept, shown, given, left
```

- A thing keeps where it first came from (found at, a piece of, made from, a copy of; the ids of its sources; who; when),
  written by the engine. A thing may carry words: the player's own words for a note, or its source's words for a copy.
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
- **A mark** is words on a thing or a place (initials cut in a table, a map drawn in the dirt). It cannot be carried. It is
  text for the narrator only; no rule reads it.
- **Caps:** a fixed number of rows on one holder and in one place; trifles lying in a place are capped and the oldest
  fade; a character carries at most 8 trifles. A row ends with its scene unless its kind says otherwise.
- Rules read a row by its kind and its tags, never by its label.

## 3. One turn

```
turn(actor, line):

    offers = offers_for(actor)                                # below; built from state, for this character, now
    plan   = MODEL.read(line, offers, the last 3 turns)       # one model call, made before any transaction
             # the answer is held to a grammar built from this list: up to 15 steps, and for each step
             #   words    the part of the line this step stands for
             #   offer    the code of one offer on the list
             #   with     up to 2 more codes: from the list, or "the thing step N leaves"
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

    tell(record, the names on the list)                       # section 7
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
        say something to a person; look closer at a thing; take or gather something, aimed at a code;
        something else, aimed at up to 3 codes
    order    kept the same from turn to turn, so that most of the prompt can be reused from the cache
    size     a few dozen entries in a bare place; 200 or more where many places, wares and abilities are in reach;
             about 15 tokens an entry
```

What is on the list is decided by the state alone, not by the wording of the line.

## 4. Taking a thing the engine does not hold

```
what_is_it(the player's words for the thing, what it would come from, the kind of place):
    # one short model call, asked once per thing and place, and kept: a no included
    #   family     one family of the game's goods, read from the data, or none
    #   taking it  freely | with effort (and which kind of attempt) | cannot: fixed or too big |
    #              cannot: nothing like it is here

take(actor, the thing):
    the engine holds it                          -> the rule for it
    it is on a person or a body, or a keeper's   -> the rules for loot, asking and theft
    it cannot be taken                           -> refused, with that reason
    family is none                               -> a trifle
    family is one of the game's goods:
        the data's own rule can supply it here   -> that rule decides (forage, a find, a yield, stock)
        it cannot, and it is a piece taken from something real, and the family has a crude grade
                                                 -> a crude good
        it cannot, and the family is coin        -> "none here"
        otherwise                                -> a trifle, and the narrator is told it is no use as that good
    with effort                                  -> rolled first, as any attempt
```

A single thing moves: it is that thing, now with the actor. A piece, or one of many, is a new thing; its source stays.

## 5. A line nobody planned for, and freeing a hold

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
        a2 = MODEL.narrow(step.words, the result)             # one short call; every answer from a closed list
             #   nothing            and anything picked up for the act was used up in it
             #   a lasting effect   one row: kind, bears on, ways out, how hard, ends
             #   a mark             words on a thing or a place
             #   a thing            made from up to 3 codes (used up | kept), family or none,
             #                      ends up in hand | here | on or in a code, size, a name of a few words
        engine checks: the holder is in reach; it is not a fact a rule owns; the cap; the slot
        a made thing is a recipe's good if the character has the recipe; else a crude good where its family
        has a crude grade; else a trifle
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

## 6. How an effect lasts, and who reads it

A row stays in the store until its ending comes. While it lasts:

- it publishes its offers into the list of every character who knows it, with the row's id behind the code;
- rules read it by kind and tags: a row that blocks a passage makes the offer to go that way show as blocked, with the
  row's label as the reason; a row on a fighter is read by the fight as a fight effect of the matching family;
- the narrator is told it, under its holder, for the viewers who can perceive it.

A thing that was taken or made is on the list of whoever holds it or can see it. A person who is shown or given a thing
is told its name, where it came from and what it says.

## 7. The telling, and what the model is asked in a turn

The narrator is given the names it may use (from the list) and the record of what changed, what was taken or made or
used up, and what was not. After its prose it lists any new name it used. The engine gives each new name an id as
scenery with no weight, so that it is on the next turn's list, or sends the passage back once. The narrator cannot make
anything that has weight.

- The reader: 1 call. Its prompt is its instructions and the list (about 1,000 to 5,000 tokens by the size of the list).
  Its answer is short: words and codes.
- Narrow questions: 0 to 2 short calls, on a turn that improvises, places a row, frees one, or reaches for a thing the
  engine does not hold.
- A person's reply when one is spoken to: 0 or 1.
- The narrator: 1, and 1 more if the passage is sent back.

A typical turn is 2 to 5 calls. A line of many steps takes more, where steps improvise. The line is read once: the checks
on a reading are the grammar, the offer's own state and the aim check.

## 8. Several players

The list is built for one viewer, so a row a character does not know is not on that character's list. Every row says who
holds it, who placed it and who knows it; every thing says who holds it and who took or made it. The engine keeps the
whole row; a character who does not know it is given only what can be perceived. The answer to "what is it?" is kept for
the place, so it is the same for every player. The acting player's own card answers the model calls, the host commits,
and the model's answers are recorded in the operation. One character acts at a time; the host orders the commits.

## 9. Adding something new

- A new kind of action needs: a rule; the offers it publishes (what each does, what it may be aimed at, when it is open);
  its check; and what it may write. Each rule is written in this form.
- A new kind of lasting effect needs nothing new when the closed lists of kinds, tags and endings cover it. A new kind,
  tag or ending needs an entry in its list and, in each rule that should read it, the code that reads it.
- A new kind of scene (a fight, a road stop) publishes its offers into the same list.
- A new family of crude goods needs one row in the data.

## 10. What the design leaves open

- The reader has to pick the right codes from one list that can pass 200 entries. If the model cannot do that, the choice
  has to be made in two steps (a family of offers first, then within it).
- The model can choose a wrong offer from a right list. The aim check catches only what an offer's aim rules out.
- The answers to the narrow questions are taken as given. Nothing checks them.
- How hard an improvised attempt is comes from a band or a table, not from the particular idea.
- An improvised act leaves at most one row, one mark or one thing.
- An effect that fits none of the closed kinds is a mark, with no weight.
- What counts as "in reach" for the list is not defined, and the list grows with what the character knows.
- The narrator has to list the names it adds; a name it uses and does not list is unknown to the engine. When a thing
  the narrator invented is first classed (as the passage is written, or when the player reaches for it) is not settled.
- A party acting together, credit shared between helpers, and what a shared passage may tell each player are not designed.
- A gift promised in a person's speech, taking what is someone's, and what a substance does are not covered.
