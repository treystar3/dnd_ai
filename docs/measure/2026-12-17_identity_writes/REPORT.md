# Meravia audit of identity in campaign writes

Meravia • 17 December 2026 • Codex • report only • [audited source at acda4371](https://github.com/treystar3/dnd_ai/tree/acda43716521a0904ccfe832dc7d48541d3ad503)

**Seven failures have an ordinary single-character path. The most serious can execute a captive when the player explicitly targets a different person.** A player can also credit a hunt in the wrong place, accept the wrong contract, hire two people who share a memory history, keep a released job in the journal, receive credit against a previous dungeon, or have a disguised purchase attributed to their usual face. Six action sequences in [ordinary.py](ordinary.py) reproduced through `WorldScene.play`. The dungeon probe used play for the reset and the stale board. I supplied combat results directly to measure credit. All seven used prepared game states.

| Rank within ordinary play | What the player loses | First mismatch | Probe |
| --- | --- | --- | --- |
| P1 | A captive’s life or liberty | An explicit target miss falls back to the first prisoner | `wrong_person` |
| P2 | Control over which job to accept | The guild handler substitutes the first personal offer | `substituted_request` |
| P3 | Separate identities for two persistent companions | Roster position becomes the permanent member ID | `hires` |
| P4 | Agreement between the journal and the actual contract | Departure cleans up a different copy of the character | `roadside` |
| P5 | The connection between a posted task and its named dungeon | The task records a site without the generation | `dungeon` |
| P6 | Credit for the right hunting ground | Handover matches only on creature | `captive_credit` |
| P7 | Separation between two public identities | Memory consolidation drops the observed subject | `disguise` |

[Ordinary play](#ordinary-play) · [Future callers](#future-callers-and-prepared-exceptional-states) · [Safe paths](#safe-on-the-paths-checked) · [Scope and reproduction](#scope-and-reproduction) · [Every direct caller found](#caller-index)

## How to read the ranks

* **Ordinary** means a current control or world update can supply the bad identity with the shipped defaults and a single player. I prepared the starting state, including offers, perks, elapsed time and NPCs where needed. I did not measure how often the world generates those conditions.
* **Future caller** includes a direct API call, a second independently driven character, a deliberately duplicated key, or a changed row between display and use. Some probes subsequently use a real command. I found no way for one player starting normally to supply that prerequisite. Each F group below says where the current path stops.
* **Safe** applies only to the specified decision and its current callers. A helper that changes the one record it was given may have no campaign handle. I counted it separately from a writer that can silently combine two independent identities. The caller tables include both writers and supporting lookups.

`main.py:168,198` loads the primary character and constructs the scene. `scenes/world.py:1286–1311` opens it, handles quit and calls `play` at 1309. `play` admits the input and binds the customer at 1564–1573. Commands and interpreted steps then diverge. Typed actions dispatch at 4064. A scene can reject a different actor string at 236–241 while still holding an old object for the right string. I used the normal command spellings from `ui/gui/web/game_panes.js:60,356,368,381,411,672`. No second-character selector was needed for P1–P7.

## Project context

I checked [the goals](../../../GOALS.md), especially pillars 1, 4 and 6 and the owner decision at line 156, [the character rules in §2](../../design/45_multiplayer_revised.md) and the [last roadmap handoff](https://github.com/treystar3/dnd_ai/blob/7bf3d12458c72950b1c83ec8adb718d8e2c3e6e9/docs/measure/2026-12-13_roadmap_steps_2_to_5_handoff.md). A player should be able to act on a shown choice, come back to the same consequences and trust who remembers them. A shared fight still needs identifiable participants.

On this tree the lot and held-item work (c312–313), turn checks and fixture corrections through c320 exist. The handoff traced the 1,281 inherited reports to setup or intentionally carried state. The later guest-operation work (c329) was tested separately and its candidate stopped at 996/998. I did not assume it shipped or rerun those checks. The switchable purchase checks at `data/rules/inventory.yaml:13–15` are off here. The experiment demonstrates a possible comparison. Players still get the default behavior.

For these findings the smallest effective intervention is at the first choice or write that discards identity. Keeping the guarded bag and sale paths is preferable to changing every numerical helper. Checking just the final character row would still accept all seven ordinary examples because each used the correct player slot. I would lower a finding if the actual offer generator or route excludes its starting condition, or if an owner rule explicitly carries a contract across generations. A shipped second-seat path would raise the guest cases. No implementation or change of project priorities is included.

## Ordinary play

### P1 · Attacking a named merchant executes a captive

**Reachable through play.** In Parth the merchant Lina, Harlan the captive and a watch captain were present. With no wildlife encounter, the player said “I attack the merchant Lina.” The stub's settled plan was exactly `attack` with target `lina`. `scenes/world.py:6888–6902` asks whether this is a prisoner. `scenes/arc_actions.py:497–505` fails to match Lina, then returns the first prisoner anyway. The attack handler immediately calls `execute_prisoner`. That substitution precedes all state changes.

In separate fresh games with the same people, the two other callers of that selector reproduced the same fault. Each probe asserted the target in the executed plan and reopened the campaign.

| Words | Handler | Persisted captive state | Text shown by the engine |
| --- | --- | --- | --- |
| I attack the merchant Lina. | `scenes/world.py:6899–6901` | `executed` | Harlan is put to the sword. Outlaws will hear of it (-4 with them). |
| I hand Lina over to the watch. | `scenes/arc_actions.py:867,885` | `handed_over`, player paid 12 | The watch captain takes Harlan into custody. |
| I release Lina. | `scenes/arc_actions.py:916,929` | `released` | Harlan is let go. Outlaws will hear of it (+3 with them). |

Lina remained. Harlan left the player's custody and the NPC record marked Harlan gone. `drop_prisoner` at 894–905 removes the chosen NPC. Lines 887–892 and 953–958 report Harlan and ask the narrator to describe that event. The narrative input agrees with the incorrect engine outcome. This is a committed targeting error. No rejected draft is needed. The three other calls to `on_attack` in world.py are guarded by wildlife and skip the prisoner branch.

**Smallest fix.** A supplied target must match the actor's current captive, including the active custody link. Return no match on an explicit miss. Allow an implicit choice only when exactly one eligible person exists and the action actually refers to a captive. Before paying, changing reputation or removing the NPC, recheck the actor, captive and live status. The separate wrong-owner probe is in F6.

### P2 · Accepting a named contract takes an unrelated request

**Reachable through play.** In Parth the player said “I accept the contract to hunt three boars.” The stub returned `accept_quest` with item `Hunt three boars` and no target. The probe checked the actual `line_plan`. The posting was on the local hall's board, disabled because no clerk was present. Ruth also had a personal wolf request.

At `scenes/guild_actions.py:465–476` the handler excludes the board without a clerk. With no matching asker, line 473 substitutes the first request. `take_personal` at 882–918 resolves a real offer for that actor, closes it and creates a contract for the wolf. Reopening shows that quest and the untouched boar posting. The ledger supplies the wolf job at 917 and the player sees “Request taken: [F] Hunt a wolf (for Ruth).” The interpretation preserved the request. The engine picked the wrong job. The message reported what happened.

**Smallest fix.** Keep the selected offer or posting ID through acceptance. If an explicit title, target or board choice cannot be honored, leave every request open. Reserve any single-offer default for an unqualified acceptance. The board path at 293–299 currently converts a verified ID back to an ordinal. Preserve the ID instead. See F7 for a separate stale button.

### P3 · Two guild halls assign the same permanent hire ID

**Reachable through play.** From a funded guild member, select `#boardhire 0-0` in Lethoria, travel to Riverhaven and its guild hall, then hire its `0-0` during the same roster period. Both buttons select the right person at `scenes/guild_actions.py:286–292`. `engine/party.py:40–64` rolls by hall but gives each offer only week and index. It qualifies the used list with the hall. `new_hire` at 201–204 copies only the short ID into a permanent member. `services/party.py:70–87` accepts both.

The player paid 500 twice and saw two correct signing messages. `scenes/party_actions.py:372–380` gives the narrator the distinct names, but each structured hire result says `0-0`. After reopening, Kolakhara Sevruth and Gundik Hekk both loaded memory rows 1, 2, 3 and 4. `storage/campaign.py:819–824,745–752` files and loads both under `hire:0-0`. `engine/reactions.py:73–85` also looks up that same entity. I verified the merged memories, not an incorrect death or dismissal.

**Smallest fix.** Keep the roster token local to the hall. Give the permanent member an unused campaign identity when hired, or qualify it by hall, period and position and reject collisions. Use the permanent ID consistently for the saved party, memory holder, entity and hire result. Preserve the original roster coordinates for `engine/party.py:228–242`.

### P4 · Leaving a road stop restores a released quest

**Reachable through play.** The player asked to take Ruth's wolf request on the road. The interpreted acceptance, ledger and active contract agreed. `#goto parth` then ran `scenes/world.py:913,926` → `scenes/road_actions.py:54–66` → `engine/pulse.py:948–982`. The remover closes the NPC's obligations for all holders, then loads just the ambient character at 967, edits that separate object and writes it. The scene still owns its earlier copy.

At the remover's return the stored character had **zero** quests and the live scene had **one**. The first subsequent operation save wrote one. After reopen Ruth was gone, the contract was released and the job remained held. The player's `#quests` display included “Hunt a wolf - 0/1 · for Ruth”. Travel had a valid destination. The journal reads the surviving character entry directly. No narrator choice explains this split. The same cleanup edits parcels, commission lists and history, whose restoration I did not separately exercise.

**Smallest fix.** Apply the release to the live player when present, before the departure save, retaining unsaved travel changes. Resolve any other affected owners from their obligations and edit their own rows. The pulse path already reloads changes at `scenes/world.py:813–818` and prisoner removal reloads at `scenes/arc_actions.py:902–903`. The index lists all eight removal calls. I reproduced this ordering on road departure only.

### P5 · A different dungeon can satisfy the old posting

**Reachable on a world update.** `engine/dungeons.py:71–79` reuses the site ID on regeneration and changes `made`. The quest makers at `engine/quests.py:443–460` store the site and possibly a floor, dropping `made`. `scenes/world.py:1174,4115` runs `ensure_dungeons` on opening and a turn. A look after the reset interval replaced the six-floor Gnawed Den (600) with the five-floor Howling Den (30842). `scenes/dungeon_actions.py:205–220` drops only vanished floors for the current actor and scans the current location for postings. The older floor and boss tasks survived, as did an impossible sixth-floor posting at another hall.

The combat callback at 247–252 correctly rejected an old `made`. I supplied two valid-generation victory callbacks at the new site via the same handler as `scenes/combat_scene.py:201`. Lines 238–241 and 272–276 credited the old floor and boss by site alone. Both old titles appeared with “done” and progress 1 survived reopening. I did not play the intervening fights or cash the rewards. Separately, the old sixth-floor button was enabled. `#boardaccept` refused it and the player saw “The clerk strikes it from the board.” At `scenes/guild_actions.py:492–497` only the loaded list changed. The posting remained in storage. The final engine message claims a write that never persisted.

**Smallest fix.** Carry `made` on each generated quest and compare it at acceptance and credit. At reset, resolve affected held jobs and actual issuing boards by site and generation, then save edited boards. If work intentionally follows the site, reissue its terms and title explicitly. Keep the existing combat guard.

### P6 · Turning in a captive advances a hunt in the wrong place

**Reachable through play with an existing captive.** The game generated two four-bandit hunt terms, for the red badlands and the Greyhollow foothills. The character held both. The probe used the game's `Captive` record and `make_prisoner` in the foothills, moved the escort to Parth, then played “I hand Harlan over to the watch.” The plan correctly selected Harlan. The first job advanced to 1/4 in the red badlands. The foothills job stayed at 0/4 after reopening.

The owner chose handover as the time to count a live bounty (`GOALS.md:264`). `services/fight.py:178–188,1203–1229` receives the capture place, but the resulting captive carries no site. `scenes/combat_scene.py:1852–1859` passes it to `scenes/arc_actions.py:455–460`, which retains level and creature. Handover at 877–880 increments the first unfinished creature match. The ordinary fight tally uses the job's place at `scenes/guild_actions.py:590–611`. The probe checked that location test at capture. The player got 72 and “It counts toward your bounty.” The narration request at 890 names the handover, without identifying the credited job. The receipt hides the error until the player checks progress. No full encounter was simulated.

**Smallest fix.** Preserve capture location, including the relevant parent site, and any bound job ID on the prisoner. At handover credit only a job eligible at capture. Keep the owner's timing. If the intended rule is that any bandit counts anywhere, the location in the generated terms and the ordinary tally would need reconciling.

### P7 · A merchant remembers an unlinked disguise as the ordinary buyer

**Reachable through play.** At the trading square the player bought a healing draught, went to Parth, used `#disguise head as Grey Heron` out of the seller's sight, returned and bought the same ware again. The probe checked that the seller had not linked the faces. Both transactions charged 150. The second receipt showed the correct item and a purse of 700.

`scenes/shop_actions.py:375–388` publishes the trade. `engine/reactions.py:158–175,183–193` resolves the observed face and passes it through `engine/memory.py:97–108`. `storage/campaign.py:1266–1280,1301–1320` merges on NPC, kind and topic. The subject and text check for trade is behind a disabled switch. On reopen the merchant had one trade row, subject `player`, count 2, instead of one each for `player` and `persona:player`. This is a memory write error. The receipt was accurate. Whether the merchant would later say anything revealing is unknown.

**Smallest fix.** Include the observed subject in the merge key for subject-specific memories and preserve different transaction facts when consolidating trades. The stricter trade comparison already exists at 1309–1313. The probe gives a reason to use that comparison independently of the wider purchase trial. Keep genuinely subjectless shared memories separate.

## Future callers and prepared exceptional states

These are **future caller** findings. Each entry gives the bad handoff, the actual result and the limit on reachability. The [game caller index](#game-callers) lists the direct sites for each group. Unless stated otherwise the proof injects the bad argument directly. There was no player request, interpretation or narrator error to diagnose for those calls. A prepared access path is identified explicitly where a real command follows the setup.

### F1 · Paying for someone else's mount or equipment

* `engine/mounts.py:65–78` accepts the recipient and payer separately. [direct.py](direct.py) `owners` gave the host a palfrey and charged the guest 60,000. The sole game caller at `scenes/mount_actions.py:95–106` gets both from one customer. **Fix** by deriving the character from the recipient.
* `engine/enchanting.py:139` and `engine/equipment.py:65` accept an item independent of the wearer's saved possessions. In `kit` the host spent 600 and wore an enchanted copy of a guest hood. The guest retained the unenchanted original with the same UID. `scenes/world.py:3194–3205,3225–3242` and `scenes/gear_actions.py:141–151` select from the character and the enchant confirmation checks the quote. **Fix** by resolving the UID to the unique current owned item in the allowed inventory or equipment slot before applying the effect.

### F2 · Wage and sale credits can be separated from the work or debit

* `scenes/work_actions.py:283–307` accepts an independently supplied actor, employer and work offer. `direct.rewards` closed a guest's Lina job and paid the host 73 under Ruth's name. The notice and narration instruction use the supplied employer. Callers at 256–279 and `scenes/work_barter.py:452–468` select the addressed offer for the present employer. **Fix** by comparing the active offer reference, holder, face and worker again before advancing time.
* `scenes/shop_actions.py:698–725` accepts the sold item and payment after the debit should have happened. The same probe gained another 21 and kept the torch. Both calls at 673 and 695 follow the debit in `settle_sale`. **Fix** by keeping the credit inside that settlement or passing its actual removed pieces and computed total exclusively.

### F3 · A seller or recipient can be absent

`direct.trades` called `scenes/shop_actions.py:302` with a stale merchant after the saved NPC moved. The purchase charged the buyer and the seller was saved back at the square. At 450 a current UID on a geographically remote shelf could still be bought. `scenes/inventory_actions.py:1496–1522` transferred a torch to an absent recipient when supplied as confirmed. `storage/campaign.py:1241–1251` can fall back to creating the seller during restock, which `direct.residents` did with a missing ID.

The normal selection at `scenes/shop_actions.py:1367–1383`, typed purchase and rest paths at `scenes/world.py:6493–6514,7019–7027`, and gift confirmation at `scenes/inventory_actions.py:1478–1493` use the local cast. Shelf withdrawal at `storage/campaign.py:1253–1264` refreshes the named seller and consumes the UID only once. It cannot establish buyer proximity. I found no ordinary command supplying the detached seller used here. **Fix** by reloading the counterparty at settlement, checking current presence and offer terms, and treating a missing restock row as unavailable. Keep creation on the population path.

### F4 · Pack, use and ground helpers trust the supplied collections

`engine/inventory.py:228,636–658,740–762` changes the supplied collection or place. `direct.collections` moved a torch out of a detached copy and credited the guest, then placed the same UID on Parth ground. All three holdings persisted. `scenes/inventory_actions.py:358,394` also accept a ready credit or consumed item. `direct.use_and_credit` healed the host and granted one torch with no debit to the guest. Adding to a pack normally allocates a new UID, so that probe checks quantity.

The ordinary use path takes the exact lot at 665–671, gift transfer uses the current pack at 1513, and pickup debits the local ground at 886. No normal caller was found passing the detached collection in these examples. **Fix** at transfer boundaries by resolving both holders and the current location, then using the actual debit as the effect or credit. Keep list arithmetic local. The related item, key and companion helpers in the index depend on that same selection. I did not establish another independent fault in each helper.

### F5 · Reused object references, missing places and stale entities

`direct.objects_and_places` exercised four distinct assumptions.

| Write and consequence | Can the current game supply it? | Smallest fix |
| --- | --- | --- |
| `engine/entities.py:178–195` and `storage/campaign.py:527,548` accept a primary key as the identity of the current row. Reusing a key replaced the entity. Moving an old copy put the first one back. | Callers normally allocate or look up a reference. Legal lifecycle transitions alone do not detect a stale copy. | Separate new insertion from replacement and compare the live kind, state and generation for update or delete. |
| `engine/objects.py:182,258,274–300` accepts an old object. Configuration erased a guest holder, drop wrote a nonexistent destination and a stale bell deleted a new bell at the same ref, instances 1 and 2. `displace` at 321 also uses the supplied place and anchor ref. | Normal object actions resolve a current selection. I had to retain a copy across a move or recreation. | Compare current instance, holder, location and expected condition before changing anything, including linked placements. |
| `engine/objects.py:99–123,306–318` accepted an unknown owner and place. An empty place removed old balls in two locations because `storage/campaign.py:559–566` omits empty filters. | Both trim calls come from creation or drop. I found no ordinary call passing an empty location. | Refuse blank scope before trimming and require a known static or currently registered dynamic place. Validate any nonempty owner by its kind. |
| `engine/act.py:1331–1369` trusts the supplied target map. A remote clay bowl broke from another site. | The two calls inside act resolution use the prepared targets. The probe bypassed target preparation. | Reconfirm reach, identity and instance for each applied change. Apply the same check before dependent feature or person effects. |

### F6 · Residents, custody, escorts, carriers and stock

* `engine/pulse.py:913–941` uses the supplied NPC's old location. `direct.residents` left one person listed in Parth and Greywood. Taking the stale person out left a resident entry. `storage/campaign.py:1069–1081,1266–1276` then let a queued older NPC undo a newer move. Movement normally receives a loaded resident. The full deferred save originates at `npc/life.py:769`. I forced the intervening move. **Fix** by comparing the saved origin and changing both resident lists together. Queue just the intended changed fields.
* `engine/along.py:28,41,81` validates map range but accepted a nonexistent escort owner and moved the person on the resulting link. `engine/situation_parts.py:217,231` credited and debited goods for a missing stock holder. `engine/shared_support.py:235–241` checked a cart's holder and origin but accepted a missing destination. `storage/campaign.py:1173–1182` also persisted a synthetic place with that name. See `direct.residents` and `direct.objects_and_places`. The current callers use the escorting actor, situation cast or journey route. **Fix** by checking the live owner, NPC and link against the relevant campaign records and the destination against the current map, including road stops.
* `scenes/arc_actions.py:894–905` will release another actor's captive when given the NPC. `direct.custody` left the guest's prisoner list pointing to a removed person. The escape paths at 484, 783 and 794 start with owned escorts. The other callers normally use the current prisoner's list but are vulnerable to P1 within that list. **Fix** by requiring the live captive's owner, linked NPC, status and character entry to agree before removal.

### F7 · Two ways to change the wrong promise

* `engine/obligations.py:32–46,89–91,101–120` generates a unique row ref but looks up the first open row with a business key alone. `direct.keys` deliberately gave two characters the same quest key. `#questabandon` removed the host job, broke the guest obligation and left the host obligation active. The four lookups are abandonment, turn-in, disappearing floor and NPC removal. I did not observe a naturally duplicated quest ID. **Fix** by retaining the obligation ref on acceptance, or requiring a unique owner, family and key match. Check the holder of an optional NPC before writing memory.
* `scenes/guild_actions.py:173–182,306–309,882–890` and `ui/gui/web/game_panes.js:368` pass only the requester ID. `records.stale_board` replaced a shown wolf offer with a boar offer from the same person before replaying the old `#boardrequest`. Play accepted the boar. I did not establish that the UI leaves the old button usable across that update. **Fix** by including the displayed offer ref and verifying that exact offer is still addressed to this actor.

### F8 · Rewards and world changes can follow the open scene

* `scenes/arc_actions.py:681–716` pays the scene character and falls back to rank F if no matching job exists. `records.arc_pay` closed the guest's arc, credited 375 to the host and left the guest at zero progress. Confrontation and the fight callback normally work from the owned arc at 123–129, 352 and 378–395. **Fix** by requiring the live active arc and matching owned quest before marking nodes or paying.
* `engine/events.py:683–734,750–783` records contributors but awards reputation and the grand reward through the scene. `records.endings` recorded a guest-only deed and gave the host 9,000. `read_end` can pass contributors at 635. The current game has one primary actor. **Fix** by resolving the eligible recipient from the completion record before paying. How a party shares rewards remains an owner decision.
* `engine/events.py:1352–1395` empties the town event queue and looks up the active character's home. `records.endings` showed a host without a house consuming a town fall before the guest homeowner could process it. The probe establishes lost processing. The roll to determine damage is probabilistic. **Fix** by applying a town event to each affected owner before removing it.
* `engine/drift.py:263–295` computes standing decay from the ambient row and returns amounts without an owner. `records.drift_owner` applied the host's change to the guest, who went from neutral to −0.5. `scenes/world.py:813–823` normally computes and applies in one scene. **Fix** by returning the source character with the adjustment and checking it before application.

### F9 · The same character name can denote an old copy or the wrong physical slot

* `engine/session.py:135–152` checks that a character can be bound, then builds the scene around the caller's object. On a standard unversioned campaign a stale guest scene running `#quests` lost a newer torch. `records.matching_name` also showed `storage/campaign.py:773–782` replacing the guest object's identity on a direct refresh under the host. Typed turns refresh at `scenes/world.py:2842–2844`. Commands refresh conditionally at 1572. **Fix** by selecting the current row at scene attachment and checking both the bound slot and stored character before refreshing.
* `scenes/gear_actions.py:19–31` passes the actor ID as an explicit storage key. `records.renamed` put character `traveller` in the primary physical row. `character_rows` correctly located it at `storage/campaign.py:679–692`, yet a real `#gearequip` left **two** physical rows containing `traveller` on reopen. `storage/playerstable.py:97–104` upserts by the supplied key. I found no ordinary in-game character-ID rename. The F9 table lists every explicit-argument call, including conditional ones. Only the gear path was exercised for this split. **Fix** by translating an existing logical ID to its unique physical slot before writing, with creation explicit. The older single-row backend at 59 refuses alternate keys.

### F10 · A failed character binding leaves the previous context active

`storage/campaign.py:679–692,850–855,1152–1158` uses the ambient slot for talk and story. `records.side_rows` first verified correct separation, then ignored a failed binding. That replaced host story and cleared host talk. Calling `clear_question()` under a guest cleared the common host question at 918–927. A conflicting embedded owner at 905–916 can make a stored question unreadable by the intended character.

`run` and `play` check their binding result. Current questions pass the acting ID at `scenes/world.py:3464–3465`. At 1857, 1873 and 2269 the receipt and rollback contexts ignore the Boolean but normally already have a valid actor. I found no ordinary invalidation there. **Fix** by requiring a successful binding at those writes and checking a supplied question owner against the embedded one. Clear by explicit character.

### F11 · Shared continuation rows lack a participant check

`storage/campaign.py:1118–1150` has one fight and one notice per key. `records.fights` began a real stub fight with a wolf. Under a second character, `scenes/combat_scene.py:421–434` resumed the same host fighter and the store could clear the fight. Opening calls resume at `scenes/world.py:1381–1389`. `let_fight_go` has a migration caller only. `records.side_rows` also showed a guest consuming the one-shot notice and replacing visitors, telling and deferred work at `storage/campaign.py:862,878,882,936`.

The current primary scene can use these singletons. Cross-character harm needs an independently driven second scene. **Fix** by checking fight membership before resume or clear and retaining shared fight data for its actual participants. Scope private continuation rows to their owner. Keep intentionally common events shared, with delivery tracked for each intended recipient.

### F12 · A memory number can edit a different holder

`storage/campaign.py:819–837` updates dirty hire memories by row number. `forget_memory` at 1371 also accepts the row number alone. `records.memory_rows` gave a hire an NPC's memory ID, edited that NPC's text and then forgot the row. This proof used a fabricated ID. The current hire saver normally receives a loaded window. P3 separately proves that windows can coincide. No game caller of `forget_memory` was found. **Fix** by matching both the memory ID and holder, and by checking the expected subject for private rows. `set_memory_state` at 1292 already scopes lookup to NPC, kind and topic.

### F13 · Input history and private facts accept an unregistered character

`records.ledgers` persisted records for `absent`, with no player row. `storage/input_outcomes.py:86,102,110,130` checks the request key, state and payload. It attached a different actor's operation rows to the running input, although 116–123 correctly withholds private result fields. `storage/campaign.py:967,1016,1378` checks operation revision or uses operation ID or caller-supplied attribution. It recorded an absent actor and let the probe dismiss the pending operation by ID. `storage/action_programs.py:41` and `storage/contract_pages.py:22,37` accepted an absent program owner or witness after the probe installed the trial tables in scratch. Acknowledgement does match viewer plus operation. `engine/notes.py:243` and `engine/quarry_evidence.py:7` saved hint and quarry entries for the absent character.

Normal callers use the admitted input, scene or participant list. No player path to the manufactured character was found. **Fix** by resolving actors and viewers at admission, checking the executing actor against the input for personal effects and matching the intended viewer at acknowledgement. Preserve explicit world operations, genuine witness pages and NPC journal actors.

### F14 · Replacing an old collection discards newer facts

`records.snapshots` wrote a deed labelled with a nonexistent actor through `engine/deeds.py:35`, then restored an older world snapshot. It also lost a newer ground credit through `storage/campaign.py:1178` and intervening entries through the whole-collection setters at 602–667. The table names each one. These include arcs, dungeons, pending acts, rulings, fall warnings, notes, discoveries, invitations and quarry data. This is the same record identity at different revisions. It requires a stale writer. I introduced that ordering directly and did not prove live concurrent writers. A campaign-wide collection is valid in itself.

**Smallest fix.** At a caller that retains a snapshot across another write, reload the current collection and change just the matching entry, or compare its expected revision. Validate a named personal deed author at its source. Keep the existing operation revision guard.

## Safe on the paths checked

The S tables list checks and adjacent writers that appeared in the same search. **No change** for these specific decisions. These results are scoped to identity. They do not certify unrelated game rules.

* **S1 · Current ownership or membership is checked.** `engine/holding.py:528–574` checks the operation actor, active row, owner, live lot and identity. I found only support callers of `move`. `engine/mounts.py:54` rides from owned mounts. `engine/equipment.py:78` removes the wearer's slot. `engine/mercy.py:55,94` requires a local fallen target or an eligible custody choice. `engine/standing.py:231–255` requires the matching actor and public subject for the deed. Ferry, folio, physical placement and road relief compare the active operation or bound participant with the selected action. Those checks do not establish that the corresponding trials are enabled for ordinary players.
* **S2 · Selection narrows the write.** `scenes/guild_actions.py:613–619,726–795` checks the delivery or job against the acting character, addressee, completion and stock before progress or payment. Its later obligation close still has F7's key risk. `scenes/shop_actions.py:523,618,638` rebinds the sale and its lots before debit. `engine/shared_support.py:149,270` checks a real participant and the relevant site or actor row. Quarry marking uses the acting character's choices. Publication tracks the actor and source. The current fight tally checks site. P6 is a separate handover path.
* **S3 · One already selected record.** The listed character, NPC, party, pool, law, reputation, ability, spell, material and skill helpers generally mutate their given model, bag or nested record. Some deliberately work on new characters or not-yet-saved objects. Their game callers select the participant or site. I found no further concrete cross-owner write through those paths. Independent defects in a caller, such as choosing the wrong hire or giving experience to the wrong scene, are ranked at that caller. Requiring every such helper to load a campaign would also break valid construction and in-progress updates.

The probes include controls. A duplicate source UID did not move. Missing ground stock was rejected. A second withdrawal of the sold UID failed. Correct guest binding separated stories and conversations. A mismatched saved row failed the explicit freshness check in `require_current_player`. A changed input payload failed to start. A stale fight generation gave no dungeon credit.

## Known cases excluded from the count

* `engine/purse.py:130` · Known caller-supplied character in `move`.
* `engine/objects.py:239` · Known caller-supplied holder in `take`.
* `storage/campaign.py:784` · Known implicit slot at `scenes/world.py:1830`. F9 concerns a separately supplied explicit key.

## Scope and reproduction

I searched **all 327 tracked Python files** under `engine/` (209), `scenes/` (105) and `storage/` (13) on the requested commit. I indexed definitions, imports, attribute and subscript writes, mutating collection methods, SQL and persistence calls. I followed candidate writes through their callers, checking explicit actor and object arguments, ambient scene and slot defaults, membership, reused keys, stale snapshots, closure and removal, reward and transfer paths, and owner fields on memory and continuation records. I checked the relevant defaults and experimental switches and compared the UI commands with the scene dispatcher.

The baseline caller pass parsed 1,508 tracked Python files outside `docs/` and `.claude/`. It included services, NPC code, UI Python, tools, simulations and replay scripts. I followed entry points and selected UI JavaScript, data and design references for context. I did not audit every system outside the three requested directories, every browser event, or every local assignment as a separately callable game operation. I did not include writers from other commits, load existing saves, simulate concurrent human sessions, test migration histories, run the suite or contact a live model. The report does not establish frequency, live interpretation quality or every possible dynamic dispatch. No finding relies on a rejected prose draft.

Run the three probe files individually from this worktree's root with Python 3.12 or newer. The runs here used Python 3.14 with assertions enabled.

```powershell
$env:PYTHONUTF8 = "1"
python -B docs/measure/2026-12-17_identity_writes/ordinary.py
python -B docs/measure/2026-12-17_identity_writes/direct.py
python -B docs/measure/2026-12-17_identity_writes/records.py
```

[Scratch setup](scratch.py) sets `MERAVIA_SAVES` and `MERAVIA_LOGS` to a temporary directory before importing game code, disables the server and installs `simlib.Stub`. Each case opens a separate scratch campaign. [Ordinary play](ordinary.py) supplies deterministic typed plans and uses pane commands through `play`. It checks operation failures, state and console output. [Direct calls](direct.py) deliberately separates owners, items, entities and sources. [Record checks](records.py) exercises exceptional saved states, continuation data and attribution. The road observer reads stack frames at return without replacing game functions. No probe edits a game file.

**All three scripts exited 0 on acda4371.** Assertions describe the observed faults and controls. A corrected build should fail the corresponding reproduction assertion. The scripts print the outcomes and clean up scratch data at exit. Stored outcomes are identified explicitly above. Narrator inputs are traced at the call sites. Quoted player-visible lines are captured engine messages. Stub filler is not evidence about live prose.

## Caller index

The group IDs connect each finding to its definitions and callers. Entries are file and source line at the audited commit. A comma adds another call in the same file. A star marks a manually traced dispatch site. The two `put` and two world `save` implementations share interface calls. The selected backend depends on the save version. Helper and guard rows document context and do not each represent an additional defect.

These are all matching direct call sites I found, grouped by file. I resolved imported aliases, separated same-named methods by receiver and checked action dispatch, roster dispatch, quest factories, fight callbacks and event subscriptions. The Python index is static. A receiver resolved only at runtime, a callback installed by another module or an aliased method can escape it, and support-code receiver matches are less certain. The table excludes this audit's own probes. An arrow continues the preceding row.

### Game callers

#### P1 in game code

| Definition | Direct callers |
| --- | --- |
| `scenes/arc_actions.py:497` `ArcActions.prisoner_here` | `scenes/arc_actions.py:867,916` `scenes/world.py:6899` |
| `scenes/arc_actions.py:864` `ArcActions.on_hand_over` | `scenes/world.py:4064*` |
| `scenes/arc_actions.py:894` `ArcActions.drop_prisoner` | `scenes/arc_actions.py:484,783,794,885,946` |
| `scenes/arc_actions.py:915` `ArcActions.on_release` | `scenes/world.py:4064*` |
| `scenes/arc_actions.py:931` `ArcActions.execute_prisoner` | `scenes/world.py:6901` |
| `scenes/arc_actions.py:934` `ArcActions.settle_prisoner` | `scenes/arc_actions.py:929,932` |
| `scenes/world.py:6888` `WorldScene.on_attack` | `scenes/world.py:4064*,6568,6939,6959` |

#### P2 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/obligations.py:67` `presented` | `engine/obligations.py:79` `scenes/work_actions.py:49,239` `scenes/work_barter.py:345` `scenes/world.py:5903,6077` |
| `engine/obligations.py:76` `addressed` | `engine/truth.py:316` `scenes/audit_actions.py:37` `scenes/guild_actions.py:173,864,884` `scenes/spoken_commitment.py:22` `scenes/work_actions.py:253,258` `scenes/work_barter.py:234,453` |
| `scenes/guild_actions.py:109` `GuildActions.refresh_board` | `scenes/guild_actions.py:103,106` |
| `scenes/guild_actions.py:133` `GuildActions.board_data` | `scenes/guild_actions.py:210` `scenes/world.py:5109` |
| `scenes/guild_actions.py:278` `GuildActions.board_click` | `scenes/world.py:4585` |
| `scenes/guild_actions.py:443` `GuildActions.pick_posting` | `scenes/guild_actions.py:470,534` |
| `scenes/guild_actions.py:465` `GuildActions.on_accept_quest` | `scenes/guild_actions.py:297` `scenes/world.py:4064*` |
| `scenes/guild_actions.py:867` `GuildActions.record_quest_offer` | `scenes/world.py:6076` |
| `scenes/guild_actions.py:882` `GuildActions.take_personal` | `scenes/guild_actions.py:309,475` |

#### P3 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/party.py:40` `roster` | `engine/party.py:240` `scenes/party_actions.py:82` |
| `engine/party.py:201` `new_hire` | `services/party.py:80` |
| `engine/party.py:276` `after_fight` | `services/fight.py:1037` |
| `engine/party.py:352` `remember` | `engine/party.py:285,290,297` `engine/quirks.py:373,433` `engine/severity.py:97` `scenes/banter_actions.py:786,787` `scenes/inventory_actions.py:1175,1205` `scenes/party_actions.py:882,884` `scenes/quirk_actions.py:330,351,369,374,436,447,457,465` `services/party.py:112,164` |
| `engine/reactions.py:73` `Reactions._hire_entity` | `engine/reactions.py:91,104` |
| `scenes/guild_actions.py:189` `GuildActions.board_hires` | `scenes/guild_actions.py:186` |
| `scenes/party_actions.py:76` `PartyActions.party_roster` | `scenes/guild_actions.py:201,287` `scenes/party_actions.py:113` |
| `scenes/party_actions.py:350` `PartyActions.party_hire` | `scenes/guild_actions.py:292` `scenes/party_actions.py:127*` |
| `scenes/party_actions.py:476` `PartyActions.hire_by_id` | `engine/entities.py:68` `scenes/custody_give.py:120` `scenes/custody_return.py:45` `scenes/inventory_actions.py:694,698,1264,1315,1485` `scenes/mentor_actions.py:376` `scenes/plan_repairs.py:164,170` `scenes/world.py:479,2461,5828` |
| `services/party.py:70` `PartyService.hire` | `scenes/party_actions.py:365` |
| `storage/campaign.py:819` `CampaignStore._save_hire_memories` | `storage/campaign.py:811` |

#### P4 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/pulse.py:948` `remove_npc` | `engine/arrival_people.py:125` `engine/events.py:202,236,885,1304` `engine/pulse.py:854` `scenes/arc_actions.py:902` `scenes/road_actions.py:64` |
| `scenes/road_actions.py:54` `RoadActions.leave_road` | `scenes/road_actions.py:262,485` `scenes/world.py:926` |
| `scenes/world.py:808` `WorldScene.run_pulse` | `scenes/camp_actions.py:75` `scenes/world.py:1176,4116` |
| `scenes/world.py:913` `WorldScene.enter` | `engine/invitations.py:144` `scenes/explore_actions.py:92` `scenes/field_actions.py:141,1244` `scenes/orenna_actions.py:105,134` `scenes/road_actions.py:77` `scenes/world.py:343,1328` |

#### P5 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/dungeons.py:39` `generate` | `scenes/dungeon_actions.py:29` |
| `engine/quests.py:443` `_delve` | `engine/quests.py:251*` |
| `engine/quests.py:453` `_dungeon_boss` | `engine/quests.py:251*` |
| `scenes/dungeon_actions.py:17` `DungeonActions.ensure_dungeons` | `scenes/camp_actions.py:74` `scenes/orenna_actions.py:101` `scenes/world.py:1174,4115` |
| `scenes/dungeon_actions.py:60` `DungeonActions.save_dungeon` | `scenes/dungeon_actions.py:228,265,270,284` `scenes/field_actions.py:614,947` |
| `scenes/dungeon_actions.py:205` `DungeonActions.void_dungeon_contracts` | `scenes/dungeon_actions.py:40` |
| `scenes/dungeon_actions.py:222` `DungeonActions.chamber_cleared` | `scenes/dungeon_actions.py:133,153,193,286` |
| `scenes/dungeon_actions.py:247` `DungeonActions.dungeon_fight_over` | `scenes/combat_scene.py:201` |
| `scenes/guild_actions.py:90` `GuildActions.ensure_board` | `engine/truth.py:486` `scenes/guild_actions.py:137,255,294,469` `scenes/passive_hooks.py:364` |

#### P6 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/quests.py:305` `_hunt` | `engine/quests.py:253*` |
| `engine/quests.py:323` `_bounty` | `engine/quests.py:253*` |
| `engine/quests.py:336` `bounty_for` | `engine/quests.py:333,355` |
| `scenes/arc_actions.py:426` `ArcActions.make_prisoner` | `engine/mercy.py:129` `scenes/arc_actions.py:410,732` `scenes/combat_scene.py:1858` |
| `scenes/guild_actions.py:601` `GuildActions.contract_here` | `scenes/guild_actions.py:592` |

#### P7 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/memory.py:97` `keep` | `engine/circumstance.py:47` `engine/identity.py:21` `engine/invitations.py:117` `engine/matters.py:127` `engine/moments.py:292` `engine/obligations.py:117` `engine/presence.py:175,191` `engine/reactions.py:189` `engine/situation_parts.py:1238,1295` `npc/life.py:693,705,709` `scenes/compound_turn.py:208` `scenes/contract_dialogue.py:245` |
| ↳ | `scenes/custody_return.py:346` `scenes/world.py:6296` |
| `engine/reactions.py:158` `Reactions.memories` | `engine/reactions.py:41*` |
| `engine/reactions.py:183` `Reactions.remember` | `engine/reactions.py:175,180` |
| `storage/campaign.py:1301` `CampaignStore._keep_row` | `storage/campaign.py:1280` |

#### F1 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/enchanting.py:139` `enchant` | `scenes/world.py:3205` |
| `engine/equipment.py:65` `equip` | `scenes/gear_actions.py:151` `scenes/world.py:3242` |
| `engine/mounts.py:65` `buy` | `scenes/mount_actions.py:106` |
| `scenes/gear_actions.py:141` `GearActions.gear_click` | `scenes/world.py:4587` |

#### F2 in game code

| Definition | Direct callers |
| --- | --- |
| `scenes/shop_actions.py:638` `ShopActions.settle_sale` | `scenes/inventory_actions.py:1935,1957` `scenes/shop_actions.py:1131,1434` |
| `scenes/shop_actions.py:698` `ShopActions.finish_sale` | `scenes/shop_actions.py:673,695` |
| `scenes/work_actions.py:283` `WorkActions.finish_wage_work` | `scenes/work_actions.py:279` `scenes/work_barter.py:468` |

#### F3 in game code

| Definition | Direct callers |
| --- | --- |
| `scenes/inventory_actions.py:1496` `InventoryActions.give_goods` | `scenes/inventory_actions.py:1283,1298,1380,1493` |
| `scenes/inventory_actions.py:1832` `InventoryActions.ensure_stock` | `scenes/inventory_actions.py:1846` |
| `scenes/inventory_actions.py:1903` `InventoryActions.buy_from_stock` | `scenes/world.py:6508` |
| `scenes/shop_actions.py:302` `ShopActions.buy_ware` | `scenes/shop_actions.py:1373` `scenes/typed_market.py:157` `scenes/world.py:6514,7027` |
| `scenes/shop_actions.py:413` `ShopActions.fulfill_ware` | `scenes/lodging_agreement.py:267` `scenes/shop_actions.py:374` `scenes/work_barter.py:403` |
| `scenes/shop_actions.py:450` `ShopActions.buy_stock_item` | `scenes/inventory_actions.py:1910` `scenes/shop_actions.py:1380` `scenes/typed_market.py:160` |
| `scenes/shop_actions.py:1345` `ShopActions.buy_selection` | `scenes/shop_actions.py:1426` |
| `storage/campaign.py:1230` `CampaignStore.refresh_merchant_stock` | `scenes/inventory_actions.py:1835` `storage/campaign.py:1250,1257` |
| `storage/campaign.py:1241` `CampaignStore.save_merchant_restock` | `scenes/inventory_actions.py:1838` `storage/campaign.py:1079` |
| `storage/campaign.py:1253` `CampaignStore.take_merchant_stock` | `scenes/law_actions.py:181` `scenes/shop_actions.py:473` |

#### F4 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/inventory.py:228` `add` | `engine/holding.py:499` `engine/purchase_writes.py:213` `scenes/inventory_actions.py:364,1560,1562` `scenes/road_actions.py:892` |
| `engine/inventory.py:584` `take` | `scenes/field_actions.py:562` |
| `engine/inventory.py:636` `move_lots` | `engine/inventory.py:664` `engine/shared_support.py:168` `scenes/custody_return.py:337` `scenes/guild_actions.py:790` `scenes/inventory_actions.py:1188,1513` |
| `engine/inventory.py:661` `take_item` | `engine/folio_seal.py:259` `engine/holding.py:418` `engine/inventory.py:587` `engine/shared_support.py:328` `scenes/inventory_actions.py:666,833,1406,1556,1584` `scenes/shop_actions.py:666,690` `scenes/spell_actions.py:130` `services/fight.py:911` |
| `engine/inventory.py:705` `remove_goods` | `scenes/inventory_actions.py:1695` |
| `engine/inventory.py:740` `ground_items` | `engine/holding.py:173,395,474` `engine/inventory.py:748` `engine/magic_sense.py:59` `scenes/inventory_actions.py:385,854` `scenes/work_actions.py:182` `storage/campaign.py:720` |
| `engine/inventory.py:747` `leave_on_ground` | `engine/holding.py:435` `engine/pulse.py:896` `engine/purchase_writes.py:224` `scenes/inventory_actions.py:373,840` `scenes/road_actions.py:642` |
| `engine/inventory.py:752` `take_from_ground` | `engine/holding.py:505` `scenes/inventory_actions.py:886` |
| `scenes/inventory_actions.py:358` `InventoryActions.to_pack` | `engine/events.py:797` `scenes/combat_scene.py:1643` `scenes/dungeon_actions.py:183` `scenes/field_actions.py:872,1183` `scenes/guild_actions.py:831` `scenes/inventory_actions.py:760,888,1588,1665,1668,1703,1764,1827` `scenes/law_actions.py:184,191` `scenes/mentor_actions.py:705,722,727` `scenes/part_actions.py:933` `scenes/passive_hooks.py:290,316` `scenes/property_actions.py:175` `scenes/shop_actions.py:425,432,483` |
| ↳ | `scenes/work_actions.py:371` |
| `scenes/inventory_actions.py:394` `InventoryActions.consume` | `scenes/inventory_actions.py:671` |
| `scenes/inventory_actions.py:489` `InventoryActions.receive_key_item` | `scenes/world.py:6083` |
| `scenes/inventory_actions.py:719` `InventoryActions.use_on` | `scenes/inventory_actions.py:663` |
| `scenes/inventory_actions.py:966` `InventoryActions.give_coin_gift` | `scenes/inventory_actions.py:964,1291` |
| `scenes/inventory_actions.py:1158` `InventoryActions.give_to_hire` | `scenes/inventory_actions.py:736,1285,1326,1487` |

#### F5 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/act.py:1331` `apply` | `engine/act.py:1238,1254` |
| `engine/act.py:1377` `_person` | `engine/act.py:1369` |
| `engine/entities.py:178` `begin` | `engine/along.py:37` `engine/features.py:318` `engine/objects.py:110` `engine/obligations.py:44` `engine/reactions.py:84` `engine/situation_parts.py:227` `scenes/arc_actions.py:462` |
| `engine/entities.py:190` `move` | `engine/along.py:46,56,64,76,91` `engine/features.py:328` `engine/mercy.py:112` `engine/objects.py:254,268,270,294` `engine/obligations.py:111` `engine/reactions.py:98,106` `engine/situation_parts.py:244,1748` `scenes/arc_actions.py:777,899` `scenes/part_actions.py:786` |
| `engine/entities.py:199` `transition` | `engine/entities.py:193` `engine/purchase_writes.py:27` `scenes/contract_physical.py:328,359` `scenes/contract_ruling.py:195` |
| `engine/features.py:205` `change` | `engine/act.py:1348` `engine/physical_placement.py:370` `engine/registered_opening.py:138` `engine/world_improv.py:183` |
| `engine/features.py:303` `register` | `engine/features.py:351,362,410,420` |
| `engine/objects.py:99` `make` | `engine/markers.py:196` `engine/objects.py:138` `engine/ruling.py:308` |
| `engine/objects.py:182` `configure` | `scenes/physical_request.py:323` |
| `engine/objects.py:258` `drop` | `engine/holding.py:461` `engine/markers.py:198` `engine/physical_placement.py:391` `scenes/inventory_actions.py:792` |
| `engine/objects.py:274` `change` | `engine/act.py:1321,1364` `engine/deed_marks.py:178` `engine/holding.py:508` `engine/objects.py:317` `scenes/contract_ruling.py:159` `scenes/inventory_actions.py:759` `scenes/lodging_agreement.py:334` |
| `engine/objects.py:306` `trim` | `engine/objects.py:122,271` |
| `engine/objects.py:321` `displace` | `engine/act.py:1357` `engine/markers.py:200` `engine/objects.py:245,260,290` `engine/physical_placement.py:394` |
| `storage/campaign.py:527` `CampaignStore.save_entity` | `engine/act.py:1359` `engine/deed_marks.py:179` `engine/entities.py:185,194` `engine/features.py:236,326,333,373` `engine/ferry_order.py:126,197,198,219,316,317,358,384,415` `engine/folio_seal.py:65,93,94,115,280` `engine/markers.py:205` `engine/object_work.py:57` `engine/objects.py:121,191,330` `engine/physical_placement.py:163,165,295,398` `engine/ruling.py:297` `engine/shared_support.py:121,123,174,241,332` |
| ↳ | `engine/situation_parts.py:225,246` `scenes/arc_actions.py:789` `scenes/investigation.py:579` `scenes/lodging_agreement.py:194` `scenes/part_actions.py:815,892,913,919,931,1029` `scenes/shop_actions.py:779` |
| `storage/campaign.py:548` `CampaignStore.delete_entity` | `engine/objects.py:300` `engine/obligations.py:183` |

#### F6 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/along.py:28` `begin` | `scenes/arc_actions.py:849` |
| `engine/along.py:41` `set_down` | `scenes/arc_actions.py:812` |
| `engine/along.py:67` `take_up` | `scenes/arc_actions.py:802` |
| `engine/along.py:81` `end` | `scenes/arc_actions.py:859` |
| `engine/pulse.py:913` `move_npc` | `engine/along.py:45,90` `engine/drift.py:252` `engine/events.py:1299` `engine/pulse.py:847` `scenes/arc_actions.py:449` `scenes/mentor_actions.py:498` `scenes/world.py:6228` |
| `engine/pulse.py:925` `_leave_place` | `engine/pulse.py:916,938` |
| `engine/pulse.py:935` `take_out` | `scenes/mentor_actions.py:508` |
| `engine/shared_support.py:235` `move_carrier` | `scenes/road_actions.py:76` |
| `engine/situation_parts.py:217` `give_stock` | `engine/situation_parts.py:347,361` |
| `engine/situation_parts.py:231` `take_stock` | `scenes/law_actions.py:189` `scenes/shop_actions.py:431` |
| `storage/campaign.py:1069` `CampaignStore.save_npc_later` | `npc/life.py:769` `storage/campaign.py:1244` |
| `storage/campaign.py:1075` `CampaignStore.flush_later` | `scenes/world.py:1808,1843` |
| `storage/campaign.py:1178` `CampaignStore.save_place` | `engine/crossings.py:156,163` `engine/encounters.py:63` `engine/events.py:214,230,700,1190,1239,1318` `engine/holding.py:437,506` `engine/mentor.py:580` `engine/moments.py:125,198,279` `engine/objects.py:137,154` `engine/pulse.py:707,860,886,897,920,932,964` `engine/ruling.py:340` `engine/situation_parts.py:111` `engine/stakes.py:186` `engine/town_memory.py:85,95` |
| ↳ | `npc/life.py:171,204` `scenes/arc_actions.py:112,302,454,825,835` `scenes/combat_scene.py:1754` `scenes/dungeon_actions.py:218` `scenes/field_actions.py:829` `scenes/guild_actions.py:129,265,511` `scenes/inventory_actions.py:374,843,887` `scenes/law_actions.py:72,242,256` `scenes/party_actions.py:159,176,183` `scenes/road_actions.py:643,822` `scenes/work_actions.py:334,367` `scenes/world.py:4429` |
| ↳ | `services/fight.py:1194` |
| `storage/campaign.py:1266` `CampaignStore.save_npc` | `engine/act.py:1391` `engine/doings.py:86` `engine/drift.py:153` `engine/events.py:895,1298` `engine/invitations.py:120` `engine/matters.py:129,142,585` `engine/mercy.py:113` `engine/moments.py:207,247,273,294` `engine/motives.py:58` `engine/obligations.py:120` `engine/presence.py:177,194` `engine/pulse.py:632,640,673,749,839,843,865,922,940,958` |
| ↳ | `engine/reactions.py:193` `engine/road_rescue.py:52,67` `engine/ruling.py:337` `engine/situation_parts.py:108,305,1333,1662,1761` `engine/stakes.py:123,132,164,180` `engine/starts.py:99` `npc/life.py:164,247,376,571,628,758,767` `scenes/arc_actions.py:299,467,831` `scenes/check_actions.py:173,265` `scenes/compound_turn.py:210` `scenes/contract_dialogue.py:321` `scenes/custody_return.py:348` |
| ↳ | `scenes/field_actions.py:469,716,746` `scenes/gear_actions.py:26` `scenes/guild_actions.py:875,896` `scenes/inventory_actions.py:496,1121,1521,1812` `scenes/law_actions.py:65,597` `scenes/lodging_agreement.py:276` `scenes/mentor_actions.py:190` `scenes/party_actions.py:178` `scenes/seat_speech.py:78` `scenes/work_actions.py:242` `scenes/work_barter.py:376,384,408` `scenes/world.py:1182,6128,6297,6463,6731` |
| ↳ | `storage/campaign.py:1081,1251,1476` `storage/migrations.py:34,102,116` `world_check.py:51,60` |

#### F7 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/obligations.py:32` `open_` | `engine/situation_parts.py:1697` `scenes/guild_actions.py:276,518,873,891` `scenes/inventory_actions.py:1108` `scenes/lodging_agreement.py:191,256` `scenes/mentor_actions.py:675` `scenes/quirk_actions.py:412` `scenes/shop_actions.py:955` `scenes/typed_market.py:136` `scenes/work_actions.py:240` `scenes/work_barter.py:383` |
| `engine/obligations.py:89` `find` | `engine/pulse.py:974` `scenes/dungeon_actions.py:212` `scenes/guild_actions.py:546,809` |
| `engine/obligations.py:101` `close` | `engine/obligations.py:139,144,151,153,155,181` `engine/pulse.py:957,974` `engine/situation_parts.py:1657,1715,1751` `scenes/dungeon_actions.py:212` `scenes/guild_actions.py:546,809,890` `scenes/lodging_agreement.py:142,225,255,273` `scenes/quirk_actions.py:426` `scenes/shop_actions.py:951,1010,1071,1117,1133,1145,1219,1415` `scenes/typed_market.py:61,75,78,749,757,767,941` `scenes/work_actions.py:239,297` `scenes/work_barter.py:382,391,398,405,459` `scenes/world.py:5905` |
| `scenes/guild_actions.py:533` `GuildActions.on_abandon_quest` | `scenes/guild_actions.py:303` `scenes/world.py:4064*` |

#### F8 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/drift.py:263` `standing` | `engine/drift.py:72` |
| `engine/drift.py:291` `apply_player` | `scenes/world.py:818` |
| `engine/events.py:683` `finish` | `engine/events.py:424,635` |
| `engine/events.py:750` `grand_reward` | `engine/events.py:733` |
| `engine/events.py:787` `_grant` | `engine/events.py:769` |
| `engine/events.py:1352` `apply_player_events` | `scenes/world.py:822` |
| `scenes/arc_actions.py:139` `ArcActions.start_arc` | `scenes/guild_actions.py:530` |
| `scenes/arc_actions.py:372` `ArcActions.camp_fight_over` | `scenes/camp_actions.py:774` `scenes/combat_scene.py:202` |
| `scenes/arc_actions.py:681` `ArcActions.finish_arc` | `scenes/arc_actions.py:352,395` |

#### F9 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/session.py:135` `CampaignSession.scene` | `main.py:198` |
| `scenes/gear_actions.py:19` `GearActions.outfit_change` | `scenes/gear_actions.py:41,144` `scenes/world.py:3241,3250` |
| `scenes/world.py:1503` `WorldScene.customer_rows` | `scenes/world.py:1288,1304,1316,1567` |
| `storage/campaign.py:264` `_refresh_fields` | `storage/campaign.py:271,781` |
| `storage/campaign.py:679` `CampaignStore.character_rows` | `engine/ferry_order.py:142` `engine/folio_seal.py:79,238` `engine/holding.py:532` `engine/session.py:147` `engine/shared_support.py:154` `scenes/world.py:1505,1507,1510,1857,1873,2269,2842` |
| `storage/campaign.py:773` `CampaignStore.refresh_player` | `engine/folio_seal.py:82,241` `engine/physical_placement.py:351` `engine/shared_support.py:157` `scenes/contract_physical.py:262` `scenes/world.py:1573,2844,4488` |
| `storage/campaign.py:784` `CampaignStore.save_player (explicit argument only)` | `engine/court.py:84` `engine/mercy.py:114` `engine/quarry.py:153` `engine/standing.py:255` `scenes/arc_actions.py:468` `scenes/dungeon_actions.py:276` `scenes/field_actions.py:148,216` `scenes/gear_actions.py:31` `scenes/inventory_actions.py:889,1409` `scenes/law_actions.py:497` `scenes/mentor_actions.py:326,493,766,787,854` `scenes/road_actions.py:686` |
| ↳ | `scenes/work_actions.py:301,325` `scenes/work_barter.py:409` `scenes/world.py:1140,2169,2192` |
| `storage/playerstable.py:59` `RowPlayers.put` | `storage/campaign.py:814` `storage/migrations.py:313,339,365,396` |
| `storage/playerstable.py:97` `TablePlayers.put` | `storage/campaign.py:814` `storage/migrations.py:313,339,365,396` |

#### F10 in game code

| Definition | Direct callers |
| --- | --- |
| `scenes/world.py:2522` `WorldScene.save_talk` | `scenes/world.py:1826` |
| `storage/campaign.py:850` `CampaignStore.save_talk` | `scenes/world.py:2530,2538` |
| `storage/campaign.py:854` `CampaignStore.clear_talk` | `scenes/world.py:2535` |
| `storage/campaign.py:905` `CampaignStore.save_question` | `scenes/world.py:3464` |
| `storage/campaign.py:918` `CampaignStore.clear_question` | `scenes/contract_program.py:247,331` `scenes/contract_turn.py:168` `scenes/world.py:2371,2881,3480,3536,3553,3560,3567` `storage/migrations.py:326` |
| `storage/campaign.py:1157` `CampaignStore.save_story` | `scenes/work_barter.py:292` `scenes/world.py:395,399,1859,2058,4423` |

#### F11 in game code

| Definition | Direct callers |
| --- | --- |
| `scenes/combat_scene.py:304` `CombatScene.begin` | `engine/events.py:1430` `scenes/camp_actions.py:776` `scenes/dungeon_actions.py:158` `scenes/encounter_watch.py:182,292` `scenes/guild_actions.py:639` `scenes/mentor_actions.py:687,830` `scenes/orenna_actions.py:201,270` `scenes/road_actions.py:502` `scenes/trial_actions.py:135` `scenes/world.py:644,6893,7113` |
| `scenes/combat_scene.py:421` `CombatScene.resume` | `scenes/world.py:1383,2641,3106` |
| `scenes/world.py:2540` `WorldScene.save_visitors` | `scenes/world.py:1827` |
| `scenes/world.py:2547` `WorldScene.save_fight` | `scenes/world.py:1828` |
| `storage/campaign.py:862` `CampaignStore.save_visitors` | `scenes/world.py:2545` |
| `storage/campaign.py:878` `CampaignStore.save_telling` | `engine/telling.py:86` |
| `storage/campaign.py:882` `CampaignStore.clear_telling` | `engine/telling.py:88` |
| `storage/campaign.py:936` `CampaignStore.save_deferred` | `scenes/world.py:2664,2680,2682` |
| `storage/campaign.py:1118` `CampaignStore.save_combat` | `scenes/combat_scene.py:414,858,1136,1188,1470` `scenes/mentor_actions.py:690,833` `scenes/orenna_actions.py:218,230` `scenes/world.py:1389,2556` `services/fight.py:471,988,994` `storage/campaign.py:1149` `storage/migrations.py:40` |
| `storage/campaign.py:1127` `CampaignStore.leave_notice` | `storage/campaign.py:1150` |
| `storage/campaign.py:1132` `CampaignStore.take_notice` | `scenes/world.py:1379` |
| `storage/campaign.py:1139` `CampaignStore.let_fight_go` | `storage/migrations.py:258` |

#### F12 in game code

| Definition | Direct callers |
| --- | --- |
| `storage/campaign.py:1292` `CampaignStore.set_memory_state` | `engine/matters.py:228` `engine/situation_parts.py:1322` |
| `storage/campaign.py:1371` `CampaignStore.forget_memory` | None found |

#### F13 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/notes.py:243` `mark` | `engine/notes.py:240` |
| `engine/quarry_evidence.py:7` `keep_owner` | `storage/campaign.py:797` |
| `storage/action_programs.py:41` `record` | `scenes/contract_program.py:330` |
| `storage/campaign.py:967` `CampaignStore.commit_operation` | `scenes/world.py:1860` |
| `storage/campaign.py:1016` `CampaignStore.mark_shown` | `scenes/world.py:1279,1891,2049` |
| `storage/campaign.py:1378` `CampaignStore.journal` | `engine/pulse.py:945` `scenes/world.py:1712` |
| `storage/contract_pages.py:22` `save` | `scenes/contract_turn.py:191` `scenes/seat_speech.py:92` |
| `storage/contract_pages.py:37` `acknowledge` | `scenes/contract_turn.py:223` |
| `storage/input_outcomes.py:86` `InputOutcomes.reserve` | `scenes/world.py:1522` `ui/gui/handoff.py:207` |
| `storage/input_outcomes.py:102` `InputOutcomes.start` | `scenes/world.py:1525` |
| `storage/input_outcomes.py:110` `InputOutcomes.progress` | `scenes/world.py:1863` |
| `storage/input_outcomes.py:130` `InputOutcomes.finish` | `scenes/world.py:1534` |

#### F14 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/deeds.py:25` `add` | `engine/deeds.py:42` `engine/events.py:712` `engine/starts.py:150` |
| `engine/deeds.py:35` `log` | `engine/reactions.py:152` |
| `storage/campaign.py:602` `CampaignStore.save_world_state` | `engine/act.py:1409` `engine/deeds.py:43` `engine/events.py:197,430,616,651,890,1340,1361,1392,1406,1447` `engine/matters.py:162,212,234,276,296,401,437,502` `engine/mentor.py:585` `engine/moments.py:203` `engine/pulse.py:313` `engine/situation_parts.py:765,776,792,831,1617,1663,1729` `engine/stakes.py:196,232` `engine/standing.py:155,254` `engine/starts.py:106` `engine/world_improv.py:103` |
| ↳ | `scenes/arc_actions.py:651,709,755,952` `scenes/dungeon_actions.py:281` `scenes/explore_actions.py:150` `scenes/road_actions.py:246,557,834` `storage/migrations.py:345` |
| `storage/campaign.py:608` `CampaignStore.save_dungeons` | `scenes/dungeon_actions.py:44,62` `scenes/orenna_actions.py:100` |
| `storage/campaign.py:616` `CampaignStore.save_arcs` | `scenes/arc_actions.py:149,159,211,253,262,267,320,386,401,413,586,637,710,756` `scenes/camp_actions.py:126,405,442,766` `scenes/quest_site.py:193` |
| `storage/campaign.py:623` `CampaignStore.save_act_rulings` | `engine/act.py:431,448` |
| `storage/campaign.py:630` `CampaignStore.save_act_pending` | `engine/act.py:997,1050,1072,1079` |
| `storage/campaign.py:637` `CampaignStore.save_fall_warned` | `engine/act.py:524,534` |
| `storage/campaign.py:644` `CampaignStore.save_notes_shown` | `engine/notes.py:249` |
| `storage/campaign.py:652` `CampaignStore.save_discoveries` | `engine/pulse.py:902` `scenes/arc_actions.py:595` `scenes/explore_actions.py:87,144` `scenes/road_actions.py:828` |
| `storage/campaign.py:658` `CampaignStore.save_invitations` | `engine/invitations.py:140,166` |
| `storage/campaign.py:667` `CampaignStore.save_quarry_evidence` | `engine/mercy.py:38,66` `engine/quarry_evidence.py:14,56,69,144,167,242,311,321,336,351,374,398,436,452` |
| `storage/worldrow.py:76` `RowWorld.save` | `storage/campaign.py:603` |
| `storage/worldtables.py:174` `TableWorld.save` | `storage/campaign.py:603` |

#### S1 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/equipment.py:78` `unequip` | `scenes/gear_actions.py:157` `scenes/world.py:3251` |
| `engine/ferry_order.py:419` `execute` | `scenes/declaration_play.py:303` |
| `engine/folio_seal.py:232` `execute` | `scenes/declaration_play.py:301` |
| `engine/holding.py:528` `verify_move_row` | `engine/holding.py:554` `scenes/world.py:1825` |
| `engine/holding.py:541` `move` | None found |
| `engine/mercy.py:55` `heal` | `scenes/inventory_actions.py:1401` `scenes/world.py:6599` |
| `engine/mercy.py:94` `take_into_custody` | `scenes/field_actions.py:202` |
| `engine/mounts.py:54` `ride` | `scenes/mount_actions.py:50,58` |
| `engine/physical_placement.py:346` `execute` | `scenes/contract_physical.py:282` `scenes/placement_play.py:154` |
| `engine/road_rescue.py:112` `remove` | `engine/act.py:1181` `engine/road_rescue.py:178` |
| `engine/standing.py:231` `correct` | `scenes/standing_actions.py:160` |
| `storage/campaign.py:759` `CampaignStore.require_current_pack` | `engine/holding.py:538` `scenes/inventory_actions.py:614,1480` |
| `storage/campaign.py:766` `CampaignStore.require_current_player` | `scenes/world.py:2300` `storage/campaign.py:764,790` |

#### S2 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/quarry.py:142` `mark` | `scenes/field_actions.py:209,257` |
| `engine/quests.py:163` `_quest` | `engine/events.py:1184` `engine/mentor.py:158` `engine/quests.py:315,320,331,338,367,379,401,437,450,459,519,526,530,535` `engine/situation_parts.py:1691,1695` |
| `engine/shared_support.py:149` `bind_carrier` | None found |
| `engine/shared_support.py:270` `apply_work` | `scenes/support_actions.py:163` |
| `scenes/guild_actions.py:586` `GuildActions.tally_foes` | `scenes/combat_scene.py:1633` `scenes/guild_actions.py:584` |
| `scenes/guild_actions.py:613` `GuildActions.record_delivery` | `scenes/inventory_actions.py:1365` |
| `scenes/guild_actions.py:726` `GuildActions.turn_in` | `scenes/guild_actions.py:723,724` `scenes/inventory_actions.py:1277,1436` `scenes/offer_controls.py:119` `scenes/quest_handover.py:140` |
| `scenes/shop_actions.py:523` `ShopActions.bind_sale` | `scenes/inventory_actions.py:1930,1959` `scenes/shop_actions.py:655,869` |
| `scenes/shop_actions.py:618` `ShopActions.bind_lots` | `scenes/shop_actions.py:651` |
| `storage/campaign.py:1047` `CampaignStore.remember_publication` | `scenes/world.py:2038,2247,4102` |

#### S3 in game code

| Definition | Direct callers |
| --- | --- |
| `engine/afflictions.py:32` `apply` | `engine/effects.py:477` |
| `engine/circumstance.py:19` `set_mood` | `engine/act.py:1388` `engine/drift.py:172` `engine/events.py:894,1296` `engine/motives.py:47` `engine/pulse.py:637,842` `engine/situation_parts.py:304,1270` |
| `engine/circumstance.py:31` `set_concern` | `engine/matters.py:141` `engine/motives.py:45` `engine/situation_parts.py:302` `engine/stakes.py:122` `npc/life.py:272` |
| `engine/convo.py:51` `record` | `scenes/mentor_actions.py:318` `scenes/party_actions.py:890` |
| `engine/crafting.py:82` `raise_skill` | `scenes/inventory_actions.py:1708,1763` `scenes/work_actions.py:369` |
| `engine/crafting.py:107` `use_material` | `engine/enchanting.py:151` `scenes/inventory_actions.py:1751,1805` |
| `engine/crafting.py:124` `lay_out_stock` | `scenes/inventory_actions.py:1837` |
| `engine/law.py:142` `set_heat` | `engine/law.py:157,209,240` |
| `engine/law.py:154` `add_heat` | `engine/reactions.py:262` `scenes/law_actions.py:145` |
| `engine/law.py:238` `close_case` | `scenes/law_actions.py:570,636,656` |
| `engine/leveling.py:84` `gain_xp` | `engine/events.py:764` `scenes/arc_actions.py:627,697` `scenes/camp_actions.py:655` `scenes/guild_actions.py:806` `scenes/training_actions.py:103` `services/fight.py:1201` |
| `engine/loadout.py:115` `change` | `scenes/world.py:4517` |
| `engine/mentor.py:37` `set_stage` | `main.py:180` `scenes/mentor_actions.py:467,484,559,569,573,640,785,853,868` |
| `engine/mentor.py:538` `record_owed` | `scenes/world.py:1180` |
| `engine/orenna.py:30` `set_stage` | `scenes/orenna_actions.py:74,104,126,133,159,175,244,296` |
| `engine/orenna.py:80` `add_evidence` | `scenes/orenna_actions.py:169,242` |
| `engine/party.py:163` `promote` | `services/party.py:163` |
| `engine/party.py:422` `set_mood` | `engine/party.py:284,289` `engine/severity.py:96` `scenes/passive_hooks.py:417,426` `services/party.py:165` |
| `engine/pools.py:136` `apply_growth` | `engine/leveling.py:19,63` |
| `engine/pools.py:149` `fill_missing` | `scenes/world.py:170,340,817,2639,3104` |
| `engine/property.py:30` `register` | `scenes/property_actions.py:16` |
| `engine/regard.py:37` `own` | `engine/mentor.py:565` `engine/presence.py:172` `engine/regard.py:53,64` `engine/trust.py:25` `npc/life.py:374,687` `scenes/arc_actions.py:444` `scenes/passive_hooks.py:123` `scenes/work_barter.py:375` `scenes/world.py:5759,6067,6293,6730` |
| `engine/regard.py:51` `meet` | `engine/starts.py:95` `npc/life.py:685` `scenes/contract_dialogue.py:306` `scenes/world.py:6289` |
| `engine/regard.py:61` `step` | `engine/act.py:1390` `engine/reactions.py:192` `engine/regard.py:75` `engine/situation_parts.py:1268` `engine/stakes.py:179` `engine/trust.py:33` `scenes/check_actions.py:56,172,264` `scenes/field_actions.py:468,715,745,753` `scenes/guild_actions.py:815` `scenes/inventory_actions.py:1099,1359` `scenes/law_actions.py:621` `scenes/lodging_agreement.py:268` |
| ↳ | `scenes/passive_hooks.py:122` `scenes/pastime_actions.py:170` `scenes/work_actions.py:296,319` `scenes/work_barter.py:404` `scenes/world.py:5757,5763,5765` |
| `engine/regard.py:73` `set_trust` | `engine/starts.py:97` `scenes/arc_actions.py:445` |
| `engine/slots.py:38` `put` | `engine/slots.py:81` `scenes/mentor_actions.py:128` |
| `engine/slots.py:69` `fill` | `engine/slots.py:88` |
| `engine/spells.py:254` `learn` | `engine/spells.py:280` `scenes/spell_actions.py:93` |
| `engine/spells.py:380` `learn_named` | `scenes/spell_actions.py:217` |
| `engine/standing.py:38` `add` | `engine/drift.py:295` `engine/standing.py:157,205,251` `engine/starts.py:86` |
| `engine/standing.py:112` `report` | `engine/reactions.py:215` `scenes/standing_actions.py:23` |
| `engine/standing.py:172` `arrivals` | `scenes/standing_actions.py:33` |
| `engine/techniques.py:60` `equip` | `engine/party.py:321` `engine/techniques.py:76` |
| `engine/techniques.py:110` `spend` | `engine/techniques.py:124,133` |
| `engine/techniques.py:274` `tend` | `scenes/party_actions.py:1186,1226` |
| `engine/town_memory.py:68` `file` | `engine/matters.py:577,593` `engine/moments.py:286` `engine/stakes.py:188` |

### Support callers

<details>
<summary>Simulation, replay and tool references at the same commit</summary>

Includes tools, simlib, simbot and replay scripts. A definition without a matching support caller is omitted here. None of these scripts was counted as an ordinary player route.

#### P1 in support code

| Definition | Direct callers |
| --- | --- |
| `scenes/arc_actions.py:497` `ArcActions.prisoner_here` | `simbot.py:1226` |
| `scenes/arc_actions.py:864` `ArcActions.on_hand_over` | `tools/sim/mercy_survivors_c114_test.py:141` `tools/sim/parley_test.py:130,136` |
| `scenes/arc_actions.py:915` `ArcActions.on_release` | `tools/sim/quarry_evidence_c121_test.py:109` |
| `scenes/arc_actions.py:934` `ArcActions.settle_prisoner` | `tools/sim/arc_names_737_test.py:271` `tools/sim/captive_names_746_test.py:92,118,165` `tools/sim/captive_test.py:115,119` |
| `scenes/world.py:6888` `WorldScene.on_attack` | `tools/sim/ability_hunt_685_test.py:60,81` `tools/sim/danger_500_test.py:71` `tools/sim/fight_rerun_496_test.py:51` `tools/sim/surprise_test.py:89` `tools/sim/turn_survives_449_test.py:222` |

#### P2 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/obligations.py:76` `addressed` | `tools/sim/spoken_commitments_c191_test.py:45` |
| `scenes/guild_actions.py:133` `GuildActions.board_data` | `tools/sim/board_click_test.py:35,45,53,56,57,64,70,88,97,100,125,131,136,142,161,174,187` `tools/sim/carried_fact_875_test.py:245` `tools/sim/mentor_test.py:106` `tools/sim/no_time_limits_491_test.py:33` `tools/sim/posting_title_867_test.py:77` `tools/sim/signed_862_test.py:224` `tools/sim/stakes_test.py:60` |
| `scenes/guild_actions.py:278` `GuildActions.board_click` | `tools/sim/board_click_test.py:39,43,54,60,66,74,78,81,91,103,106,135,140,144,153,165,177` `tools/sim/mentor_test.py:113,132` `tools/sim/no_time_limits_491_test.py:40` `tools/sim/party_test.py:37` |
| `scenes/guild_actions.py:443` `GuildActions.pick_posting` | `tools/sim/board_click_test.py:113,116,117` `tools/sim/pick_posting_682_test.py:24,33` `tools/sim/posting_title_867_test.py:80,82` |
| `scenes/guild_actions.py:465` `GuildActions.on_accept_quest` | `tools/scratch/camp_probe.py:24` `tools/sim/arc_body_test.py:30` `tools/sim/arc_contact_679_test.py:45` `tools/sim/arc_names_737_test.py:77` `tools/sim/arc_site_test.py:44` `tools/sim/mentor_test.py:109,115,467` `tools/sim/party_test.py:22` `tools/sim/signed_862_test.py:347` `tools/sim/stakes_test.py:65,105` `tools/sim/turn_record_416_test.py:133` |
| `scenes/guild_actions.py:867` `GuildActions.record_quest_offer` | `tools/sim/cavalier_dialogue_c122_test.py:81,107` |
| `scenes/guild_actions.py:882` `GuildActions.take_personal` | `tools/sim/cavalier_dialogue_c122_test.py:90,110` `tools/sim/held_stock_545_test.py:155,199` `tools/sim/no_time_limits_491_test.py:51` `tools/sim/ways_545_test.py:265,324,382,434,446` |

#### P3 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/party.py:40` `roster` | `tools/sim/body_feats_623_test.py:114` `tools/sim/bus_454_test.py:38,68` `tools/sim/dice_501_test.py:114,116` `tools/sim/identity_test.py:39` `tools/sim/lifecycle_test.py:41` `tools/sim/names_test.py:55` `tools/sim/nightrun_review_test.py:51` `tools/sim/party_service_test.py:26` `tools/sim/people_422_test.py:79` `tools/sim/playthrough3b_test.py:125,133` `tools/sim/voice_test.py:47,49` `tools/sim/voices_test.py:125` |
| `engine/party.py:201` `new_hire` | `tools/sim/composed_508_test.py:163,172` `tools/sim/identity_test.py:40` `tools/sim/lifecycle_test.py:42` `tools/sim/nightrun_review_test.py:52` `tools/sim/party_perm_test.py:21,40,44,54,69,82,88,100` `tools/sim/playthrough3b_test.py:128,134` `tools/sim/stats_test.py:54` `tools/sim/voice_test.py:56,144` |
| `engine/party.py:276` `after_fight` | `tools/sim/party_perm_test.py:46,48,50,58` |
| `engine/party.py:352` `remember` | `tools/live_check.py:418,419,420,489` `tools/sim/banter_test.py:270` `tools/sim/hire_rows_479_test.py:37,51,53,59` `tools/sim/kept_lines_dash_620_test.py:52,53,99` `tools/sim/players_638_test.py:134` `tools/sim/quirk_test.py:174,178` `tools/sim/road_rescue_faults.py:68` |
| `scenes/party_actions.py:76` `PartyActions.party_roster` | `tools/nightrun.py:438` `tools/sim/board_click_test.py:163` `tools/sim/kept_lines_dash_620_test.py:97` `tools/sim/party_test.py:33,39` `tools/sim/playthrough1_test.py:73` `tools/sim/reopen_declared_751_test.py:299` `tools/sim/row_keys_622_test.py:240` `tools/sim/talk_reopen_759_test.py:233` `tools/sim/truth_test.py:40` |
| `scenes/party_actions.py:350` `PartyActions.party_hire` | `tools/sim/playthrough1_test.py:77` |
| `services/party.py:70` `PartyService.hire` | `tools/nightrun.py:451` `tools/sim/bus_454_test.py:39,69,84,90` `tools/sim/coin_out_804_test.py:139` `tools/sim/kept_lines_dash_620_test.py:97` `tools/sim/party_service_test.py:31,40,44,46,101,108` `tools/sim/reopen_declared_751_test.py:305` `tools/sim/row_keys_622_test.py:240` `tools/sim/talk_reopen_759_test.py:238` `tools/sim/truth_test.py:41` |

#### P4 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/pulse.py:948` `remove_npc` | `tools/sim/approach_859_test.py:616,629,639` `tools/sim/goes_along_852_test.py:312` `tools/sim/key_identity_c267_test.py:167` `tools/sim/mourning_seasons_430_test.py:30,32,34,36` `tools/sim/stop_people_755_test.py:244` `tools/sim/world_operation_466_test.py:135` |
| `scenes/road_actions.py:54` `RoadActions.leave_road` | `tools/sim/night_crashes_492_test.py:53` `tools/sim/road_aid_c201_test.py:62` `tools/sim/road_holder_c210_test.py:222,335` `tools/sim/road_people_710_test.py:57,96` `tools/sim/road_stops_427_test.py:60,145` `tools/sim/visiting_role_856_test.py:254` |
| `scenes/world.py:808` `WorldScene.run_pulse` | `tools/event_trial.py:170` `tools/eventrun.py:154` `tools/sim/actor_632_test.py:100` `tools/sim/authored_person_857_test.py:207` `tools/sim/drift_test.py:128` `tools/sim/moments_test.py:99` `tools/sim/players_638_test.py:258,265` `tools/sim/world_script.py:94` `tools/sim/worldtables_caps_637_test.py:55` |
| `scenes/world.py:913` `WorldScene.enter` | `data/replay/scripts/stub_party.py:81` `simbot.py:214` `tools/acceptance.py:96` `tools/eventrun.py:580` `tools/live_check.py:69` `tools/ruling_eval.py:258,299` `tools/scratch/camp_probe.py:12,19,32,71` `tools/scratch/prop_probe.py:13,19,23` `tools/sim/ability_hunt_685_test.py:27,51,59,77` `tools/sim/ability_talk_697_test.py:26` `tools/sim/act_595_test.py:32` `tools/sim/act_beyond_613_test.py:27` |
| ↳ | `tools/sim/act_bounded_609_test.py:25` `tools/sim/act_done_703_test.py:29` `tools/sim/act_grammar_606_test.py:30` `tools/sim/act_moves_situation_600_test.py:33` `tools/sim/act_needs_823_test.py:30` `tools/sim/act_ruling_594_test.py:31,189` `tools/sim/act_switch_603_test.py:27,79,133` `tools/sim/act_waits_596_test.py:30` `tools/sim/acting_character_630_test.py:42` `tools/sim/action_limit_c159_test.py:66` `tools/sim/actor_632_test.py:48,166` `tools/sim/actor_reactions_c180_test.py:22` |
| ↳ | `tools/sim/after_fight_waits_758_test.py:69` `tools/sim/aftermath_dead_750_test.py:114,135,162` `tools/sim/agreement_topic_c156_test.py:30,76` `tools/sim/ambient_test.py:29,91,95` `tools/sim/ambush_cap_705_test.py:60,68,77` `tools/sim/approach_859_test.py:113` `tools/sim/approaches_826_test.py:1042` `tools/sim/arc_body_test.py:24,51` `tools/sim/arc_contact_679_test.py:40,65` `tools/sim/arc_names_737_test.py:60` `tools/sim/arc_site_test.py:39,58` `tools/sim/arrival_listener_c103_test.py:23,50,56,65` |
| ↳ | `tools/sim/arrival_people_c150_test.py:42,99,101,109,114` `tools/sim/assault_824_test.py:36` `tools/sim/audit_hunt_698_test.py:26` `tools/sim/audit_ware_c156_test.py:29` `tools/sim/authored_knows_861_test.py:121,161` `tools/sim/authored_person_857_test.py:268` `tools/sim/backfill_test.py:48,69,71,76,85,92,96,106` `tools/sim/barrier_541_test.py:32` `tools/sim/belief_row_832_test.py:106` `tools/sim/bind_sale_876_test.py:43` `tools/sim/births_546_test.py:50,367` `tools/sim/board_click_test.py:31,121,126,130,133,173,181` |
| ↳ | `tools/sim/board_inside_673_test.py:28` `tools/sim/body_feats_623_test.py:107,241,242,277` `tools/sim/born_when_met_599_test.py:32` `tools/sim/bound_recast_749_test.py:42,207` `tools/sim/brief_486_test.py:52` `tools/sim/budget_468_test.py:76,222` `tools/sim/bystander_witness_c158_test.py:64,138` `tools/sim/camp_observation_c110_test.py:33` `tools/sim/captive_names_746_test.py:168` `tools/sim/captive_test.py:40,91` `tools/sim/captive_work_604_test.py:30` `tools/sim/carried_706_test.py:31` |
| ↳ | `tools/sim/carried_fact_875_test.py:74,242` `tools/sim/cataclysm_v2_test.py:31,85` `tools/sim/cavalier_dialogue_c122_test.py:23` `tools/sim/chalk_door_c119_test.py:29,122,148,150,152,169,175` `tools/sim/change_numbers_625_test.py:25` `tools/sim/channel_580_test.py:154` `tools/sim/character_journal_test.py:21,33,35` `tools/sim/checkout_choice_c182_test.py:39` `tools/sim/checkout_recovery_c186_test.py:24,59` `tools/sim/checkout_tender_c182_test.py:26` `tools/sim/claims_482_test.py:25` `tools/sim/clarify_new_line_713_test.py:26` |
| ↳ | `tools/sim/clerk_test.py:42` `tools/sim/closing_490_test.py:45` `tools/sim/clue_source_831_test.py:42,87,138,150` `tools/sim/coin_asked_660_test.py:33,66` `tools/sim/coin_buys_796_test.py:38` `tools/sim/coin_direction_806_test.py:90` `tools/sim/coin_in_803_test.py:72` `tools/sim/coin_out_804_test.py:203,259,267,282` `tools/sim/combat_allocate_test.py:32` `tools/sim/combat_hits_test.py:27` `tools/sim/combat_position_c149_test.py:18` `tools/sim/commit_meta_762_test.py:100,106` |
| ↳ | `tools/sim/companion_move_728_test.py:101` `tools/sim/companions_412_test.py:43` `tools/sim/composed_508_test.py:96,136,161` `tools/sim/compound_custody_c170_test.py:22` `tools/sim/compound_domains_c170_test.py:66,203` `tools/sim/compound_hearing_c170_test.py:53` `tools/sim/compound_turn_c170_test.py:18` `tools/sim/conditional_prop_c162_test.py:88` `tools/sim/confidence_start_c158_test.py:25` `tools/sim/consequences_test.py:53` `tools/sim/contested_purchase_c179_test.py:14,50,160` `tools/sim/contract_goods_676_test.py:27` |
| ↳ | `tools/sim/contract_lineage_c209_test.py:20` `tools/sim/contract_physical_c209_test.py:48` `tools/sim/contract_ruling_c209_test.py:32,100` `tools/sim/counter_occurrence_c182_test.py:29,75` `tools/sim/court_test.py:28,29,74,90` `tools/sim/creation_page_test.py:185` `tools/sim/custody_return_c169_test.py:17` `tools/sim/danger_500_test.py:29` `tools/sim/danger_hidden_647_test.py:39` `tools/sim/deal_card_878_test.py:144` `tools/sim/deal_change_901_test.py:96` `tools/sim/deal_first_667_test.py:48` |
| ↳ | `tools/sim/deal_lapse_900_test.py:102` `tools/sim/deal_words_879_test.py:104` `tools/sim/decisions_413_test.py:56,78,114` `tools/sim/declared_result_c268_test.py:184` `tools/sim/deed_handover_c204_test.py:72,143` `tools/sim/deed_handover_fixture_c204.py:8` `tools/sim/deed_history_c175_test.py:15,68` `tools/sim/deed_marks_c204_test.py:22` `tools/sim/deed_recovery_c175_test.py:19` `tools/sim/deeds_in_step_809_test.py:70` `tools/sim/defer_play_c118_test.py:45` `tools/sim/deferral_469_test.py:68,152` |
| ↳ | `tools/sim/displayed_price_c195_test.py:35,107,111,114,116,153` `tools/sim/doings_test.py:48` `tools/sim/drift_faults_493_test.py:31` `tools/sim/drift_test.py:30` `tools/sim/empty_round_838_test.py:76,120` `tools/sim/end_reading_598_test.py:28` `tools/sim/exact_placement_c209_test.py:18` `tools/sim/exemplar_pools_583_test.py:65` `tools/sim/expected_guest_c122_test.py:27,95,106,121,133` `tools/sim/expected_guest_play_c122_test.py:20,46` `tools/sim/failure_kinds_516_test.py:255,356,401` `tools/sim/fall_once_768_test.py:686` |
| ↳ | `tools/sim/fallback_wait_c196_test.py:16` `tools/sim/far_places_428_test.py:35,52,58,75` `tools/sim/feat_out_624_test.py:26` `tools/sim/feature_observation_c157_test.py:31,83,110` `tools/sim/features_test.py:41,49,56,67,105,113` `tools/sim/field_functions_test.py:117,213,321,338` `tools/sim/field_test.py:67,165,191` `tools/sim/fight_facts_415_test.py:37` `tools/sim/fight_fixtures.py:352` `tools/sim/fight_one_fighter_643_test.py:183` `tools/sim/fight_purpose_765_test.py:136,216` `tools/sim/fight_rerun_496_test.py:29` |
| ↳ | `tools/sim/fight_row_commit_760_test.py:93` `tools/sim/fight_service_503_test.py:52,111` `tools/sim/fighter_rebuild_752_test.py:60` `tools/sim/first_notes_851_test.py:125` `tools/sim/first_outing_c106_test.py:33,104` `tools/sim/first_result_821_test.py:64,98,198,366` `tools/sim/first_time_notes_854_test.py:120,125,152,166,170,175,256,531,535,538,555,591` `tools/sim/frame_test.py:86,109,112,114,119,128,138,141,144` `tools/sim/gargoyle_467_test.py:75,132` `tools/sim/gate_597_test.py:35` `tools/sim/gear_pane_test.py:27` `tools/sim/gift_handover_c169_test.py:30` |
| ↳ | `tools/sim/goes_along_852_test.py:57,292,299,307` `tools/sim/goes_on_525_test.py:275,313` `tools/sim/ground_815_test.py:615` `tools/sim/ground_drawn_816_test.py:391` `tools/sim/ground_words_571_test.py:130` `tools/sim/grounded_inspection_c161_test.py:72` `tools/sim/guard_test.py:73` `tools/sim/gui_combat_test.py:34` `tools/sim/hall_acts_666_test.py:40` `tools/sim/handin_away_694_test.py:35` `tools/sim/handin_payer_691_test.py:29` `tools/sim/handoff_view_c139_test.py:188,216,337` |
| ↳ | `tools/sim/heard_not_answer_692_test.py:33` `tools/sim/held_stock_545_test.py:30` `tools/sim/hire_brief_488b_test.py:33` `tools/sim/hire_goes_708_test.py:23` `tools/sim/history_authority_c160_test.py:23,115,145` `tools/sim/home_test.py:145` `tools/sim/hunt_rules_847_test.py:396` `tools/sim/identity_test.py:38` `tools/sim/improv_material_c187_test.py:33,38` `tools/sim/improv_outcome_c201_test.py:16` `tools/sim/improv_test.py:32,115,119` `tools/sim/improvised_effect_c181_test.py:24,68,96` |
| ↳ | `tools/sim/in_view_700_test.py:27` `tools/sim/inference_frame_c186_test.py:19` `tools/sim/inference_isolation_c186_test.py:96` `tools/sim/inference_objects_c186_test.py:15` `tools/sim/input_count_753_test.py:40,123,160` `tools/sim/input_outcome_c138_test.py:278,335,380,427,469` `tools/sim/inspection_routing_c161_test.py:49` `tools/sim/intent_fields_646_test.py:172,371` `tools/sim/interpret_outside_497_test.py:30,55` `tools/sim/interpreter_context_c160_test.py:56,94,113` `tools/sim/interview_play_c157_test.py:55` `tools/sim/investigation_start_c157_test.py:24` |
| ↳ | `tools/sim/invoice_reader_c186_test.py:18,57` `tools/sim/journey_clock_c152_test.py:46,107` `tools/sim/keeper_account_c164_test.py:93` `tools/sim/kept_lines_dash_620_test.py:96,100` `tools/sim/key_identity_c267_test.py:123,216` `tools/sim/know_again_test.py:46,66,68,116` `tools/sim/known_part_812_test.py:89,94,154,176,186,189,246,251,255,258` `tools/sim/lacked_power_618_test.py:68` `tools/sim/leaves_fight_766_test.py:75` `tools/sim/leaving_said_664_test.py:44` `tools/sim/left_lying_417_test.py:40,105` `tools/sim/lets_go_865_test.py:70` |
| ↳ | `tools/sim/lifecycle_test.py:40,72,78` `tools/sim/line_stood_644_test.py:69,350` `tools/sim/listed_price_c194_test.py:18` `tools/sim/lodging_agreement_c154_test.py:29` `tools/sim/lodging_guest_c154_test.py:18,77` `tools/sim/lodging_opening_c154_test.py:38,104` `tools/sim/lodging_quest_panel_c154_test.py:15` `tools/sim/lodging_room_use_c154_test.py:47,123` `tools/sim/lodging_speaker_c154_test.py:24` `tools/sim/log_rows_628_test.py:69` `tools/sim/lot_actions_c273_test.py:31,270` `tools/sim/lot_handin_c273_test.py:19` |
| ↳ | `tools/sim/lot_prompt_c273_test.py:31` `tools/sim/lot_sale_c270_test.py:19` `tools/sim/lots_one_sale_877_test.py:59` `tools/sim/many_addressees_487_test.py:53` `tools/sim/marker_authority_c151_test.py:22` `tools/sim/market_click_c131_test.py:35,102,103` `tools/sim/market_customer_c131_test.py:31` `tools/sim/market_deeds_c176_test.py:30` `tools/sim/market_language_c129_test.py:29` `tools/sim/market_outgoing_c132_test.py:23` `tools/sim/market_refresh_c131_test.py:16` `tools/sim/market_replay_c131_test.py:19` |
| ↳ | `tools/sim/market_selection_c182_test.py:26,51` `tools/sim/market_telling_c182_test.py:14` `tools/sim/market_turn_c132_test.py:30,85,86` `tools/sim/marks_499_test.py:29,77` `tools/sim/material_condition_c162_test.py:55` `tools/sim/material_inspection_c162_test.py:79` `tools/sim/material_message_c162_test.py:65,67,205,219` `tools/sim/matters_test.py:32,33,34,35,36,193,199` `tools/sim/meal_choice_c273_test.py:25,230` `tools/sim/mentor_addressed_840_test.py:82,92` `tools/sim/mentor_test.py:58,103,136,147,154,352,377,383,466,469` `tools/sim/mercy_camp_c114_test.py:19` |
| ↳ | `tools/sim/mercy_dungeon_c114_test.py:32` `tools/sim/mercy_play_c114_test.py:45` `tools/sim/mercy_survivors_c114_test.py:136` `tools/sim/moments_test.py:62,95,137,140,149` `tools/sim/move_rule_814_test.py:319` `tools/sim/naming_502_test.py:29,145` `tools/sim/nearest_place_test.py:26,33,35` `tools/sim/night_bot_432_test.py:34,43` `tools/sim/night_bot_493_test.py:23` `tools/sim/night_continuity_473_test.py:36` `tools/sim/night_crashes_492_test.py:27,33,54` `tools/sim/nightbot_test.py:96,110` |
| ↳ | `tools/sim/nightrun_review_test.py:50,87,103,106` `tools/sim/no_time_limits_491_test.py:25` `tools/sim/note_when_due_808_test.py:77` `tools/sim/object_terms_c155_test.py:44` `tools/sim/object_work_c155_test.py:34,165` `tools/sim/obligations_481_test.py:33` `tools/sim/obligations_481b_test.py:56` `tools/sim/observation_camp_c125_test.py:36` `tools/sim/off_map_open_736_test.py:113` `tools/sim/one_price_418_test.py:39` `tools/sim/one_purse_802_test.py:116` `tools/sim/open_twice_733_test.py:223` |
| ↳ | `tools/sim/outcome_passage_c132_test.py:31` `tools/sim/output_channel_635_test.py:256` `tools/sim/output_seam_628_test.py:116` `tools/sim/own_words_845_test.py:101,582,750,794,838,867` `tools/sim/owned_act_c187_test.py:20,25,97` `tools/sim/page_order_722_test.py:32,214` `tools/sim/page_words_848_test.py:61,935,991` `tools/sim/pane_first_790_test.py:65` `tools/sim/panels_test.py:69,139,144,153,159,175,177,183` `tools/sim/parley_test.py:28,120,122` `tools/sim/part_line_715_test.py:28,31` `tools/sim/party_members_651_test.py:38,94` |
| ↳ | `tools/sim/party_test.py:16,31,42` `tools/sim/passage_stands_464_test.py:64` `tools/sim/people_422_test.py:51` `tools/sim/person_need_c100_test.py:100` `tools/sim/phone_browser_c140_test.py:56` `tools/sim/phone_pane_clarity_c296_test.py:26` `tools/sim/phone_panes_c141_test.py:173,204` `tools/sim/physical_turn_account_c164_test.py:76` `tools/sim/placed_marker_c151_test.py:16,117` `tools/sim/places_test.py:28,62,74` `tools/sim/places_time_423_test.py:34,40` `tools/sim/plain_camp_716_test.py:31,93` |
| ↳ | `tools/sim/plain_foe_696_test.py:30` `tools/sim/plain_world_test.py:44` `tools/sim/plan_limit_test.py:40,62,69` `tools/sim/players_638_test.py:247` `tools/sim/playthrough2_test.py:80,105` `tools/sim/playthrough3_test.py:52,54,70` `tools/sim/playthrough3b_test.py:57,103,169,228,229,237,239` `tools/sim/playthrough_1030_test.py:61` `tools/sim/pluck_harvest_690_test.py:24` `tools/sim/posted_checkout_c186_test.py:24,82` `tools/sim/posting_title_867_test.py:74` `tools/sim/prebuild/first_domino_c124_test.py:39` |
| ↳ | `tools/sim/prebuild/movement_interrupt_c118_test.py:46` `tools/sim/prefs_636_test.py:81` `tools/sim/prepared_470_test.py:61` `tools/sim/prepared_ground_c105_test.py:120,122` `tools/sim/prepared_party_488_test.py:21` `tools/sim/prepared_talk_485_test.py:54` `tools/sim/private_record_c158_test.py:86` `tools/sim/promise_493_test.py:73` `tools/sim/property_test.py:41,45,57,72,76` `tools/sim/proposal_words_545_test.py:24` `tools/sim/prose3_test.py:110,116,146,150` `tools/sim/pulse_v2_test.py:31,32,108,119` |
| ↳ | `tools/sim/purchase_dispatch_c182_test.py:76` `tools/sim/purchase_handoff_c197_test.py:53` `tools/sim/purchase_pane_c182_test.py:25,208` `tools/sim/purchase_quote_c182_test.py:36,79,91,92` `tools/sim/purchase_writes_c182_test.py:21,134,164,198` `tools/sim/purse_claims_797_test.py:128,149` `tools/sim/quest_controls_c202_test.py:29` `tools/sim/quest_site_c202_test.py:14` `tools/sim/question_deed_833_test.py:114,238` `tools/sim/question_lets_go_846_test.py:74,217` `tools/sim/questions_gone_860_test.py:133,153` `tools/sim/rain_controls_c114_test.py:44` |
| ↳ | `tools/sim/reach_test.py:58` `tools/sim/reader_numbers_844_test.py:352,392` `tools/sim/reagent_stack_740_test.py:98` `tools/sim/recall_827_test.py:126,424` `tools/sim/record_denial_c158_test.py:61` `tools/sim/record_exterior_c158_test.py:62` `tools/sim/record_referent_c158_test.py:51` `tools/sim/refusal_pin_738_test.py:130` `tools/sim/refused_thing_839_test.py:34` `tools/sim/regard_480_test.py:95` `tools/sim/registered_opening_c183_test.py:29,103` `tools/sim/registers_633_test.py:297` |
| ↳ | `tools/sim/registration_545_test.py:28,182` `tools/sim/remark_850_test.py:146,510` `tools/sim/reopen_declared_751_test.py:306` `tools/sim/repair_keeps_843_test.py:106` `tools/sim/reply_decide_725_test.py:139` `tools/sim/reply_decision_724_test.py:195` `tools/sim/reply_speak_726_test.py:159` `tools/sim/result_narration_c268_test.py:116,177,229,263,303` `tools/sim/retention_471_test.py:67` `tools/sim/road_aid_c201_test.py:19,63` `tools/sim/road_holder_c210_test.py:223,328,336` `tools/sim/road_people_710_test.py:58,97` |
| ↳ | `tools/sim/road_rescue_c210_test.py:157,219` `tools/sim/road_rescue_live_cases_c210_test.py:262` `tools/sim/road_seen_709_test.py:35,43,60,87` `tools/sim/road_sights_702_test.py:27,43,56,61,71,86,90,98` `tools/sim/road_stops_426_test.py:51` `tools/sim/road_stops_427_test.py:39,61` `tools/sim/roads_test.py:45,85,98,102,109` `tools/sim/rollback_declared_720_test.py:95,96,100` `tools/sim/rollback_fields_579_test.py:26` `tools/sim/room_held_730_test.py:35,125,137` `tools/sim/room_sleep_656_test.py:24` `tools/sim/room_sleep_695_test.py:29` |
| ↳ | `tools/sim/round_facts.py:189` `tools/sim/round_facts_scene_810_test.py:31` `tools/sim/routines_test.py:56,65,69,73,78` `tools/sim/row_keys_622_test.py:239,241` `tools/sim/ruling_test.py:50,143` `tools/sim/rulings_421_test.py:34` `tools/sim/rulings_after_684_test.py:31` `tools/sim/sale_row_872_test.py:39` `tools/sim/sale_settles_822_test.py:25` `tools/sim/scene_rollback_465_test.py:29` `tools/sim/scouted_road_c104_test.py:36` `tools/sim/seller_arithmetic_c182_test.py:20,51` |
| ↳ | `tools/sim/seller_knowledge_c188_test.py:39` `tools/sim/seller_product_fact_c188_test.py:20` `tools/sim/seller_publication_c182_test.py:25,64` `tools/sim/seller_purpose_c182_test.py:24,51` `tools/sim/session_453_test.py:49` `tools/sim/settled_deed_578_test.py:22` `tools/sim/shared_actor_c198_test.py:28` `tools/sim/shared_consequence_c198_test.py:106` `tools/sim/shared_road_c198_test.py:33,90` `tools/sim/shared_scene_489_test.py:21` `tools/sim/shop_click_test.py:30,100` `tools/sim/signed_862_test.py:122,329,336,441` |
| ↳ | `tools/sim/situation_ab_543_test.py:74` `tools/sim/situation_fixes_545_test.py:25` `tools/sim/situation_ruling_547_test.py:32` `tools/sim/situations_542_test.py:26` `tools/sim/skip_at_creation_855_test.py:245,249,253,265` `tools/sim/slots_836_test.py:380` `tools/sim/sought_ruled_882_test.py:100` `tools/sim/stakes_test.py:31,32,33` `tools/sim/stale_buy_874_test.py:51` `tools/sim/stale_sale_873_test.py:55` `tools/sim/standing_by_863_test.py:125` `tools/sim/standing_test.py:170` |
| ↳ | `tools/sim/stay_outcome_c148_test.py:24,65,109` `tools/sim/stay_test.py:28,116,120` `tools/sim/step_rulings_885_test.py:98` `tools/sim/stop_left_736_test.py:60` `tools/sim/stop_people_755_test.py:47,112` `tools/sim/stop_ways_734_test.py:63,173,204,211,257,270,304` `tools/sim/stream_object_581_test.py:139` `tools/sim/streets_test.py:29,51,58,60` `tools/sim/summon_serial_756_test.py:161` `tools/sim/support_authority_c199_test.py:41` `tools/sim/support_axis_c199_test.py:61,154` `tools/sim/support_declaration_c198_test.py:26` |
| ↳ | `tools/sim/support_publication_c199_test.py:28` `tools/sim/take_contract_c209_test.py:34` `tools/sim/talk_reopen_759_test.py:100,108,168,187,199,240` `tools/sim/targets_593_test.py:26` `tools/sim/telling_memory_761_test.py:102,268,272,341,351` `tools/sim/tellings_498_test.py:30,185` `tools/sim/thread_owned_520_test.py:48` `tools/sim/threads_test.py:33` `tools/sim/told_661_test.py:82,92` `tools/sim/town_behind_735_test.py:54,189,195,205,206` `tools/sim/town_person_test.py:37,40,53,58,65,75` `tools/sim/towns_test.py:47,107` |
| ↳ | `tools/sim/townsfolk_test.py:142` `tools/sim/trade_funds_c128_test.py:23` `tools/sim/trade_goods_545_test.py:126,137` `tools/sim/trade_narration_c132_test.py:32` `tools/sim/trade_publication_c128_test.py:41` `tools/sim/trade_words_429_test.py:34` `tools/sim/transfer_shadow_c166_test.py:31` `tools/sim/trial_duellists_771_test.py:295,374,501` `tools/sim/trial_test.py:23,79,91` `tools/sim/trust_test.py:41` `tools/sim/truth_test.py:27,39,62,79,82,85,96` `tools/sim/turn_context_631_test.py:114,143` |
| ↳ | `tools/sim/turn_driver_721_test.py:68` `tools/sim/turn_fields_628_test.py:52,103` `tools/sim/turn_lots_c306_test.py:55` `tools/sim/turn_once_769_test.py:451` `tools/sim/turn_purse_c306_test.py:150` `tools/sim/turn_record_416_test.py:44,127` `tools/sim/turn_survives_449_test.py:113,210` `tools/sim/turned_side_774_test.py:660` `tools/sim/unfamiliar_support_c199_test.py:60` `tools/sim/unsaid_825_test.py:44,291,375,376` `tools/sim/untold_moment_711_test.py:32` `tools/sim/used_on_645_test.py:38,135,139` |
| ↳ | `tools/sim/vantage_704_test.py:25` `tools/sim/visiting_role_856_test.py:53,247,256` `tools/sim/voice_slip_727_test.py:143` `tools/sim/voices_lines_431_test.py:56` `tools/sim/voices_test.py:110` `tools/sim/wage_agreement_c101_test.py:15,80` `tools/sim/wager_death_805_test.py:44,104` `tools/sim/waits_864_test.py:51,139,145,157,182,187,192,206,209` `tools/sim/way_handles_881_test.py:54,239,242,246` `tools/sim/way_out_move_880_test.py:46,181,200,252,305,311,314` `tools/sim/ways_545_test.py:37` `tools/sim/who_acted_629_test.py:96` |
| ↳ | `tools/sim/whole_plan_849_test.py:78` `tools/sim/within_place_test.py:39,105` `tools/sim/witness_address_c158_test.py:84` `tools/sim/witness_page_play_c158_test.py:71` `tools/sim/words_plans_420_test.py:59` `tools/sim/work_barter_c130_test.py:38` `tools/sim/work_consent_c147_test.py:36` `tools/sim/work_pay_test.py:25` `tools/sim/world_operation_466_test.py:65` `tools/sim/world_script.py:75` `tools/sim/worldtables_caps_637_test.py:42` `tools/sim/wrong_lot_c312_test.py:23` |
| ↳ | `tools/sim/zone_choice_828_test.py:51` `tools/support_inference_trial.py:107` |

#### P5 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/dungeons.py:39` `generate` | `tools/sim/farlands_test.py:28` |
| `scenes/dungeon_actions.py:17` `DungeonActions.ensure_dungeons` | `tools/interp_eval.py:319` `tools/sim/aftermath_dead_750_test.py:117` `tools/sim/campaign_world_451_test.py:47,102` `tools/sim/field_functions_test.py:113` `tools/sim/field_test.py:63` `tools/sim/fresh_world_434_test.py:47,61` `tools/sim/lifecycle_test.py:68` `tools/sim/map_reopen_754_test.py:94` `tools/sim/mercy_dungeon_c114_test.py:19` `tools/sim/open_twice_733_test.py:143` `tools/sim/orenna_chain_test.py:77` `tools/sim/panels_test.py:68` |
| ↳ | `tools/sim/town_behind_735_test.py:127,186,203` `tools/sim/way_out_test.py:38` |
| `scenes/dungeon_actions.py:60` `DungeonActions.save_dungeon` | `tools/sim/aftermath_dead_750_test.py:132` `tools/sim/field_functions_test.py:140,147` `tools/sim/field_test.py:89` `tools/sim/fight_purpose_765_test.py:134` `tools/sim/mercy_dungeon_c114_test.py:24` `tools/sim/open_twice_733_test.py:222` |
| `scenes/dungeon_actions.py:222` `DungeonActions.chamber_cleared` | `tools/sim/orenna_chain_test.py:87` |
| `scenes/guild_actions.py:90` `GuildActions.ensure_board` | `simbot.py:1011` `tools/interp_eval.py:327` `tools/nightbot.py:871,959` `tools/scratch/camp_probe.py:19` `tools/sim/approach_859_test.py:235,315,426,621` `tools/sim/arc_body_test.py:24` `tools/sim/arc_contact_679_test.py:40` `tools/sim/arc_names_737_test.py:61` `tools/sim/arc_site_test.py:39` `tools/sim/banter_test.py:214` `tools/sim/board_click_test.py:120,123,131` `tools/sim/board_inside_673_test.py:29,37,44` |
| ↳ | `tools/sim/first_outing_c106_test.py:47` `tools/sim/gate_speech_723_test.py:157` `tools/sim/input_count_753_test.py:125` `tools/sim/mentor_test.py:104,128,363` `tools/sim/no_time_limits_491_test.py:31` `tools/sim/party_test.py:16` `tools/sim/posting_title_867_test.py:75` `tools/sim/signed_862_test.py:211,287` `tools/sim/skip_at_creation_855_test.py:250` `tools/sim/stakes_test.py:52,90,92,102` `tools/sim/turn_record_416_test.py:129` |

#### P6 in support code

| Definition | Direct callers |
| --- | --- |
| `scenes/arc_actions.py:426` `ArcActions.make_prisoner` | `tools/sim/arc_names_737_test.py:269` `tools/sim/captive_names_746_test.py:64` `tools/sim/captive_test.py:94,114,118,121` `tools/sim/drift_faults_493_test.py:114` `tools/sim/nightrun_review_test.py:100` `tools/sim/quarry_evidence_c121_test.py:99` `tools/sim/stop_people_755_test.py:80` `tools/sim/talk_reopen_759_test.py:169` |

#### P7 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/memory.py:97` `keep` | `tools/approaches.py:1049` `tools/sim/acting_character_630_test.py:110` `tools/sim/approaches_826_test.py:299,322` `tools/sim/cavalier_dialogue_c122_test.py:38` `tools/sim/memory_rows_478_test.py:34,48,58` `tools/sim/obligations_481_test.py:43` `tools/sim/purchase_writes_c182_test.py:212,214` `tools/sim/recall_827_test.py:190,345,346` `tools/sim/remark_850_test.py:470,471` `tools/sim/reply_speak_726_test.py:224,225,226,227,228` |

#### F1 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/enchanting.py:139` `enchant` | `simbot.py:702` `tools/sim/coin_out_804_test.py:292` `tools/sim/gear_generation_c133_test.py:139,143` `tools/sim/reagent_stack_740_test.py:65,71,76,83,88` |
| `engine/equipment.py:65` `equip` | `simbot.py:585` `tools/sim/cavalier_dialogue_c122_test.py:31,73,85,120` `tools/sim/public_identification_c122_test.py:28` `tools/sim/public_identity_c122_test.py:42,73,78` `tools/sim/spell_power_test.py:92,101` `tools/sim/starting_weapons_c114_test.py:58` |
| `scenes/gear_actions.py:141` `GearActions.gear_click` | `tools/sim/gear_pane_test.py:50,53,55,57,65` |

#### F2 in support code

| Definition | Direct callers |
| --- | --- |
| `scenes/shop_actions.py:638` `ShopActions.settle_sale` | `tools/sim/bind_sale_876_test.py:159,204,346` `tools/sim/lots_one_sale_877_test.py:142,145,545` `tools/sim/sale_row_872_test.py:191,206` `tools/sim/sale_settles_822_test.py:408` `tools/sim/stale_sale_873_test.py:370` |
| `scenes/shop_actions.py:698` `ShopActions.finish_sale` | `tools/sim/left_lying_417_test.py:110` `tools/sim/lots_one_sale_877_test.py:405,413,449` `tools/sim/one_purse_802_test.py:135` `tools/sim/trade_goods_545_test.py:143` |

#### F3 in support code

| Definition | Direct callers |
| --- | --- |
| `scenes/inventory_actions.py:1832` `InventoryActions.ensure_stock` | `simbot.py:1784` `tools/sim/contested_purchase_c179_test.py:137,166` |
| `scenes/shop_actions.py:302` `ShopActions.buy_ware` | `tools/sim/carried_fact_875_test.py:322` `tools/sim/coin_buys_796_test.py:85,91` `tools/sim/intent_fields_646_test.py:278,290,299` `tools/sim/market_telling_c182_test.py:56` `tools/sim/one_price_418_test.py:63` `tools/sim/purchase_writes_c182_test.py:97,176,220` `tools/sim/reader_numbers_844_test.py:396` `tools/sim/stay_outcome_c148_test.py:36,51` `tools/sim/trade_funds_c128_test.py:31` `tools/sim/trade_narration_c132_test.py:43` |
| `scenes/shop_actions.py:450` `ShopActions.buy_stock_item` | `tools/sim/purchase_writes_c182_test.py:144` `tools/sim/trade_funds_c128_test.py:37` `tools/sim/trade_narration_c132_test.py:39` |
| `scenes/shop_actions.py:1345` `ShopActions.buy_selection` | `tools/sim/market_click_c131_test.py:152` `tools/sim/market_customer_c131_test.py:65` `tools/sim/stale_buy_874_test.py:299` |
| `storage/campaign.py:1241` `CampaignStore.save_merchant_restock` | `tools/sim/contested_purchase_c179_test.py:177,191` |
| `storage/campaign.py:1253` `CampaignStore.take_merchant_stock` | `tools/sim/purchase_writes_c182_test.py:147` |

#### F4 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/inventory.py:228` `add` | `tools/nightrun.py:421` `tools/sim/fight_row_commit_760_test.py:97` `tools/sim/inventory_credit_c270_test.py:20,24,30` `tools/sim/reagent_stack_740_test.py:55,102` `tools/sim/reopened_item_ids_c313_test.py:264` `tools/sim/tellings_498_test.py:213` `tools/sim/trial_test.py:34,92` |
| `engine/inventory.py:584` `take` | `tools/sim/intent_fields_646_test.py:283,296` `tools/sim/trade_goods_545_test.py:142` `tools/sim/used_on_645_test.py:58` |
| `engine/inventory.py:636` `move_lots` | `tools/sim/custody_lots_c169_test.py:24,41,68,76,84` `tools/sim/folio_seal_c200_test.py:144` `tools/sim/reopened_item_ids_c313_test.py:269` |
| `engine/inventory.py:661` `take_item` | `tools/sim/lot_selection_c270_test.py:219,230,236,238,246,256,258` `tools/sim/reopened_item_ids_c313_test.py:267,295` `tools/sim/turn_items_c306_test.py:58` |
| `engine/inventory.py:705` `remove_goods` | `tools/sim/contract_goods_676_test.py:77` `tools/sim/perks_world_test.py:224` |
| `engine/inventory.py:740` `ground_items` | `tools/sim/holding_move_c269_test.py:49` `tools/sim/inventory_credit_c270_test.py:56` `tools/sim/lot_actions_c273_test.py:49,388` `tools/sim/lot_sale_c270_test.py:39` `tools/sim/purchase_writes_c182_test.py:154` `tools/sim/reopened_item_ids_c313_test.py:21` `tools/sim/withheld_lot_c273_test.py:61,97` `tools/sim/wrong_lot_c312_test.py:39` |
| `engine/inventory.py:747` `leave_on_ground` | `tools/interp_eval.py:307` `tools/sim/active_sources_c121_test.py:28` `tools/sim/agreement_topic_c156_test.py:83` `tools/sim/holding_c267_test.py:150,152` `tools/sim/holding_move_c269_test.py:159,363` `tools/sim/inference_objects_c186_test.py:33` `tools/sim/night_crashes_492_test.py:73` `tools/sim/outcome_prose_c102_test.py:89,119,128` `tools/sim/pickup_goods_677_test.py:50` `tools/sim/pluck_harvest_690_test.py:33` `tools/sim/reopened_item_ids_c313_test.py:137,280` `tools/sim/scenery_test.py:37` |
| ↳ | `tools/sim/turn_items_c306_test.py:45` `tools/sim/turn_state_c306_test.py:34` |
| `scenes/inventory_actions.py:358` `InventoryActions.to_pack` | `tools/acceptance.py:99` `tools/sim/cavalier_dialogue_c122_test.py:116` `tools/sim/held_stock_545_test.py:160` `tools/sim/hunt_rules_847_test.py:233` `tools/sim/intent_fields_646_test.py:284` `tools/sim/inventory_credit_c270_test.py:46` `tools/sim/left_lying_417_test.py:49,55` `tools/sim/line_stood_644_test.py:231` `tools/sim/mentor_test.py:226,246` `tools/sim/own_words_845_test.py:306,489` `tools/sim/purchase_handoff_c197_test.py:71` `tools/sim/purchase_writes_c182_test.py:29` |
| ↳ | `tools/sim/question_deed_833_test.py:146` `tools/sim/question_lets_go_846_test.py:173` `tools/sim/questions_gone_860_test.py:161` `tools/sim/ruling_test.py:145` `tools/sim/sale_settles_822_test.py:45` `tools/sim/shop_click_test.py:77,86` `tools/sim/spells_test.py:128,135,140,168` `tools/sim/used_on_645_test.py:59,197` `tools/sim/ways_545_test.py:250,267` |
| `scenes/inventory_actions.py:394` `InventoryActions.consume` | `tools/sim/needs_test.py:91,94` `tools/sim/perks_world_test.py:204,210,214,217` |
| `scenes/inventory_actions.py:489` `InventoryActions.receive_key_item` | `tools/sim/key_identity_c267_test.py:31,221` |
| `scenes/inventory_actions.py:1158` `InventoryActions.give_to_hire` | `tools/sim/coin_out_804_test.py:241` |

#### F5 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/act.py:1377` `_person` | `tools/sim/belief_row_832_test.py:222,338` |
| `engine/entities.py:178` `begin` | `tools/sim/bus_454_test.py:74` `tools/sim/identity_test.py:91` `tools/sim/prepared_party_488_test.py:64` `tools/sim/stay_test.py:103` `tools/sim/stop_people_755_test.py:230` |
| `engine/entities.py:190` `move` | `tools/sim/grounded_inspection_c161_test.py:223` `tools/sim/identity_test.py:93,99` `tools/sim/known_part_812_test.py:102,197` `tools/sim/prepared_party_488_test.py:66` `tools/sim/private_record_c158_test.py:233,234` `tools/sim/targets_593_test.py:71` |
| `engine/features.py:205` `change` | `tools/sim/chalk_door_c119_test.py:134,138` `tools/sim/known_part_812_test.py:127,208` `tools/sim/physical_placement_c201_test.py:144` `tools/sim/prepared_ground_c105_test.py:83` `tools/sim/registered_opening_c183_test.py:43` `tools/sim/road_rescue_faults.py:47,49` |
| `engine/features.py:303` `register` | `tools/action_inference.py:135` `tools/approaches.py:1057` `tools/investigation_start.py:112` `tools/sim/act_595_test.py:39` `tools/sim/act_grammar_606_test.py:49` `tools/sim/act_needs_823_test.py:38` `tools/sim/act_switch_603_test.py:64,119` `tools/sim/act_waits_596_test.py:38` `tools/sim/bystander_witness_c158_test.py:80,82` `tools/sim/camp_observation_c110_test.py:53` `tools/sim/confidence_start_c158_test.py:28` `tools/sim/encounter_watch_c107_test.py:75` |
| ↳ | `tools/sim/feat_out_624_test.py:96` `tools/sim/feature_observation_c157_test.py:84` `tools/sim/grounded_inspection_c161_test.py:75,77` `tools/sim/improv_outcome_c201_test.py:18` `tools/sim/improv_test.py:56` `tools/sim/improvised_effect_c181_test.py:28,102` `tools/sim/inference_frame_c186_test.py:34,35,36,38` `tools/sim/inspection_routing_c161_test.py:54` `tools/sim/interpreter_context_c160_test.py:120,122` `tools/sim/interview_play_c157_test.py:60` `tools/sim/investigation_start_c157_test.py:27` `tools/sim/keeper_account_c164_test.py:97,100` |
| ↳ | `tools/sim/known_part_812_test.py:97,99,101,103,158,178,192,194,196,237` `tools/sim/material_inspection_c162_test.py:81,83,206,209` `tools/sim/plan_limit_test.py:71,72` `tools/sim/prebuild/first_domino_c124_test.py:64` `tools/sim/prepared_ground_c105_test.py:29,31,96,98,100` `tools/sim/private_record_c158_test.py:92,95` `tools/sim/quarry_track_sources_c121_test.py:33` `tools/sim/record_denial_c158_test.py:64,66` `tools/sim/record_exterior_c158_test.py:65,67,124` `tools/sim/record_referent_c158_test.py:54,56` `tools/sim/registered_opening_c183_test.py:32,33,35` `tools/sim/road_rescue_faults.py:41` |
| ↳ | `tools/sim/sought_ruled_882_test.py:378` `tools/sim/targets_593_test.py:59,60` `tools/sim/way_out_move_880_test.py:261` `tools/sim/witness_address_c158_test.py:91,93` `tools/sim/witness_page_play_c158_test.py:76,79` |
| `engine/objects.py:99` `make` | `tools/approaches.py:1059` `tools/ruling_eval.py:280,282` `tools/sim/act_595_test.py:40,178,209` `tools/sim/act_grammar_606_test.py:48` `tools/sim/act_needs_823_test.py:40,41` `tools/sim/act_ruling_594_test.py:33,34,82,210` `tools/sim/act_switch_603_test.py:65,81,145` `tools/sim/acting_character_630_test.py:59` `tools/sim/by_name_c307_test.py:198` `tools/sim/change_numbers_625_test.py:28` `tools/sim/conditional_prop_c162_test.py:94,136,137,172` `tools/sim/contract_physical_c209_test.py:122` |
| ↳ | `tools/sim/contract_ruling_c209_test.py:33,34,101,149,185` `tools/sim/declaration_binding_c200_test.py:54` `tools/sim/deed_marks_c204_test.py:42` `tools/sim/exact_placement_c209_test.py:21` `tools/sim/history_authority_c160_test.py:91` `tools/sim/holding_c267_test.py:154,156,157,159` `tools/sim/holding_move_c269_test.py:74,100,205,228,285,425,462,497` `tools/sim/improv_material_c187_test.py:41` `tools/sim/improv_outcome_c201_test.py:19,21` `tools/sim/improv_test.py:71,80` `tools/sim/improvised_effect_c181_test.py:29,30,101` `tools/sim/inference_objects_c186_test.py:19,20,22,24,26` |
| ↳ | `tools/sim/inspection_routing_c161_test.py:66,67` `tools/sim/lodging_agreement_c154_test.py:146,212` `tools/sim/lodging_opening_c154_test.py:46` `tools/sim/lot_actions_c273_test.py:344,394,413` `tools/sim/marker_authority_c151_test.py:25` `tools/sim/material_condition_c162_test.py:57,58,113` `tools/sim/material_inspection_c162_test.py:85,201,236,237,260,261,292,293,321,322` `tools/sim/object_terms_c155_test.py:49,53` `tools/sim/object_work_c155_test.py:40,42,43,45,128,168,169,188` `tools/sim/objects_592_test.py:106,107,121,134,144,147,153,154,176,177,185,192` `tools/sim/owned_act_c187_test.py:37` `tools/sim/pack_observation_c190_test.py:61,99` |
| ↳ | `tools/sim/physical_placement_c201_test.py:91` `tools/sim/physical_turn_account_c164_test.py:78` `tools/sim/placed_marker_c151_test.py:19,89,90,91` `tools/sim/take_contract_c209_test.py:37,38,39,40` `tools/sim/targets_593_test.py:61,62,64,66` `tools/sim/turn_items_c306_test.py:78,128,132,178,180` |
| `engine/objects.py:258` `drop` | `tools/sim/improv_material_c187_test.py:84` `tools/sim/object_work_c155_test.py:105` `tools/sim/objects_592_test.py:123,191` `tools/sim/owned_act_c187_test.py:93` `tools/sim/pack_observation_c190_test.py:107` `tools/sim/placed_marker_c151_test.py:112` |
| `engine/objects.py:274` `change` | `tools/sim/act_ruling_594_test.py:214,217,240` `tools/sim/contract_physical_c209_test.py:116,121,128` `tools/sim/contract_ruling_c209_test.py:184` `tools/sim/holding_c267_test.py:158` `tools/sim/inference_objects_c186_test.py:25` `tools/sim/lodging_agreement_c154_test.py:147,225` `tools/sim/lodging_opening_c154_test.py:47` `tools/sim/object_terms_c155_test.py:51` `tools/sim/object_work_c155_test.py:41,44,46,127,129,171,187,189` `tools/sim/objects_592_test.py:160,165` `tools/sim/placed_marker_c151_test.py:97,102` `tools/sim/prepared_ground_c105_test.py:85` |
| ↳ | `tools/sim/targets_593_test.py:67,111` |
| `engine/objects.py:306` `trim` | `tools/sim/object_work_c155_test.py:143` `tools/sim/objects_592_test.py:148` |
| `storage/campaign.py:527` `CampaignStore.save_entity` | `data/replay/scripts/stub_party.py:79` `tools/investigation_start.py:59,117` `tools/sim/approaches_826_test.py:308` `tools/sim/bystander_witness_c158_test.py:89,136` `tools/sim/chalk_door_c119_test.py:141` `tools/sim/conditional_prop_c162_test.py:96,112,123` `tools/sim/contract_ruling_c209_test.py:74,176,192` `tools/sim/declaration_question_c200_test.py:50` `tools/sim/deed_marks_c204_test.py:35,47,114,178,185` `tools/sim/ferry_order_c200_test.py:133,157` `tools/sim/folio_seal_c200_test.py:103` `tools/sim/grounded_inspection_c161_test.py:81,146` |
| ↳ | `tools/sim/holding_c267_test.py:161` `tools/sim/holding_move_c269_test.py:125,132,137,288` `tools/sim/inspection_routing_c161_test.py:61,94,101,146` `tools/sim/interpreter_context_c160_test.py:128,135` `tools/sim/invoice_concession_c186_test.py:34` `tools/sim/keeper_account_c164_test.py:106,162,221` `tools/sim/marker_authority_c151_test.py:55` `tools/sim/material_inspection_c162_test.py:325` `tools/sim/offer_controls_c205_test.py:67,86` `tools/sim/people_422_test.py:131` `tools/sim/physical_turn_account_c164_test.py:85` `tools/sim/private_record_c158_test.py:99,108,137,141,145,148,152,232` |
| ↳ | `tools/sim/purchase_pane_c182_test.py:90` `tools/sim/record_denial_c158_test.py:70,119` `tools/sim/record_exterior_c158_test.py:70,118,129` `tools/sim/record_referent_c158_test.py:61,81` `tools/sim/rule_offers_c205_test.py:67,130,150` `tools/sim/ruling_test.py:96` `tools/sim/shared_actor_c198_test.py:35` `tools/sim/shared_road_c198_test.py:98` `tools/sim/take_contract_c209_test.py:42,64` `tools/sim/turn_items_c306_test.py:49,119,131,134,192,196,200` `tools/sim/unfamiliar_support_c199_test.py:72` `tools/sim/witness_address_c158_test.py:98` |
| ↳ | `tools/sim/witness_page_play_c158_test.py:85` `tools/sim/witness_ruling_c158_test.py:186,187,207,213,231,237` |
| `storage/campaign.py:548` `CampaignStore.delete_entity` | `tools/ruling_eval.py:350` `tools/sim/follows_619_test.py:204` `tools/sim/holding_move_c269_test.py:113` |

#### F6 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/along.py:41` `set_down` | `tools/sim/goes_along_852_test.py:279,295,302` `tools/sim/waits_864_test.py:137,144,156,186,203` |
| `engine/pulse.py:913` `move_npc` | `tools/sim/authored_knows_861_test.py:160` `tools/sim/quarry_bearing_c121_test.py:129,133` `tools/sim/quarry_evidence_c121_test.py:85` `tools/sim/signed_862_test.py:436` |
| `engine/situation_parts.py:217` `give_stock` | `tools/sim/intent_fields_646_test.py:231,241,246,259,265` `tools/sim/purchase_quote_c182_test.py:43,221` `tools/sim/purchase_writes_c182_test.py:171` `tools/sim/turn_items_c306_test.py:75,117` `tools/sim/work_barter_c130_test.py:174,184` |
| `engine/situation_parts.py:231` `take_stock` | `tools/sim/held_stock_545_test.py:128` `tools/sim/purchase_quote_c182_test.py:205,209,219` `tools/sim/turn_items_c306_test.py:76` `tools/sim/work_barter_c130_test.py:186` |
| `storage/campaign.py:1069` `CampaignStore.save_npc_later` | `tools/sim/purchase_writes_c182_test.py:48` |
| `storage/campaign.py:1075` `CampaignStore.flush_later` | `tools/sim/contested_purchase_c179_test.py:195` |
| `storage/campaign.py:1178` `CampaignStore.save_place` | `tools/acceptance.py:109` `tools/approaches.py:1055` `tools/interp_eval.py:309` `tools/scratch/camp_probe.py:23` `tools/sim/active_sources_c121_test.py:29,36` `tools/sim/agreement_topic_c156_test.py:84` `tools/sim/ambush_cap_705_test.py:34,44` `tools/sim/arc_body_test.py:29` `tools/sim/arc_contact_679_test.py:44` `tools/sim/arc_names_737_test.py:68` `tools/sim/arc_site_test.py:43` `tools/sim/assault_824_test.py:86` |
| ↳ | `tools/sim/authored_person_857_test.py:267` `tools/sim/cataclysm_v2_test.py:70` `tools/sim/chalk_door_c119_test.py:39` `tools/sim/first_time_notes_854_test.py:124,208` `tools/sim/goes_along_852_test.py:69` `tools/sim/holding_c267_test.py:153` `tools/sim/holding_move_c269_test.py:160,364,449` `tools/sim/inference_objects_c186_test.py:34` `tools/sim/key_identity_c267_test.py:142` `tools/sim/know_again_test.py:138` `tools/sim/law_test.py:116` `tools/sim/locks_test.py:83,143` |
| ↳ | `tools/sim/long_campaign_test.py:53` `tools/sim/marker_authority_c151_test.py:58` `tools/sim/mentor_test.py:382,395` `tools/sim/mercy_first_hunt_c114_test.py:70` `tools/sim/moments_test.py:69,114,123,135,139,147` `tools/sim/night_crashes_492_test.py:62` `tools/sim/objects_592_test.py:175` `tools/sim/old_player_row_747_test.py:48` `tools/sim/open_no_arrival_764_test.py:160` `tools/sim/outcome_prose_c102_test.py:18,90,120,129,150` `tools/sim/party_test.py:20` `tools/sim/person_need_c100_test.py:29` |
| ↳ | `tools/sim/physical_presence_c177_test.py:102` `tools/sim/pickup_goods_677_test.py:51` `tools/sim/pluck_harvest_690_test.py:34,84` `tools/sim/prebuild/first_domino_c124_test.py:45` `tools/sim/quest_body_c202_test.py:51,141` `tools/sim/refused_thing_839_test.py:70` `tools/sim/registration_545_test.py:222` `tools/sim/remark_850_test.py:161` `tools/sim/reopened_item_ids_c313_test.py:139,281` `tools/sim/road_holder_c210_test.py:113,161,179,250,291` `tools/sim/road_offer_c210_test.py:341` `tools/sim/safety_test.py:78,87,88` |
| ↳ | `tools/sim/scenery_test.py:38` `tools/sim/screen_handoff_c137_test.py:276` `tools/sim/stakes_test.py:99` `tools/sim/stay_test.py:92,94` `tools/sim/stop_people_755_test.py:111,117` `tools/sim/stop_ways_734_test.py:363` `tools/sim/storage_test.py:31` `tools/sim/tables_live_640_test.py:201` `tools/sim/taught_test.py:158` `tools/sim/turn_items_c306_test.py:46,147` `tools/sim/turn_state_c306_test.py:35` `tools/sim/visiting_role_856_test.py:100` |
| ↳ | `tools/sim/waits_864_test.py:63` |
| `storage/campaign.py:1266` `CampaignStore.save_npc` | `simlib.py:1085` `tools/acceptance.py:106` `tools/action_inference.py:132` `tools/approaches.py:1051` `tools/interp_eval.py:238,245` `tools/sim/ability_hunt_685_test.py:79` `tools/sim/action_contract_c208_test.py:283,422` `tools/sim/actor_reactions_c180_test.py:25` `tools/sim/ally_by_look_853_test.py:65,169,181` `tools/sim/approach_859_test.py:398,479,591,604,628,638,692` `tools/sim/approaches_826_test.py:323` `tools/sim/arc_contact_679_test.py:76,82` |
| ↳ | `tools/sim/arc_names_737_test.py:138` `tools/sim/arrival_listener_c103_test.py:26,59,69` `tools/sim/assault_824_test.py:77` `tools/sim/audit_test.py:110` `tools/sim/authored_knows_861_test.py:159,250,269,343` `tools/sim/authored_person_857_test.py:121,142,178,186,191,219,264,324` `tools/sim/banter_test.py:67` `tools/sim/belief_row_832_test.py:325,333` `tools/sim/bind_sale_876_test.py:239,242` `tools/sim/bribe_test.py:34` `tools/sim/brief_486_test.py:66` `tools/sim/budget_468_test.py:75,202` |
| ↳ | `tools/sim/captive_names_746_test.py:148,151` `tools/sim/carried_fact_875_test.py:77` `tools/sim/cataclysm_v2_test.py:69` `tools/sim/cavalier_dialogue_c122_test.py:40,122` `tools/sim/character_journal_test.py:32,34,42,47,57` `tools/sim/checkout_choice_c182_test.py:43` `tools/sim/checkout_recovery_c186_test.py:28` `tools/sim/checkout_tender_c182_test.py:31` `tools/sim/circumstances_483_test.py:50,53,75,85` `tools/sim/circumstances_483b_test.py:37,61,79` `tools/sim/claims_482_test.py:28` `tools/sim/commit_meta_762_test.py:105` |
| ↳ | `tools/sim/compound_custody_c170_test.py:29` `tools/sim/compound_domains_c170_test.py:76` `tools/sim/compound_hearing_c170_test.py:61` `tools/sim/consequential_authority_c183_test.py:56` `tools/sim/contested_purchase_c179_test.py:27,99,134,139,185,193` `tools/sim/contract_goods_676_test.py:28,29,98,110` `tools/sim/counter_occurrence_c182_test.py:36` `tools/sim/court_test.py:38,73` `tools/sim/custody_return_c169_test.py:27,87,130,138` `tools/sim/custody_topic_c182_test.py:28` `tools/sim/deal_card_878_test.py:147,208` `tools/sim/deal_change_901_test.py:99,198` |
| ↳ | `tools/sim/deal_lapse_900_test.py:105,188,528` `tools/sim/deal_words_879_test.py:107,247,508` `tools/sim/deed_history_c175_test.py:20,71` `tools/sim/deferral_469_test.py:66` `tools/sim/disguise_controls_c122_test.py:56` `tools/sim/displayed_price_c195_test.py:39` `tools/sim/drift_cursor_436_test.py:27,58` `tools/sim/drift_test.py:38` `tools/sim/end_reading_598_test.py:88,95` `tools/sim/events_test.py:135,148` `tools/sim/first_result_821_test.py:97,365` `tools/sim/first_time_notes_854_test.py:121,293,497,589` |
| ↳ | `tools/sim/follows_619_test.py:208` `tools/sim/gift_handover_c169_test.py:38` `tools/sim/gift_receipts_c171_test.py:48` `tools/sim/goes_along_852_test.py:65,298` `tools/sim/guest_threshold_c122_test.py:44` `tools/sim/handin_away_694_test.py:37,38,87` `tools/sim/handin_payer_691_test.py:30,31,32,62` `tools/sim/held_stock_545_test.py:219,227` `tools/sim/hunt_rules_847_test.py:446,449,491,493` `tools/sim/identity_test.py:53` `tools/sim/inference_frame_c186_test.py:28,32` `tools/sim/inference_isolation_c186_test.py:99` |
| ↳ | `tools/sim/inner_life_test.py:48,59,63,79` `tools/sim/intercept_test.py:105,150` `tools/sim/invoice_concession_c186_test.py:26` `tools/sim/invoice_reader_c186_test.py:22` `tools/sim/journal_heard_test.py:34,45` `tools/sim/know_again_test.py:137` `tools/sim/law_test.py:100` `tools/sim/lessons_test.py:148` `tools/sim/line_stood_644_test.py:311` `tools/sim/listed_price_c194_test.py:22` `tools/sim/local_journey_authority_c183_test.py:63` `tools/sim/locks_test.py:63` |
| ↳ | `tools/sim/lodging_speaker_c154_test.py:29` `tools/sim/long_campaign_test.py:50,73` `tools/sim/lot_actions_c273_test.py:140,173,201,221,248,289,327` `tools/sim/lot_handin_c273_test.py:24` `tools/sim/lot_prompt_c273_test.py:59` `tools/sim/lot_sale_c270_test.py:28` `tools/sim/market_click_c131_test.py:40` `tools/sim/market_customer_c131_test.py:41` `tools/sim/market_deeds_c176_test.py:33,139` `tools/sim/market_language_c129_test.py:33` `tools/sim/market_outgoing_c132_test.py:27` `tools/sim/market_refresh_c131_test.py:21` |
| ↳ | `tools/sim/market_replay_c131_test.py:24` `tools/sim/market_selection_c182_test.py:30` `tools/sim/market_telling_c182_test.py:18` `tools/sim/market_turn_c132_test.py:34,94` `tools/sim/masked_cavalier_play_c122_test.py:111` `tools/sim/matters_test.py:151` `tools/sim/meal_choice_c273_test.py:233` `tools/sim/memory_rows_478_test.py:28,36,49` `tools/sim/memory_rows_test.py:23,36` `tools/sim/mentor_addressed_840_test.py:96` `tools/sim/mentor_test.py:57,67,381` `tools/sim/mercy_controls_c114_test.py:27` |
| ↳ | `tools/sim/mercy_survivors_c114_test.py:33,139` `tools/sim/motives_test.py:31,55` `tools/sim/mourning_seasons_430_test.py:26` `tools/sim/night_continuity_473_test.py:127` `tools/sim/nightrun_review_test.py:101` `tools/sim/note_when_due_808_test.py:157` `tools/sim/obligations_481_test.py:36,44` `tools/sim/obligations_481b_test.py:73` `tools/sim/old_player_row_747_test.py:45` `tools/sim/own_words_845_test.py:271,951` `tools/sim/page_words_848_test.py:264` `tools/sim/parley_test.py:134` |
| ↳ | `tools/sim/passage_stands_464_test.py:63` `tools/sim/pastimes_test.py:39,40` `tools/sim/payment_purpose_c182_test.py:31` `tools/sim/payment_routing_c182_test.py:44` `tools/sim/perception_subject_c189_test.py:23` `tools/sim/person_need_c100_test.py:26` `tools/sim/phone_pane_clarity_c296_test.py:29` `tools/sim/physical_presence_c177_test.py:99` `tools/sim/playthrough_1030_test.py:68,78` `tools/sim/posted_checkout_c186_test.py:28,33` `tools/sim/prebuild/masked_cavalier_c122_test.py:44,72,75` `tools/sim/prepared_470_test.py:60` |
| ↳ | `tools/sim/prepared_talk_485_test.py:132` `tools/sim/proof_bench_476_test.py:34,38,48` `tools/sim/proposal_words_545_test.py:133,138` `tools/sim/public_identification_c122_test.py:38,55` `tools/sim/pulse_v2_test.py:126` `tools/sim/purchase_authority_c182_test.py:55` `tools/sim/purchase_dispatch_c182_test.py:36` `tools/sim/purchase_handoff_c197_test.py:56` `tools/sim/purchase_pane_c182_test.py:30,202` `tools/sim/purchase_quote_c182_test.py:39` `tools/sim/purchase_writes_c182_test.py:25,216` `tools/sim/quarry_bearing_c121_test.py:94,114,144` |
| ↳ | `tools/sim/quarry_controls_c121_test.py:38,53` `tools/sim/quarry_evidence_c121_test.py:84` `tools/sim/quarry_language_c121_test.py:102,151` `tools/sim/reactions_test.py:39,40,41,50` `tools/sim/reagent_stack_740_test.py:107` `tools/sim/recall_827_test.py:134,146,179,191` `tools/sim/refused_thing_839_test.py:62,287,414,434` `tools/sim/regard_480_test.py:59,81,94` `tools/sim/remark_850_test.py:153,351,369,387,399,472,521` `tools/sim/rename_lethoria_test.py:50` `tools/sim/rename_meravia_test.py:40` `tools/sim/reply_decide_725_test.py:188` |
| ↳ | `tools/sim/reply_speak_726_test.py:229` `tools/sim/road_holder_c210_test.py:55,110,158,247,288` `tools/sim/road_offer_c210_test.py:338` `tools/sim/ruling_test.py:117` `tools/sim/safety_test.py:79,91` `tools/sim/sale_row_872_test.py:42` `tools/sim/sale_settles_822_test.py:302,314` `tools/sim/scene_rollback_465_test.py:50,55` `tools/sim/seller_arithmetic_c182_test.py:26` `tools/sim/seller_knowledge_c188_test.py:43` `tools/sim/seller_product_fact_c188_test.py:24` `tools/sim/seller_publication_c182_test.py:29` |
| ↳ | `tools/sim/seller_purpose_c182_test.py:28` `tools/sim/signed_862_test.py:318,440` `tools/sim/situation_ruling_547_test.py:528,532` `tools/sim/situations_542_test.py:99,104,109` `tools/sim/stale_buy_874_test.py:54` `tools/sim/stale_sale_873_test.py:58,287` `tools/sim/standing_by_863_test.py:142,354` `tools/sim/standing_test.py:52` `tools/sim/statehash_438_test.py:26,35` `tools/sim/stay_outcome_c148_test.py:27,112` `tools/sim/stop_people_755_test.py:108` `tools/sim/storage_test.py:27,49` |
| ↳ | `tools/sim/tables_live_640_test.py:198` `tools/sim/talk_reopen_759_test.py:132,153,297` `tools/sim/town_behind_735_test.py:146` `tools/sim/town_memory_484_test.py:54` `tools/sim/transfer_shadow_c166_test.py:42` `tools/sim/turn_items_c306_test.py:40` `tools/sim/turn_purse_c306_test.py:153,345` `tools/sim/unsaid_825_test.py:49,128,198,199,240,246,247` `tools/sim/used_on_645_test.py:119,144` `tools/sim/visiting_role_856_test.py:97,143,148` `tools/sim/voices_test.py:114` `tools/sim/waits_864_test.py:59` |
| ↳ | `tools/sim/ways_545_test.py:137,150,175` `tools/sim/witness_address_c158_test.py:90` `tools/sim/witness_page_play_c158_test.py:75` `tools/sim/work_barter_c130_test.py:41,104` `tools/sim/work_consent_c147_test.py:41,129` `tools/sim/world_operation_466_test.py:64,127` |

#### F7 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/obligations.py:32` `open_` | `simlib.py:1167` `tools/interp_eval.py:273` `tools/sim/deal_card_878_test.py:1006` `tools/sim/deal_change_901_test.py:573,734` `tools/sim/deal_lapse_900_test.py:430` `tools/sim/deal_words_879_test.py:693` `tools/sim/held_stock_545_test.py:196` `tools/sim/hire_brief_488b_test.py:92` `tools/sim/inference_evidence_c185_test.py:18,19` `tools/sim/invoice_concession_c186_test.py:30` `tools/sim/keeper_account_c164_test.py:181` `tools/sim/key_identity_c267_test.py:136,224` |
| ↳ | `tools/sim/lodging_agreement_c154_test.py:64` `tools/sim/obligations_481_test.py:40,99,111` `tools/sim/obligations_481b_test.py:74,87` `tools/sim/posting_title_867_test.py:104,105` `tools/sim/purchase_quote_c182_test.py:280` `tools/sim/remark_850_test.py:259` `tools/sim/spoken_commitments_c191_test.py:31,47` `tools/sim/ways_545_test.py:433,445` `tools/sim/work_barter_c130_test.py:105,131,165,196` `tools/sim/work_consent_c147_test.py:83,108,123,130,153,158,180` |
| `engine/obligations.py:89` `find` | `tools/sim/cavalier_dialogue_c122_test.py:112` `tools/sim/first_outing_c106_test.py:77` `tools/sim/obligations_481_test.py:50` |
| `engine/obligations.py:101` `close` | `simlib.py:1183` `tools/interp_eval.py:268` `tools/sim/deal_card_878_test.py:1029` `tools/sim/held_stock_545_test.py:221` `tools/sim/hire_brief_488b_test.py:99` `tools/sim/obligations_481_test.py:55,61` `tools/sim/spoken_commitments_c191_test.py:46` `tools/sim/work_consent_c147_test.py:157` |
| `scenes/guild_actions.py:533` `GuildActions.on_abandon_quest` | `tools/sim/held_stock_545_test.py:203` `tools/sim/mentor_test.py:130` |

#### F8 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/drift.py:291` `apply_player` | `tools/sim/drift_test.py:119` |
| `engine/events.py:683` `finish` | `tools/sim/threads_test.py:133` |
| `engine/events.py:1352` `apply_player_events` | `tools/sim/cataclysm_v2_test.py:95,111` `tools/sim/events_test.py:163,172` `tools/sim/fight_purpose_765_test.py:310` |
| `scenes/arc_actions.py:372` `ArcActions.camp_fight_over` | `tools/sim/captive_test.py:86` |
| `scenes/arc_actions.py:681` `ArcActions.finish_arc` | `tools/sim/party_test.py:82` |

#### F9 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/session.py:135` `CampaignSession.scene` | `data/replay/scripts/stub_fight.py:78,94` `data/replay/scripts/stub_party.py:77,86` `simbot.py:137` `simlib.py:853` `tools/declaration_trial.py:120` `tools/event_trial.py:87` `tools/eventrun.py:562` `tools/hour_run.py:865,869,931` `tools/interp_eval.py:178` `tools/live_check.py:68,147` `tools/nightrun.py:710` `tools/rerun.py:438,665` |
| ↳ | `tools/ruling_eval.py:241` `tools/sim/action_contract_c208_test.py:238` `tools/sim/actor_reactions_c180_test.py:31` `tools/sim/arc_owner_c202_test.py:37` `tools/sim/boss_transcript.py:29` `tools/sim/chalk_door_c119_test.py:67` `tools/sim/character_context_c178_test.py:41,68,78,98` `tools/sim/contested_purchase_c179_test.py:49,120` `tools/sim/contract_physical_c209_test.py:23,279,291,304` `tools/sim/declaration_binding_c200_test.py:128,137` `tools/sim/declaration_play_c200_test.py:62` `tools/sim/declaration_question_c200_test.py:95` |
| ↳ | `tools/sim/deed_history_c175_test.py:38` `tools/sim/displayed_price_c195_test.py:106` `tools/sim/ferry_order_c200_test.py:34` `tools/sim/folio_seal_c200_test.py:52` `tools/sim/holding_move_c269_test.py:229,241,261,299` `tools/sim/improv_material_c187_test.py:37,76,87` `tools/sim/improvised_effect_c181_test.py:100,114,121` `tools/sim/meal_choice_c273_test.py:162,266` `tools/sim/owned_act_c187_test.py:24,85,96` `tools/sim/pack_observation_c190_test.py:66` `tools/sim/physical_placement_c201_test.py:27` `tools/sim/physical_presence_c177_test.py:91` |
| ↳ | `tools/sim/purchase_handoff_c197_test.py:47` `tools/sim/purchase_pane_c182_test.py:207` `tools/sim/quest_body_c202_test.py:75` `tools/sim/registered_opening_c183_test.py:41,94` `tools/sim/reopened_item_ids_c313_test.py:153` `tools/sim/rollback_declared_720_test.py:303` `tools/sim/shared_actor_c198_test.py:98` `tools/sim/shared_consequence_c198_test.py:97` `tools/sim/spoken_destination_c183_test.py:60` `tools/sim/support_axis_c199_test.py:68` `tools/sim/support_publication_c199_test.py:37` `tools/sim/talk_owner_c182_test.py:33` |
| ↳ | `tools/support_inference_trial.py:104,158` `tools/transfer_shadow.py:267` |
| `scenes/gear_actions.py:19` `GearActions.outfit_change` | `tools/sim/expected_guest_c122_test.py:84,88` |
| `storage/campaign.py:679` `CampaignStore.character_rows` | `tools/declaration_trial.py:117` `tools/sim/action_contract_c208_test.py:237` `tools/sim/arc_owner_c202_test.py:36` `tools/sim/character_context_c178_test.py:105,115` `tools/sim/contested_purchase_c179_test.py:48` `tools/sim/contract_physical_c209_test.py:29` `tools/sim/contract_ruling_c209_test.py:40,180` `tools/sim/declaration_binding_c200_test.py:127,136` `tools/sim/declaration_play_c200_test.py:61` `tools/sim/declaration_question_c200_test.py:94` `tools/sim/deed_marks_c204_test.py:59,123` `tools/sim/deed_turn_c204_test.py:61,66` |
| ↳ | `tools/sim/ferry_order_c200_test.py:32,39` `tools/sim/folio_seal_c200_test.py:17,51` `tools/sim/grounded_inspection_c161_test.py:207` `tools/sim/holding_move_c269_test.py:34,322,326,335,349,417,430,452,468,501,519` `tools/sim/interpreter_context_c160_test.py:87` `tools/sim/inventory_credit_c270_test.py:44` `tools/sim/keeper_account_c164_test.py:168,186,209` `tools/sim/market_customer_c131_test.py:56` `tools/sim/object_work_c155_test.py:180` `tools/sim/physical_placement_c201_test.py:41,140` `tools/sim/private_record_c158_test.py:170,204,221` `tools/sim/purchase_handoff_c197_test.py:69` |
| ↳ | `tools/sim/purchase_pane_c182_test.py:206` `tools/sim/quest_body_c202_test.py:76` `tools/sim/reopened_item_ids_c313_test.py:282` `tools/sim/rule_offers_c205_test.py:105,144` `tools/sim/shared_actor_c198_test.py:86` `tools/sim/shared_consequence_c198_test.py:95,115` `tools/sim/support_axis_c199_test.py:67` `tools/sim/support_publication_c199_test.py:36` `tools/sim/talk_owner_c182_test.py:23,30,35,39` `tools/support_inference_trial.py:96,103,157` `tools/transfer_shadow.py:45` `tools/turn_state.py:30` |
| `storage/campaign.py:773` `CampaignStore.refresh_player` | `tools/sim/reopened_item_ids_c313_test.py:200` `tools/turn_state.py:33` |
| `storage/campaign.py:784` `CampaignStore.save_player (explicit argument only)` | `tools/action_inference.py:124,139` `tools/declaration_trial.py:139,159` `tools/sim/action_contract_c208_test.py:167,236,278` `tools/sim/active_controls_c121_test.py:42` `tools/sim/actor_reactions_c180_test.py:30` `tools/sim/arc_owner_c202_test.py:21,32` `tools/sim/camp_observation_c110_test.py:24` `tools/sim/chalk_door_c119_test.py:66,96,111` `tools/sim/character_context_c178_test.py:38,77` `tools/sim/checkout_choice_c182_test.py:48` `tools/sim/checkout_recovery_c186_test.py:34` `tools/sim/checkout_tender_c182_test.py:34` |
| ↳ | `tools/sim/contested_purchase_c179_test.py:22` `tools/sim/contract_physical_c209_test.py:22` `tools/sim/counter_occurrence_c182_test.py:33` `tools/sim/custody_topic_c182_test.py:33` `tools/sim/declaration_binding_c200_test.py:105` `tools/sim/declaration_play_c200_test.py:60` `tools/sim/declaration_question_c200_test.py:88` `tools/sim/deed_handover_c204_test.py:28,55,59,89` `tools/sim/deed_handover_fixture_c204.py:19` `tools/sim/deed_history_c175_test.py:37` `tools/sim/deed_marks_c204_test.py:30` `tools/sim/deed_recovery_c175_test.py:29` |
| ↳ | `tools/sim/defer_play_c118_test.py:44` `tools/sim/disguise_controls_c122_test.py:39` `tools/sim/displayed_price_c195_test.py:105` `tools/sim/expected_guest_c122_test.py:68,91` `tools/sim/expected_guest_play_c122_test.py:30` `tools/sim/feature_observation_c157_test.py:40` `tools/sim/ferry_order_c200_test.py:26` `tools/sim/folio_seal_c200_test.py:50,80,146,147` `tools/sim/grounded_inspection_c161_test.py:206` `tools/sim/guest_threshold_c122_test.py:25,37` `tools/sim/guest_turn_c315_test.py:29,49,80,104` `tools/sim/holding_move_c269_test.py:309,489` |
| ↳ | `tools/sim/improv_material_c187_test.py:36` `tools/sim/improvised_effect_c181_test.py:99` `tools/sim/inference_frame_c186_test.py:24` `tools/sim/inference_objects_c186_test.py:30` `tools/sim/interpreter_context_c160_test.py:86` `tools/sim/invoice_reader_c186_test.py:26` `tools/sim/keeper_account_c164_test.py:109` `tools/sim/local_journey_authority_c183_test.py:56,59` `tools/sim/lodging_guest_c154_test.py:23` `tools/sim/lodging_opening_c154_test.py:43` `tools/sim/lodging_quest_panel_c154_test.py:46` `tools/sim/lodging_room_use_c154_test.py:54,63,96,127` |
| ↳ | `tools/sim/lodging_speaker_c154_test.py:38,63,83,91,103` `tools/sim/lot_actions_c273_test.py:36,253,322,366` `tools/sim/lot_handin_c273_test.py:41,97` `tools/sim/market_click_c131_test.py:141` `tools/sim/market_customer_c131_test.py:43` `tools/sim/market_deeds_c176_test.py:137` `tools/sim/market_selection_c182_test.py:34` `tools/sim/market_telling_c182_test.py:21` `tools/sim/market_turn_c132_test.py:125` `tools/sim/masked_cavalier_play_c122_test.py:155` `tools/sim/meal_choice_c273_test.py:161` `tools/sim/mercy_camp_c114_test.py:43` |
| ↳ | `tools/sim/mercy_controls_c114_test.py:23` `tools/sim/mercy_dungeon_c114_test.py:31` `tools/sim/mercy_first_hunt_c114_test.py:32,65` `tools/sim/mercy_play_c114_test.py:32,56` `tools/sim/mercy_survivors_c114_test.py:31,50,74,102` `tools/sim/object_work_c155_test.py:178` `tools/sim/observation_camp_c125_test.py:27` `tools/sim/owned_act_c187_test.py:23,35` `tools/sim/pack_observation_c190_test.py:60,145,159,198` `tools/sim/phone_panes_c141_test.py:72,119` `tools/sim/physical_placement_c201_test.py:26` `tools/sim/physical_presence_c177_test.py:49,90` |
| ↳ | `tools/sim/posted_checkout_c186_test.py:37` `tools/sim/private_record_c158_test.py:102` `tools/sim/public_accounts_c122_test.py:36,61,64,77` `tools/sim/purchase_dispatch_c182_test.py:33,99` `tools/sim/purchase_handoff_c197_test.py:93,94,167,203` `tools/sim/purchase_pane_c182_test.py:31,146,198` `tools/sim/purchase_quote_c182_test.py:41,194,234` `tools/sim/purchase_writes_c182_test.py:42,59,140,170,202` `tools/sim/quarry_bearing_c121_test.py:50,61,64,69,77,120` `tools/sim/quarry_evidence_c121_test.py:26,43` `tools/sim/quarry_handoff_c171_test.py:22` `tools/sim/quarry_language_c121_test.py:47,109,144` |
| ↳ | `tools/sim/quarry_replay_c121_test.py:27,30` `tools/sim/quarry_track_sources_c121_test.py:23` `tools/sim/quest_body_c202_test.py:74` `tools/sim/quest_site_c202_test.py:28` `tools/sim/question_lets_go_846_test.py:193` `tools/sim/question_ownership_c181_test.py:25` `tools/sim/rain_controls_c114_test.py:49` `tools/sim/registered_opening_c183_test.py:40` `tools/sim/reopened_item_ids_c313_test.py:57,99,109,125,152,170,185,198,201,248` `tools/sim/result_narration_c268_test.py:120` `tools/sim/road_aid_c201_test.py:27` `tools/sim/road_offer_c210_test.py:414` |
| ↳ | `tools/sim/road_relief_waiting_c210_test.py:235` `tools/sim/road_rescue_faults.py:69` `tools/sim/route_policy_c186_test.py:49` `tools/sim/seat_speech_c209_test.py:27,69,76` `tools/sim/seller_arithmetic_c182_test.py:23` `tools/sim/seller_publication_c182_test.py:35` `tools/sim/shared_actor_c198_test.py:84` `tools/sim/shared_consequence_c198_test.py:113` `tools/sim/spoken_destination_c183_test.py:59` `tools/sim/support_axis_c199_test.py:66` `tools/sim/support_publication_c199_test.py:35` `tools/sim/talk_owner_c182_test.py:20` |
| ↳ | `tools/sim/transfer_shadow_c166_test.py:37` `tools/sim/turn_items_c306_test.py:39` `tools/sim/turn_lots_c306_test.py:62` `tools/sim/turn_purse_c306_test.py:38,44,56,239` `tools/sim/work_consent_c147_test.py:122` `tools/sim/wrong_lot_c312_test.py:29` `tools/support_inference_trial.py:91,94` |
| `storage/playerstable.py:59` `RowPlayers.put` | `tools/sim/approach_859_test.py:438,453,471,475` `tools/sim/authored_person_857_test.py:82` `tools/sim/mentor_addressed_840_test.py:488,523` `tools/sim/off_map_open_736_test.py:62` `tools/sim/players_638_test.py:200,207,211` `tools/sim/signed_862_test.py:385,389` `tools/sim/turn_purse_c306_test.py:314,319,324,333` |
| `storage/playerstable.py:97` `TablePlayers.put` | `tools/sim/approach_859_test.py:438,453,471,475` `tools/sim/authored_person_857_test.py:82` `tools/sim/mentor_addressed_840_test.py:488,523` `tools/sim/off_map_open_736_test.py:62` `tools/sim/players_638_test.py:200,207,211` `tools/sim/signed_862_test.py:385,389` `tools/sim/turn_purse_c306_test.py:314,319,324,333` |

#### F10 in support code

| Definition | Direct callers |
| --- | --- |
| `storage/campaign.py:850` `CampaignStore.save_talk` | `tools/sim/talk_owner_c182_test.py:26` |
| `storage/campaign.py:854` `CampaignStore.clear_talk` | `tools/sim/talk_owner_c182_test.py:36` |
| `storage/campaign.py:905` `CampaignStore.save_question` | `tools/sim/action_contract_c208_test.py:274` `tools/sim/after_fight_waits_758_test.py:235` `tools/sim/approach_859_test.py:439,454` `tools/sim/compound_turn_c170_test.py:67` `tools/sim/deal_words_879_test.py:530` `tools/sim/inference_frame_c186_test.py:47,74` `tools/sim/market_outgoing_c132_test.py:45` `tools/sim/market_turn_c132_test.py:82` `tools/sim/private_help_c207_test.py:28` `tools/sim/question_deed_833_test.py:168` `tools/sim/question_lets_go_846_test.py:199` `tools/sim/question_ownership_c181_test.py:27,33,43,44,47` |
| ↳ | `tools/sim/questions_gone_860_test.py:122` `tools/sim/thinking_room_534_test.py:218` |
| `storage/campaign.py:918` `CampaignStore.clear_question` | `tools/interp_eval.py:225` `tools/sim/after_fight_waits_758_test.py:237` `tools/sim/assault_824_test.py:289,335` `tools/sim/bind_sale_876_test.py:91,296,371` `tools/sim/coin_asked_660_test.py:90,95` `tools/sim/compound_turn_c170_test.py:69` `tools/sim/deal_card_878_test.py:1166` `tools/sim/deal_words_879_test.py:597` `tools/sim/forge_test.py:47` `tools/sim/law_test.py:115` `tools/sim/left_lying_417_test.py:128` `tools/sim/lots_one_sale_877_test.py:103` |
| ↳ | `tools/sim/own_words_845_test.py:120,223,266,379,393,401,425,601,761,768,880` `tools/sim/question_deed_833_test.py:203,223,244` `tools/sim/question_lets_go_846_test.py:210` `tools/sim/question_ownership_c181_test.py:32,38,48` `tools/sim/questions_460_test.py:82,94` `tools/sim/reader_numbers_844_test.py:290,300` `tools/sim/rest_narration_test.py:40` `tools/sim/sale_settles_822_test.py:47,233` `tools/sim/way_out_move_880_test.py:67` `tools/sim/yield_attack_657_test.py:41` |
| `storage/campaign.py:1157` `CampaignStore.save_story` | `tools/sim/character_context_c178_test.py:106` `tools/sim/road_brief_c210_test.py:106` `tools/sim/storage_test.py:75` |

#### F11 in support code

| Definition | Direct callers |
| --- | --- |
| `scenes/combat_scene.py:304` `CombatScene.begin` | `tools/sim/after_fight_waits_758_test.py:79` `tools/sim/aftermath_dead_750_test.py:96` `tools/sim/ally_by_look_853_test.py:79` `tools/sim/battlefield_test.py:46` `tools/sim/boss_transcript.py:80` `tools/sim/bound_recast_749_test.py:244` `tools/sim/combat_allocate_test.py:39` `tools/sim/companions_412_test.py:50` `tools/sim/deferral_469_test.py:166` `tools/sim/fall_once_768_test.py:692` `tools/sim/fight_facts_415_test.py:48` `tools/sim/fight_fixtures.py:184` |
| ↳ | `tools/sim/fighter_rebuild_752_test.py:83,296` `tools/sim/first_notes_851_test.py:218` `tools/sim/first_result_821_test.py:203` `tools/sim/first_time_notes_854_test.py:339` `tools/sim/gargoyle_467_test.py:62` `tools/sim/goes_along_852_test.py:173` `tools/sim/guest_turn_c315_test.py:42` `tools/sim/gui_combat_test.py:37` `tools/sim/handoff_view_c139_test.py:193` `tools/sim/left_lying_417_test.py:74` `tools/sim/pane_first_790_test.py:73` `tools/sim/passage_stands_464_test.py:110,159` |
| ↳ | `tools/sim/phone_reading_c141_test.py:78` `tools/sim/playthrough_1030_test.py:103` `tools/sim/playthrough_1030b_test.py:44` `tools/sim/prefs_636_test.py:198` `tools/sim/prepared_ground_c105_test.py:143` `tools/sim/rollback_declared_720_test.py:115` `tools/sim/round_facts.py:228` `tools/sim/round_facts_saved_809_test.py:43` `tools/sim/rounds_fought_813_test.py:48` `tools/sim/scene_rollback_465_test.py:68` `tools/sim/skip_at_creation_855_test.py:258` `tools/sim/spells_test.py:177` |
| ↳ | `tools/sim/stop_left_736_test.py:112,195` `tools/sim/telling_memory_761_test.py:160,285` `tools/sim/trial_test.py:97` `tools/sim/turn_once_769_test.py:461` `tools/sim/turn_state_c306_test.py:51,62` `tools/sim/turned_side_774_test.py:673` `tools/sim/unsaid_825_test.py:270,355` |
| `scenes/combat_scene.py:421` `CombatScene.resume` | `tools/sim/ally_by_look_853_test.py:183,196` `tools/sim/battlefield_test.py:108,116` `tools/sim/fight_service_503_test.py:174` `tools/sim/fighter_rebuild_752_test.py:261` `tools/sim/floor_shown_842_test.py:308` `tools/sim/marks_499_test.py:80` |
| `scenes/world.py:2547` `WorldScene.save_fight` | `tools/sim/ally_by_look_853_test.py:182` |
| `storage/campaign.py:936` `CampaignStore.save_deferred` | `tools/sim/deferral_469_test.py:126,156,162` |
| `storage/campaign.py:1118` `CampaignStore.save_combat` | `tools/event_trial.py:176` `tools/interp_eval.py:426` `tools/sim/after_fight_waits_758_test.py:85` `tools/sim/bound_recast_749_test.py:254,264,271` `tools/sim/combat_allocate_test.py:43` `tools/sim/combat_position_c149_test.py:79,90,108,196` `tools/sim/companions_412_test.py:76` `tools/sim/composed_508_test.py:123` `tools/sim/danger_500_test.py:61` `tools/sim/danger_hidden_647_test.py:46,92` `tools/sim/defer_play_c118_test.py:60` `tools/sim/deferral_469_test.py:172` |
| ↳ | `tools/sim/empty_round_838_test.py:92` `tools/sim/fight_fixtures.py:199,260` `tools/sim/fight_purpose_765_test.py:172,352,368` `tools/sim/fighter_rebuild_752_test.py:79,99,260,292,309` `tools/sim/first_notes_851_test.py:219,227` `tools/sim/first_result_821_test.py:205,228` `tools/sim/first_time_notes_854_test.py:320,340,343,364` `tools/sim/hunt_rules_847_test.py:160,363,407,526` `tools/sim/intercept_test.py:83` `tools/sim/marks_499_test.py:63,91,121` `tools/sim/mercy_play_c114_test.py:65` `tools/sim/move_rule_814_test.py:333` |
| ↳ | `tools/sim/naming_502_test.py:74` `tools/sim/pane_first_790_test.py:77` `tools/sim/playthrough_1030b_test.py:84` `tools/sim/quarry_language_c121_test.py:49,77` `tools/sim/rain_controls_c114_test.py:60` `tools/sim/remark_850_test.py:519` `tools/sim/round_facts.py:243,289` `tools/sim/round_facts_saved_809_test.py:90,141,163` `tools/sim/round_facts_scene_810_test.py:96` `tools/sim/scene_rollback_465_test.py:72,75` `tools/sim/signed_862_test.py:253` `tools/sim/spells_test.py:181` |
| ↳ | `tools/sim/standing_by_863_test.py:111,135,230,314` `tools/sim/status_507_test.py:251,259` `tools/sim/storage_test.py:73` `tools/sim/summon_serial_756_test.py:250` `tools/sim/tellings_498_test.py:136,160` `tools/sim/trial_duellists_771_test.py:311,479,487,493` `tools/sim/trial_earned_739_test.py:29` `tools/sim/turn_items_c306_test.py:83` `tools/sim/unsaid_825_test.py:358` |

#### F12 in support code

| Definition | Direct callers |
| --- | --- |
| `storage/campaign.py:1371` `CampaignStore.forget_memory` | `tools/sim/memory_rows_test.py:39` |

#### F13 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/notes.py:243` `mark` | `simlib.py:1159` |
| `engine/quarry_evidence.py:7` `keep_owner` | `tools/sim/mercy_dungeon_c114_test.py:78` |
| `storage/campaign.py:967` `CampaignStore.commit_operation` | `tools/sim/inspection_focus_c161_test.py:31` `tools/sim/naming_502_test.py:153` `tools/sim/operation_record_462_test.py:33,52,63,71,90,127` `tools/sim/retention_471_test.py:45` `tools/sim/turn_purse_c306_test.py:25,284,347,367` |
| `storage/campaign.py:1016` `CampaignStore.mark_shown` | `tools/sim/inspection_focus_c161_test.py:35,56` `tools/sim/operation_record_462_test.py:100,102,104,136` `tools/sim/retention_471_test.py:47` |
| `storage/campaign.py:1378` `CampaignStore.journal` | `tools/sim/acting_character_630_test.py:93,94` `tools/sim/ambient_test.py:47` `tools/sim/cataclysm_v2_test.py:60` `tools/sim/exemplar_pools_583_test.py:101` `tools/sim/leaving_said_664_test.py:47` `tools/sim/long_campaign_test.py:55,74` `tools/sim/memory_rows_test.py:56,57,58,63` `tools/sim/night_continuity_473_test.py:167` `tools/sim/posting_title_867_test.py:107` `tools/sim/reactions_test.py:153` `tools/sim/towns_test.py:85,88,103` `tools/sim/turn_items_c306_test.py:84` |
| `storage/input_outcomes.py:86` `InputOutcomes.reserve` | `tools/action_inference.py:258` `tools/declaration_trial.py:218` `tools/road_rescue_live.py:664` `tools/sim/action_contract_c208_test.py:96,322,560` `tools/sim/action_program_c209_test.py:30,122` `tools/sim/checkout_choice_c182_test.py:55,75` `tools/sim/checkout_recovery_c186_test.py:45,66,69` `tools/sim/checkout_tender_c182_test.py:50,64` `tools/sim/consequential_authority_c183_test.py:62,73` `tools/sim/contested_purchase_c179_test.py:79,103,113,121` `tools/sim/contract_physical_c209_test.py:208` `tools/sim/contract_ruling_c209_test.py:113,158` |
| ↳ | `tools/sim/counter_occurrence_c182_test.py:77,80` `tools/sim/custody_topic_c182_test.py:39,48` `tools/sim/declaration_binding_c200_test.py:21` `tools/sim/declaration_play_c200_test.py:20,56` `tools/sim/declaration_question_c200_test.py:23,73` `tools/sim/declaration_recovery_c200_test.py:18` `tools/sim/deed_marks_c204_test.py:68` `tools/sim/displayed_price_c195_test.py:49,133,142,160` `tools/sim/fallback_wait_c196_test.py:25,31` `tools/sim/handoff_view_c139_test.py:234,235,237` `tools/sim/improv_material_c187_test.py:54,78,88` `tools/sim/improv_outcome_c201_test.py:44` |
| ↳ | `tools/sim/improvised_effect_c181_test.py:115` `tools/sim/input_outcome_c138_test.py:48,49,51,52` `tools/sim/invoice_concession_c186_test.py:53,67` `tools/sim/invoice_reader_c186_test.py:41,60` `tools/sim/listed_price_c194_test.py:34,53` `tools/sim/local_journey_authority_c183_test.py:75,89` `tools/sim/market_selection_c182_test.py:53,56` `tools/sim/owned_act_c187_test.py:61,87,98` `tools/sim/pack_observation_c190_test.py:42,91,167` `tools/sim/payment_purpose_c182_test.py:58,69` `tools/sim/payment_routing_c182_test.py:99,103` `tools/sim/perception_subject_c189_test.py:33,44` |
| ↳ | `tools/sim/phone_browser_c140_test.py:68` `tools/sim/physical_placement_c201_test.py:16,172` `tools/sim/placement_pilot_c201_test.py:28` `tools/sim/posted_checkout_c186_test.py:63,74,88,91` `tools/sim/purchase_authority_c182_test.py:75,95` `tools/sim/purchase_dispatch_c182_test.py:52,110,120` `tools/sim/purchase_handoff_c197_test.py:31,150,191,223,232` `tools/sim/purchase_pane_c182_test.py:67,100,114,168,180,214` `tools/sim/registered_opening_c183_test.py:66,95` `tools/sim/road_aid_c201_test.py:45,58,69` `tools/sim/road_rescue_c210_test.py:248` `tools/sim/road_rescue_live_drafts_c210_test.py:201` |
| ↳ | `tools/sim/road_rescue_live_relief_c210_test.py:95,107` `tools/sim/route_policy_c186_test.py:62,119` `tools/sim/scoped_journeys_c183_test.py:41,105` `tools/sim/selective_offer_c206_test.py:70` `tools/sim/seller_arithmetic_c182_test.py:54,57` `tools/sim/seller_knowledge_c188_test.py:54` `tools/sim/seller_product_fact_c188_test.py:38,66` `tools/sim/seller_publication_c182_test.py:48,67,70` `tools/sim/shared_consequence_c198_test.py:72,184,189` `tools/sim/shared_road_c198_test.py:24` `tools/sim/spoken_commitments_c191_test.py:39,70` `tools/sim/spoken_destination_c183_test.py:30,90` |
| ↳ | `tools/sim/support_authority_c199_test.py:50` `tools/sim/support_axis_c199_test.py:45` `tools/sim/support_declaration_c198_test.py:37` `tools/sim/unfamiliar_support_c199_test.py:33` `tools/support_inference_trial.py:144` |
| `storage/input_outcomes.py:102` `InputOutcomes.start` | `tools/sim/input_outcome_c138_test.py:64,268` `tools/sim/phone_browser_c140_test.py:165` `tools/sim/phone_lan_c140_test.py:187,212` `tools/sim/private_help_gui_c207_test.py:174` |
| `storage/input_outcomes.py:130` `InputOutcomes.finish` | `tools/sim/handoff_view_c139_test.py:236` `tools/sim/phone_browser_c140_test.py:173` `tools/sim/phone_lan_c140_test.py:188,213` `tools/sim/private_help_gui_c207_test.py:175` `tools/sim/window_reset_458_test.py:52` |

#### F14 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/deeds.py:25` `add` | `tools/sim/settled_deed_578_test.py:109,113` `tools/sim/world_script.py:297` |
| `engine/deeds.py:35` `log` | `tools/event_trial.py:257,265,275,282,286,290,293` `tools/sim/custody_return_c169_test.py:28` `tools/sim/end_reading_598_test.py:270` `tools/sim/events_test.py:106,242` `tools/sim/gate_597_test.py:67,133,155` `tools/sim/matters_test.py:125,135` `tools/sim/pulse_v2_test.py:86` `tools/sim/rulings_after_684_test.py:54` `tools/sim/settled_deed_578_test.py:105` `tools/sim/situation_ruling_547_test.py:516,550,551,563,566,573,577,666,672,682,687,692,703,710,763,804` `tools/sim/ways_545_test.py:84,228,312` `tools/sim/world_script.py:279` |
| ↳ | `tools/sim/worldtables_caps_637_test.py:56` |
| `storage/campaign.py:602` `CampaignStore.save_world_state` | `data/replay/scripts/stub_fight.py:88` `tools/approaches.py:1074` `tools/event_trial.py:100,138,403` `tools/eventrun.py:57` `tools/pulse_preview.py:129` `tools/ruling_eval.py:338,356` `tools/sim/act_595_test.py:41,142` `tools/sim/act_beyond_613_test.py:28` `tools/sim/act_bounded_609_test.py:26` `tools/sim/act_done_703_test.py:30` `tools/sim/act_grammar_606_test.py:47` `tools/sim/act_moves_situation_600_test.py:56,92,126,141,147,170,178,201,208,225,234` |
| ↳ | `tools/sim/act_needs_823_test.py:42,119` `tools/sim/act_ruling_594_test.py:130` `tools/sim/act_switch_603_test.py:28` `tools/sim/act_waits_596_test.py:39` `tools/sim/ambient_test.py:30,55,57,63,84` `tools/sim/approaches_826_test.py:1061` `tools/sim/assault_824_test.py:38,395` `tools/sim/barrier_541_test.py:33,41,107,127,133,220` `tools/sim/belief_row_832_test.py:101,253` `tools/sim/births_546_test.py:39,83,163,201,210,245,334,356` `tools/sim/body_feats_623_test.py:108` `tools/sim/born_when_met_599_test.py:45,84,100` |
| ↳ | `tools/sim/boss_transcript.py:31,46` `tools/sim/captive_work_604_test.py:57` `tools/sim/carried_706_test.py:32` `tools/sim/cataclysm_v2_test.py:33,55,58,62,64,75,82,89,93,109` `tools/sim/chains_test.py:37,55` `tools/sim/change_numbers_625_test.py:26` `tools/sim/circumstances_483b_test.py:84,95,110,121` `tools/sim/clue_source_831_test.py:73,101,112` `tools/sim/consequences_test.py:31,48` `tools/sim/court_test.py:31,81` `tools/sim/drift_test.py:46,52,57,63,77,89,105,122` `tools/sim/end_reading_598_test.py:56,80,143,160,179,203,220,225,235,240,248,258` |
| ↳ | `tools/sim/events_test.py:31,77,86,93,125,136,157,161,170,190,214,236,239,260,267` `tools/sim/feat_out_624_test.py:27` `tools/sim/field_functions_test.py:249,255` `tools/sim/fight_purpose_765_test.py:299,309` `tools/sim/follows_619_test.py:134,151` `tools/sim/gate_597_test.py:56,143,153` `tools/sim/held_stock_545_test.py:48,54,61` `tools/sim/improvised_effect_c181_test.py:26,103` `tools/sim/inner_life_test.py:65,71` `tools/sim/input_outcome_c138_test.py:392` `tools/sim/journey_clock_c152_test.py:168` `tools/sim/lacked_power_618_test.py:69` |
| ↳ | `tools/sim/masked_cavalier_play_c122_test.py:113` `tools/sim/matters_test.py:39,76,89,109,112,134,147,149,169,172,175,185,207` `tools/sim/mercy_survivors_c114_test.py:84` `tools/sim/narrow_reads_641_test.py:101,189,190,198,204,217,227` `tools/sim/nightbot_test.py:120,130` `tools/sim/nightrun_review_test.py:126` `tools/sim/open_no_arrival_764_test.py:239` `tools/sim/perks_world_test.py:130,156` `tools/sim/phone_panes_c141_test.py:178` `tools/sim/plan_limit_test.py:41` `tools/sim/prebuild/masked_cavalier_c122_test.py:81` `tools/sim/pulse_budget_test.py:40,63,78,87,116,124` |
| ↳ | `tools/sim/pulse_v2_test.py:34,84,96,98,115,133,136` `tools/sim/purse_claims_797_test.py:129` `tools/sim/reactions_test.py:44` `tools/sim/refused_thing_839_test.py:36` `tools/sim/registration_545_test.py:47,57,168` `tools/sim/road_people_710_test.py:52,105,126,137,144` `tools/sim/roads_closed_540_test.py:30,44,73,163` `tools/sim/rulings_after_684_test.py:49` `tools/sim/settled_deed_578_test.py:40` `tools/sim/situation_ruling_547_test.py:66,114,514,548,561,572,614,665,671,681,686,691,702,709,724,762,783,792,803` `tools/sim/stakes_test.py:35` `tools/sim/standing_test.py:148` |
| ↳ | `tools/sim/start_deed_591_test.py:24` `tools/sim/stop_ways_734_test.py:159,311` `tools/sim/storage_test.py:24,69` `tools/sim/streets_test.py:31,43` `tools/sim/tables_live_640_test.py:96,111` `tools/sim/targets_593_test.py:48` `tools/sim/tellings_498_test.py:196` `tools/sim/threads_test.py:35,86,118,132,185` `tools/sim/towns_test.py:51,57,74,78,81,83` `tools/sim/unsaid_825_test.py:209` `tools/sim/untold_moment_711_test.py:34,48` `tools/sim/way_out_test.py:52` |
| ↳ | `tools/sim/ways_545_test.py:56,63,140,153,195,209,303,357,366` `tools/sim/world_operation_466_test.py:83,109,154,190,209,219` `tools/sim/world_script.py:107,131,221,233,246,252,262,273,287,300` `tools/sim/worldstate_589_test.py:94,109,117,119,129,131,132,134,141,147,149,160` `tools/sim/worldtables_637_test.py:86,98,176,186,214,221,283,296,307,311,316,332,335,336,348,350,355,356` `tools/world_divergence.py:35` |
| `storage/campaign.py:608` `CampaignStore.save_dungeons` | `tools/sim/field_functions_test.py:116` `tools/sim/field_test.py:66` `tools/sim/open_twice_733_test.py:196,209` `tools/sim/statehash_438_test.py:27` |
| `storage/campaign.py:616` `CampaignStore.save_arcs` | `tools/scratch/camp_probe.py:17,31` `tools/sim/arc_body_test.py:47` `tools/sim/arc_contact_679_test.py:36,59,88` `tools/sim/arc_names_737_test.py:56` `tools/sim/arc_owner_c202_test.py:33` `tools/sim/arc_site_test.py:36,55` `tools/sim/camp_observation_c110_test.py:32` `tools/sim/fight_purpose_765_test.py:196,203` `tools/sim/mercy_camp_c114_test.py:40` `tools/sim/mercy_play_c114_test.py:29` `tools/sim/observation_camp_c125_test.py:35,124` `tools/sim/party_test.py:30` |
| ↳ | `tools/sim/quest_body_c202_test.py:34` `tools/sim/quest_site_c202_test.py:29` |
| `storage/campaign.py:630` `CampaignStore.save_act_pending` | `tools/sim/act_waits_596_test.py:168` `tools/sim/commit_meta_762_test.py:127` `tools/sim/input_count_753_test.py:90,206` |
| `storage/campaign.py:644` `CampaignStore.save_notes_shown` | `tools/sim/first_time_notes_854_test.py:107` |
| `storage/campaign.py:652` `CampaignStore.save_discoveries` | `tools/sim/campaign_world_451_test.py:36` `tools/sim/fresh_world_434_test.py:40` `tools/sim/map_caches_452_test.py:51` `tools/sim/safety_test.py:89` `tools/sim/scenes_test.py:33` |

#### S1 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/equipment.py:78` `unequip` | `tools/sim/cavalier_dialogue_c122_test.py:66,75,113` `tools/sim/public_identity_c122_test.py:65` |
| `engine/ferry_order.py:419` `execute` | `tools/sim/ferry_order_c200_test.py:45` |
| `engine/folio_seal.py:232` `execute` | `tools/sim/folio_seal_c200_test.py:20` |
| `engine/holding.py:541` `move` | `tools/sim/holding_move_c269_test.py:37,187,190,195,200,201,202,203,204,208,209,214,216,218,220,232,244,253,268,275,317,323,329,336,418,432,454,470,504,510` `tools/sim/reopened_item_ids_c313_test.py:286` |
| `engine/mercy.py:55` `heal` | `tools/sim/mercy_camp_c114_test.py:86` |
| `engine/mercy.py:94` `take_into_custody` | `tools/sim/mercy_camp_c114_test.py:83` `tools/sim/mercy_survivors_c114_test.py:118` |
| `engine/physical_placement.py:346` `execute` | `tools/sim/physical_placement_c201_test.py:43` |
| `engine/road_rescue.py:112` `remove` | `tools/sim/road_relief_write_c210_test.py:59,60` |
| `engine/standing.py:231` `correct` | `tools/sim/public_accounts_c122_test.py:110,111,112,117,120` `tools/sim/standing_test.py:127,131` |

#### S2 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/quarry.py:142` `mark` | `tools/sim/quarry_bearing_c121_test.py:29,53,96,98,117,123,125,127,136` `tools/sim/quarry_track_sources_c121_test.py:39` |
| `engine/quests.py:163` `_quest` | `tools/interp_eval.py:315` `tools/scratch/camp_probe.py:21` `tools/sim/action_contract_c208_test.py:164` `tools/sim/arc_body_test.py:27` `tools/sim/arc_contact_679_test.py:42` `tools/sim/arc_names_737_test.py:63,171` `tools/sim/arc_owner_c202_test.py:23` `tools/sim/arc_site_test.py:41` `tools/sim/camp_observation_c110_test.py:17` `tools/sim/clerk_test.py:55,80` `tools/sim/compound_custody_c170_test.py:85,110` `tools/sim/contract_goods_676_test.py:37` |
| ↳ | `tools/sim/deed_handover_c204_test.py:87` `tools/sim/deed_handover_fixture_c204.py:17` `tools/sim/fight_purpose_765_test.py:187` `tools/sim/first_time_notes_854_test.py:205,276` `tools/sim/handin_away_694_test.py:47,82` `tools/sim/handin_payer_691_test.py:41` `tools/sim/key_identity_c267_test.py:189` `tools/sim/know_again_test.py:128` `tools/sim/line_stood_644_test.py:139` `tools/sim/lot_actions_c273_test.py:174,250,291` `tools/sim/lot_handin_c273_test.py:33,92` `tools/sim/mercy_camp_c114_test.py:24` |
| ↳ | `tools/sim/mercy_dungeon_c114_test.py:29,30` `tools/sim/mercy_play_c114_test.py:24` `tools/sim/no_time_limits_491_test.py:46` `tools/sim/observation_camp_c125_test.py:20` `tools/sim/party_test.py:19` `tools/sim/playthrough3_test.py:151` `tools/sim/playthrough3b_test.py:171` `tools/sim/quest_body_c202_test.py:24` `tools/sim/quest_payer_678_test.py:23,25,27` `tools/sim/quest_site_c202_test.py:16` `tools/sim/tally_669_test.py:32,58,59` `tools/sim/ways_545_test.py:456,458` |
| ↳ | `tools/sim/world_operation_466_test.py:129` |
| `engine/shared_support.py:149` `bind_carrier` | `tools/sim/shared_actor_c198_test.py:55` `tools/sim/shared_consequence_c198_test.py:116` `tools/sim/shared_road_c198_test.py:38,94` `tools/support_inference_trial.py:97` |
| `scenes/guild_actions.py:586` `GuildActions.tally_foes` | `tools/sim/tally_669_test.py:38` |
| `scenes/guild_actions.py:613` `GuildActions.record_delivery` | `tools/sim/ways_545_test.py:332,462,465` |
| `scenes/guild_actions.py:726` `GuildActions.turn_in` | `tools/sim/cavalier_dialogue_c122_test.py:117,119` `tools/sim/deed_handover_c204_test.py:41` `tools/sim/lot_handin_c273_test.py:51,57,63,69,74,79,84,88` `tools/sim/stakes_test.py:75,116` `tools/sim/ways_545_test.py:268,358,387` |
| `scenes/shop_actions.py:523` `ShopActions.bind_sale` | `tools/sim/deal_card_878_test.py:1180,1181` |
| `storage/campaign.py:1047` `CampaignStore.remember_publication` | `tools/sim/inspection_focus_c161_test.py:34,52,54,60` `tools/sim/spoken_destination_c183_test.py:75,78` |

#### S3 in support code

| Definition | Direct callers |
| --- | --- |
| `engine/circumstance.py:19` `set_mood` | `tools/sim/circumstances_483_test.py:25` `tools/sim/ways_545_test.py:149` |
| `engine/circumstance.py:31` `set_concern` | `tools/sim/circumstances_483_test.py:52,63,68,84` |
| `engine/convo.py:51` `record` | `tools/sim/gravity_test.py:233,234` `tools/sim/people_422_test.py:87,88` |
| `engine/crafting.py:124` `lay_out_stock` | `tools/sim/contested_purchase_c179_test.py:176` `tools/sim/gear_test.py:32,36` |
| `engine/law.py:142` `set_heat` | `tools/sim/ambient_test.py:50` `tools/sim/assault_824_test.py:143` `tools/sim/law_test.py:83,212,278,282` `tools/sim/perks_world_test.py:105` `tools/sim/standing_test.py:194` |
| `engine/law.py:154` `add_heat` | `tools/sim/disguise_controls_c122_test.py:101` `tools/sim/law_test.py:85` `tools/sim/public_accounts_c122_test.py:27,81` |
| `engine/law.py:238` `close_case` | `tools/sim/public_accounts_c122_test.py:76` |
| `engine/leveling.py:84` `gain_xp` | `simbot.py:163` `tools/event_trial.py:85` |
| `engine/loadout.py:115` `change` | `tools/sim/loadout_test.py:38,40,42,46,48,67` |
| `engine/mentor.py:37` `set_stage` | `tools/interp_eval.py:231` `tools/live_check.py:604` `tools/sim/addressing_forms_841_test.py:336` `tools/sim/approach_859_test.py:372,698` `tools/sim/assault_824_test.py:473,477` `tools/sim/banter_test.py:107` `tools/sim/floor_shown_842_test.py:238` `tools/sim/gravity_test.py:221` `tools/sim/hunt_rules_847_test.py:130,356,425` `tools/sim/intercept_test.py:87,100,108,112` `tools/sim/lets_go_865_test.py:75,127,128` `tools/sim/mentor_addressed_840_test.py:128,144,399,416,417,427,430,433,434,448,484` |
| ↳ | `tools/sim/mentor_test.py:88,417,421,465,490,496,513,515,517` `tools/sim/mentor_voice_test.py:87` `tools/sim/prompt_test.py:128` `tools/sim/quirk_test.py:226` `tools/sim/signed_862_test.py:478,491` `tools/sim/skip_at_creation_855_test.py:289` `tools/sim/slots_836_test.py:230` `tools/sim/standing_by_863_test.py:348,444` `tools/sim/unsaid_825_test.py:293,341,349` |
| `engine/mentor.py:538` `record_owed` | `tools/sim/authored_person_857_test.py:298` `tools/sim/standing_by_863_test.py:352` |
| `engine/party.py:163` `promote` | `tools/sim/party_perm_test.py:34` |
| `engine/party.py:422` `set_mood` | `tools/live_check.py:456` `tools/sim/banter_test.py:272` `tools/sim/severity_test.py:94` |
| `engine/pools.py:149` `fill_missing` | `tools/sim/fight_purpose_765_test.py:112,211,236,288` `tools/sim/fight_row_commit_760_test.py:98` `tools/sim/fight_service_503_test.py:189` `tools/sim/fighter_rebuild_752_test.py:65` `tools/sim/wager_death_805_test.py:108` |
| `engine/property.py:30` `register` | `tools/sim/property_test.py:84` |
| `engine/regard.py:37` `own` | `simlib.py:1190` `tools/sim/ally_by_look_853_test.py:168,180` `tools/sim/authored_knows_861_test.py:249,268,341,342` `tools/sim/authored_person_857_test.py:216,262` `tools/sim/cavalier_dialogue_c122_test.py:98` `tools/sim/claims_482_test.py:58` `tools/sim/compound_hearing_c170_test.py:60` `tools/sim/first_time_notes_854_test.py:588` `tools/sim/hunt_rules_847_test.py:448,492,516` `tools/sim/last_seen_799_test.py:44,50` `tools/sim/mentor_addressed_840_test.py:404,457` `tools/sim/mentor_test.py:65` |
| ↳ | `tools/sim/note_when_due_808_test.py:156` `tools/sim/page_words_848_test.py:262` `tools/sim/public_accounts_c122_test.py:133` `tools/sim/recall_827_test.py:136,138` `tools/sim/regard_480_test.py:80` `tools/sim/remark_850_test.py:350,367,468` `tools/sim/reply_decision_724_test.py:334` `tools/sim/reply_speak_726_test.py:233,316,325` `tools/sim/signed_862_test.py:439` `tools/sim/standing_by_863_test.py:141,258,285` `tools/sim/witness_address_c158_test.py:89` `tools/sim/witness_page_play_c158_test.py:74` |
| `engine/regard.py:51` `meet` | `tools/action_inference.py:131` `tools/sim/actor_reactions_c180_test.py:24` `tools/sim/approach_859_test.py:590,603` `tools/sim/arrival_listener_c103_test.py:25,68` `tools/sim/authored_knows_861_test.py:340` `tools/sim/authored_person_857_test.py:189,215,254` `tools/sim/cavalier_dialogue_c122_test.py:37` `tools/sim/checkout_choice_c182_test.py:42` `tools/sim/checkout_recovery_c186_test.py:27` `tools/sim/checkout_tender_c182_test.py:30` `tools/sim/consequential_authority_c183_test.py:55` `tools/sim/contested_purchase_c179_test.py:26` |
| ↳ | `tools/sim/counter_occurrence_c182_test.py:35` `tools/sim/custody_topic_c182_test.py:27` `tools/sim/deed_history_c175_test.py:18,70` `tools/sim/displayed_price_c195_test.py:38` `tools/sim/gift_handover_c169_test.py:37` `tools/sim/inference_frame_c186_test.py:27` `tools/sim/inference_isolation_c186_test.py:98` `tools/sim/invoice_concession_c186_test.py:25` `tools/sim/invoice_reader_c186_test.py:21` `tools/sim/last_seen_799_test.py:43,49` `tools/sim/listed_price_c194_test.py:21` `tools/sim/local_journey_authority_c183_test.py:62` |
| ↳ | `tools/sim/lodging_speaker_c154_test.py:28` `tools/sim/market_deeds_c176_test.py:32,138` `tools/sim/market_language_c129_test.py:32` `tools/sim/market_outgoing_c132_test.py:25` `tools/sim/market_selection_c182_test.py:29` `tools/sim/market_telling_c182_test.py:17` `tools/sim/market_turn_c132_test.py:33,93` `tools/sim/one_purse_802_test.py:140` `tools/sim/payment_purpose_c182_test.py:30` `tools/sim/payment_routing_c182_test.py:43` `tools/sim/person_need_c100_test.py:25` `tools/sim/phone_pane_clarity_c296_test.py:28` |
| ↳ | `tools/sim/posted_checkout_c186_test.py:27` `tools/sim/public_identification_c122_test.py:52` `tools/sim/purchase_authority_c182_test.py:54` `tools/sim/purchase_dispatch_c182_test.py:35` `tools/sim/purchase_handoff_c197_test.py:55` `tools/sim/purchase_pane_c182_test.py:29,201` `tools/sim/purchase_quote_c182_test.py:38` `tools/sim/purchase_writes_c182_test.py:24` `tools/sim/purse_claims_797_test.py:168` `tools/sim/recall_827_test.py:137` `tools/sim/regard_480_test.py:74` `tools/sim/seller_arithmetic_c182_test.py:25` |
| ↳ | `tools/sim/seller_knowledge_c188_test.py:41` `tools/sim/seller_product_fact_c188_test.py:22` `tools/sim/seller_publication_c182_test.py:28` `tools/sim/seller_purpose_c182_test.py:27` `tools/sim/signed_862_test.py:438` `tools/sim/stay_outcome_c148_test.py:26,111` `tools/sim/transfer_shadow_c166_test.py:41` `tools/sim/ways_545_test.py:173` `tools/sim/work_barter_c130_test.py:40,103` `tools/sim/work_consent_c147_test.py:40,128` |
| `engine/regard.py:61` `step` | `tools/sim/regard_480_test.py:75` `tools/sim/ways_545_test.py:166,169,184` |
| `engine/regard.py:73` `set_trust` | `tools/interp_eval.py:244` `tools/sim/compound_custody_c170_test.py:28` `tools/sim/compound_domains_c170_test.py:75` `tools/sim/custody_return_c169_test.py:26` `tools/sim/regard_480_test.py:73` `tools/sim/ways_545_test.py:162,174,182` |
| `engine/slots.py:69` `fill` | `tools/sim/slots_836_test.py:88,89,90,124,148,150,155,161,166,171,173,176,201,356,357` |
| `engine/spells.py:254` `learn` | `tools/sim/spells_test.py:86,93` |
| `engine/spells.py:380` `learn_named` | `tools/sim/spells_test.py:208` |
| `engine/standing.py:38` `add` | `tools/sim/panels_test.py:166` `tools/sim/public_accounts_c122_test.py:24` `tools/sim/standing_test.py:30,33,36,190,193,205,210` |
| `engine/standing.py:112` `report` | `tools/sim/news_dash_617_test.py:64` `tools/sim/public_accounts_c122_test.py:66,96,121,126,139` `tools/sim/standing_test.py:215` `tools/sim/world_script.py:227` |
| `engine/standing.py:172` `arrivals` | `tools/sim/public_accounts_c122_test.py:71,73,106,137,142,143` `tools/sim/standing_test.py:93,97,106,123` |
| `engine/town_memory.py:68` `file` | `tools/sim/town_memory_484_test.py:34,76,90` |

</details>
