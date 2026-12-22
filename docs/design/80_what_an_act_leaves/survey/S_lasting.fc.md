# lasting.fc: fact check of the lasting survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_lasting.md` against `/home/user/dnd_ai` at `51223b4`, 2026-12-22.
Read-only: nothing in the repository was edited, created or committed. `git status --short` shows three untracked
files that are not mine and were there when I resumed (`data/replay/unintended.yaml`, `tools/unintended_run.py`,
`tools/sim/unintended_run_1000_test.py`); I did not touch them. One early snippet imported `engine.domain_events`
from the repository root, which can refresh an ignored `__pycache__` file; nothing tracked changed.
Every run was made in a scratch copy of the tree (no `.git`, `docs`, `saves`, `logs`; a bare `git init` so the fence
test can list files), with `MERAVIA_SAVES` and `MERAVIA_LOGS` in scratch and `MERAVIA_NO_SERVER=1`. The copy is
deleted; the scripts and their outputs are kept in
`session-scratch/survey/_lasting_fc_work/probes/`.
In every probe the suite's stub supplies the reading, the ruling and the reply, and the engine is real: a probe
shows what the engine does with a given reading and ruling, never what the live model returns.

## 0. Verdict in short

- 14 load-bearing claims: 11 confirmed, 3 partly (claims 1, 11, 13), 0 wrong, 0 unverifiable.
- Every file:line I opened led where the report said (about 60 citations across code and data, and the GOALS.md
  rows 159, 164, 185, 186, 213, 224, 225, 226, 233). The four data switches and five environment switches of
  claim 12 were read in the files, not in prose.
- All six of the report's own probes reproduce line for line.
- Trust: **medium**. Nothing the report cites is false at the line cited. But the first half of claim 1 is false for
  a whole class of readings (3.1), and section 3 lists six things in this area that the report missed or put too
  strongly. Three of them change what a design can assume: an `other` step with a check is never ruled and its
  mark is kept unruled (3.1); a keyed memory row is re-dated with its first words, so a doubt leaves "convinced me"
  dated today (3.3); a promise is dropped whole by a word filter (3.4).

## 1. What I ran

| Run | Result |
|---|---|
| The report's six probes (`lasting_check_test`, `window_probe_test`, `lie_probe_test`, `mark3_probe_test`), copied unchanged | All exit 0 and print what the report's section 1.3 says: the carve gets the fixed line and leaves nothing but a kept ruling; the rope leaves an object, a mark, a journal row with `witnesses: []`, a deeds row, no memory row, no `lately` line, no news; the belief row is `experienced`, about `act:w1`; the second `promise_heard` row; 12 lines in the block; the assault control leaves both rows and the `lately` line |
| `tools/sim/claims_482_test.py` | ALL PASS, "no rule reads a claim (the fence)" among them |
| The fence's own node test over eight synthetic lines | Catches `m.kind == "promise_heard"` and `m.kind in ("told", "heard")`. Lets through `m.kind in memory.CLAIMS`, `r["kind"] == "told"`, `getattr(m, "kind") == "told"`, `"told" == m.kind`, a read by `source` or `about`, and SQL with a bound parameter |
| `fc_probe_test.py` (A, B, C, H, G, E, F) | A: `other` with a check never enters `act.act`, and the mark is written. B: a plain yes that only bows leaves no journal row and no deed. C: a ruled `broken` lands or not by the player's wording. H: "climb onto" refused, "climb on" ruled. G: the same unsettled words again cost no call and get the same line. E: a keyed row kept again keeps its first words, takes the new day, and stays out of the block. F: 9 journal rows in 16 turns |
| `fc_a2_test.py` | `other` with `[deception]` and its target present becomes a talk; the deed in the line is never ruled |
| `fc_d_test.py` | believes, then doubts, then believes of something else, on one person: one row, first words, times 3, re-dated each time |
| `fc_request_test.py` | A seen theft, pushed out of the 12-line block, is still in the reply's request as a `lately` line and a news line |
| `fc_scope_test.py` | 8 of 19 natural wordings let a ruling's change land on a loose thing |
| `fc_d1_test.py` | Outside this area: "I hold up the seal for Wenna and swear the north bridge is out." is taken by the `exit` intercept before any reading and walks the character out of town |
| Snippet over `brief.promised` and `brief.promise_kept` | Section 3.4 |
| Snippets parsing `reactions.yaml`, `standing.yaml`, `truth.yaml`, `memory.yaml` and the `Deed` classes | Claim 3 |

## 2. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | An `other` step that is not a camp, a rest or a reading of marks goes to `act.act`; its `Acted` carries no witnesses and no target at any of six sites | **partly** | Right: `on_other` is `scenes/world.py:7339-7356`; the six `Acted(` sites are the only ones (grep) and none passes `witnesses` or `npc`; `WorldScene.notice` (`scenes/world.py:245`) adds only `by` and `public_subject`; the class is `engine/domain_events.py:590-604` and defines no `victim_line` or `witness_line`. Off, twice. (a) `run_checks` runs before the handler (`scenes/world.py:4110`) and for kind `other` answers the step itself whenever a check gave an event (`scenes/check_actions.py:109, 145-149`). Probe A: `other` with `[stealth]`, `[perception]`, `[lore]` or `[performance]` never enters `act.act` (0 ruling calls, no journal row) and the reader's `mark` is written. Insight with a target is the same by reading (`:123-126`). With a social check and its target present the step becomes a talk (`:118-121`; probe `fc_a2`). (b) The deed is published only if the act was rolled or something was applied, made or fell (`engine/act.py:1244`): "I bow." ruled a plain yes shows "It works: you bow." and leaves no journal row and no deeds row (probe B). See 3.1 |
| 2 | The `acted` row is `ledger: true` and `heat: {event: true}`; with no memory entry `memories` returns at once | confirmed | `data/rules/reactions.yaml:86-88`; `engine/reactions.py:158-161`. Two details: `acted` is in `data/rules/events.yaml:34` `relevant_deeds`, so the ledger row also runs `events.after_deed`; and there are seven `Deed` subscribers, not six (`reactions.py:41` and `:44`, `first_note`) |
| 3 | 36 deed kinds; 21 leave a memory with the one it was done to; 3 with a bystander; 8 map to a standing deed | confirmed | Parsed: 36 kinds; 36 `Deed` classes in `domain_events.py`, one subclass elsewhere with the same kind (`scenes/work_barter.py:421`); `victim` 21, `witness` 3 (`theft`, `break_in`, `assault`), `unseen_victim` 1 (`theft`), `standing` 8, all eight present in `standing.yaml` `deeds`. Each of the 21 classes has its own `victim_line`. Conditions the count hides: `bribe` only with `worked_on_guard`, the two contract kinds only for the guild, and `standing.report` returns nothing with no witness unless the deed is public (`engine/standing.py:121`) |
| 4 | `lately` lists a journal row only if its kind is one of seven public kinds or its data holds witnesses | confirmed | `engine/truth.py:572-578`; `data/rules/truth.yaml:52` (seven kinds). Further filters at `:570`: the actor is a character of the scene, the place is in this town, 10 days, a non-empty text; and `:558` nothing in a danger place. One thing the report says beside this is wrong about the narrator: see 3.5 |
| 5 | A ruling with no road relief, placement, opening, place_effect, moment, lacked power, thing made or change gets the fixed line | confirmed | `engine/act.py:1167-1168` and `:1240-1241`; `engine/act_outcome.py:113-121`; `data/rules/act.yaml:24`. Probe reproduces. It is not the only way to the line: `act_outcome.unsupported` has 11 call sites in `act.py` (830, 850, 855, 859, 889, 916, 1146, 1148, 1168, 1182, 1241) and one at `scenes/world.py:3991`. Off the road, 855 and 859 are the ones that bite: see 3.2. The same words again are answered from the kept ruling with no call and the same line (probe G), as the report's 5.1 says |
| 6 | `works` is required by the grammar and never placed in the narrator's event in default play | confirmed | Required at `engine/act.py:229-230` (`minLength: 1`); the pydantic field itself defaults to `""` (`llm/contracts.py:1996`), so only the grammar asks for it. Reads: `engine/improv_material.py:72, 87` and `engine/act.py:883`, reached only through `act.py:866` and `:876` (`config.py:19-20`, both default off). Every other mention blanks it (`act.py:873`; `improv_material.py:116, 126, 143, 178`; `owned_act.py:88`) or leaves it out of a dump (`scenes/contract_ruling.py:69`). The success event (`act.py:1289-1296`) and the failure's (`:1299`) hold none of it. It is saved in the kept ruling (`_to_refs`, `act.py:360`) |
| 7 | A townsperson keeps at most three claim rows a reply: a name, a promise (importance 2, no about), `remember` (importance 1, no about) | confirmed | `npc/life.py:689-694, 703-706, 707-710`, as cited. Beside the claim rows a reply also moves trust, `met`, `knows_as`, `last_talk_at` and the journal note, and a failed deception leaves a first-hand row (`scenes/check_actions.py:177-178`; `reactions.yaml:77-79`). The promise passes a filter the report does not mention: 3.4 |
| 8 | No game file may compare a memory's kind with the four claim kinds: a test scans every game file | confirmed | `tools/sim/claims_482_test.py:95-114`; `engine/memory.py:15`. Ran: passes. It is a spelling check, not a rule: it sees an attribute compare against string constants and two SQL spellings, and `engine/memory.py` is exempt (`:97`). See the table in section 1 for what passes it. The rule behind it is the owner's (GOALS.md:225) |
| 9 | A reply's request shows the last 12 non-own-life rows of the 24-row window, in row order, no retrieval by meaning | confirmed | `npc/prompts.py:422-423` (default `last=12`; the one call for a reply is `:498`); `storage/campaign.py:211, 1370-1372`. Probe reproduces. Read it as a statement about the block `YOUR MEMORIES OF THEM`, not about the whole request: the report's 0.4 says a defining memory "drops out of the reply's request", and for a seen deed it does not. See 3.5 |
| 10 | A ruled belief is an `experienced` row from a four-line pool with the doer's slot and nothing of what is believed | confirmed | `engine/situation_parts.py:1232-1238`; `data/rules/situations.yaml:365-367` (four lines for each word); `engine/act.py:1385-1386`. `ActChange.about` ("the code of the evidence it is about", `llm/contracts.py:1961-1967`) is in the grammar and `_person` ignores it. It is worse than holding nothing: 3.3 |
| 11 | Same holder, kind and non-empty `about`: not inserted, `times` incremented, text left as it was | **partly** | `storage/campaign.py:1321-1334`, as cited. Off: the UPDATE at `:1332` also overwrites `day`, `turn` and `minute` with the new memory's and raises `importance` to the larger of the two. Only `text`, `subject`, `source` and the row's id stay. Probe E: after a second keep the row reads times 2, day 9, minute 12000, with the first day's words. Two more facts: `deed:trade:` rows match on subject and text as well when `inventory.yaml:15` `verify_purchase_authority` is on (it is false); and a hire's keyed memory goes the other way, its text replaced (`engine/party.py:363`; `storage/campaign.py:850`) |
| 12 | `recall.attributed` and `decide_then_speak` ship false; five `DND_` switches default off; `assault.needs_effect` ships true | confirmed | `data/rules/memory.yaml:47`; `data/rules/reply.yaml:8`; `config.py:17, 23, 124, 25, 7`; `data/rules/law.yaml:69`. No launcher sets a `DND_` switch (`play.bat`, `nightrun.bat`, `eventrun.bat`, `runfull*.sh`: grep empty), and `tools/run_suite.py:331-332` strips them for tests |
| 13 | No obligation family holds a promise the player makes to a person; ten families; a talk records only the person's own offers | **partly** | The ten families are `data/rules/obligations.yaml:10-80`; `scenes/world.py:6136-6145` records the person's offers; none of the 14 `obligations.open_` call sites (listed by grep, by the family each names) is reached from a promise the player speaks unasked: each sits in a purpose-built handler (a person's offer recorded, a yes to it, a sale's card, a bribe's coin, a companion's errand). Off: `contract` is the character's undertaking to a named person ("theirs to the holder, for a contract", `engine/obligations.py:33`). A yes to a person's request, read as `accept_quest` (`scenes/guild_actions.py:465-475`) or clicked in the pane (`:306-309`), closes the request as taken and opens a contract held by that person (`:882-893`); it ends fulfilled, broken (`abandoned`) or released, and the hand-in and the walking away are deeds with memory, trust and standing (`reactions.yaml:65-72`). `agreement` (lodging, switch off) names the character as performer. So the engine already has a promise that is kept or broken. What it lacks is opening one from what the player says unasked |
| 14 | `Entity.deadline` and `Entity.tags` are on every row and no rule acts on either | confirmed | `core/models.py:334, 337`; `engine/entities.py:207`; `storage/campaign.py:537-540`; `engine/purchase_writes.py:33`; also compared in `scenes/contract_ruling.py:197` and `scenes/contract_physical.py:391` and written by `storage/migrations.py:223`. No caller passes `deadline=` or `tags=` to `entities.begin`. A thing's use words live in `data["tags"]` (`engine/objects.py:111`), which is another field |

## 3. Missed, or put too strongly

### 3.1 An `other` step whose reading carries a check is never ruled, and its mark is kept unruled

`scenes/world.py:4110` asks `run_checks` first. For kinds `look`, `other` and `search` it starts with `handled = True`
(`scenes/check_actions.py:109`), appends an event for stealth, perception, lore and performance (and insight when
someone is aimed at), narrates them and returns true (`:145-149`), so `on_other` is never called. The step never
set `_improv_outcome_checked`, so `scenes/world.py:4138-4139` writes the reader's `mark` to the place.

Probe A, four turns, each "I creep along the wall and tie a cord across the ... door." read as `other` with one check
and a mark, with a ruling ready that would have made the cord a thing:

- `act.act` entered: no. Ruling calls: 0. Journal rows added: 0. Objects made: none.
- Shown: the check's own line where it has one ("Perception: success", "Lore: success", a tips line for the
  performance, which paid the character 24 copper), a passage, and
  "Remembered here: a cord tied across the stealth door".

So the two paths are the reverse of what one would want. The ruled path throws the reader's mark away
(the report's 5.6); the unruled path keeps it as the only trace, with no thing, no deed and no journal row behind it.
The reader's own prompt pairs the two: it lists "hiding an item, setting a snare" as marks
(`scenes/world_prompts.py:53-55`) and "sneaking, hiding" as stealth (`:45`). A purse "hidden under the board" this way stays in the pack while the
narrator is told from then on that it lies under the board.

The mark list is one FIFO of 12 (`scenes/world.py:4493`) shared with the engine's own lasting marks: a settled
matter (`engine/town_memory.py:62-63`), a job done (`engine/stakes.py:185`), war damage (`engine/events.py:699, 1238`),
the pulse (`engine/pulse.py:885`), the road (`scenes/road_actions.py:821`). Twelve unruled marks push those out.

`turn.md` 3.2, `reading.md` and `things.fc.md` have the diversion itself. What it does to lasting state is here.

### 3.2 A ruling's change lands on a loose thing only when the player's sentence has one of a few shapes

The report's 1.1 lists what an act can make true "exhaustively" and reads as if the change word were enough. For a
loose thing it is not: `engine/act.py:602-603` drops the change unless `act_object_scope.allows` finds the typed line
to be "I <verb> <the thing's own name> ..." in one of the forms of `data/rules/act.yaml:36-61` (53 verbs; forms:
broken 3, destroyed 3, mended 4, moved 1, hidden_here 1, found 1). No switch guards it (`source` is the typed line
whenever `objects.yaml:21 marker_relations` is false, `act.py:831, 848`). `gm.fc.md` claim 5 confirms the same.

Through the turn, with one ruling (`broken` on the oak table, a plain yes):

| Typed | Outcome |
|---|---|
| "I stomp on the oak table until a leg cracks." | fixed line; table still `here` |
| "I kick the leg off the oak table." | fixed line; table still `here` |
| "I break the oak table." | "the oak table is broken now."; journal row; state `broken` |

Asked directly (`fc_scope_test.py`), 8 of 19 wordings land. "I quietly hide the brass key under the loose
floorboard", "I slip the brass key under...", "I take the brass key and hide it...", "I throw the brass key into
the forge fire", "I carefully break the oak table" and "I nail the oak table's leg back on" are all dropped.

Two routes to the fixed line follow from this and are not in the report: `act.py:857-859` (every change dropped as
unbound and nothing else stands) and `act.py:852-855` (a rolled act whose chosen failure is `object_breaks` and whose
line does not match a `load` form). Probe H: the same ruling is refused for "I climb onto the long bench." and
rolled for "I climb on the long bench."

### 3.3 A keyed row is re-dated with its first words; a doubt leaves "convinced me" dated today

Claim 11 and the report's 6.9 say the first words stand. Two things make it worse than that.

The belief row's key is `act:<person>` for both words, whoever acted and whatever it was about
(`engine/act.py:1386`). Probe `fc_d_test.py`, one person, three acts on three days:

| Act | Row afterwards (the only row) |
|---|---|
| believes ("...swear the miller is a thief") | "{them} convinced me", times 1, day 1 |
| doubts ("...admit the seal is a child's toy") | "{them} convinced me", times 2, day 2 |
| believes ("...swear the well is poisoned") | "{them} convinced me", times 3, day 3 |

After the doubt, the block the next reply is given reads "earlier today: The stranger convinced me". The row is not
empty of content: it is false, and freshly dated. The deeds ledger holds "the farmer is doubts now." beside it.

Recall order is by row id, not by the refreshed minute (`storage/campaign.py:1371-1372`; `npc/prompts.py:423`). Probe
E: a keyed row kept again after 13 newer rows comes back as times 2, day 9, minute 12000, first words, and is
**not** in the 12-line block. "The same deed again counts up" buries the repeat instead of bringing it forward.

Keys in use today, for whoever designs seam 2 or 5: a belief `act:<person>`; a deed `deed:<kind>:<item or lock or
target>` (`engine/reactions.py:163`), which for an `acted` memory entry would be `deed:acted:` for every act with no
target; a moment `moment:<id>:<start minute>` (`engine/moments.py:293`), the one writer that keys each happening
apart. Hires use the opposite rule: a keyed memory's text is replaced by the newest (`engine/party.py:363`).

### 3.4 A promise is asked for by a word list and then dropped whole by a second word list

The report's 1.2 has the first list (`engine/brief.py:89-93`; `data/rules/brief.yaml:46-47`). It does not have
`promise_kept` (`engine/brief.py:96-109`, applied by `llm/contracts.py:424-433`), which keeps the reply's
`they_promised` only as its first clause and returns nothing at all when it runs past 16 words or holds any of
`none, nothing, empty, no promise, prompt, instruction, instructions, schema, json, placeholder, n/a, note:, wait,,
user` (`brief.yaml:50-53`). The filter was written to stop the model's notes to itself (698 of 707 replies on one
night, the comment says). It also stops ordinary promises:

| The reply's `they_promised` | Kept |
|---|---|
| "ten ore by week's end" | "ten ore by week's end" |
| "to say nothing of this to the watch" | nothing |
| "to bring back the empty casks by dusk" | nothing |
| "to follow my instructions to the letter" | nothing |
| "that none of my sheep will be harmed" | nothing |
| a 26-word promise with three parts | nothing |
| "to guard the mill tonight. And to mend the wheel tomorrow" | "to guard the mill tonight" |

And the asking: "You have my oath: the debt will be paid." and "Count me in, the wolves are as good as dead." hold
none of the words, so the reply has no field to put a promise in. "I'll have an ale." does.

### 3.5 For a seen deed the 12-row block is not the whole request; and the narrator is never given `lately`

The report's 0.4 and 6.3 say a defining memory "drops out of the reply's request" after 12 newer rows. Its window
probe wrote rows with `memory.keep` and read only `prompts.memories`. With a real deed (`fc_request_test.py`: a theft
published with its victim as witness, then 13 newer rows, then a talk whose whole request is captured):

- same day: the cup is not in the block, and it is in the request twice, as
  "- today: the stranger took a silver cup from Wenna Tull" (`lately`) and
  "- Ironbound Vanguard was seen stealing a silver cup in the temple of Parth." (news);
- eleven days on: the `lately` line is gone and the news line is still there (news keeps 45 days,
  `data/rules/pulse.yaml:84`). Trust stood at 37 at the end of the run, and the same-day request's person line
  says "You are wary of them".

So a purpose-built deed has three carriers into a later reply besides the block: `lately` for 10 days, its tale in
the news for 45, and trust. The news line names the character by their real name in the same request that says
"you don't know their name" (the report notes the cause at `engine/standing.py:139-140`).
What this changes: "recall is the last twelve rows" is the whole truth only for claim rows (a promise, what was
told), which have no second carrier. An improvised act that changed no person has no row and none of the three.

The report's row D ("words to speakers and the narrator") and its section 3 ("known to its witnesses and the
narrator") are true of the tags and false of what is sent. No narrator request reads the facet: `lines("lately")`
is called nowhere, `view.text()` is used only for townsfolk, banter, Maren and hires (`scenes/world.py:6256`;
`scenes/banter_actions.py:61`; `scenes/mentor_actions.py:299`; `scenes/party_actions.py:854`;
`scenes/quirk_actions.py:298`), and the narrator's request takes `happenings`, `news` and the streets
(`scenes/world.py:4816-4822`; `engine/moment_prompts.py:43-44`). `narration.md:163-166` says the same. Giving
`Acted` witnesses would put an improvised deed in front of those witnesses when they speak, and still not in front
of the narrator.

### 3.6 Stores, caps and a switch that sections 2 and 7 do not list

- `PlaceState.ground` (`storage/campaign.py:72`): pack items left at a place by a drop. Gone after 3 days
  (`data/rules/inventory.yaml:5`; `engine/inventory.py:743`). It is where "I leave my lantern by the gate" lands
  when the reader calls it a drop, and it is ten times shorter than the 30 days of a ruled thing. `things.md` has
  it; the lasting report's table of stores does not.
- The kv row `act_pending`: acts waiting for a ruling, 3 a character, 3 tries, lapsed after 12 hours
  (`data/rules/act.yaml:105-110`). It is the one place "awaiting interpretation" (GOALS.md:213) is kept.
- `data/rules/objects.yaml:21` `marker_relations: false` (c151; `engine/markers.py:190-209`): a typed record on a
  thing of who placed it, against which anchor, in what relation and posture. Built, off, and absent from the
  report's section 7, though it is the nearest prior attempt at "a thing put somewhere on purpose". `gm.md`,
  `act.md` and `history.md` list the switch.
- The `contract` family as the existing kept-or-broken promise (claim 13).
- A plain yes that only gestures leaves no event of any kind (claim 1, b). The report's 5.9 says this of an
  unsettled act only.

## 4. Smaller points

- 6.6 (a busy day pushes a seen deed out of `lately`): not shown by anything I ran. My 16-turn session wrote 9
  journal rows (`state_changed` 4, `acted` 3, `trust` 1, `visited` 1). A long talk day could still fill 150 rows with
  trust steps; it needs a count on a real play before a design leans on it.
- The report's probe 3 (a lie told as an act, moving `believes`) needs a reading with no check. With `[deception]`
  and the person present the same line is a talk (`fc_a2`): the whole line is handed to the person as what was said,
  the forged warrant is never ruled into being, the verdict "You believe them" is in that one request, and the only
  row left is the reply's own `remember`. The reader's prompt asks for that check on "lying, bluffing, pretending
  to be someone" (`scenes/world_prompts.py:44`), so on the live model the talk path is the likelier one. That is a
  reading of the prompt, not a measurement.
- `data/rules/truth.yaml:53-54`: the `interpreter` and `audit` rows sit under `lately:` instead of `profiles:`.
  Nothing reads them as profiles (no `view(..., "interpreter")` call), so it is dead data, not a fault in play.
- Owner rulings in scope that the report does not cite: GOALS.md:269 (review Q33, "this should be possible to create
  a real item for improvised acts") and GOALS.md:193 (f619, "A consequence is the engine's to say and no ruling's
  to remember").
- Outside this area, seen while probing: the `exit` intercept (`scenes/exit_actions.py:19, 46-64`) took "I hold up
  the seal for Wenna and swear the north bridge is out." before any reading; the turn log says `handled_by: exit`,
  and the character was walked onto the road into a road event. `turn.md` has the intercept with another line.
- Not checked: the report's doc quotations (docs 42, 59, 64, 70, 71, 72, 73) except where a GOALS.md row repeats
  them; section 2 rows C, F, G, J, K and M beyond the lines the claims touch; sections 8 and 9 beyond the lines
  cited above; anything on a real model.

## Changes

2026-12-22 03:08 +0000 | claude fable 5.2 | written as the fact check of the lasting area's survey report, for the design session
