# Survey for the reader bench (plan step T0)

**Written by Claude Code (Fable 5.2) on 2026-12-02**, after the owner approved the plan ("Approve, run survey"). Branch
`codex/trial-62`, read at `df085fa`.

**How it was done.** Two Sonnet readers read the code, each with its own list of questions, and wrote what they found with
a file and line for every claim. **Nothing was run**: no test, no game, no model. I then read the code myself for every
finding that changes the plan.

**Marks.** `[checked]` I read the lines myself. `[reader]` it stands on a reader's citation that I did not open.
`[mine]` my judgment.

---

## 1. One thing I told you that was wrong

I told you that things lying on the ground are not in the reader's lists at all, and that today's reader is never shown the
roadside sword. **That is wrong.** I had read the first fifty lines of the reader's function and stopped before the line that
adds them.

What is true `[checked: scenes/world.py 4872, engine/objects.py 158-180]`:

- Things lying here **are** sent to the reader, under "ON THE GROUND HERE". They are never cut.
- They are sent as plain text with **no id**. The reader can only answer with a name, and the game matches the name afterwards.
- A thing that the place's own description already tells is **left out** of that list.
- Things carried in the hand that are objects (not pack items), roads out by their own id, and situations are **not** sent to
  the reader. They are only in the ruling's list `[reader: engine/targets.py 66-123]`.

So the gap between the two lists is real, but it is narrower than I said: for things on the ground it is a gap of **ids**, not
of being shown.

---

## 2. The six open points of the plan (its section 10)

| | Point | Answer | How known |
|---|---|---|---|
| 1 | Can a tool open a start and call the reader with the model call caught? | **Yes.** Tests already do it. The catch has to sit at `scenes.world.generate`, because the reader imports that function by name. No turn has to be open; the acting character has to be bound | `[checked: tools/sim/interpreter_context_c160_test.py 20-30, scenes/world.py 78]` |
| 2 | Are the three functions the only cuts? | **Yes, for the scene's lists.** All three are called in a way a stand-in from outside can replace. Two small cuts sit elsewhere: quarry labels (at most 8) and the history shown (3 turns) | `[checked: engine/candidates.py 55-126]`, the two small ones `[reader]` |
| 3 | Which scenes can be made without a real model? | Town street, stall and wild place can be made with the **stand-in** model and a few hand steps. The road stop exists. **A fight is out**: its lines never reach this reader | fight `[checked: scenes/combat_scene.py 658]`, the rest `[reader]` |
| 4 | Does the gateway take another prompt and schema under `interpret_action`, with no data edit? | **Yes.** Fourteen other readers already do. A list of codes becomes one rule of the grammar; the project's converter has no size limit. What the **server** costs on 200 or more codes cannot be read | `[reader: llm/gateway.py, llm/gbnf.py, llm/llama.py 90-112]` |
| 5 | Can a fixed seed be sent outside a turn? | None is sent by default. A tool can send one through a layer over the backend, with no game edit | default `[checked: llm/gateway.py 82-90]`, the layer `[reader: llm/backend.py 403-419]` |
| 6 | What does the screen show of a scene without the narrator? | Panes for places, map, shop, inventory, gear, board and stash, and the status strip. **No pane lists the people here or the things on the ground**: those are only in the narrator's prose | `[reader: ui/gui/web/app.js, scenes/world.py 4700-4781]` |

---

## 3. What else was found

### 3.1 What today's reader is shown

| What | Sent to the reader? | An id in its line? |
|---|---|---|
| People here | yes, never cut | yes |
| People met who are elsewhere | at most 8: those the words name, then up to 3 by meaning | yes |
| Places | at most 32: this town, the ways out, any the words name, then a few by meaning | yes |
| Parts of this place | yes, by name only; none on a road or in a dungeon | yes |
| Wares | whole or not at all | wares yes, gear stock no |
| Abilities | whole or not at all | yes |
| Pack, stash, recipes | whole or not at all | **no** |
| Who buys what | whole or not at all | yes |
| Things on the ground | yes, never cut | **no** |
| Key items, the board, contracts held | yes | key items no |
| Objects carried in the hand | **no** | |
| Roads out, as roads | **no**; only as neighbouring places | |
| Situations and their parts | **no**; only a road stop's need, as a block of text | |

`[checked: scenes/world.py 4814-4876, engine/candidates.py 55-126]`; the last three rows `[reader]`.

**"Whole or not at all"** `[checked: engine/candidates.py 116-126, data/rules/interpret.yaml 12-22]`: a catalogue goes in
whole when it has 4 entries or fewer, or the line is about that kind of thing by meaning (a score of 0.45 against one
sentence), or the line shares a word of four letters or more with an entry. Otherwise the reader gets none of it and a line
saying it was left out. So the cut never drops one ware: it withholds the pack, or the wares, as a whole.

### 3.2 The cut depends on a second model

The cut is made **by meaning when the embedder is running and by shared words when it is not**
`[checked: engine/relevance.py 28-43]`. The embedder is its own small server, on the card by default
`[checked: data/runtime/server.yaml 65-70]`. A tool that attaches to the running game gets the embedder with it
`[checked: llm/runtime.py 502-530]`.

This matters twice. Arm A is only "as shipped" with the embedder up. And the count of what the cut hides, which I said needed
no card, would measure the wrong cut without it.

### 3.3 The whole list was tried before

The file that makes the cut says why it exists `[checked: engine/candidates.py 1-6]`: the reader "used to be handed every
place in the world (190), everyone the player had ever met, every ware, recipe and ability: 5,400 tokens a turn", and that
was "a long list for a small model to pick one id out of".

So the project has already had the whole list and moved away from it. I did not say this in doc 65 and should have. I found no
measurement beside that comment. Two things differ now: the old reader answered in free text, not with codes the grammar
holds it to; and the model was not this one. But it is the project's own earlier judgment, and it points against my
recommendation. The bench's arm B is that old state brought back, so the bench tests that judgment directly.

### 3.4 The request path

- **Retries.** The game gives the reader up to three tries, each warmer: 0.2, then 0.35, then 0.5
  `[checked: data/rules/sampling.yaml 25]`, the rest `[reader: llm/sampling.py 56-58]`.
- **The answer cap** is 3,200 tokens `[checked: data/rules/interpret.yaml 4]`.
- **A second read.** One line can cause a second call inside the reader, when the first answer repeats the last choice or
  copies earlier words `[reader: scenes/world.py 4963-4998]`.
- **The slot.** The reader has server slot 0 to itself, so its system prompt stays read between turns
  `[checked: data/runtime/server.yaml 80-84]`. A bench that mixes two system prompts line by line would lose that.
- **Field names.** The gateway mends dashes in answer fields named `text`, `line`, `title`, `speech` and eight others
  `[checked: data/rules/hygiene.yaml 10]`. A new answer shape must avoid those names.
- **Cost per call** is on record from the server itself: tokens read, tokens from the cache, tokens written, milliseconds
  `[reader: llm/llama.py 313-324]`.
- **The owner's saves.** The test library keeps a script away from the real saves and logs **only if its name ends in
  `_test.py`**. A tool must name its own folders before it loads any game code `[checked: simlib.py 15-39]`. The trial's
  tools do this `[reader: tools/relief_game_check.py 406-410]`.

### 3.5 Making scenes

- The trial's "prepare" step does not run without a model. It runs with the **stand-in** model `[reader]`.
- The stand-in writes every resident as a role and a number, described as "A person." `[reader: simlib.py 163-170]`. Those
  words go into the reader's request and would go into any page made for the line writer.
- A recorded session cannot be stopped part way and handed over; a replay runs the whole recording and closes
  `[reader: tools/rerun.py 367-557]`.
- Running the reader on a start can lay out a seller's shelf and save it `[reader: scenes/inventory_actions.py 1342-1348]`.
  A tool must work on a copy.

### 3.6 Sizes on record

- For this branch's reader there is no record in tokens. The trial recorded its requests at the road stop as 12,720 to 16,647
  characters `[reader: docs/measure/62_trial/c1-turns.json]`.
- An older record, from code about 130 features back and other cards: 2,481 reader calls, median 3,969 tokens read, 74.8% of
  them from the cache, median 0.81 s `[reader: docs/design/32_code_audit/tables/logs_fields.md 25]`. Doc 65 said no such
  record existed; it does, though it is old.
- Each slot holds 16,384 tokens `[checked]`. A whole list of 300 entries is about 4,500 tokens `[mine]`, so it fits.

### 3.7 Kinds

41 kinds. The block of kinds in the reader's prompt comes from one function, `engine.actions.prompt_block()`, and the prompt
itself is in code, not in a data file `[checked: scenes/world_prompts.py 9-22]`. A tool can call both; nothing is copied.
The shipped prompt is about 12,000 characters and asks for much more than a kind and a thing: a summary, speech, counts,
checks `[reader]`.

---

## 4. What this changes in the plan

1. **The fight is out.** Four scenes, not five. Not covered, and said so: a fight, a creature in view (another prompt and
   answer shape), a dungeon, a long-played save.
2. **Thirty lines a scene**, not 24, to keep 120 lines.
3. **"The whole list" is defined**: the reader's lists with the cut off, which means every place in the world (about 190),
   plus what only the ruling's list holds. Every scene's whole list will pass 200 entries. That settles my worry that no list
   would be long. It also makes the whole list longer than "what is in reach", so arm C on the whole list is a harder test
   than the offer list needs.
4. **Arm A and the count need the embedder.** Both move into the window.
5. **Arm C does a narrower job than arm A.** It gives words, a kind and codes. The shipped reader also writes a summary,
   speech, counts and checks. So "kind alone" does not compare like with like, and bar B2 says less than I claimed.
6. **Tries and seeds.** All arms get the game's own three tries; the first try and the last are both reported. A fixed seed
   is sent, and the two repeats use two other seeds.
7. **The tools' safety rules** are now written: own folders for saves and logs before any game code loads; work on a copy of
   each start; catch the call at the right name.
8. **A new choice about scenes**, below.

---

## 5. Still not settled, and what settles each

| | Not settled | What settles it |
|---|---|---|
| 1 | What the server costs on a grammar of 200 to 300 codes | The first call of the window |
| 2 | Whether a start opened again from its file shows its people before the opening is run | One test with the stand-in |
| 3 | Whether a thing set on the ground by hand reaches the reader's ground list, or only the place's description | One test with the stand-in |
| 4 | Whether a tool can have a new place peopled and narrated by the real model | A rehearsal with the stand-in, then the first minutes of a window |
| 5 | Whether any chosen scene holds an object that sends the line to another reader first | A check when each start is opened |
| 6 | How often the cut by meaning and the cut by shared words differ | The count, in the window |

---

## 6. One new decision for you

**Should the scenes be peopled and narrated by the real model, in a short first window?**

- **Yes (what I would do).** A first window of about 15 minutes. The tool makes the town street, the stall and the wild
  place with the game's own code and the real model, so the people have real names and descriptions and each scene has a real
  opening page. The line writer then sees what a player sees. The lines and labels are written after it, and the run is a
  second window. This removes two weaknesses at once: filler people in every request, and a made-up page for the writer.
- **No.** One window. People are the stand-in's ("A person."), and the writer's page is put together from the engine's
  lists, which also tells the writer who is here and what lies on the ground, though no pane shows a player that.

The cost of yes is one more window and one more thing that can go wrong in it (point 4 above).
