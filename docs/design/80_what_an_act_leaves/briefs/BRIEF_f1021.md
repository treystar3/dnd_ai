# Brief: f1021, what a talk leaves (a person's reply says what the exchange leaves; one standing fact for one thing)

ONE feature in YOUR OWN WORKTREE, left UNCOMMITTED. FIRST: `git status` (clean; `git checkout -- .` if old work is still in the
tree), then `git reset --hard integ-leaves`; `git log --oneline -1` must show the commit the main session names. Follow the
`feature` skill; do not commit, push, run the whole suite or re-stamp the recordings. The owner gave this session freedom to
build without the plan-approval stop. A FULL SUITE RUNS ON THIS MACHINE for the next 45 minutes: until the main session says
it is done, run tests ONE AT A TIME (no `-j` above 1) and only the ones you need.

## Why, and what is measured
Most unanticipated inputs that are SPEECH never reach the act's ruling, rightly: "I promise the smith ten ore by week's end",
"I am the king's tax collector", "Can you wake me at first light?" are talk. Today a reply leaves a memory row at best, and
its promise field is asked by a list of eighteen phrases. A bench on the real model (read
`docs/design/80_what_an_act_leaves/bench/talk/TALK_BENCH.md` sections 0, 5, 11 and 12) froze an interface, arm **t4**: three
required fields written after the reply's own, behind a gate. On first lines of a talk: plain talk kept nothing 114 of 114
times; on a held-out scene 62 of 64 lines had every mark right; cost about a fifth of a second. Its one fault: a later line
of the same talk kept the same promise a second time (3 of 4): the ENGINE must hold one fact for one thing.
The talk path is mapped with file and line: `session-scratch/designs/TALK_PATH_MAP.md` (read it whole).
The fact store: `docs/design/80_what_an_act_leaves.md` section 3.3, `engine/lasting.py`, and
`docs/design/80_what_an_act_leaves/briefs/F1001_AS_BUILT.md`.

Everything is behind `lasting.enabled()` (off as shipped): with the key off the reply's schema, the request and every row
written are byte for byte as today, and the three kept recordings replay.

## The interface: EXACTLY the bench's arm t4, on the plain single reply only
The bench script is the reference: `docs/design/80_what_an_act_leaves/bench/talk/talkbench.py`: `P_T4` (the paragraph),
`V_T4` (the words of the gate, the kinds and who owes), `WRITTEN`, `schema_for("t4", base)` (the schema: today's always-written
fields required in today's order, `they_promised` when today's check asks for it, then the gate; two variants in `anyOf` so no
sentence can be written unless the gate says something is kept; the optional fields after them), and the one call that adds
the instruction (`prompt.instruction("after the fields you already know, your reply also says:\n" + P_T4.rstrip(), "WHAT THIS
EXCHANGE LEAVES")`, the request's LAST instruction, after `A PROMISE?` where that is there).
1. Under the key, `npc/life.py reply_request` asks the plain townsperson reply (`npc_conversation`, the `NPCReply` family
   through `contracts.reply_contract`) under that schema, and `npc/prompts.py conversation_prompt` ends with that instruction.
   The paragraph lives in `npc/prompts.py` beside `PROMISE_ASK`, word for word. `CONVERSATION_SYSTEM` is not touched.
2. The gate's name is `after`, as measured. `data/rules/hygiene.yaml prose_fields` lists `after` (the dialogue frame's):
   the gateway therefore reads the gate's fixed value as prose; nothing was ever sent back for it on the bench. Keep the
   name; say so in a comment where the field is declared; make sure nothing can send a reply back for it.
3. The contract validates what comes back: `after` one of its three values; `kind`, `what`, `who_owes` there exactly when
   `after` is the keeping value; `what` a sentence the fact store accepts (its own test: no dash, no id, its length), else
   NOTHING is kept (no retry for it: a talk's reply is the page).
4. NOT in this feature (each stays exactly as today, with no new field and no leave): several characters at once
   (`NPCReplyMany`), decide then speak (`reply.yaml decide_then_speak`, off as shipped), a hire's talk, the mentor's, a remark.
5. The stub (`simlib.py a_NPCReply`) answers the gate with "nothing new" when the format asks for it, so every existing
   test's reply stays valid under the key.

## The engine's rule (one function, called from `scenes/world.py on_talk` where `journal_note` and `gives` are applied:
inside the talk's operation, after the reply is known to stand)
When the key is on and the reply's gate is the keeping value:
1. **One fact for one thing.** Find the standing facts this character left on this person through a talk (mark them in the
   fact's `source`, e.g. `{"said": <kind>, "owes": <who>, "line": <the typed line>}`). If one of the same kind is the same
   thing as the new sentence by the game's OWN test of two memory sentences (`engine/party.py _same_memory`: read it; use it
   or the function under it, never a new word test), nothing is written: the standing one stands. "You promised them
   something" and "you agreed to keep or do something for them" are ONE kind for this (the model splits them by taste).
2. Else `lasting.leave(ws, actor_id, on="npc:<id>", at="", what=<the sentence>, source=...)`: a standing fact on the person,
   left by the acting character, seen by whoever is present (the store's own rule), never secret, holding nothing, shutting
   nothing. It is then shown to that person whenever they speak (`lasting.told_person`, already built), to the narrator, the
   reader and the next ruling, by the store's own lines: check each with a test, add nothing new.
3. **A word given does not lapse.** A fact whose `who_owes` is not "nobody" is never ended by age and is not the first to go
   at the person's cap (the owner, 2026-11-03: nothing owed ends by age): give `engine/lasting.py` ONE test of that (beside
   its test of a fact that holds something) and use it in `fade` and `_cap`. A claim or a threat (owes nobody) is a bare fact.
4. **The page.** The player is shown ONE engine line when a fact is kept, so a word never given can be seen at once: from
   `data/rules/lasting.yaml` (a new receipt, e.g. `said: "Remembered by {who}: {what}"`, `{who}` the label this character
   knows the person by), as a ledger line after the speech. Find how the store's `changed` row reaches the page in a talk
   (it may show nothing, or something): exactly one line must be shown, and none when nothing is kept.
5. **Today's promise row.** With the key on, the reply's `they_promised` is still asked for (it is part of the measured
   interface) but `apply_answer` writes no `promise_heard` memory row: the fact is the record. With the key off it writes it
   as today.
6. **Never from a talk:** coin or a thing moved (a deposit's coin stays in the purse: the fact says what was said), a
   number read out of the sentence (a deadline, a count), belief (a claim is kept as said: the deception roll is where
   belief is decided, as today), a fact ended (nothing here asks which fact a line ends).
7. **A reply that did not stand, or was turned into something else, leaves nothing**: the void in `on_talk` (`_Void`), and
   the paths that clear or replace a reply's fields (`scenes/witness_publication.py`, `scenes/typed_market.py`,
   `scenes/custody_return.py`, `scenes/contract_dialogue.py`): read each and make sure of it.

## Rules that bite
- The acting character's id (`self.acting`) everywhere; no `self.player` in new code. The model call stays outside the
  transaction as today (`tools/sim/prepared_470_test.py RECORDED` must not grow).
- No word of the player's is read by the engine; no word list; the eighteen phrases of today's promise check are not
  touched and not used for the new fields.
- Every line a player or model reads: the paragraph in npc/prompts.py, the receipt in data; no dash character anywhere.
- Comments one short `(f1021)` line. The cleanest code you can write: the contract's new shape is built in ONE place, the
  engine's rule is ONE function with its helpers in `engine/lasting.py` or a small new module if that is cleaner.
- Key off: `python tools/rerun.py --golden stub_short|stub_party|stub_fight` (MERAVIA_SAVES and MERAVIA_LOGS under /tmp)
  each say all inputs matched; a data file changes (lasting.yaml), so only the data-hash warning may differ.

## TEST: `tools/sim/talk_leaves_1021_test.py`, through the real turn with the stub handing the reply (patterns:
`tools/sim/promise_493_test.py`, `tools/sim/unsaid_825_test.py`, `tools/sim/leaves_told_1004_test.py`), each check named by the
fault it catches, a second character in each:
- key off: the reply's schema and the request are today's (no gate, no paragraph), and a reply that carries the new fields
  anyway leaves nothing.
- key on: the schema is the bench's (the order of its required fields, the two variants, the words of `V_T4`), and the
  request's last instruction is the paragraph.
- "I promise the smith ten ore by week's end." with a keeping reply: one standing fact on the smith, left by the speaker,
  with its kind and who owes; one line on the page; no `promise_heard` row; the fact is in the smith's NEXT request, in the
  narrator's and the reader's blocks, survives a save and a load.
- the same promise kept again by a later reply (the sentence nearly word for word): still one fact. A different promise: two.
- "only talked of, not settled" and "nothing new": nothing kept, no line.
- a claim ("they told you something about themselves"): kept as said, owes nobody, and it lapses and folds as a bare fact;
  a word given does not (age it past `fade_days`; fill the person's cap).
- the second character's word to the same person is their own fact, and the first's is untouched.
- a reply that is voided, and one a clearing path replaced, leave nothing.
- a sentence the store refuses (a dash, an id) keeps nothing and the talk still stands.
- several characters at once, a hire, the mentor, a remark: no gate asked, nothing kept.

## Report (under 350 words)
Files; the interface and each engine rule as built in one line; anything chosen differently and why; every new line a
player reads (quoted); tests and results; the three replay lines; `git status --porcelain`; and a draft commit message (no
trailer lines) at `session-scratch/f1021/commit_msg.txt`, subject `f1021: a person's reply says what the
talk leaves, and one standing fact holds it (pillars 1 and 2; checklist 2, 4)`, with the eight lines of GOALS.md "Checking a
change". Add to `docs/design/80_what_an_act_leaves/PROTOCOL3.md` a section at its END, "What a talk leaves (f1021)": the
interface (where each field sits, the paragraph's place), the engine's rules, and the decided limits of point 6. The main
session writes section 10 of that file in the meantime: add yours after it and touch nothing above it.
