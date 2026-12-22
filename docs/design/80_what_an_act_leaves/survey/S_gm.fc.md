# gm.fc: fact check of the gm survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_gm.md` against `/home/user/dnd_ai` at `51223b4`, 2026-12-22.
Read-only: nothing in the repository was edited, created or committed; `git status --short` was empty before and after.
Tests and probes ran one file at a time with `MERAVIA_SAVES` and `MERAVIA_LOGS` in scratch and `MERAVIA_NO_SERVER=1`.
In every probe the stub supplies the model's answer (the reading and the ruling) and the engine is real, so a probe
shows what the engine does with a given ruling, never what the live model would rule.

## 0. Verdict in short

- 14 load-bearing claims: 11 confirmed, 3 partly (claims 1, 4, 10), 0 wrong, 0 unverifiable.
- Every file:line I opened led where the report said (about 70 citations across code, data and docs).
- Trust: high for what the report states. Three headlines need the qualifications below, and section 3 lists six
  things in this area that it missed or put too weakly. The two that matter most to a design: the fixed refusal is
  much wider than the object grammar (3.1), and a part of a place takes any state the ruling names on any line (3.3).

## 1. What I ran

| Run | Result |
|---|---|
| Snippet printing the 25 trial switches of `config.py` and the data keys | As the report says: 24 off or empty, `ACTION_CONTRACT_DISCOVERY` True; `observation_answers.mode` "off"; `bind_typed_trades`, `bind_shop_clicks`, `verify_purchase_authority` False; `journey_clock` "off"; `condition_needs` False; `condition_default_check` True; `position_passage` "off"; `move_names_zone` False; `arrival_visits.enabled` False; `marker_relations` False; `actions_per_line` 15; `plan_answer_tokens` 3200; `recent_inputs` 3 turns, 240 chars |
| `tools/sim/physical_placement_c201_test.py` | exit 0, "PASS ordinary controls, shared feature writer, actual custody, precise retrieval and reopen" |
| `tools/sim/contract_physical_c209_test.py` | exit 0, "Four-seat normal inputs: 7 declarations, 5 accepted choices, discovery=False." |
| `tools/sim/improv_outcome_c201_test.py` | exit 0, 43 of 43 cases pass with no switch patched (it pins the live refusals) |
| `tools/sim/road_quoted_c210_test.py` | exit 0; its "native" rows (the shipped arm) use the same binder as the trial arm |
| Probes (scripts and outputs in `session-scratch/gmfc/`) | See the verdicts and section 3. Files: `probe_c181_test.py`, `probe_changes_test.py`, `probe_grammar_test.py`, `probe_authority_test.py`, `probe_road_test.py`, `probe_road2_test.py`, `probe_song_test.py`, each with its `.out` |

## 2. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | No Codex front door is entered at shipped values; all 25 switches off or inert; data keys off; all still in the tree | **partly** | Values, line numbers and the stage 0 citations are all right (`config.py:2-26, 124`; `voice.yaml:8`; `inventory.yaml:13-15`; `road.yaml:9-11`; doc 72:1663-1687, 3903). `ACTION_CONTRACT_DISCOVERY` is read only at `storage/campaign.py:407`, inside `if fresh and config.ACTION_CONTRACT_PILOT`. All 25 lines and the trial modules are in the tree. Off: (a) `config.py` reads 36 `DND_` names, not 25; the other 11 are runtime settings, three on by default (`DND_KEEP_FULL_LOGS`, `DND_TEMP_ADD`, `DND_REPEAT_ADD`), none a Codex door. (b) The headline holds for the six doors the report names and not for c210's road option, which has no switch: the reader's request and schema are widened whenever a need is pending (`scenes/world.py:5217-5220`), the step is bound (`:5332-5333`), and the first branch of `run_step` refuses a selection that does not fit (`:3986-3992`). See 3.4 |
| 2 | The action contract runs only in a campaign created fresh under the pilot switch; discovery is stored only for such a campaign | confirmed | `storage/campaign.py:328-329, 402-410`. `contract_pilot` is set nowhere else (grep). A campaign so created stays a pilot campaign on later opens whatever the environment says (`:408` reads the saved key) |
| 3 | The record says 0 of 109 in both arms with 0 compiler calls; the primary record is not here | confirmed | `64_rebuild_handoff.md:332, 844-846`; `A_codex_docs.md:311-328` (0 of 109 each arm, clarification 95 and 96, compiler 0 and 0); `00_start_here.md:181`. `SCR` is `C:/Users/tstil/.codex/scratch/` (`A_codex_docs.md:14`). No `first-hour-review.md` or `comparison-counts.json` exists on this machine (searched). The four-seat test ran, exit 0. The figure itself cannot be checked here |
| 4 | With shipped switches an improvised act lands no lasting place effect | **partly** | The three code facts are right: `engine/act.py:832-833` nulls `place_effect`; `engine/world_improv.py:269` returns; `land` is called only at `:326`, reached only from `scenes/world.py:3626` (grep). The headline is true of the `place_effect` field only. (a) A ruling's own change list still writes a lasting state on a part: probe, "I slide the oak staff through the gate's handles." with a supplied `state barred` on the gate gives `now={'barred': 0}`, the way shut, kept after reopen; `blocked` gives 24 hours. (b) It is stronger than "lands nothing": a ruling whose only consequence is a place effect is refused. Probe at shipped values: "I bar the gate with the cart.", "I ring the bell.", "I lean my weight into the gate, jamming it shut." each end in the fixed line with 0 minutes, no deed, no mark, no news |
| 5 | Every ruling's change to an object is dropped unless a regex grammar over the typed line allows it; no switch | confirmed | `engine/act.py:602-603`; `source` is the typed line unless `markers.reading` returns something, and `marker_relations` is false (`engine/act.py:831, 848`; `engine/markers.py:8-9, 33-35`). 53 verbs counted. Probe with a supplied correct ruling: "I place the oak staff on the gate." kept; "I carefully place the oak staff on the gate.", "Place the oak staff on the gate.", "I'll put the oak staff on the gate.", "I lean the oak staff against the gate.", "I slide the oak staff through the gate.", "I wedge the oak staff into the gate." all refused. "I break the oak staff." kept; "I break the oak staff over my knee." and "I stomp on the oak staff until it snaps." refused. The owner's own stage 4 pair (slid through, leaned beside) is refused by it today |
| 6 | The refusal is one fixed line and charges no time | confirmed | `data/rules/act.yaml:24`; `engine/act_outcome.py:113-121`; `scenes/world.py:4130-4131`. Every refused probe showed 0 minutes. One addition: when changes were dropped the narrator is also asked for a passage of what did not happen (`act_outcome.py:118-120`), so the player can read the fixed line and a passage |
| 7 | The hold ships off; its record is inside the player's road dict; dropped on leaving | confirmed | `data/rules/road.yaml:10`; `engine/road_rescue.py:10, 16-22`; `scenes/road_actions.py:757` (`road.pop("aid")`) |
| 8 | A need is settled only by `names_road_aid` or a give/use/ability aimed at the holder; a successful ruling never settles it | confirmed | `scenes/road_actions.py:682-687, 700-723, 742-743`; three call sites of `settle_road_aid` (grep); `r1b-live.md:13-14`. Probe in the shipped arm, need "A fallen beam pins the traveler.", holder labelled "the merchant": "I help the merchant." settled at once with no roll and paid 168 coins; "I assist the merchant with the beam." paid 171; "I wedge my shoulder beneath the timber and heave until the traveler can crawl clear." rolled a strong success and settled nothing; "I help the traveler." (the need's own word for him) was not matched, went to the ruling, succeeded and settled nothing |
| 9 | Any non-refused, non-personal `other` step marks the hazard dealt with | confirmed | `scenes/road_actions.py:745-746`; `scenes/world.py:4132-4133`. By reading, not run: a failed roll writes no refused row (`engine/act.py:1305-1324`), so a failed attempt also marks it dealt, as does a line `on_other` sends to camp or rest (`scenes/world.py:7342-7350`) |
| 10 | Item-to-support relations exist only for pilot subjects; no file under `data/` defines an operable part | **partly** | `physical_item` is written only at `engine/objects.py:114-121` (under `contract_pilot`) and in `enroll_fixture` (`scenes/placement_pilot.py:44`, under `PHYSICAL_PLACEMENT`, `scenes/world.py:1171-1173`); `scenes/placement_play.py:102-105` returns None without the registry. Off: (a) data does define closures that are born operable, for pilot campaigns only: `data/rules/physical_placement.yaml:28-36` (`interior_closures`, five templates for inn, guild, guardpost, used at `engine/features.py:342-353`, under `contract_pilot`) and `data/rules/placement_pilot.yaml`. The word `operable` is absent from `data/` and no authored place has one, so the conclusion stands. (b) R2's wider sentence, "relations between things exist only in pilot campaigns", is too strong: see 3.5 |
| 11 | `MOTION_RULES` holds two rules, consumed by `features.change`; the chain passes | confirmed | `engine/physical_placement.py:29-35, 281-301`; `engine/features.py:227-229`. Test ran, exit 0. The comment "Moving an operable panel never removes a bar" is at `engine/features.py:216` |
| 12 | A write observer and a verifier run inside the transaction for every player at road stops | confirmed | `storage/material_writes.py:7-55`; `scenes/world.py:1828, 1839, 1853-1854, 1921, 1928-1929`; `engine/road_aid_writes.py:17-25, 203`. To be exact: it watches every travel operation, `act:waiting`, an answer to a fork, a tail with a walk due, and any `action:` at a stop while an aid record exists; a stop with no one in need is not watched. Two limits the report does not give: the verifier reads `players` rows only, plus memory and journal rows when a rescue is in scope (`:213-246`); and the observer stops at 1,000 changed rows (`storage/material_writes.py:29`, `JOURNAL_CHECK` 500), past which `verify` rolls the operation back (`:205`) |
| 13 | Deed receipts live only in the 200-operation window; no game code reads them back | confirmed | `data/rules/budget.yaml:19`; `engine/operation.py:92, 99-100`; `storage/campaign.py:960-963, 1000-1002`. `deeds_for` is called only from five test files under `tools/sim`. The reader's recent inputs read the same record but not its deed fields (`engine/interpreter_context.py`, grep) |
| 14 | The relief check: a separate small call outside the transaction, yes only on a contiguous quote; 8 wrong of 12 and 4 wrong of 96 | confirmed | `engine/road_relief.py:98-134` (raise at `:122-124`, quote test at `:131`); `scenes/road_reading.py:86-90`; `data/rules/budget.yaml:41`; `relief-l0.md:22-28, 110`. Caveat on "in the game": L0 asked the game's own check 139 lines through the game's gateway; no turn was played (`relief-l0.md:128`, "No game run was made"). With `condition_needs` false the check is never asked (`road_relief.py:115-116`) |

## 3. Missed, or put backwards

### 3.1 The fixed refusal is far wider than the object grammar (H1 and H4 understate it)

`engine/act.py:1157-1168`: after validation an act stands only if a listed change survived, a need was made, a
stand-in power applies, or the typed line matches the private-action word lists (`act_outcome.private_action`,
83 words in `data/rules/act.yaml:27-34`) or the body reading. Anything else gets "Your action could not be settled.
Nothing was spent or moved." before the die, whatever the ruling said. With c181's nulling that includes every act
whose ruling expressed its result as a place effect.

Probe at shipped values: "I juggle three apples for the crowd." (ruled a plain yes) and "I vault over the low wall."
(ruled a rolled attempt) both end in the fixed line with 0 minutes and no deed. The suite pins the same for "I take a
rubbing of the ivory plaque." (plain and rolled) and "I balance one copper on the slate slab."
(`tools/sim/improv_outcome_c201_test.py`, cases blank, rolled, coin). The rubbing is one of the frozen fresh cases
(T08). So the report's "two things that refuse honest lines by word patterns" is an undercount: live in this area
are the object grammar, the private-action list as a gate, the private-action list as a stripper (3.2),
`names_road_aid`, and the road option's quote binder (3.4). The act area's report has the gate; this report's H1
names only the grammar.

### 3.2 A word list removes the effect of a performance on a listener

`engine/act.py:842-847`: when the line matches `private_action(..., self_only=True)` the ruling loses every change,
need, use and stake and becomes an unrolled yes. Probe, shipped values, a baker present, the ruling supplied as
`warmer` on the baker on a performance check: "I sing a song for the crowd." and "I play a tune for the innkeeper."
are matched as wholly personal, are not rolled, and the baker's trust stays 50; "I serenade the crowd with a marching
song." is not on the list, is rolled, and trust goes to 60. Same ruling, different verb. The report mentions the
strip in one clause and lists no gap for it. The owner's 2026-11-23 playtest case was "a song and a pull to cover"
(`GOALS.md:159`).

### 3.3 A part of a place takes any state the ruling names, on any line (the false grant)

The object grammar covers things only. For a part (a gate, a door, a way) nothing compares the change with what the
player typed (`engine/act.py:596-613`: the kind it lands on and the state's name are all that is checked). Codex
wrote this up as "the unresolved authority problem" (`docs/design/59_deeds_and_earned_rewards.md:176-178`) and said
c183 would apply a check; no such check is on the shipped path. I ran doc 59's own reproduction at shipped values:
"I copy the date off the gate." with a supplied ruling `state blocked` on the gate leaves the gate blocked for 24
hours after reopen; with `barred` it is barred until undone. Only a line the private-action list matches is
protected ("I whistle a tune." with the same ruling changed nothing). The report lists no gap of this kind, and its
line "c181 takes away: an improvised act no longer bars a way" reads the wrong way round for a design: the live
writer for "bar the way" is the ruling's change list, ungated for parts and word-gated for things. Under the gate
as the owner changed it on 2026-12-01, "a line typed in good faith that is given a change it did not earn still
counts as an unauthorized change" (`docs/measure/62_trial/gate.md:78-79`).

### 3.4 The road option's quote binder is live for every player, and its failure is the fixed refusal

H8 files strict copies of the player's words as "measured, off" and names `road_reading.quoted` as the relaxed
binder. That binder is not behind `condition_needs`: `road_rescue.option` has no switch (`engine/road_rescue.py:70-83`),
so at any stop with a pending need the reader is told to copy the method verbatim (`scenes/road_reading.py:36-45`),
and a selected step that fails `fits` (`:93-104`: copy not a contiguous run of the line, or the step also carries a
mark, speech, item, ability, destination, ware, force or checks) is refused at `scenes/world.py:3986-3992`.
Probe in the shipped arm: a verbatim copy went on to the ruling; the copy "wedge a shoulder under the timber and
heave" ended in the fixed line with no ruling asked and 0 minutes; a verbatim copy with a reader's `mark` set did the
same. The report's path table (row 10) starts the step at `:4118` and skips this branch.

### 3.5 Two stores an improvised act writes today are not in the report's table

- **The world's deeds ledger.** An act that was rolled or changed something is published as an `acted` deed
  (`engine/act.py:1244-1250`; `engine/domain_events.py:591-604`), kept in the world state at a cap of 300
  (`data/rules/events.yaml:34-35`), read by the situation judge (`engine/events.py:465-472`), and a failed act's noise
  is added to the town's heat (`data/rules/reactions.yaml:86-88`). So section 1's "Nothing else is kept" is too
  strong. Probe: on a success the row's `what` is the engine's sentence ("The gate is barred now."), not the player's
  words; on a failure it is the player's words cut to 80 characters; on a refusal there is no row. The method is
  kept nowhere.
- **A loose thing's `data["part"]`.** The ruling's `moved` change writes it for every player (`engine/act.py:1355-1360`);
  probe: "I place the oak staff on the gate." leaves `part=feature:trading_square:gate` after reopen in an ordinary
  campaign. The fight's cover test reads it (`engine/battlefield_builder.py:129`). R2's "relations between things
  exist only in pilot campaigns" should say "relations with a consequence on opening". The things area's report
  covers this store.

### 3.6 A place's marks are not a home for an improvised act at all

R3 says marks "are now written only from the reader's `intent.mark`" and `engine/ruling.py:306`. For a step that
entered the ruling or the road's aid the reader's mark is dropped: `act.act` sets `_improv_outcome_checked`
(`engine/act.py:773-774`, also `scenes/world.py:4119`) and `scenes/world.py:4138` then skips `add_mark`. The c201
test asserts the reader's mark is absent in all 43 cases, the successful ones included. What is left is the mark of
a thing a ruling's need made (`engine/ruling.py:303-309`), taken off when the thing leaves. `add_mark` also writes to
`self.player.location`, not the acting character's (`scenes/world.py:4490-4491`).

## 4. Smaller notes

- Claim 8's probe is also evidence for H3: naming the help verb pays about 170 coins with no roll, and a real method
  that succeeds pays nothing. The need's text can call the holder something his name forms do not ("the traveler"
  against "the merchant"), and then even "I help the traveler." misses.
- R7's code citations hold (`engine/act.py:85-86`; `engine/ruling.py:156, 166`).
- The owner's rulings the report quotes were checked at the lines given: doc 72 items 5, 7, 9 and 10 (`:3749-3769`),
  D28, D30, D32, D34, D36 (`:3896-3903`), `GOALS.md:159, 162, 185`, and the owner's second, third and fourth changes in
  `docs/measure/62_trial/gate.md:57-104` (the first is above them). D30 ("new work replaces its predecessor") is as the report says.
- Docs spot-checked and found as quoted: doc 50:93-109; doc 59:174; doc 64:400-417, 476-509; `r1c-live.md:18-28`;
  `r1d-probe.md:18-22`; `fresh-cases-freeze.md:22-39`.
- Not checked: the always-on status of the features the report itself says it carried from doc 71; sections 5.2 to
  5.6 beyond the samples above; anything under `C:/Users/tstil/`.

## Changes

2026-12-22 02:41 +0000 | claude fable 5.2 | written as the fact check of the gm area's survey report, for the design session
