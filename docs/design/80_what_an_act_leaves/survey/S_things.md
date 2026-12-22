# Survey: physical results (objects, parts of places, placement, holds, custody)

Area `things`. Checkout `/home/user/dnd_ai` at HEAD `51223b4` (f921, 2026-12-21), a shallow clone of the main line.
Read-only: nothing in the repository was edited, created or committed. `git status --short` was empty before and
after every run.

**Marks used.**
- `[code]` read at this checkout; file and line given.
- `[run]` shown by a probe run at this checkout (section 5). The probe supplies each ruling through the test
  stand-in and forces every roll to succeed, as `docs/design/72_engine_plan/ACTS_TODAY.md` did on 2026-12-03. It
  shows what the engine does with a good ruling. It does not show what Gemma would rule.
- `[doc]` said by a document, with file and line. Where a document and the code disagree, section 15 says so.
- `[owner]` the owner's words or a dated decision, with where it is recorded.
- `[not measured]` nobody has measured it; I say so instead of guessing.

**The three words of the brief.** UNINTENDED INPUT: a typed line asking for something the engine has no
purpose-built handler, catalog kind or data row for. HONOR: the game understands it, rules on it like a dungeon
master, and commits real engine state; prose and state agree. REMEMBER: what was done persists as engine state
with mechanical force, across turns, scenes, characters, the narrator's briefs and a save and load, inside
stores that have caps.

---

## 1. The ground truth in one page

1. **A physical UNINTENDED INPUT has one road in shipped play.** The reader gives the step the kind `other`;
   `on_other` hands it to `act.act` (`scenes/world.py:7339-7356`); one model call returns an `ActRuling`
   (`engine/act.py:288-320`, contract `llm/contracts.py:1988-2066`); the engine checks it and writes through
   `act.apply` (`engine/act.py:1331-1374`).
2. **That road can write a short closed set of physical results.** A part's state from a list of ten words
   (`data/rules/features.yaml:108-118`). A loose thing made broken, mended, found, destroyed, hidden or moved to
   a part (`data/rules/changes.yaml:36-45`, `engine/act.py:1351-1367`). Through `needs`, a new part or a new
   loose thing, and a new person (`engine/ruling.py:276-313`). On a failed roll, the thing relied on broken
   (`engine/act.py:1316-1323`). Nothing else: no relation between two things, no change to a pack item, to
   coin, to worn gear, no free-text fact.
3. **Only four of the ten part states bind any later action.** `blocked`, `barred`, `flooded` and `collapsed`
   have `shuts: true`; `open_now` then refuses a walk to that one part (`engine/features.py:250-270`,
   `scenes/part_actions.py:765-771`), a companion's post at it (`scenes/party_actions.py:1024-1027`) and a
   closing-in on a quarry there (`scenes/encounter_watch.py:227-229`), and a fight there is tagged `narrow`
   (`engine/battlefield_builder.py:127-128`). `lit`, `dark`, `fouled` and `marked` are read by no rule; they
   are words in the narrator's and the ruling's list of parts (`engine/features.py:520-528`). I searched for
   each word as a string in `engine/`, `scenes/` and `services/` and found no reader; the survey behind doc 72
   found the same (`docs/design/72_engine_plan/PATHS_PARTS.md`, "Findings of absence").
4. **A change to a loose thing lands only when the typed line matches a verb pattern** (trial feature c201,
   which runs for every player): `engine/act.py:602-603`, `engine/act_object_scope.py:48-58`,
   `data/rules/act.yaml:37-61`. "I put the oar on the door" passes. "I slide my staff through the handles"
   does not, and the whole act ends "Your action could not be settled. Nothing was spent or moved."
   (`data/rules/act.yaml:24`) `[run: bar_full]`.
5. **A ruling that names no representable change is refused the same way,** unless a second word grammar
   recognises the line as a gesture, a look or a sound (`engine/act.py:1157-1168`,
   `engine/act_outcome.py:7-76`, `data/rules/act.yaml:27-34`). "I carve my initials into the table" and "I tie a
   rope across the alley" both end "Your action could not be settled" `[run: carve, rope]`.
6. **The staff through the door handles, today.** With the one ruling the grammar lets through (the doors
   barred, nothing said of the staff), the doors are barred for good, for every character, across a save and
   load; the staff is still in the hand; nothing links the two; carrying the staff to another town changes
   nothing; the cellar behind the doors can still be walked to; one `opened` change undoes it
   `[run: bar]`. The truthful ruling (staff moved to the doors, doors barred on that) is refused whole
   `[run: bar_full]`.
7. **Things do not last.** A loose thing nobody owns drops out of every list 30 days after it was last
   touched (`engine/objects.py:202-210`), and its row is deleted the next time a thing is made or set down at
   that place, as is the oldest beyond 12 (`data/rules/objects.yaml:18-20`, `engine/objects.py:306-318`). Setting a
   thing down makes it nobody's (`engine/objects.py:266`). Pack items left on the ground go after 3 days
   (`data/rules/inventory.yaml:5`, `engine/inventory.py:740-744`).
8. **`hidden` is a state with a writer and no reader.** A thing an act hides gets no code in any later
   ruling's list, is not found by pick-up, and cannot be the target of `found` `[run: hide, hide2]`. It sits
   unreachable until the fade deletes it.
9. **Most places have no parts at all.** Of 191 authored places one has authored parts and none has a door
   that opens (counted from `data/world/places.yaml`). Towns and buildings grow none
   (`engine/features.py:68-73`). A door, a table, a floorboard exist only if a ruling makes them.
10. **"Holds and freeing holds" (trial 62, c210) is one case in code:** a traveller's need at a road stop,
    kept as a dict in the acting player's own road record, removed by a ruled and rolled attempt behind a
    relief check. Its switch `condition_needs` ships `false` (`data/rules/road.yaml:10`). There is no general
    store of holds, no weight menu and no trigger table in the code.
11. **The designed answer to the staff case is paper and a scratch copy.** Doc 72 sections 8 and 9 (stage 4a
    and 4b) specify positions, causes that end when their thing is taken, and two-sided doors. None of it is in
    the tree: there is no `engine/placing.py`, and `engine/holding.py` has no `sustain`, `released`, `gets_to`
    or `position`.
12. **Several files in this area's scope are not what their names suggest** (section 8): `engine/holding.py`
    is the item resolver and mover, `data/rules/triggers.yaml` is passive-skill triggers, `data/rules/doors.yaml`
    is how a situation is met, `engine/ground.py` is the fight pane, `engine/reach.py` is props for dialogue
    frames, `engine/owned.py` is the register of module state.

---

## 2. How a thing in the world is represented

There are seven unlike records. Nothing converts between most of them.

| Record | Shape and id | Saved where | Cap | Who reads it later | Survives a load | Binds a later action? |
|---|---|---|---|---|---|---|
| **Part of a place** | `Entity` kind `feature`, ref `feature:<place>:<slug>`; `data`: `kind`, `what`, `depth`, `links`, `origin`, `made`, `holds` (what it holds: none, lair, cache, clue, hazard, resource), `now` (states with an end minute), optionally `operable` (`engine/features.py:1-11, 303-336`) | `entities` table (`storage/campaign.py:229-237, 531-540`) | 9 per place, 3 grown an hour, 2 named by one passage (`data/rules/features.yaml:91-96`) | the walk (`part_actions.py:765`), the search where the character stands, the narrator's and the ruling's list (`features.py:513-529`, `targets.py:86-92`), a fight's ground (`battlefield_builder.py:124-131`) | yes | only the four `shuts` states, and only a walk to that part |
| **Loose thing** ("object") | `Entity` kind `object`, ref `object:<place>:<slug>[:n]`; states here, carried, hidden, broken, destroyed, gone (`data/rules/lifecycles.yaml:75-83`); `data`: `what`, `tags`, `made_by`, `part`, `touched`, `mark`, `instance` (`engine/objects.py:99-123`) | `entities` table | 12 unowned per place; 4 carried per character; unowned ones fade after 30 days untouched (`objects.yaml:18-20`) | the ruling's list (`targets.py:93-98`), pick-up (`inventory_actions.py:745-776`), the narrator's "LYING ON THE GROUND HERE" (`objects.py:157-179`, `world_prompts.py:226`) | yes, until it fades or is trimmed | `heavy` refuses a pick-up (`objects.py:241`); `cover` at a part gives a fight cover (`battlefield_builder.py:129`). No other tag is read by name |
| **Pack item** | `Item` with `uid` in `Character.inventory`, `equipment`, `PlayerState.stash` (`core/models.py:185-206, 299-300`; `storage/campaign.py:95`) | the player's row | 20 pack slots, 40 box slots (`inventory.yaml:3-4`) | every native item rule | yes | yes, natively (equip, use, sell, give) |
| **Ground item** | `{"item": Item dump, "minute": n}` in `PlaceState.ground` (`storage/campaign.py:72`) | `places` table | no count cap; gone after 3 days (`inventory.py:740-749`) | pick-up, the narrator's ground list | yes, for 3 days | no position, no owner |
| **Key item** | `KeyItem` in `Character.key_items` (`core/models.py:214-223`) | the player's row | none found | locks, quest hand-ins | yes | a key opens its lock |
| **Hidden story object and lock** | dicts in `PlaceState.hidden`, `NPC.hidden`, `PlaceState.locks` (`campaign.py:76-77`, `npc/models.py:145`, `engine/locks.py:22-29`) | `places` / `npcs` tables | one made-up object per person or place (`scenes/law_actions.py:259-289`) | theft only | yes | a lock refuses the taking until opened |
| **What a person was given** | `NPC.possessions: list[Item]` with `possession_givers` (`npc/models.py:147-149`) | `npcs` table | the pack's slot count (`custody_give.py:131`) | asking it back (`custody_return.py`) | yes | the person may return it |

Beside these, words only:
- `PlaceState.marks`: at most 12 strings per place (`scenes/world.py:4490-4495`). The narrator is handed them
  under "LASTING MARKS ON THIS PLACE (still there; mention them when they'd be noticed)"
  (`scenes/world_prompts.py:224-225`). No rule reads a mark.
- `Place.visible`: the authored description lines of a place (`world/loader.py`, field `visible`). The bar, the
  tables, the candles of an inn exist only as these words until a ruling makes a thing of one.

**Facts about identity** `[code]`.
- Setting a loose thing down clears its owner: `e.owner, e.place = "", place` (`engine/objects.py:266`). There
  is no "mine, though it lies here".
- A loose thing whose name is one of the game's goods stops existing when picked up and a catalog good is put in
  the pack (`scenes/inventory_actions.py:757-763`). After that no ruling can name it: pack items get no code in
  the ruling's list (`engine/targets.py:66-123` builds people, parts, loose things, roads and situations only)
  `[run: rope, "targets that name a rope: []"]`.
- A thing a ruling makes lies on the ground, never in the hand, and where it came from is written only in the
  turn's row, not on the thing (`engine/ruling.py:303-312`).
- A thing's tags come from word lists matched against its name (`objects.py:80-83`, `objects.yaml:7-16`). A
  thing named "the table" is `heavy` and `cover` because those words are on the lists `[run: carve]`.
- `Entity.tags` is declared as "a condition and the minute it ends" (`core/models.py:337`). I found no reader
  and no writer of it on a registry entity (searched `\.tags\b` on entity variables in `engine/`, `scenes/`,
  `storage/`, `npc/`, `services/`; the hits are battlefield edges). Doc 70 section 3.9 says the same
  (`docs/design/70_engine_map.md:354-355`).

---

## 3. What relations between things can be stored

| Relation | Stored? | Where | Ships on? | Mechanical force |
|---|---|---|---|---|
| thing **in** a place | yes | `Entity.place`; `PlaceState.ground` | yes | lists and pick-up |
| thing **carried by** a character | yes | `Entity.owner` with state `carried`; pack; worn slot | yes | native |
| thing **at** a part of a place | partly | `Entity.data["part"]`, written by a ruling's `moved` (`act.py:1355-1360`) and when a ruling makes a thing (`ruling.py:307-309`) | yes | read only by the fight's cover test (`battlefield_builder.py:129`). Pick-up ignores it and does not clear it `[run: put]`. The narrator's list does not say where a thing lies `[run: put, lying_unmarked]` |
| part **linked to** part, and depth | yes | `data["links"]`, `data["depth"]` | yes | which part "deeper" leads to (`part_actions.py:825-850`). A shut part does not stop the way to the parts behind it `[run: bar]` |
| part **shut** (blocked, barred, flooded, collapsed) | yes, as a bare state | `data["now"][state] = until` (`features.py:230-235`) | yes | a walk to that part is refused |
| part **open or closed as a panel** | only for an `operable` part | `data["operable"]` (`features.py:244-247`) | no authored place has one; seeded only in a contract-pilot campaign (`features.py:342-353`) | opening needs a permit that only the switched-off `registered_opening` path gives (`features.py:216-223`, `config.py:18`) |
| thing **beside, against, under, behind, atop, near** an anchor, with a posture | words only | `data["placement"] = {actor, anchor, label, relation, posture}` (`engine/markers.py:204`) | no: `marker_relations: false` (`objects.yaml:21`) | none. It changes how the thing is described |
| thing **on a fixed support, on a moving surface, pinched in a gap, on the floor beneath** | yes | `data["physical_item"] = {relation, support, support_incarnation, revision}` (`engine/physical_placement.py:101-105, 270-273`) | no: `DND_PHYSICAL_PLACEMENT` and `DND_ACTION_CONTRACT_PILOT` are off (`config.py:2, 5`) | yes, two laws: a pinched thing falls when the closure opens; a thing on the moving face travels with it (`physical_placement.py:29-35, 281-301`). 32 subjects at most (`physical_placement.yaml:2`) |
| folio **sealed with** wax and hair; rope **held until** a named person boards | yes, one authored fixture each | `engine/folio_seal.py`, `engine/ferry_order.py` | no: `DND_DECLARATION_READING` is empty (`config.py:6`) | yes, each by its own typed rule |
| a road support's **capacity**, a cart's **cargo** | yes, one enrolled site | `engine/shared_support.py` | no: `DND_SHARED_CONSEQUENCES` off (`config.py:7`) | yes |
| a person **under** a need (the hold of trial 62) | yes | `PlayerState.road["aid"]["condition"]` (`engine/road_rescue.py:16-22`) | no: `condition_needs: false` (`road.yaml:10`) | the road's settlement |

**Relations that cannot be stored at all in shipped play.** Each was checked against the closed lists above and,
where marked, by a run.

- **Through**: a staff through two handles. No field, no change word `[run: bar, bar_full]`.
- **Held shut by a thing**: `barred` carries no reference to what bars it. `data["now"]` is `{state: until}`
  and nothing else `[run: bar, "what the doors keep"]`.
- **Tied to, strung across, hung from, attached to**: no change word lands on a rope or a lantern, and a pack
  rope has no code `[run: rope]`.
- **Under, behind, inside (hidden where)**: `hidden_here` sets the state `hidden` and stores no place inside
  the place; the ruling's `label` is "for the telling only" (`llm/contracts.py:1967`) and is not saved
  `[run: hide2]`.
- **Inside a container**: the `container` tag exists; no loose thing has contents.
- **On top of, leaning against** (shipped): only as `data["part"]`, which means "at this part" and nothing more.
- **A thing's own setting**: a candle lit or snuffed, a chest open or shut, a lid, a wick. A loose thing has no
  state but here, carried, hidden, broken.
- **Marked, carved, painted, written on a thing**: `marked` lands on a part only, and stores no words
  `[run: carve]`.
- **Whose it is while it lies somewhere**: the owner field is the carrier.
- **Who put it there** (shipped): not stored on the thing.
- **A trigger**: "when the door opens, the thimble falls" exists only as the two hard-coded laws of the
  switched-off placement pilot.
- **A part gone**: the lifecycle allows `gone` and `changed` for a part (`lifecycles.yaml:14-22`); no code
  writes either (the only lifecycle writes on a part are `begin` and the move to `explored`,
  `features.py:318, 328`, `part_actions.py:786`).

---

## 4. The path of an unintended physical input today

Shipped configuration, no trial switch set. One typed line, for example "I slide my staff through the handles
of the double doors."

| # | Step | Where | What happens |
|---|---|---|---|
| 1 | Before the reader | `scenes/world.py:3738-3749` | `placement_play.prepare` is asked on every line. It returns at once unless the campaign holds the pilot's registry entity (`scenes/placement_play.py:102-105`), which only `DND_PHYSICAL_PLACEMENT` creates (`world.py:1171-1173`) |
| 2 | The reader | `world.py:3805` (`self.interpret(text)`) | One model call gives steps. A line that fits no kind is `other`, with a `summary` and an optional `mark` (`llm/contracts.py:470-496`; the prompt asks for `mark` when the act "leaves a lasting physical change in the place", `scenes/world_prompts.py:53-55`) |
| 3 | The step runs | `world.py:3984`, `4129`, `7339-7356` | `on_other` sends it to `act.act(ws, actor, summary or text, text)` |
| 4 | The targets | `engine/targets.py:66-123` | A coded list for this character: people `p1`, companions `c1`, parts `f1` (known and in sight), loose things lying whole or broken and things in hand `o1`, roads `r1`, situations `s1.2`. No pack item, no worn gear, no hidden thing, no scenery |
| 5 | The ruling | `engine/act.py:288-320`, grammar built per scene in `shape` (`act.py:166-258`) | One call, task `act_ruling`, asked outside the transaction (`data/rules/budget.yaml` `asked_outside`), estimated at 260 answer tokens. It returns sense, `uses`, `needs` (at most two), `changes` (at most eight, each on a code, each word allowed only on its kind), stakes, fail, `works` |
| 6 | The reuse rule | `act.py:405-448`, `act.yaml:8-10` | A ruling is kept per character (64, 60 days) and reused for the same words at the same place when the things it read are unchanged |
| 7 | The engine's check | `act.validate` and `_chain`, `act.py:467-677` | Capabilities, the body's limits, then each change in order. A change to a loose thing must match a verb pattern of `act.yaml:37-61` against the player's own words (`act.py:602-603`). `moved` needs the thing lying here, not in hand (`act.py:628-629`) |
| 8 | Nothing to show for it | `act.py:857-860`, `1167-1168`, `1240-1241` | If no change stood, nothing was made and the line is not a recognised gesture, `act_outcome.unsupported` prints "Your action could not be settled. Nothing was spent or moved." and tells the narrator what did not happen (`engine/act_outcome.py:113-121`) |
| 9 | What the world must hold | `act.make_needs` to `ruling.make_room`, `engine/ruling.py:276-313` | A needed part is adopted (its kind from the name's last word, else the first kind the place's biome grows, `ruling.py:290-291`); a needed thing is made lying here with its words added to the place's marks; a kit good (rope, torch, candles, bandage, lamp oil) must be carried or the act is refused (`act.py:963-972`, `act.yaml:87`) |
| 10 | The roll | `act.py:1169-1176` | The model's check and difficulty give the odds (`ruling.py:360-373`); a plain yes is not rolled |
| 11 | The writes | `act.apply`, `act.py:1331-1374` | A part: `features.change` writes `data["now"]` and a `changed` row. A thing: `objects.change`, or for `moved` a direct write of `data["part"]` |
| 12 | The telling | `act.py:1255-1297` | The narrator is sent "THE GAME HAS DECIDED ... WHAT IS DIFFERENT NOW ... THE WORLD NOW HOLDS ... WHAT DID NOT HAPPEN ...". The ruling's `works` text is not sent: nothing in `resolve` reads it (`act.py:229-230` requires it; `873, 883` are its only other uses) |
| 13 | The reader's `mark` | `world.py:4138-4139`, `act.py:774` | Dropped for every step that entered the ruling. Kept, unchecked, for any other kind of step `[run: e2e]` |
| 14 | Later turns | `features.lines`, `targets_for`, `lying_here` | The part's line carries "Now marked." or "Closed now: The way to X is barred."; a made thing is in the marks or the ground list |

A pick-up of something the engine does not hold takes a different road and keeps nothing: the narrator is told
"It is not anything the game keeps ... Either way nothing goes into their pack"
(`scenes/inventory_actions.py:882-885`, `scenes/world_prompts.py:128-131`).

---

## 5. Probe at HEAD: eleven cases, what the engine did

Script and full output: `session-scratch/survey/things_probe/probe_things.py` and
`output.txt` in the same folder. Run from outside the repository with `MERAVIA_SAVES`, `MERAVIA_LOGS` and
`MERAVIA_RUN` set to scratch folders, `MERAVIA_NO_SERVER=1`, `PYTHONDONTWRITEBYTECODE=1`. Each case is a fresh
campaign at `trading_square` (type `square`, `grows_here` false, no parts on arrival). The scene is set by the
test: two parts ("the double doors" at depth 0, "the wine cellar" behind them), a loose quarterstaff and a loose
leather purse. The rulings are ones a careful model could give. Every roll is forced to succeed.

| Case | The line and the ruling supplied | What the engine did |
|---|---|---|
| `bar` | "I slide my staff through the handles of the double doors." Staff in hand. Ruling: the doors `state: barred`; uses the staff and the doors | Doors `now: {barred: 0}`. The doors keep nothing else. Staff still `carried`. Walk to the doors: "The way to the double doors is barred." Walk to the cellar behind them: goes. After a close and an open: still barred. A second character: refused the same way. Staff set down in another town and ten days on: still barred. Then "I open the double doors." with `state: opened`: barred is gone |
| `bar_full` | The same line. Ruling: the staff `moved` to the doors, the doors barred on that | Both changes dropped ("the declaration does not establish that effect on this object"; "it needs a change that did not hold"). Page: "Your action could not be settled. Nothing was spent or moved." |
| `put` | "I put the quarterstaff on the double doors." Staff lying here. The same two-change ruling | Both land. Staff `part=feature:...:double_doors`, doors barred. The narrator's ground list reads "the quarterstaff: ash, as tall as a man", with no place. A second character standing in the cellar picks the staff up; it is carried with the stale `part`; the doors stay barred |
| `hide` | "I hide the purse under the loose floorboard." Ruling: the purse `hidden_here` | State `hidden`. No code in the next list. Pick-up answers "There's no coin lying here..." (the word "purse" is a coin word). A ruling that needs "the leather purse" again makes a second one, `object:...:leather_purse:2`, beside the hidden one. Both survive a reopen. 31 days on, the next thing made at the place deletes every one of them |
| `hide2` | "I hide the folded letter behind the loose brick." | State `hidden`, `part` empty, nothing says where. Pick-up of "folded letter" sends the narrator the scenery instruction ("It is not anything the game keeps"). "I take the folded letter out from behind the loose brick." with a plain yes: "Your action could not be settled." |
| `my_purse` | "I hide my purse under the loose floorboard." Ruling: needs the purse and the floorboard | A loose thing "the loose floorboard" is made and marked on the place. Coins unchanged at 1000. Nothing is hidden. The narrator is told only what the world now holds |
| `carve` | "I carve my initials into the table." (a) plain yes (b) needs the table (c) `broken` on the table (d) `state: marked` on the doors | (a) "could not be settled". (b) a thing "the table" is made, tags `cover`, `heavy`; nothing about initials. (c) dropped by the verb pattern; "could not be settled". (d) doors `now: {marked: 0}`, the line "Now marked."; the label "the initials T S carved at eye height" is stored nowhere |
| `rope` | "I tie a rope across the alley." Rope in the pack. (a) needs "rope" (b) needs "the tripline" | (a) the rope is carried, so nothing is made, nothing changes: "could not be settled". (b) a loose thing "the tripline" is made, tags `flammable`, `climbable`; the rope is still in the pack |
| `candles` | "I snuff every candle in the wine cellar." Ruling: the cellar `state: dark` | `now: {dark: 0}`; still dark thirty days on. The line "Now dark." and nothing else |
| `newdoor` | No doors in the place. "I slide my staff through the handles of the warehouse doors." Ruling: needs the doors as a feature | A part "the warehouse doors" is made, of kind `hollow`, depth 1, not barred. Staff still in hand |
| `e2e` | A whole turn through `ws.turn`. The reader's step is `other` with `mark: "initials carved into the trestle table"`; the ruling needs the table | The place's marks hold "the trestle table: a scarred trestle table" and not the carving. A following `look` step whose reading carries a mark ("a cairn of three stones stacked by the well") has that mark stored as it stands |

The first three rows repeat, on this checkout, what `ACTS_TODAY.md` measured on the trial branch on 2026-12-03
(its P0, P2, P6 and cases a, b, d: `docs/design/72_engine_plan/ACTS_TODAY.md:22-32, 559-609`).

---

## 6. The staff through the door handles: the questions asked

**Does it stop the doors opening for the player?** Only in a narrow sense. If the model rules "the doors
barred" and says nothing of the staff, the part is `barred` with no end and a walk to that part is refused
(`features.py:250-270`, `part_actions.py:765-771`) `[run: bar]`. If the model rules the fuller and truer thing,
the staff moved to the doors, the act is refused outright, because the staff is in the hand (`act.py:628-629`)
and "slide" is not among the eleven verbs (`act.yaml:53-54`) `[run: bar_full]`. `ACTS_TODAY.md:51-53` puts it:
"The fuller ruling is the more truthful one, and it is the one the game throws away."

**For another character?** Yes for a second player character: the state is on the shared part
`[run: bar, "a second character acting"]`. Not for people of the world: a person has a place and no spot
(`npc/models.py` has no `spot` field; `storage/campaign.py:102` puts `spot` on the player's record), so no
person ever walks to a part, and a bar binds none of them (`docs/design/72_engine_plan.md:3096-3099, 3145`).

**After a load?** Yes. The part is an entity row; `[run: bar, "the game closed and opened again"]`.

**Does taking the staff away end it?** No. Nothing links the bar to the staff
`[run: bar, put]`; `ACTS_TODAY.md:36-40`.

**Does it stop the way to what is behind the doors?** No. The walk asks only whether the part walked to is
open `[run: bar, "walk to the cellar behind them"]`. The owner left this open on purpose (D16,
`72_engine_plan.md:3772-3773, 3873`).

**Can it be undone?** By any character, with one `opened` change, which also clears a blockage and a collapse
in the same stroke (`features.yaml:113`) `[run: bar]`; `ACTS_TODAY.md:601-608`.

**And in an ordinary place?** There are no doors to bar. 190 of 191 authored places have no parts
(count from `data/world/places.yaml`). A ruling can ask for the doors as a `needs` feature; they are then made,
of kind `hollow` in a town square (the first kind of the default list, `ruling.py:291`, `features.yaml:51`),
and the same ruling cannot change them, because a change's target must be a code already in the list
(`llm/contracts.py:2054-2056`) `[run: newdoor]`. A part made this way also has what it holds rolled from the
wilderness weights: in a safe place, 12 parts in 77 hold a cache of old coin and 12 a clue from the wilderness
list (`features.py:275-298, 316-317`, `features.yaml:73-84`). I did not run that draw.

---

## 7. "Holds and freeing holds" (trial 62, c210): what it is in code

Doc 72 defines the method: "A hold is a fact that no existing rule owns, kept on a person or a thing. Freeing a
hold is the player's attempt, judged, rolled and checked" (`docs/design/72_engine_plan.md:7-10`).

In code it is one case, the traveller in need at a road stop:

- **The record.** `engine/road_rescue.py:16-22`: `{"id": "need:<stop>:<npc>", "holder": npc id,
  "incarnation": stop id, "text": the need, "weight": "need", "perceptible": "present", "lasts":
  "until_removed", "source": {...}}`. It is written to `aid["condition"]`, inside the acting player's own road
  record (`PlayerState.road`, `storage/campaign.py:134`), with a copy as text in the person's `activity`
  (`road_rescue.py:49-52`). It is not on the registry and not on the person.
- **The switch.** `roads.R["condition_needs"]`, read at `road_rescue.py:10`; the data file has
  `condition_needs: false` (`data/rules/road.yaml:10`). With it off, no condition is ever made.
- **Freeing it.** The ruling's grammar gains a third shape, a relief with `remove_condition` and a required
  check (`act.py:240-248`, `llm/contracts.py:2069-2071`). A relief check, a second small model call that must
  quote the player's own words and answer yes or no, has to say yes first (`act.py:784-791`,
  `engine/road_relief.py`). Then the engine's roll; then `road_rescue.remove` marks the condition removed with
  the actor and the operation and settles the road's aid (`road_rescue.py:112-131`).
- **The only weight is `need`** (`road.yaml:12-17`). Doc 62's menu (modifier, blocks, enables, hides, reveals,
  trigger) and its trigger table (`docs/design/62_conditions_and_triggers_trial.md:139-168`) are not built.
- **Its gate is not passed.** The relief check's first live run stopped at its own bar: 8 wrong of 12 lines
  of unqualified help (`docs/measure/62_trial/relief-runs.md`, "What was done on 2026-12-02"). Runs L1 to L4
  were not made.

`engine/holding.py` is a different thing with a similar name: who holds an item (section 8).

---

## 8. What triggers.yaml, doors.yaml and "conditions" are

| Name | What it is `[code]` |
|---|---|
| `data/rules/triggers.yaml` | 27 rows saying when a passive ability applies (`always`, `after_moving`, `at_night`, `against_undead` ...). Loaded by `core/rules.py:96-100` into the `Trigger` enum for passives and item properties. Nothing to do with events in the world |
| `data/rules/doors.yaml` | The five ways a player comes to meet a situation the world started (board, word, scene, summons, the road) and a town's memory of ended matters. No physical door |
| "condition", in code | Six unlike things: the `condition:` text of a trigger row; trial 62's road need (section 7); a loose thing's `condition` of broken or mended, only under `DND_LODGING_AGREEMENTS` (`objects.py:195-199`); a situation's part of kind `condition` that a ruling may `lift` (`changes.yaml:31`); the prerequisite of a conditional declaration, only under `DND_INVESTIGATION_EVIDENCE` (`scenes/material_declaration.py:17-22, 76-83`); and a ferry's standing order, only under `DND_DECLARATION_READING` (`engine/ferry_order.py:13`) |
| A trigger in doc 62's sense | Two exist, both off: the placement pilot's motion laws (`physical_placement.py:29-35`) and the ferry's release on boarding |
| `engine/holding.py` | The B1, B3 and B4 builds of doc 72: `reach` lists the lots of six stores as `Ref(owner, store, place, id)` (`holding.py:57-68, 156-180`); `resolve` and `bind` match words to one (`199-221, 330-381`); `move` is the one mover over five routes with `Debit`, `Credit`, `Transfer` (`541-577`, routes in `data/rules/moves.yaml`). **No handler in play calls `move`, `bind`, `reach` or `resolve` yet**: the only uses outside the module are its word helpers (`Said`, `deed_verb`, `split_verb_object`, `words`, `shared_words`, `missing_lot_name`: `scenes/inventory_actions.py:101-290`, `engine/inventory.py:545`), the startup check (`engine/data_check.py:1267`) and `verify_move_row` (`scenes/world.py:1886`). `on_drop` and `on_pick_up` still write through their own code (`inventory_actions.py:808-890`) |
| `engine/owned.py` | The register of every module-level name written after import and whose it is (f633). Not ownership of things |
| `engine/owned_act.py` | c187, off: checks a ruling's "my X" against what the character really holds |
| `engine/reach.py` | What a speaker can lay hands on, for dialogue frames (`reach.yaml`). Not a rule of physical reach |
| `engine/ground.py` | The fight pane's Ground data. Not the ground of a place |
| `engine/exits.py` | Roads out of a top-level place by compass direction |
| `engine/property.py` | Bought homes and named relics |
| `storage/material_writes.py` | c182: SQLite temp triggers that record every row an operation really changed, so a rule can compare writes with what it may write (`material_writes.py:7-53`). Used only by trial paths (`scenes/contract_physical.py:370-396`, `engine/purchase_writes.py`) |

---

## 9. State this area writes

| Store | Written by | Read by | Cap | Survives a load | Binds later actions |
|---|---|---|---|---|---|
| `feature.data["now"]` | `features.change` alone (`features.py:205-241`), called from `act.apply` (`act.py:1348`) and three switched-off paths (`registered_opening.py:138`, `physical_placement.py:370`, `world_improv.py:183`) | `open_now`, `obstruction`, `features.lines`, `targets_for`, `battlefield_builder.terrain` | one entry per state word; a state with `hours: 0` never ends | yes | four states refuse a walk to the part; six are words |
| `feature` row made by a ruling, a passage or growth | `features.register` via `adopt`, `grow`, `ensure` | the walk, the lists | 9 a place, 3 an hour, 2 a passage | yes | it can be walked to and searched |
| `feature` state unseen, known, explored | `entities.begin`, `reach_part` (`part_actions.py:786`) | the lists, `resolve` | n/a | yes | shared by every character: one flag, not a map by character |
| `object` row | `objects.make` (a ruling's need, a workshop offcut, the marker pilot) | lists, pick-up | 12 unowned a place, 4 in hand, 30 days | yes, until trimmed | pick-up, `heavy`, `cover` |
| `object.data["part"]` | `act.apply` moved, `make_room`, pilots | the fight's cover test only (shipped) | n/a | yes | no; never cleared by pick-up |
| `object` state hidden | `act.apply` `hidden_here` | `objects.trim` (to delete it) and two trial modules | counted in the 12 | yes | nothing can find it |
| `PlaceState.marks` | `add_mark` from a made thing's words (`ruling.py:306`), from the reader's `mark` on any step that did not enter the ruling (`world.py:4138-4139`), from town memory, stakes, pulse and events | the narrator's request only | 12 a place, oldest dropped | yes | no |
| `PlaceState.ground` | `on_drop`, `to_pack` overflow, purchases, road finds, the world's loot events | pick-up, the narrator, the reader | none by count; 3 days | yes | no |
| `act_rulings` (kv) | `act.keep` | `act.kept` | 64 a character, 60 days | yes | the same act here is ruled the same, a no included |
| `act_pending` (kv) | `act.wait` | `act.take_up` at the next input | 3 a character | yes | an act with no ruling waits, never rolled |
| A deed `acted` | `ws.notice(Acted(...))` (`act.py:1249-1251`) | reactions and consequences (another reader's area) | theirs | yes | theirs |
| `road["aid"]["condition"]` | `road_rescue.establish` | `road_rescue.option`, `remove` | one a stop | yes | off as shipped |
| `data["physical_item"]`, `data["physical_support"]`, `data["placement"]`, `data["operable"]` | the pilots | the pilots | 32 subjects; none | yes | off as shipped |

---

## 10. Switches: what is built and ships off

Checked in the data files and `config.py`, not in prose.

| Switch | Where, and shipped value | What it gates |
|---|---|---|
| `marker_relations` | `data/rules/objects.yaml:21`, `false` | c151, `engine/markers.py`: a loose thing set beside, against, under, behind, atop or near an anchor with a posture; words only |
| `DND_PHYSICAL_PLACEMENT` | `config.py:5`, off unless the variable is "1" | c201, `scenes/placement_pilot.py`, `placement_play.py`, `placement_reading.py`, `engine/physical_placement.py`: one writing table at Parth with a drawer, a shelf and a folded note; four relations; two motion laws; a reader of its own (one model call, 384 tokens) checked by word spans |
| `DND_ACTION_CONTRACT_PILOT` | `config.py:2`, off; sets `store.contract_pilot` for a new campaign (`storage/campaign.py:408`) | c208 and c209: `scenes/contract_*.py`, `engine/action_planner.py`. In such a campaign every loose thing made gets a position (`objects.py:114-121`), inns, guilds and guardposts get a storage door (`features.py:342-353`), workshops get an offcut |
| `DND_DECLARATION_READING` | `config.py:6`, empty | c200: the folio's seal and the ferry's rope (`engine/folio_seal.py`, `ferry_order.py`, `declaration_binding.py`, `declaration_effect.py`, `data/rules/declaration_*.yaml`) |
| `DND_SHARED_CONSEQUENCES`, `DND_SUPPORT_READING` | `config.py:7-8`, off | c198, c199: a road support with a capacity and a cart |
| `DND_LODGING_AGREEMENTS` | `config.py:16`, off | c154 to c156: a thing's condition, `engine/object_work.py` (mending as proof for a promise), stricter object checks in `_chain` (`act.py:596-625`) |
| `DND_IMPROVISED_EFFECT_CHOICES` | `config.py:17`, off | c181: a ruling may propose a `place_effect` (block, climb, rig, signal) which the player confirms with y or n; then `world_improv.land` (`world_improv.py:170-194, 264-335`) |
| `DND_REGISTERED_OPENING` | `config.py:18`, off | c183: opening an `operable` part, read by a model call and checked word for word (`engine/registered_opening.py`) |
| `DND_OWNED_ACT_AUTHORITY`, `DND_OWNED_ACT_SEMANTIC` | `config.py:19-20`, off | c187: `owned_act.check`, `improv_material.check`: "my X" grounded in real possessions |
| `DND_INVESTIGATION_EVIDENCE` | `config.py:23`, off | c157 to c164: observations kept by character on a part, `scenes/physical_request.py` (one reversible setting of a visible thing, by replacing words in its `what`), `material_declaration.py`, `object_inspection.py` |
| `DND_DEED_FIRST_TRIAL`, `DND_PREPARED_OFFER_TRIAL` | `config.py:25-26`, off | c204, c205: chalk marks on an enrolled surface (`engine/deed_marks.py`) |
| `condition_needs` | `data/rules/road.yaml:10`, `false` | c210: the hold on a traveller in need |

**What runs for every player and came from the same sandbox** `[doc: docs/design/71_two_trees.md:116-130]`,
confirmed in code: c201's verb patterns for a thing's changes and its "could not be settled" outcome; c181's
removal of the old effects (an improvised act no longer bars a way, makes a place safer or spreads news by
itself); c169 (a gift kept in a person's possessions); c109 (a narrated place word adopted only when it is a
noun there).

Doc 72 schedules the removal of the switched-off pilots as "stage 0", after B3 and before B5
(`72_engine_plan.md:85, 3903`). At this checkout stage 0 has not happened: every switch above is still in
`config.py` and its code is still in the tree.

---

## 11. Prior attempts in this area, and what each taught

| What was tried | Outcome | Lesson |
|---|---|---|
| **f394, f395: parts of places and a ruling that changes them.** `engine/features.py`, `becomes` in `features.yaml` | Kept; runs for every player | A closed list of states with a table in data works for what it names. Only `shuts` was ever given a reader |
| **f592: things as saved entities** (doc 05 step 2). `engine/objects.py` | Kept. Doc 05's steps 3, 4, 5 and 7 (parts of settled places, one resolver, read-back of narration into stubs, `seen_by`) were not built (`00_start_here.md:121`) | Towns and buildings still have no parts, which is why a door or a table has to be conjured |
| **f321, f386, f603: an effect picked from the act's words** (`data/rules/improv.yaml`: block, force, rig, move, hide, signal, each with a mark and small world changes) | Removed from play by c181. `world_improv.land` is reached only through the switched-off question | Word patterns read meaning wrongly: "I lean against the wall and just watch the shadows" was rolled as a block that barred the guild house for twenty turns (`improv.yaml`, comment on `needs`). The owner's ruling of 2026-12-03 replaces it (section 13) |
| **c181: ask the player to confirm a lasting effect** | Off (`config.py:17`). Doc 71 notes it "takes away" behaviour a recorded decision kept (`71_two_trees.md:126, 184`) | A question for an ordinary act was ruled out by the owner: "No question is asked for an ordinary act" (`72_engine_plan.md:3749-3754`) |
| **c201: a verb list decides whether a thing was moved** (`act.yaml:37-61`) | Runs for every player. The owner: "I'd retire the verb-pattern check as the judge of what the player meant. I'd keep the requirement it was trying to enforce: the action may move only the object the player acted on, to a destination they can reach, and a failed placement cannot leave the door barred" (`72_engine_plan.md:3757-3763`). Not yet retired | A word list refuses honest lines and passes others by accident `[run: bar_full against put]` |
| **c201: the placement pilot** (pinched, fixed, moving, floor) | Off. "The developer's cases passed, independent cases failed at the reading"; live, a thimble wedged in a door gap bound 0 of 4 times, and the rule worked when the reading was supplied (`docs/design/64_rebuild_handoff.md:331, 480`) | The engine half of a physical relation is cheap. The reading is the hard half |
| **c200 the action graph; c208, c209 the action contract** (typed predicates, a rule registry, a backward planner: `scenes/contract_physical.py`, `engine/action_planner.py`) | Off. 0 of 24 feasible requests; 0 of 109 declarations in a live hour, every failure before any rule search (`64_rebuild_handoff.md:332, 414, 454`) | "Every layer added in front of the engine bought safety by losing fulfillment" (`62_conditions_and_triggers_trial.md:72-73`) |
| **Typed effects per family** (the ferry, the folio, the crossing, the placement pilot) | All off | "Typed effects per family are a treadmill ... players out-invent the list" (`62_...:75-76`) |
| **c182: check the rows actually written against what the rule may write** (`storage/material_writes.py`) | Kept as a pattern; its callers are trial paths | Rated "Build" by the review: three injected faults rolled back, no honest action lost. It cannot tell that the wrong rule was chosen (`64_rebuild_handoff.md:402`) |
| **Trial 62, c210: one hold, one way of freeing it** | Off (`road.yaml:10`); gate not passed | The broad ruling over-grants: "stuff my pack under his head so hes comfy" settled the rescue and paid 163 coins. A narrow question that must quote the player's words did far better on the same 12B model: 2% false relief and 2% false refusal on 96 agreed lines, all eight probe lines refused. It then missed its bar on plain help, 8 of 12 wrong (`docs/measure/62_trial/handoff-next.md:27-42`, `relief-runs.md`) |
| **Doc 56: a capability slot on a thing** (what a repair makes possible) | A proposal, "not built as designed" (`00_start_here.md:176`) | Its own caution: "A persistent limit is inexpensive compared with teaching the local GM to bind an unfamiliar method to the right real target and available means ... Extra world state would otherwise preserve the wrong decision more faithfully" (`56_persistent_physical_results.md:178`) |
| **Doc 66: a trifle is a thing the game keeps** | A proposal, unbuilt. Its evidence: of 33 recorded cases of taking, picking up and making things, 20 failed and 5 worked (`66_things_taken_and_made.md:26-29`); the fleece was "narrated as taken with an empty pack" (`66_...:46-60`) | The branch that narrates a pick-up and keeps nothing is still in the code (`inventory_actions.py:882-885`) |
| **Doc 72 B1 to B4: one resolver, one mover, a declared result, binding** (c267, c268, c269, c307) | On main. The library exists and no handler in play calls `move` or `bind` yet; B5 (`drop` moved onto it) is not landed | `Ref` carries owner, store, place and id by the owner's ruling (`72_engine_plan.md:332-336`); a loose thing also carries an instance number, because a ref is reused after a thing ends (`holding.py:384-388`) |
| **Doc 72 stage 4a and 4b: the staff case** (a `Position` on every thing set down; a `Cause` on the part naming the thing that keeps it; whether a cause stands worked out from where the thing is; doors with two sides; pick-up frees it in the same operation) | Designed and played in a scratch copy with supplied rulings (`docs/design/73_first_unfamiliar_action/RUN.md`, code as it ran in `RUN_CODE.md`). Not in the tree. 4b "Not ready": "The safeguard of intent is not designed, nothing was measured with a model, and about twelve existing code paths would ignore a bar" (`72_engine_plan.md:84`) | What the engine cannot check by names is left to the model: the relation (through or beside), done or only spoken of, means or keeper, direction (`72_engine_plan.md:3589-3601`). The name checks C1 and C2 refuse honest lines: "I shove the boat pole through the handles." names no part and is refused whole (`3584-3587`) |

---

## 12. Gaps

### 12.1 HONOR gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | A sensible act whose result the closed lists cannot say ends with an engine line that reads like a parser error: "Your action could not be settled. Nothing was spent or moved." | `act.py:1167-1168, 1240-1241`; `act.yaml:24`; `[run: carve (a), rope (a), hide2]`; `ACTS_TODAY.md:31-32` (P5, P8) | high |
| H2 | The truthful ruling is refused and the less truthful one is carried out. A thing in hand cannot be put anywhere by an act; a moved thing must match one of eleven verbs | `act.py:602-603, 628-629`; `act.yaml:53-54`; `[run: bar_full against bar and put]`; `ACTS_TODAY.md:41-53` | high |
| H3 | A pack item, worn gear and coin cannot be named by a ruling, so rope, a torch, a purse, a weapon cannot take part in an act. When the ruling makes a thing instead, the goods are counted twice | `targets.py:66-123`; `[run: rope (b): the tripline exists and the rope is still in the pack]`; `[run: my_purse]`; `ACTS_TODAY.md:54-55` | high |
| H4 | Scenery is words. Outside one authored cave, a door, a table, a candle, a floorboard is not there to act on; a ruling can make it but cannot change it in the same act, and gives a town's part a wilderness kind and wilderness contents | places count; `contracts.py:2054-2056`; `ruling.py:290-291`; `features.py:275-298`; `[run: newdoor]` | high |
| H5 | A pick-up of something the page showed and the engine does not hold is narrated and kept nowhere | `inventory_actions.py:882-885`; `world_prompts.py:128-131`; `66_things_taken_and_made.md:46-60` | high |
| H6 | The ruling's own account of the outcome never reaches the narrator. `works` is required of the model by the grammar (`act.py:229-230`) and is read nowhere in `resolve`; the only two places that touch it blank or replace it under trial switches (`act.py:873, 883`). The narrator is sent "the attempt was resolved. Show only what is established" and the lists of what changed and what was made. When nothing matching the intent was written, whether the passage then claims the staff was slid or the purse hidden rests on the narrator. `[not measured]` in this area | `act.py:1289-1296`; `[run: my_purse, newdoor]` | medium |
| H7 | The reader's free-text `mark` is stored with no ruling on any step that is not improvised, and is dropped on every step that is | `world.py:4138-4139`; `act.py:774`; `[run: e2e]` | medium |
| H8 | How hard and whether to roll is the model's (`stakes`), against the owner's ruling that "the engine ... sets how hard and how long from its own tables" | `ruling.py:360-373`; `72_engine_plan.md:3749-3751, 3885` (D45: the table's "design is still due") | medium |
| H9 | The engine's own line is ungrammatical for a plural name: "The double doors is barred now." | `features.py:200-202`; `[run: bar]` | low |

### 12.2 REMEMBER gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | A state on a part has no cause. What bars the doors, what lights the tunnel, is not recorded, so removing it changes nothing and nobody can be told why | `features.py:230-235`; `[run: bar, put]`; `ACTS_TODAY.md:36-40` | high |
| R2 | A hidden thing can never be found again by any path, and nothing records where it was hidden | search for readers of the state `hidden`: `objects.py:309`, `markers.py:169, 183`, `lodging_agreement.py:333` and nothing else; `[run: hide, hide2]` | high |
| R3 | What a player leaves is on a clock and a count: nobody's the moment it is set down; 30 days; 12 a place; 3 days for pack items. "The purse is still under the board next week" holds; next month it does not | `objects.py:266, 306-318`; `objects.yaml:18-20`; `inventory.yaml:5`; `[run: hide, "31 days on"]` | high |
| R4 | Six of ten part states, and every mark, are words handed to the narrator with no rule behind them | section 1 item 3; `world_prompts.py:221-226` | high |
| R5 | A shut part shuts only itself. What lies behind it can be walked to, travel out is not checked, people of the world never meet it | `part_actions.py:765-771`; `[run: bar]`; `72_engine_plan.md:3131-3146` lists the paths that would ignore a bar | high |
| R6 | A thing's place inside a place is stale after a pick-up and is not told to the narrator or the reader | `objects.py:239-255` does not touch `part`; `[run: put]`; `72_engine_plan.md:2930` (row P10) | medium |
| R7 | The words of a mark made by an act (what was carved, where a thing was hidden) are not kept: a change's `label` is for the telling only | `contracts.py:1967`; `features.py:230-241`; `[run: carve (d), hide2]` | medium |
| R8 | What a character knows of a part is one flag on the part (`unseen`, `found`, `met`, `read`), shared by all, where rule 4 of doc 45 asks for a map by character | `part_actions.py:786, 814, 912-931`; `45_multiplayer_revised.md:226-236` | medium |
| R9 | The one built hold (trial 62) lives in the acting player's record, not on the person it is about | `road_rescue.py:16-22`; `70_engine_map.md:355-361` | medium |
| R10 | A no-end state with no cause can only be ended by a ruling that happens to say `opened` or `cleared`; `dark` and `marked` have no natural end | `features.yaml:109-118`; `[run: candles, thirty days on]` | low |

---

## 13. Hard constraints that live in this area

1. **The engine decides every state change; the model names, describes and speaks; no regex or word list
   decides meaning; no patch for one scenario** (`GOALS.md:111-117`; `72_engine_plan.md:166-168`).
2. **The owner's ruling on what an improvised act may change, 2026-12-03:** "Its ruling names the change and
   what it is done to. The engine checks that against the world, sets how hard and how long from its own
   tables, and keeps a lasting fact that records what sustains it and how it ends. No question is asked for an
   ordinary act." (`72_engine_plan.md:3749-3754`). `GOALS.md`'s f603 row is to be reworded only after the
   wording is put to the owner (D29, `3897`).
3. **On c201** (quoted in section 11): retire the verb list as judge of meaning; keep the requirement.
4. **The staff case and its control are the owner's own test** (`72_engine_plan.md:1795-1807`): the staff
   leaves the hand; after a save and reload another character meets the obstruction; whoever can reach the staff
   can pull it free, which removes the obstruction in the same action; an independent lock still holds; the
   leaned staff bars nothing; doors have two sides; walking round must not let the staff be taken from outside.
5. **Rulings of 2026-12-04 and 2026-12-09 that bind any bar** (`72_engine_plan.md:3779-3795, 3821-3825, 3884`): the
   Chalk Door stays another way in; ordinary travel needs a usable exit, checked before road time is charged;
   Detect Magic senses through a bar; a keeper is protected from age and the cap while it keeps its state (D20);
   suitability is judged by the ruling without a list of item names, and the engine verifies the real thing at
   the part and ends the state when that support ends (D46); the new placing stays out of live play until the
   safeguard of intent is ready (D24); a far-side attempt on a barred way must be designed before players can
   bar one (D41); whether a part shut in itself stops the way behind it is left open on purpose (D16).
6. **No new parallel path behind a switch** (D30, owner, 2026-12-09: "new work replaces its predecessor",
   `72_engine_plan.md:211-212, 3898`). `CLAUDE.md` still says "an experiment goes behind a switch on main". The
   two lines pull against each other. The owner's brief for this run allows going back on an earlier decision;
   the design should say which of the two it follows and why.
7. **Kit goods are carried or the act is refused; trifles are the place's to supply; what is made is real and
   stays, never a facade** (`GOALS.md:178, 233, 269-270`).
8. **Caps and flat cost.** "Nothing grows without bound over a long campaign. Every store has a cap or a
   window" (`GOALS.md:119-120`). The caps a new record meets here: 9 parts a place, 12 loose things a place,
   4 in hand, 12 marks a place, 64 kept rulings a character.
9. **The thing-writer fence.** `tools/purity.py:17-60` counts every write of a pack, a stash, key items,
   equipment or a call of `objects.take/drop/change/make` and `inventory.add/take/...` per function outside
   `engine/holding.py` and the store modules; a new writer, or a count that rises, fails
   `tools/sim/thing_writes_c269_test.py`. It does not see a direct write of `data["part"]` or
   `entities.transition` (`72_engine_plan.md:2162-2171`).
10. **The mover's own rules.** `holding.move` refuses unless called inside the acting character's bound
    operation and its save row (`holding.py:551-554, 528-538`).
11. **A new model call goes before its transaction** (`CLAUDE.md`; `budget.yaml` `asked_outside`), and counts
    against 60 seconds of model time for the longest turn (`budget.yaml` `limit_seconds: 60`).
12. **Recordings.** Three goldens (`data/replay/sessions/stub_fight`, `stub_party`, `stub_short`);
    `stub_short` holds an `act_ruling` call. A change to the act's request, grammar or contract parts that
    recording; doc 72 counts five test files that fail for that reason alone (`72_engine_plan.md:3560-3567`).
    Any edit under `data/` moves the key the recordings are stamped with (`72_engine_plan.md:224-229`). Never
    re-record a golden to make a test pass (`CLAUDE.md`).
13. **Doc 45 section 2, the eight rules** (`45_multiplayer_revised.md:144-310`). In this area: every function
    takes `actor_id` and reads through `ws.player_of` (rule 2); a saved row says whose it is (rule 3); what a
    character knows is a map by character id on the thing known (rule 4); a view is built for a viewer's id
    (rule 6); each feature's test runs for a second character (rule 8). Several functions here still read the
    scene's own player: `features.find`, `spot_of`, `lines` (`features.py:475, 493, 515-517`).
14. **Old saves need no migration** (owner, 2026-12-01, `72_engine_plan.md:3778`).
15. **Data is the source of truth and is checked at startup.** `features.problems`, `objects.problems`,
    `physical_placement.problems`, `holding.problems` are the checks a new data row must pass
    (`features.py:591-634`, `objects.py:333-367`).

---

## 14. Seams: where a general mechanism would attach with the least rewriting

1. **The registry.** `entities` table, `engine/entities.py:178-227`, `data/rules/lifecycles.yaml`. A new kind
   of entity is one block of data and gets states checked against data, a 12-row history, a `StateChanged`
   event on every move, and indexes by kind, place and owner. Parts and loose things already live there. What
   it lacks: a cap per kind (each kind trims itself today, as `objects.trim` does) and a reference from one
   entity to another (`Entity.links` is a dict of strings, used for a captive's person). Doc 70 section 3.9
   proposes exactly this for a hold (`70_engine_map.md:358-361`).
2. **The act's change list.** `llm/contracts.py:1961-1977` (`ActChange`), `data/rules/changes.yaml`,
   `act.shape` (`act.py:166-258`), `_chain` (`569-677`), `apply` (`1331-1374`). This is where a ruling's
   proposal becomes a write. Doc 72 section 9.1 already specifies one extension here: a field `held_by` on a
   change of state, a target kind `item`, and gear offered with a code when the line names it
   (`72_engine_plan.md:3455-3477`). Changing it changes the model's request, so `stub_short` is re-stamped.
3. **The targets list.** `engine/targets.py:66-123`. Whatever a ruling may name has to be given a code here.
   Today it leaves out pack items, worn gear, hidden things and scenery. `holding.reach`
   (`holding.py:156-180`) already lists all six item stores as `Ref`s and is the natural source.
4. **`features.change` and `now_of`.** `features.py:195-241`. The one writer and the one reader of a part's
   states. A state that knows its cause attaches here; doc 72 section 8.4 specifies it as `live`,
   `effective`, `way_shut` beside a plain `now` (`72_engine_plan.md:2126-2140`).
5. **The mover.** `holding.move` (`holding.py:541-577`), routes in `data/rules/moves.yaml`. A position inside
   a place, and "taking this ends that", attach here; doc 72 section 8.5 adds `at` and `face` parameters and
   three routes (`72_engine_plan.md:2213-2238`). First the ordinary handlers must call it: B5 is not landed.
6. **The readers of a shut way.** `walk_to_part` (`part_actions.py:765-776`), `within_reach`
   (`objects.py:213-217`), `lying_unmarked` (`objects.py:157-179`), `features.lines`
   (`features.py:513-529`), `battlefield_builder.for_opening`, `party_post`, `go_deeper`, leaving the place.
   Doc 72 section 8.14 lists every one and proposes two questions for all of them: "whatever moves someone
   to a part asks `route`; whatever lists, hands over or uses a thing asks `gets_to`"
   (`72_engine_plan.md:3127-3146`).
7. **The declared result.** `engine/results.py:6-25`. One call writes the turn's row and shows the engine's
   line ahead of the prose. A new lasting fact should be told through it.
8. **The narrow, quoted question.** `engine/road_relief.py` is the only place where a small model question
   that must quote the player's words gates a write. It is the measured pattern for a safeguard of intent
   (section 11, trial 62), and doc 72 names it as one of two candidates (`72_engine_plan.md:3661-3667`).

The scratch code of stage 4, as it ran, is in the repository as text:
`docs/design/73_first_unfamiliar_action/RUN_CODE.md` (3,930 lines). It was written against the trial branch
of 2026-12-03 and has not been checked against this checkout.

---

## 15. Where a document and the code disagree

| Document says | Code says |
|---|---|
| `00_start_here.md:193`: B4 is "built on `codex/doc72-b4-binding`" and B5 comes "after B4 lands" | B4 is on main: commit `2a9b64f` (2026-12-15) merges it, and `holding.bind` is at `engine/holding.py:330`. `72_engine_plan.md:79` is stale the same way |
| `00_start_here.md:182`: doc 62 is a proposal, on the trial branch only | The trial it proposed is built as c210 and is on main (`engine/road_rescue.py`, `road_relief.py`, `road_aid_writes.py`), behind `condition_needs: false` |
| `70_engine_map/S03_things.md:270`: `per_place 6` | `data/rules/objects.yaml:18`: `per_place: 12` (owner's D4, 2026-12-09) |
| `72_engine_plan.md:85`: stage 0 (the switched-off features come out) is "after B3 lands and before B5" | Not done at this checkout: every pilot switch is still in `config.py:2-26` |
| The scope list of this survey names `triggers.yaml`, `doors.yaml`, `engine/ground.py`, `engine/reach.py`, `engine/owned.py` and `engine/holding.py` under physical results | Section 8: the first five have nothing to do with physical results, and `holding.py` is custody of items, not the holds of trial 62 |
| `data/rules/features.yaml:1-6` and `engine/features.py:68`: towns and buildings have no parts | True for growth and for narrated adoption (`part_actions.py:1088`), but `features.adopt` itself has no such check (`features.py:413-421`), so a ruling's need does make a part in a town `[run: newdoor]` |
| `engine/objects.py:22`: "a hidden thing is found first" | No code finds one (gap R2) |
| `data/rules/improv.yaml:1-5`: the effect an act's words read as "leaves the place's mark" | `world_improv.land` has one caller, behind `DND_IMPROVISED_EFFECT_CHOICES` (`world_improv.py:326`); `read_effect` has no caller in `engine/` or `scenes/` |

---

## 16. Open questions this survey could not settle

1. How often does live Gemma write the short ruling (barred only) against the full one (moved, then barred),
   and how often does an honest physical line end "could not be settled"? `[not measured]` here. The refusals
   log and the night runs would show it; another reader may hold the counts.
2. What does the narrator write when the engine made a thing but not the intended change (cases `my_purse`,
   `newdoor`, `rope (b)`)? The probe muted the narrator.
3. The December 9 amendment to stage 4a (D17, D42, D46) is in
   `C:/Users/tstil/Projects/meravia-evidence/2026-12-09_doc72_4a_amendment/AMENDMENT.md`, outside this
   checkout. Doc 72 says it "takes precedence over older rehearsal text" (`72_engine_plan.md:1791`). I could
   not read it.
4. Does the owner want D30 (no new switch) or `CLAUDE.md`'s "an experiment goes behind a switch on main" to
   govern a new mechanism? Both are the owner's words, of 2026-12-09 and 2026-12-06.
5. Is D24 (placing held back from live play until the safeguard of intent exists) one of the decisions this
   run may go back on? It is the decision that most shapes what can be shown working.

---

## Not read

- `engine/items.py` beyond its header and `engine/inventory.py` beyond the ground functions, the function list
  and the rules file: the item catalog, stacking, lot selection and every number of an item.
- `scenes/custody_return.py` beyond its header and function list; `scenes/object_inspection.py` beyond line 120;
  `scenes/contract_turn.py`, `contract_program.py`, `contract_dialogue.py`, `contract_ruling.py`,
  `engine/action_planner.py`, `engine/action_contracts.py`, `llm/action_occurrences.py` (the contract pilot,
  off).
- `engine/folio_seal.py`, `engine/ferry_order.py`, `engine/shared_support.py`, `engine/deed_marks.py`,
  `scenes/deed_first.py`, `scenes/declaration_play.py`, `scenes/support_actions.py`,
  `scenes/lodging_agreement.py`: headers and data shapes only.
- `engine/crossings.py` (the Chalk Door) beyond its header; `engine/battlefield_builder.py` beyond
  `for_opening`; `engine/body.py`; `engine/road_relief.py` and `road_aid_writes.py` beyond what `act.py` calls.
- `scenes/law_actions.py` beyond the making of a hidden object and a lock.
- `docs/design/68_step1_things_held_one_way.md` (a proposal that doc 70 absorbs; `00_start_here.md:215` says
  not to trust it); `docs/design/73_first_unfamiliar_action.md` itself (replaced by doc 72 sections 8 and 9)
  and `RUN.md` beyond its headings; `RUN_CODE.md`; doc 72 sections 4.2 to 4.8, 5 to 7 and 8.7, 8.9 to 8.11,
  8.13, 8.15 in detail; `PATHS_THINGS.md` and `PATHS_STANDING.md`; doc 62a; doc 66 after line 200; doc 61;
  doc 55; doc 60.
- No test file under `tools/sim` was read beyond its docstring, except `act_595_test.py` lines 1 to 90.
- Not in this area and left to other readers: how a person's belief, a promise, a companion or a rumour is
  kept (`believes`, obligations, taming, news); the reader and its audit; the narrator's checks; fights.
- The December 9 amendment and the evidence folders under `C:/Users/tstil/...` are not in this checkout.
- Nothing was run with a real model. Every `[run]` uses the stand-in and a forced success.

## Changes

2026-12-22 02:16 +0000 | claude fable 5.2 | first writing: the things survey for the unintended-input design, read-only, with a probe at HEAD 51223b4
