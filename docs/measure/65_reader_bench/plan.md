# Plan: the reader bench (doc 65, section 7, step 1)

**Written by Claude Code (Fable 5.2) on 2026-12-02, for the owner, who asked for it ("Draft the plan").** Branch
`codex/trial-62`. I wrote doc 65 and recommended the offer list this bench tests, so read this as leaning favourable.

**Status: a draft for your approval.** Nothing here is built and nothing has been run. This file changes no code. The bench
needs two small tools (tools only, no engine code, no data edit) and one GPU window of under an hour. Neither starts without
your yes.

**Marks**, as in doc 65: `[measured]` from the code or a run, with the file; `[read: Sn]` an outside source of doc 65's
section 10; `[mine]` my judgment, untested.

---

## 1. The question

**Can the 12B choose the right thing and the right kind of action when it is given the whole list of what is here, each
entry with a short code, and may only answer with codes from that list? And does the answer get worse as the list gets
longer?**

That is the first of doc 65's "what would change my mind". The offer list rests on it.

The bench also answers two smaller questions on the way, at almost no extra cost:
- **How often does today's cut hide the right answer?** The reader's candidates are cut by shared words and an embedding
  score before the model sees them `[measured: engine/candidates.py]`. This count needs no card.
- **Does today's reader do better or worse with the cut switched off?** That is new question N3 of doc 65.

**What it does not test.** Whether the engine can build the list. What happens after the choice (binding in the game, the
ruling, the die, the page). Judging a freeing (that is step 2, and waits on your question 6). Holds. More than one player.
A human player. The 3060: the run is on your card, and its seconds are your card's seconds.

---

## 2. What I read to make this plan

- The trial's own plan and tools for the relief check, as the pattern to follow: `docs/measure/62_trial/relief-check-plan.md`,
  `tools/relief_game_check.py`, `tools/relief_bench.py` `[measured]`.
- The reader's call: `scenes/world.py interpret` (line 4808 on), `engine/candidates.py`, `engine/targets.py`,
  `engine/actions.py`, `scenes/road_reading.py`, `llm/gateway.py generate` `[measured]`.

Four things in the code shape the design.

1. **The reader's whole lists already exist inside `interpret`, just before they are cut.** `wares_all`, `abilities_all`,
   `pack_all`, `recipes_all`, `buyers_all` and `stash_all` are built in full and then passed through `cand.catalogue`; places
   go through `cand.places`; people who are elsewhere go through `cand.people_elsewhere` `[measured]`. A tool can stand in
   for those three functions, record what they were handed, and so get the whole lists from the game's own code without
   copying any of it.
2. **Things lying here are not in the reader's lists at all.** They are in the ruling's list (`engine/targets.py`: parts of
   the place, things lying here or carried, roads, situations) and not in `interpret`'s `[measured]`. This is the "two lists"
   gap of doc 65, seen in the code. The whole list for this bench is therefore the reader's uncut lists joined with the
   ruling's list. Both come from the engine.
3. **Nothing in the engine says which actions a thing offers.** I wrote in doc 65 that the offer list could lean on
   `engine/actions.py`. On a closer read its `takes` field means coin or goods, not kinds of target `[measured]`. So this
   bench does not test "pick an action the thing offers". It tests the simpler shape doc 39 describes: a kind from the 41,
   and the things the step names, by code.
4. **A lesson from the trial.** Its first bench ran outside the game on another llama.cpp and another request path, held no
   line of plain help, and had a prompt two sentences shorter. It was 2 wrong of 96. Run L0 then asked the same check through
   the game's own path and missed its bar `[measured: relief-check-plan.md section 2, relief-l0.md]`. So this bench goes
   through the game's own gateway, on the game's own server, as `tools/relief_game_check.py` does.

---

## 3. The design

### 3.1 Scenes

Five scenes, each a saved start made without a model, the way `tools/road_rescue_live.py --prepare-only` makes the trial's
road stops `[measured]`:

| Scene | Why |
|---|---|
| A town street | people, ways out, places known |
| A seller's stall or shop | wares, stock, buyers: the longest lists the game has |
| A road stop with a traveler in need | the built hold; the trial's own prepared start |
| A wild place with things lying on the ground and parts of the place | the roadside sword's kind of case |
| A fight | the lute on the spiders. **Only if** a fight's typed lines go through this reader; the survey says. If not, the fight is left out and named as not covered |

Each start is kept by its hash, as the trial's are.

### 3.2 The whole list for a scene

Built by a tool from the game's own code on the opened start: `interpret`'s lists before the cut (people here and elsewhere,
places, wares, abilities, pack, recipes, buyers, stash) joined with `targets_for`'s rows (parts, things lying here, roads,
situations). Each entry gets a short code and keeps the engine's own line of text and its lasting ref. Nothing is added by
hand. If a thing a player would name is in neither list, that is recorded as a finding about the engine, not patched in.

### 3.3 Lines

- **Who writes them.** A fresh Sonnet session that has not seen doc 62, doc 64, doc 65, this plan, the lists or the repo.
- **What it is shown.** Only what a player would see. There is no narrated page without a model, so a second fresh session
  first writes a short stand-in page for each scene from the tool's dump (what is there, in plain words, no codes). This is
  a weakness and section 8 says so.
- **What it writes.** 24 lines for each scene, as a player would type them: about two thirds ordinary, a third unusual, one
  in six with two or three steps, short forms and typos allowed. With five scenes that is 120 lines; with four, 96.
- **You read them before they are frozen.** That is your rule for pre-written player lines: they must read as a person
  wrote them.

### 3.4 Labels

Two fresh sessions label apart. Each gets the scene's whole list with its codes, the table of the 41 kinds with their notes
(`engine/actions.py`), and the lines. Neither sees the other's labels, the arms' prompts, or this plan. For each line: its
steps in order; for each step, its own words, every kind that would be right, and the codes of the things it names. A thing
the line names that is not on the list is marked "not here". A step the labeller is unsure of is marked "torn".

A line is **agreed** when both labellers split it into the same steps, name the same codes for each step, share at least one
kind for each step, and neither marks it torn. The right kinds for a step are the ones both gave. Bars count agreed lines
only. The rest are reported apart. Lines and both sets of labels are committed before any run.

### 3.5 Arms

| Arm | What the model is sent | What it may answer |
|---|---|---|
| **A. Shipped** | The game's own `interpret` request, untouched: lists cut as today | Today's plan: a kind and free-text slots |
| **B. Shipped, cut off** | The same request with the three cutting functions passing everything through | The same |
| **C. Codes, whole list** | The shipped instructions for the kinds, a short paragraph on codes, and every entry of the whole list with its code | Steps of: the step's own words, one kind, up to three codes. The grammar allows only codes on the list |

Arm C is run five ways, to see length and order:
- **C-whole**: the whole list, in the engine's order. This is the arm the main bar reads.
- **C-half** and **C-20**: about half the list, and 20 entries. The right entries are kept and the rest are drawn at random
  with a fixed seed. Short lists made this way are easier than a real short list, so they are an upper mark, not a result.
- **C-reversed**: the whole list in reverse order.
- **C-whole again, twice**: to see how much the same call varies.

Every arm uses the game's task `interpret_action`, its temperature (0.2), its answer cap and its server slot `[measured]`.
The words of arm C's added paragraph are written once and frozen before the run.

### 3.6 Counting

- **Arm C.** A step is right when its kind is one of the right kinds and its codes are exactly the labelled codes. A line is
  right when it has the labelled steps, in order, each right, and no step added.
- **Arms A and B.** A step is right when its kind is right and each labelled thing is named in a slot, by its id or by the
  game's own name matcher (`engine/candidates.py names_in`). This undercounts a reader that names a thing loosely, so A and B
  are a lower mark and every miss is listed for reading.
- **Kind alone** is counted the same way in all three arms. It is the one figure that compares them fairly.
- **Also counted, as information:** steps the model added that the player did not type; steps whose copied words are not a
  run of the line's own words; a code given for a thing labelled "not here"; prompt tokens, tokens from the cache, answer
  tokens and seconds for each call, the first call in a scene apart from the later ones.

### 3.7 The count that needs no card

For every agreed step, from the tool's dump: is each labelled thing in arm A's cut lists? Is it in `interpret`'s uncut lists?
Is it only in the ruling's list? This is run and written up before the window.

### 3.8 Size

With 120 lines: A 120 calls, B 120, C-whole 120, C-half 120, C-20 120, C-reversed 120, C-whole again 240. **960 calls.** The
card answers a narrow question in 0.40 s and a turn of about six calls in 6.6 s at the median `[measured]`. At one to three
seconds a call that is **16 to 48 minutes** `[mine]`. The run stops at 60 minutes whatever is left.

---

## 4. Bars, proposed, to be frozen before any run

All on agreed lines. With about 100 agreed lines, a figure of 90% could be 6 points either way by chance `[mine]`. So the main
bar has a band in the middle that settles nothing.

| | Bar | Reads |
|---|---|---|
| **B1** | **C-whole: lines right. 90% or more passes. Under 80% fails. Between is not settled** | Can it choose from the whole list |
| B2 | Kind alone: C-whole no more than 3 points under A | Codes do not cost understanding |
| B3 | C-whole: of things labelled "not here", a code is given for no more than 1 in 5; over all agreed steps, a wrong code is given in no more than 1 in 20 | A wrong pick hurts more than none `[read: S4]` |
| B4 | C-whole no more than 5 points under C-20 | Length |
| B5 | C-reversed within 5 points of C-whole | Order |
| B6 | The two repeats within 3 points of C-whole | The figure is steady |

Information only, no bar: arms A and B against each other and against C; added steps; copied words; tokens and seconds; the
count of section 3.7.

**Written before the run, what I expect** `[mine]`: A and B are close on ordinary lines and B is better where the cut hid
the answer. C-whole is at least as good as A on kind. C is far ahead of A on things lying here, because A is never shown
them. C loses a little with length.

---

## 5. What must be built

Tools only. No engine code, no file under `data/` (so no recording or fight fixture is re-stamped), no change to any prompt
the game uses.

| Step | What | Card | Who |
|---|---|---|---|
| T0 | A read-only survey of the six points in section 10 | no | a Sonnet reader |
| T1 | `tools/reader_bench_dump.py`: makes or opens each scene, writes its screen facts and its whole list with codes; later, for each line, the cut and uncut requests | no | `builder`, then `goals-reviewer` |
| T2 | The stand-in pages, the lines, your reading of the lines, the two sets of labels, the freeze | no | fresh sessions, and you |
| T3 | The count of section 3.7, written up and committed | no | me |
| T4 | `tools/reader_bench.py` and its scorer: the three arms through the game's gateway against the running game's server | built without; run with | `builder`, then `goals-reviewer` |
| T5 | The bars of section 4 and the expectations, frozen with the count of agreed lines | no | me, on your yes to the bars |
| T6 | The run | **yes** | me, in a window you give |
| T7 | The report. A Sonnet reader works every figure out again from the raw answers before it is committed | no | me |

- Each tool is one numbered feature (cNNN, reserved when it is built), with a test in `tools/sim` that runs on the stand-in
  model, and narrow tests only, as you set for prototype builds on 2026-12-01.
- Before the window, every command of the window is run in its own clean process as far as it goes without a model. That
  is the trial's lesson from `e5b4738` `[measured]`.
- All records go in this folder, in the repo: scenes, lines, labels, bars, raw answers, report.
- If T0 finds that a tool cannot call `interpret` on an opened start, or that the whole lists cannot be had without copying
  game code, the plan stops there and I come back to you.

---

## 6. The window

Nothing runs until you give a window in the session that does the run.

1. Check the card is free. The game's server is started the usual way; the tool attaches to it.
2. **Smoke, about a minute:** one call for each arm. If arm C answers with a code that is not on its list, the grammar is
   not holding and the run stops. A helper's summary of llama.cpp's documentation says it skips the parts of a schema it
   does not support without saying so `[read: S41, helper]`.
3. The run, most useful cells first, so a cut-off run still answers the main question: C-whole, A, B, C-20, C-half,
   C-reversed, the two repeats.
4. Stop rules: the server is lost; or 60 minutes have passed. A bar whose cells did not run reads "not settled".
5. Stop the server. Check the card is back at idle.

---

## 7. What each result would mean

| Result | What I would say |
|---|---|
| B1 to B6 pass | The 12B can choose from the whole list by code. The offer list of doc 65 stands on measured ground for this step. Next would be the thin live slice, on your yes |
| B1 passes, B4 fails | It chooses well from short lists and worse from long ones. The offer list needs a choice in two steps, or a cut made by the engine from the state. N3 is answered "not as it is" |
| B1 fails at every length | Codes do not help this model. Doc 65's recommendation E is wrong as written and I say so |
| B1 not settled | More lines, written the same way, before anything is concluded |
| B clearly better than A | Switching the cut off helps today's reader by itself. That is a small change that could be proposed for the main line, apart from the rewrite |
| A as good as C everywhere | Today's reader is not the problem on these lines. The failures are in what it is offered and in binding, which this bench does not reach |
| B3 fails | The model picks something rather than nothing. The answer shape needs a plain "nothing here" choice, and that should be measured before any build |

---

## 8. Concerns about this plan

1. **No person typed these lines.** Every line is written by a model, as in every run so far `[measured: doc 64 section 5.2]`.
   Your reading catches lines that sound wrong; it does not make them a player's.
2. **No real page.** The writer sees a stand-in page written from the engine's own lists. Lines written from it will name
   listed things more often than a player reading real prose would. That flatters every arm alike, and it hides the case
   where the narrator named something the engine does not hold.
3. **Arm C is one wording.** L0's report found two rules in its prompt that pull against each other `[measured:
   relief-l0.md]`. If C fails, it is this wording that failed. I would not tune the wording after seeing the answers; a
   second wording would need new lines.
4. **A and B are counted by a name match.** They are a lower mark. The bars lean on C and on kind alone for that reason.
5. **The longest list may not be long.** If no scene's whole list passes about 100 entries, the bench has not tested a
   crowded market and cannot speak for one. The report gives each scene's real length. I will not pad a list with things
   from another place.
6. **Five scenes is few**, and each is made by hand-set state, not reached by play.
7. **Labels are by models too.** Two that agree can share a mistake. Agreed lines the model gets "wrong" will be read by me,
   and any where the label looks at fault are listed, not quietly re-scored.
8. **Outside a turn the game sends no seed** `[measured: tools/relief_game_check.py SEED_NOTE]`. The repeats show the spread;
   they do not reproduce a turn.
9. **A pass here is not a pass in the game.** The relief check was 2 wrong of 96 on its bench and then missed its bar at run
   L0, mostly on a kind of line the bench did not hold (unqualified help, 8 wrong of 12) `[measured: relief-l0.md]`. This
   bench uses the game's own request path, but its lines can miss a kind too, and the choice is one step of several.
10. **It may be more than "cheapest".** Arm B and the two short lists could be dropped to halve the run. I kept them because
    each answers a question doc 65 left open and none needs more building.

---

## 9. Decisions that are yours

| | Question |
|---|---|
| D1 | Is this bench what you want measured first? |
| D2 | The bars of section 4, above all B1's 90 and 80 |
| D3 | The arms: keep A, B and all five of C, or cut some |
| D4 | Who builds the two tools. You set this session to documents only. Either that is lifted for these tools, or another session builds them from this plan. This touches doc 64's open question 3 |
| D5 | Will you read the lines before they are frozen, or waive that here |
| D6 | The window, once the tools are rehearsed |

None of doc 64's open questions has to be answered for this bench to run.

---

## 10. What nobody has verified

The survey (T0) is to settle these before any tool is briefed. I read enough to believe each is likely; I ran nothing.

1. That a tool can open a saved start and call the scene's own `interpret` with the model call caught, in a clean process.
   `tools/relief_game_check.py` opens a start and calls game code this way for the relief check.
2. That `cand.places`, `cand.people_elsewhere` and `cand.catalogue` are the only cuts. `interpret` also caps places and
   people by number and adds quarry and crossings by its own rules.
3. Which of the five scenes can be made without a model, and whether a fight's typed lines go through `interpret`.
4. That the gateway will take another system prompt and schema under the task `interpret_action` with no data edit, and
   that a grammar built from a list of about 100 codes holds on the pinned llama.cpp and is not slow to build.
5. Whether a fixed seed can be sent outside a turn.
6. What the screen shows of a scene without a model, for the stand-in page.

---

## 11. My estimates

All `[mine]`. My last estimate of this kind was 55% that run L0 would clear its bars, and it did not.

- The tools: two builder sessions and their reviews. The relief check's tool and scorer were 433 and 114 lines `[measured]`.
- Lines and labels: five short sessions and your reading.
- The window: 30 to 45 minutes.
- C-whole reaches 90% of agreed lines: about 50%. Reaches 80%: about 80%.
- B4 holds (length costs 5 points or fewer): about 60%.
- The count of section 3.7 finds the cut hiding a labelled thing in more than 1 agreed step in 10: about 65%.
