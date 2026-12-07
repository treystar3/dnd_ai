# Check of docs/design/64_rebuild_handoff.md against its sources

Checked 2026-12-02, read only. Document: `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai/docs/design/64_rebuild_handoff.md`
(line numbers below are its own). "Trial folder" = `docs/measure/62_trial/` in that repo. "Main" = `C:/Users/tstil/Projects/dnd_ai`.
I read the first 683 lines of the document (sections 0 to 11 and the start of the prior-art list). I did not read sections 12 to 14.
Counts in the code were made by a script I wrote in the scratch folder (`count_e.py`, `count_e2.py`, `count_e4.py`), run once each.
Nothing was run that touches the game, saves or logs.

## Part 1. Contradicted claims

1. **The count of refused runs in the first live run (R1).** Document lines 482 and 522: "5 of 8 refused for a copy missing 'I'".
   - Source: `c1-live.md:26-27` says the copy lacked the "I" in 5 of 8 runs and that "All 5 were refused". But `c210-fixes.md:26-28`
     corrects this from `runs.json`: "Four were refused for the copy; they came from the second reading that the audit forced, not
     from the first." `r1b-live.md:47` agrees: "4 attempts refused for the reader's copy".
   - Corrected wording: "the reader's copy lacked the leading 'I' in 5 of 8 runs; 4 attempts were refused for it, each after a
     second reading the audit forced because the scene said 'the merchant' and the need said 'the traveler'." After fix 1, 0 of 8
     wordings were refused (`r1b-live.md:47`). The first point also appears in section 7 (line 522) as a fact about the model.
2. **"Four fixes" (line 481).** The row lists: the holder named; the need written as the holder's doing; binding on a run of the
   player's words; the same narrator brief in both arms. That is fix 2 split into 2a and 2b, plus fix 1 and fix 4. It leaves out fix 3.
   - Source: `c210-fixes.md:10-17` and `r1b-live.md:43-51` list fix 1 binding, fix 2 holder (2a and 2b), fix 3 "a ruling on a step
     aimed at the holder is told the need is here; relief is its own answer", fix 4 the brief. `gate.md:3` says "the four fixes".
   - Corrected wording: add "the ruling is offered the need (fix 3)" and count 2a/2b as one fix.
3. **Item 7 of section 1 (line 58-59): "The step that judges whether an attempt relieves it was the weak point at every run."**
   - Source: `c1-live.md:11-13`: in R1 "The design question ... was not reached, because the shared front end failed first". Document
     line 500 says the same for R1. C1 (controlled) had supplied answers (`c1.md:79`, "Gemma's recognition, judgment ... unmeasured").
   - Corrected wording: "at every live run after the first (R1b, R1c, R1d, L0). In R1 the binding failed first."
4. **Section 6.2, row 12 evidence cell (line 364): "a second reader withheld 3 of 3 legitimate jobs".**
   - The review's section 9 item 12 (`2026-12-01_codex_review.md:398-401`) has no such count. The nearest "3 of 3" is in
     `C:/Users/tstil/.codex/scratch/meravia-engine-direction-20261130/engine-direction.md:15`: "a second check withheld all three"
     feasible "repair operations" at a crossing, not jobs. (I opened that file for Part 5 only.)
   - Corrected wording: "a second check withheld 3 of 3 feasible repair operations at a crossing (engine-direction.md)", or drop it
     and use the review's "lost all 5 trips and all 6 sales".
5. **Section 4.1 (line 191): "the one scene class is built from about 40 mixins".** `scenes/world.py` `class WorldScene` has 34 base
   classes (parsed with `ast`). Corrected wording: "about 34 mixins".

## Part 2. Not supported by the sources I was given

(What I could not confirm. Not necessarily wrong.)

- Line 298-299: the bench wedged across a passage, "a move that cost 3 hours 8 minutes", "live review, 2026-11-23". Not in any file I
  was given for Part 5. Also line 523 (section 7) "a move costing 3 hours beside a barricade". Not opened.
- Line 551 (section 7): page-checking helper "thinking on did no better (2 of 8) and cost 4.46 s more at the median". The review
  (`2026-12-01_codex_review.md:417`) says "4 of 8 verdicts matched ... thinking added 4.5 s and nothing else". The "2 of 8" is not in it.
- Line 546 (section 7): "truthful pages 4 of 12, complete turns 1 of 12 (doc 50)". Doc 50 is outside my list. A grep of doc 50
  found only a 4/4, 3/4, 1/4 row (line 23) and a table (line 97 onward). I did not confirm 4 of 12 or 1 of 12.
- Line 526 (section 7): "wait sixteen hours ... 960 minutes ... 114 (doc 57)". Not opened.
- Line 361 (row 9 evidence): "Exact readings rose from 0 to 27 of 40". The review says "tuned Gemma 27 exact readings and 3 complete outcomes against 2"
  on "the later 40-case bank" (`:386-387`). `engine-direction.md:16` says 22 and 27. "from 0" is in neither.
- Line 356 (row 4): "private to its holder". Not in the review's item 4 (`:355-359`). It is in `engine-direction.md:15`.
- Line 363 (row 11): "Deed first protected goods and withheld valid actions". Not in review item 11 (`:395-396`). It is in `engine-direction.md:14`.
- Line 367 (row 15): "0 of 10 free drafts reached the player". The review says "the trade pilot replaced 10 of 10 free drafts"
  (`:414`). "Did not reach the player" is an inference.
- Line 597 (section 9): date "Early November" for the adjudication row. The GOALS.md row (`GOALS.md:233`) has no date.
- Line 605 (section 9): 2026-11-30 sandbox row. Not in GOALS.md. The date is in the review (`:474`), the words "Merged only after
  Claude's review and the owner's approval" are doc 62's (main, `:26`), not the review's wording.
- Line 3-5 header quotation (the owner's request for the write up): chat only. Not in these files.
- Section 7 "Median turn 6.6 s, p95 14.9 s" and section 3.3 "266 calls", "1,891 tokens a second": found in
  `data/measured/card_profile.yaml:11,13,17,18,19` (supported; not a listed source). "103" tokens a second and "42 turns" not checked.

## Part 3. Quotations (sections 1, 2, 3, 9)

Key: W = word for word, D = different wording, N = not found in the files named.

| Quoted words (document line) | Result | Where / real wording |
|---|---|---|
| "very likely as of now. The engine has shown faults ... better engine may be needed." (40-41) | W | main `docs/design/62_conditions_and_triggers_trial.md:27-28`. Doc 62 dates the group "2026-11-30 and 2026-12-01" (`:25`), not this line alone |
| "it shouldn't be that anything is possible but that the game responds and feels alive" (42, 610) | W | `docs/design/63_lines_of_several_actions.md:17` |
| "okay, let's document this as what the new engine should be able to handle" (80) | W | `63:18` |
| "lines with multiple steps should be done one at a time. If i say 'I run to the log then lift it' ... can't lift it." (609) | W | `63:13-14`; also `relief-check-plan.md:396` |
| "For now we shouldn't worry about past saves as a whole engine rebuild is being discussed" (75, 607) | W (opening words) | main review `:479`; the sentence goes on "to better the project. We are still in early development ..." |
| "we can only plan for people authentically playing the game." (81) / "A player gaming the system is fine we can only plan for ..." (608) | W | `gate.md:72`; `relief-check-plan.md:341` |
| "The player never sees the game mechanics as a pass fail it is just told to them through the world." (173, 611) | W | `relief-check-plan.md:70` (decision D5). Not in GOALS.md |
| "the timing line ... can be loosened if it means making the game more fun overall" (612) | W | `gate.md:87` |
| "the 3060 estimates shouldn't dictate gameplay for now until we can prove the game is fun." (136, 602) | W | `GOALS.md:160`, 2026-11-23 |
| "we are in pre alpha so major reconstructions of the game should be done now rather than later if it helps serve the game overall" (95, 591) | W | `GOALS.md:235` (row has no date; the document gives none either) |
| "A committed action is never undone because its narration failed" (149, 592) | W | `GOALS.md:230`, 2026-11-02. The words are GOALS.md's wording of the decision |
| "The budget is not raised" (593) and the 60 seconds | W | `GOALS.md:229` ("2026-11-02 ... second card and the wording confirmed 2026-11-06"; "decision of 5 Nov") |
| "a hosted model stays out" (594) | W | `GOALS.md:220`, 2026-11-05 |
| "The engine should prevent impossible outcomes without preventing unexpected ones." (595, 154) | W | `GOALS.md:207, 213`, 2026-11-08 (the 207 row opens with an ellipsis before it) |
| "The model interprets consequential actions and proposes causally linked changes. The engine validates ... before committing them." (596) | W (with ellipsis) | `GOALS.md:213` |
| "the player's request should create an opportunity for adjudication, not an automatic entitlement" (597, 153) | W | `GOALS.md:233`; the row goes on "to whatever they ask for". Row is undated (see Part 2) |
| "a no included, so asking again never re-rolls it" (154) | W | `GOALS.md:233` |
| "let's make sure in the future we aren't patching specific scenarios but instead building infrastructure that is all encompassing" (598) | W | `GOALS.md:184`, 2026-11-13 |
| "no earlier decision be taken as law where it stands in the way" (599) | W, but GOALS.md's wording, not the owner's quotation marks | `GOALS.md:180` ("The same day the owner asked that no earlier decision be taken as law where it stands in the way"), 2026-11-16 |
| "The line is read once by the model, for everything the engine needs, chosen from what the engine offers, and the engine stops reading the words again." (146, 600) | W, GOALS.md's wording of the decision | `GOALS.md:162`, 2026-11-22 |
| "not by a second model call" (601) | W, GOALS.md's wording | `GOALS.md:164`, 2026-11-22 |
| "Friends playing together as a party should be the first priority with them being able to split up being the focus after." (603) | W | `GOALS.md:157`, 2026-11-24 |
| "her dialogue should be from the engine not the script when possible" (604) | W | `GOALS.md:151`, 2026-11-25 (the row has "As for her dialogue her dialogue should be ...") |
| "Never, for now. But eventually" (166) | W | `GOALS.md:195` (2026-11-12; the sentence continues "I want to implement this") |
| goal paragraph "The goal for this project is to be a sandbox rpg ..." (103-105) | W | `GOALS.md:10-12` |
| "Nothing is described that the game cannot back up." (108) | W | `GOALS.md:25` |
| "is refused in the world's own voice, never with a parser error" (110) | W | `GOALS.md:40` |
| "A line the game fails to act on is a bug." (110) | W | `GOALS.md:43` |
| "Balance is tuned after the architecture is right." (114) | W | `GOALS.md:94` |
| "Every number, rule and state change is the engine's. What the model writes is checked before the player sees it." (119) | W | `GOALS.md:116-117` |
| "more infrastructure enhancements instead of more rules to give the narrator" (122) | W | `GOALS.md:112` |
| "Every store has a cap or a window, and every cost per turn stays flat as the save ages." (126) | W | `GOALS.md:119-120` |
| "infrastructure that this game is built on should be scalable and easily modifiable." (128) | W | `GOALS.md:106` |
| "I want you to do a full write up of the current state of the rewrite ..." (3-5) | N | chat only |
| "Merged only after Claude's review and the owner's approval" (605, unquoted) | D | review `:474` says "nothing merges into the main line without Claude's review and approval"; doc 62 main `:26` has "and the owner's approval" |
| "it is just told to them through the world" (173) | W | `relief-check-plan.md:70` |

Section 3.4 line 156-157 ("Up to 15 actions ... trial copy of GOALS.md, 2026-11-27; the main copy still says three ... fifteen as the aim"):
trial `GOALS.md:150` has the 2026-11-27 row ("Let's raise the cap to 15 now."); the 2026-11-23 row at `:161` says "three for the hour, fifteen still the aim". A search of main `GOALS.md` for either phrase found one match (so only the older row, consistent with the claim). Supported.

**Dates in the section 9 table against GOALS.md rows.** All match the row, except: "Early November" (row `:233` undated); "2026-11-30" (no GOALS row; the review gives it); "2026-12-01" rows (no GOALS rows, they come from gate.md, relief-check-plan.md, doc 63 and the review, all dated 2026-12-01); "2026-11-02 to 06" for the budget (`:229`: decided 2026-11-02, the owner's decision "of 5 Nov", wording confirmed 2026-11-06, so "02 to 06" is a fair summary). Two further rows, the 2026-11-05 runtime row (`:220`) and 2026-11-22 rows (`:162, :164`), match.

## Part 4. Counts

| Part | Claims checked | Supported | Contradicted | Not supported by given sources |
|---|---|---|---|---|
| 1. Sections 6.6, 6.7 and trial/bench figures in 7 | 58 | 48 | 3 (items 1, 2, 3 of Part 1) | 7 (Part 2: 3 h 8 min twice, 2 of 8 / 4.46 s, doc 50 4 of 12 / 1 of 12, 960 / 114, plus the header-like items counted in 2) |
| 2. Quotations in sections 1, 2, 3, 9 | 33 quotations plus 22 dates/rows | 31 quotations word for word, 1 with different wording, 1 not found; dates: 20 match | 0 | 2 dates (Early November; 2026-11-30 has no GOALS row) |
| 3. Table in 6.2 | 16 names and verdicts; 13 evidence cells with content (rows 7, 8 blank; row 14 "See the review") | 16 of 16 names and verdicts; 8 of 13 cells supported by the review | 1 (row 12, "jobs") | 4 (rows 4, 9, 11, 15 as above; rows 4 and 11 are supported by engine-direction.md instead) |
| 4. Sections 4.1 to 4.5 numbers | 21 | 18 | 1 (40 mixins vs 34) | 0 (2 small differences, see below) |
| 5. Section 5.1 tables and paragraph | 17 | 16 | 0 | 1 (3 h 8 min, not in the three files) |

Counts in Part 1 and 5 are my splitting of each row into its separate figures; another reader may split differently.

Part 4 details:
- `scenes/world.py` 7,052 lines, 292 methods in `WorldScene`: supported. `engine/act.py` 1,400 lines (the document gives no figure for it).
- `engine/actions.py`: `KINDS` has 41 entries, of which `other` is the 41st, so 40 named: supported.
- `data/rules/features.yaml` `becomes` (`:108-118`): lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled, marked: the document's ten: supported.
- `data/rules/budget.yaml`: 66 tasks (38 required, 23 optional, 5 tool); `asked_outside` has 34 names; `asked_max` is 48: supported.
- `tools/sim/prepared_470_test.py:29-38` RECORDED has 17 entries: supported.
- `storage/migrations.py`: `_v1` to `_v21`, `CURRENT = MIGRATIONS[-1][0]`: 21 migrations: supported.
- `data/rules/road.yaml:10` `condition_needs: false`: supported.
- Sizes: engine 60,669 (document 60,700), scenes 42,162 (42,200), llm 11,517 (11,500), storage 3,637 (3,600), data 158 YAML, 1,816,615 bytes, 112 in `rules`: supported. Tree is at `2a2eaf4`: supported.

## Part 5. Misleading though each number is right (my reading)

1. Section 7, reader bullet, "cannot be relied on to copy the player's words exactly: 5 of 8 refused" puts the fault on the model.
   `c210-fixes.md:26-28` and `r1b-live.md:47` put it on a strict binder plus a naming mismatch; after fix 1 no wording was refused.
2. Section 7 sets the bench's "2 wrong of 96" beside the game's "4 wrong of 96, 8 of 12". The prompts differ: the bench's 12B had
   the rules prompt "less two sentences" and no plain-help sentence (`relief-l0.md:64-65, 88-89`). The document says only "another
   llama.cpp and request path". Also the 0.40 s median is "not the check's time inside a turn" (`relief-l0.md:111-112`); the
   document drops that, and again in section 11 ("139 lines took 58 seconds").
3. Section 6.6 R1b row "Conditions settled 5 of 8, native 0" reads as a score. `r1b-live.md:13-15, 141-142` say native has no way
   to settle a road need from a free method, so 5 to 0 is by construction. R1c (`r1c-live.md:18-21`) adds that the four matches are
   arithmetic, which the document half keeps.
4. Telling failures (lines 302-304, row R1): "a rescue told as done in both arms" omits that `c210-fixes.md:30-35` traced the native "It's done"
   to a stand-in line after three rejected drafts, the native "gratitude" to a real `grateful` change, and the conditions "timber lies
   motionless" to a ruling that worked beside a pending need. The claims stand, the causes differ.
5. Section 6.6 "Built in six steps, each reviewed": the plan lists S1, S2, S2b, S3, S3b, S3c, S4, S5 (two halves), S6 and a fix to S6
   (`relief-check-plan.md:14-16`), so ten commits under six step numbers.

## Small differences (rounding or wording, meaning unchanged)

- Section 4.1 "scenes/ ... 106 files": I count 105 `.py` files. "171,000 lines in about 950 scripts": 170,314 lines in 966 `.py` files under `tools/sim`.
- Section 4.1 "about 130,000 lines of game code": the four folders listed sum to 117,985; the rest of the tree (ui, npc, services, core, world,
  character, root scripts) brings it to about 131,000.
- Section 7 "Thinking ... in two places": `bench/report.md:66-73` needed three settings (`--reasoning off`, the per-request flag,
  `reasoning_format: none`); line 81 says "on the server and per request".
- Section 7 narrator "21 of 30 truthful, complete, usable pages": `engine-direction.md:16` says "truthful, complete, actionable".
- Row 6 "4 of 4 real payouts right": review says "settled 4 of 4 payouts" (`:370-371`).
- Row 10 "0 calls": review says no declaration reached the planner (`:391`).
- Kind B dagger row: "probably has a native home"; doc 62 main `:272` says "if the enemy's weapon is a native item".
- "Perform for tips ... charm spell": source names Siren's Persuasion changing the host's disposition (`gpu-hours first-hour-review.md:43`).
- Section 6.4 quotations from engine-direction (not in my list) were also found word for word at `engine-direction.md:3, 37, 41`.
- Section 6.6 "Four fixes" row header also appears in `gate.md:3` as "the four fixes", so the count four is right; the list is the problem (Part 1, item 2).
- Section 5.2's "Both arms of the c209 hour reopened byte for byte" (outside my list): the closest line is `recovery-and-coverage.md:15-16` (final Inventory and Party pages reproduced "byte for byte").

## What I did not open

`relief-check-plan.md` was read in parts (lines 1-100, 60-90, 396). `c210-fixes.md` lines 80-251, `fresh-cases-check-a/b.md`, `c0*.md`, `c1b*.md`,
docs 50, 57 and 59 (only grepped), sections 12 to 14 of the document, and the four appendices in `64_rebuild_handoff/` were not read.
