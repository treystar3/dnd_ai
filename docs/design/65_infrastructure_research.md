# 65. What infrastructure carries holds across the whole game: research and a recommendation

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner.** The owner asked for a session that reads doc 64, checks it,
researches outside the project, answers the questions of its section 11, and recommends what infrastructure would best carry
the method of holds and freeing holds across the whole game. This file is that. It changes no code and proposes no build.
Nothing was run: no game, no model, no card. Nothing about the project was sent to any outside service; the outside reading
was done with plain web pages and public papers.

**The rewrite is under way.** It is the method of holds and freeing holds, built so far as feature c210 on this branch. This
file takes that as given and asks what the method needs under it.

**How every claim is marked.**
- `[measured]` a count from one of the project's own runs or from the code, with the file.
- `[read: Sn]` read in an outside source. Section 10 lists each source, what it is, where it was read and how: by me word for
  word, by a helper from the source's own text, or by a helper through a tool that hands back a summary of the page.
- `[mine]` my own judgment. Nothing marked `[mine]` has been tested.

**Three cautions.**
1. Eight Sonnet helpers did most of the outside reading. Most of their pages came through a tool that summarises. I opened
   the sources this file leans on most and checked them word for word; section 10 says which. A number marked "helper,
   summary" may be slightly off.
2. Nobody has published a measurement of this project's exact case: a model of about 12B, on a player's own card, turning
   typed lines into changes in an engine's state `[read: S23 to S36, none does]`. So the outside evidence can say what has
   worked for others. It cannot say this will work here. Only a run on the card can.
3. I recommend something in section 6. Read sections 2 to 5 first if you want the facts before my opinion.

---

## 1. The short version

1. **Doc 64 is mostly right.** A helper checked about 90 of its claims against the code and the records: 86 held, 3 were
   wrong and 1 could not be checked `[measured]`. What is wrong or left out is in section 2. The two that matter most: the
   built hold is not kept on its holder (it sits in the acting player's road data), and the engine already has about nine
   separate stores that work like holds.
2. **Holding a fact is the easy half, and it is well proven.** Every engine I read that lets unplanned things last does it
   the same way: one store of effects, each with a holder, a closed list of what it may change, a rule for how it ends and a
   rule for what happens when two meet `[read: S7, S8, S11, S12, S15, S16]`. The fight in this engine already works like this
   `[measured: data/rules/active_effects.yaml]`.
3. **Judging whether a method frees a hold is the hard half, and nobody has a procedure for it.** Tabletop games give that
   judgment to a person `[read: S18 to S22]`. No engine I read tries it. No paper measures a small model doing it. The
   project's own run is the only evidence, and it missed its bar: 8 wrong of 12 on plain offers of help `[measured:
   docs/measure/62_trial/relief-l0.md]`.
4. **Most measured failures are not about holds at all.** They are kind A: the words never reached a rule that existed
   `[measured: doc 64 section 5]`. Holds do not fix kind A. A hold is one more thing the reader has to reach.
5. **One list fixes kind A and gives holds their front door.** Every engine that answers typed words builds, from the state,
   the list of what can be done here, and takes the player's choice from that list `[read: S1, S2, S7, S30, S44]`. Doc 39,
   approved on 2026-11-22, already designs this. None of it is built `[measured: docs/design/42_the_playable_hour.md line
   100]`.
6. **My recommendation** `[mine]`: two pieces built as one mechanism. An **offer list** (per character, per moment: what is
   here and what can be done with it) that every native rule and every hold publishes into. And a **general hold store**
   shaped like the fight's effect table. The model chooses from the offer list and answers narrow questions with a short set
   of answers. It never writes state.
7. **The cheapest honest test** is a bench on the card of under an hour, on cases written by a session that has not seen
   this file. It should test the two unknowns: can the 12B pick the right offer from a list of real size, and can it judge a
   freeing better when given a few named answers than when asked yes or no. Section 7.
8. **I disagree with some things**, including parts of the method. They are in section 8, each with its evidence. Your
   decisions stand until you change them.
9. **Twelve of doc 64's open questions are yours and I have not assumed answers.** Section 9 lists them again, with six new
   ones this research raises.

---

## 2. What I found wrong or left out in doc 64

A plan-reader helper checked about 90 claims (each table row counted once) against the code and the trial's records: 86
confirmed, 3 wrong, 1 could not be checked without running a script `[measured: helper's count; I checked items 1 and 3 to 9
below myself]`. Doc 64's section 13 lists three errors in its own appendices; all three are real `[measured]`.

**Wrong.**

1. **"About 38 change names on 8 kinds of target" (section 4.5).** `data/rules/changes.yaml` has 30 change names. The 8
   kinds are right. 38 is not a count of anything; 30 names plus the 10 states of a part is 40 `[measured]`.
2. **"45 DND_ switches" (section 4.1, and view 5 in section 14).** 45 is the number of lines in `config.py` that mention
   `DND_`. There are 36 different names in `config.py` and 40 across the code `[measured: helper's count]`.
3. **"No general engine concept of a condition on the world" (section 4.4).** True only if "general" means free text in one
   store. The engine already keeps typed, timed or liftable facts in about nine places `[measured]`:
   - the fight's effects: `data/rules/active_effects.yaml` and `engine/effects.py`, a declared table of kinds with a family,
     an expiry and a stacking rule, single writers, and a cap of 64;
   - the states of a part of a place (lit, dark, blocked, barred, flooded and five more), with hours: `data/rules/features.yaml`;
   - a situation's own conditions, with a controller and a `lifted` change: `engine/situation_parts.py`;
   - the world's effect rows with an end time (closed, danger, prices and others): `engine/pulse.py`;
   - a person's mood and concern, with a cause and a clock: `engine/circumstance.py`;
   - afflictions (burning, poisoned, bleeding): `engine/afflictions.py`;
   - battlefield zone tags written in play: `engine/spellcraft.py`, read by `engine/battlefield.py`;
   - `Entity.tags` in `core/models.py`, documented as "a condition and the minute it ends"; the helper found no writer or
     reader for it;
   - a place's marks: text only, the last 12.
   This matters. A reader of doc 64 would think holds are a new idea for this engine. They are the tenth store of their kind.

**Not what the code does.**

4. **"A hold is a fact ... kept on a person or thing."** The built hold's record lives in the acting player's road data:
   `ws.player_of(actor_id).road["aid"]["condition"]`. The person who has the need carries only a line of text in
   `npc.activity` `[measured: engine/road_rescue.py]`. A second character at the same stop does not find the hold on the
   traveler; they reach it only through shared travel. For a goal of multiplayer this is the wrong place.
5. **"Numbered codes ... name nothing lasting" (section 11, question 4).** Each code stands for a lasting `ref`, and the
   docstring of `engine/targets.py` says what is kept of a ruling is keyed by `ref` and `state`, never by code `[measured]`.
   The real gap is different: the reader and the ruling are each given their own list of what the scene holds, built in
   different places, and some things the page names have no `ref` at all (the roadside sword was on the place's ground list).
6. **"Fill its slots from candidate lists" (section 4.2).** Only `kind` is a closed choice. The slots (`destination`,
   `target`, `ware`, `item` and the rest) are free text `[measured: llm/contracts.py ActionIntent]`. The candidates are lines
   in the prompt. And they are cut down before the model sees them, by shared words of four letters or more and by an
   embedding score with a floor of 0.45 `[measured: engine/candidates.py, data/rules/interpret.yaml]`. An option that the cut
   hides cannot be chosen. I come back to this in section 8.

**Left out.**

7. **Doc 39 already designs "one mechanism for what the scene offers".** Approved 2026-11-22: a catalog of kinds with typed
   slots, a grammar built for each line from what is offered here, each step carrying its own words. Doc 42 line 100: "No
   switch exists and nothing of doc 39 is built" `[measured]`. Instead seven option modules were wired by hand, about 2,820
   lines, and the road's is the eighth `[measured: docs/measure/62_trial/options-estimate.md]`. View 1 in doc 64's section 14
   asks for this mechanism as if it were new.
8. **Stage 5 is partly built, in a form the rules forbid.** Doc 64 says registering what the narrator introduces "was never
   built". An after-the-fact form exists: `engine/features.py` adopts parts of a place that the narrator named, by pattern
   and word list, and there is a check for creatures that are not there `[measured]`. That is a word list deciding meaning.
9. **What "built" covers.** One weight (a need), one kind of holder (a traveler at a road stop), one placer (the road's own
   event), one way out (an attempt). No hold has ever been placed by a player's act. The write check is written by hand for
   the road rule alone, 246 lines `[measured: engine/road_aid_writes.py]`. Doc 64's section 2 says most of this; it is worth
   saying in one place.

**Loose, small.** "No rule reads a mark as state": `engine/objects.py` compares a thing's mark with the place's marks to decide
whether the narrator is told of the thing `[measured: helper]`. "Each behind a switch": several readers are gated by a data
rule or enrolment, not a switch. "About 12,600 lines" is all 52 commits; c210 alone is 12,434. `c1-live.md` still says five
runs were refused where the corrected count is four.

**Could not check.** That `guard.sh` passes 43 tests: it would have to be run.

---

## 3. What the outside sources say

Twelve findings. Each says how strong it is.

**F1. No engine matches typed words straight to a change of state.** Words become an action chosen from a set that the world
publishes, and rules then act on shared state.
- Evennia (a MUD engine): when a player types, command sets from the character, the things carried, the room and the things
  in the room are pulled together and merged into the one set of commands open at that moment. A window object can carry
  "open window"; it is on offer only in the room with the window `[read: S7, by me]`.
- TADS 3: every object answers "does this action make sense on me" (verify) before anything runs, and the parser uses those
  answers to choose what the player meant `[read: S2, by me]`.
- Inform 7: an action passes the same ordered rulebooks every time; what the player may refer to is the "scope" worked out
  from the state `[read: S1]`.
- Versu: an action exists for a character only if a running social practice offers it and its conditions hold. The authors
  say this is how they avoid an endless list of choices `[read: S44]`.
- LambdaMOO: the server looks for the typed verb on the player, the room and the objects the line names `[read: S6]`. The
  Sims: every object advertises what it offers, and a character picks from all of them `[read: S17]`.
- Text-game research: TextWorld can hand out the "admissible commands" for the present state; Jericho finds valid actions by
  trying each one and seeing whether the world changed `[read: S30]`.

**F2. Lasting effects live in one declared store.** Each effect has a holder, a closed list of what it may change, a rule for
ending, and a rule for two of a kind.
- Unreal's Gameplay Ability System: an effect is instant, timed or lasts until removed; it grants tags; it changes numbers
  only by add, multiply, divide or override `[read: S11]`.
- Baldur's Gate 3: a status has one of 11 types, fields for what removes it (12 named events, or a condition over state), and
  a stack id with a rule (stack, ignore, overwrite, add) `[read: S12, fan sources]`.
- tbaMUD (a CircleMUD line): one affect changes one number from a list of 25, sets flags from a list of 23, has a duration
  and a cause; at most 32 on a character; all numbers are rebuilt from base whenever an affect comes or goes `[read: S8]`.
- Evennia's buffs: changes are worked out when a number is read and never written, so taking a buff off needs no undo
  `[read: S7]`.
- RimWorld: a health condition has a severity and stages; each stage changes named capacities `[read: S16, fan wiki]`.

**F3. Other rules read an effect by its tags or type, never by its name.** That is what lets a rule written last year react to
an effect invented today. Unreal's abilities list tags they need and tags that block them `[read: S11]`. Caves of Qud's
effects carry type bits (mental, chemical, negative, removable) and a cure asks only for the bits `[read: S15]`. Discworld
MUD finds effects by the start of a dotted class name such as `body.wetness` `[read: S9, thin]`.

**F4. Free-text facts with weight exist only at the tabletop, and there they are small and short-lived.** Fate's aspect is the
closest thing to a hold, and doc 62 names it. Checked by me: an aspect can give or take away permission for what can happen
and can change difficulty; a situation aspect usually goes at the end of its scene or when someone acts to get rid of it; you
can remove one if you can think of a way your character could, and that may need a roll `[read: S18, by me]`. Fate's own
example is a creature "Pinned in a Hydraulic Press", which is the beam case almost exactly. The weight is fixed and small: +2
or a reroll for each paid use `[read: S18, helper]`. Blades in the Dark uses clocks of 4, 6 or 8 segments and three sizes of
effect in place of yes or no `[read: S19]`.

**F5. Nobody has written down how to judge whether a method can work.** D&D: the DM says whether it is possible. Blades: the
factors "are guides", not a formula. Dungeon World: ask how they do it. Fate Condensed has the only procedure, three questions
for the table: what is stopping this, what could go wrong, how is it interesting when it does. If nobody has good answers, it
simply happens `[read: S18 by me; S19 to S22 helper]`. So the judge in "freeing a hold, judged" has no precedent in any engine.
It stands in for a person.

**F6. A model that writes or predicts state is unreliable, at any size tried.**
- GPT-4 predicting the next state of a small text game: at best 59.9% right when something changes; 77.1% when the change
  comes from the player's action, 49.7% when it comes from the world itself `[read: S23, by me]`.
- A model writing a new action as code for a player's unplanned act: about 80% ran, and about 20 points fewer did what a
  person would expect `[read: S24, by me]`.
- A game master model calling state functions: under half of its state updates were right, and calling them too freely made
  the story less consistent `[read: S32, helper, summary]`.
- Open 70B models keeping variables over ten rounds: about 0.28 to 0.30 errors per update `[read: S31]`.

**F7. A model that chooses among what the engine offers, with the engine checking, is the pattern with the best evidence.**
- SayCan (a robot): scoring only the skills that are possible now gave 84% good plans against 67% without that grounding. The
  model was huge `[read: S26]`.
- A 2026 pilot: the model sees the state, the player's free text and a list of ready-made changes, and proposes which to
  apply; the engine checks. Eight players, 70B and hosted models, no accuracy rate given `[read: S25, abstract by me]`.
- Intra, a hobby text adventure with real state: the player's line is rewritten, then a fixed set of questions resolves it,
  and state changes only through tags the author attached to things. Its author dropped tool calling because many smaller
  models are not good at it `[read: S49, by me]`.
- A model that translates a task into a small formal language, which a program then solves, did far better than the model
  planning alone (85 to 95% against 0 to 35% on three tasks). It needed GPT-4 and a hand-written description of the domain
  `[read: S27]`.
- Hobbyists who put a model in front of a parser game describe the same order: the parser first, the model told which nouns
  are present, and no change of state for what the engine does not support `[read: S5, anecdote]`.
- **Gap:** none of these used a model near 12B on a player's own card. The nearest is an 8B model used as a yes or no gate
  against a game's rules, which rose from 28% to 98% right once given the rules and a second look; but the test lines were
  written and scored by GPT-4 `[read: S29]`. The project's own numbers are the only real ones: 2 wrong of 96 on the bench
  and 4 of 96 in the game for a narrow question `[measured]`.

**F8. What small models are bad at, that a design can avoid.**
- Yes or no judging flips with the wording. Asked the same thing as a positive and as a negated statement, models of 7B to
  14B gave answers that did not agree 17% to 26% of the time `[read: S37, by me]`.
- Picking from lettered options is biased toward certain letters or places in the list `[read: S38, abstract by me]`.
- More tools on offer makes them worse. One study got better results by cutting the list; a helper reports an 8B model
  failing with 46 tools and passing with 19 `[read: S39, abstract by me, the counts by helper]`.
- Matching a player's intent to a fixed set of actions by embedding score: 87% right for talk but 63% for physical actions,
  on small hand-written sets `[read: S34, by me]`. The project's reader cuts its candidates partly by the same technique.
- Forcing a format costs accuracy mainly when the verdict has to be written before the reasons `[read: S40, helper]`. The
  relief check already puts the quote first and the verdict second `[measured: llm/contracts.py ReliefCheck]`.

**F9. A wrong act hurts more than no act.** In the one study of Façade's understanding (12 players), the worst breaks came
when the game picked a wrong or opposite meaning; "not understood" hurt least, because players made up a reason `[read: S4]`.
TADS's design notes say a command that is understood but has no effect should still get a reason in the world `[read: S2,
helper]`. The lute read as a healing song on the spiders is this failure `[measured: doc 64 section 5]`.

**F10. More options is not more agency.** Mateas: agency comes when what the world lets you do matches what the story gives
you reason to do; adding more things to do does not help and can hurt `[read: S47]`. This is your "responds and feels alive"
in another author's words. The cost of the rule-language road is high: a 20-minute Versu episode took about two months; Prom
Week needed over 5,000 hand-written rules and its authors report they became hard to keep straight `[read: S44, S45]`.

**F11. Multiplayer.** Unreal splits an effect three ways for the network: the full effect goes to its owner, and only its tags
and its "cues" (what is shown) go to everyone else `[read: S11]`. Evennia builds one message for each receiver from one
template `[read: S7]`. CircleMUD's `act()` does the same and checks who can see whom on only one of its paths, which is a
known kind of leak `[read: S8]`. Versu's authors admit their world model is shared and that misunderstandings "cannot be
implemented fully" `[read: S44]`.

**F12. Several commands in one line.** TADS parses only the first command and queues the rest; each later command has its
nouns worked out when its turn comes, against the world as it then is `[read: S2, helper]`.

**What I looked for and did not find.** A developer's account of a shipped game where a local model of about this size owns
the step from typed text to engine state. Any measurement of that step. Any persistent game with long-lived free-text facts
that carry weight: the long-lived ones are always typed (F2), and the free-text ones always end with the scene (F4). A
primary source on the "chemistry engine" of Breath of the Wild or the surfaces of Divinity: Original Sin; I have only a
press write-up of the first `[read: S13]`.

---

## 4. The candidates

**The basis for every cost below.**
- Owner's card, RTX 4070 Ti Super: reading 1,891 tokens a second, writing 103; 266 calls over 42 turns (about 6 a turn);
  median turn 6.6 s `[measured: data/measured/card_profile.yaml, 2026-11-23]`.
- A narrow question: 0.40 s at the median, 398 prompt tokens of which 258 came from the cache, 26 answer tokens. The calls
  were made in a row and shared a prefix `[measured: relief-l0.md]`.
- RTX 3060: never measured. Two estimates that disagree. The project's, scaled from another card: reading 757, writing 31.7
  `[measured elsewhere and scaled: doc 64 appendix B]`. From community benchmark scores for the two cards on a 7B model:
  about 580 reading and 59 writing `[read: S43, helper; the arithmetic is mine]`. I give a range from both.
- The token counts I assume for calls that do not exist yet are guesses `[mine]`.

| Piece | Tokens I assume | Owner's card | 3060, by estimate |
|---|---|---|---|
| A narrow question | 140 new prompt, 26 answer | 0.40 s `[measured]` | 0.6 to 1.1 s |
| The reader choosing from an offer list of about 60, one step | 1,200 new prompt, 50 answer | about 1.1 s | about 3 s |
| Each further step in the same line | 45 answer | +0.45 s | +0.8 to 1.4 s |
| Placing a hold from a player's act | 150 new prompt, 35 answer | about 0.45 s | 0.9 to 1.3 s |
| The narrator listing new names after its passage | 40 answer | +0.4 s | +0.7 to 1.3 s |

One sum from this table matters for every design `[mine]`: a line of 15 steps is about 675 answer tokens of reading alone,
6.6 s on the owner's card and 11 to 21 s on a 3060. Anything that adds a model call to every step adds 15 calls to that line.
So per-step model calls must be the exception, not the rule.

### A. Holds site by site, as built

- **What it is.** Each place that wants a hold gets its own module: its own option for the reader, its own binding, its own
  write check. This is c210.
- **Where it has worked.** Here, for one need on a road stop: the conditions arm settled 5 of 8 where the native arm settled
  0 `[measured: r1b-live.md]`.
- **How it carries holds.** In whatever the site already stores. The road keeps it in the acting player's road data.
- **Cost a turn.** One narrow call, 0.40 s; and the big ruling when the method is read as unusual. Settled turns in the
  conditions arm took 11.7 s at the median against 8.2 s `[measured: r1c-live.md]`. 3060: about 1 s for the narrow call
  `[mine]`.
- **Multiplayer.** Poor: the hold belongs to whoever arrived, not to its holder.
- **Keeps.** Everything.
- **Against it.** c210 added 12,434 lines of Python for one site, tests and tools included `[measured]`. It is the eighth
  hand-wired option module. This is the pattern
  "no patches" was written against, at the size of a feature.

### B. One general hold store

- **What it is.** One table for every hold in the world, shaped like the fight's effect table: a holder, a kind, a weight
  from a closed list, what it bears on, how it ends, what happens when two meet, where it came from, who knows it. The label
  is free text. Everything a rule reads is typed.
- **Where it has worked.** Unreal's system, Baldur's Gate 3, MUDs since the 1990s, RimWorld `[read: S8, S11, S12, S16]`. And
  this engine's fight since f504 and f507 `[measured]`.
- **How it carries holds.** It is the hold. Doc 62's weight list (modifier, blocks, enables, hides, reveals, trigger, need) is
  the closed list of what a hold may change.
- **Cost a turn.** No model call to hold or to read. One narrow call when a player's act places a hold (about 0.45 s; 0.9 to
  1.3 s on a 3060). None or one to free it. `[mine]`
- **Multiplayer.** Good if each row says whose it is and who knows it. The owner sees the whole hold; others see only what
  can be perceived (F11).
- **Keeps.** Operations, saves, the gateway, the dice, the fight. The nine older stores stay as they are at first. The fight's
  own change of f507, where old names became read-only views of the new table, is the pattern for folding them in later.
- **Against it.** The fight's endings are all fight-bound (fight, rounds, turns, charges) `[measured]`, so the world needs its
  own list of endings; this is "shaped like", not "reuse". Stacking rules tend to grow special cases: tbaMUD decides stacking
  spell by spell inside one switch `[read: S8]`. In multiplayer the removal of an effect is the part Unreal cannot predict
  ahead of the server `[read: S11]`. And a store alone fixes nothing the player can feel: it needs a front door (E) and a
  judge (I).

### C. Properties on things and a few general rules

- **What it is.** Every thing carries materials or properties (wood, wet, sharp). A few rules say what acts on what (fire
  burns wood, water puts out fire). Unplanned combinations just work.
- **Where it has worked.** Breath of the Wild, by its makers' three rules: elements change materials, elements change each
  other, materials never change each other `[read: S13, a press write-up; the talk itself was not read]`. Dwarf Fortress and
  the Divinity games are known for it; I could read no primary source on either.
- **How it carries holds.** A hold is a property on a thing. Good for physical cases (tied, wet, on fire). It has no place for
  a promise, a rubbing of an inscription, or two whistles that mean "come".
- **Cost a turn.** No call at use. One narrow call to tag each new thing, since things here are named by the narrator and not
  authored (about 0.45 s, once per thing) `[mine]`.
- **Multiplayer.** Neutral: properties are world facts, the same for everyone.
- **Keeps.** Everything; it adds tags. `engine/objects.py tags_for` already gives a thing tags, but from the words of its
  name `[measured]`, which is a word list deciding meaning.
- **Against it.** Those games author every object by hand. Of the seven frozen fresh cases with no native home, I count three
  that are mostly physical (the skiff, the cloak, the dough) and four that are not (the knock, the whistles, the rubbing, the
  scales) `[mine, from fresh-cases-freeze.md]`. It is a good second layer on B (a hold's "bears on" can be a property). It is
  not the base.

### D. A store of relations and a rule language

- **What it is.** The whole world is a set of facts. Every rule is a pattern over facts. What can be done now falls straight
  out of which rules match.
- **Where it has worked.** Inform 7 for authored parser games `[read: S1]`. Versu shipped a few episodes and ended for company
  reasons, not design ones `[read: S44]`. Ceptre is a research language with no shipped game that I found `[read: S46]`.
- **How it carries holds.** A hold is one more fact, and any rule can match it. This is the cleanest answer on paper.
- **Cost a turn.** No model calls. The cost is elsewhere: every native rule in 60,700 lines of engine `[measured]` rewritten
  as rules over facts.
- **Multiplayer.** Versu's authors say their facts are shared by all and beliefs are limited `[read: S44]`.
- **Keeps.** The stores and the gateway at most.
- **Against it.** A whole-engine rewrite, with the highest authoring cost of anything I read (F10), to fix a failure that
  sits between the typed line and the rule. Two of its ideas are worth taking without the rest. Versu's single-valued slot: a
  new value in a slot replaces the old one, so "where is the skiff tied" can never have two answers. And offers as the union
  of what each running thing publishes.

### E. One offer list

- **What it is.** For each character, at each moment, the engine builds one list of what is here and what can be done with
  it. Every native rule publishes its offers into it. So does every hold. The reader's grammar is built from the list, so it
  can only choose handles that exist. The ruling, the write check and the narrator's brief are given the same list. This is
  doc 39 with one thing added: holds publish too.
- **Where it has worked.** F1 and F7. In this project, the reader was the best fulfiller in Codex's comparisons and failed
  "when the engine does not offer the option, not when the language is odd" `[measured: doc 64 section 7]`.
- **How it carries holds.** It is how a hold is reached. A hold on the traveler puts "free the traveler from the beam" on the
  list of everyone who can perceive it, with the hold's id as the handle.
- **Cost a turn.** It replaces the present reader's call; it does not add one. About 1.1 s on the owner's card for one step
  and about 3 s on a 3060 `[mine]`. If the list is kept in a steady order, most of it is the same from turn to turn in one
  place and comes from the cache, as 258 of the relief check's 398 tokens did `[measured]`; llama.cpp reuses a shared
  beginning of the prompt `[read: S41, helper]`. It may also retire the audit's three calls where the choice is already bound
  by the grammar; that needs your agreement and a measure `[mine]`.
- **Multiplayer.** Good by construction: the list is built for a viewer, which is doc 45's rule.
- **Keeps.** `engine/targets.py` already builds, per actor, a list of people, parts, things, roads and situations, each with a
  code, a kind, a lasting ref, a state and tags `[measured]`. That is most of an offer-list entry. Keeps `engine/actions.py`,
  operations, the grammar-from-schema path. It replaces the lists built inline in `interpret`, the four modules that swap the
  reader's schema, the hand-wired option modules, and over time the 13 intercepts and the 15 to 20 side readers.
- **Against it.** The list may be too long for a 12B to choose from well (F8). The project cuts it today by word overlap and
  embedding score, and that cut is itself a source of kind A. How long a list the model can handle is not known and is the
  first thing to measure. It does not stop the model picking the wrong offer. Versu's authors never solved hiding the offers
  that do not matter right now `[read: S44]`, and the makers of Fallen London had to add ranking once the list of what was
  open grew long `[read: S48, summary]`.

### F. The model proposes structured effects, the engine checks them

- **What it is.** One wide call reads the act and writes the changes. This is `act_ruling` today, with up to 8 changes from 30
  names.
- **Where it has worked.** Nowhere well, in what I read (F6).
- **How it carries holds.** The ruling proposes "place this hold" or "remove that one".
- **Cost a turn.** One wide call. Not measured apart; the only number is the 3.5 s between the arms in R1c `[measured]`.
- **Multiplayer.** Neutral.
- **Keeps.** `engine/act.py` and `changes.yaml`.
- **Against it.** Here: it gave the same check for eight different methods, and it counted a pack under the head as freeing a
  pinned man and paid 163 coins `[measured: r1c-live.md, r1d-probe.md]`. Outside: F6. This is the design every measurement
  speaks against.

### G. Prose as the state

The page and a summary are the memory. AI Dungeon and Talemate work this way `[read: S50, weak]`. Generative Agents keeps an
object's state as a line of free text with no check on it `[read: S35]`. Counts and items drift `[read: S36]`; a model with
no state invents state `[read: S28]`. It breaks the first rule of this game:
the engine decides every number and state change. Not a candidate. I list it because a hold whose text is read only by the
narrator is this design under another name (section 8, point 5).

### H. An event log as the source of truth

Every change is an event; state is what you get by replaying them. I read no game source on this; it is common practice in
other software `[mine]`. It makes "who saw what" cheap, since each event can list its witnesses. But it answers neither
question on the table: what a hold is, or how words reach a rule. And it means rewriting the stores, which nothing measured
implicates `[measured: doc 64 section 5.2, the saves reopened byte for byte]`. One part is worth taking: every hold names the
operation that placed it. The built hold already does `[measured]`.

### I. A graded judge in place of yes or no

- **What it is.** A change to how freeing is judged, to sit on B and E. The hold says, when it is placed, a few ways out from
  a closed list of kinds of check. The narrow question to the model is then "which of these does the line use", with "another
  way that could work", "this does not act on it" and "this only says it happened" as further answers. The engine turns the
  answer into a check and a size of effect. The die decides.
- **Where it has worked.** At the table: Blades sets a position and one of three effect sizes; D&D's grapple names four ways
  it ends `[read: S19, S21]`. In engines: Baldur's Gate 3 statuses name what removes them, and Achaea lists 63 afflictions
  each with its named cure `[read: S10, S12]`. With a model: nowhere measured.
- **Cost a turn.** The same one narrow call as today, about 0.40 s; about 1 s on a 3060 `[mine]`.
- **Why I think it is worth a measure** `[mine]`. A wrong yes or no flips the whole outcome. A wrong step on a ladder costs
  one step. Small models flip yes and no with the wording (F8). And the hold's own ways out give the model something to
  compare the line with, where today it imagines a rescue and says yes (the pillow) or holds to a rule and says no (the plain
  offer of help).
- **Against it.** It is still a judgment, and F5 says nobody has a procedure for it. It may do no better. And whether a plain
  offer of help gets a roll at all is your open question 5, not something a shape can settle.

### The candidates side by side

| | Carries holds | New model calls a turn | Multiplayer | Keeps of the engine | Evidence |
|---|---|---|---|---|---|
| A site by site | one site at a time | 1 narrow, sometimes 1 wide | poor | all | measured here, one site |
| B hold store | yes, any holder | 0, or 1 narrow to place | good | nearly all | strong outside, and the fight here |
| C properties | physical holds only | 1 narrow per new thing | neutral | all | famous, thin in what I could read |
| D rule language | yes, cleanly | 0 | shared facts only | little | high cost, small teams |
| E offer list | reaches them | 0 (replaces the reader) | good | most | strong outside; unmeasured at 12B |
| F model proposes | proposes them | 1 wide | neutral | all | against, here and outside |
| G prose as state | as text | 0 | poor | breaks the first rule | against |
| H event log | no | 0 | good for witnesses | replaces the stores | none read |
| I graded judge | judges freeing | 0 (same call as now) | neutral | all | tabletop only |

---

## 5. Answers to the questions of section 11

Everything in this section that is not a quoted fact is `[mine]`. Where an answer depends on a question that is yours, I say
which and do not assume the answer.

### 0. What do holds need in order to be general?

- **Where a hold is stored.** In one store in the world's state, each row keyed by its holder's lasting ref, the same ref
  `engine/targets.py` gives every person, thing, part, road and situation today. Not inside the acting player's data.
- **On what kinds of holder.** Anything that has a ref: a person, a thing, a part of a place, a place, a road stop, a fighter.
  A player's character as a holder waits on your question 11.
- **What a row holds.** Its holder. A short free label. A weight from the closed list. What it bears on, as tags that offers
  and rules can read. Up to three ways out, from a closed list of kinds of check. How it ends, from a closed list (when the
  scene ends, at a game minute, when freed, at a named event). A slot key, so that a new hold in the same slot on the same
  holder replaces the old one. The operation and actor that placed it. Who knows it.
- **Who may place one.** Four sources. The engine's own generators, as the road event does today. A native rule's outcome. A
  player's act, through one narrow call that only chooses the weight, the bearing and the ending from closed lists and copies
  the label from the outcome. Never the narrator. The evidence is always the committed operation.
- **What may free one, and who judges.** The hold's own offer on the list, taken by a character. A native rule whose event
  matches the hold's ending. Time. The end of the scene. The engine alone judges when the way is one of the hold's declared
  ways or a native rule. The model answers one narrow question only when the line's method is something else. The die
  decides success either way.
- **How native rules read a hold.** By its weight and its bearing tags, never by its label (F3). A hold that blocks a passage
  makes the move offer show as blocked, with the hold's label as the reason. A hold that no rule and no offer reads is not a
  hold; it is a mark and should be stored as one.
- **How a fight reads a hold.** A hold on a fighter becomes a fight effect of the matching family for the length of the
  fight. This is untested, and the fight's endings would need a "while the hold lasts" entry.
- **How the reader's options read a hold.** Each hold publishes its offers into the list with its id as the handle.
- **How the narrator's brief reads a hold.** Holds the viewer can perceive are listed under their holder with their labels.
  After an attempt the brief says exactly what changed and what did not; the narrator was truthful on 21 of 30 pages when
  given the full scene and the exact outcome `[measured: doc 64 section 7]`.
- **How a hold is capped and ended.** A cap for each holder and each place, as the fight caps at 64 and tbaMUD at 32
  `[measured; read: S8]`. A default ending when the scene ends unless its kind says otherwise, as Fate does (F4). A sweep when
  a place is left. Whether "until freed" may outlast the scene by default is a new question for you (section 9, N2).
- **How a hold is known per character.** Each row lists who knows it and how it can be perceived. The offer list is built for
  one viewer, so a hold a character does not know is not on that character's list.

### 1. The smallest set of mechanisms for kind A and kind B together

Three things, and yes, there is one representation.
1. **The offer list**: what is here and what can be done, for one character, now. The reader chooses from it. The rule acts
   on refs from it. The narrator is told from it.
2. **The hold store**: where an effect lands when no native rule owns it.
3. **The turn's record of what was committed**, which the engine already keeps, joined to the list to make the brief.

Kind A is "the offer was not on the list, or could not be bound". With one list and a grammar built from it, a thing that can
be named can be chosen: the sword and Parth are fixed by construction. Kind B is "nothing to land on": the store.

What this does **not** fix: the model choosing the wrong offer from a right list. The lute on the spiders needs each offer to
say what it does and whom it may be aimed at, so that a healing song is not on offer against an enemy at all. That also
answers doc 64's question 17 (a rule that fits the roles but not the aim): the offer carries its aim, and the check that the
chosen offer fits is made by the engine before anything is charged.

### 2. Representation of world facts

Besides the four that doc 62 weighed, the others are candidates C, D and H above, and "components on entities", which Caves
of Qud uses `[read: S15]`. Components are a way of writing code, not a different answer; B can be built that way or not. My
answer is B: typed in everything a rule reads, free only in the label, with tags for reading taken from C.

I would stop calling a hold a "free-form fact". Its label is free. Its weight, bearing, ways out and ending are a typed
effect. Doc 62 set "typed effects per family" aside as a different option; a hold with a weight list is that option with one
family table. That is not a criticism. It is what every engine does (F2), and it is why the fight's table is the model.

### 3. Where the model sits

| Seat | Evidence at about 12B | Fits 60 s on a 3060 |
|---|---|---|
| Choosing among offers | Here: the best reader in every comparison, failing when not offered `[measured]`. Outside: none at this size | Yes: about 3 s a line, more for many steps `[mine]` |
| Proposing structured changes | Here: against (R1c, R1d) `[measured]`. Outside: against at every size (F6) | Yes in time, no in trust |
| Many narrow questions | Here: 2 to 4 wrong of 96 where labellers agreed, 8 of 12 on plain help; 0.40 s `[measured]`. Outside: wording flips yes and no (F8) | Yes if few: about 1 s each. Not one for every step |
| A bounded tool loop | Here: none. Outside: smaller models are poor at tool use `[read: S39, S49]` | On a 3060 each turn of the loop is a call of about 3 s; a loop of 5 is 15 s `[mine]` |

So: one choosing call, at most two narrow questions on turns that place or free a hold, and the passage. I would not build
the tool loop that the one-reader decision names as a later prototype until a bench shows the 12B can use it.

### 4. Binding

The stable handle is the engine's ref. The short codes in one call are only a way to write a ref in few tokens, and they
already map back to refs. The gap is things that have no ref: loot on a place's ground list, and anything the narrator named
a moment ago. So the rule is: **nothing reaches the page without a ref.** Ground items get refs in the list. What the narrator
adds gets a ref through question 5's answer. Word spans stay as the record of which words a step stands for (doc 63, R2).
They should never again be the binding: in the two arms of one live hour a binder refused a reading 17 and 19 times because
the copied words did not match `[measured: doc 64 section 7]`.

### 5. The narrator's inventions

Yes, I think it is the missing half, in this form. The narrator is given the names it may use (from the offer list) and what
did not happen. If it adds scenery, it lists the new names after its prose. The engine gives each a ref as scenery with no
weight, or refuses and asks again. The narrator can never create anything with weight.

- Evidence for: invented watchmen appeared on 15 of 26 pages in one arm `[measured: r1b-live.md]`; a model given no state
  invents it `[read: S28]`; Intra lets state change only through tags the author wrote `[read: S49, by me]`.
- It would replace the pattern-and-word-list adoption in `engine/features.py`.
- Cost: about 40 more answer tokens, 0.4 s on the owner's card, 0.7 to 1.3 s on a 3060.
- The weak point: the model may name a thing and not list it. The only check for that which obeys "no word list deciding
  meaning" is a blind count on real pages. It should be measured before it is trusted.

### 6. A line of several steps

Read once (your decision stands), and bind late.
- One reading splits the line into steps, each with its own words, and binds the first step fully.
- Later steps are bound to handles from the same list. For that to work the list must also hold what is in sight but out of
  reach (the log across the clearing), marked as not yet reachable.
- Before each step runs, the engine checks that its handle still stands and that its offer is now open. If the earlier step
  failed and this one needed it, it is held back (doc 63, R5). If the world changed under it, one narrow call binds it again.
- TADS does it this way: only the first command is parsed and each later one is resolved when its turn comes (F12).
- Why not read each step afresh: 15 steps would be 14 more reading calls, 40 seconds or more on a 3060.

Your questions 8, 9 and 10 (one action a round in a fight, whether a later step that does not need the failed one is tried,
the GOALS.md row) are not answered here.

### 7. Multiplayer from the start

Three fields on every hold and one rule make "whose is this, who knows it, who sees it" cheap: the holder, who placed it, who
knows it; and the list is always built for one viewer. Split what is sent as Unreal does (F11): the engine keeps the whole
hold; a character who does not know it gets only what can be perceived. Judge on the acting player's card, commit on the
host, and record the model's answer in the operation, so that two cards never have to agree. The built hold fails the first
test: it is in the arriving player's data (section 2, point 4). Whether one player may place a hold on another's character is
your question 11.

### 8. Migration

Neither of the two ways as stated. Not family by family in place, and not a new engine. A **new core beside the old, of two
modules (the offer list and the hold store), with sites moved onto it one at a time.**
- Each site that moves publishes its offers into the list and stops building its own. The road stop first, since its hold is
  built. Then the ground list (the sword). Then destinations (Parth). Then the fight's moves (the lute, the disarm).
- Each move retires one hand-wired reader, intercept or option module, and is one kind A fix that the frozen cases can show.
- The stub, the replay recordings, the ratchet tests and the operations carry over untouched, because the turn, the stores
  and the gateway are not replaced. Any edit under `data/` moves the golden hash, as always.
- What will fight this: `scenes/world.py` is 7,052 lines with 34 base classes, and `interpret` builds its lists inline
  `[measured]`. Doc 64's view 8 says the same.
- Which tree it is built on is your question 2. I gathered no evidence on it.

### 9. Measurement

Section 7.

### 10. Cost

The tables in section 4. In one line: the recommended design changes the reader's call rather than adding one, adds at most
two narrow calls on a turn that places or frees a hold (under 1 s together on the owner's card, about 2 s on a 3060), and
adds about half a second to the passage for the list of new names. Every figure for a 3060 is an estimate from two sources
that disagree by almost two times on writing speed.

### Doc 64's design questions 13 to 18

13 (how an unforeseen effect is stored so later rules read it): question 0. 14 (who judges, with how many calls): the engine
where it can, one narrow call where it cannot; candidate I. 15 (every real option without too long a prompt): not known; the
first thing to measure. 16 (the page kept to what was committed): question 5. 17 (the roles fit but not the aim): question 1.
18 (what is kept): everything but the path from the typed line to the effect and its telling; question 8.

---

## 6. My recommendation, and what would change my mind

All of this section is `[mine]`.

**Build E and B as one mechanism, shape the judge as I, and let the narrator add only named scenery.**

In order:
1. **The offer list first.** It fixes the failures that were actually measured, and without it a hold cannot be reached. The
   road's hold is its first publisher that is not a native rule, so the method of holds is in it from the first day.
2. **The general hold store second**: any holder, the closed weight list, ways out, endings, a slot key, who knows it. The
   road's hold moves into it and off the player's data.
3. **The judge's shape**, chosen by measurement between yes or no and a few named answers, after you answer questions 5 and 6.
4. **The narrator's list of new names**, after a blind count shows the 12B lists what it names.

What I would not build: a rule language for the whole world (D); anything where the model writes state (F); more holds wired
site by site (A).

**How this differs from "build more kinds of hold next".** It puts the front door before the second kind of hold. The reason
is the evidence: most measured failures are kind A, and the trial's own first live run scored 0 of 4 in both arms, with four
of its eight runs refused by the binder over the copied words before any hold was tested `[measured: c1-live.md,
c210-fixes.md]`.

**What would change my mind.**
- **The 12B cannot choose from a list of real size.** If it falls well below its present rate once the list passes some
  length, or leans hard on position, then one choosing call is wrong. I would then choose in two steps (a family, then within
  it) or keep the 41 kinds as the first step.
- **Kind B turns out to be common in real play.** Every "player" so far was an AI, and the kind B cases are few `[measured:
  doc 64 section 5.2]`. If a human hour on a fixed front door meets kind B often, more kinds of hold should come sooner.
- **The few-answers judge is no better than yes or no on plain help.** Then no shape of question saves the judge, and the
  honest choices are to let every sincere attempt roll or to rethink freeing. That is your question 5.
- **A measured 3060 writes slower than about 30 tokens a second.** Then the list of new names and long multi-step answers
  need cutting.
- **The fight's effect table does not stretch to the world.** If world endings and slot keys turn it into two systems that
  only look alike, B is a new store and should be costed as one.
- **A source I could not read says otherwise.** The talks on Breath of the Wild and the Divinity games might show that
  properties (C) do more than I credit.

---

## 7. The cheapest honest way to measure it before building wide

All `[mine]`. This describes a measurement for you to weigh. It is not a proposal to build; the harness it needs is small and
is tools only, but it is still a build, and I will propose it only after you have read this.

**What is unknown, in order of how much rests on it.**
1. Can the 12B pick the right offer from a list of real size?
2. Does a judge with a few named answers do better than yes or no, above all on plain help?
3. Does the narrator list what it names?

**Step 0, no card.** A session that has not seen this file or doc 62 writes, for each case, the offer list the engine would
have built from the saved state, and the right choice. The cases: the kind A cases of doc 64's section 5 (the sword, Parth,
the lute, the thimble, the hire, the name), the twelve frozen fresh cases, and the 139 bench lines. A second blind session
labels them. Lines where the two disagree are kept apart, as in L0. The seven fresh cases with no native home could not be
tried by either arm of the trial, because only the road stop was built `[measured: fresh-cases-freeze.md]`; with a list and a
store they all can, which makes them a fair set at last.

**Step 1, the reader, about half an hour on the card.** The same lines, the reader's call with a grammar built from the list,
at three list lengths (about 20, 60 and 120), each in two orders, on at least three seeds. The count is the share that choose
the right handle. 139 lines took 58 seconds in L0 `[measured]`; about 150 lines by 3 lengths by 2 orders is 900 calls, and at
1 to 2 seconds each that is 15 to 30 minutes. Bars written and committed before the run.

**Step 2, the judge, a few minutes.** The 139 lines and the 12 plain-help lines, plus holds of other kinds written blind,
through three shapes: yes or no as built; a few named answers; and yes or no asked both ways round, to see whether the 17 to
26% flip of F8 shows on this model. This step waits on your question 6.

**Step 3, only if steps 1 and 2 clear their bars.** A thin live slice: the list for one kind of place with two publishers (the
road's hold and the ground's items), played for twenty to thirty lines by a blind tester, each claim checked against the
records.

**What this cannot show.** A bench is not the game: the relief check was 2 wrong of 96 on the bench and 4 of 96 in the game,
and the bench missed the plain-help failure because its prompt was shorter `[measured]`. One seed proved misleading before
(the script that held only at seed 719). Every player in every run so far was an AI. The first hour with a person in it is
the measure nobody has.

---

## 8. Where I disagree

You asked for disagreement unasked. Each has its evidence. Your decisions stand until you change them, and nothing here is
built against them.

**With the method.**

1. **The method names the cheap half.** Holding is solved everywhere (F2). Judging a freeing is solved nowhere (F5), and it is
   where the trial failed (L0: 8 wrong of 12 on plain help; R1d: the pillow). If the rewrite is measured by how many kinds of
   hold it has, it will look healthy while its weak step stays weak. I would measure it by the judge and the front door.
2. **Holds do not fix what was measured.** Most live failures are kind A `[measured]`. Doc 62 says so itself and warns that a
   trial which does not fix kind A in both arms credits holds with the reader's gains. A hold adds an offer the reader must
   reach; it removes none of the reasons the reader fails to reach things.
3. **How often a real player needs a hold is unknown.** Three kind B cases on doc 62's list, two from a made-up probe, one
   that probably has a native home `[measured]`. Seven of twelve blind cases had no native home, but they were written to
   look for the gap, so they show the gap exists, not how often play falls into it.
4. **Long-lived free-text facts have no precedent that I could find.** Fate's situation aspects go with the scene (F4). The
   long-lived effects in every engine are typed (F2). A hold that lasts "until removed" in a persistent world is new ground.
   The risk is a world that fills with old holds nobody remembers. I would end a hold with its scene unless its kind says
   otherwise.
5. **A cheap general store invites holds that nothing reads.** A place's marks are that today: text, the last 12, read by no
   rule `[measured]`. A hold read only by the narrator is prose as state with more ceremony. The guard is the rule in
   question 0: no reader, no hold. Doc 62's division rule ("if the trial keeps finding facts that should have a native owner,
   that is a finding for the rebuild") needs the same teeth: T02, T05 and T11 are the "partly" cases where a hold would
   paper over a native rule that should grow `[measured: fresh-cases-freeze.md]`.

**With decisions.**

6. **One reader (2026-11-22), as it is worded.** "The line is read once by the model, for everything the engine needs." The
   relief check reads the line a second time for one question, and it is the best-measured part of c210. The wide ruling,
   asked for everything at once, is the worst. The evidence says: one reading for what the player means, and a separate
   narrow question when a hold is placed or freed. The decision has already been bent this way in the build. I would rather
   it were changed in words than bent in code. This is new question N1.
7. **"No regex or word list deciding meaning" is not true of the code the reader depends on.** `engine/candidates.py` decides
   which options the model sees by shared words and an embedding score, with lists of generic, function and landform words in
   `data/rules/interpret.yaml`. `engine/objects.py` tags a thing from the words of its name. `engine/features.py` adopts the
   narrator's parts by pattern. Doc 39 counted 291 places in 51 files that search the typed line by pattern `[measured]`. The
   cut by embedding is the one I would challenge first: outside, the same technique matched physical actions 63% of the time
   (F8), and "the option was not on the list" is the project's most measured failure. This is new question N3.
8. **The default check and "responds and feels alive".** With the default check on, a line the reader calls a plain method
   goes straight to a roll that never reads the words. In the probe the reader called blowing on the beam and tickling it
   plain `[measured: r1d-probe.md]`. Your decision on authentic play says not to guard against gaming, and I do not. But an
   honest player who tries something silly and sees it work at seven in ten is not seeing a world that responds. The few-
   answers judge has an answer for this ("this does not act on it"); the default check has none.
9. **Fifteen actions in a line against 60 seconds.** By the arithmetic of section 4 the reading of such a line alone is 11 to
   21 s on a 3060 before any step is resolved or told. This does not argue against the goal. It argues that no per-step
   model call can be allowed into the design by default, and it is one more reason to have the 3060 measured once (N6).

**With doc 64's own views (its section 14).**

10. View 1 (the front door matters more than the store): I agree, and doc 39 already says how. View 2 (narrow questions, not
    wide): I agree, with a caution: narrow yes or no questions are fragile at this size (F8); narrow questions with a few
    named answers may be better and are unmeasured. View 3 (a small free-form fact with bounded weight is the cheapest home
    for kind B): half. The home should be typed in everything but its label (question 2). View 4 (do not rewrite the whole
    engine): I agree; the one design that rewrites it (D) has the worst cost in the record (F10), and nothing measured
    implicates the stores. This is your question 1. View 5 counts 45 switches; the count is 36 to 40. View 7 (Stage 5): I
    agree, in the form of question 5.

---

## 9. Questions that are yours

**From doc 64's section 10, not answered and not assumed.** The numbers are doc 64's.

1. How far the method of holds reaches: the whole engine, or the path from the typed line to the effect and its telling.
2. Whether main-line work pauses, and which tree the rewrite continues on.
3. Who designs what comes next, and whether Codex has a part.
4. How a design is believed before it is built wide: what is measured, on what cases, written by whom.
5. Do offers and promises in the player's own words count as plain help that gets a roll? Is a rescue declared in the first
   person the same?
6. May a small measure of two shapes of the relief check be planned?
7. What the rewrite's next step is.
8. In a fight, does one action a round stay, and what happens to further actions typed in the same line?
9. Is a later step that does not need the failed one still attempted?
10. A GOALS.md row for lines of several actions.
11. May one player put a hold on another player's character in the real game?
12. Do perceptible holds show on screen?

My leanings on 1, 4, 6 and 7 are in sections 6 and 7. They are leanings.

**New, raised by this research.**

- **N1.** May a narrow question be asked about a line after the reader has read it, when a hold is placed or freed? The relief
  check does this today. The one-reader decision as worded says no.
- **N2.** Should a hold end with its scene unless its kind says otherwise?
- **N3.** May the cut of the reader's candidates by shared words and embedding score be retired, so that offers are chosen by
  what is in reach and not by what resembles the line? It costs a longer list, and step 1 of section 7 would say whether the
  model can carry it.
- **N4.** Is "the offer list before the second kind of hold" an order you accept?
- **N5.** May "a hold that no rule and no offer reads is stored as a mark, not a hold" be a rule of the method?
- **N6.** Should a 3060 be measured once, so that the minimum card's costs stop being estimates that disagree by two times?
  That would need a card or a rented one, and so a window you give.

---

## 10. Sources

How read: **me** = I opened it and read the passages named, word for word. **helper, text** = a helper read the source's own
text (a paper turned to plain text). **helper, summary** = a helper read it through a tool that returns a summary of the
page; figures may be slightly off. Where both, the part I read is named.

| Id | What it is | Where it was read | How |
|---|---|---|---|
| S1 | Inform 7's manual "Writing with Inform" (actions, scope, relations) and the index of its Standard Rules | ganelson.github.io/inform-website/book; zedlopez.github.io/i7doc | helper, summary |
| S2 | TADS 3 Technical Manual: "Verify, Check, and When to Use Which"; also action results, the command cycle, scope, design notes | tads.org/t3doc/doc/techman | me for verify and check; helper, summary for the rest |
| S3 | Mateas and Stern, "Natural Language Understanding in Façade", 2004 | a university copy of the paper | helper, text |
| S4 | Mehta, Dow, Mateas, MacIntyre, "Evaluating a Conversation-Centered Interactive Drama", AAMAS 2007 | ifaamas.org proceedings | helper, text, in part |
| S5 | Forum posts on a language model in front of a parser (LampGPT, 2024; a 2026 thread) | intfiction.org | helper, summary; anecdote |
| S6 | LambdaMOO Programmer's Manual | hayseed.net mirror | helper, summary, first half only |
| S7 | Evennia's documentation: command sets; also locks, tags, scripts, the buffs contribution and its source, per-receiver messages | evennia.com/docs/latest; github.com/evennia | me for command sets; helper, summary for the rest |
| S8 | tbaMUD source: structs.h, handler.c, magic.c, comm.c | github.com/tbamud/tbamud | helper, summary |
| S9 | Discworld MUD's generated code documentation for effects | discworld.starturtle.net | helper, summary; thin |
| S10 | Achaea's help file on afflictions and cures | achaea.com | helper, summary |
| S11 | Unreal Gameplay Ability System: a community guide, and Epic's page on gameplay effects | github.com/tranek/GASDocumentation; dev.epicgames.com | helper, summary |
| S12 | Baldur's Gate 3 status data: a community schema and the fan wiki | github.com/nellsrelo/bg3-schema; bg3.wiki | helper, summary; fan sources |
| S13 | A press write-up of the 2017 talk on Breath of the Wild's design | gamesbeat.com | helper, summary; the talk was not read |
| S14 | Fan accounts of the Dark Engine's stimulus and response system | fan sites and remakes | helper, summary; weak, not used for any claim |
| S15 | Caves of Qud's modding wiki: events, effects, parts | wiki.cavesofqud.com | helper, summary |
| S16 | RimWorld wiki, "Hediff" | rimworldwiki.com | helper, summary; fan wiki |
| S17 | Forbus and Wright, "Some notes on programming objects in The Sims", 2001 | qrg.northwestern.edu | helper, text, sections 1 and 2 |
| S18 | Fate Condensed rules: "Aspects and Fate Points", "Taking Action, Rolling the Dice"; and Fate Core pages | fate-srd.com | me for the two Condensed pages; helper, summary for Core |
| S19 | Blades in the Dark rules: action roll, effect, position, progress clocks | bladesinthedark.com | helper, summary |
| S20 | Dungeon World rules: moves, playing the game | dungeonworldsrd.com | helper, summary |
| S21 | D&D free rules 2024 (conditions, difficulty table, improvising) | dndbeyond.com | helper, summary |
| S22 | Ironsworn and Starforged move texts | community reference sites | helper, summary |
| S23 | Wang and others, "Can Language Models Serve as Text-Based World Simulators?", ACL 2024 | arxiv.org/abs/2406.06485 | me, results and table 2 |
| S24 | Zhou and others, "Story2Game", 2025 | arxiv.org/abs/2505.03547 | me, abstract and results paragraph |
| S25 | Góngora and others, "World-State Transformations for Neuro-symbolic Interactive Storytelling", 2026 | arxiv.org/abs/2605.24719 | me, abstract; helper, text, in part |
| S26 | Ahn and others, "Do As I Can, Not As I Say" (SayCan), 2022 | arxiv.org/abs/2204.01691 | helper, text |
| S27 | Liu and others, "LLM+P", 2023 | arxiv.org/abs/2304.11477 | helper, text |
| S28 | Zhu and others, "FIREBALL", ACL 2023; and "CALYPSO", 2023 | arxiv.org/abs/2305.01528, 2308.07540 | helper, summary |
| S29 | Buongiorno and others, "PANGeA", 2024 | arxiv.org/abs/2404.19721 | helper, text; the figures' numbers not read |
| S30 | Côté and others, "TextWorld", 2018; Hausknecht and others, "Interactive Fiction Games: A Colossal Adventure" (Jericho), 2020 | arxiv.org/abs/1806.11532, 1909.05398 | helper, text, the passages on state and valid actions |
| S31 | Yu and others, "RPGBench", 2025 | arxiv.org/abs/2502.00595 | helper, text |
| S32 | Song, Zhu, Callison-Burch, a game master model that calls functions, 2024 | arxiv.org/abs/2409.06949 | helper, summary |
| S33 | Chen and others, "Assessing Rule Adherence of LLM Adjudicators in Call of Cthulhu TRPG", 2026 | arxiv.org/abs/2607.02802 | me, abstract; not used for any figure |
| S34 | Guo and others, "Bounded Autonomy: Controlling LLM Characters in Live Multiplayer Games", 2026 | arxiv.org/abs/2604.04703 | me, the grounding evaluation |
| S35 | Park and others, "Generative Agents", 2023 | arxiv.org/abs/2304.03442 | helper, text, the sections on state and failures |
| S36 | Jørgensen and others, "ChatRPG", 2025 | arxiv.org/abs/2502.19519 | helper, summary |
| S37 | "When Wording Steers the Evaluation: Framing Bias in LLM judges", 2026 | arxiv.org/abs/2601.13537 | me, table 1 |
| S38 | Zheng and others, "Large Language Models Are Not Robust Multiple Choice Selectors", ICLR 2024 | arxiv.org/abs/2309.03882 | me, abstract; helper, summary for the rest |
| S39 | Paramanayakam and others, "Less is More: Optimizing Function Calling for LLM Execution on Edge Devices", 2024 | arxiv.org/abs/2411.15399 | me, abstract; helper, summary for the counts |
| S40 | Tam and others, "Let Me Speak Freely?", 2024; and a vendor's reply, "Say What You Mean" | arxiv.org/abs/2408.02442; blog.dottxt.ai | helper, summary |
| S41 | llama.cpp's server and grammar documentation | github.com/ggml-org/llama.cpp | helper, summary |
| S42 | Gemma 4 model card | gemma.ai | helper, summary, in part; not used for any claim here |
| S43 | llama.cpp discussion 15013: benchmark scores sent in by users, by card | github.com/ggml-org/llama.cpp/discussions/15013 | helper, summary; community numbers |
| S44 | Evans and Short, "Versu: A Simulationist Storytelling System", 2014 | a university copy of the paper | helper, text, in full |
| S45 | McCoy and others, "Social Story Worlds With Comme il Faut", 2014 | a university copy of the paper | helper, text, in part |
| S46 | Martens, "Ceptre: A Language for Modeling Generative Interactive Systems", 2015 | the author's copy | helper, text, in full |
| S47 | Mateas, "A Preliminary Poetics for Interactive Drama and Games", 2001 | a university copy of the paper | helper, text, sections 4.3 and 4.4 |
| S48 | Writing on storylets by Kreminski and Wardrip-Fruin (2018), Emily Short and Failbetter Games | the authors' sites | helper; the paper as text, the blog posts as summaries; not used for any figure |
| S49 | Ian Bicking, "Intra: design notes on an LLM-driven text adventure", 2025; and his 2024 notes on roleplay by a model | ianbicking.org | me for the Intra post's sections on tools, action resolution and tags; helper, summary for the 2024 post |
| S50 | Accounts of AI Dungeon, Talemate and other shipped games built on a model | developer pages and press | helper, summaries and search results; weak |

Doc 64's list of prior art named NetHack and AresMUSH; neither was read. It named Prom Week (S45), Versu (S44), Discworld
(S9), CircleMUD (S8, through tbaMUD), Achaea (S10), Fate (S18), Inform and TADS (S1, S2), LambdaMOO and Evennia (S6, S7),
Breath of the Wild (S13), Caves of Qud (S15), Ceptre (S46), FIREBALL, TextWorld, Jericho and generative agents (S28, S30,
S35). For Divinity: Original Sin and Dwarf Fortress no usable source was found. Answer set programming was read only in part
of one dissertation and gave no case of a shipped game using it for its rules; I make no claim from it.

---

## 11. What I did not check

- **Nothing was run.** Every cost for a call that does not exist yet is arithmetic from measured speeds and guessed token
  counts.
- **A 3060.** Never measured by anyone in this project.
- **Most helper-read pages.** I checked the sources marked "me" above. The rest stand on a helper's reading through a
  summarising tool.
- **The talks.** No conference talk was watched or read (Breath of the Wild, Caves of Qud, Larian).
- **How the fight would read a hold.** I read the fight's effect table and its list of endings. I did not trace a hold through
  a fight.
- **Per-task prompt sizes for today's reader.** I found no measured file with them, so the reader's present cost is not set
  beside the offer list's estimated cost.
- **Whether the audit can be retired.** I say "may"; I did not read `scenes/audit_actions.py` for this.
- **The older rebuild plan (Bundles A to F).** I read doc 64's account of it, not the plan.
- **A human player.** Nobody has measured one.

---

## 12. Corrections after the reader bench survey (2026-12-02)

The survey for the reader bench (`docs/measure/65_reader_bench/survey.md`) read the reader's code closely. It found four
things this document got wrong or left out. The text above is left as it was written.

1. **The project has had the whole list before, and left it.** The file that cuts the reader's candidates says the reader
   "used to be handed every place in the world (190), everyone the player had ever met, every ware, recipe and ability: 5,400
   tokens a turn", and calls that "a long list for a small model to pick one id out of" `[measured: engine/candidates.py
   1-6]`. Candidate E's "Against it" should have said so. I found no measurement beside the comment. The old reader answered
   in free text and not by codes held by the grammar, and the model was another one; but it is the project's own earlier
   judgment and it points against my recommendation. The bench's arm B brings that old state back, so it tests the judgment.
2. **`engine/actions.py` does not say what a thing offers.** Its `takes` field means coin or goods `[measured]`. "Keeps
   `engine/actions.py`" in candidate E is true for the kinds and their notes, and for nothing more. The table that says which
   actions a thing offers does not exist yet and would have to be built.
3. **The gap between the reader's list and the ruling's list is narrower than "two lists" suggests.** Things on the ground
   are sent to the reader, but as text with no id; so are the pack, the stash and recipes. Objects carried in the hand, roads
   as roads, and situations are not sent at all `[measured: scenes/world.py 4814-4876]`. For much of what is here the gap is
   one of ids, not of being shown.
4. **A record of the reader's size exists.** Section 11 says none was found. An older one is in the code audit: 2,481 reader
   calls, a median of 3,969 tokens read, 74.8% of them from the cache, a median of 0.81 s, on other cards and code about 130
   features back `[measured: docs/design/32_code_audit/tables/logs_fields.md 25]`. Candidate E's "about 1.1 s" was arithmetic
   and is of the same order.

## 13. A hole found by the blind reading (2026-12-02)

Six blind readers scored three engine designs, this file's recommendation among them
(`docs/measure/65_engines_blind_read/report.md`). Five of the six found the same hole: in the recommended design an
improvised act could leave a lasting effect and could not take or make a thing, so the fleece case had no path. Section 5,
question 1, said kind B was answered by the store. For a thing it was not.

The work on that hole is `docs/design/66_things_taken_and_made.md`. Two points from it change what this file says:

1. **The fleece was not a case for holds at all.** The reader read it rightly as a pick-up, and the pick-up rule's last
   branch narrates a taking and keeps nothing `[measured: scenes/inventory_actions.py 491 to 494]`. The trial's own review
   had already moved it out of the cases for holds.
2. **The reader in section 5, question 6, must be able to point at a thing an earlier step of the same line makes.** A
   grammar built only from the codes on the list cannot do that.

## 14. The recommendation as revised (2026-12-02)

Section 6 of this file is no longer the latest form of the recommendation. It was scored by six blind readers against
twelve goals (`docs/measure/66_goal_scores/report.md`), who proposed seven changes; it was then weighed against Codex's
training round of 2026-11-28 and the training pipeline the Claude sessions built. The proposal with all of that folded in
is `docs/design/67_engine_proposal_revised.md`.

Two statements in this file are overturned there for a trained model. Section 5, question 4, says word spans "should
never again be the binding": Codex's tuned reader copied the player's words exactly on 40 of 40. And section 3, F6, and
section 6 treat the model as too weak for anything wider than a narrow question: that was the untrained model.
