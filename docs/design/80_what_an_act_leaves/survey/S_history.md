# History: every attempt to make Meravia honor and remember an unintended input, and the owner's rulings on it

Area: history. Checkout: `/home/user/dnd_ai`, HEAD `51223b4` (f921, 2026-12-21), branch `claude/trusting-albattani-ihr2uf`.
Read-only survey. Nothing in the repository was edited, no suite was run, no model was started.

## 0. How to read this report

**Marks beside claims.**
- `[HEAD]` verified by me in this checkout at the file and line given.
- `[doc]` read by me in the document and line given (a document's claim about code is the document's, unless also marked HEAD).
- `[measure]` a number from a run, with the record it is in. Every number in this project's record is small: one seed, one AI
  player, or a small paired set. None is a rate for the game. No human player has ever been measured (doc 64:365, 850).
- `[branch]` read with `git show` from a branch that is not an ancestor of HEAD. It is history, not the code under your feet.
- `[not verified]` taken from a document and not checked against code or a record.

**The clone is shallow** (`git rev-parse --is-shallow-repository` = true; 384 commits reachable, the first 2026-10-28).
Feature commits between 2026-11-22 and 2026-12-03 (f589 to f601, f812 to f867, the c210 commits) are not individually in
this log, so those are dated from GOALS.md, the design docs and `docs/design/70_engine_map/S08_history.md`.

**Working definitions** (the task's): UNINTENDED INPUT, HONOR, REMEMBER. Used in those senses below.

**The two "kinds" the record uses** (doc 62:40-63, doc 64:54-56): kind A, the words never reached a rule that already
existed; kind B, the effect had nowhere to land. Most measured live failures are kind A.

---

## 1. The answer in one page

1. **The problem has been attacked at least twelve times in eight weeks, under four framings**, and each framing fixed
   something real and left the class open:
   - a wider ruling (f395's ruling, then `act()` f589 to f603, then feats of the body);
   - a better reading (repairs, the audit, the one reader, Codex's readers, graphs and contracts, trained readers);
   - a better store (situations with parts, objects as entities, trial 62's holds, the engine plan's mover and cause);
   - a better telling (decide then speak, what the turn did, prose the engine backs, the game-master line).
2. **What is live at HEAD for an unintended input is still the f603 path, narrowed since.** One reading into 41 kinds with
   free-string slots (`llm/contracts.py:470-481`, `engine/actions.py:39-51` `[HEAD]`), then `other` goes to one ruling that
   may name only 30 changes on 8 kinds of target (`data/rules/changes.yaml:8-43` `[HEAD]`), on targets that exclude pack
   items, coin, creatures and mounts (`engine/targets.py:6-11, 66-123` `[HEAD]`). A person outside a situation can be
   moved only in belief and feeling (`data/rules/act.yaml:113`, `engine/act.py:612-613`), and a companion not at all
   (`engine/act.py:610-611`) `[HEAD]`. Two Codex features that run for every player narrowed it further: c201 drops any
   change to a loose thing (lying here or carried) unless the typed line matches a verb pattern
   (`engine/act.py:602-603`, `data/rules/act.yaml:37-61` `[HEAD]`), and c181 removed what an improvised success used to
   make true in the world, with its replacement switched off: a ruling's `place_effect` is discarded unless
   `DND_IMPROVISED_EFFECT_CHOICES=1` (`engine/act.py:832-833`, `engine/world_improv.py:264-274`, `config.py:17` `[HEAD]`;
   doc 71:126).
3. **The owner's own first case fails at HEAD.** "I slide my quarterstaff through the two handles to keep the doors shut"
   was played on this engine on 2026-12-03 with a correct ruling supplied: refused as "Your action could not be settled"
   when the ruling says where the staff goes, or the doors barred for good with the staff still in the hand when it does
   not; picking the staff up later leaves the doors barred (`docs/design/72_engine_plan/ACTS_TODAY.md:22-32, 559-608`
   `[measure]`). The fix (stage 4a of doc 72) is designed and rehearsed in a scratch copy and is not built: there is no
   `engine/placing.py`, and `holding.bind`, `holding.move`, `holding.reach` and `holding.resolve` have no caller outside
   tests `[HEAD: grep]`.
4. **The firmest lessons in the record** (each with at least two measured instances, section 5):
   every layer put in front of the engine lost more honest actions than it saved; word patterns keep coming back as the
   judge of meaning; a closed list of effects is a treadmill; the wide ruling does not judge a method and degrades when
   more is asked of it; an effect is written where no later rule reads it; things are built and never connected; paper
   scores and AI panels did not predict play; and better readers did not harm players less (a correct reading still
   harmed the player on 135 of 648 replays, `docs/design/engine_faults_c248.md:16-17` `[measure]`).
5. **The research (doc 65) recommended one offer list plus one general hold store, a graded judge, and the narrator
   naming only listed scenery.** None of it is built as recommended. Its first bench (can the 12B choose a code from a
   list of real size, at three list lengths) was planned and surveyed, and has no result in the repository
   (`docs/measure/65_reader_bench/plan.md:6-9`: "Nothing is built and nothing has been run"). The reader studies that did
   run later (2026-12-05 and 2026-12-06) measured a different thing, harm per reader (T13).
6. **The single most important thing for a designer:** the record contains almost no live measurement of the whole
   chain: an unintended input honored, then read back by a later rule, a second character or a reload, through ordinary
   typed play. The live cases that reached state stopped at the first write (a bench saved as blocked, doc 64:345;
   about 4 of 18 creative attempts changing something real, doc 46:21-23), and where the rest of the chain was looked at
   it broke (the witness "remembered nothing of it" after a reload, doc 64:346; the wedged log was not in the fight's
   ground, doc 46:101-103). Every fuller success is a native path, a controlled run with the ruling supplied, or an
   opt-in pilot behind a switch that ships off. A design is proven here only by that chain, measured on the real model
   through the real turn, on cases it was not built from, before it is built wide.

---

## 2. Dated timeline of attempts

Each row: what it promised, what was built, what was measured, how it ended, the reason in the project's own words, and what
stands at HEAD (with the switch and its shipped value, checked in `data/` or `config.py`, not in prose).

### T0. The first ruling path: f394, f395, f421 (2026-10-29 to 2026-10-31)

- **Promised.** "The world grows to accommodate what makes sense, like a dungeon master; impossible things are refused"
  (GOALS.md:285, slices 0 to 2). Commit d96b2f7, 2026-10-29: "The dungeon master's ruling: try anything sensible, and a no
  in the world's words (f395)". Commit bfac5af, same day: "Go deeper: places are made of parts you can walk to (f394)".
- **Built.** `engine/ruling.py` (`run`, `ask`, `verdict`, `make_room`): one model call returning a `Ruling` (sense yes, cost
  or no; up to 2 `needs` of kind feature, person, thing or way; up to 2 changes to parts of a place; a check and how hard),
  then `engine/world_improv.py resolve`, which read the act's world effect from the player's words (improv.yaml effects) and
  wrote a mark on the place (doc 15:28-50 `[doc]`). f394 adopted parts of wild places from the narrator's passage by regex
  (`adopt_from_passage`).
- **Measured.** 2026-11-12 pod, live: 47 of 50 and 24 of 28 corpus cases right; in a two-hour night 32 of 32 rulings
  valid, median answer 68 tokens, 1.5 s a call on a 4090 (`docs/measure/2026-11-12_phase2_pod.md:24-38` `[measure]`).
- **Its faults, as later documents named them.** A ruled "loose rock" was a mark, a string on the place, shown to the
  narrator and to nothing else (doc 14:40-41). An improvised act was not a deed, so it could never move a situation
  (doc 01:62-65). Three rulings with three formats; combat improvisation had no ruling at all (doc 01:67-73). When the
  ruling call failed an impossible act could succeed (doc 01:75-77; fixed by f559's ask-back, 2026-11-09, GOALS.md:206).
- **Ended.** Retired for typed lines outside a fight at f603 (2026-11-12). `ruling.ask` was kept for road hazards by the
  owner's answer of 2026-11-11 ("Road hazards keep their own ruling call through this phase", GOALS.md:201).
- **At HEAD.** `engine/ruling.py` (387 lines) still serves the road; `ruling` is still one of 17 model tasks asked inside a
  transaction (`tools/sim/prepared_470_test.py` RECORDED, counted `[HEAD]`). Marks are still the only free-text lasting
  store: `scenes/world.py:4490-4495` keeps the last 12 strings per place `[HEAD]`.
- **Lesson.** A success recorded as words is prose as state. Doc 65:383-387 names it: "a hold whose text is read only by
  the narrator is this design under another name".

### T1. The older rebuild plan: Bundles A to F, Stages 0 to 8 (2026-10-31 to 2026-11-10)

- **Promised.** "The model proposes; the engine validates, commits and records. Prose alone never establishes a game
  fact" (doc 64:371-372, quoting the plan, which lives outside the repo). Stage 4: typed creation proposals (create a
  person, a place, an object, connect places, change access) with permission from the situation, and a ruling ladder of
  yes, yes at a cost, not here but elsewhere, no, kept once ruled. Stage 5: narration from committed outcomes, the
  narrator listing what it introduces as structured fields that the engine registers before the passage is shown.
- **Built.** Stages 0 to 3, 6, 8 and Bundle F: seeded dice and replay, one session per campaign, the executor and
  operations, speaker briefs and memory by kind, combat on the executor, llama-server (doc 64:374-386; f433 to f539).
- **Not built.** Stage 4's typed creation proposals and reference layer: "not found built". Stage 5: "Not built"
  (doc 64:384-385). "Not here but somewhere else" is not an answer of the ruling that exists (doc 42:108).
- **Measured.** Consistency only: a 1.5 hour live night of 204 inputs and 1,190 calls replays input for input
  (doc 64 appendix B:371-372).
- **Reason, in the project's words.** "The plan fixed consistency: replay, rollback, one runtime, a budget. Those work.
  It did not build the two stages that are about the open world ... The faults the owner now names sit in those two
  stages" (doc 64:388-391).
- **The owner's ruling it left unbuilt** (GOALS.md:233, the Stage 4 row): "A plausible request (a person, a place, a
  thing, a service, a piece of news, a tie to someone's past) is a question put to the world. The engine rules on it
  from what is already true: yes, yes at a cost, not here but somewhere else, or no. The ruling is kept, a no included,
  so asking again never re-rolls it. ... What is made is real ... never a facade. ... It is bounded, and what is never
  visited fades."
- **Lesson.** The safe half was built and the creative half was deferred twice (Stage 4, Stage 5). Doc 41:66-73 found
  "what the narrator names: four plans, three timings", none finished.

### T2. Situations with parts and open resolution: f540 to f557, f597 to f600, f619 (2026-11-07 to 2026-11-13)

- **Promised.** The owner, 2026-11-08: "The goal should be that the player can tackle this however they want"; "A
  situation's parts are the world's facts, never a menu of ways: anything the player tries is ruled on by the model as
  dungeon master against them, can move or end the situation, and the engine keeps what changed" (GOALS.md:214). "The
  model interprets consequential actions and proposes causally linked changes. The engine validates prerequisites,
  presence, knowledge, authority, resources, and established world facts before committing them. Every consequential
  act persists as an event, including those awaiting interpretation" (GOALS.md:213).
- **Built.** Parts (people, stakes, wants, conditions, evidence) proposed by the model at birth and checked; a ruling's
  changes checked as a chain (f547); the gate (f597); the end read from the world (f598); parts for every tier (f599);
  an act moves a situation (f600); what follows from a change (f619).
- **Measured.** Thinking for the parts call preferred in 14 of 58, 11 of 58 and 21 of 60 reads, all under the 60% bar
  (GOALS.md:208). Births: 0.79 calls and about 17 s of the minimum card a game day (phase 2 pod:99-108). Acts on things
  and situations: 21 of 21 right on sense, 1 or 2 with the wrong changes (the granary's stallholder never made safe)
  (pod:239-256).
- **Ended.** Kept and shipped. It is the best REMEMBER the engine has outside a fight: typed parts, closed lists, kept
  rulings (24 a situation, `data/rules/situations.yaml:315`).
- **Gap found later.** Deeds waiting for a ruling the turn had no budget for are capped at 4 and the oldest is evicted
  (`data/rules/situations.yaml:316` `[HEAD]`); the 2026-12-18 review reproduced two gifts permanently losing their
  chance to matter (B7, `[branch]` CONTINUITY.md). That is against GOALS.md:207: "A queued event may lose its priority,
  never its unresolved meaning".
- **Lesson.** Where the world's facts were typed and the model only chose among change words that land on named parts,
  the ruling judged well. The design does not reach anything that is not a part of a live situation.

### T3. One ruling for every context: docs 01, 02, 14 and `act()`, f589 to f603, tuned f606 to f619 (2026-11-09 to 2026-11-13)

- **Promised (doc 02:1-5, 44-97, 140-161).** One call for improvisation outside combat, in combat and against a
  situation; a closed `changes.yaml`; targets by code; action tags and generic states (hindered, blocked by tag) so
  "blind the cyclops", "gag the cultist" and "ground the dragon" work "for any target, without a rule per case"
  (doc 02:250-252); creature parts with durability; a fast path by embedding; a kept ruling per act.
- **Built (doc 14:66-220).** Outside combat only: objects as entities (f592), targets by code and `changes.yaml` (f593),
  `ActRuling` asked before the transaction and kept (f594), `act()` behind a switch (f595), an act that waits for its
  ruling (f596), the measure (f601, f602), the switch flipped (f603, commit cec4ca7, 2026-11-12).
- **Never built.** Doc 02's steps 5 and 6 (combat), action tags, generic states, `can_take` and `tag_mod`, parts with
  durability, the fast path. `data/rules/changes.yaml:5-6` still says the fight's changes "come with the fight (phase 4)"
  `[HEAD]`. Doc 41:28-37 (2026-11-22): "Combat has no plan, and approved work waits on it." Doc 43 (combat on the
  ruling) is a proposal the owner has not read (00_start_here.md:77).
- **Measured (`docs/measure/2026-11-12_phase2_pod.md`).**
  - First run: "the act ruling judges well but often gives no ruling": 67 valid answers of 179 attempts; "about one
    improvised act in four found no ruling in play" (pod:30-41). Causes: 77 answers cut off in loops in a free-text
    field, 28 invented change words such as "cleared", 32 nos with no answer, about 17 targets named in words (pod:43-50).
  - After f606 (a grammar made for the call): 198 of 198 valid; 47 of 50, 26 of 28, 21 of 21 on sense (pod:165-171).
  - A grammar that let `requires` name only capabilities made the engine refuse correct rulings: 7, 7 and 11 false
    rejections until one line was changed (pod:156-163).
  - "beyond", the level for an attempt past anyone, chosen 0 times in 198 rulings (pod:247-249).
  - The model's difficulty says little: fair 88 times, hard 9, easy 8 (doc 19:25).
- **Ended.** Kept; it is the only path outside a fight. The owner, 2026-11-12: "Yes, flip the switch" (GOALS.md:185).
- **Reason for its shape, in the project's words.** "Outside combat only. Combat's improvisation, action tags, generic
  combat states and creature parts are phase 4" (doc 14:61-62).
- **At HEAD.** `engine/act.py` (1,429 lines). Kept rulings: 64 a character, 60 days (`data/rules/act.yaml:8-10`). Waiting
  acts: 3 a character, 3 tries, lapse after 12 hours (`data/rules/act.yaml:105-110`). The switch `act.yaml enabled` is
  gone (retired with the old path, GOALS.md:185; no `enabled` key in `data/rules/act.yaml` `[HEAD]`).
- **Lessons.** (1) Mechanical failures of a structured call are fixed by a grammar, completely. (2) Judgment failures are
  the model's "settled readings" and survive every tuning pass (pod:254-256). (3) The vocabulary is the ceiling: the
  model reached for "cleared" and "safe" where the list had "lifted", and the engine dropped the change (pod:52-62).

### T4. Feats of the body: f623 to f627 (2026-11-13 to 2026-11-14)

- **Promised (doc 19:1, 56-76).** "The model says how big, the engine says whether a body can": the ruling names a feat's
  kind and size; a table in data bounds it by the character's body; past the limit is a no, never rolled.
- **Built.** The table, the bands, falling, the warned death (f623); the field taken out again (f624); the engine numbers
  a ruling's changes (f625); a measuring tool (f626); two small calls built and not wired (f627).
- **Measured (three pod sessions).**
  - Field inside the ruling: a feat named on 44 of the 99 lines that are no feat; rulings with no `why` rose from 5 of 70
    to 31 of 68; every ruling with two or more changes numbered them all 1; 8 rulings a pass asked again (doc 19:371-399).
  - Asked alone: a feat named on 17 or 18 of 99; kind right on 36 or 37 of 40; 0.41 to 0.44 s a reading (doc 19:467-486).
  - Two calls as play would make them: gate missed on all three conditions (35 of 40 against 36; 4 and 3 fair acts refused
    an ordinary body against at most 2; the portcullis not refused at 800 lb) (doc 19:583-590).
- **Ended.** The owner, 2026-11-14: "We will leave it for now" (GOALS.md:183). Built and called by nothing:
  `engine/body.py:49-52` `reading()` returns an empty `Feat()` `[HEAD]`.
- **Reasons, in the project's words.** "So the field does not stand as built ... the field in the ruling is what moved
  it" (doc 19:401-403). "The size is right to a range, and the table decides at a line" (doc 19:652). "f623 was wired
  first and measured after, and had to come out" (doc 19:534).
- **Lesson.** Adding one field to the wide ruling damaged the rest of the ruling. The same question asked alone, narrowly,
  was far better. A model's number is a fair guess; a rule that flips yes to no on one side of that number is unfair.
  The owner was offered "sizes the world already holds" as a way on (doc 19:675-677); it was not taken up.

### T5. The fault rounds after the first live plays: doc 21, f643 to f716 (2026-11-15 to 2026-11-16)

- **Promised.** Fix each class the two live plays found (about 70 faults), "tested on a case other than the one that
  found it" (doc 21:15-17).
- **Built.** Groups A to D and F. Among them f699 (an audit may add a step the player's own words ask for), f702 to f706
  (a sight kept on its road, an act's outcome always told, Q34: the kit an act leans on is carried or refused).
- **Ended.** Stopped by the approach review (T6): "About 30 of the roughly 70 features since the live plays began (f643
  to f716) are 'a line that says X was read as Y'. Each was built as a class, but the classes are narrow, and natural
  language has no end of them" (doc 26:28-30). "This session's own f716 added two more patterns that read the line for
  camp words. It was built in the house style, and the house style is the cause" (doc 26:77-78).

### T6. The approach review and the one reader: docs 26, 39 (2026-11-17, approved 2026-11-22)

- **Promised (doc 26:145-163, doc 39:32-52).** The line is read once by the model; every slot is an id the engine
  offered, held by a grammar built for that line; each step says which words it stands for; an intercept becomes an
  offer; handlers stop reading the text. "The pattern count falls to zero, a subsystem at a time."
- **Approved.** The owner, 2026-11-22: "Changing this system to a reader that interprets meaning is something I think we
  should do regardless of how the second hour of the session goes" (GOALS.md:162).
- **Built.** Nothing of the framework. Doc 42:100 (2026-11-23): "No switch exists and nothing of doc 39 is built".
  At HEAD the slots are still free strings and the catalog has no typed slots (`llm/contracts.py:470-481`,
  `engine/actions.py:39-51` `[HEAD]`). 00_start_here.md:66: "Approved and never built: doc 39".
- **Measured.** The baseline only: 216 of 252 corpus lines read right live (86%), on the lines the repairs were written
  against; the repairs changed the model's reading about 120 times in 252 lines
  (`docs/measure/2026-11-17_reading_baseline.md:8-21` `[measure]`).
- **Why it was not built, in the project's words.** It "has to build the smallest framework first (4f). That is the
  largest and least certain piece of the plan" (doc 42:100); doc 42 put it last in step 4 as "an experiment nothing else
  waits on" (doc 42:42); then the scope froze, then the sandbox and the rewrite took the line.
- **What review 26 ruled out, and why** (doc 26:132-141): the model as dungeon master calling the engine as tools ("many
  calls a turn on a 12B model: slower and less reliable, and it gives up 'the engine decides'"); a larger or hosted
  model (the owner's decisions); a parser with menus (pillar 2); checking harder afterwards with a second model call
  ("a 12B judge is itself unreliable").
- **Lesson.** The cure for the oldest complaint has been approved for a month and has no line of code. Doc 70:146 lists
  eight documents that name the same fault.

### T7. Decide then speak: doc 28 A6, f723 to f729 (2026-11-17 to 2026-11-22)

- **Promised.** The engine decides what a person shares and how they take a line; the model only says it; the news leak
  ends; the largest prompt shrinks (doc 26:167-169).
- **Built.** Behind `data/rules/reply.yaml decide_then_speak`.
- **Measured.** The owner's blind reading preferred the new speech in 6 of 18 pairs (33%) against a bar of 60%; the new
  reply was marked as reading like a machine's 10 times against 5
  (`docs/measure/2026-11-18_blind_reading_owner.md:6-8` `[measure]`).
- **Ended.** The owner, 2026-11-22: "okay yes close it" ... "what a person does with a line is chosen by the engine as a
  slot of doc 39's people group, not by a second model call" (GOALS.md:164).
- **At HEAD.** The switch ships `false` (`data/rules/reply.yaml:8`) and the path is still in the code
  (`engine/reply.py:19-21` `[HEAD]`), though the ruling says "the switched-off path is removed in a feature of its own".
- **Lesson for this problem.** The verdict was on how the speech read, not on whether the engine may hold what a person
  now believes. It does not forbid engine-held beliefs; it forbids a second model call before each speech.

### T8. The outcome first, and the playable hour: docs 37, 40, 42, 43 (2026-11-22 to 2026-11-24)

- **Promised.** "For trades, items, kills and refusals the engine states the result before the prose, and the prose may
  not contradict it" (GOALS.md:161). One record of what the turn did (doc 40). A creative solution whose change "a later
  rule reads" (doc 42:82-83: "A success that changes nothing a later rule reads does not pass it").
- **Built.** Doc 40 step 0 (f806); doc 37, three of six; the improvisation review's six fixes R1 to R6 (f812, f823 to
  f827; doc 42:750-755): a known part is reached before any search; an act's dependencies hold through a partial result;
  an assault needs an applied effect, not the reader's mark alone; a line in which nothing was said leaves no claim in a
  person's memory; a counting tool; recall that says who told what, behind `memory.yaml recall.attributed`, off.
- **Not built.** Doc 42's 4a (a creature and the mount in `targets_for`), 4b to 4d (the fact pass, rows for every step,
  the result ahead of the passage), 4f and 4g (the reader's slice), 5p, 5a and 5b (a thing named and not offered made real
  at first use; an invented person made real when spoken to) are all "planned" (doc 42:728-739).
- **Measured.** Six blind Sonnet players, 2026-11-24: "the game understands creative lines and describes them, but rarely
  makes them count. Of 18 situation attempts by an assigned way, about four ended with something real changed by that
  way" (doc 46:21-23 `[measure]`). The largest class: "The story says it happened; the engine says it did not" (15 lines,
  doc 46:27).
- **The plan's own limit, in its words.** "The hour's fights will be readable, not yet inventive ... A song, sand in the
  eyes or a lit torch still become one of eight effects, whatever the creature" (doc 42:1329-1331). "The creative test is
  judged outside fights first" (doc 42:87).
- **Not taken by the owner, 2026-11-23.** "Witnesses remembering an act first hand from its applied effects, the larger
  change the review asks for" (GOALS.md:159). The live case behind it: a bench wedged across a passage was saved as
  blocked, and after a reload the witness "remembered nothing of it" (doc 64:345-346).

### T9. Codex's sandbox, c100 to c209: the game-master line, deeds, the action graph, the action contract (2026-11-26 to 2026-11-30)

- **Promised.** Docs 54, 57, 58 (the game-master line): carry the player's clauses, conditions and exclusions to the
  system that owns them; account for the whole line before any step can vanish; verify the actual writes; an advisory
  page checker. Doc 59: every consequential act has an actor, the words that authorize it, a committed result, an
  audience. Docs 55, 56: a repair leaves a capability a later action can use. Doc 61 (the action contract): one typed
  envelope from the declaration to the owning rule, a rule registry, a backward planner.
- **Built.** 95 features, as two squashed commits. 34 run for every player, 11 in part, 37 sit behind switches that ship
  off, 13 are tools or tests (doc 71:15-16, 58-63).
- **Measured (doc 64:393-420, appendix A section B `[measure]`).**
  - The action graph (c200): 0 of 24 feasible requests, 4 or 5 of 20 ordinary controls.
  - The action contract (c208, c209), one live hour, both arms: 0 of 109 declarations gave a playable offer or an action;
    0 calls ever reached the rule compiler; the binder refused the reading ("A role does not identify this public
    referent" 43 and 46 times; "copied evidence does not match the declaration" 17 and 19).
  - A second reader on journeys lost 5 of 5 trips and 6 of 6 sales. A second check withheld 3 of 3 feasible repairs.
    A small-model checker objected to 4 of 4 correct payouts.
  - The write check that compares what was written with what the chosen rule may change (c182): three injected faults
    rolled back, no honest action lost.
  - Rich narrator context plus an exact outcome: 21 of 30 good pages against 18 with a short brief.
  - A page-checking helper: 4 of 8 verdicts right.
- **Ended.** Claude's review of 2026-12-01: overall C minus, "diagnosis A minus, convergence D" (doc 64:396). Verdicts:
  build the write check, one reader with the engine's real options, deeds owned by their character, consequences stored
  where later rules read them; drop second opinions and vetoes, strict word-span front doors, a reader per domain, a
  narrator composer (doc 64:400-417). Codex's own decision, 2026-11-30: "Return primary development to Meravia's
  ordinary play path ... End the action graph, multi-pass GM and helper veto as candidates for the global default this
  milestone" (doc 64:459-461).
- **At HEAD.** The losing arms are still wired: `config.py:2-3` (`DND_ACTION_CONTRACT_PILOT`), `:17`
  (`DND_IMPROVISED_EFFECT_CHOICES`), `:25-26` (deed first, prepared offer), `:124` (compound routing) `[HEAD]`. Their
  removal is doc 72's Stage 0, approved for after B3 and before B5 (D36, doc 72:3903), not done.
- **The four cautions the record draws** (doc 64:498-509): paper scores did not predict play (a design scored 91 to 93 and
  completed 0 of 24); no panel thought any design could carry the whole project; the contract's own panel named the step
  that then failed (ordinary words to a typed effect); no round looked at any system outside the project.

### T10. Trial 62, holds and freeing them: docs 62, 62a, c210 (2026-12-01 to 2026-12-02)

- **Promised (doc 62:9-12, 102-151).** Native rules first; for a fact no native rule owns, a condition: a short text the
  model proposes, on a holder, with a weight from a closed menu (modifier, blocks one named action, enables, hides or
  reveals, trigger, need), a lifetime, who can perceive it. "No new model call." The owner, 2026-12-02: "this new method
  of holds and freeing holds is the rewrite" (doc 64:39-40).
- **Built.** One weight (a need), one kind of holder (a traveler at a road stop), one placer (the road's own event), one
  way out (an attempt). 25 commits, 12,434 lines with tests and tools (doc 65:116-124). No hold has ever been placed by a
  player's act.
- **Measured (doc 64:524-536; `docs/measure/62_trial/`).**
  - R1 live: 0 of 4 in both arms; the binder demanded an exact copy of the player's words and the reader's copy lacked the
    leading "I" in 5 of 8 runs. The page claimed a release in both arms.
  - R1b: conditions settled 5 of 8, native 0; "Every settlement was the default check's die. No model judged the method."
    Invented watchmen on 15 of 26 and 13 of 15 pages.
  - R1c: the ruling answered relief 8 of 8, always "strength, hard".
  - R1d: "stuff my pack under his head so hes comfy" settled the need and paid 163 coins.
  - The relief check (one narrow call before any die, able only to withhold): 2 wrong of 96 on a bench, 4 wrong of 96 in
    the game, 0.40 s a call; unqualified help 8 wrong of 12, the bar missed, and by the rule written before the run
    nothing further ran.
- **Ended.** "It has not passed its gate" (doc 64:43). Switch `data/rules/road.yaml:10 condition_needs: false` `[HEAD]`.
  Never run: the twelve frozen fresh cases, triggers, combat, two conditions together, a human player (doc 64:542-543).
- **Reasons, in the project's words.** "The weak point was never the store. It was who judges that an attempt relieves
  the need" (doc 64:547-548). "The method names the cheap half. Holding is solved everywhere. Judging a freeing is
  solved nowhere" (doc 65:666-667). "Its most expensive mistake was building for a day before the first live run showed
  the binder refusing honest words" (doc 64:893-894).
- **A fault in what was built.** The hold is stored in the acting player's road data, not on its holder:
  `engine/road_rescue.py:8-22` writes `road["aid"]["condition"]`, read back through `ws.player_of(actor_id).road["aid"]`
  (`:138`, `:170`) `[HEAD]`. "For a goal of multiplayer this is the wrong place" (doc 65:92-95).

### T11. The handoff, the research and the proposals: docs 64 to 69 (2026-12-02)

- **Doc 64** (handoff): the record of everything above, checked once (five claims corrected).
- **Doc 65** (research): section 6 below.
- **A blind reading of three engine designs** (`docs/measure/65_engines_blind_read/report.md:19-42`): present engine 35,
  prototype (holds) 47, the proposal 62 of 100; "no design reached 'likely to work'"; and it "was not blind to age": all
  six readers guessed the order (report:99-113). Five of six found that the proposal could not take or make a thing.
- **Doc 66** (things taken and made): the fleece "did not fail for want of a new idea. It failed on a branch written to
  keep nothing"; 33 recorded cases around taking, picking up and making things, 20 failed (doc 66:16-27).
- **Doc 67** (the engine proposal, three drafts in one day): "This document has been broken by every reader so far"
  (doc 67:1705); "a sound direction, but not yet a guide anyone could build from" (doc 67:1956); "Paper has stopped
  converging for the hard parts" (doc 67:1977).
- **Docs 68, 69**: step designs fitted to code the working line did not have; "do not survive as they are" (doc 70:84).
- **Ended.** All proposals. Doc 67 "stays as the direction for what a player can do" (doc 70:465).

### T12. The engine map and the engine plan: docs 70 to 73 (2026-12-03 to 2026-12-04), builds B1 to B4 (2026-12-08 to 2026-12-15)

- **The owner, 2026-12-03** (doc 70:21-28): "We have done a few iterations of building then rebuilding because planning
  fell short. I want to really drill down and make sure that we have a concrete plan before moving on." "I want this
  iteration to require more tweaks and refinement not a full rewrite. I would rather spend a longer time planning now
  then another rewrite later." "If a past part of this project needs to be rewritten as well to fix the long term
  vision of this project I would want to do that now when it is least expensive."
- **Promised (doc 72:92-108, 180-192).** Not a new engine: seven commitments added to this one (a step is bound before it
  acts; one list of what a character can reach and one resolver; one mover; a result declared; one view of what holds on
  a person or thing; a rule in three parts; the acting character's id throughout), and "after the first kind is moved,
  one unfamiliar action is taken end to end, before the other kinds" (the owner: "yes reorder it").
- **Built at HEAD.** B1 c267 (2026-12-08), B2 c268 (2026-12-08), B3 c269 with c270 and c273 (2026-12-11), B4 c307
  (2026-12-11 to 2026-12-15): `engine/holding.py` (`reach` :156, `resolve` :199, `bind` :330, `move` :541),
  `engine/results.py`, `data/rules/moves.yaml`. No handler calls `bind` or `move`: a grep for `holding.move(`,
  `holding.bind(`, `holding.reach(`, `holding.resolve(` outside `tools/` returns nothing, and `results.result(` is called
  only inside `engine/holding.py` `[HEAD]`. (B3's paired inventory changes, c270 and c273, do run.) The 2026-12-18 review
  says the same: "I found no direct ordinary call to holding.bind or holding.move in this revision" (`[branch]` REVIEW.md).
- **Not built.** B5 (`drop` and `discard` moved), Stage 0 (the 50 switched-off features removed), stage 4a (the staff),
  stage 4b (the same for an ordinary player: "Not ready ... The safeguard of intent is not designed, nothing was
  measured with a model, and about twelve existing code paths would ignore a bar", doc 72:84), stages 5 to 8 ("Not
  designed", doc 72:88): the other kinds, "Holds, the rest", "The one reader", "Asking the world as one mechanism".
- **Measured.** Scratch runs with the stand-in model and supplied rulings; the suite on scratch copies (930 and 925 of
  948). "Everything about the real model's reading is `[unmeasured]`" (doc 72:4040). "By the owner's bar stage 4a is not
  yet 'concrete': five blind reads in a row found a fault of design in it" (doc 72:3943-3944).
- **What stage 4b admits it cannot check** (doc 72:3589-3601): M1 the relation (through the handles, or beside the
  doors: "The engine cannot tell this line from the slide"), M2 done or only spoken of, M3 the means and the keeper,
  M4 direction. Its name checks C1 and C2 "can refuse an honest line": "I shove the boat pole through the handles" names
  no part and is refused whole (doc 72:3584-3587).
- **Lesson so far.** The plan is the most careful in the record and is three weeks old with four passive builds landed.
  The first player-visible unintended input it would honor (the staff) is two unbuilt stages away, and the second
  (anything that is not a thing set at a part) is in stages that are not designed.

### T13. The reader studies, the correct-input test, the label specification, the engine fault fixes (2026-12-05 to 2026-12-10)

- **Measured.** "Both reader studies of 2026-12-05 and 2026-12-06 found that better readers do not harm players less.
  The game's own reader A harmed 168 of 648 replayed reads; the best trained reader (T2) harmed 178; the best untrained
  ones harmed 191 and 205" (`docs/design/72_engine_plan/CORRECT_INPUT_TEST.md:13-16` `[measure]`).
- **The correct-input test (c248).** Owner-checked gold readings for 216 AI-written lines, three seeds each, fed to the
  engine with the stand-in: "135 of 648 replays still harmed the player (20.8%, on 45 of 216 lines)". First wrong step:
  handler 45, the action format 21, repair 15, lookup 12, unknown 42. The repair table "added 15 joint harms (5 lines)
  and removed none". The action format "loses a structured detail on 193 of 263 steps (the `at` role has no slot at
  all)" (`docs/design/engine_faults_c248.md:16-23, 90-91, 142-144` `[measure]`).
- **The label specification** (approved by the owner 2026-12-06, `docs/design/72_engine_plan/LABEL_SPEC.md:3`): one
  record of what a line means: steps with their exact words, kind, roles by code, amount, conditions, exclusions, and
  whether the line does, asks, is meta, or cancels. "Label once, render many." It is the only owner-approved statement
  of what a correct reading holds.
- **Built on main.** f880 (a move whose destination is a way out leaves by it), f881 (the reader shown the ways out,
  behind a key shipped off), f882, f885 (two improvised steps of one line each get their own ruling), f887 (five plan
  repairs the owner ruled against removed).
- **Built on a branch that is not merged** (`origin/claude/elegant-dirac-342b9d`, 2026-12-06 to 2026-12-10 `[branch]`):
  f884, f886, f888 to f897, among them f894 "a thing the player holds is named by its code and used, not made again",
  f895, f896 "what is the character's and here is shown by a code, and an act that uses it stands", f897. Doc 72's D30
  (owner, 2026-12-09) says of them: "Turn on or remove f894 to f897."
- **Lesson.** The handlers and the action format, not only the reader, lose what the player asked. A design that
  improves reading and keeps the 41 handlers' own finders, repairs and free-string slots inherits about a fifth of the
  harm on lines read perfectly.

### T14. Trained readers and tuning trials (2026-12-09 to 2026-12-13, `[branch]` `origin/codex/gemma-tuning-trials`)

- **Measured.** On 63 real reader lines graded by the owner: the shipped reader 35 of 63 (11 of the 31 long ones); the
  trained reader P 45 of 63 (18 of 31); a research reader T2 with a fuller answer 48 of 63 blind, 53 of 63 on the amended
  key (`docs:measure/2026-12-gemma-tuning-trials.md`, rows "63 real reader lines" and "Research reader T2"). The
  2026-12-18 review adds: on 200 deliberately hard single inputs the baseline made 30 wrong acts and P 17.
- **Ended.** Not shipped: no adapter is named in `data/runtime/` or `data/rules/` `[HEAD: grep]`. The review's advice:
  "keep the improved reader as a serious candidate", prioritised only when "the remaining failures start mostly at
  interpretation".
- **Lesson.** On real lines the shipped reader is right a little over half the time (35 of 63), far below the 86% of the
  corpus the repairs were written against. Doc 65:884-886 notes that a trained reader copied the player's words exactly
  on 40 of 40, which overturns "word spans should never again be the binding" for a trained model only.

### T15. The latest review (2026-12-18, `[branch]` `origin/codex/project-review-2026-12-18`, main at acda4371)

Forty numbered findings, reproduced on the build three commits before HEAD's lineage. The ones that are this problem:

- **A6. A refusal becomes a permanent physical fact.** "I drop a rope beside the fountain" with an empty pack: the handler
  refused, then the reader's free-text `mark` was written to the place anyway: "You aren't carrying that." and
  "Remembered here: A coil of rope lies by the fountain." Verified at HEAD: `scenes/world.py:4138-4139` writes
  `intent.mark` after the step with no test of whether the step was refused. It is skipped only for a recorded
  inspection, for an act whose outcome was already checked (`_improv_outcome_checked`), or when an unsettled improvised
  act returned early (`:4130-4131`). The write is `add_mark` (`:4490-4495`) `[HEAD]`.
- **B5, B6.** A repair deletes a separate walk ("I ask the smith about fishing. Next I enter the Tilted Plough") or a
  question followed by goodbye; the accounting of the line then starts from the already shortened plan.
- **B7.** Deeds evicted while waiting for a ruling (T2 above).
- **A1, A2, A3, A5.** A handler's fallback picks a different person, contract or seller after the reader got it right.
- **Its challenge to the plan:** "Put irreversible wrong actions ahead of the next broad migration"; "Do not add another
  universal interpreter"; "A detail can stay prose until it changes the player's options, possessions or expectations of
  a promise. At that point give it a real location, participant, state and applicable action, or an intelligible
  obstacle"; count "valid unanticipated approaches that actually changed what happened next. Otherwise a game that
  refuses everything can appear reliable."

---

## 2b. The path an unintended input takes at HEAD (anchors only; other readers trace it in full)

1. `scenes/world.py:2899 turn` opens the input; 13 intercepts may take the line first (count as of 2026-12-03, S02;
   not recounted here).
2. `scenes/world.py:3659 understand` and `:5103 interpret`: one model call into a plan of `ActionIntent` steps
   (`llm/contracts.py:470-481`: a closed `kind`, free-string slots, a free-text `mark`); candidates are cut first by
   shared words and an embedding floor (`engine/candidates.py:1-12`); then plan repairs and, on a flag, the audit.
3. `scenes/world.py:3972 run_step` dispatches each step to `on_<kind>` (`:4129`). A line that fits no kind is `other`.
4. `scenes/world.py:7339 on_other`: camp and rest words and a clue underfoot are tried first, then
   `act.act(self, self.acting, intent.summary or text, text)`, "the one ruling outside combat" (f603).
5. `engine/act.py:766 act`: `engine/targets.py:66 targets_for` numbers what can be named; `:288 ask` makes the one
   `act_ruling` call under a grammar built by `:166 shape`; a kept ruling is reused with no call.
6. `engine/act.py:821 decide`: discards a `place_effect` unless the trial switch is on (`:832-833`); `:467 validate` and
   `:569 _chain` check each change in order and drop what fails, among them any change to a thing the typed line's verb
   does not establish (`:602-603`).
7. `engine/act.py:1133 resolve` rolls and `:1331 apply` writes each kept change through the game's own writers. If
   nothing is left: "Your action could not be settled. Nothing was spent or moved." (`data/rules/act.yaml:24`).
8. The narrator is told "THE GAME HAS DECIDED ... WHAT IS DIFFERENT NOW" or "WHAT DID NOT HAPPEN" (wording as recorded in
   ACTS_TODAY.md:299, 308).
9. Back in `run_step`, the step's free-text `mark` is added to the place's last 12 marks (`scenes/world.py:4138-4139`,
   `:4490-4495`).

In a fight the path is different: `scenes/combat_scene.py:173 read_effect` picks one of eight effects by likeness.

## 3. What the record says HEAD does with the task's example lines

This is the history's evidence only (other readers cover the code paths in full). Each line cites the record and my spot check.

| Unintended input | What the record shows | Evidence |
|---|---|---|
| "I slide my staff through the handles of the double doors" | With a correct ruling supplied: refused ("Your action could not be settled. Nothing was spent or moved.") when the ruling moves the staff, because c201's verb pattern does not hold "slide ... through"; or the doors barred for good with the staff still in the hand. A barred door does not stop a walk to the cellar behind it. After the staff is carried to another town the doors stay barred. | `[measure]` ACTS_TODAY.md:22-32, 387-393, 559-608, 691-694. `[HEAD]` `data/rules/act.yaml:54` (the only `moved` pattern: move, drag, haul, lift, push, set, place, lay, put, carry, shift ... to, on, onto, at, into, beneath, under, beside), `engine/act.py:602-603` |
| "I hide my purse under the loose floorboard" | No path. `hidden_here` lands on an `object` only; coin and pack items have no code an act can name. | `[HEAD]` `data/rules/changes.yaml:43`, `engine/targets.py:6-11`; `[doc]` doc 64:294-295, doc 72:200 |
| "I carve my initials into the table" | A part may become `marked` (no end, no rule reads it beyond showing "marked"), or the line leaves a free-text mark among the place's last 12. | `[HEAD]` `data/rules/features.yaml:118`, `scenes/world.py:4490-4495` |
| "I tell the innkeeper I am a tax collector" | A belief can change: outside a situation an act may move a person only to `believes`, `doubts`, `warmer`, `colder`, `afraid`, `angry` or `grateful`, "each through its own writer (a told memory, a mood, trust)"; willingness and deeds belong to a situation's people. By the owner's ruling a lie changes what someone believes, never what is true. Since f825 a line in which nothing was said leaves no claim. Whether any later rule reads the told memory, beyond speech, was not established here. | `[HEAD]` `data/rules/act.yaml:111-113`, `engine/act.py:612-613`; `[doc]` GOALS.md:213, 210, 159 |
| "I promise the smith ten ore by week's end" | By ruling it is "remembered as a claim by the one it was made to; the engine judges only the obligations it makes". No obligation with mechanical force. A measured hazard on the same seam: a reply's `they_promised` field saved a false first-person promise because the word "promise" appeared. | `[doc]` GOALS.md:225; doc 64 appendix A:381 |
| "I adopt the stray dog and call it Biscuit" | No path. An act's targets hold no creature and no mount; a change on a companion is dropped ("a companion is moved by their own story, never by a ruling"); `joins` lands only on a situation's person. Doc 42's row 4a (a creature in `targets_for`) is "planned". | `[HEAD]` `engine/targets.py:66-123`, `engine/act.py:610-613`; `[doc]` doc 42:194, 728 |
| "I snuff every candle in the room" | A part may become `dark` (no end). "All of them except" has no design ("a line about many things is one step each, up to 15"). | `[HEAD]` `data/rules/features.yaml:110`; `[doc]` doc 67:1778 |
| "I tie a rope across the alley" | "A snare cannot be set at all. No change in the list says a trap or a made thing is now here ... and a ruling that changes nothing is not settled." A rope in the pack "stops being nameable the moment it is picked up". Triggers are designed in doc 62 and never built. | `[measure]` ACTS_TODAY.md:54-58; `[doc]` doc 64:110-113 |
| A back room, a blacksmith, a rumour | The ruling's `needs` can make a part, a person or a thing, at most 2 a ruling. Towns and buildings do not grow parts. People ruled into a place are capped at 2 a day, and the count is kept on the scene object and starts again at a reload. "Not here but somewhere else" is owed and not built. News and ties "have a frame and no rule". | `[HEAD]` `engine/features.py:68-73`, `engine/ruling.py:273, 343`, `engine/actor.py:241`; `[doc]` doc 42:108, doc 67:1774, doc 05:14-17 |
| Pocketing a bit of scenery (the fleece) | The pick-up's last branch tells the narrator to describe it and keeps nothing: "Either way nothing goes into their pack." Later: "You don't have that to show." | `[HEAD]` `scenes/world_prompts.py:128-131`, `scenes/inventory_actions.py:884, 597`; `[doc]` doc 66:44-62 |
| An improvised act in a fight | One of eight effects, chosen by embeddings over eight descriptions, then word matching, then "distract". "Nothing about the creature matters ... A lit torch is a word." | `[doc]` doc 43:21-36; `[HEAD]` `scenes/combat_scene.py:173, 1105` |

---

## 4. The stores an improvised act has been given, across the history

| Store | Written by | Read by | Survives load | Cap | Binds later actions, or words only |
|---|---|---|---|---|---|
| A place's `marks` | `scenes/world.py:4490-4495 add_mark`, from the reader's `mark` field (`:4138-4139`), `world_improv.land` (`:190`) and `ruling.make_room` | The narrator's brief ("LASTING MARKS ON THIS PLACE", `scenes/world_prompts.py:224`) and, loosely, `engine/objects.py` | Yes | Last 12 strings a place | Words only. "No rule reads a mark as state" (doc 64:281-283) |
| A part's states (`data["now"]`) | `features.change`, from an act's `state` or `access` change | The walk to that part (`open_now`), the narrator | Yes | 10 states (`data/rules/features.yaml:108-118`); lit 8 h, blocked 24 h, barred until undone | Binds a walk to that part only; no link to what holds it (ACTS_TODAY.md:36-40) |
| Loose things (entities of kind object) | `objects.make` from a ruling's `needs` | Pick up, the act's targets | Yes | 12 unowned a place, 4 carried, fade after 30 days (`data/rules/objects.yaml:18-20`) | Yes for being there; `data["part"]` goes stale when carried (ACTS_TODAY.md:59-61) |
| Kept rulings | `engine/act.py` (f594) | The same act in the same circumstances | Yes | 64 a character, 60 days (`data/rules/act.yaml:8-10`) | Binds the ruling, not the die: "the die is rolled again on every attempt" (65 blind read report:190 `[doc]`) |
| A waiting act | f596 | The next input's edge | Yes | 3 a character, 3 tries, 12 h (`data/rules/act.yaml:105-110`) | Yes |
| A situation's parts and changes | `situation_parts.keep_changes` | The end reading, speech, requests | Yes | Window 40 changes, 24 kept rulings, 4 waiting deeds (`data/rules/situations.yaml:314-316`) | Yes, the strongest |
| The world's effect rows (closed, danger, signal) from an act's words | `world_improv.land` then `apply_changes` (`engine/world_improv.py:170-194`) | Pulse, roads | Yes | By end time | Was binding at f603; for players it is now reached only through `offer_effect`, which returns at once unless `DND_IMPROVISED_EFFECT_CHOICES=1` (`engine/world_improv.py:264-274`, `config.py:17`, `engine/act.py:832-833`) |
| The road need (trial 62) | `engine/road_rescue.py:8-22` | Road settlement, the relief check | Yes, in the acting player's `road` data | One a stop | Off: `data/rules/road.yaml:10 condition_needs: false` |
| A person's memory of a claim | The reply's commit; f825 | Later speech | Yes | About 150 rows a townsperson, 80 a hire (GOALS.md:224) | Words and typed claims; "never as fact" (GOALS.md:225) |
| `Entity.tags` ("a condition and the minute it ends") | Nothing | Nothing | Yes | None | Dead field (doc 65:85-86) |

Doc 65:75-88 counts about nine separate stores that work like holds (the fight's effects, part states, a situation's
conditions, world effect rows, mood and concern, afflictions, battlefield zone tags, `Entity.tags`, marks): "holds are
the tenth store of their kind."

---

## 5. The recurring causes of failure

Each is named once and shown at least twice.

**C1. A layer in front of the engine buys safety by refusing honest actions.**
- c209's binder: 0 of 109 (doc 64:332). Trial 62's first binder: 0 of 4 in both arms for a missing leading "I"
  (doc 64:529). A second reader on journeys: 5 of 5 trips and 6 of 6 sales lost (doc 64:419). A second check: 3 of 3
  feasible repairs withheld (doc 64:413). The repair table: 15 harms added, none removed, on correct readings
  (engine_faults_c248.md:90-91). c201's verb list refuses "wedge my staff through the handles" (ACTS_TODAY.md:45-50).
- The record's own statement: "Every layer added in front of the engine bought safety by losing fulfillment"
  (doc 62:72); "Checks that read the committed change kept fulfillment; checks that judge from words or action kinds
  lost it, wherever they sit" (doc 62:69-70).

**C2. Word patterns come back as the judge of meaning, each time by a careful author.**
- 13 intercepts, 28 repairs and 291 pattern sites in 2026-11-17 (doc 26:44), 324 by the audit; `world_improv.read_effect`
  reading the world effect from the act's words (f603's kept behaviour, GOALS.md:185); the road hook that credited
  lifting a hat because it saw "lift" (doc 64 appendix A:407-411); c201's `object_methods` regexes
  (`data/rules/act.yaml:37-61` `[HEAD]`); `part_of_here` matching any word of four letters (doc 77:59-68); a
  `they_promised` field eligible because the word "promise" appeared; c181's own consent test, a regex over the typed
  line for words such as "without", "not", "unless", "would", "maybe" (`engine/world_improv.py:200-206` `[HEAD]`); and in
  the newest code, B4's binder carries regexes for site words, exceptions and vague words (`engine/holding.py:15-23`
  `[HEAD]`) and stage 4b's C1 and C2 are word-overlap checks that "can refuse an honest line" (doc 72:3584-3587).
- The owner's limit, quoted in doc 67:62 and doc 72:167-168: "No regex or word list decides meaning."

**C3. A closed list of effects is a treadmill, and what it cannot say is told as nothing.**
- 30 change names on 8 kinds; "What it cannot express is told as working with nothing lasting, or is not settled"
  (doc 64:297-298). The model reaching for "cleared" (pod:48). The snare (ACTS_TODAY.md:56-58). The fleece
  (doc 66:16-20). The fight's eight effects (doc 43:23-36). Codex's typed families: "Each new kind of creativity needed
  new authored types (ferry, folio, crossing, placement pilot), and players out-invent the list" (doc 62:75-76).
- Counterweight from the research: every engine that lets unplanned things last uses a typed store with a closed list of
  what an effect may change (doc 65:150-160), and free-text facts with weight exist only at the tabletop, where they are
  small and end with the scene (doc 65:167-173). So the treadmill is in *effect names per case*, not in typing as such.

**C4. The wide ruling does not judge the method, and it degrades when more is asked of it.**
- Same check for eight different methods (R1c); a pillow counted as freeing a pinned man, 163 coins paid (R1d)
  (doc 64:532-533). "beyond" chosen 0 times in 198 and again 0 in 218 (doc 19:23-24). One added field changed the sense
  or verdict on 16 and 14 of 99 other cases and emptied `why` (doc 19:388-396).
- Against: a narrow question on a small prompt was 2 to 4 wrong of 96 in 0.40 s (doc 64:584-589), and yet 8 wrong of 12
  on plain offers of help. Doc 65:208-210: yes or no judging flips with wording 17% to 26% of the time at 7B to 14B.

**C5. The page says what the engine did not do.**
- The blind two hours of 2026-11-22: "The engine is trustworthy and the narrator is not ... the prose invents kills,
  loot, sales and refunds the engine never made" (`docs/play/2026-11-22_blind_two_hours.md:13-16`). Doc 46 class A, 15
  lines. Invented watchmen on 15 of 26 pages (R1b). A rescue told as done in both arms of R1 by three different causes
  (doc 64:351-352). The dagger "flew away" while the fanatic went on using it (doc 64:342).
- Mechanism named since 2026-11-17: "Nothing compares what a passage claims with the world" (doc 26:98-100). The
  request ends with the player's whole typed line, "including the parts the engine did not do" (doc 46:29-31).

**C6. An effect is written where no later rule reads it, or with no link to what sustains it.**
- Marks. The door barred for good whatever happens to the staff. The lantern's light ending by the clock with the
  lantern gone (ACTS_TODAY.md:36-40). A wedged log in the place's record and the fight opening on fresh ground
  (doc 46 class C). The bench barricade nobody remembered after a reload (doc 64:345-346). c175's receipts: "Nothing in
  the game reads them back yet" (doc 71:123). The hold kept in the arriving player's data.
- The rounds' agreement: "Every lasting effect needs an ordinary later action that reads it, and an end" (doc 64:490).
  Doc 65:452-454: "A hold that no rule and no offer reads is not a hold; it is a mark and should be stored as one."

**C7. Built and never connected; plans written faster than they are closed.**
- Doc 39 approved and unbuilt. Doc 40 steps 1 to 6. Stage 4's creation proposals and Stage 5. Doc 05 steps 3, 4, 5 and 7.
  Feats of the body, called by nothing. The new interfaces of B1 to B4 (`reach`, `resolve`, `bind`, `move`,
  `results.result`) with no caller in play (doc 72:11-12: "Game actions still use their existing item lookups and receipts"). 37 Codex features behind switches. The closed
  decide-then-speak path still in the code. Doc 33: 341 features planned, four phases built. The list-length bench of doc 65
  planned and never run as planned. c181 removing f603's effects with its replacement off.
- The record's own statements: "Plans are being written faster than they are closed" (doc 41:176). "This is the newest
  plan in a line of plans that were left part-built" (doc 70:86). "Every key is a path kept alive until its decision"
  (doc 42:1321).

**C8. Paper scores, AI panels and stub runs did not predict play, and measurement came after building.**
- 91 to 93 from readers, then 0 of 24 (doc 64:499). The same designs at 95 to 98 and then 78 to 90 (doc 64:500).
  A bench at 2 wrong of 96 and the game at 4 of 96 plus 8 of 12 on a line shape the bench did not hold (doc 65:652-654).
  "The script only holds its course at seed 719" (`docs/measure/2026-11-17_decide_then_speak.md`). Doc 72's three
  accounts of today's behaviour "written from reading were wrong until they were run" (doc 72:4035-4037).
- What worked: bars written before the run, cases written by a session that had not seen the design, labels given
  blind, the game's own gateway as the path, the same save and seeds in two arms (doc 64:892-894; doc 65:632-655).

**C9. Each attempt was proved on one slice, so the class was never tested.**
- One need on one road stop in 12,434 lines. One staff at one pair of doors. `act()` outside combat only. One hour on
  one route with fights excluded from the creative test. Doc 65:282-284 on trial 62: "This is the pattern 'no patches'
  was written against, at the size of a feature." GOALS.md:111-115 asks for a fix that "names the class of cases it
  covers" and is tested "on a case other than the one that found it".

**C10. The reader and the ruling are given different, partial lists of what is here.**
- The roadside sword (on the place's ground list, no handle): 4 of 4 pickups failed. "Walk to Parth" with Parth not in
  the list. A road named as the destination becoming five minutes inside town. Pack items shown to the ruling "as words
  ... with no code, so no change can land on a pack item" (doc 72:194-205, the two-lists table). The candidates are cut
  by shared words and an embedding floor of 0.45 before the model sees them (`engine/candidates.py:1-12`,
  `data/rules/interpret.yaml:9-13` `[HEAD]`), and "an option that the cut hides cannot be chosen" (doc 65:100-104).
- The project's own earlier judgment points the other way and must be weighed: the reader "used to be handed every
  place in the world (190) ... 5,400 tokens a turn ... a long list for a small model to pick one id out of"
  (`engine/candidates.py:3-5` `[HEAD]`). No measurement stands beside that comment (doc 65:844-849).

---

## 6. What the research recommended, and whether it was followed

### 6.1 Doc 65 (2026-12-02), the only outside research on this problem

**What it found outside** (doc 65:130-242; most sources read through a summarising helper, doc 65:18-21):
- F1. No engine matches typed words straight to a change of state. Words become an action chosen from a set the world
  publishes from its state (Evennia's merged command sets, TADS's verify, Inform's scope, Versu's practices, TextWorld's
  admissible commands).
- F2. Lasting effects live in one declared store: a holder, a closed list of what it may change, a rule for ending, a
  rule for two of a kind (Unreal's ability system, Baldur's Gate 3, tbaMUD, RimWorld), and "the fight in this engine
  already works like this".
- F3. Other rules read an effect by its tags or type, never by its name.
- F4. Free-text facts with weight exist only at the tabletop (Fate's aspects), small and short-lived.
- F5. "Nobody has written down how to judge whether a method can work."
- F6. A model that writes or predicts state is unreliable at any size tried (GPT-4 at best 59.9% on next state).
- F7. A model that chooses among what the engine offers, with the engine checking, has the best evidence; none of it at
  12B on a player's card.
- F8. Small models flip yes and no with wording, are biased by list position, and get worse with more tools.
- F9. A wrong act hurts more than no act.
- F10. More options is not more agency; rule-language engines cost months per episode.

**What it recommended** (doc 65:583-618): "Build E and B as one mechanism, shape the judge as I, and let the narrator
add only named scenery": (1) the offer list first; (2) the general hold store second, shaped like the fight's effect
table, typed in everything a rule reads and free only in its label; (3) the judge's shape chosen by measurement between
yes or no and a few named answers; (4) the narrator's list of new names after a blind count. Not to build: a rule
language for the whole world, anything where the model writes state, more holds wired site by site.

**Where it disagreed with standing decisions** (doc 65:687-705): the one-reader wording (the relief check already reads
the line a second time); "no regex or word list deciding meaning" is not true of the code the reader depends on; fifteen
actions in a line is 11 to 21 s of reading alone on a 3060, so "no per-step model call can be allowed into the design by
default".

**Was it followed?**

| Recommendation | Followed? | Evidence |
|---|---|---|
| Bench the reader on a list of real size first (step 1) | Not as planned. Survey done, "Nothing is built and nothing has been run"; no result for list length is in the repository. Codex's reader studies of 2026-12-05 and 2026-12-06 compared readers by harm on 216 lines instead (their records are untracked, in another worktree) | `docs/measure/65_reader_bench/plan.md:6-9`; only `plan.md` and `survey.md` in the folder; `docs/design/72_engine_plan/CORRECT_INPUT_TEST.md:13-20` |
| One offer list, per character, that every rule and hold publishes into | In part, for items only: B1's `reach` and `resolve` exist and nothing in play calls them. The reader choosing codes from it is stage 7, "Not designed" | `engine/holding.py:156, 199` `[HEAD]`; doc 72:1715 |
| A general hold store on any holder | No. Stage 6, "Not designed". Stage 4a designs one narrower thing: a cause on a part kept by a thing | doc 72:1714; doc 72:1836 onward (its sections 8.2 to 8.8) |
| A graded judge (a few named answers) measured against yes or no | No. Stage 4b's safeguard of intent is "not designed"; two candidates named, both unmeasured | doc 72:3661-3667 |
| The narrator lists the new names it uses | No | none found |
| Its six new questions N1 to N6 for the owner | Not answered in any document read | doc 65:739-750; doc 72's decision register has no row for them |
| "I would not rewrite the whole engine" | Yes: "The engine is not replaced. Seven commitments are added to it" | doc 72:92-93 |

Doc 65's own corrections matter to a designer: it was wrong that `engine/actions.py` says what a thing offers (it does
not; "the table that says which actions a thing offers does not exist yet", doc 65:850-852), and five of six blind
readers found its design could not take or make a thing (doc 65:862-867).

### 6.2 The older reviews (2026-10-31 to 2026-11-15, outside the repo; read here through doc 64 appendix B:473-518)

- Typed creation proposals with a creation context: adopted into the plan's Stage 4 text, "not found built".
- "Narration from committed outcomes" with "no independent authority" for the narrator: Stage 5, not built; the critique
  disagreed ("The owner wants a narrator who can create").
- "Gemma as dungeon master" picking from "a short menu of valid next moves": not built.
- The 2026-11-15 review's recommendation 2, "an act's side effect read from the player's words": the fault stood until
  c181 removed the effect without replacing it.

### 6.3 `docs/research/`

One report, `docs/research/shared_world_time/report.md`: how shared worlds keep time when players split up. It
recommended a clock per place; the owner adopted it on 2026-11-12 (GOALS.md:195). It says nothing about unintended inputs.

### 6.4 Codex's design rounds

"By the reader's search, no round looked at any system outside the project, none measured the time of a new design on a
card, none counted the cost of authoring rule contracts, and every case came from an AI reader or the author"
(doc 64:508-509).

---

## 7. The owner's rulings that constrain a new design

Quoted with date and place. "GOALS" is `GOALS.md` at the line given in this checkout.

### 7.1 What the game must be

| Date | Ruling, in the owner's words where there are any | Where |
|---|---|---|
| (pillar 2) | "If the Dungeon master hears a player narrate something and it makes sense, they react and therefore so does the game. ... For example investigating further into a cave should be accommodated for but not I grow wings and fly away." "A line the game fails to act on is a bug." | GOALS:35-43 |
| (undated, Stage 4 row) | "Your game needs to accommodate plausible actions beyond authored content" and "the player's request should create an opportunity for adjudication, not an automatic entitlement to whatever they ask for." The ruling is kept, a no included. "What is made is real ... never a facade." "It is bounded, and what is never visited fades." | GOALS:233 |
| 2026-11-08 | "The player should be constrained by the logic of the fictional world, not by the limitations of the quest system ... The engine should prevent impossible outcomes without preventing unexpected ones." "A queued event may lose its priority, never its unresolved meaning." | GOALS:207 |
| 2026-11-08 | "The model interprets consequential actions and proposes causally linked changes. The engine validates prerequisites, presence, knowledge, authority, resources, and established world facts before committing them. Every consequential act persists as an event, including those awaiting interpretation. Repeated actions without materially changed circumstances reuse their prior ruling; technical limits must never become fictional restrictions." "False rejections are especially important because they teach players that creative solutions are not worth attempting." | GOALS:213 |
| 2026-11-11 | "An improvised act's strong success may match an ability's strength only when something real in the scene enables it (an object with the right tag, the ground, a state); otherwise it lands a tier weaker, so an ability stays the reliable route." | GOALS:202 |
| 2026-11-12 | A success "says what it comes to if it works ... and the narrator is told that success and nothing beyond it"; "a proclamation that rolls well is a speech heard, not a crown." | GOALS:186 |
| 2026-11-16 | "The kit an act leans on (rope, torch, candles, bandage, lamp oil) is carried or the act is refused, never conjured; any other small thing is the place's to supply, made real where the ruling says it comes from." | GOALS:178 |
| review Q33, Q26, Q18 | "this should be possible to create a real item for improvised acts"; "Improvised people should be able to become real people if a narrative calls for it"; coined place names "should be walkable aliases." | GOALS:269, 262, 254 |
| 2026-11-23 | Fun is "immersive gameplay with a feeling that my decisions matter", where "creativity is the only boundary to what is possible". | GOALS:161 |
| 2026-12-01 | "it shouldn't be that anything is possible but that the game responds and feels alive". | doc 64:48-49; doc 63:16-17 |
| 2026-12-01 | "lines with multiple steps should be done one at a time. If i say 'I run to the log then lift it' I should first run to the log then lift it but if i can't run to the log I can't lift it." | doc 63:13-14 |
| 2026-12-01 | "A player gaming the system is fine we can only plan for people authentically playing the game." "The player never sees the game mechanics as a pass fail it is just told to them through the world." | doc 64:662-665 |
| 2026-12-03 | The case: "I slide my quarterstaff through the two handles to keep the doors shut." The staff leaves my hand. After a save and reload, another character encounters the obstruction. Someone who can reach the staff can pull it free. That removes the obstruction in the same action, and any independent lock still holds. And the control: "I lean my quarterstaff beside the doors." The staff leaves my hand and rests there. The doors still open. | doc 72:1797-1801 |
| 2026-12-03 | An improvised act's change "is named by its ruling, checked by the engine and kept as a lasting fact that records what sustains it and how it ends." | doc 71:268-269; doc 72:3749-3754 |

### 7.2 How it must be built

| Date | Ruling | Where |
|---|---|---|
| standing | "The engine decides; the model names, describes and speaks. Every number, rule and state change is the engine's. What the model writes is checked before the player sees it." | GOALS:116-117 |
| 2026-11-13 | "let's make sure in the future we aren't patching specific scenarios but instead building infrastructure that is all encompassing". The corpus "is never changed to make a case pass". | GOALS:184 |
| standing | "Nothing grows without bound over a long campaign. Every store has a cap or a window, and every cost per turn stays flat as the save ages." | GOALS:119-120 |
| 2026-11-08 | "no caps for anything but new people": none for common situations, 2 for a rare or campaign one, 2 a day in one town. | GOALS:209, 215 |
| 2026-11-02 | "each action of a typed line is its own operation, committed apart ... A committed action is never undone because its narration failed." "What has been shown is not state." | GOALS:230 |
| f470 | A new model call goes before its transaction, never inside. | CLAUDE.md; doc 72:231 |
| 2026-11-02 to 06 | 60 seconds of model time for the longest turn on an RTX 3060 12 GB or RX 7600 XT 16 GB, required path only; "The budget is not raised". | GOALS:229, 234 |
| 2026-11-23 | "the 3060 estimates shouldn't dictate gameplay for now until we can prove the game is fun": priced on the owner's 4070 Ti Super; the 3060 stays the long-term target. | GOALS:160 |
| 2026-11-08 | Thinking off for every task. | GOALS:208 |
| 2026-11-12, 2026-12-09 | "no hosted model or AI service, ever"; "the ai in the game should all be run locally". | GOALS:195 |
| 2026-11-22 | "The line is read once by the model, for everything the engine needs, chosen from what the engine offers, and the engine stops reading the words again." A misread becomes a corpus case, "never given a repair of its own" (2026-11-17). | GOALS:162, 172 |
| 2026-11-22 | Decide then speak closed: what a person does with a line is "chosen by the engine ... not by a second model call". | GOALS:164 |
| 2026-11-22, 2026-11-23 | A check that reads prose sends it back once, then the second answer stands; for trades, items, kills and refusals the engine's result comes first and the prose may not contradict it. | GOALS:166, 161 |
| c163 (undated) | "Inconsequential inventions shouldn't be grounds for the whole thing to be denied." Judge a passage's detail against the player's method, the committed outcome and what a player could reasonably infer or act on. | GOALS:149 |
| 2026-11-27 | "Let's raise the cap to 15 now": fifteen actions in one typed line; the interpreter sees the last few turns. | GOALS:150 |
| 2026-11-24 | The eight rules of doc 45 section 2 bind every feature: the brief says whose each thing is; take the id and hand it on; what is saved says whose it is; what someone knows is kept by character id; no state on a module; a view is built for a viewer's id; new words add nothing to the "you" debt; the second case is a second character. | GOALS:156; doc 45:144-157 |
| 2026-12-01 | "For now we shouldn't worry about past saves as a whole engine rebuild is being discussed." Saves must still reopen within one build. | doc 64:119-120 |
| 2026-12-02 | Several players: "something that every step needs to account for since it will eventually be part of the game". | doc 67:130-132 |
| 2026-12-03 | The bar before a design is built: a touch list made by search; no "nothing else reads this" without the list; every test named by the fault it catches; a freeze; a fact check with no false code claim and one fresh reader with no must-fix. | doc 70:30-38 |
| 2026-12-03 | "I'd retire the verb-pattern check as the judge of what the player meant. I'd keep the requirement it was trying to enforce: the action may move only the object the player acted on, to a destination they can reach, and a failed placement cannot leave the door barred." | doc 72:3757-3760 |
| 2026-12-03 | "Intent comes later ... For now, we need to make sure that this engine rewrite can take a supplied correct ruling and demonstrate that the engine handles sliding and leaning differently." The new placing "is held back from live play until the safeguard of intent is ready." | doc 72:3765-3769 |
| 2026-12-06 | The label specification approved; "Can I" questions the player asks the game go through the #help pipeline and are told apart from a character's own speech. | LABEL_SPEC.md:3; `docs/measure/owner_key_check/answers.md` |
| 2026-12-06 | Where work happens: one task, one short-lived branch; "an experiment goes behind a switch on main"; nothing is merged without the owner's yes and a full suite. | CLAUDE.md |
| 2026-12-09 | D30: "new work replaces its predecessor" (no second path behind a setting); D34: no new features on handlers due to move, "continue fixes for faults players meet"; D46: what can keep a state is judged without a list of item names; D26: the typed line must name the part, "yes for now"; D45: the engine's own table sets how hard, "when it exists". | doc 72:211-212, 3882-3902 |
| 2026-11-16, 2026-11-24 | "no earlier decision be taken as law where it stands in the way"; a decision may be challenged with evidence, and "the answer stands, and nothing is built against it, until the owner approves the change." | GOALS:180; CLAUDE.md |

A note on GOALS.md itself: its decisions table was last changed on 2026-11-28 (00_start_here.md:54-55). The rulings of
2026-12-01 onward stand only in docs 63, 64, 70 and 72.

### 7.3 Rulings that worked around a limitation a better architecture would remove (candidates to revisit)

Each is my judgment, with the evidence that it was a workaround.

1. **"A promise made in words is remembered as a claim by the one it was made to; the engine judges only the obligations
   it makes"** (2026-11-03, GOALS:225). It exists because the engine had no way to hold a commitment the player
   invents. It makes "I promise the smith ten ore by week's end" words with no force by ruling. A typed commitment with a
   holder, a term and an ending would remove the limitation. The ruling's sound half (a claim is never a fact) should stay.
2. **"Not taken: witnesses remembering an act first hand from its applied effects"** (2026-11-23, GOALS:159). Declined as
   "the larger change" inside a frozen scope. The measured gap behind it is still open (the barricade nobody remembered
   after a reload). If every committed effect is a row with witnesses, this is a read, not a new system.
3. **"What has been shown is not state"** (2026-11-02, GOALS:230). Ruled for crash recovery between commit and display.
   It has since been read against making a narrated thing real (doc 67:1821-1822: "Your row ... pulls the other way").
   Pillar 1 says the opposite for anything actionable: "Anything the narration names ... can be gone into, examined and
   acted on" (GOALS:24). It needs to be scoped, not obeyed as written.
4. **The one-reader wording** (2026-11-22, GOALS:162). The best-measured use of the 12B in this record is a narrow second
   question about the same line (the relief check), and f880's first draft was pulled for re-reading words under this
   ruling. Doc 65:687-691 asks that the decision "were changed in words than bent in code". The evidence supports "read
   once for what the player means; a narrow question may follow when a lasting fact is placed or ended".
5. **"Intent comes later", and the placing held back from play** (2026-12-03, doc 72:3765-3769). A staging rule caused by
   the absence of any measured way to tell "through the handles" from "beside the doors". It is why the staff case can be
   built and still not reach a player. D26 ("the typed line must name the part, yes for now") is explicitly provisional.
6. **Road hazards keep their own ruling call** (2026-11-11, GOALS:201), and **combat's rows wait for phase 4**
   (GOALS:201). Both were scope cuts of phase 2. They are why two more ruling paths (`engine/ruling.py`,
   `engine/combat_improv.py`) still exist beside `act()`, one of them inside a transaction.
7. **c201's word check and c181's removal were never the owner's decisions** (doc 71:184-188: "I have not found a ruling
   of yours that allows it"). The owner has since ruled on both (retire the verb check; neither restore nor simply
   remove the effects). They are the two places where HEAD is knowingly against a recorded ruling: GOALS:185 still says
   "what the old path made true in the world on a success is kept", and D29 says GOALS is not to be reworded until 4b.
8. **Decide then speak** (2026-11-22). Not a workaround, but it is sometimes read too widely. It closed a second model
   call before each speech, judged by how the speech read. It does not rule on whether the engine holds a person's
   belief after "I tell the innkeeper I am a tax collector".
9. **The cap of 2 new people a day** (GOALS:209, 215). A sound bound, but as built it resets on every reload
   (`engine/actor.py:241` `[HEAD]`), so it does not bind today. A design that asks the world for a blacksmith leans on it.

### 7.4 A tension a designer must settle with the owner before building

- CLAUDE.md (owner, 2026-12-06): "an experiment goes behind a switch on main." Doc 42 (owner, 2026-11-23): "every
  measured change ships behind a key in data with a control, its keep bar written ... before it is measured ... the key
  removed with its decision."
- Doc 72 ground rule 1 (D30, owner, 2026-12-09): "No switch. A build replaces what it changes in the same feature.
  Nothing is built as a second path behind a setting."
- Both are the owner's. The record's own experience (C7) is that switched-off paths linger: 18 data switches and 25
  environment switches ship off (S08:452-476; doc 70:108).

---

## 8. HONOR gaps (with evidence)

| # | Gap | Evidence | How I know |
|---|---|---|---|
| H1 | A correct reading is still lost in the handler, the repair or the format about one time in five | 135 of 648 replays harmed with gold readings; the `at` role has no slot | `[measure]` engine_faults_c248.md:16-23, 142-144 |
| H2 | An act on a thing in the hand, worn or packed cannot be ruled at all: it has no code | ACTS_TODAY P1, r16; doc 72:200-203 | `[measure]`, `[HEAD]` `engine/targets.py:6-11` |
| H3 | A change to a loose thing (lying here or carried) is dropped unless the typed line matches one of the verb patterns; the more truthful ruling is the one refused | ACTS_TODAY.md:45-53 | `[measure]`, `[HEAD]` `engine/act.py:602-603`, `data/rules/act.yaml:54` |
| H4 | A ruling that works and names no change from the list is "not settled"; a made thing left in a place has no change name | ACTS_TODAY P5, P8 | `[measure]` |
| H5 | In a fight a creative act is one of eight effects picked by likeness of words; the creature, the thing carried and the scene do not matter | doc 43:21-36; doc 42:1329-1331 | `[doc]`, `[HEAD]` `scenes/combat_scene.py:173` |
| H6 | The ruling does not judge whether the stated method could work | R1c, R1d; doc 64:579-582 | `[measure]` |
| H7 | A refusal can be "Your action could not be settled", which names no reason in the world's voice; the reason the engine had is kept in a list nothing shows | doc 72:3642-3650 | `[doc]`, `[HEAD]` `data/rules/act.yaml:24` |
| H8 | Honest lines are refused by name checks and binders | 0 of 109; "the line does not name that part" | `[measure]` doc 64:332; `[doc]` doc 72:3584-3587 |
| H9 | Parts of a line vanish before anything runs | B5, B6 (2026-12-18); the exit intercept taking "I buy a torch, then head north" | `[branch]`; `[doc]` doc 70:314-315 |
| H10 | The world cannot answer "not here but somewhere else", and a town cannot grow a back room | doc 42:108; `engine/features.py:68-73` | `[doc]`, `[HEAD]` |
| H11 | An act can move a person outside a situation only in belief and feeling, and a companion not at all; no act can target a creature, a mount, a pack item or coin | `data/rules/act.yaml:111-113`; `engine/act.py:610-613`; `engine/targets.py:66-123` | `[HEAD]` |

## 9. REMEMBER gaps (with evidence)

| # | Gap | Evidence | How I know |
|---|---|---|---|
| R1 | The only free-form lasting store is 12 strings a place that no rule reads | `scenes/world.py:4490-4495` | `[HEAD]` |
| R2 | A mark is written even when the step was refused, and the narrator is then told it is "still there" | A6 | `[branch]`, `[HEAD]` `scenes/world.py:4138-4139` |
| R3 | A lasting state has no link to what sustains it: the doors stay barred when the staff is carried away | ACTS_TODAY.md:36-40, P7 | `[measure]` |
| R4 | An improvised success no longer changes the world's effect rows (a way barred for a while, a place made safer, a signal talked of) | c181; doc 71:126 | `[doc]`, `[HEAD]` `engine/act.py:832-833`, `engine/world_improv.py:264-274`, `config.py:17` |
| R5 | A picked-up bit of scenery is told as taken and kept nowhere | `scenes/world_prompts.py:128-131`, `scenes/inventory_actions.py:884` | `[HEAD]` |
| R6 | A fact prepared outside a fight is not carried into the fight's ground | doc 46:101-103 (the wedged log) | `[doc]` |
| R7 | Witnesses do not remember an act from its effects | the barricade case; GOALS:159 "Not taken" | `[doc]` |
| R8 | Deeds waiting for a ruling are evicted past four | `data/rules/situations.yaml:316` | `[HEAD]`, `[branch]` B7 |
| R9 | The one built hold is stored in the acting player's data, not on its holder | `engine/road_rescue.py:8-22, 138, 170` | `[HEAD]` |
| R10 | A spoken promise or claim is a memory row, never an obligation; a false one can be saved | GOALS:225; `they_promised` | `[doc]` |

---

## 10. Hard constraints a new design must respect (from this area)

1. The engine decides every number and state change; what the model writes is checked first (GOALS:116-117).
2. Local Gemma 4 12B only, thinking off, no hosted model or AI service ever (GOALS:195, 208).
3. 60 s of model time for the longest turn on the minimum cards as the long-term target; priced on the owner's card for
   now (GOALS:229, 160). Fifteen steps of reading alone is 11 to 21 s on a 3060 by estimate, so a model call per step
   cannot be the default (doc 65:266-268). The 3060 has never been measured (doc 64:185-186).
4. A new model call goes before its transaction (f470); the RECORDED list of 17 may only shrink.
5. Each action of a line is its own operation; a committed action is never undone because its narration failed
   (GOALS:230). Replay: the three kept recordings compare rows whole and are re-stamped only with every changed field
   named; never re-recorded to pass a test (doc 72:224-229; CLAUDE.md). Any edit under `data/` moves the hash.
6. Every store has a cap or a window; cost per turn flat as the save ages (GOALS:119-120).
7. Doc 45 section 2's eight rules: every stored thing says whose it is, knowledge is kept per character id, a view is
   built for a viewer, no module state, and the second test case is a second character (doc 45:144-157).
8. No patch for one scenario: name the class, test on another case; no rule added to a narrator's prompt where engine
   infrastructure would do (GOALS:111-115, 184).
9. No regex or word list deciding meaning (doc 72:167-168), and a misread becomes a corpus case, never a repair
   (GOALS:172).
10. No dash in story text; no length limits on the narrator or speakers; a new line the player reads goes to the owner
    first (GOALS:78-80; doc 64:218-220).
11. The owner's bar before a build (doc 70:30-38), and the owner approves each build by name (doc 72:33).
12. Old saves need no migration (2026-12-01), but a save must reopen within one build.

---

## 11. Seams: where a general mechanism would attach with the least rewriting

These are the places the history itself points to. Each names what would have to change.

1. **`engine/act.py` `_chain` and `apply` (the act's chain of checks and its writes), with `data/rules/changes.yaml`.**
   Doc 70:329-347 judges this the part to "keep and extend": it already builds a coded list, asks outside the
   transaction, checks, rolls, writes and keeps the ruling. What changes: the closed list gains general changes (a thing
   taken or handed over through the mover; a lasting fact placed or ended), and the c201 pattern check at `:602-603`
   is replaced by a check of what was actually written, which is the kind of check the record says keeps fulfillment.
2. **`engine/targets.py targets_for` and `engine/holding.py reach` (one list of what a character can reach).** Two lists
   exist and "neither can serve alone" (doc 72:194-205). A general mechanism needs one list that gives a code to pack
   items, worn gear, things on the ground, creatures in view and standing lasting facts, built for a viewer's id. B1's
   `reach` is built and unused; `targets_for` is what the ruling reads today.
3. **`data["now"]` on a part and `features.change` (the only writer of a part's states).** Stage 4a attaches a cause to
   a state here (doc 72:2124 onward). It is the one existing place where a lasting fact already stops a native rule
   (the walk). A general lasting-fact record with a holder, what sustains it and how it ends generalises this.
4. **The entity registry (`engine/entities.py`, lifecycles in data, `Entity.tags`).** Doc 70:354-361: "A hold is a kind
   of entity on the registry"; the field for "a condition and the minute it ends" exists and has no reader. A hold
   store built here inherits saving, states checked against data and published changes.
5. **`engine/effects.py` and `data/rules/active_effects.yaml` (the fight's effect table).** The one typed, fenced,
   capped (64) store of lasting effects with kinds as data, families, endings and stacking. Doc 65:286-305 takes it as
   the model for a world-wide store; its endings are fight-bound, so it is "shaped like", not reuse.
6. **`scenes/world.py:4138-4139` and `:4490-4495` (the mark).** The existing sink for a free-form lasting fact. Making
   it conditional on a committed effect, or replacing it with typed rows, closes A6 and R1 at one site.
7. **The turn's record (`ledger`, `engine/results.py`, `console.action_result`).** "A result is declared, not printed"
   (commitment 4). Rows are what the narrator, the passage checks, a witness and a recovery after a crash would all
   read. Doc 46's fix order puts "one typed result row per step ... a step with no row is told as not done" first.
8. **The label specification (`docs/design/72_engine_plan/LABEL_SPEC.md`).** An owner-approved shape for what a reading
   holds (steps, their words, roles by code, amounts, conditions, does or asks). Any new reader contract should render
   from it; the 216 gold-labelled lines of c248 are a ready test set for the engine's half.

---

## 12. Where documents and code disagree (trust the code)

- GOALS.md:185 says what an improvised act made true in the world on a success "is kept". The code keeps it only when
  `DND_IMPROVISED_EFFECT_CHOICES=1` (`config.py:17`, `engine/act.py:832-833`, `engine/world_improv.py:264-274`).
- GOALS.md:164 says the closed decide-then-speak path "is removed in a feature of its own". It is still in
  `engine/reply.py`.
- GOALS.md:162 calls the one reader the way a line is read. Nothing of doc 39 is built.
- Doc 64:39-41 says a hold is "held on a person or thing". The built one is in the acting player's road data.
- Doc 64:53 says "about 38 change names"; `data/rules/changes.yaml` has 30.
- Doc 14's, doc 27's and doc 33's opening lines say nothing is built; all are built in whole or part (00_start_here.md:212).
- `docs/design/ROADMAP.md` and `README.md` are stale.
- 00_start_here.md is "true as of 2026-12-03" with later rows patched; it does not mention the reader studies, the
  unmerged f884 to f897 branch, the tuning trials or the 2026-12-18 review.

---

## 12b. Switches named in this history, as shipped at HEAD (read in `data/` and `config.py`, not in prose)

| Switch | Where | Ships | What it gates |
|---|---|---|---|
| `condition_needs` | `data/rules/road.yaml:10` | false | Trial 62's hold on a road stop, its relief check and roll (c210) |
| `DND_IMPROVISED_EFFECT_CHOICES` | `config.py:17` | off | c181's offered choice that replaced an improvised act's world effect; off, the effect is discarded (`engine/act.py:832-833`) |
| (none) c201's verb patterns | `data/rules/act.yaml:37-61`, `engine/act.py:602-603` | always on | Drops a change to a carried or lying thing the typed line's verb does not "establish" |
| `decide_then_speak` | `data/rules/reply.yaml:8` | false | The closed A6 path, still in `engine/reply.py` |
| `ways_out_shown` | `data/rules/interpret.yaml:6` | false | f881: the reader shown each way out by road and direction |
| `actions_per_line` | `data/rules/interpret.yaml:3` | 15 | The cap of steps in one typed line (c159) |
| `recall.attributed` | `data/rules/memory.yaml:47` | false | R6: recall says who told what |
| `marker_relations` | `data/rules/objects.yaml:21` | false | c151: scoped placement of a deliberate landmark |
| `observation_answers.mode` | `data/rules/voice.yaml:8` | "off" | c125: the narrator answers the player's question from checked clauses |
| `bind_typed_trades`, `bind_shop_clicks`, `verify_purchase_authority` | `data/rules/inventory.yaml:13-15` | false | Codex's trade binding and the purchase write check (c131, c132, c182) |
| `DND_ACTION_CONTRACT_PILOT`, `DND_ACTION_CONTRACT_DISCOVERY` | `config.py:2-3` | off (pilot) | The action contract and its backward planner (c208, c209) |
| `DND_DEED_FIRST_TRIAL`, `DND_PREPARED_OFFER_TRIAL` | `config.py:25-26` | off | Deed first and prepared offers (c204, c205) |
| `DND_COMPOUND_ROUTING` | `config.py:124` | off | c170: parts of a line that each carry their source words |
| `move_names_zone` | `data/rules/combat.yaml:9` | false | f828: a fight's move may name its zone |
| (none) the body's table | `engine/body.py:49-52` | built, never read | Feats of the body: `reading()` returns no feat |
| (none) `act.yaml enabled` | removed at f603 | gone | The old switch between `ruling.run` and `act()` |

## 13. Open questions the history leaves

1. Does the owner's new latitude ("can go back on any previous decision") cover D30 (no parallel path behind a switch),
   the release boundary on the new placing, and the one-reader wording? Each blocks a measured trial in play.
2. Who judges that a stated method works, with how many calls? Unanswered since doc 64:700. The only numbers are the
   relief check's.
3. How long a coded list can the 12B choose from? Never measured; the project's one old judgment says 5,400 tokens was
   too long, with no number beside it.
4. How often does a real player meet kind B? Every player so far was an AI.
5. Should a lasting fact end with its scene unless its kind says otherwise (doc 65 N2)? No ruling.
6. Is a plain offer of help ("I'll fetch your goat") an act that gets a roll (doc 64:682-684)? Asked, not answered.
7. In a fight, does one action a round stay (doc 63:129)? Asked, not answered.
8. Does the unmerged f894 to f897 work get turned on or removed (D30), and does a new design absorb it?

---

## Not read

- **The thought log** (`C:/Users/tstil/Projects/meravia-log/thought-log.md`) and the evidence folder
  (`C:/Users/tstil/Projects/meravia-evidence/`): not on this machine. The 2026-12-09 decision record (D4 to D46) is known
  here only through doc 72's summary of it.
- **The older rebuild plan and the six older reviews** (Word and text files in the owner's Downloads): not in the repo;
  read only through doc 64 and its appendix B.
- **The 2026-12-01 review of Codex's work and Codex's two responses**, and Codex's scratch evidence
  (`~/.codex/scratch`): not in this checkout; read only through doc 64 and its appendices A and D.
- **Doc 64 appendix C** (the engine map) and **appendix E** (the handoff check): not opened.
- **Read in full:** GOALS.md, 00_start_here, docs 01, 02, 14, 26, 39, 41, 63, 64 with its appendices A, B and D, 65, 71,
  S08, S09, `engine_faults_c248.md`, ACTS_TODAY.md, the phase 2 pod record, the blind reading of three engine designs.
- **Docs read in part only:** 05 (all lines, long lines cut at 520 characters), 12 and 13 (through S09's account), 15
  (first 120 lines), 19 (lines 1 to 100 and 350 to 681), 21 (head and headings), 32 (first 60 lines), 42 (lines 1 to
  215, 523 to 575, 727 to 755, 1173 to 1342), 43 (first 45 lines), 45 (section 2.1 only), 46 (to line 150), 62 (first
  250 lines), 66 (first 60 lines), 67 (lines 1 to 260, 1147 to 1346, 1680 to 2009), 70 (all but 230 to 300), 72 (lines
  1 to 240, 1703 to 1842, 3441 to 4058), 77 (first 150 lines), CORRECT_INPUT_TEST.md and LABEL_SPEC.md (heads).
- **Docs in or near scope not opened:** 27, 28, 33, 36, 37, 38, 40 (known through docs 41, 42 and S09), 50 to 54, 59, 60
  (known through doc 64 appendix A; I spot-checked the heads of 55, 56, 57 and 61), 68, 69, 72a, 72b, 72c, 73 (replaced by
  doc 72), 75, 76, 76a, and the folders `32_code_audit/`, `33_audit_fix_plan/`, `70_engine_map/` S01 to S07 and S10,
  `71_two_trees/` T1 to T6, `72_engine_plan/` other than ACTS_TODAY, CORRECT_INPUT_TEST and LABEL_SPEC (heads).
- **Measurement records not opened:** the individual files of `docs/measure/62_trial/` (taken from doc 64's table),
  `66_goal_scores/`, `gm_stage1_c153`, `gm_stage2_c154`, the prose baselines, the readings folders.
- **Play logs:** only the head of `2026-11-22_blind_two_hours.md` and a search of `2026-11-15_play_findings.md`.
- **Branches other than HEAD:** I read three documents of `origin/codex/project-review-2026-12-18` (REVIEW, CHOICES, the
  first 80 lines of CONTINUITY), the first 60 lines of the tuning trials record on `origin/codex/gemma-tuning-trials`, and
  the commit subjects of `origin/claude/elegant-dirac-342b9d`. I did not read their code.
- **Code:** only the lines cited as `[HEAD]`. I did not trace `engine/act.py` end to end, the fight, `npc/`, or the talk
  path; whether a `believes` change is read by any later rule is not established here.
- **Git:** the clone is shallow; commits before 2026-10-28 and many between 2026-11-22 and 2026-12-03 are not reachable.

Changes
2026-12-22 | claude fable 5.2 | written as the history survey for the unintended-input design session
