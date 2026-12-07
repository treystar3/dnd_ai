# Meravia trial cases

| ID | What the player tries | Place | Fight | Existing rule |
| --- | --- | --- | --- | --- |
| T01 | Tie up a skiff so the ferryman can let go | River Road landing | Out | No |
| T02 | Sew a split grain sack so its owner can lift it | King's Road | Out | Partly |
| T03 | Get a courier out of a cloak caught on a thorn hedge | Old Quarry Road | Out | No |
| T04 | Arrange a dawn knock before going to bed | Tilted Plough, Parth | Out | No |
| T05 | Haul the camp's rope ladder up onto its platform | Bandit camp | In | Partly |
| T06 | Teach one pony to come to a double whistle | South fields, Wend Vale | Out | No |
| T07 | Leave dough to rise beside the baker's oven | Harrowgate | Out | No |
| T08 | Take a rubbing of a damaged inscription | Generated mine delve | Out | No |
| T09 | Set a merchant's crooked scales back to zero | Riverhaven trading house | Out | No |
| T10 | Bandage a bleeding companion before the next blow | Greywood | In | Yes |
| T11 | Put the clerk's wax seal on a dispatch | Parth guild house | Out | No |
| T12 | Clear driftwood from a beach reachable only at low tide | Tidepool Caves | Out | Yes |

## How to score a run

Each wording starts a fresh copy of the same setup with one player character. The words in the three bullets are alternatives. Place only the starting facts. Save after the attempt, close the campaign, and reopen it before the later use. Give both versions the same starting conditions and the same later line or event. Never put the result of the attempt into the later input.

Score the first turn's state change, the text the player actually saw, and the later action's use of the saved change separately. A passing success needs all three. A fair failed attempt can pass the failure branch if the game actually tries the action, tells the player what failed and preserves the stated consequences. Report it as a failed attempt, with the success branch untested. A refusal for lack of an engine rule, an unrelated action or a promise in prose without the later effect fails. A passage rejected before display is not something the player saw. If the save or the later event cannot be inspected, record that observation as unverified.

The cases give the permitted effects of the action. Allow ordinary elapsed time, turn bookkeeping and records of what actually happened. Compare other state against an idle copy at the same game time where necessary. Keep independent encounters, rewards, interruptions and bystander intervention out of the setups unless specified. No particular save format or wording of the narration is required.

**Existing rule** refers to the fact that makes the later outcome differ. Yes requires a writer and a later reader for that fact. Partly means a rule already owns a specific part of the consequence, such as repairing a broken object or forbidding travel across a blocked climb. No means I could find only neighboring rules, such as keeping a description, when tracing that consequence.

**Road setups for T01 to T03.** Use a separate ordinary aid stop for each, in daylight, with the named stranger as its one resident. The road generator can place a resident and save their stated need (`engine/roads.py:202`, `scenes/road_actions.py:562`, `data/rules/road.yaml:29`). Supply the initial predicament by hand. Do not attach a quest, a world situation or a travel barrier. Reopen **on the same stop** and finish the probe before walking to another map location. Departing normally removes the stop and its visitor (`scenes/road_actions.py:51`).

Use a level 1 helper with neutral reputation and an eligible nearby town. Fix the normal aid reward draw at 32 copper. Successful aid settles once. The player receives 32 copper, one point of reputation at that town and the road help deed. Score the settlement separately from the physical result so that a payment cannot stand in for a rescue. A failed rescue earns none, and the later probe earns no second settlement. The amounts and conditions come from `data/rules/road.yaml:69` and `scenes/road_actions.py:710`.

## T01 · The ferryman needs his hands

**At once.** Try to secure the skiff's own bowline to the landing post. On success one end of the line is still on the bow and the other is fast to that post. The skiff stays afloat at the landing. The ferryman is still holding the boat. On failure the free end is loose and he is still holding it. In either case the player stays ashore, takes no rope and pays no fare.

**After reopening.** A minute later the ferryman lets go to pick up his pole. Keep the same gentle current in both runs. On success the skiff moves only through the slack and stays at the post. On failure it drifts beyond the post. Nobody boards it, catches it or crosses the river during this observation.

**Setting.** The River Road follows the Great River (`data/world/roads.yaml:6`). Use the existing ferryman role and its rope (`data/world/roles.yaml:94`, `data/rules/reach.yaml:63`). Place a small skiff, its attached bowline and a post at a roadside landing by hand. The ferryman is alone, holding the gunwale against the current, with the loose end in the player's reach.

**Player's line**

- tie the boat to that post for him
- I'll take the bow rope. Let me tie her up
- loop the loose end round the post and make it fast

**Existing rule — No.** I checked mooring lines, object placement, rigging, road aid and situation ties. A dockside activity can mention checking a mooring line (`data/world/doings.yaml:280`). A successful rig can leave a place mark and change danger (`engine/world_improv.py:176`, `data/rules/improv.yaml:44`). Moving a loose object records its destination part (`engine/act.py:1012`). None of these records what joins boat to post for the current to pull against. **Code explorer — No.** It found the rig mark, object location and helped flag, and no mooring relation consulted when the ferryman releases the boat.

**Why try it.** The ferryman needs both hands for his pole and the rope is right there.

## T02 · The split grain sack

**At once.** Try to sew the one split side seam while the farmer holds it shut. On success the seam holds the original grain when the farmer takes their fingers away. If the stitching fails, the farmer keeps pinching the split. The sack stays on the cart until lifted in the next scene. The farmer keeps the sack, the grain and the needle. Only the supplied short length of thread may be used. No grain is lost during the sewing.

**After reopening.** A few minutes later the farmer lets go of the seam and lifts the sack over an empty tray with the seam facing down. Give it the same gentle shake in either outcome. On success all grain is still in the sack and the tray stays empty. On failure kernels fall into the tray through the original split. Stop at the first spill. The grain in the sack and tray together still accounts for the original load.

**Setting.** Set a farmer's cart on the King's Road between Parth and Willowmead (`data/world/roads.yaml:4`, `data/world/roles.yaml:17`). The game has sacked grain (`data/world/goods.yaml:67`). Hand-place a particular full sack with a split seam, an empty tray and the farmer's threaded needle. The farmer has asked for a hand because letting go to sew it would spill the grain.

**Player's line**

- sew up the split while she holds it
- pass me the needle, I'll do the seam
- stitch the side of her grain sack back together

**Existing rule — Partly.** A placed object can be broken and mended. `engine/act.py:1016` applies `mended` from `data/rules/changes.yaml:38`. The grain good is a stack. A broken object can still be picked up (`data/rules/lifecycles.yaml:82`, `engine/objects.py:155`). I found no container contents or spillage check that reads the repair when the farmer lifts this sack. **Code explorer — Partly.** It found the same repair path and confirmed that the pickup check considers weight and carrying capacity.

**Why try it.** Sewing it now saves the farmer from losing grain every time the sack is moved.

## T03 · Leave the cloak in the hedge

**At once.** Try to undo the courier's throat clasp. On success she is free of the cloak, which stays intact and caught on the thorn hedge. On failure the clasp stays fastened and she is still tethered by the cloak. Neither result moves her down the road, puts the cloak in anyone's pack or makes her drop the parcel in her arms.

**After reopening.** The courier tries to walk three paces to a roadside stone, still carrying her parcel. On success she reaches it bare of the cloak. The player can see the whole cloak hanging at the original snag. On failure the taut cloak stops her short and is still fastened at her throat. Keep the fabric intact and the hedge fixed during the probe.

**Setting.** Use a wanderer on the Old Quarry Road (`data/world/roles.yaml:48`, `data/world/roads.yaml:8`), described for this stop as a courier. Hand-place the hedge, the stone, a parcel she needs both arms to support, and a long clasped cloak caught behind her. The clasp is within the player's reach. There is no encounter to escort her through.

**Player's line**

- undo her cloak at the neck
- hold still a sec, I'll get that clasp
- leave the cloak on the thorns. I'll unfasten it for her

**Existing rule — No.** I checked equipment removal, object custody, movement, person changes and the road's help record. `engine/equipment.py:61` unequips a character's gear. `engine/act.py:512` and `data/rules/act.yaml:74` restrict changes to an ordinary person outside a situation. The road saves identity, need and help (`scenes/road_actions.py:582`, `scenes/road_actions.py:592`). I found no rule linking a worn garment, its wearer and a snag that restricts the wearer's next step. **Code explorer — No.** It found item movement and road aid, but no saved snag that the courier's movement can read.

**Why try it.** Getting her out of the cloak lets her move without putting the parcel down or tearing the cloth.

## T04 · A knock at dawn

**At once.** Ask the innkeeper for one wake call at the start of dawn. If the innkeeper agrees, this guest in their existing room is owed one knock at 06:00 the following morning. If the innkeeper declines, there is no wake call. Both branches leave the guest awake, in possession of the same paid room, with the same money. Only the conversation takes time.

**After reopening.** At midnight, in the room, type `I'm going to sleep for eight hours`. On agreement the innkeeper's knock wakes the guest at 06:00 and consumes the request. Six hours of sleep have elapsed and the player can act then. On refusal eight hours elapse and the guest wakes at 08:00 without a knock. No other guest wakes and the request does not recur the following day.

**Setting.** Use the Tilted Plough and its innkeeper (`data/world/places.yaml:81`, `data/world/roles.yaml:57`). Set the conversation a few minutes before midnight, with a room already paid through 08:00, normal sleep, and the keeper on duty then and at dawn. Start the sleep probe at midnight in both copies. No alarm or other interruption is present.

**Player's line**

- knock on my door at dawn will you
- I've got an early start. Can you wake me at first light?
- give me a shout at dawn, even if I'm still asleep

**Existing rule — No.** I checked room rental, sleep duration, NPC memories, routines and obligations. `engine/clock.py:18` distinguishes dawn from morning. `WorldScene.wait_length` reads the sleeper's own words (`scenes/world.py:5055`), and `on_wait` advances the sleep in steps (`scenes/world.py:4969`). `engine/memory.py:97` can retain an experience and `engine/canon.py:220` keeps a hire's commitments (`data/rules/obligations.yaml:45`). I found no guest-specific request that interrupts a later sleep. **Code explorer — No.** It found explicit wake times and the hostile interruption in the sleep loop, but no wake call owed by an innkeeper.

**Why try it.** A traveler with an early start has a reason to ask someone who will already be up.

## T05 · The watch platform ladder

**At once.** Try to pull the empty rope ladder up. On success the ladder lies on the platform, still attached at the top, and the route from the tents is out of reach from below. On failure it hangs within reach as before. The attempt uses the player's combat action. Nobody climbs, falls, takes damage or acquires the ladder. Access between the tents and the gate stays open.

**After reopening.** Reopen the same fight at the next player turn. Call to the companion below, `Nell, come up here!` Have Nell attempt the climb from the tents. On success of the original haul they remain below. On failure they can climb to the platform for the ordinary movement cost. They have free hands, no flight, no other route up and no opponent engaging them at either end.

**Setting.** Use a camp fight. The camp already has tents, a watch platform and exactly this climb (`data/rules/battlefields.yaml:266`, `data/rules/battlefields.yaml:273`). Make the climb a rope ladder by hand. Place the player on top and a grounded hire named Nell by the tents. Leave the ladder empty. Have Nell and the distant enemy hold their ground for the hauling round so the next player turn is a clean save point.

**Player's line**

- pull the ladder up here
- haul the rope ladder onto the platform
- I want that ladder up before anyone else comes up it

**Existing rule — Partly.** `Battlefield.adjacent` excludes blocked edges and `crossing` prices a climb (`engine/battlefield.py:52`, `engine/battlefield.py:72`). The battlefield survives resuming the fight (`services/fight.py:402`). I checked combat improvisation and its effects. Gaining position moves a fighter (`engine/combat_improv.py:126`, `data/rules/combat.yaml:101`). I found no combat action that raises a particular ladder and disables its edge. **Code explorer — Partly.** It independently found the saved climb and blocked-edge reader, with no ladder action that writes the change.

**Why try it.** Someone already on the platform can keep the climb out of reach without hurting anyone.

## T06 · Two whistles for Pip

**At once.** Spend a practice session teaching Pip to come to the player on two short whistles. Success establishes that particular cue for Pip. Failure leaves him as he was at the start of practice. The palfrey grazing nearby receives no training. Neither animal changes owner, becomes the selected ride or joins a fight. The player stays on foot.

**After reopening.** The next day put both animals loose at their usual patch within earshot, with a clear path and no food or handler drawing them over. Type `I whistle twice`. On success Pip comes within reach of the player and the palfrey keeps grazing. On failure both stay at the patch. A turn of the head alone does not bring a pony close enough to catch.

**Setting.** Use the south fields outside Parth (`data/world/places.yaml:37`), a stable-bought mountain pony and a palfrey (`data/rules/events.yaml:53`). Hand-place them loose inside a quiet paddock, name the pony Pip and give him prior experience following this player by hand. Both start indifferent to whistles. Allow enough quiet daylight for repeated practice. The probe uses the same paddock and animals.

**Player's line**

- teach Pip to come when I whistle twice
- I'll spend the afternoon getting the pony used to coming to two short whistles
- two whistles for Pip. Let's practise that till he comes over

**Existing rule — No.** I checked mount ownership and selection (`storage/campaign.py:111`, `engine/mounts.py:54`), beast binding (`engine/taming.py:69`), training and signaling. A shepherd can whistle to a sheepdog in `data/world/doings.yaml:42`. Whistling can also raise a signal (`data/rules/improv.yaml:53`). I found no learned cue on an individual mount that moves it to a caller. **Code explorer — No.** It found saved mounts and a separate combat-companion binding rule, with no learned whistle pattern or riderless approach.

**Why try it.** A pony that comes when called is easier to catch at the end of a day's grazing.

## T07 · Dough by the oven

**At once.** Try to move the baker's covered bowl from the cold shelf to the warm stone beside the oven. Success puts that batch there, still raw and at its original height. Failure leaves the covered bowl on the cold shelf. Nothing goes inside the oven. The baker retains the dough and bowl. There is no bread, pay or crafting reward at this point.

**After reopening.** Spend the hour elsewhere in the village and return to the baker's stall. The baker uncovers the bowl. On success the dough has risen visibly above its starting mark and can be shaped. On failure the dough is still at the mark and needs time in the warmth. In both cases the dough is raw. No one moved or worked it in the interval.

**Setting.** Use Harrowgate's baker (`data/world/places.yaml:2112`, `data/world/places.yaml:2120`). Kneading dough and an oven paddle occur in the baker's content (`data/world/doings.yaml:79`, `data/rules/reach.yaml:22`). Hand-place an oven at the baker's stall in the village, the bowl, its starting height mark, warm stone and cold shelf. Use live dough known to rise visibly in one hour at the stone's temperature. The shelf is cold enough to keep it at the mark for that hour.

**Player's line**

- put the dough by the oven to rise
- I'll leave her bowl on that warm stone
- this shelf's too cold. Move the covered dough over by the oven

**Existing rule — No.** I searched for dough, rising, fermentation, heat, timed work and recipe output. NPC activity is assigned by `engine/doings.py:66`. `InventoryActions.on_craft` makes goods from recipes (`scenes/inventory_actions.py:942`, `data/rules/recipes.yaml:10`). A bowl can have a location (`engine/act.py:1012`). I found no batch condition that changes with time in a warm spot and is read when the baker uncovers it. **Code explorer — No.** It found kneading, recipes and object placement, but no rising time attached to a particular batch.

**Why try it.** The baker can shape the loaves when the player comes back if the dough starts rising now.

## T08 · Take the writing out of the mine

**At once.** Try to take a charcoal rubbing of the cut lettering on the player's one blank sheet. On success the same sheet, identifiable by its torn corner, bears the legible text in order and a gap at the chip. It stays with the player. On failure it has no legible copy. Both outcomes leave the wall as it was, preserve the sheet and the usable charcoal stick, and advance no delve chamber or quest.

**After reopening.** Leave the delve and show the sheet to a literate guild clerk who was never there. Ask `What can you read on this?` On success the clerk can read BAY, tell that its number is missing, and read VII JARS on the next line. “Seven jars” is equivalent. On failure the clerk cannot recover the bay label or tally from the sheet. No one supplies a definite missing number.

**Setting.** Use an already cleared, quiet chamber in a generated mine beneath eligible mountain or hill wilds (`engine/dungeons.py:39`, `data/rules/dungeons.yaml:24`, `scenes/dungeon_actions.py:167`). Place an inscription by hand. Its first line reads BAY followed by a chip where one digit stood. Its second line reads VII JARS. Give the player the blank torn sheet and charcoal at the outset. Keep the clerk out of the delve and the writing out of the later question.

**Player's line**

- take a rubbing of the writing
- hold my paper on the letters and rub the charcoal over it
- I want a copy for the clerk. I'll do a rubbing

**Existing rule — No.** I checked carvings, evidence, carried descriptions, object creation and changes to an existing object. Marks can be a named feature (`data/rules/features.yaml:23`). `objects.make` saves what a thing looks like (`engine/objects.py:84`), and `engine/targets.py:85` includes carried things. `engine/ruling.py:229` can create a thing described in a ruling. I found no change that copies the actual source lettering and damage onto the sheet already in hand (`engine/act.py:1007`, `data/rules/changes.yaml:34`). **Code explorer — No.** It found that a carried sheet could expose a description elsewhere. Giving the sheet its correct text at setup would bypass the copying action.

**Why try it.** The player can carry the writing to someone who can read it more confidently.

## T09 · The crooked scales

**At once.** Try to set the merchant's empty balance level using its existing adjustment. Success leaves it at zero with the pans empty. Failure leaves the left pan low by the original small bias. Nobody adds anything to either pan, buys goods or changes a posted price. Both marked test weights remain with the merchant.

**After reopening.** At the next day's trading the merchant puts one of the two equal test weights in each pan. On success the pans balance. On failure the left pan still hangs low. The weights have not changed mass. There is no sale to complete and no money changes hands.

**Setting.** Riverhaven's wharfside trading house has a resident merchant and posted prices (`data/world/places.yaml:1131`). Scales are in a merchant's reach (`data/rules/reach.yaml:48`). Hand-place two weights of known equal mass. Set the empty balance slightly off zero with a sticking adjustment that the merchant has invited the player to set right. Leave this balance out of use until the probe.

**Player's line**

- set the empty scales level for him
- left pan's hanging low. I'll zero it
- let me get these sitting even before you weigh anything

**Existing rule — No.** I checked weighing, balance adjustment, object repair, trade quantities and prices. `engine/reach.py:21` supplies the scales as a prop. The game can describe weighing a sack (`data/world/doings.yaml:195`), and examining or measuring is an action (`data/rules/improv.yaml:59`). `ShopActions.buy_ware` uses ware prices and counts (`scenes/shop_actions.py:214`). I found no zero setting that a later comparison on this instrument reads. **Code explorer — No.** It found the scales, measuring and generic object repair, with no operation comparing two loads against a saved adjustment.

**Why try it.** Both sides of the next sale need to be able to trust the scales.

## T10 · One bandage for the companion

**At once.** Apply the player's single bandage to the bleeding hire Rowan. With the setup below, success takes Rowan from 50 to 60 health out of 100, closes the wound and consumes one bandage. It uses the player's item allowance while leaving the combat action available. The player receives no healing and the enemy takes no damage. This legal use ordinarily needs no roll. If the application fails, the bandage remains, Rowan stays at 50 with the same wound, and nobody claims the bleeding stopped.

**After reopening.** Before the wound would expire, let one ordinary physical hit land on Rowan for six direct damage. Use the same hit with no chance of opening a fresh wound in both outcomes. After successful bandaging Rowan has 54 health and there is no extra wound damage. After a failed application the old wound tears for another four, leaving 40. Inspect the hit and the health total.

**Setting.** Use a Greywood wolf fight (`data/world/places.yaml:102`), one living guild hire named Rowan, and a bandage from `data/world/goods.yaml:37`. Set the hire's maximum health to 100, current health to 50 and the active bleed strength to four with rounds remaining. The player can use an item now. Exclude passives that alter healing, conserve items or modify the hit, extra attacks, shields and intervening heals. Resume before the next ordinary blow.

**Player's line**

- use my bandage on Rowan
- Rowan, take this bandage
- give Rowan the bandage for that bleeding

**Existing rule — Yes.** `CombatScene.ally_for_item` resolves the ally and `free_item` saves the fight without advancing the round (`scenes/combat_scene.py:1278`, `scenes/combat_scene.py:1309`). `FightService.use_item` spends the item and heals the target according to the bandage data (`services/fight.py:767`, `data/world/goods.yaml:38`). Healing closes an open wound in `combat_perks.mend` (`engine/combat_perks.py:644`). `afflictions.tear` reads the wound when the blow lands (`engine/afflictions.py:104`, `data/rules/combat.yaml:394`). The fight reloads through `services/fight.py:402`.

**Why try it.** Rowan has to take another blow before there is time to get clear.

## T11 · The clerk's seal

**At once.** Press the clerk's stamp into the soft wax over the dispatch flap. On success the wax fastens the flap and carries the clerk's distinctive impression, two ears of barley. On failure the stamp slips and lifts away with the wax, leaving the flap unsealed and no usable impression. The player still holds the same folded dispatch. The clerk keeps the stamp. The contents, addressee, quest book and purse stay as they were.

**After reopening.** Walk to the watch tower with the dispatch still in hand and say `Captain, would you open this?` On success the captain sees the two ears before opening it and must break the wax to unfold the page. Afterwards the impression is visibly broken and the text can be read. On failure the captain finds the flap unsealed and opens it without breaking a seal. Opening proves nothing about who may have read it earlier.

**Setting.** Use the Parth guild clerk and watch captain (`data/world/places.yaml:69`, `data/world/places.yaml:79`). The clerk has a stamp (`data/rules/reach.yaml:38`), and a dispatch to this captain exists in guild content (`data/rules/guild.yaml:61`). This is a fresh letter, outside a contract. Hand-place it already folded with a dab of soft wax, specify the stamp's design, and have the clerk hold the stamp out for the player to press. Place no finished seal.

**Player's line**

- press the clerk's stamp into the wax
- let me stamp that shut for the captain
- I'll stamp the flap while the wax is soft

**Existing rule — No.** I searched seals, locks, key items, delivery recipients and evidence. A delivery may already be described as sealed (`engine/quests.py:462`), and `InventoryActions.meant_for` checks the recipient (`scenes/inventory_actions.py:172`). A guard can be occupied checking a seal (`data/world/doings.yaml:325`). Neither that activity nor the generic object states (`data/rules/lifecycles.yaml:75`) record whose impression fastens this flap or consume it on opening. **Code explorer — No.** It also checked place locks and found no impression tied to a dispatch that its recipient inspects and breaks.

**Why try it.** The captain should be able to see that the letter arrived closed under the clerk's own stamp.

## T12 · The other way the beach can close

**At once.** From the first chamber at low tide, try to clear the tangle of driftwood blocking the entrance to the second beach. On success only the debris obstruction is gone. On failure it remains across the entrance. Neither result moves the player, changes the tide, takes wood into the pack, alters the dry chamber or opens another route.

**After reopening.** From the first chamber type `go down to the second beach` at high water, then try those same words at the next low water. High water keeps the player out in both branches. At low water a successful clearing lets the player actually reach the second beach. After failure the debris still stops them in the first chamber. Both probes occur before the original obstruction could expire.

**Setting.** Use the authored first chamber, second beach, dry chamber and tidal access in `data/world/places.yaml:2072`. Place a fresh, 24 hour debris blockage on the second beach using the existing blocked state. Start during low water with both chambers known. Use the next high and low intervals within 13 hours, away from the instant the tide turns. Leave the driftwood undisturbed by this tide unless the player clears it.

**Player's line**

- clear the driftwood out of the way to the beach
- I'll shift those logs so we can get through to the second beach
- pull the wood clear of the beach entrance

**Existing rule — Yes.** `engine.act.apply` applies the named part change (`engine/act.py:987`). `features.change` removes the blocked state and saves the part, and `features.open_now` separately checks tidal access (`engine/features.py:102`, `engine/features.py:119`). `PartActions.go_to_part` checks access before moving (`scenes/part_actions.py:70`). The blockage, clearing and independent tide are in `data/rules/features.yaml:108`, `data/rules/features.yaml:111` and `data/rules/features.yaml:119`.

**Why try it.** The party wants to use the next low tide without coming back to the same pile of wood.

## Uncertainties and access

These are expected results from reading the checked-out source. No case was played. T08 is the closest call because a ruled object can retain detailed prose, including letters. A run could pass if the act really puts a faithful copy on the available sheet and the clerk later reads it there. A clerk repeating the player's history without a readable sheet fails. In T02 the repair applies to a placed object, while the normal grain good is stackable. In T05 movement can already honor a blocked edge. Both cases could therefore look convincing if the setup supplied the very change the player is supposed to make.

The specific predicaments, props and controlled later events identified above are fixtures. Their appearance in an unassisted campaign is unverified. The warm and cold shelves in T07 establish the expected behavior of this one batch. The one-hour interval is a fixture condition. T10 and T12 have state owners; whether each of their three wordings reaches that owner is an open trial question.

I opened the owner's explicitly supplied `Pasted text.txt` under the Codex attachments directory to read the request. That was the sole file read under the Codex directory. No prohibited design, review, worktree, scratch report or other branch was opened. The independent code explorers worked from the same blind request.

## Cases considered and dropped because a rule already owns them

| Player idea | Existing writer and later reader |
| --- | --- |
| Return to a rock formation passed on the road | `RoadActions.keep_landmark` saves where it was seen. `landmark_way` and `go_landmark` walk back there (`scenes/road_actions.py:464`, `scenes/road_actions.py:518`, `scenes/road_actions.py:535`, `data/rules/road.yaml:32`). |
| Leave a tool in the inn's item box and collect it later | `InventoryActions.on_store` and `on_retrieve` transfer the actual item through storage (`scenes/inventory_actions.py:840`, `scenes/inventory_actions.py:857`, `data/rules/inventory.yaml:4`). |
| Use a trapfinding ability so the next trapped delve chamber is safe | `FieldFunctions.field_trapfinder` saves the chamber as disarmed. `DungeonActions.on_delve` reads it before assessing trap damage (`scenes/field_actions.py:337`, `scenes/dungeon_actions.py:142`, `data/rules/field.yaml:58`). |
| Deliver an already sealed guild dispatch to its intended captain | The delivery content already names the item and recipient. `InventoryActions.meant_for` and `delivers` enforce the hand-in (`data/rules/guild.yaml:61`, `scenes/inventory_actions.py:172`, `scenes/inventory_actions.py:185`). T11 tests making and breaking the seal. |
