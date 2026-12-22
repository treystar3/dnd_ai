# gm: the Codex game-master line and its switches (docs 49 to 62, 62a, 64, 71)

Survey for the design session. Checkout `/home/user/dnd_ai` at `51223b4`, read on 2026-12-22. Read-only: nothing in the
repository was edited, created or deleted.

## 0. Method and how far to trust this

**Marks used beside claims.**
- `[code]` read by me in this checkout; the file:line is as of `51223b4`.
- `[run]` executed by me (a read-only snippet, or one single test file run in a scratch folder that I removed afterwards).
- `[doc]` a document's own statement that I did not re-derive from a run.
- `[scratch]` the primary record is on the owner's machine under `C:/Users/tstil/.codex/...` and is **not in this
  repository**. I can only cite the in-repo summary of it. A fact-checker cannot check these against a primary source here.

**What was run.**
1. A read-only snippet that imported `config` and loaded the rule YAML and printed every switch (section 3). All values
   below are from that run.
2. `tools/sim/physical_placement_c201_test.py` and `tools/sim/contract_physical_c209_test.py`, each alone, with
   `MERAVIA_SAVES`, `MERAVIA_LOGS` in scratch and `MERAVIA_NO_SERVER=1`. Both exit 0. The first prints "PASS ordinary
   controls, shared feature writer, actual custody, precise retrieval and reopen"; the second "Four-seat normal inputs: 7
   declarations, 5 accepted choices, discovery=False." `git status --short` was empty before and after.

**The one thing to hold on to.** The Codex line is about 26 experiments on exactly this problem. With every switch at its
shipped value almost none of their mechanisms run. What does run for every player is (a) plumbing that a new design can
stand on (per-character receipts, deed receipts, the reader's view of the last three turns, fifteen actions a line, a
write observer on the operation), (b) two things that **refuse** honest lines by word patterns (c201's object grammar and
the road's `names_road_aid`), and (c) one **removal**: c181 took away what an improvised act used to leave in the world by
itself, and its replacement ships off.

---

## 1. What this area does today with an unintended input (short)

With shipped switches, a typed line with no purpose-built handler takes the ordinary path. None of the Codex front doors
(action contract, declaration graph, deed first, prepared offers, support reading, placement pilot) is entered.

1. The one reader (`interpret_action`) reads it as `kind: other` `[code: scenes/world.py:5167-5340]`.
2. `on_other` hands it to the one ruling, `act.act` `[code: scenes/world.py:7339-7356]`.
3. The ruling (`act_ruling`) may name changes from a closed list on listed targets
   `[code: data/rules/changes.yaml:8-44; engine/act.py:569-640]`.
4. Codex's always-on filters then apply: a change to a loose **object** must match a verb grammar against the typed words
   or it is dropped (`UNBOUND`) `[code: engine/act.py:602-603]`; a "wholly personal" line is stripped of every change
   `[code: engine/act.py:842-847]`; a proposed lasting place effect is thrown away `[code: engine/act.py:832-833]`.
5. If nothing survives, the player reads the fixed line "Your action could not be settled. Nothing was spent or moved."
   `[code: data/rules/act.yaml:24; engine/act_outcome.py:113-121]` and no time passes
   `[code: scenes/world.py:4130-4131]`.
6. If something survives, it is rolled and written through the native writers (a part's state in `data["now"]`, an
   object's state, a person's belief) and the narrator is told. Nothing else is kept: no mark, no news, no danger change
   (c181).

What is remembered afterwards from this area: a deed receipt inside the 200-operation window that no game code reads
back; excerpts of the last three turns shown to the reader; and whatever the native writers wrote.

---

## 2. The exact path (file:line, shipped switches)

| # | Step | Where | What happens |
|---|---|---|---|
| 1 | Entry | `scenes/world.py:2899` `turn()` | One typed line, as operations |
| 2 | Pilot gate | `scenes/world.py:2920`; `storage/campaign.py:328, 402-410` | `store.contract_pilot` is False unless the campaign was created fresh with `DND_ACTION_CONTRACT_PILOT=1`. Skipped |
| 3 | Deed-first gate | `scenes/world.py:2933`; `config.py:29-30` | `deed_rules_enabled()` False. Skipped |
| 4 | Line taken whole? | `scenes/world.py:2965` `asked_operation("line", ...)` | An answer to a saved question, a fight's round or an intercept may take it |
| 5 | Understand: trial cascade | `scenes/world.py:3738-3776` | `placement_play.prepare` returns None without the registry entity (`scenes/placement_play.py:102-105`); `DECLARATION_READING` off (`:3750`); `SUPPORT_READING` off (`:3766`) |
| 6 | The one read | `scenes/world.py:3805` -> `interpret` `:5167-5340` | One `interpret_action` call; the reader gets the last three turns (`:5167`, `:5261`), fifteen actions (`data/rules/interpret.yaml:3`), and, at a road stop with someone in need, a ROAD OPTION (`:5217-5220`) |
| 7 | Repeat check (c172) | `scenes/world.py:5263-5304` | A line repeating a recent choice or copying earlier words costs a second read; a bare repeat with nothing to repeat becomes no action and an ask-back (`:3809-3812`) |
| 8 | Repair and audit | `scenes/world.py:3911-3923` | Plan repairs, then the audit. Doc 64 counts up to three more model calls here (`docs/design/64_rebuild_handoff.md:248-251`); I did not count them |
| 9 | Deed receipts (c175) | `scenes/world.py:2997`; `engine/deed_history.py:4-22` | Each accepted step gets a key (submission, occurrence) |
| 10 | Run the step | `scenes/world.py:3972` `run_step`, `:4118-4131` | At a road stop `perform_road_aid` is tried first (`:4118`); otherwise `on_other` (`:4129`) |
| 11 | The ruling | `engine/act.py:821` `decide` | `place_effect` nulled (`:832-833`); private act stripped (`:842-847`); `validate`/`_chain` (`:569-640`) drops changes; object grammar (`:602-603`); unsettled -> fixed line (`:857-860`) |
| 12 | Commit boundary | `scenes/world.py:1839, 1921-1929` | One SQLite transaction; at road stops the write observer and `road_aid_writes.verify` run for every player |
| 13 | Telling | `scenes/world.py:3010-3036` | One passage for the line, checked (c102's `outcome_prose` among the checks) |
| 14 | Tail | `scenes/world.py:3054-3060`; `engine/operation.py:88-100` | Deed outcomes saved in the operation record (window 200, `data/rules/budget.yaml:19`) |

`scenes/world.py` is 7,371 lines; the scene class has 34 bases `[code: scenes/world.py:105-107]`; `Operation` has about 55
fields, many added by single trials `[code: engine/operation.py:30-86]`.

---

## 3. Every switch the line reads, with its shipped value `[run]`

**Environment switches (`config.py`).** All are read once at import. 24 enroll nothing unless set; one is on and inert.

| Switch | Where | Ships | Feature(s) |
|---|---|---|---|
| `DND_ACTION_CONTRACT_PILOT` | `config.py:2` | off | c208, c209. Stamps **new** campaigns only (`storage/campaign.py:402-408`) |
| `DND_ACTION_CONTRACT_DISCOVERY` | `config.py:3` | **on** (`!= "0"`) | c209 backward search. Stored only for a pilot campaign (`storage/campaign.py:407-410`), so inert |
| `DND_PHYSICAL_PLACEMENT` | `config.py:5` | off | c201 placement pilot (`scenes/world.py:1171-1173`) |
| `DND_DECLARATION_READING` | `config.py:6` | "" | c200 (`scenes/world.py:1168, 1829, 3750, 5748`) |
| `DND_SHARED_CONSEQUENCES` | `config.py:7` | off | c198 (`scenes/world.py:1165`; `scenes/shared_road.py:18-20`; `engine/shared_support.py:104-105`) |
| `DND_SUPPORT_READING` | `config.py:8` | "" | c199 (`scenes/world.py:3766`) |
| `DND_SPOKEN_COMMITMENTS` | `config.py:9` | off | c191 (`scenes/world.py:3876`) |
| `DND_LOCAL_JOURNEY_AUTHORITY`, `DND_SCOPED_JOURNEYS`, `DND_SPOKEN_DESTINATIONS`, `DND_RESOLVED_JOURNEY_SEQUENCE`, `DND_REGISTERED_OPENING` | `config.py:10, 11, 12, 14, 18` | off | c183 |
| `DND_PACK_OBSERVATION` | `config.py:13` | off | c190 |
| `DND_PERCEPTION_SUBJECT_AUTHORITY` | `config.py:15` | off | c189 |
| `DND_LODGING_AGREEMENTS` | `config.py:16` | off | c154, c155, c156 |
| `DND_IMPROVISED_EFFECT_CHOICES` | `config.py:17` | off | c181's confirm-first preview |
| `DND_OWNED_ACT_AUTHORITY`, `DND_OWNED_ACT_SEMANTIC` | `config.py:19, 20` | off | c187 |
| `DND_SELLER_PRODUCT_FACTS` | `config.py:21` | off | c188 |
| `DND_CHECKOUT_CHOICE_SHADOW` | `config.py:22` | off | c182 shadow opinion |
| `DND_INVESTIGATION_EVIDENCE`, `DND_OBSERVATION_PAGE_TRIAL` | `config.py:23, 24` | off | c157, c158, c161 to c164 |
| `DND_DEED_FIRST_TRIAL`, `DND_PREPARED_OFFER_TRIAL` | `config.py:25, 26` | off | c204, c205, c206 (`deed_rules_enabled`, `config.py:29-30`) |
| `DND_COMPOUND_ROUTING` | `config.py:124` | off | c170 |

**Data switches.**

| Key | Where | Ships | Feature(s) |
|---|---|---|---|
| `observation_answers.mode` | `data/rules/voice.yaml:8` | "off" | c125, c126, half of c172 |
| `bind_typed_trades`, `bind_shop_clicks`, `verify_purchase_authority` | `data/rules/inventory.yaml:13, 14, 15` | false | c128 to c132, c147, c148, c176, c182, c195, c197 |
| `condition_needs` | `data/rules/road.yaml:10` | false | c210: the hold, the relief check, the default roll |
| `condition_default_check` | `data/rules/road.yaml:11` | true | c210: frozen gate value; false is a measuring variant |
| `journey_clock` | `data/rules/road.yaml:9` | "off" | c152 |
| `position_passage`, `move_names_zone` | `data/rules/combat.yaml:11, 9` | "off", false | c149 (f828) |
| `arrival_visits.enabled` | `data/rules/routines.yaml:14` | false | c150 |
| `marker_relations` | `data/rules/objects.yaml:21` | false | c151 |
| `actions_per_line`, `plan_answer_tokens` | `data/rules/interpret.yaml:3, 4` | 15, 3200 | c159 (on, the owner's decision, `GOALS.md:150`) |
| `recent_inputs` | `data/rules/interpret.yaml:25` | 3 turns, 240 chars | c160 (on) |

**Stage 0 has not happened.** Doc 72 schedules the removal of the 50 switched-off or tools-only features "after B3 lands
and before B5" (D36) `[doc: docs/design/72_engine_plan.md:1663-1687, 3903]`. B3 and B4 are merged (`0d45291`, `2a9b64f`),
and every switch and every trial module above is still in the tree `[code: config.py:2-26, 124]`. A design that attaches
to `understand` or `run_step` meets about eight trial branches before the reader and about twenty before the handler
`[doc: docs/design/72_engine_plan.md:1685-1687]`; I counted the same cascade at `scenes/world.py:3738-3898` and
`:3986-4030` `[code]`.

---

## 4. Which of the 45 Codex features run for every player today

Doc 71 counted c100 to c210: 34 on, 11 on in part, 37 off, 13 tools or tests only, 16 never built
`[doc: docs/design/71_two_trees.md:15-16, 56-63]`. Three helpers then checked about 140 claims and found no feature
listed as on to be behind an off switch `[doc: docs/design/71_two_trees.md:286-298]`. The owner kept all 45 on
2026-12-09 (D28) `[doc: docs/design/72_engine_plan.md:3896]`. No switch has changed value since (section 3, `[run]`), so
the answer today is the same list. I re-verified the rows marked `[code]` at this checkout; the rest rest on doc 71.

**On, whole (34):** c100, c102, c103, c104, c105, c106, c107, c108, c109, c110, c111, c114, c118, c119, c121, c122, c133,
c134, c135, c136, c137, c138, c139, c159, c160, c169, c171, c175, c177, c178, c179, c180, c202, c207.

**On in part (11):** c101, c112, c130, c131, c132, c140, c170, c172, c181, c201, c210.

(The commits c267 to c343 after c210 are doc 72's builds B1 to B4 and fixture repairs. They are not among the 45.)

**The ones that touch an unintended input.**

| Feature | What a player gets | Evidence |
|---|---|---|
| c100 | An improvised act settles each person it names (here, gone, unavailable, new) before anyone is made; "Nobody comes." past the day's cap | `[code: engine/ruling.py:118-140]` |
| c102 | A passage that contradicts a failed lock or a refused handing-over is caught and sent back | `[code: engine/outcome_prose.py:1; engine/operation.py:50]` |
| c109 | A place the narrator names becomes real only when the word heads a place name | `[code: engine/features.py:447]` |
| c159 | Fifteen actions a line; reader answer ceiling 3,200 tokens (the budget table still estimates 120) | `[code: data/rules/interpret.yaml:3-4; data/rules/budget.yaml:45]` |
| c160 | The reader sees this character's last three submissions with outcomes and excerpts | `[code: data/rules/interpret.yaml:25; scenes/world.py:5167, 5261]` |
| c169 | A gift lands in the townsperson's saved possessions and can be asked back; one more model call that can refuse with "Kept." | `[code: scenes/inventory_actions.py:1496-1524; scenes/custody_give.py:71-80; npc/models.py:147-149]` |
| c172 (part) | A repeat with nothing to repeat makes no improvised turn | `[code: scenes/world.py:5297-5304, 3809-3812]` |
| c175 | Each accepted step has a saved receipt. No game code reads it back | `[code: engine/operation.py:92; storage/campaign.py:960-963]` |
| c177 | Rulings and passive help use the acting character's real neighbours | `[code: engine/presence.py:49, 136]` |
| c181 (part) | **Takes away**: an improvised act no longer bars a way, lowers danger, spreads news or leaves a mark by itself | `[code: engine/act.py:832-833; engine/world_improv.py:264-274]` |
| c201 (part) | A ruling's change to a loose object must match the typed words by a verb grammar; a personal act changes nothing; road aid needs the line to name the holder | `[code: engine/act.py:602-603, 842-847; engine/act_object_scope.py:25-58; scenes/road_actions.py:700-723]` |
| c202 | Reaching a quest's search site no longer searches by itself | `[doc: docs/design/71_two_trees.md:127]`; kept by D32 |
| c207 | `#help <question>` answers privately, no turn spent | `[code: core/typed.py:29]` |
| c210 (part) | At every road stop with someone in need: a new aid event schema, the need as that person's doing, a ROAD OPTION in the reader's request, a write check that can roll the step back, a past-tense scene after help. The hold itself is off | `[code: scenes/road_actions.py:651-659; scenes/world.py:5217-5220, 1828, 1853-1854, 1928-1929; scenes/road_reading.py:107-131]` |
| c138, c139 | Each typed line in the window is a saved receipt; a kept view for each character | `[code: data/rules/budget.yaml:20-21]`; `[doc: docs/design/71_two_trees/T3.md:42-54]` |

---

## 5. Attempt by attempt

For each: mechanism, what it was measured on, why it failed or was shelved, whether it is on, the lesson.

### 5.1 The narrator answers the player (c125, c126; docs 50, 51)

- **Mechanism.** Questions ride on the action reading (subject, property, sense, time), and the engine builds a
  turn-local answer for each from what this viewer could perceive. The page is either engine-rendered clauses ("engine")
  or a model-chosen ordering of checked clauses ("composed"). `[code: engine/observation_answers.py:12-13;
  llm/observation_reading.py (518 lines)]`
- **Measured** `[doc: docs/design/50_the_narrator_answers_the_player.md:93-109]`. Twelve independently authored
  situations, 36 live pages, labels randomized: materially truthful pages stock 4 of 12, engine answers 11 of 12, checked
  composition 11 of 12; **complete player turns 1, 4 and 4 of 12.** Six camp-listening inputs: every proposed utterance
  was withheld by the validator. Eight later engine-only turns: 7 grounded, 2 complete. "Five hours requested, the clock
  advanced two"; "a requested five-minute watch became an immediate look".
- **Why shelved.** "Keep the stock narrator as the default... it too often left an answerable question open"
  `[doc: 50:95]`. The composer added a call and tied the engine answers 11 of 12 times `[doc: 50:103]`.
- **On today?** No. `observation_answers.mode: "off"` `[code: data/rules/voice.yaml:8]`.
- **Lesson.** Telling the page from engine facts fixes truth (4 to 11 of 12) and does not fix the turn (1 to 4 of 12).
  The loss sits before the page: choosing the evidence that answers the question, and executing what was asked.

### 5.2 Typed trade, agreements and object work (c128 to c132, c147, c148, c153 to c156; doc 54; gm stage 1 and 2)

- **Mechanism.** One protocol for a bargain: a disposable proposal, a durable offer, versioned accepted terms, then
  performance and reward, each fact with one authority. A repair counts only as a real change to the same object
  instance by this worker `[doc: docs/measure/gm_stage2_c154/report.md:12; engine/object_work.py not opened]`.
- **Measured.**
  - Stage 1 `[doc: docs/measure/gm_stage1_c153/report.md:37-47]`: 114 records. A blind reader of 15 frozen live inn
    turns: 8 truthful, 5 misleading, 2 uncertain; intent honored on 6. Of 21 live courier turns: 18 truthful, intent
    honored on 14. A greeting collected 375 copper and 155 XP through talk-driven hand-in `[doc: same report:30]`.
    "For tonight" added to a working request broke it `[doc: same report:18, 21]`.
  - Stage 2 `[doc: docs/measure/gm_stage2_c154/report.md:3, 54-64, 86]`: a paid shift or a real repair earned a real
    room that survived reopening; the final uncoached guest "still gave up without wages or a bed". "I pay the matron
    the 50 copper for tonight's room." was read right twice and then **rejected by the comparison** (`:58`). A mended
    lantern was narrated as jammed after reopen and the next ruling took that page as fact (`:60`). 63 timed inputs:
    median 3.70 s, p95 9.62 s on the 4070 Ti Super.
  - Market pilot: state kept in 8 paired inn visits, and "zero of ten protected transaction passages retained the full
    model draft" `[doc: docs/design/54_game_master_build_plan.md:13]`.
- **Why shelved.** "Keep the inn experiment off by default and hold the courier stage" `[doc: gm_stage2 report:3]`.
- **On today?** No. `DND_LODGING_AGREEMENTS` (`config.py:16`), `bind_typed_trades` (`data/rules/inventory.yaml:13`).
- **Lesson.** A record of an agreement can be right while the player is still refused by a second check, and a flag such
  as `mended` does not carry "what you can now do with it" into the next ordinary use.

### 5.3 The dungeon master (c155 to c164; doc 57)

- **Mechanism.** Carry the player's clauses, conditions and exclusions to the system that owns the result; account for
  the whole line before a step can vanish; keep knowledge per observer and per proposition; check the whole published
  page. Built as an opt-in investigation: evidence belongs to who inspected it, a witness can grant access to a record,
  one inspection leaves a subject for "it" (c161), stated terms are carried (c162), harmless invention is allowed
  (c163).
- **Measured** `[doc: docs/design/57_the_dungeon_master.md:26-33, 47-51]`. 32 typed investigation turns: median 4.88 s,
  p95 14.06 s. c162 blind builds: all seven opening turns missed a material expectation, then 3 of 8 requests met their
  mechanical aim, then 6 of 9 and four complete situations. "Wait sixteen hours" was read as 960 minutes with an unasked
  dawn deadline and the clock advanced 114. "The proposed pilot cannot demonstrate 98% whole-game truth" `[doc: 57:337]`.
- **Why shelved.** Kept opt-in pending a matched B/C trial that was never run `[doc: 57:306]`.
- **On today?** c159 and c160 are on (the owner's decision). The rest is off: `DND_INVESTIGATION_EVIDENCE`,
  `DND_OBSERVATION_PAGE_TRIAL`, `DND_LODGING_AGREEMENTS` (`config.py:23, 24, 16`).
- **Lesson.** The same missing connection shows in evidence, lodging, promises and preparation: the method and its
  conditions are lost between the reading and the rule. Each domain got its own carrier and none was shared.

### 5.4 One game master (c165 to c169; doc 58)

- **Mechanism.** One turn from meaning to result: read once, account for the whole line, bind, prepare outside the
  transaction, verify the actual writes, persist what each viewer is owed. Built: an advisory page-reading helper
  (c165 to c168, tools only) and a real gift (c169).
- **Measured** `[doc: docs/design/58_one_game_master_plan.md:115-127]`. Helper on 8 labelled cards: 4 matching verdicts,
  3 wrong, 1 inconsistent. Thinking on gave 3 of 8 against 2 of 8 off and cost 4.46 s more a card. Bound citations: 0 of
  4 right on insufficient evidence; "did not earn promotion". A gift given, reloaded, returned and given on kept its
  identity; a line that mentioned a companion and addressed the smith was swallowed by the companion shortcut
  `[doc: 58:139]`.
- **On today?** c169 is on `[code: scenes/inventory_actions.py:1496-1524]`. The helper is a tool.
- **Lesson.** A consequence stored where a later rule reads it (the recipient's pack) works and survives. A checker with
  the same weights as the writer makes the same mistakes, so it stays offline.

### 5.5 Deeds and earned rewards (c175 to c193; doc 59)

- **Mechanism.** Every consequential action gets an actor, the words that authorized it, a host-committed result and an
  audience. Inside the transaction the first before-value and last after-value of every touched row are compared with
  what the chosen rule may and must change, and the operation rolls back on any difference (c182).
- **Measured** `[doc: docs/design/59_deeds_and_earned_rewards.md:64, 144-156, 166]`.
  - c182: three injected faults (one sack for two, a debit on a price answer, a debit with no goods) all rolled back to
    550 copper and no goods. Cold language: 4 of 6 clear orders settled in one turn, then **1 of 6**, then 2 of 6 after
    a fix; all six non-purchases kept purse and goods.
  - 24 unfamiliar declarations: the ordinary path completed 5 of 5 journeys and 2 of 6 sales and charged 150 copper on
    an ambiguous potion. **Sending every journey through a second interpreter lost all 5 trips and all 6 sales.**
  - c175: the wrong-witness report reproduced on the baseline and passed with deed ownership. c179: five customers, one
    suit, one charge.
- **Why shelved.** "The cold-language result remains the reason to hold promotion" `[doc: 59:156]`.
- **On today?** c175, c177, c178, c179, c180 on. c181 half on (the removal). c176, c182, c183, c187 to c191 off. c173,
  c174, c184 never built. c185, c186, c192, c193 are tools.
- **Lesson.** The write check costs no honest action and catches wrong writes; it cannot tell that the wrong rule was
  chosen. Every reader or veto put in front of the ordinary path lost more honest actions than it saved.

### 5.6 Shared consequences (c198, c199; doc 60)

- **Mechanism.** One authored crossing on the King's Road with a capacity (`closed`, `light`, `laden`), material tags
  (rope is `binding`, sawn planks are `brace`) and recipes; a traveler's work changes the capacity and a later traveler's
  walk reads it `[code: data/rules/shared_support.yaml:2-31; engine/shared_support.py:17-20, 102-126]`. c199 compares
  three readers of an unfamiliar method at that site.
- **Measured.** The plan was scored by three AI readers at 91/91, 95/96 and 93/95, scores that "have no interpretation
  as a probability of successful gameplay" `[doc: docs/design/60_shared_consequences_review.md:7]`. c199 field trial
  `[scratch; doc: docs/design/64_rebuild_handoff/A_codex_docs.md:392-395]`: valid first readings 12 of 12, the right
  work operation on 3 of 4 feasible repairs, **no repair reached the player**, the second reader withheld all 3.
- **On today?** No. `DND_SHARED_CONSEQUENCES`, `DND_SUPPORT_READING`. Doc 64 calls c198's build status unconfirmed; the
  code and its tests are present `[code: engine/shared_support.py (338 lines); tools/sim/shared_consequence_c198_test.py]`.
- **Lesson.** A typed effect for one family (load classes) needs new authored types for the next family. Doc 62 calls
  this a treadmill `[doc: docs/design/62_conditions_and_triggers_trial.md:75-76]`.

### 5.7 The declaration graph (c200), the placement pilot (c201), deed first and prepared offers (c204 to c206)

- **c200 mechanism.** One read into up to three nodes, each tied to the player's phrases, with a rule owner (a folio seal,
  a ferry) projecting the effect; the binding is regular expressions over the quoted method and a word-witness table for
  the paid effect `[code: llm/declaration_graph.py:29-47; engine/declaration_binding.py:6-35;
  data/rules/declaration_effects.yaml:13-21]`.
  **Measured** `[scratch; doc: docs/design/64_rebuild_handoff.md:413, 481]`: 68 cases, feasible full outcome **0 of 24**
  in both arms, ordinary controls 5 of 20 (direct) and 4 of 20 (graph). Its paper designs had scored 91 to 93
  `[doc: 64:499]`. Off (`DND_DECLARATION_READING`).
- **c201 mechanism.** A portable object's position relative to a support (`floor`, `fixed`, `moving`, `pinched`) is saved
  on the object; opening or closing the support's closure moves what rests on it by two motion rules
  `[code: engine/physical_placement.py:29-35, 270-301]`. **Measured:** the controlled chain passes, including a second
  character opening and a reopen `[run]`; live, 0 of 4 placements of a thimble bound and 0 of 6 reached the compiler
  `[scratch; doc: 64:331]`. The pilot is off (`DND_PHYSICAL_PLACEMENT`). Its other half, the verb grammar on every
  improvised ruling, is on (section 7, H1).
- **c204 mechanism.** Read the voluntary deed first and show the rule that would run. Control arm: 7 of 8 first
  declarations returned "The intended action is unclear." `[scratch; doc: A_codex_docs.md:396-397]`.
- **c205 mechanism.** The engine prepares complete rule offers for this seat and the model or the player picks one
  `[code: scenes/rule_offers.py:111-120]`. In live hours 4 of 4 real payouts were right `[scratch; doc: 64:406]`. An
  added small-model check objected to all four and changed none `[scratch; doc: 64:412]`.
- All off (`DND_DEED_FIRST_TRIAL`, `DND_PREPARED_OFFER_TRIAL`).
- **Lesson.** Choosing among exact offers the engine built works. Demanding that the model reproduce the player's words
  in a strict structure does not.

### 5.8 The action contract (c208, c209; doc 61)

- **Mechanism.** One reading returns typed occurrences with copied source spans, a mode (now, conditional, future,
  quoted, reported, negated, hypothetical) and role bindings; a binder checks every span against the typed line with
  regular expressions; then a rule registry compiles each occurrence to a native rule, with a bounded backward search
  (depth 3, 48 bindings) from a wanted future effect to one present act
  `[code: llm/action_reading.py:73-102, 285-365; engine/action_planner.py:202-326; data/rules/action_contracts.yaml:2-5]`.
  The whole vocabulary is three effects (`Said`, `Asked`, `Wagered`) `[code: engine/action_contracts.py:30-36]`, four
  physical methods (`Place`, `MoveClosure`, `Inspect`, `Take`) `[code: scenes/contract_program.py:78]`, and a scoped
  ruling limited to breaking or mending one loose object on the floor `[code: scenes/contract_ruling.py:12, 22-28]`.
- **Measured.** Controlled: a four-seat run passes `[run]`. Live `[scratch; doc: docs/design/64_rebuild_handoff.md:332;
  A_codex_docs.md:311-328]`: one blind AI player, one seed, two arms, one hour each. **0 of 109** declarations sent to
  the reader produced a playable offer or an executed action, in either arm; the generic clarification was shown 95 and
  96 times; the physical rule compiler was called **0** times. The binder's reasons: "A role does not identify this
  public referent" 43 and 46; "copied evidence does not match the declaration" 17 and 19; "Unaccounted, overlapping, or
  changed source interval" 17 and 12. In the same hour 158 panel inputs and 46 text inputs to native combat worked.
- **Cautions on the number.** It is a count for that pilot's route, includes attempts to find the controls, and
  `comparison-counts.json` shows 14 and 13 "program_offer" decisions beside "0 playable offers", unexplained
  `[doc: 64:844-846]`. The contract's own review panel had named the unspecified step (words to a typed effect) that
  then failed `[doc: 64:505-507]`. Doc 61 was never updated with the result `[doc: docs/design/00_start_here.md:181]`.
- **On today?** No. It runs only in a campaign created fresh under `DND_ACTION_CONTRACT_PILOT=1`
  `[code: storage/campaign.py:402-410; scenes/world.py:2920]`.
- **Lesson.** A front door that demands an exact copy of the player's words and a full typed account of the line refuses
  everything before any rule is searched. Its refusal is a parser message ("What do you want to do now, and to which
  person or object?", `scenes/contract_turn.py:210`).

### 5.9 Conditions and triggers, trial 62 (c210; docs 62, 62a)

- **Mechanism.** Native rules first; for a fact no rule owns, a **condition**: a short model-proposed text on a holder,
  with a weight from a data menu, a lifetime, who can perceive it and its source. It ends only when a named actor's
  attempt is judged to relieve it, the die allows, and a write check confirms that this condition and nothing else was
  removed `[doc: docs/design/62_conditions_and_triggers_trial.md:121-190]`. Built for one weight (`need`) on one holder
  (a traveler at a road stop) `[code: engine/road_rescue.py:6-22, 112-131; engine/road_relief.py:16-31, 110-134;
  engine/road_aid_writes.py:28-62, 203]`.
- **Measured** (all in `docs/measure/62_trial/`):

  | Run | Result | Source |
  |---|---|---|
  | C1 controlled | Conditions freed the traveler 1 of 1, native 0 of 1 | `[doc: 64:528]` |
  | R1 live | 0 of 4 in both arms: the binder demanded a verbatim copy; the reader dropped the leading "I"; the page claimed a release in both arms | `c1-live.md:11-13, 24-40` |
  | R1b live (after four fixes) | Conditions settled 5 of 8 wordings, native 0. Every settlement was the stop's default die; no model judged the method | `r1b-live.md:11-17` |
  | R1c (default check off) | Conditions 4 of 8; all 8 reliefs were "strength, hard" whatever the method | `r1c-live.md:18-28` |
  | R1d probe | "stuff my pack under his head so hes comfy" settled the need and paid 163 coins; a bare declaration of the result was also given relief | `r1d-probe.md:18-22` |
  | Bench, narrow question | The game's 12B: 2% false relief, 2% false refusal on 96 agreed lines; refused all eight probe lines; 0.72 s a call on a 5090 | `bench/report.md:26-28, 39` |
  | L0 in the game | 0 of 8 probes yes (met); 4 wrong of 96 (met, at the limit); **8 wrong of 12 on help with no stated method (not met)**. Median 0.40 s, 398 prompt tokens | `relief-l0.md:24-28, 110` |

- **Why it stopped.** "One of the three bars is not met. By the rule written before the run, nothing further was run"
  `[doc: relief-l0.md:22]`. Never run: the frozen fresh cases T01 to T12, triggers, any second weight, two conditions
  together, a fight reading a condition, a human player `[doc: 64:542-543]`.
- **On today?** The hold, the relief check and the default roll are off (`data/rules/road.yaml:10`). The always-on half
  is in section 4.
- **Lesson.** The store was never the weak point. The weak point is **who judges that this attempt acts on this fact**.
  The wide ruling does not judge the method; a small dedicated call does, cheaply, and is inconsistent on bare offers
  of help.

### 5.10 Reader training (c192, c193) and the paper design rounds

- **Reader LoRA** `[scratch; doc: docs/measure/66_goal_scores/report.md:236-245]`: 64 reviewed examples, 40 held-out
  lines. Exact readings Gemma 12B 0 to 27 of 40, Granite 3B 2 to 22 of 40; copied the player's words exactly 0 to 40 of
  40; **full result for the player 2 to 3 of 40.** Codex found 16 correct readings the engine could not carry.
  Lesson: understanding is trainable; the loss is in the engine having no way to carry a correct reading.
- **Design rounds** `[doc: docs/design/64_rebuild_handoff.md:467-509; 64_rebuild_handoff/D_codex_design_rounds.md:196-229]`:
  ten rounds of paper designs scored by AI panels. The action graph scored 91 to 93 and completed 0 of 24. The design
  that won the 26-draft tournament at 98, "physical consequences attach to the affected world objects... a mallet
  wedged in a mill door becomes a support relation with a lifetime; ordinary movement, pickup or removal check it", was
  never built. The owner's staff through the door handles (doc 72, stage 4) is that design under another name.
  Lesson: paper scores did not predict play; no panel thought any design could carry the whole project.

### 5.11 The review's sixteen verdicts (for orientation)

`[doc: docs/design/64_rebuild_handoff.md:400-417]`, from Claude's review of 2026-12-01, whose file is **not in this
checkout** (section 11). Build: the write check (c182); one reader given the engine's real options; each deed owned by
its character; consequences stored where later rules read them; rich narrator context plus an exact outcome (21 of 30
good pages against 18). Keep narrowly: exact offers with confirmation. Drop: other readers, second opinions and vetoes,
strict word-span front doors, a reader per domain, a narrator composer.

---

## 6. State this area writes

| Store | Written by | Read by | Survives load | Cap | Binds a later action? |
|---|---|---|---|---|---|
| Road need condition, `player.road["aid"]["condition"]` = `{id, holder, incarnation, text, weight, perceptible, lasts, source, removed}` | `road_rescue.establish` (`engine/road_rescue.py:6-22`), only with `condition_needs` | `road_rescue.option` (`:70-83`), `act.decide` (`engine/act.py:826-830`), the relief check, `road_reading.narrator_scene` | Yes, in the player row. Dropped when the player leaves the stop (`scenes/road_actions.py:757`) | One per stop | **Yes**: only a granted relief removes it and pays (`engine/road_rescue.py:112-131`). **Ships off** |
| Road aid, `player.road["aid"]` = `{who, name, need, tier, helped}` | `scenes/road_actions.py:655` (every player) | `perform_road_aid` (`:661-698`), `stop_step` (`:742`), `leaving_stop` (`:757-763`) | Yes | One per stop | `helped` binds reward and the party's reaction. `need` is words |
| Holder's doing, `npc.activity = "the one in need here: ..."` | `road_rescue.hold_doing` (`engine/road_rescue.py:49-52`) | The ruling's people list, the narrator | Yes (NPC row) | One | No: words |
| Item position, `entity.data["physical_item"]` = `{revision, relation, support, support_incarnation}` | `physical_placement.initialize_item`, `_set` (`engine/physical_placement.py:101-105, 270-273`) | `motion` on open/close (`:281-301`), `item_here`, `whereabouts`, take | Yes (entities table) `[run]` | Fixture registry `max_subjects: 32` (`data/rules/physical_placement.yaml:2`) | **Yes**: opening drops or carries it. **Pilot only** (`engine/objects.py:114-121`; `scenes/world.py:1171-1173`) |
| Support and closure, `entity.data["physical_support"]`, `data["operable"]` = `{position, motion}` | `initialize_support` (`:108-113`); `features.register` under the pilot (`engine/features.py:319-326`) | `features.open_now` (`:265-270`), `features.change` (`:205-241`) | Yes | None of its own | **Yes**: a closed operable part shuts the way. **Pilot only**; no authored place has one (no `operable` anywhere under `data/`) |
| A part's state, `entity.data["now"]` = `{state: until}` (f395, main line; the native home c181 and the ruling write to) | `features.change` (`engine/features.py:230-236`) | `features.obstruction` (`:250-262`) | Yes | Ten states (`data/rules/features.yaml:108-118`) | **Yes** for `blocked`, `barred`, `flooded`, `collapsed` (`shuts: true`). Nothing records what sustains it |
| Place marks | `add_mark` (`scenes/world.py:4490-4495`) | Narrator and reader prompts | Yes | Last 12 strings | **No**: words only |
| Deed receipts in the operation record (`deed`, `deed_plan`, `deed_outcomes`) | `engine/operation.py:88-100`; `scenes/world.py:1859-1865, 3055` | `store.deeds_for` (`storage/campaign.py:960-963`): **no caller outside tools** | Yes | 200 operations, campaign-wide (`data/rules/budget.yaml:19`) | No |
| Recent inputs per character (c160) | `engine/interpreter_context.py:138-226` | The reader (`scenes/world.py:5167`) | Yes | 3 turns, 240 chars (`data/rules/interpret.yaml:25`) | No: context for references |
| Input receipts, table `input_outcomes` (c138) | `scenes/world.py:1922-1924` | Recovery, the kept view | Yes | 64 per character, 7 days (`budget.yaml:20-21`) | No |
| Gift custody, `npc.possessions`, `possession_givers`, `known_givers` (c169) | `give_goods` (`scenes/inventory_actions.py:1513-1521`) | `custody_return` (asked back), the reader's hint (`scenes/world.py:5189-5191`) | Yes (NPC row) | The NPC's bag at `pack_slots` 20 (`:1513`) | **Yes**: the lot left the pack and can be handed back |
| Contract plan steps and witness pages, tables `action_steps`, `contract_pages` | `storage/action_programs.py:41-49`; `storage/contract_pages.py:22-28` | `contract_program.execute`, `deliver_witness_pages` | Yes | Plans pruned to 64 (`action_programs.py:51-60`); pages 128 a viewer; offers expire in 60 game minutes (`budget.yaml:17-18`) | Yes within a plan. **Pilot campaigns only** |
| Saved question payloads (`action_contract`, `action_program`, `deed_first`, `prepared_offers`, `place_effect`, `commitments`) | `ws.ask_next("clarify", ..., data=...)` e.g. `scenes/contract_turn.py:206`, `engine/world_improv.py:298` | The next line's answer handling (`scenes/world.py:3626`, `3690-3735`) | Yes | One question per character | Holds frozen terms until answered. All trial-only |
| Crossing capacity, entity kind `shared_support` | `engine/shared_support.py:102-126` | Travel across the crossing (`scenes/shared_road.py`) | Yes | One authored site | Yes. **Off** |

**There is no general store for a lasting fact the engine has no rule for.** `data/rules/triggers.yaml` is the catalog of
when a passive ability applies `[code: data/rules/triggers.yaml:1-8; engine/data_check.py:2148-2160]`. Doc 62's
triggers and every weight but `need` were never built `[doc: docs/design/64_rebuild_handoff.md:110-113]`.

---

## 7. HONOR gaps

**H1 (high, live). A word grammar decides whether a ruling's change to an object stands.** For every improvised act,
`_chain` drops a change to a loose object unless `act_object_scope.allows` matches the typed line: it must be a plain
first-person clause, begin with one of 53 listed verbs, and name the object as the literal patient
`[code: engine/act.py:602-603; engine/act_object_scope.py:25-58; data/rules/act.yaml:37-43]`. If nothing is left the
player reads "Your action could not be settled. Nothing was spent or moved." `[code: engine/act.py:857-860;
data/rules/act.yaml:24]`. This is a parser refusal in everything but name, and it is a word list deciding meaning,
against the one-reader decision `[doc: GOALS.md:162]`. The owner ruled on 2026-12-03 to "retire the verb-pattern check
as the judge of what the player meant" and keep what it enforced, in stage 4b and not before
`[doc: docs/design/72_engine_plan.md:1637-1640, 3757-3763]`. How often it refuses an honest act in play is measured
nowhere `[doc: docs/design/71_two_trees/T5.md:66]`.

**H2 (high, live). A road rescue by the player's own method is told and not kept.** With `condition_needs` false, a
need at a road stop is settled in exactly two ways: the line matches `names_road_aid` ("help/aid/assist <name>" forms)
`[code: scenes/road_actions.py:682-687, 700-723]`, or a `give`, `use` or `ability` step is aimed at the holder
`[code: scenes/road_actions.py:742-743]`. `settle_road_aid` has three call sites in the game and the third needs the
condition `[code: scenes/road_actions.py:685, 743; engine/road_rescue.py:130]`. So "I wedge my shoulder beneath the
timber and heave" goes to the ruling, can succeed, and settles nothing. Measured live: "Native reaches a ruling and
rolls on every attempt, and nothing it rolls can settle the need. It succeeded on 4 of 8 wordings; each time the aid
stayed pending" `[doc: docs/measure/62_trial/r1b-live.md:13-14]`, and the page claimed a release
`[doc: docs/measure/62_trial/c1-live.md:33-37]`. On leaving, the ledger says the player "walked on past ... and did not
help" and the party reacts `[code: scenes/road_actions.py:757-763]`.

**H3 (medium, live). The same stop over-grants by kind of action.** Any `other` step that was not refused and is not a
"personal" act marks the hazard dealt with, whatever it was `[code: scenes/road_actions.py:745-746]`. Any give, use or
ability aimed at the person settles their need, whatever was given `[code: :742-743]`. Doc 57 listed this as a "source
possibility" `[doc: docs/design/57_the_dungeon_master.md:16]`; it is in the code today.

**H4 (high, live). c181 removed the world's answer to a successful improvised act and nothing replaced it.**
`decide` nulls the ruling's `place_effect` unless the preview switch is on `[code: engine/act.py:832-833]`;
`offer_effect` returns at once `[code: engine/world_improv.py:269]`; `land` is called only from `answer_effect`
`[code: engine/world_improv.py:326]`, reached only for a saved `place_effect` question `[code: scenes/world.py:3626]`.
Codex's own doc: "Ordinary play therefore also loses some formerly automatic legitimate consequences, including
improvised alarm news and a snare's effect on local danger" `[doc: docs/design/59_deeds_and_earned_rewards.md:174]`.
The owner's ruling of 2026-12-03 replaces both the old pattern list and the question with a named, checked, lasting
fact; it is not built `[doc: docs/design/72_engine_plan.md:3749-3754, 3897]`.

**H5 (medium, live). A second reading can refuse a gift with one fixed word.** `custody_give.authorized` is a separate
model call (`audit_compare`, `retries=0`); a disagreement or any model failure returns False and the player reads
"Kept." `[code: scenes/custody_give.py:71-80; scenes/inventory_actions.py:1508-1512]`. Every veto the record measured
lost honest actions `[doc: docs/design/64_rebuild_handoff.md:412, 425]`. This one is unmeasured, and the owner kept it
(D32) `[doc: docs/design/72_engine_plan.md:3900]`.

**H6 (medium, live). Refusals written as parser messages.** Live: "Your action could not be settled. Nothing was spent
or moved." and "Kept." Off but in the tree: "What do you want to do now, and to which person or object?"
`[code: scenes/contract_turn.py:210]`, "Choose 1 from list N" (a raw database revision) `[code: scenes/contract_turn.py:200]`,
"The intended action is unclear." `[code: scenes/deed_first.py:245]`. Pillar 2 asks for the world's own voice
`[doc: GOALS.md:39-40]`.

**H7 (high, measured, off). Nobody reliably judges whether a stated method works.** The wide ruling returned the same
check for eight different methods and counted a pillow as freeing a pinned man `[doc: r1c-live.md:24-28;
r1d-probe.md:18-22]`. The narrow check is right on 92 of 96 agreed lines and wrong on 8 of 12 bare offers of help
`[doc: relief-l0.md:24-28]`.

**H8 (high, measured, off). Strict copies of the player's words as the binding.** c209: 0 of 109; c200: 0 of 24; R1: 4
attempts refused for a missing "I" `[doc: 64:332, 481, 529]`. After the binder accepted any run of the player's own
words, 0 of 8 wordings were refused `[doc: 64:530]`; that binder is `road_reading.quoted`
`[code: scenes/road_reading.py:86-90]`.

**H9 (medium, structural). The reader can only choose what a hand-wired module offers.** Seven modules offer the reader
options with nothing shared, about 2,820 lines, each wired into `interpret` by appending to one string and wrapping the
schema `[doc: docs/measure/62_trial/options-estimate.md:15-28]`; the wiring is at `scenes/world.py:5182-5220` `[code]`.
The c209 reader had no handle for a sword on the ground and failed 4 of 4 pickups `[scratch; doc: 64:328]`.

**H10 (low, live, unmeasured). c172's repeat check.** "Do that again" read as a single `other` on the second reading
becomes no action and an ask-back `[code: scenes/world.py:5297-5304, 3809-3812]`.

---

## 8. REMEMBER gaps

**R1 (high). No general engine-held lasting fact exists.** The one free-form fact the engine holds, removes by cause and
checks on write is the road need: one weight, one holder kind, kept inside the player's own road record, off by default,
gone when the player walks on `[code: engine/road_rescue.py:10, 16-22; data/rules/road.yaml:10;
scenes/road_actions.py:757]`. Being on the player's row, it is not a fact of the world that a second character meets
(`held_doings` reads other characters' rows only when the c198 site is enrolled, `engine/road_rescue.py:35-39`).

**R2 (high). Relations between things exist only in pilot campaigns, and only two consequences are written.**
`physical_item` is given to a loose object at birth only under `store.contract_pilot` `[code: engine/objects.py:114-121]`
or by the fixture `[code: scenes/world.py:1171-1173]`. `MOTION_RULES` holds two rules: a pinched object falls when the
closure opens, an object on the moving face travels with it `[code: engine/physical_placement.py:29-35]`. No relation
can keep a way shut, and `features.change` says so in a comment: "Moving an operable panel never removes a bar"
`[code: engine/features.py:216]`. No authored place has an operable part (searched `data/`: no `operable`).

**R3 (high). After c181 a successful improvised act leaves only what its ruling's own change list wrote.** No mark, no
news, no change of danger (H4). The only free-form lasting home is a place's `marks`, the last 12 strings, which nothing
reads as state `[code: scenes/world.py:4490-4495]`; they are now written only from the reader's `intent.mark`
`[code: scenes/world.py:4138-4139]` and `engine/ruling.py:306`.

**R4 (high). A part's state records no cause.** A ruling can set a part `barred` (`hours: 0`, until undone)
`[code: data/rules/features.yaml:112; engine/features.py:230-236]`. Nothing ties the bar to the thing that makes it:
take the staff away and the doors stay barred. This is the owner's stage 4 case; its engine half was run in a scratch
copy only `[doc: docs/design/72_engine_plan.md:1711-1712]`.

**R5 (medium). Receipts are windows, not memory.** 200 operations for the whole campaign, 64 input receipts a character
for 7 days, three turns of 240-character excerpts for the reader `[code: data/rules/budget.yaml:19-21;
data/rules/interpret.yaml:25]`. No game code reads a deed receipt back `[code: storage/campaign.py:960-963]`. With five
characters the 200 window is used up quickly `[doc: docs/design/59_deeds_and_earned_rewards.md:239]`.

**R6 (medium). People do not remember an improvised act from its effects.** The owner did not take "witnesses
remembering an act first hand from its applied effects" on 2026-11-23 `[doc: GOALS.md:159]`, and trial 62 added none
`[doc: docs/design/62_conditions_and_triggers_trial.md:200-202]`. In play: a bench wedged across a passage was saved as
blocked and the witness remembered nothing of it after reload `[scratch; doc: 64:344-346]`. In the other direction,
memory is written from speech with no source: asking a priest to repeat an oath created a second durable promise
`[doc: docs/design/59_deeds_and_earned_rewards.md:80]`.

**R7 (medium). The page can overwrite what was kept.** A lantern was mended in state; the narrator wrote a stiff hinge;
after reopen the next ruling "itself supplied a jammed hinge on a successful roll" `[doc:
docs/measure/gm_stage2_c154/report.md:60]`. Every ruling is shown "THE LAST PASSAGE" as context
`[code: engine/act.py:85-86; engine/ruling.py:156, 166]`, so prose the engine never backed can come back as a premise.

**R8 (low). The one always-on Codex store that binds is capped at the bag.** A gift lands in `npc.possessions` through
`move_lots(..., R["pack_slots"])`; a full bag refuses with "Kept." `[code: scenes/inventory_actions.py:1513-1516]`.

---

## 9. Hard constraints that live in this area

1. **The engine decides; no word list decides meaning.** `[doc: GOALS.md:116-117, 162]`. c201's grammar and
   `names_road_aid` breach it today; the owner has ruled c201's retired as a judge (doc 72:3757-3763).
2. **A new model call goes before its transaction.** The relief check is in `asked_outside`
   `[code: data/rules/budget.yaml:31-41]` and raises `InsideTransaction` if reached in a plain operation
   `[code: engine/road_relief.py:122-124]`. Its verdict lives on the operation and is never saved (`:132-133`).
3. **Budget.** 60 seconds of model time for the longest turn on the minimum cards, priced on the owner's card for now
   `[doc: GOALS.md:229, 160]`. Known costs in this area: relief check median 0.40 s `[doc: relief-l0.md:110]`; settled
   turns in the conditions arm 11.7 s against 8.2 s `[doc: 64:609-610]`; c160's second read on a repeat; c169's extra
   call a gift; the reader's ceiling of 3,200 tokens against a budget estimate of 120
   `[code: data/rules/interpret.yaml:4; data/rules/budget.yaml:45]`.
4. **Goldens.** A reader field present only when a scene offers an option keeps the recordings byte-identical; a field
   on the base step moves all three (47 reader rows), and two tests pin the base step's shape
   `[doc: docs/measure/62_trial/options-estimate.md:35-40]`. A data edit moves the data hash.
5. **Grammar.** Every structured answer converts to a grammar, so an option list is an enum of live ids, never free
   text `[doc: options-estimate.md:41-42]`.
6. **Multiplayer (doc 45 section 2).** Take the id; say whose it is. In the trial a condition is never put on another
   player's character `[doc: docs/design/62_conditions_and_triggers_trial.md:177-178]`; credit goes to each actor whose
   committed attempt contributed (`:180-185`); one saved question per character.
7. **The owner's ruling on improvised effects, 2026-12-03.** The ruling names the change and what it is done to; the
   engine checks it, "sets how hard and how long from its own tables, and keeps a lasting fact that records what
   sustains it and how it ends. No question is asked for an ordinary act" `[doc: docs/design/72_engine_plan.md:3749-3754]`.
   So c181's confirm-first preview is ruled out for ordinary acts.
8. **Intent comes later, and placing is held back from live play until its safeguard exists**
   `[doc: docs/design/72_engine_plan.md:3765-3769]`.
9. **Trial 62's gate as the owner changed it, 2026-12-01** `[doc: docs/measure/62_trial/gate.md:57-104]`: an added
   model call no longer blocks; a player gaming their own game is not an exploit; an honest line given a change it did
   not earn still blocks; the timing line may be loosened where that makes the game more fun; a check that cannot be
   asked waits and is ruled at the next input.
10. **Caps.** Operations 200; input receipts 64 and 7 days; contract pages 128; offers 60 game minutes
    (`budget.yaml:17-21`). Contract limits 15 occurrences, depth 3, 48 bindings, 4 choices
    (`data/rules/action_contracts.yaml:2-5`). Placement registry 32 (`physical_placement.yaml:2`). Loose objects 12 a
    place, 4 carried, 30 days (`data/rules/objects.yaml:18-20`). Marks 12. Deeds 300 (`data/rules/events.yaml:35`).
    Relief request: 12 list items, 600 characters of scenery, 300 of quote (`data/rules/road.yaml:19`).
11. **Project order, 2026-12-09.** D28 keeps all 45; D36 removes the 50 before B5 (not yet done); D34 pauses new
    features on handlers due to move; **D30: "new work replaces its predecessor"**, not a parallel path behind a switch
    `[doc: docs/design/72_engine_plan.md:3896-3903]`. D30 pulls against doc 42's rule that every measured change ships
    behind a key with a control `[doc: GOALS.md:161]`. Raise it with the owner before choosing how to measure.
12. **Not taken, and not free to assume:** witness memory from applied effects (`GOALS.md:159`); decide then speak
    (`GOALS.md:164`). Stage 0 must leave `storage/material_writes.py` and `objects.displace` in place
    `[doc: docs/design/72_engine_plan.md:1689-1697]`.

---

## 10. Seams: where a general mechanism attaches with the least rewriting

**S1. The operation's commit boundary and the write observer.** `material_writes.observe` records the first
before-value and last after-value of every row an operation touches, through SQLite temp triggers
`[code: storage/material_writes.py:7-55]`. `WorldScene.operation` already opens it and calls a verifier inside the
transaction, after `commit_operation` and before the commit `[code: scenes/world.py:1839, 1921-1929]`.
`road_aid_writes.Permissions` is the pattern: the body declares what it may create, attempt, remove and settle, and
`verify` compares `[code: engine/road_aid_writes.py:28-62, 203]`. *To change:* one permissions record on every
operation (today it is made only when `watches` says so, `:17-25`), and a verifier that knows lasting facts in general.

**S2. The condition record and its three functions.** `establish`, `option`, `remove`
`[code: engine/road_rescue.py:6-22, 70-83, 112-131]`. The record already carries holder, incarnation, text, weight,
who perceives it, how long it lasts, its source, and the cause of its removal. *To change:* move it from
`player.road["aid"]` onto the holder (an entity row keyed by holder and incarnation) so a second character and a save
see one fact; give it a cap per holder and per place; let anything but a road event establish one.

**S3. The ruling's validator.** `decide` handles `remove_condition` at `engine/act.py:826-830` and `:913-922`;
`_chain` validates each change at `:583-640`; the schema extension is `OvercomeRuling`
`[code: llm/contracts.py:2069-2071]`. *To change:* a ruling that places a fact goes through the same gate; the object
grammar at `:602-603` is replaced by a check on the change itself (the owner's three requirements, doc 72:3757-3763).

**S4. How the reader is offered an option.** `road_reading.instructions`, `contract`, `bind`, `fits`
`[code: scenes/road_reading.py:36-76, 93-104]` and their call sites in `interpret`
`[code: scenes/world.py:5215-5220, 5332-5333]`. `contract` adds the fields only when an option is offered, which keeps
the goldens still. *To change:* one registry, `offers(ws, actor_id)` and `settle(option, method, step)`, with one hook
each in the audit, the ruling and the narrator's brief; estimated at 10 to 12 build hours with the road moved onto it
`[doc: docs/measure/62_trial/options-estimate.md:47-69]`.

**S5. The narrow judge.** `road_relief.allowed` asks one small call outside the transaction, counts a yes only when the
quote is a run of the player's own words, and can only withhold `[code: engine/road_relief.py:110-134;
scenes/road_reading.py:86-90]`. *To change:* the predicament, the scene sentence and the means come from the fact being
acted on, whatever it is; settle the owner's open question on offers and promises first (`relief-l0.md:143-155`).

**S6. Relations consumed by an ordinary action.** `physical_placement.prepare`, `execute` and `motion`
`[code: engine/physical_placement.py:281-301, 314-337, 346-402]`, called from `features.change`
`[code: engine/features.py:227-229]`; `features.obstruction` and `open_now` are the readers that stop a walk
`[code: engine/features.py:250-270]`. Offers carry version stamps of item and support so a stale choice is refused
(`:334-337`). *To change:* give ordinary objects and parts the records outside the pilot; add a relation that keeps a
part shut and have `obstruction` read it; end the state when its support ends.

**S7. The cascade in front of the reader and the handler.** `scenes/world.py:3738-3898` and `:3986-4030`. Stage 0
empties it. A registry from S4 belongs where the cascade is, and nowhere else.

**S8. The per-step result.** `Operation.result_facts`, `console.action_result` and the deed receipt
`[code: engine/operation.py:88-100; engine/deed_history.py:24-48]` already give each step a typed fate (committed,
refused, unperformed, rolled back, resolved differently). *To change:* something must read it (doc 63's R4, a later
step told what failed), and it is a log, not the store for a lasting fact.

**S9. A consequence stored where the next rule reads it.** `npc.possessions` with `possession_givers`
`[code: npc/models.py:147-149; scenes/inventory_actions.py:1513-1521]` is the working example in this area.

---

## 11. Where documents and code disagree, and what cannot be checked here

| Document says | Code or record says |
|---|---|
| `GOALS.md:185` (f603): what an improvised act made true on a success "is kept" | Removed by c181 `[code: engine/act.py:832-833; engine/world_improv.py:269]`. Doc 72 D29 holds the reword until 4b |
| Doc 64 section 13: build status of c198 and c183 is unconfirmed (`64:847-849`) | Both are built behind switches, with tests `[code: engine/shared_support.py; scenes/local_journey.py; tools/sim/shared_consequence_c198_test.py]` |
| Doc 61: "Decision for the Codex prototype", controlled results only | Failed live 0 of 109 the same day; never updated `[doc: 00_start_here.md:181]` |
| Doc 72 D36: stage 0 after B3 and before B5 | B3 and B4 merged; no switch or module removed `[code: config.py:2-26, 124]` |
| Doc 62 links `../reviews/2026-12-01_codex_review.md` and Codex's two replies (`62:15-16`) | **`docs:reviews/` does not exist in this checkout** (`docs/` holds design, measure, patches, play, research, tests). Doc 64 warned those files existed only as untracked files in the main folder (`64:818-819`) |
| T3/T4 line numbers for `inventory.yaml` (12 to 14) and `interpret.yaml` (24) | Now 13 to 15 and 25 |
| Doc 71: c175's receipts are read by nothing in the game | Still true `[code: storage/campaign.py:960-963]` |

**Not checkable from this repository:** the c209 hour, the c200 scorecard, the c199 field trial, the c204 and c205
comparisons, the three GPU hours, the narrator's paired study, the reader LoRA report, and all raw runs of trial 62.
All sit under `C:/Users/tstil/.codex/scratch/` `[doc: 64:784-794]`.

---

## 12. Assets a new design can reuse for measurement

- **139 labelled bench lines** over six predicaments, with blind labels: `docs/measure/62_trial/bench/lines.json`,
  `plain_help_lines.json`, scored in `bench/score.md`. 139 lines took 58 seconds on the owner's card.
- **Twelve frozen fresh cases** written by a session that had not seen the design, never run:
  `docs/measure/62_trial/fresh-cases.md`. Seven have no native home on this tree: a skiff tied for the ferryman, a cloak
  on a thorn hedge, a knock at dawn, two whistles for Pip, dough by the oven, a rubbing of an inscription, crooked
  scales `[doc: docs/measure/62_trial/fresh-cases-freeze.md:22-39]`.
- **Tools:** `tools/action_inference.py` (frozen declarations through normal play, a faithful or a misleading supplied
  reading, or a live reader), `tools/declaration_trial.py` (four-seat play in two arms), `tools/support_inference_trial.py`,
  `tools/evidence_comparison.py`, `tools/road_rescue_live.py`, `tools/relief_game_check.py`,
  `tools/turn_evidence_pack.py`. (`tools/event_trial.py` is not part of this line: it walks a campaign or a cataclysm.)
- **The measuring habits that held up:** bars written before the run; cases written blind; a supplied reading to test
  the engine apart from the reader; an independent reader re-deriving each report from the raw record
  `[doc: docs/measure/62_trial/handoff-next.md:84-85]`.

---

## 13. Open questions for the owner or the design

1. Stage 0 is not done. Is the new mechanism built on the tree as it is, or after the 50 are taken out?
2. D30 against measuring behind a key: how is a new path compared with the old without a parallel path?
3. Trial 62's unanswered questions: do an offer or a promise in the player's own words count as plain help that gets a
   roll? Two answers or three for the narrow check? `[doc: relief-l0.md:141-155; 64:681-687]`
4. May one player put a condition on another player's character in the real game? Do perceptible conditions show on
   screen? `[doc: docs/design/62_conditions_and_triggers_trial.md:346-355]`
5. D16 (does a part shut in itself stop the way behind it), D25, D27, D41, D45 and D47 for stage 4b
   `[doc: docs/design/72_engine_plan.md:3873-3887]`.
6. The wording of the f603 row of `GOALS.md` after c181 (D29).
7. c201's refusals and c169's gift veto are live and unmeasured. Should either be counted before a design leans on or
   replaces it?
8. The review of 2026-12-01 and the c209 records are not in the repository. Should they be brought in?

---

## 14. Not read

In scope and not opened, or opened only in part:

- **Docs.** 51, 52, 53, 56 (taken from doc 64's appendix A); doc 54 beyond its line 13 and its review; doc 55 and doc 63
  past their first sections; doc 62a; doc 49's folder `49_starting_gifts/` (45 files); doc 64's appendices B, C and E,
  and appendix D past its first rounds; doc 71's `RAW.md`, `T1.md`, `T2.md` (rows only), `T6.md`, `FC1` to `FC3`;
  doc 72 outside sections 6, 7 and 11.
- **Measurements.** In `docs/measure/62_trial/`: `c0.md`, `c1.md`, `c1b.md`, the three review files, `c210-fixes.md`,
  `relief-check-plan.md` (581 lines), `relief-runs.md`, `handoff-claude.md`, `fresh-cases.md` itself and its two check
  files, the JSON inputs and scripts; the four live reports past their first 45 lines. `gm_stage1_c153/blind_inn.md`,
  `blind_courier.md`. `66_goal_scores/the_design.md`, `goals.md`, `brief.md`, the six readings. `65_reader_bench/`,
  `65_engines_blind_read/`.
- **Code.** `scenes/contract_dialogue.py` (outline only); `llm/action_occurrences.py` (571 lines, not opened);
  `llm/action_reading.py` lines 1 to 75 skimmed; `llm/declaration_graph.py` lines 120 to 440; `engine/action_planner.py`
  past line 70; `engine/shared_support.py` past line 130; `scenes/support_actions.py`, `support_inference.py`,
  `support_axis.py`, `support_terms.py`, `inference_frame.py`, `inference_trial.py` (heads only);
  `engine/road_aid_writes.py` past line 80; `scenes/shared_road.py` past line 60; `scenes/placement_play.py` past line
  132; `scenes/placement_pilot.py`, `scenes/placement_reading.py`, `engine/folio_seal.py`, `engine/ferry_order.py`,
  `engine/deed_marks.py`, `llm/deed_reading.py`, `llm/offer_selection.py`, `llm/offer_verification.py`,
  `scenes/offer_controls.py`, `scenes/quest_handover.py`, `scenes/seat_speech.py`, `scenes/custody_return.py`,
  `scenes/custody_address.py`, `engine/registered_opening.py`, `engine/markers.py`, `engine/owned_act.py`,
  `engine/improv_material.py`, and the whole investigation, lodging, typed-market and journey families
  (`scenes/investigation.py`, `witness_*.py`, `object_inspection.py`, `material_declaration.py` beyond `conditional`,
  `physical_request.py`, `lodging_agreement.py`, `agreement_reader.py`, `engine/object_work.py`, `typed_market.py`,
  `purchase_*.py`, `local_journey.py`, `scoped_journey.py`, `spoken_destination.py`, `journey_*.py`,
  `compound_routing.py`, `compound_turn.py`).
- **Tools.** The five named tools: docstrings only. No test under `tools/sim` was read except two heads; two were run.
- **Not verified at this checkout** and carried from doc 71: the always-on status of c101 to c112, c114 to c122, c133 to
  c140, c170, c171, c178 to c180 and c202 beyond the tags and switch values shown above.

## Changes

2026-12-22 | claude fable 5.2 | written as the gm area's survey report for the design session
