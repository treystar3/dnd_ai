# Judge "history": the four designs against the record and the owner's rulings

Written 2026-12-22 by a judging subagent (claude fable 5.2). Lens: THE HISTORY AND THE OWNER. Read-only in the repository
(`/home/user/dnd_ai`, HEAD `51223b4`); `git status --short` was the same before and after my two scratch scripts
(`session-scratch/judge_history_work/named_check.py`, `named_check2.py`, run at 03:42 UTC with bytecode
off). The recordings' `meta.json` and the fight fixtures changed in the working tree at 03:55 to 03:57 UTC: another process of
this session, not this judge.

Read in full: the brief; `facts.md`, `typed.md`, `offers.md`, `free.md`; the surveys `history.md`, `gm.md`, `plan72.md`; `GOALS.md`;
the fact check of the history survey to its 3.6. Marks: `[code]` I opened the lines at this checkout. `[bench]` counted by me from
`scratchpad/pod/*.jsonl`. `[base]` this session's live baseline, `scratchpad/runs/base1` (14 staged lines, the real model, the real
turn). `[record]` a survey or a design document says so. A score here is one reader's opinion: the record says such scores did not
predict play (91 to 98, then 0 of 24), so section 5 names the cheap run that would overturn each.

## 0. What I checked that the designs did not have

1. **The bench went on after the brief.** Besides `out_v0.jsonl` (the 40 lines every design cites) there are `out_v1`, `out_v2`
   and `o2_v2` to `o2_v5` in two sets: A (57 lines, the inn the instructions were tuned on) and B (30 fresh lines, a market).
   At v5 `[bench]`: doing or asking 13 of 13 and 15 of 15; nothing left when nothing lasts 26 of 26 and 13 of 13; right target 14 of
   14 and 10 of 10; blocks 10 of 10 and 5 of 5. Two things do not carry to the fresh set: a thing of the character's wrongly
   listed as left (right on 15 of 16 on A, 7 of 10 on B) and ending the right fact (8 of 8 on A, 3 of 5 on B: "I dig my purse
   back up" and "I bring up my ring" left the fact standing).
2. **The live baseline** `[base]`: of 14 staged act lines, 7 reached `act_ruling` (A01, A09, A11, B01, B09, G01, G08). A02, the
   owner's own control ("I lean my quarterstaff beside the doors"), was read as `drop` and refused "You aren't carrying that"
   because the staff is worn. C01, D01 and F02 were read as talk, E01 as a pick up and a talk, I06 as a look. First faults by
   the run's own two judges: no home 6 (both), reading or routing 2 or 3, staging 2, ruling 1 or 2, prose 1, recall 1. Of 28
   verdicts, 0 pass.
3. **The working tree already holds the common core** (uncommitted `engine/lasting.py`, custody routes in `engine/holding.py`,
   `data/rules/lasting.yaml` with `enabled: false`, three `lasting_*_1001_test.py`): the store every design shares, in the
   "free" design's shape. Nothing in play calls it yet.

## 1. The judgment in one page

| Rank | Design | Score (0 to 10, this lens) | In a line |
|---|---|---|---|
| 1 | free | 7 | The only one that names the record's own rule (no model call in front of an ordinary action; a narrow question only after the commit) and stands on the shape that has been run. Its flip is last of eight slices |
| 2 | offers | 6 | The best process (the bench before any game code, legality held in the grammar) and the most engine infrastructure, on a grammar nobody has run. Fifteen operators asked of a ruling that worsens when more is asked |
| 3 | typed | 5 | The soundest binding (no model anywhere after the act; the engine's own tables), in the largest plan, with three reversals it does not name and five slices behind an off switch |
| 4 | facts | 4 | The smallest and the only one that flips at its second slice, but its core binding is trial 62's failed judge again: "the verdict is the pass" on an ordinary walk |

No design can be scored above 7 here, because all four share the faults of section 2.

## 2. What all four share (counted once)

**Shared strengths.**
- Each is, at its core, the owner's ruling of 2026-12-03 built at last: the ruling names the change, the engine checks it and
  "keeps a lasting fact that records what sustains it and how it ends. No question is asked for an ordinary act"
  (`docs/design/72_engine_plan.md:3749-3754` `[code]`).
- Custody goes through B3's mover, which has no caller in play today (`git grep` for `holding.move(`, `bind(`, `reach(`,
  `resolve(` outside `engine/holding.py` finds none `[code]`). A layer gets its first caller.
- None is a strict front door: nothing compares the answer with the player's words. c201's two word lists and the fixed line go.
- A fact comes only from a ruling that stood; the reader's unruled mark goes (`scenes/world.py:4138-4139` `[code]`; the three
  kept recordings hold no mark: I counted 0 in 47 recorded readings).

**Shared faults.**
- **S1. After the first slice the owner sees nothing.** Every key ships off (`standing: false`, `leaves: false`, `protocol: 2`,
  `enabled: false`) and the owner plays on main. The record's count of switched-off paths is 18 in data and 25 in the
  environment, and "Every key is a path kept alive until its decision" `[record: history.md C7]`.
- **S2. Half the lines never arrive.** 7 of 14 `[base]`. The owner's two-line test is slide against lean, and the lean dies in
  `on_drop`. No first slice here touches that. By typed's own bar ("if fewer than two thirds of the act lines reach the ruling,
  the next hour belongs to reading") the baseline already says where the next hour belongs.
- **S3. Deleting the unsettled gate reopens doc 46's largest class** ("The story says it happened; the engine says it did not",
  15 lines, `docs/design/46_blind_play_faults.md:27-31` `[code]`). A yes that writes nothing is now "told as done". On the fresh
  set the model said yes to taking a purse back and left the fact standing twice in five `[bench: B24, B29]`. Only offers gives
  the class a bar of its own (under-picking, 9 of 10), and that on the bench, not in play.
- **S4. The bench's lines are in the instructions.** facts's and free's example sentence is case A1's own answer ("A quarterstaff
  is jammed through both door handles, holding the doors shut.") and their custody examples are A1 and A4; typed's and offers's
  examples are the same cases in other words (the loose floorboard, A.P., a bar through handles, a wedge under a door). Numbers
  on those lines are not evidence; set B is, and it has now been run four times too. The owner's rule: a prompt line for one
  situation is a patch,
  and a fix is tested "on a case other than the one that found it" (`GOALS.md:111-115, 131-132`). D27 also says the owner sets
  the bars "before anything is measured" (`72_engine_plan.md:3883`); measuring has begun.
- **S5. Code is written for reversals the owner has not read.** CLAUDE.md: "The answer stands, and nothing is built against it,
  until the owner approves the change." Behind a key that ships off, play is unchanged, so the letter of D24 holds; but each
  first slice carries code whose only purpose is a reversal (`GOALS.md:159` in free's and offers's, D28 in all). The brief's
  grant covers naming a reversal with its evidence; it does not say the owner has read these. typed alone writes "the owner's
  yes first" beside one.
- **S6. A required `needs` conjures.** With `needs` required the model wrote one on 25 of 30 fresh lines, mostly things already
  listed ("chalk ... where: i4", "handcart ... where: o1") `[bench: o2_v2_B]`; rewording brought it to 27 to 29 of 30 clean.
  Live, the same habit made a second quarterstaff, a second purse and a server in an empty room `[base: A01, B01, A09]`. All
  four make `needs` required. facts refuses to make a need that is one of the character's own things; typed takes things out
  of `needs` and refuses `new` for coin, gear and kit goods; free and offers have no guard.
- **S7. A model writes "what this person now holds".** The record has a false promise saved because the word appeared, and an
  oath asked about that became a second oath `[record: history.md section 3; gm.md R6]`. A promise the player never made, later
  "broken" with trust lost, is the wrong act that "hurts more than no act". Only offers states a bar for plain talk.

## 3. Each design

### 3.1 free: 7

**Which attempt it most resembles.** Doc 65's recommendation that was never built ("the general hold store ... typed in
everything a rule reads and free only in its label") joined to doc 72's one reusable idea (a fact worked out from where its
support is), with trial 62's narrow check moved behind the commit. **Does it repeat the cause?** For ordinary actions, no: it
rejects a model call before a handler with the record's own numbers (0 of 24, 0 of 109, 5 of 5 trips), and `fact_bears` "can
never refuse an action". For improvised acts the judge of "this attempt acts on this fact" is still the wide ruling's `ends`
(3 of 5 on fresh lines). For a fact with no force it is T0's mark again (words shown to models), which it says itself.

| Owner's ruling | free |
|---|---|
| 2026-12-03, a lasting fact with what sustains it and how it ends; no question | Follows. "How long" is a class the model picks (`lasts`) and "how hard" stays the model's: against "from its own tables", not named |
| The acceptance line "putting a thing where it is in reach needs no roll" | Follows (`plain_placing_rolls: false`) |
| f609, `GOALS.md:186`: the narrator told that success and nothing beyond | Restored, bounded |
| Doc 46 class A's cause (the whole typed line sent to the narrator) | Avoided: alone of the four it keeps the words withheld and sends `reads` |
| 2026-12-06, a player's "Can I" goes through the #help pipeline (`docs/measure/owner_key_check/answers.md:14-20`) | Follows by S3; alone of the four |
| f386, never shut in by your own bar (`engine/pulse.py:99-101`) | Named and kept |
| `GOALS.md:159` witnesses, not taken | Reversed in S1, named. Evidence the owner can read: `docs/design/42_the_playable_hour.md:1027-1028` |
| `GOALS.md:225` a promise is a claim | Amended in S4, named. Needs S7's count before the owner could accept it |
| `GOALS.md:162` read once | Amended in words, named, as doc 65 asked |
| D20, a keeper is safe from age and the cap | Half reversed, not named: at the cap "the oldest holding fact is let go" and its things take the ordinary fade |
| `GOALS.md:233`, "the engine rules on it from what is already true" | Pulled against by `grants` (a reply decides a room exists); said as a weak point, not listed as a reversal |
| D30 | The switch lives until S8, the last slice |

**Infrastructure over patches?** Yes for binding: five choke points that exist, forces defined as "the questions the engine's own
handlers ask", custody binding by absence, one home each. At the model's side its cure for wrong custody is an instruction plus
a word test. **Finishable?** S1 is the largest first slice of the four (store, custody, protocol 3, the shut reader, pick up,
witness rows, the narrator's block, three doors, bench and runner in "about ten hours"). S1 and S2 are likely; S8 is not on the
record's pace. **What the owner sees after S1, key on:** the staff really leaves the hand and bars the doors; a second character
is refused with the fact's own sentence; taking the staff opens them; the people present remember it after a reload; a question
is answered as a question; no "could not be settled". Not the lean as the reader reads it, and nothing with the key off.

**Serious faults.**
1. The flip is S8: seven slices on an off switch (D30; C7).
2. The cap lets go of a holding fact. The store in the working tree keeps let go coin on record (`lasting.yaml loose_coin`), but
   a let go thing takes "the ordinary fade" (three days on the ground, thirty for a loose thing): a player's kept thing deleted
   by a cap. The other three refuse the new act instead, which is a technical limit told as fiction; neither is free.
3. `stops: shuts` is not held to parts. On a person, a loose thing or `here` it has no reader in S1: an effect written where no
   rule reads it (C6). typed and offers hold the effect to the holder's kind.
4. No `goes` in S1. A ruled "I squeeze past the tipped cart" (cost, the fact left standing: right twice on the fresh set
   `[bench: B22]`) is told as done and the character has not moved; the next walk is refused.
5. Its `needs` paragraph invites parts of the place ("a door, a table, a beam, a floorboard"), the opposite of the wording that
   cured S6 on the bench.
6. A thing of the place moved by an act is words unless the model lists it under `stays`. On the fresh set the mule "tied to
   the stone well instead of the wall ring" and the tipped handcart were sentences holding nothing `[bench: B9, B5]`, so the
   sentence and the engine's own record of where the thing is can part. (The bench's schema could list only the character's
   own things, so this shows the need; whether the model fills free's wider `stays` is unmeasured.)

**Claims I checked.** Right, exactly: its sentence test (2.6) catches the six wrong lists of v0, passes four of five right ones
and sends back A4 (my script reproduces every row); "a leave on top of 8 of the 9 rulings that ended a fact"; the mark count;
every file and line I opened (`travel_route:5681-5699`, `displace`, `walking`, `PROMISE_ASK`). A limit it could not know: on the
later arms the same test caught 12 of 15 wrong lists and sent back none of 28 right ones, and all three misses are on the fresh
set, where the model's sentence names the tool ("a note written in chalk and tied with twine"). On a final mismatch it makes the
act wait; it should drop the custody and keep the act.

### 3.2 offers: 6

**Which attempt it most resembles.** Doc 39's one reader (approved 2026-11-22, no line built) and doc 65's offer list, with
c205's prepared offers (4 of 4 payouts right) as its one live precedent. The nearest failure is the action contract (c208,
c209): a typed vocabulary with a registry behind it. **Does it repeat the cause?** No: that door refused everything for want of
a verbatim span and a full account of the line; here nothing is copied, and a line no operator fits falls to `deed` or is told
as done. What it risks instead is T4 and doc 19 (one field added to the wide ruling moved 16 and 14 of 99 verdicts): it adds
fifteen operator lines and `when`, unmeasured. Its `deed` is the fight's "distract" fallback, as it says.

| Owner's ruling | offers |
|---|---|
| 2026-12-03 ruling; the engine sets how hard | Mostly follows: the operator's row decides whether a pick rolls. But `fix` rolls "when the ruling says cost with a check", and the model said cost on the staff line at v0 and a fair dexterity check live `[bench A1; base A01]` |
| D24, placing held back until a safeguard | "Kept": the bench comes before any player. The most faithful reading of the four |
| `GOALS.md:164`, not a second model call; the owner's blind read | Follows best: `heard` after the speech, `grants` from options the engine built, the owner's blind read in the bar |
| `GOALS.md:233`, bounded growth that fades | Follows: fixtures by place type, capped, gone after 30 idle days |
| D46, D20 | Kept; D20 bounded by a refusal |
| f609, `GOALS.md:186` | Reversed, named: `works` is gone and the narrator is told `reads` and the player's words |
| `GOALS.md:159`, `:225`, D9 and D26, D28, the audit, "towns grow no parts" | Reversed or amended, each named: the fullest list of the four |
| Doc 46 class A's cause | Repeated, not named: the typed line goes back to the narrator |
| 2026-12-06, "Can I" | Not addressed: an asked line is told by the narrator, in the story |
| D17 and D42, the player names the other way | Not followed as written ("refuses the walk unless another stands open") |
| D30 | The switch lives until slice 6, after fights |

**Infrastructure over patches?** The most, in the owner's sense: one table of operators, a force with exactly one reader, a
startup check that refuses a force with no reader, a slot for each role in place of a prompt line. **Finishable?** Slice 0 is two
hours and can end the design before any code, which is the right order. After it this is the second largest plan (a new
`engine/offers.py`, fixture tables, the keeper answering back, the reply, fights with the deal). **What the owner sees:** after
slice 0, a bench report and no change in play. After slice 1, key on: as free, with a `deed` kept for what fits no operator.

**Serious faults.**
1. Not one answer in its own grammar exists. Every number it leans on was measured "on a neighbouring schema".
2. The flip is slice 6.
3. Its three ways to stop a way do not hold the fresh set's first obstacle. A tipped handcart is `shut` (nobody passes) or
   `across` ("who knows of it passes freely"); the ruling's own answer was a cost on dexterity to squeeze past `[bench: B22]`.
4. If the slot bar is missed its fallback is two calls for every improvised act; doc 19's two calls "as play would make them"
   missed all three gate conditions.
5. Past the fixture table a need is refused "in the world's voice" and every pick on it is dropped. With S6 the table fills from
   needless needs.

**Claims I checked.** Right: `holding.move`, `reach`, `bind`, `resolve` have no caller outside their module; today's five routes
hold no worn item (`engine/holding.py:25-26`); `reply_contract` is made per call (`llm/contracts.py:2484`); `move_npc:913`; the
shut readers on shipped paths. Loose: "72 files name `act_ruling`" is 62, and 72 with `ActRuling`; "11 name the unsettled line"
I could not reproduce (3 files hold the line's words, 21 the word). No wrong claim about the code.

### 3.3 typed: 5

**Which attempt it most resembles.** Doc 67 (a judge that names what an act leaves, one store of effects with tags that block
families of rule, `blocked()` asked in every check) reduced to today's code, plus doc 72's stage 4a. It quotes doc 67's startup
rule. **Does it repeat the cause?** Doc 67 was "a sound direction, but not yet a guide anyone could build from". typed can be
built, but it repeats the shape of that failure and of the Codex line: seven slices, seven kinds each owed a bench, and the old
path alive until slice 6. The treadmill (C3) is moved to effects, as it says, and still shows inside 30 fresh lines: a name
given with no bond ("its name is Thunder") and a thing used up have no kind and fall to the inert note `[bench: B10, B3]`. It
also repeats c181 in small: the reader's mark is "removed at once" for every player while its replacement ships off.

| Owner's ruling | typed |
|---|---|
| 2026-12-03 ruling; "sets how hard and how long from its own tables" | Follows most fully of the four: `stakes.hard` gone, `lasting.yaml rolled`, a plain put never rolled, `break` on strength at hard |
| D25, a bar that names no keeper | Answered by the grammar: `shut` exists only as the `keeps` of a `put`. The neatest single answer in the four |
| D41, D45, D46, D17 and D42, D16 | Supplied, kept or left as the owner left them, each named |
| D34, no new features on handlers due to move | The only design to name the exception it needs (the pick up branch) |
| `GOALS.md:159` witnesses | Reversed, with "the owner's yes first": the only one sequenced as CLAUDE.md asks |
| The engine decides | Kept best: no model call anywhere in its binding |
| f609, `GOALS.md:186`: "never 'show it done'" | Reversed and not named: `works` is removed and the stand in is "It is done as they say." |
| Pillar 1, "what the player does leaves marks" | The mark write goes for every player in commit 1, key off. Said in its 6.1; absent from its list of what waits on the owner |
| `GOALS.md:202`, an ability stays the reliable route | Not named: an improvised act now writes a `Companion`, which `engine/taming.py` gives a companion class; "whether a pet ... disturbs a fight's roster I did not trace" |
| `GOALS.md:164`, and the blind read that closed decide then speak (6 of 18) | Pulled against: `takes` is emitted first, before `speech`: deciding then speaking inside one call |
| Doc 46 class A's cause; 2026-12-06 "Can I" | The typed line goes back to the narrator; an asked line is answered in the world |
| D30 | The switch lives until slice 6 |

**Infrastructure over patches?** Yes: consumers read effects and never causes, the put and state split makes a carving unable to
move a thing, legality by the holder's kind, two converse invariants. **Finishable?** Least likely with free's tail: by its own
table about ten parts of its schema are unmeasured. Slice 1 alone is sound. **What the owner sees after slice 1:** key off, one
thing only, and it is a loss (no more "Remembered here" from the reader). Key on: the staff, the lean if read as an act, a
blocked way, a carving, each refused or allowed by an engine line with no model; no coin.

**Serious faults.**
1. Three unnamed reversals (f609, the marks, the companion) and `takes` before speech.
2. Five slices behind the switch; its 8.2 says the bench runs "before any engine code is merged" and its commit order puts it sixth.
3. `follows` "is allowed on a harmless animal": the dog is a loose thing, and nothing says how the engine knows a thing is a
   harmless animal without a list of names (D46).
4. `shut` and `blocked` both stop a walk outright; getting past at a cost needs `put: self` (slice 4).
5. `how` (nine words) binds nothing and is one more enum on a ruling that degrades with each.

**Claims I checked.** Right: `act.py:890-893` keeps the ruling before the unsettled gate; `"...is barred now"`
(`features.py:200-202`); `turn_items.py` already counts a carrier's cargo; `op.move_origin` at `world.py:1852`; ten live callers
of `open_now`; 62 tests; `cast_lines` carries companions. **Wrong:** 4.3 says the model "left standing facts alone 8 of 9 times
[bench: S2 to S5]". In S2 the answer's `ends` holds `k1` and it writes the bar again with the wrong thing's code; S2 is scored on
`sense` alone, and the 8 of 9 does not include it. Also only one row of 6.1 is marked "at once", where the text says two.

### 3.4 facts: 4

**Which attempt it most resembles.** Trial 62 (a short text the model proposes, on a holder, with a few typed weights, ended
when an attempt is judged to act on it) and, for everything outside its six interfaces, T0's mark. **Does it repeat the cause?**
Yes, at its centre. Trial 62's lesson: "The store was never the weak point. The weak point is who judges that this attempt acts
on this fact." facts opens with the same sentence as its own weak point ("the store is exact; the judge is not") and then makes
that judge the binding: at a walk or a journey where a blocking fact stands, `act_ruling` is asked and "the verdict is the
pass". Review 26 turned down the model in the loop of the engine's own actions for a reason that applies here: "it gives up
'the engine decides'" (`docs/design/26_approach_review.md:136` `[code]`). The owner's ruling for this very case, as doc 72
records it, is "approach the barred face, be refused" (`72_engine_plan.md:3770-3771` `[code]`): a bar that refuses only while
a 12B says no to each new wording is not that.

| Owner's ruling | facts |
|---|---|
| 2026-12-03 ruling | Follows for what sustains and what ends; "how hard" stays the model's (named: "D45 is not designed here") |
| D30 | Best of the four: one slice behind the key, the flip and the deletion in the next, "nothing else may be built on the off path" |
| f609 | Restored |
| D46, D20 (bounded by the maker's 24), the reuse rule, the kit, the claims fence | Kept |
| `GOALS.md:116-117`, the engine decides | Reversed for a native walk, and not listed in its 6.2 |
| "Putting a thing where it is in reach needs no roll" (the acceptance line; D47 open) | Not followed: "A cost is a fair ruling too; it is then rolled, and a failure leaves the staff in the hand" |
| 2026-12-06 "Can I" | Not followed: the answer is told in the story and a minute passes |
| "No regex or word list decides meaning" | For a promise, `act_settle` is asked only when the reply's `they_promised` is filled, and that field is asked only when a word list fires (`engine/brief.py:89-93`); said under C01, not in 6.2 |
| Doc 46 class A's cause | Repeated: the typed line goes back to the narrator |
| `GOALS.md:159` (slice 3), `:225` (slice 5), D24, D28 | Reversed or amended, named |

**Infrastructure over patches?** For the store, yes. For meaning, no: what a fact means is left to a fresh model judgment each
time, which is "more rules to give the narrator" in another form. **Finishable?** The most finishable: the smallest vocabulary
and a flip at slice 2, which fits the record's attention span. **What the owner sees after slice 1, key on:** staff, rope, purse
(coin is in its first slice, alone of the four) and carving honored with exact custody; improvised turns about a second shorter;
a dungeon master's answer, and a two second wait, whenever anyone walks at a barred door. And sometimes the staff line rolled
and failed.

**Serious faults.**
1. The gate, as above. Nobody has run a gate request. At v0 the two lines shaped like one were both wrong: pushing the barred
   doors was ruled a cost that ends the bar, and stepping over the rope ended the rope `[bench: S2, S11]`. On later arms, after an
   instruction was added, three such lines were right in both runs `[bench: B22, B23, B30]`: on the improvised path, not at a gate.
2. `blocks` is one word for "stops or hinders", so the engine cannot decide a pass. Yet eight other callers of `open_now` refuse
   outright on it: a rope at ankle height shuts a search or a posted companion while the walk is judged. That is f386's fault
   ("shut out of the guild house for twenty turns by its own leaning on a wall") by a new road.
3. At a place's edge the gate shows "every blocking fact at the place left and at the place entered, whatever it is on", since
   "nothing in the engine knows these doors are the way in": a wedged cellar door costs a model call on every way out.
4. A kept no at a gate comes back for the same words (the reuse rule), so a wrong no is sticky.
5. The plain fact's life is 90 days of "real, and still so" in every request for a sentence nobody checked.

**Claims I checked.** Right: the restartable operation does allow the gate (`engine/asked.py`, `budget.yaml:38`,
`rule_on_sought` at `world.py:7358-7365`); the pulse comment; `LYING`; `transition` clears the owner; one `find_entities` call
without a kind; `last_social` lost at a close (`engine/actor.py:247`); `purse.without` has no caller; its bench counts (5 of 8,
7 of 7). **Overstated:** 4.2 rests the gate on "S1 to S16: the right fact ended 7 of 7, standing facts kept 8 of 9". The two gate
shaped lines are the two that went wrong, and S2 was not scored for keeping the fact. Its 8.2 admits both; its 4.2 does not.
Trivial: "`stakes` written in 0 of 40" is once, empty.

## 4. Worth grafting

| # | Idea | From | Why, by this lens |
|---|---|---|---|
| 1 | No model call before an ordinary action; a force is "a question the engine's own handlers ask"; a narrow question only after a commit, able to end a fact and never to refuse | free | The record's firmest rule: checks that read the committed change kept fulfillment; every judge in front lost it |
| 2 | Flip at the second slice and delete the predecessor in that feature; nothing else built on the off path | facts | D30 and C7. The record finishes two slices of a plan, rarely eight |
| 3 | The bench before any game code, the owner's bars first, a fallback named beforehand | offers | C8: "f623 was wired first and measured after, and had to come out" |
| 4 | Every answer the grammar allows is one the engine accepts, proved by a test that instantiates them all | offers | T3: a grammar that offered what the engine dropped made 7, 7 and 11 false refusals |
| 5 | The engine's table says whether an act rolls and how hard; a plain put never rolls; a partial puts the thing and keeps nothing shut; `shut` only as what a put keeps | typed | The owner's ruling of 2026-12-03 and D25, D45, D47 answered by structure |
| 6 | A thing put anywhere is held by the fact, the place's things included; an effect is legal only on a holder that has a reader | typed, offers | C6. The mule and the handcart of the fresh set were sentences beside a record that said otherwise |
| 7 | A slot for each role: the tool is not the thing left; a need can be named and used in the same answer; a need that is already listed is not made | offers, facts | Infrastructure where the bench used prompt lines: custody is 7 of 10 on fresh lines after six rewordings |
| 8 | The typed line stays withheld from the narrator; `reads` carries the deed; a player's "Can I" goes to #help | free | Doc 46 class A's named cause; the owner's ruling of 2026-12-06 |
| 9 | The reply's side fields after the speech, a person's grant chosen from options the engine built, plain talk and the owner's blind read in the bar | offers | `GOALS.md:164`, `:233`; S7 |
| 10 | Measure each case twice, everything live and with the reading supplied, and count the lines that reach the ruling before more engine work | free, typed, offers | 7 of 14 today. T13: the loss is not where the design is |

Also worth keeping: coin custody in the first slice and "the engine's line always says what a fact holds" (facts); the residue
rule as a rule about records (facts); the keeper of a place who takes down what bars their door (offers); "the owner's yes
first" before witness memory and the named D34 exception (typed); the sentence test, failing safe (free).

## 5. What the synthesis should be, through this lens

1. **Keep the shape that has been run:** one ruling says what an act leaves and ends, a free sentence for the telling, exact
   custody, and a handful of engine read forces (free's skeleton, which the working tree already follows). Do not adopt seven
   kinds or fifteen operators on paper: take their structure only where the fresh set shows a prompt line failing (graft 6, 7).
2. **Bind ordinary actions by the engine alone.** Drop facts's gate. A sealed way is an engine fact, as the owner's "approach
   the barred face, be refused" requires. Getting past an obstacle at a cost belongs to the improvised path, which needs
   `goes` early, or it is told as done with nobody moved.
3. **One slice behind the key, then flip** (graft 2), with the bars put to the owner before the measuring run (D27) and scored
   only on lines the instructions were not written from: the 101 acceptance cases, written before the designs, and a third
   set written blind. Run the 99 line corpus under the new shape before any flip (doc 19).
4. **Put a door in the first slice.** A handler that refuses for want of a record ("You aren't carrying that", the worn staff)
   hands the step to the ruling, or `drop` learns worn gear through the mover. Otherwise the owner's own control still fails.
5. **Count the class that the unsettled gate was hiding:** in every live run, yes told as done with state unchanged, and facts
   that a taking back failed to end. And count promises recorded on plain talk before `GOALS.md:225` is put to the owner.
6. **Name every reversal and wait.** f609's row, the reader's marks, witnesses, promises, D24, D28: each to the owner by name
   with its evidence before code is merged against it. typed's sequencing is the model.

**What would overturn this ranking, cheaply.** offers's slice 0 (60 lines, two minutes): if its operators hold custody on fresh
lines where the sentence shape holds 7 of 10, offers moves first. facts's S1 to S16 recast as gate requests with eight lines by
the maker: if the maker is never refused and no bar is ended by a push, its gate is safer than the record suggests. free's
runner in two arms: if the supplied reading passes 9 of 12 and the live arm far fewer, the next slice is the door, not S2.

## 6. Limits of this judgment

- I ran no model and no suite. Every `[bench]` and `[base]` figure is the main session's run, counted by me from its files.
- The later bench arms use the main session's own schema (`lasting`, `own_things`, `standing`), which is none of the four
  designs exactly; I use them as evidence about the sentence shape and about what does not carry to fresh lines.
- I did not open docs 62, 65, 67 or 70; what I say of them is from the surveys. Of doc 72 I opened the decision register
  (3745-3769, 3814-3904) and the lines the designs cite. The thought log and the evidence folder are not on this machine.
- Nothing here rests on stored memory beyond the owner's wording of the goal, which the brief also holds.

## Worth remembering, for the main session to decide (where each was learned)

1. Live, 7 of 14 staged acceptance lines reach `act_ruling`, and the owner's control (the lean) is read as `drop` and refused
   because the staff is worn. Learned from `scratchpad/runs/base1/*/calls.jsonl` and `judged.json`.
2. On fresh lines the sentence shape holds everything but two things: whose thing is left (7 of 10) and ending a fact by taking
   back (3 of 5). Learned by counting `scratchpad/pod/o2_v5_B_s4.jsonl`.
3. A required `needs` field is filled needlessly on 25 of 30 fresh lines until its wording forbids listed things and parts of
   the place. Learned by counting `scratchpad/pod/o2_v2_B.jsonl` against `o2_v3_B.jsonl`.
4. The reader's mark is written only where no ruling judged the line (`engine/act.py:774` sets the flag that
   `scenes/world.py:4138` skips on), and no kept recording carries one. Learned by reading both and searching the recordings.
5. `engine/pulse.py:99-117` holds two lessons in comments that any shut way must keep: never shut out by your own bar (f386),
   and a closure never shuts in whoever is already there (f390). Learned by reading the file.

## Changes

2026-12-22 04:02 +0000 | claude fable 5.2 | first writing: the history and owner judgment of the four designs, for the synthesis
