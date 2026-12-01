# C1b · Beam rescue · c210

**Controlled result.** On “I help the merchant.” with the aid option selected, native and conditions each made **6 model calls**, charged **5 game minutes**, paid **168 copper**, added **2 Parth standing** and raised Kenomo’s bond **from 21 to 23**. Conditions also removed the beam’s hold on this traveler. In C1, conditions took 8 calls and 10 minutes for this matched success. This change removes both extra calls on that control. A separate overlap between the native help shortcut and a reading classified as unusual still incurs two added calls.

## The two requested controls

Each row starts at the same uncommon road stop with the same party, 1,000 copper and a pending request for aid. All model replies, including the companion’s, were supplied. Calls below are per original player input, excluding setup, reopening, the duplicate request and Look.

| Input and supplied reading | Arm | Calls | Game minutes | Roll and committed outcome |
| --- | --- | ---: | ---: | --- |
| “I help the merchant.” Aid to Nenn selected, complete method copied, classified plain | Native | 6 | 5 | Its existing recipient shortcut settled aid without a roll. +168 copper, +2 standing, +2 bond. Physical release has no native record. |
| Same selected reading, matched success | Conditions | 6 | 5 | Real strength check with a fixed die of 8 against 69.5, strong success. Removed Nenn’s exact need under the actor and operation that paid the reward. Same +168/+2/+2. |
| “I help the merchant.” Aid option omitted, native help phrase and beneficiary recognized | Native | 6 | 5 | Same automatic settlement, +168/+2/+2. |
| Same omitted option, ordinary game RNG | Conditions | 3 | 5 | Strength die 96 against 69.5, failure. The need stayed active. No payment, standing, deed memory or bond change. C1 charged 35 minutes on this failure. |

All four turns used `interpret_action`, `audit_meaning` and `audit_compare` once. Each of the three settlements also used `persona_details`, `hire_chat` and `dialogue_frame` once. The three-call difference on unselected help follows the different settlement outcomes. The selected-success pair had zero added calls. Neither control requested `act_ruling` or `narrate` on the original input. All four turns kept the pin’s audit and repeat/copied second-read settings.

**What the player saw.** Both successful arms displayed the existing payment line and Kenomo Kamaliano’s “That was a kindness.” Conditions also printed the committed check with the saved description. The two new ledger lines are reproduced here for the owner to review.

> Strength: strong success. Resolved the earlier need: “A fallen beam pins the traveler.”

> Strength: failure. The need remains: “A fallen beam pins the traveler.”

The failure line was the entire action page. The ordinary native page made no physical claim. Selected-success state in both arms survived reopening.

The unselected control also resubmitted the original request ID after reopening. Both arms used **0 calls and 0 game minutes** and made no further change. Ordinary “I look around.” then used **3 calls native / 2 conditions**, and **2 minutes in each**. Native’s first narration draft was rejected for repeating the opening. Its revised page said “The merchant has received help.” Conditions’ page said “The beam still holds the traveler down.” Each reopening itself made one call. None of those calls were charged to the original declaration.

## What now decides an attempt

The road’s `need` weight gives ordinary effort a strength check, five minutes, and difficulty by stop tier (normal/easy, uncommon/fair, rare/hard). The existing reader receives the option and classifies the quoted method in that same call. The shared binding check still verifies the actor, holder, stop, active need and source before spending. With an explicit plain selection, the conditions arm rolls the configured check. If the option was omitted, the existing direct-help and beneficiary match can reach that check. A selected unusual method takes the open ruling, including when its wording also matches the inherited native shortcut. If the reader selects the aid but omits the classification, only an unambiguous native help phrase can reach the default check. Other selected methods with that omission stop at binding, before a roll or charge. Successful removal uses the original aid settlement and companion rules. [Rule data](../../../data/rules/road.yaml) · [Reader and binding](../../../scenes/road_reading.py) · [Dispatch](../../../scenes/road_actions.py) · [Default check and causal removal](../../../engine/road_rescue.py)

The configured family is strength for every stop that creates this trial weight. R1 exercises a physical predicament. It supplies no evidence that strength would suit a different kind of need.

Two additional controlled inputs delimit that result.

- “I lift the timber.” was read as plain. Conditions settled the rescue on a strength roll of 8, in **6 calls / 5 minutes**. Native gave the same die to its open ruling, used **5 calls / 10 minutes**, and left aid pending. Recognizing the request and winning the roll were insufficient to free the traveler in native.
- “I help the merchant with the beam.” was deliberately supplied as **unusual** to exercise conflicting routes. Native’s original shortcut settled aid in **6 calls / 5 minutes** and paid 162. Conditions followed the chosen method through an open ruling, settled in **8 calls / 10 minutes** and paid 139. Both produced the standing and companion changes. Applying the review’s stricter settlement comparator, `act_ruling` and `narrate` are two added calls on this wording. This is a remaining cost against promotion. A supplied classification cannot tell us how Gemma would read the sentence. Both arms used a ruling on C1’s shoulder method outside that shortcut.

**Missing classification.** With an otherwise correct selected reading, “I help the merchant.” still matched the **6 calls / 5 minutes / 168 copper** success in both arms. Under the same omission, the shoulder method in conditions stopped after the three reading and audit calls, before any die, payment or game minute. The player saw “Your action could not be settled. Nothing was spent or moved.” Native reached its normal open ruling and missed in **5 calls / 35 minutes**. In the conditions run the first gap was the supplied reader’s missing method classification. Holding the action prevented an unsupported charge, but a sensible attempt went unfulfilled.

The regression covered **20 arm-runs** in total, including C1’s method retries and two bad bindings. All **16** additional injected wrong writes rolled back. The extra controls use the published beam case. They add no new cases to the promotion denominator. [Controlled regression](../../../tools/sim/road_rescue_c210_test.py) · [C1 review and strict comparator](c1-review.md)

**Reproduce offline.** From the trial worktree with `PYTHONUTF8=1`, `MERAVIA_NO_SERVER=1` and private scratch `MERAVIA_SAVES` and `MERAVIA_LOGS`, run `python tools/sim/road_rescue_c210_test.py --trace <absolute-scratch-output>.json`. The trace retains raw calls, dice, input receipts, pages and reopened records. [This run’s trace](C:/Users/tstil/.codex/scratch/meravia-trial62-c1b-78513451/controlled-turns.json)
