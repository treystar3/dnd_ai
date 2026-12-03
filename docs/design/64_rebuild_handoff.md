# 64. The engine rebuild: where things stand

**Written by Claude Code on 2026-12-02 for the owner, as a handoff to a new session.** The owner asked: "I want you to do a full
write up of the current state of the rewrite. This is going to be a pass off to a new session to do a think and research on what
infrastructure would best work for this game". This file is that write up. It says what the rewrite is, what is built and
measured of it, and what surrounds it. It adds no new design and proposes no new build.

**Read this with three cautions.**
1. The session that wrote it also wrote doc 62 (the conditions trial) and built the relief check that run L0 measured. Its
   account of both is an account by their author. Check it against the records named beside each claim.
2. Sections 3 to 6 lean on four read-only surveys made by Sonnet readers on 2026-12-02. They are copied beside this file in
   `64_rebuild_handoff/` (A to D). I checked their key numbers against the sources where I say so; I did not check every line.
3. My own views are in section 14 and nowhere else. They are placed last so they do not steer the reading of the facts.

**The words used.** "Measured" means a count from a run, with its source. "Reading" means someone's judgment. "Live" means the
real Gemma 4 12B answered; "controlled" means the model's answers were supplied. "Native rule" means a rule the engine already
has for a kind of state (coin, health, an item's place). "Kind A" and "kind B" are the two failures of section 5.

## 0. How to use this file

- A reader with ten minutes: sections 1, 2 and 10.
- A session about to research the infrastructure: all of it once, then the appendices for the part it works on, then the
  sources themselves. Section 12 says where each thing is. Section 13 says what is unverified or stale.
- The appendices, in `docs/design/64_rebuild_handoff/`:
  - `A_codex_docs.md`: Codex's design docs 50 to 61, docs 62 and 63, the 2026-12-01 review and its two responses, and the
    measured evidence of failures at unexpected actions, each with its source.
  - `B_goals_and_plan.md`: the pillars, the owner's decisions that bind an engine design, the older rebuild plan (Bundles A to
    F) and what of it is built, the older reviews, the budget and hardware numbers, the multiplayer rules, and what is stale.
  - `C_engine_map.md`: the engine as it stands: size, the path of one typed line, the model calls, the state, what an
    open-ended act can change, the handlers, the tests and the rules the code enforces on itself.
  - `D_codex_design_rounds.md`: Codex's own design rounds on the engine's direction (2026-11-29 and 2026-11-30): the designs
    proposed, how each round ended, and what was built from them.
  - `E_handoff_check.md`: an independent reader's check of this file against the records, made before the corrections.
  The surveys name scratch files of this session (`scratchpad/rebuild/plan_new.txt` and the like). Those may be gone. The
  sources they were made from are listed in section 12.

## 1. The short version

1. **The rewrite is under way, and it is the method of trial 62.** The owner, 2026-12-02: "this new method of holds and
   freeing holds is the rewrite". A fact the engine has no rule for (a traveler pinned under a beam) is held on a person or
   thing, and the player's attempt frees it only when the engine can verify that. The documents call a hold a condition, or a
   need, and freeing it relief. It is built for one kind of hold on one kind of place (a need at a road stop), in 25 commits
   on `codex/trial-62`, switched off by default, and measured through run L0 on 2026-12-02. It has not passed its gate. Beside
   it stand the evidence of where the present engine fails, one requirement document (doc 63) and a long record of what Codex
   tried. An earlier draft of this file said no rebuild had started; that was wrong, and the owner corrected it.
2. **The owner's reason** (2026-12-01): a whole engine rebuild is "very likely as of now. The engine has shown faults in
   carrying out tasks that weren't expected, to truly be a sandbox game a better engine may be needed to accommodate this."
   And the aim, in the owner's later words: "it shouldn't be that anything is possible but that the game responds and feels
   alive".
3. **The present engine is closed at two points.** A typed line is read into one of 41 fixed action kinds, each with a
   hand-written handler. Anything else is the kind `other`, which goes to one model ruling that may only pick from a fixed
   list of about 38 change names on 8 kinds of target. An act whose result no writer can express ends as "could not be
   settled" or as "Nothing lasting is different" (appendix C, parts E and F).
4. **The measured failures are of two kinds.** Kind A: the player's words never reached a rule that already existed (the
   reader was not offered the option, or the binding refused the reading). Kind B: the effect had nowhere to land (no state
   for it). Most of the measured live failures are kind A. A new effect system does nothing for kind A.
5. **Every layer added in front of the engine lost more than it saved.** Second readers, vetoes, helper checkers, strict
   word-span contracts and a planner each bought safety by refusing honest actions. Checks that read the change the engine
   actually committed kept the honest actions. This is the firmest lesson in the record (section 6.2).
6. **What the local model does well and badly is now partly measured** (section 7). It picks well among options it is shown.
   It answers a narrow yes or no on a small prompt quickly and mostly right. It does not judge whether a stated method would
   work when asked inside the big ruling: it supplies a method the player never stated. It cannot be relied on to copy the
   player's words exactly. The narrator invents people and claims outcomes that did not happen unless it is told the exact
   outcome.
7. **The runs so far do not show that holds work, and do not show that they fail.** The hold kept the fact. The step
   that judges whether an attempt relieves it was the weak point at every live run after the first; in the first, the binding
   failed before that question was reached. The last run (L0, 2026-12-02) missed its bar on lines of unqualified help, 8 wrong
   of 12, and by the rule written before the run nothing further was run (section 6.6).
8. **The limits a design must keep** are in section 3: the engine decides every number and state change; the model runs on
   the player's own card (RTX 3060 12 GB minimum, 60 seconds of model time for the longest turn as the long-term target);
   multiplayer is a goal; no dash in story text; no patches for single scenarios.
9. **Open and the owner's to decide:** how far the method reaches (the whole engine, or the path from a typed line to its
   effect), what infrastructure carries it, whether main-line work pauses, and how each step is measured before it is
   believed.
10. **The trees.** The trial branch `codex/trial-62` is committed and never pushed. The main folder is on `play/faults` with
    53 uncommitted files, and doc 62 and the 2026-12-01 review exist only there as untracked files. Nothing is running and
    the card is free.

## 2. What "the rewrite" is today

**What it is, in the owner's words (2026-12-02).** "We've been working on the rewrite." "this new method of holds and freeing
holds is the rewrite". Doc 62 presented the same work as a bounded trial whose result would inform a later rebuild. The
owner's words are later and they are the frame: the method is the rewrite, and trial 62 is where it is being built and
measured.

**The method in plain words** (the mapping of the owner's words onto the documents' is mine).
- **A hold** is a fact that holds a person or a thing in some state and that no existing rule owns: pinned under a beam, a
  cart stuck in mud, a foot in a snare. The model names it in a short text; the engine keeps it on its holder, with what it
  weighs, how long it lasts and who can perceive it. Docs 62 and after call it a condition; the kind built so far is a need.
- **Freeing a hold** is the only way it ends: the player's attempt, in the player's own words, is judged to relieve it, the
  die is rolled where one is due, and the engine checks that the write removes that hold and nothing else. The documents
  call this relief, the relief check and the write check.
- **Native rules come first.** Where a rule already owns the state (coin, health, an item's place, a door), the change goes
  through that rule and no hold is made.

**What is built of it** (branch `codex/trial-62`, feature id c210: 25 of the 52 commits between the sandbox pin `092ca27`
and `5e988de`, about 12,600 lines of Python added with tests and tools; my counts from the history).
- The hold is made and kept on a road stop, and removed (`engine/road_rescue.py`).
- The step that binds an attempt to the hold accepts any run of the player's own words (`scenes/road_reading.py`).
- The ruling can ask to remove the hold (`engine/act.py`, `OvercomeRuling` in `llm/contracts.py`).
- One small model call judges whether the attempt relieves the hold, asked before any die and outside the transaction; it
  can only withhold relief (`engine/road_relief.py`).
- A write check makes sure only that hold is removed (`engine/road_aid_writes.py`).
- Tools that run both arms live and report them, a bench of 139 labelled lines, and twelve frozen fresh cases.
- All of it sits behind one data switch, `data/rules/road.yaml condition_needs`, which ships off.

**What is measured of it.** Section 6.6. In short: the hold is kept and removed correctly; the judging of relief is the weak
step; the gate is not passed; the last run stopped on lines of help that state no method.

**What is designed and not built** (doc 62, section 4). Holds on anything but a road stop. Every weight but the need: a
modifier, blocking one named action, enabling one, hiding or revealing, a trigger. Triggers themselves (a hold that fires on
an event, such as a thimble that falls when the door opens). A fight reading a hold. Two holds together. What the screen
shows of a hold. A hold one player places on another player's character.

**Decided by the owner.**
- The method of holds and freeing holds is the rewrite (2026-12-02, words above).
- A whole engine rebuild is very likely (2026-12-01, words in section 1). Memory note of the same day: favour experiments
  that inform the rebuild over cleanup of the present engine.
- No compatibility with past saves: "For now we shouldn't worry about past saves as a whole engine rebuild is being discussed"
  (recorded in the 2026-12-01 review, "Owner decisions"). Saves must still reopen within one build.
- The `codex/*` branches are a sandbox. Nothing reaches the main line without Claude's review and the owner's approval. A "not
  yet" decision binds the main line.
- Lines of several actions are done one step at a time, in order, and the requirement for the new engine is written down as
  doc 63 (2026-12-01: "okay, let's document this as what the new engine should be able to handle").
- A player gaming the system is fine: "we can only plan for people authentically playing the game." What matters is an honest
  line wrongly paid or wrongly refused.

**Not decided.**
- How far the method reaches: the whole engine rebuilt around it, or only the path from the typed line to the effect and
  its telling, with the rest kept.
- Whether work on the main line (`play/faults`, doc 42's playable hour, doc 48's Maren) pauses.
- Who designs what comes next. Doc 62 left this open in its section 8 and it is still open.
- Whether the older rebuild plan (Bundles A to F) is still a frame beside the method. That plan is mostly built
  (section 6.1) and its unbuilt parts are the ones about open-ended creation and narration from committed outcomes.
- Which tree the rewrite continues on. What is built of it sits on the trial branch, on top of the sandbox with c172 to
  c209. The other trees are the main line at f867 and Codex's integration of c100 to c171.

**Not in any repo document but this one.** The owner's sentence that a rebuild is very likely is quoted in doc 62
(untracked, main folder) and kept in the session memory. The owner's sentence that the method of holds is the rewrite is in
this file and the session memory only. Neither is in a GOALS.md row. GOALS.md does hold the older row that permits it: "we
are in pre alpha so major reconstructions of the game should be done now rather than later if it helps serve the game
overall".

## 3. The game and what a design must keep

The full text with line numbers is appendix B, parts A, B, F and G. What follows is the part a design cannot break.

### 3.1 The goal and the seven pillars (GOALS.md)

"The goal for this project is to be a sandbox rpg where the world feels alive and responsive to the player. No two runs through
this game should feel the same and the systems should allow the player to play and interact with the world however they want in
a fun and meaningful way."

1. **A world that is real, not a stage set.** Anything narrated can be entered, examined and acted on, or the game says why
   not. "Nothing is described that the game cannot back up." Prose and game state agree.
2. **The game is a dungeon master.** What makes sense is accommodated and the world grows to hold it; the rest "is refused in
   the world's own voice, never with a parser error". "A line the game fails to act on is a bug."
3. **No two runs alike.** Seeds and generated content; no line stamped out the same way each time.
4. **People who feel like people.** Distinct voices that hold; people remember; a short exchange stays short.
5. **Writing a reader wants to keep reading.** No dashes in the story; no length limits; no machinery on the page.
6. **Fun, deep, fair play.** "Balance is tuned after the architecture is right."
7. **Easy and comfortable to play.**

### 3.2 How it is built (GOALS.md, and CLAUDE.md)

- **The engine decides; the model names, describes and speaks.** "Every number, rule and state change is the engine's. What
  the model writes is checked before the player sees it." For trades, items, kills and refusals the engine states the result
  before the prose and the prose may not contradict it.
- **Infrastructure over patches.** "more infrastructure enhancements instead of more rules to give the narrator". A special
  case, a prompt line for one situation, or a corpus entry changed so a measure passes is a patch. A fix names its class and
  is tested on a case other than the one that found it.
- **Data is the source of truth.** Numbers and content in `data/` as YAML, checked at startup.
- **Nothing grows without bound.** "Every store has a cap or a window, and every cost per turn stays flat as the save ages."
- **Every change is tested.** A test in `tools/sim`; goldens are never re-recorded to make a test pass.
- **Easy to extend.** "infrastructure that this game is built on should be scalable and easily modifiable."

### 3.3 The card and the clock

- The model is local: Gemma 4 12B on llama-server (llama.cpp pinned at b11963), on each player's own card. Hosted models are
  out. Two slots of 16,384 tokens. Thinking is off for every task.
- Minimum cards: RTX 3060 12 GB (CUDA) and RX 7600 XT 16 GB (Vulkan). Long-term target: the longest turn within 60 seconds of
  model time on the minimum card, counting the required path only (understanding, outcome, passage, their embeds).
- For now the owner's RTX 4070 Ti Super 16 GB decides (2026-11-23): "the 3060 estimates shouldn't dictate gameplay for now
  until we can prove the game is fun." Measured there on 2026-11-23: median turn 6.6 s, 95th percentile 14.9 s, longest 27.4 s;
  reading 1,891 tokens a second, writing 103. The 3060 has never been measured directly: its figures are estimates scaled from
  other cards.
- Model calls a turn: the owner's-card profile of 2026-11-23 covers 42 turns and 266 calls, about 6 a turn. An early November
  night gave about 4 on average with the worst turns chaining 13 to 23, and narration taking over half the model time. No
  document states a number for today's code.

### 3.4 Standing rules of the turn

- **One reader** (2026-11-22): "The line is read once by the model, for everything the engine needs, chosen from what the
  engine offers, and the engine stops reading the words again." No regex or word list decides meaning, consent or effect. A
  misread becomes a case in the corpus, never a repair of its own.
- **Each action of a line is its own operation**, committed apart. "A committed action is never undone because its narration
  failed." A turn the game cannot take leaves nothing behind and never ends the game.
- **A new model call goes before its transaction, never inside** (f470). Seventeen older tasks are still inside and that list
  may only shrink.
- **Adjudication, not entitlement:** "the player's request should create an opportunity for adjudication, not an automatic
  entitlement". "The engine should prevent impossible outcomes without preventing unexpected ones." A ruling is kept, "a no
  included, so asking again never re-rolls it".
- **Up to 15 actions in one typed line** (the trial copy of GOALS.md, 2026-11-27; the main copy still says three for the
  playable hour with fifteen as the aim).
- **Determinism:** dice are named streams reseeded for each input, so a rolled-back line meets the same dice; a recorded
  session replays input for input.

### 3.5 Multiplayer is a goal

New code takes a character id and never assumes the one player. Doc 45 section 2 has eight rules (appendix B, part G): every
stored thing says whose it is; what someone knows is kept per character; a view is built for a viewer; no module state. Order
agreed 2026-11-24: friends playing as one party first, splitting up after. No cap of four players. Model calls run on each
player's own card. Players fighting each other is "Never, for now. But eventually", so nothing built may rule it out. Steam is
the eventual transport.

### 3.6 Writing rules

Never the dash character in story text or speech. No length limits on the narrator or speakers. Speech comes from the model in
the scene, not from a script, wherever possible. A new line the player will read goes to the owner first. The player never
sees a pass or a fail as a mechanic: "it is just told to them through the world."

### 3.7 How decisions are made

Any decision of the owner's may be challenged with evidence and a proposal; it stands, and nothing is built against it, until
the owner approves the change. Changes to GOALS.md and CLAUDE.md are proposed with exact wording and made only on a yes.

## 4. The engine as it stands

From appendix C, a read-only survey of the tree `codex/trial-62` at `2a2eaf4`. I checked the file sizes, the action list, the
change list and the head of the budget file against the files. Nothing was run. Combat, the world's own moves (pulse, events),
people's lives (`npc/`) and the web page were not read by the survey.

### 4.1 Size

- Game code about 130,000 lines of Python: `engine/` 60,700, `scenes/` 42,200 in about 105 files, `llm/` 11,500, `storage/` 3,600.
- Tests: 171,000 lines in about 950 scripts under `tools/sim`. The tests are larger than the game.
- Data: 158 YAML files, 1.8 MB, 112 of them rules.
- `scenes/world.py` is 7,052 lines and 292 methods; the one scene class has 34 base classes.
- The sandbox (Codex's c100 to c209 and the trial) added 91,870 Python lines over the main line in 56 commits, about half of
  it tests. It sits behind 45 `DND_` switches, most of them off by default, so much of the code in this tree is not the code
  the default game runs.

### 4.2 The path of one typed line

1. The line arrives (`ui/gui/bridge.py` or `main.py`) and `scenes/world.py turn()` opens the input.
2. Inside a first operation, the line may be taken as an answer to a question the world asked, as a fight's round, or by one
   of 13 intercepts (camp, mentor, party, hire and others).
3. Otherwise it is **read into steps**, outside any transaction: one model call (`interpret_action`, schema `ActionPlan`),
   which must pick each step's kind from 41 and fill its slots from candidate lists the engine built for the scene. About 15
   other readers can run before or in place of it, each behind a switch. Then a repair pass and an audit (up to three more
   model calls: `audit_meaning`, `audit_compare`, `clarify`).
4. Each step is **executed in its own operation**: `on_<kind>` for the 40 named kinds, `on_other` for the rest.
5. An operation is one SQLite transaction with all story output held. When a handler needs a model answer that is asked
   outside (34 of the 66 tasks), the operation rolls back, the call is made with nothing open, the dice are restored and the
   whole body runs again with the answer served, up to 48 times; if the second run asks something different it stops as a
   fault.
6. **An open-ended act** (`engine/act.py`): the engine lists the things in reach as numbered codes; one model call
   (`act_ruling`) answers with whether it works, the check and how hard, up to 8 changes each naming a code and a change name,
   up to 2 things it needs made, and what failure costs; the engine validates each change, rolls, applies what stands.
7. **The telling**: handlers hand the narrator an event text carrying the engine's results ("THE GAME HAS DECIDED", "WHAT IS
   DIFFERENT NOW", "WHAT DID NOT HAPPEN"). One narrator call for the line's passage, in an operation of its own. Its text is
   checked (schema, word guard, hygiene, creatures not present, coin the purse did not move, stiff speech, contradiction of
   the outcome) and sent back once; if it still fails, a stand-in line is shown and the facts stand.
8. Then the world's own operations (world, arrival, law, a tail), each able to fail alone.

### 4.3 Model calls

66 named tasks (38 required, 23 optional, 5 for tools). Every call goes through one gateway. Every structured answer is held to
a grammar built from its schema; plain prose answers have none. Two retries, each a little warmer, each with its own seed.
The reader has slot 0 to itself so its long prompt stays cached; everything else shares slot 1.

### 4.4 State

- One SQLite file per campaign. Every body is JSON in a text column: `kv` blobs, `places`, `npcs`, `npc_memory`, `event_log`,
  `entities`, `players`, and tables for the world's threads, deeds, news and effects. 21 migrations.
- Typed shells (pydantic) with free dicts and lists inside: a place's `ground`, `locks`, `board`; a player's `quests`,
  `party`, `road`; an entity's `data`, `tags`, `links`.
- **What is a real object:** parts of a place (states unseen, known, explored, changed, gone), things (here, broken, hidden,
  destroyed, carried), hires, captives, bodies. **What is a record:** people with a window of memory, places, items,
  quests, situations with their parts. **Road stops are a dict on the player**, not objects.
- **What is only words:** a place's `marks` (the last 12 strings; "lasting changes the player made here"), descriptions, the
  narrator's recent prose. A mark is shown to the narrator and the reader. **No rule reads a mark as state.** It is the only
  home today for a free-form lasting fact.
- There is no general engine concept of a condition or a trigger on the world. `data/rules/triggers.yaml` is about passive
  abilities. The one engine-held, model-pointed condition is the trial's road need, on road stops only, shipped off.

### 4.5 What an open-ended act can and cannot change

**Can:** a part of the place to one of 10 states (lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled,
marked) or its access; a thing broken, mended, found, destroyed, hidden or moved; a person's belief or feeling (never a
companion's); a situation's parts by the situation's own change names; up to two new things made (a part, a person, a thing);
on failure, time, a little health, heat, or the thing relied on broken.

**Cannot:** items in the pack or coin; the character's stats or abilities; a companion; a person's willingness or deeds
outside a situation; the map (no road made); start a fight; anything not in the numbered list for that place.

So the engine's answer to "the player did something nobody anticipated" is one call that must express the result in that
vocabulary. What it cannot express is told as working with nothing lasting, or is not settled.

### 4.6 How the code keeps itself honest

A startup data check of 2,362 lines; a replay tool that feeds a recorded session back and compares the save's fingerprint
after every input; a stub that answers every model request by schema so tests run with no model; a determinism test across
two processes; and a couple of dozen ratchet tests that scan the source (model calls inside transactions, module state, who
may write health, pure modules, the acting character). The push guard is a Claude Code hook, not a git hook.

### 4.7 What looks fragile (the survey's list; it is a reading of the code, not a measurement)

- One class and one 7,000 line file carry the turn; the reading step alone is about 310 lines with more than 15 switched
  paths.
- Dispatch by 41 hand-written kinds, and a closed effect vocabulary behind `other`.
- Targets are numbered codes rebuilt for each call; a change names a code, not a thing.
- Free-text marks are the only place a new lasting fact can live, and nothing reads them.
- Seven reader option modules were each wired by hand (about 2,820 lines, nothing shared): options, their binding, and their
  place in the audit, the ruling and the narrator's brief are not one mechanism (`docs/measure/62_trial/options-estimate.md`).
- The operation object has grown to about 45 fields, many added by single features.
- Correctness of prose rests on retries and checks after the fact; each is a call more.
- A rebuild has to carry or replace the data check, about 100 answer schemas and 171,000 lines of tests.

## 5. Where it fails at the unexpected

### 5.1 Two kinds of failure (doc 62, section 2.1)

**Kind A: the words never reached a rule that already existed.**

| Case | What happened | Source |
|---|---|---|
| A roadside sword printed as "Lying here" | 4 of 4 pickups failed. Every reading chose Take and the item. The reader had no handle for it: it read item entities, and road loot is on the place's ground list | c209 hour, `roadside-sword.md` |
| "Walk to Parth" | The destination list did not hold Parth; no movement. With Parth added, the same reading bound (offline replay) | c209 hour |
| "I strum my lute to drive the spiders back" | Read as a healing song on the enemy: 8 mana, healed 0, a round spent, the page said wounds closed. Combat's own force-move rule covers driving back | c209 hour, `combat-trace.md` |
| A thimble wedged in a door gap (controlled setup, live model) | 0 of 4 placements bound; the placement rule existed and worked when the reading was supplied | c209 supplemental |
| The action contract (c209), a whole live hour | 0 of 109 declarations sent to its free-text reader gave a playable offer or an action, in both arms. Every failure came before any rule search: the binder refused the reading | `first-hour-review.md`, checked by me at the source |
| The board's own instruction to hire someone by name | Became talk in 3 of 3 tries; nobody joined | GPU hours, 2026-11-30 |
| "May I have your name?" | A repair turned it into a wager: a round at 1 silver and 30 minutes | GPU hours |

**Kind B: the effect had nowhere to land.** These three are doc 62's own list.

| Case | What happened | Source |
|---|---|---|
| Freeing a traveler pinned under a beam | The road's hook judged from words and action kinds. The old one credited lifting the beam and lifting a hat; the new one credits neither. No record that the obstruction moved | Synthetic probe, `engine-direction.md` |
| Pocketing a tuft of fleece to show a shepherd | The page said pocketed; nothing was kept; later "You don't have that to show" | GPU hours |
| "I knock the dagger out of his hand" | 5 damage; no weapon state; the fanatic used the dagger the same round; both pages said it flew away. Doc 62 notes this one probably has a native home (the enemy's weapon as an item) that was never checked | c209 hour |

**Live failures that are not cleanly one kind.** A heal aimed at an injured elk healed the caster and the page described the
elk's skin knitting (GPU hours). A bench wedged across a passage was saved as blocked, but the reader also added a move that
cost 3 hours 8 minutes, and after a reload the witness remembered nothing of it (live review, 2026-11-23). "Perform for tips"
was read as a persuasion spell: mana spent, no coins (GPU hours).

**Telling failures, which come with both kinds.** The page claims what the engine did not do: a held question or a held
purchase from an earlier line told as done in a later scene; a 48 copper reward given to the writer as "a few coins" and
printed as 3 copper in one arm and 3 silver in the other; a rescue told as done in both arms of the trial's first live run, by three different causes (a stand-in line after three rejected
drafts, a real change of feeling, and a ruling that worked beside a need still pending; `c210-fixes.md`).

### 5.2 What this evidence does and does not show

- **Shown:** the saves are not the problem. Both arms of the c209 hour reopened byte for byte. Buttons and panels worked (158
  inputs) and so did text that reached native combat, forks and attribute handling (46 inputs). The failures sit between the
  typed words and the rule, and between the rule's result and the page.
- **Shown, by doc 62's sorting and by the survey in appendix A:** most of the measured live failures are kind A. Doc 62
  warns: "A trial that does not fix kind A in both arms will credit conditions with gains that belong to the reader."
- **Not shown:** any rate for the whole game. Every number is one seed, one AI player, or a small paired set. The sources say
  so. The c209 count of 109 includes attempts to find the terminal's controls and is a count for that pilot's route, not for
  the ordinary game.
- **Not shown:** how often a real player meets kind B. The kind B cases are few and two of them come from a synthetic probe.
- **Not measured at all:** a human player. Every "player" in these runs was an AI.

## 6. What has been tried

### 6.1 The older rebuild plan (Bundles A to F, Stages 0 to 8)

A Word export outside the repo (section 12). Its principle: "The model proposes; the engine validates, commits and records.
Prose alone never establishes a game fact." It was built in November 2026, features f433 to f539 and some after:

| Part | What it was | Built? |
|---|---|---|
| Stage 0 | Four fixes (a fresh world per campaign, canon fails closed, and others) | Yes |
| Bundle A, Stage 1 | Seeded dice, a recording that replays a turn, timing | Yes, except timing on a real 3060 |
| Bundle B, Stage 2 | One session and one world per campaign | Yes |
| Bundle C, Stage 3 | The executor: prepare, then commit; the outcome record; the turn budget | Yes; 17 model tasks still run inside a transaction |
| Bundle D, Stage 6 | Speaker briefs; memory by kind; obligations that never lapse by age | Yes |
| Bundle E, Stage 8 | Combat on the executor; effect families; a fighter built of parts | Yes |
| Bundle F | llama-server in place of the old model server | Yes, except a measured profile for each minimum card |
| Stage 7 | The scene split into services | Partly. "A scene still has one actor" (doc 45) |
| Stage 4 | Entities and relations; **typed creation proposals** (create a person, a place, an object, connect places, change access) with permission from the situation | Partly: situations and the one act ruling exist. The typed creation proposals and the reference layer were not found built |
| Stage 5 | **Narration from committed outcomes**: the narrator lists what it introduces as structured fields, the engine registers them, then the passage is shown | Not built. Doc 42 holds its timing for a decision of its own |
| Others | One writer per turn; a smaller model for understanding; a trained reader; "Gemma as dungeon master" picking from a menu of valid next moves | Not built or not found |

**What this means for a rebuild (my reading of the table).** The plan fixed consistency: replay, rollback, one runtime, a
budget. Those work. It did not
build the two stages that are about the open world: creating what the player reaches for (Stage 4) and keeping the page tied
to what was committed (Stage 5). The faults the owner now names sit in those two stages.

### 6.2 Codex's sandbox, c100 to c209: sixteen approaches and the review's verdicts

Codex's work on `codex/*` branches carries the feature ids c100 to c209 (late November to 2026-11-30). Much of it is experiments
on exactly this problem. Claude reviewed it on 2026-12-01 (overall C minus; diagnosis A minus, convergence D) and Codex answered
twice. The review's ranking, with the verdict each got (review section 9; the disagreements are in appendix A, part C). The
verdicts are the review's; the evidence column is my one-line pick from the sources:

| # | Approach | Verdict | The evidence in one line |
|---|---|---|---|
| 1 | The engine checks what was actually written against what the chosen rule may and must change, and rolls back on a difference (c182) | Build | Three injected faults rolled back; cost no honest action. It cannot tell that the wrong rule was chosen |
| 2 | One reader given the engine's real options, bound to the same rule a button uses | Build next | The sword and "Walk to Parth". The ordinary reader was the best fulfiller in every comparison |
| 3 | Each deed owned by its character | Build | Fixed a wrong-witness report and a double sale |
| 4 | Consequences stored where later rules read them | Build the pattern | A clue kept through a reopening and private to its holder; a gift that lands in the recipient's pack |
| 5 | Rich narrator context plus an exact outcome account | Build | 21 of 30 good finished pages against 18 with a short brief |
| 6 | Exact offers with confirmation for consequential choices | Keep, narrowly | 4 of 4 real payouts right |
| 7 | Separate permission for lasting effects | Keep, judged from the change | |
| 8 | The whole statement kept attached to each act | Keep as a record | |
| 9 | A trained reader (LoRA) | Research branch | Exact readings rose from 0 to 27 of 40; full outcomes 3 against 2. Training cannot supply a missing option |
| 10 | A backward planner from a wanted effect to a present action | Shelve | Never reached in live play: 0 calls |
| 11 | Other readers: outcome first, previews, deed first | Drop | Deed first protected goods and withheld valid actions |
| 12 | Second opinions and vetoes | Drop | A small-model checker objected to 4 of 4 correct payouts; a second check withheld 3 of 3 feasible repair operations at a crossing (`engine-direction.md`) |
| 13 | Strict word-span front doors: the action graph (c200) and the action contract (c208, c209) | Drop as entry points | 0 of 24 feasible requests; 0 of 109 |
| 14 | A reader per domain with word grammars | Drop | See the review |
| 15 | A narrator composer and closed vocabularies | Drop | The trade pilot replaced 10 of 10 free drafts |
| 16 | A page checker inline | Offline only | 4 of 8 verdicts right |

Also measured, and often quoted: sending every journey through a second reader lost 5 of 5 trips and 6 of 6 sales, and the
ordinary path charged 150 copper on an ambiguous potion (doc 59).

**The lessons doc 62 drew from this** (its section 2.2; doc 62 is by this file's author, and the review it rests on is too):
1. Checks that read the committed change kept fulfillment; checks that judge from words or action kinds lost it, wherever
   they sit.
2. Every layer added in front of the engine bought safety by losing fulfillment.
3. The reader needs the engine's real options.
4. Typed effects per family are a treadmill: each new kind of creativity needed new authored types, and players out-invent
   the list.
5. The narrator does best with the full scene context plus an exact outcome, and must never inherit last turn's input.
6. Memories need a source.
7. The model's intent can be wrong while every write is correct, so something must compare the reading with what the chosen
   rule can do, before the charge.

**One point the review and Codex did not settle:** how to represent what the player meant to change, so that a rule that fits
the roles but not the aim (the disarm told as damage) is caught. Codex: matching actor and target alone would pass the disarm.

### 6.3 Codex's design docs 50 to 61

One line each; the full inventory with what was built and measured is appendix A, part A. All are proposals; none is approved
for the main line.

- **50, 51, 52, 53 (the narrator):** give the teller the player's question and a typed result of what the engine did; a
  common contract for every kind of passage. Measured in 50: truthful pages rose from 4 of 12 to 11 of 12, but complete turns
  only from 1 of 12 to 4 of 12.
- **54 (agreements):** one protocol for offers, accepted terms, performance and reward, with one authority for each fact.
- **55, 56 (physical results):** a capability slot on a thing ("what a repair makes possible"), with incarnation and role, so
  a later action can use what an earlier one did. Not built as designed.
- **57, 58 (a dungeon master):** carry the player's clauses, conditions and exclusions to the owning system; account for the
  whole line before any step can vanish; verify the actual writes. Cites Versu and Prom Week.
- **59 (deeds):** every consequential action has an actor, the words that authorize it, a committed result and an audience.
- **60 (shared consequences):** a thin physical rule (load classes, a support profile) so one player's act changes another's
  options.
- **61 (the action contract):** a typed envelope with modes (do, attempt, say, ask, if, future, quoted, negated), a rule
  registry, a backward planner, six new tables. Built as c208 and c209. Failed live the same day (0 of 109). The doc was not
  updated.

### 6.4 Codex's own decision on direction (2026-11-30)

`engine-direction.md` (section 12 for the path): "Return primary development to Meravia's ordinary play path. Keep the recent
worktree, the existing world rules and the newer capabilities that improved what a player can actually do. End the action
graph, multi-pass GM and helper veto as candidates for the global default this milestone." Its next step was the road rule:
pass "the participant, obstruction and verified change into encounter settlement". Its own caution: confidence is "moderate
that changing the ordinary path will suffice for unfamiliar actions across the whole game". Its test for reversing: "if two
unrelated rule families repeatedly complete unfamiliar requests with supplied readings, yet natural inputs still fail, a
dedicated recognition prototype deserves another head-to-head."

### 6.5 Codex's design rounds on the engine (2026-11-29 and 2026-11-30)

In two days Codex ran ten rounds in which it and fresh AI readers wrote engine designs as pseudocode, and panels of fresh AI
readers scored them. No file names the models; the files say the readers are separate contexts of one model family. Appendix D
has each round. The reader of those files opened about two thirds of them and used the rounds' own summaries for the rest.

**The designs, merged across rounds** (appendix D, part B):

| Design | Mechanism in a line | Where it ended |
|---|---|---|
| Direct dispatch with a published rule contract | One grounded deed goes to the rule that owns it; the rule states its prerequisites, costs, outcomes and who reads the result later | Built as the control in c200: 0 of 24 feasible requests, 5 of 20 ordinary controls |
| Offers shown to the player | Rules supply exact choices with target, terms and cost; the player confirms; terms are checked again at commit | Built (c205). Kept for consequential transactions only |
| Compare executable readings | The model proposes small programs over the engine's operations, among them "only a question"; the engine previews each and asks only where they differ in cost, risk or custody | Never built |
| Physical relations | Engine-owned relations between real things (rests on, attached to, supports) with an owner, a lifetime and what ends them; ordinary actions read them at use | Built as a placement prototype (c201): the developer's cases passed, independent cases failed at the reading. A door-support experiment won a 26-draft tournament and was not built |
| The action graph | One read into acts and their relations, each tied to the player's phrases; rule owners project effects; checks on the whole bargain before any debit | Built and measured (c200): 0 of 24 feasible, 4 of 20 controls |
| One step at a time | Do the first authorized act; keep the rest as a continuation that resumes on an observation or a choice | Never built as a design |
| Plan backward from the result | A bounded search over rule contracts from a wanted effect, verified forward | In the c209 build; never reached in live play |
| An editable preview | The player sees and corrects the plan before it runs | Never built |
| A ruling backed by the next action | Every consequential ruling names a later ordinary action that reads its result; the actual writes are verified | Design only |
| A common action contract | What the player authorized and what each rule can do are two typed descriptions, matched before any act; forward compile, bounded backward search | Its plan reserved c208. Built in part as c208 and c209 (doc 61) and failed live: 0 of 109 (section 5) |
| The ordinary path, improved in place | Keep the ordinary reader and the native rules; fix consent and what the road rule learns after an action | Chosen as the default line on 2026-11-30 |

**What the rounds agreed on.** The engine owns checks, costs, custody and state. A request to know something never authorizes
spending or movement. Every lasting effect needs an ordinary later action that reads it, and an end. Knowledge is per viewer.
A cheap direct path stays for clear commands. A second model's approval is not enough authority to spend. Failures sit at
several stages (the reading, the repair, the rule, the narrator's rewrite), so a better reader alone does not fix play.

**What stayed in dispute.** A better ordinary game first, or a test of the architecture first. Confirming with an exact offer,
or acting directly on a clear line. Searching forward from the acts or backward from the result. Whether physical relations
are the core or one subsystem.

**Four cautions from these rounds.**
1. **Paper scores did not predict play.** The action graph scored 91 to 93 from its readers and completed 0 of 24 when built.
   The same four designs scored 95 to 98 in one round and 77.75 to 89.5 in the next under another rubric. The tournament was
   set to stop at the first 98.
2. **No panel thought any design could carry the whole project.** Three forecasters asked whether the ordinary route or a
   declaration-first route could deliver the goals all answered "neither". Their guesses for a good first hour: ordinary 46,
   36, 46 of 100; declaration first 39, 43, 35. For a sustained campaign: 24, 18, 25 against 32, 29, 32. These are opinions.
3. **The contract's own panel named the step that then failed.** It warned that the plan's milestone hands the compiler the
   typed effect, and that turning ordinary words into that typed effect was not specified. The live hour failed at exactly
   that step.
4. **By the reader's search, no round looked at any system outside the project,** none measured the time of a new design on
   a card, none counted the cost of authoring rule contracts, and every case came from an AI reader or the author.

### 6.6 Trial 62: holds and freeing them (the rewrite's method; "conditions and triggers" in the documents)

**The idea (doc 62, written by Claude, 2026-12-01).** Native rules first. For a fact no native rule holds ("pinned under a
beam", "winded and wary", "a rope tied to a branch"), a **condition**: a short text the model proposes, on a holder, with a
weight from a small data menu (a modifier, blocks one named action, enables, hides or reveals, a trigger, a need), a
lifetime, and who can perceive it. The engine decides what it may do, how long it lasts and what removes it. The tabletop
precedent is Fate's aspects. Options it weighed and set aside: prose as the state (another LLM-run game's transcript drifted
within ten turns: a boar lost 4 HP with no attack, a sword picked up was "never put into your hands" a turn later); a deep
simulation (huge authoring cost and players still outrun it); typed effects per family (a treadmill).

**The trial.** Two arms on one tree that differ only in one data switch (`data/rules/road.yaml condition_needs`), measured on
a traveler pinned under a beam on the road, with a gate written first (`docs/measure/62_trial/gate.md`). Feature id c210.

**What ran, in order** (every report is in `docs/measure/62_trial/`):

| Run | What it was | Result |
|---|---|---|
| C1 controlled | Model answers supplied | Conditions freed the traveler 1 of 1, native 0 of 1; 8 calls against 6 on a matched success; the write check caught 16 injected faults |
| R1 live | First live run | 0 of 4 in both arms. The binder demanded an exact copy of the player's words. The reader's copy lacked the leading "I" in 5 of 8 runs; 4 attempts were refused for it, each after a second reading the audit forced because the scene said "the merchant" and the need said "the traveler". The design question was not reached. The page claimed a release in both arms |
| Four fixes | (1) Binding on a run of the player's own words. (2) The holder named, and the need written as the holder's doing. (3) A ruling on a step aimed at the holder is told the need, and relief is its own answer. (4) The same narrator brief in both arms | After fix 1, 0 of 8 wordings were refused |
| R1b live | 24 runs, the stop's default strength check on | Conditions settled 5 of 8 wordings, native 0. Native has no way to settle a road need from a free method, so its 0 is by construction. **Every settlement was the default check's die. No model judged the method.** Invented watchmen on 15 of 26 native pages and 13 of 15 conditions pages |
| R1c live | The default check off, so every attempt went to the ruling | Conditions 4 of 8 (exactly the wordings where native's die also succeeded), native 0. The ruling answered relief 8 of 8, always "strength, hard". Nothing shows it judging the method |
| R1d probe | Eight lines a fair game master would not count | The ruling refused three. But "stuff my pack under his head so hes comfy" **settled the need and paid 163 coins**, and a bare declaration of the result was given relief and then failed its die. The ruling supplied a method the player never stated |
| Bench | The narrow question alone, on a rented card | Section 7 |
| Relief check built | One small call asked before any die: a quote and yes or no; the engine counts a yes only when the quote is a run of the player's words; it can only withhold relief | Built under six step numbers (ten commits and one fix), each reviewed |
| L0 live, 2026-12-02 | The game's own check asked 139 bench lines | Probe lines 0 of 8 yes (met). Agreed lines 4 wrong of 96 (met, at the limit). **Unqualified help 8 wrong of 12 (not met).** Nothing further ran |

**The owner's gate changes (all 2026-12-01).** The relief check is allowed and its time counts; the line forbidding an added
model call was removed; a player gaming their own game is not an exploit; the timing line may be loosened where that makes the
game more fun.

**What was never run:** the fresh cases frozen for the gate (T01 to T12, written by a fresh session; only the beam, T01 and
T03 can tell the arms apart), triggers, any combat use of a condition, any case with two conditions together, a human player.

**What it shows, kept to what the records support.**
- A condition can hold the fact, and a write check can make sure only that condition is removed.
- The weak point was never the store. It was **who judges that an attempt relieves the need**: the big ruling does not; a
  small dedicated call does much better but is inconsistent on help offered with no method stated.
- The first live run failed on kind A (binding and naming) in both arms before conditions could matter, as doc 62 warned.
- Nothing here says whether conditions carry over to anything but one need on one road stop.

### 6.7 What the relief check's last run says about the model

On the twelve lines of unqualified help the check said yes to four ("ill help you", "let me help u", "i help the kid", "I help
the sick traveler") and no to eight ("I'll fetch your goat", "I'll get you out of that", "need a hand with that?", "let me help
you get out of this mess"). Under either way of labelling those lines it is wrong on at least four. The prompt holds two rules
that pull against each other (a line that only declares the outcome states no method; an offer of help that names no method
states ordinary effort). My reading that the model answers the shape of the words is not proven: twelve lines at one draw each
cannot separate it from the length of the line or from noise. The full table and the reader's check of it are in
`relief-l0.md`.

## 7. What is known about the local model

Each line is a measurement with its source; each is small. Gemma 4 12B unless said otherwise.

**The reader (`interpret_action`).**
- The review's reading: the ordinary reader was the best fulfiller in Codex's comparisons of readers (5 of 5 trips; both
  acquisitions where an experiment got neither). One exception: on a bank of 40, tuned readers gave 3 full outcomes to its 2.
- It fails when the engine does not offer the option (the sword, Parth), not when the language is odd.
- It does not copy the player's words exactly: its copy lacked the leading "I" in 5 of 8 runs (R1), and "copied evidence
  does not match the declaration" was the binder's reason 17 and 19 times in the c209 hour. The fault is as much the strict
  binder's: once any run of the player's own words was accepted, 0 of 8 wordings were refused (R1b).
- It adds steps the player did not ask for (a move costing 3 hours 8 minutes beside a barricade, live review of 2026-11-23;
  an aid attempt beside a stretch, R1b).
- Given the wrong menu it picks a wrong rule with confidence (the healing song on the spiders).
- Durations do not survive the handoff: "wait sixteen hours" was read as 960 minutes with a dawn deadline nobody asked for,
  and the clock advanced 114 (doc 57); "a four-minute wait advanced thirty" (doc 50).

**The big ruling (`act_ruling`).**
- Asked whether a stated method works, among everything else it must answer, it does not judge the method. It returned the
  same check for eight different methods (R1c) and counted a pillow as freeing a pinned man (R1d).
- It supplies a method the player did not state.

**A narrow question on a small prompt (the relief check).**
- On the bench (rented RTX 5090, another llama.cpp and request path, and a prompt two sentences shorter with no sentence on
  plain help): 2 wrong of 96 agreed lines, all 8 probe lines refused, the same answer on all 5 samples for 96 of 96 lines.
- In the game (owner's card): 4 wrong of 96, 0 of 8 probes, 8 wrong of 12 on unqualified help. Median 0.40 s a call, 398
  prompt tokens of which 258 came from the cache, 26 answer tokens. The calls were made in a row and share a prompt prefix,
  so this is not the check's time inside a turn.
- Smaller models were not close on the same bench: Qwen3.5 4B 7% false relief and 20% false refusal; Granite 4.1 3B 19% and
  12%; Qwen3.5 2B 10% and 58%; Ministral 3 3B 3% and 71%.

**The narrator.**
- Full scene context plus an exact outcome: 21 of 30 truthful, complete, actionable pages against 18 with a short brief. Rich
  context beat the short brief on actionable discoveries 4 of 5 against 1 of 5.
- It invents people (the watchmen) and claims outcomes the engine did not commit unless told exactly what did not happen.
- Vague inputs become wrong specifics ("a few coins").
- Stock narrator, 12 situations of questions and waits: truthful pages 4 of 12, complete turns 1 of 12 (doc 50).

**Second readings and checkers.**
- The audit forces second readings with wrong reasons (R1b).
- Every veto or second opinion measured lost honest actions (section 6.2, rows 12 and 14).
- A page-checking helper: 4 of 8 verdicts matched on labelled cards. In a separate comparison, thinking gave 3 of 8 against
  2 without it, and cost 4.46 s more a card at the median (doc 58).

**Thinking.** Off for every task by the owner's decision. Gemma 4 thinks unless it is told not to on the
server and in each request; the bench needed three settings (`bench/report.md`).

**Time.** Owner's card, 2026-11-23: median turn 6.6 s, 95th percentile 14.9 s. In the trial (R1c), settled turns in the
conditions arm were slower (medians 11.7 s against 8.2 s); first attempts overall 10.0 s against 8.8 s. A 3060 has not been
measured.

## 8. Requirements already written for a new engine

**Doc 63, lines of several actions** (asked for by the owner on 2026-12-01; `docs/design/63_lines_of_several_actions.md`):
R1 answer every clause; R2 each step carries its own words; R3 run in order; R4 record each step's result; R5 hold back a step
that needs a failed one; R6 judge each step as typed against the real state; R7 refuse in the world's voice; R8 price each
step apart; R9 stop where the player stopped; R10 keep the page and the game in step; R11 be quick (one reading, one passage);
R12 in a fight, tell what was not done. Its open questions are in section 10.

**Doc 62's division rule.** If a native rule owns the state, the change goes through that rule and nothing else. A free-form
fact is only for what no native rule holds. "If the trial keeps finding facts that should have a native owner, that is a
finding for the rebuild, not something to cover with conditions."

**From the review and Codex's answers, agreed by both.**
- One identity scheme for what happened (actor, input, occurrence, operation) and one authority for each fact.
- A write check inside the transaction, and a deterministic check before the charge that the chosen rule fits the reading.
- Options, their binding, and their place in the audit, the ruling and the narrator's brief as one mechanism.
- Evidence kept in the repo, not on one machine.

**From the older plan, still standing.** One path from proposal to fact. One owner for each kind of change. "The test for a
structural change: would it make the failure impossible, easier to detect, or cheaper to fix? If none, it is not the fix."
Four answers to uncertainty: clear and covered, resolve; clear but needs a ruling, rule and validate; truly ambiguous, ask one
question; a required call failed, keep the state and retry, and never treat it as an outcome in the world.

**From doc 45.** The eight rules for acting characters (section 3.5).

## 9. The owner's decisions that bind a design

Dates and words as GOALS.md or the session records give them. Some are the owner's own words and some are GOALS.md's wording
of the decision; appendix B, part B, gives the line of GOALS.md for each and the fuller table.

| When | Decision | Words |
|---|---|---|
| Pre-alpha row | Rebuild now if it serves the game | "major reconstructions of the game should be done now rather than later if it helps serve the game overall" |
| 2026-11-02 | Each action its own operation | "A committed action is never undone because its narration failed" |
| 2026-11-02 to 06 | The budget | 60 seconds of model time on the minimum cards; "The budget is not raised" |
| 2026-11-05 | The runtime | llama-server shipped with the game; "a hosted model stays out" |
| 2026-11-08 | Open resolution | "The engine should prevent impossible outcomes without preventing unexpected ones." |
| 2026-11-08 | What the model may do | "The model interprets consequential actions and proposes causally linked changes. The engine validates ... before committing them." |
| Undated row | Adjudication | "the player's request should create an opportunity for adjudication, not an automatic entitlement" |
| 2026-11-13 | No patches | "let's make sure in the future we aren't patching specific scenarios but instead building infrastructure that is all encompassing" |
| 2026-11-16 | Earlier decisions are not law | "no earlier decision be taken as law where it stands in the way" |
| 2026-11-22 | One reader | "The line is read once by the model, for everything the engine needs, chosen from what the engine offers" |
| 2026-11-22 | Decide, then speak, closed | What a person does with a line is chosen by the engine, "not by a second model call" |
| 2026-11-23 | The owner's card decides for now | "the 3060 estimates shouldn't dictate gameplay for now until we can prove the game is fun" |
| 2026-11-24 | Multiplayer order | "Friends playing together as a party should be the first priority with them being able to split up being the focus after." |
| 2026-11-25 | Speech from the model | "her dialogue should be from the engine not the script when possible" |
| 2026-11-30 | Codex branches are a sandbox | Merged only after Claude's review and the owner's approval |
| 2026-12-01 | Rebuild very likely | Section 1 |
| 2026-12-01 | No past saves | "we shouldn't worry about past saves as a whole engine rebuild is being discussed" |
| 2026-12-01 | Authentic play | "A player gaming the system is fine we can only plan for people authentically playing the game." |
| 2026-12-01 | Several steps | "lines with multiple steps should be done one at a time. If i say 'I run to the log then lift it' I should first run to the log then lift it but if i can't run to the log I can't lift it." |
| 2026-12-01 | The aim | "it shouldn't be that anything is possible but that the game responds and feels alive" |
| 2026-12-01 | Success and failure both told | "The player never sees the game mechanics as a pass fail it is just told to them through the world." |
| 2026-12-01 | Time against fun | The gate's timing line "can be loosened if it means making the game more fun overall" |

**Two decisions that pull against some designs, worth knowing before proposing one.** "Decide, then speak" was closed on
2026-11-22 after a blind reading: what a person does with a line is chosen by the engine, not by a second model call before
each speech. And on 2026-11-23 the owner did not take "witnesses remembering an act first hand from its applied effects".
Either can be challenged with evidence; neither is free.

## 10. What is open

**The owner's, on the rewrite itself.**
1. How far the method of holds reaches: the whole engine, or the path from the typed line to the effect and its telling.
2. Whether main-line work pauses, and which tree the rewrite continues on.
3. Who designs what comes next, and whether Codex has a part.
4. How a design is believed before it is built wide: what is measured, on what cases, written by whom.

**The owner's, left from trial 62 (asked, not answered; do not assume answers).**
5. Do offers and promises in the player's own words ("I'll fetch your goat") count as plain help that gets a roll? Is a
   rescue declared in the first person the same? My answer to both was yes; a bare question is talk; only a line that says the
   world changed with no act of the character stays refused.
6. May a small measure of two shapes of the relief check be planned (one merged rule; or three answers in place of two)?
7. What the rewrite's next step is. Questions 5 and 6 block the relief check as built. Triggers, other holders and the
   other weights are designed and not built. The research this file hands over may change the order.

**The owner's, from doc 63.**
8. In a fight, does one action a round stay, and what happens to further actions typed in the same line?
9. Confirm that a later step that does not need the failed one is still attempted.
10. A GOALS.md row for lines of several actions (proposed wording is in doc 63; made only on a yes).

**The owner's, from doc 62.**
11. May one player put a condition on another player's character in the real game? (Never in the trial.)
12. Do perceptible conditions show on screen?

**For the design, not yet answered by any evidence.**
13. How an effect nobody anticipated is represented and stored so that later rules read it.
14. Who judges that a stated method works, and with how many model calls.
15. How the reader is given every real option without a prompt too long for the card.
16. How the page is kept to what was committed without a check after every passage.
17. How a rule that fits the roles but not the aim is caught (the disarm).
18. What of the present engine is kept: combat, the economy, memory, the stores, the gateway, replay, 171,000 lines of tests.

## 11. Questions for the research session

These are the questions the record leaves, put as neutrally as I can. My leanings are in section 14. The rewrite's method is
given (section 2): holds and freeing them. The research is into what infrastructure carries it best across the whole game.

0. **What do holds need in order to be general?** Where a hold is stored and on what kinds of holder (a person, a thing, a
   place, a road stop, a fighter). Who may place one and from what evidence. What may free one, and who judges that. How
   native rules, a fight, the reader's options and the narrator's brief each read a hold. How a hold is capped and ended so
   nothing grows without bound. How a hold is known per character, for several players.
1. **What is the smallest set of mechanisms that covers kind A and kind B together?** The record treats them apart. Is there
   one representation of "what the scene offers" that the reader chooses from, the rule acts on and the narrator is told?
2. **Representation of world facts.** The options doc 62 weighed were prose as state, deep simulation, typed effects per
   family, and native rules plus free-form conditions with bounded weight. Are there others that fit a closed engine and a
   small model: properties and tags on things with a few general rules; a store of relations with rules over it; components
   on entities; an event log as the source of truth?
3. **Where the model sits.** Choosing among offered options; proposing structured changes the engine validates; answering many
   narrow questions; calling tools in a bounded loop (the one-reader decision of 2026-11-22 names a "bounded tool-calling loop
   for dependent steps (prototype measure later)"). Which of these has evidence at 12B, and which fits 60 seconds on a 3060?
4. **Binding.** Word spans failed. Numbered codes for each call work but name nothing lasting. What is a stable handle for a
   thing the narrator mentioned a moment ago?
5. **The narrator's inventions.** Stage 5 of the older plan (register what the narrator introduces before the passage is
   shown) was never built. Is that the missing half of "nothing is described that the game cannot back up"?
6. **A line of several steps** (doc 63): read once and bind all steps, or read each step after the one before it resolves?
7. **Multiplayer from the start.** Which representations make "whose is this, who knows it, who sees it" cheap?
8. **Migration.** Replace in place family by family (the older plan's way), or a new core beside the old with the stores
   kept? What do the stub, the replay recordings and the ratchet tests carry over to?
9. **Measurement.** What is the cheapest honest test of a design before it is built: a bench of lines on the card (139 lines
   took 58 seconds), cases written by a session that has not seen the design, labelled blind?
10. **Cost.** What does each design add to a turn in calls and seconds on the owner's card, and by estimate on a 3060?

**Prior art that may be worth reading.** This list is from my general knowledge, not from the project's record, and I have
not checked any of it for this purpose. Already cited in the project: Fate's aspects (doc 62); Versu and Prom Week (doc 57);
Discworld MUD, CircleMUD, Achaea, AresMUSH (the owner's older multiplayer note). A search of Codex's design-round files found
no mention of any outside system. Not yet looked at, as far as I can tell:
- interactive fiction's action processing, where every action passes the same ordered rulebooks (Inform 7, TADS 3);
- MUD and MOO engines where behaviour lives on objects (LambdaMOO, Evennia);
- games built on a few general properties and rules so that unplanned combinations work: the "chemistry engine" of The
  Legend of Zelda: Breath of the Wild, the surfaces and statuses of Divinity: Original Sin, Dwarf Fortress materials, Caves
  of Qud's parts and events on entities, NetHack's object properties;
- logic and rule languages used for game mechanics (Ceptre, answer set programming);
- work on language models that keep a structured game state (tool calling with grammar-constrained output, the FIREBALL
  data set of tabletop play with state, text-game benchmarks such as TextWorld and Jericho, generative agents).

## 12. Where everything is

**Repos and branches.** All are worktrees of one repository. Nothing on a `codex/*` branch is pushed.

| Tree | Path | Head |
|---|---|---|
| Main line (the owner's working folder) | `C:/Users/tstil/Projects/dnd_ai`, branch `play/faults` | `61b06eb` (f867), 53 uncommitted files |
| Trial 62, where the rewrite is built (this file lives here) | `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai`, `codex/trial-62` | `5e988de` adds this file and the next commit corrects it, on top of `2a2eaf4` |
| Sandbox pin, c172 to c209 | `C:/Users/tstil/.codex/worktrees/meravia-commission-design/dnd_ai`, `codex/commission-design` | `092ca27` |
| Integration of c100 to c171 | `C:/Users/tstil/.codex/worktrees/meravia-integration/dnd_ai`, `codex/integration` | `9df9f86` |
| Market pilot | `C:/Users/tstil/.codex/worktrees/meravia-market-pilot/dnd_ai` | `9bffcfb` |
| Others | `meravia-codex`, `meravia-starting-gifts` under the same folder; `C:/Users/tstil/Projects/dnd_ai-phone-handoff` | |

The sandbox has no commit for each feature: c100 to c171 are one merge and c172 to c209 one snapshot. What was built is known
from the docs and the test names, not from the history.

**Documents.**
- Goals and rules: `GOALS.md`, `CLAUDE.md` (both trees; the trial copy of GOALS.md has two rows the main copy lacks).
- Design docs: `docs/design/` in each tree. Docs 50 to 61 and 63 are on the trial branch only. **Doc 62 and 62a are in the
  main folder only, untracked:** `C:/Users/tstil/Projects/dnd_ai/docs/design/62_conditions_and_triggers_trial.md` and
  `62a_codex_trial_brief.md`.
- The review and Codex's answers, **main folder only, untracked:** `C:/Users/tstil/Projects/dnd_ai/docs/reviews/`
  (`2026-12-01_codex_review.md`, `2026-12-01_codex_response.md`, `2026-12-01_codex_response_to_revision.md`).
- The fresh cases for the trial's gate: `C:/Users/tstil/Projects/dnd_ai/docs/measure/fresh_cases/cases.md` (untracked) and
  `docs/measure/62_trial/fresh-cases-freeze.md` on the trial branch.
- Trial 62's records: `docs/measure/62_trial/` on the trial branch. Start with `handoff-next.md`, `gate.md`, then
  `c1-live.md`, `c210-fixes.md`, `r1b-live.md`, `r1c-live.md`, `r1d-probe.md`, `bench/report.md`, `relief-check-plan.md`,
  `relief-runs.md`, `relief-l0.md`, `options-estimate.md`.
- The older rebuild plan: `C:/Users/tstil/Downloads/meravia rebuild plan copy.docx` (2026-11-10, the newer) and
  `Meravia Rebuild Plan.docx` (2026-10-31). The older reviews are beside them: `Meravia Infrastructure review.md`,
  `Meravia_Infrastructure_Overhaul_Recommendations.txt`, `Meravia Overhaul Critique.md`, `Meravia_Code_Quality_Review.md`,
  `gemma implementation meravia.txt`, `meravia_review_2026-11-15.md`, `Meravia_MUD_and_Multiplayer_Design.txt`.
- Multiplayer: `docs/design/45_multiplayer_revised.md`. The one reader: `docs/design/39_one_reader.md`. The playable hour:
  `docs/design/42_the_playable_hour.md`. `docs/design/ROADMAP.md` and `docs/design/README.md` are stale (section 13).

**Evidence outside the repo (this machine only).**
- Codex's live hours and comparisons: `C:/Users/tstil/.codex/scratch/`. The ones this file leans on:
  `meravia-c209-live-first-hour-20261130/` (`first-hour-review.md`, `comparison-counts.json`, `roadside-sword.md`,
  `combat-trace.md`), `meravia-gpu-hours-20261130/first-hour-review.md`, `meravia-engine-direction-20261130/`,
  `meravia-narrator-paired-1795942962338/REPORT.md`, `meravia-reader-next-round/REPORT.md`,
  `meravia-c200-action-graph-1795996551745/`, `meravia-c199-unfamiliar-1795985138363/`.
- Codex's design rounds: the folders named in appendix D.
- Codex's earlier reviews: `C:/Users/tstil/.codex/visualizations/2026/` (material up to 2026-11-26 only).
- Trial 62's raw runs: `C:/Users/tstil/.codex/scratch/meravia-trial62-c1b-78513451/` (`live-r1`, `live-r1b`, `live-r1c`,
  `live-r1d`) and `C:/Users/tstil/.codex/scratch/meravia-trial62-relief/` (`l0/` and seven folders of prepared starts).
- The bench: `C:/Users/tstil/.codex/scratch/meravia-relief-bench/all/results/`.

**Code to read first.** `scenes/world.py` (`turn` at about line 2645, `understand` 3394, `interpret` 4808, `execute_deed`
2155, `on_other` 7029), `engine/operation.py`, `engine/asked.py`, `engine/act.py`, `engine/targets.py`,
`data/rules/changes.yaml`, `data/rules/act.yaml`, `engine/actions.py` (the 41 kinds), `llm/gateway.py`, `llm/contracts.py`
(`ActionPlan`, `ActionIntent`, `ActRuling`), `data/rules/budget.yaml`, `simlib.py` (the stub), `tools/rerun.py`.
For the trial: `engine/road_rescue.py`, `engine/road_relief.py`, `scenes/road_reading.py`, `tools/road_rescue_live.py`,
`tools/relief_game_check.py`.

**Running things on the trial branch.**
- Python: `C:/Users/tstil/.codex/meravia-evidence/codex-integration/suite-venv/Scripts/python.exe`, with `PYTHONUTF8=1`, and
  `MERAVIA_NO_SERVER=1` for anything offline. `MERAVIA_SAVES` and `MERAVIA_LOGS` always point at fresh scratch folders.
- The trial's tests and its guard set: `docs/measure/62_trial/scripts/guard.sh` (43 tests, 0 failed at `e5b4738`, the last
  commit that changes a `.py` file). The full suite was not run on this branch, by the owner's ruling for the trial.
- A live run needs the owner's GPU window, asked for and given in the session, each time. The run sheet is
  `docs/measure/62_trial/relief-runs.md`. The prepared starts stay valid only while no `.py` file in the repo changes.

**Rules that bound this session and that the owner may want kept.** Work on the trial branch only; never merge or push;
nothing live without a GPU window given in the session; never the owner's saves or logs; no regex or word list deciding
meaning, consent or effect; no new narrator rule; an independent reader re-derives every live report's claims from the
record before it is committed.

**The state of things at the time of writing.** The trial worktree is clean after the commit that corrects this file. Nothing is
pushed. No game server or model is running; the card showed about 3.2 GB in use by desktop programs and no `llama-server`.
The main folder has 53 uncommitted files and several untracked documents this handoff depends on (doc 62, doc 62a, the
reviews, the fresh cases). **Those exist nowhere else. They should be committed or copied before anything cleans that folder.**

## 13. What is unverified, stale or second-hand

- **This file was checked once before it was committed.** A Sonnet reader, given the file and the records and none of my
  notes, checked sections 1 to 11: the trial and bench figures against the trial's records, the quotations against GOALS.md
  and the other records, the table of sixteen approaches against the review, the counts of section 4 against the code, and
  section 5.1 against Codex's reports. It found five claims the records contradict, and all five are corrected here: the
  count of refused runs in R1 (4, not 5); the list of the four fixes; "the weak point at every run"; a figure given to the
  wrong case in the approaches table; and the number of the scene's base classes (34, not about 40). Of 33 quotations, 31 were
  found word for word. The code counts all matched. It did not read sections 12 to 14 or the appendices. Its report is
  `64_rebuild_handoff/E_handoff_check.md`; its line numbers are those of the file before the corrections.
- **The correction of 2026-12-02 was not checked by that reader.** After the first commit the owner said the method of
  holds and freeing holds is the rewrite. Section 1 items 1, 7 and 9, the first five blocks of section 2, item 7 of
  section 10 and question 0 of section 11 were rewritten for that, with smaller wordings in the header and in sections 2,
  6.6, 10, 12 and 14. The words "hold" and "freeing a hold" are the owner's;
  their mapping onto "condition", "need" and "relief" is mine. The counts of commits and lines are mine, from the history.
  The appendices and the older records still describe the work as a trial that would inform a later rebuild.
- **The appendices were not corrected and hold errors I know of.** Appendix A reverses doc 58's thinking comparison (doc 58:
  thinking gave 3 of 8 matching verdicts against 2 without it). Appendix A and `c1-live.md` say 5 runs were refused in R1 for
  the reader's copy; `c210-fixes.md` corrects that to 4 from the run's own record. Appendix C says "about 40 mixins". Where an
  appendix and this file differ on a figure, this file was checked later.
- **I did not verify the surveys line by line.** Checked by me at the source: the c209 figures (109, 0, 0 calls to the rule
  compiler); the sizes of the largest files; the 2026-11-23 review's bench case; doc 50's table; doc 57's wait; doc 58's
  thinking test. The trial 62 figures are from my own reports, which the reader above checked against the trial's records.
- **The c209 count is narrower than it is often quoted.** 0 of 109 is for inputs sent to that pilot's reader, includes
  attempts to find the controls, and sits beside 204 inputs that worked by other routes. `comparison-counts.json` also shows
  13 and 14 "program_offer" decisions beside "0 playable offers", which nothing explains.
- **Second-hand or not found:** the c205 result "3 of 3 against 0" for exact offers; the "3,795 minutes" figure for c202; the
  review's counts of 25 switches and about 150 branch sites. Build status is unconfirmed for c127, c173, c174, c183, c184 and
  c198.
- **Every "player" was an AI and every count is small.** No rate here is a rate for the game.
- **The 3060 was never measured.** All its figures are scaled estimates.
- **The bench and the game disagree** on the same 96 lines (2 wrong against 4), on different llama.cpp builds and request
  paths, with two sentences added to the prompt. Which difference caused it is not known.
- **The trial's gate moved four times,** each by the owner and dated. "Passes the gate" means nothing without the date.
- **In the trial, `live()`'s loop and a case run against a real model are still unverified.** Only L0 ran on the final build.
- **Stale documents:** `docs/design/ROADMAP.md` (2026-11-10; lists as future what is built); `docs/design/README.md` (lists
  docs 01 to 11 only); doc 61 (not updated after its own live result); doc 42 and doc 45's counts (written against f806; the
  code is past f867); the older plan's log (stops at 2026-11-07); memory note "roadmap order" (stale since doc 42).
- **Two GOALS.md copies** differ by two rows (the cap of 15 actions; "Inconsequential inventions shouldn't be grounds for the
  whole thing to be denied"). They are on a sandbox branch and bind the main line only if the owner says so.
- **Doc 62a named Codex as the trial's builder.** In fact Claude sessions ran every live run and wrote the reports. The
  "independent" evidence for conditions and the relief check is mostly the proposer's own.
- **Not read by anyone for this handoff:** combat (`engine/combat.py`, `services/fight.py`), the world's own moves
  (`engine/pulse.py`, `engine/events.py`), `npc/`, the web page, and most of Codex's scratch folders beyond those named.

## 14. My own views

Marked as mine. The owner asked for the state of things; these are what I would say if asked what I make of it. I proposed the
conditions design and I estimated 55% that L0 would clear its bars; it did not. Weigh what follows with that in mind.

These views were written before the owner said, on 2026-12-02, that the method of holds is the rewrite. Views 3 and 4 treat
that method as one candidate still to be proven, and view 5 speaks of a rebuild as something yet to begin when what is built
of it already sits on the trial branch. They are left as written, as a challenge the owner may weigh; the owner's statement
stands and nothing here is built against it.

1. **The front door matters more than the effect store.** The largest measured lever is what the engine offers the reader and
   how a reading is bound. A new engine that keeps a closed list of 41 kinds with slots filled from hand-built lists will
   fail the same way with a better store behind it. I would want one mechanism for "what this scene offers", used by the
   reader, the rule, the audit and the narrator's brief.
2. **Ask the 12B narrow questions, not wide ones.** It chose well among options and answered a small yes or no in 0.4 s. It
   did not judge a method inside a ruling that also had to answer six other things. A design that depends on one big call
   proposing a correct structured effect is betting against every measurement here.
3. **Conditions are not refuted, and not shown.** What failed was the judging of relief, not the holding of a fact. I still
   think a small free-form fact with bounded weight is the cheapest home for kind B. But the trial never reached triggers,
   two conditions together, or a second kind of need, so that is a belief, and a design should not rest on it unmeasured.
4. **I would not rewrite the whole engine on this evidence.** Nothing measured implicates the stores, the gateway, replay,
   the dice, combat's numbers or memory. What is implicated is the path from the typed line through binding, ruling and
   effect to the page. I would rebuild that path as one thing and keep the rest. This is the owner's decision and the first
   question for the research.
5. **Start from a decided tree.** The trial branch carries 45 switches and many readers that lost their comparisons. A
   rebuild begun there inherits them. The main line, or the integration with the losing readers removed, is a cleaner base.
6. **Measure before building wide.** Trial 62's most useful hours were the cheap ones: a bench of lines on the card, cases
   written by a session that had not seen the design, labels given blind, bars written before the run. Its most expensive
   mistake was building for a day before the first live run showed the binder refusing honest words.
7. **The unbuilt Stage 5 deserves a second look.** "Nothing is described that the game cannot back up" cannot be met by
   checking prose after it is written. Either the narrator is told everything it may name, or what it names is registered
   before the player sees it.
8. **Where I may be wrong.** I may be weighing kind A too heavily because it is what the runs happened to find; a real player
   on a fixed front door may meet kind B far more often than these hours did. And "keep the rest" may underrate how much the
   one scene class and its 34 base classes would fight any new path through it.
