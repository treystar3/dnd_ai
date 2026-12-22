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
     it gives; and of the act itself, beside what it leaves: what it uses up, what it takes up, a thing of the place it puts
     somewhere, a count of coin it leaves, the part of the place it ends at and how long it took;
   - what stands is shown to every later call that decides or tells (the next ruling, the narrator, the reader, people who
     speak), and it binds every later ordinary action at a few choke points the engine already has;
   - what is said to a person is kept the same way: their reply says, behind a gate, whether the exchange left something
     either could be held to (a claim, a promise, a threat, an agreement), and one standing fact on that person holds it.
   The closed part is not a list of things players may cause. It is the list of questions the engine's own handlers can ask
   (may I pass, where is this thing, who can see it). That list is finite; invention goes in the sentence.
4. **It was measured before it was built.** The interface was iterated eight times on the real model through the game's own
   gateway and grammar. On a scene it had never been tuned on: the verdict right 21 of 22, the fact on the right thing 5 of 5,
   the character's own thing left there 4 of 5, what shuts told from what does not 7 of 7 (the slide through the handles against
   the lean beside the doors), the right standing fact ended 6 of 6, nothing left when nothing lasts 9 of 10; 116 of 122 marks,
   at about 2 seconds a ruling on a 4090 (section 4). The doc 72 plan calls exactly these judgments "unmeasured" and "not
   designed" (its stage 4b).
5. **What is built** is in section 6, with what the live acceptance runs show of it: with the key on the judges' passes went
   from 3 of 90 to 16, 18, 19 and 25 in the last four runs (key7 to key10, nearly one tree), their fails from 52 to 25, 28, 28
   and 22, "honored: no" from 44 to 18, 15, 10 and 10, "remembered: no" from 51 to 34, 30, 30 and 29, and the line "Your action
   could not be settled" from 8 a run to none. The spread between those four runs is the noise of the measure, not progress.
   Two of my own bars are not met (classes A and B honored, by one judgment; and the page agreeing with the state), and the
   second cannot be met by this design alone: its largest cause is the narrator on ordinary steps, the same with the key off.
   **What it cannot do** is in section 7.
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
| `doing` | which of three kinds the line is: `does it`, `does it and asks how it goes`, `only asks or supposes`. The engine reads only the last | chosen |
| `sense` | `yes`, `cost`, `no` | chosen |
| `requires` | a power the act itself is (flying, reading a mind), from the game's list; the engine knows which the character has | chosen |
| `stakes`, `fail` | for a cost: the check, how hard, what failing costs | chosen |
| `needs` | a person or thing the world must newly hold (almost always empty) | mixed |
| `works` | what it comes to, as it would be seen (for a no: `answer`, `instead`) | written |
| `spends` | which of their own things the act uses up for good | chosen |
| `takes` | a loose thing here taken up (by its code), or a small thing the place supplies (by its name) | mixed |
| `ends_at` | the part of the place they end at, or "where they were" | chosen |
| `took` | a moment, some minutes, about an hour, half a day | chosen |
| `standing` | for each standing fact in the scene: `unchanged` or `gone` | chosen |
| `lasting` | `yes` or `no`: does it leave the world lastingly different | chosen |
| `leaves` | only after a `yes`: `on` (a code, or `here`), `at`, `what` (one plain sentence of how things now stand), `own_things` (`none`, or `left there` with `which` codes), `puts_there` (a loose thing of the place the act moves there), `coin` (a count and a unit of their own coin left there), `blocks`, `secret`, `called` | mixed |

Everything a rule reads is a choice among options the engine built for the scene. The model writes freely only the sentences.
The whole text of the instructions, one request and the grammar are in the evidence folder (`PROTOCOL3.md`); its sections 9
and 10 hold the fields and wordings added after the first live runs, each with its measure.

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
   coin is not in the purse, so it cannot be spent. Every native item rule is bound by absence. The same mover takes what an
   act uses up, brings what it takes up to the hand, and puts a thing of the place into the keeping of the fact that says
   where it now is.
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
later turns a block of what stands here, and after it a short block of what ended here lately (f1026), since the narrator is shown
its own earlier passages and the turn that ended a fact may have been another character's. People present when a fact is left keep
one first-hand memory of it, keyed to the fact;
the town's "lately" can list it. The owner declined this general form on 2026-11-23; section 8 asks for it back, with the
evidence.

### 3.6 The doors into the ruling

An improvised step must reach the ruling. Three things stop it today: every plan with an `other` step raises a two-call audit
(and a re-reading that can lose the line); a `checks` entry on the step rolls a check and narrates without any ruling; the
reader's `mark` writes words with no ruling. Under the key an `other` step goes to its ruling, once. Three more doors were
added after the live runs, each a declared field or one function, none a list of words: a reading that failed (f1005), a
handler that holds no record of what the line names (f1006), and a walk that ends where it began (f1010). Two more after the
last runs: a walk within the place that names no known part of it, which was turned into a look (f1024), and a pick-up of a
thing the game counts that a standing fact holds right there (f1025).

### 3.7 Several players

Every function takes the acting or viewing character's id. The fact is a fact of the world, on its thing or place; who left it,
who knows a secret and who saw it are kept by id on the fact. The acceptance cases' probes are a second character.

### 3.8 What the engine checks

The grammar; then the answer against itself (a thing listed as left must be named in the sentence, by the engine's own name
matcher run on the model's sentence, never on the player's words; no code or dash in a sentence; a fact marked gone is not
written again); then today's checks of powers, the body and the kit; custody again inside the operation; the die for a cost.
Nothing is written on a failure, a no, a question or a supposing. No word list judges what the player meant. A thing the
answer listed that the game did not move is always told to the narrator as still with them; what the game refused to take
up, put, pay or reach is told as not done, by the engine's own line.

### 3.9 Cost

No new model call. The ruling's answer is about as long as today's (a median of about 110 tokens against 187), and under the key
the audit's two calls and its re-reading are not made for a lone improvised step: three required calls where there are five or
six. By the budget's arithmetic an improvised line falls from about 7.7 s to about 5.6 s on the owner's card and from about 23 s
to about 17 s on the 3060 estimate. Measured live on the 4090 (section 6.2): a ruling's median is 3.1 to 3.7 s against 3.2
for today's, and a line that is ruled makes 3 to 4 model calls where today's makes 5.

### 3.10 What a talk leaves

Most unintended input that is speech never reaches the act's ruling, rightly: a promise, a claim, a threat, an agreement are
said to a person, and that person's reply is the call that knows what was said. Under the key the plain reply of one
townsperson to one character carries, after the fields it always had, a gate of three values (nothing new; only talked of,
not settled; something is now so) and, only with the last, a kind, one sentence and who owes. The sentence is kept as a
standing fact on that person, one for one thing: a repeat leaves nothing, a repeat that adds something is a second fact.
It is told to every later call as what was said, when and between whom, never as so; it is known to those who were there
to hear it and to nobody else; a word someone owes does not lapse with age; and the engine judges nothing by it. No new
model call is made. The gate was benched before it was built (114 of 114 plain first lines kept nothing; `bench/talk/`),
its interface and every rule are PROTOCOL3.md section 11, and what it goes back on is in section 5.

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
| "A promise made in words is remembered as a claim by the one it was made to; the engine judges only the obligations it makes", and what townsfolk remember is kept "as their claim ... never as fact" (2026-11-03) | Under the key the word is kept as a standing fact on the one it was made to, shown to them, the narrator, the reader and the next ruling as a record of what was said, by whom and when. The engine still judges nothing by it (f1021) | Today's promise field is asked for by eighteen phrases: on lines holding one it kept a promise from plain talk 9 times in 22, from a question or a plan 4 in 4, and took one asked of the person for the speaker's 8 in 8. The measured gate kept nothing on 114 of 114 plain first lines (`bench/talk/TALK_BENCH.md`) |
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

**Built**, all on the branch `claude/trusting-albattani-ihr2uf`, each with its test in `tools/sim` and a review before its
push. Everything is behind the key but the measure (f1000), four fixes of today's game (f1011, f1012, f1014, f1020) and a
test (f1009); with the key off the three kept recordings replay input for input. `main` as it stood on 2026-12-22 (f922 to f930 and
c272: the binder's gaps, the receipt gates, the holds report) is merged into the branch; the last run, the last corpus run
and the last suite are on the merged tree.

| Feature | What it is |
|---|---|
| f1000 | The measure: `tools/unintended_run.py` plays `data/replay/unintended.yaml` (45 scenarios, 131 typed lines, most from the owner's recorded play) through the real turn and keeps, for each step, the page shown, the engine's state and the model calls. Two judges score each scenario from those (their sheet is in the evidence folder) |
| f1001 | The standing fact (`engine/lasting.py`): one sentence on a part, a thing, a person or the place, with the very things and coin it holds, its bounds, and what becomes of what it lets go of |
| f1002 | Protocol 3 of the ruling (`engine/act.py`): what the act comes to, which standing facts it ends, what it leaves; custody by code; the kept ruling; the protocol number a recording replays under |
| f1003 | Binding: a way a fact shuts refuses a walk; a thing a fact holds comes back by an ordinary pick-up; a secret is its maker's |
| f1004 | Telling: what stands is given to the narrator, the reader and whoever speaks; a person present remembers seeing it made |
| f1005, f1006 | The doors: a reading that failed, and a handler that holds no record of what the line names, fall to the ruling, by two declared fields of an action (`gives_way`, `falls_back`) |
| f1007 | The purse is in the narrator's own list of what is carried, in words, so a count of coins is never made up or misread |
| f1008 | After the first live runs: a no is always told as the refusal it is; what shuts a way is never secret; the ruling is told the character's name; `blocks` means truly shut |
| f1010 | A walk that ends where it began ("I walk through the alley mouth", read as a move to the place one stands in) is ruled on as an act here, instead of "Nothing comes of that here" |
| f1015 | A thing is named by its own word or the end of it: "a long limb of driftwood" no longer names the longsword (found live: the sword left the hand), "the axe" still names the battleaxe |
| f1016 | Four more things the ruling says of an act, in closed fields, and the engine's rule for each: what it uses up (`spends`), how long it took (`took`), a count of their coin left there (`coin`), a loose thing of the place put where the leave says (`puts_there`) |
| f1017 | Two more: a loose thing taken up (`takes`, through the mover) and the part of the place the act ends at (`ends_at`, the character's own position) |
| f1018 | Two wordings, each measured: `doing` says which of three kinds a line is (done, done and asked about, only asked or supposed), and a power is named only when the act is that power |
| f1019 | A small thing taken up by its name alone ("I pocket a tuft of the fleece") is made real and carried, as a ruling's need is made |
| f1021 | What a talk leaves: a townsperson's plain reply says, behind a gate of three values, whether the exchange left something either could be held to; one standing fact on that person holds the sentence, one for one thing, shown as what was said, by whom and when; a word someone owes does not lapse |
| f1022 | A yes or a cost that names a power the character lacks is sent back once, to come back a no or needing none (the adopted dog refused in the words of speaking with beasts) |
| f1024 | A walk to somewhere in the place that is no known part of it ("I go into the back room") is ruled on as an act, where it was turned into a look and told as if walked; a known part stays a walk, by its code or its whole name |
| f1025 | What a standing fact holds here counts as here: a pick-up that names it, by a character who owns nothing like it, is ruled on instead of "You find no ash here to pick up" (found live with a second character who carries no staff); and one who takes what another left, a thing or coin, is told they took it, not took it back |
| f1026 | The narrator is told what ended here lately: after the block of what stands, the newest three facts a deed ended where the character is, within a day of the game's clock, for those who knew them while they stood (found live: one character barred the doors, another pulled the bar out, and the first's next look told the doors still barred from its own old passage) |
| f1011, f1012, f1014, f1020 | Four faults of TODAY'S game the runs showed, fixed without the key: a forage's subject is read from either field of the reading (four runs of four gathered herbs for "dry wood"); the fishing repair mends only a plan that fishes (a walk was dropped because the line said the word); a thing is too heavy by its name, never by where its sentence says it lies (a lantern "lying by the stalls" could not be lifted); a thing carried in hand can be shown to someone ("You don't have that to show." for the tuft of fleece just pocketed) |
| f1009 | A test that could not bind its port on Linux (not part of the design) |

Built and taken out again, each by its review: a rule that a step ending in a question mark is answered and never done (it
lost "I pull the lever, what happens?", and it read the line anew: PROTOCOL3.md section 10); holding back a refused step's line
while the line's ruling answers (nothing but the player's words tells a step the reader added from one the player typed); a rule
that passed over a walk the act's ruling had already made ("I jam the plates, then we walk on to the next chamber", read as an act
of the whole line and a move of its last words, walks twice: f1023), because whenever the ruling ended the act where the deed
was done the walk the player asked for was lost; and
taking the way-out shortcut off compound lines, which is f884 in docs/design/77, approved by the owner on 2026-12-06 and not
built: the runs add two more cases of it (B05 and I01, every run).

**The runs.** All on the real model (the pod's RTX 4090, the game's own server and grammar), the same 45 scenarios, two judges
for each: 90 judgments a run.

| Run | Tree | Key | Pass / partial / fail | Honored yes / partly / no | Remembered yes / partly / no | Told true | Act line reached the ruling | Lines that showed a parser's line |
|---|---|---|---|---|---|---|---|---|
| base2 | main (51223b4) | off | 3 / 35 / 52 | 17 / 29 / 44 | 7 / 32 / 51 | 27 | 18 of 45 | 14 |
| base3 | the first slice (d96cfcf) | off | 6 / 26 / 58 | 18 / 22 / 50 | 10 / 18 / 62 | 28 | 16 of 45 | 15 |
| key2 | the first slice as first merged | on | 4 / 45 / 41 | 18 / 44 / 28 | 8 / 38 / 44 | 33 | 23 of 45 | 5 |
| key3 | the first slice with its review fixes (d96cfcf) | on | 7 / 42 / 41 | 23 / 43 / 24 | 14 / 33 / 43 | 25 | 25 of 45 | 5 |
| key4 | with f1008, f1010 to f1012 as first built | on | 6 / 52 / 32 | 28 / 35 / 27 | 18 / 38 / 34 | 27 | 24 of 45 | 1 |
| key5 | with f1008, f1010 to f1012 and f1014 as they stand (191582c less f1015) | on | 12 / 48 / 30 | 32 / 40 / 18 | 22 / 36 / 32 | 32 | 26 of 45 | 4 |
| key7 | with f1016 to f1019 and their fixes (ef31cb2) | on | 16 / 49 / 25 | 46 / 26 / 18 | 25 / 29 / 34 | 36 | 28 of 45 | 2 |
| key8 | with what a talk leaves as first built, f1020 and f1022 (585f9d9) | on | 18 / 44 / 28 | 44 / 31 / 15 | 28 / 31 / 30 | 34 | 26 of 45 | 2 |
| key9 | main merged in; the talk slice's review fixes, f1024 and f1025 (549b4a1) | on | 19 / 43 / 28 | 46 / 34 / 10 | 29 / 31 / 30 | 30 | 27 of 45 | 3 |
| key10 | the last tree: key9's and f1026 (6c379d6) | on | 25 / 43 / 22 | 49 / 31 / 10 | 33 / 27 / 29 | 47 | 27 of 45 | 2 |

("A parser's line": "Your action could not be settled", "Nothing comes of that here", "I'm not sure what you meant", "You aren't
carrying that", counted over the 131 typed lines. "Could not be settled" alone: 8 and 9 with the key off, none in any run with
it on. A run named key6 was played on f1016 and f1017 and read by hand, not judged: it found the three faults fixed before
key7, listed below.)

Classes A and B, the ones the first slice is for (a part's state, a thing's custody: 21 scenarios, 42 judgments):

| Run | Honored yes / partly / no | Remembered yes / partly / no | Told true | Pass / partial / fail |
|---|---|---|---|---|
| base2 | 4 / 14 / 24 | 3 / 13 / 26 | 11 | 0 / 15 / 27 |
| base3 | 4 / 10 / 28 | 4 / 6 / 32 | 10 | 0 / 10 / 32 |
| key2 | 10 / 20 / 12 | 3 / 19 / 20 | 19 | 2 / 20 / 20 |
| key3 | 12 / 22 / 8 | 8 / 12 / 22 | 9 | 2 / 19 / 21 |
| key4 | 16 / 18 / 8 | 12 / 17 / 13 | 18 | 4 / 27 / 11 |
| key5 | 16 / 20 / 6 | 9 / 18 / 15 | 14 | 5 / 23 / 14 |
| key7 | 24 / 12 / 6 | 13 / 14 / 15 | 14 | 6 / 27 / 9 |
| key8 | 24 / 14 / 4 | 12 / 18 / 12 | 14 | 8 / 25 / 9 |
| key9 | 23 / 17 / 2 | 13 / 15 / 14 | 14 | 8 / 22 / 12 |
| key10 | 24 / 16 / 2 | 14 / 15 / 13 | 20 | 10 / 23 / 9 |

**How much is noise.** base2 and base3 are one game played twice (the slice changes nothing with the key off). Scenario by
scenario they differ in eight of 45: four judged better, four worse by both judges. So about four scenarios either way is what
two runs of the same game show, and a bar of "no scenario worse than its baseline by both judges" cannot be read at that grain.
The two judges of one run agree on the verdict in 36 to 41 scenarios of 45. With the key on the same holds: the last runs are of
nearly one tree (they differ by review fixes and by f1026), and scenario by scenario, by the two verdicts together, key9 against key8 is 4 better and 3 worse; key10 against key9 is 7 better and 1 worse.

**Against the bars of 6.1** (key10, the last run; the runs before it in brackets):

| Bar | Result |
|---|---|
| No scenario crashes or faults | Met in every run with the key on (no crash, no fault, no line rolled back) |
| No act line ends on "could not be settled" | Met: none in any run with the key on, against 8 and 9 with it off |
| A and B honored `yes` in at least 25 of 42, never a thing doubled or lost | NOT met: 24 of 42 (4 with the key off; 16 in key4 and key5; 24 in key7; 24 in key8; 23 in key9). A thing was moved wrongly once, in key4 (a sword taken for "a long limb": f1015) |
| A and B remembered `yes` or `partly` in at least 25 | Met: 29 of 42 (16 and 10 with the key off; 27 in key7; 30 in key8; 28 in key9) |
| Told true in at least 60 of 90 | NOT met: 47 of 90 (27 and 28 with the key off; 36 in key7; 34 in key8; 30 in key9; below) |
| No scenario worse than its baseline by both judges | Not readable at this noise; against base3, 0 scenarios worse by both judges (none) and 19 better by both; base2 against base3, the same game, has four worse |
| The verdict corpora under the key at least 93 of 99 | Met: 95 of 98 on the last tree (48 of 49, 20 of 21, 27 of 28); 96, 96 and 97 of 98 on the three trees before it; 95 of 98 on the first slice; 96 of 99 with the key off |
| A ruling's median time no more than today's | Met: 3.2 seconds over 47 rulings in the last run, 3.2 over 45 in key8, 3.2 over 45 in key9, with nothing else on the card (3.8 in key7, where a bench shared it; 3.1 to 3.7 in the earlier runs with the key on; 3.2 with it off). An act that is ruled makes 3 to 4 model calls where today's makes 5; the last run's model time is 875 seconds against 1028 and 1032 with the key off |

**What moved, and why.** With the key on, a line that reaches the ruling and that the interface can express is honored in
state and survives a reload: the staff through the handles is the staff from the hand, a second character's walk is refused by
it, pulling it out opens the doors; a purse under a floorboard is the purse (40 silver out of the belt, counted as gone, back
by taking it up); a lantern hung on a hook lights the tunnel until it is taken down; a lantern tucked behind the stalls is in
nobody's list until its owner fetches it; driftwood wedged across a passage is that driftwood, and dragging it clear opens the
way; initials carved are the character's own; dry wood gathered by its name is carried, and building a fire uses it up; an
afternoon spent getting a pony used to two short whistles takes the afternoon and leaves a pony that answers to them. A promise of ten ore by week's end is
held by the smith, who asks after it two days later. Run by run the judges' "honored: yes" rose from 17 and 18 to 46 in key7
(44, 46, 49 in key8, key9, key10), "honored: no" fell from 44 and 50 to 18 (15, 10, 10), "remembered: no"
from 51 and 62 to 34 (30, 30, 29), and the passes rose from 3 and 6 to 16 (18, 19, 25). The last
three runs differ from one another by about what two runs of one game do (the noise above): what a talk leaves moved
"remembered" and little else on these scripts, because they probe what a word comes to (a debt falling due, a deposit's
coin, a knock at first light), which is its second part (section 8.3). Against base3, 19 scenarios of the last run are
better by both judges and 0 are worse.

**What moved least: "told true"** (27 and 28 of 90 with the key off; 36 in key7, 34, 30, 47 in key8, key9, key10).
Read the last figure with care. These four runs are of nearly one tree: key10 adds only what the narrator is told has ended,
which reached 8 of its 164 narrations. The spread is what this mark does from run to run: the narrator's inventions on
ordinary steps differ each time, and so does how many of them a judge quotes (102 to 145 quoted lines a run). A scenario is told true only when
no step of it shows anything the state does not bear out. The judges' quoted untrue lines were sorted by cause for four runs (`runs/untrue_causes.md`; each counted once per judge):

| Cause | base2 | base3 | key2 | key3 |
|---|---|---|---|---|
| The narrator wrote more than, or against, the engine's rows on an ORDINARY step (a walk told as going outside, a look that finds a rope that is elsewhere) | 44 | 46 | 42 | 48 |
| The same on a ruled step | 8 | 16 | 17 | 10 |
| Told as done when the engine did nothing | 16 | 30 | 15 | 30 |
| A person's speech promised or said what no state holds | 23 | 15 | 15 | 14 |
| The page was right and the state had no home for it | 29 | 18 | 19 | 21 |
| The state holds what the page never showed | 32 | 36 | 26 | 23 |

The largest cause is the same in every run and is not the ruling's: the narrator on ordinary steps. In key3 it is in 34 of
the 65 judgments that were not told true, and the only cause in 11. No change to the act's ruling can meet a bar on that
mark; it is a problem of its own, with its own measure (section 8).

**The judges' first fault**, per judgment: with the key off, "no home in state" 32 and 29, "reading" 30 and 27, "routing" 12
and 13, "the ruling" 5; in key5, "no home" 25, "reading" 16, "routing" 12, none 11, "the ruling" 10, "prose" 7, "recall" 5;
in key7, "reading" 19, "no home" 18, none 16, "the ruling" 14, "routing" 10, "prose" 6, "recall" 4, "binding" 2, "staging" 1; in key8, "no home" 22, "reading" 16, none 16, "the ruling" 9, "prose" 9, "recall" 7, "routing" 6, "binding" 4, "staging" 1; in key9, none 19, "no home" 19, "reading" 17, "the ruling" 11, "routing" 7, "prose" 7, "recall" 6, "binding" 3, "staging" 1; in key10, none 24, "no home" 18, "reading" 15, "the ruling" 10, "routing" 8, "prose" 7, "staging" 3, "binding" 3, "recall" 2. What is left is mostly outside the act's ruling: lines the reader sends to talk (classes C and D), to a
handler that runs (a slip past a guard read as a look), or splits with a step of its own invention.

**What a ruling made real.** The game makes what a ruling's need names (a part, a thing, a person). With today's protocol
that is where the second quarterstaff and the second purse came from: 13 made in base3. With the key on: 4 in key5, 2 in
key6, 6 in key7, 6 in key8, 6 in key9, 6 in key10 (the three kinds of `doing` do more acts, and an act done asks for a prop more often: PROTOCOL3.md
section 10.2).

**What a talk left.** The reply's gate kept a word in 9 of key8's talks, 10 of key9's talks, 10 of key10's talks. Those of the last run, as the page showed them ("Remembered by ..."):

  - The stranger promised the smith ten ore by week's end.
  - Isice Gage agreed to hold a bronze tower shield for the stranger until they return from a wolf hunt with more coin.
  - The stranger paid Isice Gage seven silver to collect the bronze tower shield after a wolf hunt.
  - The innkeeper promised the stranger a wake-up call at first light.
  - The stranger gave the server 5 copper as a gift.
  - The stranger told the smith that the miller's thatch was on fire.
  - The stranger claimed to be king of Parth.
  - The stranger ordered the guard to kneel.
  - The stranger told the guard they are Wren the fletcher.
  - The stranger asked the smith to accept the payment chit of fifty silver.

In key8 two of the nine were no claim, promise, threat or agreement (an order to kneel, a request to take a chit); a kept word binds nothing, and each is a dated record of what was said, shown to those who heard it.

**Faults the runs found in what was built**, each fixed and tested on another case: a brace marked secret left the next
character's ruling blind (f1008); a refusal called a question showed scenery (f1008); a tripline shut the whole alley (the
wording of `blocks`); a rope was conjured for a character who had none (f1006's review); a sword was taken for "a long limb"
(f1015); a lantern could not be lifted because of where it lay (f1014); a warm stone was taken into the fact of the bowl set
down on it (f1016: what a thing is left on is its site); "I'll spend the afternoon getting Pip used to two short whistles"
was answered as a plan, and feeding or teaching an animal was refused for want of the power to speak with beasts (f1018); ten
silver in the purse were told as "ten small copper coins" (f1007: the purse in words); a second character who carries no staff was told "You find no ash here to pick up" of the first's quarterstaff, held in the door handles in front of them (f1025); and a bar that another character had pulled out was told as still in place to the one who set it (f1026).

---

## 7. What it cannot do, and how it is most likely to fail

Four judges read the design through four lenses (the local model, coverage of the 101 cases, engineering, the project's own
history). The coverage judge's count is the one to keep in view: with every slice built, about two fifths of a sample of thirty
cases are honored in full, and on the readings the real reader gives today, about one fifth. What is built is the physical
classes: a part's state, a thing's custody, what an act uses, takes, puts and pays, where it ends and how long it took. What is
outside it, plainly:

| Out of reach | What the player sees there | What it would take |
|---|---|---|
| Anything typed in a fight | the fight's own reader and its own lines | its own design: the fight has eight effects and its own ruling |
| A price, a stake, a payout agreed in speech | a person agrees and the ledger charges the catalogue's number | the trade handlers reading a fact; a design of its own |
| What a word in a talk comes to beyond being kept: a promise fulfilled or taken back (nothing ends the fact but an act's ruling), a deadline or a count as a number, coin or a thing agreed in speech (a deposit's coin stays in the purse), a wake-up call that knocks | the person holds the word and speaks from it; the engine does nothing more with it | a second bench of the reply (which standing word a line ends; a closed choice for a day), and the trade handlers reading a fact |
| A word given to several characters at once, by a hire, by the mentor, in a remark, or with decide-then-speak on | today's rows | the same gate on those contracts, each benched |
| Coin paid to a person in an improvised act ("I pay a street child two copper to watch the door") | the coin stays in the purse and the narrator is told so | deciding what coin on a person is: paid, owed or held. A count of coin left on a part, a thing or the place is built |
| Something said of a thing the character carries (a rubbing on their sheet of paper, three notches in their staff, a feather in their hat band) | nothing is kept, or the sentence is hung on the place and stays there when they leave | a fact on a carried thing that travels with it. Offering their own things as what a fact is on lost custody on the bench (25 of 32 against 30), so it needs its own interface |
| A thing a fact holds, taken out by an act that is no pick-up ("I pull the staff out of the handles", by someone who did not put it there) | the fact ends and the thing lies loose, to be picked up with a second line | a code for what a standing fact holds, offered to `takes`, benched first |
| One of the game's own goods or materials gathered by an improvised act ("I gather dry wood") | told honestly as not taken up | the gather and forage handlers, not a ruling: a ruling never mints what the game counts |
| A thing made by its name that sounds like gear ("a sword", "a vault key") | a plain carried thing with no stats, no price and no lock it opens | the test of what the game counts (`holding.counted`) knowing those names; an owner's call |
| A fact with no force read by a handler (a dark room, a tripline, a follower, a calmed dog that stays calm) | prose that agrees with the fact, and a check that rolls as if nothing had changed | one engine question at a time, each with one reader and a startup check |
| A way out of a building, people of the world stopped by a bar | a walk to the barred part is refused; leaving the place is not | the engine knowing which part is a way out, from one choice when the part is made |
| A delve's own data (a jammed trap) | a sentence on the place; the trap still rolls | the delve's handlers reading a fact |
| A line the reader sends to a handler that happily runs ("If the guard looks away, I slip past him" read as a look), or splits with a step of its own ("I pick up the length of driftwood." before a wedge, refused aloud) | today's output, or the parser's "I'm not sure what you meant" beside an act that was done | the reader's own measure; the doors of f1005, f1006 and f1010 catch only dead ends |
| An act and a walk read from the same words ("I jam the plates, then we walk on to the next chamber": an act of the whole line and a move of its last words) | two walks, one by the ruling's `ends_at` and one by the move, sometimes to different parts | the reader saying which words each step is read from; a rule in the engine was built and taken out (section 6.2) |
| An act and a step aimed at a person read from the same words ("I take the charcoal and alter the wolf posting's reward": a theft of the charcoal and an act) | the step aimed at a person runs and the act is dropped: the posting is never altered | a rule for which of the two the line is; today the step aimed at a person always wins (f1005) |
| A word kept from a talk that was no claim, promise, threat or agreement (an order: "The stranger ordered the guard to kneel."; a request) | a dated record on that person that binds nothing; 2 of the 9 words kept in key8 | orders and requests among the gate's bench lines, then its wording |
| A ruling that leans on a claim a talk kept ("I order the guard to kneel to the new king": a hard roll that passed, and the guard knelt beside his own spoken refusal) | two tellings of one moment that disagree | the reader gave the line to a talk and to an act; and whether a claim is shown to a ruling at all is the owner's (8.1 item 13) |
| What another character changed while it was their turn (the bar pulled out of the doors) | the first character's page never says so: on reopening they are shown their own last passage, and once they have walked on to the next place a look back is still told from it (in the last run the doors were told barred from the square outside). f1026 tells their narrator only where the ended fact stood | what happens in front of a character on another's turn shown on their own page, which is the multiplayer design's (docs/design/45); and the block of what ended following the character for a while, not the place |
| What ended, told to the narrator (f1026): a fact reworded since it ended is still listed as over beside the new one; of facts that end in the same minute no order is kept; one who learned of a fact only by hearsay is not told | a passage that speaks of an old state as gone when a newer one stands; rarely, the older of two listed | the ending's own order in the store; a rule for which standing fact replaces which |
| A small thing taken up by a name that shares a word with someone present ("a sprig of rowan" beside a character called Rowan), or that the heavy and gear tests know ("a table knife", "a gate key"); of two things lying here that match a name, the first is taken | told as not found, or the other of the two | the name tests of f1014 and f1019 are the engine's one reduction of words: a corpus case for each before any changes |
| The way out by road taking a whole compound line | the walk happens and the rest of the line is dropped | f884, approved 2026-12-06 and not built |
| A person's feelings moved by an improvised act | not moved on the new path | the `changes` field for people, measured, before the key is flipped |
| A simple act rolled because others are in the room, and failed | "Attempt: failure" and nothing done (the staff through the handles one time in three, every candle in the room) | the owner's ruling on what a table does (section 8) |

How it most likely fails live, and the cheap measure of each:

1. **A fact wrongly ended or wrongly kept.** On the held-out scene a line that only climbs past a blocking thing ended its fact
   2 times in 7. An ordinary walk is therefore bound by the engine, never by the ruling; the bench's standing block is the
   measure for the rest.
2. **A yes that leaves nothing, told as done, where the player meant a change** (the class the fixed "could not be settled"
   line was hiding). The judges' "told true" mark counts it in every run.
3. **Custody over-listed**: a tool or a material named in the sentence and listed as left (chalk, twine: 2 lines in 10 on a
   scene the wording never saw). The receipt says what was left, a pick-up takes it back, and a thing listed that the game
   did not move is always told as still with them.
4. **The wider answer moving the verdict.** A field added to the ruling once moved 14 to 16 verdicts of 99. The 99-line corpus
   is run under the key after every change to the answer (section 6.2).
5. **The line never reaching the ruling.** In the baseline the act line of 18 of the 45 scenarios reached it (11 of the 21 of
   classes A and B). The runner counts it in every run.
6. **Where the act ends.** `ends_at` names the part where the act is done about as often as the part the character ends at
   (17 times in 41 on the bench; live, of five walks it made, three were what the line said and two put the character at the
   far side of a way they had only cleared). It moves them only within the place, never through a shut way, and costs no
   time; but a player can find themselves a few steps from where they thought they stood.
7. **A need written where none is.** With the three kinds of `doing` more acts are done, and the ruling asks the world for a
   prop more often (a nail to hang the bell on, a flat stone to skim), sometimes as the wrong kind of thing. The engine makes
   what a need names. The count of things and people made is read off every run (section 6.2).
8. **A long act.** "About an hour" and "half a day" pass as work does: nothing interrupts them, they cost no stamina and are
   not cut at a room's checkout.

---

## 8. For the owner

Nothing here is on `main`, and nothing in play changes while `data/rules/lasting.yaml enabled` is false, except the four
small fixes of item 9, which are faults of today's game. Each item stands as it is until the owner answers it.

### 8.1 What I would ask the owner to decide

| # | The question | What I would do, and why | What stands until then |
|---|---|---|---|
| 1 | Is the measure right? The 45 scenarios, two judges each, and the bars of section 6.1 | Keep the 45 and add to them from play. Replace my bars with the owner's. Read any bar on single scenarios against the noise: two runs of today's game differ by four scenarios each way | My bars, marked as mine |
| 2 | The eight earlier decisions of section 5 | Approve each or send it back; each has its evidence there | The key is off, so none is in play |
| 3 | The bounds of the fact store (`lasting.yaml`: 12 standing at a place, 6 on a person, 16 held by one character, a heap for what facts let go of, 60 days) against "technical limits must never become fictional restrictions" | Keep them: no count ever unbars a way, shows a secret or loses a thing; past a count only bare sentences end, oldest first. The numbers are owed a playtest | As built |
| 4 | People present remember an act they saw (one memory row of weight 1 for each witness) | Keep: it is what makes "the innkeeper saw me bar his doors" true after a reload | As built, key on only |
| 5 | A simple act is rolled about one time in three when others are in the room (the staff through the handles, every candle in the room), and a failed roll means the act is not done | The owner's call on what a table would do; no wording moved it (PROTOCOL3.md section 10). I would not add an engine rule: one that turns a failure whose only stake is being noticed into "done, and seen" is wrong for a theft or a slip past a guard | The ruling's own choice |
| 6 | A ruling can make a small thing real because the player took it up by name (f1019: a pebble, a tuft of fleece), as a ruling's need already does. It never makes coin, a good, a material, gear the game counts, a person, or a thing too heavy to carry; a name the game does not count ("a sword", "a vault key") becomes a plain thing with no stats and no price | Keep, and decide whether such names should be refused: the one test of what the game counts (`holding.counted`) is the place to say so | As built, key on only |
| 7 | Every new line a player reads (8.2) | Read them; they are data | As written |
| 8 | The order of what remains (8.3) | As listed | Nothing is started beyond what section 6.2 says is built |
| 9 | Four fixes to today's game, without the key, each found by the live runs and each with a test: f1011 (a forage's subject is read from either field of the reading: "berries", "mushrooms", "dry wood" or a tool the character does not carry now go to the act's ruling instead of gathering herbs, as a subject in the other field already did), f1012 (the fishing repair mends only a plan that fishes), f1014 (a thing is too heavy by its name, never by where its sentence says it lies), f1020 (a thing carried in hand can be shown, as a pack item can) | Keep all four. f1011 changes the reason and the off arm of the planned f886 (docs/design/77 says so now). f1014 leaves an older fault of the same word list: a name can mislead too ("the door key", "a log book", a thing named "a lantern by the stalls" are heavy). Reading the tag from the last word before the name's first join would mend those and lose others ("a tree stump"); it is the owner's to choose | On the branch; not on `main` |
| 10 | The narrator on ordinary steps: the largest single cause of a page that disagrees with the state, the same with or without the key (section 6.2) | A design of its own, with "told true" as its measure. The cheapest step the evidence supports: the engine's own line on the page for every fact left or ended, as custody already has ("Left at the double doors: ash quarterstaff."), so the page carries the truth whatever the passage says | Not built |
| 11 | f884 (the way out by road that takes a whole line; approved 2026-12-06, not built) | Build it as approved. The unintended-input runs add two cases of it in every run (a purchase and a lighting dropped; pebbles dropped) | As approved |
| 12 | Today's game refuses an ordinary act with an animal for want of a power: its instructions' sentence on `requires` is the one f1018 reworded for the new protocol only (feeding, calling, teaching or calming an animal was given `speak_with_beasts` in about one answer in fourteen on the bench) | Give today's protocol the same sentence, after the 99-line corpus is run on it with the key off | Today's sentence |
| 13 | f1021 keeps what is said to a person (a claim, a promise, a threat, an agreement) as a standing fact on them, where the owner decided on 2026-11-03 that a promise made in words "is remembered as a claim by the one it was made to" and that what townsfolk remember is kept "as their claim ... never as fact" | Approve it as built: the sentence records what was said, by whom and when, never that it is true; the engine judges nothing by it; and the gate that decides whether anything was said to be held to is measured, where today's is eighteen phrases. The other way to keep the decision to the letter is to keep the gate and write today's memory row in place of the fact: the person would still hold the word, and the narrator, the reader and the next ruling would not see it | As built, key on only; with the key off today's row |
| 14 | Coin paid to a person by an improvised act ("I pay a street child two copper to watch the door") | Decide what coin on a person is: paid, owed or held. Until then the coin stays in the purse and the narrator is told so | Not moved |
| 15 | A fault of today's game, with the key off too (five runs of six): "The board says fifteen silver for the wolves. I ask the guild clerk to pay me what is posted." enrolls the character in the guild and takes the 3 silver joining fee (`scenes/world.py join_guild_rewrite` reads "guild" and "pay" in the line) | A fix of its own with its own corpus cases: the repair should need a line that pays the clerk or asks to join, never one that asks to be paid | As it is |
| 16 | `main` was merged into the branch on 2026-12-22. Where main's new rules met this branch's code, three things were reconciled and are listed in the merge commit: the fishing repair again drops a walk the line never says (main's binder test plays one), the two coin moves of a standing fact print their own receipt (main's fence), and a deed the line withholds is answered "You hold off for now." | Read the merge commit; the full suite passes on the merged tree | On the branch only |

### 8.2 The new lines a player reads (all in data, all behind the key)

- When a thing is left as part of a fact, and when it comes back (`data/rules/moves.yaml`): "Left at {where}: {what}.",
  "Back in the pack: {what}.", "Back in hand: {what}."; for a loose thing of the place put somewhere: "Put by at {where}:
  {what}."; for a thing used up in an act: "Used up: {what}."
- Coin (`lasting.yaml receipts`): "Put by: {amount}.", "Back in your purse: {amount}."
- What a fact lets go of: "Left lying here: {what}.", "Now lying loose here: {what}.", "Still hidden here: {what}."
- What a talk left with a person (`lasting.yaml receipts.said`): "Remembered by {who}: {what}", where {what} is the sentence
  the person's reply gave.
- A thing or coin taken by a character who did not leave it: the ordinary lines "Now in the pack: {what}.", "Now in hand:
  {what}." (`moves.yaml`), and "Now in your purse: {amount}." (`lasting.yaml receipts.coin_taken`).
- A walk stopped by what stands (`lasting.yaml refused`): "The way to {name} is shut. {what}" where {what} is the fact's own
  sentence; and "There is no room in your pack for {what}, so it stays where it is."
- When the narrator's passage does not come and a thing was used up (`data/rules/failures.yaml stood.spent`): "You've used
  up {what}.", "That's the last you'll see of {what}. It's used up.", "{what}: used up.", "You no longer have {what}. It's
  spent.", "You use up {what}.", "There goes {what}. It won't be back."
- A player never reads the rest, but it shapes what is written: the headings a narrator, the reader and a speaker are given
  (`lasting.yaml told`), and the lines a narrator is given of a ruled act (`act.yaml leaves.telling`: what is still with
  them, still in this place, in plain sight, not taken up, not reached, did not happen, how much time passed).

### 8.3 What remains, in the order I would build it

Each is a slice of its own with its own measure. The evidence for each is named; none is started.

1. **What a talk leaves, its second part.** f1021 keeps the word. What it cannot yet do (section 7): end a word that was kept
   or taken back, read a deadline or a count as a number, move coin or a thing agreed in speech, and keep a word given to
   several characters at once, by a hire or by the mentor. Each is a field of the reply to bench first, as the gate was
   (`bench/talk/TALK_BENCH.md` section 11.2 lists them).
2. **The reader.** With the doors built, what keeps a line from the ruling is the reading itself: a line read as a handler
   that then runs ("If the guard looks away, I slip past him" read as a theft or a look), a step the reader adds before the act
   ("I pick up the length of driftwood."), an act and a walk or a theft read from the same words, a walk read as a look by the
   reader itself, and the audit's no overruled when the second reading repeats the first. `bench/reader/READER_MISREADS.md`
   lists every such line of the last runs with the reader's own answer and what ran. It is the reader's own measure and
   corpus (docs/design/77), and the first thing I would bench is a closed answer of the reader's on whether its steps cover the
   whole line, shadowed over the 45 scenarios before any engine code reads it.
3. **What a fact holds, taken by an act; a fact on a thing they carry.** Two interface questions the runs raised (section 7),
   each to be benched before any engine code, as every field of the ruling was.
4. **Forces.** A fact with no handler that reads it binds only by being shown: a dark room, a tripline met by whoever passes,
   a creature that follows, a calmed dog that stays calm. One engine question at a time, each with one reader and a startup
   check.
5. **The narrator on ordinary steps** (item 10), and f884 (item 11).
6. **Fights and prices**: a line typed in a fight, a price agreed in speech. Each is a design of its own.
7. **The flip.** When the owner's bars are met: one commit turns the key on and deletes protocol 2 of the ruling with its 30
   change words, as D30 asks.

---

## 9. The evidence folder

`docs/design/80_what_an_act_leaves/` (the session's work copied whole; a path there that begins `session-scratch/` names a probe
or a work file that was not kept):

| Where | What it holds |
|---|---|
| `survey/` | The survey of 2026-12-22: fifteen areas (`S_<area>.md`), a fact check of each against the code (`S_<area>.fc.md`), the critic's pass over all of it with its counts from the live run (`CRITIC.md`), and 101 candidate cases from the play records (`acceptance_candidates.yaml`) |
| `designs/` | Four independent designs written against this checkout (`facts`, `typed`, `offers`, `free`), the brief they were given, and four judges' readings (`judge_model`, `judge_coverage`, `judge_engineering`, `judge_history`) |
| `PROTOCOL3.md` | The interface of the act's ruling as built: instructions, request, grammar, what the engine does with an answer, every iteration and what it taught, what the verdict corpus added, what the live runs changed (section 8), the six fields of f1016 and f1017 (section 9) and the wordings measured after the live runs (section 10), what a talk leaves (section 11: its interface, its rules, what it goes back on) and what becomes of a line's plan under the key (section 12) |
| `bench/` | The bench scripts (`bench2.py`; `study31/` with the study of the six fields, `STUDY31.md`, and the last bench of the fields on three wordings, `bench31_final.py`; `talk/` with the bench of a person's reply, `TALK_BENCH.md`), every arm's answers (`results/`), the logs with each mark (`marks/`; the repository ignores `*.log` and any folder named `logs/`, so every log here is kept as `.log.txt`), the measured instructions and one whole request and schema, and the verdict corpus runs (`verdict_corpus/`) |
| `runs/` | The acceptance runs (base1 to base3, key2 to key10): for each, every scenario's transcript, the summary and the two judges' scores (`judged.json`; key6 was read by hand and has none); the whole records of the baseline (base2), of key7 and of the last run (key10) as archives, each with every model call's request and answer; `untrue_causes.md` and `headline_counts.json` |
| `bench/reader/` | The reader on the 131 typed lines over the last runs (`READER_MISREADS.md`): which lines are read as different kinds of action from run to run, which the judges named, and what ran; made by `reader_table.py` from the runs' records |
| `briefs/` | What each builder was asked for (f1002 to f1021), the fact store as built, and the talk path mapped before its slice (`TALK_PATH_MAP.md`) |
| `THOUGHT_LOG_ENTRY.md` | The entry this session owes the shared thought log, which it could not reach: for the owner to add |
