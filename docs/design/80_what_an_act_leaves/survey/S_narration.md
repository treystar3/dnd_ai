# Survey: narrator briefs and the checks on what the model writes

Area: narration. Checkout: /home/user/dnd_ai at HEAD 51223b4. Read-only: nothing in the repository was edited, created or
deleted (`git status --short` printed nothing after the work). Line numbers are as of this checkout.

How each claim is marked:
- READ: I read the lines cited.
- RAN: I ran it in a scratch copy of the tree (stub model, real engine). Scripts and their output are in
  `session-scratch/survey/work/narration/` (`exp_brief_test.py`, `exp_brief2_test.py`,
  `exp_brief3_test.py`, `exp_brief4_test.py`, each with an `_out.txt`). The stub answers `[scene N]` for prose, so these runs show what the narrator
  is SENT and what the engine keeps, never what a real model writes.
- DOC: taken from a design doc, a play log or a measurement and not re-measured by me.

Working words, as the task defines them: UNINTENDED INPUT, HONOR, REMEMBER.

---

## 0. The answer in ten lines

1. An unintended input reaches my area as an `other` step, ruled by one model call (`engine/act.py`), and its telling is one
   `narrate` call built by `scenes/world_prompts.py narration_request` (:193-237).
2. When the ruling's effect lands on something the engine has a writer for (a part's state, a thing, a person's feeling, a
   need made real), the narrator is told an engine sentence of the change and NOT how the player did it: the player's words are
   withheld and the ruling's own success text (`works`) is discarded (RAN, section 2.2).
3. When the ruling says yes and names no change the engine can write, the page is the fixed line "Your action could not be
   settled. Nothing was spent or moved." and the narrator is not called (RAN, section 2.2 case E).
4. A standing fact reaches a later brief only through the store a handler happened to write: a part's `now` states
   (`features.lines`), the place's free-text marks (cap 12), loose things (cap 12 a place), and the last 3 passages. The
   turn's record itself lives one turn (`engine/ledger.py:14`).
5. "The doors are barred" does reach the brief three turns later and after a reload, when the doors are a part of the place:
   as "Closed now: The way to the double doors is barred." (RAN). "With your staff" does not exist anywhere: the cause is not
   recorded, and the staff is still in the hand in the same request.
6. The one consumer I found that is mechanically bound by that state is a walk to the part
   (`scenes/part_actions.py:765-771`). The ruling's own list of targets does not show a part's state in its line
   (`engine/targets.py:88-93`).
7. No check compares a passage with a part's, a thing's or a person's state. The model-free checks protect: a place's locks,
   refused or failed item transfers, a quarry observation, coin when no coin moved, creatures of the place's roster, and trade
   terms. A passage that opens the barred doors passes them all (RAN, section 4.3).
8. What the narrator invents is kept only as text (6 passages kept, 3 shown), except a named part of a WILD place (adopted,
   at most 2 a passage). People and things it invents are never registered (RAN).
9. Every experiment that tried to fix this by a stricter front door, a second-opinion model or a composer was dropped or sits
   behind a switch that ships off (section 8). What measured well: full scene context plus an exact outcome account, and checks
   that read the committed change.
10. The plan in force for the staff case is doc 72 stage 4a (sections 8.4 and 8.9), designed and run in a scratch copy, not on
    main: none of `told_of`, `effective`, `kept_line`, `shut_here`, `gets_to` exist in `engine/` (search, READ).

---

## 1. The path of an unintended input through this area

| Step | Where | What happens |
|---|---|---|
| 1. The line is read | `scenes/world.py:3659` `understand`; prompt `scenes/world_prompts.py:9-56` | The interpreter returns steps. An unintended input becomes kind `other` with a `summary`, and may carry `mark` ("a short third-person note" of a lasting physical change, `world_prompts.py:53-55`). The interpreter is shown this character's last 3 turns: `data/rules/interpret.yaml:25` (`turns: 3, input_chars: 240, excerpt_chars: 240, excerpts_per_kind: 2, outcomes: 3`), built by `engine/interpreter_context.py:23-60` |
| 2. Dispatch | `scenes/world.py:7339-7356` `on_other` | Camp and rest lines are peeled off; everything else goes to `act.act(self, self.acting, intent.summary or text, text)` |
| 3. The ruling | `engine/act.py:766-804` `act`, `:288-320` `ask`; contract `llm/contracts.py:1988-2066` `ActRuling` | One model call `act_ruling`, asked outside the transaction (`data/rules/budget.yaml:38`). It is shown `THE LAST PASSAGE` (the newest of `recent_narration`, `engine/act.py:85-86`), TARGETS by code, and must answer `sense`, `changes`, `needs`, `works`, `answer` |
| 4. What stands | `engine/act.py:821-936` `decide`, `:1133-1302` `resolve`, `:1331-1374` `apply` | Changes written through the stores' own writers; needs made real (`engine/ruling.py:276-314`); or refused |
| 5. The brief | `engine/act.py:1289-1296`, `engine/act_outcome.py:106-110` `tell` | An event string is bound as a `passage_facts.Passage` with `sight_words = ""` and handed to `ws.narrate` |
| 6. Queued | `scenes/world.py:4771-4806` `narrate`, `:2259-2273` `mark_passage`, `:2274-2299` `run_passages` | Inside a line the passage is an operation of its own, run after the act's operation commits. Its failure shows a stand-in and undoes nothing |
| 7. The request | `scenes/world.py:4895-4984` `_narrate_now`, `:4811-4855` `place_passage_request`, `scenes/world_prompts.py:193-237` | The scene's state is read into one user message |
| 8. The call and its checks | `scenes/voice.py:90-146` `fresh`; `llm/gateway.py:245-483` `_generate` | Up to 3 tries in the gateway (`retries=2`, `gateway.py:190`), then at most one rewrite by `fresh` |
| 9. The page | `scenes/world.py:4978-4984` | `console.narrate`, `told_earlier`, `note_shown`, `remember_narration` (keeps 6), `adopt_from_passage` |

Model calls for one improvised line, as RAN with the stub (`exp_brief2_out.txt`, case C): `ActionPlan`, `AuditMeaning`,
`AuditVerdict`, `ActionPlan`, `ActRuling`, `Narration`. The second `ActionPlan` is the audit's re-read (the stub's verdict is
always "no match"); in play the audit runs only on plans it calls risky (`config.py:78`). So the required path is 3 calls
(read, rule, tell), 5 when the audit fires.

A line of several improvised steps is told once per improvised step, not once per line: `flush` groups a
`passage_facts.Passage` alone (`scenes/world.py:4470-4483`), so two improvised steps cost two `act_ruling` and two `narrate`
calls.

---

## 2. Exactly what the narrator is told

### 2.1 The system prompt

`scenes/world_prompts.py:134-159` `NARRATOR_SYSTEM` = `scenes/voice.py:11-33` `DM_VOICE` + rules. The lines that bear on this
problem:
- "React to what the player actually said and did, including small touches (marking a tree, a joke, a hesitation). Show that it
  registered." (`voice.py:13-14`)
- "Never contradict the facts you are given, and never add facts that change the situation." (`voice.py:30`)
- "You may add small sensory touches ... but never add people, creatures, items of value, exits or events that are not in the
  GAME STATE." (`world_prompts.py:148-149`)
- "Never decide outcomes. Only describe what WHAT THE GAME DID THIS TURN and the GAME EVENT say happened; the PLAYER'S WORDS
  are what they typed, and a part of them the game did not do does not happen." (`world_prompts.py:156-157`)

These are instructions only. Section 4 lists which of them a check holds the passage to.

### 2.2 The GAME EVENT for an improvised act, by outcome (READ `engine/act.py`, RAN)

| Outcome | The event string | PLAYER'S WORDS sent? | Engine line on the page | Evidence |
|---|---|---|---|---|
| A. Worked, a change applied, rolled | `THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The double doors is barred now.` | No | None (only the passage) | `act.py:1289-1296`, `:1256`; RAN `exp_brief_out.txt` case 1 |
| B. Worked, a need made real | `... the attempt was resolved. Show only what is established and nothing beyond it. THE WORLD NOW HOLDS (made for this, and real from now on; show it): the trestle table: a scarred trestle table (by the well).` | No | A note of the same words when not rolled (`act.py:1283-1285`), plus "Remembered here: ..." (`world.py:4495`) | `act.py:1255`; RAN case 4 |
| C. Worked, a "private act" the c201 word lists recognise | `THE GAME HAS DECIDED: the attempt to whistle a tune WORKS. Show only what is established and nothing beyond it. Nothing lasting is different. Nothing is gained that was not there.` | No | "It works: you whistle a tune." (`act.py:1286-1288`) | `act.py:1289-1295`; lists `data/rules/act.yaml:27-34`; RAN `exp_brief2_out.txt` case C |
| D. Partial | same shape with "half works"; dropped changes join `WHAT DID NOT HAPPEN (the game refused it; never show it happening): ...` | No | "Attempt: partial" when rolled with a method | `act.py:1217-1226`, `:1257-1258`, `:1289` |
| E. Yes or cost, nothing the engine can write | No narrator call | n/a | `Your action could not be settled. Nothing was spent or moved.` | `act.py:1167-1168`, `:1240-1241`; `act_outcome.py:113-121`; `act.yaml:24`; RAN case 3 and `exp_brief2` case A |
| F. No | `THE GAME HAS DECIDED: what the player tries (<=80 chars of their words) does not happen. Show it as it would be seen: <the ruling's answer> Nothing is made, nothing breaks, and nobody makes much of it. They could instead: ... Let the way forward be plain without telling them what to do.` | Yes | None | `engine/ruling.py:348-357`; RAN `exp_brief2` case D |
| G. Rolled and failed | `THE GAME HAS DECIDED: what the player attempts (...) FAILS: <act.yaml fails text>. Show the failure as it happens and what it costs them, and stop there; nothing it was meant to change has changed ...` plus `THE WORLD NOW HOLDS` for a need already made | Yes | "Attempt: failure" | `act.py:1298-1301`; RAN `exp_brief2` case E |
| H. No ruling could be made | `THE GAME HAS NOT DECIDED YET: the player begins what they attempt (...). Show only the attempt beginning ...` | Yes | None | `act.py:1000-1001` |

Three facts behind that table, each checkable:

1. **The player's words are withheld on every worked act.** `act_outcome.tell` sets `passage.sight_words = ""`
   (`engine/act_outcome.py:108-110`) and `_narrate_now` then does `player_text = getattr(event, "sight_words", player_text)`
   (`scenes/world.py:4933`), so the request has no `PLAYER'S WORDS` line (`world_prompts.py:210`). RAN: cases 1, 4, 5 and C
   carry none; the no and the failure, which go through `ws.narrate(..., text)` directly, carry it.
2. **The ruling's `works` never reaches the narrator.** The contract requires it for a yes or a cost
   (`engine/act.py:229-230`), the prompt asks for it (`act.py:55-56`), and no line of `resolve` reads it. Its only readers are
   pilot modules that blank or copy it (`engine/improv_material.py:72,87,116,126,143,178`, `engine/owned_act.py:88`,
   `scenes/contract_ruling.py:69`; search for `.works`). The test that once pinned "the narrator is told that success" now pins
   the opposite: `tools/sim/act_bounded_609_test.py:66` asserts `KING["works"] not in said`. This is where the code and
   `GOALS.md:186` (f609, "the narrator is told that success and nothing beyond it") disagree: the code tells the narrator less
   than f609 says. Trust the code.
3. **The method is a word list, not the player's method.** `subject = f"the attempt to {method}"` only when `method` is
   set (`act.py:1157-1166`, `:1239`): a recognised private action (`act_outcome.private_action`,
   `engine/act_outcome.py:7-38`, verbs in `act.yaml:27-34`), an addressed "speak", a body feat's kind, a pilot's projection,
   or a lacked power's stand-in. Otherwise the subject is "the attempt" and the outcome is "was resolved"
   (`act.py:1289-1292`).

So for "I slide my staff through the handles of the double doors", ruled a cost with `state: barred` on the doors and rolled a
success, the whole of what the narrator learns of the act is (RAN, verbatim):

```
THE PLAYER: no armor, only plain clothes; carrying ash quarterstaff
...
THE PARTS OF THIS PLACE (real: the player can go to each; name no other part of it):
  - the double doors: tall doors with iron handles Closed now: The way to the double doors is barred.
...
WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it): The double doors is barred now.
GAME EVENT: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The double doors is barred now.
RECENT NARRATION:
  (none)
```

No staff as the means, no handles, and the staff is still listed as carried. After the turn the door's entity holds
`data.now == {'barred': 0}` (0: until something undoes it) and the character's main hand still holds the quarterstaff (RAN).

### 2.3 The request's blocks, their source, and whether each survives

Order as built by `scenes/world_prompts.py:211-237`; sources from `scenes/world.py:4811-4855`.

| Block | Source | Standing fact or this turn only | Survives save and load | Cap |
|---|---|---|---|---|
| TIME, THE PLAYER (gear, carried things) | `world.py:376-386` `gear_line` | standing | yes (character row) | n/a |
| PLACE, THE TOWN, VISIBLE | `place.visible` (authored data) + truth facet `here` streets (`engine/truth.py:377-409`) | standing, authored; nothing a player does changes `visible` | data | n/a |
| PEOPLE HERE | `world.py:4709-4717` `people_view`; on arrival only the first 2 (`FIRST_SEEN`, `world.py:4719`) | standing | yes | roster |
| ALREADY SHOWN THIS VISIT | `world.py:1081-1092` `shown_lines` from `_shown_here` | this visit | **no**: FORGOTTEN at a close (`engine/actor.py:229-230`), reset on entering (`world.py:945`) | n/a |
| WITH THE PLAYER, habits, who is who, THE FALLEN | `world.py:4744-4748`, truth facet `fallen` | standing | yes | fallen: 4 lines, 60 days (`data/rules/truth.yaml:44`) |
| THE PARTS OF THIS PLACE | `engine/features.py:513-529` `lines`: each known part, its `what`, " Now <shows>." for states that do not shut, " Closed now: <why>" for those that do | **standing, and the one carrier of an improvised change** | yes (entity row) | 9 parts a place (`features.yaml:93`) |
| LASTING MARKS ON THIS PLACE | `PlaceState.marks` (`world.py:4814`) | standing, free text | yes | 12 (`world.py:4493`) |
| LYING ON THE GROUND HERE | pack items on the ground + `objects.lying_unmarked` (`world.py:190-195`, `:4840`) | standing | yes | 12 unowned things a place, fade 30 days (`data/rules/objects.yaml:18-20`) |
| WHAT'S GOING ON HERE LATELY | truth facet `happenings`, told once per sitting (`world.py:4818-4821`) | world's, not the player's | derived | n/a |
| WHAT PEOPLE HERE ARE TALKING ABOUT | truth facet `news`, first 3 (`world.py:4843`) | world's | yes (news table) | 3 shown |
| IN VIEW | wildlife the scene holds (`world.py:4703-4707`) | standing | yes | n/a |
| WHAT THE GAME DID THIS TURN | `ledger.told()` (`engine/ledger.py:132-150`): the `say` of each row not yet told | **this turn only** | no (rows live one turn, `ledger.py:14`, `:49-50`) | n/a |
| EARLIER, ALREADY SETTLED | `world.py:2138-2147`: coin rows and `carry=True` rows no passage told (`data/rules/purse.yaml:63-70`) | carried until told, then dropped | yes (`PlayerState.carried`) | 8, town-scoped |
| GAME EVENT, PLAYER'S WORDS | the handler's brief | this turn | no | n/a |
| RECENT NARRATION | last 3 of `recent_narration` (`world_prompts.py:235`) | text only | 6 kept in kv `story` (`world.py:395-396`, `storage/campaign.py:1171-1172`) | 6 kept, 3 shown |
| exemplars | `data/rules/voice.yaml` pools | style | draws kept in the `telling` row | n/a |

Not in the request though the truth layer holds it for the narrator: the `lately` facet ("WHAT THE STRANGER DID HERE LATELY",
the journal's deeds, `engine/truth.py:551-586`). `data/rules/truth.yaml:41` lists it in the narrator's profile, but
`place_passage_request` reads only `happenings`, `news`, `streets()` and `fallen` (`world.py:4816-4849`) and never calls
`view.text()` or `lines("lately")`. Townsfolk do get it (`world.py:6244` builds the `townsfolk` view and passes `view.text()`).

### 2.4 "The doors are barred with your staff", three turns later

RAN (`exp_brief_out.txt` case 2: three more turns, then a look; and a close and reopen at the end).

- **"The doors are barred" does reach the brief**, every turn, as the PARTS line above, because `features.change` wrote
  `e.data["now"]["barred"] = 0` (`engine/features.py:230-236`) and `features.lines` reads it back (`:520-528`). After the
  reopen the entity still holds `{'barred': 0}` and the marks are intact.
- **Only if the doors are a part of the place.** Parts exist where `features.grows_here` is true: "anything wild, or with its
  own list; never a town or a building in one" (`features.py:68-73`). Exactly one place in `data/world/places.yaml` has a
  `features:` list (search count 1). The part kinds are wilderness nouns: chamber, tunnel, pool, beach, ledge, spring,
  clearing, grove, hollow, overlook, ruin, shrine, camp, marks (`data/rules/features.yaml` kinds, printed in my run). In an
  inn there is no door to bar. A ruling can make a part through `needs` (`engine/ruling.py:287-299`), but a need has no
  TARGETS code, and a change must name a code (`llm/contracts.py:2054-2056`), so one ruling cannot both make the doors and
  bar them.
- **"With your staff" reaches nothing.** No record holds what keeps the doors barred. The only way the narrator can still
  know is the text of an earlier passage, for 3 passages. The staff stays equipped, so the same request says the doors are
  barred and the player is "carrying ash quarterstaff".
- **Who is bound by it.** A walk to the part: `walk_to_part` asks `features.open_now` and refuses with the reason
  (`scenes/part_actions.py:765-771`). Nothing else I traced: the ruling's TARGETS line for a part is
  `f"{e.name}: {e.data.get('what', '')}"` with the state only in the reuse signature (`engine/targets.py:88-93`), so a later
  ruling ("I open the doors") is not told they are barred except through `THE LAST PASSAGE`. RAN (`exp_brief4_out.txt`): the
  doors' TARGETS line after the barring is `the double doors: tall doors with iron handles`, its signature `known|barred`.
- **The plan in force** for this exact case is doc 72 section 8.9: a cause on the part, `" Barred: the ash quarterstaff keeps
  it so."` in both the narrator's parts and the ruling's targets, the staff listed "(at the doors)", per viewer side. It is
  designed and was run in a scratch copy; none of its functions are in `engine/` on this checkout. The doc itself notes
  today's line "The doors is barred now." does not agree in number (`docs/design/72_engine_plan.md:2828-2829`), and that
  whether the real model keeps to the request is "[unmeasured]" (`:2812-2816`).

### 2.5 What a person answering is told

- This turn's rows: `ledger.decided(f"npc:{npc.id}")` as "WHAT THE GAME HAS DECIDED THIS TURN (true; say nothing against
  it)" (`world.py:6236-6238`), filtered by `visible_to`.
- Carried untold facts: `earlier_heard` (`world.py:6239-6242`).
- The truth view for their knowledge groups, including `lately` (journal deeds they witnessed) (`truth.yaml:37`,
  `engine/truth.py:551-586`: 10 days, 150 rows scanned, 8 lines).
- Their own memories: the latest 12 that are not `own_life`, **by recency, not by bearing on the line**
  (`npc/prompts.py:414-428`).
- Nothing of the place's parts or marks: neither `talk_request` (`world.py:6204-6262`) nor `npc_context_parts`
  (`world.py:6714-6772`) adds `features.lines` or `marks`. A person standing by the barred doors is told of the bar only if
  they witnessed the act (the `lately` line) or it is in this turn's rows.
- What the journal keeps of the act (RAN `exp_brief4_out.txt`): one `acted` row, text
  `acted (The double doors is barred now.) - success`, and a deed `{'kind': 'acted', 'what': 'The double doors is barred now.',
  'degree': 'success', 'changes': ['state'], 'by': 'player'}`. So what a witness later reads under "WHAT THE STRANGER DID HERE
  LATELY" is the engine's sentence, again without the method.

RAN (`exp_brief2_out.txt` case F): after "I am the crown's tax collector, and I promise you ten silver by week's end", with
the reply's `remember` and `they_promised` filled, the next reply's request carries
`- earlier today: The stranger promised me: ten silver by week's end` and `- earlier today: Says they are the crown's tax
collector`. Those rows are written at `npc/life.py:703-710` as kinds `promise_heard` and `told`.

---

## 3. State this area writes, who reads it, whether it binds

| Store | Written by | Read by | Survives load | Cap | Binds a later action, or words only |
|---|---|---|---|---|---|
| Turn rows (`engine/ledger.py`) | every handler via `ledger.add` (:87-104); `engine/results.py:6-25` for declared results | narrator (`told`), a person (`decided`), stand-ins, `outcome_prose.read`, the recorder | no: one turn. The operation record keeps the last 200 operations' rows (`budget.yaml:19`), not state (`storage/statehash.py:35-36`) | n/a | Words. `purse.flows` and `outcome_prose` use them to check prose within the turn |
| `recent_narration` | `world.py:388-397` `remember_narration` | narrator (3), the act ruling (1, `act.py:85`), `fresh` (stale phrases over the last 4, `voice.py:49`) | yes, kv `story`, IS state for replay (not in `NOT_STATE_ROWS`); put back by the opening "when a passage was shown" (`world.py:1364-1368`, `actor.py:185`) | 6 | Words only. No place tag (doc 42 5p unbuilt): the 3 shown may be from another place |
| `_shown_here`, `_happenings_seen`, `_news_seen`, `_crowd_told` | `world.py:1057-1079`, `:4818-4832` | narrator ("ALREADY SHOWN"), frames | no (`actor.py:229-230`) | per visit | Words only |
| `telling` row: worn words, town phrases, exemplar draws, partings | `engine/telling.py:60-66` | repetition checks and prompts | yes, not state | each capped where noted | Style only |
| `PlaceState.marks` | `world.py:4490-4495` `add_mark`; callers: interpreter `mark` on a non-improvised step (`world.py:4138-4139`), a ruling's thing need (`ruling.py:303-306`), `world_improv.land` (`:190`), pulse, town memory | narrator only ("LASTING MARKS"); `objects.py:141-160` to unmark | yes | 12 | **Words only. Nothing mechanical reads a mark** (doc 64 section 4.7 says the same) |
| A part's `now` state | `features.change` (`features.py:205-241`) | narrator, `open_now` | yes | 9 parts; `hours` per state (`features.yaml:109-118`) | **Binds a walk to the part** (`part_actions.py:765-771`) |
| A part adopted from prose | `scenes/part_actions.py:1085-1102` | interpreter's PLACES, narrator, moves | yes | 2 a passage, 3 an hour, 9 a place (`features.yaml:91-96`) | Binds: it can be walked to |
| A thing made by a need | `engine/ruling.py:303-311` (`objects.make`) | narrator, TARGETS, pick-up | yes | 12 a place, 4 carried, fades in 30 days | Binds: can be used, carried, broken |
| `PlayerState.carried` untold facts | `world.py:2162-2231` | the next passage, a person | yes | 8 (`purse.yaml:68`) | Words, told once |
| NPC memory `told`, `promise_heard` | `npc/life.py:703-710` | that person's later requests | yes | 16 and 8 per person (`data/rules/memory.yaml:17`) | **Words only by rule**: "no rule reads these" (`engine/memory.py:15`, `memory.yaml:24-25`, fence `tools/sim/claims_482_test.py`) |
| A hire's canon | `engine/canon.py` (extraction call on their own speech) | their later requests; a contradiction check | yes | 60 canon, 30 beliefs (`canon.py:22-23`) | Binds their later speech (sent back once on contradiction) |

---

## 4. Every check that compares what the model wrote with state

### 4.1 In the gateway, on every answer (`llm/gateway.py:348-475`)

| # | Check | Where | Applies to | What it protects | On a mismatch |
|---|---|---|---|---|---|
| 1 | Schema or plain shape | `:350-356`, `llm/plain.py:37-42` | all | the answer's form | sent back with the reason; same complaint twice ends the tries (`:469-470`); after the tries, `LLMError` and the site's fallback |
| 2 | Escapes mended | `:359-360` | prose fields | pillar 5 | mended, never sent back |
| 3 | A paragraph wholly in brackets | `:369-372` | contracts with `spoken()` | a deed read as speech | sent back |
| 4 | Words lifted from the instructions (6-grams) | `:373-377`, `engine/prompt.py:96-111` | speech from a typed `Prompt` | prompt leak | sent back |
| 5 | A name nobody gave them; a building the town lacks | `:378-381`, `engine/truth.py:663-706` | **speech only** (`Narration` has no `spoken()`, `contracts.py:1376-1378`) | invented people and places in speech | sent back; all tries failing, the relaxed pass (`:221-228`) then written lines |
| 6 | Content guard, foreign script | `:383-386`, `:400-406` | guarded tasks | store rules | sent back, logged |
| 7 | Machinery in prose (JSON, ids, "the player", first person in narration) | `:387-391`, `engine/hygiene.py:125-149` | prose fields | pillar 5 | sent back; `hygiene.clean` mends what still reaches the page |
| 8 | A creature of this place's roster the request does not name | `:392-399`, `engine/phantoms.py:95-108` | narrator tasks | invented creatures | **sent back once**, never on the last try; the second answer stands |
| 9 | Coin told coming or going when no coin moved this input | `:407-412`, `engine/purse.py:89-98`, patterns `purse.yaml:18-32` | narrator tasks | invented money | **sent back once**; second stands. Not read at all when any coin moved |
| 10 | Stiff uncontracted speech | `:413-422` | speech | pillar 4 | once, only with room in the budget |
| 11 | A name the engine told them to give | `:423-426` | speech | f850 | once; then stands, logged |
| 12 | Caller's `passage_check` callbacks | `:427-432`, `llm/passage_checks.py:5-29` | whatever the caller binds | per check | one shared retry; outcomes `counted`, `retry`, `second_stands`, `no_retry` |
| 13 | Dashes and near-miss names mended on an accepted answer | `:445-449` | prose | owner's rule | mended |

Check 12 has **no live user**: its three binders all ship off, checked in data: `data/rules/combat.yaml:11`
`position_passage: "off"`, `data/rules/routines.yaml:14` `arrival_visits.enabled: false`, `data/rules/road.yaml:9`
`journey_clock: "off"`. The improvised act binds no check: `passage_facts.bind(event)` with no callbacks
(`act_outcome.py:108`).

### 4.2 After the gateway

| Check | Where | Protects | On a mismatch |
|---|---|---|---|
| `fresh`: reused 5-word runs from the last 4 passages, stock phrases, 2+ worn words, a quoted line that is not the player's (`invented_speech`), and `outcome_feedback` | `scenes/voice.py:105-146` | repetition; invented dialogue; the outcome | one rewrite. If the rewrite still contradicts the outcome, the rewrite is returned when the draft did too, else the draft stands (`:138-140`). A failed rewrite leaves the draft |
| `outcome_prose` conflict: a still-closed lock told opening, contents of a lock that failed told revealed, an item of a refused or failed pick-up, steal, buy, give, drop or sell told changing hands, a quarry observation contradicted | `engine/outcome_prose.py:81-127`, facts read at `:130-198` | **place locks, refused or failed item transfers, encounters. Nothing else** | first as `fresh`'s `outcome_feedback` (one rewrite); if the shown text still conflicts, `show_conflict` (`world.py:4873-4893`) drops the passage and prints the engine's line ("<lock> is locked.", `ATTEMPT_ONLY`, or the untold rows as stand-in lines) |
| `contradicts_nothing` | `engine/voice_rules.py:182-195`; `world.py:4957-4972` | a claimed gain on a "nothing gained" event. The `NOTHING` marker is put in an event by `scenes/law_actions.py:216,224` only | one rewrite at temperature 0.2, then the fixed line `ATTEMPT_ONLY` ("You make the attempt, but nothing comes of it.") |
| Trade passages: every word of the draft must be in the event's vocabulary, every amount exact, payer and custody right; then a second model reading must agree | `scenes/trade_narration.py:319-357` `checkable`, `:360-381` `read_candidates` | trades (the doc 42 protected kind) | the engine's receipt is shown in place of the passage (`world.py:4927-4929`) |
| Round passage position check | `scenes/combat_scene.py:1308-1334` | fight positions | off (`combat.yaml:11`) |
| `hygiene.clean`, `undash`, `unstage`, `unnote` at the console's door | `ui/console.py` (per S06 section 3.1; not re-read) | pillar 5 | mended |
| A hire's own canon | `engine/canon.py:103-176` | what a hire said of themselves | sent back once, then the line stands and the claim is not kept |

### 4.3 What no check covers (RAN `exp_brief3_out.txt`)

With the doors barred in state, this passage was put to each model-free check:
"You lean on the double doors and they swing open onto the street. The staff clatters to the cobbles and a guard hands you
three silver."
- `outcome_prose.read(...)` gave `closed set()`, `failed set()`, `transfers set()` and `feedback(...) == ''`: a part's state is
  not a lock, so nothing is compared.
- `phantoms.found == ''`, `invented_speech == ''`, `stale_phrases == []`.
- `purse.claimed(...) == 'gain'`: the coin would be sent back once inside a typed input in which no coin moved (my probe ran
  outside an input, where `purse.reading()` is `None`). The doors opening and the staff falling would stand.

So for the class of UNINTENDED INPUT the claims that are protected are: coin (only when none moved), creatures of the roster,
locks, refused transfers. Not protected: a part's state, a thing's state or place, a person's presence, feeling or belief, who
did what, the hour, what was refused in `WHAT DID NOT HAPPEN` (that list is an instruction, `act.py:1257`), and anything made
up that is none of the above. Doc 40 planned the missing checks as steps 1 to 6; only step 0 is recorded as built
(`docs/design/00_start_here.md:157`), and `ATTEMPT_ONLY`, which doc 40 and doc 42 4d say to retire, is still at
`engine/voice_rules.py:184` and `world.py:4972`.

---

## 5. What the narrator invents, and what the engine does with it

| What a passage names | Engine today | Evidence |
|---|---|---|
| A part of a WILD place ("the narrow gully") | made a real part at once: `adopt_from_passage` after every ordinary passage (`world.py:4983`), by a noun-phrase pattern over 14 kinds' words (`features.py:446-470`), within 2 a passage and the place's budget | RAN: "the narrow gully" adopted with origin `narrated`; "the fallen cairn" recognised as a shrine and not adopted (a kind this place does not grow is skipped, `part_actions.py:1095-1096`) |
| A part of a town or a building ("the narrow alley", "the old cellar") | nothing | RAN: `grows_here(trading_square) == False`, `narrated_parts == []` |
| A person ("a hooded woman") | nothing: no roster row, cannot be addressed | RAN: present list unchanged. DOC: doc 66 survey row 8, "narrator invented a listener the engine could not address ('no woman there')"; `docs/play/2026-11-22_blind_two_hours.md:116` "phantom diggers, phantom clerk" |
| A thing ("a scrap bin", "a satchel") | nothing, unless the player acts on it and a later ruling lists it in `needs` (then `ruling.make_room` makes it, at most two needs) | DOC: doc 66 survey row 30 (the bin "was only the narrator's"); `docs:design/50...md` "The subsequent page invented a thicket ... The reopened game ... had established no thicket" |
| A worthless bit of scenery the player picks up | **by design told and kept nowhere**: `SCENERY_PICKUP` ("describe them picking it up ... keeping it in hand ... Either way nothing goes into their pack") | `scenes/world_prompts.py:128-131`, `scenes/inventory_actions.py:882-885`. DOC: the fleece tuft, doc 64 section 5.1 kind B |
| An outcome (a kill, loot, a refund) | not kept; caught only if it is coin with none moved, a roster creature, a lock or a refused transfer | DOC: `docs/play/2026-11-22_blind_two_hours.md:32,116,287` |
| Sensory detail | free, and forgotten after 3 passages | owner's decision c163 (`GOALS.md:149`) allows it |

The owner's c163 row ("Inconsequential inventions shouldn't be grounds for the whole thing to be denied") has one tagged code
site, `scenes/physical_request.py:215`, inside a pilot reached only under `DND_INVESTIGATION_EVIDENCE` (`config.py:23`, off).
On the default path nothing denies an inconsequential invention, because nothing looks.

The reverse channels that already exist (model text read back into state) are five, each narrow:
1. `adopt_from_passage` (pattern, wild parts).
2. The ruling's `needs` and `changes` (structured answer, checked).
3. A reply's side fields: `remember`, `they_promised`, `learned_player_name`, `gives`, `offers_work`, `offers_quest`
   (`llm/contracts.py:1246-1260`), committed by `npc/life.py apply_answer`.
4. A hire's canon: an extraction call over their speech (`engine/canon.py:563`, task `canon_extract`).
5. The interpreter's `mark` (free text into `marks`).

---

## 6. Scene continuity between turns

| Carrier | Size | Whose | Reset by | Evidence |
|---|---|---|---|---|
| RECENT NARRATION | 6 kept, 3 shown, whole passages | the character's story row (`storage/campaign.py:1166-1172`) | never; no place tag | `world.py:395`, `world_prompts.py:235` |
| THE LAST PASSAGE (to the ruling) | 1 | same list | n/a | `engine/act.py:85-86` |
| RECENT SUBMISSIONS (to the interpreter) | 3 turns, 240-char excerpts, 2 a kind, 3 outcomes | the character | n/a | `data/rules/interpret.yaml:25` |
| ALREADY SHOWN THIS VISIT | flags: place described, weather, each person, each pause | the scene | entering a place; a close | `world.py:945`, `:1057-1092`, `actor.py:229` |
| Told-once sets (happenings, news, crowd) | sets | the scene | a close | `world.py:4818-4832` |
| Worn words | a watch per kind | the campaign (the `telling` row) | windows | `engine/telling.py:1-14` |
| A talk's window | hire: 8 lines, turned to 4 | per hire | n/a | `data/rules/brief.yaml:61-64`, `engine/brief.py:120-125` |
| A fight's told passages | saved with the fight | the fight | the fight's end | `GOALS.md:221` (Bundle E), not re-read |

There is no scene memory beyond these. Doc 09 B2 ("SceneThread": the open tension, a planted detail, callbacks) was set aside
by doc 40 ("Not built here"). The DM voice asks the narrator to "Narrate what changes, not what stands"
(`scenes/voice.py:24-25`), which leans against restating a standing fact such as a barred door.

---

## 7. Gaps, with evidence

### 7.1 HONOR gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | A sensible act the model rules yes, whose effect has no engine writer, is answered "Your action could not be settled. Nothing was spent or moved." No narrator call, no world's voice | `engine/act.py:1167-1168`, `:1240-1241`; `engine/act_outcome.py:113-121`; `data/rules/act.yaml:24`. RAN: "I snuff every candle in the square" and "I carve my initials into the table" both ended there, the second after 5 stub calls (read, the audit's two, a re-read, the ruling; 2 in play when the audit does not fire). Test: `tools/sim/act_bounded_609_test.py:84` ("a mixed action with no writer ... `not said`") | high |
| H2 | On a worked act the narrator is shown neither the player's words nor the ruling's `works`; it is told "the attempt was resolved" and an engine sentence. It cannot show how the player did it, and what it adds is unchecked | section 2.2 facts 1 to 3; RAN case 1 and 4 (the carving request never mentions carving or initials) | high |
| H3 | State and brief disagree by omission: the doors are barred and the staff is still in hand; no cause is recorded | RAN case 1 (`door now {'barred': 0}`, "carrying ash quarterstaff" in the same request) | high |
| H4 | No check holds a passage to a part's, a thing's or a person's state | section 4.3, RAN | high |
| H5 | A rolled, worked change prints no engine line; the passage is its only telling. If the passage is lost the stand-in is "You manage it.": the `changed` row carries no `facts` (`engine/features.py:240`), and `stood_standin` reads only rows with facts (`world.py:2312-2320`, lines `data/rules/failures.yaml:29-35`) | READ; RAN case 1 page is `[narrate]` alone | medium |
| H6 | `SCENERY_PICKUP` grants in prose and keeps nothing, on purpose | `inventory_actions.py:882-885`, `world_prompts.py:128-131` | medium |
| H7 | The narrator can present a person or a thing to act on with no engine path; narration is not held to "add no people" | `contracts.py:1376-1378` (no `spoken()`), section 5 | medium |
| H8 | The engine's own sentences are the weak link in the brief: "The double doors is barred now." (`features.py:200-202`), and the note shown to the player is the ruling's raw words ("the trestle table: a scarred trestle table (by the well)", RAN case 4) | READ, RAN | low |
| H9 | A fixed line still replaces prose on one path, against doc 37's ruling "never a fixed line in its place" | `world.py:4972`, `voice_rules.py:184` | low |

DOC evidence that both sides of this gap have been met in play. Before c201: "Half my clever ideas were narrated as if they
happened and then silently dropped" (`docs/play/2026-11-22_blind_two_hours.md:287`). After c201 the same class ends in H1's
line. The two are one gap seen from each side: the effect has nowhere to land, so it is either told and absent, or refused.

### 7.2 REMEMBER gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | No general record of a standing fact. The turn's rows live one turn; a later brief sees an earlier outcome only if some handler wrote a part state, a mark, a thing or a memory | `engine/ledger.py:14,49-50`; section 2.3 | high |
| R2 | On the default path an improvised act leaves a place mark only through a thing need. The interpreter's `mark` is skipped for improvised steps (`world.py:4138` tests `_improv_outcome_checked`, set at `act.py:774`), and improv.yaml's effect marks ("hidden here: {what}", `data/rules/improv.yaml:51`) are reachable only behind `IMPROVISED_EFFECT_CHOICES` (`act.py:832-833`, `config.py:17`, off) | RAN: `exp_brief2` case A leaves `marks: []`; case B, the same deed read as a `look` with a mark, writes "initials scratched into the corner table". The less the engine understands a line, the less it keeps | high |
| R3 | A mark binds nothing: its one reader is the narrator's "LASTING MARKS" line | `world_prompts.py:224`; search for `.marks` readers | high |
| R4 | The one binding carrier (a part's state) has almost nothing to attach to in towns and buildings | `features.py:68-73`; one `features:` list in the data; `contracts.py:2054-2056` | high |
| R5 | A state on a part is told to the narrator and binds a walk, but is not in the ruling's TARGETS line | `engine/targets.py:88-93` | medium |
| R6 | Continuity is per sitting: `_shown_here` and the told-once sets are forgotten at a close; recent passages carry no place | `actor.py:229-230`; doc 42 5p (`42_the_playable_hour.md`, "A kept passage carries the place it was told at") unbuilt | medium |
| R7 | The narrator is never given the journal's deeds here ("lately"), though its profile lists them | `truth.yaml:41` against `world.py:4816-4849` | medium |
| R8 | A spoken claim or promise is remembered as that person's words and bound to nothing: no rule may read a claim; a person is shown only their 12 newest memories, so a promise kept in the store can fall out of the brief | `engine/memory.py:15`; `memory.yaml:17,24-25`; `npc/prompts.py:414-428`; owner's decision 2026-11-03 (`GOALS.md:225`: "the engine judges only the obligations it makes") | medium |
| R9 | What the narrator invents outside a wild part is text for 3 passages, then gone | section 5 | medium |

---

## 8. Prior attempts in this area

Switch states were read from the data files and `config.py`, not from the docs.

| What | Switch and how it ships | What it measured | Outcome and lesson | Where |
|---|---|---|---|---|
| f394 adoption of narrated parts | none; on, wild places only | not measured as a rate | Kept. c109 narrowed it: a listed word makes a place only where it is a noun there (doc 71 section 2.4). Doc 42 section 5 calls it "the other policy" against "made real when the player acts on it"; the two were to be one key and a paired run, never built | `part_actions.py:1085`, `features.py:446`; `docs/design/42_the_playable_hour.md:523-570` |
| f609 `works` handed to the narrator | none | pod rerun 2026-11-12: a proclamation shown as a crown | Superseded in code by c201: `works` is still asked for and never told. Lesson (doc 37 row 1, doc 40): the ruling's free text is "stage, never a fact"; it told coins the purse never got | `act.py:55-56,1289-1296`; `tools/sim/act_bounded_609_test.py:66` |
| f603 effect read from the act's words (a way barred, a snare, a signal, the place's mark) | removed by c181 | n/a | Taken away on the trial line; its preview (a y/n question) ships off: `config.py:17` `IMPROVISED_EFFECT_CHOICES`. The owner ruled on 2026-12-03 that neither stands: the ruling names the change, the engine checks it and "keeps a lasting fact that records what sustains it and how it ends. No question is asked for an ordinary act" | `docs/design/72_engine_plan.md:3749-3754`; `docs/design/71_two_trees.md:126` |
| c201 private-act word lists | part on (the lists judge `method`); placement part off (`config.py:5`) | for the placement pilot: developer cases 2 of 2, independent cases 0 of 2 (doc 64 appendix D, quoted there); none found for the word lists | Owner 2026-12-03: "I'd retire the verb-pattern check as the judge of what the player meant" (`72_engine_plan.md:3757`). Still in code | `act_outcome.py:7-76`, `act.yaml:27-41` |
| f797 coin check | on | doc 40: 238 passages of two blind plays held no case of wrong direction; direction patterns "sent ordinary trade back" | Kept as "no coin moved" only (f806). Lesson: a prose check by word pattern is wrong both ways; count before it cuts | `engine/purse.py:89-98`; `docs/design/40_what_the_turn_did.md` part 5 |
| f701 phantom creatures | on | not found | Kept: sent back once, second stands | `engine/phantoms.py` |
| c102 outcome_prose (locks, refused transfers) | on | not found | Kept. It is the one place a passage is dropped for a contradiction of a committed result | `engine/outcome_prose.py` |
| c128/c132 trade passage: closed vocabulary plus a second reading | on for purchases (`shop_actions.py:397,500`); `bind_typed_trades: false` (`data/rules/inventory.yaml:13`) | "The trade pilot replaced 10 of 10 free drafts" | Review verdict: drop narrator composers and closed vocabularies. It still runs: a purchase's page is nearly always the engine's receipt | `docs/design/64_rebuild_handoff.md:416` |
| c125 the narrator answers the player's question (engine answers, checked composition) | `data/rules/voice.yaml:8` `observation_answers.mode: "off"` | 12 situations, 36 live pages: truthful pages stock 4/12, engine answers 11/12, composition 11/12; complete turns 1/12, 4/12, 4/12. Composition tied engine answers 11 times | "Keep the stock narrator as the default." Truth rose, usefulness did not: answerable questions were left open | `docs/design/50_the_narrator_answers_the_player.md` "First playable decision" |
| c149 passage_check plumbing (position), c150 (arrival), c152 (journey clock) | all off: `combat.yaml:11`, `routines.yaml:14`, `road.yaml:9` | not found | The shared one-retry frame exists (`llm/passage_checks.py`) with no live caller | `gateway.py:427-432` |
| c162 to c164 physical request: a thing's `what` edited by quoted spans, 3 classifier calls, a page review, an impact call for c163 | off (`config.py:23`) | not found for this slice | Heavy: up to 6 extra model calls for one conditional adjustment. The c163 decision lives only here | `scenes/physical_request.py:105-262` |
| c151 placed marker (an object bound to an anchor by a relation, read by word patterns) | `data/rules/objects.yaml:21` `marker_relations: false` | not found | Off | `engine/markers.py` |
| Doc 40 steps 1 to 6 (one fact pass, events to rows, checks for items, foes, hour, a narrated person made real) | n/a | n/a | Approved 2026-11-22; only step 0 built | `docs/design/00_start_here.md:157` |
| Doc 42 4d protected outcomes (`result_stands`), section 5 "the scene's things" | n/a | n/a | Planned; `engine/results.py` (c268) is the built piece: a row with its shown line, used only by the mover (`engine/holding.py:442-521`) | `docs/design/72_engine_plan.md:593-732` |
| B3 plain-text prose | `data/rules/prose.yaml:17` `plain_text: []` (off) | never measured (waits on the owner's card) | Built, off | `llm/plain.py` |
| Decide then speak | `data/rules/reply.yaml:8` false | owner's blind read: 6 of 18 preferred (33%, bar 60%) | Closed as failed (`GOALS.md:164`); the code path remains behind the switch | `engine/reply.py:19-21` |
| R6 recall attribution | `data/rules/memory.yaml:47` `attributed: false` | not measured | Off | `engine/memory.py:140` |
| Sixteen Codex approaches, reviewed 2026-12-01 | various | "Rich narrator context plus an exact outcome account": 21 of 30 good pages against 18. "A page checker inline": 4 of 8 verdicts right. "Second opinions and vetoes": objected to 4 of 4 correct payouts | Lessons (doc 62 via doc 64 section 6.2): checks that read the committed change kept fulfilment, checks that judge from words lost it; every layer in front of the engine bought safety by losing fulfilment; typed effects per family are a treadmill; "the narrator does best with the full scene context plus an exact outcome, and must never inherit last turn's input" | `docs/design/64_rebuild_handoff.md:393-432` |

---

## 9. Hard constraints a design must respect, from this area

1. **Budget.** 60 s of model time for the longest turn on the minimum cards; `narrate` is required at 260 answer tokens;
   20 s is reserved for the passage; a required call below 8 s left is replaced by a stand-in
   (`data/rules/budget.yaml:11-14`, `narrate` at `:76`). Every added model call or retry is paid from that. A send-back is allowed
   only when `budget.room_for_passage()` (`engine/budget.py:271-277`).
2. **A new model call goes before its transaction** (f470, `CLAUDE.md`); `act_ruling` and the fight's tellings are already in
   `asked_outside` (`budget.yaml:31-41`). `narrate` is not, and runs as a passage operation after the commit.
3. **A committed action is never undone because its narration failed** (owner, Bundle C, `GOALS.md:230`). The passage is its
   own operation; its failure shows a stand-in.
4. **Replay.** A replay compares the state digest, the turn's rows by whole-row equality, the operations, how each reached the
   page, and the hash of the shown words; each model call is matched by kind, title and request hash unless `--loose`
   (`tools/rerun.py:317,447-465`). So a changed request string, a new row field, a new `say`, or one more or one fewer model
   call parts the three goldens (`data/replay/sessions/stub_short`, `stub_party`, `stub_fight`). The `story` row is state;
   `operations`, `presentation` and `telling` are not (`storage/statehash.py:35-36`). Doc 72's stage 4a keeps every request
   "byte for byte" when nothing is kept shut by adding its words only then (`72_engine_plan.md:2772-2776`): the pattern to copy.
5. **Wording is data with a hash of its own** (`data/rules/wording.yaml`): a reworded listed line moves "words", a new line
   moves "data". New lines the player reads are the owner's to read first (doc 24, f712).
6. **The owner's rules for prose checks.** "A check that reads prose sends it back once, then lets the second answer stand,
   logged, never a fixed line in its place" (`GOALS.md:166`), except the protected kinds (trades, items, kills, refusals) where
   "the engine states the result before the prose, and the prose may not contradict it" and on a second failure "the engine's
   lines stand alone" (`GOALS.md:161`). A measured change ships behind a key in data with a control (same row).
7. **c163:** compatible invented detail is allowed; judge significance against the player's method, the committed outcome and
   what a player could infer or act on (`GOALS.md:149`).
8. **No length limits** on narrator or speakers; **no dash** in story text or in what the narrator is handed
   (`GOALS.md:78-80,275`; `hygiene.undash` on events at `world.py:4934`).
9. **Infrastructure over prompt rules** (`GOALS.md:111-115`): a new "never" line in `NARRATOR_SYSTEM` is the thing the owner
   has ruled against. A2 measured that removing the existing lists nearly tripled send-backs (`GOALS.md:203`), so prompt cuts
   are measured, never assumed.
10. **Multiplayer rules** (doc 45 section 2.1): the brief says whose each thing is; a view is built for a viewer's id; what is
    saved says whose it is; no state on a module. Debts already in this area: `place_passage_request` reads `self.player`
    for marks and location (`world.py:4814-4842`) while lists read `self.acting`; `phantoms._source` and `purse._moved` are
    module-level (`engine/phantoms.py:22`, `engine/purse.py:24`); the truth viewer `NARRATOR` is one viewer with no character
    (`engine/truth.py:292`). Group narration is to be shared third person (`GOALS.md:228`), while every `say` today is written
    about "the player".
11. **Caps.** marks 12, things 12 a place, parts 9, carried facts 8, passages 6, memory `told` 16 and `promise_heard` 8 a
    person. "Every store has a cap or a window" (`GOALS.md:119-120`).
12. **A spoken claim never becomes fact** (owner 2026-11-03, 2026-11-08; fence `claims_482_test`). A design that binds a
    promise mechanically is a change to that ruling and needs the owner's yes.

---

## 10. Seams: where a general mechanism attaches with the least rewriting

| # | Where | Why here | What would change |
|---|---|---|---|
| S1 | `scenes/world.py:4811-4855` `place_passage_request` and `scenes/world_prompts.py:193-237` `narration_request` | The one builder of the ordinary narrator's request. Every standing-fact block already enters here as a parameter (`marks`, `parts`, `ground`, `told`, `earlier`) | One more block (or the `parts` block generalised) fed from a store of standing facts for this place and this viewer. Add its words only when a fact exists, as stage 4a does, so the goldens' requests do not move |
| S2 | `engine/truth.py:86-93` `FACETS` and `@facet` and `data/rules/truth.yaml:36-41` profiles | "Adding a system to the world means adding a facet ... and naming it in a profile; nothing else changes" (`truth.py:15`). Facts carry who may know them (`Fact.known`), so one facet serves narrator, people, interpreter and audit, per viewer | A `standing` facet reading the same store; it would also close R7 if the narrator's request read `lately`. This is the route that satisfies doc 45 rule 6 without a second filter |
| S3 | `engine/features.py:513-529` `lines`, `:195-241` `now_of` and `change`, `engine/targets.py:88-93` | Today's only state that is both told and binding. Doc 72 sections 8.4 and 8.9 already specify the extension: a cause on a state (what keeps it so, which side), told by `told_of`, in the narrator's parts and the ruling's targets alike | Build 4a's `causes`, `effective`, `kept_line`; put the state words in the TARGETS line (closes R5); give towns and buildings parts or let a need be changed in the same ruling (R4) |
| S4 | `engine/results.py:6-25` `result()` and `engine/ledger.py:87-104` `add` | The declared result: a typed row, its engine line shown ahead of the passage, `shown` so no reader tells it twice, carried across an interruption. Approved as B2 (2026-12-08) and used only by the mover | Route the improvised act's changes through `result()` so each has a line of its own (closes H5), and give `changed` and `made` rows `facts` so a lost passage is told by its row, not by "You manage it." |
| S5 | `engine/act.py:1289-1296` and `engine/act_outcome.py:106-110` | The one place the improvised act's brief is composed. It already separates what stood (`told`, `made`) from what was refused (`nots`) | Hand the narrator the player's own clause and the method as stage, beside the facts (the review's "rich context plus an exact outcome"), and stop discarding or stop asking for `works`. Replace the `unsupported` exit (`act_outcome.py:113-121`) with a telling in the world's voice |
| S6 | `llm/passage_checks.py:5-29` and `passage_facts.bind` (`engine/passage_facts.py:51-56`) | The shared one-retry frame for caller-supplied checks, with `count` and `retry` modes and logged outcomes, already wired through the gateway (`gateway.py:427-432`) and `fresh`. No live caller | Bind a check built from the turn's committed rows (and the standing facts it touches) to each passage. Ship it at `count` first (owner's rule). `outcome_prose.Facts` (`engine/outcome_prose.py:36-127`) is the existing shape for "facts of this turn against a sentence" |
| S7 | `scenes/world.py:4983` `adopt_from_passage`, `scenes/part_actions.py:1085-1102`, `engine/ruling.py:276-314` `make_room` | The two existing "made real" paths: at once from prose (wild parts), and on a ruling's need (anything, 2 a ruling). Doc 42 section 5 proposes the third: made real when the player acts on what a passage mentioned | Decide one policy. For "mentioned" to be testable, passages need the place they were told at (doc 42 5p; `markers.observed`, `engine/markers.py:63-67`, already keeps (actor, place, text) for 6 passages behind its switch) |
| S8 | `scenes/world.py:2162-2254` `carry_plan` and `carry_out`, `PlayerState.carried` | The one cross-turn carrier of facts for the narrator and for people: per character, town-scoped, capped at 8, saved, with `visible_to`. Today it drops a fact once told | A second list of the same shape whose entries stand until their cause ends would carry standing facts with the save, audience and cap rules already approved |

---

## 11. Where a doc and the code disagree (code wins)

| Doc says | Code does | Evidence |
|---|---|---|
| `GOALS.md:186` (f609): the narrator is told the ruling's success "and nothing beyond it" | The narrator is told the method word list's verb or "the attempt was resolved"; `works` is never told | `act.py:1289-1296`; `act_bounded_609_test.py:66` |
| `GOALS.md:185` (f603): on a success "the effect an act's words read as ... and the place's mark" is kept | Stripped unless `IMPROVISED_EFFECT_CHOICES` (off) | `act.py:832-833`; `world_improv.py:264-335` |
| `data/rules/purse.yaml:5-6`: "A ruling's own words (`works`) lose the clause that claims coin" | `purse.without` has no caller | search for `purse.without` |
| `docs:design/40`: `contradicts_nothing` and its fixed line retired | still there | `world.py:4957-4972` |
| `data/rules/truth.yaml:41`: the narrator's profile includes `lately` | the narrator's request never reads it | `world.py:4816-4849` |
| S06 section 4.1: "road_event has no generate call" | it has one | `scenes/road_actions.py:453-454` |
| `engine/hygiene.py` docstring and `hygiene.yaml:10` name `text` as prose; doc 36 says narration may be plain text | plain text is off | `prose.yaml:17` |

---

## 12. Things worth saving that I learned (for the main session to decide)

- The three experiment scripts above reproduce every RAN claim in under a minute each with
  `PYTHONDONTWRITEBYTECODE=1 MERAVIA_SAVES=... MERAVIA_LOGS=... python3 ../exp_brief_test.py` from a scratch copy of the tree.
  Learned by running them.
- `simlib.install` captures `stub.chat` when called, so a spy must subclass `Stub` before `install`. Learned from
  `simlib.py:664-668`.
- `WorldScene.handle()` does not open or close the turn's record (`ledger.begin`/`end` are in `turn()`, `world.py:2914`,
  `:3067`), so rows leak between lines in a `handle()`-driven probe. Learned from my second run.

---

## Not read

In scope and not opened, or opened only in part:
- `llm/contracts.py`: read lines 1-330, 365-784, 1141-1450, 1900-2129, 2290-2604. Not read: 784-1140 (moments, residents,
  mentor and companion replies, `misaddressed`, `answers_first`, `retells`), 1450-1900 (loot names, `DialogueFrame`,
  mechanics, situation parts, threads, cataclysm).
- `engine/reply.py`: read 1-140 of 413 (the decision's dataclasses and weights). Not read: `secret`, `take`, the rest.
  Decide-then-speak ships off, so I did not trace it.
- `engine/brief.py`: read in full. `engine/convo.py`: read in full. `engine/telling.py`, `engine/passage_facts.py`,
  `engine/prompt.py`, `engine/facts.py`, `engine/hygiene.py`, `engine/phantoms.py`, `engine/outcome_prose.py`,
  `llm/gateway.py`, `llm/passage_checks.py`, `llm/plain.py`, `scenes/world_prompts.py`, `scenes/trade_narration.py`,
  `scenes/voice.py`: read in full.
- `llm/prompts.py`: read the outline and lines 1-40. It holds no narrator or speech prompt (class-creation prompts and
  `WORLD_RULES` only); the narrator's prompts are in `scenes/voice.py` and `scenes/world_prompts.py`, the speakers' in
  `npc/prompts.py`, of which I read only lines 414-452 and a search for "THE GAME HAS DECIDED".
- `data/rules/speech.yaml`: read lines 1-80 of 260 (peoples, fluency, the culture budget). `data/rules/brief.yaml`,
  `prose.yaml`, `hygiene.yaml`, `wording.yaml`: read in full.
- `scenes/world.py` (7,371 lines): read the narration functions and their callers listed in section 1, `talk_request` and
  `npc_context_parts`; not the file.
- `engine/act.py` (another reader's area, cited here for the brief it composes): read 1-130, 255-345 and 760-1429. Not read:
  130-255 and 345-760 (the grammar, `validate`, the kept rulings). `engine/world_improv.py`, `engine/act_outcome.py`,
  `engine/ruling.py` 255-387, `engine/targets.py` 20-150, `engine/features.py` 1-120 and 195-549: read.
- `scenes/combat_scene.py`: read 1300-1345 only. The fight's opening, aftermath and their requests (`llm/combat_prompts.py`)
  were not read; `engine/combat_improv.py` only by outline.
- `engine/encounter_prose.py`, `engine/observation_answers.py` (beyond `mode` and `for_step`), `scenes/witness_publication.py`,
  `scenes/object_inspection.py`, `engine/arrival_people.py`, `engine/journey_clock.py`: not read. Checked off in data or
  `config.py`: observation answers (`voice.yaml:8`), arrival visits (`routines.yaml:14`), the journey clock (`road.yaml:9`),
  the witness page (`world.py:4897-4899` under `config.py:23-24`). Not checked: what gates `encounter_prose` and
  `object_inspection`.
- `engine/guard.py`, `engine/names.py`: head and outline only. `ui/console.py` (the page's gate): not read; taken from S06.
- `engine/failures.py`: read 60-110. `engine/told.py`: not read.
- Docs: 37 and 40 read in full; 50 in full; 42 sections 4 and 5 and its phase table; 72 sections 4.3, 8.9 to 8.11 and 11.1;
  64 sections 4.5 to 6.4; 70_engine_map/S06 in full; 45 section 2 to 2.1. Docs 52 and 53 skimmed (proposals, their feature
  c127 not found). Doc 09: its findings table and B1 to B3. Doc 36: searched only. Docs 55, 56, 57 not read.
- Measurements under `docs/measure/` were not opened; every count in section 8 is quoted from a design doc.
- No live model ran. Whether Gemma, given today's request for a barred door, writes the bar at all is not measured here.

Changes
2026-12-22 02:15 +0000 | claude fable 5.2 | survey written for the unintended-input design session
