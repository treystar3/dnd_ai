# Plan: the reader bench (doc 65, section 7, step 1)

**Written by Claude Code (Fable 5.2) on 2026-12-02, for the owner, who asked for it ("Draft the plan").** Branch
`codex/trial-62`. I wrote doc 65 and recommended the offer list this bench tests, so read this as leaning favourable.

**Status.** The owner approved the first draft on 2026-12-02 ("Approve, run survey"). I read that as a yes to measuring this
first and to the bars and arms as drafted (D1 to D3); tell me if it was not. The survey (step T0) is done and is in
`survey.md` beside this file. **It changed this plan in the places listed in section 12, and it adds one decision (D7).**
Nothing is built and nothing has been run. This file changes no code.

**Marks**, as in doc 65: `[measured]` from the code or a run, with the file; `[read: Sn]` an outside source of doc 65's
section 10; `[mine]` my judgment, untested. Where a line rests on the survey, `survey.md` says who read it.

---

## 1. The question

**Can the 12B choose the right thing and the right kind of action when it is given the whole list of what is here, each
entry with a short code, and may only answer with codes from that list? And does the answer get worse as the list gets
longer?**

That is the first of doc 65's "what would change my mind". The offer list rests on it.

The bench also answers two smaller questions on the way, at almost no extra cost:
- **How often does today's cut hide the right answer?** The reader's candidates are cut by shared words and by a score of
  meaning before the model sees them `[measured: engine/candidates.py]`.
- **Does today's reader do better or worse with the cut switched off?** That is new question N3 of doc 65. It is also the
  project's own earlier state: the reader once got the whole lists, and the cut was made because that was "a long list for
  a small model to pick one id out of" `[measured: engine/candidates.py 1-6]`.

**What it does not test.** Whether the engine can build the list. What happens after the choice (binding in the game, the
ruling, the die, the page). Judging a freeing (that is step 2, and waits on your question 6). Holds. More than one player.
A human player. The 3060: the run is on your card, and its seconds are your card's seconds. A fight, a creature in view, a
dungeon and a long-played save (section 3.1).

---

## 2. What the design rests on

All of this was read in the code; `survey.md` has the lines.

1. **The reader's whole lists exist inside `interpret`, just before they are cut.** Three functions make the cut, and each
   is called in a way a tool can stand in for from outside, with no engine edit.
2. **The reader and the ruling keep two lists that only partly meet.** The reader is sent people, places, parts of the
   place, wares, abilities, the pack and the things on the ground. It is not sent objects carried in the hand, roads as
   roads, or situations; those are only in the ruling's list (`engine/targets.py`). The pack, the stash, recipes, gear stock
   and the things on the ground are sent with **no id**. (My first draft said things on the ground were not sent at all.
   That was wrong.)
3. **Nothing in the engine says which actions a thing offers.** I wrote in doc 65 that the offer list could lean on
   `engine/actions.py`. Its `takes` field means coin or goods, not kinds of target `[measured]`. So this bench does not test
   "pick an action the thing offers". It tests the simpler shape doc 39 describes: a kind from the 41, and the things the
   step names, by code.
4. **A lesson from the trial.** Its first bench ran outside the game on another llama.cpp and another request path, held no
   line of plain help, and had a prompt two sentences shorter. It was 2 wrong of 96. Run L0 then asked the same check through
   the game's own path and missed its bar `[measured: relief-check-plan.md section 2, relief-l0.md]`. So this bench goes
   through the game's own gateway, on the game's own server, as `tools/relief_game_check.py` does.
5. **The cut needs a second model.** It is made by meaning when the embedder runs and by shared words when it does not. So
   today's reader can only be measured "as shipped" with the embedder up.

---

## 3. The design

### 3.1 Scenes

Four scenes, each a saved start kept by its hash:

| Scene | Why |
|---|---|
| A town street | people, ways out |
| A seller's stall | wares, gear stock, buyers: the longest catalogues |
| A road stop with a traveler in need | the built hold; the trial's own prepared start |
| A wild place with things on the ground and parts of the place | the roadside sword's kind of case |

**Not covered, and the report will say so:** a fight (its lines go to another reader, `combat_interpret`, that answers with
one move); a creature in view (the reader swaps to another prompt and answer shape); a dungeon; a long-played save, where
"people met elsewhere" and a full pack come into play.

**How the scenes are made is decision D7.** Either a short first window in which the real model writes the people and the
opening page (what I would do), or the stand-in model, whose people are a role and a number described as "A person.". The
road stop is the trial's prepared start either way.

### 3.2 The whole list for a scene

Built by the tool from the game's own code on the opened start:

- **The reader's lists with the cut off**: every place in the world (about 190), the parts of this place, the people here,
  the people met elsewhere, wares and gear stock, abilities, the pack, the stash, recipes, who buys what, the things on the
  ground, key items, the board, contracts held.
- **What only the ruling's list holds**: objects carried in the hand, roads out as roads, situations and their parts.

Each entry gets a short code and keeps the engine's own line of text. Where the engine prints a lasting id, the tool keeps
it. A thing that is in both lists is entered once; the few rules for that are written in the tool's brief, checked by a test,
and listed in the report. Nothing is added by hand.

**Every scene's whole list will pass 200 entries**, because of the places `[mine]`. That is more than "what is in reach",
which is what the offer list would publish. So the whole list here is a harder test than the offer list needs, and the half
list is nearer its real size.

### 3.3 Lines

- **Who writes them.** A fresh Sonnet session that has not seen doc 62, doc 64, doc 65, this plan, the lists or the repo.
- **What it is shown.** What a player sees: the opening page and what the panes show (places, shop, inventory). With a yes
  to D7 the page is the narrator's own. With a no it is a stand-in page written from the engine's lists.
- **What it writes.** 30 lines for each scene, as a player would type them: about two thirds ordinary, a third unusual, one
  in six with two or three steps, short forms and typos allowed. 120 lines.
- **You read them before they are frozen** (D5). That is your rule for pre-written player lines.

### 3.4 Labels

Two fresh sessions label apart. Each gets the scene's whole list with its codes, the table of the 41 kinds with their notes
(`engine/actions.py`), and the lines. Neither sees the other's labels, the arms' prompts, or this plan. For each line: its
steps in order; for each step, its own words, every kind that would be right, and the codes of the things it names. A thing
the line names that is not on the list is marked "not here". A step the labeller is unsure of is marked "torn".

A line is **agreed** when both labellers split it into the same steps, name the same codes for each step, share at least one
kind for each step, and neither marks it torn. The right kinds for a step are the ones both gave. Bars count agreed lines
only. The rest are reported apart. Lines and both sets of labels are committed before the run.

### 3.5 Arms

| Arm | What the model is sent | What it may answer |
|---|---|---|
| **A. Shipped** | The game's own request for the line, caught as the reader sends it, with the embedder up | Today's plan: a kind and free-text slots |
| **B. Shipped, cut off** | The same, with the three cutting functions passing everything through | The same |
| **C. Codes, whole list** | The game's own block of kinds, new instructions for answering with codes, and every entry of the whole list with its code | Steps of: the step's own words, one kind, up to three codes. The grammar allows only codes on the list |

Arm C is run five ways, to see length and order:
- **C-whole**: the whole list, in the engine's order. This is the arm the main bar reads.
- **C-half** and **C-20**: about half the list, and 20 entries. The right entries are kept and the rest are drawn at random
  with a fixed seed. Short lists made this way are easier than a real short list, so they are an upper mark, not a result.
- **C-reversed**: the whole list in reverse order.
- **C-whole again, twice**, each with another seed: to see how much the answer moves.

The same for every arm, and the game's own `[measured]`: the task name `interpret_action`, so the reader's own server slot;
the temperature 0.2; the answer cap of 3,200 tokens; up to three tries, each warmer. A fixed seed is sent with every call
and written in the run's record. The first try and the last are both reported; bars read the last, as the game would use it.

Three limits of the arms, known before the run:
- **Arm C does a narrower job than arm A.** The shipped reader also writes a summary, speech, counts and checks, from a
  prompt of about 12,000 characters. Arm C gives words, a kind and codes. Where C beats A, part of it may be the smaller job.
- **Arms A and B measure the reader's first read.** The game sometimes reads a line a second time, when the first answer
  repeats the last choice. That second read is not run.
- **Arm C's instructions are new text**, written once and frozen before the run.

### 3.6 Counting

- **Arm C.** A step is right when its kind is one of the right kinds and its codes are exactly the labelled codes. A line is
  right when it has the labelled steps, in order, each right, and no step added.
- **Arms A and B.** A step is right when its kind is right and each labelled thing is named in a slot, by its id or by the
  game's own name matcher (`engine/candidates.py names_in`). This undercounts a reader that names a thing loosely, so A and B
  are a lower mark and every miss is listed for reading.
- **Kind alone** is counted the same way in all three arms.
- **Also counted, as information:** steps the model added that the player did not type; steps whose copied words are not a
  run of the line's own words; a code given for a thing labelled "not here"; tokens read, tokens from the cache, tokens
  written and the server's own milliseconds for each call, the first call in a scene apart from the later ones.

### 3.7 The count of what the cut hides

For every agreed step, each labelled thing falls in one class:
1. sent to today's reader;
2. withheld by the cut (and for a catalogue that means the whole pack, or all the wares, was withheld);
3. sent, but with no id;
4. only in the ruling's list;
5. nowhere.

This needs the embedder, so it is made at the start of the run window, before the arms. It costs seconds.

### 3.8 Size

With 120 lines: A 120 calls, B 120, C-whole 120, C-half 120, C-20 120, C-reversed 120, C-whole again 240. **960 calls.** An
older record of this reader on other cards has a median of 0.81 s a call with three quarters of the prompt from the cache
`[measured: docs/design/32_code_audit/tables/logs_fields.md]`. At one to three seconds a call the run is **16 to 48 minutes**
`[mine]`. It stops at 60 minutes whatever is left. The longest request, a whole list of 300 entries, is about 6,000 tokens
`[mine]` and fits the slot's 16,384.

---

## 4. Bars, proposed, to be frozen before the run

All on agreed lines. With about 100 agreed lines, a figure of 90% could be 6 points either way by chance `[mine]`. So the main
bar has a band in the middle that settles nothing.

| | Bar | Reads |
|---|---|---|
| **B1** | **C-whole: lines right. 90% or more passes. Under 80% fails. Between is not settled** | Can it choose from the whole list |
| B2 | Kind alone: C-whole no more than 3 points under A | Codes do not cost understanding. Weak: C's job is narrower (section 3.5) |
| B3 | C-whole: of things labelled "not here", a code is given for no more than 1 in 5; over all agreed steps, a wrong code is given in no more than 1 in 20 | A wrong pick hurts more than none `[read: S4]` |
| B4 | C-whole no more than 5 points under C-20 | Length |
| B5 | C-reversed within 5 points of C-whole | Order |
| B6 | The two repeats within 3 points of C-whole | The figure is steady across seeds |

Information only, no bar: arms A and B against each other and against C; added steps; copied words; tokens and seconds; the
count of section 3.7.

**Written before the run, what I expect** `[mine]`: A and B are close on ordinary lines and B is better where the cut
withheld a catalogue. C-whole is at least as good as A on kind. C is ahead of A on things that are sent with no id or not
sent at all. C loses with length, and with 200 entries or more it may lose more than 5 points.

---

## 5. What must be built

Tools only. No engine code, no file under `data/` (so no recording or fight fixture is re-stamped), no change to any prompt
the game uses.

| Step | What | Card | Who |
|---|---|---|---|
| T0 | The survey | no | **done**, `survey.md` |
| T1 | `tools/reader_bench_scenes.py`: makes or opens each scene and writes its start, its page, what the panes show, and its whole list with codes | built without | a builder, then `goals-reviewer` |
| W1 | **Only with a yes to D7:** the first window. The tool makes three scenes with the real model | **yes, about 15 minutes** | me, in a window you give |
| T2 | The lines, your reading of the lines, the two sets of labels, the freeze | no | fresh sessions, and you |
| T3 | `tools/reader_bench.py` and its scorer: catches the shipped requests, makes the count, runs the arms through the game's gateway | built without | a builder, then `goals-reviewer` |
| T4 | The bars of section 4 and the expectations, frozen with the count of agreed lines | no | me |
| W2 | The run | **yes, up to 60 minutes** | me, in a window you give |
| T5 | The report. A Sonnet reader works every figure out again from the raw answers before it is committed | no | me |

Rules for both tools, from the survey:
- **The owner's saves and logs.** The tool names its own folders for saves and logs before it loads any game code, and
  refuses an output folder inside the repo. The test library protects only scripts named `_test.py`, so a tool must do this
  itself `[measured: simlib.py 15-39]`.
- **A copy of each start.** Reading a line can lay out a seller's shelf and save it. The tool works on a copy and checks the
  whole list is the same before and after.
- **Catch the call where the reader makes it** (`scenes.world.generate`), and stop there.
- **Answer fields** must not be named `text`, `line`, `title`, `speech` or the like: the gateway mends dashes in those.
- **Reuse, do not copy,** the trial's attach, trace and file helpers (`tools/road_rescue_live.py`,
  `tools/relief_game_check.py`), the game's block of kinds, and the game's name matcher.

Also:
- Each tool is one numbered feature (cNNN, reserved when it is built), with a test in `tools/sim` on the stand-in model, and
  narrow tests only, as you set for prototype builds on 2026-12-01.
- Before each window, every command of the window is run in its own clean process as far as it goes without a model. That
  is the trial's lesson from `e5b4738` `[measured]`.
- All records go in this folder, in the repo: scenes, lines, labels, bars, raw answers, report.
- If a tool cannot be built without copying game code or editing the engine, the build stops and I come back to you.

---

## 6. The windows

Nothing runs until you give a window in the session that does the run.

**W1, only with a yes to D7.** Check the card is free. Start the game's server the usual way. The tool attaches and makes
the town street, the stall and the wild place: the real model writes the people and the opening page. Each start is saved
with its hash and its page. Stop the server. Check the card is back at idle.

**W2, the run.**
1. Check the card is free. Start the game's server; the tool attaches to it.
2. **Smoke, about two minutes:** the embedder answers; one call for each arm. If arm C answers with a code that is not on
   its list, the grammar is not holding and the run stops. A helper's summary of llama.cpp's documentation says it skips the
   parts of a schema it does not support without saying so `[read: S41, helper]`. The time of arm C's first call shows what
   a grammar of 200 codes costs.
3. Catch the shipped requests for arms A and B, and make the count of section 3.7.
4. The run, one arm at a time so the server's cache is used as the game uses it, most useful first: C-whole, A, B, C-20,
   C-half, C-reversed, the two repeats.
5. Stop rules: the server is lost; or 60 minutes have passed. A bar whose cells did not run reads "not settled".
6. Stop the server. Check the card is back at idle.

---

## 7. What each result would mean

| Result | What I would say |
|---|---|
| B1 to B6 pass | The 12B can choose from the whole list by code. The offer list of doc 65 stands on measured ground for this step. Next would be the thin live slice, on your yes |
| B1 passes, B4 fails | It chooses well from short lists and worse from long ones. The offer list needs a choice in two steps, or a cut made by the engine from the state. N3 is answered "not as it is" |
| B1 fails on the whole list, C-half passes | The same, more strongly: the list must be what is in reach, not the whole world. The earlier judgment in `engine/candidates.py` stands for long lists |
| B1 fails at every length | Codes do not help this model. Doc 65's recommendation E is wrong as written and I say so |
| B1 not settled | More lines, written the same way, before anything is concluded |
| B clearly better than A | Switching the cut off helps today's reader by itself. That is a small change that could be proposed for the main line, apart from the rewrite |
| B clearly worse than A | The cut earns its place for a free-text reader. The earlier judgment holds, and the case for whole lists rests on codes alone |
| A as good as C everywhere | Today's reader is not the problem on these lines. The failures are in what it is offered and in binding, which this bench does not reach |
| B3 fails | The model picks something rather than nothing. The answer shape needs a plain "nothing here" choice, and that should be measured before any build |

---

## 8. Concerns about this plan

1. **No person typed these lines.** Every line is written by a model, as in every run so far `[measured: doc 64 section 5.2]`.
   Your reading catches lines that sound wrong; it does not make them a player's.
2. **The page.** With a no to D7 the writer sees a stand-in page that lists who is here and what lies on the ground, which no
   pane shows a player. Lines written from it will name listed things more often than a player would.
3. **Arm C is one wording.** L0's report found two rules in its prompt that pull against each other `[measured:
   relief-l0.md]`. If C fails, it is this wording that failed. I would not tune the wording after seeing the answers; a
   second wording would need new lines.
4. **A and B are counted by a name match.** They are a lower mark.
5. **Arm C's job is narrower than arm A's** (section 3.5). The bench shows whether the model can choose by code. It does not
   show a reader that chooses by code and also carries speech, counts and the rest.
6. **The whole list is the whole world's places.** It is longer than the offer list would be. A fail on the whole list with a
   pass on the half list is not a fail of the offer list.
7. **Four scenes is few**, each is a fresh start, and none has a long history. The cut of "people met elsewhere" is not
   tested at all: a fresh character has met nobody.
8. **Labels are by models too.** Two that agree can share a mistake. Agreed lines the model gets "wrong" will be read by me,
   and any where the label looks at fault are listed, not quietly re-scored.
9. **A pass here is not a pass in the game.** The relief check was 2 wrong of 96 on its bench and then missed its bar at run
   L0, mostly on a kind of line the bench did not hold (unqualified help, 8 wrong of 12) `[measured: relief-l0.md]`. This
   bench uses the game's own request path, but its lines can miss a kind too, and the choice is one step of several.
10. **The project tried whole lists before and left them** (section 1). I did not weigh that in doc 65.
11. **It may be more than "cheapest".** Arm B and the two short lists could be dropped to halve the run. I kept them because
    each answers a question doc 65 left open and none needs more building.

---

## 9. Decisions that are yours

| | Question | Where it stands |
|---|---|---|
| D1 | Is this bench what you want measured first? | yes, as I read your approval |
| D2 | The bars of section 4 | approved as drafted, as I read it; frozen at step T4 |
| D3 | The arms | approved as drafted, as I read it |
| D4 | Who builds the two tools. You set this session to documents only. Either that is lifted for these tools, or another session builds them from this plan | **open** |
| D5 | Will you read the lines before they are frozen, or waive that here | **open** |
| D6 | The windows, once the tools are rehearsed | open, later |
| D7 | **New.** Scenes made by the real model in a short first window, or by the stand-in | **open**; I would take the first window |

On D4, if it helps: by CLAUDE.md these are tools, so `builder` (Sonnet) with `goals-reviewer` after. The second tool reaches
into the one reader and the gateway from outside without changing them; I would give that one to `complex-builder` (Opus).

None of doc 64's open questions has to be answered for this bench to run.

---

## 10. What is still not verified

The survey settled most of the first draft's list by reading. These are left; each has a cheap check (`survey.md` section 5).

1. What the server costs on a grammar of 200 to 300 codes. The first call of W2 shows it.
2. Whether a start opened again from its file shows its people before the opening is run.
3. Whether a thing set on the ground by hand reaches the reader's ground list, or only the place's description.
4. Whether a tool can have a new place peopled and narrated by the real model (D7).
5. Whether any chosen scene holds an object that sends the line to another reader first.
6. How often the cut by meaning and the cut by shared words differ.

Nothing in this plan has been run.

---

## 11. My estimates

All `[mine]`. My last estimate of this kind was 55% that run L0 would clear its bars, and it did not. I lowered these after
the survey, because the whole list is longer than I had assumed.

- The tools: two builder sessions and their reviews. The relief check's tool and scorer were 433 and 114 lines `[measured]`.
- Lines and labels: four short sessions and your reading.
- The windows: about 15 minutes and 30 to 45 minutes.
- C-whole reaches 90% of agreed lines: about 40%. Reaches 80%: about 70%.
- C-half reaches 90%: about 55%.
- B4 holds (length costs 5 points or fewer): about 45%.
- The count finds the cut withholding a labelled thing in more than 1 agreed step in 10: about 50%.

---

## 12. What the survey changed

1. Section 2: things on the ground are sent to today's reader, as text with no id. My first draft said they were not sent.
2. Section 3.1: the fight is out (another reader). Four scenes. How they are made is now a decision (D7).
3. Section 3.2: "the whole list" is defined, and it includes every place in the world.
4. Section 3.3: 30 lines a scene, to keep 120.
5. Section 3.5: arm A is caught with the embedder up; the game's three tries are kept; a fixed seed is sent; three limits of
   the arms are written down.
6. Section 3.7: the count needs the embedder, so it is made in the window. I had said it needed no card.
7. Section 5: the steps are renumbered around two windows, and the tools' safety rules are written.
8. Sections 1, 7 and 8: the project's earlier move away from whole lists is named, with what each result would say about it.
9. Section 11: my estimates are lower.
