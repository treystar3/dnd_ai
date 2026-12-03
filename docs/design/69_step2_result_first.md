# 69. Step 2: the result first

**Written by Claude Code (Fable 5.2) for the owner. Fourth draft, 2026-12-03, after three rounds of blind readers with
the code open.**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The second build step of the proposed engine (doc 67), designed so that it fits that proposal and so that
someone who has never seen this project could build it. It covers the same ground as rows 4b, 4c and 4d of doc 42, which
you approved on 2026-11-23. **Doc 42 stands until you approve a change.** Section 11 says where this differs and why.

**Decided by the owner on 2026-12-02** ("I agree with your recommendations", to the three I had put first): in a line
of several steps, the result of a later step is shown before the line's one passage (question 2). The other questions of
section 10 are open.

**It is built after step 1.** It needs these things from doc 68, and nothing else of that document:

```
from c217:   the kinds `sold` and `stored` declared
             on every row that records a thing changing hands:   of,  transfer.name,  transfer.n
             a `left` row when an item is set down, and a `given` row for every gift of goods
from c216:   a `refused` row when a thing cannot be equipped
```

**Marks.** `[owner]` your own words or ruling. `[code]` found in the code by a helper's survey, with file and line, in
the worktree `codex/trial-62`. `[reader]` checked in the code by a blind reader. `[measured]` I read it myself.
Everything not marked is my own design or judgment. The survey is `docs/design/69_step2_result_first/S2_telling.md`.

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
  to attack, and every step left unrun when a line is halted `[code: survey S2 section 4; readers]`.
- **The narrator is not told the sum a purchase cost,** and nothing holds a passage to it `[measured:
  scenes/shop_actions.py 308]`.

### 0.2 What this step does, on one page

```
before                                              after
------                                              -----
a result may have no engine line                    every plain step that writes a protected row declares a result,
                                                    or is given one                                             (c221)
a later step's lines follow the line's passage      a declared result comes before the passage that tells it    (c221)
some steps that do not happen leave no row          every such step leaves a row                                (c222)
the narrator is not told the sum; no check          the narrator is told the sum, and two checks that read
holds a count or a sum                              numbers hold a passage to counts and sums                   (c223)
a wrong passage is sent back once and then shown    a passage that still states a wrong number is not shown:
                                                    the engine's lines stand alone                              (c224)
```

Four features, each its own commit, in this order (section 8). None asks the model anything new.

| | The clause |
|---|---|
| c221 | A plain step that writes a protected row declares its result, or is given one; and a declared result comes before the passage that tells it. |
| c222 | A step that does not happen always leaves a row. |
| c223 | The narrator is told the sums; a passage is held to the counts and sums of the turn's rows. |
| c224 | A passage that still states a wrong count or sum is not shown; the engine's lines stand alone. It counts before it cuts. |

**Fights are not in this step** (section 9).

**It leans on two things the code already has** `[measured]`: a call by which a handler says "this is the result of my
step" (`console.action_result`), and a framework that runs checks on a passage, counts them or sends the passage back
once, and minds the turn's time (`llm/passage_checks.py`). Earlier drafts built a second copy of each.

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
| declared result | A line of the engine's own words that a handler has printed as the result of its step. |
| protected row | A row of a kind this step guards: a trade, an item gained or lost, a refusal, a failed try. |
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
players yet. The project's eight rules `[code: doc 45 section 2.1]`, and how this step keeps each:

| The rule | Here |
|---|---|
| 1. The brief says whose each thing is | The table below; each feature's brief repeats it |
| 2. Take the id, and hand it on | The checks are given one viewer's id and read only rows whose `of` is that character |
| 3. What is saved or recorded says whose it is | Every new row carries `of`. A declared result is kept on its own operation, which knows its actor. |
| 4. What someone knows is kept by character id | Result alone prints a row only to the character it is for |
| 5. No state on a module | Nothing new is kept on a module or on the scene. A step's declared results live on its operation. |
| 6. A view is built for a viewer's id | A declared result is printed inside its operation, so it goes to the page of the character whose operation it is |
| 7. New words add nothing to the debt | No new line says "you" or "the player": "Now in the pack: torch." |
| 8. The second case is a second character | Each of the four tests runs a second character's step and checks the line, the row's `of` and the checks are theirs |

| Thing | Whose it is |
|---|---|
| A row, and the result declared for its step | The acting character's |
| The checks over a passage | The viewer's the passage is written for |
| What the checks found | The log row of the model call that wrote the passage |

**What several players will change, not only add to** `[readers]`. I list it plainly, because your rule asks for it:

- **Where a result is shown.** This step shows it at each step's commit, ahead of that line's passage. Doc 67 tells
  once a round. When that is built, the two small branches this step adds to `release` and `flush` are taken out
  again. What stays: that a step declares its result on its own operation; the rows; the told lines; the checks.
- **Whose rows a passage is held to.** Here it is the one viewer's. A shared passage in the third person must be held
  to the rows everyone present can see.
- **In a gift or a trade between two players,** only the one who acted gets a line.
- The telling's working state is on the scene, one copy for whoever acts; a row is marked told once, for everyone; the
  sentences the narrator is sent say "the player"; told lines are picked by one turn count. All are today's code.

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| A step declares its result on its operation; every protected row has one | `rule.lines`, `protected(row)` (its sections 2.1 and 10) |
| Told lines that do not say "you" | The result lines that serve one player or a group |
| A row for every step that does not happen | "Every step leaves a row" (its section 5.1) |
| The number checks, written for the framework the code has | `check_passage`; and the place a trained check of the passage would later be added |
| Result alone | `narrate_checked` giving back no passage |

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
            real = self.hold(op)         1780   from here everything the step prints is HELD on the operation (op.held)
            try:     yield op            1782   the step's handler runs here
            finally: self.unhold(real)   1784   the console is real again
            ... the operation's record and what it showed are saved (near 1827) ...
            _op.end("committed")         1846
            self.release(op, ...)        1853   what it held reaches the page
            _op.present(op.id, "shown")  1854
        the handler, on_<kind>(intent, text): changes the world, writes rows (ledger.add),
            prints engine lines, and calls self.narrate(event, text) to ask for a passage
    the passage(s) are written    2030   each is an operation of its own: _narrate_now (4608) -> fresh (scenes/voice.py 90)
                                         -> generate (llm/gateway.py 184)
    the world's own work, each an operation
```

- A fight's **round** runs in the operation of kind `line`, not in a step. A fight can **begin** inside a step:
  "attack" starts it and plays the first blows in `action:attack` `[reader: scenes/world.py 6647 to 6651]`.
- The kinds of marker in use are line, passage, remark, opening, round, naming, aftermath and goddess. The fight's pane
  is printed by the calls `combat_state` and `combat_panel` `[reader: scenes/world.py 1707]`.

### 1.2 What is shown when `[measured: scenes/world.py 1898 to 1962, 4184 to 4219; tools/sim/page_order_722_test.py]`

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
behind the passage. That order was chosen on purpose (feature f722), and a test pins it.

**Some steps tell that passage themselves, from inside.** A talk does, and so does a gift (it ends in a talk), the
start of a fight, and a few others: each calls `flush`. `flush` returns at once when nothing is waiting to be told.
Otherwise it takes what the operation has held since the marker, tells the passage, and puts those lines back after it:

```
"I pick up the dagger and give it to Mara."         the page:  ... | THE PASSAGE | "Gave iron dagger to Mara." | her reply
```

### 1.3 How a handler says "this is my step's result" today `[measured: ui/console.py 474 to 492; engine/operation.py 54]`

```
console.note(text)                a bracketed line in the story's column
console.ledger(text)              a small mechanical line, kept out of the story's column
console.action_result(text)       prints a note, AND records it as the operation's result: op.result_note.
                                  "Only explicit game results can follow this actor to another screen."
```

Some handlers use `action_result` ("Bought ...", "Sold ..."). Most print their result with `console.ledger` ("Paid
...", "Gave ...", "Left here: ...", "Stored: ..."), which records nothing. Some print nothing (an item picked up from
the ground).

### 1.4 Rows `[code; readers]`

```
ledger.add(kind, facts=None, **fields) -> row       engine/ledger.py 87
    kind      one of the declared kinds, or it raises
    facts     labels only, never ids. Not every row has them.
    say       the sentence the NARRATOR is told;  told: set when it is handed to a narrator's request
    op        the open operation's id. The operation keeps its rows (op.rows), and those are saved.
              A row written with no operation open has none.
```

A coin row (`paid`, `received`, and `given` for a gift of coin) carries `amount` in copper and `of`. A row that step 1
gave a `transfer` is a thing changing hands. So a `given` row is one or the other, told apart by which it carries.

The narrator's request holds: "WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it):" followed
by the `say` of every row not yet told `[code: scenes/world_prompts.py 226]`. Building the request marks those rows told.

### 1.5 Refusals and failed tries `[readers]`

```
refuse_for(actor, say, needed_by_rest=None, shown=True, private=False)        scenes/world.py 2858
    writes a `refused` row: of=actor, why=the reason, say="NOT DONE, never show it done: ..."
    if shown: prints the reason as a note, and adds it to the night's log of refusals
    halts the later steps when they rest on this one
    Some callers pass shown=False with a reason that is not written for a player.

failed(actor, step=None, after=None, why="")                                  scenes/world.py 2892
    writes a `failed` row: of=actor, why, and `what` (the reader's summary of the step). No `say`, no line, no halt.
```

When a line stops, the steps after it are simply not run and leave no row. It stops in three ways: a refusal halts it;
a step does not stand; or a fight begins `[measured: scenes/world.py 2755 to 2761]`. Steps the reader itself dropped do
get a row today, of kind `not_done`, whose `say` begins "NOT DONE this turn, never show them done:" `[measured: 3698]`.

### 1.6 The checks a passage meets today `[measured]`

```
In the gateway (llm/gateway.py 274 to 475): up to three tries, the first fault only.
    Among them: a creature that is not here; coin told moving when NO coin moved at all this turn.
    And at 427 to 432, the caller's own checks:

llm/passage_checks.py inspect(result, callbacks, can_retry, sent, earlier):
    each callback is  check(candidate) -> (mode, issue)        mode: "count" | "retry"; anything else is skipped
        issue ""                 -> clear
        mode count               -> counted: logged, and the passage is treated as clean
        mode retry               -> the passage is sent back ONCE, with every callback's issue together,
                                    if a try is left and budget.room_for_passage() says there is time;
                                    the second answer then stands
    its decisions are written on the log row of that model call, under `passage_checks`
    A caller hands its callbacks in as validation_context["passage_check"]. _narrate_now does this for an event
    that carries `checks` (scenes/world.py 4642, 4663). One such check exists: who is present at an arrival.

In fresh() (scenes/voice.py 90 to 146): ONE rewrite, for stale phrasing, worn words, speech put in the player's mouth,
    or a caller's outcome_feedback (a failed transfer told as done; a lock told open; "nothing was gained").

After fresh, in _narrate_now (4665 to 4679):
    show_conflict: if the passage still has one of those conflicts, it is not shown, and plain lines are printed.
    fresh logs that ending in the turn's log as "stand_in".
```

### 1.7 The stand-in `[measured: scenes/world.py 2066 to 2072]`

When a passage cannot be written at all: one plain line for each row not yet told that has `facts`, from
`data/rules/failures.yaml`, picked with the game's own die; or one line that "the deed stands" when there is none.

### 1.8 Sums in words and signs `[measured: engine/money.py 38, 53; reader]`

```
money.fmt(12)    -> the game's coin signs, as engine lines print them
money.words(12)  -> "12 copper"            money.words(250) -> "2 silver and 50 copper"
```

`money.words` writes digits and the coins' names: gold, silver, copper `[reader: data/rules/currency.yaml]`.

### 1.9 What the narrator is told about a purchase `[measured: scenes/shop_actions.py 308, 414, 539]`

```
"The player has paid {seller} for {ware}; it is settled."
"The player has bought {item} from {seller}; it is settled."
"{buyer} has bought {what} from the player and paid for {them}; it is settled."
```

None gives the sum.

---

## 2. What the engine keeps after this step

### 2.1 Which rows are protected, and in which operations

```
data/rules/results.yaml
    protected: [gained, carried, left, given, sold, stored, paid, received, refused, failed]
```

That is three of your four kinds: trades, items, refusals and failed tries. **Kills are not here,** because fights are
not in this step.

The protection applies to **a plain step**:

```
plain_step(op) -> yes | no:
    op.kind begins "action:"
    and every marker it holds is of kind "line" or "passage"
    and it holds no call to combat_state or combat_panel
```

So it does not apply to a fight's round, to a step in which a fight begins, to the world's own operations, or to a
passage's operation.

### 2.2 What an operation remembers

```
Operation gains ONE field, in memory only (not in what is saved):
    results    the held calls that were printed as this step's result      # the very entries of op.held
```

### 2.3 The lines for a step that declared no result

In `data/rules/told.yaml`, the file the engine's own lines already live in, picked by the turn's number as its others
are, and covered by its own startup check:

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
- `{what}` is the row's `transfer.name`, with " x" and `transfer.n` after it when there is more than one. `{sum}` is
  `money.fmt` of the row's `amount`.
- The last three are for a `failed` row whose `why` is heavy, full or none_found. They name no thing, because that row's
  `what` is the reader's summary of the step, and an engine line never repeats words that came from the typed line.
- A `refused` row has none: its handler shows its reason, or has chosen not to. A `failed` row with any other reason
  has none: its handler tells it today.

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

## 3. A step declares its result, and it is shown before the passage (c221)

### 3.1 Declaring a result

```
console.action_result(message=None, *, facts=None, NEW small=False):        # ui/console.py 480
    as today:     it prints `message` as a note and records it as op.result_note
    NEW small:    it prints `message` as a ledger line, the small mechanical line, and leaves op.result_note alone
    NEW always:   the held call it has just made is added to op.results

operation.mark_result():           # NEW, in engine/operation.py: the last call the open operation holds is a result
```

**The sweep.** Every handler line that tells the result of a protected row is printed through `action_result`. A line
printed today with `console.ledger` becomes `console.action_result(text, small=True)`: it looks the same on the page.

| Where (from the survey; the builder confirms each) | Line |
|---|---|
| scenes/shop_actions.py 313 | "Paid ... for ... . Purse: ..." |
| scenes/shop_actions.py 419, 541 | "Bought ...", "Sold ... to ... for ..." (these already use `action_result`) |
| scenes/inventory_actions.py 82 | "No room in your pack, so you leave ... on the ground here." (a note today) |
| 472 | "Left here: ..." |
| 595, 718, 782 | "Gave {a sum} to ..." |
| 808, 1080 | "Gave {an item} to ..." |
| 1100, 1116 | "Stored: ...", "Took from the item box: ..." |
| 1183, 1223, 1279 | "Gathered: ...", "Made: ...", "Crafted: ..." |
| scenes/work_actions.py 378 | "Harvested: ..." |
| scenes/part_actions.py 896, 924, 935; scenes/dungeon_actions.py 185, 314 | "Found ...", "Gathered: ..." |
| scenes/world.py `refuse_for`, where it prints its note | The refusal's reason: `operation.mark_result()` after it |

Why declare, and not work it out. An earlier draft decided whether a line "named" a row by looking for the thing's name
inside the line. That fails on a plural or a capital, and it is deciding by matching words. A handler knows which of
its lines is the result, so it says so.

### 3.2 A step that declared nothing is given a result

```
ensure_result(op):                                         # NEW, in scenes/world.py
    if not plain_step(op) or op.results: return            # a declared result covers its step
    for row in op.rows where row.kind in RESULTS.protected:
        kind = "result_" + (row.why if row.kind == failed else row.kind)
        if told.yaml has that kind, and the row has what the line needs:
            console.action_result(told.say(kind, turn, what=..., sum=...), small=True)
```

Called at two moments:

```
1. At the end of every step, while its output is still held.            in operation(), scenes/world.py 1781 to 1784:
        try:
            yield op
            NEW: self.ensure_result(op)        # reached only when the step's body did not raise
        finally:
            self.unhold(real)

2. Before a step tells the line's passage from inside itself.           in flush(), scenes/world.py 4184,
        after its first check (nothing waiting to be told: return) and before it looks for the marker:
            NEW: if op is not None: self.ensure_result(op)
```

Because the line is printed while the step's output is held, it is saved with the operation like any other.

### 3.3 A declared result is shown before the passage

Two small branches, one in each function that decides the order.

```
release(op, own):                                          # scenes/world.py 1934
    NEW: plain = own and plain_step(op)
    for each held call:
        a marker:                                as today
        NEW: elif plain and current is not None and kind not in REVEAL and the call is one of op.results:
                 show it now, and stamp it as the turn's first result       # it does not wait behind the passage
        ... every other branch as today ...

flush(player_text):                                        # scenes/world.py 4184
    ... where it takes `after`, the calls this operation has held since the line's marker (4193 to 4196):
    NEW: if plain_step(op): the calls of `after` that are in op.results are put back at once, BEFORE the passage
                            is told; the rest of `after` follows it, as today
```

- **It is the passage that tells the result which the result comes before.** A row written after prose the same step
  has already shown (a talk's reply) cannot come before that prose.
- **What changes for a player:** picking up an item from the ground now shows "Now in the pack: ..."; a thing too heavy
  shows "Too heavy to carry off."; and in a line of several steps, a later step's result is read before the passage.
- **A step that raises shows nothing.**

**The page's order for a line of several steps changes** `[owner: decided 2026-12-02]`:

```
"I look the square over and buy a torch."
today:    step 1's first lines | THE PASSAGE | step 1's later lines | "Paid ... for torch. Purse: ..."
after:    step 1's first lines | "Paid ... for torch. Purse: ..." | THE PASSAGE | step 1's later lines

"I pick up the dagger and give it to Mara."
today:    THE PASSAGE | "Gave iron dagger to Mara." | her reply
after:    "Now in the pack: iron dagger." | "Gave iron dagger to Mara." | THE PASSAGE | her reply
```

The test that pins today's order uses steps that declare no result, so its checks still pass. What its last check says
of a later step's refusal is no longer true of a real refusal, so its wording is changed, and new cases pin the new
order.

### 3.4 The stand-in does not say it twice

```
stood_standin:                                             # scenes/world.py 2066
    rows = the untold rows that have facts, as today
    NEW: a row of a protected kind whose own operation has results is marked told and NOT printed
         # its operation is found by the row's `op` id among the operations of this line
    the rest as today
```

---

## 4. A step that does not happen always leaves a row (c222)

`[code: survey S2 section 4; readers]`

| Where | Today | After |
|---|---|---|
| A purchase the purse cannot cover, `scenes/shop_actions.py` 283 and 381 | A `refused` row with `shown=False, private=True`; nothing printed unless a quiet path prints it; the reason is built in code and says "You" | The reason is `told.say("cannot_pay", turn, ware=..., price=..., purse=...)`, the sums as that line prints them today. The row is written with `shown=True` (and still `private=True`), except on the quiet path, which already prints it. |
| An attack with nobody or nothing to attack, `scenes/world.py` 6659 | A note; no row | The note as it is, and beside it `refuse_for(actor, the same words, needed_by_rest=False, shown=False)` |
| A gift of coin refused for want of trust, `scenes/inventory_actions.py` 584 to 588 | No row | `refuse_for(actor, its words, shown=False)` beside what it prints today |
| A haggle that fails, `scenes/pastime_actions.py` 169 | "Persuasion: failure" and prose; no row | `self.failed(actor, why="no_bargain")` before its `narrate` |
| A forage for a plant that does not grow here, where nothing grows, or that finds nothing, `scenes/inventory_actions.py` 1137, 1143, 1173 | Prose only | `self.failed(actor, why="none_found")` before each `narrate` |
| A dungeon search that finds nothing, `scenes/dungeon_actions.py` 317 | Prose only | The same |
| A sale that stops to ask who buys, `scenes/shop_actions.py` 496 | The question is printed; no row | A `not_done` row for that step, as below. It is not a failure, so it is not written as one. |
| The steps left unrun when a line stops because a step was refused or did not stand, `scenes/world.py` 2755 to 2761 | Nothing | One `not_done` row, written after the loop and outside any operation: `ledger.add("not_done", steps=[their summaries], of=actor, say="NOT DONE this turn, never show them done: ...")`, as the steps the reader dropped get today |

- Each new row carries `of`. The `not_done` row is written with no operation open, so it has no `op` id; that is how
  such rows are written today.
- A line that stops because a fight began is left alone: fights are not in this step.
- **What these rows do today is small.** A `failed` row for a haggle or a forage is read by no check. They are there so
  the turn's record is whole, so `none_found` gets its line, and so doc 67's rule that every step leaves a row is
  already true. The `not_done` row is the one with an effect now: the narrator is told the unrun steps were not done.

**The guard test.** It reads the kinds of action from `engine/actions.py BY_KIND`. It holds two lists written out in
full: `COVERED`, the kinds for which it plays a hand-written case in which the step does not happen; and `OWED`, every
other kind, by name. For each covered kind it checks that a `refused`, `failed` or `not_done` row with `of` is written.
A kind in neither list fails the test, and `OWED` may only shrink. `COVERED` starts with fourteen: pick up, drop, show,
give, use, store, retrieve, buy, sell, attack, haggle, forage, search, equip. (Doc 42 asks for this test in its row 4c.)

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
number_at(words, i) -> (value, how many words) | none:
    digits:                                              "12", "250"
    number words, from RESULTS.number_words (the units one to nineteen, the tens twenty to ninety, hundred, thousand):
        <unit>                                           "seven"
        <ten> [<unit>]                                   "twenty", "twenty five", "twenty-five"
        <unit> hundred [and] [<ten> [<unit>] | <unit>]   "two hundred and fifty"
        <unit> thousand, then any of the above           "three thousand two hundred"
    "a" and "an" are not numbers.
```

### 5.3 The two checks

Each is a small class with one method, `check(candidate) -> (mode, issue)`, which is the shape the framework of section
1.6 calls. `mode` comes from `RESULTS.checks`.

```
View                                      # built once for one passage
    viewer   the character id the passage is written for
    rows     every row whose `of` is the viewer, in order, from the STEPS of this line:
             the committed ones (ws.line_ops) and the one open now, if it is a step

CoinSums(view).check(candidate):
    coin_rows = [r for r in view.rows if r has an `amount` and r.kind in (paid, received, given)]
    if not coin_rows: return (mode, "")                   # no coin moved: the gateway's own check covers that
    allowed = {r.amount for r in coin_rows} | {the total paid and given, the total received}
    wrong = [s for s in sums_stated(candidate.text) if s not in allowed]
    return (mode, "" if not wrong else
            "The game moved " + money.words of each row's amount + ". Do not state " + money.words of each wrong sum + ".")

sums_stated(text) -> [copper]:
    a MONEY PHRASE is one or more pairs of (a number, a coin's name), joined by a comma or by "and".
    Each phrase is ONE sum.   "2 silver and 50 copper" -> 250.   "two hundred and fifty copper" -> 250.
        a number: number_at.    a coin's name: gold, silver or copper, with or without a final "s".

ItemCounts(view).check(candidate):
    by_head = the rows that have a `transfer`, grouped by the LAST word of transfer.name, lower-cased
              # "wolf pelt" -> "pelt".   A row whose own name begins with a number ("three pebbles") is left out.
    wrong = []
    for head, rows in by_head:
        allowed = {r.transfer.n for r in rows} | {the sum of them}          # two rows of torches: either, or both together
        for each place the text has `head`, alone or with "s" or "es" added, as a whole word:
            n = number_at just before it, or before the other words of the name    # "two pelts", "two wolf pelts"
              | number_at just before one word and "of" before it                  # "three sprigs of yarrow"
            if n is a number and n not in allowed: wrong.append((head, n))
    return (mode, "" if not wrong else "The game's count of " + ... + ". Do not say " + ... + ".")
```

They read a quantity and its unit, or a quantity and the game's own name for a thing. They read no verb. `CoinSums`
cannot tell "she paid twelve" from "he asked twelve"; it requires only that every sum on the page is one the game moved
and told the narrator.

**Known noise, which is why they ship counting only:** "two gold rings" reads as a sum of two gold; "a pair of
bandages" and "both torches" are not read at all; a narrator's passing "worth fifty gold in the capital" is counted as
a fault.

### 5.4 Where they are called

```
_narrate_now(event, player_text):                          # scenes/world.py 4608, the branch for an ordinary event.
                                                           # A line's one passage comes through here too.
    checks = getattr(event, "checks", ())                  # as today (4642)
    NEW: view    = View(viewer=self.acting, ...)
         numbers = (CoinSums(view), ItemCounts(view))
         checks  = tuple(checks) + numbers                 # they go where the caller's checks already go (4663)
         taken   = [r for r in ledger.this_turn() if r has a say and is not told]     # for section 6: gathered
                                                           # BEFORE the request is built, which marks them told
    ... the request, fresh, show_conflict: as today ...
```

That is the whole of it. The framework runs them, counts them or sends the passage back once with every check's issue
together, minds the turn's time, and writes each decision on the model call's log row with the check's name. No new
logging, and nothing in `fresh` changes.

**Not covered:** a fight's passages, which do not come through here; and the experimental trade path, which asks the
model directly and is switched off in data `[measured: scenes/world.py 4623 to 4640; reader]`.

---

## 6. Result alone (c224)

```
in _narrate_now, after fresh and after show_conflict, both as today:
    NEW: still = [issue for c in numbers if RESULTS.checks[its name].withhold
                        for (mode, issue) in [c.check(result)] if issue]
         if still:
             self.result_alone(taken);  return

result_alone(taken):                                       # the passage is NOT shown
    viewer = self.acting
    for row in taken:
        if row has `of` and it is not the viewer:            continue      # another character's
        if row has `visible_to` and the viewer is not in it: continue
        if row is of a protected kind and its own operation has results:   continue      # already on the page
        if row has no facts:                                 continue      # nothing to fill a line from
        print its plain line, once, as the stand-in does (failures.stood_lines)
    self._wrote_turn = True                                # so the room does not add a line as if nothing was told
    turnlog.rewrite("narrate", ["stated a count or a sum the game did not"], "stand_in", "result alone")
    # Nothing is remembered as narration, and nothing the passage named is adopted into the place.
    # The rows stay marked told: they were marked when the request was built.
```

- **It adds no new ending.** The turn's log already records a passage withheld for a conflict as "stand_in" with its
  cause (section 1.6), and the operation is recorded as shown, because its lines were. This uses the same words. The
  counting tool gains one heading, so these are counted apart from "lock or item outcome".
- **The lines the player needs are already on the page:** section 3 put them before the passage.
- **When the passage could not be sent back** (no try left, or no time), the first answer still has the fault, and the
  ending is result alone.
- **The model down for the first passage:** today's stand-in, with the change of section 3.4.
- **`show_conflict` is left as it is.**

**Counted before it cuts.** A check at `count` never sends back and never withholds. Doc 42's bar is kept: a check that
catches more wrongly than rightly is taken out; and the share of turns ending with no prose is one you name.

---

## 7. Cases walked through

### 7.1 "I buy a torch." The engine takes 12 copper. The draft says "She counts out fifteen copper."

```
step:      rows paid(12), gained(torch).  The handler declares "Paid <12 copper, in coin signs> for torch. Purse: ..."
           ensure_result: the step has a result. Nothing is added.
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
step 1:  row gained(iron dagger). The handler declares nothing.
         at the end of the step: ensure_result prints "Now in the pack: iron dagger." as a declared result.
         release shows it at step 1's commit, though it sits behind the line's marker.
step 2:  this operation began with the line's marker. The handler writes the `given` row and declares
         "Gave iron dagger to Mara.", then begins the talk, which calls flush.
         flush: something is waiting to be told. ensure_result: the step has a result. The declared line is put back
         before the passage. Then the passage is told, and Mara's reply follows.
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
step 2:  refused, shown: "Not bought: lantern costs <40 copper>. Purse: <14 copper>". Marked as the step's result.
         It halts the line. release shows it at this step's commit, ahead of the passage.
step 3:  not run.  NEW: after the loop, a not_done row names it; the narrator is told it was not done.
page:    the look's first lines | "Not bought: ..." | THE PASSAGE (the look; not the leaving) | ...
```

### 7.6 The model is down when the passage is asked for

```
the passage's operation does not commit -> today's stand-in
NEW: a row whose step declared a result is not printed again
```

### 7.7 "I attack the wolf."

```
the step starts a fight: it holds the fight's opening marker and its pane.  plain_step is no.
Nothing here touches it. The page reads as it does today.
```

### 7.8 A second character

```
Aldric's step is refused:  the row's of = Aldric; the note is printed inside Aldric's operation and marked its result
the checks for Nell's passage read rows whose `of` is Nell
result alone for Nell prints no row that is Aldric's
```

---

## 8. How to build it

**Nothing is built until you say so, and until section 10 is answered.** Each feature is one commit, its test written
first and run narrow; the full suite before each commit.

**The recordings.** They compare rows, requests and the whole save exactly `[reader: tools/rerun.py 443, 448]`. c221
adds lines to what operations show and changes how some are printed; c222 adds rows; c223 changes three sentences the
narrator is sent. Each makes recordings differ on purpose. For each feature the builder replays every recording first
and checks that **only** what the feature names differs, then re-stamps by the `rebless` skill and says so in the
commit.

### c221. A step declares its result, and it is shown before the passage

| File | Change |
|---|---|
| `data/rules/results.yaml` (new) | `protected` |
| `engine/results.py` (new) | Loads the file. A startup check: every protected kind is a declared kind of row. |
| `data/rules/told.yaml` | The eleven kinds of section 2.3, read by you first |
| `ui/console.py` | `action_result` gains `small`, and adds its call to `op.results` |
| `engine/operation.py` | `Operation.results`, in memory; `mark_result` |
| `scenes/world.py` | `plain_step`, `ensure_result` and its two calls; the branch in `release`; the change in `flush`; `refuse_for` marks its note; `stood_standin` (section 3.4) |
| The handlers of section 3.1's table | Each result line through `action_result` |
| `tools/sim/page_order_722_test.py` | The wording of its check on a later step's refusal. No check's result changes. |
| `tools/sim/result_first_c221_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | An item picked up from the ground shows "Now in the pack: ..." before its passage |
| 2 | For each handler of section 3.1's table, played to its result: exactly one result line, the handler's own, and no second line beside it. It looks on the page as it looked before. |
| 3 | A purchase of plural goods ("2 knives") shows one line |
| 4 | A line of two steps, the second a purchase: its "Paid ..." line is before the line's one passage |
| 5 | A line of two steps, the second a gift: "Gave ..." is before the passage the gift's talk tells |
| 6 | A later step refused with a shown reason: the reason is before the passage |
| 7 | A line of two steps that declare no result reads exactly as today |
| 8 | A step that raises shows no line |
| 9 | A step that starts a fight, a fight's round and win, and one of the world's own operations read exactly as today |
| 10 | A `failed` row whose reason has no line gets none |
| 11 | A passage that cannot be written: the stand-in does not repeat a result already shown |
| 12 | `op.result_note` is what it was for every handler: only the ones that set it before set it now |
| 13 | A second character's step: the result is in that character's operation |

Builder: `complex-builder` (it touches the turn and what is shown).

### c222. A step that does not happen always leaves a row

| File | Change |
|---|---|
| `data/rules/told.yaml` | `cannot_pay`, which does not say "you"; you read it first |
| `scenes/shop_actions.py`, `scenes/world.py`, `scenes/pastime_actions.py`, `scenes/inventory_actions.py`, `scenes/dungeon_actions.py` | The eight changes of section 4 |
| `tools/sim/no_silence_c222_test.py` (new) | Each of the eight: its row with `of`; for a line that stops, the narrator's request holds "NOT DONE" for the unrun steps; a line that stops because a fight began writes no such row; the same for a second character's step |
| `tools/sim/every_kind_c222_test.py` (new) | The guard test of section 4, with both lists written out |

Builder: `builder`.

### c223. The narrator is told the sums; a passage is held to counts and sums

| File | Change |
|---|---|
| `scenes/shop_actions.py` | The three sentences of section 5.1 |
| `engine/number_checks.py` (new) | `View`, `number_at`, `sums_stated`, `CoinSums`, `ItemCounts` |
| `data/rules/results.yaml`, `engine/results.py` | `checks`, `number_words` in full; the startup check that every mode and every check named is known |
| `scenes/world.py` | `_narrate_now` (section 5.4) |
| `tools/sim/numbers_held_c223_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | Reading numbers: "12", "twelve", "twenty-five", "two hundred and fifty" |
| 2 | Sums: 12 paid; "12 copper" and "twelve copper" are clean; "fifteen copper" is an issue; "2 silver and 50 copper" and "two hundred and fifty copper" are each read as 250; a sum equal to the purse is NOT excused |
| 3 | With no coin row this turn the sums check says nothing |
| 4 | Counts: three wolf pelts sold; "two pelts" and "two wolf pelts" are issues; "a pelt", "the pelts" and "two torches" are not; two sprigs of yarrow gathered, "three sprigs of yarrow" is an issue |
| 5 | Two rows that share a name: either count, and their total, are clean (case 7.4) |
| 6 | A keepsake named "three pebbles": "three pebbles" in the passage is clean |
| 7 | A gift told from inside its own step: the open step's `given` row is among the rows checked |
| 8 | At `off` a check is skipped; at `count` its issue is logged on the model call's row and nothing is sent back; at `retry` both checks' issues go back in ONE message with any other caller's check |
| 9 | The checks for one character read no row of another's, and none of the world's own operations |
| 10 | The narrator's request for a purchase and for a sale holds the sum as `money.words` writes it |

Builder: `complex-builder`.

### c224. Result alone

| File | Change |
|---|---|
| `scenes/world.py` | `result_alone`; `_narrate_now` calls it |
| `tools/turn_counts.py` | One heading for "a count or a sum", beside its others |
| `tools/sim/result_alone_c224_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A check with withhold on, the second answer still wrong: no passage; the engine's lines are all that is shown; the turn's log says "stand_in", cause "result alone" |
| 2 | The same when the passage was told from inside a step |
| 3 | The second answer is clean: it is shown |
| 4 | The passage could not be sent back: result alone |
| 5 | A line of two steps, one with a declared result and one without, its passage withheld: the first's line stands; the other step's row gets its plain line once; a row with no facts prints nothing |
| 6 | A row is not told twice: after result alone its `say` is not handed to a later passage |
| 7 | A withheld passage is not remembered as narration, nothing it named becomes a part of the place, and the room adds no line of its own |
| 8 | A row that is another character's, or marked for another alone, is not printed |
| 9 | The cases `show_conflict` handles end as they did |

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
- **The dagger and the fleece.** This step would not have caught the dagger: it was in a fight. It catches the fleece
  only together with step 1, which gives the refusal a row, and through the check that exists today.
- **A thing no row names.** If a passage invents a gain the engine never considered, the number checks have nothing to
  hold it to.
- **The checks are noisy** in the ways section 5.3 lists. They may never be good enough to cut on.
- **A handler the sweep missed** prints its line as before and is also given a fallback. The test plays the ones the
  survey found. A second line beside a handler's own is the sign of one that was missed.
- **A refusal whose handler chose not to show it** still shows nothing.
- **A failed haggle, forage or search holds no passage.**
- **The checks that read verbs** stay as they are, with the power they have today. Your question 3.
- **The gateway's loop** still sends a passage back one fault at a time; `fresh` may then rewrite it again.
- **The experimental trade path** is not covered. It is switched off.
- **After a crash,** the reload shows an operation's lines in the order they were printed, not the order of the page,
  and may print a plain line for a row whose result it also shows.
- **A line that stops because a fight began** leaves its unrun steps without a row.

---

## 10. Yours to decide

| | The decision | What I recommend, and why |
|---|---|---|
| 1 | **Is this built on the trial branch, or does result first stay in doc 42's order on the main line?** There it is phase 2, behind phase 1's gate, the first-hour and Maren steps, and card session 1. | The trial branch, after step 1, since it leans on rows the main line does not have. Doc 42's rows are then marked as met from here when it is ported. It is your plan to change. |
| 2 | **In a line of several steps, may the result of a later step come before the line's one passage?** Today it comes after, by f722. | **Decided 2026-12-02: yes.** It applies to a declared result, and to nothing else a step prints. |
| 3 | **The checks that read verbs.** Your limit for this work is no word list deciding meaning. On this branch such a check already takes a passage off the page, and doc 42's exact checks include "told dead" and "told gained". | Leave what exists as it is. Give no new check that power unless it reads only numbers and names. A trained check of the passage (doc 67) is the way to read verbs. |
| 4 | **Number words and coin names in a list in data.** | Allow it. It reads a quantity, not a meaning. |
| 5 | **The narrator is told the sum of a purchase or a sale.** Three sentences change. | Yes. Today it has to make one up. |
| 6 | **The new lines** of section 2.3, and `cannot_pay`. | You read them first. |
| 7 | **The share of turns that may end with no prose.** | Named by you after the paired run, before any check is raised. |

---

## 11. What changed from doc 42's rows 4b to 4d, and why

| Doc 42 | Here | Why |
|---|---|---|
| A protected step's line is "printed before the step asks for its passage"; handlers that print after are moved | A handler declares its result with the call the code already has for that; a step that declared none is given one; a declared result is shown ahead of the passage | A declared result can be put first wherever it was printed, and it reaches the later steps of a line, which moving a handler's print would not |
| Each new kind of row needs a result line | A told line for each protected kind, used only for a step that declared nothing | Most handlers already print a good line |
| One fact pass in the gateway, every check in it | Two new checks written for the framework the gateway already has for a caller's checks | It already counts, sends back once with every issue together, and minds the time |
| Exact checks: sums, counts, a creature told dead, an item told gained or lost, a refused step told as done | New checks read numbers only: sums and counts | Your limit on word lists; and doc 42 says of itself that its verb checks aim worst |
| The passage is held to sums | And the narrator is first told the sum | It was not being told |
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

**It is my own design, in its fourth draft, and it has not converged.** Three rounds of readers, each with the code open
and none of the project's other writing, found the following.

| Round | Could it be built? | What they found that I had not seen |
|---|---|---|
| 1, on the first draft | c222 mostly; **c221, c223, c224 no** | A later step's lines already wait behind the line's passage; a fight writes rows; the narrator is never told the sum |
| 2, on the second | c222 yes, c224 barely; **c221, c223 no** | Some steps tell the passage from inside themselves; a fight can begin inside a step; refusal reasons not written for a player |
| 3, on the third: one reader for building, one for quality | c222 barely, c224 once the others are mended; **c221, c223 no**. Quality: c221 and c223 "rethink"; the other two "needs work" | The code already has a call for declaring a step's result and a framework for a caller's checks on a passage, and I was building a second of each; my test of whether a line "named" a row was matching words; two rows sharing a name gave false faults |

**What that says.**

- **The third round changed the design, not only its details.** c221 and c223 are now built on what the code already
  has. I think that is the largest improvement of the three rounds, and it came from asking a reader about quality and
  not only about whether it could be built.
- **Two features have failed every round, each time for a new reason.** Each reason was a fact about the code that
  neither my survey nor the readers before had reached. The corrections above answer the third round. Nobody has read
  them, and on this record a fourth reader would find a fifth set.
- **The readers' own facts are not always right either:** about one claim in five that a reader checked in my text was
  wrong, and readers have disagreed with each other on a line number or a function's name.
- **What I think follows:** these should not be judged on paper again. Each feature should be handed to a builder as a
  brief, with its test written first against the real code, where a wrong fact fails in minutes and not in a reader's
  report. c222 is the one to start with: it is small, it needs nothing from the others, and two rounds judged it
  buildable. That is a recommendation; nothing is started.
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
is off, count or retry; withhold is on only where the mode is retry. The engine's lines for a step that declared no
result live in `data/rules/told.yaml` (section 2.3), under that file's own check.
