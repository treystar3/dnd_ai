# plan72: the engine plan in force (docs 67, 70, 71, 72, 73) and what is built of it

Survey reader 'plan72'. Checkout `/home/user/dnd_ai`, HEAD `51223b4` (2026-12-21), which is also `main` and `origin/main`.
Read-only. Nothing in the repository was edited; `git status --short` was empty before and after every command.

Marks used here: `[code]` read in the file and line named, on this checkout. `[probe]` run by me on this checkout with the
stand-in model, scripts and output in `session-scratch/survey/plan72_work/` (`probe_head.py`,
`probe_mark.py`, `probe_output.txt`; saves and logs redirected there with `MERAVIA_SAVES` and `MERAVIA_LOGS`, bytecode off).
The stand-in supplies each ruling or reading, so a probe shows what the engine does with that answer, never what the real
model would answer. `[doc]` stated by a document, with
its line. `[measured]` a count or live run recorded in a document, not repeated by me. `[mine]` my judgment.

Working words, used as defined by the task: UNINTENDED INPUT, HONOR, REMEMBER.

---

## 0. The answer in short

1. The plan in force is doc 72 (`docs/design/72_engine_plan.md`). It does not design a mechanism for UNINTENDED INPUTS. It is a
   plan to move the 41 existing handlers onto seven shared pieces ("commitments"), and it takes exactly one unfamiliar action
   end to end as a test of those pieces: a thing put at a part of a place, which may keep that part `barred` or `lit`
   `[doc: 72:92-108, 1753-1758, 1874-1877]`.
2. Of that plan, four library builds are on `main`: B1 `reach`/`resolve` (c267), B2 `result` (c268), B3 `move` with exact lots
   (c269, c270, c273), B4 `bind` (c307). None of `holding.bind`, `holding.move` or `results.result` has a caller in play: the
   only callers are tests and the mover itself `[code: grep over engine, scenes, services, npc, ui, llm, storage, core;
   engine/holding.py:442-519; tools/sim/by_name_c307_test.py:54; tools/sim/holding_move_c269_test.py:37]`.
3. Unbuilt on `main`: B5 (the first handler moved, `drop`), the tool B6, stage 0 (removal of 50 switched-off features), the
   c272 receipt repair that B5 waits on, stage 4a, stage 4b, and stages 1 and 5 to 8. `engine/placing.py` does not exist; no
   file holds `sustain`, a part's `causes` or `data["sustained"]`, and `held_by` exists only as a word of fight movement
   (`engine/ways.py:25`, `engine/ground.py:56`) `[code: grep]`. Zero of 41 handlers are moved.
4. Stage 4a, the engine's half of the one unfamiliar action, was typed into scratch copies and played with a supplied ruling.
   It was never built on a tree. Stage 4b, the half that would let a typed line reach it, is "Not ready to build": "The
   safeguard of intent is **not designed** beyond what the engine can check by names. Nothing here was measured with a model."
   `[doc: 72:3446-3448]`. The owner holds the new placing back from live play until 4b `[doc: 72:1760-1761]`.
5. So today, on HEAD, the owner's own stage 4 line is not HONORED. "I slide my quarterstaff through the two handles to keep
   the doors shut." ends either as "Your action could not be settled. Nothing was spent or moved." (when the ruling truthfully
   says where the staff goes) or as doors barred for good with the staff still in the hand (when it does not) `[probe: cases
   a, b]`. Doc 72 says so itself: "That is today's fault, left standing until 4b replaces it." `[doc: 72:1773-1775]`.
6. What an improvised act can commit is a closed list: 10 states of a part, six changes to a loose thing, seven changes of
   belief or feeling in a person, and a situation's own words `[code: data/rules/changes.yaml:8-46; data/rules/features.yaml:108-118;
   data/rules/act.yaml:113]`. Whatever fits none of them is refused with one fixed line, or is told with nothing kept.
7. Two word-pattern layers decide meaning in the live path, against the owner's stated limit: c201's verb grammar for any
   change to a loose thing (`engine/act_object_scope.py`, `data/rules/act.yaml:26-62`, called at `engine/act.py:602`), and
   B4/c273's clause regexes for which words belong to a step (`scenes/inventory_actions.py:22-34, 101-301`;
   `engine/holding.py:16-23, 224-381`). The owner ruled on 2026-12-03 that c201's verb list is retired as the judge of what
   the player meant `[doc: 72:3757-3763]`; the plan takes it out "in stage 4b, in the build that puts something in its place,
   and not before" `[doc: 72:1637-1640]`.
8. REMEMBER today, for what an act changes: a part's state persists across a save and binds one native rule (a walk to that
   very part); a loose thing persists with a cap of 12 a place and 30 days; everything else is a line of words in a list of 12
   a place that the narrator is handed and no rule reads `[code: engine/features.py:205-262; engine/objects.py:306-318;
   data/rules/objects.yaml:18-20; scenes/world.py:4490-4495; scenes/world_prompts.py:224]`.
9. Pace: 4 plan builds merged in the 12 days after the plan was frozen (2026-12-03 to 12-15), none in the 7 days since. The
   merges of 12-17 and 12-18 and the commit of 12-21 carry the turn-state checker (c306) and thirty fixture, guest-row and
   save-row repairs. What remains before a player could bar a door with a staff:
   stage 0, c272, B5, stage 4a (eleven steps), three undesigned pieces (the safeguard of intent, the far-side attempt D41, the
   engine's difficulty table D45), a model bench on the owner's card, and about fifteen existing code paths that would ignore
   the bar (section 13).
10. The single most reusable idea in the plan `[mine]`: a lasting fact is not written as true, it is **worked out each time
    from where its support really is** ("Whether a cause stands is worked out, not written." `[doc: 72:2176-2180]`). The
    single most important warning: every earlier attempt that put a word-level check between the reading and the rule lost
    honest actions (0 of 24, 0 of 109, 5 of 8), and the plan's own 4b interface adds two more such checks, C1 and C2
    `[measured: doc 64:413-414, 529; doc 72:3571-3587]`.

---

## 1. The plan, in plain words

### 1.1 Lineage

| Doc | What it is | State |
|---|---|---|
| 64 | Handoff of 2026-12-02: where the rebuild stood, what was tried, what the model can do | Report `[doc: 00_start_here.md:184]` |
| 67 | "The proposed engine, revised": the long-term direction. One list of what a character can do, a judge whose answer names what an act **leaves** (effect, mark, moved, moved_person, new_thing), a general store of lasting effects with tags that block or ease families of rule, `blocked()` asked inside every rule's check | Proposal. "Nothing in it is approved, built or measured." `[doc: 67:7]`; "a sound direction, but not yet a guide anyone could build from" `[doc: 67:17-19]` |
| 70 | The map of the engine as it stands against doc 67, from ten surveys. Says keep most of it; names seven commitments | Proposal; "its plan is carried into doc 72" `[doc: 70:12-13]` |
| 71 | What the trial branch adds, feature by feature: 45 of Codex's features run for every player, 37 sit behind switches that ship off, 13 are tools only | Report `[doc: 71:15-29]` |
| 72 | The engine plan: "The one document a builder is handed" | Part built. It governs `[doc: 72:19-23]` |
| 72a, 72b, 72c, 73 | Rehearsals of B1, B2 to B5, the build sheet, and stage 4's earlier drafts | Evidence only; replaced by 72 sections 4, 8, 9 `[doc: 72:19-23, 146-155]` |

The owner's aim as doc 72 quotes it: "It shouldn't be that anything is possible but that the game responds and feels alive"
(2026-12-01) and "I want this iteration to require more tweaks and refinement not a full rewrite" (2026-12-03)
`[doc: 72:161-164]`. The owner's limits it restates: "No regex or word list decides meaning. No patch for a single scenario."
`[doc: 72:166-168]`.

### 1.2 The seven commitments `[doc: 72:184-192; 70:167-175]`

| | In plain words | Grows from | On `main`? |
|---|---|---|---|
| 1 | **A step is bound before it acts.** Every name in a step becomes a reference the engine holds (whose store, which store, which place, which id). A handler never looks a name up again | `prepare_step` | The binder exists (`engine/holding.py:330`). No handler uses it |
| 2 | **One list of what a character can reach, and one resolver.** One rule ranks which thing a phrase means | The reader's list and the act's targets, which differ | `reach` and `resolve` exist (`engine/holding.py:156, 199`). The two old lists are unchanged; 60 old finder calls remain (`tools/sim/finder_census_c267_test.py:9`) |
| 3 | **One mover.** Only it changes who holds a thing, and it writes the row | `purse.move`, `to_pack` | `move` exists for five routes (`engine/holding.py:541`; `data/rules/moves.yaml`). No handler uses it |
| 4 | **A result is declared.** One call writes the row and holds the engine's short line ("receipt") ahead of the prose | `ledger.add`, `console.action_result` | `result` exists (`engine/results.py:6-25`). Only the mover calls it |
| 5 | **One view of what holds on a person or thing.** First as a read-only tool (B6); first use in play is the view of a part's states (4a) | The entity registry; a fight's effect rows | Not built: no `tools/holds_report.py`, no `effective`, no `causes` |
| 6 | **A rule in three parts:** bind, ask (the model, outside the transaction), apply (writes only through 3 and 4) | `prepare_step`, `engine/asked.py`, `on_<kind>` | Not built as a shape; the handler shape is specified `[doc: 72:1209-1223]` |
| 7 | **The acting character's id throughout** | The actor context, `ws.player_of` | Every new function takes `actor_id`; `self.player` in `scenes/` is pinned at 764 (`tools/sim/actor_632_test.py:213`), from 792 on 2026-12-03 `[doc: 70:118]` |

### 1.3 The mechanism, piece by piece

- **Ref** `[code: engine/holding.py:57-68]`: owner, store, place, id. Six stores: `hand`, `pack`, `worn`, `key`, `ground`,
  `lying` (`:24`). The owner ruled "a reference should carry its owner and place" `[doc: 72:332-336]`.
- **reach** (`:156-180`): lists the stores asked for, for the named character, read only. It does not list people, parts,
  roads, situations, a shop's wares or the item box `[doc: 72:447-449]`.
- **resolve** (`:199-221`): rank = whole own name said, then the longer name, then more words shared, then list order; ties
  are returned in `also`.
- **bind** (`:330-381`) with `step_words` (`scenes/inventory_actions.py:101-301`): which thing a step means, from the reader's
  `item` or, when the reader gave none, only "a thing whose complete own name is in that step's own clause" (D9)
  `[doc: 72:3814]`. It also vetoes the reader when the player's own clause negates the deed or names a different thing (owner
  rulings A and B of 2026-12-11) `[doc: 72:1132-1159]`.
- **move** (`:541-577`): re-reads the chosen lot inside the acting character's own operation, debits exactly that lot, credits,
  saves, writes each row through `result`, returns a `Transfer` (asked, delivered, debits, credits, why). Five routes:
  hand to lying, pack to ground, lying to hand, lying to pack, ground to pack `[code: data/rules/moves.yaml:1-6;
  engine/holding.py:25-26]`.
- **result** (`engine/results.py:6-25`): `ledger.add` plus the engine's line, marked `shown` on the row so no stand-in tells
  it twice; `Operation.first_next` places the line ahead of the pending passage (`engine/operation.py:81`).
- **receipt**: the engine's short line for a result, kept in data: "Left here: {what}.", "Now in hand: {what}.", "Now in the
  pack: {what}." `[code: data/rules/moves.yaml]`. A receipt's narrator fact is carried on the character's bounded `carried`
  list until an eligible passage tells it (c268, f875) `[code: scenes/world.py:2205-2227; doc: 72:698-706]`.
- **Holds, as stage 4a specifies them (unbuilt)** `[doc: 72:1840-1866, 2126-2154, 2603-2657]`:
  - `Position` on a thing set down: `part`, `face` (near or far side), `placed` (a number new at every placing),
    `holds_until`.
  - `Cause` on a part, in `data["sustained"]`: holder (the part), state (`barred` or `lit`), `by` (store, place, id of the
    thing), `placed`, `face`, `lasts: while_supported`, `until`, `source` (act, operation, actor).
  - `stands(cause)`: true only while the thing lies where and as it was put. So taking, breaking or losing the thing ends the
    fact by whatever code moved it; no writer has to remember to clear it.
  - `effective(part)`: plain states plus standing causes; a guard stops a plain change from undoing a kept state.
  - `placing.place(ws, actor_id, Placing(thing, part, keeps, text))`: the one entry; moves the thing to the part, then
    `sustain` attaches the cause and declares a `changed` row with the line "Barred: the doors. The ash quarterstaff keeps it
    so."
  - Two sides: `route` (walks), `gets_to` (reach and what each character is told), applied in five places `[doc: 72:2713-2722]`.
- **4b's interface (designed, unbuilt, unmeasured)** `[doc: 72:3455-3554]`: the ruling's change gains `held_by` (a code of the
  thing that keeps the state); gear the line names is offered with a code (`i1`); `placing.check` runs before any roll; a
  placing needs no roll (`no_roll`).

### 1.4 The order of work `[doc: 72:1705-1716]`

0 the tree (remove 50 off features) · 1 the safety net (**not designed**) · 2 the commitments B1 to B4, B6, the fences ·
3 the first kind moved, `drop` and `discard` (B5) · 4a the first unfamiliar action with the ruling supplied · 4b the same for
an ordinary player (**not ready**) · 5 the other kinds (`store`, `retrieve`, then the rest; `talk` last "as a design of its
own") · 6 holds, the rest, and trial 62 re-homed (**not designed**) · 7 the one reader (**not designed**) · 8 asking the world
as one mechanism, the party's round (**not designed**). After stage 4 the owner added one native action that changes several
things at once, a contract's hand-in (D37) `[doc: 72:1746-1749]`.

---

## 2. What is built, what is on for players, what is behind a switch, what is unbuilt

Checked in the code and the data, not the documents.

| Piece | Where | State on HEAD | Evidence |
|---|---|---|---|
| B1 `stem`, `words`, `reach`, `resolve`, `same_lot` (c267) | `engine/holding.py:129-221` | On `main` since 2026-12-08. Called in play only for word helpers by `step_words` and `select_lot` | merge `f481004`; `scenes/inventory_actions.py:284-290`; `engine/inventory.py:545` |
| B2 `result`, `first_next`, shown-row readers, receipt carry (c268) | `engine/results.py`; `engine/operation.py:81-86`; `engine/ledger.py:132-150`; `scenes/world.py:2205` | On `main` since 2026-12-08. `result` is called only by the mover. The readers act only on a row with `shown`, which only `result` writes | merge `d81f253`; `[code: grep "results.result("]` |
| B3 `move`, five routes, startup check, writer fence (c269) | `engine/holding.py:384-577`; `data/rules/moves.yaml`; `engine/data_check.py:1267`; `tools/purity.py:23` | On `main` since 2026-12-11. `move` has no caller in play. The cap change is in play: `per_place: 12` and `trim(keep=)` | merge `0d45291`; `data/rules/objects.yaml:18`; `engine/objects.py:306-318` |
| c270, c273 exact lots and lot choice | `engine/inventory.py` `select_lot`; `scenes/inventory_actions.py:98-301` | **On for every player**, inside the old handlers (`on_drop:819`, `on_pick_up:859`, and use, give, sell, hand-in) | `scenes/inventory_actions.py:808-890` |
| B4 `bind`, `Said`, negation and conflict vetoes (c307), c312, c313 | `engine/holding.py:224-381`; `scenes/inventory_actions.py:101-301` | On `main` since 2026-12-15. `bind` has no caller in play; `step_words` and `missing_lot_name` run for every player through `lot_clause` and `select_lot` | merge `2a9b64f` is an ancestor of HEAD; `engine/inventory.py:545` |
| c306 turn-state checks | `tools/turn_items.py`, `tools/turn_purse.py`, `tools/turn_state.py` | Checks of custody and purse after a turn, run when `MERAVIA_CHECK_TURNS` is set, which `simlib.py:40-41` sets for test files | merge `acda437` |
| B5 `drop` and `discard` moved | `scenes/inventory_actions.py:808-846` is still the old `on_drop`; `drop_object:784` and `carried_named:778` still exist | **Unbuilt.** No `moved_kinds` test exists | `[code]` |
| c272 receipt repair (B5's precondition) | no commit on any branch here names c272; no `receipt_facts_c272_test` | **Not on `main`** | `git log --all --grep=c272` is empty; the 2026-12-18 review ran it on a separate candidate tree |
| B6 `tools/holds_report.py` | absent | **Unbuilt** | `[code: grep]` |
| Stage 0, the 50 off features removed | `config.py:2-3, 5-26, 124` still reads 25 trial switches from the environment; 18 more keys in `data/rules` ship off by doc 70's count `[doc: 70:109]` | **Unbuilt** | `[code]` |
| Stage 4a: positions, causes, `placing.place`, `pick_up` moved, two sides | no `engine/placing.py`; `data/rules/features.yaml` has no `held`, `kept_by`, `keepers`; `on_pick_up:848-890` is the old handler | **Unbuilt.** Run only in scratch copies | `[code]`; `[doc: 72:1780-1791]` |
| Stage 4b | | **Not designed in full** | `[doc: 72:3446-3448]` |
| Stages 1, 5, 6, 7, 8; D37 hand-in slice | | **Not designed** (5 has particulars for two kinds) | `[doc: 72:1708-1716]` |
| Trial 62's hold, check and roll (c210) | `engine/road_rescue.py`, `engine/road_relief.py`, `engine/road_aid_writes.py` | Behind `data/rules/road.yaml:10 condition_needs: false`. Ships **off**. "its gate is not passed" | `[doc: 72:7-12]` |
| c181 place effects of an act | `engine/world_improv.py:269`; `engine/act.py:832-833` | Behind `DND_IMPROVISED_EFFECT_CHOICES` (`config.py:17`). Ships **off**: a ruling's `place_effect` is deleted | `[code]` |
| c201 verb grammar and private-action lists | `engine/act_object_scope.py`; `engine/act_outcome.py:7-76`; `data/rules/act.yaml:26-62` | **On for every player** | `engine/act.py:602, 843-847, 853-860` |
| f894 to f897: held things named by a code in an act | `origin/claude/elegant-dirac-342b9d` only (commits `337079f`, `c33d7f1`, `c96d949`, `53401e0`), with f884, f886, f888 to f893 | **Not on `main`.** On the branch each ships **off**: `act.yaml held_codes`, `held_changes`, `own_claims`, `own_rows` | `git log main..origin/claude/elegant-dirac-342b9d`; `grep held_codes data/rules/act.yaml` on HEAD is empty |

**Documents that lag the code.** `[code beats doc]`
- Doc 72's table 0.2 still says B3 is "on the uncommitted candidate" and B4 only "approved" `[doc: 72:78-79]`; its section 12
  still says "None of the builds this document specifies is built." `[doc: 72:3917-3919]`. B1 to B4 are merged.
- `00_start_here.md:193` says B4 is "built on `codex/doc72-b4-binding`". It is merged (`2a9b64f`).
- `00_start_here.md:75` and `:192` say which of the 45 features are struck "is still open". Doc 72 records the owner's ruling
  of 2026-12-09: none (D28) `[doc: 72:3896]`.
- The finder count "may only fall" `[doc: 72:187]`; it rose from 59 to 60 with c273 (`tools/sim/finder_census_c267_test.py:9`).
- The "December 9 amendment" that governs stage 4a where it differs from doc 72's text is outside git
  (`meravia-evidence/2026-12-09_doc72_4a_amendment/AMENDMENT.md`) `[doc: 72:1791]`. I could not read it.

---

## 3. What HEAD does today with an UNINTENDED INPUT

### 3.1 The path `[code]`

1. The reader gives each step a kind from the 41 of `engine/actions.py:193`; a line that fits none is `other`
   (`llm/contracts.py:470-490`). The reader's intent has slots for a destination, a target, a ware, an ability, an item and a
   count, and free text in `speech`, `seek`, `summary` and `mark`. It has no slot for where a thing is put, with what, or on
   what condition. The correct-input study counted that the format "loses a structured detail on 193 of 263 steps (the `at`
   role has no slot at all)" `[measured: docs/design/engine_faults_c248.md:142-144]`.
2. `on_other` calls `act.act` (`engine/act.py:766-804`): `targets.targets_for` builds the list an act may name, each with a
   code: people `p`, companions `c`, parts `f`, loose things lying here or in hand `o`, roads `r`, situations and their parts
   `s` (`engine/targets.py:66-123`). **Nothing worn, packed or kept as a key item has a code.** A hidden loose thing has none
   either (`engine/objects.py:22, 207-217`).
3. One model call, `act_ruling`, asked outside the transaction, answers `ActRuling`: sense (yes, cost, no), uses, needs,
   stakes, changes, place_effect, fail (`llm/contracts.py:1988-2004`). A kept ruling for the same act in the same
   circumstances is reused (64 a character, 60 days: `data/rules/act.yaml:8-10`; `engine/act.py:405-448`). One change
   (`ActChange`, `llm/contracts.py:1961`) names a target by code, a word of `changes.yaml`, and a short `label`.
4. `decide` (`engine/act.py:821-936`): deletes `place_effect` (`:832-833`); strips a ruling to a bare yes when the typed line
   matches a "private action" word pattern (`:843-847`); `validate` and `_chain` (`:569-679`) drop each change that names no
   target, lands on the wrong kind, fails c201's grammar (`:602`), needs a dropped change, or is not allowed outside a
   situation (`:612-613`).
5. If nothing is left that the engine can affirm: `act_outcome.unsupported` (`engine/act_outcome.py:113-121`) prints
   `data/rules/act.yaml:24`: "Your action could not be settled. Nothing was spent or moved." and tells the narrator "WHAT DID
   NOT HAPPEN".
6. Otherwise `make_needs` makes what the ruling says the world must hold: a part (`features.adopt`), a person (`appear`), a
   thing (`objects.make` plus a place mark) (`engine/ruling.py:278-309`); the engine rolls; `apply` writes each change through
   the game's own writers (`engine/act.py:1331-1374`).
7. For every step that is **not** `other`, the reader's free-text `mark` is written to the place after the handler ran,
   whether or not the handler refused (`scenes/world.py:4138-4139, 4490-4495`).

### 3.2 Nine lines played on HEAD `[probe]`

Stand-in rulings as a careful model could give them; every roll a success. So each row is the **most** HEAD does with a good
ruling, not what a player gets live.

| Case | Typed line, and the ruling supplied | What HEAD did |
|---|---|---|
| a | "I slide my quarterstaff through the two handles to keep the doors shut." Staff in hand. Ruling: staff moved to the doors; doors barred, needing that | Page: "Your action could not be settled. Nothing was spent or moved." Dropped: the move by c201 ("the declaration does not establish that effect on this object"), the bar because it needed the move. Doors open, staff in hand |
| b | Same line. Ruling: doors barred, nothing said of the staff | Doors `{'barred': 0}` (no end). Staff still `carried`. The doors' record holds nothing about a staff. Told the narrator: "The doors is barred now." A walk to the doors is refused; **a walk to the cellar behind them succeeds**. After close and open: still barred, staff still in hand |
| c | Same line, staff not a loose thing. Ruling names it as a need ("my quarterstaff") and bars the doors | A **new** loose thing "the my quarterstaff" is made lying at the place (`made` row; narrator told "THE WORLD NOW HOLDS ... my quarterstaff"); the page prints "Remembered here: my quarterstaff: the staff you carry"; doors barred for good |
| snare | "I tie the rope across the way to the cellar at ankle height." Ruling: it works, no change from the list | "Your action could not be settled. Nothing was spent or moved." Nothing kept |
| lie | "I tell them I am the crown's tax collector, here to look over their books." Ruling: the baker `believes` | Narrator told "the baker is believes now." The person's memory gains one row: "I believe {them} now". **What is believed is kept nowhere.** No ledger row |
| carve | "I carve my initials into the long table." Ruling: the table `marked`, label "the initials T.S. cut into its top" | The table keeps `{'marked': 0}`. The label is dropped. No place mark |
| hide | "I hide the coil of rope under the loose floorboard." Ruling: the rope `hidden_here`, label "under the loose floorboard" | The rope's state is `hidden`. Where is not kept. Then "pick up the coil of rope" by the one who hid it: "There is no rope here for the taking." |
| hide2 | "I slip the coil of rope beneath the loose floorboard so nobody finds it." Same ruling | "Your action could not be settled. Nothing was spent or moved." (`slip` is not in c201's verb list) |
| hide3 | After `hide`: is the rope nameable? | Its code among an act's targets: `None`. `holding.reach` lists it: no. 31 days on, `objects.trim` deletes it |

Cases a and b reproduce `docs/design/72_engine_plan/ACTS_TODAY.md:22-32` (measured 2026-12-03 on `8e2d441`) on HEAD. Case c
reproduces the fault f894's commit message describes ("made 'the my sword'"). The rest are new. These cases call the
improvised act's handler inside an operation, as ACTS_TODAY did; they do not play whole turns. A tenth case, `mark`, does
play a whole turn (section 3.3, A6).

### 3.3 Other measured evidence in this area

- **Correct readings still harm.** With owner-checked gold readings fed to the engine, "135 of 648 replays still harmed the
  player (20.8%, on 45 of 216 lines); the game's reader harmed 168 (25.9%)". First wrong step: handler 45, repair 15, lookup 12,
  the action format 21, unknown 42 `[measured: docs/design/engine_faults_c248.md:14-23]`. AI-written lines, stub replay.
- **Live, trial 62, 2026-12-01.** "No live rescue in either arm: conditions 0 of 4, native 0 of 4." The binder demanded a
  verbatim copy of the player's words; the reader dropped the leading "I" in 5 of 8 runs and all 5 were refused with the
  unsettled line. "Prose claimed release that did not happen, in both arms, live." `[measured: docs/measure/62_trial/c1-live.md:10-39]`
- **The 2026-12-18 project review** (Codex; on `origin/codex/project-review-2026-12-18`, commit `445e515`, not on `main`;
  reviewed `acda4371`, stub model). Relevant findings, each with a trace file there:
  - A6: "A refusal can become a permanent physical fact". "I drop a rope beside the fountain." with an empty pack printed
    "You aren't carrying that." and "Remembered here: A coil of rope lies by the fountain."; after a reload the narrator was
    given the rope under LASTING MARKS. **Reproduced by me on HEAD** with a whole turn through `ws.turn` and the reader's plan
    supplied (`plan72_work/probe_mark.py`): the page shows both lines, the ground is empty, the place's marks hold the
    sentence, and it is still there after close and open `[probe: mark]`. The code path: `scenes/world.py:4138-4139`.
  - A8: an explicit pick-up count is ignored (one torch asked, four taken) though the mover supports it. On HEAD
    `scenes/inventory_actions.py:886` still passes `item.quantity`. "A8 is the proof that an isolated capability does not
    guarantee a player receives it."
  - B4: things dropped at a road stop outlive the stop and cannot be returned to.
  - B7: deeds waiting for a situation's ruling are evicted when the turn's budget has no room, and never judged.
  - "I found no direct ordinary call to holding.bind or holding.move in this revision."

---

## 4. State this area writes, who reads it, whether it survives, its cap, and whether it binds

| Store | Written by | Read by | Survives save and load | Cap | Binds a later action, or words only |
|---|---|---|---|---|---|
| A part's plain states: `Entity(kind=feature).data["now"] = {state: until}` | `features.change` (`engine/features.py:205-241`), from `act.apply` (`engine/act.py:1345-1350`) | `now_of` `:195`, `obstruction` `:250`, `open_now` `:265`, `walk_to_part` (`scenes/part_actions.py:765-771`), `targets_for` (`engine/targets.py:89`), the narrator's list of parts | Yes `[probe b]` | 10 states in data; `hours` per state (0 is forever) | **Binds one rule:** a walk to that very part. Not the parts behind it (D16, open by the owner's choice). No link to what made it; the ruling's `label` is dropped |
| A loose thing: `Entity(kind=object)`, state here/carried/hidden/broken, owner, place, `data{what, tags, part, touched, mark, instance}` | `objects.make/take/drop/change` (`engine/objects.py:99-304`); `act.apply` `:1351-1367`; `ruling.make_room` `:300-308`; `holding._move_object` `:448-467` | `objects.here`, `within_reach`, `carried`; `targets_for`; `on_pick_up`, `take_object`; `reach`; narrator lists | Yes | 12 unowned a place, then the oldest goes; 30 days untouched; 4 in hand (`data/rules/objects.yaml:18-20`) | Binds: it can be taken, set down, broken. `hidden` is a dead end (section 3.2). `data["part"]` is not cleared when it is picked up (`objects.displace` `:321-330` clears only `placement`) |
| Items on the ground: `PlaceState.ground` | `inventory.leave_on_ground` (`scenes/inventory_actions.py:839-840`; `engine/holding.py:435`) | `inventory.ground_items`, `on_pick_up`, `reach("ground")` | Yes | 3 days (`data/rules/inventory.yaml:5`) | Binds: pick-up |
| Place marks: `PlaceState.marks`, a list of strings | `add_mark` (`scenes/world.py:4490-4495`) from the reader's `mark` (`:4138-4139`), a ruled thing (`engine/ruling.py:301`), an improv effect (`engine/world_improv.py:190`) | The narrator: "LASTING MARKS ON THIS PLACE (still there...)" (`scenes/world_prompts.py:224`); `lying_unmarked` | Yes | Last 12 a place | **Words only.** No rule reads them. Written even when the step was refused |
| A person's belief or feeling from an act | `act._person` (`engine/act.py:1377-1394`): `keep_belief` (a memory row), `set_mood`, `regard.step` | Speech briefs, regard | Yes | Memory window 24 in the record (`storage/campaign.py:211`) | Belief: words only, and not what is believed (`engine/situation_parts.py:1232-1238`). Trust and mood are numbers other rules read |
| Kept rulings, per character | `act.keep` (`engine/act.py:434-448`) | `act.kept` `:405` | Yes | 64 a character, 60 days | Binds: the same act in the same circumstances gets the same ruling, a no included |
| The turn's record (24 kinds of row) | `ledger.add` (`engine/ledger.py:87-104`); `results.result` | The narrator (`ledger.told`), stand-ins, a person replying | "Rows live one turn" (`:14`); kept with the operation's record for recovery | Retention of operations (`data/rules/budget.yaml`) | Not long-term state |
| Receipt facts owed to a passage: `player.carried` | `save_receipt_facts` (`scenes/world.py:2205`) | The next eligible passage | Yes | "the existing bounded `carried` list"; dropped on leaving the town `[doc: 72:698-706]` | Words for the narrator |
| The registry's own condition field: `Entity.tags` ("a condition and the minute it ends") | Nobody found | Nobody found (`grep "\.tags"` over engine and scenes finds object tag lists and fight zones only) | Yes | | **Unused.** Doc 70 named it as where holds should live `[doc: 70:353-362]` |
| Trial 62's hold: `player.road["aid"]["condition"]` with a text copy on the person | `road_rescue.establish` (`engine/road_rescue.py:6-24`) | `road_relief`, `act.decide` | Yes | One a road stop | Off (`road.yaml:10`). Kept in the **acting player's** record, which doc 70 calls wrong for several players `[doc: 70:355-361]` |
| Stage 4a's `Position` and `Cause` | Unbuilt | | | Would be exempt from age and cap while it keeps a state (D20) `[doc: 72:3824]` | Would bind walks, reach, pick-up, departure |

---

## 5. Stage 4a and stage 4b

### 5.1 What 4a is, and what it proved

"An act that fits no kind of action leaves a lasting fact. A native rule reads that fact for a character who did not see it
made. An ordinary item action then takes away what sustains it, and the fact ends in that same operation. 4a builds the
engine's half of that and proves it with a correct ruling supplied by a test. It does not read what a player meant."
`[doc: 72:1755-1758]`

The owner's case `[doc: 72:1797-1807]`: the staff slid through the handles leaves the hand, the doors are shut after a save
and reload, another character meets the obstruction, whoever can reach the staff pulls it free and that ends it in the same
action, an independent lock still holds; the staff leaned beside the doors shuts nothing; and from a second entrance a
character must walk round before they can take it.

What was shown, in scratch copies with the stand-in and a supplied `Placing` `[doc: 72:2690-2709, 2795-2816, 12]`:
- The page: "Left at the doors: ash quarterstaff." then "Barred: the doors. The ash quarterstaff keeps it so." The staff is a
  ground entry at the doors, near face; the doors carry one cause; the same after close and open.
- The lean: one receipt, no cause, the way open.
- A second character is refused at the doors and told by side: "The way through the doors is barred. The ash quarterstaff
  keeps it so." or "...barred from the other side."; the word "quarterstaff" is absent from the far side's narrator request.
- Taking the staff ends the bar in that operation: "No longer barred: the doors."
- A placing that fails leaves nothing shut.
- The project's suite on the 4a scratch build: 930 of 948 test files, the same 18 failing as on B1 to B5 alone.

What it did not show: "no model ran"; what a real narrator writes from the far-side request is `[unmeasured]`
`[doc: 72:2812-2816]`. And by the plan's own account 4a did not meet the owner's bar: "By the owner's bar stage 4a is not yet
'concrete': five blind reads in a row found a fault of design in it, and a review after them found four more"
`[doc: 72:3943-3944]`. It was never built on a tree; nothing of it is on `main`.

How 4a keeps the owner's release boundary `[doc: 72:1763-1771]`: "Nothing in play calls the placing", and "No contract,
grammar or instruction of any request to a model changes in 4a."

### 5.2 What 4b still needs, quoted `[doc: 72:3659-3684]`

1. "**A safeguard for M1 to M4. Not designed.** Two candidates, both a second reading by the model and both `[unmeasured]`:
   comparing the reader's own reading of the step with the ruling, and refusing when they differ; or one small question asked
   after the ruling ('does the line say the thing is put so that it keeps the part shut?'), as trial 62 asks before it frees a
   need (`engine/road_relief.py`)."
2. "**A bench on the owner's card,** with the bars set by the owner before anything is measured (D27)".
3. "**The owner's rulings D25 and D26.**"
4. "**The kept recordings made again**".
5. "**The existing paths that would ignore a bar** ... Until the rest are built, a player who bars a door would meet a game
   that half ignores it."
6. Whether a way a thing keeps shut can be forced from the far side (D41).

M1 to M4 are what the engine cannot check `[doc: 72:3589-3601]`: the relation (through the handles, or beside the doors:
"Both lines name the same staff and the same doors."), done or only spoken of, the means against the keeper, and the
direction between two named parts.

What the engine **can** check is names, by shared word stems `[doc: 72:3571-3587]`: C1 the thing is named in the line; C2 the
part is named in the line. "They can refuse an honest line. 'I shove the boat pole through the handles.' names no part, so a
ruling that bars 'the doors' with it is refused whole ... How often an honest player's line fails C2 is `[unmeasured]`." The
owner on D26: "yes for now. Revisit with the bench's refusal count." `[doc: 72:3882]`.

"What rests on the model: that it writes `held_by` at all." `[doc: 72:3624]`

---

## 6. What the plan would and would not do for the class, if every build landed

**If B1 to B5 land and nothing else:** nothing for UNINTENDED INPUTS. B5 changes what `drop` and `discard` do in thirty-six
listed ways, all about which item is meant, exact lots, receipts and rows `[doc: 72:1361-1411]`. No act gains a change it can
make.

**If stage 4a also lands:** still nothing a typed line can reach. Picking a thing up shows a receipt, gear comes back under
its own id, "I drop the torch, then pick it up" works, and the lists a model is sent say where a thing lies
`[doc: 72:2919-2942]`.

**If stage 4b also lands (after it is designed and measured):** `[doc: 72:2944-2959]`

| Example of the class | Under the plan through 4b | Why |
|---|---|---|
| "I slide my staff through the handles of the double doors" | **Covered**, if the model writes `held_by` and the line names both the staff and the doors | The one designed case |
| "I snuff every candle in the room" | Not changed. Already possible today as a plain `dark` state on a part, with no content and no "every" | `features.yaml:110` |
| "I hide my purse under the loose floorboard" | **Not covered.** A purse is coin, which no act touches; `hidden_here` lands only on a loose thing; a hidden thing cannot be named again; the floorboard would have to be a part | `changes.yaml:46`; section 3.2 |
| "I carve my initials into the table" | **Not covered.** `marked` keeps a flag; nothing keeps the initials | `[probe: carve]` |
| "I tell the innkeeper I am a tax collector" | **Not covered.** `talk` is the last kind of stage 5, "as a design of its own" `[doc: 72:1728-1730]` | |
| "I promise the smith ten ore by week's end" | **Not covered.** Doc 67 lists "A promise made in a person's speech" under "Not designed here" `[doc: 67:1775]` | |
| "I adopt the stray dog and call it Biscuit" | **Not covered.** No change makes or keeps an animal | |
| "I tie a rope across the alley" | **Not covered.** "The snare is the furthest case. It needs a new kind of change (a made thing left in a place) and something that fires when a person meets it" `[doc: ACTS_TODAY.md:71-73]`. And: "What stage 4 does not promise. People off the page obeying the fact." `[doc: 72:1742-1744]` | |
| A back room, a blacksmith, a rumour not authored | Not changed. Today an act's ruling can already name a part, a person or a thing as a need and the engine makes it (`engine/ruling.py:278-309`). "Asking the world as one mechanism" is stage 8, not designed | |

So through 4b the plan covers one shape: **a thing the character has, put at a named part, optionally keeping one of two
states.** Everything else in the class waits on stage 6 ("Placing and ending a lasting fact that no rule owns"), which has
one line of text and no design `[doc: 72:1714]`. The general design for it exists only as the unapproved direction, doc 67
sections 1.3, 1.4, 8 and 9, whose own list of what is missing is long: five functions each native store lacks, no survey of
the code behind its step 3, a fight's effects with no id `[doc: 67:1792-1809]`.

**What the plan gets right for the class `[mine]`:** the sustained fact worked out from the support's real position; one
record shape for a fact that ends when its support leaves and one that is freed by a judged attempt (`lasts`)
`[doc: 72:1924-1926]`; what each character is told decided by one rule; the receipt before the prose; the owner's ruling that
"the ruling judges suitability, and the engine verifies the real thing at the part and ends the state when that support ends"
(D46, which removed the plan's own word lists of what can brace a door) `[doc: 72:3825]`.

---

## 7. What waits on the owner and blocks it `[doc: 72:3842-3904]`

| | The question | Status | Blocks |
|---|---|---|---|
| D1 | A named approval for each build | B1, B2 given 12-08; B3, B4, B5 given 12-09 with conditions. **Stage 4a needs its own start approval.** | Every build |
| B5's conditions | Stage 0 finished on the tree; c272 integrated with its two behavioural findings settled; "Changing today's standalone purchase page is an owner decision" `[doc: 72:1263-1281]` | Not met | B5, and so 4a and everything after |
| D16 | Does a part shut in itself stop the way to the parts behind it? | "Left open by the owner; built as today until ruled" | Nothing, by choice |
| D25 | A ruling that bars the doors and names nothing that keeps them | Open, "None until the bench shows how often the model leaves `held_by` out" | 4b |
| D26 | Must the typed line name the part (C2)? | "yes for now. Revisit with the bench's refusal count." | 4b |
| D27 | The safeguard of intent, and the bars of its bench | "The design comes first; then the owner sets the bars before anything is measured" | 4b |
| D41 | A way a thing keeps shut, tried from the far side | "Design the judged and rolled far-side attempt before 4b reaches players" | 4b reaching players |
| D45 | How hard a mixed ruling is | "the engine's table when it exists. Its design is still due." | 4b |
| D47 | Whether an isolated placing ever rolls | Recorded in the amendment for 4b | 4b |
| D29 | New wording of the `GOALS.md` row that f603 holds | "Wording put to the owner with 4b" | The record |
| D30 | New work as a parallel path behind a switch? | "new work replaces its predecessor. Turn on or remove f894 to f897." | f894 to f897; and any new design that wants a switch |
| D31 | Six stand-in sentences for a new `stored` row | The owner reads them first | Moving `store` |
| A model window | For c271's source-clause study and for 4b's bench `[doc: 72:1732]` | Not scheduled in the documents | 4b |

Not in 11.3 and still the owner's: doc 70's decision 7, whether feature work pauses while handlers move, is answered by D34
("pause new features there. Continue fixes for faults players meet.") `[doc: 72:3902]`; `00_start_here.md:68-69` still lists
it as not settled.

---

## 8. HONOR gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | The owner's own stage 4 line is refused or half done on HEAD | `[probe: a, b]`; `ACTS_TODAY.md:22-32, 51-53` ("The fuller ruling is the more truthful one, and it is the one the game throws away") | High |
| H2 | A word list decides whether a change to a loose thing stands. The same act stands with "hide" and is refused with "slip" | `[probe: hide, hide2]`; `data/rules/act.yaml:37-62`; `engine/act_object_scope.py:25-58`; `engine/act.py:602` | High |
| H3 | Nothing the character wears, packs or keeps can be named by an act. The ruling ignores it or the engine makes a duplicate lying on the ground and tells the narrator the world now holds it | `engine/targets.py:66-123`; `[probe: c]`; commit `337079f` message; the repair sits unmerged and off | High |
| H4 | A result outside the closed list is "not settled": nothing is kept and the page is one fixed line. Place effects were removed (c181) with nothing in their place | `[probe: snare]`; `engine/act.py:832-833`; `data/rules/changes.yaml:8-46`; `[doc: 71:126; 72:3897]` | High |
| H5 | The refusal is the engine's fixed sentence, not the world's voice, and never says why. The reason the check gave is kept in a list nothing shows | `data/rules/act.yaml:24`; `engine/act_outcome.py:113-121`; `[doc: 72:3642-3650]` | Medium |
| H6 | The plan's one designed case cannot reach a player: 4b is not designed and the owner holds the placing back until it is | `[doc: 72:1760-1761, 3446-3448]` | High |
| H7 | A second pattern layer now runs for every player: which words of a line belong to a step, by regex for step breaks, negation, conditions, sites, exceptions and vague words. About 350 lines, grown across three commits in five days | `scenes/inventory_actions.py:22-34, 101-301`; `engine/holding.py:16-23, 224-381`; commits `8b62ae9`, `6918a3a`, `cbf4b1b` | Medium |
| H8 | With a correct reading supplied, about one replay in five still harms the player, and the reader's format cannot carry where, with what, or on what condition | `[measured: engine_faults_c248.md:14-23, 142-144]` | High |
| H9 | A scenery pick-up is narrated and kept nowhere ("Either way nothing goes into their pack"): the fleece fault doc 67 starts from | `scenes/inventory_actions.py:882-885`; `scenes/world_prompts.py:128-131`; `[doc: 67:45-46]` | Medium |
| H10 | A built capability does not reach play until a handler is moved: an explicit pick-up count is ignored though `move` honours it | `scenes/inventory_actions.py:886`; `engine/holding.py:486`; review A8 | Medium |

## 9. REMEMBER gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | A lasting fact has no link to what sustains it and no ending by it. Barred stays barred wherever the staff goes; lit lasts its 8 hours wherever the lantern goes | `[probe: b]`; `ACTS_TODAY.md:36-40`; `engine/features.py:230-236` | High |
| R2 | `hidden_here` loses the thing. After hiding, no action can name it, the one who hid it is told there is none, and it is deleted after 30 days | `[probe: hide, hide3]`; `engine/objects.py:22, 207-217, 306-318` | High |
| R3 | The content of a change is not kept. `marked` is a flag without the initials; `believes` is "I believe {them} now" without the claim; the ruling's `label` is dropped by every writer | `[probe: carve, lie]`; `engine/features.py:230-240`; `engine/situation_parts.py:1232-1238`; `engine/act.py:1345-1367` | High |
| R4 | The only open store is the place's marks: 12 strings a place, read by the narrator alone, and written from the reader's free text even when the step was refused | `[probe: mark]`; `scenes/world.py:4138-4139, 4490-4495`; `scenes/world_prompts.py:224`; review A6; `[doc: 64:313]` ("Free-text marks are the only place a new lasting fact can live, and nothing reads them") | High |
| R5 | A bar binds one rule. The cellar behind barred doors can be walked to; about fifteen ordinary paths would ignore even a kept bar (posting a companion, a fight's zones, going deeper, a quarry's flight, tools to hand, work, people) | `[probe: b]`; `[doc: 72:3125-3146]`; D16 | Medium |
| R6 | People off the page do not obey a fact, by the plan's own statement | `[doc: 72:1742-1744]` | Medium |
| R7 | Windows are short for things set down: 3 days on the ground, 30 days or the cap of 12 for loose things; a thing left at a road stop outlives the stop and cannot be returned to | `data/rules/inventory.yaml:5`; `data/rules/objects.yaml:18-20`; review B4 | Medium |
| R8 | A thing an act moved to a part keeps `data["part"]` while carried and wherever it is set down | `ACTS_TODAY.md:59-61`; `engine/objects.py:239-255, 321-330` | Low |
| R9 | The registry's general field for "a condition and the minute it ends" has no writer and no reader; trial 62 keeps its hold in the acting player's own record | `core/models.py:337`; `[doc: 70:353-361]`; `engine/road_rescue.py:14-24` | Medium |
| R10 | A consequence waiting on a model's judgment can be dropped when the turn has no budget for it | review B7 (`engine/events.py:577-590` as cited there; not opened by me) | Medium |

---

## 10. Prior attempts in this area

| What | Where | Outcome | Lesson |
|---|---|---|---|
| The older rebuild plan's Stage 4 (typed creation proposals) and Stage 5 (narration from committed outcomes) | `[doc: 64:369-391]` | Not built. "The faults the owner now names sit in those two stages." | The consistency work (replay, rollback, budget) landed; the open-world work never did |
| Strict word-span front doors: the action graph (c200), the action contract (c208, c209) | `config.py:2-3, 6`; `[doc: 64:413-414, 332]` | "0 of 24 feasible requests; 0 of 109". Dropped as entry points. `DND_ACTION_CONTRACT_PILOT` ships off | A binder that demands the model copy the player's words exactly refuses honest lines. "Paper scores did not predict play": the design scored 91 to 93 from its readers `[doc: 64:499]` |
| Second opinions and vetoes | `[doc: 64:413]` | "A small-model checker objected to 4 of 4 correct payouts". Dropped | "Every layer added in front of the engine bought safety by losing fulfillment." `[doc: 64:425]` |
| The write check: compare what was actually written with what the rule may change (c182) | `storage/material_writes.py`; `scenes/world.py:1839` | Verdict "Build". "Three injected faults rolled back; cost no honest action." Enrolled only for a few paths; its purchase use ships off (`inventory.yaml:15`) | "Checks that read the committed change kept fulfillment; checks that judge from words or action kinds lost it" `[doc: 64:423-424]` |
| Typed effects per family | `[doc: 64:427-428]` | A treadmill: "players out-invent the list" | A closed list of changes is the present act's limit too |
| c201: a verb grammar that binds a change to the player's words | `engine/act_object_scope.py` | On for every player. Refuses "wedge", "slide", "shove", "slip". The owner ruled it retired as the judge of meaning (2026-12-03), keeping "the requirement it was trying to enforce" `[doc: 72:3757-3763]` | Not yet replaced. Removing it alone lets a ruling move a thing to the wrong part (`improv_outcome_c201_test` "wrong_place") `[doc: 72:3605-3608]` |
| c181: a question to the player before an improvised place effect | `engine/world_improv.py:269`; `config.py:17` | Off. It took away what f603's row of `GOALS.md` says is kept, and nothing lands in its place `[doc: 71:126, 184-185]` | The owner's replacement ruling: the ruling names the change, the engine checks it, sets how hard and how long from its own tables, and keeps a lasting fact that records what sustains it and how it ends. "No question is asked for an ordinary act." `[doc: 72:3749-3754]`. Not built |
| Trial 62 (c210): a condition on a holder, freed by a judged, rolled, checked attempt | `engine/road_rescue.py`; `road.yaml:10`; `docs/measure/62_trial/` | Off; gate not passed. First live run 0 of 4 in both arms on a shared front-end fault. Then: the big ruling answered relief 8 of 8, always "strength, hard", and "stuff my pack under his head so hes comfy" settled the need and paid 163 coins | "The weak point was never the store. It was **who judges that an attempt relieves the need**" `[doc: 64:547-548]` |
| The relief check: one narrow question, a quote of the player's words plus yes or no, the engine accepting a yes only when the quote is a run of the player's words; it can only withhold | `docs/measure/62_trial/bench/report.md`; `engine/road_relief.py` | Bench, the game's own 12B: 2% false relief, 2% false refusal on 96 agreed lines, all 8 probe lines refused, 0.72 s a call on a 5090. In the game: 4 wrong of 96, but 8 wrong of 12 on help offered with no method `[doc: 64:584-589]` | The 12B judges a narrow question well and a broad ruling badly. Small models were not close |
| Doc 67's general design: a judge that names what an act leaves, a general store of effects, tags that block or ease families, `blocked()` in every check | `[doc: 67:228-327, 1147-1275, 1302-1326]` | Proposal only. Four pairs of readers each broke it. Its steps 3 to 7 "are still specified only here" `[doc: 67:1757-1758]` | The most general answer on paper; never reduced to today's code. Doc 70 says the store should be a kind of entity on the existing registry, not a new store `[doc: 70:180-187]` |
| Docs 68, 69: things held one way; the result first | proposals | Absorbed by doc 70's commitments; "lean on code the working line does not have" | Superseded |
| Doc 72 B1 to B4 | section 2 | Built as libraries with tests; no handler moved | A layer with no caller changes nothing a player sees (review A8) |
| Doc 72 stage 4a | scratch copies only | "five blind reads in a row found a fault of design in it, and a review after them found four more" `[doc: 72:3943-3944]`; each mended on paper and in scratch | "Where earlier drafts of this failed. At the exact behaviour of code the pseudocode calls." `[doc: 72:4035-4039]` |
| f894 to f897 (doc 77): held things named by a code; marks for used up, given, changed; a claimed thing never made lying here; the character's own animals and places by a code | `origin/claude/elegant-dirac-342b9d` | Built behind four keys that ship off, awaiting a measure in a GPU window; not merged; D30 says turn on or remove | A targeted repair of H3 exists and reads held things only through `holding.reach` |

Doc 70 on the pattern: "This is the newest plan in a line of plans that were left part-built" `[doc: 70:86-87]`; doc 41, quoted
there: "Plans are being written faster than they are closed." `[doc: 70:152]`.

---

## 11. Hard constraints a new design must respect, from this area

1. **The engine decides every number and change; the model names, describes, speaks.** The engine "sets how hard and how long
   from its own tables" for an improvised change `[doc: 72:3749-3751]`.
2. **No regex or word list decides meaning** `[doc: 72:166-168; 67:62]`. The owner applied it twice in this area: c201's verb
   list (2026-12-03) and the keeper lists (D46, 2026-12-09).
3. **No switch for the rewrite** (ground rule 1, D30): "A build replaces what it changes in the same feature. Nothing is built
   as a second path behind a setting" `[doc: 72:211-212, 3898]`. This pulls against doc 42's rule that a measured change ships
   behind a key, and against any plan to build a new core behind a switch. It is an owner decision; challenge it with evidence
   or respect it.
4. **The bar before building** (doc 70 section 0.2, in force per `00_start_here.md:51`): a touch list made by search; no
   "nothing else reads this" without the list; every test named by the fault it catches; a freeze; a fact check and one fresh
   reader with no must-fix.
5. **A new model call goes before its transaction, never inside** (f470), and its time counts against the 60 seconds
   `[doc: 72:231-232, 3666-3667]`.
6. **Recordings.** Rows are compared whole. A build that changes a row's shape re-stamps the goldens itself, and only after
   showing nothing but the named fields differs; any edit under `data/` moves the data key and re-stamps goldens and fight
   fixtures. "Never re-record a recording to make a test pass." `[doc: 72:224-229]`
7. **Several players** (doc 45 section 2): every new function that acts for a character takes `actor_id` and reads only through
   `ws.player_of(actor_id)` (`acting_character_630_test`); each such function's test stands a second character beside the
   first (`simlib.stood_beside`); a module keeps no state written after import (`owned_state_633_test`); a row says whose it
   is (`of`); new lines name no person `[doc: 72:215-222, 230, 4060-4061]`. A fact about a person or thing must live on that
   person or thing, not in one player's record `[doc: 70:360-361]`.
8. **Every new line is the owner's to read before it is played**, and holds no dash `[doc: 72:213-214, 4058]`.
9. **Caps.** 12 loose things a place and 30 days; 3 days on the ground; 12 marks a place; 8 changes and 2 needs a ruling; 64
   kept rulings a character for 60 days `[code: objects.yaml:18-20; inventory.yaml:5; world.py:4493; act.yaml:8-15]`. A thing
   that keeps a state is exempt from age and cap while it does (D20), which the review handoff flagged as unbounded and the
   author defended as "each is a thing a player chose to put there" `[doc: 72:4020-4021]`.
10. **The release boundary.** A new way for a typed line to place a lasting fact is "held back from live play until the
    safeguard of intent is ready" `[doc: 72:1760-1761, 3768-3769]`.
11. **D34:** no new features on handlers due to move; fixes for faults players meet continue `[doc: 72:3902]`.
12. **Freedoms the owner has granted here:** old saves need no migration `[doc: 72:3778]`; "A player gaming the system is fine
    we can only plan for people authentically playing the game." `[doc: docs/measure/62_trial/gate.md:72]`; the timing line
    "can be loosened if it means making the game more fun overall" `[doc: gate.md:87]`; an added narrow model call no longer
    blocks, for that trial's gate `[doc: gate.md:59-66]`; "No question is asked for an ordinary act" `[doc: 72:3751]`.

---

## 12. Seams: where a general mechanism would attach with the least rewriting

| Seam | What is there | What would have to change |
|---|---|---|
| **The ruling's contract and its closed list**: `llm/contracts.py:1961-2004` (`ActChange`, `PlaceEffect`, `ActRuling`), `data/rules/changes.yaml`, `engine/act.py` `shape` `:166`, `_chain` `:569`, `apply` `:1331` | Already: asked outside the transaction, a grammar that offers only real codes, a chain that drops what does not hold and what depended on it, a kept ruling, a roll by the engine, writers per target kind | A general kind of change ("a lasting fact on this holder, sustained by this, ending so") beside the ten states; `apply` gains one writer for it. The word gates at `:602` and `:843-860` are what a general check replaces. `held_by` is the plan's own first step here `[doc: 72:3455-3463]` |
| **The one list of what an act can name**: `engine/targets.py:66-123` | Codes for people, parts, loose things, roads, situations; a state signature per target that makes a kept ruling ask again when circumstances change | Add what the character holds, through `holding.reach` (as f894 did), and what they hid. Doc 72's 4b offers gear only "when the line names it" by word stems `[doc: 72:3469-3477]`, which is another word gate |
| **The entity registry**: `core/models.py:321-340`, `engine/entities.py:178-229`, `data/rules/lifecycles.yaml`, table `entities` indexed by kind, owner, place (`storage/campaign.py:229-237`) | A persistent record of any kind with ref, state, since, deadline, place, owner, links, data, history; states checked against data at startup; every change published; `tags` (condition and end minute) unused. Parts, loose things, obligations, offers and captives already live here | A lifecycle row for a lasting fact (a hold), with holder, support, how it ends, who knows. This is where doc 70 puts holds `[doc: 70:360]` and where 4a's `Cause` nearly is (on the part's `data`). Needs a cap and a window of its own |
| **The one existing fact that binds**: `engine/features.py:195-270` and its one asker `scenes/part_actions.py:765-771` | `now_of`, `obstruction`, `open_now`: a state with an end minute that a native rule reads and the narrator is told | A single query, "what stops or eases this act on these subjects", asked in each handler's check (doc 67's `blocked(family, subjects)` `[doc: 67:305-327]`; doc 72's `route` and `gets_to` are two special cases of it `[doc: 72:3127-3129]`). The fifteen paths of 8.14 are the first list of askers |
| **The declared result**: `engine/results.py:6-25`, `engine/ledger.py:21-46, 87-104`, `Operation.first_next` | One call writes the row, shows the receipt ahead of the prose, marks it shown; `ledger.told` hands `say` to the narrator once; the carry list keeps an untold fact for the next passage | Every commit of a general fact goes through it. The ledger's kinds are a closed dict of 24; a new kind needs its stand-in lines in `data/rules/failures.yaml`, which the owner reads first (D31) |
| **The operation and the write observer**: `scenes/world.py:1838-1917`, `storage/material_writes.py:56-77` | One transaction per step; held output; SQLite triggers that record every row actually written during an enrolled operation; a verify step before commit (`:1908-1911`) | Enrol the act's operation and compare the write set with what the ruling declared: the review's "Build" verdict, and the one kind of check that never cost an honest action |
| **The mover and its table**: `engine/holding.py:541-577`, `data/rules/moves.yaml`, `PAIRS` `:25-26` | Exact debit and credit with a returned `Transfer`, re-read inside the actor's own operation, multi-seat checks | A new store ("at a part", "inside a thing", "with a person") is a row, a `PAIRS` entry and a branch, "three things kept in step by hand" `[doc: 72:175]`. 4a's positions add `at=` and three pairs `[doc: 72:1894-1911]` |
| **Where a narrow check of intent would run**: before `decide`, as `road_relief.allowed` does (`engine/act.py:783-791`), outside the transaction (`engine/asked.py`) | A measured pattern: a quote of the player's own words plus yes or no, accepted only when the quote is a run of the typed line, able only to withhold | This is the one candidate for 4b's safeguard with numbers behind it (section 10). Its known weak spot is help or intent stated with no method |
| **The free-text mark**: `scenes/world.py:4138-4139, 4490-4495` | The reader's one open field, written unchecked | Either gate it on what the step committed (review A6) or derive the narrator's "LASTING MARKS" from engine facts and retire the field |

---

## 13. Pace: an honest reading

**Counted from `git log --since=2026-12-03` on `main` (123 commits), distinct feature numbers by author date.**

| Week | Features merged | Of them, doc 72 builds | The rest |
|---|---|---|---|
| 12-03 to 12-09 | 24 | 2: c267 (B1), c268 (B2) | the deal card f872 to f879, f900, f901; engine faults f880 to f882, f885, f887; process f902 to f906; 30 document commits |
| 12-10 to 12-16 | 17 | B3 (c269 with c270, c273), B4 (c307), and c312, c313 on the same code | phone panes c141, c296; c306, c314 to c320 turn-state checks; f907 |
| 12-17 to 12-21 | 23 | **0** | c321 to c343: 22 fixture and guest-save repairs; f921 |

- About 20 features a week reach `main`. The plan's own share was 4 builds in the first 12 days and none in the last 7.
- In those 19 days: Python outside the tools grew from 132,551 lines `[doc: 70:97]` to 135,809 `[code: same command]`;
  `scenes/world.py` from 7,052 to 7,371; the finder count from 59 to 60. The plan's promise that each move "deletes the code
  it replaces" has not started, because no handler has moved.
- B1 to B4 took four merges, then two follow-up commits on B4 (`6918a3a`, `cbf4b1b`) and two live-fault fixes on the same
  code (c312 `89bdf11`, c313 `646bb09`) within four days of B4's first commit. The binder's word patterns grew in three of
  those four.
- The 12-16 to 12-21 work came from the checker c306 exposing inconsistent holdings in test fixtures (the review counted 1,281
  warnings) and from identity and save-row audits. That is upkeep the plan did not list.

**What remains on the plan's own order before a player's typed line can leave a lasting fact tied to its support:**
1. Stage 0: remove 37 off and 13 tools-only features (a separate review found ordinary callers, startup imports and saved
   enrolment even with switches off, per the 12-18 review).
2. c272 integrated and its two receipt findings settled.
3. B5: `drop` and `discard`, with thirty-six listed differences.
4. Stage 4a: eleven build steps `[doc: 72:2880-2908]`, a named approval, and the amendment folded in.
5. Three designs that do not exist: the safeguard of intent (D27), the far-side attempt (D41), the engine's difficulty table
   (D45). Then D25, D47.
6. A bench on the owner's card with bars set first; nothing about the model's part has been measured.
7. About fifteen existing paths taught to ask `route` or `gets_to` `[doc: 72:3125-3146]`.
8. The kept recordings made again.

After that, one shape of UNINTENDED INPUT is HONORED and REMEMBERED. The other 39 kinds (stage 5, "a few at a time", each with
its own touch list, about 110 test files calling handlers directly `[doc: 72:1723-1726]`) and the general fact (stage 6, not
designed) come later. `[mine]` At the observed rate this is months to the first case and has no estimate for the class. The
plan's author gave none either: "I cannot give a time." `[doc: 70:250]`

---

## 14. Open questions this survey could not settle

1. Does the real 12B write `held_by`, tell "through" from "beside", and name the part? Nothing in this area was measured with
   a model `[doc: 72:3706-3713]`.
2. How often does an honest line fail a name check like C2? Unmeasured `[doc: 72:3587]`.
3. How often do players type lines that land in `other` at all, and what share of those end "could not be settled"? No rate for
   the whole game exists; every number is one seed, one AI player or a small paired set `[doc: 64:361-365]`.
4. What does the December 9 amendment to stage 4a say exactly (D17, D42, D46, D47)? It is outside git.
5. Would the owner lift D30 (no switch) for a new core, given that this very task proposes building behind one?
6. Are f894 to f897 to be turned on or removed (D30)? They mend H3 and overlap any new list of what an act can name.
7. Whether hidden things being unreachable is intended ("a hidden thing is found first", `engine/objects.py:22`) with a finder
   I did not locate, or a plain hole. I found no reader of `state="hidden"` outside trials and `trim`.

---

## 15. Notes for the main session

- No fact in this report came from memory. One memory note exists for this repository (about running the real model in a cloud
  session); it does not bear on this area and I did not use it.
- Worth remembering, learned here: (a) `holding.bind`, `holding.move` and `results.result` have no caller in play on
  `51223b4`; (b) `git status` stays clean when probes run with `PYTHONDONTWRITEBYTECODE=1`, `MERAVIA_NO_SERVER=1` and
  `MERAVIA_SAVES`, `MERAVIA_LOGS` pointed at scratch; (c) a full project review by Codex of 2026-12-18 sits on
  `origin/codex/project-review-2026-12-18` and is not on `main`; (d) the stage 4a amendment and the thought log are outside
  git and were not available in this session.

---

## Not read

Named so nothing is silently skipped.

- `docs/design/72_engine_plan.md`: read sections 0 to 4.8, 5, 6, 7, 8 (opening, 8.1, 8.2, 8.4, 8.8, 8.9, 8.11, 8.12, 8.14,
  the opening of 8.15), 9, 10, 11, 12, appendices A and B. **Not read:** 8.3 (two sides, `route`), 8.5 (the mover gains a
  position), 8.6 (ending, age and the cap), 8.7 (`pick_up` moved, the rule for "it"), 8.10, 8.13 (the tests 4a carries), the
  body of 8.15 after its first twenty lines.
- `docs/design/72_engine_plan/`: read `ACTS_TODAY.md`, `KINDS.md`, `CORRECT_INPUT_TEST.md` in full; the head of
  `LABEL_SPEC.md` (to section 3), `BLIND_READ.md` (first 40 lines), `SUITE.md` (first 30 lines). **Not read:**
  `PATHS_PARTS.md`, `PATHS_THINGS.md`, `PATHS_STANDING.md`, `LABEL_SPEC_REVIEW.md`, `R1.md`, `FC_P1.md`, `FC_P2.md`,
  `FC_Q1.md` to `FC_Q4.md`.
- `docs/design/72a_b1_one_resolver.md` and its folder, `72b_b2_to_b5_amended.md` and its folder (including `RUN.md`,
  `RUN_CODE.md`, `S_MOVE.md`, `S_OUT.md`), `72c_build_sheet.md`: **not read**; doc 72 says its section 4 replaces them.
- `docs/design/73_first_unfamiliar_action.md`: headings only. Its folder (`RUN.md`, `RUN_CODE.md`, `SUITE.md`, `FC_DRAFT*.md`):
  **not read**.
- `docs/design/67_engine_proposal_revised.md`: read 0, 1.3 to 1.6, 8, 9 (opening), 16, 17, 18. **Not read:** 1.1, 1.2, 2 to
  7, 10 to 15, 19, 20, appendix A; `67_engine_proposal_revised/A_claude_training_work.md`.
- `docs/design/70_engine_map.md`: read in full. Its folder (`S01` to `S10`, `FC_A.md`, `FC_B.md`): **not read**.
- `docs/design/71_two_trees.md`: read in full. Its folder (`RAW.md`, `T1` to `T6`, `FC1` to `FC3`): **not read**.
- `docs/design/64_rebuild_handoff.md`: read 4.5 to 4.7, 5, 6.1, 6.2, 6.3, 6.5, 6.6, 6.7, 7, 8, 9, 10. The rest and its folder:
  **not read**.
- `docs/design/77_engine_fault_fixes.md`: first 60 lines only.
- Code read in full: `engine/holding.py`, `engine/results.py`, `engine/ledger.py`, `engine/operation.py`, `engine/targets.py`,
  `engine/act_object_scope.py`, `engine/act_outcome.py`, `storage/material_writes.py`. Read in part: `engine/act.py`
  (`:560-680, 766-936, 1327-1429`), `engine/features.py` (`:185-314`), `engine/objects.py` (`:96-367`), `engine/ruling.py`
  (`:255-335`), `engine/world_improv.py` (`:150-200`), `scenes/inventory_actions.py` (`:1-304, 740-950`), `scenes/world.py`
  (`:1838-1917, 4118-4147, 4476-4500`), `config.py`, `data/rules/act.yaml`, `changes.yaml`, `moves.yaml`, `objects.yaml`,
  `features.yaml` (`:95-140`), `lifecycles.yaml` (`:55-85`).
- **Docstring only, not read:** `engine/owned.py`, `engine/owned_act.py`, `engine/declaration_binding.py`,
  `engine/declaration_effect.py`, `scenes/custody_address.py`, `custody_give.py`, `custody_return.py`,
  `scenes/purchase_declaration.py`, `purchase_proposal.py`, `purchase_reference.py`, `purchase_terms.py`,
  `storage/input_outcomes.py`, `action_programs.py`, `contract_pages.py`, `invariants.py`.
- **Not opened:** `storage/campaign.py` beyond its schema (`:205-256`), `storage/saves.py`, `migrations.py`, `statehash.py`,
  `worldrow.py`, `worldtables.py`, `playerstable.py`; `engine/inventory.py` (`select_lot` and the c270 allocator);
  `engine/road_rescue.py` past line 60, `engine/road_relief.py`, `engine/road_aid_writes.py`; `engine/physical_placement.py`,
  `engine/markers.py`, `engine/entities.py` bodies; `tools/purity.py`; every test file's body.
- Branches: read the commit messages of f894 to f897 on `origin/claude/elegant-dirac-342b9d`, not their diffs; listed but did
  not read `origin/claude/f920-gate-mends`, `origin/codex/gemma-tuning-trials`, `origin/claude/project-thread-id34gf`,
  `origin/claude/suite-speed`. On `origin/codex/project-review-2026-12-18` read `REVIEW.md`, `CHOICES.md`, `CONTINUITY.md`,
  `ENGINEERING.md`; not `GUILD.md` or the `checks/` folder.
- Outside git, not available: the December 9 amendment to stage 4a, the owner's decision record of 2026-12-09, the B3 and c272
  reviews, the Stage 0 plan and review, the shared thought log, the evidence folders of trial 62 and of the 2026-12-18 review.
- Not run: the full suite (by instruction); any test file; anything with a real model.
