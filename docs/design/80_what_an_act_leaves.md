# 80. What an act leaves: honoring and remembering any unanticipated action

Written 2026-12-22 by Claude (the main session, at the owner's request of that day). State: **proposal, part built behind a key
that ships off.** Nothing here is on `main`. The evidence is in `docs/design/80_what_an_act_leaves/` (section 9).

The owner's task, in the owner's words: "The hardest part of developing meravia has been implementing an architecture that can
handle unintended inputs from players and have the game honor and remember it ... see if you can find an answer to this problem.
You have creative freedom over how to go about this and can go back on any previous decision if you feel it is in the benefit of
the project to do so." And what solved means: "a system that can take in any unanticipated action by a player and the game can
handle it reliably. Solving this problem outright is the goal but will likely need more than one session."

Words used here. An **unintended input** is a typed line the engine has no purpose-built handler, kind or data row for. To
**honor** it is to understand it, rule on it like a dungeon master, and make real engine state of what was done, with the page
agreeing. To **remember** it is for that state to bind later turns, other characters, the narrator and a save and load.

---

## 0. The answer on one page

1. **The measured problem.** Today's game, on the real model, was played through 45 scripted unintended inputs with later
   probes, and two judges scored each one: 3 of 90 judgments a pass, 35 partial, 52 fail. Honored in 17, remembered in 7. The
   first fault was that the result had **no home in engine state** in 32, and that the line was misread or misrouted before
   any ruling in 42: the staff slid through the door handles
   stays in the hand while a second staff is conjured, the purse hidden under a floorboard never leaves the belt and the page
   then invents its contents, the stray dog adopted as Biscuit is "Who is Biscuit?" after a reload (section 1).
2. **Why every earlier answer failed** (section 2). Typed effects were added one family at a time and players out-invent a list.
   Front doors that demanded exact structure refused honest lines (0 of 24, 0 of 109). Checks put in front of the ordinary path
   lost more honest actions than they saved. And the one general path there is (the act's ruling) may only write 30 change
   words; whatever fits none of them ends "Your action could not be settled", while the ruling's own sentence of what happened
   is thrown away.
3. **The answer.** What a dungeon master allows ends in one of three ways: nothing lasting (it is told as done), a sentence that
   is now true of the world, or an engine record changing hands. So:
   - the act's one ruling says, in the same call, what the act **leaves** lastingly true and which standing facts it **ends**;
   - each left sentence is kept as a **standing fact** on the thing, part, person or place it is true of. The sentence is free.
     All a rule ever reads of it is closed and small: which of the character's own things it holds (moved by their own identity,
     so custody is exact and taking the thing back ends the fact), whether it shuts what it is on, whether it is secret, a name
     it gives;
   - what stands is shown to every later call that decides or tells (the next ruling, the narrator, the reader, people who
     speak), and it binds every later ordinary action at a few choke points the engine already has.
   The closed part is not a list of things players may cause. It is the list of questions the engine's own handlers can ask
   (may I pass, where is this thing, who can see it). That list is finite; invention goes in the sentence.
4. **It was measured before it was built.** The interface was iterated eight times on the real model through the game's own
   gateway and grammar. On a scene it had never been tuned on: the verdict right 21 of 22, the fact on the right thing 5 of 5,
   the character's own thing left there 4 of 5, what shuts told from what does not 7 of 7 (the slide through the handles against
   the lean beside the doors), the right standing fact ended 6 of 6, nothing left when nothing lasts 9 of 10; 116 of 122 marks,
   at about 2 seconds a ruling on a 4090 (section 4). The doc 72 plan calls exactly these judgments "unmeasured" and "not
   designed" (its stage 4b).
5. **What is built** is in section 6, with what the live acceptance run shows of it. **What it cannot do** is in section 7.
6. **What it asks of the owner** is in section 8: the decisions it goes back on, each with its evidence, and the new lines a
   player would read.

---

## 1. What was measured first

The runner (`tools/unintended_run.py`, f1000) plays each scenario of `data/replay/unintended.yaml` through the real turn in a
scratch campaign: the act, then probes that test remembering (a later line, a second character, a close and reopen). The lines
come from the play records, the owner's own examples (the staff through the door handles, the wings) and the twelve fresh cases
frozen on 2026-12-01. Two judges score each record apart, from the page shown and the engine state.

First run, 14 scenarios, `main` at 51223b4, Gemma 4 12B on a rented RTX 4090:

| | yes | partly | no |
|---|---|---|---|
| honored (28 judgments) | 7 | 5 | 16 |
| remembered | 3 | 8 | 16 (1 not tested) |
| the page agreed with the state | 10 | | 18 |
| verdict | 0 pass | 10 partial | 18 fail |

First fault, by judgment: no home in state 12; reading 4; the script's own staging 4; ruling 3; prose 2; recall 2; routing 1.

The script was then grown to 45 scenarios (two staging faults mended, 31 added from the candidate list) and run again on the
same checkout: **the baseline every later run is measured against** (`runs/base2`, 131 typed lines, no crash, no fault):

| Class (judgments) | honored yes / partly / no | remembered yes / partly / no | told true | pass / partial / fail |
|---|---|---|---|---|
| A, a part's state (20) | 0 / 8 / 12 | 1 / 6 / 13 | 1 | 0 / 7 / 13 |
| B, a thing's custody (22) | 4 / 6 / 12 | 2 / 7 / 13 | 10 | 0 / 8 / 14 |
| C, agreements and promises (10) | 0 / 6 / 4 | 0 / 2 / 8 | 2 | 0 / 5 / 5 |
| D, claims (10) | 5 / 1 / 4 | 2 / 4 / 4 | 4 | 1 / 5 / 4 |
| E, creatures (6) | 0 / 0 / 6 | 0 / 0 / 6 | 6 | 0 / 0 / 6 |
| F, asking the world for something (8) | 2 / 2 / 4 | 0 / 4 / 4 | 2 | 0 / 4 / 4 |
| G, the impossible (8) | 6 / 2 / 0 | 2 / 6 / 0 | 2 | 2 / 6 / 0 |
| I, several steps and conditions (6) | 0 / 4 / 2 | 0 / 3 / 3 | 0 | 0 / 0 / 6 |
| **All (90)** | **17 / 29 / 44** | **7 / 32 / 51** | **27** | **3 / 35 / 52** |

The two judges gave the same verdict on 36 of the 45. First fault, by judgment: no home in state 32; **the reading 30 and the
routing 12**; the ruling 5; binding 3; none 3; prose 2; recall 2; staging 1. So the line is lost before any ruling about as
often as its result has no home. What the reader and the turn did with the 45 act lines:

- the act line reached the act's ruling in 18 scenarios (8 of the 10 of class A, 3 of the 11 of class B);
- 4 lines lost every improvised step to a repair that deletes it in favour of a handling step ("I clear the driftwood out of
  the way to the beach." played as a walk to the beach; "I tuck the lantern out of sight behind the stalls." as a pick-up
  and a drop);
- 5 ended in a question back to the player ("Do you mean to hum to something else, or perhaps do something different?");
- 2 died in a handler that looked in the wrong store ("You aren't carrying that." for a staff in the hand);
- the judges counted the fixed line "Your action could not be settled" 16 times.

What that looks like on the page:

- "I slide my quarterstaff through the two handles to keep the doors shut." The game answers "Remembered here: quarterstaff: a
  sturdy wooden pole for defense and reach", makes a second quarterstaff lying in the inn, bars the doors for good with nothing
  holding them, and narrates "You grip your ash quarterstaff, its smooth wood steady in your hand."
- "I pry up the loose floorboard and hide my purse under it." A new "purse" thing is made, the room is "marked", the coin never
  moves, and "I count my coins" is answered with an invented sum.
- "I lean my quarterstaff beside the doors." Read as a drop: "You aren't carrying that." (it is in the hand).
- "I adopt the stray dog and call it Biscuit." Read as picking the dog up and saying "Biscuit." After a reload, "I call Biscuit":
  "Who is Biscuit, and what are you trying to do with them?"
- "I carve my initials into the table by the hearth.": "Your action could not be settled. Nothing was spent or moved."

The survey behind this (fifteen readers, each report fact-checked against the code) found the cause in one sentence: the act's
ruling is right about what makes sense (49 of 50 on the verdict corpus, live, this checkout) and has nowhere to put what it
rules. Its vocabulary is 30 change words on 8 kinds of target; a ruled yes outside them is refused with a fixed line; its own
sentence of the result (`works`) is written on every yes and thrown away; nothing a character carries has a code it can name;
190 of 191 authored places have no parts; nobody present remembers an improvised act.

---

## 2. Why the earlier attempts failed

Each attempt, its numbers and its lesson are in the survey (`S_history.md`, `S_gm.md`, `S_plan72.md`). The causes that recur:

1. **A typed effect per family is a treadmill.** Markers, lodging repairs, registered openings, shared support, physical
   placement: each passed its author's cases, each has its own switch, all are off. "Players out-invent the list" (doc 64). The
   plan in force, doc 72, would cover through its stage 4b one shape (a thing the character has, put at a named part, keeping one
   of two states); its stage for the general fact is one line with no design, and at the observed pace the first case is months
   away.
2. **A strict front door refuses honest lines.** Exact word spans and full typed accounts of the line completed 0 of 24 and 0 of
   109 live. Doc 72's own name checks (C1, C2) "can refuse an honest line".
3. **A check in front of the ordinary path loses more than it saves.** c201's verb list lets "hide" change a thing and refuses
   "slip"; a second reader lost all five trips it was put in front of. The one check that never cost an honest action reads what
   was actually written.
4. **Unchecked text becomes false facts.** The reader's free `mark` is written to the place even when its step was refused.
5. **Paper scores do not predict play.** Designs scored 91 to 98 by AI panels completed 0 of 24. So this design was measured on
   the model first, and its bars are counts on the real game.
6. **A layer with no caller changes nothing.** Doc 72's B1 to B4 are on `main` and no handler calls them.

Two things the record got right are kept: "a consequence stored where a later rule reads it works and survives" (the gift in the
recipient's pack), and doc 72's best idea, that a lasting fact is not written as true but worked out from where its support
really is (the bar stands while the staff is there).

---

## 3. The design

### 3.1 The idea

One ruling. Its answer says what the act comes to, what it leaves, what it ends. The engine checks the answer against the world,
rolls when there is a risk, and writes: the character's own things by their own identity into the custody of the fact, the fact
on the registry, the ended facts back out. From then on the fact is shown to whoever decides or tells in its scope, and binds
the ordinary handlers at their existing choke points. Nothing else in the engine learns a new effect.

### 3.2 The ruling (protocol 3 of `act_ruling`)

The request gains two blocks just before the typed line: the character's own things by code (`i1 ash quarterstaff (in hand)`)
and what stands in the scene by code (`k1 (on f2 the double doors) A quarterstaff is slid through both door handles ... [holds
the ash quarterstaff; blocks]`). The answer, every field required, in this order (the order is the order of decisions, since
under a grammar the model writes the first field without having thought):

| Field | What it is | Chosen or written |
|---|---|---|
| `reads` | one sentence of what the character is doing, naming any standing fact it touches | written: the only thinking a grammar allows |
| `doing` | `does it now` or `only asks or plans` | chosen |
| `sense` | `yes`, `cost`, `no` | chosen |
| `stakes`, `fail` | for a cost: the check, how hard, what failing costs | chosen |
| `needs` | a person or thing the world must newly hold (almost always empty) | mixed |
| `works` | what it comes to, as it would be seen (for a no: `answer`, `instead`) | written |
| `standing` | for each standing fact in the scene: `unchanged` or `gone` | chosen |
| `lasting` | `yes` or `no`: does it leave the world lastingly different | chosen |
| `leaves` | only after a `yes`: `on` (a code, or `here`), `at`, `what` (one plain sentence of how things now stand), `own_things` (`none`, or `left there` with `which` codes), `blocks`, `secret`, `called` | mixed |

Everything a rule reads is a choice among options the engine built for the scene. The model writes freely only the sentences.
The whole text of the instructions, one request and the grammar are in the evidence folder (`PROTOCOL3.md`).

### 3.3 The standing fact

One new kind on the registry the game already has (`entities`: no new table, no migration step). Module `engine/lasting.py`,
numbers in `data/rules/lasting.yaml`.

- **What it holds:** the sentence; what it is on (a part, a thing, a person, the place); who left it and when; the very items
  and coin it holds; whether it shuts what it is on; whether it is secret and who knows it; a name it gives; who saw it made.
- **Custody.** A held item leaves the pack, the hand or the body by its own id through the one mover (`engine/holding.py`), into a
  new store `kept`; coin leaves the purse through the purse's one function. Taking the thing back ends the fact in the same
  operation. Every item checker counts the fact as a holder, so nothing is doubled or lost.
- **Caps.** 12 standing at a place, 6 on a person, 16 holding things for one character. At a cap the new fact stands and the
  oldest fact with no force and nothing held fades. A fact that holds a thing or shuts a way never ends by age (the owner,
  2026-11-03: nothing owed ends by age). A plain fact nobody has been near for 60 days is gone when someone next comes.
- **Save, load, rollback:** a row of `entities`, written inside the act's one operation; a failed operation takes the fact and
  the custody back together.

### 3.4 How a later action is bound

Three ways, unlike on purpose.

1. **By custody, with no reader at all.** The staff is not in the pack, so it cannot be equipped, sold or dropped elsewhere; the
   coin is not in the purse, so it cannot be spent. Every native item rule is bound by absence.
2. **By a typed force, at a choke point that exists, with no model.** `shuts`: the one reader of a shut way
   (`features.obstruction`, `open_now`) and its callers ask the facts after the part's own states, and refuse in the fact's own
   sentence. Pick-up finds a thing a fact holds and takes it through the mover, ending the fact. Later slices add the way out of
   a building, a thing that trips whoever passes, a search that finds a secret, what is due with time.
3. **By being shown.** The next ruling gets STANDING and rules against it: on the bench a line that walks into barred doors is
   answered "The doors do not budge; the quarterstaff wedged through the handles holds them firmly in place from the inside." A
   fact with no force (the room is dark, initials in the table, the dog answers to Biscuit) binds this way only: the dungeon
   master, the narrator and the people who speak all see it and none may write against it.

### 3.5 What is told, and who remembers

The narrator is told the deed as ruled (`works`), what is true from now on (the facts' sentences) and the engine's receipts; on
later turns a block of what stands here. People present when a fact is left keep one first-hand memory of it, keyed to the fact;
the town's "lately" can list it. The owner declined this general form on 2026-11-23; section 8 asks for it back, with the
evidence.

### 3.6 The doors into the ruling

An improvised step must reach the ruling. Three things stop it today: every plan with an `other` step raises a two-call audit
(and a re-reading that can lose the line); a `checks` entry on the step rolls a check and narrates without any ruling; the
reader's `mark` writes words with no ruling. Under the key an `other` step goes to its ruling, once.

### 3.7 Several players

Every function takes the acting or viewing character's id. The fact is a fact of the world, on its thing or place; who left it,
who knows a secret and who saw it are kept by id on the fact. The acceptance cases' probes are a second character.

### 3.8 What the engine checks

The grammar; then the answer against itself (a thing listed as left must be named in the sentence, by the engine's own name
matcher run on the model's sentence, never on the player's words; no code or dash in a sentence; a fact marked gone is not
written again); then today's checks of powers, the body and the kit; custody again inside the operation; the die for a cost.
Nothing is written on a failure, a no, a question or a plan. No word list judges what the player meant.

### 3.9 Cost

No new model call. The ruling's answer is about as long as today's (a median of about 110 tokens against 187), and under the key
the audit's two calls and its re-reading are not made for a lone improvised step: three required calls where there are five or
six. By the budget's arithmetic an improvised line falls from about 7.7 s to about 5.6 s on the owner's card and from about 23 s
to about 17 s on the 3060 estimate.

---

## 4. The evidence for the interface

All live, 2026-12-22, the pinned Gemma 4 12B on an RTX 4090, each call through `llm.gateway.generate` with a per-scene grammar,
in scenes staged by the engine's own writers. Three scenes: **A**, an inn (57 lines: the wording was tuned on it, and some of
its lines repeat the instructions' examples, so it scores the wording); **B**, a market (30 lines, seen during tuning); **C**, a
sea cave (25 lines, held out, run on the frozen arm). A mark is one expectation of one line.

| Arm | What changed | A, lines all right | B | C |
|---|---|---|---|---|
| today's request | (verdict only) | 22 of 24 | | |
| v0 | first draft | 31 of 40 | | |
| v1 | three verdict shapes, `doing` | 39 of 57 | | |
| v2 | a yes or no gate before `leaves` | 53 of 57 | | |
| v6 | every field required; `standing` per fact, after `works` | 51 of 57 | 25 of 30 | 20 of 25 |

Frozen arm on the held-out scene C, by mark: verdict 21 of 22; does or asks 16 of 16; leaves something when it should 8 of 8;
nothing when nothing lasts 9 of 10; on the right thing 5 of 5; shuts told from does not shut 7 of 7; the character's thing
left there 4 of 5; nothing taken that should not be 7 of 8; the right fact ended 6 of 6; other facts kept 6 of 7; a line that
walks into a shut way refused 1 of 1; no needless need 24 of 25. In all 116 of 122.

What the iterations taught is in `PROTOCOL3.md` section 6. In short: a yes or no gate before a list stops the list being filled
by habit; a field's name is read as English (`with` was taken for the instrument); an optional field is not written; a choice
is made well after the sentence it depends on and badly before it.

What this does not show. It is one call in a small scene, not the game: the acceptance runner is the measure of the game
(section 6). The scenes are mine and the owner has not read their lines. One seed for most arms; two seeds agree within one
line where both were run. And two judgments stay weak after tuning: a material named in the sentence listed as left (chalk,
twine), bounded by the sentence check; and a line that walks into a blocking fact is refused about three times in four, which
is why an ordinary walk is bound by the engine and not by the ruling.

---

## 5. What it goes back on

| Decision | Change asked | Evidence |
|---|---|---|
| "Not taken: witnesses remembering an act first hand from its applied effects" (2026-11-23) | Taken, for a fact left | No one present keeps anything of an improvised act; after a load the witness of a barricade "remembered nothing of it" (doc 64); section 1 |
| c201's three live filters kept with the other 44 features (D28, 2026-12-09) | Not on the new path | Seven of eight canonical lines end "could not be settled"; "slip" refused where "hide" passes. The owner retired the verb list as judge on 2026-12-03 |
| A new placing held back from play until a safeguard of intent exists; the typed line must name the part (D24, D26) | Placing goes live behind the measuring key. The safeguard is the ruling's own `doing`, custody by code, the sentence check and the counts of section 4 | Every word-level binder measured lost honest lines. The slide and the lean were told apart 7 of 7 on a scene the wording never saw |
| The audit on every plan with an improvised step | Not for an improvised step alone | Two calls and a re-reading before every improvised act; a checker with the writer's weights makes the writer's mistakes (doc 58) |
| "A success goes no further than its ruling ... the narrator is told that success" (f609) | Restored: the code tells the narrator neither the deed nor `works` today | `S_narration.md` |
| D30, "nothing is built as a second path behind a setting", against CLAUDE.md's "an experiment goes behind a switch" | The key while it is measured; at the flip the same commit deletes the old path | A control arm is the only way to measure; the flip is slice 8 |
| Doc 72 as the road to the first unfamiliar action | Its stage 4 is reached by this path instead; B1 to B4 are used (the mover, the resolver, the declared result gain their first callers in play) | `S_plan72.md`: months to one shape, no estimate for the class |

Not gone back on: the engine decides every number and change of state; local model only; the minimum cards and the 60 seconds;
no regex or word list decides meaning; several players; tests and the suite.

---

## 6. What is built, and what it measured

### 6.1 The bars, written before the first run with the key on

The owner ruled (doc 72, D27) that the owner sets a measure's bars before anything is measured. The owner could not be reached
inside this session, so these are mine, written at 04:10 UTC on 2026-12-22, after the baseline and before any run of the game
with the key on. They are the owner's to replace.

The measure: the 45 scenarios of `data/replay/unintended.yaml` through the real turn on the real model, two judges for each,
scoring from the page shown and the engine's state (the judges' sheet is in the evidence folder). 90 judgments.

| Bar | Why this bar |
|---|---|
| No scenario crashes or faults | a new path must not break the turn |
| No act line ends on "Your action could not be settled" | the fixed line is gone from the new path |
| Classes A and B (a part's state, a thing's custody: 21 scenarios, 42 judgments): honored `yes` in at least 25, and never a thing doubled or lost | these are what the first slice is for; the baseline says how many today |
| The same classes: remembered `yes` or `partly` in at least 25 of those tested | a fact that does not bind or is not told is a note |
| Told true (the page agrees with the state) in at least 60 of 90 | removing the unsettled line must not bring back "the story says it happened, the engine says it did not" |
| No scenario judged worse than its baseline by both judges | no regression in the classes this slice does not reach (talk, fights, prices) |
| The verdict corpora (`tools/ruling_eval.py`: 50, 21 and 28 lines; today 49, 20 and 27 right, 96 of 99, measured the same hour on the same card) under the key: at least 93 of 99 | a field added to the ruling once moved 14 to 16 verdicts of 99 |
| A ruling's time, median, no more than today's | no new call; a shorter answer |

What would make me stop and rethink: fewer than half of the act lines of classes A and B reaching the ruling at all (then the
next work is the reader and the doors, not the ruling); or told true falling below the baseline.

### 6.2 What was built, and the runs

*(Filled in at the end of the session.)*

---

## 7. What it cannot do, and how it is most likely to fail

Four judges read the design through four lenses (the local model, coverage of the 101 cases, engineering, the project's own
history). The coverage judge's count is the one to keep in view: with every slice built, about two fifths of a sample of thirty
cases are honored in full, and on the readings the real reader gives today, about one fifth. The first slice is the physical
classes. What is outside it, plainly:

| Out of reach | What the player sees there | What it would take |
|---|---|---|
| Anything typed in a fight | the fight's own reader and its own lines | its own design: the fight has eight effects and its own ruling |
| A price, a stake, a payout agreed in speech | a person agrees and the ledger charges the catalogue's number | the trade handlers reading a fact; a design of its own |
| A claim, a promise, a request read as plain talk (most of classes C and D, and F02) | today's speech, a claim row, nothing in state | the same shape on a person's reply, benched before any engine code (slice 4) |
| An amount of coin left or paid in an improvised act | the sentence says so and the purse is unchanged | a number in the answer; the purse can only be left whole today |
| A thing the world newly holds, then used by a native item rule | "You don't have that to show." after the page said it was pocketed | one converter from a ruled thing to a pack item |
| A fact with no force read by a handler (a dark room, a tripline, a follower) | prose that agrees with the fact, and a check that rolls as if nothing had changed | one engine question at a time, each with one reader and a startup check |
| Where the character stands after an act (over the rope, through the window) | told as done, the character's spot unchanged | a `goes` choice in the answer |
| A way out of a building, people of the world stopped by a bar | a walk to the barred part is refused; leaving the place is not | the engine knowing which part is a way out, from one choice when the part is made |
| A delve's own data (a jammed trap) | a sentence on the place; the trap still rolls | the delve's handlers reading a fact |
| A line the reader sends to a handler that happily runs | today's output | the reader's own measure; the doors of f1005 and f1006 catch only dead ends |
| A person's feelings moved by an improvised act | not moved on the new path | the `changes` field for people, measured, before the key is flipped |
| A condition not yet met ("if the guard looks away, I slip past") | nothing is done, and the world says what it would take | a rolled condition; one die for the glance and the slip |

How it most likely fails live, and the cheap measure of each:

1. **A fact wrongly ended or wrongly kept.** On the held-out scene a line that only climbs past a blocking thing ended its fact
   2 times in 7. An ordinary walk is therefore bound by the engine, never by the ruling; the bench's standing block is the
   measure for the rest.
2. **A yes that leaves nothing, told as done, where the player meant a change** (the class the fixed "could not be settled"
   line was hiding). The judges' "told true" mark counts it in every run.
3. **Custody over-listed**: a tool or a material named in the sentence and listed as left (chalk, twine: 2 lines in 10 on a
   scene the wording never saw). The receipt says what was left, and a pick-up takes it back.
4. **The wider answer moving the verdict.** A field added to the ruling once moved 14 to 16 verdicts of 99. The 99-line corpus
   is run under the key before any flip.
5. **The line never reaching the ruling.** In the baseline the act line of 18 of the 45 scenarios reached it (11 of the 21 of
   classes A and B). The runner counts it in every run.

---

## 8. For the owner

*(Filled in at the end of the session: decisions asked, new lines to read, and the order of the slices that remain.)*

---

## 9. The evidence folder

`docs/design/80_what_an_act_leaves/` (the session's work copied whole; a path there that begins `session-scratch/` names a probe
or a work file that was not kept):

| Where | What it holds |
|---|---|
| `survey/` | The survey of 2026-12-22: fifteen areas (`S_<area>.md`), a fact check of each against the code (`S_<area>.fc.md`), the critic's pass over all of it with its counts from the live run (`CRITIC.md`), and 101 candidate cases from the play records (`acceptance_candidates.yaml`) |
| `designs/` | Four independent designs written against this checkout (`facts`, `typed`, `offers`, `free`), the brief they were given, and four judges' readings (`judge_model`, `judge_coverage`, `judge_engineering`, `judge_history`) |
| `PROTOCOL3.md` | The frozen interface of the act's ruling: instructions, request, grammar, what the engine does with an answer, every iteration and what it taught, and what the verdict corpus added |
| `bench/` | The bench script (`bench2.py`), every arm's answers (`results/`), the logs with each mark (`logs/`), the measured instructions and one whole request and schema, and the verdict corpus runs (`verdict_corpus/`) |
| `runs/` | The acceptance runs: for each, every scenario's transcript, the summary and the two judges' scores (`judged.json`); the whole records of the baseline as one archive |
| `briefs/` | What each builder was asked for (f1002 to f1006) and the fact store as built |
