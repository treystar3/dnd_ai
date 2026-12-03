# 72. The engine plan

**What this is.** One plan for the engine's rewrite. It ties together the direction (doc 67), the map of what exists
(doc 70) and the survey of the two trees (doc 71). Its section 3 is written to be built from: signatures, the data
each part keeps, the existing function each one calls, and the tests that hold it.

**Status.** A proposal, in its second draft, written on 2026-12-03 at the owner's request. Nothing in it is approved,
built or measured. It changes no code. Its first draft had a fact check; this draft's is in section 12. No fresh
reader has read it.

**Where it stands among the others.** Doc 67 says what a player should be able to do. Doc 70 is the evidence: what
the code holds, part by part. Doc 71 is the evidence about the two trees. **This is the plan.** Where it differs from
the plan sections of doc 70, this stands.

---

## 0. Read this first

### 0.1 The plan on one page `[mine]`

1. **The engine is not replaced. Seven commitments are added to it,** and the handlers are moved onto them one kind
   of action at a time.
2. **None of the seven is new machinery.** Each grows from something the code already does in one corner (section 2).
3. **Each is held in place by a fence:** a test that names the one module allowed to write, or a count that may only
   fall. The project already fences a fight this way.
4. **The first builds change almost nothing a player sees.** They add the functions beside the old code, give rows
   the facts they lack, and set the fences at today's counts. One thing shows, in three places (3.3): when a
   passage cannot be written, the plain line that stands in for it names what was gained ("You now have healing
   draught in your pack.") where today it is a line such as "You manage it." Every other difference comes when a
   kind is moved, and is listed and ruled on before that kind moves.
5. **The trial branch is where it stands,** if the owner accepts the 45 Codex features that run for every player
   (doc 71). The 50 that are off or tools-only come out first.
6. **The work is smaller than the files suggest.** The 41 handlers' own bodies are about 2,000 lines over eleven
   files.

### 0.2 What can be built from this document, and what cannot

Doc 67 tried to be the design and the build plan for a whole engine in one document, and no reader could build from
it. This one draws a line.

| Part | In this document | Can a builder start from it? |
|---|---|---|
| Stage 0: the 50 features that leave | The procedure and the order (section 6) | Yes for the procedure. Each removal's list of lines is made by search when it is built. |
| Stage 2: the commitments, built once | Builds B1 to B4 and the fences, in pseudocode (section 3) | **Yes.** |
| The first kind moved: `drop` | Build B5: today's code step by step, the code after, every difference found so far named (3.6) | **Yes.** |
| The next three kinds: pick up, store, retrieve | What is particular to each (3.7) | With a touch list made first. |
| The view of lasting facts | A read-only tool (3.8) | Yes, for the tool. |
| Stages 3 to 6: the other 37 kinds, holds, the one reader, the party's round | An outline (section 7) | **No.** Each needs a design of its own. |

Each "yes" is my judgment. No fresh reader has tried to build from this draft (section 12).

### 0.3 How to read the pseudocode

- It is not any one language. `x = f(y)` gives a name to a result; indented lines belong to the line above them.
- `# today:` at the end of a line names the existing function that does this, with its file. Appendix B gives the
  line of each. A builder calls that function and does not write a second one.
- `NEW` marks something that does not exist yet.
- `ws` is the scene object every handler already has. `actor` is the acting character's id, `ws.acting` today. Every
  new function takes `actor` and reads that character through `ws.player_of(actor)`. None reads `ws.player`.
- A **row** is one entry of the turn's record, a dict, written by `ledger.add`. Its **facts** are a small dict of
  labels (`what`, `who`, `amount`), never ids.
- A **held** line is a line an operation keeps until it commits, then shows.

### 0.4 How claims are marked

- `[checked]` read or counted by me on 2026-12-03 in the trial branch, `codex/trial-62`. Appendix B lists the lines.
- `[counted: KINDS]` from the script whose output is `docs/design/72_engine_plan/KINDS.md`.
- `[read: S03]`, `[read: T4]` read by the survey of that name in doc 70's or doc 71's folder.
- `[owner]` the owner's words or decision, with its date. `[mine]` my judgment.

---

## 1. What the engine is for, and the test of this plan

**The aim, in the owner's words.**
- "It shouldn't be that anything is possible but that the game responds and feels alive" `[owner, 2026-12-01]`.
- "I want this iteration to require more tweaks and refinement not a full rewrite" `[owner, 2026-12-03]`.
- Several players in one game later; everything built now compatible with it `[owner, 2026-12-02]`.

**The limits.** The engine decides every number and every change of state. The model is Gemma 4 12B on the player's
own card, 60 seconds of model time for the longest turn. No regex or word list decides meaning. No patch for a single
scenario.

**The test `[mine]`.** Three later changes are certain to come. When the plan is done each must be a tweak.

| A later change | What it must cost |
|---|---|
| A new kind of action | One row in the table of kinds and one rule of three parts. No other handler is opened. |
| A new store for things, or a new kind of lasting fact | One branch in `reach`, and one row in the mover's table. No handler is opened. |
| A different reader of the typed line | A new `read()`. No rule is opened, because a rule receives references, not words. |

---

## 2. The seven commitments, in brief

Section 3 builds the first four. This table is the whole set.

| | The commitment | What it grows from | How it is held in place |
|---|---|---|---|
| 1 | **A step is bound before it runs.** Every name in it becomes a reference the engine holds. | `prepare_step`, run before each operation and outside it, under the write fence `[checked]` | A moved handler that calls a finder fails a test |
| 2 | **One list of what a character can reach, and one resolver.** | Two lists built today: the reader's request and an improvised act's targets `[checked]` | A count of finder calls that may only fall (56 today) |
| 3 | **One mover.** Only it changes who holds a thing, and it writes the row. | `purse.move` for coin; `to_pack` into a pack; `move_lots` `[checked]` | A write-path rule, as `tools/purity.py` has for a fight's effects `[checked]` |
| 4 | **A result is declared.** One call writes the row and holds the engine's line ahead of the prose. | `ledger.add`; `console.action_result` (c138); the stood lines of `failures.yaml` `[checked]` | Notes and ledger lines printed inside a moved handler: none |
| 5 | **One view of what holds on a person or thing.** | The registry of entities; a fight's effect rows `[read: S04]` | Holds outside a fight written by two functions only |
| 6 | **A rule in three parts:** bind, ask, apply. | `prepare_step`, `engine/asked.py`, `on_<kind>` `[checked]` | The fences of rows 1 and 4 |
| 7 | **The acting character's id throughout.** | The actor context; `ws.player_of` `[read: S07]` | `actor_632_test`, which pins the count of `self.player` |

**The two lists of commitment 2 `[checked]`.** They cover different things, which is why neither can serve alone.

| | The reader of the typed line (`world_prompts.interpret_request`) | An improvised act (`targets.targets_for`) |
|---|---|---|
| People here | yes, by id | yes, by code |
| Places and ways out | places, by id | roads, by code |
| Pack, key items, things on the ground, the item box | by name only; the pack and the box only when the words are about them or the list is short | the pack as words (its first twelve) with **no code**, so no change can land on a pack item |
| Wares, abilities, recipes, the board | wares and abilities with an id, the board by number, recipes by name | abilities as words, **no code** |
| Loose things lying here | by name only, and only those the place's marks do not already tell | yes, by code |
| Things in a hand | **no** (two trial readers show them) | yes, by code |
| Parts of the place | some, listed among the places | yes, by code |
| Situations and their parts | **no** | yes, by code |

---

## 3. The build, part by part

### 3.1 Ground rules for every build

1. **No switch.** A build replaces what it changes in the same feature.
2. **No wording changes unless listed.** A line a handler prints today is kept word for word. Appendix A lists the
   three new lines, for the owner to read first.
3. **Every new function takes the character's id, in a parameter named `actor_id`** (the pseudocode below writes
   `actor`, and predates this). That name puts the function under `acting_character_630_test`, which fails any
   function with such a parameter that reads the scene's own player. Its test stands a second character beside the
   first with `simlib.stood_beside` and checks the first is untouched `[read: doc 72a, R1]`.
4. **Tests first, each named by the fault it catches** (the tables in 3.2 to 3.6).
5. **Rows change shape here** (they gain `of` and `facts`). The kept recordings compare rows whole, so they are
   re-stamped in the build that changes a row, and only after the builder has shown that nothing but the named
   fields differs. A build that adds or edits a file under `data/` (B2: `results.yaml`; B3: `moves.yaml`,
   `told.yaml`) also moves the key the recordings and the fight fixtures are stamped with
   (`storage/statehash.py`), so they are re-stamped last in that build `[read: FC_Q4]`.
6. **Feature numbers are assigned when a build starts,** in the way `AGENTS.md` says. None is reserved here.

### 3.2 Build B1: one way to reduce a word, one list, one resolver

**B1 now has its own document, doc 72a, and where the two differ doc 72a stands.** It was cut out so that one
build could be checked and frozen while this plan still moves. It differs from the text below in its word rules
(what `stem` and `words` drop), in what counts as a thing's own name, in what `resolve` takes and returns
(`whole_words`, true when the reader named no thing), and in the count the fence starts from (57). Each change came
from running the rule against the game's own 190 item names, and doc 72a gives the case that showed it. Its lists,
counts and worked cases are a script's output, not typed by hand. The comparison tool described below is not part
of B1: doc 72a, section 5, says what it needs, and it is made in the first build that moves a handler (3.6).

New module `engine/holding.py`. Nothing calls it yet, so no behaviour changes.

```
SMALL = {"the","a","an","of","some","my","that","this","it","up","pick","take","grab","lift","and","to","from",
         "leave"}
                                              # today: objects._STOP, engine/objects.py, and one added: "leave".
                                              # The verbs are there because a handler passes the whole typed line
                                              # when the reader named no thing.

stem(w) -> str                                # today's inventory._stem, with two rules added
    r = inventory._stem(w)                    # "torches" -> "torch", "leaves" -> "leaf", "sacks" -> "sack"
    if len(r) >= 4 and r ends in "ve":  r = r without its last two letters, then "f"    # NEW: "glove" -> "glof"
    else if len(r) >= 4 and r ends in "fe":  r = r without its last letter              # NEW: "knife" -> "knif"
    return r                                  # so "glove" and "gloves", "knife" and "knives" reduce alike, which
                                              # they do not today. A reduced word is a key. It is never shown.

words(text) -> set of str                     # NEW. The one way a name or a phrase is reduced.
    low = lower(text) with "_" and "-" turned to spaces
    return { stem(w) for w in every run of letters in low  if w not in SMALL }

Ref                                           # NEW. One thing a character holds or can reach.
    store    "hand" | "pack" | "worn" | "key" | "box" | "ground" | "lying"
    id       the thing's own id in that store: Item.uid, KeyItem.id, or Entity.ref
    name     its name without a count
    extra    other words it answers to (an item's good, material and base name), or "". A loose thing's own
             description is not among them (3.6, row 13).
    n        how many: an item's quantity; 1 for anything else
    thing    the record itself, as loaded

reach(ws, actor, among) -> list of Ref        # NEW. In the order of `among`. Reads only.
    player = ws.player_of(actor);  c = player.character
    out = []
    for store in among:
        if store == "hand":   out += [ Ref("hand", e.ref, e.name, "", 1, e)  for e in objects.carried(ws.store, actor) ]
        if store == "pack":   out += [ item_ref("pack", it)  for it in c.inventory ]
        if store == "worn":   out += [ item_ref("worn", it)  for it in c.equipment.values() ]
        if store == "key":    out += [ Ref("key", k.id, k.name, "", 1, k)  for k in c.key_items ]
        if store == "box":    out += [ item_ref("box", it)  for it in (player.stash if ws.can_store() else []) ]
        if store == "ground": out += [ item_ref("ground", it)
                                       for it in inv.ground_items(ws.store.load_place(player.location), ws.minutes) ]
        if store == "lying":  out += [ Ref("lying", e.ref, e.name, "", 1, e)
                                       for e in objects.here(ws.store, player.location, ws.minutes) ]
                                              # the list take_object reads today. It holds things a handler
                                              # refuses in words (3.7), so nothing is hidden here.
    return out
item_ref(store, it) = Ref(store, it.uid, items.display_name(it),
                          it.good + " " + it.material + " " + items.base_of(it).name, it.quantity, it)
                                              # the same four texts inventory.find reads today

resolve(refs, phrase) -> Found(ref, also)     # NEW. `ref` is none when nothing is meant.
    asked = words(phrase)
    best_ref = none;  best_rank = none;  also = []
    for r in refs, in order:
        own  = words(r.name)
        more = own | words(r.extra)
        shared = { w in asked : w is in more, or (len(w) >= 3 and w is inside a word of more) }
                                              # inventory.find counts any asked word found inside the item's text,
                                              # so "axe" finds a battleaxe. The three-letter floor is new: today a
                                              # stray "i" in the typed line counts as inside "iron".
        if shared is empty: continue
        full = own is not empty and own <= asked        # the phrase says every word of the thing's name
        rank = (1 if full else 0,  size(own) if full else 0,  size(shared))
        if best_rank is none or rank > best_rank:   best_ref = r;  best_rank = rank;  also = []
        else if rank == best_rank:                  also.append(r)      # an earlier store keeps the place
    return Found(best_ref, also)
```

**What the rule does, on the cases that broke earlier designs.** Both columns were worked by hand by the fact check.

| Held | Typed | Today `[checked]` | `resolve` | |
|---|---|---|---|---|
| A rope ladder in hand, rope in the pack | "the rope ladder" | The ladder (`carried_named`) | The ladder: its whole name is said, and it is the longer name | same |
| The same | "the rope" | The ladder: `carried_named` accepts any thing in hand whose name holds the words said | The rope: its whole name is said; the ladder's is not | **differs** |
| A torch in the pack | "torches" | Nothing: `inventory.find` strips only trailing "s" | The torch | **differs** |
| An iron sword in the pack | "my old sword" | The sword, on one shared word | The sword, on one shared word | same |
| A torch in the pack; the reader named no thing | the whole line "I drop the torch by the door" | The torch | The torch | same |

Each "differs" is a change a player would see, so none is taken on my word. The tool below lists them all, and each
is ruled a fix or a fault before any handler calls `resolve`. Section 3.6 lists eight for one kind alone.

**The tool.** `tools/resolve_compare.py`, read-only. It builds a character from each kept recording and from a
fixture with the cases above, and for every item name and every typed `item` in `data/replay/interp_cases.yaml` (307
cases, in which 72 steps name a thing) it asks the old finders and `resolve` and prints each pair that differs.

**Tests, each named by the fault it catches.** "A second character" is one stood beside the scene's own with
`simlib.stood_beside`, which puts a second record behind `ws.player_of` (doc 72a, section 6).

| Test | The fault it catches |
|---|---|
| A plural finds its thing ("torches", "leaves", "sacks", "boxes") | Two word rules that disagree (round 4, c223) |
| "glove" finds gloves and "knife" finds knives, both ways | The same, for words in -ve and -fe, which today's rule gets wrong |
| The fuller name wins over the shorter when both are said | The pack's rope taken for the rope ladder (c218) |
| A phrase that says a shorter name whole does not pick the longer | The reverse of it: the ladder dropped for "the rope" |
| "pick up the stone" does not match a pickaxe | A verb in the typed line read as part of a name |
| "axe" finds a battleaxe and "bow" a crossbow; a stray "i" finds nothing | The floor on words inside a name set too high, or left out |
| The same phrase resolves the same for a second character, from that character's own things | State read from the one player |
| `reach` writes nothing: the save's digest is equal before and after | A list that tidies as it reads |

**Gaps the fact check found, left open on purpose `[read: FC_Q3]`.** No rule is added for a case nobody has shown in
the game's own names. The tool decides.

- Plurals the rule still gets wrong: "potatoes" against "potato", "berries" against "berry", "staves" against
  "staff". None of the game's goods has such a name today.
- A word of three letters that sits inside a longer word still counts when nothing ranks higher: "one" inside
  "stone", "her" inside "leather".
- A possessive leaves a stray "s" ("the miller's boy" gives miller, s, boy). It matches nothing by itself, except
  a name that also holds a possessive: there the "s" is a shared word.

### 3.3 Build B2: a result is declared

New module `engine/results.py`. It is called by B3. No handler calls it yet.

```
PROTECTED = the kinds listed under `protected` in data/rules/results.yaml      # NEW file
            # gained, carried, left, given, stored, paid, received, refused, failed
            # Read by the tests below, and later by the checks on a passage (doc 69's counts and sums).

result(kind, facts, *, of, line="", **fields) -> row                           # NEW
    row = ledger.add(kind, facts, of=of, **fields)        # today: engine/ledger.py. It stamps the open operation.
    show_first(line)                                      # the caller made the words; "" means no line
    return row

show_first(text)                                                               # NEW
    if not text: return
    op = operation.current()
    before = len(op.held) if op else 0
    console.ledger(text)                                  # today: ui/console.py. Inside an operation it is held.
    if op is none or len(op.held) == before: return       # not held: it has been printed, as today
    call = op.held.pop();  said = op.lines.pop()          # the entry `hold` has just added to each list
    m = index of the first entry of op.held whose name is "marker", or none
    if m is none:
        op.held.append(call);  op.lines.append(said);  return
    op.held.insert(m, call)
    op.lines.insert(count of the entries of op.held[:m] that put a line in op.lines, said)
            # every held entry puts one there, except those named "waited", "combat_state" and "combat_panel"
```

**Why the line is placed and not just printed `[checked]`.** An operation holds what it says and shows it when it
commits (`hold`, `release` in `scenes/world.py`). A marker in the held list is where a passage will be told, and
what is held after a marker waits behind that passage. A later step of a line of several steps begins with such a
marker (`owe_place`), so everything it says would follow the line's one passage. The owner decided on 2026-12-02 that
an engine line naming a protected row comes before that passage. Placing the line before the first marker does it:
`release` shows what stands before the first marker at once.

`op.lines` is a second list of the same lines as plain text, saved in the page's own record beside the calls. Round
4's readers found the first design of this left it in the old order. Two cautions from the fact check: a marker and a
`waited` entry are added to `op.held` directly and put no line in `op.lines`, which is why the count above skips
`waited`; and the code that tells a line's passage already leaves the two lists in different orders in one case.
This build keeps its own line in step and does not mend that.

**Rows gain what they lack.** The stand-in the game shows when a passage cannot be written is made from rows that
carry `facts` (`stood_standin`, `failures.stood_lines`) `[checked]`. 45 of the 62 calls that write a row give it none.
B2 adds them to the most used one. `put_in_pack` is today's `to_pack` moved into `engine/holding.py`, taking the
scene and the actor where the method read `self`. `Stowed`, the small record it returns, moves with it and is
imported back into `scenes/inventory_actions.py`, where it is defined today:

```
put_in_pack(ws, actor, item, why="") -> (Stowed, rows)                         # NEW
    player = ws.player_of(actor);  pack = player.character.inventory
    credited = {} if the open operation has a `purchase_rule` else none        # as today (c182)
    leftover = inv.add(pack, item, ws.pack_slots(), credited=credited)
    if leftover is none:                          kept = item
    else if leftover.quantity < item.quantity:    kept = item with quantity item.quantity - leftover.quantity
    else:                                         kept = none
    fields = {}
    if credited:
        kept = item with uid = the first key of credited, quantity = the sum of credited's values
        fields = {lots: the keys of credited, quantities: credited}
    rows = []
    if kept is not none:
        row = result("gained", {"what": inv.label(kept)}, of=actor, item=kept.uid, **fields,
                     say = inv.label(kept) + " is in the player's pack now.")
        operation.transfer(actor, "in", inv.label(kept), row)
        rows.append(row)
    if leftover:
        state = ws.store.load_place(player.location)
        inv.leave_on_ground(state, leftover, ws.minutes)
        ws.store.save_place(state)
        console.note("No room in your pack, so you leave " + inv.label(leftover) + " on the ground here.")
        rows.append(result("left", {"what": inv.label(leftover)}, of=actor, item=leftover.uid,
                           say = inv.label(leftover) + " is LEFT LYING here: there was no room in the player's "
                                 "pack. Never show it taken, pocketed or carried."))
        operation.transfer(actor, "left", inv.label(leftover))
    return (Stowed(kept, leftover, tuple(credited or ())), rows)

to_pack(self, item, why="")                   # today's method on the scene, kept for its callers
    stowed, rows = holding.put_in_pack(self, self.acting, item, why)
    return stowed
```

Every word and every call is today's; what is added is `facts`, `of`, and the list of rows returned. No line is shown
by `put_in_pack`. Its 28 call sites print or narrate their own today, and each keeps doing so until its kind is
moved. What changes is that a gain has `facts` and `of`, so the stand-in can state it and a second character's gain
is told apart.

**Who reads these rows, and what changes for each `[read: R1]`.** The survey `R1.md` searched for every reader of a
row outside `tools/`. For a `gained` or `left` row from `to_pack` that gains `facts` and `of`:

| Reader | When it runs | What changes |
|---|---|---|
| `stood_standin` and `line_standin` (`scenes/world.py`) | A passage could not be written | **A player sees it.** Today a gain has no facts, so the stand-in says one of six plain lines, such as "You manage it." After, it says one of the six lines of `stood.gained`, such as "You now have {what} in your pack.", and for what did not fit one of the six of `stood.left` |
| `recover_unshown` (`scenes/world.py`) | A save is loaded after the game closed before a telling was shown | Today nothing is shown for a gain. After, the same lines |
| `receipt_with_rows` (`scenes/trade_narration.py`) | A purchase's written draft failed | The purchase's own rows stay silent, matched by `Stowed.stock_ids`. A gain in the same turn that is not the purchase's gets its line |
| `name_finds` (`scenes/combat_scene.py`) | A won fight renames what was found | **It changes with this build.** It rewrites the `say` of a `gained` row to the new name and would leave `facts.what` with the old one. One line: set `facts.what` wherever it sets `say`. A `left` row of the same find keeps the old name in its `say` today and will keep it in both: a fault of today's, left alone |
| The kept recordings (`engine/recording.py`, `tools/rerun.py`) | Replay | Rows are compared whole. Two recordings hold a `gained` row (`stub_fight`, `stub_short`) and are re-stamped (ground rule 5) |
| The reader's recent turns (`engine/interpreter_context.py`), the narrator's prompt (`ledger.told`), a person's reply (`ledger.decided`) | Every turn | Nothing. They read `say`, which is unchanged, and a row with no `of` already counts as the actor's |
| `compound_turn`, `custody_return`, `purchase_writes`, `outcome_prose`, `act.earlier`, the purse's flows | Their own cases | Nothing. `compound_turn` reads `of` on a `gained` row only for a return step, whose rows are `custody_return`'s own. None of the others reads `facts` or `of` on these rows |

Three things are left open. The builder traces the first before the build is called done. The other two are
matters of words, the owner's, and wanted before this build (section 9).

- `line_standin` returns nothing today when a step of the line failed and no untold row has facts, and leaves the
  telling to the line that says a line was done in part. With facts on a gain it will return a plain line as well.
  Whether the page then says the gain twice was not traced.
- `stood.left` has one set of six lines for two different facts: a thing set down by choice, and a thing that did
  not fit. "You set down {what}." and "You don't take {what}." are both among them. After this build one of them
  can be said of loot that never went into the pack.
- The fact a line is filled with is the label the pack shows: no article, and " x3" for a stack. So the page will
  say "You now have healing draught in your pack." and "You've got torch x3." `[read: FC_Q4]`. The lines were
  written for a name with its article: the startup check fills them with "a bundle of herbs".

Four other writers of these kinds do not go through `to_pack` and are untouched: camp loot
(`scenes/road_actions.py`), `engine/markers.py`, `engine/physical_placement.py` and `scenes/custody_return.py`.

**Tests.**

| Test | The fault it catches |
|---|---|
| A step of a several-step line that calls `result` with a line: the line is shown before the line's passage | The engine's line told after the prose (doc 69, c221) |
| The same: `op.lines` and `op.held` hold the line at the same place | A second list left in the old order (round 4) |
| The same, with a `waited` entry held before the marker | The count into `op.lines` off by one |
| A step that narrates first and then calls `result`: the line still comes first | Order depending on which the handler called first |
| `result` with no operation open prints the line at once; with an empty line it prints nothing | A crash, or a blank line, where no operation holds output |
| After any call of `to_pack`, the `gained` row has `facts.what` and `of` | A gain the stand-in cannot state (round 4, c224) |
| A full pack: the kept part has a `gained` row, the rest a `left` row, both with facts | The overflow told as taken |
| A second character's gain is stamped `of` that character | One player's row told to another |
| A gain on a turn whose passage cannot be written: the stand-in names it, and names it once. The test prints the sentence, for the owner to read | A gain the stand-in still passes over, or says twice (`line_standin`) |
| A find renamed after a won fight: the row's `facts.what` is the new name | A stand-in naming the old item (`name_finds`) |

### 3.4 Build B3: one mover

In `engine/holding.py`. The pairs of stores it allows are data.

```
# data/rules/moves.yaml  (NEW). The pairs of stores a thing may move between, and the key of the engine's line for
# each. Each row is {from, to, line}, and `line` may be empty. More are added as kinds move. The kind of row a
# move writes is not data: it is what the move is.
#   from     to       line key             the row it writes     today's code
    hand   -> lying:  result_left        # left                  drop_object
    pack   -> ground: result_dropped     # left                  on_drop
    lying  -> hand:   result_carried     # carried               take_object
    lying  -> pack:   ""                 # gained                take_object, for a loose thing that is a good
    ground -> pack:   result_gained      # gained                on_pick_up
    pack   -> box:    result_stored      # stored, a new kind    on_store. This pair lands with `store` (below).
    box    -> pack:   result_retrieved   # gained                on_retrieve

MOVES = the rows of data/rules/moves.yaml, keyed by (from, to)       # loaded once, as the other rule files are
line_of(rule, **facts) = told.say(rule.line, 0, **facts) if rule.line else ""      # today: engine/told.py

Moved                                         # NEW. What `move` returns.
    rows     the rows it wrote, in order
    item     the Item now in the new store (the part that went, when a stack was split), or none
    why_not  "" when the thing moved; else why nothing did: "gone" | "heavy" | "full"

save(ws, actor)                               # NEW. The one place the mover saves a character.
    ws.store.save_player(ws.player_of(actor))             # today's call, as every handler makes it

move(ws, actor, ref, to, n=none, why="") -> Moved                               # NEW
    pair = (ref.store, to)
    rule = MOVES.get(pair)
    if rule is none: raise                   # a move nobody allowed is a fault, not a refusal
    ref = the first r of reach(ws, actor, (ref.store,)) with r.id == ref.id, or none
    if ref is none: return Moved([], none, "gone")        # it left that store after it was bound
    player = ws.player_of(actor);  c = player.character;  now = ws.minutes;  store = ws.store
    rows = [];  item = none

    if pair == ("hand", "lying"):                                       # today: drop_object
        objects.drop(store, ref.thing, player.location, now)
        operation.transfer(actor, "out", ref.name)
        rows = [ result("left", {"what": ref.name}, of=actor, ref=ref.id, line=line_of(rule, what=ref.name),
                        say = ref.name + " lies here now, set down by the player.") ]

    if pair == ("pack", "ground"):                                      # today: on_drop. Its perk's hook,
        item = inv.take_item(c.inventory, ref.thing, max(1, n or 1))    # self.salvage, stays in the handler (3.6).
        state = store.load_place(player.location)
        inv.leave_on_ground(state, item, now)
        store.save_place(state);  save(ws, actor)
        operation.transfer(actor, "out", inv.label(item))
        rows = [ result("left", {"what": inv.label(item)}, of=actor, item=item.uid,
                        line = line_of(rule, what=inv.label(item), days=inv.RULES["ground_days"]),
                        say = inv.label(item) + " lies here now, set down by the player.") ]

    if pair == ("lying", "hand"):                                       # today: take_object
        why_not = objects.take(store, ref.thing, actor, now)            # "" | "heavy" | "full"
        if why_not: return Moved([], none, why_not)       # nothing moved and no row. The caller records `failed`
                                                          # and narrates, as take_object does today (3.7).
        row = result("carried", {"what": ref.name}, of=actor, ref=ref.id, line=line_of(rule, what=ref.name),
                     say = "The player carries " + ref.name + " now, in hand.")
        operation.transfer(actor, "in", ref.name, row)
        rows = [row]

    if pair == ("lying", "pack"):                                       # today: take_object, the goods branch
        good = inv.is_good(ref.name)
        if good not in inv.GOODS: raise                                 # the caller chose the wrong pair (3.7)
        objects.change(store, ref.thing, "gone", now, "taken into the pack")
        stowed, rows = put_in_pack(ws, actor, inv.make_good(good))
        save(ws, actor)
        item = stowed.kept

    if pair == ("ground", "pack"):                                      # today: on_pick_up
        state = store.load_place(player.location)
        taken = inv.take_ground(state, ref.id, now)       # NEW, beside inventory.pick_up, which finds by name:
                                                          # inv.ground_items(state, now), which drops what has lain
                                                          # too long, as pick_up does; then remove and return the
                                                          # entry whose item uid is this one, or none
        if taken is none: return Moved([], none, "gone")
        store.save_place(state)
        stowed, rows = put_in_pack(ws, actor, taken)
        save(ws, actor)
        item = stowed.kept
        if item: show_first(line_of(rule, what=inv.label(item)))        # said only of what is in the pack

    if pair == ("pack", "box"):                                         # today: on_store. Lands with `store`.
        taken = inv.take_item(c.inventory, ref.thing, max(1, n or 99))
        back = inv.add(player.stash, taken, ws.stash_cap())
        if back:                                                        # what did not fit stays in the pack
            inv.add(c.inventory, back, ws.pack_slots() + 1)
            console.note("The item box is full, so you keep " + inv.label(back) + " in your pack.")    # as today
        save(ws, actor)
        went = taken.quantity - (back.quantity if back else 0)
        if went > 0:
            item = taken with quantity went
            rows = [ result("stored", {"what": inv.label(item)}, of=actor, item=taken.uid,
                            line = line_of(rule, what=inv.label(item), used=len(player.stash), cap=ws.stash_cap())) ]

    if pair == ("box", "pack"):                                         # today: on_retrieve
        taken = inv.take_item(player.stash, ref.thing, max(1, n or 99))
        stowed, rows = put_in_pack(ws, actor, taken)
        save(ws, actor)
        item = stowed.kept
        if item: show_first(line_of(rule, what=inv.label(item)))        # said only of what is in the pack; today
                                                                        # it is said even when the pack was full

    return Moved(rows, item, "")
```

**What is new here and what is not.** Every store is changed by the function that changes it today, with one
exception: taking a thing off the ground by its id, `inventory.take_ground`, a few new lines. What is new is that
these calls are in one place, that each move writes a row with `of` and `facts`, that the engine's line comes from
data, and that a move looks the thing up again by its id before it acts, so a thing bound earlier and since gone
moves nothing. Two moves leave a row where today they leave none: a pack item dropped, and a thing stored. All six
line keys are new keys in `data/rules/told.yaml`; three of them carry words a handler prints today (appendix A).

**Saving a second character is not settled.** `save` makes today's call, which writes the active character's
record. `save_player` takes a second argument for a character that is not the active one (f736). Which value it
needs is settled when a scene can answer for more than its own character (`ws.player_of`); until then every save
the mover makes is in that one function, so there is one place to change.

**`stored` is a new kind of row, and it costs six sentences `[read: FC_Q3]`.** A kind is declared in
`engine/ledger.py` (`KINDS`, 24 today). The startup check demands, for every kind, at least six different lines
under `stood.<kind>` in `data/rules/failures.yaml` (`engine/failures.py`), and `budget_data_459_test` asserts the two
lists are the same. Those six lines are story text a player can see, so the owner reads them first. Nobody has
written them. So build B3 lands the six pairs that need no new kind, and `(pack, box)` lands with the `store` kind
(3.7), after its lines are written and read.

**The fence.** Following `tools/purity.py`, which names the one file allowed to write a fighter's effects and fails a
test on any other writer `[checked]`:

```
# tools/purity.py  (NEW rule beside EFFECT_ALLOWED_FILES)
THING_ALLOWED_FILES = ("engine/holding.py",)
THING_STORE_FILES   = ("engine/inventory.py", "engine/objects.py", "engine/equipment.py")     # the stores themselves
THING_WRITES =
    a call, in any other file, of one of these functions of a store file, whatever name that file imports the
    module under (the scenes write `inv.`; eight calls in six files of engine/, scenes/ and services/ write
    `inventory.`):
        inventory: add, take, take_item, move_lots, remove_goods, leave_on_ground, pick_up, take_ground
        objects:   take, drop, change, make
        equipment: equip, unequip
    and a direct write, in any other file, to one of a character's lists: `.inventory`, `.stash`, `.key_items`,
    `.equipment` (an assignment to it, or append, remove, pop, insert, extend, clear, or an item set on it)
THING_SCAN_DIRS = today's WRITE_SCAN_DIRS (engine, scenes, npc, services) and character
               # character/kit.py fills a new character's pack. simbot.py and simlib.py are test harness.
THING_EXEMPT = every (file, function) that does one of those today
               # written out in full by the builder, from the scan's own first run. It is the work left, and it
               # may only shrink. Keyed by function and not by line, so it holds when lines move.
thing_writes() -> the list of writers that are neither allowed nor exempt       # a test asserts it is empty
thing_exempt_missing() -> the exemptions that no longer match any code          # a test asserts it is empty
```

The scan that exists matches a write by the attribute's name alone, which is enough for a fighter's `effects`. This
one must first read each file's imports to learn which name is the store module, because `add` and `take` are
common names. That is new code in `tools/purity.py`, and its first run is the list of exemptions. It will be long.
The fact checks counted 30 calls of six of those functions outside the store files, 2 of `remove_goods`, and 21
direct writes to a character's lists in 12 files, eight of them in `engine/` and `scenes/` `[read: FC_Q3, FC_Q4]`.
I have not made the full list.

**Tests.**

| Test | The fault it catches |
|---|---|
| Each pair in `moves.yaml` (the `(pack, box)` pair with `store`): after `move`, the thing is in the new store and not in the old | A move that copies, or loses, a thing |
| Each pair: a row of the table's kind, with `of`, `facts.what` and the thing's id | A move that leaves no row (doc 68, c217) |
| A pair not in the table raises | A handler inventing a move |
| `(lying, hand)` with full hands or a heavy thing: nothing moved, no row, `why_not` returned | A failed taking recorded as a taking |
| A thing that has left its store since it was bound: nothing moved, no row, `gone` returned | A stale binding moving the wrong thing, or raising |
| `(ground, pack)` with a full pack: the thing is back on the ground with a `left` row, and no line says it is in the pack | The overflow told as taken (found by the fact check in this design) |
| `(ground, pack)` with a pack that takes part of a stack: the line names the part kept | The same, for a part |
| After `(ground, pack)`, entries that have lain past their days are gone from the place's saved row | The ground's tidying lost with `pick_up` |
| `(lying, pack)` for a thing that is not one of the game's goods raises | A loose thing turned into a good it is not |
| With `store`: `(pack, box)` with a box partly full: the rest stays in the pack, and the `stored` row and `Moved.item` name the part that went in | A thing lost between two stores |
| With `store`: `(pack, box)` with a full box: nothing is stored, the note is shown, and there is no `stored` row | A storing told that did not happen |
| `operation.transfer` is called once for each move that today calls it | The passage check (c102) losing sight of a move |
| A second character's move changes only that character's stores | State read from the one player |
| `thing_writes()` and `thing_exempt_missing()` are empty | A new writer outside the mover; a stale exemption |
| A file that imports the module as `inventory` and calls `inventory.add` is reported, and so is `x.inventory.append(...)` | A writer the scan cannot see because of how it is spelled |

### 3.5 Build B4: binding, and the shape of a moved kind

```
Bound                                         # NEW
    ref        the thing meant, or none
    also       others that ranked the same
    phrase     the words that were resolved
    whole_line true when the reader named no thing and the typed line was used

bind(ws, actor, intent, text, among) -> Bound                                   # NEW, in engine/holding.py
    phrase = strip(intent.item) or text       # as every handler does today (`intent.item or text`), but for a
                                              # blank item: today it finds nothing, here it falls to the line
    found = resolve(reach(ws, actor, among), phrase, whole_words = not strip(intent.item))
                                              # whole_words is doc 72a's. Whether it is passed here is the
                                              # owner's to rule (doc 72a, section 9, item 3).
    return Bound(found.ref, found.also, phrase, not strip(intent.item))

bound(ws, actor, intent, text, among) -> Bound                                  # NEW. What on_<kind> calls.
    b = getattr(intent, "_bound", none)
    if b is not none and (not b.whole_line or b.phrase == text): return b       # made from the same words
    return bind(ws, actor, intent, text, among)
```

A moved kind has two methods on the scene, and they follow one pattern.

```
prepare_<kind>(self, intent, text)            # called by prepare_step, before the operation. Reads only.
    intent._bound = holding.bind(self, self.acting, intent, text, among=<the stores this kind may act on>)

on_<kind>(self, intent, text)                 # called inside the step's operation, as today
    b = holding.bound(self, self.acting, intent, text, among=...)
    if <nothing was found, or the thing is one this kind cannot act on>:
        self.refuse(<the words this handler uses today>);  return
    moved = holding.move(self, self.acting, b.ref, to=..., n=...)
    if moved.why_not:
        <what this kind does today when the thing cannot be moved>;  return
    <what else this kind does: a perk's hook, a clock, a deed>
    self.narrate(...)                         # last. The engine's line is already held ahead of it.
```

**Four decisions in that pattern, and why `[checked]`.**

1. **`prepare` binds and never refuses.** `prepare_step` runs outside any operation. A refusal made there would
   print its note at once, outside the page the operation holds, and its row would belong to no operation, so a
   rollback of the step would not take it back. And `prepare_step` returns true unless the refusal also halts the
   line, so the handler would run after it. So the refusal stays inside the operation, where it is today, with today's
   words, its row, and its rule for whether the rest of the line needs this step (`refuse_for`).
2. **`on_<kind>` binds for itself when nobody did, or when the words differ.** A handler is reached by ways that
   skip `prepare_step`: 50 direct calls of an `on_<kind>` in `engine/` and `scenes/` (one of them of `on_drop`, from
   `on_discard`), the pane's commands, and tests `[read: S01, FC_Q4]`. And the two do not always get the same
   words: `prepare_step` takes the whole line's text only when steps were dropped, `run_step` whenever the scene
   holds one (`scenes/world.py`). So a binding made from the whole line is reused only if the handler was given
   the same words. Binding reads only, so doing it again is safe.
3. **Moving a kind moves a count the project already keeps `[checked: the test's header; not traced]`.**
   `line_patterns_648_test` counts every search of a pattern or a word over the typed line, file by file, and a
   count may only fall unless a line in its `RAISED` table names the feature and why. `words` is such a search
   once a handler hands it the line. So the first moved kind lowers the handler's file and raises
   `engine/holding.py`, and needs that line. Found while writing doc 72a; no build above had named this test.
4. **`on_<kind>` looks nothing up and prints no result.** Finders and `console.ledger` are gone from its body. That
   is what the two counting fences check (3.9).

### 3.6 Build B5: the first kind moved, `drop`

**Today `[checked]`** (`on_drop`, `scenes/inventory_actions.py`, 23 lines), with `words = intent.item or text`:

```
1. if the pack has no match for words, and a key item matches (any run of letters inside its name):
       refuse "<Name> is a key item. You can't drop it."                  # refuse_key. It comes before the hand.
2. if a trial path set intent._material_object: drop that thing in hand.  # behind a switch that ships off
3. if a thing in hand is named (carried_named): set it down.              # drop_object
       objects.drop;  operation.transfer(out);  a `left` row with facts and no `of`;  narrate. No engine line.
4. item = inv.take(pack, words, max(1, intent.count))
5. if no item, and a thing in hand matches loosely (objects.find): set it down, as in 3.
6. if still nothing: refuse "You aren't carrying that."
7. leave the item on the ground;  operation.transfer(out)
   self.salvage(item)        # a perk: it may put a material in the pack, with a `gained` row and "Salvaged: ..."
   save the place and the player
   console.ledger("Left here: <label>. Items left behind vanish after <N> days.")
   narrate "The player sets down <label> and leaves it here."
   No row for the item dropped.
```

Step 2 belongs to a trial path that leaves in stage 0, before this build. It is not carried over.

**After.**

```
prepare_drop(self, intent, text):                                               # NEW
    intent._bound = holding.bind(self, self.acting, intent, text, among=("hand", "pack", "key"))

on_drop(self, intent, text):
    b = holding.bound(self, self.acting, intent, text, among=("hand", "pack", "key"))
    if b.ref is none:
        self.refuse("You aren't carrying that.");  return                       # step 6, the same words
    if b.ref.store == "key":
        k = b.ref.thing                                                         # step 1, the same words
        self.refuse(cap_first(k.name) + " is a " + ("quest" if k.kind == "quest" else "key")
                    + " item. You can't drop it.");  return
    to = "lying" if b.ref.store == "hand" else "ground"
    moved = holding.move(self, self.acting, b.ref, to, n=max(1, intent.count))
    if moved.why_not:                                                           # gone since it was bound
        self.refuse("You aren't carrying that.");  return
    if to == "ground":
        self.salvage(moved.item)                                                # the perk's hook, as today. It may
        holding.save(self, self.acting)                                         # add to the pack, so the save follows
    what = b.ref.name if to == "lying" else inv.label(moved.item)
    self.narrate("The player sets down " + what + " and leaves it here.", text) # the same sentence in both cases

on_discard(self, intent, text):               # not a moved kind yet. Only its use of drop_object changes.
    key = self.find_key(intent.item or text)                                    # as today
    if not key:
        b = holding.bind(self, self.acting, intent, text, among=("hand", "pack"))
        if b.ref is none:
            self.refuse("You don't have that.");  return                        # the same words
        intent._bound = b                     # so on_drop acts on this thing, and never on a key item
        self.on_drop(intent, text);  return
    <the question "Discard it for good?", unchanged>
```

`on_discard` is in the build because it calls `drop_object` and `carried_named` today: with no key item named it
tries the pack, then a thing in hand named in full, then `drop_object`, and hands the first two to `on_drop`.
After the build `drop_object` and `carried_named` have no caller and are deleted with it `[read: R1, FC_Q4]`. Their
one other caller is the trial path of step 2, gone in stage 0.

**Every difference found, named.** The first six are mine. Eight were found by a fact check, which walked nine
inputs through both versions by hand, and three more by the survey of who reads the rows. A list that grew by
eleven under two checks is not complete, and the tool of 3.2 and the recordings of stage 1 are what will complete
it.

*On the page.*

| | Today | After | |
|---|---|---|---|
| 1 | In a line of several steps, "Left here: ..." waits behind the line's one passage | The same words, before that passage | The owner's decision of 2026-12-02 |
| 2 | A thing in hand set down prints no engine line | "Left lying here: <name>." | A new line (appendix A) |
| 3 | With the salvage perk: "Salvaged: ..." then "Left here: ..." | "Left here: ..." then "Salvaged: ..." | The move comes first now |

*In the record and the save.*

| | Today | After | |
|---|---|---|---|
| 4 | A pack item dropped leaves no row | A `left` row with facts and `of` | Commitment 3 |
| 5 | A thing in hand set down leaves a `left` row with no `of` | The same row with `of` | Commitment 7 |
| 6 | With the perk and a full pack, the salvaged unit left on the ground is lost: the place is saved from a copy loaded before it | It is kept: the place is saved before the perk runs | A fault of today's, mended in passing |

*Which thing is meant.* Each of these is to be ruled a fix or a fault.

| | Typed, and what is held | Today | After |
|---|---|---|---|
| 7 | "the rope"; a rope ladder in hand, rope in the pack | The ladder is set down | The rope is dropped |
| 8 | "the torches"; a torch in the pack | "You aren't carrying that." | A torch is dropped |
| 9 | "the sword"; an iron sword and then a sword in the pack | The iron sword: the first of two that share one word | The sword: its whole name is said |
| 10 | A name that fits both a key item and a thing in hand | Refused: the key item is asked first | The thing in hand is set down |
| 11 | A name that fits a key item better than anything in the pack ("the letter"; a key item "letter", a "sealed letter" in the pack) | The sealed letter is dropped | Refused: it is a key item |
| 12 | A word of one or two letters that sits inside a name; a key item found by a few letters of its name | Found | Not found |
| 13 | A thing in hand told apart, or found at all, only by words of its description | Found: `objects.find` counts a description word for a third of a name word, and three are enough | The description is not read. Of two with the same name the first is taken, and a thing named by its description alone is not found |
| 14 | The whole line is used, and a stray word of it sits inside a pack item's name; a thing in hand is the one meant | The pack item is dropped | The thing in hand is set down |

*What the model is shown, and the stand-in* `[read: R1]`. Each of these is what a thing set down from the hand
does today. A pack item dropped now does the same.

| | Today, for a pack item dropped | After |
|---|---|---|
| 15 | When the passage cannot be written, the stand-in says a plain line such as "You manage it." | One of the six lines of `stood.left`, such as "You set down {what}.", beside the "Left here" line |
| 16 | The reader's recent turns (c160) hold nothing for the drop | They hold "<label> lies here now, set down by the player." for the next lines |
| 17 | The narrator is told of the drop once, as the event. A person replying in the same turn is not told | The narrator's prompt holds it twice, as the game's fact and as the event. A person replying is told |

`discard` of a thing that is not a key item goes through `on_drop`, as it does today, so rows 7 to 9, 13, 14 and
the pack half of row 12 hold for it too. Rows 10 and 11 do not: `discard` asks for a key item first, before and
after. One case is `discard`'s own: today a thing in hand matched only loosely is set down inside `on_discard`'s
own test, and only when the pack holds no match; after, hand and pack are ranked together. No kept recording
holds a drop or a `left` row today `[read: FC_Q4]`; one that comes to hold a drop will hold its row.

**Tests.** Those of 3.2 to 3.4 hold the parts. These hold the kind. Tests that play a drop or a discard today
`[read: FC_Q4]`: `objects_592_test`, `questions_460_test`, `material_condition_c162_test`,
`history_authority_c160_test`, `support_scope_c199_test`, `support_axis_c199_test`, `first_result_821_test`,
`hour_run_819_test`, `outcome_prose_c102_test`, `placed_marker_c151_test`, `repair_keeps_843_test`,
`reopen_declared_751_test` (it discards a key item) and `turn_counts_820_test` (it asks the discard question). Two
searches for this list disagreed, so the builder makes it again, by a search for the actions and not for the word
"drop". They are read first, for what they assert about rows and words.

| Test | The fault it catches |
|---|---|
| Each step above but the second, played on the old code and the new: the same store contents after, and the same words on the page, but for the seventeen rows | The move changing what `drop` does |
| One case for each of rows 7 to 14, asserting the ruling the owner gave it | A difference in which thing is meant slipping in unruled |
| A line of two steps, "drop the torch, then head north": the walk still happens | A refusal or a binding that halts a line it did not halt |
| "drop the amulet" where it is a key item: refused, and nothing moved | The key refusal lost |
| `on_drop` called with no `_bound` on the step (as a pane or a test calls it): the same result | A handler that works only through `prepare_step` |
| The body of `on_drop` holds no finder call and no `console.ledger` | The kind sliding back |
| A second character drops: the first one's pack and hands are unchanged | State read from the one player |
| "discard the torch" with no key item of that name: dropped as by `drop`. With nothing of that name: "You don't have that." With a key item of that name: the question is asked | `on_discard` losing its way when `drop_object` goes |
| A pack item dropped on a turn whose passage cannot be written: the page says it was set down, once | The stand-in silent on a drop, or saying it twice |
| A thing bound and then gone before the step runs: "You aren't carrying that.", and nothing moved | A stale binding acted on |

### 3.7 The next three kinds

Each follows the pattern of 3.5. What is particular to each, read from today's code `[checked]`. Each needs its own
touch list before it is built: who calls the handler, and what reads the rows it starts to write.

| Kind | `among` | The move | Today's line, kept | Known particulars |
|---|---|---|---|---|
| `store` | pack, key | pack -> box | "Stored: <label>. Item box <used>/<cap>." | Refused with "There's no item box here." when `ws.can_store()` is false. A full box keeps the rest in the pack, with a note. A count of 0 means all (`intent.count or 99`). It has no narration today. **It waits on six stand-in sentences** for the new `stored` row (3.4). Differences to rule: today the line names all that was taken out even when part came back, and it is printed even when nothing fitted, while `move` names the part that went in and prints nothing when none did; in a line of several steps the "Stored" line is placed ahead of the full-box note, the reverse of today. The row's `item` is the id the stack had in the pack; the box gives it a new one. |
| `retrieve` | box, pack | box -> pack | "Took from the item box: <label>." | When the reader named a thing that is in the pack and not in the box, a note says "<Label> is already in your pack." and nothing moves. It is a note, not a refusal. A difference to rule: today the line is printed, naming the whole stack, even when the pack was full and the thing ended on the ground; `move` prints it only for what went into the pack. |
| `pick_up` | ground, lying | ground -> pack; lying -> hand; lying -> pack when `inv.is_good(name)` is one of `inv.GOODS` | none today | On a tie the ground comes before loose things, as today; a fuller name in the other store now wins, a difference to rule. A coin word with nothing found is refused with the purse's sum. A loose thing whose data holds `physical_item` (c201) is refused in private with `physical_placement.refusal()`, and that stays in the handler. When `move` returns "heavy" or "full" the handler does not refuse: it writes a `failed` row (`self.failed(actor, why=...)`) and narrates that the thing stays where it lies, as `take_object` does today. When `move` returns "gone" the handler binds once more and goes on as if just called; with nothing found it ends where it ends today. One of the game's goods or raw materials with none lying here is refused by `told.say("none_here")`. A full pack leaves the rest on the ground (`put_in_pack`), and the new line "Now in the pack" is said only of what went in. When nothing at all is found, its last branch narrates the taking of a bit of scenery and keeps nothing: that is the fleece fault, and it is not mended by moving the kind. It waits on asking the world (stage 6). |

### 3.8 Build B6: what holds on a person or thing, as a tool first

```
# tools/holds_report.py  (NEW, read-only). The first form of commitment 5.
for each person and thing in a save:
    print its id, and what each home holds on it now:
        the person's own record: gone, away_until, mood and its end, concern, looks_away_until
        the registry: the entity's state, since, deadline, tags; for a part of a place, its "now" states
        the character's record, where the subject is a character: heat, standing, room and its end, field powers
        the place's record, where the subject is a place: its locks
        the world's effect rows whose place is this one
        a fight under way: the fighter's effect rows, matched by the id rules of the fight
```

The homes are listed in doc 70's survey S04. The tool shows, on the kept recordings and on any save, what a single
view would have to return, before `holds_on` is designed. It changes nothing.

### 3.9 The three fences, as tests

```
finder_census_test                            # commitment 2
    count = call sites, outside engine/holding.py and outside tools/, of:
            inv.find( inventory.find( inv.take( inventory.take( inv.pick_up( equipment.find( objects.find(
            .find_key( .carried_named( .ware_asked(
    assert count == CENSUS                    # 57 when B1 lands (doc 72a, section 7, which is the rule the test
                                              # counts by); lowered by each kind that is moved

thing_writes_test                             # commitment 3: the two functions of tools/purity.py in 3.4
    assert purity.thing_writes() == []
    assert purity.thing_exempt_missing() == []

moved_kinds_test                              # commitments 1 and 4
    MOVED = ["drop"]                          # grows by one with each kind
    for kind in MOVED:
        body = the source of on_<kind> and prepare_<kind>
        assert body holds none of the finder calls above, no `console.ledger(` and no `console.note(`
        # a refusal goes through self.refuse, which prints its own note; that is not counted
```

---

## 4. How the 45 Codex features that run for every player sit with the plan

Doc 71 lists them `[mine, from read: T1 to T6]`.

| | Features | What the plan does |
|---|---|---|
| **Forerunners of a commitment** | c100, c201 (binding); c102, c169, c179 (moves); c138, c175 (results); c121 (one id); c137, c139, c140, c177, c178, c180 (the acting character); c159, c160 (the reader) | Built on. Each is absorbed into its commitment when the kinds that use it are moved. |
| **Game content** | Hunting and the wild (c104, c105, c107, c108, c110, c111, c112); the starting gifts (c114, c118, c119, c122); gear (c133 to c136); c101, c103, c106, c109, c171, c172, c202, c207; the inert halves of c130, c131, c132, c170 | Carried through unchanged. The safety net of stage 1 records what each does before the kind it lives in is moved. |
| **Needs a ruling** | c181 (took away an act's effects on the world). Two listed above need one too: c202 (a quest site no longer searches by itself) and c169 (a gift costs one more model call and can be refused) | Section 9. |

That is 16 forerunners, 27 of game content and c181. The forty-fifth is c210, trial 62 itself: a forerunner of
commitment 5, rewritten in part when holds are built.

---

## 5. How the 50 that are off or tools-only sit with the plan

All 50 leave the tree in stage 0. The review of 2026-12-01 judged sixteen approaches across the whole sandbox, on and
off `[read: doc 64, 6.2]`. Where the verdict was to build or keep, the idea is built once inside a commitment. Which
features carry which approach is my matching, except where the review names them.

| The review's verdict | The approach | What the plan does |
|---|---|---|
| 1. Build | The engine checks what was written against what the rule may change (c182) | Kept as the mover's fence (3.4). c182's watcher of what the database changed can be pointed at the mover in tests. The purchase-only code leaves. |
| 2. Build next | One reader given the engine's real options, bound to the same rule a button uses | Commitments 1 and 2: one list, and a button and a typed line bind to the same reference. |
| 3. Build | Each deed owned by its character | Already on (c175, c177 to c180; c176 is off). Commitment 7. |
| 4. Build the pattern | Consequences stored where later rules read them | Commitments 3 and 5: a thing and a lasting fact each have one holder and one reader. |
| 5. Build | Rich context for the narrator and an exact account of the outcome | Commitment 4: the narrator is sent the rows. |
| 6. Keep, narrowly | An exact offer with confirmation for a consequential choice | c181's preview. The owner's ruling (section 9). |
| 7. Keep | Separate permission for lasting effects, judged from the change | The check made when a hold is placed (stage 4). |
| 8. Keep as a record | The whole statement kept with each act | Already on (c175). |
| 9. Research branch | A trained reader | Stage 5, after the formats stop changing. |
| 10. Shelve | A backward planner | Leaves. |
| 11 to 15. Drop | Other readers; second opinions and vetoes; strict word-span front doors (c200, c208, c209); a reader for each domain; a narrator composer | Leave. |
| 16. Offline only | A page checker in line | Stays a tool. |

---

## 6. Stage 0: taking the 50 out

It waits on the owner's choice of tree (section 9). The procedure is the same for each switch.

```
for each switch S, the largest group first:
    reads = every line that reads S: by its name, and by any small function that wraps it
            # c209's switch ships on and matters only inside c208's pilot: treat the two as one
    only  = the modules that nothing imports except code behind S
            # found by walking the import graph, as the survey S02 did (doc 70's folder)
    tests = the test files that set S, or that import a module in `only`
    delete `only` and `tests`
    at each line in `reads`: delete the branch taken when S is on; keep the other
    delete S from config.py or from data/rules, and its line in engine/data_check.py
    then: the suite passes, and the kept recordings replay with no row and no line changed
          # the feature could not be reached, so nothing may change. A difference is a finding:
          # the feature was not as unreachable as it looked. c198 is the known case (doc 71, section 3).
```

**The order `[counted: S02]`:** the contract pilot, purchase authority, investigation, lodging, declarations, support,
journeys, deed first, compound routing, then the smaller ones. With them go the eight blocks of trial branches in
front of `prepare_step` and about twenty in front of the handler `[checked; read: S01]`.

**What stays from them.** `storage/material_writes.py` (c182) is used by trial 62's check of what was written at a
road stop where someone needs help. That check runs for every player, on travel, waiting and the turn's tail
`[read: T5]`. It stays until holds are built.

**Also in stage 0.** The working line's f867 and its uncommitted work come in. Both trees add save version 21; one
is renumbered. The owner has ruled that old saves need no migration.

---

## 7. The order of work `[mine]`

| Stage | What | Deletes |
|---|---|---|
| **0. The tree** | Section 6 | About 17,800 lines; 25 switches |
| **1. The safety net** | A re-stamp that says what changed and refuses what was not named. A recording of what each kind does today on each of its branches. | |
| **2. The commitments, built once** | B1 to B4, B6 and the fences (section 3) | The finder nothing calls and the four tags no code reads by name |
| **3. Kinds moved** | `drop` (B5), then store, retrieve and pick up (3.7), then the rest, a few at a time | That kind's look-ups, moves, lines and saves |
| **4. Holds** | Placing and ending a lasting fact; the improvised act's list of changes opened to them and to `move`; trial 62 re-homed | The older ruler; three odds formulas of four |
| **5. The one reader** | Doc 39 with codes from `reach`, measured in a bench outside the game first | The intercepts, repairs and audit, as each is shown unneeded |
| **6. Asking the world as one mechanism; the party's round** | Doc 67, sections 6 and 11 | |

**The size of stage 3 `[counted: KINDS]`.** The 41 handlers' own bodies are 1,999 lines. `talk` is 363 of them and
`wait` 180; 33 of the 41 are under 60 lines. The bodies hold 22 finder calls, 37 notes, 68 refusals, 32 saves and 88
uses of `self.player`. These are floors: a handler does more through the helpers it calls. About 110 test files call
a handler directly.

**The order inside stage 3.** The kinds that handle things first, because two commitments pay off there and the
bodies are small: drop, store, retrieve, pick up, show, discard, use, equip, sell, give, then buy, craft, forage and
commission. `talk` last, as a design of its own.

**Stages 0 to 3 have no model in them.**

---

## 8. What paper cannot settle

| Unknown | The check | Needs |
|---|---|---|
| Whether the suite passes on the trial branch | Run it, with the stand-in model | The owner's word. Asked on 2026-12-03; the answer was "not yet". |
| Which thing a line picks in real play, old finders against `resolve` | The comparison tool (doc 72a, section 5). On the game's own item names it is measured already (doc 72a, FACTS) | The first build that moves a handler |
| Where the startup check wants a new kind of row declared | Add `stored` and run it | The build of B3 |
| What the 45 do in play, kind by kind | The recordings of stage 1 | Nothing |
| Whether a moved handler is smaller and plainer | B5 itself, or a rehearsal of it in a throwaway copy | The owner's word: this session changes no code |
| Whether the model fills typed slots well enough | A bench outside the game, bars first | A window on the owner's card |

---

## 9. Yours to decide

1. **The tree: do you accept the 45 features of doc 71, section 2, as part of the game,** with any you name struck
   out? If yes, the engine stands on the trial branch.
2. **What an improvised act may do to the world by itself on a success** (c181). As it was before c181, the effect
   lands whenever the old path would have made it. As Codex built it, the player is asked first, which ships off, so
   today nothing lands and nobody is asked. Or: the ruling names the change, the engine checks it and places it as a
   lasting fact with a row and an end. I recommend the third. Your row for f603 stands until you say.
3. **May a change still be built as a second path behind a switch?** I recommend no.
4. **Are the handlers moved onto the commitments now** (stages 2 and 3)? I recommend yes.
5. **The words.** The three new lines of appendix A are yours to read before they are played. Six stand-in
   sentences for a new `stored` row are needed before `store` is moved, and nobody has written them. Two more are
   wanted before B2, because B2 puts them on the page (3.3). `stood.left` serves two different facts with one set
   of lines: leave it, or split it? And the stand-in's lines are filled with a bare label ("You now have healing
   draught in your pack.", "You've got torch x3."): leave it, or give them a name with its article and count?
6. **The differences the builds make in which thing is meant** (3.2; 3.6, rows 7 to 14; 3.7; and doc 72a, section
   9, which has them measured for B1 and adds one question: how a whole typed line is matched): each a fix or a fault.
   I will bring the tool's full list. Of the eight known for `drop`, I think rows 7, 8, 9, 12 and 14 are fixes.
   Rows 10, 11 and 13 could go either way: in each the new rule picks a different thing and I cannot say the
   player meant it.
7. **c202 and c169:** is a quest site searched only when the player chooses, and does a gift cost a model call and
   allow a refusal? Each is on today with no decision of yours behind it.
8. **Are the three records of a thing merged?** I recommend not now (doc 70, section 3.3).
9. **Does feature work on the working line pause** while kinds are moved?
10. **The suite on the trial branch:** you said not yet. It stays the first check of stage 0.

---

## 10. What changed from the first draft

| The first draft said | This says | Why |
|---|---|---|
| The commitments in prose | Builds B1 to B6 and the fences in pseudocode, with the function each line calls | The owner's request: a reader should be able to build from it |
| The engine's line is the stood line of `failures.yaml`, used every time | The engine's line is a short line from `told.yaml`; the stood lines stay what they are, the stand-in | I read them: six story sentences for each kind, most in "You ..." form, written to stand in for a passage. Shown before the prose they would say the thing twice |
| `to_pack` and `purse.move` gain their result lines at once | `put_in_pack` gains facts and `of`, and no line | A line there would print at 28 call sites beside the lines those callers print today |
| `prepare_<kind>` binds and checks | It binds and never refuses | A refusal there prints at once, outside the page the operation holds, and its row belongs to no operation |
| No bridge is needed for the order of the page | `show_first` places the line before the first marker | A later step of a line starts behind the line's passage (`owe_place`) |
| The rehearsal kind is `drop` | `drop` is build B5, worked in full, with seventeen differences named | The same |
| The first builds change nothing a player sees | B2 changes what the stand-in says of a gain, and `name_finds` changes with it | The survey of who reads the rows (`R1`) |
| Seven pairs of stores land with the mover | Six. `(pack, box)` waits for the `store` kind | A new kind of row needs six stand-in sentences, which are the owner's to read |
| A move acts on the thing as it was bound | It looks the thing up again by its id, and moves nothing if it is gone | A binding is made before the step runs |

---

## 11. Appendix A. The three new lines, for the owner to read

Every other line in section 3 is one the game prints today, kept word for word. These three are new. They name no
person, so a shared log can put a name in front (doc 45, rule 7).

| Key in `data/rules/told.yaml` | When | Proposed words |
|---|---|---|
| `result_left` | A thing in hand is set down | "Left lying here: {what}." |
| `result_carried` | A loose thing is taken in hand | "Now in hand: {what}." |
| `result_gained` | A thing on the ground goes into the pack | "Now in the pack: {what}." |

Kept word for word from today's handlers: `result_dropped` "Left here: {what}. Items left behind vanish after {days}
days."; `result_stored` "Stored: {what}. Item box {used}/{cap}."; `result_retrieved` "Took from the item box:
{what}."

All six are new keys in `data/rules/told.yaml`: today the three kept ones are strings inside the handlers. That
file's header asks for several lines a kind. These have one each, as they have today.

Not written yet, and needed before `store` is moved: six stand-in sentences for a new `stored` row
(`data/rules/failures.yaml`, 3.4).

One thing about words that exist. `stood.left` has six lines: "You leave {what} where it is.", "You set down
{what}.", "You put {what} down and leave it.", "You leave {what} behind.", "You don't take {what}.", "You let
{what} be." They serve a thing set down by choice and a thing that did not fit in the pack alike, and any of the
six can be picked for either. After B2 and B5 more rows use them (3.3; 3.6, row 15). And the fact they are filled
with is the pack's bare label, with no article and with " x3" for a stack (3.3).

---

## 12. How far to trust this

- **It is a plan on paper.** No part of it has been built or rehearsed.
- **Section 3 is new in this draft,** and it is where earlier designs of mine failed: at the exact behaviour of code
  the pseudocode calls. I reread every function it names before writing it (appendix B). In the first draft four
  claims I had marked as read by me were wrong. A fact check is not a build, and the first builder will find things
  both missed.
- **No fresh reader has tried to build from it.** A reader asked "can you build B1 to B5 from this as written, and
  if not, why not" is the next step by the bar.
- **`resolve` is a judgment about names.** Its rule is mine. The tool of 3.2, not my reasoning, decides whether it is
  right for the names the game has.
- **I have not listed where a new kind of row must be declared,** nor the full list of today's writers the mover's
  fence exempts. Both are found by search during the build, and the document says so where it matters.
- **The checks** `[read: the reports beside this file]`. Five ran on this draft, each by a fresh helper with the
  code open. None is a build.

  | Report | What it read | Wrong | Close | What it changed |
  |---|---|---|---|---|
  | `FC_Q1` | 0.3, 3.1 to 3.5 and appendix B, as first written | 0 | 16 | Eleven faults inside the pseudocode itself: a function with no return, a list never assigned, a count off by one. 3.2 to 3.5 were rewritten |
  | `FC_Q2` | 2, 3.6 to 3.9, 6, 10 and 11 | 0 | 10 | Eight differences in `drop` that I had not listed |
  | `FC_Q3` | The rewritten 3.2 to 3.5 | 3 | 20 | A new line said "Now in the pack" of a thing left on the ground. A failed taking was called a refusal. The mover's fence missed eight calls |
  | `R1` | A survey, not a check: who reads the rows these builds change | | | Giving a gain its facts is seen by a player, which the draft denied. `name_finds` must change with it. `discard` calls the function the build deletes |
  | `FC_Q4` | Only the lines changed after `FC_Q3` and `R1` | 3 | 14 | An example sentence the game would not print. A list of tests wrong both ways. The fence's list of writers far short. It walked `move`, `bound`, `on_drop` and `on_discard` by hand and found no fault in them |

- **What that record says.** The pseudocode settled: the last check found nothing wrong in it. The claims about
  today's code did not. Every check of freshly corrected text found three wrong, and two of the last three came
  from a helper's list that I copied without a second search. The corrections made after `FC_Q4` have been
  checked by nobody.
- **So by the bar this is not yet concrete.** The bar is a fact check that finds no false claim, then one fresh
  reader with no must-fix, on text not edited since. Neither has happened. What I would stand behind today is the
  shape of builds B1 to B5 and of the fences. What I would not is any count, list of callers or list of tests in
  section 3 as final: each build's own touch list, made by search when it is built, settles those.

---

## Appendix B. Every existing function the pseudocode calls

Read by me on 2026-12-03 in the trial branch, and checked by `FC_Q1`, `FC_Q3` and `FC_Q4`. Line numbers will drift; the
names will not.

| Function | Where | What it does, as read |
|---|---|---|
| `inventory._stem` | `engine/inventory.py` 76 | "-ves" to "-f"; drops "es" after ch, sh, ss, x; drops a final "s" when the word is over three letters and does not end in "ss" |
| `inventory.find` | `engine/inventory.py` 246 | Scores an item by how many of the asked words are inside its display name, good, material and base name; "the, my, a, an, some, of" are dropped and each asked word has its trailing "s" letters stripped; the first best wins, or none on a tie when `unambiguous` is set |
| `inventory.take`, `take_item` | `engine/inventory.py` 268, 347 | `take` is `find` then `take_item`; `take_item` removes up to a count across the stacks it stacks with and returns what was removed |
| `inventory.add` | `engine/inventory.py` 209 | Tops up like stacks, then new stacks while the bag has room; returns what did not fit, or none |
| `inventory.move_lots` | `engine/inventory.py` 320 | Moves an exact quantity between two bags by lot id |
| `inventory.ground_items`, `leave_on_ground`, `pick_up` | `engine/inventory.py` 413, 420, 425 | The items lying at a place, less those there longer than `ground_days`; append one; find one by name and take it off the list |
| `inventory.label`, `make_good`, `is_good` | `engine/inventory.py` 188, 171, 119 | A name with " xN" for a stack; a new item of a good; the good a name is, or "" |
| `objects._STOP`, `_words`, `same_thing` | `engine/objects.py` 25, 28, 60 | The small words; a name's words with a trailing "s" stripped from words over three letters; whether two names are one thing |
| `objects.here`, `carried`, `find` | `engine/objects.py` 208, 221, 226 | The things lying at a place that can be seen and have not faded; loose things a character carries; the one a phrase means, needing one word of its name |
| `objects.take`, `drop`, `change` | `engine/objects.py` 240, 259, 275 | Take in hand, returning "", "heavy" or "full" (four at most); set down where they stand; change a thing's state, deleting it when gone |
| `to_pack` | `scenes/inventory_actions.py` 61 | Adds to the pack; writes a `gained` row with `say` and no facts; what does not fit is left on the ground with a note and a `left` row |
| `find_key`, `refuse_key` | `scenes/inventory_actions.py` 134, 143 | The key item a name means; refuse an act on a key item when the pack has no match |
| `carried_named`, `drop_object`, `take_object` | `scenes/inventory_actions.py` 431, 437, 398 | The thing in hand whose name holds every word said; set it down; pick up a loose thing, into the pack if it is a good, else in hand |
| `on_drop`, `on_pick_up`, `on_store`, `on_retrieve` | `scenes/inventory_actions.py` 451, 475, 1085, 1102 | As set out in 3.6 and 3.7 |
| `ledger.add`, `ledger.told` | `engine/ledger.py` 87, 132 | Writes a row of a declared kind, with facts when given, stamped with the open operation; hands each row's `say` to the narrator once |
| `console.ledger`, `console.note`, `console.action_result` | `ui/console.py` 496, 475, 480 | A small mechanical line; a bracketed note; a note that also records the step's result on the operation |
| `refuse`, `refuse_for` | `scenes/world.py` 2851, 2858 | A `refused` row, the note, and the line halted when the kind says the rest needs this step |
| `operation.transfer` | `engine/operation.py` 188 | Appends (actor, flow, name, row) to the open operation's list of moves |
| `prepare_step`, `execute_deed` | `scenes/world.py` 2198, 2155 | Calls `prepare_<kind>` outside any operation; a false return means the step is not done. Then the step's operation |
| `hold`, `owe_place`, `line_mark`, `release` | `scenes/world.py` 1898, 1921, 1917, 1934 | Keep each line an operation says; put a line's marker first in a later step; find it; show what stands before the first marker at commit and queue the rest behind the passage |
| `stood_standin`, `failures.stood_lines` | `scenes/world.py` 2066; `engine/failures.py` 84 | The plain lines shown when a passage cannot be written, one for each untold row that has facts |
| `told.say` | `engine/told.py` 12 | The n-th line of a key in `told.yaml`, with facts filled in |
| `failed` | `scenes/world.py` 2892 | A `failed` row for a step that was tried and not got. No note, and the line is not halted |
| `Stowed` | `scenes/inventory_actions.py` 27 | What `to_pack` returns: what was kept, what was left over, the lots credited |
| `name_finds` | `scenes/combat_scene.py` 1690 | After a won fight, renames what was found and rewrites the `say` of its `gained` row |
| `on_discard` | `scenes/inventory_actions.py` 239 | A key item named: asks "Discard it for good?". Otherwise the pack, a thing in hand named in full, then `drop_object` |
| `items.display_name`, `items.base_of` | `engine/items.py` | An item's name as shown; the base it is made from |
| `operation.current` | `engine/operation.py` | The open operation, or none |
| `ws.player_of`, `ws.can_store`, `ws.stash_cap`, `ws.pack_slots` | `scenes/world.py`, `scenes/inventory_actions.py`, `scenes/passive_hooks.py` | The saved record of a character (the scene's own, today); whether an item box is here; its size; the pack's size |
| `store.load_place`, `save_place`, `save_player` | `storage/campaign.py` | Load and save a place's state; save a character's record |
| `inv.RULES` | `engine/inventory.py` | The rules of `data/rules/inventory.yaml`, `ground_days` among them |
| `tools/purity.py` `EFFECT_ALLOWED_FILES` | `tools/purity.py` 42 | The one file allowed to write a fighter's effects; a test fails on any other writer |
