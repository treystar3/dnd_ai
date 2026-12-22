# Survey: reading the typed line (the understanding call and every other reader)

Area: **reading**. Checkout `/home/user/dnd_ai` at `51223b4` (main lineage). Read-only: nothing in the repository was
edited. Written by one of 15 parallel readers for the session that designs the new architecture.

**Marks.** `[read]` read in the file at the line given, on this checkout. `[run]` I ran it on this checkout (the command
or script is named; scratch output only, under `session-scratch/survey/work/`). `[doc]` a
document's claim I did not re-derive from code or data (the document and line are given). `[measured: X]` a number
taken from a kept report X, not re-measured. Line numbers are as of this checkout.

**No real model was run for this survey.** Every "what the reader returns" statement is either a stored reading in
the corpus, a recorded play quoted by a kept document, or a stand-in reading I supplied to the real engine.

---

## 0. The answer in brief

1. **At shipped settings one model call reads a typed line**: task `interpret_action`, contract `ActionPlan`, a list
   of up to 15 `ActionIntent` steps, each one of **41 kinds** (`engine/actions.py:77-190`) with 14 more flat fields
   (`llm/contracts.py:470-490`). Every other reader in `llm/` (action contract, declaration graph, deed first,
   support, outcome, preview, contrast, choice, route policy, observation) is a Codex trial behind an environment
   variable or data key that ships off (`config.py:2-26,124`; `data/rules/inventory.yaml:13-15`;
   `data/rules/voice.yaml:8`; `data/rules/objects.yaml:21`) `[read]`.
2. **An act that fits no kind is `other`, and `other` carries nothing structured.** Its row declares `fills=()`
   (`engine/actions.py:186-189`); the reader is asked only for the fields every kind has: `summary` (the reader's
   own one-line paraphrase), `checks`, `mark`, `force` (`engine/actions.py:21-23`; `scenes/world_prompts.py:37-55`).
   Target, tool, manner, purpose and place of an improvised act have no field. The handler passes on
   `intent.summary or text` and the whole typed line (`scenes/world.py:7356`) `[read]`.
3. **No step carries its own words.** `ActionIntent` has no source field; `run_step` hands every handler the whole
   line (`scenes/world.py:3976`). The engine recovers a step's clause afterwards by verb matching
   (`scenes/inventory_actions.py:103-229`, c307) `[read]`.
4. **Reading an unintended input costs 3 model calls, not 1**: every plan holding an `other` raises the audit flag
   `other_intent` (`engine/intent_audit.py:247-248`), which asks `audit_meaning` and `audit_compare`
   (`scenes/audit_actions.py:131-139`), and up to 2 more whole readings when the compare says no
   (`engine/intent_audit.py:364-365`). The golden recording shows it: interpret (12.5k chars), meaning, compare,
   interpret again, then the ruling and the passage (`data/replay/sessions/stub_short/calls.jsonl`, inputs 27, 33,
   34) `[run]`.
5. **Two paths around the ruling exist inside the dispatch, both driven by the reader's free output** `[run]`:
   - a check named on an `other` step (`checks: [stealth]`) is rolled by `run_checks`, narrated, and the step
     **never reaches the act's ruling** (`scenes/check_actions.py:109,145-149`; `scenes/world.py:4110`);
   - the reader's free-text `mark` is then written to the place's marks and shown as "Remembered here: ..."
     with no ruling and no state behind it (`scenes/world.py:4138-4139`, `4490-4495`).
   With a stand-in reading `{kind: other, checks: [stealth], mark: "a purse hidden under a loose floorboard"}` for
   "I hide my purse under the loose floorboard": Stealth rolled, a passage written, the mark remembered, coins 1000
   before and after, `act.act` never called.
6. **Live accuracy of the reader, as measured**: 216 of 252 corpus lines (86%) on 2026-11-17; 220 of 267 (82%) on
   2026-11-24; the kind `other` 13 or 14 of 20. The bench turns the audit off and replaces every handler with a
   recorder (`tools/interp_eval.py:181,189-190`), so these numbers say nothing about honoring or remembering.
7. **The newest and most important measurement is that a perfect reader does not fix it.** Codex's correct-input
   test (c248, 2026-12-06): owner-checked correct readings fed to the engine still harmed the player in 135 of 648
   replays; the game's own reader harmed 168 on the same lines. With the repair table off: 120 against 158
   (`docs/design/engine_faults_c248.md:16-23`; `docs/design/77_engine_fault_fixes.md:708-711`) `[measured]`. About
   three quarters of the measured harm is downstream of reading, and "the action format loses a structured detail
   on 193 of 263 steps" (`engine_faults_c248.md:142-143`).
8. **Word matching still decides meaning at every stage**, against the owner's limit "No regex or word list decides
   meaning" (`docs/design/72_engine_plan.md:166-168`): 14 intercepts before the model, 23 plan repairs after it,
   and 443 places in 79 files that search the typed line by pattern (291 in 51 files when the census was built)
   `[run: tools/line_census.py]`.
9. **The cure was approved and never built.** Doc 39, "one reader", approved 2026-11-22
   (`docs/design/00_start_here.md:66`); in the plan in force it is stage 7, "Not designed"
   (`docs/design/72_engine_plan.md:1715`). Stage 4b, the first unfamiliar action from a typed line, is "Not ready:
   the safeguard of intent is not designed" (`72_engine_plan.md:84,1712,3446-3448`), and names the cause in this
   area: "Today the reader gives an improvised step only a summary of the line ... so the first candidate needs the
   reader's contract to grow" (`72_engine_plan.md:3664-3666`).
10. **The single most important thing for a designer**: the reader is the best-performing part of the chain and the
    narrowest pipe. Every structured contract that demanded exact word spans failed live (0 of 24, 0 of 109); the
    ordinary reader "fails when the engine does not offer the option, not when the language is odd"
    (`docs/design/64_rebuild_handoff.md:569`). What is missing is not a better classifier but (a) fields for what an
    improvised step acts on, with what, how and why, bound to engine references, (b) one list of references shared
    by the reader and the ruling, and (c) the removal of the engine's own second readings of the words.

---

## 1. What runs today for a typed line

### 1.1 The switches, checked in code and data (not in prose)

| Reader or path | Switch | Where | Ships |
|---|---|---|---|
| Ordinary reader `interpret_action` / `ActionPlan` | none | `scenes/world.py:5238` | **on** |
| Audit (2 to 4 calls on a flagged plan) | `AUDIT_ENABLED = True` | `config.py:78` | **on** |
| Audit shown the plan uncut | `audit_sees_whole_plan: true` | `data/rules/interpret.yaml:28` | **on** |
| Candidate cut by meaning (embedder) | `EMBED_ENABLED = True` | `config.py:102` | **on** |
| Each way out offered to the reader (f881) | `ways_out_shown: false` | `data/rules/interpret.yaml:6` | off, waits a live measure |
| Action contract (c208, c209) | `DND_ACTION_CONTRACT_PILOT`, stamped on a fresh campaign | `config.py:2`; `storage/campaign.py:402-408` | off |
| Declaration graph / direct (c200) | `DND_DECLARATION_READING` | `config.py:6`; `scenes/world.py:3750` | off |
| Support reading (c199) | `DND_SUPPORT_READING` | `config.py:8`; `scenes/world.py:3766` | off |
| Physical placement (c201 reader half) | `DND_PHYSICAL_PLACEMENT`, registry entity | `config.py:5`; `scenes/placement_play.py:102-105` | off |
| Deed first / prepared offers (c204, c205) | `DND_DEED_FIRST_TRIAL`, `DND_PREPARED_OFFER_TRIAL` | `config.py:25-30`; `scenes/world.py:2933` | off |
| Compound routing (c170) | `DND_COMPOUND_ROUTING` | `config.py:124` | off |
| Lodging agreements (c154 to c156) | `DND_LODGING_AGREEMENTS` | `config.py:16`; `scenes/world.py:5195` | off |
| Investigation evidence (c157 to c164) | `DND_INVESTIGATION_EVIDENCE` | `config.py:23`; `scenes/world.py:3843` | off |
| Journey readers (c183) | `DND_LOCAL_JOURNEY_AUTHORITY`, `DND_SCOPED_JOURNEYS`, `DND_RESOLVED_JOURNEY_SEQUENCE`, `DND_SPOKEN_DESTINATIONS` | `config.py:10-12,14`; `scenes/world.py:3858` | off |
| Spoken commitments (c191), pack observation (c190) | `DND_SPOKEN_COMMITMENTS`, `DND_PACK_OBSERVATION` | `config.py:9,13` | off |
| Observation answers (c125, c126) | `observation_answers.mode: "off"` | `data/rules/voice.yaml:7-8` | off |
| Typed trades, purchase authority (c132, c182) | `bind_typed_trades: false`, `verify_purchase_authority: false` | `data/rules/inventory.yaml:13-15` | off |
| Marker placement by word grammar (c151) | `marker_relations: false` | `data/rules/objects.yaml:21` | off |
| Outcome, preview, contrast, choice, invoice, route readers (c186) | none: reached only through `tools/outcome_adapter.py` | `scenes/inference_trial.py:33-50` | tools only |

All `[read]`. Doc 70's survey S02 lists the same and counts the trial modules at about 13,800 lines
(`docs/design/70_engine_map/S02_readers.md:366-371`).

### 1.2 The path, in order (`scenes/world.py`, all `[read]`)

1. `turn()` `:2899`. With no pilot and no deed trial, `take_up_acts` (`:2932`), then the line's first operation runs
   `_line` (`:2941-2962`), which calls `take_line`.
2. `take_line()` `:3587`: a stored question answered first (`:3597-3645`; one question per character, saved); a
   fight's round (`:3646-3647`); then the **14 intercepts** in order (`:3648-3656`). The first that returns true takes
   the whole line and the model never reads it.
3. If nothing took it, `understood()` `:2770` runs `understand()` `:3659` **outside any transaction**: an `LLMError`
   means the line is not taken (`:2777-2780`).
4. `understand()`: the trial readers' gates (`:3740-3776`, all off), then `self.interpret(text)` (`:3805`); when a
   clarifying question is open, the reading is redone with a hint that joins the earlier line (`:3780-3790`).
5. `interpret()` `:5103-5340` builds the request and calls the model (section 1.3).
6. Back in `understand()`: `repair()` runs the 23 plan repairs (`:3911`; `scenes/plan_repairs.py:131-149`), then
   `audit_plan()` (`:3920`; `scenes/audit_actions.py:162-214`). `markers.bind_step` (`:3938`) is a no-op with
   `marker_relations` false (`engine/markers.py:82-84`).
7. `turn()` runs the plan one step at a time: `execute_deed` (`:2403-2444`) calls `prepare_step` (`:2446`, only
   `talk`, `ability` and `give` have a `prepare_<kind>` `[run]`) and then one operation `action:<kind>` whose body is
   `run_step` (`:3972`).
8. `run_step()`: the step's text is `_source_clause` else the whole line (`:3976`). `_source_clause` is a private
   attribute written by trial modules and by the sale question's answer (`scenes/inventory_actions.py:1963`), never
   by the ordinary reader `[run: grep of its 33 writers]`;
   `run_checks` (`:4110`); the dispatch `getattr(self, f"on_{intent.kind}")(intent, text)` (`:4129`); the forced-hand
   rule (`:4134-4135`); the mark (`:4138-4139`); the kind's minutes (`:4146-4147`).
9. After the steps: one passage for the line (`:3028-3029`), then the world's own operations (`:3043-3050`), a tail
   (`:3060`), rulings and births that waited (`:3063-3064`).

### 1.3 The one live reader

- **What it is shown** (`scenes/world.py:5108-5226`; `scenes/world_prompts.py:79-123`): time; place; PLACES (this
  town, ways out, named places, a few by meaning, at most 32; parts of this place as `feature:` ids, none on a road
  or in a dungeon, `engine/features.py:539-551`); PEOPLE HERE with ids; PEOPLE ELSEWHERE (at most 8); partner; last
  spoken to; FOR SALE (ware ids; gear stock by name only, `:5135-5137`); abilities with ids; **the pack, key items,
  the ground, the item box and recipes as names with no id** (`:5141-5144,5170-5171`); buyers; the board; held
  contracts; the current spot; the last 3 submissions with outcomes and page excerpts
  (`data/rules/interpret.yaml:25`; `engine/interpreter_context.py:213-226`); the typed line; markup.
- **What it is not shown**: loose things carried in the hand, roads as roads, situations and their parts. Those are
  only in the act's list, `engine/targets.py:66-123`. Doc 72 tabulates the two lists side by side
  (`docs/design/72_engine_plan.md:194-205`) and doc 65's survey confirms it
  (`docs/measure/65_reader_bench/survey.md:49-67`).
- **The cut**: a catalogue (wares, abilities, pack, recipes, buyers, stash) goes in whole when it has 4 entries or
  fewer, or the line is "about" it by embedding similarity of 0.45 to one sentence, or shares a four-letter word
  with an entry; otherwise it is withheld whole and named as left out (`engine/candidates.py:138-148`;
  `data/rules/interpret.yaml:13-23`).
- **The call**: `generate("interpret_action", INTERPRET_SYSTEM, req, ActionPlan, temperature=0.2,
  max_tokens=3200, validation_context={"player_line": text})` (`scenes/world.py:5238-5239`;
  `data/rules/interpret.yaml:4`). Default `retries=2` (`llm/gateway.py:190`), each try 0.15 warmer
  (`data/rules/sampling.yaml:25`). The answer is held to a grammar built from the schema (`llm/gbnf.py:1-15`;
  `llm/llama.py:127`): `kind` is an enum of the 41, every other text field is a free string.
- **A second reading inside the reader**: when the first answer repeats a choice of the last three turns, or copies
  wording from history, the line is read again with no history and a contract that adds `repeat_clause` and
  `references` (`scenes/world.py:5263-5300`; `engine/interpreter_context.py:299-321,385-398`).
- **When a creature or its tracks are in view** the schema and system prompt are swapped for `EncounterPlan` and
  `ENCOUNTER_SYSTEM` (`scenes/world.py:5193-5194`; `scenes/world_prompts.py:59-69`).

### 1.4 Other live readers of a typed line (not the ordinary world turn)

| Task | Contract | Where | When |
|---|---|---|---|
| `combat_interpret` | `CombatIntent`: one action a line; kinds attack, ability, item, move, defend, interpose, flee, tame, talk, other (`llm/contracts.py:1425-1447`) | `scenes/combat_scene.py:661` | every fight line that is not an order |
| `camp_intent` | `CampIntent` (`llm/contracts.py:643-650`) | `scenes/camp_actions.py:296` | at an enemy camp not yet fought |
| `party_intent` | `PartyIntent` (`llm/contracts.py:653-657`) | `scenes/party_actions.py:88` | a line with a party hint word |
| `lesson_want` | `LessonWant` | `scenes/lesson_ask.py:11` | asking a teacher |
| `clarify` | `Clarify` (`llm/contracts.py:512-528`) | `scenes/audit_actions.py:303` | the world asks back |

---

## 2. The kinds, and what the reader can say for an act that fits no kind

**The complete list** is `engine.actions.KINDS` (`engine/actions.py:193`), 41 kinds, declared once at
`engine/actions.py:77-190` `[run: printed from the module]`:

move, explore, look, search, talk, leave_conversation, buy, sell, ability, use, drop, pick_up, give, show, discard,
store, retrieve, equip, forage, craft, work, harvest, join_guild, board, accept_quest, abandon_quest, train,
learn_ability, delve, leave_dungeon, commission, wait, attack, release, hand_over, steal, unlock, pray, gamble,
haggle, other.

- The contract's `kind` is `Literal[_ACTION_KINDS]` from that table (`llm/contracts.py:468,472`); the reader's
  instructions are written from each row's `prompt` (`engine/actions.py:253-259`; `scenes/world_prompts.py:22`); the
  dispatch is `on_<kind>` (`scenes/world.py:4129`); a startup check refuses a kind with no handler, a kind the
  instructions do not describe, or a `fills` field the reading lacks (`engine/actions.py:262-289`) `[read]`.
- Targeted (14): talk, buy, sell, give, show, work, board, train, commission, attack, steal, unlock, gamble, haggle.
  Takes coin or goods (7): buy, join_guild, train, commission, gamble, haggle, steal `[run]`.
- **Two kinds the owner approved on 2026-12-06 do not exist in the engine**: `put_away` and `trade`
  (`docs/design/72_engine_plan/LABEL_SPEC.md:77`; `docs/measure/owner_key_check/answers.md:50,79`). Nor do three
  modes the label specification holds and the game has no path for: `asks`, `meta`, `cancel`
  (`LABEL_SPEC.md:51-55`; `answers.md:13-31`, where the owner routes a player's own "Can I" through the `#help`
  pipeline, which today fires only on a line that starts with `#help`).

**The fields of a step** (`llm/contracts.py:470-490`): kind, destination, target, speech, seek, ware, ability, item,
count, mark, checks, force, wait_minutes, wait_until, summary. All free strings but `count`, `force`, `checks` (a
list of strings), the two wait fields and `kind`.

**The `other` kind** (`engine/actions.py:186-189`):

```
Action("other", "anything else: narrated as an attempt", clock.OTHER_MINUTES, verbs=("bribe",),
       prompt="anything else they attempt, done where they stand: fishing, climbing onto a roof or a wall, barring a
       door, rigging a snare, swimming, carving a mark. Never a journey (move) or a hunt for creatures (search), and
       never a restatement of another action in the same line.", needed_by_rest=False)
```

- `fills=()`: the reader is told to fill no field of its own for it. What it can say is the four fields every kind
  has (`engine/actions.py:21-23`): `summary` "one short line describing what they are doing"
  (`world_prompts.py:39`), `checks` at most two of eight names (`:40-52`), `mark` "a short third-person note" of a
  lasting physical change (`:53-55`), `force` (`:37-38`).
- The stored readings of the corpus show what comes back: `{kind: other, summary: "wedge the door shut with a
  chair"}`; of 326 stored steps, `summary` is on 108, `target` on 178, `force` on 6, `checks` on 1 and **`mark` on
  none** `[run: counted from data/replay/interp_cases.yaml]`. So the two fields that touch remembering and rolling
  for an improvised act are unmeasured.
- `needed_by_rest=False`: a refused or failed `other` never holds back the later steps of the line
  (`engine/actions.py:18-20`; doc 63 `:78-80`).
- Time: 5 minutes (`TIME_COST["other"]`) `[run]`.
- **What the handler takes** (`scenes/world.py:7339-7356`): word tests first (a camp asked, `:7342-7347`; a rest of
  12 words or fewer, `:7348-7350`; a clue word such as "wall", "mark", "read", "carving" at a readable spot,
  `:7351-7354`, `scenes/part_actions.py:1053`), then `act.act(self, self.acting, intent.summary or text, text)`.
  The ruling re-reads the typed line and builds its own list of targets (`engine/act.py:764-779`;
  `engine/targets.py:66`). Nothing the reader resolved is handed over.

---

## 3. How much of the player's meaning survives into structured fields

The owner-approved label specification (`docs/design/72_engine_plan/LABEL_SPEC.md`, approved 2026-12-06) defines what
a correct reading holds, and its own renderer lists what today's contract loses (`LABEL_SPEC.md:372-386`).

| Meaning | Label spec field | Today's `ActionIntent` | Evidence |
|---|---|---|---|
| The step's own words | `words` (copied) | **none**; `summary` is the reader's paraphrase | `contracts.py:470-490`; `world.py:3976`; doc 63 `:87-88` |
| Who it is said or done to | role `who` | `target`, a free string; asked for talk, attack and targeted kinds | `world_prompts.py:24-26` |
| The thing or part acted on | role `at` | **none** ("the `at` role has no slot at all") | `engine_faults_c248.md:142` |
| The tool or material | role `with` | **none** | `LABEL_SPEC.md:383` |
| Manner or method | `how` | **none**; only `force` (a bool) and up to two `checks` | `world_prompts.py:37-52` |
| Purpose | `purpose` | **none** | `LABEL_SPEC.md:383` |
| Where (a destination) | role `where` | `destination`, for move only; `seek` for search and explore | `world_prompts.py:23,29` |
| Where a thing is put | role `where` / `at` | **none** | same |
| What was said | `speech` | `speech`, "copy EVERY spoken word exactly" | `world_prompts.py:27-28` |
| How many | `amount` (number, all, a phrase, unstated) | `count: int = 1` | `contracts.py:480` |
| Price cap, exchange terms, exclusions | `limit`, `terms`, `excluding` | **none** | `LABEL_SPEC.md:382-383` |
| A condition, a time | `condition`, `when` | **none**, except `wait_minutes` and `wait_until` on wait | `contracts.py:488-489` |
| A step that waits on another | `depends_on`, `waits_for` | **none** | `LABEL_SPEC.md:383` |
| A second fair reading | `open` | **none** | `LABEL_SPEC.md:257-268` |
| A question to the game, a withdrawal | modes `asks`, `meta`, `cancel` | **none** | `LABEL_SPEC.md:51-55` |

Measured on what survives:
- c248: "The action format loses a structured detail on 193 of 263 steps" of the gold set
  (`engine_faults_c248.md:142-144`) `[measured]`. Of the first wrong steps both judges agreed on, 21 were "the action
  format" (`:21-22`).
- Reported speech: on 22 reported-speech lines the reader wrote real words on 6 and copied the narration as the
  speech on 13; on nine pure deeds a talk was read with words in its speech on 6
  (`docs/design/42_the_playable_hour.md:1128-1146`, the R7 count of 2026-11-24) `[measured]`.
- "Under every prompt the root is the reader's `kind`: a deed done to a person comes back as a talk"
  (`42_the_playable_hour.md:1143-1145`).
- A trained reader understood more than the engine could carry: exact readings 0 to 27 of 40, full results for the
  player 2 to 3 of 40 (`docs/design/67_engine_proposal_revised.md:1487-1490`) `[measured, by doc 67]`.

---

## 4. An unintended input, traced through today's code

### 4.1 The stages that need no model, run on the examples `[run]`

Each line run through the project's own patterns (`scenes/plan_repairs.py`, `engine/intent_audit.py`,
`engine/actions.py`, `engine/questions.py`, `data/rules/act.yaml object_methods`). A pattern that matches changes
the plan only when the reader returns the kind its rule rewrites (PRAYING: an `other`; WITHIN: a `move`):

| Line | Opens as a deed (`first_person_action`) | Word patterns that match | Its verb in c201's list of physical verbs |
|---|---|---|---|
| I slide my staff through the handles of the double doors | yes | none | no (slide) |
| I hide my purse under the loose floorboard | yes | none | yes (hide) |
| I carve my initials into the table | yes | WITHIN ("the table") | no (carve) |
| I tell the innkeeper I am a tax collector | no ("tell" is stative) | none | no |
| I promise the smith ten ore by week's end | no ("promise" is stative) | none | no |
| I adopt the stray dog and call it Biscuit | yes, but `own_deed` false ("it" points back) | none | no |
| I snuff every candle in the room | yes | WITHIN ("the room") | no (snuff) |
| I tie a rope across the alley | yes | none | no (tie) |
| I hide my purse behind the shrine | yes | PRAYING ("shrine") | yes |
| I carve my initials into the altar | yes | PRAYING ("altar") | no |

- **PRAYING turns an improvised act into a prayer.** `talk_to_deed` rewrites any `other` whose words match
  `pray|prayer|light a candle|candle for|altar|shrine|idol|offering|give thanks|vow|blessing|the gods|goddess` to
  `pray` unless the line is a question (`scenes/plan_repairs.py:94-95,247-250`). Run on the real method: "I hide my
  purse behind the shrine" read as `other` becomes `pray`; so does "I carve my initials into the altar" `[run]`.
- **c201's verb list** (`data/rules/act.yaml:37-38`; `engine/act.py:602`; `engine/act_object_scope.py`) lets a
  ruling change a loose thing only when the line opens on one of 53 listed verbs `[run: counted]`. slide, wedge,
  jam, tie, snuff and carve are not on it. Doc 72's own run found "wedge my quarterstaff through the cellar door's
  handles" refused for this reason (`docs/design/72_engine_plan/ACTS_TODAY.md`, rows P2, P3) and the owner ruled the
  verb list retired as the judge of meaning (`72_engine_plan.md:3757-3763`), which is not yet built.
- **c201's private-action grammar** decides whether an act that changes nothing can be told at all
  (`engine/act_outcome.py:7-83`; `engine/act.py:1157-1168`). Run on the examples: hide, carve, snuff, tie, slide and
  adopt all return nothing; "I whistle an old marching tune" and "I climb the wall" pass `[run]`.

### 4.2 The dispatch, run with stand-in readings `[run]`

Script: `session-scratch/survey/work/probe_other.py` and `probe_other2.py`. A fresh campaign
at the Tilted Plough, the stand-in model returning the reading I name; the audit off unless said. Each row is one
real `ws.turn(text)`.

| Line | Reading supplied | Ruling supplied | What the engine did |
|---|---|---|---|
| I hide my purse under the loose floorboard | other, summary, mark | yes, no changes | Calls: ActionPlan, ActRuling. "Your action could not be settled. Nothing was spent or moved." A `refused` row. No mark, no time, coins 1000 to 1000 |
| same | other, summary, mark | cost on stealth, no changes | The same refusal |
| same | other, **checks [stealth]**, mark | (never asked) | Calls: ActionPlan, Narration. "Stealth: partial", a passage, "Remembered here: a purse hidden under a loose floorboard". 5 minutes. Coins 1000 to 1000. `act.act` not called |
| I carve my initials into the table | other, **checks [perception]**, mark | (never asked) | "Perception: success", a passage, "Remembered here: initials carved into the table". `act.act` not called |
| I snuff every candle in the room | **look**, mark | (never asked) | A passage, "Remembered here: every candle in the room snuffed". 2 minutes. Nothing else changes |
| I whistle an old marching tune | other, summary | cost, no changes | Calls: ActionPlan, ActRuling, Narration. "Attempt: failure", a passage, 35 minutes |
| I hide my purse under the loose floorboard, audit on | other, summary, mark | yes, no changes | Calls: ActionPlan, AuditMeaning, AuditVerdict, ActionPlan, ActRuling (the stand-in's compare says no) |

What this shows about the reading area:
- The same intent ends three ways depending on which free field the reader happened to fill: refused by a line that
  is not in the world's voice (no `checks`), granted in prose with words remembered and no state (a `checks` entry),
  or narrated with a mark (a different kind).
- "hide my purse" is refused and "whistle a tune" is rolled because a ruling with no kept change stands only when
  the line fits c201's `private_action` grammar (`engine/act.py:1157-1168`; `engine/act_outcome.py:7-83`; word lists
  in `data/rules/act.yaml:27`, seven lists of 4 to 18 words). That is a word list deciding what an improvised act
  may be, after two model calls have read the line. The refusal's words are `act.yaml unsettled`: "Your action could
  not be settled. Nothing was spent or moved."

### 4.3 Where each example's meaning has nowhere to go (by code; the model's reading is unmeasured)

| Example | The most the reader can return today | What cannot be said |
|---|---|---|
| Staff through the door handles | `other` + summary + mark | which doors (a part ref), which staff (pack gear has no code for the ruling, `ACTS_TODAY.md` P1), the relation "through", the purpose "to keep them shut" |
| Purse under the floorboard | `other` + summary + mark (+ a stealth check) | that coin leaves the purse, where it lies, that it can be found again. The owner's label for this class is `other` ("bury my money in the jar between two birches, remember the spot", `owner_key_check/answers.md:114`; "Hiding a thing in the scenery is other", `LABEL_SPEC.md:197`) |
| Initials in the table | `other` + mark | the surface as a reference |
| "I am a tax collector" to the innkeeper | `talk`, target, speech, checks [deception] | the claim as a claim. Reported speech is copied as narration in most cases (section 3) |
| A promise to the smith | `talk`, target, speech | the promise: who, what, how many, by when |
| Adopting the dog | `other` or `talk`; a stray dog is not a person, an item or a part | the creature, the name given |
| Snuffing every candle | `other` or `look`, + mark | which lights, the state wanted |
| A rope across the alley | `other` + mark; "rope" may read as a pick-up or a use | the rope (pack item), the two anchor points, the purpose |
| A back room, a blacksmith, a rumour | `move` with a free-text destination, `talk`, `search` with `seek` | "is there one" as a question to the world; `on_move` then tries about a dozen fallbacks on the free string (a part of the place, a person, a way out, a landmark, a part "a place like this would have", a spot, an exploration) before refusing (`scenes/world.py:5514-5570`) |

---

## 5. State the reading area writes

| Store | Written by | Read by | Survives save and load | Cap | Binds a later action? |
|---|---|---|---|---|---|
| Place marks, `PlaceState.marks` (`storage/campaign.py:71`) | the reader's `mark` on any step the act did not rule, `world.py:4138-4139` -> `add_mark` `:4490-4495` | the narrator's brief (`world.py:4814`, "LASTING MARKS ON THIS PLACE", `world_prompts.py:224-225`); `objects.lying_unmarked` (`engine/objects.py:160`) | yes (the place row) | last 12 strings (`world.py:4493`) | **No.** Words only. Doc 64: "No rule reads a mark as state" (`64_rebuild_handoff.md:281-283`) |
| The pending question, kv `question` / `pending_question:<who>` | `ask_next` (`world.py:3518-3531`), `ask_back` (`audit_actions.py:274-337`) | `take_line` (`world.py:3597`), `understand` (`:3668,3680`) | yes | one per character | Yes for one line: the next line is read as its answer, or lets it go (`engine/questions.py`) |
| The record's `recent_inputs[actor]` | `interpreter_context.committed` (`engine/interpreter_context.py:147-162`) | the reader's request; `repeats_choice` (`:299`) | yes (the operations record) | 3 turns, 240 chars, 3 outcomes, 2 excerpts a kind (`interpret.yaml:25`); record 200 operations (`data/rules/budget.yaml:19`) | No. Context for references only |
| The step's `decision` on its operation | `run_step` (`world.py:3982`) | `repeats_choice`, `repeat_of_last` | yes | at most 15 a turn (`interpreter_context.py:160`) | Only triggers a second reading |
| Accepted deeds and their fates | `deed_history.accept` / `outcomes` (`engine/deed_history.py:4-22,54-`), on the tail operation (`world.py:3055`) | "Nothing in the game reads them back yet; only tests do" (`docs/design/71_two_trees.md:123`, row c175) `[doc]` | yes | the operations window | No |
| Turn log `logs/turns.jsonl` | `handled` (`world.py:3506-3509`), `log_turn` (`audit_actions.py:349-358`) | tools (`interp_eval --promote`, `interp_corpus`) | a log, not the save | trimmed, unless `KEEP_FULL_LOGS` (`config.py:76`) | No |
| Refusals log `logs/refusals.jsonl` | `refusals.note` (`engine/refusals.py:33-50`) | `#refusals`, night counts | a log | the same | No |
| Audit log `logs/audit/*.md` | `llm/audit.py:115-189` | people; training | a log | 8 sessions (`data/rules/audit_log.yaml:8`), unless `KEEP_FULL_LOGS` | No |

The reading area writes **no engine state with mechanical force** for an unintended input. Its one lasting write is
a string.

---

## 6. Model calls and token sizes

Counted from the kept recording `data/replay/sessions/stub_short/calls.jsonl` (real request assembly, stand-in
answers; `shape.chars` is system plus user) `[run]`:

| Call | Requests in the recording | Chars, median (max) | Answer cap |
|---|---|---|---|
| `interpret_action` | 31 (and 11 in `stub_party`, 5 in `stub_fight`) | 13,093 (15,939); `stub_party` 15,604 (16,113) | 3,200 tokens |
| `audit_meaning` | 3 | 418 | 120 |
| `audit_compare` | 3 | 571 | 160 |
| `act_ruling` | 3 | 6,211 | 700 |
| `narrate` | 19 | 7,141 (9,543) | 2,048 |
| `combat_interpret` | 11 | 3,509 | 200 |

- The reader's system prompt is 10,243 characters, 6,099 of them the block of kinds `[run: len()]`; about 2,560
  tokens at the budget's 4 characters a token (`data/rules/budget.yaml:15`). The whole request is about 3,300 to
  4,000 tokens.
- It has server slot 0 to itself so the system prompt stays cached (`data/runtime/server.yaml:80-84`). Each slot
  holds 16,384 tokens. Every trial reader reuses the task name `interpret_action` with another system prompt, which
  would take that slot's cache.
- An older record: 2,481 reader calls, median 3,969 tokens read, 74.8% from the cache, median 0.81 s
  (`docs/measure/65_reader_bench/survey.md:126-128`) `[doc]`.
- Budget table: `interpret_action` answer estimate 120 tokens, `audit_meaning` 60, `audit_compare` 60, `clarify` 60,
  `act_ruling` 260, all required (`data/rules/budget.yaml:45-48,67`).
- Card on which the budget is priced: RTX 4070 Ti Super, 1,891 prompt tokens a second, 103 answer tokens a second,
  median turn 6.6 s, p95 14.9 s (`data/measured/card_profile.yaml`). The 3060 is not measured.

**Calls to read one line:**

| Line | Reading calls |
|---|---|
| One calm step ("I buy a torch") | 1 |
| Repeats a recent choice or copies history | 2 |
| Two steps or more, any `other`, money words with talk/give/other, an unmatched verb, a force word with no force mark (`engine/intent_audit.py:241-267`) | 1 + `audit_meaning` + `audit_compare` = 3 |
| The compare says no, or a step cannot happen | up to 2 more whole readings = 5, then `clarify` on failure |

So an unintended input costs at least 3 reading calls, then the ruling, then the passage: the recorded sequence for
"I whistle an old marching tune" is six calls (inputs 34 of `stub_short`, where the stand-in's compare says no).

---

## 7. Measured live accuracy, and the known misread classes

| When | Measure | Result | Source |
|---|---|---|---|
| undated, commit 1a2b748 | first wide live run | 96 of 124 | `data/replay/interp_cases.yaml`, the `seen` text of the misread cases |
| undated, commit 68073e6 | second wide live run, after repairs were written against the first | 146 of 152 | same |
| 2026-11-05 | thinking on, 5090 | 88 of 170 right (159 with thinking off); a usable answer 12 times in 40 | `GOALS.md:208` |
| 2026-11-17 | corpus live, 4070 Ti Super | **216 of 252 (86%)**; offline 252 of 252 | `docs/measure/2026-11-17_reading_baseline.md:8-11` |
| 2026-11-17 | by kind | talk 36/43, **other 14/20**, move 9/13, give 14/16, buy 10/12, delve 5/8 | same `:31-32` |
| 2026-11-17 | repairs | changed the reading about 120 times in 252 lines | same `:19-21` |
| 2026-11-24 | corpus live, three prompts | wrong 47, 48, 47 of 267 (82%) | `42_the_playable_hour.md:1127-1131` |
| 2026-12-05/06 | replay with judges, 648 reads | harmed: game's reader 168; best trained reader 178; best untrained 191 and 205 | `72_engine_plan/CORRECT_INPUT_TEST.md:13-16` |
| 2026-12-06 | correct readings supplied | **harmed 135 of 648** (120 with the repair table off) | `engine_faults_c248.md:16-17`; `77_engine_fault_fixes.md:708-711` |

What the corpus measure is and is not (`tools/interp_eval.py`): it turns the audit off (`:181`), replaces every
`on_<kind>` with a recorder and `run_checks` with a no-op (`:189-190`). It scores kinds and a few fields after the
repairs. It holds 326 cases, 22 expecting `other`, 14 marked as known misreads, none with a `mark` `[run]`. The live
gate's floors are all unset (`data/replay/gate.yaml:5-16`).

**Known misread classes of the ordinary reader:**

1. **One line read as two steps** (21 of the 36 wrong on 2026-11-17): a spoken step and a deed from the same words,
   a look beside a walk (`2026-11-17_reading_baseline.md:25-27`). Recorded instances: an attack added after a spell,
   a `use` of the ingredient beside a craft, "Hello there." invented beside a theft (the `misread` cases of
   `interp_cases.yaml`).
2. **A deed done to a person read as talk**, sometimes with force: "pull Eda into cover" as a forced talk with no
   words; "I kneel beside Raerei and bind her wound" as conversation (`42_the_playable_hour.md:1143-1149`).
3. **A deed with no opening verb of going read as speech to a companion**: "After breakfast we set out along the
   River Road ..." (`docs/design/26_approach_review.md:71-72`).
4. **A step nobody asked for**: a move costing 3 hours 8 minutes beside a barricade (`64_rebuild_handoff.md:573-574`).
5. **A wrong candidate chosen by likeness**: a walk to the Mirewater Fens, 18 hours away (`26_approach_review.md:73-74`).
6. **Numbers**: "fifteen copper" as a count of 15 (`39_one_reader.md:102`); "wait sixteen hours" as 960 minutes with a
   dawn deadline (`64_rebuild_handoff.md:576-577`).
7. **A code attached where none fits**: both leading untrained readers attached a code on all 177 reads that called
   for none (`LABEL_SPEC.md:331-332`).
8. **Inexact copying of the player's words**: the copy lacked the leading "I" in 5 of 8 runs; "copied evidence does
   not match the declaration" 17 and 19 times in one live hour (`64_rebuild_handoff.md:570-572`).
9. **The wrong rule chosen from a wrong menu, with confidence**: a lute strummed to drive spiders back read as a
   healing song on the enemy (`64_rebuild_handoff.md:330,575`).
10. **The force mark wrong** on 6 lines the corpus marks as no force (`42_the_playable_hour.md:1150-1151`).

**What the reader is good at**: "The ordinary reader was the best fulfiller in Codex's comparisons of readers",
and "It fails when the engine does not offer the option (the sword, Parth), not when the language is odd"
(`64_rebuild_handoff.md:567-569`).

---

## 8. What the engine re-reads by word matching, before and after the model

**Before the model: 14 intercepts** `[run: gathered from WorldScene.INTERCEPT_TABLE]`, in order: errand 10, deal 20,
trial 30, party 40, camp 50, mentor_quoted 60, mentor_named 70, spell_book 75, hire 80, farewell 85, exit 100,
mentor_quoted_late 106, mentor_named_late 107, hire_late 108 (`scenes/intercepts.py`; declared in
`scenes/exit_actions.py:19`, `world.py:6506`, `camp_actions.py:70`, `quirk_actions.py:48`, `mentor_actions.py:20-25`,
`spell_actions.py:36`, `trial_actions.py:28`, `shop_actions.py:67`, `party_actions.py:51-53`). The exit intercept takes
"Buy a torch and light it, then head down the salt road" before any reading, and the purchase never happens
(`77_engine_fault_fixes.md:812-828`); its fix f884 is planned, behind a key, and **not built** (no
`exit_shortcut_aside` anywhere in code or data `[run: grep]`).

**Also before the model**: the question rule (`engine/questions.py:61-68,235-273`), who a line speaks to
(`engine/addressing.py`, 25 sites), and `first_person_action` with its list of 97 stative words
(`engine/actions.py:204-231`) `[run: counted]`. By that list "I tell the innkeeper ..." and "I promise the smith
..." do not open on a deed, so after a clarifying question they are read as its answer, joined to the earlier line
(`scenes/world.py:3731-3735,3780-3798`).

**After the model: 23 plan repairs** `[run: gathered from WorldScene.REPAIR_TABLE]`: scrub_markup, settle_targets,
wordless_talk, walk_after_word, move_to_present, party_word, narrated_talk, local_building, tidy_fields, one_goodbye,
quiet_parting, talk_to_deed, give_for_coin, use_to_ability, move_elsewhere, fishing, buy_what_was_named,
name_the_target, join_guild, social_check, coin_offered, carcass_part, one_harvest. Their regexes are at
`scenes/plan_repairs.py:72-107`. Five were dropped by the owner's ruling of 2026-12-06 (f887) after c250 measured
the table: on correct readings it added 15 harms and removed none; on the reader's own readings it added 11 and
removed 1 (`77_engine_fault_fixes.md:708-733`).

**The audit's word tests**: `MONEY`, `FORCE_WORDS`, `VERB_KINDS` (`engine/intent_audit.py:19-30,241-267`); what a
longer correction may add is decided by shared words (`:165-189`).

**In the handlers and the act**: `step_words` finds a step's clause by its kind's verbs (`scenes/inventory_actions.py:103-229`);
`holding.bind` splits verb from object by pattern (`engine/holding.py:258-381`); `on_other`'s camp, rest and clue
words (`world.py:7342-7354`); `on_move`'s cascade (`:5514-5570`); c201's verb list and private-action grammar in the
act (`engine/act.py:602,853-857`; `engine/act_outcome.py:7-83`); the marker grammar (`engine/markers.py:33-60`, off).

**The census** `[run: tools/line_census.py census()]`: 443 places in 79 files search the whole typed line, a
reworded form of it or its clauses. Largest: `scenes/world.py` 37, `scenes/party_actions.py` 35,
`engine/addressing.py` 25, `scenes/combat_scene.py` 21, `scenes/plan_repairs.py` 19, `engine/markers.py` 17,
`engine/typed_trade.py` 16, `scenes/inventory_actions.py` 16, `engine/exits.py` 15, `engine/improv_material.py` 14.
By door: `on_use` and `on_give` reach 271 sites each, `on_move` 110, `on_talk` 104, `on_other` 79. The ratchet test
that says the count "only falls" allows raises named in a table (`tools/sim/line_patterns_648_test.py:115-236`,
`CENSUS` and `RAISED`): the count was 291 in 51 files when it was written. Today the table allows 231 as its base
and 212 more in named raises across 49 files, which is the 443 found `[run: summed from the test's two tables]`.
Most of the raises are Codex trial features (c1xx to c3xx) and doc 72's binder (c307).

---

## 9. HONOR gaps in this area

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | An improvised step carries no structured meaning: no target thing or part, tool, manner, purpose or own words. Everything downstream must guess from a paraphrase and the whole line | `engine/actions.py:186-189`; `contracts.py:470-490`; `world.py:7356`; `72_engine_plan.md:3664-3666`; c248 "193 of 263 steps" | high |
| H2 | A check the reader names on an `other`, `look` or `search` step takes the step away from the ruling: rolled, narrated, nothing decided about the act | `check_actions.py:109,145-149`; `world.py:4110`; probe rows 3 and 4 `[run]` | high |
| H3 | The same intent is refused, granted in words, or narrated depending on which free field the reader fills | section 4.2 `[run]` | high |
| H4 | Word repairs re-type improvised acts: shrine, altar, offering, candle make a prayer; "the table", "the room", "the bar" make a move a look | `plan_repairs.py:74-75,94-95,247-250,331-353` `[run]` | medium |
| H5 | An intercept takes a whole line by its words; the rest of the line is never read | `world.py:3648-3656`; `77_engine_fault_fixes.md:812-828` | medium |
| H6 | The reader and the ruling work from two lists that only partly meet; pack, ground and key items reach the reader as names with no id; things in the hand, roads and situations do not reach it at all | `world.py:5141,5170-5171`; `targets.py:66-123`; `72_engine_plan.md:194-205` | high |
| H7 | A deed done to a person is read as talk; an improvised act on a person can become a conversation and never be ruled | `42_the_playable_hour.md:1143-1149` `[measured]` | medium |
| H8 | No way to say "this is a question to the game", "I take that back", or "two readings are fair": the reader must produce a deed | `LABEL_SPEC.md:51-55,257-268`; `owner_key_check/answers.md:13-31` | medium |
| H9 | Every line with an `other` pays two extra model calls for an audit that judges a paraphrase against a paraphrase and can force a wrong second reading | `intent_audit.py:247-248,340-410`; `64_rebuild_handoff.md:601` ("The audit forces second readings with wrong reasons") | medium |
| H10 | When the reader fails or the audit cannot settle, the player is asked to reword; a second failure prints "Still not sure what you mean. Try it in different words." | `audit_actions.py:283-289` | low |

## 10. REMEMBER gaps in this area

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | The only lasting thing reading writes for an improvised act is a free string in the place's marks (cap 12), which no rule reads | `world.py:4138-4139,4490-4495`; `64_rebuild_handoff.md:281-283`; probe `[run]` | high |
| R2 | That string is written with no ruling and no roll behind it, from the reader's own words, on any kind of step | `world.py:4138` (the only guard is `_improv_outcome_checked`); probe rows 3 to 5 `[run]` | high |
| R3 | Nothing the reader resolved (who, which thing) reaches the stores that could remember it: the hand-off to the act is two strings | `world.py:7356`; `engine/act.py:764` | high |
| R4 | A promise, a claim or a name given inside speech has no field; it lives in `speech` only | `contracts.py:475`; `world_prompts.py:27-28` | medium |
| R5 | The saved receipt of each accepted step is read by nothing in play | `71_two_trees.md` row c175 `[doc]`; `deed_history.py` | low |
| R6 | The `mark` and `checks` fields of an improvised step are in no corpus case, so their live behaviour is unknown | 0 of 326 stored steps hold `mark` `[run]` | medium |

---

## 11. Prior attempts in this area

| What | Switch, and how it ships | What it measured | Outcome | Lesson |
|---|---|---|---|---|
| Plan repairs, f333 on (`scenes/plan_repairs.py`) | none: on | 2026-11-17: fired about 120 times in 252 lines. c250, 2026-12-06: +15/-0 harms on correct readings, +11/-1 on the reader's own | Five dropped by f887; 23 remain | A rule written for one misread harms the lines it was not written for. The owner: a misread becomes a corpus case, never a repair (`GOALS.md:172`) |
| The audit gate (`engine/intent_audit.py`) | `AUDIT_ENABLED`: on | Never measured on the corpus (the bench turns it off). In six blind plays 11 of its 31 "no"s said the plan "cuts off mid-sentence" (`42_the_playable_hour.md:649`) | Kept; shown the plan whole since f849 | A second opinion by the same model on a paraphrase is noise that costs two calls |
| Candidate cut (`engine/candidates.py`) | on | None found beside the comment "5,400 tokens a turn ... a long list for a small model" (`candidates.py:3-6`) | Kept | The cut hides the right answer sometimes; how often is unmeasured |
| One reader, doc 39 | would ship behind a data key | Nothing: approved 2026-11-22, never built. Its slice 4f, 4g of doc 42 is "planned" (`42_the_playable_hour.md:734-735`) | Unbuilt; now stage 7 of doc 72, "Not designed" | The approved design: slots per kind, a grammar from what is offered, each step names its words, handlers get slots not text |
| Reader bench of doc 65 (codes from a whole list) | tools only | "Nothing in this plan has been run" (`docs/measure/65_reader_bench/plan.md:334`) | Not run | Whether the 12B picks the right code from a list of 200 is still unknown |
| f881, ways out shown to the reader | `ways_out_shown: false` | Its live measure "waits for the owner's window" (`77_engine_fault_fixes.md:307-308`) | Built, off, unmeasured | The first slice of "the engine offers, the reader chooses" already in code |
| f884 exit shortcut aside; f886 forage seek | their own keys | Nothing | Planned, not built | |
| Action contract, c208/c209 (`llm/action_reading.py`, `action_occurrences.py`, `engine/action_planner.py`) | `DND_ACTION_CONTRACT_PILOT`: off | A live hour: 0 of 109 declarations gave a playable offer or an action; every failure before any rule search (`64_rebuild_handoff.md:332`) | Dropped as an entry point | A binder that demands an exact copy of the player's words fails; its fallback line was "What do you want to do now, and to which person or object?" (`scenes/contract_turn.py:210`) |
| Action graph / direct offers, c200 (`llm/declaration_graph.py`) | `DND_DECLARATION_READING`: off | 0 of 24 feasible requests; 4 or 5 of 20 ordinary controls (`64_rebuild_handoff.md:477,481`) | Dropped | Paper scores of 91 to 93 did not predict play |
| Deed first, c204 (`llm/deed_reading.py`) | `DND_DEED_FIRST_TRIAL`: off | "protected goods and withheld valid actions" (`64_rebuild_handoff.md:412`) | Dropped | Reading first and grounding second, with a strict check between, loses honest actions |
| Outcome, preview, contrast, choice, invoice, route readers, c186 | none: tools only | A second reader on every journey lost 5 of 5 trips and 6 of 6 sales (`64_rebuild_handoff.md:419`) | Dropped | "Every layer added in front of the engine bought safety by losing fulfillment" (`:425`) |
| Placement reading, c201 (`scenes/placement_reading.py`) | `DND_PHYSICAL_PLACEMENT`: off | "the developer's cases passed, independent cases failed at the reading" (`64_rebuild_handoff.md:480`). In the c209 supplement a thimble wedged in a door gap bound 0 of 4 times though the placement rule worked when the reading was supplied (`:331`) | Off | The failure is the reading and its binding, not the rule |
| Support reading, c199 (`llm/support_reader.py`) | `DND_SUPPORT_READING`: off | No result found in a kept document | Off | |
| c201's check of a ruling against the player's verbs | none: on for every player | `ACTS_TODAY.md` P2, P3: honest lines refused | Owner ruled the verb list retired (2026-12-03); not yet removed | A word list as the judge of intent refuses honest lines |
| Compound routing, c170 (`scenes/compound_routing.py`) | `DND_COMPOUND_ROUTING`: off | None reported (`63_lines_of_several_actions.md:89-92`) | Shelved | "The right bones": parts each carrying a source, checked for order and cover |
| Observation answers, c125/c126 (`llm/observation_reading.py`) | `observation_answers.mode: "off"` | Doc 50, the narrator answering the player's question from this reading: truthful pages 4 to 11 of 12, complete turns 1 to 4 of 12 (`64_rebuild_handoff.md:442-444`) | Off | A step with `action_source`, `method` and typed questions (`observation_reading.py:57-97`) is the richest step contract in the tree |
| Marker placement by grammar, c151 (`engine/markers.py`) | `marker_relations: false` | None found | Off; retires at stage 0 (D14) | A regex grammar for "put X beside Y" |
| A trained reader (LoRA), c192/c193 (`tools/reader_train.py`, `reader_eval.py`, `reader_run.py`) | no adapter configured (`llm/llama.py:135-140`) | 64 examples, 90 seconds: exact readings 0 to 27 of 40; full outcomes 2 to 3 of 40 (`67_engine_proposal_revised.md:1487-1490`). A tuned reader copied the player's words exactly on 40 of 40 (`65_infrastructure_research.md:883-884`) | Research branch | Training fixes copying; it cannot supply a missing option or a missing field |
| Reader studies c242, c245 (2026-12-05/06) | tools | Better readers did not harm players less: 168 (game's), 178, 191, 205 of 648 (`CORRECT_INPUT_TEST.md:13-16`) | Led to c248 | Reports are outside git (`.gitignore:84-91`) |
| Correct-input test, c248 | tools | 135 of 648 harmed with correct readings; first wrong step: handler 45, format 21, repair 15, lookup 12 | Fixed in part: f880, f882, f885, f887 | "If a perfectly correct reading still harms the player, no reader can fix it" |
| Thinking for the reader | `THINK = False`; `DND_THINK_TASKS` | 88 of 170 right against 159 with thinking off (`GOALS.md:208`) | Off by the owner's decision | |
| Feats-of-the-body reading, f626 (`tools/reading_eval.py`) | called by nothing | Did not meet its gate (`GOALS.md:183`) | Left built and unused | A narrow second reading that named a kind and a size was not reliable enough |
| Trial 62 relief check (`engine/road_relief.py`, c210) | `condition_needs: false` | 2 wrong of 96 on the bench; in the game 4 of 96 and **8 wrong of 12 on plain offers of help** (`64_rebuild_handoff.md:584-588`) | Missed its bar | A narrow yes or no on a small prompt is good and not good enough; a bench outside the game's own request path overstates |

---

## 12. Hard constraints a new design must respect (this area)

1. **"No regex or word list decides meaning. No patch for a single scenario."** (`72_engine_plan.md:166-168`; owner's
   limit). The owner retired c201's verb list as "the judge of what the player meant" and kept its requirement
   (`72_engine_plan.md:3757-3763`).
2. **The one reader decision** (`GOALS.md:162`, 2026-11-22): the line is read once by the model, for everything the
   engine needs, chosen from what the engine offers, and the engine stops reading the words again. Built behind a
   switch in data; a step kept if the corpus's live pass rate improves and no kind falls by more than two cases;
   measured on the owner's card at a time the owner names; "one layer with doc 02's ruling"; a bounded tool-calling
   loop for dependent steps, its prototype "left out for now"; "a trained reader once the corpus has grown".
3. **Doc 72's ground rule 1, "No switch"** (D30, owner, 2026-12-09; `72_engine_plan.md:211-212`) pulls against the
   switch in constraint 2 and in `CLAUDE.md` ("an experiment goes behind a switch on main"). Which governs a reader
   change is not settled in this checkout. `00_start_here.md:11`: when documents disagree about what is current, ask
   the owner.
4. **A misread is recorded as a corpus case, never repaired** (`GOALS.md:172`, 2026-11-17), with the `misread` mark
   (`GOALS.md:158`, 2026-11-23). The corpus is never changed to make a case pass (`GOALS.md:184`).
5. **The audit may add a step the player's own words ask for, never a deed they did not** (`GOALS.md:180`, f699).
6. **Fifteen actions a line; the reader sees the last few turns** (`GOALS.md:150`, 2026-11-27;
   `interpret.yaml:3,25`).
7. **Steps of a line are done one at a time, in order** (doc 63, `00_start_here.md:50`); doc 63's R2 asks that each
   step carry the exact run of the line it was read from, and R11 "one reading and one passage for the whole line".
8. **A new model call goes before its transaction, never inside** (f470; `CLAUDE.md`); reading already runs outside
   any transaction with the write fence armed (`world.py:3659-3663`).
9. **Budget**: 60 seconds of model time for the longest turn on the minimum cards, priced for now on the owner's
   card (`GOALS.md:160,229`). A second generating model does not fit a 12 GB card
   (`39_one_reader.md:51-52`; `67_engine_proposal_revised.md:1495`). No hosted model, ever (`GOALS.md:195`).
   Thinking off (`GOALS.md:208`).
   Two slots of 16,384 tokens, the reader alone on slot 0 (`server.yaml:80-84`).
10. **Replay and goldens**: the three kept recordings pin the reader's request byte for byte (31, 11 and 5 calls).
    A change to `INTERPRET_SYSTEM`, to the request text or to a data key re-stamps them through the `rebless` skill;
    never re-recorded to pass (`77_engine_fault_fixes.md:334-337,395-396`; `CLAUDE.md`). Editing
    `data/replay/interp_cases.yaml` does not move the data hash.
11. **Startup and ratchet checks in this area**: `actions.problems` (`engine/actions.py:262-289`);
    `tools/sim/intent_fields_646_test.py` (every field a kind is told to fill is read by its handler or declared
    unread, and that list only shrinks); `tools/sim/line_patterns_648_test.py` (the census).
12. **Multiplayer, doc 45 section 2** (`45_multiplayer_revised.md:144-160`): the reader's lists are a view for the
    acting character's id; what is saved says whose it is (the question and `recent_inputs` already are per
    character); no state on a module; the second test case is a second character. `LABEL_SPEC.md:40-41`: a label's
    `actor` is "never 'the player'".
13. **Answer field names**: the gateway mends dashes in fields named `text`, `line`, `title`, `speech` and others
    (`docs/measure/65_reader_bench/survey.md:104-105`); a new answer shape should avoid them for copied spans.
14. **No dash in story text**: the clarify line is story text (`Clarify`, `contracts.py:512-528`).
15. **A reader must be able to point at a thing an earlier step of the same line makes**; a grammar built only from
    the codes on a list cannot (`65_infrastructure_research.md:872-873`).
16. **Strict exact-span binding is ruled out by evidence**, though not by a ruling: accept any run of the player's
    own words (after that change 0 of 8 wordings were refused, `64_rebuild_handoff.md:530,572`).
17. **Owner's rulings on what an improvised act is** (`72_engine_plan.md:3749-3755`, item 5): its ruling names the
    change and what it is done to; the engine checks that against the world, sets how hard and how long from its own
    tables, and keeps a lasting fact that records what sustains it and how it ends; no question is asked for an
    ordinary act. Item 9 (`:3765-3767`): "Intent comes later." Item 10 (`:3768-3769`): the new placing is held back
    from play until the safeguard of intent is ready. D9 (`72_engine_plan.md:3814`): "When the reader supplies no
    item, accept only a thing whose complete own name is in that step's own clause. A compound step with no
    attributable clause gets no fallback."

---

## 13. Seams: where a general mechanism attaches with the least rewriting

1. **The `other` row and `ActionIntent`** (`engine/actions.py:186-189`; `llm/contracts.py:470-490`). Growing the
   improvised step is three coordinated edits that the startup check already polices: fields on `ActionIntent`,
   their names in the row's `fills`, a line in `INTERPRET_SYSTEM`'s field notes (`world_prompts.py:23-55`), and
   `on_other` reading them. The grammar follows from the schema with no extra work (`llm/gbnf.py`). The owner's label
   spec already names the fields: `words`, roles `at` and `with`, `how`, `purpose`, `depends_on`
   (`LABEL_SPEC.md:48-73,323`).
2. **A per-line schema with offered codes** is already an established pattern, at least five times over:
   `investigation.contract(schema, observations)` and `road_reading.contract(schema)` wrap the live reader's schema
   (`world.py:5214,5220`); `outcome_reader.contract(refs)` (`llm/outcome_reader.py:81-92`),
   `declaration_graph._request_schema` (`llm/declaration_graph.py:253-263`) and `fight_intent_contract`
   (`contracts.py:1438-1447`) put enums of this scene's handles into the grammar. The cache keys grammars by schema
   fingerprint (`llm/llama.py:90-107`).
3. **The two lists** (`world.py:5108-5172` and `engine/targets.py:66-123`). `Target` already has what an offered
   reference needs: a short code, a kind, a lasting `ref`, a `state` signature and tags (`targets.py:29-37`). If the
   reader's roles were chosen from the same rows, the act would receive references instead of words. Doc 72's
   commitment 2 says this is where one list grows from (`72_engine_plan.md:187,194-205`); `holding.reach` is its
   built half for things (`engine/holding.py:156-180`).
4. **The hand-off** `on_other` -> `act.act(ws, actor_id, words, text)` (`world.py:7356`; `engine/act.py:764`). Three
   callers pass one step of a line as `intent.summary or text`: `on_other`, `rule_on_sought` (`world.py:7362`),
   `forced_talk` (`world.py:5767`); a road option passes the whole line twice (`world.py:4125`). Four tests spy the
   four-argument signature (`77_engine_fault_fixes.md:628`). The step itself is on `ws.step` already (`world.py:3984`),
   so bound roles can ride on the step without a signature change.
5. **`run_step`** (`world.py:3972-4151`) holds the three leaks of section 4.2 in forty lines: the whole line as
   every step's text (`:3976`), `run_checks` ahead of the handler (`:4110`), and the mark after it (`:4138-4139`).
6. **Step words and coverage.** Four coverage checkers exist with different strictness:
   `ActionPlan.prefix_before_overflow` (`contracts.py:705`), `action_occurrences._coverage`
   (`llm/action_occurrences.py:154-181`), `declaration_graph._normalize` (`:420-477`), `outcome_reader.read`
   (`:125-139`). Doc 26 and doc 39 propose that a coverage check replace the audit's model calls
   (`26_approach_review.md:152-154`). Never built, never measured.
7. **The binder's record** `holding.Bound(ref, also, how, refusal)` and `Said` (`engine/holding.py:77-91`) is the
   shape a handler receives under doc 72's commitment 1. Doc 70: "Today's reader can feed the binder with words; the
   one reader later feeds it codes" (`70_engine_map.md:321-324`). `how` is the field where "by code" would go.
8. **Asking instead of guessing**: `ask_next` / `ask_back` and the saved per-character question
   (`world.py:3518-3531`; `audit_actions.py:274-337`; `storage/campaign.py:910-941`) are the one mechanism for an
   `open` reading or a refusal that keeps the line.
9. **The measure**: `data/replay/interp_cases.yaml` with `tools/interp_eval.py --live`, and the label spec's "label
   once, render many" (`LABEL_SPEC.md:20-22,361-390`): a new contract gets a new renderer, not new labels. c248's
   replay with judges is the only instrument that measures harm past the reading; its harness and results are in
   Codex's worktree and not in this checkout `[run: no tool under tools/ names c248 or c250]`.
10. **Training**: adapters load beside the base model and a request names one (`llm/llama.py:135-140`;
    `llm/runtime.py:243-244`); `tools/reader_train.py`, `reader_eval.py`, `reader_run.py` and `tools/LORA.md` exist;
    `KEEP_FULL_LOGS` keeps every call for it (`config.py:76`). Doc 67: nothing collected before a format is frozen is
    used (`67_engine_proposal_revised.md:1499-1502`).

---

## 14. What I could not settle

1. **What the real 12B returns today for the eight example lines** (kind, summary, mark, checks, extra steps). No
   kept record holds them, and the corpus has no case with a `mark`. Section 4.2's readings are mine.
2. **Any live corpus number after 2026-11-24.** f881's window was never given; the corpus has grown from 267 to 326.
3. **The reader studies c242 and c245 and the c248 raw results** are outside git (`.gitignore:84-91`). I have only
   what four kept documents quote.
4. **Doc 74**, cited by `LABEL_SPEC.md:268` and `owner_key_check/answers.md:31` for the `open` readings and the
   routing of "asks", is not in this checkout and has no row in `00_start_here.md`.
5. **Which rule governs a reader change**: doc 39's switch and measure, or D30's no switch (constraint 3). The
   decision record of 2026-12-09 is outside the repository.
6. **How often the candidate cut withholds the right catalogue**, and how often the audit changes a right reading:
   neither is measured anywhere I found.
7. **Whether `c201`'s refusals and the mark path behave the same with the real model's wording**: read and run with
   stand-in answers only.

## 15. From memory, not from the repository

One note in the repository's Claude memory (`reference_real_12b_in_cloud_sessions.md`, saved 2026-12-22) says a real
Gemma 4 12B at the same quantisation can be run on a processor in a cloud session from Docker Hub's catalogue with
llama.cpp build b11963, at about 8 tokens a second read and 1 to 2 written, and that it is not the same bytes as the
game's file. I did not use it. It bears on open question 1.

---

## Not read

In scope and not opened, or opened only in part:

- `llm/observation_reading.py` lines 140 to 518 (the binding of questions and watches; trial, off).
- `llm/contrast_reader.py` lines 80 to 201; `llm/support_reader.py` lines 80 to 321; `llm/route_policy_reader.py`
  lines 60 to 140 (trial readers; heads read).
- `llm/invoice_reader.py`, `llm/offer_selection.py`, `llm/support_axis.py`, `llm/offer_verification.py`
  (reached only by trials; not opened).
- `llm/prompts.py` beyond a search: it holds no interpret text (the reader's prompt is `scenes/world_prompts.py`).
  `llm/gbnf.py` beyond its header (lines 1 to 60).
- `engine/slots.py` and `data/rules/slots.yaml` were read: they fill brackets in authored lines (f836) and are not
  doc 39's slots.
- `tools/interp_corpus.py`, `tools/reading_eval.py`, `tools/reader_eval.py`, `tools/reader_run.py`,
  `tools/action_inference.py`, `tools/reader_train.py`, `tools/live_gate.py`: docstrings only. `tools/interp_eval.py`:
  lines 1 to 45, 181 to 222 and 490 to 511.
- Scene modules that read a line by words and were not opened or only searched: `scenes/party_actions.py`,
  `scenes/mentor_actions.py`, `scenes/quirk_actions.py`, `scenes/trial_actions.py`, `scenes/spell_actions.py`,
  `scenes/exit_actions.py`, `scenes/camp_actions.py`, `scenes/combat_scene.py` (the fight's reader beyond its call
  site), `scenes/markup.py`, `scenes/listening.py`, `engine/addressing.py`, `engine/exits.py`. Their sites are
  counted by the census, not read one by one.
- Trial scene modules not opened: `scenes/compound_routing.py`, `compound_turn.py`, `contract_program.py`,
  `contract_dialogue.py`, `contract_physical.py`, `contract_ruling.py`, `declaration_play.py`, `deed_first.py`,
  `support_inference.py`, `placement_reading.py`, `agreement_reader.py`, `investigation.py`, `typed_market.py`,
  `purchase_declaration.py`, `local_journey.py`, `scoped_journey.py`, `spoken_commitment.py`, `pack_observation.py`,
  `physical_request.py`, `material_declaration.py`, `object_inspection.py`.
- `scenes/world.py`: read in full for `turn` (2899 to 3068), `take_line`, `understand`, `run_step`, `interpret`,
  `on_move`, `on_other`, `execute_deed`, `prepare_step`; the rest (about 5,500 lines) not read. `on_talk` (5832 to
  6195) not read: what a claim or a promise in speech becomes is another reader's area.
- `engine/act.py` beyond lines 730 to 800, 820 to 925, 1140 to 1175 and searches; `engine/act_outcome.py` beyond
  line 140; `engine/act_object_scope.py` beyond line 40; `engine/improv_material.py` not opened. The improvised act
  is another reader's area; I ran it, I did not survey it.
- `engine/holding.py` beyond line 385 (the mover); `engine/markers.py` beyond line 120; `scenes/inventory_actions.py`
  beyond lines 85 to 229; `engine/questions.py` beyond lines 58 to 100 and 232 to 275; `llm/gateway.py` beyond lines
  184 to 333.
- Docs: doc 26 sections 5.2 on; doc 42 beyond its reader rows; doc 61; doc 55; doc 73; doc 72 sections 4 to 6 and 8
  beyond 8.1; doc 64 outside lines 227 to 626; doc 65 outside its sections 1, E, 5.3 to 5.5 and 12 to 14; doc 67
  outside sections 4 and 12 to 13; doc 71 outside lines 60 to 200; doc 45 beyond the head of 2.1;
  `LABEL_SPEC_REVIEW.md`; `R1.md`; `owner_key_check/answers.md` lines 120 to 208; doc 77 lines 43 to 300 and 436 to
  565; `docs/measure/62_trial/*` (quoted through doc 64); `docs/measure/65_engines_blind_read/`; `docs/play/` beyond
  one search.
- Not available in this checkout: `docs:design/29_one_reader_plan.md`, doc 74, `docs:measure/reader_c242/`,
  `helpers_c245/`, `reader_prep_c246/`, `outcomes_c247/`, Codex's `input_c248` and `reader_harm_c250` folders, the
  owner's decision record of 2026-12-09, and the shared thought log.
- Not run: the full suite (another process holds it), any test file, any real model.

Changes
- 2026-12-22 02:08 +0000 | claude fable 5.2 | first writing: the reading survey for the unintended-input design session
