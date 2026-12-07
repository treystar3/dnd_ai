# 37. Prose the engine backs: the plan

The plan for the next work the owner chose on 2026-11-22 ("Let's finish out with 1) then start 3"): the narrator and the people of
the world stating changes the engine never made. Pillar 1 ("prose the game state does not back"), checklist item 2 (no facade),
and "infrastructure over patches". Written against play/faults at a82c12c. **Approved:** the owner on 2026-11-22, "I approve the
recommended answers" (GOALS.md's row).

## What was seen

A blind first hour on the owner's card (docs/play/2026-11-22_blind_first_hour.md) met seven contradictions. Each was traced in that
session's own logs and in the code:

| # | Seen | Why |
|---|---|---|
| 1 | Coins clink into the player's hat after a performance; the purse never moves | The ruling's `works` text said so, and engine/act.py:815 and 829 hand it to the narrator as what happened. The ruling changed no money (it cannot: no change moves coin). The only money check (engine/voice_rules.py:193 contradicts_nothing) runs only on "nothing gained" events |
| 2 | After a death, "You've been out maybe half an hour" while three days passed | Only the narrator is told the days (scenes/world.py:297); a person is told nothing of the fall, and a death is never told to anyone |
| 3 | The host says his folk want hides; selling them is refused, "No one here buys hide" | A person's prompt says what they sell, never what they buy (npc/prompts.py:328, 415); data/world/roles.yaml `buys` is read only by the sale itself |
| 4 | 2 silver leaves the purse as the clerk says "I don't take charity" | A gift takes the coin first (scenes/inventory_actions.py:453) and tells the person only that it was handed over; no decision is told, so the model decides by character, after the fact |
| 5 | Maren asks the same question three times after it is answered | Any answer ending in a question counts as no answer (engine/mentor.py:113), and the stage presses again by design (scenes/mentor_actions.py:437) |
| 6 | "Fifteen copper" for scraps buys 15 trail rations for 2 silver 25 | An engine bug: the coin's number reaches the purchase as its count (inventory_actions.py:431 calls on_buy with the reading's count unchanged) |
| 7 | "Bolt the door": the way is blocked, "It works", and the act left undone, all at once | One step told three ways (act.py:804 and 829, engine/world_improv.py:176), a dropped change told as "WHAT DID NOT HAPPEN: host: safe", and bolting a room's door read as barring the way out |

## The classes, and the infrastructure for each

**A. Money claimed but not moved, and moved with nothing told.**
- **Every purse change gets a ledger row** (engine/ledger.py, f394 and f416). Gifts and bribes ruled by an act write none today.
- **A turn that moved no coin says so** in what the game did.
- **A gateway check on every narration and every speech,** as the phantom check works (llm/gateway.py, sent back once): coin claimed as received or given in the prose, against the turn's purse change. Not only on "nothing gained" events, and the ruling's `works` passes the same check before it is handed on.
- **A gift is decided before the coin moves:** taken or refused, by the person's regard and character, as a bribe already is. The decision is told to them ("THE GAME HAS DECIDED"), and a refusal leaves the coin with the player.

**B. Time claimed against the clock.**
- **People are told what passed:** after a death or a long absence, a person the player meets is given the engine's fact ("carried in; three days have passed since they were last here"), from the clock and the record of the fall.
- **The fall is recorded** where a person can know it.

**C. An offer the trade rules do not back.**
- **People are told what they buy:** a person's prompt carries what they buy and what they will not, from roles.yaml, beside what they sell.
- **A check on speech:** goods offered to buy or sell, against the roles, sent back once. It works like the check that refuses a building the town lacks (engine/truth.py:630).

**D. A number from the wrong field (an engine bug, not prose).**
- **Paying for a ware by coin buys what the coin pays for:** the amount divided by the price, never the reading's count.
- **A purchase whose total is not what the line offered is refused** with the price, not settled.

**E. A question asked again after it is answered.**
- **An answer that ends with a question of its own counts as an answer.**
- **What a person has been told is held in state,** and their next ask says it was answered. This is the tutorial's own rule (data/world/mentor.yaml), not a prompt line.

**F. One outcome told once.** Its first part is built by docs/design/40 step 3 (the owner, 2026-11-22); barring fitted to the ways
stays a small fix of its own.
- **One outcome row per step:** not the ruling's text, the place's mark and a note together.
- **A change the engine dropped is not told to the narrator as a thing that did not happen** unless the player could see it.
- **Barring a way fits the place's ways out:** a room's own door is not the way out of the place.

## Features, in order

| | What | Size |
|---|---|---|
| f796 | D: paying by coin buys what the coin pays for; a mismatched total refused | Small |
| f797 | A: every purse change in the ledger; "no coin moved" told; the money check on all prose and on `works`; a gift decided before the coin moves | Medium |
| f798 | C: what a person buys in their prompt; the offer check on speech | Small to medium |
| f799 | B: a person told of a death and of the time gone | Small |
| f800 | F: one outcome per step; dropped changes not told; barring fitted to the ways | Medium |
| f801 | E: the tutorial counts an answer that asks back; what Maren was told is held | Small |

Each is tested on a case other than the one that found it: a gift to the innkeeper, and a sale of fish to a weaver, as well as the
seven above.

## Measure

- **The night run's Consistency counts** (tools/latency.py consistency_table) gain the classes A to C, so the next blind play and the
  next night can count them.
- **The same blind first hour, played again once these land,** is the end check.

## Risks

- **Checks that read prose can be wrong both ways.** Each sends back once and never loses the telling (the phantom check's rule). What it sends back is counted, and a check that sends back more than it catches is taken out.
- **More send-backs cost time.** A money claim is rare, so the cost should be small; it is measured.
- **D and E are rule changes a player feels.** Paying 15 copper for a 15-copper ware now buys one. Maren no longer presses after an answer that asks back. Both are what the owner's rules already intend.

## Questions for the owner

1. **The order above,** D first because it is a plain bug, then the money (A), which broke trust most. Recommended: yes.
2. **A gift can be refused:** the person decides, by regard and character, before the coin moves, and keeps it only if they take it.
   Recommended: yes.
3. **A check that reads prose sends it back once, then lets the second answer stand** (logged, never a fixed line in its place).
   Recommended: yes, as the phantom check does today.
