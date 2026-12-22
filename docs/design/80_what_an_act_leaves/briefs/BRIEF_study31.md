# Brief: a bench study of what else the act's ruling can say ("protocol 3.1"), on the real model

You measure; you build nothing in the repository. Your product is a report and a frozen candidate (instruction text, answer
shape, the engine's rule for each field) that a builder can build from. Time box: about 2 hours 30 minutes of wall clock; stop and
report what you have then, whatever is left.

## 1. Where this stands (read first: docs/design/80_what_an_act_leaves.md sections 2 to 5 and 7; docs/design/80_what_an_act_leaves/PROTOCOL3.md whole)
Meravia's local model (Gemma 4 12B through llama-server, grammar-constrained JSON, no thinking: required fields are written in
schema order) rules on an improvised act in ONE call (`act_ruling`, protocol 3, engine/act.py `SYSTEM3` and `shape3`). Its answer
says what the act comes to (`works`), which standing facts it ends (`standing`), and what it LEAVES lastingly true (`lasting`,
`leaves`: `on`, `at`, `what`, `own_things` none | left there with `which` codes of the character's own things, `blocks`, `secret`,
`called`). The engine keeps each left sentence as a standing fact with exact custody of the character's own things.

Live runs of 45 scripted unintended inputs (most from the owner's recorded play), judged by two readers each, show what this
interface still cannot say. Every one of these was honored only in words, or not at all:
- "I pocket a tuft of the fleece caught on the thorns to show the shepherd." The ruling said it works; nothing was carried; the
  next line got "You don't have that to show." (also: a few pebbles, dry wood for the fire, a scrap of paper to write on: "a
  trifle the place supplies", an owner's decision.)
- "I coax the stray dog over with a bit of bread..." The bread is eaten and still in the pack: nothing says a thing is used up.
- "If the guard looks away, I slip past him into the storeroom." / "I walk past the mastiff to the gate." / "I haul myself up
  onto the platform." A ruling that works leaves the character where they stood: nothing says where they end up.
- "I'll spend the afternoon getting Pip used to coming to two short whistles." / "I wait by the well until the square empties."
  No time passes beyond the fixed few minutes of any act.
- "I leave two silver on the counter for the trouble." Coin can be left only as the whole purse.
- "I tuck the lantern out of sight behind the stalls." (a lantern lying in the square, not theirs): the fact was written and the
  lantern stayed in plain sight; the engine now INFERS custody from `secret` + `on` a loose thing, which also hides a thing that
  only got a secret mark. An explicit signal is wanted.
- "I hold my paper on the letters and rub the charcoal over it." The rubbing was kept as a fact on the cellar wall; the sheet in
  the pack is still "a blank sheet". Nothing can be said ON a carried thing.

## 2. The candidate to measure (start here; vary only where the numbers say so)
New fields in the yes and cost answers, all REQUIRED, written after `works` and before `standing` / `lasting`:

```
  spends:   the codes from YOUR THINGS of what the act uses up for good: eaten or drunk, fed to a creature, burned, poured out,
            broken past use. Not the tool that stays in hand, and not what is left somewhere to be picked up again (that is a
            leave's own_things). Almost always empty.
  takes:    what the character now carries that was not theirs: the code from TARGETS of a loose thing here that they pick up
            and keep, or the plain name of a small thing the place supplies for the taking (a pebble, a tuft of fleece, a
            handful of dry twigs). Never coin, never what someone here owns and would mind losing. Almost always empty.
  ends_at:  where the character is when the act is done: "where they were", or the code from TARGETS of the part, way or road
            the act carries them through or onto. Nearly always "where they were".
  took:     how long it took: "a moment", "some minutes", "about an hour", "half a day".
```
In a leave: `coin`, how much of their own coin stays there: "none", or a count (1 to 999) and a unit (copper, silver, gold). The
whole purse stays what it is today (its code in `which`).
Two further candidates, each as its own arm so its effect is seen alone:
- `which` may also list the code of a LOOSE THING OF THE PLACE that the act puts where the leave says and that now stays there
  (a crate dragged across a door, a lantern tucked behind the stalls); the wording of `own_things` then has to say so.
- a leave's `on` may be a code from YOUR THINGS when what is now so is true of a thing they carry (a rubbing on their sheet,
  initials on their dagger's hilt, a ribbon tied to their staff), and `called` may then rename it (the rubbing).

The engine's rule behind each (so you can judge what an answer would DO; nothing is built yet): `spends` destroys those things
through the one mover when the act works; `takes` by code is the native pick-up of that thing with all its rules (weight, an
owner present), by name a small thing minted unless the game counts things of that name (coin, ore, any good with a price) and
put in the pack; `ends_at` runs the native walk to that part or way after the ruling stands (a shut or locked way still refuses);
`took` advances the clock by a number from data; `coin` goes into the fact's custody from the purse and is refused past what
the purse holds. A thing or coin the answer does not list by code is never moved.

What "good enough to build" means, per field, on HELD-OUT lines at two seeds: when the line calls for it, right in at least 8 of
10; when it does not, empty (or "where they were", "a moment" or "some minutes") in at least 19 of 20; and the marks the protocol
already has (sets A to E of the bench) not worse than the base arm by more than two cases in a set. A field that fails is
reported as failing, with its failures quoted; do not rescue one by wording aimed at its failing lines.

Also try, if the flat form costs the old marks: ONE gate before the new fields (an enum like `also`: "nothing more" | "things,
coin, place or time change", choosing a grammar variant) so that a plain act writes six tokens instead of four fields.

## 3. The bench you extend
`docs/design/80_what_an_act_leaves/bench/bench2.py` (1,450 lines; read its head, `system()`, `shape()`, `request()`, the
`SETS`, `score()` and the run loop). It builds scenes with the real engine, sends the real request through the real gateway and
grammar, and scores each answer by named marks. Arms are instruction and shape variants; `v9` is the protocol as pushed, `v13` and
`v16` are the wording now being adopted (use `v16` as your base arm; if its text fails an assert on the pod's tree, use `v13`).
Sets A (inn, 57 lines, tuned on), B (market, 30), C (sea cave, 25), D (31, stressing `doing`), E (18, held out, how players phrase
an act).
- COPY it to your own file (`docs/design/80_what_an_act_leaves/bench/study31/bench31.py`) and work there: never edit bench2.py
  (another chain is running it).
- Add your arms on top of the base arm's text and shape; add set F (about 40 lines you tune on) and set G (about 30 lines, HELD
  OUT: write it first, before any run, on a different stage from F, and never change wording after looking at a G answer; say in
  the report when it was written). Each set needs lines that call for each new field AND plain lines that must leave every new
  field empty (at least a third of each set). Stage what the lines need with the real engine as `stage_A/B/C` do
  (`objects.make` for loose things: a tin lantern, an empty crate, a coil of old rope; `features.register` for parts: a storeroom
  door, a platform; people come from the place's own cast). TARGETS already lists the roads out by code.
- Marks to add: spends right / spends nothing it should not; takes right / takes nothing it should not; ends where it should /
  stays when it should; took as long as it should (within one step) / an ordinary act is short; coin right / no coin when none;
  and for the two further candidates: puts the place's thing there / moves nothing of the place it should not; on their own thing
  when it should be.
- Dry-run every arm without a model first (`--show <case>` prints instructions, request and grammar size) on this machine:
  `cd /home/user/dnd_ai/.claude/worktrees/integ && d=$(mktemp -d) && MERAVIA_ROOT=$PWD MERAVIA_NO_SERVER=1 MERAVIA_SAVES=$d/saves
  MERAVIA_LOGS=$d/logs PYTHONDONTWRITEBYTECODE=1 PYTHONHOME=/usr/local python <your bench> --arm <arm> --set F --show F1`.
  (That worktree is the tree the pod's copy was made from. Read it; change nothing in it.)

## 4. The pod (rules; breaking one ends the study)
- One RunPod pod is this session's: `3oloqcd0pgsq7l`. Drive it ONLY like this, from `/home/user/dnd_ai`:
  `export JUPYTER_TOKEN=$(cat session-scratch/bench/results/jtoken); P="python tools/runpod_jupyter.py --pod 3oloqcd0pgsq7l"`,
  then `timeout 60 $P exec "<command>"`, `$P upload <local file> workspace/study/<name>`, `$P download workspace/study/<name> <local file>`.
  The token file is a secret: never print it, never copy it, never put it in a file, a report or a command's visible text.
- Never create, stop, restart or delete any pod; never touch another pod. On the pod, never kill a process you did not start;
  stop your own by pid (`ps -eo pid,args | grep -E 'bench3[1]'`: the bracket keeps the pattern from matching your own shell).
  Never use `pkill -f` or `pgrep -f`.
- Work only under `/workspace/study/` on the pod. The game tree for you is the pinned copy `/workspace/study/dnd_ai` (set
  `MERAVIA_ROOT=/workspace/study/dnd_ai`; set `MERAVIA_SAVES` and `MERAVIA_LOGS` to folders under `/workspace/study/`). Never
  write under `/workspace/dnd_ai`, `/workspace/bench`, `/workspace/out` or `/workspace/talkbench`: other runs use them, and
  `/workspace/dnd_ai` will be replaced under you.
- The card holds two model servers, not three, and the main session runs live games on it. Run ONE bench process at a time.
  Before each run check `nvidia-smi --query-gpu=memory.used --format=csv,noheader`: above 17000 MiB, wait a minute and look
  again (do not stop anything). Long runs detached (`nohup ... > log 2>&1 &`), outputs by absolute path, poll with short execs.
- See how the existing chains are written: `session-scratch/bench/results/chain10.sh`.

## 5. Report
`docs/design/80_what_an_act_leaves/bench/study31/STUDY31.md` (keep a `Changes` list at its end, one line per change, `<UTC date
time> | claude | <why>`; no model name anywhere in it), with: the answer on one page (which fields are good enough to build,
which are not, by the bar of section 2); the frozen candidate (exact instruction text, exact shape, where each field sits);
per-field numbers on F and on held-out G at two seeds; the old marks on A to E for the base arm and the frozen arm; time and
answer size against the base arm; every failure of "empty when it should be", quoted; what the engine must still decide itself
for each field; what you could not measure. Final message to me: under 300 words, the verdict per field and the path of the
report. No memory notes; do not write in the repository.
