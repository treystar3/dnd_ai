# Survey: saves, world tables, caps, and the multiplayer rules a design must fit (area "storage")

Checkout: `/home/user/dnd_ai`, HEAD `51223b4` (f921). Read-only: nothing in the repository was edited, created or deleted; the
full suite was not run. Three small scripts were run against scratch saves under
`session-scratch/survey/storage_probe/` (section 15), with `MERAVIA_SAVES` and `MERAVIA_LOGS` pointed
there and `python3 -B`, so no bytecode or log reached the tree (`git status --short` was empty before and after).

Marks beside a claim: **[read]** the lines cited were read at this checkout; **[probe N]** the scratch script `probeN.py` showed
it, and **[probe 2.k]** is item k of `probe2.py`'s output (section 15);
**[counted]** a search count, pattern given; **[doc]** a design document says so and the code was not checked beyond what is cited;
**[sibling]** taken from another reader's report in this folder and not re-verified here.

The words UNINTENDED INPUT, HONOR and REMEMBER are used as the task defines them.

---

## 0. The answer on one page

1. **All durable game state is one SQLite file per campaign**, `saves/<name>/campaign.db`, reached only through
   `storage.campaign.CampaignStore`. A new save holds twelve tables at save step 22: `kv`, `places`, `npcs`, `npc_memory`,
   `event_log`, `entities`, `players`, `threads`, `deeds`, `news`, `effects`, `input_outcomes` **[probe 1]**
   (`storage/campaign.py:377-384`, `storage/migrations.py:408-434`). There is no "save" action: every operation of a turn commits
   its writes in one transaction (`scenes/world.py:1839-1940`), so "a save and load" is closing and opening the file.
2. **Storage is not where an UNINTENDED INPUT is lost.** Whatever an operation writes through the store survives a load, rolls
   back whole on failure, and is in the replay's state fingerprint. The gaps are one level up: for several kinds of result there
   is **no record shape to write** (section 8), and several records that are written have **no rule that reads them** or carry a
   clock or a first-in-first-out cap that drops them while they are still true (section 9).
3. **The registry (`entities` table, `core.models.Entity`) is already the generic record store**: `ref, kind, state, place, owner,
   deadline` columns with three indexes, plus JSON `tags, links, data, history` (`storage/campaign.py:229-237`,
   `core/models.py:321-340`). Seventeen kinds use it today; eight have a lifecycle in data, nine (Codex's trial kinds) write rows
   with none (section 2.5). Two of its fields fit this problem by their own comments and are all but unused: `tags` ("a
   condition and the minute it ends, 0: until it is lifted", `core/models.py:337`), which nothing reads or writes, and `deadline`
   ("the minute something happens unless the player acts first", `:334`), which only one trial behind a switch sets
   **[counted, section 2.5]**.
4. **One precedent already does what REMEMBER asks**, on one kind of record: a part of a place keeps
   `data["now"] = {state: until}` over a closed vocabulary in data (`engine/features.py:195-241`,
   `data/rules/features.yaml:108-118`), and `features.obstruction` / `open_now` refuse the way to a part that is `blocked`,
   `barred`, `flooded` or `collapsed` (`engine/features.py:250-270`). `barred` has `hours: 0`: it stands until something undoes
   it. It reaches only parts, and 138 of the 191 authored places have no part until an act's ruling makes one **[probe 3]**
   (`engine/features.py:68-73, 354`; section 8, H1).
5. **Adding a durable record is cheap by three routes and dear by one.** A new registry kind, a new `kv` row or a new pydantic
   field with `exclude_if` needs no migration step and moves no golden's state fingerprint until a recorded input writes it
   **[probe 2]**. A new table named in `statehash.TABLES` moves the fingerprint of every input of every golden even while empty
   **[probe 2d]**, needs a step (23), and trips four pinned tests (section 3).
6. **The save step is 22** (`storage/migrations.py:431-434`). The step number is inside the data hash
   (`storage/statehash.py:237`), and `golden_replay_test` fails while a golden's data hash differs
   (`tools/sim/golden_replay_test.py:31-32`), so any new step, like any change to a game data file, forces a re-stamp of the
   three goldens by the `rebless` process.
7. **Rollback is two mechanisms.** The database: one SQLite transaction per operation, rolled back whole
   (`storage/campaign.py:463-492`) **[probe 2.1]**. Memory: a snapshot the session takes at the start of every operation (the
   campaign's additions to the map, every `_` cache of the scene deep-copied, the declared ROLLED names, the ledger's told marks;
   `engine/session.py:249-303`), then the scene reloads meta, player, fight and people from the rolled-back store
   (`scenes/world.py:2677-2720`). A new store written through `CampaignStore` inside an operation needs nothing more. A new
   in-memory mirror needs a declaration (`engine/actor.py` ATTRS and OPENING, `engine/owned.py` STATE) or one of three tests
   fails (section 5).
8. **Character keys are half done.** Keyed by character id: the `players` table, `act_rulings`, `act_pending`, `fall_warned`,
   `notes_shown`, `talk`, `story`, the open question, `input_outcomes`, a person's `regard`, a memory's `subject`, a deed's
   `actor`, an entity's `owner`. Still one row for the campaign: `combat`, `visitors`, `telling`, `deferred`, the clock, and
   every place fact (`PlaceState`), which is right for a fact of the world and holds no "who knows of it" (section 4).
9. **A generic "fact about X" store would be the seventeenth place a fact can live** (section 6). The most likely fault of a new
   design is not a missing table. It is two stores holding the same fact and parting, which the code already shows once
   (`engine/objects.py:141-154`: a thing's words are also a place mark, reconciled by string equality).
10. **The three goldens hardly exercise this problem.** Of 76 recorded inputs, 3 are `action:other` (the improvised act), none
    writes an `object` entity, and `act_rulings` is touched 3 times **[probe: tally in section 3.4]**. A mechanism on the
    improvised path moves little of what is recorded, and is proven by little of it.

The single most important thing for a designer: **do not design a store, design the reader.** The file, the registry, the
transaction, the fingerprint and the caps machinery are sound and general. What is missing is (a) record shapes for a relation between
two things, for a part of a settled place before any ruling has named it, for coin in the world and for a character's own
promise, and (b) one place where every action asks the stored facts "does anything standing here forbid or change this?".
Today each store has its own reader or none.

---

## 1. What this area does today with an UNINTENDED INPUT

The storage layer has no notion of intended or unintended. It sees writes. The exact path of any typed line, as the store
sees it:

| Step | Where | What the store sees |
|---|---|---|
| 1. The input is admitted | `scenes/world.py:1556-1578` | Only when the input carries a `request_id` (a paired browser) or the contract pilot is on: a receipt row in `input_outcomes`, reserved and started in transactions of their own (`storage/input_outcomes.py:70-76, 86-108`). Ordinary desktop play writes none **[read]**. |
| 2. The line opens | `scenes/world.py:1475-1502`, `:1791-1795` | `begin_line` arms the write fence: from here any `INSERT/UPDATE/DELETE/REPLACE` outside an operation raises `WriteOutsideOperation` (`storage/campaign.py:287-302, 1097-1100`). Disarmed in the input's `finally` (`scenes/world.py:1502`). |
| 3. The line is read | before any operation | The reader's model calls are made with no transaction open and write nothing; the ratchet `tools/sim/prepared_470_test.py:29, 133` names the tasks still called inside a transaction and may only shrink. |
| 4. Each operation | `scenes/world.py:1839-1851` | `store.in_operation()`, then `store.transaction()` (`BEGIN`), then `session.begin_turn(scene)` takes the in-memory snapshot, then the operation record opens with the record's revision (`engine/operation.py:175-185`). |
| 5. The body writes | the handler or `act.apply` | Through the store's ordinary writers only: `save_entity`, `save_place`, `save_npc` (memories become rows there, `storage/campaign.py:1280-1297`), `save_world_state`, `save_act_rulings`, `journal`. There is no writer that is specific to an improvised result. |
| 6. The commit | `scenes/world.py:1887-1921` | `save_talk`, `save_visitors`, `save_fight`, `save_receipt_facts`, `save_player` (which also writes the clock, `storage/campaign.py:798-831`), `telling.save`, then `commit_operation`: the operation's record appended to `kv operations` with the revision bumped, and its held lines to `kv presentation` (`storage/campaign.py:981-1020`). `COMMIT` when the `with` leaves. |
| 7. A failure | `scenes/world.py:1953-1991` | `ROLLBACK` (every table back), then `abandon` → `give_back` → `session.rollback` and reloads (`scenes/world.py:2322-2331, 2677-2720`). |
| 8. After the commit | `scenes/world.py:1946-1952` | Held lines reach the page; `mark_shown` drops the presentation entry in an exempt write outside any operation (`storage/campaign.py:1030-1046`). |

Data shape of the result of an improvised act, as stored: whatever its ruling's changes map to among existing records. From
reading the writers named in other readers' areas and checking the stores they land in:

- a part's state → `entities` row of kind `feature`, `data.now[state] = until` (`engine/features.py:230-236`);
- a loose thing made, broken, hidden, moved → `entities` row of kind `object` (`engine/objects.py:99-123, 274-303`);
- a person moved → the person's `npcs` row (mood), `regard[character]` (trust, `engine/act.py:1385-1391`), or an `npc_memory`
  row of kind `experienced` for a belief (`tools/sim/belief_row_832_test.py:1-9`);
- a thing a ruling makes for the attempt → an `object` row **and** its words appended to `PlaceState.marks`
  (`engine/ruling.py:304-309`, `scenes/world.py:4490-4495`);
- the ruling itself, for reuse → `kv act_rulings[character]` (`engine/act.py:434-448`);
- a ruling that could not be made → `kv act_pending[character]` (`engine/act.py:978-997`);
- what happened, for the page and the next reader → ledger rows inside the operation's record (`engine/operation.py:88-103`).

Nothing else is written for an UNINTENDED INPUT. In particular there is no free-text fact row, no relation row between two
things, and no row on a pack item (section 8).

---

## 2. The inventory of durable state

### 2.1 The file and its tables

`saves/<name>/campaign.db` (`storage/campaign.py:42-43`), WAL journal, `synchronous=FULL` for the playing owner
(`:372-374`), one writer process at a time by a `GameLock` on the folder (`:352-357`). `saves/index.json` and each folder's
`game.json` are a cache and a mark, not state (`storage/saves.py:1-17`). Three backups are kept under `backups/`, taken before a
migration (`storage/campaign.py:208, 426-440`; `storage/migrations.py:463`).

| Table | Columns beside `json` | Model | Owner module | Cap or window | In the fingerprint |
|---|---|---|---|---|---|
| `kv` | `key` PK | per key, section 2.2 | `storage/campaign.py` (every key is named only there **[counted: `\._(kv\|put\|drop\|kv_text)\(` outside storage/ and tools/: 0 hits]**) | per key | yes, less `operations`, `presentation`, `telling` (`storage/statehash.py:35-36`) |
| `places` | `id` PK | `PlaceState` (`storage/campaign.py:63-83`) | many; 58 `save_place` sites **[counted]** | rows: one per place touched, never deleted; fields in 2.4 | yes |
| `npcs` | `id` PK + 14 index columns (`storage/campaign.py:242-253, 165-177`) | `NPC` (`npc/models.py:108-159`) | `npc/`, `engine/regard.py`; 83 `save_npc` sites | rows never deleted (`gone` marks them); no cap on how many people a save holds | yes |
| `npc_memory` | `id, npc_id, day, turn, kind, importance, text, forgotten, subject, source, about, minute, times, state` (`storage/campaign.py:215-220`, `storage/migrations.py:144-153`) | `Memory` (`npc/models.py:17-33`) | `engine/memory.py`; written at `save_npc` | per holder and kind, `data/rules/memory.yaml:16-20` (a townsperson 150 rows in all, a hire 80), lowest importance then oldest out (`storage/campaign.py:1346-1355`); the record carries a window of 24 (`:211, 1363-1379`) | yes |
| `event_log` | `seq, minute, kind, actor, target, text, data, action` (`:221-226`) | dict | `store.journal` (`:1392-1398`) | 6,000 rows, trimmed every 500 inserts (`:209-210, 1400-1406`). "Not event sourcing ... this is the trail" (`:1393`) | yes |
| `entities` | `ref` PK, `kind, state, place, owner, deadline` (`:229-237`) | `Entity` (`core/models.py:321-340`) | `engine/entities.py` and each kind's module; 49 `save_entity` sites | per kind, section 2.5; no cap on the table | yes |
| `players` | `character_id` PK, `place` (`storage/playerstable.py:26`) | `PlayerState` (`storage/campaign.py:86-135`) holding `Character` (`core/models.py:256-317`) | the scene; 177 `save_player` sites | "no cap of its own" (doc 20 f638, `docs/design/20_phase3_plan.md:374-375`) | yes |
| `threads` | `ord` PK, `id, status, place` | dict | `engine/pulse.py`, `events.py`, `matters.py` | running matters: none; finished: 30 **[doc: `20_phase3_plan.md:316-317`]** | yes |
| `deeds` | `ord` PK, `seq, minute, kind, actor, place` | dict | `engine/deeds.py:25-32` | 300 (`data/rules/events.yaml:35`) | yes |
| `news` | `ord` PK, `minute, origin, thread` | dict | `engine/pulse.py` `add_news` | 300 rows, 45 days (`data/rules/pulse.yaml:84-85`) | yes |
| `effects` | `ord` PK, `kind, place, until, thread` | dict | `engine/worldstate.py:32-35` `add_effect` | none of its own: each row has an `until` and is read only while `until > now` (`storage/worldrow.py:35-39`) | yes |
| `input_outcomes` | PK `(character_id, request_id)`, `digest, state, updated, operations` (`storage/input_outcomes.py:10-18`) | dict | `storage/input_outcomes.py` | 64 finished receipts a character, 7 days (`data/rules/budget.yaml:20-21`; `:78-84`) | **no** (`storage/statehash.py:20-33`) **[probe 1]** |

The four world tables are defined once in `storage/worldtables.py:31-39`; a row's `json` is the list item and the only thing
read back, the columns are derived at the write (`:62-73`). `save_world_state(dict)` still means "the stored world is this
dict": it diffs the lists against the tables and always rewrites the row of the other keys (`:174-247`). Four narrow readers each
ask one table: three by an index, the news whole (`:249-269`).

Tables that exist only under a switch that ships off:

| Table | Made when | Evidence |
|---|---|---|
| `action_steps` | the save carries `kv action_contract_version == 1`, written only on a **new** save made with `DND_ACTION_CONTRACT_PILOT=1` | `storage/campaign.py:402-413`, `storage/action_programs.py:26-31`, `config.py:2` |
| `contract_pages` | the same, on the new save only (`CREATE TABLE` without `IF NOT EXISTS`) | `storage/contract_pages.py:7-10`, `storage/campaign.py:402-406` |
| `phone_trial` | a save under a phone trial profile | `ui/gui/phone_profile.py:43-46` |

None of the three has a migration step and none is in `statehash.TABLES`.

### 2.2 The `kv` rows

Every key, from `storage/campaign.py` (enumerated by search of `_put(`, `_kv(`, `_drop(` in storage/).

| Key | Holds | Keyed by character | Cap or window | Lines |
|---|---|---|---|---|
| `campaign` | `CampaignMeta`: name, seed, day, turn, minutes, created, steps, story_steps | no: one clock | fixed size | `:46-60, 514-521` |
| `world_state` | every key of the world but the four lists, with a marker where each list stood | per item inside (2.3) | per key (2.3) | `:603-607`; `storage/worldtables.py:56-59, 183-192` |
| `dungeons`, `arcs`, `discoveries`, `legendaries` | lists and dicts of the campaign | no | discoveries: 40 in all, 3 a place, refused past it (`data/rules/explore.yaml:20`, `engine/discovery.py:38-42`); others not checked here | `:609-657, 1121-1130` |
| `act_rulings` | each character's kept rulings | **yes** (dict by id) | 64 a character, dropped after 60 days unused (`data/rules/act.yaml:8-10`, `engine/act.py:434-448`) | `:623-628` |
| `act_pending` | each character's acts waiting for a ruling | **yes** | 3 (`data/rules/act.yaml:105-106`, `engine/act.py:994-996`) | `:630-635` |
| `fall_warned`, `notes_shown` | by character id | **yes** | one place each; bounded by the notes table | `:637-649` |
| `invitations`, `quarry_evidence` | Codex c122, c121 | not read here | not read here | `:659-672` |
| `talk`, `story` | the conversation under way; the last six passages | **yes**, by slot: `talk:<slot>` for any character but the first (`:1166-1169`) **[probe 2.4]** | story: 6 (`scenes/world.py:395`) | `:861-870, 1171-1183` |
| `question`, `pending_question:<who>` | the question the world waits on | **yes** | one each | `:910-941` |
| `visitors` | who came looking | **no**: one list, rows carry a place | until their hour | `:873-881` |
| `combat` | the one fight | **no** | one | `:1132-1139` |
| `telling` | what the checks remember of the telling | **no**; not state | capped per name (`engine/telling.py:6`) | `:885-898` |
| `deferred` | optional calls put off | no | 3 story lines (`data/rules/budget.yaml:22`) | `:945-954` |
| `operations` | `{revision, ops}`: the record of what committed; each op names its `actor` | per op | 200 ops (`data/rules/budget.yaml:19`; `:1000-1002`); not state | `:956-1020` |
| `presentation` | lines of operations not yet shown | per op (`actor`) | emptied as shown; not state | `:1004-1017, 1030-1046` |
| `notice:<key>` | told once at the next load | no | dropped when taken | `:1141-1151` |
| `object_incarnation` | a counter | no | one number | `:542-550` |
| `action_contract_version`, `action_contract_discovery` | the pilot's marks | no | fixed | `:402-410` |

### 2.3 The world row's other keys

From a new world (`engine/pulse.py:35-36`) and the goldens' start saves **[probe: read-only open of `data/replay/sessions/*/start.db`]**:
`last, history, cooldowns, campaign, spawns, camps, vacancies, player_events, cataclysms, cataclysm_end, drift_last,
moments_seen`, plus keys added in play: `seq` (`engine/deeds.py:17-22`), `doors`, `door_log` (`engine/matters.py:43, 71, 241-246`),
`road_marks` (`engine/pulse.py:888`), `landmarks` (`scenes/road_actions.py:553-556`), `situation_people`, `parts_ended`
(`engine/situation_parts.py:56, 1742`). Caps checked at startup for the lists that have one: `history` 200
(`data/rules/pulse.yaml:79`), deeds, news (`engine/data_check.py:1324-1338`). **`spawns` has no cap**: doc 20 measured it
growing from 4 KB to 16 KB over 1,000 days and left it for the owner (`docs/design/20_phase3_plan.md:339-341`); I found no trim
other than the removal of one thread's spawns when it ends (`engine/events.py:1069`).

The row is read and written whole: 88 `load_world_state` and 46 `save_world_state` sites in the game's code **[counted]**. Over
the three goldens the whole world is composed 840 times (`docs/design/20_phase3_plan.md:514-516`). A copy held across another
write and saved over it is the fault the stale-save detector exists for (`storage/worldrow.py:8-11, 76-84`; its RECORDED list is
empty, `tools/sim/worldstate_589_test.py:101-104`).

### 2.4 The models, and what each can hold of a fact

**`PlaceState`** (`storage/campaign.py:63-83`), one JSON row per place, loaded and saved whole (101 `load_place`, 58
`save_place` sites **[counted]**).

| Field | Shape | Cap or window | A later action bound by it? |
|---|---|---|---|
| `marks` | `list[str]`: "lasting changes the player made here" (`:71`) | newest 12, first in first out (`scenes/world.py:4490-4495`; also `engine/events.py:699, 1238`, `engine/stakes.py:185`, `engine/pulse.py:885`) | **no**: three narrator requests read it as words (`scenes/world.py:507, 537, 4814`); `engine/objects.py:157-160` reads it so a thing is not told twice |
| `memory` | typed rows `{kind, subjects, minute, keep_until, text, mark}` | per kind a term in days and a cap; at its term a row goes and may leave one mark (`engine/town_memory.py:52-65`) | no: given to speakers |
| `ground` | `{item, minute}` | **3 days**, then the item is gone (`data/rules/inventory.yaml:5`, `engine/inventory.py:740-744`) | yes while it lasts: it can be picked up |
| `hidden` | `{name, description, worth, taken}`: "story objects the player went looking for here" (`:76`) | none found | read by the steal path (`scenes/law_actions.py:61-73`); written only when the player goes looking, never when the player hides something |
| `locks` | `{id, name, quality, owner, state, jam, change_day}` | 3 a place (`data/rules/law.yaml:58`, `scenes/law_actions.py:250`) | yes (the lock path) |
| `bodies` | the fallen | 12 a place, 6 days (`data/rules/field.yaml:288-289`, `engine/field.py:57-62`) | yes |
| `carcasses` | creatures not yet skinned | by their own rule (`scenes/work_actions.py:332, 366`), not read here | yes |
| `chalk_doors` | Codex c119 | 48, 15 minutes (`data/rules/features.yaml:124-126`) | yes |
| `board`, `roster`, `residents`, `extra_roles`, `moment*` | the place's people and work | by their own rules | yes |

**`PlayerState`** (`storage/campaign.py:86-135`) and **`Character`** (`core/models.py:256-317`): one row per character. What a
character owns that an UNINTENDED INPUT could touch: `inventory`, `equipment`, `stash` ("the item box, reachable from any place
with storage", `:95`, so not a place), `key_items` (story objects, `core/models.py:214-223`), `coins` (**one integer**,
`core/models.py:298`), `companions`, `party`, `owned`, `public_persona` (one name and one disguise, `:92`), `carried` (facts no
passage told yet, f875, `:135`), `capabilities`. `Item` (`core/models.py:185-206`) has fields for what the forge and the
enchanter do and **no field for a condition, a mark or a place it was put**.

**`NPC`** (`npc/models.py:108-159`) with **`Regard`** by character id (`:42-63`, at most 16 characters a person and 12 trust
moves, `data/rules/regard.yaml:6-7`) and **`Memory`** rows. `said` and `heard` (`:154-155`) are single lists, "their last few
replies to the player".

**`Entity`** (`core/models.py:321-340`): section 2.5.

A field added to a model with a default needs no step ("a default on a pydantic field covers a field that is merely new",
`storage/migrations.py:8-9`). Whether it moves the goldens depends on `exclude_if`: section 3.

### 2.5 The registry and its kinds

`save_entity` writes any `Entity` (`storage/campaign.py:531-540`); it checks no lifecycle **[probe 2b: a row of kind `fact`
was accepted]**. The lifecycle is enforced only by `entities.begin`, `move`, `transition` (`engine/entities.py:178-208`), which
also keep the last 12 moves in `history` (`:28, 208`) and publish `StateChanged` on the bus (`:225-227`).

Kinds with a lifecycle in `data/rules/lifecycles.yaml:8-83`:

| Kind | States | Cap or end | Binding reader |
|---|---|---|---|
| `hire` | with, dead, departed | final rows kept (the fallen are remembered) | yes |
| `feature` | unseen, known, explored, changed, gone; and `data.now` | 9 parts a place (`data/rules/features.yaml:93`) | **yes**: `open_now` (`engine/features.py:265-270`) |
| `captive` | escorted, held, ... | 3 escorted at once (`lifecycles.yaml:33`) | yes |
| `goes_along` | along, waiting, parted | | yes |
| `stock` | held, sold_out, lost, released | ends with its situation | yes |
| `offer`, `obligation` | offered/taken/released/withdrawn; active/fulfilled/broken/released | **open ones never end by age** (owner, 2026-11-03, GOALS.md decisions; `lifecycles.yaml:50-52`); `open_cap` per family (`data/rules/obligations.yaml:8-72`); final rows deleted after 30 days (`:81`, `engine/obligations.py:171-185`) | yes, per family |
| `object` | here, carried, hidden, broken, destroyed, gone | 12 unowned a place, 4 carried a character, gone after 30 days untouched (`data/rules/objects.yaml:18-20`, `engine/objects.py:202-204, 239-244, 306-318`); row deleted at `destroyed` or `gone` (`:295-300`) | here/carried/broken yes; `hidden` is listed only by the trim and by the markers trial (`engine/objects.py:309`, `engine/markers.py:169, 183`), whose switch ships false (`data/rules/objects.yaml:21`) |

Nine kinds written with no lifecycle (Codex trial features; `entities.final(e)` would raise `KeyError` on them,
`engine/entities.py:211-212`): `shared_support`, `support_bank`, `support_carrier` (`engine/shared_support.py:118-171`),
`placement_pilot` (`engine/physical_placement.py:122`), `folio_material`, `folio_kit`, `closure_fixture`
(`engine/folio_seal.py:93-115`), `ferry`, `ferry_order` (`engine/ferry_order.py:124, 297`). A sweep over "every entity" must
tolerate them. Found by listing every `Entity(` and `entities.begin(` call in engine, scenes, services, npc, llm and character
**[counted: 19 creating sites]**. Three of those sites also make rows of a lifecycle kind directly, past `entities.begin`: an `offer`
(`engine/purchase_writes.py:434`), an `object` (`engine/folio_seal.py:57`), and a `feature` or an `object`
(`engine/physical_placement.py:132`).

Two unused generic fields **[counted]**:
- `Entity.tags: dict[str, int]` (`core/models.py:337`). Search `Entity\([^)]*tags=|begin\([^)]*tags=|\.tags\[|\.tags\.(get|items|pop|update|setdefault)`
  over engine, scenes, services, npc, storage, core, llm, character: the only hits are battlefield edges in
  `engine/spellcraft.py:585-957`, a different object. Features and objects keep a list of words under `data["tags"]` instead
  (`engine/objects.py:111`, `engine/features.py:483`).
- `Entity.deadline` and its column. Search `\.deadline\b|deadline=` over engine, scenes, services, storage and core: on a
  registry row it is written by `transition`, which clears it to 0 on a final state (`engine/entities.py:207`), and by the
  ferry trial, which sets a hold's end on its own `ferry_order` rows and compares it with the clock
  (`engine/ferry_order.py:184, 195, 306`; a Codex kind with no lifecycle, reached only with `DND_DECLARATION_READING` set,
  `config.py:6`). No kind made by `entities.begin` sets one, no query filters on the column (`find_entities` takes kind, state,
  owner and place, `storage/campaign.py:563-577`), and nothing sweeps the registry for deadlines that have passed.

### 2.6 What is state but not in the file

| What | Where it lives | Survives a load by | Evidence |
|---|---|---|---|
| The campaign's own places, roads and ways | memory: `CampaignWorld._own_places`, `_own_roads`, `_links` (`world/campaign.py:36-38`) | being rebuilt at every open from saved sources: each character's homes and road stop, `shared_road`, `kv discoveries`, `kv dungeons` (`scenes/world.py:1094-1110`) | a place added to the map by any other route is gone at the next open |
| The scene's own names | `scene.__dict__` and the turn context | each name declared: IN_SAVE, REMADE, FORGOTTEN or OWED (`engine/actor.py:183-248`) | six rows are OWED, lost at a close today: `craft_boost`, `_appeared`, `_errand`, `rank_options learn_options learn_request`, `recently_fled`, `last_social` (`:240-247`) |
| Module state | declared in `engine/owned.py:86-190` | never; the session resets it at open and close (`engine/session.py:74-83`) | `tools/sim/owned_state_633_test.py` fails on an undeclared written module name |
| The authored world | `data/world/*.yaml`, parsed once (`world/loader.py:530-531`), never changed (`world/campaign.py:9-16`) | it is data | 191 places, 1 with authored parts, 138 settled **[probe 3]** |

---

## 3. How a new kind of durable record is added, and what it costs in goldens

### 3.1 How the goldens see state

Three kept recordings, `data/replay/sessions/stub_short`, `stub_party`, `stub_fight`, each with `start.db` at step 22 **[probe:
read-only open]**. After every input the replay compares `statehash.digest(store)["all"]` with the recorded one
(`tools/rerun.py:446-450`), then outcomes, operations, presented entries and shown words (`:451-465`). `digest` hashes each
table named in `statehash.TABLES` and then the list of those hashes (`storage/statehash.py:73-78`). `dump` yields an entry for
every table in `TABLES` whether it exists or not (`:47-66`).

`golden_replay_test` also fails when the replay prints "data hash differs" (`tools/sim/golden_replay_test.py:31-32`;
`tools/rerun.py:379-382`). The data hash covers every file under `data/` except `replay`, `measured`, `runtime`, `tools`
(`storage/statehash.py:186-199`), the model's name and `migrations.CURRENT` (`:237`). Strings that `data/rules/wording.yaml`
lists are hashed apart and "held to nothing" (`:212-248`).

### 3.2 Five routes, measured

| Route | Schema | Step | Data hash | Goldens' state fingerprint | Fixed pins to change |
|---|---|---|---|---|---|
| **A. A new registry kind** (an entry in `lifecycles.yaml`, rows through `entities.begin`) | none | none | moves (a data file) | **unmoved until a recorded input writes one**; then only `entities` and `all` **[probe 2b]** | none |
| **B. A new `kv` row** (a `load_x`/`save_x` pair) | none | none | unmoved | unmoved until written; then `kv` and `all` **[probe 2a]** | `operation_record_462_test.py:174` if declared not-state |
| **C. A new model field with `exclude_if`** | none | none | unmoved | unmoved while the field is empty **[probe 2.3]** | none |
| **C'. A new model field with a plain default** | none | none | unmoved | every row of that model changes at its next save, so each golden parts at its first input that saves one (as f639's count did: `docs/design/20_phase3_plan.md:423-426`) | re-record |
| **D. A new table, in `statehash.TABLES`** | yes | yes (23) | moves | **`all` moves on every input even while the table is empty [probe 2d]** | `posting_title_867_test.py:123` (`CURRENT == 22`); `isolation_456_test.py:124-125`, `operation_record_462_test.py:172`, `tables_live_640_test.py:107` (the exact table list) |
| **E. A new table, not in `TABLES`** (as `input_outcomes`) | yes | optional | unmoved without a step | unmoved **[probe 2c]**, and the replay then never checks it | none; contradicts `statehash.py:8-10` ("everything else is in") |

Precedents, by route: A: `feature` (f394), `stock` (f545), `object` (f592), `goes_along` (f852), none with a step; the only
registry step is v9, which made the table (`storage/migrations.py:136-141`). B: `question` (f460), `operations` (f462), `deferred`
(f469), `talk` (f485), `act_rulings` (f594), `act_pending` (f596), `fall_warned` (f623), `visitors` (f759), `telling` (f761),
`notes_shown` (f851): ten rows, no step for any. C: `PlaceState.chalk_doors`, `workshop_offcut_born`; `PlayerState.carried`,
`quarry_ref`, `mercy_ref`, `public_persona`, `deed_arrival` (`storage/campaign.py:64, 66, 90-92, 103, 135`); `NPC.possessions`
and three more (`npc/models.py:147-149, 159`); `Regard` drops two fields by a serializer (`:65-72`). 26 uses of `exclude_if` in
the game's code **[counted]**. D: v17 (the five tables, f640) is the one case of new tables entering `TABLES`. E: v21 added
`input_outcomes` and kept it out.

`Entity` has no `exclude_if` at all: every field is written on every row **[probe 2.3]**, so a new `Entity` field with a plain
default changes every entity row a golden saves.

Under every route a cap or a switch put in a data file moves the data hash, and so asks for a re-stamp: the "unmoved" cells
of the data hash column hold only for a change that touches no file under `data/`.

### 3.3 The checklist for route D (the dear one), from how v17 and v21 were done

1. A module in `storage/` with its DDL and an `install(store)`; called from the fresh-save path
   (`storage/campaign.py:377-384`) **and** from a new step (`storage/migrations.py:368-369` is the pattern). A fresh save's
   tables and indexes must equal a migrated one's (`tools/sim/tables_live_640_test.py:5-6`).
2. Every table needs a primary key: the material-write observer raises `ValueError("material record needs a stable key")` on one
   without (`storage/material_writes.py:19-21`). It is built only when a watched operation runs (`scenes/world.py:1820-1839`),
   so the fault would appear late.
3. The step appended to `MIGRATIONS`; `CURRENT` follows (`storage/migrations.py:408-434`). A step runs in its own transaction
   with the version, after a backup (`:463-468`); a failure refuses the save with the steps before it standing (`:446-451`,
   `storage/campaign.py:418-420`).
4. `statehash.TABLES` (`storage/statehash.py:20-33`), and the three pins of its exact contents.
5. `storage/invariants.py` gains a `problems(store)` for the table, as the world tables and the players table have
   (`storage/worldtables.py:96-125`, `storage/playerstable.py:134-151`, called at `storage/invariants.py:105-107`).
6. A cap in data with a startup check, as `engine/data_check.py:1324-1338` holds the world lists' caps, and a long-run test
   that the table stays within it (`tools/sim/worldtables_caps_637_test.py:1-10` is the pattern: 1,000 days, rows written per
   save flat).
7. The proof before any re-record: a view of the state as the older step held it, registered in `statehash.VIEWS`
   (`storage/statehash.py:81-102`), and `tools/rerun.py --as-schema N` replaying the old recordings whole
   (`tools/rerun.py:368-378, 446`; done for v17: 41 of 41, 15 of 15, 27 of 27, `docs/design/20_phase3_plan.md:460-463`).
8. Then one re-record of the three goldens by `rebless` (`.claude/skills/rebless/SKILL.md`), which records again with the
   stand-in model, never a live one (`tools/rerun.py:744-775, 355`), and the fight fixtures' headers.
9. `storage/saves.py summary` if the home page must read it (`:159-201`); `export_json` (`storage/campaign.py:1492-1513`).

### 3.4 What the goldens hold of this problem

Tally of the three `turns.jsonl` and `inputs.jsonl` **[probe: a read-only script, section 15]**: 76 recorded inputs (41, 15, 20,
the closing `quit` of each among them). Operation kinds: `action:other` (the improvised act) 3, all in `stub_short`.
`kv act_rulings` changed on 3 inputs. Entities added: 9 `feature`, 1 `stock`, 3 `obl`, 1 `hire`, 3 `captive`; **no `object`**.
`effects` changed on 3 inputs, `threads` on 2. Doc 13 said the same of an earlier set: "The goldens are thin for world state"
(`docs/design/13_foundations_design.md:172`). Consequence: a mechanism reached only through `action:other` can move at most
`stub_short` from its first improvised input on (the stand-in bot then "plays another story from there", as after f639,
`docs/design/20_phase3_plan.md:471-473`), and the goldens cannot prove it. Its proof needs its own script, as the world tables
had the world script.

Re-stamps are routine: `stub_short/meta.json` was written again by at least eight commits between 2026-12-06 and 2026-12-11
(`git log -- data/replay/sessions/stub_short/meta.json`: f881, f882, f875, f878, f879, f900, c269 and a merge).

---

## 4. Which stores are keyed by character id, and which still assume one player

The first character's id is the default of `Character.id`, `"player"` (`core/models.py:257`; `storage/playerstable.py:21`).

**Keyed by character id today**

| Store | How | Evidence |
|---|---|---|
| `players` | one row per id; `load_player(who)`, `save_player(player, who)`; a contextvar picks the slot for calls with no id | `storage/campaign.py:338, 682-696, 749-751, 798-831` **[probe 2.4]** |
| `act_rulings`, `act_pending`, `fall_warned`, `notes_shown` | dict by id | `:623-649` |
| `talk`, `story` | `<name>:<slot>` for any slot but the first | `:1166-1169` |
| the open question | `pending_question:<who>`, with the old single `question` row read as the first character's | `:910-941` |
| `input_outcomes`, `action_steps`, `contract_pages` | a column | section 2.1 |
| a person's view of a character | `NPC.regard[id]`, `possession_givers`, `recognized_personas` | `npc/models.py:148-159` |
| what a person remembers | `Memory.subject` an id; `state` `told:<ids>` | `npc/models.py:27, 32` |
| a deed | `by`, mirrored in the `actor` column (a deed that names nobody is the first character's) | `storage/worldtables.py:27, 33, 72` |
| a registry row | `owner`, and for an offer `data.with` | `engine/obligations.py:44-46` |
| a ledger row | `of`, at 28 sites, every coin row among them **[doc: S07 section 6, not recounted]** | `engine/purse.py:164` |
| an operation and its unshown lines | `actor` | `engine/operation.py:45, 101`; `storage/campaign.py:1007-1008` |
| the journal | `actor`, `target` columns | `storage/campaign.py:221-226` |

**Still one for the campaign, or reading "the" player**

| Store or reader | What it assumes | Evidence |
|---|---|---|
| the clock | one `minutes`, one `day`, written with every `save_player` | `storage/campaign.py:46-54, 829`; `engine/actor.py:271-291`. The owner's rule is that the place keeps the clock (GOALS.md decisions, 2026-11-12) |
| `kv combat` | one fight a campaign | `storage/campaign.py:1132-1139` |
| `kv visitors` | one list; a scene elsewhere would save another's visitors away **[doc: 45 rule 3 "Why"]** | `:873-881` |
| `kv telling`, `kv deferred` | one each | `:885-898, 945-954` |
| `NPC.said`, `NPC.heard` | one list a person | `npc/models.py:154-155` |
| `NPCRow.label`, the index columns | the aggregate over every character | `storage/campaign.py:158-177` |
| `PlaceState` | no character anywhere: `marks`, `hidden[].taken`, `locks`, `ground` are the place's | `:63-83` |
| `Memory.subject` default, `Entity.owner` comment | `"player"` | `npc/models.py:27`; `core/models.py:336` |
| `scene.player_of(id)` | raises for any id but the scene's own | `scenes/world.py:237-242` |
| `saves.summary`, `validate_campaign`'s party checks, `export_json` | read the first or the bound slot only | `storage/saves.py:175-178`; `storage/invariants.py:112-149`; `storage/campaign.py:1495` |
| `entities.identity` | `ref == "player"` reads `ws.player` | `engine/entities.py:59-61` |

Not built: "who has seen or learned of a thing". Doc 05's step 7, `seen_by` per character on an entity, is unbuilt
(`docs/design/05_world_objects_design.md:133-135, 144`; `docs/design/00_start_here.md` row 05; search `seen_by` in engine,
scenes, storage, core, npc: 0 hits **[counted]**). Rule 4 of doc 45 asks for exactly that shape for any new record of knowledge.

Since doc 45 and survey S07 were written the code gained guest scenes: one `WorldScene` per character over one session, store
and world, each guest with its own turn context, registers, caches and dice (`engine/session.py:135-170`,
`engine/actor.py:392-396`). The game itself still builds one scene **[doc: S07 section 0]**.

---

## 5. How a failed operation restores each store

| Store | Restored by | Declared or snapshot | Evidence |
|---|---|---|---|
| every table of the file | SQLite `ROLLBACK` of the operation's one transaction | neither: it is the transaction | `storage/campaign.py:463-492`; **[probe 2.1]**: a transaction that wrote places, entities, npc_memory, the four world tables, the journal, three kv rows and the player, then raised, left `statehash.dump` equal |
| `store.meta` (the clock in memory) | `store.reload_meta()` after the rollback; the open input's counts are then put back by hand | by hand | `scenes/world.py:2694-2696`; **[probe 2.1]**: the `ROLLBACK` alone leaves `meta.minutes` advanced |
| the acting character's record in memory | `self.player = self.store.load_player()` | reread | `scenes/world.py:2703`; the row version a speculative save took is given back at `ROLLBACK` (`storage/campaign.py:481-483`) |
| the fight, the people here | reread from their rows | reread (ATTRS `SAVED`) | `scenes/world.py:2705-2715`; `engine/actor.py:158-159` |
| the campaign's additions to the map | `world.restore(snapshot)` | **snapshot**, taken at every operation's start | `world/campaign.py:174-189`; `engine/session.py:275, 294` |
| every `_` name on the scene | deleted and put back from a deep copy | **snapshot**, automatic for any `_` name | `engine/session.py:258-264, 295-297` |
| the scene's other names | put back from a copy if declared ROLLED, else left | **declared** | `engine/actor.py:136-166`; `engine/session.py:267-273, 298-303`; `tools/sim/rollback_declared_720_test.py:1-10` holds every name the scene sets to a declaration |
| the turn's fields | the same, by FIELDS | **declared** | `engine/actor.py:82-118` |
| the ledger's rows, and which were told | `ledger.rollback_op(op.id)`, `ledger.untell` | by the operation's id | `engine/session.py:282-293` |
| the event bus's recent events, `store._later` | put back only when the operation was watched for material writes | by hand | `scenes/world.py:2684-2688` |
| `input_outcomes` reserve, start, finish | **not rolled back**, by design: each is its own transaction outside the operation; only `progress` is inside | separate | `storage/input_outcomes.py:70-76, 110-128`; **[probe 2.5]** |
| `presentation` after a commit (`mark_shown`) | not part of any operation | exempt write | `storage/campaign.py:1030-1046` |
| `store._writes` | never; it only counts up, to tell a void operation | none | `storage/campaign.py:301, 333` |

What a new record needs, by where it is kept:
- in the file, written inside an operation through `CampaignStore`: nothing;
- mirrored on the scene under a `_` name: it is deep-copied at **every** operation's start (`engine/session.py:259-264`), a cost
  that grows with the mirror, and it needs a row in OPENING (`tools/sim/reopen_declared_751_test.py`);
- mirrored on the scene under a public name: a row in ATTRS and in OPENING;
- on a module: a row in `engine/owned.py`, and rule 5 of doc 45 says not to.

`TableWorld` keeps nothing between calls so that a rollback cannot leave it stale (`storage/worldtables.py:9-11`). That is the
pattern to copy.

---

## 6. What a generic "fact about X" store would collide with or duplicate

Every place a fact about a person, thing or place can already live. "Binds" means a rule branches on it.

| # | Store | Shape | Binds a later action | Collision for a new fact store |
|---|---|---|---|---|
| 1 | `PlaceState.marks` | strings, newest 12 | no | the same words as a free-text fact; a thing a ruling makes is written here as well as in #4 (`engine/ruling.py:304-309`) |
| 2 | `PlaceState.memory` | typed, a term, then one mark | no | "what the town remembers" |
| 3 | `entities` `feature` `data.now` | `{state: until}`; a vocabulary of 10 words, 8 of them kept | **yes for the 4 that shut a way** | the only state-with-expiry map that binds; it is per part |
| 4 | `entities` `object` | state + `data.what/tags/part/mark/condition` | partly | a thing's condition; its `mark` is also written into #1 and must be taken out again by string equality (`engine/objects.py:141-154`) |
| 5 | `effects` rows | `kind, place, until, value/text, cause, thread` | yes for `prices`, `danger`, `closed`; a closure whose `cause` is `improvised` is skipped by both readers that shut a way (`engine/pulse.py:99-108`), and no writer of such a closure is left at HEAD (12 `add_effect` sites **[counted]**, none writes it) | a timed fact at a whole place; cannot say "until undone" (read only while `until > now`, `storage/worldrow.py:38`) |
| 6 | `npc_memory` | typed rows by holder | first-hand kinds yes; **claims never**: `told, heard, said, promise_heard` are read by no rule, held by a fence (`engine/memory.py:15`; `tools/sim/claims_482_test.py:95-114`) | "the smith was promised", "the innkeeper was told" |
| 7 | `NPC.regard[id]` | trust, met, `knows_as`, ... | yes | who a person takes a character to be (a name only) |
| 8 | `entities` `offer`/`obligation` | a family, terms, a lifecycle | yes | what is owed; no family is a character's own promise to a person (`data/rules/obligations.yaml:10-72`) |
| 9 | `Entity.tags`, `Entity.deadline` | declared; `tags` unused, `deadline` used by one trial behind a switch | no | the generic fields a fact store would reinvent |
| 10 | `PlayerState.carried` | `{id, say, town, coin, visible_to}` | no: for the narrator | "a fact no passage told yet" |
| 11 | `kv act_rulings` | a ruling with all it read | yes, for the same act typed again in the same scene | the ruling that produced a fact |
| 12 | `deeds`, `news`, `event_log` | what was done; who heard; the trail | deeds and news yes; the journal no | "the player did X" |
| 13 | a thread's `parts[]` | beliefs and stances by character, changes | yes, inside one situation | a fact about a person who is part of a situation |
| 14 | ledger rows in `kv operations` | per operation, 200 ops | read by the next reader and narrator | "what the turn did" |
| 15 | `PlayerState.owned`, `public_persona`, `Character.key_items`, `companions` | by character | yes | what is someone's; a disguise; a named animal |
| 16 | Codex's trial records | `physical_item`, `physical_support`, `placement` inside entity `data`; `closure_fixture` entities; `action_steps` | only with their switches on | a position or relation between two things |

Two rules that follow from the table:
- A fact that binds must have **one** home. Where the place's words (#1) repeat a thing's record (#4) the code already carries
  the cost of keeping two in step.
- The checkers that enumerate holders must learn any new holder: `tools/turn_items.py:66-110` lists every saved holder of an
  item (each character's pack, worn gear, stash, commissions and keys; each place's ground; each person's possessions and stock;
  `support_carrier`, `object` and `stock` entities) and fails a test input that leaves a duplicate; `CampaignStore.item_uid_held`
  reads packs, worn gear, stashes and grounds only (`storage/campaign.py:707-724`); `tools/turn_purse.py` checks purses against
  receipts (called at `tools/turn_state.py:59-60, 88-90`; the file itself was not read). These run around every input of a test
  script that imports `simlib` (`simlib.py:40-41` sets `MERAVIA_CHECK_TURNS`; `storage/campaign.py:315-319`) and strictly in
  every replay (`tools/rerun.py:434-435`).

---

## 7. The save step today, and how migrations are tested

- **Step 22.** `MIGRATIONS[-1]` is `(22, "Maren's posting ... lose the old '(with her name)' from their title", _v22_posting_title)`
  (`storage/migrations.py:431`), `CURRENT = MIGRATIONS[-1][0]` (`:434`) **[probe 1: a new save reports version 22]**.
  `docs/design/00_start_here.md:30` says the same.
- **How a save is brought forward.** `open_or_create` → `migrations.run`: a save below 17 is first read from its old rows
  (`in_rows`, `:438-443`); a backup named for the old version (`:463`); each step and its version in one transaction
  (`:464-471`). A save from a newer build is refused (`storage/campaign.py:385-389`); a failed step refuses the save with a line
  the owner is still to word (`:193-195, 418-420`).
- **The tests**, one or more per step, each making an old save and opening it: `rename_meravia_test` (v4), `rename_lethoria_test`
  (v5), `know_again_test` and `playthrough3b_test` (v7, v8), `memory_rows_test` (v2), `memory_rows_478_test` (v10),
  `hire_rows_479_test` (v11), `regard_480_test` (v12), `obligations_481_test` (v13), `circumstances_483b_test` (v14),
  `status_507_test` (v15), `situation_ruling_547_test` (v16), `worldtables_637_test`, `players_638_test`,
  `tables_live_640_test` (v17), `mentor_addressed_840_test` (v18), `approach_859_test` (v19), `signed_862_test` (v20),
  `input_outcome_c138_test.py:522-544` (v21: a save set back to 20 has no such table, opens above 20, and its digest is as
  before), `posting_title_867_test` (v22). Found by `grep -ln "migrations\." tools/sim` (31 files) and a search for
  `user_version`; I read the heads of six, not the bodies of all.
- **The general ones.** `safety_test.py:52-70`: a too-new save refused, a backup first, the step's DDL through the store, three
  backups kept. `old_player_row_747_test.py:1-10`: a step that fails leaves the save at the last step that stood.
  `old_layout_744_test`: the file layout from before the database is refused. `datahash_content_572_test.py:37-42`: the step
  number is in the data hash.
- **The fixtures.** `data/replay/saves_v16/` keeps four saves at step 16 (`README.md`), and `tools/sim/rows_v16.py` lowers a
  live store to 16 for a test (`:55-69`). There is no kept fixture at any other step: a save "of step N" is made in the test by
  setting the version and writing old-shaped rows.
- **Not tested, as far as I found:** nothing opens a save of every step from 1 to 22 in sequence on real old files; the only
  kept old saves are the four at step 16.

---

## 8. HONOR gaps in this area

Each is a kind of result that a right ruling could not commit, because no record shape exists. Evidence is the model or the
data that would have to hold it.

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | **A settled place has no parts until a ruling makes one.** A door, a table, a floorboard, a candle, an alley in a town or a building has no record a state could be kept on, unless an earlier act's ruling named it as a need. | `features.grows_here` is false for a town and every building in one (`engine/features.py:68-73`); **[probe 3]**: 191 authored places, 138 settled, 0 of them grow parts, 1 place in all has authored parts. Where nothing grows, four of the five sources of parts are shut: the first visit's templates (`engine/features.py:354`), growth and going deeper (`scenes/part_actions.py:719-726, 858`), and the narrator's passage (`scenes/part_actions.py:1084-1088`). The one open source is a ruling's `needs` (`engine/ruling.py:276-296` → `features.adopt`, which checks only the budget of 9 a place and 3 an hour, `engine/features.py:381-387, 413-421`); a part so made can then be walked to by name (`scenes/world.py:5540`). Doc 05 step 3 (parts of settled places) is unbuilt (`docs/design/00_start_here.md` row 05; `docs/design/20_phase3_plan.md:560, 569-573`). | high |
| H2 | **No relation between two things can be stored in shipped play.** "The staff holds the doors", "the rope is tied across the alley". | `Entity.links` is `dict[str, str]` "its other records: npc, fighter, creature, corpse_of" (`core/models.py:338`); the only thing-to-thing link is `data.placement.anchor` (`engine/objects.py:321-330`), written by the markers trial, whose switch ships false (`data/rules/objects.yaml:21`). | high |
| H3 | **Coin cannot be anywhere but a purse.** "I hide my purse under the loose floorboard." | `Character.coins` is one integer (`core/models.py:298`); every move goes through `purse.move` with a `why` from a closed list that has no way to set coin down (`data/rules/purse.yaml:42-58`; `docs/design/38_one_purse.md`); the take path answers "There's no coin lying here. Any worth taking is already in your purse" (`scenes/inventory_actions.py:872-873`), and the drop path chooses only among pack lots and loose things carried (`:808-832`); doc 38: "NPCs' purses are not modelled ... coin paid to a person is not added anywhere". | medium |
| H4 | **A character's own promise has no record with force.** "I promise the smith ten ore by week's end." | The obligation families are agreement, shop_quote, deal, work, request, contract, commitment (a hire's), bribe, errand (`data/rules/obligations.yaml:10-72`): none is a character's promise to a person. What the smith keeps is a `promise_heard` row, a claim no rule may read (`engine/memory.py:15`). `Entity.deadline` exists and no shipped kind sets it (2.5). | high |
| H5 | **A pack item cannot carry a change.** "I carve my initials into my staff." | `Item` has no condition, mark or note field (`core/models.py:185-206`). | medium |
| H6 | **What a person was told about who the character is has one slot: a name.** "I tell the innkeeper I am a tax collector." | `Regard.knows_as` is "the name the character gave them" (`npc/models.py:52`); `PublicPersona` is one name and one worn item for one gift's owner (`core/models.py:209-211`) **[sibling: lasting.md row M]**; a belief a ruling grants is kept as an `experienced` memory row in words (`engine/act.py:1385-1386`; `tools/sim/belief_row_832_test.py:1-5`). | medium |
| H7 | **A place added to the map survives only through four saved sources.** A back room made as a place of its own would vanish at the next open. | `restore_map` rebuilds from homes, road stops, `shared_road`, discoveries and dungeons only (`scenes/world.py:1094-1110`); discoveries are capped at 40 and 3 a place and are refused past it (`data/rules/explore.yaml:20`); `invariants.known_places` knows the same sources (`storage/invariants.py:27-42`). | medium |
| H8 | **The registry accepts what no rule knows.** A row of an unknown kind, or with a state its lifecycle does not have, is saved without complaint. | `save_entity` checks nothing (`storage/campaign.py:531-540`) **[probe 2b]**; `validate_campaign` checks entities only for captives and those walking with a character (`storage/invariants.py:150-158`). State with no reader is the "granted in prose and absent in state" fault turned round: present in state and absent in play. | low |

---

## 9. REMEMBER gaps in this area

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | **The free-text home for a lasting change is words only, first in first out at 12.** A mark that is still true is pushed out by twelve newer ones, and no action is bound by one. | `scenes/world.py:4490-4495`; readers are three narrator requests (`:507, 537, 4814`) and `engine/objects.py:157-160`, which reads them only so a thing is not told twice; other writers share the same twelve (`engine/events.py:699, 1238`, `engine/stakes.py:185`, `engine/pulse.py:885`, `engine/town_memory.py:62-63`). | high |
| R2 | **A thing set down does not stay.** A pack item on the ground is gone after 3 days; a loose thing nobody owns after 30 days untouched, or sooner past 12 a place. "The purse is still under the board next week" cannot hold for an item, and for a loose thing only inside 30 days. | `data/rules/inventory.yaml:5`, `engine/inventory.py:740-744`; `data/rules/objects.yaml:18, 20`, `engine/objects.py:202-204, 306-318`; setting a thing down makes it nobody's (`:266`). | high |
| R3 | **Four of the eight states a part can keep end by the clock, whatever still holds them up.** A barricade built is `blocked` for 24 hours and then gone; a room flooded 6; a lamp lit 8. | `data/rules/features.yaml:109-118`: `lit` 8 h, `blocked` 24, `flooded` 6, `fouled` 12; `barred`, `dark`, `collapsed`, `marked` have `hours: 0` and stand until undone (`opened` and `cleared` only undo others and are not kept, `engine/features.py:230-235`); a partial success halves the time (`:232`). An act's `access: closed` becomes `barred`, the unclocked one (`engine/act.py:1327-1328`). The 90-minute barring of `data/rules/improv.yaml:28-31` (`engine/world_improv.py:178-183`) is reached only through `offer_effect`, which returns at once unless `config.IMPROVISED_EFFECT_CHOICES` is set (`engine/world_improv.py:264-274`; `config.py:17`, off unless `DND_IMPROVISED_EFFECT_CHOICES=1`). | medium |
| R4 | **`hidden` is stored, counted against the cap, faded, and listed by no shipped reader.** | `objects.here`, the list every reader of things at a place uses, returns only `here` and `broken` (`engine/objects.py:22, 207-210`); the queries that name `hidden` are the trim, which can only delete it (`:309`), and the markers trial (`engine/markers.py:169, 183`), behind `marker_relations: false` (`data/rules/objects.yaml:21`). An act can write the state (`engine/act.py:1362`). **[sibling: things.md item 8]** ran it and found the thing unreachable until the fade deletes it. | medium |
| R5 | **What a person was told or promised is recalled as their claim and may not bind.** This is an owner's decision, not an oversight. | GOALS.md decisions, Bundle D, 2026-11-03: "What townsfolk say they remember is kept as their claim, typed by the engine, never as fact"; `data/rules/memory.yaml:23-27`; the fence `tools/sim/claims_482_test.py:95-114`. Per person the caps are small: `promise_heard` 8, `told` 16 (`data/rules/memory.yaml:16`). | high |
| R6 | **No record says which character knows of a thing.** With a second character every fact of a place is known to all or none. | section 4; `seen_by` unbuilt. | medium (blocks rule 4) |
| R7 | **Six scene-only names are lost at a close.** Among them a persuasion won (`last_social`) and the day's count of people ruled into a place (`_appeared`). | `engine/actor.py:240-247`, each marked OWED with what a player meets. | low |
| R8 | **Some stores grow with the campaign.** `npcs` and `places` rows are never deleted; `spawns` in the world row has no cap; final `hire`, `captive` and `feature` rows stay. | `DELETE FROM` appears for `kv`, `entities`, `npc_memory`, `event_log` only **[counted]** (`storage/campaign.py:512, 555, 1354, 1406`); `docs/design/20_phase3_plan.md:339-341`. `long_campaign_test.py:1-3` bounds the cost of queries over 5,000 people, not their number. | low today; a design that adds rows per act must not join this list |

---

## 10. Prior attempts in this area

| What | Where | Outcome | Lesson |
|---|---|---|---|
| **The registry** (f392, step 9) | `engine/entities.py`, `data/rules/lifecycles.yaml` | Kept, on, the base of every later kind. | Lifecycles in data with a history and a published move work. Its two generic fields (`tags`, `deadline`) were never taken up by a shipped kind: each later feature kept its own state inside `data`. A general field nobody is made to use stays unused. |
| **Objects as entities** (doc 05 step 2, f592) | `engine/objects.py`, `data/rules/objects.yaml` | Kept, on. Caps and a fade from the start. | The cap was designed as "the oldest unremarked go first" (`docs/design/05_world_objects_design.md:70-71`), which is right for clutter and wrong for a thing the player placed on purpose: setting a thing down makes it nobody's and subject to the fade (`engine/objects.py:259-271`). |
| **Parts of settled places, one resolver, narration read back, `seen_by`** (doc 05 steps 3, 4, 5, 7) | `docs/design/05_world_objects_design.md:27-53, 73-90, 119-135` | **Never built.** Taken out of phase 3 as "not groundwork" on 2026-11-14, with three owner questions unanswered (`docs/design/20_phase3_plan.md:560, 569-573`). | The largest HONOR gap in storage (H1) has had a design since doc 05 and has waited on three questions: leave or a key for a private room, people named in passing, when the read-back runs. |
| **The world's lists in tables** (doc 13, doc 20: f589, f590, f637 to f641, step 17) | `storage/worldrow.py`, `storage/worldtables.py`, `storage/playerstable.py` | Kept, on. One migration, one re-record. | The method that made a schema move safe: a seam first (f589), the new storage built unreachable and compared step by step on a seeded world script (f637), a view of the old schema so the old recordings replay whole before anything is kept (`--as-schema 16`), then one re-record. A second change riding in the same re-record (f639, the dice step) cost a golden: `stub_fight` had to be recorded on another seed and "nothing in it can be read line against line" (`docs/design/20_phase3_plan.md:474-477`). Do not ride a behaviour change in a schema re-record. |
| **The stale-save detector** (f589) | `storage/worldrow.py:8-11, 19`; `WATCH_STALE` false in shipped play, turned on by `simlib.py:673` and the night tools | Kept; its list of known sites is empty. | Whole-row load, change, save is safe only while no copy is held across another write. Any new list inside the world row inherits the rule. |
| **Narrow writers** | named and not built: "Leaves for M2: narrow writers and per-row versions" (`docs/design/13_foundations_design.md:72, 129, 157`) | Not built. | Every world write is still whole-state. A design that wants "change one fact" should not put its facts inside the world row. |
| **Typed memories with caps, claims apart from facts** (Bundle D, f478 to f483, steps 10 to 14) | `engine/memory.py`, `data/rules/memory.yaml` | Kept, on. | Per-kind caps with importance-then-age eviction are the one cap in the code that is not first in first out. The claim fence is deliberate. |
| **Offers and obligations that end for a reason** (f481, step 13) | `engine/obligations.py` | Kept, on. | The pattern for "never ends by age, still bounded": an `open_cap` per family and holder, and deletion of final rows after 30 days. |
| **Receipts outside the operation** (c138, step 21) | `storage/input_outcomes.py` | Kept, on, written only for inputs with a request id. | A table kept out of `statehash.TABLES` costs no golden and is checked by none. |
| **The action contract pilot's tables** (c208, c209) | `storage/action_programs.py`, `storage/contract_pages.py` | Built, **off** (`config.py:2`: on only with `DND_ACTION_CONTRACT_PILOT=1`, and only for saves made new with it). Doc 64 records the contract approach as failed live, 0 of 109 (`docs/design/00_start_here.md` row 61). | A trial can carry its own tables behind a mark in the save with no step. The cost is a save that differs by how it was born. |
| **The material-write observer** (c182) | `storage/material_writes.py` | Built, **off** in ordinary play (`data/rules/inventory.yaml:15` `verify_purchase_authority: false`). | Row-level triggers can prove what an operation wrote. It is the only tool here that could check "prose and state agree" at the row level, and it requires a primary key on every table. |
| **Physical placement, folio seal, ferry, shared support** (c198 to c201) | registry kinds with no lifecycle; `config.py:5-7` | Built, **off** (environment switches, unset by default). | They store position and relation inside entity `data`. Nine kinds bypass `lifecycles.yaml`, which is why a generic sweep cannot assume a lifecycle. |
| **`spawns` uncapped** | `docs/design/20_phase3_plan.md:339-341` | Noted "for the owner" in doc 20's as-built notes for f637; no cap found at HEAD. | The cap rule is held by review and by a startup check that names only five numbers (`engine/data_check.py:1331-1335`). Nothing fails when a new list has no cap. |

---

## 11. Hard constraints a new design must respect, that live in this area

1. **Every store has a cap or a window, and every cost per turn stays flat** (GOALS.md "How it is built", lines 119-120). Held
   by: `engine/data_check.py:1324-1338` at startup for five numbers; `tools/sim/worldtables_caps_637_test.py`,
   `retention_471_test.py`, `long_campaign_test.py`, `log_caps_779_test.py` by running. A new store brings its number in data,
   its startup check and its long-run test.
2. **Nothing owed ends by age** (owner, 2026-11-03: "Obligations never lapse by age: an offer ends with a reason the person can
   give"; `data/rules/lifecycles.yaml:50-52`). A cap on a store of promises or standing facts must therefore be a cap on how
   many stand open, with a reason said when one is ended, not a timer. The object fade (30 days) is the opposite rule, for
   clutter.
3. **A spoken claim never becomes fact** (owner, 2026-11-03; the fence in `tools/sim/claims_482_test.py`). A design that wants
   a lie or a promise to bind must write a record that is not a claim row, and should put the change to the owner: it touches a
   dated decision.
4. **The engine decides, and data is the source of truth** (GOALS.md lines 116-118): the vocabulary of states, the caps and the
   lifecycles live in `data/`, checked by `engine/data_check.check()` (`:585`), where each module contributes a `problems()`.
5. **Writes happen inside an operation.** The fence is armed for the life of every input (`scenes/world.py:1795, 1502`); a
   model call goes before its transaction (CLAUDE.md; the ratchet `tools/sim/prepared_470_test.py`).
6. **The save step and the fingerprint.** Step 22; a new step moves the data hash and needs the goldens re-stamped; a new table
   in `TABLES` moves every input's fingerprint (section 3). CLAUDE.md: "Don't re-record a golden to make a test pass"; one
   merger at a time re-stamps on the merged tree.
7. **A save only goes forward.** A save from a newer build is refused (`storage/campaign.py:385-389`), there is no step that
   takes a save back (`storage/migrations.py:408-432` only counts up), and the owner plays on `main`. Rows an experiment wrote
   while its switch was on stay in the save when the switch is turned off; the contract pilot avoids this by enrolling new saves
   only (`storage/campaign.py:402-407`).
8. **In-memory state is declared**: `engine/actor.py` ATTRS and OPENING, `engine/owned.py` STATE, held by
   `rollback_declared_720_test`, `reopen_declared_751_test` (a session closed and opened part-way must equal the same session
   played straight) and `owned_state_633_test`.
9. **The eight rules of doc 45 section 2** (`docs/design/45_multiplayer_revised.md:144-310`), as they fall on a store:
   - rule 1: the brief names whose each stored thing is, from the homes the code declares (a character, the scene, the turn, a
     place, a person, a fight, the campaign, the process, one call); "the player's" is not an owner;
   - rule 2: code takes a character id and hands it on; `ws.player_of(actor_id)`, never `store.load_player()` to find "the" player;
   - rule 3: a saved row says whose it is, as `act_rulings` does; an offer is read with `who=`; a time kept in a row sits
     beside the place or person it will be judged at, and the brief says whose clock;
   - rule 4: what someone knows is a map or list by character id on the thing known; what the world acts on stays a fact of
     the world; a feature that needs both keeps both;
   - rule 5: no state on a module;
   - rule 6: a view is built for a viewer's id and changes nothing it reads;
   - rule 7: new result lines are drafted verb first with no subject;
   - rule 8: the feature's test runs the code for a second character (`simlib.two_characters` for a store keyed by character,
     `simlib.stood_beside` for code handed an id; `simlib.py:1117-1149`) and checks the scene's own is untouched.
10. **The owner's multiplayer decisions that bind a fact store** (GOALS.md decisions, 2026-11-12): "What is learned of a matter
    is known to every character in the scene when it is learned, and to no one who was elsewhere until told or found"; "Two
    players after one thing: the first to commit has it" (the store already refuses a commit over a revision it had not seen,
    `storage/campaign.py:990-993`); "the place keeps the clock".
11. **Every table has a primary key** (`storage/material_writes.py:19-21`).
12. **No dash in story text.** A memory's text is un-dashed as it is made (`npc/models.py:35-39`); the world's history likewise
    (`engine/pulse.py:319`). A fact row whose words reach a narrator needs the same.

---

## 12. Seams: where a general mechanism attaches with the least rewriting

| # | Seam | What it gives today | What would have to change there |
|---|---|---|---|
| S1 | **The registry**: `entities` table, `Entity`, `lifecycles.yaml`, `entities.begin/move/transition` (`storage/campaign.py:229-237, 531-601`; `engine/entities.py:174-227`) | A typed, indexed, lifecycle-checked record with `place`, `owner`, `links`, `tags`, `deadline`, `data`, `history`; already in the fingerprint; no step for a new kind; rolls back with the operation. | (a) Use `tags` for "a condition and when it ends" on every kind, in place of the per-kind `data.now`, with the vocabulary and which action families each state forbids in data. (b) Use `links` for a relation between two records. (c) Make `save_entity` or a wrapper refuse a kind or state the data does not know (H8). (d) A known-by map by character id (rule 4; doc 05 step 7). (e) A cap rule per kind with a startup check. (f) `invariants.validate_campaign` to check a row's `place` and `owner`. (g) Tolerate the nine kinds with no lifecycle. |
| S2 | **`features.change` and `features.obstruction`** (`engine/features.py:195-270`) | The one working loop of "a state with an optional end that a later action is refused by". | Generalise the reader, not the store: today a walk to the part asks, and three other sites **[sibling: things.md item 3]**. And a part must exist where the player is: in a settled place only a ruling's `needs` makes one (H1). |
| S3 | **`obligations.open_` / `close` / `lapse`** (`engine/obligations.py:32-168`) | A promise with a holder, a character, terms, an end with a reason, a memory left on the holder, an `open_cap`. `lapse(ws)` runs each line as the world's own operation and is where "is this still standing?" is already asked. | A family for a character's own promise; a reader of `deadline`; the reason lines in data. |
| S4 | **`worldstate.add_effect` and `effects_at`** (`engine/worldstate.py:10-35`; `storage/worldtables.py:257-259`) | A timed effect at a place found by one indexed query, with three binding readers. | Place granularity only, and no "until undone". A poor home for a fact about a thing; a good one for "the market is dearer here for two days". |
| S5 | **`CampaignStore` kv pairs** (`storage/campaign.py:496-512`, and the pattern at `:623-649`) | The cheapest per-character dict. | Whole-row read and write: only for small capped maps. |
| S6 | **`restore_map` and `invariants.known_places`** (`scenes/world.py:1094-1110`; `storage/invariants.py:27-42`) | The list of saved sources a campaign's own place may come from. | A new source of places (a room made real) is added in both, or the place vanishes at a load and the check calls its row a stray. |
| S7 | **The four checkers**: `statehash.TABLES` and `changes` (`storage/statehash.py:20-33, 278-312`), `invariants.validate_campaign`, `data_check.check`, `tools/turn_items.py` | They make a store visible to replays, to `#check`, to startup and to every test input. | Each learns the new record. `statehash.changes` already names, per input, the rows and keys that moved (`:278-312`), which is the cheapest way to assert in a test that an act wrote exactly the fact it told. |
| S8 | **`material_writes.observe`** (`storage/material_writes.py:56-77`) | The actual row transitions of one operation, by trigger. | Off in ordinary play. It is the natural tool for "prose and state agree": compare what a passage claims with what the operation wrote. |

The cheapest path that covers the class, in storage terms: S1 for the records, S2's reader generalised, S3 for promises, and no
new table. That is routes A and C of section 3: no step, no fingerprint move until an input uses it, and a switch in data that
ships off costs one re-stamp.

---

## 13. Where a document and the code disagree (the code is trusted)

| Document says | Code says |
|---|---|
| `storage/campaign.py:4-5` (module docstring): `kv` holds "campaign, player, world_state, dungeons, arcs, discoveries, legendaries, combat, story" | The player is in `players` since step 17 and the row has 27 kinds of key (2.2). |
| `storage/migrations.py:3-5`: "a new database is created at the baseline schema (SCHEMA_V1) and nothing else; every change ... after that is a step here" | A new database is made whole at the current schema (`storage/campaign.py:377-384`); the contract pilot's tables and two indexes are made outside any step (`:402-417, 525-529`). |
| `storage/statehash.py:8-10`: the folder name and creation time are left out, "everything else is in" | `input_outcomes`, `action_steps`, `contract_pages`, `phone_trial` are not in `TABLES` **[probe 1]**. |
| `storage/invariants.py:5`: "Used by the tests, the long-campaign fixture, after a migration, and the #check command" | `migrations.run` does not call it; callers are `scenes/world.py:4515` (`#check`), `tools/event_trial.py` and 13 tests **[counted]**. |
| `docs/design/45_multiplayer_revised.md:431-433`: `load_player()` "takes no id and reads the first row"; `save_player` once with an id | `load_player(who=None)` reads the bound slot or the id given (`storage/campaign.py:749-751`); guest scenes exist (`engine/session.py:155-170`). Its line numbers are stale throughout; the eight rules themselves stand. |
| `core/models.py:324-325` (`Entity` docstring): refs are `hire:`, `captive:`, `companion:`, `corpse:` | Seventeen kinds (2.5); no `companion:` or `corpse:` row is written by any creating call I found. |
| `docs/design/05_world_objects_design.md` title and status "a proposal" | Steps 1, 2 and 6 are built and on; 3, 4, 5, 7 are not (`docs/design/00_start_here.md` row 05 is right). |

---

## 14. Open questions

1. Is the claim fence (a told thing or a promise never binds) open to challenge for the player's own promises and lies, or must
   a binding promise be a different record that a person "experienced"? It is a dated owner decision (2026-11-03).
2. Should a thing a player places on purpose be exempt from the 30-day fade and the 12-a-place cap, and if so what bounds it
   (a cap per character of things placed)?
3. Doc 05's three unanswered questions for parts of settled places (`docs/design/05_world_objects_design.md:163-168`) still gate H1.
4. May a trial write a new record shape into the owner's playing save on `main` behind a switch, given that a save only goes
   forward, or must it enrol new saves only, as the contract pilot does?
5. Is a new step (23) acceptable now, or is "no step, no new table" a requirement while doc 72's builds are in flight? Doc 20
   asked for nothing else to change `data/` or the save while a schema move is open (`docs/design/20_phase3_plan.md:535-537`).
6. Coin in the world (H3): is coin an item when set down, or does a place or a thing hold a purse amount? `tools/turn_purse.py`
   holds every coin to a receipt and would have to be told.
7. `spawns` has no cap and no ruling (`docs/design/20_phase3_plan.md:339-341`).

---

## 15. The probes and how to run them again

All under `session-scratch/survey/storage_probe/`. Run from that folder with
`MERAVIA_SAVES=<folder>/saves MERAVIA_LOGS=<folder>/logs PYTHONDONTWRITEBYTECODE=1 python3 -B <script>`.

| Script | Shows |
|---|---|
| `probe1.py` | A new save: step 22, twelve tables and their indexes, the eleven in `statehash.TABLES`, `input_outcomes` outside it, `contract_pilot` and `versioned_actor_rows` false. |
| `probe2.py` | (1) a failed transaction that wrote every table leaves the dump equal, and the in-memory clock is not put back by the `ROLLBACK` alone; (2) which digests move for a new kv row, a new registry kind, a table outside `TABLES`, an empty table inside it; (3) `exclude_if` fields absent from a saved row while empty, `Entity` writing every field; (4) the kv keys under a second character's slot; (5) a receipt reserved before a failed transaction survives it. |
| `probe3.py` | 191 authored places, 1 with authored parts, 53 where parts grow, 138 settled (no danger, not a road), 0 settled where parts grow. |
| `ws_keys.py` | A rough regex list of candidate world-row keys (noisy; superseded by reading the goldens' start saves). |

Two more reads with no script kept: the goldens' `start.db` opened read-only and immutable for step, tables and world-row keys;
and a tally over the three `turns.jsonl` and `inputs.jsonl` of tables changed, entity kinds added, kv keys touched and operation
kinds (section 3.4).

Output of `probe2.py`, the lines the report rests on:

```
1. after a failed transaction every table equals its start: True []
   ...but the store's in-memory meta is NOT put back by the ROLLBACK itself: True (minutes 600 -> 630 ); reload_meta() does it: True
   2a. a new kv row written: tables whose digest moved = ['kv']; all moved = True
   2b. a row of a new kind in the entities table: tables whose digest moved = ['entities']; all moved = True
   2c. a new table with a row, NOT listed in statehash.TABLES (as input_outcomes is not): tables whose digest moved = []; all moved = False
   2d. the same table listed in statehash.TABLES, EMPTY: tables whose digest moved = ['facts']; all moved = True
3. PlayerState.carried (exclude_if) absent from the saved row while empty: True | a plain-default field such as 'heard' is always written: True
4. players rows: ['player', 'second']
   under character_rows('second') present= True : talk -> talk:second | story -> story:second | load_player().character.id = second
5. receipt reserved before a failed transaction is still there: accepted reserved | the journal row written inside it is gone: True
```

---

## Not read

In scope and not opened, or opened only in part:

- `storage/saves.py`: read whole, but the marks and scratch rules were not followed into their tests.
- `world/loader.py:260-615`: outlined by its function list; the loading and checking code was not read line by line.
- `core/typed.py`: read whole; nothing in it bears on storage beyond the 2,000 character line limit (`:10`).
- `docs/design/45_multiplayer_revised.md`: section 2 only (lines 96 to 438). Sections 3 to 10 not read.
- `docs/design/70_engine_map/S07_several_players.md`: read whole; its counts are of the trial branch on 2026-12-03 and were not
  recounted.
- `docs/design/20_phase3_plan.md`: sections 1 (head), 3C, 4 to 7 read; sections 2, 3A, 3B (the turn and actor contexts as
  built) not read.
- `docs/design/13_foundations_design.md`, `38_one_purse.md`, `05_world_objects_design.md`: read whole.
- GOALS.md: the pillars, "How it is built", "Checking a change", and the decision rows found by searching for caps, saves,
  multiplayer, memory and improvised acts. The rest of the decisions table was not read.
- Tests: heads only of `golden_replay_test`, `worldtables_caps_637_test`, `long_campaign_test`, `retention_471_test`,
  `rollback_455_test`, `rollback_declared_720_test`, `reopen_declared_751_test`, `old_player_row_747_test`,
  `tables_live_640_test`, `claims_482_test`, `belief_row_832_test`, `safety_test`, `datahash_content_572_test`,
  `worldstate_589_test`, `prepared_470_test`. No test file was run. `tools/sim/statehash_438_test.py`,
  `isolation_456_test.py`, `operation_record_462_test.py`, `players_638_test.py`, `worldtables_637_test.py`,
  `owned_state_633_test.py`, `storage_test.py`, `save_clock_test.py` were searched for pins and not read.
- `tools/rerun.py`: lines 366 to 485 and 740 to 779 read; the rest searched. `tools/turn_state.py` and `tools/turn_items.py:1-110`
  read; `tools/turn_purse.py` not read. `engine/recording.py` not read.
- Stores named in the inventory whose contents or caps were not opened: `kv dungeons`, `arcs`, `invitations`,
  `quarry_evidence`, `legendaries`; the world row's `camps`, `vacancies`, `cooldowns`, `door_log`, `road_marks`,
  `situation_people`, `parts_ended`; `PlaceState.hidden`'s cap; most `PlayerState` and `Character` list fields (whether each of
  `visited`, `heard`, `party_used`, `titles`, `item_history`, `knowledge` and the like is bounded was not checked).
- The Codex trial stores were read only as far as their DDL, their switches and the kinds they write: `storage/action_programs.py`
  and `contract_pages.py` whole, `engine/physical_placement.py:1-40`, and the creating lines of `shared_support.py`,
  `folio_seal.py`, `ferry_order.py`. Their behaviour was not traced.
- `engine/telling.py`, `engine/ledger.py`, `engine/purse.py`, `engine/regard.py`, `engine/situation_parts.py`,
  `engine/town_memory.py:66-126`, `engine/features.py:273-634`, `engine/act.py` outside lines 395-450, 975-1000 and 1376-1420:
  not read; claims about them cite the lines read or are marked [sibling] or [doc].
- `data/runtime/`, `data/measured/`, `docs/measure/`, `docs/play/`: not opened.

## Changes

2026-12-21 18:43 -0800 | claude fable 5.2 | first writing: the storage survey for the unintended-input architecture work
