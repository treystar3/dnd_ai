# 66a. Build plan: an ordinary bit of the place, picked up, is kept

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner's approval.** This is the plan for the small half of
doc 66 (`docs/design/66_things_taken_and_made.md`). The owner said "Yes, draft it".

**Superseded on 2026-12-02 by doc 68** (`68_step1_things_held_one_way.md`), if the owner approves that one. This plan is
kept for its history.

**Nothing is built. Nothing was run. No code was changed.** This session writes documents only. A builder starts only on
your yes, and only after the gates in section 2 are answered.

**Marks.** `[measured]` read by me in the code. `[checker]` found by a helper that read both trees
(`docs/design/66_things_taken_and_made/C_build_survey.md`) or by the goals reviewer who checked this plan. `[mine]` my
judgment.

**This is the second draft.** The project's goals reviewer read the first and found it not ready: an owner's rule left
unanswered, two decisions missing, and files left out. Section 10 says what changed.

---

## 1. Two features, in order

| | Clause | Size |
|---|---|---|
| **c216** | **A thing with no slot cannot be equipped.** | Small. One guard, lines in data. `builder` |
| **c217** | **An ordinary bit of the place that the player picks up is kept,** behind a key that ships off. | Thirteen files. `complex-builder` |

The numbers are the trial branch's; on the main line they would be f869 and f870, if f868 is the work in progress there.

- **Pillars:** 1 (prose and state agree; a world that is real, not a stage set) and 2 (the game is a dungeon master).
- **The class c217 covers:** every pick-up of a thing the game does not hold, where the thing is an ordinary, worthless
  bit of the place: a tuft of fleece, a few pebbles, a stick, a handful of ash. Not one scene. The tests use three
  different places and things, and a second character.
- **Your rulings it rests on:** "catalogued goods must be carried and trifles can be supplied by the place" (review Q34);
  "What is made is real ... never a facade ... The ruling is kept, a no included, so asking again never re-rolls it" (the
  Stage 4 row); "Prose and game state agree" (pillar 1).

**Why c216 is apart.** Today nothing stops a thing with no slot from being "equipped": it is written into a slot that
does not exist, for goods already `[checker: engine/equipment.py 42 to 54]`. A trifle would make that easier to reach. The
guard is its own clause, it changes behaviour for goods, and it needs new lines the player reads. So it goes first, alone.

**What neither covers.** Things a ruling makes landing in the hand; loose things becoming showable; pieces taken with
effort; crude goods; things that carry words; marks. They are in doc 66 and come after, each on its own yes.

---

## 2. Gates: your answers before a builder starts

| | The decision | What I recommend, and why |
|---|---|---|
| G1 | **May "keep nothing" change?** Today's behaviour is tested on purpose: `tools/sim/scenery_test.py` asserts a picked-up rock is "narrated, nothing added to the pack" `[measured]`. Two more tests pin the same `[checker]`. I found no ruling of yours behind it | Yes. It is the cause of the fleece, and it pulls against pillar 1 |
| G2 | **Which tree.** The pick-up rule's body is the same in both `[checker]` | The trial branch, then ported after your review. The main folder has 53 uncommitted files, and this session may not write there. Reserving c216 and c217 writes two notes in the shared git folder, as AGENTS.md asks |
| G3 | **Is this inside doc 42 or outside it?** Doc 42's scope is frozen, and its step 5, "the scene's things", covers nearby ground and waits on your play after step 4. Its rule is that a measured change's keep bar is written in doc 42 before the measure | Outside, on the trial branch, with its bar written here (section 6). If you want it inside doc 42, the bar moves there and the feature waits its turn |
| G4 | **Who builds.** This session is documents only | Lift documents-only for these two features, or hand the plan to another session. Either way `goals-reviewer` reads each diff before a commit |
| G5 | **New words the player will read.** c216: the refusal for equipping a thing that cannot be worn, as three lines in data. c217: one word, the pane's heading and the word in the game's existing "No one here buys ..." line | For c217, "Keepsakes", the data's own word `[measured: data/rules/inventory.yaml 66 to 69]`. c216's lines are written, read blind, revised and read blind again before you read them, as your rule for new lines has it |

---

## 3. c216: a thing with no slot cannot be equipped

| File | Change |
|---|---|
| `engine/equipment.py` | `check` refuses a thing whose base has no slot |
| `data/rules/told.yaml` | Three lines for that refusal, picked by turn as the game's other told lines are `[measured: engine/told.py 12]` |
| `tools/sim/no_slot_c216_test.py` | A good and a raw material cannot be equipped; the worn gear and the pack are as they were; the refusal is one of the three lines; a real piece of gear still equips; the same for a second character |

It moves the data's key, so the recordings and the fight fixtures are re-stamped last (the `rebless` skill).

---

## 4. c217: what changes, in order

Four rows. Each row has its test written first and run narrow (`--only`). The full suite runs once, at row 4.

### Row 1. A trifle is an item with no numbers (no model in this row)

| File | Change |
|---|---|
| `data/world/items.yaml` | One row at the end: `{id: trifle, name: trifle, slot: none, base: 0, price: 0, tags: [trifle]}`. It has the shape of the two no-stats bases already there `[measured: lines 105 to 106]` |
| `engine/inventory.py` | `make_trifle(name, source)` beside `make_good`. `category` returns "trifle" for the tag; today it would fall through to "armor" `[checker]`. `category_word` says the word of G5 |
| `engine/items.py` | `price` returns 0 for a trifle; today it is floored at 1. `summary` says it is a keepsake and where it was picked up; today it would say "trade good" `[checker]` |
| `scenes/shop_actions.py` | `buys()` is false for a trifle. Three roles buy "any" today and would pay 1 copper. Every sale passes through this one function `[checker: lines 167, 174, 456]` |
| `ui/console.py` | The pane gains a group for trifles and shows no value for one. The web page draws whatever groups it is sent, so it needs no change `[checker]` |

Where it came from is kept in the item's existing `source` field, as the place's name. Nothing displays that field
today; its only readers compare it with "your own work" `[checker]`. I do not add a field to the item: a new field would
change every saved item and move every recording, not only the data's key `[mine]`. So this slice keeps a name, not an
id. Doc 66's rule 3 asks for ids; that waits.

Show, give, drop, store, discard and craft need no change for such an item `[checker]`.

### Row 2. The question, and its answer kept

A new model task, asked with no transaction open, as the open ruling's and the trial's relief check are.

| File | Change |
|---|---|
| `llm/contracts.py` | A schema `PickupReading` with one field, `kind`: a closed choice of `trifle`, `worth`, `fixed`, `absent` |
| `scenes/world_prompts.py` | The question's instructions. They carry the judgment the narrator is given today in `SCENERY_PICKUP`: an ordinary worthless bit that would plausibly be here; or something of worth or use (coin, a weapon, gear, food, something someone owns); plus fixed or too big; plus nothing like it here |
| `scenes/inventory_actions.py` | One function that asks it and keeps the answer. The task's name is a literal at the call |
| `data/rules/budget.yaml` | A row under `tasks` (required, about 20 answer tokens) and the name under `asked_outside` |
| `data/rules/audit_log.yaml`, `sampling.yaml`, `guard.yaml` | A reason for the task (the startup check requires one); its temperature; and its name among the tasks whose answer is a reading, not prose |
| `data/rules/inventory.yaml` | How much of the last passage the question is shown, and how many answers a place keeps and for how long |
| `engine/data_check.py` | The new numbers, and the key of row 3, checked at startup |

- **It is not a second reading of the line.** It is shown the thing's name as the reader gave it, the place and its kind,
  and a capped piece of the last passage the acting character was told there. It is never shown the typed line.
- **The answer is kept, a no included,** so asking again does not roll again. It is kept for the place and the thing's
  name, in a store of its own, capped per place and fading by days, both numbers in data. A second character at the same
  place gets the same answer. This is your Stage 4 rule; my first draft had left it out.

### Row 3. The branch, behind the key

| File | Change |
|---|---|
| `data/rules/inventory.yaml` | `keep_trifles: false` |
| `scenes/inventory_actions.py` | `on_pick_up`, last branch only. Key off: as today. Key on: the kept answer, or row 2's question, then act on it |

```
on the last branch, with the key on:
    kind = the kept answer for this place and thing, else the question's answer, which is then kept
    trifle  -> make_trifle(the reader's words for the thing, the place's name); to_pack; narrate "The player picks up X."
    worth, fixed, absent
            -> nothing is made; a "failed" row is written for the acting character;
               the handler tells the narrator it was not taken, and why, and never to show it taken
```

- **The earlier branches do not move.** In order they are: an item on the ground, a coin word, a loose thing lying here,
  one of the game's goods named and not here `[measured: scenes/inventory_actions.py 475 to 498]`.
- A full pack leaves the trifle on the ground with the note the game already prints `[checker]`.
- "Not taken" is a failed step and not a refusal, so the rest of the line goes on, as it does today `[checker]`.
- **If the model call fails after its retries,** the step fails as any step does when a required call fails: nothing is
  kept, nothing is told as taken, and the player reads the game's own line for a step it could not take. A failure is
  never turned into an answer. Test 13 pins what the player sees.
- New code reads the acting character's record by id.

### Row 4. Re-stamp, suite, review, commit

1. The data edits move the data's key. Re-stamp the three recordings and the fight fixtures **last**, by the `rebless`
   skill. No recording holds a pick-up, so only the key should differ `[checker]`. If anything else differs, stop.
2. The full suite: `python tools/run_suite.py -j 4`.
3. `goals-reviewer` on the diff.
4. Commit: `c217: an ordinary bit of the place, picked up, is kept, behind a key (pillars 1, 2)`, with the eight
   checklist lines in the body.

---

## 5. c217's tests, written first

One new file, `tools/sim/kept_trifle_c217_test.py`, in the house style. A test turns the key on the way existing tests
flip a rule: by setting it in the loaded rules `[checker: tools/sim/agreement_topic_c156_test.py 12]`. Key on unless said:

| | It shows |
|---|---|
| 1 | In a wild place, a tuft of fleece picked up is in the acting character's pack, as an item of the trifle base, with the place's name on it |
| 2 | The same for pebbles on a road and for ash at an inn: two cases other than the one that found the fault |
| 3 | The answers worth, fixed and absent each leave the pack as it was, write a failed row for that character, tell the narrator it was not taken, and do not halt the line |
| 4 | After the save is closed and opened again, the trifle is still in the pack |
| 5 | "Show" then reaches it: the request sent for the person's reply holds the trifle's name and where it was picked up |
| 6 | "Give" moves it to the person. "Drop" puts it on the ground, and it can be picked up again by name with no question asked |
| 7 | No one buys it, at any of the three roles that buy anything. It cannot be equipped (c216). Its price is 0 and it is in its own pane group |
| 8 | A full pack leaves it on the ground |
| 9 | A second character in the same campaign picks one up: it is in that character's pack and not the first one's |
| 10 | The question is asked with no transaction open, and its request is byte for byte the same across the restarted attempts of the one operation |
| 11 | The same thing reached for twice at one place asks the model once, a no included; a second character there gets the kept answer; another place asks again; past its days it asks again; the store holds no more than its cap |
| 12 | A coin word and a named good are still refused by the earlier branches |
| 13 | With the model failing, nothing is kept, nothing is told as taken, and the player reads the game's own line for a step it could not take |
| 14 | With the key off, a picked-up rock is narrated and nothing is kept, as today, and no question is asked |

**Tests that must not move,** because the key ships off: `scenery_test`, `objects_592_test`, `pickup_goods_677_test`,
`refused_thing_839_test`, `repair_keeps_843_test`, and on the trial branch every other test that mentions a pick-up (the
survey lists about fifteen it did not open). The builder runs them all with the key off. They change in the feature that
turns the key on.

**Tree-wide tests the builder must run by name,** because c217 adds a model task, data rows and a store `[checker]`:
`prepared_470_test` (the new task must stay out of its list), `owned_state_633_test`, `row_keys_622_test`,
`intent_fields_646_test`, `budget_data_459_test`, `data_check_once_776_test`, `imports_514_test`,
`acting_character_630_test`, `actor_632_test`, `sale_settles_822_test`, and the gear tests that walk the item bases.

---

## 6. The key, and the bar for turning it on

With the key off c217 changes nothing a player sees. It is turned on by a later, small feature, after a measure. That
feature also rewrites the old tests and removes the narrator's old instruction.

**The measure.** Named things, each with its place and the sentence that named it, asked of the real model through the
game's own question. It needs a GPU window from you and a short tool; it can ride in the reader bench's window.

- The cases, their labels and this bar are committed before the window.
- Half the cases come from the records, half from a session that has not seen doc 66. Two readers label them blind.
  Where they disagree the case is set aside and reported apart.
- At least 40 agreed trifles and at least 40 agreed non-trifles.

| | Bar |
|---|---|
| A trifle answered as worth, fixed or absent (an honest line not honoured) | no more than 4 of 40 |
| Coin, gear or a thing someone owns answered as a trifle | no more than 2 of 40 |
| The same answer on a second seed | at least 9 in 10 |
| The question's median time on your card | no more than 0.6 s |
| **The control, key off:** the same trifles through today's path, with a blind reader counting passages that show a taking | Reported beside the first row. It is today's fault rate, and the number the key has to beat |
| **Live, key on:** passages that show a taking after a "not taken" | none, in at least 10 such turns |

If it passes, the key is turned on. If it fails, the key stays off and the report says which answers it confused.

Shipping it on without the measure would need an exception from you. I do not recommend one.

---

## 7. What it costs

- **Model time:** one short call, only when a pick-up finds nothing the game holds, names no good and no coin, and has no
  kept answer. About 0.4 s on your card and about 1 s on a 3060 `[mine, from doc 65's basis; not measured]`.
- **Build:** c216 is one small build. c217 is thirteen files and one new test; I expect one builder session and one
  review for each `[mine]`.
- **Risk to what works:** c217 changes nothing with the key off. c216 changes one thing: a good can no longer be
  "equipped" into a slot that does not exist.

---

## 8. What could go wrong

1. **The question confuses a trifle with a thing of worth.** That is what the bar measures. Until then the key is off.
2. **"I pick up a stone and throw it."** With the key on, the stone is kept as a trifle, and the throw's ruling may make
   a second stone as a loose thing: the ruling is shown the pack as a line of text, but it does not count a pack item as
   already there `[checker: engine/act.py]`. I leave this as a known wart and say so in the test. Mending it is part of
   "one way of holding", a later feature.
3. **The kept answer is found by the thing's name.** "A tuft of fleece" and "fleece tuft" are asked apart. The open
   ruling's kept answers have the same limit today.
4. **The trifle keeps a name, not an id, for where it came from.** Enough for a person to be told; not enough for a rule
   to check.
5. **Each trifle takes one of the pack's 20 slots,** and they do not stack. I have not added the allowance of 8 that
   doc 66 proposes; that is its question 2, still yours.
6. **A dropped trifle is gone after 3 days,** as any dropped item is `[checker: data/rules/inventory.yaml]`.
7. **The main line's data key may already be stale,** from its uncommitted data edits `[checker]`. One more reason for
   G2's answer, and a thing to check before any port.

---

## 9. After these two

In the order I would take them, each on its own yes: the measure and the key (section 6); a thing a ruling makes landing
in the hand, and loose things joining the pack (doc 66's rule 1 in full); then the judging half of doc 66, only after it
has been measured.

---

## 10. How this plan was checked

- **A survey of both trees** before the first draft: what an item with no numbers touches, how a model question is
  asked from a rule, which tests pin today's behaviour (`C_build_survey.md`).
- **The goals reviewer** read the first draft against GOALS.md and the code. Verdict: ready only once corrected. What
  changed because of it:
  - The answer is now kept, a no included (row 2). The first draft asked every time, against your Stage 4 rule.
  - The question is no longer shown the typed line, so it is not a second reading of it.
  - The equip guard is its own feature, c216. In the first draft it sat inside this one and changed behaviour with the
    key off, while the plan said nothing changed.
  - A new gate, G3, on doc 42's frozen scope; and G5 now follows your rule that new lines are read blind twice first.
  - Files that were missing: the startup check, the sampling row, the caps in data. The count is thirteen, not eleven.
  - A model failure now has a defined end and a test (13).
  - The bar gained minimum counts, a rule for disagreement, a control, a time bar and a live check.
  - The order of the pick-up rule's branches is corrected.
- **This second draft has not been reviewed again.** The reviewer checked seven of its code facts and found them true;
  those are marked `[checker]` above.
