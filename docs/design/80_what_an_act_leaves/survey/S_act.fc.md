# act.fc: fact check of the act survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_act.md` against `/home/user/dnd_ai` at `51223b4`, 2026-12-22 UTC.
Read-only: I edited, created and committed nothing in the repository. Three untracked files appeared there while I
worked (`data/replay/unintended.yaml`, `tools/unintended_run.py`, `tools/sim/unintended_run_1000_test.py`); they are
another session's, not mine. Tests and probes ran one file at a time, each named `_test.py` so `simlib` kept its saves
and logs in a temp folder under scratch, with `MERAVIA_NO_SERVER=1`. In every probe the stand-in supplies the reading
and the ruling and the engine is real: a probe shows what the engine does with a given ruling, never what Gemma rules.

Marks: RUN (I ran it here), READ (I read the lines), COUNTED (a snippet or a search).

## 0. Verdict in short

- 14 load-bearing claims: 9 confirmed, 5 partly (claims 1, 5, 7, 8, 10), 0 wrong, 0 unverifiable.
- Every file and line I opened led where the report said. Its counts reproduce (30 words, 8 kinds, 191 places, 13
  filler words, 99 corpus lines) and so do its runs.
- Trust: high for what it states with a citation. Its weak side is its universal statements. Two are false as worded
  ("nobody remembers an act", "a ruling is kept before it is refused"), and it has a blind spot in `decide()` between
  the engine's check and the keep (`engine/act.py:842-860`), which holds two refusals that are live for every player
  and one rewrite of the ruling. Section 3 lists six things it missed. The two that matter most for HONOR: a cost
  whose `fail` is `object_breaks` is refused whole (3.1), and a need that shares one word with something already here
  is silently dropped (3.2). The two that matter most for REMEMBER: the reader's own `mark` is thrown away for every
  act (3.3), and a forceful act is already remembered by witnesses, as an assault (3.6).

## 1. What I ran

Scripts and outputs: `session-scratch/survey/act_fc_work/`.

| Run | Result |
|---|---|
| `tools/sim/improv_outcome_c201_test.py` | exit 0, 42 of 42 cases pass (`c201.out`) |
| `tools/sim/act_done_703_test.py` | exit 0, 6 of 6; its first two checks assert the unsettled line |
| `tools/sim/act_bounded_609_test.py` | exit 0, 12 of 12; lines 64-66 assert `works` is absent from the event |
| `act_fc_test.py` (`fc.out`) | the gate, the reuse, `object_breaks`, an unbound object change, a gesture and a song ruled `warmer`, believes twice then doubts, a need sharing a word with a thing here, a thing made then hidden, the reader's `mark`, the grammar's words on a person |
| `act_fc2_test.py` (`fc2.out`) | what the next act's request shows of a barred part; access open after barred; what the kept rows hold |
| `act_fc3_test.py` (`fc3.out`) | the same `afraid` ruling with and without the reader's mark of force: who remembers |
| `act_fc4_test.py` (`fc4.out`) | a need for a part sharing one name word with a part already here |
| Snippet, `world.loader.load_world()` and the data files | 191 places; 1 with `features` (tidepool_caves); 53 grow; 138 neither; 0 of the towns, cities, villages or places inside one grow. changes.yaml: 30 words, 8 kinds; person 18, object 6, part 2, resource 3, evidence 3, tie 2, condition 1, road 0. Corpus: 50 + 28 + 21 = 99; expect yes 29, cost 41, no 29 |

## 2. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | A yes or cost that keeps no change and makes nothing, on a line outside the private-action lists, ends as the fixed line with no roll, no time, no deed | **partly** | The core holds. RUN: a cost on dexterity, no change, no need, "I pick at the hinges of the double doors.": the fixed line (`act.yaml:24`), +0 minutes, the die rolled 0 times, no `acted` deed, no passage. `act.py:1167-1168`, `act_outcome.py:113-121`, `scenes/world.py:4130-4131` as cited; both tests pass. Off: the condition is wider than "not a word-list private action". The gate also lets through (a) speech addressed to exactly one person present (`act_outcome.addressed_step`, 79-103, which uses `addressing.TELLING` and the people here, not act.yaml's lists; the surveyor's own out5 shows "I tell the innkeeper I am a tax collector." told as "you speak"), (b) a forced talk's quoted words (`act.py:1160-1163`), (c) a stand-in for a capability the character lacks (`v.without`, 1167). And "nothing" is not quite nothing: the refusal writes a `refused` row on the turn's record and a line in the refusals log (`scenes/world.py:3128-3134`), and the ruling is kept. The report's body (1.5) has (a) and (c); the claim as listed drops them |
| 2 | `works` is required by the grammar for a yes or cost, never sent to the narrator, never written to a world store | confirmed | `act.py:229-230` (RUN: `yes requires ['sense', 'works']`, minLength 1); `act.py:1289-1296`; `act_outcome.py:106-110`; the 609 test passes. COUNTED readers of `.works`: `improv_material.py` and `owned_act.py` (behind `config.py:19-20`, off) and `tools/ruling_eval.py:470`. Three notes: the text is saved verbatim inside the kept ruling (`act_rulings`, `act.py:444`; RUN: every kept row holds it) and nothing reads it back; the contract does not require it (`contracts.py`, `works: str = ""`), nor does the relief shape for a road need (`act.py:242-247`); the corpus does read it once, `bounded` wants it non-empty on the two claim cases (`ruling_eval.py:466-470`), so the report's "it scores `works` not at all" (7.2) is slightly off |
| 3 | 30 words over 8 kinds; none on a road; pack, gear, coin and the character are no targets | confirmed | COUNTED by loading. `targets.py:66-123` builds rows for people, companions, parts, loose things within reach or carried, roads, situations and their parts, nothing else. RUN: the inn's five roads are in the list and no change variant of the grammar names one |
| 4 | A person outside a situation takes 7 words, a companion none; the grammar offers all 18 | confirmed | `act.yaml:113`; `act.py:610-613`. RUN: the grammar built for the inn offers 18 words on `p1`; the engine takes 7. A companion's row is kind person (`targets.py:81-85`), so the same 18 are offered on it (READ; not run with a companion) |
| 5 | `believes` or `doubts` writes one of four fixed lines and nothing of what is believed | **partly** | `situation_parts.py:1232-1238`, `situations.yaml:366-367` and `act.py:1385-1386` as cited: four lines for each word, eight in all, and no content. Off: it writes a row only the first time. The row's key is `about = act:<the person's own id>` (`act.py:1386`), and storage counts a repeat of the same kind and `about` up on the row already there, changing neither its words nor whose it is (`storage/campaign.py:1314-1331`). RUN: believes, believes, doubts on the innkeeper, three different lines: one row, still "The stranger has the right of it, I think", only its minute moved. So a doubt after a belief leaves the memory saying they believe. READ: a second character's act would count up on the first character's row |
| 6 | Change targets are codes of the list built before the ruling is asked, so a ruling cannot change what its own `needs` make | confirmed | `act.py:776, 191, 583-599, 935-936`; `contracts.py:2054-2056` raises on a code outside TARGETS (a retry, never a rebinding); the same list goes through `validate` (848), `make_needs` (935) and `apply` (1238). RUN: the corner table was made and nothing could be changed on it in that line |
| 7 | A ruling is kept before it is refused or resolved, reused on the same words, place, capabilities, time of day, loose things and named targets' states; parts are not in the key | **partly** | The key is as described (`act.py:325-343, 398-420`; 13 filler words COUNTED). The keep at 890-893 comes before the model's no, the engine's refusal and the gate in `resolve`. RUN: the same words got the fixed line again with no ruling call. Off: (a) it is not before every refusal. Five `unsupported` exits and three `refuse_for` exits sit above line 890; with shipped switches two are live, the `object_breaks` rule (855) and an unbound object change with nothing else standing (859). RUN: neither kept a row, and the unbound line asked the model again when typed again. Those refusals are not sticky and each repeat pays for a ruling. (b) what is kept is not always the model's answer: the place effect is stripped (832-833), and a line the private-action lists call wholly personal has its ruling rewritten to a plain yes with no change, need, use or check before it is kept (843-847). RUN: "I sing a song for the crowd." ruled a cost on performance with `warmer` on the innkeeper and a thing needed was not rolled, moved no trust, made nothing, and was kept as a yes with no changes. (c) the key also holds the step's place in its line, a later step's own words, a hash of the earlier steps not done, and a road need |
| 8 | An improvised act leaves no memory on anyone; `acted` is a ledger row and heat; the event carries no witnesses | **partly** | `reactions.yaml:86-88` and `act.py:1249-1251` as cited; `Reactions.memories` returns at `reactions.py:159-161`; the only writer of a `witnessed` row is `reactions.py:175` (COUNTED). Off: "no memory on anyone" has two exceptions. (a) a `believes` or `doubts` change writes a row on its target (claim 5). (b) a step the reader marked `force`, whose ruling applied afraid, angry, hostile, terrified, flees or surrenders to the named person, is judged an assault (`scenes/world.py:4134-4135, 5768`; `scenes/law_actions.py:455-482`; `law.yaml:68-70`; `reactions.yaml:29-33`). RUN: "I grab the innkeeper by the collar and glare at him." ruled `afraid`: without the mark nobody holds a memory; with it the innkeeper holds "The stranger laid hands on me." (trust 50 to 40) and the server and the cook each hold "Saw the stranger lay hands on the innkeeper." (trust 45). See 3.6 |
| 9 | By default no improv.yaml effect lands | confirmed | COUNTED: `land` is called at `world_improv.py:326` only, `answer_effect` at `scenes/world.py:3626` only, `offer_effect` at `act.py:1276` only, and it returns at `world_improv.py:269` unless the switch is on; the grammar adds `place_effect` only under the switch (`act.py:233`); `config.py:17`. `read_effect` has no caller. improv.yaml still prices a roll that has no check (`ruling.py:370-373`) and supplies the rest, camp and room words |
| 10 | A `hidden` thing is read by nothing shipped but the fade; absent from the target list, pick up and the narrator's ground list | **partly** | The reads are as cited: `objects.py:22, 207-217`; `targets.py:93`; `inventory_actions.py:749`; `markers.reading` and `markers.proposal` return nothing while `marker_relations` is false (`markers.py:33-35, 70-73`), so `markers.py:169` is not reached. Off: (a) `trim` reads a hidden thing for the place's cap of 12 as well as for the fade (`objects.py:309-315`). (b) the narrator is still told of it. A thing made for a need leaves its words in the place's marks (`ruling.py:305-306`), and hiding does not take them off: `_unmark` runs only when a thing is picked up, gone or destroyed (`objects.py:246, 291-292`). RUN: a candlestick made by a need, then hidden: state `hidden`, gone from the target list, and the next passage's request still carries "LASTING MARKS ON THIS PLACE (still there; mention them when they'd be noticed): a pewter candlestick: A tall pewter candlestick." The engine cannot see it and the narrator is told it is in plain sight |
| 11 | Only the four `shuts` states are read by any rule; barred, collapsed, dark and marked have no end | confirmed | `features.yaml:108-118` (hours 0 for those four, and for opened and cleared, which store nothing). COUNTED, every reader of a part's stored states outside the writer: `obstruction` and `open_now` and their callers (`part_actions.py:452, 766, 834, 839, 881, 973, 996`; `party_actions.py:1024`; `encounter_watch.py:227`; `crossings.py:96`; `material_declaration.py:137`), `battlefield_builder.py:127` (shuts only), the reuse signature (`targets.py:89-92`) and the narrator's part lines (`features.py:513-529`). RUN: a later ruling of access open takes `barred` off (the report had that as read, not run) |
| 12 | 190 of 191 places have no authored parts; a town or a building in one never grows parts | confirmed | COUNTED as above. A ruling's need can still add a part to such a place (`ruling.py:293`, no `grows_here` check), which is how the inn's doors exist in the probes; the narrator's and the player's naming do check it (`part_actions.py:719, 1088`) |
| 13 | An object change is dropped unless the player's line matches a verb pattern for that word; the startup check requires one | confirmed | `act.py:602-603, 738-739`; `act_object_scope.py:48-58, 75-79`; `act.yaml:36-61`; `act.problems` is in the startup check (`data_check.py:1006-1007`). RUN: "I slip the brass lantern behind the settle." with a correct `hidden_here` ruling is refused. It is stricter than a verb pattern: the whole line must be letters, spaces, commas, apostrophes, full stops and hyphens, begin with I or we, each clause begin with one of 53 verbs (COUNTED), and the thing be named by words that fit it alone (`act_object_scope.py:12-45`) |
| 14 | f613 live: 47 of 50, 27 of 28, 21 of 21 on sense in both passes, 198 of 198 valid, median 187 and 182 tokens, beyond 0; the tool stops at validate | confirmed | The document says so at `docs/measure/2026-11-12_phase2_pod.md:232-247` (one rented RTX 4090, the game at f613, 4cae7a5); I cannot re-derive a live figure here. `tools/ruling_eval.py:435, 458` call `act.validate`; COUNTED: no call of `act.act`, `decide`, `resolve` or `apply`. So a case counts as a yes on `v.ok`, before any of the three things `decide` and `resolve` can still do to it (the private-action rewrite, the `object_breaks` rule, the unsettled gate) |

## 3. Missed, or put backwards

### 3.1 A cost whose `fail` is `object_breaks` is refused whole (HONOR; live for every player)

`act.py:852-856`: when the ruling's fail is `object_breaks` and it is a cost or has a check,
`act_object_scope.load_bearing` must find a loose thing among `uses` that the player's line climbs, pulls, pushes, lifts,
hauls, drags, swings or leans on, by two patterns (`act.yaml:59-61`), or the whole act is `unsupported`, its valid
changes with it. RUN: "I bar the double doors with the oak bench.", a cost on strength, `uses` the bench, access closed on
the doors, fail `object_breaks`: "could not be settled", doors unchanged, the ruling not kept. The same ruling with fail
`time_lost` barred the doors. `object_breaks` is one of six fails the model is offered (`act.yaml:76-82`) and the natural
one for any act done with a tool. Pack items and gear are not targets, so a tool from the pack can never be the bearing
thing: READ, `load_bearing` returns nothing when no loose thing is in `uses`. This is a third word list that decides
an act (with the two in H4). The report's refusal table folds it into "nine other calls"; doc 70's S05 step g names it.
How often Gemma picks this fail is recorded nowhere I found.

### 3.2 A need that shares one word with something already here is dropped, and the act with it (HONOR)

`act.py:1090` skips a thing the ruling needs when `objects.find` finds one lying here, and `objects.find` takes one
shared name word as a match (3 points a word, 3 needed; `objects.py:225-236`; its neighbour's docstring says so,
`objects.py:61`). `ruling.py:288` does the same for a part through `features.find` (3 points for one shared word that
is not a kind word, `features.py:473-489`). RUN: with "the brass lantern" lying here, a ruling that needs "a brass
candlestick" made nothing and the act ended "could not be settled"; "a pewter candlestick" was made. With "the double
doors" a part of the inn, a need for "the back doors" made nothing and ended the same way; "the kitchen hatch" was
made. Every thing or part an earlier act made makes the next need more likely to vanish this way.

### 3.3 The reader's own `mark` is thrown away for every act (REMEMBER; a store the report does not name)

The reader already writes a free-text note of what a line leaves: "mark: if this action leaves a lasting physical
change in the place - marking trees, carving something, hiding an item, building a fire, setting a snare, clearing a
path - a short third-person note of it" (`scenes/world_prompts.py:53-55`; `ActionIntent.mark`, `contracts.py:481`). The
step runner keeps it in the place's marks (cap 12), which the narrator is sent as "LASTING MARKS ON THIS PLACE"
(`scenes/world.py:4138-4139, 4490-4495`), unless the step entered the act: `act.py:774` sets `_improv_outcome_checked`
on every step that reaches `act()`, succeed or fail. RUN: the mark "Initials are carved into the corner table." on an
`other` step whose act succeeded and made the table: not kept. The same mark on a step read as `look`: kept
("Remembered here: ..."), and it was in the next passage's request. So the one place where content can be stored today
(what was carved, where a thing was hidden) is cut for exactly the lines this work is about, and survives when the
reader files the same line under another kind. The report's store table (2.4) gives the marks one live writer, a
thing made for a need. GOALS.md:185 (f603) records that "the place's mark" is kept.

### 3.4 The next act's ruling is not shown what the last act changed (REMEMBER)

`targets.py:92` builds a part's line from its name and description only. Its states (barred, blocked, dark, marked,
lit) go into `state`, which only the reuse rule reads. A road's line does not say it is shut (`targets.py:105-107`); a
person's line carries no mood or trust (`targets.py:76-80`). The narrator's part lines and the old road ruling's
request do carry the states (`features.py:513-529`; `ruling.py:148`); `act.request` (`act.py:73-97`) does not. RUN:
after the doors were barred, the next request's row read "f1 the double doors: Two heavy oak doors." while the
narrator's line for the same part read "Closed now: The way to the double doors is barred." The ruling can know the
state only if the last passage happened to say it.

### 3.5 A second belief is not written; a doubt after a belief changes nothing (REMEMBER, backwards)

Claim 5 above. `act.py:1386` with `storage/campaign.py:1314-1331`. RUN.

### 3.6 A forceful act is already remembered by witnesses, as an assault (REMEMBER; against R1)

Claim 8 above. This is the one path where people who saw an improvised act keep a first-hand memory of it, with trust,
standing and heat following from reactions.yaml's `assault` row, and where the victim may fight back or a guard arrest
(`law_actions.py:472-481`). It is keyed on the reader's `force` flag and on six change words (`law.yaml:70`), two of
which a person outside a situation can take (afraid, angry). A design that passes witnesses on `Acted` (the report's
seam S6) has to meet this path, or a grab is remembered twice. GOALS.md:159 is the owner's row for it.

## 4. Smaller corrections to the report's text

- 1.7 and H2, "the refusal is sticky": true of the gate in `resolve`; false of the two refusals in 3.1 and claim 13,
  which are returned before the keep and ask the model again each time (claim 7).
- 1.7, "what is reused is the model's answer": not when the engine rewrote it first (claim 7 b).
- 1.4 and 1.5 go from the engine's check straight to the roll. `act.py:842-860` is not described: the private-action
  rewrite, the `object_breaks` rule, and line 860, which empties the ruling's `needs` when any object change was
  dropped as unbound and another change stood.
- 1.6 row 8: there is a twelfth call of `unsupported`, `scenes/world.py:3991`, for a road option the reading does not
  fit (the road trial's path).
- R2 and the canonical table: a hidden thing is still told to the narrator through its mark (claim 10 b).
- 2.2, believes: one row for each person, ever (claim 5).
- 7.2: the corpus reads `works` for the two claim cases (claim 2).
- For a baseline: the unsettled line is logged. `refuse_for` runs with `shown` true, so each one is a row of
  `logs/refusals.jsonl` with the reason "other: Your action could not be settled. Nothing was spent or moved"
  (`scenes/world.py:3131-3134`, READ). A live run can count them with no new code.

## 5. Not checked

- The table of the eight canonical lines (section 3) beyond the pieces my probes repeat: the gate, the two-line make
  then change, the verb list, hidden, barred then opened, the believes row.
- Sections 7.3 and 7.4 (play reports, cost and seconds), section 8 (prior attempts) and the doc 72 and doc 64 line
  citations. Spot-checked and found as quoted: GOALS.md:159, 185, 186, 269-270; doc 19:23-25 and 440-454;
  `llm/gateway.py:190`; `scenes/world.py:748-759, 5760-5773, 7339-7365`.
- Anything a live model would rule. Nothing here ran against a real model.
- I read the project's note on the owner's definition of the goal; it changed no verdict.

## Changes

2026-12-21 19:06 -0800 | claude fable 5.2 | written as the fact check of the act area's survey report, for the design session
