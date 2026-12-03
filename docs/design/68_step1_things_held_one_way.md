# 68. Step 1: things held one way

**Written by Claude Code (Fable 5.2) for the owner. Fourth draft, 2026-12-03, after three rounds of blind readers with
the code open; corrected the same day after my own check of it against the code (section 11).**

This is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run to write it.

**What it is.** The first build step of the proposed engine (doc 67), designed so that it fits that proposal and so that
someone who has never seen this project could build it. It replaces my earlier plan, doc 66a, if you approve it.
Section 10 says what changed from doc 66a. Section 11 says what each round of readers found, and how far it can be
trusted.

**Decided by the owner on 2026-12-02** ("I agree with your recommendations", to the three I had put first): the
recordings may be re-stamped in c217, once the builder has shown that nothing but the named fields and rows differs
(question 9); and a raw material's name goes to the question when the switch is on (question 10). The other questions of
section 9 are open.

**Marks.** `[owner]` your own words or ruling. `[code]` found in the code by a helper's survey, with file and line, in
the worktree `codex/trial-62`. `[reader]` checked in the code by a blind reader. `[measured]` I read it myself.
Everything not marked is my own design or judgment. The surveys are `docs/design/66_things_taken_and_made/A_code_survey.md`,
`C_build_survey.md` beside it, and `docs/design/68_step1_things_held_one_way/S1_custody.md`.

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
a move's row says what moved, sometimes        every row that records a thing changing hands says WHOSE act it was,
                                               WHAT moved and HOW MANY                                       (c217)
a thing in hand cannot be shown, the reader    it can be shown; the reader is told what is in hand; and a pack
is not told of it, and a pack item with a      item is never taken for it                                    (c218)
like name can be taken for it
a pebble picked up is prose only               it is a real item with no numbers, and it keeps where
                                               it came from                                          (c219, c220)
"not here" is left to the narrator             the engine refuses in its own line                            (c220)
```

Five features, each its own commit, in this order (section 7):

| | The clause | Needs the model? |
|---|---|---|
| c216 | A thing with no slot cannot be equipped. | No |
| c217 | Every row that records a thing changing hands says whose act it was, what moved and how many. | No |
| c218 | A thing carried in hand can be shown, the reader is told of it, and a pack item is never taken for it. | No |
| c219 | A keepsake is an item with no numbers, and it keeps where it came from. | No |
| c220 | An ordinary bit of the place, picked up, is kept; what is not there is refused in the engine's own line. Behind a switch that ships off. | **Yes** |

**Storage does not move, and neither do the handlers.** Items stay in packs, loose things stay entities, key items stay
on the character, and each verb keeps its own code. Doc 67's one `move()` is not built here (section 8.1).

**Two words.** Docs 66 and 67 call the new item a *trifle*. The code already uses `trifles` for a list of words
`[reader: engine/inventory.py 114]`, so in code the item is a **keepsake**. And because "key" already means a key item,
the setting that turns c220 on is called **the switch**.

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
| the switch | The setting in data that turns c220 on. It ships off. |
| recording | A saved play session that the tests replay, comparing every row and the whole save. |
| actor | The id of the character who is acting. |

### 0.5 How to read the pseudocode

- It is written like Python but it is not Python. A name that is not defined here does what it says.
- `who` is always the id of a character.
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
| 7. New words add nothing to the debt | New told lines do not say "you" or "the player" |
| 8. The second case is a second character | Each feature's test does it for a second character and checks the first's pack and hand are untouched |

| Thing | Whose it is |
|---|---|
| An item, a loose thing | Its holder's. Exactly one holder at a time. |
| A row of a move | The acting character's (`of`) |
| A kept answer about what a place holds | The place's. It is built from the thing's name and the place only. |
| The day's limit on keepsakes from one answer | The place's: a pasture has only so many loose tufts, whoever takes them. Each taking records who. |
| The reader's list of what is in hand | The acting character's |

**What several players will change, not only add to** `[readers]`:

- `to_pack` adds to the acting character's pack and takes no id; its 28 callers pass none. The keepsake branch calls it,
  so it has the same limit. That is today's code, and this step does not add a second such function.
- A kept answer is looked for before the model is asked. The game's own kept rulings do the same today `[code:
  engine/act.py 788]`. If two characters ask about the same thing at once, which answer is kept is for the host's
  ordering to settle, for both.
- Told lines are picked by the game's turn number, one count for everyone, as every told line is today.
- Older `say` texts speak of "the player".

### 0.7 What this step gives the later steps of doc 67

| Built here | Is doc 67's |
|---|---|
| The row of a move, with `of` and `transfer` | What step 2's checks read (doc 69) |
| `Item.came_from` | `origin` |
| `thing_reading` and `rule_on_thing` | A first, narrow `classify` and `rule_on`: the model says what a thing is, the engine rules |
| A place's kept `answers` | The start of `KEPT_ANSWERS`. Its lookup is by the thing's words; doc 67's is by kind. That is changed, not kept, in doc 67's step 5. |

**Not built here:** doc 67's one `move()`, its one view of everything held, and its `Thing` with a holder and a size. A
keepsake here is an `Item` in a pack. Doc 67's step 4 writes each verb again as a rule, and that is where those come.

---

## 1. What the game has today

A builder needs this to find their way. All of it is `[code]` or `[reader]`, in the worktree. Line numbers are close,
not exact.

### 1.1 The three kinds of thing

| | Item | Loose thing | Key item |
|---|---|---|---|
| Type | `Item`, core/models.py 185 to 206 | an `Entity` of kind `object`, engine/objects.py | `KeyItem`, core/models.py 214 to 223 |
| Id | `uid` | `ref`, `object:<place>:<slug>` | `id` |
| Where it lives | `Character.inventory` (the pack), `Character.equipment` (worn), `PlayerState.stash` (the item box), a place's `ground` list, a person's `possessions` | the `entities` table: `state` here or carried, `place`, `owner` | `Character.key_items` |
| How many | 20 pack slots, 40 in the box; ground items vanish after 3 days | 6 lying in a place, 4 in hand, fading after 30 days untouched | no limit |
| Count | `quantity`; goods and raw materials stack | always one | always one |

An `Item` must have `uid`, `base` and `name`; `base` must be a row of `data/world/items.yaml`. **An item's `uid` does
not stay the same when it moves:** adding it to a pack copies it under a fresh one `[reader: engine/inventory.py 223]`.

### 1.2 Every place that writes a row for a thing changing hands `[readers]`

| The move | Where | Row today |
|---|---|---|
| Anything into a pack | `to_pack`, scenes/inventory_actions.py 61. Called from 28 places in 13 files. | `gained` with `item`; no `of` |
| What did not fit | `to_pack` 83 | `left` with `item`; no `of` |
| A loose thing picked up | `take_object` 426 | `carried` with `ref`, `facts`; no `of` |
| A loose thing whose name is a good | `take_object` 410 to 416: the entity goes and `to_pack` adds that good | `gained`, through `to_pack` |
| A loose thing set down | `drop_object` 447 | `left` with `ref`, `facts`; no `of` |
| An item set down | `on_drop` 451 | **none** |
| An item given to a person | `give_goods` 1078 | `given` with `of`, `to`, `item`, `count`, `lots`, `say`, **only on the compound path** |
| An item given to a hired companion | `give_to_hire` 816 | `given` |
| An item handed in at the guild | scenes/guild_actions.py 733 | `given` |
| An item put in the box | `on_store` 1085 | **none** |
| An item taken from the box | `on_retrieve` 1102, through `to_pack` | `gained` |
| Goods sold | `finish_sale`, scenes/shop_actions.py 524 | **none for the goods**; the coin has one |
| A find on the road | scenes/road_actions.py 895 | `gained` and `left`, written there |
| A gift given back | scenes/custody_return.py 350 | `gained`, with `of` |
| A marker set down; a thing placed or taken in the placement trial | engine/markers.py 207; engine/physical_placement.py 383, 401 | `left`; `carried`, `left` |

A gift of coin also writes a row of kind `given`, through the purse `[reader: engine/purse.py 165]`. It is a coin row,
not a move of a thing, and this step does not touch it.

**Who reads these rows today.** A builder must leave each of them seeing what it sees now:

| Reader | What it reads |
|---|---|
| The narrator's request | The `say` of every row not yet `told` |
| `compound_turn.receipt_of`, scenes/compound_turn.py 46 to 58 | A `given` or `gained` row with a field `count` above zero counts as "moved". For a "return", a `gained` row whose `of` is the actor gives its `lots`. |
| `custody_return.past_events`, scenes/custody_return.py 43 to 59 | Saved rows that have a `say` and name the speaker go into that person's later conversation |
| The fight's naming of a find, scenes/combat_scene.py near 1724 | It rewrites the `say` of the find's `gained` row, found by its `item` |
| The stand-in for a lost passage, scenes/world.py 2066 | A plain line for each untold row that has `facts`, picked with the game's own die |
| The recordings, tools/rerun.py 443 and 448 | Every row exactly, and a hash of the whole save, which holds the saved rows |

### 1.3 Refusals, told lines, the reader's instructions

```
self.refuse(say, needed_by_rest=None)  ->  refuse_for(actor, say, needed_by_rest, shown=True, private=False)
    scenes/world.py 2851, 2858
    the player reads `say` as a note (when shown); a `refused` row is written with `of` and
    "NOT DONE, never show it done"; the steps after it are halted when they rest on this one
    (for pick up: halted, unless they are all walks)

told.say(kind, n, **facts) -> text                   engine/told.py 12
    the n-th line of that kind in data/rules/told.yaml (n is usually the turn number; 0 gives the first).
    Its startup check requires each kind to be a list of lines with no dash.

each kind of action has an instruction the reader is given              engine/actions.py, the `prompt` of each Action
    pick up (110):  "they pick up or take something listed ON THE GROUND HERE"
    show (115), drop (109): they speak of YOUR PACK and KEY ITEMS only
```

`interpret` gives the reader the pack, the key items, what lies on the ground here and the item box `[code:
scenes/world.py 4843 to 4873]`. It is not told what is in hand. The second reader's request is built in `interpret` of
`scenes/compound_routing.py` (403 to 422): a dict with the entries `pack`, `keys` and `ground` among others
`[measured]`. An experimental third view is in `scenes/inference_frame.py` `[reader]`; I have not opened it.

**The reader's instructions are fixed text, built once at start-up.** `prompt_block` (`engine/actions.py` 253) puts
them together from each action's `prompt`, and three constants of `scenes/world_prompts.py` call it when that module
is loaded (lines 22, 59, 69) `[measured]`. Nothing builds them again for a request.

### 1.4 Naming a thing in hand `[measured: scenes/inventory_actions.py 431 to 435; engine/objects.py 28, 60]`

```
self.carried_named(words)      the thing in hand that `words` name "in full".
    Its test is: every word the player typed is in the thing's name.
    So "the rope" names a rope ladder in hand (its own comment says it should not),
    and "the stick I'm carrying" names nothing, because "carrying" is not in "the stick".

objects._words(text)           the game's own word set for a name: lower case, small words dropped, a final "s" dropped
objects.same_thing(a, b)       the game's test that two names are one thing
```

### 1.5 The pick-up rule's branch for goods `[readers]`

Before its last branch, `on_pick_up` refuses anything whose name matches one of the game's goods when none lies here
(486 to 489). The match also finds the names of **raw materials**. `inv.is_good("a handful of ash")` gives
`"material:ash"`; `inv.is_good("a torch")` gives `"torch"`. `inv.GOODS` holds the catalogued goods and no raw
materials `[reader: engine/inventory.py 52]`. So a name that matches a raw material is truthy and not in `inv.GOODS`,
and today it is refused with "No ash lies here to take."

### 1.6 Asking the model from inside a handler

A handler runs inside one transaction. A model task named under `asked_outside` in `data/rules/budget.yaml` is not
asked inside it: the first time the handler reaches the call, the operation is undone, the question is asked with no
transaction open, and the handler runs again from its start with the answer `[reader: engine/asked.py 129 to 147]`.

1. **The request must be the same, byte for byte, on both runs.**
2. **The undoing is signalled by raising `NeedAnswer`,** which catching `LLMError` does not catch `[reader:
   engine/asked.py 48]`. A handler must catch nothing wider.
3. **In tests a stand-in answers for the model.** It fills a closed field with its first value. A test that wants
   another answer gives its stand-in a method named for the form, `a_ThingReading`, as `a_ActRuling` exists today
   `[reader: simlib.py 63, 143]`.

A new task also needs: a row in `budget.yaml` under `tasks`, its name under `asked_outside`, a reason in
`data/rules/audit_log.yaml`, a form in `llm/contracts.py`, and its name written as a literal at the call. A reader
confirmed this is the house pattern.

---

## 2. What the engine keeps after this step

### 2.1 The row of a move (c217)

```
NEW, on every row of section 1.2:
    of        = the acting character's id                 (where the row has none)
    transfer  = { "name": the thing's name,               # items.display_name(item) | entity.name. No count in it.
                  "n":    how many }

ledger.transfer_fields(of, name, n) -> dict:              # NEW, in engine/ledger.py, so every site writes one shape
    return {"of": of, "transfer": {"name": name, "n": n}}
```

- **Nothing a row has today is changed or removed.** No `facts` are added, so the stand-in prints what it prints today
  and draws the die as often as today.
- **`transfer` is one new field.** The builder confirms by search that no code reads a row field of that name. The
  count is `transfer.n`, never a field called `count`, which already means something to another reader (section 1.2).
- **It does not say where the thing came from or went.** Earlier drafts recorded that, and 24 of `to_pack`'s 28 callers
  could only have said "unstated". Doc 67's `move()` records it when there is one function that knows.
- **It holds no id,** because an item's `uid` does not survive a move.

Rows that are new, for the four moves that leave none today. **Each is written with no `say` and no `facts`.** A row
with no `say` is never handed to a narrator and is not taken by the reader that feeds gifts into later talk; a row with
no `facts` is not printed by the stand-in. So nothing the model is sent, and nothing the player reads, changes.

| The move | New row |
|---|---|
| An item set down | `left`, with `of` and `transfer` |
| An item given, off the compound path | `given`, with `of` and `transfer`; no `to`, no `count` |
| An item put in the box | `stored` (a new kind). `transfer.n` is what stayed in the box, less anything a full box sent back. |
| Goods sold | `sold` (a new kind) |

Where the fight renames a find and rewrites its row's `say`, it sets `transfer.name` too.

### 2.2 An item says where it came from (c219)

```
Item gains ONE field:
    came_from: dict = {}        # {"place": place id, "name": the place's name then,
                                #  "how": found | made | bought | given | looted}
                                # left out of the save when empty
```

- **"Left out of the save when empty"** is a pattern the code has: a person's `possessions` and two fields of a place's
  state are declared with `exclude_if`, and the save writes the whole model `[reader: npc/models.py 147;
  storage/campaign.py 64, 66, 1133]`. Declared the same way, the new field changes no item that exists today.
- It is not the existing `origin` (the beast a cut of meat came from) nor `source` ("your own work" on crafted gear).
  It is what doc 67 calls `origin`, under a name that is free.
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
the first base that is neither weapon nor jewelry `[reader]`.

| Where | Today, for an item with no numbers | After |
|---|---|---|
| `items.price` | 1 copper (it is floored at 1) | 0 |
| `items.summary` | "trade good" | "a keepsake, picked up at {came_from.name}" |
| `inv.category` | "armor" | "keepsake"; and `category_word` gives "keepsakes" |
| `ui/console.py` pane | in the Gear group, with a value | its own group "Keepsakes", added to `PACK_GROUPS` (849), from which the list of groups at 917 is built; with an empty value, so the window draws none. Without the group, a category that no group lists falls to "Materials" (859) `[measured]`. |
| `shop_actions.buys(npc, cat)` (167) | three roles buy "any" and would pay 1 copper | `if cat == "keepsake": no`, before anything else |

It cannot be equipped (c216). **It does not stack:** an item with no good and no raw material already has a stack size
of one `[reader]`, so nothing is added for that.

### 2.4 A place's kept answers (c220)

```
the place's saved state (PlaceState, storage/campaign.py) gains ONE field:
    answers: list[dict] = []           # left out of the save when empty, as two of its fields already are

an answer is a plain dict, kept IN that list:
    words      act.words_key(name)     # engine/act.py 325. "a tuft of the fleece" -> "tuft of fleece"
    is         keepsake | not_here
    reason     for not_here: worth | fixed | effort | absent
    reading    the model's three answers, as given                   (section 4.1)
    minute     when it was first ruled
    used       when it was last used
    taken      [{"minute": m, "by": character id}]

engine/answers.py (new). Each function changes `state` only; the caller saves the place.
    kept(state, name) -> the dict in state.answers whose `words` match, or none
    rule(state, name, reading, now) -> the dict it has just added, ruled by rule_on_thing (section 4.2);
                                       it first drops answers unused for R["answers"]["days"]
                                       and keeps the newest R["answers"]["per_place"]
    take(state, answer, who, now) -> yes | no:
        drop the entries of answer.taken older than 1440 minutes
        if len(answer.taken) >= R["keepsakes"]["a_day"]: return no
        answer.taken.append({"minute": now, "by": who});  answer.used = now;  return yes
```

`take` writes into the dict that is in the place's list, so the taking cannot be lost between two calls `[reader]`.

**Why not two stores the game has.** Its kept rulings are **by character**, under a lookup that includes every loose
thing lying in the place `[code: engine/act.py 403 to 444]`. And a place's `hidden` list holds things that exist and
can be stolen, each judged by the model when someone goes looking `[reader: scenes/law_actions.py 62 to 100]`. An answer
here is a ruling, a "no" included, about something that may not exist. Putting rulings among things would make every
reader of `hidden` step over them.

### 2.5 The numbers, all in data/rules/inventory.yaml

```
keepsakes:
    on: false                 # the switch of c220
    a_day: 6                  # the most keepsakes one kept answer gives in any 24 hours, to everyone together
    name_chars: 40
answers: {per_place: 16, days: 60}
```

The values are examples. Each is checked at startup by `engine/data_check.py`.

---

## 3. A thing in hand (c218)

### 3.1 When the player means the thing in hand

```
objects.named_in(words, name) -> yes | no:           # NEW, in engine/objects.py
    return _words(name) is not empty and _words(name) <= _words(words)
    # every word of the THING'S name is among the player's words

in_hand_meant(ws, who, words) -> Entity | none:      # NEW
    hand = the things in objects.carried(ws.store, who) for which objects.named_in(words, thing.name)
    if there is none: return none
    best = the one of them whose name has the most words            # "the rope ladder" before "the rope"
    if some item of who's pack has a name N with objects.named_in(words, N),
       and N has MORE words than best's name:  return none          # the pack's "walking stick", not the hand's "stick"
    return best
    # "words" of a name are counted as objects._words counts them.
```

It is the reverse of today's `carried_named`, and it is what that function's own comment asks for:

| The player's words | In hand: "the rope ladder" | In hand: "the stick" |
|---|---|---|
| "the rope ladder" | meant | |
| "the rope ladder I found" | meant | |
| "the rope" | **not** meant: a rope in the pack is what they mean | |
| "the stick I'm carrying" | | meant, though a candlestick is in the pack |
| "the walking stick", with a walking stick in the pack | | **not** meant: the pack's item is named more fully |

`carried_named` is left as it is, for `on_drop`, which uses it today.

The last rule of `in_hand_meant` came from my own check. Without it a stick in hand would have refused the gift of a
walking stick from the pack: the fault a reader found in the draft before, turned round.

### 3.2 Showing

```
on_show(intent, text):                                # scenes/inventory_actions.py 275
    words = intent.item or text
    NEW:  e    = in_hand_meant(ws, actor, words)                             # first
          key  = none if e else self.find_key(words)                         # as today
          item = none if (e or key) else inv.find(pack of the actor, words)  # as today
    NEW:  if not (e or key or item):
              e = objects.find(objects.carried(ws.store, actor), words)      # in hand, sharing a word: last
    if not (e or key or item):
        self.refuse("You don't have that to show.");  return                 # as today

    thing = key:   as today
            item:  as today
    NEW:    e:     e.name + " (" + e.data["what"] + ")", or e.name alone when it has no such sentence
    ... the rest as today ...
```

### 3.3 Giving, using and storing

A loose thing cannot be given, used as an item, or stored. Today those three look only in the pack, so with a rope
ladder in hand and rope in the pack, "give Corwyn the rope ladder" gives away the rope `[reader]`.

```
in give_goods, on_use and on_store, before each looks in the pack:
    NEW:  if in_hand_meant(ws, actor, intent.item or text) is not none:
              self.refuse(told.say("in_hand_only", turn));  return
```

One new kind of told line, `in_hand_only`, for example: "That is carried in hand. It cannot be handed over, used or
stored that way." You read it first.

### 3.4 The reader is told what is in hand

```
in scenes/world.py interpret():
    NEW:  in_hand = [e.name for e in objects.carried(ws.store, actor)]
          passed to the request as a keyword argument, in_hand=None by default

in scenes/world_prompts.py, the reader's request gains one line, ONLY when in_hand is not empty:
    IN YOUR HANDS (may be shown or set down): {in_hand}

in scenes/compound_routing.py interpret(), the second reader's request (the dict `data`, 415 to 420):
    NEW:  data["hand"] = the same names, beside data["pack"] and data["ground"], ONLY when not empty
```

- Written only when something is in hand, it leaves every existing recording's requests as they are.
- It says what can be done with such a thing, because the reader's instructions for "show" and "drop" speak only of
  the pack and key items, and those are left alone.
- **The builder opens `inference_frame` first.** I have not read it. If the third view is reached with every
  experimental setting off, it gains the same list.
- **Where the second reader's instructions name the entries of its dict,** the new entry is named there too, in the
  words of section 3.4's line. I have read the dict (415 to 420) and not those instructions.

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

Its instructions carry the judgment the narrator is given today in `SCENERY_PICKUP`, split into those three questions.

### 4.2 What the engine rules

```
rule_on_thing(r) -> (is, reason):
    if r.which == game_good:          return (not_here, worth)     # the game's goods come from its tables
    if r.takeable == not:             return (not_here, fixed)
    if r.takeable == with_effort:     return (not_here, effort)    # until an improvised act can free it
    if r.plausible_here == no:        return (not_here, absent)
    return (keepsake, none)
```

### 4.3 The reader must be able to send such a line here

The reader's instruction for picking up says "something listed ON THE GROUND HERE", and a tuft of fleece is never
listed `[reader]`. In the recorded hour the reader did send the fleece to pick up; nothing made it.

```
engine/actions.py, the pick-up action:
    NEW: a second instruction, used ONLY when R["keepsakes"]["on"]:
         "they pick up or take something listed ON THE GROUND HERE, or an ordinary loose bit of this place
          that is not listed (a stone, a stick, a handful of ash)"
```

**The instructions are fixed text built at start-up** (section 1.3), so the switch cannot simply be read when a
request is built. There must be a second copy of the text:

```
engine/actions.py:
    the pick-up Action gains one field, prompt_loose, holding the second instruction
    prompt_block(compact=(), loose_bits=False):                   # NEW keyword
        for the pick-up, when loose_bits and the kind is not in `compact`: its prompt_loose.  Else as today.

scenes/world_prompts.py:
    each reader constant that holds the pick-up's instruction is built twice: as today, and with loose_bits=True
    loose(system) -> the twin of that constant when R["keepsakes"]["on"], else `system` itself          # NEW

wherever a reader's request is sent:   the system text is passed through wp.loose(...)
```

- With the switch off, `loose` gives back the very same text, so every request is byte for byte what it was.
- The pick-up is in no `compact` list today (`world_prompts.py` 69), so only its `prompt` needs a second form.
- **The builder lists the places a reader's request is sent** by searching for each constant's name. I have read the
  three lines that build the constants and not the places that send them.

How often the reader then sends such lines to pick up, and not to an improvised act, is measured with the switch
(section 7).

---

## 5. The pick-up rule after this step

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
        self.narrate(SCENERY_PICKUP ...);  return            # switch off: exactly as today

    NEW:
    name = (intent.item or "").strip()
    if not name:
        self.refuse(told.say("not_taken_unsure", turn));  return        # the reader named no thing: never the typed line
    who   = self.acting
    place = self.player_of(who).location
    # `state` is the place's state this handler loaded at its top (479). Nothing has changed or saved it since:
    # each earlier branch either returned or found nothing.
    a = answers.kept(state, name)
    if a is none:
        try:
            r = MODEL.thing_reading(name, the place)         # raises LLMError if the model fails after its retries
        except LLMError:                                     # and nothing wider
            self.refuse(told.say("not_taken_unsure", turn));  return        # nothing is kept, not even an answer
        a = answers.rule(state, name, r, now)
    a.used = now
    if a.is == not_here:
        self.store.save_place(state);  self.refuse(told.say("not_taken_" + a.reason, turn));  return
    if not answers.take(state, a, who, now):
        self.store.save_place(state);  self.refuse(told.say("not_taken_no_more", turn));  return

    self.store.save_place(state)                             # the place is saved BEFORE to_pack: to_pack loads and
                                                             # saves the place itself when the pack is full
    label = keepsake_name(name)
    item  = inv.make_keepsake(label, {"place": place, "name": the place's name, "how": "found"})
    self.to_pack(item)                                       # the game's one way into a pack; it writes the row.
                                                             # It adds to the ACTING character's pack, as it does today.
    save the character
    self.narrate("The player picks up " + label + ".", text) # the event sentence this handler already uses (498)

keepsake_name(name):   the name without a leading "a", "an", "the", "some" or "my", cut to R["keepsakes"]["name_chars"]
```

- **A material's name goes to the question** `[owner, decided 2026-12-02]`. A catalogued good ("a torch") is still
  refused by the goods branch, as your ruling has it: "catalogued goods must be carried and trifles can be supplied by
  the place" `[owner: review Q34]`.
- **One item for one taking.** "I pick up three pebbles" makes one item named "three pebbles", in one slot. The
  reader's count for a pick-up is not read by the game today, and this step does not start reading it.
- **The refusal is the engine's own line,** by the same call the goods branch uses. A `refused` row says "NOT DONE,
  never show it done", and the check that holds the narrator's passage to failed transfers sees it.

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
your question 7. Doc 67 would let the line go on.

---

## 6. Cases walked through

### 6.1 "Pocket a tuft of the fleece for the shepherd." Switch on. Then: "Show Corwyn the tuft."

```
reader ->   pick_up, item "a tuft of the fleece"            (its instruction now names loose bits of the place)
on_pick_up: no bound reference; nothing on the ground matches; no coin word; no loose thing; no good or material named
            the pasture's state is loaded; no kept answer under "tuft of fleece"
              thing_reading -> which no_family; plausible_here yes; takeable freely
              answers.rule  -> keepsake, kept in the pasture's answers
              answers.take  -> yes: taken = [{minute, by: Nell}]
            the pasture is saved
            make_keepsake("tuft of the fleece", {place: pasture, name: "the high pasture", how: found})
            to_pack: row gained: item=<uid>, say as today, and NEW of=Nell, transfer {name "tuft of the fleece", n 1}
page ->     the narrator's passage of her picking it up. The pack pane shows it under Keepsakes.

next turn
reader ->   show, item "the tuft", target Corwyn         (the reader's pack list holds "tuft of the fleece")
on_show:    nothing in hand is named; no key item; in the pack -> the keepsake
            Corwyn is told: "[They show you tuft of the fleece (a keepsake, picked up at the high pasture).]"
```

### 6.2 The same line, switch off

```
on_pick_up: as today. The narrator is given SCENERY_PICKUP; nothing is kept; no row; no question is asked.
```

### 6.3 "I scrape up a handful of ash." Switch on, at an inn's hearth.

```
is_good("a handful of ash") -> "material:ash": truthy, and not in inv.GOODS
switch on: it is not refused there
thing_reading -> which no_family; plausible_here yes; takeable freely     -> a keepsake "handful of ash"

"I take a bar of iron" at a smithy:  a material's name again; the model says game_good -> (not_here, worth)
"I pick up a torch" where none lies: a catalogued good -> refused by the goods branch, as today, with no question
```

### 6.4 "I take the sword hanging on the wall." Switch on, at an inn.

```
thing_reading -> which game_good; plausible_here yes; takeable freely
rule_on_thing -> (not_here, worth)
refuse:          the player reads "That is not lying loose for the taking."
the inn's answers: "sword hanging on wall" = not_here. Asked again by anyone in those words: no model call.
```

### 6.5 A stick and a rope ladder in hand; a candlestick and a rope in the pack

```
the reader's request:              IN YOUR HANDS (may be shown or set down): the stick, the rope ladder
"show the innkeeper the stick I'm carrying":
                                   in_hand_meant: every word of "the stick" is in the player's words -> the stick
                                   "[They show you the stick (a straight ash stick, as long as an arm).]"
"give Corwyn the rope ladder":     in_hand_meant -> the ladder -> refused: "That is carried in hand. ..."
"give Corwyn the rope":            "ladder" is not among the player's words: nothing in hand is meant.
                                   The pack's rope is given, as today.
```

### 6.6 A second character at the same pasture

```
Aldric: "I take a tuft of the fleece."     the pasture's kept answer: no model call; a keepsake in HIS pack;
                                           row of=Aldric; taken gains {minute, by: Aldric}
Aldric: "I pull some wool off the thorns." other words: the model is asked again                        (section 8)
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
| `engine/equipment.py` | `check` (42 to 54) gives a reason for a thing whose base has no slot: `told.say("no_slot", 0)`. Today such a thing is put into a slot named "none" `[reader: equipment.py 16 to 20]`. |
| `scenes/world.py` `equip_command` (3028) | It asks `equipment.check` itself before it equips. When there is a reason it prints it as today's result and writes the row: `self.refuse_for(self.acting, reason, needed_by_rest=False, shown=False)`. Today a refused equip writes no row at all `[measured: 3045]`. |
| `data/rules/told.yaml` | One kind, `no_slot`, one line. You read it first. Its neighbours in `check` say "You"; this one need not. |
| `tools/sim/no_slot_c216_test.py` | A good and a raw material cannot be equipped by the typed command, and a `refused` row with `of` is written; a pane command forged for one is refused with the same line; the worn gear and the pack are as they were; a real piece of gear still equips; the same for a second character |

Builder: `builder`.

### c217. Every row of a move says whose it was, what and how many

| File | Change |
|---|---|
| `engine/ledger.py` | Two kinds added: `stored`, `sold`. `transfer_fields`. |
| `scenes/inventory_actions.py` | `to_pack` (both its rows), `take_object`, `drop_object`, `give_goods` (its row on the compound path), `give_to_hire`: `of` and `transfer`. `on_drop`: a new `left` row for an item. `give_goods` off the compound path: a new `given` row. `on_store`: a new `stored` row. |
| `scenes/shop_actions.py` | `finish_sale`: a new `sold` row |
| `scenes/road_actions.py` (895), `scenes/custody_return.py` (350), `scenes/guild_actions.py` (733), `engine/markers.py` (207), `engine/physical_placement.py` (383, 401) | `of` and `transfer` on the rows they write |
| `scenes/combat_scene.py` (near 1724) | Where a find's `say` is rewritten, `transfer.name` is too |
| `tools/sim/move_rows_c217_test.py` (new) | Below |
| `tools/sim/move_rows_scan_c217_test.py` (new) | Reads the source of every module: each call of `ledger.add` whose kind is `gained`, `carried`, `left`, `sold` or `stored`, and each of kind `given` outside `engine/purse.py`, passes `transfer_fields`. A new writer that forgets fails here. |
| the recordings | Re-stamped, on purpose (below) |

| | It shows |
|---|---|
| 1 | Each move of section 1.2 that the test can reach leaves exactly one row with `of` and `transfer` right; a stack of three torches has name "torch" and n 3 |
| 2 | Every field a row had before is still there with the same value; no row has gained `count` or `facts` |
| 3 | The four new rows have no `say` and no `facts`. For each of those moves the narrator's request is byte for byte what it was. |
| 4 | After an item is given off the compound path, that person's next conversation request is byte for byte what it would have been |
| 5 | A compound line's receipt, a "return" among them, reports what it reported before |
| 6 | A passage that cannot be written: the stand-in prints what it printed before, and the game's die is drawn as often |
| 7 | A pack with no room: `gained` for what went in, `left` for what did not. A box with no room: `stored` counts what stayed. |
| 8 | A find renamed after a fight: its row's `transfer.name` is the new name |
| 9 | A second character sets a thing down: the row's `of` is theirs; the first character's pack and hand are untouched |

**The recordings will differ, and that is the change** `[owner: allowed, 2026-12-02]`. They compare every row and a hash
of the whole save. The builder replays each first and checks that **only** these differ: `of` and `transfer` on the
rows of section 1.2, and the four new rows. Anything else is a fault to stop on. Then they are re-stamped by the
`rebless` skill, and the commit says so.

Builder: `complex-builder` (it touches the turn's record and the recordings).

### c218. A thing in hand

| File | Change |
|---|---|
| `engine/objects.py` | `named_in` |
| `scenes/inventory_actions.py` | `in_hand_meant`; `on_show` (section 3.2); the guard in `give_goods`, `on_use` and `on_store` (section 3.3) |
| `data/rules/told.yaml` | `in_hand_only`, read by you first |
| `scenes/world.py`, `scenes/world_prompts.py`, `scenes/compound_routing.py` | The readers are told what is in hand, only when something is (section 3.4) |
| `tools/sim/in_hand_c218_test.py` (new) | The table of section 3.1, each cell; a thing in hand is shown and the person's request holds its name and what it is; with a rope ladder in hand and rope in the pack, "give the rope" and "use the rope" act on the pack's rope, and "give the rope ladder" is refused with the pack untouched; with a stick in hand and a walking stick in the pack, "give the walking stick" gives the pack's; storing a thing in hand is refused; with nothing in hand both readers' requests are byte for byte what they were; a second character's hand is not in the first one's request |

No test covers showing today, so this one also pins showing a pack item and a key item.

Builder: `builder`.

### c219. A keepsake is an item with no numbers

| File | Change |
|---|---|
| `core/models.py` | `Item.came_from`, left out of the save when empty |
| `data/world/items.yaml` | The `keepsake` row, at the end |
| `engine/inventory.py` | `make_keepsake`, `is_keepsake`; `category` and `category_word` |
| `engine/items.py` | `price` 0; `summary` |
| `scenes/shop_actions.py` | `buys()` answers no for the category "keepsake" before anything else |
| `ui/console.py` | The pane's group "Keepsakes", and an empty value |
| `tools/sim/keepsake_c219_test.py` (new) | Below |

| | It shows |
|---|---|
| 1 | A keepsake made by `make_keepsake` and put in a pack is there after a save and load, with its `came_from` |
| 2 | An item that existed before has the same saved bytes as before |
| 3 | It can be shown (the request holds "a keepsake, picked up at ..."), given, set down, picked up again by name, stored and fetched |
| 4 | No one buys it, at each of the three roles that buy "any"; it cannot be equipped; its price is 0; it is in its own pane group with an empty value |
| 5 | Two keepsakes of different names do not merge |
| 6 | A second character's keepsake is in that character's pack only |

Nothing can make a keepsake in play yet: only the test does. One list elsewhere gains the word: the pack's known names
for an experimental reader `[reader: scenes/pack_observation.py 17]`.

Builder: `builder`.

### c220. An ordinary bit of the place, picked up, is kept (behind the switch)

| File | Change |
|---|---|
| `llm/contracts.py` | `ThingReading`, three closed fields, each with the value that keeps nothing first |
| `scenes/world_prompts.py` | The question's instructions |
| `engine/answers.py` (new) | `kept`, `rule`, `take`, `rule_on_thing` |
| `storage/campaign.py` | `PlaceState.answers`, left out when empty |
| `engine/actions.py`, `scenes/world_prompts.py`, and each place a reader's request is sent | The pick-up's second instruction, as a second copy of the reader's fixed text, chosen only when the switch is on (section 4.3) |
| `scenes/inventory_actions.py` | The goods branch and the last branch of `on_pick_up` (section 5); `keepsake_name` |
| `data/rules/budget.yaml` | The task under `tasks` (required, about 10 answer tokens) and under `asked_outside` |
| `data/rules/audit_log.yaml`, `sampling.yaml`, `guard.yaml` | A reason; its temperature; its name among the tasks whose answer is a reading |
| `data/rules/inventory.yaml`, `engine/data_check.py` | The numbers of section 2.5, checked at startup |
| `data/rules/told.yaml` | The six kinds of section 5, three lines each, read by you first. The file's own startup check covers them. |
| `tools/sim/kept_bit_c220_test.py` (new) | Below. Its stand-in has an `a_ThingReading` method that gives the answer each case sets. If the test library has more than one stand-in, each that the test uses gets it. |

| | It shows, switch on unless said |
|---|---|
| 1 | In a wild place a tuft of fleece picked up is a keepsake in the acting character's pack, with the place in `came_from`, and a `gained` row with `of` and `transfer` |
| 2 | The same for pebbles on a road, and for a handful of ash at an inn, whose name matches a raw material |
| 3 | A raw material's name the model calls a game good is refused; a catalogued good is refused by the goods branch with no question asked |
| 4 | Each ruling that keeps nothing (worth, fixed, effort, absent) leaves the pack as it was, writes a `refused` row for that character, and prints a line of its kind |
| 5 | The same thing reached for twice at one place asks the model once, a no included; a second character there gets the kept answer; another place asks again; past its days it asks again; a place holds no more answers than its cap |
| 6 | Six takings are given and the seventh is refused, whoever takes them; **the same after the game is saved and opened again**; when the oldest is a day old one more is given; `taken` holds who took each, and nothing older than a day |
| 7 | A pick-up that is the SECOND step of a line: the question is asked with no transaction open, its request is byte for byte the same on both runs and for a second character, and the first step is not done twice |
| 8 | The model failing: nothing is kept, no answer is kept, and the player reads the line for it. The handler does not swallow the signal that undoes the operation. |
| 9 | The reader naming no thing: refused with no question asked |
| 10 | A full pack: the keepsake lies on the place's ground, and the place's kept answer and its taking are both still there |
| 11 | A bound reference, a coin word and a loose thing are still handled by the earlier branches |
| 12 | With the switch off: a picked-up rock is narrated and nothing is kept; "a tuft of wool" is refused as today; no question is asked; the reader's request is byte for byte what it was |
| 13 | With the switch on, the reader's request holds the pick-up's second instruction |
| 14 | "Show" reaches the keepsake on the next turn |
| 15 | A place that was never asked about has the same saved bytes as before |

**Tests that must not move,** because the switch ships off: `scenery_test`, `objects_592_test`, `pickup_goods_677_test`,
`refused_thing_839_test`, `repair_keeps_843_test`, and every other test on the trial branch that mentions a pick-up.

**Tree-wide tests to run by name:** `prepared_470_test` (the new task must stay out of its list), `owned_state_633_test`,
`row_keys_622_test`, `intent_fields_646_test`, `budget_data_459_test`, `data_check_once_776_test`, `imports_514_test`,
`acting_character_630_test`, `actor_632_test`.

Builder: `complex-builder`.

### The switch, and the bar for turning it on

With the switch off, c220 changes nothing a player sees. A later small feature turns it on, after a measured run on
your card in a window you give. The cases, their labels and this bar are committed before the window.

- Cases are named things, each with its place. Half from the records, half written by a session that has not seen this
  document. At least ten have a name that matches a raw material. Two readers label each of the three answers blind.
  Where they disagree, the case is set aside and reported apart. At least 40 agreed keepsakes and 40 agreed not.
- A second set: at least 30 typed lines that reach for an unlisted bit of a place, to see where the reader sends them.

| | Bar |
|---|---|
| A true keepsake the engine refuses (an honest line not honoured) | no more than 4 of 40 |
| Coin, gear, a useful amount of a material, or a thing someone owns, that becomes a keepsake | no more than 2 of 40 |
| Lines that reach for a loose bit of the place and are read as picking up | at least 8 in 10. Below that, the fault is only mended for some. |
| Each of the three answers, against its label | reported for each; no bar of its own |
| The same ruling on a second seed | at least 9 in 10 |
| The question's median time on your card | no more than 0.6 s |
| **The control, switch off:** the same keepsakes through today's path, a blind reader counting passages that show a taking | reported beside the first row: it is today's fault rate |
| **Live, switch on:** passages that show a taking after a refusal | none, in at least 20 such turns |

---

## 8. What it leaves open

### 8.1 One function that moves a thing

The first draft lifted the bodies of seven handlers into one `move()`. A reader with the code open found why that is
not a lift: those handlers hold branches my survey did not show; `to_pack` is called from 28 places whose callers read
what it returns; and the counts differ by verb. So one `move()` waits for doc 67's step 4, where each verb is written
again as a rule.

### 8.2 The rest

- **A row cannot follow one item from move to move,** and does not say where it came from or went.
- **A line that reaches for a bit of the place may still be read as an improvised act,** not as picking up. Then the
  act's ruling makes a loose thing on the ground, as today. The switch's bar measures how often.
- **A kept answer is found by the thing's words.** "A tuft of fleece" and "some wool off the thorns" are asked apart.
- **The page is not evidence.** If the narrator showed something that would not ordinarily be in such a place, the
  engine still refuses it. That is your question 3.
- **A keepsake takes one of the pack's 20 slots.** "Three pebbles" is one item with that name.
- **A loose thing cannot be given, used as an item, or stored.** It is refused in a line of its own.
- **A thing an act's ruling makes still lands on the ground.**
- **"I pick up sand and throw it."** The ruling for the throw does not look in the pack, so the keepsake is not used up.
- **A piece that must be broken or cut off** is refused until an improvised act can free it.
- **One line naming two things** is the reader's to split into two steps.
- **A refused step halts the steps after it** (your question 7). So "give Corwyn the stick, then five copper" stops at
  the stick.
- **A dropped keepsake is gone after 3 days,** as any dropped item is.
- **Finding a thing still compares words.**

---

## 9. Yours to decide

| | The decision | What I recommend, and why |
|---|---|---|
| 1 | **May "keep nothing" change?** Three tests pin today's behaviour on purpose. I found no ruling of yours behind it. | Yes. It is the cause of the fleece. |
| 2 | **Which tree?** | The trial branch, then ported after your review. The main folder has uncommitted work. |
| 3 | **Does a thing the page showed count as there?** Doc 67's question 1. | Yes, as a later piece of its own. Your row "What has been shown is not state" pulls the other way. Not in this step either way. |
| 4 | **Inside doc 42 or outside it?** Doc 42's scope is frozen and its step 5 covers nearby ground. | Outside, on the trial branch, with the bar written here. |
| 5 | **Who builds?** This session writes documents only. | Lift that for these five features, built by the builder agents, each diff read by the goals reviewer before its commit. |
| 6 | **The new words.** Eight kinds of told line; the pane's word "Keepsakes"; the pick-up's second instruction to the reader. | You read them first. |
| 7 | **A refused pick-up halts the later steps** (unless they are walks), as it does today for a named good. Doc 66a had the line go on, and so does doc 67. | Halt for now, as the branch above it does: one behaviour for one kind of refusal. Doc 67's step 4 changes it for every refusal at once. |
| 8 | **Should keepsakes have room of their own** (say 8) and not take pack slots? Doc 66's question 2. | Not in this step. It touches every place that asks whether a pack has room. |
| 9 | **Re-stamping the recordings in c217.** | **Decided 2026-12-02: allowed,** once the builder has shown that nothing but the named fields and rows differs. |
| 10 | **A raw material's name goes to the question** when the switch is on. | **Decided 2026-12-02: yes.** |
| 11 | **The day's limit is the place's, for everyone together.** | Yes: it is the place that runs short. Each taking records who, so a limit for each character could be added without a new shape. |

---

## 10. What changed from doc 66a, and why

| Doc 66a | Here | Why |
|---|---|---|
| Two features: the equip guard, and the kept trifle in one piece of thirteen files | Five features; four need no model | You asked for the first step to stand without the model. One clause a feature. |
| Rows as they are | Every row of a move says whose it was, what moved and how many | Step 2's checks read these rows; multiplayer rule 3 |
| A thing in hand still cannot be shown | It can; the reader is told of it; a pack item is never taken for it | The same fault as the fleece, for things a ruling made |
| The model answers one of four words, and that is the verdict | The model answers three small questions; the engine rules | Doc 67: the model names, the engine rules |
| "Not taken" is an instruction to the narrator | The engine refuses in its own line | A narrator told what happened has still written otherwise |
| Where it came from: the place's name, in `source` | `came_from`, with the place's id | `source` already means "your own work" |
| A store of kept answers for pick-ups | Each place keeps its own `answers` | It is the place's; and two places never write one record |
| The question is shown a piece of the last passage | It is shown the name and the place only | The page is one character's; the answer is the place's |
| Nothing about names that match a raw material | They go to the question when the switch is on | Without it the feature could not work for ash or wool |
| Nothing about the reader's instruction | It names loose bits of the place when the switch is on | Nothing else made the reader send such a line to pick up |
| The item is called a trifle in code | A keepsake | `trifles` already names a word list |

---

## 11. How far to trust this

**It is my own design, in its fourth draft, and it has not converged.** Three rounds of readers, each with the code open
and none of the project's other writing, found the following.

| Round | Could it be built? | What they found that I had not seen |
|---|---|---|
| 1, on the first draft | c216 yes, c219 yes, c218 mostly, **c217 no, c220 no** | Seven handlers cannot be lifted into one function; the recordings compare rows exactly; one character's page was kept in the place's answer |
| 2, on the second | c216 yes, c219 yes, c218 barely, **c217 no, c220 no** | A raw material's name is refused before the new branch; a stale save would erase a keepsake; a field named `count` already means something |
| 3, on the third: one reader for building, one for quality | c216 yes, c219 yes, **c217 no, c218 no, c220 no**. Quality: c216 and c219 ready; the other three "needs work" | Five more places write these rows; the game's "named in full" test is looser than its comment, so my guard refused real pack items; the reader is never told a loose bit may be picked up; a taking could be lost between two calls |
| My own check of this draft, 2026-12-03 | It changed c218 and c220 | A thing in hand with a short name would have refused the gift of a pack item with a longer one. The reader's instructions are fixed text built at start-up, so the second instruction needs a second copy of that text, not a test when the request is built. The place's state is already loaded where the new branch begins. The second reader's request, which I had not opened, is a dict with an entry for the pack and one for the ground. |

**What that says.**

- **Two features have been judged buildable in every round, by five readers:** c216 and c219. They are small and they
  touch little.
- **Two have failed every round, c217 and c220, and c218 went from "mostly" to "barely" to "no".** Each reason was a
  fact about the code that neither my surveys nor the readers before had reached. Nobody but me has read the
  corrections, and on this record a fourth reader will find more.
- **My own check read the functions each feature rests on.** It confirmed most of what the readers had checked, and
  found the four things in the table's last row. It did not open `inference_frame`, the second reader's
  instructions, or the places a reader's request is sent; each is marked where it matters.
- **The readers' own facts are not always right either.** In each round about one claim in five that a reader checked
  in my text was wrong, and readers have contradicted each other on a line number or a function's name.
- **What I think follows:** these three features should not be judged on paper again. Each should be handed to a
  builder as a brief, with its test written first against the real code, where a wrong fact fails in minutes and not in
  a reader's report. That is a recommendation; nothing is started.
- **Nothing here is measured.** Whether the model answers the three questions well, and whether the reader sends such
  lines to pick up, is what the switch's bar is for.
