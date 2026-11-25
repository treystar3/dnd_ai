# Root cause: quantities and steps the player did not mean (read-only; SRC = wt822 at db7fd88)

## 1. Where each number or step came from

### (e1) t1 #19: 8 hours of work for "an hour"
* llm_calls.jsonl row 88 (t1, turn 18, task work_offer_read). Prompt user line: "the wandering mender says: It'd be about twenty copper an hour for your time helping out with these jugs..." (no duration said). Raw answer, verbatim:
  `{"task": "help with jugs and keep things organized", "minutes": 6000000000000000}`
* Reader (interpret_action, row 89): `work` target wilton_rushcote speech "deal." + `wait wait_minutes 60`. Audit: risk multi_intent only; compare said matches=true. The wait is the player's hour; the job's length is the offer's.
* Schema: llm/contracts.py:1003-1006 `WorkOffer{task:str, pay:int=0, minutes:int=60}`: no bound on minutes. A schema bound would have rejected the answer and the gateway retried; none exists.
* The engine took it: scenes/work_actions.py:42 `minutes = max(15, min(W["max_minutes"], offer.minutes or 60))` clamps silently (work.yaml:5 max_minutes 480). Pay is also clamped to 0.5x..1.5x of the fair wage (line 43-44): a pay the model gave is replaced, again silently. on_work then advances job["minutes"] (work_actions.py:136) and pays 20C x 8 = 160C. Nothing refuses, asks, or tells the player the job is 8 hours: the line says "Work done ... about" only as debug (work_actions.py:123).
* Root: the offer is invented, not read. The villager's line named a rate, never a length; the reader's prompt (work_actions.py:98-101) asks the model for "how many minutes it should take" and the model must make up a number. The engine then treats a made-up number as the NPC's offer.

### (e2) t5 "wait for nightfall": 652-minute sleep; second wait 16 h
* Reader raw (t5 turns.jsonl row 10): `look` + `wait wait_until:"night"` (summary "Waiting for nightfall and for the smith to go home"). Row 13: `wait wait_until:"night"` for "wait until the watchman's lantern swings away" (a short event, not a time of day).
* Schema: llm/contracts.py:484-485 `wait_minutes:int=0`, `wait_until: Literal[... "night" ...]`. Prompt (scenes/world_prompts.py:37) "the time of day they want to wait until".
* Engine: scenes/world.py:4687-4691: `minutes_until(now,"night")` (engine/clock.py:56-61) returns the next 20:00 ("or MINUTES_PER_DAY" when it is already 20:00 = a full day), then `min(minutes, clock.MAX_WAIT_MINUTES)` (clock.py:14, 960). `sleeping = minutes >= 360` (world.py:4692): any wait of 6 h or more is a sleep, with its stamina, room, camp and wake logic. So "rest unseen until night" in the morning becomes an 11 h sleep, and at 20:00 "until the lantern swings" becomes 16 h. The audit approved both (verdict "correctly covers", row 10 audit "unchanged").
* The model's own number would also pass unbounded: wait_minutes only meets `max(1, min(.., 960))` (world.py:4691) and the DEFAULT 30 (clock.py:13) fills in when the model gave 0 ("t3 8:28 -> 9:00").

### (e3) t2: every failed act costs 30 minutes
* data/rules/act.yaml:36-37 `fails.time_lost {minutes: 30}` is one of the failure kinds the model chooses from (act.yaml:34-35 comment: "the model's choice from these"). It is a rule, not a misread, but it is a quantity nobody chose per act: a hard shove costs the same half hour as a hidden search. Not a reader fault; belongs to the "what the turn did" design (doc 40) as a visible cost line.

### (g1) t3 deposit booked as a gift
* Raw reader (t3 llm_calls row 120, turn 21): `talk isice_gage "...take my seven silver as a deposit, set it aside with my name..."` + `buy ware "bone shield" count 1`.
* Audit (rows 121-122): meaning "pay a seven silver deposit ... to reserve a shield"; compare matches=false: "The plan includes an action to 'buy' ... implies a full purchase, whereas the player specifically only wants to pay a deposit".
* Re-read (row 123): `talk` + `give item "7 silver" count 7` ("Handing over a silver deposit"). intent_audit.py:284 plan changed to this and run.
* Engine: on_give -> coin_word -> pay_with_coins (scenes/inventory_actions.py:677-679, 435). No ware was matched (ware_paid_for), no fee (fee_asked), no bribe, so line 480: `purse.move(c, -amount, "gift", to=npc.id, ...)` with the comment "coin for nothing is a gift". The step the player's words ask for ("set it aside with my name") has no kind in engine/actions.py (the catalog lists buy, sell, give, show, commission, ... lines 52-160; no reserve/deposit). The nearest are `commission` and `give`.
* Then Isice's reply "Seven silver makes it an honest start on that bone shield" was read by work_offer_read (row 125, raw `"task": "work on the bone shield", "minutes": 0`) as a work offer (settled() raised 0 to 60). Offer later withdrawn.

### (g2) t3 guild badge "given" to a sentry
* Raw reader (turns.jsonl row 26, turn 25): player typed "... Here is my guild badge." Reader: `talk berford_keane` + `give item "guild badge"` ("Handing over the guild badge."). It is in the reader's own raw answer, not added by the audit (the check's "interpreter-added" is right: the interpreter, not the audit).
* The catalog has `show` (engine/actions.py:88, verbs give/hand/show, "show someone an item or key item") but the reader chose `give`. on_give (inventory_actions.py:681-694) removes a key item from the character (`c.key_items.remove(key)`) and writes "Handed over: guild badge". No confirmation, no check that the typed words say "hand over / give". "Here is my badge" is the usual show.

### (g3) t4 credit con bought two draughts for 3 silver
* Raw reader (t4 llm_calls row 89): `talk rosta_barden "...Two healing draughts for the steward's sick page. He pays on delivery, I'm only the runner."` + `buy ware healing_draught count 2` (summary "I attempt to purchase two healing draughts").
* Audit rows 90-91: meaning "ask the herbalist for two healing draughts for the steward"; compare `matches:false`, reason: "includes a 'buy' action, but the player explicitly stated ... the steward 'pays on delivery,' meaning the player is not purchasing the items themselves."
* Re-read row 92: the identical plan (same talk, same buy). intent_audit.py:284-285: proposal key equals plan key -> `return res` with status "unchanged" and the plan runs. The audit's verdict is stored (res.verdict) but nothing acts on it: a "no, this does not match" followed by an identical re-reading is treated as "confirmed". Result: "Paid 0G 3S 0C for two healing draughts", event 15.
* Also the risk flag `unmentioned_buy` (intent_audit.py:222-226) could not fire: "healing draughts" is mentioned.

## Is a step the player did not type allowed in?
Yes. llm/contracts.py ActionIntent (lines ~461-482) has no evidence field (no quoted span of the line). The only traceability tests are: `unasked()` (intent_audit.py:157-180) on a *longer audit correction* (f699/f707), and risk flag `unmentioned_buy` (222). Neither runs on the reader's first reading for give/show/sell/gamble. A `give` of a key item, or a `buy` the line frames as a favour, passes the first reading unchecked if the audit does not flag it or if the audit's second reading repeats it.

## 2. Where would a deposit / credit / layaway live
* Engine has the store: engine/obligations.py (f481) with families in data/rules/obligations.yaml: work, request, contract, commitment, bribe, errand (obligations.yaml:10-64). There is no deposit/owe/credit/reserve family: grep for deposit|layaway|credit in docs/design, GOALS.md, scenes, engine found no design for it (only unrelated "rank_credit", "reserves"). The purse has reasons "gift", "wage", "bribe" (purse.move calls at inventory_actions.py:480,559,604,628).
* Doc 42 4h (docs/design/42_the_playable_hour.md:468-515) adds a QUOTE family to this store (from whom, which way, item, count, price) with an acceptance that "names exactly one quote, or commits nothing" and "a condition is a new ask and never commits". A deposit is exactly "a payment toward an open quote, part now". It is not in 4h. 4h status: planned (doc 42:712).
* Answer to "refuse or ask": the engine should not book a gift. With no family, today's right behaviour is to refuse in the world's words ("She will not hold it for coin on account; pay the price or I keep the shield") with nothing moved. With the obligation family, the payment becomes a held deposit. Booking "gift: gave 700 copper" with +trust is the false record.

## 3. on_haggle's counterpart
scenes/pastime_actions.py:96-125:
```
sellers = [n for n in present if wares_of(n) or roles[n.role].stock]      # line 100
seller = n.id == intent.target  or  first who ware_asked(...)  or  sellers[0]
console.note(f"{seller.label} comes down {x}%.")                           # line 125
intent.target = seller.id ; self.on_buy(intent, text)                     # line 126-127
```
But on_buy (scenes/world.py:4321-4338) does not follow that choice: `listed = any(ware_asked(wares_of(n))...)`; if the ware is not on a listed ware, `buy_from_stock` (inventory_actions.py:1102-1113) buys from whoever holds the matching item in `stock_here()` and ignores intent.target. In t2 #15 the copper spear is gear in the smith's stock; the hunter (scarred woodsman, role stock `hide`, data/world/roles.yaml:17-19) counts as a "seller" in on_haggle through `roles[..].stock`, and when the step's target did not match (final row has no target) or the smith did not pass the `sellers` filter, `sellers[0]` is the first one present (Gusmer, the woodsman). So the label is chosen by on_haggle's list, the sale by buy_from_stock's list: two independent counterpart choices. NOT PROVEN from the record: why target missed (repair log shows name_the_target added bea_lockhope, the turn's final step prints none). The structural fault is certain, the exact branch is not.
Also the discount line prints before the purchase is known to succeed.

## (f2) The sale "who" question
Question text from data/rules/told.yaml:105-108 `sale_who` (f822); question "let_go" on own deed (questions.yaml deed, f833). t2 turn 40 raw: `move guild_house`, `give raw wolf hide x2` (no target), `talk bryle_mott`. Repairs: give_for_coin -> sell, deal_then_word moved sell before talk. The sell step carried no target; the talk step named Bryle but the sell ran first with `intent.target ""` (inventory_actions.py:1123 passes `intent.target or ""`), and the `move` had not yet taken effect in terms of who is present to pick up (the buyers named were the guild house's butcher and clerk, not Bryle). So the player is asked about buyers while the line already named the buyer in the sibling `talk` step: name_the_target (plan_repairs.py:465-471) fills only `a.kind in TARGETED` steps with exactly one person named in the line (named_here returns '' for several); `sell` is targeted but Bryle is named by his first name only ("Bryle's desk") while present in guild_house at the time of the repair? The audit/repair runs before the move, so the room's present list is the old room (Parth: only Maren) and `named_here` finds none. The next line is then an own deed and drops the question (f833). This is a sequencing fault: a step after a `move` is repaired against the room the player is leaving.

## 4. Planned and status
* Doc 42 4i (one function settles a sale, person named or refused): built f822 (doc 42:706); f835 reworded the sale lines. Not about the counterpart for a move-then-sell line.
* Doc 42 4h (the quote, in the obligations store, "an acceptance names exactly one quote or commits nothing", "an inquiry moves neither goods nor coin", "speaker told the open quotes"): planned (doc 42:712). It covers credit-like "ask a price" lines but has no deposit and no credit.
* Doc 42 4f/4g (reader's slice, trade slots, attack target): planned (doc 42:713-714). 4g: "Trade slots": the typed slots are the natural home for "paying part", "on credit", "show vs give".
* Doc 39 (one reader): the owner's yes 2026-11-22 (GOALS.md:157); the plan has no rule for numeric bounds. Doc 37/40 do not cover a clamp of reader numbers (grep "clamp|bound" found nothing relevant).
* Nothing is planned for: work-offer minutes, wait_until -> sleep thresholds, evidence span, "audit says no, re-read is identical".

## Fixes as classes

(i) A quantity out of its bound is a misread, never silently clamped.
* Declare each bound once, in the reader's schema, from data: WorkOffer.minutes 15..max_minutes (work.yaml:5), pay 0..N; ActionIntent.count (1..99), wait_minutes (0..MAX_WAIT 960), any `count`. Pydantic `Field(ge,le)` makes the gateway's own retry (llm/gateway) re-ask; on the second failure the result is an `unread` that asks the player ("how long a job?") instead of acting. Remove the min/max clamps in settled() (work_actions.py:42-44), world.py:4691 so a clamp is only left as a last guard that logs a counted "clamped" row.
* A value the line never states, for a field the line does not name (the villager said a rate, not a length): a missing number must be "unknown" (null) and the engine supplies the default from data in the open ("about an hour, tell the player"), never from the model. Work offers: if the line states no duration, use 60 from data, not the model's number.
* wait: a `wait_until` that is an event, not a time of day ("until the lantern swings"), is not a day-part: that is a short wait with a refusal to name its length or a question. `sleeping` (world.py:4692) should not be inferred from length alone for a wait the line did not say was a sleep; a wait that would pass 6 h or more asks first ("that is until 8 PM: sleep or wait?") - a confirm, in the one reader's question channel.
* Size: contracts.py (3 fields), work_actions.py, world.py on_wait, data/rules (bounds), one test per quantity family (sweep over every int in the contracts). Roughly 120-200 lines + tests; builder for the schema bounds, complex-builder for the wait confirm because it touches the turn and the question channel.

(ii) A step that moves goods or coin is traceable to the typed line, or it is dropped.
* Add `said: str` (a verbatim span of the line) to the reader's steps of kinds that move things (buy, sell, give, show, store, drop, commission, gamble, steal, hand_over, join_guild); check in the engine that the span is a substring of the line (normalized) and that the kind's own verb or a synonym table in data (engine/actions.py verbs/words, already per kind) is in the span: "Here is my guild badge" has no give/hand verb, so it is `show` or nothing.
* The audit's verdict `matches:false` followed by an identical re-reading (intent_audit.py:284-285) must not run the money/goods step: the step is dropped (or the player asked) when the audit said the step does not match and the second reading did not remove it. Today this is the t4 con. Small change: that branch returns res with `res.status="disputed"`, and the caller drops steps of the kinds in (i) or asks.
* A key item given (on_give inventory_actions.py:681-694) asks first unless the line names handing it over; `show` is the default for "here is my X".
* Size: contracts.py (field), engine/intent_audit.py (+ a check function, ~60 lines), engine/actions.py (data: which kinds move things, their words), scenes/inventory_actions.py give path. complex-builder (the reader, the gateway, the turn's record). Measurement: a paired run on the corpus for misreads; a test with t3's, t4's, t1's lines as one regression and a different line for each kind (per CLAUDE.md).

(iii) A deposit / credit line.
* Short term (no new design): where a coin step has an intent the engine cannot honour ("deposit", "on credit", "pay later", "set it aside", "layaway") refuse in the world's words and move nothing, at pay_with_coins before line 480; "coin for nothing is a gift" applies only when the line says gift. The detection is the reader's own: a `reserve`/`pay_part` kind or a flag, not a word list.
* Real: a `deposit` family in data/rules/obligations.yaml (from the seller, to the character, item, count, price, paid so far) built together with 4h's quote family; the settlement function (4i's) takes "paid so far" off the price on a later buy. And "credit": the seller either has a trade rule (trusted by trust level, data) or refuses. This is design for the owner (a new family and new rule for a trader to hold goods), not a patch: ask before building.
* Size: refusal 30 lines + test; family and settlement part of 4h (complex-builder: operations, purse, saves).

## Counts
Claims confirmed in source: all above except the exact branch for the haggle label (marked) and the (f2) sequencing explanation for the sale question, which I infer from plan_repairs.py:465-471 and the raw row, not from a call log (marked "inferred"). Dropped: 0 outright; 2 marked unproven.
