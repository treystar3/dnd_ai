# Travel, unfinished actions and what reaches the page

**Review of main acda4371 · 18 December 2026**

[Project review](REVIEW.md) · [Choices and consequences](CHOICES.md) · [Infrastructure and verification](ENGINEERING.md)

Unless marked historical, these findings were exercised in isolated current-build campaigns with the model stub. An invented draft fed into a test is evidence about how the game handles it. No claim about its frequency in live play follows.

## High

### B1 · The character is at a fork for time but in town for actions

From Redstone the outward walk consumed 180 minutes. The question survived reopening, but location remained Redstone and the road field was empty. The Places control took the character into the Red Mile Inn in five minutes. “I turn back” still answered the old question. The engine announced the return walk, charged another 180 and left the player inside the inn. The initial fork handoff was grounded. The false return came from the engine. [Trace](checks/history/travel_fork_pending_position.txt)

[scenes/exit_actions.py:144–203](../../../scenes/exit_actions.py#L144) charges the approach and saves an origin and choices without establishing the same position for Places. [scenes/world.py:1548–1601](../../../scenes/world.py#L1548) lets the pane act. [scenes/exit_actions.py:204–225](../../../scenes/exit_actions.py#L204) applies the old answer without validating that position. **Repair and test.** Save one current leg and position with the actor and the fork. Route places, map and typed actions from it. Validate a pending answer against the same trip, and settle or invalidate that question if travel supersedes it. Exercise immediate return, visiting an available place deliberately, reload before answering and a different character’s move.

### B2 · A stop after the fork forgets distance already paid

Taking the Sun Road took 522 minutes to the find. The fork approach was 180 and the next stretch 342. The event brief reported 5 hours 42 minutes into the walk. After reload, Places offered 342 minutes to Redstone. Turning back actually took 342. The stop’s two links summed to 3,420 on a 3,600-minute road. [Trace](checks/history/travel_fork_stop_distance.txt)

[scenes/exit_actions.py:225](../../../scenes/exit_actions.py#L225) forwards the paid distance. [scenes/world.py:5648](../../../scenes/world.py#L5662) subtracts it for this charge. [scenes/road_actions.py:96–122](../../../scenes/road_actions.py#L96) uses that smaller distance for position and [engine/roads.py:133–157](../../../engine/roads.py#L133) and [engine/roads.py:190–211](../../../engine/roads.py#L190) derive the links. **Repair and test.** Keep distance from origin independent of unpaid time. Price each interval once. Save the cumulative offset in the original road, use it in the event handoff and allow both directions from there. Verify the sum of the two base distances across multiple stops, with no fork, after a fork and after reload. Keep weather and effort modifiers separate.

### B3 · A named road can turn into a cheaper itinerary

Selecting the Ember Road from Cinderhold should take the direct 2,900-minute edge. The game went through Cinders Rest in 2,600. The writer was accurately given the Pyre and Rest roads, the stub printed a placeholder, and reopening verified Sunspire and the shorter elapsed time. The Valley and Salt controls used their selected edges. [Trace](checks/history/travel_named_road_replaced.txt)

The explicit road survived selection. [scenes/exit_actions.py:182–198](../../../scenes/exit_actions.py#L182) forwards only its destination. [scenes/world.py:5571–5580](../../../scenes/world.py#L5585) and [world/loader.py:313](../../../world/loader.py#L313) then choose a shortest path. Compare [data/world/roads.yaml:24](../../../data/world/roads.yaml#L24) and [data/world/roads.yaml:95–97](../../../data/world/roads.yaml#L95). **Repair and test.** Carry the selected edge and direction into routing. Destination-only requests can retain pathfinding. Validate closures and ask before a changed route when appropriate. Test both directions and both typed and pane selection, checking the edge list and event opportunities as well as arrival.

### B4 · Items outlive the road stop where the game says they were left

I prepared a normal road stop, dropped a rope and went to Parth. The game gave a three-day disappearance notice and a matching handoff. Six minutes later, after reload, the rope was still on the original saved ground, the road was gone from the map and the actor had no current stop. Submitting that address to the travel handler twice gave “You don't know a way there.” That address was a diagnostic control. I found no ordinary return link. [Trace](checks/systems.txt)

[scenes/inventory_actions.py:839–846](../../../scenes/inventory_actions.py#L839) persists the drop. [scenes/road_actions.py:54–69](../../../scenes/road_actions.py#L54) retires the stop without transferring its remaining contents. [scenes/road_actions.py:36–41](../../../scenes/road_actions.py#L36) restores a current stop only. [engine/inventory.py:740–749](../../../engine/inventory.py#L740) filters old ground on access. The stored place outlives the route.

**Repair and test.** Decide what a voluntary drop on transient ground promises. I favor retaining a reachable point on the parent road while something there matters, then retiring empty detail when no player, object, clue or obligation depends on it. The narrower alternative is a truthful warning and refusal before an unrecoverable drop. Silent removal is incompatible with the current time promise. Test a return from either side, a passing second player, pickup, expiry and cleanup. Compare the existing witnessed-sites proposal (local evidence, 2026-12-10_campaign_history_proposal) before designing another store.

### B5 · Asking about fishing can erase a separate walk

“I ask the smith about fishing. Next I enter the Tilted Plough.” The supplied plan had the talk and the correct move. [scenes/plan_repairs.py:366–378](../../../scenes/plan_repairs.py#L366) scans the entire text for fishing and deletes a move when its movement vocabulary misses the phrasing. The audit was skipped on the reduced plan. Only the smith received a prompt. There was a reply but no travel, refusal or explanation. The reopened location stayed outside. Changing the topic or using a different movement verb preserved both and took seven minutes. [Trace](checks/history/reader_fishing_topic_drops_move.txt)

**Repair and test.** A correction should require evidence from the affected action’s own words. Preserve independently supported travel. Make removals visible in the original-clause accounting even if a shortened plan passes later checks. Repeat with another pastime, a genuinely local fishing attempt and speech that quotes a destination. Adding “enter” to a word list would leave the underlying failure intact.

### B6 · A question disappears when followed by goodbye

A question about buying coal followed by a separate goodbye was read as two steps. [scenes/plan_repairs.py:194–204](../../../scenes/plan_repairs.py#L194) folds adjacent talk and departure for the same partner, retaining the departure’s own speech in preference to the question. A repeated read was repaired the same way. Only a parting reached [scenes/world.py:6454](../../../scenes/world.py#L6468). The NPC said good day. Reopening showed goodbye without the question. Separate inputs delivered and recorded both. The fault also reproduced with a miller. [Trace](checks/history/reader_goodbye_swallows_question.txt)

**Repair and test.** Merge only duplicate expressions of leave-taking. A substantive question or offer must get a speaker turn or an explicit reason it was not reached. Check a plain farewell, a question followed by goodbye, two speakers and a quoted goodbye within a question. B5 and B6 also expose a measurement problem. [scenes/world.py:2930–2935](../../../scenes/world.py#L2944) accepts the repaired list as the actions to account for. That denominator has already lost the missing step.

### B7 · Model scheduling can permanently change what generosity means

In a prepared active inn situation I reran the December 9 experiment. Six gifts were read correctly, left the bag, reached the innkeeper and were recorded as deeds. For grain the speaker was told it was freely given. The player saw “Gave grain to the innkeeper.” and a neutral response. When judgment could run, all six deeds arrived and the supplied ruling on grain opened the innkeeper to the player. When judgment had no budget during those inputs, only salt, candles, rope and wine reached the judge. Four looks, a reload and one further look left no backlog and no change in willingness. The test controls the ruling and budget. It proves loss of the chance to matter, without estimating how often this occurs. [Paired trace](checks/gifts.json) · Original exercise (local evidence, 2026-12-09_pulse_goal_review/pending_rulings.py)

[engine/events.py:577–590](../../../engine/events.py#L577) logs and evicts excess deeds beyond [data/rules/situations.yaml:316](../../../data/rules/situations.yaml#L316). Only survivors reach [engine/events.py:599–617](../../../engine/events.py#L599). [tools/sim/gate_597_test.py:121–139](../../../tools/sim/gate_597_test.py#L121) expressly accepts the loss and [passes](checks/gate_597_test.py.out). Compare [GOALS.md:200](../../../GOALS.md#L200) and [GOALS.md:207](../../../GOALS.md#L207). The decision allows deferral and compression while requiring unresolved meaning to survive.

**Repair and test.** Four can still be the amount of work immediately available. Persist an outstanding reference per situation and deed with the responsible actor, witnesses at the time and the facts needed for judgment. Keep it valid through history trimming, retire it with the ruling or an explicit superseding resolution, and only merge events when their meaning is preserved. Use the existing deed sequence for deduplication. The pending c281 implementation already restored the missing judgments in this experiment. Use it as the starting point. See the paired comparison below. Compare ample and withheld budgets with a different sequence involving two actors, then interrupt at ruling and retry. Require equivalent opportunities and no duplicate award. Increasing the cap postpones this same fault.

### B8 · Thirty minutes pass and the game reports that nothing happened

“I wait here for thirty minutes.” The supplied wait was correct. Time advanced from 600 to 630 and survived reload. The handoff said 30 minutes in Parth. A parenthetical-only answer was accepted, stripped for display and counted as written. No passage was saved. The desktop showed “Nothing comes of that here…” A whitespace-only look also disappeared. In a separate control the draft “The player sits beside the road.” was rejected and the replacement correctly printed. That draft never reached the player. [Trace](checks/history/gateway_blank_narration.txt)

[llm/contracts.py:1376](../../../llm/contracts.py#L1376) and [llm/gateway.py:383](../../../llm/gateway.py#L383) accept text that [engine/hygiene.py:197](../../../engine/hygiene.py#L197) and [ui/console.py:422](../../../ui/console.py#L422) can render empty. [scenes/world.py:4920](../../../scenes/world.py#L4934) sets the written flag, [scenes/world.py:393](../../../scenes/world.py#L393) skips an empty page, and [scenes/world.py:3024–3040](../../../scenes/world.py#L3038) and [scenes/world.py:1645–1655](../../../scenes/world.py#L1645) close the gap as silence.

**Repair and test.** Run the final display transformation before accepting the draft. If nothing readable survives, spend the existing retry allowance, then cover the committed action with its factual fallback. Count only actual visible output toward coverage and persist that same page. Test whitespace, removed asides, valid prose with one aside, typography only, exhausted retries and a wait interrupted just after charging. Elapsed time is an outcome even without an inventory or money entry.

### B9 · First Continue can tell the same deed twice

With a brass lamp, both pickup and setting it down produced the correct action, location and handoff. Cutting between the passage commit and delivery caused the next open to deliver both “In your hands: the brass lamp.” and “You lift the brass lamp and hold it by its handle.” The drop had the same problem. Cutting earlier, after the action alone, genuinely requires a substitute. A second recovery and a same-receipt retry did **not** duplicate the underlying deed. [Trace](checks/history/turn_recovery_duplicates_committed_passage.txt)

[scenes/world.py:2208](../../../scenes/world.py#L2219) knows the passage’s parent in memory. [engine/operation.py:105–120](../../../engine/operation.py#L105) and [storage/campaign.py:981](../../../storage/campaign.py#L981) retain a generic marker. [scenes/world.py:1211–1264](../../../scenes/world.py#L1211) can no longer tell that the committed passage already covers that marker.

**Repair and test.** Persist which action or actions each kept passage actually covers in the same transaction as the passage. Recover the uncovered remainder only, in order. Interrupt before action commit, between commits, after passage commit and after display acknowledgement. Include two different pickups in one line. Suppressing all substitutes when any prose exists loses real information. Compare the separate c272 work in [Engineering](ENGINEERING.md) before implementing.

### B10 · A spoken answer disappears from Continue if there is no framing prose

“I ask the farmer how their day has been.” The farmer answered “Quiet enough, most days.” The delivered speaker and words were correct. Reopening replayed the earlier scene. The herbalist reproduced it. Adding one framing sentence restored the whole reply on Continue. This is a missing recap, with no evidence here of a lost relationship. [Trace](checks/history/storage_unframed_dialogue_recap.txt)

[llm/contracts.py:1495](../../../llm/contracts.py#L1495) permits speech without framing. [scenes/world.py:6433–6439](../../../scenes/world.py#L6447) builds a complete display object, then keys normal story retention on the surrounding prose. [scenes/world.py:393](../../../scenes/world.py#L393) skips empty prose. [scenes/world.py:1349](../../../scenes/world.py#L1349) replays the previous object.

**Repair and test.** Record the delivered speaker and words independently of optional surroundings and separately from whatever excerpt should enter the next narrator request. Reopen after speech only, a framed answer, two speakers, and a lodging reply that already follows a distinct path.

## Medium

### B11 · Continue can resurrect the character a second time

Opening a campaign, quitting immediately or only inspecting inventory, then continuing generated a new waking scene. The recorded stub page changed and the opening writer was invoked again. No second player action asked for it. [scenes/world.py:1323](../../../scenes/world.py#L1323) tests turn zero, [scenes/world.py:1341–1347](../../../scenes/world.py#L1341) requests another return from death and [scenes/world.py:1349](../../../scenes/world.py#L1349) is bypassed. The kit has its own guard. I saw no second kit. [Trace](checks/history/storage_repeated_waking.txt)

**Repair and test.** Use whether this character already has a committed opening page. Resume an undelivered opening or replay the last delivered page. Generate only if no opening stood. Cover inventory, changing a setting, an interrupted first page and reopening twice with no advancing turn.

### B12 · Two-Fisted permits a second item that the fight pane disables

After one item, the pane said “one item a turn” for both a healing item and an alternative. It stayed disabled on reopen. A direct command consumed the second bandage or mana tonic and restored 12 health or 14 mana, respectively. The character without the perk was refused correctly. No prose correction could restore the missing control. [Trace](checks/history/combat_second_item_button.txt)

[scenes/combat_scene.py:497–504](../../../scenes/combat_scene.py#L497) tests the round flag. [ui/gui/web/app.js:674–677](../../../ui/gui/web/app.js#L674) follows it. [scenes/combat_scene.py:1451–1463](../../../scenes/combat_scene.py#L1451) uses the allowance from [engine/combat_perks.py:638](../../../engine/combat_perks.py#L638) instead.

**Repair and test.** Return the same remaining uses and eligibility reason from the rule used by command execution and by both displays. Recheck on submit, including after a stale pane or a round change. Exercise 0, 1 and 2 uses, both perk states, a second item of another type and a reload.

### B13 · An unintroduced mentor is named in authored prose and combat

The lesson advanced with the saved label “An armored woman”. The player nevertheless read “Maren stops you…” and later “Maren is already moving.” The fight also displayed “tied up with Maren” and “With you: Maren Holt.” The discrepancy remained on reopen. These are authored and structured outputs independent of a live model inventing the name. [Trace](checks/history/quests_mentor_identity.txt)

[scenes/mentor_actions.py:649–654](../../../scenes/mentor_actions.py#L649) and [data/world/mentor.yaml:288](../../../data/world/mentor.yaml#L288) bypass the viewer label. [scenes/combat_scene.py:447](../../../scenes/combat_scene.py#L447) and [scenes/combat_scene.py:480](../../../scenes/combat_scene.py#L480) and [engine/ground.py:92](../../../engine/ground.py#L92) use actual or shortened names.

**Repair and test.** Give authored text a slot for the same per-viewer label used for speakers and combat. If the tutorial requires an introduction, make it an explicit witnessed event before relying on the name. Exercise a refusal to introduce oneself, a proper introduction, two witnesses with different knowledge and a saved grapple.

### B14 · The aftermath asks about a decision that has already been settled

A bandit surrendered. With capacity the engine already had a captive under escort. The narrator was still told the defeated foe was “waiting on the player's choice”. This reproduced for another enemy. With no room the choice really was pending. The recorded stub narration was a placeholder and the structured custody result was correct. **This is a bad handoff. No misleading live sentence was demonstrated.** [Trace](checks/history/combat_aftermath_captive_facts.txt)

[scenes/combat_scene.py:1650](../../../scenes/combat_scene.py#L1650) builds the yielded group. [services/fight.py:1203](../../../services/fight.py#L1203) and [scenes/arc_actions.py:52](../../../scenes/arc_actions.py#L52) resolve who is escorted and who awaits a choice. [scenes/combat_scene.py:1776](../../../scenes/combat_scene.py#L1776) and [scenes/combat_scene.py:1845](../../../scenes/combat_scene.py#L1845) still use the earlier group for the aftermath.

**Repair and test.** Derive that brief from the final per-foe disposition. Test zero, partial and full space with two surrendering enemies, including a reload at settlement. Require every foe to occur once and only unresolved foes to invite a choice.

## Lower impact

### B15 · A refusal names a different material

For “I pick up the cold iron.” the reading retained cold iron but the game denied the presence of iron. Infernal iron, drake bone and obsidian steel likewise lost the distinguishing word. Ordinary iron was correct. [engine/inventory.py:142](../../../engine/inventory.py#L142) resolves the short name and [scenes/inventory_actions.py:877–880](../../../scenes/inventory_actions.py#L877) prints it directly. This particular test concerned empty ground and transferred nothing. [Trace](checks/history/data_named_material_refusal.txt)

**Repair and test.** Resolve exact full material names before less specific candidates. Treat ambiguous partial names as unresolved. Verify explanations and actual transfers with both kinds present, reversed catalogue order and an unrelated compound material. The same distinction has financial consequences in [the workshop](ENGINEERING.md).

### B16 · The clarification filter misses the phrases it explicitly targets

“I walk along the shoreline.” The supplied interpretation proposed the distant drowned shore. [scenes/world.py:5552](../../../scenes/world.py#L5566) correctly stopped the walk. A supplied “Do you mean the current task?” passed [scenes/audit_actions.py:303–327](../../../scenes/audit_actions.py#L303), reached the player and was saved as the pending question. “active contract” also passed validation. “current quest” was separately rejected by the single-word list. [Trace](checks/turns-final.txt)

[llm/contracts.py:526](../../../llm/contracts.py#L526) contains two literal backspace characters where the regular expression intends word boundaries. **Repair and test.** Use actual regex word boundaries and exercise each targeted phrase with punctuation, varied case and innocuous neighboring words. Check rejected draft, retry, persisted question and unchanged location. This local typo is independent of how well the model understands a shoreline.

## What the unfinished pulse work changes

On a temporary copy of the uncommitted pulse-repairs tree based on cbec232b, I ran both December 9 gift arms directly. Its spill handling at candidate engine/events.py:618–648 (local pulse-repairs worktree) preserved all six submissions and the change in willingness [with room](checks/pulse/room.txt) and [after deferral](checks/pulse/busy.txt). That is evidence for the specific repair. Integration, closure during a backlog, multiple participants and bounded cost over a long campaign remain open.

This copy still reproduced the [fork question](checks/pulse/travel_fork_pending_position.txt), [distance](checks/pulse/travel_fork_stop_distance.txt), [named road](checks/pulse/travel_named_road_replaced.txt), [dropped rope](checks/pulse/road-final.txt), [missing move](checks/pulse/reader_fishing_topic_drops_move.txt), [refused mark](checks/pulse/drop.txt), [mentor acceptance](checks/pulse/quests_mentor_accept.txt) and [unintroduced name](checks/pulse/quests_mentor_identity.txt). [Ordinary search](checks/pulse/quests_mentor_search_scope.txt) spared silverleaf but still replaced boar tracks with wolves. A return to a witnessed discovery does not establish that ordinary discarded gear has a route back.

Comparison script (local script, pulse_comparison.py) · [Snapshot file hashes](checks/pulse/manifest.json). The first road driver imported a newer test utility unavailable in that tree. I ran just the same roadside function without the unrelated import and verified the copied source hashes. Use road-final.txt. This is a candidate from an older base, so the differences cannot all be attributed to one feature. No claim that these changes have landed on main follows.

## Resolved or not established

The December 7 road echo case now passes for both controls. See [ui/gui/bridge.py:28–29](../../../ui/gui/bridge.py#L28) and [Trace](checks/history/ui_road_click_echo.txt). The old map harness itself stopped before reaching the current map. With the current scripts and styles loaded and only the two unknown ways selected, headless Edge delivered one event for each, selected the place and sent both road controls east. See [ui/gui/web/game_panes.js:173–200](../../../ui/gui/web/game_panes.js#L173) and [ui/gui/web/game_panes.js:264–290](../../../ui/gui/web/game_panes.js#L264), adapted harness (local script, map_check.py) and [Trace](checks/map-final.txt). I retired both original findings for this build. This does not exercise a physical touchscreen or every map layout.

## Changes

2026-12-18 04:32 -0800 | codex | Trace travel, deferred actions, combat facts and delivery from commitment through reopening, and retest the road controls.
2026-12-18 04:43 -0800 | codex | Include the paired gift, search, travel and tutorial results from the separate unfinished pulse work.
2026-12-18 04:47 -0800 | codex | Make clear the wait costs time and describe both perk states.
