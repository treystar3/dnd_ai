# 47. Maren refined: the brief for the design session

This is a brief, not the design. It carries what the session of 2026-11-25 found and what the owner decided, so the design
session starts from the records and not from memory. Nothing here is built. Doc 42's scope is frozen: this work is a new step,
added by the owner as 1h was, and it sits before card session 1 (that session's baseline and the owner's own first hour would
otherwise be taken on a first hour about to be replaced).

## What the owner decided (2026-11-25)

- "Okay we will keep one maren and refine her." One authored Maren, the same every game; not generated.
- "Let's move the maren design to the top": it comes before the reopened H6 and before the gate is called.
- "Her return doesn't need to be fully planned yet but it should be kept in mind when creating her 1st interaction."
- Earlier, still standing: "the tutorial should be forced to go through the motions (think like a pokemon tutorial where you
  can't run)"; "Don't have maren stop the player again they arrive somewhere"; "don't let Maren fight the wolves she only
  enters for the troll"; "bare commands should go through".
- Not decided: whether, when addressed, she answers freely like any townsperson or only from fixed lines (my recommendation:
  freely). Whether "she will stay a stranger" still means anything once there is no walk-off.

## The evidence: ten blind plays, five with her and five without (docs/play/2026-11-25_blind_five/)

Same brief, same five ways of playing, Sonnet testers, every claim checked against the records (check_t1.md to check_t10.md;
testers 6 to 10 played with the save's own flag `player.mentor["never"]`, so she never appeared).

| Measure | Without her | With her |
|---|---|---|
| Completed the first job | 0 of 5 | 4 of 5, the fifth nearly |
| Died | 3 of 5 | 0 of 5 |
| Lines lost before the first contract | 13, 10, 8, 10, 9 | 9, 6, 6, about 11, 6 |
| Lines she took that were not meant for her | none | 5, not counted, 7, 3, 1 |
| Line at which the guild was joined | 12, 4, 3, 6, 4 | 6, not counted, 9, 9, 7 |

What she solves: a first job that can be won, survival (the floor), and getting the contract at all. What she does not solve:
finding the guild (four of five joined sooner without her), and lost lines (the reader's and narrator's, the same in both arms).
What she costs: three to seven of the player's lines a play, and builds f840, f846, f847. Five plays an arm is a small sample.

Her faults still open in play: the hall claim that walks the player to her board whatever direction they named (check_t4, row
10; `HALL_WORDS` holds "guild", scenes/mentor_actions.py about 739 to 750); the floor's rescue never naming her (check_t5: nine
rounds of "hands reach from the shadows", the engine hands the narrator only "a hand catches you", after "No ally is near
enough to shield"); "Step in!" answered "I've got 'em." with nothing done (check_t1); a line kept as her answer with its "pay
the 3 silver" dropped without a word (check_t5, turn 6). Tester 5 ranked her rescue among the three best things and her speech
among the worst.

## The direction proposed to the owner (an overview they have read; not yet approved as a design)

She keeps what she does to the world and loses her claim on what the player types.
1. She walks up once, says her piece, and holds no question open. The next line is read as what it says.
2. Addressed, she answers like anyone else.
3. Her lines hang on events the engine already knows (entering the hall, paying, taking the hunt, arriving, the last wolf, the
   hand-in), each said once, after the player's own line is resolved, costing no input.
4. The forcing is the world's: the board shows only her hunt, the hunt cannot be dropped, the fight cannot be fled or lost.
5. The floor is the engine's, with one fixed line that names her.
6. Ignored, she waits at the hall and stops the player nowhere.
What goes: her open questions and their let-go rules, the walk-off, the hall claim. What is lost: her asking and reacting, and
a way to refuse the tutorial in conversation.

For her return, kept in mind and not planned: attachment comes from her wanting something of her own, the player doing
something for her or choosing about her, and her still being around after the tutorial. The first interaction should leave one
thread of hers unresolved and should not close her off at "goodbye".

## Where she is in the code (a survey, commit 349f670; verify before relying on a line number)

- State: `player.mentor` (storage/campaign.py:118), owned by engine/mentor.py. Stages "" , invite, sign, board, hunt, harvest,
  done. Other keys: never, since, said, chat, posting, briefed, found, troll, troll_done, reminded, walked_off, talked_to_her.
- Entry: scenes/mentor_actions.py `mentor_intercept` (about 473), `mentor_approach` (485), `mentor_tick` (414, called from
  scenes/world.py about 2229 and 2334); `mentor.may_appear` (engine/mentor.py:41; data/world/mentor.yaml).
- Her questions: `kind: mentor` in data/rules/questions.yaml (about 39 to 45, and `open_questions`); `claims_mentor`
  (mentor_actions.py 522); `mentor_let_by` (575), `mentor_return` (1103), `mentor_settle` (164, makes the `maren` person and
  the "gone" news); the `maren` party command (scenes/party_actions.py 132).
- The hunt: `mentor_wolves` (947) and `mentor_troll` (1054) set `Combat.mentor`; the floor and no-flight rule read it in
  engine/damage.py 441, engine/combat.py 3128, scenes/combat_scene.py 295, 901, 908, 1249, services/fight.py 326, 421. The
  board: scenes/guild_actions.py 101, 193 to 197, 464.
- Already there and not read closely: a later troll fight she joins, her settled self after the tutorial. List these first.
- GOALS.md: the tutorial "may be the same every run, because it can be skipped" (about lines 54 and 287); she is a fighter in
  the troll fight only (about 149).
- Tests that reach her: mentor_test, mentor_addressed_840_test, mentor_voice_test, tutorial_stages_461_test, slots_836_test,
  question_deed_833_test, question_lets_go_846_test, unsaid_825_test, board_click_test, breaks_after_action_770_test,
  hire_rows_479_test, intercept_test, hunt_rules_847_test, floor_shown_842_test, floor_figures_842_test, floor_holds_772_test,
  hour_run_819_test, hour_stub_830_test; scans: data_check_once_776_test, owned_state_633_test, hygiene_test, starts_test.

## How it is to be worked (owner, 2026-11-25)

A Sonnet survey before any complex brief; the plan reviewed by `goals-reviewer` before any build; one clause per feature; a
fresh builder after round two and a re-plan after round three. The owner reads every new player-facing line first; no dash
character in story text; new code takes `self.acting`; doc 45 section 2's rules bind every feature.
