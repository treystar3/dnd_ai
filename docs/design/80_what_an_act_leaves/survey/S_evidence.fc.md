# evidence.fc: fact check of the evidence survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_evidence.md` against `/home/user/dnd_ai` at `51223b4`,
2026-12-22 UTC. Read only: I edited, created and committed nothing in the repository. `git status --short` lists
three untracked files (`data/replay/unintended.yaml`, `tools/unintended_run.py`,
`tools/sim/unintended_run_1000_test.py`), dated 02:50 to 02:59, after the report was written. They are another
session's and I did not touch them.

Every run had `PYTHONDONTWRITEBYTECODE=1` and `MERAVIA_SAVES`, `MERAVIA_LOGS` and `MERAVIA_RUN` set to folders under
`session-scratch/survey/evidence_fc_work/`. In every probe the stand in supplies the reading
and the ruling and the engine is real: a probe shows what the engine does with a given reading and ruling, never
what Gemma reads or rules. No model was started and no test of the suite was run.

Marks: RUN (I ran it here), READ (I opened the lines), COUNTED (a snippet or a search).

## 0. Verdict in short

- 14 load bearing claims: 11 confirmed, 3 partly (claims 6, 7 and 8), 0 wrong, 0 unverifiable.
- Every file and line I opened led where the report says (about 45 citations in code, data and documents, and the
  five REV lines read with `git show`). Its counts reproduce exactly: 84 attempts in five tables, 326 reading cases
  with 22 `other` and 14 misreads, 50, 21, 28 and 40 ruling cases, 17 scenes, 101 candidate cases by origin.
- Its one run reproduces line for line (15 ok, 2 todo, exit 0). The document script behind claim 10, run here at
  HEAD, gives the trial branch's results unchanged.
- Trust: **medium**. As a record of what the plays, measures and documents say, the report is accurate and can be
  leaned on. It is not safe as a statement of what HEAD stores for an improvised act. Two of its fifteen headline
  lines are too strong there: line 10 (the mark "written even when the step was refused") and line 11 ("Nobody
  remembers an improvised act"). Section 3 lists six things it missed, and four change what a design or a measure
  can assume: the gate has a second face, an empty success (3.1); a reader's check takes an improvised step away
  from the ruling and keeps its mark unruled (3.2); a passage check against the turn's outcomes is already built and
  on (3.5); the owner has already ruled what replaces the gate (3.6).

## 1. What I ran

Scripts and outputs are in `session-scratch/survey/evidence_fc_work/`.

| Run | Result |
|---|---|
| `tools/acceptance.py`, all scenes (`acceptance_out.txt`) | Exit 0. 15 ok, 2 todo: `song_lure` "no sahuagin in a fight (no fight)", `shout_watch` "no note says 'watch' (your action could not be settled. nothing was spent or moved.)". The same console as the report's |
| `probe1.py shout` (`probe_shout.txt`): eight wordings of the shout, each with the scene's plain yes | "I shout for the watch!": the fixed line. "I shout for the watch." and the same with no full stop: "Done, and this is what it comes to: you speak.", the narrator told "the attempt to speak WORKS ... Nothing lasting is different. Nothing is gained that was not there.", 10 minutes pass, no watch. "I whistle.": the same empty success. "I call for the watch.", "I yell for the watch.", "I wave the watchman over.", "I knock on the bakery door.": the fixed line |
| `probe1.py mark` (`probe_mark.txt`) | A refused `drop` whose reading carries a mark: "You aren't carrying that." and "Remembered here: A coil of rope lies by the fountain."; the mark is still on the place after a reopen. An `other` step with a mark: unsettled, no mark; settled by a made thing, only the ruling's own "chalk arrow: an arrow chalked on the bakery wall" is kept and the reader's sentence is not; a ruled no, no mark |
| `probe3.py` (`probe_checks.txt`) | An `other` step whose reading carries a check: the die is rolled and the ruling is never asked. "Stealth: failure" and still "Remembered here: A name is scratched into the fountain's rim." The song lure with `checks: [performance]`: "Performance: partial", "The player performs to no one in particular", and "Remembered here: Sahuagin were lured to the cave mouth by a song." The shout typed twice, the second time with a ruling the engine could honor: the fixed line both times, the first ruling reused |
| `probe2.py` (`probe_memory.txt`): an act before a present person | A ruling that makes a part: no memory row, trust 50. A `believes` change on her: one row `{kind: experienced, source: self, subject: player, about: act:w1, text: "The stranger has the right of it, I think"}`. A `warmer` change: no row, trust 50 to 60 with the move `(10, "an act", "act:warmer")` |
| `r14_acts_today.py`, cut from `docs/design/72_engine_plan/ACTS_TODAY.md:78-281`, run at HEAD (`r14_out.txt`) | P0 to P8 identical to the output printed in the document (:287-352) |
| A snippet over `engine/outcome_prose.py` `Facts.conflict` | Caught: "You take the steel breastplate from the rack.", "The shortsword rests in your hand.", "You pick up the willow wand and thank him." Missed: "The weight of the steel breastplate sits solid against your chest.", "You tear the steel breastplate off her rack and strap it on.", "The shortsword rests in your grip.", "You snatch the hunting knife from his belt." |
| Snippets over `data/replay` | 326 cases, 22 with `expect.kinds == [other]`, 14 with a `misread` field; ruling files 50, 21, 28, 40 by YAML load; 17 scenes; 101 candidates (record 61, task_example 12, frozen_fresh_case 12, owner_example 8, ruling_corpus 5, scene_test 3) |

A caution for anyone who reuses the acceptance harness: a fresh scene has no world state, and `engine/deeds.py:35-45`
then records no deed at all, so a probe of the deeds ledger made that way reads empty whatever the act did.

## 2. The fourteen claims

| # | Claim (short) | Verdict | What I found |
|---|---|---|---|
| 1 | A ruled act with no change, made thing, place effect or listed moment gets the fixed line; no switch on the gate | confirmed | READ `engine/act.py:1167-1168`, `data/rules/act.yaml:24`, `engine/act_outcome.py:113-121`; no `config.` test on the gate. RUN: `shout_watch`. Three things to add. (a) The place effect is no way out by default: `decide` strips it while `DND_IMPROVISED_EFFECT_CHOICES` is off (`engine/act.py:832-833`, `config.py:17`), so a ruling that only proposes one also gets the fixed line (P5, RUN at HEAD). (b) Whether the report's own example is refused turns on a word list and on the exclamation mark (3.1). (c) A second gate after the roll does the same when every change was dropped (`engine/act.py:1240-1241`), and the reuse rule repeats the refusal with no call (RUN, the shout twice) |
| 2 | 15 lines told as done and not done in five games: 5, 8, 2 | confirmed | READ `check_t1_t5.md:225`, `:228-230` |
| 3 | About four of 18 situation attempts changed something; 84 attempts: 14, 21, 22, 15, 11, 1 | confirmed | READ `46_blind_play_faults.md:20-23`. COUNTED again from the five tables with the report's stated conventions: t2 21 (6, 6, 4, 2, 3, 0), t3 17 (4, 1, 5, 4, 3, 0), t4 16 (1, 6, 5, 2, 2, 0), t5 18 (1, 4, 5, 5, 2, 1), t6 12 (2, 4, 3, 2, 1, 0). One gloss is too strong: section 0 line 2 says "One in six was honored with a real change". The 14 are the testers' word "worked", and they hold the deposit ("WORKED for the money (Gave 0G 7S 0C), shield not in pack", which the report's own T8 counts as a gift with nothing reserved), "worked as a plain question", "WORKED ... but no price change" and "WORKED partly ... but choke ignored". 14 is an upper bound; the checked figure is the four of 18 |
| 4 | With correct readings 135 of 648 replays harmed, 168 with the game's reader; first wrong step 45, 21, 15, 12, 42 | confirmed | READ `engine_faults_c248.md:16-23`. It is the trial branch at b69da3c, a stub replay, AI judges, AI lines; the evidence itself is untracked in Codex's worktree (:25-27) and cannot be recounted here. The 135 are 45 of 216 lines on all three seeds |
| 5 | The live reader right on 216 of 252; `other` 13 or 14 of 20 | confirmed | READ `2026-11-17_reading_baseline.md:11` (216 of 252) and `:31` (other 14/20); `2026-11-17_live_gate.md:60` (other 13 of 20). A slip of one line: the gate run's own total is 0.861 (`:9`), and its table sums to 217 of 252 (COUNTED), not 216. Both figures are after the repairs, which changed the model's reading about 120 times in 252 lines (`reading_baseline.md:19`) |
| 6 | The live ruling right on 47 of 50 lines of the first corpus | partly | The figure holds for the act's ruling at `2026-11-12_phase2_pod.md:167`, `:191` and `:241` (four passes of 47, one of 49). The other line cited, `:26`, is the old path, which f603 retired: on that row the act's ruling reads "28 of 30 right ... 20 with no ruling". The report's section 0 line 6 and its section 5 first row cite `:26` alone for the act's ruling. Also on the 21 acts that carry changes: sense was right on every ruled case, and the changes were wrong on 5 of 19 in the first run (`:28`), then on 2, 2, 3, 2 and 1 of 21 (`:169`, `:193`, `:243`). The verdict is the strong part; what the ruling writes is less so |
| 7 | A step's mark is written with no test of whether the step was refused; 12 marks a place; only the narrator reads them | partly | True for a catalog step: RUN at HEAD, the refused drop keeps its mark past a reopen, as REV A6 found (REV/CHOICES.md:49-55; `git diff acda4371 HEAD` touches neither line). Not true of an improvised act that reaches the ruling: `scenes/world.py:4138` also tests `_improv_outcome_checked`, which `engine/act.py:774` sets for every step that enters the act's ruling, so the reader's mark of such a step is never written, stood or refused (RUN, three cases). And `:4130-4131` returns before the mark for an unsettled act. The cap is right (`scenes/world.py:4493`), and it is shared with five other writers (3.3). The reader is right: `scenes/world_prompts.py:224` through `scenes/world.py:507`, `:537`, `:4814`; `engine/objects.py:151-160` only keeps the list in step with things lying there |
| 8 | The `acted` reaction writes a ledger row and heat and no memory; the owner did not take first hand memory of an act | partly | The row is as said (`data/rules/reactions.yaml:86-88`), and so are `GOALS.md:159` ("Not taken") and `42_the_playable_hour.md:1025-1028`, `:880-881`. Three things are off. (a) The ruling's own writers do write to a person: a `believes` or `doubts` change keeps a first hand row (`engine/act.py:1385-1386`; `engine/situation_parts.py:1232-1238`, f832), `warmer` and `colder` move trust with their cause, a mood is set (RUN, `probe2.py`). (b) The deed is not noticed at all for an unrolled yes that applied and made nothing (`engine/act.py:1244`). (c) Heat is carried only by a failure whose kind has it, `noise` or `noticed` (`engine/act.py:1250`; `data/rules/act.yaml:78-79`). So "Nobody remembers an improvised act" (section 0 line 11) is too strong; what is missing is what was done, any witness, and any act on a thing or a part |
| 9 | A deposit booked as a gift of 700 copper with nothing reserved; deposit or credit unanswered | confirmed | READ `check_t1_t5.md:142`, `:277`; `46_blind_play_faults.md:291`, `:460-461`. COUNTED: no later ruling on a deposit in `GOALS.md`, `docs/design` or `data/rules`. Since f845 the coin is asked about once before it moves (`46:450-461`), which the report says |
| 10 | Trial branch, correct ruling: the staff bars the door for good while still in the hand, or the fuller ruling is dropped whole; no snare | confirmed | READ `ACTS_TODAY.md:25-26`, `:31-32`, `:36-58`. RUN at HEAD: the document's own script gives P0, P2, P3, P5, P6, P7 and P8 unchanged. 8e2d441 is an ancestor of HEAD, so this is what main does, not only what a trial branch did |
| 11 | Doc 42 rows 4b, 4c, 4d still planned; their keys in no data file | confirmed | READ `42_the_playable_hour.md:729-731`. COUNTED: `result_alone` only at `tools/hour_run.py:827`; `result_stands` nowhere outside docs; neither under `data/`. The report leaves out a narrower check that is built and on (3.5) |
| 12 | The holds trial ships off, gate not passed, T01 to T12 never run | confirmed | READ `data/rules/road.yaml:10`; `00_start_here.md:64`; `64_rebuild_handoff.md:542-543`; `fresh-cases-freeze.md:3`; `relief-l0.md:22` ("L1, L2, L4 and L3 were not made"). Two things to add: the nine frozen wordings of T01 to T03 were put to the relief check alone and all nine answered yes (`relief-l0.md:105`); and c210 "runs in part for every player" with only its hold, check and roll behind the switch (`72_engine_plan.md:1632-1635`) |
| 13 | 15 of 17 scripted scenes pass at HEAD; the song lure and the shout fall short | confirmed | RUN, the same console. READ `data/replay/scenes.yaml:179-197` |
| 14 | 326 reading cases, 22 `other`, 14 misreads; ruling corpora 50, 21, 28, 40; no refusals log in git | confirmed | COUNTED by YAML load. `git ls-files` holds `engine/refusals.py` and one test of it, and no `logs/` file; `.gitignore:6-7` ignores `saves/` and `logs/` |

## 3. What the report missed or put too strongly

### 3.1 The gate has a second face: an empty success, chosen by a word list and a punctuation mark

RUN. "I shout for the watch!" is refused in the fixed line. "I shout for the watch." is not: `shout` is in
`data/rules/act.yaml:30`, and `engine/act_outcome.py:9` strips a closing full stop and nothing else, so `:24` throws
the line with "!" out of the list and lets the other in as the moment "speak". The second ends "Done, and this is
what it comes to: you speak.", the narrator is told "the attempt to speak WORKS ... Nothing lasting is different.
Nothing is gained that was not there." (`engine/act.py:1289-1295`), ten minutes pass, no deed is noticed
(`engine/act.py:1244`), and no watch comes. Doc 64 names both endings (`64_rebuild_handoff.md:52-53`); the report
names one.

What it changes. The report's T6 count ("1 of 1") rests on the exclamation mark. The measure it offers in section 7,
a count of refusals with the fixed reason, misses every act whose verb is on the lists: those leave no refusal row
and no deed. A measure of this class has to count acts that ended with nothing changed, whichever line was shown.

### 3.2 A reader's check takes an improvised step away from the ruling, and its mark is kept unruled

RUN. `scenes/world.py:4110` asks `run_checks` first, and `scenes/check_actions.py:109` and `:145-149` treat a
`look`, `other` or `search` step with a stealth, perception, lore or performance check (an insight check too, when
a person is named) as fully handled once the die is told; only a social check hands the step on. `on_other` never
runs, so no ruling is asked (the "no" I supplied was never read), `_improv_outcome_checked` stays unset, and
`scenes/world.py:4138-4139` writes the reader's mark. The report's own song lure, read with a performance check:
"Performance: partial", "The player performs to no one in particular (partial)." and "Remembered here: Sahuagin
were lured to the cave mouth by a song." A scratched name with "Stealth: failure" is kept the same way.

What it changes. For an improvised act there are two doors, and they are opposite. Through the ruling the reader's
mark is thrown away (claim 7). Through a reader's check nothing is ruled and the mark is kept whatever the die says.
The report's class T12 (a false record kept) is therefore open for improvised acts at HEAD, and its acceptance cases
need a reading with a check among their draws.

### 3.3 What a ruled act can leave as words is one thing, and the twelve slots are shared

READ and RUN. The report's store table gives three writers of a place's marks for an act. At HEAD by default only
one is live for a ruled act: the made thing's "name: what" (`engine/ruling.py:305-306`), taken off again when the
thing leaves (`engine/objects.py:141-153`). The reader's mark is not written (claim 7). The third,
`engine/world_improv.py:188-190`, is reached only through `answer_effect` (`:308-326`), the answer to c181's
question, and that question is asked only with `DND_IMPROVISED_EFFECT_CHOICES` on (`:269`; `config.py:17`).
`world_improv.read_effect` is called by nothing. So the effect "an act's words read as" (a way barred, a snare, a
signal) and "the place's mark", which `GOALS.md:185` records as kept from the old path, do not land at HEAD; P5 and
P8, run here, keep nothing.

The cap of twelve is one list for the whole place. It is also written by a quest's result (`engine/stakes.py:185`),
a war and a ruin (`engine/events.py:699`, `:1238`), the pulse (`engine/pulse.py:885`, `marks_keep: 12`), a road
event (`scenes/road_actions.py:821`) and town memory (`engine/town_memory.py:63`, `marks_cap: 12`). The oldest goes
first, whoever wrote it.

### 3.4 An act's ruling already writes to the people it changes

RUN, and claim 8. `engine/act.py:1377-1394` (`_person`) is the one place an act reaches a person outside a
situation: belief to a first hand memory row whose words are a stock line with nothing of what was done, feeling to
trust with a recorded cause, and a mood. `data/rules/act.yaml:113` lists the seven words allowed. A design that adds
first hand memory of an act has a writer and a row shape to extend, and an owner's "Not taken" to ask about
(`GOALS.md:159`); it does not start from nothing.

### 3.5 A check of the passage against the turn's outcomes is built and on

READ and RUN. The report gives the passage checks as they stood at db7fd88 ("No possession check, no kill check, no
move check", rc_told.md:73-74) and then says the general check is planned. Since c102 there is a narrower one with
no switch: `engine/outcome_prose.py` reads this turn's failed and refused rows for pick up, steal, buy, give, drop
and sell, and the locks still shut (`:130-198`); `scenes/world.py:4935-4956` hands it to the writer;
`scenes/voice.py:121-140` sends a contradicting draft back once ("CONTRADICTED THE GAME RESULT"); and
`scenes/world.py:4873-4893` replaces a passage that still contradicts with the engine's own lines. It is matched by
lists of verbs (`engine/outcome_prose.py:11-27`), and my snippet shows the cost: it catches the plain sentences and
misses the ones the blind plays recorded. So the place where a check on the turn's facts plugs in already exists,
and what is weak is that words decide. c102 is one of the 45 features the owner kept (3.6).

### 3.6 The owner has already ruled on this ground, in doc 72

READ. The report's section 6 takes its rulings from GOALS.md, doc 46 and the trial's gate. It leaves out
`docs/design/72_engine_plan.md` section 11.1, which rules on the improvised act itself:

- Item 5 (`:3749-3755`, 2026-12-03): on a success the ruling names the change and what it is done to; the engine
  checks that against the world, sets how hard and how long from its own tables, "and keeps a lasting fact that
  records what sustains it and how it ends. No question is asked for an ordinary act." It replaces the word pattern
  effects of f603 and c181's question. GOALS.md is not reworded yet (D29).
- Item 7 and `:1637-1640`: c201's list of verbs is retired as the judge of what the player meant, "in the build
  that puts something in its place, and not before"; what it enforced is kept.
- Items 9 and 10 (`:3765-3770`): intent comes later; the new placing is held back from live play until 4b.
- D28 (`:3742`, `:3896`, 2026-12-09): none of the 45 Codex features that run for every player is struck. c201,
  whose gate claim 1 describes, and c102 are among the sixteen "forerunners" (`:1628`).
- D46 (`:3825`): "The ruling judges suitability, and the engine verifies the real thing at the part and ends the
  state when that support ends."

And `docs/design/00_start_here.md:64` with `:36-39`: the engine's rewrite by holds is "Under way" by the owner
(2026-12-02), the choice of tree is final (2026-12-03), and B1 to B5 are approved in order. The report presents
holds only as a trial that is off and unfinished. So the fixed line is not simply "Not fixed" (T6): the owner chose
to keep the gate until stage 4b replaces it, and has ruled the shape of what replaces it. A new design either
builds on those rulings or asks the owner to change them.

## 4. Smaller notes

- Section 4.2's READING row may count the knife line twice. It is one of the source's 17 "taken as talk or
  swallowed" (`check_t1_t5.md:244-247`, t5 #1), of which the report keeps 15 after moving the two refused flights to
  RULING, and it is also one of the "2 never considered". I could not see the report's own list, so this is a
  doubt, not a finding. If it is so the row is 38 and the total 61; the shares do not move.
- Station 1 says "in six games" for the 17 and the 12; the source and the report's own T1 say five
  (`check_t1_t5.md:234`, `:244`).
- The candidate set is 47 accommodate, 42 cost, 9 refuse and 3 control (COUNTED). With nine refusals in 101, a game
  that says yes to everything scores well on it; the review's warning the report quotes cuts both ways.
- In the candidate set, A07's honor line asks that the block be "tied to the driftwood". The scene that passes today
  checks only that the part is blocked and the walk is told so (`data/replay/scenes.yaml:154-165`).

## 5. Memory

I read the project's two notes. The owner's definition of the goal (honor and remember, stated 2026-12-22) and the
freedom to go back on an earlier decision for this task come from the first note; they bear on how 3.6 is weighed
and changed no verdict. Nothing in either note asked for an action. No fact in sections 1 to 4 comes from memory.

## Changes

2026-12-22 03:27 +0000 | claude fable 5.2 | written as the fact check of the evidence area's survey report, for the design session
