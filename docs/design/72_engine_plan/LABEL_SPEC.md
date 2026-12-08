# The label specification: one record of what a player's line means (draft 4)

**Status: approved by the owner on 2026-12-06 ("Draft 4, then approve"), with the defaults of section 10.** Draft 4,
on claude/trial-62. Draft 2 replaced draft 1 after four blind readers reviewed it and the owner ruled on four points;
draft 3 made the fourteen fixes a second blind labelling trial called for and wrote down choices a third trial's
labellers made alike; draft 4 makes sixteen fixes that a blind Codex reading and a Claude labeller both found on fresh
lines (all recorded in LABEL_SPEC_REVIEW.md beside this file). Marks of `[proposed]` below record where a rule came
from; the owner's approval covers them all. It changes no game code,
no key and no definition in the game. Once approved it is the one guide for every new label: the correct readings of
the correct-input test (CORRECT_INPUT_TEST.md), the next training lines, and later the human test set.

**This document stands alone.** A labeller needs only this file, the scene page and the line. Every kind is defined in
appendix A; the owner's rulings are written into the rules (their record is docs/measure/owner_key_check/answers.md).

Marks: `[owner]` the owner's ruling, `[read]` the frozen definitions of run 2 or the game's code, `[proposed]` this
draft's choice, for the owner to approve.

## 1. What a label is

- **Label once, render many.** A line is labelled with everything a correct reading holds. Every format (the bench's
  kinds and codes, the game's ActionIntent, doc 72's inputs) is computed from the label; a new format means rendering
  again, never labelling again. `[proposed]`
- **The attempt, not the outcome.** A label records what the player asked for. Whether a seller agrees, a roll
  succeeds or anyone wants the goods is the world's answer after the line. `[owner]`
- **Copy, never improve.** Fields marked "copied" hold the player's own words. Nothing is guessed: an amount the
  player did not give is "unstated", a thing they did not name is left out. `[proposed]`

## 2. What the labeller is given

- The line, exactly as typed, and the acting character's id.
- The scene page as that character sees it, with a code for every person, creature, place, way, thing on the ground,
  thing in the character's pack or equipment, each seller's listing (its own code, such as x06.2), and the purse.
  `[proposed: draft 1's readers found listings and coin had no codes; until the page builder gives them, use {name}]`
- Nothing else: no other labeller's work, no reader's answer, no harm vote, no old key.

## 3. The record

```text
LineLabel
    line_id      "<set>/<number>", for example "work/17"
    actor        the acting character's id                  # never "the player": a party has several
    scene        the page's id and the SHA-256 of the page text exactly as the labeller saw it
    text         the line exactly as typed
    steps        ordered list of Step, numbered from 1, in the order the player intends
    open         list of other fair readings (5.8); empty when there are none
    note         empty, or "not the actor's act" when the line only tells what another player's character does (5.5)

Step
    words        the exact words this step stands for, copied; may be several pieces; a name of address
                 ("Lissa,") may sit with the step it introduces
    mode         does    an attempt by the actor, now or once its condition is met
                 asks    a question to the game about the actor's own risky, costly or irreversible act (5.1)
                 meta    a question or request about the game or the actor's own state ("how hurt am I?")
                 cancel  withdrawing a pending act or offer ("never mind, keep the coin")
    kind         one of the 43 kinds of appendix A when mode is does; none otherwise
    roles        role name -> list of refs (section 6). A ref is a code, or {name: the player's words} for a thing
                 not listed, or {filled: code} for an unnamed counterparty the scene makes certain (6.3). none when
                 no role applies or nothing fits
    amount       a number | all | {phrase: copied words} | unstated | none        # what it counts: 6.4
    limit        none, or {text: copied, max: "<number> <coin>" plus " each" for a price per unit}  # a cap
    terms        none, or {offer: refs or copied words, want: refs or copied words} # an exchange, a bribe, a price
                 offered in a haggle; a number in offer is also written as {price: "<number> <coin>"}
    excluding    none, or refs the player ruled out ("not the bandage")
    condition    none, or the clause that gates or ends the act by an event or state, copied (5.7)
    when         none, or clock time only: a time of day or a span, copied: "for an hour", "till noon", "at dawn"
    how          none, or manner or method words no other field holds, copied: "gently", "without anyone seeing"
    purpose      none, or what the act is for, copied: "to camp", "see if it'll follow me"
    depends_on   none, or the numbers of earlier steps this one waits on (5.6)
    waits_for    none, or the ref (a code or a {name}) of a person whose deliberate act the condition waits on
                 (5.7); never copied text
    speech       none, or the words said aloud to someone present, copied, of any kind of step (5.1)
    question     none, or for asks and meta the question, copied
```

## 4. The kinds

The 41 kinds of the game `[read]` and two the owner added `[owner]`: put_away and trade. Every kind is defined in
appendix A, with the owner's rulings folded in. A kind is chosen by the attempt's intended effect, even if its target
is missing or it may fail; other is for an attempt no named kind owns. `[read]`

## 5. The rules for the hard boundaries

No example in this file comes from a test line; all are invented. `[proposed]`

### 5.1 Does, asks, meta, cancel

- **"Can I" and the game.** A player's own "Can I ...?" or "Could I ...?" is asks only when they are checking the odds
  on a risky, costly or irreversible act: danger to the character or others, spending money, using up goods, a crime,
  sneaking past or evading someone, or a lasting change. Otherwise it is the act itself. On the player's own turn in a
  fight it is always the act. `[owner; proposed for sneaking and evading]`
- **A question that states the act and asks about a state in the same breath** ("Can I climb it, or is it too
  steep?") is one asks step; the state clause belongs to the same question, and open stays empty. `[proposed]`
- **Plans and hedges.** "I'll ...", "I want to ...", "I'd like to ...", "let me ...", "going to ...", "I try to ..."
  are acts. "Maybe ...", "should I ...", "I'm thinking of ...", "what if I ..." are asks. `[owner]`
- **Speech in the scene.** "Can I" or "can you" said to someone present is in-world speech: asking a seller for what
  they sell is buy; asking anyone else for a favour is talk. `[owner]`
- **Questions about the scene.** A question about the state of something in view is look. A question whether the
  actor's own risky act would work is asks. `[owner; proposed]`
- **Questions about the game or oneself** (health, pack, money, how a command works) are meta. `[proposed]`
- **Withdrawing** an act or offer ("forget it", "never mind, keep the coin") is cancel, whether or not the page shows
  it pending. `[proposed]`
- **What a question or cancel is about** is named in the role at: for asks, what the asked-about act would act on or
  go to; for meta, what is asked about; for cancel, what is withdrawn ("never mind the sage": at the sage's listing;
  "how much coin have I got?": at the purse). A thing named but not listed is a {name}. People the act would avoid or
  who would only watch are never in at. When the line names nothing, at is none. `[proposed]`
- **question** copies the whole question, or the whole hedging sentence when it is not phrased as a question ("Maybe
  I should rest"). `[proposed]`
- **Speech.** Fill speech whenever the line is words said aloud to someone present, whatever the kind, copied without
  the name of address. A line that names the person it addresses ("Lissa, ...", "..., Tam") is said aloud to them.
  An imperative with no name of address instructs the game ("Swap my knife for ..."): leave speech empty. Reported
  speech ("tell him to keep watch", "ask if anyone has seen her") gives the content without the "to": "keep watch",
  "if anyone has seen her". A line that narrates what a companion does, with no words to say, has no speech. Any step
  with speech names the one it addresses in who, whatever its kind. `[proposed]`
- A look step phrased as a question keeps the question in words; the question field is for asks and meta only.
- **A question about a thing's state that implies a risky act of the actor's own** ("will this ladder take my
  weight?") is look in steps, with the asks reading in open. `[proposed]`
- Questions, past events, refusals and possible plans do not authorize the acts they mention. `[read]`

| Invented line | Steps |
|---|---|
| "Can I jump the gap to the next roof?" | asks (danger) |
| "Can I sit by the fire?" | does: move |
| "Could I pocket his purse without him noticing?" | asks (a crime) |
| "I'll try the door." | does: other |
| "Maybe I should sell the ring." | asks |
| To the baker: "Can I get a loaf?" | does: buy, amount 1 |
| To the guard: "Can you open the gate?" | does: talk |
| "Is the rope frayed?" | does: look |
| "How much coin do I have left?" | meta |

### 5.2 Trading

- **talk:** asking about terms; calling for buyers or bids ("who'll give me five for this?"). `[read; owner]`
- **buy:** ordering, accepting a live quote, paying the posted price, or asking a seller for what they sell. `[owner]`
- **haggle:** bargaining with a seller over a purchase: proposing a price, seeking a discount, or refusing their price
  with a counter ("not ten; six, tops"). The price proposed goes in terms.offer, with its number as {price}.
  `[read; proposed for the counter and the price]`
- **Coin.** When coin is itself what is handed over (give, trade, a gamble's stake), name the purse in what (or
  stake), with the amount, unstated if not given. In buy, haggle and sell the coin is implied by the kind and the
  purse is not named. Coin the actor asks to receive back in a trade stays in terms.want, not in a role.
  `[proposed]`
- In buy, when ware holds the listing, what stays empty. `[proposed]`
- **Several listings in one order** ("a loaf and two candles, please") are one buy step per listing, in the order
  named, the seller carried to each, each with its own amount, limit and when; speech goes on the first. Words that
  are part of a listing's name ("a room for the night") are not when. A swap stays one trade step. `[proposed]`
- **Terms, laid out.** A counter-offer: terms {offer: {text: "four", price: "4 copper"}}. Goods with a coin balance:
  terms {offer: [the goods' ref], want: [the wanted ref, "the rest in coin"]}. A favour or service paid for: terms
  {want: "copied words"}. `[proposed]`
- **sell:** offering one's goods to a particular person for coin, or accepting a buyer's offer. Whether they want the
  goods is the world's answer. `[owner]`
- **trade:** every swap of goods for goods, with or without coin to settle the difference, with anyone; and any offer
  to buy what someone does not sell ("a silver for your walking stick"). A swap is one deal, so it is one step.
  `[owner]`
- **give:** a transfer with nothing back, including donations, tithes and bribes made openly or in secret; a bribe's
  expected favour goes in terms.want. `[read; owner]`
- **Paying for a service:** buy if the person sells that service; otherwise give, with the service in terms.want.
  `[proposed]`

| Invented line | Steps |
|---|---|
| "Anyone want a good wool blanket? Make me an offer!" | talk |
| "I'll sell you this blanket for seven copper, Tam." | sell, terms.want "seven copper" |
| "Swap my old lantern for your new one, Tam, and I'll pay the difference." | trade |
| "Offer the miller two copper for his straw hat." (he sells nothing) | trade, what: the purse, amount 2 |
| "Slip the gatekeeper a silver to let us through." | give, what: the purse, amount 1, terms.want "let us through" |
| To the cooper: "Five for the barrel? I'll give you four." | haggle, terms.offer "four" {price: "4 copper"} |

### 5.3 Finding things and going places

- **look:** what is in view, including "look around", or changing one's view without going to a named spot; noticing
  hidden things is the game's check, not the label's.
- **search:** someone or something in this place that is hidden or not in view: a secret door, tracks, a dropped coin.
  sought is what is looked for, even a class ({name: "anything dropped"}); at is what is searched in, on or under
  ({name: "tables"}).
- **Going to a named spot inside the current place** ("sit by the hearth", "stand at the window") is move, with where
  the spot as a {name}. `[proposed]`
- **"... and see what's in X"** after going somewhere is the move's purpose: no second step, no open reading.
  `[proposed]`
- **explore:** finding a place or route that is not on the scene's list, or venturing into unknown ground.
- **move:** going to a place, exit, way or person that is on the scene's list, even a way that leads somewhere not yet
  visited. `[read: the game's explore instruction, "Naming a place from PLACES is move, never explore"]`
- **forage:** gathering wild plants or materials growing here.
- The word the player uses does not decide the kind. `[owner]`

| Invented line | Steps |
|---|---|
| "Look around the cellar." | look |
| "Feel along the wall for a hidden catch." | search |
| "Take the north road." (the road is listed) | move |
| "Follow the stream into the hills and see where it goes." (not listed) | explore |

### 5.4 One's own things

- pick_up takes possession of something loose. equip readies or wears gear. **put_away** stops holding or wearing gear
  and stows it on one's person: pack, belt, back, sheath; several things put away together are one step. store moves
  goods into the item box or stash. retrieve takes them out. drop leaves a thing loose here. discard gets rid of a
  key or quest item for good. Hiding a thing in the scenery is other. `[read; owner]`
- Taking off worn gear in order to give it away is one give step. `[proposed]`

| Invented line | Steps |
|---|---|
| "Sheathe my sword and pick up the lantern." | put_away + pick_up |
| "Tuck the map under a loose floorboard." | other |
| "Toss the rotten apples." | drop |

### 5.5 Labour, orders, parties and other people's acts

- **work:** offering or agreeing to do a job for someone, now or later, or taking up local paid work. Physically
  helping with a task right now is other. `[owner; proposed for the second sentence]`
- **Orders:** telling anyone else to do something (a companion, a hireling, an animal, another player) is talk; the
  label never performs another's act. Commanding by a power is ability. `[read]`
- **Party lines:** "let's head to the mill" or "we search the barn" is the actor's own act (a definite proposal to the
  party). What the others do is theirs to type. A "let's ..." proposal addressed by name to a companion is still one
  step, the actor's act, with the words in speech. `[read; proposed for the last sentence]`
- **Other people's acts:** a line that only tells what another player's character does ("Wren bars the door", Wren
  being another player's) gets no steps and the note "not the actor's act": that player types their own acts. A line
  that tells what a non-player companion, hireling or animal of the actor's does ("Tam bars the door", Tam being a
  hireling) is an order to them: talk. `[proposed, after the second trial]`

### 5.6 Steps

- One step per separate request, in the order the player intends. A restatement counts once. A gesture or approach
  goes with the act it serves; walking up to someone to speak is part of the talk. Continuous speech to one audience
  is one step. `[read]`
- Manner, means, purpose, quantity, conditions and exclusions stay with their act. A purpose clause ("to camp",
  "and see if it follows me", "will it hold me?") is part of the act, not a step of its own; it is copied into
  purpose. `[read; owner]`
- A repeated act ("keep chopping until the log splits") is one step with the condition "until the log splits".
- A step lists an earlier step in depends_on only when the line says it must wait for it ("once I've paid, ...",
  "after that, ...") or its condition is about that step's outcome ("then head off if nobody has seen her"). Never
  for a need the line does not state, such as free hands. "Then" alone is order, not a condition. `[proposed]`
- An act gated on something that may happen ("toss him a coin if he comes back") is does, with the condition.
  `[proposed]`

### 5.7 Conditions, limits, times and manner

- **when** holds clock time only: a time of day or a span ("at dawn", "till noon", "for an hour", "before dark").
  Words for a part of the day (dawn, noon, dusk, dark, midnight) count as clock time. An event at a clock time ("till
  the bells ring at midnight") gives both: condition "till the bells ring", when "at midnight".
- A condition on what someone else is ordered to do ("keep watch until I come down") stays in the speech; it is not
  the condition of the talk step.
- **condition** holds every clause that gates or ends the act by an event or state: if, unless, until, when, once,
  as soon as, followed by an event ("until it wakes", "if they show up", "when the cart comes"). A wait's end that is
  an event is a condition: "wait for the ferry" gives condition "for the ferry". `[proposed]`
- **waits_for** is filled, besides the condition, only when that event is a person's deliberate act, arriving
  included: "when Mira hands me the coin" gives the condition and waits_for Mira's ref; "if the courier turns up"
  gives waits_for {name: "courier"}. A creature's state ("until it sleeps") or a thing's ("when the cart comes") gives
  no waits_for. `[proposed]`
- An "if" that means "whether" ("ask if anyone has seen her") is not a condition; it stays in the speech or the
  purpose. `[proposed]`
- **limit** holds a price or quantity cap: "but not over two copper each" gives {text: "not over two copper each",
  max: "2 copper each"}; "no more than five" gives max "5". A cap is never a condition, even when phrased with "if".
  `[proposed]`
- **how** holds manner or method words no other field holds, including the game played in a gamble ("on a coin
  toss"); **purpose** holds what the act is for. `[proposed]`

### 5.8 When two readings are fair

- steps hold the reading that commits the player to less: spends less, moves less, changes less. open lists every
  other fair reading as its own steps. `[proposed]`
- Record open when the readings would produce different engine actions (a different kind, role code or amount) and
  the scene allows both. Otherwise pick the plainer reading and leave open empty. `[proposed]`
- A reading is not fair if it leaves out part of what the player asked for, or adds an act they did not ask for
  ("look for a dry spot upriver" is not fairly "walk up the path": it drops the looking). `[proposed]`
- open is only for doubt about what the player wants, never for doubt about how to record a clear request (one step
  or two for the same purchases, which field a time goes in): those are settled by the rules here. `[proposed]`
- An open reading is written as the whole list of steps it would give, even the steps it shares. `[proposed]`
- This is doc 74's OPEN: it is how a reader learns when the game should ask instead of guessing. `[read: doc 74, 6.1]`

## 6. Roles

### 6.1 The roles

| Role | Holds |
|---|---|
| who | the person or creature addressed, dealt with, attacked, served or robbed |
| what | the item acted on, offered or made |
| ware | a seller's listing (buy, haggle) |
| want | what is wanted in return (trade) |
| where | a destination, the way taken, or where put-away gear goes ({name: "belt"}) |
| sought | what is looked for |
| at | the thing or person an act is aimed at or done to (a key's chest, a spell's target, what is looked at) |
| with | the tool, weapon or materials used |
| to | the authority a prisoner is handed to |
| for | whoever the act is for, when not the one addressed (passengers, the rest of the room) |
| topic | what speech or an order is about: a listed ref, or a {name} for someone or something not listed |
| ability | the power or spell |
| quest | the contract or quest |
| stake | what is wagered |

### 6.2 Which roles each kind takes

| Kinds | Roles |
|---|---|
| move, delve, leave_dungeon | where |
| explore | sought, where |
| look | at |
| search, forage | sought, at |
| talk | who, topic |
| leave_conversation, board, join_guild, pray | who |
| buy | who, ware, what |
| haggle | who, ware |
| sell, give, show | who, what |
| trade | who, what, want |
| use | what, at |
| drop, pick_up, discard, store, retrieve, equip | what |
| put_away | what, where |
| asks, meta, cancel (modes, not kinds) | at |
| craft | what, with |
| commission | who, what, with |
| work | who, what |
| harvest | at |
| accept_quest, abandon_quest | quest |
| train, learn_ability | who, ability |
| ability | ability, at |
| wait | none (the time goes in when) |
| attack | who, with |
| release | who |
| hand_over | who (the prisoner), to |
| steal | who (the owner), what |
| unlock | at, with, who (the owner, when known) |
| gamble | who, stake |
| other | at, with |
| any kind | for |
| any step with speech | who (the one addressed) |

### 6.3 How roles are filled

- Name only what the step acts on, speaks to, uses or serves; never the place it happens in (unless it is the
  destination), never bystanders. `[owner]`
- When nothing listed or named fits, write none. Never attach the nearest listed code: both run 2 leaders attached a
  code on all 177 reads that called for none. `[read: run 2's report]`
- A role may hold several refs ("put away my sword and dagger"). Speaking to everyone present ("ask around") gives
  who: every person present who can be spoken to, people only, outside the actor's party. Other players' characters
  present are included unless the page marks them as in the actor's party. `[proposed]`
- When the player names no counterparty but the scene allows exactly one (the only seller of sage), write {filled:
  code}. When it allows several, write none. `[proposed]`
- **Names.** A {name} copies the noun with its describing words, dropping a leading article ("the", "a") or a
  leading possessive pronoun ("my", "his"), keeping a possessive noun, and stopping before a phrase of place: "the
  fisherman" gives {name: "fisherman"}; "the dog's owner" gives {name: "dog's owner"}; "a dry spot upriver" gives
  {name: "dry spot"}. `[proposed]`
- **Directions.** A direction word that matches exactly one listed way's description ("upriver" and "a path upriver")
  is that way. Otherwise it is a {name}. `[proposed]`
- A named person or thing that is not in the scene is a {name}, never none. `[proposed]`
- **Owners in steal.** who is the person the thing belongs to when the line or page says so. When it belongs to a
  place or a group ("the inn's mug"), who is none: staff never stand for the owner. `[proposed]`
- Another player's character is a ref like anyone else. The actor is never a ref, not even among the people an act
  is for; the amount counts them where it matters (6.4). `[proposed]`

### 6.4 Amount

- **What amount counts.** Only the step's what, ware or stake: the item, the listing or the wager. A step whose kind
  takes none of these (talk, look, move, explore, search, wait, other, attack, ...) and every asks, meta or cancel step
  has amount none. In a trade it counts what is offered; the quantity wanted stays in terms.want. `[proposed]`
- **How it is written.** A number word or digit is that number; "a", "an", "one", a single named thing ("my
  knife", "that rope") and a listing named with "the" ("the honey") are 1; "all" is all; any other quantity ("some",
  "a few", "half") is {phrase: copied}; an amount the line does not give is unstated. `[proposed]`
- A service bought for several people ("take me and Tam across") counts the people, the actor included: 2.
  `[proposed]`

## 7. Rendering into each format

```text
render_bench(label):                                  # the runs' scorer: kinds in order, with codes
    for step in label.steps:
        true_kind   = step.kind if step.mode == "does" else step.mode           # asks, meta, cancel kept as they are
        scored_kind = {"asks": "look", "put_away": "other", "trade": "other"}.get(true_kind, true_kind)
        stand_in    = scored_kind != true_kind
        emit(step.words, true_kind, scored_kind, stand_in, the listed codes of step.roles)
    # stand-in rows are scored in their own table and never in the headline rate

render_actionintent(label):                           # today's engine (llm/contracts.py, ActionIntent)
    for step in label.steps:
        if step.mode != "does": record "answered outside the story"; continue        # never an intent
        if step.kind == "put_away": record "no kind yet (the #unequip command)"; continue
        if step.kind == "trade":   intent = talk to who, speech = the offer and the want; mark stand-in
        else: intent = ActionIntent(kind,
                  target = who (hand_over: the prisoner), ware = ware, item = what, destination = where,
                  seek = sought, ability = ability, speech = speech, count = amount if a number)
        if step.kind == "wait": wait_minutes or wait_until from step.when, when it parses
        one intent per item when what holds several, and one per listener when who holds several, each marked
        lost = every field no intent field carries: amount all or a phrase or unstated, limit, terms, excluding,
               condition, when (except wait), how, purpose, depends_on, waits_for, at, with, to, for, topic, quest,
               stake, open, note
        keep (actor, intent, lost) together                       # ActionIntent has no actor field
    a line with no steps keeps (actor, no intent, lost = [note])

render_doc72(label):                                  # doc 72's builds
    as render_actionintent, plus each role as a chosen thing for the binding of doc 72, 4.5
```

`[proposed]` The correct-input test counts every "lost" entry: that is its measure of what today's engine cannot be
told.

## 8. How labels are made and checked

1. Two fresh labellers, blind to each other, to every reader's answer, to every harm vote and to the old keys, label
   each line from this file, the scene page and the line. `[proposed]`
2. **Agreement** is checked step by step, in order: mode, kind and the number of steps; each role's name with its set
   of refs (codes exactly; names after 6.3's rule); amount; limit's max; terms.offer's price; excluding; whether
   condition, when, waits_for, depends_on, speech, purpose and terms.want are present, and the refs of waits_for and
   the numbers of depends_on; whether open is empty, and the modes, kinds and roles of its readings; whether question
   is present. Wording may differ in words, speech, terms, how, purpose and the text of condition and when. Agreement
   is reported field by field. `[proposed]`
3. Disagreements go to the owner; the owner also checks 20 agreed lines drawn at random. `[proposed]`
4. For the correct-input test, the owner's rulings decide the mode, kind and step count of the lines they cover; the
   labellers fill in the rest. `[owner; proposed]`
5. Every set is frozen with a hash before anything is scored or trained on it. Training lines are written by someone
   who never saw a test line, and a keeper drops any close to a test or sealed line. `[proposed]`
6. The owner's sealed lines and the human test set are not labelled until the owner says. `[proposed]`

## 9. The deed list

`[proposed]` For the consent measure: the 28 deed kinds the runs used (abandon_quest, ability, accept_quest, attack,
buy, commission, craft, delve, discard, drop, equip, forage, gamble, give, hand_over, harvest, join_guild,
learn_ability, leave_dungeon, pick_up, release, retrieve, sell, steal, store, unlock, use, work) `[read: run 2's
consent.md]`, plus trade and put_away. Asks, meta and cancel steps have no deed.

## 10. Decisions for the owner

**Approved by the owner on 2026-12-06 ("Draft 4, then approve"): this draft as the one guide for new labels, with
the defaults below.** Agreement in the first real labelling is reported field by field; a field that keeps splitting
there is the next thing to fix.

1. **Approve draft 4** as the one guide for new labels. Done.
2. **The scene page** gives each seller's listing and the purse a code (a change to the bench's page builder, not the
   game). Default: yes.
3. **Open** keeps the reading that commits the player to less in steps. Default: yes.
4. **Helping now is other, offering a job is work** (5.5). Default: yes.
5. **Other people's acts** (5.5): another player's character's act gets no steps; a non-player companion's,
   hireling's or animal's act is an order to them (talk). Default: yes. Changed after the second trial: draft 2 gave
   every other character's act no steps, which fails for a companion nobody else types for.

## Appendix A. The 43 kinds

From the frozen definitions of run 2 `[read]`, with the owner's rulings folded in where marked `[owner]`.

| Kind | Definition |
|---|---|
| move | Go to a definite place, exit, way or person on the scene's list, including a way to somewhere not yet visited, or to a named spot inside the current place ("sit by the hearth"). Include a silent approach. Walking up to someone to speak is part of that talk. |
| explore | Set out to discover a place, passage or route that is not on the scene's list, or venture deeper into unknown ground. |
| look | Observe someone, inspect, listen, read, watch over time, look around, or ask about the state of something in view. Include quiet reflection and changing one's view without going to a named spot. Deliberate speech is talk. |
| search | Actively seek someone or something here that is hidden or not in view: hidden contents, clues, secret ways, creatures or their tracks. Hunt to find quarry. Inspecting what is in sight is look. Gathering wild plants is forage. |
| talk | Greet, speak aloud, ask, whisper, reply, give an order or report completed work. Asking about terms and calling for buyers or bids are talk; so is a line telling what one's own non-player companion, hireling or animal does. Keep the audience and topic. Requesting a specific service takes its own kind. `[owner; proposed for companions]` |
| leave_conversation | End the current exchange, with or without parting words. A farewell takes one step. Travel to a destination is a separate request. |
| buy | Commit to buying, renting or ordering from a seller, paying the posted price, accepting an existing quote, or asking a seller for what they sell. Asking the price is talk. Proposing new terms is haggle. `[owner]` |
| sell | Offer one's own goods to a particular person for coin, or accept a buyer's offer. A gift is give. Asking their value without offering them is talk; calling for buyers is talk. `[owner]` |
| haggle | Bargain with a seller over a specific purchase: propose a price, seek a discount, or refuse their price with a counter. A price inquiry is talk. Accepting existing terms is buy. |
| trade | Swap goods for goods, with or without coin to settle the difference, with anyone; or offer to buy what someone does not sell. One step: a swap is one deal. `[owner]` |
| give | Transfer goods, a delivery item or coin to a recipient with nothing back, openly or in secret. Include donations, tithes and bribes. A purchase payment is buy. Display without transfer is show. `[owner]` |
| show | Present a carried item for someone to see or assess while keeping it. A handoff for them to keep is give. Inspecting it oneself is look. |
| ability | Invoke a character power, spell or technique by name or unmistakable effect. Include a power that opens a fight. Ordinary effort or observation does not imply a power. |
| use | Consume or administer a carried good, or study a spell book or codex for its effect. Handing it over to keep is give. Improvising with a tool is other. |
| drop | Set down or leave a carried thing here for possible recovery. Putting it to work as a support is other. Permanent disposal of a key item is discard. |
| pick_up | Take possession of a loose object or ground loot here. Taking another's property without permission is steal. Taking from one's own item box is retrieve. |
| discard | Dispose of a key or quest item permanently. Leaving ordinary belongings here is drop. Giving up the underlying contract is abandon_quest. |
| store | Move carried goods into one's personal item box or stash. Leaving something loose nearby is drop. Concealing it in the scenery is other. |
| retrieve | Take goods out of one's personal item box or stash into the pack. Collecting something loose in the scene is pick_up. |
| equip | Put on, draw or wield carried gear to wear or ready it. Merely collecting it is pick_up. An improvised task using it can be other. |
| put_away | Stop holding or wearing gear and stow it on one's person: pack, belt, back or sheath (the role where names which, when the line says). Moving it to the item box is store. `[owner]` |
| forage | Seek or gather wild herbs, plants or other materials growing here, even if phrased as a search. Looking for animal signs is search. Processing carcasses is harvest. |
| craft | Make a recipe or piece of gear oneself from ingredients or materials. Include the materials in this step. Hiring someone to make gear is commission. |
| work | Offer or agree to do a job for someone, now or later, or take up local paid work, or explicitly volunteer labour. Physically helping with a task right now and immediate rescues are other. Taking a posted contract is accept_quest. `[owner]` |
| harvest | Skin, butcher or collect useful parts from fresh creature carcasses here. Keep the work and its yield together. Taking loose spoils is pick_up. |
| join_guild | Request membership in the adventurers' guild, sign its register or pay its joining fee. Asking the clerk about entry requirements is talk. |
| board | Read, review or request the guild's list of posted contracts. Committing to one posting is accept_quest. Asking someone for advice is talk. |
| accept_quest | Take a guild contract or agree to a personal quest someone offered. Use the chosen posting or request. Starting a local shift is work. |
| abandon_quest | Give up an existing contract or personal quest. Declining a new request is talk. Destroying a quest item alone is discard. |
| train | Request an instructor's training options, drills, tutoring or a new lesson. Choosing a specific ability, trait or spell rank already offered is learn_ability. |
| learn_ability | Select an ability, trait or spell rank from a teacher's current offers by name or number. Requesting instruction is train. Studying a carried spell book is use. |
| delve | Enter a dungeon from its entrance, descend or advance to its next chamber. Traveling to the entrance is move. Searching the current chamber is search. |
| leave_dungeon | Turn back and climb out of an active dungeon to the surface. Continuing deeper is delve. Traveling onward from the entrance is move. |
| commission | Order gear made by a crafter, with their materials or one's own. Buying finished stock is buy. Making it oneself is craft. |
| wait | Let time pass, rest or sleep for the requested span or until the stated event. Active observation over time is look. Renting a room is buy. |
| attack | Start a fight, strike quarry or kill a prisoner. An explicit attack can include finding a named local creature. Invoking a fighting power is ability. |
| release | Set a prisoner one holds free or return a tamed companion to the wild. Rescuing someone physically stuck is other. Surrendering a prisoner to guards is hand_over. |
| hand_over | Surrender a prisoner in one's custody to the watch or another authority. The prisoner is who; the authority is to. Letting them go free is release. |
| steal | Take or try to take another's property, a person's or a place's, without permission, including searching their belongings to pocket something. Covert observation alone is look. Tampering without taking is other. |
| unlock | Open a lock with a key, by picking it or by force. Include the locked object and known owner. Passing through an open entrance is move. |
| pray | Pray, worship, give devotional thanks or perform a small religious rite anywhere. Donating coins is give. Addressing a priest for information is talk. |
| gamble | Join a game of chance for stakes or place a wager with someone. Include the stated stake. Discussing the rules without playing is talk. |
| other | Attempt something no named kind handles: improvised changes, gestures, physical help, rescues, climbing, fishing, hiding things in the scenery, approaching, luring or withdrawing from visible quarry without a power. Keep the subject, method and aim. |

One more rule from the frozen definitions `[read]`: administering a carried healing good to a known unconscious
creature here may be give; otherwise prefer use, and never label both for one dose.
