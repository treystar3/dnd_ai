# Engine faults the correct-input test found: notes for the session that plans and fixes them

**Status: notes, not a plan and not approved.** Written 2026-12-06 on claude/trial-62 from Codex's correct-input test
(c248, final run R03). The owner said "Yes, write them" on 2026-12-06 to writing these faults up for a session to
plan. Nothing here is built. The planning session writes a plan, the owner approves it, then the build follows
CLAUDE.md.

Marks: `[read]` read in the file named beside it, `[measured]` counted in saved results, `[run]` I ran it, `[mine]` my
judgment, `[owner]` the owner's words or ruling, `[open]` a question for the owner.

## What the test did and found

Codex fed correct readings (the owner-checked gold labels for 216 AI-written lines, three seeds each) to the trial
branch's engine at b69da3c with the stub in place of the model, and two fresh AI judges voted on each replay.

- **135 of 648 replays still harmed the player** (20.8%, on 45 of 216 lines); the game's reader harmed 168 (25.9%)
  on the same lines `[measured: c248 results.md; recounted from reads.jsonl.gz, run]`.
- **Where:** in town and on the road, correct readings harmed more than the game's reader (51 vs 42, 36 vs 27); in the
  market and the woods, less (12 vs 42, 36 vs 57) `[measured: c248 checks.md]`.
- **First wrong step, agreed by both judges:** handler 45, repair 15, lookup 12, the action format 21; 42 unknown, of
  which 21 had both judges naming an engine stage `[measured]`.
- **Limits:** a stub replay. Moves to new places stop at road generation or population; many outcomes are
  conditional on an audit. Judges are AI. Lines are AI-written. No live narration `[read: results.md]`.

All evidence is untracked in C:/Users/tstil/Projects/dnd_ai-cit/docs/measure/input_c248/ (Codex's worktree; read
only): results.md, case-notes.md (code locations), case-traces.md (every case, by id such as R01-k050), harms.md,
losses.md. Line numbers below are the trial branch at b69da3c unless named `[read: case-notes.md, spot-checked]`.

## The faults, most important first `[mine: order]`

### 1. A road or track named as the destination becomes a walk inside town

**The player sees:** "go NE", "n up the quarry rd", "Follow that track NW out into the woods", "salt rd to sea pls":
five minutes pass, the character never leaves Parth, the narrator is told of a short local walk. "go se" from the
Greywood became a 183-minute search. The game's own reader failed the same lines the same way `[read: traces R01-k050,
R01-k134, R01-k155, R03-k036, R03-k042; run 2's votes]`.

**Why** `[read]`:

```text
on_move(intent)                        scenes/world.py:5206 (working line: :3795, same code)
    dest = intent.destination          # e.g. "old_quarry_road", "kings_pass", "a track northwest"
    dest is not a place id             # roads are not places; only towns and spots are
    part_of_here(dest)                 scenes/explore_actions.py:22: true if ANY word of 4+ letters in dest appears in
                                       # what the place shows or the last passage; likely "road" in Parth's
                                       # "Roads leave in every direction" [mine]
    within_place(dest)                 a 5-minute local walk, narrated as one
```

The game already has the right path: `exit_request` and `leave_by` (scenes/exit_actions.py:46-63) leave by a way out
when the line's own words match it, and the pane's road button does the same (`goroad_click`, same file). A reading whose
destination is a way out never reaches them.

**Fix, in words** `[proposed]`: in `on_move`, before any local-spot check, a destination that names a way out of here
(a road's id or name, or a listed track by its direction or label) leaves by that way through `leave_by`, exactly as
the button does. Every way out, not these four lines.

**Check first:** five minutes in the real game typing "go NE" and "n up the quarry rd" in Parth, to confirm it is not
the replay alone. That needs the owner's game window.

### 2. Search and forage ignore what the player is looking for

**The player sees:** "look for water" with the forked stick: 20 minutes, then black-bear tracks saved as the thing
sought, and "You can still follow the tracks." Another water search opened a fight. Searches for a jack, smoke,
injured people or a priest got a generic "no game here" cue. Foraging for firewood, dry wood, mushrooms or moss
gathered other plants `[read: R03-k019, k165, k026, k045, k118, k129, k070, k151, k156, k171]`.

**Why** `[read]`: `on_search` (scenes/world.py:6510-6559, 6579-6610) handles a few named subjects, then either cues a
generic safe-area search or hunts animals from the local roster, storing the player's words on the trail it finds.
Forage (`plant_sought`, scenes/inventory_actions.py:1126-1185) matches a growing plant by name, else gathers from
the biome's plant list.

**Fix, in words** `[proposed]`: the thing sought stays the thing sought. If the engine has no rule for it (water, dry
wood, a person), the outcome says so in the world's voice or goes to a ruling about that thing; it never swaps in a
quarry or a herb. Pillar 2: "A line the game fails to act on is a bug."

### 3. Repairs that override a correct reading

**The player sees:** "Sell Meroina everything in my pack except the bandage": the bandage, and only the bandage, sold.
"Ken, take the heavy end and I'll pull the merchant out": the order went to the trapped merchant. "go see the hunter
about a bow": treated as a bow (a gesture). A listen at the well, and comparing two rations, vanished
`[read: R01-k025, R03-k008, R01-k041, k051, k094]`.

**Why** `[read]`: repairs in scenes/listening.py rewrite the reader's plan from the line's words:
`grounded_item` (:35-45) replaces an item not named literally with the first pack label in the line (the excluded
one); `to_the_named` (:58-84) re-addresses talk, and "Ken" fails its full-first-name check (:80); `gesture_only`
(:51-57) matches "bow"; scenes/plan_repairs.py:447-453 drops a later look as a restatement; engine/intent_audit.py
:192-203 merges the repeats a repair makes.

**What is measured** `[measured]`: with correct readings, the repair table added 15 joint harms (5 lines) and removed
none (120 without it, 135 with it).

**Not yet known** `[open]`: whether these repairs help when the reading is wrong. They were built for misreadings.
**Measure before changing anything:** replay run 2's game-reader readings with and without the repair table (Codex's
tools in dnd_ai-cit can). Then fix each repair that harms more than it helps, or drop it.

### 4. The exit shortcut swallows a line with several acts

**The player sees:** "Buy a torch and light it, then head down the salt road": the purchase and lighting never
happen; the shortcut leaves at once. "Take both things lying there and leave for the southeast": the pick-ups are
skipped `[read: R01-k016, k064]`.

**Why** `[read]`: `exit_request` (scenes/exit_actions.py:46-63) reads the whole line for a way out before the plan
runs. The owner ruled on 2026-12-01 that steps are done one at a time, in order `[owner]`.

**Fix, in words** `[proposed]`: the shortcut takes a line only when leaving is its only act; otherwise the leaving runs
as the line's last step, in order (and with fault 1 fixed, a move to a way out leaves correctly).

### 5. Putting gear away has no kind

**The player sees:** "Put my sword in my pack before I walk into the watch tower": the stow is lost; 3 of 4 stows in
the test `[read: R01-k049, k119, k133]`.

**Why** `[read]`: ActionIntent has no such kind (llm/contracts.py:470-490, 683-690). The pane's `#unequip`
(scenes/gear_actions.py:130) exists. **The owner approved a put_away kind on 2026-12-06** `[owner: key check]`; the
label specification defines it.

**Fix, in words** `[proposed]`: a put_away kind reaching the `#unequip` path, several items at once in one step.

### 6. What the narrator is told is false

**The player sees** (risk, not yet seen live): after drinking a draught at full health, the narrator is told health
was restored; after a torch is bought and used up, the narrator is told it was packed `[read: R01-k012, k097, k016]`.

**Why** `[read]`: the use handler describes effects it did not apply (scenes/inventory_actions.py:110-132, 333); the
purchase facts and the use event disagree (scenes/world_prompts.py:226-227). Pillar 1: prose and state agree.

**Fix, in words** `[proposed]`: facts handed to the narrator come from what changed, never from what the item could do.

### 7. Smaller ones

| Fault | Where `[read]` | Case |
|---|---|---|
| "Wait for X" loses the event and asks "How long?" without passing time | scenes/world.py:6752, 6927-6931; no condition field in ActionIntent | R01-k113 |
| An offer of work is refused without the person ever hearing it ("You stop short of the work.") | scenes/work_actions.py:20-43, 256-281 | R03-k041 |
| Dropping a coin from the purse, or the sword in hand, is refused as "not carried" | scenes/inventory_actions.py:451-484; engine/inventory.py:268 | R01-k040, k148 |
| The scene's words show watchmen the roster lacks, so speaking to them is refused | engine/intent_audit.py:127-134; scene text vs roster | R01-k108, k112, k120 |
| All three swaps became talk | no swap handler | covered by doc 76, the deal card |

## Not in these notes

- **The action format** loses a structured detail on 193 of 263 steps (the `at` role has no slot at all); harmed and
  unharmed rates were equal, but outcomes were four times as often unknown with a loss `[measured: results.md]`. That
  is doc 72's and the label specification's ground, not a quick fix.
- **Two of the owner's sheet picks were mine and contradict the label spec** (the blanket request is talk by 5.1, the
  bow shortfall is talk by 5.2), and the judges challenged the spec's own "go there and see what's for sale" rule
  (5.3). These are label questions for the owner, not engine faults `[mine]`.

## Rules for the session `[mine, from CLAUDE.md and the owner's standing rules]`

- `[open]` **Which line.** The owner put the Sell fixes on the trial branch and did not say whether other engine fixes
  go there too. These faults were measured on the trial branch; fault 1's code is the same on play/faults. Ask first.
- One feature per fault, one clause each, in the order above unless the owner reorders. Each with a test in tools/sim
  written first, tested on a case other than the one that found it (CLAUDE.md, "Don't patch one scenario").
- Plan first and wait for approval. Most touch the turn, the one reader or the operations: complex-builder builds,
  goals-reviewer reviews before any commit. Fault 3 starts with the measurement, not a change.
- New code takes the acting character's id (`self.acting`): doc 45.
- Work in a fresh worktree; never touch the main folder's uncommitted changes. Commit only on the owner's yes; never
  push or merge.
- After each fix, Codex's replay in dnd_ai-cit can re-run the affected lines to show the harm gone; ask the owner.
