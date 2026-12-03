# 69. Step 2: the result first

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner. Third draft, after two blind readers each checked a
draft against the code.**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The second build step of the proposed engine (doc 67), designed so that it fits that proposal and so that
someone who has never seen this project could build it. It covers the same ground as rows 4b, 4c and 4d of doc 42, which
you approved on 2026-11-23. **Doc 42 stands until you approve a change.** Section 11 says where this differs and why.

**It is built after step 1.** It needs these things from doc 68's feature c217, and nothing else of that document:

```
the kinds `sold` and `stored` declared
on every row that records a thing changing hands:
    of            whose act it was
    moved.name    the thing's name          moved.n    how many
    facts.what    the thing's label
a `left` row when an item is set down, and a `given` row for every gift of goods
```

**Decided by the owner on 2026-12-02** ("I agree with your recommendations", to the three I had put first): in a
line of several steps, an engine line that names a protected row comes before the line's one passage (question 2). The
other questions of section 10 are open.

**Marks.** `[owner]` your own words or ruling. `[code]` found in the code by a helper's survey, with file and line, in
the worktree `codex/trial-62`. `[reader]` checked in the code by a blind reader of section 12. `[measured]` I read it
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
  to attack, and every step left unrun when a line is halted `[code: survey S2 section 4; reader]`.
- **The narrator is not told the sum a purchase cost,** and nothing holds a passage to it. The check on coin passes as
  soon as any coin moved `[measured: scenes/shop_actions.py 308; reader: engine/purse.py 95]`.

### 0.2 What this step does, on one page

```
before                                              after
------                                              -----
a result may have no engine line                    every protected row of a step has an engine line           (c221)
a later step's lines follow the line's passage      an engine line that names a protected row comes before
                                                    the passage, whichever step it is                          (c221)
some steps that do not happen leave no row          every such step leaves a row                               (c222)
the narrator is not told the sum; no check          the narrator is told the sum, and two checks that read
holds a count or a sum                              numbers hold a passage to counts and sums                  (c223)
a wrong passage is rewritten once and then shown    a passage that still contradicts a protected row is
                                                    not shown: the engine's lines stand alone                  (c224)
```

Four features, each its own commit, in this order (section 8). None asks the model anything new.

| | The clause |
|---|---|
| c221 | Every protected row of a step has an engine line, and that line comes before any prose. |
| c222 | A step that does not happen always leaves a row. |
| c223 | The narrator is told the sums; a passage is held to the counts and sums of the turn's rows. |
| c224 | A passage that still contradicts a protected row is not shown; the engine's lines stand alone. It counts before it cuts. |

**Fights are not in this step** (section 9). A step in which a fight begins or is fought keeps the order it has today.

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
| marker | The place, in what an operation holds, where a passage will go. |
| fault | One place where a passage contradicts a row. |
| power | What a check may do with a fault: nothing, count it, send the passage back, or withhold it. |
| stand-in | Plain lines the engine prints today when a passage could not be written at all. |
| result alone | A new ending: the passage is not shown, and the engine's lines are all the player reads. |
| recording | A saved play session that the tests replay, comparing every row, every request and the whole save. |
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
| 2. Take the id, and hand it on | The checks are given one viewer's id and read only rows whose `of` is that character |
| 3. What is saved or recorded says whose it is | Every new row carries `of`. What the checks caught is written on the turn's log row, which carries its actor. |
| 4. What someone knows is kept by character id | Result alone prints a row only to the character it is for |
| 5. No state on a module | What an operation has given lines to, and how a passage ended, live on the operation. Nothing is added to the gateway's process-wide counts. |
| 6. A view is built for a viewer's id | An engine line is printed inside its operation, so it goes to the page of the character whose operation it is |
| 7. New words add nothing to the debt | No new line says "you" or "the player": "Now in the pack: a torch." |
| 8. The second case is a second character | Each of the four tests runs a second character's step and checks the line, the row's `of` and the checks are theirs |

| Thing | Whose it is |
|---|---|
| A row, and its engine line | The acting character's |
| The checks over a passage | The viewer's the passage is written for |
| A passage's ending | That passage's operation, which belongs to one character |
| What the checks caught | The turn's log row, which names its actor |

**Debts this step does not pay and does not add to** `[reader]`: the telling's working state (what waits to be told, the
operations of the line) is kept on the scene, one copy for whoever acts; a row is marked told once, for everyone; the
turn log's open row is shared by the process; the sentences the narrator is sent say "the player"; and in a gift or a
trade between two players only the one who acted gets a line.

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| The rule that a protected row always has an engine line | `protected(row)` and `rule.lines` (its sections 2.1 and 10) |
| Lines in data that do not say "you" | The result lines that serve one player or a group |
| A row for every step that does not happen | "Every step leaves a row" (its section 5.1) |
| The number checks, each with a power | `check_passage`; and the place a trained check of the passage would later be added |
| Result alone | `narrate_checked` giving back no passage |

What is **not** carried over: this step leaves the telling where it is today, one passage a step or a line. Doc 67 tells
once, at the end of a round. The rows, the lines, the checks and the ending stay; where the lines are printed moves.

---

## 1. What the game has today

A builder needs this to find their way. Each fact is marked by who read it. Line numbers are close, not exact.

### 1.1 The path of one typed line `[code; the operation's own lines are measured]`

```
play(text)                      scenes/world.py 1525
  turn(text)                    2645     opens the turn's time budget and its record
    the line is read into a plan of steps
    for each step:
      operation("action:<kind>")  1726   ONE transaction, written as a block:
            real = self.hold(op)         1780   from here everything the step prints is HELD on the operation
            try:     yield op            1782   the step's handler runs here
            finally: self.unhold(real)   1784   the console is real again
            ... the operation's record and what it showed are saved (near 1827) ...
            _op.end("committed")         1846
            self.release(op, ...)        1853   what it held reaches the page
            _op.present(op.id, "shown")  1854
        the handler, on_<kind>(intent, text): changes the world, writes rows (ledger.add),
            prints engine lines (console.ledger, console.note), and calls self.narrate(event, text)
    the passage(s) are written    2030   each is an operation of its own: _narrate_now (4608) -> fresh (scenes/voice.py 90)
    the world's own work, each an operation
```

- A fight's **round** is not a step. It runs in the operation of kind `line`.
- A fight can **begin** inside a step: "attack" starts it and plays the first blows in `action:attack` `[reader:
  scenes/world.py 6647 to 6651]`.
- `console.action_result(text)` prints a note, so it is held as a note `[reader: ui/console.py 480 to 492]`.

### 1.2 What is shown when `[measured: scenes/world.py 1898 to 1962, 4184 to 4219; tools/sim/page_order_722_test.py]`

```
self.narrate(...) puts a MARKER in what the operation holds: "the passage goes here".

release(op), at commit:
    what the operation held BEFORE its first marker   -> shown at once
    what it held AFTER a marker                        -> waits, and is shown after that passage
    (one exception: the fight's pane is shown at once even behind a marker, but not behind a fight's opening)
```

**A line of one step** gets a passage for each `narrate` call its handler makes. The page reads: what the handler
printed first, the passage, what it printed after.

**A line of several steps gets ONE passage for the whole line,** written after the last step. And every operation
that starts while that passage is still owed **begins with the marker** (`hold`, 1912). So all that a later step
prints waits behind the passage:

```
"I look the square over and wait by the well."      the page:  step 1's first lines | THE PASSAGE | step 1's later lines
                                                               | step 2's lines
```

That order was chosen on purpose (feature f722), and a test pins it.

**Some steps tell that passage themselves, from inside.** A talk does, and so does a gift (it ends in a talk), the
start of a fight, and a few others: each calls `flush` `[reader: world.py 5851, 521, 487; scenes/road_actions.py 298]`.
`flush` takes what the operation has held since the marker, tells the passage, and puts those lines back after it:

```
"I pick up the dagger and give it to Mara."         the page:  ... | THE PASSAGE | "Gave iron dagger to Mara." | her reply
```

**So in a line of several steps, the engine line of every step after the first is read after the prose that tells it,**
whether the passage is told at the end or from inside a step.

### 1.3 Rows `[code]`

```
ledger.add(kind, facts=None, **fields) -> row       engine/ledger.py 87
    kind      one of the declared kinds, or it raises
    facts     labels only (what, who, amount), never ids. Not every row has them.
    say       the sentence the NARRATOR is told
    told      set at the moment the row's `say` is handed to a narrator's request
    op        the open operation's id. The operation keeps its rows (op.rows), and those are saved.
```

A coin row (`paid`, `received`, and `given` for a gift of coin) carries `amount` in copper and `of`. Some carry no
`facts` `[reader: the sale, a dungeon find, a gift]`.

The narrator's request holds: "WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it):" followed
by the `say` of every row not yet told `[code: scenes/world_prompts.py 226]`.

### 1.4 Refusals and failed tries `[reader]`

```
refuse_for(actor, say, needed_by_rest=None, shown=True, private=False)        scenes/world.py 2858
    writes a `refused` row: of=actor, why=the reason, say="NOT DONE, never show it done: ..."
    if shown: prints the reason as a note, and adds it to the night's log of refusals
    halts the later steps when they rest on this one
    Some callers pass shown=False with a reason that is not written for a player.

failed(actor, step=None, after=None, why="")                                  scenes/world.py 2892
    writes a `failed` row: of=actor, why, and `what` (the reader's summary of the step). No `say`, no line, no halt.
    Reasons in use today include heavy, full, locked, failure, "not here", and others.
```

When a line is halted, the steps after the halt are simply not run. They leave no row `[measured: scenes/world.py 2755
to 2761; reader]`.

### 1.5 The checks a passage meets today

```
In the gateway (llm/gateway.py 274 to 475): up to three tries, the first fault only.
    Among them: a creature that is not here; coin told moving when NO coin moved at all this turn.

In fresh() (scenes/voice.py 90 to 146): ONE rewrite, for any of                                       [measured]
    stale phrasing; worn words; speech put in the player's mouth;
    outcome_feedback(draft): a caller's own check. fresh puts "CONTRADICTED THE GAME RESULT: " before it,
        and the counting tool files a rewrite under that heading as "lock or item outcome".
    If the rewrite cannot be had, or still contradicts, fresh gives back what it has and notes it in the turn's log.

outcome_feedback for a narrator's passage (scenes/world.py 4653):                                     [measured]
    engine/outcome_prose.py: a passage claiming a transfer this character FAILED to make, for the steps pick up,
        steal, buy, give, drop and sell; or opening a lock that is still shut; or missing a creature sighting.
        It reads the passage with patterns for "you take / pocket / give ...".
    engine/voice_rules.py contradicts_nothing: a passage claiming gain when the event said nothing was gained.

After fresh, in _narrate_now (4665 to 4679):                                                          [measured]
    show_conflict: if the passage STILL has one of those three conflicts, it is not shown. In its place:
        the sighting's own line; or "{Lock} is locked."; or "You make the attempt, but nothing comes of it.";
        and a plain line for each fact the passage alone would have told.
    then, for "nothing was gained": one more rewrite of its own, and if that fails, the fixed line above.
```

So this branch already withholds a passage in three cases. It has no name for that ending and keeps no count of it.

### 1.6 Endings today `[measured: scenes/world.py 1854, 2066 to 2072; code: engine/operation.py 148]`

```
operation.present(op.id, how):   how is "shown", "stand_in" or "recovered"
    shown       recorded when an operation commits
    stand_in    the passage could not be written: one plain line for each row not yet told that has facts
                (stood_standin), or one line that "the deed stands" when there is none
```

### 1.7 Time `[measured: engine/budget.py 139 to 158]`

A call the turn needs is refused for time only when less than 8 seconds are left. `fresh` does not test for room before
its rewrite.

### 1.8 Sums in words and signs `[measured: engine/money.py 38, 53; reader]`

```
money.fmt(12)    -> the game's coin signs, as engine lines print them
money.words(12)  -> "12 copper"            money.words(250) -> "2 silver and 50 copper"
```

`money.words` writes digits and the coins' names, which are the ids in `data/rules/currency.yaml`: gold, silver, copper.

### 1.9 What the narrator is told about a purchase `[measured: scenes/shop_actions.py 308, 414, 539]`

```
"The player has paid {seller} for {ware}; it is settled."
"The player has bought {item} from {seller}; it is settled."
"{buyer} has bought {what} from the player and paid for {them}; it is settled."
```

None gives the sum. The engine line does ("Paid ... for ..."), in coin signs, but the narrator is not shown engine lines.

---

## 2. What the engine keeps after this step

### 2.1 Which rows are protected, and in which operations

```
data/rules/results.yaml
    protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]
```

That is three of your four kinds: trades (`paid`, `received`, `sold`), items (`gained`, `carried`, `left`, `given`,
`stored`), refusals and failed tries. **Kills are not here,** because fights are not in this step.

The protection applies to **a plain step**:

```
plain_step(op) -> yes | no:
    op.kind begins "action:"
    and every marker it holds is the line's ("line") or its own passage's ("passage")
    and it holds no call to the fight's pane
```

So it does not apply to a fight's round, to a step in which a fight begins, to the world's own operations, or to a
passage's operation.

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
        paid:     ["Paid: {sum}."]
        received: ["Received: {sum}."]
        failed:                     # by the row's `why`. ONLY the reasons listed here get a line.
            heavy:      ["Too heavy to carry off."]
            full:       ["Hands full. It stays where it lies."]
            none_found: ["Nothing was found."]
        # a `refused` row gets no fallback: its handler shows its reason, or has chosen not to
```

- They are examples. **You read them before they ship.** None says "you".
- `{what}` is the row's `facts.what`. `{sum}` is `money.fmt` of the row's `amount`, so a coin row needs no facts.
- A `failed` line names no thing, because that row's `what` is the reader's summary of the step, and an engine line
  never repeats words that came from the typed line.
- A `failed` row whose reason is not listed gets nothing. Its handler tells it today, and a general "nothing came of
  it" would stand beside the handler's own line.

### 2.3 The checks and their power

```
data/rules/results.yaml
    checks:
        coin_sums:    {power: count}         # NEW (section 5.3)
        item_counts:  {power: count}         # NEW (section 5.4)

power:   off         the check does not run
         count       it runs and what it finds is logged; the passage is treated as clean
         send_back   its faults go into the ONE rewrite fresh already makes; whatever comes back is shown
         withhold    as send_back; and if a fault is still there afterwards, the passage is not shown (section 6)
```

A new check ships at `count`. It is raised only after a run shows what it catches rightly and wrongly (section 8).

**The checks that exist are not in this table and are not touched.**

### 2.4 What an operation remembers of its telling

```
Operation gains two fields, in memory only (not in what is saved):
    lined    the rows of this operation that section 3 has matched to an engine line, or given one
    ending   none | "result_alone"         # set by section 6, on a passage's own operation only
```

### 2.5 What the checks caught

```
the turn's log row gains one list, `caught`. Each entry:
    check     coin_sums | item_counts
    power     the check's power at the time
    ended     counted            (power count: the passage was shown as it was)
            | mended             (the rewrite came back clean)
            | shown_with_fault   (power send_back: the rewrite still had it, and was shown)
            | result_alone       (power withhold: the rewrite still had it, or no rewrite could be had)
```

It is written by a new function `turnlog.caught(...)`, beside the one that logs rewrites `[reader: engine/turnlog.py
239]`. The turn's log row names its actor. The counting tool, the night runner and the hour's runner each carry the
turn log's fields by name, and each gains this one (section 8).

---

## 3. Every protected row has an engine line, shown before the prose (c221)

One function does both halves. It is called at two moments. `release` is not changed.

```
ensure_lines(op):                                          # NEW, in scenes/world.py
    if not plain_step(op): return
    for row in op.rows where row.kind in RESULTS.protected and row not in op.lined:
        line = the first note or ledger line op holds that names the row            (named_by, below)
        if line is none:
            text = fallback_line(row, turn)
            if text: print it as a ledger line        # it is held like any other, so it is saved with the operation
                     line = that held line
        if line is not none:
            op.lined.add(row)
            if line sits after the operation's first marker:
                move it to just before that marker, keeping the order of the lines moved

named_by(row, text) -> yes | no:                           # does this engine line name this row?
    key = row.moved.name, if the row has it                # the thing's own name
        | money.fmt(row.amount) or money.words(row.amount), for a coin row         # either form
        | row.why, for a `refused` row                     # its reason, which is the note its handler printed
        | none, for a `failed` row
    return key is not none and key in text

fallback_line(row, n) -> text | none:
    if row.kind == refused: return none
    lines = RESULTS.lines[row.kind];  if row.kind == failed: lines = lines.get(row.why)
    if not lines: return none
    return lines[n % len(lines)] filled with what = row.facts.what and sum = money.fmt(row.amount),
           or none when the line needs `what` and the row has none
```

**Where it is called.**

```
1. At the end of every step, while its output is still held.            in operation(), scenes/world.py 1781 to 1784:
        try:
            yield op
            NEW: self.ensure_lines(op)         # reached only when the step's body did not raise
        finally:
            self.unhold(real)

2. Before a step tells the line's passage from inside itself.           at the top of flush(), scenes/world.py 4184:
        NEW: if an operation is open: self.ensure_lines(op)            # before flush looks for the marker
```

Moving a line to before the marker is all that is needed: `release` and `flush` already show at once whatever stands
before a marker.

- **A handler that already names the result adds nothing.** "Paid ... for torch" holds the sum and the thing's name, so
  both rows of a purchase are named and no fallback is printed.
- **A line about something else does not count and does not move.** "Persuasion: success", or a level-up note, names no
  row. It stays where it is.
- **What changes for a player:** picking up an item from the ground now shows "Now in the pack: ..."; a thing too heavy
  shows "Too heavy to carry off."; and in a line of several steps, the line that names a later step's result is read
  before the passage (below).
- **A step that raises shows nothing.** `ensure_lines` is not reached, and the operation is undone.

**This changes the page's order for lines of several steps** (section 1.2):

```
"I look the square over and buy a torch."
today:    step 1's first lines | THE PASSAGE | step 1's later lines | "Paid ... for torch. Purse: ..."
after:    step 1's first lines | "Paid ... for torch. Purse: ..." | THE PASSAGE | step 1's later lines

"I pick up the dagger and give it to Mara."
today:    THE PASSAGE | "Gave iron dagger to Mara." | her reply
after:    "Now in the pack: iron dagger." | "Gave iron dagger to Mara." | THE PASSAGE | her reply
```

A later step that is refused with a shown reason is read before the passage too. The test that pins today's order uses
steps with no rows, so its checks still pass; but what its last check says of refusals is no longer true of a real
refusal, so its wording is changed and new cases pin the new order. It is your decision 2 against the order chosen in
f722, and it is question 2 in section 10.

### 3.1 The stand-in does not say it twice

When a passage cannot be written at all, the stand-in prints a plain line for each untold row that has facts.

```
stood_standin:                                             # scenes/world.py 2066
    rows = the untold rows that have facts, as today
    NEW: of those, a row that is in its own operation's `lined` is marked told and NOT printed
         # its operation is found by the row's `op` id among the operations of this line
    the rest as today; if none is left to print, nothing is printed in place of "the deed stands"
```

---

## 4. A step that does not happen always leaves a row (c222)

`[code: survey S2 section 4; the last three rows are the second reader's]`

| Where | Today | After |
|---|---|---|
| A purchase the purse cannot cover, `scenes/shop_actions.py` 283 and 381 | A `refused` row with `shown=False`; nothing printed unless a quiet path prints it; the reason is built in code and says "You" | The reason is `told.say("cannot_pay", turn, ware=..., price=..., purse=...)`, with the sums as the line prints them today. The row is written with `shown=True`, except on the quiet path, which already prints it. |
| An attack with nobody or nothing to attack, `scenes/world.py` 6659 | A note; no row | The note as it is, and beside it `refuse_for(actor, the same words, needed_by_rest=False, shown=False)` |
| A haggle that fails, `scenes/pastime_actions.py` 169 | "Persuasion: failure" and prose; no row | `self.failed(actor, why="no_bargain")` before its `narrate` |
| A forage for a plant that does not grow here, where nothing grows, or that finds nothing, `scenes/inventory_actions.py` 1137, 1143, 1173 | Prose only | `self.failed(actor, why="none_found")` before each `narrate` |
| A dungeon search that finds nothing, `scenes/dungeon_actions.py` 317 | Prose only | The same |
| A sale that stops to ask who buys, `scenes/shop_actions.py` 496 | The question is printed; no row | `self.failed(actor, why="asked")`. The check that exists then holds the passage to "not sold". |
| A gift of coin refused for want of trust, `scenes/inventory_actions.py` 584 to 588 | No row `[reader]` | `refuse_for(actor, its words, shown=False)` beside what it prints today |
| The steps left unrun when a line is halted, `scenes/world.py` 2755 to 2761 | Nothing | One `not_done` row naming them, as the steps the reader dropped get today (3698): `of`, and the same "NOT DONE this turn, never show them done: ..." for the narrator |

- Each new row carries `of`.
- **What these rows do today is small.** A `failed` row for a haggle or a forage is read by no check: the check that
  exists covers taking, buying, giving, dropping and selling only. The rows are there so the turn's record is whole,
  so `none_found` gets its line, and so doc 67's rule that every step leaves a row is already true.
- The `not_done` row is the one with an effect now: the narrator is told the unrun steps were not done.

**The guard test.** It reads the kinds of action from `engine/actions.py BY_KIND`. It holds two lists written out in
full: `COVERED`, the kinds for which it plays a hand-written case in which the step does not happen; and `OWED`, every
other kind, by name. For each covered kind it checks: a `refused`, `failed` or `not_done` row with `of`; and, where the
row is protected and has a line, that the line is shown before any prose. A kind in neither list fails the test, and
`OWED` may only shrink. `COVERED` starts with the fourteen kinds this step and step 1 touch: pick up, drop, show, give,
use, store, retrieve, buy, sell, attack, haggle, forage, search, equip. (Doc 42 asks for this test in its row 4c. It
does not try to tell whether a passage "told it done": that takes a model.)

---

## 5. Holding a passage to counts and sums (c223)

### 5.1 The narrator is told the sum

The three sentences of section 1.9 gain the sum, written by `money.words`:

```
"The player has paid {seller} {money.words(sum)} for {ware}; it is settled."              ... "12 copper" ...
"The player has bought {item} from {seller} for {money.words(sum)}; it is settled."
"{buyer} has bought {what} from the player for {money.words(sum)}; it is settled."
```

A narrator who is not told the sum will make one up. It is not fair to hold a passage to a number it was never given.

### 5.2 Reading a number

A new module, `engine/passage_checks.py`. It asks no model.

```
number_at(words, i) -> (value, how many words) | none:
    digits:                                              "12", "250"
    number words, from RESULTS.number_words (the units one to nineteen, the tens twenty to ninety, hundred, thousand):
        <unit>                                           "seven"
        <ten> [<unit>]                                   "twenty", "twenty five", "twenty-five"
        <unit> hundred [and] [<ten> [<unit>] | <unit>]   "two hundred and fifty"
        <unit> thousand, then any of the above           "three thousand two hundred"
    "a" and "an" are not numbers.
```

### 5.3 Check: coin sums

```
View                                      # built once for one passage
    viewer   the character id the passage is written for
    rows     the rows of this line's STEPS (operations whose kind begins "action:") whose `of` is the viewer, in order
    purse    now: the viewer's coin.   before: now + what the rows paid or gave in coin - what the rows received

Fault = { check, row, reason }            # reason: one sentence for the narrator

coin_sums(text, view) -> [Fault]:
    coin_rows = [r for r in view.rows if r has an `amount` and r.kind in (paid, received, given)]
    if not coin_rows: return []                           # no coin moved: the gateway's own check covers that
    allowed = {r.amount for r in coin_rows}
            | {the total paid and given, the total received}
            | {view.purse.now, view.purse.before}
    return [Fault("coin_sums", coin_rows[0],
                  "The game moved " + money.words of each row's amount + ". Do not state " + money.words(s) + ".")
            for s in sums_stated(text) if s not in allowed]

sums_stated(text) -> [copper]:
    a MONEY PHRASE is one or more pairs of (a number, a coin's name), joined by a comma or by "and".
    Each phrase is ONE sum.   "2 silver and 50 copper" -> 250.   "two hundred and fifty copper" -> 250.
        a number:       number_at
        a coin's name:  gold, silver or copper, from data/rules/currency.yaml, with or without a final "s"
```

It reads a quantity and its unit. It does not read a verb and cannot tell "she paid twelve" from "he asked twelve". It
requires only that every sum on the page is one the game knows.

### 5.4 Check: item counts

```
item_counts(text, view) -> [Fault]:
    faults = []
    for r in view.rows where r.kind in (gained, carried, left, given, sold, stored) and r has `moved`:
        name = r.moved.name, lower-cased;  head = its last word          # "wolf pelt" -> "pelt"
        for each place the text has `name` or `head`, alone or with "s" or "es" added, as whole words:
            n = number_at just before it                                 # "two pelts", "two wolf pelts"
              | number_at just before one word and "of" before it        # "three sprigs of yarrow"
            if n is a number and n != r.moved.n:
                faults.append(Fault("item_counts", r,
                      "The game's count of " + r.moved.name + " is " + r.moved.n + ". Do not say " + n + "."))
    return faults
```

"Thirty copper for the two pelts" against a row of three pelts is a fault. "A pelt" and "the pelts" are not read as
counts.

### 5.5 Where the checks are called

`fresh` gains one argument, so that a fault of number has a heading of its own and is counted apart from "lock or item
outcome":

```
fresh(..., outcome_feedback=None, NEW numbers_feedback=None):                     # scenes/voice.py 90
    NEW: numbers = numbers_feedback(text) if numbers_feedback else ""
         if numbers: parts.append("STATED A COUNT OR A SUM THE GAME DID NOT: " + numbers)
    ... the one rewrite, as today ...
    NEW: after the rewrite, numbers_feedback(now) is asked as outcome_feedback(now) is: if either still finds
         something, that is logged, and the rewrite is what fresh gives back
```

```
_narrate_now(event, player_text):                          # scenes/world.py 4608, the branch for an ordinary event.
                                                           # A line's one passage comes through here too (flush calls it).
    NEW: view  = View(viewer=self.acting, ...)
         taken = [r for r in ledger.this_turn() if r has a say and is not told]     # gathered BEFORE the request is
                                                                                    # built: building it marks them told
         first = none

    NEW: def numbers_feedback(draft):
             faults = [f for check in (coin_sums, item_counts) if its power != off for f in check(draft, view)]
             if first is none: first = faults                                       # what the DRAFT had
             return " ".join(f.reason for f in faults if power of f.check in (send_back, withhold))

    result = fresh("narrate", ..., outcome_feedback=outcome_feedback, numbers_feedback=numbers_feedback)
    shown  = result.text

    NEW: last = the faults of the two checks in `shown`
         for each fault of `first`: turnlog.caught(its check, its power, how it ended)      (section 2.5)
    if self.show_conflict(observed, shown): return         # as today
    NEW: if any fault of `last` has power withhold:
             self.result_alone(taken);  return             # section 6
    ... the rest as today ...
```

- **No model call is added.** `fresh` already makes at most one rewrite.
- **Not covered:** a fight's passages, which do not come through here; and the experimental trade path, which asks the
  model directly and is switched off in data `[measured: scenes/world.py 4623 to 4640; reader: data/rules/inventory.yaml
  12, 14]`.

---

## 6. Result alone (c224)

```
result_alone(taken):                                       # the passage is NOT shown
    viewer = self.acting
    for row in taken:
        if row has `of` and it is not the viewer:            continue      # another character's
        if row has `visible_to` and the viewer is not in it: continue
        if row is in its own operation's `lined`:            continue      # its engine line is already on the page
        if row has no facts:                                 continue      # nothing to fill a line from, as the stand-in has it
        print its plain line, once, as the stand-in does (failures.stood_lines)
    self._wrote_turn = True                                # so the room does not add a line as if nothing was told
    op = the operation open now
    if op.kind does not begin "action:":  op.ending = "result_alone"       # a passage's own operation
    # When the passage was being told from inside a step, the step keeps "shown": its lines were.
    # The rows stay marked told: they were marked when the request was built.
    # Nothing is remembered as narration, and nothing the passage named is adopted into the place.

in operation(), scenes/world.py 1854:
    NEW:  _op.present(op.id, op.ending or "shown")         # one ending for one operation
```

- **The lines the player needs are already on the page.** They were put before the passage's place by section 3.
- **When no rewrite could be had** (the model failed, or the turn had under 8 seconds), `fresh` gives back the draft.
  The fault is still there, so the ending is result alone.
- **The model down for the first passage:** today's stand-in, with the change of section 3.1.
- **`show_conflict` is left as it is.** Its three cases end as they do today.
- Whatever the ending on the operation, `turnlog.caught` records `result_alone` for the fault.

**Counted before it cuts.** A check at `count` never sends back and never withholds. To learn how passages would end
with a check raised, the paired run of section 8 plays the same script with it raised. Doc 42's bar is kept: a check
that catches more wrongly than rightly is taken out; and the share of turns ending with no prose is one you name.

---

## 7. Cases walked through

### 7.1 "I buy a torch." The engine takes 12 copper. The draft says "She counts out fifteen copper."

```
step:      rows paid(12), gained(torch).  The handler prints "Paid <12 copper, in coin signs> for torch. Purse: ..."
           ensure_lines: that line holds the sum in signs, and "torch": both rows are named. Nothing added, nothing moved.
narrator:  told "The player has paid Mara 12 copper for torch; it is settled."
checks:    coin_sums: "fifteen copper" = 15. Allowed: 12, the purse now, the purse before. A fault.
  power off:        not run. The draft is shown.
  power count:      logged as counted. The draft is shown.
  power send_back:  in the one rewrite: "The game moved 12 copper. Do not state 15 copper."
                    whatever comes back is shown; logged mended or shown_with_fault.
  power withhold:   the same rewrite; if it still states fifteen, no passage. The "Paid ..." line is what she reads.
```

### 7.2 "I sell three pelts to the tanner." Three wolf pelts for 30 copper. The draft: "thirty copper for the two pelts."

```
rows:      received(30), sold(wolf pelt, 3)              (the `sold` row is step 1's)
checks:    coin_sums: thirty = 30, allowed. Clean.
           item_counts: head "pelt"; "pelts" is in the text with "two" before it; 2 != 3. A fault.
```

### 7.3 "I pick up the dagger and give it to Mara." Two steps, one passage, told from inside the second.

```
step 1:  row gained(iron dagger). The handler prints nothing.
         at the end of the step: ensure_lines adds "Now in the pack: iron dagger." and moves it before the marker.
         It is shown at step 1's commit.
step 2:  this operation began with the line's marker. The handler writes the `given` row and prints
         "Gave iron dagger to Mara.", then begins the talk, which calls flush.
         flush, first thing: ensure_lines. The line names the row and sits after the marker: it is moved before it.
         Then flush tells the passage, and Mara's reply follows.
page:    "Now in the pack: iron dagger." | "Gave iron dagger to Mara." | THE PASSAGE | her reply
```

### 7.4 A haggle that fails

```
handler:   "Persuasion: failure" (as today), then NEW failed(why "no_bargain"), then its passage
lines:     no line is listed for that reason, so nothing is added; "Persuasion: failure" names no row and stays put
checks:    none holds this passage. The row is for the record.
```

### 7.5 "I look around, buy a lantern I cannot afford, then leave by the north road."

```
step 1:  the look. Its event waits for the line's passage.
step 2:  refused, shown: "Not bought: lantern costs <40 copper>. Purse: <14 copper>". It halts the line.
         ensure_lines: the note names the row (it is its reason) and sits after the marker: moved before it.
step 3:  not run.  NEW: a not_done row names it; the narrator is told it was not done.
page:    the look's first lines | "Not bought: ..." | THE PASSAGE (the look; not the leaving) | ...
```

### 7.6 The model is down when the passage is asked for

```
the passage's operation does not commit -> today's stand-in
NEW: a row whose engine line is already on the page is not printed again
```

### 7.7 A purchase of 12 copper. The draft says, in passing, "a blade worth fifty gold in the capital".

```
coin_sums:  fifty gold is no sum the game moved. A fault.
at count:   logged; the passage is shown. This is the kind of catch the count is there to show before any power is given.
```

### 7.8 "I attack the wolf."

```
the step starts a fight: it holds the fight's opening marker and its pane.  plain_step is no.
ensure_lines does nothing. The page reads as it does today.
```

### 7.9 A second character

```
Aldric's step is refused:  the row's of = Aldric; the note is printed inside Aldric's operation
the checks for Nell's passage read rows whose `of` is Nell
result alone for Nell prints no row that is Aldric's
```

---

## 8. How to build it

**Nothing is built until you say so, and until section 10 is answered.** Each feature is one commit, its test written
first and run narrow; the full suite before each commit.

**The recordings.** They compare rows, requests and the whole save exactly `[reader: tools/rerun.py 443, 448]`. c221
adds lines to what operations show; c222 adds rows; c223 changes three sentences the narrator is sent. Each makes
recordings differ on purpose. For each feature the builder replays every recording first and checks that **only** what
the feature names differs, then re-stamps by the `rebless` skill and says so in the commit.

### c221. Every protected row has a line, shown before the prose

| File | Change |
|---|---|
| `data/rules/results.yaml` (new) | `protected`, `lines` |
| `engine/results.py` (new) | Loads the file; `fallback_line`, `named_by`; a startup check: every protected kind is a declared kind of row; every kind but `refused` and `failed` has lines; no line holds "you" or "your" |
| `engine/data_check.py` | Calls that check |
| `engine/operation.py` | `Operation.lined`, in memory |
| `scenes/world.py` | `plain_step`, `ensure_lines`; its two calls (in `operation()` and at the top of `flush`); `stood_standin` (section 3.1) |
| `tools/sim/page_order_722_test.py` | The wording of its check on a later step's refusal, which now holds only for a step with no protected row. No check's result changes. |
| `tools/sim/line_first_c221_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | An item picked up from the ground shows "Now in the pack: ..." before its passage |
| 2 | A purchase shows its own "Paid ..." line and no second line |
| 3 | A row beside a line that names something else gets its own line, and the other line does not move |
| 4 | A line of two steps, the second a purchase: its "Paid ..." line is before the line's one passage |
| 5 | A line of two steps, the second a gift: "Gave ..." is before the passage the gift's talk tells |
| 6 | A later step refused with a shown reason: the reason is before the passage |
| 7 | A line of two steps with no protected row reads exactly as today |
| 8 | A step that raises shows no line |
| 9 | A step that starts a fight, a fight's round and win, and one of the world's own operations read exactly as today |
| 10 | A `failed` row whose reason has no line listed gets none |
| 11 | A passage that cannot be written: the stand-in does not repeat a line already shown |
| 12 | After a stop between commit and display, the reload shows the added line |
| 13 | A second character's step: the line is in that character's operation |
| 14 | Every line in the data fills with no error |

Builder: `complex-builder` (it touches the turn and what is shown).

### c222. A step that does not happen always leaves a row

| File | Change |
|---|---|
| `data/rules/told.yaml` | `cannot_pay`, which does not say "you"; you read it first |
| `scenes/shop_actions.py`, `scenes/world.py`, `scenes/pastime_actions.py`, `scenes/inventory_actions.py`, `scenes/dungeon_actions.py` | The eight changes of section 4 |
| `tools/sim/no_silence_c222_test.py` (new) | Each of the eight: its row with `of`; for the halted line, the narrator's request holds "NOT DONE" for the unrun steps; the same for a second character's step |
| `tools/sim/every_kind_c222_test.py` (new) | The guard test of section 4, with both lists written out |

Builder: `builder`.

### c223. The narrator is told the sums; a passage is held to counts and sums

| File | Change |
|---|---|
| `scenes/shop_actions.py` | The three sentences of section 5.1 |
| `engine/passage_checks.py` (new) | `View`, `Fault`, `number_at`, `coin_sums`, `sums_stated`, `item_counts` |
| `data/rules/results.yaml` | `checks`, `number_words` in full |
| `scenes/voice.py` | `fresh` gains `numbers_feedback` (section 5.5) |
| `engine/turnlog.py` | `caught` |
| `tools/turn_counts.py`, `tools/nightrun.py`, `tools/hour_run.py` | Each carries the new field; the counting tool gains the heading "a count or a sum" beside its others |
| `scenes/world.py` | `_narrate_now` (section 5.5) |
| `tools/sim/numbers_held_c223_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | Reading numbers: "12", "twelve", "twenty-five", "two hundred and fifty" |
| 2 | Sums: 12 paid; "12 copper" and "twelve copper" are clean; "fifteen copper" is a fault; the purse now and before are clean; "2 silver and 50 copper" and "two hundred and fifty copper" are each read as 250 |
| 3 | With no coin row this turn the sums check says nothing |
| 4 | Counts: three wolf pelts sold; "two pelts" and "two wolf pelts" are faults; "a pelt", "the pelts" and "two torches" are not; two sprigs of yarrow gathered, "three sprigs of yarrow" is a fault |
| 5 | A fault of number and a fault of today's check reach the narrator in ONE rewrite, each under its own heading |
| 6 | At `off` a check does not run; at `count` its fault is logged and not sent |
| 7 | Today's checks give the same verdicts as before (their own tests pass untouched) |
| 8 | The checks for one character read no row of another's, and none of the world's own operations |
| 9 | The narrator's request for a purchase and for a sale holds the sum as `money.words` writes it |
| 10 | What was caught is on the turn's log row, and the counting tool reports it apart from "lock or item outcome" |

Builder: `complex-builder`.

### c224. Result alone

| File | Change |
|---|---|
| `engine/operation.py` | `Operation.ending`, in memory |
| `scenes/world.py` | `result_alone`; `_narrate_now` calls it; line 1854 records the ending |
| `tools/sim/result_alone_c224_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A check at `withhold`, the rewrite still wrong: no passage; the engine's lines are all that is shown; the passage's operation ends `result_alone`, and is not also recorded as shown |
| 2 | The same when the passage was told from inside a step: no passage; that step is recorded as shown; the turn's log says result alone |
| 3 | The rewrite mends it: the rewrite is shown; logged mended |
| 4 | No rewrite could be had: result alone |
| 5 | A line of two steps, one protected and one not, its passage withheld: the protected step's line stands; the other step's row gets its plain line once; a row with no facts prints nothing |
| 6 | A row is not told twice: after result alone its `say` is not handed to a later passage |
| 7 | A withheld passage is not remembered as narration, nothing it named becomes a part of the place, and the room adds no line of its own |
| 8 | A row that is another character's, or marked for another alone, is not printed |
| 9 | The three cases `show_conflict` handles end as they did |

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
  markers. A fight can begin inside a step. Kills, flights and yieldings have no rows of their own. None of it is
  touched here. Doc 42's row 4c says where a fight's rows would come from; it needs a survey of the fight that I have
  not made.
- **The dagger and the fleece.** This step would not have caught the dagger: it was in a fight. It catches the fleece
  only together with step 1, which gives the refusal a row, and through the check that exists today.
- **A thing no row names.** If a passage invents a gain the engine never considered, the number checks have nothing to
  hold it to.
- **A refusal whose handler chose not to show it** still shows nothing. Some of those reasons are not written for a
  player, so they are not printed for the handler.
- **A failed haggle, forage or search holds no passage.** No check reads those rows yet.
- **The checks that read verbs** stay as they are, with the power they have today. Whether they should have it is your
  question 3.
- **The gateway's loop** still sends a passage back one fault at a time. A passage can be sent back there and again by
  `fresh`.
- **The experimental trade path** is not covered. It is switched off.
- **`fresh` does not test for room before its rewrite.**
- **After a crash,** the reload may print a plain line for a row whose engine line it also shows.
- **"A pair of bandages", "both torches", "a handful of coin", "a dozen".** The checks read digits and the number words
  of section 5.2 only.
- **A note that happens to hold a thing's name** is taken as naming its row, and moves ahead with it.
- **In a gift or a trade between two players,** only the one who acted gets a line, and only their rows are checked.

---

## 10. Yours to decide

| | The decision | What I recommend, and why |
|---|---|---|
| 1 | **Is this built on the trial branch, or does result first stay in doc 42's order on the main line?** There it is phase 2, behind phase 1's gate, the first-hour and Maren steps, and card session 1. | The trial branch, after step 1, since it leans on rows the main line does not have. Doc 42's rows are then marked as met from here when it is ported. It is your plan to change. |
| 2 | **In a line of several steps, may the engine line of a later step come before the line's one passage?** Today it comes after, by f722. Your decision 2 says the result comes before the prose. | Yes, for a line that names a protected row, and for no other. Without it, "result first" is true only of a line's first step. **Decided 2026-12-02: yes.** |
| 3 | **The checks that read verbs.** Your limit for this work is no word list deciding meaning. On this branch such a check already takes a passage off the page, and doc 42's exact checks include "told dead" and "told gained". | Leave what exists as it is. Give no new check that power unless it reads only numbers and names. A trained check of the passage (doc 67) is the way to read verbs. |
| 4 | **Number words and coin names in a list in data.** The checks need "twelve" and "copper". | Allow it. It reads a quantity, not a meaning. |
| 5 | **The narrator is told the sum of a purchase or a sale.** Three sentences change. | Yes. Today it has to make one up. |
| 6 | **The new lines** of section 2.2, and `cannot_pay`. | You read them first. |
| 7 | **The share of turns that may end with no prose.** | Named by you after the paired run, before any check is raised. |

---

## 11. What changed from doc 42's rows 4b to 4d, and why

| Doc 42 | Here | Why |
|---|---|---|
| A protected step's line is "printed before the step asks for its passage"; handlers that print after are moved | One function, called at the end of every step and before a step tells the passage itself: each protected row has a line, and that line stands before the passage's place | No handler has to be found and moved, and a new one cannot forget. And it reaches the later steps of a line, which moving a handler's print would not. |
| Each new kind of row needs a result line | A fallback line for each protected kind, used only for a row its handler did not name | Most handlers already print a good line |
| One fact pass in the gateway, every check in it | Two new checks joined to the one rewrite `fresh` already makes; the gateway's loop left alone | Smaller, and no model call is added |
| Exact checks: sums, counts, a creature told dead, an item told gained or lost, a refused step told as done | New checks read numbers only: sums and counts | Your limit on word lists; and doc 42 says of itself that its verb checks aim worst |
| The passage is held to sums | And the narrator is first told the sum | It was not being told |
| `result_stands` in three positions: off, count, on | A power for each check: off, count, send back, withhold | The same idea, set check by check |
| Every step that halts or is refused writes its row | That, and the steps a halt leaves unrun | They left nothing |
| A fight's falls and flights become rows; the fight's order kept | Fights are left out whole | It needs a survey of the fight |
| `contradicts_nothing` and its fixed line retired | Kept as they are | Nothing here replaces what they catch |
| Written for the main line as it stood on 2026-11-23 | Written for the trial branch | That is where the rewrite is, and it has rows and a check the main line lacks |

Unchanged from doc 42: the result first; the engine's lines alone when a protected passage fails twice; today's stand-in
when the model is down; a rolled-back operation shows nothing; counted before it cuts; the guard test that plays every
kind into a refusal; you read every new line.

---

## 12. How far to trust this

- **It is my own design, in its third draft.** Each earlier draft was found wanting by a reader with the code open.
- **I have read the heart of it myself:** how an operation holds and releases its lines, how a step tells the passage
  from inside, the test that pins the page's order, the commit, `fresh`, the narrator's path, the fight's win, and the
  stand-in. The rest is the survey's or the readers'.
- **It would not have caught the two faults the proposal began from** (section 9).
- **`coin_sums` may catch good passages** (section 7.7). That is why it ships counting only.
- **Nothing here is measured.**

### 12.1 The first reader, on the first draft

One reader (Opus) with the draft and the code, and none of the project's other writing. They checked 22 claims (14
right, 4 not quite, 4 wrong) and walked eleven cases. **Verdict:** c222 mostly; c221, c223 and c224 no.

What it changed: the page's order for lines of several steps was read and described, and the change to it put to you;
fights were found to write rows and were left out; the added line is printed while the step's output is still held, so
it is saved; a line counts for a row only if it names it; the existing checks are described as they are and left
alone; one ending for one operation; what was caught goes on the turn's log; the narrator is told the sum; a mixed sum
is one sum.

### 12.2 The second reader, on the second draft

A second reader (Opus), the same way. **Verdict:** c222 yes; c224 yes, barely; **c221 no; c223 no.**

| Found | What was done |
|---|---|
| Some steps tell the line's passage from inside themselves (a talk, a gift, a fight's start), and my rule did not reach the lines they print before it | `ensure_lines` is also called at the top of `flush`, and works by moving the line before the marker; `release` is not changed (sections 1.2, 3; case 7.3) |
| A fight can begin inside a step | A step that holds a fight's marker or its pane is not a plain step (section 2.1; case 7.8) |
| The place I named for the new call comes after the console is real again | It is inside the `try`, after the step's body (section 3) |
| Every `failed` row with an unlisted reason would get "Nothing came of it." beside its handler's own line | Only the reasons listed get a line (section 2.2) |
| Printing a refused row's reason would show reasons not written for a player | A refused row gets no fallback; the one purchase that needs showing is changed where it is written (sections 2.2, 4) |
| Coin rows do not all have facts; one handler prints the sum in words, not signs | A coin row's line is filled from its amount; either form names it (sections 2.2, 3) |
| The check that exists does not cover a haggle, a forage or a search | Said plainly: those rows hold no passage yet (section 4; case 7.4) |
| The steps a halt leaves unrun leave no row | They leave one, and the narrator is told (section 4; case 7.5) |
| Two more silent refusals | One is added (the coin gift); the other is a question the game asks, which is its own line |
| `money.words` writes "12 copper", not "twelve copper" | Corrected throughout |
| "Two hundred and fifty" and "three sprigs of yarrow" were not read | A small rule for reading a number; the "of" form for counts (sections 5.2, 5.4) |
| The new faults would be counted as "lock or item outcome" | A heading of their own in `fresh`, counted apart (section 5.5) |
| The checks would read the world's own operations, which carry the actor's id | They read steps only, by each row's `of` (section 5.3) |
| Nothing was logged when the old conflict check returned first | Logged before it (section 5.5) |
| Result alone printed "the deed stands" for rows with no facts, ignored whose a row was, and let the room add a line | Filtered as the stand-in filters, by viewer, and the turn is marked as told (section 6) |
| The ending would land on a step when the passage was told from inside it | The step stays "shown"; the turn's log records it (section 6) |
| The guard test's two lists were not both written out | Both are, in full (section 4) |
| Two of the four tests had no second character | All four do (sections 0.6, 8) |
| "The acting character's turn log" does not exist as such | The turn's log row, which names its actor (section 2.5) |

**Not corrected, and said in section 9:** the reload after a crash repeating a line; a note that happens to hold a
thing's name; a gift between two players.

**Nobody has read this third draft.** The second reader found the second draft's facts mostly right (about four in
five), two features buildable and two not. A third reader may find more in c221 and c223.

---

## Appendix A. `data/rules/results.yaml`

```
protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]

lines:                     # section 2.2
    gained:   [...]
    carried:  [...]
    left:     [...]
    given:    [...]
    sold:     [...]
    stored:   [...]
    paid:     [...]
    received: [...]
    failed:   {heavy: [...], full: [...], none_found: [...]}

checks:                    # section 2.3
    coin_sums:    {power: count}
    item_counts:  {power: count}

number_words:              # section 5.2, written out in full
    units: {one: 1, two: 2, ..., nineteen: 19}
    tens:  {twenty: 20, thirty: 30, ..., ninety: 90}
    hundred: 100
    thousand: 1000
```

Checked at startup: every protected kind is a declared kind of row; every protected kind but `refused` and `failed` has
lines; every check named is one the code has; every power is one of the four; no line holds "you" or "your".
