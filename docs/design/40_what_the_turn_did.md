# 40. What the turn did: the narrator is given the engine's facts, and a passage is checked against them

A plan for the owner, 2026-11-22: "Yes draft up a design doc and make sure we're not planning features that we're going to write
over". It is the design of docs/design/09 B1 ("the engine writes a beat; the model writes prose") in the form that lasts, and the design
docs/design/21 section 7 (group E) said it needed before any code. Pillar 1 (prose and game state agree), checklist item 2 (no
facade), "infrastructure over patches". Written against play/faults at fffeb14. **Approved:** the owner on 2026-11-22, "Yes approve with all six": the
recommended answer to each question below. A read-only review of the first draft against every design doc and the code changed it
in the places marked *(review)*.

## Why

The blind two hours (docs/play/2026-11-22_blind_two_hours.md) found the engine right and the narrator not: kills, loot, a burned nest,
a refund and a sale the engine never made. The players ended by reading the side panes and treating the prose as decoration. That is
the largest class the blind plays have met. The one reader (docs/design/39) does not touch it: the reader is the input side, and this
is the output side.

## What there is now

- **A passage is set up by a brief written by hand at its call site:** 147 `narrate` calls in 32 files (inventory_actions 20,
  law_actions 14, world 12, camp_actions 11, arc_actions 10, matters 9, act 8, dungeon_actions 7, and on). Each brief mixes, in its
  own words, the engine's facts, outcome words ("THE GAME HAS DECIDED" or "NOT DECIDED YET", about 40 times in 11 files) and
  prohibitions ("Nothing else is won or lost", "Show only", "do NOT", over a hundred).
- **Other narrator paths** have briefs of their own and no action kind: the fight's opening, round and aftermath
  (scenes/combat_scene.py, llm/combat_prompts.py), a moment (engine/moments.py), a road event (scenes/road_actions.py), a dialogue
  frame (banter, the mentor, the party), the goddess, an arc's story, and the narrations in matters, events and court.
- **The turn's record (engine/ledger.py) is the typed fact the narrator gets** (`told`, "WHAT THE GAME DID THIS TURN"), and a person
  answering reads the same (`decided`). It holds every coin move (f805), an item gained (scenes/inventory_actions.py to_pack writes
  `gained`, and all its callers go through it: a purchase, a craft, foraging, a pick-up) or left on the ground, a way shut (`closed`),
  some arrivals, a person or thing the ruling makes real (`made`). *(review)*
- **The engine's events (engine/domain_events.py, its bus)** already publish much of what the record lacks: FightBegun, FightEnded
  (with the dead and the fallen), PlayerFell, MemberDied, Fled, Spared, CreatureKilled. They feed reactions and memories, never the
  narrator. *(review)*
- **What neither holds for the narrator:** a kill and a fight's beginning and end as told facts, an item lost (sold, used, stolen,
  dropped), a lock opened or closed (scenes/law_actions.py unlock writes nothing), and the fight's round, whose facts are its own EVENTS
  and FOES NOW lines.
- **The checks on a passage after it is written:** an invented creature (engine/phantoms.py, f701), invented coin (engine/purse.py
  found, f797, only when no coin moved), machinery (engine/hygiene.py), invented speech, the content guard and the script check, B3's
  shape check, name mending, and three word lists on a turn where nothing happened (voice_rules.contradicts_nothing). Each check that
  sends back keeps its own "sent" flag (llm/gateway.py), and `fresh` (scenes/voice.py) rewrites on its own. `contradicts_nothing`
  makes a third call and then puts a fixed line in place (ATTEMPT_ONLY), against the owner's rule "never a fixed line in its place"
  (GOALS.md, doc 37's row). None checks a kill, an item, who is present or fallen, or the hour or the sky. "fashion: JSON only" passed
  the gate because the gate looks for the shapes of structure, not the prompt's own instructions said back.

## What it becomes

**1. Every outcome is one fact, written once.** *(review)*
- **What the bus already publishes becomes rows by one subscriber:** an event's type maps to a row of the record with its `say`, in
  data. A kill, a fight begun or ended, a character or companion fallen, a foe fled or spared: one writer each, the event, and no second
  record beside it.
- **Only what no event covers gets a row where it happens:** an item lost (sold, used, stolen, dropped), a lock opened or closed.
- **A new kind of row needs its stand-in lines** (data/rules/failures.yaml), which the owner reads first (doc 24, f712).
- **The aftermath's heads are built from the rows** (THE FALLEN, THE PLAYER FINDS, LEFT LYING HERE), so a kill is told once, not by
  its row and its head both (doc 37's F, "one outcome told once").

**2. What a step did is its kind, its result and its rows.** The kind is the action catalog's (engine/actions.py, 41 kinds), the list
the one reader offers. The result is one of a few (done, refused, failed, partial, not decided yet). There is no second list of kinds
of moment: doc 09's sketch had one (search_fruitless, arrive, blow_landed), and two lists would drift apart. The paths with no action
kind (a moment, a road event, a frame) declare their outcomes in their own data files, beside what defines them, not in a list of their own.

**3. What is withheld is computed, not written.** *(review)* Each catalog kind declares the kinds of row it can write (in the same
entry where doc 39 declares its slots). What a step did not do is those kinds less the ones it wrote: a search that wrote no `found`
row withholds "any find". The narrator is told it as a plain line. No table of prohibitions to keep in step with the code.

**4. The brief becomes data, once.** *(review)* Each kind and result has a stage entry in data: how the moment is seen ("hands, dice
or cards, the faces round the table"), with fields the engine fills. The outcome words and the prohibitions leave the code, because
the rows and part 3 now say them. The stage goes to data in the same pass, so that if doc 09's style half is ever taken (one angle a
time, a register), it is a field added to the same entries and no call site is touched again.

**5. One fact pass on every narration, with no model.** *(review)*
- **Every check runs in one pass** on a passage and the turn's facts, and the passage is sent back **once**, naming every mismatch
  together, only when `budget.room_for_passage()` allows. Then the second answer stands, logged: the owner's rule, with no fixed line.
  The checks that send back today join it, so a passage never meets several send-backs.
- **`contradicts_nothing` and its fixed line are retired** when the coin and item checks stand.
- **The checks, each a function of a sentence and the facts where it can be:**
  - coin claimed in each direction against what came and what left: **only if a blind play shows it happening.** f806 built the
    facts (what came and what left, from the input's rows) and keeps f797's reading; reading the direction in the prose was set aside
    (the owner, 2026-11-22: "Yes keep the facts half"), since its word patterns sent ordinary trade back and 238 passages of two blind
    plays held no case of it;
  - an item claimed gained or lost that no row moved;
  - a foe told dead, fled or taken against the fight's state; a fallen companion told acting (doc 21, 2.2); the foe a fight's opening
    names against the fight (2.16);
  - an hour or weather the clock and the sky do not hold (2.14, 2.17);
  - the prompt said back: a sentence that repeats the narrator's system prompt or the request's instruction lines ("JSON only", "as
    per instructions"). The narration request is a plain string today, not a typed prompt as speech's is, so this compares against the
    system prompt and the request's fixed lines; medium, not small.
- **A person the passage places where the roster has no one** follows the owner's Q26 ("improvised people should be able to become
  real people if a narrative calls for it") and doc 26 section 5.2: made real where the place could have them (a town has a watchman),
  as f394 makes a narrated place real, and sent back once where it could not. It shares speech's check (engine/truth.py check_speech)
  rather than being a second one. It is a step of its own, since making people real touches the population and memory.
- **Group E's other parts:** town talk handed to the narrator where there is no town (2.4) is an input fault, fixed in what the
  narrator is given; a distance a speaker tells is a fact the speaker is given from the map.

## Built so it is not written over

| Planned elsewhere | What happens to it |
|---|---|
| doc 09 B1, the facts half | This document. |
| doc 09 B1, the style half (one angle a time, register, show lists), B2 (scene memory, callbacks) | **Not built here.** Taken up only if a blind read after this lands still finds the prose samey, and after the owner decides on a trained narrator (doc 09 C1), which learns variety from the data and would leave an angle machine with nothing to do. If taken, it is fields added to part 4's stage entries: no call site is touched again. |
| doc 21 section 7, group E | Designed here, every part (above); that section points to this. |
| doc 37 f800 (one outcome told once; a dropped change not told; barring fitted to the ways) | Its first part is part 1 here. **Changing the approved order (D, A, C, B, F, E) is the owner's**, question 2. Barring fitted to the ways is a rule of the act ruling and stays a small fix of its own. |
| f806, the purse check by direction | Built as its facts half (the owner, 2026-11-22): the input's rows give what came and what left, which the one pass reads. The direction in the prose waits for a case in play. |
| doc 37 f798 (what a person buys; the offer check on speech) | Unchanged: speech. Its check takes the same shape (a sentence and the facts). |
| doc 39, the one reader | **Independent of the reader's switch.** *(review)* The reader ships off and is kept per group only if it measures; with its switch off the old path stays exactly as it is. So the briefs' move does not sit behind it or wait for it. It follows the reader's groups (people, trade, movement, things, the world's acts, fights) so each group's work is reviewed together, but it is its own feature. The catalog entry each kind has holds the reader's slots and the kinds of row it can write. |
| doc 39, the dungeon master arm | Its "narration from the results alone" is these rows. Nothing to redo. |
| doc 02, the one ruling; doc 28 Part B (combat onto the ruling) | The ruling's `works` text is stage, never a fact (doc 37, number 1); its changes are rows. **The fight's round:** its EVENTS lines are the round's facts and stay so until Part B moves a fight's acts onto the ruling; the round's checks are built after Part B, on what it leaves, not before. |
| doc 09 B4, decide then speak | A person answering already reads the record (`decided`); their decision becomes rows of the same kind. The speech marker "[THE GAME HAS DECIDED" (npc reply, contracts) is speech's and stays. |
| Other narrator paths (a moment, a road event, a frame, the goddess, an arc's story, matters, events, court) | Each is moved in step 5 like a handler: told the rows of its turn (today none of them is), its outcomes declared in its own data, its stage to data. |
| Streaming (after B3, f793) | The new checks read a sentence where they can, so streaming can run them as text arrives. The existing ones read a whole passage (phrase overlap, worn words, the blow markers, phantoms). What the stream does on a hit is decided when streaming is designed, with doc 26's open question 5; this plan proposes no rule for it. |
| doc 09 A4, the system prompt cut to a card | A "never" a check now covers may come out of the prompt, **measured, never assumed**: A2 found that taking the lists out nearly tripled the send-backs (GOALS.md, prose section A). |
| doc 35, play first (a draft) | Its proposed freeze would hold this plan until its milestone. If the owner takes the freeze, this waits. |
| Multiplayer (checklist 8) | Rows are kept per character (engine/actor.py registers) and written by character id. A second character in the scene is told the rows of what they saw. |
| A trained narrator (doc 09 C1) | Trained after the facts' form is stable, since an adapter learns the prompts it was trained on (doc 09's own order). |

## The order, each a feature, the suite green at every step

| | What | Size |
|---|---|---|
| 0 | f806: what came and what left, from the input's rows, for the coin check (the direction in the prose set aside) | Small |
| 1 | The one fact pass: the send-backs that exist joined into one, under the budget, naming every mismatch; `contradicts_nothing`'s fixed line gone once the coin check stands. *Counting built, f1190 to f1226 (on the held-out set 109 of 122 false claims caught, every kind 83% or more, and 6 of 352 true passages flagged, 31 December): coin, item, item count, creature dead or fled, and a step not done, each find sorted as recorded otherwise or as told with nothing recorded. Word rules caught about half of what they had not been written for, so the game's own model reads instead, beside the turn and never in it (engine/story_reader.py), and its finds go to logs/story_check.jsonl; no send-back joined yet. The kept cases give the check facts that play does not hand it yet (what somebody was given or paid before), so it catches less in play than its score says. f1227 (owner, 31 December) adds a kind of its own, holding: a thing a passage has the player hold, wear or carry that the record does not list; ordinary clothes, and what is new and conflicts with nothing, are left out. On cases it was not fitted on, 20 of 26 caught at the first reading, 23 after changes made on other cases and on the reviews, and 0 of 225 true ones flagged; 25 of the 26 were made by taking a thing out of the recorded pack, so how much it catches of the model's own mistakes is not known (data/replay/story_check/holding.jsonl)* | Medium |
| 2 | The prompt said back (the "JSON only" class) | Medium |
| 3 | Events to rows by one subscriber; rows for an item lost and a lock; the aftermath's heads from the rows; stand-in lines for the owner to read | Medium, several features |
| 4 | The checks those rows allow: items, foes and the fallen, the opening's foe, hour and sky; town talk where there is no town | Small each |
| 5 | Catalog kinds declare their rows; withheld computed; each brief's outcome words out and its stage to data, group by group, and the other narrator paths | Large, over many features |
| 6 | A person the passage names: made real where the place could have them, sent back where not | Medium; its own design note first |

Steps 0 to 2 need no new rows and no card, and could start now. Step 3 is the foundation for 4 and 5.

## Measure

- **The blind plays' invented outcomes,** counted from the logs before and after: the same blind hour, played again after step 4.
- **The night run's Consistency counts** (tools/latency.py consistency_table), widened to each class a check covers.
- **Each check's send-backs,** true and false, on a pod night; the one pass's rate priced against the minute on the 3060.
- **Steps 5 and any prompt cut are prose changes,** kept only if the prose measures hold against the span of two baselines and blind
  readers prefer it at the owner's 60% bar (GOALS.md, prose section A).
- **The goldens** re-blessed where a step changes their requests (stub_fight meets the fight's rows in step 3), every row explained.

## Risks

- **A check that reads prose is wrong both ways.** "He falls" may be a foe stumbling. Each check counts its send-backs, and one that
  sends back more than it catches is taken out.
- **The model can ignore what it is told was not done,** as it ignores today's prohibitions. That is why the checks exist.
- **More rows make a longer request.** Rows are short and told once, and the withheld line replaces the briefs' prohibitions. Priced at
  each step.
- **Step 5 is large:** 147 call sites and the other paths. It is done once, to data, so that nothing after it has to touch them again.

## Questions for the owner

1. **The facts half only,** with the style half (angles, register, scene memory) left until a blind read asks for it and the
   trained-narrator decision is made; and the stage moved to data now so the style half would need no second pass? Recommended: yes.
2. **Doc 37's f800 taken into step 3 here,** which changes the approved order of doc 37 (F was fifth, before E)? Recommended: yes, and
   f801 (the tutorial's presses) goes ahead on its own, as it touches none of this.
3. **One send-back for every check together,** under the budget, and `contradicts_nothing`'s fixed line retired? Recommended: yes; it
   is your rule from doc 37.
4. **The briefs' move independent of the one reader's switch,** following its groups but not waiting for it? Recommended: yes.
5. **A narrated person made real where the place could have them, sent back where not,** as its own step after the rest? Recommended:
   yes, per your Q26.
6. **Steps 0 to 2 now,** before the one reader's baseline on your card? Recommended: yes. They need no card time.
