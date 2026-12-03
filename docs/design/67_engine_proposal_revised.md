# 67. The proposed engine, revised

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner. Third draft, corrected after a newcomer's reading.**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What this draft is for.**
1. The points I agreed with in the review you gave me on 2026-12-02 are folded in. Section 19 lists each one.
2. It is written so that someone who has never seen this project can read it and build it. Every mechanism is given in
   pseudocode, section 14 walks six cases through it, and appendix A gives the shape of every data table.
3. Every part says how it fits several players, as you asked on 2026-12-02 (section 0.6).

**Marks.** `[owner]` your own words or ruling. `[measured]` read by me in the code or a record. `[checker]` found by a
helper; I did not open those lines myself. `[review]` from the review of 2026-12-02. `[newcomer]` found by the reader of
section 20.1. Everything not marked is my own design or judgment.

**How far to trust it** is section 20. Read that before deciding anything from this.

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
- `actor` is always the id of the character who is acting. `viewer` is the id of a character a view is built for.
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
       rebuild the list         what this character can reach and do, as the world now stands    section 3
       bind                     fill in what the step acts on                                     section 5.2
                                (MODEL.pick for a name the engine holds; ask_world for one it does not: section 6)
       test its condition                                                                         section 5.3
       operation                the rule's check, the engine's die, the writes: one transaction   section 5.4
                                (an improvised act is a rule too, judged by MODEL.judge first: section 8)
       -> one row in the turn's record
  -> tell           the engine's result lines first, then MODEL.narrate from the rows       section 10
  -> world_moves    the world's own work, through the same operations                       section 9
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
| 2. Take the id, and hand it on | Every function here takes `actor` or viewers and passes it down. None reads "the player". |
| 3. What is saved or recorded says whose it is | A row carries its actor. A general row carries its holder and who placed it. A ledger key starts with the actor. An open question is kept under its character. |
| 4. What someone knows is kept by character id | `known_by` on a record or an effect is a set of ids, filled in when it is made |
| 5. No state on a module | The turn's record lives in the turn's registers under each character's id, for that turn only. Every store is saved rows. |
| 6. A view is built for a viewer's id | `list_for(actor)`, `build_brief(..., perceived_by)`, `tell(viewers, rows)` |
| 7. New words add nothing to the debt where a form without a person exists | The engine's result lines name no person: "Bought: 2 trail rations from Mara, 30 copper." The row carries the actor's id, so a shared log can put a name in front. |
| 8. The second case is a second character | Each part's test runs it for a second character and checks the first is untouched (section 16) |

| Thing | Whose it is |
|---|---|
| A record, a thing, a general row, a mark | The world's. A thing has one holder; a row has one holder. |
| What is known (`known_by`) | Each character's |
| The list; a plan and its codes; the last three turns the reader sees; the pages `classify` is shown | The acting character's |
| A kept answer of the world | The place's. Nothing in it depends on who asked. |
| A ledger entry | The acting character's. Another character trying the same thing is a fresh try. |
| A row of the turn's record; a question the engine asks back | The acting character's. One player being asked something does not hold up another. |
| Credit for ending an effect (`helped_by`) | Each character who contributed |
| A model call | Made for the acting character, on that player's card |
| The clock | The world's. A rule that spends time writes it, in the order the host commits. |

**A solo turn is literally a party round of one.** There is one function, `round(lines)` (section 5.1). A player alone
is one line in it. The telling (section 10) is written for a list of viewers from the start. Section 11 adds only how
steps are ordered across players.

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
    known_by    all | a set of ids (characters and other people)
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
    size        tiny | small | large                    # DATA.sizes says how many of each can be carried or held
    takeable    freely | with_effort | not              # not: fixed in place or too big
    holder      exactly one id: a character, a person, a place, a part, or another thing
    origin      { place: id, how: found | made | bought | given | looted }       # written once, never changed
    words       optional: what is written or carved on it

move(thing, to, by) -> write:                # the ONLY function that changes who holds a thing
    require thing.holder != to
    require room(to, thing)                  # DATA.sizes: what a character can carry, what a place or a thing can hold
    was = thing.holder
    thing.holder = to
    thing.version += 1
    return write(kind="moved", thing=thing.id, was=was, now=to, by=by)

make_thing(grade, base, name, size, tags, takeable, holder, origin, words=none) -> Thing
    # game_good: only ever called by a rule working from DATA.goods. Never from the model's say-so.
    # crude_good: only by an improvised act (section 8), for a family DATA.making lists.
    # trifle: by ask_world (section 6) or by an improvised act (section 8), within DATA.caps.
```

Take, drop, give, show, put, store and loot all call `move()` or read `holder`. That is the whole of "custody". The
fleece was lost because the game has three ways of holding things today and a picked-up bit of scenery fell between
them `[measured]`.

**With several players:** a holder is an id, so one character's pack is never another's.

### 1.3 Lasting effects: one way to read them, many owners

The second draft moved every lasting effect into one store. That is withdrawn `[review, point 4]`. A fight's effects pass
through a chain of nine steps today (wards, resistance, perks that change the effect, one law for poison, bleeding and
fire) `[measured: engine/effects.py 425 to 494]`. Rewriting that buys tidiness and nothing a player would see.

So storage stays where it is, and what is added is **one shape to read every effect through**.

```
Effect                                        # a view. The owner keeps storing it its own way.
    id
    owner        the rule that stores it: "fight" | "mood" | "affliction" | "part_state" | ... | "general"
    holder       the id it is on: a person, a creature, a thing, a part, a way out, a place, a party
    label        words for the narrator: "bleeding", "pinned under a beam", "wedged shut with a bench"
    kind         from DATA.effect_kinds
    tags         a set of tags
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
```

**The general store** holds the effects that have nowhere else to live. A row is an `Effect` plus who placed it and when.
A **hold** is a row of this store. The store takes any holder from the first day, not one kind of place.

```
place_effect(kind, holder, label, by, tier) -> write | refusal:    # the ONLY way a new lasting effect is made
    k = DATA.effect_kinds[kind]
    if kind_of(holder) not in k.may_be_on:       return refusal("that cannot be done to it")
    if k.owner != "general":
        return RULES[k.owner].land(kind, holder, by, tier)         # the native rule's own way in, so its wards,
                                                                   # resistances and stacking law all apply
    if over DATA.caps.rows (on one holder, in one place):          return refusal("no room")
    return GENERAL.add(Effect(owner="general", holder=holder, label=label, kind=kind, tags=k.tags,
                              band=k.band[tier], ends=k.ends, ways_out=k.ways_out,
                              known_by=ids_present(place_of(holder)), helped_by={}), placed_by=by)

end_effect(effect, by) -> write:              # through its owner; a general row is removed from GENERAL
```

- The band and how long it lasts come from the engine's table. The model never gives either.
- One kind, `plain`, has no tags. It keeps a fact that fits no other kind, so the narrator is still told it.

### 1.4 The tags table

```
DATA.tags:              # one row a tag. A tag that no rule reads fails the startup check.
    tag            blocks                 eases           helps
    wedged_shut    [move.through]         []              []
    pinned         [move, attack, act]    []              []
    sharp          []                     []              [deftness, force]
    heavy          []                     []              [force]
    slippery       []                     [escape]        [deftness]

    blocks, eases   families of rule (section 2.1). A row with this tag stops, or makes easier, any act of that family
                    on or by its holder.
    helps           kinds of improvised attempt (section 8). A thing or effect with this tag enables such an attempt.

blocked(family, subjects, except_effect=none) -> none | Effect:      # asked inside EVERY rule's check
    for id in subjects:                               # the one acting, what the act is aimed at, the way out used
        for e in effects_on(id):
            if e is except_effect: continue           # an act aimed at ending an effect is not stopped by that effect
            for t in e.tags:
                if any(matches(b, family) for b in DATA.tags[t].blocks):
                    return e
    return none

matches(b, family):   family == b  or  family starts with b + "."
                      # a block on "move" stops "move.through" too; a block on "move.through" stops only that
```

A new tag is a row of this table. No rule's code changes.

### 1.5 What is kept

```
kept in the save:
    KEPT_ANSWERS      (place, what was asked for) -> the world's answer, a "no" included         section 6
    LEDGER            for rules whose repeats keep their outcome: a key that starts with the actor -> the outcome   section 5.5
    MARKS             words on a place or a thing that cannot be carried; for the narrator only
    OPEN_QUESTIONS    by character id: the one question the engine last asked that character      section 5.1

for one turn only, in the turn's registers:
    rows              by character id: one row a step                                             section 5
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
    family         move | take | drop | give | show | use | buy | sell | ask_price | speak | attack | use_ability |
                   wait | free | act | ...        # a family may have kinds under it: move.through, act.force
    offers(actor, reach) -> [Offer]        # what this rule lets this character try right now
    terms          the terms it takes; each is required, or optional with a default, or optional with none
    route(actor, ids) -> another rule | none               # asked BEFORE anything is opened: "this is not mine,
                                                           # it is that rule's" (taking from a person is theft's)
    needs_model    none | a question it needs answered before it commits (a person's reply; a judgment)
    check(actor, ids, terms, prepared) -> ok | refusal(reason)     # run INSIDE the operation, on the world as it is then
    resolve(actor, ids, terms, prepared) -> outcome                 # the engine's die and tables. Every number is set here.
    apply(outcome) -> writes                               # the changes
    may_write      the kinds of record and the fields this rule may change
    repeat         never_keeps | keeps_until_changed       # section 5.5
    protected      yes | no                                # section 10: trades, items gained or lost, kills
    line(row) -> text                                      # the engine's own result line for a row, from DATA.lines,
                                                           # written with no person in it
    effects_view(id) -> [Effect]                           # only a rule that stores lasting effects
    land(kind, holder, by, tier) -> write | refusal        # only a rule that owns kinds of effect
```

`prepared` is the answer to `needs_model`, asked before the operation opens.

### 2.2 An offer and its slots

```
Offer
    code       short and unique in one list: "a1", "a2"
    rule
    words      a few words the model reads: "buy from", "go through", "give"
    slots      what it acts on. Each slot is one of three kinds:
                 listed   takes the code of a record on the list, of the kinds it names (a person here, a thing I carry)
                 named    takes the player's own words; bound by MODEL.pick among candidates the ENGINE holds
                          (this seller's goods, the places I know, my abilities, people I know who are elsewhere)
                 open     takes the player's own words; bound by ask_world (section 6)
               A slot of a general offer (g1 to g4) takes EITHER a code from the list OR the player's words (open).
               A slot may also arrive already filled by the rule: "free: pull it free" is aimed at one effect.
    takes      the terms the reader may fill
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
    count      a whole number, 1 to DATA.caps.count
    limit      { at_most | at_least | exactly, an amount in copper }     # a bound the player puts on a price
    amount     copper offered or asked
    minutes    a whole number                                            # the wait rule takes it and writes the clock
    manner     one of a short list the rule names: quietly, at a run, hidden

a term's value, as the reader gives it:
    said(value)    the player stated it
    not_said       the player did not. The rule's default applies. If it has none and needs one, the player is asked.

a step's condition (`only_if`), for an "if" that no rule's term covers:
    none
    present(code)          that person or thing is here when the step is reached
    absent(code)           it is not here; or, for an effect's code, that effect has ended
    cannot_test(words)     the player set a condition and it is neither of these
```

Three laws:
1. **A rule declares its terms, and checks them again when it commits.** The price is the price at that moment.
2. **A step whose condition cannot be tested is not run.** The player is asked. (In a recorded turn "I'll wait six
   minutes once the courier arrives" was run as a bare six-minute wait `[measured: the same report, item 2]`.)
3. **A question and an order are different offers.** "What would two rations cost?" is `ask_price`, whose `may_write`
   is empty, so it cannot spend. "Buy two" is `buy`.

A clear order still runs in one line. Nothing here adds a confirming step.

A condition is tested once, at the moment its step is reached. It does not wait. "Wait until the courier comes" is not
designed here (section 17).

### 2.4 One rule in full: buy

```
RULE buy:
    family      buy
    terms       count: optional, default 1.   limit: optional, no default.
    repeat      never_keeps
    protected   yes
    may_write   purse of actor, purse of seller, stock of seller, a new thing held by actor

    offers(actor, reach):
        if any person in reach sells:
            yield Offer(words="buy from",
                        slots=[listed(a person here who sells), named(one of that seller's goods)],
                        takes=[count, limit])

    check(actor, {seller, good}, {count, limit}, prepared):
        e = blocked("buy", [actor, seller]);  if e: return refusal(e.label)
        if seller is not at place_of(actor):   return refusal("they are not here")
        if stock(seller, good) < count:        return refusal("not that many on offer")
        if not room(actor, count of good):     return refusal("no more can be carried")
        total = price(seller, good, actor) * count            # the engine's price, now, for this character
        if limit is said and not within(total, limit):
            return refusal("the price is " + total + " copper, outside the limit set")
        if purse(actor) < total:               return refusal("not enough coin: " + total + " copper needed")
        return ok

    resolve(...):  outcome = { total }
    apply(outcome):
        purse(actor) -= total;  purse(seller) += total;  stock(seller, good) -= count
        repeat count times: move(make_thing(game_good, DATA.goods[good], ...), actor, by=actor)
    line(row):     "Bought: {count} {good} from {seller}, {total} copper."
```

### 2.5 What the startup check refuses

- a tag that no rule reads; an effect kind with no owner; a term type that is not defined;
- a rule with no `may_write`, no `repeat`, no `protected` or no `line`;
- a rule whose `check` does not call `blocked()`.

A guard test plays every rule into a refusal and fails if a step stopped without a row (doc 42 already asks for this
test `[measured: doc 42 line 387]`).

### 2.6 The engine's die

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
        things.append(code=next "r" code, id=r.id, name=r.name, kind=r.kind, notes=notes,
                      out_of_reach=reason or none)    # in sight but across the river

    offers = []                                       # PART 2: every way of acting, once
    for rule in RULES:
        offers += rule.offers(actor, reach)           # each with its slots and the terms it takes
    offers += DATA.general_offers                     # g1 to g4, below

    cannot = []                                       # PART 3: what the actor already KNOWS will be refused
    for o in offers:
        for r in things that a listed slot of o accepts:
            e = blocked(o.rule.family, [actor, r.id])
            if e and actor in e.known_by:
                cannot.append((o.code, r.code, e.label))

    give every entry a code
    return List(things, offers, cannot, codes = {every code: the id or the offer it stands for})
```

**A code belongs to one list.** A plan keeps the `codes` map of the list it was read against (section 4), and every
code in the plan is looked up there, never in a later list `[newcomer]`.

What the model is shown looks like this. It is an example; every rule the game has publishes its own offers.

```
THINGS
  r1  Mara, a trader               person
  r2  the cellar passage           way out     [e1 wedged shut with a bench]
  r3  a bench                      thing, large
  r4  your waterskin               thing, carried
  r5  your torch                   thing, carried
OFFERS
  a1  go through      (a way out)
  a2  speak to        (a person here)
  a3  buy from        (a person who sells) (one of their goods, in your words)       takes: count, limit
  a4  ask the price   (a person who sells) (one of their goods, in your words)       takes: count
  a5  give            (a thing you carry) (a person here)                            takes: count
  a6  use             (a thing you carry) (on: a thing, optional)
  a7  go to           (a place you know, in your words)
  a8  use an ability  (one of your abilities, in your words) (its targets, as that ability allows)
  a9  wait                                                                           takes: minutes
  a10 free: pull it free   (e1 wedged shut with a bench)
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
- **A routine act has a rule, not a die.** Lighting a torch is `use`, whose result comes from the torch's entry in
  `DATA.goods`. `g4` is for what no rule covers.
- **With several players:** the list is built for one character's id, from where that character stands and what that
  character knows. Two characters in two places simply have two lists.

---

## 4. Reading the line

```
read(actor, line) -> Plan:                    # ONE model call, before any change to the world
    L = list_for(actor)
    prompt = [ the fixed instructions of the reader's seat, with their version,
               this character's last 3 turns: each typed line and the result lines shown for it,
               OPEN_QUESTIONS[actor], if the engine asked this character something last turn,
               L as shown in section 3,
               the line ]
    OPEN_QUESTIONS[actor] = none              # a question is answered by the next line, or it lapses
    plan = MODEL.answer(prompt, grammar=plan_grammar(L))
    plan.codes = L.codes                      # the plan's own map from codes to ids and offers
    return plan

Plan = { steps: 1 to 15 Step, codes }

Step
    n          its number in the plan
    words      the part of the line this step stands for, copied from the line
    needs      none | step N                  # run only if step N of this same line was done
    only_if    none | present(code) | absent(code) | cannot_test("words")
    offer      the code of an offer | when_reached
               # when_reached: what it acts on will not exist until an earlier step is done ("...then light it")
    slots      for each slot of the offer, in order:
                 listed slot:        a code it accepts | result_of(step N) | unsaid
                 named or open slot: name("the player's words") | result_of(step N) | unsaid
                 a general offer's slot: a code | name("the player's words") | result_of(step N) | unsaid
    terms      for each term the offer takes: said(value) | not_said
```

`result_of(step N)` means "whatever step N took, made or left" (section 5.2 says exactly what).

```
plan_grammar(L):
    CODE  = any code of a thing or of an effect on L
    COND  = "none" | "present(" CODE ")" | "absent(" CODE ")" | "cannot_test(" TEXT ")"
    for each offer x on L:
        SLOTS_x = its slots in order; a listed slot allows only the codes of records of the kinds it accepts
        TERMS_x = exactly the terms x takes, each `said(a value of its type)` or `not_said`
    STEP = words TEXT, needs ("none" | "step" 1..15), only_if COND,
           ( offer x, SLOTS_x, TERMS_x     for any one x
           | offer "when_reached" )
    PLAN = 1 to 15 STEP
```

The grammar makes four mistakes impossible to write: a code that is not on the list, a listed slot given the wrong kind
of thing, a term the offer does not take, and a sixteenth step. What an ability may be aimed at is not known until the
ability is picked, so that is enforced in `bind` (section 5.2), not by the grammar `[newcomer]`.

**It cannot make the choice right.** The model can still pick a legal offer that is not what the player meant, or drop
a condition the player set. Nothing in this design removes that. What the design does is make a wrong choice cost less:
terms are checked at the change, an empty slot asks, and the engine's result line says plainly what was done.

Two smaller calls do the reader's work later in the turn:

```
MODEL.pick(words, candidates) -> one of candidates | nothing_fits        # binds a `named` slot
MODEL.read_step(actor, words, L) -> one Step, under plan_grammar(L) for a single step, with codes = L.codes
                                                                         # for when_reached, and for an offer that
                                                                         # is gone or changed since the line was read
```

---

## 5. One turn

### 5.1 The round

There is one function. A player alone is a round with one line.

```
round(lines):                                 # lines: {character id: the line that player typed}
    for actor, line in lines:                 # each on its own player's card, all at the same time
        plans[actor] = read(actor, line)

    rows  = {actor: {} for actor in lines}    # the turn's record: for each character, one row a step, by step number
    tried = {actor: 0 for actor in lines}
    queue = order(plans)                      # one character: the plan's own order. Several: section 11.

    for (actor, step) in queue:
        if tried[actor] >= steps_allowed(actor):
            rows[actor][step.n] = not_tried(step, "the fight moved on")
            continue
        row = run_step(actor, plans[actor], step, rows[actor])
        if row is not_done and another character still has steps in the queue and step has not waited yet:
            put (actor, step) at the back of the queue, marked as having waited      # section 11: wait once for the others
            continue
        rows[actor][step.n] = row
        tried[actor] += 1

    tell(the characters of lines, rows)       # section 10
    world_moves()                             # section 9

turn(actor, line):  round({actor: line})

steps_allowed(actor):
    in a fight: DATA.fight.actions_a_round    # the foes act in world_moves() before this character acts again
    else:       15
```

- **A fight keeps its rounds** `[newcomer]`. Without `steps_allowed` a line could be fifteen blows before the foe moved.
  One typed line spends one round today `[measured: the fight trace]`. Steps beyond the allowance are told as not tried.
- **A solo turn never waits:** there is no other character in the queue.

```
run_step(actor, plan, step, rows) -> row:     # `rows` are this character's earlier rows of this same line

    # 1. Was what it depends on done?
    if step.needs and rows[step.needs].kind != done:
        return not_tried(step, "an earlier step did not happen")
    if step uses result_of(M) and things_of(rows[M]) is empty:
        return not_tried(step, "there was nothing to do it with")

    # 2. The world as it now is
    L = list_for(actor)

    # 3. Fill in what it acts on                          (section 5.2)
    bound = bind(actor, plan, step, L, rows)
    if bound is a row: return bound                       # asked, refused or answered while binding

    # 4. The player's condition                           (section 5.3)
    if bound.only_if is cannot_test(w):
        return asked(actor, step, "What must be true before: " + w + "?")
    if bound.only_if is set and not holds(actor, plan, bound.only_if):
        return not_done(step, the fact that failed)

    # 5. Whose is it?
    rule = bound.offer.rule
    other = rule.route(actor, bound.ids)                  # before anything is opened
    if other: rule = other

    # 6. Do it. Every model call is made BEFORE the transaction opens.
    if rule is ask_world:
        return answer_row(step, ask_world(actor, bound.words, place_of(actor)))
    prepared = none
    if rule is something_else:
        prepared = MODEL.judge(bound, L)                  # section 8
        if prepared.attempt is only_says_it_happened:
            return asked(actor, step, "What does the character do to bring that about?")
    elif rule.needs_model:
        prepared = MODEL.ask(rule.needs_model)
    return operation(rule, actor, bound.ids, bound.terms, prepared)

asked(actor, step, question, candidates=none) -> row:
    OPEN_QUESTIONS[actor] = { question, about: step.words, candidates }
    return row(kind="asked", question)
```

A row carries its step, its actor, and one of:

```
done(rule, ids, terms, outcome, writes, not_possible)   the change was made. `not_possible` lists what the act could
                                                         not do, with why (section 8)
refused(reason)                               the rule's check said no; nothing changed
not_tried(why)                                what it depended on did not happen, or the fight moved on
not_done(fact)                                the player's own condition did not hold
asked(question)                               the engine needs this player to say more
answer(the world's answer)                    a question put to the world (section 6)
```

- **A refused step is told, and the line goes on.** Only the steps that needed it are held back.
- **Every step leaves a row.** A step that vanishes without one is a bug the guard test of section 2.5 catches.
- **A question the engine asks back** is kept under that character and shown to the reader with the next line that
  player types. The next line may answer it or do something else; either way it is read as an ordinary line. Steps that
  needed the asked step are not tried. Nothing else waits `[owner: GOALS.md, Bundle C: "its answer is the next typed
  line"]`.

### 5.2 Binding a step

```
bind(actor, plan, step, L, rows) -> a bound step | a row:

    wanted = plan.codes[step.offer] if step.offer is a code else none
    offer  = the offer on L with the same rule and the same already-filled slot as `wanted`
    if step.offer == when_reached or offer is none:
        step = MODEL.read_step(actor, step.words, L)      # read this one step again, against the world as it is
        if step.offer == when_reached: return asked(actor, step, "I did not follow: " + step.words)
        offer = L.codes[step.offer];  use L.codes for this step's codes

    ids = {}
    for each slot of offer, the LISTED slots first, then the rest, with what the reader put in it:

        a code:          id = the step's codes[code]
                         if that record is not on L: return refused(step, "it is no longer here")
        result_of(N):    c = things_of(rows[N])
                         if c is one thing, or several of one good (two bandages): the first
                         else: return asked(actor, step, "Which one?", candidates=c)
        unsaid:          c = slot.candidates(actor, ids)
                         if exactly one: that one
                         else: return asked(actor, step, "Which one?", candidates=c)       # never a guess
        name(w), named slot:
                         c = slot.candidates(actor, ids)  # narrowed by the slots already filled: an ability that
                                                          # cannot be aimed at those targets is not a candidate
                         p = MODEL.pick(w, c)
                         if p == nothing_fits: return refused(step, "nothing like that on offer here")
                         id = p
        name(w), open slot:
                         a = ask_world(actor, w, place_of(actor))           # section 6
                         if a is yes(x): id = x                             # a record, or an effect
                         else: return answer_row(step, a)                    # told, not acted on
        ids[slot] = id

    if any id is not of a kind its slot accepts, or is outside the aim of what was picked:
        return refused(step, "that cannot be aimed at it")
    return step with offer, ids

things_of(row) -> ids:
    a done row:    the things its writes moved to the actor, made, or left lying; else the effect it placed
    an answer row: the record of a yes
    any other row: nothing
```

### 5.3 Testing a condition

```
holds(actor, plan, cond):
    present(code):  the record plan.codes[code] is in reach of the actor now
    absent(code):   it is not in reach now; or, for an effect's code, that effect has ended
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
            if the refusal came from an effect the actor did not know: that effect.known_by.add(actor)
            return refused(r.reason)                      # a refusal writes nothing but what was learned by trying

        if rule.repeat(actor) == keeps_until_changed:
            k = key(actor, rule, ids, terms, prepared)    # section 5.5
            if k in LEDGER: rollback; return LEDGER[k] marked "as before"

        outcome = rule.resolve(actor, ids, terms, prepared)        # the engine's die and tables
        writes  = rule.apply(outcome)
        require every write is within rule.may_write      # a rule may change only what it declared
        for each record written: version += 1
        row = done(rule, ids, terms, outcome, writes)
        if rule.repeat(actor) == keeps_until_changed: LEDGER[k] = row
    commit
    return row
```

`world_moves()` and a party's host call this same function. So one check guards a change whoever asks for it, and in
whatever order.

### 5.5 Trying again `[review, point 4]`

The second draft kept the outcome of every rolled attempt. That was wrong: a missed sword stroke would have returned
the same miss for ever, and a second throw of dice the same throw. So each rule says which it is.

```
never_keeps            every try is rolled fresh: a sword stroke, a throw of dice, a cast of a line, a purchase.
keeps_until_changed    the outcome is kept under a key:

key(actor, rule, ids, terms, prepared) =
    (actor, rule.name, ids, terms, the version of every record in ids,
     and for an improvised act: the kind of attempt and what it relied on)
```

- Trying again on an unchanged world finds the key and returns the kept outcome, told as "as before".
- Any write to any record in the key changes a version, so the key no longer matches and the try is rolled fresh.
- Trying with a different tool is a different key, because the tool is one of the ids.
- The key starts with the actor, so a second character's try at the same thing is that character's own.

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
    if c.same_as is a record or an effect:   return yes(it)         # the engine already holds it under another name

    k = c.same_as if it is a kept answer's key else key_of(place, c)
    kept = KEPT_ANSWERS.get(k)
    if kept is none:
        kept = rule_on(place, c)                          # the WORLD'S answer. Nothing in it depends on who asked.
        KEPT_ANSWERS[k] = kept

    if kept is not_here and kept.may_become_real and c.shown == yes and DATA.world.shown_binds:
        kept = yes(make_real(place, c))                   # the page put it in front of this character: it is now
        KEPT_ANSWERS[k] = kept                            # real, for everyone. Your question 1 in section 18.

    return for_asker(actor, kept)

the world's answer, as kept:      yes(record) | at_a_cost(cost, how) | not_here(reason, may_become_real)
the answer one character is told: yes(record) | yes_at_a_cost(cost, how) | elsewhere(place) | no(reason)

for_asker(actor, kept):
    not_here:   p = the nearest place THIS character knows that has such a thing (the map and the goods tables)
                return elsewhere(p) if p else no(kept.reason)
    otherwise:  the same answer

key_of(place, c):
    a part, a way out, a person or a service with a `which` from its table:   (place.id, c.kind, c.which)
    a thing with a family:                                                    (place.id, "good", c.which)
    anything else (a trifle, or `other`):                                     (place.id, "trifle", c.name)
```

What the model is asked:

```
MODEL.classify(actor, words, place) -> Classified:
    # shown to it: the things and effects on this character's list (their codes), this place's kept answers,
    #              the kind of place, and the last passages THIS character was shown here
    same_as    the code of a thing or an effect on the list | the key of one of this place's kept answers | none
    kind       thing | part | way_out | person | service | news | tie | not_in_the_world
    which      part:     one of DATA.place_kinds[kind_of(place)].parts, or other
               way_out:  one of DATA.place_kinds[kind_of(place)].ways_out, or other
               person:   one of DATA.roles, or other
               service:  one of DATA.services, or other
               thing:    one family of DATA.goods, or no_family
    name       a short name for it, for the narrator
    shown      yes | no          # did the pages this character was shown here put it in front of them?
    only for a thing with no_family, or a part or way out that is `other` (a trifle):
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
        if roll_once(seed=(place.id, c.kind, c.which)) <= chance:
            return yes(make_real(place, c))
        return not_here("none here", may_become_real=yes)

    person:
        return RULES.appear.rule_on(place, c.which)        # the engine's own rule for a person appearing, with its
                                                           # own caps: yes, or not_here

    thing, with a family:                                  # one of the game's goods. The model's word never makes one.
        if DATA.goods says it is sold here:                return at_a_cost(its price, how="buy")
        if DATA.goods says it is found here:               return at_a_cost(time and a check, how="gather")
        return not_here("none here", may_become_real = the answer to your question 7 in section 18)

    a trifle (a thing with no_family, or a part or way out that is `other`):
        if over DATA.caps.trifles_in_place:                return not_here("nothing more to be found here", may_become_real=no)
        if not c.plausible_here:                           return not_here("none here", may_become_real=yes)
        return yes(make_real(place, c))                    # the one place the model's yes or no is used

    service:
        if someone here has a role in DATA.services[c.which].roles:
                                                           return at_a_cost(DATA.services[c.which].price, how=that person)
        return not_here("nobody here does that", may_become_real=no)

    news:   return RULES.news.rule_on(place, c)            # the frame is here; these two rules are NOT designed
    tie:    return RULES.ties.rule_on(place, c)            # in this document (section 17)

make_real(place, c) -> record:
    a part or way out from the table:   the engine's own making of a part: an id, its kind, tags from its kind, what it
                                        holds from the engine's tables; a way out leads where the map's rules say
    a trifle:                           make_thing(trifle, base=none, name=c.name, size=c.size, tags=c.tags,
                                                   takeable=c.takeable (a part that is `other` is `not`),
                                                   holder=place, origin={place, found})

roll_once(seed):   a die decided by the seed alone, so the answer is the same for every character and every asking
```

- **The engine rules.** For parts, ways out, people, goods and services the model only names the kind. The yes or no
  comes from the engine's tables, the map, the caps and one seeded die.
- **The game already makes such things.** Today a ruling can make a part of a place, a person or a thing, and it stops
  a place filling with whoever is called for `[measured: engine/ruling.py, make_room and appeared_today]`. It also
  refuses to call back a part that is gone `[measured: engine/ruling.py 252 to 255]`. `make_real` and `RULES.appear`
  are those, reached this way.
- **`DATA.place_kinds[...].chance` may be new data.** The game has tables for what a part of a place holds
  `[measured: data/rules/features.yaml]`. I have not checked that it has one for which parts a kind of place may have.
- **Shown on the page, or only hoped for** `[review, point 2]`. These are different promises. In the fleece record the
  first fault was the narrator inventing the find against its facts `[review; I read the trace]`. With `shown_binds`
  on, a character's reach for something the page showed makes it real unless a fact forbids it. Your own row pulls the
  other way: "What has been shown is not state" `[owner: GOALS.md, Bundle C]`. I recommend on. It is yours to decide.
- **The narrator is told what the world has said is not here** (section 10), so a kept "no" is not written into a later
  page `[newcomer]`.
- **The narrator keeps no list of the names it uses.** A name becomes real when someone reaches for it.
- **With several players:** the kept answer belongs to the place. What one character's question made real is there for
  all. Only the last step, `for_asker`, looks at who asked, and it keeps nothing.

---

## 7. Things taken

```
RULE take:
    family    take
    repeat    never_keeps
    protected yes
    route(actor, {thing}):
        if thing.holder is a person, a creature, a body, or a keeper's care:
            return the rule that owns taking from that holder (loot, asking, theft);
                   where none does (a foe's weapon in a fight): something_else
        if thing.takeable == with_effort:     return something_else          # judged as an act on it (section 8)
        return none
    check(actor, {thing}, {count}, prepared):
        e = blocked("take", [actor, thing]);  if e: return refusal(e.label)
        if thing.takeable == not:             return refusal("it is fixed, or too big to carry")
        if not room(actor, thing):            return refusal("no more can be carried")
        return ok
    apply:    move(thing, actor, by=actor)
    line:     "Taken: {thing}."
```

- The general offer `g2 take or gather` takes the player's words, so a thing the engine does not hold goes through
  `ask_world` first and is a record by the time `take` runs.
- **A single thing moves; a piece of a thing is a new thing.** Breaking a piece off something fixed is an improvised act
  that leaves a new trifle (section 8).
- A person shown or given a thing is told its name, where it first came from and what is written on it.
- **Hiding a thing** is the `put` rule with the manner `hidden`: the thing's `known_by` becomes the one who hid it.
  Others find it by looking closer, which is that rule's own check.
- **With several players:** two characters reaching for the same thing are two operations in the host's order. The
  second one's check finds the thing already held and refuses.

Doc 66 has the reasoning, and doc 66a is a build plan for the smallest part of this (a trifle that is kept).

---

## 8. An improvised act

This is the rule behind the general offer `g4 something else`. It is also how a hold is made, and how one is freed
"another way".

### 8.1 What the model is asked

```
MODEL.judge(step, L) -> Judgment:             # one call, when the step is REACHED, never earlier
    attempt     one kind from DATA.attempts: force | deftness | wits | persuasion | patience | ...
                | cannot_happen(a reason from DATA.cannot)        # "I grow wings and fly away"
                | does_not_act_on_it
                | only_says_it_happened
    relies_on   up to 3 codes from L, or none                     # what real thing makes this work
    leaves      if it works, up to DATA.improvised.max_leaves results (starts at 2), each one of:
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
    needs_model MODEL.judge                      # its answer arrives as `prepared`, called j below
    repeat(actor):  keeps_until_changed if DATA.improvised.keep_outcome and not in_a_fight(actor)
                    else never_keeps             # your question 4 in section 18
    protected   yes
    may_write   what DATA.leaves allows, each through its owner

    check(actor, ids, terms, j):
        if j.attempt is cannot_happen(reason):    return refusal(reason)
        if j.attempt is does_not_act_on_it:       return refusal("that does nothing to it")
        target   = ids[target]
        aimed_at = target if it is an effect else none
        e = blocked("act." + j.attempt, [actor, target], except_effect=aimed_at)
        if e:                                     return refusal(e.label)       # a pinned character cannot act freely
        possible = [l for l in j.leaves if valid(l, actor, target)]
        if j.leaves and not possible and not aimed_at:
            return refusal("that cannot be done that way: " + the reasons valid() gave)
        return ok

    resolve(actor, ids, terms, j):
        relied = [c for c in j.relies_on if in_reach(actor, c)]
        helped = any(j.attempt in DATA.tags[t].helps  for c in relied  for t in tags_of(c))       # the enabler
        band   = aimed_at.band if aimed_at else DATA.bands_for[j.attempt][kind_of(target)]
        if helped: band = one step easier
        tier = roll(actor, j.attempt, band)
        if tier == strong and not helped: tier = success        # "otherwise it lands a tier weaker"
        return { tier, relied, helped, possible, not_possible = the leaves valid() refused, with why }

    apply(outcome):
        writes = []
        if aimed_at:
            if tier >= success: writes += end_effect(aimed_at, by=actor);   aimed_at.helped_by.add(actor)
            elif tier == weak:  aimed_at.band = one step easier;            aimed_at.helped_by.add(actor)
        for leave in possible:
            w = DATA.leaves[kind_of(leave)]
            if tier >= w.least_tier: writes += write(leave, actor, tier)
        return writes                              # the row also carries not_possible, for the brief

    line(row):  "Done: {what was written}."  |  "It did not work."  |  "Not possible: {why}."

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
- **A success never hides a result that was dropped** `[newcomer]`. If nothing the judge named can be done, the act is
  refused before any die is rolled. If some of it can, the rest is on the row as `not_possible`, and the brief says so.
- **What belongs to a native rule goes through that rule.** Moving a person is the move rule's. An effect of a native
  kind is its owner's. The improvised act asks; the owner checks and writes.
- **The dagger.** "I knock the dagger out of his hand" leaves `moved(the dagger, to: this place)`. On a success the
  engine moves it, so the foe no longer holds one, and the brief says so. On a failure nothing moved, and the brief says
  the dagger is still in his hand.
- **The model's choices that the engine takes on trust:** the kind of attempt, and what the act leaves, within
  `valid()`. Section 17 says so again.
- **With several players:** the judging runs on the acting player's card; the ledger key and `helped_by` carry the
  acting character's id.

### 8.3 Freeing a hold

```
RULE free:                                    # owned by the general store
    family    free
    repeat    keeps_until_changed
    protected no
    offers(actor, reach):
        for e in GENERAL rows on anything in reach where actor in e.known_by:
            for w in e.ways_out:
                yield Offer(words="free: " + DATA.ways_out[w].words, slots=[already filled: e.id])
    check:    the holder is in reach; blocked("free", [actor, e.holder], except_effect=e)
    resolve:  tier = roll(actor, DATA.ways_out[w].attempt, e.band)
    apply:    success or strong: end_effect(e, by=actor);  e.helped_by.add(actor)
              weak:              e.band one step easier;    e.helped_by.add(actor)
              fail:              nothing
    line:     "Freed: {label}."  |  "Not freed: {label}."
```

A named way out asks the model nothing. Only "another way" (`g4 something else`, aimed at the hold's code) goes to the
judge.

---

## 9. Lasting effects in play `[review, point 4]`

**An effect binds whoever acts, whether or not they know of it,** because `blocked()` is asked inside every rule's
check, the improvised act's included, and every change goes through `operation()`.

```
world_moves():                                # people, creatures, the law, the weather: after the players' lines
    for each move the world's schedules call for:
        row = operation(rule, mover, ids, terms, none)
        if row is refused: the schedule takes its next choice
```

The world's own moves use no list and no model. They call rules directly. So a guard whose round takes him through the
cellar passage meets the same check as a player, is refused by the bench he never saw wedged, and now knows of it. The
second draft said this happened "through every list"; people and creatures do not act through lists, so that claim had
nothing under it.

In a fight, the foes' turn is the fight's own rule, run from here. That is why a character's allowance of steps
(section 5.1) ends at the fight's number of actions a round.

While an effect lasts:
- the engine refuses what its tags block, for everyone;
- a character who knows it sees it as a note on its holder and under `CANNOT`, and sees an offer for each named way out;
- the narrator is told it, under its holder, for those who can perceive it.

---

## 10. The telling `[review, point 5]`

Your decision `[owner: doc 42, decision 2, approved 2026-11-23]`: "For trades, items, kills and refusals, the engine
states the result before the prose, and the prose may not contradict it." And when a protected passage fails twice:
"the engine's lines alone." Doc 42 plans this as its step 4d; it is not built `[measured: doc 42, the status table]`.
The second draft said "the engine's checks stay as they are", which left it out.

It is written for a list of viewers from the start. A player alone is a list of one.

```
tell(viewers, rows):                                     # rows: by character id (section 5.1)

    for v in viewers:
        for row in rows[v] where protected(row):
            show(v, row.rule.line(row))                  # the engine's own words, shown BEFORE any prose is asked for

    alone  = (viewers is one character)
    shared = narrate_checked(build_brief(rows, perceived_by=all of viewers,
                                         person = "you" if alone else "third person"), rows)
    for v in viewers:
        if shared: show(v, shared)                       # none means: the result lines stand alone

    if not alone:
        for v in viewers who perceive something the others do not:
            own = narrate_checked(build_brief(rows, perceived_by=only v, person="you"), rows)      # on v's own card
            if own: show(v, own)

protected(row):   its rule is protected; or it is a refusal; or its writes moved, made or used up a thing, or ended a life

narrate_checked(brief, rows) -> a passage | none:
    draft  = MODEL.narrate(brief)
    faults = check_passage(draft, rows)                  # the engine's checks on prose (doc 42's step 4d)
    if not faults: return draft
    if no time is left in the turn for a second passage:
        return none if any fault is on a protected row else draft        # logged either way
    second  = MODEL.narrate(brief + every fault named together)
    faults2 = check_passage(second, rows)
    if any fault in faults2 is on a protected row: return none           # logged "result_alone"
    return second                                        # for every other check the second answer stands, logged

build_brief(rows, perceived_by, person):                 # facts only. Never a code. Only what those viewers perceive.
    what each row did, refused, did not try, could not do or asked, and why; as facts to tell in its own words
    the world's answers this turn; and what the world has already said is NOT here (this place's kept answers)
    where the page had shown something the world refused: that the page was wrong, to be put right in the world's voice
    the scene as today: who is here and what they are like, what they remember, the place, the hour
    the lasting effects those viewers can perceive, under their holders
    what was taken, made or used up, with where each thing first came from
```

- **A committed action is never undone because its telling failed** `[owner: GOALS.md, Bundle C]`.
- **The scene's context stays as rich as it is today.** "Short instructions once a seat is trained" (section 12) means
  the rules text only, never the scene. In a paired study the rich brief did a little better, 21 good pages of 30 against
  18 `[review; AI graders, a small sample]`.
- **The exact checks are doc 42's,** not designed again here. They read prose with no model, so the guarantee is only
  as good as their aim; doc 42 says the same of itself `[measured: doc 42 line 1315]`.
- **Result first limits the harm; it does not make the page true.** In the dagger record the engine's line was on the
  screen and the page still said the dagger flew `[review; I read the trace]`. What removes that fault at its source is
  section 8: a success that says what it left.
- **A check of the passage by the model may be added later, as a trained seat.** It may send prose back. It may never
  undo or veto an action.
- **With several players:** each player is shown the result lines of their own rows. The shared passage is written once,
  in the third person, from what everyone present can perceive, and is never filtered afterwards for each viewer: prose
  cannot be redacted. Whose card writes it is your question 5.

Not taken: a closed vocabulary for the narrator, stock phrases for each tag, and a token budget. Each goes against a
ruling of yours.

---

## 11. A party round

Built last. It is the same `round()` as section 5.1, with more than one line. This section adds only the order.

```
order(plans) -> queue of (actor, step):
    one character:     that plan's steps, in order
    several:           DATA.party.order                  # your question 5. Until you decide, the pseudocode takes one
                                                         # step from each player in turn, in the order the lines came.
```

What `round()` already does for a party:

- **Nothing read early is trusted late.** Each step meets the list, the binding and the judging afresh when the host
  reaches it. A second player acting first cannot leave the first player's step standing on a world that is gone.
- **A step may wait on another player's act** through `only_if`. "I drag him clear once the beam is off him" is
  `only_if absent(the pinned effect's code)`. If it is reached before the lifting, it is put to the back of the queue
  once and tried again after the others. If the condition still fails, it is `not_done` and told `[newcomer]`. A
  step's `needs` still reaches only steps of its own line.
- **The host runs every `operation()`.** The calls a step needs (a pick, a classifying, a judging) run on the card of
  the player whose step it is.
- **Credit follows contribution** `[review, point 3]`. The trial's design has the rule, and the second draft misquoted
  it: credit goes to "each actor whose committed attempt contributed"; "a character standing by is not"
  `[measured: doc 62, section 4.4]`. Here that is `helped_by`, written only by a committed step that eased or ended the
  effect (sections 8.2 and 8.3). A step that arrives after the effect is gone runs against the world as it now is and
  is not in it.

What a party costs, and what is not designed:

- **The round is as long as its longest line.** Steps are committed one at a time, so one player's twelve improvised
  steps are waited for by everyone, and each of that player's calls is a trip across the network `[newcomer]`. The
  design leaves room to cut this later without changing it: every answer of the model names the codes it leaned on and
  every record has a version, so a card could work ahead and the host could accept an answer only when those versions
  are unchanged. That is not built into the pseudocode.
- **Whose card.** Your rule is that a ruling on a player's act is judged on that player's own card `[owner: GOALS.md,
  the multiplayer row]`. Doc 45 holds a working exception: until each player's card is wired in, a played party runs
  every call on the host's card `[measured: doc 45, question 6]`.
- **Group scenes:** "The trained adapters are off in group scenes until a third-person set is trained" `[owner]`.
- **A party that parts** is characters in different places. Each has a list of its own already, and nothing above
  assumes they stand together. How the world's moves and the clock are shared between characters who are apart is not
  designed here (section 17). Your order is party first, parting after.

---

## 12. The model's seats, and training

### 12.1 The seats

| Seat | What it answers | What the engine can mark as wrong, with nobody labelling |
|---|---|---|
| The reader (`read`, `read_step`, `pick`) | Steps: an offer, its slots, its terms, a condition | Little. The grammar already forces a legal answer. A legal answer is not thereby the right one |
| What is asked for (`classify`) | The kind of a named thing; whether the page showed it | Nothing |
| The judge (`judge`) | The kind of attempt, what it relies on, what it leaves | A thing relied on that is out of reach; a result `valid()` refuses. Not the kind of attempt |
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
| `read_step` | a step that was `when_reached`, or whose offer changed | about 0.5 s |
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
bind ->  r1 is looked up in the plan's own codes -> Mara's id. Slot 2 is `named`:
         MODEL.pick("trail rations", Mara's goods) -> trail_ration
operation(buy):
    check: stock 6; room to carry; price is 15 each, total 30; within(30, at_most 30); purse 100. ok
    apply: purse 70; Mara +30; her stock 4; two trail rations moved to the character
row  ->  done(buy, count 2, total 30)
tell ->  "Bought: 2 trail rations from Mara, 30 copper."   then the passage

had the price been 16 each:
    check: total 32, outside at_most 30 -> refused("the price is 32 copper, outside the limit set")
    tell:  "Not bought: the price is 32 copper, outside the limit set."   then the passage. Nothing was spent.

"What would two rations cost?"  ->  offer a4 (ask the price). Its may_write is empty. It cannot spend.
```

### 14.2 "Pocket a tuft of the fleece for the shepherd." Then: "Show Corwyn the tuft and ask if she knows it."

```
turn 1
read ->  step 1: offer g2 (take or gather), slots [name("a tuft of the fleece")], count not_said
bind ->  the slot holds the player's words: ask_world
           classify: same_as none; kind thing; which no_family; name "tuft of fleece"; shown yes;
                     size tiny; takeable freely; plausible_here yes
           rule_on:  a trifle; under the cap; plausible -> yes(make_real: a trifle "tuft of fleece",
                                                               holder=the pasture, origin={the pasture, found})
operation(take): route: nobody holds it, it is takeable freely -> take.  move(the tuft, the character)
tell ->  "Taken: a tuft of fleece."   then the passage

turn 2      (the list now shows:  r6  a tuft of fleece   thing, carried)
read ->  step 1: offer show, slots [r6, r2 Corwyn]
         step 2: offer a2 (speak to), slots [r2 Corwyn], needs step 1, words "ask if she knows it"
operation(show): check holder of r6 is the character: ok.
                 Corwyn is told: a tuft of fleece, found at the pasture.
operation(speak): Corwyn's reply is written knowing she was shown it.

had the tuft not been held:  step 1 refused -> step 2 not_tried -> the narrator is told she was never shown it.
```

### 14.3 "I knock the dagger out of his hand." (In a fight.)

```
read  ->  step 1: offer g4 (something else), slots [target r3 the fanatic, with r5 his dagger]
judge ->  attempt deftness; relies_on none; leaves [moved(r5, to: this place)]
operation(something_else):
    check:   not blocked; valid(moved): the dagger is held by the target: yes
    resolve: helped = no;  band = DATA.bands_for[deftness][person] = hard;  roll -> success
    apply:   move(the dagger, this place)
row   ->  done(something_else, deftness, success, writes [moved dagger])
tell  ->  "Done: the dagger is on the ground."   then the passage
world_moves -> the fanatic's turn: the fight's rule reads what he holds: no weapon.

on a fail: no write. The brief says the attempt failed and the dagger is still in his hand.
"I grab his dagger and stab him with it":  the grab is take, routed to something_else; to the actor's hand needs a
     strong tier, a plain success drops it to the ground. The stab is a second step in a fight whose allowance is one
     action a round: not_tried("the fight moved on").
with sand thrown first (a "blinded" effect on him whose tag helps deftness): relies_on [that effect], helped = yes,
     the band eases one step, and a strong success keeps its full strength.
```

### 14.4 "Is there a back door?"

```
read ->  step 1: offer g3 (ask the world for), slots [name("a back door")]
ask_world:
    classify: same_as none; kind way_out; which back_door; shown no
    rule_on:  DATA.place_kinds[inn].chance[back_door] = 70;  roll_once(seed) = 41 -> yes
              make_real: a way out "the back door", leading where the map's rules say (the yard)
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
    resolve: the bench's tag "heavy" helps force -> helped = yes -> the band eases one step;  roll -> success
    apply:   place_effect(barred, the passage): its owner is "general" -> GENERAL.add(tags [wedged_shut],
                 band and length from DATA.effect_kinds[barred], ways_out [pull_free, break],
                 known_by = everyone who was there)

later, world_moves(): a guard's round takes him through the passage
    operation(move, the guard, {through: the passage}):
        check: blocked("move.through", [the guard, the passage]) -> the row -> refused
    the guard now knows of it; his schedule takes its next choice.

later, the list of any character who knows of it:
    r2  the cellar passage    way out    [e1 wedged shut with a bench]
    a10 free: pull it free   (e1 wedged shut with a bench)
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
  B step 1:  holds(absent(e1))? no -> not_done. A still has a step: B's step goes to the back, once.
  A step 1:  operation(free): roll against the hold's band -> success -> the hold ends; helped_by = {A}
  B step 1 again:  absent(e1) holds now.
             judge -> attempt force; leaves [moved_person(the carter, to: this place)]
             check: valid(moved_person): RULES.move.may_carry: he is no longer pinned: yes
             roll -> success -> RULES.move.carry
credit:   the hold was ended by A's committed step: A. B's step came after it was gone and is not in helped_by.
tell:     A: "Freed: pinned under a beam."   B: "Done: the carter is clear."
          then one shared passage in the third person, for both.

had A's roll been weak: the band eases and A is in helped_by, but the carter is still pinned.
     B's step is not_done and told: "the beam is still on him".
```

---

## 15. Adding something new

| To add | You write |
|---|---|
| A new way of acting | One rule in the form of section 2.1. Nothing else changes: its offers appear on the list by themselves. |
| A new tag | One row of `DATA.tags` |
| A new kind of lasting effect | One row of `DATA.effect_kinds`, naming its owner |
| A new term | One row of `DATA.term_types`, and the rules that take it |
| A new kind of attempt, way out, crude good or service | One row of data each |
| A new kind of scene | Rules that publish their offers when that scene is on, and its `steps_allowed` |
| A new seat for the model | A fixed format, a grammar, the engine's check, and later an adapter |

Whatever is added takes `actor`, says whose each thing it stores is, writes its result line with no person, and has a
test with a second character (section 0.6).

Where this meets the present code `[measured: CLAUDE.md]`: the turn is `scenes/world.py turn()`, which runs operations
(`engine/operation.py`); answer formats live in `llm/contracts.py`; numbers and content live in `data/` and are checked
at startup by `engine/data_check.py`; tests are plain scripts in `tools/sim`.

---

## 16. How to build it: a trial, not a contract `[review]`

The second draft said every rule in the game must be rewritten in this form once. I withdraw that as a first step. This
document has been broken by every reader so far, and the review is right that it should guide a playable trial before
it binds anything.

The parts can be built one at a time, each useful without the next. This is the order I would suggest **if** you approve
the design. I am not proposing a build here. The last column is what each part must do now so that several players fit
later; its test runs for a second character.

| Step | What | Model? | For several players, now |
|---|---|---|---|
| 1 | Things kept: one `move()`, a trifle is an item (doc 66a's plan, waiting on its five gates) | No | A holder is an id. A second character's pick-up leaves the first's pack untouched. |
| 2 | Result first for protected rows (doc 42's step 4d, already approved) | No | Lines name no person. `tell` takes a list of viewers. |
| 3 | The effect view, the tags table, `blocked()` inside two or three rules' checks; the general store for any holder (the holds of c210 are its start) | No | `known_by` and `helped_by` hold ids. A block stops a second character and a guard alike. |
| 4 | Offers, slots and terms for a few rules; the reader under a grammar, behind a setting, beside today's reader | Yes | `round()` takes lines by character id, even with one. A plan keeps its own codes. Nothing on a module. |
| 5 | `ask_world` | Yes | The kept answer is the place's; only `for_asker` looks at who asked. |
| 6 | The improvised act and `free` | Yes | The ledger key starts with the actor; credit is by `helped_by`. |
| 7 | The party's order (section 11) | Yes | The order across players, and the card for the shared passage. |

**The comparison the review proposes** is the right kind of evidence: the same saves, things and narrator; a clue a
player can later show someone; an unfamiliar way to free someone; checked through the final page and a reopened save.
I would add four things.
1. Both sides need step 1 first, or the comparison only measures the fleece fault again.
2. The freeing scene needs a third side: the holds prototype, since that is the rewrite you have under way.
3. Two scenes on day one cannot test what this design claims for a long campaign or a party. "The ordinary path does as
   well" would mean "do not rebuild now", not "the list is wrong".
4. The bars are written before the run, and you read the pages yourself. AI graders have not predicted play here.

---

## 17. What it leaves open

About the model:
- Whether it picks the right offer. The grammar promises a legal one.
- Whether it keeps a condition the player set. If it writes `only_if none`, nothing in the engine can tell.
- The judge's kind of attempt, and what an act leaves, are taken on trust within `valid()`.
- A trifle's "plausible here" is still the model's yes or no.

Not designed here:
- **"Wait until something happens."** A condition is tested once and does not wait.
- `RULES.news` and `RULES.ties`. Two of your world rule's six kinds have a frame and no rule.
- A promise made in a person's speech, taking what is someone's, and what a substance does.
- How the world's schedules choose again after a refusal.
- The values in every data table of appendix A. Only their shapes are given.

For several players:
- The order of steps across players, and whose card writes the shared passage (your question 5).
- How the clock and the world's moves are shared when characters are apart, or when one character's step spends time
  in a round. That is doc 45's matter. Nothing here keeps a clock on a line or a turn, so nothing here has to be undone.
- Working ahead on each card to shorten a round (section 11).
- The words of older engine lines for a group ("you" against a name) wait for the group work, by your answer of
  2026-11-24.

Other:
- A clever act that leans on a thing nobody tagged is under-rewarded.
- The result-first guarantee is only as good as checks that read prose without a model.
- Rooms the engine makes real may be hollow.
- Every format here is new. Training starts again from reviewed examples.

---

## 18. Yours to decide

1. **Does reaching for something the page showed make it real?** (`shown_binds`, section 6.) I recommend yes. Your row
   "What has been shown is not state" pulls the other way.
2. **The embedder's cut.** Doc 39, which you approved, narrows what the reader is shown by meaning. This design does not.
3. **Further calls about the same line.** Your one-reader decision says the line is read once. `pick`, `read_step`,
   `classify` and `judge` are more calls about parts of it.
4. **For an improvised act, is the die kept with the ruling?** Your reuse rule keeps the ruling: "the same act under
   unchanged circumstances reuses its ruling" `[owner: GOALS.md]`. Today the die is rolled again on each line
   `[checker]`. Here it is one setting, `DATA.improvised.keep_outcome`.
5. **The order of steps within a party's round,** and whose card writes the shared passage.
6. **May a kit good have a crude grade** made from real things (doc 66, question 3)?
7. **When the page shows a good the engine cannot back:** a trifle told as no use, or "none here" (doc 66, question 4)?
8. **When to train.** Every source says after the formats stop changing.
9. **The trial of section 16:** whether to run it, with which sides, and to what bars.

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
| One `round()` for one player or many; the telling written for a list of viewers | Your words of 2026-12-02; the newcomer |
| A plan keeps the codes of the list it was read against | The newcomer |
| A fight keeps its rounds: an allowance of steps before the foes act | The newcomer |
| The improvised act is a rule like any other: it runs through `operation()` and asks `blocked()` | The newcomer |
| A success never hides a dropped result; moving a person goes through the move rule | The newcomer |
| Kept answers hold nothing that depends on the asker; a kept "no" is told to the narrator; the page can still make it real | The newcomer |
| A question the engine asks back is kept under its character and read with the next line | The newcomer |
| A step whose condition fails waits once for the other players | The newcomer |
| `route` before any transaction; a block on a family stops its kinds; stock and room checked in `buy` | The newcomer |
| The die, and the shape of every data table (appendix A) | The newcomer |
| The list split into things, offers and what is known to be refused; three kinds of slot | Mine, to make it buildable |
| Pseudocode for every mechanism, and six cases walked through | Your request |

Unchanged from the second draft: the list built from state; steps bound when reached; the enabler rule; one way of
holding things, trifles and crude goods; a shared passage in the third person; seats with fixed, versioned formats and
one adapter each.

---

## 20. How far to trust this

- **It is my own proposal and its third draft today.** One critic found nine contradictions in the first draft. The
  review found five serious holes in the second, and I found one more checking it. A newcomer found the faults listed
  below in the third. Each form was broken by the first reader who tried ordinary lines on it.
- **Nothing here has been built or measured.** Every time in section 13 is an estimate.
- **Training is shown for one seat only,** the reader.
- **Scores from readers have failed to predict play in this project.** That includes the review's 68 and my own blind
  readers' numbers.

### 20.1 A newcomer's reading

One reader (Opus), given this file and nothing else, was asked whether they could build from it, and walked nine player
lines through the pseudocode that are not the examples above. They read the draft before these corrections.

**What they found.** Ten things they could not build without guessing, thirteen contradictions, a fault on eight of the
nine lines, and nine places where several players would have forced a change and not just an addition.

**The ones that mattered, and what was done:**

| Found | Corrected here |
|---|---|
| A code from the list read at the start meant something else once a step had changed the scene | A plan keeps its own codes (sections 3, 4, 5.2) |
| In a fight, one line was up to fifteen actions before the foe moved | `steps_allowed` (section 5.1) |
| An improvised act could report success while its result was dropped: "lower Corwyn down the well" | Refused before the roll, or told as not possible; a person is moved by the move rule (section 8.2) |
| The improvised act never asked `blocked()`, so a pinned character could act freely | It is a rule and its check asks (section 8.2) |
| A kept answer held what depended on the asker; a page could show a back door the world had refused, and the character was then refused | Sections 6 and 10 |
| A question the engine asked back went nowhere | `OPEN_QUESTIONS` (section 5.1) |
| The telling was for one player; the party round replaced it | `tell(viewers, rows)` and one `round()` (sections 5.1, 10, 11) |
| A second player's step that depended on the first was simply wasted if it came first | It waits once (sections 5.1, 11) |
| A model call inside a transaction (take handing on to the judge) | `route`, before anything opens (sections 2.1, 7) |
| No rule for using a carried thing, so lighting a torch was a die roll | Routine acts have rules (section 3) |
| The die, the data tables and several helpers had no shape | Section 2.6 and appendix A |

**Not corrected, and listed in section 17:** "wait until"; time and the world's moves for characters who are apart;
the order across players; a round as long as its longest line; the values in the data tables; news and ties; the reader
dropping a condition.

**Nobody has read these corrections.** They touch most sections. On this document's record, the next reader will find
more.

---

## Appendix A. The data tables

Shapes only. Every value shown is an example to make the shape plain, not a decision. Where the game has such a table
today I have not checked, unless a line says so.

```
DATA.tags            tag -> { blocks: [family], eases: [family], helps: [kind of attempt] }
                     wedged_shut: { blocks: [move.through], eases: [], helps: [] }

DATA.effect_kinds    kind -> { owner, may_be_on: [kind of record], tags: [tag], band: {weak, success, strong -> band},
                               ends, ways_out: [way out] }
                     barred: { owner: general, may_be_on: [way_out, part], tags: [wedged_shut],
                               band: {success: moderate, strong: hard}, ends: when_freed, ways_out: [pull_free, break] }
                     plain:  { owner: general, may_be_on: [any], tags: [], band: {success: moderate, strong: moderate},
                               ends: scene, ways_out: [] }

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
DATA.improvised      { max_leaves: 2, keep_outcome: yes | no }

DATA.term_types      section 2.3
DATA.general_offers  g1 to g4, section 3
DATA.goods           good -> { family, price, weight, what using it does, where it is sold, where it is found }
DATA.sizes           { carry: {tiny, small, large -> how many}, holds: what a thing or a part of each size can hold }
DATA.place_kinds     kind of place -> { parts: [kind], ways_out: [kind], chance: {kind -> never | 1 to 99 | always} }
                     inn: { parts: [hearth, cellar, kitchen, stable], ways_out: [front_door, back_door],
                            chance: { cellar: 60, back_door: 70, stable: 50 } }
DATA.roles           the roles a person can be made in       # the game has these today [measured: engine/ruling.py]
DATA.services        service -> { roles: [role], price }
DATA.world           { shown_binds: yes | no }
DATA.fight           { actions_a_round: 1 }
DATA.party           { order, shared_passage_card }
DATA.caps            every bound of section 1.6, and count
DATA.lines           rule -> its result lines, with no person in them
```

Helpers used above that belong to the game or to another document:

```
score(actor, check), die(actor)        the game's own check                              [not opened for this document]
price(seller, good, actor), stock, purse   the game's own trade
RULES.appear                           the engine's rule for a person appearing          [measured: engine/ruling.py]
RULES.move.may_carry, RULES.move.carry the move rule's own check and write, for moving someone else
check_passage                          doc 42, step 4d
order(plans) for a party               your question 5
```
