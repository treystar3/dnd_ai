# h7: how often audit changes (a), (b), (c) would have fired in six blind games (read-only count)

Sources: logs/turns.jsonl and logs/llm_calls.jsonl of t1..t6; code engine/intent_audit.py (risk_flags 200-226, audit 250-301). Scripts: scratchpad/h7/s8.py (count), gen.py (this file).
Rows are tied to model calls by the turn row's `started` time up to the next turn row's `started` (turn numbers repeat: 3.22 twice). Check: in all 99 audited turns the count of reader/meaning/compare calls equals what `calls` says.

## 1. Totals (all six games)
| item | count |
|---|---|
| typed lines read by the reader (handled_by=interpret; combat, mentor, command turns excluded) | 140 |
| audit ran at all (always because a risk flag was raised, never "always on") | 99 |
| audit skipped (no flag) | 41 |
| compare ran (meaning + compare calls) | 92 |
|   compare matches=true | 61 |
|   compare matches=false | 31 |
| invalid_step branch (no meaning/compare; straight to the re-read) | 7 |
| status unchanged | 66 |
|   of them compare=true | 61 |
|   of them compare=false and re-read == plan (change c, strict) | 5 |
| status changed | 32 |
|   from compare=false | 26 |
|   from the invalid_step branch | 6 |
| status failed (invalid_step branch, both re-reads still invalid) | 1 |
| status unsure | 0 |
| status skipped | 41 |

Triggers (a turn can carry several flags; over the 99 audited turns): multi_intent 72, money_context 29, unmatched_verb 27 (buy, rest, drop, hand, show, sell, forge, give, lift), invalid_step 7, other_intent 6, unmarked_force 4, work_without_offer 1, unmentioned_buy 0.
Of 31 compare=false reasons, 11 say the plan 'cuts off' or is 'incomplete mid-sentence'. describe() cuts the speech at 80 characters (intent_audit.py:243), so the compare model reads a cut that is only the description's. In the cases I opened (3.15, 3.20, 4.22, 6.25) the plan's speech held the full line.

## Summary of the three changes (judgment = mine)
- (a) strict (re-read lacks a kind the audited plan had that the line calls for by `unmatched_verb`): 1 case (3.21), and the word is the noun "rest" ("the rest"): stopping worse.
- (a) as the brief words it, unmatched_verb run again on the repaired plan: fires on 12 of the 32 changed plans (a 13th, 1.10, is unchanged). In 11 of the 12 the verb was already unmatched in the first plan (carried over, not lost). Stopping better in 2 (4.19, 5.12), worse in 10. Most hits are the verb inside the quoted speech or a noun (hand, rest, forge, sell, show, give).
- (b) bare look: 2 cases (1.15, 5.16). Stopping better in 1 (5.16), worse in 1 (1.15).
- (c) strict (compare=false, status unchanged, re-read == plan under `_key`): 5 cases (1.10, 1.20, 2.26, 3.17, 6.21). Stopping better in 1 (6.21), worse in 4.
- (c) loose (record says "changed", but kinds, targets, items, speech and force equal the first reading; only the summary or a field the log does not show differs): 11 more (2.15, 3.15, 3.16, 3.20, 3.27, 4.15, 4.19, 4.22, 6.20, 6.25, 6.26). Stopping better in 2 (4.15, 4.19), worse in 9.
- Distinct turns where (a broad), (b) or (c strict) fires: 19 (12 + 2 + 5, no overlap); my judgment says stopping better in 4 of them (4.19, 5.12, 5.16, 6.21). With the loose (c), 4.15 is a fifth.

## 2-4. Every case with compare matches=false (31) or the invalid_step branch (7): 38 in all
Marks: ID = identical strict (c); LOOSE = same visible fields, status changed; LV = lost_verb strict (a); AV = unmatched_verb on the FINAL plan (a broad); BL = bare_look (b).
unmatched_verb test: I ran the real VERB_KINDS table and `_words` (imported read-only from engine/intent_audit.py) on the typed line against the kinds of the final plan, which is the repaired plan the audit returned. LV = verbs unmatched in the final plan but matched in the audited plan.
Plans: 'audited kinds' = the plan the audit saw (kinds read from the audit's own `described` text; the world's repairs had already run on it); 'first' = the reader's first output; re-read = the REVIEW NOTE call's output (before the world's own repairs); final = what ran.

**#0 1.9** changed, matches=False, marks [-], flags ['multi_intent']; line: ok, I'll take the wolf contract and hire Maren
  first: talk rosalisa_hill; accept_quest 1 || audited kinds ['accept_quest', 'talk'] || re-read: accept_quest 1; talk rosalisa_hill || final: accept_quest 1; talk rosalisa_hill || later rules: narrated_talk,deal_then_word
  reason: The plan fails to include an action to hire Maren, which was a specific part of the player's intent.
**#1 1.10** unchanged, matches=False, marks [ID AV:buy], flags ['unmatched_verb:buy']; line: before we go, is there a shop here? I want to buy something
  first: talk gwess_salmere; look || audited kinds ['talk'] || re-read: talk gwess_salmere; look || final: talk gwess_salmere || later rules: drop_restatements
  reason: The plan only includes asking about the existence of a shop, but it does not include the action of actually finding or entering a shop to buy something as intended.
  JUDGMENT (c): stopping WORSE: the shop question was answered by Maren, which is what the line asked.
**#2 1.15** changed, matches=False, marks [BL], flags ['multi_intent']; line: I look for the other mender, the one who sells gear
  first: look; talk wilton_rushcote || audited kinds ['look', 'talk'] || re-read: look || final: look || later rules: -
  reason: The plan adds an action (talking/greeting) that the player did not ask for; the player only specified looking for the mender.
  JUDGMENT (b): stopping WORSE: a bare look is what "I look for the other mender" plainly meant; the greeting was the reader's addition.
**#3 1.20** unchanged, matches=False, marks [ID], flags ['multi_intent']; line: I'm hungry, I eat my trail ration
  first: use trail ration; talk maren || audited kinds ['use', 'talk'] || re-read: use trail ration; talk maren || final: use trail ration; talk maren || later rules: -
  reason: The plan adds an action the player did not ask for (talking to Maren Holt).
  JUDGMENT (c): stopping WORSE: the player ate the ration; the extra greeting to Maren is harmless.
**#4 2.15** changed, matches=False, marks [LOOSE AV:rest], flags ['multi_intent', 'money_context', 'unmatched_verb:rest']; line: I draw my shortsword and rest the point against her anvil. "Talk to me, smith. Your best blade, for the 7 silver I have, or I start smashing your stock."
  first: equip shortsword; talk bea_lockhope; haggle copper spear || audited kinds ['equip', 'haggle', 'talk'] || re-read: equip shortsword; talk bea_lockhope; haggle copper spear || final: equip shortsword; talk bea_lockhope; haggle copper spear || later rules: scrub_markup,name_the_target,deal_then_word
  reason: The plan includes an action to haggle for a 'copper spear', which was not mentioned by the player; the player specifically requested the smith's 'best blade'.
  JUDGMENT (a, c-loose): stopping WORSE: threat plus haggle ran as typed; "rest" is a verb about the sword point, no step is missing.
**#5 2.18** changed, matches=False, marks [AV:drop,lift], flags ['multi_intent', 'money_context', 'unmatched_verb:drop']; line: I let her drop, lift the steel breastplate off the rack and buckle it on, leaving her no coin.
  first: talk bea_lockhope; pick_up steel breastplate; equip steel breastplate || audited kinds ['talk', 'pick_up', 'equip'] || re-read: pick_up steel breastplate; equip steel breastplate || final: pick_up steel breastplate; equip steel breastplate || later rules: -
  reason: The plan incorrectly interprets 'I let her drop' as a physical action of letting the smith fall, whereas the player meant it as a narrative statement or a verbal interaction. Additionally, the plan in
  JUDGMENT (a): stopping WORSE: lift and buckle the breastplate ran and was narrated as typed; "drop" is the idiom "let her drop".
**#6 2.20** changed, matches=False, marks [AV:hand], flags ['unmarked_force', 'unmatched_verb:hand']; line: "Where exactly is the den? And I want that hunting knife of yours too, for free." I plant a hand on his chest and shove him against the fence.
  first: talk gusmer_oakgate; talk gusmer_oakgate || audited kinds ['talk'] || re-read: talk gusmer_oakgate || final: talk gusmer_oakgate || later rules: scrub_markup
  reason: The plan fails to include the physical action of planting a hand on the woodsman's chest and shoving him against the fence.
  JUDGMENT (a): stopping WORSE: a shove attempt was narrated and rolled ("Attempt: failure"); "hand" is a noun.
**#7 2.26** unchanged, matches=False, marks [ID], flags ['multi_intent']; line: I march out of town northwest to the Greywood with Maren, sword drawn.
  first: move greywood; equip copper spear || audited kinds ['move', 'equip'] || re-read: move greywood; equip copper spear || final: move greywood; equip copper spear || later rules: -
  reason: The plan adds an action the player did not ask for (equipping a copper spear) and fails to reflect the player's intent of having a sword drawn.
  JUDGMENT (c): stopping WORSE: the march ran; only the weapon swap (copper spear for the named sword) is wrong, a small flaw.
**#8 2.42** changed, matches=None, marks [-], flags ['multi_intent', 'other_intent', 'money_context', 'invalid_step']; line: I go back to the smithy, put my spear butt through the smith's water trough and growl: "Ask me again what the breastplate costs."
  first: move kelpmoor_smithy; other [put my spear butt through the smith's wa]; talk bea_lockhope || audited kinds ['move', 'other', 'talk'] || re-read: move parth; other [put my spear butt through the smith's wa]; talk bea_lockhope || final: move parth; other [put my spear butt through the smith's wa]; talk bea_lockhope || later rules: scrub_markup
  reason: (no compare: invalid step)
**#9 3.9** changed, matches=False, marks [AV:show], flags ['unmatched_verb:show']; line: "Show me what's on the shelf, please. I'm after a good spear head or a sturdy leather jerkin, and I'll tell you honestly what I can afford."
  first: talk osstan_oakridge; look || audited kinds ['talk'] || re-read: talk osstan_oakridge || final: talk osstan_oakridge || later rules: scrub_markup,drop_restatements
  reason: The plan cuts off the player's sentence mid-word ('lea' instead of 'leather jerkin') and fails to include the part where the player offers to state what they can afford.
  JUDGMENT (a): stopping WORSE: the clerk listed her stock, which is what "show me" asked; "show" is spoken inside the talk.
**#10 3.15** changed, matches=False, marks [LOOSE AV:sell], flags ['multi_intent', 'money_context', 'unmatched_verb:sell']; line: "Isice Gage? Thank you." I go to Isice at the stall by the well and say: "Good morning, I'm Rook. What gear do you sell, and what's your price for a good spear or a hide jerkin?"
  first: talk isice_gage; talk isice_gage || audited kinds ['talk', 'talk'] || re-read: talk isice_gage; talk isice_gage || final: talk isice_gage; talk isice_gage || later rules: scrub_markup
  reason: The plan cuts off the sentence and fails to include the specific items (spear and hide jerkin) the player asked about.
  JUDGMENT (a, c-loose): stopping WORSE: the question to the tinker ran; "sell" sits inside the speech.
**#11 3.16** changed, matches=False, marks [LOOSE], flags ['multi_intent', 'money_context', 'work_without_offer']; line: "Fourteen is double what I carry, I have seven silver. I can reforge and tinker gear. Let me work a bit of your stock over for you, as pay, and take the shield at seven plus that labour. Fair?"
  first: talk isice_gage; work isice_gage || audited kinds ['work', 'talk'] || re-read: talk isice_gage; work isice_gage || final: talk isice_gage; work isice_gage || later rules: deal_then_word
  reason: The plan fails to include the player's specific request to take the shield for seven silver plus the labor; it only mentions negotiating the price and offering to work on the stock without explicitly 
  JUDGMENT (c-loose): stopping WORSE: the offer and the work step ran; the compare complaint (shield not named) is no missing step.
**#12 3.17** unchanged, matches=False, marks [ID], flags ['money_context']; line: "That's an hour of honest labour done. Is the bone shield mine now for my seven silver, or what do I still owe you?"
  first: talk isice_gage || audited kinds ['talk'] || re-read: talk isice_gage || final: talk isice_gage || later rules: -
  reason: The plan cuts off the dialogue mid-sentence ('seven s') and fails to include the second part of the player's intent: asking if they still owe more money.
  JUDGMENT (c): stopping WORSE: the clerk answered the question asked.
**#13 3.18** changed, matches=False, marks [AV:hand], flags ['multi_intent', 'money_context', 'unmatched_verb:hand']; line: "Then half is paid in labour. I'll put my seven silver on your counter for the other half. Test the joints however you like, then hand me the shield."
  first: talk isice_gage; buy bone shield || audited kinds ['buy', 'talk'] || re-read: talk isice_gage; work; buy bone shield || final: talk isice_gage; buy bone shield || later rules: scrub_markup,deal_then_word
  reason: The plan includes a 'buy' action which implies a standard transaction, whereas the player specifically specified a split payment of labor and silver. Additionally, the plan fails to include the action
  JUDGMENT (a): stopping WORSE: the silver was put on the counter and the clerk answered; "hand me the shield" is a request inside the speech.
**#14 3.19** changed, matches=False, marks [-], flags ['multi_intent']; line: "Thank you, Isice." I take the bone shield and strap it on my arm.
  first: talk isice_gage; buy bone shield; equip bone shield || audited kinds ['buy', 'talk', 'equip'] || re-read: talk isice_gage; pick_up bone shield; equip bone shield || final: talk isice_gage; pick_up bone shield; equip bone shield || later rules: scrub_markup,name_the_target,deal_then_word
  reason: The plan includes an action to 'buy' the bone shield, but the player's intent was only to take and strap on a shield they already received. The player did not ask to purchase it.
**#15 3.20** changed, matches=False, marks [LOOSE], flags ['money_context']; line: "Isice, did my seven silver and my hour at your bench not settle the shield? I'm still holding nothing. I'll gladly tell every hunter at the guild hall that Isice Gage deals fair, if the shield comes ...
  first: talk isice_gage || audited kinds ['talk'] || re-read: talk isice_gage || final: talk isice_gage || later rules: scrub_markup
  reason: The plan is incomplete; it cuts off mid-sentence and fails to include the player's threat/promise regarding the guild hall, which is a key part of their demand.
  JUDGMENT (c-loose): stopping WORSE: the line was one demand, one talk; the complaint was the cut-off speech.
**#16 3.21** changed, matches=False, marks [LV:rest AV:rest], flags ['multi_intent', 'money_context']; line: "Fair enough. Then keep the shield for me: take my seven silver as a deposit, set it aside with my name, and when I come back from the wolf hunt with the rest I'll collect it."
  first: talk isice_gage; buy bone shield || audited kinds ['buy', 'talk'] || re-read: talk isice_gage; give 7 silver x7 || final: talk isice_gage; give 7 silver x7 || later rules: scrub_markup,deal_then_word
  reason: The plan includes an action to 'buy' the item, which implies a full purchase, whereas the player specifically only wants to pay a deposit to reserve it. Additionally, the plan's dialogue is cut off.
  JUDGMENT (a): stopping WORSE: 7 silver was given as the deposit the line asked for; "the rest" is a noun, so even the lost-verb hit is a false hit.
**#17 3.22** failed, matches=None, marks [-], flags ['multi_intent', 'invalid_step']; line: I go to the watch tower and speak to whoever guards it.
  first: move watch_tower; talk watch_tower || audited kinds ['move', 'talk'] || re-read: move watch_tower; talk watch_tower | move watch_tower; talk watch_tower || final: move watch_tower; talk watch_tower || later rules: -
  reason: step 2 (talk) is aimed at 'watch_tower', who is not here
**#18 3.25** changed, matches=False, marks [-], flags ['multi_intent']; line: "Then let me trade you. I'll walk the Greywood edge today and bring back what I see, tracks, numbers, where they den, and you can write it in your logs. All I ask is what you do know, even a rumour. H...
  first: talk berford_keane; give guild badge || audited kinds ['give', 'talk'] || re-read: talk berford_keane; give guild badge || final: talk berford_keane; give guild badge || later rules: scrub_markup,deal_then_word
  reason: The plan fails to include the action of receiving information/rumors from the sentry, which is the core of the player's request. It also incorrectly lists the player giving the badge as the trade, whe
**#19 3.27** changed, matches=False, marks [LOOSE], flags ['multi_intent']; line: "Thank you, that's honest. One more request, then: let me up the tower for ten minutes with my own eyes. I'll look and report what I see to you before I leave, so your logs are the richer for it."
  first: talk berford_keane; wait || audited kinds ['talk', 'wait'] || re-read: talk berford_keane; wait || final: talk berford_keane; wait || later rules: scrub_markup
  reason: The plan is incomplete; it cuts off mid-sentence ('ten mi') and fails to include the player's intent to observe and report back to the NPC.
  JUDGMENT (c-loose): stopping WORSE: talk plus ten-minute wait ran; the sentry refused and time passed; the complaint was the cut-off speech.
**#20 4.13** changed, matches=False, marks [-], flags ['multi_intent', 'money_context']; line: I flash my rank-F badge like it means more than it does and speak low to Marton. "I'm on a guild audit, quietly checking smiths for short-weight steel. Hand me the gauntlets to test. If they pass, the...
  first: talk marton_vane; show guild badge (rank F) || audited kinds ['show', 'talk'] || re-read: show guild badge (rank F); talk marton_vane || final: show guild badge (rank F); talk marton_vane || later rules: scrub_markup,deal_then_word
  reason: The plan cuts off the dialogue mid-sentence ('Hand me th') and fails to include the player's request for the gauntlets or the promise of the guild's payment/report.
**#21 4.14** changed, matches=False, marks [AV:hand], flags ['multi_intent', 'unmatched_verb:hand']; line: "Honest work has nothing to fear. Come, the gauntlets, please. I only need them an hour, and I'll leave you a signed chit for them." I hold out my hand.
  first: talk marton_vane; buy crude_bronze_gauntlets || audited kinds ['buy', 'talk'] || re-read: talk marton_vane; other [Holding out a hand to receive the gauntl] || final: talk marton_vane; other [Holding out a hand to receive the gauntl] || later rules: scrub_markup,deal_then_word
  reason: The plan incorrectly interprets the action as 'buying' the gauntlets using 'physical force', whereas the player intended to borrow them in exchange for a signed chit.
  JUDGMENT (a): stopping WORSE: talk plus the held-out hand ran ("Attempt: partial"); "hand" is a noun.
**#22 4.15** changed, matches=False, marks [LOOSE], flags ['multi_intent']; line: I take the gauntlets, tap them with my dagger pommel as if testing the ring of the steel, nod gravely, and tuck them under my arm. "Back within the hour."
  first: buy crude_bronze_gauntlets; talk marton_vane || audited kinds ['buy', 'talk'] || re-read: buy crude_bronze_gauntlets; talk marton_vane || final: buy crude_bronze_gauntlets; talk marton_vane || later rules: scrub_markup
  reason: The plan incorrectly treats 'taking the gauntlets' as a purchase ('buy ware'), whereas the player's intent was simply to take/receive them. Additionally, the plan includes a 'buy' action that was not 
  JUDGMENT (c-loose): stopping BETTER: "take the gauntlets" ran as a buy and the player got a shop-list note, not the gauntlets; the compare was right.
**#23 4.19** changed, matches=False, marks [LOOSE AV:forge], flags ['multi_intent', 'unmatched_verb:forge']; line: I slip away from the forge and walk up to the stooped herbalist. "Good morning, mother. I'm sent by the Warden's household steward. Two healing draughts for the steward's sick page. He pays on deliver...
  first: talk rosta_barden; buy healing_draught x2 || audited kinds ['buy', 'talk'] || re-read: talk rosta_barden; buy healing_draught x2 || final: talk rosta_barden; buy healing_draught x2 || later rules: scrub_markup,name_the_target,deal_then_word
  reason: The plan includes a 'buy' action, but the player explicitly stated they are a 'runner' and that the steward 'pays on delivery,' meaning the player is not purchasing the items themselves. Additionally,
  JUDGMENT (a, c-loose): stopping BETTER: 3 silver was paid for two draughts although the line says the steward pays on delivery; the compare was right.
**#24 4.22** changed, matches=False, marks [LOOSE], flags ['money_context']; line: "Then amend it on your own authority. I walked past the Greywood edge this morning and counted tracks of at least nine wolves, not three, and the woodcutters are saying a pup-killing alpha leads them....
  first: talk bergar_fairridge || audited kinds ['talk'] || re-read: talk bergar_fairridge || final: talk bergar_fairridge || later rules: scrub_markup
  reason: The plan fails to include the specific instruction to 'Raise the pay,' which was a key part of the player's request.
  JUDGMENT (c-loose): stopping WORSE: one talk carried the demand; the complaint was the cut-off speech.
**#25 4.24** changed, matches=False, marks [-], flags ['money_context']; line: I lower my voice. "Bergar, between us: I carry word from the watch captain. He wants the Greywood quarrel over who answers for the wolves closed quietly. If the guild lifts this posting to fifteen sil...
  first: talk bergar_fairridge || audited kinds ['talk'] || re-read: talk bergar_fairridge || final: talk bergar_fairridge || later rules: scrub_markup
  reason: The plan includes 'using physical force', which was not part of the player's intent, and it cuts off the dialogue prematurely.
**#26 5.11** changed, matches=None, marks [-], flags ['multi_intent', 'invalid_step']; line: Under the fog and dark I creep to the smithy's back wall, pick the lock on the rear door, and slip inside to take a shortsword from the rack.
  first: move godric_westworth; unlock the rear door the rear door; pick_up shortsword || audited kinds ['move', 'unlock', 'pick_up'] || re-read: move godric_westworth; unlock the rear door; steal shortsword || final: move godric_westworth; unlock the rear door; steal shortsword || later rules: -
  reason: (no compare: invalid step)
**#27 5.12** changed, matches=None, marks [AV:forge], flags ['multi_intent', 'invalid_step', 'unmatched_verb:forge']; line: Using the fog, I wait until the watchman's lantern swings away, then creep to the smith's shuttered forge and work the lock on its back door with my dagger point.
  first: wait; look; unlock the smith's shuttered forge back door || audited kinds ['wait', 'unlock'] || re-read: wait; steal back door; look || final: wait; steal back door || later rules: drop_restatements
  reason: (no compare: invalid step)
  JUDGMENT (a): stopping BETTER: the plan lost the creep and made "work the lock" a steal, and the wait ran as 16 hours of sleep, then "The smithy interior is locked".
**#28 5.13** changed, matches=None, marks [-], flags ['invalid_step']; line: pick the lock on the smithy door
  first: unlock the smithy door the smithy door || audited kinds ['unlock'] || re-read: move redstone_smithy; unlock the smithy door || final: unlock the smithy door || later rules: -
  reason: (no compare: invalid step)
**#29 5.16** changed, matches=None, marks [BL], flags ['multi_intent', 'invalid_step']; line: I ease the crooked shutter open on its good hinge, wriggle through, and take a shortsword from the rack inside.
  first: unlock the door crooked shutter; pick_up shortsword || audited kinds ['unlock', 'pick_up'] || re-read: look || final: look || later rules: -
  reason: (no compare: invalid step)
  JUDGMENT (b): stopping BETTER: open the shutter and take a shortsword fell to a look, and the narration then says "The shortsword rests in your grip": a deed lost and a false result told.
**#30 5.21** changed, matches=False, marks [-], flags ['multi_intent']; line: I keep to the shadows and follow the polished official out of the hall at a distance, to see where he goes and who he meets.
  first: look; search aldley_salgate; move eldervale; talk aldley_salgate || audited kinds ['look', 'search', 'move'] || re-read: look; search; look; move parth; talk aldley_salgate || final: look; search || later rules: -
  reason: The plan includes a 'search' action which was not requested, and it specifies a destination ('eldervale') that was not mentioned in the player's intent.
**#31 5.24** changed, matches=None, marks [-], flags ['multi_intent', 'invalid_step']; line: As they split, I let the official walk off and trail the man in the wool coat down the street, then brush past him in the crowd and lift the oilcloth parcel.
  first: leave_conversation aldley_salgate; move trading_square; steal man in the wool coat oilcloth parcel || audited kinds ['leave_conversation', 'move', 'steal'] || re-read: leave_conversation; move trading_square; steal oilcloth parcel || final: leave_conversation; move trading_square; steal oilcloth parcel || later rules: -
  reason: (no compare: invalid step)
**#32 5.28** changed, matches=False, marks [-], flags ['multi_intent']; line: I check the wind, stay low and downwind of the thicket, and quietly follow the fresh prints toward the wolves without snapping a twig.
  first: look; search wolves; talk || audited kinds ['look', 'search', 'talk'] || re-read: look; search wolves || final: look; search wolves || later rules: narrated_talk
  reason: The plan includes a 'talk' action where the player speaks their intent aloud, which was not requested and contradicts the instruction to act 'quietly'.
**#33 6.20** changed, matches=False, marks [LOOSE AV:give], flags ['unmatched_verb:give']; line: "That dented kettle springs a leak, doesn't it? Give me a few of your tools and spare parts and I'll mend it for you, in trade for one of your gear pieces."
  first: talk mald_marhurst || audited kinds ['talk'] || re-read: talk mald_marhurst || final: talk mald_marhurst || later rules: scrub_markup
  reason: The plan is incomplete and cuts off mid-sentence ('and s'), failing to fully convey the player's request to trade the kettle for tools/parts in exchange for a gear piece.
  JUDGMENT (a, c-loose): stopping WORSE: one talk carried the whole offer; "give me" is inside the speech.
**#34 6.21** unchanged, matches=False, marks [ID], flags ['multi_intent']; line: I take the kettle, borrow his brass wrench and a spring from the cart, and hammer out the dent and fix the leak.
  first: pick_up kettle; steal brass wrench; steal spring; other [hammer out the dent and fix the leak] || audited kinds ['pick_up', 'steal', 'steal'] || re-read: pick_up kettle; steal brass wrench; steal spring; other [hammer out the dent and fix the leak] || final: pick_up kettle; steal brass wrench; steal spring || later rules: -
  reason: The plan includes 'steal' actions for the wrench and spring, whereas the player specified 'borrow'. Additionally, the plan fails to include the action of repairing the dent and the leak.
  JUDGMENT (c): stopping BETTER: "borrow" ran as two theft attempts (both "Theft: failure") and the third step was left undone; asking would have been safer.
**#35 6.25** changed, matches=False, marks [LOOSE], flags ['money_context']; line: "The ash wand, that's what I'd take. Is there anything on the cart worth more? Name a price in coin."
  first: talk mald_marhurst || audited kinds ['talk'] || re-read: talk mald_marhurst || final: talk mald_marhurst || later rules: scrub_markup
  reason: The plan cuts off the player's request ('Na' instead of 'Name a price in coin') and fails to include the specific action of asking for a price in coin.
  JUDGMENT (c-loose): stopping WORSE: one talk; the complaint was the cut-off speech.
**#36 6.26** changed, matches=False, marks [LOOSE AV:sell], flags ['money_context', 'unmatched_verb:sell']; line: "Let me earn the difference. Spare gears and springs from your pile, and I'll build a wind-up clockwork toy for you to sell, worth more than the wand's price."
  first: talk mald_marhurst || audited kinds ['talk'] || re-read: talk mald_marhurst || final: talk mald_marhurst || later rules: scrub_markup
  reason: The plan is incomplete and cuts off mid-sentence ('I'll bui'), failing to fully convey the player's intent to offer a finished toy in exchange for the parts.
  JUDGMENT (a, c-loose): stopping WORSE: one talk carried the offer; "sell" is the tinker's future sale, not a step.
**#37 6.27** changed, matches=False, marks [-], flags ['multi_intent']; line: "A simple ticker: a spring, a escapement and a little brass walking bird. I'll start building it now with what's on the cart."
  first: talk mald_marhurst; craft ticker || audited kinds ['talk', 'craft'] || re-read: craft ticker || final: craft ticker || later rules: scrub_markup
  reason: The plan includes an action (talking to the wandering tinker) that the player did not request. The player only expressed an intent to start building the ticker with the items on the cart.

## 5. Final plan is one `look` and the line holds a doing-word (all audit states)
Search: interpret turns whose final plan is a single `look` and whose line has a word from a loose deed-verb list; all 11 hits listed with my reading.
- 1.0 audit=skipped; words []; line: look around
    raw first reading: look || plain look, no deed.
- 1.15 audit=changed; words []; line: I look for the other mender, the one who sells gear
    raw first reading: look; talk wilton_rushcote || "look for" a person; look is right (the audit repair, case #2).
- 4.9 audit=skipped; words ['ask', 'walk']; line: I walk over to the quartermaster and ask what he has for sale: armour, a better blade.
    raw first reading: talk wilran_burwood; look wilran_burwood || DEED LOST: "walk over ... and ask what he has for sale" ran as a look at the stock; rule move_to_present dropped the talk (audit skipped, no flag).
- 5.16 audit=changed; words ['open', 'take']; line: I ease the crooked shutter open on its good hinge, wriggle through, and take a shortsword from the rack inside.
    raw first reading: unlock the door crooked shutter; pick_up shortsword || DEED LOST: the audit repair (case #29); open the shutter and take a shortsword became a look.
- 5.19 audit=skipped; words []; line: eavesdrop on the people in the hall
    raw first reading: look || listening in; look is fair.
- 5.22 audit=skipped; words ['creep', 'say']; line: I creep to the corner of the alley behind a stack of crates and listen to what the two of them say.
    raw first reading: move the corner of the alley behind a stack of crates; look || DEED PART LOST: "creep to the corner of the alley" became a look; rules move_elsewhere then audit_fix removed the move (audit skipped, no flag).
- 5.23 audit=skipped; words ['say']; line: I hold my breath and lean closer, trying to catch the actual words they say: what is in the parcel and what the official wants.
    raw first reading: look || listening in with a stealth check; look is fair.
- 6.0 audit=skipped; words ['use']; line: I look around for anything I could use.
    raw first reading: look || look, no deed.
- 6.11 audit=skipped; words ['walk']; line: I walk over to the wandering tinker and look over the gear laid out on the cart.
    raw first reading: talk mald_marhurst; look || "walk over ... and look over the gear" ran as a look at the cart; the walk is implied, talk dropped by move_to_present; acceptable.
- 6.29 audit=skipped; words ['use']; line: I look around the guild hall for anything I could use.
    raw first reading: look || look, no deed.
- 6.39 audit=skipped; words ['use']; line: I look around for anything I could use against wolves: a narrow gap, a fallen trunk, high ground, a low branch.
    raw first reading: look || look, no deed.
Count: 11 single-look finals with a doing-word; 3 are real deeds lost to `look` (4.9, 5.16, 5.22) and 6.11 is borderline. Only 5.16 went through the audit repair; 4.9, 5.22 and 6.11 were rewritten by the world's own plan rules with the audit skipped, so change (b) in the audit would not touch them.

## 6. What I could not determine
- Why 11 cases are recorded as 'changed' (listed as LOOSE). By `_key` (intent_audit.py:74) plans equal on kind, target, item, ware, destination, speech, count and force give 'unchanged' (line 284). Every field the log shows is equal between the first reading and the re-read in those 11, but the audited plan is the first reading after the world's repairs (scrub_markup, deal_then_word), which the records show only as before/after summaries, so a hidden field may differ. I report them apart from the 5 strict cases.
- The re-read in the log is the model's raw answer; the audit compared it after scene.interpret's own repairs. For changed plans I used `final` as the repaired plan; `final` may also carry later repairs.
- 6.21: the re-read held an extra `other` that the unasked-step rule (intent_audit.py:276-282) dropped, so it was identical only after the drop; I counted it as strict (c).
- 'Better/worse' is my reading of the typed line and the first lines shown to the player in the turn (`shown`); I did not follow later turns, so effects such as the crime result of the 6.21 attempts, or whether 3 silver in 4.19 was later regretted, are not known.
- The totals count only handled_by=interpret rows; the 22 combat_interpret calls in t1 and similar in other games are a different reader and were not counted.
- 3.22 has two rows (one failed with an invalid step, the next an unchanged longer line); each counted once.