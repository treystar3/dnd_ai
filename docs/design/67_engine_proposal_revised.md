# 67. The proposed engine, revised

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner. Third draft, corrected after two newcomers' readings,
and patched on 2026-12-03 after a third pair of readers who had the code open (section 20.4), and again after a
fourth (section 20.5).**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What this draft is for.**
1. The points I agreed with in the review you gave me on 2026-12-02 are folded in. Section 19 lists each one.
2. It is written to be built from: every mechanism is given in pseudocode, section 14 walks six cases through it, and
   appendix A gives the shape of every data table.
3. Every part says how it fits several players, as you asked on 2026-12-02 (section 0.6).

**It is not there yet on point 2.** Two readers who knew nothing of the project each tried to build from it. The second
said a newcomer still could not build the first four steps from this file alone. Section 20 says what they found, what
was corrected, and what I think that means. A third pair, reading it with docs 68 and 69 and the code, judged it "a sound
direction, but not yet a guide anyone could build from". I agree. **Read it as the direction. Where docs 68 and 69
differ from it, they are the later word** (section 16.1).

**Marks.** `[owner]` your own words or ruling. `[measured]` read by me in the code or a record. `[checker]` found by a
helper; I did not open those lines myself. `[review]` from the review of 2026-12-02. `[reader 1]`, `[reader 2]` found by
the newcomers of section 20. `[pair 3]` found by the third pair. Everything not marked is my own design or judgment.

---

## 0. Read this first

### 0.1 The game, for someone new

Meravia is a text role-playing game. The player types what their character does, in their own words. Two programs answer.

- **The engine** is ordinary code. It holds the world (people, places, things, coin, time) and it decides every number and
  every change.
- **The model** is a language model running on the player's own graphics card. It reads the typed line, answers a few
  closed questions, and writes the story text. It never sets a number and never changes the world itself.

The model is Gemma 4 12B, served by llama-server `[measured: CLAUDE.md]`. That server can hold an answer to a
**grammar**: an exact description of which texts are allowed, so that the model cannot write anything else. This design
leans on that everywhere.

**The problem this design answers.** In recorded play the commonest fault was not that the model misunderstood. It was
that the model understood, and the understanding was lost before the engine acted; or that the page told something the
world did not keep. Two examples:
- A player pocketed a tuft of fleece to show a shepherd. The page said she tucked it away. The engine kept nothing, so
  she could never show it `[measured: scenes/inventory_actions.py, the last branch of on_pick_up]`.
- A player tried to knock a dagger from a foe's hand. The engine turned the act into five points of damage, and the page
  said the dagger flew away while the foe went on using it `[review; I read the trace it cites]`.

**The rewrite already under way.** `[owner]` "A hold is a fact no existing rule owns, kept on a person or thing. Freeing
a hold is the player's attempt, judged, rolled and checked." It is built so far as feature c210, for one kind of hold at
one kind of place. In this document a hold is a row of the general store (section 1.3), and freeing one is section 8.
This design is where I think that work should go; it does not replace it.

### 0.2 The limits every part must keep `[owner]`

- The engine decides every number and every change of state.
- The model is Gemma 4 12B on the player's own card. The least card is an RTX 3060 with 12 GB. The longest turn has 60
  seconds of model time.
- Several players at once is a goal, and every part must be ready for it now (section 0.6).
- No patch for a single scenario: build what covers every case of its kind.
- No regular expression and no word list may decide what a line means.
- A line may ask for up to 15 actions.
- No length limit on the narrator or on people's speech. The dash character never appears in story text.

### 0.3 Words used here

| Word | Meaning |
|---|---|
| record | Anything in the world that can be named: a person, a place, a thing. It has an id. |
| character | A person record that a player controls. |
| rule | The code for one way of acting: move, buy, give, attack. |
| offer | One way of acting that a rule makes available to one character right now. |
| slot | A blank in an offer that says what it acts on: which person, which thing. |
| term | Something the player set on an act: how many, a price limit. |
| step | One action out of a typed line. A line is read into a plan of steps. |
| operation | One rule carried out as one all-or-nothing change to the world. |
| row | One entry in the turn's record: what a step did, or why it did not. |
| effect | Something that lasts: bleeding, pinned under a beam, wedged shut. |
| tag | A word from one closed list that says what a thing or an effect is like: sharp, heavy, wedged shut. |
| hold | An effect that no existing rule owns, with a label in free words. |
| seat | One job the model has: the reader, the judge, the narrator. |
| passage | The story text the player reads. |
| brief | The facts the narrator is given to write from. |
| band | How hard something is, one of five steps. The engine turns it into a number. |
| tier | How well a rolled attempt went: fail, weak, success or strong. |
| host | In a game of several players, the one machine that holds the world and makes every change to it. |

### 0.4 How to read the pseudocode

- It is written like Python but it is not Python. A name that is not defined, such as `place_of(actor)`, does what it says.
- `actor` is always the id of the character who is acting. A viewer is a character a view is built for.
- `MODEL.x(...)` is a call to the language model, with its answer held to a grammar. It is made for the acting
  character and runs on that player's card. Everything else is ordinary code.
- `DATA.x` is a table in the game's data files. Every number lives there, never in code. Appendix A gives each table's
  shape.
- A name in CAPITALS is a store the engine keeps in the save. None is a variable sitting on a module.
- `->` shows what a function gives back. `#` starts a comment.

### 0.5 The whole design on one page

```
the players' lines (one line, for a player alone)
  -> read           MODEL: a line and that character's list -> a plan of up to 15 steps      section 4
  -> for each step, in order: run_step                                                       section 5
       test its condition                                                                         section 5.3
       rebuild the list         what this character can reach and do, as the world now stands    section 3
       bind                     fill in what the step acts on                                     section 5.2
                                (MODEL.pick for a name the engine holds; ask_world for one it does not: section 6)
       operation                the rule's check, the engine's die, the writes: one transaction   section 5.4
                                (an improvised act is a rule too, judged by MODEL.judge first: section 8)
       -> one row in the turn's record
  -> world_moves    the world's own work, through the same operations                       section 9
  -> tell           the engine's result lines first, then MODEL.narrate from the rows       section 10
```

Six ideas hold it together:

1. **One list** of what a character can reach and do, built from the state of the world. It does not grow with the save.
2. **The model chooses and judges; it never sets a number.** It picks codes from the list, and answers questions that
   have a few named answers.
3. **What the player set is carried to the moment of change.** How many, a price limit and any condition travel with the
   step, and the rule checks them again when it commits.
4. **The world answers questions by the engine's ruling,** once, and the answer is kept.
5. **An idea is rewarded when something real enables it** `[owner, 2026-11-11]`.
6. **The engine's result is shown before the prose, and the prose may not contradict it** `[owner, 2026-11-23]`.

### 0.6 Several players: what every part must already do

Your words `[owner, 2026-12-02]`: multiplayer "is something that every step needs to account for since it will
eventually be part of the game", and "it is required that it is compatible with multiplayer when down the line it is
implemented". It does not have to work for several players today.

The project already has eight rules for this, approved on 2026-11-24 `[measured: doc 45 section 2.1, and GOALS.md's
row of that day]`. This is how each is kept here.

| The rule | How this design keeps it |
|---|---|
| 1. The brief says whose each thing is | The second table below |
| 2. Take the id, and hand it on | Every function here takes `actor` or the viewers and passes it down. None reads "the player". |
| 3. What is saved or recorded says whose it is | A row carries its actor and its place. A general row carries its holder and who placed it. A ledger key starts with the actor. Questions, history and pages are kept under their character. |
| 4. What someone knows is kept by character id | `known_by` on a record or an effect is `all` or a set of ids, set when it is made (sections 1.2, 1.3) |
| 5. No state on a module | The turn's record lives in the turn's registers, for that turn only. Everything else that is remembered is a saved store (section 1.5). |
| 6. A view is built for a viewer's id | `list_for(actor)`; the telling is built for the characters in a place (section 10) |
| 7. New words add nothing to the debt where a form without a person exists | The engine's result lines name no person: "Bought: 2 trail rations from Mara, 30 copper." The row carries the actor's id, so a shared log can put a name in front. |
| 8. The second case is a second character | Each part's test runs it for a second character and checks the first is untouched (section 16) |

| Thing | Whose it is |
|---|---|
| A record, a thing, a general row, a mark | The world's. A thing has one holder; a row has one holder. |
| What is known (`known_by`) | Each character's |
| The list; a plan and its codes; the turns the reader sees; the pages `classify` is shown | The acting character's |
| A kept answer of the world | The place's. Nothing in it depends on who asked. |
| A ledger entry | The acting character's. Another character trying the same thing is a fresh try. |
| A row of the turn's record; a question the engine asks back | The acting character's. One player being asked something does not hold up another. |
| Credit for ending an effect (`helped_by`) | Each character who contributed |
| A model call | Made for the acting character, on that player's card |
| The clock | The world's. A rule that spends time writes it, in the order the host commits. |

**A solo turn is literally a party round of one.** There is one function, `round(lines)` (section 5.1). A player alone
is one line in it. The telling (section 10) is built for whoever is in the place. Section 11 adds only how steps are
ordered across players.

**Not ready, and not this design's to solve** `[measured: doc 45 section 2.3]`: the engine's older lines that say
"you", and the fact that the game can test code with two characters but cannot yet play two. Section 17 lists what
several players still need that is not designed here.

---

## 1. What the engine keeps

### 1.1 Records

```
Record
    id          text, unique for ever, given when the record is made, never used again
    kind        person | creature | place | part | way_out | thing | party | quest
    name        what the narrator calls it
    tags        a set of tags from DATA.tags                               (section 1.4)
    version     a whole number that goes up by one on every write to this record
    known_by    all | a set of ids (characters and other people). Set when the record is made.
                # `all` is for what nobody has to learn: a town's name, a thing lying in plain sight
```

- A **part** is a part of a place: a hearth, a cellar, a thicket. A **way out** leads from a place to another.
- `version` is what lets the engine tell that the world has changed under a decision (section 5.5).
- A hidden thing is a thing whose `known_by` is a set. It is not on the list of a character who is not in the set.

### 1.2 Things, and who holds them

```
Thing is a Record with
    grade       game_good | crude_good | trifle
    base        game_good, crude_good: an entry of DATA.goods, which holds every number (price, weight, what it does)
                trifle: none. A trifle has a name and a size and no numbers at all.
    count       how many: a stack of identical goods is ONE record with a count. A trifle is always 1.
    size        tiny | small | large                    # DATA.sizes says how many of each can be carried or held
    takeable    freely | with_effort | not              # not: fixed in place or too big
    holder      exactly one id: a character, a person, a place, a part, or another thing
    origin      { place: id, how: found | made | bought | given | looted }       # written once, never changed
    words       optional: what is written or carved on it

move(thing, to, by, count=all) -> (write, the record it ended in):     # the ONLY function that changes a holder
    require thing.holder != to
    require room(to, thing, count)           # DATA.sizes: what a character can carry, what a place or a thing can hold
    if count < thing.count:
        thing = split(thing, count)          # a new record with that count and the same origin; the rest stays put
    was = thing.holder
    thing.holder = to
    thing.version += 1
    if `to` already holds a stack of the same base and origin: thing = merge(the two)
    return write(kind="moved", thing=thing.id, count=count, was=was, now=to, by=by), thing
    # A split or a merge means the record handed in is not always the record it ended as. A caller names
    # the one given back, in its row and to any later step, never the one it handed in.            [pair 3]

make_thing(grade, base, name, size, tags, takeable, holder, origin, count=1, known_by=all, words=none) -> Thing
    # game_good: only ever called by a rule working from DATA.goods. Never from the model's say-so.
    # crude_good: only by an improvised act (section 8), for a family DATA.making lists.
    # trifle: by the world's answer (section 6) or by an improvised act (section 8), within DATA.caps.
```

Take, drop, give, show, put, store and loot all call `move()` or read `holder`. That is the whole of "custody". The
fleece was lost because the game has three ways of holding things today and a picked-up bit of scenery fell between
them `[measured]`.

**With several players:** a holder is an id, so one character's pack is never another's.

### 1.3 Lasting effects: one way to read them, many owners

The second draft moved every lasting effect into one store. That is withdrawn `[review, point 4]`. A fight's effects pass
through a chain of nine steps today (wards, resistance, perks that change the effect, one law for poison, bleeding and
fire) `[measured: engine/effects.py 425 to 494]`. Rewriting that buys tidiness and nothing a player would see.

So storage stays where it is, and what is added is **one shape to read every effect through, and three functions to
change one. Both go through the effect's owner.**

```
Effect                                        # a view. The owner keeps storing it its own way.
    id
    owner        the rule that stores it: "fight" | "mood" | "affliction" | "part_state" | ... | "general"
    holder       the id it is on: a person, a creature, a thing, a part, a way out, a place, a party
    label        words for the narrator: "bleeding", "pinned under a beam", "wedged shut with a bench"
    kind         from DATA.effect_kinds
    tags         a set of tags
    version      goes up by one whenever its band or its credit changes
    known_by     a set of ids, filled in when it is placed with everyone who was there to perceive it
    ends         scene | rounds(n) | days(n) | when_freed | when_holder_leaves
    ways_out     up to 3 named ways to end it, from DATA.ways_out (may be none). Each becomes an offer.
    band         how hard it is to end: trivial | easy | moderate | hard | severe
    helped_by    the ids of the characters whose committed acts have eased or ended it      (section 11)

effects_on(id) -> [Effect]:
    found = []
    for rule in RULES:
        if rule has effects_view:
            found += rule.effects_view(id)    # a native rule shows what it already stores, in this shape. Nothing moves.
    found += GENERAL.rows_on(id)              # the general store: effects that no native rule owns
    return found

place_effect(kind, holder, label, by, tier) -> write | refusal:    # the ONLY way a new lasting effect is made
    k = DATA.effect_kinds[kind]
    if kind_of(holder) not in k.may_be_on:       return refusal("that cannot be done to it")
    if k.owner != "general":
        return RULES[k.owner].land(kind, holder, by, tier)         # the native rule's own way in, so its wards,
                                                                   # resistances and stacking law all apply
    if over DATA.caps.rows (on one holder, in one place):          return refusal("no room")
    return GENERAL.add(Effect(owner="general", holder=holder, label=label, kind=kind, tags=k.tags, version=1,
                              band=k.band[tier], ends=k.ends, ways_out=k.ways_out,
                              known_by=ids_present(place_of(holder)), helped_by={}), placed_by=by)

ease_effect(effect, by) -> write:             # the ONLY way an effect is made easier to end
    OWNER(effect).ease(effect)                # band one step easier, in the owner's own store
    OWNER(effect).credit(effect, by)          # helped_by.add(by)
    effect.version += 1

end_effect(effect, by) -> write:              # the ONLY way an effect is ended by an act
    OWNER(effect).credit(effect, by)
    OWNER(effect).end(effect)                 # a general row is removed from GENERAL

OWNER(effect) = GENERAL if effect.owner == "general" else RULES[effect.owner]
```

- **The general store** holds the effects that have nowhere else to live. A row is an `Effect` plus who placed it and
  when. A **hold** is a row of this store. The store takes any holder from the first day, not one kind of place.
- The band and how long it lasts come from the engine's table. The model never gives either.
- **Every kind has tags that do something.** An act whose result fits no kind leaves a mark (section 1.5), which is
  scenery and stops nobody. An earlier version had a kind with no tags; a label such as "a wall of fire" under it would
  have been told as a barrier and blocked nothing `[reader 2]`.

### 1.4 The tags table

```
DATA.tags:              # one row a tag. A tag that no rule reads fails the startup check.
    tag            blocks                 eases                    helps
    wedged_shut    [move.through]         []                       []
    pinned         [move, attack, act]    []                       []
    distracted     []                     [take, act.deftness]     []
    sharp          []                     []                       [deftness, force]
    heavy          []                     []                       [force]

    blocks   families of rule (section 2.1). An effect with this tag stops any act of that family on or by its holder.
    eases    families of rule. An effect with this tag makes such an act on its holder one band easier.
    helps    kinds of improvised attempt (section 8). A thing or effect with this tag enables such an attempt.

blockers(family, subjects, except_effect=none) -> [Effect]:          # EVERY effect that stops it, in a fixed order
    found = []
    for id in subjects:                               # the one acting, and everything the act is aimed at or done with
        for e in effects_on(id):
            if e is except_effect: continue           # an act aimed at ending an effect is not stopped by that effect
            for t in e.tags:
                if any(matches(b, family) for b in DATA.tags[t].blocks):
                    found.append(e)
    return found

blocked(family, subjects, except_effect=none) -> none | Effect:      # asked inside EVERY rule's check
    b = blockers(family, subjects, except_effect)
    actor = subjects[0]                               # the one acting is always the first subject
    return none if not b else (the first of b that `actor` knows, if there is one, else b[0])
    # An earlier form gave back the first effect found. One the actor did not know could then hide one they
    # did: CANNOT stayed empty for a door they knew was wedged, and the refusal named the wrong cause. [pair 3]

eased(family, subjects) -> yes | no:                  # asked by every rule that rolls, before it rolls
    the same walk as blocked(), over the `eases` column

matches(b, family):   family == b  or  family starts with b + "."
                      # a block on "move" stops "move.through" too; a block on "move.through" stops only that
```

A new tag is a row of this table. No rule's code changes.

### 1.5 What is kept

```
kept in the save:
    KEPT_ANSWERS      (place, what was asked for) -> the world's answer, a "no" included          section 6
    LEDGER            for rules whose repeats keep their outcome: a key that starts with the actor -> the outcome   section 5.5
    MARKS             words on a place or a thing that cannot be carried. For the narrator only; a mark stops nobody.
    OPEN_QUESTIONS    by character id: the questions the engine asked that character last turn     section 5.1
    HISTORY           by character id: that character's last DATA.reader.turns typed lines, each with the engine's
                      lines shown for it                                                           section 4
    PAGES             by character id: the last DATA.classify.pages passages shown to that character,
                      each with the place it was shown in                                          section 6

for one turn only, in the turn's registers:
    rows              by character id: one row a step                                              section 5
```

### 1.6 Caps `[owner: every store is bounded]`

Every number is in `DATA.caps`.

| Store | Bound |
|---|---|
| General rows | so many on one holder and in one place; a row ends with its scene unless its kind says otherwise |
| Trifles | so many lying in a place, the oldest fading; so many carried by one character |
| Marks | so many a place, the oldest dropped, as today |
| Parts, ways out and people made by a question | so many a place and so many a day, whoever asked |
| The ledger and the kept answers | as the engine keeps a ruling today: so many, for a window of days (today 64 for 60 days `[checker]`) |

---

## 2. Rules, offers and terms

### 2.1 A rule

Every way of acting is one rule with the same parts.

```
Rule
    name
    family         move | take | drop | give | show | use | put | look | gather | buy | sell | ask_price | speak |
                   attack | use_ability | wait | free | ask_world | act | ...
                   # a family may have kinds under it: move.through, act.force
    offers(actor, reach) -> [Offer]        # what this rule lets this character try right now
    terms          the terms it takes; each is required, or optional with a default, or optional with none
    route(actor, ids) -> (another rule, its ids) | none        # asked BEFORE anything is opened: "this is not mine,
                                                               # it is that rule's"
    ask_model(actor, bound, L) -> an answer | none             # a model call it needs BEFORE it commits
                                                               # (a judgment, a person's reply, a classifying)
    check(actor, ids, terms, prepared) -> ok | refusal(reason)     # run INSIDE the operation, on the world as it is then
    resolve(actor, ids, terms, prepared) -> outcome                 # the engine's die and tables. Every number is set here.
    apply(outcome) -> writes                               # the changes
    may_write      the kinds of record and the fields this rule may change
    repeat(actor)  never_keeps | keeps_until_changed       # section 5.5
    protected      yes | no                                # section 10: trades, items gained or lost, kills
    lines          { done: a template, refused: a template }       # the engine's own result lines, from DATA.lines,
                                                                   # written with no person in them
    # only a rule that stores lasting effects:
    effects_view(id) -> [Effect];  land(kind, holder, by, tier);  ease(effect);  end(effect);  credit(effect, by)
```

`prepared` is the answer `ask_model` gave, asked before the operation opens.

### 2.2 An offer and its slots

```
Offer
    code       short and unique in one list: "a1", "a2"
    rule
    fixed      what the rule filled in itself: for "free: pull it free", {effect: e.id, way: pull_free}
    key        (rule.name, fixed)             # what makes it the same offer on a later list
    words      a few words the model reads: "buy from", "go through", "give"
    slots      what it acts on. Each slot is one of three kinds:
                 listed   takes the code of a record on the list, of the kinds it names (a person here, a thing I carry)
                 named    takes the player's own words; bound by MODEL.pick among candidates the ENGINE holds
                 open     takes the player's own words; bound by ask_world (section 6)
               A slot of a general offer (g1 to g4) takes EITHER a code from the list OR the player's words (open).
    takes      the terms the reader may fill

slot.candidates(actor, ids_so_far):
    listed:   the records on this character's list of the kinds the slot names
    named:    the engine's own set for that slot, narrowed by the slots already filled:
                this seller's goods in stock; the places this character knows; the people this character knows who are
                elsewhere; the abilities this character has THAT MAY BE AIMED AT ids_so_far
    open:     none. The world is asked.
```

A slot is never filled by a guess. If the player did not say and there is exactly one candidate, it is that one. If
there are several, the player is asked. What the engine already holds as state (the weapon in hand) is not a guess.
(In one recorded turn a healing spell with no target fell back to the caster and the page healed an elk `[review; I
read the trace]`.)

### 2.3 Terms: what the player set `[review, point 1]`

The second draft had no place for "two", "at most thirty copper" or "if". A trained reader understood such a line in a
recorded trial and a later step lost the limit, so nothing was bought `[measured: the training round's report, item 1]`.

```
DATA.term_types:
    count      a whole number, 1 to DATA.caps.count, or `all`
    limit      { at_most | at_least | exactly, an amount in copper }     # a bound the player puts on a price
    amount     copper offered or asked
    minutes    a whole number
    manner     one of a short list the rule names: quietly, at a run, hidden

a term's value, as the reader gives it:
    said(value)    the player stated it
    not_said       the player did not. The rule's default applies. If it has none and needs one, the player is asked.

a step's condition (`only_if`), for an "if" that no rule's term covers:
    none
    present(code)          a thing or person: it is here when the step is reached. An effect: it is still on its holder.
    absent(code)           the reverse
    cannot_test(words)     the player set a condition and it is neither of these
```

Three laws:
1. **A rule declares its terms, and checks them again when it commits.** The price is the price at that moment.
2. **A step whose condition cannot be tested is not run.** The player is asked. (In a recorded turn "I'll wait six
   minutes once the courier arrives" was run as a bare six-minute wait `[measured: the same report, item 2]`.)
3. **A question and an order are different offers.** "What would two rations cost?" and "What would you pay for
   these?" are `ask_price`, whose `may_write` is empty, so it cannot spend or sell. "Buy two" is `buy`.

A clear order still runs in one line. Nothing here adds a confirming step.

A condition is tested once, at the moment its step is reached. It does not wait for the world. "Wait until the courier
comes" is not designed here (section 17). "If the guard is still asleep" can be tested only when the engine holds his
sleep as an effect the character knows of; then it is `present(that effect's code)`.

### 2.4 One rule in full: buy

```
RULE buy:
    family      buy
    terms       count: optional, default 1.   limit: optional, no default.
    repeat      never_keeps
    protected   yes
    may_write   purse of actor, purse of seller, stock of seller, a thing held by actor
    lines       done: "Bought: {count} {good} from {seller}, {total} copper."    refused: "Not bought: {reason}."

    offers(actor, reach):
        if any person in reach sells:
            yield Offer(words="buy from",
                        slots=[listed(a person here who sells), named(one of that seller's goods)],
                        takes=[count, limit])

    check(actor, {seller, good}, {count, limit}, prepared):
        e = blocked("buy", [actor, seller]);  if e: return refusal(e.label)
        if seller is not at place_of(actor):   return refusal("they are not here")
        if stock(seller, good) < count:        return refusal("not that many on offer")
        if not room(actor, good, count):       return refusal("no more can be carried")
        total = price(seller, good, actor) * count            # the engine's price, now, for this character
        if limit is said and not within(total, limit):
            return refusal("the price is " + total + " copper, outside the limit set")
        if purse(actor) < total:               return refusal("not enough coin: " + total + " copper needed")
        return ok

    resolve(...):  outcome = { total }
    apply(outcome):
        purse(actor) -= total;  purse(seller) += total;  stock(seller, good) -= count
        move(make_thing(game_good, DATA.goods[good], count=count, origin={here, bought}, ...), actor, by=actor)
```

### 2.5 The other rules a first build needs

These are sheets, not full designs. The game has a handler for each today, which I did not open for this document
unless a line is marked. A sheet says what that handler must expose to fit this design. Every one calls `blocked()`
first in its check, and a rule that rolls calls `eased()` before it rolls.

```
RULE move        family move.through (a way out), move.to (a place I know)
    slots    listed(a way out)  |  named(a place I know)
    check    the map's own rules
    apply    place_of(actor) changes; the clock moves by the map's time
    lines    "Gone: {to}."  |  "Not gone: {reason}."               repeat never_keeps   protected no
    also     may_carry(who, to, by) and carry(who, to, by): the same check and the same write, for moving someone else

RULE take        section 7

RULE give        slots listed(a thing I carry), listed(a person here)      terms count (default: the whole stack)
    check    the person will take it (the game's own rule for gifts)
    apply    move(thing, person, by=actor, count)
    lines    "Given: {count} {thing} to {person}."  |  "Not given: {reason}."         protected yes

RULE show        slots listed(a thing I carry), listed(a person here)
    check    thing.holder == actor
    apply    nothing moves. The person now knows the thing: its name, where it first came from, what is written on it.
    lines    "Shown: {thing} to {person}."  |  "Not shown: {reason}."                protected yes

RULE use         slots listed(a thing I carry), then optionally listed(a thing, a person or an effect here)
    check    u = DATA.goods[thing.base].use;  a trifle or a good with no `use`: refusal("it does nothing")
             u.on accepts what the second slot holds
    apply    what u.does says, each through its owner: place_effect(kind, on) | end_effect(an effect of that kind)
             | restore(n) | read(words); and thing.count -= 1 if u.uses_up
    lines    "Used: {thing}."  |  "Not used: {reason}."                              protected yes
    # Lighting a torch: use places the effect `lit` on the torch. Water on a fire: use ends the effect `burning`.

RULE put         slots listed(a thing I carry), listed(a part or a thing here)       terms manner (hidden)
    apply    move(thing, to, by=actor);  if hidden: thing.known_by = {actor}
    lines    "Put: {thing} in {to}."  |  "Not put: {reason}."                        protected yes

RULE look        the general offer g1.  slot: a code, or the player's words
    resolve  the engine's own search check, when something there is hidden
    apply    the actor is added to known_by of what the check finds. Nothing else changes.
    lines    none of its own: the row lists what is there, for the brief               protected no

RULE gather      reached from g2 when the world answers at_a_cost(how=gather)        terms count
    check    the place still has it (DATA.goods)
    resolve  the time and the check DATA.goods names for gathering it
    apply    the clock moves; on a success move(make_thing(game_good, ..., origin={here, found}), actor)
    lines    "Gathered: {count} {good}."  |  "None gathered: {reason}."              protected yes

RULE sell        slots listed(a person here who buys), listed(a thing I carry)      terms count, limit (at_least)
    check, apply the mirror of buy
    lines    "Sold: {count} {thing} to {buyer}, {total} copper."  |  "Not sold: {reason}."      protected yes

RULE ask_price   slots listed(a person who sells or buys), then named(one of their goods) or listed(a thing I carry)
    terms    count                           may_write nothing
    lines    "Price: {count} {good}, {total} copper."                                protected no

RULE speak       slots listed(a person here)
    ask_model the person's reply                    may_write what each remembers of the other
    lines    none: speech is prose                                                   protected no

RULE wait        terms minutes (required)
    apply    the clock moves by that many minutes. With several players, how a round shares the clock is doc 45's.
    lines    "Waited: {minutes} minutes."                                            protected no

RULE attack      the fight's own rule.                                               repeat never_keeps
```

### 2.6 What the startup check refuses

- a tag that no rule reads; an effect kind with no owner or no tags; a term type that is not defined;
- a rule with no `may_write`, no `repeat`, no `protected` or no `lines`;
- a rule whose `check` does not call `blocked()`.

A guard test plays every rule into a refusal and fails if a step stopped without a row (doc 42 already asks for this
test `[measured: doc 42 line 387]`).

### 2.7 The engine's die

```
roll(actor, attempt, band) -> tier:          # the game's own check. This document sets no new number.
    s = score(actor, DATA.attempts[attempt].check)       # which of the character's own scores this kind of attempt uses
    d = die(actor)
    margin = s + d - DATA.bands[band]
    return the tier of DATA.tiers whose range holds margin        # fail < weak < success < strong
```

The game rolls checks and reports tiers today; recorded play shows "success" and "strong success" on improvised acts
`[measured: the fight trace]`. I use four tier names. Where the game's own tiers differ, the game's stand.

---

## 3. The list of what a character can do

```
list_for(actor) -> List:
    here  = place_of(actor)
    reach = [here] + parts_of(here) + ways_out(here) + people_at(here) + creatures_at(here)
          + things_at(here) + things_held_by(actor)
          + things in plain sight that someone else here holds          # a foe's drawn dagger
          + the moves of a fight this character is in
    reach = [r for r in reach if r.known_by is all or actor in r.known_by]      # a hidden thing is not listed

    things = []                                       # PART 1: every record in reach, once
    for r in reach:
        notes = [e for e in effects_on(r.id) if actor in e.known_by]            # each gets a code: e1, e2
        if r is a thing held by actor: notes += its count, and where it came from (origin)
        things.append(code=next "r" code, id=r.id, name=r.name, kind=r.kind, notes=notes,
                      out_of_reach=reason or none)    # in sight but across the river

    offers = []                                       # PART 2: every way of acting, once
    for rule in RULES:
        offers += rule.offers(actor, reach)           # each with its slots and the terms it takes
    offers += DATA.general_offers                     # g1 to g4, below

    cannot = []                                       # PART 3: what the actor already KNOWS will be refused
    for o in offers that have a listed slot:          # not g4: what kind of act it is, is not known until it is judged
        for r in things that slot accepts:
            known = [e for e in blockers(o.rule.family, [actor, r.id]) if actor in e.known_by]
            if known: cannot.append((o.code, r.code, known[0].label))

    give every entry a code
    return List(things, offers, cannot, codes = {every code: the id it stands for, or the offer's key})
```

**A code belongs to one list.** A plan keeps the `codes` map of the list it was read against (section 4), and every
code in the plan is looked up there, never in a later list `[reader 1]`. The same holds for every other call: a code
in a model's answer is looked up in the list **that call** was shown, and turned into an id at once. The judge (section
8) is shown the list as it is when its step is reached, so its codes are that list's and not the plan's `[pair 3]`.

What the model is shown looks like this. It is an example.

```
THINGS
  r1  Mara, a trader               person
  r2  the cellar passage           way out     [e1 wedged shut with a bench]
  r3  a bench                      thing, large
  r4  your waterskin               thing, carried     (bought at Parth)
  r5  your torch                   thing, carried     [e2 lit]   (bought at Parth)
  r6  your arrows                  thing, carried     x12   (looted at the bandit camp)
OFFERS
  a1  go through      (a way out)
  a2  speak to        (a person here)
  a3  buy from        (a person who sells) (one of their goods, in your words)       takes: count, limit
  a4  sell to         (a person who buys) (a thing you carry)                        takes: count, limit
  a5  ask the price   (a person who sells or buys) (their good in your words, or a thing you carry)   takes: count
  a6  give            (a thing you carry) (a person here)                            takes: count
  a7  use             (a thing you carry) (on: a thing, person or effect here, optional)
  a8  go to           (a place you know, in your words)
  a9  use an ability  (one of your abilities, in your words) (its targets, as that ability allows)
  a10 wait                                                                           takes: minutes
  a11 free: pull it free   (e1 wedged shut with a bench)
  g1  look closer at  (one thing: a code or your words)
  g2  take or gather  (one thing: a code or your words)                              takes: count
  g3  ask the world for (your words)
  g4  something else  (target: a thing's code, an effect's code, or your words) (with: up to 2 more, the same)
CANNOT
  a1 on r2: wedged shut with a bench
```

- **Its size follows the scene, not the save.** A few dozen lines. A character who knows three hundred places still has
  one `go to` offer, because that slot is `named`.
- **Nothing is cut by the wording of the line.** A hidden option cannot be chosen, however good the model. This pulls
  against doc 39, which you approved; it is question 2 in section 18.
- **An effect the actor does not know is not shown.** The act is refused when tried, and the actor learns of it then
  (section 5.4).
- **A routine act has a rule, not a die.** Lighting a torch is `use`. `g4` is for what no rule covers.
- **There is no "all of them except" form.** A line about many things is read into one step for each, up to 15. Where
  each carried thing came from is on the list, so "everything I looted" can be picked out.
- **With several players:** the list is built for one character's id, from where that character stands and what that
  character knows. Two characters in two places simply have two lists.

---

## 4. Reading the line

```
read(actor, line) -> Plan:                    # ONE model call, before any change to the world
    L = list_for(actor)
    prompt = [ the fixed instructions of the reader's seat, with their version,
               HISTORY[actor]: this character's last turns, each typed line with the engine's lines shown for it,
               OPEN_QUESTIONS[actor]: each question the engine asked this character last turn, with the words of the
                   step it was about, and its candidates under their codes on THIS list,
               L as shown in section 3,
               the line ]
    OPEN_QUESTIONS[actor] = []                # a question is answered by the next line, or it lapses
    plan = MODEL.answer(prompt, grammar=plan_grammar(L))
    for step in plan.steps: step.codes = L.codes          # each step keeps the map of the list it was read against
    return plan

Plan = { steps: 1 to 15 Step }

Step
    n          its number in the plan
    words      the part of the line this step stands for, copied from the line
    needs      none | step K, where K is LESS than n      # run only if that earlier step of this line was done
    only_if    none | present(code) | absent(code) | cannot_test("words")
    offer      the code of an offer | when_reached
               # when_reached: what it acts on will not exist until an earlier step is done ("...then light it")
    slots      for each slot of the offer, in order:
                 listed slot:        a code it accepts | result_of(step K) | unsaid
                 named or open slot: name("the player's words") | result_of(step K) | unsaid
                 a general offer's slot: a code | name("the player's words") | result_of(step K) | unsaid
    terms      for each term the offer takes: said(value) | not_said
    codes      the codes of the list this step was read against
```

`result_of(step K)` means "whatever step K took, made or left" (section 5.2 says exactly what).

```
plan_grammar(L):
    CODE  = any code of a thing or of an effect on L
    COND  = "none" | "present(" CODE ")" | "absent(" CODE ")" | "cannot_test(" TEXT ")"
    for each offer x on L:
        SLOTS_x = its slots in order; a listed slot allows only the codes of records of the kinds it accepts
        TERMS_x = exactly the terms x takes, each `said(a value of its type)` or `not_said`
    STEP_n = words TEXT, needs ("none" | "step" 1..n-1), only_if COND,       # written out once for each n, 1 to 15,
             ( offer x, SLOTS_x, TERMS_x     for any one x                     # so a step can only name an earlier one
             | offer "when_reached" )
    PLAN = STEP_1, then optionally STEP_2, and so on up to STEP_15
```

The grammar makes five mistakes impossible to write: a code that is not on the list, a listed slot given the wrong kind
of thing, a term the offer does not take, a step that needs a later step, and a sixteenth step. What an ability may be
aimed at is not known until the ability is picked, so that is enforced in `bind` (section 5.2), not by the grammar.

**It cannot make the choice right.** The model can still pick a legal offer that is not what the player meant, or drop
a condition the player set. Nothing in this design removes that. What the design does is make a wrong choice cost less:
terms are checked at the change, an empty slot asks, and the engine's result line says plainly what was done.

Two smaller calls do the reader's work later in the turn:

```
MODEL.pick(words, candidates) -> one of candidates | nothing_fits        # binds a `named` slot
MODEL.read_step(actor, words, L) -> one Step, under plan_grammar(L) for a single step, with codes = L.codes
                                                                         # for when_reached, for an offer that is gone
                                                                         # or changed, and for a step that waited
```

---

## 5. One turn

### 5.1 The round

There is one function. A player alone is a round with one line.

```
round(lines):                                 # lines: {character id: the line that player typed}
    for actor, line in lines:                 # each on its own player's card, all at the same time
        plans[actor] = read(actor, line)

    rows   = {actor: {} for actor in lines}   # the turn's record: for each character, one row a step, by step number
    waited = {}                               # the characters whose remaining steps have gone to the back once
    queue  = order(plans)                     # one character: the plan's own order. Several: section 11.

    while queue is not empty:
        (actor, step) = the front of the queue
        if in_a_fight(actor) and fight_of(actor).actions_left(actor) == 0:
            rows[actor][step.n] = not_tried(step, "the fight moved on");  drop it from the queue;  continue

        may_wait = (another character still has steps in the queue) and (actor not in waited)
        row = run_step(actor, step, rows[actor], may_wait)

        if row is waits:
            move this step AND every later step of this character to the back of the queue, in their own order
            waited.add(actor);  continue      # section 11: wait once for the others
        rows[actor][step.n] = row;  drop it from the queue
        if row.kind == done and in_a_fight(actor): fight_of(actor).spend_action(actor)

    world_rows = world_moves()                # section 9
    for actor, line in lines: HISTORY[actor].add(line, the engine's lines of rows[actor])
    tell(rows, world_rows)                    # section 10

turn(actor, line):  round({actor: line})
```

- **A fight keeps its rounds** `[reader 1]`. One typed line spends one round today `[measured: the fight trace]`. Only
  a step that was carried out spends the fight's action: a refusal, a question back and a question to the world do not
  `[reader 2]`. The fight's own rule says how many actions a round holds and what a character who started the fight
  has left. Steps beyond that are told as not tried; they are not carried into the next round, so the player decides
  again once the foes have moved.
- **A character's steps never change their own order.** A step that waits takes that character's later steps with it.
- **A solo turn never waits:** there is no other character in the queue.

```
run_step(actor, step, rows, may_wait) -> row:      # `rows` are this character's earlier rows of this same line

    # 1. Was what it depends on done?
    if step.needs and rows[step.needs].kind != done:
        return not_tried(step, "an earlier step did not happen")
    if step uses result_of(K) and things_of(rows[K]) is empty:
        return not_tried(step, "there was nothing to do it with")

    # 2. The player's condition, before anything is asked of the world          (section 5.3)
    if step.only_if is cannot_test(w):
        if step has waited: step = MODEL.read_step(actor, step.words, list_for(actor))     # the others have acted
        if step.only_if is still cannot_test(w):
            return waits if may_wait else asked(actor, step, "What must be true before: " + w + "?")
    if step.only_if is present or absent, and not holds(actor, step):
        return waits if may_wait else not_done(step, the fact that failed)

    # 3. The world as it now is
    L = list_for(actor)

    # 4. Fill in what it acts on                          (section 5.2)
    bound = bind(actor, step, L, rows)
    if bound is a row: return bound                       # asked, refused or answered while binding

    # 5. Whose is it?
    rule, ids = bound.offer.rule, bound.ids
    other = rule.route(actor, ids)                        # before anything is opened
    if other: rule, ids = other

    # 6. Do it. Every model call is made BEFORE the transaction opens.
    prepared = rule.ask_model(actor, bound, L)            # none for most rules
    if rule is something_else and prepared.attempt is only_says_it_happened:
        return asked(actor, step, "What does the character do to bring that about?")
    return operation(rule, actor, ids, bound.terms, prepared)

asked(actor, step, question, candidates=none) -> row:
    OPEN_QUESTIONS[actor].append({ question, about: step.words, candidates: their ids })
    return row(kind="asked", question, candidates)
```

A row carries its step, its actor, its place, and one of:

```
done(rule, ids, terms, outcome, writes, not_possible)   the rule was carried out. `outcome` holds its tier if it rolled.
                                                         `not_possible` lists what the act could not do, with why.
refused(reason)                               the rule's check said no; nothing changed
not_tried(why)                                what it depended on did not happen, or the fight moved on
not_done(fact)                                the player's own condition did not hold
asked(question)                               the engine needs this player to say more
answer(the world's answer)                    a question put to the world (section 6)
```

- **A refused step is told, and the line goes on.** Only the steps that needed it are held back.
- **Every step leaves a row.** A step that vanishes without one is a bug the guard test of section 2.6 catches.
- **A question the engine asks back** is shown to the player as the engine's own line (section 10), kept under that
  character, and put before the reader with the next line that player types. That line is read as an ordinary line: it
  may answer ("the lit one") or do something else, and then the question lapses. The step is read afresh from the
  answer; steps that needed it were not tried and are typed again if still wanted. Nothing else waits
  `[owner: GOALS.md, Bundle C: "its answer is the next typed line"]`.

### 5.2 Binding a step

```
bind(actor, step, L, rows) -> a bound step | a row:

    offer = none
    if step.offer is a code: offer = the offer on L whose key == step.codes[step.offer]
    if offer is none:                                     # when_reached, or the offer is gone from the list
        step = MODEL.read_step(actor, step.words, L)      # read this one step again, against the world as it is
        if step.offer == when_reached: return asked(actor, step, "I did not follow: " + step.words)
        offer = the offer on L with that code

    ids = offer.fixed                                     # what the rule filled in itself
    for each slot of offer, the LISTED slots first, then the rest, with what the reader put in it:

        a code:          id = step.codes[code]
                         if that record or effect is not on L: return refused(step, "it is no longer here")
        result_of(K):    c = things_of(rows[K])
                         if c is one thing: that one
                         else: return asked(actor, step, "Which one?", candidates=c)
        unsaid:          c = slot.candidates(actor, ids)
                         if exactly one: that one
                         else: return asked(actor, step, "Which one?", candidates=c)       # never a guess
        name(w), named slot:
                         p = MODEL.pick(w, slot.candidates(actor, ids))
                         if p == nothing_fits: return refused(step, "nothing like that on offer here")
                         id = p
        name(w), open slot:
                         a = ask_world(actor, w, place_of(actor))           # section 6: an operation of its own
                         if a is yes(x):                    id = x          # a record, or an effect
                         elif a is yes_at_a_cost(how=gather) and offer is g2 (take or gather):
                                                            offer, id = the gather rule's offer, a.good
                         else: return answer_row(step, a)                    # told, not acted on
        ids[slot] = id

    if any id is not of a kind its slot accepts: return refused(step, "that cannot be aimed at it")
    return step with offer, ids

things_of(row) -> ids:
    a done row:    the things its writes moved to the actor, made, or left lying; else the effect it placed
    an answer row: the record of a yes
    any other row: nothing
```

### 5.3 Testing a condition

```
holds(actor, step):
    x = step.codes[the code in step.only_if]
    present:  a record: it is in reach of the actor now.   an effect: it is still on its holder, and the holder is in reach.
    absent:   the reverse
```

`needs` is the common case and is tested in step 1 of `run_step`. A price limit is a term, tested by the rule.

### 5.4 An operation

```
operation(rule, actor, ids, terms, prepared) -> row:      # ONE transaction: all of it or none of it
    begin
        r = rule.check(actor, ids, terms, prepared)       # on the world as it is at this moment. It includes
                                                          # blocked(), the terms, the purse, the caps.
        if r is a refusal:
            rollback
            if the refusal came from an effect the actor did not know: learn(actor, that effect)
            return refused(r.reason)

        if rule.repeat(actor) == keeps_until_changed:
            k = key(actor, rule, ids, terms, prepared)    # section 5.5
            if k in LEDGER: rollback; return LEDGER[k] marked "as before"

        outcome = rule.resolve(actor, ids, terms, prepared)        # the engine's die and tables
        writes  = rule.apply(outcome)
        require every write is within rule.may_write      # a rule may change only what it declared
        for each record or effect written: version += 1
        row = done(rule, ids, terms, outcome, writes)
        if rule.repeat(actor) == keeps_until_changed: LEDGER[k] = row
    commit
    return row

learn(actor, effect):  effect.known_by.add(actor)         # a write of its own, committed apart: what was learned by trying
```

**Every change to the world goes through `operation()`,** with the one exception just named. `world_moves()`, a
party's host and the world's answers (section 6) all call this same function. So one check guards a change whoever
asks for it, and in whatever order.

### 5.5 Trying again `[review, point 4]`

The second draft kept the outcome of every rolled attempt. That was wrong: a missed sword stroke would have returned
the same miss for ever, and a second throw of dice the same throw. So each rule says which it is.

```
never_keeps            every try is rolled fresh: a sword stroke, a throw of dice, a cast of a line, a purchase.
keeps_until_changed    the outcome is kept under a key:

key(actor, rule, ids, terms, prepared) =
    (actor, rule.name, ids, terms, the version of the actor's own record and of every effect on the actor,
     the version of every record and effect in ids,
     and for an improvised act: the kind of attempt and what it relied on)
```

- Trying again on an unchanged world finds the key and returns the kept outcome, told as "as before".
- Any write to any record or effect in the key changes a version, so the key no longer matches and the try is rolled
  fresh. A weak try that eases a hold changes the hold's version, so the next try is a new roll against the easier band.
- Trying with a different tool is a different key, because the tool is one of the ids.
- The key starts with the actor, so a second character's try at the same thing is that character's own.
- The actor's own version is in the key `[pair 3]`. A character who has changed (hurt, rested, freed of an effect) is
  not handed an outcome rolled for who they were. It is a coarse key: any write to the actor, a purchase included,
  frees a new roll. I leave it coarse, by your word of 2026-12-01 that a player working the system is fine.
- For an improvised act, a different kind of attempt is a different try: picking a lock and kicking the door in are
  not the same act. Saying the same act in other words is the same key only if the judge names the same kind.

Which rules keep is a choice made rule by rule. For improvised acts it is your question 4 in section 18.

---

## 6. Asking the world `[review, point 2]`

Your rule `[owner: GOALS.md, the Stage 4 row]`:

> "A plausible request (a person, a place, a thing, a service, a piece of news, a tie to someone's past) is a question
> put to the world. The engine rules on it from what is already true: yes, yes at a cost, not here but somewhere else, or
> no. The ruling is kept, a no included, so asking again never re-rolls it. The model writes the particulars inside the
> ruling. What is made is real (it works with the game's mechanics and stays), never a facade. The player's skill, time
> and coin decide how they find out, never what is there. It is bounded, and what is never visited fades."

The second draft gave the model the yes or no, offered two of the four answers and three of the six kinds, and quoted
this row with the unmet sentence cut out. That was my error. Here **the model says what is being asked for, and the
engine rules.**

```
ask_world(actor, words, place) -> Answer:
    c = MODEL.classify(actor, words, place)               # one short call, closed answers; it decides nothing
    row = operation(RULES.world_question, actor, {place}, {}, c)        # its writes go the way every change goes
    return for_asker(actor, row.outcome)

RULE world_question:
    family      ask_world
    repeat      never_keeps                   # the kept answer is its memory
    protected   no
    may_write   KEPT_ANSWERS; a new part, way out, person or trifle at the place
    check:      blocked("ask_world", [actor])
    resolve(actor, {place}, {}, c):
        if c.same_as is a record or an effect:   return yes(it)     # the engine already holds it under another name
        k = c.same_as if it is a kept answer's key else key_of(place, c)
        kept = KEPT_ANSWERS.get(k)  or  rule_on(place, c)           # the WORLD'S answer. Nothing in it depends on who asked.
        if kept is not_here and kept.may_become_real and c.shown == yes and DATA.world.shown_binds:
            kept = to_be_made                 # the page put it in front of this character. Your question 1.
        return { k, kept, c }
    apply(outcome):
        if kept is to_be_made, or a yes not yet made: kept = yes(make_real(place, c))
        KEPT_ANSWERS[k] = kept

the world's answer, as kept:      yes(record) | at_a_cost(cost, how) | not_here(reason, may_become_real)
the answer one character is told: yes(record) | yes_at_a_cost(cost, how) | elsewhere(place) | no(reason)

for_asker(actor, kept):
    not_here:   p = the nearest place THIS character knows that has such a thing (the map and the goods tables)
                return elsewhere(p) if p else no(kept.reason)
    otherwise:  the same answer

key_of(place, c):
    a part, a way out, a place, a person or a service with a `which` from its table:   (place.id, c.kind, c.which)
    a thing with a family:                                                             (place.id, "good", c.which)
    anything else (a trifle, or `other`):                                              (place.id, "trifle", c.name)
```

What the model is asked:

```
MODEL.classify(actor, words, place) -> Classified:
    # shown to it: the things and effects on this character's list (their codes), this place's kept answers,
    #              the kind of place, and PAGES[actor] for this place
    same_as    the code of a thing or an effect on the list | the key of one of this place's kept answers | none
    kind       thing | part | way_out | place | person | service | news | tie | not_in_the_world
    which      part:     one of DATA.place_kinds[kind_of(place)].parts, or other
               way_out:  one of DATA.place_kinds[kind_of(place)].ways_out, or other
               place:    one of the kinds of place on the map, or other          # "the next building", "a ford"
               person:   one of DATA.roles, or other
               service:  one of DATA.services, or other
               thing:    one family of DATA.goods, or no_family
    name       a short name for it, for the narrator
    shown      yes | no          # did the pages this character was shown here put it in front of them?
    only for a trifle (a thing with no_family, or a part or way out that is `other`):
               size; up to 2 tags from DATA.tags; takeable: freely | with_effort | not;
               plausible_here: yes | no
```

What the engine rules:

```
rule_on(place, c) -> the world's answer:

    if c.kind == not_in_the_world:                         return not_here("nothing like that", may_become_real=no)
    if a record of this kind and `which` was here and is gone:
                                                           return not_here("it is gone", may_become_real=no)
                                                           # never called back by asking, nor by the page

    part or way_out, with a `which` from the table:
        chance = DATA.place_kinds[kind_of(place)].chance[c.which]      # never | 1 to 99 | always
        if chance is never:                                return not_here("none here", may_become_real=no)
        if over DATA.caps (made in this place, made today): return not_here("the place holds all it can", may_become_real=no)
        if roll_once(seed=(place.id, c.kind, c.which)) <= chance:   return yes (to be made in apply)
        return not_here("none here", may_become_real=yes)

    place:                                                 # another place close by
        return yes(the way out that leads to it) if the MAP holds such a place next to this one
        else   not_here("none near", may_become_real=no)   # the map is the engine's; a page cannot add to it

    person:
        return RULES.appear.rule_on(place, c.which)        # the engine's own rule for a person appearing, with its
                                                           # own caps: yes, or not_here(may_become_real=no)

    thing, with a family:                                  # one of the game's goods. The model's word never makes one.
        if DATA.goods says it is sold here:                return at_a_cost(its price, how="buy")
        if DATA.goods says it is found here:               return at_a_cost(time and a check, how="gather")
        return not_here("none here", may_become_real = DATA.world.unbacked_good_as_trifle)      # your question 7

    a trifle (a thing with no_family, or a part or way out that is `other`):
        if over DATA.caps.trifles_in_place:                return not_here("nothing more to be found here", may_become_real=no)
        if not c.plausible_here:                           return not_here("none here", may_become_real=yes)
        return yes (to be made in apply)                   # the one place the model's yes or no is used

    service:
        if someone here has a role in DATA.services[c.which].roles:
                                                           return at_a_cost(DATA.services[c.which].price, how=that person)
        return not_here("nobody here does that", may_become_real=no)

    news:   return RULES.news.rule_on(place, c)            # the frame is here; these two rules are NOT designed
    tie:    return RULES.ties.rule_on(place, c)            # in this document (section 17)

make_real(place, c) -> record:                             # called only from world_question's apply
    a part or way out from the table:   the engine's own making of a part: an id, its kind, tags from its kind, what it
                                        holds from the engine's tables; a way out leads where the map's rules say
    a trifle:                           make_thing(trifle, base=none, name=c.name, size=c.size, tags=c.tags,
                                                   takeable=c.takeable (a part that is `other` is `not`),
                                                   holder=place, origin={place, found}, known_by=all)
    a good the tables cannot back, when the page showed it and your answer to question 7 is "a trifle":
                                        a trifle with the name the page gave it. NEVER the game good itself.
    a person, a place:                  never. RULES.appear and the map decide those alone.

roll_once(seed):   a die decided by the campaign's own seed and this seed, and by nothing else. So within one campaign
                   the answer is the same for every character and every asking, and another campaign rolls its own.
                   An earlier form used this seed alone: every campaign's inn had the same back door.     [pair 3]
```

- **The engine rules.** For parts, ways out, places, people, goods and services the model only names the kind. The yes
  or no comes from the engine's tables, the map, the caps and one seeded die.
- **The game already makes such things.** Today a ruling can make a part of a place, a person or a thing, and it stops
  a place filling with whoever is called for `[measured: engine/ruling.py, make_room and appeared_today]`. It also
  refuses to call back a part that is gone `[measured: engine/ruling.py 252 to 255]`.
- **`DATA.place_kinds[...].chance` may be new data.** The game has tables for what a part of a place holds
  `[measured: data/rules/features.yaml]`. I have not checked that it has one for which parts a kind of place may have.
- **Shown on the page, or only hoped for** `[review, point 2]`. These are different promises. In the fleece record the
  first fault was the narrator inventing the find against its facts `[review; I read the trace]`. With `shown_binds`
  on, a character's reach for something the page showed makes it real unless a fact forbids it. With it off, that
  character is refused what the page showed and the narrator is told to put it right. Your own row pulls toward off:
  "What has been shown is not state" `[owner: GOALS.md, Bundle C]`. I recommend on. It is yours to decide.
- **The narrator is told what the world has said is not here** (section 10), so a kept "no" is not written into a later
  page `[reader 1]`.
- **A trifle's kept answer leans on the model.** Its key is a name, so asking for "some wool" after "a tuft of fleece"
  was refused is the same question only if `classify` says so (`same_as`). If it does not, the worst case is a second
  ruling on a thing that has no numbers `[reader 2]`.
- **Asking the world is free in a fight.** It is looking, not acting.
- **With several players:** the kept answer belongs to the place. What one character's question made real is there for
  all. Only the last step, `for_asker`, looks at who asked, and it keeps nothing.

---

## 7. Things taken

```
RULE take:
    family    take
    repeat    never_keeps
    protected yes
    lines     done: "Taken: {count} {thing}."    refused: "Not taken: {reason}."
    route(actor, {thing}):
        if thing.holder is a person, a creature, a body, or a keeper's care:
            return the game's own rule for taking from that holder, where it has one (loot);
                   where it has none: (something_else, {target: thing.holder, with: thing})
        if thing.takeable == with_effort:  return (something_else, {target: thing})       # judged as an act on it
        return none
    check(actor, {thing}, {count}, prepared):
        e = blocked("take", [actor, thing]);  if e: return refusal(e.label)
        if thing.takeable == not:             return refusal("it is fixed, or too big to carry")
        if not room(actor, thing, count):     return refusal("no more can be carried")
        return ok
    apply:    move(thing, actor, by=actor, count)
```

- The general offer `g2 take or gather` takes the player's words, so a thing the engine does not hold goes to
  `ask_world` first. A yes makes it a record and `take` runs. An answer of "found here, at a cost" goes to `gather`
  (section 5.2).
- **Taking what someone holds or keeps** is not designed as a rule of its own here. It falls to the improvised act,
  aimed at the holder, where an effect such as `distracted` on that holder eases it (section 1.4).
- **A single thing moves; a piece of a thing is a new thing.** Breaking a piece off something fixed is an improvised act
  that leaves a new trifle (section 8).
- A person shown or given a thing is told its name, where it first came from and what is written on it.
- **With several players:** two characters reaching for the same thing are two operations in the host's order. The
  second one's check finds the thing already held and refuses.

Doc 66 has the reasoning, and doc 68 is the build design for the first part of this. It does not build one `move()`: a
reader with the code open showed that the handlers cannot be lifted into one, so that waits for step 4.

---

## 8. An improvised act

This is the rule behind the general offer `g4 something else`. It is also how a hold is made, and how one is freed
"another way".

### 8.1 What the model is asked

```
MODEL.judge(step, L) -> Judgment:             # one call, when the step is REACHED, never earlier
    attempt      one kind from DATA.attempts: force | deftness | wits | persuasion | patience | ...
                 | cannot_happen(a reason from DATA.cannot)        # "I grow wings and fly away"
                 | does_not_act_on_it
                 | only_says_it_happened
    relies_on    up to 3 codes from L, or none                     # what real thing makes this work
    aims_to_end  the code of one effect noted on the target, or none          # "force the door" aims at its lock
    leaves       if it works, up to DATA.improvised.max_leaves results (starts at 2), each one of:
                   nothing
                   effect(kind from DATA.effect_kinds, on: a code, label: a few words)
                   mark(on: a code, words)
                   moved(thing: a code, to: a code)
                   moved_person(who: a code, to: a code of a part, a way out or this place)
                   new_thing(made_from: up to 3 codes, family from DATA.making or none, size, name, ends_up: a code)
```

**Judged when reached** `[review, point 3]`. The second draft judged several steps ahead in one call. Take "I cut the
rope, then lower her with it": the rope existed at the start, so the lowering would have been judged against a whole
rope. Judging ahead saved about a second in the worst case. It is removed.

### 8.2 The rule

```
RULE something_else:
    family      act.<the kind of attempt>        # act.force, act.deftness. A tag may block "act" or one kind of it.
    slots       target: a thing's code, an effect's code, or the player's words
                with:   up to 2 more, the same
    ask_model   MODEL.judge                      # its answer arrives as `prepared`, called j below
    repeat(actor):  keeps_until_changed if DATA.improvised.keep_outcome and not in_a_fight(actor)
                    else never_keeps             # your question 4 in section 18
    protected   yes
    may_write   what DATA.leaves allows, each through its owner; the clock
    lines       done, something written: "Done: {what was written}."
                done, nothing written:   "It did not work."
                refused:                 "Not possible: {reason}."

    facts(actor, ids, j):                        # one function, called in check and again in resolve.
                                                 # Inside one transaction the two calls see the same world.
        target   = ids[target]
        aimed_at = target if it is an effect
                   else the effect j.aims_to_end names, if it is on the target
                   else none
        relied   = [c for c in j.relies_on
                    if c is in ids                       # a thing the PLAYER'S step named
                    or c is an effect on the target      # a state of what is acted on
                    or c is this place]                  # the ground
        helped   = any(j.attempt in DATA.tags[t].helps  for c in relied  for t in tags_of(c))       # the enabler
        possible, not_possible = split j.leaves by valid(leave, actor, target)
        return all of these

    check(actor, ids, terms, j):
        if j.attempt is cannot_happen(reason):    return refusal(reason)
        if j.attempt is does_not_act_on_it:       return refusal("that does nothing to it")
        f = facts(actor, ids, j)
        e = blocked("act." + j.attempt, [actor] + every id in ids, except_effect=f.aimed_at)
        if e:                                     return refusal(e.label)       # a pinned character cannot act freely
        if j.leaves and not f.possible and not f.aimed_at:
            return refusal(the reasons valid() gave)
        return ok

    resolve(actor, ids, terms, j):
        f = facts(actor, ids, j)
        band = f.aimed_at.band if f.aimed_at else DATA.bands_for[j.attempt][kind_of(f.target)]
        if f.helped:                                       band = one step easier
        if eased("act." + j.attempt, [f.target]):          band = one step easier
        tier = roll(actor, j.attempt, band)
        if tier == strong and not f.helped: tier = success        # "otherwise it lands a tier weaker"
        return { tier, f }

    apply(outcome):
        writes = [the clock moves by DATA.improvised.minutes]     # outside a fight; in one it spends the action
        if f.aimed_at:
            if tier >= success: writes += end_effect(f.aimed_at, by=actor)
            elif tier == weak:  writes += ease_effect(f.aimed_at, by=actor)
        for leave in f.possible:
            if tier >= DATA.leaves[kind_of(leave)].least_tier: writes += write(leave, actor, tier)
        return writes                             # the row also carries tier and f.not_possible, for the brief

valid(leave, actor, target) -> yes | no(why):
    every code it names is a record in reach of the actor
    nothing in it states a fact a native rule owns          # hit points, coin, who is dead, a quest's state
    effect:        the kind may be on that kind of holder (DATA.effect_kinds[kind].may_be_on)
    moved:         the thing is not fixed; the new holder has room. A thing someone else holds may be moved only when
                   that someone is the target.
    moved_person:  RULES.move.may_carry(who, to, by=actor) says yes         # the move rule's own check, blocked() included:
                                                                            # a pinned man cannot be dragged clear
    new_thing:     what it is made from is in reach, and is used up or changed as DATA.making says.
                   A game good is NEVER made here: only a crude good of a family DATA.making lists, or a trifle.
    mark:          under DATA.caps.marks

write(leave, actor, tier):
    effect:        place_effect(kind, holder, label, by=actor, tier)     # band and length from the tables;
                                                                         # a native kind goes in through its owner
    moved:         from someone's hand: to where the judge said on a strong tier, to the ground of this place on a
                   plain success (DATA.leaves.moved.from_a_holder). Otherwise move(thing, to, by=actor).
    moved_person:  RULES.move.carry(who, to, by=actor)                   # the move rule makes the change
    new_thing:     move(make_thing(...), ends_up, by=actor), and what it was made from is used up
    mark:          MARKS.add(on, words)
```

- **The enabler** is your ruling: "An improvised act's strong success may match an ability's strength only when
  something real in the scene enables it (an object with the right tag, the ground, a state); otherwise it lands a tier
  weaker, so an ability stays the reliable route; a control still meets the target's resistance either way"
  `[owner: GOALS.md, the row of 2026-11-11]`. The last clause is why `place_effect` sends a native kind through its
  owner.
- **Only what the player's own step named can enable it** `[reader 2]`. The judge may say an act relies on the crowbar
  only if the step named the crowbar; otherwise only a state of the target, or the ground. So the reward is for what
  the player thought to use, not for what the judge noticed.
- **A row never says more than was done** `[reader 1, reader 2]`. If nothing the judge named can be done, the act is
  refused before any die is rolled. If some of it can, the rest is on the row as `not_possible`. If the roll was too
  weak to write anything, the line is "It did not work."
- **What belongs to a native rule goes through that rule.** Moving a person is the move rule's. An effect of a native
  kind is its owner's, and so is ending or easing one. The improvised act asks; the owner checks and writes.
- **The dagger.** "I knock the dagger out of his hand" leaves `moved(the dagger, to: this place)`. On a success the
  engine moves it, so the foe no longer holds one, and the brief says so. On a failure nothing moved, and the brief says
  the dagger is still in his hand.
- **An improvised act costs time,** so trying again is never free.
- **The model's choices that the engine takes on trust:** the kind of attempt; what the act leaves, within `valid()`;
  which of the things the player named it leans on; and the tags `classify` gave a trifle. Section 17 says so again.
- **With several players:** the judging runs on the acting player's card; the ledger key and `helped_by` carry the
  acting character's id.

### 8.3 Freeing a hold

```
RULE free:                                    # owned by the general store
    family    free
    repeat    keeps_until_changed
    protected no
    lines     done, ended: "Freed: {label}."    done, not ended: "Not freed: {label}."    refused: "Not tried: {reason}."
    offers(actor, reach):
        for e in GENERAL rows on anything in reach where actor in e.known_by:
            for w in e.ways_out:
                yield Offer(words="free: " + DATA.ways_out[w].words, fixed={effect: e.id, way: w}, slots=[])
    check(actor, {effect, way}, ...):   the holder is in reach; blocked("free", [actor, e.holder], except_effect=e)
    resolve:  band = e.band, one step easier if eased("free", [e.holder])
              tier = roll(actor, DATA.ways_out[way].attempt, band)
    apply:    success or strong: end_effect(e, by=actor)
              weak:              ease_effect(e, by=actor)
              fail:              nothing
```

A named way out asks the model nothing. Only "another way" (`g4 something else`, aimed at the hold's code) goes to the
judge.

---

## 9. Lasting effects in play `[review, point 4]`

**An effect binds whoever acts, whether or not they know of it,** because `blocked()` is asked inside every rule's
check, the improvised act's included, and every change goes through `operation()`.

```
world_moves() -> rows:                        # people, creatures, the law, the weather: once a round, for the whole world
    rows = []
    for each move the world's schedules call for:
        row = operation(rule, mover, ids, terms, none)
        if row is refused: the schedule takes its next choice
        rows.append(row)                      # each row carries its place
    return rows
```

- The world's own moves use no list and no model. They call rules directly. So a guard whose round takes him through
  the cellar passage meets the same check as a player, is refused by the bench he never saw wedged, and now knows of it.
- **What the world did is told in the same turn** `[reader 2]`. `round()` gathers these rows and hands them to the
  telling with the players' own, so a foe's blow is on the page it belongs to.
- In a fight, the foes' turn is the fight's own rule, run from here.

While an effect lasts:
- the engine refuses what its tags block, for everyone, and eases what its tags ease;
- a character who knows it sees it as a note on its holder and under `CANNOT`, and sees an offer for each named way out;
- the narrator is told it, under its holder, for those who can perceive it.

---

## 10. The telling `[review, point 5]`

Your decision `[owner: doc 42, decision 2, approved 2026-11-23]`: "For trades, items, kills and refusals, the engine
states the result before the prose, and the prose may not contradict it." And when a protected passage fails twice:
"the engine's lines alone." Doc 42 plans this as its step 4d; it is not built `[measured: doc 42, the status table]`.
Doc 69 designs it for the trial branch, and tells each step as it commits where this section tells once a round
(section 16.1).
The second draft said "the engine's checks stay as they are", which left it out.

It is built for whoever is in the place, from the start. A player alone is one viewer.

```
tell(rows, world_rows):                                  # rows: the players' rows by character (section 5.1)

    for each character v with rows this round:
        for row in rows[v] where shown_first(row):
            show(v, line_of(row))                        # the engine's own words, shown BEFORE any prose is asked for

    for each place P where a row or a world row happened:
        viewers = every character at P                   # whether or not that player typed this round
        facts   = the facts of every row at P            # the players' rows and the world's
        alone   = (viewers is one character)

        shared_facts = the facts that EVERY viewer perceives
        shared = narrate_checked(build_brief(P, shared_facts, person = "you" if alone else "third person"))
        for v in viewers:
            if shared: show(v, shared)                   # none means: the result lines stand alone

        if not alone:
            for v in viewers:
                own_facts = the facts v perceives that are not in shared_facts
                if own_facts:
                    own = narrate_checked(build_brief(P, own_facts, person = "you"))        # on v's own card
                    if own: show(v, own)
        for v in viewers: PAGES[v].add(what v was shown, P)

shown_first(row):  protected(row) or row is asked
protected(row):    its rule is protected; or it is a refusal; or its writes moved, made or used up a thing, or ended a life
line_of(row):      done: row.rule.lines.done.   refused: row.rule.lines.refused.
                   asked: the question, with the names of its candidates ("Which one: the oak torch or the pitch torch?")

narrate_checked(brief) -> a passage | none:
    draft  = MODEL.narrate(brief)
    faults = check_passage(draft, brief.rows)            # the engine's checks on prose (doc 69, c223)
    if not faults: return draft
    if no time is left in the turn for a second passage:
        return none if any fault is on a protected row else draft        # logged either way
    second  = MODEL.narrate(brief + every fault named together)
    faults2 = check_passage(second, brief.rows)
    if any fault in faults2 is on a protected row: return none           # logged "result_alone"
    return second                                        # for every other check the second answer stands, logged

build_brief(P, facts, person):                           # facts only. Never a code.
    what each row did, refused, did not try, could not do or asked, and why; as facts to tell in its own words
    the world's answers this turn; and what the world has already said is NOT here (P's kept answers)
    where the page had shown something the world refused: that the page was wrong, to be put right in the world's voice
    marks, said to be scenery: nothing anyone can or cannot do follows from a mark
    the scene as today: who is here and what they are like, what they remember, the place, the hour
    the lasting effects those viewers can perceive, under their holders
    what was taken, made or used up, with where each thing first came from
```

- **A committed action is never undone because its telling failed** `[owner: GOALS.md, Bundle C]`.
- **The scene's context stays as rich as it is today.** "Short instructions once a seat is trained" (section 12) means
  the rules text only, never the scene. In a paired study the rich brief did a little better, 21 good pages of 30 against
  18 `[review; AI graders, a small sample]`.
- **The checks are doc 69's:** sums and counts, read with no model, for the framework the code already has. They are
  noisy and ship counting only, so the guarantee is only as good as their aim; doc 42 says the same of its own
  `[measured: doc 42 line 1315]`.
- **Result first limits the harm; it does not make the page true.** In the dagger record the engine's line was on the
  screen and the page still said the dagger flew `[review; I read the trace]`. What removes that fault at its source is
  section 8: a success that says what it left.
- **A check of the passage by the model may be added later, as a trained seat.** It may send prose back. It may never
  undo or veto an action.
- **With several players:** each player is shown the result lines of their own rows. The shared passage holds only
  what everyone there perceives, is written once in the third person, and is never filtered afterwards for each viewer:
  prose cannot be redacted. What one character alone perceives is a passage of that player's own. Whose card writes the
  shared passage is your question 5.

Not taken: a closed vocabulary for the narrator, stock phrases for each tag, and a token budget. Each goes against a
ruling of yours.

---

## 11. A party round

Built last. It is the same `round()` as section 5.1, with more than one line. This section adds only the order.

```
order(plans) -> queue of (actor, step):
    one character:     that plan's steps, in order
    several:           DATA.party.order                  # your question 5. Until you decide, the pseudocode takes one
                                                         # step from each character in turn, in the party's standing
                                                         # order, starting one place later each round. The host
                                                         # records the order it committed in.
```

The order must not depend on which line reached the host first, or a recording could not be played back `[reader 2]`.

What `round()` already does for a party:

- **Nothing read early is trusted late.** Each step meets its condition, the list, the binding and the judging afresh
  when the host reaches it. A second player acting first cannot leave the first player's step standing on a world that
  is gone.
- **A step may wait on another player's act.** "I drag him clear once the beam is off him" is
  `only_if absent(the pinned effect's code)`. If it is reached before the lifting, it goes to the back of the queue
  once, with that player's later steps behind it, and is tried again after the others. If the condition still fails, it
  is `not_done` and told.
- **A step may wait on something that does not exist yet.** "While she's looking away, I take the ledger" cannot name
  an effect that the other player's song has not yet placed, so the reader writes `cannot_test`. In a party that step
  also waits once, and is then read again against the world as it stands, where "distracted" is now a noted effect. If
  it still cannot be tested, the player is asked `[reader 2]`.
- **The host runs every `operation()`.** The calls a step needs (a pick, a classifying, a judging) run on the card of
  the player whose step it is.
- **Credit follows contribution** `[review, point 3]`. The trial's design has the rule, and the second draft misquoted
  it: credit goes to "each actor whose committed attempt contributed"; "a character standing by is not"
  `[measured: doc 62, section 4.4]`. Here that is `helped_by`, written only by `ease_effect` and `end_effect`, which
  only a committed step calls. A step that arrives after the effect is gone runs against the world as it now is and is
  not in it.

What a party costs, and what is not designed:

- **The round is as long as its longest line.** Steps are committed one at a time, so one player's twelve improvised
  steps are waited for by everyone, and each of that player's calls is a trip across the network `[reader 1]`. The
  design leaves room to cut this later without changing it: every answer of the model names the codes it leaned on and
  every record has a version, so a card could work ahead and the host could accept an answer only when those versions
  are unchanged. That is not built into the pseudocode.
- **Whose card.** Your rule is that a ruling on a player's act is judged on that player's own card `[owner: GOALS.md,
  the multiplayer row]`. Doc 45 holds a working exception: until each player's card is wired in, a played party runs
  every call on the host's card `[measured: doc 45, question 6]`.
- **Group scenes:** "The trained adapters are off in group scenes until a third-person set is trained" `[owner]`.
- **A party that parts** is characters in different places. Each has a list of its own already, the world's moves run
  once a round for the whole world, and the telling is built place by place. How the clock is shared between
  characters who are apart is not designed here (section 17). Your order is party first, parting after.

---

## 12. The model's seats, and training

### 12.1 The seats

| Seat | What it answers | What the engine can mark as wrong, with nobody labelling |
|---|---|---|
| The reader (`read`, `read_step`, `pick`) | Steps: an offer, its slots, its terms, a condition | Little. The grammar already forces a legal answer. A legal answer is not thereby the right one |
| What is asked for (`classify`) | The kind of a named thing; whether the page showed it | Nothing |
| The judge (`judge`) | The kind of attempt, what it relies on, what it leaves | A thing relied on that the step did not name; a result `valid()` refuses. Not the kind of attempt |
| The narrator (`narrate`) | A passage | A draft the checks sent back, beside the rewrite that passed |
| A person's reply | Speech | The same |
| A check of the passage (later) | For each fact of the record: stated, contradicted or not mentioned | Nothing |

**Every answer is legal untrained. Nothing in this design makes an answer right, trained or not.** The second draft
said each seat was "correct untrained". That claimed more than the design gives `[review]`. What the structure does is
make a wrong answer fail safely: a term checked at the change, an empty slot that asks, a result line that says what
was done.

### 12.2 What is known about training

- **One round was run, on the reader only** `[measured: C:/Users/tstil/.codex/scratch/meravia-reader-next-round/REPORT.md]`.
  With 64 reviewed examples and about a minute and a half of training, exact readings went from 0 to 27 of 40 for Gemma
  12B. Full results for the player went from 2 to 3 of 40: the engine could not carry what the reader understood. That
  second number is the reason for sections 2.3 and 5.
- **A pipeline from logged play to adapters exists and was never run** `[checker: tools/LORA.md and the tools beside it]`.
- **The server can load adapters beside the base model, and a request names the one it wants**
  `[measured: llm/llama.py 135 to 140, llm/runtime.py 243]`. None is configured.
- **Of 60,364 logged calls only 760 can be used,** because the prompts kept changing `[checker]`.
- **A second, smaller model beside the 12B does not fit a 12 GB card** `[checker]`.

### 12.3 What the design asks of every seat

1. One fixed answer format and one fixed layout of the request, with a version. Nothing collected before a format is
   frozen is used for training.
2. The path to a trained seat, in order: freeze the format; write and review tens of examples; train; only then let
   logged play add more.
3. The engine's verdict is logged beside every call, for what the table above says it can mark and no more.
4. One adapter for each seat, on the one base model.
5. Short instructions once a seat is trained. The scene's context is not shortened.
6. Group scenes get their own narrator set, in the third person.

Every source I read puts training after the structure stops changing. This design changes every format.

---

## 13. What the model is asked, and the time

All my estimates, from one basis: about 0.4 s for a short call on your card (RTX 4070 Ti Super), and two to three times
that on a 3060. None of it is measured.

| Call | When | Your card |
|---|---|---|
| `read` | every line | about 1.1 s for one step; about 0.45 s more for each further step |
| `pick` | a slot filled from the player's words that the engine holds candidates for | about 0.4 s |
| `read_step` | a step that was `when_reached`, whose offer changed, or that waited | about 0.5 s |
| `classify` | a step names something the engine does not hold | about 0.5 s (it is shown recent pages) |
| `judge` | each improvised step, when reached | about 0.5 s |
| a person's reply | when one is spoken to | as today |
| `narrate` | every line; once more when a passage is sent back | as today |

- **An ordinary line of one step** is the reader and the narrator. Today's median turn is 6.6 s on your card
  `[measured earlier in this project]`.
- **The worst case does not fit the smallest card.** Twelve improvised steps on twelve new things is about 18 to 23 s
  before the narrator writes, so roughly 36 to 69 s on a 3060 against a target of 60 s for the whole turn. Your ruling
  of 2026-11-23 has your own card decide for now.
- **With several players** each player's calls run on that player's own card, so nobody's card carries another's line.
  The host's own work is code, plus the shared passage if you put it there. The round still lasts as long as its
  longest line (section 11).

---

## 14. Six cases walked through

### 14.1 "I'll buy two trail rations provided the pair costs no more than thirty copper."

```
read ->  step 1: offer a3 (buy from), slots [r1 Mara, name("trail rations")],
                 terms {count: said(2), limit: said(at_most 30)}, needs none, only_if none
bind ->  r1 is looked up in the step's own codes -> Mara's id. Slot 2 is `named`:
         MODEL.pick("trail rations", Mara's goods) -> trail_ration
operation(buy):
    check: stock 6; room to carry 2; price is 15 each, total 30; within(30, at_most 30); purse 100. ok
    apply: purse 70; Mara +30; her stock 4; one stack of 2 trail rations moved to the character
row  ->  done(buy, count 2, total 30)
tell ->  "Bought: 2 trail rations from Mara, 30 copper."   then the passage

had the price been 16 each:
    check: total 32, outside at_most 30 -> refused
    tell:  "Not bought: the price is 32 copper, outside the limit set."   then the passage. Nothing was spent.

"What would two rations cost?"  ->  offer a5 (ask the price). Its may_write is empty. It cannot spend.
```

### 14.2 "Pocket a tuft of the fleece for the shepherd." Then: "Show Corwyn the tuft and ask if she knows it."

```
turn 1
read ->  step 1: offer g2 (take or gather), slots [name("a tuft of the fleece")], count not_said
bind ->  the slot holds the player's words: ask_world
           classify: same_as none; kind thing; which no_family; name "tuft of fleece"; shown yes;
                     size tiny; takeable freely; plausible_here yes
           operation(world_question): rule_on: a trifle; under the cap; plausible -> yes
                     apply: a trifle "tuft of fleece" is made, holder=the pasture, origin={the pasture, found};
                            the answer is kept
operation(take): route: nobody holds it, it is takeable freely -> take.  move(the tuft, the character)
tell ->  "Taken: 1 tuft of fleece."   then the passage

turn 2      (the list now shows:  r6  a tuft of fleece   thing, carried   (found at the pasture))
read ->  step 1: offer show, slots [r6, r2 Corwyn]
         step 2: offer a2 (speak to), slots [r2 Corwyn], needs step 1, words "ask if she knows it"
operation(show): check holder of r6 is the character: ok.  Corwyn is told: a tuft of fleece, found at the pasture.
operation(speak): Corwyn's reply is written knowing she was shown it.
tell ->  "Shown: tuft of fleece to Corwyn."   then the passage

had the tuft not been held:  step 1 refused ("Not shown: ...") -> step 2 not_tried -> the narrator is told she was
                             never shown it.
```

### 14.3 "I knock the dagger out of his hand." (In a fight.)

```
read  ->  step 1: offer g4 (something else), slots [target r3 the fanatic, with r5 his dagger]
judge ->  attempt deftness; relies_on none; aims_to_end none; leaves [moved(r5, to: this place)]
operation(something_else):
    check:   not blocked; valid(moved): the dagger is held by the target: yes
    resolve: helped = no;  band = DATA.bands_for[deftness][person] = hard;  roll -> success
    apply:   move(the dagger, this place)
row   ->  done(something_else, deftness, success, writes [moved dagger]).  The fight's action for this round is spent.
world_moves -> the fanatic's turn: the fight's rule reads what he holds: no weapon. His row joins the telling.
tell  ->  "Done: the dagger is on the ground."   then one passage for the whole round

on a fail: no write. "It did not work." The brief says the dagger is still in his hand.
"I grab his dagger and stab him with it":  the grab is take, routed to something_else aimed at him. To the actor's hand
     needs a strong tier; a plain success drops it to the ground. The stab is a second step, and the fight's one action
     is spent: not_tried("the fight moved on").
with sand thrown first (a "blinded" effect on him whose tag helps deftness): the judge may rely on that effect because
     it is a state of the target. helped = yes, the band eases one step, and a strong success keeps its full strength.
```

### 14.4 "Is there a back door?"

```
read ->  step 1: offer g3 (ask the world for), slots [name("a back door")]
ask_world:
    classify: same_as none; kind way_out; which back_door; shown no
    operation(world_question):
        rule_on:  DATA.place_kinds[inn].chance[back_door] = 70;  roll_once(seed) = 41 -> yes
        apply:    a way out "the back door" is made, leading where the map's rules say (the yard)
                  KEPT_ANSWERS[(the inn, way_out, back_door)] = yes
row  ->  answer(yes, the back door)
next turn the list shows:  r7  the back door   way out

had the die said no:   kept as not_here(may_become_real = yes).
    asking again, in any words:      classify names the kept answer; the same not_here; no die is rolled.
    a second character asking:       the same not_here. Told as "no", or as "elsewhere" if that character knows
                                     a place with one.
    the narrator, from then on:      is told there is no back door here.
    a page shows one all the same, and the character reaches for it:
                                     shown yes, and shown_binds is on -> it is made real now, for everyone.
"Is there a healer here?" in a hamlet with none:  kind person, which healer -> RULES.appear says not_here ->
                                     told as elsewhere(the town two hours east), a place this character knows.
```

### 14.5 "I wedge the bench across the cellar passage."

```
read  ->  step 1: offer g4 (something else), slots [target r2 the cellar passage, with r3 a bench]
judge ->  attempt force; relies_on [r3]; leaves [effect(kind barred, on: r2, label "wedged shut with a bench")]
operation(something_else):
    check:   valid(effect): "barred" may be on a way out: yes
    resolve: the step named the bench, and its tag "heavy" helps force -> helped = yes -> the band eases one step
             roll -> success
    apply:   place_effect(barred, the passage): its owner is "general" -> GENERAL.add(tags [wedged_shut],
                 band and length from DATA.effect_kinds[barred], ways_out [pull_free, break],
                 known_by = everyone who was there)

later, world_moves(): a guard's round takes him through the passage
    operation(move, the guard, {through: the passage}):
        check: blocked("move.through", [the guard, the passage]) -> the row -> refused
    the guard now knows of it; his schedule takes its next choice.

later, the list of any character who knows of it:
    r2  the cellar passage    way out    [e1 wedged shut with a bench]
    a11 free: pull it free   (e1 wedged shut with a bench)
    CANNOT  a1 on r2: wedged shut with a bench
```

### 14.6 Two players, one round. A: "I lift the beam off the carter." B: "I drag him clear once the beam is off him."

```
both lists show:   r4  a carter   person   [e1 pinned under a beam]        (both characters were there to see it)
                   a7  free: lift it   (e1 pinned under a beam)

read (each on its own card, at once)
  A ->  step 1: offer a7 (free: lift it)
  B ->  step 1: offer g4 (something else), slots [target r4 the carter], only_if absent(e1)

order: one step from each in turn. Suppose B's comes first.
  B step 1:  holds(absent(e1))? no. A still has a step, and B has not waited: B's step goes to the back.
  A step 1:  operation(free): roll against the hold's band -> success -> end_effect: the hold ends; helped_by = {A}
  B step 1 again:  absent(e1) holds now.
             judge -> attempt force; leaves [moved_person(the carter, to: this place)]
             check: valid(moved_person): RULES.move.may_carry: he is no longer pinned: yes
             roll -> success -> RULES.move.carry
credit:   the hold was ended by A's committed step: A. B's step came after it was gone and is not in helped_by.
tell:     A: "Freed: pinned under a beam."   B: "Done: the carter is clear."
          then one shared passage in the third person, for both.

had A's roll been weak: ease_effect: the band eases and A is in helped_by, but the carter is still pinned.
     B's step is not_done and told: "the beam is still on him".
```

---

## 15. Adding something new

| To add | You write |
|---|---|
| A new way of acting | One rule in the form of section 2.1. Nothing else changes: its offers appear on the list by themselves. |
| A new tag | One row of `DATA.tags` |
| A new kind of lasting effect | One row of `DATA.effect_kinds`, naming its owner and its tags |
| A new term | One row of `DATA.term_types`, and the rules that take it |
| A new kind of attempt, way out, crude good or service | One row of data each |
| A new kind of scene | Rules that publish their offers when that scene is on, and how many actions it allows |
| A new seat for the model | A fixed format, a grammar, the engine's check, and later an adapter |

Whatever is added takes `actor`, says whose each thing it stores is, writes its result lines with no person, and has a
test with a second character (section 0.6).

Where this meets the present code `[measured: CLAUDE.md]`: the turn is `scenes/world.py turn()`, which runs operations
(`engine/operation.py`); answer formats live in `llm/contracts.py`; numbers and content live in `data/` and are checked
at startup by `engine/data_check.py`; tests are plain scripts in `tools/sim`.

---

## 16. How to build it: a trial, not a contract `[review]`

The second draft said every rule in the game must be rewritten in this form once. I withdraw that as a first step. This
document has been broken by every reader so far, and the review is right that it should guide a playable trial before
it binds anything.

**This file is not everything a builder needs.** Steps 1 and 2 below have their own documents and cannot be built from
this one. Each later step would need its own design with its tests, as docs 68 and 69 are for steps 1 and 2.

The parts can be built one at a time, each useful without the next. This is the order I would suggest **if** you approve
the design. I am not proposing a build here. The last column is what each part must do now so that several players fit
later; its test runs for a second character.

| Step | What | Where it is specified | Model? | For several players, now |
|---|---|---|---|---|
| 1 | Things held one way: every move leaves a row that says whose it was; a thing in hand can be shown; a keepsake is an item | Doc 68, which replaces doc 66a (eleven questions, two decided on 2026-12-02) | Four of its five features need none; the fifth asks one short question | A holder is an id. A second character's pick-up leaves the first's pack untouched. |
| 2 | The result first: in a step that wrote a protected row the engine's own lines come before its prose, and a silent one is given a line; a passage is held to counts and sums | Doc 69, which redesigns doc 42's rows 4b to 4d (those stand until you approve a change; seven questions, one decided) | No | Lines name no person. The checks read one character's rows. |
| 3 | The effect view, the tags table, `blocked()` and `eased()` inside two or three rules' checks; the general store for any holder (new: c210 keeps one need, on a road stop's own record `[pair 4]`) | Sections 1.3, 1.4, 8.3, 9 | No | `known_by` and `helped_by` hold ids. A block stops a second character and a guard alike. |
| 4 | Offers, slots and terms for a few rules; the reader under a grammar, behind a setting, beside today's reader | Sections 2 to 5 | Yes | `round()` takes lines by character id, even with one. A step keeps its own codes. Nothing on a module. |
| 5 | Asking the world | Section 6 | Yes | The kept answer is the place's; only `for_asker` looks at who asked. |
| 6 | The improvised act | Section 8 | Yes | The ledger key starts with the actor; credit is by `helped_by`. |
| 7 | The party's order | Section 11 | Yes | The order across players, and the card for the shared passage. |

**The comparison the review proposes** is the right kind of evidence: the same saves, things and narrator; a clue a
player can later show someone; an unfamiliar way to free someone; checked through the final page and a reopened save.
I would add four things.
1. Both sides need step 1 first, or the comparison only measures the fleece fault again.
2. The freeing scene needs a third side: the holds prototype, since that is the rewrite you have under way.
3. Two scenes on day one cannot test what this design claims for a long campaign or a party. "The ordinary path does as
   well" would mean "do not rebuild now", not "the list is wrong".
4. The bars are written before the run, and you read the pages yourself. AI graders have not predicted play here.

### 16.1 Where docs 68 and 69 differ from this document

Docs 68 and 69 were written after this one, against the code, and read three times by readers who had the code open.
**Where they differ from this document, they stand and this does not.** The differences are real, and a builder who
reads all three will meet each of them `[pair 3]`.

| This document | Docs 68 and 69 | Why they differ, and what becomes of it |
|---|---|---|
| One function, `move()`, changes who holds a thing. Its row is `moved`, with `was` and `now`. | Each of today's handlers stays. One function, `ledger.moved`, writes the row of every move, with `of` and `transfer {name, n}`. Two kinds are new (`stored`, `sold`), and four moves that left no row now leave one. | The handlers cannot be lifted into one function at once: there are experimental branches and 28 callers of `to_pack` `[reader]`. One `move()` is where it ends, once the rows are alike. |
| A thing's first place is `origin` | `came_from` | An item already has a field named `origin` `[code: core/models.py]` |
| A trifle | A keepsake | The code already uses "trifles" for something else `[reader]` |
| A carried trifle has a cap of its own (section 1.6) | A keepsake takes one of the pack's slots | Room of their own touches every place that asks whether a pack has room (doc 68, question 8) `[pair 4]` |
| `size` and `takeable` are on the thing (section 1.2) | A keepsake has neither. `takeable` is one of the model's three answers, kept in the place's answer. | A keepsake is today's `Item`, which has no such fields `[pair 4]` |
| A kept answer is filed under the kind the model named: (place, kind, which) | Kept on the place, and found by the game's own test that two names are one thing | Step 1 asks about one sort of thing only. The kinds arrive with step 5, and the answers kept until then are dropped, not carried over `[pair 4]`. |
| The model's `classify` names one of six kinds, and the engine rules | `thing_reading` gives three short answers about a thing, and the engine rules | The same split of work, for one kind. Step 5 widens it. |
| A refused step is told and the line goes on; only steps that named it in `needs` are held back | A refusal halts the rest of the line when the handler says the rest leans on it, as today | Steps have no `needs` until step 4. Doc 69 writes a row for what was left unrun, so nothing vanishes meanwhile. |
| Steps not run are `not_tried`; a player's own condition failing is `not_done` | Both are today's kind `not_done` | The kind exists and the narrator is already told it. The two are split at step 4. |
| A question the engine asks back is a row of its own, `asked`, kept under its character | A sale that stops to ask who buys writes `not_done` | One new kind fewer now. `asked` arrives with step 4, with the store that keeps the question. |
| A row is protected when its rule says so, or by what its writes did | A row is protected by its kind, from a list in data | There are no rules in this document's sense yet. The list is what `rule.protected` is filled in from. |
| A rule owns its result lines (`rule.lines`) | Handlers keep their own lines. The engine puts a step's mechanical lines and marked results before its prose, and gives a silent step a told line. | There are no rules yet to own a line, and the engine cannot tell which printed line tells which row |
| The telling is once a round: every result line, then the passages | A step's own lines are shown when the step commits, ahead of its prose | Today's turn tells as it goes. Doc 69 does it in one function, `settle_page`, and that is where the order changes when a round is built. |
| `check_passage` gives faults "on a protected row" | Two checks that read numbers, each with a mode and a setting for withholding | Nothing that reads prose without a model can say which row a fault is on |

**What this means for the later steps.** Steps 3 to 7 are still specified only here. Each needs a design of its own,
written against the code as steps 1 and 2 were, before anyone builds it.

---

## 17. What it leaves open

About the model:
- Whether it picks the right offer. The grammar promises a legal one.
- Whether it keeps a condition the player set. If it writes `only_if none`, nothing in the engine can tell.
- The judge's kind of attempt, what an act leaves within `valid()`, and which named thing it leans on.
- A trifle's "plausible here", its tags, and whether a new asking is the same as an old one.
- Whether it tells a mark as scenery and not as a barrier.

Not designed here:
- **"Wait until something happens."** A condition is tested once and does not wait for the world.
- **Taking what someone holds or keeps,** as a rule of its own. It falls to the improvised act.
- `RULES.news` and `RULES.ties`. Two of your world rule's six kinds have a frame and no rule.
- A promise made in a person's speech, and what a substance does.
- A part of a place that is none of the place's kinds ("the roof") is a fixed trifle: it can be looked at and marked,
  not entered.
- "All of them except": a line about many things is one step each, up to 15.
- How the world's schedules choose again after a refusal.
- The values in every data table of appendix A. Only their shapes are given.
- The rules of section 2.5 are sheets. Each would be worked out against the handler the game has today.

For several players:
- The order of steps across players, and whose card writes the shared passage (your question 5).
- How the clock is shared when characters are apart, or when one character's step spends time in a round. The `wait`,
  `move`, `gather` and improvised rules all write the clock, so this must be settled before a party is played. It is
  doc 45's matter.
- Working ahead on each card to shorten a round (section 11).
- The words of older engine lines for a group ("you" against a name) wait for the group work, by your answer of
  2026-11-24.

For a builder `[pair 3]`:
- **Nothing here says which module of today's code each part keeps, extends or retires** `[pair 4]`. The code already
  rules improvised acts and keeps their rulings (`engine/act.py`), already has tags on things
  (`data/rules/objects.yaml`), and already asks the model before a transaction (`engine/asked.py`). Steps 3 and 6
  built from this document alone would put a second of each beside them. That map is the first thing the next design
  owes.
- **A fight's effects are on fighters that live only in memory while the fight runs** `[pair 4: engine/effects.py 108,
  engine/afflictions.py 32; not opened by me]`. They have no id to look them up by, so `effects_on(id)` cannot read
  them as written.
- **Every native store of effects needs five functions it does not have:** `effects_view`, `land`, `ease`, `credit`
  and `end`. Each is new work inside a rule that exists (the fight, moods, afflictions, the states of a place's
  parts), and none is designed here. Step 3 is not small.
- **Steps 3 and 7 have no survey of the code behind them.** Step 3 leans on a view no store offers yet. Step 7 leans
  on a round across players that nothing in the code holds.
- **This document's `operation(rule, actor, ids, terms, prepared)` is not today's.** Today an operation is a block a
  handler runs inside (doc 69 section 1.1), with no `check`, `resolve` or `apply`. How one becomes the other, rule by
  rule and with both alive in one turn, is not designed.
- **The repeat key is coarse** (section 5.5).

Other:
- A clever act that leans on a thing nobody tagged is under-rewarded.
- The result-first guarantee is only as good as checks that read prose without a model.
- Rooms the engine makes real may be hollow.
- Every format here is new. Training starts again from reviewed examples.

---

## 18. Yours to decide

1. **Does reaching for something the page showed make it real?** (`shown_binds`, section 6.) I recommend yes. Your row
   "What has been shown is not state" pulls the other way. With no, a character is refused what the page showed.
2. **The embedder's cut.** Doc 39, which you approved, narrows what the reader is shown by meaning. This design does not.
3. **Further calls about the same line.** Your one-reader decision says the line is read once. `pick`, `read_step`,
   `classify` and `judge` are more calls about parts of it.
4. **For an improvised act, is the die kept with the ruling?** Your reuse rule keeps the ruling: "the same act under
   unchanged circumstances reuses its ruling" `[owner: GOALS.md]`. Today the die is rolled again on each line
   `[checker]`. Here it is one setting, `DATA.improvised.keep_outcome`.
5. **The order of steps within a party's round,** and whose card writes the shared passage.
6. **May a kit good have a crude grade** made from real things (doc 66, question 3)?
7. **When the page shows a good the engine cannot back:** a trifle told as no use, or "none here" (doc 66, question 4)?
   Here it is one setting, `DATA.world.unbacked_good_as_trifle`.
8. **When to train.** Every source says after the formats stop changing.
9. **The trial of section 16:** whether to run it, with which sides, and to what bars.

Docs 68 and 69 carry their own questions, eleven and seven. Three of those were decided on 2026-12-02 and are
recorded there. Doc 68's question 3 is question 1 above.

---

## 19. What changed in this draft, and where each change came from

| Change | From |
|---|---|
| Terms and conditions on a step; rules declare them and check them at the change; a question and an order are different offers | The review, point 1 |
| An empty slot is never filled by a guess | The same recorded hours; mine |
| `ask_world` replaces "is it here?": the model names the kind, the engine rules, four answers, a gone thing stays gone | The review, point 2; your Stage 4 row |
| Shown on the page against hoped for, as one setting that is yours | The review, point 2 |
| An improvised step is judged when reached, never ahead | The review, point 3 |
| Credit by contribution (`helped_by`) | The review, point 3; doc 62 |
| Effects keep their own stores and are read through one view; a general store for what has no home | The review, point 4; doc 65 |
| `blocked()` inside every rule's check, so an effect binds the world's own moves | The review, point 4 |
| Each rule says whether a repeat keeps its outcome | The review, point 4; and the second draft's ledger would have frozen fights, which I found checking it |
| Result lines first; a protected passage that fails twice gives the lines alone | The review, point 5; your decision in doc 42 |
| The scene's context stays rich | The review, point 5 |
| "Legal untrained", not "correct untrained" | The review |
| A trial before a contract; a build order in separate parts | The review |
| Every part says how it fits several players; result lines name no person | Your words of 2026-12-02; doc 45's eight rules |
| One `round()` for one player or many; the telling built for whoever is in the place | Your words of 2026-12-02; both readers |
| A step keeps the codes of the list it was read against | Reader 1 |
| A fight keeps its rounds; only a step carried out spends its action | Readers 1 and 2 |
| The improvised act is a rule like any other: it runs through `operation()` and asks `blocked()` | Reader 1 |
| A row never says more than was done; moving a person goes through the move rule | Readers 1 and 2 |
| Kept answers hold nothing that depends on the asker; a kept "no" is told to the narrator; the page can still make it real | Reader 1 |
| The world's answer is an operation like any other; a good is never made real by the page | Reader 2 |
| A question the engine asks back is shown as the engine's line, kept under its character, and read with the next line | Readers 1 and 2 |
| A step that waits takes its player's later steps with it; a step can need only an earlier step; the condition is tested before the world is asked | Reader 2 |
| Effects have a version, and are eased and ended only through their owner | Reader 2 |
| The world's own moves are told in the same turn | Reader 2 |
| Stores for a character's last turns and the pages they were shown; `known_by` set on everything made; stacks of identical things | Reader 2 |
| Only what the player's step named can enable an act; an improvised act costs time; no kind of effect without tags | Reader 2 |
| The `eases` column is read; a condition may test an effect; an act may aim to end an effect on its target | Reader 2 |
| The rules a first build needs, as sheets (section 2.5) | Reader 2 |
| The die, and the shape of every data table (appendix A) | Reader 1 |
| The list split into things, offers and what is known to be refused; three kinds of slot | Mine, to make it buildable |
| Pseudocode for every mechanism, and six cases walked through | Your request |
| `move()` gives back the record it ended in; `blockers()` gives every blocking effect; a model's codes are looked up in the list that call was shown; the repeat key holds the actor's own version; the world's die is seeded by the campaign | The third pair |
| Where docs 68 and 69 differ from this document, and that they stand (section 16.1) | The third pair |

Unchanged from the second draft: the list built from state; steps bound when reached; the enabler rule; one way of
holding things, trifles and crude goods; a shared passage in the third person; seats with fixed, versioned formats and
one adapter each.

---

## 20. How far to trust this

- **It is my own proposal and its third draft today.** One critic found nine contradictions in the first draft. The
  review found five serious holes in the second, and I found one more checking it. Two newcomers found the faults below
  in the third. Each form was broken by the first reader who tried ordinary lines on it.
- **Nothing here has been built or measured.** Every time in section 13 is an estimate.
- **Training is shown for one seat only,** the reader.
- **Scores from readers have failed to predict play in this project.** That includes the review's 68 and my own blind
  readers' numbers.

### 20.1 The first newcomer's reading

One reader (Opus), given this file and nothing else, was asked whether they could build from it, and walked nine player
lines through the pseudocode that are not the examples above.

**What they found.** Ten things they could not build without guessing, thirteen contradictions, a fault on eight of the
nine lines, and nine places where several players would have forced a change and not just an addition. The worst: codes
going stale between steps; fifteen actions in a fight before the foe moved; a success that hid a dropped result; a
pinned character acting freely; kept answers that depended on the asker; a telling written for one player.

### 20.2 The second newcomer's reading

A second reader (Opus), again with this file alone, checked each correction made after the first reading and walked
nine new lines.

**Their answer to "could a newcomer build the first four steps from this file?" was no.** Of the eleven corrections
they checked, they judged three made, six made only in part, and two only claimed. Their reasons, and what was done:

| Found | What was done |
|---|---|
| Steps 1 and 2 are other documents' plans | Said plainly (section 16). They were then specified in doc 66a and doc 42; since then docs 68 and 69 design them. |
| Only `buy` was written out as a rule; gathering could never happen; nothing could hold "lit" | Sheets for the rules a first build needs; `gather` reached from the world's answer; `use` places and ends effects (sections 2.5, 5.2) |
| A step that waited went behind its own player's later steps; a step could need a later step | It takes them with it; the grammar allows only earlier steps (sections 4, 5.1) |
| The world was asked, and changed, before a step's condition was tested | The condition is tested first (section 5.1) |
| Asking the world changed the world outside `operation()` | It is a rule and an operation (section 6) |
| The world's own moves were never told | Told in the same turn (sections 5.1, 9, 10) |
| A question asked back reached the player only through prose, and a second question overwrote the first | Shown as the engine's line; a list; candidates given to the next reading under its own codes (sections 4, 5.1, 10) |
| Refusals, questions and looking around spent the fight's action | Only a step carried out does (section 5.1) |
| An effect had no version, so a weak try at freeing returned "as before" for ever; effects were changed past their owner | `version`, `ease_effect`, `end_effect` (sections 1.3, 5.5) |
| The reader's history and the pages shown had no store; `known_by` was never set on made things; identical things had no count | Sections 1.2, 1.5 |
| The judge could lean on anything in reach | Only on what the step named, a state of the target, or the ground (section 8.2) |
| A page could make a game good real | Never; at most a trifle, by your question 7 (section 6) |
| A label under a kind with no tags could be told as a barrier that blocked nothing | That kind is removed (section 1.3) |
| Viewers were only those who typed; the shared passage's contents were not defined | Everyone in the place; what all perceive, then each one's own (section 10) |
| The party's default order depended on the network | A fixed, recorded order (section 11) |
| Nothing read the `eases` column; a condition could not test an effect; an act on a door could not end its lock | Sections 1.4, 2.3, 8.1 |

**Not corrected, and in section 17:** taking from someone as its own rule; "wait until"; "all except"; a roof that is
not one of the place's parts; how the clock is shared in a party; rewording an act to roll again.

**Nobody has read these corrections.** They touch most sections, and on this document's record the next reader will
find more.

### 20.3 What I take from two readings

- **The faults are getting smaller but not fewer.** The first reading found faults in the idea (stale codes, a fight
  without rounds). The second found mostly unfinished corrections and missing detail, and four real faults of its own
  (the waiting order, the world changed outside an operation, effects without versions, the world's moves untold).
- **One document cannot be both the design and the build plan for a whole engine.** Reading it again will go on finding
  gaps, because most of what is missing is detail that belongs to one build step at a time.
- **What I would do next is not a fourth reading.** It is a build plan for one step, small enough to be read until
  nothing is found and then tested in play: step 1 already has one (doc 66a), and step 3 is the next that needs no
  model. That is a recommendation, not something I have started. (Written before docs 68 and 69. Section 20.4 says
  what three rounds of reading those two taught, and it changes this advice.)

### 20.4 The third pair, with the code open

On 2026-12-02 you asked for a new pair to read all three documents (this one, doc 68 and doc 69), one for the quality
of the design and one for whether they could build it. Both had the code and none of the project's other writing.

**Their verdict on this document:** "a sound direction, but not yet a guide anyone could build from" (the quality
reader), and not usable as the guide for the later steps' build designs (the build reader).

| Found | What was done |
|---|---|
| A kept outcome ignored a change in the actor | The actor's own version is in the key (section 5.5) |
| The first blocking effect hid the others, so a known block could be missing from CANNOT | `blockers()` (sections 1.4, 3) |
| The judge's codes were looked up in the plan's list, not the list the judge was shown | Section 3 |
| The world's die gave every campaign the same answer | Seeded by the campaign (section 6) |
| After a split or a merge, a caller of `move()` held the wrong record | It gives back the record it ended in (section 1.2) |
| Docs 68 and 69 contradict this document in a dozen places and nothing said which stands | Section 16.1 |
| Each native effect store needs five functions it lacks; steps 3 and 7 rest on nothing surveyed; this `operation()` is not today's | Not mended. Said in section 17. |

**What I take from it.**

- **This document is a direction, and I should stop calling it something to build from.** Its header said "written
  to be built from". Three readers have now said it cannot be, and the two step designs written after it had to
  depart from it in a dozen places to fit the code.
- **Reading with the code open finds a different kind of fault** than reading the file alone: not gaps in the
  writing, but places where the design does not fit what is there. Every later step needs that kind of reading, and
  before that a survey of the code it touches.
- **Paper has stopped converging for the hard parts.** In docs 68 and 69, two features (c216, c219) were judged
  buildable in every round. Four (c217, c220, c221, c223) failed every round, each time for a new fact about the
  code, and one (c218) passed a round and failed the next. For those five the next useful thing is a builder with
  a test written first, not a fifth reading. That is a recommendation; this session writes documents only, and
  nothing is started.
- **Nobody has read the patches of 2026-12-03.** My own check of them found one fault: `blocked()` had been given a
  new argument that none of its callers passed. It now takes the one acting from its subjects.

### 20.5 The fourth pair

On 2026-12-03 you asked for another round, after my own check, with each reader saying why. Their reports are kept
word for word in `docs/design/69_step2_result_first/` (`R4_build_reader.md`, `R4_quality_reader.md`).

**On this document.** The quality reader: "sound in its central split: the model names and judges, the engine rules,
and the result comes first. It is not ready to guide steps 3 to 7." The build reader: a build design for step 3 could
not be written from it.

| The reason given | What was done |
|---|---|
| It never says which module of today's code each part keeps, extends or retires, though the code already rules improvised acts, keeps rulings, has tags and asks the model before a transaction (quality: "what I would change first") | Not mended. It needs a survey of those modules that I have not made. Section 17 now names it as the first thing the next design owes. |
| There is no design for running this document's operation beside today's (quality) | Not mended. Section 17 had said so. |
| A fight's effects are on fighters that live only in memory, with no id to find them by, so the one view of effects cannot read them as written (building: a blocker for step 3) | Not mended. Section 17. |
| "The holds of c210 are its start" is not so: c210 keeps one need on a road stop's own record (building) | Corrected in section 16 |
| Step 1 files a kept answer one way and step 5 another (quality) | Step 1's are now found by the game's own test of names, which is nearer to a kind. They are still dropped at step 5, and section 16.1 says so. |
| Section 13's worst case is already over the time limit, on a grammar nobody has measured (quality) | Not mended. It is a measurement and needs a window from you. |
| Three differences from docs 68 and 69 were missing from section 16.1, and one row there miscounted the new kinds (building) | Section 16.1 |

**What I take from it.** Nothing here changes my reading of this document: it is a direction. The fourth pair agree,
and they name the first debt more exactly than I had: a map from each part to the code that already does some of it.

---

## Appendix A. The data tables

Shapes only. Every value shown is an example to make the shape plain, not a decision. Where the game has such a table
today I have not checked, unless a line says so.

```
DATA.tags            tag -> { blocks: [family], eases: [family], helps: [kind of attempt] }
                     wedged_shut: { blocks: [move.through], eases: [], helps: [] }

DATA.effect_kinds    kind -> { owner, may_be_on: [kind of record], tags: [tag, at least one],
                               band: {weak, success, strong -> band}, ends, ways_out: [way out] }
                     barred: { owner: general, may_be_on: [way_out, part], tags: [wedged_shut],
                               band: {success: moderate, strong: hard}, ends: when_freed, ways_out: [pull_free, break] }
                     lit:    { owner: item_state, may_be_on: [thing], tags: [burning], ... }

DATA.ways_out        way out -> { words, attempt }
                     pull_free: { words: "pull it free", attempt: force }

DATA.attempts        kind of attempt -> { check }            # which of the character's scores it uses
                     force: { check: might }

DATA.bands           band -> the number to beat              # trivial, easy, moderate, hard, severe
DATA.bands_for       kind of attempt -> kind of record -> band
                     deftness: { person: hard, thing: moderate, way_out: moderate }
DATA.tiers           tier -> the range of margins            # fail, weak, success, strong

DATA.leaves          kind of result -> { least_tier }, and for `moved`: from_a_holder: { to_ground: success, to_actor: strong }
                     effect: { least_tier: success }   mark: { least_tier: weak }   new_thing: { least_tier: success }
DATA.making          family of crude good -> { made_from: [tags], used_up: yes | no }
DATA.cannot          the closed reasons an act cannot happen: no_such_power, not_in_this_world, ...
DATA.improvised      { max_leaves: 2, keep_outcome: yes | no, minutes: how long an improvised act takes }

DATA.term_types      section 2.3
DATA.general_offers  g1 to g4, section 3
DATA.goods           good -> { family, price, weight, where it is sold, where it is found, gather: {minutes, check, band},
                               use: { on: none | [kinds or tags], does: [place_effect(kind) | end_effect(kind) |
                                      restore(n) | read], uses_up: yes | no } }
DATA.sizes           { carry: {tiny, small, large -> how many}, holds: what a thing or a part of each size can hold }
DATA.place_kinds     kind of place -> { parts: [kind], ways_out: [kind], chance: {kind -> never | 1 to 99 | always} }
                     inn: { parts: [hearth, cellar, kitchen, stable], ways_out: [front_door, back_door],
                            chance: { cellar: 60, back_door: 70, stable: 50 } }
DATA.roles           the roles a person can be made in       # the game has these today [measured: engine/ruling.py]
DATA.services        service -> { roles: [role], price }
DATA.world           { shown_binds: yes | no, unbacked_good_as_trifle: yes | no }
DATA.fight           { actions_a_round: 1 }
DATA.party           { order, shared_passage_card }
DATA.reader          { turns: how many of a character's last turns the reader is shown }
DATA.classify        { pages: how many of a character's last passages classify is shown }
DATA.caps            every bound of section 1.6, and count
DATA.lines           rule -> { done, refused }, with no person in them
```

Helpers used above that belong to the game or to another document:

```
score(actor, check), die(actor)        the game's own check                              [not opened for this document]
price, stock, purse, room              the game's own trade and carrying
fight_of(actor).actions_left / spend_action     the fight's own count of a round
RULES.appear                           the engine's rule for a person appearing          [measured: engine/ruling.py]
RULES.move.may_carry, RULES.move.carry the move rule's own check and write, for moving someone else
the MAP                                which places lie next to which, and how long the way is
check_passage                          doc 69, features c223 and c224
order(plans) for a party               your question 5
```
