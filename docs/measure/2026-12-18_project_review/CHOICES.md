# When Meravia acts on a different choice

**Review of main acda4371 · 18 December 2026**

[Project review](REVIEW.md) · [Travel, scenes and the page](CONTINUITY.md) · [Infrastructure and verification](ENGINEERING.md)

These are reproducible cases on this build. Severity reflects consequences, exposure and how easily a player can recover. **Critical** means a different irreversible decision can stand. **High** means a material loss or a broken route through play. **Medium** means a narrower mismatch or misleading account. **Low** means presentation or diagnostics with limited consequences here. Examples with a supplied plan establish how the engine handles that reading. They do not estimate Gemma’s error rate. A numbered entry can cover several symptoms of one rule.

## Critical

### A1 · A different person can die, be handed over or be freed

[Eight current comparisons with full handoffs](checks/custody.txt) · Earlier independent review (local evidence, 2026-12-18_review_identity_and_branches/JOB1_IDENTITY_AUDIT_SECOND_OPINION.md)

The same attack without a captive was refused. With two prisoners, Harlan died and Simon stayed under escort. An explicit release of Simon worked. The unrelated target wolf released Harlan. A supplied attack on a door with the target omitted already lost information in interpretation, then the engine chose execution. A speech shortcut or truncated reading must never become consent to that act. I recommend requiring an unambiguous referent before execution even with only one captive, and keeping a companion release on its own route. The owner still decides the default for bare attacks.

“I attack the merchant Lina.” The final action was attack, target lina. Harlan was the one prisoner. With no wildlife fight, [scenes/world.py:6899–6905](../../../scenes/world.py#L6913) calls [scenes/arc_actions.py:497–505](../../../scenes/arc_actions.py#L497). On a failed match it returns the first captive. Execution runs before the normal town attack refusal. The same lookup serves custody transfer and release at [scenes/arc_actions.py:864–892](../../../scenes/arc_actions.py#L864) and [scenes/arc_actions.py:915–958](../../../scenes/arc_actions.py#L915).

In separate campaigns Harlan reopened as executed, handed over for 12 copper, or released. Lina remained. Harlan was removed from custody. The engine said “Harlan is put to the sword” and assessed the faction change. Its account and narration request describe the substituted outcome. **The engine lost the target after the reader got it right.** [Trace](checks/history/ordinary.txt)

**Repair and test.** Distinguish missing, unique, ambiguous and explicitly unmatched targets at resolution. Require a matching live custody relationship for that actor at the write. No match for an explicit attack must return to ordinary attack handling. Release and handover must retain their own eligibility rules. Check two captives, an unrelated named person, an absent named captive, an explicit correct match and an unqualified reference. Assert the NPC rows, custody, money, reputation, news and delivered account after reload.

## High

### A2 · The game drops a different contract even with the correct title

“I abandon the contract to hunt 3 wolves in the Greyhollow foothills.” The supplied and final titles said wolves. The only held job said boars. [scenes/guild_actions.py:443–463](../../../scenes/guild_actions.py#L443) ignores the count, compares five-letter prefixes and accepts any two overlapping words. The shared location alone can win. It keeps the first best candidate even on a tie. At [scenes/guild_actions.py:533–556](../../../scenes/guild_actions.py#L533) the game removes the boar hunt, breaks the obligation and clears associated keys. The engine printed “Abandoned: Hunt 3 boars in the Greyhollow foothills.” The reopened quest list was empty and the obligation was broken. The exact boar title worked. An unrelated Parth request left the contract active. No narrator chose the job. [Trace](checks/turns-final.txt)

**Repair and test.** A title score can find candidates. Require agreement on explicit creature, place, count and issuer before authorizing abandonment. Keep the chosen contract ID through execution, including the buttons currently converted to ordinals at [scenes/guild_actions.py:300–303](../../../scenes/guild_actions.py#L300). Try the same place with a different creature, the same creature with a different count, and a tie with two issuers. A miss must leave goods, obligations and progress untouched.

### A3 · A board request can turn into somebody’s personal errand

In Parth, “I accept the contract to hunt three boars” reached the handler with that title. There was no clerk, the actual board row was disabled and Ruth had a wolf request. At [scenes/guild_actions.py:465–476](../../../scenes/guild_actions.py#L465) the handler excludes board postings without a clerk and then takes the first request after a miss. The ledger announced Ruth’s wolf hunt. The wolf contract reopened active and the boar posting was still on the board. This is engine selection. [Trace](checks/history/ordinary.txt)

**Repair and test.** Retain the source of the offer and its ID. An unavailable guild posting must stay unavailable. Only a genuinely unqualified acceptance may infer a single eligible offer. Exercise two personal offers, the closed hall, a changed board and a named asker. Reopen and check the issuing party. Do not rely on improving the reader to fix A2 or A3.

### A4 · A positional mention redirects a healing item in combat

“Beside Bram, I drink my healing draught.” A shortcut at [scenes/combat_scene.py:874](../../../scenes/combat_scene.py#L874) and [scenes/combat_scene.py:1411–1426](../../../scenes/combat_scene.py#L1411) combines any use verb with a person spoken to **or mentioned** anywhere. It bypassed combat interpretation. The target at [scenes/combat_scene.py:1457](../../../scenes/combat_scene.py#L1457) became Bram. The fight recorded the use on the ally at [services/fight.py:941](../../../services/fight.py#L941). One draught disappeared, the player stayed at 5 HP, Bram reached 38.6, and the engine reported a gift. Reopen agreed. No narrator ran. This is an interpretation error in the shortcut, followed by a consistent wrong expenditure. [Trace](checks/history/combat_draught_wrong_recipient.txt)

**Repair and test.** Resolve the consumer of that use, keeping the speaker, nearby companions and recipients distinct. When the shortcut cannot establish one, let the normal reading handle it before consuming anything. Control self-use, giving to Bram, speaking directly to him, “behind Bram’s shield” and a second ally. Check resource, recipient, round cost and log.

### A5 · A named non-seller can spend the player’s money elsewhere

“I buy a bandage from the miller.” The raw and handled target remained the miller. At [scenes/shop_actions.py:124–154](../../../scenes/shop_actions.py#L124) a named person with some stock can refuse, but one with no listing falls through to the first supplier. [scenes/world.py:6498](../../../scenes/world.py#L6512) and [scenes/shop_actions.py:302–388](../../../scenes/shop_actions.py#L302) settle the sale. The reopened purse fell from 10,000 to 9,980, the bandage arrived, and the narrator was told the herbalist was paid. The ledger named the item and amount but omitted the counterparty. The same substitution spent 150 for a draught requested from the land agent. The named herbalist succeeded and a smith with other goods refused correctly. [Trace](checks/history/trade_named_non_seller.txt)

**Repair and test.** Preserve whether the seller was explicitly chosen, inferred or unspecified. Carry the eligible seller, article, quantity and price together to settlement. Refuse an unresolved explicit seller before paying, including one with zero inventory. Keep the unnamed local purchase and displayed Shop offer paths. Check the saved stock, wallet, receipt and speaker on each case.

### A6 · A refusal can become a permanent physical fact

“I drop a rope beside the fountain.” The pack was empty. The controlled reader supplied a drop and a plausible side effect in the free text **mark** field allowed by [llm/contracts.py:481](../../../llm/contracts.py#L481) and [scenes/world_prompts.py:53–55](../../../scenes/world_prompts.py#L53). The item handler at [scenes/inventory_actions.py:833–838](../../../scenes/inventory_actions.py#L833) correctly refused. Then [scenes/world.py:4064–4074](../../../scenes/world.py#L4078) copied the proposal to the world through [scenes/world.py:4425–4430](../../../scenes/world.py#L4439). The player got both “You aren't carrying that.” and “Remembered here: A coil of rope lies by the fountain.”

After a reload the ground was empty. The place retained the sentence. On the next look, the reader was given both the refusal and the ledger line, and the narrator received the rope under **LASTING MARKS ON THIS PLACE (still there)** at [scenes/world.py:4750–4777](../../../scenes/world.py#L4764) and [scenes/world_prompts.py:224](../../../scenes/world_prompts.py#L224). The stub wrote a scene placeholder. The false ledger line reached the page. A live narrator repeating the claim was not observed. Omitting the proposed mark left no mark. [Trace](checks/turns-final.txt)

**Repair and test.** Treat a mark as a proposed description of a specific change authorized by a successful rule. A success flag alone is insufficient. For a placed item, read its presence from custody. Removing the item must also remove that claim. For a ruled alteration, record its actual effect, duration and location. Test refusing, picking back up, expiry, interrupted narration, another character returning and a purely decorative detail that should remain harmless. This is compatible with allowing inconsequential inventions under [GOALS.md:149](../../../GOALS.md#L149).

### A7 · One listener is punished for a lie told to someone else

The player asked the herbalist about plants, then lied to the smith. The first supplied talk had no check and the second had deception. [scenes/plan_repairs.py:179–191](../../../scenes/plan_repairs.py#L179) finds the cue anywhere in the input and assigns it to the first unchecked talk. Both talks now had deception. [scenes/check_actions.py:110–153](../../../scenes/check_actions.py#L110) rolled twice. The first speaker received an instruction saying the player had lied to her. The page showed a failure and a success. Her trust changed by −5, compared with +1 in the control, and the saved hearing record contained the game’s judgment attached to the innocent question. See [scenes/world.py:5992](../../../scenes/world.py#L6006) and [scenes/world.py:6192](../../../scenes/world.py#L6206). This starts in interpretation repair, then contaminates mechanics, the speech request and memory. [Trace](checks/history/reader_social_check_wrong_listener.txt)

**Repair and test.** Bind each declared check to its action and addressee. Never fill an earlier empty slot from another clause. Keep the player’s words separate from the private result passed to the speaker. Reverse speaker order, give two different checks and repeat with a quoted lie. Verify the two memories, not just roll count.

### A8 · Exact requested pickup counts are ignored

One torch from four and two bandages from four both removed **four**. The second case retained count 2 in the final plan. At [scenes/inventory_actions.py:848–890](../../../scenes/inventory_actions.py#L848) the handler passes the pile’s quantity to the ground debit, credits that same item and describes it in full. The narrator got a four-unit gain and a four-unit event alongside the two-unit request. The stub gave a placeholder. After reopening the whole pile was in the pack. The custody checker returned no problems, correctly for its remit. Taking all four was a positive control. [Trace](checks/systems.txt)

**Repair and test.** Use the requested amount, distinguish explicit count from omitted count, and derive the account from the amount credited. The owner settled explicit pickup at [docs/design/72_engine_plan.md:3804–3808](../../../docs/design/72_engine_plan.md#L3804). The receiving path at [engine/holding.py:470–527](../../../engine/holding.py#L470) and partial debit at [engine/inventory.py:752–762](../../../engine/inventory.py#L752) already support this. Carry it through the ordinary caller at the planned pickup migration or as an approved earlier fault repair. For a full pack test no removal or renewed expiry on zero receipt. For a partial fit check amount, remaining pile ID and original age, then reload.

### A9 · Accepting the first job on the Board can leave Maren behind

The same posting was taken by typed line and by the Board button. The button kept the right ID at [scenes/guild_actions.py:293–299](../../../scenes/guild_actions.py#L293) and the contract at [scenes/guild_actions.py:505–531](../../../scenes/guild_actions.py#L505). The command route at [scenes/world.py:1601–1637](../../../scenes/world.py#L1601) misses the typed follow-up around [scenes/world.py:2989–3005](../../../scenes/world.py#L3003) and [scenes/mentor_actions.py:403–423](../../../scenes/mentor_actions.py#L403). That follow-up calls [scenes/mentor_actions.py:635–646](../../../scenes/mentor_actions.py#L635) to advance and join her. On click, the game pointed toward the Greywood with no join fact. It reopened at board, no follower. Immediate travel in this seed met a swarm of insects. Typed acceptance reopened at hunt with her following, and tracking opened the three wolves. The wrong progression is reproducible. The insects are specific to that run. [Trace](checks/history/quests_mentor_accept.txt)

**Repair and test.** Make the transition a consequence of taking the designated contract, once per actor and contract, independent of input surface. Commit the required progression with the acceptance or record a recoverable pending transition before a walk can start. Defer speech if needed. Compare typed, Board, immediate Continue, immediate departure and retried clicks. Respect the owner’s distinction between following and fighting. She does not fight the wolves.

### A10 · Looking for herbs or boar tracks forces the wolf fight

The supplied search retained **silverleaf** or **boar tracks**. [scenes/world.py:6750–6760](../../../scenes/world.py#L6764) calls the tutorial handler without its subject. [scenes/mentor_actions.py:656–681](../../../scenes/mentor_actions.py#L656) checks stage and place, advances time, declares the quarry found and starts the encounter. The authored discovery implies the player followed the lesson. The speech request states the wolves are upon them. Reopening shows three wolves and the found flag. Neither the speaker nor the search reader selected the wrong quarry. [Trace](checks/history/quests_mentor_search_scope.txt)

**Repair and test.** Preserve the subject through interception. Only a qualifying track search should advance the lesson. Explicitly unrelated searches must keep their ordinary outcome. Test the two misses, generic tracking after instruction, explicit wolves and search after the encounter. This separates the chosen first job in [GOALS.md:151](../../../GOALS.md#L151) from forcing the player’s method.

### A11 · Two hires from different halls share a history

Selecting the first roster slot by its actual ID in Lethoria and Riverhaven signed two different people for 500 each. The names shown and supplied to the writer were correct. [engine/party.py:40–64](../../../engine/party.py#L40) seeds each roster by hall but only qualifies the used-list entry. [engine/party.py:201–204](../../../engine/party.py#L201) reuses the week and index as a permanent ID. [services/party.py:70–87](../../../services/party.py#L70) admits both, and [storage/campaign.py:745–752](../../../storage/campaign.py#L745) and [storage/campaign.py:819–824](../../../storage/campaign.py#L819) key memory by that ID. Kolakhara Sevruth and Gundik Hekk both reopened with ID 0-0 and the same four memory rows. This proves merged histories. Death, dismissal and future dialogue errors remain unmeasured. [Trace](checks/history/ordinary.txt)

**Repair and test.** Separate the local offer token from a unique permanent hire identity. Keep hall and period for roster accounting. Use the permanent identity for memberships, promises, memories, speech facts and combat. Test two halls, two hiring characters, then separate conversations, dismissal and a reload.

### A12 · Returning from the road can bring a cancelled job back into the journal

The player accepted Ruth’s wolf request, then went to Parth. The plan and initial acceptance were correct. [scenes/world.py:913–926](../../../scenes/world.py#L913) and [scenes/road_actions.py:54–66](../../../scenes/road_actions.py#L54) remove the departure NPC. [engine/pulse.py:948–982](../../../engine/pulse.py#L948) closes obligations and edits a separately loaded character. Right after removal, persisted quests were zero and the active scene still held one. Its next save restored the quest. The NPC was gone, the obligation released and the reopened journal still showed the wolf hunt at 0/1. This is two inconsistent writes. The journal faithfully read the wrong survivor. [Trace](checks/history/ordinary.txt)

**Repair and test.** Give the active operation one authoritative player record per affected character. Apply removal to it, reconcile others by owner and reject a stale replacement. Preserve unsaved travel changes. Remove a roadside issuer while carrying a parcel, while its counterparty remains present, and after an interruption. Verify journal, keys, obligation and location on reopen.

## Medium

### A13 · The same board advertises different people five minutes apart

Outside and inside Lethoria, Riverhaven and Parth I read the Board data, used the normal five-minute entry command and reopened. All five names changed in each town, with the same hall and weekly slot IDs. In Parth, 0-0 was Magrik Grunrim outside and Eiwen Wynworth inside. Inside stayed stable after reopening. This was a view discrepancy with no purchase in this test. [Trace](checks/turns-final.txt)

[scenes/guild_actions.py:183–205](../../../scenes/guild_actions.py#L183) advertises the town hall from anywhere in town. [scenes/party_actions.py:76–82](../../../scenes/party_actions.py#L76) passes the **viewer’s current place** as the seed to [engine/party.py:40–64](../../../engine/party.py#L40). **Repair and test.** Resolve the hall once, use its ID for both previews and offers, and validate the original offer again at signing. Check the hall, a nearby inn and the town square in one period, then a genuine rotation. This is separate from A11.

### A14 · A fight blocks abandonment on the Board but accepts it through Quests

The two confirmed buttons at [ui/gui/web/game_panes.js:393](../../../ui/gui/web/game_panes.js#L393) and [ui/gui/web/game_panes.js:672](../../../ui/gui/web/game_panes.js#L672) send different commands for the same contract. In two prepared round-one wolf fights, Board reported “Not in the middle of a fight.” Quests announced abandonment. After reopen both retained combat, but only the second obligation was broken. No model decision. The commands were submitted through play. I did not click the two buttons in a browser during the fight. [Trace](checks/systems.txt)

[scenes/world.py:4432–4440](../../../scenes/world.py#L4446) blocks boardabandon alone. Both enter [scenes/world.py:4584–4585](../../../scenes/world.py#L4598) and [scenes/guild_actions.py:300–305](../../../scenes/guild_actions.py#L300). **Repair and test.** Resolve aliases to one action before checking whether combat permits it. Use the same permission for button availability and command execution. Check both commands while fighting, once after the fight, and under a stale ID. If abandoning mid-fight is desired, change both surfaces together.

### A15 · A prisoner can count toward the wrong hunt

The character held two bandit hunts. A captive was created at the Greyhollow foothills using the capture machinery, then handed to the watch in Parth through play. The target was right. Only the red badlands job advanced to 1/4. The engine paid 72 and said it counted. The handoff failed to identify the job. Reload preserved the wrong progress. Capture was prepared, not a complete fight. [Trace](checks/history/ordinary.txt)

[services/fight.py:1203–1229](../../../services/fight.py#L1203) and [scenes/arc_actions.py:455–460](../../../scenes/arc_actions.py#L455) lose the capture ground. [scenes/arc_actions.py:875–892](../../../scenes/arc_actions.py#L875) selects the first unfinished creature match, unlike [scenes/guild_actions.py:590–611](../../../scenes/guild_actions.py#L590). **Repair and test.** Keep capture site, relevant parent area and qualifying job evidence with the captive. Apply the ordinary place rule at handover. Keep the owner’s handover timing. Reverse job order, capture before taking a job, turn in elsewhere and retry the handover. Check credit and payment independently.

### A16 · A new dungeon completes a job for the old one

A world update replaced the six-floor Gnawed Den with the five-floor Howling Den. The same site ID survived. At [engine/dungeons.py:71–79](../../../engine/dungeons.py#L71) a generation is identified by its creation time. Jobs at [engine/quests.py:443–460](../../../engine/quests.py#L443) omit that time. The combat callback rejects an old fight at [scenes/dungeon_actions.py:247–252](../../../scenes/dungeon_actions.py#L247) but credits the old floor and boss jobs by site at [scenes/dungeon_actions.py:238–241](../../../scenes/dungeon_actions.py#L238) and [scenes/dungeon_actions.py:272–276](../../../scenes/dungeon_actions.py#L272). Both old titles were marked done and reopened with progress 1. The reset ran through play. The two valid new-generation victories were supplied as callbacks. No payout was tested. [Trace](checks/history/ordinary.txt)

A separate impossible floor-six posting survived in another hall. [scenes/dungeon_actions.py:205–220](../../../scenes/dungeon_actions.py#L205) only deals with a subset of references. [scenes/guild_actions.py:492–497](../../../scenes/guild_actions.py#L492) alters the loaded list, tells the player the clerk struck it, then returns without saving that board.

**Repair and test.** Carry site and generation in posting, active contract, fight and award. Reconcile all issuing halls at reset and persist rejected-row removal at the issuing hall. Respect the no-deadline rule at [GOALS.md:223](../../../GOALS.md#L223). A held job needs an explicit continuation or equivalent reissue decision, never silent forfeiture. Test two halls, a floor that survives by number, a vanished floor, a boss and overlapping old and new saves.

### A17 · A seller folds a disguise into the usual customer’s history

The same buyer purchased a draught, changed identity away from the seller and bought again. Both sales were correct, the seller had not linked the faces, and the ledger’s purse of 700 was correct. The saved merchant row credited both sales to player instead of one to player and one to persona:player. An actual revealing line of dialogue has not been observed. [Trace](checks/history/ordinary.txt)

[scenes/shop_actions.py:375–388](../../../scenes/shop_actions.py#L375) and [engine/reactions.py:158–193](../../../engine/reactions.py#L158) carry the observed identity. At [storage/campaign.py:1307–1320](../../../storage/campaign.py#L1307) the consolidation key omits the subject except under a trial switch. **Repair and test.** Consolidate personal memories by observed subject and compatible facts independently of the purchase trial. Keep subjectless memories separate. Repeat the same trade as two faces and two players, with an informed and an uninformed witness. Preserve a valid same-subject repeat.

### A18 · The book the player took cannot be studied

With a catalogue book represented as a loose world object, the exact name “tome of the second circle” was read correctly. [engine/inventory.py:91–142](../../../engine/inventory.py#L91) compares the last word of the request, “circle”, to the catalogue head “tome”. The matching rule misses all six catalogue tome names. [scenes/inventory_actions.py:757–764](../../../scenes/inventory_actions.py#L757) keeps an ordinary carried object. The narrator received a true pickup statement and the object persisted, yet use at [scenes/inventory_actions.py:637](../../../scenes/inventory_actions.py#L637) reported no usable match. Two actual tome transfers reproduced this. The bandage control entered the pack. [Trace](checks/history/data_catalogue_books.txt)

**Repair and test.** Give a ruled object an optional verified catalogue identity at creation or conversion, with precedence for exact normalized full names. Keep arbitrary decorative books distinct. Check all authored names, two generic multiword articles, a near miss and a full pack. Verify the object is represented exactly once and can reach its actual use rule.

## Reading the evidence

A1, A3, A11, A12 and A15–A17 rerun the December 17 ordinary probes from 09a26473. A4, A5, A7, A9, A10 and A18 recheck the December 7 cases. A2, A6, A8, A13 and A14 have new traces for this review. Some behaviors were known in design discussions. A new trace does not establish first discovery. See [verification](ENGINEERING.md) for fixture limits.

## Changes

2026-12-18 04:25 -0800 | codex | Trace wrong selections and persistent state through current code and give repairs with controls.
2026-12-18 04:35 -0800 | codex | Add a no-captive comparison, omitted target, animal release and two-captive controls to the irreversible choice.
2026-12-18 04:41 -0800 | codex | Point the pickup decision link directly at the first line of the ruling.
