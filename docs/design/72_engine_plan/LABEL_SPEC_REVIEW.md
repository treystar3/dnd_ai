# What four blind readers found in the label specification (draft 1)

Written 2026-12-06 on claude/trial-62. The readers were fresh sessions that saw only LABEL_SPEC.md (draft 1), plus
what their part needed: two labellers had one invented scene and 13 invented lines; the engine reader had
llm/contracts.py (ActionIntent) and engine/actions.py; the game-master reader had the spec alone. None saw the owner's
rulings, the project's instructions or memory. Their full reports are in this session's transcript; this is the digest.

Marks: `[measured]` counted from the readers' outputs, `[read]` a reader's finding checked against a file, `[mine]`
my judgment.

## 1. The two labellers compared

`[measured]` On the 13 lines:

| Field | Same on |
|---|---|
| Mode, kind and number of steps | 13 of 13 lines |
| Every field the spec's agreement rule checks (mode, kind, roles, amount, excluding, condition) | 10 of 13 |
| The open field (not checked by the rule) | 12 of 13 |

The three lines that differed:
- Line 5 "Ask around if anyone's seen my brother ...": who was none for one labeller, Odric and Lissa for the other.
- Line 6 "Buy three bunches of sage but not if they're more than two copper each": one put the price limit in condition
  and terms, the other only in terms.
- Line 10 "Toss a copper to the dog's owner if they show up": {name: "a copper"} against {name: "copper"}.
- Line 2 "Odric, can you take me and Bran over before dark?": one recorded open (talk or buy, since money is spent),
  the other did not.

`[mine]` Two cautions. Both labellers were the same model, so shared habits raise agreement; and agreement is not
correctness: both read line 5's listed river path as explore, while the game's own explore instruction says "Naming a
place from PLACES is move, never explore" `[read: engine/actions.py]`. Each labeller listed 20 to 40 guesses; 9 of 13
lines needed a guess on a checked field.

## 2. Findings, grouped, with the draft-2 fix proposed

### Needs the owner (rulings challenged or choices to make)

1. **"Can I" scope.** The game-master reader: at a table "Can I shove him off the ledge?" means "I shove him";
   treating every "Can I" as a question makes the player type it again. It suggests asks only when the player is
   checking the odds on a risky, costly or irreversible act, with the answer ending in a one-word "Do it?" offer;
   free or reversible acts and the player's own combat turn are does. The labellers found asks and look blur on
   lines like "Is that twine strong enough to hold my weight?". `[mine]` I agree with narrowing it.
2. **Swaps.** The game-master reader: sell + buy loses a swap's all-or-nothing nature; if the buy fails, the player
   has sold the knife they meant to swap. `[mine]` A swap is one deal; I would label every swap as one trade step,
   keeping sell and buy for when the player names a sale or a purchase.
3. **Asking a seller for what they sell.** The rule ("asking a seller to supply something is buy") and the ferryman
   example (talk) contradict each other; both labellers hit it. `[mine]` Buy, matching the owner's room ruling, with
   the example changed.
4. **Plans and hedges.** "I'll offer ...", "I want to ...", "let me ..." are not covered. Proposed: these are does;
   hedges ("maybe", "should I", "thinking of") are asks.

### Fixes that need no new ruling

5. **The spec must stand alone.** Both labellers: the 41 kinds are named but not defined, and the owner's rulings
   are referenced but not included. Draft 2 carries every kind's definition, with the rulings folded in.
6. **Roles.** The engine reader and both labellers: many kinds have no roles though the engine fills them (steal's
   item, unlock, gamble's stake, hand_over, whose target is the prisoner, craft, commission, quests, train,
   learn_ability) `[read: engine/actions.py]`; attack has no weapon, use has no target ("the key on the chest"), talk
   has no topic, look and other cannot name what they act on. Draft 2 gives every kind its roles, lets a role hold
   several things, and adds a beneficiary ("for") role.
7. **Listings and coin have no codes.** Draft 2 asks the scene page to code each seller's listing and the purse; until
   then {name}.
8. **Amount.** No value for "some", "half", "a couple", or for steps with nothing to count; "a" gives 1 only by
   example. Draft 2: a number, all, a copied quantity phrase, unstated, or none; "a"/"an" and a definite single thing
   are 1.
9. **Condition, terms and limits.** Section 3 puts a price limit in terms, section 11 calls it a condition, and the
   example records "then" as a condition. Draft 2: a separate limit field; condition only for clauses that gate the
   act (if, unless, until, when); "then" is order, kept by depends_on; "if" meaning "whether" is not a condition.
10. **Open.** Its structure and the test for "fair" are undefined, and agreement ignores it. Draft 2: steps hold the
    plainer reading, open lists the others; record open when the readings would produce different engine actions and
    the scene allows both; agreement checks it.
11. **Lines with no rule.** Party lines ("we", "let's"), cancels ("never mind"), status questions ("how hurt am I?"),
    repeated acts ("keep hitting him until he drops"), standing orders ("if they show up"), people not present,
    reported speech ("tell him to ..."), "look around". Draft 2 gives each a rule.
12. **Rendering.** The engine reader: asks, put_away and trade cannot be built into ActionIntent at all; "all" and
    "unstated" lose information silently; wait's own time fields are never filled; ActionIntent has no actor; nothing
    marks a stand-in row, so a reader could be flattered. Draft 2: asks is never an intent; trade renders as talk with
    the offer as speech; put_away stays out of replays until it exists; every rendered row carries the true kind, the
    scored kind and a stand-in flag; the actor and every lost part are recorded beside each intent.
13. **More than one player.** A step can only wait on steps in its own line; each actor's scene page differs (packs).
    Draft 2: a step may wait on an event outside the line; the scene is recorded per actor.
14. **Small fixes.** The scene hash's form, line_id's form, depends_on counting from 1, the agreement rule's fields
    (open, depends_on, question), how {name} is copied (articles dropped), and where the new kinds come from.

## 3. Draft 2: a second blind labelling trial (2026-12-06)

Two fresh labellers (the same model as before, again seeing only the spec and the lines) labelled 23 invented lines:
the 13 of the first trial and 10 new ones aimed at draft 2's new rules.

`[measured]` Agreement by draft 2's own rule (section 8):

| | Draft 1 | Draft 2 |
|---|---|---|
| The 13 repeated lines, every checked field | 10 of 13 | 12 of 13 |
| The 10 new lines, every checked field | not tried | 7 of 10 |
| All lines: mode, kind and number of steps | 13 of 13 | 23 of 23 |

The four lines that still differ:
- Line 9 "Look for a dry spot upriver to camp": one labeller added move as an open reading.
- Line 18 "Let's wait for the ferry here, Bran": "for the ferry" went to when for one labeller, waits_for for the other.
- Line 19 "Bran grabs the twine": one labeller added an order to Bran (talk) as an open reading.
- Line 21 "Pay Odric to carry a message to the village for me": one named the purse as what, the other did not.

`[mine]` Both labellers read the owner's rulings the same way on every line that tests them: buy for asking the
ferryman, trade for both swaps, asks for the risky questions and does for picking up the twine, sell for apples Lissa
does not buy, look with asks as an open reading for the twine question.

What both still found unclear, with the draft-3 fix proposed:
1. Event clauses: condition, waits_for and when overlap. Fix: when holds clock time or a span only; condition holds
   every clause that gates or ends the act by an event; waits_for is a ref to the other character whose act the
   condition waits on, never text.
2. Amount: which thing it counts. Fix: amount counts what (or ware for buy and haggle) only; kinds with neither have
   none; in a trade it counts what is offered, and the quantity wanted stays in terms.
3. Roles on asks, meta and cancel. Fix: these steps may name what they concern in at; a cancel names what it
   withdraws when the line names it.
4. Coin. Fix: any transfer of coin names the purse in what, with the amount (unstated if not given).
5. A haggle's price. Fix: terms.offer, with the number parsed; agreement checks it.
6. Speech in direct address. Fix: speech is filled whenever the line is words said aloud to someone present, of any
   kind, without the name of address; empty when the line instructs the game.
7. Names: where they end. Fix: copy the noun with its describing words, drop a leading article or possessive pronoun,
   keep a possessive noun ("dog's owner"), stop before a phrase of place ("dry spot", not "dry spot upriver").
8. A direction that matches one listed way's description ("upriver", "a path upriver") is that way.
9. "Ask around": everyone present who can be spoken to, people only, outside the party.
10. depends_on is filled when a step's condition is about an earlier step's outcome.
11. Purpose: a new copied field (purpose), not checked for agreement, counted as lost.
12. Open: a reading that leaves out part of what the player asked for is not fair.
13. A non-player companion's act ("Bran grabs the twine"): nobody else types for them, so it is an order to them
    (talk); only another player's act gets no steps. This changes draft 2's proposal 5.
14. Small: put_away may name where the gear goes ({name: "belt"}); limit.max is written "<number> <coin> [each]"; the
    actor is never a ref; agreement compares role names with their sets.

## 4. Draft 3: a third blind labelling trial (2026-12-06)

Two fresh labellers (the same model again, seeing only the spec and the lines) labelled 28 lines: the 23 of the second
trial and 5 new ones aimed at draft 3's changes. The scene gained Wren, another player's character, and a locked shed.

`[measured]` Agreement by each draft's own rule:

| | Draft 1 | Draft 2 | Draft 3 |
|---|---|---|---|
| The 13 lines of the first trial | 10 of 13 | 12 of 13 | 12 of 13 |
| The 23 lines of the second trial | not tried | 19 of 23 | 22 of 23 |
| All lines of that trial | 10 of 13 | 19 of 23 | 27 of 28 |
| Mode, kind and number of steps | 13 of 13 | 23 of 23 | 28 of 28 |

The one line that differs, line 5 "Ask around if anyone's seen my brother ...", differs only because the scene now has
Wren: one labeller counted another player's character among the people asked, the other did not. The five new lines
matched exactly: Wren's act got no steps, "till nightfall" went to when, "until the rain stops" to condition, the bet
named the purse as its stake, and "Bran, fetch the twine for me" became talk to Bran.

`[mine]` What both labellers flagged was mostly a place where they made the same choice without a rule saying so.
Proposed clarifications, none changing what a line means:
1. topic may hold a {name} (6.1 said listed only; 6.3 said a named thing is never none).
2. "Ask around" includes other players' characters present unless the page marks them as in the actor's party.
3. at on asks and meta is filled whenever the question names or points to a listed thing.
4. waits_for: a person's deliberate act, arriving included; never a creature's state or a thing.
5. Speech: a line with a name of address is said aloud to that person; an imperative with no name instructs the
   game. Agreement checks whether speech is present.
6. A state question that implies a risky act of the actor's own: look in steps, asks in open (both did this).
7. "The X" for a listing is 1; coin received in a trade stays in terms.want; a "let's ..." proposal addressed to a
   companion is one step; topic is what the speech or the order is about; "look for a dry spot upriver" is explore;
   buy's what stays empty when ware holds the listing; the game in a gamble goes in how; "nightfall" and "dark" are
   times of day.

`[mine]` Caution, as before: every labeller has been the same model, so this measures the spec's clarity for one kind
of reader. The gold labelling should report agreement field by field, and a field that keeps splitting there is the
next thing to fix.

## 5. Codex's blind reading of draft 3 with clarifications (2026-12-06)

A fresh Codex session, a different model from every earlier labeller, read only the spec (SHA-256 starting 4ca3fc77)
and two line files: the 28 lines of the third trial and 15 fresh lines in a new scene (an inn) that no labeller had
seen. It wrote label_trial/codex_labels.md and changed nothing else `[run]`. A Claude labeller (E) labelled the 15
fresh lines first, as a baseline.

`[measured]` Codex against the Claude labels, by the spec's agreement rule:

| | Every checked field | Mode, kind and number of steps |
|---|---|---|
| The 28 lines of the third trial (against labellers C and D) | 27 of 28 | 28 of 28 |
| The 15 fresh lines (against labeller E) | 10 of 15 | 14 of 15 |
| All 43 | 37 of 43 | 42 of 43 |

On the third trial's lines Codex agrees with Claude as often as the two Claude labellers agreed with each other; the
one difference is trial/1, where Codex added look as an open reading. On the fresh lines the differences were:
- fresh/1 "Maud, a room for the night and a bowl of stew, please": one buy with two listings (Codex) against two buys
  (Claude).
- fresh/2 "Could I sneak upstairs without Maud seeing?": both asks; Codex named Maud in at as well as the stairs.
- fresh/6 "... pocket the pewter mug" (the inn's): both steal; Claude named the innkeeper as owner, Codex named no
  owner and linked the step to the first (depends_on).
- fresh/12 "Maybe I should give the cat some of my stew": both asks; Claude also named the stew in at.
- fresh/15 "Head out the back door and see what's in the yard": both move with a purpose; Codex added a separate look
  as an open reading.

`[read: codex_labels.md]` Codex's verdict: "Clear enough for a trial with someone to resolve disagreements. I would
not freeze the labels as a reference set yet." Its first change: each distinct listing in a purchase becomes its own
buy step, with the seller carried across and each count, cap and time attached to its purchase.

`[mine]` Both models, separately, flagged the same new boundaries on the fresh lines, and none is a disagreement about
what a player wants. Proposed for draft 4:
1. Each listing in a purchase is its own buy step, the seller carried across (Codex's first change; labeller E did it).
2. Evading detection (sneaking past someone) counts as risky: asks.
3. A question that states the act and asks about a state in the same breath ("Can I wade across or is it too deep?")
   is one asks step, with no open reading.
4. "... and see what's in X" after going somewhere is the move's purpose, with no second step and no open reading.
5. at names what the asked-about act would act on or go to, never people avoided or watching; it may hold a {name}.
6. Going to a named spot inside the current place ("sit by the hearth") is move with where {name}; look's "shifting
   position" is changing one's view without going anywhere. This fixes a contradiction draft 3 introduced.
7. depends_on only when the line says the order matters or a condition refers to an earlier step, never for a need
   the line does not state (free hands).
8. An event at a clock time ("till the bells ring at midnight") records both condition and when.
9. A narrated order to a companion has no speech; reported speech keeps its content.
10. In search, sought is what is looked for, even a class ({name: "anything dropped"}); at is what is searched in, on
    or under ({name: "tables"}).
11. Open is only for doubt about what the player wants, never for doubt about how to record a clear request.
12. Theft from an institution ("the inn's mug"): who is none; staff never stand for the owner.
13. One worked layout for terms: a counter-offer with its price; goods plus a coin balance.
14. Agreement also checks that purpose and terms.want are present, and compares modes and roles inside open readings.
15. Rendering keeps every listener when who holds several, and records the note on a line with no steps.
16. Any step with speech names its addressee in who, whatever its kind ("Let's wait for the ferry, Bran").

## 6. Approval (2026-12-06)

`[owner]` "Draft 4, then approve." Draft 4 makes the sixteen fixes of section 5 and is approved as the one guide for
new labels, with the defaults of its section 10. SHA-256 of the approved file: 92abda388a4640c7d6de01065a2ef2cd289886fd
7fd9f55dcccc90c295e70462. No further trial was run on draft 4; the first real labelling reports agreement field by
field, and a field that keeps splitting there is the next thing to fix.
