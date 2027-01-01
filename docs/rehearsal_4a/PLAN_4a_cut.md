# Stage 4a, the cut plan

Nothing is built. This was tried on a copy of today's main (`d406a113`), kept on GitHub as `claude/4a-rehearsal`, never for main.

**What it is.** Picking things up starts using the same moving code that dropping already uses (f1177), and a thing you set down remembers
which part of the place it lies at (f1178). No word rule is added. The game decides which thing you mean exactly as it does today.
Waiting for Codex's first report: row 5 ("it", "them"), row 9 ("both", "the one at the rain barrel"), and row 7 (below). The third piece (a thing
holding a door shut) stays held.

## What you will notice

| Row | Today | After |
|---|---|---|
| 1 | The game prints nothing when you pick something up | "Now in the pack: torch x5." or "Now in hand: the boat pole." |
| 2 | "I pick up a torch" takes the whole pile of five | You get the number you said. "The torches" still takes them all, and now from two piles in the same spot too |
| 3 | With a full pack, the storyteller is told you picked it up though it is still on the ground | "No room in your pack, so you leave torch x4 where it lies.", and no story passage |
| 4 | If the game ever mixes up two piles (I never saw it happen in play), the next pick-up fails | It works |
| 6 | A single loose torch that does not fit is turned into another kind of item on the ground | It stays as it was |
| 8 | The storyteller and the people you talk to are told "torch" | They are told "torch (at the wine cellar)", so they can say where it lies |
| 10 | A thing you can hide behind gives cover only if the story put it there | It also gives cover at the part of the place where you set it down |

**I recommend taking row 7 out as well, and this page does.** It let things on the ground and loose things compete by name, using an older rule that matches
parts of words. A check caught it: "I pick up a stick" took a brass candlestick. That is the word matching you ruled out. I found no line
that gets worse than today without it.

**"I drop two torches, then pick them up", until Codex reports.** Same as today: "I'm not sure what you meant. Could you say it another
way?", and both torches stay on the ground. Daggers do come back. The model is not the trouble: on 15 torch lines like this it named the torch
every time and had the right number on 14. An old word rule in the game throws the answer away. So the mend may be taking a rule out, which is worth telling Codex.

**Row 8 had to change.** When the model that reads your line was also told where things lie, it stopped adding them up: "I take both
daggers" took one, where today it takes both. So that model is sent what it is sent today. The storyteller, the people you talk to
and the judging of unusual acts are told. That mended it.

**Same as today when things lie in two parts of a place.** The first pile is taken, whichever part you name, and "I take all the
torches" or "four torches" gets the first pile only. "I take the torch from the rain barrel" is refused, while "at" or "by the rain barrel" takes the first pile.

## The figures

| Check | Today | Cut copy |
|---|---|---|
| 1,404 typed lines, without the model | 1,154 right | 1,282 right |
| Real model: 34 pick-ups with a clear amount | 22 | 34 |
| Real model: 50 pick-ups with like things in two or three parts | 32 | 36 |
| Real model: 30 of "drop it, then pick it up" | 15 | 16 |
| Real model: 3 of "drop a torch and a dagger, then pick them up" | 0 | 0 |
| Real model: 6 that name the part ("the quarterstaff by the barrel") | 2 | 2 |

No line in any row is right today and wrong on the copy. The real model played the copy before the last mends. I then replayed the same model
answers on the final copy, and those are the figures shown. That is fair because the model that reads your line is sent the same words as today.
Meat and "everything here" were not run this time. On December 31 an earlier copy with the same counting rule got 43 of 43 such lines right.

Three recorded games and 94 recorded fights play out the same. In 60 random games (1,671 lines) nothing was lost or doubled; one met a difference after
reopening a save that is already noted on main. Full test run: 985 of 997 pass. Eleven of the other twelve are listed below; the last, `phone_lan_c140`, always fails
on this Linux machine.

**Speed: no slowing seen.** Each thing lying at a named part adds about 5 words to what the storyteller, or a person you talk to, is sent. On your card that is
0.003 seconds each time, or 0.02 (worked out, not timed) with eight. With the real model, 23 turns with three or eight things lying at named parts took 6.2 seconds each today and 6.0 on the copy; that gap is chance.

The run used one rented RTX 4090 and cost about $0.53. The card has been given back.

## The tests that must change

Eleven tests expect today's behaviour: `one_meat_count_f956` (one venison lifts the whole pile), `holding_move_c269` (gear gets a new id),
`stood_acts_892` and `said_happened_891` (the old sentence), `finds_real_912`, `pickup_goods_677`, `road_stops_427`, `scenery`, `where_it_lies_989` (they call
pick-up outside a character's turn), `actor_632` and `thing_writes_c269` (counts that go down). The random player in `tools/sim/seqwalk.py` must also give a
number. One new test comes with each of f1177 and f1178.

## Order

The coin loop fixes land first. Then this is fitted on top of them and every check except the real-model run is done again, then the goals
review, the full test run, and your separate yes to merge.

---

# For the builder (lines are in `d406a113`)

```
f1177
engine/inventory.py:816 ground_items       a second pile with an id already there gets "<id>~2"                            # row 4
engine/inventory.py:823 leave_on_ground    returns the pile as it lies; scenes/inventory_actions.py:465 and scenes/road_actions.py:592 use it
engine/holding.py:557 _into_pack           # the coin loop fixes touch this file: refit here first
    lots = [the chosen pile, then the piles just like it: gear from anywhere here, as today; a stack only from the same part]   # row 2
    take n over those lots in one move, one row, one line; gear keeps its id
    what does not fit: note "No room in your pack, so you leave {what} where it lies."; operation.transfer(who, "left", what)     # row 3
    a loose good that does not fit is left as it was                                                                       # row 6
scenes/inventory_actions.py:895 take_object            deleted; :924 named_loose_lot stays
scenes/inventory_actions.py:968 on_pick_up             every check, its order and its words stay as they are, up to where a thing is taken
    the loose thing named (named_loose_lot), or the pile chosen (select_lot), or else objects.find over the loose things:
        lift(thing, max(1, intent.count))
engine/objects.py (beside take, 204)       number(store, e): new. A thing made before things had a birth number (December 11) gets one, or the mover refuses it
lift(thing, n)                             new: objects.number for a loose thing; the thing's own Ref out of holding.reach, then one holding.move: to the pack for a pile or one of
                                           the game's goods, else to the hand (room=self.pack_slots()). One passage, in today's words, naming a
                                           loose thing by its own name ("the silk rope", though the pack holds "rope"); none for
                                           "no_room"; "heavy" and "full" are marked as failed, in today's words
Do NOT use holding.bind here: it matches parts of words (shared_words, holding.py:204) and brings row 7's harm back.
tools/purity.py:45, :50                   on_pick_up now writes no item itself; the take_object entry goes

f1178
engine/features.py:399 (beside spot_of)    name_in(store, place, ref) -> the part's name, "" if gone or unseen
engine/inventory.py:823, engine/objects.py:218    keep a part;  engine/objects.py:204 take clears it
engine/holding.py:520, 548; scenes/inventory_actions.py:465; scenes/road_actions.py:592    pass spot_of(<that character>)   # row 10 follows:
                                           engine/battlefield_builder.py:129 already reads the part
engine/objects.py:151 lying_unmarked(..., where=True), engine/targets.py:92-96    say "at <part>"; the part joins the target's state
scenes/world.py:191 lying_here(where=True)    passes it on
engine/holding.py ground_labels(ws, who)   new; used for the storyteller (scenes/world.py:4234) and what a person present sees and is told of (:5725)   # row 8
scenes/world.py:4534 (the reader)          keeps today's labels, and lying_here(where=False)
```

tools/sim/seqwalk.py: the made-up player gives a count (353), expects every like pile (548), and its stand-in leave_on_ground takes a part and returns the pile (861).

Tests: `tools/sim/pick_up_moved_1177_test.py` (rows 1 to 4 and 6 by typed lines; an old save; a thing with no birth number; a second character; "a stick" beside
a candlestick) and `tools/sim/where_it_lies_1178_test.py` (rows 8 and 10; the reader's request the same as before; a part that is gone or unseen). `00_start_here.md`
row 72 and doc 72's row for 4a change in the same commits, and the December 9 rulings are copied into doc 72 section 11.1.

Left out with rows 5, 7 and 9: the use of `holding.bind`, `Bound.n`, `put_down`, `handed_on`, every change to `step_words`, `lying_like`, `piles`, `Ref.where`, the part
names among the holder words, and the "Which one" question between two parts.

## Changes
- 2026-12-31 23:20 -0800 | claude opus 5.6 | cut from PLAN_4a.md on the owner's message of 2026-12-31 22:31 -0800
- 2026-12-31 23:40 -0800 | claude opus 5.6 | the real-model figures, and row 8 kept out of the reader's list because of them
- 2027-01-01 00:10 -0800 | claude opus 5.6 | a fresh reader failed it: row 7 taken out, the thing is chosen as today
- 2027-01-01 01:05 -0800 | claude opus 5.6 | a second fresh reader failed it: a stack at another part is no longer swept in, old things can be picked up; page rewritten shorter
