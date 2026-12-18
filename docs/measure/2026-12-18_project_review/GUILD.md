# Asking, learning, hiring and making things

**Review of main acda4371 · 18 December 2026**

[Project review](REVIEW.md) · [Choices](CHOICES.md) · [Continuity](CONTINUITY.md) · [Infrastructure and verification](ENGINEERING.md)

These are focused excursions beyond the older regression cases. The suite's record did not show calls to the tutor, gear crafting or commission handlers in this run. I used the normal input path in fresh campaigns with prepared equipment, rank, funds or perks. The model readings are supplied. The game itself ran its repairs, checks, rules, ledger, model requests and persistence.

## High

### C1 · A question quietly buys a lesson

“What can you teach me about stealth?” The reader supplied talk with the instructor and the verbatim question. [scenes/plan_repairs.py:241–244](../../../scenes/plan_repairs.py#L241) specially allows a training inquiry to become train. [scenes/training_actions.py:58–65](../../../scenes/training_actions.py#L58) sees the skill first. It buys the lesson before it checks whether the player was asking what is offered. The charge goes through [scenes/training_actions.py:34–42](../../../scenes/training_actions.py#L34) and the time, skill and save through [scenes/training_actions.py:112–127](../../../scenes/training_actions.py#L112).

The narrator received a settled payment and three hours of study. The player saw “Studied stealth with the guild instructor. Paid 0₲ 1Ş 0₵. Stealth +2% from training.” On reopen the purse had fallen from 5,000 to 4,900 copper and the clock moved from 180 to 360. “What lessons in lore can you offer me?” did the same for lore. “What can you teach me?” showed the menu for free. “How much would a stealth lesson cost me?” remained conversation. An explicit request to train correctly bought the lesson. [Trace](checks/lessons.txt)

**Repair and test.** Keep inquiry, offer and purchase distinct through interpretation repair and execution. A skill in a question narrows the information being requested. It cannot authorize a debit. Let the same calculation supply current price, available skills and duration to an inquiry and a purchase. Revalidate teacher, skill and terms on acceptance. Test explicit enrollment, indirect but clear requests, questions, negation and asking for one skill while mentioning another. Check funds, time, skill, receipts and the later reply. Avoid forcing a confirmation for every unequivocal request.

### C2 · Crafting consumes stock the player specifically excluded

“I craft a longsword using only my steel.” The supplied and final action was craft, item steel longsword. A longsword needs three units. With one steel and four copper, the forge took **three copper**, charged 50, advanced 120 minutes and gave crafting experience. The ledger named a crude copper longsword. The narrator received the copper result. The new sword, remaining copper and untouched steel all survived reload. With three steel the result was steel. Without materials the forge refused. [Eight forge and order comparisons](checks/forge.txt)

A second case rules out scarcity as the whole explanation. When both iron and cold iron were sufficient, “using only my cold iron” consumed the plain iron encountered first. The three cold iron remained. The model had preserved the full name.

[engine/crafting.py:97–104](../../../engine/crafting.py#L97) searches only materials already held, accepts substring matches in bag order, then appends every material by quantity. It cannot distinguish an unavailable specific request from permission to choose. [scenes/inventory_actions.py:1716–1739](../../../scenes/inventory_actions.py#L1716) calls it before [scenes/inventory_actions.py:1747–1772](../../../scenes/inventory_actions.py#L1747) takes the fee and ingredients and stores the result. This is the costly counterpart to the separate refusal lookup in B15.

**Repair and test.** Resolve named materials against the catalogue before counting inventory. A full specific name must constrain the selection even when there are zero units. Keep defaults for truly open requests. Resolve the material per action and verify the source and quantity before charging. Test both pack orders, short supply, zero supply, an unrelated compound such as obsidian steel, a no-preference order and a two-step line naming different metals. Require no experience, time, fee, order or depletion on an unaccepted substitute.

### C3 · The smith changes both the order and who supplies the metal

“I commission a longsword from the smith using only my steel.” Both readings kept the smith and steel longsword. With one steel and four copper the game debited 870 copper and used three of the player's copper units. With no steel and an empty bag the smith switched to shop copper and charged **981** including materials. In both cases the player read a copper commission, the narrator got a copper commission, the smith remembered a payment, and a copper sword was on order at minute 1,620 after reopen. With adequate steel the order was steel. Both iron types available also reproduced C2 on a commission, charging 1,890 for an iron order. [Trace](checks/forge.txt)

After C2's selection, [scenes/inventory_actions.py:1784–1796](../../../scenes/inventory_actions.py#L1784) treats a word like “my” as permission to use the chosen stock. When the choice is empty, it buys locally available metal. [scenes/inventory_actions.py:1802–1818](../../../scenes/inventory_actions.py#L1802) stores the payment, goods, memory and order without checking the authorized source. The assignment of a crafter at [scenes/inventory_actions.py:1774–1780](../../../scenes/inventory_actions.py#L1774) also selects the first eligible maker. I did not demonstrate a normal location with two eligible makers competing for this order.

**Repair and test.** Carry maker, base, exact material, who supplies it, quantity, price and due time together. Require a fresh choice if any requested term changes. Reserve materials and fee with the order, and fulfill that exact order once. Test a shop-supplied order, a personal-stock order, insufficient supplies, a price change, interrupted placement and pickup after reopening with limited room. C2 alone will not protect the shop-supplied fallback.

### C4 · Players can ask who is available and get a room description

This is a product decision with a repeated failure path. The December 10 phone session, turns 48–50 (local evidence, 2026-12-10_trey_phone_play/REVIEW.md) recorded five candidates, a correct list reading twice, fallback to look and prose about someone who was seeking work for herself. The subsequent clerk advice also lacked the actual hiring procedure. A control hire on a copy succeeded for 600 copper. On that build the phone lacked the desktop action.

On current main, “Which adventurers can I recruit here?” was supplied as list. The reader received five available names. [scenes/party_actions.py:113–119](../../../scenes/party_actions.py#L113) deliberately discards list and hire even though [scenes/party_prompts.py:3–6](../../../scenes/party_prompts.py#L3) asks for both. With a supplied general look matching the earlier path, the game spent two minutes and asked the writer to describe visible people. The stub supplied a scene placeholder. The same start with #board displayed all five, including Tael Lane at 600. [Current trace](checks/lessons.txt)

The missing phone control has changed. [ui/gui/web/phone.html:9–13](../../../ui/gui/web/phone.html#L9) and [ui/gui/web/phone_panes.js:121](../../../ui/gui/web/phone_panes.js#L121) use the shared renderers. [ui/gui/web/game_panes.js:371–381](../../../ui/gui/web/game_panes.js#L371) supplies Hire. I did not use a physical phone. The advice to say “recruit help” at [scenes/party_actions.py:68–74](../../../scenes/party_actions.py#L68) can still point at a route that discards its specialist result. The old separate list and pick handlers at [scenes/party_actions.py:321–348](../../../scenes/party_actions.py#L321) are poor sources of a second set of offers.

**Repair and test.** Preserve the Board's authority to spend wages while making its current roster available as a read-only answer to the player and the clerk. Let a named request select the same offer for inspection. Address A11 and A13 so names survive the walk into the hall and histories stay separate. Check inquiry, unaffordable choice, exact authorized hire, departure, reentry, weekly refresh and a different town on both clients. Do not count a player who was told which command to use as evidence they discovered it.

## Medium

### C5 · Time and place in a lesson or crafting brief can contradict the clock

“I train in stealth.” With Meditative Study the engine took 90 minutes and granted the correct bonus. With no perk it took 180. The menu and both narrator requests still said three hours. [scenes/training_actions.py:82–85](../../../scenes/training_actions.py#L82) and [scenes/training_actions.py:121–126](../../../scenes/training_actions.py#L121) read base hours separately from the modified duration. See [data/rules/passive_mechanics.yaml:312](../../../data/rules/passive_mechanics.yaml#L312). [Trace](checks/lessons.txt)

“I craft an iron helm.” In the Greywood, with no station, Field Kit allowed the action and Quick Hands reduced 120 minutes to 78. The saved time was 258 from 180, with no fee. The event still said “a couple of hours at the forge”. [scenes/inventory_actions.py:1721–1726](../../../scenes/inventory_actions.py#L1721) authorizes either field work or previous practice, but [scenes/inventory_actions.py:1765–1772](../../../scenes/inventory_actions.py#L1765) only distinguishes practice in the brief. See [data/rules/passive_mechanics.yaml:196](../../../data/rules/passive_mechanics.yaml#L196) and [data/rules/passive_mechanics.yaml:324](../../../data/rules/passive_mechanics.yaml#L324). [Three controlled seeds](checks/field.txt)

**Repair and test.** Use the same calculated duration and actual workstation or field method for preview, clock and brief. Verify combinations of no perk, field only, learned recipe, actual station and reduced time. These are observed menu or handoff faults. The placeholder narration establishes no additional misleading sentence.

### C6 · Thrifty reports saving more than the player kept

With the same two-unit iron helm, three seeds produced zero, one and two successful conservation rolls at a normal 25% perk value. With two successes the player read “Saved 2 material.” After reopen exactly **one** raw iron remained, the same as the one-success control. Zero successes left none. The handoff named the helm and omitted the savings. The false count was in the game's ledger. [Trace](checks/field.txt)

[scenes/inventory_actions.py:1750–1751](../../../scenes/inventory_actions.py#L1750) caps the actual saving at one less than the requirement, while [scenes/inventory_actions.py:1768–1770](../../../scenes/inventory_actions.py#L1768) prints the uncapped roll count. **Repair and test.** Preserve the minimum cost unless the design changes. Calculate applied savings once from the quantity actually removed and display that number. Check zero, partial and all-success cases for two different recipes and a split stack, verifying the reopened balance.

## Changes

2026-12-18 04:36 -0800 | codex | Record current guild, crafting, enrollment, hiring and perk traces, costs, repair boundaries and regression cases.
