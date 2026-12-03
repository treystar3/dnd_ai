# 68. Step 1: things held one way

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner. Second draft, after a blind reader checked the first
against the code.**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The first build step of the proposed engine (doc 67), designed again so that it fits that proposal and so
that someone who has never seen this project could build it. It replaces my earlier plan, doc 66a, if you approve it.
Section 10 says what changed from doc 66a. Section 11 says what the blind reader found in the first draft.

**One thing the first draft promised is gone.** It had one function, `move()`, replace the bodies of seven handlers. The
reader showed that cannot be done as a clean lift (section 8.1). This draft gives one way to **see** what is held and one
shape of **row** for every move, and leaves the handlers' bodies alone.

**Marks.** `[owner]` your own words or ruling. `[code]` found in the code by a helper's survey, with file and line, in
the worktree `codex/trial-62`. `[reader]` checked in the code by the blind reader of section 11. `[measured]` I read it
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
                                               HOW MANY, and FROM WHERE TO WHERE                       (c217)
a thing in hand cannot be shown, and the       it can be shown, and the reader is told what is in hand  (c218)
reader is not told it is held
a pebble picked up is prose only               it is a real item with no numbers, and it keeps where
                                               it came from                                    (c219, c220)
"not here" is left to the narrator             the engine refuses in its own line                      (c220)
```

Five features, each its own commit, in this order (section 7):

| | The clause | Needs the model? |
|---|---|---|
| c216 | A thing with no slot cannot be equipped. | No |
| c217 | Every move of a thing leaves a row that says whose act it was, what moved, and from where to where. | No |
| c218 | A thing carried in hand can be shown, and the reader is told what is in hand. | No |
| c219 | A keepsake is an item with no numbers, and it keeps where it came from. | No |
| c220 | An ordinary bit of the place, picked up, is kept; what is not there is refused in the engine's own line. Behind a key that ships off. | **Yes** |

**Storage does not move, and neither do the handlers.** Items stay in packs, loose things stay entities, key items stay
on the character, and each verb keeps its own code.

**A word on a word.** Docs 66 and 67 call the new item a *trifle*. The code already uses `trifles` for something else: a
list of words that mark a thing as not one of the game's goods `[reader: engine/inventory.py 114;
data/rules/inventory.yaml 73]`. So in code the new item is a **keepsake**, which is the data's own word for such a
thing. In this document "trifle" and "keepsake" mean the same item.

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
| row | One entry of the turn's record (the ledger). The narrator is told from rows. |
| `say` | The sentence on a row that the narrator is told. The player never reads it. |
| told line | A line of the engine's own words that the player reads, from `data/rules/told.yaml`. |
| the reader | The model's job of reading the typed line into actions. |
| key | A setting in data that turns a new behaviour on. It ships off. |
| recording | A saved play session that the tests replay, comparing every row. |
| actor | The id of the character who is acting. |

### 0.5 How to read the pseudocode

- It is written like Python but it is not Python. A name that is not defined here does what it says.
- `who` and `by` are always the id of a character. Nothing new reads "the player".
- `R[...]` is a number or word from `data/rules/inventory.yaml`. Every number lives in data.
- `MODEL.x(...)` is a call to the language model with its answer held to a closed form.
- `NEW` marks what this step adds to code that exists. `->` shows what a function gives back. `#` starts a comment.

### 0.6 Several players

Your rule `[owner, 2026-12-02]`: every step must be compatible with multiplayer, though it need not work for several
players yet. The project's eight rules `[code: doc 45 section 2.1]`, and how this step keeps each:

| The rule | Here |
|---|---|
| 1. The brief says whose each thing is | The table below; each feature's brief repeats it |
| 2. Take the id, and hand it on | Every new function takes `who`. New lines in an old handler read `self.player_of(self.acting)`. Old lines of old handlers are left as they are, which the rule allows until a stage of their own. |
| 3. What is saved or recorded says whose it is | Every row of a move carries `of`. Today `gained`, `carried` and `left` carry none `[code: inventory_actions.py 75, 426, 447]`. |
| 4. What someone knows is kept by character id | Nothing new is known in this step |
| 5. No state on a module | The view stores nothing. A kept answer is saved in its place's own state. |
| 6. A view is built for a viewer's id | `held_by(ws, who)`; the reader's "in hand" list is built for the acting character |
| 7. New words add nothing to the debt | New told lines and new `say` texts name no person: "lies here now, set down." |
| 8. The second case is a second character | Each feature's test does it for a second character and checks the first's pack and hand are untouched |

| Thing | Whose it is |
|---|---|
| An item, a loose thing | Its holder's. Exactly one holder at a time. |
| A row of a move | The acting character's (`of`) |
| A kept answer about what a place holds | The place's. It is built from the thing's name and the place only, so it is the same whoever asks. |
| The reader's list of what is in hand | The acting character's |

**Debts this step does not pay and does not add to** `[reader]`: older `say` texts speak of "the player"; `to_pack` and
its 28 callers pass no character id; `objects.drop` reads the current actor from a global.

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| `Held`, `held_by`, `lying_at` | The `Thing` view, and the THINGS part of the list (its sections 1.2 and 3) |
| The row of a move, with `of`, `thing`, `count`, `was`, `now` | What step 2's page checks read (doc 69), and what `move()` will write |
| `Item.came_from` | `origin` |
| `thing_reading` and `rule_on_thing` | A first, narrow `classify` and `rule_on`: the model says what a thing is, the engine rules |
| A place's kept `answers` | `KEPT_ANSWERS` |

**Not built here: doc 67's one `move()`.** It comes when doc 67's rules replace the handlers (its step 4). Each verb is
written again then, once, and not twice.

---

## 1. What the game has today

A builder needs this to find their way. All of it is `[code]` or `[reader]`, in the worktree.

### 1.1 The three kinds of thing

| | Item | Loose thing | Key item |
|---|---|---|---|
| Type | `Item`, core/models.py 185 to 206 | an `Entity` of kind `object`, engine/objects.py | `KeyItem`, core/models.py 214 to 223 |
| Id | `uid` | `ref`, `object:<place>:<slug>` | `id` |
| Where it lives | `Character.inventory` (the pack), `Character.equipment` (worn), `PlayerState.stash` (the item box), a place's `ground` list, a person's `possessions` | the `entities` table: `state` here or carried, `place`, `owner` | `Character.key_items` |
| How many | 20 pack slots, 40 in the box; ground items vanish after 3 days | 6 lying in a place, 4 in hand, fading after 30 days untouched | no limit |
| Count | `quantity`; goods and raw materials stack | always one | always one |

An `Item` must have `uid`, `base` and `name`; `base` must be a row of `data/world/items.yaml`.

### 1.2 Where a move is recorded today

| The move | Handler, in scenes/inventory_actions.py | Row today | Engine line today |
|---|---|---|---|
| Anything into a pack | `to_pack` 61. Called from 28 places in 13 files; callers read the `Stowed(kept, leftover, credited)` it returns `[reader]` | `gained` with `item`; no `of`, no `facts` | none, except a note when something did not fit |
| What did not fit | `to_pack` 78 to 85 | `left` with `item`; no `of` | "No room in your pack, so you leave ... on the ground here." |
| A loose thing picked up | `take_object` 398 | `carried` with `ref` and `facts`; no `of` | none |
| A loose thing set down | `drop_object` 437 | `left` with `ref` and `facts`; no `of` | none |
| An item set down | `on_drop` 451 | **none** | "Left here: ..." |
| An item given to a person | `give_goods` 1044 | `given` with `of`, `to`, `item`, `count`, `lots`, **only on the compound path** | "Gave ... to ..." |
| An item put in the box | `on_store` 1086 | **none** | "Stored: ..." |
| An item taken from the box | `on_retrieve` 1103, through `to_pack` | `gained`, as any item into a pack `[reader]` | "Took from the item box: ..." |
| Goods sold | `finish_sale`, scenes/shop_actions.py 528 | **none for the goods**; the coin has one | "Sold ... to ... for ..." |

Beside a row, most of these call `operation.transfer(actor, flow, name, row=None)` `[code: engine/operation.py 188]`.
It is kept for the line only and has one reader, which holds the narrator's passage to what was and was not
transferred. **A row handed to it is counted by that reader as something the narrator has yet to be told**
`[reader: engine/outcome_prose.py 156]`. So which calls pass a row matters, and this step changes none of them.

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

self.failed(actor_id, why=...)                       scenes/world.py 2892
    a `failed` row only: no line for the player, no halt

told.say(kind, n, **facts) -> text                   engine/told.py 12
    the n-th line of that kind in data/rules/told.yaml (n is usually the turn number), with the facts filled in
```

**The recordings compare rows exactly.** `tools/rerun.py` replays each recording and compares the turn's rows with what
was recorded `[reader: tools/rerun.py 448]`. So any feature that adds a field to a row, or adds a row, makes every
recording that holds such a row differ. That is expected, and it is planned for in c217 (section 7).

### 1.4 What the reader is told

`interpret` gives the reader the pack, the key items, what lies on the ground here and the item box
`[code: scenes/world.py 4843 to 4873]`. It is not told what is in hand. A second reader's request is built in
`scenes/compound_routing.py` 403 to 421, with its own lists `[reader]`.

### 1.5 Asking the model from inside a handler

A handler runs inside one transaction. A model task named under `asked_outside` in `data/rules/budget.yaml` is not
asked inside it: the first time the handler reaches the call, the operation is undone, the question is asked with no
transaction open, and the handler runs again from its start with the answer `[code: engine/asked.py 129 to 147]`.

What follows for anyone writing such a handler:
1. **The request must be the same, byte for byte, on both runs.** So it is built only from what does not change between
   them.
2. **The undoing is signalled by raising `NeedAnswer`,** which is not an ordinary error. A handler that catches the
   model's failure must catch `LLMError` and nothing wider `[reader]`.
3. **In tests a stand-in answers for the model.** It fills a closed field with its first value `[code: simlib.py 60 to
   77]`. A test that wants another answer gives its stand-in a method named for the form, `a_ThingReading`, as the
   existing `a_ActRuling` does `[code: simlib.py 112 to 126]`.

A new task also needs: a row in `budget.yaml` under `tasks`, its name under `asked_outside`, a reason in
`data/rules/audit_log.yaml`, a form in `llm/contracts.py`, and its name written as a literal at the call
`[code: survey C section 5]`.

---

## 2. What the engine keeps after this step

### 2.1 The row of a move (c217)

Every row that records a thing changing hands gains the same five fields. **Nothing a row has today is taken away.**

```
NEW fields, on every row of a move:
    of     = the acting character's id
    thing  = the item's uid | the loose thing's ref
    count  = how many
    was    = "new" | "place:<id>" | "character:<id>" | "person:<id>" | "box:<character id>"
    now    = the same form
and where the row has no `facts` today:
    facts  = {"what": the thing's label}
```

Rows that are new, for moves that leave none today:

| The move | New row | Its `say` | `told` |
|---|---|---|---|
| An item set down | `left` | "{label} lies here now, set down." | set at once: the handler's own passage tells it |
| An item given, off the compound path | `given`, with today's fields | "{label} was handed to {person}." | set at once: the talk tells it |
| An item put in the box | `stored` (a new kind) | "{label} is in the item box now." | set at once: it has its own line and no passage |
| Goods sold | `sold` (a new kind) | "{label} went to {buyer} in the sale." | set at once: the coin's row tells the sale |

- A new row is written with `told` set, so **no narrator's request changes** because of it.
- The new `say` texts name no person (rule 7). The `say` texts that exist are left word for word.
- **No call to `operation.transfer` is changed.** A new row is not handed to it.
- `to_pack` learns where the item came from by one new argument, `was="new"`, which only two callers set: the ground
  branch of `on_pick_up` passes the place, and `on_retrieve` passes the box. Its other callers and what it returns are
  untouched.

### 2.2 One view of what is held (c218)

```
Held                                    # a view. It stores nothing.
    kind      item | loose | key
    id        the item's uid | the loose thing's ref | the key item's id
    name      items.display_name(item) | entity.name | key.name
    count     item.quantity | 1
    record    the Item, the Entity or the KeyItem itself
```

### 2.3 An item says where it came from (c219)

```
Item gains ONE field:
    came_from: dict = {}        # {"place": place id, "name": the place's name then, "how": found | made | bought | given | looted}
                                # left out of the save when empty
```

- **"Left out of the save when empty"** is a pattern the code has: a person's `possessions` are declared with
  `exclude_if=lambda bag: not bag`, and the save writes the whole model, so the pattern works `[reader: npc/models.py
  147]`. Declared the same way, the new field changes no item that exists today.
- It is not the existing `origin` (the beast a cut of meat came from) nor `source` ("your own work" on crafted gear)
  `[reader: core/models.py 192, 203]`.
- In this step only a keepsake is given a `came_from`.

### 2.4 The keepsake base (c219)

```
data/world/items.yaml, one row at the END:
    - {id: keepsake, name: keepsake, slot: none, base: 0, price: 0, tags: [keepsake]}

inv.make_keepsake(name, came_from) -> Item:
    return Item(uid=streams.new_id(10), base="keepsake", name=name, came_from=came_from)

inv.is_keepsake(item) -> yes | no:    "keepsake" in items.base_of(item).tags
```

It has the shape of the two bases with no numbers that are already there `[reader: items.yaml 105 to 106]`. It goes at
the end because one test takes the first base that is neither weapon nor jewelry `[reader: sale_settles_822_test.py 59]`.

Four places would misname or misprice it today, and each gets one line that asks `is_keepsake`:

| Where | Today, for an item with no numbers | After |
|---|---|---|
| `items.price` | 1 copper (it is floored at 1) | 0 |
| `items.summary` | "trade good" | "a keepsake, picked up at {came_from.name}" |
| `inv.category` | "armor" | "keepsake"; and `category_word` gives "keepsakes" |
| `ui/console.py` pane | in the Gear group, because "armor" is gear, with a value of 1 copper `[reader: console.py 849 to 859]` | its own group "Keepsakes", no value shown |

And two verbs get a guard: no one buys it (`shop_actions.buys()` is false for the category, which covers every way of
selling), and it cannot be equipped (c216).

**A keepsake does not stack.** The game's stacking test compares base, good, material and rarity only
`[reader: inventory.py 184]`, so letting keepsakes stack would merge a pebble with a tuft of fleece.

### 2.5 A place's kept answers (c220)

```
the place's saved state (the model that holds `ground`, storage/campaign.py 72) gains ONE field:
    answers: list[dict] = []           # left out of the save when empty, as in 2.3

answer
    key        the thing's name as a key: act.words_key(name)        # engine/act.py 325: lower-cased words, less a few
                                                                     # filler words. "a tuft of fleece" -> "tuft of fleece"
    is         keepsake | not_here
    reason     for not_here: worth | fixed | effort | absent
    reading    the model's three answers, as given                   (section 4.1)
    minute     when it was first ruled
    used       when it was last used
    taken      the minutes at which a keepsake was made from it      # for the cap of a day

answers.kept(state, name) -> answer | none
answers.keep(state, name, answer)        # drops answers unused for R["answers"]["days"], keeps the newest
                                         # R["answers"]["per_place"]. The caller saves the place.
```

It is saved with its place, so two places never write the same record, and it is the place's whoever asks.

**Why not the game's kept rulings.** The game keeps a ruling so asking again does not roll again, but **by character**,
under a key that includes every loose thing lying in the place `[code: engine/act.py 403 to 444]`. What a place holds
must be the same for every character, and must not be forgotten when someone drops a stick there.

### 2.6 The numbers, all in data/rules/inventory.yaml

```
keepsakes:
    on: false                 # the key of c220
    a_day: 6                  # the most keepsakes one kept answer gives in a day
    name_chars: 40
answers: {per_place: 16, days: 60}
```

The values are examples. Each is checked at startup by `engine/data_check.py`.

---

## 3. Seeing what is held (c218)

A new module, `engine/holding.py`. It asks no model and writes nothing.

```
held_by(ws, who) -> [Held]:                           # what a character carries: pack, hand and key items
    p = ws.player_of(who)
    out  = [Held(item,  i.uid, items.display_name(i), i.quantity, i)  for i in p.character.inventory]
    out += [Held(loose, e.ref, e.name,                1,          e)  for e in objects.carried(ws.store, who)]
    out += [Held(key,   k.id,  k.name,                1,          k)  for k in p.character.key_items]
    return out
    # Worn gear and the item box are not in it: this is what can be shown, given or set down.

lying_at(ws, place_id) -> [Held]:                     # what lies in a place
    state = ws.store.load_place(place_id)
    out  = [Held(item,  i.uid, items.display_name(i), i.quantity, i)  for i in inv.ground_items(state, ws.minutes)]
    out += [Held(loose, e.ref, e.name,                1,          e)  for e in objects.here(ws.store, place_id, ws.minutes)]
    return out

in_hand(ws, who) -> [Entity]:    objects.carried(ws.store, who)
```

### 3.1 Showing

Today `on_show` looks at key items, then the pack. A thing in hand is added in the order `on_drop` already uses for the
same question: **a thing in hand named in full comes first; a thing in hand that only shares a word comes last.**
`[reader: inventory_actions.py 457 to 462; the full-name test is self.carried_named]`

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
    NEW:    e:     e.name + " (" + e.data["what"] + ")"                      # the sentence the thing was made with
    ... the rest as today: with nobody present it is looked over; else "[They show you {thing}.]" goes into the talk
```

The order matters because the pack's matcher counts a word inside a longer word: "stick" is found in "candlestick"
`[reader]`. Putting the exact thing in hand first keeps a weak pack match from winning.

### 3.2 The reader is told what is in hand

```
in scenes/world.py interpret() and in scenes/compound_routing.py interpret():
    NEW:  in_hand = [e.name for e in holding.in_hand(ws, actor)]
          passed to the request as a keyword argument, in_hand=None by default

in scenes/world_prompts.py, the reader's request gains one line, ONLY when in_hand is not empty:
    IN YOUR HANDS (may be shown, set down, or used in what you do): {in_hand}
```

- Written only when something is in hand, it leaves every existing recording's requests as they are.
- The line says what can be done with such a thing, because the reader's standing instructions for "show" and "drop"
  speak only of the pack and key items `[reader: engine/actions.py 109, 115]`. Changing those would change every
  recorded request, so they are left.

---

## 4. "What is this thing?" (c220)

This is the only part that asks the model. It is doc 67's rule in small: **the model says what the thing is; the engine
rules.**

### 4.1 What the model is asked

```
MODEL.thing_reading(name, place) -> ThingReading:               # one short call, asked outside the transaction
    # shown to it: the thing's name as the reader gave it; the place's name, its type and its biome.
    # NOT shown: the typed line, and no page. So the request is the same whoever asks, and on both runs.

ThingReading                  # three closed answers. The FIRST value of each is the one that keeps nothing.
    which            game_good | no_family
                     # game_good: coin, a weapon, gear, food, a tool, anything of worth or use, anything someone owns
                     # no_family: an ordinary worthless bit of a place: a stone, a stick, a leaf, a tuft of wool, ash
    plausible_here   no | yes        # would such a bit ordinarily be found in a place like this?
    takeable         not | with_effort | freely
                     # not: fixed, part of something, or too big.  with_effort: it must be broken, cut or pried off first
```

Its instructions carry the judgment the narrator is given today in `SCENERY_PICKUP` `[measured: scenes/world_prompts.py
128 to 131]`, split into those three questions.

**The first draft had a fourth answer, "did the page show it?".** It is taken out. It was one character's evidence kept
in an answer that is the place's `[reader]`, and it mattered only if you decide that the page binds (section 9,
question 3). If you do, it returns as its own piece of work, with a place kept beside each of a character's turns.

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
what_is_here(ws, who, name) -> answer:                       # called from on_pick_up's last branch
    place = ws.player_of(who).location
    state = ws.store.load_place(place)
    a = answers.kept(state, name)
    if a is none:
        r = MODEL.thing_reading(name, the place)             # raises LLMError if the model fails after its retries
        (is, reason) = rule_on_thing(r)
        a = answer(key=act.words_key(name), is, reason, reading=r, minute=now, used=now, taken=[])
    if a.is == keepsake and (how many of a.taken fall in the last day) >= R["keepsakes"]["a_day"]:
        return answer(not_here, no_more)                     # not kept: tomorrow there is more
    a.used = now
    answers.keep(state, name, a);  ws.store.save_place(state)
    return a
```

With `a_day` at 6, the first six takings of a day are given and the seventh is refused.

---

## 5. The pick-up rule after this step

Only its last branch changes. The branches before it are untouched, bodies and order `[reader: 475 to 490]`.

```
on_pick_up(intent, text):                                    # scenes/inventory_actions.py 475
    ... branches as today, in today's order:
        a bound reference from the reader (476) | an item on the ground (480) | a coin word (481)
        | a loose thing lying here (484) | one of the game's goods, named, and none here (486 to 489) ...

    # the last branch: nothing the game holds (491)
    if not R["keepsakes"]["on"]:
        self.narrate(SCENERY_PICKUP ...);  return            # key off: exactly as today

    NEW:
    words = (intent.item or text)
    try:
        a = what_is_here(ws, actor, words)                   # section 4.3
    except LLMError:                                         # and nothing wider
        self.refuse(told.say("not_taken_unsure", turn));  return
    if a.is == keepsake:
        name  = keepsake_name(words)
        item  = inv.make_keepsake(name, {"place": place.id, "name": place.name, "how": "found"})
        self.to_pack(item, was="place:" + place.id)          # the game's one way into a pack; it writes the row
        a.taken.append(now);  answers.keep(state, words, a);  save the place and the character
        self.narrate("The player picks up " + name + ".", text)
    else:
        self.refuse(told.say("not_taken_" + a.reason, turn))

keepsake_name(words):   the words as the reader gave them, without a leading "a", "an", "the", "some" or "my",
                        cut to R["keepsakes"]["name_chars"]
```

- **One item for one taking.** "I pick up three pebbles" makes one item named "three pebbles", in one slot. The
  reader's count for a pick-up is not read by the game today `[reader: engine/actions.py 110]`, and this step does not
  start reading it.
- **The refusal is the engine's own line,** by the same call the branch above it uses. The player reads it, a `refused`
  row says "NOT DONE, never show it done", and the check that holds the narrator's passage to the transfers sees it
  `[code: engine/outcome_prose.py 128 to 142]`. Doc 66a left "not taken" to an instruction to the narrator.

The new told lines, in `data/rules/told.yaml`, three for each kind, picked by the turn's number. **You read them before
they ship.** They name no person, and no thing: the game's rule is that such a line never repeats the typed words
`[code: inventory_actions.py 488, the comment of f680]`.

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
on_pick_up: no bound reference; nothing on the ground matches; no coin word; no loose thing; no good is named
            what_is_here: no kept answer in the pasture's state for "tuft of the fleece"
              thing_reading -> which no_family; plausible_here yes; takeable freely
              rule_on_thing -> keepsake
            make_keepsake("tuft of the fleece", {place: pasture, name: "the high pasture", how: found})
            to_pack(item, was="place:pasture"):
                row gained: item=<uid>, of=Nell, thing=<uid>, count=1, was="place:pasture", now="character:nell",
                            facts {what: "tuft of the fleece"}
            the pasture's answers: "tuft of the fleece" = keepsake, taken=[now]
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

### 6.3 "I take the sword hanging on the wall." Key on, at an inn.

```
thing_reading -> which game_good; plausible_here yes; takeable freely
rule_on_thing -> (not_here, worth)
refuse:          the player reads "That is not lying loose for the taking."
                 row refused, of=the character, "NOT DONE, never show it done"
the inn's answers: "sword hanging on the wall" = not_here. Asked again by anyone in those words: no model call.
```

### 6.4 A stick made by a ruling: picked up, shown, set down

```
"pick up the stick":           today's branch for a loose thing: objects.take
                               row carried, now also with of, thing=<ref>, count=1, was="place:...", now="character:..."
the reader's next request:     IN YOUR HANDS (may be shown, set down, or used in what you do): the stick
"show the innkeeper the stick I'm carrying":
                               carried_named finds the stick in hand first, though a candlestick is in the pack
                               "[They show you the stick (a straight ash stick, as long as an arm).]"
"put the stick down":          today's branch: objects.drop; row left, now with of, thing, count, was, now
```

Before c218 the showing ended in "You don't have that to show."

### 6.5 A second character at the same pasture

```
Aldric: "I take a tuft of the fleece."     the pasture's kept answer: no model call; a keepsake in HIS pack, row of=Aldric
Aldric: "I pull some wool off the thorns." another name, another key: the model is asked again            (section 8)
Nell's pack is untouched. The seventh taking of that day under one answer: "There is no more of that to be had here today."
```

### 6.6 A full pack

```
to_pack: the keepsake does not fit: it is left on the ground with today's note and a `left` row
         that says never to show it taken
```

### 6.7 "I grab a handful of sand." Then: "I throw the sand in his eyes."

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
| `engine/equipment.py` | `check` gives a reason for a thing whose base has no slot. Today it is written into a slot that does not exist `[reader: equipment.py 42 to 58]`. `check` gives back a plain string and has no turn number, so the reason is one fixed line. |
| `data/rules/told.yaml` | One line for that reason, with no person in it. You read it first. |
| `scenes/world.py` `equip_command` (3028), `scenes/gear_actions.py` `gear_click` (139) | Nothing, if they show whatever `check` gives back, as they do for its other reasons. The builder confirms it. |
| `tools/sim/no_slot_c216_test.py` | A good and a raw material cannot be equipped, by the typed command and by the pane; the worn gear and the pack are as they were; the line is the data's; a real piece of gear still equips; the same for a second character |

Builder: `builder`.

### c217. Every move leaves a row that says whose it was

| File | Change |
|---|---|
| `engine/ledger.py` | Two kinds added: `stored`, `sold` |
| `engine/holding.py` (new) | One small function, `move_fields(of, thing, count, was, now) -> dict`, so every site writes the five fields the same way |
| `scenes/inventory_actions.py` | `to_pack`: the argument `was="new"`; the five fields and `facts` on its `gained` and `left` rows. `take_object`, `drop_object`: the five fields. `on_drop`: a `left` row for an item. `give_goods`: the `given` row on every path. `on_store`: a `stored` row. `on_pick_up`'s ground branch and `on_retrieve` pass `was`. |
| `scenes/shop_actions.py` | `finish_sale`: a `sold` row |
| `tools/sim/move_rows_c217_test.py` (new) | Below |
| the recordings | Re-stamped, on purpose (below) |

Tests, written first:

| | It shows |
|---|---|
| 1 | Each move of section 1.2 leaves exactly one row with `of`, `thing`, `count`, `was` and `now` right |
| 2 | Every field a row had before is still there with the same value |
| 3 | The four new rows are written with `told` set, and the narrator's request for each of those moves is byte for byte what it was |
| 4 | The calls to `operation.transfer` are what they were: the same count, the same arguments |
| 5 | A pack with no room: `gained` for what went in, `left` for what did not, each with its `was` and `now` |
| 6 | A second character sets a thing down: the row's `of` is theirs; the first character's pack and hand are untouched |
| 7 | After the save is closed and opened, the rows of the last operations hold the new fields |

**The recordings will differ, and that is the change.** Every recording with loot, a purchase, a pick-up or a drop holds
rows that gain fields. The builder replays each first and checks that **only** these differ: the five fields, `facts`
on `gained` and `left`, and the four new rows. Anything else is a fault to stop on. Then they are re-stamped by the
`rebless` skill, and the commit says so.

One thing a player may see: when a passage cannot be written at all, the game prints a plain line for each row that has
`facts`. `gained` rows now have them, so that line now names the thing.

Builder: `complex-builder` (it touches the turn's record and the recordings).

### c218. A thing in hand can be shown, and the reader is told what is in hand

| File | Change |
|---|---|
| `engine/holding.py` | `Held`, `held_by`, `lying_at`, `in_hand` (section 3) |
| `scenes/inventory_actions.py` | `on_show` (section 3.1) |
| `scenes/world.py`, `scenes/compound_routing.py`, `scenes/world_prompts.py` | The reader's request gains `IN YOUR HANDS`, only when something is in hand (section 3.2) |
| `tools/sim/in_hand_c218_test.py` (new) | A loose thing in hand is shown, and the person's request holds its name and what it is; with a pack item whose name contains the same word, the thing in hand named in full still wins; with nothing in hand both readers' requests are byte for byte what they were; a second character's hand is not in the first one's request |

No test covers showing today `[code: survey S1 section 12]`, so this one also pins showing a pack item and a key item.

Builder: `builder`.

### c219. A keepsake is an item with no numbers

| File | Change |
|---|---|
| `core/models.py` | `Item.came_from`, left out of the save when empty |
| `data/world/items.yaml` | The `keepsake` row, at the end |
| `engine/inventory.py` | `make_keepsake`, `is_keepsake`; `category` and `category_word` |
| `engine/items.py` | `price` 0; `summary` |
| `scenes/shop_actions.py` | `buys()` is false for a keepsake |
| `ui/console.py` | The pane's group "Keepsakes", and no value shown |
| `tools/sim/keepsake_c219_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A keepsake made by `make_keepsake` and put in a pack is there after a save and load, with its `came_from` |
| 2 | An item that existed before has the same saved bytes as before |
| 3 | It can be shown (the request holds "a keepsake, picked up at ..."), given, set down, picked up again by name, stored and fetched |
| 4 | No one buys it, at each of the three roles that buy anything; it cannot be equipped; its price is 0; it is in its own pane group with no value |
| 5 | Two keepsakes of different names do not merge |
| 6 | A second character's keepsake is in that character's pack only |

Nothing can make a keepsake in play yet: only the test does. So a player sees no change from c219.

Builder: `builder`.

### c220. An ordinary bit of the place, picked up, is kept (behind the key)

| File | Change |
|---|---|
| `llm/contracts.py` | `ThingReading`, three closed fields, each with the value that keeps nothing first |
| `scenes/world_prompts.py` | The question's instructions |
| `engine/answers.py` (new) | `kept`, `keep`, `rule_on_thing` |
| `storage/campaign.py` | The place's state gains `answers`, left out when empty |
| `scenes/inventory_actions.py` | The last branch of `on_pick_up` (section 5); `what_is_here`; `keepsake_name` |
| `data/rules/budget.yaml` | The task under `tasks` (required, about 10 answer tokens) and under `asked_outside` |
| `data/rules/audit_log.yaml`, `sampling.yaml`, `guard.yaml` | A reason; its temperature; its name among the tasks whose answer is a reading |
| `data/rules/inventory.yaml`, `engine/data_check.py` | The numbers of section 2.6, checked at startup |
| `data/rules/told.yaml` | The six kinds of section 5, three lines each, read by you first |
| `tools/sim/kept_bit_c220_test.py` (new) | Below. Its stand-in has an `a_ThingReading` method that gives the answer each case sets. |

| | It shows, key on unless said |
|---|---|
| 1 | In a wild place a tuft of fleece picked up is a keepsake in the acting character's pack, with the place in `came_from`, and a `gained` row whose `was` is the place |
| 2 | The same for pebbles on a road and ash at an inn: cases other than the one that found the fault |
| 3 | Each ruling that keeps nothing (worth, fixed, effort, absent) leaves the pack as it was, writes a `refused` row for that character, and prints a line of its kind |
| 4 | The same thing reached for twice at one place asks the model once, a no included; a second character there gets the kept answer; another place asks again; past its days it asks again; a place holds no more answers than its cap |
| 5 | The first six takings of a day under one answer are given; the seventh is refused with "no more"; the next day it is given |
| 6 | The question is asked with no transaction open, and its request is byte for byte the same on both runs, and the same for a second character |
| 7 | The model failing: nothing is kept, no answer is kept, and the player reads the line for it. The handler does not swallow the signal that undoes the operation. |
| 8 | A bound reference, a coin word, a loose thing and a named good are still handled by the earlier branches |
| 9 | With the key off: a picked-up rock is narrated and nothing is kept, as today, and no question is asked |
| 10 | "Show" reaches the keepsake on the next turn |
| 11 | A place that had no answers has the same saved bytes as before |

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
  document. Two readers label each of the three answers blind. Where they disagree, the case is set aside and reported
  apart. At least 40 agreed keepsakes and 40 agreed not.

| | Bar |
|---|---|
| A true keepsake the engine refuses (an honest line not honoured) | no more than 4 of 40 |
| Coin, gear or a thing someone owns that becomes a keepsake | no more than 2 of 40 |
| Each of the three answers, against its label | reported for each; no bar of its own |
| The same ruling on a second seed | at least 9 in 10 |
| The question's median time on your card | no more than 0.6 s |
| **The control, key off:** the same keepsakes through today's path, a blind reader counting passages that show a taking | reported beside the first row: it is today's fault rate |
| **Live, key on:** passages that show a taking after a refusal | none, in at least 20 such turns |

The three answers are labelled apart so that the cases stay useful when the question grows into doc 67's wider one.

---

## 8. What it leaves open

### 8.1 One function that moves a thing

The first draft lifted the bodies of seven handlers into one `move()`. The blind reader, with the code open, found why
that is not a lift `[reader]`:

- Those handlers hold branches my survey did not show: references bound by an experimental reader; a refusal for things
  with a physical position; salvage on dropping; the "named in full" rule; a "that is already in your pack" answer; and
  in giving, a check of whether the gift was authorized, a notice to witnesses, and steps for contracts, coin and key
  items.
- `to_pack` is called from 28 places, and its callers read what it returns.
- The counts differ by verb: storing takes "as many as there are", giving asks how many.

So one `move()` waits for doc 67's step 4, where each verb is written again as a rule. What this step gives toward it
is the row every move must write (section 2.1).

### 8.2 The rest

- **A kept answer is found by the thing's name.** "A tuft of fleece" and "some wool off the thorns" are asked apart, and
  could be ruled differently.
- **The page is not evidence.** If the narrator showed something that would not ordinarily be in such a place, the
  engine still refuses it. That is your question 3.
- **A keepsake takes one of the pack's 20 slots,** and keepsakes do not stack. "Three pebbles" is one item.
- **A loose thing cannot be given or stored.** A person can hold items only.
- **A thing an act's ruling makes still lands on the ground,** to be picked up on the next line.
- **"I pick up sand and throw it."** The ruling for the throw does not look in the pack `[code: survey C section 3]`, so
  the keepsake is not used up. Doc 67's steps 4 and 6 mend that.
- **A piece that must be broken or cut off** is refused until an improvised act can free it (doc 67 step 6).
- **"I drop everything."** There is no "all" today, and none is added.
- **One line naming two things** ("the lantern and the rope") is the reader's to split into two steps. If it does not,
  the pick-up finds the better match and the other is not taken, as today.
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
| 6 | **The new words.** Six kinds of told line, three lines each; the pane's word "Keepsakes"; c216's one line. | You read them first. "Keepsakes" is the data's own word. |
| 7 | **A refused pick-up halts the later steps** (unless they are walks), as it does today for a named good. Doc 66a had the line go on. | Halt, as the branch above it does. One behaviour for one kind of refusal. |
| 8 | **Should keepsakes have room of their own** (say 8) and not take pack slots? Doc 66's question 2. | Not in this step. It touches every place that asks whether a pack has room. |
| 9 | **Re-stamping the recordings in c217.** Your rule is never to re-record one to make a test pass. Here the rows themselves are what changes. | Allow it for c217, with the builder first showing that nothing but the named fields and rows differs. |

---

## 10. What changed from doc 66a, and why

| Doc 66a | Here | Why |
|---|---|---|
| Two features: the equip guard, and the kept trifle in one piece of thirteen files | Five features; four need no model | You asked for the first step to stand without the model. One clause a feature. |
| Rows as they are | Every move leaves a row that says whose it was, what moved, and from where to where | Step 2's checks read these rows; multiplayer rule 3 |
| A thing in hand still cannot be shown | It can, and the reader is told what is in hand | The same fault as the fleece, for things a ruling made |
| The model answers one of four words, and that is the verdict | The model answers three small questions; the engine rules | Doc 67: the model names, the engine rules. And the answers stay useful when the question grows. |
| "Not taken" is an instruction to the narrator | The engine refuses in its own line | A narrator told what happened has still written otherwise |
| Where it came from: the place's name, in `source` | `came_from`, with the place's id | `source` already means "your own work" |
| A store of kept answers for pick-ups | Each place keeps its own `answers` | It is the place's; and two places never write one record |
| The question is shown a piece of the last passage | It is shown the name and the place only | The page is one character's; the answer is the place's |
| The item is called a trifle in code | A keepsake | `trifles` already names a word list |
| A refused pick-up lets the line go on | It halts as a refused pick-up does today | One behaviour; your question 7 |

---

## 11. How far to trust this

- **It is my own design, in its second draft.** My last three designs were each broken by the first reader, and so was
  this one's first draft.
- **Nothing here is measured.** Whether the model answers the three questions well is what the bar of section 7 is for.

### 11.1 The blind reader's reading of the first draft

One reader (Opus) was given the first draft and the code, and none of the project's other writing. They were asked
whether they could build each feature, checked 23 of the draft's claims against the code, and walked nine player lines.

**Their verdict:** c216 yes; c219 yes; c218 mostly; **c217 no; c220 no.**

| Found | What was done |
|---|---|
| c217 was called a lift that changes nothing, yet dropped real branches of seven handlers and changed what `to_pack` returns to 28 callers | The handlers' bodies are left alone. c217 now changes only what is recorded (sections 2.1, 8.1). |
| Any change to a row makes the recordings differ, and no re-stamp was planned | Planned, with what may and may not differ (section 7; question 9) |
| Handing new rows to the transfer record would change the narrator's requests | No call to it changes; new rows are written as already told (section 2.1) |
| Fetching from the box already leaves a row; a full box does not refuse today | Corrected (section 1.2). No `fetched` kind. |
| "Did the page show it" was one character's evidence in the place's answer | Taken out of this step (section 4.1) |
| A place could not be added to the kept turns as written: they are rebuilt from the operations' records | No longer needed, with the page gone |
| All answers in one saved record would be written by every taking in every place | Each place keeps its own (section 2.5) |
| A second reader's request and the standing instructions for "show" were missed | Both readers are changed; the new line says what a held thing is for (section 3.2) |
| Showing looked in the pack before the hand, so a weak pack match could beat the exact thing held | The order `on_drop` uses: in hand by full name first (section 3.1) |
| The handler could swallow the signal that undoes the operation | It catches the model's failure and nothing wider (sections 1.5, 5) |
| "Three pebbles": the count is not read, and the name was unclear | One item, named as typed (section 5) |
| Wrong facts: the pane group; where the key function is and what it strips; which part of an excerpt is cut; "sixth" against "seventh"; the word `trifles` already in use | Corrected throughout |
| The line for a sword plainly on the wall read as false | Reworded (section 5); you read it first |

**Not corrected, and said in section 8:** sand thrown and still kept; no "drop everything"; one line naming two things.

**Nobody has read this second draft.** Of the reader's 23 checked facts, 16 were right, 3 not quite and 4 wrong, so the
facts here that they did not check carry about that risk.
