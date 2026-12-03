# 69. Step 2: the result first

**Written by Claude Code (Fable 5.2) for the owner. Fifth draft, 2026-12-03: after three rounds of blind readers with the
code open, after my own check of every mechanism it rests on, and corrected after a fourth round of readers
(section 12).**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The second build step of the proposed engine (doc 67), designed so that it fits that proposal and so that
someone who has never seen this project could build it. It covers the same ground as rows 4b, 4c and 4d of doc 42, which
you approved on 2026-11-23. **Doc 42 stands until you approve a change.** Section 11 says where this differs and why.

**Decided by the owner on 2026-12-02** ("I agree with your recommendations", to the three I had put first): in a line
of several steps, the result of a later step is shown before the line's one passage (question 2). **This draft carries
that out a little more widely than you decided, and asks you about it (question 2a).** The other questions of section 10
are open.

**It is built after step 1.** It needs these things from doc 68, and nothing else of that document:

```
from c217:   the kinds `sold` and `stored` declared
             on every row that records a thing changing hands:   of,  transfer.name,  transfer.n
             a `left` row when an item is set down, and a `given` row for every gift of goods
from c216:   a `refused` row when a thing cannot be equipped
```

**Marks.** `[owner]` your own words or ruling. `[measured]` I read it myself in the code of the worktree
`codex/trial-62`, at the file and line given. `[reader]` checked in the code by a blind reader, and not opened by me.
Everything not marked is my own design or judgment. Line numbers are close, not exact.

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

Today that holds only in part `[measured]`:
- **Some results have no engine line at all.** An item picked up from the ground writes a row for the narrator and
  prints nothing for the player (`scenes/inventory_actions.py` 75, 496 to 498).
- **In a line of several steps, everything a later step prints is shown after the prose,** by design (section 1.2).
- **Some steps that do not happen leave no row:** a failed haggle, a forage that finds nothing, an attack with nothing
  to attack, and every step left unrun when a line is halted (section 4).
- **For a purchase or a sale the narrator is not told the sum,** and nothing holds a passage to it
  (`scenes/shop_actions.py` 308, 414, 539).

### 0.2 What this step does, on one page

```
before                                              after
------                                              -----
a result may have no engine line                    a step that wrote a protected row and said nothing in the
                                                    engine's own voice is given a line                          (c221)
a step's engine lines may follow its prose,         in a step that wrote a protected row, the engine's mechanical
and in a later step they always do                  lines and marked results come before that step's prose      (c221)
some steps that do not happen leave no row          each one found is given a row                               (c222)
the narrator is not told the sum; no check          the narrator is told the sum, and two checks that read
holds a count or a sum                              numbers hold a passage to counts and sums                   (c223)
a wrong passage is sent back once and then shown    a passage that still states a wrong number is not shown:
                                                    the engine's lines stand alone                              (c224)
```

Four features, each its own commit, in this order (section 8). None asks the model anything new.

| | The clause |
|---|---|
| c221 | In a step that wrote a protected row, the engine's own lines come before the step's prose; a silent one is given a line. |
| c222 | Each step found that does not happen and leaves no row is given one; a test keeps the list of kinds still owed. |
| c223 | The narrator is told the sums; a passage is held to the counts and sums of the turn's rows. |
| c224 | A passage that still states a wrong count or sum is not shown; the engine's lines stand alone. It counts before it cuts. |

**Fights are not in this step** (section 9).

**It leans on things the code already has** `[measured]`: the list every operation keeps of what it will show, which
can be put in order before it commits; the call by which a handler marks its step's result
(`console.action_result`); and the framework that runs a caller's checks on a passage (`llm/passage_checks.py`).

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
| plain step | A step in which no fight begins or is fought (section 2.1). |
| row | One entry of the turn's record (the ledger), written when something happens or is refused. |
| `say` | The sentence on a row that the **narrator** is told. The player never reads it. |
| protected row | A row of a kind this step guards: a trade, an item gained or lost, a refusal, a failed try. |
| protected step | A plain step that wrote at least one protected row. |
| mechanical line | A line printed with `console.ledger`: small, kept out of the story's column. By the code's own rule it is "a mechanical fact: coins, a contract's state, a thing taken, a check's result" `[measured: ui/console.py 496]`. |
| note | A line printed with `console.note`: bracketed, in the story's column. Some notes are results; some read as story. |
| marked result | A note the code has marked as its step's result. |
| prose | A passage the narrator writes, or the place held for one. |
| passage | The story text the model writes. |
| marker | The place, in what an operation holds, where a passage will go. |
| stand-in | Plain lines the engine prints today when a passage could not be written at all. |
| result alone | The passage is not shown, and the engine's lines are all the player reads. |
| recording | A saved play session that the tests replay, comparing every row, every request and the whole save. |
| actor | The id of the character who is acting. |

### 0.5 How to read the pseudocode

- It is written like Python but it is not Python. A name that is not defined here does what it says.
- `RESULTS[...]` is a value from the new file `data/rules/results.yaml` (appendix A).
- `NEW` marks what this step adds to a function that exists. `->` shows what a function gives back. `#` starts a comment.

### 0.6 Several players

Your rule `[owner, 2026-12-02]`: every step must be compatible with multiplayer, though it need not work for several
players yet. The project's eight rules (doc 45 section 2.1), and how this step keeps each:

| The rule | Here |
|---|---|
| 1. The brief says whose each thing is | The table below; each feature's brief repeats it |
| 2. Take the id, and hand it on | The checks are given one viewer's id and read only rows whose `of` is that character |
| 3. What is saved or recorded says whose it is | Every new row carries `of`. A step's lines are held on its own operation, which knows its actor. |
| 4. What someone knows is kept by character id | Result alone prints a row only to the character it is for |
| 5. No state on a module | Nothing new is kept on a module or on the scene. What is new lives on the operation. |
| 6. A view is built for a viewer's id | A step's lines are put in order inside its own operation, so they go to the page of the character whose step it is |
| 7. New words add nothing to the debt | No new line says "you" or "the player": "Now in the pack: torch." |
| 8. The second case is a second character | Each of the four tests runs a second character's step and checks the line, the row's `of` and the checks are theirs |

| Thing | Whose it is |
|---|---|
| A row, and the lines of its step | The acting character's |
| The checks over a passage | The viewer's the passage is written for |
| What the checks found | The log row of the model call that wrote the passage |

**What several players will change, not only add to** `[readers]`. I list it plainly, because your rule asks for it:

- **When a result is shown.** This step shows it as each step commits, ahead of that step's prose. Doc 67 tells once a
  round. When a round is built, the one function this step adds (`settle_page`) is where that order changes. What
  stays: the rows; the told lines; that a step's result is marked on its own operation; the checks.
- **Whose rows a passage is held to.** Here it is the one viewer's. A shared passage in the third person must be held
  to the rows everyone present can see.
- **In a gift or a trade between two players,** only the one who acted gets a line.
- The telling's working state is on the scene, one copy for whoever acts; a row is marked told once, for everyone; the
  sentences the narrator is sent say "the player"; told lines are picked by one turn count. All are today's code.

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| The list of protected kinds; a step's result marked on its operation | `protected(row)` and `rule.lines` (its sections 2.1 and 10) |
| Told lines that do not say "you" | The result lines that serve one player or a group |
| A row for each step found that does not happen | The start of "every step leaves a row" (its section 5.1) |
| The number checks, written for the framework the code has | `check_passage`; and the place a trained check of the passage would later be added |
| Result alone | `narrate_checked` giving back no passage |

---

## 1. What the game has today

A builder needs this to find their way. All of it is `[measured]` unless marked otherwise.

### 1.1 The path of one typed line

```
play(text)                      scenes/world.py 1525
  turn(text)                    2645     opens the turn's time budget and its record
    the line is read into a plan of steps
    for each step (execute_deed, 2155):
      operation("action:<kind>")  1726   ONE transaction, written as a block:
            real = self.hold(op)         1780   from here everything the step prints is HELD on the operation (op.held)
            try:     yield op            1782   the step's handler runs here
            finally: self.unhold(real)   1784   the console is real again
            ... the operation's record, and what it will show, are saved (commit_operation, 1827) ...
            _op.end("committed")         1846
            self.release(op, ...)        1853   what it held reaches the page
            _op.present(op.id, "shown")  1854
        the handler, on_<kind>(intent, text): changes the world, writes rows (ledger.add),
            prints engine lines, and calls self.narrate(event, text) to ask for a passage
    the passage(s) are written    2030   each is an operation of its own: _narrate_now (4608) -> fresh (scenes/voice.py 90)
                                         -> generate (llm/gateway.py 184)
    the world's own work, each an operation
```

- **What an operation holds** is a list, `op.held`, of the calls it would have made: `(name, args, kwargs)`. The names
  that are held are `narrate`, `say`, `npc_says`, `dialogue`, `note`, `wait`, `ledger`, and a few of the fight's
  (`scenes/world.py` 1705). A marker is an entry named `marker`.
- **What is saved for a reload** is built from `op.held`, in its order, when the operation commits
  (`engine/operation.py` 97). Beside it the operation keeps `op.lines`: the same lines as plain text, in the order
  they were said (`scenes/world.py` 1910). That list is saved too (`storage/campaign.py` 947).
- **A handler that must ask the model stands down:** the operation is undone, the question is asked with no
  transaction open, and the handler runs again from its start (`scenes/world.py` 1859; `engine/asked.py` 129).
- A fight's **round** runs in the operation of kind `line`, not in a step. A fight can **begin** inside a step:
  "attack" starts it and plays the first blows in `action:attack` (`scenes/world.py` 6642 to 6652).
- The kinds of marker in use are line, passage, remark, opening, round, naming, aftermath and goddess `[reader]`. The
  fight's pane is printed by the calls `combat_state` and `combat_panel` (1707).

### 1.2 What is shown when (`scenes/world.py` 1898 to 1962, 4184 to 4219, 4488 to 4523)

```
self.narrate(...) puts a MARKER in what the operation holds: "the passage goes here".

release(op), at commit:
    what the operation held BEFORE its first marker   -> shown at once
    what it held AFTER a marker                        -> waits, and is shown after that passage
    (one exception: the fight's pane is shown at once even behind a marker, but not behind a fight's opening)
```

**A line of one step** gets a passage for each `narrate` call its handler makes.

**A line of several steps gets ONE passage for the whole line,** written after the last step. Every operation that
starts while that passage is still owed **begins with the marker** (`hold`, 1912). So all that a later step prints waits
behind the passage. That order was chosen on purpose (feature f722), and `tools/sim/page_order_722_test.py` pins it. The
fault it mended: a later step's line, "You find a level patch of ground and make camp there.", stood above the passage
that told the walk to that ground.

**Some steps tell the passage themselves, from inside.** A talk does, and so does a gift (it ends in a talk): each
calls `flush`. `flush` returns at once when nothing is waiting to be told. Otherwise it takes the marker out, tells the
passage there and then (so the passage becomes an ordinary held `narrate` call), and puts back after it what the step
had already printed:

```
"I pick up the dagger and give it to Mara."         the page:  ... | THE PASSAGE | "Gave iron dagger to Mara." | her reply
```

Most handlers print their engine line and then ask for prose (a purchase: 313 then its `narrate`; an item set down:
`inventory_actions.py` 472 then 473; a sale: `shop_actions.py` 541 then 544). So in a line of one step the result is
usually first already. The standing fault is the later steps of a longer line.

### 1.3 The engine's two voices, and the mark of a result (`ui/console.py` 474 to 500; `engine/operation.py` 54)

```
console.note(text)                a bracketed line in the story's column
console.ledger(text)              a small mechanical line, kept out of the story's column
console.action_result(text)       prints a note, AND records it on the operation as its result: op.result_note.
                                  "Only explicit game results can follow this actor to another screen."
                                  It finds the held call it has just made (op.held[mark]).
                                  Eighty-eight places call it, by a reader's count; most are pane commands, some are steps
                                  ("Bought ...", "Sold ...", a refusal on the quiet path).
```

How handlers tell a result today is mixed. Twenty-eight places put a thing in a pack through `to_pack`. Of those that
tell the player, most print a mechanical line, each in its own words: "Found: ...", "Gathered: ...", "Among the
stones: raw ...", "Took from the item box: ...", "Salvaged: ...", "The guild adds a ... to the payment.". A few print a
plain note: "You rig up from scraps: ...", "From the garden: ...", "... hands over your commission: ...". Some print
nothing. Coin moves through one function (`engine/purse.py` 130) called from many handlers, each with its own line.

**So the engine cannot know, from a row, which printed line tells it.** An earlier draft guessed by looking for the
thing's name in the line; the draft after it asked every handler to mark its line, listed twenty places, and would have
printed a second line beside the others. Both are withdrawn (section 12).

### 1.4 Rows (`engine/ledger.py` 21 to 46, 87 to 104, 132 to 142)

```
ledger.add(kind, facts=None, **fields) -> row
    kind      one of the declared kinds, or it raises
    facts     labels only, never ids. Not every row has them.
    say       the sentence the NARRATOR is told;  told: set when it is handed to a narrator's request (ledger.told())
    op        the open operation's id. The operation keeps its rows (op.rows), and those are saved.
              A row written with no operation open has none.

ledger.this_turn() -> every row of the turn so far, in order
```

A coin row (`paid`, `received`, and `given` for a gift of coin) is written by `purse.move` and carries `amount` in
copper, `why` (the reason coin moved) and `of` (`engine/purse.py` 165). A row that step 1 gave a `transfer` is a thing
changing hands. So a `given` row is one or the other, told apart by which it carries.

The narrator's request holds: "WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it):" followed
by the `say` of every row not yet told (`scenes/world_prompts.py` 226). Building the request marks those rows told.

A row can be for one character alone: it then carries `visible_to`, a list of strings of the form
`"character:<id>"` (`scenes/world.py` 2868).

### 1.5 Refusals, failed tries, and steps not done (`scenes/world.py` 2858 to 2899, 3696 to 3699)

```
refuse_for(actor, say, needed_by_rest=None, shown=True, private=False)
    writes a `refused` row: of=actor, why=the reason, say="NOT DONE, never show it done: ..."
    if shown: prints the reason as a note, and adds it to the night's log of refusals
    halts the later steps when they rest on this one
    Some callers pass shown=False and tell the player another way, or only through prose.

failed(actor, step=None, after=None, why="")
    writes a `failed` row: of=actor, why, and `what` (the reader's summary of the step). No `say`, no line, no halt.
    A thing too heavy, or hands too full: why is "heavy" or "full" (inventory_actions.py 417 to 424).
```

When a line stops, the steps after it are simply not run and leave no row. It stops in three ways: a refusal halts it;
a step does not stand; or a fight begins (2753 to 2761). Steps the reader itself dropped do get a row today, of kind
`not_done`, whose `say` begins "NOT DONE this turn, never show them done:" (3698). The second reader writes the same
kind (`scenes/compound_turn.py` 181, 189).

### 1.6 The checks a passage meets today

```
In the gateway (llm/gateway.py 274 to 475): up to three tries, the first fault only.
    Among them: a creature that is not here; coin told moving when NO coin moved at all this turn (407 to 412).
    And at 427 to 432, the caller's own checks:

llm/passage_checks.py inspect(result, callbacks, can_retry, sent, earlier):
    each callback is a FUNCTION:  check(candidate) -> (mode, issue)      # candidate.text is the passage
        mode other than "count" or "retry"  -> skipped
        issue ""                 -> clear
        mode count               -> counted: logged, and the passage is treated as clean
        mode retry               -> the passage is sent back ONCE, with every callback's issue together,
                                    if a try is left and budget.room_for_passage() says there is time;
                                    the second answer then stands
    each decision is written on the log row of that model call, under `passage_checks`,
    with the callback's name (its __qualname__, such as "Arrival.check")
    A caller hands its callbacks in under the key "passage_check". Three callers do today: who is present at an
    arrival (scenes/world.py 4642, 4663), where fighters stand (scenes/combat_scene.py 1327), and a stretch of
    road (scenes/road_actions.py 450).

In fresh() (scenes/voice.py 90 to 146): ONE rewrite, for stale phrasing, worn words, speech put in the player's mouth,
    or a caller's outcome_feedback (a failed transfer told as done; a lock told open; "nothing was gained").

After fresh, in _narrate_now (4664 to 4679):
    show_conflict (4587): if the passage still has one of those conflicts, it is not shown, and plain lines are
        printed with console.narrate.
    fresh has by then logged that ending in the turn's log as "stand_in" (turnlog.rewrite, voice.py 139).
    Then a second, older guard for an event that says nothing may be gained (4667 to 4679) may replace the text.
```

### 1.7 The stand-in (`scenes/world.py` 2066 to 2072; `engine/failures.py` 84)

When a passage cannot be written at all: one plain line for each row not yet told that has `facts`, from
`data/rules/failures.yaml`, picked with the game's own die; or one line that "the deed stands" when there is none.

### 1.8 Sums in words and signs `[measured: engine/money.py; reader: data/rules/currency.yaml]`

```
money.fmt(12)    -> the game's coin signs, as engine lines print them
money.words(12)  -> "12 copper"            money.words(250) -> "2 silver and 50 copper"
```

`money.words` writes digits and the coins' names: gold, silver, copper.

### 1.9 What the narrator is told about a purchase or a sale

By default a coin row's `say` is built by the purse and does name the sum (`engine/purse.py` 156 to 159). Three
callers pass their own sentence, and none of the three gives it (`scenes/shop_actions.py` 308, 414, 539):

```
"The player has paid {seller} for {ware}; it is settled."
"The player has bought {item} from {seller}; it is settled."
"{buyer} has bought {what} from the player and paid for {them}; it is settled."
```

---

## 2. What the engine keeps after this step

### 2.1 Which rows are protected, and in which operations

```
data/rules/results.yaml
    protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]
```

That is three of your four kinds: trades, items, refusals and failed tries. **Kills are not here,** because fights are
not in this step.

```
plain_step(op) -> yes | no:
    op.kind begins "action:"
    and every marker it holds is of kind "line" or "passage"
    and it holds no call to combat_state or combat_panel

protected_step(op) -> yes | no:
    plain_step(op) and at least one row in op.rows has a kind in RESULTS.protected
```

So nothing here applies to a fight's round, to a step in which a fight begins, to the world's own operations, to a
passage's operation, or to a step that wrote no protected row.

### 2.2 What an operation remembers

```
Operation gains TWO fields, in memory only (not in what is saved), as several of its fields already are:
    results    the held calls marked as this step's result          # the very entries of op.held, kept by identity
    stated     the rows a line was printed for by settle_page        # the very rows, kept by identity

operation.held_count() -> how many calls the open operation holds; 0 when none is open              # NEW
operation.mark_results(since):                                       # NEW: every call held since that count is a result
    op = current()
    if op is not none: op.results.extend(op.held[since:])
```

Three places mark a result. Each does it the way `console.action_result` already finds its own note: it takes the
count, prints, and marks what was held since. So a place that prints nothing marks nothing. The draft before this one
marked "the last call held", which after a refusal that prints nothing is some earlier line `[readers, round 4]`.

| Where | Change |
|---|---|
| `console.action_result`, `ui/console.py` 485 to 490 | Where it has found the note it has just held (`op.held[mark]`), it also appends that entry to `op.results` |
| `refuse_for`, `scenes/world.py` 2870 to 2871 | INSIDE `if shown:`, around its note: `at = operation.held_count()`, the note, `operation.mark_results(at)` |
| `to_pack`, `scenes/inventory_actions.py` 82 | INSIDE `if leftover:`, around its note that there was no room: the same |

No handler's own wording is touched.

### 2.3 The lines for a silent step

In `data/rules/told.yaml`, the file the engine's own lines already live in, and covered by its own startup check
(`engine/told.py` 24):

```
result_gained:      ["Now in the pack: {what}."]
result_carried:     ["Now in hand: {what}."]
result_left:        ["Left lying here: {what}."]
result_given:       ["Handed over: {what}."]
result_sold:        ["Sold: {what}."]
result_stored:      ["In the item box: {what}."]
result_paid:        ["Paid: {sum}."]
result_received:    ["Received: {sum}."]
result_heavy:       ["Too heavy to carry off."]
result_full:        ["Hands full. It stays where it lies."]
result_none_found:  ["Nothing was found."]
```

- They are examples. **You read them before they ship.** None says "you".
- `{what}` is the row's `transfer.name`, with " x" and `transfer.n` after it when there is more than one; for a gift
  of coin, which has no `transfer`, it is `money.fmt` of the row's `amount`. `{sum}` is `money.fmt` of the `amount`.
- The last three are for a `failed` row whose `why` is heavy, full or none_found. They name no thing, because that row's
  `what` is the reader's summary of the step, and an engine line never repeats words that came from the typed line.
- A `refused` row has none: its reason is not always written for a player. A `failed` row with any other reason has
  none.

### 2.4 The checks

```
data/rules/results.yaml
    checks:
        coin_sums:    {mode: count, withhold: no}
        item_counts:  {mode: count, withhold: no}

mode       off | count | retry        # the framework's own modes (section 1.6); off is skipped by it
withhold   yes | no                   # section 6. It needs mode retry.
```

A new check ships at `count`. It is raised only after a run shows what it catches rightly and wrongly (section 8).

---

## 3. The engine's own lines come before the prose (c221)

### 3.1 One function, run once at the end of every step

```
settle_page(op):                                           # NEW, in scenes/world.py
    if not protected_step(op): return

    own(call)  = the call's name is "ledger", or the call is one of op.results (by identity)
    spoke      = any held call whose name is "ledger" or "note"
    mine(row)  = row.get("of", op.actor) == op.actor       # never another character's row on this page

    # 1. A step that said nothing in the engine's voice is given a line for each protected row that has one.
    if not spoke:
        for row in op.rows where row.kind in RESULTS.protected and mine(row):
            line = result_line(row)
            if line:
                console.ledger(line)                       # held, like any line: it joins op.held
                op.stated.append(row)

    # 2. The engine's own lines are put before the step's first prose.
    p = the index of the first entry of op.held that is a marker or a `narrate` call
    if p is not none:
        first = [c for c in op.held[p+1:] if own(c)]       # in the order they were said
        if first:
            op.held = op.held[:p] + first + [c for c in op.held[p:] if c is not one of first]

    # 3. The operation's plain lines follow the same order.
    op.lines = [line_of(name, a, k) for (name, a, k) in op.held if hold() keeps a plain line for that name]

result_line(row) -> text | none:                           # NEW. Used here and by result_alone (section 6).
    kind = "result_" + (row.get("why", "") if row.kind == "failed" else row.kind)
    if kind is not a kind of told.yaml, or the row lacks what its line needs (section 2.3): return none
    return told.say(kind, turn, what=..., sum=...)

line_of(name, a, k) -> the plain text of one held call     # NEW. It is the expression hold() uses today (1910),
                                                           # moved into a function so the two places cannot differ.
                                                           # hold() keeps no plain line for a marker or the fight's pane.
```

It is called in one place:

```
in operation(), scenes/world.py 1781 to 1784:
    try:
        yield op
        NEW: self.settle_page(op)          # reached only when the step's body did not raise.
                                           # The output is still held, and the operation is still open.
    finally:
        self.unhold(real)
```

That is all of it. `release`, `flush` and `narrate` are not changed, and `hold` only shares one expression.

- **Why it works for a later step.** A later step's operation begins with the line's marker, so that marker is its
  first prose, and its mechanical lines and marked results are moved in front of it. `release` shows what stands before
  the first marker at once.
- **Why it works for a step that tells the passage from inside.** After `flush`, the passage is a held `narrate` call
  and the step's earlier lines sit behind it. The same move puts them in front.
- **Why the saved order is the page's order.** The list is put in order before the operation commits. What a reload
  shows is built from that list, and the operation's plain lines are rebuilt from it. The draft before this one left
  the plain lines in the old order `[readers, round 4]`.
- **A step that raises** never reaches it. **A step that stands down to ask the model** never reaches it on that run;
  the run that commits does.
- **A plain note keeps its place.** A note that is not a marked result may read as story ("You find a level patch of
  ground and make camp there."), and f722 was built so that such a line does not jump the passage.
- **A step that printed any engine line is given no line.** So no line is ever printed twice. The cost is in section 9.

### 3.2 What changes on the page

```
"I pick up the dagger."                              one step. The handler prints nothing.
today:    THE PASSAGE
after:    "Now in the pack: iron dagger." | THE PASSAGE

"I look the square over and buy a torch."            the purchase is a later step
today:    step 1's first lines | THE PASSAGE | step 1's later lines | "Paid ... for torch. Purse: ..."
after:    step 1's first lines | "Paid ... for torch. Purse: ..." | THE PASSAGE | step 1's later lines

"I pick up the dagger and give it to Mara."          the gift tells the passage from inside
today:    THE PASSAGE | "Gave iron dagger to Mara." | her reply
after:    "Now in the pack: iron dagger." | "Gave iron dagger to Mara." | THE PASSAGE | her reply
```

**This is wider than what you decided, and it is question 2a.** You decided that an engine line that names a protected
row comes before the line's passage. The engine cannot tell which line that is (section 1.3). So this moves every
mechanical line and every marked result of a step that wrote a protected row: "Persuasion: success" goes ahead with
"Paid ...". It also applies to a line of one step, where a handler prints its line after asking for prose.

`tools/sim/page_order_722_test.py` is not changed and still passes: its steps write no protected row, so nothing of
theirs moves `[measured: the test's steps, lines 54 to 64, 121 to 123]`. What its last check says of a later step's
refusal is no longer true of a real refusal, which writes a row; new cases pin the new order.

### 3.3 The stand-in does not say it twice

```
stood_standin(rng):                                        # scenes/world.py 2066
    rows = the untold rows that have facts, as today
    NEW: a row that is in the `stated` of any operation of this line (self.line_ops) is marked told and NOT printed
    the rest as today
```

Only a row whose line `settle_page` printed is skipped. A handler's own line and the stand-in's plain line may both
appear, as they may today.

---

## 4. A step that does not happen leaves a row (c222)

Each of these was read in the code `[measured]`.

**Which kind of row.** A `refused` row does three things besides being a record. It halts the later steps by its
kind's flag (`scenes/world.py` 2874 to 2881). It makes `operation.stood` false (`engine/operation.py` 226), which is
read where a step's "done" clause is written (3881) and where an act decides whether anyone answers (5469). And on a
road it stops the step (3865). A `failed` row does none of these. So where a step leaves no row today, the new row is
`failed`, and nothing else about the turn changes. The draft before this one used `refuse_for` for two of them: a gift
of coin that was not taken would have halted the rest of the line, which it does not do today `[readers, round 4]`.

| Where | Today | After |
|---|---|---|
| A purchase the purse cannot cover, `scenes/shop_actions.py` 283 to 295 and 382 to 394 | A `refused` row with `shown=False, private=True`. One reason, built in code, says "You" and serves both paths. On the pane's path it is printed; on a typed line the player learns it only from the prose, and the handler halts the line itself. | One reason for both paths: `told.say("cannot_pay", turn, ware=..., price=..., purse=...)`, the sums as today's reason prints them. On a typed line the row is written with `shown=True` (and still `private=True`), so the reason is printed and marked. On the pane's path it is printed as today, in the new words. |
| An attack with nobody or nothing to attack, `scenes/world.py` 6659 to 6662 | A note; no row | The note as it is, and `self.failed(actor, why="no_target")` |
| A gift of coin that is not taken, `scenes/inventory_actions.py` 584 to 588 | No row; the person's reply tells it | `self.failed(actor, why="gift_declined")` before the talk |
| Equipping a thing that is not carried, `scenes/world.py` 3042 | A note; no row | The note as it is, and `self.failed(self.acting, why="not_carried")` |
| A haggle that fails, `scenes/pastime_actions.py` 169 to 174 | Prose only; no row | `self.failed(actor, why="no_bargain")` before its `narrate` |
| A forage for a plant that does not grow here, where nothing grows, or that finds nothing, `scenes/inventory_actions.py` 1137, 1143, 1173 | Prose only | `self.failed(actor, why="none_found")` before each `narrate` |
| A dungeon search that finds nothing, `scenes/dungeon_actions.py` 317 | Prose only | The same |
| A sale that stops to ask who buys, `scenes/shop_actions.py` 501 to 506 | The question is asked; no row | A `not_done` row for that step, shaped as below. It is not a failure, so it is not written as one. |
| The steps left unrun when a line stops | Nothing | One `not_done` row (below) |

```
after the loop over the later steps (scenes/world.py 2753 to 2761), before the line's passage is asked for (2762):
    NEW: unrun = the steps of self.line_plan that were never begun      # line_plan (2740): every step the line was read as
         if unrun and not self.combat:
             ledger.add("not_done", steps=[each one's summary], of=actor,
                        say="NOT DONE this turn, never show them done: " + "; ".join(those summaries))
             # as the steps the reader dropped get today (3698)

a line stops, and leaves steps unrun, in four ways:
    the first step's own operation did not stand, though its walk or hand-in did (2750: the plan is cut to one step)
                                                           -> every step after the first
    a refusal halted the line (2755)                       -> the step the loop was about to begin, and all after it
    a step did not stand (2760)                            -> the steps after that one
    a fight began (2755)                                   -> NO row: fights are not in this step
```

The builder keeps, in a local, the index of the last step that was begun; the unrun steps follow from it.

- Each new row carries `of`. The `not_done` row is written with no operation open, so it has no `op` id; that is how
  such a row is written today.
- A line whose first step does not stand, and whose walk or hand-in did not either, is not taken at all (2748), and
  needs no row.
- **What these rows do. An earlier line here was false (found 2026-12-03, after the fourth round's corrections).** It
  said a `failed` row for a haggle or a forage "is read by no check". I had read what `failed()` writes and not who
  reads a `failed` row. Four places read one:
  - `engine/act.py` `earlier()` (100 to 107): a later improvised act in the same line is told of the row and never
    makes what the step was after.
  - `engine/outcome_prose.py` `read()` (129 to 142): where the step's kind is in that module's `_IN` or `_OUT` and
    `after` names a thing, the thing is counted as not moved, and a passage that tells it moved is in conflict.
  - `engine/interpreter_context.py` (127): the row's `why` is kept as that outcome's detail in what a reader is told
    of earlier turns. Today's values are words ("locked", "not here"); the ones in the table above are code names.
  - `scenes/compound_turn.py` `receipt_of` (48): on the second reader's path a `failed` or `not_done` row makes the
    step's receipt `success=False`; with no such row it is none for any effect but the seven named at 51 to 56. A
    later step that waits on that result (93 to 96) is then run or skipped, where today the player is asked.

  Each of the four may be what is wanted. None is worked out, and no test in section 8 plays one. Until they are, c222
  is not rows only: it changes what a later step of the same line does. The rows are still there so the turn's record
  is whole, so `none_found` gets its line (a silent step with that row is given "Nothing was found."), and so doc 67's
  rule that every step leaves a row is nearer to true. The `not_done` row for unrun steps is told to the narrator.

**The guard test.** It reads the kinds of action from `engine/actions.py BY_KIND`. It holds two lists written out in
full: `COVERED`, the kinds for which it plays a hand-written case in which the step does not happen; and `OWED`, every
other kind, by name. For each covered kind it checks that a `refused`, `failed` or `not_done` row with `of` is written.
A kind in neither list fails the test, and `OWED` may only shrink. `COVERED` starts with fourteen: pick up, drop, show,
give, use, store, retrieve, buy, sell, attack, haggle, forage, search, equip. (Doc 42 asks for this test in its row 4c.)

**It plays one case for each kind, so it cannot show that every path of a kind leaves a row.** That is why this
feature's clause is the list above and not "always" `[reader, round 4]`.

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

A new module, `engine/number_checks.py`. It asks no model.

```
numbers_in(words) -> [(start, end, value)]:      # every number in a list of words, longest reading first
    digits:                                              "12", "250"
    number words, from RESULTS.number_words (the units one to nineteen, the tens twenty to ninety, hundred, thousand):
        <unit>                                           "seven"
        <ten> [<unit>]                                   "twenty", "twenty five", "twenty-five"
        <unit> hundred [and] [<ten> [<unit>] | <unit>]   "two hundred and fifty"
        <unit> thousand, then any of the above           "three thousand two hundred"
    "a" and "an" are not numbers.
```

### 5.3 The two checks

Each is a small class. The framework is handed its bound method `check`, so the log names it "CoinSums.check".

```
View                                      # built once for one passage
    viewer   the character id the passage is written for
    rows     [r for r in ledger.this_turn() if r.get("of") == viewer]       # the open step's rows among them

class CoinSums(view):
    name = "coin_sums"
    check(candidate) -> (RESULTS.checks[name].mode, self.issue(candidate.text))
    issue(text) -> "" | a sentence:
        coin_rows = [r for r in view.rows if "amount" in r and r.kind in (paid, received, given)]
        if not coin_rows: return ""                           # no coin moved: the gateway's own check covers that
        allowed = {r.amount for r in coin_rows} | {the total paid and given, the total received}
        wrong = [s for s in sums_stated(text) if s not in allowed]
        return "" if not wrong else
               "The game moved " + money.words of each row's amount + ". Do not state " + money.words of each wrong sum + "."

sums_stated(text) -> [copper]:
    a MONEY PHRASE is one or more pairs of (a number, a coin's name), joined by a comma or by "and".
    Each phrase is ONE sum.   "2 silver and 50 copper" -> 250.   "two hundred and fifty copper" -> 250.
        a number: numbers_in.    a coin's name: gold, silver or copper, with or without a final "s".

class ItemCounts(view):
    name = "item_counts"
    check(candidate) -> (RESULTS.checks[name].mode, self.issue(candidate.text))
    issue(text) -> "" | a sentence:
        words   = inv._plain_words(text)       # the goods module's own words, each one stemmed
                                               # (engine/inventory.py 76, 85): "torches" -> "torch", "knives" -> "knife"
        by_head = the rows that have a `transfer`, grouped by inv._head(transfer.name)
                  # "the word a good's name is" (engine/inventory.py 90): "wolf pelt" -> "pelt", "lamp oil" -> "oil".
                  # A row whose own name begins with a number is left out.
        wrong = []
        for each place i where words[i] is a head h in by_head:
            allowed = {r.transfer.n for r in by_head[h]} | {the sum of them}    # two rows of torches: either, or both
            n = the number that ends just before i, or before up to two words of the thing's own name   # "two wolf pelts"
              | when words[i-1] is "of": the number that ends just before words[i-2]                    # "three sprigs of yarrow"
            if n is a number and n not in allowed: wrong.append((h, n))
        return "" if not wrong else "The game's count of " + ... + ". Do not say " + ... + "."
```

**Both sides go through one module's words.** The draft before this one took the text's words from one of the game's
word functions and the names' heads from another. The first only strips a final "s" (`engine/objects.py` 29), so
"torches" became "torche" and never met "torch". A whole class of counts would never have been read, my own case 7.4
was false, and the tests I had listed would have passed `[reader, round 4]`.

They read a quantity and its unit, or a quantity and the game's own name for a thing. They read no verb. `CoinSums`
cannot tell "she paid twelve" from "he asked twelve"; it requires only that every sum on the page is one the game moved
and told the narrator.

**Known noise, which is why they ship counting only:** "two gold rings" reads as a sum of two gold; "a pair of
bandages" and "both torches" are not read at all; a narrator's passing "worth fifty gold in the capital" is counted as
a fault.

### 5.4 Where they are called

```
_narrate_now(event, player_text):                          # scenes/world.py 4608, its branch for an ordinary event
                                                           # (the `else` at 4641). A line's one passage comes here too.
    checks = getattr(event, "checks", ())                  # as today (4642)
    NEW: view    = View(viewer=self.acting)
         numbers = (CoinSums(view), ItemCounts(view))
         checks  = tuple(checks) + tuple(c.check for c in numbers)        # functions, as the framework expects
         taken   = [r for r in ledger.this_turn() if r.get("say") and not r.get("told")]     # for section 6: gathered
                                                           # BEFORE the request is built, which marks them told
    ... the request; fresh, which is handed `checks` where it is today (4663); show_conflict: all as today ...
```

That is the whole of it. The framework runs them, counts them or sends the passage back once with every check's issue
together, minds the turn's time, and writes each decision on the model call's log row with the check's name. No new
logging, and nothing in `fresh` changes.

**Not covered,** because each asks for its passage by a road of its own `[measured]`: a fight's passages
(`scenes/combat_scene.py` 1327); a road's (`scenes/road_actions.py` 450); a sighting told by `narrate_with`
(`scenes/world.py` 484); the page built for a close look (4609 to 4619); and the trade path (4623 to 4640). A purchase,
a mount's among them, takes the trade path only when one of two trial settings is on, and both ship off
(`data/rules/inventory.yaml` 12, 14; `scenes/shop_actions.py` 324; `scenes/mount_actions.py` 117). On that path the
narrator is already told the sum (`scenes/trade_narration.py` 107).

---

## 6. Result alone (c224)

```
in _narrate_now, the ordinary branch, after the older guard has had its turn (4667 to 4679)
and before the text is shown (4680):
    NEW: still = [c for c in numbers if RESULTS.checks[c.name].withhold and c.issue(shown)]
         if still:
             self.result_alone(taken, observed, [c.name for c in still]);  return

result_alone(taken, observed, names):                      # the passage is NOT shown
    viewer = self.acting
    if the passage was to tell a sighting (the test complete_observation makes, 4579):
        tell it in the engine's line and mark it told, exactly as show_conflict's first branch does (4594 to 4599)
    for row in taken:
        if row has `of` and it is not the viewer:                                continue      # another character's
        if row has `visible_to` and "character:" + viewer is not in it:          continue
        if row is in the `stated` of any operation of this line:                 continue      # its line is on the page
        if row has facts:
            console.narrate(its plain line), as show_conflict prints one (failures.stood_lines)
        elif row.kind in RESULTS.protected and result_line(row):
            console.ledger(result_line(row))                                     # section 3.1
    turnlog.rewrite("narrate", ["contradicted the game result"], "stand_in", "result alone: " + ", ".join(names))
    # Nothing is remembered as narration, and nothing the passage named is adopted into the place.
    # The rows stay marked told: they were marked when the request was built.
```

- **It adds no new ending and no new reason.** The turn's log already records a passage withheld for a conflict as
  "stand_in", under the reason "contradicted the game result". This uses both, with its own cause. The counting tool
  ties its list of reasons to the reasons `fresh` gives (`tools/turn_counts.py` 140), so a new reason would trip it.
  The tool is taught one thing: a row whose cause begins "result alone" is counted on a line of its own, and its note
  that this pass "is not built" (line 36) is brought up to date.
- **A gain is never left untold.** An item into a pack writes a `gained` row with no facts
  (`scenes/inventory_actions.py` 75), and a step that printed some other engine line was given none by `settle_page`.
  Without the last branch above, the passage withheld, that gain would have been told by nothing
  `[reader, round 4]`.
- **A sighting is told, then marked.** A reader proposed marking it told before returning. That would have lost it:
  the passage that was to tell it is the one withheld. So it is told in the engine's line first, as `show_conflict`
  does.
- **The lines the player needs are already on the page:** section 3 put them before the prose.
- **When the passage could not be sent back** (no try left, or no time), the first answer still has the fault, and the
  ending is result alone.
- **The model down for the first passage:** today's stand-in, with the change of section 3.3.
- **`show_conflict` is left as it is,** and result alone follows its two quiet branches in one thing: it does not say
  the narrator wrote this turn, so the room may add its own line, as it may after a lock told open.

**Counted before it cuts.** A check at `count` never sends back and never withholds. Doc 42's bar is kept: a check that
catches more wrongly than rightly is taken out; and the share of turns ending with no prose is one you name.

---

## 7. Cases walked through

### 7.1 "I buy a torch." The engine takes 12 copper. The draft says "She counts out fifteen copper."

```
step:      rows paid(12), gained(torch).  The handler prints "Paid <12 copper, in coin signs> for torch. Purse: ..."
           settle_page: a protected step that spoke. No line is added. The line already stands before the marker.
narrator:  told "The player has paid Mara 12 copper for torch; it is settled."
CoinSums:  "fifteen copper" = 15. Allowed: 12. An issue.
  mode off:                 not run. The draft is shown.
  mode count:               logged as counted. The draft is shown.
  mode retry:               sent back once: "The game moved 12 copper. Do not state 15 copper."  The second answer is shown.
  mode retry, withhold yes: the same; and if the second still states fifteen, no passage. The "Paid ..." line is what she reads.
```

### 7.2 "I sell three pelts to the tanner." Three wolf pelts for 30 copper. The draft: "thirty copper for the two pelts."

```
rows:        received(30), sold(transfer {name "wolf pelt", n 3})
CoinSums:    thirty = 30, allowed. Clean.
ItemCounts:  head "pelt"; "pelts" is in the text with "two" before it; allowed is {3}. An issue.
```

### 7.3 "I pick up the dagger and give it to Mara." Two steps, one passage, told from inside the second.

```
step 1:  row gained(iron dagger). The handler prints nothing and asks for prose; the line's marker is put there.
         held:  [marker]
         settle_page: protected, and it did not speak -> "Now in the pack: iron dagger." is held and stated.
                      held:  [marker, line]  ->  [line, marker]
         release shows the line at step 1's commit.
step 2:  this operation began with the line's marker.   held:  [marker]
         the handler writes the `given` row and prints "Gave iron dagger to Mara."     [marker, Gave]
         the talk calls flush: the marker goes, the passage is told, the step's line is put back
                                                                                       [PASSAGE, what waited, Gave]
         her reply is held                                                             [PASSAGE, what waited, Gave, reply]
         settle_page: protected, it spoke. First prose is the passage. "Gave" is a mechanical line behind it.
                                                                                       [Gave, PASSAGE, what waited, reply]
page:    "Now in the pack: iron dagger." | "Gave iron dagger to Mara." | THE PASSAGE | her reply
```

### 7.4 "I buy two torches." Later the same line: "and pick up the torch lying here."

```
rows:        gained(torch, 2), gained(torch, 1)
ItemCounts:  head "torch"; allowed is {2, 1, 3}.  "two torches", "a torch", "three torches in all": all clean.
             "four torches": an issue.
```

### 7.5 "I look around, buy a lantern I cannot afford, then leave by the north road."

```
step 1:  the look. Its event waits for the line's passage.
step 2:  refused, shown: "Not bought: lantern costs <40 copper>. Purse: <14 copper>". The reason is a marked result.
         held: [marker, reason] -> [reason, marker].  It halts the line. release shows it at this step's commit.
step 3:  not run.  NEW: after the loop, a not_done row names it; the narrator is told it was not done.
page:    the look's first lines | "Not bought: ..." | THE PASSAGE (the look; not the leaving) | ...
```

### 7.6 The model is down when the passage is asked for

```
the passage's operation does not commit -> today's stand-in
NEW: a row whose line settle_page printed is not printed again
```

### 7.7 "I attack the wolf."

```
the step starts a fight: it holds the fight's opening marker and its pane.  plain_step is no.
Nothing here touches it. The page reads as it does today.
```

### 7.8 "I tend the garden." The handler prints a plain note, "From the garden: yarrow.", and the row is `gained`.

```
settle_page: protected, and it spoke (a note). No line is added: nothing is said twice.
             The note is not a mechanical line and not a marked result, so it keeps the place it has today.
```

### 7.9 A second character

```
Aldric's step is refused:  the row's of = Aldric; the note is printed inside Aldric's operation and marked its result
the checks for Nell's passage read rows whose `of` is Nell
result alone for Nell prints no row that is Aldric's
```

---

## 8. How to build it

**Nothing is built until you say so, and until section 10 is answered.** Each feature is one commit, its test written
first and run narrow; the full suite before each commit.

**The recordings.** They compare rows, the whole save and what was shown, exactly (`tools/rerun.py` 443 to 448). c221
adds lines and changes the order of some; c222 adds rows; c223 changes three sentences the narrator is sent. Each makes
recordings differ on purpose. For each feature the builder replays every recording first and checks that **only** what
the feature names differs, then re-stamps by the `rebless` skill and says so in the commit.

### c221. The engine's own lines come before the prose

| File | Change |
|---|---|
| `data/rules/results.yaml` (new) | `protected` |
| `engine/results.py` (new) | Loads the file. A startup check: every protected kind is a declared kind of row. |
| `data/rules/told.yaml` | The eleven kinds of section 2.3, read by you first |
| `engine/operation.py` | `Operation.results` and `Operation.stated`, in memory; `held_count`, `mark_results` |
| `ui/console.py` | One line in `action_result` (section 2.2) |
| `scenes/world.py` | `plain_step`, `protected_step`, `settle_page` and its one call; `result_line`; `line_of`, used by `hold` and by `settle_page`; `refuse_for` marks its note; `stood_standin` (section 3.3) |
| `scenes/inventory_actions.py` | `to_pack` marks its note |
| `tools/sim/result_first_c221_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | An item picked up from the ground shows "Now in the pack: ..." before its passage |
| 2 | A thing too heavy to lift shows "Too heavy to carry off." before its passage |
| 3 | A handler with its own mechanical line (a purchase, an item set down, a thing stored, a forage): exactly that line, and no second |
| 4 | A handler that tells a gain in a plain note gets no second line, and its note is where it was |
| 5 | A line of two steps, the second a purchase: its "Paid ..." line is before the line's one passage; what the first step said after asking for prose still follows the passage |
| 6 | A line of two steps, the second a gift: "Gave ..." is before the passage the gift's talk tells, and the reply after it |
| 7 | A later step refused with a shown reason: the reason is before the passage |
| 8 | A full pack: the no-room note is before the passage |
| 9 | `tools/sim/page_order_722_test.py` passes unchanged. A step that writes a row of an unprotected kind and prints a mechanical line after asking for prose reads exactly as today. |
| 10 | A step that raises shows no line. A step that stands down to ask the model shows its line once. |
| 11 | A step that starts a fight, a fight's round and win, and one of the world's own operations read exactly as today |
| 12 | A passage that cannot be written: the stand-in does not repeat a row `settle_page` printed |
| 13 | A game closed between a step's commit and its passage shows that step's lines, at the next load, in the page's order |
| 14 | `op.result_note` is what it was for every handler |
| 15 | A second character's step: the lines are in that character's operation |
| 16 | After a step whose lines were moved, the operation's saved plain lines are in the same order as its saved calls |
| 17 | A refusal that prints nothing marks nothing: a note printed earlier in that step keeps its place |
| 18 | A row whose `of` is another character's is given no line on the actor's page |

Builder: `complex-builder` (it touches the turn and what is shown).

### c222. A step that does not happen leaves a row

| File | Change |
|---|---|
| `data/rules/told.yaml` | `cannot_pay`, which does not say "you"; you read it first |
| `scenes/shop_actions.py`, `scenes/world.py`, `scenes/pastime_actions.py`, `scenes/inventory_actions.py`, `scenes/dungeon_actions.py` | The nine changes of section 4 |
| `tools/sim/no_silence_c222_test.py` (new) | Each of the nine: its row with `of`. A gift of coin that is not taken does NOT halt the line: the step after it runs, as today. An attack with nothing to attack, on a road, does not stop the road's step. For a line that stops in each of the three ways that leave a row, the narrator's request holds "NOT DONE" for the unrun steps, the first step's cut among them; a line that stops because a fight began writes no such row. The same for a second character's step. |
| `tools/sim/every_kind_c222_test.py` (new) | The guard test of section 4, with both lists written out |

Builder: `builder`.

### c223. The narrator is told the sums; a passage is held to counts and sums

| File | Change |
|---|---|
| `scenes/shop_actions.py` | The three sentences of section 5.1 |
| `engine/number_checks.py` (new) | `View`, `numbers_in`, `sums_stated`, `CoinSums`, `ItemCounts` |
| `data/rules/results.yaml`, `engine/results.py` | `checks`, `number_words` in full; the startup check that every mode and every check named is known |
| `scenes/world.py` | `_narrate_now` (section 5.4) |
| `tools/sim/numbers_held_c223_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | Reading numbers: "12", "twelve", "twenty-five", "two hundred and fifty" |
| 2 | Sums: 12 paid; "12 copper" and "twelve copper" are clean; "fifteen copper" is an issue; "2 silver and 50 copper" and "two hundred and fifty copper" are each read as 250; a sum equal to the purse is NOT excused |
| 3 | With no coin row this turn the sums check says nothing |
| 4 | Counts: three wolf pelts sold; "two pelts" and "two wolf pelts" are issues; "a pelt", "the pelts" and "two torches" are not; two sprigs of yarrow gathered, "three sprigs of yarrow" is an issue; two torches bought, "four torches" is an issue; two knives bought, "three knives" is an issue |
| 5 | Two rows that share a name: either count, and their total, are clean (case 7.4) |
| 6 | A keepsake named "three pebbles": "three pebbles" in the passage is clean |
| 7 | A gift told from inside its own step: the open step's `given` row is among the rows checked |
| 8 | At `off` a check is skipped; at `count` its issue is logged on the model call's row under "CoinSums.check" and nothing is sent back; at `retry` both checks' issues go back in ONE message with any other caller's check |
| 9 | The checks for one character read no row of another's |
| 10 | The narrator's request for a purchase and for a sale holds the sum as `money.words` writes it |

Builder: `complex-builder`.

### c224. Result alone

| File | Change |
|---|---|
| `scenes/world.py` | `result_alone`; `_narrate_now` calls it |
| `tools/turn_counts.py` | A row whose cause begins "result alone" is counted on its own line; its note that the pass is not built is brought up to date. `REWRITE_WHY` is not changed. |
| `tools/sim/result_alone_c224_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A check with withhold on, the second answer still wrong: no passage; the engine's lines are all that is shown; the turn's log says "stand_in", with the cause "result alone: coin_sums" |
| 2 | The same when the passage was told from inside a step |
| 3 | The second answer is clean: it is shown |
| 4 | The passage could not be sent back: result alone |
| 5 | A line of two steps, one that spoke and one given its line by `settle_page`, its passage withheld: neither line is lost; a row whose line `settle_page` printed is not printed again; a row with no facts prints nothing |
| 6 | A row is not told twice: after result alone its `say` is not handed to a later passage |
| 7 | A withheld passage is not remembered as narration, and nothing it named becomes a part of the place |
| 8 | A row that is another character's, or marked for another alone, is not printed |
| 9 | The cases `show_conflict` handles end as they did, and the counting tool's own check still passes |
| 10 | A gain whose row has no facts, in a step that printed some other engine line, its passage withheld: the gain's told line is printed |
| 11 | A sighting the withheld passage was to tell is told in the engine's line and marked told, once |

Builder: `complex-builder`.

### The run before any check is raised

`CoinSums` and `ItemCounts` ship at `count`. Raising either is a later, one-line feature, after a paired run on your
card in a window you give: the same script with the check at `count` and at `retry` with withhold on, and a hand sample
of what it caught. The bar is written into this document before the window.

| | Bar |
|---|---|
| Of the passages a check caught, those a reader agrees were wrong | more than half, or the check is taken out |
| Turns that ended with no prose, on your card, with withhold on | at or under the share you name |

---

## 9. What it leaves open

- **Fights.** A won fight writes `gained` and `received` rows, and prints its "Victory" line after its passages'
  markers. A fight can begin inside a step. Kills, flights and yieldings have no rows of their own. None of it is
  touched here. Doc 42's row 4c says where a fight's rows would come from; it needs a survey of the fight that I have
  not made.
- **A step that printed an unrelated engine line and left a protected row untold is given no line,** because it spoke.
  That is today's silence, kept. I chose it over the other error, a second line beside a handler's own, which the
  draft before this one would have printed at a dozen places or more.
- **A gain told in a plain note keeps today's place,** after the prose in a later step. I found four: tinkering from
  scraps (`scenes/field_actions.py` 875), a commission handed over (`scenes/inventory_actions.py` 1338), a waking gift
  (`scenes/passive_hooks.py` 317), the garden (`scenes/property_actions.py` 177). One call after each would mark it.
- **Every mechanical line of a protected step moves,** not only the one that tells the protected row (question 2a).
- **The dagger and the fleece.** This step would not have caught the dagger: it was in a fight. It catches the fleece
  only together with step 1, which gives the refusal a row, and through the check that exists today.
- **A thing no row names.** If a passage invents a gain the engine never considered, the number checks have nothing to
  hold it to.
- **The checks are noisy** in the ways section 5.3 lists. They may never be good enough to cut on.
- **A refusal whose handler chose not to show it** still shows nothing.
- **A failed haggle holds no passage.**
- **The checks that read verbs** stay as they are, with the power they have today. Your question 3.
- **The gateway's loop** still sends a passage back one fault at a time; `fresh` may then rewrite it again.
- **Passages that are asked for by another road** are not checked (section 5.4).
- **A line that stops because a fight began** leaves its unrun steps without a row.
- **Two things that do nothing still leave no row:** taking from the item box what is already in the pack
  (`scenes/inventory_actions.py` 1105), which the code counts as a yes; and picking up a bit of the place while step
  1's switch is off, which keeps nothing until that switch is on.

---

## 10. Yours to decide

| | The decision | What I recommend, and why |
|---|---|---|
| 1 | **Is this built on the trial branch, or does result first stay in doc 42's order on the main line?** There it is phase 2, behind phase 1's gate, the first-hour and Maren steps, and card session 1. | The trial branch, after step 1, since it leans on rows the main line does not have. Doc 42's rows are then marked as met from here when it is ported. It is your plan to change. |
| 2 | **In a line of several steps, may the result of a later step come before the line's one passage?** Today it comes after, by f722. | **Decided 2026-12-02: yes.** |
| 2a | **How wide is that?** The engine cannot tell which printed line names a protected row. This draft moves every mechanical line and every marked result of a step that wrote a protected row, in a line of one step as well. A plain note stays where it is. | Allow it. The other ways are to mark a line by hand at every place a handler tells a result (dozens, each a place to get wrong), or to match the thing's name in the line, which your limit forbids. The cost: a check's result ("Persuasion: success") is read before the prose of the haggle. |
| 3 | **The checks that read verbs.** Your limit for this work is no word list deciding meaning. On this branch such checks already take a passage off the page, and doc 42's exact checks include "told dead" and "told gained". | Leave what exists as it is. Give no new check that power unless it reads only numbers and names. A trained check of the passage (doc 67) is the way to read verbs. |
| 4 | **Number words and coin names in a list in data.** | Allow it. It reads a quantity, not a meaning. |
| 5 | **The narrator is told the sum of a purchase or a sale.** Three sentences change. | Yes. Today it has to make one up. |
| 6 | **The new lines** of section 2.3, and `cannot_pay`. | You read them first. |
| 7 | **The share of turns that may end with no prose.** | Named by you after the paired run, before any check is raised. |

---

## 11. What changed from doc 42's rows 4b to 4d, and why

| Doc 42 | Here | Why |
|---|---|---|
| A protected step's line is "printed before the step asks for its passage"; handlers that print after are moved | No handler is moved. At the end of each step that wrote a protected row, the engine puts its mechanical lines and marked results ahead of the step's prose. | One place, not one edit for each handler; and it reaches the later steps of a line, whose lines all wait behind the passage today |
| Each new kind of row needs a result line | A told line for each protected kind, used only for a step that said nothing in the engine's voice | Most handlers already print a good line |
| One fact pass in the gateway, every check in it | Two new checks written for the framework the gateway already has for a caller's checks | It already counts, sends back once with every issue together, and minds the time |
| Exact checks: sums, counts, a creature told dead, an item told gained or lost, a refused step told as done | New checks read numbers only: sums and counts | Your limit on word lists; and doc 42 says of itself that its verb checks aim worst |
| The passage is held to sums | And for a purchase or a sale the narrator is first told the sum | It was not being told |
| `result_stands` in three positions: off, count, on | A mode for each check, off, count or retry, and a second setting for withholding | The framework's own modes |
| Every step that halts or is refused writes its row | That, and the steps a stop leaves unrun | They left nothing |
| A fight's falls and flights become rows; the fight's order kept | Fights are left out whole | It needs a survey of the fight |
| `contradicts_nothing` and its fixed line retired | Kept as they are | Nothing here replaces what they catch |
| Written for the main line as it stood on 2026-11-23 | Written for the trial branch | That is where the rewrite is, and it has rows and checks the main line lacks |

Unchanged from doc 42: the result first; the engine's lines alone when a protected passage fails twice; today's stand-in
when the model is down; a rolled-back operation shows nothing; counted before it cuts; the guard test that plays every
kind into a refusal; you read every new line.

---

## 12. How far to trust this

**It is my own design, in its fifth draft, and it has not converged.** Three rounds of readers, each with the code open
and none of the project's other writing, and then my own check.

| Round | Could it be built? | What was found that I had not seen |
|---|---|---|
| 1, on the first draft | c222 mostly; **c221, c223, c224 no** | A later step's lines already wait behind the line's passage; a fight writes rows; the narrator is never told the sum |
| 2, on the second | c222 yes, c224 barely; **c221, c223 no** | Some steps tell the passage from inside themselves; a fight can begin inside a step; refusal reasons not written for a player |
| 3, on the third: one reader for building, one for quality | c222 barely, c224 once the others are mended; **c221, c223 no**. Quality: c221 and c223 "rethink" | The code already has a call that marks a step's result and a framework for a caller's checks, and I was building a second of each; my test of whether a line "named" a row was matching words |
| My own check of the fourth draft, 2026-12-03 | I would not have handed c221 to a builder | Below |
| 4, on the fifth draft: one reader for building, one for quality | Building: **every feature, with small fixes**. Quality: all four "needs work", none "rethink"; a must-fix in c222 and in c223. | Further below |

**What my own check found.** You asked me to check the work myself before another round. I read the functions each
feature rests on, and every caller of the two that matter most.

| Found | What it would have done | What was changed |
|---|---|---|
| The fourth draft asked each handler to mark its result line, listed twenty, and gave a line to any step that had marked none. `to_pack` alone has 28 callers, and I found nine more wordings the list did not have; coin moves from many more. | A second line beside the handler's own ("Gathered: 2 yarrow." and "Now in the pack: yarrow x2.") wherever the list had missed one | c221 is redesigned (section 3): one function at the end of a step; no handler's line is touched; a step that printed any engine line is given none |
| It changed `release` and `flush`, the two functions f722 is built on | Two more places to get wrong, in code a test pins | Neither is changed. The list an operation holds is put in order before it commits. |
| A caller's checks are functions, and I had handed the framework objects | The framework would have raised on the first passage | Section 5.4 |
| Three callers hand in checks today, not one; four roads ask for a passage without coming through `_narrate_now` | A builder would have believed the checks covered more than they do | Sections 1.6, 5.4 |
| The test for withholding sat before an older guard that can still replace the text | The wrong text would have been judged | Section 6 |
| `visible_to` holds "character:<id>", not an id | Result alone would have shown nothing to anyone | Section 6 |
| The counting tool ties its list of reasons to the reasons in `fresh` | A new reason would have failed the tool's own check | Section 6: no new reason |
| `View` took rows from committed steps only, by a list on the scene | It missed the open step, as a reader had said | It reads the turn's rows by `of` |
| The counts check grouped things by the last word of a name | "a sprig of yarrow" would have been filed under the wrong word | It uses the game's own function for a name's head word |
| I had said result alone must mark the turn as narrated | It would have differed from `show_conflict` for no reason | It follows `show_conflict` |

**What the fourth round found, and what was done.** The two reports are kept word for word beside this document:
`docs/design/69_step2_result_first/R4_build_reader.md` and `R4_quality_reader.md`. Each reason there is given as what
the document says, what the code says, what would go wrong, and what the document would have to say.

| | The reasons given | What was done |
|---|---|---|
| c221 | The operation keeps a second list of its lines, left in the old order (both). A result mark placed after a refusal that prints nothing marks some earlier line (both). A row of another character's could be given a line on the actor's page (quality). | The plain lines are rebuilt in the new order; the mark takes a count before the note, as the existing call does; rows are filtered by `of` (sections 2.2, 3.1) |
| c222 | A new refusal row for a gift of coin halts the rest of the line, makes the step count as not done and can stop a road's step: a feature said to add a row changed behaviour (both; a must-fix). The steps cut off when the first step's own operation fails were missed, and one case a kind does not show "always" (quality). The reason's words, and why the loop stopped, were left to guess (building). | The new rows are `failed`, which changes nothing else; the unrun steps are read from the line's whole plan, with the four ways a line stops named; the clause is narrowed; one reason for both paths (section 4) |
| c223 | The text's words and the names' heads came from two word functions that disagree: "torches" never met "torch", and my own worked case was false while its tests would have passed (quality; a must-fix). The rule for "three sprigs of yarrow" was miscounted (building). | Both sides use the goods module's words; failing cases added; the rule restated (section 5.3) |
| c224 | A gain whose row has no facts, in a step that spoke of something else, would be told by nothing (quality). A sighting would be left unmarked (building). | Such a row prints its told line; a sighting is told in the engine's line and then marked (section 6) |

**One claim of theirs I checked and did not find so:** that a mount's purchase always takes the trade path and so is
never checked. It does only when a trial setting is on (`scenes/mount_actions.py` 117), and that ships off. I checked
every claim behind a must-fix and most of the rest; those held.

**What that says.**

- **The largest fault was one no reader could have found from the document:** the list of handlers looked complete. It
  was found by counting every caller of one function. A design that needs a full list of the places it touches should
  be checked by that count before anyone reads it.
- **c221 is now smaller than in any earlier draft:** one new function, three one-line marks, no change to the order
  machinery. That is the reason I trust it more, not that it has been read.
- **The fourth round is the first in which a reader judged every feature buildable,** and the first in which the
  quality reader asked for no rethink. Its reasons were about soundness: a second list left out of order, a row that
  changes more than the record, two word functions that disagree. The corrections made after it are unread.
- **The readers' own facts are not always right either:** about one claim in five that a reader checked in my text was
  wrong.
- **What I thought followed, and withdraw.** I had recommended handing these to a builder with the test written first,
  c222 before the others. On 2026-12-03 the owner asked for a concrete plan first. The same day I tested one sentence
  of the corrected c222 against the code and it was false (section 4, "What these rows do"), and no test listed for
  c222 would have shown it. The other corrections made after the fourth round are unread, and on this record some of
  them are wrong too. Nothing is started.
- **It would not have caught the two faults the proposal began from** (section 9).
- **Nothing here is measured.**

---

## Appendix A. `data/rules/results.yaml`

```
protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]

checks:                    # section 2.4
    coin_sums:    {mode: count, withhold: no}
    item_counts:  {mode: count, withhold: no}

number_words:              # section 5.2, written out in full
    units: {one: 1, two: 2, ..., nineteen: 19}
    tens:  {twenty: 20, thirty: 30, ..., ninety: 90}
    hundred: 100
    thousand: 1000
```

Checked at startup: every protected kind is a declared kind of row; every check named is one the code has; every mode
is off, count or retry; withhold is on only where the mode is retry. The engine's lines for a silent step live in
`data/rules/told.yaml` (section 2.3), under that file's own check.
