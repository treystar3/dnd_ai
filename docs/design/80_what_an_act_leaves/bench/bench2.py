"""Experimental bench, outside the repository (second form): beside its ruling, can the game's own model say what an act LEAVES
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


def system(arm):
    from engine import act
    if arm in ("p3", "v9", "v10") and hasattr(act, "SYSTEM3"):   # the instructions as built into the game (f1002): the port must keep v8's marks
        return act.SYSTEM3
    s = act.SYSTEM
    start, end = s.index("  changes:"), s.index("  fail:")
    s = s[:start] + LEAVES[arm] + "\n" + s[end:]
    if arm in ("v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10"):   # v3 on says what a need is in its own place, before the verdict's fields
        a, z = s.index("  needs:    what the world must hold"), s.index("  requires:")
        s = s[:a] + s[z:]
    s = s.replace("Rule with:\n", "Rule with:\n" + (READS5 if arm in ("v5", "v6", "v7", "v8", "v9", "v10") else READS) + "\n", 1)
    if arm in ("v7", "v8", "v9", "v10"):
        s = s.replace('"cost" - it makes sense, but it takes time, effort or skill, or carries a risk (climbing, digging, swimming, sneaking).',
                      '"cost" - it makes sense, but it could really fail, and failing would cost them something: it takes real skill\n'
                      '                     or strength, or carries a risk (climbing a wall, forcing a door, sneaking past a guard, lying to be\n'
                      '                     believed). A simple thing done with care and with what they have (setting a thing down, tying a\n'
                      '                     knot, scratching a mark, snuffing a candle) is a yes, however long it takes.')
    if arm in ("v6", "v7", "v8", "v9", "v10"):
        s = s.replace("  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen.",
                      "  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen, beginning with You.")
    s = s.replace("And you say what it changes if it works.", "And you say what it leaves true if it works. What already stands in the "
                  "scene (STANDING) is real: rule consistently with it. A lie told to be believed is a cost on deception.")
    if arm in ("v6", "v7", "v8", "v9", "v10"):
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
        ]),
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
    doing = {"enum": ["does it now", "only asks or plans"]}
    works = {"type": "string", "minLength": 20, "maxLength": 300}
    ends = {"type": "array", "items": enum([f["code"] for f in facts]), "maxItems": len(facts)}
    check = [c for c in yes0["stakes"]["properties"]["check"]["enum"] if c]
    hard = [h for h in yes0["stakes"]["properties"]["hard"]["enum"] if h]
    stakes = {"type": "object", "required": ["check", "hard"], "properties": {"check": {"enum": check}, "hard": {"enum": hard}}}
    needs = {**yes0["needs"], "maxItems": 2}
    v3 = arm in ("v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10")
    if arm in ("v4", "v5", "v6", "v7", "v8", "v9", "v10"):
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
        if arm in ("v6", "v7", "v8", "v9", "v10"):
            after = lambda f: ["unchanged", "gone"] if arm in ("v6", "v8", "v9", "v10") else ["unchanged", "taken back", "undone"] if f.get("holds") else ["unchanged", "undone"]
            two = {"type": "object", "required": [f["code"] for f in facts],
                   "properties": {f["code"]: {"enum": after(f)} for f in facts}}
            req = ["requires"] if arm in ("v9", "v10") else []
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

    if arm in ("v4", "v5", "v6", "v7", "v8", "v9", "v10"):
        on_no = facts and arm not in ("v6", "v7", "v8", "v9", "v10")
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
    did = d.get("doing") != "only asks or plans"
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
    behind = {thing_of.get(c, c) for l in leaves for c in l.get("leaves_behind") or []}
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
    ap.add_argument("--arm", default="v3", choices=("today", "v2", "v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10", "p3"))
    ap.add_argument("--set", default="A", choices=tuple(SETS))
    ap.add_argument("--out", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--show", default="")
    ap.add_argument("--seed", type=int, default=4)
    runtime_cli.add_args(ap)
    a = ap.parse_args()
    S = SETS[a.set]
    server = runtime_cli.load(a) if a.live else None
    b = ruling_eval.Bench(live=a.live, source=server.source if server is not None else None, save=f"bench2_{os.getpid()}")
    rows, tally = [], {}
    try:
        b.store.meta.seed = a.seed
        b.store.save_meta()
        S["stage"](b)
        only = set(filter(None, a.only.split(",")))
        for case in S["cases"]:
            if (only and case["id"] not in only) or (a.arm == "today" and case.get("facts")):
                continue
            if a.show:
                if case["id"] == a.show:
                    from llm import gbnf
                    T, code_of, things, facts = scene(b, S, case)
                    print(system(a.arm), "\n=====\n", request(b, T, things, facts, case))
                    print("=====\ngrammar chars:", len(gbnf.grammar(shape(b, T, things, facts, "v8" if a.arm == "p3" else a.arm).model_json_schema())))
                continue
            d, secs, code_of, things, facts, req = ask(b, S, case, a.arm)
            marks = score(case, d, code_of, things, facts) if a.arm != "today" else [("sense", d is not None and d.get("sense") in case["expect"].get("sense", [d.get("sense")]))]
            for name, ok in marks:
                tally.setdefault(name, [0, 0])
                tally[name][0] += ok
                tally[name][1] += 1
            bad = [n for n, ok in marks if not ok]
            print(f"{case['id']:4} {secs:5.1f}s {'ok ' if not bad else 'BAD'} {case['line'][:70]:70} {'; '.join(bad)}", flush=True)
            rows.append(dict(id=case["id"], arm=a.arm, set=a.set, seed=a.seed, line=case["line"], facts=case.get("facts") or [],
                             seconds=round(secs, 2), ruling=d, marks=marks, codes=code_of, things=things, standing=facts,
                             request_chars=len(req), answer_chars=len(json.dumps(d or {}))))
    finally:
        b.clear()
        b.close()
        if server is not None:
            server.close()
    if rows:
        print("\n" + "\n".join(f"  {k:30} {ok:3} of {n}" for k, (ok, n) in sorted(tally.items())))
        allok = sum(1 for r in rows if all(ok for _, ok in r["marks"]))
        print(f"\nset {a.set}, arm {a.arm}, seed {a.seed}: cases with every mark right: {allok} of {len(rows)}; "
              f"median seconds {sorted(r['seconds'] for r in rows)[len(rows) // 2]}; "
              f"median answer chars {sorted(r['answer_chars'] for r in rows)[len(rows) // 2]}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
