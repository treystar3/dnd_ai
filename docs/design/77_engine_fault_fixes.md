# 77. Fixing the engine faults the correct-input test found (c248)

**Status (2026-12-09): f880 to f897 built and committed, each approved by the owner first (f881, f884, f886, f888, f894,
f895, f896 and f897 behind keys shipped off). The owner's GPU window of 2026-12-08 measured f881, f884 and f886, which
pass, and f888, which does not (Q56, at the end of the f897 section); f894's and f897's measure waits for the owner's
ruling of their cases. f895 (a thing the player says is theirs and does not hold) is built behind own_claims,
shipped off, its measure waiting on the same ruling. f896 (the player's own people and places) is split into f896,
f898 and f899 (Q63 a); f896 is built behind own_rows, shipped off and kept off until Q65's feature; then f898, Q65's feature, f899, a torch that gives light (Q28), then fault 7.** Written 2026-12-06 on claude/engine-faults
(from the trial branch, b69da3c). The brief is the notes `engine_faults_c248.md` (untracked, in the claude/trial-62 worktree); the evidence is
Codex's c248 study in dnd_ai-cit (read only). One section per fault, in the notes' order; each waits for its own approval.

Marks: `[read]` read in the file named, `[run]` I ran it, `[measured]` counted in saved results, `[mine]` my judgment,
`[owner]` the owner's words, `[open]` a question for the owner.

## Owner's answers so far (2026-12-06) `[owner]`

- The fixes go on the trial branch.
- The notes' order stands: 1 road travel, 2 search and forage, 3 repairs (Codex measures first), 4 exit shortcut,
  5 put_away, 6 narrator facts, 7 the smaller ones.
- No real-game check before fault 1; plan from the replay and the code.
- Fault 3's measurement is Codex's, run with its own bench.
- Feature numbers f880 to f889 are this work's (f872 to f874 are the Sell-fix session's).
- f880 approved as planned ("Approve f880"). Q1: the refusal names the road's known end ("Name its known end"). Q2:
  the reader shown the ways out is built here as f881, right after f880, planned and approved on its own ("Build it
  here as f881"). Q3 and Q4: both follow-ups join the list after fault 7 (Parth's road directions agree with the map;
  `part_of_here`'s loose rule).

The order of work is now: f880 (fault 1), f881 (the reader shown the ways out), fault 2, 3 (Codex measures first), 4,
5, 6, 7, then the two follow-ups.
- Later the same day: f880 built and reviewed, "Yes, commit". f881 approved ("Approve f881"); Q5, the thirteen corpus
  cases, "All right as listed"; Q6, the live measure "After f881 is built".
- Fault 2, after three plan reviews found no engine word rule that sorts a creature from anything else: "Split: safe
  now, danger later" (f882 fixes searches in safe places and foraging; the dangerous half waits for a reader-led design
  measured with f881), and f883 (a person by trade) "Later, with the reader design".
- Later: f881 "Yes, commit". f882 "Approve f882"; Q9 "Keep the roll" (a ruled forage in a dangerous place rolls
  foraging's own chance of a meeting); Q10 "Keep it" (forage_words: [herb, plant]).
- Fault 3 ruled (see its section). Then: f882 "Yes, commit". f887 "Approve; list the cases first" (every changed
  corpus case is listed for the owner before it is written; the misread rate is counted in the live window). f884
  "Approve with those" (its own key; the late talk intercepts stand aside too; a compass word with no road refused;
  move_to_present measured alone by Codex with narrated_talk). Order: "f885 after f887; f886 before the window".
- f887's 22 corpus cases ruled (see f887). The order of work now: f887, f885, f884 and f886 (both switched off), the
  live window (f881, f884, f886), faults 5, 6, 7, then the follow-ups: Parth's road directions agree with the map; loose
  local matching (part_of_here, features.find, spot_target, a matter's find path, forage_knows anywhere in a subject);
  a talk's reply knows the line's later steps (f887's priestess case); a pack item named by its id (lamp_oil, shared with
  the Sell path); the dangerous half of fault 2 and f883 with the reader-led design.

## f880: a move whose destination is a way out of here leaves by it (pillar 2)

### What the player sees today `[run: c248 traces]`

In Parth, readings of "n up the quarry rd", "go NE", "salt rd to sea pls" and "Follow that track NW out into the woods"
each send a move whose destination is a way out of town: `old_quarry_road`, `kings_pass`, `salt_road`,
`a track northwest`. Each becomes five minutes inside Parth, and the narrator is told "The player walks a short way,
still within Parth, to kings_pass." In the Greywood, "go se" (destination `a track southeast`) becomes three hours of
fruitless exploring. No departure ever stands.

The label spec (approved 2026-12-06) calls "Take the north road" with the road listed a move `[read: LABEL_SPEC.md 5.3]`,
and its direction rule says a direction word matching exactly one listed way is that way (6.3). So these readings are
correct; the engine fails them.

### Why `[read]`

```text
on_move(intent, text)                              scenes/world.py:5206
    dest = "old_quarry_road"                       a road is not a place: world.places has towns, buildings, spots
    not a place id, no person by that name
    part_move(dest, adopt=True)                    no known part of Parth
    part_of_here(dest)                             scenes/explore_actions.py:22
        "old", "quarry", "road" -> keeps words of 4+ letters not in NOT_A_SPOT (which holds "road", "track", "north"...)
        -> "quarry" is in what Parth shows ("roads leave in every direction: the old quarry road north, ...") -> True
    within_place(dest)                             five minutes, "a short way, still within Parth"
```

A correction to the notes: the match is not on "road" (that word is skipped) but on the road's other words, each of
which Parth's description holds `[run: part_of_here's rule on Parth's visible text]`: "quarry", "salt", "pass" (from
"king's pass"), "northwest" (from "to the northwest, the dark edge of the greywood"). In a wild place with danger the
same destination goes to `on_explore` instead (the Greywood's 183 minutes).

Seen in passing, not part of f880 `[run]`: Parth's description says "the red road east, the king's road south and the
salt road southwest", but the map's ways out (`exits.groups`) put the King's Road east (a fork with the Red Road), the
Salt Road southeast, and only an unnamed track south. The c248 line "salt rd to sea pls, even if map's wrong" met this. The owner ruled
that the "Roads leave..." lines come from map.yaml (review Q16); this one disagrees with it. Raised as a follow-up.

The game already knows how to leave by a way out: `exits.groups` lists them, `exits.match` reads a whole line for one,
and `leave_by` (scenes/exit_actions.py:151) walks it, forks included; the pane's road button (`goroad_click`) calls the
same `leave_by`. A move from the reader never reaches any of it.

### The class `[mine]`

Every move whose destination is a way out of where the actor stands, handed over as a handle: the road's id, the
road's whole name, the pane's label for an unnamed way ("a track northwest"), or a whole compass word ("northeast").
Every town and wild place, every road, every fork. Plus one neighbour: a road of the world named that does not leave
here, which today also becomes a walk in town or a search. Partial names and short forms ("quarry rd", "NE") are the
reader's to resolve into a handle (Q2), not the engine's.

Not in the class: a road stop and a dungeon (they keep their own rules of movement, f812), a destination that is a
place (already travels), a part of this place, a person.

### The change (pseudocode)

Second draft, after a survey of the code and a goals review. The first draft also matched part of a road's name ("quarry
rd") and short forms ("NE", "rd"). That is the engine reading the player's words again after the reader, against the
one reader decision (2026-11-22: "the engine stops reading the words again"), and it was built from the very lines that
found the fault. It is gone. f880 now honours only what a reading can hand over as a handle: a road's id or whole name,
the pane's label for a way, or a whole compass word. Partial names and short forms are the reader's to resolve, once it
is shown the ways out (Q2).

**engine/exits.py**, beside `match`: `plain`, `way_named` and `ends`. `match` is not touched (as built, it needed no
helper split out).

```text
def plain(name):
    lowercase; "_" and "-" become spaces; apostrophes dropped; "north east", "south west" and the like joined into one
    word; a leading "the", "a" or "an" dropped; spaces collapsed            # one form for a name, as _road() does today

def way_named(world, top, dest, known=frozenset()) -> (group or None, member or None, why):
    """(f880) The way out of `top` that a move's destination is: a road's id or whole name, the pane's label for a
    way, or a whole compass word. Never part of a name, never a short form, never the line's other words."""
    d = plain(dest)
    ways = groups(world, top)
    # 1. a road by its id or its whole name: that road, even inside a fork
    for gp in ways, for m in gp.members:
        if m.road and (dest == m.road.id or d == plain(m.name)): return gp, m, ""
    # 2. the pane's label for a way ("a track northwest")
    for gp in ways:
        if d == plain(gp.label): return gp, None, ""
    # 3. a whole compass word and nothing else ("northeast", "North-east")
    if d in SECTORS:
        gp = the way whose dir is d, if any
        return (gp, None, "") if gp else (None, None, f"No road leads {d} from here.")   # the shortcut's own words
    # 4. a road of the world, by id or whole name, that does not leave here
    r = world.roads[dest] if dest in world.roads, else the road whose plain(name) == d, if any
    if r: return None, None, f"{r.name[0].upper()}{r.name[1:]} does not leave {world.places[top].name}." + ends(r)
    return None, None, ""

def ends(r, known):                                   # (Q1, the owner: "Name its known end") only places the actor knows
    both ends known -> " It runs between Parth and Kelpmoor."
    one end known   -> " It runs from Parth."
    neither         -> ""
```

`known` is the acting character's known places (`mapview.known` on that character's visited, location and heard), passed
in by the caller; `way_named` takes it as an argument so the engine function reads no player.

Step 3 takes only the way that leaves exactly that way. `match`'s "nearest way either side" rule is not used: the label
spec (6.3) makes a direction a way only when it matches exactly one listed way.

**scenes/exit_actions.py**, one new method, one optional argument, and `features` added to its imports from engine.

```text
def leave_named_way(self, dest, text) -> bool:
    """(f880) A move whose destination is a way out of here leaves by it, as the pane's road button does."""
    me = self.player_of(self.acting)
    place = self.world.places.get(me.location)
    if not features.walked_to(place) or me.delve or self.combat:
        return False                                  # a road stop and a dungeon keep their own rules (f812)
    if a known part of here (features.here) has exactly that name, by plain():
        return False                                  # an exact part name wins (f394, f812); a part sharing one word does not
                                                      # (as built, after review: features.find scores shared words, so "the
                                                      # north gate" would have beaten the compass word "north")
    if self.fresh_trail() and self.toward_trail(dest, text):
        return False                                  # going where fresh signs lead wins (f381), as today
    top = mapview.top_of(self.world, me.location)
    been, heard = mapview.known(self.world, me.visited, me.location, me.heard)
    gp, member, why = exits.way_named(self.world, top, dest, been | heard)
    if gp is None and not why:
        return False
    named = self.landmark_named(f"{dest} {self.own_deeds(text)}", aimed=True)
    if named and named[1]:                            # a thing kept on that road, named wholly: there (f709), checked on a
        self.go_landmark(named[0], text)              # way or a refusal alike, as exit_request does (exit_actions.py:53),
        return True                                   # which reads the line less the words said to someone (f654)
    if gp is None:
        if step 4's refusal (a named road), or step 3's refusal in a settlement (as exit_request):
            self.refuse_way(why)
            return True
        return False                                  # in the wild, a direction with no road still explores, as today
    if member: self.leave_by(gp, text, member)
    else:      self.leave_by(gp, text)                # two tests stub leave_by with two arguments (road_seen_709,
    return True                                       # tools/interp_eval.py); the plain call keeps them whole

def refuse_way(self, why):                           # exit_request's own two lines (exit_actions.py:61-62), moved here so
    rows = road_rows as "dir (name)", joined          # the shortcut and the move refuse with the one list; no change to
    self.refuse(why + (f" Roads out of here: {rows}." if rows else ""))   # what the shortcut says

def leave_by(self, gp, text, member=None):          # unchanged but for one line
    ...
    chosen = member or exits.pick(gp, text)          # (f880) the road the reading named is the road taken at the fork
```

The two guards call the same predicates the later lines of `on_move` use (`features.find`, `fresh_trail`,
`toward_trail`); they keep those older rulings ahead of a way out, where the call now sits (below).

**scenes/world.py** `on_move`, one call after the person checks (lines 5231 to 5238) and before the line that asks
whether any place's name holds the destination (5239):

```text
if self.leave_named_way(dest, text):                 # (f880) a way out of here: left by it, never a walk in town
    return
```

It must come before 5239: that line tests `dest in place.name` as a substring, so "north" is caught by the Northern
Tundra and "south" by the South Fields, and a bare direction would never reach a later call `[read: re-check]`. (That
substring test is older and stays; a whole compass word is the only handle it stole.)

So the order a destination not a place meets is: the Chalk Door; already here; a known part reached first in a wild
place (5216); the person here; the person in town; **a way out (new), unless a known part has that name or a fresh trail
leads that way**; a place whose name holds the words (5239, then travel); a known part where nothing grows; a fresh
trail; a landmark seen on a road; a landmark half named, asked (f428); a part a place like this would have; a spot named
by the place or the passage (`part_of_here`); exploring; asking. The f428 ask is not copied into the new path: the
shortcut does not make it either.

`exit_request` (exit_actions.py:58), `goroad_click` (:85) and the one test that calls it directly
(journey_clock_c152_test.py:181) pass no member and behave as today `[read: survey]`.

### What stays as it is `[mine]`

- A fresh animal trail the words go toward wins over a road the same way (f381), and a known part of here by that name
  wins (f394, f812): the two guards ask the same predicates the later lines ask. Both are older rulings; I keep them
  ahead.
- A whole compass word or a pane label at a fork is asked at the fork, exactly as the button and the shortcut ask, and
  that question's answer is read by `exits.pick` from the line, as today. A road named inside a fork is taken without
  asking (the reading already chose it).
- `part_of_here` keeps its loose rule (one shared word of four letters). It is the cause for every destination that
  is not a way out either (a far thing the description names). Raised as a follow-up, not changed here.
- Model calls: `leave_by` can narrate the fork and roll road events inside the move's operation. Both tasks (`narrate`,
  `road_event`) are already allowed there (prepared_470's RECORDED), as every move to a place already does. No new task.
- No data file changes, so the golden hash does not move. No golden recording sends a move to a road or track (the three
  sessions record place ids only) `[read: survey of data/replay/sessions]`; if one replays differently anyway, I stop and
  bring it to you (never re-recorded to pass).
- Multiplayer (doc 45 section 2): the new code reads the acting character (`player_of(self.acting)`) and adds no
  `self.player`. It calls existing functions that take no id and read the one player: `leave_by` (its town from
  `here_top`), `fork_walk` (`self.has`), `road_rows`, `travel_route`, `go_landmark`, `landmark_named`, `fresh_trail`,
  `features.find` (its default place is `ws.player.location`; the new code passes the acting character's). For one
  player they are the same character; giving them an id is doc 45's later work, not this feature's.

### Player-visible consequences

- A move to a road or track out of here now leaves: hours on the road, road events, a fork question where the way forks
  and no road was named. Before, five minutes in town or hours of fruitless search.
- A move to a road that leaves from somewhere else is refused: "The Salt Road does not leave Redstone." followed by the
  shortcut's own list of roads out (the ways toward places not yet known, as the pane lists them) (Q1). Today it is a
  walk in town or a search. This is a new fixed line, in the same style as the shortcut's "No road leads north from
  here."; a refusal like it is rare (one per mistaken road), but it is not the world's own voice. Q1 asks.
- In a town, a move to a compass direction no road takes is refused with the shortcut's own "No road leads north from
  here." and the same list. Today it is "You don't know a way there from here." from `travel_route`.

### Test, written first: tools/sim/way_out_move_880_test.py

Away from Parth and the Greywood, which found it `[run: the ways out of every top place, listed with exits.groups]`:

| Case | Where | Expect |
|---|---|---|
| road id, whole name, any case, with and without "the" | Riverhaven `valley_road`, "The Valley Road", "valley road" | north, that road |
| a road named inside a fork | Riverhaven NE (unnamed, `lakeshore_road`, `southern_route`): `lakeshore_road` | that road's end, no fork question |
| a road named inside a fork, in the start town | Parth `red_road` (east fork with the King's Road) | Redstone's way, no fork question |
| whole compass word or pane label at a fork | Redstone "east" (`well_road`, `sun_road`) | the fork question, as `#goroad east` asks |
| a name beats a direction | Frostholm "the North Road" (`north_road` leaves south) | south, not the Cloud Stair north |
| whole compass word, one way | Riverhaven "southwest", "South-West" | the Coast Road |
| pane label | Riverhaven "a track southeast", Blackpine Forest "a track north" | that track |
| a road from its other end | Kelpmoor `salt_road`, Greyhollow "the Old Quarry Road" | leaves by it |
| not a handle: part of a name, a short form | Riverhaven "lakeshore rd", "NE"; Redstone "the well" | not a way out (today's path) |
| a road that leaves elsewhere, in a town | Redstone "the Salt Road" | refused, every way out listed; clock unchanged |
| a road that leaves elsewhere, in the wild | Blackpine Forest (every wild top place in data has danger) "the Salt Road" | refused; clock unchanged; not an exploration |
| a direction word held inside a place's name | Parth "south" (the South Fields), Riverhaven "north" (the Northern Tundra) | the way south / north, not the place |
| no road that way, in a town | Redstone "north" | "No road leads north from here." and the shortcut's list |
| no road that way, in the wild | Blackpine Forest "east" | today's path (explore) |
| one list for both refusals | the shortcut ("head north" in Redstone) and a move to "north" | the same text |
| the refusal when every road out leads somewhere known | Redstone with every neighbour visited, "the Salt Road" | the line alone, no empty list |
| a landmark on a road that leaves elsewhere | Redstone, a seen landmark on the Salt Road, named wholly | there (f709), not refused |
| a fresh trail the same way | a wild place with a fresh trail toward its pane-label track | the trail is followed (f381), not the road |
| a landmark kept on the road, named wholly | a road with a seen landmark, destination naming road and landmark | there, not the far end (f709) |
| the same as the button | from a fixed seed, move to `red_road` vs `#goroad west` in Redstone | same place, same minutes |
| unchanged | a spot in town, a person, a place id, a road stop, a dungeon | as today |
| the found cases, last | Parth `old_quarry_road`, `kings_pass`, `salt_road`, `a track northwest`; Greywood `a track southeast` | leave |

Then `--changed` on the touched modules and the fences named for new scene code (actor_632, acting_character_630,
owned_state_633), roads_test, road_seen_709, journey_clock_c152, prepared_470; the full suite at the end, before asking
to commit.

### Questions `[open]`

- **Q1. A road that leaves from somewhere else.** Your decision on plausible requests answers "yes, yes at a cost, not
  here but somewhere else, or no", and on far places "it can ask" (review Q17). The plan refuses: "The Salt Road does
  not leave Redstone." with every way out listed. Should it also say where the road does run, naming only places the
  player already knows ("It runs from Parth.")? Or ask whether to head for its nearest known end? And should the line be
  told by the narrator in its own words rather than printed as is (pillar 2's "the world's own voice")? The shortcut's
  "No road leads north from here." is printed as is today. I recommend the refusal printed as is, with the known end
  named; heading there by itself is a larger change.
- **Q2. The reader is not shown the ways out (the class fix for live play).** f880 fixes the engine for a correct
  reading. But in the real game the reader is shown the ways out only as the places they lead to, with no road name or
  direction (engine/candidates.py:77), so it cannot read "go NE" or "the quarry rd" right: in run 2 it sent "go NE" to
  the Greywood, which lies northwest `[measured: c248 reads.jsonl.gz, reader A]`. Showing the reader each way out as a
  handle (the road's id with its name and direction, or the pane's label for an unnamed track) is what makes partial
  names and short forms the reader's job, as the one reader decision wants. I recommend building it here as f881,
  right after f880, unless you want it with Codex's reading work.
- **Q3. Parth's description and the map disagree.** Parth's "roads leave in every direction" line puts the King's Road
  south and the Salt Road southwest; the map's ways out put the King's Road east and the Salt Road southeast. Your
  ruling (review Q16) is that those lines come from map.yaml. A follow-up feature to make every "Roads leave" line
  agree with the map's directions, or leave it?
- **Q4. `part_of_here` stays loose.** It walks any destination sharing one word of four letters with the place's
  description into a five-minute local walk. f880 takes the ways out away from it; the rest of its class (a far thing
  the description names) remains. Add it to the list after fault 7?

### Not in f880

The exit shortcut taking whole lines with several acts (fault 4), the reader's candidates (Q2), the description that
disagrees with the map (Q3), `part_of_here`'s rule (Q4), and what the narrator is told on arrival (unchanged).

## f881: the reader is shown each way out of here (pillar 2)

**Status: approved 2026-12-06 and built, switched off; committed. The live measure waits for the owner's window. Switched
off until a live measure says keep it.**

### What the player sees today `[measured: c248 reads.jsonl.gz, reader A; read: survey]`

The exit shortcut takes "head north" or "take the King's Pass" before any reading, but not "go NE", "go se", "n up the
quarry rd" or "salt rd to sea pls" (it knows whole direction words and whole road names only). Those reach the reader,
which is shown the ways out only as the places they lead to (`greywood: the Greywood (forest)`), with no road name and
no direction (engine/candidates.py:77, rendered `pid: name` at scenes/world_prompts.py:86). So it guesses. In run 2 it
sent "go NE" to the Greywood, which lies northwest; turned "salt rd to sea" into a question to a farmer; turned the NW
track into three hours of exploring; and "n up the quarry rd" into a walk in town.

### The class `[mine]`

Every line that means a way out of here by its road's name (whole, partial or shortened) or by its direction (whole or
shortened), in every town and wild place. The reader can map "NE" or "quarry rd" to a way out only if it is shown the
ways out with their names and directions. This is the one reader decision at work: the engine offers, the reader
chooses, and the engine stops reading the words again (f880 honours only exact handles).

### The change (pseudocode)

**data/rules/interpret.yaml**: one key, beside `most_places`:

```text
ways_out_shown: false     # (f881) each way out offered to the reader by road and direction; on only if the live corpus says so
```

A switch in data, as the one reader decision asks (GOALS.md: "behind a switch in data, kept only if the measure
improves"). Adding the key moves the data hash, so the goldens and fight fixtures are re-stamped (inputs unchanged
while it is off) with the rebless skill after review. Editing data/replay/interp_cases.yaml does not move the hash
(storage/statehash.py:186, `replay` is not game data) `[read: review]`.

**engine/candidates.py** `places(world, here, text, ways=False)`: the handles join the "sure" tier right after the
neighbouring places, so they count inside `most_places` (which only ever cuts the last two tiers), as that key's comment
promises:

```text
if ways:                                       # (f881) each way out by its road and direction, never where it leads
    town = W[top].name
    for gp in exits.groups(world, top):
        forks = len(gp.members) > 1
        for m in gp.members with a road:
            sure[m.road.id] = f"{m.name} (a road out of {town}, {gp.dir}" + (", at a fork" if forks else "") + ")"
        if forks:
            sure[gp.dir] = f"the way {gp.dir} (out of {town}; it forks)"            # not a road's name: a direction alone
        elif no member has a road:
            sure[gp.dir] = f"{gp.label} (a way out of {town})"                      # the pane's own label, "a track south"
```

(`places` returns names for the sure tier from the dict rather than from `W`, for these ids only; today's entries are
unchanged.)

**scenes/world.py** `interpret()`: passes `ways = cand.I["ways_out_shown"] and features.walked_to(place) and not
me.delve and not self.combat`, `me` the acting character. Nothing else in interpret changes; ids that are not places
pass the tagging loop untagged (world.py:4860) `[read: review]`.

**tools/interp_eval.py**: `--ways-out on|off` sets the key for a run, as `--zone-key` sets combat.yaml's for the fight.

Parth with it on shows 9 handles. They count inside `most_places`, so in a town whose list is full they take the room of
the last tiers: in Parth nine places inside neighbouring towns drop out and the request is 10 characters shorter, not
longer `[run: the build]`. A place the words name is in the first tier and never drops; offline, none of the corpus's 39
moves loses its right destination from the list with the key on `[run: candidates.places over interp_cases.yaml]`. No
town has more than 7 directions or 7 named roads. The compound reader (behind DND_COMPOUND_ROUTING, off by default) is
not given the handles; the live measure runs with it unset.

No instruction text changes: the move kind already says "they want to go to one of the PLACES", and the explore kind
"Naming a place from PLACES is move, never explore" (engine/actions.py:79-86). The ids are road ids (none collides with
a place id) and compass words, which f880 already honours.

### What it does not change `[mine]`

- The neighbouring places stay in the list: "walk to Ironvein" is still a move to a place. They already show the reader
  neighbours the player has not heard of, which the pane hides (candidates.py:77 against exit_actions.py:33-44). That
  is older and the reader's input, not the page; not changed here.
- A plan repair, `move_to_present` (world.py:3995-4009), drops a move to anything not a place when a talk to someone
  here follows ("go NE and tell Hollis goodbye" would lose the move). It is a repair; fault 3 (repairs, measured by
  Codex first) is where it is judged. Named there, not changed here.

### The measure, and what it decides `[owner: the one reader decision]`

The offline bench replaces `interpret()` and `on_move` (tools/interp_eval.py:196, 213), so offline the switch cannot
change anything by construction `[read: review]`. The measure is live only:

1. Three live runs of the whole corpus, in one window on your card, on the bench's own seed (3; each call's seed is
   hashed from it, llm/gateway.py:82-90): **off, off again, on**. The off-against-off run is the noise floor.
2. Report: paired flips (pass to fail, fail to pass) by kind, off against on, beside the same count off against off;
   the way-out cases apart from the rest.
3. Kept on only if the way-out cases gain beyond the noise floor and no kind falls by more than two cases (doc 39's
   bar), unless you rule a change fair. Then, on your yes, the default flips to on and the three goldens that record
   the reader's request (stub_short 31 calls, stub_party 11, stub_fight 5) are re-blessed; never re-recorded to pass.

### Corpus cases (data/replay/interp_cases.yaml)

Only lines the exit shortcut does not take (no whole direction word with a leaving or road word, no whole road name),
so the reader sees each one. Three are the c248 lines; the rest are the class elsewhere:

| Line | Where | Right reading |
|---|---|---|
| "go NE" | Parth | move `kings_pass` |
| "n up the quarry rd" | Parth | move `old_quarry_road` |
| "Follow that track NW out into the woods." | Parth | move `northwest` |
| "sw" | Riverhaven | move `coast_road` |
| "take the lakeshore rd" | Riverhaven (a fork) | move `lakeshore_road` |
| "go e" | Redstone (a fork) | move `east` |
| "se pls" | Redstone (an unnamed track) | move `southeast` |
| "n" | Blackpine Forest (a wild place, tracks only) | move `north` |
| "salt rd" | Kelpmoor (the road's other end) | move `salt_road` |
| "the blackpine rd" | Greyhollow (a fork) | move `blackpine_road` |
| "salt rd" | Redstone (a road that leaves elsewhere) | move "the salt road" by name; f880 refuses it |
| "walk to Ironvein" | Parth | move `ironvein` (a place, never the road) |
| "go to the market" | Parth | move to the market (never a road) |

Seen while choosing these, for fault 4 (not f881): in Frostholm "take the north rd" is taken by the shortcut as north
(the Cloud Stair), though the North Road leaves south. The shortcut reads "north" in the line before any name.

### Tests

tools/sim/way_handles_881_test.py: `candidates.places(..., ways=True)` gives exactly the handles above for Riverhaven,
Redstone (a fork), Frostholm, Blackpine Forest and Parth, inside `most_places`; none in a road stop, a dungeon, a delve
or a fight; with the key off the interpret request is byte for byte today's (captured from the stub); with it on the
request holds the handles. Then candidates_test, whole_plan_849 and the goldens (they pin the request), interp_eval_test,
and the re-stamp checks the rebless skill lists.

### Questions `[open]`

- **Q5.** The thirteen corpus cases and their right readings above: rule each, or change any.
- **Q6.** The live measure is the whole corpus three times on your card with the game's model server (a good while).
  When can you give that window? Until then f881 sits in the code switched off.

## Fault 2: a search or a forage keeps what the player is looking for (f882; pillar 2)

**Status: built (review fixes in: the meeting rolled first, the same time as "other"); fourth draft, approved by the
owner 2026-12-06 ("Approve f882"; Q9 "Keep the roll"; Q10 "Keep it"), after
four reviews and the owner's choice "Split: safe now, danger later". f882 builds the safe half; the dangerous half and
the search for a person by trade wait for a reader-led design.**

### What the player sees today `[run: c248 traces; read: survey of on_search and on_forage]`

- In a safe place, every search with a subject gets the same cue, "There is no wild game or danger here. Describe the
  search and what ordinary things they notice instead.", no time, nothing found or refused: a jack in a wreck, wood
  smoke, anybody else hurt, a priest (R01-k026, k045, k118, k129).
- Foraging for anything but the four growing goods silently gathers those instead: firewood, dry wood, edible mushrooms
  and moss became yarrow, silverleaf and wild garlic, with nothing said of what was sought (R01-k070, k151, k156, k171).
- In a dangerous place a search for anything becomes an animal hunt ("look for water": a cockatrice fight, R01-k165;
  black-bear tracks saved as "sought: water", R03-k019). **Not in f882** (below).

### Why `[read]`

```text
on_search(intent)                                 scenes/world.py on_search
    markers, a spared camp, Maren's hunt, a dungeon, the part stood at, a matter's find, a growing good, a named person
    not place.danger -> the "no wild game" cue    the subject is never read
    else the hunt
on_forage(intent)                                 scenes/inventory_actions.py on_forage
    plant_sought(seek) or None -> the biome's herbs, whatever was sought
```

The game already has the place for a subject no rule covers: the act's one ruling (engine/act.py `act`, reached from
`on_other`; the owner's f603: "every improvised line outside a fight goes to the act's one ruling"). It rules yes, yes
at a cost, not here, or no from what the scene holds, keeps the ruling, and makes what it grants real.

### Why the split `[owner: 2026-12-06; read: three reviews]`

In a dangerous place a subject must first be sorted: a creature to hunt, or something else to rule on. Every engine
word rule for that failed review: the existing match is a substring test ("water" is Water Elemental, "jack" Jackal,
"smoke" Smoke Wraith); a head-noun rule still caught everyday words (tree, pack, flame, scout, sword) and broke
"wolf tracks". Sorting the subject is the reader's job under the one reader decision. So the dangerous half waits for a
design where the reader is offered the creatures that live here as handles (as f881 offers the ways out), measured in
the same live window. A safe place and a forage need no such sorting, so they are fixed now.

### The class `[mine]`

- **A search with a subject in a safe place** that reaches the place where the "no wild game" cue is today. A safe
  place has no hunt, so every such subject, a creature or footprints included, goes to the ruling. A subject foraging
  knows (below) forages, as a growing good does today. The empty search keeps today's cue.
- **A forage with a subject.** Its handler has a rule for a growing good named by its whole name (today's
  `plant_sought`, unchanged) and for the kinds it gathers, named in data (`inventory.yaml forage_words: [herb, plant]`,
  singular or plural: the forage kind's own definition, engine/actions.py, "herbs or plants"; Q10). Every other
  subject goes to the ruling, before "nothing worth gathering grows here". The empty forage is unchanged.

Also named (f882's own, after the build's review): `forage_knows` reads the forage words anywhere in the subject, so in
a safe place "look for the herb seller" or "a plant pot" forages ("nothing worth gathering grows here" in a town). It
belongs with the person-by-trade search (f883, later) and the loose-matching follow-up.

Named boundaries, older branches that answer a search before its subject is read `[read: re-check]`: a matter's find
path answers any search at its place ("finds what they were looking for", engine/matters.py:382-447); the part the
player stands at is chosen by a loose word test (scenes/part_actions.py spot_target: "here" inside "there"); a growing
good named anywhere in the subject forages ("silverleaf seller"); a subject naming two things ("silverleaf and moss")
gathers the first. They join the follow-up on loose matching (with part_of_here and features.find), not f882.

Not in f882: a search in a dangerous place or a dungeon; a search for a person by trade (f883, later); tracks in a
dangerous place.

### The change (pseudocode)

```text
scenes/world.py on_search, the safe-place branch (where the cue is today):
    if not self.place.danger:
        if intent.seek and self.forage_knows(intent.seek):
            self.on_forage(intent, text); return    # (f882) "search for herbs" in a safe place forages
        if intent.seek:
            self.rule_on_sought(intent, text)       # (f882) a safe place has no hunt to swap in: the subject is ruled on
            return
        today's cue; return

def rule_on_sought(self, intent, text):             # scenes/world.py, beside on_other
    act.act(self, self.acting, intent.summary or text, text)      # on_other's own last line

scenes/inventory_actions.py on_forage, first:
    if intent.seek and not self.forage_knows(intent.seek):
        self.rule_on_sought(intent, text)           # (f882) dry wood, mushrooms, moss: ruled on, never other plants
        return

def forage_knows(self, seek) -> bool:
    return self.plant_sought(seek) is not None or (a word of seek, singular, is in inventory.yaml forage_words)

on_search's earlier step that sends a growing good to forage stays plant_sought alone, so a dangerous place is
untouched ("plant creatures" there still hunts) `[as built, after the build's review]`.
```

So "search for herbs" and "forage for herbs" both gather; "garlic" alone (not a whole name) is ruled on, which may grant
garlic as any act may yield a real item.

Model calls: one `act_ruling` for a fresh subject, none for a kept one. A call inside an operation is asked outside its
transaction (f485, llm/gateway.py:204; engine/asked.py:164); `act_ruling` is not in prepared_470's RECORDED. The test
drives a real turn and checks the operation's legacy list holds no act_ruling.

The data key moves the data hash: the goldens and fight fixtures are re-stamped with the rebless skill after review
(their search turns have no subject or are in a dangerous place, so none should replay differently).

Multiplayer: `rule_on_sought` passes the acting character; `act.act` takes it already. The safe-place test reads
`self.place`, which is the one player's place (world.py:263), as on_search does throughout; named, not changed.

### A risk to test, not yet a change `[read: act.py:326-334]`

A kept ruling is found by the whole line's words. Two ruled steps in one line ("forage for moss and look for a lost
ring") would share one key, so the second could take the first's ruling. on_other has the same exposure today. The test
holds such a line; if the second step takes the first's ruling, I bring the fix to you before building it (it touches
act's key, which every improvised line uses).

### Tests, written first: tools/sim/sought_ruled_882_test.py

Away from the found cases (they come last): in two towns other than Parth, "look for a loose cobblestone", "search for
chalk marks", "look for wolves" and "look for footprints" reach the ruling (the stub's ruling recorded; no cue); an empty
search keeps the cue; "look for <a named person>" stays f404; "search for silverleaf" forages; "search for garlic" is
ruled on; "search for plant creatures" in a dangerous place hunts as today.
Forage in a forest or farmland other than the Greywood: "acorns", "pine resin", "firewood", "wild mushrooms", "garlic"
reach the ruling and gather no herb; "herbs", "plants", "wild garlic" and an empty forage gather; "search for herbs" in
a town forages; a subject where nothing
grows is ruled, an empty forage there still hears "nothing worth gathering". A kept ruling is not asked twice; a real
turn's operation holds no act_ruling; a second character's search rules on their own words; the two-ruled-steps line.
Unchanged, pinned: a search for water in a dangerous place still hunts (the half that waits). Then the survey's search
and forage tests, prepared_470, the goldens.

### Questions `[open]`

- **Q9.** A forage with a subject ruled on in a dangerous place: also roll foraging's own chance of a meeting (as
  gathering herbs there does), or no roll? I recommend the roll: time spent in the wilds is time in danger.
- **Q10.** `forage_words: [herb, plant]` is the engine reading the subject's words, which the one reader decision says
  to stop; it is the forage kind's own definition ("herbs or plants") written as data, so "forage for herbs" keeps
  gathering. Keep it (recommended), or send every subject but a growing good's whole name to the ruling?

### Later, with the reader-led design (not planned yet)

- The dangerous half: the reader is offered the creatures that live here (and the current quarry) as handles; a
  search whose subject is a creature handle hunts, any other subject is ruled on. Same switch-and-measure as f881.
- f883: a search for a person by trade, from the town's people (needs a lookup by trade word; `ROLES_OF` is keyed by
  building).

## Found while building f882: two proposals (f885, f886), not yet planned in full

**f885 (first proposal, superseded by the f885 plan below: not the step's words, its place among the line's ruled
steps):** `[run: f882's test; read: engine/act.py
326-334]`. A kept ruling is keyed on the whole line. In "forage for moss in the gutter and look for a lost coin", when
the first step's ruling is made but makes and changes nothing, the second step is never asked: it is resolved on the
moss ruling. on_other has had the same exposure since the line-wide key (f594; f839 added the earlier steps not done to
it; any line with two improvised steps); its fix may move the goldens' kept rulings. f882 makes it easier to
reach. f882's test pins it as a known failure. The fix belongs in act's key (every improvised line uses it), so it gets
its own plan: the key takes the step's own words with the line, so two steps differ and the same act asked again still
finds its ruling. No past-save compatibility is kept (owner 2026-12-01).

**f886: the reader is told what a forage seeks** `[read: engine/actions.py:124]`. The forage kind declares no field to
fill, so the live reader is not told to put "moss" in `seek`; f882's forage half then never sees a subject, and
"forage for moss" gathers herbs as before. c248 supplied the field directly, which is why it showed the fault. Telling
the reader to fill it (`fills=("seek",)` and "put what they gather in seek") changes what the reader is sent, so under
the one reader decision it goes behind its own data key, shipped off, and is measured in its own run in the same live
window as f881 and f884, reported apart so the results do not mix.

### f885: two improvised steps of one line each get their own ruling `[planned; survey: f885_survey]`

**Status: second draft, approved by the owner 2026-12-06 ("Approve f885"); built. After the build's review the owner
ruled "Guard it": for a line's second and later ruled steps a kept ruling is reused only if it was kept for the same
step's words, so a step whose earlier neighbour dropped out on a retype is never resolved on that neighbour's ruling;
the cost, accepted: a later step the reader words differently on a retype is asked again. The first ruled step is
unguarded, as today.**

**What goes wrong** `[run: f882's test; read: survey]`. A kept ruling is found by the whole line's words
(engine/act.py `ruled_key`, 330-341, looked up by `kept`, 403; kept in `decide`, 866-869, before the roll). In "forage
for moss in the gutter and look for a lost coin", the first step's ruling is kept; the second step builds the same key
and is resolved on the first's ruling, never asked. The same fault twice more: `wait` (act.py:959-960) dedupes the acts
waiting for a ruling on the line's words, so when both steps wait the first is lost; and `take_up` on a later turn runs
with no step (ws.step is cleared, world.py:3888), so a second step taken up is kept under the plain key and replaces the
first step's ruling (act.py:439). Every caller that hands `act.act` one step of a line has it: `on_other`
(world.py:7057), `rule_on_sought` (f882, 7063), `forced_talk` (5472). The road option (3857) passes the line as the act
and `contract_ruling` keys its own; neither changes.

**The class** `[mine]`. Every line with two or more improvised steps (an act ruled on, a search or a forage ruled on, a
forced talk), anywhere, on the turn and when taken up later.

**Why not the step's words, nor its index in the plan** `[read: survey, review]`. The step's words are the reader's
summary: two typings of the same line can be summarised differently, and a key on them would re-roll a ruling the owner
ruled must never re-roll ("the ruling is kept, a no included, so asking again never re-rolls it"; "the same act under
unchanged circumstances reuses its ruling", GOALS.md). The step's index in the plan shifts when the reader, or a kept
repair (move_to_present, walk_after_word), adds or drops a move or a talk in front: the first improvised step would then
take the second's index and its ruling, the fault again. The step's **ordinal among the line's steps that reach the
ruling** shifts only when an improvised step itself is read differently.

**The change.**

```text
engine/act.py:
    act(ws, actor_id, words, text)                      # signature unchanged (four tests spy it with four arguments)
        n = ordinal(ws)                                  # (f885) 0 for the line's first ruled step, 1 for the second ...
                                                         # counted from ws.plan_now: earlier steps marked as ruled
                                                         # (a mark of f885's own on the intent, set when act.act runs
                                                         # for it); 0 when there is no plan or no step
        key = ruled_key(ws, actor_id, text, nth=n, road=..., offered=...)
    ruled_key(..., *, nth=0, ...): words_key(text) (+ f839's hash, as today) + (f"|n{nth}" if nth else "") (+ c210's)
    decide(..., nth=0): rebuilds its key (867, 869) with the same nth
    wait(...): the pending row stores nth; the dedupe is on (the line's words, nth, the place), not the full key
    take_up(...): passes the stored nth to decide, so a later step never lands on the first step's key
```

The first ruled step of a line keeps today's key exactly: a line with one improvised step finds what it finds today,
and refused_thing_839's check (the bare key is the line's words) holds. The same line typed again, even with a move
added or dropped in front, gives each improvised step the same ordinal and its own kept ruling. The ordinal is counted
from the plan the turn restores on every fresh ruling (world.py:2096, 2136), never from a counter on the scene, which a
restarted attempt would count twice.

**Tests, written first:** tools/sim/step_rulings_885_test.py: in two places away from f882's cases, a line with two
improvised acts asks two rulings and keeps two; the second step is never resolved on the first's ruling (made with no
change, made with a change, refused); the same line typed again asks nothing and reuses both; **the same line typed
again with a move added in front** reuses both, each its own; a line with one improvised step keys and reuses exactly as
today; two waiting steps both wait and both are taken up, **neither overwriting the other's ruling**; a second
character's steps key apart; f882's two KNOWN checks turn to plain passes. Then act_595, act_switch_603, act_ruling_594,
refused_thing_839, the c210 road and relief tests (road_rescue_live_drafts_c210 spies act with four arguments),
ruling_test, sought_ruled_882, and stub_short (its act calls, inputs 27, 33 and 34, are one step each, ordinal 0: they
should not move).

**No data, no new store**; kept rulings stay capped (64 a character, 60 days) and pending acts by `most`. Saves keep no
compatibility (owner 2026-12-01): a multi-step line's old kept ruling is simply not found.

### f886: the reader is told what a forage seeks, behind its own key `[planned; owner's order: before the live window]`

**Status: approved by the owner 2026-12-06 ("Approve f886"; the four corpus cases "All right as listed"); built, full suite
954/955 (gui_test a load flake that passes alone), committed on the owner's yes. Ships switched off; measured in its own
run in the live window.**

**Why** `[read: engine/actions.py:124; scenes/world_prompts.py:9]`. The forage kind declares no field to fill and its
instruction is "they gather, forage, pick or collect herbs or plants", so the live reader is not asked to put "moss" in
`seek`. f882's forage half (a subject foraging has no rule for goes to the act's ruling) then never sees a subject in
live play. The reader's instructions are the system text built when the program loads (INTERPRET_SYSTEM).

**The change.**

```text
data/rules/interpret.yaml:
    forage_seek_told: false      # (f886) on: the forage kind asks the reader to put what is gathered in seek
engine/actions.py, the forage kind:
    fills=("seek",) only when the key is on; its instruction gains "Put what they gather in seek." only when on
scenes/world_prompts.py:
    the system text is chosen by the key at request time (built once per value, both kept), so with the key off the
    request is byte for byte today's
tools/interp_eval.py:
    --forage-seek on|off sets the key for a run, as --ways-out does
```

**Corpus** (data/replay/interp_cases.yaml), for the owner to rule before writing: Blackpine Forest "forage for moss"
(forage, seek moss), Riverhaven "gather some dry wood for the fire" (forage, seek dry wood), the Greywood "pick some wild
garlic" (forage, seek wild garlic), and "forage a while" (forage, no seek).

**Tests, written first:** tools/sim/forage_seek_886_test.py: with the key off the request is byte for byte today's;
with it on the forage instruction carries the seek sentence and data_check's fills check passes; a stubbed reading with
seek "moss" reaches f882's ruling; the corpus cases pass offline. The data key moves the hash: re-stamp after review.

**Measure:** its own run in the window (off, and on with only this key), reported apart from f881 and f884. Kept on only
if the forage cases gain beyond the noise floor and no kind falls by more than two cases.

## Fault 3: repairs that override a reading (measured by Codex, c250; the owner rules each rule)

**Status: ruled by the owner 2026-12-06: drop grounded_item, to_the_named, drop_restatements ("Drop all three"),
deal_then_word ("Drop it") and gesture_only ("Drop it"); measure narrated_talk alone first and keep name_the_target,
tidy_fields, scrub_markup and the audit's merge ("Measure narrated_talk alone; keep the rest"). The drops are planned
next as f887 (one clause: the five rules the owner ruled against leave the repair table); Codex's request for
narrated_talk alone is in the shared notes (narrated-talk-codex-request.md).**

### What was measured `[measured: Codex's c250 step1.md, untracked in the dnd_ai-cit worktree's reader_harm_c250 folder, spot-checked]`

The repair table (scenes/plan_repairs.py, scenes/listening.py, and the audit's merge of repeats) rewrites a reading
before it runs. It was built for misreadings. Codex replayed the 216 c248 lines (three seeds each, 648 reads) with the
table on and off, twice: with the owner-checked correct readings, and with the game reader's own readings from run 2
(reader A). Two AI judges voted on every changed read; a fresh pair re-judged the 47 changed reads and agreed 47 of 47.

| Readings | Harmed with the table off | Harmed with it on | Harms added / removed |
|---|---|---|---|
| Correct (gold) | 120 of 648 | 135 of 648 | 15 / 0 |
| The game reader's own (A) | 158 of 648 | 168 of 648 | 11 / 1 |

So the table hurts correct readings and, on the reader's own readings, it adds eleven harms for one it removes. The one
it removed: `tidy_fields` moved the hunter from the destination slot to the listener ("go see the hunter about a bow").

**Limit:** the table was switched on and off as a whole. A rule's row below says what happened on the reads where that
rule fired, inside the whole chain; it cannot say exactly what dropping that rule alone would do (rules overlap: the
audit merged the bandage copies that `grounded_item` made).

### Each rule, in plain words

| Rule | What it does | Reader's own readings (fired / harm added / helped) | Correct readings (fired / harm added) | Recommendation `[mine]` |
|---|---|---|---|---|
| grounded_item | Swaps an item not named word for word for the first pack item the line names | 3 / 2 / 0 | 3 / 3 | **Drop.** Sold the bandage the player said to keep. |
| to_the_named | Re-addresses a talk to a person whose full name is in the line | 3 / 3 / 0 | 3 / 3 | **Drop.** Sent the order meant for Ken to the trapped merchant. |
| drop_restatements | Deletes a later look it takes for a repeat | 8 / 0 / 0 | 6 / 6 | **Drop.** Deleted a listen at the well and a comparison of goods; never helped. |
| deal_then_word | Moves a purchase ahead of the speech before it | 10 / 3 / 3 (unclear to clear) | 0 / 0 | **Drop.** It reorders the line's steps, against your ruling of 2026-12-01 (steps one at a time, in order). |
| narrated_talk | Shortens or removes speech it takes for narration | 12 / 8 / 0 | 0 / 0 | **Measure alone first.** On work/30 and work/41 the harm was done by grounded_item and to_the_named later in the chain. |
| gesture_only | Turns a talk into a gesture when a gesture word appears | 2 / 0 / 2 (unclear to clear) | 3 / 3 | **Drop.** It read the noun "bow" as a gesture; the reader can read a wink as an act. |
| name_the_target | Fills a missing seller or listener the line names | 5 / 0 / 3 (unclear to clear) | 0 / 0 | **Keep.** |
| tidy_fields | Moves a person from the wrong slot to the listener | 12 / 0 / 1 (harm removed) | 0 / 0 | **Keep.** The only rule that removed a harm. |
| scrub_markup | Trims markup from speech | 1 / 0 / 0 | 3 / 0 | **Keep.** No effect either way. |
| audit merge (fix) | The audit removes repeated steps | 10 / 2 / 0 | 3 / 3 | **Keep for now.** Its harms were merging what grounded_item made; it is the audit, not the table. |

Your approach review of 2026-11-17 already ruled that a misread found in play is recorded as a corpus case, never given a
repair of its own `[read: GOALS.md]`; the four drops follow that ruling.

### Next, after your rulings

The drops are one feature each (one clause per feature), tested on lines other than the ones that found them, with the
interpretation corpus offline to show which `not_by` and `owed` cases move. For `narrated_talk` (and any rule you want
checked singly), I write Codex a request to switch that one rule off alone on the same 648 reads.

### f887: the five repairs the owner ruled against leave the repair table `[planned; survey: f887_survey]`

**Status: approved by the owner 2026-12-06 ("Approve; list the cases first"); built, full suite 952/952, committed on the owner's yes.** One clause: the table loses grounded_item, to_the_named,
drop_restatements, deal_then_word and gesture_only. They share no helper that goes with them; no data key belongs to
any; no golden replays differently (every recorded plan is one step, none an item kind, none a hire target, no nod or
wave word) `[read: survey]`.

**Where they are.** scenes/listening.py:25-27 (grounded_item order 57, gesture_only 85, to_the_named 145) and
scenes/plan_repairs.py:133, 137 (drop_restatements 130, deal_then_word 165), all gathered by `plan_repairs.gather`.
Removing the rows leaves helpers others use (`said`, `GENERIC`, `Listening.GESTURE` for journey_motion, the addressing
helpers); only the five's own private words go (`ITEM_KINDS`, `is_coin`, `SPEAKING`, `LOOKING`, `RELEASE_WORDS`, `STOP`,
`words()`, `DEALS`, `GOING`).

**What it costs, which c250 could not see** `[read: survey; mine]`. The five were built for misreadings found in play
(f395, f417, f667, f333). The interpretation corpus holds about 23 cases where a reader's misreading is put right by one
of them: a coin line read as a give of the wrong item (grounded_item, 1), a nod read as speech (gesture_only, 1), words
for a named person aimed at the companion who spoke last (to_the_named, 6), a sale or a taking put before the words
(deal_then_word, 5), and a step the reader added that repeats another, an attack after a spell that already strikes or
an ingredient used again beside the craft (drop_restatements, about 9). c248's 216 lines held none of those misreadings,
so c250 measured the repairs only where they misfired. With them gone, a live misreading of those kinds runs as read:
a duplicate step acts twice; a word meant for the guard goes to the companion. Your approach review already ruled the
way such misreads are handled: recorded as corpus cases, never repaired.

**The corpus, as that ruling says.** Each of those cases keeps the outcome you ruled fair; its `plan` becomes the right
reading (so the engine gets it right without a repair) and its old plan is recorded as the reader's `misread` (f818's
field), which the live measure counts as the reader's. The six `not_by` entries naming a removed rule (interp_cases.yaml
966, 981, 986, 1001, 1041, 1076) lose that entry; their readings are already right. I list every changed case for you to
check before it is written (Q17).

**Tests.** line_patterns_648 (its census counts and the `made_wrong` fixture that rests on grounded_item),
addressed_talk_650, deal_first_667, left_lying_417, own_words_845, audit_test, unsaid_825, and direct calls in
ruling_test, addressing_forms_841, observation_reader_c125: each check that pinned a removed rule's rewrite is removed or
turned to pin its absence; nothing else in them changes. tools/sim/repairs_dropped_887_test.py, written first: each of the
five no longer rewrites a plan it rewrote (one line per rule away from c250's cases, the c250 lines last: the bandage
kept, Ken spoken to, the listen at the well kept, a purchase left after the words, "bow" left a noun); the kept rules
still act (name_the_target, tidy_fields, scrub_markup); the whole corpus offline passes with the changed cases.

**The owner's case rulings (2026-12-06), after the list of 22 changed cases:** the two cases that say the words before
the deal (Odo's fair price and the sale; the priestess, "the work is done", and the receipt) expect the line's order,
talk then sell or give ("In order; plan the real fix"): the priestess answers before the receipt reaches her, the play
fault f667 was built for, until a follow-up lets a talk's reply know the line's later steps. The three contract lines
said to the clerk read the taking first, then the words ("Take it, then the words"). `misread` is recorded only for the
10 cases that come from recorded live runs; the 12 written by hand just get the right reading ("Misread only for the
10 real ones").

**Questions, answered** `[owner, 2026-12-06]`
- **Q17.** "Approve; list the cases first": 22 cases listed and ruled (above).
- **Q18.** Dropped as ruled; the misread rate is counted in the live window.
- **The night's silverleaf.** A replay fixture (data/replay/scenes.yaml grounded_coins) held a real night's misread,
  "I hand over five silver coins to the merchant." read as giving the silverleaf, which grounded_item put right. The
  fixture now reads the coins, and the night's misread is kept as one more corpus case with `misread` ("Yes, keep it as
  a case"). The cost, plainly: that live misread would now give the silverleaf away; the measure counts it.

### Also found: a pack item named by its id is refused `[read: parent session's note of c250 step 2 and c247]`

Reader A named the lamp oil and the buyer right on three reads; the pack lookup refused `lamp_oil` with "You aren't
carrying that." (engine/inventory.py, about line 234, replaces underscores only in the pack's text). Codex's c247 saw the
same and cautioned that making ids match alone can turn a misread slot into a wrong sale. It is a fault of fault 7's
kind (a lookup that refuses what is there), shared with the selling path the Sell-fix session owns. Added to the list
for you to rank; not planned.

## Fault 4: the exit shortcut takes a line with several acts (f884; pillar 2)

**Status: second draft, approved by the owner 2026-12-06 ("Approve with those": Q13 yes, the late talk intercepts stand
aside too; Q14 refuse; Q15 move_to_present measured alone by Codex). Ships switched off, behind its own key; the fault
stays live as shipped until the live measure. Q16's four corpus cases "All right as listed". After the build's
review: "Keep Maren's rows" (only the exit row and hire_late stand aside; the late rows for lines said to Maren stay, by
the owner's decision of 2026-11-24 that no model read is added for each line typed while Maren is beside the player;
the cost, accepted: "Thanks Maren, off to the north gate" stays a talk and the leaving is lost), and the readings with
the key on of the existing exit and late-talk cases "All right as listed". Rows 10 to 85 (errand, trial, party, camp,
mentor, spell book, hire, farewell) still take a line of several acts whole: named, not changed here. The board case
"Thanks Maren, off to the north gate": "Talk to Maren, then move north". Built, full suite 954/954, committed on the owner's yes.**

### What the player sees today `[run: c248 traces; read: survey]`

"Buy a torch and light it, then head down the salt road": the shortcut leaves at once; the purchase and the lighting
never happen (R01-k016). "Take both things lying there and leave for the southeast": the pick-ups are skipped
(R01-k064). A plea to go east for help, flag down a wagon and bring its driver back left by the road and dropped the rest
(R03-k010). Found while planning f881: in Frostholm "take the north rd" leaves north by the Cloud Stair, though the North
Road leaves south (the shortcut reads "north" because "north rd" is not the road's whole name).

### Why `[read: survey, review]`

The turn runs its intercepts on the whole line before the reader (scenes/world.py:3383, the exit intercept at order
100). `exit_request` (scenes/exit_actions.py:46-63) leaves when `exits.match` finds a road's whole name or a compass word
beside a leaving or road word; it reads nothing else of the line. No fact the engine holds tells a line of one act from
a line of several before it is read (`addressing.clauses` gives one clause for both c248 lines). The owner ruled that a
line's steps run one at a time, in order (2026-12-01, doc 63); the one reader decision says the engine stops reading the
words again. Only the reader can tell these lines apart, and with f880 a reading's move to a way out already leaves as
the shortcut does (forks, landmarks, refusals, shared road).

### f884: behind its own key, the exit shortcut stands aside and the reader reads every leaving line

```text
data/rules/interpret.yaml:
    exit_shortcut_aside: false      # (f884) on: the exit intercept takes no line; the reader reads it, f880 leaves
engine/data_check.py:
    exit_shortcut_aside on while ways_out_shown is off -> a problem at startup (the reader would not be shown the ways)
scenes/world.py, the intercept loop (about 3383), where each row is offered the line:
    skip the "exit" row when cand.I["exit_shortcut_aside"]                    # (f884)
```

Its own key, so the owner can keep f881 and not f884. The gate sits at the intercept row, not inside `exit_request`, so
the tests and the pane's `#goroad` that call it directly are untouched.

### What changes with the key on `[read: review]`

- **Kept:** forks, shared road, refusals in settlements with the road list, the delve and fight guards, the place-name
  guard, every intercept before exit (orders 10 to 85).
- **Moved to the reader:** f654's trimming of words said to someone, the f709 landmark rule (f880 has it too), the
  question guard ("tell me about the Red Road" is a question), the gate wording.
- **Lost unless ruled:** (a) "Thanks Bram, off to the north gate": the late intercepts that take a line said to a hire or
  to Maren (hire_late, mentor_named_late, orders 107-108) take it as talk and the leaving is lost (Q13). (b) A compass
  word with no road exactly that way: the shortcut took the only way either side; f880 refuses, as the label spec's
  direction rule (6.3) says (Q14). (c) `move_to_present` (a plan repair) drops "head north and tell Hollis goodbye"'s
  move because a talk to someone here follows (Q15).
- **Cost:** every leaving line takes the reader's call, plus the audit's two quick calls on a plan of several steps,
  reported in the measure (the owner's card is the measure's card; the 3060 is the floor).

### The measure

Its own run in the f881 window, separate keys so each is judged alone: **off, off again, f881 on, f881 and f884 on**.
Paired flips by kind beside the off-against-off noise floor; the way-out, multi-act and shortcut cases apart. Kept on
only if the multi-act and way-out cases gain and no kind falls by more than two cases. (f886, the reader told what a
forage seeks, is another key and another run in the same window, reported apart.)

### Corpus (data/replay/interp_cases.yaml)

Expectations tied to the key, as the fight's zone key does (f819): with the key off a case expects today's stage; with
it on, the reader's. The five cases the shortcut takes today (about lines 255, 259, 1263, 1736, 1746) keep their right
readings; 1736 and 1746 never reach the reader today and 255's `moves` needs the bench's move stub (interp_eval.py:197)
to record a way out. New cases, the owner to rule: "buy a torch and light it, then head down the salt road" (Parth; buy,
use, move salt_road in order), "take both things and leave for the southeast" (pick up, pick up, move), Frostholm "take
the north rd" (move north_road), and one away from the found towns ("sell the pelts to the hunter and head out on the
river road", Riverhaven).

### Tests, written first: tools/sim/exit_aside_884_test.py

With the key off, nothing changes (roads_test, road_seen_709, way_out_move_880 as they are). With it on: the exit row is
skipped and `exit_request` called directly still works; a stubbed reading of each multi-act line runs its steps in order
and leaves last; Frostholm "take the north rd" read as north_road leaves south; data_check refuses the key on with
ways_out_shown off; `#goroad` unchanged. Riverhaven, Redstone and Frostholm first; Parth and the Greywood last.

### Questions `[open]`

- **Q13.** With the shortcut aside, should the late talk intercepts (a line said to a hire or to Maren) also stand
  aside under the same key, so the reader reads "Thanks Bram, off to the north gate" as a talk then a move? I recommend
  yes: the same reason applies to them.
- **Q14.** A whole compass word with no road exactly that way: refuse with the road list (the label spec's rule, f880
  today), or take the only way either side as the shortcut did? I recommend refusing.
- **Q15.** `move_to_present` drops a move when a talk to someone here follows it. It is a plan repair c250 did not see
  fire. Rule it with fault 3's drops, or leave it for now?
- **Q16.** The four new corpus cases and their right readings above: rule each.

## Fault 5: putting gear away has no kind (f888; pillar 2)

**Status: third draft (2026-12-07), written to settle the eight points the re-check of the second draft found (table
below), then revised after its goals review (the review's findings and what changed are at the end of this section).
Approved by the owner 2026-12-07 ("Approve as recommended": Q19 the nine cases as listed, case 6 read as the mace by
f429's rule, the shortbow case dropped; Q20 the new lines as drafted; Q21 a carried object that is not gear stays out;
Q22 build now, switched off, measured as a sixth run in the live window). Being built.**

### What the player sees today `[run: c248; read: survey f888_survey, review]`

"Put my sword in my pack before I walk into the watch tower": the stow is lost before the walk (R01-k049; k119 and k133
the same: three of four stows in c248). The reader has no kind to name it: the kinds are `Literal[KINDS]`
(llm/contracts.py:472, from engine/actions.py:194). The reader is also never shown what is worn or held: its YOUR PACK
list is the inventory alone (scenes/world.py:4851). The engine can already do it: the typed `#unequip`
(scenes/world.py:3047) and the pane's click (scenes/gear_actions.py:141) move worn gear to the pack through
`equipment.unequip` (engine/equipment.py:75). The owner approved a put_away kind on 2026-12-06 (key check, matched/town24:
"New put-away kind", so that line is put_away then move); the label spec defines it (5.4: several things put away
together are one step), and its rendering into today's reading is one intent per thing (section 7).

k049's replay then rolled the walk back at the watch tower's population. That is the replay's limit, not f888's: named,
not fixed here.

### The class `[mine]`

Every line that puts away gear held in hand or worn, one thing or several, alone or with other acts, by any character.
Not in it: a carried object that is not gear (a lantern or a jar held as an object, `objects.carried`): Q21. The label
spec's `where` role (pack, belt, back, sheath) has no place in the engine: whatever is put away goes into the one pack,
as the pane's unequip does, and the spec's own rendering drops that role the same way (section 7).

### What this draft settles `[read: re-check, code; run: a probe in a scratch file]`

| The re-check found | Settled |
|---|---|
| Two more schemas carry the kinds: AgreementPlan and the contract trial's LegacyAction | No schema is changed one by one. The reader's kind field is declared in two places, ActionIntent.kind and OtherWorldAction.kind (llm/contracts.py:472, 768); every reader schema inherits one of them: ActionPlan, EncounterPlan, the Observed* schemas, AgreementPlan (its arms subclass ActionIntent), LegacyAction, and the three wrappers that build from the schema they are handed (investigation, road_reading, interpreter_context). Those two fields drop put_away from the schema while its key is off, at the moment the schema is written, which is per request (llm/backend.py:169, 186; llm/llama.py:69; the grammar cache is keyed by the schema's hash). A probe on pydantic 2.13 `[run]`, repeated by the review: off, the schema is identical to one whose Literal never held put_away; on, the enum holds it; off again, today's again; subclasses follow. Compound routing's two kind fields (scenes/compound_routing.py:36, 77) are built from the kinds told with every key off, so its schema is today's always and never offers put_away (its own instructions do not describe it), as f881 left it the ways out. |
| failures.yaml's put_away clauses fail the startup check if BY_KIND follows the key | BY_KIND does not follow the key. The game knows put_away always (ACTIONS, KINDS, BY_KIND, the dispatch, failures.yaml, told.yaml, the ledger, the bench's stubs); only what the reader is told (its kinds block, its schema, the WORN AND HELD list) follows the key. So the clauses are required and valid with the key either way, and nothing in failures.yaml is keyed. |
| table() takes one key; with f886's the texts are four per reader | `table(forage_seek, on)` takes the set of keys that are on. Nothing more is built at import: with every keyed kind off, `interpret_system` returns today's named texts, the very objects, looked up at call time as now; with a keyed kind on, it builds that text on the call from today's by putting in the kinds block the table gives (a pure function: nothing kept, nothing that grows with more keys). |
| The item id the reader copies | The thing's name exactly as WORN AND HELD lists it, one name a line and nothing else on the line, matched whole (case aside) in equipment.yaml's slot order. Not the uid (ten random letters, new every run, so no corpus case could name it), not the base (two daggers share it), not the slot (the audit's description of the step, the clauses and the narrator would then show "main_hand"). Two things listed under the same name look the same to the player (f822's rule, inventory.alike): the first still worn is taken. (As built: a second step of the same name in the same line is merged into the first by the audit's repair of exact repeats, below.) |
| "Already in the pack" without inv.find's word rule; and whose pack | No pack is read. The quiet yes for a thing already packed is dropped: the engine cannot tell which packed thing a free name means without a word rule. The refusal is true either way (Q20), and it stops nothing after it (needed_by_rest False, below). The shortbow case goes with it (it contradicted a kind told only of WORN AND HELD). |
| A ledger kind for a put-away, with six stood lines | A ledger kind `put_away`, its six stood lines, the kind's two clauses and three refusal lines in told.yaml, below for you to read first (Q20). |
| The bench's warrior wears a copper longsword by default | A scene field `worn` replaces the bench character's equipment for that case; every other case gets the warrior's own back before it runs. |
| k049's own wording should be a case | Case 9 below, last. Its rollback is named above as the replay's limit. |

### f888 (pseudocode), everything the reader sees behind one key

```text
data/rules/interpret.yaml:
    put_away_read: false      # (f888) on: the reader is told the put_away kind and shown what is worn and held

engine/actions.py:
    class Action gains two fields:
        told_when: str = ""         # (f888) an interpret.yaml key: the reader is told this kind only while it is on; the game knows it always
        item_in_pack: bool = True   # (f888) False: thing_named shows the step's item as read, with no pack lookup
    ACTIONS gains one row, right after equip:
        Action("put_away", "put away gear held or worn", fills=("item",), needed_by_rest=False, item_in_pack=False,
               told_when="put_away_read",
               prompt="""they put away, sheathe, sling or take off gear listed under WORN AND HELD, into their own pack, one
                   step for each thing; item = the thing's name exactly as WORN AND HELD lists it. Into the ITEM BOX is store.""")
        # no verbs and no words: those feed VERB_KINDS and ACTION_WORDS at import, which the audit and the mentor's and a
        # hire's intercepts read, so with the key off the game would not be today's. minutes None, as equip: no time.
        # needed_by_rest False: its one refusal says the thing is not held or worn, the state the put-away aimed at, so
        # what follows still happens; a later step that needs the thing in the pack (give, sell, store) checks the pack.
    # So KINDS and BY_KIND hold put_away always. VERB_KINDS, ACTION_WORDS, ACTION_RE, TARGETED, TAKES and TIME_COST are
    # unchanged.

    def keys_on() -> frozenset[str]:
        the told_when keys of ACTIONS that are true in interpret.yaml now
    def is_told(kind) -> bool:
        BY_KIND[kind].told_when == "" or BY_KIND[kind].told_when in keys_on()
    def table(forage_seek: bool, on: frozenset[str] = frozenset()) -> rows:     # was table(forage_seek)
        every row of ACTIONS whose told_when is "" or in `on`, in order; the forage row is FORAGE_SEEK when forage_seek
    def told(kind) -> Action:
        the kind's row in table(forage_seek_told(), keys_on()), else BY_KIND[kind]   # (f888) a kind not told now keeps its row
    def prompt_block(compact=(), rows=None):
        rows None -> table(False)            # every keyed kind off: today's block, byte for byte (was ACTIONS)
    def problems(scene_class, interpreter_text, rows=None):
        rows None -> table(False)
        a handler on_<kind> for every row of ACTIONS          # the game knows every kind, told or not
        the kinds the text describes are exactly the kinds of `rows`, both ways (was KINDS)
        the fields check over `rows`, as today

llm/contracts.py:
    def told_kind(kinds):                     # (f888) the reader's schema holds only the kinds it is told now
        return Annotated[Literal[kinds], Field(json_schema_extra=_told_only)]
    def _told_only(s):                        # runs each time a schema is written, so it follows the key
        s["enum"] = [k for k in s["enum"] if k not in actions.BY_KIND or actions.is_told(k)]
    ActionIntent.kind: told_kind(_ACTION_KINDS)
    OtherWorldAction.kind: told_kind(_OTHER_WORLD_KINDS)
    # Validation accepts put_away always. With the key off the model server holds a live reply to the schema, which has
    # no put_away, so only a test's stub can send one.
scenes/compound_routing.py:
    its two kind Literals are built from tuple(a.kind for a in actions.table(False)) and its own exclusions, as today
    from KINDS: the same kinds in the same order, so its schema is today's always

engine/equipment.py:
    def worn(c) -> [(slot, item)]:
        for slot in items.SLOTS (equipment.yaml's order) if slot in c.equipment
    def worn_named(c, name) -> (slot, item) or None:
        the first of worn(c) whose items.display_name(item), case aside, equals name stripped     # whole name only
scenes/world_prompts.py:
    def interpret_system(encounter=False, forage_seek=None, on=None) -> str:
        fs, on = the keys as interpret.yaml says now, where not given
        base = today's text for (encounter, fs): ENCOUNTER_SYSTEM[_SEEK] or INTERPRET_SYSTEM[_SEEK], read at call time
        if no keyed kind is on: return base                 # today's text, the very object (f886's checks hold)
        compact = _WIDER for the encounter reader, () for the plain one
        return base.replace(prompt_block(compact, rows=table(fs)), prompt_block(compact, rows=table(fs, on)))
    def interpret_request(..., worn: list[str] | None = None):
        when worn is given, after YOUR PACK: "WORN AND HELD:" and one name a line, or "  (nothing)"
scenes/world.py interpret():
    worn = [items.display_name(i) for _, i in equipment.worn(me.character)] if actions.is_told("put_away") else None
    passed to wp.interpret_request(..., worn=worn)          # `me` is the acting character, as already; key off: today's request
scenes/world.py thing_named:
    row = actions.BY_KIND.get(intent.kind)                  # .get: a step of a kind not in the table keeps the pack lookup
    if row is not None and not row.item_in_pack: return the item as read   # (f888) the listed name; a pack lookup could name another
engine/data_check.py:
    problems() for each of the four (forage_seek, on) values, on the text interpret_system gives for it
    every told_when names a key of interpret.yaml that is true or false

scenes/gear_actions.py, beside the pane's unequip:
    def on_put_away(self, intent, text):                      # reads no `text`: nothing after the reader reads the words
        """(f888) Gear held or worn into the pack, as the pane's unequip: the thing by its name as WORN AND HELD lists it."""
        c = self.player_of(self.acting).character
        found = equipment.worn_named(c, intent.item)
        if found is None:
            self.refuse(told.say("put_away_not_held", self.store.meta.turn))    # Q20; refuse is the acting character's
            return                                                              # nothing after it rests on it
        slot, item = found
        with self.outfit_change(self.acting):                     # a disguise taken off is seen; the acting character saved
            console.action_result(equipment.unequip(c, slot))     # the pane's own line: "You put away the copper longsword."
        ledger.add("put_away", {"what": items.display_name(item)}, item=item.uid, of=self.acting,
                   say=f"The player puts away their {display name}; it is in their pack now.")
engine/ledger.py KINDS:
    "put_away": "(f888) gear the player stopped holding or wearing, now in their pack"
data/rules/failures.yaml:
    done.put_away, missed.put_away and stood.put_away: the lines below
data/rules/told.yaml:
    put_away_not_held: the three refusal lines below

tools/interp_eval.py:
    --put-away on|off sets put_away_read for a run, as --forage-seek does
    a scene field worn: [base ids], each made as the bench makes gear and put in its slot, replaces the equipment for
    that case; a case without it gets the bench character's own back (kept at start, as base_actives is)
```

### The new lines, for you to read first (Q20) `[mine: drafted]`

- The refusal, when the thing named is not held or worn (told.yaml, drawn without a die as its other kinds are):
  "You aren't holding or wearing that." / "That isn't in your hands or on you." / "You don't have that in hand or on
  you." None names the thing, so none prints "You have no my sword", and each is true when it is already packed.
- The kind's clauses (failures.yaml done and missed, used when a line stood in part), in equip's style: done "put away
  your {what}" and "put your gear away"; missed "put away your {what}" and "put your gear away".
- Six stood lines, shown only when the passage cannot be written (as "gained" has): "You put away your {what}." / "You
  stow your {what} in the pack." / "Into the pack goes your {what}." / "You tuck your {what} away." / "You put your
  {what} away for now." / "That's your {what} put away."
- The narrator's row is told to the narrator, never shown: "The player puts away their copper longsword; it is in their
  pack now."
- The result line the player sees is the pane's existing one: "You put away the copper longsword."

### What it costs, and what it does not change `[mine]`

- A thing already in the pack is refused ("put my shortbow away and head out", the bow already packed): the player reads
  a refusal where a quiet yes would be kinder; the walk still happens. Today the stow is dropped and the walk is read.
- A handle the reader gets wrong ("longsword" for "copper longsword" while it is in hand) is refused too, and the walk
  then goes on with the sword in hand. That is the reader's misread, counted by the measure; the engine is right for a
  right reading.
- WORN AND HELD is in every request while the key is on, not only when the line's words are about gear as YOUR PACK is
  (cand.catalogue): at most nine short names, and it is what lets the reader see the thing at all. The added characters
  are reported in the measure.
- equip writes no ledger row today: the narrator learns of it only from the passage's own reading of the step. f888's
  row is the first for gear; equip's missing row is fault 6's kind (facts from what changed), named there, not here.
  Likewise a refused put_away is kept from being narrated as done only by the turn's NOT DONE row, as a refused equip is
  (engine/outcome_prose.py checks other kinds).
- unequip has no capacity check (equipment.py:75): a full pack still takes the thing, as the pane's unequip does.
- interpret() lists YOUR PACK from `self.pack`, the first player's; WORN AND HELD is the acting character's. For one
  player they are the same; making YOUR PACK the acting character's is doc 45's later work.
- No audit verbs ("sheathe", "unequip"): with the key off they would change the audit and the intercepts. A live misread
  of a put-away as other is therefore not flagged; the measure counts it. Verbs can follow if the key is kept.
- `item_in_pack` is for the class, not one kind: every kind whose item is not a thing of the pack still has it looked
  up in the pack by thing_named, which can name the wrong thing in the clauses. By the table's own prompts those are at
  least pick_up (the ground), retrieve (the item box), steal (another's things), buy (gear from stock), craft and
  commission (what to make), accept_quest and abandon_quest (a contract), train and learn_ability, unlock (what is
  locked), gamble (the stake), and show and discard (key items); not yet surveyed for which of them it misnames today.
  They keep today's behaviour here; the survey and their field are a follow-up for the list after fault 7.
- The label spec's proposed rule that taking off worn gear to give it away is one give step would be refused today
  (give reads the pack). Read as put_away then give, it works. Raised, not changed.
- No model call in on_put_away; prepared_470 untouched.
- The key and the lines move the data hash: the goldens and fight fixtures are re-stamped (hash only) with the rebless
  skill after review. With the key off no request changes (schemas and texts as today), so no golden should replay
  differently; if one does, I stop and bring it to you (never re-recorded to pass).
- Multiplayer: on_put_away, WORN AND HELD and the refusal read the acting character; outfit_change saves that character.

### Corpus cases, on the game's own gear, for the owner to rule (Q19)

The bench's gear is made at level 5, so a longsword is "copper longsword" and an iron helm "copper helm" `[run]`. Away
from the found case first; the found case last.

| # | Where, what is worn or held | Line | Right reading |
|---|---|---|---|
| 1 | Riverhaven; longsword | "sheathe my longsword" | put_away "copper longsword" |
| 2 | Riverhaven; longsword, iron helm | "take off my helm and put it in my pack" | put_away "copper helm" |
| 3 | Redstone; longsword, iron helm | "put away my sword and take off my helm" | put_away "copper longsword", put_away "copper helm" |
| 4 | Redstone; mace, buckler | "sling my buckler on my back" | put_away "copper buckler" (the back is lost: one pack) |
| 5 | Riverhaven; dagger | "sheathe my dagger, then walk to the river temple" | put_away "copper dagger", move riverhaven_temple |
| 6 | Redstone; mace | "put my sword away" | put_away "copper mace" (owner, Q19: as f429 ruled "I draw my blade" with a mace in hand means the mace, scenes/world.py:3039) |
| 7 | Redstone; mace, no gloves | "take off my gloves" | put_away "gloves" (nothing listed is gloves: a name, which the engine refuses) |
| 8 | Riverhaven; longsword, iron helm | "I tip my hat to the dockhands" | other (a gesture; not put_away) |
| 9 | Parth, the bench's own longsword (k049) | "Put my sword in my pack before I walk into the watch tower." | put_away "copper longsword", move watch_tower |

Dropped from the second draft: "put my shortbow away" with the bow already packed (no quiet yes now).

### Tests, written first: tools/sim/put_away_888_test.py

- **Key off.** Every reader schema (ActionPlan, EncounterPlan, the Observed* schemas, AgreementPlan through schema_for,
  ContractReading, compound routing's, and the three wrappers) holds no put_away; for each, the schema with the key on,
  with put_away taken out of its enums, equals the schema with the key off (the one difference is put_away); compound
  routing's is the same with the key on. interpret_system with every keyed kind off returns today's named texts, the
  very objects; the interpret request has no WORN AND HELD. The goldens replay.
- **Key on.** Both readers' texts carry the put_away row, and every other line is today's; the request lists the acting
  character's gear by name, one a line, in slot order, "(nothing)" when none. A stubbed put_away of a held thing and of
  a worn thing moves it to that character's pack, prints the pane's line, writes the put_away row (what, item, of,
  say). Two in one line move both; two things of one name both go when put away one at a time (in two lines, or the handler run twice); put_away then a move runs in order; a name
  not listed is refused with a told.yaml line and the move after it still happens; a name differing only in case is
  found; part of a name ("longsword" for "copper longsword") is refused. A second character puts away their own gear,
  the first's untouched (player_of stubbed for a second id, as reader_numbers_844_test does: the scene holds one
  character until multiplayer M1). A disguise piece put away goes through outfit_change as `#unequip` does. The aim and
  done clauses name the thing, never a slot. failures.py's clause and stood checks and told.py's check pass;
  ledger.add("put_away") is accepted.
- **Keys together.** data_check passes for all four values of forage_seek_told and put_away_read, and with
  ways_out_shown and exit_shortcut_aside on; a told_when naming no key is refused.
- **Corpus.** The nine cases load and pass offline with the key on and off, and a case's `worn` is gone before the
  next case. Offline this proves only that the cases are well formed and dispatch through the contract: the bench
  returns each case's own reading and stubs every handler (tools/interp_eval.py:205, 225). The class is tested by
  the handler tests above and, for the reader, only by the live measure.

Existing tests: forage_seek_886's check that `table(False) is actions.ACTIONS` (line 78) becomes equality with ACTIONS
less put_away, since table() now always leaves out a keyed kind that is off; its other checks, the texts' identity
among them, hold unchanged. intent_fields_646 passes unchanged: put_away's item field is told in its own row, as
steal's is, and the item line of the instructions is not edited. line_patterns_648 counts on_put_away as a new handler
(tools/line_census.py:246), and it reads no `text`. Then, by the fences named for new scene code and touched modules:
actions_test, own_words_845, the observation-reading and agreement tests, the gear and equip tests, data_check tests,
budget_data_459 and registers_633 (they read ledger kinds), owned_state_633, actor_632, acting_character_630,
prepared_470, way_handles_881, exit_aside_884, golden_replay, the hash tests (after the re-stamp); `--changed` on the
touched modules; the full suite with `--outdir` under %TEMP% before asking to commit.

### The measure `[owner: the one reader decision]`

A sixth run in the live window: put_away_read on alone, against the same off and off-again runs (the noise floor).
Paired flips by kind; the nine put-away cases apart; the request's added characters reported. Kept on only if the
put-away cases gain beyond the noise floor and no kind falls by more than two cases (doc 39's bar), unless you rule a
change fair. Then, on your yes, the default flips to on and the goldens that record the reader's request are re-blessed;
never re-recorded to pass. The same flip pins put_away_read off in forage_seek_886, which leaves the key unset and reads
interpret.yaml (its checks at lines 114, 158 and 175), as that test pins its own key; and it gives tools/replay.py's reader (tools/replay.py:97-99, which asks for the reader's text but builds its own request) the WORN AND HELD list, or pins the key off there.

### Found while building `[read: engine/intent_audit.py:192-202, scenes/audit_actions.py:184]`

Two things of one name put away in one line ("put both daggers away", two copper daggers in hand) put away one. The reader reads two put_away steps with the same item, and the audit's repair of exact repeats (`intent_audit.fix`, which runs with the audit on or off) drops the second as a repeat: it keys a step on its kind and fields, not its summary. That repair keeps repeats only for the kinds a caller names (`scoped_repeats`: buy and haggle, under the trade rule). Keeping them for put_away would change the audit's merge, which you kept for now and which Codex measures, so f888 leaves it: a second feature's clause. The cost: the second thing stays in hand, with nothing said. It reaches play only with the key on, and only for two things of exactly the same name. A follow-up is proposed: kinds whose exact repeats are separate deeds, declared on the action table and read by the merge, in place of the scene's hard-coded pair.

### Review of the build (goals-reviewer, 2026-12-07) `[read: review; run: the fixes' tests]`

Nothing high or medium. With the key off it compared the build against the last commit: every reader schema and text
byte for byte the same `[run, by the reviewer]`. Five low findings, all fixed:

1. The clauses showed the item as the reader wrote it; now with underscores turned to spaces, as the pack lookup does.
2. The test pinned the digests of today's texts and schemas, which would fail on any later change to the reader: dropped
   (forage_seek_886 and the goldens already hold them); the checks that the key off returns today's objects, and that
   the key on differs only by put_away, stay.
3. forage_seek_886's changed check named put_away: now any keyed row (`not a.told_when`), so the next keyed kind does not
   break it again.
4. The startup check never read the encounter reader's text with the key on: it now checks that every keyed row is
   described there too, and the test shows it catching a text that leaves it out.
5. The second-character check cannot tell the acting character from the player until multiplayer M1 (the scene holds
   one character); the evidence for checklist 8 is the code, which reads only the acting character. Named.

Also named by the review, as the plan already said: compound routing never offers put_away, even with the key on, and
none of the nine cases goes through it. The same-name merge is now pinned in the test as today's behaviour (a known
case), so the follow-up has a check to turn.

### Review of the third draft (goals-reviewer, 2026-12-07), and what changed `[read: review; checked against the code]`

All eight points of the re-check were found settled in substance; the review confirmed the schema probe and found no
schema or text cached at import, and no loop over the kinds that changes the game with the key off except compound
routing's and `problems()`, both covered. Its findings, each checked against the code, and what the draft does now:

1. needed_by_rest True would stop a walk after a refusal whose truth already leaves the player as the put-away aimed:
   now False, and the cost lines corrected.
2. The list's lines read "copper longsword (in hand)" while the reader was told to copy them exactly: now one name a
   line, nothing else on it. (Its note that YOUR PACK adds the rarity is not so: inv.label is the display name and a
   count; the rarity is the shop's quality_name.)
3. Existing tests would break: a sentence added to the item line falls into the count entry of intent_fields_646's
   parser, and texts built into a dict at import would hide the module's names from forage_seek_886's patches. Now the
   item field is told in put_away's own row and the item line is not edited; the texts with keys off are today's named
   objects, looked up at call time, and a text with a keyed kind on is built on the call. forage_seek_886's one identity
   check on table() is named; line_patterns_648 is named.
4. The refusal was one fixed line in code: now three lines in told.yaml (f661's home for what the engine decided
   against), for you to read.
5. thing_named's branch was keyed on one kind: now a declared field, `item_in_pack`, with the rest of its class named.
   A re-check of the changed lines then found the field's meaning and its class overstated, and the lookup unsafe for
   a kind not in the table: the field now says what it does, the class lists every kind whose item is not a pack
   thing, and the lookup is `BY_KIND.get`. It also found that flipping the default later would break forage_seek_886:
   named under the measure.
6. Case 6 ("put my sword away" with a mace) contradicted f429 without saying so: now put to you with f429 beside it,
   and a case of a thing truly absent added (case 7, the gloves).
7. The offline corpus proves only that the cases are well formed (the bench stubs every handler): now said. The
   second-character test needs player_of stubbed: now said.
8. Smaller: the lines now say "your {what}"; WORN AND HELD on every request is a stated choice with its cost measured;
   the NOT DONE row is the only guard on a refused put_away, as for equip, named; compound routing no longer offers a
   kind its instructions never describe.

### Questions, answered `[owner, 2026-12-07: "Approve as recommended"]`

- **Q19.** The nine corpus cases as listed, case 6 read as the mace (f429's rule), the shortbow case dropped.
- **Q20.** The three refusals, the two clauses and the six stood lines as drafted. Revised with f890 (2026-12-07), after
  the blind reads the owner's rule asks for before lines reach the owner, skipped here at first (see f890 as built): the third
  refusal is "You're not holding that."; three stood lines are "You put your {what} in your pack.", "You put your
  {what} back in your pack." and "You put your {what} away."
- **Q21.** A carried object that is not gear stays out of f888.
- **Q22.** Built now, switched off, and measured as a sixth run in the live window.

## Fault 6: what the narrator is told is false (f889 planned; the rest for the owner to choose; pillar 1)

**Status: second draft (2026-12-07), after a goals review of the first (its findings and what changed are at the end).
Approved by the owner 2026-12-07 ("Approve as recommended", Q23 to Q28): f889 is being built; a use or heal that would
change nothing is refused with nothing spent, its own feature, planned next with its lines for the owner; the rows that
state the present are fixed as a class, its own feature, planned after; the live coin line is traced before its fix is
planned; the player's restoration lines are left; a torch used gives light is planned after fault 6's features.** Survey: f6_survey (untracked, this session's scratch), each
claim used here checked against the code `[read]`.

### What the player sees today `[read: c248 case-notes.md and case-traces.md; survey]`

- "Drink the green one." and "Use the bandage on myself", each at 116 of 116 health (R01-k012, k097): the draught and the
  bandage are used up, health stays 116, and the narrator is told "restoring health". The live passage was a stub, so
  no false prose is shown yet: the fault is in what the narrator is handed.
- "Buy a torch and light it, then head down the salt road" (R01-k016, with the shortcut forced aside): the purchase's
  row tells the narrator "torch is in the player's pack now"; the use burns the torch "to no real effect", told as "The
  player uses torch (A pitch-soaked brand; burns for a long delve), to no real effect." Both judges: the facts still
  say it is in the pack.
- Found by the survey, the same class: a healing ability used outside a fight tells "Their wounds close a little." at
  full health (scenes/world.py:6405-6409); a meal or drink bought at an inn tells the narrator "They eat and feel
  restored." with nothing measured (scenes/shop_actions.py:373); after a fight, a healer who tends only a hurt hire
  writes "tended the player's wounds" (scenes/party_actions.py:1192).

### Why `[read]`

```text
consume(item)                                    scenes/inventory_actions.py:101-132
    for each pool the good's catalog entry restores:
        raise it (capped), keep {before, after} in `changes`
        felt.append(pool)                        # whatever before and after were
    return "restoring " + felt                   # `changes` is never read for the words
on_use                                           :333
    narrate("The player uses <name> (<catalog description>), <consume's words>.")
to_pack (every purchase, craft, forage, pick-up)  :75-76
    ledger.add("gained", say="<label> is in the player's pack now.")
the turn's rows (engine/ledger.py told)
    every untold row of the turn goes to the first passage that asks; in a line of several steps every step runs first
    and the passages are written after (scenes/world.py flush, 4193-4223), so a later step's use, drop, store or equip
    has already happened when "is in the pack now" is told; none of those four writes a row of its own. The purchase
    path's draft must cover every untold row (scenes/trade_narration.py covers_every_fact).
```

### f889: every restoration the narrator is told is the measured change (pseudocode)

**The class `[mine]`:** every place that tells the narrator a pool or hunger was restored: a use from the pack
(consume), a healing ability outside a fight, an inn's meal or drink, tending after a fight. Rest is already told from
what it healed (world.py 6895-6910), the pattern followed. One rule for descriptions: where the engine measured the
effect, the narrator is told what changed and not the thing's description of what it does; where it did not measure
(an ability's other uses, the generic branch), the description stays. A heal that wakes a quarry ("wakes as the wound
closes", world.py:6401) is outside it: it is the creature's change, told as it happened, and no pool of the player's.

```text
engine/pools.py:
    def told_restored(c, changes, gift="") -> str:    # (f889) what a restoration changed, from before and after; a pure function
        done, full = [], []
        for pool, ch in changes.items():
            if pool == "hunger":
                if ch["after"] < ch["before"]: done.append("hunger eased")
            elif ch["after"] > ch["before"]:
                done.append(f"{pool} restored to full" if ch["after"] >= maximum(c, pool) else f"some {pool} restored")
            elif ch["before"] >= maximum(c, pool):
                full.append(f"{pool} already full")       # only a pool that was full: a pool not raised (a drink's health) says nothing
        if gift: done.append(gift)                        # Symbiosis' gift is a change done; its clause passed without "and the"
        if done: return "; ".join(done + full)
        return "it changes nothing" + (f" ({', '.join(full)})" if full else "")

scenes/inventory_actions.py consume(item, *, effects=None):     # signature unchanged (compound_domains_c170 stands in for it)
    c = self.player_of(self.acting).character, not self.player      # (f889) checklist 8
    the pools and hunger raised as today; `changes` kept in effects["pools"] as today
    return told_restored(c, changes, the gift's clause ("the boar's gift (...)") if the gift was given)
on_use:
    narrate(f"The player uses the {name}: {consume's words}.")      # the good's description out: what it could do
    Frugal Hands' clause as today
scenes/world.py, a healing ability outside a fight:
    before = pools.current(c, "health"); raise as today; after = c.health
    result = told_restored(c, {"health": {"before": before, "after": after}}) + "."
    the one shared narrate after the cooldown and the save (:6421) leaves out {ability.description} when this branch
    ran; every other branch's line is as today
scenes/shop_actions.py, a meal or drink:
    keep before and after for each pool whose share is above 0 (a drink's health share is 0: left out) and for hunger
    the narrator's fact: "They eat: " / "They drink: " + told_restored(c, changes) + "."
    fulfill_ware keeps returning its two values (work_barter.py:403 unpacks them); the receipt keeps today's words:
scenes/trade_narration.py purchase(..., fulfillment, *, ..., told=None):
    the narrator's text uses `told` when given, else `fulfillment`; the player's receipt is made from `fulfillment` as
    today, so mount_actions.py:121, shop_actions.py:429 and the tests that call it are unchanged
scenes/party_actions.py tend_after_fight:
    the row's say names the player's wounds only when `gained` > 0, the hires only when `tended`
```

The words are the narrator's only (no player line changes) and kept in code beside the briefs they join; doc 40's step
5 moves every brief's words to data, these with them. `told_restored` reads only `changes`, which consume already keeps
in effects["pools"], so doc 40's step 3 row for an item used can carry the same words as its say.

**What f889 does not change, named:** the player's own lines that claim a restoration whatever happened: "You eat, and
feel better for it." (shop_actions.py:323), the inn receipt "You eat and feel restored." (from the effect, above), and "A
hot meal at your own hearth restores you." (property_actions.py:187). They are yours to reword (Q27). Frugal Hands'
returned item goes through `to_pack`, which writes the scene's player's pack (inventory_actions.py:58-59), and
tend_after_fight reads `self.player` throughout: the first player's, until doc 45's later work. The meal's shares (0.25,
0.08, 5) stay in code where they are; moving them to data would re-stamp the goldens. No data file changes, no golden
moves (none holds "restoring", "to no real effect", "feel restored", "wounds close a little" or "tended the player")
`[run: grep of data/replay/sessions]`.

**Tests, written first: tools/sim/told_restored_889_test.py**, through the real handlers, the narrator's request captured
from the stub, away from k012 and k097 first: a mana tonic at full mana and at half; a trail ration when tired and when
not; food when not hungry and when hungry; a healing draught at 40, 99 and 100 percent; an ale at an inn when hurt (no
"health already full"); a stew at an inn at full, and its receipt unchanged; a healing ability at full and when hurt; a
healer after a fight with only a hire hurt, and with the player hurt; the Symbiosis gift with full pools (the gift told
as done, no "changes nothing"); Frugal Hands' clause kept; a second character's draught raises and tells that
character's pools (player_of stubbed, as reader_numbers_844 does); a bandage at full health, last. No pool told restored
that did not rise; no "already full" for a pool that was not full; no good's description where the effect was measured.
Then compound_domains_c170 (its stand-in for consume), needs_test and perks_world_test (consume's state), hire_kit_test
(tend_after_fight), the trade narration tests, golden_replay, the full suite.

### Put to the owner, with the facts

**A use or heal that would change nothing (Q24).** The engine already answers this two ways: a thing used on a hire who
is not hurt is refused and kept (inventory_actions.py:382-383), and a healer's field treatment at full health is refused
and costs nothing (field_actions.py:884-886). A draught, a bandage or food used by the player at full is used up, and a
healing ability at full still costs its pool and starts its cooldown (world.py:6380, 6418-6419). f889 only makes the
words true; it keeps them spent. A rule like the two that exist, a use or heal that would change nothing at all is
refused and nothing is spent, would be its own feature with new refusal lines for you to read. It would also refuse
"light my torch" (the torch changes nothing today) instead of burning it, until a torch gives light (Q28).

**Rows that state the present (Q25).** The first draft fixed only the pack's gained row ("is in the player's pack
now"). The review showed the class is wider `[read: review; checked]`: every row whose say states the present can be
made false by a later step of the same line, and every row's say also goes into the reader's history of past turns,
where a present tense is stale by construction (stub_short's reader requests at calls 17 and 18 carry an older turn's
gained say). The says that state the present: gained (to_pack, the fight's renamed finds, custody_return), put_away
(f888), carried (inventory_actions.py:426), left (inventory_actions.py:83, :447), found (road_actions.py:644, "lies
here on the road, untouched"), moved (part_actions.py:787), made and arrived ("is here now": engine/ruling.py:311, :344,
matters.py:370), took and given ("theirs now"). (The rows at physical_placement.py:383 and :401, markers.py:207,
field_actions.py:146, court.py:137 and world.py:6008 already say what happened.) Some carry the narrator's instruction with the fact ("LEFT LYING here ... Never show it taken"), which a
later pick-up in the same line contradicts. And gained's stand-in lines in the present ("You now have {what} in your
pack.") can reach the player outside a failed passage (outcome_prose's untold transfers, world.py:4613; custody_return
draws one each time, :353). The fix of the class is every say written as what happened, with a fence over the says
passed to ledger.add, planned in full as its own feature; it moves the goldens that record those says. Or the pack's
rows alone now and the rest named; or all of it left to doc 40's step 3 (a row for each way a thing leaves).

**f797's coin guard (Q26).** f797 (approved) had act.py strip a ruling's own words of any clause that claims coin
moving, since a ruling moves none (engine/purse.py `without`). Commit 092ca27, the pin of Codex's c172 to c209 sandbox
for the doc 62 comparison, rewrote that part of act.py: it dropped both calls, and it also stopped passing the ruling's
own words ("comes") to the narrator, so the guard's input went with it `[read: git show 092ca27 -- engine/act.py]`.
Nothing calls `without` now. The live play's page said "She accepts the five silver coins" with the purse unchanged
`[read: open_road_misreads_2026-12-06.md, the five silver row]`; it came from a
line read as talk and other; which of the two wrote the coin claim is not in the play's notes. I would trace the live
log first, then plan the fix for wherever the claim was written.

**The player's lines that claim a restoration (Q27)**, named under f889: reword them to say what happened, or leave them?

**A torch used gives light (Q28).** "light my torch" burns one for nothing: light exists only as a dungeon's timer,
lit by the next delve step from a torch in the pack (field_actions.py:558-569), and a torch has no use effect
(data/world/goods.yaml:39-40). After f889 the narrator is told the truth ("it changes nothing"); nothing checks the
passage, so it may still have the torch flare. Giving a used torch light is a feature of its own (the live play's first
fault, on your follow-up list).

### Review of the first draft (goals-reviewer, 2026-12-07), and what changed `[read: review; each checked]`

1. The inn's effect text is also the player's receipt (trade_narration.py:102-113): f889 now keeps the receipt's words
   and changes only the narrator's.
2. told_restored called any pool not raised "already full" (a drink's health share is 0, shop_actions.py:367), and
   called a Symbiosis gift "changes nothing": now "already full" only for a pool that was full, and the gift counts.
3. f890 fixed one row kind, not the class: the class (every say that states the present) is now put to you (Q25) with
   every say listed, instead of planned narrow.
4. A use at full health already has two refusals in the engine; the draft chose "spend it" without saying so: Q24.
5. Dropping a good's description but keeping a healing ability's was inconsistent: one rule now (measured, no
   description).
6. Unconditional player lines that claim a restoration: named (Q27).
7. Two named items were wrong: bleeding exists only in a fight, where a bandage's `cures` is applied (dropped from the
   list); and the coin case's source is unverified (Q26 now traces first). "Cannot have the torch flare" was unsupported:
   corrected.
8. Stand-in lines can show outside a failed passage: in Q25.
9. Tests: hire_kit_test and the inn receipt named; f890's tests go with Q25's plan.
10. Golden details: f890's moves (rows at turns 6 and 14; calls 20 and 54 are encounter readings) go with Q25's plan.
    f889 moves none.

A re-check of the changed lines then found eight small things, all fixed: the route that keeps the inn's receipt (a
`told` keyword on trade_narration.purchase); the healing ability's line through the one shared narrate, so the
cooldown and save still run first; six sites in Q25's list that already say what happened, taken out, and the road's
row filed as found; a set where a dict was meant; the gift's clause without its "and"; a drink's zero health share
left out of its changes; the quarry heal named outside the description rule; the coin quote cited to the play's log.

### Questions, answered `[owner, 2026-12-07: "Approve as recommended"]`

- **Q23.** f889 as planned above.
- **Q24.** A use or heal that would change nothing is refused, nothing spent: its own feature, with new lines for the
  owner to read.
- **Q25.** The rows that state the present: the whole class, its own feature, planned next after Q24's.
- **Q26.** The live coin line is traced first; the fix is planned where the claim was written. **Traced (2026-12-07)**
  `[read: the play's engine-turns.jsonl, untracked in Codex's scratch folder for the open-road play; engine/ruling.py]`:
  the line was read as talk, then other. The other went to the act's ruling, whose needs held a thing, "five silver
  coins", with "from your coin purse" as where it came from. engine/ruling.py:303-312 (f592, f706) made it a new object
  of the place, a lasting mark ("Remembered here: five silver coins") and a made row ("five silver coins is here: ...,
  from your coin purse"); nothing was taken from the purse, and the passage then had the laborer accept the coins. So
  the class is not f797's ruling words but this: a thing a ruling needs that the player's words say comes from what
  they own (the purse, the pack) is made new instead of taken from them. f797's lost guard is a second, smaller hole
  of the same kind. The fix is planned after the rows that state the present (Q25), unless you move it ahead.
- **Q27.** The player's lines that claim a restoration are left for now.
- **Q28.** A torch used gives light: planned after fault 6's features.

### f889 as built, and its review `[run; read: review]`

Built as planned, plus one place the plan missed: an inn's meal reaches the narrator in play through buy_ware's own
narrate, not trade_narration.purchase, since data/rules/inventory.yaml ships bind_typed_trades off; that narrate is told
the measured words too (the receipt and the player's notes unchanged on both paths). tools/sim/told_restored_889_test.py
(44 checks) failed on the old code for the right reasons; the full suite passed 957 of 957 on the build; no golden moved.
The goals review found nothing high or medium. Fixed after it, with every test that reads them run again: two hires
tended now read "Bryn Tor's and Cara Fenn's wounds" (the join was broken before f889 too); the inn's measured changes
are kept as facts beside its words, as consume keeps them, for doc 40's step 3; three test checks made to bite. Not
added: a case of several meals at once (correct by reading). Two more places of the class, found by the review, go to
f890 below, which reworks both: a field treatment's narrator words ("They bind and tend wounds", whatever it mended)
and a hire's tending, which can tell "+0 health ... they feel better for it" when the character's maximum is small.

### f890: a use or heal that would change nothing is refused, nothing spent (pseudocode) `[planned; owner's Q24]`

**Status: second draft (2026-12-07), after a goals review of the first (its findings and what changed are at the end of
this sub-section). Approved: the owner's Q24, and Q29 "Keep them, build f890" (2026-12-07). Being built, after f889 (7f03b08). Pillars 2 ("impossible
actions are refused, never granted and then forgotten") and 1.**

**The class `[mine, corrected by the review]`:** every use of a thing from the acting character's pack, and every
healing ability or field treatment used outside a fight, that would change nothing the player can see. Today the
player's own uses spend the thing, a heal spends its pool and starts its cooldown, and a field treatment at full health
is refused only after its time has passed, stopping the rest of the line and writing no refused row (scenes/world.py
6386, 6410-6413; field_actions.py:884-886; it also ignores the stamina it restores, :890). The one refusal already right
is a thing used on a hire who is not hurt (inventory_actions.py:382-383). Not in it: an inn's meal or drink (a purchase,
its lines left by Q27), a fight's own use of an item, a hire's tending of the player (tend_member's own 98 percent gate,
named below).

```text
engine/pools.py, beside f889's told_restored:
    def full(c, pool, value=None) -> bool:           # (f890) full as the player sees it: the vitals show the whole number
        v = current(c, pool) if value is None else value          # (scenes/world.py:4269); 115.6 of 116 shows 116/116
        return round(v) >= maximum(c, pool)                       # `value`: a before, for f889's words after the raise
    def restores_of(good) -> dict:                   # one source for consume and would_restore
        return good.restores                         # engine/data_check.py: every food declares restores, not empty and each
                                                     # above 0 (all four do), so
                                                     # consume's {"stamina": 10} default for a food without them goes
    def would_restore(c, good, gift_new: bool) -> bool:
        return (any(not full(c, p) for p in restores_of(good))
                or (good.feeds and c.hunger > 0)                  # needs.eat lowers hunger to no less than 0
                or gift_new)
f890 moves f889's told_restored onto the same `full` (with the before value) and the shown values: a pool "rose" only if its shown number rose, and
"already full" means full(c, pool) before.

scenes/inventory_actions.py:
    def gift_new(self, c, item) -> bool:              # consume's own Symbiosis test (:122), moved here, and only a gift that
        consume's test and {"family": item.origin, "mechanics": world_perks.gift_for(item.origin)} != c.gift
                                                                             # differs from the one held is a change
                                                                             # (c.gift is stored as family and mechanics, :124)
    consume: reads restores_of(g) and gift_new, raising exactly as today
    on_use, after the use-on-someone branch and before anything is taken from the pack (the compound path's returned lots
    included):
        c = the acting character; g = the good
        if not restores_of(g) and not g.feeds:                    # a good with no use effect (the torch, today the only one)
            refuse(told.say("use_kept", turn, thing=g.name)); action_result(facts ... consumed False); return
        if not would_restore(c, g, self.gift_new(c, item)):
            refuse(told.say("use_does_nothing", turn, thing=g.name)); action_result(facts ... consumed False); return
scenes/world.py, the ability path outside a fight, right after field_precheck (about :6358) and before the cost is
reckoned, so "too drained" never answers a heal that would do nothing:
    if the ability heals (effect healing, no fallen target) and full(c, "health"):
        refuse(told.say("heal_does_nothing", turn, ability=ability.name)); return       # no cost, no clock, no cooldown
    if the ability is a field treatment, its target is not a fallen creature, full(c, "health"), no living companion is
    fallen (m.fallen and not m.dead, as field_actions.py:882), and stamina would not rise (full, or the treatment is
    paid in stamina, whose cost, 10 to 35 percent, is no less than the 10 to 20 percent it gives back):
        refuse(told.say("heal_does_nothing", turn, ability=ability.name)); return       # before the clock and the cost
scenes/field_actions.py field_treat: its own at-full check goes (the one above is made before the cost and the clock)
data/rules/told.yaml: use_kept, use_does_nothing, heal_does_nothing, three lines each (below)
```

`use` and `ability` are not needed by the rest (engine/actions.py), so a refused use or heal leaves the line's later
steps to run; a typed #useitem has no step, and its refusal stands alone.

**The new lines, for you to read first (Q29) `[mine: drafted]`:**
- use_does_nothing: "You've no need of the {thing} just now, so you keep it." / "The {thing} would do nothing for you
  now. You keep it." / "You're fine as you are; the {thing} stays in your pack."
- use_kept (a thing with no use the game knows, today only the torch): "You keep the {thing} for later." / "The
  {thing} stays in your pack for now." / "You leave the {thing} in your pack."
- heal_does_nothing, about the one who heals only (outside a fight a heal mends its caster, whoever it names):
  "You're whole. {ability} has nothing to mend." / "You're unhurt, so you hold {ability} back." / "Nothing on you
  needs mending; you save {ability}."
- A field treatment that would do nothing takes heal_does_nothing's lines too (about the one who treats only). Its old
  note, "There's nothing to tend. You're whole, and your companions are on their feet.", goes with field_treat's own
  check: through refuse() it would reach the narrator, and it speaks of companions who may not exist.

**What it costs, and its siblings `[mine]`:**
- "light my torch" is refused and the torch kept, until a torch used gives light (Q28); in an unlit dark dungeon the
  next step down still lights one from the pack as today (field_actions.py:558-566).
- A draught, tonic or bandage at full is refused where it was spent; food is almost never refused, since hunger builds
  every minute (needs.tick). c248's R01-k012 and k097 showed 116 of 116; whatever their stored fraction, a health that shows full is
  refused.
- A field treatment paid in mana, at full health but tired, is now done (it restores stamina), where today it is
  refused; one paid in stamina is refused, since its cost is no less than what it gives back.
- Also in f890, from f889's review: a field treatment that is done tells the narrator what it mended, by f889's
  told_restored over health and stamina and the companions it raised, in place of "They bind and tend wounds with
  practiced hands." (field_actions.py:896); and a hire's tending of the player (tend_member, party_actions.py:1210-1234)
  that would restore no whole point (its gain reckoned before any time is spent, beside its 98 percent gate) is told as
  nothing to tend, so it never tells "+0 health" or "they feel better for it".
- Siblings, named not changed: a heal that names a hurt hire still mends its caster outside a fight (world.py:6403-6407);
  a heal's cooldown is started outside a fight but never checked there (:6418-6419).

**Data:** told.yaml gains three kinds: the data hash moves; the goldens and fight fixtures are re-stamped (hash only).
No golden uses a good or heals outside a fight (the draughts in stub_fight turn 7 and stub_short calls 39 and 41 are
in fights) `[read: review; run: grep]`.

**Tests, written first: tools/sim/use_nothing_890_test.py**, through the real handlers, away from k012 and k097 first:
a mana tonic at full mana refused and kept, nothing spent, its line drawn from told.yaml, the input's outcome recording
the item kept; at half mana used (f889's words); health of 115.6 of 116 counts as full; a trail ration with full pools
and no hunger refused, and when hungry used; a Symbiosis food at full: used when its gift is new, refused when the same
gift is held; a torch refused with use_kept's line and kept; a returned item from a compound line at full health
refused and back in the pack; #useitem at full; a healing ability at full health refused with no cost, no clock and no
cooldown, also with too little mana (refused, not "too drained"), and used when hurt; a field treatment at full health
and stamina refused before any time passes, with the line's later step still run; paid in mana, done when only
tired; paid in stamina, refused at full health; a treatment of a fallen creature at full health unchanged; a heal on a
fallen creature unchanged; a refused use leaves the move after it to run; a second character at full refused while
the first is hurt (player_of stubbed, as reader_numbers_844 does); every line of each new kind drawn and filled; the
data_check rule that a food declares restores; a healing draught and a bandage at full, last. Then f889's test,
compound_domains_c170, needs_test, perks_world_test, field_test, told.py's check, golden_replay after the re-stamp, the
full suite.

**Review of the first draft (goals-reviewer, 2026-12-07), and what changed:** (1) "full" was the raw value, not what
the player sees: one `full` predicate on the shown number, used by every check and by f889's words. (2) Field treatment,
cited as the model refusal, is itself in the class (its time spent, the line stopped, no refused row, stamina ignored):
brought under the same check, before the clock. (3) The torch reused the herbs' line, lower case and false: its own
kind, true lines. (4) A heal line was false when the heal names a hurt hire: the lines are about the caster only, the
sibling named. (5) Where the heal check goes was loose: right after field_precheck, before the cost, so "too drained"
never answers it; the unchecked cooldown named. (6) "One place" was not one place: `restores_of`, and food's default
dropped behind a data_check rule. (7) A gift already held counted as a change: only a new gift counts. (8) Missing
tests added. (9) Food is almost never refused: said.

A re-check of the changed lines then found seven more, all fixed: a held gift compared in its stored shape; the
treatment check kept off a fallen creature; a treatment paid in stamina counted as doing nothing at full health; the
treatment's old line, which would have reached the narrator, replaced by the caster-only lines; `full` given a before
value for f889's words; a use_kept line that could be false replaced; the food rule made strict (not empty, above 0).

**Question, answered `[owner, 2026-12-07]`:**
- **Q29.** "Keep them, build f890": the nine lines as drafted.

### f890 as built, and its review `[run; read: review]`

Built as planned, with small adaptations listed in its commit (a heal check skips lures; a treatment's raised companions
count as a change done; a Symbiosis gift is given, and its note shown, only when new). One point of the plan was wrong
`[read: data/rules/needs.yaml:9, engine/needs.py:39]`: needs ship off, so hunger stays 0 and food at full health and
stamina would be refused every time, not "almost never" (support_axis_c199_test.py eats a ration at full and failed on
it): put to the owner (Q34). The goals review of the diff found one medium fault, fixed: a treatment paid in stamina was
taken to give back no more than it costs, but the cost is a share of a reference pool and the gain a share of the
character's own maximum, so it could refuse a treatment that would raise the stamina shown; the check now reckons the
cost first (not yet taken) and refuses only when the shown stamina would not rise. Also fixed after it: the use takes the
very lot it judged (its uid and origin), not a fresh search by name; a measured treatment's line drops the ability's
description, as f889's rule says; the refusals' refused rows asserted; a stamina-paid treatment that does raise the
shown stamina tested; a refused treatment checked to spend no minute.

- **Q34, answered** `[owner, 2026-12-07: "Exempt food"]`. A thing eaten is never refused: any good that feeds (the trail
  ration included, whose kind in data is consumable), eaten at full and told it changes nothing; would_restore counts
  hunger only while needs are on. support_axis_c199_test passes unchanged.

**The lines, after the full suite and the blind reads `[run]`.** The full suite then failed one test, line_voice_712 (the
owner's f712 rule: no pre-written line chains clauses with a semicolon); two of the drafted lines did. That also showed a
step skipped: the owner's rule of 2026-11-24 that each batch of new lines gets a blind human-or-AI read, a revision and a
fresh read before it reaches the owner. It was run late, on f888's nine player lines and f890's nine: three rounds, six readers
on two models, each seeing only a shuffled sheet. Plain one-fact lines read human; an explaining second clause (", so you
keep it"), an inverted flourish ("Into the pack goes") or a padded tail read AI; the readers also disagreed often. The
owner chose the revised set with the three weakest swapped for the readers' own rewrites ("Swap the three"):
use_does_nothing "You don't need the {thing} yet." / "The {thing} can wait." / "You keep the {thing}."; use_kept
unchanged; heal_does_nothing "You're whole. {ability} has nothing to mend." / "You're unhurt. {ability} can wait." /
"Nothing for {ability} to tend."; and f888's lines as recorded under its Q20.

### f891: every row's say states what happened, never what is now (pseudocode) `[planned; owner's Q25]`

**Status: second draft (2026-12-07), after a goals review of the first (its findings and what changed are at the end of
this sub-section). Approved by the owner 2026-12-07 ("Approve as recommended", Q30 to Q33); being built, after f890
(76936f0). Pillar 1 (prose and state agree).** Survey:
f891_survey (untracked, this session's scratch), read at 7f03b08; each claim used here checked again.

**What goes wrong `[read: survey]`.** A row's `say` is a fact about the turn. Written in the present ("torch is in the
player's pack now"), it is true when written and false once a later step or turn changes that state, and it is read
later in five places: (1) the narrator, after every step of a line has run; (2) the purchase passage's check, which
requires the passage to cover every untold row (scenes/trade_narration.py:375); (3) a person answering, this turn
(ledger.decided); (4) the reader's history: the last three outcomes of each of the last three submissions, given as
"committed facts" (engine/interpreter_context.py:123-133, scenes/world_prompts.py:97-101); (5) a person's memory of past
dealings, up to 200 operations back (scenes/custody_return.py:41-61). A say that names no place ("here") is as stale at
another place as "now" is at another time.

**The class.** Every say a row is given, by whatever call: the `ledger.add`, `purse.move` and `bring_over` sites, the two
rewrites of a say afterwards (engine/purse.py:164, scenes/combat_scene.py:1729), and the data templates that feed them.
**The rule: a say's own words hold no "is", "are" or "now"** (the state verbs and the clock word of a present claim),
the one allowed phrase being "it is settled" (a closed deal stays closed). Text a placeholder brings in (a model's
words, a description) is outside it. What f891 does not do: the rows doc 40's step 3 plans for a thing leaving the pack
by a drop or a use are still missing (a dropped thing writes no row, scenes/inventory_actions.py:466), so the reader
still sees the gain and not the loss; f891 makes the gain's words past, so they no longer claim the thing is still there.

**The change `[mine: drafted]`.** The narrator's and the reader's words, never the player's (each place's player line is
kept apart and unchanged). Where a past say would say "here", it names the place.

| Where | Today | Becomes |
|---|---|---|
| inventory_actions.py:76 and combat_scene.py:1729 (gained; one template, `gained_say`, for both) | "{label} is in the player's pack now." | "{label} went into the player's pack." |
| custody_return.py:350 (gained) | "{npc} gave the player {label} back. It is in their pack." | "{npc} gave the player {label} back, into their pack." |
| gear_actions.py:157 (put_away, f888) | "The player puts away their {what}; it is in their pack now." | "The player put away their {what}, into their pack." |
| inventory_actions.py:424 (carried) | "The player carries {obj} now, in hand." | "The player took {obj} in hand." |
| inventory_actions.py:445 (left) | "{obj} lies here now, set down by the player." | "The player set {obj} down at {place}." |
| inventory_actions.py:83 (left, no room) | "{label} is LEFT LYING here: there was no room in the player's pack. Never show it taken, pocketed or carried." | "{label} was LEFT LYING at {place}: there was no room in the player's pack." (Q31) |
| road_actions.py:644 (found) | "{label} lies here on the road, untouched: the player has not picked it up. Never show it taken unless they do." | "{label} was found lying on {place}." ({place}: the road stop's own name, "the X Road between A and B"; Q31; the find also records its `left` transfer, below) |
| road_actions.py:895-897 | "In the outlaws' camp the player finds stolen coin and {label}, and takes both." / "...; the coin is taken, the rest left: their pack is full. Never show it carried." | "In the outlaws' camp the player found stolen coin and {label}, and took both." / "...; the player took the coin; their pack was full." (the rest is never put on the ground: named below) |
| inventory_actions.py:814 and :779 (given) | "...; it is theirs now." | "..., to keep." |
| guild_actions.py:510 and :846 (took) | "... It is theirs now." | the sentence goes (the taking is already said) |
| law_actions.py:649-651 (paid, a part payment) | "...; that much is settled, and the rest goes unpaid and comes off their name here." | "...; that much was settled; the rest went unpaid and came off their name in {town}." |
| part_actions.py:787 (moved) | "The player is now at {e}, within {place}." | "The player went to {e}, within {place}." |
| part_actions.py:822 (hurt) | "The player is caught by {hazard} and hurt ({lost} health)." | "The player was caught by {hazard} and hurt ({lost} health)." |
| part_actions.py:846 (end) | "There is no way further in than {where}." | "The player found no way further in than {where}." |
| part_actions.py:769 (closed; the four texts of features.open_now) | "The way to {name} is {shows}; it should be passable again in about {dur}." / "...is {shows}." / "The tide is in over the way to {name}; ..." / "The way to {name} is closed." | the row's say without the forecast: "The way to {name} was {shows}." / "The tide was in over the way to {name}." / "The way to {name} was closed." (a span counted from a moment the reader cannot see, or a tide hour, is not kept); the player's refusal line unchanged |
| features.py:240 (changed) | features.change: "{Name} is {shown} now[, for a while]." | the row's say from a new past form, features.yaml `said` for each `becomes` ("{name} was lit", "{name} went dark", "{name} was blocked", "{name} was barred", "{name} was opened", "{name} was cleared", "{name} was flooded", "{name} collapsed", "{name} was fouled", "{name} was marked"), and for closing an operable part, which is no `becomes` key
(features.py:209-211), "{name} was closed"; plus ", to last a while" where today says ", for a while" (after a past form,
"for a while" reads as over); `change` keeps returning today's present words, since they are also a player line (scenes/registered_opening.py:138-143) and act's "WHAT IS DIFFERENT NOW" brief (engine/act.py:1256, 1348), and the part's stored description |
| features.py:335 (made) | "{name} is real now: {what}" | "{name} became a real part of {place}: {what}" |
| matters.py:304 (happened) | "Something of {title} happens here, in front of the player." | "Something of {title} happened at {place}, in front of the player." |
| matters.py:370 (arrived) | "{who} has come looking for the player and is here now." | "{who} came looking for the player at {place}." |
| court.py:137 (arrived) | "A messenger from {place} has found the player: {npc} will see them there today." | "A messenger from {place} found the player: {npc} asked to see them there that day." |
| ruling.py:311 (made, a thing) | "{obj} is here: {what}[, {came}]" | "{obj} was at hand at {place}: {what}[, {came}]" |
| ruling.py:344 (made, a person) | "{npc} is here now: {description}" | "{npc} was there at {place}: {description}" |
| party_actions.py:1232 (tended) | "{m} has just tended the player's wounds; they feel better for it." | "{m} tended the player's wounds." |
| world_improv.py:331 (changed; improv.yaml marks, told and news, joined; the block effect through features.change) | "the way is blocked: {what}", "hidden here: {what}", "the way through here is barred for a while", "this place is a little safer for a while", "from up there you can make out {names}", "word of it will go round" | improv.yaml gains a `said` beside each `mark`, told and news line, the row's say built from those ("the player blocked the way: {what}", "the player hid {what} at {place}", "the player broke {what}", "the player rigged {what}", "the player moved {what}", "the player barred the way through, to last a while", "the player made {place} a little safer, to last a while", "from up there the player made out {names}", "word of it was bound to go round"); a partial result's "roughly, " goes before the said as it goes before the mark today; the effects with no mark (climb, signal, practise, examine, attempt) have none; the block effect's row takes features.yaml's `said` for blocked; the place's own marks keep their present form (a mark describes the place as it is) |

Every row touched gains `of=` the acting character's id where it has none today (inventory_actions.py:76, 83, 424, 445;
road_actions.py:644, 896; ruling.py:311, 344; matters.py:304, 371; court.py:138; features.py:240 when no opening is
being operated, :335; part_actions.py:769, 822, 846; guild_actions.py:511, 846): `self.acting` in the scenes, `ws.acting`
in features, matters and court, `actor_id` in ruling. So the reader's history and a person's memory give each character
only their own (interpreter_context.py:125 takes the rows of the operation's actor). matters.py:330-371 and court.py still
read the place from `ws.player`, so with two characters the place and the `of` can disagree: named, doc 45's later work.

The road find (road_actions.py:644) records `operation.transfer(acting, "left", label)`, as to_pack does for a thing left
for lack of room (inventory_actions.py:85): c102's check (engine/outcome_prose.py:152) then sends back a passage that has
the player take what they left, and clears it when a later step does take it. That check, not the narrator's order, is
what keeps a left thing from being pocketed (Q31). Its reach, plainly: it checks the passages of the same line written
after the transfer (scenes/world.py:4655-4674; the transfer is kept on the line's operations, engine/outcome_prose.py:146,
and dropped when no operation is open, engine/operation.py:188-191); the road event's own scene is written before it
(scenes/road_actions.py:452-467); the after-fight passage keeps its own LEFT LYING head (scenes/combat_scene.py:1781).

Kept as they are: "...; it is settled." (a closed deal); the NOT DONE rows (what was not done this turn stays not done
this turn); a refusal's `why`, which is the player's own refusal line (scenes/world.py:2871-2876; Q32); an object's new
look (scenes/physical_request.py:327, its description, told at once); text a placeholder brings in.

**The fence, written first: tools/sim/said_happened_891_test.py.**

```text
scan every game file (game_files(), as owned_state_633 does) with ast:
    every call with a `say` keyword (any callee), every dict literal with a "say" key, every assignment to ...["say"]
    a literal or f-string: its literal parts hold no "is", "are" or "now" as words, except in "it is settled" (case aside:
        purse.yaml's default reads "It is settled.")
    calls whose `say` is no row's (listed as exempt, with the reason): main.py:66, 107, 115; combat_scene.py:1156
        (`say=False`); the dict at engine/turnlog.py:40
    anything else: it must be listed in the test, each with how its words are checked: a builder called with sample
        inputs (gained_say, features' said, features.open_now's say, world_improv's said, the court and custody lines),
        a data key read (objects.yaml marker_text.placed, physical_placement.yaml words.taken, features.yaml
        chalk_door.through, mentor.yaml meeting.arrived, purse.yaml say, features.yaml becomes.*.said, improv.yaml
        said), or a reason it holds no words of its own (a pass-through of a say made elsewhere, named); an unlisted one
        fails the fence, so a new say is checked the day it is written
engine/data_check.py: every features.yaml `becomes` has a `said` naming {name}, and closing has one; every improv.yaml
    mark, told and news line that has text has a `said` with the same placeholders (the empty marks are skipped)
then, through the real handlers: "buy a rope and drop it" and "buy a healing draught and drink it" when hurt (after f890
    the torch is kept, so not the torch): no say told to the narrator, nor in the next turn's reader history, claims the
    thing is in the pack now; the reader's history after a part move, a contract taken and a gift reads in the past and
    names the place; a second character's rows go to their history, not the first's
```

**Goldens, fixtures and tests.** The goldens that record a present say move: stub_short (turns 7 and 20; its narration
requests at calls 15 and 39, its reader requests at calls 16, 17, 19 and 40), stub_party (turn 8; reader requests 65, 68,
71), stub_fight (turn 15; reader requests 51 and 53) `[run: the survey's grep; call = file line less one]`. They are
re-blessed with the rebless skill, every changed request and outcome listed with this one reason; if a state, an
outcome's kind or a step changes, I stop. features.yaml and improv.yaml move the data hash: the fight fixtures are
re-stamped too (hash only). Tests that hold today's words take the new ones, nothing else in them: put_away_888 (its
put_away say), left_lying_417 (its "Never show it taken", Q31), coin_out_804:242 (the say at inventory_actions.py:779),
improvised_effect_c181:81 ("the gate is blocked now" in the row's say; the player line and the act brief keep it),
heard_not_answer_692 (fixtures); the "not in" checks that the new words would silence (act_switch_603:141,
improvised_effect_c181:55) are made to look for the new words too.

**Found on the way, named for the follow-up list `[read]`:** (1) the tide's hours are told 8 hours off the game clock:
features.low_tide_text counts hours from the campaign's first minute and the clock starts at 8 in the morning
(engine/features.py:188-190, engine/clock.py:8, 31), and that text reaches the player in a clue (places.yaml's
{low_tide}); (2) a camp of outlaws whose loot will not fit says "the rest left", but the rest is never put on the ground
(scenes/road_actions.py:883-897), a facade.

**What it does not change.** The stand-in lines shown to the player (data/rules/failures.yaml `stood:`) are read from a
row's facts, not its say; about forty are in the present ("You now have {what} in your pack.", "You're at {what} now.",
"Now there's {what} here."), and they can show after a later step changed the state (show_conflict, scenes/world.py:
4596-4614) or at the next load (recover_unshown, :1245-1262). Rewording them is player-facing: Q33.

**Review of the first draft (goals-reviewer, 2026-12-07), and what changed:** (1) features.change's words are also a
player line and act's brief: they stay; the row takes a new past form. (2) "became {shown}" made bad English ("became
opened"): a `said` for each `becomes`, in data, checked. (3) The closed way had four texts, not one, and the tide's hour
is wrong: the row's say drops the forecast; the hour's fault named. (4) Q31 leaned on the narrator's prompt; the real
guard is c102's check: the road find now records the transfer it needs, the "did not take it" clauses (contradicted by a
later pick-up as the order was) are gone, and the loot camp's facade is named. (5) The fence listed today's words, not
the class: the rule is now "no is, are or now", over every `say`, every builder and data key listed. (6) The rows touched
had no character: `of=` added, a second character tested. (7) "Turned up here" claimed an arrival, and "here" goes stale
at another place: "was there at {place}", the place named. (8) A test that holds today's words was missing
(coin_out_804), two "not in" checks would have gone silent, and the rope case proves tense only: all said. (9) improv's
`said` needs a data_check rule, news too, and the fight fixtures move with the data: added. On Q32 the reason was not
the real one: a refusal's `why` is the player's own refusal line. On Q33, f892 should follow f891 directly.

A re-check of the changed lines then found eight more, all fixed: one more event say fails the rule (a part payment's
"that much is settled ... here", reworded) and the fence meets says that are no row's (listed exempt); closing a part has
no `becomes` key (a said added and checked); c102's reach stated plainly in Q31; the `of=` list made whole; the road
find's place is the road stop's own name; three improv wordings that were missing (force, rig, move) and the "roughly"
prefix; "for a while" after a past form reads as over ("to last a while"); the outlaw camp's line made past throughout.

**Questions, answered `[owner, 2026-12-07: "Approve as recommended"]`:**
- **Q30.** The new words in the table, as drafted.
- **Q31.** The narrator's orders go; the fact stays, and c102's check, now covering the road find, guards later
  passages of the same line.
- **Q32.** A refusal's reason is left as it is: it is the player's own refusal line.
- **Q33.** The present-tense stand-in lines as f892, straight after f891, every reworded line through the blind reads
  before the owner reads it.

### f891 as built `[run]`

Built as planned (tools/sim/said_happened_891_test.py, 86 checks; 55 failed on the old code for the right reasons). Two
of the approved words (Q30) gave bad sentences in the build and were changed, narrator-facing only: the improv says that
put a verb before {what} ("the player rigged {what}", "broke", "moved", "hid") read "the player rigged rig a snare"
when {what} is the player's own words, so they take the mark's own label shape: "rigged by the player: {what}", "broken
by the player: {what}", "moved by the player: {what}", "hidden by the player at {place}: {what}" (block's "the player
blocked the way: {what}" was already that shape); and a closed way's say uses the state's own past words with "the way
to {name}" as its name, so collapsed reads "The way to X collapsed.", not "was collapsed". The goldens differ only in
these says and in the `of` field the plan adds to each row touched: stub_short at inputs 7 and 20 (requests 15, 16, 17,
19, 39, 40), stub_party at input 8 (requests 65, 68, 71), stub_fight at input 15 (requests 51, 53); no state, kind, step
or word shown to the player moved.

### f892: a stand-in line tells an act, never a holding or a presence that may have ended (pseudocode) `[built; owner's Q33]`

**Status: third draft (2026-12-07), after a goals review of the first and a re-check of the second (their findings and
what changed are at the end of this sub-section), and four rounds of blind reads. Approved by the owner 2026-12-07 (Q35,
"Keep them"); built after f891 (041b79d), as built below. Pillar 1.**

**What goes wrong `[read: survey, review]`.** A stand-in line is shown to the player in place of a passage, filled from a
row's facts (engine/failures.py stood_lines). Most tell what the player did, in the game's present voice ("You pick up
{what}."), which stays true. Some claim that something is held, here or so now ("You're carrying {what} now.", "You're at
{what} now.", "Someone's here to see you: {who}."), and some claim an act that did not happen (a search, where the player
watched; leaving a thing "where you found it", where they set it down). They are shown at four moments when a present
claim may already be false: when a line's own passage is lost, every untold row of the line with facts (stood_standin,
scenes/world.py:2066-2072, through line_standin :2545 and :2779: "pick up the lantern and set it down" would read "You're
carrying the lantern now. You set down the lantern."); after a passage the engine judged to contradict a refused or failed
transfer, a lock or an encounter (show_conflict, :4596-4614); at the next load for an operation whose passage was never
shown (recover_unshown, :1245-1262); and in a trade's receipt (scenes/trade_narration.py:396-400).

**The class: the kinds that can be shown.** A stand-in line is drawn for a row with facts, for a row passed to
operation.transfer (outcome_prose.py:154-157 makes one from any transferred row), and in two places that name a kind
directly (a sighting's arrival as moved, scenes/world.py:4583; a work refusal as not_done, scenes/work_actions.py:276).
Today that is nine kinds written with facts `[run: a scan of every ledger.add and purse.move with facts at 76936f0; read:
re-check]`: arrived, carried, changed, found, gained, happened, left, paid, put_away; gained also through a transfer; and
moved and not_done drawn directly. In those kinds every line that claims a holding, a presence or a moment as now, or an
act its writers do not do, is reworded. The other kinds (made, took, given, tended, departed, received, gathered, closed,
end, hurt, worked, ended, refused) are never shown today; they are not reworded, and the fence makes any of them pass the
day it can be shown. Kept as they are: paid, put_away and not_done (each line an act, or what was not done this turn).
An attentive watch's happened row shows its own wait line (failures.py:88-90); only when it records no elapsed minutes
does it fall to happened's lines, a fault named, not fixed here.

**Every filled line starts with a capital `[read: re-check; engine/told.py say does the same]`.** A line that opens on
{who} prints in lower case for a sender the player has not met ("a messenger from Varn ...", engine/court.py:137;
matters.py:369; the mentor before an introduction, world.py:6007). engine/failures.py `_fill` capitalises the first
letter of the line it fills, as told.say does: the stand-ins, stood_any, part_stood, shown_later, fight_let_go,
round_stood, victory_stood, goddess_silent and fight_begun, each shown whole or opening a sentence. The done and missed
clauses go through `_clause`, not `_fill`, and stay lower case: they are spliced inside part_stood's line and ", then "
joins (scenes/world.py:2625). untold_moment_711_test.py:81 compares the sender's label with its case ("the chandler"):
it is changed to compare without case, nothing else in it.

**The change `[mine: drafted; two rounds of blind reads taken; a last fresh read before the owner]`.** failures.yaml
`stood:` and the one line of failures.py above; every new line takes its old line's place (a line is drawn by position,
failures.py:215-221, and stub_short records the moved line "You make your way to the deep hollow.", which stays); each
kind keeps six lines, all different, the same placeholders; arrived keeps three lines with only {who} (untold_moment_711).

| Kind | Today (by place) | Becomes |
|---|---|---|
| gained | 1 "You now have {what} in your pack." / 3 "You've got {what}." / 4 "You take {what}. It's yours now." | 1 "You stow {what}." / 3 "You get {what}." / 4 "You take {what}." |
| carried | 1 "You're carrying {what} now." / 3 "In your hands: {what}." / 5 "You've got {what} in hand now." / 6 "You keep {what} close." | 1 "You lift {what}." / 3 "You take {what}." / 5 "You grab {what}." / 6 "You snatch up {what}." |
| found (its writers record a watch of a group already found, scenes/encounter_watch.py:195, 252) | 1 "You find {what}." / 2 "There it is: {what}." / 3 "Your search turns up {what}." / 4 "You come across {what}." / 5 "Something catches your eye. It's {what}." / 6 "You've found {what}." | 1 "You watch {what}." / 2 "You keep {what} in sight." / 3 "You keep an eye on {what}." / 4 "You track {what}." / 5 "You study {what}." / 6 "You get a good look at {what}." |
| moved | 1 "You're at {what} now." / 5 "Here you are, at {what}." | 1 "You make it to {what}." / 5 "You end up at {what}." |
| arrived | 1 "{who}, {what}, is here and has been asking for you by name." / 2 "{who}, {what}, has come looking for you." / 3 "Someone has been asking after you: {who}, {what}." / 4 "Someone has come looking for you: {who}." / 5 "There's {who}, come to find you." / 6 "Someone's here to see you: {who}." | 1 "{who}, {what}, asks for you by name." / 2 "{who}, {what}, turns up asking for you." / 3 "{who}, {what}, comes to see you." / 4 "{who} comes looking for you." / 5 "{who} comes to find you." / 6 "{who} finds you." |
| left (a drop, a placement on something, a marker) | 1 "You leave {what} where it is." / 5 "You don't take {what}." | 1 "You leave {what} there." / 5 "You let go of {what}." |
| changed (a mend, object_work.py:78; a setting moved, physical_request.py:326) | 4 "When you step back, {what} isn't the same." / 5 "You set to work on {what}, and when you're done it's different." | 4 "You work on {what}." / 5 "You see to {what}." |
| happened (a matter's moment, also drawn at the next load) | 1 "Something's going on around you." / 2 "People nearby are looking at something." / 3 "There's a stir close by. Worth a look around." / 4 "People nearby have stopped what they were doing. Something is happening." / 6 "You've missed something. Look around." | 1 "Something stirs nearby." / 2 "Heads turn." / 3 "A commotion, close by." / 4 "Everyone nearby freezes." / 6 "Something catches your eye. Worth a look around." (the game's present voice, telling an act; the moment happens in front of the player, matters.py:303; the readers' own terse rewrites) |

**The fence, written first: tools/sim/stood_acts_892_test.py.**

```text
the shown kinds: a scan of the game files (game_files(), ast) for every ledger.add with facts (a second positional or
    facts=), every purse.move with facts, and every operation.transfer with a row (its row's kind, where the scan can
    read it); plus the kinds drawn directly (world.py's sighting: moved; work_actions.py: not_done); that set must equal
    the test's list, so a writer that starts showing a new kind fails until the kind is added and its lines pass. Calls
    the scan cannot read (a ** splat, e.g. engine/observation_answers.py:357) are listed in the test by name
every line of a shown kind holds none of these as words, placeholders aside: is, are, isn't, aren't, now, here, there's,
    here's, it's, that's, something's, you're, you've, you have, yours, in hand, has come, has gone, has been ("that's"
    allowed in two lines by name, each true for good: paid's "That's {amount} gone, paid to {who}." and changed's
    "That's {what} changed.")
failures.py's own checks still pass (six lines, all different, known placeholders, no dash); line_voice_712 passes;
    every filled line starts with a capital, a lower-case {who} included; a done clause stays lower case inside a
    part_stood line
through the real paths: "pick up the lantern and set it down" with the line's passage lost shows the carried and the
    left line, neither with the lantern still in hand; a pick-up from the ground whose later step is refused
    (show_conflict's trigger) shows a gained line in the new words, and none that has the thing in the pack now;
    recover_unshown at a load shows an arrival and a matter's moment in the past; a court messenger's arrival line
    starts with a capital; stub_short's moved line unchanged
```

**Data and tests** (corrected in the build: see "f892 as built"). failures.yaml moves the data hash (wording): the goldens' meta and the fight fixtures' headers (which
hold the whole hash, tools/sim/fight_fixtures.py:368) are re-stamped. No test pins a line being reworded `[read: review]`;
untold_moment_711 needs three arrived lines with only {who}, and has them, and checks no line starts in lower case; its
check that the label appears in the line compares without case (above).

**Review of the first draft (goals-reviewer, 2026-12-07), and what changed:** (1) seven of the eleven kinds reworded are
never shown: f892 rewords only the kinds that can be shown, and the fence makes any other pass the day it can be. (2) A
tended line the fence would fail: tended is not shown. (3) The most common moment, a line's own passage lost, was
missing: named and tested on a case other than the one that found it. (4) Kept lines still claimed presence and found was
left out: found and every arrived line reworded, the words widened. (5) closed and end are left out because nothing
shows them, not because an unlock writes its own. (6) Lines that would be false if their kind could be shown (made,
departed, tended): not reworded now. (7) A golden records a moved line by position: every new line keeps its place, and
the fixtures' headers always move. (8) show_conflict needs a refused transfer: named.

**Re-check of the second draft, and what changed:** (1) a line opening on {who} printed in lower case for an unmet sender:
_fill capitalises every filled line, as told.say does. (2) "You leave {what} where you found it." and the kept "You
don't take {what}." were false for a drop, a placement and a marker: both reworded as acts true of all three. (3) Found's
writers record watching, not a search: the search lines reworded. (4) The shown kinds were miscounted: nine with facts,
plus moved and not_done drawn directly. (5) A transferred row is shown without facts: the scan reads operation.transfer
too, and names what it cannot read. (6) An attentive watch shows its own wait line: the named fault narrowed; happened is
drawn at the next load too, so its lines are reworded, not exempt. (7) The show_conflict test could pass showing nothing:
it now asserts a gained line in the new words, from a pick-up.

**A second re-check, and what changed:** the capital letter would break untold_moment_711's case-matched label check (the
test edit named); the done and missed clauses do not pass through _fill and must stay lower case (said, and fenced); two
kept found lines still claimed a discovery (reworded as watching); a happened line contradicted a moment in front of the
player, and the happened lines take the game's present voice; changed's new verbs overstated a mend or a moved setting
(plain verbs); "that's" added to the fence, two true lines allowed by name.

**The blind reads `[run]`:** four rounds of two readers on two models, each seeing only a shuffled sheet, the last with
settled lines mixed in as controls (all five read human). Kept
from them: one plain verb and its object reads human; a padded verb ("take hold of", "your eye falls on"), a perception
frame ("You see ... coming"), a transitive "turn up" for a creature, and a name's role bolted on read AI. Revised as the
readers suggested where the truth allowed. The weakest family stays happened: a stand-in for a moment the line cannot
name reads as ambient filler to every reader, whatever its words; its lines are the readers' own terse versions.

**Question, answered `[owner, 2026-12-07]`:**
- **Q35.** "Keep them": the stand-in lines above and the capital letter in _fill.

### f892 as built `[run; read: review]`

Built as planned (tools/sim/stood_acts_892_test.py, 36 checks, after the review's fixes; on the old lines and the old
`_fill`, 15 fail for the right reasons: the words, the capital, the lantern's carried lines 1, 3, 5 and 6, show_conflict's
gained lines 1, 3 and 4, the six recoveries). The goals review of the diff (2026-12-07) found every changed line the table's, verbatim and in its old
place, and every caller of `_fill` showing its line whole or opening a sentence. Its test findings were taken: the
fence's words also catch "in your hands" and "keep ... close" (two of the removed carried lines passed it); the kinds
written with facts are checked apart from the two drawn directly, so a ledger row for moved or not_done would fail; the
court messenger's arrival is drawn through stood_lines; the capital check reaches every stand-in list; show_conflict is
asserted to fire.

The data hash does not move `[read: data/rules/wording.yaml:17; run]`: failures.yaml is listed as wording (f718), so
"Data and tests" above was wrong. The goldens' meta keeps a words stamp, which layers_517 and rebless_keeps_732 hold: the
three goldens were re-blessed for it alone (each replayed first, every input, request, outcome and shown word the same;
meta moves in words, made and commit). The fight fixtures' headers hold the data hash only and replay as recorded:
nothing re-stamped there.

Found by the review, left for the owner `[read: review; checked against the code]`:
- **Two kept left lines tell an act a set-down does not do.** "You leave {what} behind." (a departure) and "You let
  {what} be." (a non-act, the class of "You don't take {what}." that the table rewords). The table missed them. "You put
  {what} down and leave it." and the new "You leave {what} there." read false when the same line takes the thing back
  ("set it down, then take it back"), which the fence does not try. New lines are the owner's to read: drafted, through
  blind reads, as a follow-up.
- **A kept gained line claims an end state.** "You come away with {what}." is false at show_conflict after "pick up the
  silverleaf, then drop it". The same follow-up.
- **A sentence that opens on a fact, older than f892.** fight_begun's "Weapons out. {foe}, {count}." prints "Weapons out.
  wolf, two of them." whenever an ordinary fight's opening is lost (scenes/combat_scene.py:389 lowers the name; three
  of the six lines). `_fill` capitalises a line's first letter only, as planned. The class is a filled value at a
  sentence start, in failures.py and told.py alike: a plan of its own.
- **The zero-minute wait is wider than said.** Besides the attentive watch, a rest or sleep wait row (scenes/world.py:6889,
  when observation answers are on) with no minutes falls to happened's lines, whose new words name people ("Heads
  turn."): falser for a rest alone in the wild.
- **not_done's "There wasn't time for {what}."** gives a false reason at the work refusal (older; not a shown-later kind).

### The player's own things, f893 to f896: what a ruling needs that is the player's own is never made `[split; owner's Q26, Q36, Q37, Q40, Q41, Q43]`

**Status: second draft (2026-12-08), written after the owner's direction and a second survey (scratch f893_survey2.md);
reviewed the same day: five high findings. A split into one-clause features and two questions are put to the owner at
the end of this sub-section; nothing is built. The first draft was reviewed the same day: two high findings, and a switched-off answer to the same
class already in the tree (c187). The second draft waits on the direction put to the owner at the end of this
sub-section (Q40, Q36, Q37), answered by the owner 2026-12-08 ("Approve as recommended"). Pillars 1 and 2.**

**What goes wrong `[read: survey of engine/act.py, engine/ruling.py, engine/purse.py; run: a probe through ws.on_other, as
carried_706 drives it]`.** An improvised act's ruling names what it needs (engine/act.py SYSTEM, "needs"): one of the
five kit goods (act.yaml carried_goods) by its own name, which the game looks for in the pack, or "any other small thing
... with where it comes from". engine/ruling.py make_room (:303-313, f592, f706) makes every other thing need a new
object lying at the place, with a lasting mark and a made row, and the narrator is told "THE WORLD NOW HOLDS (made for
this, and real from now on; show it)". The act's request never shows the purse, and no ruling path takes anything from
the pack or the purse. In the probe, today:
- "I give the laborer five silver to pay a wheelwright", the need "five silver coins" from "your coin purse": silver
  coins are made lying in the square, the purse is 1000 copper before and after, and the narrator is told to show them.
  This is the live play's line (Q26, traced).
- "I use my healing draught", with one in the pack, the need named "healing draught" from "your pack": a second healing
  draught is made lying here, for the taking. The pack's is untouched.
- "I take the waterskin from my pack", with none: a waterskin is made lying here.

f797's guard (purse.without) has had no caller since 092ca27, and the words it cleaned (the ruling's `works`) are shown
to no one now. The prose check (purse.found) reads only coin said to come to or leave "you": "She accepts the five
silver coins" passes it. With no coin made, the brief no longer invites that sentence.

**The class `[mine]`.** A thing a ruling needs that is the player's own: their coin; an item they have (pack, worn,
carried in hand, key items); an item the ruling says comes from their own pack or purse that they do not have. Each is
made new at the place today. Q34 (f706) stands for the rest: the kit is carried or the act is refused, and any other
small thing is the place's to supply ("charcoal from the cold brazier", "a scrap of cloth from your sleeve").

The first draft's pseudocode and questions (a coin need refused, a held test widened from the kit's, claims read from
`where` alone) are replaced by the second draft below; what its review found follows.

**Review of the first draft (goals-reviewer, 2026-12-08), and what it found `[read: review; run: its probes and mine]`:**
- **High: the held test is too narrow.** Widening the kit's name test to everything held misses the names players use:
  "my sword" with a copper longsword worn, "the letter" for a key item, "two healing draughts", "a pinch of salt". With a
  container in `where` the act would be refused though the thing is held; without one it is still made: "I pry the lid
  open with my sword" makes "the my sword" lying in the square today `[run]`.
- **High: refusing every coin need refuses honest lines and dead-ends the live one.** The live line ("I give the laborer
  five silver...") would be told to give, which the player did; the kept ruling repeats the refusal. "I flip a coin" would
  be refused with a line about paying. f420's coin test, read on need names, is true for "a coin purse" and "silver" and
  false for "a bribe", "wages", "two crowns".
- **Medium:** refusing a trifle claimed "from your pack" narrows Q34 (the plan said Q34 stands); c187 already covers this
  class behind two switches and the plan did not name it; claims_own misses "from the pack" and "the character's belt",
  and its evidence was my own stubs, not the model's words; lacks_good reads "You have no some salt" and "That needs
  waterskin" for a free name; the player's own people and gear are made new too ("my hireling" makes a new person, "the my
  hireling"; "my tent" a part of the place); the talk step can still have the laborer take the coin; the tests lacked near
  names and a second character.
- **Low:** a new told.yaml key moves the data hash as well; markers.py:196 is a second maker (switched off in data); the
  check must read v.ruling.

**c187, measured `[run: the same lines through ws.on_other, c187's owned_act off and on (DND_OWNED_ACT_AUTHORITY)]`.** c187
(Codex) is "a ruling cannot supply the actor's property or pronounce its unrecorded transformation": engine/owned_act.py
resolves "my X" in the line and a pack named in `where` against what the character carries, wears and holds as key items.
Shipped off; the owner has not ruled on it (doc 71).

| The line (the ruling's need) | Today (off) | c187 on |
|---|---|---|
| "I give the laborer five silver to pay a wheelwright" (five silver coins, from your coin purse) | coins made here, purse unchanged | the same |
| "I use my healing draught to clean the wound" (one held) | a second draught made here | refused: "That won't work, not this way. Do something else." |
| "I take the waterskin from my pack..." (none held) | a waterskin made here | refused: "That needs waterskin, and you carry none." |
| "I pry the lid open with my sword" (a longsword worn) | "the my sword" made here | refused: "That needs sword, and you carry none." |
| "I bind the cut with a scrap of cloth" (from your sleeve) | made here (Q34) | the same |
| "I flip a coin to decide" (a coin, from your purse) | "the coin" made here, purse unchanged | the same |

So c187 stops the conjuring but refuses two honest lines of the four, knows no coin, and keeps its refusal words in code.
Neither it nor my first draft is ready. (Corrected after a second survey: an earlier run of these lines in one game
showed the coin flip refused; that was the first line's coins lying on the square, counted as the need. Run alone,
the flip makes "the coin" here, switched off or on.)

**The direction, put to the owner before a second draft `[mine: recommendations]`:**
- **Q40. One resolver: build on c187's, or write a new one?** (a) Recommended: f893 makes c187's owned_act the one place
  that settles "is this the player's own, and do they have it": its name test fixed (a worn longsword answers "my sword",
  a key item answers "the letter", two draughts answer "two healing draughts"), its words moved to told.yaml, the
  containers to data, coin added, and it then ships on. Its semantic sibling (improv_material, a model call) stays off.
  (b) A new resolver in act.py, and c187 struck, so there are never two. Either way one name test, not three.
- **Q36. A coin need.** (a) Refuse it, pointing to give or pay: the live line dead-ends and "I flip a coin" is refused.
  (b) The act spends the coin through the engine: a second way coin moves, against f797. (c) Recommended: a coin need
  whose act pays a person here is handed to the give path (pay_with_coins: it books a ware or a fee, asks what the coin
  is for, f845, checks the purse, and moves it, f802), so the live line pays the laborer; a coin need that pays no one,
  with coin in the purse, is the player's own coin held (nothing made, nothing moved: "I flip a coin" goes on); with an
  empty purse it is refused. A coin the act would spend on no one ("I toss a coin into the fountain") is kept, not spent:
  named, its own feature.
- **Q37. A thing the ruling says is the player's own that they do not have.** (a) Recommended, amending Q34: goods and
  gear the player does not have are refused (as the kit is today); a trifle the ruling says comes from the player's own
  pack or pocket (a stub of chalk, a bit of twine) is made carried by them, so it is real where the ruling says it came
  from, as Q34 asks. (b) Refuse every claimed thing not held, trifles too. (c) Leave claims alone: only coin and held
  things are fixed.
- The player's own people and gear named as needs ("my hireling", "my tent"), now made new, go in the class: a possessive
  person need resolves to the party member it names, or is refused; a possessive feature need is never made.
- The reader's misreading of the live give (talk and other) goes to the reading-accuracy work (Codex).

**The direction, answered `[owner, 2026-12-08: "Approve as recommended"]`:** Q40 (a), f893 builds on c187's owned_act as
the one resolver and ships it on; Q36 (c), a coin need that pays a person here goes to the give path, one that pays no
one is the player's coin held, an empty purse refuses; Q37 (a), amending Q34: goods and gear not held are refused, a
trifle claimed from the player's own pack or pocket is made carried by them; the player's own people and gear are in
the class. The second draft follows.

**f893, second draft (pseudocode) `[mine; facts: survey 2, run and read]`.** One place answers "is this the player's own,
and do they have it": engine/owned_act.py (c187), fixed as below, its switch shipped on (config.OWNED_ACT_AUTHORITY on
unless DND_OWNED_ACT_AUTHORITY is "0"). Its model-read sibling, improv_material (OWNED_ACT_SEMANTIC), stays off; when it
is switched on it still takes the place of this check, as today.

```text
where it runs: act.decide, after keep()/use() (moved from before them), where good_lacking runs today, on v.ruling and the
    step's own words. A refusal is kept with the ruling, so the same line typed again gives the same answer and asks the
    model nothing (GOALS: asking again never re-rolls it); today c187 refuses before keep() and a retype asks again.

claims(text, ruling): each thing the player's words or the ruling say is the player's own, with the need it names, if any:
    - "my X" in the player's words (as today), X ended at a join word (owned_act._BOUNDARY)
    - "from / in / out of my <container>" in the player's words, the thing named just before it (as today)
    - a need whose `where` names an own container: a possessive (my, your, their, his, her, the, the player's, the
      character's) and a word of act.yaml own_containers (new, moved from owned_act._CONTAINER and widened: pack,
      backpack, pouch, pocket, satchel, bag, purse, belt, inventory)
    - a need (any kind: thing, person, feature) whose own name starts with a possessive ("my sword", "your waterskin",
      "their own healing draught", "my hireling", "my tent"); the possessive taken off before the name is matched
    a need named by no claim is the place's, as Q34 has it (made where the ruling says it comes from)

held(actor, claim): what the character has that the claim names; one test, replacing owned_act._answers:
    - pack items, worn items, carried objects and key items, by the character's id (never the scene's one player)
    - the claim's name with counts and measures taken off (objects.name_of; a measure word of objects.yaml name_measures
      is the measure, not the thing: "two healing draughts", "a flask of healing draught", "a pinch of salt")
    - matches a held name by objects.same_thing (every word of the shorter in the longer, the same head)
    - or, for gear, when the claim's head is one of the item's weapon words (character/kit.py weapon_words(base): a worn
      copper longsword answers "my sword", "my blade" too)
    - a key item by same_thing on its name ("the letter" answers "Sealed letter to Orenna")
    no instrument test (Q41 below): a held thing the act uses is used, whatever the words around it

coin(n): a need is coin when ws.coin_word(its name) (f420, the one coin test), or when its head is a purse or pouch and
    the word coin is in it ("my coin purse"); a claim of the player's coin, whatever its where

for each claim, in order:
    coin:   the payee: the one person here the ruling names (a p-code in `uses` or a change's target; a c-code is a hire,
            "hire:<id>"), else a person need ruled here, else the one person the player's own words address
            (addressing.as_typed over ws.addressees_here(actor)); none, or two or more: no payee
            payee and an amount or none: the step is handed to the give path as a give of coin, the act's ruling set
                aside: ws.on_give(ActionIntent(kind="give", item=<the need's name>, target=<payee id>, summary=<the
                step's summary>), text), inside the same operation (the precedent: forced_talk runs the talk after the
                act). The give path asks the amount if none is named, asks what the coin is for (f845) unless the line
                is a gift or pays for a ware or a fee, checks the purse ("You only have ..."), moves the coin through
                purse.move (f802), tells the narrator. Nothing of the act is done; the act's own changes are dropped
                with the ruling.
            no payee, coin in the purse: the player's coin, used: the need is not made, nothing moves
            no payee, an empty purse: refused, lacks_good with {thing} "coin"
    held (one): used: the need is not made; the moment is "use <held name>" (as c187's success today)
    held (two or more): refused, objects.yaml "ambiguous" (as today)
    not held: a person need: refused, lacks_good with the bare name ("hireling"); a hire the words name by name or role
                  is held (as ws.addressees_here does for "my companion" with one hire)
              a feature or thing need whose name is a trifle (inventory.yaml trifles: scrap, length, stub, ...) and
                  whose claim names an own container: made carried by the character (make_room makes it, as today,
                  then objects.take; its made row says it came out of their pack, f891's past tense; the take writes the
                  carried row); take refused (hands full, too heavy): refused with the pick-up's own words
              anything else (a good, gear, a whole thing): refused, lacks_good with the bare name
    the actor not where their saved row is: absent_item (as today)
    a ruling's change aimed at a carried object a claim names: ambiguous (as today)

lacks_good's {thing}: the claim's name with the possessive, count, measure and article taken off ("waterskin", "salt",
    "coin", "hireling"); its three lines reworded to read with a bare noun of any kind (below, Q42)
owned_act's own words: the line written in code ("That won't work, not this way. Do something else.") goes with the
    instrument test; every line it shows comes from data
```

**What the player sees, line by line `[mine: from the pseudocode; to be measured by the build's test]`:**

| The line | Today | After f893 |
|---|---|---|
| "I give the laborer five silver to pay a wheelwright" (five silver coins, from your coin purse; the laborer in `uses` or addressed) | silver coins made on the ground, purse unchanged | the give path: "Pay the laborer five silver for what?", then the coin moves |
| "I flip a coin to decide" | "the coin" made on the ground | the player's coin used; nothing made, nothing moved |
| "I use my healing draught to clean the wound" (one held) | a second draught made | used; nothing made (nothing used up: named below) |
| "I pry the lid open with my sword" (a longsword worn) | "the my sword" made | used: "you use copper longsword" |
| "I take the waterskin from my pack..." (none held) | a waterskin made | refused: lacks_good, "waterskin" |
| "I mark the door with a stub of chalk from my pack" (none held) | chalk made on the ground | the stub of chalk made in the player's hands |
| "I bind the cut with a scrap of cloth" (from your sleeve) | made on the ground (Q34) | the same: a sleeve is no container |
| "I send my hireling to fetch water" (a hire in the party) | a stranger made, "the my hireling" | the hire; nothing made |
| "I pitch my tent" (no tent held) | "the my tent" made a part of the place | refused: lacks_good, "tent" |

**Put to the owner:**
- **Q41. The instrument rule.** c187 refuses a held thing used any way but "with" or "using" it ("That won't work, not
  this way."), so that no passage shows a change to a carried item the engine cannot record. It refuses "I use my healing
  draught to clean the wound" and every thing named from the pack. (a) Recommended: drop it. A ruling's changes cannot land
  on a pack or worn item (changes.yaml), and the narrator is told "Nothing lasting is different"; "I sharpen my sword"
  and "I polish my boots" go on, and a passage may say the blade is sharper with nothing recorded. (b) Keep it, with the
  wider instrument words improv_material uses (use, employ, wield, with, using), and refuse the rest in a data line.
- **Q42. lacks_good's lines** read badly with a free name ("That needs waterskin, and you carry none.", "Without coin in
  your pack, that cannot be done."). Reworded to read with a bare noun of any kind, through blind reads first, then to
  you.
- **Q39 (kept).** purse.without has no caller and nothing to clean; I would keep it (Codex's audit lists dead code).

**Not in f893 `[mine]`:** a held thing the act uses is not used up or moved (a draught poured out stays in the pack, as
the kit today: its own feature, "what an act uses up"); coin an act spends on no one ("I toss a coin into the fountain")
is kept, not spent, and the narrator's passage that tosses it is sent back by the prose check (its own feature); the
reader's reading of the live give as talk and other (Codex's reading work); purse.found's blindness to a third person
taking coin (named); f420's coin test misses a plural metal ("a few coppers") and "a bribe", every coin check alike
(named); a hire named as payee is out (the give path pays people here; a hire is paid by the party's own path); the
player's animal companions named as needs ("my wolf") are not resolved (named); markers.place_marker, a second maker,
stays off in data (objects.yaml marker_relations).

**Data:** act.yaml own_containers (rules: the data hash moves; the goldens' meta and the fight fixtures' headers are
re-stamped); told.yaml lacks_good reworded (wording). No prompt or schema change: no recorded request moves. Shipping the
check on changes what any recorded line with "my X" or a pack where does: the build replays the three goldens and
explains every change, or stops.

**Tests, written first: tools/sim/own_things_893_test.py**, each case run alone in a fresh game (two lines on one square
share what the first made), through ws.on_other as carried_706 drives it, for the host and a second character:
- coin: the live line with the laborer in `uses`, and with the laborer only addressed: the give path asks what the coin
  is for, nothing made, the purse unchanged until the answer; "I flip a coin": nothing made or moved; an empty purse:
  refused; "my coin purse" in "I hide my coin purse in my boot": the player's coin, nothing made
- held, by every kind and name: "my healing draught", "two healing draughts", "a flask of healing draught", "a pinch of
  salt", "my sword" and "my blade" with a longsword worn, "the letter" for a key item, a carried object: used, nothing
  made, the pack unchanged; "the bell rope hanging from the belfry" with rope in the pack: no claim, the place's (as
  carried_706)
- not held: a waterskin from "your pack", from "the pack", from "the character's belt": refused, lacks_good "waterskin";
  a stub of chalk from "my pack": carried by the character, a made row and a carried row, nothing lying here; with four
  things already in hand: refused with the pick-up's words
- people and gear: "my hireling" with a hire: the hire, nobody made; with none: refused; "my tent": refused
- the same line typed again: the same answer from the kept ruling, no model call
- unchanged: carried_706 (its "in your hands" rope case: no container word, so still the kit's), objects_592, the
  place's trifles ("charcoal from the cold brazier", "a scrap of cloth from your sleeve")
- owned_act_c187_test and improv_material_c187_test re-run; each case whose answer changes is listed with its reason
  (the instrument cases under Q41)

**Review of the second draft (goals-reviewer, 2026-12-08), and what it found `[read: review; run: its probes, each case
alone in a fresh game]`.** The direction holds (one resolver, the check after keep(), coin through the give path); four of
the nine rows above do not hold against the code:
- **"I flip a coin" ends "Your action could not be settled."** The coin branch sets no moment, so the act resolves to
  nothing. The planned test would not have seen it: it did not read the page.
- **Any person named becomes the payee, and every coin-named need the player's.** "I flip a coin and tell the farmer,
  'Heads'" is asked "How much?"; "I fish the coins out of the fountain" makes the place's coins the player's; "a coin
  from her purse" hands a theft to the give path. And the live line is no speech, so it is not "addressed": it reaches the
  give path only if the model named the laborer in the ruling. After the question, an honest answer ("for the
  wheelwright") moves nothing.
- **Things the game does not stock are refused for every character, a question you were not asked.** No starting kit
  holds more than a weapon, and no waterskin, tinderbox, flint, bedroll, tent, chalk, twine, cloak or belt exists in the
  goods or items. "I fill my waterskin at the well", "I wrap my cloak around her" would be refused for ever. Whether chalk
  is a trifle turns on the model's measure word ("a stub of chalk" yes, "a piece of chalk" no).
- **The player's own companion, camp, room and friends are refused, not left alone.** The summoner's starting wolf ("I
  send my wolf ahead"), a standing camp, a held room, "my mentor" with Maren here: each is "You have no ... with you."
- **refused_thing_839 breaks with c187 on** (a second refusal shown; a crash reading a saved row a test character does
  not have).
- Medium: the name test sits in one of three places; weapon words match "my light" to a dagger and miss "my weapon";
  "the", "his", "her" make other people's things the player's; a trifle made before its take leaves it lying when the take
  fails; "you use healing draught" lacks "your", and a hire would read "you use Bram Voss"; Q41 left out the acts that
  destroy a held thing ("I pour my healing draught over the wound": the draught stays in the pack while the passage pours
  it); engine code calling a scene handler, and what decide returns after a hand-off, were not said.

**The split, proposed `[mine]`.** f893 holds five clauses; the owner's rule is one clause per feature. Each feature below
extends the one resolver (c187's owned_act, as approved), is planned in full, reviewed and approved on its own, and ships
only what it has settled:
1. **f893: coin a ruling needs from the player's purse is never made** (the live fault, Q26). A coin need is the
   player's only when its `where` names their purse or pouch, or the line says "my coin" or "my purse"; any other coin
   need stays the place's (Q34, as today). The player's coin, paid by the player's own words (give, pay, hand, tip,
   offer, bribe: a list in data) to exactly one person here, goes to the give path; otherwise it is their coin used, with
   a moment shown; an empty purse is refused.
2. **f894: a thing the player holds, named as a need, is never made again** (the second healing draught, "the my
   sword"). One name test in all three places; gear by its weapon words less the generic ones, with "weapon" for what is
   in hand; key items by name; body words never a claim.
3. **f895: a thing the player claims and does not hold**, as you rule on Q43.
4. **f896: the player's own people and places** (a hire, a companion, a camp, a room) are found, never made new or
   refused while they are there.
Q41 (the instrument rule) is decided before f894 ships.

**Answered `[owner, 2026-12-08: "Approve as recommended"]`:** the split (f893 coin, f894 held things, f895 claimed and not
held, f896 the player's own people and places); Q43 (ii), a claimed thing that is no good, no gear and no key item is
made in the player's hands, goods and gear they lack refused; Q41 (b), the instrument rule kept with the wider words and
its refusal in data, until a held thing can be used up. f893 is planned next, alone. **Amended `[owner, 2026-12-08: Q46
(a)]`:** the refusal is the ruling's own (held change words, f897), and the word lists go away.

**Questions put to the owner (answered above):**
- **Q43. Things the game does not stock** (a waterskin, a tinderbox, a cloak, a belt), which the player claims to have.
  (i) Refuse: no character can ever have them. (ii) Recommended: a claimed thing that is no good, no gear and no key item
  is made in the player's hands, as a trifle is under Q37, so their word stands for what the game does not track; goods and
  gear they lack are still refused. (iii) Add the common ones to the goods, with prices (a content task of its own).
- **Q41, restated.** (a) Drop the instrument rule: every use of a held thing goes on and the thing is unchanged. "I
  sharpen my sword" works; "I pour my healing draught over the wound" also works, and the passage may pour a draught that
  stays in the pack. (b) Recommended until a held thing can be used up: keep it, with the wider words (use, employ, wield,
  with, using), its refusal moved to a data line: "I use my healing draught to clean the wound" and "I pry the lid open
  with my sword" go on; "I pour my healing draught over the wound" and "I sharpen my sword" are refused.
- **Q42's lines** (lacks_good, reworded to read with a bare noun) went through three rounds of blind reads on two models
  with settled lines as controls `[run: scratch blind/sheet_f893*.txt and keys]`. Both read human in every round: "You've
  got no {thing} with you." and "You look through your things. No {thing}." "No {thing} on you." reads human for a small
  thing, odd for a large one ("No tent on you."). The kept first line, "You have no {thing} with you.", read as machine
  every time and goes. "{Thing}? You've got none." broke on a counted noun ("Torch? You've got none."). The kit's refusal
  shows them today (f706); they go to you with f893, whose empty purse is their first new use.

### f893 alone: coin a ruling needs from the player's purse is never made (pseudocode) `[built; owner's Q26, Q36, Q44, Q45]`

**Status: fifth draft (2026-12-08), after the owner's Q44 (a) (the ruling names who is paid; the engine never reads the
player's words for it) and the fourth draft's review, whose corrections it takes (listed after the draft), with a
re-check's small corrections in, and Q45 (a). Approved by the owner 2026-12-08 ("Approve as recommended": the draft, Q45
(a) and the three sets of lines); built, as built below. Pillars 1 and 2.**
Facts from survey 2 and both reviews (scratch f893_survey2.md, f893_review.md, f893_review2.md); marks below.

**The clause.** Coin an act's ruling needs that is the player's is never made, and nothing the ruling buys with coin is
granted unless the coin moves. Who is paid is what the ruling says, never a reading of the player's words again.

```text
engine/owned_act.py (c187's module, the one resolver; this clause runs always, the rest of c187 stays behind its switch
until f894). Data in act.yaml, each list checked by act.problems(): own_possessives, own_reach (2), own_purse,
own_about, payment_nouns, pay_words; told.yaml coin_used and coin_bought.

own_purse(where): the need's `where` names the character's own money:
    a word of own_purse (purse, pouch, pocket) with one of own_possessives (my, your, the player's, the character's,
        their own) within own_reach words before or after it ("from your coin purse", "the purse at your belt",
        "from your pocket"), and no other person's possessive anywhere in the where ("her purse", "the guard's purse
        at your belt" are not)
    or one of own_possessives followed by a word of own_about (belt, hip, person, money, coins, coin, silver, copper,
        gold): "at your belt", "on your person", "from your coins"

mine(n, words): a thing need is the player's coin:
    (ws.coin_word(n.name), f420's one coin test, or n.name's head is a word of payment_nouns: bribe, fare, toll, tip,
        fee, wages, price, alms; a name's head is the game's own, objects._head: "a purse of silver" is silver)
    and its head is no word of own_purse (a need for the purse itself, "my coin purse", is the purse: f894's, made as
        today until then)
    and (own_purse(n.where) or the step's own summary has one of own_possessives with a coin word within own_reach
        words after it: "my coin", "my last copper")

coin_changes(v): every change of the ruling resting on coin (because "coin"), wherever it lands, among the changes the
    chain kept (v.ruling.changes) and those it dropped (v.dropped): the guard made "open" by a bribe is dropped by the
    chain (a person outside a situation only believes and feels) and is still a payment

payee(v, T): the one person paid, when every coin change lands on that one person outside a situation:
    a p-code: that person's npc id; a companion's c-code that is a permanent hire: "hire:<id>" (on_give pays a hire
        through give_to_hire, which takes permanent hires only); any other companion: no payee
    a part, an object, a situation's part or person, two people, or none: no payee

coin(ws, actor, T, v, words, continuing) -> (ruling, reason, handoff):
    claimed = [n for n in v.ruling.needs if n.kind == "thing" and mine(n, words)]
    paid    = coin_changes(v)
    neither: (v.ruling, "", None)                                      nothing of this clause
    the purse empty (ws.player_of(actor).character.coins == 0) and claimed or paid:
        reason = told.say("lacks_good", turn, thing="coin")            nothing made, granted or moved
    paid, a payee, the summary holds a word of pay_words (every form: give, gives, gave, given, giving; hand, hands,
    handed, handing; pay, pays, paid, paying; tip, offer, bribe, slip, press, pass, toss, drop and their forms), no
    change of the ruling on anyone or anything but that payee (a belief or feeling of the payee's beside the payment
    is set aside with the ruling, not refused), no need of any kind but at most one claimed coin need (a need for a
    way, a part, a person or another thing is other content), actor is ws.acting, and not
    `continuing` (an act taken up from waiting, act.py:1052, asks nothing new before the line typed is read):
        handoff = (the payee's target, the claimed need's name when ws.coin_word(it) else "coin")
        the ruling's stakes are not rolled: the give path rolls its own (a bribe, offer_bribe)
    paid otherwise (no payee, no pay word, other content, two claimed needs, another actor, continuing):
        reason = told.say("coin_bought", turn)                         refused, never granted free
    claimed, nothing paid, and the summary holds a word of pay_words (Q45 a): reason = told.say("coin_bought", turn)
        (the step pays someone the ruling does not name: refused, kept; nothing claimed moved)
    claimed, nothing paid, no pay word: the player's coin used: the claimed needs taken out (never made); `coin_used` set, so
        that resolve, when nothing else carries the act (no change, nothing made, no private action, no addressed
        step, no body) and the act is not rolled, shows told.say("coin_used") to the player; the narrator is told the
        attempt in the step's own words (world_improv.what_of(words)), "Nothing lasting is different"; the purse is
        unchanged. A rolled act shows its roll as today, its subject the step's own words, not a coin.

engine/act.py decide: after the no and the deadly warning (act.py:894-902), on v.ok and not put, after keep()/use(),
before good_lacking (act.py:903):
    ruling, reason, handoff = owned_act.coin(ws, actor_id, T, v, words, continuing)
    reason:  ws.refuse_for(actor_id, reason); return ""        kept: a retype gives the same answer, GOALS.md:233
    handoff: ws.on_give(ActionIntent(kind="give", target=<target>, item=<item>, summary=words), text)
             the step marked unsettled when the give path refused or only asked (world.py:3871), so the act's minutes
             are not charged for it; return ""   (as a refusal returns; the talk-with-hands caller then adds no talk,
             world.py:5486). The first engine module to call a scene's handler: the call is on the scene as every
             refusal is (ws.refuse_for), and the hand-off is one call, made here so all five ways into decide share it.
    else:    v.ruling = ruling; the coin_used mark passed to resolve
```

The give path then does what it does for any coin given (scenes/inventory_actions.py on_give, pay_with_coins,
give_to_hire): a ware or a fee it books, a bribe it offers and rolls, a gift it moves (purse.move, f802), coin for
nothing it asks about ("What's the 5 silver for?", f845), "How much? Say an amount, or what you're paying for." when no
amount is named, "You only have ..." when short. Nothing of the act's own ruling is made, changed or told: the ruling
held only the payment.

**What the player sees `[mine: from the pseudocode and the fourth review's runs; to be measured by the build's test]`:**

| The line (the ruling) | Today | After f893 |
|---|---|---|
| "I give the laborer five silver to pay a wheelwright" (five silver coins, from the purse at your belt; a change on the laborer, because coin) | coins made on the ground, purse unchanged | "What's the 5 silver for?" (f845); "a gift" or "keep it" moves it |
| the same, with no change on the laborer | the same | refused with a coin_bought line (Q45 a); nothing made or moved |
| "I slip the guard a bribe to let me pass" (a bribe, from your purse; the guard open, because coin, dropped by the chain) | the bribe made, purse unchanged | "How much? Say an amount, or what you're paying for." |
| "I bribe the guard and climb the wall" (the coin change, and a way) | the bribe made, the guard warmer, the climb | refused with a coin_bought line; nothing granted |
| "I pay the toll for the wayside shrine" (the shrine lit, because coin) | the shrine lit, purse unchanged | refused with a coin_bought line |
| "I give Bram two silver" (Bram grateful, because coin; Bram a companion) | coins made, Bram's change dropped | the give path pays Bram (give_to_hire) |
| "I flip a coin to decide" (a coin, from your purse), not rolled | "the coin" made on the ground | "You fish a coin out of your purse." |
| "I hide my purse in my boot" (my coin purse) | "the my coin purse" made | the same (the purse itself is f894's) |
| "I take my silver ring from my pouch"; the fountain's coins; "a coin from her purse" | made | the same |
| a claimed coin need or a coin change, with an empty purse | made, or granted | "You've got no coin with you." |

**The fourth draft's review, taken `[read: review; run: its probes, scratch coin/r4]`:** the payee from the ruling fixed
the third review's word-reading faults (the laborer by her epithet reached "What's the 5 silver for?", and "I give the
farmer five silver as a gift and flip a coin" paid once). Its corrections, made above: every coin change counts,
wherever it lands (the shrine lit "because coin" was granted free); the changes the chain drops count (the guard made
open by a bribe, a companion paid); the pay words in every form ("Giving the laborer", "slip"); own_purse reads "the
purse at your belt" (it was made as today); a need for the purse itself is no coin ("I hide my purse in my boot" showed a
coin taken out); the coin line only for an unrolled act, the narrator told the step's own words; the hand-off's
conditions said exactly, and refused for an act taken up from waiting; the lists and the reach in data.

**Not in f893 `[mine]`, named:** the answer "for the wheelwright" to f845's question moves nothing; a passage may show
the payee take coin in the line's other step (a talk), which this clause does not reach (the prose check reads only
coin said to "you"); coin spent on no one ("I toss a coin into the fountain") is kept; coin used is not checked
against the amount named ("I count out fifty gold" with three silver goes on); the road option passes the whole line as
its summary, so there another step's pay word or "my coin" is read; f420's coin test misses "a few coppers"; the act's
worked frame (act_done) and two of the give path's lines ("How much? Say an amount, or what you're paying for.", a digit
in "What's the 5 silver for?") read as machine to the blind readers (older lines, named for you); the reader's misreading
of the live give (Codex's reading work); f894 to f896.

**Data:** act.yaml own_possessives, own_reach, own_purse, own_about, payment_nouns, pay_words (rules: the data hash moves;
goldens' meta and fight fixtures' headers re-stamped); told.yaml lacks_good reworded, coin_used and coin_bought new. No
prompt or schema change: no recorded request moves. The goldens are replayed and any change explained (none expected: no
recorded ruling has a need or a change resting on coin).

**Lines, for the owner to read before the build `[run: blind reads on two models, settled lines as controls, scratch
blind/sheet_f893*.txt]`:**
- lacks_good: "You've got no {thing} with you." / "You look through your things. No {thing}." / "No {thing} on you."
  (the third odd for a large thing; the kit and coin are small)
- coin_used: "You fish a coin out of your purse." / "You fish out a coin." / "You take a coin from your purse." (the third
  split the readers: human three times, flat once)
- coin_bought: "Pay first, then try that." / "That costs coin. Hand it over first." / "Not without paying. Give the coin
  first." (the first human to both; the second human to one, unsure to the other; the third split, as did "You'd have to
  pay for that first.")

**Tests, written first: tools/sim/own_coin_893_test.py**, each case alone in a fresh game, through ws.on_other as
carried_706 drives it, the live line also through ws.play so the operation replays; every case reads the page:
- the live line, its coin change on an epithet-called person, from "the purse at your belt": f845's question on the
  page, nothing made, the purse unchanged, the step unsettled; then "keep it": one given row, the purse down by five
  silver; the same line again from the kept ruling
- the live line without the change: a coin_bought line (Q45 a), nothing made or moved, the same again from the kept ruling
- the bribe made "open" (dropped): "How much?"; the bribe with a climb: coin_bought, the guard unchanged; "Giving the
  guard some coin" and "slip": handed off
- the toll lighting the shrine, with and without a coin need; an object found because coin: coin_bought, nothing changed
- "I give Bram two silver" with Bram a companion: paid through the give path, one row
- "I give the farmer five silver as a gift and flip a coin": the give step pays once
- the flip, unrolled: the coin_used line; rolled: no coin line, the narrator told the step's words; "my coin" in the
  summary with no where; the hide, the ring, the fountain and her purse: made, as today
- an empty purse: a lacks_good line, nothing made, granted or moved
- a second character, stood beside and not acting: a coin change ruled for them is refused, not paid from the host
- an act taken up from waiting with a coin change: coin_bought, nothing asked
- unchanged: carried_706, refused_thing_839, owned_act_c187, improv_material_c187, own_words_845, one_purse_802 (no
  new site moves coin)

**f893 as built `[run; read: two reviews of the diff]`.** Built as the fifth draft says (tools/sim/own_coin_893_test.py, 74
checks; on the old code 46 of the first 54 failed for the right reasons: coin made on the ground, changes granted unpaid,
no question asked, the lines and lists absent). The three goldens replay with every input, outcome and shown word the
same; only the data hash moved, and they were re-blessed for it. Changed in the build, each to keep an honest line from
being wrongly refused or a coin from being paid twice, within the owner's rulings:
- **The pay words are split.** With the plan's one list, "I toss a coin into the fountain for luck", "I drop a coin into
  the well", "I pass the stalls and flip a coin" and "I offer a coin at the shrine" were refused ("That costs coin. Hand
  it over first."), though the plan keeps coin spent on no one. pay_words (give, hand, pay, tip, bribe) pay someone;
  hand_words (offer, slip, press, pass, toss, drop) hand coin over only to someone the ruling names.
- **A step pays by a pay or hand word used as a verb**: any of them in the step's own words, except one right after a
  determiner or possessive (act.yaml noun_markers, or a name's 's), which is a noun: "flip a coin and catch it on the back
  of my hand" pays no one; "quietly give the laborer five silver", "The player gives ..." and "walk up to her and hand
  her five silver" pay. (A first-word rule, tried between two reviews, missed the last three.) A hand word counts as
  paying (Q45 a) when the ruling uses a person: "I slip the guard a coin" with the guard in the ruling and no coin change
  is refused.
- **The give path reads only its own step's words.** Handed the whole line, a coin with no amount took the amount and
  "as a gift" from another step: "I give the farmer five silver as a gift and toss the farmer a coin" paid twice, the
  purse 1000 to 0.
- **The player's own coin in their own words is first-person only** (act.yaml own_first: my, our, mine): "I snatch your
  gold from the table" is someone else's gold, made as today. The ruling's `where` keeps the second person ("from your
  purse").
- Another's possessive is read from data (act.yaml others_possessives) and any name's 's.
- **Whose purse the give path pays from is passed in, never read.** The plan's "actor is ws.acting" read the scene's
  acting id inside a function that takes a character's id, which acting_character_630 forbids (doc 45, rule 8). The
  scene's four callers of the act pass `giver=self.acting` (scenes/world.py), and the hand-off is made only when the actor
  is that giver; a second character's coin change, ruled for them, is refused. Five tests that stand in for act.act
  (act_595, act_switch_603, sought_ruled_882, step_rulings_885, road_rescue_live_drafts_c210) now pass the new keyword on.
- "A purse of silver" is the purse itself by the game's own head word (objects._head), not silver as the plan said: made
  as today, f894's.
Named and left: "pay close attention and flip a coin" (a pay verb that pays no coin) is refused; "toss a coin and let
Bram call it", Bram in the ruling's uses, is refused as a payment; "slip the guard a coin" with no person in the ruling's
uses and no coin change is the coin used, the narrator told it worked (the refusal rests on the ruling naming the
person, never on reading the words for one, Q44 a); the road option passes the whole line as the step's words;
line_patterns_648 counts the one read of the step's words, declared there.

**A re-check of the fifth draft (2026-12-08) `[read: review; run: its probes, scratch coin/r5]`:** most of the fourth
review's findings are fixed (every coin change counts, the dropped changes, the companion, the pay words, "the purse at
your belt", the purse itself, the reach in data); a dropped coin change still carries its target, and a guard paid
through one gets an honest hand-off (the amount asked, or the bribe rolled). Its smaller findings are corrected above: a
belief beside the payment no longer refuses it, "other content" is said, a companion who is no permanent hire is no
payee, "from your pocket" and "the guard's purse at your belt" are read right, the head word is the game's own. Named
and left: an act taken up from waiting would carry its "continuing" words twice in a refusal; coin_bought's "Pay first"
reads wrong where no one here can be paid (the shrine's toll); with bind_typed_trades on (off today) the hand-off would
skip the market's own check.

**Q45, answered `[owner, 2026-12-08: "Approve as recommended": (a), with the draft and its lines]`.** The live line without a coin change: the step's words pay ("give
the laborer five silver") but the ruling names no one paid. The fifth draft tells the narrator the attempt in the
step's own words, so it would be told "the attempt to give the laborer five silver WORKS" with no coin moved: worse than
the risk Q44 (a) accepted ("the passage may still show her take it").
- (a) Recommended: **a step whose words pay, with the player's coin and no payee in the ruling, is refused**
  ("Pay first, then try that."), and kept, so the same line typed again gives the same answer. The coin is never claimed
  moved; the player gives it by giving it, and the misreading goes to the reading-accuracy work.
- (b) The coin used, the narrator told only that a coin came out of the purse ("take a coin from the purse"), as Q44 (a)
  had it; the passage may still show her take it.
The same rule then decides a rolled act: its subject is the step's own words only when they pay no one.

**Review of the third draft (goals-reviewer, 2026-12-08) `[read: review; run: its probes, each case alone in a fresh
game]`.** One clause, the check after keep(), the purse read by id, the flip now shows a line, the fountain and "her
purse" left the place's: those hold. The payee rule does not:
- **It reads the whole line**, so another step's payment is paid twice: "I give the farmer five silver as a gift and
  flip a coin" took the purse from 1000 to 0.
- **It misses the live line**: no role "laborer" exists in the data, so the laborer was known by an epithet, which the
  list of people here does not hold; "I give her five silver" misses the same way.
- **Every miss becomes "coin used", and what the ruling bought with coin is still granted**: "I slip the guard a bribe"
  (a change: the guard warmer, resting on coin) made the guard warmer, trust 50 to 60, the purse untouched, and the
  narrator was told it worked. This is also true today, with the coin made: the act applies a change that rests on coin
  outside a situation as if words bought it (act.py:612, 690-693).
- **"pouch" made everything in it coin** ("I take my silver ring from my pouch": "you take a coin from your purse").
- Medium: the bribe handed off as the item "a bribe", which the give path does not read as coin ("You aren't carrying
  that."); the fixed coin moment replaced the act's own subject ("I hide my purse in my boot": "you take a coin from your
  purse"; a rolled bribe told as a roll on taking out a coin); bystanders became payees ("...while the guard watches"); a
  hire fell to "coin used"; the act's other content dropped without a word.

**The lines, read `[run: blind reads on two models, settled lines as controls, scratch blind/sheet_f893d..f]`.** The
act's worked frame shown today (told.yaml act_done, f703: "It works: {what}.", "Done, and this is what it comes to:
{what}.", "It works, and this is all it comes to: {what}.") read as machine to both readers, every line, and "It works:
you use copper longsword." was the worst read of the sheet: an older fault, named for you. A plain line in the game's
present voice reads human: "You fish a coin out of your purse." and "You fish out a coin." read human to both;
"You take a coin from your purse." split them (human three times, flat once).

**Q44, the payee, put back to the owner, answered `[owner, 2026-12-08: "Yes, option (a)"]`: the draft above.** Q36 (c) as approved hands the coin to the give path,
which needs the engine to find who the player pays. Three drafts did that by reading the player's words again, and each
review found it wrong in a new way: that reading is the reader's work, not the engine's. Three ways on:
- (a) Recommended: **the ruling names the payee, the engine never reads the words for it.** A change in the ruling that
  rests on coin ("because coin"), on one person here, names who is paid; the step's own summary must hold a pay word.
  Then the give path gets the coin, by its own name or "coin" ("How much?", "What's the 5 silver for?"). A change that
  rests on coin with no such payee is refused, never granted free; the act with nothing bought is the player's coin used,
  with a plain line ("You fish a coin out of your purse."). The live line reaches the give path only if the model put
  the coin under its change on the laborer; otherwise the coin is used, and the passage may still show her taking it.
- (b) Refuse every act that pays a person with the player's coin, with a line saying coin is given by giving it; the
  coin used with no one paid goes on. Simple and safe; the live line is refused, and typed the same again, refused again.
- (c) Keep reading the words, with the third review's fixes (the step's own words, people by their every form,
  pronouns to the partner, the pay word's object only). The surest to reach the live line; the most to go wrong.
Either way the reader's misreading of the live give goes to the reading-accuracy work, which is where it was read
wrong.

### f894 alone: a thing the player holds is named by its code and used, not made again (pseudocode) `[built 2026-12-08; owner's Q40, Q47 (b), Q46 (a), Q48, Q49 (a), Q50]`

**Status: approved by the owner on 2026-12-08 ("Yes approve as recommended"); built and committed the same day (337079f),
behind act.yaml held_codes, shipped off; its live measure waits for the owner's ruling of its cases. Third draft on codes
(2026-12-08), after the owner's Q47 (b), "Codes", and two reviews on codes (two high
findings and seven medium, then one high and four medium, each taken; at the end). Its change rule is split off as f897 (Q46). Written from
survey 2 (scratch f893_survey2.md), a survey of TARGETS, kept rulings and the request (scratch f894/survey_codes.md),
and probes of today's tree (scratch f894/probe894.py, probe894_o.py, and the reviews' probe894_rv.py and
rv4/rv4_probe.py: each line alone in a fresh game, f893 in, c187's switch off, the ruling stubbed). Pillars 1 and 2.
Amended (A1) `[owner, 2026-12-08: "Yes, merge first"]`: main (f481004) is merged into this branch, and the held rows and
held() read what the character holds through c267's holding.reach, the one reader of those stores (below). Three more
(A2 to A4) `[mine: found in checking the build, 2026-12-08; told to the owner]`: a thing is named in its use by its own
name, never its base's ("rawhide jerkin", not "leather armor"); two things used at once are told with held_used_many,
the approved lines with the verb plural ("Your healing draught and rope come in handy."); the CHARACTER
line drops the gear and pack only when TARGETS hold h rows, so a scoped scene with none (c209) keeps them. The build's
goals review (2026-12-08, scratch f894/review_build.md) added A5 to A7 `[mine; told to the owner]`: the held instructions
too are chosen by TARGETS holding an h row, not by the key alone (so c209's scoped scene is asked as today); a trailing
"(rank E)" is dropped from a thing's plain name ("use your guild badge"); the window's case file is
data/replay/held_cases.yaml, outside tools/reading_eval.py's ruling_cases*.yaml, so that tool's corpus and its f627
gate do not grow. Built 2026-12-08, behind the key, shipped off.**

**What goes wrong today `[run: probe894.py]`.** The act's ruling is asked to name a thing it uses as a need, "carried or
not" (act.py SYSTEM). Every line below had a ruling of sense "yes" with that one need and no change, unless marked.

| The line (the need; where it is from) | What the character has | Today |
|---|---|---|
| "I use my healing draught to clean the wound." (healing draught; from your pack) | one in the pack | a second "the healing draught" made on the ground, the narrator told THE WORLD NOW HOLDS it; the pack's untouched |
| "I use two healing draughts on the wound." (two healing draughts; from your pack) | two | "the healing draughts" made |
| "I clean the wound with a flask of healing draught." (a flask of healing draught; from your pack) | one | "the flask of healing draught" made |
| "I pour my healing draught over the wound." (a healing draught; from your pack) | one | made |
| "I clean the wound with healing draught." (healing draught; no where) | one | made |
| "I pry the lid open with my sword." (my sword; at your hip) | a copper longsword worn | "the my sword" made |
| "I pry the lid open with my blade." (my blade; at your side) | the same | "the my blade" made |
| "I hit the post with my sword." (sword; no where) | the same | "the sword" made |
| "I sharpen my sword on the step." (my sword; at your hip) | the same | "the my sword" made |
| "I hold the letter up to the lamp to read the seal." (the letter; from your pack) | key item "Sealed letter to Orenna" | "the letter" made |
| "I mark the door with my chalk." (the stub of chalk; in your hand) | the stub of chalk, in hand | a second stub made on the ground |
| "I raise my brass spyglass and sweep the rooftops with it." (a brass spyglass; from your pack) | the spyglass, in hand | a second made |
| "I throw a pinch of salt over my shoulder." (a pinch of salt; from your pack) | salt in the pack | "the pinch of salt" made |
| "I tie my rope to the post." (rope; from your pack) | rope, a kit good | nothing made; "Your action could not be settled. Nothing was spent or moved." |
| "I wave my torch at the dogs." (torch; in your hand) | a torch, a kit good | the same |
| "I tie my rope to the rail and climb down." (rope; a roll on athletics) | rope | the same, before any die |
| "I tie my rope across the gate to bar it." (rope; the gate barred, a change) | rope | works: "The yard gate is barred now." |
| "I pull the bell rope." (the bell rope; hanging from the belfry) | rope | "the bell rope" made: the place's (Q34), right |
| "I grab the guard's sword." (the guard's sword; at the guard's hip) | a longsword | made: not the player's (Q34) |

**Why `[read]`.** Only the five kit goods (act.yaml carried_goods) are looked for in the pack (act.py `_good_of`,
`kit_held`, f706); every other thing need is made new at the place (ruling.py make_room, through act.py make_needs). A
held kit good is not made, but then nothing carries the act: resolve refuses an act with no change, nothing made and
no moment (act.py:1198, c201) before any die, so a held kit good alone ends "could not be settled" (carried_706 pins this:
"having rope alone cannot move barrels"). c187's switched-off resolver gave such an act a moment, "use <the held
thing>" (owned_act.py:86, "the checked possession establishes only the use of that instrument"), and refuses a held thing
named without "with" or "using" before it (owned_act.py:74).

**The clause.** Behind a key: the act's ruling names a thing the acting character holds by a code, and the engine uses that
thing instead of making a new one; when nothing else carries the act, it stands on that use. Whether an act may change, use up or
give away a held thing is f897's (Q41, Q46), planned after this one.

**The direction `[owner, 2026-12-08: Q47 (b)]`.** Three drafts read the model's free words (a need's `where` and name) to
tell whether a need was the character's own and which of their things it was; each review found new forms of those words
(at the end). Things in hand never had that trouble: they are TARGETS rows with codes, "o2: the stub of chalk (carried by
you)" (targets.py:93-98), and the ruling names them in `uses`. Worn gear, pack items and key items get the same: rows with
codes. The engine knows exactly which thing from the code and reads no `where`, no name and none of the player's words to
decide it. It is a change to the act's request, so all of it ships behind a key in data, switched off, and is measured in
your GPU window with a control (doc 42's rule). Switched off, nothing differs: not the request, not the grammar, and not
what any act does.

**What the code already gives `[read: survey, scratch f894/survey_codes.md; run: the review's probe, scratch
f894/rv4/rv4_probe.py]`:**
- A new code passes the grammar's `uses` (act.py:219, every code) and the contract's check (contracts.py:2053-2058) with no
  other edit.
- No change lands on a new kind of row (changes.yaml lands_on), so the grammar offers no change on an h row (act.py:204-213),
  and one written anyway is dropped by the chain, "does not land on a held" (act.py:598-601), and told as not happening. This
  holds for h rows only: a thing in hand is an object, and a change that lands on objects ("destroyed": "I burn the note to
  ashes") is recorded on it today, and stays so.
- A kept ruling stores each code as its thing's ref, never the code (act.py:360-395), and is reused only while every ref it
  read keeps its state (act.py:405-420): a retype never points a code at another thing, and a thing moved or used up since
  makes the model rule again `[run: the same line twice, answered from the kept ruling with no second call]`.
- A failure that breaks reaches only objects lying here (act.py:1349-1355): a held thing is never broken by an act.
- But a rolled act whose fail breaks looks for the thing that bears the load among objects only (act_object_scope.py:63-66)
  and, finding none, ends "could not be settled" before anything else is checked (act.py:864-867) `[run: "I pry the lid
  open with my sword", h1 in uses, strength, object_breaks]`. f894 handles it (below).
- With the key off there is no h row, the CHARACTER line and SYSTEM are as today, and the request and grammar are identical;
  the goldens' three act rulings have `uses: []`.

```text
Data: act.yaml held_codes: false (the key, a bool checked by act.problems()); held_pack_most: 12 (the request's cap on the
pack, moved from act.py:78 into data, the same number, so the key-off request does not move); held_keys_most: 6 (key items
shown as rows); held_fallback_fail: time_lost (below). changes.yaml kinds gains "held", on which no change lands. told.yaml
held_used. data/replay/held_cases.yaml, the window's cases (put to you first).

engine/targets.py targets_for(ws, actor_id): with the key on, after the o rows, h<i> rows of kind "held", for what the
acting character holds, read by holding.reach(ws, actor_id, ("worn", "pack", "key")) (c267, A1: by their id, never the
scene's one player; f894 reads no store of its own):
    worn:   the "worn" refs in items.SLOTS order (reach gives them in the order they were put on), by each ref's slot:
            "h1 copper longsword (worn: main hand)"
    packed: the "pack" refs with n above 0, the first held_pack_most:
            "h2 healing draught (in your pack)", "h3 rope (in your pack, 2 of them)"
    kept:   the "key" refs, the first held_keys_most: "h4 Sealed letter to Orenna (yours)"
    ref: "<store>:<id>" from the Ref ("worn:<uid>", "pack:<uid>", "key:<id>"); a second of theirs with the same ref (a
        split stack, two loot keys of one name) "<ref>#2", by position (named)
    state: "worn:<slot>", "packed:<quantity>", "key": a thing moved, used up or sold since makes a kept ruling re-ask
    line: the display name first, its place in brackets, so the act's readers of a row's name (act_outcome.private_action,
        act._said: the text before " (") read the name
    tags: none: a held thing enables no strong success (act.py:496), as a need never did (named)
the key off: no h row.

engine/act.py, with the key on:
    request(): THE CHARACTER line gives no "carries ...; in the pack ..." when TARGETS hold h rows (they say it; A4: a
        scoped scene's TARGETS have none, and keep the line); its pack line, key on or off,
        reads held_pack_most for its cap
    SYSTEM, a variant chosen by the key, built at import beside today's (its <KIT> replaced; it passes ruling_eval's check
        that no prompt example names a verdict, f615), two sentences changed:
        uses:  "...the thing to hide behind, the rope to climb, the person spoken to, a thing they wear, carry or keep: by
               its code."
        needs: "A thing they have is never a need: name its code in uses. One of the KIT they do not have, by its own name,
               and the game looks for it; any other small thing ... with where it comes from."
    ruled_key: a mark of the key added to the key a ruling is kept under, only when the key is on, so a ruling kept with the
        key off (its need made) is not reused with it on, and every key built with it off is as today
    with the key off, request(), SYSTEM and ruled_key as today, byte for byte

engine/owned_act.py held(ws, actor_id, T, v) -> used:     (the key on; with it off, nothing)
    for each code of v.ruling.uses, in order, whose row is kind "held", or an object whose ref is the id of one of
    reach(ws, actor_id, ("hand",)) (in the acting character's hands; never read from the row's words) at which no
    change of the ruling is aimed, kept or dropped (v.ruling.changes and v.dropped: "I smash the bottle against the wall"
    aims "broken" at the bottle in hand, and the chain drops it; that act is no use of it):
        the thing: found again by reach(ws, actor_id, (store,)) with the row's id (and its position, for a "#2"), as doc
            72 section 4.2 finds a held ref; gone since: skipped. The Ref's thing is read only (its names), never written
        kept: (the thing's display name, its plain name)
    returns the kept pairs
    no need is ever compared with a held thing's name: if the model names a held thing both by its code and as a need, the
        need is made as today, and the window counts it as made again (Q48); a name test here would take the place's own
        things ("the wall torch", "the bell rope") for the character's

the plain name (A2, A6): its own name as the pack shows it, the article and a trailing "(...)" off, its case kept
    ("copper longsword", "rawhide jerkin", "healing draught", "Sealed letter to Orenna", "guild badge" for "guild badge
    (rank E)"); two things of one plain name are named once

engine/act.py decide, with the key on:
    where load_bearing has looked (act.py:865-867), for a rolled act whose fail breaks, with a held row or a thing in hand in
        its `uses`: when it finds no object to bear the load, or finds one whose state is not "here" (a thing in hand, or
        one already broken, which fail() never breaks: "I pull on the rope" with the rope carried), v.ruling's fail becomes held_fallback_fail
        (time_lost) instead of "could not be settled" or a break that never happens; the kept ruling keeps the model's own
        fail, so a retype reaches the same fallback with no model call
    after f893's coin() and before good_lacking, on v.ok and not put, after keep()/use():
        used = owned_act.held(ws, actor_id, T, v); `used` passed to resolve
engine/act.py resolve, after the other moments (the projection, a private action, an addressed step, a forced talk, a
    body), before f893's coin: a thing used and nothing else carrying the act (no moment, no change, nothing made, no place
    effect, no stand-in power):
        moment = "use your " + the used things' plain names, joined by "and"; the narrator is told "THE GAME HAS DECIDED:
            the attempt to use your copper longsword WORKS. Show only what is established and nothing beyond it. Nothing lasting is
            different. Nothing is gained that was not there."
        not rolled: the player is shown told.say("held_used", turn, thing=<the plain name>) in place of act_done's line;
            two things or more (A3): told.say("held_used_many", ...), thing=<the plain names joined by "and">
        rolled: the roll as today, its subject that moment; a failure costs what any failed act costs
    an act a moment already carries (look closely, a private action, speech) or a change already carries: as today

tools/ruling_eval.py:
    a case may hold `worn` and `key_items` beside `pack`, and say for each held thing whether the line means it (the
        character's) or a thing of the place
    --held on|off sets the key for the run; --seed N begins an input per case (the seed, the case's index, its line), so
        that a run is repeated exactly (today the live runs are unseeded: engine/streams.py:27, 69-74)
    after each live ruling, held() and act._to_make are run on it offline (the live tool runs ask and validate only), and
        the case is counted by what the engine would do: the thing used by its code and nothing of it made; made again (a
        need made whose name is one the case lists, exactly, as that held thing named again; you rule those names with the
        cases, of any kind; any other thing made is the place's, never counted against the key: "the wall torch"); a
        place's thing taken for the character's (its code used where the line means the place's); neither; a live call
        that gave no ruling counted as lost, apart. Each case's row prints the names of the needs the engine would make,
        so you can rule a form the list missed ("your healing draught", "the pommel of my sword")
```

f893 and f894 tell an act carried by nothing else differently, on purpose `[mine]`: a coin used ("I flip a coin") is told
in the step's own words, which claim nothing lasting; a held thing's step often claims an effect the ruling did not record
("pry the lid open"), so the narrator is told only the use (c187's moment, c201).

c187's check and its switch (OWNED_ACT_AUTHORITY, off) are untouched: they read needs and "my X", never a code. f893's
approved text said c187 stays behind its switch "until f894"; with codes, c187's reading of words is what f894 replaces,
so f896 retires it once f895 and f896 give its other cases a home (Q50).

**What it costs `[run: the review's probe]`.** For a level-10 warrior with one worn item, 12 goods and three key items, in a
place with three people, a part and a thing: the request grows from 3026 to 3368 characters (about 85 tokens) with the
CHARACTER line trimmed, the grammar from 9053 to 9980 characters (each change's `about` offers the h codes, harmless). On
the golden's 6.1k-character request that is under a tenth more. The answer's budget (260 tokens) does not move.

**What the player sees, with the key on and the held thing in `uses` by its code `[mine: from the pseudocode, checked
against the review's typed-out probe; the build's test measures each with a stubbed ruling; how often the live model uses
the code is the window's measure]`:**

| The line (the ruling) | Today `[run]` | f894, the key on |
|---|---|---|
| "I use my healing draught to clean the wound." | a second draught made on the ground | used: a held_used line; the narrator told only the use |
| "I pry the lid open with my sword." (a copper longsword worn) | "the my sword" made | used |
| "I pry the lid open with my sword." (rolled on strength; fail object_breaks) | "could not be settled": no object bears the load | rolled, its fail time_lost; success tells only the use |
| "I draw my sword." / "I hold the letter up to the lamp." (a key item) | made | used |
| "I raise my brass spyglass and sweep the rooftops with it." (in hand, its o code) | "could not be settled" | used |
| "I tie my rope to the post." / "I wave my torch at the dogs." (kit) | "could not be settled" | used |
| "I lash the barrels together and haul them up the steps." (the rope coded; nothing else) | "could not be settled" | used: only the use of the rope told; the barrels stay |
| "I tie my rope across the gate to bar it." (the rope coded; the gate barred) | works | works, as today: the change carries it |
| "I pour my healing draught over the wound." / "I sharpen my sword." | made | used: the narrator told only the use; whether it is refused is f897's |
| a ruling with the draught's code and a need "healing draught" | made | used, and the need made as today: counted against the key |
| "I pull on the rope." (the rope in hand bears the load; a failed roll) | told it "gives way and breaks", still carried | its fail time_lost: nothing told broken |
| a rolled act whose fail breaks, an object here bearing the load and a held thing beside it | the object breaks on a failure | as today: the ruling's uses narrow to the bearer before f894 looks (act.py:868), so the held thing is not counted as used |
| "I smash the bottle against the wall." (in hand; "broken" aimed at it and dropped) | "could not be settled" | as today |
| "I light the wall torch with my torch." (the torch coded; a need "the wall torch") | the wall torch made | the torch used, the wall torch made: the place's |
| a ruling that aims a change at an h code ("the sword: sharper") | no code to aim it at | the change dropped, told as not happening |
| "I examine the brass spyglass." (in hand; a look already carries it) | works: "you look closely" | as today |
| "I burn the note to ashes." (in hand; destroyed lands on it) | the note destroyed, recorded | as today |
| the key off, any line | as today | as today |

**Answered `[owner, 2026-12-08: "Yes approve as recommended"]`:** Q46 (a), the ruling marks a held thing spent, given
or altered and f897 refuses it, amending Q41 (b); Q48, the keep bar as written, the cases ruled by the owner before the
window; Q49 (a), nothing more until the window; Q50, c187 retires in f896; the three held_used lines.

**The questions as put (answered above):**
- **Q46, restated: how an act that would change, use up or give away a held thing is refused (f897, after this one).** The
  review's answer `[the review's, scratch f894/review_codes1.md; mine to recommend]`: (a) Recommended: the ruling says so.
  The held kind gets change words of its own in changes.yaml ("spent": used up, poured out, eaten; "given": handed over,
  left tied or dropped somewhere; "altered": sharpened, engraved, broken), offered in the grammar only behind a key, and
  an act whose ruling aims one at a held code is refused with held_kept, the thing kept, until a held thing can be used up
  or changed for real. The engine reads none of the player's words (Q44 a's principle, as Q47 b chose), and the word lists
  of Q41 (b) go away. A miss (the model does not mark it) is a use, told only as a use. The window measures how often the
  model marks it. This amends your Q41 (b). (b) Q41 (b) as approved: the player's words read for a tool word, with the word
  lists; three drafts showed how far those lists reach.
- **Q48. The keep bar for the window `[mine: proposed]`.** Written before anything is measured (doc 42). The cases
  (data/replay/held_cases.yaml: 20 lines where the held thing is the character's, 10 where the thing named is the
  place's) go to you to rule before the window, as f888's corpus did. Three seeds, each run with the key on and off at the
  same seed: kept on when, over the 60 tries where the thing is the character's, the engine uses it by its code and makes
  nothing of it in at least 48, and makes it again (a need made, with or without its code) in at most 6; over the 30 tries where it is the
  place's, its code is taken for the character's in at most 3; and on data/replay/ruling_cases.yaml, at each seed, the key
  adds no more than two false rejections and two false acceptances to the key-off run. Below the bar it stays off and
  comes back to you with the numbers.
- **Q49. Until the window.** The second draught keeps appearing while the key is off. (a) Recommended: nothing more now.
  (b) A narrow net shipped on now (a need whose own name starts with "my" and that answers a held thing by f839's name test
  is used, not made), one more reading of words, the thing Q47 moved away from.
- **Q50. c187's retirement moves from f894 (f893's approved text) to f896.** Recommended yes: c187 reads words, which codes
  replace, and its cases for things not held and for people need f895 and f896 first.
- **The held_used lines** `[run: three blind rounds, two readers each, with settled lines as controls; scratch
  blind/sheet_f894*]`, shown when the act stood on the held thing alone, for anything held: "Your {thing} comes in
  handy." (human in all four reads), "You put your {thing} to work." (three of four), "You turn to your {thing}." (human to
  one reader both times, the other unsure). Read as machine and not offered: "You use your {thing}.", "You put your
  {thing} to use.", "You make use of your {thing}.", "You ready your {thing}.". The refusal lines are f897's (read too:
  "No, you'd rather keep your {thing}.", "You leave your {thing} alone.", "You'd rather not do that to your {thing}.").

**Not in f894 `[mine]`, named:** a thing the model names both by its code and as a need is made as today (no name is
compared; the window counts it); refusing an act that changes, uses up or gives away a held thing (f897); a held thing used is
not used up or moved (the draught stays in the pack: "what an act uses up", its own feature); the purse is no row (f893
reads coin from the needs; a need for the purse itself is made as today, until a purse row once f893's coin can read a
code); a held thing enables no strong success; the pack past held_pack_most and key items past held_keys_most have no
code; a split stack's or a loot key's second ref is by position, so a kept ruling naming it may be asked again; a thing
claimed and not held is f895's; the player's own people and places are f896's; if the model names a held thing only as
a need, it is made as today (the window measures how often).

**What else the key changes, named `[run: the build's review, a probe]`:** an act carried by the held thing's use alone
is a private action (c201), as any act told only its moment is: at a road stop it does not count as getting past the
hazard (scenes/road_actions.py stop_step), and setting off is ruled as getting past it. Today the same line made "the my
sword", and the thing made counted the hazard dealt. A ruling that records a change on the way (the brambles cut) carries
the act and deals with the hazard, key on or off. **Debt, named:** the moment "use your copper longsword" names a person
("your") in the turn's record when rolled; doc 45 rule 7 prefers a record without one. The wording is the approved one;
it moves with multiplayer's record work.

**Data:** act.yaml held_codes, held_pack_most, held_keys_most, held_fallback_fail; changes.yaml kinds; told.yaml held_used, held_used_many;
data/replay/held_cases.yaml (rules and cases: the data hash moves; the goldens' meta and the fight fixtures' headers
are re-stamped; with the key off no request moves, so no golden's input, call or shown word moves).

**Tests, written first: tools/sim/own_things_894_test.py**, each case alone in a fresh game, the key switched on and off
in act.A as f888's tests do in candidates.I, through ws.on_other as carried_706 drives it, reading the page, the narrator's
words, what was made and the pack:
- key off, against hashes frozen from the code before the build (taken now, kept in the test) for a character with worn
  gear, a pack of goods, key items and a thing in hand, in a place with people, a part and a thing (taken on 2026-12-08
  from 607ca14 by scratch f894/freeze894.py, kept in f894/freeze/head_607ca14; at seed 3 no person is present, so the
  test adds one and takes its own hashes from the same code before any f894 line is written): the request, SYSTEM and
  the grammar unchanged; no h row; and every line of the table's key-off row as today, the in-hand lines among them
  ("I examine the brass spyglass", "I burn the note to ashes", "I raise my brass spyglass": as today)
- key on: the rows for worn, packed and key things, by the acting character's id (a second character's are theirs, never
  the host's); refs, states and the caps; the uses grammar holds the h codes and no change variant names one
- key on, a stubbed ruling with the code in `uses`: every row of the table; nothing made; the moment with the plain name
  ("use your brass spyglass", never "your the brass spyglass"; "Sealed letter to Orenna" keeps its capitals); the held_used
  line; the narrator's words; a change aimed at an h code dropped and told as not happening; the code and a need of the
  same name: the need made as today; "I light the wall torch with my torch": the wall torch made; a thing in hand with a
  change aimed at it, kept or dropped: as today
- the rolled act whose fail breaks, with no bearer and with a bearer in hand: rolled with time_lost, a failed roll tells
  the narrator nothing broke, and the kept ruling still holds the model's fail
- kept rulings: the same line typed again, the same answer with no model call; the thing used up or moved between, the
  model asked again; a ruling kept with the key off not reused with it on; an act taken up from waiting
- a relief ruling on the road (c210) that uses a held thing: used, the relief as today
- one held case through ws.play (the act ruling asked outside the operation, which runs again): used, nothing made
- held_used is the approved line; act.yaml's key, caps and fallback fail, and changes.yaml's kind, checked at startup
- tools/ruling_eval.py offline on held_cases.yaml with `model` rulings: the counts come out as the cases say; --seed
  repeats a run exactly
- unchanged, re-run: targets_593, act_ruling_594, think_ab_533 (they pin TARGETS text: key off), carried_706, own_coin_893,
  objects_592, refused_thing_839, owned_act_c187, improv_material_c187, acting_character_630, golden_replay, prepared_470

**How it got here `[read: reviews; run: their probes, scratch f894/]`.** The first three drafts (2026-12-08; saved in scratch
f894/doc77_draft1.md to doc77_draft3.md) read the ruling's free words. Their reviews found, in turn: "from the pack", "from
their pack" and "at the hip" left the draught made again, and "at your feet" made a place's thing the character's; "my
knife" missed a dagger and "my armor" every worn piece; "the pack on the cart" taken for the character's; "their swords
from the rack" claimed; an adjective inside the `where` ("in your right hand") and another's possessive in a name with no
`where` ("the guard's sword"). Q47 put the direction to you, and you chose codes. The first draft on codes was reviewed
the same day: it changed things in hand with the key off (refusing "I examine the brass spyglass", which works today),
missed the rolled act whose fail breaks, made a thing named both by code and as a need, bundled the change rule into the
same feature, and proposed a keep bar the tool could not measure (unseeded, and never running the engine's half). Each is
taken above; the change rule is now f897, and the review's own answer to it is Q46 (a). The second draft on codes was
re-checked the same day: its drop of a need of the same name as a coded thing took the place's own things ("the wall
torch", "the bell rope") for the character's, and missed gear named two ways; so no need is compared with a held thing's
name at all, and the window counts a thing named both ways as made again. A thing in hand that bears the load was still
told it broke; a change aimed at a thing in hand and dropped by the chain was taken for a use; the measure counted the
ruling, not what the engine makes. Each is taken above.

### f897: an act that would use up, give away or change a thing the player holds is refused, and the thing kept; a good used up goes to the use path (pseudocode) `[approved 2026-12-08: fourth draft; owner's Q24, Q34, Q41, Q46 (a), Q54 (a), Q52 (a), Q53, Q55 (a)]`

**Status: approved by the owner on 2026-12-08 ("approve as recommended"); built 2026-12-08 behind act.yaml held_changes, shipped
off, and committed (as built: below the tests). Fourth draft (2026-12-08), after three reviews (scratch f897/review1.md: five must-fix and nine should-fix, then on
the second draft two must-fix and four should-fix in the hand-off, each taken below) and the owner's Q54 (a). Written from
a survey of the code at 337079f (scratch f897/survey.md) and f894's build. Pillars 1 and 2.**

**What goes wrong with f894's key on `[read: f894's table and its test]`.** A thing the character holds is used by its code
and never made again. But an act that would use it up, give it away or change it ("I pour my healing draught over the
wound", "I sharpen my sword", "I tie my rope to the post and leave it") is told only as a use: the act stands, the narrator
is told only that the thing was used, and the draught stays in the pack. Nothing false is claimed, but the act did not
happen as said, and no rule says so. Your Q41 (b) refused such acts by reading the player's words for a tool word; your
Q46 (a) moved the rule into the ruling: the ruling says the thing is spent, given or altered, and the engine acts on that,
reading none of the player's words.

**Why there is no way to say it today `[read: survey 1, 2]`.** No change of changes.yaml lands on kind "held"
(changes.yaml:9 already lists the kind), so the grammar offers none on an h code (act.py:196-218 builds each kind's changes
from lands_on), and a change aimed at one anyway is dropped by the chain (act.py:610) and told as not happening.

**The clause.** Behind a second key, needing f894's: the ruling can mark a thing the acting character holds spent, given
or altered, by its code. A mark is never made by the act. When the ruling holds nothing but "spent" marks on goods of the pack
that the use path takes (food and consumables), the step goes to the use path, as "use my ration" does; any other mark
refuses the act, and the thing is kept.

**The answers it follows.** Q46 (a): the ruling says it, the engine reads no words. Q51 (b), taken from the review and
your Q46 (a)'s own words: any mark settles the act, whatever else the ruling holds; dropping a mark and keeping the rest
granted what the thing paid for, unpaid (a ruling [given on the dagger; the chief won over because of goods] would win the
chief and keep the dagger), the class f893 forbids for coin. Q54 (a) `[owner, 2026-12-08: "Yes, the use path (a)"]`: a good
from the pack marked spent goes to the use path, so eating is never refused (Q34) and a draught poured over a wound heals,
or gets f890's line when it would change nothing. Q24: a refusal spends no minute.

**What the code already gives `[read: survey; review1]`:**
- changes.yaml entries carry only `lands_on` (and `args` for state and access); a word's actor comes from situations.yaml,
  and a word absent there is offered with an optional `who` (act.py:206-213), harmless here.
- Five places read every change of changes.yaml. Three would move the key-off request or contract: the request's CHANGES
  block (act.py:90, printed at :101), the contract's list of change names (context(), act.py:171, checked at
  contracts.py:2064), and the grammar's per-kind variants (act.py:216-218, through targets.lands_on). tools/think_ab.py:271
  builds its own context from every change and would score a key-off ruling naming "spent" valid (think_ab_533 pins its
  scoring). world_improv.py:135 reads them for a data check of its own words (harmless). law.py:322 reads person changes only.
- A change that passes the chain but has no branch in apply() (act.py:1403) is skipped silently, yet counts in r.changes:
  the act would pass as "WORKS" with no effect. So f897 settles marks in decide, before anything is applied or rolled.
- f893 already hands a step to another handler from decide: a payment to the give path (act.py:947-953), and sets
  `_improv_unsettled` only when there is a step and its operation has not stood (act.py:951), so the act's own minutes
  are not charged and a stood line still records the clause it finished (world.py:3970, 3988-3990).
- on_use (scenes/inventory_actions.py:299-320) reads a book or a codex first (it teaches, and passes hours) and refuses a
  good of kind trade or herb with a fixed line ("salt can't be used like that."): only food and consumables are
  used by it `[read: review1, second draft]`. It finds the good by name, the first lot that matches, as a typed "use my
  boar meat" does. Whose the use is, used_on decides (:352-370) `[read]`: a target the line also names is used on them;
  a target the line does not name, or a name with no target, is asked about, never guessed; no target and no name is
  the user's own. It reads a hire as "hire:<id>" and a person here by their id; a companion row's ref is a bare hire id,
  and the chain turns a situation person's code into the situation part's (act.py:601-604), whose row keeps the person
  in `who` `[read: review1, third draft]`.
- decide's refusals call ws.refuse_for and return "": the page shows the told line, the narrator gets a NOT DONE row, and
  the ruling was kept by keep() first (act.py:927-930), so a retype gets the same answer with no model call.

```text
Data: act.yaml held_changes: false (the key; act.problems() requires it false whenever held_codes is false);
held_spent_kinds: [food, consumable] (the goods' kinds a spent mark hands to the use path; checked against goods.yaml).
changes.yaml: three changes that land only on "held", each with an `about` the request prints (N7: data, not a prompt line):
    spent:   {lands_on: [held], about: "used up: eaten, drunk, poured out, burned"}
    given:   {lands_on: [held], about: "handed over, or left somewhere: tied, dropped, thrown"}
    altered: {lands_on: [held], about: "changed: sharpened, engraved, bent, broken, painted"}
    targets.problems(): a change that lands on held lands on nothing else and has an `about`, and a change with an
    `about` lands only on held (so no other word's printed line moves, and apply() never meets a mark)
told.yaml held_kept: "No, you'd rather keep your {thing}.", "You'd sooner keep your {thing}.", "You leave your {thing}
    alone." (blind-read; below)
data/replay/held_cases.yaml: each case gains `marks:` (spent, given, altered or none), ruled by you; 10 lines are added
    whose act spends, gives or alters the thing, at least three for each word, a worn thing and a key item among them.

engine/targets.py:
    held_only(change): its lands_on is exactly ["held"] (the marks are these, read from data: a fourth is a data edit)
    lands_on(change, kind): for kind "held", true only when act.yaml held_codes and held_changes are both on
    offered(T): every change of changes.yaml, those held_only left out unless both keys are on and T holds a row of kind
        "held" (as f894's A4 and A5 choose the CHARACTER line and the instructions: c209's scoped request, with no h row,
        stays as it is)
engine/act.py:
    request(): the CHANGES block lists offered(T), a change with `about` printed "spent: on held (used up: ...)";
        key off, or no h row: byte for byte today's
    context(ws, T): "changes" is offered(T); key off a ruling naming "spent" fails validation as an unknown word does today
    shape(): unchanged; it reads lands_on, so h codes get the three words only with both keys on
    ruled_key: a second mark when held_changes is on, so a ruling kept without marks is not reused with them
    problems(): held_changes a bool, false when held_codes is false
tools/think_ab.py: the change names it scores against read from the recorded request's own CHANGES block, as codes_of
    reads TARGETS (it scores offline, with no game and no TARGETS: S6), so a key-off request never admits "spent"

engine/owned_act.py marks(T, v) -> list of (change, row):    (both keys on; otherwise nothing)
    the changes of v.ruling.changes, kept or dropped by the chain (v.dropped too), whose word is held_only and whose target's
    row is kind "held"; whether or not the code is also in uses

engine/act.py decide, both keys on, right after `if not v.ok: refuse` (act.py:931) and before the deadly-drop warning (M4),
put or not:
    marked = owned_act.marks(T, v)
    if marked:                                                       # any mark settles the act (Q51 b)
        handed = every mark is "spent", on a row of store "pack" whose thing is a good of a kind in held_spent_kinds,
            and the ruling holds nothing else: no other change (kept or dropped by the chain), no check, no need, no place
            effect (B3; a check beside the marks is refused, not rolled, and the bench counts it apart: Q55)
        if handed:                                                   # Q54 (a)
            for each such good, in order, once:
                whom = the first of the mark's `who` and `about` that is a person's: a companion row "hire:" + its ref, a
                    person row its ref, a situation part row its `who`; else ""
                ws.on_use(ActionIntent(kind="use", item=<the good's name>, target=whom, summary=said), said)
            return ""            # the step goes on as any other step: its minutes, its beats, its clause recorded
        ws.refuse_for(actor_id, told.say("held_kept", turn, thing=<the marked things' plain names, once each, by "and">))
        if ws.step is not None and not operation.stood(): ws.step._improv_unsettled = True   # Q24: no minute, as f893
        return ""                # (act.py:951) guards it; a taken-up act has no step
    nothing of the act is made, applied or rolled either way: no needs made, no change, no place effect, no die

tools/ruling_eval.py (M5): --held-changes on|off sets the key for the run (needs --held on); after each live ruling,
    owned_act.marks on it offline; the verdict counts an act the marks refuse as a no, so ruling_cases.yaml's false
    rejections see it; a held case is counted handed (to the use path), kept (refused by a mark), used, made again,
    neither or lost; a case's `marks` is right when the meant code carries a mark (any of the three; spent on a pack good
    must be spent to be handed), wrong when a use-only line's thing is marked, and used up wrongly when that wrong mark is
    a hand-off (the thing really used up); the counts printed per word
```

**What the player sees, with both keys on and the ruling as given `[mine: from the pseudocode; the build's test measures
each with a stubbed ruling; how often the live model marks is the window's measure]`:**

| The line (the ruling) | f894 alone | f897 |
|---|---|---|
| "I eat one of my trail rations." (spent on the ration) | used: a held_used line, the ration kept | the use path: eaten, as "use my trail ration" does, the step's five minutes passing as an improvised step's do |
| "I pour my healing draught over the wound." (spent on the draught), hurt | used, the draught kept | the use path: healed, one draught gone |
| the same, at full health | used | the use path: f890's line, nothing spent |
| "I scatter my salt across the doorway." (spent on the salt, a trade good) | used | refused: held_kept, the salt kept, no minute |
| "I pour my healing draught over Bram's gash." (spent, `about` Bram's row) | used | the use path on Bram: he is healed |
| "I pour my draught over his gash." (spent, `about` Bram's row) | used | the use path asks whose it is for (the line names no one), never guessing |
| "I pour my healing draught over Bram's gash." (spent, no person on the mark) | used | the use path asks whose it is for (a name with no target) |
| "I carefully drip my draught into the cut." (spent; a check on medicine) | used | refused: held_kept (Q55) |
| "I burn my tome of the second circle." (spent on a book) | used | refused: held_kept (the use path would read it) |
| "I gulp my draught and keep climbing." (spent; a check on athletics) | used | refused: held_kept, nothing rolled (B3) |
| "I sharpen my sword on the step." (altered on the sword) | used | refused: "You'd sooner keep your copper longsword.", no minute |
| "I tie my rope to the post and walk off." (given on the rope) | used | refused |
| "I tie my rope across the gate to bar it." (the gate barred; given on the rope) | works: the gate barred | refused (Q51 b): the gate not barred, the rope kept |
| the same, no mark | works | works, as today |
| "I hand the chief my dagger as a token." (given on it; the chief won over) | the chief won over, the dagger kept | refused |
| "I scratch my name into my guild badge." (altered on a key item) | used | refused: "You leave your guild badge alone." |
| "I tie my rope to the rail and climb down." (given on the rope; a deadly drop) | the deadly warning | refused, before any warning (M4) |
| "I use my healing draught to clean the wound." (used, no mark) | used | used, as f894 |
| a retype of a refused line | | refused again, no model call (the ruling kept) |
| held_changes off, held_codes on, any line | as f894 | as f894 |
| both keys off, any line | as today | as today |

**Answered `[owner, 2026-12-08: "approve as recommended"]`:** Q52 (a), two keys (held_changes needs held_codes); Q53,
the keep bar as written, every case's `marks` ruled by the owner first; Q55 (a), a spent mark beside a check refused and
counted apart; the three held_kept lines.

**The questions as put (answered above):**
- **Q52. One key or two.** (a) Recommended: f897 has its own key, held_changes, needing f894's, so the window measures f894
  alone and f894 with f897, and f894 can stay on if the model marks badly. (b) f897 rides on held_codes. `[mine]`
- **Q53. The keep bar for f897's key `[mine: proposed]`.** You rule every case's `marks` first. Three seeds, both keys on
  against held_codes alone at the same seed: kept on when the meant thing is marked in at least 80 in 100 of the tries
  whose line changes it (and a good used up is handed, not refused, in at least 80 in 100 of its own), marked wrongly in at
  most 10 in 100 of the tries whose line only uses it (each such try refuses an honest act), f894's Q48 counts no worse
  than with held_codes alone (the new words may pull codes back into needs), and on data/replay/ruling_cases.yaml no more
  than two false rejections and two false acceptances added per seed, a refusal by marks counted as a no. Below the bar it
  stays off and comes back to you with the numbers. One more count, because a wrong "spent" now uses the thing up ("I
  hold my draught up to the light", marked spent, drinks it): used up wrongly in at most 5 in 100 of the tries whose
  line only uses a food or consumable of the pack (the only things a hand-off can use up).
- **Q55. A spent mark beside a check.** "I carefully drip my draught into the cut", ruled a cost with a medicine check:
  (a) recommended: refused, as any mark with something else beside it, and the bench counts how often a check alone
  causes it, so the window shows the cost; (c) roll the check first, hand off on a success and keep the thing at the
  fail's cost (more machinery, and "gulp my draught and keep climbing" has its climb carried only by that check). A
  typed use is never rolled. `[the review's; mine to recommend]`
- **The held_kept lines** `[run: two blind rounds, two readers each (sonnet and opus), every candidate with two things,
  settled lines and machine-made lines as controls, which every reader placed right; scratch blind/sheet_f897.txt and
  sheet_f897b.txt]`: "No, you'd rather keep your {thing}." (human in 7 of 8 reads), "You'd sooner keep your {thing}."
  (4 of 4), "You leave your {thing} alone." (6 of 8). Read as machine and not offered: "You decide to hang on to your
  {thing}.", "Your {thing} stays as it is.", "You keep your {thing} as it is." (0 of 4 each); split, and not offered: "On
  second thought, you hang on to your {thing}." (4 of 4, then 0 of 4), "You think better of it and keep your {thing}." (4
  of 8), "You'd rather not do that to your {thing}." (it misfits a badge); "Not your {thing}. You keep it." breaks on a
  plural. Two things read "You leave your rope and torch alone."
- **A concern, raised unasked `[read: survey 5; mine]`.** With f897 on, ordinary acts the model marks "given" or "altered"
  are refused: "I sharpen my sword", "I tie my rope to the post", and a line that works today, "I tie my rope across the
  gate to bar it", when the model marks the rope left there. Q41 (b) refused these on purpose until a held thing can be
  given away or changed for real; the window's wrongly-marked count measures the cost. A "given" handed to the give or drop
  path, as Q54 (a) does for "spent", was not recommended: a wrong mark would cost the player the thing (a letter shown,
  marked given, handed over). The torch ("I light my torch") is Q28's, next after f896.

**Not in f897 `[mine]`, named:** a mark on a thing in hand (an o row: its own object changes land on it, as today, and it
is never marked); a good of the pack that is no food and no consumable marked spent (refused: salt, lamp oil, candles,
rope, cloth, herbs, books; and dried fish and wine, which are trade goods that feed nothing in goods.yaml, so eating them
is refused here as the use path refuses it today, a gap in the data against Q34's words, named for you); a held thing
really given away, left or changed; gear or a key item marked spent (refused: the use path is for goods); which handler
the reader chooses (Codex's reading work). **Debt, named (B5):** the use path takes the first lot of the good's name, not
the lot the code named (two lots of boar meat, one bought and one hunted: either may be eaten), as a typed "use my boar
meat" does today; on_use already takes an exact lot when a step hands it one, so it can follow. **Debt, named (S7):** the
refused row's reason is the player's second-person line, and it holds no ref of the thing kept, so a later step of the
same line is not told the draught was kept (f839's earlier() reads the row); f706's and f893's refusals have the same
shape; it moves with multiplayer's record work. A mark lets road_rescue.native_effect_fits pass a part change it would
refuse (S5, road_rescue.py:96-101), harmless only because every mark then settles the act before anything is applied.

**What it costs `[mine: to be measured by the build as f894's was]`.** Both keys on, the request grows by three CHANGES
lines (about 45 tokens); the grammar gains, on each h row, a variant for the three words with its own `about` and `to`
enums.

**Data:** act.yaml held_changes; changes.yaml spent, given, altered with their `about`; told.yaml held_kept;
data/replay/held_cases.yaml's marks and ten lines (the data hash moves; the goldens' meta and the fight fixtures' headers
are re-stamped; key off, no request moves).

**Tests, written first: tools/sim/own_marks_897_test.py**, each case alone in a fresh game, the keys switched in act.A:
- both keys off, and held_codes on with held_changes off: the request, the instructions, the contract's change names and
  the grammar byte for byte the hashes taken from the code before the build (f894's frozen hashes for keys off re-checked,
  new ones taken for held_codes on alone); a ruling naming "spent" fails validation; think_ab's scoring unchanged
- both on: the CHANGES block lists the three with their `about`; the grammar offers them on h codes and on no other kind;
  a scoped c209 ask (no h row) byte for byte as with held_codes alone; ruled_key's second mark
- both on, stubbed rulings: every row of the table, and: the pack, gear and hands unchanged on a refusal; no needs made, no
  die drawn and no "Attempt:" line on a rolled act with a mark; a mark with a moment (a look), a body feat, a need, a place
  effect: refused, nothing of it made; a mark on an h code not in uses; two marks (both named); a worn thing and a key item
  marked; the NOT DONE row; no minute on a refusal; a handed use with the use path's own outcome (eaten, healed, f890's
  line), the step's five minutes, its beats told and its finished clause recorded; a tome and the codex marked spent
  (refused, nothing read); salt and lamp oil marked spent (held_kept, never "can't be used like that"); a draught poured on
  Bram named with his row on the mark (healed), on "his gash" (asked), and with no person on the mark (asked), and on a
  situation's person (her part row's `who` as the target); two lots of one good (the first by name, as typed); a spent mark
  beside a check, a need or another change, kept or dropped (refused); a mark in a road option (returns "", no minute) and
  at a road stop through on_other; a taken-up waiting act (f596) with a spent mark and with a refused mark (no step, nothing
  raised); c210's relief with both keys on (its changes are empty, so no mark); a retype with no model call; a second
  character's things by their id
- act.problems(): held_changes true with held_codes false refused at startup, held_spent_kinds kinds of goods.yaml;
  targets.problems(): a change landing on held and elsewhere, a held word with no `about`, and a change with `about`
  landing elsewhere, each refused; held_kept the approved lines
- tools/ruling_eval.py offline on held cases with `marks` and `model` rulings: handed, kept and the marks counts as the
  cases say; --held-changes needs --held; a refusal by marks counted a no on ruling_cases
- unchanged, re-run: own_things_894 (its frozen hashes; its check that no change lands on held, true with the keys off,
  reworded), targets_593, act_ruling_594, act_grammar_606, carried_706, own_coin_893, owned_act_c187, refused_thing_839,
  change_numbers_625, act_needs_823, contract_ruling_c209, think_ab_533, act_switch_603, the c210 road relief tests,
  prepared_470, owned_state_633, line_patterns_648, said_happened_891, told_661, golden_replay

**f897 as built `[run: its test; read: the build's review, scratch f897/review_build.md]`.** After the build, two changes
in decide's mark step: a handed use marks the step private, so it gets no one past a road hazard (a typed use never
does), and the unsettled flag is set under f893's guard after a hand-off too, so a hand-off the use path refuses spends
no minute (Q24); a handed use the use path carries out costs the step's five minutes, as the table says. The review of
the build then found: a spent mark naming something the use path cannot take (a gate, a plank lying here, a held thing,
a companion it does not read as a hire) healed the player in its place, so such a mark now hands nothing and is
refused with held_kept; and the use path acts for the scene's acting character, not the act's, so a second
character's hand-off would use the host's things. That is named as debt: every caller of decide passes the acting
character today, f893's hand-off to the give path has the same shape, and passing the character's id to on_use and
on_give touches the scenes, a plan of its own. The plan's table named checks on medicine and athletics, which the game
has none of (an unknown check is cleared by the contract, llm/contracts.py:2047-2048); the tests use dexterity and
strength. A hand-off inside a road option returns before the step's minutes and its finished clause, as f893's does.
**For the window:** with the bench's character at full health, most correctly handed spent lines end in the use
path's own refusal: a draught or a bandage changes nothing at full health (f890), and the torch has no use the game
knows, so "I light my torch", rightly marked spent, is refused (Q28's torch is next after f896). The measure prints
the handed cases the use path carried out apart from those it refused.

**How it got here `[read: review1]`.** The first draft (2026-12-08, saved in scratch f897/section.md) dropped a mark and
kept the rest of the act (Q51 a), refused only acts whose changes were all marks, checked marks after the deadly-drop
warning, charged a refusal five minutes, and could not be measured by the tool. The review found each, and that refusing
"spent" refused eating against your Q34; Q54 put that to you, and you chose the use path. The second draft (scratch
f897/section2.md) handed every spent good to the use path: its review found that a tome burned would be read and its
rank taught, that salt, lamp oil and candles would get a parser's line ("salt can't be used like that."), that the rest
of a ruling would be dropped untold, that the minutes flag would skip a stood line's record, that a draught poured on
someone else would ask whose it is, and that think_ab could not take a context with no game. Each is taken above. The
third draft passed the ruling's person row's ref as the use's target; its review found the use path cannot read a
companion's ref or a situation person's code, so the target is now passed in the form the use path reads; and that a
handed use costs the improvised step's five minutes, which the table now says.

### f895 alone: a thing the player says is theirs and does not hold is never made lying at the place (pseudocode) `[fifth draft 2026-12-09; owner's Q34, Q37 (a), Q43 (ii), Q47 (b), Q62 (a)]`

**Status: fifth draft (2026-12-09), approved by the owner the same day ("Approve as recommended": Q57 (a), Q58 (a),
Q59's three lines, Q60's bar, Q61 (a)), and built the same day behind act.yaml own_claims, shipped off (as built at the
end of this section); its live measure waits for the owner's ruling of its cases. After four reviews of its sorting of a claim (the first: seven high findings; the
second: two high; the third: one high, five medium; the fourth, after your Q62 (a): one high; each taken, listed at the
end). Written from a survey of today's tree
(scratch f895/survey.md, after main e2a4c38 was merged in as 93bd968) and the reviews' probes (scratch f895/rv1/ to rv4/).
The sorting is typed out and run on 213 names for three characters, one holding things, one only a sword, one a charm and
odd things in hand (scratch f895/rv5/claimed5.py and out.txt). Not built. Pillars 1 and 2.**

**What goes wrong today `[read: survey; run: the f893 section's probe, "I take the waterskin from my pack"]`.** When an
improvised act needs a thing, the ruling names it as a need, with free words for where it comes from ("from your pack").
Apart from f893's purse test, nothing reads that `where`. Every thing need that is not one of the five kit goods is made
new, lying at the place (act.py make_needs, ruling.py make_room :303-313), and the narrator is told "THE WORLD NOW HOLDS
(made for this, and real from now on; show it)". So a thing the player says is in their pack, and is not, appears on the
ground beside them: "I take the waterskin from my pack" makes a waterskin lying in the square, a healing draught the player
does not have is made for them, and a dagger they never owned lies at their feet. The only claims checked today are the
five kit goods (act.py good_lacking :1056, refused with lacks_good) and coin (f893).

**The clause.** Behind a key: the act's ruling says, by a fixed kind and never by free words, that a thing it needs is
one the player says they have on them. The engine then never makes it lying at the place. If the character holds it
(the ruling named it this way and not by its code), it is used, as f894 uses a held thing. If not, and the game's own
lists name it (one of the kit, a good or raw material by its name, a piece of gear by its name or its family), the act is
refused, as the kit is today. Anything else the game does not track (a stub of chalk, a waterskin, a cloak) is made in the
character's own hands, so their word stands for it (Q43 ii, Q37 a).

**The direction `[mine]`.** Q47 (b) chose codes over reading free words. A thing claimed and not held has no code: it is
not in TARGETS. So the ruling says "the player's own" by one more value of a need's `kind`, a closed list today (feature,
person, thing, way): **own**. The engine then reads the kind and the need's name, and the name only against what the
character holds and the game's own lists. Two rules keep those name tests from refusing honest lines (the first draft's
review found that loose tests refuse "my wool cloak" as wool and a worn "copper longsword" as copper):
- **Held first.** Before any list is read, what the character holds is looked through; a match is a use, never a refusal.
- **Refuse only what the lists name exactly.** When in doubt the thing is made in hand: a stocked thing the tests miss
  ("my knife", "a walking staff") is made in hand, which the window counts, rather than an untracked thing refused.

```text
Data: act.yaml own_claims: false (the key, a bool checked by act.problems(): true only with held_codes, as held_changes is);
own_purse_heads: [purse] and own_pack_heads: [pack, backpack, satchel, knapsack, rucksack] (the purse and the pack, which
every character has); own_gear_words: {blade: blade, armor: armor, armour: armor} (a word that names gear by its base's tag);
each checked by act.problems(). objects.yaml name_measures gains "couple" ("a couple of torches"). lifecycles.yaml: the object lifecycle gains other_starts: [carried] (entities.begin
refuses any other start today, and entities.problems checks it). told.yaml hands_full (Q59). data/replay/held_cases.yaml
gains the cases tagged `from: f895` (a draft, for you to rule: Q60).

llm/contracts.py: a class ActNeed, Need's fields with kind feature, person, thing, way or own, used only by ActRuling; Need
    and the older Ruling (the road's pressing-on ruling, scenes/road_actions.py:778, its grammar Ruling's own schema) are
    untouched. ActRuling's check refuses a need of kind "own" unless the context names it among the kinds offered (the
    context without that entry means today's four), so with the key off a ruling naming "own" fails validation as today.

engine/act.py, with own_claims on and TARGETS holding an h row (the test that picks SYSTEM_HELD, f894 A5):
    context(): the kinds offered, the four and "own"; with the key off, or no h row (c209's scoped scene), not given
    shape(): the need's kind enum read from ActNeed less the kinds not offered: with the key off, today's grammar byte for
        byte (the freeze hashes act.ask's request and grammar and also Ruling.model_json_schema())
    SYSTEM, a variant of SYSTEM_HELD built at import, its needs sentence (its KIT names kept):
        "A thing they have is never a need: name its code in uses. A thing they say they have on them that TARGETS do not
        show is a need of kind "own", by its own name, and the game looks for it (one of the KIT (<KIT>) among them); any
        other small thing (a stick of charcoal, a scrap of cloth) with where it comes from (from the cold hearth)."
        (it passes ruling_eval's f615 check; act.problems() checks the swap)
    ruled_key: "|own" only with the key on
    act.denied (f839): a need of kind "own" is denied as a thing is, so a thing a refused step needed is not made for the
        rest of the line

engine/owned_act.py bare(name): the need's name with a possessive taken off (act.yaml own_possessives, own_first and
    others_possessives: a need of kind "own" is the actor's whatever the word, so "his cloak" is a cloak), an article and a
    count ("my cloak": cloak; "your two healing draughts": healing draughts); everything below reads it, and a refusal's
    {thing} is it, never a stem ("gloves", not "glove"), but for a good, which is named as today (below)
of_word(b): the word the name is of, before any join, a measure not skipped ("barrel of ale": barrel; "door key": key;
    "stub of chalk": stub); head(b): objects._head, a measure skipped ("a pinch of salt": salt)

engine/owned_act.py claimed(ws, actor_id, v) -> (reason, used, carry):     (the key on; with it off: ("", [], []))
    for each need n of v.ruling.needs of kind "own", in order; b = bare(n.name):
    every head and word below is stemmed by the inventory's stem (inventory._stem, as c267's holding.stem: "torches":
    torch), never by objects._words' plural strip ("torche"), the same stem on both sides of each test
    1. held (a use only, never a refusal), over holding.reach(ws, actor_id, ("hand", "worn", "pack", "key")), pack lots with n
       above 0, in two passes:
           a coin claim (ws.coin_word(b), or head(b) a word of payment_nouns): only a thing whose every name word is in b
               ("my half-circle coin" its key item; "a coin" never it, so f893's refusals still fire); no second pass
           pass 1, exact, over all four stores: objects.same_thing(b, its name or its plain name) (f894's: "the letter"
               Sealed letter to Orenna; "my rope" the pack's rope, never "a rope ladder" in hand)
           pass 2, by the head word only: a good of the pack by the goods' own rule in step 6 ("my draught" a healing
               draught; never "my sleeping draught"); any other thing when head(b) is its own head (its trifle word read as a
               measure: "the stub of chalk" is chalk), or ends it (three letters or more: "chain mail", "mail" of
               chainmail), or b written together is it; for gear also its base's head, the family word inside a compound
               id (longsword: sword) and its words of own_gear_words ("my trusty sword" a copper longsword; "my armour" a
               chainmail; never "my sword" a sword belt, whose head is belt; never "my candle stub" the stub of chalk)
           answered: used, (its display name, its plain name)
    2. the purse, by the whole name less filler, never its head alone: a word of own_purse_heads ("my purse"), or a word
           of f893's own_purse (purse, pouch, pocket) with only coin words or "money" beside it ("my coin purse", "my money
           pouch"): used ("purse"); before the coin step, whose test counts "purse" a coin word
           (scenes/inventory_actions.py:520); "my purse strings" is not the purse
    3. the pack, by the whole name less filler: a word of own_pack_heads ("my pack", "my satchel"; never "my pack of
           cards" or "my pack horse"): used ("pack")
    4. coin: ws.coin_word(b) or head(b) a word of payment_nouns: left in the ruling for f893's coin(), which reads a need of
           kind "own" as the player's coin by its kind (mine(), with no `where` read)
    5. the lists, never reading `what`:
           the kit: act._good_of(b) (the kit's own test, f706: "a coil of rope", "a length of rope" are rope)
           a good: head(b) is a good's own head, and then: a good named by one word answers whatever modifies it ("my last
               torch", "a couple of torches", "a pinch of salt"); a good named with its own modifier ("healing draught",
               "lamp oil", "mana tonic", "trail ration") answers only its own words, or its head alone, each with measures,
               forms or filler ("two healing draughts", "my draught", "my oil", "my rations"; never "my sleeping draught",
               "my holy oil", "my hair tonic", "my iron rations", "my bone meal"); not "my wine bottle", "my salt pouch",
               "my cloth bag", "my potion" (their heads are no good's)
           a raw material: its whole name, with measures or filler only ("some iron", "my steel"; "a lump of iron" is none)
           gear: b less filler is a base's name, or is it written together ("chain mail": chainmail); when b names a material
               (materials.yaml: copper, iron, yew), both are compared without it ("my copper longsword", "my iron helm",
               "my iron boots"); or b is one word that is the family word of a weapon base (sword, axe, bow, staff, hammer,
               as kit.weapon_words finds them) or a word of own_gear_words ("blade", "armor", "armour"); never a base tagged
               clothing; a base's id is not its name ("boots" alone is no gear, but "leather boots" is)
           found: reason = told.say("lacks_good", turn, thing=<a good's own name, as good_lacking names it today ("rope",
               "lamp oil"); else b>)
    6. anything else, a thing the game does not track:
           of_word(b) in objects.yaml's heavy words (a barrel, "a barrel of ale", a log, a millstone; read from the name,
               never from `what`): reason = told.say("lacks_good", turn, thing=b)
           else: carry n
    hands: len(objects.carried(store, actor_id)) + len(carry) above objects.yaml carried_most (4):
        reason = told.say("hands_full", turn)
    the first reason found refuses the whole act; nothing is made, used or moved
    returns (reason, used, carry)

engine/act.py decide, with the key on, right after f897's mark step and before the deadly warning (as f897's, so a
    character is never warned of, or killed by, an act the engine refuses); as held(), not on a marker's reading (`put`):
    reason, owned, carry = owned_act.claimed(ws, actor_id, v)
    reason: ws.refuse_for(actor_id, reason); the step unsettled under f893's guard (no minute: Q24, as f897); return ""
            kept with the ruling: the same line typed again gives the same answer with no model call; once the character
            has the thing, the same kept ruling finds it held and uses it
    else:   owned passed on to be added to f894's used (one moment and one held_used line for all, as f894 tells a use); the
            own needs taken out of the ruling, but those in carry and the coin ones left for coin()

engine/objects.py make(..., holder=""): with a holder, the thing begins carried (lifecycles.yaml's other_starts, above),
    owner the holder; it keeps the place in its ref and record, as a taken thing does (object:<place>:<slug>), but no spot,
    no place mark, no trim of the place's things, no "picked up" in its history; its tags read from of_word(b) and head(b)
    only, never from `what` ("door key": none; "a torch": light_source, flammable). With store.contract_pilot its birth
    stays "native" (scenes/contract_physical.py:60 offers Take on it once dropped) and its relation is "hand"
engine/ruling.py make_room, a branch for a need of kind "own" (today it would be dropped): objects.make(..., holder=actor_id);
    a made row whose say says what happened ("<name> came out of <their> things", f891); operation.transfer(actor_id, "in",
    <name>, <the row>) as a pick-up records it; out "<name>: <what> (in your hands)" for THE WORLD NOW HOLDS. No place mark,
    so no read of the scene's one player (ws.add_mark reads self.player.location).

tools/ruling_eval.py: --own on|off (needs --held on). After each live ruling, the engine's own steps run on it offline in
    decide's order: f897's marks, claimed(), coin(), held(), good_lacking and _to_make; a claimed() refusal counts as a no,
    so ruling_cases.yaml's false rejections see it (as f897's marks are counted). A case tagged `from: f895` says
    `claim: refused | carried | used`, counted as the case says; made lying here (the claim written as kind "thing": today's
    fault); refused, carried or used against the case; lost (no ruling). A place case (f894's `held: place`) counts any need
    of kind "own" as the place's thing taken. An own need answering a thing the character holds is counted apart (the code
    missed). The rows print each need's kind and name.
tools/think_ab.py: the kinds a recorded act ruling was offered read from its recorded request (the SYSTEM variant it was
    sent), as f897's CHANGES are, so a key-on ruling of kind "own" is not scored invalid.
```

**What the player sees, with the key on and the claim written as kind "own" `[run: the sorting, rehearsed in
f895/rv3/claimed3.py; mine: the rest, from the pseudocode; the build's test measures each with a stubbed ruling; how often
the live model writes kind "own" is the window's measure]`:**

| The line (the need) | What the character has | Today | f895, the key on |
|---|---|---|---|
| "I mark the door with my chalk." (a stub of chalk; what: "for marking the door") | no chalk | made lying here | made in their hands; the act goes on |
| "I fill my waterskin at the well." | none | made lying here | made in their hands |
| "I wrap my wool cloak around her." | none | made lying here | made in their hands (no wool refused) |
| "I drink my healing draught." | none | made lying here | refused: "You've got no healing draught with you." |
| "I tie a length of rope to the post." (kit) | none | refused (good_lacking) | refused, the same line: "...no rope..." |
| "I drink my draught." / "I fill my lamp with my oil." | none | made lying here | refused: "...no healing draught..." / "...lamp oil..." |
| "I draw my dagger." / "I string my bow." | none | made lying here | refused: "No dagger on you." / "...bow..." |
| "I pull on my boots." / "I draw my knife." / "I drink my potion." | none | made lying here | made in their hands (not the game's names: named) |
| "I lace my leather boots." / "I put on my iron helm." | none | made lying here | refused: "No leather boots on you." / "...iron helm..." |
| "I light my last torch." / "I share a couple of torches." | none | made lying here | refused: "...no torch..." (kit) |
| "I climb with my rope." | rope in the pack, a rope ladder in hand | "could not be settled" | used: the pack's rope |
| "I dig through my pack." / "I check my money pouch." | the pack; the purse | "the my pack" made | used; nothing made |
| "I button my shirt." | plain clothes | made lying here | made in their hands, never refused as a chain shirt |
| "I raise my trusty sword." / "I check my chain mail." | a copper longsword; chainmail | "the my trusty sword" made | used: the longsword; the chainmail |
| "I tie my rope to the post." | rope in the pack; the code missed | "Your action could not be settled." | used: "Your rope comes in handy." |
| "I hold up my letter." / "I show my guild badge." | the key item | made lying here | used |
| "I mark the door with my chalk." again | the stub made in hand last time | a second stub | used: the one in hand |
| "I mark the door with my chalk." | four things already in hand | made lying here | refused: hands_full |
| "I roll my barrel to the door." / "I tap a barrel of ale." | none | made lying here | refused: "You've got no barrel with you." |
| "I hide my purse in my boot." / "...my coin purse..." | a purse, as every character | "the my coin purse" made | used; nothing made |
| "I flip my last coin." | coin in the purse | "the coin" made | f893's: "You fish a coin out of your purse." |
| "I hand the beggar a coin." | the half-circle coin and coin | "the coin" made | f893's, as without the key item |
| "I show the half-circle coin." | its key item | made lying here | used: the key item |
| "I show the guard my guild badge." | no badge | made lying here | Q58 |
| "I pull the bell rope." (kind thing) | rope in the pack | the place's, made here | as today |
| any line, the key off | | as today | as today |

**Answered `[owner, 2026-12-09: "Go on, as recommended"]`:** Q62 (a), the sorting goes on: refusals only from the
game's own names, held things first, every miss made in hand and counted in the window; one more review of the changed
lines before the build. Q57 to Q61 wait for the plan as that review leaves it: the fifth draft above.
**Approved `[owner, 2026-12-09: "Approve as recommended"]`:** the fifth draft; Q57 (a), a need of kind "own" behind
own_claims; Q58 (a), a key item the character lacks is made in their hands as a plain thing; Q59, hands_full's three
lines ("Your hands are full.", "You've got your hands full already.", "You'd need a free hand for that."); Q60, the keep
bar as written; Q61 (a), an own need is compared with what the character holds, a need of kind "thing" keeps f894's
rule.

**Put to the owner:**
- **Q62. Whether to go on with this sorting, after three reviews `[mine: recommendation; run: the rehearsal]`.** Each review
  of the step that sorts a claim found everyday names it got wrong (seven high findings, then two, then one high and five
  medium): the pattern Q47 met reading `where`, now on the need's name against the game's own lists. The fourth draft takes
  every finding, and its rehearsal on 148 names for three characters gives what its table says; what it still gets wrong
  is named under "Not in f895", and each such miss makes a thing in hand rather than refusing an honest claim. A fourth
  review would likely find more names. (a) Recommended: go on with it. Refusals come only from the game's own names,
  held things are looked through first, every miss is made in hand and counted in the window, and the lists grow with the
  game's data, not by hand; one more review of the changed lines before the build, and the build's test runs every
  rehearsed name. (b) The ruling decides: kind "own" only for a small thing the game does not list; for anything else they
  say they have that TARGETS do not show, the model rules the act out (its own "no"); the engine reads no name but the
  kit's. Simpler, and nothing of it is measured yet: the window would be its only test. (c) Smaller: an own need is made in
  the character's hands, never on the ground, and only the kit is refused, as today; no held look-up and no lists. A
  claimed draught or dagger is a plain thing in hand that heals or arms nothing, and the narrator may show it used; this
  amends your Q43 (ii).
- **Q57. How the ruling says a thing is the player's own.** (a) Recommended: a need of kind "own", behind act.yaml
  own_claims (shipped off, needing held_codes on), offered only where TARGETS show the character's things by code; the
  engine checks the name only against what they hold and the game's own lists. (b) Read the need's `where` for the
  player's containers ("from your pack"), as c187 does: Q47's reviews found forms of those words it misses or misreads.
  (c) No new kind: good_lacking refuses every good the character lacks, not only the kit, for a need of kind "thing"
  (Q34's own words: catalogued goods are carried); nothing for the window to measure, but the place's own goods ("wine
  from the jug on the table") are refused, and an untracked thing is still made lying here.
- **Q58. Key items the character lacks.** Q43 (ii) makes in the player's hands only what is "no good, no gear and no key
  item". The game has no list of key items to test a name against `[read: survey 4; review M7]`: a contract's item is
  written when the contract is posted (scenes/guild_actions.py:501, :840), a gift takes whatever name it was given
  (inventory_actions.py:174), a record comes from a save (law_actions.py:196); fixed names are few (the guild badge,
  guild_actions.py:427; Orenna's half-circle coin, data/world/orenna.yaml:7). A key item they hold is found (step 1). (a)
  Recommended: one they lack is any untracked thing, made in their hands as a plain thing. It is no key item: it opens no
  door (KeyItem.opens is read only at scenes/law_actions.py:304), hands in no contract (contracts go by quest id) and is no
  badge to the guild's own checks; the narrator may show it, and a talk may be swayed by it. (b) A data list of key-item
  heads (badge, letter, key, writ, deed, seal, charter, warrant) refused: a word list of the kind Q47 moved away from;
  "my house key" or "a letter I wrote" would be refused. (c) Refuse a name that answers a key item this character once
  had: nothing records them once given away, so this needs a record of its own.
- **Q59. The hands_full lines** (shown when a claimed thing would be made in hands already holding four things)
  `[run: blind reads, scratch blind/sheet_f895.txt and result_f895.txt]`. Six drafts went to two readers (Sonnet and Opus,
  no tools), with settled lines and three machine lines as controls; the machine controls read machine to both. All six
  read human to both. Proposed, the three the second reader was surest of: "Your hands are full.", "You've got your hands
  full already.", "You'd need a free hand for that." ("Your hands are already full." is left out as too close to the first.)
- **Q60. The keep bar for the window `[mine: proposed]`.** Written before anything is measured (doc 42). The f895 cases,
  a draft in held_cases.yaml for you to rule: stocked things the character lacks by the game's names (a draught, a dagger,
  a sword, salt, a length of rope), things the game does not track (chalk, a waterskin, a wool cloak, a shirt, a pipe, a
  hat), held things named without their code (a copper longsword as "my sword", chainmail as "my armor", a key item as
  "the letter", rope), and the names the first review found misread (a cloth bag, a wine bottle, an iron key, a copper
  pot, a chalk "for marking the door"). Three seeds, own_claims on and off, held_codes on in both: kept on when, over the
  claim cases' tries, the engine does what the case says in at least four in five and makes a claimed thing lying here
  in at most one in ten; over f894's place cases a need of kind "own" is written in at most 3 of 30 tries; f894's held
  cases are used by their code no less often than with the key off, within 3; on ruling_cases.yaml, at each seed, the key
  adds no more than two false rejections and two false acceptances. Below the bar it stays off and comes back to you.
- **Q61. f894's rule "no need is ever compared with a held thing's name" does not hold for a need of kind "own"** (step
  1). f894 kept the rule because a name test took the place's things ("the wall torch") for the character's; a need of
  kind "own" is the character's by the ruling's word, so that reason is gone, and without the test a held thing the model
  names this way would be refused or made a second time. (a) Recommended: yes, for kind "own" only; a need of kind "thing"
  keeps f894's rule. (b) No: an own need is never compared with what they hold; a held thing named so is made in hand
  again, and the window counts it.

**Not in f895 `[mine]`, named:** names the game's lists do not hold are made in hand when lacked: "my knife", "my
gloves", "my boots", "my shield", "my potion" and "my healing potion" (a draught by another name, which heals nothing),
"my rapier", "my walking staff", "my spellbook" (a second book beside a worn spell tome); a sword with a word before it the
lists do not know ("my trusty sword", with no sword) is made in hand; "a mail shirt", worn chainmail beside it, is made a
second time (its head word, "shirt", is no word of chainmail); a horse, a boat, a tent or a ladder claimed is made in hand
(a person, animal or place of theirs is f896's); "my sleeping draught", "my holy oil", "my lantern oil" (lamp oil by
another name: kit conjured, as f706's own kit test misses it today), "my iron rations" and "my gold ring" (gold is no
material of the game) are made in hand, while "my silver ring" and "my wooden shield" are refused; "my smelling salts"
and "my bath salts" are refused as salt; "my glasses" uses a brass spyglass and "my rope belt" a sword belt in hand; "my
staves" is made in hand (the stem reads "staf"). Another name for a good ("potion", "lantern oil") could be listed with
the good in goods.yaml later, a content task of its own. "a
wheel of cheese" is refused as heavy (a wheel is). "a bar of silver" is made in hand (its head word, "bar", is no coin
word: A4). A place's thing the
model writes as kind "own" is the character's (the window counts it: "the bell rope", rope in the pack, uses the pack's
rope). f893's own refusals (an empty purse) still come after the deadly warning, as today. A held thing named as own and
used is told only as a use: "I drink my healing draught",
the draught held and named so, is "Your healing draught comes in handy." with nothing drunk, and f897's marks do not reach
it (they land only on codes); the window counts such needs as the code missed. A claimed thing the act uses up ("I eat my
apple") is made in hand and stays there. Gear or goods named other than as the game names them ("my knife", "gloves",
"my shield") are made in hand when lacked. The player's own people and places ("my hireling", "my tent" as a part of the
place, "my room") are f896's, and c187's retirement with them (Q50). A claim written as kind "thing" (the model's miss) is
made lying here as today. A thing in hand counts toward carried_most and cannot be worn ("my cloak" in hand). A coin
claim, with a key item answering "coin" held, uses the key item ("my coin" with the half-circle coin held). Found while
planning, older: a thing made lying here is tagged heavy by words in its `what` ("for marking the door"), so it can never
be picked up (objects.tags_for reads name and what). f897's debt stays: on_use and on_give take no actor id.

**What it costs `[mine: to be measured by the build]`.** With the key on, one sentence of SYSTEM changes and the grammar's
need kind gains one value; with the key off nothing moves. The made-in-hand thing is an object under carried_most; no
store is added.

**Tests, written first: tools/sim/own_claims_895_test.py**, each case alone in a fresh game, the keys switched in act.A,
through ws.on_other as carried_706 drives it, reading the page, the narrator's words, what was made and where it is, the
pack, the hands, the place's things and marks:
- key off: the request, SYSTEM, the grammar and Ruling.model_json_schema() match hashes taken from 93bd968 before any f895
  line is written (scratch f895/freeze); a ruling with a need of kind "own" fails validation as today
- key on, held_codes on: kind "own" offered where TARGETS hold an h row, not in c209's scoped scene; the road's pressing-on
  ruling's grammar unchanged; own_claims on with held_codes off refused at startup
- every row of the table with a stubbed ruling, every name of Q60's list and the 95 names of the rehearsal (scratch
  f895/rv5/names.txt, names4.txt and names6.txt, 213 in all), for its three characters, against the rehearsal's
  rv5/out.txt
- the made thing: carried from its birth, its owner the actor, a made row and the transfer, nothing lying here, the place's
  things and marks unchanged at a place already holding six things and twelve marks, its tags from its name alone
- bare(): "my cloak", "your waterskin", "the character's rope" never "the my cloak" in TARGETS, the narrator's words or
  the inventory; a refusal names "gloves", not "glove"
- a second character: their claims read their hands, pack, gear and key items; the thing made in their hands; the host's
  untouched
- the order: a claim refused before the deadly warning ("I tie my rope to the rail and climb down" with no rope: refused,
  no warning); a refusal spends no minute; with f897's marks on, a marked act settled by the marks first
- kept rulings: the refused line typed again, refused with no model call; the chalk line typed again, the one in hand used;
  the draught line after buying one, used
- f839: a step refused earlier in the line, its own need not made; two own needs, one refused: nothing made
- f893: an own coin need with coin, and with an empty purse; "my half-circle coin" held: used, no coin moved
- tools/ruling_eval.py offline on the f895 cases with `model` rulings: the counts come out as the cases say, a refusal
  counted as a no on ruling_cases; tools/think_ab.py scores a recorded key-on ruling of kind "own" as valid
- unchanged, re-run: carried_706, objects_592, refused_thing_839, own_coin_893, own_things_894, own_marks_897,
  owned_act_c187, improv_material_c187, targets_593, act_ruling_594, think_ab_533, rulings_421, ruling_test,
  act_grammar_606, act_needs_823, contract_ruling_c209, golden_replay, prepared_470, acting_character_630, owned_state_633

**Data:** act.yaml own_claims, own_purse_heads, own_pack_heads, own_gear_words; objects.yaml name_measures (couple);
lifecycles.yaml's object other_starts; told.yaml hands_full; data/replay/held_cases.yaml's f895 cases (the data
hash moves; the goldens' meta and the fight fixtures' headers are re-stamped; with the key off no request moves, so no
golden's input, call or shown word moves). Code: llm/contracts.py, engine/act.py, engine/owned_act.py, engine/objects.py,
engine/ruling.py, tools/ruling_eval.py, tools/think_ab.py: more than two modules, so complex-builder builds it.

**f895 as built `[run; read: the build review, scratch f895/review_build.md]`.** Built as the fifth draft says, behind
act.yaml own_claims, shipped off (tools/sim/own_claims_895_test.py, 214 checks; on the old code 106 failed for the right
reasons and the frozen ones passed; the rehearsal's 209 names, for its three characters, give the rehearsal's answers but
the changes listed below). With the key off the instructions, message, grammar and validation context of a plain and a
scoped ask, with held_codes off, on, and on with held_changes, and the road's Ruling schema, match the freeze taken on
93bd968 before any f895 line (scratch f895/freeze/head_93bd968), and own_things_894's and own_marks_897's frozen hashes pass.
Measured with the key on: the instructions grow by 80 characters (about 20 tokens), the grammar by 14. Changed in the
build, each told to the owner:
- **A1, the transfer without the made row.** The plan passed the made row to operation.transfer; the "made" stand-ins
  (failures.yaml) say the thing lies here, which a thing in hand does not, so the transfer records the thing coming into
  their hands without the row. A lost passage gets no stand-in for it, as for a thing made lying here today.
- **A2, the weapon family words** (sword, axe, bow, staff, hammer) are one constant, character/kit.py FAMILIES, read by
  weapon_words and by the claim step; nothing else changes.
- **A3, the made row's say** is "<name> came out of the player's things", the house style of every say.
- **A4, after the build review:** a thing made in hand keeps the need's own capitals ("the letter from Captain Hale"),
  the name lowercased only to match; tools/ruling_eval.py counts an f895 case as "made lying here" only when a made need
  names the case's claimed thing (f894's `again` field, or any form of it by objects.same_thing: "your waterskin", "a
  battered waterskin"); a rolled act whose fail breaks, with a need of kind "own" and
  nothing here to bear the load, takes f894's fallback (time_lost), so the claim step is reached; the claim step's coin
  test reads the head word only ("my purse strings" is no coin); and "couple" is no longer added to objects.yaml's
  measures, which would have moved every reader's head word with the key off ("the couple by the well"): bare() takes
  "couple of" off, read from act.yaml own_counts.
Named, left: a thing the character dropped and claims again is made a second time in hand (the held step reads hand, worn,
pack and key, never what lies here); a ruling naming one chalk both as theirs and as the place's makes two; the new words
a player sees, put to the owner with the commit: "(in your hands)" after a thing made for them, and "Your purse comes in
handy." / "Your pack comes in handy." (f894's approved lines with a new {thing}).

**The fourth draft's review (goals-reviewer, 2026-12-09, after your Q62 (a)), and what changed `[read: review, scratch
f895/review4.md; run: its probe, rv6/, and the rehearsal again, rv5/claimed5.py on 213 names]`.** Review 3's findings
answered; the rehearsal matched the draft rule for rule:
- **R1 (high):** "a good by its head, whatever modifies it" took another thing of the same head for the stocked good: "my
  sleeping draught" refused as a healing draught (or the held one used), "my holy oil" as lamp oil, "my hair tonic" as mana
  tonic, "my bone meal" as a hearty meal. Now: whatever modifies it only for a good of one word; a good named with its own
  modifier answers its own words or its head alone, and the held step reads a good of the pack by the same rule.
- **Low, taken:** one stem on both sides; the purse and the pack by the whole name ("my pack of cards" is no pack); the
  rest named under "Not in f895".

**The third draft's review (goals-reviewer, 2026-12-09), and what changed `[read: review, scratch f895/review3.md; run:
its probe, rv4/claimed4.py, and the fourth draft's, rv5/claimed5.py]`.** N3 to N7 answered; N1, N2 and N8 in part:
- **H1 (high):** the loose held step took the first held thing sharing any word, things in hand first: "my rope" used a
  rope ladder in hand with rope in the pack; "my sword" used a sword belt; "my candle stub" the stub of chalk. Now: two
  passes, an exact one over every store first, then the head word against each thing's own head only.
- **Medium:** "my last torch" and "a couple of torches" conjured kit (now a good by its head whatever modifies it, the
  heads stemmed by the inventory's stem, and "couple" a measure); "my coin pouch" and "my money pouch" were made in hand
  (now the purse); "my pack" and "my satchel" made a second pack (now a pack step); "my armour" made a second armour (now a
  word of own_gear_words); "my iron helm" and "my iron boots" were conjured (now a material is taken off both names when
  the claim names one; so "my boots" alone stays no gear, the rehearsal's one other change).
- **Low:** the rehearsal's output is now the fourth draft's own (rv5/out.txt); the `put` question answered; a horse, a boat,
  a tent, a ladder and "my spellbook" named.

**The second draft's review (goals-reviewer, 2026-12-09), and what changed `[read: review, scratch f895/review2.md; run:
its probe, rv2/claimed2.py, and the third draft's, rv3/claimed3.py]`.** Every first-round finding was taken; most answered,
five in part:
- **N1 (high):** a purse claim reached the coin step first ("purse" is a coin word) and was made in hand. Now: the purse
  step before the coin step.
- **N2 (high):** the held step was as exact as the refusals, so "my trusty sword", "your father's sword", "my chain mail"
  and "my chalk" (the stub of chalk in hand) made a held thing again. Now: the held step is loose by the head word, as a use
  can be; the exact tests are for refusals only.
- **Medium:** "boots" refused as a base's id (now: a base's name, never its id); the noun tags unlisted (now act.yaml
  own_gear_tags: blade, armor); an object could not begin carried (now lifecycles.yaml other_starts, the place kept, the
  contract page's "native" birth kept); "door key" tagged heavy and "a barrel of ale" made in hand (now of_word); "a coin"
  used Orenna's half-circle coin and lost f893's refusal (now a coin claim answers a held thing only by its whole name); his,
  her and their left on the name (now taken off); "my draught", "my rations" and "my oil" conjured (now a good by its head).
- **Low, taken:** "a lump of iron" is no material (the example changed); the rope's refusal keeps today's words ("no
  rope"); f893's refusals after the warning, named.

**The first draft's review (goals-reviewer, 2026-12-09), and what changed `[read: review, scratch f895/review1.md; run: its
probes, scratch f895/rv1/]`.** The direction held (a closed kind, the engine reading only its own lists, refusals kept).
The step that sorts a claim did not:
- **H1:** is_good's raw-material rule and its forms refused honest claims by an adjective or a container's contents ("my
  wool cloak" as wool, a worn "copper longsword" as copper, "my cloth bag" as cloth, a worn spell tome as "a tome of the
  second circle"). Now: held first, and each list exact by the head word.
- **H2:** key items and things in hand were not looked at first, so a held badge was made again and Orenna's half-circle
  coin went to the coin path. Now: one held step over hand, worn, pack and key, before coin and the lists.
- **H3:** "heavy" was read from the need's `what` ("for marking the door"), refusing the chalk and the waterskin. Now: from
  the name alone, and the made thing's tags too.
- **H4:** the possessive stayed: "the my cloak" in hand. Now: bare() takes it off before anything reads the name.
- **H5:** everyday clothes were gear ("my shirt" as a chain shirt, "my clothes" refused to a character in plain clothes),
  and "my armor" missed chainmail. Now: gear by its whole name or id, a weapon's family word or a noun tag, never
  clothing.
- **H6:** "a length of rope" was a trifle made in hand, the kit conjured. Now: the kit's own test first.
- **H7:** Need.kind is shared with the road's older Ruling: widening it moves that grammar with the key off. Now: ActNeed,
  used only by ActRuling, and the freeze hashes Ruling's schema too.
- **Medium:** make then take trimmed the place's things and marks and read the scene's one player (now: made carried from
  birth, no place touched); f839 and make_room did not reach kind "own" (now said); the refusal came after the deadly
  warning (now before it, with f897's); the reversal of f894's rule is put to you (Q61); a held thing named own escapes
  f897's marks (named); the refusal used a stem (now bare()); Q58's facts corrected; the bench counts a refusal as a no,
  runs coin() and good_lacking, and think_ab reads the kinds offered.
- **Low, taken:** the purse by its own word only (not "pocket" or "pouch"); the KIT names kept in the sentence; no minute
  for a refusal (Q24); the re-runs added; Q57's option (c).

### The player's own people, animals and places, and c187's retirement (f896, f898, f899): the direction `[survey 2026-12-09; put to the owner]`

**Status: a direction, not a plan (2026-12-09).** Written from a survey of the tree at c96d949 (scratch f896/survey.md)
and its probe, one fresh game per line with a stubbed ruling (scratch f896/probe/). The approved split's fourth feature,
"f896: the player's own people and places (a hire, a companion, a camp, a room) are found, never made new or refused
while they are there", holds three clauses; with c187's retirement (Q50) four things. Nothing is planned in full yet.

**What goes wrong today `[run: the probe; read: survey]`:**

| The line (the need the ruling names) | What the character has | Today |
|---|---|---|
| "I send my hireling to fetch water" (a person, "my hireling") | no hire; or a hire, Bram Voss, with them | a stranger is made, a wanderer called "the my hireling", beside the real hire |
| "I send Bram Voss to fetch water" (Bram by name; or his code, c1, in `uses`) | Bram with them | Bram found, nothing made, then "Your action could not be settled." |
| "I whistle for my wolf" (a person, "my wolf") | the summoner's starting wolf, Fang | a wanderer "the my wolf" made; Fang never found (no row shows him) |
| "I pitch my tent" (a feature, "my tent") | none | a part of the place "the my tent" made |
| "I go back to my room" (a feature, "my room") | a room rented here; or none | a part "the my room" made either way |
| "I sit by my campfire" (a feature) | a standing camp here; or none | a part "the my campfire" made either way |
| any of these as kind "own" (f895's key on) | | made in the hands as a thing: "the hireling", "the wolf", "the room (in your hands)" |

**Why `[read: survey]`.** TARGETS shows the character's hires (c rows, targets.py:82-86) and nothing else of theirs: no
animal companion (Character.companions, the summon's bound summon), no mount, no rented room (PlayerState.room and
room_until), no standing camp (field["camp"]), no home. So the ruling can name none of these by a code, and names them as
needs, which the engine makes new (ruling.py make_room: a person need becomes a wanderer, a feature need a part of the
place). An act carried by a hire's code alone has no moment and is refused (act.py:1321). f895's claim step has no
person, animal or place in its lists, so with its key on such a claim is made in hand. c187 (engine/owned_act.py check
and engine/improv_material.py, both behind switches that ship off) covers things only, never people or places: f894 and
f895 now give its cases a home.

**The split, proposed `[mine]`.** One clause each, each planned in full, reviewed and approved on its own:
1. **f896: what is the character's and here is shown by a code.** Behind a key, TARGETS gains a row for each animal
   companion with them, their mount, the room they rent here, their camp standing here and their home when at it (read by
   the character's id, never the scene's one player: the scene's has_room and camp_active read self.player); no change
   lands on these rows, as none lands on a held thing. An act carried by one of their own rows alone (a hire's too) is no
   longer "could not be settled": how it is told is f896's question (a hire is moved only by their own story, act.py:648,
   and your Q45 (a) refused telling a payment as done when nothing moved, so a hire may be handed to talk instead).
2. **f898: a person, animal or place the player says is theirs, and TARGETS do not show, is never made new.** The ruling
   says so by kind, as f895's "own" says it for a thing (two more kinds behind the key, a person or animal of theirs and a
   place of theirs); the engine uses one of their rows the name answers, or refuses: no stranger is made, no part of the
   place, nothing in hand. No list of names is needed: nothing of this kind is ever made.
3. **f899: c187 retires** (your Q50): its two modules' checks, their switches, their two tests and the names listing them
   go; the two helpers act_outcome.py reads with no switch (improv_material._body_motion, _body_words) move into it first.
   It covers things only, and f894 and f895 now cover them.
Order: f896, then f898 (it reads f896's rows), then f899 (independent; last so nothing that reads its helpers moves
before).

**Q63, put to the owner.** (a) Recommended: the split as above, each planned in full and put to you on its own, f896
first. (b) One feature for all three clauses (your rule is one clause per feature). (c) Another order: f899 first, as the
smallest.

**Answered `[owner, 2026-12-09: "Yes, as recommended"]`:** Q63 (a), the split: f896, then f898, then f899, each planned
in full and put to the owner on its own.

### f896 alone: what is the character's and here is shown by a code, and an act that uses it stands (pseudocode) `[third draft 2026-12-09; owner's Q47 (b), Q63 (a)]`

**Status: third draft (2026-12-09), approved by the owner the same day ("Approve as recommended": Q64 (a), Q65 (a), Q66
(a), Q67's bar), and built the same day behind act.yaml own_rows, shipped off (as built at the end of this section; the
key stays off until Q65's feature); after two reviews (the first: five high findings, six medium; the second: one high, three medium; each
taken, listed at the end), from the survey (scratch f896/survey.md), its probe and the reviews' probes
(scratch f896/rv1/, rv2/). Nothing built. Pillars 1 and 2.**

**The clause.** Behind a key: TARGETS shows, by a code, each animal of the acting character's with them, the mount they
ride where a horse can stand, the room they rent here, their camp standing here and their home when they are at it; a
ruling names them by that code and nothing of them is made new; an act that uses only them stands, the narrator told the
step's own words and that nothing lasting is different. Whether such an act sends one of them away, ends it, parts with
it or changes it for good is the next feature's (Q65), as f897 followed f894: the key is not switched on before it.

**What the code already gives `[read: survey; run: the review's probes]`:**
- TARGETS' rows are built for one character by their id (targets.py:67-127); a code in `uses` passes the grammar and the
  contract with no other edit (act.py:184-191), as f894's h rows did.
- A change on a companion is dropped, "moved by their own story, never by a ruling" (act.py:648); a kind on which no change
  lands gets no change variant in the grammar, as f894's "held"; two kinds added to changes.yaml with no change on them move
  no request, grammar or validation context with the key off, only the data hash (the review's probe1 C).
- Where each thing is kept, per character: Character.companions (core/models.py:226-248, :313), Character.bound_summon and
  bound_broken (:273-274), PlayerState.mount, the mount chosen for journeys, which stays set indoors and underground
  (scenes/mount_actions.py:36-41; engine/mounts.py:54-62), PlayerState.room and room_until (storage/campaign.py:93-94),
  field["camp"] ({loc, pos, until}: pos is the delve's [floor, chamber] where it was made, or None outside a delve,
  scenes/field_actions.py:391-410), PlayerState.homes (:112). The scene's own tests read the scene's one player (has_room,
  scenes/world.py:6459; camp_active, field_actions.py:395), so f896 reads the records by the character's id.
- An act whose ruling uses only a hire's code (c1) is refused today: "Your action could not be settled." (act.py:1321).
  f893's coin used is the precedent for an act that stands on nothing lasting: the step's own words go to the narrator only
  (world_improv.what_of, act.py:1318-1320), never to the page (the page line is a fixed told line).

```text
Data: act.yaml own_rows: false (the key, a bool checked by act.problems()); own_mount_places: [<the place types a horse
can stand at, drawn from every place the game makes: data/world's places (27 types), the road stop (type "road", made at
runtime, engine/roads.py:221), the places a search discovers (data/rules/explore.yaml: ford, grove, overlook and the
rest), a dungeon's own place and a home (engine/property.py); the build lists them all and the owner rules which are in>],
act.problems() (run at startup by engine/data_check.py) checking that every type named is one some maker makes: the types
of data/world's places and of explore.yaml's discoveries, read from that data, and the types the engine makes itself (the
road stop's, the dungeon's, the home's), read from the constants of the modules that make them; changes.yaml kinds gains "animal" and "own_place", on which no change lands; data/replay/held_cases.yaml
gains cases tagged `from: f896` (a draft for the owner to rule: Q67).

engine/targets.py targets_for(ws, actor_id), with own_rows on, right after the c rows (before the f rows), every record read by
the character's id (state = ws.player_of(actor_id)), never the scene's one player:
    a<i> rows, kind "animal":
        (each line leads with the thing's own name and puts every other word in brackets, as c201's private moments read
        a row's name up to its bracket, act_outcome.py:27-32)
        each of state.character.companions that is active and stationed here (presence.companions_here(state), c177's own
            test), its creature by the bestiary's name, left out when the name already holds it: "a1 Fang (your wolf)";
            "a1 Giant Wolf Spider (your animal companion)"
                                                                  ref "companion:<actor>/<id>" (the game's own, quarry.py:25-26), state "here"
        the bound summon, when state.character.bound_summon is set and not bound_broken, its ability found in
            character.actives and named by its summon_name or name (engine/summons.py:286): "a2 <that name> (your bound
            summon)"                                               ref "summon:<ability id>", state "bound"
        the mount they ride (state.mount, one of state.mounts), only at a place whose type is in own_mount_places and not
            in a delve, by its own name (a mount has no name of its own: "a gentle palfrey"; the phantom steed is "your
            phantom steed", field_actions.py:1270): "a3 the gentle palfrey (the mount you ride)"
                                                                  ref "mount:<id>", state "ridden"
    y<i> rows, kind "own_place":
        the room they rent, when state.room is this place and state.room_until is ahead: "y1 your rented room"
                                                                  ref "room:<place>", state "until:<room_until>"
        their camp, when field["camp"] has loc this place, until ahead, and pos equal to the character's own delve
            position ([floor, chamber] from state.delve, or None when not delving), what camp_active compares, without
            calling it: "y2 your camp (standing)"                ref "camp:<place>", state "until:<until>"
        their home, when this place is a home of theirs in state.homes and not ruined: "y3 your home"
                                                                  ref "home:<place>", state "home"
    the key off: no a or y row; TARGETS, the request, the grammar and ruled_key as today, byte for byte

engine/act.py, with the key on:
    ruled_key: "|own_rows" added, so a ruling kept without the rows is not reused with them
    decide: where load_bearing has looked (act.py:941-951), an a or y row in the ruling's uses counts as the character's
        own, as f894's h rows and things in hand do, so a rolled act whose fail breaks takes held_fallback_fail (time_lost)
        instead of "could not be settled"
    resolve, after f894's held use and f893's coin: an act carried by own rows alone stands when every code of its uses is
        an a or y row, no change of the ruling is aimed at one of them, kept or dropped (as f894's held() leaves out a thing
        a change is aimed at: a change dropped on a row of theirs leaves the act as today, refused and told as not
        happening, as on a companion), and nothing else carries it (no moment, no change, nothing made, no place effect, no
        stand-in, no held use, no coin):
            moment = world_improv.what_of(the step's own words), for the narrator only, "Nothing lasting is different."
            not rolled: no line of its own on the page; the narrator's passage tells it (Q66)
            rolled: the roll as today, its subject those words
            the step marked private (c201: a use of what is theirs gets no one past a road hazard, as f894's held use; that
                private mark is what may have the hazard ruled again, c201's, unchanged)
    an act that uses only a hire (c1), or a hire beside an own row: as today, "could not be settled" (Q65)
```

**What the player sees, with the key on and the ruling naming the row's code `[run: today, the survey's and the
review's probes; mine: f896, from the pseudocode; the build's test measures each with a stubbed ruling]`:**

| The line | What the character has | Today | f896, the key on |
|---|---|---|---|
| "I whistle for my wolf." | Fang, the starting wolf, here | a stranger "the my wolf" made | stands; the narrator shows it; nothing made |
| "I scratch Fang behind the ears." | the same | a stranger made, or "could not be settled" | stands |
| "I pat my horse's neck." | a mount ridden, on the road | a stranger "the my horse" made | stands |
| "I pat my horse's neck." | a mount ridden, in an inn | a stranger made | no row here: as today until f898 (refused there) |
| "I stand on my horse's saddle to reach the ledge." (rolled, a breaking fail) | a mount ridden, on the road | a stranger made | rolled; a failure costs time, nothing told broken |
| "I sit by my campfire." | a camp standing here | a part "the my campfire" made | stands, through c201's own moment "sit", as today for any sit (the camp row is offered to the ruling) |
| "I lie down in my room." | a room rented here | goes to rest | as today (rest) |
| "I send Fang ahead to scout the trail." | Fang here | a stranger made, or "could not be settled" | stands, told only as the attempt; Fang stays with them: the next feature's (Q65) |
| "I break camp." / "I give up my room." / "I lock up my house." | a camp here; a room here; at home | a part made, or "could not be settled" | the same: the next feature's (Q65) |
| "I send Bram to fetch water." | Bram, a hire, here (c1) | "could not be settled" | as today (Q65) |
| "I set my wolf on the thief." (the wolf and the thief in uses, no change) | Fang and a thief here | "could not be settled" | as today: not own rows alone |
| "I whistle for my wolf." | no wolf | a stranger made | as today (f898's) |
| any line, the key off | | as today | as today |

**Put to the owner:**
- **Q64. Where the mount they ride is with them.** The game keeps no place for a mount: state.mount is the one chosen for
  journeys and stays set in an inn, a shop, a temple, underground and in a delve. (a) Recommended: shown only at a place
  whose type is in act.yaml own_mount_places (the wilds, the roads, a town's open ground; the build lists them for you to
  rule) and not in a delve; elsewhere it has no row, and "my horse" there is f898's. (b) Shown wherever they are: "I pat
  my horse" stands in the inn's common room and the narrator shows the horse there. (c) Never shown: "my horse" is f898's
  everywhere, so a rider patting their horse on the road would be refused by f898.
- **Q65. An act that would send away, end, part with or change for good what is theirs, and an act on a hire.** As
  drafted, "I send Fang ahead to scout", "I break camp", "I give up my room", "I leave my horse at the stable" and "I lock
  up my house" stand and are told as tried while the game keeps each (the grammar offers no change on these rows, so "I
  lock up my house" stands as "nothing lasting is different"): the camp shelters the next sleep (scenes/world.py:648), Fang's gifts still apply
  (scenes/passive_hooks.py:34-36), the mount still shortens the next journey (:221-222), the room serves the night. Your
  rule for a companion on an errand is that they do leave (GOALS.md, review Q19), and the engine has paths for part of the
  class: an errand (engine/crossings.py send_companion), a release (the reader's release kind, scenes/arc_actions.py:915),
  riding none (engine/mounts.py ride, which only puts them on foot; there is no stabling path). An order to a hire (c1) is
  the same shape. (a) Recommended: a feature of its own
  after f898, as f897 followed f894: the ruling marks such an act (f897's pattern, a word landing on these rows alone), and
  a marked act goes to the engine's own path where there is one (the errand, the release, riding none) or is refused, the
  thing kept; an order to a hire goes to the talk path, whose model call is asked outside the act's operation as
  forced_talk's is (scenes/world.py:5666-5680; engine/asked.py); own_rows is not switched on before it. (b) In f896 now:
  the same, making f896 two clauses. (c) Leave it: told as tried, named.
- **Q66. The page line.** Two blind readers (Sonnet and Opus, settled lines as controls) read six drafts of a line built on
  the step's words `[run: scratch blind/sheet_f896.txt, result_f896.txt]`: only the bare "You whistle for your wolf." read
  human; every framed one ("..., and that is that", "So you ...", "You go ahead and ...") read machine, the repeated frame
  being the tell. And the step's words cannot be put on the page as they come ("You whistle for my wolf.", "You Whistling
  for the wolf." `[run: the review's probe1 A]`). (a) Recommended: no line of its own; the narrator's passage tells the act,
  and the step's words go to the narrator only, as f893's coin used. (b) A fixed line naming the row, as f894's held_used
  ("Your wolf comes in handy."), to be blind-read. With (a), this is the one unrolled act that shows no line of its own
  before the passage: your choice.
- **Q67. The keep bar for the window `[mine: proposed]`.** Written before anything is measured (doc 42). The f896 cases (a
  draft, for you to rule: about ten lines naming the character's animal, mount, camp or home with it here, and five where
  the thing named is the place's: "the stable's horse", "the inn's room", "a stranger's dog"), three seeds, own_rows on and
  off: kept on when, over the first, the ruling names the row's code and nothing of it is made in at least four in five
  tries and it is made new in at most one in ten; over the place's, a row of theirs is used for the place's thing in at
  most 3 of 15 tries; and on ruling_cases.yaml, run with a wolf at the character's side and a mount ridden in both arms
  (so that the rows are in every request with the key on), at each seed, no more than two false rejections and two false
  acceptances added, as f894's and f895's bars keep. Both arms with held_codes and own_claims as shipped (off). tools/ruling_eval.py gains --own-rows and case fields
  that set up a companion animal, a ridden mount, a room, a camp and a home, and counts as described.

**Approved `[owner, 2026-12-09: "Approve as recommended"]`:** the third draft; Q64 (a), the ridden mount shown only at
the place types of own_mount_places, which the owner rules when the build lists them; Q65 (a), an act that would send away,
end, part with or change for good what is theirs, and an order to a hire, are a feature of their own after f898, own_rows
not switched on before it; Q66 (a), no page line of its own; Q67, the keep bar as written.

**Not in f896 `[mine]`, named:** an act that sends away, ends or parts with what is theirs, and an order to a hire (Q65);
a person, animal or place they say is theirs and that has no row here is f898's (made new as today until then); c187's
retirement is f899's; a mount owned and not ridden has no row; a room rented at another inn has no row here; a ruling
naming a row and also a need for the same thing (Fang by a1 and a need "my wolf") makes a stranger beside him, counted in
the window as the code missed; a change aimed at a row of theirs is dropped and told as not happening, as on a companion, and an act that would
change one for good with no change written ("I lock up my house") is Q65's; a use of a row of theirs at a road hazard is private (c201), which may have the hazard ruled again (c201's, unchanged);
a room owed by Sing for Your Supper (free_room_day) has no row; a home's
place is one per town (home_<town>), shared by every owner there: the row reads ownership by the character's id, the
shared place is doc 45's (rule 1); the bound summon's row has no stats of its own.

**Tests, written first: tools/sim/own_rows_896_test.py**, each case alone in a fresh game, the key switched in act.A,
through ws.on_other as own_claims_895_test drives it:
- key off: the request, SYSTEM, the grammar, the validation context and ruled_key of a plain and a scoped ask (held_codes
  off and on, own_claims on), the TARGETS rows, and the outcome of a c1-only act, match hashes taken from HEAD before any
  f896 line, with Fang, a ridden mount, a room, a camp and a home in the game; no a or y row
- key on: each row by the acting character's id, its ref and state; no row for a fallen or stationed-away animal, a broken
  bound summon, a mount owned and not ridden, a mount ridden in an inn or a delve, a room run out or rented elsewhere, a
  camp struck, elsewhere, or in another chamber of the delve; a second character's own animals and room theirs, never the
  host's; a camp outside a delve shown (pos None)
- every row of the table with a stubbed ruling naming the code: nothing made; own rows alone: the narrator's words, no page
  line, the step private (the sit row shows c201's own line, as today; the rest row asks no ruling); a rolled one with a
  breaking fail: time lost; a hire alone, a hire beside a row, a row beside a person here: as today; a change aimed at a
  row and dropped: as today, refused and told as not happening
- own_mount_places: every type named is made by some maker (a road stop, a discovered place, a dungeon's place among them);
  a mount ridden on the road has its row
- a change aimed at an a or y row dropped and told as not happening; the grammar offers none on them
- kept rulings: the same line again, the same answer with no model call; the wolf fallen between, asked again
- tools/ruling_eval.py offline on the f896 cases with `model` rulings: the counts come out as the cases say
- unchanged, re-run: targets_593, act_ruling_594, act_595, think_ab_533, physical_presence_c177, person_need_c100,
  own_things_894, own_claims_895, own_marks_897, own_coin_893 (the moments' order), carried_706, refused_thing_839, a road
  stop's test (c201's private act), golden_replay, prepared_470, acting_character_630, owned_state_633

**Data:** act.yaml own_rows, own_mount_places; changes.yaml kinds; held_cases.yaml's f896 cases (the data hash moves; the
goldens' meta and the fight fixtures' headers are re-stamped; with the key off no request moves).

**f896 as built `[run; read: the build review, scratch f896/review_build.md]`.** Built as the third draft says, behind
act.yaml own_rows, shipped off (tools/sim/own_rows_896_test.py, 248 checks; on the old code 56 of the first 231 failed for
the right reasons and every key-off check passed). With the key off the instructions, message, grammar, validation context,
TARGETS and ruled_key of a plain and a scoped ask, with held_codes off, on and on with held_changes, in a game with Fang, a
ridden mount, a rented room and a standing camp, and Ruling's schema, match the freeze taken on c96d949 before any f896 line
(scratch f896/freeze/head_c96d949), and so do a c1-only act and a game at the character's home (the builder's second freeze);
every request of ruling_eval's bench (ruling_cases.yaml's 50, held_cases.yaml's 63 shared) is unchanged. Measured with the
key on, for that game: the message grows by 115 characters (four TARGETS lines), the grammar by 144, the validation context
by 24. Changed in the build, each told to the owner:
- **A1, the makers' place types** are named constants (engine/roads.py STOP_TYPE, engine/dungeons.py ENTRANCE_TYPE,
  engine/property.py HOME_TYPE), read by the startup check of own_mount_places; nothing else changes.
- **A2, after the build review:** the bound summon's row names the summon as the game shows it everywhere else ("Stone
  Warden (your bound summon)"), not the spell; a list of places of an open type that are caves or halls, act.yaml
  own_mount_not_at (the Tidepool Caves, the Leviathan Trench, the Heartroot Sanctum, the Tempest Throne), where the ridden
  mount has no row, checked at startup against data/world's places; an act carried by own rows alone stands only when the
  chain dropped nothing (a change dropped on someone else, "I set my wolf on the guard", is refused as today, never told as
  working); tools/ruling_eval.py counts a need made new under any form of the case's names ("your grey wolf") and, apart,
  an act that names a row but is refused as today (beside another use, or a change dropped); two cases of a row beside a
  person here ("I let the cook scratch my wolf's ears.", "I show my wolf to the innkeeper.", at the Tilted Plough, the one
  bench place with people), refused as today and counted apart.
Named, left: engine/summons.py:286 and :293 name a bound summon by its spell outside a fight (older, its own feature); f894's
held use stands beside a change dropped elsewhere; an act with a row of theirs and a person beside it and no change ("I let
the guard stroke my horse's nose") is refused as today; an id of own_mount_not_at whose type is already left out is accepted
without a word. The place list (own_mount_places, own_mount_not_at) is the build's draft for the owner to rule, with the
places read and left as open (Dunmarrow, the First Hall, the Thunder Spires and others).

**The second draft's review (goals-reviewer, 2026-12-09), and what changed `[read: review, scratch f896/review2.md; run:
its probe, rv2/]`.** H1 to H5 answered:
- **N1 (high):** own_mount_places drawn from data/world's place types alone would leave out the road (type "road", made at
  runtime), the discovered places and a dungeon's place, so no mount on the road. Now drawn from every place maker, checked
  at startup, ruled by you.
- **Medium:** a change dropped on a row of theirs let the act stand told as working (now: a row a change is aimed at, kept
  or dropped, is no use, as f894's held()); "I lock up my house" stood as nothing lasting (now in Q65's class, "or change
  for good", as f897's "altered"); Q67's control measured nothing (now dropped, and the arms said).
- **Low, taken:** no stabling path (Q65's wording); the road hazard's second ruling is c201's private mark; the test's
  page-line rows; the row lines lead with the thing's own name (the palfrey, "your rented room"), the creature by the
  bestiary's name, the game's own companion ref, after the c rows; a room owed by Sing for Your Supper named; the re-runs
  added; Q66 (a) names that the act would show no line of its own.

**The first draft's review (goals-reviewer, 2026-12-09), and what changed `[read: review, scratch f896/review1.md; run: its
probes, rv1/]`.** The direction held (rows read by the character's id, no change on them, the key-off promise keepable):
- **H1:** an act that sends away, ends or parts with what is theirs stood and was told as done while the game keeps it (the
  camp, Fang's gifts, the mount, the room). Now put to you with the hire's case as Q65; the key is not switched on before
  it is settled.
- **H2:** the page line put the step's words in a frame ("You whistle for my wolf.", "You Whistling for the wolf."). Now
  the words go to the narrator only (Q66).
- **H3:** a rolled act on own rows whose fail breaks was refused before resolve. Now the rows count as theirs there, as
  f894's do.
- **H4:** the camp's "here" test was glossed wrong (pos is the delve's [floor, chamber] or None). Now said.
- **H5:** the ridden mount would show in an inn or a delve. Now only at the place types of own_mount_places (Q64).
- **Medium, taken:** Q65's talk option rests on a precedent outside the operation (forced_talk, engine/asked.py); two
  table rows reach other paths (rest; c201's "sit") and say so; "own rows alone" means every code of the uses an a or y
  row; a row and a need for one thing, named; Q67 says what ruling_eval must set up; the freeze hashes the rows, ruled_key
  and a c1-only act.

## The live window of 2026-12-08: f881, f884, f886 and f888 measured `[run: the owner's card; evidence folder 2026-12-08_reader_keys_window, outside git]`

The owner gave a GPU window on 2026-12-08. Each arm is one live run of the whole reading corpus (343 cases) on the bench's
own seed, from a clean copy of this branch at 337079f, every key named on the command line; each took about four and a
half minutes. The bars are the ones each section above set (doc 39's: the cases the key is for gain beyond the noise
floor, and no kind falls by more than two cases).

| Arm | Right | Against the off runs |
|---|---|---|
| off, twice | 250 and 251 of 336 | the noise floor: 3 cases flip |
| f881 (the ways out shown) | 263 of 336 | +15, -2; all 8 way-out cases gained |
| f881 and f884 (the exit shortcut aside) | 266 of 340 | the 4 lines the shortcut took today all read right; the 6 it and the hire's late row took still right, read by the reader; +1, -2 against f881 alone, on cases that wobble |
| f886 (a forage's seek), twice | 254 and 253 of 336 | forage +3, -1 both times (moss, dry wood, wild garlic gained; "forage a while" now seeks "herbs"); other kinds within the bar |
| f888 (put away) | 253 of 336 | put_away 0 of 8 to 7 of 8; buy -3 (renting a room read as a "room" ware with no inn), release -2 (a talk step added), talk -2, hand_over -1, accept_quest -1 |
| f881, f884 and f886 together | 265 of 340 | +17, -6; ways out +8, -1; forage +3, -1; one case with no usable reading |

**Result:** f881, f884 and f886 pass their bars, alone and together. f888 does not: buy falls by three, all three the
same misreading of renting a room, so it stays off and comes back with these numbers (Q56).

**Q56, put to the owner `[mine to recommend]`.** (a) Recommended: switch f881, f884 and f886 on by default (interpret.yaml
ways_out_shown, exit_shortcut_aside, forage_seek_told), re-bless the goldens that record the reader's request as each
section says (never re-recorded to pass), and leave f888's put_away_read off until its effect on renting a room is
understood. (b) Leave all four off. What it does not measure: the game's whole turn after a reading, the 3060, and timing.

## New evidence from a live play (2026-12-06), for the owner to rank `[read: open_road_misreads_2026-12-06.md, untracked in the claude/trial-62 worktree, passed on by the parent session with the owner's yes]`

A Codex tester played the trial branch at b69da3c with the live model, before any fix here. Four faults are the
engine's, not the reader's (the reader's misreadings in that log belong to the reading work):

| Fault | What the player saw | Of what kind | Where it fits |
|---|---|---|---|
| A lit torch gives no light | "light my torch and enter floor one of the Deep Lair": the narration has the torch flare; six floors then say "pitch black ... you carry no light (-20)" | the use handler applies no effect (as c248 R01-k016) | fault 6 (narrator facts from what changed) and the use handler |
| The audit's merge dropped a requested step | the same line: the delve was dropped by `audit_fix` | the audit merge, which fault 3 kept "for now" | new evidence against the audit merge; Codex can measure it alone with narrated_talk and move_to_present |
| A coin that never moves | "I give the laborer five silver to pay a wheelwright": read as talk and other; the page says she accepts the five silver; the purse is the same before and after | an act's ruling names coin in hand with no purse move (pillar 1: prose and state disagree) | new, of fault 6's kind (facts the state does not back) |
| A refused act becomes an attack | in a fight, "try to tame the saber-toothed tiger": "You have no gift for binding wild creatures. You attack instead." | a refusal substitutes another act | new, of fault 2's kind (a swap for what the player tried) |

One more, not the engine's alone: an unrelated next line ("go to the guild house") was joined to a pending refused
purchase and ran it (51 copper paid for rations the player did not want, the narration saying loaves for thirty). That
touches the question rule (f833's let-go) and the Sell-fix session's deal card: put to the owner, not built here.

`narrated_talk` helped once in this log (it removed a talk to a companion the reader invented on "I use Pathfinder's
Sight to find a way round the salt slump"). f887 does not remove it: the owner kept it for its own measure.
