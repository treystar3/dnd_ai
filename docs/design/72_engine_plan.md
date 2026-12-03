# 72. The engine plan

**What this is.** One plan for the engine's rewrite. It ties together the direction (doc 67), the map of what exists
(doc 70) and the survey of the two trees (doc 71). Its section 3 is written to be built from: signatures, the data
each part keeps, the existing function each one calls, and the tests that hold it.

**Status.** A proposal, in its second draft, written on 2026-12-03 at the owner's request. Nothing in it is approved,
built or measured. It changes no code. Its first draft had a fact check; this draft's is in section 12. Build B1 is
specified in doc 72a and builds B2 to B5 in doc 72b; each has its own record of checks.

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
4. **The first builds change nothing a player sees.** B1 to B4 add functions beside the old code and set the
   fences at today's counts, and nothing calls them. A difference comes when a kind is moved (B5), and is listed and
   ruled on before that kind moves.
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
| Stage 2: the commitments, built once | Builds B1 to B4 and the fences: doc 72a (B1) and doc 72b (B2 to B4) | See each one's record of checks. |
| The first kind moved: `drop` | Build B5: doc 72b, section 6 | See its record of checks. |
| The next three kinds: pick up, store, retrieve | What is particular to each (3.7) | With a touch list made first. |
| The view of lasting facts | A read-only tool (3.8) | Yes, for the tool. |
| Stages 3 to 6: the other 37 kinds, holds, the one reader, the party's round | An outline (section 7) | **No.** Each needs a design of its own. |

Each "yes" left here is my judgment.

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
4. **Tests first, each named by the fault it catches** (the tables of docs 72a and 72b).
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
of B1 (doc 72a, section 5), nor of B5: no kept recording holds a drop for it to read (doc 72b, section 9).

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

### 3.3 to 3.6 Builds B2 to B5: see doc 72b

These four sections were replaced on 2026-12-03. A builder review found that, as written here, the thing a step
chose, the change the mover made and the result the page told could drift apart. Its main finding was run and
confirmed: the helper the mover called takes from the first like stack in the pack, not the one chosen. The builds
are specified in **doc 72b**, which stands. The text that was here is in this file's history.

| Build | What it is now (doc 72b) |
|---|---|
| B2, a result is declared | One call writes a row and shows its line, placed ahead of the passage by the code that owns the held output, and marks the row shown so that nothing tells it twice. `to_pack` is left alone |
| B3, one mover | Debits the chosen lot, returns a `Transfer` naming the lots really debited and credited, is handed the pack's size, and saves to the named character's own row. Five pairs of stores |
| B4, binding | Done when a handler starts, for its own action and character. A choice is handed on as an argument, the mover looks the thing up again, and what the line's earlier steps moved comes first |
| B5, `drop` and `discard` moved | The first handlers on all of it, with every difference found named |

One part of the old section 3.4 is kept here, because doc 72b, section 4.4, points to it: the fence on where a
thing may be written.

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
        inventory: add, take, take_item, move_lots, remove_goods, leave_on_ground, pick_up, take_from_ground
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

### 3.7 The next three kinds

Each follows the handler shape of doc 72b, section 5. This table was written before doc 72b: where it speaks of
`put_in_pack`, of a binding kept on the intent, or of the item box as one of the mover's stores, doc 72b stands.
What is particular to each, read from today's code `[checked]`. Each needs its own
touch list before it is built: who calls the handler, and what reads the rows it starts to write.

| Kind | `among` | The move | Today's line, kept | Known particulars |
|---|---|---|---|---|
| `store` | pack, key | pack -> box | "Stored: <label>. Item box <used>/<cap>." | Refused with "There's no item box here." when `ws.can_store()` is false. A full box keeps the rest in the pack, with a note. A count of 0 means all (`intent.count or 99`). It has no narration today. **It waits on six stand-in sentences** for the new `stored` row (appendix A). Differences to rule: today the line names all that was taken out even when part came back, and it is printed even when nothing fitted, while `move` names the part that went in and prints nothing when none did; in a line of several steps the "Stored" line is placed ahead of the full-box note, the reverse of today. The row's `item` is the id the stack had in the pack; the box gives it a new one. |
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
| 1. Build | The engine checks what was written against what the rule may change (c182) | Kept two ways: the mover's fence, which checks where a write is made, and the mover's check of meaning, which checks what the move did (doc 72b, 4.4). The purchase-only code leaves. |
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
   sentences for a new `stored` row are needed before `store` is moved, and nobody has written them. Two more
   wait for the first kind whose rows carry facts with no line of their own: `stood.left` serves two different
   facts with one set of lines (a `left` row now says why it was left, doc 72b, so a line could be chosen by it),
   and the stand-in's lines are filled with a bare label ("You now have healing draught in your pack.").
6. **The differences the builds make in which thing is meant** (doc 72b, 6.3; 3.7; and doc 72a, section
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
| Builds B2 to B5 were sections 3.3 to 3.6 of this document | They are doc 72b | A builder review of 2026-12-03 found that the thing chosen, the change made and the result told could drift apart. Its main finding was run and confirmed |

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

These lines are not kept in `data/rules/told.yaml`, and the key names in the table above are not used: a test
there demands three lines for every kind, and each of these is one fixed line, as today's are in their handlers.
Doc 72b, section 4.1, keeps the mover's lines as plain strings beside its table of moves.

Not written yet, and needed before `store` is moved: six stand-in sentences for a new `stored` row
(`data/rules/failures.yaml`).

One thing about words that exist. `stood.left` has six lines: "You leave {what} where it is.", "You set down
{what}.", "You put {what} down and leave it.", "You leave {what} behind.", "You don't take {what}.", "You let
{what} be." They serve a thing set down by choice and a thing that did not fit in the pack alike, and any of the
six can be picked for either. A `left` row now says why it was left (doc 72b), so a line could be chosen by it once
the lines are written. And the fact they are filled with is the pack's bare label, with no article and with " x3"
for a stack.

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
- **Since then, on the same day.** B1 was cut out as doc 72a and met the bar. A builder review then found faults in
  B2 to B5 as they were written here, and they were written again as doc 72b. Sections 3.3 to 3.6 of this document
  are gone; the old text is in this file's history.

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
| `on_drop`, `on_pick_up`, `on_store`, `on_retrieve` | `scenes/inventory_actions.py` 451, 475, 1085, 1102 | As set out in doc 72b, 6.1, and in 3.7 |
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
