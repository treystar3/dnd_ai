# 72a. Build B1: one way to reduce a word, one list, one resolver

**Evidence now, not the governing text (2026-12-03).** Doc 72, section 4.2, holds build B1 with every amendment
applied, and governs. This document and its `CHECKS.md` are kept as the record of how B1 was specified and checked.


**What this is.** The first build of the engine plan (doc 72), cut out to stand by itself so that it can be checked
and frozen while the rest of the plan still moves. Where it differs from doc 72, section 3.2, this stands.

**Status.** A proposal, written on 2026-12-03 at the owner's word ("Yes, B1 first"). Nothing in it is approved or
built. It changes no code. `72a_b1_one_resolver/CHECKS.md` records what has checked it, and its amendments.

**How its facts were made.** Every list, count and worked case here comes from one read-only script, and its whole
output is `72a_b1_one_resolver/FACTS.md`, with the script's text at its end. Nothing in those tables is typed by hand.

---

## 0. Read this first

### 0.1 The build on one page

1. **It adds one module, `engine/holding.py`,** with six small functions, two of them a single expression each, and
   two records: a way to reduce a word, a list of what a character holds or can reach, and a rule that picks the
   thing a phrase means.
2. **It adds two test files.**
3. **It edits no existing file, and nothing in the game calls it.** A player sees no difference.
4. **Why build what nothing calls.** Today eight functions look a name up among things held, lying or for sale, at
   57 places `[measured: FACTS 2]`, and under them a word is matched in several ways that disagree (section 1). The
   later builds of doc 72 move those places onto this one rule, a kind of action at a time.
   B1 puts the rule in place and measures it against today's, on the game's own names, before any of them moves.

### 0.2 How to read the pseudocode

- It is not any one language. Indented lines belong to the line above them.
- `# today:` names an existing function. A builder calls it and does not write a second one.
- `NEW` marks what does not exist yet.
- `ws` is the scene object every handler has. `actor_id` is the acting character's id, `ws.acting` today.

### 0.3 How claims are marked

- `[measured: FACTS n]` made by the script; section n of `FACTS.md`.
- `[checked]` read by me in the trial branch, `codex/trial-62`, on 2026-12-03.
- `[read: FC_B1]`, `[read: FC_B1b]` found by the fact check of that name. Its report is beside this file.
- `[read: R1]` found by the fresh build reader. Its report is `R1_build_reader.md`, beside this file.
- `[owner]` the owner's words or decision. `[mine]` my judgment.

---

## 1. The fault it mends

A typed name is matched to a thing by whichever function the handler happens to call. Under those functions a word
is reduced and matched in several ways, and they disagree. The table shows four `[checked]`. Two more finders,
`equipment.find` and `ware_asked`, are counted in the fence (section 7) and I have not read how they match.

| Function | Where | How it reduces a word | How it matches |
|---|---|---|---|
| `inventory.find` | `engine/inventory.py` | Strips every trailing "s" | The word is anywhere inside the item's text, even inside another word. The first best score wins |
| `inventory._stem` | the same file | "-ves" to "-f"; drops "es" after ch, sh, ss, x; else one "s" | A word rule only. `is_good` and others use it; `find` does not |
| `objects.find` | `engine/objects.py` | Strips trailing "s" from a word over three letters | Whole words of the name, three points each; of the description, one each; three points needed |
| `find_key` | `scenes/inventory_actions.py` | Strips every trailing "s" | The word is anywhere inside the key item's name |

What that costs, measured on one pack that holds one of every good, base item and raw material the game has, 190
items `[measured: FACTS 3, 5]`:

| | Today's `inventory.find` | The rule of this build |
|---|---|---|
| Each name typed as itself: picks that item | 188 of 190 | 190 of 190 |
| Each name typed as its plural, by the game's own pluraliser: picks that item | 165 of 173 | 173 of 173 |

The two it gets wrong today: "torc" picks the torch, and "raw iron" picks raw bog iron. Among the plurals, "torches"
finds nothing and "raw ashes" picks raw copper.

---

## 2. What it touches

**New files.**

| File | What |
|---|---|
| `engine/holding.py` | `SMALL`, `stem`, `words`, `Ref`, `Found`, `reach`, `item_ref`, `same_lot`, `resolve` (section 3) |
| a test file in `tools/sim` for the rule | The tests of section 6 |
| a test file in `tools/sim` for the fence | The count of section 7 |

Test files are named as the project names them: a name, the feature's number, `_test.py`.

**Existing files changed: none.**

**Existing functions it calls `[measured: FACTS 1]`.** `inventory._stem`, `inventory.ground_items`,
`inventory.interchangeable_lots`, `inventory.alike`, `items.base_of`, `objects.carried`, `objects.here`,
`ws.player_of`, the `ws.minutes` property, `ws.store.load_place`. FACTS 1 gives the file, line and signature of each.
All are reads.

**Who calls the new functions.** The tests. No handler, no model call, no save.

**Who reads what it writes.** It writes nothing: no row, no save, no file.

**Tests that will read the new file without being told to `[measured: FACTS 9]`.** 48 tests read the shared list of
game files and so read every file under `engine/`. Three matter for how `holding.py` is written:

- `owned_state_633_test` fails on a module-level name that is written after import. So `SMALL` is a constant, and the
  module keeps no cache.
- `acting_character_630_test` looks at every function that has a parameter named `actor_id`, `char_id` or
  `character_id`, and fails if it reads the scene's player, its place or its acting id `[checked]`. So `reach` names
  its parameter `actor_id`, which puts it under that fence, and reads a character only through
  `ws.player_of(actor_id)` `[read: R1]`. (`actor_632_test` counts `self.player`, but only under `scenes/` and
  `services/`, so it does not see this file.)
- `line_patterns_648_test` counts every search of a pattern or a word over the typed line, file by file, and a count
  may only fall `[checked]`, in the test's own header. `words` is such a search once a handler hands it the line. In B1
  nothing does, so I expect no count to move; the builder runs this test to confirm it. The first kind moved onto the
  rule will move counts, which that test allows only beside a line in its `RAISED` table. That is a matter for that
  build (doc 72, 3.5).

Others the fact check named that any new game file must pass `[read: FC_B1]`: `determinism_439_test` (no unseeded
chance), `channel_580_test` (game code does not print), `imports_514_test`, `built_check_775_test`.

---

## 3. The pseudocode

```
# engine/holding.py  (NEW)

SMALL = {"the","a","an","of","some","my","that","this","it","up","pick","take","grab","lift","and","to","from",
         "leave"}
                                              # today: objects._STOP, 17 words, and one more: "leave"

stem(w) -> str                                # the key a word is matched by. Never shown.
    if len(w) > 4 and w ends in "ies":  w = w without its last three letters, then "y"     # "reliquaries"
    r = inventory._stem(w)                    # today: "torches" -> "torch", "leaves" -> "leaf", "sacks" -> "sack"
    if len(r) >= 4 and r ends in "ve":  r = r without its last two letters, then "f"       # "glaive" -> "glaif"
    else if len(r) >= 4 and r ends in "ff":  r = r without its last letter                 # "staff" -> "staf"
    return r

words(text) -> set of str                     # the one way a name or a phrase is reduced
    low = lower(text) with "_" and "-" turned to spaces
    return { stem(w) for w in every run of the letters a to z in low
             if len(w) > 1 and w not in SMALL and stem(w) not in SMALL }

Ref                                           # one thing a character holds or can reach. A frozen record.
    store    "hand" | "pack" | "worn" | "key" | "ground" | "lying"
    id       the thing's own id in that store: Item.uid, KeyItem.id, or Entity.ref
    name     its own name: an item's `name`, without its title or a count; a key item's or a loose thing's `name`
    extra    other words it answers to (an item's title, good, material and base name), or ""
    n        how many: an item's quantity; 1 for anything else
    thing    the record as it was loaded when `reach` ran. For reading: see 3.1
    slot     for a worn thing, the slot it is worn in; else ""

Found                                         # what resolve returns. A frozen record.
    ref      the Ref meant, or none
    also     the other Refs that ranked exactly the same, in the order listed, less other lots of the same thing

reach(ws, actor_id, among) -> list of Ref     # in the order of `among`. Reads only.
    player = ws.player_of(actor_id);  c = player.character
    out = []
    for store in among:
        if store is not one of the six names above: raise ValueError  # a store nobody defined is a fault
        if store == "hand":   out += [ Ref("hand", e.ref, e.name, "", 1, e, "")
                                       for e in objects.carried(ws.store, actor_id) ]
        if store == "pack":   out += [ item_ref("pack", it, "")  for it in c.inventory ]
        if store == "worn":   out += [ item_ref("worn", it, slot)  for slot, it in c.equipment.items() ]
        if store == "key":    out += [ Ref("key", k.id, k.name, "", 1, k, "")  for k in c.key_items ]
        if store == "ground": out += [ item_ref("ground", it, "")
                                       for it in inventory.ground_items(ws.store.load_place(player.location), ws.minutes) ]
        if store == "lying":  out += [ Ref("lying", e.ref, e.name, "", 1, e, "")
                                       for e in objects.here(ws.store, player.location, ws.minutes) ]
    return out
item_ref(store, it, slot) = Ref(store, it.uid, it.name,
                                it.title + " " + it.good + " " + it.material + " " + items.base_of(it).name,
                                it.quantity, it, slot)
                                              # the texts inventory.find reads today; it reads name and title as one
same_lot(a, b) = a.store == b.store and both hold an Item
                 and (inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing))
                                              # today: two stacks one can stand for the other (the test
                                              # inventory.find(unambiguous=True) uses), or two pieces of gear
                                              # the same in all but their id

resolve(refs, phrase, whole_words=false) -> Found
    asked = words(phrase)
    best_ref = none;  best_rank = none;  also = []
    for r in refs, in order:
        own  = words(r.name)
        more = own | words(r.extra)
        shared = { w in asked : w is in more,
                               or (not whole_words and len(w) >= 3 and w is inside some word of more) }
        if shared is empty: continue
        full = own is not empty and own <= asked        # the phrase says every word of the thing's name
        rank = (1 if full else 0,  size(own) if full else 0,  size(shared))
        if best_rank is none or rank > best_rank:   best_ref = r;  best_rank = rank;  also = []
        else if rank == best_rank and neither best_ref nor anything already in also is same_lot with r:
                                                    also.append(r)      # the earlier one keeps the place
    return Found(best_ref, also)
```

### 3.1 Each choice, and what it rests on

**`SMALL`.** The 17 words `objects.find` already leaves out, and "leave" `[measured: FACTS 1]`. The verbs are in it
because a handler hands the whole typed line over when the reader named no thing. "leave" is added because the rule
below turns "leave" into the same key as "leaf". A word of one letter is dropped as well. It is what a possessive
leaves behind ("seer's" gives seer and s), and with it kept, "the seer's cowl" picked an archmage's raiment from a
pack that held no cowl `[read: FC_B1]`; with it dropped it finds nothing `[measured: FACTS 8]`. And a word is dropped
when its key is one of the small words, so that "picks" goes as "pick" does: without that, "picks up the stone"
found a pickaxe through the word inside a word `[read: R1; measured: FACTS 8]`. "leaves" is not dropped by it: its
key is "leaf", and the small word is "leave".

**`stem`: three rules over today's one, each for names the game has `[measured: FACTS 4]`.** Of the 230 different
words in the game's item names (leaving out small words and words under three letters), 11 reduce to a different
key than their own plural under `inventory._stem` alone. The "-ve" rule mends five (glaive, weave and three names
ending in "weave"). The "-ies" rule mends three (hearty, ivory, reliquary); no name word ends in "ie", which is the
kind that rule would break. The "-ff" rule is for the three names ending in "staff": it gives "staff" and "staves"
one key. Three words are left: handaxe, battleaxe and greataxe reduce to a key one letter longer than their plurals
do. As a name the reader gave they are still found, because the shorter key sits inside the longer (below), though
not as a name said in full; with `whole_words` they are not found. A rule for them was tried and taken out: it
stopped "the axe" from finding a battleaxe `[measured: FACTS 10]`. No name word ends in "fe", so there is no rule
for it.

**A word inside a longer word counts, from three letters up.** `inventory.find` counts any typed word found anywhere
in an item's text, so "axe" finds a battleaxe and "bow" a crossbow, and so does a stray "i": the line "I look around"
finds raw iron today `[measured: FACTS 8]`. The floor of three letters keeps the first two and drops the third.

**`whole_words`: a stricter way to match, meant for a whole typed line.** A handler today uses `intent.item or
text`: the name the reader gave, or else the whole typed line `[checked]`. Most words of a whole line are not about
the thing. With silverleaf in the pack, the line "she leaves it" would pick the silverleaf through the word inside a
word; with `whole_words` it finds nothing `[measured: FACTS 8]`.

It has a cost, also measured `[measured: FACTS 8, 10]`. With `whole_words`, a short word that is only the end of a
longer name finds nothing: "I drop my sword" finds a longsword today and nothing under it, and the same holds for
"bow", "axe", "wood" and "leaf". The cost is paid only when the reader names no thing: handed "sword" as a name,
the rule finds the longsword in a pack whose only sword it is.

**B1 builds both ways of matching and chooses neither for the game.** Which one a handler passes when the reader
names nothing is decided when the first handler moves (section 9, item 3).

**The rank.** A thing whose whole name is said beats one that only shares words; of two said in full, the longer
name wins; then the more words shared; then the earlier in the list. That is what makes "the rope" mean the rope and
not the rope ladder, and "the longsword" the longsword and not the iron longsword listed before it. A title is not
part of the name: "Dawnbreaker, Bane of Wyrms" is said in full by "Dawnbreaker", and its title and its base
("longsword") count as shared words only. So "Dawnbreaker longsword" picks it over a plain longsword, and "the
longsword" picks the plain one `[measured: FACTS 8]`.

**`also`.** When two things rank the same, the first is returned and the rest are named in `also`. Nothing reads it
in this build. It is there so that a later build can ask the player which was meant without a second rule. Two
stacks of the same thing are not a tie: they are left out by the same test `inventory.find(unambiguous=True)` uses
today. Nor are two pieces of gear that differ in nothing but their id (`inventory.alike`): nobody could say which
was meant `[read: R1; measured: FACTS 8]`.

**`reach` only reads, and reads through the character named.** It loads the place afresh for the ground, and
`inventory.ground_items` drops what has lain too long from that loaded copy only `[checked]`. `ws.player_of` answers
for the scene's own character and raises `ValueError` for any other id today `[checked]`; a test stands a second
character behind it with `simlib.stood_beside` (section 6).

**The item box is not listed in this build.** Whether a box is here is asked today through `ws.can_store`, which
takes no character: it reads the scene's own player, and it drops a summoned box whose time has run out from memory
`[read: FC_B1, R1]`. Listing the box for a named character needs that function to take one, which is an edit to
existing code. It lands with the `store` kind (doc 72, 3.7), where the box is first needed.

**`Ref.thing` is for reading.** For the pack, worn things and key items it is the live record. For the ground and
for loose things it is a copy made when `reach` ran, and a rollback replaces the character's record whole
`[read: R1]`. So a later move acts on the store and the id and looks the thing up again (doc 72, 3.4), and never
changes `Ref.thing`.

**Loose things are listed as the handler reads them.** `take_object` reads `objects.here`, and so does `reach`. The
reader's own list (`targets.targets_for`) reads them through `objects.within_reach`, which hides some
`[read: FC_B1]`. The two disagree today. Which is right is settled when `pick_up` is moved.

**What `reach` does not list.** People, parts of a place, roads, situations. Those are listed for the reader by
`targets.targets_for` today, and joining the two lists is a later build of doc 72. A shop's wares are in neither.

---

## 4. The worked cases, run

Every row was run by the script: the left answer through today's code in the order `on_drop` uses it (a thing in
hand named in full, then the pack, then a thing in hand loosely; key items and its trial branch left out), the right
through the rule above `[measured: FACTS 8]`. FACTS 8 has every row, 47 of them. These are the fourteen that differ,
one that shows a limit, and three where nothing changes.

"Run as" is my choice of how to run the case, not a measurement of the reader: "a name" means the phrase was
handed over as the name the reader gave; "the whole line" means the reader is taken to have named nothing.

| Held | Typed | Run as | Today | The rule | |
|---|---|---|---|---|---|
| A rope ladder in hand, rope in the pack | "the rope" | a name | The rope ladder | The rope | differs |
| A torch in the pack | "torches" | a name | Nothing | The torch | differs |
| An iron longsword, then a longsword, in the pack | "the longsword" | a name | The iron longsword | The longsword | differs |
| Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack | "the longsword" | a name | Dawnbreaker | The plain longsword | differs |
| A torch, then a torc, in the pack | "the torc" | a name | The torch | The torc | differs |
| Raw bog iron, then raw iron, in the pack | "the raw iron" | a name | Raw bog iron | Raw iron | differs |
| A reliquary in the pack | "reliquaries" | a name | Nothing | The reliquary | differs |
| A quarterstaff in the pack | "staves" | a name | Nothing | The quarterstaff | differs |
| A quarterstaff in the pack | "quarterstaves" | a name | Nothing | The quarterstaff | differs |
| Silverleaf in the pack | "the leaves" | a name | Nothing | The silverleaf | differs |
| Raw iron in the pack | "I look around" | the whole line | Raw iron | Nothing | differs |
| Silverleaf in the pack | "I leave the rest here" | the whole line | The silverleaf | Nothing | differs |
| A battleaxe in the pack | "I drop the axe" | the whole line | The battleaxe | Nothing | differs, and a loss |
| A longsword in the pack | "I drop my sword" | the whole line | The longsword | Nothing | differs, and a loss |
| Raw griffon down in the pack | "I set down the lamp" | the whole line | Raw griffon down | Raw griffon down | same, and wrong both ways |
| A handaxe and a battleaxe in the pack | "the axe" | a name | The handaxe | The handaxe; `also` names the battleaxe | same |
| Studded leather and leather armor in the pack | "the leather" | a name | Studded leather | Studded leather; `also` names leather armor | same |
| An archmage's raiment and traveler's clothes in the pack | "the seer's cowl" | a name | Nothing | Nothing | same |

The kept reading cases (`data/replay/interp_cases.yaml`) name a thing in 72 steps, 35 different phrases. Asked of
the one big pack, the two give the same answer every time `[measured: FACTS 7]`. "The same" includes equally wrong:
that pack lacks much of what those cases name (a key item, a quest's title, a room, an ability), so both find nothing
for 12 of the steps and both pick a wrong thing for some others. It says the rule does not disturb what the two
already agree on, and no more.

**Each "differs" is a change a player would see once a handler uses the rule.** None is taken on my word. I think
eleven of the fourteen are plain fixes, "the leaves" for silverleaf could be ruled either way, and the two whole
lines that name a thing by the end of its name are losses. They are the owner's to rule before the first handler
moves (doc 72, section 9, item 6), and B1 itself changes none of them. When the five places that use
`inventory.find(unambiguous=True)` move, the rank will also settle some ties they refuse today; that is one more
difference to rule then `[read: R1]`.

---

## 5. The comparison tool is not part of B1

The first text of this document put a tool here, `tools/resolve_compare.py`, to run the rule beside today's finders
on real play. The fresh reader could not build it from the text, and was right `[read: R1]`. It needs three things
that belong to the first build that moves a handler (doc 72, 3.6), not to this one:

- **The play to read.** The tree keeps three recordings (`data/replay/sessions`: `stub_short`, `stub_party`,
  `stub_fight`). To stand at a turn of one, it must be replayed (`tools/rerun.py`), and a replay writes a scratch
  save. So the tool is not read-only, and it needs a place in the replay to look from.
- **A table from each kind of action to the stores its handler reads and the order it asks today's finders in.**
  Only `drop`'s is written down (FACTS 8). Each kind's is made when that kind is moved.
- **What counts as typed.** The reader's `item` for a step, or the whole line when it gave none.

What B1 has in its place: the script's rehearsal on every name the game has (section 1, section 4), kept as tests
that run with the suite (section 6). What it lacks until the tool exists: real packs with real gear names, things in
hand and lying loose, and key items.

---

## 6. Tests, each named by the fault it catches

**How they are set up.** `simlib.campaign(...)` gives a scene and its store, as `acting_character_630_test` does
`[checked]`. `resolve` and `words` need no scene: they take plain records. The save's digest is
`storage/statehash.py digest(store)`. A second character is stood beside the scene's own with
`simlib.stood_beside(ws, "another", location=...)`, which puts a copy of the player's record behind `ws.player_of`
under that id, and is taken away with `del ws.player_of`, as `acting_character_630_test` does `[checked]`. The
plural of a name, for the second row, is the game's plural (`quests.plural`) of the part before " of "; a name that
already ends in "s" is left out, which leaves 173 of the 190 `[measured: FACTS 5]`.

| Test | The fault it catches |
|---|---|
| Every good, base item and raw material the game has, in one pack: each name typed as itself picks that item | A name that picks another thing (today: "torc", "raw iron") |
| The same pack: each name typed as its plural, by `quests.plural`, picks that item | A plural that is not found, or finds another thing (today: eight of 173). It also fails the day a new name breaks a `stem` rule, such as one ending in "ie" |
| Each word of those names and its plural reduce to the same key, but for a list of exceptions kept in the test (three today), which may only shrink | Two word rules that disagree |
| `words("leave")` is empty, `words("leaves")` is the key of "leaf", and `words("picks")` is empty | A small word's other forms let through, or a word that only shares a key with one dropped |
| The fuller name wins when both are said ("the rope ladder", a rope ladder and a rope) | The pack's rope taken for the rope ladder |
| A phrase that says a shorter name whole does not pick the longer ("the rope"; "the longsword" with an iron longsword listed first) | The reverse of it |
| A titled item: "Dawnbreaker longsword" picks it over a plain longsword, and "the longsword" picks the plain one | A title counted as part of the name |
| "my old longsword" picks an iron longsword that is the only sword held | A thing no longer found through its base name |
| Of two things neither named in full, the one that shares more words wins | The third step of the rank lost |
| "pick up the stone" and "picks up the stone" do not match a pickaxe | A verb in the typed line read as part of a name |
| "axe" finds a battleaxe and "bow" a crossbow; a word of two letters inside a name finds nothing; "I look around" finds nothing in a pack that holds raw iron | The floor on a word inside a word set too high, too low, or left out |
| "the seer's cowl" finds nothing in a pack that holds an archmage's raiment and traveler's clothes | A possessive's "s" counted as a word |
| With `whole_words`: "she leaves it" finds nothing in a pack that holds silverleaf; "I drop the torch by the door" finds the torch | A whole line matched by a part of one of its words |
| Two different things that rank the same: the first listed is returned and the other is in `also` | A tie settled silently, or by something other than the order |
| Two stacks of the same thing, and two plain longswords: the first is returned and `also` is empty | The same thing reported as a tie with itself |
| One thing, then two stacks of another that ties with it: `also` names the other thing once | A stack listed twice in a tie (found by the second check) |
| A name typed with a hyphen or an underscore ("wolf-hide") finds raw wolf hide | A joined word read as one word |
| "sword" finds a longsword as a name the reader gave, and finds nothing with `whole_words` | The two ways of matching confused |
| A phrase that shares no word with anything, an empty phrase, and a phrase of small words only: `ref` is none and `also` is empty | Something picked for a line that names nothing held |
| `reach` lists each store asked for, in the order asked, and no other; each Ref carries the store, the thing's own id, its count and the record, and a worn thing its slot | A store read that the handler never reads; a Ref a later move could not act on |
| `reach` with a store name that is not one of the six raises `ValueError` | A misspelt store read as an empty one |
| `reach` changes nothing: the save's digest, and the player's record dumped whole (`ws.player.model_dump()`), are equal before and after | A list that tidies as it reads, in the save or in memory |
| `reach` for a second character stood beside the first, with its own pack and standing elsewhere: it lists that character's things and what lies where that character stands, and none of the first's | State read from the one player |
| `reach` for an id the scene holds no character for raises `ValueError`, as `ws.player_of` does | A character invented for an unknown id |

---

## 7. The fence

A count that may only fall, as the project already keeps for other things.

```
finder_census_test  (NEW)
    files = game_files(), less engine/holding.py      # today: tools/sim/game_files.py, the project's own list
    count = the calls in those files of
            find, take or pick_up of engine/inventory.py, find of engine/equipment.py, find of engine/objects.py,
                under whatever name the file imports the module,
            and of any method named find_key, carried_named or ware_asked
    assert count == CENSUS                    # 57 when B1 lands. Lowered, in the test, by each kind that is moved.
```

The count is held equal, not only capped, as the project's other counts are ("a count that fell is lowered here",
`acting_character_630_test`) `[read: R1]`: it fails when a call is added, and when one goes and the number is not
lowered, so a new call cannot hide in the room an old one left.

The count today is 57, in 13 files; 38 of them are in `scenes/inventory_actions.py` `[measured: FACTS 2]`. FACTS 2
lists every one by file and line, and the script at its end is the rule the test counts by. What a store module
calls inside itself (`take` calls `find`) is not counted. A finder imported by its bare name (`from engine.inventory
import find`) would not be seen; no file does that today `[read: FC_B1b]`. B1 does not lower the count.

---

## 8. What B1 does not do

- **It moves no handler.** `drop`, `pick_up`, `store` and the rest still call today's finders.
- **It has no comparison tool, and does not list the item box** (section 5; 3.1).
- **It does not end the use of the whole typed line.** When the reader names no thing, a handler still hands the
  line over, and a line's stray words can still name the wrong thing: "I set down the lamp" picks raw griffon down,
  today and under the rule `[measured: FACTS 8]`. The cure is that the reader names the thing, or picks it from the
  list `reach` makes. That needs the model measured, so it is a later build.
- **A worn thing's Ref carries its slot, and nothing uses it yet.**
- **It does not read a loose thing's description.** `objects.find` counts words of a thing's description at a third
  of a name word; the rule reads names only. A thing found today only by its description will not be found.
- **Three plurals are found only as a part of a word:** handaxes, battleaxes, greataxes `[measured: FACTS 4]`. So
  with `whole_words` they are not found.
- **It does not choose how a whole typed line is matched.** Both ways are built and tested (3.1).
- **It does not refuse on a tie.** `inventory.find(unambiguous=True)`, used at five places, answers none when two
  different things tie `[read: FC_B1]`. `resolve` returns the first and names the rest in `also`; a caller that must
  refuse reads `also`. Those five places move in later builds.
- **A name made only of small words would never be found.** None of the 190 is `[measured: FACTS 4]`. A loose thing
  a ruling named "the pick" would be, and `objects.find` has the same limit today.
- **Two finders are not read for this:** `equipment.find` and `ware_asked`. They are counted in the fence, and each is
  read when its kind is moved.

---

## 9. Yours to decide

1. **Is B1 built?** It changes nothing a player sees, so it needs none of the rulings below first.
2. **Before the first handler uses the rule:** each "differs" of section 4, and the comparison tool's list once the
   first move build has made it,
   ruled a fix or a fault. I think eleven of the fourteen here are plain fixes and one ("the leaves") could go either
   way. The other two are what `whole_words` gives up, and they are the next item.
3. **How a whole typed line is matched, when the reader names no thing.** Strictly, a part of a word never names a
   thing, and "I drop my sword" finds no longsword: the player is told they carry no such thing. Loosely, it does,
   and "she leaves it" drops the silverleaf. A wrong act is worse than a refusal, so I lean to strict. But I do not
   know how often the reader names nothing, and that number should decide; the comparison tool can count it from
   kept play.
4. **Two cuts I made after the fresh reader, which you can reverse.** The comparison tool is out of B1 (section 5),
   and the item box is out of `reach` until the `store` kind (3.1). Both make B1 smaller and keep it from editing
   any existing file.
5. **A word rule of this kind, at all.** Your rule is that no word list or pattern decides meaning. `resolve` does not
   decide what the player wants to do; it decides which held thing a name names, as eight functions do today. But it
   is still a word rule, and its use on the whole typed line is the weakest part of it. I would keep it as the one
   place such matching lives, and take the whole-line use away when the reader can name or pick the thing.

---

## 10. How far to trust this

- **The counts and cases are a script's, not mine.** They can be made again by running it in the tree.
- **The rule was run, not only reasoned.** The script holds `stem`, `words` and `resolve` typed out from section 3 and
  runs them beside today's functions. It is a rehearsal outside the tree, not the build: it never touches a save, a
  scene or `reach`.
- **Measuring changed the design six times before the freeze, and four more after the fresh reader.**
  The "-ies" and "-ff" rules, `whole_words`, the one-letter word,
  the title kept out of the name, and stacks kept out of `also` each came from a case the script or the fact check
  showed and my reasoning had missed. One rule I added (for "axe") the script showed to be wrong, and it is out
  `[measured: FACTS 10]`.
  The four after the reader: a small word's other forms, identical gear, the box, and the parameter's name. More such
  cases may exist in real packs, which only the comparison tool will show.
- **`reach` has been read against the code and not run.**
- **The checks are recorded in `CHECKS.md`, beside this file,** so that this text is not edited to record them.
