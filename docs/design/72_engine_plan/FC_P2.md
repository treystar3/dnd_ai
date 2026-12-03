# FC_P2: fact check of docs/design/72_engine_plan.md sections 3, 4, 6, 7, 8, 9

Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62, HEAD 7393b24). Read only.
Script of my own (read only): scratchpad/plan/fc_kinds.py, run as `python -I fc_kinds.py <worktree>`.

## Section 3 (the 45)

| section | claim | verdict | evidence |
|---|---|---|---|
| 3 | The 45 are the 34 of doc 71 section 2 plus the 11 "on in part" | RIGHT | Script collected every cNNN in doc 71 lines 79-148: 45 distinct numbers (c100-c112 less c113, c114, c118, c119, c121, c122, c130-c140 less none, c159, c160, c169-c172, c175, c177-c181, c201, c202, c207, c210). 34 outside the part list, 11 in it (doc 71:59) |
| 3 | Each of the 45 is in exactly one of forerunners, game content, c181, c210 | RIGHT | Script: 16 + 27 + c181 + c210 = 45 entries, 45 distinct, none missing, none extra, none doubled |
| 3 | 16 forerunners | RIGHT | c100 c201 c102 c169 c179 c138 c175 c121 c137 c139 c140 c177 c178 c180 c159 c160 = 16 |
| 3 | 27 game content | RIGHT | 7 hunting + 4 gifts + 4 gear + 8 (c101 c103 c106 c109 c171 c172 c202 c207) + 4 inert halves = 27 |
| 3 | c100, c201 are forerunners of binding | RIGHT | doc 71:108 (settles each person an act names), :125 (changes to carried things checked against player's words) |
| 3 | c102 forerunner of moves | CLOSE | doc 71 section 2.4 (:129) describes c102 as a passage check ("contradicts a failed lock or a refused handing-over is caught and rewritten"), naming `operation.transfer`. It records a transfer (T4.md:67), so it fits only through that function; doc 71 section 2 does not call it a move |
| 3 | c169, c179 forerunners of moves | RIGHT | doc 71:112 (gift kept in possessions), :141 (gear claimed inside paying transaction) |
| 3 | c138 forerunner of results | RIGHT | doc 71:137: "This is where `console.action_result` comes from" |
| 3 | c175 forerunner of results | CLOSE | doc 71:124: a saved receipt per accepted step, "Nothing in the game reads them back". That is a record of the step, not a result. Doc 72 itself files c175 under commitment 7 in section 4 row 3 and row 8 |
| 3 | c121 forerunner of one id | RIGHT | doc 71:90 (identity and tracks of its own per creature, for two gifts); doc 72 says the same in 2.4 |
| 3 | c137, c139, c140, c177, c178 forerunners of the acting character | RIGHT | doc 71:113, :136, :138, :139, :140 |
| 3 | c180 forerunner of the acting character | CLOSE | doc 71 section 2 (:142) says only "Internal changes with no visible difference". The acting-character reading is in T4.md:32 (reactions follow the acting character's own scene), not in doc 71 section 2 |
| 3 | c159, c160 forerunners of the reader | RIGHT | doc 71:120-121 |
| 3 | c181 needs a ruling; c202 and c169 also | RIGHT | doc 71:126, 4.3 (:186-188) "None is recorded as your decision" |
| 3 | The forty-fifth is c210, forerunner of commitment 5 | RIGHT | doc 71:148; doc 70 3.9 (:352-358) |

## Section 4 (against doc 64 section 6.2, lines 400-417)

| section | claim | verdict | evidence |
|---|---|---|---|
| 4 | Row 1 Build, c182 checks written vs may change | RIGHT | doc 64:402 |
| 4 | Row 2 Build next, one reader with real options | RIGHT | doc 64:403 |
| 4 | Row 3 Build, each deed owned by its character | RIGHT (verdict) | doc 64:404 |
| 4 | Row 3 plan side: "Already on (c175 to c180)" | WRONG | c176 is off: doc 71:161 (switch false, "One or other of those two keys": c176, c195, c197); T4 line for c175 also lists c176 (typed_market) as dependent. On: c175, c177, c178, c179, c180 only |
| 4 | Row 4 Build the pattern | RIGHT | doc 64:405 |
| 4 | Row 5 Build, rich context plus exact outcome | RIGHT | doc 64:406 |
| 4 | Row 6 Keep, narrowly | RIGHT | doc 64:407 |
| 4 | Row 7 Keep, judged from the change | RIGHT | doc 64:408 ("Keep, judged from the change"); the qualifier is in doc 72's approach column |
| 4 | Row 8 Keep as a record | RIGHT | doc 64:409 |
| 4 | Row 9 Research, a trained reader | CLOSE | doc 64:410 verdict is "Research branch" |
| 4 | Row 10 Shelve, backward planner | RIGHT | doc 64:411 |
| 4 | Rows 11 to 15 Drop (five approaches, as worded) | RIGHT | doc 64:412-416 (wording shortened: row 11 omits "outcome first, previews, deed first", 13 omits "as entry points", 14 "with word grammars", 15 "closed vocabularies") |
| 4 | Row 16 Offline only, page checker | RIGHT | doc 64:417 |
| 4 | Row 13 names c200, c208, c209 | RIGHT | doc 64:414 |
| 4 | Doc 64 names only c182 and the three for approach 13 | RIGHT | Rows 1 to 16 of the table contain c182 (:402) and c200, c208, c209 (:414); no other cNNN in the table |
| 4 | Quote 1: "Checks that read the committed change kept fulfillment; checks that judge from words or action kinds lost it" | RIGHT | doc 64:423-424, word for word; doc 72 stops before ", wherever they sit." |
| 4 | Quote 2: "the reader needs the engine's real options" | RIGHT | doc 64:426: "The reader needs the engine's real options." (capital R, full stop dropped) |
| 4 | "The review's own lessons" | CLOSE | doc 64:422: "The lessons doc 62 drew from this ... doc 62 is by this file's author". They are doc 62's lessons from the review, lessons 1 and 3 of 7 |
| 4 | "Sixteen approaches among them (the 50) were judged" | CLOSE | doc 64:393-395: the sixteen approaches are of Codex's whole sandbox c100-c209, not of the 50. Doc 72's own rows 3 and 8 say "already on" |
| 4 | Row 3 / row 8 "c175" already on | RIGHT | doc 71:124 (always on) |
| 4 | Row 6 "c181's preview" is off | RIGHT | doc 71:126, T4.md:33 ("confirm-first preview is off") |

## Section 6

| section | claim | verdict | evidence |
|---|---|---|---|
| 6 | Stage 0 list "largest first" matches S02 section 6 | RIGHT | S02:366-369 COUNTED: CONTRACT 2916, PURCHASE 1783, INVEST 1682, LODGING 1235, DECLARATION 1208, SUPPORT 1081, JOURNEY 1071, DEEDFIRST 829, COMPOUND 753. Doc 72 order (contract pilot, purchase authority, investigation, lodging, declarations, support, journeys, deed first, compound routing) is strictly by size. S02 also counts PLACEMENT 505, OBSERVE 518, SPOKEN 116, PACK 98, not listed (list is "the largest") |
| 6 | Eight branches in front of the prepare, about twenty before the handler | RIGHT | world.py:2202-2239 has eight groups of early returns before `prepare_<kind>` (road_option, _deed_first, local journey, _compound, declaration/placement, support/physical/material, work bargain/agreement, purchase authority); doc 70:228 "about twenty branches" |
| 6 | About 17,800 lines; 25 switches | RIGHT | doc 71:67 (17,800); doc 70:363-364 (35 vs 10 env settings, 25 more) |
| 6 | Stage 2 deletes "the finder and the four tags that nothing uses" | CLOSE | doc 70:262 "four tags are never read by name"; FC_B.md:126 says say "no code reads these four tags by name" (any non-empty object tags enable a use at engine/act.py:492) |
| 6 | Stage 4 "three odds formulas of four" | RIGHT | doc 70:343, :492 |
| 6 | Stage 6 doc 67 sections 6 and 11 | RIGHT | doc 67 headings: 6 Asking the world, 11 A party round |
| 6 | 41 kinds in engine/actions.py, all have a handler | RIGHT | `^    Action("` count 41; script: no kind without `on_<kind>` |
| 6 | Handler bodies total 1,999 lines | RIGHT | script total lines 1999 |
| 6 | talk 363, wait 180 | RIGHT | script: talk 363 (world.py:5532), wait 180 (world.py:6729) |
| 6 | 33 of the 41 under 60 lines | RIGHT | script: 33 of 41 |
| 6 | 22 finder calls | RIGHT | script total finds 22 (regex: inv.find/take, inventory.find/take, equipment.find, objects.find, .find_key, .carried_named, .ware_asked) |
| 6 | 37 notes | RIGHT | script: 37 (`console.note(`) |
| 6 | 68 refusals | RIGHT | script: 68 (self.refuse, refuse_for, failed) |
| 6 | 32 saves | RIGHT | script: 32 (`.store.save_\w*`) |
| 6 | 88 uses of self.player | RIGHT | script: 88 |
| 6 | 16 moves | NOT RECHECKED | the task did not list moves; KINDS.md says 16, its definition of a move is not given in the task |
| 6 | 109 test files call a handler directly | CLOSE | Script: files under tools/sim (recursive) containing `.on_<kind>(` for any of the 41 kinds: 110. Top level of tools/sim only: 109. The extra one is tools/sim/prebuild/masked_cavalier_c122_test.py. Doc 70:246 says "about 110 files". KINDS.md "all 41" row shows 109, matching the top-level count. Sum of per-kind counts is 148 (files counted once per kind) |
| 6 | KINDS.md figures agree with doc 72 | RIGHT | KINDS.md all-41 row: 1999 / 22 / 16 / 37 / 68 refusals / 32 saves / 88 player / 109 tests; per-kind lines for all 41 match my script (e.g. drop 23, show 14, give 96) |
| 6 | Order inside stage 3: drop, pick up, store, retrieve, show, discard, use, equip, sell, give, buy, craft, forage, commission, talk | RIGHT | All exist in engine/actions.py (kinds drop, pick_up, store, retrieve, show, discard, use, equip, sell, give, buy, craft, forage, commission, talk). Note "bodies are small": give is 96 lines, craft 38, commission 45, forage 55, buy 25 |
| 6 | Doc 70 section 0.2 is "the bar" | RIGHT | doc 70:27-35 |
| 6 | Differs from doc 70 section 7 on order of kinds | INFO | doc 70:491 says "the most played first"; doc 72 says things first. Not in doc 72 section 9 table |

## Sections 7 and 8

| section | claim | verdict | evidence |
|---|---|---|---|
| 7 | Suite on the trial branch run with the stand-in model | RIGHT | doc 71:258 (stand-in model, no card) |
| 7 | "Asked on 2026-12-03; the answer was 'not yet'" | NOT CHECKABLE | a conversation; doc 71:195, :259 shows it still open when doc 71 was written |
| 7 | Tool of section 2.1 compares old finders with resolve | RIGHT | doc 72 2.1 "The first build"; doc 70:507 |
| 7 | Rehearsal on drop, 2.5 | RIGHT | doc 72 2.5 first build; drop is 23 lines, 2 finds, 1 move, 2 saves (script: find 2, save 2) |
| 7 | Price new requests with the budget's estimate; then a card | RIGHT | doc 70:506 |
| 7 | A window on the owner's card for the reader's bench | RIGHT | doc 70:505, :535 |
| 8 | 1: the 45 features of doc 71 section 2 | RIGHT | doc 71:256, :381 equivalent |
| 8 | 2: three courses for c181; "as Codex left it, the player is asked first, and that is off" | CLOSE | doc 71:126 and T4.md:33: Codex removed the automatic effect and the confirm-first preview that was to replace it is off. As shipped nothing lands and nobody is asked. The question to the player is the off preview, not what Codex "left" running |
| 8 | 2: "Your row for f603 stands until you say" | RIGHT | GOALS.md:185 on this branch keeps what the old path made true on a success; doc 71:126 |
| 8 | 3: no second path behind a switch | RIGHT | doc 70 section 9 item 2 (:522-524) |
| 8 | 4: handlers moved now, stages 2 and 3 | RIGHT | doc 70:525-527 |
| 8 | 5: c202 and c169 "on today with no decision of yours behind it" | RIGHT | doc 71:186-188 |
| 8 | 6: merge three records, not now (doc 70 3.3) | RIGHT | doc 70:270, :528-529 |
| 8 | 7: pause feature work on the working line | RIGHT | doc 70:533 |
| 8 | 8: "you said not yet" | NOT CHECKABLE | conversation |
| 8 | 9: window for the reader's bench | RIGHT | doc 70:535 |
| 8 | Doc 70's settle_page question is withdrawn | RIGHT | doc 70:530 (Q5); doc 72 2.3 |

## Section 9 (doc 70 said / doc 72 says)

| doc 70 said | doc 70 where | does doc 70 say it | doc 72 where | verdict |
|---|---|---|---|---|
| A new bind step in the turn | section 4 (:408 `bound = bind(actor, step)`), section 2 row 1 | RIGHT in substance; doc 70 does not use the word "new", it says "Nothing here is a new engine" (:402) and its bind runs before the operation but its rule.check runs inside it | 2.1 (bind = prepare_step), 5 (:324) ; only three kinds have a prepare: ability (scenes/field_actions.py:56), give (inventory_actions.py:861), talk (world.py:2255) | RIGHT |
| A new function declares a result and gives it a line | section 2 row 4 (:169), section 4 `result(row)` (:437) | yes | 2.3: stood lines in engine/failures.py:78-90 and data/rules/failures.yaml | RIGHT |
| settle_page as a possible bridge | section 3.4 (:282-283), section 9 Q5 (:530) | yes | 2.3, 8 last line | RIGHT |
| Commitments are "held" by counting tests | section 3.2 (:243-244: "A counting test holds each total and may only fall") | yes | 2.x "How it is held": tools/purity.py has EFFECT_ALLOWED_FILES (:42), HP_ALLOWED_FILES (:45), SIDE_ALLOWED_FILES (:94) | RIGHT |
| Trial paths are removed | section 3.10 (:361), section 7 stage 0 (:488) | yes | 4, 6 stage 0 | RIGHT |
| "Five ideas among them are built once inside commitments" (doc 72 side) | - | - | 0.1 item 5, 9: section 4 does not name five. Rows turned into commitments are 1, 2, 4, 5, 6, 7 (six), and rows 3 and 8 are already on | CLOSE (the number five is not shown in section 4) |
| I lean to the working line | section 9 Q1 (:516-521) | CLOSE: doc 70 as it stands says the first form of the draft leaned to the working line and "I now recommend the trial branch, with the 50 ... removed first" | 9 row 6, 0.1 item 4 | CLOSE |
| The cost of moving the handlers is "41 kinds" | section 3.2 (:246: "41 kinds, and tests that call handlers directly on about 255 lines in about 110 files"), section 2 row 6 | yes | 6 (1,999 lines, 33 of 41 under 60; script confirms) | RIGHT |
| An improvised act's lost effects were not mentioned | whole of doc 70 | grep finds no c181, "bar a way", "safer" or "news" in doc 70 | 2.4, 8 item 2, doc 71 2.4 | RIGHT |

## Totals

Counted rows (tables of sections 3, 4, 6, 7, 8, 9): about 85. By verdict: RIGHT about 68, CLOSE 11 (the list below), WRONG 1, NOT CHECKABLE 2, NOT RECHECKED 1.
Claims dropped as unconfirmable: 0 beyond the 2 conversation claims.

## WRONG and CLOSE, and what the document should say

WRONG
1. Section 4 row 3: "Already on (c175 to c180)". c176 ships off (doc 71:161, the key `bind_typed_trades` or `verify_purchase_authority`). Should read c175, c177, c178, c179, c180 (or "c175 to c180 except c176").

CLOSE
1. Section 3, c102 under moves: doc 71 section 2 describes it as a passage check; it is a forerunner of moves only through `operation.transfer` (T4.md:67). Say so.
2. Section 3, c175 under results: a saved receipt, nothing reads it (doc 71:124); doc 72 files it under commitment 7 in section 4. Pick one.
3. Section 3, c180 under the acting character: support is T4.md:32, not doc 71 section 2.
4. Section 4 row 9: verdict is "Research branch" (doc 64:410).
5. Section 4 last paragraph: "The review's own lessons" should be "the lessons doc 62 drew from the review" (doc 64:422); they are lessons 1 and 3 of seven.
6. Section 4 intro: the sixteen approaches are of the whole sandbox c100-c209, not "among" the 50.
7. Section 6 stage 2: "four tags that nothing uses" should be "four tags no code reads by name" (doc 70:262, FC_B.md:126).
8. Section 6: "109 test files call a handler directly": 109 at the top of tools/sim; 110 counting tools/sim/prebuild/masked_cavalier_c122_test.py.
9. Section 8 item 2: "as Codex left it, the player is asked first, and that is off": the confirm-first preview is off; as shipped the effect is gone and no question is asked.
10. Section 9 / 0.1: "five ideas" are not identified in section 4 (six approaches become commitments: 1, 2, 4, 5, 6, 7).
11. Section 9 row 6: doc 70 section 9 item 1 already recommends the trial branch; the lean to the working line was its first draft.
