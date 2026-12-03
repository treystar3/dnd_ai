# 68. Step 1: things held one way

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner. Third draft, after two blind readers each checked a
draft against the code.**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The first build step of the proposed engine (doc 67), designed again so that it fits that proposal and so
that someone who has never seen this project could build it. It replaces my earlier plan, doc 66a, if you approve it.
Section 10 says what changed from doc 66a. Section 11 says what the two readers found.

**What it is not.** The first draft had one function, `move()`, replace the bodies of seven handlers. A reader with the
code open showed that cannot be done as a clean lift (section 8.1). This step records every move in one shape and leaves
the handlers' bodies alone.

**Decided by the owner on 2026-12-02** ("I agree with your recommendations", to the three I had put first): the
recordings may be re-stamped in c217, once the builder has shown that nothing but the named fields and rows differs
(question 9); and a raw material's name goes to the question when the key is on (question 10). The other questions of
section 9 are open.

**Marks.** `[owner]` your own words or ruling. `[code]` found in the code by a helper's survey, with file and line, in
the worktree `codex/trial-62`. `[reader]` checked in the code by a blind reader of section 11. `[measured]` I read it
myself. Everything not marked is my own design or judgment. The surveys are
`docs/design/66_things_taken_and_made/A_code_survey.md`, `C_build_survey.md` beside it, and
`docs/design/68_step1_things_held_one_way/S1_custody.md`.

---

## 0. Read this first

### 0.1 The game, and the fault this step mends

Meravia is a text role-playing game. A player types what their character does. **The engine** (ordinary code) holds the
world and decides every number and change. **The model** (a language model on the player's own graphics card) reads the
typed line, answers closed questions, and writes the story text. It never changes the world itself.

**The fault.** A player typed "pocket a tuft of the ram's fleece for the shepherd". The page said she tucked it away. The
engine kept nothing. Later she tried to show it and was told "You don't have that to show." `[measured: the last branch
of on_pick_up, scenes/inventory_actions.py 491 to 494, and on_show line 281]`

The cause is wider than fleece. The game holds things in three unrelated ways, each verb looks in only some of them,
and a bit of scenery belongs to none:

| A thing is | Kept as | Can be shown |
|---|---|---|
| an **item** (gear, a good, a raw material) | a record in a pack, a box, a person's keeping, or on a place's ground | yes |
| a **loose thing** a ruling made (a rope ladder, a fallen branch) | a saved entity, lying in a place or carried in hand | no: showing looks only at key items and the pack |
| a **key item** (a letter, a badge) | a record on the character | yes |
| **a bit of the place** (a pebble, a tuft of fleece) | nothing | no |

### 0.2 What this step does, on one page

```
before                                         after
------                                         -----
a move's row says what moved, sometimes        every move leaves a row that says WHOSE act it was, WHAT moved,
                                               HOW MANY, and (where the code knows) FROM WHERE TO WHERE     (c217)
a thing in hand cannot be shown, the reader    it can be shown; the reader is told what is in hand; and it is
is not told of it, and a pack item with a      never mistaken for a pack item                               (c218)
like name can be taken for it
a pebble picked up is prose only               it is a real item with no numbers, and it keeps where
                                               it came from                                         (c219, c220)
"not here" is left to the narrator             the engine refuses in its own line                           (c220)
```

Five features, each its own commit, in this order (section 7):

| | The clause | Needs the model? |
|---|---|---|
| c216 | A thing with no slot cannot be equipped. | No |
| c217 | Every move of a thing leaves a row that says whose act it was, what moved and how many. | No |
| c218 | A thing carried in hand can be shown, the reader is told of it, and it is never mistaken for a pack item. | No |
| c219 | A keepsake is an item with no numbers, and it keeps where it came from. | No |
| c220 | An ordinary bit of the place, picked up, is kept; what is not there is refused in the engine's own line. Behind a key that ships off. | **Yes** |

**Storage does not move, and neither do the handlers.** Items stay in packs, loose things stay entities, key items stay
on the character, and each verb keeps its own code.

**A word on a word.** Docs 66 and 67 call the new item a *trifle*. The code already uses `trifles` for something else: a
list of words that mark a thing as not one of the game's goods `[reader: engine/inventory.py 114]`. So in code the new
item is a **keepsake**. In this document "trifle" and "keepsake" mean the same item.

### 0.3 The limits every part must keep `[owner]`

- The engine decides every number and every change of state.
- The model is Gemma 4 12B on the player's own card; the least card is an RTX 3060 with 12 GB; the longest turn has 60
  seconds of model time.
- Several players at once is a goal, and every part must be ready for it now (section 0.6).
- No patch for a single scenario. No regular expression and no word list may decide what a line means.
- The dash character never appears in story text.

### 0.4 Words used here

| Word | Meaning |
|---|---|
| item | A record of the game's `Item` type: gear, a good, a raw material, and after this step a keepsake. |
| loose thing | A saved entity of kind `object`, made by a ruling. It lies in a place or is carried in hand. |
| key item | A story token on the character: it takes no pack slot and cannot be dropped or sold. |
| keepsake, trifle | An item with a name and no numbers: a pebble, a tuft of fleece. |
| pack | A character's carried items. |
| in hand | Loose things a character carries. They are not in the pack. |
| row | One entry of the turn's record (the ledger). |
| `say` | The sentence on a row that the narrator is told. A row with no `say` is never handed to a narrator. |
| told line | A line of the engine's own words that the player reads, from `data/rules/told.yaml`. |
| the reader | The model's job of reading the typed line into actions. |
| key | A setting in data that turns a new behaviour on. It ships off. |
| recording | A saved play session that the tests replay, comparing every row and the whole save. |
| actor | The id of the character who is acting. |

### 0.5 How to read the pseudocode

- It is written like Python but it is not Python. A name that is not defined here does what it says.
- `who` is always the id of a character. Nothing new reads "the player" as a record.
- `R[...]` is a number or word from `data/rules/inventory.yaml`. Every number lives in data.
- `MODEL.x(...)` is a call to the language model with its answer held to a closed form.
- `NEW` marks what this step adds to code that exists. `->` shows what a function gives back. `#` starts a comment.

### 0.6 Several players

Your rule `[owner, 2026-12-02]`: every step must be compatible with multiplayer, though it need not work for several
players yet. The project's eight rules `[code: doc 45 section 2.1]`, and how this step keeps each:

| The rule | Here |
|---|---|
| 1. The brief says whose each thing is | The table below; each feature's brief repeats it |
| 2. Take the id, and hand it on | Every new function takes `who`. New lines in an old handler read `self.player_of(self.acting)`. Old lines of old handlers are left, which the rule allows until a stage of their own. |
| 3. What is saved or recorded says whose it is | Every row of a move carries `of`. A keepsake taken records who took it. |
| 4. What someone knows is kept by character id | Nothing new is known in this step |
| 5. No state on a module | Nothing is kept on a module. A kept answer is saved in its place's own state. |
| 6. A view is built for a viewer's id | The reader's "in hand" list is built for the acting character |
| 7. New words add nothing to the debt | New told lines, and the new rows, do not say "you" or "the player" |
| 8. The second case is a second character | Each feature's test does it for a second character and checks the first's pack and hand are untouched |

| Thing | Whose it is |
|---|---|
| An item, a loose thing | Its holder's. Exactly one holder at a time. |
| A row of a move | The acting character's (`of`) |
| A kept answer about what a place holds | The place's. It is built from the thing's name and the place only, so it is the same whoever asks. |
| The day's limit on keepsakes from one answer | The place's: a pasture has only so many loose tufts, whoever takes them. Each taking records who. |
| The reader's list of what is in hand | The acting character's |

**Debts this step does not pay and does not add to** `[reader]`: older `say` texts speak of "the player"; `to_pack` adds
to the acting character's pack and its 28 callers pass no character id; `objects.drop` reads the current actor from a
global. **One thing to settle when several players are built:** a kept answer is looked for before the model is asked,
and the game's own kept rulings work the same way today `[code: engine/act.py 788]`. If two characters ask about the
same thing at the same moment, the first answer kept wins. How the host orders that is the host's design, for both.

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| The row of a move, with `of` and `moved` | What step 2's page checks read (doc 69), and what `move()` will write |
| `Item.came_from` | `origin` |
| `thing_reading` and `rule_on_thing` | A first, narrow `classify` and `rule_on`: the model says what a thing is, the engine rules |
| A place's kept `answers` | `KEPT_ANSWERS` |

**Not built here:** doc 67's one `move()`, and its one view of everything held. Both come when doc 67's rules replace the
handlers (its step 4). Each verb is written again then, once, and not twice.

---

## 1. What the game has today

A builder needs this to find their way. All of it is `[code]` or `[reader]`, in the worktree. Line numbers are close,
not exact: two readers found some off by one or two.

### 1.1 The three kinds of thing

| | Item | Loose thing | Key item |
|---|---|---|---|
| Type | `Item`, core/models.py 185 to 206 | an `Entity` of kind `object`, engine/objects.py | `KeyItem`, core/models.py 214 to 223 |
| Id | `uid` | `ref`, `object:<place>:<slug>` | `id` |
| Where it lives | `Character.inventory` (the pack), `Character.equipment` (worn), `PlayerState.stash` (the item box), a place's `ground` list, a person's `possessions` | the `entities` table: `state` here or carried, `place`, `owner` | `Character.key_items` |
| How many | 20 pack slots, 40 in the box; ground items vanish after 3 days | 6 lying in a place, 4 in hand, fading after 30 days untouched | no limit |
| Count | `quantity`; goods and raw materials stack | always one | always one |

An `Item` must have `uid`, `base` and `name`; `base` must be a row of `data/world/items.yaml`.

**An item's `uid` does not stay the same when it moves.** Adding an item to a pack copies it under a fresh `uid`
`[reader: engine/inventory.py 223]`. So a row cannot follow one item from move to move by its `uid`, today or after
this step.

### 1.2 Where a move is recorded today

| The move | Where, in scenes/inventory_actions.py unless said | Row today |
|---|---|---|
| Anything into a pack | `to_pack` 61. Called from 28 places in 13 files; callers read the `Stowed(kept, leftover, credited)` it returns | `gained` with `item`; no `of`, no `facts` |
| What did not fit | `to_pack` 78 to 85 | `left` with `item`; no `of` |
| A loose thing picked up | `take_object` 398; its carried branch at 426 | `carried` with `ref` and `facts`; no `of` |
| A loose thing whose name is a good | `take_object` 410 to 416: the entity goes and `to_pack` adds that good | `gained`, through `to_pack` |
| A loose thing set down | `drop_object` 437 | `left` with `ref` and `facts`; no `of` |
| An item set down | `on_drop` 451 | **none** |
| An item given to a person | `give_goods` 1044 | `given` with `of`, `to`, `item`, `count`, `lots`, `say`, **only on the compound path** (1077) |
| An item put in the box | `on_store` 1085 | **none** |
| An item taken from the box | `on_retrieve` 1102, through `to_pack` | `gained` |
| Goods sold | `finish_sale`, scenes/shop_actions.py 524 | **none for the goods**; the coin has one |
| A find on the road; a gift given back | scenes/road_actions.py 895; scenes/custody_return.py 350 | `gained`, written there and not by `to_pack` `[reader]` |

**Who reads these rows today** `[reader]`. A builder must leave each of them seeing what it sees now:

| Reader | What it reads |
|---|---|
| The narrator's request | The `say` of every row not yet `told` |
| `compound_turn.receipt_of`, scenes/compound_turn.py 47 | A `gained` row with a field `count` above zero counts as "moved" |
| `custody_return.past_events`, scenes/custody_return.py 47 to 60 | Saved `given` rows that carry `to` and `say` go into that person's later conversation |
| The fight's naming of a find, scenes/combat_scene.py 1728 | It rewrites the `say` of the find's `gained` row |
| The stand-in for a lost passage | A plain line for each untold row that has `facts` |
| The recordings, tools/rerun.py 443 and 448 | Every row exactly, and a hash of the whole save, which holds the saved rows |

Beside a row, most moves call `operation.transfer(actor, flow, name, row=None)` `[code: engine/operation.py 188]`.
A row handed to it is counted by its one reader as something the narrator has yet to be told `[reader:
engine/outcome_prose.py 156]`. **This step changes no call to it.**

### 1.3 Rows, refusals and told lines today

```
ledger.add(kind, facts=None, **fields) -> row        engine/ledger.py 87
    kind      one of the kinds declared at ledger.py 21 to 46, or it raises
    facts     labels only (what, who, amount), never ids
    say       the sentence the narrator is told; `told` is set once it has been
    rows live for one turn; an open operation keeps its rows, and those are saved (the last 200 operations)

self.refuse(say, needed_by_rest=None)                scenes/world.py 2851
    the player reads `say` as a note; a `refused` row is written with `of` and "NOT DONE, never show it done";
    the steps after it are halted when they rest on this one (for pick up: halted, unless they are all walks)

told.say(kind, n, **facts) -> text                   engine/told.py 12
    the n-th line of that kind in data/rules/told.yaml (n is usually the turn number; 0 gives the first)
```

### 1.4 What the reader is told

`interpret` gives the reader the pack, the key items, what lies on the ground here and the item box
`[code: scenes/world.py 4843 to 4873]`. It is not told what is in hand. A second reader's request is built as JSON in
`scenes/compound_routing.py` (`read`, near 403 to 421) with its own lists `[reader]`. I have not opened that function.

### 1.5 The pick-up rule's branch for goods `[reader]`

Before its last branch, `on_pick_up` refuses anything whose name matches one of the game's goods when none lies here
(486 to 489). The match is by words, and it also matches the names of **raw materials**: "wool" and "ash" are materials
`[reader: data/world/materials.yaml 359, 462]`. So "a tuft of wool" and "a handful of ash" are refused there, with "No
wool lies here to take", and never reach the last branch. A name the match finds as a material comes back marked
`material:` and is not among the catalogued goods `[code: survey A section 2]`.

### 1.6 Asking the model from inside a handler

A handler runs inside one transaction. A model task named under `asked_outside` in `data/rules/budget.yaml` is not
asked inside it: the first time the handler reaches the call, the operation is undone, the question is asked with no
transaction open, and the handler runs again from its start with the answer `[reader: engine/asked.py 129 to 147]`.

What follows for anyone writing such a handler:
1. **The request must be the same, byte for byte, on both runs.** So it is built only from what does not change between
   them.
2. **The undoing is signalled by raising `NeedAnswer`,** which is not an ordinary error. Catching `LLMError` does not
   catch it `[reader: engine/asked.py 48]`. A handler must catch nothing wider.
3. **In tests a stand-in answers for the model.** It fills a closed field with its first value `[reader: simlib.py 63]`.
   A test that wants another answer gives its stand-in a method named for the form, `a_ThingReading`, as the existing
   `a_ActRuling` does `[reader: simlib.py 143]`.

A new task also needs: a row in `budget.yaml` under `tasks`, its name under `asked_outside`, a reason in
`data/rules/audit_log.yaml`, a form in `llm/contracts.py`, and its name written as a literal at the call
`[code: survey C section 5]`.

**A neighbour that is not reused.** The game already has a task that asks whether a thing plausibly exists on a holder,
for stealing `[reader: scenes/law_actions.py 62 to 110]`. It is asked inside the transaction, which new calls may not
be; it judges worth, not takeability; and what it makes is a hidden record that becomes a key item. So this step adds a
task of its own.

---

## 2. What the engine keeps after this step

### 2.1 The row of a move (c217)

Every row that records a thing changing hands gains two things. **No field a row has today is changed, and no field
with a name the code already reads is added.**

```
NEW, on every row of a move:
    of     = the acting character's id                    (where the row has none)
    moved  = { "name": the thing's name,                  # items.display_name(item) | entity.name
               "n":    how many,
               "was":  "place:<id>" | "character:<id>" | "box:<character id>" | "unstated",
               "now":  "place:<id>" | "character:<id>" | "person:<id>" | "box:<character id>" | "sold" }
and where the row has no `facts` today:
    facts  = {"what": the thing's label}
```

- **`moved` is one new field under a name nothing reads.** The count is `moved.n`, not a field called `count`, because
  a field of that name on a `gained` row already means something to another reader (section 1.2).
- **`was` is "unstated" unless the caller knows.** `to_pack` learns it by one new argument, `was=None`. Four callers
  pass it: the ground branch of `on_pick_up` and the goods branch of `take_object` (the place), `on_retrieve` (the box),
  and c220's keepsake (the place). The other callers mint a new item and say nothing.
- **There is no `thing` id in it,** because an item's `uid` does not survive a move (section 1.1).

Rows that are new, for the four moves that leave none today. **Each is written with no `say`.** A row with no `say` is
never handed to a narrator, and the reader that feeds gifts into later talk takes only rows that have one. So no
request the model is sent changes.

| The move | New row |
|---|---|
| An item set down | `left`, with `of`, `moved`, `facts` |
| An item given, off the compound path | `given`, with `of`, `moved`, `facts`; no `to` and no `say` |
| An item put in the box | `stored` (a new kind), with `of`, `moved`, `facts`. `moved.n` is what stayed in the box, less anything a full box sent back. |
| Goods sold | `sold` (a new kind), with `of`, `moved` (`now: "sold"`), `facts` |

And one fix so a name does not go stale: where the fight renames a find and rewrites its row's `say`, it rewrites
`facts.what` and `moved.name` too (scenes/combat_scene.py 1728).

### 2.2 An item says where it came from (c219)

```
Item gains ONE field:
    came_from: dict = {}        # {"place": place id, "name": the place's name then, "how": found | made | bought | given | looted}
                                # left out of the save when empty
```

- **"Left out of the save when empty"** is a pattern the code has: a person's `possessions` and two fields of a place's
  state are declared with `exclude_if`, and the save writes the whole model `[reader: npc/models.py 147;
  storage/campaign.py 64, 66, 1133]`. Declared the same way, the new field changes no item that exists today.
- It is not the existing `origin` (the beast a cut of meat came from) nor `source` ("your own work" on crafted gear).
- In this step only a keepsake is given a `came_from`.

### 2.3 The keepsake base (c219)

```
data/world/items.yaml, one row at the END:
    - {id: keepsake, name: keepsake, slot: none, base: 0, price: 0, tags: [keepsake]}

inv.make_keepsake(name, came_from) -> Item:
    return Item(uid=streams.new_id(10), base="keepsake", name=name, came_from=came_from)

inv.is_keepsake(item) -> yes | no:    "keepsake" in items.base_of(item).tags
```

It has the shape of the two bases with no numbers that are already there, and goes at the end because one test takes
the first base that is neither weapon nor jewelry `[reader: items.yaml 105 to 106; sale_settles_822_test.py 59]`.

Four places would misname or misprice it today, and each gets one line that asks `is_keepsake` `[reader]`:

| Where | Today, for an item with no numbers | After |
|---|---|---|
| `items.price` | 1 copper (it is floored at 1) | 0 |
| `items.summary` | "trade good" | "a keepsake, picked up at {came_from.name}" |
| `inv.category` | "armor" | "keepsake"; and `category_word` gives "keepsakes" |
| `ui/console.py` pane | in the Gear group, with a value of 1 copper | its own group "Keepsakes", no value shown |

And two verbs get a guard:
- **No one buys it.** `shop_actions.buys()` answers no for a keepsake **before** it looks at what a role buys. Three
  roles buy "any" (tinker, quartermaster, merchant), and would otherwise pay 1 copper `[reader: shop_actions.py 167]`.
- **It cannot be equipped** (c216).

**A keepsake does not stack.** The game's stacking test compares base, good, material and rarity only
`[reader: inventory.py 184]`, so letting keepsakes stack would merge a pebble with a tuft of fleece.

### 2.4 A place's kept answers (c220)

```
the place's saved state (PlaceState, storage/campaign.py) gains ONE field:
    answers: list[dict] = []           # left out of the save when empty, as two of its fields already are

answer
    key        act.words_key(name)     # engine/act.py 325. "a tuft of the fleece" -> "tuft of fleece"
    is         keepsake | not_here
    reason     for not_here: worth | fixed | effort | absent
    reading    the model's three answers, as given                   (section 4.1)
    minute     when it was first ruled
    used       when it was last used
    taken      [{"minute": m, "by": character id}]: each keepsake made from it in the last day

answers.kept(state, name) -> answer | none
answers.keep(state, name, answer)        # drops answers unused for R["answers"]["days"], keeps the newest
                                         # R["answers"]["per_place"]; drops `taken` entries older than a day.
                                         # It changes `state` only. The caller saves the place.
```

It is saved with its place, so two places never write the same record, and it is the place's whoever asks.

**Why not the game's kept rulings.** The game keeps a ruling so asking again does not roll again, but **by character**,
under a key that includes every loose thing lying in the place `[code: engine/act.py 403 to 444]`. What a place holds
must be the same for every character, and must not be forgotten when someone drops a stick there.

### 2.5 The numbers, all in data/rules/inventory.yaml

```
keepsakes:
    on: false                 # the key of c220
    a_day: 6                  # the most keepsakes one kept answer gives in any 24 hours, to everyone together
    name_chars: 40
answers: {per_place: 16, days: 60}
```

The values are examples. Each is checked at startup by `engine/data_check.py`.

---

## 3. A thing in hand (c218)

A new module, `engine/holding.py`, holds two small functions. It asks no model and writes nothing.

```
in_hand(ws, who) -> [Entity]:          objects.carried(ws.store, who)
move_fields(of, name, n, was, now) -> dict:      {"of": of, "moved": {"name": name, "n": n, "was": was or "unstated", "now": now}}
                                                 # used by c217 so every site writes the same shape
```

### 3.1 Showing

Today `on_show` looks at key items, then the pack. A thing in hand is added in the order `on_drop` already uses for the
same question: **a thing in hand named in full comes first; a thing in hand that only shares a word comes last**
`[reader: inventory_actions.py 457 to 462; the full-name test is self.carried_named, 431]`.

```
on_show(intent, text):                                # scenes/inventory_actions.py 275
    words = intent.item or text
    NEW:  e    = self.carried_named(words)                                   # in hand, named in full
          key  = none if e else self.find_key(words)                         # as today
          item = none if (e or key) else inv.find(pack of the actor, words)  # as today
    NEW:  if not (e or key or item):
              e = objects.find(holding.in_hand(ws, actor), words)            # in hand, sharing a word: last
    if not (e or key or item):
        self.refuse("You don't have that to show.");  return                 # as today

    thing = key:   key.name + " (" + key.description + ")"                   # as today
            item:  items.display_name(item) + " (" + items.summary(item) + ")"       # as today
    NEW:    e:     e.name + " (" + e.data["what"] + ")", or e.name alone when it has no such sentence
    ... the rest as today ...
```

The order matters because the pack's matcher counts a word inside a longer word: "stick" is found in "candlestick"
`[reader]`.

### 3.2 Giving and using do not mistake it for a pack item

Today "give Corwyn the rope ladder", with the ladder in hand and rope in the pack, gives away the rope
`[reader: give_goods looks only in the pack, 1052]`. A loose thing cannot be given or used as an item. So:

```
in give_goods (before it looks in the pack) and in on_use (before it looks in the pack):
    NEW:  if self.carried_named(intent.item or text) is not none:
              self.refuse(told.say("in_hand_only", turn));  return
```

One new kind of told line, `in_hand_only`, for example: "That is carried in hand. It cannot be handed over or used that
way." You read it first.

### 3.3 The reader is told what is in hand

```
in scenes/world.py interpret():
    NEW:  in_hand = [e.name for e in holding.in_hand(ws, actor)]
          passed to the request as a keyword argument, in_hand=None by default

in scenes/world_prompts.py, the reader's request gains one line, ONLY when in_hand is not empty:
    IN YOUR HANDS (may be shown, set down, or used in what you do): {in_hand}

in scenes/compound_routing.py, the second reader's request:
    NEW:  the same names under one new key, beside its keys for the pack and the ground, ONLY when not empty,
          with the same sentence where it explains its keys
```

- Written only when something is in hand, it leaves every existing recording's requests as they are.
- The line says what can be done with such a thing, because the reader's standing instructions for "show" and "drop"
  speak only of the pack and key items `[reader: engine/actions.py 109, 115]`. Changing those would change every
  recorded request, so they are left.
- **The builder opens the second reader's function first.** I have not read it, and its key names are theirs to match.

---

## 4. "What is this thing?" (c220)

This is the only part that asks the model. It is doc 67's rule in small: **the model says what the thing is; the engine
rules.**

### 4.1 What the model is asked

```
MODEL.thing_reading(name, place) -> ThingReading:               # one short call, asked outside the transaction
    # shown to it: the thing's name as the reader gave it; the place's name, its type, and its biome when it has one.
    # NOT shown: the typed line, and no page. So the request is the same whoever asks, and on both runs.

ThingReading                  # three closed answers. The FIRST value of each is the one that keeps nothing.
    which            game_good | no_family
                     # game_good: coin, a weapon, gear, food, a tool, a crafting material in a useful amount,
                     #            anything of worth or use, anything someone owns
                     # no_family: an ordinary worthless bit of a place: a stone, a stick, a leaf, a tuft of wool, ash
    plausible_here   no | yes        # would such a bit ordinarily be found in a place like this?
    takeable         not | with_effort | freely
                     # not: fixed, part of something, or too big.  with_effort: it must be broken, cut or pried off first
```

Its instructions carry the judgment the narrator is given today in `SCENERY_PICKUP` `[reader: scenes/world_prompts.py
128 to 131]`, split into those three questions.

### 4.2 What the engine rules

```
rule_on_thing(r) -> (is, reason):
    if r.which == game_good:          return (not_here, worth)     # the game's goods come from its tables
    if r.takeable == not:             return (not_here, fixed)
    if r.takeable == with_effort:     return (not_here, effort)    # until an improvised act can free it
    if r.plausible_here == no:        return (not_here, absent)
    return (keepsake, none)
```

### 4.3 The whole of it

```
what_is_here(state, name, now) -> answer | "no_more":        # `state` is the place's state, loaded by the caller
    a = answers.kept(state, name)
    if a is none:
        r = MODEL.thing_reading(name, the place)             # raises LLMError if the model fails after its retries
        (is, reason) = rule_on_thing(r)
        a = answer(key=act.words_key(name), is, reason, reading=r, minute=now, used=now, taken=[])
    a.used = now
    answers.keep(state, name, a)                             # the caller saves the place
    if a.is == keepsake and (the entries of a.taken within the last 1440 minutes) >= R["keepsakes"]["a_day"]:
        return "no_more"
    return a
```

"A day" is any 24 hours. With `a_day` at 6, six takings are given and the next is refused until the oldest of them is a
day old. It counts everyone's takings together: it is the place that runs short.

---

## 5. The pick-up rule after this step

Two things change, both only when the key is on: a name that matches a raw material and no catalogued good is no longer
refused by the goods branch; and the last branch asks, rules and keeps.

```
on_pick_up(intent, text):                                    # scenes/inventory_actions.py 475
    ... as today, in today's order:
        a bound reference from the reader (476) | an item on the ground (480) | a coin word (481)
        | a loose thing lying here (484) ...

    good = inv.is_good(intent.item or "")                    # as today (486)
    NEW: on  = R["keepsakes"]["on"]
         raw = good and good not in inv.GOODS                # the match is a raw material's name, not a catalogued good
    if good and not (on and raw):                            # one of the game's goods, named, and none here
        self.refuse(told.say("none_here", turn, thing=inv.good_name(good)));  return           # as today

    # the last branch: nothing the game holds (491)
    if not on:
        self.narrate(SCENERY_PICKUP ...);  return            # key off: exactly as today

    NEW:
    name = (intent.item or "").strip()
    if not name:
        self.refuse(told.say("not_taken_unsure", turn));  return        # the reader named no thing: never the typed line
    who   = self.acting
    place = self.player_of(who).location
    state = self.store.load_place(place)
    try:
        a = what_is_here(state, name, now)                   # section 4.3
    except LLMError:                                         # and nothing wider
        self.refuse(told.say("not_taken_unsure", turn));  return
    if a == "no_more":
        self.store.save_place(state);  self.refuse(told.say("not_taken_no_more", turn));  return
    if a.is == not_here:
        self.store.save_place(state);  self.refuse(told.say("not_taken_" + a.reason, turn));  return

    a.taken.append({"minute": now, "by": who})
    self.store.save_place(state)                             # the place is saved BEFORE to_pack: to_pack loads and
                                                             # saves the place itself when the pack is full
    label = keepsake_name(name)
    item  = inv.make_keepsake(label, {"place": place, "name": the place's name, "how": "found"})
    self.to_pack(item, was="place:" + place)                 # the game's one way into a pack; it writes the row
    save the character
    self.narrate("The player picks up " + label + ".", text) # the event sentence this handler already uses (498)

keepsake_name(name):   the name without a leading "a", "an", "the", "some" or "my", cut to R["keepsakes"]["name_chars"]
```

- **A material's name goes to the question.** "A tuft of wool" matches the material wool. With the key on it is no
  longer refused outright; the model says whether it is a bit of the place or a useful amount of the material, and the
  engine rules. A catalogued good ("a torch") is still refused by the goods branch, as your ruling has it: "catalogued
  goods must be carried and trifles can be supplied by the place" `[owner: review Q34]`.
- **One item for one taking.** "I pick up three pebbles" makes one item named "three pebbles", in one slot. The
  reader's count for a pick-up is not read by the game today `[reader: engine/actions.py 110]`, and this step does not
  start reading it.
- **The refusal is the engine's own line,** by the same call the goods branch uses. The player reads it, a `refused` row
  says "NOT DONE, never show it done", and the check that holds the narrator's passage to the transfers sees it
  `[code: engine/outcome_prose.py 128 to 142]`. Doc 66a left "not taken" to an instruction to the narrator.

The new told lines, in `data/rules/told.yaml`, three for each kind, picked by the turn's number. **You read them before
they ship.** They do not say "you", and they name no thing: the game's rule is that such a line never repeats the typed
words `[code: inventory_actions.py 488, the comment of f680]`.

| Kind | An example, for you to replace |
|---|---|
| `not_taken_worth` | "That is not lying loose for the taking." |
| `not_taken_fixed` | "That is not something to be picked up and carried off." |
| `not_taken_effort` | "That will not come away without work." |
| `not_taken_absent` | "There is nothing like that here." |
| `not_taken_no_more` | "There is no more of that to be had here today." |
| `not_taken_unsure` | "Nothing comes of reaching for that just now." |

A refused pick-up halts the steps after it unless they are all walks. That is what a refused pick-up does today; it is
your question 7.

---

## 6. Cases walked through

### 6.1 "Pocket a tuft of the fleece for the shepherd." Key on. Then: "Show Corwyn the tuft."

```
reader ->   pick_up, item "a tuft of the fleece"
on_pick_up: no bound reference; nothing on the ground matches; no coin word; no loose thing; no good or material named
            the pasture's state is loaded; no kept answer under "tuft of fleece"
              thing_reading -> which no_family; plausible_here yes; takeable freely
              rule_on_thing -> keepsake
            taken = [{minute, by: Nell}];  the pasture is saved, with its answer
            make_keepsake("tuft of the fleece", {place: pasture, name: "the high pasture", how: found})
            to_pack(item, was="place:pasture"):
                row gained: item=<uid>, say as today, and NEW of=Nell,
                            moved {name "tuft of the fleece", n 1, was "place:pasture", now "character:nell"},
                            facts {what "tuft of the fleece"}
page ->     the narrator's passage of her picking it up. The pack pane shows it under Keepsakes.

next turn
reader ->   show, item "the tuft", target Corwyn         (the reader's pack list holds "tuft of the fleece")
on_show:    not in hand by full name; no key item; in the pack -> the keepsake
            Corwyn is told: "[They show you tuft of the fleece (a keepsake, picked up at the high pasture).]"
```

### 6.2 The same line, key off

```
on_pick_up: as today. The narrator is given SCENERY_PICKUP; nothing is kept; no row; no question is asked.
```

### 6.3 "I scrape up a handful of ash." Key on, at an inn's hearth.

```
is_good("a handful of ash") -> a raw material's name (ash, the wood), not a catalogued good
key on: it is not refused there
thing_reading -> which no_family; plausible_here yes; takeable freely     -> a keepsake "handful of ash"

"I take a bar of iron" at a smithy:  a material's name again; the model says game_good -> (not_here, worth)
"I pick up a torch" where none lies: a catalogued good -> refused by the goods branch, as today, with no question
```

### 6.4 "I take the sword hanging on the wall." Key on, at an inn.

```
thing_reading -> which game_good; plausible_here yes; takeable freely
rule_on_thing -> (not_here, worth)
refuse:          the player reads "That is not lying loose for the taking."
                 row refused, of=the character, "NOT DONE, never show it done"
the inn's answers: "sword hanging on wall" = not_here. Asked again by anyone in those words: no model call.
```

### 6.5 A stick made by a ruling: picked up, shown, not given away by mistake

```
"pick up the stick":           today's branch for a loose thing
                               row carried, now also with of and moved {name "the stick", n 1, was "place:...", now "character:..."}
the reader's next request:     IN YOUR HANDS (may be shown, set down, or used in what you do): the stick
"show the innkeeper the stick I'm carrying":
                               carried_named finds the stick in hand first, though a candlestick is in the pack
                               "[They show you the stick (a straight ash stick, as long as an arm).]"
"give the innkeeper the stick": carried_named finds it in hand -> refused: "That is carried in hand. It cannot be
                               handed over or used that way." The candlestick stays in the pack.
```

Before c218 the showing ended in "You don't have that to show.", and the giving gave away the candlestick.

### 6.6 A second character at the same pasture

```
Aldric: "I take a tuft of the fleece."     the pasture's kept answer: no model call; a keepsake in HIS pack;
                                           row of=Aldric; taken gains {minute, by: Aldric}
Aldric: "I pull some wool off the thorns." another name, another key: the model is asked again            (section 8)
Nell's pack is untouched. Once six tufts have been taken in a day, by anyone, the next is refused.
```

### 6.7 A full pack

```
the pasture is saved with its answer and the taking
to_pack: the keepsake does not fit: to_pack loads the place afresh, leaves the keepsake on its ground, and saves it;
         a `left` row says never to show it taken
```

### 6.8 "I grab a handful of sand." Then: "I throw the sand in his eyes."

```
line 1:  a keepsake "handful of sand" in the pack
line 2:  an improvised act. Its ruling does not look in the pack, so it may make its own sand, and the keepsake
         stays in the pack afterwards.                                                             (section 8)
```

---

## 7. How to build it

**Nothing is built until you say so, and until the gates of section 9 are answered.** Each feature is one commit on the
trial branch, with its test written first and run narrow. The full suite runs before each commit. Any edit under `data/`
moves the data's key, so each feature that edits data ends by re-stamping the recordings and the fight fixtures, last,
by the `rebless` skill.

### c216. A thing with no slot cannot be equipped

| File | Change |
|---|---|
| `engine/equipment.py` | `check` (42 to 54) gives a reason for a thing whose base has no slot. It is called by `equip` and by two places in `scenes/gear_actions.py` (58, 101), each of which shows whatever reason it gives `[reader]`. `check` gives back a plain string and has no turn number, so the reason is `told.say("no_slot", 0)`: the first line. |
| `data/rules/told.yaml` | One kind, `no_slot`, one line that does not say "you". You read it first. |
| `tools/sim/no_slot_c216_test.py` | A good and a raw material cannot be equipped by the typed command (`on_equip`, which reaches `equip`); the pane does not list them, and a forged pane command for one is refused the same way; the worn gear and the pack are as they were; a real piece of gear still equips; the same for a second character |

Builder: `builder`.

### c217. Every move leaves a row that says whose it was

| File | Change |
|---|---|
| `engine/ledger.py` | Two kinds added: `stored`, `sold` |
| `engine/holding.py` (new) | `move_fields` |
| `scenes/inventory_actions.py` | `to_pack`: the argument `was=None`; `of`, `moved` and `facts` on its `gained` and `left` rows. `take_object`: `of` and `moved` on its `carried` row; its goods branch passes `was`. `drop_object`: `of` and `moved`. `on_drop`: a `left` row for an item. `give_goods`: on the compound path, `moved` on its row; off it, the new row. `on_store`: a `stored` row. The ground branch of `on_pick_up` and `on_retrieve` pass `was`. |
| `scenes/shop_actions.py` | `finish_sale`: a `sold` row |
| `scenes/road_actions.py` (895), `scenes/custody_return.py` (350) | `of` and `moved` on the `gained` rows they write themselves |
| `scenes/combat_scene.py` (1728) | Where a find's `say` is rewritten, `facts.what` and `moved.name` are too |
| `tools/sim/move_rows_c217_test.py` (new) | Below |
| the recordings | Re-stamped, on purpose (below) |

Tests, written first:

| | It shows |
|---|---|
| 1 | Each move of section 1.2 leaves exactly one row with `of` and `moved` right |
| 2 | Every field a row had before is still there with the same value, and no row has gained a field named `count` |
| 3 | The four new rows have no `say`. For each of those moves the narrator's request is byte for byte what it was. |
| 4 | After an item is given off the compound path, that person's next conversation request is byte for byte what it would have been (`past_events` does not take the new row) |
| 5 | A compound line's receipt reports what it reported before |
| 6 | The calls to `operation.transfer` are what they were: the same count, the same arguments |
| 7 | A pack with no room: `gained` for what went in, `left` for what did not, each with its `moved` |
| 8 | A box with no room: the `stored` row's `moved.n` is what stayed |
| 9 | A find renamed after a fight: its row's `facts.what` and `moved.name` are the new name |
| 10 | A second character sets a thing down: the row's `of` is theirs; the first character's pack and hand are untouched |

**The recordings will differ, and that is the change.** They compare every row and a hash of the whole save, which
holds the saved rows. Every recording with loot, a purchase, a pick-up or a drop gains fields. The builder replays each
first and checks that **only** these differ: `of`, `moved`, `facts` on `gained` and `left`, and the four new rows.
Anything else is a fault to stop on. Then they are re-stamped by the `rebless` skill, and the commit says so.

One thing a player may see: when a passage cannot be written at all, the game prints a plain line for each untold row
that has `facts`. `gained` rows now have them, so that line now names the thing.

Builder: `complex-builder` (it touches the turn's record and the recordings).

### c218. A thing in hand

| File | Change |
|---|---|
| `engine/holding.py` | `in_hand` |
| `scenes/inventory_actions.py` | `on_show` (section 3.1); the guard in `give_goods` and `on_use` (section 3.2) |
| `data/rules/told.yaml` | `in_hand_only`, read by you first |
| `scenes/world.py`, `scenes/world_prompts.py`, `scenes/compound_routing.py` | The readers are told what is in hand, only when something is (section 3.3) |
| `tools/sim/in_hand_c218_test.py` (new) | A loose thing in hand is shown, and the person's request holds its name and what it is; with a pack item whose name contains the same word, the thing in hand named in full still wins; giving or using a thing in hand named in full is refused and the pack is untouched; with nothing in hand both readers' requests are byte for byte what they were; a second character's hand is not in the first one's request |

No test covers showing today `[code: survey S1 section 12]`, so this one also pins showing a pack item and a key item.

Builder: `builder`.

### c219. A keepsake is an item with no numbers

| File | Change |
|---|---|
| `core/models.py` | `Item.came_from`, left out of the save when empty |
| `data/world/items.yaml` | The `keepsake` row, at the end |
| `engine/inventory.py` | `make_keepsake`, `is_keepsake`; `category` and `category_word` |
| `engine/items.py` | `price` 0; `summary` |
| `scenes/shop_actions.py` | `buys()` answers no for a keepsake before anything else |
| `ui/console.py` | The pane's group "Keepsakes", and no value shown |
| `tools/sim/keepsake_c219_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A keepsake made by `make_keepsake` and put in a pack is there after a save and load, with its `came_from` |
| 2 | An item that existed before has the same saved bytes as before |
| 3 | It can be shown (the request holds "a keepsake, picked up at ..."), given, set down, picked up again by name, stored and fetched |
| 4 | No one buys it, at each of the three roles that buy "any"; it cannot be equipped; its price is 0; it is in its own pane group with no value |
| 5 | Two keepsakes of different names do not merge |
| 6 | A second character's keepsake is in that character's pack only |

Nothing can make a keepsake in play yet: only the test does. So a player sees no change from c219. One list elsewhere
gains the word: the pack's known names for an experimental reader `[reader: scenes/pack_observation.py 17]`.

Builder: `builder`.

### c220. An ordinary bit of the place, picked up, is kept (behind the key)

| File | Change |
|---|---|
| `llm/contracts.py` | `ThingReading`, three closed fields, each with the value that keeps nothing first |
| `scenes/world_prompts.py` | The question's instructions |
| `engine/answers.py` (new) | `kept`, `keep`, `rule_on_thing` |
| `storage/campaign.py` | `PlaceState.answers`, left out when empty |
| `scenes/inventory_actions.py` | The goods branch and the last branch of `on_pick_up` (section 5); `what_is_here`; `keepsake_name` |
| `data/rules/budget.yaml` | The task under `tasks` (required, about 10 answer tokens) and under `asked_outside` |
| `data/rules/audit_log.yaml`, `sampling.yaml`, `guard.yaml` | A reason; its temperature; its name among the tasks whose answer is a reading |
| `data/rules/inventory.yaml`, `engine/data_check.py` | The numbers of section 2.5, checked at startup |
| `data/rules/told.yaml` | The six kinds of section 5, three lines each, read by you first |
| `tools/sim/kept_bit_c220_test.py` (new) | Below. Its stand-in has an `a_ThingReading` method that gives the answer each case sets. |

| | It shows, key on unless said |
|---|---|
| 1 | In a wild place a tuft of fleece picked up is a keepsake in the acting character's pack, with the place in `came_from`, and a `gained` row whose `moved.was` is the place |
| 2 | The same for pebbles on a road, and for a handful of ash at an inn, whose name matches a raw material: cases other than the one that found the fault |
| 3 | A raw material's name the model calls a game good is refused; a catalogued good is refused by the goods branch with no question asked |
| 4 | Each ruling that keeps nothing (worth, fixed, effort, absent) leaves the pack as it was, writes a `refused` row for that character, and prints a line of its kind |
| 5 | The same thing reached for twice at one place asks the model once, a no included; a second character there gets the kept answer; another place asks again; past its days it asks again; a place holds no more answers than its cap |
| 6 | Six takings are given and the seventh is refused, whoever takes them; when the oldest is a day old one more is given; `taken` holds who took each, and no entry older than a day |
| 7 | The question is asked with no transaction open, and its request is byte for byte the same on both runs, and the same for a second character |
| 8 | The model failing: nothing is kept, no answer is kept, and the player reads the line for it. The handler does not swallow the signal that undoes the operation. |
| 9 | The reader naming no thing: refused with no question asked; the typed line never becomes a name |
| 10 | A full pack: the keepsake lies on the place's ground, and the place's kept answer and its taking are both still there |
| 11 | A bound reference, a coin word and a loose thing are still handled by the earlier branches |
| 12 | With the key off: a picked-up rock is narrated and nothing is kept; "a tuft of wool" is refused as today; no question is asked |
| 13 | "Show" reaches the keepsake on the next turn |
| 14 | A place that was never asked about has the same saved bytes as before |

**Tests that must not move,** because the key ships off: `scenery_test`, `objects_592_test`, `pickup_goods_677_test`,
`refused_thing_839_test`, `repair_keeps_843_test`, and every other test on the trial branch that mentions a pick-up.
They change in the later feature that turns the key on.

**Tree-wide tests to run by name,** because c220 adds a model task, data and a saved field: `prepared_470_test` (the new
task must stay out of its list), `owned_state_633_test`, `row_keys_622_test`, `intent_fields_646_test`,
`budget_data_459_test`, `data_check_once_776_test`, `imports_514_test`, `acting_character_630_test`, `actor_632_test`.

Builder: `complex-builder`.

### The key, and the bar for turning it on

With the key off, c220 changes nothing a player sees. A later small feature turns it on, after a measured run on your
card in a window you give. The cases, their labels and this bar are committed before the window.

- Cases are named things, each with its place. Half from the records, half written by a session that has not seen this
  document. At least ten have a name that matches a raw material. Two readers label each of the three answers blind.
  Where they disagree, the case is set aside and reported apart. At least 40 agreed keepsakes and 40 agreed not.

| | Bar |
|---|---|
| A true keepsake the engine refuses (an honest line not honoured) | no more than 4 of 40 |
| Coin, gear, a useful amount of a material, or a thing someone owns, that becomes a keepsake | no more than 2 of 40 |
| Each of the three answers, against its label | reported for each; no bar of its own |
| The same ruling on a second seed | at least 9 in 10 |
| The question's median time on your card | no more than 0.6 s |
| **The control, key off:** the same keepsakes through today's path, a blind reader counting passages that show a taking | reported beside the first row: it is today's fault rate |
| **Live, key on:** passages that show a taking after a refusal | none, in at least 20 such turns |

The three answers are labelled apart so that the cases stay useful when the question grows into doc 67's wider one.

---

## 8. What it leaves open

### 8.1 One function that moves a thing

The first draft lifted the bodies of seven handlers into one `move()`. A reader with the code open found why that is
not a lift `[reader]`:

- Those handlers hold branches my survey did not show: references bound by an experimental reader; a refusal for things
  with a physical position; salvage on dropping; the "named in full" rule; a "that is already in your pack" answer; and
  in giving, a check of whether the gift was authorized, a notice to witnesses, and steps for contracts, coin and key
  items.
- `to_pack` is called from 28 places, and its callers read what it returns.
- The counts differ by verb: storing takes "as many as there are", giving asks how many.

So one `move()` waits for doc 67's step 4, where each verb is written again as a rule. What this step gives toward it
is the row every move must write (section 2.1).

### 8.2 The rest

- **A row cannot follow one item from move to move.** An item's `uid` changes when it enters a pack. A row says what
  kind of thing moved and how many, not which one.
- **Where a minted item came from is "unstated"** on its row. Only four callers say.
- **A kept answer is found by the thing's name.** "A tuft of fleece" and "some wool off the thorns" are asked apart, and
  could be ruled differently.
- **The page is not evidence.** If the narrator showed something that would not ordinarily be in such a place, the
  engine still refuses it. That is your question 3.
- **A keepsake takes one of the pack's 20 slots,** and keepsakes do not stack. "Three pebbles" is one item.
- **A loose thing cannot be given, used as an item, or stored.** It is refused in a line of its own, not mistaken for
  something else.
- **A thing an act's ruling makes still lands on the ground,** to be picked up on the next line.
- **"I pick up sand and throw it."** The ruling for the throw does not look in the pack `[code: survey C section 3]`, so
  the keepsake is not used up. Doc 67's steps 4 and 6 mend that.
- **A piece that must be broken or cut off** is refused until an improvised act can free it (doc 67 step 6).
- **One line naming two things** ("the badge and the strange stone") is the reader's to split into two steps. If it does
  not, only the better match is acted on, as today.
- **A key item whose name shares a word** with a keepsake is found first when showing, as today.
- **A dropped keepsake is gone after 3 days,** as any dropped item is.
- **Finding a thing still compares words.** Doc 67's list of codes replaces that.

---

## 9. Yours to decide

| | The decision | What I recommend, and why |
|---|---|---|
| 1 | **May "keep nothing" change?** Three tests pin today's behaviour on purpose. I found no ruling of yours behind it. | Yes. It is the cause of the fleece. |
| 2 | **Which tree?** | The trial branch, then ported after your review. The main folder has uncommitted work. |
| 3 | **Does a thing the page showed count as there?** Doc 67's question 1. | Yes, as a later piece of its own. Your row "What has been shown is not state" pulls the other way. Not in this step either way. |
| 4 | **Inside doc 42 or outside it?** Doc 42's scope is frozen and its step 5 covers nearby ground. | Outside, on the trial branch, with the bar written here. |
| 5 | **Who builds?** This session writes documents only. | Lift that for these five features, built by the builder agents, each diff read by the goals reviewer before its commit. |
| 6 | **The new words.** Seven kinds of told line; the pane's word "Keepsakes"; c216's one line. | You read them first. |
| 7 | **A refused pick-up halts the later steps** (unless they are walks), as it does today for a named good. Doc 66a had the line go on. | Halt, as the branch above it does. One behaviour for one kind of refusal. |
| 8 | **Should keepsakes have room of their own** (say 8) and not take pack slots? Doc 66's question 2. | Not in this step. It touches every place that asks whether a pack has room. |
| 9 | **Re-stamping the recordings in c217.** Your rule is never to re-record one to make a test pass. Here the rows themselves are what changes. | Allow it for c217, with the builder first showing that nothing but the named fields and rows differs. **Decided 2026-12-02: allowed, on that condition.** |
| 10 | **A raw material's name goes to the question** when the key is on, where today it is refused as a good. | Yes. Otherwise ash, wool, bark and the like can never be a keepsake. A catalogued good is still refused, by your Q34. **Decided 2026-12-02: yes.** |
| 11 | **The day's limit is the place's, for everyone together.** | Yes: it is the place that runs short. Each taking records who, so a limit for each character could be added without a new shape. |

---

## 10. What changed from doc 66a, and why

| Doc 66a | Here | Why |
|---|---|---|
| Two features: the equip guard, and the kept trifle in one piece of thirteen files | Five features; four need no model | You asked for the first step to stand without the model. One clause a feature. |
| Rows as they are | Every move leaves a row that says whose it was, what moved and how many | Step 2's checks read these rows; multiplayer rule 3 |
| A thing in hand still cannot be shown | It can; the reader is told of it; and it is not mistaken for a pack item | The same fault as the fleece, for things a ruling made |
| The model answers one of four words, and that is the verdict | The model answers three small questions; the engine rules | Doc 67: the model names, the engine rules |
| "Not taken" is an instruction to the narrator | The engine refuses in its own line | A narrator told what happened has still written otherwise |
| Where it came from: the place's name, in `source` | `came_from`, with the place's id | `source` already means "your own work" |
| A store of kept answers for pick-ups | Each place keeps its own `answers` | It is the place's; and two places never write one record |
| The question is shown a piece of the last passage | It is shown the name and the place only | The page is one character's; the answer is the place's |
| Nothing about names that match a raw material | They go to the question when the key is on | Without it the feature could not work for ash or wool |
| The item is called a trifle in code | A keepsake | `trifles` already names a word list |
| A refused pick-up lets the line go on | It halts as a refused pick-up does today | One behaviour; your question 7 |

---

## 11. How far to trust this

- **It is my own design, in its third draft.** Each earlier draft was found wanting by a reader with the code open.
- **Nothing here is measured.** Whether the model answers the three questions well is what the bar of section 7 is for.
- **I have not opened** the second reader's request (section 3.3), the handlers' bodies beyond the pick-up rule, or the
  functions that read the rows (section 1.2). Those facts are the readers'.

### 11.1 The first reader, on the first draft

One reader (Opus) with the draft and the code, and none of the project's other writing. They checked 23 claims (16
right, 3 not quite, 4 wrong) and walked nine player lines. **Verdict:** c216 yes; c219 yes; c218 mostly; c217 no; c220
no.

What it changed: the handlers' bodies are left alone, where the first draft lifted seven of them into one function; the
re-stamp of the recordings is planned; "did the page show it" is gone, because it put one character's evidence in the
place's answer; each place keeps its own answers; the handler catches only the model's failure; showing looks in the
hand first for a thing named in full; the code's own word `trifles` is not reused.

### 11.2 The second reader, on the second draft

A second reader (Opus), the same way. They checked the first reader's corrections one by one and walked ten new lines.
**Verdict:** c216 yes; c219 yes; c218 yes, barely; **c217 no; c220 no.**

| Found | What was done |
|---|---|
| A name that matches a raw material ("wool", "ash") is refused as a good before the new branch is reached, so two of my own cases could not pass | Such a name goes to the question when the key is on (sections 1.5, 5; question 10) |
| The place was saved after `to_pack`, from a stale copy, which would erase a keepsake left on the ground by a full pack | The place is saved before `to_pack` (section 5; test 10) |
| A new field named `count` would change what a compound line's receipt reports | The count is inside `moved`; no field with a name the code reads is added (section 2.1; tests 2, 5) |
| The new row for a gift would be fed into that person's later conversation | The new rows have no `say`, which that reader requires (section 2.1; test 4) |
| An item's `uid` changes on entering a pack, so a row's `thing` could not follow it | No id is recorded; the limit is stated (sections 1.1, 2.1, 8.2) |
| "From where" was recorded as "new" for a rope that lay in the place, and for 26 callers that do not say | "unstated" unless the caller knows; four callers say (section 2.1) |
| Two other places write `gained` rows themselves; the fight's renaming would leave the new fields stale; a sale's goods go nowhere | Each is listed and handled (sections 1.2, 2.1, 7) |
| The recordings also compare a hash of the whole save | Said, with the rows (section 7) |
| The second reader's request is JSON, and I had not said how the new list reaches it | Said, and marked as unread by me (section 3.3) |
| Giving a thing in hand gave away a pack item of a like name | Giving and using refuse it (section 3.2) |
| With no item from the reader, the whole typed line became the keepsake's name | Refused (section 5; test 9) |
| The day's limit locked out a second character, and `taken` grew for ever | It is the place's, said plainly; each taking records who; old entries are dropped (section 2.4; question 11) |
| `buys()` must refuse a keepsake before it looks at roles that buy anything | Said (section 2.3) |
| The equip check has three callers, and the pane never lists such a thing | Corrected (section 7, c216) |
| Wrong line numbers; a key written two ways; "a day" meaning two things; two reasons missing from a list | Corrected |
| "Names no person" read as naming nobody, where a new row named Corwyn | The rule is that new words do not say "you" or "the player" (section 0.6) |

**Not corrected, and said in section 8:** one line naming two things; a key item found first by a shared word; sand
thrown and still kept.

**Nobody has read this third draft.** The second reader found the second draft's facts mostly right (about four in
five) and its two largest features unbuildable for reasons the first reader had not reached. A third reader may find
more of the same kind in c217 and c220.
