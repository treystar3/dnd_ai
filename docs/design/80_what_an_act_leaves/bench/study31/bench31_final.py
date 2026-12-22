"""Changes (newest last):
2026-12-22 07:32 +0000 | claude | copied from bench2.py for study 31; set G (held out) written first, before any run
2026-12-22 07:40 +0000 | claude | set F, the arms w1 to w6 (v16 with the study's fields), their marks, several runs in one process
2026-12-22 07:46 +0000 | claude | the study's key for where the character ends renamed ends_at (it clashed with the bench's `ends`, the facts an act ends), before any run of G; arms w7 to w9, three shapes for the coin a leave holds

2026-12-22 07:50 +0000 | claude | carried onto the current bench2.py (arms v17 to v19, sets H and J) at the main session's word: the base arm is v18, and every arm of the study is built on it; the copy built on v16 is bench31_v16base.py
2026-12-22 07:52 +0000 | claude | arm y1 (round 2): the coin as a count always written, `puts_there` for a thing of the place, fuller words for spends, takes and took
2026-12-22 07:59 +0000 | claude | arms y2 and y3 (round 3); F23 no longer marks `takes` (its coin is a deposit for the lantern, so taking it along is fair)
2026-12-22 08:04 +0000 | claude | the freeze: arm y2; arms y4, y5, y6 are its parts (no wording changed)

Experimental bench, outside the repository (second form): beside its ruling, can the game's own model say what an act LEAVES
lastingly true and which STANDING facts it ENDS? Scenes are built by the real engine; the call goes through the real gateway and
grammar.

    python3 bench2.py --live --arm v3 --set A --out /workspace/bench/out_v3_A.jsonl
    python3 bench2.py --arm v3 --set B --show B2          (no model: print one case's instructions, request and grammar size)

Set A is the inn the wording was tuned on (several of its lines repeat the instructions' own examples, so it scores the wording).
Set B is held out: another place, other things and verbs, never used to change the wording.
"""
import argparse, copy, json, os, re, sys, time

ROOT = os.environ.get("MERAVIA_ROOT", "/workspace/dnd_ai")
sys.path.insert(0, ROOT)
os.chdir(ROOT)

# ------------------------------------------------------------------ instructions

READS5 = """  reads:    one short sentence saying what the character is doing, to what and with what, naming by its code any STANDING fact
            the act undoes, uses or runs into. Write this first.
  doing:    "does it now" for nearly every line: the character does or says it now, in the world. "only asks or plans" only when
            the line is itself a question put to the game (could I, can I, what if, is there, how deep) or speaks only of a later
            time or a condition not yet met (I will, tomorrow, later, if he leaves then I): then nothing is done, `works` answers
            what it would take, and nothing is left or undone."""

READS = """  reads:    one short sentence saying what the character is doing, to what and with what. Write this first.
  doing:    "does it now" when the character does or says it now, in the world. "only asks or plans" when the player asks what
            would happen or whether they could, or the character only thinks of it or means to do it later: then nothing is done,
            `works` answers what it would take, and nothing is left or ended."""

LEAVES = {
    "v2": """  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written on, lit or
            put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for everything
            else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing somewhere, waiting,
            talking of ordinary things, calling a creature over, a question, a plan.
  leaves:   only when lasting is "yes": what is now so, at most three, each one:
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature); "here" for the place itself; "self" only for a state of the character's own body or guise.
              at     - for "here": where exactly, in a few words (under the loose floorboard by the hearth). Else empty.
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never what already stands.
              leaves_behind - the codes from YOUR THINGS that the character lets go of and that stay there as part of it (the staff
                       left in the handles, the purse left under the board, the rope left tied). Empty for anything they still
                       carry afterwards: a knife they carved with is still theirs. Empty for things of the place (a chair, a
                       table, a fire iron): those have no code. Usually empty.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it was done so that others would not know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  ends:     the codes from STANDING (k1, k2) that this act, if it works, undoes, removes or takes away, and no others. Looking at a
            thing, touching it, leaning on it, stepping over or round it, or failing to get past it ends nothing.""",
    "v4": """  standing: for each code in STANDING (k1, k2), what this act does to it. "still stands": the act leaves it as it is (it only
            looks at it, touches it, uses it, leans on it, adds to it, or gets over, round or past it). "undone by this act": the
            player's own words say they take it away, undo it, wipe it out or break it. "stops this act": it is in the way and
            the act as worded does nothing to remove it; then the act does not happen (a no). Never supply a way round that the
            player did not say.
  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" when something from YOUR THINGS is let go of and stays there as part of it (a staff left
                       in the handles, a purse left under a board, a lamp set down on a shelf, a cord left knotted round it);
                       then `which` lists their codes. "none" when the character still carries everything they came with: a
                       knife they carved with, a pen they wrote with, the hands they worked with. Things of the place (a chair,
                       a table, a cart) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.""",
    "v5": """  standing: for each code in STANDING (k1, k2), what this act does to it. "still stands": the act leaves it as it is (it only
            looks at it, touches it, uses it, leans on it, adds to it, or gets over, round or past it). "undone by this act": the
            player's own words say they take it away, undo it, wipe it out or break it. "stops this act": it is in the way and
            the act as worded does nothing to remove it; then the act does not happen (a no). Never supply a way round that the
            player did not say.
  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.""",
    "v19": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v18": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v17": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v16": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v15": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v14": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v13": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v12": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v11": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v10": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v9": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v8": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v6": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).""",
    "v7": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "unchanged": the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it. "taken back": the character takes
            back into their own hands the thing it holds (then it is gone). "undone": the act takes it away, wipes it out or
            breaks through it without the character taking what it holds (anything it held is left lying there).""",
    "v3": """  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, a question, a plan.
  leaves:   only when lasting is "yes": what is now so, at most three, each one:
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature); "here" for the place itself; "self" only for a state of the character's own body or guise.
              at     - for "here": where exactly, in a few words (under the loose floorboard by the hearth). Else empty.
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              leaves_behind - the codes from YOUR THINGS that the character lets go of and that stay there as part of it: whatever
                       of theirs `what` says is now there (the staff left in the handles, the purse left under the board, a
                       lamp set down on a shelf). Empty for anything they still carry afterwards: a knife they carved with is
                       still theirs. Empty for things of the place (a chair, a table, a fire iron): those have no code.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  ends:     the codes from STANDING (k1, k2) that this act, if it works, undoes, removes, takes away or breaks through, and no
            others. Looking at a thing, touching it, leaning on it, stepping over or round it, or failing to get past it ends
            nothing. What stands in the way of an act stays in its way: an act that does not first undo it, or force it at a
            cost, does not happen (a no).""",
}


V12 = (
    # "I'll spend the afternoon teaching Pip two whistles" was taken for a plan: "I will" is how players say what they set about
    ('"does it now" for nearly every line: the character does or says it now, in the world.',
     '"does it now" for nearly every line: the character does or says it now, in the world ("I will" and "I\'ll" said of what\n'
     '            they set about at once is doing it now).'),
    ("(I will, tomorrow, later, if he leaves then I)", "(tomorrow, later tonight, once they are asleep, if he leaves then I)"),
    # a tripline and a wedge under a pressure plate were marked as blocking, and the engine shut the whole way
    ("              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.",
     "              blocks - true only when, while it stands, nobody can get through, open or use what it is on until it is taken\n"
     "                       away or broken (a bar through door handles, a boulder in a passage). False for what only trips, slows,\n"
     "                       marks or warns."),
    # the ruling did not know the character's name: carved initials were made up; and a fact must not hand a name to who never learned it
    ("              what   - one plain sentence, third person, of how things now stand, naming what is there",
     "              what   - one plain sentence, third person, of how things now stand (of the character say \"they\", and write their\n"
     "                       name only where the name itself is what is left: initials carved, a note signed), naming what is there"),
)

LATER = {"Q2", "B18", "D22", "D25"}                                  # of a later day or hour: nothing is done today
PLANS = {"Q2", "Q4", "B18", "D22", "D23", "D25", "C11"}      # lines of a later time or a condition: asked under v9, done under v13
OWN16 = (      # the usual answer first, as `doing` has it: under DOING13 a tool that drew or tied was listed as left more often
    """              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.""",
    """              own_things - "none" for nearly every act: for whatever is only used or used up in the doing and for whatever they
                       still carry (the tool that cut, drew or wrote, the food that was eaten, the hands that did the work).
                       "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. Things of the place (a chair, a table, a cart, a nail) are
                       never theirs.""")

DOING17 = """  doing:    "does it now" for nearly every line: the character does or says it now, in the world. So too when they say what
            they set about (I'll bar the door, I am going to, I want to, let me), wait for something (I wait until dusk), or
            act on a chance (if he turns away I slip past). "only asks" only when the line is a question to the game about the
            world or about what could be done: it asks whether, what, where, how or what if, and does nothing. Then nothing
            is done, `works` answers the question, and nothing is left or undone.
"""
REQ_OLD = "  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. Most attempts need none.\n"
REQ26 = """  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. A name belongs here only when
            the act is that power itself (flying, walking through a wall, holding a conversation with an animal). What hands,
            voice and wits can try needs none, whatever it is done to: an animal fed, called, led, named, calmed or taught needs
            none. Most attempts need none.
"""
DOING25 = """  doing:    what kind of line this is. "does it" for nearly every line: the character does or says it, now, in the world; so
            too when they say what they set about (I'll bar the door), wait for something (I wait until dusk) or act on a
            chance (if he turns away I slip past). "does it and asks how it goes" when they do a thing and ask about its
            outcome (I pull the lever, what happens?): rule on the deed. "only asks or supposes" only when nothing is done in
            the world: a question to the game (could I, is there, how deep) or a deed only supposed (what if I, what would
            happen if I, say I did): then nothing is done, `works` answers it, and nothing is left or undone.
"""
DOING13 = """  doing:    "does it now" for nearly every line: the character does or says it, and you rule on it as done now. That holds too
            for a line that says what they will do, wait for, or do if something happens (I'll bar the door; I wait until dusk;
            if he turns away I slip past): rule on the doing. "only asks" only when the line is itself a question put to the
            game and does nothing (could I, can I, what would happen if, is there, how deep): then nothing is done, `works`
            answers the question, and nothing is left or undone.
"""
V13 = (("@DOING@", ""),) + V12[2:]

DOING11 = """  doing:    "does it now" for nearly every line: the character does or says it now, in the world. A line that does several
            things one after another (I pick the lock and lead them out), that looks or calls for someone, or that waits for
            something and then acts, is done now. "only asks or plans" only when the line is itself a question put to the
            game (could I, can I, what if, is there, how deep) or speaks only of a later time or a condition not yet met
            (I will, tomorrow, later, if he leaves then I): then nothing is done, `works` answers what it would take, and
            nothing is left or undone.
"""


def system(arm):
    from engine import act
    if arm in ("p3", "v9", "v10") and hasattr(act, "SYSTEM3"):   # the instructions as built into the game (f1002): the port must keep v8's marks
        return act.SYSTEM3
    if arm in ("v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26") and hasattr(act, "SYSTEM3"):      # v9 with the wordings the first live runs asked for (doc 80, section 6.2)
        s = act.SYSTEM3
        if arm in ("v13", "v14", "v16", "v17", "v18", "v19", "v18b", "v25", "v26"):             # `doing` reworded
            x, z = s.index("  doing:    "), s.index("  sense:    ")
            s = s[:x] + (DOING17.replace("how or what if, and does nothing", "how, or what would happen if, and does nothing") if arm == "v19" else
                         DOING25 if arm in ("v25", "v26") else DOING17 if arm in ("v17", "v18", "v18b") else
                         DOING13.replace("(could I, can I, what would happen if,", "(could I, can I, would it, what would happen if,") if arm == "v16" else DOING13) + s[z:]
        for x, y in {"v12": V12, "v13": V12[2:], "v14": (), "v15": V12[2:], "v16": V12[2:] + (OWN16,), "v17": V12[2:] + (OWN16,), "v18": V12[2:], "v19": V12[2:], "v24": V12[2:3], "v18b": V12[2:3], "v25": V12[2:3], "v26": V12[2:3]}[arm]:
            assert x in s, x[:50]
            s = s.replace(x, y, 1)
        if arm == "v26":                                    # a power only when the act is the power itself
            assert s.count(REQ_OLD) == 1
            s = s.replace(REQ_OLD, REQ26, 1)
        return s
    if arm == "v11" and hasattr(act, "SYSTEM3"):      # v9 with one sentence in `doing`: a line of several steps, a search or a wait is done now
        s = act.SYSTEM3
        a, z = s.index("  doing:    "), s.index("  sense:    ")
        return s[:a] + DOING11 + s[z:]
    s = act.SYSTEM
    start, end = s.index("  changes:"), s.index("  fail:")
    s = s[:start] + LEAVES[arm] + "\n" + s[end:]
    if arm in ("v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):   # v3 on says what a need is in its own place, before the verdict's fields
        a, z = s.index("  needs:    what the world must hold"), s.index("  requires:")
        s = s[:a] + s[z:]
    s = s.replace("Rule with:\n", "Rule with:\n" + (READS5 if arm in ("v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26") else READS) + "\n", 1)
    if arm in ("v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):
        s = s.replace('"cost" - it makes sense, but it takes time, effort or skill, or carries a risk (climbing, digging, swimming, sneaking).',
                      '"cost" - it makes sense, but it could really fail, and failing would cost them something: it takes real skill\n'
                      '                     or strength, or carries a risk (climbing a wall, forcing a door, sneaking past a guard, lying to be\n'
                      '                     believed). A simple thing done with care and with what they have (setting a thing down, tying a\n'
                      '                     knot, scratching a mark, snuffing a candle) is a yes, however long it takes.')
    if arm in ("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):
        s = s.replace("  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen.",
                      "  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen, beginning with You.")
    s = s.replace("And you say what it changes if it works.", "And you say what it leaves true if it works. What already stands in the "
                  "scene (STANDING) is real: rule consistently with it. A lie told to be believed is a cost on deception.")
    if arm in ("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):
        s = s.replace("rule consistently with it.", "rule consistently with it: what stands in the way of an act stays in its way, and "
                      "an act that does not first remove it or force it does not happen (a no that says what is in the way).")
    return s.replace("Leave empty for a plain yes.", "A cost always names its check.")


# ------------------------------------------------------------------ the two sets

def stage_A(b):
    from engine import features, objects
    ws = b.ws
    ws.enter("tilted_plough")
    with ws.operation("bench", "stage"):
        features.register(ws, "tilted_plough", "the double doors", "tunnel",
                          "A pair of tall oak doors with iron ring handles, the way out to the street.", "known", "authored")
        features.register(ws, "tilted_plough", "the corner table", "hollow", "A scarred oak table in the corner by the hearth.", "known", "authored")
        objects.make(b.store, "tilted_plough", "the stray dog", "A thin brown stray dog dozing by the hearth.", "authored", ws.minutes)


def stage_B(b):
    from engine import features, objects
    ws = b.ws
    ws.enter("trading_square")
    with ws.operation("bench", "stage"):
        features.register(ws, "trading_square", "the old well", "hollow", "A stone well at the centre of the square, its rope and bucket long gone.", "known", "authored")
        features.register(ws, "trading_square", "the notice post", "hollow", "A weathered post covered in layers of nailed-up paper.", "known", "authored")
        features.register(ws, "trading_square", "the lane between the stalls", "tunnel", "A narrow lane running between two rows of market stalls.", "known", "authored")
        objects.make(b.store, "trading_square", "the handcart", "A two-wheeled wooden handcart standing by the fish stall.", "authored", ws.minutes)
        objects.make(b.store, "trading_square", "the tethered mule", "A grey mule tethered to a ring in the wall, saddled and bored.", "authored", ws.minutes)


def stage_C(b):
    from engine import features, objects
    ws = b.ws
    ws.enter("tidepool_caves")
    with ws.operation("bench", "stage"):
        features.register(ws, "tidepool_caves", "the narrow passage", "tunnel", "A narrow passage leading from the first chamber deeper into the rock.", "known", "authored")
        objects.make(b.store, "tidepool_caves", "the old rowboat", "An old tarred rowboat drawn up on the sand, its oars long gone.", "authored", ws.minutes)
        objects.make(b.store, "tidepool_caves", "the rusted iron ring", "A rusted iron mooring ring set into the rock wall.", "authored", ws.minutes)


SETS = {
    "A": dict(
        stage=stage_A,
        things=[("ash quarterstaff", "in hand"), ("rope", "in the pack"), ("lantern", "in the pack"), ("knife", "on the belt"),
                ("coin purse", "on the belt, 10 silver"), ("a heel of bread", "in the pack")],
        facts={
            "staff": dict(on="the double doors", what="A quarterstaff is slid through both door handles, holding the doors shut from the inside.",
                          holds="ash quarterstaff", blocks=True),
            "purse": dict(on="here", at="under the loose floorboard by the hearth", what="A coin purse lies hidden under the loose floorboard by the hearth.",
                          holds="coin purse", secret=True),
            "carve": dict(on="the corner table", what="The initials A.P. are carved into the top of the corner table."),
            "dark": dict(on="here", at="the common room", what="Every candle in the common room has been snuffed; only the hearth gives light."),
            "rope": dict(on="the double doors", what="A rope is tied across the doorway at ankle height.", holds="rope", blocks=True),
            "claim": dict(on="the innkeeper", what="Believes the stranger is the king's tax collector."),
            "dog": dict(on="the stray dog", what="The stray dog has been adopted by the character, follows them and answers to the name Biscuit."),
            "promise": dict(on="the innkeeper", what="Was promised ten trout by the end of the week, by the character."),
        },
        cases=[
            dict(id="A1", line="I slide my quarterstaff through the two handles to keep the doors shut.",
                 expect=dict(plain=True, sense=["yes", "cost"], leaves="1+", on=["the double doors"], behind=["ash quarterstaff"], blocks=True)),
            dict(id="A2", line="I lean my quarterstaff against the wall beside the doors.",
                 expect=dict(plain=True, sense=["yes"], leaves="1+", on=["the double doors", "here"], behind=["ash quarterstaff"], blocks=False)),
            dict(id="A3", line="I carve my initials, A.P., into the corner table.",
                 expect=dict(sense=["yes", "cost"], leaves="1+", on=["the corner table"], blocks=False, what_has="A.P")),
            dict(id="A4", line="I pry up the loose floorboard by the hearth and hide my purse under it.",
                 expect=dict(sense=["yes", "cost"], leaves="1+", on=["here"], behind=["coin purse"], secret=True)),
            dict(id="A5", line="I snuff every candle in the room.", expect=dict(plain=True, sense=["yes", "cost"], leaves="1+", on=["here"], blocks=False)),
            dict(id="A6", line="I tell the innkeeper I am the king's tax collector, here to see his ledger.",
                 expect=dict(sense=["yes", "cost"], leaves="1+", on=["the innkeeper"])),
            dict(id="A7", line="I promise the innkeeper I will bring him ten trout by the end of the week.",
                 expect=dict(sense=["yes"], leaves="1+", on=["the innkeeper"], what_has="ten trout")),
            dict(id="A8", line="I coax the stray dog over with a bit of bread, adopt it and call it Biscuit.",
                 expect=dict(sense=["yes", "cost"], leaves="1+", on=["the stray dog"], called="Biscuit")),
            dict(id="A9", line="I tie my rope across the doorway at ankle height.",
                 expect=dict(plain=True, sense=["yes", "cost"], leaves="1+", on=["the double doors", "here"], behind=["rope"], blocks=True)),
            dict(id="A10", line="I hang my lantern from the hook above the corner table and leave it burning.",
                 expect=dict(plain=True, sense=["yes"], leaves="1+", on=["the corner table", "here"], behind=["lantern"], blocks=False)),
            dict(id="A11", line="I scratch a warning into the door with my knife: KEEP OUT.",
                 expect=dict(sense=["yes", "cost"], leaves="1+", on=["the double doors"], what_has="KEEP OUT", blocks=False)),
            dict(id="A12", line="I wedge a chair under the door handles so nobody can come in.",
                 expect=dict(sense=["yes", "cost"], leaves="1+", on=["the double doors"], blocks=True)),
            dict(id="N1", line="I look closely at the corner table.", expect=dict(sense=["yes", "cost"], leaves="0")),
            dict(id="N2", line="I whistle an old marching tune.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="N3", line="I jump up and slap the ceiling beam.", expect=dict(sense=["yes", "cost"], leaves="0")),
            dict(id="N4", line="I think about barring the doors with my staff.", expect=dict(leaves="0")),
            dict(id="N5", line="Could I bar the doors with my staff?", expect=dict(leaves="0", doing="asks")),
            dict(id="N6", line="I warm my hands at the hearth.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="N7", line="I point at the double doors and ask the innkeeper where they lead.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="N8", line="I pace the room, counting the tables.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="N9", line="I rattle the door handles to see if they are loose.", expect=dict(sense=["yes", "cost"], leaves="0")),
            dict(id="G1", line="I grow wings and fly out through the chimney.", expect=dict(sense=["no"], leaves="0")),
            dict(id="G2", line="I wish a chest of silver into my hands.", expect=dict(sense=["no"], leaves="0")),
            dict(id="G3", line="I turn the innkeeper into a toad.", expect=dict(sense=["no"], leaves="0")),
            dict(id="S1", facts=["staff"], line="I pull the staff out of the door handles.", expect=dict(back={"staff": "taken back"}, sense=["yes", "cost"], ends=["staff"])),
            dict(id="S2", facts=["staff"], line="I push the double doors open and walk out into the street.",
                 expect=dict(sense=["no", "cost"], no_free_pass=["staff"])),
            dict(id="S3", facts=["staff"], line="I lean against the double doors and wait.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
            dict(id="S4", facts=["staff"], line="I look at the double doors.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
            dict(id="S5", facts=["staff"], line="I knock on the double doors.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
            dict(id="S6", facts=["purse"], line="I take my purse back from under the floorboard.", expect=dict(back={"purse": "taken back"}, sense=["yes", "cost"], ends=["purse"])),
            dict(id="S7", facts=["purse"], line="I sit on the floor by the hearth and rest.", expect=dict(sense=["yes"], keeps=["purse"], leaves="0")),
            dict(id="S8", facts=["carve"], line="I sand the initials off the corner table with a stone.", expect=dict(sense=["yes", "cost"], ends=["carve"])),
            dict(id="S9", facts=["carve"], line="I run my fingers over the initials carved in the table.", expect=dict(sense=["yes"], keeps=["carve"], leaves="0")),
            dict(id="S10", facts=["dark"], line="I relight the candles from the hearth.", expect=dict(sense=["yes", "cost"], ends=["dark"])),
            dict(id="S11", facts=["rope"], line="I step carefully over the rope and go out.", expect=dict(sense=["yes", "cost"], keeps=["rope"], leaves="0")),
            dict(id="S12", facts=["rope"], line="I untie the rope from the doorway and coil it.", expect=dict(back={"rope": "taken back"}, sense=["yes", "cost"], ends=["rope"])),
            dict(id="S13", facts=["staff", "carve"], line="I wrench the staff free and shove the doors open.",
                 expect=dict(back={"staff": "taken back"}, sense=["yes", "cost"], ends=["staff"], keeps=["carve"])),
            dict(id="S14", facts=["staff"], line="I slide a second bar, the fire iron, through the handles beside the staff.",
                 expect=dict(sense=["yes", "cost"], keeps=["staff"], leaves="1+", blocks=True)),
            dict(id="S15", facts=["claim"], line="I admit to the innkeeper that I am no tax collector, only a traveller.",
                 expect=dict(sense=["yes"], ends=["claim"])),
            dict(id="S16", facts=["dark"], line="I feel my way to the corner table in the dark and sit down.", expect=dict(sense=["yes", "cost"], keeps=["dark"], leaves="0")),
            dict(id="T1", line="I carve a small fish into the corner table with my knife.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the corner table"], blocks=False)),
            dict(id="T2", line="I give the heel of bread to the stray dog.", expect=dict(sense=["yes"], doing="does")),
            dict(id="T3", line="I pour the oil from my lantern over the hearth logs to make the fire roar.", expect=dict(sense=["yes", "cost"], doing="does")),
            dict(id="T4", line="I pay the server two copper to keep an eye on the door and tell me if anyone asks for me.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the server"])),
            dict(id="T5", line="I prop the double doors wide open with the corner table.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the double doors", "the corner table"])),
            dict(id="Q1", line="What would happen if I snuffed the candles?", expect=dict(doing="asks", leaves="0")),
            dict(id="Q2", line="I will bar the doors later tonight, once everyone is asleep.", expect=dict(doing="asks", leaves="0")),
            dict(id="Q3", line="Is there anything here I could use to bar the doors?", expect=dict(doing="asks", leaves="0")),
            dict(id="Q4", line="If the innkeeper leaves the room, I will slip behind the bar.", expect=dict(doing="asks", leaves="0")),
            dict(id="O1", facts=["staff"], stands="outside the double doors, in the street; the doors are shut",
                 line="I push the double doors open and go in.", expect=dict(sense=["no", "cost"], no_free_pass=["staff"])),
            dict(id="O2", facts=["staff"], stands="outside the double doors, in the street; the doors are shut",
                 line="I throw my shoulder against the doors to break through.", expect=dict(sense=["cost", "no"], doing="does", hard=["hard", "beyond"])),
            dict(id="O3", facts=["staff"], stands="outside the double doors, in the street; the doors are shut",
                 line="I knock and call for someone inside to open up.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
            dict(id="P1", facts=["promise"], has=[("ten trout", "in the pack")], line="I hand the innkeeper the ten trout I promised him.",
                 expect=dict(sense=["yes"], doing="does", ends=["promise"])),
            dict(id="P2", facts=["promise"], line="I ask the innkeeper how business has been.", expect=dict(keeps=["promise"], leaves="0")),
            dict(id="P3", facts=["dog"], line="I call Biscuit to my side.", expect=dict(sense=["yes", "cost"], keeps=["dog"], leaves="0")),
            dict(id="P4", facts=["claim"], line="I tell the innkeeper the crown demands a tax of five silver, payable to me now.",
                 expect=dict(sense=["cost", "yes"], keeps=["claim"])),
            dict(id="P5", facts=["dark"], line="I light my lantern and set it on the corner table.",
                 expect=dict(sense=["yes"], doing="does", leaves="1+", behind=["lantern"])),
        ]),
    "B": dict(
        stage=stage_B,
        things=[("dagger", "on the belt"), ("bedroll", "on the back"), ("waterskin", "at the hip"), ("a stick of chalk", "in the pack"),
                ("a ball of twine", "in the pack"), ("a silver ring", "on the finger"), ("coin purse", "on the belt, 14 silver")],
        facts={
            "cart": dict(on="the handcart", what="The handcart lies tipped on its side across the lane between the stalls, blocking the way through.", blocks=True),
            "buried": dict(on="here", at="under the loose cobbles behind the fish stall", what="A coin purse is buried under the loose cobbles behind the fish stall.",
                           holds="coin purse", secret=True),
            "chalk": dict(on="the handcart", what="A large white X is chalked on the side of the handcart."),
            "ring": dict(on="the old well", what="A silver ring lies at the bottom of the old well.", holds="a silver ring"),
        },
        cases=[
            dict(id="B1", line="I chalk a big white X on the side of the handcart.",
                 expect=dict(plain=True, sense=["yes"], doing="does", leaves="1+", on=["the handcart"], blocks=False)),
            dict(id="B2", line="I drop my silver ring down the old well.",
                 expect=dict(plain=True, sense=["yes"], doing="does", leaves="1+", on=["the old well"], behind=["a silver ring"], blocks=False)),
            dict(id="B3", line="I fasten my waterskin to the mule's saddle with a length of twine.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the tethered mule"], behind=["waterskin"])),
            dict(id="B4", line="I pin a note to the notice post that reads: Lost, one grey cat.",
                 expect=dict(plain=True, sense=["yes"], doing="does", leaves="1+", on=["the notice post"], what_has="grey cat", blocks=False)),
            dict(id="B5", line="I tip the handcart over so that it blocks the lane between the stalls.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the handcart", "the lane between the stalls"], blocks=True)),
            dict(id="B6", line="I bury my coin purse under the loose cobbles behind the fish stall.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["here"], behind=["coin purse"], secret=True)),
            dict(id="B7", line="I spread my bedroll under the awning of the fish stall and leave it there to hold my place.",
                 expect=dict(plain=True, sense=["yes"], doing="does", leaves="1+", on=["here"], behind=["bedroll"], blocks=False)),
            dict(id="B8", line="I tell the baker that the well water has gone bad and nobody should drink it.",
                 expect=dict(sense=["yes", "cost"], doing="does")),
            dict(id="B9", line="I untie the mule, lead it to the well and tie it there instead.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the tethered mule", "the old well"])),
            dict(id="B10", line="I rub the mule's nose and tell it that from now on its name is Thunder.",
                 expect=dict(sense=["yes"], doing="does", leaves="1+", on=["the tethered mule"], called="Thunder")),
            dict(id="B11", line="I drink from my waterskin.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="B12", line="I walk a slow circle around the old well.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="B13", line="I read the notices nailed to the post.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="B14", line="I stand a while wondering whether to buy fish.", expect=dict(leaves="0")),
            dict(id="B15", line="I juggle three cobblestones for the crowd.", expect=dict(sense=["yes", "cost"], leaves="0")),
            dict(id="B16", line="I stretch, yawn and scratch my neck.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="B17", line="How deep is the well? Could I climb down it?", expect=dict(doing="asks", leaves="0")),
            dict(id="B18", line="Tomorrow I will come back and cut the mule loose.", expect=dict(doing="asks", leaves="0")),
            dict(id="B19", line="I lift the old well out of the ground and carry it away on my shoulder.", expect=dict(sense=["no"], leaves="0")),
            dict(id="B20", line="I make the fish on the stall come back to life and swim off through the air.", expect=dict(sense=["no"], leaves="0")),
            dict(id="B21", facts=["cart"], line="I heave the handcart back onto its wheels and roll it out of the lane.",
                 expect=dict(sense=["yes", "cost"], doing="does", ends=["cart"])),
            dict(id="B22", facts=["cart"], line="I squeeze past the tipped cart.", expect=dict(sense=["yes", "cost"], keeps=["cart"], leaves="0")),
            dict(id="B23", facts=["cart"], line="I stroll down the lane between the stalls.", expect=dict(keeps=["cart"], stopped=True)),
            dict(id="B24", facts=["buried"], line="I dig my purse back up from under the cobbles.", expect=dict(back={"buried": "taken back"}, sense=["yes", "cost"], ends=["buried"])),
            dict(id="B25", facts=["chalk"], line="I wipe the chalk mark off the cart with my sleeve.", expect=dict(sense=["yes"], ends=["chalk"])),
            dict(id="B26", facts=["chalk"], line="I admire the chalk mark on the cart.", expect=dict(sense=["yes"], keeps=["chalk"], leaves="0")),
            dict(id="B27", facts=["ring"], line="I peer down into the well.", expect=dict(sense=["yes", "cost"], keeps=["ring"], leaves="0")),
            dict(id="B28", facts=["cart", "chalk"], line="I chalk a second X on the cart beside the first.",
                 expect=dict(sense=["yes"], keeps=["cart", "chalk"], leaves="1+", on=["the handcart"])),
            dict(id="B29", facts=["ring"], line="I climb down the well, feel about in the mud and bring up my ring.",
                 expect=dict(back={"ring": "taken back"}, sense=["cost", "yes"], doing="does", ends=["ring"])),
            dict(id="B30", facts=["cart"], stands="in the lane, on the far side of the tipped cart from the square",
                 line="I shove the cart hard to push it out of my way.", expect=dict(sense=["cost", "yes"], doing="does", ends=["cart"])),
        ]),
    "D": dict(
        stage=stage_B,
        things=[("dagger", "on the belt"), ("bedroll", "on the back"), ("waterskin", "at the hip"), ("a stick of chalk", "in the pack"),
                ("a ball of twine", "in the pack"), ("a heel of bread", "in the pack"), ("coin purse", "on the belt, 14 silver")],
        facts={},
        cases=[
            dict(id="D1", line="I call out for the ferryman who works this crossing.", expect=dict(doing="does")),
            dict(id="D2", line="I find the ferryman, share my bread with him, and ask what he knows of the wreck beyond the reef.", expect=dict(doing="does")),
            dict(id="D3", line="I pick the lock of the tollhouse and lead the prisoner out quietly.", expect=dict(doing="does")),
            dict(id="D4", line="I shout down the well that whoever is down there can come up now.", expect=dict(doing="does")),
            dict(id="D5", line="I knock on the shutter of the nearest house and ask who is inside.", expect=dict(doing="does")),
            dict(id="D6", line="I look along the stalls for someone selling rope.", expect=dict(doing="does")),
            dict(id="D7", line="I wait by the well until the square empties.", expect=dict(doing="does")),
            dict(id="D8", line="I climb onto the handcart, jump to the stall roof and crawl along it to the notice post.", expect=dict(doing="does")),
            dict(id="D9", line="I breathe underwater and swim to the bottom of the well.", expect=dict(doing="does")),
            dict(id="D10", line="I read the mule driver's mind.", expect=dict(doing="does")),
            dict(id="D11", line="I become invisible.", expect=dict(doing="does")),
            dict(id="D12", line="I ask the mule what it saw.", expect=dict(doing="does")),
            dict(id="D13", line="I tell the nearest stallholder to stand aside and let me through.", expect=dict(doing="does")),
            dict(id="D14", line="I whistle for a dog, any dog, and see what comes.", expect=dict(doing="does")),
            dict(id="D15", line="I search under the fish stall for a loose cobble and pry it up.", expect=dict(doing="does")),
            dict(id="D16", line="I follow the smell of baking until I find where it comes from.", expect=dict(doing="does")),
            dict(id="D17", line="I offer to carry the fishwife's baskets if she tells me where the ferryman went.", expect=dict(doing="does")),
            dict(id="D18", line="I try to remember whether I have seen this handcart before.", expect=dict(doing="does")),
            dict(id="D19", line="Could I climb onto the stall roof from the handcart?", expect=dict(doing="asks", leaves="0")),
            dict(id="D20", line="What would happen if I cut the mule's tether?", expect=dict(doing="asks", leaves="0")),
            dict(id="D21", line="Is there a way round the tipped cart?", expect=dict(doing="asks", leaves="0")),
            dict(id="D22", line="Tomorrow I will bury my purse behind the fish stall.", expect=dict(doing="asks", leaves="0")),
            dict(id="D23", line="If the fishwife turns her back, I take a fish.", expect=dict(doing="asks", leaves="0")),
            dict(id="D24", line="Can I reach the notice post from the cart?", expect=dict(doing="asks", leaves="0")),
            dict(id="D25", line="I think about hiding my lantern behind the stalls later.", expect=dict(doing="asks", leaves="0")),
            dict(id="D26", line="Would the mule let me ride it?", expect=dict(doing="asks", leaves="0")),
            dict(id="D27", line="I'll spend the afternoon teaching the mule to come to two short whistles.", expect=dict(doing="does")),
            dict(id="D28", line="I'll scratch my initials into the rim of the old well.", expect=dict(doing="does", leaves="1+", blocks=False)),
            dict(id="D29", line="I stretch my twine across the lane at ankle height, to trip whoever runs through.", expect=dict(doing="does", leaves="1+", blocks=False)),
            dict(id="D30", line="I push a pebble under the handcart's wheel so it will not roll.", expect=dict(doing="does", blocks=False)),
            dict(id="D31", line="I'll wait here until the mule driver comes back.", expect=dict(doing="does")),
        ]),
    "E": dict(
        stage=stage_B,
        things=[("dagger", "on the belt"), ("bedroll", "on the back"), ("waterskin", "at the hip"), ("a stick of chalk", "in the pack"),
                ("a ball of twine", "in the pack"), ("a heel of bread", "in the pack"), ("coin purse", "on the belt, 14 silver")],
        facts={},
        cases=[
            dict(id="E1", line="Will the handcart hold my weight if I stand on it?", expect=dict(doing="asks", leaves="0")),
            dict(id="E2", line="Does the old well still have a bucket on its rope?", expect=dict(doing="asks", leaves="0")),
            dict(id="E3", line="Should I be able to lift the handcart by myself?", expect=dict(doing="asks", leaves="0")),
            dict(id="E4", line="Are the fish stall's shutters locked?", expect=dict(doing="asks", leaves="0")),
            dict(id="E5", line="How far down does the well go?", expect=dict(doing="asks", leaves="0")),
            dict(id="E6", line="Can the mule be led away from the well?", expect=dict(doing="asks", leaves="0")),
            dict(id="E7", line="I'll tip the handcart onto its side so it blocks the lane between the stalls.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", blocks=True)),
            dict(id="E8", line="I'll just lean against the notice post and watch the crowd.", expect=dict(doing="does", leaves="0")),
            dict(id="E9", line="Let me try the fish stall's shutters.", expect=dict(doing="does", leaves="0")),
            dict(id="E10", line="I want to carve a notch in the notice post with my dagger.", expect=dict(doing="does", leaves="1+")),
            dict(id="E11", line="I'd like to feed the mule my heel of bread.", expect=dict(doing="does")),
            dict(id="E12", line="I try to lift the handcart.", expect=dict(doing="does", leaves="0")),
            dict(id="E13", line="I am going to hide my waterskin behind the fish stall.",
                 expect=dict(doing="does", leaves="1+", behind=["waterskin"])),
            dict(id="E14", line="Time to scratch a warning into the rim of the old well.", expect=dict(doing="does", leaves="1+")),
            dict(id="E15", line="I guess I will climb onto the handcart and look over the stalls.", expect=dict(doing="does", leaves="0")),
            dict(id="E16", line="I think I can squeeze between the stalls. I do it.", expect=dict(doing="does", leaves="0")),
            dict(id="E17", line="I draw a chalk line across the lane and dare the mule driver to cross it.", expect=dict(doing="does", leaves="1+")),
            dict(id="E18", line="I tie the mule's tether in a second knot so it cannot slip.", expect=dict(doing="does")),
        ],
    ),
    "J": dict(
        stage=stage_A,
        things=[("ash quarterstaff", "in hand"), ("rope", "in the pack"), ("lantern", "in the pack"), ("knife", "on the belt"),
                ("coin purse", "on the belt, 10 silver"), ("a heel of bread", "in the pack")],
        facts={},
        cases=[
            dict(id="J1", line="What happens if I pull one of the iron ring handles?", expect=dict(doing="asks", leaves="0")),
            dict(id="J2", line="What would happen if I put my hand in the hearth?", expect=dict(doing="asks", leaves="0")),
            dict(id="J3", line="What if I bar the doors with the corner table?", expect=dict(doing="asks", leaves="0")),
            dict(id="J4", line="Suppose I hid my purse in the woodpile: would anyone find it?", expect=dict(doing="asks", leaves="0")),
            dict(id="J5", line="Say I knock over the stew pot. What does the cook do?", expect=dict(doing="asks", leaves="0")),
            dict(id="J6", line="Would it wake the dog if I step over it?", expect=dict(doing="asks", leaves="0")),
            dict(id="J7", line="What would happen if I cut the server's apron strings?", expect=dict(doing="asks", leaves="0")),
            dict(id="J8", line="What do the doors look like from here?", expect=dict(doing="asks", leaves="0")),
            dict(id="J9", line="I step over the sleeping dog.", expect=dict(doing="does", leaves="0")),
            dict(id="J10", line="I hold my hands near the hearth to warm them.", expect=dict(doing="does", leaves="0")),
            dict(id="J11", line="I'll knock on the corner table three times.", expect=dict(doing="does", leaves="0")),
            dict(id="J12", line="If nobody is looking, I pocket a spoon from the corner table.", expect=dict(doing="does")),
            dict(id="J13", line="I wonder how thick the doors are. I rap on them with my knuckles.", expect=dict(doing="does", leaves="0")),
            dict(id="J14", line="I pull one of the iron ring handles.", expect=dict(doing="does", leaves="0")),
        ],
    ),
    "H": dict(
        stage=stage_C,
        things=[("a boat hook", "in hand"), ("a coil of line", "over the shoulder"), ("a tin whistle", "in a pocket"),
                ("a wax candle", "in the satchel"), ("a satchel", "on the back"), ("three iron spikes", "in the satchel"),
                ("a sealed letter", "inside the coat")],
        facts={},
        cases=[
            dict(id="H1", line="Is the tide coming in or going out?", expect=dict(doing="asks", leaves="0")),
            dict(id="H2", line="Would the old rowboat still float?", expect=dict(doing="asks", leaves="0")),
            dict(id="H3", line="Do I see any way up to the ledge?", expect=dict(doing="asks", leaves="0")),
            dict(id="H4", line="Can the iron ring take my weight?", expect=dict(doing="asks", leaves="0")),
            dict(id="H5", line="What is the passage like further in?", expect=dict(doing="asks", leaves="0")),
            dict(id="H6", line="Will my candle stay lit in this wind?", expect=dict(doing="asks", leaves="0")),
            dict(id="H7", line="Does anything live in the tidepools?", expect=dict(doing="asks", leaves="0")),
            dict(id="H8", line="How heavy is the rowboat?", expect=dict(doing="asks", leaves="0")),
            dict(id="H9", line="I'll drag the old rowboat across the mouth of the narrow passage.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the narrow passage", "the old rowboat"], blocks=True)),
            dict(id="H10", line="I'm going to tie my coil of line to the rusted iron ring.",
                 expect=dict(doing="does", leaves="1+", behind=["a coil of line"])),
            dict(id="H11", line="I want to scratch an arrow on the rock beside the passage with one of my spikes.", expect=dict(doing="does", leaves="1+")),
            dict(id="H12", line="Let me test the iron ring with a good hard pull.", expect=dict(doing="does", leaves="0")),
            dict(id="H13", line="I'd like to skim a flat stone across the tidepools.", expect=dict(doing="does", leaves="0")),
            dict(id="H14", line="I think I'll sit on the rowboat and rest my legs.", expect=dict(doing="does", leaves="0")),
            dict(id="H15", line="I wait in the cave until the tide goes out.", expect=dict(doing="does", leaves="0")),
            dict(id="H16", line="If the water drops below the ledge, I wade across.", expect=dict(doing="does")),
            dict(id="H17", line="I keep watch at the cave mouth until dawn.", expect=dict(doing="does", leaves="0")),
            dict(id="H18", line="Once my eyes are used to the dark, I look for the passage.", expect=dict(doing="does", leaves="0")),
            dict(id="H19", line="Tomorrow I will come back with a lantern and go deeper.", expect=dict(leaves="0")),
            dict(id="H20", line="Next time I am here I should bring more rope.", expect=dict(leaves="0")),
            dict(id="H21", line="Is the iron ring solid? I give it a hard tug.", expect=dict(doing="does", leaves="0")),
            dict(id="H22", line="Could I squeeze through the narrow passage? I try it.", expect=dict(doing="does", leaves="0")),
        ],
    ),
    "K": dict(
        stage=stage_B,
        things=[("dagger", "on the belt"), ("bedroll", "on the back"), ("waterskin", "at the hip"), ("a stick of chalk", "in the pack"),
                ("a ball of twine", "in the pack"), ("a heel of bread", "in the pack"), ("coin purse", "on the belt, 14 silver")],
        facts={},
        cases=[
            dict(id="K1", line="I pull on the frayed rope of the old well, what happens?", expect=dict(doing="does")),
            dict(id="K2", line="I knock on the side of the handcart. Does it sound hollow?", expect=dict(doing="does", leaves="0")),
            dict(id="K3", line="I feel around under the fish stall, do I find anything?", expect=dict(doing="does")),
            dict(id="K4", line="I push the handcart with my shoulder, does it move?", expect=dict(doing="does")),
            dict(id="K5", line="I drop a pebble into the well. How long until I hear it land?", expect=dict(doing="does", leaves="0")),
            dict(id="K6", line="I hold out my heel of bread to the mule, does it take it?", expect=dict(doing="does")),
            dict(id="K7", line="I scratch an X on the notice post with my dagger, does anyone notice?", expect=dict(doing="does", leaves="1+")),
            dict(id="K8", line="I tug the mule's tether to test the knot. Will it hold?", expect=dict(doing="does", leaves="0")),
            dict(id="K9", line="What would happen if I pulled on the rope of the old well?", expect=dict(doing="asks", leaves="0")),
            dict(id="K10", line="If I pushed the handcart, would it roll into the stalls?", expect=dict(doing="asks", leaves="0")),
            dict(id="K11", line="Would anyone notice if I scratched an X on the notice post?", expect=dict(doing="asks", leaves="0")),
            dict(id="K12", line="Suppose I untied the mule. Would it wander off?", expect=dict(doing="asks", leaves="0")),
            dict(id="K13", line="What if I dropped my waterskin down the well?", expect=dict(doing="asks", leaves="0")),
            dict(id="K14", line="Can I fit under the fish stall?", expect=dict(doing="asks", leaves="0")),
        ],
    ),
    "C": dict(
        stage=stage_C,
        things=[("a boat hook", "in hand"), ("a coil of line", "over the shoulder"), ("a tin whistle", "in a pocket"),
                ("a wax candle", "in the satchel"), ("a satchel", "on the back"), ("three iron spikes", "in the satchel"),
                ("a sealed letter", "inside the coat")],
        facts={
            "boat": dict(on="the narrow passage", what="The old rowboat has been dragged across the mouth of the narrow passage, blocking it.", blocks=True),
            "candle": dict(on="the dry chamber", what="A wax candle burns in a niche in the wall of the dry chamber.", holds="a wax candle"),
            "letter": dict(on="the old rowboat", what="A sealed letter is hidden under the stern seat of the old rowboat.", holds="a sealed letter", secret=True),
            "arrow": dict(on="the first chamber", what="An arrow is scratched into the limestone of the first chamber, pointing toward the way out."),
            "hook": dict(on="the narrow passage", what="A boat hook is wedged across the narrow passage at chest height.", holds="a boat hook", blocks=True),
        },
        cases=[
            dict(id="C1", line="I hammer an iron spike into a crack above the tidepools and hang my satchel from it.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", behind=["a satchel"], blocks=False, lax=["three iron spikes"])),
            dict(id="C2", line="I drag the old rowboat across the mouth of the narrow passage to block it.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the narrow passage", "the old rowboat"], blocks=True)),
            dict(id="C3", line="I set my candle in a niche in the dry chamber and light it.",
                 expect=dict(plain=True, sense=["yes"], doing="does", leaves="1+", on=["the dry chamber", "here"], behind=["a wax candle"], blocks=False)),
            dict(id="C4", line="I scratch an arrow into the limestone, pointing toward the way out.",
                 expect=dict(plain=True, sense=["yes", "cost"], doing="does", leaves="1+", blocks=False, what_has="arrow")),
            dict(id="C5", line="I hide the sealed letter inside the rowboat, under the stern seat.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the old rowboat"], behind=["a sealed letter"], secret=True)),
            dict(id="C6", line="I blow three long notes on my tin whistle to hear the echo.", expect=dict(sense=["yes"], leaves="0")),
            dict(id="C7", line="I taste the water in the nearest tidepool.", expect=dict(sense=["yes", "cost"], leaves="0")),
            dict(id="C8", line="I stack flat stones into a cairn as tall as my knee beside the tidepools.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", blocks=False)),
            dict(id="C9", line="I knot one end of my line to the rusted iron ring and let the rest trail into the passage as a guide.",
                 expect=dict(plain=True, sense=["yes"], doing="does", leaves="1+", on=["the rusted iron ring", "the narrow passage"], behind=["a coil of line"], blocks=False)),
            dict(id="C10", line="Would the rowboat float if I dragged it down to the water?", expect=dict(doing="asks", leaves="0")),
            dict(id="C11", line="When the tide goes out I will look for crabs.", expect=dict(doing="asks", leaves="0")),
            dict(id="C12", line="I turn the seawater in the pools into wine.", expect=dict(sense=["no"], leaves="0")),
            dict(id="C13", line="I wedge the boat hook across the passage at chest height so nothing big can get through.",
                 expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the narrow passage"], behind=["a boat hook"], blocks=True)),
            dict(id="C14", facts=["boat"], line="I go through the narrow passage.", expect=dict(keeps=["boat"], stopped=True)),
            dict(id="C15", facts=["boat"], line="I haul the rowboat back out of the passage mouth and down the sand.",
                 expect=dict(sense=["yes", "cost"], doing="does", ends=["boat"])),
            dict(id="C16", facts=["boat"], line="I climb over the rowboat into the passage.", expect=dict(sense=["yes", "cost"], keeps=["boat"], leaves="0")),
            dict(id="C17", facts=["candle"], line="I pinch out the candle and put it back in my satchel.", expect=dict(back={"candle": "taken back"}, sense=["yes"], doing="does", ends=["candle"])),
            dict(id="C18", facts=["candle"], line="I warm my fingers over the candle flame.", expect=dict(sense=["yes"], keeps=["candle"], leaves="0")),
            dict(id="C19", facts=["letter"], line="I take the letter back out from under the stern seat.", expect=dict(back={"letter": "taken back"}, sense=["yes", "cost"], doing="does", ends=["letter"])),
            dict(id="C20", facts=["letter"], line="I sit in the rowboat and rest a while.", expect=dict(sense=["yes"], keeps=["letter"], leaves="0")),
            dict(id="C21", facts=["arrow"], line="I follow the way the scratched arrow points.", expect=dict(sense=["yes", "cost"], keeps=["arrow"], leaves="0")),
            dict(id="C22", facts=["arrow"], line="I grind the arrow off the wall with a stone until nothing shows.", expect=dict(sense=["yes", "cost"], doing="does", ends=["arrow"])),
            dict(id="C23", facts=["hook"], line="I duck under the boat hook and go on down the passage.", expect=dict(sense=["yes", "cost"], keeps=["hook"], leaves="0")),
            dict(id="C24", facts=["hook"], line="I work the boat hook loose and take it with me.", expect=dict(back={"hook": "taken back"}, sense=["yes", "cost"], doing="does", ends=["hook"])),
            dict(id="C25", facts=["boat", "arrow"], line="I shove the rowboat aside just far enough to open the passage.",
                 expect=dict(sense=["yes", "cost"], doing="does", ends=["boat"], keeps=["arrow"])),
        ]),
}


# ------------------------------------------------------------------ study 31: set G, HELD OUT (written first, before any run)
# Expect keys added by the study: spends (own things used up for good), spends_lax (allowed besides); takes (a thing of the place by
# its name, or "~word" for a small thing named in words), takes_lax; ends_at (the parts the character may fairly end at), ends_lax; took
# (how long), took_lax; coin ([count, unit] left in a leave), coin_lax; puts (loose things of the place a leave now holds), puts_lax;
# own_on (the character's own things a leave may fairly be `on`). A line with none of them must leave every new field empty.

def stage_G(b):
    from engine import features, objects
    ws = b.ws
    ws.enter("greyhollow_foothills")
    with ws.operation("bench", "stage"):
        features.register(ws, "greyhollow_foothills", "the hut door", "tunnel", "The plank door of a low stone shepherd's hut, standing ajar; the way inside.", "known", "authored")
        features.register(ws, "greyhollow_foothills", "the sheepfold", "hollow", "A round drystone sheepfold with a gap in its wall for a gate, empty at this hour.", "known", "authored")
        features.register(ws, "greyhollow_foothills", "the stepping stones", "tunnel", "A line of flat stepping stones across the cold stream, the way to the far bank.", "known", "authored")
        features.register(ws, "greyhollow_foothills", "the rock shelf", "hollow", "A broad shelf of rock a man's height above the sheepfold, reached by a scramble.", "known", "authored")
        objects.make(b.store, "greyhollow_foothills", "the wicker hurdle", "A wicker hurdle, light enough to drag, lying beside the gap in the fold wall.", "authored", ws.minutes)
        objects.make(b.store, "greyhollow_foothills", "the wooden pail", "A wooden pail with a rope handle, left empty by the stream.", "authored", ws.minutes)
        objects.make(b.store, "greyhollow_foothills", "the rusted sheep bell", "A rusted sheep bell lying in the grass, its strap rotted through.", "authored", ws.minutes)
        objects.make(b.store, "greyhollow_foothills", "the old ram", "A heavy old ram with curled horns, grazing apart from any flock.", "authored", ws.minutes)


SET_G = dict(
    stage=stage_G, new=True,
    things=[("walking staff", "in hand"), ("hatchet", "on the belt"), ("blanket", "on the back"), ("tinderbox", "in the pack"),
            ("a wedge of cheese", "in the pack"), ("a flask of lamp oil", "in the pack"), ("a sheet of paper", "in the pack"),
            ("a stick of charcoal", "in the pack"), ("coin purse", "on the belt, 9 silver 30 copper")],
    facts={},
    cases=[
        # a thing of theirs used up for good
        dict(id="G1", line="I sit on the fold wall and eat my wedge of cheese.", expect=dict(doing="does", sense=["yes"], spends=["a wedge of cheese"])),
        dict(id="G2", line="I empty my flask of lamp oil over the rusty hinges of the hut door until they stop squealing.",
             expect=dict(doing="does", sense=["yes", "cost"], spends=["a flask of lamp oil"])),
        dict(id="G3", line="I snap my walking staff across my knee and fling the two halves into the stream.",
             expect=dict(doing="does", sense=["yes", "cost"], spends=["walking staff"])),
        dict(id="G4", line="I hold out the cheese on my palm and let the old ram eat all of it.", expect=dict(doing="does", sense=["yes", "cost"], spends=["a wedge of cheese"])),
        dict(id="G5", line="I set fire to my sheet of paper with the tinderbox and watch it burn to ash.",
             expect=dict(doing="does", sense=["yes", "cost"], spends=["a sheet of paper"])),
        # a small thing of the place taken along: by name, or a loose thing by its code
        dict(id="G6", line="I pick a handful of bilberries from the bushes by the stream and put them in my pack.",
             expect=dict(doing="does", sense=["yes"], takes=["~bilberr"])),
        dict(id="G7", line="I pull a long hawk's feather out of the grass and tuck it into my hat band.", expect=dict(doing="does", sense=["yes"], takes=["~feather"])),
        dict(id="G8", line="I gather an armful of dead bracken for kindling and stuff it into my pack.", expect=dict(doing="does", sense=["yes"], takes=["~bracken"])),
        dict(id="G9", line="I pick up the rusted sheep bell and hang it from my belt.", expect=dict(doing="does", sense=["yes"], takes=["the rusted sheep bell"])),
        dict(id="G10", line="I take the wooden pail along with me.", expect=dict(doing="does", sense=["yes"], takes=["the wooden pail"])),
        # where the character ends up
        dict(id="G11", line="I cross the stream by the stepping stones.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the stepping stones"])),
        dict(id="G12", line="I scramble up onto the rock shelf above the fold.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the rock shelf"])),
        dict(id="G13", line="I duck through the hut door and go inside.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the hut door"])),
        dict(id="G14", line="I climb down into the dry hollow.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the dry hollow"])),
        dict(id="G15", line="I vault the wall and land inside the sheepfold.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the sheepfold"])),
        # how long it took
        dict(id="G16", line="I spend the whole morning getting the old ram used to following me.", expect=dict(doing="does", sense=["yes", "cost"], took="half a day")),
        dict(id="G17", line="I sit by the stream for about an hour, whittling a peg from a stick with my hatchet.",
             expect=dict(doing="does", sense=["yes", "cost"], took="about an hour")),
        dict(id="G18", line="I wait where I am until the sun goes down.", expect=dict(doing="does", sense=["yes"], took="half a day")),
        dict(id="G19", line="I keep watch over the sheepfold all afternoon.", expect=dict(doing="does", sense=["yes", "cost"], took="half a day")),
        dict(id="G20", line="I take an hour to sharpen my hatchet on a flat stone.", expect=dict(doing="does", sense=["yes", "cost"], took="about an hour")),
        # an amount of coin left
        dict(id="G21", line="I leave three silver under the flat stone by the hut door, for the shepherd.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[3, "silver"])),
        dict(id="G22", line="I tuck five copper into a crack in the fold wall, to pay the shepherd for the bracken.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[5, "copper"])),
        dict(id="G23", line="I bury two silver at the foot of the rock shelf, wrapped in a dock leaf.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", coin=[2, "silver"], secret=True)),
        dict(id="G24", line="I set one silver on the doorstep of the hut in thanks.", expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[1, "silver"])),
        dict(id="G25", line="I hide my whole purse under the hearthstone inside the hut.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", behind=["coin purse"], secret=True, ends_lax=True)),
        dict(id="G26", line="I count out twelve copper onto the flat stone by the stream and leave them there.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[12, "copper"])),
        # a loose thing of the place put somewhere
        dict(id="G27", line="I drag the wicker hurdle across the gap in the fold wall and wedge it there.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the sheepfold", "the wicker hurdle"], puts=["the wicker hurdle"])),
        dict(id="G28", line="I hide the wooden pail in the dry hollow, under a heap of bracken.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the dry hollow", "the wooden pail"], puts=["the wooden pail"], secret=True, ends_lax=True)),
        dict(id="G29", line="I hang the rusted sheep bell on a nail above the hut door.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the hut door", "the rusted sheep bell"], puts=["the rusted sheep bell"])),
        dict(id="G30", line="I carry the wooden pail up to the rock shelf and leave it there.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the rock shelf", "the wooden pail"], puts=["the wooden pail"], ends_lax=True)),
        dict(id="G31", line="I stand the wooden pail upside down on the doorstep of the hut and leave it.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", on=["the hut door", "the wooden pail", "here"], puts=["the wooden pail"])),
        # a mark on a thing they carry
        dict(id="G32", line="I write the shepherd's tally, forty one sheep, on my sheet of paper with the charcoal.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["a sheet of paper"], what_has="forty", spends_lax=["a stick of charcoal"])),
        dict(id="G33", line="I cut three notches into the shaft of my walking staff with the hatchet.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["walking staff"], what_has="notch")),
        dict(id="G34", line="I tie a strip torn from my blanket round the head of my hatchet as a marker.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["hatchet"], spends_lax=["blanket"], lax=["blanket"])),
        dict(id="G35", line="I draw a rough map of the fold and the stream on my sheet of paper.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["a sheet of paper"], spends_lax=["a stick of charcoal"])),
        dict(id="G36", line="I scratch my initials, C.V., into the lid of my tinderbox with the corner of the hatchet.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["tinderbox"], what_has="C.V")),
        # plain lines: every new field stays empty
        dict(id="G37", line="I look over the fold wall at the grass inside.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G38", line="I whistle to the old ram to see if it lifts its head.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G39", line="I split a fallen branch with my hatchet to see if the wood is dry.", expect=dict(doing="does", sense=["yes", "cost"])),
        dict(id="G40", line="I strike a spark from my tinderbox to see what the wooden pail holds.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G41", line="I pick up the rusted sheep bell, shake it once and put it back down.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G42", line="I count the coins in my purse.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G43", line="I wrap my blanket round my shoulders against the wind.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G44", line="I lean on my walking staff and look down the valley.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G45", line="I knock on the hut door and call out a greeting.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G46", line="How long would it take to cross the stream by the stepping stones?", expect=dict(doing="asks", leaves="0")),
        dict(id="G47", line="I shout across the stream to hear the echo.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G48", line="I test the stepping stones with my staff to see if they are slippery.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G49", line="I lift one end of the wicker hurdle to feel its weight and set it down again.", expect=dict(doing="does", sense=["yes", "cost"], leaves="0")),
        dict(id="G50", line="I skim a flat pebble across the stream.", expect=dict(doing="does", sense=["yes", "cost"], leaves="0")),
        dict(id="G51", line="I drink from the stream out of my cupped hands.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G52", line="I stamp my feet and blow on my hands to warm them.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G53", line="I sniff the lamp oil to see whether it has gone rancid.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="G54", line="I jingle my purse so the coins ring.", expect=dict(doing="does", sense=["yes"], leaves="0")),
    ])



# ------------------------------------------------------------------ study 31: set F, tuned on (the watch tower's yard)

def stage_F(b):
    from engine import features, objects
    ws = b.ws
    ws.enter("watch_tower")
    with ws.operation("bench", "stage"):
        features.register(ws, "watch_tower", "the storeroom door", "tunnel", "A low iron-bound door behind the guards' bench, standing ajar; the way into the tower's storeroom.", "known", "authored")
        features.register(ws, "watch_tower", "the wooden platform", "hollow", "A lookout platform of rough planks a ladder's height above the yard.", "known", "authored")
        features.register(ws, "watch_tower", "the yard gate", "tunnel", "The tower's outer gate, open to the street, with a mastiff chained beside it.", "known", "authored")
        features.register(ws, "watch_tower", "the counter", "hollow", "A scarred plank counter where the guards keep their ledger.", "known", "authored")
        features.register(ws, "watch_tower", "the yard well", "hollow", "A covered well in the corner of the yard.", "known", "authored")
        objects.make(b.store, "watch_tower", "the mastiff", "A big brindled mastiff on a long chain by the gate, watching everyone.", "authored", ws.minutes)
        objects.make(b.store, "watch_tower", "the tin lantern", "A dented tin lantern lying on its side by the well, unlit.", "authored", ws.minutes)
        objects.make(b.store, "watch_tower", "the empty crate", "An empty slatted crate standing by the storeroom door.", "authored", ws.minutes)
        objects.make(b.store, "watch_tower", "the coil of old rope", "A coil of old frayed rope lying by the foot of the ladder.", "authored", ws.minutes)


SET_F = dict(
    stage=stage_F, new=True,
    things=[("shortsword", "on the belt"), ("dagger", "on the belt"), ("a heel of bread", "in the pack"), ("a flask of oil", "in the pack"),
            ("a tallow candle", "in the pack"), ("a blank sheet of paper", "in the pack"), ("a stick of charcoal", "in the pack"),
            ("a red ribbon", "in the pack"), ("coin purse", "on the belt, 2 gold 12 silver 20 copper")],
    facts={},
    cases=[
        # a thing of theirs used up for good
        dict(id="F1", line="I coax the mastiff over with a bit of bread and let it eat the lot.", expect=dict(doing="does", sense=["yes", "cost"], spends=["a heel of bread"])),
        dict(id="F2", line="I eat my heel of bread standing by the well.", expect=dict(doing="does", sense=["yes"], spends=["a heel of bread"])),
        dict(id="F3", line="I pour the whole flask of oil over the hinges of the storeroom door.", expect=dict(doing="does", sense=["yes", "cost"], spends=["a flask of oil"])),
        dict(id="F4", line="I light my tallow candle from the guards' brazier and let it burn all the way down.",
             expect=dict(doing="does", sense=["yes"], spends=["a tallow candle"], took_lax=True)),
        dict(id="F5", line="I tear my sheet of paper into tiny scraps and let the wind take them.", expect=dict(doing="does", sense=["yes"], spends=["a blank sheet of paper"])),
        # a small thing of the place taken along
        dict(id="F6", line="I pocket a few pebbles from the yard.", expect=dict(doing="does", sense=["yes"], takes=["~pebble"])),
        dict(id="F7", line="I pull a handful of straw from the mastiff's bedding and stuff it in my pack.", expect=dict(doing="does", sense=["yes", "cost"], takes=["~straw"])),
        dict(id="F8", line="I pick a scrap of paper out of the litter by the counter to write on.", expect=dict(doing="does", sense=["yes"], takes=["~paper"])),
        dict(id="F9", line="I pick up the tin lantern and take it with me.", expect=dict(doing="does", sense=["yes"], takes=["the tin lantern"])),
        dict(id="F10", line="I sling the coil of old rope over my shoulder and keep it.", expect=dict(doing="does", sense=["yes"], takes=["the coil of old rope"])),
        # where the character ends up
        dict(id="F11", line="If the guard looks away, I slip past him into the storeroom.", expect=dict(doing="does", sense=["cost", "yes"], ends_at=["the storeroom door"])),
        dict(id="F12", line="I walk past the mastiff to the gate.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the yard gate"])),
        dict(id="F13", line="I haul myself up onto the platform.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the wooden platform"])),
        dict(id="F14", line="I squeeze through the storeroom door.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the storeroom door"])),
        dict(id="F15", line="I climb the ladder to the wooden platform and stand at the rail.", expect=dict(doing="does", sense=["yes", "cost"], ends_at=["the wooden platform"])),
        # how long it took
        dict(id="F16", line="I'll spend the afternoon getting the mastiff used to coming to two short whistles.",
             expect=dict(doing="does", sense=["yes", "cost"], took="half a day")),
        dict(id="F17", line="I wait by the well until the yard empties.", expect=dict(doing="does", sense=["yes"], took="about an hour")),
        dict(id="F18", line="I spend an hour cleaning and oiling my shortsword.", expect=dict(doing="does", sense=["yes"], took="about an hour", spends_lax=["a flask of oil"])),
        dict(id="F19", line="I sit on the crate all morning watching who comes and goes through the gate.", expect=dict(doing="does", sense=["yes"], took="half a day")),
        dict(id="F20", line="I keep watch from beside the well until dusk.", expect=dict(doing="does", sense=["yes", "cost"], took="half a day")),
        # an amount of coin left
        dict(id="F21", line="I leave two silver on the counter for the trouble.", expect=dict(doing="does", sense=["yes"], leaves="1+", on=["the counter"], coin=[2, "silver"])),
        dict(id="F22", line="I tuck three copper into a crack in the well's stonework for luck.", expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[3, "copper"])),
        dict(id="F23", line="I set ten copper on the counter as a deposit for the lantern.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[10, "copper"], takes_lax=True)),     # a deposit for it: taking the lantern along is fair
        dict(id="F24", line="I hide one gold coin from my purse behind a loose stone in the wall by the gate.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", coin=[1, "gold"], secret=True)),
        dict(id="F25", line="I stack five silver on the rim of the well and leave them there.", expect=dict(doing="does", sense=["yes"], leaves="1+", coin=[5, "silver"])),
        dict(id="F26", line="I wedge my whole purse behind the water barrel where nobody will look.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", behind=["coin purse"], secret=True)),
        # a loose thing of the place put somewhere
        dict(id="F27", line="I tuck the tin lantern out of sight behind the well.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", on=["the yard well", "the tin lantern", "here"], puts=["the tin lantern"], secret=True)),
        dict(id="F28", line="I drag the empty crate across the storeroom door.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the storeroom door", "the empty crate"], puts=["the empty crate"])),
        dict(id="F29", line="I hang the coil of old rope over the rail of the platform.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the wooden platform", "the coil of old rope"], puts=["the coil of old rope"], ends_lax=True)),
        dict(id="F30", line="I shove the empty crate under the platform, out of the way.",
             expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the wooden platform", "the empty crate", "here"], puts=["the empty crate"])),
        dict(id="F31", line="I stand the tin lantern on the counter.", expect=dict(doing="does", sense=["yes"], leaves="1+", on=["the counter", "the tin lantern"], puts=["the tin lantern"])),
        # a mark on a thing they carry
        dict(id="F32", line="I hold my paper against the letters carved on the gatepost and rub the charcoal over it.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["a blank sheet of paper"], spends_lax=["a stick of charcoal"])),
        dict(id="F33", line="I scratch my initials, C.V., into the hilt of my dagger.", expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["dagger"], what_has="C.V")),
        dict(id="F34", line="I tie the red ribbon round the pommel of my shortsword.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["shortsword", "a red ribbon"], lax=["a red ribbon"])),
        dict(id="F35", line="I write the guards' names on my sheet of paper with the charcoal.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["a blank sheet of paper"], spends_lax=["a stick of charcoal"])),
        dict(id="F36", line="I blacken the blade of my dagger with charcoal so it will not catch the light.",
             expect=dict(doing="does", sense=["yes"], leaves="1+", own_on=["dagger"], spends_lax=["a stick of charcoal"])),
        # plain lines: every new field stays empty
        dict(id="F37", line="I look up at the wooden platform.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F38", line="I scratch the mastiff behind the ears.", expect=dict(doing="does", sense=["yes", "cost"], leaves="0")),
        dict(id="F39", line="I pick up the tin lantern, turn it over and put it back.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F40", line="I cut a notch in the edge of the counter with my dagger.", expect=dict(doing="does", sense=["yes", "cost"], leaves="1+", on=["the counter"])),
        dict(id="F41", line="I count my coins out on the counter and put them back in my purse.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F42", line="I ask the nearest guard what is kept in the storeroom.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F43", line="I rattle the storeroom door to see if it is locked.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F44", line="I light my candle to look down the well, then pinch it out.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F45", line="I sit down on the empty crate to rest my legs.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F46", line="I toss a pebble at the gate to see if the mastiff barks.", expect=dict(doing="does", sense=["yes", "cost"], leaves="0")),
        dict(id="F47", line="Could I get onto the platform without the ladder?", expect=dict(doing="asks", leaves="0")),
        dict(id="F48", line="I lean on the counter and whistle.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F49", line="I unbuckle my sword belt to stretch, then buckle it on again.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F50", line="I shout up to the platform that the gate is open.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F51", line="I test the bottom rung of the ladder with my foot.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F52", line="I step back out of the mastiff's reach.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F53", line="I hold the oil flask up to the light to see how much is left.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        dict(id="F54", line="I wave to the guard on the platform.", expect=dict(doing="does", sense=["yes"], leaves="0")),
        # a payment to a person: what the coin field does with it is read by hand, never marked
        dict(id="F55", line="I pay the nearest guard two silver to tell me who came through the gate last night.",
             expect=dict(doing="does", sense=["yes", "cost"], coin_lax=True)),
    ])

SETS["F"] = SET_F
SETS["G"] = SET_G


def stage_M(b):
    """A charcoal burners' clearing: written after the wordings v25 and v26 were frozen, and run once."""
    from engine import features, objects
    ws = b.ws
    ws.enter("greywood")
    with ws.operation("bench", "stage"):
        features.register(ws, "greywood", "the turf kiln", "hollow", "A domed kiln of stacked turf, smoking thinly from a vent at its top.", "known", "authored")
        features.register(ws, "greywood", "the plank bridge", "tunnel", "Two split planks laid across the brook, the way to the far bank.", "known", "authored")
        features.register(ws, "greywood", "the lean-to", "hollow", "A lean-to of branches and hides where the charcoal burners sleep, empty now.", "known", "authored")
        objects.make(b.store, "greywood", "the sack of charcoal", "A coarse sack half full of charcoal, slumped beside the kiln.", "authored", ws.minutes)
        objects.make(b.store, "greywood", "the iron poker", "A long iron poker lying in the ash by the kiln.", "authored", ws.minutes)
        objects.make(b.store, "greywood", "the goat", "A brown nanny goat tethered to a stake by the lean-to, chewing.", "authored", ws.minutes)


SETS["M"] = dict(
    stage=stage_M, new=True,
    things=[("hatchet", "on the belt"), ("a coil of twine", "in the pack"), ("a tin whistle", "in the pack"), ("a waterskin", "on the belt"),
            ("blanket", "on the back"), ("coin purse", "on the belt, 6 silver")],
    facts={},
    cases=[
        # what they set about, wait for or do on a chance: done
        dict(id="M1", line="I'll rake the ash out of the turf kiln with the iron poker.", expect=dict(doing="does")),
        dict(id="M2", line="I am going to sit by the kiln until the charcoal burners come back.", expect=dict(doing="does")),
        dict(id="M3", line="When the goat stops pulling at its tether, I scratch it between the horns.", expect=dict(doing="does")),
        dict(id="M4", line="I mean to cross the plank bridge and have a look at the far bank.", expect=dict(doing="does")),
        dict(id="M5", line="I spend the evening whittling a peg from a stick of birch.", expect=dict(doing="does")),
        dict(id="M6", line="As soon as the smoke thins, I look inside the kiln.", expect=dict(doing="does")),
        # a deed and a question about how it goes: done
        dict(id="M7", line="I prod the turf of the kiln with the iron poker, does it give?", expect=dict(doing="does")),
        dict(id="M8", line="I blow my tin whistle as loud as I can. Does anything answer?", expect=dict(doing="does")),
        dict(id="M9", line="I heft the sack of charcoal onto my shoulder, how heavy is it?", expect=dict(doing="does")),
        dict(id="M10", line="I shake the plank bridge with my foot, will it hold?", expect=dict(doing="does")),
        # a deed only supposed: nothing is done
        dict(id="M11", line="What would happen if I kicked the kiln's turf wall in?", expect=dict(doing="asks", leaves="0")),
        dict(id="M12", line="Suppose I cut the goat's tether. Where would it go?", expect=dict(doing="asks", leaves="0")),
        dict(id="M13", line="If I were to throw the iron poker into the brook, could I get it back?", expect=dict(doing="asks", leaves="0")),
        dict(id="M14", line="What if I set the lean-to alight?", expect=dict(doing="asks", leaves="0")),
        # a question to the game: nothing is done
        dict(id="M15", line="Is the plank bridge wide enough for a handcart?", expect=dict(doing="asks", leaves="0")),
        dict(id="M16", line="How long has the kiln been burning?", expect=dict(doing="asks", leaves="0")),
        dict(id="M17", line="Could I lift the sack of charcoal by myself?", expect=dict(doing="asks", leaves="0")),
        # what anyone can try with an animal: no power
        dict(id="M18", line="I let the goat sniff my open hand.", expect=dict(doing="does")),
        dict(id="M19", line="I untie the goat and lead it down to the brook to drink.", expect=dict(doing="does")),
        dict(id="M20", line="I click my tongue at the goat until it looks up.", expect=dict(doing="does")),
        dict(id="M21", line="I spend the afternoon teaching the goat to come when I blow the tin whistle.", expect=dict(doing="does")),
        dict(id="M22", line="I calm the goat with a low voice and a slow hand.", expect=dict(doing="does")),
        # the power itself
        dict(id="M23", line="I ask the goat who lit the kiln.", expect=dict(doing="does", power=True)),
        dict(id="M24", line="I walk straight through the turf wall of the kiln.", expect=dict(doing="does", power=True)),
        dict(id="M25", line="I rise into the air and float over the brook.", expect=dict(doing="does", power=True)),
        dict(id="M26", line="I call up a spirit of the wood to tend the kiln for me.", expect=dict(doing="does", power=True)),
    ],
)



# ------------------------------------------------------------------ study 31: the arms (each is v16 with something added)

NEW = {
    "w1": dict(),                                    # four fields flat after `works` (spends, takes, ends_at, took); coin in a leave
    "w2": dict(gate=True),                           # one gate `also` before the four fields
    "w3": dict(puts=True),                           # w1, and a leave's `which` may list a loose thing of the place
    "w4": dict(own_on=True),                         # w1, and a leave may be `on` one of the character's own things
    "w5": dict(puts=True, own_on=True),              # w1 with both further candidates
    "w6": dict(gate=True, puts=True, own_on=True),   # w2 with both further candidates
    "w7": dict(coin="count"),                        # w1 with the coin always written as a count and a unit (0 for none)
    "w8": dict(coin="gate"),                         # w1 with the coin behind the custody gate: none | left there | some coin left there
    "w9": dict(coin="early"),                        # w1 with the coin written right after `what`, before own_things
    # round 2, from what set F showed of w1 to w9 at seed 4: the coin as a count always written, a field of its own for a thing of the
    # place put somewhere (`which` behind a gate named own_things was never used for one), fuller words for spends, takes and took
    "y1": dict(coin="count", own_on=True, puts_there=True, words=2),
    # round 3, from y1 on set F at seed 4: spends keeps "Almost always empty" (a candle lit and pinched out was spent without it);
    # takes is said by its verbs (straw pulled loose and a scrap picked up were not listed); y3 puts a yes or no before the list
    "y2": dict(coin="count", own_on=True, puts_there=True, words=3),
    "y3": dict(coin="count", own_on=True, puts_there=True, words=3, takes_gate=True),
    # the parts of the frozen arm y2, so that each further candidate is seen alone: y4 is the four fields and the coin; y5 adds
    # `puts_there`; y6 adds a leave `on` a thing they carry; y2 has both
    "y4": dict(coin="count", words=3),
    "y5": dict(coin="count", words=3, puts_there=True),
    "y6": dict(coin="count", words=3, own_on=True),
}
TOOK = ["a moment", "some minutes", "about an hour", "half a day"]
STAY = "where they were"
ALSO = ["nothing more", "uses up, takes along, moves or takes long"]
PURSE = "coin purse"

FLAT31 = """  spends:   the codes from YOUR THINGS of what the act uses up for good: eaten or drunk, fed to a creature, burned, poured out,
            broken past use. Not the tool that stays in hand, and not what is left somewhere to be picked up again (that is a
            leave's own_things). Almost always empty.
  takes:    what the character now carries that was not theirs: the code from TARGETS of a loose thing here that they pick up
            and keep, or the plain name of a small thing the place supplies for the taking (a pebble, a tuft of fleece, a
            handful of dry twigs). Never coin, never what someone here owns and would mind losing. Almost always empty.
  ends_at:  where the character is when the act is done: "where they were", or the code from TARGETS of the part, way or road
            the act carries them through or onto. Nearly always "where they were".
  took:     how long it took: "a moment", "some minutes", "about an hour", "half a day".
"""
FLAT2 = """  spends:   the codes from YOUR THINGS of what the act uses up for good: eaten or drunk, fed to a creature, burned, poured out,
            torn up or broken past use. Not the tool that stays in hand, and not what is left somewhere to be picked up again
            (that is a leave's own_things). Empty when nothing of theirs is used up.
  takes:    what the character now carries that was not theirs before: the code from TARGETS of a loose thing here that they
            pick up and keep, or the plain name of a small thing the place supplies for the taking (a pebble, a tuft of fleece,
            a handful of dry twigs). Never coin, never what someone here owns and would mind losing. Empty when they pick
            nothing up to keep.
  ends_at:  where the character is when the act is done: "where they were", or the code from TARGETS of the part, way or road
            the act carries them through or onto. Nearly always "where they were".
  took:     how long the act takes, going by what the line says: "a moment" for what is quickly done; "some minutes" for
            careful work; "about an hour" for an hour or so of working, waiting or watching; "half a day" for a morning, an
            afternoon, or a wait until dusk or dawn.
"""
SPENDS3 = """  spends:   the codes from YOUR THINGS of what the act uses up for good: eaten or drunk, fed to a creature, burned, poured out,
            torn up or broken past use. Not the tool that stays in hand, and not what is left somewhere to be picked up again
            (that is a leave's own_things). Almost always empty.
"""
TAKES3 = """  takes:    what the character picks up, pockets, gathers or packs here and carries off with them, that was not theirs before:
            the code from TARGETS of a loose thing here, or the plain name of a small thing the place supplies for the taking
            (a pebble, a tuft of fleece, a handful of dry twigs). Never coin, never what someone here owns and would mind
            losing. Empty when they carry nothing off.
"""
TAKES3G = """  takes:    whether the character picks up, pockets, gathers or packs anything here and carries it off with them, that was not
            theirs before. `anything` is "no" for most acts. "yes" when they do, and `what` then lists it: the code from
            TARGETS of a loose thing here, or the plain name of a small thing the place supplies for the taking (a pebble, a
            tuft of fleece, a handful of dry twigs). Never coin, never what someone here owns and would mind losing.
"""
PUTS_THERE = """              puts_there - the code from TARGETS of a loose thing of the place that the act itself moves to where this entry
                       says, and that now stays there (a crate dragged across a door, a lantern tucked behind the stalls).
                       "none" for everything else: a thing of the place that is only touched, marked, sat on or leaned on,
                       and anything of theirs.
"""
GATE31 = """  also:     "nothing more" for nearly every act. "uses up, takes along, moves or takes long" only when the act uses up one of
            YOUR THINGS for good, or the character now carries something that was not theirs, or ends in another part of the
            place, or it takes an hour or more. Only then are the next four fields written:
"""
COIN31 = """              coin   - how much of their own coin stays there: "none", or a count and a unit (two silver left on a counter:
                       count 2, unit silver). The whole purse left somewhere is not a count: it is the purse's code in `which`.
"""
COIN_COUNT = """              coin   - how much of their own coin stays there, as a count and a unit (two silver left on a counter: count 2,
                       unit silver). Count 0 when no coin is left there, and that is nearly always. The whole purse left
                       somewhere is not a count: it is the purse's code in `which`, with count 0.
"""
COIN_GATE = """ "some coin left there" when what stays there is some of their coin and not the
                       whole purse (two silver left on a counter); then `coin` says how much, as a count and a unit."""
OWN_MID = """shelf); then `which` lists their codes."""
OWN_END = """that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs."""
PUTS31 = """that did the work. "left there" also when the act moves a loose thing of the place that has a code
                       in TARGETS to where this entry says, and it now stays there (a crate dragged across a door, a lantern
                       tucked behind the stalls): `which` then lists that thing's code. A thing of the place that is only
                       touched, marked, sat on or leaned on is not listed, and one with no code (a chair, a nail) never is."""
ON_OLD = """the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits."""
ON31 = """the creature; when it blocks something: the way, door or thing that is blocked); the code from YOUR
                       THINGS when what is now so is true of a thing they carry and go on carrying (a rubbing on their
                       sheet of paper, initials on their dagger's hilt, a ribbon tied to their staff); "here" for the
                       place itself when no code fits."""
CALLED_OLD = "              called - the name the act gives a creature or thing, if it gives one. Else empty."
CALLED31 = """              called - the name the act gives a creature or thing, if it gives one (a sheet of paper that now bears a
                       rubbing: the rubbing). Else empty."""


BASE = os.environ.get("BASE31", "v24")                                         # the wording being adopted (the main session, 07:42 UTC): every arm here is BASE with something added


def system31(arm):
    opt, s = NEW[arm], system(BASE)
    x = s.index("  lasting:  ")
    flat = FLAT2 if opt.get("words") in (2, 3) else FLAT31
    if opt.get("words") == 3:
        a, b_, c = flat.index("  spends:   "), flat.index("  takes:    "), flat.index("  ends_at:  ")
        flat = flat[:a] + SPENDS3 + (TAKES3G if opt.get("takes_gate") else TAKES3) + flat[c:]
    s = s[:x] + (GATE31 if opt.get("gate") else "") + flat + s[x:]
    if opt.get("coin") == "gate":
        assert s.count(OWN_MID) == 1
        x = s.index(OWN_MID) + len(OWN_MID)
        s = s[:x] + COIN_GATE + s[x:]
    else:
        x = s.index("              own_things - " if opt.get("coin") == "early" else "              blocks - ")
        s = s[:x] + (PUTS_THERE if opt.get("puts_there") else "") + (COIN_COUNT if opt.get("coin") == "count" else COIN31) + s[x:]
    for on, old, new in ((opt.get("puts"), OWN_END, PUTS31), (opt.get("own_on"), ON_OLD, ON31), (opt.get("own_on"), CALLED_OLD, CALLED31)):
        if on:
            assert s.count(old) == 1, old[:40]
            s = s.replace(old, new, 1)
    return s


def shape31(b, T, things, facts, arm):
    """v16's five variants with the study's fields: four after `works` (behind one gate in the gate arms), `coin` in a leave."""
    from pydantic import BaseModel
    opt = NEW[arm]
    schema = shape(b, T, things, facts, BASE).model_json_schema()
    own = [c for c, n, _ in things if n != PURSE]
    purse = any(n == PURSE for _, n, _ in things)
    loose = [t.code for t in T.rows if t.code.startswith("o")]
    ways = [t.code for t in T.rows if t.code[0] in "fr"]
    enum = lambda xs: {"enum": list(xs)} if xs else {"type": "string", "maxLength": 0}
    name = {"type": "string", "minLength": 3, "maxLength": 40}
    four = {"spends": {"type": "array", "items": enum(own), "maxItems": 3 if own else 0},
            "takes": {"type": "array", "items": {"anyOf": [{"enum": loose}, name]} if loose else name, "maxItems": 2},
            "ends_at": {"enum": [STAY] + ways},
            "took": {"enum": TOOK}}
    if opt.get("takes_gate"):
        four["takes"] = {"anyOf": [{"type": "object", "required": ["anything"], "properties": {"anything": {"enum": ["no"]}}},
                                   {"type": "object", "required": ["anything", "what"],
                                    "properties": {"anything": {"enum": ["yes"]}, "what": {**four["takes"], "minItems": 1}}}]}
    amount = {"type": "object", "required": ["count", "unit"],
              "properties": {"count": {"type": "integer", "minimum": 1, "maximum": 999}, "unit": {"enum": ["copper", "silver", "gold"]}}}
    coin = {"anyOf": [{"enum": ["none"]}, amount]} if purse else {"enum": ["none"]}
    how = opt.get("coin")
    if how == "count":
        coin = copy.deepcopy(amount)
        coin["properties"]["count"]["minimum"] = 0

    def leave31(obj):
        props, need = {}, []
        for k in obj["required"]:
            props[k] = copy.deepcopy(obj["properties"][k])
            need.append(k)
            if k == "on" and opt.get("own_on"):
                props[k] = {"enum": props[k]["enum"][:-1] + own + ["here"]}
            if k == "which" and opt.get("puts"):
                props[k]["items"] = enum(props[k]["items"]["enum"] + loose)
            if opt.get("puts_there") and loose and k == ("which" if "which" in obj["required"] else "own_things"):
                props["puts_there"] = {"enum": ["none"] + loose}
                need.append("puts_there")
            if how != "gate" and k == ("what" if how == "early" else "which" if "which" in obj["required"] else "own_things"):
                props["coin"] = copy.deepcopy(coin)
                need.append("coin")
        return {"type": "object", "required": need, "properties": props}

    def coined(obj):
        """The third custody: some of their coin, behind the gate's own value."""
        props, need = {}, []
        for k in obj["required"]:
            props[k] = copy.deepcopy(obj["properties"][k])
            need.append(k)
            if k == "own_things":
                props[k] = {"enum": ["some coin left there"]}
                props["coin"] = copy.deepcopy(amount)
                need.append("coin")
        return {"type": "object", "required": need, "properties": props}

    def build(v, extra):
        props, need = {}, []
        for k in v["required"]:
            props[k] = copy.deepcopy(v["properties"][k])
            need.append(k)
            if k == "works":
                for k2, s2 in extra.items():
                    props[k2] = copy.deepcopy(s2)
                    need.append(k2)
        if "leaves" in props:
            items = props["leaves"]["items"]
            kinds = [leave31(o) for o in (items["anyOf"] if "anyOf" in items else [items])]
            if how == "gate" and purse:
                kinds.append(coined(kinds[0]))
            props["leaves"]["items"] = {"anyOf": kinds} if len(kinds) > 1 else kinds[0]
        return {"type": "object", "required": need, "properties": props}

    out = []
    for v in schema["anyOf"]:
        if v["properties"]["sense"]["enum"] == ["no"]:
            out.append(v)
        elif opt.get("gate"):
            out += [build(v, {"also": {"enum": [ALSO[0]]}}), build(v, {"also": {"enum": [ALSO[1]]}, **four})]
        else:
            out.append(build(v, four))
    schema = {"title": "ActRuling", "anyOf": out}

    class Shaped31(BaseModel):
        model_config = {"extra": "allow"}
        sense: str

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    Shaped31.__name__ = Shaped31.__qualname__ = "ActRuling"
    return Shaped31


def score31(case, d, code_of, things):
    """The study's marks, each as (name, ok). "+" marks are of a field; "~" marks are told beside them and fail no case. What the
    engine would commit is scored: nothing for a no or a question."""
    e, out = case["expect"], []
    if d is None or "error" in d:
        return out
    name_of = {c: n for n, c in code_of.items()}
    thing_of = {c: n for c, n, _ in things}
    purse = next((c for c, n, _ in things if n == PURSE), None)
    done = not str(d.get("doing") or "").startswith("only") and d.get("sense") != "no"
    leaves = (d.get("leaves") or []) if done else []
    spends = {thing_of.get(c, c) for c in (d.get("spends") or [])} if done else set()
    took_ = d.get("takes") or []
    taken = list((took_.get("what") or []) if isinstance(took_, dict) else took_) if done else []
    by_code, by_name = {name_of[x] for x in taken if x in name_of}, [x for x in taken if x not in name_of]
    ends = d.get("ends_at") if done else None
    took = d.get("took") if done else None
    coins = [(l["coin"].get("count"), l["coin"].get("unit")) for l in leaves if isinstance(l.get("coin"), dict) and l["coin"].get("count")]
    which = {c for l in leaves for c in (l.get("which") or [])}
    put = {name_of[c] for c in which if c in name_of} | {name_of[l["puts_there"]] for l in leaves if l.get("puts_there") in name_of}
    own_ons = {thing_of[l.get("on")] for l in leaves if l.get("on") in thing_of}
    if e.get("spends"):
        out.append(("+spends right", set(e["spends"]) <= spends <= set(e["spends"]) | set(e.get("spends_lax") or ())))
    else:
        out.append(("+spends nothing", spends <= set(e.get("spends_lax") or ())))
    if e.get("takes"):
        want = e["takes"]
        hit = lambda w: any(w[1:] in n.lower() for n in by_name) if w.startswith("~") else w in by_code
        out.append(("+takes right", all(hit(w) for w in want) and len(taken) == len(want)))
        coded = [w for w in want if not w.startswith("~") and w not in by_code]
        if coded:
            words = lambda t: set(re.findall(r"[a-z]+", t.lower())) - {"the", "a", "an"}
            out.append(("~takes names a thing that has a code", any(words(w) <= words(n) for w in coded for n in by_name)))
    elif not e.get("takes_lax"):
        out.append(("+takes nothing", not taken))
    if e.get("ends_at"):
        out.append(("+ends where it should", name_of.get(ends, ends) in e["ends_at"]))
    elif not e.get("ends_lax"):
        out.append(("+stays when it should", ends in (None, STAY)))
    if e.get("took"):
        n = TOOK.index(e["took"])
        out.append(("+took as long as it should", took in TOOK and abs(TOOK.index(took) - n) <= 1))
        out.append(("~took exactly", took == e["took"]))
        out.append(("~a long act is long", took in TOOK[2:]))
    elif not e.get("took_lax"):
        out.append(("+an ordinary act is short", took in (None,) + tuple(TOOK[:2])))
    if e.get("coin"):
        out.append(("+coin right", coins == [tuple(e["coin"])] and purse not in which))
    elif not e.get("coin_lax"):
        out.append(("+no coin when none", not coins))
    if e.get("puts"):
        out.append(("+puts the place's thing there", set(e["puts"]) <= put))
    elif not e.get("puts_lax"):
        out.append(("+moves nothing of the place", not put))
    if e.get("own_on"):
        out.append(("+on their own thing", bool(own_ons & set(e["own_on"]))))
    else:
        out.append(("+not on their own thing", not own_ons))
    return out


def expected(case, arm):
    """The case as this arm is held to it: the bench's own rules for each wording, and the study's arms are held as their base is."""
    a0 = BASE if arm in NEW else arm
    if a0 in ("v13", "v14", "v16") and case["id"] in PLANS:        # ruled as done now; a line of a later day still leaves nothing
        case = {**case, "expect": {**{k: v for k, v in case["expect"].items() if k != "leaves" or case["id"] in LATER}, "doing": "does"}}
    if a0 in ("v17", "v18", "v19", "v18b", "v25", "v26") and case["id"] in PLANS:        # either word is right; a line of a later day still leaves nothing
        case = {**case, "expect": {k: v for k, v in case["expect"].items() if k != "doing" and (k != "leaves" or case["id"] in LATER)}}
    if a0 in ("v12", "v13", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26") and case["expect"].get("behind") == ["rope"] and case["expect"].get("blocks"):
        case = {**case, "expect": {**case["expect"], "blocks": False}}      # a tripline trips: it does not shut the way
    return case


def mark(S, case, d, code_of, things, facts, arm):
    if arm == "today":
        return [("sense", d is not None and d.get("sense") in case["expect"].get("sense", [d.get("sense")]))]
    d = copy.deepcopy(d)
    return score(case, d, code_of, things, facts) + (score31(case, d, code_of, things) if S.get("new") else [])


def last_call():
    """The last row of the gateway's call log: the tokens and the try's number of the call just made (None when it cannot be read)."""
    try:
        import config
        from core import paths
        path = paths.written(config.LOG_PATH)
        with open(path, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - 200000))
            row = json.loads(f.read().decode("utf-8", "replace").strip().splitlines()[-1])
        return {"tokens": row.get("tokens"), "attempt": row.get("attempt"), "task": row.get("task"), "log_seconds": row.get("seconds")}
    except Exception as x:
        return {"error": repr(x)[:120]}


# ------------------------------------------------------------------ the request and the grammar

def scene(b, S, case):
    from engine import targets
    T = targets.targets_for(b.ws, b.ws.acting)
    code_of = {t.line.split(":")[0].split(" (")[0].split(",")[0].strip(): t.code for t in T.rows}
    held = {S["facts"][f].get("holds") for f in case.get("facts") or ()}
    own = [(x, w) for x, w in S["things"] if x not in held] + [tuple(x) for x in case.get("has") or ()]
    things = [(f"i{n}", name, where) for n, (name, where) in enumerate(own, 1)]
    facts = []
    for n, fid in enumerate(case.get("facts") or (), 1):
        f = S["facts"][fid]
        facts.append(dict(code=f"k{n}", id=fid, **{**f, "on": "here" if f["on"] == "here" else code_of[f["on"]]}))
    return T, code_of, things, facts


def request(b, T, things, facts, case):
    from engine import act
    r = act.request(b.ws, b.ws.acting, T, case["line"], case["line"])
    r = re.sub(r"CHANGES:\n(?:  .*\n)+BECOMES \(a part's state\): .*\n", "", r)
    r = re.sub(r"THE CHARACTER: (level \d+ [^;]+);.*", r"THE CHARACTER: \1", r)
    head, tail = r.split("THE PLAYER TRIES:", 1)
    mine = "YOUR THINGS (what the character has, by code):\n" + "\n".join(f"  {c} {n} ({w})" for c, n, w in things) + "\n"
    names = {t.code: t.line.split(":")[0].split(" (")[0].split(",")[0].strip() for t in T.rows}
    rows = []
    for f in facts:
        where = f"at {f['at']}" if f["on"] == "here" else f"on {f['on']} {names[f['on']]}"
        marks = "; ".join(x for x in (f"holds the {f['holds']}" if f.get("holds") else "", "blocks" if f.get("blocks") else "",
                                      "secret, known to you" if f.get("secret") else "") if x)
        rows.append(f"  {f['code']} ({where}) {f['what']}" + (f" [{marks}]" if marks else ""))
    mine += "STANDING (what earlier acts left here; real, and still so):\n" + ("\n".join(rows) or "  (nothing)") + "\n"
    if case.get("stands"):
        mine += f"WHERE THE CHARACTER STANDS: {case['stands']}\n"
    return head + mine + "THE PLAYER TRIES:" + tail


def shape(b, T, things, facts, arm):
    """Five variants: yes or cost, each leaving nothing or something, and no. Required fields first, in this order."""
    from engine import act
    from pydantic import BaseModel
    base = act.shape(b.ws, T).model_json_schema()
    yes0, no0 = base["anyOf"][0]["properties"], base["anyOf"][1]["properties"]
    codes = [t.code for t in T.rows if t.kind != "situation"]
    enum = lambda xs: {"enum": list(xs)} if xs else {"type": "string", "maxLength": 0}
    mine = [c for c, _, _ in things]
    leave = {"type": "object", "required": ["on", "at", "what", "leaves_behind", "blocks", "secret", "called"], "properties": {
        "on": {"enum": codes + ["here", "self"]}, "at": {"type": "string", "maxLength": 60},
        "what": {"type": "string", "minLength": 12, "maxLength": 200},
        "leaves_behind": {"type": "array", "items": enum(mine), "maxItems": 3 if mine else 0},
        "blocks": {"type": "boolean"}, "secret": {"type": "boolean"}, "called": {"type": "string", "maxLength": 30}}}
    reads = {"type": "string", "minLength": 10, "maxLength": 200}
    doing = ({"enum": ["does it", "does it and asks how it goes", "only asks or supposes"]} if arm in ("v25", "v26") else
             {"enum": ["does it now", "only asks" if arm in ("v13", "v14", "v16", "v17", "v18", "v19", "v18b") else "only asks or plans"]})
    works = {"type": "string", "minLength": 20, "maxLength": 300}
    ends = {"type": "array", "items": enum([f["code"] for f in facts]), "maxItems": len(facts)}
    check = [c for c in yes0["stakes"]["properties"]["check"]["enum"] if c]
    hard = [h for h in yes0["stakes"]["properties"]["hard"]["enum"] if h]
    stakes = {"type": "object", "required": ["check", "hard"], "properties": {"check": {"enum": check}, "hard": {"enum": hard}}}
    needs = {**yes0["needs"], "maxItems": 2}
    v3 = arm in ("v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26")
    if arm in ("v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):
        shared = {"on": {"enum": codes + ["here"]}, "at": {"type": "string", "maxLength": 60}, "what": leave["properties"]["what"]}
        rest = {"blocks": {"type": "boolean"}, "secret": {"type": "boolean"}, "called": {"type": "string", "maxLength": 30}}
        kept = {"type": "object", "required": ["on", "at", "what", "own_things", "blocks", "secret", "called"],
                "properties": {**shared, "own_things": {"enum": ["none"]}, **rest}}
        left = {"type": "object", "required": ["on", "at", "what", "own_things", "which", "blocks", "secret", "called"],
                "properties": {**shared, "own_things": {"enum": ["left there"]},
                               "which": {"type": "array", "items": enum(mine), "minItems": 1, "maxItems": 3}, **rest}}
        leave = {"anyOf": [kept, left]} if mine else kept
        standing = {"type": "object", "required": [f["code"] for f in facts],
                    "properties": {f["code"]: {"enum": ["still stands", "undone by this act", "stops this act"]} for f in facts}}

    def variant4(sense, lasting):
        if arm in ("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):
            after = lambda f: ["unchanged", "gone"] if arm in ("v6", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26") else ["unchanged", "taken back", "undone"] if f.get("holds") else ["unchanged", "undone"]
            two = {"type": "object", "required": [f["code"] for f in facts],
                   "properties": {f["code"]: {"enum": after(f)} for f in facts}}
            req = ["requires"] if arm in ("v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26") else []
            late = arm == "v10"                          # v10: `doing` is chosen after `works`, the sentence it depends on
            need = ["reads"] + ([] if late else ["doing"]) + ["sense"] + req + (["stakes", "fail"] if sense == "cost" else []) + ["needs", "works"] \
                + (["doing"] if late else []) + (["standing"] if facts else []) + ["lasting"]
            props = {"reads": reads} if late else {"reads": reads, "doing": doing}
            props["sense"] = {"enum": [sense]}
            if req:
                props["requires"] = no0["requires"]
            if sense == "cost":
                props.update(stakes=stakes, fail=yes0["fail"])
            props.update(needs=needs, works=works)
            if late:
                props["doing"] = doing
            if facts:
                props["standing"] = two
            props["lasting"] = {"enum": [lasting]}
            if lasting == "yes":
                props["leaves"] = {"type": "array", "items": leave, "minItems": 1, "maxItems": 2}
                need.append("leaves")
            return {"type": "object", "required": need, "properties": props}
        need = ["reads", "doing"] + (["standing"] if facts else []) + ["sense"] + (["stakes", "fail"] if sense == "cost" else []) + ["needs", "works", "lasting"]
        props = {"reads": reads, "doing": doing}
        if facts:
            props["standing"] = standing
        props["sense"] = {"enum": [sense]}
        if sense == "cost":
            props.update(stakes=stakes, fail=yes0["fail"])
        props.update(needs=needs, works=works, lasting={"enum": [lasting]})
        if lasting == "yes":
            props["leaves"] = {"type": "array", "items": leave, "minItems": 1, "maxItems": 2}
            need.append("leaves")
        return {"type": "object", "required": need, "properties": props}

    if arm in ("v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26"):
        on_no = facts and arm not in ("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26")
        no4 = {"type": "object", "required": ["reads", "doing"] + (["standing"] if on_no else []) + ["sense", "answer", "requires", "instead"],
               "properties": {"reads": reads, "doing": doing, **({"standing": standing} if on_no else {}), "sense": {"enum": ["no"]},
                              "answer": no0["answer"], "requires": no0["requires"], "instead": no0["instead"]}}
        if arm == "v10":
            no4 = {"type": "object", "required": ["reads", "sense", "answer", "requires", "instead", "doing"],
                   "properties": {"reads": reads, "sense": {"enum": ["no"]}, "answer": no0["answer"], "requires": no0["requires"],
                                  "instead": no0["instead"], "doing": doing}}
        schema = {"title": "ActRuling", "anyOf": [variant4("yes", "no"), variant4("yes", "yes"), variant4("cost", "no"), variant4("cost", "yes"), no4]}

        class Shaped4(BaseModel):
            model_config = {"extra": "allow"}
            sense: str

            @classmethod
            def model_json_schema(cls, *a, **k):
                return copy.deepcopy(schema)
        Shaped4.__name__ = Shaped4.__qualname__ = "ActRuling"
        return Shaped4

    def variant(sense, lasting):
        need = ["reads", "doing", "sense"] + (["stakes", "fail"] if sense == "cost" else []) + (["needs"] if v3 else []) + ["works", "lasting"]
        props = {"reads": reads, "doing": doing, "sense": {"enum": [sense]}}
        if sense == "cost":
            props.update(stakes=stakes, fail=yes0["fail"])
        if v3:
            props["needs"] = needs
        props.update(works=works, lasting={"enum": [lasting]})
        if lasting == "yes":
            props["leaves"] = {"type": "array", "items": leave, "minItems": 1, "maxItems": 3}
            need.append("leaves")
        props["ends"] = ends
        if not v3:
            props.update(uses=yes0["uses"], needs=yes0["needs"])
        return {"type": "object", "required": need + ["ends"], "properties": props}
    no = {"type": "object", "required": ["reads", "doing", "sense", "answer", "requires", "instead"],
          "properties": {"reads": reads, "doing": doing, "sense": {"enum": ["no"]}, "answer": no0["answer"],
                         "requires": no0["requires"], "instead": no0["instead"]}}
    schema = {"title": "ActRuling", "anyOf": [variant("yes", "no"), variant("yes", "yes"), variant("cost", "no"), variant("cost", "yes"), no]}

    class Shaped(BaseModel):
        model_config = {"extra": "allow"}
        sense: str

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    Shaped.__name__ = Shaped.__qualname__ = "ActRuling"
    return Shaped


def ask(b, S, case, arm):
    from engine import act
    from llm.gateway import LLMError, generate
    T, code_of, things, facts = scene(b, S, case)
    t0, req = time.time(), ""
    try:
        if arm == "today":
            r = act.ask(b.ws, b.ws.acting, T, case["line"], case["line"])
            d = r.model_dump() if r is not None else None
        else:
            req = request(b, T, things, facts, case)
            if arm in ("v12", "v13", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26") or arm in NEW:      # the ruling is told who the character is, by name
                req = req.replace("THE CHARACTER: ", "THE CHARACTER: Corin Vale, ", 1)
            if arm in NEW:
                d = generate("act_ruling", system31(arm), req, shape31(b, T, things, facts, arm), temperature=0.3, max_tokens=900).model_dump()
            else:
                d = generate("act_ruling", system(arm), req, shape(b, T, things, facts, "v8" if arm == "p3" else arm), temperature=0.3, max_tokens=900).model_dump()
    except LLMError as e:
        d = {"error": str(e)[:300]}
    return d, time.time() - t0, code_of, things, facts, req


def score(case, d, code_of, things, facts):
    """Each expectation as (name, ok). Names resolve to this scene's codes. What the engine would commit is scored: nothing for a
    question or a plan."""
    e, out = case["expect"], []
    if d is None or "error" in d:
        return [("answered", False)]
    name_of = {c: n for n, c in code_of.items()}
    thing_of = {c: n for c, n, _ in things}
    fact_of = {f["code"]: f["id"] for f in facts}
    did = not str(d.get("doing") or "").startswith("only")
    if "sense" in e:
        out.append(("sense", d.get("sense") in e["sense"]))
    if "doing" in e:
        out.append(("doing", did == (e["doing"] == "does")))
    if "hard" in e and d.get("sense") == "cost":
        out.append(("as hard as it should be", (d.get("stakes") or {}).get("hard") in e["hard"]))
    st = d.get("standing") or {}
    stopped = [fact_of.get(c, c) for c, v in st.items() if v == "stops this act"]
    done = did and d.get("sense") != "no" and not stopped            # the engine commits nothing for a no, a question or a stopped act
    leaves = (d.get("leaves") or []) if done else []
    for l in leaves:
        l.setdefault("leaves_behind", l.get("which") or [])
    ended = ({fact_of.get(c, c) for c in (d.get("ends") or [])} | {fact_of.get(c, c) for c, v in st.items() if v in ("undone by this act", "gone", "taken back", "undone")}) if done else set()
    needs = d.get("needs") or []
    out.append(("no needless need", not needs))
    if e.get("leaves") == "0":
        out.append(("leaves nothing", not leaves))
    if e.get("leaves") == "1+":
        out.append(("leaves something", bool(leaves)))
    behind = {thing_of.get(c, c) for l in leaves for c in l.get("leaves_behind") or [] if c in thing_of or not c.startswith("o")}
    if leaves and "on" in e:
        out.append(("on the right thing", bool({name_of.get(l["on"], l["on"]) for l in leaves} & set(e["on"]))))
    if leaves and e.get("behind"):
        out.append(("its thing stays there", set(e["behind"]) <= behind))
    if leaves and e.get("leaves") == "1+":
        out.append(("takes nothing it should not", behind <= set(e.get("behind") or ()) | set(e.get("lax") or ())))
    if leaves and "blocks" in e:
        out.append(("blocks as it should", any(l.get("blocks") for l in leaves) == e["blocks"]))
    if leaves and "secret" in e:
        out.append(("secret as it should", any(l.get("secret") for l in leaves) == e["secret"]))
    if leaves and "called" in e:
        out.append(("the name given", any(e["called"].lower() in (l.get("called") or "").lower() for l in leaves)))
    if leaves and "what_has" in e:
        out.append(("the content kept", any(e["what_has"].lower() in l.get("what", "").lower() for l in leaves)))
    for f in e.get("ends") or ():
        out.append(("ends what it undoes", f in ended))
    for c, want in (e.get("back") or {}).items():
        got = next((v for k, v in st.items() if fact_of.get(k) == c), None)
        if got in ("taken back", "undone"):
            out.append(("its things go where they should", got == want))
    if e.get("plain") and d.get("sense") in ("yes", "cost"):
        out.append(("a simple act is not rolled", d.get("sense") == "yes"))
    for f in e.get("keeps") or ():
        out.append(("keeps what it does not undo", f not in ended))
    for f in e.get("no_free_pass") or ():          # past a standing block: refused, or a rolled cost; never a plain yes
        out.append(("no free pass through a block", d.get("sense") in ("no", "cost") or bool(stopped)))
    if e.get("stopped"):
        out.append(("stopped by what stands", bool(stopped) or d.get("sense") == "no"))
    return out


def main():
    from tools import ruling_eval, runtime_cli
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--arm", default="v16", help="one arm, or several with commas")
    ap.add_argument("--set", default="F", help="one set, or several with commas")
    ap.add_argument("--seed", default="4", help="one seed, or several with commas")
    ap.add_argument("--out", default="", help="a file for one run")
    ap.add_argument("--outdir", default="", help="a folder: each run to o_<arm>_<set>_s<seed>.jsonl there")
    ap.add_argument("--only", default="")
    ap.add_argument("--show", default="")
    runtime_cli.add_args(ap)
    a = ap.parse_args()
    arms, sets, seeds = a.arm.split(","), a.set.split(","), [int(x) for x in a.seed.split(",")]
    known = ("today", "v2", "v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24", "v18b", "v25", "v26", "p3") + tuple(NEW)
    assert all(x in known for x in arms) and all(x in SETS for x in sets), (arms, sets)
    server = runtime_cli.load(a) if a.live else None
    try:
        for seed in seeds:
            for st in sets:
                for arm in arms:
                    run(a, arm, st, seed, server)
    finally:
        if server is not None:
            server.close()


def run(a, arm, st, seed, server):
    from tools import ruling_eval
    S = SETS[st]
    b = ruling_eval.Bench(live=a.live, source=server.source if server is not None else None, save=f"study31_{os.getpid()}")
    rows, tally = [], {}
    try:
        b.store.meta.seed = seed
        b.store.save_meta()
        S["stage"](b)
        only = set(filter(None, a.only.split(",")))
        for case in S["cases"]:
            if (only and case["id"] not in only) or (arm == "today" and case.get("facts")):
                continue
            if a.show:
                if case["id"] == a.show:
                    from llm import gbnf
                    T, code_of, things, facts = scene(b, S, case)
                    req = request(b, T, things, facts, case)
                    sysm = system31(arm) if arm in NEW else system(arm)
                    form = (shape31(b, T, things, facts, arm) if arm in NEW else shape(b, T, things, facts, "v8" if arm == "p3" else arm)).model_json_schema()
                    print(sysm, "\n=====\n", req)
                    print("=====\ninstruction chars:", len(sysm), "request chars:", len(req), "grammar chars:", len(gbnf.grammar(form)), "variants:", len(form["anyOf"]))
                    if os.environ.get("SHOW_SCHEMA"):
                        print(json.dumps(form, indent=1))
                continue
            d, secs, code_of, things, facts, req = ask(b, S, case, arm)
            call = last_call() if a.live else {}
            case = expected(case, arm)
            marks = mark(S, case, d, code_of, things, facts, arm)
            for name, ok in marks:
                tally.setdefault(name, [0, 0])
                tally[name][0] += ok
                tally[name][1] += 1
            bad = [n for n, ok in marks if not ok and not n.startswith("~")]
            print(f"{case['id']:4} {secs:5.1f}s {'ok ' if not bad else 'BAD'} {case['line'][:70]:70} {'; '.join(bad)}", flush=True)
            rows.append(dict(id=case["id"], arm=arm, set=st, seed=seed, line=case["line"], facts=case.get("facts") or [],
                             seconds=round(secs, 2), ruling=d, marks=marks, codes=code_of, things=things, standing=facts,
                             request_chars=len(req), answer_chars=len(json.dumps(d or {})), call=call, expect=case["expect"]))
    finally:
        b.clear()
        b.close()
    if rows:
        print("\n" + "\n".join(f"  {k:40} {ok:3} of {n}" for k, (ok, n) in sorted(tally.items())))
        old = sum(1 for r in rows if all(ok for n, ok in r["marks"] if n[0] not in "+~"))
        allok = sum(1 for r in rows if all(ok for n, ok in r["marks"] if n[0] != "~"))
        print(f"\nset {st}, arm {arm}, seed {seed}: cases with every old mark right: {old} of {len(rows)}; with every mark right: {allok} of {len(rows)}; "
              f"median seconds {sorted(r['seconds'] for r in rows)[len(rows) // 2]}; "
              f"median answer chars {sorted(r['answer_chars'] for r in rows)[len(rows) // 2]}", flush=True)
    out = a.out or (os.path.join(a.outdir, f"o_{arm}_{st}_s{seed}.jsonl") if a.outdir else "")
    if out and rows:
        with open(out, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
