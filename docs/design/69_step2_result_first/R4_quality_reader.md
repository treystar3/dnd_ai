# Round 4, the quality reader's report

**What this is.** The report of a blind reader (Opus, a helper that starts with none of the project's rules, memory or
history), kept word for word. It read docs 67, 68 and 69 as they stood at commit `4770485` on `codex/trial-62`, with the
code open and every other document closed. It was asked whether each design is sound and ready to hand to a builder,
and, for every grade other than READY, to give each reason in a fixed shape: the defect, the evidence in the code, what
would go wrong, what ready would look like, and its weight. Only this changed from its message: ranges of line numbers
are written with "to". The author's check of each claim is in doc 69 section 12 and doc 68 section 11.

---

## Design review: docs 68 and 69 (nine features), with doc 67 as direction

**A note on method.** I read doc 68 in one pass, so I saw its section 11 before I had formed my own view. I read doc 69 section 12 and doc 67 section 20 last, as you asked. None of the three changed a judgment. The doc 69 author says c221 is now "one function". My findings against c221 are about what that one function leaves out.

### Grades

| Feature | Grade |
|---|---|
| c216 no-slot equip | READY |
| c217 rows of a move | NEEDS WORK |
| c218 thing in hand | NEEDS WORK |
| c219 keepsake item | READY |
| c220 kept bit of place | NEEDS WORK |
| c221 result before prose | NEEDS WORK |
| c222 every non-step leaves a row | NEEDS WORK |
| c223 counts and sums | NEEDS WORK |
| c224 result alone | NEEDS WORK |

---

### c216: READY
What I checked:
- `equipment.check` callers: kit.py:133, gear_actions.py:58/101, simbot. None of them can meet a no-slot item, because each already filters slot "none" or only looks at weapons.
- `refuse_for` works with `self.step` None (the pane path).
- The pane's forged `#gearequip` path goes through `equip()` and then `check()`.

One minor point: `equip_command` calls `check` twice (once itself, once through `equip`). That is harmless.

### c217: NEEDS WORK

**1. A second record of what operation.transfer already records**
- THE DEFECT: §2.1 adds `of` and `transfer {name, n}` to rows at each site. It never mentions the record the code already keeps for the same moves.
- THE EVIDENCE: engine/operation.py:188 `transfer(actor_id, flow, name, row)` appends to `op.transfers` ("actual transfers in this operation"). It is called at most of the same sites: inventory_actions.py 77, 85, 427, 446, 468, 814, 1074; shop_actions.py 528; physical_placement.py 384/392; law_actions.py 200. engine/outcome_prose.py:148 reads it to check passages. Its name is `inv.label` with " xN"; the new `transfer.name` has no count.
- WHAT WOULD GO WRONG: two records of one move, written by two calls side by side. A later edit that updates one drifts from the other. Doc 69 reads the new field; `show_conflict` reads the old one.
- WHAT READY WOULD LOOK LIKE: make `operation.transfer` the one writer. Give it `n`, have it stamp `row["of"]` and `row["transfer"]`, and add calls at the sites that lack one (on_store, road find, custody_return, guild hand-in, markers).
- WEIGHT: SHOULD FIX

**2. The source-scan test cannot see every writer**
- THE DEFECT: `move_rows_scan_c217_test` scans source for `ledger.add` calls whose kind is gained, left and so on.
- THE EVIDENCE: road_actions.py:895 `ledger.add("gained" if left is None else "left", ...)`. purse.py:165 `ledger.add(kind, ...)`.
- WHAT WOULD GO WRONG: a literal-match scanner either misses 895 or needs to evaluate expressions. A future writer with a variable kind passes the test silently.
- WHAT READY WOULD LOOK LIKE: check at run time. `ledger.add` refuses a move kind that has no `transfer` (coin rows exempt by `amount`), or every move row must come through `operation.transfer`.
- WEIGHT: SHOULD FIX

Checked and sound: `compound_turn.receipt_of` (the `count` field and the return `lots`) and `custody_return.past_events` are unaffected by rows that have no `say`.

### c218: NEEDS WORK

**1. The guard covers three of the pack lookups the same fault reaches**
- THE DEFECT: §3.3 guards only `give_goods`, `on_use` and `on_store`, yet the clause says "a pack item is never taken for it".
- THE EVIDENCE:
  - `give_to_hire`, inventory_actions.py:791 `item = inv.take(self.pack, intent.item or text, 1)`.
  - Sale, through `inv.find`. `inv.find` (inventory.py:246) scores any shared substring.
  - `equip_command`, world.py:3033 `equipment.find(c, query, "inventory")`.

  Walk-through: rope ladder in hand, rope in the pack. "Give Bram (a hire) the rope ladder" hands over the rope. "Sell the rope ladder" sells the rope. "Wield the stick" with a stick in hand reads "You aren't carrying anything matching".
- WHAT WOULD GO WRONG: the fault the feature exists to mend survives on other verbs.
- WHAT READY WOULD LOOK LIKE: one scene helper, `pack_meant(words)`, that returns none when `in_hand_meant` fires. Every pack lookup of a typed name uses it. The test iterates every `actions.BY_KIND` kind whose `fills` include `item`.
- WEIGHT: MUST FIX BEFORE BUILDING

**2. Key items lose to a shorter name in hand**
- THE DEFECT: §3.2 `key = none if e else self.find_key(words)`. The "more fully named wins" rule is checked against pack names only.
- THE EVIDENCE: in hand, "letter"; key item, "letter of passage". "Show Corwyn the letter of passage" makes `named_in` true for the hand's letter, so it is shown and the key item is never consulted.
- WHAT WOULD GO WRONG: the wrong thing is shown, with no visible error.
- WHAT READY WOULD LOOK LIKE: rank hand, key and pack candidates together by how many of their name's words are named. The fuller name wins and a tie goes to the hand.
- WEIGHT: SHOULD FIX

**3. A third name matcher beside the game's own**
- THE DEFECT: `named_in` is new code. objects.py:60 `same_thing` already rejects "the rope" for "rope ladder" through its head-word check. `carried_named` is kept as well.
- THE EVIDENCE: objects.py:60 to 66.
- WHAT WOULD GO WRONG: three matchers that can disagree about the same thing in hand.
- WHAT READY WOULD LOOK LIKE: build on `same_thing` applied to `intent.item`, and drop the fallback to the whole line. `text` is the whole typed line, so in a multi-step line other steps' words can trip the guard.
- WEIGHT: MINOR

The tests list none of the hire, sale, equip or key-item cases.

### c219: READY
What I checked:
- `exclude_if` keeps the save bytes of existing items unchanged (the same pattern as storage/campaign.py:64).
- The loot and crafting base lists already exclude slot "none" (loot.py:182, crafting.py:15).
- `pack_observation` picks up the new name automatically.

One minor gap to give the builder: the text-mode pane, ui/console.py:935, prints "worth {money.fmt(...)}" and would show worth 0. The design covers only the window pane.

### c220: NEEDS WORK

**1. The twin reader text breaks the encounter reader silently**
- THE DEFECT: §4.3 builds each reader constant twice.
- THE EVIDENCE: world_prompts.py:59 `ENCOUNTER_SYSTEM = INTERPRET_SYSTEM.replace("kind:\n" + _ac.prompt_block(), ...)`.
- WHAT WOULD GO WRONG: a loose twin built the obvious way replaces a string that is no longer there. `str.replace` does nothing, so with the switch on the hunting reader gets the whole kinds list in place of the quarry list. There is no error, and `actions.problems` checks only one text.
- WHAT READY WOULD LOOK LIKE: leave the system text alone. Add one line to `interpret_request` only when the switch is on, the same mechanism c218 uses for IN YOUR HANDS.
- WEIGHT: MUST FIX BEFORE BUILDING

**2. The kept-answer key and the day's limit do not bound anything**
- THE DEFECT: answers are found by `act.words_key` (act.py:325). It folds no plurals and is tied to act.yaml's filler list.
- THE EVIDENCE: "a pebble", "pebbles" and "a few pebbles" are three answers: three model calls and three separate limits of 6 a day. Past `per_place` 16 an old answer is dropped, and its `taken` history goes with it.
- WHAT WOULD GO WRONG: rewording resets the limit. Its stored state buys nothing that the 20 pack slots do not already bound.
- WHAT READY WOULD LOOK LIKE: find answers by `objects.same_thing` or the head word, which is closer to doc 67's kind key, or drop `a_day` altogether. Test the plural and rewording cases.
- WEIGHT: SHOULD FIX

**3. The keepsake's name is raw typed text**
- THE DEFECT: `keepsake_name` only trims an article and the length.
- THE EVIDENCE: the name goes into to_pack's `say` and into c221's "Now in the pack: {what}". No `hygiene.undash` is applied. Both documents cite the rule that a told line never repeats typed words (f680). `objects.name_of` (objects.py:91) already strips articles and counts.
- WHAT WOULD GO WRONG: a typed dash reaches the page, which breaks limit 0.3. Engine lines echo player text.
- WHAT READY WOULD LOOK LIKE: undash the name and use `name_of`. Either state the exception to f680 or have the reading return a short name.
- WEIGHT: SHOULD FIX

Checked and sound:
- The `NeedAnswer` and `LLMError` path.
- The rerun's request is the same on both runs.
- The place is saved before `to_pack`.

### c221: NEEDS WORK

**1. A second list of the step's lines is left in the old order**
- THE DEFECT: `settle_page` reorders `op.held` only.
- THE EVIDENCE: world.py:1910 appends each held line to `op.lines` as well. campaign.py:947 saves `"lines": list(op.lines)` beside `"calls"` in the presentation entry. Markers and pane calls are in `held` but not in `lines`.
- WHAT WOULD GO WRONG: the saved lines and calls disagree in order. Any reader of `lines` sees the old page.
- WHAT READY WOULD LOOK LIKE: rebuild `op.lines` from the reordered `op.held` with hold's own mapping (`turnlog._shown_text`, skipping markers and pane calls).
- WEIGHT: SHOULD FIX

**2. No `of` filter, contrary to §0.6**
- THE DEFECT: `for row in op.rows where row.kind in protected` takes every row in the operation.
- THE EVIDENCE: the pseudocode has no `of == op.actor` test.
- WHAT WOULD GO WRONG: in a trade or gift between two characters, the other party's `received` or `gained` row prints on the actor's page. The document's claim that "only the one who acted gets a line" is not what the code would do.
- WHAT READY WOULD LOOK LIKE: add `row.get("of") == op.actor`.
- WEIGHT: SHOULD FIX

**3. `mark_result()` marks whatever was printed last**
- THE DEFECT: `op.results.append(op.held[-1])`, "after it prints its reason".
- THE EVIDENCE: `refuse_for` with `shown=False` prints nothing. Those calls exist at shop_actions.py 275, 285, 384 and c222's new ones. The last held call is then an unrelated earlier line, which gets marked and jumps ahead of the passage.
- WHAT WOULD GO WRONG: a story note moves above the prose.
- WHAT READY WOULD LOOK LIKE: capture the index before printing, as `console.action_result` does (`mark = len(op.held)`), and mark only inside `if shown:`.
- WEIGHT: SHOULD FIX

Checked and sound:
- `page_order_722_test` stays valid.
- `flush` keeps tuple identity, so marking results by identity works.
- Placing the call before `unhold` keeps the new line held.

### c222: NEEDS WORK

**1. The coin-gift refusal now halts the line**
- THE DEFECT: §4 `refuse_for(actor, its words, shown=False)` passes no `needed_by_rest`.
- THE EVIDENCE: world.py:2874 falls back to `BY_KIND["give"].needed_by_rest`, which is True (actions.py:112), and 2881 sets `halted`. A refused row also makes `operation.stood(op)` False (operation.py:226), which is read at world.py:3881 and 5469 and law_actions.py:468.
- WHAT WOULD GO WRONG: "I offer Mara 5 silver, then head north" stops at the gift. Today it goes on. A feature meant only to add a row changes behaviour.
- WHAT READY WOULD LOOK LIKE: pass `needed_by_rest=False`, or use `failed()`, which neither halts nor changes `stood`.
- WEIGHT: MUST FIX BEFORE BUILDING

**2. The guard test cannot establish the clause, and known silent paths remain**
- THE DEFECT: one hand-written case per kind.
- THE EVIDENCE: these paths stay rowless after c222:
  - pick_up's last branch with the switch off: inventory_actions.py:491 to 494, the fleece itself.
  - equip's "aren't carrying anything matching": world.py:3042.
  - retrieve's "already in your pack": inventory_actions.py:1105.
  - Steps dropped by `plan = plan[:1]`: world.py:2750 to 2751. That case is missing from the "steps left unrun" fix.
- WHAT WOULD GO WRONG: the clause "always leaves a row" is false, and the test is green anyway.
- WHAT READY WOULD LOOK LIKE: narrow the clause to the listed paths, or add a check when an action operation commits that it either did something or wrote a row. Also cover the `plan[:1]` truncation.
- WEIGHT: SHOULD FIX

### c223: NEEDS WORK

**1. The count check misses -es and -ves plurals, and its tests pass anyway**
- THE DEFECT: text words go through `objects._words` and the row names through `objects._head`.
- THE EVIDENCE: objects.py:29 is `w.rstrip("s") if len(w) > 3`. So "torches" becomes "torche", "knives" becomes "knive" and "boxes" becomes "boxe", none of which equals the head "torch", "knife" or "box". Case 7.4 ("four torches: an issue") is false as designed. Test 5 lists only clean cases, so it passes with nothing being read. inventory.py:76 `_stem` handles these endings.
- WHAT WOULD GO WRONG: a whole class of counts is never checked, and the check is counted as working.
- WHAT READY WOULD LOOK LIKE: one stemmer (`inv._stem`) on both sides, plus failing cases for "four torches" and "three knives".
- WEIGHT: MUST FIX BEFORE BUILDING

The known noise ("two gold rings" read as coin) is acceptable at count mode. What `View` reads and where the checks are inserted are sound.

### c224: NEEDS WORK

**1. A withheld passage can leave a gain told by nothing**
- THE DEFECT: `result_alone` skips "a row with no facts".
- THE EVIDENCE:
  - `to_pack`'s `gained` row has no facts (inventory_actions.py:75).
  - c217's four new rows have none either.
  - Under c221 a step that "spoke" any line, such as a check result, gets no settle line (§9).

  So: withheld prose, a row with no facts, no settle line, and the gain is told nowhere on the page.
- WHAT WOULD GO WRONG: the player loses sight of an item gained.
- WHAT READY WOULD LOOK LIKE: in `result_alone`, a protected row that is neither stated nor has facts prints its §2.3 told line.
- WEIGHT: SHOULD FIX

The viewer and `visible_to` filtering is sound.

---

### Doc 67 as a direction

It is sound in its central split: the model names and judges, the engine rules, and the result comes first. It is not ready to guide steps 3 to 7.

**1. It ignores the systems the code already has for its own steps**
- THE DEFECT: §§1.4, 5.5 and 8 design a new judge, an outcome ledger, a tags table and a rule that every model call is made before the transaction.
- THE EVIDENCE: a search of doc 67 finds no mention of:
  - engine/act.py: its improvised rulings, `ruled_key`, `kept` and `keep` at 325 to 444, and `validate` and `resolve`.
  - objects.yaml tags (`objects.tags_for`, objects.py:82).
  - engine/asked.py: rollback, ask, run again.
- WHAT WOULD GO WRONG: steps 3 and 6 build a second improvised-act system beside a live one.
- WHAT READY WOULD LOOK LIKE: a section that maps each concept onto an existing module and says whether it is kept, extended or retired.
- WEIGHT: MUST FIX BEFORE BUILDING

**2. No plan for running both operation models at once**
- THE DEFECT: `operation(rule)` with check, resolve and apply is not today's handler block. §17 admits that the transition is "not designed".
- THE EVIDENCE: world.py:1726, where an operation is a context block around a handler.
- WHAT WOULD GO WRONG: step 4 cannot start without inventing the bridge.
- WHAT READY WOULD LOOK LIKE: an adapter design in which a handler runs as one rule's apply, with both kinds alive in one turn.
- WEIGHT: MUST FIX BEFORE BUILDING

**3. The kept-answer key changes between step 1 and step 5**
- THE DEFECT: step 1 files an answer under its words. Step 5 files it under (place, kind, which).
- THE EVIDENCE: doc 68 §0.7, "changed, not kept".
- WHAT WOULD GO WRONG: the saved `PlaceState.answers` are either migrated or abandoned.
- WHAT READY WOULD LOOK LIKE: fix the key now, by head word or kind.
- WEIGHT: SHOULD FIX

**4. The worst case is known to miss the time limit**
- THE DEFECT: §13 estimates 36 to 69 s on a 3060 against the 60 s limit. The grammar is written out for 15 steps times every offer and its codes.
- THE EVIDENCE: §13 and §4.
- WHAT WOULD GO WRONG: step 4 is built on an unmeasured, oversized grammar.
- WHAT READY WOULD LOOK LIKE: measure the grammar's size and how long it takes to compile, and set a gate before step 4.
- WEIGHT: SHOULD FIX

**What I would change first:** reason 1, the map from doc 67's concepts to the modules that already exist.

### The three weakest points

1. **c218's guard is incomplete.** It covers gift, use and store, while giving to a hire, selling and equipping still take the pack's rope for the rope ladder. The feature's own invariant is false as designed, and no listed test would show it.
2. **c222 changes behaviour while claiming only to add a row.** The coin-gift refusal halts the rest of the line, and the guard test cannot prove "always leaves a row". The fleece path itself stays rowless with the switch off.
3. **The designs build parallel records beside existing ones.** c217 ignores `operation.transfer`, and c221 ignores `op.lines`. Each leaves two lists of the same fact that will drift, and c223's stemming mismatch shows the same habit of combining two of the game's matchers that disagree.

### Every file I opened
- **Docs:** docs/design/67_engine_proposal_revised.md, 68_step1_things_held_one_way.md, 69_step2_result_first.md.
- **engine/:** equipment.py, operation.py, outcome_prose.py, act.py, asked.py, inventory.py, objects.py, actions.py, items.py, ledger.py, told.py.
- **scenes/:** world.py, gear_actions.py, inventory_actions.py, world_prompts.py, compound_routing.py, compound_turn.py, shop_actions.py, road_actions.py, combat_scene.py, pastime_actions.py, dungeon_actions.py.
- **Other code:** core/models.py, storage/campaign.py, ui/console.py.
- **Data:** data/world/items.yaml.
- **Tests:** tools/sim/row_keys_622_test.py, tools/sim/page_order_722_test.py.
- **Searched only, not opened:** data/rules/inventory.yaml, engine/purse.py, character/kit.py, simbot.py, engine/crafting.py, engine/loot.py, scenes/law_actions.py, engine/physical_placement.py, trade_narration.py and others.
