# Fact check of the reading survey

Checks `docs/design/80_what_an_act_leaves/survey/S_reading.md` against the checkout `/home/user/dnd_ai` at `51223b4`.
Nothing in the repository was edited, staged or committed. The full suite was not run.

**Result in brief.** No load-bearing claim is wrong. Eight are confirmed and six are right in the main and need a
qualifier (1, 2, 4, 5, 9, 14). Every line number I opened led where the report says. The report's inventory of ways an
improvised step misses the ruling is incomplete: section "Missed" lists six things, five of them reproduced by a run.

**How I checked.** `[read]` opened at the line. `[ran]` run on this checkout: the real engine, a stand-in model
answering with the reading I name (scripts in `session-scratch/survey/reading_fc_work/`, saves
and logs there too). A `[ran]` row shows what the engine does with a reading. It does not show what the 12B returns:
whether the real reader puts `checks` or a `mark` on an improvised step is still unmeasured (no stored reading in
`data/replay/interp_cases.yaml` holds a mark; one holds a check, and it is a talk).

---

## 1. The fourteen claims

| # | Claim, short | Verdict |
|---|---|---|
| 1 | One reading call, `ActionPlan`, exactly 41 kinds | partly |
| 2 | `other` has `fills=()`; only summary, checks, mark, force asked | partly |
| 3 | `on_other` hands the act two strings | confirmed |
| 4 | No step carries its own words | partly |
| 5 | A non-social check fully handles an other, look or search step | partly |
| 6 | The reader's mark goes to `PlaceState.marks` with no ruling | confirmed |
| 7 | Every plan with an `other` is audited | confirmed |
| 8 | Request size, 10,243, 3,200 tokens, 0.2, 3 tries | confirmed |
| 9 | The reader and the ruling get different lists | partly |
| 10 | 216 of 252; 47 wrong of 267; what the bench replaces | confirmed |
| 11 | 135 of 648 with correct readings; 120 against 158 | confirmed, as the documents state it |
| 12 | 14 intercepts, 23 repairs, 443 sites in 79 files | confirmed |
| 13 | A repair turns a shrine, altar or offering act into a prayer | confirmed |
| 14 | One reader unbuilt; stage 7; stage 4b; 0 of 24 and 0 of 109 | partly |

### Claim 1: partly

- Confirmed: `len(engine.actions.KINDS)` is 41 `[ran]`; `kind` is `Literal` of that table (`llm/contracts.py:468,472`);
  the call is `scenes/world.py:5238-5239`. The switches of `config.py:2,5-26,124` and the data keys cited are off; so
  are `data/rules/road.yaml:10` and `data/rules/combat.yaml:9` `[read]`.
- Off: three shipped exceptions to "the only reading call, returning `ActionPlan`, one of exactly 41 kinds".
  - With a creature, its fresh tracks or a just-lost quarry in play, the contract is `EncounterPlan` and the prompt
    `ENCOUNTER_SYSTEM` (`world.py:5175-5180,5193-5194`; `contracts.py:756-779`). The kind is then one of 9 quarry
    actions from a second table (`engine/actions.py:57-67`) or one of the 41, with required `summary`, `subject`, and
    `stop` or `purpose`. The report says this in its 1.3; the headline claim does not.
  - At a road stop where someone needs help, the request gains `ROAD OPTION attempt_aid` and every step's schema gains
    `road_option`, `method_source` and `road_method` (`world.py:5215-5220`; `scenes/road_reading.py:12-15,36-68`).
    Nothing gates it (`engine/road_rescue.py:70-83`); an aid stop is 10 of 100 road events that are not fights
    (`road.yaml:28`; `scenes/road_actions.py:651-655`). `[ran]`, staged by hand, every switch at its default
    (`probe5.py`).
  - A line with a party hint word, when the player has a party or stands in a guild hall, is read first by
    `party_intent` (`scenes/party_actions.py:88,106-114`). The report lists it in 1.4 as outside the ordinary turn; it
    is an intercept of the ordinary turn.
- Small: `config.py:3` `ACTION_CONTRACT_DISCOVERY` defaults **on** (`!= "0"`). It is read only inside the pilot's
  branch (`storage/campaign.py:402-407`), so it does nothing.

### Claim 2: partly

- Confirmed: `BY_KIND["other"].fills == ()` `[ran]` (`engine/actions.py:186-189`); the field notes ask every kind for
  force `:37-38`, summary `:39`, checks `:40-52`, mark `:53-55` (`scenes/world_prompts.py`). No field for a thing acted
  on, a tool, a manner or a purpose (`contracts.py:470-490`).
- Off, twice.
  - The grammar leaves every `ActionIntent` field open on an `other`, and the model uses one: 9 of the 27 stored
    `other` readings in `data/replay/interp_cases.yaml` hold a person's id in `target`, 4 of them with `force` `[ran:
    counted]`. The engine reads it (`scenes/check_actions.py:63-65`; `world.py:4134`).
  - At a road aid stop the shipped instruction asks an `other` for `road_option`, `target` (the holder's id),
    `method_source` (the method clause, verbatim) and `road_method` (`road_reading.py:36-45`).

### Claim 3: confirmed

`world.py:7356` is `act.act(self, self.acting, intent.summary or text, text)`; the act builds its own list at
`engine/act.py:776`. Two caveats.
- `on_other` reaches that line only after three word tests (camp, a rest of 12 words or fewer, a clue word;
  `world.py:7342-7354`). `[ran]` "I lie down under the table to hide" read as `other`: 65 minutes of rest, `act.act`
  never called (`probe4.py`).
- The step is on `ws.step` (`world.py:3984`) and the act reads its `target` once, to tell a ruling of a pending road
  need (`act.py:276`).

### Claim 4: partly

- Confirmed: `ActionIntent` has no source field (`contracts.py:470-496`; `getattr(step, "source", "")` at `:703,:708`
  finds nothing); `world.py:3976` falls back to the line. Grep: 33 assignments of `_source_clause` in 22 files. Each is
  in a module reached only under a switch that ships off (`world.py:4016` under `_local_route_blocked`;
  `scenes/investigation.py:483` needs a source that only `tools/investigation_start.py` makes), or is
  `scenes/inventory_actions.py:1963`.
- Off: one shipped exception. At a road aid stop the reader's `other` step carries `method_source`, the player's
  method clause copied verbatim, accepted when it is a contiguous run of the line's words
  (`scenes/road_reading.py:86-104`). The engine uses it to check the selection and to describe the step to the audit;
  the ruling still gets the whole line (`world.py:4125`).
- Also: a step past the 15th is told to copy its clause verbatim into `summary` (`world_prompts.py:13-14`), and the
  second reading's `references` carry `words` (`engine/interpreter_context.py:357-360`).

### Claim 5: partly

- Confirmed: `check_actions.py:109` sets `handled` for look, other and search; `:145-149` narrates and returns it.
  `[ran]` `{other, checks:[x]}` for stealth, lore, performance and perception: model calls `ActionPlan` and `Narration`
  only; `on_other` and `act.act` never reached (`probe1.py`).
- Off: not every non-social check. Insight with nobody targeted and no conversation partner adds no event
  (`:123-125`), the function returns False, and the step goes on to `on_other` and the ruling `[ran]`.
- The social checks do something the claim does not cover: see Missed 1.

### Claim 6: confirmed

`world.py:4138-4139,4490-4495`: the last 12, a duplicate dropped without regard to case, "Remembered here:". `[ran]`
mark saved, coins 1000 to 1000, no ruling asked. It is wider than stated:
- It is written for a step the game **refused**. `[ran]` a move to "the moon": "You don't know a way there from here."
  then "Remembered here: a flag planted on the moon", still in the save after close and reopen (`probe4.py`).
- It is written on wait and talk steps too `[ran]` (`probe2.py`).
- The condition has two flags, not one: `record_inspection`, and `_improv_outcome_checked`, which is set at
  `act.py:774` and at `world.py:4119`.

### Claim 7: confirmed

`engine/intent_audit.py:247-248` flags `other_intent`; `:353-356` meaning and compare; `:364-365` up to two proposals,
each a whole `interpret` (`scenes/audit_actions.py:145-149`). The golden rows match: inputs 27, 33 and 34 of
`stub_short` are interpret_action, audit_meaning, audit_compare, interpret_action, act_ruling, narrate `[ran:
recounted]`. `[ran]` compare yes: `ActionPlan, AuditMeaning, AuditVerdict, ActRuling, Narration`; compare no adds one
`ActionPlan` (`probe6.py`). Two limits:
- The flag is taken after the repairs and after `intent_audit.fix`. An `other` a repair re-typed is not audited
  (`[ran]` the shrine line with the audit on: no audit call), nor one `fix` dropped.
- A plan with a step that cannot happen skips meaning and compare and goes straight to up to two more readings
  (`:346,362-363`). `[ran]` three `ActionPlan`, then `Clarify`; nothing was done, the `other` included.

### Claim 8: confirmed

`len(INTERPRET_SYSTEM)` is 10,243 `[ran]`, equal to the system message recorded in `stub_short`. `interpret_action`
requests, system plus user: `stub_short` 31, min 11,761, median 13,093, max 15,939; `stub_party` 11, median 15,604, max
16,113; `stub_fight` 5, median 13,002 `[ran]`. So the low end is about 11,800, not 13,000. The recorded request holds
`max_tokens` 3200 and temperature 0.2. `llm/gateway.py:190` `retries=2`, the loop at `:274`; the same complaint twice
running, or a timeout, ends the tries early. These are stand-in sessions with a new character.

### Claim 9: partly

- Confirmed: reader, by name only: pack `world.py:5141`, ground `:5170`, key items `:5171`. Things carried in the
  hand, roads as roads and situations are absent (`world_prompts.py:79-123`). Ruling: `engine/targets.py:76-122` codes
  people, companions, parts, things within reach or carried, roads and situations.
- Off, twice.
  - The ruling **is** told the pack: its first twelve items and the worn gear, as words with no code
    (`engine/act.py:77-78,89`). That is what doc 72 says at `:200`; no change can land on one.
  - The reader's ground list leaves out every loose thing whose words are among the place's marks (`world.py:5170`,
    `lying_here`; `engine/objects.py:157-173`; doc 72 `:202`). `[ran]` a thing made as a ruling makes it is `o1` in the
    act's TARGETS and is named nowhere in the reader's request (`probe8.py`).

### Claim 10: confirmed

`docs/measure/2026-11-17_reading_baseline.md:11` (216 of 252), `:31` (other 14/20);
`docs/design/42_the_playable_hour.md:1131` (47 wrong of 267, one read a line, at 39b2355); `tools/interp_eval.py:181`
`AUDIT_ENABLED = False`, `:188-189` every `on_<kind>` a recorder, `:190` `run_checks` a no-op. The corpus now holds 326
cases; no live figure exists for it.

### Claim 11: confirmed, as the documents state it

`docs/design/engine_faults_c248.md:16-17` (135 of 648, on 45 of 216 lines; the game's reader 168);
`docs/design/77_engine_fault_fixes.md:710-711` (120 and 158 with the table off);
`docs/design/72_engine_plan/CORRECT_INPUT_TEST.md:13-15`. Not re-derived: the results are outside git. The documents'
own limits belong with the number:
- 216 AI-written lines on three seeds, a stand-in replay, AI judges, no live narration (`engine_faults_c248.md:22-23`).
- Run at b69da3c, before f880, f882, f885 and f887. It is not a measure of this checkout.
- Correct readings harmed **more** than the game's reader in town and on the road (51 against 42, 36 against 27,
  `:18-19`). The report's "about three quarters of the measured harm is downstream of reading" is its own inference
  from two totals, not a measured share.

### Claim 12: confirmed

`[ran]` `len(WorldScene.INTERCEPT_TABLE)` 14, `len(REPAIR_TABLE)` 23, `python tools/line_census.py` prints "443 places
in 79 files". The test's tables sum to 231 (`CENSUS`, `:115-133`) and 212 (`RAISED`, `:134-231`). One limit: the
census is a static count from each door. It follows the line into modules that run only under a switch that ships off
(`engine/markers.py` 17, `scenes/agreement_reader.py` 5, `scenes/placement_reading.py` 3, each checked at its gate), so
fewer than 443 sites act at shipped settings. How many is not counted.

### Claim 13: confirmed

`scenes/plan_repairs.py:94-95` (`PRAYING`), `:247-250`. `[ran]` `talk_to_deed` and the whole table on a scene: "I hide
my purse behind the shrine" and "I carve my initials into the altar" read as `other` become `pray`. So do "I snuff the
candle for the night" ("candle for") and "I knock the offering bowl off the table". Whole turn: `on_pray` ran, 15
minutes, one passage, no ruling, the reader's mark still remembered, and no audit call with the audit on (`probe3.py`).
The rule reads the step's summary and the line's clauses that share a four-letter word with it, and leaves a line
ending in a question mark alone.

### Claim 14: partly

- Confirmed: `docs/design/00_start_here.md:66` (approved 2026-11-22, never built); `72_engine_plan.md:1715` (stage 7,
  "Not designed"); `docs/design/64_rebuild_handoff.md:414,332,481` (0 of 24; 0 of 109).
- Off: doc 72 does not say 4b waits on the reader's contract. Lines `84` and `1712` give the reasons: the safeguard of
  intent is not designed, nothing was measured with a model, about twelve code paths would ignore a bar, and it needs a
  window on the card. Lines `3661-3667` name two candidate safeguards. Only the first needs the reader's contract to
  grow; the second is one small question asked after the ruling.
- The same documents qualify the failed front doors:
  - c200's control, which is not described as tying acts to phrases, also completed 0 of 24 (doc 64 `:477`).
  - 0 of 109 "is narrower than it is often quoted": inputs sent to that pilot's reader, attempts to find the controls
    among them, beside 204 inputs that worked by other routes (doc 64 `:844-846`).
  - Doc 70 `:508`: it "was a different front door and does not answer" whether the model fills typed slots with codes.
- Two slices of "the engine offers, the reader chooses" are in code: f881 (built, off, unmeasured) and the c210 road
  option (on at aid stops).

---

## 2. Missed, or the wrong way round

### Missed 1. A social check on an improvised step turns it into a conversation

`scenes/check_actions.py:111-122`: for persuasion, intimidation or deception, when the step has a target or a
conversation partner is present, the roll is made and the step's kind becomes `talk`, aimed at that person.
`[ran]` "I slide my staff through the handles of the double doors" read as `other` with `checks: [persuasion]`, the
innkeeper being the partner: "Persuasion: success", `on_talk` ran, the innkeeper answered, `act.act` was never called,
and "Remembered here: a staff barring the double doors" (`probe2.py`). A failed deception costs trust and files a lie
caught (`:169-178`). The report's "two paths around the ruling" and its H2 cover only the checks that are rolled and
narrated.

### Missed 2. The owner has already ruled on this ground, and the report cites none of it

- `GOALS.md:185` (f603, 2026-11-12): "Every improvised line outside a fight goes to the act's one ruling"; on a success
  the place's mark is kept beside the act's own changes; "a failed hide no longer leaves a mark".
- `GOALS.md:206` (f559): never rolled with no ruling, "an impossible act must not be granted".
- `GOALS.md:207`: "The engine should prevent impossible outcomes without preventing unexpected ones."
- `GOALS.md:269`: "this should be possible to create a real item for improvised acts".

The checks path breaks the first three. `[ran]` with the Stealth roll forced to fail: "Stealth: failure", then
"Remembered here: a purse hidden under a loose floorboard" (`probe7.py`). So the report's H2 and R2 are departures from
standing rulings, not open design choices.

### Missed 3. The reader's mark is kept when no ruling looked at the act, and dropped when one did

`world.py:4138` tests only that the act path was not entered. It never tests that the step stood.
- `[ran]` a refused move kept its mark (claim 6).
- `[ran]` a ruled and rolled act with a mark ("I whistle an old marching tune") wrote none, on "Attempt: failure" and
  on "Attempt: success" alike (`probe1.py`, `probe9.py`): `act.py:774` sets the flag before the ruling is asked.

For an improvised act that is ruled, reading writes nothing lasting at all. What lasts is the act's own, another
reader's area.

### Missed 4. The marks list: shared, read by the narrator alone, and it hides made things from the reader

- **Shared.** The same 12 slots are written by the act's ruling for a thing it makes (`engine/ruling.py:306`, called
  from `act.py:1124`) and for its word-read effects (`engine/world_improv.py:190`), by the pulse
  (`engine/pulse.py:885`; `data/rules/pulse.yaml:77`), road events (`scenes/road_actions.py:821`), finished contracts
  (`engine/stakes.py:185`), town memory (`engine/town_memory.py:63`) and wars (`engine/events.py:699,1238`). The
  oldest goes, whoever wrote it. The report's table names the reader as the only writer.
- **Read by three narrator requests only** (`world.py:507,537,4814-4839`). Not the reader's request, not the act's
  (`act.py:73-97`), not any speaker's. `[ran]` the reader's request held the mark's words only as a page excerpt for
  the next three lines, and not on the fourth (`probe8.py`). Doc 64 `:282`, "shown to the narrator and the reader",
  does not hold on this checkout.
- **Hides made things.** See claim 9: a thing a ruling made is told to the narrator through the marks and withheld from
  the reader's ground list.
- A mark is a bare string: no who, no when, no part of the place.

### Missed 5. A shipped precedent that the headline claims contradict

The report names `road_reading.contract` once, as a pattern (its 13.2). It is live for players, and it is the one place
today where an engine option is offered to the reader on an `other` step and bound by a loose copy of the player's
words.
- `[ran]`, staged by hand, every switch at its default: the request says "choose kind other, set road_option to
  attempt_aid, target to the holder, and copy the complete method clause verbatim to method_source", and the grammar
  gains those fields (`scenes/road_reading.py:12-15,36-68`; `probe5.py`).
- `fits()` accepts any contiguous run of the line's words and refuses a step that also carries force, checks, mark,
  speech, item, ability, destination or ware (`:86-104`). The dispatch then calls `act.act` directly, not `on_other`
  (`world.py:4122-4127`).
- Before that, `perform_road_aid` can settle the need from a word grammar, with no ruling
  (`scenes/road_actions.py:661-687,700-716`).
- It has live results (doc 64 `:529-532`): an exact copy was refused 4 times, the copy lacking the leading "I" in 5 of
  8 runs; bound on a run of words, 0 of 8 were refused; the ruling gave the same check for eight methods.

### Missed 6. Two more paths that lose a second or a repeated improvised step before it runs

- **A second marked act, or the same one again.** `engine/interpreter_context.py:234,246-247` records an `other` as a
  decision only when it has a mark or force. `same_choice` (`:281-296`) compares kind and referents, and an `other` has
  no referent. So a marked `other` within three lines of another counts as "a repeated mechanical choice": the line is
  read again with no history, and unless it is judged a plain repeat of the last line that reading replaces the first
  (`world.py:5263-5296`).
  - `[ran]` "I carve my initials into the table" after "I hide my purse under the loose floorboard": two `ActionPlan`
    calls (`probe4.py`).
  - When the second reading says the line only repeats, and the mark is worded differently from last time, the plan is
    emptied and the world asks instead (`world.py:5298-5304,3807-3812`). `[ran]` with a stand-in second reading, "I
    carve my initials into the table again": a `Clarify` call, nothing done. Not measured on the real model.
- **A step dropped as a restatement.** `intent_audit.fix` drops an `other` whose summary equals another step's
  (`engine/intent_audit.py:203-204`), before any flag is raised and with the audit switched off
  (`scenes/audit_actions.py:187`) `[ran]`. Measured: on correct readings it fired 3 times and added 3 harms
  (`docs/design/77_engine_fault_fixes.md:733`).

---

## 3. Smaller notes

- The report's 0.6 gives "the kind `other` 13 or 14 of 20". The baseline says 14 of 20; I found no 13.
- "326 stored steps" and "326 cases" are both true by coincidence: 326 cases, 326 dict steps in the plans of 298 of
  them, and 11 cases whose plan holds an entry that is not a dict `[ran]`.
- `on_other` is entered twice a turn when the ruling is asked (the operation stands down for the call and runs again);
  `act.act` returns once.
- Three untracked files appeared in the repository while I worked (`tools/unintended_run.py`,
  `tools/sim/unintended_run_1000_test.py`, `data/replay/unintended.yaml`). They are another process's, not mine.

## 4. What I ran

All under `session-scratch/survey/reading_fc_work/`, with `MERAVIA_NO_SERVER=1` and the saves
and logs folders set to that directory.

| Script | What it settles |
|---|---|
| `harness.py` | The shared stand-in, the spy on `act.act`, the spies on the handlers |
| `probe1.py` | Claims 5 and 6: each check on an `other`; a mark on a look; a ruled act's mark |
| `probe2.py` | Missed 1; a mark on refused, wait and talk steps |
| `probe3.py` | Claims 12 and 13: the two tables' lengths; the prayer repair alone and in a whole turn |
| `probe4.py` | Missed 6; a refused step's mark after reopen; the rest word list |
| `probe5.py` | Missed 5: the road option at default settings |
| `probe6.py` | Claim 7: the audit's calls for compare yes, compare no and an invalid step |
| `probe7.py` | Missed 2: a failed hide on the checks path and on the act path |
| `probe8.py` | Missed 4 and claim 9: who is shown a mark and a made thing afterwards |
| `probe9.py` | Missed 3: a ruled act that succeeds still drops the reader's mark |

Also run: `python tools/line_census.py`; counts over `data/replay/sessions/*/calls.jsonl` and
`data/replay/interp_cases.yaml`; a sum of the two tables of `tools/sim/line_patterns_648_test.py`.

Not run: the full suite, any test file, any real model.

Changes
- 2026-12-22 03:05 +0000 | claude fable 5.2 | first writing: fact check of the reading survey for the unintended-input design session
