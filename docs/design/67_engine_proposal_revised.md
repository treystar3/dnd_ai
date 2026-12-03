# 67. The proposed engine, revised

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner.** The owner asked for the answers of this session to be
folded into the proposal, after reading the work both Codex and the Claude sessions did on training the model.

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run.

**What it folds together.**
- The recommendation of doc 65, and doc 66's rules for things taken and made.
- Seven changes that six blind readers proposed (`docs/measure/66_goal_scores/report.md`), as I agreed or disagreed with
  each.
- What Codex's training round of 2026-11-28 showed, and what the Claude sessions built for training (section 10;
  the inventory is `67_engine_proposal_revised/A_claude_training_work.md`).

**Marks.** `[measured]` read by me in the code or a record. `[checker]` found by a helper; I did not open those lines
myself. `[readers]` proposed by the blind readers. `[owner]` the owner's own words. `[mine]` my judgment.

**This is its second draft.** One critic read the first and found it contradicting itself in nine places. Section 16 says
what was wrong and that the corrections have not been read by anyone.

---

## 1. The idea

1. **One list of what is in reach,** built from state for one character. It is the same size on day one and day three
   hundred. What the character knows beyond it is reached through a few family offers.
2. **The model chooses and judges; it never sets a number.** It picks codes from the list under a grammar, and answers
   questions that have a few named answers.
3. **The world grows by one rule.** Anything named that the engine does not hold is put to the world once, and the answer
   is kept, a no included.
4. **An idea is rewarded when something real enables it.** That is your own ruling, and the engine applies it.
5. **Everything that lasts is one kind of record,** and everything a character holds is held one way.
6. **Every seat the model has is built to be trained.** Untrained, every seat is still held to a grammar and checked by
   the engine, so the design is correct without training. It is not fast enough without it in the worst case
   (section 11).

---

## 2. What the engine keeps

- **Records:** people (each with a window of memory), places, items, quests, situations and their parts.
- **Ids:** everything that can be named has an id from the moment it exists.
- **One way of holding things.** A thing is in exactly one place: with a character, in a place, on a part of a place, with
  a person, or inside another thing. Take, drop, give, show, put on or in and store work on all of them.
- **Three kinds of thing,** set by the data: the game's own goods, which come only from the engine's tables; crude goods,
  a poor version of one family of goods made by an improvised act; and trifles, which have a name and a size and no
  numbers. A thing keeps where it first came from, and may carry words (doc 66).
- **Every thing, part and row carries tags** from one closed list. What the engine authored has them from data. What it
  did not author gets them once, from the kept answer of section 5.
- **One store for everything that lasts.** A row has a holder, a free label, a kind and tags, up to three ways out, a band
  for how hard it is, an ending, a slot, who placed it and who knows it. Fight effects, moods, afflictions and the states
  of a part of a place are rows of this store. A **hold** is a row whose label is free text.
- **Marks:** words on a thing or a place that cannot be carried, for the narrator only.

New in this revision:

```
the tags table      data: for each tag, what it does to each family of offers (blocks it, eases it, enables it),
                    and which kinds of attempt it helps. A rule declares the tags it reads.
                    A tag that nothing reads fails the startup check.
the ruling ledger   one entry for each rolled attempt, whether it came from a rule's offer or was improvised:
                    who, at what, the kind of attempt, what it relied on, the state of what it was aimed at,
                    the model's answers and the outcome.
kept answers        for each place and name: the answer to "is it here?", a no included.
the round record    for a party: each character's steps in the order they were committed, and who perceived what.
```

**Caps and windows,** every number in data:

| Store | Bound |
|---|---|
| Rows | so many on one holder and in one place; a row ends with its scene unless its kind says otherwise |
| Trifles | so many lying in a place, the oldest fading; so many carried |
| Marks | so many a place, the oldest dropped, as today |
| Parts, ways out and people made real | so many a place and so many a day, as the engine caps a person appearing today |
| The ledger and the kept answers | kept as the engine keeps a ruling today: so many, for a window of days (today 64 for 60 days `[checker]`) |
| The round record | the round, then so many rounds back |

Your rule that a ruling is kept and your rule that every store has a cap pull against each other. Today's engine settles
it with a long window, and I have kept that.

---

## 3. The list

```
offers_for(actor):

    in reach, by state alone:
        this place and its parts; the people here; things here and carried; the ways out;
        the lasting effects the actor knows of here; an open question's answers; a fight's moves
        -> each rule publishes its offers for these, each with
               a code; a few words; what it may be aimed at;
               its state: open | blocked, with the reason | in sight but out of reach
           (a part or a way out: go to it; a person: speak, give, show; a thing carried: drop, give, show, put, use)
        -> the tags table is applied once, here: an offer that a row blocks shows as blocked, with the reason

    families, one entry each, from a list in data:
        go to a place I know | buy or sell here | use an ability | speak to or of someone who is elsewhere

    general offers, which take the player's own name for a thing where no code fits:
        look closer | take or gather | is something here? | something else, aimed at up to 3 codes or names

    order   the same from turn to turn
    size    a few dozen entries; it does not grow with the save
```

Nothing is cut from the list by the wording of the line. Three readers proposed cutting it by the embedder's score against
the typed line. I did not take that: a hidden option cannot be chosen, however good the model, and that cut is the fault
the records show most often. It pulls against doc 39, which has the kinds "narrowed by meaning first"; the family pick
below is doc 39's own second arm, "a two-step reading". This is question 1 in section 14.

---

## 4. One turn

```
turn(actor, line):

    offers = offers_for(actor)

    plan = MODEL.read(line, offers, the last 3 turns)             # the reader's seat; one call, before any transaction
           # held to a grammar built from the list. Up to 15 steps, and for each step:
           #   words    the part of the line this step stands for
           #   needs    none | step N
           #   offer    a code on the list | a family | "when reached"
           #   with     up to 2 of: a code | "what step N takes, makes or leaves" | a name in the player's own words

    judged = MODEL.judge(the "something else" steps whose targets exist now)     # the judge's seat; one call (section 6)

    for step in plan.steps, in order:
        if step.needs failed, or the step is done with what a step leaves and that step left nothing:
            hold it back; the narrator is told it was not tried; continue
        rebuild the list                                          # the world as it now is
        if the step chose a family, or was "when reached", or its offer has changed:
            bind it: MODEL.pick(step.words, the family's entries or the list as it stands)       # the pick's seat
        if the step names a thing the engine does not hold:
            is_it_here(the name, this place)                      # section 5; kept, so asked once for a place and name
        if the step is "something else" and was not judged at the start:
            judge it now                                          # its target did not exist until an earlier step
        if the offer is not open, or the aim check fails, or a cap is reached:
            refuse in the world's voice; the reason is given to the narrator as a fact, not as fixed words
            continue
        result = operation(offer.rule, actor, ids)                # the rule asks what it needs, such as a person's reply;
        record(result)                                            # its writes are compared with what it may change

    tell(record)                                                  # section 8
    world_moves()
```

- **Steps say what they need, and are bound when reached.** The first form of this design bound the whole line before step
  one, so "run to the log then lift it" met a log out of reach. `[readers: 6 of 6]` It is also your rule: steps one at a
  time.
- **Binding is one step at a time.** One reader would bind all the remaining steps together after each commit. That is the
  same mistake again.
- **A refused step is answered, and the line goes on.** Only steps that needed it are held back.
- A line typed in a fight, at an open question or beside a companion takes this same path.

---

## 5. The world grows: "is it here?"

```
is_it_here(the name, the place and its kind):                     # one short call; kept for the place, a no included
    no, nothing like it here
    a thing                 -> its family among the game's goods, or none; up to 2 tags from the closed list;
                               and whether it can be taken: freely | with effort | not: fixed or too big
    a part of this place    -> made real: an id; its kind from the place's own kinds; its tags from that kind;
                               what it holds is rolled by the engine's own tables, as a part's contents are today
    a way out               -> made real, leading where the engine's map rules say
    a person                -> made real by the engine's own rule for a person appearing
```

- It is asked when a step names something the engine does not hold: a thing the narrator named, or a thing the player
  asks after ("is there a back door?").
- The engine makes it, within the caps of section 2, and keeps the answer, so it is the same for every player.
- **The narrator no longer lists the names it uses.** A name becomes real when someone reaches for it. Five readers
  thought that list would leak machinery onto the page. Four would have classed every name as it was written; I chose
  first reach because classing every name costs a call on every passage for things nobody will touch.
- This is your Stage 4 row: "A plausible request ... is a question put to the world ... The ruling is kept, a no included
  ... What is made is real". `[readers: 4 of 6 proposed it; all 6 said scenery "with no weight" cannot be used]`

**Taking** then follows doc 66: what the engine holds goes by its own rule; what is on a person, a body or in a keeper's
care goes to the rules for loot, asking and theft; one of the game's goods comes from the engine's tables, or as a crude
good, or is "none here" for coin; anything else is a trifle. A single thing moves; a piece is a new thing.

---

## 6. An improvised act

```
judge(the "something else" steps), in one call for those that can be judged at the start:

    attempt     the kind of attempt, from a closed list: force, deftness, wits, persuasion, patience ...
                | "this cannot happen here", with a reason from a closed list
                | "this does not act on it"
                | "this only says it happened"
    relies on   up to 3 codes from the list, or none
    leaves      if it works, up to N results; N is a number in data and starts at 2. Each is:
                nothing (what was picked up for the act was used up in it)
                | a lasting effect: its kind, what it bears on, its ways out, which of the closed endings
                | a mark
                | a thing moved: which thing, and on or in which code
                | a new thing: made from up to 3 codes, its family or none, where it ends up, its size, a name

then the engine, for each such step when its turn comes:

    the ledger   the same actor, targets, kind of attempt and things relied on, with the targets in the same
                 state -> the kept outcome, and no new roll
    the enabler  for each code it relies on that is in reach: does the tags table say its tags help this kind of attempt?
                 yes  -> the band eases one step, and a strong success may land at full strength
                 none -> the result lands one tier weaker
    numbers      every one is the engine's: the band of the attempt, from the row acted on or from a table by kind of
                 attempt and kind of target; and for a new lasting effect, its band and how long it lasts, from a
                 table by its kind and what it is on
    the kind     of a new lasting effect: the model's choice, but only among the kinds the tags table allows
                 for what was acted on
    roll; write what stands; keep the outcome in the ledger
```

- **The enabler rule** is your ruling of 2026-11-11: "An improvised act's strong success may match an ability's strength
  only when something real in the scene enables it ... otherwise it lands a tier weaker". My design had left it out, and a
  clever plan and a lazy one rolled the same. `[readers: 6 of 6]`
- **"This cannot happen here"** is the answer for your own example, "I grow wings and fly away". Before, it would have been
  given a kind of attempt and rolled.
- **The ledger keeps the outcome,** for every rolled attempt and not only improvised ones. What the act relied on is part
  of what makes it the same attempt, so trying again with the hairpin is a new attempt and trying again with nothing new
  is not. `[readers: 6 of 6]` Today the engine keeps a ruling and rolls again on each line `[checker]`; question 3.
- **One call judges what can be judged at the start.** A step aimed at something an earlier step leaves is judged when it
  is reached. `[readers: 3]`
- **Freeing a hold** is as in doc 65, with the enabler rule and the ledger applied: a row publishes an offer for each of
  its ways out and one for "another way"; only the last asks the model.

---

## 7. How an effect lasts, and who reads it

A row stays until its ending comes. While it lasts:

- it publishes its offers to every character who knows it;
- the tags table carries what it does into every list, a person's and a creature's as much as a player's, so a bench
  wedged across a passage blocks whoever would come that way, and no rule needs code for each tag;
- the narrator is told it, under its holder, for those who can perceive it.

A thing taken or made is on the list of whoever holds it or can see it. A person shown or given it is told its name, where
it came from and what it says.

---

## 8. The telling

- The narrator is given the record of what changed, what was taken, made or used up, what was refused and why, and what
  was not tried, with the names of what is in the scene. Labels and reasons are given as facts to tell in its own words.
  It is never given a code.
- It writes prose and nothing else. It has no list to fill in.
- The engine's checks on a passage stay as they are.
- **A check of the passage against the record may be added later, as a trained seat** (section 10). Whatever it finds, it
  may send prose back; it may never undo or veto an action. All six readers wanted the telling checked. I had refused, on
  a checker that got 4 of 8 right; that checker was untrained, and so was every one the project measured.

Not taken: a closed vocabulary for the narrator, stock phrases for each tag, and a token budget. Each goes against a
ruling of yours.

---

## 9. A party round

```
round(party):
    each player's line   read on that player's own card, against that character's own list -> a plan
    the host             merges the plans into one order and commits the steps in that order
    a step's calls       any call a step needs when it is reached (a pick, "is it here?", a judging) is made by the
                         card of the player whose step it is; the host waits for the answer and records it
    credit               characters whose steps act on the same thing or lasting effect in a round share it
    the shared passage   one, in the third person, written only from what everyone present can perceive
    each player alone    is shown what only their character perceives
```

- The party is a holder, so a lasting effect can be on the party. A party that splits is two scenes.
- **A shared passage is never filtered afterwards for each viewer.** Prose cannot be redacted. Two readers proposed that.
- Your decision of record: "The trained adapters are off in group scenes until a third-person set is trained"
  `[measured: GOALS.md 195]`. Section 10 keeps that.
- **Not designed:** a step that depends on another player's step in the same round ("I pull him out while she lifts").
  A step's "needs" reaches only steps of its own line.
- Yours to decide: the order of steps within a round, and whose card writes the shared passage.

---

## 10. The model's seats, and how they are trained

### 10.1 The seats

| Seat | What it answers | What the engine's own checks can mark, with nobody labelling |
|---|---|---|
| The reader | Steps: words, needs, an offer by code, what it is done with | Little. The grammar already forces a code that exists. A code that fails the aim check is a wrong answer; a code that passes is not thereby right |
| The pick | One entry of a family, or of the list as it stands | The same |
| The judge | The kind of attempt, what it relies on, what it leaves | A code relied on that is out of reach or whose tags do not fit; a kind the tags table does not allow. Not the kind of attempt, and not what it leaves |
| Is it here? | What a named thing is | Nothing |
| The narrator | A passage | A draft the engine's checks sent back, beside the model's own rewrite that passed. Never the stand-in line |
| A person's reply | Speech | The same |
| A check of the passage (later) | Stated, contradicted or not mentioned, for each fact of the record | Nothing |

**So most of what a seat is taught has to be written and reviewed by someone.** The logs add two things: answers the game
accepted, as examples of the format and its habits; and pairs of a breach and its correction.

### 10.2 What exists today

**Codex ran a training round** `[measured: C:/Users/tstil/.codex/scratch/meravia-reader-next-round/REPORT.md]`. Two
readers, 64 reviewed examples each, 94 and 26 seconds of training, about 47 cents. Exact readings went from 0 to 27 of 40
for Gemma 12B and from 2 to 22 for Granite 3B. Keeping to the scene and copying the player's words exactly went from 0
to 40 of 40. Full results for the player went from 2 to 3: the engine could not carry what the reader understood.

**The Claude sessions built a pipeline and never ran it** `[checker: tools/LORA.md, tools/lora_dataset.py,
tools/lora_eval.py, tools/lora_train.py, data/tools/lora.yaml in the main folder]`.
- It turns logged play into two kinds of training file: answers the game accepted, and pairs of a draft that was sent
  back with the answer that replaced it.
- It trains against a one-line instruction in place of the game's long rules, so that once a seat is trained the long
  rules need not be sent. That is its lever on time.
- It scores an adapter by the game's own measures, with no model as judge.
- **No run is on record:** no adapter, no scores before and after.
- **Two faults found by the code audit were never mended,** and the tool that builds the data still drops prose that is
  not wrapped in JSON `[checker]`.

**The game's server can load adapters beside the base model, and a request names the one it wants**
`[measured: llm/llama.py 135 to 140, llm/runtime.py 243]`. None is configured, and it has been tested only against a
stand-in server, never the real pinned one `[checker]`.

**The logs teach a hard lesson.** The main folder holds 60,364 logged calls from 17 nights. Only 760 can be used, because
an adapter must be trained on what the game now sends and that kept changing `[checker]`.

**Labelled sets already written:** 307 lines with their right readings, 139 rulings, and 139 lines on whether a method
frees someone `[checker]`. All were labelled by Claude sessions, and all are in today's answer formats. Their lines can
be used again; their labels cannot.

**Three earlier judgments say the same thing about order.** Claude's approach review: train the reader "Later ... it
waits until the reader's contract stops changing". Claude's review of Codex: "Training cannot supply a missing option
handle." Codex's own report: the next investment belongs in the handoff, not in another training run.

### 10.3 What the design asks for

1. **Each seat is correct untrained.** It is held to a grammar and has an engine check behind it. No part of the design
   waits on training to be right.
2. **One fixed answer format and one fixed layout of the request for each seat, with a version.** The long rules around
   them may change or go. Nothing collected before a format is frozen is used. That is the lesson of the 760 rows.
3. **How a seat comes to be trained,** in order: the format is built and frozen; tens of reviewed examples are written
   for it, as Codex did with 64; it is trained; and only then does logged play, under the frozen format, add scale.
4. **The engine's verdict is logged beside every call,** for what section 10.1 says it can mark and no more.
5. **One adapter for each seat, on the one base model.** A second, smaller model beside the 12B does not fit a 12 GB card
   `[checker: the review of 2026-12-01, and Claude's own trial of a 9B model]`. So the tuned 3B's speed is not on offer;
   an adapter on the base costs no memory.
6. **Short instructions once a seat is trained.** The reader's prompt is then little more than the list.
7. **Group scenes get their own narrator set,** in the third person, by your decision.

**What I have left out on purpose.** I said the judging might ride in the reader's call as a setting in data. A setting
means two paths to build and keep. The judge is a seat apart. If a trained reader later shows it can carry the judging,
merging the two is a change to make then; nothing here rules it out.

**The order I would train in,** when the formats are frozen: the reader and the judge first, because they have right and
wrong answers; the narrator and people's replies last. That is the order Claude's pipeline already names.

---

## 11. What the model is asked in a turn

All `[mine]`, from doc 65's basis: about 0.4 s for a short call on your card, and two to three times that on a 3060.

| Call | When | Your card |
|---|---|---|
| The reader | every line | about 1.1 s for one step; about 0.45 s more for each further step |
| The pick | a step that chose a family, or one bound when reached | about 0.4 s each |
| The judge | once for a line with improvised steps; again for a step that had to wait | about 0.5 s, and about 0.4 s more for each such step |
| Is it here? | the first time a place is asked about a name | about 0.4 s |
| A person's reply | when one is spoken to | as today |
| The narrator | every line | as today |

**The worst case does not fit the smallest card untrained.** A line of twelve improvised steps on twelve new things is
about 21 s of reading, judging, picking and asking on your card, and so about 42 to 63 s on a 3060 before the narrator
writes a word. Your target is 60 s for the whole turn on that card. Your ruling of 2026-11-23 has your own card decide
for now. The lever I can see for the smallest card is short instructions for trained seats; I have not measured it.

---

## 12. Adding something new

- A new kind of action is a rule: the offers it publishes, what each may be aimed at, when it is open, its check, and
  what it may write. Every rule in the game has to be written in this form once.
- A new tag is a row in the tags table. No rule's code changes. `[readers: 5 of 6]`
- A new family of offers, a new kind of attempt and a new family of crude goods are each a row of data.
- A new kind of scene publishes its offers into the same list.
- A new seat for the model is a fixed format, a grammar, an engine check and, later, an adapter.

---

## 13. What it leaves open

- Whether the model, trained or not, picks the right code from the list. The grammar promises a code that exists, not
  the right one. "I grow wings" is refused only if the reader sends it to "something else".
- The judge's kind of attempt and what an act leaves are taken as given. The engine checks only what the act relies on
  and the kind of a new effect.
- A clever act that leans on a thing nobody tagged is under-rewarded.
- The manner of a step ("quietly", "at a run") is carried in its words and read only by a rule that asks for it.
- A line that crosses two families needs a pick for each and may bind to the wrong one.
- A thing the narrator invented can be contradicted by a later passage until someone reaches for it.
- Rooms the engine makes real may be hollow.
- A step that depends on another player's step in the same round.
- A gift promised in a person's speech, taking what is someone's, and what a substance does are not covered.
- Every format here is new. Training starts again from reviewed examples.

---

## 14. Yours to decide

1. **The embedder's cut.** Doc 39, which you approved, narrows what the reader is shown by meaning. This design does not.
2. **Further calls about the same line.** Your one-reader decision says the line is read once. The pick and the judge are
   more calls about the same line, as the open ruling is today.
3. **Is the outcome of an attempt part of the ruling that is kept?** Your rule keeps a ruling. Today the engine keeps the
   ruling and rolls the die again on each line.
4. **The order of steps within a party's round,** and whose card writes the shared passage.
5. **May a kit good have a crude grade** made from real things (doc 66, question 3)?
6. **When the page shows a good the engine cannot back:** a trifle told as no use, or "none here" (doc 66, question 4)?
7. **When to train.** Every source says after the formats stop changing. This design changes every format.

---

## 15. What changed, and where each change came from

| Change | From |
|---|---|
| Reach defined by state; families and a pick; the list no longer grows | Readers, 6 of 6; doc 39's second arm |
| One judging call for what can be judged at the start | Readers, 3 |
| "Is it here?", kept; a named thing made real at first reach; the narrator's list of names removed | Readers, 4 and 5; your Stage 4 row |
| The enabler rule; every number the engine's | Readers, 6 of 6; your ruling of 2026-11-11 |
| "This cannot happen here" | Readers, 1; your own example |
| The ruling ledger, for every rolled attempt | Readers, 6 of 6; yours to decide |
| A needs field; steps bound when reached | Readers, 6 of 6; your rule on steps |
| The party round; shared credit; the party as a holder; each step's calls on its own player's card | Readers, 6 of 6; doc 62 for credit |
| The tags table, read by every list | Readers, 5 of 6 |
| Refusals and reasons given to the narrator as facts | Readers, 1 |
| Caps and windows on every store | Readers, 5; the critic |
| A trained check of the passage, which may only send prose back | Codex's training round; readers, 6 of 6 |
| Results an act may leave: a number in data | Codex's training round |
| Seats with fixed, versioned formats; the path from a frozen format to a trained seat | Claude's pipeline; Codex's round |
| One adapter per seat on the one base; no second model | Claude's server work; Claude's review |
| Short instructions once a seat is trained | Claude's pipeline |
| A third-person narrator set for group scenes | Your decision |
| Things: one way of holding; trifles; crude goods; where a thing came from | Doc 66 |

---

## 16. How far to trust this

- **One critic read the first draft and found nine contradictions.** The ones that mattered: the ledger's key left out what
  the act relied on, so trying again with the hairpin returned the old failure; "is it here?" was described and never
  called in the turn; the model was still left to set a new effect's band and length; several stores had no cap; a
  refused step left the line unanswered; and "works untrained" was untrue of the clock. All are corrected here. **Nobody
  has read the corrections.**
- **The gains are estimates.** Each blind reader said what they would score after their own change. Nobody has scored
  this document.
- **I wrote it, and it is the fifth form of my own proposal today.** Each earlier form was broken by the first reader
  who tried ordinary lines on it.
- **Training is shown for one seat only.** Codex trained a reader. Nothing is known about a trained judge, narrator or
  check of the passage, and Claude's pipeline for them has never been run.
- **Scores from readers have failed to predict play in this project** (doc 64 section 6.5).
