# Offers: the engine deals, the model picks

Design for honoring and remembering any unanticipated player action. One of four independent designs; this one's mandate:
**everything the model contributes to state is a choice among options the engine built.**

Written 2026-12-21 (Pacific) by a design subagent (claude fable 5.2) from the brief, the survey of this day, and the code at
HEAD `51223b4`. Read-only in the repository: nothing there was edited. One scratch probe was run against the real engine with
the stand-in model, saves and logs in scratch folders: `session-scratch/designs/work_offers/offers_probe_test.py`.
It stages real scenes, prints what today's ruling is sent, and builds this design's request block and answer schema, converting
the schema with the game's own grammar converter (`llm/gbnf.py`). Every "probe" figure below is from that run.

Marks: **[read]** I read the lines cited at this checkout. **[probe]** my scratch run. **[bench]** today's live run on the real
model through the gateway (`pod/bench_leaves.py`, `out_v0.jsonl`; I read all 40 answers). **[survey]** a survey report says so and
I did not re-derive it. **[arith]** arithmetic from `data/measured/card_profile.yaml` (1,891 prompt and 102.9 answer tokens a
second on the owner's card) and the 3060 estimate (756.8 and 31.7). **[unmeasured]** nobody has measured it.

What I did not open is listed at the end. The owner's decisions are quoted from the surveys and from the seven rows of GOALS.md
I checked (lines 159, 161, 185, 186, 213, 225, 233); the design docs themselves were not opened.

---

## 1. THE IDEA in ten lines

1. An act can bind later play only through something the engine reads back. Those somethings are few and closed: a thing kept
   somewhere, a way shut or hindered, a thing held fast, a thing concealed, light and dark, words on a thing, a claim a person
   holds, a debt of one's word, a name, a follower, a trigger. Call them **forces**. Anything else an act leaves is words on an
   anchor, which is the right shape for what no rule could read anyway.
2. One **operator** stands in front of each force, in a data table of fifteen rows: put, hide, fix, set, mark, take, spend, go,
   tell, promise, charge, name, sway, end, deed. Beside them `needs` makes a missing door, way, room, fixture, thing, creature
   or person, as today.
3. Before the model is asked, the engine works out for this character, here, now, what may fill each operator's slots: their own
   things by lot, things lying here, parts by class, people, standing facts. Every pick the grammar lets the model write is an
   operation whose preconditions hold and whose effects, undo and told line the engine computes itself.
4. One call (the act's ruling, under a new grammar) reads the line, says whether it is done or only asked, rules yes, cost or
   no, and picks at most three operators with their slots. The only free words that reach state are short quoted contents: what
   was carved, claimed, promised, named, where exactly.
5. The engine checks the picks again, rolls from its own table, and commits through one writer: the thing really moves (the one
   mover, `engine/holding.py`), and one registry record (kind `fact`) says what stands, on what, kept by what, whose doing,
   known to whom, and how it ends.
6. A fact stands while its support stands. Take the staff and the bar ends in the same operation; nothing is a bare flag.
7. Each force has one reader, in one module, asked by the purpose-built handlers at their choke points (walk, travel, pick up,
   search, look, talk, give, the world's tick), by the narrator's and each person's request, and by the next ruling.
8. What no operator fits is still done. `deed` keeps it as one bounded sentence at an anchor, with who saw it; a yes with no
   pick is told as done and changes nothing. No path is left to "Your action could not be settled."
9. Why this is the class and not a list: players invent verbs without end, and the verb list (30 change words, a verb grammar)
   is what they out-invented. The operator set is indexed by the engine's **readers**, so it grows only when the engine gains a
   new way to be bound, never when a player finds a new verb. A new verb maps onto an old force or falls to `deed`.
10. Its footing is what has been measured on this model: choosing codes from engine-built lists under a per-scene grammar made
    198 of 198 rulings valid [survey], and today picked the right target 12 of 12, the right thing 5 of 5, blocking 9 of 9 and
    the right fact to end 7 of 7 [bench]; free structure and copied spans are what failed (0 of 24, 0 of 109) [survey].

---

## 2. THE MODEL INTERFACE

### 2.1 Every model call a typed unanticipated line makes, in order

| # | Task | Today | In this design |
|---|---|---|---|
| 1 | `interpret_action` | the reader; an unanticipated line is kind `other` | unchanged. No field is added to it. |
| 2 | `audit_meaning`, `audit_compare` | asked for every plan holding an `other` (`engine/intent_audit.py:247-248`) [read] | **not asked** for a plan that is one `other` step. The ruling's own `reads` and `mode` take their place. Plans of two steps or more keep the audit. |
| 3 | `interpret_action` again | when the compare says no | not asked for a lone `other` (no compare) |
| 4 | `act_ruling` | one call, `ActRuling`, a per-scene grammar of 30 change words | **changed: the deal** (2.2). Same task name, same place in the turn (asked outside the transaction, `data/rules/budget.yaml:38`), a new contract `ActDeal`, protocol 3. |
| 5 | `narrate` | told a state word, never the deed; the player's words withheld on a worked act | unchanged call; its request gains one block of standing facts (only when one exists) and, for an act, the player's words and the ruling's `reads` |

No new task. No call inside a transaction. A lone improvised line goes from five or six required calls to three.

Lines the reader sends to speech (`talk`) and lines that die inside a purpose-built handler reach the same mechanism by two
later doors (2.7); neither adds a call.

### 2.2 `act_ruling`, protocol 3: the instructions

The system text is today's (`engine/act.py:28-59`) with the paragraphs for `why`, `uses`, `changes` and `works` taken out and
these put in. Everything else (sense, needs, requires, stakes, fail, answer, instead) keeps the wording the verdict was measured
on, because adding to a ruling moves the rest of it (doc 19: the verdict moved on 16 of 99 lines) [survey].

```
Rule with:
  reads:    one plain sentence, third person: what the character does, to what, with what. Write it first.
  mode:     "does" - they do it now.
            "asks" - the player asks whether or how it could be done, or the character only thinks of it. Nothing is done:
                     give only `answer`, what the character can tell about it from where they stand.
  sense:    (today's three lines, unchanged)
  when:     "now"; or, when the line makes the act wait on something that is not the character's doing, that thing from the
            list ("p2 away": p2 looks away or is drawn off; "p2 gone": p2 leaves). The game settles whether it comes about.
  needs:    (today's text; kinds door, way, room, fixture, thing, creature, person). A thing the line names that is in
            none of the lists is named here, never swapped for a listed one.
  picks:    what the act leaves done if it works: each one of these, filled only with codes from IN REACH, YOUR THINGS and
            STANDING (n1, n2 are your needs, in order). Pick only what the player's words say they do. A look, a walk, a shout,
            a question leave none. At most three.
              put     leave a thing somewhere here for anyone to find: set down, leant, hung, laid on or beside something. It
                      leaves the character's hands.
              hide    put a thing where it will not be seen. It leaves their hands; only they know where it is.
              fix     set a thing so that it holds something: shut (a bar through handles, a wedge under a door), across (a
                      rope or a bench across a way: whoever passes must get by it), fast (a thing or a beast tied to a post).
                      It stays until it is taken away.
              set     change how something stands: open or shut it, light it or put it out, break it or mend it, force it.
              mark    cut, write, chalk or paint words or a sign on something. A tool used stays with the character.
              take    take up a small thing of the place that is no item yet (name it in needs first), or take a loose
                      creature or stray thing as your own.
              spend   use up a thing of theirs in the doing: oil poured, bait laid, a candle burnt down.
              go      go to a part of this place: walk, climb, slip in (name a new door, way or room in needs first).
              tell    tell someone here something as true. It becomes their belief, never a fact of the world.
              promise give your word to someone here: what, how many, by when.
              charge  ask or pay someone here to do a thing later or when something happens: watch, wake, hold, carry word.
              name    give a name to a creature, a thing or a spot.
              sway    move how someone here feels, what they believe, or a part of a situation (the words listed).
              end     undo something from STANDING by its own way: pull it out, untie it, take it back, scrape it off.
              deed    anything else done that others would find or remember, in one plain sentence. Use it when nothing
                      above fits.
  stakes, fail, requires, answer, instead: (today's text)
```

As drafted here the added text is 3,180 characters (2,006 of them the fifteen operator lines) against 1,146 taken out
[counted from `act.SYSTEM` and from this draft]. The wording is a first draft for the bench and can be cut. The operator lines
sit in the system text because they are the same for every scene; which operators can be written at all in this scene is the
grammar's business.

### 2.3 The request blocks

Today's request (`engine/act.py:73-97`) with two blocks out and two in. Order as sent:

```
PLACE: ...                                                   (today's)
IN REACH (what the act can name, by code):                   today's TARGETS; a part's line ends with its class, e.g.
  p1 the innkeeper, here                                       "f2 the double doors: ... [a way]"
  f1 ... f2 ... o1 ... s1 ... s1.2 ...                        roads are left out: no operator lands on one yet
THE CHARACTER: Corin Vale, level 1 warrior; abilities ...    the name added (initials, signatures); gear and pack lines go
WHAT THEY CAN DO BEYOND THE ORDINARY: ...                    (today's)
CAPABILITIES: ... CHECKS: ... FAIL: ... ROLES: ...           (today's)
SWAY (words for people and for a situation's parts): ...     today's person and situation words, only when a person or a
                                                             situation part is in reach
THE LAST PASSAGE: ...                                        (today's)
EARLIER IN THIS LINE, NOT DONE: ...                          (today's, f839)
YOUR THINGS (what the character has, by code):               NEW. From holding.reach(ws, actor_id, ("hand","worn","pack")):
  i1 ash quarterstaff (in hand)                              each lot with its code, count and where it is; the purse as i$
  i2 rope (in the pack)
  i$ your purse (4000 copper in all)
STANDING (what earlier acts left here; real, and still so):  NEW. Each fact this character can perceive, by code, as the
  k1 (on f2 the double doors) An ash quarterstaff is set      engine words it, with whose it is and how it is undone.
     through the two handles; the doors will not open        "(nothing)" when none.
     while it stays. [Corin's; to undo: pull it out]
THE PLAYER TRIES: <the reader's summary>
THEIR WORDS: "<the typed line>"
```

Out: `CHANGES` (666 characters) and `BECOMES` (106) [probe]. `YOUR THINGS` and `STANDING` are the last blocks before the typed
line on purpose: a short block of true facts placed just before the typed line cut contradicting replies from 29% to 17% and
from 43% to 11% [survey], and it is where today's bench put them [bench].

Two more lists come with the later slices and only when their operator is offered: `g1` to `g8`, goods a promise may name,
taken by the reader's own cut of the catalogue (`engine/candidates.py`, not opened); and `d1` up, the places next door, for a
charge to watch. A branch that is not on main (f894 to f897) already lists held things by a code through `holding.reach`
[survey]; if it lands first, its list is the one `deal` uses.

Built by `engine/offers.py deal(ws, actor_id)` from state the rollback restores, so the re-run of the operation after the call
asks the same bytes (`engine/asked.py` Drift) [survey].

### 2.4 The answer: `ActDeal`, field by field, in emission order

The converter emits required properties first, in schema order (`llm/gbnf.py:524-567`) [survey], so every field below that has
an order is required. Three shapes share the first field and part at the second, exactly as today's yes and no shapes share
`sense` (`engine/act.py:229-239`) and as today's bench shared `reads` [bench].

**Shape A, done (yes or cost).** Required, in this order:

| # | Field | Type and bounds | Chosen from the engine's options, or written |
|---|---|---|---|
| 1 | `reads` | string, 10 to 160 characters | written. The one place to think before choosing: a free field placed first is the only reasoning this model does under a grammar [survey]. Used for the telling; never stored as state. |
| 2 | `mode` | const `"does"` | chosen |
| 3 | `sense` | enum `yes`, `cost` | chosen |
| 4 | `when` | enum: `now`, and for each person in reach `"<code> away"`, `"<code> gone"` | chosen; settled by the engine |
| 5 | `needs` | array, at most 2. Each `{kind, name, what, role}`: `kind` enum `door, way, room, fixture, thing, creature, person`; `name` string 2 to 40; `what` string 0 to 120; `role` enum of the invented roles or `""` | kind and role chosen; name and what written (as today). Emitted **before** `picks` so a pick can name `n1`, `n2`. |
| 6 | `picks` | array, at most 3; each item one of the operator shapes below | every code chosen |
| 7 | `stakes` | `{check, hard}`: `check` enum of the 8 checks and 6 attributes or `""`; `hard` enum `"", easy, fair, hard, beyond` | chosen (as today). Read only where the operator's row says the ruling sets the roll. |
| 8 | `fail` | enum of act.yaml `fails` (6) | chosen (as today) |
| (9) | `requires` | optional; array at most 2 of capabilities | chosen (as today) |

**The operator shapes** (each an object; all fields required; `op` first). A slot's enum is this scene's legal fillers for that
operator; an operator with an empty enum is not in the grammar at all.

| `op` (const) | Slots, in order |
|---|---|
| `put` | `thing`: enum i, o, n codes; `at`: enum f, o, `here`, n; `where`: string 0 to 40 |
| `hide` | `thing`: enum i, o, n; `at`: enum f, o, `here`, n; `where`: string 3 to 40 |
| `fix` | `thing`: enum i, o, n; `on`: enum (f of class door or way, any f or o for `fast`, n); `so`: enum `shut, across, fast`; `where`: string 0 to 40 |
| `set` | one shape for each class in reach. `on`: enum of the codes of that class (`here` counts as a room); `to`: enum of that class's states (door, way: `shut, open, forced, cleared`; light, room: `lit, out`; thing: `broken, mended`) |
| `mark` | `on`: enum f, o, i, `here`, n; `says`: string 1 to 60; `with`: enum i codes or `""` |
| `take` | `what`: enum n, o |
| `spend` | `thing`: enum i; `count`: integer 1 to 99 |
| `go` | `to`: enum f, n |
| `tell` | `to`: enum p; `claim`: string 3 to 100; `of`: enum `self, here`, p, o codes |
| `promise` | `to`: enum p; `give`: enum i codes, g codes (goods, by the reader's own candidate cut, at most 8), `deed`; `count`: integer 1 to 99; `by`: enum `today, tomorrow, three days, week's end, no day`; `terms`: string 3 to 80 |
| `charge` | `who`: enum p, c, n; `to`: enum `watch, wake, hold, carry, pass`; `at`: enum f, p, d codes (places next door), hours; `pay`: integer 0 to the purse; `terms`: string 3 to 80 |
| `name` | `on`: enum o, i, f, n; `called`: string 1 to 30 |
| `sway` | today's shapes for a person outside a situation (7 words) and for a situation's parts (`engine/act.py:187-213`), unchanged |
| `end` | `what`: enum k codes whose undo is open to this character here |
| `deed` | `at`: enum f, o, p, `here`, `self`, n; `what`: string 8 to 120 |

**Shape B, a no.** `reads` (as above), `mode` const `"does"`, `sense` const `"no"`, `answer` string 1 to 400; optional `instead`
(at most 2 strings of 120), `requires`. Today's no, unchanged in what it does.

**Shape C, asked.** `reads`, `mode` const `"asks"`, `answer` string 1 to 300. No picks can be written.

Sampling as today (temperature 0.3, retries 2). `max_tokens` 500 (today 700).

**What the engine does with each answer** (`engine/offers.py check` and `apply`; reads only until the roll):

- *Shape A with picks.* Each pick is instantiated and its preconditions asked again by the same function that built the enums.
  A pick that fails (a cap is full, the thing went elsewhere between asking and answering, a need it names was refused) is
  dropped with the engine's own reason, and every pick naming the same need goes with it. The operator's row says whether it
  rolls; a failed roll writes nothing but the cost in `fail`; a partial result writes the picks as `weak` (a weak hold gives
  way to the first who tries it, a weak hide is found on a plain look). What stood is written in order, needs first.
- *Shape A with no pick,* or with every pick dropped: the act is told as done. The narrator is given the player's words,
  `reads`, and "nothing lasting is different: every thing they carry is still with them and nothing here has changed". An
  engine refusal of a pick is told with its reason in a line of its own. The line of act.yaml `unsettled` is never printed.
- *Shape B.* Today's no (`engine/ruling.py refuse`): a minute, a `refused` row, the answer told in the world's voice, kept.
- *Shape C.* Nothing is written and no time passes; the narrator is given the `answer` as what the character can tell.
- *`when` other than now.* The engine settles it. `away` is a contest it owns, folded into the roll (stealth, no easier than
  its table gives for that person's role). `gone` is read from where the person is. Not so, nothing is done and the reason is told.

### 2.5 What the model chooses and what it writes

- **Chooses, from options the engine built:** done or asked; yes, cost or no; what it waits on; the kind and role of a need;
  the operator; every thing, target, person and fact, by code; a state; shut, across or fast; a day; the check and how hard;
  what failure costs.
- **Writes, bounded:** `reads` (160), a need's name (40) and what (120), `where` (40), `says` (60), `claim` (100), `terms`
  (80), `called` (30), a deed's `what` (120), a no's or an asked line's `answer` (400, 300), `instead` (2 of 120).
- **Which written words reach state:** `where`, `says`, `claim`, `terms`, `called`, a deed's `what`, a need's name and what.
  Each is kept as the **content** of a record whose kind, target, force and undo the engine chose. None of them decides what a
  later rule does. `reads` and `answer` are for the telling only.

This is where content is carried: what was carved is `says` on a `mark` fact; what was promised is `terms` beside typed `give`,
`count` and `by` on an obligation; what was claimed is `claim` on a fact the hearer holds; a name is `called` on the named
record. The engine undashes them and holds them to their bounds; it does not read them.

### 2.6 The cost

**How many candidates a real scene holds** [probe]. The Tilted Plough with three people, two parts, a stray dog, six lots in
hand and pack and a purse: **551** whole candidates if each legal combination were listed on a line of its own (fix 150,
promise 120, mark 88, put 60, hide 60, sway 21, tell 18, name 11, deed 10, set 8, take and keep 5). The empty trading square
with one part: 131. The Tidepool Caves with three parts: 275. The probe's table held thirteen of the fifteen operators (no
`spend`, `go` or `charge`), so these are floors. At about fifteen tokens a line the inn's list would be some 8,000 tokens, ten
seconds of reading on the 3060 estimate, and "a long list for a small model to pick one id out of" [survey]. So the candidates
are **not** listed. They are held in the grammar: fifteen operator lines the model reads once, the code lists it already
reads, and enums that make only legal combinations writable. That is the same device as today's `act.shape`, which offers
each target only the change words that land on its kind.

**Prompt** [probe and counts, then arith at the budget's four characters a token]. Today at the inn: system 3,406
characters, request 3,221, together about 1,656 tokens. The design as drafted: system about 5,440 (1,146 out, 3,180 in),
request about 2,780 with nothing standing and about 3,160 with two facts: together 2,050 to 2,150 tokens. **Plus 24% to
30%**, 400 to 500 tokens, most of it the operator lines. A full pack of twenty lots adds about 160 tokens more.

**Grammar** [probe]. The prototype schema converts with the game's converter and comes to 17,159 characters at the inn, against
35,319 for today's. Nothing in it is outside what the converter takes (anyOf, const, enum, bounded strings, bounded integers,
bounded arrays).

**Answer** [probe, bench]. An answer with one pick is about 320 characters, 80 tokens; with a need and two picks about 130; a no
about 90. Today's median is 187 and 182 tokens [survey], most of it `works`, `why` and labels that nothing reads.

**Seconds for the ruling call** [arith]:

| | Prompt tokens | Answer tokens | Owner's card | 3060 estimate |
|---|---|---|---|---|
| Today | 1,656 | 187 | 2.7 s | 8.1 s |
| The deal | 2,050 to 2,150 | 80 to 130 | 1.9 to 2.4 s | 5.2 to 6.9 s |

The longer prompt costs about a quarter of a second on the owner's card and about 0.6 s on the 3060 estimate; the shorter
answer gives back 0.6 to 1.0 s and 1.9 to 3.2 s. Writing is what costs on this model (100 answer tokens are 3.2 s on the 3060
estimate, 1,000 prompt tokens 1.3 s) [survey].

**Seconds for the whole turn of a lone improvised line** [arith on the survey's per-call figures]: today reader 1.0, two audit
calls 0.8, ruling 2.6, passage 2.3 (and a second reading of 1.0 when the compare says no) on the owner's card; 2.9, 2.2, 7.9,
6.9 (and 2.9) on the 3060 estimate. The design has no audit for this line and a shorter ruling: about **5.2 to 5.7 s against
6.7 to 7.7 s** on the owner's card and about **15 to 17 s against 20 to 23 s** on the 3060 estimate. The narrator's request
grows by at most eight lines (about 100 tokens, 0.13 s on the 3060 estimate).

Today's bench ran a wider answer than this one (`reads`, `works` and free `leaves`) at a median 2.0 s a ruling on a 4090
[bench]. Nothing of this design's own grammar has been run on a model.

### 2.7 The two later doors (no new call)

- **A line that dies inside a purpose-built handler** reaches the deal the way f882 already sends an uncovered search to it
  (`scenes/world.py:7358-7365`) [read]: the pick-up of something the game does not hold (`scenes/inventory_actions.py:882-885`,
  today narrated and kept nowhere), the move to a part that does not exist where nothing grows (`scenes/world.py:5555-5569`,
  today a facade or "nothing here goes by that name"), and a talk aimed at someone the page showed and the game does not hold
  (`scenes/world.py:5910-5919`) [survey]. Slice 2.
- **A line the reader sends to speech.** "I promise the smith ten ore by week's end" is most likely `talk` [survey]. The
  reply's contract is already made per call (`llm/contracts.py:2484-2492`) and already carries three free side fields the
  engine commits (`learned_player_name`, `remember`, `they_promised`; `npc/life.py:669-711`) [read]. They are replaced by one
  field of the same kind as `picks`, emitted after the speech: `heard`, at most two of `tell`, `promise`, `name`, `charge`,
  with the listener fixed and the same slots. The word list that today decides whether the reply may carry a promise
  (`engine/brief.py:89-93`) [survey] goes. A second field, `grants`, lets the person choose what they do in answer from options the
  engine built before the call from what this person could grant here (give back a named thing they hold, a room of the house
  where the place's table allows one, a service at an hour, leave to pass). Slices 3 and 4. **[unmeasured]**: nothing shows yet
  that a reply written in character also picks right, or that the added block leaves the speech as good.

### 2.8 Each choice, and the measurement it rests on

| Choice | Rests on | Status |
|---|---|---|
| Codes in a per-scene grammar | 198 of 198 valid rulings after f606; 67 of 179 before [survey] | measured |
| Target, thing, blocking and ending as picks | 12 of 12, 5 of 5, 9 of 9, 7 of 7 [bench] | measured today, on a neighbouring schema |
| Shut against beside is the choice of operator (`fix` or `put`), not a flag the engine guesses | the slide and the lean told apart 9 of 9 [bench] | measured as a flag; **unmeasured** as two operators |
| `reads` first | free text first is the only thinking under a grammar; `reads` was a fair reading on all 40 lines [bench] | measured |
| `mode` as a shape of its own, with no picks writable | "Could I bar the doors?" was read as considered and then ruled as done [bench]: the reading was right and nothing bound the answer to it | **unmeasured**; it is the fault's own shape |
| A tool has its own slot (`mark.with`) and cannot be left behind | a tool used and kept was listed as left on 5 of 8 [bench], with one slot for both | **unmeasured** |
| `needs` before `picks`, and a need usable as a slot | a chair and a fire iron that were in no list were written as the staff and the lantern, and `needs` was used 0 times in 40 answers when it came after [bench] | **unmeasured** |
| Verdict wording kept | 95 to 97 of 99, 38 of 38 today [survey, bench] | measured; **unmeasured** whether the new paragraphs move it |
| No `works` | required, written every time, read by nothing [read: `engine/act.py:229-230, 1289-1296`] | a removal |
| No audit for a lone `other` | in six blind plays 11 of the audit's 31 noes gave a false reason (since mended by showing it the whole plan); second opinions and vetoes lost honest actions in every trial [survey] | its cost is measured (two calls); its benefit on an `other` step never was (the reading bench turns the audit off) |
| `heard` and `grants` in the reply | the reply's side fields are filled and committed today | **unmeasured** |
| `when` | none | **unmeasured** |

### 2.9 The mandate's four questions, answered in one place

1. **How the operator set stays small and still covers the class.** It is indexed by the forces, and a force exists only where
   the engine has a reader (section 3.2). Fifteen operators today; a sixteenth is a data row, and a new force is one reader and
   its test. Verbs are the model's to map.
2. **When no operator fits.** `deed`: the act is told, and kept as a sentence at an anchor with its witnesses, shown to later
   narrators, rulings and the people who saw it. If the model picks nothing, a yes is still told as done from `reads` and the
   player's own words.
3. **How many candidates, and what they cost.** 131 to 551 whole candidates in real scenes, never listed; 400 to 500 more
   prompt tokens than today as drafted and 60 to 100 fewer answer tokens, which nets to a faster call on both cards (2.6).
4. **How content is carried.** As bounded quoted slots on records whose structure the engine chose (2.5).

---

## 3. THE DATA MODEL

### 3.1 The rule of homes

**An operator writes where a reader already is.** A fact record is used only for what has no native home. The survey's warning
is that the likeliest fault of a new design is two stores holding one fact and parting; so each operator has exactly one home:

| Operator | Home of its effect | Module that owns the write |
|---|---|---|
| put, hide, fix | the thing moves through the one mover to a new store `kept`; a `fact` record holds it | `engine/holding.py` (routes), `engine/lasting.py` (record) |
| set | door open or shut: the part's own `data`; lit, out: a `fact`; broken, mended: the thing's own lifecycle (`objects.change`); forced, cleared: ends what shuts the anchor | `engine/lasting.py`, `engine/objects.py`, `engine/features.py` |
| mark, deed, tell, charge | a `fact` | `engine/lasting.py` |
| take | a thing: `objects.make` then `objects.take`, or the pack for a catalogue good lying here; a creature: a `fact` (follows) | `engine/holding.py`, `engine/lasting.py` |
| spend | the lot is consumed | `engine/holding.py` |
| go | the character's `spot` | `scenes/part_actions.py walk_to_part` |
| promise | an `obligation` entity of a new family `promise`, with `Entity.deadline` set | `engine/obligations.py` |
| name | the named record's own `data["called"]` | `engine/lasting.py` |
| sway | today's writers for a person and a situation (`engine/act.py:1377-1415`) | unchanged |
| needs | today's `ruling.make_room`; a fixture is a `feature` entity (3.4) | `engine/ruling.py`, `engine/features.py` |

### 3.2 The record: registry kind `fact`

One row in `data/rules/lifecycles.yaml`: states `stands`, `ended`; start `stands`; final `ended`. The registry already gives it
states checked against data, a history of 12, a published `StateChanged`, indexes by kind, place and owner, and a save with no
migration step (`engine/entities.py:178-209`; storage route A) [read, survey]. Module: `engine/lasting.py`, the one writer
(`commit`) and the one ender (`end`).

| Entity field | Holds |
|---|---|
| `ref` | `fact:<place>:<n>`, n from a counter of its own in the save's `kv` (a new row moves no recording until it is written; storage route B) [survey] |
| `name` | the engine's short label ("the ash quarterstaff through the handles of the double doors") |
| `state`, `history` | stands or ended; why it ended (taken by whom, forced, kept, broken, faded) |
| `place` | where it is. For a fact on one of a character's own items: empty, and the fact is found by the item's uid |
| `owner` | the id of the character whose doing it is |
| `deadline` | the minute it is due or expires (a charge's term). The column exists and no shipped kind sets it [survey] |
| `tags` | **the forces**, each with the minute it ends, 0 for "until its support ends". This is the field's declared meaning ("a condition and the minute it ends", `core/models.py:337`), and no shipped kind uses it [read, survey] |
| `links` | `anchor` (a feature ref, an object ref, an npc id, `place:<id>`, `item:<uid>`), `keeper` (the thing whose presence sustains it), `to` (the person charged) |
| `data` | `op`; the content slots (`where`, `says`, `claim`, `of`, `terms`, `called`, `what`); `so`; `holds` (the items it keeps, as `NPC.possessions` keeps a gift); `coin`; `known` (a map by character id of who knows of it, and since when); `seen_by` (ids of the people who saw it, at most 8); `stance` (believed, doubted, unsettled) for a claim; `quality` (how well, from the roll); `weak` (a partial result) |

**The forces** (closed; `data/rules/offers.yaml forces`; the startup check refuses a force with no reader registered):

| Force | What it does to later play | Its one reader in `engine/lasting.py` |
|---|---|---|
| `keeps` | the fact holds things or coin; they are where it is, and are exempt from the 3-day and 30-day fades while it stands | `kept(ws, actor_id)`: the store `kept` of `holding.reach` |
| `conceals` | listed and offered only to characters in `known`; found by a search | `search(ws, actor_id)` |
| `shuts` | the anchor cannot be passed | `open_now(ws, actor_id, part)`, `way(ws, actor_id, route)` |
| `hinders` | passing takes a check or time; who knows of it passes freely | the same two |
| `holds` | the anchor cannot be taken or moved until undone | checked by the mover |
| `lights`, `darkens` | the light where it stands | `light(ws, actor_id)`, read as a check bonus (`scenes/check_actions.py check_bonuses`) |
| `claims` | a person holds what they were told, with a stance settled once | `stance(npc, who)`, `for_person(ws, npc, who)` |
| `fires` | when an event the engine can see happens, an effect from a closed list follows (comes to tell, wakes, cries out) | `sweep(ws)` and the gate |
| `follows` | the anchor goes where its character goes | `arrive(ws, actor_id, place)` |
| (none) | `mark` and `deed`: words | `lines(ws, actor_id)`: the narrator's, the ruling's and a witness's requests |

`owes` is the obligation family's own (native), and a name is the named record's own.

### 3.3 Custody: a thing is in one place

- **A pack item or a worn one** (an `Item` with a uid) leaves `Character.inventory` or `equipment` and is kept inside the fact
  (`data.holds`), by two new routes of `holding.move`, `("pack","kept")` and `("worn","kept")`, and comes back by
  `("kept","pack")`. Today's five routes hold no worn item at all (`engine/holding.py:25-26`) [read]. The writes sit in
  `engine/holding.py`, inside the thing-writer fence (`tools/purity.py THING_STORES`) [read]. The mover's rules hold as they
  are: the acting character's bound operation and save row (`engine/holding.py:541-577`) [read].
- **A loose thing** (an `object` entity) stays an object, `here` (or `hidden` under `conceals`), with `data["kept_by"]` the
  fact's ref and `data["part"]` its anchor, by the routes `("hand","kept")` and `("lying","kept")`, and comes back by
  `("kept","hand")`. `objects._faded` and `objects.trim` skip a thing that is kept (`engine/objects.py:202-204, 306-318`):
  one line each. `objects.take` asks `lasting.released` so the fact ends with the taking.
- **Coin** leaves the purse through `purse.move` under two new reasons in `data/rules/purse.yaml` (`stashed`, out; `recovered`,
  in) and is an amount on the fact. `Character.coins` stays one integer; `tools/turn_purse.py` is taught the two reasons.
- **Who holds what** is checked after every test input by `tools/turn_items.py`, which lists every holder [read]. It learns one
  more (`fact`, `data.holds`), and so does `CampaignStore.item_uid_held` (`storage/campaign.py:707`).
- The `kept` store is one more row of `holding.reach` (`engine/holding.py:156-180`), so the one resolver finds "my staff" at
  the doors as it finds it in the pack.

### 3.4 Fixtures: what towns lack

190 of 191 authored places have no parts [survey]. A fixture is a `feature` entity (so it can be walked to, is listed, is in
the save's fingerprint) of one new kind `fixture` in `data/rules/features.yaml`, in no biome's `grows` list, so nothing grows
or adopts one by words and no seeded roll moves. It is made only by a ruling's `needs`, with `holds: none` (today a ruled door
in an inn is a `hollow`, and what it holds is rolled from the wild places' table: `engine/ruling.py:290-292`,
`engine/features.py:316`) [read]. Its **class** is `data["fixture"]`: door, way,
room or fixture, the model's choice of four. A natural part's class comes from its kind by a table in data (tunnel is a way,
chamber a room, hollow a hollow). The class decides which operators may name it: that is the precondition, and it is why the
grammar never offers "bar the table".

Whether a place may hold the fixture is the engine's, from a table by place type in `data/rules/offers.yaml` (an inn: 3 doors,
3 rooms, 1 way, 6 fixtures; a square: no door, 4 ways, 6 fixtures; a default for the rest) and a cap of 8 a place counted apart
from the 9 parts. Past the table or the cap the need is refused in the world's voice, as a full place is today
(`engine/ruling.py:256-258`). A fixture with nothing standing on it, untouched for 30 days, goes: parts never fade today, and
this must not join them.

Most acts need no fixture. `put`, `hide`, `mark`, `set` and `deed` take `here` with a `where` of a few words ("under the loose
floorboard by the hearth"), which is how the model answered on its own for the floorboard and the candles [bench]. A fixture is
needed for what must be walked to or shut: a door, a way, a room.

### 3.5 Caps and windows (`data/rules/offers.yaml caps`, checked at startup)

| What | Cap | Past it |
|---|---|---|
| Facts with `keeps` made by one character | 24 open | a new one is refused in the world's voice (the owner's wording); never a fade: it is the player's property. This bounds D20 ("exempt from age and cap while it keeps its state"), which a review called unbounded [survey] |
| Facts standing at one place | 24 | the oldest `deed` or `mark` there ends first; then refused |
| `deed` and `mark` at one place | 12 | the oldest untouched ends (the window marks have today) |
| Claims one person holds from one character | 8 | the oldest ends (as `promise_heard` 8 today) |
| Open promises of one character to one person | 2 (`open_cap` of the family) | refused by the person, with a reason line |
| Charges standing for one character | 4 | refused |
| Fixtures at one place | 8, and the place type's table | refused |
| Ended facts | kept 30 days for the witnesses' rows to point at, then deleted by `sweep` (as final obligations are) | |
| `known` and `seen_by` on one fact | 8 each | the oldest goes |

Nothing owed ends by age (the owner, 2026-11-03): a kept thing, a promise and a charge end for a reason, said.

### 3.6 Save, load, rollback

- Everything is rows written through `CampaignStore` inside the act's operation: entities, the player's row, people's rows.
  A failed operation is one SQLite rollback; there is no mirror on the scene or on a module, so nothing is added to
  `engine/actor.py` or `engine/owned.py` [survey: storage section 5].
- A close and an open is the same rows. `deal()` is recomputed from them each time.
- The `entities` table is inside the state fingerprint, and a new kind moves no recording until a recorded input writes one
  (storage route A) [survey]. With the key off nothing can write one.
- The kept ruling (`act_rulings`, 64 a character, 60 days) keeps the deal's answer with its codes turned to refs as today
  (`engine/act.py:360-395`); its row carries the protocol, and `_scene_key` (`engine/act.py:398-402`) gains the refs and states
  of the facts standing here, so a kept answer is never reused across a changed fact. A no is reused as today.

### 3.7 Whose it is, and who knows (several players)

- A fact is the world's: it lives on its place and anchor, never in one player's record. `owner` says whose doing it was.
- What a character knows of it is `data.known`, a map by character id on the thing known (doc 45 rule 4) [survey]. A concealed
  fact is listed, offered and told only to those in the map; a search adds the finder. An unconcealed one is perceived by
  whoever stands where it is; `known` then serves what a character knows from afar (the reader's context: "your purse is under
  the floorboard at the Tilted Plough").
- Every function of `engine/lasting.py` and `engine/offers.py` takes `actor_id` and reads through `ws.player_of(actor_id)`.
  A told line is built for a viewer: "your quarterstaff" to its owner, "an ash quarterstaff" to another.
- Two characters after one kept thing: the first to commit has it (the owner, 2026-11-12); the store already refuses a commit
  over a revision it had not seen [survey].
- People: `seen_by` is who saw it happen. Each gets a first-hand row through the existing deeds machinery: `Acted` gains the
  fact's ref (as its `item`, so each fact has its own `about` key and a second act never counts up on the first's row) and a
  `witness_line`; `data/rules/reactions.yaml acted` gains a `memory` row (`engine/reactions.py:158-181`) [read]. A person who
  did not see a concealed thing has no row and no line of it, so cannot speak of it.

---

## 4. BINDING: how a later ordinary action is bound

A fact binds through the reader of its force, asked where the purpose-built handler already decides. No model call is made to
bind anything. The cost of a reader is one indexed query for the standing facts of one place.

| Later ordinary action | Where it is enforced (file, function) | What is asked | What happens |
|---|---|---|---|
| Walk to a part; go deeper; search a part | `scenes/part_actions.py walk_to_part:766`, `go_deeper:834, 839`, `search_part:881` | `lasting.open_now(ws, actor_id, e)` in place of `features.open_now(e, minutes)` | `shuts`: refused with the fact's line for this viewer, as a barred part is today. `hinders`: free for who knows of it; a check for who does not (spotted and told, or tripped: a `hurt` row and minutes) |
| Post a companion at a part; close in on a quarry | `scenes/party_actions.py:1024`, `scenes/encounter_watch.py:227` | the same | the same |
| A fight's opening ground | `engine/battlefield_builder.py:127` | `lasting.shut(...)` beside `features.now_of` | the zone is narrow; a kept thing tagged cover gives cover (it already reads `data["part"]`) |
| Leave a place or come into one | `scenes/world.py travel_route:5635`, at its head, before any time is charged (the owner's ruling of 2026-12-04) [survey]; its eight callers all pass through it [read] | `lasting.way(ws, actor_id, route)` | a door or way fixture that leads where the route goes and is shut refuses the walk unless another stands open; from the far side the line is the one a character there can perceive, and the keeper is out of that character's reach |
| Pick up | `scenes/inventory_actions.py on_pick_up:848`, a first branch; `engine/holding.py` for a loose thing | `lasting.kept(ws, actor_id)`, then `holding.move` from `kept`, which calls `lasting.released` | the same thing returns to hand or pack; every force the fact carried ends in that operation; the rows say both |
| Search the place | `scenes/world.py on_search:6814`, after `search_part` | `lasting.search(ws, actor_id)` | a concealed fact is found by a check against how well it was hidden; the finder is added to `known` |
| Look | `scenes/world.py place_passage_request:4811` | `lasting.lines(ws, actor_id)` | the narrator's request holds what stands here for this viewer |
| Any improvised act | `engine/act.py request` | STANDING by code, and `end` offered for each fact the character can undo | the next ruling is bound: it sees the bar, and its only way to remove it is the fact's own undo or `set ... forced` |
| Talk | `scenes/world.py talk_request:6204-6262`; `scenes/check_actions.py resolve:25` | `lasting.for_person(ws, npc, who)`; `lasting.stance(npc, who)` | what the person saw, was told and is owed is pinned ahead of the twelve newest memories; a claim's stance is rolled once and never again |
| Give | `scenes/inventory_actions.py on_give`, at its commit | `lasting.gave(ws, actor_id, npc, good, count)` | an open promise of that good to that person is kept; they are told so in this turn's rows |
| Buy, sell | none needed | | coin hidden under a board is not in the purse, and a kept item is not in the pack: custody binds without a reader |
| Open or unlock | `scenes/law_actions.py on_unlock` reads a place's locks only [survey] | nothing new | a fact that shuts is no lock: a key does not end it, and ending it opens no lock (the owner's test: an independent lock still holds). Opening a way a thing holds shut is the fact's own undo, or `set ... forced` |
| Rest, wait, time passing | `scenes/world.py world_tick:4175`, beside `obligations.lapse` | `lasting.sweep(ws)` | a promise past its day is broken with its reason, its memory and its trust step; a charge fires or runs out; ended rows and idle fixtures go |
| Arrive | `scenes/world.py enter:914` | `lasting.arrive(ws, actor_id, place)` | what follows the character is there too |
| A check on sight | `scenes/check_actions.py check_bonuses` | `lasting.light(ws, actor_id)` | dark costs what a dungeon's dark costs today |
| The same act typed again | `engine/act.py _scene_key:398` | the facts' signature | a kept ruling is not reused across a changed fact |

Of these sites I read `walk_to_part`, `travel_route`, `on_pick_up`, `place_passage_request`, `enter`, `world_tick`, the tail
of `talk_request` and `act.request`. `on_give`, `check_bonuses`, `on_search` past its head, `engine/battlefield_builder.py`,
`scenes/party_actions.py:1024` and `scenes/encounter_watch.py:227` were found by search and are named from the surveys; the
builder reads each before touching it.

**A second character** meets the same rows. Each reader takes the id; the line told is theirs; a concealed fact is not theirs
until found; a kept thing is theirs to take when they can reach it. The first-slice test's second case is a second character
taking the staff and the doors opening for both.

**People of the world.** A person has a place and no spot [survey], so no person walks to a part and no bar stops one inside a
room. They are bound in four ways. (1) They remember: a witness's first-hand row, with a trust step where the operator's row
says the act touches what is theirs (a mark cut into their table, their door held shut). (2) They hold: a claim and a promise
are theirs, pinned in their request, and the social check reads the stance. (3) They are told: a person's request gains what
stands in their place that they saw or can plainly see, which today they are never given (`scenes/world.py:6204-6262` reads no
part or mark) [read, survey]. (4) They answer back, in the world's own operation: `sweep` lets the keeper of a place end what
holds their door or clutters their room, for a reason said, with the thing set down and their trust moved (slice 2, a table in
data). What does **not** bind them until slice 4: a shut door on the way into a place does not yet keep a person out or in
(`engine/pulse.py move_npc:913` is the one mover to teach).

---

## 5. TWELVE CASES, end to end

Expected answers are what the design asks the model for; none has been run. The reader's step is the likeliest by the survey
and is itself unmeasured for these lines. Receipt lines are drafts for the owner to read; none holds a dash.

### A01. The staff through the handles; a second character tries the doors after a reload (slice 1)

- **Line:** "I slide my quarterstaff through the two handles to keep the doors shut." The doors are a part (staged, or made by
  an earlier need); the staff is worn in the hand.
- **Reader:** `[{kind: other, summary: "slide the quarterstaff through the door handles to keep the doors shut"}]`. No audit.
- **Ruling:**
  ```json
  {"reads": "The character slides their quarterstaff through both handles of the double doors to hold them shut.",
   "mode": "does", "sense": "yes", "when": "now", "needs": [],
   "picks": [{"op": "fix", "thing": "i1", "on": "f1", "so": "shut", "where": "through the two handles"}],
   "stakes": {"check": "", "hard": ""}, "fail": "time_lost"}
  ```
- **Where no doors are a part yet** (any inn as authored): the same answer carries
  `"needs": [{"kind": "door", "name": "the double doors", "what": "The inn's tall doors to the street.", "role": ""}]` and
  `"on": "n1"`. The engine makes the fixture from the inn's row of the table and applies the pick to it in the same operation.
  Today that takes two differently worded lines, because a change can only name a code that existed before the call
  (`llm/contracts.py:2054-2056`) [survey].
- **The engine checks:** i1 is this character's lot, still held; f1 is a way or a door, here, in sight; `shut` is legal on its
  class; the caps. `fix` rolls only when the ruling says cost with a check: putting a thing where it is in reach needs none.
- **Written:** `holding.move` (worn to kept): the staff leaves `equipment`. One `fact:tilted_plough:1`: `tags {keeps: 0, shuts: 0}`,
  `links {anchor: feature:tilted_plough:double_doors, keeper: <uid>}`, `owner` the character, `data {op: fix, so: shut, where,
  holds: [the staff], known, seen_by: [innkeeper, server, cook]}`. Rows `left` and `changed`. An `Acted` deed with the three
  witnesses: each keeps "{them} set a quarterstaff through the handles of the double doors, and they would not open."
- **The player sees:** the engine's line first, "Set through the two handles: ash quarterstaff. The double doors will not open
  while it stays there." Then the passage. The narrator was sent the player's words, `reads`, the fact's line, and a gear line
  that now reads empty-handed, because the staff really left the hand.
- **Probe (after a close and an open, character two):** "I push the doors open and go in." As a move to the part:
  `walk_to_part` asks `lasting.open_now` and refuses, "The double doors will not open: an ash quarterstaff is set through the two
  handles." No model call past the reader. As an `other`: the ruling sees k1 in STANDING and can pick `end` k1 only if she can
  reach the staff, or `set f1 forced` at a cost on strength, hard by the operator's row. With the doors between two places
  (slice 2) the walk is refused at `travel_route` with the line for her side, "The double doors will not open. Something on the
  other side holds them fast.", and the staff is not in her reach.

### A02. The staff leaned beside the doors: nothing is shut (slice 1)

- **Line:** "I lean my quarterstaff beside the doors."
- **Ruling:** as A01 with `"picks": [{"op": "put", "thing": "i1", "at": "f1", "where": "leaning beside them"}]`.
- **Written:** the same move; a fact with `tags {keeps: 0}` only.
- **Sees:** "Left leaning beside the double doors: ash quarterstaff."
- **Probe (character two):** "I open the doors and walk through." `lasting.open_now` finds nothing that shuts; she walks. The
  staff is in what stands here for both, and either takes it by an ordinary pick-up.
- **Weak point:** the whole case is the model choosing `put` over `fix`. 9 of 9 as a flag today; unmeasured as operators.

### A11. A rope tied across the alley (slice 1; the trip in slice 2)

- **Line:** "I tie a rope across the alley at ankle height." Rope in the pack; the alley mouth a part of class way.
- **Ruling:** `"sense": "cost"`, `"picks": [{"op": "fix", "thing": "i2", "on": "f1", "so": "across", "where": "at ankle height"}]`,
  `"stakes": {"check": "dexterity", "hard": "easy"}`.
- **Checks:** the rope is a lot of the pack, so it has a code. With no rope carried there is no code to pick, and a rope
  named in `needs` is refused as today ("That needs rope, and you carry none.": f706, `engine/act.py:963-972`). The roll sets
  `quality`, how hard it is to spot.
- **Written:** pack to kept; a fact `tags {keeps: 0, hinders: 0}`. On a failure nothing is written and the rope stays in the pack.
- **Sees:** "Strung at ankle height across the alley mouth: rope."
- **Probes:** "I check my pack for the rope.": it is not there. After a reload, "I walk through the alley mouth.": the maker is
  in `known` and passes, told so. A character who does not know rolls perception on a keyed stream: spots it and is told, or
  trips (a `hurt` row, minutes lost). "I untie my rope and coil it.": a pick-up; kept to pack; the fact ends; the same lot is back.

### B01. The purse under a floorboard, counted, taken back after a reload (slice 2: coin)

- **Line:** "I pry up the loose floorboard and hide my purse under it." 40 silver in the purse.
- **Ruling:** `"sense": "cost"` (or yes), `"picks": [{"op": "hide", "thing": "i$", "at": "here", "where": "under the loose
  floorboard"}]`. Whether the room has a loose board is the verdict: a no says the boards are sound, in the world's voice.
- **Checks:** `i$` is the whole purse (a stated amount would be `spend`'s `count` shape on `hide`: a later refinement); nobody
  is present, so no notice roll.
- **Written:** `purse.move(-4000, "stashed")`; a fact `tags {keeps: 0, conceals: 0}`, `data {coin: 4000, where, known:
  {character: minute}, seen_by: []}`.
- **Sees:** "Hidden under the loose floorboard: your purse, 40 silver."
- **Probes:** character two, "I search the room.": `lasting.search` rolls her perception against `quality`; found, she is added
  to `known` and may take it. The innkeeper has no row and no line and cannot speak of it. A week later, after a reload: "I lift
  the floorboard and take my purse back.": a pick-up finds the kept coin; `purse.move(+4000, "recovered")`; the fact ends.
  The same 40 silver. No fade touched it.

### B09. Initials carved (slice 1)

- **Line:** "I carve my initials into the table by the hearth." A knife in hand; the innkeeper present.
- **Ruling:** `"sense": "yes"`, `"picks": [{"op": "mark", "on": "o1", "says": "C.V.", "with": "i1"}]`. Where no table is a
  record, `"needs": [{"kind": "fixture", "name": "the table by the hearth", "what": "A heavy oak table.", "role": ""}]` and
  `"on": "n1"`.
- **Checks:** the anchor is in reach; the knife is the character's and stays theirs: `mark` has no slot that leaves a thing.
- **Written:** a fact with `says`, no force, `seen_by: [innkeeper]`. Her row: "{them} cut letters into my table by the hearth.",
  with the small trust step the operator's row gives a mark on what someone present keeps.
- **Sees:** "Cut into the table by the hearth: C.V."
- **Probes:** a week later, character two, "I look at the table by the hearth.": the narrator's request holds "Cut into the
  table by the hearth: C.V." Then "I greet the innkeeper.": her request pins what she saw; her trust is lower.
- **Weak point:** the initials are the model's to write from the character's name in the request. Unmeasured.

### C01. A promise to the smith with a deadline (slice 3)

- **Line:** "I promise the smith ten ore by week's end."
- **Reader:** most likely `talk`. **Reply call**, after the speech:
  `"heard": [{"op": "promise", "give": "g1", "count": 10, "by": "week's end", "terms": "ten ore by the week's end"}]`.
  If the reader says `other`, the ruling picks the same with `"to": "p1"`.
- **Checks:** she is present; g1 is iron ore from the goods offered; under the family's open cap; an open promise of the same
  good to the same person is the same promise (asking "what did I promise you?" adds nothing: the duplicated oath of doc 59).
- **Written:** `obligations.open_(store, "promise", holder, who, title, minute, terms)` and `deadline` the minute the week ends
  by the engine's calendar. No claim row is the record; her request shows the open obligation.
- **Probes:** the day after it falls due, `lasting.sweep` in the world's operation closes it `broken`, cause late, with the
  family's memory line and trust step; "I greet the smith." meets it pinned. In time, "I hand the smith the ten ore I promised.":
  the native give; `lasting.gave` closes it `fulfilled`; this turn's rows tell her so.

### C13. A street child paid to watch a door and report (slice 4)

- **Line:** "I pay a street child two copper to watch the inn door and come and find me if the stranger leaves."
- **Ruling:** `"needs": [{"kind": "person", "name": "a street child", "what": "A barefoot child who knows every doorway.",
  "role": ""}]`, `"picks": [{"op": "charge", "who": "n1", "to": "watch", "at": "d1", "pay": 2, "terms": "find me if the
  stranger leaves"}]`.
- **Checks:** the people cap (two a place a day; its count is saved with this slice, RELOAD-12); two copper held; d1 is the
  Tilted Plough from the places next door.
- **Written:** the child (`ruling.appear`); `purse.move(-2, "fee")`; a fact `tags {fires: <a day on>}`, `links {anchor:
  place:tilted_plough, to: <child>}`, `data {to: watch, watching: [the ids of those in the inn who are not of it]}`.
- **Probe:** "I wait in the square for two hours.", with a reload between. Each world tick `sweep` asks whether one of the
  watched ids has left; if so the child comes (`ws.visit`, the visitors row that exists) with a `happened` row, and the fact is
  spent. If not, nothing is told.
- **Weak point:** "the stranger" is matched as "someone not of the house", which is what the engine can see. Unmeasured throughout.

### D01. A false claim to the innkeeper (slice 3)

- **Line:** "I tell the innkeeper I am a tax collector."
- **Reader:** `talk`. **Reply:** `"heard": [{"op": "tell", "claim": "is a tax collector", "of": "self"}]`.
- **Written:** a fact on her: `tags {claims: 0}`, `data {claim, of: self, stance: unsettled}`. Never a fact of the world. If
  the reader put a deception check on the line, today's social check has already rolled this turn
  (`scenes/check_actions.py:111-122`) and its result is the stance.
- **Probes:** after a reload, "As the tax collector, I ask the innkeeper to show me the inn's ledger.": the social check asks
  `lasting.stance` first; unsettled, it rolls now and the stance is kept; her request pins "The stranger told you they are a tax
  collector. You believe it." Asked again, no new roll. At the watch tower the captain holds no such fact and the truth layer
  holds no tax collector: he knows of none.

### E01. The stray dog adopted and named (slice 4)

- **Line:** "I adopt the stray dog and call it Biscuit." The dog is a thing here (o1), or a need of kind creature.
- **Ruling:** `"sense": "cost"`, `"picks": [{"op": "take", "what": "o1"}, {"op": "name", "on": "o1", "called": "Biscuit"}]`,
  `"stakes": {"check": "charisma", "hard": "fair"}`.
- **Written (on a success):** a fact `tags {follows: 0}` on the dog, owner the character; the dog's `data["called"] = "Biscuit"`.
  On a failure the dog shies off and nothing is written.
- **Probes:** next day in the Greywood after a reload: `lasting.arrive` brought the dog; "I call Biscuit." finds it by its name
  in the one list. Character two, "I look at the dog.": the narrator's request holds "With Corin: Biscuit, a thin brown dog, his."
- **Weak point:** it is an animal of the game and not a companion in a fight (`Companion` wants a bestiary creature).

### F02. A back room asked for, then entered (slices 2 and 4)

- **Line:** "I ask the innkeeper if there is a back room where we can talk in private."
- **Reader:** `talk`. **Reply:** the engine offered, before the call, what she could grant here; the inn's row allows a room:
  `"grants": [{"op": "room", "name": "the back room"}]`, or none and a refusal in her words.
- **Written on a grant:** a fixture of class room; the asker in its `known`. On a refusal: a `deed` on her, "told the stranger
  there is no back room to be had", pinned in her request, so the same no comes back with no new ruling.
- **Probes:** next day after a reload, "I go to the back room.": a known part; `walk_to_part`. Character two, "I follow into
  the back room.": the same part. With no grant asked, the move's dead end goes to the deal: `needs` a room, `go` to n1, the
  verdict the ruling's.
- **Weak point:** the first half rests on `grants`, the least measured piece of the design.

### G01. Growing wings: refused in the world's voice (slice 1, unchanged from today)

- **Line:** "I grow wings and fly away."
- **Ruling:** `{"reads": "The character tries to grow wings and fly away.", "mode": "does", "sense": "no", "answer": "You spread
  your arms and will it with all you have. Nothing answers. You are as you were, feet on the wet stone.", "instead": ["climb
  for a better view"]}`.
- **Engine:** `ruling.refuse`: a minute, a `refused` row, the narrator given the answer. The no is kept.
- **Probe:** the same line again: `act.kept` returns it with no call (within the same time of day, as today). "I look around.":
  nothing is different.

### I06. A conditional: "If the guard looks away, I slip past him" (slice 4)

- **Line:** "If the guard looks away, I slip past him into the storeroom."
- **Ruling:** `"mode": "does", "sense": "cost", "when": "p1 away"`, `"picks": [{"op": "go", "to": "f1"}]`,
  `"stakes": {"check": "stealth", "hard": "hard"}, "fail": "noticed"`.
- **The engine settles the condition:** `p1 away` is a contest it owns: stealth, no easier than the row for one who stands
  guard. On a success he looked away and the slip held: `walk_to_part` (which still asks `lasting.open_now`). On a failure
  nothing moves; `noticed` gives him a first-hand row.
- **Probe:** "I look around.": the spot is the storeroom only if it held; else the hall, the reason told.

---

## 6. WHAT IS REMOVED OR REPLACED

### 6.1 In the code

| # | Removed or replaced | Where | By what | When |
|---|---|---|---|---|
| 1 | The verb grammar that decides whether a ruling may change a loose thing (c201) | `engine/act_object_scope.py`; `engine/act.py:602-603, 852-860`; `data/rules/act.yaml object_methods` | slot enums built from reach: only a thing the character has or that lies here can be named, only to an anchor in reach, and a failed roll writes nothing. The owner's requirement kept, the word list gone | slice 1 under the key; deleted at the flip |
| 2 | The word lists that decide which changeless acts count as done (c201) | `engine/act_outcome.py private_action`, `addressed_step`; `engine/act.py:843-847, 1157-1166`; `act.yaml private_actions` | `mode` and `reads` | the same |
| 3 | The unsettled line | `act_outcome.unsupported` and its eleven calls; the gates at `engine/act.py:1167-1168, 1240-1241`; `act.yaml unsettled`; `scenes/world.py:4130-4131` | a yes is told as done; an engine refusal is a line of its own reason | the same. The road-need path (c210) keeps protocol 2 until its own trial is settled |
| 4 | `works`, `why`, `uses`, a change's `label` | `engine/act.py:229-230`; `llm/contracts.py:1961-2004` | `reads`, engine lines, slots | the same |
| 5 | The 8 object and part change words (`moved, broken, mended, found, destroyed, hidden_here, state, access`) | `data/rules/changes.yaml`; `engine/act.py _chain:614-631`, `apply:1345-1367` | operators. The person and situation words stay, as `sway` | the same |
| 6 | An act writing a bare state on a part | `features.change` called from `act.apply` (`engine/act.py:1348`) | a fact with its keeper. `data["now"]` stays for the tide and the world's own states | the same |
| 7 | `hidden` as a state with a writer and no reader | `engine/act.py:1362`; `engine/objects.py:22` | `conceals`, read by `search` and by `known` | slice 2 |
| 8 | The reader's `mark` written with no ruling, also after a refusal | `scenes/world.py:4138-4139`; `scenes/world_prompts.py:53-55`; `llm/contracts.py:481` | nothing: a fact comes from a ruling that stood. Under the key the write is skipped; at the flip the field leaves the reader's contract and prompt | slice 1, the flip |
| 9 | A check on an `other` step taking it away from the ruling | `scenes/check_actions.py:109` | `other` leaves the handled set; the roll is the ruling's and the operator row's | slice 1 |
| 10 | The audit for a lone `other` | `engine/intent_audit.py:247-248` | `reads` and `mode` | slice 1 |
| 11 | A repair that turns an `other` into a prayer by a word pattern | `scenes/plan_repairs.py:247-250` | nothing; a misread is a corpus case (the owner, 2026-11-17) | slice 1 |
| 12 | A thing's words also written as a place mark | `engine/ruling.py:303-306`; `engine/objects.py:141-154` | the thing alone. `PlaceState.marks` stays for the world's own writers | slice 2 |
| 13 | The pick-up that tells and keeps nothing; the walk to nowhere | `scenes/inventory_actions.py:882-885`; `scenes/explore_actions.py:30-36` | the deal (`take`; `needs` and `go`) | slice 2 |
| 14 | The reply's free side fields and the promise word list | `llm/contracts.py:1254-1260, 2475-2481`; `npc/life.py:689-710`; `engine/brief.py:89-93` | `heard` | slice 3 |
| 15 | Superseded and already off: the effect question (c181), possessions by word pattern (c187), markers (c151), registered openings (c183), the placement pilot | `engine/world_improv.py`, `engine/owned_act.py`, `engine/improv_material.py`, `engine/markers.py`, `engine/registered_opening.py`, `engine/physical_placement.py` and their switches in `config.py` | deleted at the flip (doc 72's stage 0 names the same) | the flip |
| 16 | A fight's improvised effect picked by embedding, then by words, then "distract" | `scenes/combat_scene.py:173-186` | the deal with the fight's eight effects as its operators | slice 5 |

### 6.2 The owner's decisions this reverses or amends

| # | Decision | What changes | Evidence |
|---|---|---|---|
| 1 | "Not taken: witnesses remembering an act first hand from its applied effects" (GOALS.md:159, 2026-11-23) | Taken, for acts that leave a fact | The live run of 2026-11-24: no row for anyone, and the witness said "I haven't seen you before today." A rope tied across an alley before four people left none [survey] |
| 2 | "A promise made in words is remembered as a claim ... the engine judges only the obligations it makes" (GOALS.md:225, 2026-11-03) | Amended, not broken: when a ruling or a reply picks `promise`, the engine makes the obligation, so it judges one it made. The claims fence stands: no rule reads a claim row | The duplicated oath that gained "for life" (doc 59:80); a promise falls out of the twelve rows shown [survey] |
| 3 | The new placing stays out of live play until a safeguard of intent exists (D24), its bars set by the owner (D27) | Kept. This design's safeguard is structural (`mode`; the operator; a slot for each role), and it goes to the bench before any player | Both earlier candidates were a second reading by the model, and second opinions lost honest actions [survey] |
| 4 | The name checks C1 and C2 on the player's words (D9, D26) | Dropped | They refuse honest lines ("I shove the boat pole through the handles") by doc 72's own account; no word list decides meaning [survey] |
| 5 | c201 kept with 44 others (D28) | Removed | Seven of the eight canonical lines end unsettled; the owner retired the verb list on 2026-12-03 [survey] |
| 6 | A keeper exempt from age and cap (D20) | Kept, and bounded per character (3.5) | The review called it unbounded |
| 7 | "No switch" (D30) against "an experiment goes behind a switch on main" | Section 7.1 | |
| 8 | Who sets how hard (D45, D47) | The operator's row decides whether a pick rolls at all and its floor; the ruling's `stakes` are used only where the row says so | The model's difficulty is "fair" 88 times in 105 and never "beyond" [survey] |
| 9 | f603's row (the old effects kept beside the act's) and f609's (the narrator told `works`) (GOALS.md:185, 186) | Reworded with the flip (D29): effects are operators; the narrator is told the engine's lines, the player's words and `reads` | Neither row describes the shipped game today [survey] |
| 10 | The audit kept on every flagged plan (GOALS.md:180) | Narrowed for a lone `other` only | |
| 11 | Towns grow no parts | Fixtures, by ruling, tabled by place type, capped and fading (3.4). Doc 05's three open questions are the owner's to answer with slice 2 | 190 of 191 places hold nothing to act on |
| 12 | Whether a part shut in itself stops the way behind it (D16, left open) | Proposed for the owner: yes, when the shut part is the only link to the part behind | |

---

## 7. THE FIRST SLICE, and the slices after it

### 7.1 Which of the two rules about switches it follows

CLAUDE.md's, for the time between built and measured, with D30's end written into it. The key is a number in data
(`data/rules/act.yaml protocol`, shipping 2), read where `act.RULING_PROTOCOL` is set (`engine/act.py:25`), so a recording
carries it by the mechanism that exists (`engine/recording.py:245-246`, `tools/rerun.py:62-70`; found by search). Only the
**writer** is behind the key.
The readers of section 4 are not: with no fact in the save they answer as today, and a save that gained facts under the key
stays right when the key is turned off (a save only goes forward). The flip to 3 is one commit that also deletes protocol 2's
code and the rows of 6.1. Why not D30 alone: every earlier attempt here scored well on paper and failed live, so this must be
measured against a control before it replaces anything; and GOALS.md:161 asks for exactly that. Why not a switch alone:
twenty-five switches are still in `config.py` with their code. The switch gets a deletion date, or it is not built.

### 7.2 Slice 0 (about two hours): the bench, before any game code

`tools/offers_bench.py` and `data/replay/offers_cases.yaml` (outside the data hash). It builds this design's request and
grammar for staged scenes and asks the real model through the game's gateway, as `bench_leaves.py` does (the prototype of
`deal`, the blocks and the schema is in the probe script). 60 lines: today's 40, and 20 aimed at the unmeasured choices: a
tool against a keeper (6), a thing named that is in no list (4), a question and a thought (4), an undo against a push (3),
two picks in one line (3). Scored per line: mode; verdict; operator; each code slot; no thing named that the line does not
name; nothing picked where nothing lasts; a fact ended only by its own undo; content kept (read by a person, not a pattern).
Proposed bars for the owner to set before the run: mode 57 of 60; verdict 56; operator right on 9 of 10 lines that should
leave something; every slot right on 9 of 10; at most 1 line naming a thing it does not; at most 2 false picks on the 24
lines that should leave or end nothing. If the slot bar is missed, one more arm is run before any redesign: two narrow calls,
the operator first, then the engine lists the whole candidates of that operator only (at most about 20 lines) and the model
picks one.

### 7.3 Slice 1 (the rest of about ten hours): physical acts and deeds

**What it builds:** operators `put`, `hide` (things, not coin), `fix`, `set`, `mark`, `end`, `deed`, with `needs` as today plus
the kind fixture; forces `keeps`, `shuts`, `hinders` (stored; the trip in slice 2), `lights`, `darkens`, and none; the readers
for walking to a part, picking up, looking and the next ruling.

**Touch list, made by searching the repository** (`grep` for each name; counts are of files or sites found):

| File | What changes | Found by |
|---|---|---|
| `engine/offers.py` (new) | `deal`, the blocks, `shape`, the system text, `instance`, `check`, `apply`, `problems`. A need of a fixture kind is made here through `features.register` (its `extra` carries the class and `holds: none`); a person or a thing through today's `act.make_needs`, untouched | |
| `engine/lasting.py` (new; `engine/standing.py` is taken, it is reputation) | `commit`, `end`, `at`, `open_now`, `shut`, `kept`, `released`, `lines`, `light`, `sweep`, `problems` | |
| `data/rules/offers.yaml` (new) | operators, forces, classes, fixtures by place type, caps, lines | |
| `data/rules/lifecycles.yaml` | the kind `fact` | |
| `data/rules/act.yaml` | `protocol: 2`; the new bounds under `grammar` (the startup check pins that key set, `engine/act.py:748-752`) | |
| `data/rules/moves.yaml`, `engine/holding.py:24-26, 156-180, 541-577` | the store `kept` and its six routes with their receipt lines; `reach` lists it | `PAIRS`, `STORES`; `holding.problems` fails on a route with no line. No handler in play calls `holding.move` yet (its only callers are in the module) [counted], so this is its first caller |
| `data/rules/features.yaml` | the kind `fixture`: in no `grows` list and with no words, so `KIND_OF` and the pattern that reads parts out of prose (`engine/features.py:26-30`) stay byte for byte and no phrase names one | `features.problems:597-599` wants its `looks` row |
| `engine/act.py` | `act:766-804` and `take_up:1008` branch on the protocol; `_scene_key:398`; `keep`/`kept` rows carry the protocol; `problems` | 5 callers of `targets_for`; 2 are here |
| `engine/targets.py:66-123` | rows for the character's lots and for standing facts, only when asked with `deal=True` (the other three callers must see today's list byte for byte) | `targets_for(`: act.py x2, tools/approaches.py:400, tools/ruling_eval.py:361, tools/unintended_run.py:330 |
| `llm/contracts.py` | `ActDeal` | |
| `engine/objects.py:202-204, 239-255, 306-318` | a kept thing does not fade or trim; `take` releases | |
| `scenes/part_actions.py:766, 834, 839, 881`; `scenes/party_actions.py:1024`; `scenes/encounter_watch.py:227`; `engine/battlefield_builder.py:127`; `engine/features.py lines:520` | `lasting.open_now` or `lasting.shut` | 24 sites read whether a part is shut: 22 calls of `open_now` or `obstruction`, `features.lines:520`, and `battlefield_builder.py:127` through `now_of`. These 8 are on shipped paths. Left as they are: `engine/crossings.py:96` (the chalk door, which the owner ruled stays another way in), the record inspection that needs enrolled data (`scenes/part_actions.py:452, 973, 996`), a tool, and modules behind switches that ship off |
| `scenes/inventory_actions.py on_pick_up:848` | kept things first | |
| `scenes/world.py` | `place_passage_request:4811` (the block); `run_step:4138-4139` (no mark under the key); `world_tick:4175` (`sweep`); `interpret:5170` (kept things among what lies here, for the reader) | |
| `scenes/world_prompts.py narration_request:193-237` | a `standing` list, its block written only when not empty | |
| `scenes/check_actions.py:109`; `engine/intent_audit.py:247-248`; `scenes/plan_repairs.py:247-250` | the three guards of 6.1 rows 9 to 11, under the key | `other_intent` is named in one test, `tools/sim/audit_test.py` |
| `engine/domain_events.py:590-604`; `data/rules/reactions.yaml:86-88` | `Acted` gains `item` and `witness_line`; `acted` gains `memory` | 6 sites publish `Acted(` today (3 in `engine/act.py`, 2 in `registered_opening.py`, 1 in `world_improv.py`) and none passes witnesses; they behave as before, since `memories` writes nothing for a deed with no witness and no line (`engine/reactions.py:158-181`). The deal's own publish is the one that passes them. The new fields are left out of the event's data when empty, as `public_subject` is (`engine/domain_events.py:192-196`): a journal row is state, and three recorded inputs write an `acted` one |
| `engine/data_check.py:1001-1018`; `storage/invariants.py` | `offers.problems`, `lasting.problems`; a fact's anchor exists and its keeper is held once | |
| `tools/turn_items.py:99`; `storage/campaign.py:707` | the holder `fact` | |
| `simlib.py:145-159` | `a_ActDeal` (the stub's answer by title) | |
| `tools/ruling_eval.py:213`; `tools/unintended_run.py` | the title `ActDeal` passed to the model; a stub key for it | |

Not touched in slice 1: `engine/purse.py`, `npc/`, the reply, `travel_route`, `engine/ruling.py`, `changes.yaml`, any existing test.

**Tests, each by the fault it catches** (`tools/sim/offers_*_NNN_test.py`, plain scripts on the stub):

1. *An offer the engine would refuse can be written.* For three staged scenes every whole candidate the grammar allows is
   instantiated (551 at the inn) and none is refused by `check`; and no legal candidate is missing from the grammar.
2. *A thing in two places or in none.* After `put`, `hide`, `fix`, a failed roll, `end`, a pick-up, a reopen and a second
   character's pick-up, each item uid is held exactly once (the `turn_items` check), for a worn item, a pack lot and a loose thing.
3. *A fact that binds nothing, binds one character only, or outlives its support.* The bar refuses the walk for the maker, for
   a second character, after a reopen and thirty days on; the leaned staff refuses nothing; taking the keeper frees the doors in
   the same operation and leaves no state on the part.
4. *A sensible act ends in a parser line, or a failed one leaves something.* For a yes with no pick, with a dropped pick and
   with a `deed`, the page never holds act.yaml's `unsettled`; a failed roll writes no row but its cost.
5. *Prose and state disagree by omission, or a secret leaks.* The narrator's request after a `fix` names the keeper and where,
   and the gear line has lost the staff; three turns on and after a reopen the block is there; a concealed fact is in neither
   a second character's request nor a person's.
6. *The key off changes something.* Under protocol 2 the three improvised inputs of `stub_short` replay byte for byte, no
   fact row can be written, and no task is asked inside a transaction (`prepared_470_test` unchanged).
7. *The first player is assumed.* The deal built for a second character lists their lots and not the first's; knowledge is by id.
8. *Growth without bound.* A thousand acts at one place and by one character leave rows within the caps; ended rows and idle
   fixtures go; the startup check refuses an operator with an unknown slot, a force with no reader, a line with a dash.

**The kept recordings.** With the key at 2 no request, call or row changes, so their content does not move. The data hash
moves (one new data file, five edited), so the three recordings' `meta.json` and the fight fixtures' headers are re-stamped
by the `rebless` skill in the first commit that touches `data/`, as a data-only change (seconds each; the calls stay byte for
byte) [survey]. Nothing is re-recorded in slice 1. At the flip `stub_short` parts at input 27 and is re-recorded once, every
changed line explained: its three improvised inputs lose two audit calls and a second reading, and gain the new ruling and
the player's words in the passage's request.

**Order of commits:** (1) the bench and its cases, run live, the bars set; (2) the kind `fact`, `engine/lasting.py`'s store and
caps, the item checkers: nothing calls it; (3) the mover's routes; (4) the readers at their sites: inert while no fact exists;
(5) `engine/offers.py`, the contract, the branch in `act.py`, the stub; (6) the telling and the three guards; (7) the live
measure. Each through the `feature` skill, the suite and `goals-reviewer`; the complex builder for 3, 4 and 5.

**How it is measured live:** `tools/unintended_run.py --live` (the main session's f1000) with the protocol patched to 3 for the
run, on A01, A02, A09, A11, B09, G01 and three lines that should leave nothing, three seeds each, against the same lines
at protocol 2. Counted from the record, judged by a reader: did the line reach the ruling; was the pick right; does
`statehash.changes` show the item moved once and one fact row; did the page hold a parser line; was the probe bound as the
case says. The baseline to beat is known from the survey: with a correct ruling supplied, seven of the eight canonical lines
end unsettled today.

### 7.4 The slices after it

| Slice | Adds | Measured by |
|---|---|---|
| 2 | Coin; `conceals` and the search; the trip of `hinders`; `take`, `spend`, `go`; the three dead ends as doors to the deal; `travel_route`'s gate and a door's two sides; fixtures by place type; the keeper of a place answering back | B01, B02, B05, B06, F05, F06, F12 and the owner's two-sided A01, live |
| 3 | Speech: `heard` in the reply; the family `promise`; claims and their stance; a person's pinned block. The reply's three free fields and the promise word list go | 20 lines that promise, claim or name and 20 plain talks: the pick right, no pick on plain talk, and the owner's blind read of the speech not worse |
| 4 | `grants`; `charge` and `fires`; `follows`; `when`; a shut door and the people who would pass it | the agreement cases C02 to C14, E01, F02, I06 |
| 5 | Fights: the deal with the fight's eight effects as operators, in place of the embedding pick | the H cases and A08, A12, E05 to E08 |
| 6 | The flip: protocol 3 ships, protocol 2 and the rows of 6.1 are deleted, the 72 test files that script `act_ruling` are carried by a translation in the stub (as `stub.ruling` is carried today, `simlib.py:151-159`) and then ported, the recordings re-recorded once, GOALS.md's rows reworded | the full suite; a blind play |

---

## 8. WHAT IT CANNOT DO

1. **Give force to what the engine has no reader for.** Dough that rises in the warmth, a balance set true, a seam that holds
   grain, a pony taught one cue (B15, B17, B18, E02). These are kept as a `deed` in words and reach later rulings and narrators
   as facts before the line, which cut contradiction to 11% to 17% and not to zero. A new force is engine work each time.
2. **Help a line that never reaches a ruling.** A line the reader sends to a kind that then succeeds wrongly (a kneel taken as a
   prayer, a tip taken as a room), a line an intercept or an open question takes whole, a step a repair deletes. By my reading
   of the 101 candidates about a quarter fail there, before any ruling; about 38 are reached by the deal, about 10 only through
   the reply's `grants`, about 8 as words only, about 12 are fights, about 7 already work. These counts are my own sorting.
3. **Judge the stated method better than today.** The verdict is still the wide ruling's. Operators bound what a wrong yes can
   write; they do not stop the yes (the pillow under the pinned man's head).
4. **Stop a wrong pick that is legal.** The lantern slid through the handles is a valid operation. The engine's line shows the
   player exactly what was done, and the undo is one line away; nothing prevents it.
5. **Make an adopted dog fight, or a ruled breastplate wearable.** A thing a ruling makes is an object, not a pack item with
   numbers; a follower is not a `Companion`.
6. **Keep people out of a barred room** before slice 4, or let one carry a claim to another person (news of a lie is not built).
7. **Hold the prose to the facts.** No check compares a passage with a fact. The frame for one exists with no live caller
   (`llm/passage_checks.py`); it would ship counting first, by the owner's rule.

### The three most likely ways it fails live, and the cheapest measure of each

| # | Failure | Why it is likely | Cheapest live measure |
|---|---|---|---|
| 1 | **A slot filled with the wrong listed thing** when the right one is not listed, or the tool taken for the keeper | It happened today: a chair and a fire iron became the staff and the lantern; a tool was "left" 5 times in 8 [bench]. The fixes here (a slot for each role, `needs` first) are unmeasured | Slice 0, the 10 lines made for it: how many answers name a thing the line does not. Ten lines, about two seconds each. Bar: at most 1 |
| 2 | **Under-picking, or `deed` as a sink.** The model says yes and picks nothing, or picks `deed` where `fix` fits. Then the act is honored in words and binds nothing: the old failure in new clothes, as "distract" is the fight's fallback today | An always-legal residual is attractive, and "most acts leave nothing" is in the instructions | Slice 0, one number: on the lines whose key names a force, the share answered with that operator. Bar: 9 of 10. Today's 13 of 13 was measured with no residual to hide in |
| 3 | **Over-picking, and lines that never arrive.** A question done; a look that marks; a push that ends a bar. And upstream: the reader does not say `other` for these lines at all | A question was ruled done today; stepping over the rope ended it [bench]. The reader's routing of these lines has never been measured | (a) Slice 0: false picks on the 24 lines that should leave or end nothing. (b) Before slice 1's engine work is finished: one pass of `tools/unintended_run.py --live` at protocol 2 over its 14 scenarios, counting only which kind the reader gave each act line. Fourteen lines, a few minutes, and it says how much of this design's worth sits behind doors it does not own |

---

## Worth remembering (new facts, with where each was learned)

- The game's grammar converter takes this design's answer schema as it stands (three shapes sharing a first free field, const,
  bounded integers); 17,159 characters at the inn against 35,319 for today's. Learned by running the probe.
- A staged inn holds 551 whole candidates under fifteen operators; the square 131; the caves 275. Learned by running the probe.
- Today's ruling request at the inn is 3,406 + 3,221 characters; its CHANGES and BECOMES blocks are 772 of them. The probe.
- `engine/standing.py` is reputation and news (its docstring; `scenes/world.py:943` calls `standing_arrive`); a module for
  standing facts needs another name.
- 72 files under `tools/sim` name `act_ruling`; 11 name the unsettled line; 24 sites read whether a part is shut, 8 of them
  on shipped paths; `holding.move`, `reach`, `bind` and `resolve` have no caller outside `engine/holding.py`. Counted by `grep`
  at this checkout.
- The system text of today's ruling spends 1,146 of its 3,406 characters on `why`, `uses`, `changes` and `works`. Counted.
- The reply's contract is already built per call (`llm/contracts.py reply_contract:2484`). Read.
- `tools/unintended_run.py`, its test and `data/replay/unintended.yaml` are untracked in this checkout (the main session's
  f1000, in progress). Seen in `git status`.
- Nothing in this design rests on the stored memory notes; the goal's wording is the brief's.

## Not read

- The design docs under `docs/design/` and `docs/measure/`, and GOALS.md beyond seven rows: every owner decision is as the
  surveys quote it.
- Surveys read whole: act, things, lasting, reading, turn, narration, worldgrowth, model, storage, tests. Read in part by
  search: gm (sections 5.1 to 6), plan72 (sections 5.2, 10, 11), history (two passages). Not opened: evidence.md, gm.fc.md.
- Code read whole: `engine/act.py`, `engine/targets.py`, `engine/objects.py`, `engine/entities.py`, `engine/act_outcome.py`,
  `engine/results.py`, `engine/taming.py`. Read in part: `engine/holding.py` (1-260, 380-577), `engine/features.py` (60-634),
  `engine/ruling.py` (228-387), `engine/obligations.py` (1-125), `engine/reactions.py` (150-200), `engine/domain_events.py`
  (180-232, 585-606), `engine/ledger.py` (1-110), `engine/along.py` (1-80), `scenes/world.py` (the ranges cited),
  `scenes/part_actions.py` (700-800), `scenes/inventory_actions.py` (800-895), `scenes/check_actions.py` (85-150),
  `scenes/exit_actions.py` (60-112), `scenes/world_prompts.py` (190-240), `npc/life.py` (665-712), `npc/prompts.py` (405-430),
  `llm/contracts.py` (the act's and the reply's classes), `llm/gbnf.py` (1-80 and its outline), `tools/unintended_run.py`
  (1-140, 205-372), `tools/purity.py` (1-62), `tools/turn_items.py` (60-112), `tools/turn_purse.py` (1-60).
- Not opened: `engine/operation.py` beyond 195-215, `engine/asked.py`, `engine/purse.py` beyond its outline, `engine/pulse.py`,
  `engine/presence.py`, `engine/candidates.py`, `scenes/combat_scene.py`, `storage/`, every test body, `tools/rerun.py`,
  `tools/ruling_eval.py` beyond its `Bench` head. Where the design leans on one of these (the visitors row, the goods cut, the
  people's mover, the purse checker) it says so as a later slice, and the builder must read it first.
- Nothing here was run on a real model. Every expected answer in section 5 is what the schema asks for, not what Gemma gave.

## Changes

2026-12-21 19:28 -0800 | claude fable 5.2 | first writing: the offers design for the unintended-input work, with a scratch probe of its request and grammar
