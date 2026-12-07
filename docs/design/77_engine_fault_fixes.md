# 77. Fixing the engine faults the correct-input test found (c248)

**Status (2026-12-06): f880 committed. f881 built switched off and committed; its live measure waits for the owner's
window. f882 (fault 2, the safe half) approved, fourth draft, with Q9 and Q10 answered; being built.** Written 2026-12-06 on claude/engine-faults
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

**Status: fourth draft, approved by the owner 2026-12-06 ("Approve f882"; Q9 "Keep the roll"; Q10 "Keep it"), after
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

scenes/world.py on_search, the step that sends a growing good to forage:
    if self.forage_knows(intent.seek): self.on_forage(intent, text); return     # (f882) was plant_sought alone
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
search keeps the cue; "look for <a named person>" stays f404; "search for silverleaf" and "search for garlic" forage.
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
