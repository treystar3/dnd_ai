# 69. Step 2: the result first

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner. Second draft, after a blind reader checked the first
against the code.**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The second build step of the proposed engine (doc 67), designed so that it fits that proposal and so that
someone who has never seen this project could build it. It covers the same ground as rows 4b, 4c and 4d of doc 42, which
you approved on 2026-11-23. **Doc 42 stands until you approve a change.** Section 11 says where this differs and why.

**It is built after step 1.** It needs the rows of doc 68's feature c217: every move of a thing leaves a row with whose
it was, what moved and how many.

**Marks.** `[owner]` your own words or ruling. `[code]` found in the code by a helper's survey, with file and line, in
the worktree `codex/trial-62`. `[reader]` checked in the code by the blind reader of section 12. `[measured]` I read it
myself. Everything not marked is my own design or judgment. The survey is
`docs/design/69_step2_result_first/S2_telling.md`.

---

## 0. Read this first

### 0.1 The game, and the fault this step mends

Meravia is a text role-playing game. A player types what their character does. **The engine** (ordinary code) decides
every number and change. **The model** (a language model on the player's own graphics card) writes the story text, called
a passage. The passage is written after the engine has decided, from the facts the engine hands it.

**The fault.** The model sometimes writes a passage that says something else. A player approved one torch and two
bandages; the engine sold one bandage; the page said she received two, and she found out when she looked in her pack
`[review of 2026-12-02; I read the trace]`.

Your decision `[owner: doc 42, decision 2, 2026-11-23]`: "For trades, items, kills and refusals, the engine states the
result before the prose, and the prose may not contradict it." And when such a passage fails twice: "the engine's lines
alone."

Today that holds only in part:
- **Some results have no engine line at all.** An item going into the pack writes a row for the narrator and prints
  nothing for the player `[code: scenes/inventory_actions.py 75 to 77]`.
- **In a line of several steps, the engine's lines of every step after the first are shown after the prose,** by
  design (section 1.2) `[measured]`.
- **Some steps that do not happen leave no row:** a failed haggle, a forage that finds nothing, an attack with nothing
  to attack `[code: survey S2 section 4]`.
- **The narrator is not told the sum a purchase cost,** and nothing holds a passage to it. The check on coin passes as
  soon as any coin moved `[measured: scenes/shop_actions.py 308; reader: engine/purse.py 95]`.

### 0.2 What this step does, on one page

```
before                                              after
------                                              -----
a result may have no engine line                    every protected row of a step has an engine line           (c221)
a later step's lines follow the line's passage      the engine lines of a step with a protected row come
                                                    before the passage, whichever step it is                   (c221)
some steps that do not happen leave no row          every such step leaves a row                               (c222)
the narrator is not told the sum; no check          the narrator is told the sum, and two checks that read
holds a count or a sum                              numbers hold a passage to counts and sums                  (c223)
a wrong passage is rewritten once and then shown    a passage that still contradicts a protected row is
                                                    not shown: the engine's lines stand alone                  (c224)
```

Four features, each its own commit, in this order (section 8). None asks the model anything new.

| | The clause |
|---|---|
| c221 | Every protected row of a step has an engine line, and those lines come before any prose. |
| c222 | A step that does not happen always leaves a row. |
| c223 | The narrator is told the sums; a passage is held to the counts and sums of the turn's rows. |
| c224 | A passage that still contradicts a protected row is not shown; the engine's lines stand alone. It counts before it cuts. |

**Fights are not in this step** (section 9). A fight keeps the order it has today.

### 0.3 The limits every part must keep `[owner]`

- The engine decides every number and every change of state.
- A committed action is never undone because its telling failed.
- The longest turn has 60 seconds of model time on the least card, an RTX 3060 with 12 GB.
- Several players at once is a goal, and every part must be ready for it now (section 0.6).
- No patch for a single scenario. No regular expression and no word list may decide what a line means.
- No length limit on the narrator. The dash character never appears in story text.

### 0.4 Words used here

| Word | Meaning |
|---|---|
| operation | One piece of a turn carried out as one all-or-nothing change. What it would print is held until it commits. |
| step | One action of a typed line. Each step is an operation whose kind begins `action:`. |
| row | One entry of the turn's record (the ledger), written when something happens or is refused. |
| `say` | The sentence on a row that the **narrator** is told. The player never reads it. |
| engine line | A line of the engine's own words that the **player** reads. It is printed as a note or as a small ledger line. |
| protected row | A row of a kind this step guards: a trade, an item gained or lost, a refusal, a failed try. |
| passage | The story text the model writes. |
| marker | The place, in what an operation prints, where a passage will go. |
| fault | One place where a passage contradicts a row. |
| power | What a check may do with a fault: nothing, count it, send the passage back, or withhold it. |
| stand-in | Plain lines the engine prints today when a passage could not be written at all. |
| result alone | A new ending: the passage is not shown, and the engine's lines are all the player reads. |
| recording | A saved play session that the tests replay, comparing every row and every request. |
| actor | The id of the character who is acting. |

### 0.5 How to read the pseudocode

- It is written like Python but it is not Python. A name that is not defined here does what it says.
- `RESULTS[...]` is a value from the new file `data/rules/results.yaml` (appendix A). Every number and line lives in data.
- `NEW` marks what this step adds to a function that exists. `->` shows what a function gives back. `#` starts a comment.

### 0.6 Several players

Your rule `[owner, 2026-12-02]`: every step must be compatible with multiplayer, though it need not work for several
players yet. The project's eight rules `[code: doc 45 section 2.1]`, and how this step keeps each:

| The rule | Here |
|---|---|
| 1. The brief says whose each thing is | The table below; each feature's brief repeats it |
| 2. Take the id, and hand it on | The checks are given one viewer's id and read only that character's operations |
| 3. What is saved or recorded says whose it is | Every new row carries `of`. A passage's ending is recorded on that passage's own operation. What the checks caught goes in the acting character's turn log. |
| 4. What someone knows is kept by character id | Nothing new is known in this step |
| 5. No state on a module | Whether an operation's rows have lines, and how a passage ended, live on the operation. Nothing is added to the gateway's process-wide counts. |
| 6. A view is built for a viewer's id | An engine line is printed inside its operation, so it goes to the page of the character whose operation it is |
| 7. New words add nothing to the debt | Every new line names no person: "Now in the pack: a torch." |
| 8. The second case is a second character | Each feature's test runs a second character's step and checks the line, the row's `of` and the checks are theirs |

| Thing | Whose it is |
|---|---|
| A row, and its engine line | The acting character's |
| The checks over a passage | The viewer's the passage is written for; they read that character's operations only |
| A passage's ending | That passage's operation, which belongs to one character |
| What the checks caught | The acting character's turn log |

**Debts this step does not pay and does not add to** `[reader]`: the telling's working state (what waits to be told, the
operations of the line) is kept on the scene, one copy for whoever acts; a row is marked told once, for everyone; and in
a gift between two players only the giver gets a line.

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| The rule that a protected row always has an engine line | `protected(row)` and `rule.lines` (its sections 2.1 and 10) |
| Lines in data, with no person | The result lines that serve one player or a group |
| A row for every step that does not happen | "Every step leaves a row" (its section 5.1) |
| The number checks, each with a power | `check_passage`; and the place a trained check of the passage would later be added |
| Result alone | `narrate_checked` giving back no passage |

What is **not** carried over: this step leaves the telling where it is today, one passage a step or a line. Doc 67 tells
once, at the end of a round. The rows, the lines, the checks and the ending stay; where the lines are printed moves.

---

## 1. What the game has today

A builder needs this to find their way. Each fact is marked by who read it.

### 1.1 The path of one typed line `[code]`

```
play(text)                      scenes/world.py 1525
  turn(text)                    2645     opens the turn's time budget and its record
    the line is read into a plan of steps
    for each step:
      operation("action:<kind>")  1726   ONE transaction. Everything the step prints is HELD until it commits.
        on_<kind>(intent, text)   3861   the handler: it changes the world, writes rows (ledger.add),
                                         prints engine lines (console.ledger, console.note),
                                         and calls self.narrate(event, text) to ask for a passage
      commit (1846) -> release(op) (1853) -> present(op.id, "shown") (1854)
    the passage(s) are written    2030   each is an operation of its own: _narrate_now (4608) -> fresh (scenes/voice.py 90)
    the world's own work, each an operation
```

A fight's round is not a step. It runs in the operation of kind `line`, which also takes an answer to a question the
engine asked.

### 1.2 What is shown when `[measured: scenes/world.py 1898 to 1962; tools/sim/page_order_722_test.py]`

```
self.narrate(...) puts a MARKER in what the operation holds: "the passage goes here".

release(op), at commit:
    what the operation printed BEFORE its first marker   -> shown at once
    what it printed AFTER a marker                        -> waits, and is shown after that passage
    (one exception: the fight's pane is shown at once even behind a marker, but not behind a fight's opening)
```

**A line of one step** gets a passage for each `narrate` call its handler makes. The page reads: what the handler
printed first, the passage, what it printed after.

**A line of several steps gets ONE passage for the whole line,** written after the last step. And every operation
that starts while that passage is still owed **begins with the marker** `[measured: hold, 1912]`. So all that a later
step prints waits behind the passage:

```
"I look the square over and wait by the well."      the page:  step 1's first lines | THE PASSAGE | step 1's later lines
                                                               | step 2's lines
```

That order was chosen on purpose (feature f722), so that a later step's line would not stand above the passage that
told an earlier step. A test pins it. **It means that in a line of several steps the result of every step after the
first is read after the prose that tells it.**

### 1.3 Rows `[code]`

```
ledger.add(kind, facts=None, **fields) -> row       engine/ledger.py 87
    kind      one of the declared kinds, or it raises
    facts     labels only (what, who, amount), never ids
    say       the sentence the NARRATOR is told
    told      set at the moment the row's `say` is handed to a narrator's request
    op        the open operation's id. The operation keeps its rows (op.rows), and those are saved.
```

The narrator's request holds: "WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it):" followed
by the `say` of every row not yet told `[code: scenes/world_prompts.py 226]`.

### 1.4 Refusals and failed tries `[code; the signatures are the reader's]`

```
refuse_for(actor, say, needed_by_rest=None, shown=True, private=False)        scenes/world.py 2858
    writes a `refused` row: of=actor, why=the reason, say="NOT DONE, never show it done: ..."
    if shown: prints the reason as a note, and adds it to the night's log of refusals
    halts the later steps when they rest on this one

failed(actor, step=None, after=None, why="")                                  scenes/world.py 2892
    writes a `failed` row: of=actor, why, and `what` (the step's summary). NO line, NO halt.
```

### 1.5 The checks a passage meets today

```
In the gateway (llm/gateway.py 274 to 475): up to three tries, the first fault only.
    Among them: a creature that is not here; coin told moving when NO coin moved at all this turn.

In fresh() (scenes/voice.py 90 to 146): ONE rewrite, for any of                                       [measured]
    stale phrasing; worn words; speech put in the player's mouth;
    outcome_feedback(draft): a caller's own check. fresh adds "CONTRADICTED THE GAME RESULT: " before it.
    If the rewrite cannot be had, or still contradicts, fresh gives back what it has and notes it in the turn's log.

outcome_feedback for a narrator's passage (scenes/world.py 4653):                                     [measured]
    engine/outcome_prose.py: a passage claiming a transfer this character FAILED to make, or opening a lock that
        is still shut, or missing a creature sighting. It reads the passage with patterns for "you take / pocket / give ...".
    engine/voice_rules.py contradicts_nothing: a passage claiming gain when the event said nothing was gained.

After fresh, in _narrate_now (4665 to 4679):                                                          [measured]
    show_conflict: if the passage STILL has one of those three conflicts, it is not shown. In its place:
        the sighting's own line; or "{Lock} is locked."; or "You make the attempt, but nothing comes of it.";
        and a plain line for each fact the passage alone would have told.
    then, for "nothing was gained": one more rewrite of its own, and if that fails, the fixed line above.
```

So this branch already withholds a passage in three cases. It has no name for that ending and keeps no count of it.

### 1.6 Endings today `[measured: scenes/world.py 1854; code: engine/operation.py 148]`

```
operation.present(op.id, how):   how is "shown", "stand_in" or "recovered"
    shown       recorded when an operation commits and what it held reached the page
    stand_in    the passage could not be written: one plain line for each row not yet told that has facts
```

A passage's operation is recorded as `shown` when it commits, whether the passage or `show_conflict`'s lines were
what the player read.

### 1.7 Time `[measured: engine/budget.py 139 to 158]`

A call the turn needs is refused for time only when less than 8 seconds are left. Between 8 and 28 seconds a rewrite is
still asked. `fresh` does not test for room before its rewrite.

### 1.8 Fights `[measured: scenes/combat_scene.py 1628 to 1660]`

A won fight writes rows: each find goes through `to_pack` (a `gained` row), and the coin through the purse (a
`received` row). It then asks for two passages and prints "Victory. +N XP" after their markers. All of this is inside
an operation of kind `line`, not a step.

### 1.9 What the narrator is told about a purchase `[measured: scenes/shop_actions.py 308, 414, 539]`

```
"The player has paid {seller} for {ware}; it is settled."
"The player has bought {item} from {seller}; it is settled."
"{buyer} has bought {what} from the player and paid for {them}; it is settled."
```

None gives the sum. The engine line does ("Paid ... for ..."), in the game's coin signs, but the narrator is not shown
engine lines.

---

## 2. What the engine keeps after this step

### 2.1 Which rows are protected

```
data/rules/results.yaml
    protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]
```

That is three of your four kinds: trades (`paid`, `received`, `sold`), items (`gained`, `carried`, `left`, `given`,
`stored`), refusals and failed tries. `sold` and `stored` are declared by step 1. **Kills are not here,** because fights
are not in this step.

The protection applies to **the steps of a typed line**: operations whose kind begins `action:`. It does not apply to a
fight's operation, to the world's own operations, or to a passage's operation.

### 2.2 The fallback lines

Used only for a protected row that none of its operation's own engine lines names (section 3).

```
data/rules/results.yaml
    lines:                          # each a list; the n-th is picked by the turn's number, as told.say picks
        gained:   ["Now in the pack: {what}."]
        carried:  ["Now in hand: {what}."]
        left:     ["Left lying here: {what}."]
        given:    ["Handed over: {what}."]
        sold:     ["Sold: {what}."]
        stored:   ["In the item box: {what}."]
        paid:     ["Paid: {amount}."]
        received: ["Received: {amount}."]
        failed:                     # by the row's `why`. An empty list means: its handler already prints a line.
            heavy:      ["Too heavy to carry off."]
            full:       ["Hands full. It stays where it lies."]
            none_found: ["Nothing was found."]
            no_bargain: []
            asked:      []
            other:      ["Nothing came of it."]
        # a `refused` row needs no entry: its own reason is its line
```

They are examples. **You read them before they ship.** They name no person. `{what}` and `{amount}` come from the row's
`facts`, which are the engine's own labels. A `failed` line names no thing, because that row's `what` is the reader's
summary of the step, and an engine line never repeats words that came from the typed line.

### 2.3 The checks and their power

```
data/rules/results.yaml
    checks:
        coin_sums:    {power: count}         # NEW (section 5.2)
        item_counts:  {power: count}         # NEW (section 5.3)

power:   off         the check does not run
         count       it runs and what it finds is logged; the passage is treated as clean
         send_back   its faults go into the ONE rewrite fresh already makes; whatever comes back is shown
         withhold    as send_back; and if a fault is still there afterwards, the passage is not shown (section 6)
```

A new check ships at `count`. It is raised only after a run shows what it catches rightly and wrongly (section 8).

**The checks that exist are not in this table and are not touched:** the transfer and lock check, "nothing was
gained", and the gateway's own. They behave exactly as today.

### 2.4 What an operation remembers of its telling

```
Operation gains two fields, in memory only (not in what is saved):
    lined    yes when section 3 has made sure each of its protected rows has an engine line
    ending   none | "result_alone"         # set on a passage's operation by section 6
```

### 2.5 What the checks caught

```
the acting character's turn log gains one list, `caught`. Each entry:
    check     coin_sums | item_counts
    power     the check's power at the time
    ended     counted            (power count: the passage was shown as it was)
            | mended             (the rewrite came back clean)
            | shown_with_fault   (power send_back: the rewrite still had it, and was shown)
            | result_alone       (power withhold: the rewrite still had it, or no rewrite could be had)
```

It is written by a new function in `engine/turnlog.py`, beside the one that logs rewrites `[code: turnlog.py 239]`. The
counting tool `tools/turn_counts.py` was built expecting this log and is extended to read it `[code: doc 42's own
status row for 3c]`.

---

## 3. Every protected row has an engine line, shown before the prose (c221)

Two changes. Both are made in one place each, so no handler has to remember them.

### 3.1 Each protected row has a line

```
ensure_lines(op):                 # NEW. Called in operation() (scenes/world.py 1726) when the step's body has returned,
                                  # while its output is still held, BEFORE the commit at line 1846.
    if not op.kind.startswith("action:"): return
    mine = [the text of each note and each ledger line the operation holds]
    for row in op.rows where row.kind in RESULTS.protected:
        if named_by(row, mine): continue
        text = fallback_line(row, turn)
        if text:
            print it now, as a note for a `refused` row and as a ledger line for any other
            # It is held like any other line, so it is saved with the operation and shown again after a crash.
    op.lined = True

named_by(row, lines) -> yes | no:           # does one of the operation's own lines already name this row?
    key = row.facts.what, if the row has it         # the thing's label, as the engine wrote it
        | money.fmt(row.amount), for a coin row     # the sum, as the game prints it
        | row.why, for a `refused` row              # its reason
        | none, for a `failed` row
    return key is not none and any(key in line for line in lines)

fallback_line(row, n) -> text | none:
    if row.kind == refused: return row.why + "."
    lines = RESULTS.lines[row.kind]
    if row.kind == failed:  lines = lines.get(row.why, lines["other"])
    if lines is empty:      return none
    if the line needs a fact the row lacks: return none        # and the guard test of section 4 fails
    return lines[n % len(lines)].format(**row.facts), with its first letter made a capital
```

- **A handler that already names the result adds nothing.** "Paid ... for torch" holds the sum and the thing, so both
  rows of a purchase are named and no fallback is printed. There is never a second line saying the same thing.
- **A line about something else does not count.** "Persuasion: success" names no row, so a row beside it gets its
  fallback.
- **What changes for a player:** picking up an item from the ground now shows "Now in the pack: ..."; a thing too heavy
  shows "Too heavy to carry off."; a purchase the purse cannot cover shows its reason. Each printed nothing before.
- **A row with no `facts` cannot be filled.** Step 1 gives the rows of every move their `facts`. Coin rows of a step
  have them. The guard test of section 4 fails for a protected row of a step that ends with no line.

### 3.2 Those lines come before the passage

```
release(op, own):                                         # scenes/world.py 1934
    NEW: ahead = own and op.lined and any(r.kind in RESULTS.protected for r in op.rows)

    for name, a, k in op.held:
        a marker:                               as today
        NEW: elif ahead and current is not None and kind not in REVEAL and name in ("note", "ledger"):
                 show it now, and stamp it as the turn's first result        # an engine line of a protected step
                                                                             # does not wait behind a passage
        ... every other branch as today ...
```

So for a step that wrote a protected row, its notes and ledger lines are shown at its commit, even when they sit behind
a passage's marker. Speech, panes and prose keep their place.

**This changes the page's order for lines of several steps** (section 1.2):

```
"I look the square over and buy a torch."
today:    step 1's first lines | THE PASSAGE | step 1's later lines | "Paid ... for torch. Purse: ..."
after:    step 1's first lines | "Paid ... for torch. Purse: ..." | THE PASSAGE | step 1's later lines
```

A later step that is refused is read before the passage too. The test that pins today's order uses steps with no rows,
so it still passes; new cases pin the new order. It is your decision 2 against the order chosen in f722, and it is
question 2 in section 10.

### 3.3 The stand-in does not say it twice

When a passage cannot be written at all, the stand-in prints a plain line for each untold row that has facts
`[code: scenes/world.py 2066 to 2072]`. After 3.1 that would repeat the engine line in other words.

```
stood_standin:
    NEW: a row of a protected kind whose operation is lined is marked told and NOT printed again
```

---

## 4. A step that does not happen always leaves a row (c222)

`[code: survey S2 section 4; lines are the survey's]`

| Where | Today | After |
|---|---|---|
| A purchase the purse cannot cover, `scenes/shop_actions.py` 283 and 381 | A `refused` row with `shown=False`; nothing printed; the reason is built in code and says "You" | The reason comes from `data/rules/told.yaml`, with no person: "Not bought: {ware} costs {price}. Purse: {coins}." The call is otherwise as it is; section 3 shows the reason. |
| An attack with nobody or nothing to attack, `scenes/world.py` 6659 | A note; no row | The note as it is, and beside it `refuse_for(actor, the same words, needed_by_rest=False, shown=False)`: the row, with nothing else changed |
| A haggle that fails, `scenes/pastime_actions.py` 169 | "Persuasion: failure" and prose; no row | `self.failed(actor, why="no_bargain")` before its `narrate` |
| A forage for a plant that does not grow here, where nothing grows, or that finds nothing, `scenes/inventory_actions.py` 1136, 1142, 1172 | Prose only | `self.failed(actor, why="none_found")` before each `narrate` |
| A dungeon search that finds nothing, `scenes/dungeon_actions.py` 316 | Prose only | The same |
| A sale that stops to ask who buys, `scenes/shop_actions.py` 496 | The question is printed; no row | `self.failed(actor, why="asked")` |
| A thing too heavy, or hands full, `scenes/inventory_actions.py` 418 | A `failed` row; nothing printed | Nothing here. Section 3 shows its line. |

Each new row is written through `refuse_for` or `failed`, so it carries `of`, and the existing check that holds a
passage to failed transfers sees it.

**The guard test.** It reads the kinds of action from `engine/actions.py BY_KIND`. It keeps two lists: `COVERED`, the
kinds for which it plays a hand-written case in which the step does not happen; and `OWED`, the kinds not yet covered.
For each covered kind it checks two things: a `refused` or `failed` row with `of`; and an engine line shown before any
prose. A kind that is in neither list fails the test, and `OWED` may only shrink. It starts with the fourteen kinds this
step and step 1 touch: pick up, drop, show, give, use, store, retrieve, buy, sell, attack, haggle, forage, search,
equip. (Doc 42 asks for this test in its row 4c. It does not try to tell whether a passage "told it done": that takes a
model.)

---

## 5. Holding a passage to counts and sums (c223)

### 5.1 The narrator is told the sum

The three sentences of section 1.9 gain the sum in words, by the function the game already has for that
(`money.words`, engine/money.py 53):

```
"The player has paid {seller} {sum in words} for {ware}; it is settled."
"The player has bought {item} from {seller} for {sum in words}; it is settled."
"{buyer} has bought {what} from the player for {sum in words}; it is settled."
```

A narrator who is not told the sum will make one up. It is not fair to hold a passage to a number it was never given.

### 5.2 Check: coin sums (reads numbers)

A new module, `engine/passage_checks.py`. It asks no model.

```
View                                      # built once for one passage
    viewer   the character id the passage is written for
    rows     every row of the operations of this line whose actor is the viewer, in order
             # the operations are ws.line_ops and the open one; an operation knows its actor
    purse    now: the viewer's coin.   before: now + what the rows paid - what the rows received

Fault = { check, row, reason }            # reason: one sentence for the narrator

coin_sums(text, view) -> [Fault]:
    coin_rows = [r for r in view.rows if r.kind in (paid, received) and r has an amount]
    if not coin_rows: return []                           # no coin moved: the gateway's own check covers that
    allowed = {r.amount for r in coin_rows}
            | {the total paid, the total received}        # "forty in all"
            | {view.purse.now, view.purse.before}
    return [Fault("coin_sums", coin_rows[0],
                  "The game moved " + money.words of each row's amount + ". Do not state " + money.words(s) + ".")
            for s in sums_stated(text) if s not in allowed]

sums_stated(text) -> [copper]:
    a MONEY PHRASE is one or more pairs of (a number, a coin's name), joined by a comma or by "and".
    Each phrase is ONE sum.   "2 silver and 50 copper" -> 250.   "twelve copper" -> 12.
        a number:       digits, or a word of RESULTS.number_words
        a coin's name:  one of the coin names money.words itself writes, singular or plural
```

It reads a quantity and its unit. It does not read a verb and cannot tell "she paid twelve" from "he asked twelve". It
requires only that every sum on the page is one the game knows.

### 5.3 Check: item counts (reads numbers)

```
item_counts(text, view) -> [Fault]:
    faults = []
    for r in view.rows where r.kind in (gained, carried, left, given, sold, stored) and r has a count:
        head = the LAST word of the thing's own name, lower-cased       # "wolf pelt" -> "pelt"; "torch" -> "torch"
        for each place the text has `head`, or `head` with "s" or "es" added, as a whole word:
            n = the number standing directly before it, or before the words of the thing's name ("three wolf pelts")
            if n is a number (digits or RESULTS.number_words) and n != r.count:
                faults.append(Fault("item_counts", r,
                      "The game's count of " + the thing's name + " is " + r.count + ". Do not say " + n + "."))
    return faults
```

"Thirty copper for the two pelts" against a row of three pelts is a fault. "A pelt" and "the pelts" are not read as
counts. It needs the row to carry the thing's name and its count, which step 1's rows do.

### 5.4 Where the checks are called

```
_narrate_now(event, player_text):                          # scenes/world.py 4608, the branch for an ordinary event.
                                                           # A line's one passage comes through here too (flush calls it).
    NEW: view  = View(viewer=actor, ...)
         taken = [r for r in ledger.this_turn() if r has a say and is not told]     # the rows this passage will be handed
         seen  = []

    def outcome_feedback(draft):
        old = today's two checks, exactly as today
        NEW: faults = [f for check in (coin_sums, item_counts) if its power != off for f in check(draft, view)]
             seen.append(faults)
             new = " ".join(f.reason for f in faults if power of f.check in (send_back, withhold))
        return (old + " " + new).strip()                   # ONE message. fresh puts its own heading before it.

    result = fresh("narrate", ..., outcome_feedback=outcome_feedback)      # as today: at most one rewrite
    shown  = result.text
    if self.show_conflict(observed, shown): return         # as today

    NEW: last = the faults of coin_sums and item_counts in `shown`
         log each fault of seen[0] to the turn's `caught`, with how it ended     (section 2.5)
         if any fault of `last` has power withhold:
             self.result_alone(taken);  return             # section 6
    ... the rest as today ...
```

- **No model call is added.** `fresh` already makes at most one rewrite and already takes an `outcome_feedback`.
- **Not covered:** a fight's passages, which do not come through here; and the experimental trade path, which asks the
  model directly and is switched off in data `[measured: scenes/world.py 4623 to 4640; reader: data/rules/inventory.yaml
  12, 14]`.

---

## 6. Result alone (c224)

```
result_alone(taken):                                       # the passage is NOT shown
    op = the passage's own operation (the one open now)
    for row in taken:
        if row.kind in RESULTS.protected and the operation that wrote it is lined:
            continue                                       # its engine line is already on the page
        print its plain line, once, as the stand-in does (failures.stood_lines)
    op.ending = "result_alone"
    # The rows stay marked told: they were marked when the request was built, and this operation commits.
    # Nothing is remembered as narration, and nothing the passage named is adopted into the place.

in operation(), scenes/world.py 1854:
    NEW:  _op.present(op.id, op.ending or "shown")         # one ending for one operation
```

- **The lines the player needs are already on the page.** They were shown at each step's commit (section 3). Result
  alone prints nothing a second time.
- **When no rewrite could be had** (the model failed, or the turn had under 8 seconds), `fresh` gives back the draft
  and notes "failed" in the turn's log. The fault is still there, so the ending is result alone.
- **The model down for the first passage:** today's stand-in, with the change of section 3.3.
- **`show_conflict` is left as it is.** Its three cases end as they do today.

**Counted before it cuts.** A check at `count` never sends back and never withholds. To learn how passages would end
with a check raised, the paired run of section 8 plays the same script with it raised. Doc 42's bar is kept: a check
that catches more wrongly than rightly is taken out; and the share of turns ending with no prose is one you name.

---

## 7. Cases walked through

### 7.1 "I buy a torch." The engine takes 12 copper. The draft says "She counts out fifteen copper."

```
step:      rows paid(12), gained(torch).  The handler prints "Paid <12 copper, in the game's signs> for torch. Purse: ..."
           ensure_lines: the line holds the sum as the game prints it, and "torch": both rows are named. Nothing added.
narrator:  told "The player has paid Mara twelve copper for torch; it is settled."
checks:    coin_sums: "fifteen copper" = 15. Allowed: 12, the purse now, the purse before. A fault.
  power off:        not run. The draft is shown.
  power count:      logged as counted. The draft is shown.
  power send_back:  in the one rewrite: "The game moved twelve copper. Do not state fifteen copper."
                    whatever comes back is shown; logged mended or shown_with_fault.
  power withhold:   the same rewrite; if it still states fifteen, no passage. The "Paid ..." line is what she reads.
```

### 7.2 "I sell three pelts to the tanner." Three wolf pelts for 30 copper. The draft: "thirty copper for the two pelts."

```
rows:      received(30), sold(wolf pelt, count 3)        (the `sold` row is step 1's)
checks:    coin_sums: thirty = 30, allowed. Clean.
           item_counts: head "pelt"; "pelts" is in the text with "two" before it; 2 != 3. A fault.
```

### 7.3 "I pick up the dagger and give it to Mara." Two steps, one passage.

```
step 1:  row gained(iron dagger). The handler prints nothing.
         ensure_lines adds "Now in the pack: iron dagger."     shown at step 1's commit
step 2:  row given(iron dagger), and the handler's "Gave iron dagger to Mara."  It names the row: nothing added.
         This operation began behind the line's marker. It has a protected row, so its line is shown at its commit.
page:    "Now in the pack: iron dagger." | "Gave iron dagger to Mara." | THE PASSAGE | the talk that follows
```

### 7.4 A haggle that fails

```
handler:   "Persuasion: failure" (as today), then NEW failed(why "no_bargain"), then its passage
lines:     the data's list for no_bargain is empty, so nothing is added
passage:   held, by the check that exists today, to "this character's try did not succeed"
```

### 7.5 A purchase the purse cannot cover

```
buy_ware:      a refused row, why "Not bought: a lantern costs <40 copper>. Purse: <14 copper>"; nothing printed
ensure_lines:  no line names it -> the reason is printed as a note, before the passage
```

### 7.6 The model is down when the passage is asked for

```
the passage's operation does not commit -> today's stand-in
NEW: rows of protected kinds whose operations are lined are not printed again; other rows get their plain line
```

### 7.7 A purchase of 12 copper. The draft says, in passing, "a blade worth fifty gold in the capital".

```
coin_sums:  fifty gold is no sum the game moved. A fault.
at count:   logged; the passage is shown. This is the kind of catch the count is there to show before any power is given.
```

### 7.8 In a fight: "I knock the dagger out of his hand."

```
a fight's round is not a step, and its passage does not come through _narrate_now. This step does nothing for it.
```

### 7.9 A second character

```
Aldric's step is refused:  the row's of = Aldric; the note is printed inside Aldric's operation
the checks for Nell's passage read the operations whose actor is Nell
```

---

## 8. How to build it

**Nothing is built until you say so, and until section 10 is answered.** Each feature is one commit, its test written
first and run narrow; the full suite before each commit.

**The recordings.** They compare rows and requests exactly `[reader: tools/rerun.py 448]`. c221 adds lines to what
operations show; c222 adds rows; c223 changes three sentences the narrator is sent. Each of these makes recordings
differ on purpose. For each feature the builder replays every recording first and checks that **only** what the
feature names differs, then re-stamps by the `rebless` skill and says so in the commit.

### c221. Every protected row has a line, shown before the prose

| File | Change |
|---|---|
| `data/rules/results.yaml` (new) | `protected`, `lines` |
| `engine/results.py` (new) | Loads the file; `fallback_line`, `named_by`; a startup check: every protected kind is a declared kind of row and has lines; no line holds "you" or "your" |
| `engine/data_check.py` | Calls that check |
| `engine/operation.py` | `Operation.lined`, in memory |
| `scenes/world.py` | `ensure_lines`, called in `operation()` before the commit; `release` (section 3.2); `stood_standin` (section 3.3) |
| `tools/sim/line_first_c221_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | An item picked up from the ground shows "Now in the pack: ..." before its passage |
| 2 | A purchase shows its own "Paid ..." line and no second line |
| 3 | A row beside a line that names something else still gets its own line |
| 4 | A line of two steps, the second a purchase: its "Paid ..." line is before the line's one passage |
| 5 | A line of two steps with no protected row reads exactly as today (`page_order_722_test` passes untouched) |
| 6 | An operation rolled back shows no line |
| 7 | A fight's round and its win read exactly as today; so does one of the world's own operations |
| 8 | A passage that cannot be written: the stand-in does not repeat a line already shown |
| 9 | After a stop between commit and display, the reload shows the added line |
| 10 | A second character's step: the line is in that character's operation |
| 11 | Every line in the data fills from its row's facts with no error |

Builder: `complex-builder` (it touches the turn and what is shown).

### c222. A step that does not happen always leaves a row

| File | Change |
|---|---|
| `data/rules/told.yaml` | The purchase's reason, with no person; you read it first |
| `scenes/shop_actions.py`, `scenes/world.py`, `scenes/pastime_actions.py`, `scenes/inventory_actions.py`, `scenes/dungeon_actions.py` | The six changes of section 4 |
| `tools/sim/no_silence_c222_test.py` (new) | Each of the six: a row with `of`; and the narrator's request holds its "NOT DONE" sentence where it is a refusal |
| `tools/sim/every_kind_c222_test.py` (new) | The guard test of section 4 |

Builder: `builder`.

### c223. The narrator is told the sums; a passage is held to counts and sums

| File | Change |
|---|---|
| `scenes/shop_actions.py` | The three sentences of section 5.1 |
| `engine/passage_checks.py` (new) | `View`, `Fault`, `coin_sums`, `sums_stated`, `item_counts` |
| `data/rules/results.yaml` | `checks`, `number_words` |
| `engine/turnlog.py`, `tools/turn_counts.py` | The `caught` list, and its count |
| `scenes/world.py` | `_narrate_now` (section 5.4) |
| `tools/sim/numbers_held_c223_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | Sums: 12 paid; "twelve copper" and "12 copper" are clean; "fifteen copper" is a fault; the purse now and before are clean; "2 silver and 50 copper" is read as one sum |
| 2 | With no coin row this turn the sums check says nothing |
| 3 | Counts: three wolf pelts sold; "two pelts" and "two wolf pelts" are faults; "a pelt", "the pelts" and "two torches" are not |
| 4 | A fault of each check and one of today's checks come back to the narrator as ONE message |
| 5 | At `off` a check does not run; at `count` its fault is logged and not sent |
| 6 | Today's checks give the same verdicts as before (their own tests pass untouched) |
| 7 | The checks for one character do not read another character's operation |
| 8 | The narrator's request for a purchase holds the sum in words |

Builder: `complex-builder`.

### c224. Result alone

| File | Change |
|---|---|
| `engine/operation.py` | `Operation.ending`, in memory |
| `scenes/world.py` | `result_alone`; `_narrate_now` calls it; line 1854 records the ending |
| `tools/sim/result_alone_c224_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A check at `withhold`, the rewrite still wrong: no passage; the engine's lines are all that is shown; the operation's ending is `result_alone`, and it is not also recorded as shown |
| 2 | The rewrite mends it: the rewrite is shown; logged mended |
| 3 | No rewrite could be had: result alone |
| 4 | The model down for the first passage: the stand-in, as in c221's test 8 |
| 5 | A line of two steps, one protected and one not, its passage withheld: the protected step's line stands; the other step's row gets its plain line once |
| 6 | A row is not told twice: after result alone its `say` is not handed to a later passage |
| 7 | A withheld passage is not remembered as narration, and nothing it named becomes a part of the place |
| 8 | The three cases `show_conflict` handles end as they did |

Builder: `complex-builder`.

### The run before any check is raised

`coin_sums` and `item_counts` ship at `count`. Raising either is a later, one-line feature, after a paired run on your
card in a window you give: the same script with the check at `count` and at `withhold`, and a hand sample of what it
caught. The bar is written into this document before the window.

| | Bar |
|---|---|
| Of the passages a check caught, those a reader agrees were wrong | more than half, or the check is taken out |
| Turns that ended with no prose, on your card, with the check at `withhold` | at or under the share you name |

---

## 9. What it leaves open

- **Fights.** A won fight writes `gained` and `received` rows, and prints its "Victory" line after its passages'
  markers. Kills, flights and yieldings have no rows of their own. None of it is touched here: a fight's operation is
  not a step. Doc 42's row 4c says where a fight's rows would come from; it needs a survey of the fight that I have
  not made.
- **The dagger and the fleece.** This step would not have caught the dagger: it was in a fight. It catches the fleece
  only together with step 1, which gives the refusal a row, and through the check that exists today.
- **A thing no row names.** If a passage invents a gain the engine never considered, the number checks have nothing to
  hold it to.
- **The checks that read verbs** stay as they are, with the power they have today. Whether they should have it is your
  question 3.
- **The gateway's loop** still sends a passage back one fault at a time. A passage can be sent back there and again by
  `fresh`.
- **The experimental trade path** is not covered. It is switched off.
- **`fresh` does not test for room before its rewrite.** Doc 42 would have the second passage asked only when there is
  room. That is a change to every rewrite and is not made here.
- **Steps the reader dropped** already leave a row the narrator is told. They get no engine line here.
- **A gift between two players** gives only the giver a line.
- **After a crash,** the reload may print a plain line for a row whose engine line it also shows.
- **"A pair of bandages", "both torches", "a handful of coin".** The number checks read digits and number words only.
- **A note that is not a result,** printed by a step that also wrote a protected row, moves ahead of the passage with
  the rest of that step's notes.

---

## 10. Yours to decide

| | The decision | What I recommend, and why |
|---|---|---|
| 1 | **Is this built on the trial branch, or does result first stay in doc 42's order on the main line?** There it is phase 2, behind phase 1's gate, the first-hour and Maren steps, and card session 1. | The trial branch, after step 1, since it leans on rows the main line does not have. Doc 42's rows are then marked as met from here when it is ported. It is your plan to change. |
| 2 | **In a line of several steps, may a later step's engine lines come before the line's one passage?** Today they come after, by f722. Your decision 2 says the result comes before the prose. | Yes, for a step that wrote a protected row, and for no other. Without it, "result first" is true only of a line's first step. |
| 3 | **The checks that read verbs.** Your limit for this work is no word list deciding meaning. On this branch such a check already takes a passage off the page, and doc 42's exact checks include "told dead" and "told gained". | Leave what exists as it is. Give no new check that power unless it reads only numbers and names. A trained check of the passage (doc 67) is the way to read verbs. |
| 4 | **Number words and coin names in a list in data.** `coin_sums` needs "twelve" and "copper". | Allow it. It reads a quantity, not a meaning. |
| 5 | **The narrator is told the sum of a purchase or a sale.** Three sentences change. | Yes. Today it has to make one up. |
| 6 | **The new lines** of section 2.2, and the reworded reason for a purchase not afforded. | You read them first. |
| 7 | **The share of turns that may end with no prose.** | Named by you after the paired run, before any check is raised. |

---

## 11. What changed from doc 42's rows 4b to 4d, and why

| Doc 42 | Here | Why |
|---|---|---|
| A protected step's line is "printed before the step asks for its passage"; handlers that print after are moved | Two rules in two places: before a step commits, each protected row has a line; at commit, a protected step's lines are shown ahead of any passage | No handler has to be found and moved, and a new one cannot forget. And it reaches the later steps of a line, which moving a handler's print would not. |
| Each new kind of row needs a result line | A fallback line for each protected kind, used only for a row its handler did not name | Most handlers already print a good line |
| One fact pass in the gateway, every check in it | Two new checks joined to the one rewrite `fresh` already makes; the gateway's loop left alone | Smaller, and no model call is added. The gateway's loop is left for later. |
| Exact checks: sums, counts, a creature told dead, an item told gained or lost, a refused step told as done | New checks read numbers only: sums and counts | Your limit on word lists; and doc 42 says of itself that its verb checks aim worst |
| The passage is held to sums | And the narrator is first told the sum | It was not being told |
| `result_stands` in three positions: off, count, on | A power for each check: off, count, send back, withhold | The same idea, set check by check |
| A fight's falls and flights become rows; the fight's order kept | Fights are left out whole | It needs a survey of the fight |
| `contradicts_nothing` and its fixed line retired | Kept as they are | Nothing here replaces what they catch |
| Written for the main line as it stood on 2026-11-23 | Written for the trial branch | That is where the rewrite is, and it has rows and a check the main line lacks |

Unchanged from doc 42: the result first; the engine's lines alone when a protected passage fails twice; today's stand-in
when the model is down; a rolled-back operation shows nothing; counted before it cuts; the guard test that plays every
kind into a refusal; you read every new line.

---

## 12. How far to trust this

- **It is my own design, in its second draft.** The first was judged unbuildable, feature by feature, by a reader with
  the code open.
- **I have now read the heart of it myself:** how an operation holds and releases its lines, the test that pins the
  page's order, the commit, `fresh`, the narrator's path and the fight's win. The rest is the survey's or the reader's.
- **It would not have caught the two faults the proposal began from** (section 9).
- **`coin_sums` may catch good passages** (section 7.7). That is why it ships counting only.
- **Nothing here is measured.**

### 12.1 The blind reader's reading of the first draft

One reader (Opus) was given the first draft and the code, and none of the project's other writing. They checked 22 of
its claims against the code and walked eleven cases.

**Their verdict:** c222 mostly; **c221, c223 and c224 no.**

| Found | What was done |
|---|---|
| In a line of several steps, a later step's lines already wait behind the passage, so my rule would have added a second line and left the real one after the prose | Read and described (section 1.2); the lines of a protected step are now shown at its commit (section 3.2); the change of order is put to you (question 2) |
| A fight does write rows, through the pack and the purse; my rule would have put lines in front of its passages | Corrected (section 1.8). The rule applies to steps only, and fights are left as they are. |
| Many protected rows have no facts to fill a line from | Step 1 is a stated prerequisite; a line that cannot be filled is not printed and fails the guard test |
| The added line came after the commit, so it would not be saved or shown again after a crash | It is printed before the commit, through the held console (section 3.1) |
| "One line an operation" let an unrelated line stand in for a result | A line counts for a row only if it holds that row's label, sum or reason |
| The world's own operations would have got lines too | Steps only |
| The existing checks were described wrongly: "nothing was gained" makes a second rewrite and can replace the passage; the conflict check has a third case that prints a sighting | Described as they are (section 1.5), and left untouched; they are no longer wrapped into the new checks |
| The ending would have been recorded twice | One ending for one operation (section 6) |
| "No room" could not be told from a failed rewrite; and the time rule was wrong | Both end as result alone; the rule is corrected (sections 1.7, 6) |
| The counts were to go in the gateway's process-wide table, which three tests pin and which is state on a module | They go in the acting character's turn log (section 2.5) |
| At `count` there is no rewrite, so "how it would have ended" cannot be known | At `count` it is logged as counted; the paired run shows the rest (section 6) |
| The narrator was never told the sum it was to be held to | It is told (section 5.1; question 5) |
| A mixed sum ("2 silver and 50 copper") was read as two sums; a name of two words ("wolf pelt") was missed | A money phrase is one sum; counts match on the name's last word (sections 5.2, 5.3) |
| `fresh` already adds the heading my feedback also added | The feedback has no heading |
| The checks would have read every character's rows | They read the viewer's own operations |
| A fixed line with "You" printed from code; a reworded reason kept in code | The fixed line is not used; the reason is in data |
| The guard test could not tell "told it done" without a model, and had no method for fifty kinds | It checks the row and the line, for a list that starts with fourteen kinds and grows |
| The stand-in would have repeated every engine line in other words | It skips rows whose line was shown (section 3.3) |

**Not corrected, and said in section 9:** the experimental trade path; a gift between two players; `fresh` not testing
for room.

**Nobody has read this second draft.** Of the reader's 22 checked facts, 14 were right, 4 not quite and 4 wrong.

---

## Appendix A. `data/rules/results.yaml`

```
protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]

lines:                     # section 2.2. Each value a list of lines; `failed` is keyed by the row's why.
    gained:   [...]
    ...
    failed:   {heavy: [...], full: [...], none_found: [...], no_bargain: [], asked: [], other: [...]}

checks:                    # section 2.3
    coin_sums:    {power: count}
    item_counts:  {power: count}

number_words: {one: 1, two: 2, three: 3, ..., twenty: 20, thirty: 30, ..., hundred: 100}
```

Checked at startup: every protected kind is a declared kind of row; every kind but `refused` has lines; every check
named is one the code has; every power is one of the four; no line holds "you" or "your".
