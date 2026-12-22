# Completeness critic: what the fifteen survey reports missed

Written for the designer of the unintended-input architecture. I listed `engine/`, `scenes/`, `llm/`, `storage/`, `npc/`,
`services/`, `core/`, `character/`, `world/`, `ui/`, `data/rules/`, `tools/` and `docs/design/`, counted how often each file is
named in the thirty report and fact-check files, read the "Not read" list of every report, read the modules and documents below
myself, and settled each disagreement from the code. Marks: `[read]` I read the lines, `[grep]` a search over the tree,
`[live]` counted from the session's own live records, `[doc]` a document says so.

## 0. Three things to know before anything else

1. **The tree moved under the survey.** Every report says HEAD `51223b4`. HEAD is now `d3527ac`, four commits on: f1000 (a
   runner, `tools/unintended_run.py`, and 45 scenarios, `data/replay/unintended.yaml`), f1009, doc 80
   (`docs/design/80_what_an_act_leaves.md`, a design already written on this survey) and f1001 (`engine/lasting.py`,
   `data/rules/lasting.yaml`, called by nothing in play). `scenes/world.py` is unchanged, so the reports' line numbers there
   still hold `[read: git log, git show --stat]`.
2. **Live records now exist and no report used them.** No report ran a real model. The f1000 baseline is in
   `docs/design/80_what_an_act_leaves/runs/base2` (45 scenarios, every model call with its raw answer, Gemma 4 12B on a
   rented RTX 4090 that ran at about the owner's card's speeds: 97 answer tokens a second on the ruling against the
   profile's 102.9). I
   counted them with `session-scratch/critic_work/live_counts.py`. They answer five of the survey's
   open questions and overturn three of its emphases (section 5). Doc 80 as it stands in the working tree has since
   counted the same run for reading and routing; what is added here is what the reader put in each field, why the audit
   said no, and the shape of the rulings.
3. **Coverage, by count.** Never named in any report or fact-check: 78 of 210 files in `engine/`, 25 of 105 in `scenes/`,
   54 of 117 in `data/rules` and `data/runtime`, 23 of 93 design docs, 29 of 85 tools outside `tools/sim`. Most are rightly
   out of scope (balance, classes, loot). The ones that are not are below. The lists are
   `session-scratch/critic_work/cov_*.txt`.

## 1. What no report covered

### 1.1 Read by me, with what each adds

**A. The fight.** `scenes/combat_scene.py:173-185, 609-667, 861-901, 1036-1136`, `engine/combat_improv.py` (whole),
`data/rules/combat.yaml:92-140`, `scenes/combat_prompts.py:5-45`, `docs/design/43_combat_on_the_ruling.md`. Every report left
it to another: turn read "`turn` and `_take_turn` head only", reading skipped "the fight's reader beyond its call site",
narration read 45 lines, things and trace named it out of scope, `services/fight.py` (1,276 lines) is named nowhere.
What it adds `[read]`:
- A typed line in a fight never reaches `act.act`. Order: an item for an ally, order words for companions (five regexes,
  one order a turn), a bystander's answer, then one model call `combat_interpret` into `CombatIntent`, ten kinds
  (`llm/contracts.py:1425-1435`).
- Kind `other` is not ruled by a model. `read_effect` picks one of eight effects by embedding likeness to each effect's
  `about` text (floor 0.3), else by word list, else `distract`. `combat_improv.resolve` rolls on the better of dexterity
  and intelligence (base 60, 10 to 90, minus 20 on poor ground) and applies a fight-only status or position. A failure
  leaves the fighter exposed.
- There is no sense check: nothing typed in a fight can be ruled impossible. There is no target but a fighter or a zone:
  "A fight has no list of things" (doc 43). Nothing durable is written. What was barred or left before the fight is read
  once, as a zone tag at the opening (`engine/battlefield_builder.py:127`), by reading `now_of` directly.
- In the mentor's fights flight, taming and talk at a foe are refused before anything is tried (`combat_scene.py:1138-1157`).
- Doc 43 (2026-11-23, "Nothing in it is built") already holds a plan: the fight's reading rules, with closed lists
  `uses`, `on`, `does`; the engine sets the odds; a table of creature traits. Doc 80 section 7 lists fights as out of
  reach; neither it nor the survey says doc 43 exists as the starting point.

**B. The page.** `ui/console.py` (1,105 lines: "not read" in turn and narration, named nowhere else), `ui/gui/projection.py`,
`ui/gui/bridge.py:26-29`, `scenes/standing_actions.py`. What it adds `[read; live]`:
- A player receives five layers: story (`narrate`, `say`, `npc_says`, `dialogue`), `note` (printed as `[text]`), `ledger`
  (a small `· text` line; in the window a ticker under the status strip "where it stays until the next line is typed"),
  `wait`, and panes (shop, gear, inventory, stash, character, map, board, places, party, quests, standing). A pinned pane
  runs again after every turn. All output is held on the operation and shown only when it commits.
- What an improvised act shows today, from the live records: (a) honored through a need: ledger "Remembered here: ash
  quarterstaff: A sturdy wooden staff for martial use.", then a passage (A01); (b) the note "[Your action could not be
  settled. Nothing was spent or moved.]" followed by an unrelated passage about the room (B09); (c) an ask-back the model
  wrote, shown as narration: "Do you mean to search for a stray dog, or are you describing a memory?" (E01), or the fixed
  "I'm not sure what you meant. Could you say it another way?" (B02, B15); (d) ledger "Attempt: failure", then a passage
  (A09); (e) a native handler's note: "You aren't carrying that." for a staff in the hand (A02); (f) a no, as a passage
  with no note (G01, G02); (g) a refusal and a false record on one page: "[You don't know how to make that. ...]" then
  "· Remembered here: built a small fire in the hidden hollow" (F06).
- No pane and no command lists what stands in a place or what a character has left where. `#journal` lists people,
  things learned and "ITEMS DELIVERED OR LET GO". A staff left in door handles simply stops being in the inventory pane.
- `#rumors` and `#correct <n>` already let a player see a tale told of them and set a false one straight, on a
  persuasion roll (`scenes/standing_actions.py:106-166`). It is the one shipped way a player corrects a false record.
- Each seat is sent only its own receipts (`projection.public_receipts`, lines 13-17). A second player in the same room
  sees nothing when the first acts; they learn of it from their own next passage or refusal.

**C. The owner's rulings on the first case, and the rehearsed design behind them.** `docs/design/72_engine_plan.md` sections
8.1, 8.3, 8.6, 8.15 and 11.1 items 5 to 18 with the D table (lines 1793-1835, 1928-2124, 2359-2436, 3186-3440, 3736-3900).
By their own lists, plan72 did not read 8.3, 8.5, 8.6, 8.7, 8.10, 8.13 or the body of 8.15, and things did not read 8.7,
8.9 to 8.11, 8.13 or 8.15 in detail. What it adds `[read]`:
- "Doors get two sides" (item 8). "The outside player should be able to approach the barred face, discover that crossing
  fails, walk around by the other entrance, and then pull the staff from the inside. Their ability to walk around must
  not let them take the staff while they are still standing outside." (8.1). The design: a part graph with a hub,
  `beyond`, `inside`, `standing_face` near or far, `route`, `with_it` (8.3).
- "Ordinary travel needs a usable exit ... typing 'travel to town' should encounter the same obstruction as walking out"
  (item 17). The design: `way_out` and `stopped_leaving`, asked at three places before anything is charged
  (`travel_route`, `leave_by`, `on_explore`), run in a scratch copy (8.15).
- The Chalk Door stays another way in; Detect Magic senses the staff through barred doors, "Learning that it runs
  through the handles requires further evidence, and taking it requires physical reach" (items 16, 18).
- "show what a character without either magical ability can do when the only known exit is blocked. That makes any risk
  of stranding a player visible before release." The word "strand" is in no report and not in doc 80.
- D17 (a walk stops at the barred shortest way until the player names another), D20 (a thing that keeps a state is
  protected from age and the cap), D44 (ask on a true pick-up tie; protect a keeper from an accidental pick-up), D46 (the
  ruling judges suitability; the engine verifies the real thing and ends the state when the support ends), the lines of
  a freed state ("No longer {shows}: {part}."). D15, D18, D43 and D44 are named in no report.
- Doc 80 has no sides, lists "a way out of a building" as out of reach, and ends a fact at any pick-up of its thing.
  Each is a point where the owner has already ruled or a design has already been run.

**D. Records the engine already has for the canonical lines.** None was checked against them `[read]`:
- `engine/along.py` (103 lines, named nowhere): registry kind `goes_along`. A person goes along with a character (owner
  by id, a range of places, a place they are set down at; along, waiting, parted), is taken up again in the same town,
  is never left at a road stop, and ends with `person_gone`. This is a shipped follower. Doc 80 lists "a follower" as
  out of reach.
- `engine/taming.py`, `Character.companions`, `#name <companion> = <new name>` (`scenes/party_actions.py:290-308`): a
  named animal companion exists, but only for a companion class or a character taught Bind a Beast, in a fight, on a
  wild creature (at or below 35% health for taming), one at first. "I adopt the stray dog and call it Biscuit" lands
  beside a rule that gates exactly this.
- `engine/locks.py` and `PlaceState.locks` (`storage/campaign.py:77`): locked rooms and containers with owner, quality,
  jam, ward and a key that stops fitting. A second "shut" store, with its own prose check (`engine/outcome_prose.py`),
  not joined to a part's states.
- `engine/court.py` and `PlayerState.audiences`: a door that opens for one character until a minute. A per-character
  access fact with an end, already read by the truth layer, the narrator and the reader.
- `engine/property.py`, `data/rules/property.yaml`, the stash: a strongroom sells 40 item-box slots for 80 gold, a
  fortification sells walls. `engine/death.py:7-19` with `combat.yaml:385-387`: death takes half the coin in the purse
  and three days. Coin a fact holds is outside the purse.
- `scenes/world.py:290-308` `conditions()` with `core/rules.py:96` TRIGGERS and `engine/checks.py:41-59`
  (`chance(c, check, active_triggers, npc, extra=[(label, amount)])`): the one place circumstances enter every check and
  every passive (nine call sites). No report names it. It is the existing choke point for a fact with no force (a dark
  room should cost a search what `dungeons.yaml` `dark_penalty: 20` costs in a dark dungeon).

**E. Where "here" is outside a town** `[read]`:
- A road stop is a temporary place, `road_<8 characters>`, saved inside the player's own record
  (`engine/roads.py:206-224`) and deleted when they walk on (`scenes/road_actions.py:66, 631`: "the only place ever taken
  off the map"). A row stored by that place id outlives its place.
- A dungeon is one place id for every chamber; the chamber is `player.delve`; the whole is remade from scratch every 21
  days, "progress inside is lost" (`data/rules/dungeons.yaml:3`, `scenes/dungeon_actions.py:15-45`).
- Parts are not how one moves on a road or in a dungeon: `features.walked_to` is false there ("which keep their own
  rules of movement", `engine/features.py:60-63`), so `open_now` in `walk_to_part` is never asked.
- `engine/lasting.py` ends a fact when its person leaves the world (`person_gone`, line 315) and has nothing for a place
  that is removed or remade, while doc 80 says a fact that holds a thing never ends by age.

### 1.2 Named, not read in depth (why each matters)

| What | Why it matters |
|---|---|
| `engine/routines.py` (named nowhere), `engine/doings.py`, `scenes/world.py:714` `refresh_present` | Where a person is and what they are doing is drawn again each period from a seed and "kept nowhere", then given to the narrator as RIGHT NOW. Nothing lets a fact on a person (tied up, asleep, sent for the watch) or on a place (the inn's doors barred) displace it. |
| `scenes/world.py:5832-6195` `on_talk`, `npc/life.py`, `scenes/shop_actions.py` (1,469 lines, 2 mentions), docs 75 and 76 | Talk had no owner: turn and reading list `on_talk` as not read. Live, 12 of 45 act lines ended in talk with no ruling, and two more reached the ruling through talk. |
| `engine/quests.py`, `engine/arcs.py` (both named nowhere), `engine/threads.py`, `data/rules/threads.yaml` (1,373 lines) | Whether an improvised act can count toward a contract or an arc. `engine/act.py` names no quest and nothing but `reactions` hears `Acted` `[grep]`. |
| `engine/situations.py` (910 lines), `engine/situation_parts.py` (1,872 lines; act read 837-1420, lasting 1232-1365) | The one place 15 of the 30 change words land, with its own queue of deeds waiting for a ruling. Trace did not play it. |
| `scenes/field_actions.py:547-579`, `PlayerState.field` | Light is already a state with a clock and a real modifier (a torch, 480 minutes, minus 20 in a dark dungeon), apart from the part states `lit` and `dark` that only the narrator reads. |
| `scenes/mentor_actions.py`, `engine/mentor.py` (841 lines) | The first hour. Four intercepts take lines there and trace did not play it. |
| `docs/design/06_split_party_time_design.md`, `17_multiplayer_survey_and_plan.md`, `44_phone_play.md` (none cited) | Whose clock a fact's age and end are read on when characters split; what a second seat is sent. Storage cites doc 45 rule 3 for the first. |
| `tools/relief_bench.py`, `relief_bench_score.py`, `docs/measure/62_trial/bench/` | The source of "2% and 2%". One report (model) read the score file; no one recounted it. |
| `tools/turn_items.py`, `turn_purse.py`, `turn_state.py`, `tools/purity.py` | Checks run after every test input and a static fence on who may write things. f1001 had to change two of them. Storage read one. |

## 2. Contradictions, each settled from the code

1. **What a shut part binds.** plan72.md:495 "its one asker `scenes/part_actions.py:765-771`"; trace claim 8 "binds exactly
   one action, walking to that part"; worldgrowth.md:291 "binds only the walk to that part". Against: plan72.fc.md:129 "A
   shut part already has eight askers, not one"; storage.md:603 "a walk to the part asks, and three other sites".
   Settled `[grep open_now(, obstruction(, shuts]`: ten call sites of `open_now` in four modules
   (`scenes/part_actions.py:452, 766, 834, 839, 881, 973, 996`; `scenes/party_actions.py:1024`;
   `scenes/encounter_watch.py:227`; `engine/crossings.py:96`). Six are plainly on the default path: the walk (:766),
   going deeper (:834, :839), a search of a part (:881), posting a hire, the Chalk Door. Three (:452, :973, :996) are in
   the inspection code, whose switches I did not trace. Two more readers go round `open_now` and read `now_of` with the
   `shuts` flag themselves (`engine/battlefield_builder.py:127`; `engine/features.py:520-521`). What no rule asks is
   leaving the place and the parts behind.
2. **The reader's mark on an improvised act.** history.md:465 "the step's free-text `mark` is added to the place's last 12
   marks" on the improvised path; evidence and plan72 "written even when the step was refused". Against: things.md:186
   "Dropped for every step that entered the ruling". Settled `[read: scenes/world.py:4133-4139, engine/act.py:774]`: a step
   that entered `act.act` never writes it, stood or not; an unsettled act returns before the line; any other kind writes
   it, refused or not. Live: 7 marks in 182 steps, 5 on `other` steps (dropped), and one written after a refused craft
   (F06, shown above).
3. **Is `works` told to the narrator.** model.md:522 "free text for the narrator (`works`), so it is told and not
   committed"; model.md:524 "that sentence is what the narrator is told". Against: act.md:110 "not sent to the narrator";
   narration.md:109. Settled `[read: engine/act.py:1289-1296; grep \.works]`: the event text is built from `method`,
   `told`, `made`; `works` is read only by the kept ruling and a trial module.
4. **The write observer.** storage.md:609 "Off in ordinary play"; storage.fc.md "on in ordinary play"; gm.md:71 "at road
   stops ... for every player". Settled `[read: scenes/world.py:1820-1828, 1839; engine/road_aid_writes.py:9, 17-24;
   data/rules/inventory.yaml:15]`: on for every walk between places, an act taken up from waiting, a fork's answer and
   any action at a road stop with a need; off for `action:other` in a town. Checking an act's writes against its ruling
   means enrolling that operation, which is a change.
5. **Model calls for one improvised line.** narration.md:65 "the required path is 3 calls"; turn "four required model
   calls before prose"; model and trace "five"; tests "Six calls under the stub". Settled `[read; live]`: five when the
   audit agrees (reader, two audit calls, ruling, passage); six when the audit says no and the reader is asked again (the
   stub's default verdict is no); four when the act ends unsettled or a kept ruling is reused; three when the audit is
   not raised (live: two lines read as talk and then ruled). Live, 27 ruled lines: median 5, range 3 to 7; model time
   median 9.8 s, p90 12.0, longest 14.9.
6. **Where the fault sits.** gm: "the store was never the weak point ... the failure sat at binding the player's words";
   things: "failed live at the reading"; evidence: first mismatch "reading or routing in 39" of 62. Against: act: "the
   engine has no general record"; model: "the limit is vocabulary and memory"; evidence and history: with correct
   readings 135 of 648 still harmed, "four fifths of the harm sits behind the reader". Settled as far as code and the
   live records go: a line reaches the ruling only as `other`, a forced talk or a search no rule covers
   (`scenes/world.py:7356, 5767, 7362`). Live, 18 of 45 act lines reached it (not ruled: talk 12, drop 4, pick up 3,
   asked back 3, the exit intercept 2, move, forage and steal 1 each). Split another way: 21 were never read as
   `other` (11 as talk alone; 4 as a drop; the rest pick up, forage, steal, or talk and then a question back), 4 were
   read as `other` and then lost to a repair, the audit or a second reading (A13, B02, B15, G08), 2 never reached the
   reader. Of the 18 ruled, six ended on the unsettled line. Both halves are true and in that order: most lines never
   reach the ruling, and a third of those that do end at its gate.
7. **Who remembers an improvised act.** act.md:406, lasting.md:245, evidence.md:50 "Nobody remembers". Against the
   fact-checks of act, evidence and trace. Settled `[read: engine/act.py:1376-1392]`: a person the ruling names as a
   change's target keeps a memory row, a mood or a trust step; a forced act judged an assault is kept by the victim and
   by witnesses (f824). No onlooker keeps anything, and nothing of what was done is kept. The belief row's key is
   `act:<the person's own id>`, so a second character's act counts up on the first character's row.
8. **Can a town hold parts.** narration.md:175 "Parts exist where `features.grows_here` is true"; the digest's
   "Town or building ... nothing grows". Against narration.fc and worldgrowth.md:27 itself. Settled `[doc: ruling.py
   287-298; live]`: a ruling's need makes a part anywhere, 9 a place and 3 an hour. Live, "I snuff every candle in the
   room." left the inn a new part, `feature:tilted_plough:movement`, "the movement", kind `tunnel`, origin `ruled` (A09);
   the rope line left the trading square "the alleyway" and "the anchor point" (A11). Counted: 191 authored places, 1
   with parts, 138 with no danger (109 buildings and 29 settlements).
9. **"30 change words on 8 kinds".** Many reports and doc 80 section 1. Against history.fc. Settled
   `[read: data/rules/changes.yaml:8-45; data/rules/act.yaml:113]`: 30 words, 8 kinds declared, no word lands on a road,
   and outside a live situation 15 words on 3 kinds: a person 7, a part 2 (state with 10 states, access), a thing 6.
   Live, the model wrote `wary` and `open` on people outside a situation; the engine drops both.
10. **The road option.** turn.md:138 lists it among fourteen branches "inert without their switch". Against turn.fc and
    gm.fc. Settled by the fact-checks: `engine/road_rescue.py:70-83` reads no switch.
11. **In a fight.** turn: "one of ten combat kinds"; act and history: "eight effects"; evidence: "collapses to defend,
    attack or talk". All three are right at different levels (1.1 A): ten kinds of reading, eight effects for `other`,
    and what blind players saw.
12. **Is the unsettled refusal always kept.** act: "The unsettled refusal is sticky". Against act.fc: two live exits
    (`engine/act.py:855, 859`) refuse before the ruling is kept and ask the model again each time.

## 3. Claims many reports lean on that no fact-check confirmed at its source

1. **"With correct readings 135 of 648 replays still harmed the player" (13 reports).** Confirmed only as a quote of
   `docs/design/engine_faults_c248.md:16-23`. The harness and results are outside git; it was a stub replay on the trial
   branch at `b69da3c`, with lines and judges that were AI.
2. **"0 of 24" and "0 of 109" (11 reports).** The fact-checks narrowed both (the control arm also completed 0 of 24;
   109 counts inputs sent to that pilot's own reader, beside 204 that worked by other routes). The raw records are not
   in the repository.
3. **The reader is "82 to 86% right", `other` 13 or 14 of 20.** A bench with the audit and every handler switched off,
   run at `39b2355` and `b69da3c` on a corpus of 267; the corpus is 326 now. No number exists for this checkout.
4. **The relief check: "2% and 2%", 8 wrong of 12, 0.40 s (9 reports).** Read by one report through a score file; the
   bench tools are named nowhere else.
5. **Every 3060 figure.** Scaled from another card. No 3060 was measured. The 8.8 s median on the owner's card is 8
   first attempts in one scene; the live baseline gives 9.8 s over 27 ruled lines at about the same speeds.
6. **The owner's decisions D15 to D47 and the December 9 amendment to stage 4a.** Known only through doc 72's summary of
   a record kept outside the repository. Doc 72 says the amendment "governs". No reader and no fact-check saw either.
7. **What the model writes.** The plain yes that changes nothing ("16 of 18"), `fail: object_breaks`, a `checks` entry
   on an improvised step, an agreeing audit: all from stand-in answers. Section 5 gives the live counts.
8. **What the narrator writes from today's brief.** Unmeasured in the survey. Live, A01: "the latch clicks firmly home:
   a solid bar now secures the entrance", with no staff.
9. **"A pillow freed a pinned man and paid 163 coins" (7 reports).** Quoted from the trial's reports; no fact-check.
10. **Which Codex features run for every player.** gm carries the status of c101 to c112, c114 to c122, c133 to c140,
    c170, c171, c178 to c180 and c202 from doc 71, "Not verified at this checkout".

## 4. Questions nobody asked, with what I found

1. **What does the player see for each outcome?** 1.1 B. Open: where a standing fact is shown outside prose, and what a
   second seat is sent when it changes.
2. **What happens in a fight?** 1.1 A. Open: does a fight write or end a standing fact; does a fact that holds the
   character's weapon change the fighter; does flight respect a barred way.
3. **What happens on the road or in a dungeon?** 1.1 E. Open: what a fact is on where the place is temporary or remade,
   and what becomes of a thing it holds there.
4. **What happens with a second character?** Kept rulings are per character, the belief row is not, each seat sees its
   own receipts only, and `lasting.py` keeps who knows a secret by id. Open: two characters acting on one fact in one
   minute; a fact left by a character who then leaves the game.
5. **Who else in the world obeys a fact?** Nobody: presence and doings are drawn from seeds (1.2). The plan in force says
   the same of people off the page.
6. **What bounds the worth of a standing fact against what the game sells or gates?** GOALS.md:202 bounds one act's
   strength against an ability. Nothing bounds a lasting advantage: a free hoard beside the paid strongroom, a free
   follower beside the gated companion, coin put by before a death.
7. **Is a standing fact ever a crime?** Only a forced act that changed a person is judged (assault). Barring an inn with
   people inside, carving the innkeeper's table or a tripline in an alley moves no heat and no standing.
8. **Does an improvised solution count toward a contract or an arc, and does it earn anything?** Not today (1.2).
9. **What happens to a fact and what it holds when its place, holder or maker goes?** A road stop removed, a dungeon
   remade, a home ruined by a cataclysm, the character dead for three days and woken elsewhere. f1001 covers a person.
10. **Does the first hour differ?** The mentor's intercepts and her fights refuse several kinds outright. Not surveyed.
11. **Can the measure see any of this?** No. `data/replay/unintended.yaml` stages no fight ("no fight is opened"), no
    delve ("No dungeon is delved"), no road stop ("The tool stages no stretch of road") and no hire ("Nell as a person
    of the fields, not as a hire"). Every scenario is a town or a wild place with staged parts.
12. **What does the reader do with a line that is one clause?** Live, "I tie a rope across the alley at ankle height."
    was read as two `other` steps and ruled twice, each on the whole line, making two ropes' worth of needs (A11).

## 5. The three places the survey is most likely wrong, and a cheap test of each

Each test is already run; the script is `session-scratch/critic_work/live_counts.py`.

1. **Which gate stops a ruled act.** The survey's picture is the stand-in's: a plain yes that changes nothing ends
   unsettled ("16 of 18 sensible lines", "seven of the eight canonical lines"), a `fail: object_breaks` voids a sound
   ruling, and six fact-checks add a `checks` entry as a road round the ruling. Live `[live]`: of 24 yes and cost
   rulings, 23 named a change and 23 named a need; `fail` was written in 0 of 18 cost rulings; `checks` on 0 of 182
   steps. All six unsettled act lines had a change the engine then dropped (`moved` three times, `hidden_here`, `found`,
   `wary`). The commoner fault is a wrong write that stands: a need for a thing the character already holds ("ash
   quarterstaff", `where: "from the pack"`) or for an abstraction as a way ("movement", "proximity", "anchor point"),
   and `marked` or `cleared` for anything. The abstractions become parts for good: the Tilted Plough now has a tunnel
   called "the movement", one of the nine parts it may ever hold. Test: parse the `act_ruling` answers in the run's
   `calls.jsonl`, and list the `feature` rows each act line added in its `record.json`.
2. **That the audit lets a rightly read act through.** Trace played an agreeing audit on all 48 lines; turn and model
   name the audit's no as a risk with no rate. Live `[live; read: engine/intent_audit.py:312-313]`: the reader copies
   the typed line into `speech` on 22 of 35 `other` steps; the audit's description of the plan then reads `saying
   "..."`; the audit said no to 11 of 39 plans and to 5 of 21 plans made only of `other` steps, each time because "the
   plan only records the player saying the words". Once the second reading came back as `talk` and the act was never
   ruled (G08, "I wish a chest of silver into my hands."). Test: the same file; and a stub test that `describe` of an
   `other` step with `speech` set contains `saying`.
3. **That a shut part has one asker.** Contradiction 1. A design that binds "at the one reader" is right only if it
   binds inside `obstruction`, and even then misses the fight's ground and the narrator's "Now ..." words, which read
   `now_of` themselves, and leaving the place, which asks nothing. Test: the search of contradiction 1, and a stub probe
   that bars a part by a supplied ruling and then posts a hire there, goes deeper, and opens a fight.

## 6. Limits

- I did not rerun the suite or any model. The live counts are from records another process of this session made; I did
  not check its staging.
- I read the fifteen reports by their headings, their "Not read" lists and by search, not line by line.
- I read heads only of `engine/routines.py`, `engine/doings.py`, `scenes/quest_site.py`, `scenes/home.py`,
  `scenes/property_actions.py`, `ui/gui/projection.py` and docs 06, 34 and 44; and did not open
  `engine/situation_parts.py`, `services/fight.py` beyond a search, or `scenes/mentor_actions.py`.
- From stored memory I used one thing: the owner's definition of solved, which doc 80 also quotes.

Changes
2026-12-22 04:35 +0000 | claude fable 5.2 | written as the completeness critic's findings on the fifteen survey reports
