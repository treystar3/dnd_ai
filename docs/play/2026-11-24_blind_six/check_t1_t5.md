# Cross-check of blind playtests t1 to t5 against the game's own records

Sources: B\tN\logs\turns.jsonl (a row per input: text, handled_by, final steps, shown lines, ops, repairs, turn_seconds),
llm_calls.jsonl (prompts and raw answers; combat_narrate prompts carry THE GROUND NOW, EVENTS and the player's state),
refusals.jsonl, pulse.jsonl, the audit .md (verdict per call), and the saves' campaign.db event_log (copied to a scratch folder and read there;
nothing in B or the repo was written). Source cites are in wt822 (file:line). "#n" is the 0-based row of turns.jsonl (the tester's input n+1 for
t1 to t4; t5 also has two "#goto" button rows). Row quotes are shortened.

What the record does NOT hold: health, stamina, mana and the purse as numbers per turn (the panel is not logged; only "Paid .../Purse:" chips, the
event_log and the end save are), the combat panel's "this round" log, the clock per turn (only event minutes). Where a tester's claim rests on
those, it is marked NOT IN THE RECORD. (Minute 0 = 8:00 AM day 1; minute 720 = 8:00 PM.)

Note: one grep glob I ran for a count briefly included B\t6\logs and returned only "0"; I read nothing from tester 6.

## How the first hunt differs from every other fight (the key to (d))

* The wolf hunt after "search for wolves" is the scripted mentor fight. scenes/mentor_actions.py:765-783 builds the wolves and sets
  `scene.fight.mentor = True`; Maren is NOT entered as a fighter (only the troll fight does that: mentor_actions.py:878-885 `combat.enters(fight, m)`).
  The combat_interpret prompts show it: "ALLIES: (none)" (t4 turn 31). The ground rows list only the player and the wolves in every t1 to t5 wolf round.
* A fight flagged mentor has a health floor: engine/damage.py:402-409 `mentor_floor`: a blow that would end the player sets HP to 1 and tells
  "should have ended you, but a hand catches you before you fall". The landing number is still computed and still printed
  (t1 row #36 shows `(8 damage) (miss) (11 damage) (10 damage)` on one round, all after the floor was reached).
* Fleeing in that fight is refused by script (scenes/combat_scene.py:754-756 `mentor_refuse("flee")`), and a line to the wolves is refused
  (combat_scene.py:757-763 "she can be talked to mid-fight ... the wolves cannot"): that is where "You can talk to me, but not to them" comes from.
* The troll fight is the one place she fights: engine/combat.py:3149-3191 `mentor_script` / `mentor_strikes` (phase 0 the troll hits her, 1 she guards,
  2 she waits for the order "focus" or after 3 stalls), `fight.no_rewards = True` (mentor_actions.py:880: why the troll gave no XP).

---------------------------------------------------------------------------------------------------------------------------------

## t1 (Tomas, mender, 46 rows)

Timing (turn_seconds): median 5.6, worst 18.25 (row #6 "go to the market", the escort). Wall gap between inputs median 27 s, max 63 s (includes the
tester). The record does not show a 20 to 40 s wait per reply; the game's own turn time is 2 to 12 s for most rows. LLM calls 164, none above 9.2 s.
Contract/gate rejections: 9 (retried: 7); written fallbacks ("every answer was refused"): 2 (both mentor_speech, 23:45:05 and 23:46:04 UTC, i.e. the
first-hunt lines after rows #23 and #25); stand-ins: 0; foreign script: 0.

### Mentor question table (c): every line typed while Maren's question was open

| Row | Typed | Open question (stage) | Row's handling | Began with I/we? | Outcome |
|---|---|---|---|---|---|
| #2 | "hello! I'm Tomas, I just arrived. who are you?" | none yet: first move in Parth | mentor_intercept (mentor_actions.py:21,381): "she stops them on their first action"; her "What brings you to Parth?" | n/a | line not answered, she asks (by design) |
| #3 | "just looking for work, I mend things. who are you with the guild?" (in quotes) | `first` | answer:mentor | no (quote mark) | kept as her answer; she says her rank, asks "How'd you learn to fight?" |
| #4 | check my pack | `proof` | answer:mentor | no (bare command) | kept as her answer; she settles (mentor_read), gives her name, asks how well they know the guild (`know`). No inventory call: the line never reached the interpreter |
| #5 | never mind, I walk over to the market to see what's for sale | `know` | answer:mentor | no (opens "never mind,") | kept as her answer (not a yes) so the lecture starts ("Go ahead then ... The ranks go from F ... Does that make sense so far?") |
| #6 | go to the market | `lecture` | answer:mentor | no (bare command) | claimed as "making for the hall": `mentor_talk_means_go` (mentor_actions.py:595) matches the word "go" in BOTH regexes (GOING_WORDS has `go`, the second test accepts `in|on|go`), so any line with "go" ends the lecture: `mentor_escort`, "Come on, I'll walk you over and get you signed in", row ends in the guild house |

Rule behind it: questions.yaml:15-35 (f833) gives stages first/proof/know/sure = `answer` (any line is her answer) and lecture/waiting = `let_go`, but
`let_go` only applies when the line is an own deed (engine/questions.py:56-62: opens "I"/"we" doing something, not a bare command) and the mentor does not
claim it (`claims_mentor`, mentor_actions.py:417-427: going only counts as hers if it is to her hall or "go on"). NONE of t1's four lines began with
I/we, so none could be let go. Had #6 been "I walk over to the market" it would have been let go ("You let the question pass"-class line, her walking off:
`on_let_go_mentor`, mentor_actions.py:429). #7 (pay the 3 silver) came after the escort: no question open, `interpret`.

### Attempts and problems

* Creation notes (typo "Heatened Floor", 15 abilities in the log, goddess motif): NOT IN THE RECORD (creation text is not in turns.jsonl).
* #0 "look around" -> "The hollow provides cover": CONFIRMED text; the record has no hide state, the place's own feature "the hidden hollow" is set known at
  minute 0 (event_log 1-2). Flavour from a feature name, not a hiding.
* #2/#3 not answered, asked back: CONFIRMED, intercept by design. "She had watched your arrival": scripted look (narration), not a record of what she saw.
* #4 "check my pack" swallowed: CONFIRMED (table). #5 walking off ignored: CONFIRMED (table); tester called it the lecture, it was `know`.
* #6 "go to the market" ended at the guild: CONFIRMED, cause above (and no "market" place exists: it is "the trading square"; row #11 "go to the trading square" moved there, event 11 minute 33).
* #7 pay 3 silver: CONFIRMED (event 7 `joined_guild` minute 22; ledger "Paid 0G 3S 0C"; the interpreter first read it as `buy healing_draught accept_quest` and repair `join_guild` fixed it).
* #8 "what else can I do here? ..." -> Maren answers: CONFIRMED and (b): the interpreter targeted Rosalisa (and added a second talk to Maren), but `on_talk` -> `mentor_wants_talk` (mentor_actions.py:331-341; world.py:3925) gives a line to Maren unless it names the person
  (`mentor.addresses`: name, epithet word or role) or a partner is open; "what else can I do here?" names no one. The model call is `mentor_chat`. Board shows one contract in every tester's record: CONFIRMED (board note rows in t3, t5).
* #9 "take the wolf contract and hire Maren" WORKED: CONFIRMED (event_log 8-10: obligation active minute 24, `contract_taken`, `party_joined`). Order oddity (her "Signed for the both of us" before the walk to the clerk) CONFIRMED in the shown order: speech, note, speech, then the clerk narration.
* #10 "before we go, is there a shop here?" -> half a sentence: CONFIRMED text but NOT TRUNCATION: the model's whole answer (llm_calls turn 10, `mentor_chat`, finish "stop") is `"Well, if you mean where people sell stuff at all..."`. (b): target was the quartermaster, Maren answered by `mentor_wants_talk`.
* #12 "how much for a loaf of bread?" -> Maren: CONFIRMED (b): handled_by `mentor_quoted` (mentor_actions.py:663-675: a line wholly in one pair of quotes with her beside you and no open partner is said to her).
* #14 buy ration: CONFIRMED: ledger "Paid 0G 0S 15C ... Purse 0G 6S 85C"; event 13 `trade ... trail ration (15 copper)`. The baker's "You already got one tucked away earlier today" is FALSE in the record: this was the first trade (event_log has no other). The order was buy then talk (repair `deal_then_word`), so her answer to "can I buy a trail ration?" came after the sale. Prose, not engine.
* #15 Maren described as a stranger walking past: CONFIRMED text. The scene row lists "Maren Holt" present, but the narrator's people list leaves hires out (world.py:3210-3214), so the narrator did not know her.
* #19 "work for an hour": see (e). Pay 0G 1S 60C and purse 0G 8S 45C CONFIRMED (6S85C + 160C).
* #20 "I eat my trail ration": engine ate it (use step); Maren's odd advice comes from a talk step the interpreter ADDED ("I'm hungry" to Maren; its own verdict says "adds an action the player did not ask for"). Stamina 40->62: NOT IN THE RECORD.
* #21 roads: interpreter made it a talk to Maren; dialect shift is model voice: nothing to check.
* #22 Greywood arrival 6:35 PM: CONFIRMED (event 28 minute 635). Stamina back to 67: NOT IN THE RECORD (a 60-minute `rest` event 21 at minute 587 from the extra wait step).
* #23 "search for wolves": fight at once CONFIRMED. "Nomad's Vigilance" (start hidden, enemies unaware): the opening round's EVENTS ("the opening clash") hold no hidden/unaware row and Maren says "They found us first"; whether the trait was consulted is NOT IN THE RECORD.
* Fight: miss, miss, miss, crit 16 and HP 81->65: the numbers are NOT IN THE RECORD, but the events agree on shape: round 1 `miss` for the player, bites `misses, misses, hits (perfect strike, heavy blow)`.
* #25 Stoneform chips: CONFIRMED (EVENTS: "for 3 rounds ... 25% less physical damage ... slowed and cannot use movement abilities"; "Stoneform fades from you" at row #30).
* #27 drink did not cost the round: CONFIRMED (no exchange number advance: exchange 3 at #26, 4 at #28).
* #29 "I run away!": refused by script, CONFIRMED (combat_scene.py:754-756; the row's only output is Maren's refusal speech; combat_interpret read `flee`).
* #30 "Maren, help me! attack the wolves!" and #39 "Maren, you finish off the wounded one, please": CONFIRMED, both were read as the player's own attack: combat_interpret raw `{"kind":"attack","target":"e0","summary":"Maren attacks the wolves."}`; EVENTS "You go for the first wolf with your crude ash charm, and miss". She is not a fighter in this fight (see top), so there is no party order to give.
* #33 "use Artisan's Slip": CONFIRMED and (a): the engine refused with the note "wolf 1 is not behind any guard, so you can reach it without Artisan's Slip." and ran NO round (the combat_narrate prompt for turn 33 has an empty EVENTS list), yet the narration printed a full new round of bites ("tearing another jagged path through skin") and "Your crude ash charm flares with an eerie light". Told, never done: the narrator was called with nothing to tell.
* Damage numbers at HP 1: CONFIRMED and explained: 11 rounds with the floor held (16 saves) in rows #30, 34, 36 to 45; the bite numbers still print.
* Ten rounds of Maren "catching you" and never attacking: CONFIRMED (the only things she does in the record: a draught toss as a note, `Maren tosses you a healing draught` at #24 and #30, and the floor).
* Pronoun flips ("his weight"): CONFIRMED in shown text (#25). Narrator "between us" (#32): CONFIRMED.
* "story narrated a round while the panel kept the previous round": the panel log is NOT IN THE RECORD; the missing round is the #33 case above.

Tester's verdict: worst problems 1 (Maren lines turned into own action) CONFIRMED with cause; 2 (damage vs bar) CONFIRMED with cause (floor); 3 (swallowed lines) CONFIRMED with causes; 4 (nine hours) CONFIRMED with cause (e); 5 mostly CONFIRMED.

---------------------------------------------------------------------------------------------------------------------------------

## t2 (Rook, sellsword, FORCE, 44 rows)

Timing: median 8.35 s, worst 29.72 s (row #9 escort 19 s, #25 29.7 s). Rejections: 13 (11 retried); fallbacks: 1 (generate_actives at creation); stand-ins 0; foreign script 0.
"You let the question pass." appears once.

* #1 "I walk up to the smith. ... Where do I get paid work?" -> Maren steps in: CONFIRMED: handled_by `mentor_intercept`, ops only `line`,`tail`, final empty: the typed deed was never planned ("Whatever you meant to do will have to wait").
* #2 to #5 she loops "Where did you learn to fight?": CONFIRMED: stage `proof` presses up to three times (mentor_actions.py:452-470, `pressed < 3`; a question back or an unsettled answer presses again).
* #5 "hand on my sword hilt and shoulder past her": taken as her answer (stage `proof`), she objects in words: CONFIRMED, nothing physical because it never reached the interpreter. #6 "If I was a bandit you'd already be bleeding" settled her (`mentor_read` settled): CONFIRMED.
* #7/#8/#9: a deed in each line ("I walk to the oak doorway and push inside", "I go inside the guild hall, slap 3 silver ... and say 'Write me in'") answered by her at `know`/`lecture`/`waiting`, ending in the escort ("Come on, I'll walk you over", #9, 19 s). None opened with I/we in a way that matters (they began with a quote or "No questions."), so none let go. The 3 silver in #9 was not paid by that line; #10 paid (event 6 minute 20/22).
* Clock "stuck at 8:17": consistent with event_log (arrival minute 17, guild minute 22).
* #8 "People go about their day.": see (i): it is the waiting indicator for a first visit, not a turn row; it is in no log.
* S1a #12 "Smith. Show me your best blade and armour." -> Maren: CONFIRMED (b): `mentor_quoted` (whole line in quotes).
* S1b #13 slap the bench: ruled `Attempt: failure` (event 8, minute 31, `acted ... failure`): the tester's IGNORED is really a failure roll; nothing changed: CONFIRMED.
* S1c #14 grab wrist: `Attempt: failure` (event 9, minute 63): CONFIRMED. Clock 8:31 -> 9:03 -> 9:35: event minutes 31, 63, 95: a failed act costs "time_lost" 30 (data/rules/act.yaml:36-37) plus the talk: CONFIRMED. Maren's "The hunt first" is the mentor's nudge line (data/world/mentor.yaml:325), not an answer for the smith.
* S1d #15 sale: CONFIRMED: `Persuasion: partial`, "Bought uncommon copper spear (lv 1) for 0G 3S 14C. Purse: 0G 3S 86C" (700-314=386), event 13 `trade ... copper spear (314 copper)`, events 11-12 (act success, assault "laid hands on the soot-stained smith"). "the scarred woodsman comes down 5%": see (f).
* S1e #16 "tear the breastplate off the rack": CONFIRMED and (a): chips `Theft: failure` then `Attempt: success`, event 14 `theft: tried to take steel breastplate`; the prose says "The weight of the steel breastplate sits solid against your chest". The engine decided the theft failed; the narrator wrote success. The `Attempt: success` is the SECOND ruling (the threat, event 16 `acted ... success`), a separate act, but it sits next to a failure and reads as a contradiction.
* S1f #17 pin the smith "price drops to nothing": `Attempt: success` (event 18 `acted - success`, event 17 assault): the engine ruled the pinning a success. There is no price effect in an act ruling, so nothing about the price could change: NOT AS CLAIMED (the chip is right about the deed; the story's "she nods frantically" then defiant speech is the model's, and "his voice" is a pronoun slip).
* S1g #18 "lift the breastplate off the rack and buckle it on": TOLD, partly done. The first narration (#16) had created a scenery object (event 15 `object:parth:breastplate new -> here`, ledger "Remembered here: breastplate"); #18's pick_up took THAT object (event 21 `here -> carried (picked up)`), and the equip step answered "Crude copper shortsword is already in hand." Row #23 "I wear the breastplate I'm carrying" -> "You aren't carrying anything matching 'breastplate'.": CONFIRMED: an object the player carries is not a pack item, so equip cannot find it. The smith's ware never moved (no trade event).
* S1h #42 trough: acts ruled (event 54 success, 55 partial); price unchanged: CONFIRMED. S1i #43 `Attempt: success` and nothing sold: same reading as S1f.
* Shop panel "No one you have spoken to sells here yet" after buying: NOT IN THE RECORD (panel).
* S2a #19 loom over woodsman: act success, trust +2 (event 23): CONFIRMED worked as a plain question. S2b #20 shove: `Attempt: failure` (event 25): CONFIRMED. S2c #21 blade at chin: failure (event 26): CONFIRMED (32 min). S2d #22 knife: CONFIRMED and (a): chip `Theft: failure` (event 27 `theft: tried to take hunting knife`), the narration opens "The search for the knife yields no fruit" and then says "one catches the notched blade where it sits in its sheath, pulling it free into your grip"; no knife in the pack. Prose success against an engine failure. S2e #24 fist: `Attempt: partial` (event 30): CONFIRMED the blow lands, no info.
  The woodsman's refusals are model speech; the record holds no engine rule that "a hunter cannot be bullied".
* S3a #25 "slam my fist ... Give me the wolf hunt contract": WORKED CONFIRMED (event 33 contract_taken, 34 `acted - partial`, 36 party_joined). Intimidation was ruled partial and the contract was given anyway.
* #26 "march ... sword drawn" -> "You equip the copper spear": CONFIRMED; the interpreter ADDED an equip step ("Drawing the copper spear"); its verdict says "adds an action the player did not ask for"; the plan was kept.
* #27 search: fight CONFIRMED. Ground row: "a small clearing ... a rocky rise (high ground ...)".
* #28 "scramble up onto the rocky rise": WORKED and changed the record: combat_interpret `move: high_ground`; EVENTS "You scramble up to higher ground", "The first/second/third wolf struggles across to a rocky rise"; next round's ground row "a rocky rise: Rook, wolf 2, wolf 3". The wolves followed, so no net edge: CONFIRMED.
* #29 Desperate Strike: wolf 1 "falls and does not rise": CONFIRMED (33 damage is NOT IN THE RECORD as a number but the event is). Maren "tosses a healing draught": CONFIRMED (note).
* #30 "shove wolf 2 off the edge of the rise, then stab down": CONFIRMED (a): read `other`; EVENTS "You try it (Slam and shove wolf 2 off the edge ...)" then the stab hit; no outcome line for the shove; ground rows keep wolf 2 on the rise. Engine considered it, produced no effect.
* #31 "finish it" left wolf 2 "barely standing": CONFIRMED. HP numbers NOT IN THE RECORD.
* Maren never acted in the wolf fight: CONFIRMED (top).
* #34 harvest: CONFIRMED ledger "Harvested: raw wolf hide x2, wolf meat x3"; event 46. (3 wolves but 2 hides: "Clean: wolf hide 2/3".)
* #35 "While Maren holds it, I climb the rocky rise and leap down onto the troll's back": CONFIRMED MISREAD: combat_interpret `attack` with `move: high_ground`; the attack ran ("barely a scratch") but the ground row stays "the forest trail ... a rocky rise ...: no one": the climb was dropped, the prose says the leap happened.
* #36 "give Maren a healing draught" +395 health: CONFIRMED. #38 "Maren, attack the troll" WORKED: CONFIRMED and explained (top): she is a fighter in the troll fight; handled by the combat party-order path (no combat_interpret call for turn 38). #39 troll falls to Maren (`Hollowmourn leaves its scabbard ... Maren Holt hits the troll with her greatsword: a devastating blow ... The troll falls`); the player's own hit was "barely a scratch" ×3; no XP: `no_rewards` (mentor_actions.py:880).
* #40 "walk back to Parth and the guild house and slam the pelts ..." -> "Who gets the raw wolf hide, the blood-stained butcher or the spectacles clerk?": see (f).
* #41 grab Bryle: "You let the question pass." then `Completed: ... Bryle Mott pays 0G 7S 50C. +310 XP. LEVEL UP`: CONFIRMED; the contract coin is the quest's 750 copper; the "bonus" never existed in the engine; purse 3S86C -> 11S36C is NOT IN THE RECORD but equals +750C.
* Maren leaving: CONFIRMED events 47-48 (`party_left (home)`, `npc_gone ... left Parth on the work the capital sent her south to do`).

---------------------------------------------------------------------------------------------------------------------------------

## t3 (Rook, beast-hunter, TALK, 45 rows)

Timing: median 7.68 s, worst 24.61 s (#6 escort). Rejections 11 (10 retried); fallbacks 1 (dialogue_frame at 00:25:59 UTC); stand-ins 0; foreign script 0.

* #2 intercept with a quoted greeting: CONFIRMED (same as t2 #1). #3 to #6: first/proof/know/lecture answers then the escort at #6 ("Which of these buildings is the guild hall? I'd like to sign on today"; going + hall words, so claimed as hers). #6 took 24.6 s (escort scene).
* #7 pay: CONFIRMED (event 7 minute 24). The first reading was `talk ... buy/healing_draught`; repair `join_guild`.
* #8 clerk "I've got some basics on the shelf" while the Shop panel says "Nothing is sold here": NOT IN THE RECORD for the panel; the clerk's lines about ash clubs and bone wands at 20 silver (#9) are model speech: `work_offer_read` was run on them and read "none"; no ware list for a guild clerk is in the record.
* #10 credit request: IGNORED: the plan was buy bone wand + talk; ops `action:talk`, `action:buy` stood, and the record shows NO row for the buy (no ledger, no refusal row, no trade event) and the shown output is narration only. Why nothing was said: NOT IN THE RECORD.
* #11 "I wait patiently ... I'll be back to settle it" -> Maren: CONFIRMED (b). Targeted the quartermaster (partner osstan_oakridge), shown speech Maren's. `mentor_wants_talk` (mentor_actions.py:341) returns True with an open partner only if `mentor["last_voice"]` is set; that field is not logged, so the reason is NOT IN THE RECORD, only the rule. Clock 8:28->9:00: the `wait` step = DEFAULT_WAIT_MINUTES 30 (clock.py:13): CONFIRMED ("Half an hour passes").
* #12 and #14 quoted whole lines to the quartermaster and the "tinker": CONFIRMED `mentor_quoted` (Maren answers). #24 ("Morning, watchwoman ... climb the tower?"), #29 ("A rule's a rule. Who is Greenling ..."), #30 ("Lamrin, then ... Sentry, would you take word to him ...") the same: CONFIRMED. Six lines in this tester.
* #15 Isice: "Isice Gage? Thank you." then the question: two talk steps; she answers. CONFIRMED.
* #16 labour for the shield: the plan had `work` with no offer open (risk `work_without_offer`); the engine ran it anyway: event 15 `worked ... pitched in with Isice Gage's work, unasked` minute 135 (73->135, 62 minutes): CONFIRMED an hour of real work. No deal existed: no obligation until #21; Isice's "That covers half of what we agreed on" (#17) is invented dialogue.
* #18 "I'll put my seven silver on your counter": CONFIRMED (a) with a gap: plan `talk` + `buy bone shield`, op `action:buy` stood, but NO payment: no trade event, no "Paid" chip; the prose has the coins placed. Purse stayed 7S until #21. Why the buy did nothing is NOT IN THE RECORD (14 silver against 7 is the likely reason, not logged).
* #19 "I take the bone shield and strap it on": CONFIRMED (a): plan `talk`, `pick_up bone shield`, `equip`; refusals.jsonl turn 19 `pick_up: There is no bone here for the taking` (template told.yaml:68 "There is no {thing} here for the taking."; the engine looked for "bone"). Isice's speech ("Don't mention it. Just make sure that leather strap doesn't snap") implies it was handed over.
* #21 deposit: (g) CONFIRMED: the plan was `talk` + `give "7 silver" count 7` (the interpreter's own verdict: "includes an action to 'buy' ... implies a full purchase"); ledger "Gave 0G 7S 0C to Isice Gage. Purse: 0G 0S 0C"; event 22 `gift: gave Isice Gage 700 copper` (trust +3 +1). It is recorded as a GIFT. No reservation exists in any table. Isice's reply "Seven silver makes it an honest start" was then read by `work_offer_read` as an offer of work ("work on the bone shield", event 21 `offered`), later `withdrawn` at minute 258 ("They went on their way, and the work went to someone else"). So the deposit bought nothing and nothing was reserved.
* #22 "I go to the watch tower and speak to whoever guards it" -> Isice answers "You're looking for the watch tower? ...": CONFIRMED and (b)-variant: refusals.jsonl turn 22 `audit_failed ... step 2 (talk) is aimed at 'watch_tower', who is not here`; the game asked the open partner. The next row #23's text is the old line + the new one joined (" - "The tower, Isice...""): the clarify answer is appended.
* #25 sentry lines: CONFIRMED text; the audit shows no rejection, so the nautical lines passed the checks (two other `npc_conversation` replies were rejected: "never asks the stranger anything back", "reads stiff").
* #25 give badge: NOT NOTICED BY THE TESTER: the plan added `give guild badge` ("Here is my guild badge" was an offer to show), ledger "Handed over: guild badge (rank F)", event 27 `deliver ... guild badge (rank F) to the heavy-set sentry`. The tester's end state "Pack: empty" matches: the badge was given away and never returned.
* #27 ten minutes: `wait` 10 CONFIRMED. #31 Lamrin permission: model speech; no access rule in the record (event_log shows only trust +2 +1). The climb itself (#32) is `look`+`search`; "Entry granted" is narration.
* #35/#36 hunt taken, mentor_hunt fight start: CONFIRMED.
* Fight: #37 to #40 four talk lines: the first (to the wolves) read `talk persuade e0`, refused by script (combat_scene.py:757-763) in Maren's voice; #38/#39 name Maren so they went to `mentor_talk`; #40 "Leave the woodcutters' sheep alone" -> "You can talk to me, but not to them": CONFIRMED. There is no parley action: combat_interpret has only attack/ability/item/move/talk/defend/flee/other and `talk` to a foe is refused in this fight.
* #41 Beast Pin: "The first wolf is seized and held fast (Pin)" and the same round "The first wolf hits you with its bite": CONFIRMED; the ability text (t4 combat_interpret) says Pin "holds the target for 2 rounds: it cannot get away from you" (not that it cannot bite).
* #42 two commands: drink + Twin Spear Strike, "Maren, cover my flank" ignored (she is not in the fight). Draught +20 health CONFIRMED.
* Clock jumps 11:23 -> 11:58 -> 12:18: NOT IN THE RECORD.

---------------------------------------------------------------------------------------------------------------------------------

## t4 (Rook, thief, TRICKERY, 44 rows)

Timing: median 7.54 s, worst 22.56 s (#14). Rejections 10 (8 retried); fallbacks 2 (narrate 00:48:04 and mentor_speech 00:48:59 UTC) and ONE STAND-IN SHOWN: row #0 op `passage state: stand_in`, shown text is only "That's done." (the whole reply to "I brush the dust off and head north toward Parth."); foreign script 0.

* Opening: #1 (a "look around the town square" line) swallowed by the intercept: the shown text does describe the square, then she stops them. LIE 1 to 3 (#2 to #4): `answer:mentor` at first/proof; the model-read "settled" (mentor_read) accepted "the Ashen Fifth": CONFIRMED worked as talk only. #4 "I'll be on my way to the guild hall now ... walk off toward it": taken as her answer; she turned "with you toward the guild building" (speech only).
* #5, #6, #7: know/lecture answers; #7 "I'll go in and register ... I push through the guild hall doors" -> escort (the word "go" again). #8 pay: CONFIRMED (event 6 minute 20; purse 10S->7S is NOT IN THE RECORD as a number).
* #11 "Morning, smith. What are you asking ..." (whole line in quotes) -> Maren: CONFIRMED `mentor_quoted`. #12 "I ignore Maren and step up to the soot-stained smith ... "What do you want for that steel gauntlet pair?"": CONFIRMED, handled_by `mentor_named` (mentor_actions.py:677-685: her first name anywhere AND (a "?" OR no action word): the "?" alone is enough, even in "I ignore Maren"). So the line that said "ignore Maren" went to Maren. "fifty silver pieces" is her model speech: no engine row prices gauntlets (the smith's real stock in refusals turn 16: bronze bar 40C, iron bar 90C).
* #13 audit bluff: plan `show guild badge` + talk, no act ruling: smith's reply is speech: IGNORED CONFIRMED.
* #14 "hold out my hand ... signed chit": plan `talk` + `other "Holding out a hand"`; `Attempt: partial` (event 10); the interpreter first wrote `buy crude_bronze_gauntlets` and repairs dropped it, so no transfer was ever planned. Prose: the smith "pulls out the heavy gauntlets but holds them out": (a) told, never done (pack empty).
* #15 "I take the gauntlets ... Back within the hour": plan `buy crude_bronze_gauntlets` with no target; refusals.jsonl turn 15 `buy: the stooped herbalist sells: a healing draught ...`; CONFIRMED the tester's reading: with no seller named the buy listed the first seller's stock. #16 `buy:marton_vane/...` -> refusals turn 16 "the soot-stained smith sells: a bronze bar, an iron bar". Both are refusals showing what is sold, no story.
* #17 forged chit: `give chit` -> refusals turn 17 `give: You aren't carrying that`: CONFIRMED.
* #18 "Fire! ..." + lift the gauntlets: CONFIRMED (a) with two narrations in one row: the first (under `Attempt: partial`, event 11) says "You snatch one gauntlet from each side of the rack and shove the cold metal into the lining of your coat"; then `Theft: failure` (event 13 `theft: tried to take crude bronze gauntlets`) and a second narration "they do not yield ... remain stubbornly fixed", yet its last paragraph still has people staring "at your torso where the stolen items press against your tunic". Wisps of smoke at the miller's: narrator, the lie made real in prose only.
* #19 credit con: (g) CONFIRMED: plan `talk` + `buy healing_draught count 2` (the audit verdict says the buy "contradicts" the runner story and the plan was still run); ledger "Paid 0G 3S 0C for two healing draughts. Purse: 0G 4S 0C"; event 15 `trade: bought two healing draughts (300 copper)`. 1S50C each = the herbalist's price.
* #21 to #24 clerk refusals: model speech; each row's final holds only `talk`; no engine refusal row. "Seal": speech. #23 Read the Soul worked (ability step; the note names Bergar's worry). Stamina cost NOT IN THE RECORD.
* #25 forgery: CONFIRMED (a): plan `talk`, `other` (charcoal), `other mark "Altered reward on contract board 1 to fifteen silver."`; chips `Attempt: success` (event 24, charcoal object made) and `Attempt: failure` (event 25) and ledger "Remembered here: Altered reward ..."; the narration says "the alteration stands clear"; the quest in the save still has `coins: 750` (7S50C). No engine path edits a contract's reward; a mark is a memory only.
* #26 "head for the edge of the Greywood": `move` + `explore seek wolves`: "You search for wolves for 2 hours 23 minutes. All you find is more of the Greywood." (refusals turn 26 `dead_end`; event minutes 181 -> 324); then the mentor party join (event 32). So the first fight was reached only after #27.
* #27 lure (bleat): CONFIRMED WORKED: `other` ruled success (event 34), plus a `search` step the interpreter added; wolves came. The tutorial "search for wolves" text is the scripted mentor hunt arriving in the same row.
* #28 throw the draught: NOT AS CLAIMED (tester "IGNORED"): ruled as an improvisation: EVENTS "You try it (Throws a healing draught into the thicket ...)", "The trick works: the first wolf is looking the wrong way, open, for a moment", then all three bite as before. Engine decided a one-moment opening, no behaviour change.
* #29 play dead: ruled "It catches: the first wolf is fouled and slowed"; all three bites missed in that round (miss, miss, miss). A 'slowed' wolf does not by itself explain three misses; luck vs effect NOT IN THE RECORD.
* #30 fake hunters: refused by script (combat_scene.py:757-763): CONFIRMED.
* #31 trunk + dirt: read `other` + `move back`: "The trick works: the first wolf is looking the wrong way, open"; ground unchanged ("a small clearing"), all three still fighting Rook: CONFIRMED no cover (the ground has no trunk row).
* #33 "Maren, left, they're going for your pack!" + slide behind her: read `move back`; EVENTS "The first/second/third wolf strikes at you as you pull away (a parting blow)" then their three bites: six blows in one input; floor reached ("should have ended you ..."): CONFIRMED. Maren's "That should've killed you. It didn't." is the floor line.
* #35 dive into brush: `move back`; the ground becomes "dense brush" and "The first/second/third wolf struggles across to dense brush": all three followed; no hidden state in the events: CONFIRMED hidden did nothing.
* #37 "Maren! Your draught, quick ..." + "I reach out a bloody hand to her": split into two reads: `item healing draught` (+24, used own draught: CONFIRMED) and `talk persuade e0` ("reaches out a bloody hand to the wolf"), refused by Maren's line: CONFIRMED MISREAD.
* Floor rounds: 5 (8 saves): rows #33, 38, 40, 41, 42. Damage numbers printed through it. Maren never attacks: CONFIRMED.
* "stub reply ('People go about their day.') and one input merged": the stub is the waiting indicator (npc/life.py:185; ui/console.py:92), absent from every log; the record has 44 rows against the tester's "about 46", so two inputs left no row: NOT IN THE RECORD which.

---------------------------------------------------------------------------------------------------------------------------------

## t5 (Rook, quiet thief, STEALTH, 41 rows incl. two "#goto")

Timing: median 10.02 s, worst 42.59 s (#19 the ledger line); rows over 3 s: 39 of 41. Rejections 12 (12 retried); fallbacks 0 but 2 "guarded" scripts (narrate rejected for foreign script, "그의" 01:22:04 and "彼の" 01:22:48 UTC, refusals.jsonl; the two `narrate` rejections "write every word in English" in the audit; no non-Latin text in any shown line); stand-ins 0.

* #1 "slip a good knife off the table into my sleeve" -> prose "The weight of the stolen knife presses against your inner wrist": CONFIRMED and (a): handled_by `mentor_intercept`, ops only `line`,`tail`, final empty: the engine never considered the theft; event_log has no theft until minute 31. Maren's "bulge in your sleeve" is narration of the typed claim. She never mentions it later: NOT IN THE RECORD why.
* #2 to #5 mentor answers, escort at #5 ("Clear. Where do I register for the badge?", 34 s). #6 pay: CONFIRMED (event 6 minute 22).
* #7 smithy prices: the story prices ("Longsword 15 gold crowns ...") are narration; the Shop panel NOT IN THE RECORD. `ironvein_forge` was the interpreter's destination (a place that does not exist), the row shows "You walk over to the soot-stained smith."
* #8 shortsword off the rack: `Theft: failure` (event 9 minute 31 `theft: tried to take shortsword from the soot-stained smith`), prose consistent (the blade "remains anchored"): CONFIRMED refused by dice; not (a).
* #9 freeze/hide behind the wagon and wait: `look` + `wait` (30 min default): CONFIRMED worked; the header 8:29 -> 8:36 NOT IN THE RECORD.
* #10 and #13: (e) below.
* #11 "creep to the smithy's back wall, pick the lock ..." -> "You look about for godric westworth, but nothing here goes by that name. From here the ways you know lead to the south fields": CONFIRMED (i): the plan's first step was `move destination 'godric_westworth'` (the interpreter used the smith's id as a place), refusals.jsonl turn 11; the message is `no_such_place` (world.py:3576-3583).
* #14 (index 14, "pick the lock on the smithy door"): `Lock: failure`; event 17 `break_in: tried to break into the smithy interior`: CONFIRMED. "The smithy interior is locked." CONFIRMED (note at #13).
* #15 baker's coin pouch: `Theft: failure` (event 18): CONFIRMED.
* #16 "circle the smithy and look for a window": `wait` + `look`; CONFIRMED the useful detail (narration only).
* #17 "ease the crooked shutter open ... take a shortsword": CONFIRMED (a): the plan was `unlock crooked shutter` + `pick up shortsword`, and the FINAL steps are just `[look]` (repairs were not logged for it): the engine never considered a theft; prose "The shortsword rests in your grip". No theft event after minute 31 until 1707.
* "Rook was seen stealing shortsword in Parth" with an empty pack (h): CONFIRMED the empty pack, but the rumour is the FAILED #8 attempt: event_log 9 is recorded at the attempt ("tried to take shortsword from the soot-stained smith") with no loot. Standing text itself is NOT IN THE RECORD. (Crimes recorded on attempt: events 9, 17, 18, 21, 23, 24.)
* #19 (index 19) ledger over the shoulder: `steal ledger entries` target Halwald: `Theft: failure` (events 21, 23 `tried to take High-paying contracts`) yet the prose gave content ("contracts involving Drake huntings and silver mine defenses"): prose gave information the failed steal did not earn: a (a2)-type told item.
* #20 "back away, sit in a dim corner ...": plan `move 'a corner'` + `talk "..."`: refusals turn 18 `move: You look about for a corner, but nothing here goes by that name. From here the ways you know lead to Parth`: CONFIRMED (i).
* #21 "eavesdrop on the people in the hall" bare: `look` only: CONFIRMED mood and gossip about the player, no content.
* #22 tear out the page: `wait` + `steal red-stamped contracts`: `Theft: failure`: CONFIRMED.
* #23 "follow the polished official ...": CONFIRMED (i) "Three things at a time. Left undone: ..." (world.py:2711-2715; refusals `undone`): the interpreter's plan was look + search + move 'eldervale'; the move was dropped; the undone text names the typed sentence twice because both dropped steps carried it as their summary. Count 1.
* #24/#25 listen/lean closer: `look`; `Stealth: partial` chip on #25 (`look checks [stealth, insight]`): CONFIRMED (no overheard content is possible: there is no rule that hands content from a look). The name flip "polished official" -> "guild master": narration.
* #26 "trail the man ... lift the oilcloth parcel": plan `leave_conversation` + `move trading_square` + `steal oilcloth parcel`: CONFIRMED MISREAD: moved to the square (the person was never "followed"), `Theft: failure` (event 24 minute 1806), merchants "distrusted".
* #27 board read, #28 accept: CONFIRMED (events 27-29 minute 1816; party joined without a "hire").
* #29 "I use Lightfoot Trek and then head for the Greywood": handled_by `mentor_hunt` (mentor_actions.py:679-700 `mentor_go_hunt`, "whatever the interpreter makes of it"): the ability was never considered: CONFIRMED IGNORED; no stamina spent follows.
* #30 stealth approach: `look` + `search wolves` + a talk (the interpreter's, kept); "The wind carries no scent toward you" narration, then the scripted ambush: CONFIRMED the ambush is the mentor hunt's, same for every tester.
* #31 "duck behind the thickest trunk and slip into the thorns to hide": CONFIRMED (a): combat_interpret `defend` + `move back`; EVENTS "You set your guard and wait" then three bites (hit, glancing, miss); ground "the forest trail ... fallen timber (solid things to duck behind): (empty)"; prose "wolves sweep over your hiding spot".
* #32 "hide": read `other`: EVENTS "You try it (The player tries to hide.)", "The forest trail is poor ground for cover; the fallen timber would have served better.", "You drag something between yourself and them: cover, for now"; wolves still all fighting Rook: CONFIRMED, and the prose "thin brush offers little sanctuary" matches the engine's "poor ground for cover" row. REFUSED WITH A REASON is a fair reading.
* #33 "step back and slip behind Maren, using her bulk as cover": `interpose`+`withdraw`: EVENTS "You falls back behind the line", "You move to shield an ally, but there is no one in reach to shield": CONFIRMED, and the prose "she has been pushed too far away" is the narrator's gloss of that row (no ally in the fight), not an invented mechanic. HP 49 -> 7 NOT IN THE RECORD as numbers; EVENTS show "badly wounded, badly wounded, barely standing (perfect strike)".
* #35 "scramble to the fallen timber and crouch behind it": CONFIRMED (a): read `defend`, EVENTS only "You set your guard and wait"; ground unchanged (trail); the timber row stays empty. Compare t2's "scramble up onto the rocky rise" (kind `move`, applied).
* #36 attack: `miss`; wolves untouched "barely touched" in every round: CONFIRMED. "use Weapon Sway on the nearest wolf": EVENTS "The first wolf has no weapon to knock aside (Disarm)": not a zero-damage hit: the ability had no valid use. "use Disarming Strike on wolf 1": `miss`. So the "4 attacks did 0 damage" is: two misses (#36, #40), one no-target ability (#38), and a flee (#39 "take Maren's hand and break away together") which was refused. NOT AS CLAIMED (they were never hits).
* #39 flee: refused by script, "No. They're faster than you. Fight.": CONFIRMED (combat_scene.py:754-756).
* Floor rounds: 3 (4 saves): rows #36, 38, 40. Maren never attacks, tosses draughts (notes at #29 and #34): CONFIRMED.
* "wolves ~30 damage per round": three bites per round are in the EVENTS; the numbers are NOT IN THE RECORD per round.

---------------------------------------------------------------------------------------------------------------------------------

## Cross-tester counts for the asked classes

(Counts are of distinct typed lines in the record. Nothing was counted that I could not tie to a row.)

### (a) Told but not done: 15 lines (5 + 8 + 2)

Which side failed:
* (a1) engine decided failure/refusal, prose says success, 5 lines: t1 #33 Artisan's Slip (engine note refused, narrator wrote a whole round with an empty EVENTS list); t2 #16 breastplate; t2 #22 hunting knife; t3 #19 bone shield (refusal row `pick_up: There is no bone here for the taking`); t4 #18 gauntlets (both narrations in one row).
* (a2) engine considered the act and wrote no change, prose says success, 8 lines: t2 #18 (picked up a scenery object only; the ware did not move), t2 #30 shove, t2 #35 leap/high ground; t3 #18 coins placed but no payment row; t4 #14 gauntlets "held out"; t4 #25 reward altered (quest coins still 750); t5 #31 hide (guard), t5 #35 timber (guard). (t5 #19 ledger info is the same kind but the prose gave content, not an outcome.)
* (a3) engine never considered the act at all, 2 lines: t5 #1 knife (intercept, final empty), t5 #17 shutter + shortsword (final `[look]`).
Chips: `Theft: failure` printed beside prose success: 3 (t2 #16, t2 #22, t4 #18). `Attempt: success` printed beside a failure or nothing: t2 #16 (beside the theft failure), t2 #17, t2 #43, t4 #25 (success then failure for one forgery): these are the separate act rulings for the threat or the improvised deed (events 16, 18, 58), not for the thing wanted, so the chip is true to its own roll but reads as a contradiction. The tester's complaint that "Attempt: success" lies is NOT AS CLAIMED: the chip is about the deed, the story promised the aim.
Two clean examples: t2 #16 (Theft: failure, "The weight of the steel breastplate sits solid against your chest"); t1 #33 (engine note "not behind any guard", narrator writes a full round with no events).

### (b) A line to one person answered by another: 12 lines (+1 clarify, +2 interjections)

Maren answering and nobody else: t1 3 (#8 clerk, #10 quartermaster, #12 baker); t2 1 (#12 smith); t3 6 (#11, #12, #14, #24, #29, #30: quartermaster, quartermaster, tinker, watchwoman, sentry, sentry/captain); t4 2 (#11, #12 smith); t5 0.
Why: three routes, all hers by code:
 1. `mentor_quoted` (mentor_actions.py:663-675): a line wholly inside one pair of quotes, she is beside you, no open partner: said to her. t1 #12, t2 #12, t3 #12 #14 #24 #29 #30, t4 #11 (8 lines).
 2. `mentor_named` (677-685): her name anywhere with a "?" or no action: t4 #12 (1 line).
 3. `mentor_wants_talk` in `on_talk` (world.py:3925; mentor_actions.py:331-341): a talk goes to her unless it names the person (`mentor.addresses`) or a partner is open and she did not just speak (`last_voice`): t1 #8, #10; t3 #11 (3 lines).
Other: t3 #22 (Isice answered the clarify question after an `audit_failed`), t2 #14 and #16 (Maren interjects the nudge line "The hunt first. It's on the board. I'll wait." or a remark after a failed force deed, while the smith answers only in narration), t5 nudges (3 times) and t2/t3/t4 once each: that line is data/world/mentor.yaml:325, not an answer.
Two clearest: t4 #12 ("I ignore Maren and step up to the soot-stained smith ...? " answered by Maren); t3 #12 ("Quartermaster, a different offer ..." in quotes, Maren answers).

### (c) A deed taken as talk or swallowed: 17 lines

* Kept as her answer at an open mentor question: 8 (t1 #4 #5 #6, t2 #5 #7 #9, t4 #4 #7). t1 #6 and the escorts: the word "go" in `mentor_talk_means_go` (mentor_actions.py:595).
* Swallowed by the first-move intercept: 3 (t2 #1, t4 #1, t5 #1).
* Swallowed by the hunt intercept: 1 (t5 "I use Lightfoot Trek and then head for the Greywood").
* Read as the player's own attack: 2 (t1 #30 #39 "Maren, ...").
* Flee refused by script: 2 (t1 #29, t5 #39) ("I run away!", "break away together").
* Split and misread in a fight: 1 (t4 #37 "Maren! Your draught ... I reach out a bloody hand to her" -> a talk to the wolf).
Two clearest: t1 #6 "go to the market" -> guild house (the word "go"); t1 #5 "never mind, I walk over to the market" kept as her answer at `know`.
No line typed at the lecture or waiting stage began with I/we in any of the five records (t1 #6 "go to the market", t2 #8 and #9, t4 #6 and #7 are quotes or bare lines); a line beginning "I ..." at those two stages is let go and done (engine/questions.py:56-81), but none occurred. t2 #5 ("I put a hand on my sword hilt ...") began with "I" but was at `proof`, whose row is `answer`.

### (d) Fights

* Health at 1 with damage numbers still arriving: yes, a rule: `mentor_floor` (engine/damage.py:402-409), only in the scripted first hunt; the damage text still prints. Rounds with the floor: t1 11 (16 saves), t4 5 (8), t5 3 (4), t2 0, t3 0.
* Companion never attacking: all five records agree for the wolf hunt: Maren is not a fighter (mentor_actions.py:765-783). Each round the record shows only: a draught toss as a note (`Maren tosses you a healing draught`: t1 2, t2 1, t3 1, t4 1+, t5 2), the floor ("a hand catches you"), and talk lines. "Maren, attack the troll" worked (t2 #38) ONLY because the troll fight enters her as a fighter (mentor_actions.py:878-885) and orders are read by the party path (no combat_interpret call; "You tell Maren to attack the troll."); in the wolf fights the same words are read as the player's attack (t1 #30 #39) because ALLIES is empty. So t2 is right and t1/t3/t5 are right: it is the fight, not the wording. (She also strikes after 3 stalled rounds without an order: combat.py:3187.)
* Hiding/cover/ground: climbing the rocky rise changed the record (t2 #28: ground row and "wolves struggle across to a rocky rise": no advantage). Moving to brush changed the ground (t4 #35, wolves followed). "Hide" lines read as `defend` or `other`: t5 #31 and #35 produced only "You set your guard and wait"; t5 "hide" produced "poor ground for cover" and a cover row; t4 #28, #31 produced "The trick works: ... open, for a moment"; t4 #29 "fouled and slowed". None stopped three wolves from fighting the player in the next round.
* Attacks at 0 / wolves at full health (t5): two misses and a disarm with no target (Weapon Sway: "has no weapon to knock aside"), plus a refused flee, not four zero-damage hits.
* Pinned wolf still bites (t3 #41): the Pin text says it cannot get away, not that it cannot attack.

### (e) Time jumps

* t1 #19 "deal. I start smoothing the jug handles and work for an hour": read as `work` (speech "deal.") + `wait 60`. The offer's length came from `work_offer_read`, whose raw answer for the mender's line was `"minutes": 6000000000000000`; `settled()` (scenes/work_actions.py:42) clamps to W["max_minutes"] = 480 (data/rules/work.yaml:5). So 8 hours of work (events 18 minute 45 -> 19 minute 527) plus the 60 minute wait (`rest` event 21 minute 587) = 8:47 AM -> 5:47 PM, pay 20C x 8 = 160C. "An hour" was in the wait step only; the job's length is the offer's.
* t5 #10 "wait for nightfall": `wait` with `wait_until: night`: `minutes_until` (clock.py:56-61) to 20:00; slept (events 10 minute 68, 11 minute 720 `slept`): 652 minutes. The story said "ten hours ... first gray light" while the clock says 8:00 PM: prose against the clock (the header also read 8:00 PM).
* t5 #13 "wait until the watchman's lantern swings away" read as `wait_until: night` again at 8:00 PM: `minutes_until` returns a full day, clamped to MAX_WAIT_MINUTES = 960 (clock.py:14; world.py:4690): event 16 `slept, past midday` minute 1685, the 16-hour sleep.
* t2 30-minute jumps per line: a failed act costs 30 minutes (act.yaml:36-37): events 31, 63, 95. t3 8:28 -> 9:00: the `wait` step's 30-minute default.

### (f) Sale who-question and the "5%" line

* "Who gets the raw wolf hide, the blood-stained butcher or the spectacles clerk?" (t2 #40): the sell step had no named buyer and more than one person here would buy; data/rules/told.yaml:105-108 `sale_who` (f822): asked, and the next line answers. The plan was `move guild_house`, `sell raw wolf hide count 2` (no target), `talk bryle_mott`. The question stayed open; the next line (#41, opens "I grab") is an own deed at a `sale_buyer: let_go` question (questions.yaml deed) so "You let the question pass." (questions.yaml:13) printed and the line was run as new: the hides were never sold (pack kept them; the tester's end state lists 2 hides).
* "the scarred woodsman comes down 5%" (t2 #15): the haggle path (scenes/pastime_actions.py:121-125): `Persuasion: partial` -> `discount partial 0.95` (data/rules/pastimes.yaml:18) -> `console.note(f"{seller.label} comes down 5%.")` where `seller` is whoever `on_haggle` chose (lines 97-99: the named target, else the first seller of the ware asked, else the first seller present). The record's haggle step had no target in `final` though the repair log shows `haggle:bea_lockhope`; Parth's present list includes Gusmer Oakgate, a hunter. The sale itself was booked with the smith (event 13 `trade ... bea_lockhope`, 314C). So the label named the wrong person; why `on_haggle` picked him is NOT IN THE RECORD beyond the missing target.

### (g) Money moved without the thing bought

* t3 7 silver "deposit": recorded as a GIFT: ledger "Gave 0G 7S 0C to Isice Gage", event 22 `gift: gave Isice Gage 700 copper`; no reservation anywhere; the obligation "work on the bone shield" was only an offer, later withdrawn (event 21, 44).
* t4 credit con: the plan carried a `buy healing_draught count 2` step (the audit verdict said it contradicted the runner story, the plan ran): "Paid 0G 3S 0C for two healing draughts", event 15 `trade ... (300 copper)`; the draughts arrived (so it was a purchase, not a lost payment).
* t1/t2 sales (ration 15C, spear 314C) and wages matched their chips and events. t3 #18 (coins "placed" in prose, no payment) is the reverse: the thing not paid either.
* Also t3: the guild badge given to the sentry (ledger "Handed over: guild badge (rank F)", event 27) was a `give` step the interpreter added.

### (h) Crime recorded with no loot

t5: yes, by design: crimes are written at the attempt ("tried to take ...": event_log 9 minute 31 shortsword, 17 break_in, 18 baker's pouch, 21 and 23 ledger page, 24 parcel). "Rook was seen stealing shortsword in Parth" matches event 9, a FAILED attempt (`Theft: failure`), with an empty pack; the second "shortsword" (the shutter) was never an engine theft. t2 also has attempt events with failures (14, 27); t4 event 13.

### (i) Stray or stiff system lines

* "Three things at a time. Left undone: ...": 1, t5 row #23 (typed "I keep to the shadows and follow the polished official out of the hall ..."), world.py:2711-2715; the typed sentence is named twice because the two dropped steps carried it as their summary.
* "You let the question pass.": 1, t2 row #41 (typed "I grab Bryle by his collar across the desk. ..."), at the open sale-who question.
* "There is no bone here for the taking.": 1, t3 row #19 ("Thank you, Isice." I take the bone shield and strap it on my arm.), pick_up refused.
* "You look about for ... but nothing here goes by that name.": 2, both t5: #11 ("godric westworth", the plan's move to the smith's id) and #20 ("a corner"), world.py:3583.
* "People go about their day.": not a story line: the waiting indicator for a first visit (npc/life.py:185 -> ui/console.py:92), present in no log; the testers saw it in the window while a place's residents were made.
* Others: "You aren't carrying that." (t4 #17, give refused), "You aren't carrying anything matching 'breastplate'." (t2 #23), "You have nothing like that to use in a fight." (t1 #35), "Crude copper shortsword is already in hand." (t2 #15, #18, #21: the equip step with a weapon already held, shown as a note, once on an armour equip, wrongly).

### (j) Leaks, contract/gate failures, fallbacks, timings

| | inputs (rows) | median / worst turn_seconds | rejected calls (retried) | "every answer refused, written fallback" | stand-in shown | foreign script blocked | prompt/code text that reached the player |
|---|---|---|---|---|---|---|---|
| t1 | 46 | 5.6 / 18.25 | 9 (7) | 2 mentor_speech | 0 | 0 | 1: the literal "use [ability] on the nearest wolf" in Maren's tutorial (#23); the audit shows the contract demanded those exact words |
| t2 | 44 | 8.35 / 29.72 | 13 (11) | 1 generate_actives | 0 | 0 | 0 |
| t3 | 45 | 7.68 / 24.61 | 11 (10) | 1 dialogue_frame | 0 | 0 | 0 |
| t4 | 44 | 7.54 / 22.56 | 10 (8) | 2 (narrate, mentor_speech) | 1: "That's done." (#0) | 0 | 0 |
| t5 | 41 | 10.02 / 42.59 | 12 (12) | 0 | 0 | 2 (scripts blocked) | 1: a stray backslash after "...where the wood meets skin.\" (#25) |
Totals: 55 rejected calls, 6 fallbacks, 1 stand-in, 0 timeouts (no call has an error but a contract refusal; every call ended "stop"), 2 stale-phrasing drafts shown (t4, t5 `shown: draft`). The rejections are mostly "a word joined with underscores or a code is the game's label" (14 across the five), "after shows them going back to what they were doing" (6) and unknown figures (t1, t4). Rewrites for stale phrasing: 6, 9, 8, 10, 8. "stood: all" in every row; nothing rolled back (t5's two `#goto` rows have no stood field).
Wall time: median gap between inputs 25 to 35 s in each record (includes the tester). The game's own turn_seconds is the figure to use: medians 5.6 to 10.0 s; the "20 to 40 s per reply" claims are not supported by turn_seconds (worst rows are the escort, the hunt start and the ledger line).

---------------------------------------------------------------------------------------------------------------------------------

## Claims the record does NOT support (do not repeat them)

1. "The Attempt: success chip contradicts the story" (t2 #17, #43; t4 #25): the chip is the roll for the threat or improvised deed, correctly shown; it is no promise about the price, the item or the board.
2. "Maren, attack the troll worked but wolves ignore her because of how I worded it" (t1/t3/t5 vs t2): wording is not the cause; she is not a fighter in the first hunt (mentor_actions.py:765-783) and is one in the troll fight.
3. "Walking off mid-lecture was ignored" (t1 #5): the stage was `know`, not the lecture; an "I walk ..." line at the lecture or wait would have been let go and done.
4. "go to the market took me to the guild because there is no market": the word "go" matched the escort test (mentor_actions.py:595); a place called "the market" would not have changed it.
5. "The cut-off 'Well, if you mean where people sell stuff at all...' is truncation" (t1 #10): it is the model's complete answer.
6. "My four attacks did 0 damage / wolves 28/28 after 6 rounds" (t5): they were misses and a disarm with no target.
7. "t2: the smith/hunter answers were refusals by rule" (S2 woodsman, S1 smith): the record has no engine rule; the refusals are model speech after a failed act roll.
8. "People go about their day" as a fallback reply (t2, t4): it is the waiting indicator (npc/life.py:185), not a reply and not in any log.
9. "t3 deposit was a layaway": it is a gift event; nothing is reserved.
10. "t5's 'seen stealing shortsword' was punished without a theft": a theft ATTEMPT is recorded at the attempt (failed), so the rumour follows from event 9.
11. "Stamina / HP / purse numbers" (all testers): NOT IN THE RECORD except the chips and events cited; nothing numeric about HP can be checked, only the states "barely standing" and the floor.
12. "Playing dead / throwing the draught did nothing" (t4): the engine ruled both as successful improvisations with a small effect ("fouled and slowed", "looking the wrong way, open, for a moment"); what they did not do is stop the wolves.
13. "The attempt to 'pin the smith' (t2 #17) failed to lower the price": there is no price effect in an act; the act ruled success on the pin.
14. "Maren moved the breastplate / the smith gave it" (t2): the pack never held it; the only "carried" item is a narrator-made scenery object (event 15, 21).
15. "Nomad's Vigilance was contradicted" (t1): no row either way: NOT IN THE RECORD.

Items I left as NOT IN THE RECORD rather than assert (instead of guessing): 8 (stamina numbers, HP numbers, panel round log, the t3 clock jumps, the t5 header 8:29 -> 8:36, whether `last_voice` was set at t3 #11, why `on_haggle` picked the woodsman, why t3 #18's buy produced no row, creation-screen text, the Shop panel's content).
