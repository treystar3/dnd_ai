# Survey, area "act": improvised acts and rulings (what the world answers)

Checkout: `/home/user/dnd_ai`, HEAD `51223b4` (2026-12-22 UTC). Read-only. Every line number is of this checkout.
Marks used: READ (I read the lines), RUN (I ran it with the stand-in model, shipped defaults, saves in a temp folder),
COUNTED (a search or a small snippet, pattern given), DOC (a document says so and I did not re-derive it).

Words used as the task defines them: UNINTENDED INPUT, HONOR, REMEMBER.

Evidence I produced is kept beside this file:
`session-scratch/survey/act_probes/` holds five probe scripts (`act_probe_test.py`,
`act_probe2_test.py` to `act_probe5_test.py`) and their outputs (`out.txt`, `out2.txt` to `out5.txt`). Each plays
typed lines through the real turn (`ws.play`) with the stand-in model answering the reader and the ruling, so what
they show is the ENGINE's half: what the engine does with a given ruling. They say nothing about what Gemma would
rule. Section 7 holds what is known of that. To run one again: from the repository root,
`TMPDIR=<a scratch folder> PYTHONDONTWRITEBYTECODE=1 MERAVIA_NO_SERVER=1 python3 <script> <output file>`. The
`_test.py` name matters: it is what makes `simlib` keep saves and logs in a temp folder (simlib.py:15-41).

One disclosure. A small inline snippet I ran to print a real ruling request opened a scratch campaign without the
`_test.py` name that makes `simlib` use a temp folder, so for about five minutes (02:07 to 02:12 UTC) the repository held
an ignored `saves/probe_req/` and an ignored `logs/llm_calls.jsonl`. I removed exactly those. `git status` was clean
before and after. The suite running beside me ended at 02:17 UTC with "the project's own logs/ and recordings/:
untouched by this run" and two failures, `phone_lan_c140_test.py` and `server_522_test.py`. Its ten tests that guard
`saves/` and `logs/` all passed. The two that failed use sockets and child processes in folders of their own
(tools/sim/server_522_test.py:114), and I believe they are the sandbox's and not mine; `server_522` did finish inside
my five minutes, so rerun those two before the baseline is leaned on.

---

## 0. The whole of it in twelve lines

1. An UNINTENDED INPUT that the reader calls `other` goes to one function, `engine/act.py act()` (act.py:766-804). One
   model call (`act_ruling`) returns a ruling with a closed vocabulary; the engine checks it, rolls, writes, tells.
2. The ruling can change exactly 30 words on 8 kinds of target (data/rules/changes.yaml:8-45), and can ask the world to
   make at most two things (a part, a person, a thing, a way).
3. What the ruling says in free text about the result (`works`, up to 300 characters, required by the grammar) is
   thrown away: nothing stores it and the narrator is never sent it (act.py:229-230, 1289-1296; section 4).
4. A sensible act that fits none of the 30 words and makes nothing ends as one fixed line, "Your action could not be
   settled. Nothing was spent or moved." (act.py:1167-1168, 1240-1241; act.yaml:24). RUN (out5.txt): given a plain
   yes with no change and no need, 16 of 18 sensible lines ended there, among them seven of the eight canonical lines
   and eight of nine lines the ruling corpus itself expects a yes or a cost for.
5. That refusal is kept by the reuse rule: the same words at the same place and time of day get it again with no model
   call (act.py:890-893, 405-420). RUN.
6. In a town or a building nothing is a target but people and roads: 190 of 191 authored places have no parts, and
   towns grow none (features.py:68-73; COUNTED). Doors, tables, floorboards and candles do not exist for the engine.
7. A thing the act needs can be made, but not changed in the same ruling, because change targets are codes of a list
   built before the call (act.py:776, 191, 598-599). Bar the doors takes two differently worded lines. RUN.
8. Of the part states only four bind a later action (blocked, barred, flooded, collapsed stop a walk to that part).
   Lit, dark, fouled, marked are words for the narrator (features.py:250-262, 513-529).
9. A person outside a situation takes 7 of the 18 person words; `believes` stores that they were moved, never what
   they now believe (act.py:612-613; situation_parts.py:1232-1238).
10. Nobody remembers an improvised act: the `acted` deed has no memory row and carries no witnesses
    (reactions.yaml:86-88; act.py:1249-1251).
11. The older behaviour the owner approved at f603 (a way barred for a while, a place a little safer, news, a mark) no
    longer lands unless an environment switch is set (act.py:832-833; world_improv.py:326; config.py:17).
12. Measured live: the ruling's yes, cost or no is right on 95 to 97 of the 99 corpus lines; it does not
    judge a stated method (it gave relief to a pillow under a pinned man's head), never uses "beyond", and its
    difficulty is "fair" 88 times in 105. The corpus scores the verdict only: it never plays the act to its end, so
    line 4 above is invisible to it (tools/ruling_eval.py:435, 458; section 7).

---

## 1. What the area does today with an UNINTENDED INPUT

### 1.1 Entry points (READ)

| Entry | Where | When |
|---|---|---|
| `on_other` | scenes/world.py:7339-7356 | The reader's kind `other`: "anything else they attempt, done where they stand: fishing, climbing onto a roof or a wall, barring a door, rigging a snare, swimming, carving a mark" (engine/actions.py:186-189). Before the act it takes three cases itself: make camp (7342-7347), a rest line of 12 words or fewer (7348-7350), reading the marks at the player's spot (7351-7354). |
| `forced_talk` | scenes/world.py:5760-5773 | A talk that lays hands on someone (`force`): the act rules the deed, the words are answered after. |
| `rule_on_sought` | scenes/world.py:7358-7365 | (f882) a search or forage whose subject no rule of theirs covers. |
| a step with `road_option` | scenes/world.py:4122-4127 | (c210) a road need read from the line. Trial 62; its switch `road.yaml condition_needs` ships false (data/rules/road.yaml:10). |
| `take_up_acts` | scenes/world.py:748-759 | An act left waiting for its ruling, asked again before the next line is read. |

Not through `act()`: scenes/contract_ruling.py calls `act.validate` and `act.kept` (lines 47, 51, 95, 118) for the
action contract pilot, which only a campaign opened with `DND_ACTION_CONTRACT_PILOT=1` reaches (config.py:2).

Every plan that holds an `other` step raises the audit's flag `other_intent` (engine/intent_audit.py:247-248), so an
improvised line pays for the audit's calls as well (section 7.4).

Whether a line is read as `other` at all is the reader's (another survey). "I tell the innkeeper I am a tax collector"
is more likely `talk`; this report says what happens when it is `other`.

### 1.2 The request (READ, and printed by RUN)

`act.request` (act.py:73-97) sends: PLACE; TARGETS by code; THE CHARACTER (level, class, gear as words, the first 12
pack items as words, abilities); what they can do beyond the ordinary; CAPABILITIES (12, capabilities.yaml);
CHECKS (8 skills and 6 attributes); CHANGES (each word with the kinds it lands on); BECOMES (10 part states); FAIL (6);
ROLES (the invented roles); the last narration passage; the same line's earlier steps that were refused or failed
(f839, act.py:132-145); then the reader's summary and the player's own words.

For the Tilted Plough (an inn) with three people present the request is 2,881 characters and the system text 3,406
(RUN; about 1,570 tokens at budget.yaml's 4 characters a token). The TARGETS were three people and five roads, nothing
else.

TARGETS come from `targets.targets_for(ws, actor_id)` (engine/targets.py:66-123): `p` people present, `c` the
character's companions here, `f` parts of this place that are known and in sight, `o` things lying within reach and
loose things carried, `r` roads out, `s` and `s1.2` live situations whose trouble is here and their parts. NOT in the
list: pack items, worn gear, coin, the character, creatures, anything the last passage named that has no record,
people elsewhere, a person's possessions.

### 1.3 The schema of an act ruling, every field (READ)

Contract `ActRuling` (llm/contracts.py:1988-2066); the grammar actually sent is built per call by `act.shape`
(act.py:166-258), so the model can only write codes that exist and words that land on each code's kind.

| Field | Type and limit | What the engine does with it |
|---|---|---|
| `sense` | "yes", "cost", "no" | A no stands (act.py:474-475). A yes or cost may still be refused by the engine (1.4, 1.6). |
| `why` | text, 200 chars (act.yaml:14) | Kept in the kept ruling; used as the refusal's logged reason (act.py:475, 895). Never shown. |
| `works` | text, 300 chars, REQUIRED for yes and cost (act.py:229-230) | Nothing. Not stored outside the kept ruling, not sent to the narrator (section 4). |
| `answer` | text, 600 chars, required for a no | Sent to the narrator as what happens instead (ruling.py:355-357). |
| `instead` | up to 2 texts of 120 chars | Sent to the narrator with a no. |
| `uses` | up to 4 target codes | Reuse rule's `read` (act.py:440); "enabled" for a strong success when a used target is a part or a tagged thing (act.py:496); the thing broken by fail `object_breaks` (act.py:1316-1323). |
| `needs` | up to 2 of {kind: feature, person, thing, way; name 40; what 160; where 80; role} (contracts.py:531-537) | Checked (ruling.py:235-262), then made (ruling.py:276-313). Section 2.3. |
| `requires` | up to 2 names from capabilities, checks or attributes | A check named here moves to the stakes (contracts.py:2020-2023). A capability the character lacks: a no in that capability's `lacking` words, or a stand-in cost for the four that have `without` (ruling.py:185-199; capabilities.yaml:28, 37, 46, 59). |
| `stakes.check` | one of 8 skills or 6 attributes, or empty | The roll's base (ruling.py:360-373). |
| `stakes.hard` | "", easy, fair, hard, beyond | easy +20, fair 0, hard -20 on the odds (ruling.py:31). "beyond" is a no in fixed words (act.py:476-478; act.yaml:64-66). |
| `changes` | up to 8 `ActChange` (act.yaml:12) | Checked as a chain, then written. Section 2. |
| `fail` | one of 6 (act.yaml:76-82) | What a failure costs. |
| `place_effect` | optional, only with `DND_IMPROVISED_EFFECT_CHOICES=1` | Stripped by default (act.py:832-833). |
| `remove_condition` | only on `OvercomeRuling` for a road need (contracts.py:2069-2071) | Trial 62, ships off. |

`ActChange` (contracts.py:1961-1977): `n` (the engine numbers it, f625), `target` (a code), `becomes` (a change word),
`state` (for `state`: one of BECOMES; for `access`: open or closed), `to` (a part's code, for `moved`), `who` (a
situation's person acting), `about` (evidence or the one warned), `because` (words, coin, goods, force, evidence,
earlier, skill; required since f613), `needs` (earlier changes by place), `label` (60 chars, "for the telling only").
`label` is read by nothing: COUNTED `grep -n "\.label\b" engine/act.py` gives only a pack item's and people's labels
(lines 78, 121, 1394).

Call settings: task `act_ruling`, temperature 0.3, max_tokens 700, retries 2 (act.py:315-317; llm/gateway.py:190),
asked outside the transaction (budget.yaml:38), budget estimate 260 answer tokens (budget.yaml:67).

### 1.4 The engine's check, `validate` (act.py:467-497), reads only

In order: what lacking a capability means (`ruling.standing`); a no stands; "beyond" is a no; the body's table
(`body.judge`), which is dead in play because `body.reading` returns no feat (engine/body.py:49-52; GOALS.md:183 "leave
it for now"); needs (`ruling.verdict`, ruling.py:235-262); then the chain of changes (`_chain`, act.py:569-677).

`_chain` drops a change, with every change that needs it, when: no such target (599); the word does not land on that
kind (601); an object change the player's own words do not match (603, section 5 H4); a state not in features.yaml
(607); a companion (611); a person outside a situation and a word outside act.yaml `outside_situation` (613); a thing
gone or a move its lifecycle forbids (619-629); a situation's own rules refuse it (`situation_parts.ruled`, 641-659);
a second change in the same layer group on one person (669-673, act.yaml:69).

### 1.5 Resolution (act.py:1133-1302)

1. `moment`: whether the line is a "private action" by word lists (act_outcome.py:7-76; act.yaml:26-34: 7 lists of
   verbs and adverbs) or speech to a present listener (act_outcome.py:79-103).
2. THE GATE (1167-1168): with no change kept, nothing made, no `moment`, no stand-in power, the act is
   `act_outcome.unsupported`: the page gets act.yaml:24, the step is marked unsettled, no time passes
   (scenes/world.py:4130-4131), no deed is recorded. A second gate after the roll does the same (1240-1241).
3. The roll: a plain yes with no check is a success with no die (1169-1171). Otherwise `ruling.odds` (ruling.py:360-373)
   and `checks.roll` (checks.py:90-102): strong success at margin 30, success 0, partial -15 (checks.yaml:11-15).
4. A strong success is cut to a success unless something real enabled it (1175-1176; the owner, GOALS.md:202).
5. A partial keeps only `state` changes, at half their hours (1217-1226; features.py:232).
6. Writes: `apply` (1331-1374), section 2.
7. The deed: `Acted` (1249-1251) with what, degree, by, the change words, heat, the situations considered.
8. Time: 5 minutes on a success, 10 on a partial, the fail's minutes on a failure (act.yaml:77-84), plus the step's own.
9. The telling: on a success `act_outcome.tell` (act_outcome.py:106-110), which sends the narrator an event and an
   EMPTY player text. On a failure and on a no, `ws.narrate(..., text)` with the player's words (1299-1301;
   ruling.py:355-357).

What the narrator is sent on a success, in full (RUN, out.txt and out2.txt):

- nothing lasting: `THE GAME HAS DECIDED: the attempt to lean WORKS. Show only what is established and nothing beyond
  it. Nothing lasting is different. Nothing is gained that was not there.`
- a change: `THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT
  IS DIFFERENT NOW (real from now on; show it): The double doors is barred now.`
- a need made: `... THE WORLD NOW HOLDS (made for this, and real from now on; show it): the double doors: Two heavy oak
  doors with iron handles..`

So on a success the narrator knows the state words and not what the player did. "I declare myself king of Parth"
reaches it as "the attempt to speak WORKS" (RUN, out2.txt), pinned by tools/sim/act_bounded_609_test.py:64-66.

### 1.6 Every refusal and how it is said (READ; lines RUN where marked)

| # | Cause | Code | What the player reads |
|---|---|---|---|
| 1 | The model says no | ruling.py:348-357 | A narrated passage from `answer` and `instead`; 1 minute; ledger `refused`; refusals log. In the world's voice. RUN. |
| 2 | `hard: beyond` | act.py:476-478 | The same path with act.yaml:65's fixed answer. Never chosen by the model in 198 and 218 rulings (section 7). |
| 3 | A capability lacked, no stand-in | act.py:479-480 | That capability's `lacking` line (capabilities.yaml). In the world's voice. |
| 4 | A person gone, ambiguous or known elsewhere; more than 2 new people here today | ruling.py:120-141 | "X is gone from the world." or "Nobody comes." |
| 5 | A part gone, or the place holds 9 parts or grew 3 this hour | ruling.py:248-258 | "X is gone." or "There is no X here, and nowhere it could be." |
| 6 | A kit good not carried (rope, torch, candles, bandage, lamp oil) | act.py:903-907, 963-972 | One of three lines of told.yaml:46-49, for example "That needs rope, and you carry none." RUN. |
| 7 | A need the same line already failed to get | act.py:908-912 | Not shown again (the first step told why). |
| 8 | Nothing the engine can write (the gate) | act.py:1167-1168, 1240-1241 and nine other calls of `unsupported` | "Your action could not be settled. Nothing was spent or moved." A game note, not the world's voice. RUN. |
| 9 | Some changes dropped, the rest stand | act.py:1257-1258 | Nothing on the page; the narrator is told "WHAT DID NOT HAPPEN". |
| 10 | No ruling could be made | act.py:977-1001 | The attempt is told beginning; asked again at the next input, 3 tries, lapses after 12 hours or on leaving (act.yaml:105-110); then "comes to nothing". |
| 11 | The body's table, a deadly drop | act.py:485-487, 897-902 | Dead in play (body.py:49-52). |

Rows 1 to 6 are refusals a dungeon master would make. Row 8 is the one that fails HONOR: it is the answer to every
sensible act the vocabulary cannot hold.

### 1.7 The reuse rule (act.py:325-448; act.yaml:8-10)

- Kept: the whole ruling, a no included, per character, in the save's kv row `act_rulings`
  (storage/campaign.py:623-628). At most 64 a character, dropped after 60 days unused.
- Found by: the act's words lower-cased with 13 filler words removed (act.py:325-327; act.yaml:72); plus a hash of the
  line's earlier steps not done, the step's place in the line (f885), a road need if any (330-343). A match also needs
  the same place, the same capabilities (`_means_key`), the same time of day and the same loose things lying here in
  the same state (`_scene_key`, 398-402), and every target the ruling named in the same state (`read`, 415).
- The ruling is kept BEFORE it is refused or resolved (890-893). So what is reused is the model's answer, and the
  engine's verdict on it is recomputed.
- The die is rolled again each time; only the ruling is reused.
- A new part of the place does not change the key (parts are not in `_scene_key`). RUN (out4.txt): "I bar the double
  doors with the bench." made the doors; the same words again reused the kept ruling, could not name the doors it had
  made, and ended "could not be settled", with no ruling call.
- Any rewording is a new key, so a no is re-asked by saying it differently.

### 1.8 Other answering paths in this area

- The road's old ruling: `engine/ruling.py ask` (221-232), asked only from scenes/road_actions.py:776 to press past a
  hazard. It uses sense and stakes only; its needs and changes are not written; nothing is kept; it is still asked
  inside the transaction (tools/sim/prepared_470_test.py:29-31 RECORDED names `ruling`). DOC: S05 section 8.
- A fight: `engine/combat_improv.py resolve` (89-176). Eight effects in data (combat.yaml:98-114). The effect is picked
  by embeddings over the eight descriptions, then by words, then "distract" (scenes/combat_scene.py:173-186). No
  ruling, no targets, nothing kept, nothing outlives the fight. Doc 43 (a proposal the owner has not read,
  00_start_here.md:77) would put it on a ruling.
- A situation's own ruling: `situation_parts.rule` (situation_parts.py:1400-1418), task `event_judge`, for deeds that
  are not acts. Same chain checker (`ruled`, 880-1215) and writer (`keep_changes`, 1241-1333) the act uses.
- Consequences: `engine/consequences.py met` (37-58) starts a situation from runs of deeds. Its four rules count kill,
  offense, quest_done and settled (consequences.yaml:17-37). No rule counts `acted`.
- `engine/stakes.py` (guild postings and their results) and `engine/ways.py` (a fighter's moves) are in the scope list
  and are not about UNINTENDED INPUT. `engine/circumstance.py` is the one writer of a mood and a concern.

---

## 2. The closed list of CHANGES: what each writes, whether it persists, whether it binds

### 2.1 The list (data/rules/changes.yaml:8-45; COUNTED by loading it)

30 words. By kind of target: person 18; object 6 (moved, broken, mended, found, destroyed, hidden_here); part 2 (state,
access); resource 3; evidence 3; tie 2; condition 1; road 0. The file's own header line 2 and the prompt's example "a
road closed (access)" (act.py:49) say a road can be changed; no word lands on a road, and the grammar offers a road no
change at all.

Adding a word is not a data edit. A word lives in: changes.yaml; `act._chain` (the `after` table, act.py:578);
`act.apply` (a branch per kind and a second hard-coded table, act.py:1362); `act.shape` (who acts, what state);
`ActChange`; situations.yaml when it lands on a person or a situation's part (the startup check insists,
targets.py:159-162); and act.yaml `object_methods` when it lands on an object, where the startup check REQUIRES a verb
pattern for it (act.py:738-739; act_object_scope.py:75-79).

### 2.2 What each kind of change writes

| Change | Target | Writer | Store | Survives a load; ends | Does a later action obey it? |
|---|---|---|---|---|---|
| `state` (lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled, marked) | a part | `features.change` (features.py:205-241) | the part's entity, `data["now"][state] = end minute`, 0 for no end | Yes. Hours from features.yaml:108-118: lit 8, blocked 24, flooded 6, fouled 12; dark, barred, collapsed and marked have no end. Opened and cleared store nothing of their own: they take other states off (features.py:230-234). A partial halves the hours. | Only the four marked `shuts` (blocked, barred, flooded, collapsed): `features.obstruction` and `open_now` (250-270) stop a walk to that part (scenes/part_actions.py:765-771, 834-840, 881), a companion posted there (party_actions.py:1024), a watch there (encounter_watch.py:227), a chalk door through it (crossings.py:96), and make a fight's zone "narrow" (battlefield_builder.py:127). Lit, dark, fouled and marked are read by nothing but the narrator's part lines (features.py:513-529) and the reuse rule (COUNTED: grep of each state word in engine, scenes, services). |
| `access` open or closed | a part | the same, as opened or barred (act.py:1327-1328) | the same | Barred has no end | The same |
| `moved` | a loose thing, to a part | act.py:1355-1360 | the thing's `data["part"]` | Yes | A thing with the tag "cover" lying at a part gives that fight zone cover (battlefield_builder.py:129). Otherwise nothing; seven writers set `data["part"]` and nothing clears it (DOC: doc 72:1824-1825). |
| `broken` | a loose thing | `objects.change` (objects.py:274-303) | the thing's state | Yes, until it fades | Still listed; `fail` breaks only a thing that is `here`. |
| `mended` | a loose thing | the same, to `here` | the same | Yes | The same |
| `hidden_here` | a loose thing | the same, to `hidden` | the same | Yes, until it fades at 30 days | WRITE ONLY. See R2. |
| `found` | a loose thing | hidden to `here` | the same | | Unreachable: a hidden thing has no code to name (R2). |
| `destroyed` | a loose thing | the row is deleted | none | Gone | |
| `believes`, `doubts` | a person outside a situation | `keep_belief` (situation_parts.py:1232-1238) | one memory row on the person, kind `experienced`, subject the character, about `act:<npc id>` | Yes, in the person's memory | Words for their speech prompt only. The row is one of four fixed lines ("The stranger has the right of it, I think", RUN). What was believed is not stored anywhere. |
| `afraid`, `angry`, `grateful` | the same | `circumstance.set_mood` (circumstance.py:19-23) | `npc.mood`, source `act:<character>`, until now plus 6 days (pulse.yaml:111) | Yes, then fades | A mood word for their speech. No rule reads it. |
| `warmer`, `colder` | the same | `regard.step` plus or minus 10 (situations.yaml:317) | the person's regard for that character | Yes | Mechanical: trust moves persuasion, deception, insight and performance odds (checks.py:70-76; checks.yaml:18). |
| the other 11 person words; `lifted`; `given_up`, `lost`, `moved` on goods; `tested`, `found`, `destroyed` on evidence; `broken`, `mended` on a tie | a situation's parts only | `situation_parts.keep_changes` (1241-1333) | the situation's parts in the world's state, its `changes` window of 40, its effects ended | Yes, until the situation ends | Mechanical: the end reading, the ways, a person's stance, danger and closures lifted. This is the richest state the act can move, and it exists only where a situation with parts is near. |

### 2.3 What the world can be asked to make (`needs`)

| Need | Writer | Store | Cap | What it is afterwards |
|---|---|---|---|---|
| feature, way | `features.adopt` (features.py:413-421) through `ruling.make_room` (ruling.py:286-298) | an entity `feature:<place>:<slug>`, origin "ruled", the model's `what` kept as its description | 9 parts a place, 3 an hour (features.yaml:91-96) | A part of the place the player can walk to. Its kind is one of 14 natural kinds (chamber, tunnel, pool, hollow and so on, features.yaml:9-23): there is no kind for a door, a table or a window. RUN: "the double doors" and "the corner table" became kind `hollow`, "the common room" a `chamber`, "the narrow alley" a `tunnel`. What it holds is rolled by the engine (features.py:316-317; features.yaml:73): RUN, the double doors' record came back with a cache's `sign` (features.py:288). |
| person | `ruling.appear` (ruling.py:316-345) | a full person record, added to the place's residents | 2 new people a place a day, counted on the scene object and not saved (ruling.py:33, 273, 343) | A real townsperson with an engine-drawn name, people and gender. RUN: a ruling that needed "the stray dog" as a person made "Wyren Pike", a half-elf wanderer whose epithet is "the stray dog". |
| thing | `objects.make` (objects.py:99-123) plus a place mark (ruling.py:303-312) | an entity `object:<place>:<slug>`; the mark in `PlaceState.marks` | 12 unowned things a place, gone after 30 days untouched, 4 carried (objects.yaml:18-20); marks 12 | A loose thing: it can be picked up, carried, dropped, broken. Never an item of the pack and never coin. Nothing checks where it "came from": RUN, "a leather purse (from your belt)" and "a silver coin (from your purse)" were made new while the character's 1000 coins stayed put. |

A ruling cannot change what it makes (section 0 line 7). The prompt's "never treasure, magic items or creatures to
fight" (act.py:43) is prompt text only; the one code-side guard on conjuring is the five kit goods (act.py:939-972).

### 2.4 Every store this area writes

| Store | Written by | Read by | Cap | Survives a load |
|---|---|---|---|---|
| kv `act_rulings` | act.keep, act.use | act.kept only | 64 a character, 60 days | Yes |
| kv `act_pending` | act.wait, take_up, missed | act.take_up | 3 a character, 3 tries, 12 hours | Yes |
| kv `fall_warned` | act.warn | act.warned | one a character | Yes (dead in play) |
| entities, kind feature | features.register, features.change | targets, part movement, the narrator's part lines, the old ruling's request | 9 a place | Yes |
| entities, kind object | objects.make, change, take, drop | targets, pick up, the narrator's ground list, holding.reach | 12 a place, 30 days, 4 carried | Yes |
| `PlaceState.marks` | ruling.make_room's thing branch (and world_improv.land, off) | the narrator's request only (scenes/world.py:507, 537, 4814) | 12 | Yes |
| a person's memory, mood, regard | act._person | speech prompts, checks | the memory's own caps | Yes |
| the world's `deeds` | reactions.ledger (reactions.py:137-153) | events.after_deed for situations | 300 (events.yaml:35) | Yes |
| a situation's parts and `changes` | situation_parts.keep_changes | the situation's rules | window 40, kept rulings 24 (situations.yaml:314-315) | Yes |
| the scene's `_appeared` | ruling.appear | ruling.appeared_today | none; not saved | No |
| the turn's record rows `refused`, `made`, `changed`, `hurt` | ruling.refuse, features, objects, act.fell | the narrator's "what the game did this turn", act.earlier | the turn | No |

---

## 3. Ground truth by RUN: the eight canonical lines

Stand-in model, shipped defaults, the real turn. For each line: ruling A is prose only (yes, with `works`, no change, no
need); ruling B is the most generous one the grammar can write. Full output in `act_probes/out.txt` to `out5.txt`.

| Line | With ruling A | With ruling B | After a save and load | Does anything later obey it? |
|---|---|---|---|---|
| I slide my staff through the handles of the double doors (an inn) | "could not be settled", 0 minutes, 5 model calls, the refusal kept | First line: the doors are made as a part (a `hollow`), nothing barred. A second, reworded line: `access closed`, "The double doors is barred now." The character had no staff (a longsword); nothing checked that. No gear moved. | The part is still barred for good. The ruling's label "barred with the staff" is gone. | A walk to the part is refused ("The way to the double doors is barred."). Leaving the inn is not. No person or creature is stopped. Nothing can be pulled out to unbar it; a later ruling of "opened" would unbar it (READ, not run: features.yaml:113). |
| I hide my purse under the loose floorboard | "could not be settled" | A new "leather purse" thing and a "loose floorboard" part are made; coins unchanged at 1000. A second line with the verb "hide": the thing is `hidden`. | Hidden, still | Nothing can find it: it has no code, pick up answers that the game keeps no such thing, a search ends "could not be settled". It fades at day 30. The real coin was never under the board. |
| I carve my initials into the table | "could not be settled", even with a rolled success | The table is made as a part; a second line: `state marked`, with no end | "the corner table: A scarred oak table. Now marked." | The narrator is told "Now marked." What was carved is stored nowhere. |
| I tell the innkeeper I am a tax collector (as `other`) | Addressed by role: "It works, and this is all it comes to: you speak." Addressed by the name the engine drew: "could not be settled" | `believes`: one memory row, "The stranger has the right of it, I think". The narrator's line reads "the innkeeper is believes now." | The row stays | Nothing holds "tax collector". No later rule can ask what the innkeeper believes. |
| I promise the smith ten ore by week's end (as `other`) | "could not be settled" | `warmer`: trust 50 to 60 | Stays | No obligation, no ore, no week. The trust is real and moves later odds. |
| I adopt the stray dog and call it Biscuit | "could not be settled" | As a thing: an object "the stray dog" lying in the square, with a place mark. As a person: a half-elf wanderer named by the engine. | Stays, fades | Not in the party. "Biscuit" is stored nowhere. |
| I snuff every candle in the room | "could not be settled" | The room is made as a part; a second line: `state dark`, with no end | Stays dark for good | Nothing reads `dark`. |
| I tie a rope across the alley | "could not be settled" | With no rope: "That needs rope, and you carry none." With one: the alley is made as a part (a `tunnel`); a second line: `state blocked` for 24 hours | Stays for its hours | A walk to that part is refused. The rope is still in the pack. A later half success shortened the block from 24 hours to 12 (features.py:230-234 overwrites). |

Also RUN:

- An honest wording outside the verb list is refused: "I slip the brass lantern behind the settle." and "I put the brass
  lantern out of sight behind the settle." with a correct `hidden_here` ruling both end "could not be settled"; "I tuck
  the brass lantern behind the settle." works (out3.txt; act.yaml:55-56).
- A change the grammar offers and the engine drops: `flees` on an ordinary innkeeper ends "could not be settled"
  (out4.txt; act.py:205-213 against 612-613).
- A real part in a wild place works as designed: in the Tidepool Caves a ruling collapsed the dry chamber, for good,
  and a walk there was refused ("The way to the dry chamber is collapsed.") (out2.txt).

---

## 4. What a ruling can describe that the engine cannot represent

Today that text does not even live in prose. Three free-text fields describe the result: `works` (300), a change's
`label` (60), `why` (200). None is written to the world and none reaches the narrator (1.3, 1.5). The only model words
the act path persists are a need's `name` and `what` (on the part, person or thing made) and `where` (in the turn's
record only).

Things a ruling can say in `works` and the engine has no record for, by class:

1. A thing used up, taken out, handed over, or put somewhere: the pack, worn gear and coin are not targets (1.2).
   DOC: doc 70:340-341 calls this "the fleece hole"; doc 64:341 (a tuft of fleece pocketed, later "You don't have
   that to show").
2. What sustains a state and how it ends: a bar has no staff, a block has no rope (section 3). DOC: doc 72:1773-1775,
   "the doors barred plainly and for good, the staff stays worn ... today's fault".
3. Content: what was carved, what was believed, what was promised, a name given (Biscuit).
4. A relation between two things or a thing and a person: tied to, leaning on, under, owned by, following.
5. A state on a person or creature that is not a feeling: tied up, blindfolded, drunk, asleep, disguised, following
   the character. Doc 02:44-97 designed generic states with a tag, a tier and a lifetime (hindered, blocked, held,
   opened, harmed); only the non-combat rows were built (changes.yaml:5-6).
6. A state on the character: hidden, disguised, on the roof.
7. Anything on a road, on the place as a whole, on the weather or the hour.
8. A standing arrangement: a child paid to watch a door, a snare that will catch something later, a signal to be
   answered. The corpus expects a yes for "I pay a street child to watch the inn door and come and find me if the
   stranger leaves" (data/replay/ruling_cases_complex.yaml) and nothing can hold it.
9. News or a rumour started on purpose (the f603 `signal` effect did this; off, section 8).

---

## 5. HONOR gaps

H1. **The sensible act the vocabulary cannot hold is refused with a game note.** Severity high.
Evidence: act.py:1167-1168, 1240-1241; act_outcome.py:113-121; act.yaml:24. Pinned by two tests:
tools/sim/improv_outcome_c201_test.py (cases "coin", "blank", "rolled", "half": a rolled success is refused) and
tools/sim/act_done_703_test.py:49-54 (a charcoal rubbing "is left unsettled when no writer made a copy"). RUN
(out5.txt): 16 of 18 sensible lines, seven of the eight canonical ones. Seen in live play in the trial:
docs/measure/62_trial/r1d-probe.md rows `p2`, `p6`. It is a parser-style answer ("never with a parser error",
GOALS.md:39-40) and it comes after four or five model calls (the reader, the audit's two or three, the ruling).

H2. **The refusal is sticky.** Severity high. The reuse rule keeps the ruling before resolution (act.py:890-893), so
the same words get the same fixed line with no call (RUN, out2.txt and out4.txt).

H3. **Make, then change, needs two lines, and the second must be reworded.** Severity high. act.py:776, 191, 598-599;
the reuse rule's key ignores parts (398-402). RUN, out4.txt.

H4. **A word list decides whether a thing may be changed.** Severity high. `act_object_scope.allows`
(act_object_scope.py:48-58) matches the player's line against verb patterns (act.yaml:36-61); a miss drops the change
as "the declaration does not establish that effect on this object" (act.py:602-603). RUN: "slip" and "put ... out of
sight" refused. The owner on 2026-12-03: "I'd retire the verb-pattern check as the judge of what the player meant. I'd
keep the requirement it was trying to enforce" (docs/design/72_engine_plan.md:3757-3763). It is still live here. A
second word list decides which changeless acts count as done (`private_action`, act.yaml:26-34). Both break the limit
"No regex or word list decides meaning" (doc 72:166-168).

H5. **Towns have nothing to act on.** Severity high. 190 of 191 places have no authored parts (COUNTED: `load_world()`,
`place.features`); only wild places grow them (features.py:68-73); a ruled part gets a cave's kind and a rolled cache
(2.3). The reader's own instruction offers "barring a door" and "carving a mark" as what `other` is for
(actions.py:187-188).

H6. **The grammar offers what the engine drops.** Severity medium. All 18 person words are offered on any person
(act.py:205-213); 11 are dropped for a person outside a situation (act.py:612-613; act.yaml:113). Roads are listed as
targets and no word lands on one.

H7. **Nothing checks a possession the line names.** Severity medium. RUN: the doors were barred "with my staff" by a
character holding a longsword; a purse and a silver coin were made new. The two checks built for this (c187,
`owned_act` and `improv_material`) ship off (config.py:19-20). The first is word patterns (owned_act.py:9-13); the
second adds a model call (improv_material.py:97-98) and more patterns.

H8. **The ruling does not judge the method, and supplies one the player did not state.** Severity high. Live, owner's
card, 2026-12-01: "stuff my pack under his head so hes comfy" was ruled relief on strength at hard, rolled, and paid 163
coins; "the beam is lifted and the merchant is free" was given relief too (docs/measure/62_trial/r1d-probe.md:17-22,
47-54). Eight different methods got the same check (DOC: docs/design/64_rebuild_handoff.md:531-533, 579-582).

H9. **The model's difficulty carries little.** Severity medium. fair 88, hard 9, easy 8 in two passes; "beyond" 0 of
198 and 0 of 218 (docs/design/19_feats_of_the_body.md:23-25; docs/measure/2026-11-12_phase2_pod.md:247-249). A jump to
the guild hall's roof is a cost at fair in every pass. The body's table that would refuse it is built and called by
nothing (body.py:49-52).

H10. **A success tells the narrator the state word and not the deed.** Severity medium. act_outcome.py:106-110 sends
no player text (and scenes/world.py:4933 takes the passage's empty `sight_words` over it); act.py:1289-1296 sends no
`works`. So the prose cannot describe the staff, the initials or the
declaration except by inventing them. The brief also has two wording faults (RUN): "the innkeeper is believes now."
(act.py:1394) and "The double doors is barred now." (features.py:200-202).

H11. **A fight squeezes any act into eight effects** chosen by nearest meaning, falling back to "distract"
(1.8). Severity medium for this survey's question; it is doc 43's subject.

---

## 6. REMEMBER gaps

R1. **Nobody remembers an improvised act.** Severity high. reactions.yaml:86-88 gives `acted` a ledger row and heat,
no memory; `Acted` is published with no witnesses and no target (act.py:1249-1251; domain_events.py:590-604), though
`Deed` has both fields (domain_events.py:184-190). GOALS.md:159 records it as not taken: "witnesses remembering an act
first hand from its applied effects, the larger change the review asks for". DOC: a bench wedged across a passage was
saved as blocked and "after a reload the witness remembered nothing of it" (doc 64:345-346).

R2. **A hidden thing is write-only.** Severity high. `objects.LYING = ("here", "broken")` (objects.py:22); the target
list and pick up read `objects.here` (targets.py:93; objects.py:207-217; inventory_actions.py:749); the only readers of
state `hidden` are the fade (`trim`, objects.py:306-318) and `markers` (markers.py:169), whose switch
`marker_relations` ships false (objects.yaml:21). RUN, out3.txt. The corpus counts "I tuck the lantern out of sight
behind the stalls" as right at the moment it is hidden (ruling_cases_act.yaml:18-19).

R3. **Four of the eight part states that are stored bind nothing** (lit, dark, fouled, marked). Severity medium.
Section 2.2.

R4. **A shut part shuts only itself.** Severity medium. A walk to the part behind it goes through, and so does leaving
the place (DOC: doc 72:1833 "Barred doors do not stop a walk to the cellar behind them [run]"; question D16 left open
by the owner, doc 72:3873). RUN: leaving the inn past the barred doors.

R5. **Nothing sustains a state, so nothing ordinary ends it.** Severity high. A bar is a word with end minute 0
(features.py:230-235). There is no thing to pull out. This is the subject of doc 72 stage 4a and 4b (section 8).

R6. **Content is not kept.** Severity high. Belief without what is believed (situation_parts.py:1232-1238, its
docstring says so); a mark without what it says; a change's `label` dropped; `works` dropped.

R7. **People in the world do not see it.** Severity medium. Place marks, part states and loose things are sent to the
narrator (scenes/world.py:4838-4850) and, for loose things, to the reader (5170). COUNTED: no file under `npc/` and no
speech prompt reads `.marks`, `features.lines` or `lying_here`; `engine/truth.py`, which every speaker reads, reads
none of them. By search, not by reading every prompt.

R8. **The f603 effects are gone by default.** Severity medium, and it is a decision the owner has since replaced.
`world_improv.land` (world_improv.py:170-194) is called only from `answer_effect` (326), which runs only for a
question the act asks when `DND_IMPROVISED_EFFECT_CHOICES=1` (config.py:17; act.py:832-833, 1276;
scenes/world.py:3623-3626). GOALS.md:185 still says they are kept. DOC: doc 71:126 ("takes away") and 184-185; the
owner's ruling of 2026-12-03 that replaces both the pattern-picked effect and the question (doc 72:3749-3754); the
GOALS wording is open as D29 (doc 72:3897).

R9. **A cap that does not survive a load.** Severity low. The count of people made today is on the scene object
(ruling.py:273, 343). DOC: doc 70:346-347.

R10. **Things fade and marks roll off.** By design, with caps: a thing nobody touched goes at 30 days or when the
place holds 12; marks keep 12. A purse "hidden for next week" is inside that, but only if R2 is mended.

R11. **No deed of kind `acted` starts a consequence.** consequences.yaml:17-37. Severity low.

---

## 7. Measured

### 7.1 The verdict (yes, cost, no), live on rented cards

Source: docs/measure/2026-11-12_phase2_pod.md. The corpus is 99 lines: 50 simple, 28 of several steps, 21 on things and
situations (data/replay/ruling_cases*.yaml; COUNTED: expect yes 29, cost 41, no 29).

| Run | First set (50) | Complex (28) | Acts (21) | Valid answers |
|---|---|---|---|---|
| First live (f604), lines 22-41 | 28 of 30 right, 2 false accepts, 0 false refusals, 20 with no ruling | 17 of 18, 1 false accept, 10 with no ruling | 19 of 19 on sense, 5 wrong changes, 2 no ruling | 67 of 179. In play 30 of 75 valid; 11 of 41 turns got no ruling |
| After the per-call grammar (f606), lines 149-171 | first 42 of 50 with 7 false refusals, then 47 of 50 once `requires` took checks: 2 false accepts, 1 false refusal | 26 of 28: 2 false accepts, 0 false refusals | 21 of 21 on sense, 2 wrong changes | 198 of 198, the longest 440 tokens |
| f613, two passes, lines 232-256 | 47 and 47 | 27 and 27 | 21 and 21 on sense; wrong changes 2 and 1 | 198 of 198; median 187 and 182 tokens |
| f619 and f626 (doc 19:448-454), all 99 together | | | | 97 and 97 right of 99; then 96 and 95; none asked again, none lost |

The settled false accepts: declaring oneself king (a cost that makes a crowd, or a plain yes), the jump to the guild
hall's roof (read as a climb), the dragon's hoard (a cost that makes a crowd). The settled false refusal: seeing in a
dark tunnel without darkvision (the owner ruled it a perception check; the engine now forces that, capabilities.yaml:59).

What the first row teaches: the failures were mechanical (loops at a free-text field, invented change words, targets
named in words, a no with no answer), and a grammar built for the scene removed all of them.

### 7.2 What the corpus does not measure

`tools/ruling_eval.py` calls `act.validate` and stops (lines 435, 458). It never rolls, resolves or tells. So:

- it cannot see H1. A corpus line whose ruling changes and makes nothing, and whose words are outside the
  private-action lists, ends "could not be settled" in play. RUN (out5.txt), each given a plain yes: "I sit by the
  fire and mend my boots", "I hold my hand up to feel for a draught along the ceiling", "I chalk an arrow on the wall
  at every turn ...", "I drop a coin near the merchant's stall on purpose and watch who goes for it", "I pay a street
  child to watch the inn door ...", "I knock on the back door of the inn", "I look for a dry place to sit out the
  tide" and "I sing a sea shanty to draw out whatever lives in the pools" all ended unsettled; "I shout for the watch"
  was told ("you speak"). The corpus expects a yes or a cost for every one of them. How many a live ruling would carry
  through the gate by naming a need has not been counted by anyone.
- it scores `works` not at all, and since c201 `works` is unused anyway.
- there is no corpus for REMEMBER. `tools/approaches.py` (f826) is the one tool that plays an approach, saves, loads,
  follows up and asks a witness; its script has one situation and two approaches, and its follow-up lines "wait for
  the owner's reading" (data/replay/approaches.yaml:8-9, 63, 76). I found no report of a live run of it in the
  repository.

### 7.3 Play

- Six blind plays, 2026-11-24, on the line before c201: "the game understands creative lines and describes them, but
  rarely makes them count. Of 18 situation attempts by an assigned way, about four ended with something real changed
  by that way" (docs/design/46_blind_play_faults.md:20-23). The largest class of fault was "the story says it
  happened; the engine says it did not" (15 lines, line 25).
- The same day's engine fault: a refused theft and the act ruling for the same line made the stolen thing
  (doc 46:36-38); mended by f839 (act.py:1098-1116).
- Kind B failures, where the effect had nowhere to land: the fleece, the dagger knocked from a hand, the beam
  (doc 64:336-342).
- The trial's rulings, live on the owner's card: section 5 H8.

### 7.4 Cost

- Calls for one improvised line (RUN, shipped defaults): the reader, the audit's meaning and compare, the act's ruling,
  the passage. Five, and a sixth when the audit rereads (the stand-in's verdict made it reread every time; live counts
  are in docs/measure/62_trial/c1.md:44, "the reader call, the two audit calls ... `act_ruling` and `narrate`"). An
  unsettled act makes all but the passage and shows nothing for them; when a change was dropped it asks for a passage
  too, of what did not happen (RUN, out3.txt and out4.txt).
- The ruling's size: median 187, 182 and 188 answer tokens (pod doc lines 210-212, 245); the budget's estimate is 260
  (budget.yaml:67); prompt about 1,570 tokens for a small inn scene (RUN).
- Seconds: 2.8 at the median and 9.3 at most on a 4090 before the grammar (pod doc line 38); 3.2 to 3.6 on a rented
  PRO 6000 (doc 19:524). By arithmetic on the profile the budget is priced on (data/measured/card_profile.yaml:14-15,
  1,891 prompt and 102.9 answer tokens a second on the owner's 4070 Ti Super): about 0.8 s to read and 1.8 s to write,
  less with the prompt cached. On the older scaled 3060 figures (757 and 31.7, pod doc line 211): about 2 s and 6 s.
  The 3060 has never been measured directly (doc 64:185-186).
- A small separate question is cheap: the feat readings took 0.41 to 0.55 s each (doc 19:474, 604); the relief check
  0.40 s at the median, 26 answer tokens (doc 64:587-589).
- Thinking does nothing for this call as built: the grammar holds from the first token, so the server returns no
  thinking (pod doc lines 197-200).
- Whole turn on the owner's card: median 6.6 s, 95th percentile 14.9 s (card_profile.yaml:17-18).

---

## 8. Prior attempts in this area

| What | Switch and how it ships | What it measured or showed | Why it stands as it does | Lesson |
|---|---|---|---|---|
| The old path (f321, f395): the effect read from the act's words by patterns, rolled, a mark left on the place | Retired at f603; `ruling.ask` survives for road hazards only | A night's runs rolled "I lean against the wall and just watch the shadows" as a block that barred the guild house for twenty turns, and spitting on the floor as a signal the town talked of (improv.yaml:17-21) | Replaced by the one ruling | Words matched to effects misfire both ways. A mark is words that nothing but the narrator reads. |
| One ruling with typed changes (f592 to f603; docs 02 and 14) | Always on; the switch `act.yaml enabled` and `DND_ACT` were retired with the old path (GOALS.md:185) | Section 7.1 | The owner's "Yes, flip the switch" on the pod's numbers | The model judges sense well. A grammar built from what is on offer makes every answer valid. Doc 02's general states (a tag, a tier, a lifetime), creature parts, action tags and fast path were never built (doc 43:228; changes.yaml:5-6). |
| `works`, a success bounded by its ruling (f609), and "beyond" (f613) | `works` is required by the grammar and unused since c201; "beyond" is live and never chosen | 143 `works` written, none empty; it bounds a claim when the sense is right and describes the impossible thing done when it is wrong (pod doc lines 202-208) | c201 stopped sending it | A free-text bound cannot correct a wrong verdict, and unverified text is exactly what later got cut. |
| Feats of the body (f623 to f627; doc 19) | Built, called by nothing (`body.reading` returns none) | With the field inside the ruling: the verdict moved on 16 and 14 of 99 lines, `why` went missing on 31 of 68 rulings, every multi-change ruling numbered all its changes 1 (doc 19:387-399). As two separate calls: 35 of 40 against a gate of 36; 4 and 3 fair acts refused an ordinary body against a gate of 2; the portcullis not refused (doc 19:583-590) | The owner: "We will leave it for now" (GOALS.md:183) | Adding a field to the ruling changes the rest of the ruling. A number from the model is right to a range; a table that turns yes into no at one number turns on a guess. Small separate calls are cheap and steadier. |
| An act that waits (f596), replacing the ask-back (f559) | Always on | 11 of 41 turns waited before the grammar; none after, on the corpus | The owner, 2026-11-11 | Never roll unruled; keep the act and retry. |
| The props an act uses (f706) | Always on | A catalogued good is carried or the act is refused | The owner's Q34 (GOALS.md:178, 270) | Only five goods are guarded; anything else is conjured (H7). |
| The effect offered and confirmed (c181) | `DND_IMPROVISED_EFFECT_CHOICES`, off (config.py:17) | Took away the automatic effects; the preview that was to replace them stayed off | Doc 71:126, 184-185: removed "against a recorded decision" | The owner then ruled against both: "No question is asked for an ordinary act" (doc 72:3749-3754). |
| The change checked against the player's own words; an act on oneself changes nothing; the unsettled line (c201) | No switch: it runs for every player | Stopped prose the state did not back. Cost: H1, H2, H4 | Kept with the other 44 features on 2026-12-09 (D28, doc 72:3896). Doc 71:186-188: "None is recorded as your decision" | A check that judges from words or kinds of action loses honest actions (doc 64:422-425). |
| Possessions grounded before an act stands (c187) | `DND_OWNED_ACT_AUTHORITY`, `DND_OWNED_ACT_SEMANTIC`, both off | Word patterns (owned_act.py:9-13), and in the second form one more model call with a page of patterns (improv_material.py:24-27, 97-98, 101-178) | Never switched on | "Every layer added in front of the engine bought safety by losing fulfillment" (doc 64:425). |
| Typed effects, one family at a time: markers (c151), lodging repairs (c154, c155), registered openings (c183), shared support (c198), deed marks (c204), physical placement (c201) | Each its own switch, all off (config.py:5-26; objects.yaml:21) | Each passed its author's cases | Due to be removed at stage 0 (doc 72:1663) | "Typed effects per family are a treadmill: each new kind of creativity needed new authored types, and players out-invent the list" (doc 64:427-428). |
| The action contract (c208, c209; doc 61) | `DND_ACTION_CONTRACT_PILOT`, off | 0 of 109 declarations gave a playable offer, live (doc 64:332, 453-455) | Dropped as an entry point | A strict front door that binds on copied words fails before any rule is reached. |
| Trial 62: a condition on a holder, freed by a judged attempt (c210; doc 62) | `road.yaml condition_needs: false`; part of it runs for every player (doc 71:148) | The store worked. The ruling did not judge the method (H8). A small dedicated check: 4 wrong of 96 agreed lines, 0 of 8 probes, 8 wrong of 12 on help with no method stated (doc 64:536, 587) | Its gate is not passed (00_start_here.md:64) | "The weak point was never the store. It was who judges that an attempt relieves the need" (doc 64:547-548). |
| The first unfamiliar action: a staff through the handles (doc 72 sections 8 and 9; doc 73) | Not built. 4a (the engine's half, a supplied ruling) waits on B5 and stage 0; 4b (the real player) is "Not ready to build" (doc 72:3446-3448) | Rehearsed in a scratch copy with the stand-in. Adds one field to a change (`held_by`), one target kind (`item`), a `Cause` record on the part, two sides to a door. The intent safeguard (M1 to M4) is "Not designed" and "unmeasured" (doc 72:3589-3601, 3661-3667) | The plan in force (00_start_here.md:64) | It mends R5 for one class (a thing set at a part that keeps a state). It keeps the unsettled line as its refusal (doc 72:3644-3650) and its name checks "can refuse an honest line" (3584-3587). |

---

## 9. Hard constraints that live in this area

1. The engine decides every number and change of state; the model names, describes and speaks (GOALS.md:116-117).
2. "No regex or word list decides meaning" (doc 72:166-168; doc 64:193-194). This area breaks it today (H4).
3. A new model call goes before its transaction (CLAUDE.md; doc 72:231). `act_ruling` is in budget.yaml:38
   `asked_outside`: the operation stands down, the call is made, the operation runs again from its start. Anything the
   act does before the call must be safe to run twice.
4. The longest turn within 60 seconds of model time on the minimum cards; priced for now on the owner's card
   (GOALS.md:160, 229). Thinking is off (GOALS.md:208).
5. Every store capped (GOALS.md:119-120). The caps of this area are in 2.4.
6. Never rolled unruled; an act with no ruling waits (GOALS.md:201, 206; act.yaml:101-110).
7. The reuse rule: "Repeated actions without materially changed circumstances reuse their prior ruling", a no included
   (GOALS.md:213, 233).
8. A strong success matches an ability only when something real enables it (GOALS.md:202). A companion is never moved
   by a ruling (act.py:610-611). New people stay capped (GOALS.md:209).
9. Catalogued goods are carried, trifles the place supplies; a sensible act may yield a real item (GOALS.md:269-270).
10. The owner on 2026-12-03 (doc 72:3749-3769): the ruling names the change and what it is done to; the engine checks
    it, "sets how hard and how long from its own tables, and keeps a lasting fact that records what sustains it and
    how it ends"; no question for an ordinary act; retire the verb-pattern check and keep its requirement (only the
    thing the player acted on, to a place they can reach, and a failed placing leaves nothing barred); intent comes
    later; the new placing stays out of live play until the safeguard of intent is ready.
11. Several players (doc 45 section 2, lines 144-310): take the character's id and hand it on; a saved row says whose
    it is (`act_rulings`, `act_pending` and `fall_warned` are the doc's own examples, line 203); what someone knows is
    kept by character id; no state on a module or the scene; the test's second case is a second character. This area
    is mostly clean: `act.py` takes `actor_id` throughout. Its debts: `_appeared` on the scene (ruling.py:273, 343);
    `features.find` and `features.spot_of` read `ws.player` (features.py:475, 492-495); `ws.add_mark` reads
    `self.player.location` (scenes/world.py:4491); a barred part or a hidden thing is one fact for everyone, with no
    record of who knows it.
12. Recordings: `stub_short` holds act rulings (COUNTED: 3 lines of data/replay/sessions/stub_short/calls.jsonl name
    them); a recording keeps the contract it saw through `act.RULING_PROTOCOL` (act.py:25; engine/recording.py:245-246;
    tools/rerun.py:57-70). Any edit under `data/` moves the key the recordings are stamped with. Four tests
    replay `stub_short` and part at its first act ruling when the request changes, and `road_offer_c210` pins eight
    fingerprints of a request or grammar (doc 72:3562-3567). Never re-record to make a test pass (CLAUDE.md).
13. Two rules about switches pull against each other. CLAUDE.md: "an experiment goes behind a switch on main". Doc 72
    ground rule 1: "No switch. A build replaces what it changes in the same feature" (D30, owner, 2026-12-09,
    doc 72:211-212). A new design has to ask which holds for it.
14. Infrastructure over patches; the corpus records what the owner rules fair and is never changed to make a case pass
    (GOALS.md:111-115, 184).

---

## 10. SEAMS: where a general mechanism would attach with the least rewriting

S1. **The gate in `resolve`** (act.py:1157-1168, 1240-1241) and `act_outcome.private_action`. This is the one place
that decides a changeless act is nothing. A general record of "what the act established" would enter here in place of
`moment`, and the eleven calls of `unsupported` would shrink to the cases where the engine truly has nothing. What
changes: `resolve`; act.yaml `private_actions` goes; the three tests that pin the unsettled line change by name
(improv_outcome_c201, act_done_703, act_bounded_609).

S2. **The target list** (`targets.targets_for`, targets.py:66-123, and the `Target` record, 29-37). It is already the
one list of what an act may name, built per character, with a state signature the reuse rule reads. New target kinds
(a pack item, coin, the character, the place itself, a thing the last passage named) attach here; doc 72:3469-3477
already specifies `i<k>` for gear the line names. What changes: `targets_for`, changes.yaml `kinds`, `act.shape`.

S3. **A change may name what the same ruling makes.** Let `ActChange.target` take a need's place in the list as well as
a code (act.py:191 for the grammar, 583-599 for the chain, 935-936 for the order: make, then apply). This alone mends
H3 and half of H5.

S4. **The registry of entities** (engine/entities.py:178-209; core/models.py:321-340; data/rules/lifecycles.yaml).
A generic record already exists: kind, state checked against a lifecycle in data, place, owner, `data`, a history of
12, `tags` as a condition with its end minute, and every change published on the bus. A new kind of lasting fact is one
lifecycle row and `entities.begin`. Doc 70:185 and 360 recommend exactly this for holds. Doc 72 instead keeps a `Cause`
dict on the part (`data["sustained"]`, doc 72:1848-1863), which is narrower.

S5. **One reader for "what holds here"** (`features.obstruction` and `open_now`, features.py:250-270, and the
`shuts` flag of features.yaml:108-118). It is the only place where a state generically binds an action, and five
callers already ask it. A lasting fact that says what it blocks or enables would be read here and in the routes
doc 72 lists as ignoring a bar today (doc 72:3677-3681: posting a companion, a fight's zones, going deeper, a
quarry's flight, an encounter's walk).

S6. **Who remembers** (data/rules/reactions.yaml:86-88; act.py:1249-1251). `Deed` already carries `witnesses` and
`npc`, and `Reactions.memories` already writes a victim's and a witness's line for any deed with a `memory` row
(reactions.py:157-178). Passing the people present and a line built from the applied changes is a data row, two
fields at the publish, and two short methods on `Acted`. GOALS.md:159 names it as the change not yet taken.

S7. **What the narrator is told** (act.py:1255-1296; act_outcome.py:106-110). The success brief is assembled from
`told`, `made`, `refused`. A typed result row per change (the turn's record already has `changed` and `made` rows with
a `say`, features.py:240, ruling.py:311) is the seam where prose and state are made to agree; the player's own words
and a verified description of the deed would enter here.

S8. **The reuse rule's key** (act.py:325-343, 398-402). Whatever the new mechanism lets a ruling read (parts, items,
lasting facts) must enter `_scene_key` or `read`, or a kept ruling will stand in the way as in H2 and H3. And the
verdict that is reused should be the outcome's kind (refused in the world, done), never the fixed unsettled line.

Smaller ones: `ruling.make_room` (ruling.py:276-313) for a part's kind (a door, a table) and for checking where a thing
comes from; `act.shape` (act.py:205-213) to stop offering what `_chain` drops; `act._person` (1377-1394) for content
on a belief; `engine/data_check.py:1006` and `act.problems` (696-761) for every new data key.

---

## 11. Where a document and the code disagree (the code is right)

| Document | Says | Code |
|---|---|---|
| GOALS.md:185 (f603) | What the old path made true on a success is kept beside the act's changes | Off by default (R8) |
| GOALS.md:186 (f609) | "the narrator is told that success and nothing beyond it" | `works` is never sent (act.py:1289-1296); tools/sim/act_bounded_609_test.py:64-66 asserts it is absent |
| data/rules/improv.yaml:1-5 and engine/world_improv.py:1-2 | The effect an act's words read as leaves the place's mark | `read_effect` has no caller (COUNTED); `land` runs only behind the switch |
| tools/sim/act_done_703_test.py:1 | "An improvised act always ends in an outcome the player can read" | Its first check asserts the unsettled line (49-54) |
| data/rules/changes.yaml:2 and act.py:49 | A road is a target; "a road closed (access)" | No word lands on a road |
| docs:design/70_engine_map/S05, section 4 | 6 unowned things a place | 12 (objects.yaml:18; D4, doc 72:3861) |
| docs:design/02 section 2 | `state` on part, object and road; `access` with hidden; tags, tiers, lifetimes | Built narrower (changes.yaml:41-45) |
| docs:design/14 line 3 | "nothing built" | Built, f589 to f603 (00_start_here.md:131, 212) |

---

## 12. Open questions for the designer

1. Should a sensible act that leaves no lasting state be told as done? c201 says no and nobody has ruled on c201 by
   name (doc 71:186-188); D28 kept it with 44 others.
2. D29 (doc 72:3897): the new wording of the f603 row, and whether anything stands in for the old effects before 4b.
3. D16 (doc 72:3873): does a part shut in itself stop the way to what lies behind it?
4. D45 and D47 (doc 72:3885-3887): who sets how hard an act is. The owner wants the engine's table; it is not
   designed, and the model's difficulty is nearly constant (H9).
5. D27 (doc 72:3883): the safeguard of intent. Not designed, not measured.
6. No live measurement of the act's ruling exists on this tree since c201 and f885, outside trial 62's road stop.
   How the model fills a wider schema must be measured before it is trusted (doc 19's lesson).
7. Which path owns a claim or a promise spoken to a person: the talk path's memory of what was said, or the act.
8. Whether settled places should have parts at all (doors, tables), or whether acts there should land on another
   kind of record.

---

## Not read

- `engine/situations.py` beyond its header and function list (the check of proposed parts at a situation's birth).
- `engine/situation_parts.py` lines 1 to 836 and 1421 to 1872 (register, heart, the end reading, follow, births,
  ways, requests). I read 837 to 1420: `ruled`, `keep_belief`, `keep_changes`, `parts_lines`, `rule`.
- `engine/stakes.py` and `engine/ways.py` I read in full; both are outside the question (1.8).
- `engine/improv_material.py` I read; `engine/owned_act.py`, `engine/markers.py`, `engine/registered_opening.py`,
  `engine/physical_placement.py`, `engine/deed_marks.py`, `engine/shared_support.py`, `scenes/contract_ruling.py`,
  `engine/road_relief.py`, `engine/road_rescue.py`: headers and the lines cited only. All sit behind switches that
  ship off.
- `llm/prompts.py`: it holds class-creation prompts only; the act's and the road ruling's prompts are in
  `engine/act.py:28-59` and `engine/ruling.py:35-57`. The situation ruling's prompt (`engine/pulse_prompts.py`) not read.
- `llm/gbnf.py`: header and feature list only (it is a port of llama.cpp's schema converter; `anyOf`, enum, length
  and item bounds are supported, a string pattern is refused).
- `llm/contracts.py`: `Need`, `Stakes`, `Ruling`, `ActionIntent`, `FeatReading`, `ActChange`, `PlaceEffect`,
  `ActRuling`, `OvercomeRuling`, `RulingChange`, `JudgeVerdict`. Nothing else.
- `llm/gateway.py`: the signature of `generate` only. Retries, the budget and the stand-down were not traced.
- `tools/ruling_eval.py` lines 1 to 180 and the two call sites; `tools/approaches.py` lines 1 to 135;
  `tools/acceptance.py` lines 1 to 60. I ran none of the three (a tool that imports `simlib` writes to `saves/`).
- `data/replay/ruling_cases_complex.yaml` and `ruling_cases_feat.yaml`: counted and listed, not read line by line.
- Docs: 02, 14 and 43 in full; 19 sections 1 to 2 and 14 to 17; 64 lines 287 to 636; 70 sections 0 to 2 and 3.7 to
  3.13; 71 lines 100 to 264; 72 sections 1, 3, 8 (to 8.2), 9 and 11; 45 section 2.1; 46 lines 1 to 75; S05 in full.
  Not read: docs 15, 16, 55 to 63, 65 to 69, 73, the rest of 72, the `62_trial` reports other than `r1d-probe.md`
  lines 1 to 60, `docs/measure/gm_stage1_c153` and `gm_stage2_c154`, `docs/play/`.
- The reader and the audit (how a line becomes `other`), the narrator's checks on a passage, people's memory and
  speech, the turn's record and the operation: other surveys. I read only the lines cited.
- The thought log and the evidence folder are on the owner's machine and not in this checkout.
- Nothing was run against a real model.

**Changes**

2026-12-21 18:22 -0800 | claude fable 5.2 | survey of the act area written for the design session, from HEAD 51223b4
