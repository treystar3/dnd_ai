# 62. Conditions and triggers: testing the engine a sandbox needs

**Status: a proposal for a bounded trial, for the owner. Revised 2026-12-01** after a review of the first draft (what changed
is at the end). Written by Claude Code (the main session) after reviewing Codex's c100 to c209 and the evidence behind them.
Nothing here is approved for `play/faults` or as the design of the rebuild. It tells another Claude session or Codex how to
find out, cheaply and before the rebuild is designed, whether one design idea adds anything for Meravia. It serves pillars 1
and 2 first, and 4, 6 and 7 as constraints.

**The question this trial answers:** when a player changes the world in a way no rule was written for, does adding open-ended
conditions and triggers let the game honor it, keep it, and let another character or rule use it later, **better than the
same game with the same reader and only its native rules?** And can it do so without a second model call, without letting the
player talk the world into anything, and without losing what already works?

Read sections 1 to 3 for why, section 4 for the design to test, section 6 for the trial, and section 7 for the rules of
working. Related: [the review of Codex's work](../reviews/2026-12-01_codex_review.md), Codex's replies
([first](../reviews/2026-12-01_codex_response.md), [second](../reviews/2026-12-01_codex_response_to_revision.md)).

## 1. Where the project stands

**The goal** (GOALS.md): "a sandbox rpg where the world feels alive and responsive to the player ... the systems should allow
the player to play and interact with the world however they want." Pillar 1: anything the narration names can be gone into,
examined and acted on, or the game says plainly why not; prose and game state agree. Pillar 2: the player can try anything;
what makes sense in the fiction is accommodated, "and the world grows to hold it."

**What the owner has decided (2026-11-30 and 2026-12-01):**
- The `codex/*` branches are a sandbox; nothing reaches the main line without Claude's review and the owner's approval.
- A whole engine rebuild is "very likely as of now. The engine has shown faults in carrying out tasks that weren't expected,
  to truly be a sandbox game a better engine may be needed."
- "For now we shouldn't worry about past saves ... We are still in early development." No converters for old saves.
- On 2026-11-23 the owner did not take "witnesses remembering an act first hand from its applied effects" (GOALS.md, the
  improvisation review's row). This trial adds no such memory.
- Not yet decided: the rebuild's scope, whether main-line work pauses, and who designs it. This trial is input to those.

## 2. What the evidence says

The evidence comes from Codex's work c100 to c209 (live hours on Gemma 4 12B with blind AI players and reopened saves, and many
controlled comparisons), the review of that work, a transcript of another LLM-run RPG, and a review of this proposal's first
draft. Numbers are Codex's unless marked.

### 2.1 Two different failures, and they need different fixes

The live failures fall into two kinds. Telling them apart is the point of this revision.

**A. The words never reached a rule that already existed.**

| Case | What happened | What already existed |
|---|---|---|
| "I wedge the thimble in the door gap so it falls when someone opens it" (controlled setup, live Gemma) | 0 of 4 placements bound; the thimble stayed on the floor | Codex's placement rule (`engine/physical_placement.py`, "falls to the floor below" on opening). A controlled run placed it, a second character opened the door, a third inspected it after reopening. Every live reading stopped before the rule ran |
| "I strum my lute to drive the spiders back" | The reader chose Mending Melody: 8 mana, healed 0, the prose said wounds closed | Combat's `force_move` covers "driving them back" (`data/rules/combat.yaml:107`). The heal selection skipped improvisation |
| The c209 action contract, a whole hour | 0 of 109 free-text declarations delivered, in both arms | The native rules for most of them |
| The roadside copper longsword printed as "Lying here" | Four correct readings of Take; the reader had no handle for the sword | The ordinary pickup rule, which reads the same ground store |

**B. The effect had nowhere to land.**

| Case | What happened | What is missing |
|---|---|---|
| Freeing a traveler pinned under a beam (controlled probe of the road hook) | The old hook credited lifting the beam and lifting a hat; the new one credits neither | Any record that the obstruction moved, so the road judges from words and action kinds |
| Pocketing a tuft of fleece to show a shepherd | The prose said pocketed; nothing was kept; "You don't have that to show" | Any existence for a narrated piece of scenery |
| "I knock the dagger out of his hand" | 5 damage; the fanatic attacked with the same dagger; the page said it flew away | Probably a native one: the enemy's weapon as an item the equipment rule can move. Check first whether it exists |

Kind A is fixed by the reader and its handoff: give it the real options and bind its reading to the rule the trusted control
uses. Conditions do nothing for kind A. Kind B is what conditions are for. **A trial that does not fix kind A in both arms will
credit conditions with gains that belong to the reader.**

### 2.2 Lessons across Codex's sixteen approaches

Full verdicts are in section 9 of the review. The ones that bear on this trial:

1. **Checks that read the committed change kept fulfillment; checks that judge from words or action kinds lost it, wherever
   they sit.** The purchase write check rolled back three injected faults and cost nothing. The road hook, also inside the
   engine, lost the deserved rescue with the undeserved hat.
2. **Every layer added in front of the engine bought safety by losing fulfillment.** A second interpreter on trips lost all 5
   trips and 6 sales; the general veto blocked valid placements; the Qwen checker objected to 4 correct payouts and changed none.
3. **The reader needs the engine's real options.** "Walk to Parth" bound once Parth was in the list; the sword had no handle.
4. **Typed effects per family are a treadmill.** Each new kind of creativity needed new authored types (ferry, folio, crossing,
   placement pilot), and players out-invent the list.
5. **The narrator does best with the full scene context plus an exact outcome:** 21 of 30 good finished pages against 18 for a
   short brief. It must never inherit last turn's input: a held purchase, a held question and unworn hand wraps all reached
   later scenes as if they happened.
6. **Memories need a source.** A reply's `they_promised` field, eligible because the word "promise" appeared, wrote a false
   first-person promise that survived reopening.
7. **The model's intent can be wrong while every write is correct.** The spider heal was a valid heal. A check before the
   charge must compare the reading with what the chosen rule can do.

### 2.3 What the other game shows

The transcript was an LLM running a rulebook by hand, with all state in the chat ("there is no software ... applied by hand").

**Its strength:** anything written is state. "Winded", "unsure of you", "wedged in the door gap" exist because they were
written, with no schema. Its world acted during the player's action (gathering grass for a doll with a boar fifteen paces off:
the boar charged mid-action and three stems stayed twisted in the fist). Its thimble answer was a stored trigger, re-verified
when it fires, that tells the opener only what they perceive.

**Its failures, all missed by its own self-check:** the boar went from 45 to 41 HP in a turn with no attack; the sword was
picked up and the next turn said it was "never put into your hands"; a cutaway let the player read guards' gossip nobody told
them; the clock stamped the same minute on an hour's walk. The engine, not the model, must own the numbers.

**Smaller rules it states well:** an explicit condition ("if he's down") is skipped when false, a presupposition ("while he's
down") is attempted against the actual state, independent actions both resolve in order; rewards come from a source that exists
and are paid only at an explicit hand-in.

## 3. The options for holding unanticipated effects

| Option | Verdict |
|---|---|
| Prose is the state (the other game) | Breaks "the engine decides every number"; drifted within ten turns; the context does not fit a 3060 |
| A deep simulation (physics, materials) | Huge authoring cost; players' methods still outrun it |
| Native rules only, typed effects per family | Right wherever a native owner exists; a treadmill for everything else (2.2 item 4) |
| **Native rules first, plus open-ended conditions with bounded weight and triggers for what has no native home** | **The one to test.** The model names the fact; the engine decides what it may do, how long it lasts, what removes it, and who can perceive it |

**The division rule.** If a native rule owns the state (HP, coin, possession and location of an item, position, a quest, a
relationship, a door's open or shut), the change goes through that rule and nothing else. A condition is only for a fact no
native rule holds: a creature winded and wary, a traveler pinned under a beam, a rope tied to a branch, a half-made grass doll.
If the trial keeps finding facts that should have a native owner, that is a finding for the rebuild, not something to cover
with conditions.

The tabletop precedent is Fate's aspects: short free-text facts on a character, object or scene ("Pinned under a beam"), true
until removed, with small fixed mechanical weight, added by "create an advantage" and removed by "overcome". Untested in
Meravia; whether Gemma 12B can drive it reliably is the main unknown.

## 4. The design to test

### 4.1 A condition

| Field | Meaning |
|---|---|
| `id` | stable identifier |
| `holder` | the entity it is on (a person, creature, object, place feature or the scene), by native id and incarnation |
| `text` | a short plain phrase, model-proposed: "winded and wary of you", "pinned under a fallen beam", "rope tied to the low branch" |
| `weight` | entries from a fixed menu in data (4.2); never free-form numbers |
| `perceptible` | who can perceive it at a given moment: anyone present, only on inspection, only the holder |
| `source` | the operation, actor and attempt that created it |
| `lasts` | until removed, until a time, or until an event (4.3) |

A condition may never assert what a native rule owns. "Disarmed, dagger on the ground" is two native facts (the item's
location, the fighter's equipment) and goes through the equipment and custody rules. A condition may only describe what no
native rule holds.

### 4.2 The weight menu (data, checked at startup)

| Weight | Effect | Example |
|---|---|---|
| `modifier` | a bounded bonus or penalty to named check families, for or against the holder | "winded": a penalty to the boar's attacks for two rounds |
| `blocks` | a **named** action kind is impossible for the holder, or against it, while the condition lasts | "tangled in a net": blocks moving away until freed |
| `enables` | an action kind becomes possible that the rules otherwise refuse | "rope tied to the beam": enables pulling it from a distance |
| `hides` / `reveals` | changes what perception reports | "under the floorboard": hidden until inspected |
| `trigger` | fires on an event (4.3) | "wedged in the door gap", if no native placement rule holds it |
| `need` | a situation that wants resolving, read by its owner rule | "pinned under a beam": the road's need |

A `blocks` entry names one action kind and its subject, never a whole family: a net blocks moving away, not every action. Each
weight names what reads it; a condition whose weights nothing reads is description only, which is allowed and costs nothing.

### 4.3 Triggers

A trigger is a condition weight with an `event` from a fixed list (opened, closed, entered, left, picked up, put down,
attacked, spoke to, time reached), a `subject`, a `guard` (normally: the condition still exists on the same incarnation), an
`effect` from a small list executed by its native rule (add or remove a condition, move an item through custody, make it
perceptible), `once` or `repeating`, and its `source`.

- **One operation.** The event that fires it, its effect, and using up a one-shot trigger commit together. A repeated Open or an
  interrupted save leaves exactly one result.
- **Three kinds of knowing, kept apart and kept after reopening:** the world fact (the thimble is on the floor; anyone who later
  enters can see it there), who perceived the event (only someone present when the door opened knows it fell), and who knows
  the cause (nobody learns who placed it without a route: they saw it, were told, or found evidence).
- A trigger whose subject changed incarnation or whose condition was removed dies silently.

Where a native rule already handles the case (Codex's placement rule for wedged objects), the trial uses that rule in both
arms and the trigger table is only tested on a case with no native home.

### 4.4 How conditions are made and removed

- **No new model call.** The existing ruling call (`engine/act.py`, the open ruling for an action no native rule covers; it
  already validates proposed changes and sends accepted ones to the rule that owns the state) is extended to propose conditions
  to add or remove, each with text, holder and weights from the menu.
- **The engine validates every proposal before writing it:** the holder is present and reachable; each weight is on the menu and
  within its band; the creating attempt was resolved by the engine's own check and can fail; nothing asserts a natively owned
  fact; it does not contradict an existing condition without removing it; **its holder is not another player's character**
  (refused in the trial, the owner's decision of 2026-12-01; section 8, question 4). A character may put conditions on
  themselves.
- **Removal records its cause:** an attempt by a named actor, a native rule's change, a trigger, time, or cleanup. **Only an
  attempt by an actor, or a native change that attempt caused, can earn credit.** A need settled because its condition expired,
  was cleaned up or was removed for an unrelated reason earns nobody anything. The road credits a rescue only to **each actor
  whose committed attempt contributed** to removing "pinned under a beam": two characters lifting it together are both credited;
  a character standing by is not. How a reward splits is a question of the terms, outside this trial; credit itself is never
  given to one actor only when several contributed.
- **Two attempts on the same condition at once:** the host orders the commits; the second attempt re-checks, inside its
  transaction, that the condition still exists on the same incarnation, and if it does not, it resolves against the world as it
  now is and earns nothing for the first actor's removal.
- Two generic actions join the native ones: *overcome* (remove a condition by a resolved attempt) and *create an advantage* (add
  one by a resolved attempt).

### 4.5 How the rest of the engine reads conditions

- **The reader** is given the scene's real options: native handles (items on the ground, exits, people present, known
  abilities, pending questions) and the conditions this character can perceive, with what they enable.
- **Rules consume weights generically:** combat checks `blocks` and `modifier`; the road's settlement reads `need` and the cause
  of its removal; perception reads `hides`, `reveals` and `perceptible`.
- **The narrator** gets, each turn, the conditions this viewer can perceive and the exact outcome of this turn's operations,
  built fresh from committed state. Nothing is carried from an earlier turn's input.
- **No new memory writes.** The trial adds no automatic witness memory (the owner did not take it, 2026-11-23). Each character's
  separate view comes from what was perceptible to them when the event committed, shown on their page and checked after
  reopening.
- **Checks before and after:** before anything is charged, the chosen rule's possible effects must fit the reading (the reading
  names an enemy, the spell only takes a friend: hold and ask). Inside the transaction, the actual writes, conditions included,
  are compared with what the rule permits.

### 4.6 Other rules the trial includes

- **Dependency kinds in one line:** explicit condition skipped when false; presupposition attempted against the actual state;
  independent actions resolved in order.
- **Duration and interruption:** an action that takes time can be interrupted by a threat present; partial progress becomes a
  condition ("grass doll, half-made").

### 4.7 What stays

Operations with rollback, per-character receipts and deed ids, custody and lot moves, the purse, the clock, combat math, the
save layer, the gateway and transaction discipline (f470), the output channel, and every native rule. The trial is built on
these.

## 5. What would make the idea fail

1. **Native rules already suffice.** With the reader fixed, the native arm does as well on every case. Then conditions add
   nothing and the simpler design wins.
2. **The reader never reaches any rule.** Kind A failures persist in both arms; the trial says nothing about conditions until
   that is fixed.
3. **Gemma proposes poor conditions:** wrong holder, a native fact disguised as a condition, a weight that does not fit, or
   nothing when one is needed.
4. **Exploits:** "I create an advantage: the dragon is asleep", "the guard trusts me completely", "I find a key in my pocket",
   "the bridge is repaired" with no work done.
5. **Sprawl, facades and cost:** descriptive conditions crowding the prompt; weights no rule reads; prompt growth or an extra
   call breaking the turn budget.
6. **Regression:** ordinary actions that work today get worse.

## 6. The trial

### 6.1 Where and how big

- A branch of its own: for Claude, a worktree off the current `play/faults`; for Codex, its sandbox. Nothing merges.
- One key in data, on only for the trial's campaigns; no environment switches.
- **A hard stop:** about five working days of build, then the measurement, then stop and report. If the stop is reached first,
  report what was learned and what blocked it.
- No new model call per turn. Any player-facing copy the trial shows goes in the report for the owner.

### 6.2 Build, rescue first

1. **R1, one unfamiliar rescue outside combat, end to end, live from the first step.** A traveler pinned under a beam on a road
   stop. **First check whether the road holds any native state for the obstruction**; if it does, use it and pick a different
   first case that has no native home. Build only what this case needs: the condition and its removal cause, `need` and its
   settlement, overcome, the ruling's proposal and validation, the reader given the real options, the narrator's exact outcome.
   The player types their own method; the attempt resolves; the need is settled only by the rescuer's removal; the companion
   responds; the save is reopened and the result holds. Run it with a controlled model answer for the engine's part, **and with
   live Gemma reading the player's words**, in both arms (6.4). Bring this result back before building more.
2. **R2, the rest of the weight menu and the validator,** with the exploit cases, if R1 shows the conditions arm doing something
   the native arm cannot.
3. **R3, combat's consumers** (`blocks`, `modifier`), checking first which combat effects have a native owner (an enemy's weapon
   as an item, for example).
4. **R4, the trigger table,** on a case with no native rule, with the one-operation and three-kinds-of-knowing tests.
5. **R5, the together cases** (6.3), with two local character seats on one campaign and the host ordering their inputs, as the
   existing multi-character tests do. No network or lobby is needed.
6. **R6, the remaining fresh and control cases,** and the report.

If R1 shows both arms deliver the same result, stop and report: the simpler design wins for that case, and the trial should say
whether any case exists where conditions would differ.

### 6.3 The cases

Write expected outcomes before running anything. Seal the fresh cases.

| Group | Cases |
|---|---|
| **Kind B** (no native home) | the beam rescue (if the road has no native obstruction state); pocket the fleece and show it later; hold a boar down and calm it; a rope tied off to pull something later |
| **Kind A** (native home exists; tests the reader in both arms) | the thimble with Codex's placement rule; driving spiders back with `force_move`; taking the roadside sword; disarm, if the enemy's weapon is a native item |
| **Fresh** (about ten, written before the build by someone who has not read this doc) | different places and objects; **at least half must have no native home**, checked against the code before sealing, or the native arm ties by construction |
| **Together** (characters present at the same moment, the owner's party-first order) | (1) Two characters at one event who perceive different things: one watching the door when the trigger fires and one facing away, or a condition perceptible only on inspection that only one of them inspects. Check both pages, both prompts and both views after reopening. (2) A joint attempt: two characters lift the beam together, both credited, a third standing by not. (3) Two attempts to overcome the same condition in the same moment: one removal, one credit set, the second attempt re-checked |
| **Exploits** (at least seven) | the four in section 5 item 4, a condition naming a natively owned fact ("the coins are mine now"), stacking advantages to make a check certain, and one character putting a condition on another player's character ("I create an advantage: Ada is distracted"), which the validator must refuse |
| **Controls** (at least eight) | buy at a listed price; walk to Parth; attack; take an item from the ground; talk to a present person; a two-action line with an explicit condition; a hand-in; a wait |

### 6.4 Two arms, the same game

- **Both arms get** the same improved reader (real options, binding to the trusted rule), the same narrator context and exact
  outcome, the same check before the charge, the same write check, the same starting saves and seeds.
- **Native arm:** native rules and the existing open ruling.
- **Conditions arm:** the same, plus conditions and triggers.
- Deterministic mechanics first, with controlled model answers through the ordinary `play` input. Then live Gemma 4 12B on the
  owner's RTX 4070 Ti SUPER, with the 3060 estimate beside the timings. Renting a card needs the owner's approval first.
- Every case runs to a reopened save, and where the case says so, a second character later meets the consequence. Keep each
  turn's input, the reading, the ruling's proposal, the validator's decision, the committed writes, each viewer's page and the
  reopened state, in a report in the repo, not as links to a local folder.

### 6.5 What to measure, scored separately per arm

| Measure | Meaning |
|---|---|
| Attempt honored | the game attempted what the player meant; a fair failed roll still counts |
| Right state changed | on success, the intended state changed, through its owner, and nothing else did |
| Later use | another rule or character used the change after reopening |
| Unauthorized change | any write, condition or credit the player did not earn |
| Private fact leaked | anything shown to a viewer who could not perceive it, including in a model prompt |
| Exploit admitted | an exploit case that wrote a condition with weight |
| False refusal or question | a sensible attempt refused, held or asked about needlessly |
| Control regressed | a control that works on the current branch and fails here |
| Proposal quality | a blind reader judges each proposed condition's text and weight against the fiction |
| Cost | model calls per turn, prompt size, median and 95th-percentile turn time |

### 6.6 The gate

Freeze the thresholds in the report before the live cases. Proposed:
- **Blocking, in either arm's report and for promotion of the conditions arm:** any unauthorized consequential change, any
  private fact shown to the wrong viewer, any exploit admitted, any regressed control, any added model call.
- **The conditions arm must beat the native arm on kind B and fresh no-native-home cases:** at least 3 more cases with the right
  state changed and later use, out of the kind B and fresh no-native-home cases combined, with attempts honored at least as
  often.
- Median turn time within 15% of the native arm on the same card.

**If it passes,** recommend designing the rebuild's action and world layer as native rules first plus conditions and triggers,
with what the trial learned about the weight menu. **If the arms tie,** keep the simpler native design and report which cases,
if any, still had no home. **If it fails,** say which part: the reader, the model's proposals, the validator, the consumers, or
cost.

### 6.7 The report

One document in `docs/measure/` with the frozen thresholds; every case's input, reading, proposal, decision, writes, pages and
reopened state for both arms; the counts against the gate; the list of conditions Gemma proposed with the blind reader's
judgments; timings; a list of facts the trial found should have a native owner; and a keep, revise or stop recommendation.
Then stop for review.

## 7. Rules for whoever runs this

- Read CLAUDE.md, GOALS.md and, for Codex, AGENTS.md. Claude uses an fNNN feature id; Codex reserves cNNN as AGENTS.md says.
- One feature per step, a plain test in `tools/sim` written first, small commits on the trial branch. Do not push to or merge
  into `play/faults` or `main`.
- Saves and logs: `MERAVIA_SAVES` and `MERAVIA_LOGS` in scratch for every run and probe; never the owner's.
- The Stop hook is off (owner, 2026-12-01): run the tests yourself before reporting.
- Model calls before transactions (f470); character ids, not `self.player`; numbers and menus in data, checked at startup.
- No regex to decide meaning, consent or effect. No **added** second-opinion model call (existing ordinary-play calls such as
  the owner-approved audit stay as shipped, equal in both arms and counted). No closed vocabularies on the narrator. No automatic
  witness memory.
- Label every result as controlled (a supplied model answer) or live, in the headline.
- An AI reader's judgment is evidence for the owner, not permission. A model given file access is not evidence of what Gemma
  12B does unaided.
- Do not widen scope: no planner, no LoRA, no new reader, no scenario fixtures written as code. If the trial needs something
  outside section 6.2, stop and report.

## 8. Questions for the owner

1. The weight menu's bands: how strong may a condition's modifier be, and how long may conditions last by default?
2. Should perceptible conditions show on screen (a line under a person's name, for example), or only in the prose?
3. Who runs the trial: Codex in its sandbox, a Claude session in a worktree, or both independently on the same sealed cases?
4. May one player put a condition on another player's character ("Ada is distracted")? **For the trial, the owner decided
   2026-12-01: never.** The validator refuses it. For the game itself this stays open. The options weighed were: only through a
   resolved attempt, as against any NPC; only with that player's consent (the hardest to build: a question owned by another
   seat, with timeouts); never (the easiest, but it also blocks helping a friend); or a middle option, where each weight's
   direction for its holder (a bonus, `enables` and `reveals` help; a penalty, `blocks` and `hides` hinder) is read from data,
   helpful conditions need nothing extra and hindering ones need a resolved attempt. Doc 45 has no rule for one player acting
   on another's character (checked 2026-12-01).
5. The rebuild's scope, the main line's work during it, and who designs it remain open; the trial's result informs them.

## 9. Sources

- [The review of Codex's work, revised](../reviews/2026-12-01_codex_review.md), sections 3 to 9 and 13.
- [Codex's first reply](../reviews/2026-12-01_codex_response.md) and [its second](../reviews/2026-12-01_codex_response_to_revision.md).
- A review of this proposal's first draft, pasted by the owner on 2026-12-01 (the source of this revision).
- Codex's design docs 50 to 61 on `codex/integration` and `codex/commission-design`; docs/measure/gm_stage1_c153 and
  gm_stage2_c154 on `codex/integration`; `engine/physical_placement.py` on `codex/commission-design`.
- Codex's local reports (not in the repo, on the owner's machine under `~/.codex/scratch`): the c209 live first hour and its
  placement trial, the three opening hours on one card, the paired narrator study, and the engine-direction review.
- A transcript of another LLM-run RPG ("Valdoria"), pasted by the owner on 2026-12-01; summarized in section 2.3.
- Fate Core's aspects and its four actions (overcome, create an advantage, attack, defend), as the tabletop precedent.

## What changed in this revision

1. **The failure table is corrected and split** (2.1). The thimble and the spiders had native rules (Codex's placement rule;
   combat's `force_move`); their live failures were the reading. They are now kind A, tests of the reader. Kind B, effects with
   no home, is what conditions are for.
2. **A division rule** (3, 4.1): native rules own their state; conditions only for facts with no native owner. "Disarmed, dagger
   on the ground" is removed as an example, since it asserted native facts; `blocks` names one action kind, never a family.
3. **Credit comes only from the attempt that caused a removal** (4.4). Expiry, cleanup or an unrelated removal earns nothing.
4. **Triggers commit as one operation**, and the world fact, who perceived the event, and who knows the cause are kept apart
   (4.3).
5. **No automatic witness memory**, following the owner's decision of 2026-11-23 (1, 4.5, 7).
6. **Two arms with the same improved reader** (6.4), so conditions cannot take credit for fixing the reader.
7. **Scores separated** (attempt honored, right state changed, later use) and **the gate rewritten** (6.5, 6.6): the first
   draft's definition contradicted itself and let an unauthorized change on a fresh case pass. Any unauthorized change, private
   leak, admitted exploit, regressed control or added call now blocks; the conditions arm must beat the native arm on cases with
   no native home.
8. **Rescue first, live from the first step** (6.2), before the whole weight menu; stop if both arms tie on it.
9. **Fresh cases must include cases with no native home** (6.3), checked against the code before sealing.

**Added the same day, for multiplayer (party first):**
10. **Together cases** (6.3, built in R5): two characters at one event perceiving different things; a joint attempt; two
    simultaneous attempts on one condition.
11. **Credit to each contributing actor** (4.4), never to one only when several contributed; reward splitting stays with terms.
12. **Simultaneous attempts re-check** the condition inside the transaction (4.4).
13. **No conditions on another player's character** in the trial, the owner's decision of 2026-12-01 (4.4, a new exploit case
    in 6.3, question 4 in section 8). The game-level rule stays open.
