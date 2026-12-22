# Judge, engineering and fit: the four designs for honoring and remembering an unanticipated action

Lens: engineering and fit. Read: the brief and all four designs in full. Checked against the code at HEAD `51223b4` (for the ten
files the working tree has changed since, against `git show HEAD:<file>`), the three kept recordings, and the bench results in
`scratchpad/pod/` (the brief's `out_v0.jsonl` and the later arms `o2_v3_B`, `o2_v4_A`, `o2_v4_B`, `o2_v5_A_s4`, `o2_v5_B_s4`, which
were run after the brief was written). Read-only in the repository. One read-only snippet was run (the game's own name matcher over
bench rows, section 2). Hours are my estimates from the touch lists, not measurements. Nothing here rests on stored memory.

Scores, 0 to 10 through this lens: **free 7, facts 6, typed 6, offers 5.** Ranking: free, facts, typed, offers.

---

## 1. What all four share, and what I found when I opened the code

All four are the same machine at the bottom: one registry row for what an act leaves, the character's own things held inside that
row, the act's one ruling extended under a new protocol behind one data key, `open_now` and the pick-up as the first readers, the
narrator told the deed. They differ in how much the model is asked to type, in who judges a later ordinary action, and in when
the key is removed.

**Confirmed as written (all four lean on these):**

- `engine/act.py`: protocol at :25, instructions :28-59, request :73-97, shape :166-258, reuse :350-448, the two gates that print
  the unsettled line :1167-1168 and :1240-1241, the narrator's brief :1289-1296, `Acted` with no witnesses :1249-1251.
- `engine/holding.py` at HEAD: five routes, none from `worn`; `reach`, `resolve`, `bind`, `move` have no caller outside the module
  and its tests. `scenes/world.py:1852` sets `op.move_origin` on every operation, so `move` can run inside the act's operation.
- `Entity.tags` and `Entity.deadline` exist and no shipped kind sets them; `save_entity` takes any kind; three indexes.
- `features.open_now` is a pure function of a part and a minute with ten live callers outside trial modules, plus
  `features.lines:520`. `walk_to_part` asks it before any write (`scenes/part_actions.py:765-776`).
- `scenes/world.py:4138-4139` writes the reader's mark with no ruling; `engine/intent_audit.py:247-248` raises the audit for any
  `other`; `scenes/check_actions.py:109` lets a check take an `other` step away from the ruling.
- The recordings: only `stub_short` holds act rulings, at inputs 27, 33 and 34, each with the two audit calls. No recorded answer
  carries a `mark`. `data/replay` is outside the data hash; every file under `data/rules` is inside it; `entities` and `event_log`
  are inside the state fingerprint.
- 62 test files under `tools/sim` name `act_ruling` (72 name it or `ActRuling`). The full suite took 1,564 s here (997 of 999).

**Corrections that apply to all four:**

1. **The kept recordings replay at protocol 1, not 2.** None of the three `meta.json` files holds `act_ruling_protocol`, and
   `tools/rerun.py:65` then sets `act.RULING_PROTOCOL = 1`. Protocols 1 and 2 differ only when `IMPROVISED_EFFECT_CHOICES` is on, so
   nothing is wrong today, but every new branch must read "3 or above", never "equal to 2", and everything else the key gates (the
   audit, the mark, the handled set, the narrator's block) must hang on the same number or it will move under a replay.
2. **`holding.move` refuses a worn item for a second reason.** Besides the missing route, `engine/holding.py:555` (HEAD) treats only
   `hand` and `pack` as the actor's own stores, and `reach` gives a worn ref the actor as owner (:168-169). The worn route needs that
   line changed too. None of the four says so.
3. **The store `hand` is loose things carried, not the weapon hand** (`objects.carried`, `engine/holding.py:163-165`). An equipped
   staff is `worn`. A staff taken back from a fact can go to the pack; "Back in hand" is true only of a loose thing.
4. **A world-side ending cannot use the mover as it stands.** `holding.move` wants the acting character's bound operation. A
   deadline, a keeper of the house clearing their door, a cap that sets a thing loose somewhere else: each ends a holding fact
   with no actor. Every design has one of these after slice 1 and none designs the writer.
5. **"The flip deletes protocol 2" has a dependency none designs.** The road trial's relief is `OvercomeRuling(ActRuling)` and a
   third shape inside `act.shape` (:240-248). All four say that path "keeps protocol 2". While it lives, protocol 2's contract and
   shape cannot be deleted.
6. **In slice 1 a bar binds only a walk to that part.** In every design the hook at `travel_route` is a later slice. Until then
   anyone enters or leaves the barred inn. The acceptance case as the owner wrote it does not pass in any first slice.
7. **No first slice is ten hours.** Each touches about twenty groups of files, the core of `engine/act.py` (`decide` and `resolve`
   are threaded with six switched trials), and six or more commits at 26 minutes a full suite. My estimates: free 16 to 22 hours,
   typed 15 to 20, facts 18 to 24, offers 22 to 30.
8. **A cap pulls two of the owner's rules against each other and no design names both.** GOALS.md (2026-11-08): "technical limits
   must never become fictional restrictions". And (2026-11-03) nothing owed ends by age, with D20 protecting a keeper. Facts, typed
   and offers refuse at the cap (typed's line: "You have left too much lying about the world to keep track of more."). Free lets
   the oldest holding fact go. This is the owner's to rule.

---

## 2. Measurements made after the brief that bear on the designs

The later bench arms (wider schema, `doing`, a `lasting` yes or no gate, a custody flag on each leave), set B held out:

| Mark | Tuned set A (v4, v5) | Held out set B (v3, v4, v5) |
|---|---|---|
| `doing` (does or only asks) | 13 of 13, 13 of 13 | 15 of 15, 14 of 15, 15 of 15 |
| leaves nothing when nothing lasts | 26 of 26, 26 of 26 | 13 of 13 each (v0: 12 of 15) |
| on the right thing | 14 of 14 | 9 of 10, 9 of 9, 10 of 10 |
| **takes nothing it should not** | 14 of 16, 15 of 16 | **6 of 10, 5 of 9, 7 of 10** |
| ends what it undoes | 7 of 8, 8 of 8 | 5 of 5, 4 of 5, **3 of 5** |
| keeps what it does not undo | 13 of 13 | 4 of 6, 6 of 6, 6 of 6 |
| a ruling time, median, 4090 | 1.9 to 2.1 s | 1.8 to 2.2 s |

What this says about the four:

- **A mode field works.** All four have one.
- **Custody by a flag the model sets does not generalise.** After three wordings a tool or a thing never named was still taken on
  3 or 4 of 10 held out lines (chalk left on a chalked cart, the whole ball of twine, chalk and twine for a pinned note). This is
  facts' `things` with a fate each, in kind. It is the fault typed and offers attack by shape (a mark has no slot that moves a
  thing) and free attacks by a write check.
- **Free's write check holds up on lines it was not tuned on.** I ran the game's own matcher (`holding.resolve`) over every leave
  of those five files: of 14 wrong lists it sends back 11 (8 of 11 on the held out set), and of 21 right lists it sends back none.
  The three it passes are the ones where the model wrote the tool into its own sentence ("tied with a length of twine"). So it is
  a real net with a hole, and free's "6 of 6" was the tuning set.
- **Ending a fact by code is noisy on held out lines** (3 to 5 of 5), and a list of ends over-ends while a verdict per fact
  under-ends. Any design that lets a ruling's `ends` move custody during an ordinary action (facts' gate) rests on this number.

---

## 3. Design by design

### 3.1 free: 7

**Verdict.** The smallest change the bench supports, bound by engine-only readers at choke points that are real. Its plan for
removing the key is the worst of the four.

**What I checked and found right.** `objects.displace` is called by `take`, `drop`, `change` and the old `moved` writer, so its
hook is a true choke point for a loose support. The reply contract is built per call. `ActRuling3` titled `ActRuling` keeps the
stub and the recordings routing. `Acted` extras left out when empty is necessary: three recorded inputs write an `acted` journal
row. It keeps `works`, `uses`, `needs`, the check and how hard, so `validate`, the stand-ins, the body's feats and `ruling.odds`
need one small adapter. It alone keeps the player's words withheld from the narrator on a worked act, as `act_outcome.tell` does
today (:106-110), and sends `reads` in their place. The store it describes is already in the working tree as f1001.

**Serious faults.**

1. **The key lives through seven slices (the flip is S8).** S1 drops feelings toward a person until S2, so the new path is not a
   superset of today's at its first gate and cannot be flipped there. This is the long-lived second path both rules warn of.
2. **At a cap a holding fact is let go and its things "take the ordinary fade"** (3 days on the ground, 30 for a loose thing),
   against its own row "a fact that holds a thing has no age". Coin (S2) cannot lie loose at all
   (`scenes/inventory_actions.py:872-873`); the build in progress has had to invent a fact that holds loose coin. See 1.8.
3. **The write check costs a second ruling when it fires** (2 s on a 4090, about 7 s on the 3060 estimate), catches about four in
   five, and how the second answer lands is unmeasured.
4. **It does not say that readers and the pick-up of kept things are outside the key.** `leaves_told` asks for today's bytes "when
   the key is off". A save that gained a fact with the key on would then strand what the fact holds.
5. **A forceless fact "ends when a character next enters (read lazily in `lasting.here`)":** a reader that writes (doc 45 rule
   6), and rows at places never entered again stay.
6. `fact_bears` (S5) is a model call after ordinary actions wherever facts stand; `grants` and `denies` let a reply decide what
   exists. Both unmeasured, both later.

**Claims checked and found wrong.**

- "`Acted.left`, `item`, `witness_line`, `victim_line`, `text`" as new fields: `witness_line` and `victim_line` are methods of
  `Deed` (`engine/domain_events.py:211-217`) that `reactions.memories` calls (:173), and `text` is a method of `Acted` (:600).
  Fields of those names break the calls. Use other names and override the methods.
- "five routes (`worn`, `pack`, `hand` to `kept`; `kept` to `pack`, `hand`)": an item cannot return to `hand` (1.3), and "left"
  needs `kept` to `ground` and `kept` to `lying`, which the build in progress has added.
- "catches all six wrong lists": on the tuning set. 11 of 14 over the later arms (section 2).

**First slice.** 16 to 22 hours. Recordings: data hash only, meta re-stamped, nothing recorded again. **Rollback, saves:** right;
no state in memory, no migration. **Reuse rule:** the scene key gains the facts; thin on what a kept ruling named among held
things. **Several players:** owner, known and seen by id; `lasting.shuts(store, part)` takes no viewer, which is right for a fact
of the world and will need one for sides. **The 50th invention:** nothing. A sentence. Code only for a new force.

### 3.2 facts: 6

**Verdict.** The most exact reading of the code and the only plan that removes the key in its second slice. Its own binding, the
gate, is the one mechanism here I would not build, and one of its claims about the off path is wrong.

**What I checked and found right.** The restart mechanism makes the gate legal: `act_ruling` is in `asked_outside`
(`data/rules/budget.yaml:38`), every step runs in `asked_operation` (`scenes/world.py:2441`), and `engine/asked.py` rolls back,
asks outside and runs again. `Need.kind` is read into the protocol 2 grammar (`engine/act.py:215`) and must not be touched: a real
trap, named only here. Every `find_entities` call but one names its kind. The truth layer caches by minute, so lines are built
fresh. `purse.without` has no caller. The purity exemptions for `act.apply` and `act.fail` exist and must fall at the flip. Slice
1 keeps `changes` as a required field for people and a situation's parts, keeps needs, the kit rule and the reuse rule, so the
new path is a superset of today's act: that is what lets it flip in slice 2.

**Serious faults.**

1. **The gate puts a model call in front of an ordinary handler.** In slice 1, a walk to a part with a blocking fact. In slice 3,
   every departure from or arrival at a place that holds any blocking fact, "whatever it is on, since the engine does not know
   which part is the way out". A rope across an alley then costs a ruling (2 s, about 6 s on the 3060 estimate) and a 12B verdict
   on every walk out of the square. A gate's `ends` can move custody during a walk, on the mark that scored 3 to 5 of 5 held out.
   It is the brief's lesson 3 with a state condition in front of it. The design already has the engine-only reader
   (`lasting.shut`) for eight of the ten callers, so one fact binds by two different rules.
2. **A kept loose thing reuses the state `hidden`, and the lifecycle gains `carried` to `hidden` outside the key.** Today the old
   chain refuses `hidden_here` on a carried thing because that move does not exist (`engine/act.py:626-627`). With the edit, and
   the key off, "I hide the lantern I carry under the bench" is applied and the lantern becomes unreachable. `engine/markers.py:169`
   and `:183` read hidden things and `markers.reading` runs for every act (`engine/act.py:831`); `objects.trim` counts hidden rows.
   A new state (typed's `kept`) has none of this.
3. **Its cure for the worst measured fault is the cure that already failed** (section 2). Its bar, 1 wrong in 63, is not within
   reach of a per-thing flag.
4. **Slice 1 is the largest in risk:** coin, facts on `self`, a need bound as `n1`, the gate with its own request, key and reuse,
   three live measures, two tool arms. 18 to 24 hours.
5. **Refs numbered by scanning (`lasting:<home>:<n>`) are reused after the 30 day delete,** so a witness's memory key
   `lasting:<ref>` can count up on a dead fact's row.
6. **Object lifecycle moves have no channel.** 6.1 keeps `broken`, `mended`, `destroyed` on a loose thing; the protocol 3 `changes`
   of 2.2 covers people and situation parts only.
7. No long test of growth (1,000 acts) is listed.

**Claims checked and found wrong.**

- "With the key off nothing differs": fault 2.
- "`hidden` has a writer and no reader" (taken from the brief): `engine/markers.py:169, 183`.
- `fixture: {words: [], deeper: false}` alone: `features.problems` (:597-599) fails startup for a kind with no `looks` row.

**Recordings:** right, with correction 1.1. **Rollback, saves:** right. **Caps:** a total of 24 a character keeps the table
flat; refuses at the cap (1.8). **Reuse rule:** the best of the four (facts in scope, held things by identity, a gate's key).
**Several players:** the best of the four (`from` on each held thing, viewer flags, verb-first lines, a second character in every
test). **The 50th invention:** nothing in code, and one more sentence for the same 12B to judge at each gate.

### 3.3 typed: 6

**Verdict.** The right binding (the engine alone, the fact as the holder) and the right custody record, wrapped in the widest
change to the ruling's contract and a key that lives five slices.

**What I checked and found right.** `tools/turn_items.py:98-104` already counts items inside a registry row (`support_carrier`
cargo). `reactions.memories` keys on `item` (:163). A `kept` object state is counted by neither `objects.here` nor `objects.trim`,
and protocol 2 cannot produce it: this is the cleanest custody for a loose thing and the build in progress took it. The converse
invariants (a standing put that holds nothing, a kept thing no fact names) are the right checks. It says, as offers does, that
the readers are never behind the key. A leave shape with no slot for a tool answers the fault of section 2 by construction, for
marks; that cure is not measured.

**Serious faults.**

1. **The flip is slice 6.** Feelings (`feels`) arrive in slice 4 and beliefs in slice 5, so the new path is not a superset of
   today's until then. Five slices behind `act.yaml leaves`.
2. **The situation `changes` list sits in the optional tail,** where its own section 2.4 says nothing the engine needs may sit
   (optional fields were written 0 or 1 time in 40). With the key on, an act would stop moving a situation's parts.
3. **Slice 1 changes much more than what an act leaves.** It drops `works`, `why`, `uses` and `stakes.hard`, puts an engine table
   in place of the undesigned D45, changes what a partial success writes, and sends the player's own words back to the narrator
   with no `works` to bound them. `validate` reads `r.stakes.hard == "beyond"` (:476), `ruling.standing` hands back stakes for a
   stand-in, `body.with_effort` rewrites them, `ruling.odds` takes `hard`. None is in the touch list by name, and a moved verdict
   could not be laid at any one change. Three hours for that commit is not credible.
4. **The vocabulary is the treadmill moved.** 7 kinds of leave, about 12 effects, 9 `how` words, 11 states, 4 belief topics, 4
   grants, a `takes` list in the reply. Each new kind is a grammar branch, a bench round, tests and lines for the owner.
5. **`state: broken` on a thing goes to a lasting row, not to the thing's own lifecycle,** against its own rule of native homes.
   `bond: follows` writes a `Companion`, whose effect on a fight's roster it says it did not trace.
6. **Inert notes have no age and no cap a character:** rows grow with places visited times 24.
7. The reader's mark is removed for every player in commit 1, outside any key. Defensible (no recording moves), but it is a
   behaviour change with no control arm.

**Claims checked and found wrong.**

- `fixture: {words: [fixture], deeper: false}`: a word puts the kind in `KIND_OF`, which builds the pattern that reads parts out
  of prose (`engine/features.py:26-30`) and `named_part`. Offers saw this and gave the kind no words. No `looks` row either.
- "`simlib.py`: Nothing": the stand-in's default act ruling is a cost with no check (`simlib.py:153`); a path where a cost must
  carry its check needs a default of its own.
- "nothing the engine needs sits in an optional tail": fault 2.

**First slice.** 15 to 20 hours. **Rollback, saves:** right; test (f) compares the state dump across a failed leave, the best
rollback test of the four. **Caps:** refuses (1.8); fault 6. **Reuse rule:** also reads what the character holds, so a kept
"you carry no rope" is asked again after a purchase: worth taking. **Several players:** sound; `open_now(e, minutes, store)` takes
no viewer. **The 50th invention:** nothing if it fits or falls to an inert note; a data row for a word; a reader hook, a bench
round and tests for an effect.

### 3.4 offers: 5

**Verdict.** The best test discipline of the four on the largest build of the four. As a first slice it is not buildable in the
time, and as a whole it is the widest closed vocabulary.

**What I checked and found right.** `travel_route` has eight callers. `targets_for` has the five callers it lists. The fixture
kind with no words leaves the prose pattern byte for byte. `Acted` extras left out when empty. The probe script is there with the
saves and the log of its run (it builds the schema and converts it with `llm/gbnf.py`); I read it and did not run it again, so its
sizes and its count of 551 candidates are the design's. The stub already carries an older ruling shape by
translation (`simlib.py:151-159`), so its way of carrying 62 old-shape tests through the flip has a precedent; it is the only
design that says how the suite survives the flip. Readers are outside the key. Test 1 (everything the grammar can write passes
the engine's check, nothing legal is missing) is the best single test proposed.

**Serious faults.**

1. **Size.** A new module (`engine/offers.py`: deal, shape, instance, check, apply), a new contract title (`ActDeal`, so the stub,
   two tools and the recordings route anew), a new data file with operators, forces, classes and fixture tables by place type,
   and in slice 1 seven operators over five forces, with `set` alone writing to four homes. 22 to 30 hours.
2. **Slice 1 has no `sway`, and no later slice schedules it.** With the key on an act can move neither a person's feelings nor a
   situation's parts. How the deal joins `decide` (body feats, stand-ins, deadly falls, waiting, kit goods) is not said.
3. **"A sixteenth operator is a data row" is overstated.** Eight of the fifteen (set, take, spend, go, promise, charge, name,
   sway) write to homes of their own in code. With 10 forces, `heard`, `grants` and `when` this is the treadmill at its widest,
   and `deed` is the sink it names itself.
4. **A kept loose thing stays `here` with `kept_by`:** still lying, still a target, still on the ground list. Only
   `objects.take` asks `lasting.released`; `objects.change`, `drop` and the old `moved` writer remove the support and leave the
   fact standing.
5. **"Every pick the grammar lets the model write is an operation whose preconditions hold" cannot be true** of a pick that names
   a need of the same answer (the need's kind is written in that answer), nor of rules across slots unless each combination is its
   own shape.
6. The flip is slice 6.

**Claims checked and found wrong.**

- "`Acted` gains `item` and `witness_line`": `witness_line` is a method of `Deed` (`engine/domain_events.py:215`).
- "Under protocol 2 the three improvised inputs of `stub_short` replay": they replay at protocol 1 (1.1).
- "a sixteenth is a data row": fault 3.

**Rollback, saves:** right. **Caps:** complete, fixtures that fade; refuses (1.8). **Reuse rule:** adequate. **Several players:**
`lasting.open_now(ws, actor_id, e)` is the cleanest reader signature of the four. **The 50th invention:** nothing if an operator
fits or it falls to `deed`; otherwise an operator row plus, more often than not, code in `apply`, a bench round and tests.

---

## 4. Side by side

| | facts | typed | offers | free |
|---|---|---|---|---|
| Who binds a later ordinary action | a model call at the walk, later at travel | engine, effects in `tags` | engine, forces in `tags` | engine, forces in `tags` |
| A loose thing a fact holds | state `hidden` (leaks) | new state `kept` | stays `here`, one hook | stays, hook in `displace` |
| Ruling fields kept from today | all but `uses` | few | most, new contract | all, stakes flattened |
| New model calls later | gate, `act_settle` | none (plan B: one) | none | `fact_bears` |
| First slice, my hours | 18 to 24 | 15 to 20 | 22 to 30 | 16 to 22 |
| Recordings in slice 1 | re-stamp | re-stamp | re-stamp | re-stamp |
| New path a superset of today in slice 1 | yes | no | no | no |
| Key removed | slice 2 | slice 6 | slice 6 | slice 8 |
| Readers outside the key | not said | yes | yes | not said |
| At a cap | refuse | refuse | refuse | let go |
| The 50th invention | nothing | row or code | row or code | nothing |

---

## 5. Ranking

1. **free**: least added, most reused, its one new check verified on held out data. Fix its flip and its cap.
2. **facts**: best plan and best code reading; take the plan, leave the gate and the `hidden` state.
3. **typed**: best custody record and invariants; too much contract change at once and a vocabulary to feed.
4. **offers**: best tests; too large, and the widest list to out-invent.

---

## 6. Worth grafting

| Idea | From | Why |
|---|---|---|
| Flip in the slice after the measure; make slice 1 a superset of today's act (`changes` required whenever a person or a situation's part is listed) | facts | The only plan that ends the second path within two slices. The others carry a key through five to seven. |
| Readers (shut way, pick-up, told lines) never behind the key; only the ask and the writer are | typed, offers | A save only goes forward. A fact made with the key on must keep binding and keep its thing reachable. |
| Object state `kept` for a loose thing a fact holds, with the two converse invariants | typed | Unseen by every `here` reader with no new code; protocol 2 cannot produce it. Facts' `hidden` leaks; offers' stays lying. |
| The hook in `objects.displace` | free | `take`, `drop`, `change` and the old `moved` writer all call it, so whatever moves a support ends the fact. |
| Every thing listed as staying must be named in the model's own sentence, else sent back with the reason | free | 11 of 14 wrong custody lists caught on the later arms (8 of 11 held out), none of 21 right ones sent back. It reads only what was written. |
| A leave shape that cannot move a tool: a thing put, apart from a mark or state with `says` | typed, offers | The custody flag still took a tool on 3 of 10 held out lines, and the check passes when the model writes the tool into its sentence. |
| The test that everything the grammar can write passes the engine's check; the bench before any game code, bars first, a fallback arm named | offers | Catches "offered what the engine drops" for every scene. Fits any per-scene grammar. |
| Old-shape test rulings carried by a translation in the stub at the flip | offers | 62 test files script the act's ruling; `simlib.py:151-159` already does this for the shape before. |
| `Acted` extras left out of the event's data when empty; the fact's ref as its `item` | offers, free | A journal row is state and three recorded inputs write one. One memory key a fact. (Name the fields so they do not shadow `Deed`'s methods.) |
| `from` on each held thing, viewer flags in STANDING, held things in the reuse key by identity, lines built fresh | facts | Doc 45 rules 3, 4 and 6; a kept ruling never reused across a changed fact or a thing no longer held. |

Smaller ones: typed's state dump compared across a failed leave; typed's reuse key reading what the character holds; offers'
fixture kind with no words; free's "no optional field" rule; facts' warning on `Need.kind`.

Not to take: facts' gate; facts' reuse of `hidden`; typed's removal of `works` and `stakes.hard` in the same step; typed's
optional `changes`; offers' fifteen operators as a first slice and its new contract title; free's reader that ends rows.

---

## 7. What the synthesis should be, through this lens

1. **Store:** the one already in the tree (free's record, typed's `kept` state). One kind, one writer, one ender, nothing in
   memory. Refs from a counter or the keyed stream, never reused.
2. **Binding by the engine alone, never behind the key:** `open_now` given a store at the ten live sites and `features.lines`;
   the pick-up through `holding.resolve` and `move`; the `displace` hook. No model call inside an ordinary handler. The engine
   learns which part is a way out from one enum chosen when the part is made, before the travel hook is built.
3. **Protocol 3, title `ActRuling`, branching on "3 or above":** keep today's fields and their wording (sense, works, needs,
   requires, stakes, fail, answer, instead, and `changes` required when people or situation parts are listed). Add `reads` first,
   `doing`, the measured `lasting` gate, `ends`, and leaves in two shapes: a thing put (code, on, at, what, shuts, secret) and a
   mark or state (on, at, what, says). No optional field. Free's sentence check behind it.
4. **Tests:** key-off fingerprints of request, grammar and reuse key; the grammar-within-check enumeration; custody invariants in
   the turn checker; the state dump across a failed leave; 1,000 acts under the caps; a second character in each.
5. **The key:** one, in data, off. Flip in the slice after the measure with the stub translation, `stub_short` recorded again
   from input 27, the purity exemptions dropped. Build travel sides, speech, time and creatures after the flip, on one path.
6. **For the owner before building:** cap against property (1.8); witnesses' memory (a 2026-11-23 decision reversed by all
   four); what becomes of the road trial's relief shape at the flip (1.5).
7. **Plan 15 to 20 hours for the first slice.**

---

## 8. Worth remembering (new facts, with where each was learned)

- The three kept recordings hold no `act_ruling_protocol`; a replay runs them at protocol 1. Read in each `meta.json` and
  `tools/rerun.py:58-71`.
- `Deed.witness_line`, `Deed.victim_line` and `Acted.text` are methods. `engine/domain_events.py:211-217, 600`.
- `engine/markers.py:169, 183` read hidden things, and `markers.reading` runs for every act (`engine/act.py:831`). The object
  lifecycle has no `carried` to `hidden` move today, which is why the old chain refuses hiding a carried thing (`:626-627`).
- `holding.move` at HEAD treats only `hand` and `pack` as the actor's own (`:555`); `hand` means loose things carried (`:163-165`).
- `stub_party`'s one audit (input 9) is raised by `unmatched_verb:give`, so dropping the audit for a lone `other` moves
  `stub_short` only. Read in its `calls.jsonl`.
- Later bench arms v3 to v5 stand in `scratchpad/pod/o2_*.jsonl`; their marks are in section 2. Counted from the files.
- Free's sentence check, run with `holding.resolve` over those arms: 11 of 14 wrong lists sent back, 0 of 21 right ones.
- GOALS.md holds "technical limits must never become fictional restrictions" (2026-11-08), which bears on every cap.
- The working tree is not HEAD in ten files: an f1001 store is being built (kind `fact`, object state `kept`, reason `put_by`,
  `engine/lasting.py`). Seen in `git status` and `git diff`.
- A full suite here is 1,564 s, 997 of 999 (`phone_lan_c140` and `server_522` fail). `scratchpad/suite_baseline.txt`.

## 9. Not checked

- Nothing was run on a model by me, and no test of the repository was run.
- The speech slices' code (`npc/life.py apply_answer`, `on_talk`, `on_give`, `on_buy`), `engine/presence.py` beyond its outline,
  `engine/pulse.py move_npc`, the fight's code, `tools/turn_purse.py`, `engine/truth.py` beyond the two ranges cited by the designs.
- Whether a re-stamp shows "calls whose request differs: 0" after these data edits: not run by me. While I was reading, the build
  in progress re-stamped the three recordings for its own data edits, and `git diff --stat` shows only `meta.json` changed in each
  (six lines) beside the fight fixtures. That is what all four designs predict for a first slice with the key off.
- Grammar compile time on the server for any of the four schemas.
- GOALS.md and doc 72 beyond the lines searched; the owner's decisions are as the designs quote them.

## Changes

2026-12-21 19:58 -0800 | claude fable 5.2 | first writing: the engineering judge's reading of the four designs, against HEAD 51223b4, the recordings and the bench arms v0 to v5
