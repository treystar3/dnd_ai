# 39. One reader: the line is read once, for its meaning, and every subsystem acts on the reading

The plan for the owner's decision of 2026-11-22: "Changing this system to a reader that interprets meaning is something I think we
should do regardless of how the second hour of the session goes", and, on the first draft: "This should be an all encompassing
system that can call sub systems like the coin exchange if necessary." It builds docs/design/26_approach_review.md section 5.1,
which the owner on 2026-11-17 decided would be built behind a switch in data and kept only if the measure improves, the live pass
rate of the reading corpus taken first. Pillar 2 (the game is a dungeon master: it understands what was meant, whatever the
subject) and pillar 1. Written against play/faults at 1d7cab9. **Approved:** the owner on 2026-11-22, "Yes add with those
revisions": the recommended answer to each question below, and the four revisions proposed the same day.

## What there is now

The game already has the shape of a front door that calls subsystems:
- **engine/actions.py declares every kind of action** the reading may produce, about 40 (talk, buy, sell, give, move, attack, wait,
  use, search, other, ...). Each is a subsystem with its handler on the scene (`on_<kind>`), its time, whether it is aimed at someone,
  and `fills`: the fields of the reading it is told to fill.
- **The interpreter reads a line once** into a plan of up to three steps, each a kind and its fields (llm/contracts.py ActionIntent),
  and the scene dispatches each step to its handler. An improvised act goes on to the act ruling (engine/act.py), itself a
  structured reading of what the act does.

What breaks it:
1. **The fields are free text.** `target`, `ware`, `destination`, `item`, `ability` may be any string: the model can name a place,
   a person or a ware that is not there.
2. **One flat answer for every kind.** A subsystem's own meaning has no place to go: what coin handed over is for, where a blow is
   aimed, what a song is meant to do, which way out of a room.
3. **Handlers read the words again.** 291 places in 51 files search the typed line by pattern for what the reading did not give
   (tools/sim/line_patterns_648_test.py counts them and holds that the count only falls). They fail where no one predicted: "bow to
   the room" bought a room.
4. **Word lists decide before the model reads.** `verbs` and `words` in the catalog, and thirteen intercepts in front of the
   interpreter, take or flag a line by the words in it.

## What it becomes

**The catalog is the front door, and each subsystem declares what it needs to understand.**
- **Each kind declares its slots:** what it needs from a line, each slot typed (an id, a count, a choice, words), and where its
  candidates come from: the people here, the wares here, the ways out, the pack, the abilities, the foes and their parts, the
  contracts held. A subsystem that needs a finer reading declares it as slots of its own: the coin exchange (what the coin is for: a
  ware and how many, a fee, a favour, a gift), a blow (its aim), a performance (its purpose), a move (which way).
- **The reader's grammar is built, for each line, from the kinds available here and their candidates.** The model can only choose a
  kind this place offers, and only an id the engine offered for each slot; what the player named that is not offered goes in a field
  of its own, in the player's words. A kind with nothing to act on here is not offered at all.
- **Each step says which words of the line it stands for.** A step that stands for no words is dropped as invention; a clause no
  step covers is said back to the player. This replaces the audit's extra model calls and the `verbs` lists.
- **The dispatcher calls the subsystem with the filled slots,** never the text. A handler that needs more declares another slot; it
  never reads the line. The pattern count falls to zero, a subsystem at a time.
- **Special states are offered, not matched.** A yielded foe, the mentor's step, a camp: the engine tests the state and offers the
  kind as a candidate to the reader, rather than an intercept matching words before the model.
- **A subsystem may hand on to another.** "Give" with coin calls the coin exchange; "other" calls the act ruling, which is already
  a structured reading of its own; a fight's round is the same front door with a fight's kinds and candidates.

The small embedding model already running may settle a closed choice by meaning when a slot is left empty, but the reading is the
reader. No second generating model: a 3060 has no room for one.

## How it is built and kept

- **Step 0, the baseline:** the reading corpus (data/replay/interp_cases.yaml, 252 cases, tools/interp_eval.py) on the live model,
  pass rate by kind, as the owner decided on 2026-11-17, with the blind plays' misreads of 2026-11-22 added to it first.
- **The framework, behind a switch in data, off as shipped:** slot declarations in the catalog for every kind (today's `fills`
  grown), the per-line grammar from the kinds and candidates offered here, the words each step stands for, and the dispatcher passing
  slots. Off, the old path exactly. Measured on the corpus, live, off against on, before the switch goes on.
- **Then the subsystems, in groups,** each moving its handlers onto slots alone and lowering the pattern count: people (talk, ask,
  persuade, the mentor); trade (buy, sell, give, the coin exchange); movement and travel (the ways out, the roads, the rooms); things
  (use, take, equip, the pack); the world's acts (search, gather, rest, other and the act ruling); fights (the round, aims, parts).
  Each group is measured the same way and re-blesses the goldens whose requests change, every change explained.
- **Intercepts become offered kinds** as their group moves; the `verbs` and `words` lists go when the coverage check stands.
- **Misreads found in play become cases of the corpus,** never a repair of their own (the owner, 2026-11-17).

## A measured arm: the model as dungeon master, bounded, for the hard lines

The owner on 2026-11-22: "Yes add that to the plan". The model, given the subsystems as tools (the catalog's kinds, each with the
slots it declares and the candidates offered here), chooses which to call, sees what came of it, and may call again before the
narration is written from the results alone. Not the main path on the minimum card: each round is another call on the one wait every
line has, and a 12B model's weakest skill is calling a tool rather than telling an outcome it did not call for, which is the failure
the blind plays met most. As an arm for the lines that need it:
- **Bounded:** at most two rounds of calls; only the tools offered here; every call checked by the engine as a ruling is.
- **Only for lines that need it:** a plan of several steps that depend on each other ("if the door is locked, I pick it"; pay the
  child, then slip in the back), chosen by the reader. Everything else takes the one-pass reader.
- **Narration from results alone:** what the tools returned is what the passage tells.

The catalog's slot declarations are what tool definitions are, so building the one reader builds this arm's tools.

The owner on 2026-11-22: "I like the idea of the complex tasks being what the dm style model is for", and "Let's leave it out for
now" of the prototype below: it waits until the owner asks for it.

**The prototype measure, before any of it is built into the game:** a tool of its own (no game code changed) runs the reading corpus
through a tool-calling arm on the live model beside today's reader, and a dozen plan cases (several steps, each depending on the last,
the tools' results scripted) through one round and two. It reports reading accuracy by kind, outcomes told without a call, and seconds
per line on the owner's card, scaled to the 3060 (data/measured/card_profile.yaml). If the arm reads far better and the 3060 time
holds, the direction is put to the owner again.

## Revisions proposed on 2026-11-22, for the owner's word

1. The narrator's side (docs/design/09 B1, the engine writes what happened; a stronger output gate) runs beside this work, since the
   blind plays' worst problem was outcomes the engine never made.
2. The kinds offered to a line are narrowed by meaning first (the embedding model, nearly free); a two-step reading (which kinds and
   words, then each kind's slots) is measured as an arm.
3. This and docs/design/02's one ruling are one layer: the front door picks the subsystem, and an open act goes to the ruling.
4. A reader trained on the game's own lines (tools/lora_*) once the corpus has grown.

## Risks

- **The model reads badly too.** It made "fifteen copper" a count of 15. Offered ids, typed slots and closed choices narrow what it
  can get wrong, and the corpus counts what it still gets wrong. The approach review was plain: "I cannot promise it reads better."
  The measure decides each step.
- **A larger answer is a slower turn.** Slots add tokens to the one call every line waits on; the grammar is built only from the
  kinds offered here, which keeps it small. Priced at each step.
- **It is a large rework.** Every handler moves, in groups, over many features. The switch keeps the old path whole until each group
  has measured well.

## Questions for the owner

1. **The framework first** (slots in the catalog, the grammar from what is offered here, the words each step stands for, slots to
   the handlers), then the subsystems in groups (people, trade with the coin exchange, movement, things, the world's acts, fights)?
   Recommended: yes.
2. **The bar for keeping each step:** the live pass rate improves overall and no kind of line falls by more than two cases?
   Recommended: yes.
3. **The measure on your card,** at a time you name? Recommended: yes.
4. **Before or after the rest of the one-purse slices (f804 to f806)?** Recommended: finish f804 and f805 first (mechanical, no card
   needed), then this.
