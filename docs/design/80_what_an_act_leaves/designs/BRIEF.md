# Design brief: honoring and remembering any unanticipated player action

Written 2026-12-22 by the main session (claude fable 5.2) for the design phase. Everything here is drawn from the survey of this
day (reports in `docs/design/80_what_an_act_leaves/survey/*.md`, each fact there with file:line) and from live runs on the
real model made today. Read the reports named for the parts you design; do not trust this page over the code.

## 1. The goal, in the owner's words

- "The hardest part of developing meravia has been implementing an architecture that can handle unintended inputs from players and
  have the game honor and remember it."
- Solved means: "a system that can take in any unanticipated action by a player and the game can handle it reliably. Solving this
  problem outright is the goal but will likely need more than one session."
- The owner has granted creative freedom for this work, including going back on any earlier decision where that benefits the
  project. A reversal must be named, with its evidence.
- GOALS.md pillar 2: "If the Dungeon master hears a player narrate something and it makes sense, they react and therefore so does
  the game." "Impossible actions are refused, and never granted and then forgotten." Doc 72: "It shouldn't be that anything is
  possible but that the game responds and feels alive." "No regex or word list decides meaning."

Definitions. UNINTENDED INPUT: a typed line asking for something the engine has no purpose-built handler, kind or data row for.
HONOR: understood, ruled like a dungeon master, real state committed, prose and state agree, never a parser line. REMEMBER: what
was done persists as engine state that later turns, other characters, people of the world, the narrator and a save and load all
see and are bound by, inside stores with caps.

## 2. What the game does today (ground truth, HEAD 51223b4)

1. One path: the reader (`interpret_action`, 41 kinds) calls it `other`; `on_other` hands it to `engine/act.py act()`; one model
   call (`act_ruling`, a per-scene grammar) returns sense yes/cost/no, needs (at most two things the world must hold), and
   changes from a closed list of 30 words on 8 kinds of target (`data/rules/changes.yaml`). The engine validates, rolls, writes.
2. A sensible act that fits none of the 30 words ends as one fixed line: "Your action could not be settled. Nothing was spent or
   moved." Seven of eight canonical lines end there (staff through door handles, purse under a floorboard, initials carved,
   candles snuffed, rope across an alley, a dog adopted, a claim told as a deed). The refusal is then kept by the reuse rule.
3. Two word-list filters added by a trial (c201) run for every player: a verb grammar decides whether a ruling may change a loose
   thing ("hide" passes, "slip" is refused), and a second decides which changeless acts count as done. A third trial change (c181)
   took away the place effects an act used to leave. The owner ruled the verb list retired as the judge of meaning (2026-12-03);
   it is still live.
4. The ruling's own free text of the result (`works`) is written by the model on every yes and thrown away: not stored, not sent
   to the narrator. The narrator is told a state word ("The double doors is barred now."), never the deed.
5. Nothing the character wears, packs or keeps (gear, goods, coin) can be named by an act: those have no code in the act's list.
6. 190 of 191 authored places have no parts. Doors, tables, floorboards and candles do not exist for the engine in a town.
7. What persists from an act: a part's state (10 words; only 4 bind, and only a walk to that very part), a loose thing's state
   (`hidden` has a writer and no reader: the thing becomes unreachable), a person's mood or trust, a contentless belief row. The
   content (what was carved, believed, promised, named) is kept nowhere. Nobody present remembers an improvised act: the `Acted`
   deed carries no witnesses and no memory row.
8. The only open store is a place's marks: 12 strings, shown to the narrator only, written from the READER's free text even when
   the step was refused (a refused "drop a rope" left "A coil of rope lies by the fountain" for good).
9. The reader's `other` carries nothing structured (a paraphrase `summary`, optional `checks`, `mark`); a `checks` entry rolls
   a check and narrates WITHOUT reaching the ruling; 14 intercepts run before the model and 23 word-pattern plan repairs after it
   (one turns "I hide my purse behind the shrine" into a prayer); an `other` step always raises a two-call audit. An improvised
   line is five required model calls (reader, audit meaning, audit compare, ruling, narrator), six when the audit rereads.
10. Seven unlike records hold things (part, loose thing, pack item, ground item, key item, hidden story object, a person's
    possessions); nothing converts between most of them. There is a generic entity registry (`engine/entities.py`, table
    `entities`: ref, kind, state checked against a lifecycle in data, place, owner, links, data, history of 12, an unused `tags`
    field) that already holds parts, loose things, obligations, offers, captives, hires.
11. The memory machinery exists and works for purpose-built deeds: witnesses, first-hand rows per person with caps, the town's
    "lately", news and rumour with travel delay. An improvised act feeds none of it. Claims (what a person was told) are words
    no rule may read (a fence test). A person's prompt shows the last 12 memory rows by recency, not by relevance.

## 3. What has been measured about the model (Gemma 4 12B, grammar-constrained, thinking off)

- The ruling's verdict is right on about 95 of 99 corpus lines; 49 of 50 today on this checkout (live, RTX 4090).
- Under a grammar the model does not think; required fields are emitted first, in schema order. A free-text field placed first is
  the only "thinking" available inside one call. A per-scene grammar (enums of the real codes) made 198 of 198 rulings valid.
- "Choosing among offers the engine built works. Demanding that the model reproduce the player's words in a strict structure does
  not" (0 of 24, 0 of 109 live for two strict-span front doors). Every second reader or veto put in front of the ordinary path
  lost more honest actions than it saved. A checker with the same weights as the writer makes the same mistakes.
- A narrow yes/no question is cheap (0.4 s) and good on clear lines (2% wrong each way), poor on underspecified ones.
- A short block of true facts placed just before the typed line cut contradicting replies from 29% to 17% and 43% to 11%.
- Reading: 86% of the corpus with the engine's repairs; kind `other` 14 of 20; real long lines 35% by a blind key. A perfect
  reader does not fix it: owner-checked correct readings still harmed the player in 135 of 648 replays (the game's own reader:
  168), because "the action format loses a structured detail on 193 of 263 steps".
- Budget: 60 s of model time for the longest turn on the minimum card; priced today on the owner's RTX 4070 Ti Super, where an
  improvised act's turn is 8.8 s median, 13.2 s p95 and headroom is 41 to 47 s. On the 3060 estimate: 20 s and 30 s, headroom 14
  to 35 s; 100 answer tokens cost about 3.2 s there and 1,000 uncached prompt tokens about 1.3 s.
- The owner, at trial 62's gate: "A player gaming the system is fine we can only plan for people authentically playing the game";
  the timing line "can be loosened if it means making the game more fun overall"; an added narrow model call no longer blocks.

### Today's live bench (2026-12-22, this session, the real model through the game's own gateway and grammar)

A first-draft extension of the act ruling was asked on 40 lines in a staged inn (script and results:
`session-scratch/bench/results/bench_leaves.py`, `out_v0.jsonl`). The request added the character's own things
by code and the standing facts by code just before the typed line; the answer gained a first field `reads`, and `leaves` (each:
on a target code or "here", what as one plain sentence, with = the character's things that stay there, blocks, secret, called)
and `ends` (codes of standing facts the act undoes) in place of `changes`. Results, first try, no tuning:

- verdict right 38 of 38 (the shipped request on the same lines: 22 of 24); median 2.0 s a ruling on a 4090;
- left something when it should 13 of 13; on the right target 12 of 12; the character's thing left there 5 of 5;
  blocks right 9 of 9, the slide (blocks) and the lean beside the doors (does not block) told apart; content kept 3 of 3;
- ended the right standing fact 7 of 7; left facts standing 8 of 9; left nothing when nothing lasts 12 of 15.
- Faults seen: a tool used and kept (a knife to carve) listed as left behind (5 of 8); a question ("Could I bar the doors?")
  ruled as done; trivial traces recorded twice ("a smudge on the beam"); `works` written as the bare word "yes" 3 times; the
  optional tail (why, stakes, uses) never written; a still-standing fact re-listed once; "step over the rope" ended the rope.

So the model can say what an act leaves and what it ends, in one call, at today's cost. The faults are of instruction and
schema shape (required order, three variants, minimum lengths, a field for doing/asking), to be iterated on the bench.

## 4. What every earlier attempt taught (survey: gm.md, history.md, plan72.md)

1. Typed effects per family are a treadmill: "players out-invent the list" (markers, lodging repairs, registered openings,
   shared support, physical placement, each its own switch, all off). The plan in force (doc 72) covers one shape through its
   stage 4b ("a thing the character has, put at a named part, optionally keeping one of two states"), needs months at the
   observed pace, and its stage 6 for the general fact is one line with no design.
2. Strict front doors fail live: exact word spans, full typed accounts of the line (0 of 24, 0 of 109).
3. Vetoes and second opinions in front of the ordinary path lose honest actions. The one check that never cost an honest action
   reads what was actually written (the write check, c182).
4. "A consequence stored where a later rule reads it works and survives" (a gift in the recipient's pack). "A flag such as
   `mended` does not carry what you can now do with it into the next ordinary use."
5. Trial 62: "The store was never the weak point. The weak point is who judges that this attempt acts on this fact." The wide
   ruling did not judge a stated method when a rewarded condition was offered (it paid 163 coins for a pillow under a pinned
   man's head).
6. Paper scores did not predict play (designs scored 91 to 98 by AI panels completed 0 of 24). Measure live, early, through the
   gateway.
7. A layer with no caller changes nothing: doc 72's B1 to B4 (`holding.reach/resolve/bind/move`, `results.result`) are on main
   and no handler calls them.
8. Unchecked free text becomes false facts (the reader's `mark` on a refused step). A fact must come from a ruling that stood.
9. Doc 72's most reusable idea: a lasting fact is not written as true, it is worked out from where its support really is (the
   bar stands while the staff is there).

## 5. Hard constraints

- The engine decides every number and change of state; the model names, describes and speaks; what it writes is checked.
- Local model only (Gemma 4 12B class), minimum cards RTX 3060 12 GB and RX 7600 XT 16 GB, 60 s for the longest turn.
- No regex or word list decides meaning. Infrastructure over patches: a fix names the class it covers.
- A new model call goes before its transaction, never inside (f470); every store has a cap; nothing grows without bound.
- Several players: every function takes the acting character's id; what is saved says whose it is; what someone knows is kept by
  character id (doc 45 section 2). A fact about a thing or place lives on that thing or place, not in one player's record.
- Tests in tools/sim; the full suite passes before a push; goldens (data/replay/sessions) replay: any edit under data/ moves the
  data key, a changed request parts a recording at that call. Never re-record to make a test pass.
- No dash character in story text; no length limits on narrator or speakers; every new line a player reads is the owner's to read.
- Two rules pull against each other and the design must say which it follows and why: CLAUDE.md "an experiment goes behind a
  switch on main" and doc 72's D30 "new work replaces its predecessor; nothing is built as a second path behind a setting".

## 6. Seams the survey found (least rewriting)

- The ruling's contract, grammar, chain and writers: `llm/contracts.py ActRuling`, `engine/act.py shape/_chain/apply/resolve`,
  `data/rules/changes.yaml`. The gate that makes a changeless act "unsettled": `act.py:1157-1168, 1240-1241`.
- The one list of what an act can name: `engine/targets.py targets_for` (codes p/f/o/r/s, a state signature the reuse rule reads).
- The entity registry as the home of a new kind of lasting record (one lifecycle row, `entities.begin`).
- The one reader of "what holds here": `engine/features.py obstruction/open_now` and its five callers.
- Who remembers: `Deed.witnesses`, `Reactions.memories`, `data/rules/reactions.yaml` (`acted` has no memory row).
- What the narrator is told: `act.py:1255-1296`, `engine/ledger.py`, `engine/results.py result` (the declared result, B2).
- The mover and item resolver: `engine/holding.py reach/resolve/bind/move` (B1 to B4), `data/rules/moves.yaml`.
- The reuse rule's key: `act.py ruled_key/_scene_key`.
- The operation and write observer: `scenes/world.py:1838-1917`, `storage/material_writes.py`.

## 7. The acceptance cases

`docs/design/80_what_an_act_leaves/survey/acceptance_candidates.yaml`: 101 cases in nine classes (fixture state, thing
custody, agreement, claim or information, creature or person, a request of the world, the impossible, a fight, several steps or
a condition), each with setup, line, what honoring means in state, a later probe and what the probe must show.
