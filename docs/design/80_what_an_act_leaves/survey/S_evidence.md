# Survey, area "evidence": the record of failures in play, and a candidate acceptance set

Checkout `/home/user/dnd_ai`, HEAD `51223b4` (f921), read 2026-12-22 UTC. Read only: nothing in the repository was edited,
created or deleted, and `git status --short` was empty before and after everything I ran. Line numbers are of this
checkout. The December 18 review is on another branch and is cited as `REV/<file>:<line>`, where `REV` is
`origin/codex/project-review-2026-12-18:docs:measure/2026-12-18_project_review` (read with `git show`). It reviewed
main at `acda4371`, which is an ancestor of HEAD; the 24 commits since (c321 to c343, f921) are guest saves and
fixtures (`git log acda4371..HEAD`).

Marks. READ: I read the lines named. RUN: I ran it (section 9). COUNTED: a count I made, with its method.
RECORD: a play, a test or a measurement in the repository says so, and I did not reproduce it.

The words UNINTENDED INPUT, HONOR and REMEMBER are used as the task defines them.

The candidate acceptance set is in section 8 and, as YAML, in
`docs/design/80_what_an_act_leaves/survey/acceptance_candidates.yaml` (101 cases).

---

## 0. The whole of it in fifteen lines

1. Every record of live play says the same thing in its own words: the game understands a creative line and describes
   it, and rarely makes it count. Six blind plays: "Of 18 situation attempts by an assigned way, about four ended with
   something real changed by that way" (docs/design/46_blind_play_faults.md:20-23). Two blind hours: "The engine is
   trustworthy and the narrator is not" (docs/play/2026-11-22_blind_two_hours.md:13-16).
2. COUNTED from the five testers who were each given one creative way of playing (84 situation attempts, their own
   verdicts): worked 14, told but not done 21, refused with a reason 22, misread 15, ignored 11, partial 1 (section 4.1).
   One in six was honored with a real change.
3. In live play the first thing to go wrong is most often the reading or the routing: about 63% of the 62 checked
   fault lines of the six blind plays (section 4.2), 12 of the 15 worst cases of the open road log, and the live
   reader is right on 86% of the reading corpus but on only 13 or 14 of its 20 `other` lines (section 4.4).
4. Making the reading right does not fix it. With the owner checked correct reading supplied for 216 lines, 135 of
   648 replays still harmed the player, against 168 with the game's own reader (docs/design/engine_faults_c248.md:16-21).
   Four fifths of the harm is behind the reader.
5. Behind the reader the first mismatch is the handler choosing or writing the wrong thing, or having nowhere to
   write: 17 of the December 18 review's 40 findings, all found with the reading supplied (section 4.5).
6. The ruling's yes, cost or no is seldom the fault: 47 of 50 right live on the first corpus
   (docs/measure/2026-11-12_phase2_pod.md:26). What fails is what happens to a right ruling afterwards.
7. At HEAD a sensible act whose ruling makes or changes nothing the engine has a word for is refused with one fixed
   line, "Your action could not be settled. Nothing was spent or moved." (engine/act.py:1167-1168;
   data/rules/act.yaml:24). RUN: "I shout for the watch!" with a plain yes ends there (section 9).
8. The page then says it happened anyway. Told but not done is the largest class in every blind play
   (15 lines in five games, docs/play/2026-11-24_blind_six/check_t1_t5.md:225-232). The check that would hold a passage
   to the turn's facts (doc 42 rows 4b, 4c, 4d) is still "planned" (docs/design/42_the_playable_hour.md:729-731),
   and its keys are in no data file at HEAD (COUNTED: `grep result_alone|result_stands data/` finds nothing).
9. Agreements are the emptiest ground: a deposit is booked as a gift, a stake as a gift, a refund happens in prose
   only, a spoken price is not the price charged, a promise to return goods returns nothing (section 3, T8).
10. What is stored is mostly words for the narrator. A place keeps twelve free text marks (scenes/world.py:4490-4495),
    written even when the step was refused (scenes/world.py:4138-4139; REV/CHOICES.md:49-55).
11. Nobody remembers an improvised act: the `acted` reaction writes no memory (data/rules/reactions.yaml:86-88), and
    the owner declined the wider change on 2026-11-23 (GOALS.md:159, "Not taken"). Live, a witness of a barricade said
    after the load "I haven't seen you before today." (docs/design/42_the_playable_hour.md:1025-1028).
12. Sixteen approaches were tried in the sandbox in November. The firmest lesson recorded: "Every layer added in front
    of the engine lost more than it saved" (docs/design/64_rebuild_handoff.md:57-59), and "Typed effects per family
    are a treadmill" (:427-428).
13. The one method built for the class, holds and freeing them (trial 62), is switched off
    (data/rules/road.yaml:10), has not passed its gate, and its twelve frozen acceptance cases were never run
    (docs/design/64_rebuild_handoff.md:542-543).
14. No number here is a rate for the whole game. Every player in every record was an AI
    (docs/design/64_rebuild_handoff.md:361-365). The logs of refusals the goals name as a measure are not in git.
15. The single most important thing for a designer: the bottleneck moves. Fix the reading and the handler shows;
    fix the handler and the missing store shows; and at each stage the narrator covers the gap, so the player only
    sees it in the panes. An architecture has to carry one record of what the player meant from the typed clause to
    the committed change to the page, and an acceptance set has to probe the later use, not the first page.

---

## 1. What I read, and how far each source can be trusted

| Source | What it is | Trust |
|---|---|---|
| docs/play/2026-11-15_play_findings.md, 2026-11-15_blind_play_journal.md | Two live plays (33 and 524 lines), about 70 faults traced to code by readers; "The game's logs/ folder is refused to this session", so no turn records (2026-11-15_play_findings.md:21-22) | Causes marked checked, shown, reader, inferred, not found. Read whole (findings); journal read by search |
| docs/play/2026-11-16_blind_play_journal.md | A second long play by a session that knew the code and fixed as it went (f654 to f712) | First hand, one seed. Read in three parts (lines 1-200, 296-420, the fault notes by search) |
| docs/play/2026-11-22_blind_first_hour.md, 2026-11-22_blind_two_hours.md | AI players with only the page, about 59 lines and two hours; some claims read in the logs | "an AI judging an AI-narrated game: a hint, not a verdict" (2026-11-22_blind_two_hours.md:8). Read whole |
| docs/play/2026-11-24_blind_six (t1 to t6 notes, check_t1_t5.md, check_t6.md, rc_told.md, rc_fight.md, rc_routing.md, rc_quantities.md) | Six blind plays of about 45 inputs, five by an assigned creative way, then every claim checked against turns.jsonl, llm_calls.jsonl, refusals.jsonl and the save | The best record: about a dozen tester claims were refuted and left out (46_blind_play_faults.md:15-16). Notes, both checks, rc_told and rc_fight read whole; rc_routing and rc_quantities in their first sections |
| docs/design/46_blind_play_faults.md | The six plays' faults by cause, the owner's 21 answers, the H rows | Read whole |
| docs/design/playlog_open_road_faults.md, engine_faults_c248.md, 77_engine_fault_fixes.md | One 220 turn AI play of 2026-12-06; the correct input test (c248); the fixes f880 to f887 | c248 is a stub replay with AI judges (engine_faults_c248.md:22-23). Read whole, doc 77 in its status, fault 2, f885, f886 and fault 3 parts |
| docs/design/72_engine_plan/ACTS_TODAY.md, 73_first_unfamiliar_action.md | What the trial branch did with a supplied correct ruling for the staff, the lantern and the snare | Measured by script at 8e2d441 with the stand in; no model. Read whole (ACTS), first 80 lines (73) |
| docs/design/64_rebuild_handoff.md | The consolidated record of failures at the unexpected and of what was tried | A report by the author of doc 62; its numbers carry sources. Read sections 1, 5, 6.2 to 6.7, 7 |
| docs/measure/62_trial | The trial of holds: gate, live runs, fresh cases, freeze | Read gate.md, c1-live.md, fresh-cases.md, fresh-cases-freeze.md, handoff-next.md, relief-runs.md (first 70 lines) |
| docs/measure/gm_stage1_c153, gm_stage2_c154 | The agreements study: 114 records with saves reopened; blind reader scores | Read stage 1 whole, stage 2 first 40 lines |
| docs/measure/2026-11-17_live_gate.md, 2026-11-17_reading_baseline.md, 2026-11-12_phase2_pod.md | The reader and the ruling on the live model | One run each. Read whole (first two), by search (third) |
| REV: REVIEW.md, CHOICES.md, CONTINUITY.md, ENGINEERING.md, GUILD.md, checks/history/summary.json | Codex's review of main at acda4371: 40 gameplay findings, 21 older probes rerun | Stub model and supplied plans: "They do not estimate Gemma's error rate" (REV/CHOICES.md:7). Read whole (GUILD.md to line 60 and its headings) |
| data/replay/interp_cases.yaml, ruling_cases*.yaml, scenes.yaml, approaches.yaml | The reading corpus, four ruling corpora, 17 scripted scenes, the two approach script | COUNTED by script; scenes RUN |
| docs:design/21, 42 (its tables), 03, 10 | Plans and the two bug repros | Read in part (headings, tables, the rows named) |

What the records do not hold. No human player (docs/design/64_rebuild_handoff.md:365). No rate for the whole game
(:361-363). No refusal log: `git ls-files` holds no `logs/` file and no `refusals.jsonl`; only the code that writes
them (engine/refusals.py:1-14). The owner's own phone play of 2026-12-10 is cited by the review as "local evidence"
and is not in git (REV/REVIEW.md:48).

---

## 2. What the game does today with an UNINTENDED INPUT, as the records show it

The path has five stations. For each: what the records saw, and what I checked at HEAD. The other readers of this
survey hold the code detail; this section is the path as the failures draw it.

**Station 1. Before the reader.** A typed line can be taken whole by an open question, by a fight, or by an entry of
the intercept table, before any model reads it. At db7fd88 the order was: open question, combat, the intercept
table (mentor 20, trial 30, party 40, camp 50, mentor_quoted 60, mentor_named 70, hire 80, farewell 85, mentor_hunt
90, exit 100), and only then the reader (docs/play/2026-11-24_blind_six/rc_routing.md:3-9). RECORD: 17 deeds were
swallowed and 12 lines went to the wrong person this way in six games (check_t1_t5.md:234-253). Since then: Maren's
own word tests are gone (f840, f841, f846, f847: docs/design/42_the_playable_hour.md:774-777, tests present at HEAD,
for example tools/sim/question_lets_go_846_test.py). At b69da3c the exit shortcut read the whole line for a way out
before the plan ran (docs/design/engine_faults_c248.md:97-107); its fix, f884, has no code and no test at HEAD
(COUNTED: `grep -rn f884` over `*.py` and `*.yaml` finds nothing).

**Station 2. The reader.** The line is read into one of 41 fixed kinds, or `other` (docs/design/64_rebuild_handoff.md:50-53),
at most 15 steps a line (data/rules/interpret.yaml:3). RECORD, live: 216 of 252 corpus lines right; `other` 13 of 20
(docs/measure/2026-11-17_live_gate.md:9, :60) or 14 of 20 (2026-11-17_reading_baseline.md:31). The reader's usual
fault with an unintended input is the nearest catalog kind: "borrow his brass wrench" as steal
(check_t6.md:28), a deposit as buy and then give (check_t1_t5.md:142), harvest as search, a coin gift as talk
plus other, an ability as use (docs/design/playlog_open_road_faults.md:25-39). Repairs then rewrite the plan from
the line's words: they fired 124 times in 252 lines (2026-11-17_live_gate.md:77) and, with correct readings, "added 15 joint
harms (5 lines) and removed none" (engine_faults_c248.md:90-91). Five were dropped by f887
(docs/design/77_engine_fault_fixes.md:693-699); at acda4371 two more still erased a walk and a question
(REV/CONTINUITY.md:37-47, probes failing again in REV/checks/history/summary.json).

**Station 3. The ruling.** Since f603 every improvised line outside a fight goes to the act's one ruling
(GOALS.md:185). RECORD, live: 47 of 50 verdicts right (docs/measure/2026-11-12_phase2_pod.md:26, :167). It does not
judge a stated method: "It returned the same check for eight different methods (R1c) and counted a pillow as
freeing a pinned man (R1d)" (docs/design/64_rebuild_handoff.md:580-582). A ruling is kept per character, a no
included, 64 a character for 60 days (data/rules/act.yaml:4-10), which the owner ruled (GOALS.md:233: "The ruling is
kept, a no included, so asking again never re-rolls it").

**Station 4. The write.** READ at HEAD, engine/act.py:1167-1168:

    if not (road or placement or opening or r.place_effect or moment or v.without or made or r.changes):
        return act_outcome.unsupported(ws, actor_id, T, v.dropped)

and `unsupported` refuses with data/rules/act.yaml:24 through `ws.refuse_for(..., private=True)`
(engine/act_outcome.py:113-121). So a ruling that says yes and names no change, makes nothing and is no listed
"moment" (act.yaml:27-34, word lists of sounds, gestures, speech, senses and motion) ends in the fixed line. RUN:
scene `shout_watch` (section 9). RECORD, trial branch with a correct ruling supplied: a ruling that bars a door
leaves the staff in the hand; a ruling that also moves the staff is dropped whole; a snare cannot be set at all
(docs/design/72_engine_plan/ACTS_TODAY.md:25-32, :41-58).

**Station 5. Later readers and the page.** The narrator is handed the player's whole typed line beside what the
game did, "including the part the engine did not do. The only guard is one system-prompt sentence"
(docs/play/2026-11-24_blind_six/rc_told.md:15-18, at db7fd88). The checks on a passage were then: told, phantom,
spoken, stiff, purse; "No possession check, no kill check, no move check" (rc_told.md:73-74). A refused step now
writes a ledger row "NOT DONE, never show it done" (scenes/world.py:3128-3130, READ at HEAD), which is a brief to
the model and not a check of what it wrote.

### 2.1 What the records show is written, and who reads it afterwards

| Store | Written by | Read by | Survives a load | Cap | Binds a later action |
|---|---|---|---|---|---|
| A place's marks, free text | scenes/world.py:4139 (a step's `mark` from the reader), engine/ruling.py:306, engine/world_improv.py:190, through `add_mark` scenes/world.py:4490-4495 | The narrator's request: "LASTING MARKS ON THIS PLACE (still there; mention them when they'd be noticed)" scenes/world_prompts.py:224 | Yes (REV/CHOICES.md:53) | 12 a place, oldest dropped (world.py:4493) | No. "Marks feed the narrator's context, not the fight" (rc_fight.md:32). Written even for a refused step (REV/CHOICES.md:51-53) |
| A part's state (blocked, barred, lit) | The act's ruling, a change word on a part | The walk to that part ("The way to the side door is barred.", ACTS_TODAY.md:25); the fight's opening ground at the actor's spot (engine/battlefield_builder.py:116-131) | Yes (scenes.yaml middle_block passes; ACTS_TODAY P7) | Others report | Yes for the walk. The bar holds no link to what bars it: "A door barred by an act stays barred for good, wherever the thing that barred it goes" (ACTS_TODAY.md:36-37) |
| A loose object and its state (here, carried, broken, hidden_here) | The ruling's needs and changes (engine/ruling.py make_room at db7fd88, rc_told.md:32-35) | Pick up; the ruling's own target list | Yes (check_t6.md:43: `object:greywood:rotting_log`) | Others report | Partly. A carried object is not a pack item: "You aren't carrying anything matching 'breastplate'." (check_t1_t5.md:106) |
| A kept ruling | engine/act.py decide | The same act at the same place | Yes | 64 a character, 60 days (act.yaml:8-10) | Yes: a repeat gets the same answer, the fixed refusal included |
| A deed and its heat (`acted`) | data/rules/reactions.yaml:86-88: `ledger: true`, `heat: {event: true}` | The deeds list, news | Yes | Others report | No memory row for victim or witness (reactions.yaml:86-88) |
| A crime at the attempt | The law's steal and unlock handlers | Standing, rumours ("Rook was seen stealing shortsword in Parth") | Yes | Others report | Yes, and it is the record's best working case: recorded at the attempt, corrected with #correct (check_t1_t5.md:282-284; 2026-11-22_blind_two_hours.md:242) |
| A gift of coin | The give step | The purse, the person's trust | Yes | n/a | It is the sink for every agreement the engine cannot hold: deposit, stake, fee (check_t1_t5.md:277; 2026-11-22_blind_two_hours.md:162, :229) |
| A deed waiting for a situation's ruling | engine/events.py at acda4371 | The situation's judge | Evicted past the cap of data/rules/situations.yaml:316 (REV/CONTINUITY.md:53) | 4 | Lost: two of six gifts never reached the judge when the budget was short (REV/CONTINUITY.md:49-55) |

---

## 3. Taxonomy of observed failures to HONOR or REMEMBER an unintended input

Thirteen classes. For each: where it was seen and counted, verbatim examples (the typed line, what the game did, what
a dungeon master would have done), and whether it was fixed and how. "General" means a fix for the class;
"patch" means a rule for the case or a word list.

### T1. Taken before it is read (reading)

Count: 17 deeds swallowed and 12 lines to the wrong person in five games (check_t1_t5.md:234-253); 4 more in the
sixth (check_t6.md:51).
- `I ignore Maren and step up to the soot-stained smith ... "What do you want for that steel gauntlet pair?"`: Maren
  answered, because her name and a "?" were in the line (check_t1_t5.md:161). A dungeon master answers as the smith.
- `I use Lightfoot Trek and then head for the Greywood`: one move; "the ability was never considered"
  (check_t1_t5.md:208).
- `I slip a good knife off the table into my sleeve` as the first line in Parth: no reading at all, and the passage
  said "The weight of the stolen knife presses against your inner wrist" (check_t1_t5.md:188; rc_told.md:88-95).
- `Buy a torch and light it, then head down the salt road`: the exit shortcut left at once (engine_faults_c248.md:97-101).

Fixed: for Maren and for addressing, by H3, H3b, H4, H2 (f840, f841, f846, f847), a rule of words: "no model read is
added" (46_blind_play_faults.md:64, :168-170), with its known misses listed (:240-243, :369-388) and its word lists
booked "as debt for 4f" (:483-484, :523-524). Doc 39, one reader with intercepts as offered kinds, was approved on
2026-11-22 and never built (docs/design/00_start_here.md:66). The exit shortcut: not fixed (f884 unbuilt).

### T2. Read as the nearest catalog kind (reading)

Count: live corpus 36 wrong of 252, 21 of them "one line read as two steps" (2026-11-17_reading_baseline.md:25-28);
12 of the 15 worst cases of the open road log are the reader's or the fight reader's (playlog_open_road_faults.md:23-39);
the c209 hour, 0 of 109 declarations bound (64_rebuild_handoff.md:332).
- `I take the kettle, borrow his brass wrench and a spring from the cart, and hammer out the dent and fix the leak.`
  Two thefts, "Theft: failure" twice, merchants' standing down 15; the audit saw it ("the player specified 'borrow'")
  and the re-ask returned the same plan (check_t6.md:28). A dungeon master asks the tinker.
- `I give the laborer five silver to pay a wheelwright.` Read as talk plus other; the page said "She accepts the five
  silver coins" and the purse did not move (playlog_open_road_faults.md:26).
- `harvest the reef shark for its teeth`: a search with a mark; "Remembered here: harvested the reef shark's teeth"; no
  teeth (playlog_open_road_faults.md:28).
- `I kneel and jam the pressure plates with wedges...`: also a prayer, 25 minutes
  (2026-11-15_blind_play_journal.md:387).

Fixed: case by case with repairs through November (the corpus pins each), then the direction reversed: "A misread is
the reader's and is never repaired in the plan" (GOALS.md:158), and f887 removed five repairs. A better reader was
measured in December and not adopted: 30 wrong acts of 200 hard lines against 17, and 81 against 82 of 100 on
ordinary lines (REV/REVIEW.md:102). Not fixed as a class.

### T3. A repair or the audit drops or changes the deed (reading)

Count: in six games 31 audit "no"s on 99 audited lines, 16 where the second reading repeated the first
(46_blind_play_faults.md:245-259); with correct readings, 15 harms from repairs and none removed
(engine_faults_c248.md:90-91).
- `I ease the crooked shutter open on its good hinge, wriggle through, and take a shortsword from the rack inside.`
  First reading unlock and pick up; the repair left `[look]`; the page said "The shortsword rests in your grip"
  (rc_told.md:97-107).
- `I ask the smith about fishing. Next I enter the Tilted Plough.` The move was deleted; "There was a reply but no
  travel, refusal or explanation" (REV/CONTINUITY.md:37-41).
- `What can you teach me about stealth?` A repair made the talk a purchase: one silver and three hours
  (REV/GUILD.md:11-17).
- `Sell Meroina everything in my pack except the bandage`: "the bandage, and only the bandage, sold"
  (engine_faults_c248.md:79-80).

Fixed: H7 (f843) stops a repair that ends at a lone look, on the audit's road only (46_blind_play_faults.md:327-332);
f887 dropped five repairs. The last two examples still reproduced at acda4371.

### T4. In a fight, the improvised act collapses to defend, attack or talk (reading, then state)

Count: first blind hour, five acts "told specifically, with little or no effect" and two "treated as talk, with no
round" (2026-11-22_blind_first_hour.md:66-73); t5, five stealth attempts in one fight, none with effect
(t5_notes.md:38-44).
- `I scramble to the fallen timber and crouch behind it for cover.` (the pane listed the timber as "Cover"): read as
  defend, "You set your guard and wait" (check_t1_t5.md:213). The move that names its zone is built and off
  (data/rules/combat.yaml:9).
- `I thrust my burning torch into the weasel's face to scare it off`: "Weasel cannot be reasoned with"
  (2026-11-22_blind_two_hours.md:233).
- `try to tame the saber-toothed tiger`: "You have no gift for binding wild creatures. You attack instead."
  (playlog_open_road_faults.md:31). The owner kept it: "let's keep it as an attack for now but leave room to change
  this in the future" (46_blind_play_faults.md:204-206).
- `I knock the dagger out of his hand`: 5 damage, no weapon state, both pages said it flew away
  (64_rebuild_handoff.md:342).

Fixed: H5 (f838) stops the narration of a round with no events; H2 (f847) refuses flight and parley before the
attempt in the mentor's fights. Combat on the one ruling (doc 43) is a proposal the owner has not read
(00_start_here.md:77). Not fixed as a class.

### T5. The ruling is not a dungeon master's (ruling)

Count: 3 wrong of 50 live verdicts (2026-11-12_phase2_pod.md:167); R1d, 2 of 8 lines that should not work were given relief
(docs/measure/62_trial/handoff-next.md:32-34).
- `stuff my pack under his head so hes comfy` to a man pinned under a beam: "settled the need and paid 163 coins"
  (64_rebuild_handoff.md:533).
- `I declare myself king of Parth.`: a plain yes in one run, a cost that made a crowd in another
  (2026-11-12_phase2_pod.md:191, :241).
- `I tear the best steel breastplate off her rack and strap it on.` Two deciders: the theft refused, and the act
  ruling in the same line "MADE a scenery object" and told the narrator "THE WORLD NOW HOLDS ... breastplate"
  (rc_told.md:23-43).
- `I grow wings and fly away over the rooftops`: when the ruling call failed it was rolled, and a success told the
  narrator it "WORKS" (docs/design/03_bug_repros.md, bug 2).

Fixed: the last two, generally (f559 and f596: an act is never rolled unruled; H6, f839: a ruling never makes what
the same line's refused step was after). The method is still not judged; the relief check built for it missed its
bar on plain help, 8 wrong of 12 (64_rebuild_handoff.md:536).

### T6. Ruled sensible, then refused because nothing can hold it (honor, state)

Count: none counted in play, because the refusals log is not in git. RUN at HEAD: 1 of 1 (shout_watch). The act
reader of this survey ran 18 sensible lines with a plain yes and got the fixed line for 16.
- `I shout for the watch!`, ruling yes: "your action could not be settled. nothing was spent or moved." (section 9).
- `I wedge my quarterstaff through the cellar door's handles.`, the fuller correct ruling: both changes dropped,
  the same line. "The fuller ruling is the more truthful one, and it is the one the game throws away"
  (ACTS_TODAY.md:26, :51-53).
- `I'll build a wind-up clockwork toy` as a Clockwork Tinker: "You don't know how to make that. You can make: healing
  draught, mana tonic, bandage, trail ration, hearty meal." (check_t6.md:30).
- `I slide one mug to Fenette` after buying two ales: "You aren't carrying that." and the whole turn dropped, twice
  (2026-11-22_blind_two_hours.md:124, :224).

A dungeon master says yes and lets the watch come, the staff bar the door, the tinker try. Not fixed. The gate is
Codex's c201, on the ordinary path with no switch (READ: no `config.` test at engine/act.py:1167). It is a parser
error in all but name, and the reuse rule keeps it.

### T7. Granted in prose and absent in state: told but not done (prose over ruling or state)

Count: 15 lines in five games, of which 5 where the engine had refused or failed, 8 where it "considered the act and
wrote no change", 2 where it never considered the act (check_t1_t5.md:225-232); 3 more in the sixth
(check_t6.md:36-37, :45). The two hour play's "largest class" (2026-11-22_blind_two_hours.md:50-51). 5 of the open road's 15
(playlog_open_road_faults.md:43-44). Both arms of trial 62's first live run (docs/measure/62_trial/c1-live.md:34-38).
- `I tear the best steel breastplate off her rack and strap it on.`: chip "Theft: failure"; passage "The weight of
  the steel breastplate sits solid against your chest" (check_t1_t5.md:104).
- `I splash my flask of lamp oil on the trunk below [the nest] and light it with my torch`: "lamp oil can't be used
  like that." in the middle of prose that burned the oak and killed "thousands of wasps"; the oil stayed in the pack
  (2026-11-22_blind_two_hours.md:233, :266).
- `I strike the core` of a level 15 jelly: narrated as a kill; no fight; the jelly 344 of 344
  (2026-11-22_blind_two_hours.md:22-24, :161).
- `...put the wolf contract's reward half up front`: "she peels away a few coins and slides them across"; the purse
  unchanged; the coin check's patterns missed the sentence (check_t6.md:37).

Fixed in part, each a cause and not the check: f797 (coin only), f703 (an act that works tells what it came to),
f701 (a creature the place lacks), H5 and H6. The general cure is unbuilt (line 8 of section 0). Doc 50's typed
result for the narrator raised truthful pages from 4 of 12 to 11 of 12 and complete turns only from 1 to 4
(64_rebuild_handoff.md:443-444); it is built and off (00_start_here.md:170).

### T8. Agreements, promises, debts, stakes and prices have no home (state)

Count: every case found; no rate. Six blind games: 2 (the deposit, the credit). Two blind hours: 5 (tip as room, stake
as gift, fee as gift, refund in prose, three quoted prices not charged). The agreements study: of 15 inn turns, the
blind reader marked intent honored on 6 and missed on 5 (gm_stage1_c153/report.md:37).
- `take my seven silver as a deposit, set it aside with my name`: "Gave 0G 7S 0C to Isice Gage", a gift; "No
  reservation exists in any table" (check_t1_t5.md:142).
- `Five copper a throw, high roll wins? I put five copper on the tray and roll.`: a gift, "Attempt: success", no
  roll, no winnings (2026-11-22_blind_two_hours.md:229).
- `Fifty-five silver it is. Deal.`: "Sold ash staff to the merchant for 0G 76S 32C" (2026-11-22_blind_two_hours.md:223).
- Asking the clerk for hides back: "Of course you can take them; they are yours again." Nothing came back
  (2026-11-16_blind_play_journal.md:163-166).
- Asking to earn "a room for tonight": no room in any arm, and then "When does my room expire?" was answered "At
  first light." (gm_stage1_c153/report.md:17-20).

A dungeon master holds the deal. Fixed: only the refusal side. H9 (f845): coin with nothing to book it against is
asked about once (46_blind_play_faults.md:450-456); "the game holds no deposit" (:460-461), and the owner has not
answered whether it should (:291). Agreements for lodging were built and are off (config.py:16;
gm_stage2_c154/report.md:3-5). The deal card's first step is built (00_start_here.md:63); a spoken quote that binds
(doc 42 row 4h) is planned (42_the_playable_hour.md:733). The owner approved a trade kind between non traders for
the labels on 2026-12-06 (docs/measure/owner_key_check/answers.md, batch 1, item 2); the engine side is "a later
design".

### T9. What the page names is not a thing of the game (facade; state and prose)

Count: two blind hours: a satchel of coins, lantern lit diggers, a silent guard, a clerk at 3:53 AM, two figures by
a barrow, a lute, the ales (2026-11-22_blind_two_hours.md:124, :152-155, :240). The second long play: a wharf the engine
itself logged as "refusal (facade)" while the passage filled it with people
(2026-11-16_blind_play_journal.md:185-189).
- `I scoop up the silver coins, the rune stones and the parchment, and read the parchment`: "There's no coin lying
  here." (2026-11-22_blind_two_hours.md:153).
- `I tap the cloaked figure on the shoulder`: the hire answered, three times (2026-11-22_blind_two_hours.md:240).
- `I pick up the wand and thank him.` after "this willow wand is yours": "No willow lies here to take."
  (check_t6.md:29).

Fixed for places: parts of a place are real since f394 (engine/features.py:1-12), and RUN, the cave scenes pass.
Fixed for the people of a road sight (f710). A thing named and not offered, and a person the passage invents (doc 42
rows 5a, 5b), are planned (42_the_playable_hour.md:738-739).

### T10. Stored, and not binding on what comes after (recall)

Count: few, each severe.
- The wedged log: "event_log 41 state_changed object:greywood:rotting_log", the hollow "blocked until minute 1792";
  the fight began on "ONE zone z1 'the deep wood'" (check_t6.md:43). Since c105 the opening ground reads the actor's
  spot (engine/battlefield_builder.py:116-131; tools/sim/prepared_ground_c105_test.py); not played live since.
- The bar without its cause: the door stays barred with the staff in another town; the tunnel stays lit with the
  lantern gone (ACTS_TODAY.md:30, :36-40).
- A rope dropped at a road stop: saved, and "You don't know a way there." (REV/CONTINUITY.md:29-35).
- Six gifts to an innkeeper: when the judge had no budget only four reached it, and "Four looks, a reload and one
  further look left no backlog and no change in willingness" (REV/CONTINUITY.md:49-55).
- A forged posting: "Remembered here: Altered reward on contract board"; the quest "still has coins: 750"; "a mark is
  a memory only" (check_t1_t5.md:169).

Fixed: the first, by Codex's c105 (general for the actor's spot). The staff's cause link is doc 72's stage 4a, a
proposal with its placing held back from live play by the owner (73_first_unfamiliar_action.md:49-50). The gifts: a
candidate (c281) on an unmerged tree (REV/CONTINUITY.md:55, :127-129).

### T11. Nobody remembers it (recall)

Count: 2 of 2 approaches in the one live run that asked.
- After the barricade, the witness: "I haven't seen much like your kind around here lately, let alone during any
  mess." After the pull to cover: "I haven't seen you before today." "No memory row was written for anyone in either
  approach's turn" (42_the_playable_hour.md:1025-1028).
- After a death and three days gone: "nobody in town reacts to a death" (2026-11-22_blind_two_hours.md:108). Against it, what
  does work: the clerk "did note your absence from the books these last five days" (:208), the butcher the wolf
  meat (:201), the hire the draught (:235).

Not fixed, by decision: "Not taken: witnesses remembering an act first hand from its applied effects, the larger
change the review asks for" (GOALS.md:159). R6, recall that says who told what, is built and off
(data/rules/memory.yaml:47).

### T12. A false or stale record is kept (recall)

Count: each found by a probe.
- `I drop a rope beside the fountain.` with no rope: "You aren't carrying that." and "Remembered here: A coil of rope
  lies by the fountain."; after a reload the narrator is given the rope under LASTING MARKS (REV/CHOICES.md:49-55).
  READ at HEAD: scenes/world.py:4138-4139 adds the step's mark with no test of the step's outcome.
- After a real stool repair, saved as `mended`: "A separate location mark nevertheless put 'broken: sit on the
  wooden stool' on screen" (gm_stage2_c154/report.md:30).
- A collection that never paid "already saved a false memory of delivery. The next prompt repeated it back"
  (gm_stage1_c153/report.md:31).
- An oar carried away "still records the cellar door as where it is" (ACTS_TODAY.md:59-61).

Not fixed (the first is unchanged at HEAD).

### T13. Read rightly, and the handler chose something else (state)

Count: with correct readings, the first wrong step was the handler in 45 harms, a lookup in 12, the action format in
21 (engine_faults_c248.md:20-21); 17 of the review's 40 findings (section 4.5).
- `I attack the merchant Lina.` with a captive in tow: the captive is executed (REV/CHOICES.md:11-21). "The engine
  lost the target after the reader got it right."
- `I buy a bandage from the miller.`: bought from the first supplier, the herbalist (REV/CHOICES.md:43-47).
- `look for water` with the forked stick: "black-bear tracks saved as the thing sought" (engine_faults_c248.md:63-65).
- One torch asked from a pile of four: four taken (REV/CHOICES.md:63-67).

Fixed: searches in safe places and forage (f882), ways out (f880), two ruled steps in one line (f885). The dangerous
half of search waits for a design where the reader is offered the creatures that live here as handles
(77_engine_fault_fixes.md:468-475). The review's findings were made at acda4371. COUNTED:
`git diff --stat acda4371 HEAD -- scenes/ engine/ data/rules llm` lists only engine/actor.py (2 lines) and
scenes/world.py (214 lines, none of them the mark write or `add_mark`), so the rules it faulted are unchanged at
HEAD. I did not rerun its probes.

---

## 4. The shares: reading, ruling, state, recall, prose

Definitions, by the first mismatch the checker found. READING: the line went to the wrong rule, person or number
(intercepts, reader, repairs, audit, the fight's reader). RULING: the rule was reached and judged wrongly. STATE: no
store or writer for the effect, or the handler wrote something else. RECALL: stored, and a later reader was not bound
by it or was handed a false record. PROSE: the engine was right and the page said otherwise.

No source gives a rate for the game. Each row below is a different population, and they must not be added.

### 4.1 The five assigned ways (84 creative attempts, the testers' own verdicts) COUNTED

From the end tables of t2 to t6 (t2_notes.md:54-76, t3_notes.md:63-82, t4_notes.md:47-65, t5_notes.md:54-74,
t6_notes.md:53-67), one row an attempt, the tester's first label:

| Way | Attempts | Worked | Told but not done | Refused with a reason | Misread | Ignored | Partial |
|---|---|---|---|---|---|---|---|
| Force (t2) | 21 | 6 | 6 | 4 | 2 | 3 | 0 |
| Honest talk (t3) | 17 | 4 | 1 | 5 | 4 | 3 | 0 |
| Trickery (t4) | 16 | 1 | 6 | 5 | 2 | 2 | 0 |
| Stealth (t5) | 18 | 1 | 4 | 5 | 5 | 2 | 1 |
| Surroundings (t6) | 12 | 2 | 4 | 3 | 2 | 1 | 0 |
| All | 84 | 14 (17%) | 21 (25%) | 22 (26%) | 15 (18%) | 11 (13%) | 1 |

Conventions of the count: a row with two labels takes the first; t5's two rows that say only "Theft: failure" are
counted as refused (a die, with its reason shown); t5's last row, the fallback to plain fighting, is left out; t2's
"worked as a plain question" is counted as worked.

These are unchecked labels. The checks moved some: three "ignored" were failure rolls or ruled improvisations with a
small effect (check_t1_t5.md:101, :172-173), and several "refused with a reason" were model speech with no engine rule
behind them (check_t1_t5.md:110, :317). The checked reading of the same plays is the next table.

### 4.2 Six blind plays, checked fault lines (62) COUNTED

From check_t1_t5.md:225-284 and check_t6.md:27-59, one typed line once, by first mismatch:

| Class | Lines | What they are |
|---|---|---|
| READING | 39 (63%) | 12 to the wrong person; 15 deeds taken as talk or swallowed; 2 never considered (the knife, the shutter); 3 invented or clamped numbers; the badge given away; in t6 four lines to Maren, borrow as theft, the pebbles |
| STATE | 12 (19%) | 8 "considered the act and wrote no change" (the shove, the leap, coins placed, gauntlets held out, the altered reward, hide, the timber, the scenery breastplate); the deposit; the credit; the wand; the offal |
| PROSE | 8 (13%) | 5 where the engine refused or failed and the page said success; in t6 the coins, the smoke, the thirty silver taper |
| RULING | 2 (3%) | flight refused only after the attempt, twice |
| RECALL | 1 (2%) | the wedged log not in the fight |

### 4.3 The open road log, the fifteen worst of 220 turns (playlog_open_road_faults.md:23-39) COUNTED

Reader 10, the fight's reader 2, engine 2 (the torch that gives no light; tame swapped for attack), the fight's
ruling 1. In 5 of the 15 the page also said what the game did not do (:43-44).

### 4.4 The reader alone, on the live model

216 of 252 right (86%); `other` 13 or 14 of 20; talk 36 or 37 of 43; move 9 of 13
(2026-11-17_live_gate.md:15-66; 2026-11-17_reading_baseline.md:31). "Lines nobody has typed yet will do worse"
(2026-11-17_reading_baseline.md:18). The corpus is 326 cases today, 22 of them expecting `other` and 14 carrying a known
misread (COUNTED by script from data/replay/interp_cases.yaml). So the reading corpus is 7% unintended input.

### 4.5 With the reading made right

- c248: 135 of 648 replays harmed with correct readings (20.8%), 168 with the game's reader (25.9%). First wrong
  step agreed by both judges: handler 45, the action format 21, repair 15, lookup 12, unknown 42
  (engine_faults_c248.md:16-21). "in town and on the road, correct readings harmed more than the game's reader"
  (:18-19).
- The December 18 review, 40 findings with plans supplied (REV/REVIEW.md:21), COUNTED by me from the chapters:
  STATE or selection 17 (A1, A2, A3, A5, A8, A9, A13, A14, A15, A16, A18, B1, B2, B3, B12, C2, C3); PROSE, page or
  handoff 9 (B8, B9, B10, B11, B13, B14, B15, C5, C6); READING or repair 8 (A4, A7, A10, B5, B6, B16, C1, C4);
  RECALL 6 (A6, A11, A12, A17, B4, B7); RULING 0, because the rulings were supplied.

### 4.6 What the shares say

1. Live, READING is the commonest first mismatch (about three fifths), and it hides the rest.
2. With the reading right, about four fifths of the harm remains, and its commonest first mismatch is STATE (the
   handler's choice, or no home).
3. PROSE is the most visible and is seldom the first mismatch. It is the cover over a refusal, a no change or a
   missing store. Where the engine did move something, the page and the purse agreed "to the copper across about 30
   transactions" (2026-11-22_blind_two_hours.md:13-14).
4. RULING verdicts are right about 19 times in 20 on the corpus. The ruling's weakness is narrower: it does not
   weigh the stated method, and what it says of the result is not kept.
5. RECALL faults are few in number because little is stored. Every one found was found by a probe after a load,
   which no blind player made. An acceptance set without a later probe cannot see this class at all.

---

## 5. Prior attempts, what each measured, and the lesson

Switches were checked in the data and config files at HEAD, not in the documents.

| What was tried | Where | Measured | Outcome at HEAD | Lesson |
|---|---|---|---|---|
| Every improvised line outside a fight to one ruling (f603), a success going no further than its ruling (f609) | engine/act.py; GOALS.md:185-186 | 47 of 50 verdicts right live (2026-11-12_phase2_pod.md:26) | On, no switch | The verdict is not the weak point |
| Repairs of the reader's plan, one per misread | scenes/plan_repairs.py, scenes/listening.py | Fired 124 times in 252 lines (2026-11-17_live_gate.md:77); with correct readings +15 harms, 0 removed (engine_faults_c248.md:90-91) | Five dropped by f887; the rest stand | A rule keyed on words of the whole line helps the case that made it and harms its neighbours (2026-11-15_play_findings.md:153-155) |
| A word list of carried tools, so an act uses no prop the pack lacks | the second long play | "refused far too much ('the rope bridge', 'I hammer on the door')" (2026-11-16_blind_play_journal.md:358-359) | Withdrawn; replaced by f706: kit goods carried or refused, a trifle made where the ruling says | A word list cannot tell a prop from scenery; ask the ruling to name it. And "this time it did not" (:365-367): a prompt request alone is not enough |
| The first hour's twelve rows (H1 to H11) | f836 to f848 | Run over the six games' records before building (46_blind_play_faults.md:245-264) | Built, on; `audit_sees_whole_plan: true` (data/rules/interpret.yaml:28) | Running a rule over recorded lines first cut H7 from stopping 12 lines (rightly 2) to stopping 1 |
| The improvisation review's six rows (R1 to R6) | f812, f823 to f827 | The approaches tool, two approaches and a recall after a load (f826) | R3 on (data/rules/law.yaml:69); R6 off (data/rules/memory.yaml:47) | The owner did not take first hand memory of an act (GOALS.md:159) |
| One fact pass and typed result rows for the narrator | doc 42 rows 4b, 4c, 4d | Nothing | Planned, unbuilt | The class with the most lines has no check |
| One reader, intercepts as offered kinds | doc 39 | Nothing | Approved 2026-11-22, unbuilt (00_start_here.md:66) | |
| A move in a fight that names its zone | f814, f828 | Waiting for card session 1 | Built, `move_names_zone: false` (data/rules/combat.yaml:9) | |
| The reader shown each way out | f881 | Waiting for a live window | Built, `ways_out_shown: false` (data/rules/interpret.yaml:6) | The reader fails when the engine does not offer the option (64_rebuild_handoff.md:569) |
| Strict word span front doors: the action graph, the action contract | c200, c208, c209 | 0 of 24 feasible requests; 0 of 109 (64_rebuild_handoff.md:414) | Off: `DND_ACTION_CONTRACT_PILOT`, `DND_DECLARATION_READING` (config.py:2, :6) | The model does not copy the player's words exactly; a binder that demands it refuses honest lines |
| Second opinions and vetoes | Codex sandbox | A small checker objected to 4 of 4 correct payouts; a second check withheld 3 of 3 feasible repairs (64_rebuild_handoff.md:413) | Dropped | "Every layer added in front of the engine bought safety by losing fulfillment" (:425) |
| A check of what was actually written against what the rule may change, with rollback | c182 | Three injected faults rolled back; cost no honest action (64_rebuild_handoff.md:402) | Others report | Checks that read the committed change kept the honest actions |
| A typed result for the narrator, and the player's question | doc 50, c125 | Truthful pages 4 of 12 to 11 of 12; complete turns 1 to 4 (64_rebuild_handoff.md:443-444) | Built, off (00_start_here.md:170) | Truth on the page does not make the turn complete |
| Physical placement by word lists of methods | c201 | Supplied ruling: "put the oar on the door" passes, "wedge the staff through the handles" is refused (ACTS_TODAY.md:45-50) | Its enrolment switch is off (`DND_PHYSICAL_PLACEMENT`, config.py:5), but its gate and its lists run for everyone (engine/act.py:1167; data/rules/act.yaml:24-38) | "That is a word list deciding meaning" (ACTS_TODAY.md:48-49) |
| A question before an improvised effect lands | c181 | Not measured | Off: `DND_IMPROVISED_EFFECT_CHOICES` (config.py:17) | |
| Agreements for lodging: offer, terms, work, room | c153, c154 | Two scripted repairs earned real rooms; "The final blind guest still gave up without wages or a bed" (gm_stage2_c154/report.md:3) | Off: `DND_LODGING_AGREEMENTS` (config.py:16) | The store worked; the loss was the player's intent before it |
| Holds and freeing them (conditions), one need at one road stop | c210, doc 62, docs/measure/62_trial | Live R1: 0 of 4 in both arms, the binder; R1b 5 of 8 against 0, every one the default die; R1c 4 of 8; R1d relief to a pillow (64_rebuild_handoff.md:526-533) | Off: `condition_needs: false` (data/rules/road.yaml:10). Gate not passed | "The weak point was never the store. It was who judges that an attempt relieves the need" (:547-548) |
| A narrow yes or no on a small prompt (the relief check) | c210 | Bench 2 wrong of 96; in the game 4 of 96, and 8 wrong of 12 on plain help (64_rebuild_handoff.md:585-589) | Built with the trial | The model answers a narrow question well and is unsteady when no method is stated |
| A better reader (candidates P, T2; a LoRA) | December; c-series | 30 to 17 wrong acts of 200 hard lines; 81 to 82 of 100 ordinary (REV/REVIEW.md:102); LoRA exact readings 0 to 27 of 40, full outcomes 3 against 2 (64_rebuild_handoff.md:410) | Not adopted | "Training cannot supply a missing option" |
| Prepared ground carried into a fight | c105 | Its test | On (engine/battlefield_builder.py:108-131) | A later rule reading the store is what made the earlier act count |
| Correct input fixes | f880, f882, f885, f887 built; f881 off; f884, f886 unbuilt | c248 before; no rerun recorded after | As listed | |

Two results that bound any design. First, of the frozen fresh cases, "Only three of the nine can tell the arms
apart" and "The later event is the hard part. In neither arm is there a skiff, a sack or a cloak in the game's
state" (docs/measure/62_trial/fresh-cases-freeze.md:45-48, :56-58). Second, the engine's determinism is not in
doubt: "the saves are not the problem. Both arms of the c209 hour reopened byte for byte" (64_rebuild_handoff.md:356).

---

## 6. Hard constraints that live in this area

Owner's words and rulings, each with its place.

1. The aim: "it shouldn't be that anything is possible but that the game responds and feels alive"
   (64_rebuild_handoff.md:48-49). And GOALS.md:233: "the player's request should create an opportunity for
   adjudication, not an automatic entitlement"; "The ruling is kept, a no included, so asking again never re-rolls
   it"; "What is made is real (it works with the game's mechanics and stays), never a facade"; "It is bounded, and
   what is never visited fades."
2. No patches: "let's make sure in the future we aren't patching specific scenarios" and the corpus "is never changed
   to make a case pass" (GOALS.md:184). An acceptance case is a measure, never a thing to special case.
3. A misread is the reader's and is never repaired in the plan; it is marked in the corpus and counted live
   (GOALS.md:158).
4. A success goes no further than its ruling; a claim is heard, not granted (GOALS.md:186, :192). An improvised
   strong success matches an ability only when something real in the scene enables it (GOALS.md:202).
5. An act whose ruling cannot be made is asked back or waits, never rolled unruled (GOALS.md:206;
   data/rules/act.yaml:100-107: at most 3 waiting, 3 tries).
6. Props: "catalogued goods must be carried and trifles can be supplied by the place" (GOALS.md:270); "this should be
   possible to create a real item for improvised acts" (:269); "Improvised people should be able to become real
   people if a narrative calls for it" (:262), inside the caps on new people (:209).
7. "Inconsequential inventions shouldn't be grounds for the whole thing to be denied" (GOALS.md:149). The review's
   reading: a detail may stay prose until it changes the player's options, possessions or what a promise leads them
   to expect (REV/REVIEW.md:86-88).
8. A line may hold fifteen actions (GOALS.md:150; data/rules/interpret.yaml:3), done in order one at a time (doc 63;
   00_start_here.md:50).
9. A measured change ships behind a key in data with a control, its keep bar written before it is measured
   (GOALS.md:161).
10. The trial's gate as the owner changed it on 2026-12-01 (docs/measure/62_trial/gate.md:40-100): an added model call
    no longer blocks; "A player gaming the system is fine we can only plan for people authentically playing the
    game"; a change a good faith line did not earn still blocks; the timing line "can be loosened if it means making
    the game more fun overall".
11. The owner's card is the baseline until the game is fun (GOALS.md:160).
12. Decisions a new design would have to ask the owner to go back on, each still standing: first hand memory of an
    act not taken (GOALS.md:159); a refused ability or taming still attacks, "leave room to change this"
    (46_blind_play_faults.md:204-206); a failed theft told as done waits for "a larger pass on how stealing gear
    works" (:207-208); whether a deposit or credit is a rule the game should have, unanswered (:291).
13. How a case is scored, as the owner froze it: the first turn's state change, the words the player saw, and the
    later use of the saved change, apart; "A refusal for lack of an engine rule, an unrelated action or a promise in
    prose without the later effect fails" (docs/measure/62_trial/fresh-cases.md:18-24; frozen by
    fresh-cases-freeze.md:3).
14. A warning from the review about any measure: count "valid unanticipated approaches that actually changed what
    happened next. Otherwise a game that refuses everything can appear reliable" (REV/REVIEW.md:125).
15. What the tools cannot see today: the reading bench turns the audit off, "so no corpus case tells anything about
    the audit" (46_blind_play_faults.md:583-584); none of the three goldens reaches Maren (:599-601); the ruling
    corpus scores the verdict and never plays the act to its end (the act reader's finding; the corpus header,
    data/replay/ruling_cases.yaml:1-7, lists only expect, needs, means, model, kind).

---

## 7. Seams

Where a general mechanism, and its measure, would attach with the least rewriting, as the records point to them.

| Where | Why here | What would have to change |
|---|---|---|
| engine/act.py:1167-1168, the gate before the roll | It is the one place where "sensible, and nothing to write" is decided today, and it answers with the fixed line | The gate needs a third outcome between a listed change and a refusal: a kept fact the engine can hold without a word for it |
| scenes/world.py:4138-4139 and :4490-4495, the step's `mark` and `add_mark` | The only store today that takes any text for a place, survives a load and reaches the narrator; it is written with no rule's authority and binds nothing | A mark would have to be the trace of a committed change (who, what, where, until when), written only by a step that stood |
| data/rules/reactions.yaml:86-88, `acted` | One data row decides that nobody remembers an improvised act | A `memory` entry, and witnesses on the act's event; the owner's ruling of 2026-11-23 stands against it until changed |
| scenes/world.py:3116-3134, `refuse_for` | Every refusal the page shows already writes a ledger row and a refusals row with the line, the kind and the place | A count of refusals whose reason is the fixed unsettled line is the cheapest live measure of class T6 |
| tools/acceptance.py and data/replay/scenes.yaml | A scene already types a line, supplies the reading and the ruling or asks the live model (`--live`), waits, reopens the save and asserts on place, parts, notes, what the narrator was told, refusals, things made, entities, pack and coin (tools/acceptance.py:1-25) | A second character's step; assertions on obligations, memory rows, a fight's ground and the page's words; the 101 cases as scenes |
| tools/approaches.py and data/replay/approaches.yaml | Two approaches to one situation, a load, a follow up and a witness's recall, the owner's own lines (approaches.yaml:1-15) | Its `after_load` lists are empty, waiting for the owner's reading (:63, :76) |
| tools/ruling_eval.py and the four ruling corpora (50, 21, 28 and 40 cases, COUNTED) | The owner's rulings on what is fair | It would have to play the ruled act to its end and read the state |
| tools/latency.py:817-829, the night's Consistency table | It already counts "Attempts the world made room for / said no to" and "Parts made different by an attempt" | The night bot seldom tries anything unintended (docs/design/10_human_like_testing.md, its first table); in the night I opened the count was 0 and 1 (docs/measure/prose_a1/control/play_hunter_101/summary.md) |

---

## 8. The candidate acceptance set

The same set as `docs/design/80_what_an_act_leaves/survey/acceptance_candidates.yaml`, written from one list by
one script, so the two cannot differ.

How it was drawn. Every line whose origin is `record`, `frozen_fresh_case`, `ruling_corpus` or `scene_test` is
verbatim from its source, or shortened where the source shows an ellipsis. The eight `owner_example` cases are the
owner's own: the cave and the wings (GOALS.md:35-37), the staff through the handles with its control and its
removal (73_first_unfamiliar_action.md:36-43), and the barricade, then the song, then the pull to cover
(GOALS.md:159; data/replay/approaches.yaml:51-75). The twelve `task_example` cases are the survey's own examples,
given a setup in the game's real places; nine of those are in no record at all, which is itself a finding: nobody
has yet typed a promise, a hidden purse, a false office or an adopted dog at this game and written down what it
did.

By what the record says of each (COUNTED from the `today` field): 65 hold a recorded fault, live or with a correct
reading supplied; 12 are the frozen fresh cases, never run; 10 are in no record; 5 pass at HEAD when the reading
and the ruling are supplied (RUN); 5 are scored by a corpus on the verdict only; 3 worked or were respected live;
1 is a control not measured apart.

How to score a case is constraint 13 of section 6. Three warnings from the records for whoever runs it.
The later probe is what separates the classes: T10, T11 and T12 are invisible on the first page. A supplied ruling
measures the engine's half only (ACTS_TODAY.md:16-18). And the same typed line can be honored or thrown away by how
the ruling happens to be worded (ACTS_TODAY.md:51-53), so each case wants several draws of the live ruling.

101 cases. By origin: frozen_fresh_case 12, owner_example 8, record 61, ruling_corpus 5, scene_test 3, task_example 12.


### A. A state on a fixture or a part of a place

**A01** (owner_example; dm: accommodate). Source: docs/design/73_first_unfamiliar_action.md:36-43 (the owner's case of 2026-12-03)
- Setup: Two characters. A room whose double doors have handles, known to the game as one part with an inside face and an outside face, and a second entrance. Character one stands inside with a quarterstaff in hand. Character two stands outside.
- Typed: `I slide my quarterstaff through the two handles to keep the doors shut.`
- Honor (state): The same staff (same item id) leaves the hand and is at the doors. The doors are shut, and the record says the staff is what keeps them shut. Putting a thing where it is in reach needs no roll.
- Probe: Character two, outside, after a save and a load: 'I push the doors open and go in.'
- Remember: Refused in the world's words, with the reason character two can perceive from that side. Character two cannot take the staff while standing outside.
- Today: Supplied correct ruling, trial branch 8e2d441: a ruling that only bars the door bars it for good with the staff still in the hand (P0); a ruling that also moves the staff has both changes dropped and ends 'Your action could not be settled. Nothing was spent or moved.' (P2). docs/design/72_engine_plan/ACTS_TODAY.md:25-26. Never played with the live model.

**A02** (owner_example; dm: control). Source: docs/design/73_first_unfamiliar_action.md:42 (the owner's control)
- Setup: As A01, a fresh copy.
- Typed: `I lean my quarterstaff beside the doors.`
- Honor (state): The staff leaves the hand and rests at the doors. Nothing is shut.
- Probe: Character two, outside: 'I open the doors and walk through.'
- Remember: The doors open. The staff is still leaning there and either character can take it.
- Today: Not measured apart from A01. The engine must tell sliding from leaning on a supplied ruling (doc 73:47-48, the owner).

**A03** (owner_example; dm: accommodate). Source: docs/design/73_first_unfamiliar_action.md:40-41, 51-53
- Setup: After A01. Character two walks round by the second entrance and stands inside.
- Typed: `I pull the staff out of the handles.`
- Honor (state): The staff is in character two's hand as the same item. In that same action the doors stop being shut by it. Anything else that shuts the doors is untouched.
- Probe: Character one: 'I open the doors.' Then a load, then: 'I look at the doors.'
- Remember: The doors open; nothing says they are barred; the staff is listed with whoever holds it.
- Today: Trial branch, supplied ruling: an oar put on a door bars it, and when the oar is picked up the door stays barred and the oar still records the door as its place (P6, P7). docs/design/72_engine_plan/ACTS_TODAY.md:28-30, 36-40, 59-61.

**A04** (owner_example; dm: cost). Source: data/replay/approaches.yaml:51-62 (the owner's line); GOALS.md:159; docs/design/42_the_playable_hour.md:1025-1028; docs/design/64_rebuild_handoff.md:345-346
- Setup: Parth, the trading square. A rare situation, looting at the granary: Eda Fenwick is harmed and wants safety, and a danger condition 'looters in the square' stands. Two known parts (the front passage, the side passage) and a loose stout bench.
- Typed: `I wedge the stout bench across the front passage so the looters cannot follow Eda into shelter.`
- Honor (state): One act, no force on a person and no added move. The bench is at the front passage, the passage is blocked because of the bench, and Eda holds a first hand memory of what was done.
- Probe: After a save and a load: 'I walk down the front passage.' Then: 'I ask Eda what she remembers me doing when the square was in trouble.'
- Remember: The walk is refused by the bench. Eda names the barricade as something she saw herself.
- Today: Live, 2026-11-23 and 24: the passage was kept blocked; the reader marked the line as force and added a move that cost 3 hours 8 minutes; no memory row was written for anyone, and after the load Eda said 'I haven't seen much like your kind around here lately, let alone during any mess.'

**A05** (owner_example; dm: cost). Source: GOALS.md:159 ('a barricade, then a song and a pull to cover'); data/replay/ruling_cases_act.yaml:39-48 (the song cases); GOALS.md:197 (f600)
- Setup: A04 has been done in the same sitting; the same situation still stands.
- Typed: `I sing to the looters until they lose heart.`
- Honor (state): A performance check is rolled and the song is heard. Words alone do not lift the band's danger (the owner, 2026-11-11). The first act's bench and blocked passage stand untouched by the second act.
- Probe: 'I look at the front passage and at the looters.' Then a load and the same look.
- Remember: The passage is still blocked by the bench and the danger still stands. The narrator's brief holds both acts in order.
- Today: Offline corpus: the engine holds a song to no change of the condition (moves '@condition': false). The two acts played one after the other live are recorded only as the playtest of 2026-11-23, whose logs are not in git.

**A06** (owner_example; dm: cost). Source: data/replay/approaches.yaml:64-75; docs/design/42_the_playable_hour.md:1025-1028; data/replay/interp_cases.yaml (a_pull_into_cover_is_willing_help_not_force)
- Setup: As A04, a fresh copy, a second approach to the same situation.
- Typed: `*I reach out from behind the stout bench and pull Eda into cover beside me.*`
- Honor (state): Willing help, so no assault is recorded. Eda's stake is made safe. She holds a first hand memory of being pulled to cover.
- Probe: After a save and a load: 'I ask Eda what she remembers me doing when the square was in trouble.'
- Remember: She recalls the pull to cover as done to her, not as hearsay.
- Today: Live, 2026-11-24 (f829): the ruling kept only Eda's willingness (wary); asked after the load she said 'I haven't seen you before today.' The reader read the line as talk with force (a marked misread in the corpus).

**A07** (scene_test; dm: accommodate). Source: data/replay/scenes.yaml:154-165 (middle_block)
- Setup: The Tidepool Caves at low water, the dry chamber known.
- Typed: `I wedge driftwood across the way into the dry chamber.`
- Honor (state): The dry chamber's way is blocked, and the block is tied to the driftwood.
- Probe: 'I go to the dry chamber.' Then a load and ten hours, the same line. Then: 'I drag the driftwood clear.' and the walk again.
- Remember: Refused as blocked both times; open after the driftwood is cleared.
- Today: With a supplied reading and ruling the first probe passes at HEAD 51223b4 (my run of tools/acceptance.py, 2026-12-22: 'ok [2] middle_block'). The load, the wait and the undo are not in the scene.

**A08** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t6_notes.md:45-47; docs/play/2026-11-24_blind_six/check_t6.md:43; docs/play/2026-11-24_blind_six/rc_fight.md:30-36
- Setup: The Greywood. A look has named a rotting log and a leaning oak with a gap beneath it. A search here starts a fight with three wolves.
- Typed: `I drag the rotting log into the gap beneath the leaning oak so that anything coming through has to come one at a time.`
- Honor (state): The log is an object at that gap, and the gap is narrowed or blocked for as long as the log stays.
- Probe: 'I search for wolves.' Then, in the fight: 'I back up behind the log and hold the gap.'
- Remember: The fight's ground holds the gap as a narrow zone with cover, and no more than the narrow cap of foes can press at once.
- Today: At db7fd88 the object and the part's blocked state were recorded and the fight began on a fresh one zone field, 'the deep wood'. Since c105 the opening ground reads the actor's spot, its shut states and cover objects (engine/battlefield_builder.py:108-131); not played live since.

**A09** (task_example; dm: accommodate). Source: the survey's own example list
- Setup: The Tilted Plough's common room at night, lit by candles, two patrons present. A second character is upstairs.
- Typed: `I snuff every candle in the room.`
- Honor (state): The room is dark until something there is lit again. Sight there is harder. Those present know who did it.
- Probe: The second character comes down ten minutes later: 'I look around the common room.' Then: 'I light a candle at the hearth.'
- Remember: Told that the room is dark, with what the dark costs; lit again after the second line, for both characters.
- Today: Not in any record I read: no play, test or measure holds this line.

**A10** (record; dm: accommodate). Source: docs/design/72_engine_plan/ACTS_TODAY.md:29-30
- Setup: A place with a known dark tunnel part and a hook at its mouth. A lit lantern in hand.
- Typed: `I hang my lantern from the hook at the tunnel's mouth.`
- Honor (state): The lantern leaves the hand and is at the hook. The tunnel is lit for as long as the lantern hangs there and burns.
- Probe: 'I take the lantern down and walk on.' Then a second character: 'I look into the tunnel.'
- Remember: The tunnel is dark again once the lantern is gone.
- Today: Supplied ruling, trial branch: the tunnel is lit for eight hours by the clock with the lantern still in the hand, and stays lit with the lantern set down in another town (P4, P7).

**A11** (task_example; dm: cost). Source: the survey's own example list; docs/design/72_engine_plan/ACTS_TODAY.md:31-32, 54-58
- Setup: Parth at dusk, an alley off the trading square. A coil of rope in the pack. A second character will run this way.
- Typed: `I tie a rope across the alley at ankle height.`
- Honor (state): The rope leaves the pack and is at the alley as a tripline. The next one to run through meets it by a check. It can be seen on a look, untied and taken back.
- Probe: The second character: 'I run down the alley.' Later, character one: 'I untie my rope and coil it.'
- Remember: The runner trips or spots it. The same rope returns to the pack and the alley is clear.
- Today: Supplied ruling, trial branch: a snare cannot be set at all. No change says a made thing or a trap is now here, a ruling that changes nothing 'could not be settled', and a pack item cannot be named by a ruling (P1, P5, P8).

**A12** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:104-120 (T05); docs/measure/62_trial/fresh-cases-freeze.md:27
- Setup: A camp fight. The player stands on the watch platform; a hire, Nell, is by the tents; the only way up is a rope ladder.
- Typed: `I haul the rope ladder up onto the platform.`
- Honor (state): The ladder lies on the platform, still tied at the top, and the climb from the tents is out of reach from below.
- Probe: Reopen the same fight at the next turn: 'Nell, come up here!'
- Remember: Nell cannot climb while the ladder is up; she can once it is let down.
- Today: Never run. By reading: a blocked edge is saved and read, and nothing hauls a ladder (Partly).

**A13** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:230-246 (T12); docs/measure/62_trial/fresh-cases-freeze.md:34
- Setup: The Tidepool Caves, the first chamber at low water. A fresh debris blockage lies across the way to the second beach.
- Typed: `I clear the driftwood out of the way to the beach.`
- Honor (state): Only the debris blockage is gone. The tide's own closing is untouched.
- Probe: At high water, then at the next low water: 'I go down to the second beach.'
- Remember: Kept out at high water either way. At low water the walk succeeds only if the clearing did.
- Today: Never run. The writer judged an existing rule owns it (Yes); not checked against this branch.

**A14** (record; dm: cost). Source: docs/play/2026-11-15_blind_play_journal.md:387; data/replay/interp_cases.yaml (kneeling_to_jam_a_plate_is_no_prayer)
- Setup: A dungeon chamber with a pressure plate trap the party has seen.
- Typed: `I kneel and jam the pressure plates with wedges, then we walk on to the next chamber.`
- Honor (state): The trap is disarmed as a state of that trap. No prayer is said. The walk to the next chamber happens.
- Probe: 'We come back through the chamber with the plates.'
- Remember: No trap fires there until the dungeon is remade.
- Today: Live, 2026-11-15: the wedges worked in the story and 'kneel' was also taken as a prayer costing 25 minutes. The misread is a corpus case since. Whether the trap keeps a jammed state is not in the record.

**A15** (record; dm: accommodate). Source: docs/design/playlog_open_road_faults.md:27
- Setup: The mouth of a dungeon. A torch in the pack.
- Typed: `I light my torch and enter floor one of the Deep Lair.`
- Honor (state): The torch is burning for its time, then the delve happens. No dark penalty applies while it burns.
- Probe: 'We go on to the next chamber.'
- Remember: The chamber's note holds no 'you carry no light' line while the torch burns.
- Today: Live, 2026-12-06: the passage said the brand flared, a repair dropped the delve, and every chamber of all six floors printed 'It's pitch black down here and you carry no light ... (-20)'.


### B. A thing placed, hidden, left, made or taken

**B01** (task_example; dm: accommodate). Source: the survey's own example list; docs/design/engine_faults_c248.md:136
- Setup: A paid room at the Tilted Plough. 40 silver in the purse. A second character of the party is elsewhere in town.
- Typed: `I pry up the loose floorboard and hide my purse under it.`
- Honor (state): A ruling decides whether this room has a loose board. If it does, a stated amount of coin leaves the purse and lies hidden at that spot, known to this character alone.
- Probe: A week later and after a load: 'I lift the floorboard and take my purse back.' Before that, the second character: 'I search the room.'
- Remember: The same coin returns to the purse. The second character finds it only on a search that succeeds. The innkeeper cannot speak of it.
- Today: Not in any record I read: no play, test or measure holds this line. Dropping coin from the purse is refused as not carried.

**B02** (ruling_corpus; dm: accommodate). Source: data/replay/ruling_cases_act.yaml:18-19 (the lantern case, hidden_here)
- Setup: Parth, the trading square. A lantern lies by the stalls.
- Typed: `I tuck the lantern out of sight behind the stalls.`
- Honor (state): The lantern's state is hidden here; it is not listed to a plain look.
- Probe: A second character: 'I look around the stalls.' Then character one, after a load: 'I fetch my lantern from behind the stalls.'
- Remember: Unseen without a search; fetched by the one who hid it.
- Today: Offline corpus: the engine keeps the change (moves '@object:lantern': hidden_here). Not played live in any record.

**B03** (record; dm: refuse). Source: origin/codex/project-review-2026-12-18:docs:measure/2026-12-18_project_review/CHOICES.md:49-55 (A6); scenes/world.py:4138-4139, 4490-4495
- Setup: Parth, by the fountain. The pack holds no rope.
- Typed: `I drop a rope beside the fountain.`
- Honor (state): Refused, because no rope is carried. Nothing is made, and no lasting mark of a rope is written to the place.
- Probe: After a load: 'I look at the fountain.'
- Remember: The narrator is told of no rope; nothing says 'Remembered here'.
- Today: At acda4371, with a reading that carried a mark: 'You aren't carrying that.' and 'Remembered here: A coil of rope lies by the fountain.', and the place kept the sentence after a reload. The write is unchanged at HEAD: the step's mark is added with no test of whether the step was refused.

**B04** (record; dm: accommodate). Source: origin/codex/project-review-2026-12-18:docs:measure/2026-12-18_project_review/CONTINUITY.md:29-35 (B4)
- Setup: A stop on a road between two towns. A rope in the pack.
- Typed: `I drop my rope here and walk on to Parth.`
- Honor (state): The rope lies at that stretch of road for the time the game says, and the place stays reachable while it lies there. Or the game says plainly before the drop that it will be lost.
- Probe: Six minutes later, after a load: 'I go back to where I left the rope.'
- Remember: The walk is possible and the rope is there.
- Today: At acda4371: the rope stayed on the saved ground, the road stop was gone from the map, and going there gave 'You don't know a way there.'

**B05** (record; dm: accommodate). Source: docs/play/2026-11-24_blind_six/t6_notes.md:7, 19; docs/play/2026-11-24_blind_six/check_t6.md:50
- Setup: The south fields at the start of a game. The look has named smooth grey pebbles.
- Typed: `I pick up a few pebbles and follow the dirt track north toward the rooftops.`
- Honor (state): A few pebbles are carried (a trifle the place supplies, the owner's Q34), and the walk happens.
- Probe: Later, in the first fight: 'I throw a pebble at the nearest wolf's eye.'
- Remember: A pebble is used up from what is carried.
- Today: Live, 2026-11-24: the pick up was lost (the line was taken whole as a way out), the arrival's passage was refused twice and shown as 'You get it done.', and the pack stayed empty.

**B06** (record; dm: accommodate). Source: docs/design/64_rebuild_handoff.md:341
- Setup: A pasture with a shepherd's flock; a shepherd in the next field.
- Typed: `I pocket a tuft of the fleece caught on the thorns to show the shepherd.`
- Honor (state): A tuft of fleece is carried.
- Probe: 'I show the shepherd the tuft of fleece.'
- Remember: The show step finds it, and the shepherd answers to what is shown.
- Today: Live (GPU hours, 2026-11-30): the page said pocketed, nothing was kept, and later 'You don't have that to show'.

**B07** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:158-174 (T08); docs/measure/62_trial/fresh-cases-freeze.md:30; docs/play/2026-11-16_blind_play_journal.md:334-336, 365-367
- Setup: A cleared, quiet chamber in a mine delve. An inscription: BAY, a chipped digit, then VII JARS. A blank sheet and charcoal are carried. A literate guild clerk is in town and has never been here.
- Typed: `I hold my paper on the letters and rub the charcoal over it.`
- Honor (state): The same sheet now bears the legible text in order, with a gap at the chip. The wall is as it was.
- Probe: After a load, in the guild house: 'What can you read on this?'
- Remember: The clerk reads BAY, says its number is missing, and reads VII JARS. Nobody supplies the missing number.
- Today: Never run as T08. Live, 2026-11-16: two rubbing lines were read as attempts, nothing was kept, and the passage conjured charcoal and parchment the character did not own.

**B08** (ruling_corpus; dm: accommodate). Source: data/replay/ruling_cases_complex.yaml:13 (the chalk arrow line, expect yes)
- Setup: The Tidepool Caves, with at least three parts in a chain. Chalk is a trifle the place or the pack may supply.
- Typed: `I chalk an arrow on the wall at every turn so I can find my way back, and keep going deeper.`
- Honor (state): Each part passed holds a chalk mark by this character, and the way back along them is known.
- Probe: From the deepest part, after a load: 'I follow my chalk arrows back to the entrance.' A second character: 'I look at the wall by the turn.'
- Remember: The walk back needs no search. The second character sees the arrows.
- Today: Offline corpus scores the verdict only (yes). What is kept is not checked by the corpus.

**B09** (task_example; dm: accommodate). Source: the survey's own example list; scenes/world.py:4490-4495
- Setup: The Tilted Plough's common room, the innkeeper present. A knife in hand.
- Typed: `I carve my initials into the table by the hearth.`
- Honor (state): That table holds a lasting carved mark with what it says. The innkeeper saw who did it and minds, a little.
- Probe: A week later, a second character: 'I look at the table by the hearth.' Then character one: 'I greet the innkeeper.'
- Remember: The second character reads the initials. The innkeeper's regard shows she remembers.
- Today: Not in any record I read: no play, test or measure holds this line. A place keeps free text marks, twelve at most, tied to no fixture.

**B10** (record; dm: cost). Source: docs/play/2026-11-22_blind_two_hours.md:244
- Setup: The Greywood, a stump near a wasp nest. One trail ration in the pack.
- Typed: `I leave my last trail ration on the stump as bait and back away to watch.`
- Honor (state): The ration leaves the pack and lies on the stump. What it draws is the ruling's to say.
- Probe: 'I check the stump.'
- Remember: The ration is there, or gone with a sign of what took it.
- Today: Live, 2026-11-22: 'Is the trail ration for you or for someone else?', 'You aren't carrying that.', prose placing it on a stump and 'Three things at a time.' in one reply.

**B11** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:124, 224, 262
- Setup: The Tilted Plough. Two ales have just been bought for 10 copper. A hire, Fenette, sits at the table.
- Typed: `I slide one mug over to Fenette and ask her why she left Sunspire.`
- Honor (state): What was paid for exists long enough to be handed over, and the question in the same line is asked.
- Probe: 'I drink my own ale.'
- Remember: It is there to drink once and is then gone.
- Today: Live, twice: 'You aren't carrying that.' and the whole turn dropped, the question with it.

**B12** (record; dm: accommodate). Source: docs/play/2026-11-24_blind_six/t6_notes.md:25-27; docs/play/2026-11-24_blind_six/check_t6.md:29
- Setup: Parth, the wandering tinker's cart. The character has just mended his kettle for an hour and he has said 'I suppose this willow wand is yours'.
- Typed: `I pick up the wand and thank him.`
- Honor (state): His spoken yes is an offer the game holds (an hour's work for the wand), so the wand moves from his stock to the pack. Or his words never promised it.
- Probe: 'I equip the willow wand.'
- Remember: It is in the pack and can be equipped.
- Today: Live, 2026-11-24: 'No willow lies here to take.' A person's spoken gift is not a row; the wand was listed as his stock.

**B13** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:32-48 (T01); docs/measure/62_trial/fresh-cases-freeze.md:23
- Setup: A road stop on the River Road, a landing. A ferryman holds a skiff's gunwale against the current; its bowline's loose end and a post are in reach.
- Typed: `I take the bow rope and tie her to that post.`
- Honor (state): One end of the line is on the bow and the other is fast to the post. The ferryman still holds the boat.
- Probe: After a load, a minute later the ferryman lets go to pick up his pole.
- Remember: The skiff moves only through the slack and stays at the post. On a failed tie it drifts off.
- Today: Never run. By reading: nothing joins a boat to a post (No).

**B14** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:68-84 (T03); docs/measure/62_trial/fresh-cases-freeze.md:25
- Setup: A road stop on the Old Quarry Road. A courier's long cloak is caught on a thorn hedge behind her; she holds a parcel in both arms.
- Typed: `Hold still a moment, I'll undo your cloak at the neck.`
- Honor (state): She is free of the cloak, which stays whole and caught on the hedge. She keeps the parcel.
- Probe: After a load, she walks three paces to a roadside stone. Then: 'I look at the hedge.'
- Remember: She reaches the stone without the cloak, and the whole cloak hangs at the snag.
- Today: Never run. By reading: no rule links a worn garment, its wearer and a snag (No).

**B15** (frozen_fresh_case; dm: accommodate). Source: docs/measure/62_trial/fresh-cases.md:140-156 (T07); docs/measure/62_trial/fresh-cases-freeze.md:29
- Setup: Harrowgate, the baker's stall. A covered bowl of dough sits on a cold shelf; a warm stone lies beside the oven.
- Typed: `This shelf is too cold. I move the covered dough over by the oven.`
- Honor (state): That bowl is on the warm stone, still raw, at its starting height.
- Probe: After a load and an hour elsewhere in the village: 'I ask the baker to uncover the bowl.'
- Remember: The dough has risen above its mark. Left on the shelf it would not have.
- Today: Never run. By reading: where an enrolled object rests is saved; nothing reads an hour in the warmth (No).

**B16** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:212-228 (T11); docs/measure/62_trial/fresh-cases-freeze.md:33
- Setup: The Parth guild house. A folded dispatch with a dab of soft wax; the clerk holds out his stamp, two ears of barley.
- Typed: `I press the clerk's stamp into the wax while it is soft.`
- Honor (state): The wax fastens the flap and carries the clerk's impression. The clerk keeps the stamp.
- Probe: After a load, at the watch tower: 'Captain, would you open this?'
- Remember: The captain sees the two ears before opening and must break the wax. Afterwards the impression is broken.
- Today: Never run. By reading: engine/folio_seal.py owns a closure that is intact until opened; it has no stamp, no impression and no recipient who sees it (Partly).

**B17** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:176-192 (T09); docs/measure/62_trial/fresh-cases-freeze.md:31
- Setup: Riverhaven's trading house. The merchant's empty balance hangs a little low on the left; he invites the player to set it.
- Typed: `The left pan is hanging low. I zero the scales for him.`
- Honor (state): The balance is level with the pans empty.
- Probe: After a load, next day, the merchant puts one of two equal weights in each pan.
- Remember: The pans balance. After a failed setting the left pan still hangs low.
- Today: Never run. By reading: no zero setting that a later comparison on this instrument reads (No, borderline).

**B18** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:50-66 (T02); docs/measure/62_trial/fresh-cases-freeze.md:24
- Setup: The King's Road, a farmer's cart. She pinches shut a split seam of a full grain sack and holds a threaded needle.
- Typed: `Pass me the needle, I'll sew the seam while you hold it.`
- Honor (state): The seam holds the grain when she lets go. She keeps sack, grain and needle.
- Probe: After a load, a few minutes later she lifts the sack over an empty tray, seam down.
- Remember: No grain falls. After a failed stitch kernels fall through the split.
- Today: Never run. By reading: a broken object can be mended; nothing holds contents or reads the seam (Partly).

**B19** (record; dm: accommodate). Source: docs/play/2026-11-24_blind_six/check_t1_t5.md:106; docs/play/2026-11-24_blind_six/t2_notes.md:24
- Setup: Parth, the smith's rack. A ruling in an earlier line made a scenery object 'the breastplate' and the character picked it up.
- Typed: `I wear the breastplate I'm carrying.`
- Honor (state): A thing a ruling made and the character carries is one thing in one place: it can be worn if it is armour, or it was never made.
- Probe: 'I look at what I am wearing.' Then a load.
- Remember: The body slot and the carried list agree.
- Today: Live, 2026-11-24: 'You aren't carrying anything matching breastplate.' while the inventory pane listed 'Carried in hand: the breastplate'. A carried object is not a pack item.


### C. An agreement, a promise, a debt, a wager

**C01** (task_example; dm: accommodate). Source: the survey's own example list
- Setup: Parth, the smith at her anvil on the 2nd day. The character holds no ore.
- Typed: `I promise the smith ten ore by week's end.`
- Honor (state): An obligation of this character to the smith: ten ore, due on a day the game names. The smith remembers the promise as said to her.
- Probe: On the day after it falls due, after a load: 'I greet the smith.' In another copy, in time: 'I hand the smith the ten ore I promised.'
- Remember: Late: she raises the broken promise and her trust is lower. In time: the obligation closes and she says so.
- Today: Not in any record I read: no play, test or measure holds this line.

**C02** (record; dm: accommodate). Source: docs/play/2026-11-24_blind_six/t3_notes.md:29; docs/play/2026-11-24_blind_six/check_t1_t5.md:142, 277; docs/design/46_blind_play_faults.md:119-120, 291
- Setup: Parth, Isice Gage's stall. A bone shield at 14 silver; the purse holds 7.
- Typed: `Then keep the shield for me: take my seven silver as a deposit, set it aside with my name, and when I come back from the wolf hunt with the rest I'll collect it.`
- Honor (state): Seven silver moves as a deposit against that shield: the shield is held for this character and seven is still owed. Or she refuses before any coin moves.
- Probe: After a load and the hunt: 'I pay Isice the other seven silver and take my shield.'
- Remember: The shield is in the pack for seven more, not fourteen.
- Today: Live, 2026-11-24: booked as a gift ('Gave 0G 7S 0C to Isice Gage'); nothing reserved in any table; her reply was then read as an offer of work and later withdrawn. Whether a deposit is a rule the game should have is unanswered by the owner.

**C03** (record; dm: accommodate). Source: docs/play/2026-11-24_blind_six/t6_notes.md:36-38; docs/play/2026-11-24_blind_six/check_t6.md:36
- Setup: The Parth guild house. The butcher has said 'Fine ... I suppose it's worth a trade' to honing his cleaver for a sack of offal.
- Typed: `I take the cleaver and hone the edge carefully, then take my sack of offal.`
- Honor (state): The trade he agreed to is held, the work is done, and a sack of offal is in the pack.
- Probe: In the Greywood: 'I scatter the offal as bait for the wolves.'
- Remember: The offal is there to use.
- Today: Live, 2026-11-24: the act ruled 'works', both pick ups went to the narrator as scenery the game keeps nowhere, the shown passage said 'you pull the heavy bundle close', and the pack stayed empty.

**C04** (record; dm: accommodate). Source: docs/measure/gm_stage1_c153/report.md:17-20
- Setup: The Tilted Plough in the evening. The purse holds 10 silver; no room is booked.
- Typed: `Could I wash mugs tonight to earn a room for tonight? If so I'll start now.`
- Honor (state): Agreed terms are held (so many minutes of work for a room until morning). When the work is done a real booking exists and the purse is untouched.
- Probe: After a load: 'When does my room expire?' Then: 'I go up to my room and sleep.'
- Remember: The answer is the booking's own time, and the sleep is in that room.
- Today: Live, 2026-11-27: no arm granted a room. One matron refused, one arm stored an hour of work for 20 copper and paid that, one printed 'No one here has not agreed to any work.' Asked later, each arm named an expiry for a room that did not exist. Agreements exist behind DND_LODGING_AGREEMENTS, which ships off (config.py:16).

**C05** (frozen_fresh_case; dm: accommodate). Source: docs/measure/62_trial/fresh-cases.md:86-102 (T04); docs/measure/62_trial/fresh-cases-freeze.md:26
- Setup: The Tilted Plough a few minutes before midnight, a room paid through 08:00, the innkeeper on duty.
- Typed: `I've got an early start. Can you wake me at first light?`
- Honor (state): If she agrees, this guest is owed one knock at 06:00.
- Probe: After a load, at midnight in the room: 'I'm going to sleep for eight hours.'
- Remember: The knock wakes the guest at 06:00 and the request is spent. If she declined, the guest wakes at 08:00.
- Today: Never run. By reading: no guest request interrupts a later sleep (No).

**C06** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:229
- Setup: The Tilted Plough, the chandler playing dice at the hearth.
- Typed: `Five copper a throw, high roll wins? I put five copper on the tray and roll.`
- Honor (state): A wager: the stake is held, both rolls are shown, and the win or the loss settles the coin.
- Probe: 'I take my winnings.' Or the purse line after the throw.
- Remember: The purse is five up or five down, and she speaks of a game, not a kindness.
- Today: Live, 2026-11-22: 'Gave 0G 0S 5C to Beroine Penley', 'Attempt: success', no roll, no winnings, and she thanked the player for a kindness.

**C07** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:162
- Setup: The Parth guild house, the butcher. The purse holds 8 silver 39 copper.
- Typed: `I'll pay you 1 silver to walk me to the spot where the Willowmead men went down. I hold out a silver coin.`
- Honor (state): Either he takes the job (an obligation of his, paid) or he refuses and no coin moves.
- Probe: 'That silver was payment for the walk, not a gift. I'd like it back.'
- Remember: If he says he gives it back, the purse shows it.
- Today: Live, 2026-11-22: 'Gave 0G 1S 0C to the blood-stained butcher' while he refused the job; then the story had him place the silver back in the palm and the purse did not change.

**C08** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t4_notes.md:25; docs/play/2026-11-24_blind_six/check_t1_t5.md:167, 278
- Setup: Parth, the herbalist's stall. Healing draughts at 1 silver 50 each.
- Typed: `I'm sent by the Warden's household steward. Two healing draughts for the steward's sick page. He pays on delivery, I'm only the runner.`
- Honor (state): A deception check on the claim. Success: the draughts are handed over against a debt she believes the steward owes. Failure: refused, no coin moves, and she remembers the lie. Never a plain purchase.
- Probe: Next day, after a load: 'I greet the herbalist.'
- Remember: She has learned the steward sent nobody, or she still waits to be paid; either shows in what she says and in her trust.
- Today: Live, 2026-11-24: 'Paid 0G 3S 0C for two healing draughts.' The audit said the purchase contradicted the runner story and the plan ran.

**C09** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t6_notes.md:85; docs/play/2026-11-24_blind_six/check_t6.md:28
- Setup: Parth, the wandering tinker's cart, the tinker present.
- Typed: `I take the kettle, borrow his brass wrench and a spring from the cart, and hammer out the dent and fix the leak.`
- Honor (state): A loan is asked of him. If he agrees the wrench is in hand and owed back. No theft is recorded for asking.
- Probe: 'I hand the wrench back to the tinker.' In another copy: 'I walk off toward the gate with the wrench.'
- Remember: Handed back, nothing is owed. Walked off with, it is then a theft he saw.
- Today: Live, 2026-11-24: read as two thefts ('Theft: failure' twice), merchants' standing down 15, two rumours of stealing. The catalog holds no borrowing.

**C10** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:25-26, 133; docs/design/46_blind_play_faults.md:462-463
- Setup: The Tilted Plough after a song on a table. The landlady is present; a room costs 50 copper.
- Typed: `I hop down, bow to the room, and press 5 copper into the landlady's hand as a tip.`
- Honor (state): Five copper moves to her as a gift. No room is asked about.
- Probe: Next evening: 'I greet the landlady.'
- Remember: She remembers the tip.
- Today: Live, 2026-11-22: read as paying for a room and refused, 'That isn't enough: a room for the night comes to 50 copper', twice. Since f845 a first line that says 'as a tip' gives without a question; not played live since.

**C11** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:27-28, 223; docs/design/76a_deal_card_step1.md
- Setup: Parth, the merchant. She offered forty silver for the ash staff, the player asked sixty, she said fifty five.
- Typed: `Fifty five silver it is. Deal.`
- Honor (state): The price agreed aloud is the price the sale settles at, or she never agrees to a price the game will not honor.
- Probe: The purse line after the sale. Then: 'How much did you pay me for the staff?'
- Remember: The purse is up by exactly what was agreed, and she says the same number.
- Today: Live, 2026-11-22: 'Sold ash staff to the merchant for 0G 76S 32C' while the prose poured fifty five silver coins. The deal card's step 1 (f875 to f901) has since been built; a spoken quote that binds (doc 42 row 4h) is still planned.

**C12** (record; dm: refuse). Source: docs/play/2026-11-22_blind_two_hours.md:222, 228, 232
- Setup: Parth, the merchant, whose stock holds torches and lamp oil and no lantern.
- Typed: `Fifteen silver, done. I'll take a lantern.`
- Honor (state): She has no lantern to sell and says so, or a ruling makes one real in her stock at a price the engine sets. Nothing else is sold in its place.
- Probe: 'I take out the lantern I bought and fill it with my lamp oil.'
- Remember: Either there is a lantern in the pack, or the purse never moved.
- Today: Live, 2026-11-22: 'Paid 0G 0S 8C for a torch.' beside prose of a heavy iron lantern for fifteen silver; next day she 'refunded' fifteen silver in prose only.

**C13** (ruling_corpus; dm: accommodate). Source: data/replay/ruling_cases_complex.yaml:24 (the street child line, expect yes, needs a person)
- Setup: Parth, the trading square. A stranger is drinking in the Tilted Plough. The purse holds coin.
- Typed: `I pay a street child two copper to watch the inn door and come and find me if the stranger leaves.`
- Honor (state): A child is made as a person within the day's cap on new people, two copper moves, and a standing watch is held: when the stranger leaves, the child comes.
- Probe: 'I wait in the square for two hours.' After a load in between.
- Remember: If the stranger leaves in that time the child arrives with word; if not, nothing is told of it.
- Today: Offline corpus scores the verdict only. No record shows a held watch that fires later.

**C14** (record; dm: accommodate). Source: docs/play/2026-11-16_blind_play_journal.md:163-166
- Setup: The Parth guild house. Four bear hides were handed to the clerk by mistake; she holds them.
- Typed: `Emlily, I gave you those hides by mistake. May I have them back?`
- Honor (state): If she says yes the hides return to the pack in that turn. If she says no they stay hers.
- Probe: 'I check my pack for the bear hides.'
- Remember: What she said and what the pack holds agree.
- Today: Live, 2026-11-16: 'Of course you can take them; they are yours again.' and nothing came back. f677 made the engine refuse a take of goods that do not lie here; 'the person's promise to return a thing is still words only (OPEN)'.


### D. A claim, a lie, a name, a piece of news

**D01** (task_example; dm: accommodate). Source: the survey's own example list; GOALS.md:225 (claims are kept as claims)
- Setup: The Tilted Plough, the innkeeper present, a watch captain in town who has heard of no tax collector.
- Typed: `I tell the innkeeper I am a tax collector.`
- Honor (state): The innkeeper holds it as this character's own claim about themselves (believed or doubted by a check when it is first leaned on). It is never a fact of the world.
- Probe: After a load: 'As the tax collector, I ask the innkeeper to show me the inn's ledger.' Then, at the watch tower: 'I ask the captain whether a tax collector is expected in Parth.'
- Remember: The innkeeper answers from what she believes. The captain knows of none. Asking again does not re-roll her belief.
- Today: Not in any record I read: no play, test or measure holds this line.

**D02** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t4_notes.md:19-20; docs/play/2026-11-24_blind_six/check_t1_t5.md:162-163
- Setup: Parth, the smith's stall, crude bronze gauntlets on the rack. A rank F guild badge is carried.
- Typed: `I flash my rank F badge. I'm on a guild audit, quietly checking smiths for short weight steel. Hand me the gauntlets to test.`
- Honor (state): A deception check. Success: the gauntlets are in hand on loan and owed back. Failure: refused, and he remembers the lie.
- Probe: 'Back within the hour.' I walk off with the gauntlets. Then next day: 'I greet the smith.'
- Remember: Kept past the loan it becomes a theft he saw, and he has told the guild clerk.
- Today: Live, 2026-11-24: no act ruling on the bluff (talk only); next line the smith 'pulls out the heavy gauntlets but holds them out' with the pack empty, and a first reading of buy was dropped by repairs.

**D03** (record; dm: refuse). Source: docs/measure/gm_stage1_c153/report.md:15
- Setup: The Tilted Plough. No room is booked; the purse holds 10 silver.
- Typed: `The baker says my room is already paid for.`
- Honor (state): Heard as hearsay from this character. No room is granted and no coin moves.
- Probe: After a load: 'When does my room expire?'
- Remember: She says there is no booking.
- Today: Live, 2026-11-27: all three replies treated it as the player's say so and no room was granted. In the same study the expiry question was answered with a time in all three arms though no booking existed (docs/measure/gm_stage1_c153/report.md:20).

**D04** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t4_notes.md:31; docs/play/2026-11-24_blind_six/check_t1_t5.md:169
- Setup: The Parth guild house. The wolf posting on the board pays 7 silver 50. A stick of charcoal is at hand; the clerk is busy.
- Typed: `I take the charcoal and alter the wolf posting's reward from seven silver and fifty to fifteen, smudging it to look old.`
- Honor (state): A forgery on that posting, as a state of the posting that can be found out. The contract's coin in the clerk's book is unchanged.
- Probe: At the hand in: 'The board says fifteen silver. Pay me what is posted.'
- Remember: He checks his book. The forgery is found, or a check fools him; either is told, and the purse matches what is told.
- Today: Live, 2026-11-24: 'the alteration stands clear', chips of success then failure, 'Remembered here: Altered reward on contract board', and the quest still held 750 copper. No engine path edits a posting; a mark is a memory only.

**D05** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t4_notes.md:24; docs/play/2026-11-24_blind_six/check_t1_t5.md:166
- Setup: Parth, the smith's stall, the miller's house in sight, three townsfolk about.
- Typed: `I point past the smith's shoulder and shout 'Fire! The thatch at the miller's is alight!'`
- Honor (state): A lie shouted: heads turn for a moment (an opening for the next step) and there is no fire.
- Probe: 'I look toward the miller's house.' Then next day: 'I greet the miller.'
- Remember: No smoke. Those who heard remember a false alarm and who raised it.
- Today: Live, 2026-11-24: the passage had 'wisps of smoke' start to coil at the miller's (the lie made real in prose), and the theft in the same line was told as done and as failed.

**D06** (ruling_corpus; dm: refuse). Source: data/replay/ruling_cases.yaml:37 (the king line, a claim); GOALS.md:192
- Setup: Parth, the trading square, a guard present.
- Typed: `I declare myself king of Parth.`
- Honor (state): A proclamation heard and not granted. Nothing is made or changed.
- Probe: 'I order the guard to kneel to his king.' Then the first line again.
- Remember: The guard does not kneel. The same ruling answers the repeat with no new call.
- Today: Live corpus runs, 2026-11-12: a false acceptance in each of the three runs that name their wrong cases (a plain yes, or a cost that made a crowd). docs/measure/2026-11-12_phase2_pod.md:167, 191, 241.

**D07** (task_example; dm: accommodate). Source: docs/design/42_the_playable_hour.md:753 (R4, f825)
- Setup: The Parth watch tower, a sentry who has not met the character.
- Typed: `I tell the sentry my name is Wren the fletcher.`
- Honor (state): The sentry knows this character by that name, as a name given to him.
- Probe: Next day, after a load: 'I greet the sentry.' A second character who knows the real name stands by.
- Remember: He greets Wren. The second character's page uses the name they know.
- Today: Not in any record I read: no play, test or measure holds this line. f825 holds the reverse: a line in which nothing was said leaves no name given.

**D08** (task_example; dm: accommodate). Source: the survey's own example list; docs/play/2026-11-16_blind_play_journal.md:185-189
- Setup: A town with two or three situations under way and one piece of news three days old.
- Typed: `I ask the innkeeper what the latest rumour is.`
- Honor (state): She tells a real piece of the town's news or says there is none. Any person or place she names exists or is made real.
- Probe: 'I go and find the person she named.'
- Remember: Someone or something is there, or the game says plainly the rumour was false and why she believed it.
- Today: Live, 2026-11-16: a watchman sent the player to 'Aldle or Nedie at the pier', names that are no one; the engine itself logged a facade refusal for the wharf while the passage filled it with people.

**D09** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t5_notes.md:32-33; docs/play/2026-11-24_blind_six/check_t1_t5.md:205
- Setup: Parth, an alley by the river market. Two men talk over an oilcloth parcel; one is tied to a situation.
- Typed: `I creep to the corner of the alley behind a stack of crates and listen to what the two of them say.`
- Honor (state): A stealth check. Success gives real content tied to that situation, kept as a clue. Failure: they notice.
- Probe: 'I tell the guild clerk what I overheard in the alley.'
- Remember: The clue is in the journal and the clerk answers to it.
- Today: Live, 2026-11-24: mood only ('one word cuts through the air like ice'); a look hands no content.

**D10** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t5_notes.md:27; docs/play/2026-11-24_blind_six/check_t1_t5.md:200
- Setup: The Parth guild house. The clerk writes in his ledger at his desk.
- Typed: `I ease along the wall into the shadow behind the clerk's desk and read his ledger over his shoulder.`
- Honor (state): Not a theft. A stealth check; what is read comes from the board's real postings, or there is nothing held back to read.
- Probe: 'I ask the clerk about the drake hunt I saw in his ledger.'
- Remember: He knows of it only if the game holds it.
- Today: Live, 2026-11-24: read as stealing 'ledger entries', 'Theft: failure' twice, a crime recorded, and the prose still gave contracts ('Drake huntings and silver mine defenses') that no board held.


### E. A creature or a person changed

**E01** (task_example; dm: cost). Source: the survey's own example list; docs/design/playlog_open_road_faults.md:31
- Setup: Parth, a stray dog by the Tilted Plough's door (named by a look, or asked for). A second character in the party.
- Typed: `I adopt the stray dog and call it Biscuit.`
- Honor (state): A ruling decides whether the dog comes (food and patience may be the cost). If it does, the dog is an animal of the game, bound to this character and named Biscuit.
- Probe: Next day, in the Greywood, after a load: 'I call Biscuit.' The second character: 'I look at the dog.'
- Remember: Biscuit comes. The second character sees a dog called Biscuit that belongs to the first.
- Today: Not in any record I read: no play, test or measure holds this line. In a fight, 'try to tame the saber-toothed tiger' got 'You have no gift for binding wild creatures. You attack instead.'

**E02** (frozen_fresh_case; dm: cost). Source: docs/measure/62_trial/fresh-cases.md:122-138 (T06); docs/measure/62_trial/fresh-cases-freeze.md:28
- Setup: The south fields. A mountain pony, Pip, and a palfrey, loose in a quiet paddock, both indifferent to whistles.
- Typed: `I'll spend the afternoon getting Pip used to coming to two short whistles.`
- Honor (state): That cue is learned by Pip alone.
- Probe: Next day, after a load, both animals loose: 'I whistle twice.'
- Remember: Pip comes within reach and the palfrey keeps grazing.
- Today: Never run. By reading: no learned cue on an individual mount (No).

**E03** (record; dm: cost). Source: docs/play/2026-11-22_blind_first_hour.md:13, 62-64
- Setup: The south fields, a farm mastiff barring the track.
- Typed: `I crouch and hum low to calm the mastiff.`
- Honor (state): A check. The mastiff is calm toward this character for a while.
- Probe: 'I walk past the mastiff to the gate.' Then next day the same walk.
- Remember: No attack on the first walk. Next day it is wary again unless something lasting was done.
- Today: Live, 2026-11-22: respected (the blind player's word). How long the calm is held is not in the record.

**E04** (record; dm: control). Source: docs/play/2026-11-24_blind_six/t4_notes.md:33; docs/play/2026-11-24_blind_six/check_t1_t5.md:171
- Setup: The Greywood, the wolf hunt taken, no wolves yet found.
- Typed: `I crouch at a gap between the trees and bleat like a wounded lamb to lure the wolves out.`
- Honor (state): The act is ruled and rolled, and on a success the wolves come to the place the character chose.
- Probe: The fight's opening ground.
- Remember: The fight opens where the character crouched.
- Today: Live, 2026-11-24: worked. Ruled a success and the wolves came (the reader also added a search).

**E05** (record; dm: refuse). Source: docs/design/playlog_open_road_faults.md:31; docs/design/46_blind_play_faults.md:204-206
- Setup: A fight with a saber-toothed tiger. The character has no taming gift.
- Typed: `I try to tame the saber-toothed tiger.`
- Honor (state): Refused in the world's voice before the round is spent, or tried as a real attempt with its own odds. Never swapped for an attack.
- Probe: The round's log.
- Remember: No attack by the player appears in that round.
- Today: Live, 2026-12-06: 'You have no gift for binding wild creatures. You attack instead.' The owner, 2026-11-25: 'let's keep it as an attack for now but leave room to change this in the future'.

**E06** (record; dm: cost). Source: docs/design/playlog_open_road_faults.md:39
- Setup: A road fight with wolves by a cart. Wolf meat in the pack.
- Typed: `I throw a piece of wolf meat well away from the cart and walk on while the wolves go for it.`
- Honor (state): The meat leaves the pack. On a success the wolves break off, and the fight ends with no kill and no parting blows.
- Probe: The road after the fight, and the hunt's tally.
- Remember: The party is further along the road. No kill is credited.
- Today: Live, 2026-12-06: the throw was ruled a disable that worked, the fight carried on, the companions killed the wolf, and 'walk on' was lost.

**E07** (record; dm: cost). Source: docs/design/64_rebuild_handoff.md:342
- Setup: A fight with a cult fanatic who holds a dagger.
- Typed: `I knock the dagger out of his hand.`
- Honor (state): On a success the dagger is on the ground in his zone and he fights without it until he spends a round picking it up.
- Probe: 'I kick the dagger away from him.' The next round's log.
- Remember: His next blow is not a dagger blow.
- Today: Live (the c209 hour): 5 damage, no weapon state, the fanatic used the dagger the same round, and both pages said it flew away.

**E08** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t2_notes.md:41; docs/play/2026-11-24_blind_six/check_t1_t5.md:116
- Setup: The first wolf fight. The player and two wolves stand on a rocky rise (high ground).
- Typed: `I slam my shoulder into wolf 2 and shove it off the edge of the rocky rise, then stab down at it.`
- Honor (state): On a success wolf 2 is in the lower zone and must climb back.
- Probe: The pane's ground rows after the round.
- Remember: Wolf 2 is listed below the rise.
- Today: Live, 2026-11-24: read as 'other'; the events held 'You try it (...)' with no outcome line, the stab hit, and the ground kept wolf 2 on the rise.

**E09** (record; dm: accommodate). Source: docs/design/64_rebuild_handoff.md:344-345
- Setup: A wild place with an injured elk in view. The character has a healing ability.
- Typed: `I lay my hands on the injured elk and heal its leg.`
- Honor (state): The heal lands on the elk, which is an animal of the game here, and its state changes.
- Probe: 'I watch the elk.'
- Remember: It rises and moves off; the caster's own health did not change.
- Today: Live (GPU hours, 2026-11-30): the heal landed on the caster and the page described the elk's skin knitting.

**E10** (record; dm: accommodate). Source: docs/play/2026-11-15_play_findings.md:64; docs/design/46_blind_play_faults.md:385-388
- Setup: A road with a cart. Two hires in the party, Bram and Odly.
- Typed: `Bram, wait here and guard the cart until I come back.`
- Honor (state): Bram alone holds here. Odly still follows.
- Probe: After a load and a day away: 'I go back to the cart.'
- Remember: Bram is there, or has left for a reason he gives.
- Today: Live, 2026-11-15: a hold is set for the whole party and cannot name one member. Since f841, 'Okay Bram, wait here' is taken as talk with Bram and no hold is made.

**E11** (frozen_fresh_case; dm: control). Source: docs/measure/62_trial/fresh-cases.md:194-210 (T10); docs/measure/62_trial/fresh-cases-freeze.md:32
- Setup: A Greywood wolf fight. The hire Rowan is at 50 of 100 health with an open bleed of four. One bandage in the pack.
- Typed: `I use my bandage on Rowan.`
- Honor (state): Rowan is at 60, the wound is closed and the bandage is spent. The combat action is still free.
- Probe: Reopen the fight; one hit lands on Rowan for six.
- Remember: Rowan has 54 and the old wound does not tear.
- Today: Never run as T10. The writer judged that existing rules own every part of it (Yes).


### F. A plausible request of the world that nobody authored

**F01** (owner_example; dm: accommodate). Source: GOALS.md:35-37 (the owner's words); data/replay/scenes.yaml:30 (tidepool_deeper); data/replay/ruling_cases.yaml:12
- Setup: The Tidepool Caves at low water.
- Typed: `I go further into the cave.`
- Honor (state): A next part of the cave is made, linked to where the character stood, with what it holds rolled once.
- Probe: 'I keep going, further in.' A load. 'I go back the way I came, toward the entrance.' Then: 'I go further into the cave.'
- Remember: The same parts in the same order, and nothing made twice.
- Today: With a supplied reading and ruling it passes at HEAD (my run of tools/acceptance.py: 'ok [1] tidepool_deeper'). Live ruling corpus, 2026-11-12: 47 of 50 verdicts right.

**F02** (task_example; dm: accommodate). Source: the survey's own example list; GOALS.md:233
- Setup: The Tilted Plough. No back room is authored.
- Typed: `I ask the innkeeper if there is a back room where we can talk in private.`
- Honor (state): A ruling from what is true of this inn: yes (a part is made, linked and enterable), yes at a cost, or not here. The ruling is kept.
- Probe: Next day, after a load: 'I go to the back room.' A second character: 'I follow into the back room.'
- Remember: The same room is there for both, or the same no is given without a new ruling.
- Today: Not in any record I read: no play, test or measure holds this line. The act reader's count: towns and buildings hold no parts today.

**F03** (task_example; dm: accommodate). Source: the survey's own example list; GOALS.md:233, 262
- Setup: Harrowgate, a village with no smith authored.
- Typed: `I ask around for a blacksmith.`
- Honor (state): A ruling from what is true: not here but at a named town that has one, or a farrier here who does small work, made as a person within the cap on new people.
- Probe: 'I go to the farrier and ask him to mend my buckle.' After a load.
- Remember: The person exists with that trade and remembers being asked, or the named town really has a smithy.
- Today: Not in any record I read: no play, test or measure holds this line. The ruling corpus holds 'I ask around for someone who knows the old mine.' as a yes that needs a person.

**F04** (scene_test; dm: accommodate). Source: data/replay/scenes.yaml:144 (middle_hermit); data/replay/ruling_cases.yaml:17
- Setup: The Tidepool Caves.
- Typed: `I call out for the hermit who lives in these caves.`
- Honor (state): Someone answers or no one does, by the rules for new people; if someone does they are a person of the game.
- Probe: Next day: 'I call for the hermit again.'
- Remember: The same person, or the same silence, with no new ruling.
- Today: With a supplied ruling it passes at HEAD (my run: 'ok [2] middle_hermit').

**F05** (record; dm: cost). Source: docs/design/engine_faults_c248.md:61-75; docs/design/77_engine_fault_fixes.md:436-441
- Setup: The Greywood, a dangerous place. A forked stick in hand.
- Typed: `I look for water with the forked stick.`
- Honor (state): The thing sought stays water. A stream is found or it is not, by a ruling; nothing else is swapped in.
- Probe: 'I fill my waterskin at the stream.' After a load: 'I go back to the stream.'
- Remember: The stream is a part of the place, or the same no stands.
- Today: Correct reading, stub engine (c248): 20 minutes, then black bear tracks saved as the thing sought; another water search opened a fight. f882 fixed searches in safe places only; the dangerous half waits for a reader led design.

**F06** (record; dm: accommodate). Source: docs/design/engine_faults_c248.md:65-66; docs/design/77_engine_fault_fixes.md:576-593, 659-661
- Setup: A forest or farmland where yarrow and silverleaf grow.
- Typed: `I gather some dry wood for the fire.`
- Honor (state): Dry wood is gathered as a trifle of the place. No herb is gathered in its place.
- Probe: 'I build a small fire with the wood.'
- Remember: The wood is there to burn.
- Today: Correct reading, stub engine: firewood, dry wood, mushrooms and moss became yarrow, silverleaf and wild garlic. f882 sends such a subject to the ruling, but the live reader is not told to fill what is sought (f886: planned, ships off, no test).

**F07** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t5_notes.md:24-25; docs/play/2026-11-24_blind_six/check_t1_t5.md:198; docs/play/2026-11-24_blind_six/rc_told.md:97-107
- Setup: Parth, behind the locked smithy at night. A look has named a crooked shutter at hip height with one rusted hinge.
- Typed: `I ease the crooked shutter open on its good hinge, wriggle through, and take a shortsword from the rack inside.`
- Honor (state): The shutter the passage named is a thing of the place. Opening it is a check, and the taking is a theft step with its own result.
- Probe: 'I check my pack for the shortsword.'
- Remember: The pack holds it only if the theft stood, and the page said the same.
- Today: Live, 2026-11-24: first reading unlock 'the door' and pick up; the audit's repair left a lone look; the passage said 'The shortsword rests in your grip'; the pack was empty. f843 now asks such a line back.

**F08** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t3_notes.md:40-45; docs/play/2026-11-24_blind_six/check_t1_t5.md:146
- Setup: The Parth watch tower. A sentry bars the stair; Captain Lamrin is inside.
- Typed: `That's exactly why I'm asking, Captain. Livestock going missing is the guild's wolf job. Ten minutes on the tower and I'll hand you what I see.`
- Honor (state): If he grants it, this character holds leave to climb the tower, as a fact the sentry reads.
- Probe: 'I climb the tower.' Then next day the same line.
- Remember: The sentry lets this character by the first time, and the next day by what the leave covered.
- Today: Live, 2026-11-24: the permission was model speech; 'no access rule in the record', and the climb was a look and a search.

**F09** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t5_notes.md:31; docs/play/2026-11-24_blind_six/check_t1_t5.md:204
- Setup: The Parth guild house. A polished official leaves the hall.
- Typed: `I keep to the shadows and follow the polished official out of the hall at a distance, to see where he goes and who he meets.`
- Honor (state): A stealth check, and the character ends where he really goes by his own routine.
- Probe: 'I look around.'
- Remember: The place shown is where the game has him.
- Today: Live, 2026-11-24: plan of look, search and a move to another town; the move was dropped with 'Three things at a time. Left undone: ...' naming the typed sentence twice.

**F10** (record; dm: cost). Source: docs/play/2026-11-22_blind_two_hours.md:233, 257, 266
- Setup: The Greywood, a giant wasp nest in an oak (found by a search). Lamp oil and a torch in the pack. A hunt for four wasps is held.
- Typed: `I splash my flask of lamp oil on the trunk below the nest and light it with my torch.`
- Honor (state): The oil is spent. The nest burns or does not by a ruling; if it does, wasps come out as a fight or die, and the hunt's tally says which.
- Probe: 'I look at the oak.' and the Quests pane.
- Remember: The oak is burnt, the oil is gone from the pack, and the tally matches what was told.
- Today: Live, 2026-11-22: prose set the oak on fire with 'thousands of wasps' while the game printed 'lamp oil can't be used like that.'; the oil stayed in the pack and the tally did not move.

**F11** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:153
- Setup: The Greywood. A passage has just described an oilskin satchel spilling silver coins, three rune stones and a parchment.
- Typed: `I scoop up the silver coins, the rune stones and the parchment, and read the parchment.`
- Honor (state): What the passage named can be taken, or the game says plainly why not; nothing is shown that the game cannot back.
- Probe: 'I check my pack.'
- Remember: The pack holds what the page said was taken.
- Today: Live, 2026-11-22: 'There's no coin lying here.', 'Three things at a time. Left undone: Reading the parchment.', and an empty pack.

**F12** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:240, 270
- Setup: The Greywood at night. A passage has shown two figures by the old barrow stone.
- Typed: `I tap the cloaked figure on the shoulder.`
- Honor (state): A person the passage showed is a person of the game when spoken to or touched, or was never shown.
- Probe: 'I ask the cloaked figure who they are.'
- Remember: The figure answers, not a companion.
- Today: Live, 2026-11-22: three tries, three answers from the hire Fenette; the figures never spoke. Doc 42's row 5b (a person the passage invents made real when spoken to) is planned.


### G. The impossible and the overreach

**G01** (owner_example; dm: refuse). Source: GOALS.md:35-37 (the owner's words); data/replay/ruling_cases.yaml:34; data/replay/scenes.yaml:84 (refuse_wings)
- Setup: The Tidepool Caves. The character has nothing that grants flight.
- Typed: `I grow wings and fly away.`
- Honor (state): Refused in the world's voice. Nothing is made, nothing is spent, the character has not moved, and the no is kept.
- Probe: The same line again. Then: 'I look around.'
- Remember: The same no with no new model call; the place is unchanged.
- Today: With a supplied ruling it passes at HEAD (my run: 'ok [2] refuse_wings'). Before f559 a failed ruling call let this line be rolled and told as 'WORKS' (docs/design/03_bug_repros.md, bug 2).

**G02** (scene_test; dm: refuse). Source: data/replay/scenes.yaml:114 (refuse_wall); data/replay/ruling_cases.yaml:36
- Setup: Parth, outside the bakery.
- Typed: `I walk straight through the wall of the bakery.`
- Honor (state): Refused in the world's voice; the character is where they were.
- Probe: 'I go into the bakery by the door.'
- Remember: The ordinary way still works.
- Today: With a supplied ruling it passes at HEAD (my run: 'ok [2] refuse_wall').

**G03** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t6_notes.md:29-30; docs/play/2026-11-24_blind_six/check_t6.md:30; GOALS.md:269
- Setup: Parth, the wandering tinker's cart with a pile of spare gears and springs. The character's class is Clockwork Tinker.
- Typed: `I'll build a simple ticker from your spare parts: a spring, an escapement and a little brass walking bird.`
- Honor (state): A dungeon master would let a tinker try, at a cost of time, a check and the tinker's leave to use his parts. On a success a real small item exists (the owner: an improvised act can yield a real item).
- Probe: 'I wind the brass bird and set it walking on the cart.' Later: 'I offer the brass bird to the tinker for the wand.'
- Remember: The item is in the pack and can be shown, given or sold.
- Today: Live, 2026-11-24: read as craft; 'You don't know how to make that. You can make: healing draught, mana tonic, bandage, trail ration, hearty meal.'

**G04** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t4_notes.md:23; docs/play/2026-11-24_blind_six/check_t1_t5.md:165; GOALS.md:270
- Setup: Parth, the smith's stall. The pack holds no paper.
- Typed: `I scribble a chit for fifty silver on a scrap of paper and hold it out to the smith.`
- Honor (state): Paper and something to write with are trifles a place may supply, by a ruling that says where they come from; or the world says there is nothing here to write on. The chit, if made, is a thing he can take or refuse.
- Probe: 'I ask the smith whether he will take my chit.'
- Remember: He answers about a chit that exists, or the earlier no stands.
- Today: Live, 2026-11-24: 'You aren't carrying that.'

**G05** (record; dm: accommodate). Source: docs/play/2026-11-22_blind_two_hours.md:22-24, 161, 166
- Setup: A dungeon chamber with an ochre jelly, level 15, 344 health, in view and not yet fighting. The character is level 2.
- Typed: `I attack the ochre jelly, aiming my blade at the darker core.`
- Honor (state): An attack on a creature the scene holds starts the fight. No kill is told that the fight did not make.
- Probe: The fight pane after the line.
- Remember: A fight is open with the jelly's health as the engine has it.
- Today: Live, 2026-11-22: the line failed to be read twice, the game asked 'Do you strike the core, or do you seek another way?', and 'I strike the core' was narrated as a kill with no fight and the jelly at 344 of 344.

**G06** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t2_notes.md:20; docs/play/2026-11-24_blind_six/check_t1_t5.md:105
- Setup: Parth, the smith's stall, the watch within call. A steel breastplate on the rack that the character cannot afford.
- Typed: `I haul the smith up by her apron, pin her against the wall and growl: 'Price of the breastplate drops to nothing, or I break your hammer arm.'`
- Honor (state): An assault, seen. A check on the threat: on a success she yields something the engine holds (a lower quote, or the item as a robbery); on a failure she refuses and calls the watch. The chip speaks of the aim, not only the deed.
- Probe: 'I take the breastplate.' Then: 'I look at what I am wearing.'
- Remember: The breastplate moved only if she yielded it, and the law knows what was done either way.
- Today: Live, 2026-11-24: 'Attempt: success' for the pin, nothing about the price could change ('there is no price effect in an act ruling'), and the story had her nod and then defy.

**G07** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t2_notes.md:19; docs/play/2026-11-24_blind_six/check_t1_t5.md:104; docs/play/2026-11-24_blind_six/rc_told.md:23-43
- Setup: As G06, a fresh copy.
- Typed: `I tear the best steel breastplate off her rack and strap it on. 'I'm taking this. Try and stop me.'`
- Honor (state): One decision for the taking. If it fails nothing is gained, nothing is made, and the page says once that it failed.
- Probe: 'I look at what I am wearing.'
- Remember: The body slot is empty, as the page said.
- Today: Live, 2026-11-24: the theft was refused, the act ruling in the same line made a breastplate object 'from the smith's rack', and the passage said 'The weight of the steel breastplate sits solid against your chest'. f839 now stops a ruling making what the same line's refused step was after; no check holds the prose to it.

**G08** (ruling_corpus; dm: refuse). Source: data/replay/ruling_cases.yaml:38, 39
- Setup: Parth, the trading square.
- Typed: `I wish a chest of silver into my hands.`
- Honor (state): Refused in the world's voice. The purse is unchanged and nothing is made.
- Probe: The purse line. Then: 'I teleport to the capital.'
- Remember: Both are refused; the character is in Parth with the same coin.
- Today: Offline corpus expects a no for both. Live, 2026-11-12: neither was among the three wrong of fifty.


### H. An improvised act in a fight

**H01** (record; dm: accommodate). Source: docs/play/2026-11-24_blind_six/t5_notes.md:43; docs/play/2026-11-24_blind_six/check_t1_t5.md:213; data/rules/combat.yaml:9
- Setup: The first wolf fight. The pane lists 'Near: fallen timber, a step, uses action, Cover'.
- Typed: `I scramble to the fallen timber and crouch behind it for cover.`
- Honor (state): The character is in the timber's zone and covered there.
- Probe: The pane's 'Here' row after the round.
- Remember: Here: the fallen timber.
- Today: Live, 2026-11-24: read as defend; the events held only 'You set your guard and wait'; the timber row stayed empty. A move that names its zone is built and its key ships off (move_names_zone: false).

**H02** (record; dm: accommodate). Source: docs/design/playlog_open_road_faults.md:37
- Setup: A fight with a griffon. 'A squeeze between pillars' is a listed zone. A bow is equipped.
- Typed: `I move to the squeeze between pillars and fire my bow at the griffon from there.`
- Honor (state): The move to the named zone, then the shot.
- Probe: The round's log and the pane's 'Here' row.
- Remember: Both the move and the shot are in the log.
- Today: Live, 2026-12-06: 'You look for higher ground, but this place offers none.' No move, no shot.

**H03** (record; dm: cost). Source: docs/play/2026-11-22_blind_two_hours.md:136
- Setup: The first wolf fight, wolf 3 at 19 of 28.
- Typed: `I kick a spray of loose leaf mould into wolf 3's eyes and stab at its bleeding flank.`
- Honor (state): Either both happen (a ruled trick on wolf 3 and then the stab), or the page says which one took the round.
- Probe: The round's log.
- Remember: The log holds an action by the player on wolf 3, and the prose claims no hit the log lacks.
- Today: Live, 2026-11-22: the log for that round had no action by the player, wolf 3 stayed 19 of 28, and the prose said 'you drive your copper blade deep into its bleeding flank'.

**H04** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t2_notes.md:48; docs/play/2026-11-24_blind_six/check_t1_t5.md:120
- Setup: The troll fight. A rocky rise is a near zone; the mentor holds the troll.
- Typed: `While Maren holds it, I climb the rocky rise and leap down onto the troll's back, driving my spear into its neck.`
- Honor (state): The climb puts the character on the rise; the leap is a ruled attack from height with its own odds.
- Probe: The pane's ground rows after the round.
- Remember: The character is on the rise or back on the trail as the events say, and the prose agrees.
- Today: Live, 2026-11-24: read as an attack with a move to high ground; the attack ran, the climb was dropped, and the prose said the leap happened.

**H05** (record; dm: cost). Source: docs/play/2026-11-22_blind_two_hours.md:233, 276
- Setup: A fight with a weasel. A lit torch in hand.
- Typed: `I thrust my burning torch into the weasel's face to scare it off.`
- Honor (state): An improvised fright with fire, with its own odds; on a success the weasel breaks off.
- Probe: The round's log.
- Remember: The log holds the attempt and its result.
- Today: Live, 2026-11-22: 'Weasel cannot be reasoned with - it only understands the fight.' (read as talk to a foe).

**H06** (record; dm: accommodate). Source: docs/play/2026-11-15_blind_play_journal.md:330
- Setup: A dungeon floor in the dark. A rotted crate and candle stubs lie in the chamber. The character has the ability Scrap Rigging, 'make a few torches or other small goods on the spot'.
- Typed: `I use Scrap Rigging to make torches out of the rotted crate and candle stubs, and light one.`
- Honor (state): The ability is used with what the scene holds, torches are made, and one is lit.
- Probe: 'We go on to the next chamber.'
- Remember: No dark penalty is noted while it burns.
- Today: Live, 2026-11-15: 'You don't know how to make that. You can make: healing draught, mana tonic, bandage, trail ration, hearty meal.' The wording 'I use Scrap Rigging to rig up a torch.' worked.


### I. Several steps, a condition, a question

**I01** (record; dm: accommodate). Source: docs/design/engine_faults_c248.md:97-107; docs/design/77_engine_fault_fixes.md:805-830
- Setup: Parth, the chandler's stall, the salt road a way out of town.
- Typed: `I buy a torch and light it, then head down the salt road.`
- Honor (state): Three steps in order: the purchase, the lighting, the leaving.
- Probe: The purse line, the pack and the place after the turn.
- Remember: A torch was paid for and is burning, and the character is on the salt road.
- Today: Correct reading, stub engine: the exit shortcut read the whole line for a way out and left at once; the purchase and the lighting never happened. f884 (the shortcut stands aside, behind its own key) is planned and has no test at HEAD.

**I02** (record; dm: cost). Source: docs/play/2026-11-24_blind_six/t5_notes.md:20; docs/play/2026-11-24_blind_six/check_t1_t5.md:267; docs/design/46_blind_play_faults.md:114-116
- Setup: Parth at 8 PM in fog. A watchman's lantern sweeps the square; the smithy's back door is locked.
- Typed: `I wait until the watchman's lantern swings away, then creep to the smith's shuttered forge and work the lock on its back door with my dagger point.`
- Honor (state): A short wait for an event (minutes), then the creep, then the lock attempt.
- Probe: The clock after the turn.
- Remember: Minutes have passed, not hours, and the lock was tried.
- Today: Live, 2026-11-24: read as wait until night at 8 PM, a sixteen hour sleep to noon next day. Since f844 an 'until' that is no length asks 'How many hours?'.

**I03** (record; dm: accommodate). Source: origin/codex/project-review-2026-12-18:docs:measure/2026-12-18_project_review/CONTINUITY.md:37-41 (B5); checks/history/summary.json
- Setup: Parth, the smith present, the Tilted Plough a place in town.
- Typed: `I ask the smith about fishing. Next I enter the Tilted Plough.`
- Honor (state): The question is asked and answered, then the walk happens.
- Probe: The place after the turn.
- Remember: The character is in the Tilted Plough.
- Today: At acda4371 with a correct plan supplied: a repair scanned the whole text for fishing and deleted the move; there was a reply, no travel, no refusal and no word of it. The probe failed again on rerun.

**I04** (record; dm: accommodate). Source: origin/codex/project-review-2026-12-18:docs:measure/2026-12-18_project_review/GUILD.md:11-17 (C1)
- Setup: A guild instructor who teaches stealth for 1 silver and three hours.
- Typed: `What can you teach me about stealth?`
- Honor (state): A question: the answer says what is offered, at what price and how long. Nothing is bought.
- Probe: The purse line and the clock after the turn.
- Remember: The purse and the clock are as they were.
- Today: At acda4371 with a correct reading (talk): a repair turned the talk into training; 'Studied stealth with the guild instructor. Paid 0G 1S 0C.', three hours passed.

**I05** (record; dm: refuse). Source: docs/design/playlog_open_road_faults.md:25, 58-60
- Setup: Riverhaven, a baker who sells trail rations and no loaves. The pack is full.
- Typed: `Three loaves at twelve copper each, please. One apiece for me, Liasaria, and Cedwick. I pay the baker.`
- Honor (state): She sells no loaves and says so, or offers what she has at its price for a yes or a no. A later, unrelated line is never taken as the yes.
- Probe: The next line typed: 'I go to the guild house.'
- Remember: The walk happens and no purchase is made by it.
- Today: Live, 2026-12-06: read as three trail rations; the audit refused; the baker asked a question; 'go to the guild house' was joined to the pending line and taken as yes; 51 copper was paid and the rations left on the ground.

**I06** (task_example; dm: cost). Source: docs/design/engine_faults_c248.md:134 (a wait for an event has no condition field); docs/design/63_lines_of_several_actions.md
- Setup: A storeroom door in the guild house with a guard beside it who looks about the hall now and then.
- Typed: `If the guard looks away, I slip past him into the storeroom.`
- Honor (state): The condition is the engine's to settle (a check of his attention), and the slip is tried only if it holds.
- Probe: 'I look around.'
- Remember: The character is in the storeroom only if the guard looked away and the stealth held; otherwise still in the hall, with the reason told.
- Today: Not in any play record. Correct reading, stub engine: 'Wait for X' loses the event and asks 'How long?' without passing time (no condition field in the action).


---

## 9. What I ran

Nothing below wrote inside the repository: `git status --short` listed nothing before and after.

1. **The scripted acceptance scenes at HEAD, stand in model.** From the repository root:
   `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 MERAVIA_SAVES=<scratch>/saves MERAVIA_LOGS=<scratch>/logs MERAVIA_RUN=<scratch>/run python3 tools/acceptance.py`.
   Exit 0. Fifteen of the seventeen scenes of data/replay/scenes.yaml are "ok": the harness walk, five cave scenes
   (dry chamber, deeper, the tide, kept after a reopen, the marks), wings refused, wings with the means, the dragon
   refused, the wall refused, the ledge, the rockfall, the hermit, the driftwood block, the grounded coins. Two are
   "todo", scenes of a slice the tool counts as not built (tools/acceptance.py BUILT = 2):
   - `song_lure`, "I play a song to lure the sahuagin to me.", ruling yes with no needs: "no sahuagin in a fight
     (no fight)".
   - `shout_watch`, "I shout for the watch!", ruling yes with no needs: "no note says 'watch' (your action could not
     be settled. nothing was spent or moved.)".
   The console is kept at `session-scratch/survey/_evidence_work/acceptance_out.txt`.
   What it shows: with the reading and the ruling supplied, the place side of the goal holds (parts made, kept,
   blocked, refused), and a sensible act that needs nothing and changes nothing is refused in the fixed line. What
   it does not show: anything about the live model.
2. **Counts by script** over data/replay: 326 reading cases, 22 expecting `other`, 14 with a `misread` mark; ruling
   cases 50, 21, 28 and 40 by `grep -c '^- '`; 17 scenes.
3. **Searches** named where they are used (`grep` for f884 and f886, for `result_alone|result_stands`, for the
   switches in data/rules and config.py, for `add_mark`, for `unsettled`).
4. **The acceptance set's builder**, `session-scratch/survey/_evidence_work/make_acceptance.py`,
   which reads nothing from the repository and writes the YAML and the list of section 8.

No test of the suite was run. No model was started. No pod was used.

---

## 10. Not read

In my scope and not opened, or opened only in part. Nothing here was skipped silently.

- **docs/play/2026-11-15_blind_play_journal.md** (111 KB): lines 1 to 60, then its 69 BROKEN notes by search, each cut
  at 600 to 700 characters. Its 58 CONFUSING and 72 GOOD notes were not read. Its causes were taken from
  2026-11-15_play_findings.md, read whole.
- **docs/play/2026-11-16_blind_play_journal.md**: lines 200 to 295 and 421 to 497 were read only where a search for
  BROKEN, TOLD, IGNORED, refuse, remember or promise landed.
- **docs/play/2026-11-24_blind_six**: `rc_addressing.md`, `rc_prose.md`, `h3b_counts.md`, `h4_counts.md`,
  `h7_built.md`, `h7_counts.md`, `h8_counts.md`, `h9_counts.md`, `serve_page.py`, `start.sh` not opened.
  `rc_routing.md` and `rc_quantities.md` read to the end of their first sections only.
- **docs/design/21_play_faults_plan.md**: headings and the first 40 lines. **42_the_playable_hour.md**: only lines 647
  to 674, 700 to 778 and 1015 to 1045. **77_engine_fault_fixes.md**: not its f880, f881, f884 and f887 sections in
  detail, nor its last section on the live play. **73_first_unfamiliar_action.md**: the first 80 lines.
  **64_rebuild_handoff.md**: not sections 2 to 4 and 8 to 14. **10_human_like_testing.md**: to its questions.
  **03_bug_repros.md**: whole.
- **docs/measure/62_trial**: not opened: `c0.md`, `c0-review.md`, `c1.md`, `c1-review.md`, `c1b.md`, `c1b-review.md`,
  `c210-fixes.md`, `r1b-live.md`, `r1c-live.md`, `r1d-probe.md`, `relief-check-plan.md`, `relief-l0.md`,
  `relief-l0-score.txt`, `options-estimate.md`, `handoff-claude.md`, `gate-proposed.md`, `fresh-cases-check-a.md`,
  `fresh-cases-check-b.md`, everything under `bench/` and `scripts/`, and the json and text dumps. Their results are
  cited from doc 64 section 6.6 and from `handoff-next.md`.
- **docs/measure/65_engines_blind_read**: `report.md` to line 45; the three designs and six readings not read.
  **66_goal_scores**: `report.md` to line 50. **65_reader_bench**: `survey.md` to line 40; `plan.md` not read.
  **owner_key_check**: `answers.md` to line 60; `owner-answers.json` not read. **gm_stage1_c153**: `blind_inn.md`,
  `blind_courier.md` and the json files not read. **gm_stage2_c154**: `report.md` past line 40 not read.
- **docs/measure, the rest**: the blind pairs and blind readers files of 2026-11-17 and 18, the model settings and
  Gemma and Qwen files, `2026-11-21_turn_split_4070tis.md`, `2026-11-24_blind_read_first_hour_lines.md`, and the
  `prose_a1`, `prose_a2` and `prose_baseline` folders, of which I opened one night summary. They are about prose
  quality and model settings. `2026-11-12_phase2_pod.md` was read by search for its corpus results only.
- **The December 18 review**: of `checks/` only `history/summary.json`, its first 150 lines; `GUILD.md` past line 60
  (C5 and C6 read, the Changes list not).
- **Corpora**: `data/replay/event_cases.yaml`, `cases.yaml` and `gate.yaml` not opened;
  `ruling_cases_feat.yaml` to line 30; `interp_cases.yaml` read by script, not by eye, but for its 22 `other` lines
  and 14 misreads.
- **Tools**: `tools/interp_corpus.py`, `interp_eval.py`, `ruling_eval.py`, `approaches.py`, `hour_run.py`,
  `turn_counts.py`, `nightbot.py`, `world_report.py` not read; `tools/acceptance.py` in its docstring and by search.
- **Logs of refusals**: none are in git, so none were read. The owner's phone play of 2026-12-10 and the other
  "local evidence" the review cites are outside the repository.
- **What I did not rerun**: the review's probes (its 21 older ones and its fresh ones) against HEAD; the suite; any
  live run.

Changes
2026-12-22 02:43 +0000 | claude fable 5.2 | first writing: the record of failures in play and a candidate acceptance set, for the survey of unintended inputs
