# Maren on the final game code

All eight routes finished with Maren there at pay. Readers gave the new departures **4.56 out of 5**, a gain of **1.77** over their own reading of the earlier games. That clears four and misses the required two-point gain. One game fell below five personal lines. The original targets stand.

## Two fresh readings per game

Three new AI readers each received a shuffled set of anonymous transcripts. As in the [archived comparison](ARCHIVE.md), two read each game. We mixed the eight Windows games with the same twelve earlier games. We removed titles, timings, fight pane, quit and end state. Each reader had all numbered player lines and a selection of speech, actions and notes, with a complete anonymous transcript available. They did not get the code, the key, the design, the targets or another reader's judgments. Early endings were rated on the relationship up to that point.

The [40 assessments](live_readings.json) record the quotes specific to this player, memories, rating and reason, confusion and lessons. All 544 quoted fragments occur in the cited turns. Whether a line is personal is a judgment. Quotation checks establish what was said, not how to score it. We averaged each pair of judgments, then gave every game equal weight. Reader letters are local to this round.

| Game | Code | Personal lines | Sorry to see her go |
|---|---|---:|---:|
| Curious mage | NSQF | 14, 9 | 5, 5 |
| Gruff ranger | FUYL | 10, 13 | 3, 4 |
| Warm warrior | BBFL | 16, 14 | 5, 5 |
| Joking bard | GTSM | 22, 19 | 5, 5 |
| Terse priest | KRVJ | 8, 6 | 4, 5 |
| Warm monk | EHYJ | 15, 10 | 5, 5 |
| Warrior 11 | LXDR | 13, 11 | 5, 4 |
| Silent warrior | FZHH | 5, 4 | 4, 4 |
| **Earlier mean** | **12 games** | **2.75** | **2.79** |
| **Windows mean** | **8 games** | **11.81** | **4.56** |

The unrounded departure means were 67/24 and 73/16. The six temper and class pairs also present in the earlier `b1` set gained 1.92. Both comparisons fall short of two. All three readers individually measured gains below two. Different readers gave those same earlier games 2.46 in the archived round. Subtracting that older score from the current 4.56 would falsely award a pass. Routes, lengths, players and hardware also differ. These are observations on the transcripts, with no claim of a controlled effect or a human playtest.

Both readers gave at least four in seven games. Both found at least five personal lines in seven. Six cleared both by both readings. The ranger wanted space and scored 3.5 despite 11.5 personal lines. The silent warrior averaged 4.5 lines. The difference there was whether “That's one down, and it was well done” counted. Both readers missed her anyway.

The mage's readers remembered a promised story about the sword and the follow-up about a map. One reader wanted to wear the bard's hat through the door to see her face. The priest said only “food” and both readers noticed she remembered it. Both warm players told her they would miss her. The replies about the weather and the road made readers doubt she had heard them.

Readers described finding work, searching for wolves, opening with a strong move, guarding against a pack, skinning the kills and giving a draught without losing an attack. Some lessons come from the game's notes. These readings cannot separate what a player learned from Maren herself from what they learned by watching the bot and reading the controls.

## What we ran

Codex ran the supplied `route2.py` and `serve_game2.py` on Windows at 04580715. All eight started fresh. The game code and data match 44eadc0e. The server used local Gemma 4 12B, build bb722270, on one RTX 4070 Ti SUPER. It ran one game at a time from 20:08 to 21:24 Pacific on 26 December 2026 and closed afterwards. No rental or owner's game was used.

Each link in the table below includes all the bot inputs, displayed text and the final state from the bridge. Count `>` lines from one. The [turn index](turns.json) gives the input number, seconds, reused engine counter, action, repair where applicable, operations, voice results and failed or retried calls. [Thirty selected turns](examples.json) include raw drafts beside the facts sent to the voice and the text the game displayed. The local evidence folder `2026-12-26_maren_mentor` also has the exact prompts, drafts, timings, private saves, scripts and anonymous packets. Only the route texts and selected diagnostic records travel with this handoff.

| Player and seed | Inputs | Paid | First return next morning | Cold mug | Last day begins | Letter found and read again |
|---|---:|---:|---|---:|---:|---|
| [Curious mage 32](../plays_final/curious_mage.md) | 95 | 43 | 52, map | 60 | 81 | 93, 95 |
| [Gruff ranger 34](../plays_final/gruff_ranger.md) | 84 | 35 | 43, already inside | 77 | 70 | 82, 84 |
| [Warm warrior 31](../plays_final/warm_warrior.md) | 84 | 41 | 54, coat | Never | 74 | 82, 84 |
| [Joking bard 33](../plays_final/joker_bard.md) | 90 | 41 | 54, hat | Never | 80 | 88, 90 |
| [Terse priest 35](../plays_final/terse_priest.md) | 86 | 36 | 49, food | 67 | 72 | 84, 86 |
| [Warm monk 36](../plays_final/warm_monk.md) | 88 | 37 | 50, coat | 81 | 74 | 86, 88 |
| [Warrior 11](../plays_final/hand_warrior.md) | 87 | 39 | 47, boots | 68 | 73 | 85, 87 |
| [Silent warrior 61](../plays_final/ignore_warrior.md) | 63 | 27 | 34, mug | 34 | 54 | 61, 63 |

Numbers after the input count are turns. All eight ran the bot, including warrior 11, whose lines are based on the earlier hand-played route. It can read hidden state and knows the guild house, the search, the opening time, how to return and when Maren leaves. It can miss an answer or move on after a question. The readings cannot establish unaided discovery or affection among human players.

All eight met Maren, heard the mistake and the work offer, took the hunt, reached pay with her and found a letter after she left. She never promised to fight the wolves in the passages checked. The six explicit draught transfers all credited Maren. Both fights without a signal ended without a signal. Nobody died or got stuck in the hunt. The scripts could proceed past unrelated refusals. We found no action consumed as the answer to one of Maren's questions. The opposite did happen. An answer intended for her reached another person.

I opened an independent copy of each final database through `CampaignSession.open`. Location, rank, quests, level, health, coins, deaths, inventory, mentor state, her departure, trust, recorded words and gifts agreed with the bridge. All eight had one carving and one letter. The monk kept a fox and the rest badgers. I compared the saved letter text with the delivery and the final reading, normalising whitespace. All 16 comparisons matched. [Reopen results](reopened.json) include the letter digests and the matching page numbers. These checks cover the final state. They cannot establish recovery at every possible interruption.

## The first morning and the last evening

The 09:05 returns on day three were earlier by the clock than payment the previous day. All seven actual arrivals triggered a scene. [The day counter](../../../engine/mentor.py#L81) uses the calendar. [The picker](../../../npc/unasked.py#L64) takes the first eligible row Maren has yet to say. [Her table](../../../data/world/mentor.yaml#L352) puts the final day, the story of Ansa, Wilf's reply and the purchase question above the cold mug. The purchase question won six times and the cold mug once. Three more players got the cold mug later but before the farewell. Two never got it. Two heard it after the farewell.

The inn was closed to the ranger at T37. The ranger slept in the guild house. T43 became a look around in the same room. The first re-entry, at 21:05 on day three, selected Ansa's story. At T70 the ranger heard the last-day speech and received Dov's mug. At T77 Maren offered last night's cold mug. The monk had the same order at T74 and T81. The day threshold stays true and there is no condition excluding the earlier scene once the farewell has played. The ranger's last-day speech also omitted the requested word “hot”.

In both cases a separate problem made the second visit possible. Of 66 “I sleep until morning” inputs, 26 produced a plan including a purchase. Eight times the game noticed the existing room, charged nothing and allowed sleep. In the other 18, the audit stopped a plan to buy and then wait. The game asked for clarification, with no second charge. The bot continued as though morning had come and walked back in the evening. I used the clock on the page to count actual mornings.

## When a farewell loses its gesture

All eight games had the last-day scene. Seven players said something then. There was no invitation to meet at the gate. At [warrior 11 T74](../plays_final/hand_warrior.md) “Good luck out there” reached Maren. She was correctly told she would leave alone, and could show her feeling by seeing to a pack strap. Both drafts had her tighten a loose strap. The transfer check flagged “strap, true” as an unapproved gift. The game stripped the action. The entire answer on screen was “Keep the door barred.”

The same thing happened to “Fine. Go.” at ranger T71 and “bye” at priest T73. The ranger got a claim about the next contract although none was assigned. The priest got advice to keep a mace sharp. The three gestures occurred only in rejected text. The common path runs from `npc/voiced.py` lines 384 to 397 to `npc/unasked.py` lines 273 to 281. The latter keeps the spoken words when the check rejects the action. A count of written fallbacks alone would miss this loss.

## How long it took

There were 677 timed inputs, excluding startup and quit. The median was 6.0 seconds, the 95th percentile 15.3 and the longest 33.4. The 101 inputs with a direct Maren reply had a median of 7.3 seconds, a 95th percentile of 12.7 and a maximum of 13.7. Percentiles use the nearest rank. No input took a minute. These measurements do not establish performance on the minimum RTX 3060.

| What was displayed | From the first attempt | From the second |
|---|---:|---:|
| Maren's unsolicited passages | 101 | 39 |
| Her replies, free or with fixed words | 83 | 18 |
| Letters | 7 | 1 |

The 249 results include no written substitutes. No turn reported a rollback or stand-in. One extra writing attempt failed. At silent warrior T18 the game kept the first answer after both gateway attempts at the rewrite failed. Across all tasks the gateway logged 92 failed calls and 90 retries. Those are distinct from asking the model to rewrite an accepted passage. The table records which passage supplied the words, even if the game stripped a gesture.

## What reached the player

Turn numbers count the player's inputs from one. A repeated game counter after a clarification does not reset the count. These are live outcomes on the final game code.

### The bard lost money before any wolves were found

At [bard T10](../plays_final/joker_bard.md) the player said “Bet you five silver I get more wolves than you.” The interpreter selected talk with Maren. Its summary contained “a wager”. That phrase in the summary matched `GAMBLE` in `scenes/plan_repairs.py` lines 85 to 86. The player's words did not match. `talk_to_deed` at lines 236 to 254 changed talk into an immediate game of chance. The turn log records the repair, a skipped audit and the committed gamble. With the same input and target, changing only “a wager” to “a bet” in that summary left the action as talk in a separate replay of the repair.

`scenes/pastime_actions.py` lines 57 to 98 settled a throw with the named bystander. The stake was capped at half the seven silver purse by `data/rules/pastimes.yaml`. The ledger showed 3 silver 50 copper lost and 3 silver 50 copper left. The passage request included the exact loss, the summary of a future challenge and the player's five silver offer. The narrator first slid coins towards the player, then had Maren take five silver. The false charge starts in the repair. The settlement supplies a different game and the narration compounds it with the wrong amount. There was no refused draft here.

### The wrong listener can lose a memory

In [mage T34](../plays_final/curious_mage.md), the engine let the player enter after hours. The arrival request described a clerk's desk, omitted the clerk from those present and gave no closing time. The narrator seated a clerk there anyway. Maren's own event had the closed desk fact and said “The clerk's home.” The closed desk rule held at T36.

Maren asked what she should tell her brother. T35 was “Ask him if he ever checks your sums.” The reader had Maren as partner, last speaker and author of the previous question. It chose the dwarf. The talk committed with him. He replied about his own maths and the reopened save held only the map answer. This is an interpretation error. The listener was already wrong by the time anyone wrote the reply.

In [warrior T34 and T35](../plays_final/warm_warrior.md) the same hand-in was read as talk with the absent clerk. The engine walked the player back into town. It then read “Will you be here tomorrow?” as talk with Maren and walked the player back into the hall. The absent-person rule in `scenes/audit_actions.py` lines 151 to 163 and `scenes/world.py` lines 5249 to 5263 used up the question on the walk. The player saw “You walk over to Maren Holt.” No Maren reply was requested. The failed hand-in interpretation led to movement, which then prevented a correctly addressed question from reaching her.

In [monk T30 and T31](../plays_final/warm_monk.md), another person answered the after-hours hand-in. That person was the current partner for “Will you be here tomorrow?” There was no name in the line. The bot meant Maren but the listener was ambiguous. The same bot introduced Wren as Rook at T2. The game retained the name given aloud and used it in the letter.

### What she knows and what she says

- [Warrior T29 and T30](../plays_final/warm_warrior.md). After a rest the story gave Maren “When we found her”. [Priest T26](../plays_final/terse_priest.md) also had “We found her”. Her record says others found Ansa. The fire request said Ansa was found and omitted who found her. The next question went to Maren and the voice request now explicitly said Ansa came up to Maren's shoulder and Maren was absent when she died. “She stood a head taller than me” reached the player. The first problem starts with missing context, the second is narration against accurate facts.
- [Mage T30](../plays_final/curious_mage.md), [warrior T29](../plays_final/warm_warrior.md), [bard T29](../plays_final/joker_bard.md), [monk T25](../plays_final/warm_monk.md) and [warrior 11 T27](../plays_final/hand_warrior.md). The fire event gives Ansa's name and then “that is why she said that yours was for drinking” in `data/world/mentor.yaml` line 321. The first-person fallback assigns that advice to Maren. The generated lines switched back to “she”, including “she told you” in the monk's game. The ambiguous handoff survived the checks. The player can hear that a dead teacher advised them.
- [Mage T43](../plays_final/curious_mage.md), [silent warrior T27](../plays_final/ignore_warrior.md), [bard T41](../plays_final/joker_bard.md) and [warrior 11 T39](../plays_final/hand_warrior.md). The game paid each player and put the correct carving in Key Items. Maren was told she had worked on it since they met. The player heard “since we left the capital”, “since we left the wood”, “since we left the wolf” or “since we left the trailhead”. The first invents a shared trip. Each moves the start of the carving. All four were displayed.
- [Warrior T3](../plays_final/warm_warrior.md) and [monk T3](../plays_final/warm_monk.md). Both “What should I do first?” questions reached Maren. Both first drafts and the facts for both voice calls named the guild house. Both answers pointed to the granary and badge without using the guild house name. The monk also heard “You're carrying a blade”. The voice request gave no weapon and the reopened character wore rawhide hand wraps.
- [Ranger T2 to T10](../plays_final/gruff_ranger.md). “Leave me alone” received “Fair enough.” Then “I don't need help” got “I'm not offering help, I'm giving you a direction.” The voice had the fact that she did not mind and could go back to watching the carts. After the hunt was taken, “Stop following me” was correctly understood as talk to Maren. The hunt rule still keeps her alongside. The voice was told she could be quiet and answered “The wolves find the ones who walk alone.” The game kept offering lessons.

### The wood still changed hands in the telling

[Warrior 11 T48](../plays_final/hand_warrior.md) was “Morning. Any carts?” Maren was present, current and last listener. The reader selected her and she answered. The plain reply was about turnips. It also proposed a new answer of “No boots yet.” to her previous question about buying boots. The player had said nothing of the kind. The save contains the plan to buy boots and no answer about having bought them.

In the voice request “Just now: carving a bit of kindling” came in Maren's description before the facts about the player. The carts fact was correct. The first passage said “You're carving that wood fine.” No carving action had occurred. The earlier wrong listener did not recur here. The misplaced action did, despite moving the fact earlier in the request.

At T55 the saved wording “Tell him thanks for lending you out” was supplied as the player's message for Wilf. The voice turned it around and said “He's also asking me to tell him thanks for lending you out.” Both [warrior T55](../plays_final/warm_warrior.md) and [monk T51](../plays_final/warm_monk.md) got a living brother in answer to “How is your brother?” The archived claim that he was dead did not recur.

### What the player could do

- [Silent warrior T2](../plays_final/ignore_warrior.md). “I walk on without answering her” became `leave_conversation`. The player saw “You step away from Maren Holt.” Joining the guild still worked. At T14 to T18, five attacks played five rounds. After two full rounds holding the troll beyond the second round, Maren ended the fifth without a signal. No order loop.
- [Priest T24](../plays_final/terse_priest.md). “now” was understood as talk to Maren. The first reply marked the priest clear. The engine advanced the round, she answered “Now.” and struck. At T7 “food” had produced a request to be given some, although Maren had asked about the player's first purchase. The voice had a fact about her appetite. The save still kept the answer and she asked about buying food at T49.
- [Mage T2](../plays_final/curious_mage.md). A draft identifying her as Maren Holt again failed the repetition check. The gateway got a new answer. Only that answer was shown. The passage log counted it as first. The draft is not a second greeting on the page.

### Why the silent player's fight was hard to read

Both readers flagged T18. The player attacked the troll. The combat request said the attack missed, Maren shoved the player clear, then Maren hit the troll. The narrator omitted the hit marker `[h2]`. Replaying `seat_missing` in `scenes/combat_scene.py` lines 72 to 102 with that passage put it after the shove. The sentence naming Maren shared one word with the hit description. The sentence about her sword shared none. The player saw “(1870 damage)” beside the shove and could read it as damage to themselves. The engine hit the troll.

The same turn said “I'm resting an hour by the fire. You're doing the same.” The point in `data/world/mentor.yaml` line 293 directs that wording. It is a speech event. It neither commits a rest nor prevents the player leaving. The next input took the player straight back to Parth from 18:02 to 18:32. The ranger at T24 heard a similar promise before walking away. This is a conflict between the point supplied and the freedom the engine preserves.

At silent warrior T61 and ranger T82, the letter included “You did not need me for one of them.” That exact ambiguity is in the row for no draught handed back and no rescues in `data/world/mentor.yaml` line 781. Readers wondered whether they got credit for one wolf or all three.
