# Fact-check of `storage.md` (saves, world tables, caps, the multiplayer rules)

Checked against `/home/user/dnd_ai` at HEAD `51223b4`, 2026-12-22. Read-only: nothing in the repository was edited, staged
or committed by this check. Every line number in the table below was opened. Where a run could settle a claim, it was run.

**Runs.** All under `session-scratch/survey/storage_fc_work/`, with `MERAVIA_SAVES` and
`MERAVIA_LOGS` pointed there, `MERAVIA_NO_SERVER=1` and `python3 -B`. Each script has its output beside it (`<name>.out`).

| Script | What it shows |
|---|---|
| `probe1.py`, `probe2.py`, `probe3.py` | The report's own three probes, run again: every line the report quotes came out the same |
| `fc_hash.py` | On a scratch copy of `data/`: which changes move the data hash |
| `fc_parts.py` | In Parth (a town): parts made the way a ruling's needs make them, the budget, and what a full place answers |
| `fc_observer.py` | With every trial switch off: whether the write observer is built in ordinary play, and what a table with no key does |
| `audit_run.py` | A Python audit hook around a probe, to list every database it opens |

Six existing tests were run alone, each ALL PASS: `rollback_455_test`, `rollback_declared_720_test`,
`operation_record_462_test`, `posting_title_867_test`, `datahash_content_572_test`, `claims_482_test`. The full suite was
not run. The three goldens' `start.db` were opened read-only and immutable: step 22, the same twelve tables each.

**The working tree.** `git status --short` lists three untracked files before and after my runs
(`data/replay/unintended.yaml`, `tools/sim/unintended_run_1000_test.py`, `tools/unintended_run.py`): another session's.
From 03:18:57 UTC, for a few minutes, two SQLite sidecar files (`start.db-shm`, `start.db-wal`) stood beside
`data/replay/sessions/stub_short/start.db`. The audit hook shows the probe I was running at that minute opened only its own
scratch save; the files were gone again at my next look, without my touching them. Whoever opens a golden's database should open
it immutable, or the tree is not clean while they read.

**Verdict in one line.** None of the fourteen claims is wrong and every cited line leads where it says. Six are stated more
broadly than the code allows (2, 6, 7, 8, 14, and the writer list under 12). Outside the fourteen, two statements of the
report are wrong and a design would lean on both: the write observer is **on** in ordinary play, and an improvised act
writes more than the report's list says. Trust: medium.

---

## 1. The fourteen claims

| # | Claim (short) | Verdict | What I found |
|---|---|---|---|
| 1 | Step 22; a new save is made whole with twelve tables | confirmed | `storage/migrations.py:431, 434`; `storage/campaign.py:377-384`. `probe1.py` again: version 22 and the twelve names. The goldens' start saves hold the same twelve |
| 2 | No save action; one transaction an operation; a failure rolls back every table; the fence forbids rows outside an operation for an input's life | **partly** | The core is right: `scenes/world.py:1839, 1887-1921, 1953-1991`; `storage/campaign.py:463-492, 287-302, 1097-1100`; armed at `:1795`, down at `:1502`. `probe2.py` item 1 reproduced; the two rollback tests and `operation_record_462_test` ("armed, a save outside any operation is refused") pass. Two things are off. (a) There are saves outside any operation, with the fence down and nothing to roll them back: `save_character` at the opening, on quit ("Saved.") and at the menu (`scenes/world.py:1531-1543`, called at `:1309, 1344, 1727`); the opening's `enter` or `restore` and the starting kit (`:1339-1352`); `telling.save`, `apply_backfill` and `repopulate` between prompts (`:1298-1304`). (b) The fence lets four writers through under `exempt()`: `mark_shown` and `remember_publication` (`storage/campaign.py:1033, 1064`), every receipt write (`storage/input_outcomes.py:75`), the contract pages (`storage/contract_pages.py:38`). It reads only `execute` calls whose first word is INSERT, UPDATE, DELETE or REPLACE (`storage/campaign.py:284, 296-302`): DDL and `executescript` pass. It is also armed around a pane's arrival (`scenes/world.py:3184-3195`) |
| 3 | What the file does not hold comes back from the session's snapshot; the clock in memory by `reload_meta`, not the ROLLBACK | confirmed | `engine/session.py:249-275, 277-303`; `world/campaign.py:174-189`; `scenes/world.py:2693-2696, 2703`. Run again: minutes 600 to 630 after the ROLLBACK, 600 after `reload_meta()`. Two small notes: `_truth` is dropped, never copied (`session.py:256, 260`), and a name that cannot be deep-copied is kept by reference (`:262-264, 271-273`) |
| 4 | The replay compares `digest(store)["all"]` after every input; a listed table moves `all` even while empty; a table outside the list is never compared | confirmed | `tools/rerun.py:446-450`; `storage/statehash.py:20-33, 47-66, 73-78`. `probe2.py` 2c and 2d reproduced. Stronger than stated: naming a table in `TABLES` is enough, since `dump` gives an entry for a table the save does not have (`statehash.py:52-55`), so `all` moves before any DDL runs |
| 5 | Four tests pin the step or the exact table list | confirmed | `posting_title_867_test.py:123`; `isolation_456_test.py:124-125`; `operation_record_462_test.py:172, 174`; `tables_live_640_test.py:107`. I searched `tools/` for other pins (`CURRENT ==`, `== 22`, `statehash.TABLES`, `sqlite_master`): none. The tests that read `sqlite_master` compare sets, they do not pin a list |
| 6 | `migrations.CURRENT` and every game data file are in the data hash; a differing hash fails `golden_replay_test`; so a new step or any data change forces a re-stamp of the three goldens | **partly** | `storage/statehash.py:186-199, 212-238` (`CURRENT` at `:237`); `tools/rerun.py:379-382`; `golden_replay_test.py:31-32`; `datahash_content_572_test.py:37-42` (passes). The tree's data hash equals all three goldens' now. Off: "any data change". `fc_hash.py` on a scratch copy: a reworded line of `rules/told.yaml` moved `words` and left `data` unmoved; a comment added to `told.yaml` moved neither; a comment added to `objects.yaml` moved `data`; a new kind in `lifecycles.yaml` moved `data`; a file under `data/replay` moved nothing; `CURRENT + 1` moved `data`. Seventeen files have strings listed in `data/rules/wording.yaml` (`told.yaml`, `failures.yaml`, `pane.yaml`, `launch.yaml` whole). A new line or key in a listed file is still rules (`wording.yaml:8-11`). And a re-stamp is wider than three goldens: the fight fixtures' headers carry the hash (`tools/sim/fight_fixtures.py:369, 422`) and two more tests hold the tree's hash to the golden's (`isolation_456_test.py:127`, `budget_data_459_test.py:94`) |
| 7 | A new registry kind, kv row or `exclude_if` field needs no step and moves no golden fingerprint until a recorded input writes it; ten kv rows and four kinds came that way | **partly** | `probe2.py` 2a, 2b, 3 reproduced; no step names the ten rows or the four kinds (`storage/migrations.py:408-432`); `exclude_if` at `storage/campaign.py:64, 66, 90-92, 103, 135`; 26 uses in the game's code, as counted. Off: "no golden fingerprint" is true of the state fingerprint only. A kind made through `entities.begin` must be in `lifecycles.yaml` (`engine/entities.py:180` raises without it), and that edit moves the data hash (`fc_hash.py` case 4), on which `golden_replay_test` fails until the re-stamp. So does any cap or switch put in a data file. The report's table 3.2 says so; the one-line claim loses it. `Entity` has no `exclude_if`, so route C does not exist for a registry row |
| 8 | The registry stores any Entity; lifecycles are enforced only in `begin`, `move`, `transition`; seventeen kinds are written today, nine with no lifecycle | **partly** | `storage/campaign.py:531-540` checks nothing (it only resets a cache for three trial kinds and makes an index for one); `engine/entities.py:178-208, 211-212`; `data/rules/lifecycles.yaml:8-83`. I listed every `Entity(` and `entities.begin(`: nineteen creating sites, seventeen kinds, as counted. Off: "written today". All nine kinds without a lifecycle are written only in a save enrolled in a trial whose switch ships unset: `SHARED_CONSEQUENCES` (`engine/shared_support.py:104`; `scenes/world.py:1165`), `DECLARATION_READING` (`scenes/world.py:1168`, then `scenes/declaration_play.py:35-36` for the ferry, the folio and the closure fixture), `PHYSICAL_PLACEMENT` (`scenes/world.py:1171`), and `versioned_actor_rows` for the carrier (`engine/shared_support.py:152`). Ordinary play writes the eight lifecycle kinds. A sweep must still tolerate the nine in a save that was ever enrolled |
| 9 | `Entity.tags` has no reader or writer; `Entity.deadline` is cleared by `transition` and set only by the ferry trial | confirmed | `core/models.py:334, 337`; `engine/entities.py:207`; `engine/ferry_order.py:184, 195, 306`; `config.py:6`. I read every use of the words `tags` and `deadline` in engine, scenes, services, npc, storage, core, llm, character. `tags` on a registry row: none (`targets.Target.tags` is filled from `data["tags"]`, `engine/targets.py:98`). `deadline` on a registry row: those sites, three trial verifiers that compare the column (`engine/purchase_writes.py:33`, `scenes/contract_ruling.py:197`, `scenes/contract_physical.py:391`) and step 13 writing 0 (`storage/migrations.py:223`) |
| 10 | A part keeps `data["now"] = {state: until}` over a vocabulary in data; a state with `shuts: true` refuses the way; `barred` has hours 0 | confirmed | `engine/features.py:195-197, 230-236, 250-262, 265-270`; `data/rules/features.yaml:108-118` (`barred` at `:112`). `obstruction` only answers; its callers refuse (`scenes/part_actions.py:766, 881, 973, 996`, `engine/crossings.py:96`, `scenes/party_actions.py:1024`, `scenes/encounter_watch.py:227`). A caller's own `minutes` overrides a state's hours (`features.py:232`) |
| 11 | No settled place grows parts; 138 of 191 are settled; one place has authored parts; only a ruling's needs can make a part there | confirmed | `engine/features.py:68-73, 354`; `scenes/part_actions.py:719-726, 858, 1084-1088`; `engine/ruling.py:276-296`; `engine/features.py:381-387, 413-421`. `probe3.py` again: 191, 1, 53, 138, 0. `fc_parts.py`: Parth starts with no part and `adopt` makes them. Every caller of `register`, `grow` and `adopt` was read: in a settled place the ruling's is the only one outside the contract pilot. What the budget then does is miss 3 below |
| 12 | `PlaceState.marks` is strings, the newest 12, read only to hand words to the narrator; no rule branches on a mark | confirmed | `storage/campaign.py:71`; `scenes/world.py:4490-4495`; readers `scenes/world.py:507, 537, 4814`, `engine/objects.py:157-160`; no other reader in engine, scenes, storage or llm. The cap is 12 at every writer (`pulse.yaml:77`, `doors.yaml:61` for the two that read it from data). The list of writers is short by three: `add_mark` is also called at `scenes/world.py:4139` and `engine/world_improv.py:190`, and `scenes/road_actions.py:821` writes the list itself. See miss 4 |
| 13 | A pack item on the ground goes after 3 days; an unowned loose thing after 30 days untouched or as the oldest past 12, its row deleted | confirmed | `data/rules/inventory.yaml:5`; `engine/inventory.py:740-744`; `data/rules/objects.yaml:18-20`; `engine/objects.py:202-204, 266, 295-300, 306-318`. Notes: `trim` runs only when a thing is made or set down at that place (`objects.py:122, 271`), so a faded row lies in the file until then, hidden from readers that pass `now` (`:207-210`); an authored thing never fades (`:203`) |
| 14 | Character keys are partial; a scene serves only its own character; nothing records which character knows of a thing | **partly** | `storage/campaign.py:623-649, 910-941, 1166-1169` and `46-54, 873-898, 945-954, 1132-1139`; `scenes/world.py:237-242`; `probe2.py` item 4 reproduced; `seen_by`: no hit. Off: the last clause. A part's clue is recorded by character id on the feature row, `data.observations[actor]` and `data.readings[actor]` (`engine/features.py:84-99, 150-166`; `scenes/part_actions.py:874, 889, 1028`), but only on a row enrolled under `DND_INVESTIGATION_EVIDENCE` (`engine/features.py:91`); ordinary play writes one flag for everyone (`data.read`, `scenes/part_actions.py:891`). A character's own row lists the places it knows (`visited`, `heard`, `storage/campaign.py:105, 108`). So the shape doc 45's rule 4 asks for exists once in the code, switched off, and the report does not name it |

---

## 2. What the report missed or got backwards

**1. The write observer is on in ordinary play. The report says off, three times.** Section 10 ("Built, **off** in
ordinary play"), seam S8 ("Off in ordinary play") and section 3.3 item 2 ("built only when a watched operation runs ... so
the fault would appear late"). `scenes/world.py:1828, 1839` turn it on for any operation `road_aid_writes.watches` names, and
that function has no switch: every walk (`action:go`, `command:goroad`, `command:maproad`, `command:goto`, `command:mapgo`),
an act that waits, a line answering a fork, a tail when a walk is due, any action on a road with aid
(`engine/road_aid_writes.py:9, 17-24`). `fc_observer.py`, all trial switches off: after one `#goto` the observer exists with
36 temp triggers over the twelve tables. With a table that has no primary key in the save, the next `#goto` raised
`RuntimeError: generator didn't yield` out of `play()` (the `ValueError` of `storage/material_writes.py:19-21` is caught in
`operation()` before its `yield`). So constraint 11 bites at the first walk, not late, and the observer is a tool already
running at HEAD, with a per-write cost on those operations. The gm survey's row 12 has this right.

**2. An improvised act writes a deed and a journal row; the report's list ends "Nothing else is written".** Section 1 lists
the feature state, the object, the person, the ruling, the pending act and the ledger rows. Every act that reaches its roll
also publishes `Acted` (`engine/act.py:1190, 1211, 1249-1251`), which `data/rules/reactions.yaml:86-88` keeps in the deeds:
a row of the `deeds` table (`kind acted`, with `what`, `degree`, the change words that stood, `by`, `place`, `seq`), a row of
`event_log`, and `seq` ticked in the world's row (`engine/reactions.py:138-155`; `engine/deeds.py:16-33`). The goldens show
it: in `stub_short` each of the three `action:other` inputs (27, 33, 34) added one `deeds` row and one `event_log` row. That
row is the store the owner's "Every consequential act persists as an event" (GOALS.md:213) is met by. Its limits: 300 for
the whole campaign, first in first out, shared with every kill and job (`data/rules/events.yaml:35`); read by the
situations' ruling (`events.yaml:34`), and by the pulse only as "acted at <place>" (`engine/deeds.py:54-75`; `engine/pulse.py:1065`). It carries no
witnesses and `acted` has no `memory` rule, so nobody present keeps a row (the act survey's R1; the owner on 2026-11-23,
GOALS.md:159: "Not taken: witnesses remembering an act first hand"). And an act the engine cannot settle writes none of
it: `act_outcome.unsupported` returns before the deed (`engine/act.py:1168, 1241`; `engine/act_outcome.py:113-121`;
`scenes/world.py:4130`). A design that adds "a record of what was done" would be the second home of this row. Also: all three
recorded acts are failures with `changes: []`, so no golden holds one improvised change that stood.

**3. The budget of parts is for the life of the save, and a full budget is answered as a fact of the world.** The report
gives the numbers (9 a place, 3 an hour) and stops. No code moves a `feature` to `gone` (the only moves are its first state
and `explored`: `engine/features.py:328`, `scenes/part_actions.py:786`), and `room()` counts every part not gone
(`engine/features.py:76-77, 381-387`). `fc_parts.py` in Parth: nine made at three an hour, the tenth and eleventh refused,
still no room a hundred days on, and a ruling that needs one more part is refused with "There is no loose floorboard here,
and nowhere it could be." (`engine/ruling.py:256-258`). The same line answers the fourth part inside one hour. This is the
cap on the very seam the report recommends (S1, S2: keep a state on a part), in the 138 places where a ruling is the only
maker of parts, and it runs against the owner's "technical limits must never become fictional restrictions" (GOALS.md:213).
A ruling carries at most two needs (`data/rules/act.yaml:15`).

**4. For an improvised act the free-text mark is not written at all.** R1 calls `marks` "the free-text home for a lasting
change". The reader's `mark` field is stored only for a step that did not enter the ruling (`scenes/world.py:4138-4139`);
`act.act` sets the guard for every `other` step (`engine/act.py:774`). The improvised effects' own mark
(`engine/world_improv.py:187-190`) is reached only through `offer_effect`, which returns unless
`DND_IMPROVISED_EFFECT_CHOICES=1` (`engine/world_improv.py:264-274, 326`; `config.py:17`). So the one mark an improvised act can
leave is the words of a thing its ruling made (`engine/ruling.py:304-309`). For a step read as any other kind, the model's
`mark` is stored unchecked ("Remembered here: ..."). The things survey's claim 13 has the mechanism; the storage report's
R1 and its writer list do not.

**5. Three owner rulings that bind this area are not cited.** (a) GOALS.md:213, 2026-11-08: "Every consequential act
persists as an event, including those awaiting interpretation. Repeated actions without materially changed circumstances
reuse their prior ruling; technical limits must never become fictional restrictions", and "A lie changes what someone
believes, never what is true." The first bears on miss 2 and miss 3; the last on H6 and on open question 1. (b)
GOALS.md:233: "The ruling is kept, a no included, so asking again never re-rolls it ... What is made is real (it works with
the game's mechanics and stays), never a facade ... It is bounded, and what is never visited fades." This is the ruling
behind the 30-day fade and behind a kept no; open question 2 asks about the fade as if no ruling spoke to it. (c)
GOALS.md:159, 2026-11-23: witnesses remembering an act first hand was weighed and not taken. The report's section 11 lists
its constraints without these three.

**6. Two "not stored" statements are stronger than the code.** (a) H2: "the only thing-to-thing link is
`data.placement.anchor`". A thing's part is stored in shipped play: `object.data.part` holds a feature's ref, written when
a ruling makes the thing (`engine/ruling.py:307-309`) and when an act moves it (`engine/act.py:1355-1360`), and two shipped
rules read it: a thing tagged cover at a part gives that fight zone cover (`engine/battlefield_builder.py:129`), and reach
(`engine/world_improv.py:213-214`). What has no shape is a relation that binds (this holds that shut). (b) "Who knows of a
thing" under claim 14 above: the per-character map exists on feature rows, off.

---

## 3. Smaller notes

- `effects` is not uncapped by time alone: the pulse deletes a row a day after its end (`engine/pulse.py:909`). The
  report's table says "none of its own".
- Making an `object` also writes `kv object_incarnation` (`engine/objects.py:113`; `storage/campaign.py:542-550`), so one
  new thing moves the `kv` digest as well as `entities`.
- `transaction()` joins an outer one (`storage/campaign.py:465-489`): an inner block that raises and is caught inside the
  operation rolls nothing back. A new writer that wants "all or nothing" of its own inside an operation does not get it
  from a nested `with store.transaction()`.
- The report's counts I recounted and found the same: twelve `add_effect` sites, none writing an improvised closure;
  26 `exclude_if`; 19 creating sites; no kv key named outside `storage/`; 76 recorded inputs, 3 `action:other`, entities
  added 9 feature, 3 obl, 3 captive, 1 stock, 1 hire, no object.
- R4 (`hidden` has no shipped reader) holds: the only queries for a hidden object are the trim, the markers trial
  (`data/rules/objects.yaml:21` false) and the lodging trial (`scenes/lodging_agreement.py:333`).

## 4. Not checked

- Anything with a real model. Every run here uses the test stand-in.
- The report's counts of call sites for `save_place`, `save_npc`, `load_world_state` and the like; the caps of `bodies`,
  `locks`, `discoveries`, `Regard`; the world row's keys in section 2.3.
- Section 7's list of migration tests beyond the four pins and `datahash_content_572_test`.
- Doc 45's eight rules against the document itself; docs 05, 13, 20, 38 were not opened.
- Sections 10 and 12 (prior attempts, seams) except where a claim above rests on them.
- The switched-off trials, beyond confirming each switch in `config.py` or its data file and the lines that gate each kind.

## Changes

2026-12-22 03:27 +0000 | claude fable 5.2 | first writing: fact-check of the storage survey at HEAD 51223b4, fourteen claims and six misses, with runs
