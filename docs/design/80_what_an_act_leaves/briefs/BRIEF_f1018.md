# Brief: f1018 (the ruling's `doing` has three kinds, a power only when the act is the power) and f1019 (a small thing taken by name is made and carried)

Two features in YOUR OWN WORKTREE, one after the other, each left UNCOMMITTED as its own patch file (see "Hand-over"). FIRST:
`git status` (clean), then `git reset --hard integ-leaves`; `git log --oneline -1` must show the commit the main session names in
its message. Follow the `feature` skill; do not commit, push, run the whole suite or re-stamp the recordings. The owner gave this
session freedom to build without the plan-approval stop.

Everything here is behind the data key `lasting.enabled()` (off as shipped): with the key off nothing changes and the three kept
recordings replay (`python tools/rerun.py --golden stub_short|stub_party|stub_fight`, each with MERAVIA_SAVES and MERAVIA_LOGS
under /tmp; only the data-hash warning may differ).

## f1018: three kinds of line, and a power only when the act is the power

Measured on the real model (bench31_final, the six new fields on each wording; the numbers are in the main session's message).

1. `act.SYSTEM3`, the paragraph `doing`, from its first line to the line before `  sense:`, becomes EXACTLY:

```
  doing:    what kind of line this is. "does it" for nearly every line: the character does or says it, now, in the world; so
            too when they say what they set about (I'll bar the door), wait for something (I wait until dusk) or act on a
            chance (if he turns away I slip past). "does it and asks how it goes" when they do a thing and ask about its
            outcome (I pull the lever, what happens?): rule on the deed. "only asks or supposes" only when nothing is done in
            the world: a question to the game (could I, is there, how deep) or a deed only supposed (what if I, what would
            happen if I, say I did): then nothing is done, `works` answers it, and nothing is left or undone.
```

2. The grammar's `doing` (act.shape3) offers exactly, in this order: "does it", "does it and asks how it goes", "only asks or
   supposes". Constants: `act.DOES = "does it"`, `act.DOES_ASKS = "does it and asks how it goes"`, `act.ASKS = "only asks or
   supposes"`; the contract's context gives all three and refuses any other word.
3. The engine reads ONE thing of it: a line that only asks or supposes (`act.ASKS`) is answered and nothing is done, exactly as
   `only asks or plans` is today (`act.only_asked`, and a no is never only asked: f1008). "does it and asks how it goes" is done
   exactly as "does it": no other code may tell the two apart.
4. A ruling kept under the old words is never reused: the mark in `act._key3` moves on (p3.2).
5. ONLY IF the main session's message says "with the powers paragraph": the one line of SYSTEM3 that begins `  requires: the
   names from CAPABILITIES` becomes EXACTLY:

```
  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. A name belongs here only when
            the act is that power itself (flying, walking through a wall, holding a conversation with an animal). What hands,
            voice and wits can try needs none, whatever it is done to: an animal fed, called, led, named, calmed or taught needs
            none. Most attempts need none.
```
   Protocol 2's `SYSTEM` is not touched (check: its text is byte for byte what `git show integ-leaves:engine/act.py` has).
6. The stub (`simlib.py _ruled3`), `tools/ruling_eval.py`, `tools/unintended_run.py` if it names the words, and every test that
   spells the old words (`leaves_asks_1002_test`, `leaves_answer_1008_test`, `leaves_more_1016_test`, `leaves_grammar_1002_test`,
   others: grep for "does it now" and "only asks or plans") use the constants or the new words.
7. PROTOCOL3.md: section 3's text of the instructions if it quotes `doing`; section 8's bullet on `doing` (now: three kinds,
   f1018; the bench table is the document's last section, which the main session writes).

TEST: `tools/sim/leaves_kinds_1018_test.py`, through the real turn with the stub handing the ruling, a second character in each:
a deed asked about is only answered (it must be done: its leave stands, its thing is in the fact, time passes); a supposing is
done (nothing written, nothing moved, no minute but the line's own); a question answered no is told as a refusal and kept (as
f1008); the old words pass the contract (they must be refused, and asked for again); a ruling kept under the old mark is handed
back; the grammar offers anything but the three words in their order; `act.problems()` is empty as shipped.

## f1019: a small thing taken up by its name is made real and carried

Today (f1017) `takes` by NAME makes nothing and the narrator is told NOT TAKEN UP: "I pocket a tuft of fleece from the hedge",
"I pick up a pebble" are told honestly and honored not at all. The game already makes a loose thing real on a ruling's word
(`needs`: `made`, and `WorldScene.take_made` puts a ruled pick-up's made thing in the hand). Do the same for a name in `takes`,
in `act._take_up`, when the act works or half works, before the telling is built:

1. A loose thing lying in reach that the name names (the game's own same-thing test, `engine/objects.py same_thing` / `find`)
   is taken as if by its code, by `holding.unowned` and the mover: nothing new is made.
2. Else a name that is a thing the game counts is NOT made and NOT taken, and NOT TAKEN UP is told: coin (the test `_names_coin`
   or the scene's own coin-word test), one of the game's goods, a material or a piece of gear (`holding.counted(name)` is the
   one test of that; read it). So no ruling mints a good, a weapon or coin.
3. Else the thing is made as a loose thing of the place by `objects.make` (made_by as a ruling's made thing is; find what
   `needs` uses, so the place's cap on made things, objects.yaml per_place, bounds it) and comes to the hand by the mover in
   the same operation. If the mover does not deliver (hands full: objects.yaml carried_most), it stays lying here as made, and
   NOT TAKEN UP is told for it.
4. Told to the narrator as a ruled pick-up's made thing is (find `take_made`'s receipts and the line `THE WORLD NOW HOLDS`),
   so the page says it is in hand, by the engine's own receipt.
5. The name is the model's: it passes the contract's `unsayable`/`mended` as today; at most two per act (the grammar's limit).
6. PROTOCOL3.md section 9: the `takes` bullet says this, and the decided limit "a name makes nothing" goes.

TEST: `tools/sim/leaves_named_1019_test.py`, through the real turn, a second character in each: a pebble taken by name stays
nowhere (it is carried, listed among YOUR THINGS of the next ruling's request, survives a save and load, and can be left
somewhere by a later ruling's `which` with exact custody); a name that names a thing lying here makes a second one (it must
take that one); a good, a weapon and coin by name are made (they must not be: told NOT TAKEN UP, nothing made); hands full: the
thing lies here, told; a failed roll makes it; with the key off nothing of it runs.

## Rules that bite (as before)
Character ids, never `self.player`; no write of a holder or coin outside the mover and the purse's functions (tools/purity.py);
no model call inside a transaction; every line a player or model reads in data or in SYSTEM3 as today, with no dash; comments
one short `(f1018)` / `(f1019)` line; the cleanest code you can write. Fence: every tools/sim test matching leaves_, lasting_,
ruling, act_, holding, purity, owned_state, acting_character, prepared_470, line_patterns_648, moving_parts_628, actor_632,
objects_, through `PYTHONHOME=/usr/local python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1018 -j 3`.

## Hand-over
When f1018 is done and its fence passes: `git diff > session-scratch/f1018/f1018.patch` (add new files
with `git add -N` first so they are in it), then go on to f1019 on top, and at its end
`git diff > session-scratch/f1018/both.patch`. Draft commit messages (no trailer lines) at
`.../f1018/commit_f1018.txt` (subject `f1018: the ruling says which of three kinds a line is, and names a power only when the act
is that power (pillars 1 and 2; checklist 4)`) and `.../f1018/commit_f1019.txt` (subject `f1019: a small thing taken up by its
name is made and carried (pillars 1 and 2; checklist 2)`), each with the eight lines of GOALS.md "Checking a change".
REPORT under 300 words: files, each point as built in one line, anything chosen differently and why, every new line a player
reads (quoted), tests and results, the three replay lines, `git status --porcelain`.
