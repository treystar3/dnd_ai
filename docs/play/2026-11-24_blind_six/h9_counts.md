# h9: goods and coin on the line's own words, before and as built (f845)

Doc 46 row H9, and part 3 of H7 as the owner approved it (the audit's "no" stands on a repeated plan that takes the player's coin or
another's goods). One script, run on the tree before the build and on the tree as built (scratchpad f845_run/evidence.py; its two
printouts evidence_before.txt and evidence_after.txt): the six blind plays' records (t1 to t6, logs/turns.jsonl), the corpus
(data/replay/interp_cases.yaml) and the goldens' typed lines. Judgments are mine.

## A. Coin handed over with nothing to book it against

| where | line | before | as built |
|---|---|---|---|
| 3.21 | "Fair enough. Then keep the shield for me: take my seven silver as a deposit, set it aside with my name, and when I come back from the wolf hunt with the rest I'll collect it." | booked as a gift of seven silver, the seller's trust raised | asked "Pay Isice Gage 7 silver for what?" (or the second wording), nothing moved |

The only such coin in the six games. Right: the game has no deposit, and the line never called it a gift. The plan that reaches the
coin is now the second reading through the world's repairs (D below): give first, then the talk; the question ends the line, so the
talk after it is not said that turn.

The corpus, each coin give run by the real handler on the interpreter bench's scene (the same before and after):
- a_silver_for_his_trouble_is_a_gift, a_coin_gift_with_no_target_goes_to_the_one_named ("I hand the guard a silver for his trouble"):
  a gift at once, both times ("for his trouble" is a gift word, as it was in the old list).
- bribe_read_as_talk_and_a_give_is_one_give ("to look the other way"): the bribe's road, both times.
- coins_in_the_tithe_box_are_give, a_pray_repeating_the_give_is_dropped: the tithe box's road, both times (not this road).
- a_tip_pressed_into_the_landladys_hand_is_a_gift_not_a_room, a_tip_said_not_to_be_a_room_is_still_a_gift: the ware's road (the line
  names "room", a ware of the innkeeper's, which is read before any gift word), both times. Seen and left: not this row's (f834's
  own cases; the corpus expects only the kind).
- a_copper_flipped_to_a_companion_goes_to_the_companion: a companion's road (give_to_hire), not this one.

The goldens: no give, show or haggle step in stub_short, stub_party or stub_fight.

## B. A give of a key item

| where | line | before | as built |
|---|---|---|---|
| 3.25 | "... All I ask is what you do know, even a rumour. Here is my guild badge." | given: "Handed over: guild badge (rank F)." | shown, still held |

Right: "Here is my guild badge" holds out a credential; nothing in the line parts with it ("let me trade you" trades a report for a
rumour). The corpus gives no key item (its two key-item cases are read as show); the goldens give none.

## C. Every haggle

- **2.15** "I draw my shortsword and rest the point against her anvil. 'Talk to me, smith. Your best blade, for the 7 silver I have,
  or I start smashing your stock.'" Named coming down: the scarred woodsman (the hunter). Sold: the smith (the copper spear is her
  stock). The branch: the step reached on_haggle with no target, because the audit's changed plan was the reader's raw second
  reading, which never passed name_the_target (the repairs had aimed it at bea_lockhope); on_haggle's list of sellers is everyone
  with listed wares or stock, in the order they stand, and the hunter (stock: hide) stands first; the copper spear is gear from the
  smith's stock, which on_haggle's ware test (ware_asked over the listed wares) never finds; so its third fallback, `sellers[0]`, named
  the hunter. on_buy then chose apart: no listed ware matched, so buy_from_stock bought the stock piece from whoever holds it, the
  smith, whatever the target. As built (D below) the repeat is read like for like and runs the repaired plan, haggle aimed at
  bea_lockhope, so this line now names the smith and buys from her. Round two builds the class (F below): one choice of
  seller for the haggle and the purchase, and with it the raw reading (no target) names the smith too.
- Corpus bargaining_is_haggle_not_talk and beating_down_a_price_is_haggle: the step names its seller (s1, i1), so both choices agree.

Round two, item 3 of the brief (a quest's item handed to the one the quest names is the delivery, with any verb of giving): no line
in the six games, the corpus or the goldens hands a delivery's item to its recipient, so nothing here moves by it.

## D. The audit's 31 "no"s and 7 invalid steps, through audit_plan with the recorded answers

Each line staged on the bench's scene (its place, its people by id and role, Maren where she stood), the first reading through the
world's real repairs, the meaning and compare answered as recorded, the reader's recorded second readings handed to the scene's own
asker (as built: through the repairs). 38 lines.

| | before (as recorded) | as built |
|---|---|---|
| asked to put it another way, the "no" standing on a repeat that takes coin or goods | 0 | 3: **4.15** gauntlets (buy), **4.19** draughts (buy), **6.21** wrench and spring (steal) |
| a repeat that runs, recorded `repeated` | (5 called unchanged, the rest changed) | 16: 1.10, 1.20, 2.15, 2.26, 3.9, 3.15, 3.16, 3.17, 3.20, 3.25, 3.27, 4.13, 4.22, 6.20, 6.25, 6.26 |
| failed as before | 5.16 (f843), 3.22 | the same |

The three asked: right, the three the h7 count judged better stopped. The record says `failed`, reason "the audit's no stands: the
compare said no and the second reading repeated the first, a plan that takes coin or goods (buy)" (or steal); the clarify call is
asked on the audit_unsure road's own sentence.

The sixteen repeats run the repaired plan. Where that differs from what ran before, it is the repairs kept: 2.15 (haggle aimed at the
smith, deal first), 3.16 (work before the talk, f417), 3.25 (badge before the talk, then shown by B), 4.13 (show before the talk),
3.9, 3.15, 3.20, 3.27, 4.22, 6.20, 6.25, 6.26 (the quoted speech's stop trimmed by scrub_markup, as the first reading had it). 3.9,
3.25 and 4.13 were not in the h7 count's sixteen: their second reading repeats the first only once both pass the repairs (3.9's
first reading held a look the repairs drop). Right in each: the steps are the line's, as before.

Two more differ:
- **3.18** "Then half is paid in labour. I'll put my seven silver on your counter...": recorded changed, talk then buy; as built
  `unchanged`, buy then talk. The second reading added a work step, dropped as the audit's own (f707), and what is left is the first
  reading as repaired, deal first. Not a repeat by the rule (the second reading said more), so the buy runs as it did. Right by the
  h7 count's judgment ("the silver was put on the counter").
- **3.21** the deposit: give then talk (was talk then give), and the give is asked (A).

Staging only, the same before and after: 2.42 fails on the bench (the smith is found at the smithy by the place's people, which the
bench has no world for; f843's replay met the same).

## E. The six corpus cases move_elsewhere makes a look, replayed as the audit's second reading

A first reading of `other` (no look), the compare saying no, and the case's own reading as the second:

| case | before | as built |
|---|---|---|
| our_rooms_at_the_inn_is_not_a_journey | changed, a move to "our rooms" | changed, the look |
| upstairs_read_as_a_move_is_look | changed, a move | changed, the look |
| going_up_to_the_room_is_still_a_look | changed, a move | changed, the look |
| turning_in_said_in_the_walk_is_a_look | changed, a move | changed, the look |
| upstairs_to_sleep_said_only_in_the_line_is_a_look | changed, a move | changed, the look |
| sitting_by_the_fire_is_a_look | changed, a move | changed, the look |

None is stopped by f843's lone-look rule: a look only the world's repairs made of the second reading is the world's own road, as for a
first reading. Before, the raw move ran.

## Nothing right turned wrong

Every difference above is one the row intends (A, B, D's three, the repairs kept) or a repair kept that the first reading already had.

## F. Round two: one seller for the haggle and the purchase (seller_of)

Every buy and haggle step that ran in the six games (the turn rows' `final`), as built in round two:

| where | step | target | before | round two |
|---|---|---|---|---|
| 1.14 | buy trail ration | the baker (sells it) | the baker | the same |
| 2.15 | haggle copper spear | none (raw second reading) or the smith (repaired) | named the hunter, sold by the smith | the smith, both |
| 3.10 | buy bone wand | none | whoever lists or holds it, first standing | the same road (nothing named) |
| 3.18 | buy bone shield | none | whoever lists or holds it, first standing | the same road (nothing named) |
| 4.15 | buy gauntlets | none | the smith | asked to put it another way (D) |
| 4.16 | buy gauntlets | the smith (holds them) | the smith | the same |
| 4.19 | buy healing draughts | none | the herbalist | asked to put it another way (D) |

No step in the six games names a person who sells other things while someone else sells the ware, so the one rule round two picks
for that case (refused with what the named person sells, before any roll) changes no recorded line. The goldens replay with every
input matched and the fight fixtures are unmoved.

## G. Round two: the audit's "no" standing on a repeated purchase or theft, with the real compare

Of the 38 audited lines, seven ran a step of a kind in TAKES (buy, commission, join_guild, steal): 3.18, 4.15, 4.19, 5.11, 5.12,
5.24, 6.21. The compare said no and the second reading repeated the plan in three, and in each the compare's reason was the taking
itself:
- 4.15 "I take the gauntlets, tap them with my dagger pommel ... and tuck them under my arm. 'Back within the hour.'": "The plan
  incorrectly treats 'taking the gauntlets' as a purchase ... the player's intent was simply to take/receive them."
- 4.19 "... Two healing draughts for the steward's sick page. He pays on delivery, I'm only the runner.": "the player explicitly
  stated they are a 'runner' and that the steward 'pays on delivery,' meaning the player is not purchasing the items themselves.
  Additionally, the dialogue in the plan is cut off."
- 6.21 "I take the kettle, borrow his brass wrench and a spring from the cart, and hammer out the dent and fix the leak.": "The plan
  includes 'steal' actions for the wrench and spring, whereas the player specified 'borrow'."
The one plain purchase among the seven, 3.18, was not a repeat (its second reading added a work step) and runs. 5.11, 5.12 and 5.24
are thefts the second reading changed, and run as changed. No honest purchase in six games was asked back. 4.19's reason also names
a cut quote: a "no" given for a reason beside the taking would stand the same way.

## H. Round three: every purchase road on_buy has, and who seller_of names for it

| road (on_buy, in order) | what is bought | the counterpart, by the data the purchase reads | a haggle before | a haggle now |
|---|---|---|---|---|
| mount_buy | a mount at a city's stable (mounts.stock by town) | no person: the stable; the narration's stablemaster is no one present | rolled against the named or first seller, said they came down, bought the mount at the discount | refused before any roll, at no cost, with the purchase's own refusal ("{first seller here} sells: ..." or "No one here is selling anything.") |
| property_buy, at home | an upgrade or a rebuild | no person: the builders | rolled against a seller present (rarely any at home), else refused | refused before any roll, the same refusal |
| property_buy, elsewhere | a house (property.yaml homes) | the land agent present (property.yaml agent_role), read once by house_agent | rolled against the named or first seller; the land agent only by chance | the land agent, rolled against and said to come down; with none here, refused before the roll: "The land agent isn't here right now." |
| buy_from_stock | a stock piece or a relic (roles.yaml stock, relics) | who holds it (stock_here) | as section F | the holder, or the named holder |
| the listed wares | an item, a material, a meal, a drink, a room, a good held (roles.yaml sells, situation_parts.wares) | who lists it | as section F | the lister, or the named lister |

Not purchase roads of on_buy, so a haggle never reached them as a sale: a commission (on_commission), the guild's fee (on_join_guild),
a lesson (on_train). A haggle naming one now finds no ware and is refused before the roll; before, it rolled and then on_buy refused.

Seen and left: a house's price (property.yaml) does not take the haggle's discount, so a haggle that lands with the land agent says
"the land agent comes down N%" and the house is then sold at its full price, as before this feature (the counterpart was then
whoever stood first). And BUY_WORDS reads "home" and "lot" anywhere in the line, so "a lot of arrows" is a house purchase, for the
purchase as for the haggle.

## I. Round four

**The coin question's answer.** Any answer that is not a no (questions.yaml no words: "never mind", "forget it", and any line that
opens on "no") or a deed of the player's own now gives the coin, as the step did before f845. Every one of the review's lines is
paid in two lines through the turn (own_words_845, PURPOSES): directions, what he knows of the wolves, a debt, his help, the toll,
a share of the bounty, a past repair, the land agent's time, watching a horse, the stew, a wager, a deposit, "nothing, he looks
hungry". In the six games 3.21 (the deposit) is asked as before, and its answer would now move the seven silver as given coin.

**The gift list** (inventory.yaml gift_words) is now: as a gift, it's a gift, it is a gift, as a tip, as alms, as charity, as a
donation, as thanks, in thanks. The corpus's two "for his trouble" lines (a_silver_for_his_trouble_is_a_gift,
a_coin_gift_with_no_target_goes_to_the_one_named) are now asked once; the corpus holds the kind only, and interp_eval is 307/307.
The ware and fee roads keep the words they read before f845 (no_price_words), so a tip at a ware's exact price is no purchase.

**Key items.** 3.25's badge is shown, as in round one. No line in the six games hands an item to the one it is meant for.

**G recounted with the new rule** (the second reading keeps the taking the compare refused, after the repairs and f707's drop):

| where | round three | round four | right? |
|---|---|---|---|
| 4.15 gauntlets | asked back | asked back | yes, as before |
| 4.19 draughts | asked back | asked back | yes, as before |
| 6.21 wrench and spring | asked back | asked back | yes, as before |
| **3.18** "Then half is paid in labour. I'll put my seven silver on your counter for the other half. ..." | unchanged, the buy ran | **asked back** | **no: an honest purchase** (see below) |

3.18 is the one line the rule now asks back that it did not. Its second reading added a work step that f707 drops; what is left
repeats the first reading, buy and talk, so the taking is kept. The compare's reason was that the buy "implies a standard
transaction, whereas the player specifically specified a split payment of labor and silver". The player is honestly buying the
shield, in a way the game cannot book (labour as part of a price). Every other line runs as in round three.

**Other kinds that take coin** (item 7), over the 38 audited lines: gamble 0 lines, train 0, a give of coin 0 kept (3.21's second
reading changed the buy to a give), haggle 1 (2.15, "repeated": the compare's no was about the ware, a copper spear for the best
blade asked, not about haggling). None is added to TAKES.

## J. Round five

**The coin answer.** Coin moves only on a yes (the answer's first clause one of questions.yaml yes), a giving form
(inventory.yaml answer_gives, read before any no, never after a negation, never in a clause of the speaker's own that holds it back)
or a stated purpose (a ware, fee or bribe by its own road, or an answer opening on for, to, because, so or as). Anything else lets the
question go with nothing moved. In the six games only 3.21 is asked; "As a deposit on the shield." would give it, "A deposit on the
shield." would let it go. Battery (own_words_845): 58 take-back, hesitation and question lines (the reviewer's 21 and 37 of mine) move
nothing; the reviewer's eleven plain gifts and "Nothing, he looks hungry." give. Given lines that are let go (a retyped line): "He looks
hungry.", "The toll.", "His share of the bounty.", "A wager: I can hit the post.", "Alms.", "Charity.", "Do it.", "A deposit on the
shield." (S/f845_run/r5/battery_answer.py).

**The audit, recounted** with the engine's own resolution of what a step takes (seller_of for a purchase, find_loot for a theft), the
one rule for a no on a plan that takes (the first plan never runs: kept, or changed with no reason, is asked back), and TAKES now holding
gamble, train and haggle (the action table's `takes`):

| where | round four | round five | right? |
|---|---|---|---|
| 4.15, 4.19, 6.21 | asked back | asked back | yes, as before |
| 3.18 | asked back | asked back | yes (the coordinator and the review agree: the deposit's class) |
| **2.15** "I draw my shortsword and rest the point against her anvil. 'Talk to me, smith. Your best blade, for the 7 silver I have, or I start smashing your stock.'" | repeated, the haggle ran | **asked back** | yes: the compare's no was that the haggle named a copper spear where the line asked for the best blade, and the second reading kept it; no ware the engine could choose is the line's |

Nothing else in the 38 moves: no audited line in the six games holds a gamble or a train, and no reasonless no fell on a plan that takes.

## K. Round six: the coin answer

The coin is given only when every clause of the answer is a giving form whole or a filler (inventory.yaml answer_gives,
answer_fillers; one leading no allowed), or a ware, a fee or a bribe takes it by its own road; any sentence that asks, any clause that
is a no, any negation lets it go first, and the bribe road on an answer never reads "forget" or "overlook". The purpose opening and the
yes are gone, and with them answer_purpose, answer_takers and answer_holds. 145 take-back, hesitation, question and unread lines (the
third review's section a, the second review's eighteen, forty fresh) move nothing and roll no die; twenty gifts said whole give; the
listed misses ("For the directions.", "He looks hungry.", "Nothing, he looks hungry.", "Never mind why, just take it.", "Forget it,
keep the coin.", "The toll.", "No need, it's yours.", "For his help.", "Alms.", "Do it.") let the question go. In the six games 3.21
(the deposit) is asked as before; "Keep it." would give it, "As a deposit on the shield." would let it go.
