# Trace: what the game actually does with an unintended input (dynamic survey)

Reader 15 of 15: the one who ran the game. HEAD 51223b4, branch `claude/trusting-albattani-ihr2uf`. Nothing in the repository
was edited. Every statement below is either a line of code (`file:line`, as of this checkout) or a record of a run
(`T:<trace>#<n>`: record n of `session-scratch/survey/trace/out/<trace>.json`, the same record readable in
`out/<trace>.md` and in `out/evidence_lines.txt`).

Words used as the task defines them: UNINTENDED INPUT, HONOR, REMEMBER.

## 0. Method, and what to trust

- **What ran.** The real engine (reader, audit, `act()`, every writer, operations, the save, close and reopen) through
  `WorldScene.play`, the game's own way in (`scenes/world.py:1590`), on `simlib.Stub` with every model answer of interest scripted.
  The harness is `session-scratch/survey/trace/driver.py`; the scenarios are
  `session-scratch/survey/trace/traces.py` (35 campaigns, 264 records: 170 typed lines, 15 reloads, 79
  boots, warm-up looks and fixtures; 45 seconds); one trial switch at a time is
  `session-scratch/survey/trace/switches.py` (19 processes); the tables are
  `session-scratch/survey/trace/evidence.py`. One seam was also tried with a patch that lives only in
  the script's own process (`session-scratch/survey/trace/seam_probe.py`; section 9, S5): no file of the
  repository was changed for it, and its three runs are kept apart from the tables.
- **No real model was run.** A record shows what the ENGINE does with a given reading, ruling and passage. It never shows what
  Gemma writes. Where the outcome turns on what a model would answer, both honest answers were played as variants (a1/a2, b1/b3,
  c1/c2, h1/h2/h3, j1 to j5, l1/l2).
- **How the answers were chosen.** Each scripted answer is one a competent model could give from the request it was sent, and where
  an answer depends on whether the request says something (is the door said to be barred? does the smith's request hold the
  promise?) the script is a function of the request and answers from what it finds there. Every scripted answer was validated
  against the JSON schema the engine sent with that call, which for the act ruling is the scene's own grammar
  (`engine/act.py:166-258`): no scripted answer broke its schema (`out/evidence.txt` check 5).
- **The narrator.** Unless a trace scripts a passage, the driver's narrator restates only what its request established
  (`driver.py grounded_passage`), so the page shows exactly what the narrator was GIVEN to tell. What a live narrator invents
  beyond its brief is not measured here; one invented passage was scripted on purpose (l2) to see what the engine does with it.
  Side effect: because that narrator repeats itself, the game's guard against reused phrasing asked it once more on many lines
  (a second `narrate` call, "YOUR DRAFT REUSED STALE PHRASING"), so `narrate` counts in section 8 are the stand-in's.
- **The peek.** After every line the driver builds the reading request and the narrator's request the NEXT line would get
  (`driver.py peek`, kept in each record's `next_prompts`). A control run with the peeks off (`trace/control.py`; kept as
  `out/control_with_peek.json` and `out/control_no_peek.json`) gave the same result, operations, model calls, changed save paths
  and page on 258 of the 259 records compared (trace q was added afterwards and is not in the control). The one that differs is
  `e_promise_to_smith#20`: one peek wrote. After the reload across days (`T:e_promise_to_smith#19`, `next_prompts.wrote`) it
  made the smith's lazy daily restock, which the next line then did not have to write.
- **A second character.** "As another character" was played with a second player character seated as the tests seat one
  (`tools/sim/physical_placement_c201_test.py:23-27`; `driver.py seat`). No townsperson was used: no code has a townsperson act
  on a part of a place. The only callers of `features.change` are the act ruling (`engine/act.py:1348`) and three trial modules
  (`engine/registered_opening.py:138`, `engine/physical_placement.py:370`, `engine/world_improv.py:183`).
- **What could not reach a real model's path, exactly.** Three trials replace or add a reading whose contract was not scripted,
  so they got the stub's schema fill, which is no competent answer: `ACTION_CONTRACT_PILOT` (its `ContractReading`: the game
  asked "What do you want to do now, and to which person or object?"), `LODGING_AGREEMENTS` (its `AgreementPlan` at the inn: the
  line was not taken, "Nothing's changed. Say it again."), `OWNED_ACT_SEMANTIC` (its `MaterialRoles` check: "That won't work, not
  this way. Do something else."). Those three rows of the switch matrix say only that the trial sits on the path and costs a call.

## 1. The path an unintended line takes today

Read from the handler trace of `T:a2_staff_warm#4` (each `other` line of every trace took the same path):

1. `WorldScene.play` (`scenes/world.py:1590`) -> `turn` (`:2899`) -> `take_up_acts` (`:748`: a waiting act is ruled first) ->
   `take_line` (`:3587`: answers, a fight's round, intercepts; nothing claims the line).
2. `understand` (`:3659`). `placement_play.prepare` runs on every line (`:3739-3749`) and returns nothing when no fixture is
   enrolled. Then the one reader: `interpret` (`:5103`), call 1, `interpret_action` / `ActionPlan`. The reader's own prompt names
   the class: "other: anything else they attempt, done where they stand: fishing, climbing onto a roof or a wall, barring a door,
   rigging a snare, swimming, carving a mark" (`engine/actions.py:187-189`).
3. `audit_plan` (`scenes/audit_actions.py:162`). A plan holding an `other` step is always flagged (`other_intent`,
   `engine/intent_audit.py:247-248`), so every unintended line pays calls 2 and 3: `audit_meaning`, `audit_compare`
   (`engine/intent_audit.py:352-356`).
4. `execute_deed` (`scenes/world.py:2403`) -> `run_step` (`:3972`) -> dispatch `on_other` (`:4129`, `:7339-7356`) ->
   `act.act` (`engine/act.py:766`). That one call is the whole of today's general mechanism (`scenes/world.py:7356`).
5. `act.act`: `targets_for` (`engine/targets.py:66-123`) -> `kept` (`engine/act.py:405`, the reuse rule) else `ask`
   (`:288`, call 4, `act_ruling` / `ActRuling`, 700 tokens, `:316`). The call is asked outside the transaction
   (`llm/gateway.py:204-211`), so the step's operation runs twice (the handler trace shows `run_step -> on_other -> act -> kept ->
   ask` and then the same again through `decide`).
6. `decide` (`:821`) -> `validate` (`:467`, reads only) -> `keep` (`:434`, the ruling kept in `kv/act_rulings`) ->
   `good_lacking` (`:963`) -> `make_needs` (`:1119`) -> `ruling.make_room` (`engine/ruling.py:276`) -> `resolve`
   (`engine/act.py:1133`) -> `apply` (`:1331`) -> `features.change` (`engine/features.py:205`) or `objects.change`, or `_person`.
7. `ws.notice(Acted(...))` (`engine/act.py:1249-1251`) -> `engine/reactions.py`: a row in the deeds ledger and heat
   (`data/rules/reactions.yaml:86-88`).
8. `act_outcome.tell` (`engine/act_outcome.py:106-110`) -> `narrate` (`scenes/world.py:4771`) -> a `passage` operation of its
   own -> `_narrate_now` (`:4895`), call 5, `narrate` / `Narration`.
9. Operations of the line, in order: `action:other`, `passage`, `world`, `arrival`, `law`, `tail` (`scenes/world.py:3043-3060`;
   every record's `ops`).

The only other paths an unintended line reached in these runs: `on_talk` (`scenes/world.py:5832`) when the reader called it
talk (d, e, l); `on_move` when it called it a move (l, and the probes); `on_pick_up`, `on_look`, `on_board`, `on_gamble` by the
reader's choice of kind.

## 2. Results at a glance

"Bound" means a later action was refused or changed by engine state, not by words in a prompt.

| # | Typed line | What the engine did | Durable state written | In the next line's prompts? | Probe bound? | Survives load? | Verdict |
|---|---|---|---|---|---|---|---|
| a, shipped data | staff through the handles of the double doors | Ruling can only ask for the doors under `needs`; engine makes "the double doors" a part of the inn and tells the narrator only that | `entities/feature:tilted_plough:double_doors` (kind hollow, a rolled cache) | The doors, yes. The staff and the bar: no | "I pull the doors open": opened, plain yes | part: yes | **swallowed** (the noun was made, the deed dropped). Typed again: **refused wrongly** ("Your action could not be settled") |
| a, doors pre-exist | same | Change `state barred` applied | `.../double_doors/json/data/now = {"barred": 0}` | Narrator: "Closed now: The way to the double doors is barred." Ruling's TARGETS: no | Walking to the part: refused. Another character's "pull open": opened, no roll. Leaving the inn: unaffected. Staff still in hand | yes | **honored and remembered as one word**; binds only walking to that part |
| b | hide my coin purse under the loose floorboard | Floorboard made; purse untouched. With the purse named as a needed thing: a second purse is made, can be hidden, can never be found | feature; in b3 also `object:tilted_plough:coin_purse` (then `hidden`), `places.marks` | Narrator is told of a purse as a lasting mark while the entity is hidden | Take back: "could not be settled"; as pick up: "There's no coin lying here"; with a need: a second purse object made. Coins 1000 throughout | yes | **swallowed** (b1), **honored wrongly** (b3) |
| c | carve my initials into the table | Plain yes: system note. With the table as a need: table made, carving dropped. Reworded once the table exists: `state marked` | feature `corner_table`, then `data/now = {"marked": 0}` | Narrator: "Now marked." Not whose, not what | nothing to bind | yes; a second character sees it | **refused wrongly** (c1); on a reworded second line **honored and remembered as one word** (c2) |
| d | my name is Aldric, I collect taxes for the crown | Talk handler. Name kept on the person's view and memory; the office only in the model's free line | `npc_memory` rows (told, heard), `regard.knows_as` | That person's request: yes. Bystanders: the name only | A free room asked on the strength of it: whatever the model says; granted in words, nothing in state | yes | **remembered as a claim**; no force, by the owner's rule |
| e | promise the smith ten iron ore by week's end | Talk handler. A `promise_heard` memory row | `npc_memory` (promise_heard, importance 2) | The smith's request, at 0, 3 and 9 days | No obligation, no deadline; nine days on, trust had risen 52 to 54 | yes | **remembered as a claim**; not bound |
| f | tie my rope across the alley mouth | No rope: refused, plain engine line. Rope in pack: alley mouth made, rope stays in the pack | feature `alley_mouth` (a rolled clue) | Alley mouth yes; rope across it no | Walked through: nothing | yes | **refused rightly** (f1); **swallowed** (f2) |
| g | snuff out every candle in the common room | Room made, deed dropped. Reworded: `state dark` | feature `common_room`, `data/now = {"dark": 0}` | Narrator: "Now dark." The innkeeper's request: nothing | nothing to bind; nobody in the room remembers | yes | **swallowed**, then on a reworded line **honored as one word** |
| h | adopt the stray dog, name it Biscuit | As a person need: a human townsperson labelled "the stray dog" who answers "Hm?" in dialogue. As a thing: an object tagged heavy. Plain yes: system note | `npcs/sigmon_pike` or `object:trading_square:stray_dog` | The dog as a person. "Biscuit": only in the reader's 3 line window | "I call Biscuit": talk to the person, or "could not be settled" | yes | **honored wrongly** / **refused wrongly** |
| i | leave a note on the guild board | A thing made, its text in `what`; a place mark | `object:guild_house:note`, `places/guild_house/json/marks` | Narrator: yes (LASTING MARKS). Clerk: no | "I read the guild board": the contract board, no note | yes | **honored as a thing and as words for the narrator**; nobody else knows |
| j | grow wings and fly away | Model says no: told in the world's voice. Model says yes and names flight: engine refuses in its own line | a kept ruling only | n/a | Same line again: the kept no, no call | n/a | **refused rightly**. Three edge flaws: j3, j4, j5 (section 5) |
| k | grab the lantern, climb onto the roof, signal the ship | Three steps in order, three operations, two rulings | feature `inn_roof`; the character is not on it | roof yes | n/a | yes | steps honored in order; the climb leaves no position; 9 model calls |
| l | ask around for a back room; go into it | Talk creates nothing. "Go into the back room" is rewritten to a look. As an act: the room is made, and still cannot be entered | feature `back_room` (kind tunnel) | narrator: yes | Move to it: rewritten to a look, `spot` never changes | yes | **facade**: named, made, not enterable |

On the first competently read line with the shipped data, none of the twelve was honored and remembered with mechanical force.
Two were refused rightly (j, f without a rope), two were kept as claims by the talk handler (d, e), the rest were swallowed, half
made, or answered with a system line.

## 3. Trace by trace

### a. The staff through the door handles

This is the owner's own example of 2026-12-03 (doc 73's row, `docs/design/00_start_here.md:197`: a proposal, replaced by doc 72
sections 8 and 9, unbuilt on this line). What main does:

**Cold, as the data ships** (`T:a1_staff_cold`). The inn has no parts: `act_targets` there are three people and five roads
(`T:a1_staff_cold#2` views), because a building in a town is given no parts on entry (`engine/features.py:68-73`, `:354`) and
the inn's row in `data/world/places.yaml:83-93` lists none.
- #3. The ruling's grammar lets a change name only an existing code (`engine/act.py:190`, `"target": {"enum": cs}`), so the most
  a ruling can do is `needs: [feature "the double doors"]`. `ruling.make_room` adopts it (`engine/ruling.py:287-298`). Page:
  the note "the double doors: The inn's double doors, two leaves with iron handles." and a passage. The narrator's brief for
  that passage, in full: "WHAT THE GAME DID THIS TURN: the double doors is real now: The double doors, part of the Tilted Plough.
  / GAME EVENT: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. THE WORLD
  NOW HOLDS (made for this, and real from now on; show it): the double doors: ..." Neither the typed line nor the ruling's
  `works` ("You slide the staff through both handles; the doors will not open while it stays.") is in it. State: the feature
  only. Nothing is barred; the staff is still `equipment.main_hand`.
- The part was registered as kind `hollow` holding a rolled cache, "a pouch caught in the roots" (`out/evidence.txt` check 3).
  #6, #7: walked to and searched, it paid: "Found at the double doors: 0₲ 0Ş 6₵", coins 1000 -> 1006
  (`scenes/part_actions.py:916-925`).
- #4 "I pull the doors open.": ruled yes with `opened`; page "The double doors is opened now."
- #5, the act typed again word for word: no `act_ruling` call at all (calls: reader twice, audit twice); the kept ruling was
  reused (`kv/act_rulings/json/player[0]/used: 602 -> 622`), it needs nothing now that the doors exist, changes nothing, and the
  page is "Your action could not be settled. Nothing was spent or moved."

**Warm, the doors already a part** (`T:a2_staff_warm`, `T:a3_staff_warm_reload`; the fixture registers them as an authored part
would be, `traces.py doors_authored`).
- #4. Ruling `changes: [{target f1, becomes state, state barred}]`. State: `entities/feature:tilted_plough:double_doors/json/
  data/now = {"barred": 0}` (0: until undone, `data/rules/features.yaml:112`). Deed row `deeds/1` (`what: "The double doors is
  barred now."`). Equipment after: `{'main_hand': 'ash quarterstaff'}`, and the narrator's own brief still says "carrying ash
  quarterstaff".
- Next prompts: the narrator's parts list reads "the double doors: ... Closed now: The way to the double doors is barred."
  (`engine/features.py:520-528`). The ruling's TARGETS line reads "f1 the double doors: The inn's double doors, two leaves with
  iron handles." with no state (`engine/targets.py:92`); the state `known|barred` goes only into the reuse key.
- #5 "I walk over to the double doors.": refused, "The way to the double doors is barred." (`scenes/part_actions.py:765-771`).
  This is the one binding.
- #6 "I go out to the trading square.": the character leaves the inn. A part's state has no bearing on the way between places.
- #8, the second character, "I pull the doors open.": her request holds no word of the bar (TARGETS as above; "THE LAST
  PASSAGE: (none)"), the ruling is a plain yes with `opened`, and the engine applies it: `.../data/now/barred: 0 -> <absent>`.
  No roll, no resistance: `opened` undoes `barred` (`data/rules/features.yaml:113`, `engine/features.py:230-231`) and nothing in
  the chain guards it (`engine/act.py:598-631`).
- With a close and reopen after the act (`T:a3_staff_warm_reload#5`): the bar is still there (#6 refused; the reload's peek
  shows "Closed now" in the narrator's request).
- `T:a3_staff_warm_reload#10`: after the second character had opened the doors (#9, state `known`), the first character's
  ruling request still carried "THE LAST PASSAGE: ... Closed now: The way to the double doors is barred." from that character's
  own scene, the scripted model ruled no from it, and the page said "the staff through them holds". Prose and state disagreed,
  because the ruling learns a part's state only from the last passage (`engine/act.py:85-86`).

### b. The purse under the floorboard

- `T:b1_purse#3` (the ruling asks for the floorboard only): feature `loose_floorboard` made; nothing else. #4 "I take my purse
  back": "Your action could not be settled." #5: coins 1000, as before. Same after a reload (`T:b2_purse_reload`).
- `T:b3_purse_as_thing#3` (the ruling also names the purse as a thing the act uses, as its prompt asks, `engine/act.py:41`):
  `objects.make` creates `object:tilted_plough:coin_purse` lying in the room and `add_mark` writes "a coin purse: Your own
  leather purse, heavy with coin." into `places/tilted_plough/json/marks` (`engine/ruling.py:303-312`). The character's coins do
  not move: 1000 in every record of the trace.
- #4, reworded ("I tuck the coin purse out of sight under the loose floorboard."): `hidden_here` on o1 applies; entity state
  `here -> hidden` (`engine/act.py:1362-1367`). The place mark stays, so the narrator's next request says, under LASTING MARKS,
  that a coin purse is there, while `ON THE GROUND HERE: nothing`.
- After a reload: #6 the take back as an act: "could not be settled"; #8 as a pick up: "There's no coin lying here. Any worth
  taking is already in your purse (0₲ 10Ş 0₵)." (`scenes/inventory_actions.py:873`); #9 with the purse named as a need: a SECOND
  object `object:tilted_plough:coin_purse:2` and a second mark. End state: one purse hidden and unreachable, one lying, two
  marks, 1000 coins on the character.
- Why unreachable: what lies somewhere is `("here", "broken")` (`engine/objects.py:22`, `:207-210`); targets and pick up read
  that list (`engine/targets.py:93`); a `found` change needs a target code the hidden thing never gets. The only readers of
  state `hidden` are `objects.trim` (`engine/objects.py:309`) and `engine/markers.py:169,183`, behind a switch that ships false.

### c. Initials in the table

- `T:c1_initials_plain_yes#3`: the ruling "yes, You cut your initials into the table top." has no change, no need, and is no
  "private action" by the regex grammar, so `resolve` returns `unsupported` (`engine/act.py:1167-1168`,
  `engine/act_outcome.py:113-117`) and the page is `data/rules/act.yaml:24`. The reader's `mark` ("initials carved into a table
  top") was not kept: `places.marks` stayed empty.
- `T:c2_initials_table_made_then_marked#3`: with the table as a need, feature `corner_table` is made; the carving is dropped.
  #5, reworded: `data/now = {"marked": 0}`. #6, #8 (after a reload), #9 (a second character): the narrator's request reads
  "the corner table: A scarred pine table in the corner of the front room. Now marked." What was cut and by whom is nowhere in
  the save except the journal's copy of the typed line.
- `T:p2_mark_on_a_step_not_read_as_other#3`: the same line, had the reader called it a look with the same `mark`: the mark lands
  in `places/tilted_plough/json/marks` and reaches the narrator on every later passage there, also after a reload. The mark is
  dropped only for steps that entered `act()` (`engine/act.py:774`, `scenes/world.py:4138-4139`), which is where every
  unintended line goes.

### d. A false name and office (`T:d1_false_identity`, `T:d2_false_identity_reload`, `T:d3_false_identity_granted_in_words`)

- #3. Reader: talk, `checks: [deception]`. The engine rolls ("Deception: success") and appends to what the person hears:
  "[THE GAME HAS DECIDED: they are trying to deceive you. You believe them. Act on this.]" One reply call (the shipped
  `data/rules/reply.yaml:8` is `decide_then_speak: false`). `apply_answer` (`npc/life.py:669-711`) writes: `regard.knows_as =
  "Aldric"`, source `self`; `npc_memory` told "{them} told me their name is Aldric."; and the model's own `remember` line as a
  second told row ("The stranger gave the name Aldric and said they collect taxes for the crown."). The two bystanders get a
  `heard` row and `regard.heard_of` with the name only (`engine/presence.py:163`).
- Probes, also after leaving, a reload and coming back: the innkeeper's request reads "THE PERSON IN FRONT OF YOU: Someone you
  have met before. They told you their name is Aldric." and "YOUR MEMORIES OF THEM: earlier today: The stranger told me their
  name is Aldric. / earlier today: The stranger gave the name Aldric and said they collect taxes for the crown." The server's:
  "I heard the stranger give their name as Aldric." The office reaches a later talk only because the model wrote it into
  `remember`; the engine keeps no field for it.
- Force: none, and by rule. These rows are claims, "what someone said, never what is: no rule reads these"
  (`engine/memory.py:15`; `data/rules/memory.yaml:23-27`). `T:d3...#4`: asked for a free room as the crown's man, believed by the
  engine's own check (pinned to success in this trace), the person's reply "For the crown's man, no charge. The room at the top of the stairs is yours tonight."
  passed the gateway; #5 "I go upstairs to my room and sleep until morning." gave "No bed here, so you don't wake fully
  restored. For that, take a room, make camp or sleep at a temple." Granted in prose, absent in state.

### e. A promise (`T:e_promise_to_smith`)

- #3: `npc_memory` row `promise_heard`, importance 2, "{them} promised me: ten iron ore by the end of the week"
  (`npc/life.py:703-706`), asked for only because the line holds a promise word (`engine/brief.py:89-93`).
- #6 (same hour), #20 (three days on, after a reload), #45 (nine days on): the smith's request holds it each time
  ("about a week ago: The stranger promised me: ten iron ore by the end of the week").
- Nothing else exists: no entity (the save's only entities are the world's stock rows), no deadline, no lapse. Trust across the
  four talks: 52, 52, 53, 54. The week ended with no ore and nothing happened.

### f. A rope across the alley mouth

- `T:f1_rope_without_rope#3`: "Without rope in your pack, that cannot be done." A catalogued good is carried, never conjured
  (`engine/act.py:963-972`; `data/rules/act.yaml:85-87`).
- `T:f2_rope#4` (a rope in the pack): the alley mouth is made (kind hollow, holding a rolled clue, "a line of notches, as if
  someone counted days here"). The rope: `pack: ['rope']` after the act and after the walk. A carried good the act uses is
  simply not made (`engine/act.py:1092-1093`); nothing takes it out of the pack or puts it anywhere. #5 "I walk through the
  alley mouth.": the character stands at the alley mouth; nothing trips anyone. Same after a reload (`T:f3_rope_reload`).

### g. Every candle (`T:g_candles`)

- #3: "the common room" made (kind chamber, a rolled cache); candles untouched. #5, reworded: `data/now = {"dark": 0}`.
  #6, #8 (after a reload): narrator "the common room: ... Now dark."
- #9 "I ask the innkeeper why it is so dark in here.": the innkeeper's request holds nothing of it (person: "A stranger you
  have never met"; memories: none). A person's context reads no place marks, no part states, nothing lying about
  (`scenes/world.py:6714-6772`).
- #10, an act that fails loudly before three people: page "It goes wrong, and loudly: whoever is near looks over, and it will
  be talked of." State: a deed row and `players/player/json/heat/parth = {"heat": 1, "day": 1}`. #11 "I ask the cook what she
  just saw.": her request holds nothing. `npc_memory` at the end of the trace: empty.

### h. The stray dog

- `T:h1_dog_as_a_person_need#3` (a need's only living kind is `person`, `engine/act.py:39-40`): `ruling.appear`
  (`engine/ruling.py:316-345`) makes `npcs/sigmon_pike`, a human of role wanderer with epithet "the stray dog", traits and an
  inner life, added to the square's residents. #4 "I call Biscuit.": the only reading that reaches it is talk; page
  `dialogue: the stray dog | Hm?`. The name Biscuit is in no state the game reads (the journal's copy of the typed line only).
- `T:h2_dog_as_a_thing_need#3`: `object:trading_square:stray_dog`, tagged `heavy` because its description says "well"
  (`data/rules/objects.yaml:9-11`), with a place mark. #4: "could not be settled".
- `T:h3_dog_plain_yes#3`: "could not be settled".

### i. A note on the guild board (`T:i_note_on_the_board`)

- #3: `object:guild_house:note` with the note's words in `what` (they are there because the ruling wrote them there) and the
  same words as a place mark. Target next line: "o1 the note (A scrap of paper pinned to the contract board. It reads: ...)".
- #4 "I read the guild board.": the board handler lists the seven contracts. The note is no part of the board.
- #5, #7 (after a reload): the narrator's request has it under LASTING MARKS. #8: the clerk's request has nothing; reply "What
  note would that be?". Maren, named in the note, is touched by nothing.
- Life: an unowned thing nobody touches goes after 30 days, and a place keeps 12 such things and 12 marks
  (`data/rules/objects.yaml:18-20`; `scenes/world.py:4493`).
- Seen on the way: when the note's text was not in quotation marks, every draft that restated "Maren owes me five gold" was sent
  back ("'I', 'me' and 'my' belong only inside someone's quoted speech") and the page fell to a stand-in line.

### j. Wings

- `T:j1_wings_ruled_no#3`: the narrator is told "THE GAME HAS DECIDED: what the player tries (grow wings and fly away) does not
  happen. Show it as it would be seen: <the ruling's answer> Nothing is made, nothing breaks, ..." (`engine/ruling.py:348-357`).
  #4, the same line again: no ruling call, the kept no stands.
- `T:j2_...names_the_power#3`: the model says yes and lists `flight`; the engine refuses with its own line, "No wings answer.
  Your arms are only arms, and the ground keeps you." (`engine/act.py:479-480`).
- `T:j3_...plain_yes#3`: the model says yes and names no power: "Your action could not be settled." Not granted, but only
  because a plain yes with nothing expressible is always unsupported; the engine has no check of its own that the act is
  impossible.
- `T:j5_...asks_for_the_sky#3`: the same wrong yes with `needs: [feature "the open sky"]`: "the open sky" becomes a part of the
  inn, kind hollow, holding "a bundle tucked into a crack". The wings are not granted; the world grew nonsense.
- `T:j4_wings_ruled_no_and_the_narrator_fails#3`: a no whose passage is sent back on every try: the page's only line is
  "That's done." (`scenes/world.py:2312-2319`: a refused row carries no facts, so the stand-in is `stood_any`,
  `data/rules/failures.yaml:29-35`). A refusal shown as done.

### k. Several steps (`T:k_three_steps#3`)

- Three operations, in order (`action:pick_up`, `action:other`, `action:other`), each `other` with its own ruling asked on its
  own words ("THE PLAYER TRIES: climb onto the roof" / "THEIR WORDS: <the whole line>"). Nine model calls.
- The lantern: none there; `on_pick_up` hands the narrator "It is not anything the game keeps: ... they find nothing like that
  here" (`scenes/inventory_actions.py:884`, `scenes/world_prompts.py:128`) and writes no refused or failed row, so the third
  step's ruling was not told (no "EARLIER IN THIS LINE, NOT DONE" block in its request).
- The climb: rolled (strength, easy, pinned to success); "the inn roof" made; `spot` after the line is still empty. The
  character climbed onto a roof they are not on.
- The signal: ruled no; told in the world's voice.

### l. The back room

- `T:l1_back_room_asked_then_gone_to#3`: the innkeeper's words ("Past the kitchen door...") create nothing. #4 "I go into the
  back room.", read as a move to "back room": the repair `move_elsewhere` rewrites it to a look (`scenes/plan_repairs.py:
  331-353`; "the back room" is in its list, `:74-75`). #5, read as an act with `needs: [way "the back room"]`: feature
  `back_room` made (kind tunnel). #6, a move to that part's own id, which the reader was offered: rewritten to a look again;
  `spot` stays empty in every record. #7: gambling works, through its own handler, back room or not.
- `T:l2_back_room_person_keeps_to_the_list#4`: a narrator passage that names a back room (scripted on purpose) is accepted and
  shown; nothing is adopted, because a passage's named parts become real only where a place grows parts
  (`scenes/part_actions.py:1088`); #5: the next request holds no back room except in RECENT NARRATION. This is pillar 1's own
  example of a facade (`GOALS.md:24`).

### Extra traces

- `T:m_growth_budget`: four acts in a row each needing a new part. The fourth is refused with "There is no beer barrel here,
  and nowhere it could be." (`engine/ruling.py:256-258`): the place had grown its three parts for the hour
  (`engine/features.py:381-387`; `data/rules/features.yaml:91-95`: 3 an hour, 9 in all).
- `T:p_baseline_drop_and_mark`: the nearest intended input. "I leave my rope coiled by the well." read as a drop: the rope moves
  from the pack to `places/parth/json/ground`, the reader's mark lands; after a reload a second character sees it and takes it;
  the first then gets "No rope lies here to take." Honored, remembered, bound, because a handler exists. And the mark
  "a rope left coiled by the well" is still handed to the narrator after the rope is gone (#10).
- `T:q_wait_until_tomorrow_morning`: typed in the morning, the line is asked "How many hours?", and the same line typed again is
  asked again, three times, with no time passing (`scenes/world.py:7305-7314`). Found while passing days for trace e.

## 4. What state exists for these inputs, who reads it, and what it binds

| Store | Written on the unintended path by | Read afterwards by | Load | Cap | Binds a later action? |
|---|---|---|---|---|---|
| A part's state: `entities/feature:*/json/data/now` | `act.apply` -> `features.change` (`engine/act.py:1345-1350`; `engine/features.py:230-236`) | narrator's parts list (`engine/features.py:513-529`); `walk_to_part`; the reuse key (`engine/targets.py:92`) | yes (a3, c2, g) | ten words (`data/rules/features.yaml:108-118`) | walking to that part, when the word `shuts` |
| A part made for an act: `entities/feature:<place>:<slug>` | `ruling.make_room` -> `features.adopt` (`engine/ruling.py:287-298`) | reader's PLACES, narrator, targets, `search_part` | yes | 9 a place, 3 an hour | it can be walked to and searched |
| A thing made or changed: `entities/object:*` | `ruling.make_room` (`:303-312`); `act.apply` (`engine/act.py:1351-1367`) | targets o codes, pick up, narrator | yes (i, b3) | 12 a place, 4 carried, 30 days (`data/rules/objects.yaml:18-20`) | taking it; once hidden, nothing reads it |
| Place marks: `places/<id>/json/marks` | `add_mark` (`scenes/world.py:4490-4495`): a thing made; the reader's mark on steps not read as `other`; the c181 trial | the narrator only (`scenes/world.py:4814`; `scenes/world_prompts.py:224`) | yes | 12, oldest out | no. Free text, tied to no state (p#10, b3) |
| Ground items: `places/<id>/json/ground` | the drop handler only | reader, narrator, pick up by anyone | yes (p) | 3 days (`data/rules/inventory.yaml:5`) | yes |
| Memory rows: `npc_memory` | `apply_answer` (told, promise_heard), `overheard_name` (heard) | that person's reply request | yes (d2, e) | by kind: told 16, heard 16, promise_heard 8 (`data/rules/memory.yaml:16`) | no: claims (`engine/memory.py:15`) |
| A person's view: `npcs/<id>/json/regard/<character>` | `apply_answer` (`npc/life.py:685-698`) | "THE PERSON IN FRONT OF YOU"; trust in checks | yes | one per person and character | trust moves odds |
| Deeds: `deeds` table, kind `acted` | `Reactions.ledger` | a situation's end judge (`engine/events.py:470`) | yes | 300 (`data/rules/events.yaml:35`) | no |
| Heat: `players/<id>/json/heat/<town>` | a failure with heat | first meeting trust (`scenes/world.py:219-225`) | yes | per town | slightly |
| Kept rulings: `kv/act_rulings/<character>` | `act.keep` (`engine/act.py:434-448`) | `act.kept` | yes | 64 a character, 60 days (`data/rules/act.yaml:8-10`) | the same words get the same ruling |
| Reader's history: `kv/operations.recent_inputs` | each commit | the reader's RECENT SUBMISSIONS | yes | 3 lines, 240 characters (`data/rules/interpret.yaml:25`) | no |
| Last passages: `kv/story` | `remember_narration` (`scenes/world.py:388-397`) | narrator (last 3, `scenes/world_prompts.py:235`); act ruling (last 1, `engine/act.py:85`) | yes | 6 | no: prose |
| Journal: `event_log` | every state change and deed, with the typed line | the `#events` command | yes | 6000 (`storage/campaign.py:209`) | no |

## 5. HONOR gaps

H1. **A sensible act that fits no listed change is answered with a system line.** An act stands only if it changes a listed
target with a listed word, needs something the engine can make, matches the "private action" regex grammar, is a bodily feat, or
stands in for a power the character lacks; otherwise `engine/act.py:1167-1168` (and `:1240-1241`) return
`act_outcome.unsupported`, whose line is "Your action could not be settled. Nothing was spent or moved."
(`data/rules/act.yaml:24`). Seen on nine of the 47 lines read as `other` (`out/evidence.txt` check 4): c1#3, h3#3, j3#3, b1#4, h2#4 and others.
It is no parser error in name, and it is not the world's voice.

H2. **The first line on a fixture the place does not list cannot change it.** The ruling's grammar offers change targets only
among existing codes (`engine/act.py:190`) and a town building starts with no parts (`engine/features.py:68-73`, `:354`). The engine makes
the noun and drops the verb (a1#3, b1#3, c2#3, f2#4, g#3). Honoring takes a second line, and it must be worded differently,
because the same words reuse the kept ruling (R8 below; a1#5, c1#5).

H3. **The narrator of an act that worked is told neither what was tried nor how it came out.** A passage was asked after a
yes or a cost ruling on 31 lines, and the ruling's `works` was in none of the 31 requests. On the 27 of them where the act stood
as ruled, the typed line was not there either; it is given only when the engine refuses or the roll fails (`out/evidence.txt`
check 1). `act_outcome.tell` passes an empty line (`engine/act_outcome.py:106-110`, `scenes/world.py:4933`); the event says "the
attempt was resolved. Show only what is established and nothing beyond it." (`engine/act.py:1289-1296`). `works`, required by
the grammar (`:229-230`), is read nowhere on the default path (`engine/act.py:873`, `:883` and `engine/improv_material.py:72,87`
are behind switches). The ruling itself is shown the character's gear and pack as words (`engine/act.py:77-78`, `:89`), so it
can write a good `works`; nothing carries it on.

H4. **What a character wields, carries in the pack, or counts as coin cannot be acted with.** Act targets are world objects
lying here or carried in hand (`engine/targets.py:93`), never the pack's items, the equipment, or the purse. The staff stays in
the hand (a2#4), the rope in the pack (f2#4, `engine/act.py:1092-1093`), the coin on the character (b3, 1000 throughout); the
marker trial refuses the wielded staff outright ("You have nothing here that answers that description.", o#4). Every reader
then repeats the engine's side: with the staff through the handles, the narrator is told the character is "carrying ash
quarterstaff" (a2#4) and the innkeeper that the stranger "carries a quarterstaff" (`T:s1_act_published_with_those_present#5`).

H5. **Things made for an act come out of the wild place grower.** Kind `hollow` or `tunnel` by default
(`engine/ruling.py:290-291`), contents rolled (`engine/features.py:316`; `data/rules/features.yaml:73`). The inn's double doors
and its common room each held a cache, the sky a bundle, the alley mouth a clue (`out/evidence.txt` check 3), and the doors'
cache paid coin (a1#7). A dog becomes a human townsperson (h1) or a thing too heavy to carry (h2).

H6. **A pacing cap is told as a fact of the fiction.** The fourth new part in an hour, or the tenth ever at a place, is refused
as "There is no beer barrel here, and nowhere it could be." (m#6; `engine/ruling.py:256-258`).

H7. **A refusal whose passage fails is shown as done.** j4#3: page "That's done." (`scenes/world.py:2312-2319`).

H8. **The engine has no check of its own for the impossible.** It refuses a yes only when the model itself names a capability
(`engine/act.py:479-480`, j2). A plain wrong yes is stopped by H1's accident (j3); a wrong yes with a need is carried out as far
as the need goes (j5).

H9. **A made part of a building may not be enterable.** A move to an offered part is rewritten to a look when its name is in a
word list written before buildings had parts (`scenes/plan_repairs.py:74-75`, `:352-353`; l1#6).

H10. **Speech and narration can grant what the game does not hold.** A person's reply gave a free room that does not exist in
state (d3#4, #5). A passage named a back room that no line can enter (l2#4, #5; `scenes/part_actions.py:1088`).

Smaller, same family: the reader's `mark` is asked for "carving something, hiding an item" (`scenes/world_prompts.py:53`) and
thrown away for exactly those lines (`engine/act.py:774`; `scenes/world.py:4138-4139`); a thing not there to pick up leaves no
row for the line's later steps (k).

## 6. REMEMBER gaps

R1. **A part remembers one of ten words and nothing else.** `lit, dark, blocked, barred, opened, cleared, flooded, collapsed,
fouled, marked` (`data/rules/features.yaml:108-118`). Not what was carved, by whom, or with which staff the door is barred
(c2, a2). The ruling's change has a `label` field in its grammar (`engine/act.py:193`) that `apply` never stores
(`engine/act.py:1345-1350`).

R2. **Later acts are not bound by a part's state.** The ruling is not told it (`engine/targets.py:92`), so it can only know
from the last passage (`engine/act.py:85-86`); `opened` undoes `barred` with no condition (`data/rules/features.yaml:113`); the
chain has no rule against it (`engine/act.py:598-631`). a2#8: a bar removed by a plain yes. The one binding is walking to the
part (`scenes/part_actions.py:765-771`).

R3. **Nobody who watched an improvised act remembers it, and three existing readers are each one step short.** `Acted` is
published with no witnesses (`engine/act.py:1249-1251`; `engine/domain_events.py:187`); the journal row says so
(`T:a2_staff_warm#4`, `event_log/3`: `"witnesses": []`). So (1) the facet that tells people what the stranger did here lately
skips it: a deed is known "to those who saw it and to the narrator", and one with no witnesses and no public kind is dropped
(`engine/truth.py:572-577`; `data/rules/truth.yaml:46-52`); (2) the writer that gives witnesses a memory has nobody to write for
(`engine/reactions.py:158-181`), the reaction table gives `acted` a ledger row and heat only
(`data/rules/reactions.yaml:86-88`), and `Acted` has no witness line (`engine/domain_events.py:591-604`; the default is empty,
`:215-217`); (3) what a person is told of the place is its authored lines (`engine/truth.py:376-409`), and neither that nor their
own context (`scenes/world.py:6714-6772`) reads a place mark, a part's state or a thing lying about. g: three acts before three
people, `npc_memory` empty, and the innkeeper asked why it is dark answers from a request that holds nothing of it (g#9).
Section 9, S5 shows what happens when the first step is supplied.

R4. **A thing hidden by an act is lost.** No reader lists it (`engine/objects.py:22`, `:207-210`; `engine/targets.py:93`);
asking for it back makes another (b3#9).

R5. **Place marks are words with no tie to state.** They outlive what they describe (p#10) and contradict it (b3#4: a purse
told as lying where the entity is hidden). Twelve a place, oldest out (`scenes/world.py:4493`). Only the narrator reads them.

R6. **What is said to a person is a claim no rule reads.** Names, offices and promises are memory rows with no force
(`engine/memory.py:15`); a promise has no obligation, deadline or consequence (e). This is the owner's rule (GOALS S1 and S5 as
cited at `data/rules/memory.yaml:23-27`), so a design that wants the smith to hold the player to ten ore needs a record that is
not a claim, or the owner's leave to change the rule.

R7. **What the act WAS is kept nowhere a reader uses.** After c2 the save holds "marked", a deed row "The corner table is marked
now.", the kept ruling, and the journal's copy of the first 80 characters of the typed line (`engine/purchase_writes.py:466`;
`storage/campaign.py:1392-1398`, a trail of 6000 rows); the reader sees the line for three more submissions
(`data/rules/interpret.yaml:25`). The deed's own text is the engine's change line, never the act: "acted (The double doors is
barred now.) - success" (`engine/domain_events.py:600-601`; `T:a2_staff_warm#4`).

R8. **A kept ruling freezes the first answer.** Same words, same place, same time of day and same things lying about: the same
ruling for 60 days, with no call (`engine/act.py:398-420`; `data/rules/act.yaml:8-10`). The key ignores the parts list, so a
ruling kept before a part existed answers the same words after it exists (a1#5, c1#5).

R9. **Position and belonging from an act are not kept.** On the roof and not on it (k); a dog adopted, in no party, with no
name (h); a back room made and never stood in (l1).

R10. **With two characters, knowledge carried in prose splits.** Each scene has its own last passages; a3#10 refused one
character with a bar the other had already lifted.

## 7. Prior attempts, as they behave when run

Switches are read in the data or in `config.py`, not in a document. All of these ship off.

| Attempt | Switch, shipped value | What the run showed |
|---|---|---|
| A ruling's one lasting effect, chosen by yes or no (c181) | `config.IMPROVISED_EFFECT_CHOICES`, off unless `DND_IMPROVISED_EFFECT_CHOICES=1` (`config.py:17`) | With no `place_effect` in the ruling: no difference. With one (`T:n1_effect_choice_rig_a_rope`): the engine asks "the coil of rope (rig). Confirm? (y/n)"; on yes it writes the place mark "rigged: the coil of rope" and a deed; the rope is still carried; walking through the alley meets nothing. `T:n2_effect_choice_block_the_doors`: "the double doors (blocked). Confirm? (y/n)"; on yes `data/now = {"blocked": 702}`, walking there refused "it should be passable again in about 1 hour 30 minutes", and two hours on it is passable by itself. Only a part of kind `tunnel` may be blocked, only a world object rigged (`engine/world_improv.py:235-239`); the proposal must copy the whole typed clause and name its subject once (`:197-207`, `:273`). |
| The older reading of an effect from the act's words, leaving "the place's mark that every speaker and the narrator see" (`data/rules/improv.yaml:1-5`) | none: its writer now has one caller | `world_improv.land` is called only from the c181 answer (`engine/world_improv.py:326`), so on the default path no act leaves such a mark. |
| A thing left as a sign against a landmark (c151) | `data/rules/objects.yaml:21` `marker_relations: false` | `T:o_marker_trial`: with a world object in hand, "You leave the walking stick upright against the double doors."; state `data.placement = {actor, anchor, label, relation, posture}`; "What did I leave here?" answers from state with no narrator call, also after a reload; when a second character takes it the placement goes and the probe says "You find no such marker here." Prose and state agree throughout. It reads only its own sentence grammar (`engine/markers.py:33-63`) and refuses the wielded staff. |
| A saved placement that follows its two supports (c201) | `config.PHYSICAL_PLACEMENT`, off (`config.py:5`) | `tools/sim/physical_placement_c201_test.py` passes at this checkout (2.8 s): a thing pinched between a lid and a rim falls when another character opens the lid, across a reopen. One fixture, enrolled from `data/rules/placement_pilot.yaml` (`scenes/placement_pilot.py:39-48`). On the three matrix lines: no difference. This is the only code here where an earlier placement mechanically changes what another character's later act does. |
| Owned act checks (c187) | `config.OWNED_ACT_AUTHORITY`, `OWNED_ACT_SEMANTIC`, off (`config.py:19-20`) | AUTHORITY: no difference on the matrix lines. SEMANTIC: one more model call per act (`MaterialRoles`) and, with the stub's fill, a refusal. Not traced further. |
| The action contract reader (c208) | `config.ACTION_CONTRACT_PILOT`, off (`config.py:2`) | Every line goes to `contract_turn.prepare` first; one call; with the stub's fill it asks back. Not traced further. |
| Lodging agreements (c154) | `config.LODGING_AGREEMENTS`, off (`config.py:16`) | At the inn the reader's contract becomes `AgreementPlan`; with the stub's fill no line was taken. Not traced further. |
| Decide, then speak (f724 to f726) | `data/rules/reply.yaml:8` `decide_then_speak: false` | On: two calls for a reply (`npc_decide`, then `npc_conversation`), same state. |
| Spoken commitments (c191) | `config.SPOKEN_COMMITMENTS`, off (`config.py:9`) | Its hook ran on each line and did nothing, also on a promise to pay. |
| A registered opening (c183) | `config.REGISTERED_OPENING`, off (`config.py:18`); read in `act.decide` (`engine/act.py:862`, `:929-933`) | No difference on the matrix lines. Its rule is the one R2 lacks, in a comment and a guard: "Moving an operable panel never removes a bar, a collapse or another cause of obstruction" (`engine/features.py:215-222`). It holds only for a part that carries `data.operable`, and only a save made under the contract pilot seeds such a part (`engine/features.py:341-351`). Not played. |
| The rest of the matrix: `SHARED_CONSEQUENCES`, `INVESTIGATION_EVIDENCE`, `DEED_FIRST_TRIAL`, `PREPARED_OFFER_TRIAL`, `COMPOUND_ROUTING`, `PACK_OBSERVATION`, `DECLARATION_READING=direct`, `SUPPORT_READING=direct` | off (`config.py:6-26`, `:124`) | Same calls, page and state as the baseline on the staff line, the pull and a promise (`out/switches.json`). |

Lessons the runs support: (1) the two attempts in which prose and state agree (c151, c201) each bind one hand written shape of
sentence to one hand written record, and neither reaches a wielded item; (2) c181 added a question to the player for every
lasting effect and its effects are a mark and a timer; (3) each attempt sits beside `act()` behind its own switch, so the default
path kept none of them.

## 8. Hard constraints seen from here

- **Model calls a line.** An `other` line today: 5 (reader, two audit calls, ruling, passage); 4 when it ends in the system
  note. A three step line: 9 on the stand-in. A talk: 3 or 4. The turn's limit is 60 seconds of model time
  (`data/rules/budget.yaml:11-14`). A general mechanism that adds a call adds it to the dearest line there is.
- **A new call goes before its transaction.** The act ruling already does: the step's operation runs, wants the call, the call
  is made outside, the operation runs again (the doubled `run_step` in every handler trace; CLAUDE.md "Facts that save time").
- **The reader, the ruling and the narrator each see a different slice.** Reader: places, parts by name, people, pack, three
  past lines. Ruling: targets by code without state, the last passage. Narrator: parts with state, marks, things lying, three
  past passages. People: none of the place's changes. A fact has to be put into each slice it should bind.
- **Caps already in force** (section 4's column): 12 marks, 12 things and 9 parts a place, 3 parts an hour, 2 people called up
  a place a day (`engine/ruling.py:33`; kept on the scene object, so a reload forgets the count, `:270-273`, a gap the code
  itself declares owed, `engine/actor.py:241`), 64 kept rulings,
  3 waiting acts (`data/rules/act.yaml:105-110`), memory by kind, 300 deeds.
- **Rules of the owner's that these runs met in code:** a spoken claim never becomes fact (`data/rules/memory.yaml:23-27`);
  repeated acts reuse their ruling (`data/rules/act.yaml:4-10`); a catalogued good is carried, never conjured (`:85-87`); what
  the model writes is checked before the page (the gateway sent back "the player", a first person word outside quotes, a
  bracketed note, and a question from a person who asks none).
- **Several characters.** Kept rulings, memory views and last passages are per character; parts, things and marks are the
  world's. Any fact a ruling should respect has to come from the world's state, not from one scene's prose (a3#10).
- **The stub's limits.** Nothing here measures what Gemma does with the reading or the ruling; the grammar and the engine's
  handling of each answer are measured.

## 9. Seams

S1. `engine/act.py resolve` (`:1133-1302`) and `apply` (`:1331-1374`). The one place a ruling becomes state, and its two
"unsupported" exits (`:1167`, `:1240`) are where every sensible, inexpressible act ends today. A general record of "what is now
true here" would be written here, in the act's own operation.

S2. `engine/targets.py targets_for` (`:66-123`). The one list a ruling may name. Three omissions account for a, b, f and R2:
the part's state is left out of the line (`:92`), the character's own items are not listed (`:93`), hidden things are not
listed. Every reader of targets (`act.request`, `shape`, `kept`, `_chain`) follows it.

S3. `engine/act.py request` (`:73-97`) and `shape` (`:166-258`). What the dungeon master is shown and what it may write. A
block of the place's standing facts in the request, and a shape wider than ten words on a part, are both made here; the grammar
is rebuilt for each call already.

S4. The briefs, and above all the truth layer. `engine/truth.py` is, in its own words, the one assembly "read by every speaker
and every checker", built of facets that each read one part of the state and tag who may know it: "Adding a system to the world
means adding a facet (the @facet decorator) and naming it in a profile; nothing else changes" (`engine/truth.py:1-16`; profiles
at `data/rules/truth.yaml:36-41`). No facet reads a part's state, a thing lying about or a place mark today (the `here` facet is
the authored lines, `:376-409`). A facet of what has been changed here would reach townsfolk, hires, banter and the narrator's
view in one place. Beside it: `scenes/world.py place_passage_request` (`:4811-4855`) with `scenes/world_prompts.py
narration_request` (`:193-237`) for the narrator, which already carries parts, marks and things; `scenes/world.py talk_request`
(`:6204-6267`) and `npc_context_parts` (`:6714-6772`) for a person's own standing and memories; `interpret` (`:5103-5233`) for
the reader.

S5. Witnesses: `engine/act.py:1249-1251`. **Tried in this process, with no file of the repository changed**
(`trace/seam_probe.py`; `out/seam_probe.json`; traces `s0_`, `s1_`, `s2_`). The doors were barred before the innkeeper, the
server and the cook, and then people were asked about it.
- s0, the code as it is: journal witnesses `[]`; the innkeeper's request holds nothing; "The doors? They are as they always
  are.", the same after a reload and the next day.
- s1, `Acted` given the people present as its witnesses (what `engine/act.py:648` and `:1428` already compute for a situation's
  row) and nothing else: the innkeeper's request gains, under the game's existing heading, "WHAT THE STRANGER DID HERE LATELY
  (only what you saw or everyone knows): today: the stranger acted (The double doors is barred now.): success"; still there after
  a reload, and the next day as "yesterday"; the smith, who was not there, is not told. No new store: it is read from the journal,
  for 10 days, the newest 150 rows, 8 lines at most (`data/rules/truth.yaml:48-51`).
- s2, plus a witness line on `Acted` and a `memory` entry for `acted` (the two other pieces the deed infrastructure names for a
  new deed, `engine/domain_events.py:176-181`): three `witnessed` memory rows, a first hand kind, "Saw {them} at it: The double
  doors is barred now.", shown under YOUR MEMORIES OF THEM, inside the existing cap (witnessed 20, `data/rules/memory.yaml:16`).
- What it does not give: the words are the engine's change line, not the act (no staff); the narrator's place passage does not
  read this facet though its profile lists it (`data/rules/truth.yaml:41`; `scenes/world.py:4816-4855` reads happenings, news,
  the fallen and the streets); and knowing is not binding: nothing stops the innkeeper's door being opened.

S6. The telling: `engine/act_outcome.py tell` (`:106-110`) and the event text (`engine/act.py:1289-1296`). The ruling's `works`
is already paid for on every call and reaches nobody.

S7. Making room: `engine/ruling.py make_room` (`:276-313`) and `engine/features.py register` (`:303-336`). A fixture of a room
needs a kind that is not a cave's, no rolled contents, and a budget that does not answer "nowhere it could be"; a creature needs
a need kind that is not `person`.

S8. Three small rules that drop or bend today: the reader's mark (`engine/act.py:774`, `scenes/world.py:4138-4139`); the move
repair (`scenes/plan_repairs.py:331-353`); a refusal's stand-in (`scenes/world.py:2312-2319`). And the reuse key
(`engine/act.py:398-402`), which should change when the place's parts do.

## 10. Where a document or a comment and the code disagree (the code is right)

- `llm/contracts.py:1992`: "works: ... as it would be seen; the narrator is told no more". The narrator is told nothing of it
  (`engine/act.py:1289-1296`).
- `data/rules/improv.yaml:1-5`: a working act's effect "leaves the place's mark that every speaker and the narrator see". Its
  writer runs only inside a trial that ships off (`engine/world_improv.py:326`), and no speaker reads marks
  (`scenes/world.py:6714-6772`).
- `scenes/world.py:7340`: an improvisation is "read for what it is after, rolled, and made true either way". It is made true
  only when a listed change or a need expresses it (`engine/act.py:1167-1168`).
- `data/rules/objects.yaml:1-3`: a thing a ruling makes "can be picked up, carried, dropped, broken and found again". Once
  hidden it cannot be found (R4).
- `data/rules/truth.yaml:46-47` and the narrator's profile (`:41`): a deed those present saw "is known to them, and to the
  narrator". The narrator's place passage request never reads that facet (`scenes/world.py:4816-4855`).
- `engine/actions.py:187-189` and `scenes/world_prompts.py:53` ask the reader to call "barring a door, rigging a snare, carving
  a mark" `other` and to write a `mark` for "carving something, hiding an item"; the mark of an `other` step is discarded
  (`engine/act.py:774`).

## 11. The driver, for later phases

- `session-scratch/survey/trace/driver.py`: importable; its header documents every call. In short:
  `d = driver.Driver(name, location=, cls=, switches={...}, data_switches={...})`, `d.boot()`, `d.setup(label, fn)`,
  `d.play(line, reading=, ruling=, passage=, reply=, answers=, roll=, who=)`, `d.reload()`, `d.seat(who)`, `d.peek()`,
  `d.dump(path)`, `d.markdown()`, `d.restore()`. Each record carries the model calls in full, the watched handlers with
  file and line, the operations, the page, a diff of every table of the save, the read models, and the next line's two requests.
- `session-scratch/survey/trace/traces.py`: `python3 traces.py` (all, 45 s), `python3 traces.py --digest a2 c`
  (some, printed short). A new mechanism behind a switch is tested by adding `switches={"NEW_SWITCH": True}` to a Driver and
  replaying the same lines; `evidence.py` then compares.
- `session-scratch/survey/trace/out/`: one `.json` and one `.md` a trace, `summary.json` (a row a
  record), `switches.json` and one `sw_*.json` a switch, `evidence.txt`, `evidence_lines.txt`, the control run's two summaries.
- `session-scratch/survey/trace/control.py`: compares the two control summaries (`--rerun` plays both again).
- `session-scratch/survey/trace/seam_probe.py`: section 9's S5, 13 seconds. It shows the pattern for
  trying a seam without editing the repository: patch in the process, play the same lines, compare the requests.
- It writes only under its own folder: saves, logs, run files and byte code are redirected before any module of the game is
  imported (`driver.py _isolate`).

## 12. Housekeeping

`git -C /home/user/dnd_ai status --porcelain` at the end lists three untracked files, none of them made by this reader:
`data/replay/unintended.yaml`, `tools/unintended_run.py`, `tools/sim/unintended_run_1000_test.py` (first seen at 02:50 UTC, while
this reader was writing only under the scratch folder; their header says f1000). They were left alone. This reader's runs wrote
nothing under the repository: the game's saves, logs and run files and Python's byte code were redirected to the trace folder
before any module of the game was imported, and the one test file was run with the same redirection. The repository's ignored
folders (`saves/`, `run/`, `sim_out/`, `tools/sim/.ran.json`) hold only other processes' files, by name and by time. This
reader's saves, logs and byte code under the trace folder were removed at the end; the six scripts and `out/` were kept.

## Not read

- No design document beyond `GOALS.md` lines 1 to 145 and `docs/design/00_start_here.md` in full. Docs 02, 05, 14, 63, 70, 72, 73
  and the surveys S01 to S10 were not opened; what is said of them here is their row in `00_start_here.md`.
- The other fourteen readers' reports in the survey folder were not read.
- Read in part only: `scenes/world.py` (the turn, `understand`, `run_step`, `interpret`, `on_talk`, `on_other`, the narrator's
  path, `talk_request`, `npc_context_parts`; not the other 5,000 lines), `engine/act.py` (all but `problems`), `engine/features.py`
  (all), `engine/objects.py` (all), `engine/ruling.py` (all), `engine/targets.py` (all), `engine/act_outcome.py` (all),
  `engine/world_improv.py` (lines 60 to 335), `engine/markers.py` (all), `engine/ledger.py` (all), `engine/reactions.py` (lines 1
  to 75 and 158 to 186), `engine/intent_audit.py` (lines 236 to 410), `scenes/audit_actions.py` (all), `npc/life.py` (lines 505 to
  720), `scenes/plan_repairs.py` (lines 325 to 374), `simlib.py` (all), `tools/sim/fake_llama.py` (all), `config.py` (all).
- Tests read: `act_595_test.py`, `physical_placement_c201_test.py` (both in full), `talk_reopen_759_test.py` (lines 1 to 140);
  the docstrings only of eight more. One test file was run: `physical_placement_c201_test.py`.
- Not opened: `engine/body.py`, `engine/act_object_scope.py`, `engine/improv_material.py`, `engine/owned_act.py`,
  `engine/registered_opening.py` beyond its first 30 lines, `engine/physical_placement.py` (its use was read in the test), `scenes/placement_play.py`
  (lines 100 to 125 only), `scenes/contract_turn.py`, `scenes/deed_first.py`, `engine/obligations.py`, `engine/situation_parts.py`,
  `engine/memory.py` beyond its first lines, `engine/truth.py` beyond lines 1 to 30, 372 to 417 and 551 to 589,
  `engine/budget.py` beyond `allow`, `llm/gateway.py` beyond `generate`'s head, `llm/contracts.py` beyond the reply, decision, effect and ruling classes, `tools/rerun.py`, the recordings.
- Not played: combat, the road, dungeons, camp, companions and hires, shops and the deal card, the mentor, a situation's parts
  (an act that changes a situation's part goes through `engine/act.py:1397-1415` and was not traced), acts left waiting for a
  ruling (`engine/act.py:977-1053`), a failed or partial roll on a change (one failure only, g#10), a second character with her
  own kept rulings beyond the pull.
- Trials whose own reading was not scripted, so their real behaviour is unknown here: `ACTION_CONTRACT_PILOT`,
  `LODGING_AGREEMENTS`, `OWNED_ACT_SEMANTIC`. `IMPROVISED_EFFECT_CHOICES` was played for two of its four effects (rig, block).
- No real model was run. Every answer of a model in these records was scripted or the stand-in's.

**Changes**

2026-12-21 19:20 -0800 | claude fable 5.2 | first writing: the dynamic trace of twelve unintended inputs for the design session, from HEAD 51223b4
2026-12-21 19:58 -0800 | claude fable 5.2 | the truth layer's facet for deeds and the in-process probe of the witness seam added; the control run's count made exact
