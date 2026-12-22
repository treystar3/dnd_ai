# Fact-check of `things.md` (physical results)

Checked against `/home/user/dnd_ai` at HEAD `51223b4`, 2026-12-22. Read-only: nothing in the repository was edited or
committed by this check. Every line number below was opened. Behaviour was settled by runs where a run could settle it.

**Runs.** Script `session-scratch/fc_things/fc_probe.py`, output
`session-scratch/fc_things/output.txt` (15 cases, each exit 0). Same stand as the report's probe:
the test stand-in supplies each ruling and every roll succeeds, so a run shows what the engine does with a ruling, never what
Gemma would rule. I also re-ran the report's own cases `bar`, `bar_full` and `e2e`: each reproduced line for line. Four
cases left in my script (`breaks`, `breaks2`, `kept`, `marks_cap`) were badly built, are not in the output file, and are
used for nothing here.

**The working tree.** `git status --short` now lists three untracked files (`data/replay/unintended.yaml`,
`tools/sim/unintended_run_1000_test.py`, `tools/unintended_run.py`). Another session wrote them while this check ran. My
probes write only under the scratchpad.

**Verdict in one line.** No load-bearing claim is wrong. Two are stated more strongly than the code allows (1 and 3), and
both are the kind a design would lean on. Trust: medium.

---

## 1. The fourteen claims

| # | Claim (short) | Verdict | What I found |
|---|---|---|---|
| 1 | Reader kind `other` to `on_other` to `act.act` to one `act_ruling` call; no other handler takes it | **partly** | The road and all four citations are right. "No other handler takes it" is not: three shipped paths take an `other` step before the ruling (section 2). The call count is one request with up to two retries (`llm/gateway.py:190`), and none at all when a kept ruling matches |
| 2 | Changes come from a closed list; targets are codes already listed | confirmed | `changes.yaml:36-45`, `features.yaml:108-118` (ten words), `contracts.py:2046-2056` |
| 3 | Only the four `shuts` states are read by a rule; lit, dark, fouled, marked reach only the lists sent to models | **partly** | First half right. Second half: the act ruling is not one of those models (section 3). And one engine rule does read all ten: the reuse rule |
| 4 | A thing's change needs a verb pattern; `moved` also needs the thing lying here | confirmed | Both halves shown apart by runs `bar_full` (pattern) and `put_in_hand` (in hand, pattern satisfied: "a thing lying here is moved to a part of this place") |
| 5 | No change, nothing made, no gesture: "Your action could not be settled..." | confirmed | Run `nochange`: 4 of 4 sensible physical lines |
| 6 | No code for pack items, worn gear, hidden things | confirmed | `targets.py:93-98`, `objects.py:22, 207-217` |
| 7 | A bar is `now: {barred: 0}`, no cause, survives a load, refuses a walk for anyone, parts behind stay reachable, one `opened` clears it | confirmed | Re-ran `bar`. Two notes in section 4 |
| 8 | `hidden` has a writer and no finder | confirmed | Only queries for object rows: `objects.py:209, 222, 309`, `markers.py:169, 183`. The one query with no kind (`lodging_agreement.py:22`) asks for states offered and active, so it lists no loose thing |
| 9 | 12 a place, 4 in hand, 30 days, owner cleared on set-down, ground items 3 days | confirmed | Run `cap13`: 13 made beside 2, 12 rows left, the three oldest gone |
| 10 | 191 places, one with authored parts, no operable part; towns grow none; `adopt` has no check | confirmed | Counted through the loader: 191, 1 (`tidepool_caves`, 3 parts), 0. But see section 5 on "most places have no parts" |
| 11 | Trial 62's hold lives in `road["aid"]["condition"]`, one weight, switch ships false | confirmed | One writer (`road_rescue.py:22`), one caller (`road_actions.py:657`), `road.yaml:10` false |
| 12 | `holding.py` is the resolver, binder and mover; no handler calls `move`, `bind`, `reach`, `resolve`; no stage 4a | confirmed | Direct calls exist only under `tools/sim`. `resolve` does run in play indirectly (section 5) |
| 13 | The reader's `mark` is dropped for a step that entered the ruling and stored unchecked for any other | confirmed | Re-ran `e2e`. Wider than the report says: section 2 (b) |
| 14 | `works` is required and never read | confirmed | No read of `.works` outside the three switched-off modules. The change `label` is unread in the same way (section 3) |

---

## 2. Claim 1: paths that take an improvised step before the ruling

(a) **A step whose reading carries a check never reaches `on_other`.** `scenes/world.py:4110` runs `run_checks` first. For
kind `other` with stealth, perception or performance in `checks` (run), or lore (the same branch, read),
`scenes/check_actions.py:109, 145-149` rolls the check, narrates and returns True; `on_other` is skipped. Run `checks`:
three lines ("I drag the crates together and hide behind them.", "I pick at the lock of the double doors with my knife and
study it.", "I juggle three apples and let them smash on the cobbles."), no `ActRuling` call in any, a die and a passage
each time. The reader's own prompt points physical lines this way: stealth is "sneaking, hiding"
(`scenes/world_prompts.py:45`) and "hiding an item" is its example of a mark (`world_prompts.py:53`). How often the live
reader does so was not measured here.

(b) **In those same turns the reader's free-text mark was stored.** "crates dragged into a blind by the wall", "scratches
around the lock of the double doors", "apple pulp smeared on the cobbles" all went into the place's marks. So "dropped on
every improvised step" (H7) is too wide: it is dropped only when `act.act` ran.

(c) **`on_other` has three word tests of its own ahead of the ruling** (`scenes/world.py:7342-7354`).
- Rest words, in a line of 12 words or fewer (`data/rules/improv.yaml:76`: sleep, nap, lie down, lay down, bed down ...).
  Run `onother_exits`: "I lie down across the passage so nobody can pass." became a rest; 240 minutes passed, a fight
  opened, no ruling was asked. "I lay my cloak over the sleeping gull." the same (360 minutes).
- Clue words (`scenes/part_actions.py:1053`: mark, marks, scratch, scratches, writing, carving, carvings, notches, wall,
  clue, read) as a word of the line, when the character stands at a part with an unread clue. Run: "I lean my staff against
  the wall to bar the way." read out the dry chamber's clue. No ruling.
- Camp words in the wilds.

(d) Not run: at a road stop `perform_road_aid` (`scenes/road_actions.py:661-687`) settles a pending aid on a help phrase
without a ruling when no condition is attached, which is the shipped state.

Other roads into `act.act` besides `on_other`: a forced talk (`world.py:5767`), a search or forage no rule covers
(`world.py:7362`), a road option (`world.py:4125`), a waiting act taken up (`world.py:755`).

---

## 3. Claim 3: who is shown a part's states

The report says lit, dark, fouled and marked "are words in the narrator's and the ruling's list of parts" (section 1 item 3;
also section 4 step 14 and the first row of section 9). `PATHS_PARTS.md:45` says the same of `targets_for`.

The act ruling is not shown them. `engine/targets.py:92` builds a part's line as `name: what` and puts the states in
`Target.state`. `engine/act.py:88` prints `T.lines()`, which is code and line only. `Target.state` is read in one place, the
reuse rule (`act.py:411-416, 440`).

Run `request_view`: with the doors barred and marked and the cellar dark, the TARGETS block of the act ruling's request read

    f1 the double doors: tall oak doors with two iron handles
    f2 the wine cellar: a cold cellar behind the doors

and nothing in the request said the doors were barred or marked or the cellar dark. Those words appear there only as the
BECOMES vocabulary. The narrator's list (`world.py:4850`, `features.lines`) read "Now marked. Closed now: The way to the
double doors is barred." The older road ruling (`engine/ruling.py:148`) is given that list too. The act ruling is not.

So the one judge of improvised acts rules on a barred, dark or marked part as if nothing had been done to it, unless the last
passage happens to say so. "I pull my staff out of the handles" meets a ruling that cannot see a bar.

Readers the report's list of four left out, all shipped: `go_deeper` (`part_actions.py:834-841`, steps past a shut part to
the next open one) and the Chalk Door (`engine/crossings.py:88-97`). One engine rule reads all ten states: a kept ruling
stores each named part's state string and is asked again when it changes.

**The change `label`.** `llm/contracts.py:1967` calls it "for the telling only". Nothing reads it, the telling included:
`act._said` (`act.py:1127-1130`) leaves it out and no other line of `engine/act.py` touches it. It is not "stored nowhere"
(section 5 `carve (d)`, gap R7) though: run `kept_label` shows the kept ruling row holding `uses` (staff and doors), `works`
and `"label": "the initials T S carved at eye height"`, for up to 60 days. Kept, and read by nothing.

---

## 4. Claim 7: two notes

- **The survey's `bar` outcome hangs on a word the survey's ruling did not set.** With `fail` left out, the contract fills
  in `time_lost`. Run `failword_breaks`: the same ruling with `"fail": "object_breaks"` ended "Your action could not be
  settled", the doors not barred, though the chain had kept the change. See section 6, M2.
- **A shut part refuses a walk and little else.** Run `entry`: with the entry part of the Tidepool Caves barred, entering
  the place set the character's spot to that part (`part_actions.py:701-705` never asks `open_now`), and "further in" walked
  on to the second beach.

---

## 5. Smaller corrections

- **"Most places have no parts at all" / "190 of 191 authored places have no parts"** (section 1 item 9, section 6). True
  of authored parts only. `features.grows_here` is true for 53 of the 191 (every wild type), and each is given three parts
  on the first visit (`features.py:354-374`). In play 138 places, the towns and buildings, have none.
- **`holding.resolve` runs in play**, through `inventory.select_lot` to `holding.missing_lot_name` to `_object_candidates`
  (`inventory.py:543-546`, `holding.py:290-316`). `move`, `bind` and `reach` do not.
- **The body-feat exit is dead.** `engine/body.py:49-52`: `reading` returns an empty `Feat` ("No call reads it in play
  yet"). So `act.py:1164-1166` and the deadly-fall branch never fire, and an act ruling is the only model call an act makes.
- **A thing in hand cannot be hidden either.** Run `put_in_hand`: `hidden_here` on a carried staff dropped, "a thing carried
  cannot be hidden_here".
- **A needed thing that shares one word with a thing lying here is not made.** `act._to_make` (`act.py:1084-1095`) asks
  `objects.find`, which takes one shared word (`objects.py:225-236`). Run `collide`: with "the loose floorboard" lying
  here, a ruling needing "the loose brick" made nothing and the act ended "could not be settled".

---

## 6. Six things the report missed

**M1. The act ruling cannot see what earlier acts did to a part.** Section 3 above. The report has this backwards.

**M2. One word of the model's can void a sound ruling.** `engine/act.py:852-855`: when the ruling is a cost (or names a
check) and its `fail` is `object_breaks` (`act.yaml:80`, the only failure with `breaks`), the typed line must match a
`load` pattern (`act.yaml:59-61`: climb, pull, push, lift, haul, drag, swing, lean) on a used thing, or the whole act is
refused whatever its changes. Runs `failword_default` and `failword_breaks`: same line, same ruling, the doors barred with
one and refused with the other. A staff through door handles is a natural case for "what they relied on gives way and
breaks". That refusal is not kept, so the ruling is asked again on every try.

**M3. Three shipped paths take the line before the ruling.** Section 2 above.

**M4. A step the engine refuses still writes the reader's mark.** `scenes/world.py:4129-4139`: only an unsettled act
returns before the mark line; a refusal does not. Run `refused_mark`, three of three:
- "I set my golden idol on the rim of the well." Page: "You aren't carrying that." then "Remembered here: a golden idol
  left standing on the well's rim".
- "I use my torch to scorch the double doors." Page: "You have nothing like that you can use." then "Remembered here:
  scorch marks up the side of the double doors".
- "I prise up a loose cobblestone and take it." Nothing in the pack; "Remembered here: a gap in the paving where a cobble
  was prised out".

Those marks go to the narrator under "LASTING MARKS ON THIS PLACE (still there; mention them when they'd be noticed)". The
one store that does remember free text remembers things the engine said no to.

**M5. The reuse rule keeps and replays "could not be settled", and kept rulings carry no version.** `act.py:890-893` keep
the ruling before `resolve` refuses it at `1167-1168` (the earlier returns at 855 and 859 are not kept). Run `kept_turns`:
turn 1 made one `ActRuling` call and ended unsettled; turns 2 and 3, the same line, made none and ended the same, though by
turn 3 the stand-in held a ruling that would have landed. A row is key, place, means, scene, read, minute, used, ruling
(`act.py:443-444`); `RULING_PROTOCOL` (`act.py:25`) is not stored. It matches again at the same place, time-of-day period
and things lying here, 64 a character, 60 days from last use, and each replay renews the 60 days (`act.py:423-431`). Two
consequences: a new mechanism must clear or re-key `act_rulings`, and a test line repeated at one place may never reach the
model.

**M6. A part a ruling makes is permanent, paced, and can pay coin.** The report flagged the wilderness contents without
running them. Run `cache`: "the old well", made by a ruling in the trading square, rolled `holds: cache`; walking to it and
searching paid 11 copper (coins 1000 to 1011). Of 12 plausible names, 2 rolled a cache and 1 a clue. Run `part_budget`: the
fourth part needed inside an hour refused the whole act with "There is no grain loft here, and nowhere it could be."
(`ruling.py:256-258`, `features.py:381-387`), a pace limit told as the world lacking the thing. No code removes a part, so
a place's nine are spent for the campaign.

**Also, an owner ruling the code runs against.** Doc 72's ruling 16 (`72_engine_plan.md:3779-3783`): "Keep the Chalk Door
as an alternate passage ... the original doors stay barred." Today `crossings._blocking` (`engine/crossings.py:88-97`)
refuses a wall whose far part is not open, so a barred part cannot be entered by Chalk Door. The Chalk Door is shipped
(c119) and has a store the report did not list: `PlaceState.chalk_doors` (`storage/campaign.py:66`), 48 a place, 15 minutes
(`features.yaml:124-126`). Read, not run.

---

## 7. Checked and found right, beyond the fourteen

- The owner's words quoted from doc 72 (rulings 5, 7, 12, 15, 16 to 18) are at the lines given and say what the report says.
- `GOALS.md` rows Q33, Q34 and f603; `budget.yaml` (`act_ruling` asked outside, 260 answer tokens, 60 seconds).
- The pilot registry is made only under `DND_PHYSICAL_PLACEMENT` (`world.py:1171-1173`).
- `act.validate` is called with `source=None` only from `scenes/contract_ruling.py:51`, a switched-off path.
- `PATHS_PARTS.md:39-55` holds the "Findings of absence" as cited.

## 8. Not checked

- Anything with a real model: whether Gemma reads these lines as `other`, and what it rules.
- The switched-off pilots, beyond confirming each switch in `config.py` and the data files.
- The report's sections 11 (prior attempts) and 14 (seams), except where a claim above rests on them.
- `perform_road_aid` and the Chalk Door were read, not run.

## Changes

2026-12-22 02:57 +0000 | claude fable 5.2 | first writing: fact-check of the things survey at HEAD 51223b4, fourteen claims and six misses, with runs
