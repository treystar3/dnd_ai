# S07: what assumes one player, and what is already keyed by character

Worktree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai, branch codex/trial-62, HEAD 7a91655.
Nothing was run except read-only Python that counts and parses source text (scripts live in the scratchpad, not in the
tree). Marks: COUNTED = a search count (pattern given), READ = I read the lines, GUESSED = inferred, not read.
Counting scripts: s07_count.py (section 1), s07_attrs.py (section 3), s07_funcs.py (section 8), s07_tests.py
(section 7),
all in the scratchpad folder next to this report's "map" folder.

## 0. The shape on this branch, in short (READ unless marked)

- One WorldScene holds one character. `acting` is a read-only property: `actor.actor_of(self).character_id`
  (scenes/world.py:195-200), which is `self.player.character.id` (engine/actor.py:396-398, `character_id` property).
- `player` is a property over the actor's record (scenes/world.py:202-210). `place` is a property:
  `self.world.places[self.player.location]` (scenes/world.py:261-263). `pack` is a property:
  `self.player.character.inventory` (scenes/inventory_actions.py:57-59).
- `player_of(actor_id)` returns `self.player` and raises ValueError for any id other than `self.acting`
  (scenes/world.py:230-235; comment there: "one character a scene until multiplayer M1").
- `characters()` returns `[self.player.character]` (scenes/world.py:2311-2313).
- This branch has a "guest" mechanism: `CampaignSession.scene(catalog, player, out=None)` makes one WorldScene per
  character over one shared session, store and world; a non-first character gets `ActorContext.for_guest(...)` with its
  own TurnContext, Registers, Caches, dice (engine/session.py:114-150; engine/actor.py:390-394). `session._guests` keeps
  them (session.py:85). `store.character_rows(actor_id)` binds a contextvar so the store reads and writes that
  character's row (storage/campaign.py:324, 661-674).
- The game's own code builds exactly one scene: `scene = session.scene(catalog, player)` at main.py:198 (COUNTED:
  `grep -rn "WorldScene(" --include=*.py .` outside tools/sim gives engine/session.py:130 only, plus a docstring).
  Tests build more (section 7).
- config.py holds 35 environment switches named DND_* (COUNTED: `environ.get("DND_` in config.py), spread over lines
  2-123, many from the c1xx series: for example ACTION_CONTRACT_PILOT (2), DECLARATION_READING (6), SHARED_CONSEQUENCES (7),
  SUPPORT_READING (8), LODGING_AGREEMENTS, INVESTIGATION_EVIDENCE, COMPOUND_ROUTING. In lines 2-14 every one but
  ACTION_CONTRACT_DISCOVERY defaults off (READ). What each switch turns on was read only for four of them
  (storage/campaign.py:696-707 and scenes/world.py:1482-1487 read SHARED_CONSEQUENCES, DECLARATION_READING,
  LODGING_AGREEMENTS, INVESTIGATION_EVIDENCE to decide whether the actor row is versioned and bound).
- Combat: the game's one FightSpec call builds no `characters=` (scenes/combat_scene.py:347-349), so a fight made by the
  game has one player fighter; the service has the shape for several (services/fight.py:80, 192-224, 351-356).

## 1. Counts of the single-player spellings (COUNTED)

Patterns, run over every *.py under scenes/, engine/, ui/, storage/ (Python `re`, whole file text, no comment
stripping):

| column | exact regex |
|---|---|
| self.player | `\bself\.player\b` (does not match `self.player_of`) |
| self.acting | `\bself\.acting\b` |
| self.pack | `\bself\.pack\b` |
| self.place | `\bself\.place\b` |
| ws.player | `\bws\.player\b` (also matches `self.ws.player`) |
| player_of( | `\bplayer_of\(` (any receiver: self., ws., scene., a bare def) |
| .player.character | `\.player\.character\b` |

Directory subtotals (COUNTED, same patterns): scenes/ (78 of its 105 .py files have a hit): self.player 792,
self.acting 882, self.pack 53, self.place 158, ws.player 27, player_of( 423, .player.character 186. engine/ (48 of its
207 files): 1, 1, 2, 0, 101, 156, 18. ui/ (13 files) and storage/ (13 files): zero for every pattern.
Outside the four directories asked for (COUNTED, same patterns): services/party.py self.player 25, services/fight.py 36
(61 together; tools/sim/actor_632_test.py:214 fences services at 61 and scenes at 792: both match my counts).
`self.pack` in engine/purchase_writes.py (2 hits) is that file's own attribute (purchase_writes.py:216, 328), not the
scene's property. `self.place` is the scene property of section 0; every use is in a scene mixin.

Other spellings of "the one player" (COUNTED, same style, scenes/ and engine/ only):
- `\bload_player\(`: scenes 7, engine 18, storage 5. `\.load_player\(\)` with no id: scenes 4, engine 12, storage 3.
- `\bcombat\.player\b`: engine 35 (engine/combat.py 21, bosses.py 7, summons.py 2, techniques.py 2, combat_perks.py 1,
  parley.py 1, relics.py 1), scenes 0.
  `combat.player` is the first player fighter (engine/combat.py:500-503, READ).
- `\bws\.acting\b`: scenes 269, engine 109, llm 1. `\bplayer_of\(` in llm: 1.
- `\.characters\(\)`: scenes 10, engine 12, storage 2 (storage/invariants.py:38, 55). Files in engine/ scenes/:
  engine/brief.py, ferry_order.py,
  invitations.py, mentor.py, presence.py, public_identity.py, quarry.py, road_rescue.py, situation_parts.py, truth.py;
  scenes/banter_actions.py, contract_dialogue.py, mentor_actions.py, seat_speech.py, shared_road.py, world.py (COUNTED:
  `grep -rln "\.characters()" --include=*.py engine scenes services llm ui`).
- The string `"player"` as a literal: scenes 12, engine 87, services 5, storage 12, llm 4, npc 6, core 1 (COUNTED,
  `"player"`). The default character id is "player" (core/models.py:257, READ).
- Where `self.player` is assigned (READ, COUNTED with s07_attrs.py): scenes/world.py:110 (constructor), 801 (run_pulse),
  2134 (asked_operation, puts back a snapshot), 2449 (give_back), 2906 (reload_after_rollback),
  scenes/arc_actions.py:903
  (drop_prisoner). Each of the four reloads is `self.store.load_player()` with no id, which reads the store's bound slot
  (storage/campaign.py:709-716, `slot = self.active_player_slot if who is None else who`).

### Tables

Table 1a: files with a hit for any pattern other than player_of( (54 files). Columns are the exact patterns of
section 1.

| file | self.player | self.acting | self.pack | self.place | ws.player | player_of( | .player.character |
|---|---|---|---|---|---|---|---|
| engine/actor.py | 1 | 0 | 0 | 0 | 0 | 1 | 1 |
| engine/entities.py | 0 | 0 | 0 | 0 | 6 | 0 | 3 |
| engine/events.py | 0 | 0 | 0 | 0 | 28 | 2 | 9 |
| engine/features.py | 0 | 0 | 0 | 0 | 4 | 2 | 0 |
| engine/hunt_opening.py | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| engine/matters.py | 0 | 0 | 0 | 0 | 16 | 1 | 3 |
| engine/moment_prompts.py | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| engine/moments.py | 0 | 0 | 0 | 0 | 7 | 3 | 1 |
| engine/obligations.py | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| engine/purchase_writes.py | 0 | 0 | 2 | 0 | 0 | 3 | 0 |
| engine/reactions.py | 0 | 0 | 0 | 0 | 11 | 4 | 0 |
| engine/situation_parts.py | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| engine/stakes.py | 0 | 0 | 0 | 0 | 6 | 0 | 1 |
| engine/stay.py | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| engine/truth.py | 0 | 0 | 0 | 0 | 15 | 4 | 0 |
| scenes/arc_actions.py | 39 | 36 | 0 | 0 | 0 | 15 | 4 |
| scenes/audit_actions.py | 6 | 17 | 1 | 2 | 0 | 1 | 1 |
| scenes/banter_actions.py | 30 | 5 | 0 | 10 | 0 | 3 | 3 |
| scenes/camp_actions.py | 14 | 10 | 0 | 6 | 0 | 2 | 10 |
| scenes/check_actions.py | 13 | 15 | 0 | 3 | 0 | 3 | 6 |
| scenes/combat_scene.py | 0 | 0 | 0 | 0 | 25 | 4 | 11 |
| scenes/dungeon_actions.py | 27 | 4 | 0 | 0 | 0 | 3 | 1 |
| scenes/encounter_watch.py | 0 | 1 | 0 | 1 | 0 | 7 | 0 |
| scenes/exit_actions.py | 10 | 1 | 0 | 0 | 0 | 1 | 0 |
| scenes/explore_actions.py | 4 | 0 | 0 | 2 | 0 | 0 | 1 |
| scenes/field_actions.py | 36 | 58 | 6 | 9 | 0 | 19 | 11 |
| scenes/gear_actions.py | 1 | 5 | 0 | 0 | 0 | 3 | 1 |
| scenes/guild_actions.py | 54 | 44 | 9 | 5 | 0 | 15 | 13 |
| scenes/hunt_actions.py | 0 | 0 | 0 | 1 | 0 | 5 | 0 |
| scenes/inventory_actions.py | 48 | 64 | 27 | 13 | 0 | 18 | 14 |
| scenes/law_actions.py | 27 | 53 | 0 | 6 | 0 | 19 | 8 |
| scenes/listening.py | 0 | 1 | 1 | 0 | 0 | 1 | 0 |
| scenes/mentor_actions.py | 27 | 39 | 0 | 6 | 0 | 31 | 4 |
| scenes/mount_actions.py | 15 | 3 | 0 | 0 | 0 | 2 | 1 |
| scenes/orenna_actions.py | 44 | 0 | 0 | 0 | 0 | 0 | 6 |
| scenes/part_actions.py | 3 | 36 | 0 | 7 | 0 | 17 | 2 |
| scenes/party_actions.py | 45 | 24 | 0 | 9 | 0 | 17 | 8 |
| scenes/passive_hooks.py | 10 | 13 | 0 | 1 | 0 | 7 | 3 |
| scenes/pastime_actions.py | 3 | 9 | 0 | 2 | 0 | 5 | 0 |
| scenes/plan_repairs.py | 2 | 2 | 1 | 2 | 0 | 2 | 1 |
| scenes/property_actions.py | 19 | 3 | 0 | 7 | 0 | 1 | 3 |
| scenes/quest_handover.py | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| scenes/quest_site.py | 0 | 15 | 0 | 0 | 0 | 4 | 0 |
| scenes/quirk_actions.py | 39 | 4 | 0 | 10 | 0 | 0 | 4 |
| scenes/road_actions.py | 27 | 29 | 1 | 4 | 0 | 11 | 4 |
| scenes/shop_actions.py | 14 | 45 | 1 | 2 | 0 | 11 | 4 |
| scenes/spell_actions.py | 9 | 8 | 5 | 0 | 0 | 1 | 7 |
| scenes/spoken_commitment.py | 0 | 0 | 0 | 1 | 0 | 3 | 0 |
| scenes/standing_actions.py | 9 | 17 | 0 | 0 | 0 | 10 | 2 |
| scenes/stats_actions.py | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| scenes/training_actions.py | 14 | 7 | 0 | 0 | 0 | 0 | 9 |
| scenes/trial_actions.py | 8 | 4 | 0 | 1 | 0 | 4 | 2 |
| scenes/work_actions.py | 4 | 12 | 0 | 0 | 0 | 5 | 1 |
| scenes/world.py | 189 | 298 | 1 | 47 | 2 | 79 | 39 |

Table 1b: files whose only hit is `player_of(` (72 files; file:count, sorted by path):

engine/act.py:23, engine/arrival_people.py:2, engine/battlefield_builder.py:1, engine/combat_perks.py:12,
engine/court.py:4, engine/crossings.py:4, engine/deed_marks.py:1, engine/encounter_prose.py:1,
engine/folio_seal.py:2, engine/improv_material.py:1, engine/invitations.py:5, engine/magic_sense.py:2,
engine/markers.py:8, engine/mercy.py:4, engine/notes.py:1, engine/object_work.py:2, engine/objects.py:1,
engine/observation_answers.py:3, engine/outcome_prose.py:1, engine/owned_act.py:1, engine/physical_placement.py:3,
engine/presence.py:6, engine/public_identity.py:1, engine/quarry.py:5, engine/quarry_evidence.py:9,
engine/registered_opening.py:2, engine/road_aid_writes.py:3, engine/road_relief.py:2, engine/road_rescue.py:9,
engine/ruling.py:10, engine/shared_support.py:1, engine/targets.py:1, engine/world_improv.py:5,
scenes/agreement_reader.py:1, scenes/character_controls.py:1, scenes/checkout_choice.py:1,
scenes/compound_routing.py:1, scenes/compound_turn.py:5, scenes/contract_dialogue.py:2,
scenes/contract_physical.py:1, scenes/contract_ruling.py:1, scenes/contract_turn.py:1,
scenes/counter_occurrence.py:1, scenes/custody_give.py:2, scenes/custody_return.py:2, scenes/declaration_play.py:3,
scenes/deed_first.py:1, scenes/inference_frame.py:3, scenes/investigation.py:1, scenes/journey_sequence.py:2,
scenes/local_journey.py:7, scenes/lodging_agreement.py:11, scenes/material_declaration.py:4,
scenes/object_inspection.py:5, scenes/pack_observation.py:1, scenes/physical_request.py:3,
scenes/placement_pilot.py:1, scenes/placement_play.py:1, scenes/purchase_declaration.py:1,
scenes/purchase_proposal.py:1, scenes/road_reading.py:1, scenes/route_policy.py:2, scenes/scoped_journey.py:2,
scenes/seat_speech.py:1, scenes/shared_road.py:1, scenes/spoken_destination.py:2, scenes/support_actions.py:2,
scenes/support_axis.py:2, scenes/support_inference.py:4, scenes/typed_market.py:6, scenes/witness_confidence.py:1,
scenes/work_barter.py:5

Totals over scenes/ engine/ ui/ storage/ (all 7 columns): | TOTAL | 793 | 883 | 55 | 158 | 128 | 579 | 204 |

## 2. docs/design/45_multiplayer_revised.md section 2: the rules, one line each (READ, lines 96-329)

Approved by the owner 2026-11-24 (45:98). The eight rules (45:144-155), then what each says in a line:

1. The brief says whose each thing is: every feature's brief names the owner of each thing it stores, counts or shows
   (a character, the scene, the turn, a place, a person, a fight, the campaign, the process, one call); "the player's"
   is not an owner (45:157-160).
2. Take the id, and hand it on: engine code is handed a character or fighter id and asks `ws.player_of(id)`, never
   `store.load_player()` for "the" player, never reads `ws.player` in engine/, never uses `combat.player` or a side to
   mean the human; scenes/ code reads `self.player_of(self.acting)`; an id that does not resolve is an error; only a
   missing id may fall back to the one player (45:164-173). An id taken and dropped is the fault; a call to an older
   id-less function is named in the brief, and the feature either gives it the id or pins what a second character gets
   (45:175-183). Fences: actor_632 counts `self.player` in scenes/ and services/ (may only fall); acting_character_630
   holds per-file counts of `ws.player` and `combat.player` in engine/ (45:189-195).
3. What is saved or recorded says whose it is: no new row or key that silently means "the player's"; a character's data
   holds the character's id; offers and questions are read with `who=` and never `find`; a new row of the turn's record
   carries `of`; a fight row carries `by` and `on`; a time kept says whose clock; new code reads time via `self.minutes`
   (45:202-213).
4. What someone knows is kept by character id: a map or list by id on the thing known, never a new bare flag on a world
   row, never a name where an id belongs; the world's own facts ("somebody answered") stay the world's (45:226-230).
5. No state on a module: new state goes in the turn's registers, the actor's caches or the save; an unavoidable module
   name is declared in engine/owned.py with its true scope; a scene never installs a callback into a module
   (45:238-240).
6. A view is built for a viewer's id: the builder takes the viewer's id, finds the viewer once at its top, uses it for
   every part, and changes nothing it reads (45:249-251).
7. New words add nothing to the debt: a new fight line goes through `who()`, `whose()`, `vb()`; a new result line is
   drafted verb first with no subject (45:260-264).
8. The second case is a second character: the test gives two characters different state, runs the code for the one
   who is
   not the scene's own, and checks what it read, what it wrote and that the scene's own is as it was (45:282-290). The
   harness ways: `simlib.stood_beside`, `simlib.two_characters`, a fight given a second character; renaming the lone
   character is not this case (45:291-306).

"Already rules, unchanged" (45:312-317), four lines: dice come from the bound actor's streams; a new model call is made
before its transaction through the gateway; time is written only by the actor's clock; output goes through the channel.

## 3. The scene object's own state (scenes/world.py)

COUNTED with s07_attrs.py: a line-by-line regex for `self.NAME =`, `self.A, self.B =`, `self.NAME +=`, `|=`, `-=`
and annotated assignments, comments cut off at `#`, over all of scenes/world.py. Result: 90 distinct names are assigned.
51 of them are set in `__init__` (scenes/world.py:102-168; the regex over lines 102-168 gives 51; `actor` is set only
when a `context` is given, line 108-109). The other 39 are set elsewhere in the file. Declarations of every one of these
live in engine/actor.py: FIELDS (the turn's fields, actor.py:82-117), ATTRS (actor.py:136-162, each with a home VIEW =
one character's, or SCENE = shared by everyone in the scene) and OPENING (actor.py:182-). Those declarations are a
statement of intent ("where it belongs once a scene is split for several characters", actor.py module docstring); my
"scope" column below is what I read the code do, and the declared home is a separate column.

Not names set by plain assignment (so not in the 90): the properties `acting`, `player`, `place`, `minutes`,
`party_service`, `pending_clarify` (world.py:3269-3281), and the descriptors installed for FIELDS by
`actor.install(WorldScene)` (world.py:7052; engine/actor.py `TurnField`). The turn's fields read and write the actor's
TurnContext (engine/actor.py:249-290 TurnContext, 516-540 TurnField), so they are per actor. Scope words used below:
campaign, place, character
(this scene's one character), turn (reset every line or kept across lines, but on the actor's TurnContext).

Top 40 by `\bself\.NAME\b` uses across scenes/ (COUNTED; ranks 40 to 43 tie at 7 uses: wildlife_at, pending_check,
active_deed, _purse_at; the script's tie order put wildlife_at in). "uses" columns: world.py / all of scenes/.

| attribute | uses w / scenes | declared (engine/actor.py) | scope READ | evidence |
|---|---|---|---|---|
| store | 288 / 846 | ATTRS ONCE SCENE :160 | campaign | world.py:105 `self.store = self.session.store`; guests pass `session=self` (session.py:130) |
| player | 189 / 792 | none (property) | character | world.py:202-210; reloaded from the bound slot at 801, 2134, 2449, 2906 |
| world | 186 / 558 | ATTRS ONCE SCENE :160 | campaign | world.py:106 `self.session.world` |
| present | 69 / 169 | ATTRS SAVED SCENE :158 | place | world.py:713 `presence.townsfolk(self, self.acting, self.residents, ...)`; reread 2134 |
| combat | 67 / 125 | ATTRS SAVED SCENE :157 | campaign (one fight row) | one kv key "combat", no character in it (campaign.py:1074-1077); set 629, 1366, 6647 |
| partner | 61 / 96 | ATTRS ROLLED SCENE :143 | character | saved in the talk row `talk:{row}` (campaign.py:802-810); set 2411 with `stance` |
| rng | 22 / 75 | ATTRS KEPT VIEW :149 | turn (per input) | assigned once, world.py:162; each input reseeds streams (world.py:1696-1701) |
| halted | 28 / 54 | FIELDS KEPT :115 | turn (kept across lines) | actor.py:112-113 comment; 18 assignments in world.py |
| step | 11 / 50 | FIELDS ROLLED :107 | turn | "the plan's step, while one is" |
| residents | 19 / 36 | ATTRS SAVED SCENE :158 | place | world.py:789, 812 `store.load_npc(i) for i in here.residents` |
| wildlife | 19 / 31 | ATTRS ROLLED SCENE :143 | character (declared scene) | hunt_actions.py:31-32; OPENING says "the character's current hunt"; PlayerState.hunt "for this character" (campaign.py:100) |
| recent_narration | 21 / 28 | ATTRS ROLLED SCENE :143 | character | world.py:388-389 `save_story` writes `story:{row}` (campaign.py:1104-1115) |
| buffering | 21 / 23 | FIELDS LINE ROLLED :111 | turn | "several actions told in one passage" |
| last_spoken | 14 / 22 | ATTRS ROLLED SCENE :143 | character | a field of the talk row (world.py:2321-2322) |
| input_count | 15 / 21 | FIELDS LINE :103 | turn | world.py:1700 `(meta.steps, meta.story_steps)` |
| session | 14 / 18 | ATTRS ONCE SCENE :160 | campaign | world.py:104; one CampaignSession shared by every scene (session.py:130) |
| actor | 3 / 18 | ATTRS ONCE VIEW :161 | character | made on first ask (engine/actor.py:`actor_of`); one per scene |
| pending | 17 / 17 | FIELDS KEPT :114 | turn (kept across lines) | declared in the "kept across lines and failures" block (actor.py:112-117) |
| last_text | 13 / 17 | ATTRS KEPT VIEW :147 | character (this scene) | "the line last typed"; set at 2667, 2692, 3327 |
| line_failed | 16 / 16 | FIELDS LINE :86 | turn | "the player's [operations] that did not stand" |
| let_go | 14 / 16 | FIELDS LINE ROLLED :104 | turn | "the question the line left unanswered" |
| weight_hint | 4 / 14 | ATTRS ROLLED VIEW :138 | character | world.py:933-935 set on entering a place |
| last_failure | 14 / 14 | FIELDS KEPT :116 | turn (kept across lines) | world.py:163 init, 1873-1890 |
| convo | 12 / 14 | ATTRS ROLLED SCENE :143 | character | `lines` of the talk row (world.py:2320-2322) |
| catalog | 10 / 14 | ATTRS ONCE SCENE :160 | campaign | constructor argument (world.py:102, 107); main.py:198 passes one |
| decision | 2 / 13 | FIELDS LINE ROLLED :102 | turn | "what the engine decided for the line's reply" |
| line_ops | 12 / 12 | FIELDS LINE :85 | turn | init 131 |
| dropped_steps | 8 / 12 | ATTRS OUTSIDE VIEW :153 | turn (the line's reading) | set 3399, 5033 |
| stood | 10 / 10 | FIELDS LINE :101 | turn | "how the input stood" |
| _wrote_turn | 9 / 10 | private; OPENING FORGOTTEN | turn | world.py:2685 comment: set inside the operation so a rollback takes it back |
| queued_buffs | 9 / 9 | ATTRS ROLLED VIEW :138 | turn (the line's own) | OPENING FORGOTTEN: "every line sets it afresh" |
| passages | 9 / 9 | FIELDS LINE :88 | turn | init 134 |
| interpret_calls | 9 / 9 | FIELDS ROLLED :110 | turn | set 3328 |
| pending_clarify | 6 / 8 | not declared (property) | character | world.py:3270-3281 reads and writes `store.load_question(self.acting)` |
| moves | 8 / 8 | ATTRS ROLLED SCENE :143 | character | `moves` in the talk row (world.py:2322) |
| line_text | 7 / 8 | ATTRS OUTSIDE VIEW :153 | turn | set 2726, 3400, 3692, 5003 |
| last_crash | 8 / 8 | FIELDS LINE :84 | turn | world.py:124 init |
| collecting | 8 / 8 | FIELDS LINE :92 | turn | set 1460, 1464 (input's start and end) |
| accepted_deeds | 8 / 8 | FIELDS LINE :97 | turn (per character) | actor.py:97 comment "(c175) this character's pre-routing plan" |
| wildlife_at | 3 / 7 | ATTRS ROLLED SCENE :143 | character | hunt_actions.py:32, 47; OPENING IN_SAVE with wildlife |

Count of my scope reading over these 40: campaign 5 (store, world, session, catalog, combat), place 2 (present,
residents), character 12 (player, actor, partner, wildlife, wildlife_at, recent_narration, last_spoken, convo, moves,
last_text, weight_hint, pending_clarify), turn 21 (the rest). Where the declared home disagrees with what I read:
`wildlife` and `wildlife_at` are declared SCENE (actor.py:143) and OPENING says IN_SAVE "the character's current hunt"
(actor.py:243); the talk names `partner convo last_spoken moves stance` are declared SCENE and are saved per character
in `talk:{row}`; `recent_narration` is declared SCENE and saved per character in `story:{row}`. Both are as READ above.

The other 50 names (COUNTED with s07_rest.py: each name looked up as a whole word in the FIELDS, ATTRS and OPENING
blocks of actor.py):
- 12 are turn FIELDS (declared TURN): active_deed, unshown_ops, plan_now, line_untold, waiting, remarks, own_steps,
  line_world_failed, silent, line_plan, last_budget, ran.
- 12 are ATTRS home VIEW: pending_check, pending_beats, sneaking, fight_text, first_arrival, revisit, broken, to_menu,
  exits_due, craft_boost, last_interpret, recovered_at_load.
- 4 are ATTRS home SCENE: stance, visitors, recently_fled, crash_after_commit.
- 22 are private (leading underscore), each with a row only in OPENING (a cache, set and spent inside a line, or remade
  on open): _purse_at, _asked_place, _trail, _routine_here, _hire_last, _question_let_go, _framed_here, _banter_due,
  _shown_here, _people_missing, _live, _following, _conversation_origin, _talk_saved, _stood, _looking, _handed_in,
  _framed_hires, _door_loc, _doing_changes, _back, _arrival_lines.
Module state the constructor installs: `phantoms.use(lambda: active_scene().creatures_here())` and
`purse.use(lambda: active_scene().purse_moved())` where `active_scene = self.session.acting_scene` (world.py:154-158;
READ). `acting_scene()` picks the scene by the actor bound on the thread (engine/session.py:161-168), so the callbacks
resolve to whichever actor is bound; they are module-level hooks all the same.

## 4. Saved state: per character, per place, per campaign (READ)

Storage layout: sqlite file with tables `kv` (key, json), `places`, `npcs`, `npc_memory`, `event_log`, `entities`
(storage/campaign.py:213-250), `players` (storage/playerstable.py:26), the world's `threads`, `deeds`, `news`,
`effects` (storage/worldtables.py:26-31), `input_outcomes` (storage/input_outcomes.py:11), `action_steps`
(storage/action_programs.py:27), `contract_pages` (storage/contract_pages.py:8). Models: PlayerState (campaign.py:86),
PlaceState (campaign.py:63), CampaignMeta (campaign.py:46) in storage/campaign.py; Character, Item, Companion, KeyItem,
Entity in core/models.py; NPC, Memory, Regard in npc/models.py.

| record | where | scope | evidence |
|---|---|---|---|
| a character's sheet and everything of theirs | table `players` (character_id PK, place, json) = PlayerState | character | playerstable.py:26; the first character's row id is the Character.id default "player" (core/models.py:257) |
| PlayerState fields: location, spot, delve, road, party, quests, stash, reputation, heat, standing, mounts, hunt, trial, mentor, orenna, guild_rank, prisoners, homes, visited | inside the player row | character | storage/campaign.py:86-136 |
| Character fields: attributes, actives, inventory, equipment, coins, companions, health, last_rest, deaths | inside the player row | character | core/models.py:256-317 |
| the conversation under way | kv `talk` (`talk:{row}` for a non-first character) | character | campaign.py:802-810, key by `character_key` 1104-1107 |
| the story shown so far | kv `story` (`story:{row}`) | character | campaign.py:1109-1115 |
| open question | kv `question` (first character's or the owner's) and `pending_question:{who}` | character | campaign.py:851-880 |
| act rulings, act pending, fall warned, notes shown | kv, a dict by character id | character | campaign.py:602-627 (docstrings say "by character id") |
| an input's receipt | table `input_outcomes` PK (character_id, request_id) | character | input_outcomes.py:11-17 |
| what a person makes of each character | NPC.regard: dict by character id (trust, met, knows_as...) | character on a person | npc/models.py:42, 158 |
| what a person remembers | table `npc_memory` (npc_id, ...); Memory.subject default "player" | person; subject is a character id | campaign.py:214-216; npc/models.py:27 |
| recognised personas, possession givers | NPC fields keyed by character id | character on a person | npc/models.py:148-159 |
| a place's state: ground, marks, board, locks, bodies, memory, moment, chalk doors | table `places` (id, json) = PlaceState | place | campaign.py:63-83, 240 |
| a person's record | table `npcs` (id, location, ...) = NPC | person (has a `location`) | campaign.py:241-250 |
| who came looking | kv `visitors`: one list of rows, each holding its place | campaign (one row; rows carry a place) | campaign.py:813-819; doc 45:219-221 |
| the fight | kv `combat`: one row, no character in the key | campaign | campaign.py:1074-1077 |
| the clock, day, turn, steps, seed | CampaignMeta, kv `campaign` | campaign (one clock) | campaign.py:46-57, 493; `Clock` reads `store.meta.minutes` (actor.py:269-289) |
| the world's matters, deeds, news, effects | tables threads, deeds, news, effects; a deed row has an `actor` column from `by` | campaign (deeds name an actor) | worldtables.py:26-31 |
| event log | table `event_log` (seq, minute, kind, actor, target, text, data) | campaign, rows name an actor | campaign.py:220-228 |
| registry of hires, captives, companions, corpses, ferries | table `entities` (ref, kind, state, place, owner, deadline) = Entity | campaign, with `owner` and `place` columns | campaign.py:229-238; core/models.py:321-340 (owner comment: "'player' while it is the player's") |
| dungeons, arcs, discoveries, invitations, quarry evidence, legendaries, deferred calls | kv, one key each, no character in the key | campaign (what rows hold inside was not read) | campaign.py:588-651, 888-892, 1060-1068 |
| the turn's operation record and presentation | kv `operations`, `presentation` | campaign (one record) | campaign.py:898-1011 |
| the telling's memory | kv `telling` | campaign | campaign.py:824-838 |
| action programs, contract pages | tables `action_steps`, `contract_pages` | not read beyond the DDL | action_programs.py:27, contract_pages.py:8 (GUESSED: character-scoped, by the c1xx names) |

Store selection by character: `character_rows(actor_id)` sets a contextvar `_player_row` (campaign.py:324, 661-674);
`load_player()` and `save_player()` with no id use that slot (709-716, 737-). Slot FIRST is the first character even if
renamed (campaign.py:661-664; playerstable.py:21).

## 5. The turn (READ unless marked)

Where `self.acting` is set and changed:
- It is never assigned in game code. It is a getter only (scenes/world.py:195-200), no setter (COUNTED: `grep -n
  "acting.setter" scenes/world.py` gives 0). It equals `actor.player.character.id` (engine/actor.py:396-398).
- It would change only if the actor's `player` record were swapped for another character's. The six assignments to
  `self.player` (section 1) each put the same slot's record back (`store.load_player()`), so in play it never changes.
- Tests assign `scene.acting = ...` in tools/sim/gear_generation_c133_test.py:111 and `ws.acting = "friend"` in
  tools/sim/witness_ruling_c158_test.py:181 (COUNTED: `grep -rnE "\.acting\s*=[^=]"` over tools/ gives these two).
  On a real
  WorldScene that assignment would raise (property without setter); whether those two use stubs was not read (GUESSED).
- `scenes/combat_scene.py:810, 1211` read `getattr(ws, "acting", "")` for the fight's viewer and acting fighter.
- Entries are bound to the actor: `@actor.bound` wraps an entry (open_world, run, turn, handle, command, the pulse) and
  binds the scene's ActorContext in a contextvar for its duration (engine/actor.py:462-486 `bind`, 489-498 `bound`;
  9 uses of
  `@actor.bound` in world.py, COUNTED). `actor.who()` returns the bound actor's character id (actor.py:453-459).
- The first character's actor shares the process registers, caches and prefs (actor.py:370-372, 384-387); a guest's is
  built with its own `Registers()`, `Caches()` and its own dice (actor.py:390-394).
- Who binds the store's slot: `character_rows` callers (COUNTED, `grep -rn "character_rows("`):
  engine/ferry_order.py:142,
  engine/folio_seal.py:79 and 238, engine/session.py:127, engine/shared_support.py:154, scenes/world.py:1484, 1487,
  1824,
  1840. The turn's commit saves the story under `character_rows(mover)` (world.py:1824-1842).
- A turn is `turn(text)` (world.py:2645): `with self.input(text, "line")` -> `ledger.begin()` -> operations; the line
  runs for `self.acting` (for example `store.load_question(self.acting)` at world.py:2680, 2687). `received_input`
  (world.py:1491) and `input_outcomes` key an input by `character_id` and `request_id`.

Can two characters act in one round today?
- In the game as built: no. main.py:198 makes one scene. A fight built by the game has one player fighter
  (scenes/combat_scene.py:347-349 passes no `characters`). `RoundIntent.of` leaves `actor` empty, so
  `round()` plays `f.player`, the first player fighter (services/fight.py:95-127, 515-516).
- The shape for more: `Combat.player_fighters()` returns every fighter in `players` (engine/combat.py:505-509); the
  fight
  service's `characters` list and `cast()` give one player fighter per character (services/fight.py:192-224, 351-356);
  `waiting_for()` names a player fighter that still has an action to choose (combat.py:515-517) and only the "defer"
  move
  sets it (services/fight.py:620). 24 test files set a second character on a fight (COUNTED: `grep -rl
  "\.characters = \|characters=\[" tools/sim`).
- Two scenes over one campaign: `session.scene(...)` builds them and tests drive them (section 7); I found no game code
  that gathers inputs from several scenes or orders them into a round (COUNTED: `_guests` appears only in
  engine/session.py:85, 140, 149; `acting_scene` only in session.py:161, reactions.py:65, world.py:155).
- Presence code reads `ws.characters()`, which is one character (world.py:2311-2313), for example engine/presence.py.

The four files (READ: the module docstring and the def list):
- engine/party.py (482 lines): "The party: adventurers the guild sends with you. Pure rules": roster, fees, ranks,
  promotion, mourning, memory, mood, pronouns, relations between hires, and `fighter(member)` building a combat Fighter
  from a hire's dict (party.py:303). The hires are rows in the one player's `PlayerState.party` (campaign.py:114).
- engine/party_director.py (269 lines): decides which of the companions present get the floor after a Beat (idle,
  pressing, grave, deed, said) and whom each answers; pure, takes the member dicts and an rng. "The player" is the one
  addressed (party_director.py:23-30); no character id in its signatures (COUNTED: `grep -n "actor\|who"` gives none
  in code lines).
- scenes/party_actions.py (1240 lines): mixin `PartyActions`: hire and dismiss at the guild hall, direct hires, show the
  party pane, talk to a hire (`hire_turn`, `hire_followup`), tend after a fight; the changes go through
  `self.party_service` = `PartyService(self.actor, ...)` (world.py:255-259; services/party.py:1-40). It uses
  `self.player` 45 times and `self.acting` 24 times (table 1a).
- scenes/part_actions.py (1102 lines): despite the name it is about parts of a place (features): go to a part, go
  deeper, search where you stand, inspect an object or a private record (part_actions.py:1-8, 352-). It is not about
  characters parting. It uses `self.acting` 36 times, `player_of(` 17, `self.player` 3, and writes ledger rows with `of`
  and `visible_to` (part_actions.py:787, 894, 1030).
Also in the tree and about several characters (READ heads): services/party.py is the party's mechanics over the actor's
record; scenes/seat_speech.py (101 lines, c209) lets a character hear another character's words at a shared station and
lists `ws.store.characters()` at the same station (seat_speech.py:11-26); scenes/character_controls.py (74 lines, c114)
builds a character's buttons from `scene.player_of(who)`.

## 6. Ledger rows: the fields `of` and `visible_to`

The ledger is engine/ledger.py. Rows are plain dicts built by `ledger.add(kind, facts, **fields)` (ledger.py:87-107);
neither field is declared; any keyword is stored. COUNTED: `grep -rn "ledger.add" --include=*.py engine scenes services
llm` gives 62 lines in 27 files. `of` is passed at the 28 sites below; the other add calls pass no `of`.

`of` writers (READ, each site):
- engine/purse.py:164 (every coin row: paid, received, given; `of=getattr(character, "id", "")`)
- engine/road_rescue.py:181
- engine/observation_answers.py:161 and 249 build `stamp` / `beat.sighting` dicts holding `of=viewer`; added at :357
  (`ledger.add("happened", **beat.sighting)`)
- engine/ledger.py:125 (`mark_wait_shown` copies `of=row["of"]` onto a new row)
- scenes/camp_actions.py:524
- scenes/check_actions.py:135 (with `visible_to`)
- scenes/custody_return.py:351
- scenes/encounter_watch.py:78, 157, 172, 195, 207, 252
- scenes/guild_actions.py:733
- scenes/hunt_actions.py:25, 44
- scenes/inventory_actions.py:816 (via `receipt`, only when `held` is not None; built at 815) and 1078
- scenes/part_actions.py:787 and 1030 (1030 also with `visible_to`)
- scenes/party_actions.py:1230 (via `receipt`, only when `scoped`; built at 1229)
- scenes/physical_request.py:326 (`of=request.actor`)
- scenes/route_policy.py:59 (`of=program.actor`, with `visible_to`)
- scenes/world.py:2868 (`refuse_for`, `of=actor_id`, plus `visible_to` when private or compound), 2899 (`failed`),
  5539, 6592, 6858
Not ledger rows though they carry an "of": the remark dict `{"speaker", "fact", "of", ...}` (world.py:5976, read at
6017) and the shown-narration dicts in camp_actions.py:511, 523.

`of` readers (READ, each site; all compare with a character id):
- engine/act.py:107; engine/encounter_prose.py:184, 195; engine/observation_answers.py:113, 130, 196, 209
- engine/outcome_prose.py:129, 143 (default is the actor), 173, 175 (default is the actor)
- engine/interpreter_context.py:125 (`row.get("of", actor) != actor`: a row with no `of` counts as the actor's)
- engine/road_aid_writes.py:237 (`r.get("of") == op.actor`)
- scenes/compound_turn.py:52, 57; scenes/custody_return.py:108
- scenes/world.py:228 (`purse_moved`, rows of the acting character) and 4880
- engine/ledger.py:125 (`row["of"]`)
No reader of `of` was found in llm/ or ui/ (COUNTED: the grep `get\("of"\)|\["of"\]` over llm ui storage core npc finds
nothing). `told()`, `untold()`, `untold_deeds()` and `decided()` do not filter on `of`.

`visible_to` writers (READ): scenes/check_actions.py:135; scenes/compound_turn.py:181, 189; scenes/part_actions.py:894
(set only when `observing`; that row has no `of`), 1030; scenes/route_policy.py:59; scenes/world.py:2868. Every value is
a list of strings of the form `"character:<id>"`.
`visible_to` readers (READ): engine/ledger.py:172 (`decided(viewer)`: a row without the field is visible to all; a row
with it is visible only if the viewer string is in the list) and engine/interpreter_context.py:125 (skips a row whose
`visible_to` lacks `character:{actor}`). The only caller of `ledger.decided` with a viewer is scenes/world.py:5936,
which
passes `f"npc:{npc.id}"` (a person, so a row with `visible_to` of a character is hidden from every person; COUNTED:
`grep -rn "decided(" engine scenes llm services` shows that one ledger caller). `told()`, `untold()` and
`untold_deeds()` (ledger.py:132-168) do not look at either field (READ).
engine/standing.py:28 and scenes/law_actions.py:48, standing_actions.py:17 matched my pattern only through the name
`visible_town`; they are unrelated.

## 7. Tests in tools/sim about a second character or about self.acting

COUNTED over tools/sim (971 files): 321 files mention `.acting` (`grep -rlE "\.acting\b"`); the focused list is below.
Markers, each a COUNTED regex over the file: SB = `stood_beside` (simlib helper: a second record behind `player_of`;
simlib.py:1128), TC = `two_characters` (simlib.py:1115), GS = `session\.scene\(|_guests|for_guest` (a second scene or
actor on one campaign), RN = `character\.id = "` (the lone character renamed), SA = `\.acting = ` (assigned).
The union is 103 files. The description is the first sentence of each file's module docstring, read by script
(ast.get_docstring), cut at 150 characters; a file with no docstring says so.
Pins and fences not in the union: tools/sim/regard_480_test.py:136-146 pins the sites where an acting id is taken from
the one player (scenes/world.py 1, engine/starts.py 1, engine/mentor.py 1, storage/campaign.py 1, engine/session.py 1,
engine/actor.py 1); tools/sim/actor_632_test.py:214 fences `self.player` counts (`LEFT = {"scenes": 792, "services":
61}`);
tools/sim/rollback_declared_720_test.py and reopen_declared_751 hold every scene attribute to a declaration (doc
45:223).
Not about players though they match the word: expected_guest_c122, guest_threshold_c122 (an inn's guest), and
hunter_guest_creation_c114 (a creation choice).

| test (tools/sim/) | markers | first sentence of its module docstring (READ by script) |
|---|---|---|
| act_ruling_594_test.py | SB | (f594) An act's ruling, asked and kept (engine/act.py; docs/design/02 sections 3, 5 and 8; the reuse rule). One call gives the ruling and its changes, |
| acting_character_630_test.py | SB+RN | (f630) One helper for a character's record by id, and no literal "player" where the character's id is meant (docs/design/20_phase3_plan.md; docs/design/17 M0). |
| action_contract_c208_test.py | GS | (c208) A real conversation and an exact paid wager through the same ordinary input route. |
| actor_632_test.py | SB | (f632) The actor's context and the clock's view (engine/actor.py; docs/design/20_phase3_plan.md). A scene has one actor: the player's record, the dice |
| actor_caches_634_test.py | RN | (f634) The actor's caches (docs/design/20_phase3_plan.md; engine/actor.py Caches). What a scene keeps for the character it plays, between lines, was h |
| actor_reactions_c180_test.py | GS | (c180) Reactions and narrator checks follow the acting character when two scenes share a campaign. |
| addressing_forms_841_test.py | RN | (f841) Addressing's three missed forms, mended in engine/addressing.py for every caller (docs/design/46_blind_play_faults.md, row H3b; found by six bl |
| ally_by_look_853_test.py | SB+RN | (f853) An ally is ordered, and handed things, by whatever the character knows them as (doc 48 row M4, machinery 4). An order found an ally by full nam |
| approach_859_test.py | SB | (f859) Her meeting is one approach, said at the end of the turn that first finds the character in Parth (docs/design/48 row M7, its first commit M7a;  |
| arc_owner_c202_test.py | GS+RN | An uninvolved traveler cannot present another character's quest evidence or collect their reward (c202). |
| authored_knows_861_test.py | SB+TC | (f861) An authored person who is spoken to answers from what their record says they know, and she from where the lesson stands with the one speaking ( |
| authored_person_857_test.py | SB+TC | (f857) Maren's record is authored in data and made when a campaign opens, in no place yet (docs/design/48 row M6b; the owner's decisions in "Who she i |
| belief_row_832_test.py | SB | (f832) A ruling's change of belief is kept as the person's own experience, not as something told (docs/design/42 R6, the gate on measuring the pair, w |
| boss_transcript.py | GS | A full boss fight through the real combat scene, with every prompt the narrator would receive written to a transcript. The model is the scripted stand |
| chalk_door_c119_test.py | GS | (c119) A Chalk Door joins the two real sides of a wall for fifteen game minutes. |
| character_context_c178_test.py | GS | (c178) Five actors in one session keep their runtime state and their selected screens. |
| contested_purchase_c179_test.py | GS | All admitted customers can see one finite lot. One request can acquire it. |
| contract_physical_c209_test.py | GS | (c209) Ordinary objects and doors can support a later, actor-owned observation. |
| declaration_binding_c200_test.py | GS | Wrong argument or trigger cannot authorize the reader's offered effect in either arm (c200). |
| declaration_play_c200_test.py | GS | (c200) A paid declaration has a later, independently playable consumer. |
| declaration_question_c200_test.py | GS | (c200) A numbered answer spends only the terms this actor was shown. |
| deed_history_c175_test.py | GS | (c175) Five characters share a campaign while each keeps their own addressed deeds after reopening. |
| displayed_price_c195_test.py | GS+RN | A displayed shelf-price answer can identify a later reference without creating an offer. |
| feature_observation_c157_test.py | RN | Physical evidence belongs to the character who inspected it, with what the feature said at that time. |
| ferry_order_c200_test.py | GS | (c200) Other seats control their boarding. Holding and releasing have ordinary consumers. |
| first_notes_851_test.py | SB | (f851) A note that teaches a rule is shown once to each character, from a table in data (docs/design/48 row M2a; the owner, 2026-11-25: "What a player |
| first_time_notes_854_test.py | SB | (f854) The first-time notes N0 to N6 are in the table (docs/design/48 row M2b; the owner, 2026-11-25: "What a player must be told to play is the game' |
| floor_shown_842_test.py | SB+RN | (f842) The floor honest (doc 42 step 1h, row H1; docs/design/46 section C): a harm a floor holds shows what it took, and the mentor's floor says who t |
| folio_seal_c200_test.py | GS | (c200) The object's ordinary closure, and the pack that actually supplied its mark. |
| fresh_world_434_test.py | GS | (f434) A fresh world per campaign. main.py loaded one world for the whole session, and five places in the code write a campaign's own places into it ( |
| gear_generation_c133_test.py | SA | Caches, fresh reforge rolls, and enchanter offers use what the actual item can carry. |
| goes_along_852_test.py | SB | (f852) A person goes along with a character by their own choice, present wherever that character is within a range of places (docs/design/48 machinery |
| grounded_inspection_c161_test.py | RN | (c161) A previous inspection supplies its subject. The current words decide what happens to it. |
| hunt_rules_847_test.py | SB | (f847) The first hunt says its rules before the first blow; a way out a fight forbids is refused before the attempt; a line to a bystander is theirs ( |
| improv_material_c187_test.py | GS+RN | An improvised use names whose object it needs and which actual result the page may attest. |
| improvised_effect_c181_test.py | GS+RN | (c181) An act's ruling and source govern lasting consequences, including improvised scenery. |
| interpreter_context_c160_test.py | RN | (c160) A follow-up can refer to this character's recent words and page after a reload. |
| keeper_account_c164_test.py | RN | (c164) Only the holder and an authorized reader can discuss what their entry actually records. |
| lets_go_865_test.py | SB | (f865) "let's go" no longer walks the character to the Greywood for them: a line typed at `hunt` in town is read by the one reader, as every line is.  |
| lodging_guest_c154_test.py | RN | A second guest's normal input, last page and crash recovery belong to their own save slot. |
| lodging_quest_panel_c154_test.py | RN | The game's two quest views show the same actual inn jobs as the worker carries them through town. |
| many_addressees_487_test.py | TC | (f487) Two or more characters to one townsperson: one call, what is said aloud once, then one block for each character, each landing on that character |
| market_click_c131_test.py | SB | A shop click spends once at the price on that buyer's pane, or refreshes the offer. |
| market_customer_c131_test.py | SB+RN | A second shop customer keeps their saved purse and pack through a purchase, sale, rollback and reopen. |
| market_deeds_c176_test.py | SB | Independent market deeds keep their own words, costs and order during an ordinary turn. |
| market_turn_c132_test.py | SB | The buyer's own words and the seller's actual quote authorize a typed shop purchase. |
| mentor_addressed_840_test.py | SB+RN | (f840) Maren takes a line only when it is said to her. (f862) Her reminder of the hunt is gone with `board` leaving the old flow: the old flow carries |
| object_work_c155_test.py | SB+RN | (c155) A physical promise can use only the change the acting character actually made to the bound object. |
| observation_answers_c125_test.py | SB | (c125) The actual observer's answer, including a missing property, survives writing and a reload. |
| own_words_845_test.py | SB | (f845) Goods and coin move only on the line's own words (docs/design/42 step 1h, row H9; doc 46, "H7 as the owner approved it", part 3). |
| owned_act_c187_test.py | GS+RN | A ruling cannot supply the actor's property or pronounce its unrecorded transformation. |
| pack_observation_c190_test.py | GS | An own-pack question gets this actor's actual possessions, including a hand-held object, on the page. |
| page_words_848_test.py | SB | (f848) The turn's record keeps the words the page was given, and every way onto the page passes the screen's gate (doc 42 step 1h, row H11; docs/design/46 section E, "Leaks"). |
| person_need_c100_test.py | SB | (c100) An improvised act reuses a person here, cannot summon someone known elsewhere, and can introduce a stranger. |
| physical_placement_c201_test.py | GS | (c201) A saved relationship follows its two physical supports through the ordinary opening. |
| physical_presence_c177_test.py | SB+GS | (c177) A traveller's actual position governs help with a ruling and the abilities they lend. |
| placed_marker_c151_test.py | SB | A deliberately left sign is observed, carried away and forgotten in normal play. |
| prepared_talk_485_test.py | TC | (f485) The talk read, asked and committed: the model calls a conversation needs (the reply, the profile, the frame, the parting, the work offer read)  |
| private_record_c158_test.py | RN | An issuer's permission opens a particular physical account for its reader. |
| promise_493_test.py | TC | (f493) What the post-D night found, part 1: a townsperson's reply asks what was promised only when what was said may promise something (brief.yaml pro |
| proof_bench_476_test.py | TC | (f476) The proof bench Bundle D is checked with. The store-reading helpers (simlib.remembered, obligation, reset_person, heard_by) find what a person  |
| public_accounts_c122_test.py | RN | (c122) Public accounts keep a deed on one name through changes of clothing and legal settlement. |
| public_identity_c122_test.py | RN | (c122) A creation perk binds a public face to one character and the witnesses who see the change. |
| purchase_dispatch_c182_test.py | RN | Different delegated terms, a missing handler and a side debit on an inquiry via normal player input. |
| purchase_handoff_c197_test.py | GS+RN | A grounded purchase keeps its buyer, goods and price condition through settlement. |
| purchase_pane_c182_test.py | GS+RN | A buyer's open shop distinguishes today's shelf from an offer made to that buyer. |
| purchase_quote_c182_test.py | SB | A shopper can take the seller's exact offer until the shift ends, including across a load. |
| purchase_writes_c182_test.py | RN | A funded purchase commits exactly the goods and price that its shop rule enrolled. |
| quarry_bearing_c121_test.py | RN | (c121) A Ranger keeps one living individual by sight or track, across places, routines and reloads. |
| quest_body_c202_test.py | GS+RN | (c202) A spell at a quest site questions only the body its caster selected. |
| question_deed_833_test.py | SB | (f833) A deed of the player's own typed at an open question lets the question go, by one rule in the turn, and each question says in data what such a  |
| question_lets_go_846_test.py | SB | (f846) What lets a question go is said in data, read by the one function of the turn's question rule (engine/questions.py letting) (doc 42 step 1h, do |
| question_ownership_c181_test.py | RN | (c181) A question, including a legacy question, can be read or cleared only by its character. |
| questions_gone_860_test.py | SB | (f860) The six questions, the reading of a stranger, the walk she led and the old approach's words are deleted (docs/design/48 row M7, its second comm |
| reader_numbers_844_test.py | SB | (f844, doc 42 step 1h row H8) The reader's numbers: each bound once in data, never bent in silence; a length the line never gave is the engine's own;  |
| refused_thing_839_test.py | SB+RN | (f839) A ruling never makes what the same line's step was refused or failed to get (doc 42 step 1h, row H6; doc 46 section A). |
| regard_480_test.py | TC | (f480) What a person makes of each character, kept per character id (GOALS.md, owner's decision 2026-11-03: a townsperson's view of each character is  |
| registered_opening_c183_test.py | GS+RN | Open a registered passage, then inspect it through a second character and a transport retry. |
| remark_850_test.py | TC | (f850) A remark: a person who is present says something about what has just happened, last in the turn (docs/design/48 machinery 1, row M1). Any perso |
| repair_keeps_843_test.py | RN | (f843) The repair keeps the deed (docs/design/42 step 1h, row H7; doc 46, "H7 as the owner approved it"). |
| rollback_declared_720_test.py | GS | (f720) Rollback by declaration: every attribute of the world scene is declared once (engine/actor.py ATTRS) with what a failed operation does with it: |
| screen_handoff_c137_test.py | TC | (c137) A character's accepted input belongs to one screen across a handoff. |
| session_453_test.py | GS | (f453) One campaign's session, born when the save opens and closing everything it owns (engine/session.py). Two campaigns in one process, the shape no |
| shared_actor_c198_test.py | GS+RN | (c198) A prepared physical act and an unrelated operation must respect the persisted acting character. |
| shared_consequence_c198_test.py | GS | (c198) Distinguish a personal roadside improvisation from shared permission to move a load. |
| shared_scene_489_test.py | TC | (f489) The party among themselves: an exchange's system is the same whatever this exchange adds (its own rule, the rule that what they said of themsel |
| signed_862_test.py | SB | (f862) She says something when the character signs the register (docs/design/48 row M9; the owner's decisions in doc 48 "Her first interaction, beat b |
| skip_at_creation_855_test.py | SB | (f855) The first contract can be skipped by one choice at character creation (docs/design/48 row M5; GOALS.md, the owner's first decision: "The tutori |
| slots_836_test.py | SB | (f836) An authored line's bracket is a slot the engine fills from a character's own record, by id, before the model or the player reads it; and no aut |
| spoken_destination_c183_test.py | GS+RN | A character can follow a place a speaker actually named to them on their preceding page. |
| standing_by_863_test.py | SB | (f863) Anyone who answers a line in a fight they are not fighting in is told how it stands and what the game decided they do in it (docs/design/48 row |
| stream_object_581_test.py | GS | (f581) The dice are an object. engine/streams.py's named streams, their key and its snapshot live on a Streams; the module's functions (begin, reset,  |
| support_axis_c199_test.py | GS+RN | An inferred physical mechanism needs this actor's consent to the actual engine projection (c199). |
| support_publication_c199_test.py | GS+RN | Only a delivered physical assessment supplies that actor's next reader with the printed result (c199). |
| talk_owner_c182_test.py | GS+RN | (c182) A follow-up can only refer back to the conversation this shopper heard. |
| targets_593_test.py | SB | (f593) What an act can name, by code (engine/targets.py), and every change it can make (data/rules/changes.yaml). The people here, the parts of the pl |
| town_behind_735_test.py | SB | (f735) The towns a character has stood in hold only places that count as settled, so Word of Recall finds the town behind (the audit's aged-save-2). E |
| transfer_shadow_c166_test.py | SB | (c166) Only committed, actor-visible gifts pair with the terminal page for a silent reader. |
| wage_agreement_c101_test.py | SB | (c101) A spoken job and the action that earns its wage must describe the same agreement. |
| waits_864_test.py | SB | (f864) Someone set down is found again in the town they were set down in (docs/design/48 machinery 3, after f852). The class is every row of kind goes |
| who_acted_629_test.py | RN | (f629) Every log and record of a line names who acted (docs/design/20_phase3_plan.md). The one source is the actor bound while a scene's entry runs (e |
| witness_ruling_c158_test.py | SA | (c158) A witness can act on an attributable account without disclosing the contents of their record. |
| work_consent_c147_test.py | SB | A worker can start the employer's offered task in ordinary words on the terms that actually stand. |

## 8. The 30 functions with the most uses of `self.player`

Method (COUNTED, s07_funcs.py): Python `ast` parses every .py under scenes/, engine/, services/, ui/, storage/. For each
source line the regex `\bself\.player\b` matches, the line is given to the innermost enclosing `def` (a nested function
owns its own lines; a line outside any def goes to "<module>"). Counts are occurrences, not lines. Totals: 854
occurrences in 424 functions (scenes 792, engine 1, services 61: matches the sum of section 1 plus services). The same
script counts `self.acting` and `player_of(` inside the same function (last two columns) so the mix can be seen.
Ties: 26 functions have 5 or more uses, so ranks 1 to 26 are exact; ranks 27 to 30 are four of the 31 functions that
have exactly 4. The spread of functions by their count of `self.player`: 1 use 218 functions, 2 uses 92, 3 uses 57,
4 uses 31, 5 uses 13, 6 uses 8, 7 uses 4, 16 uses 1 (WorldScene.command).

| rank | function | file:line | self.player | self.acting | player_of( |
|---|---|---|---|---|---|
| 1 | WorldScene.command | scenes/world.py:4231 | 16 | 2 | 0 |
| 2 | WorldScene.on_talk | scenes/world.py:5532 | 7 | 38 | 4 |
| 3 | WorldScene.enter | scenes/world.py:898 | 7 | 8 | 2 |
| 4 | GuildActions.on_accept_quest | scenes/guild_actions.py:453 | 7 | 1 | 0 |
| 5 | PropertyActions.show_home | scenes/property_actions.py:29 | 7 | 0 | 0 |
| 6 | WorldScene.interpret | scenes/world.py:4808 | 6 | 21 | 4 |
| 7 | GuildActions.turn_in | scenes/guild_actions.py:684 | 6 | 9 | 2 |
| 8 | WorldScene.maybe_encounter | scenes/world.py:571 | 6 | 8 | 1 |
| 9 | PropertyActions.property_buy | scenes/property_actions.py:82 | 6 | 3 | 0 |
| 10 | QuirkActions.errand_intercept | scenes/quirk_actions.py:416 | 6 | 1 | 0 |
| 11 | PartyService.hire | services/party.py:70 | 6 | 0 | 0 |
| 12 | PartyActions.tend_after_fight | scenes/party_actions.py:1176 | 6 | 0 | 0 |
| 13 | MountActions.mount_command | scenes/mount_actions.py:44 | 6 | 0 | 0 |
| 14 | InventoryActions.on_give | scenes/inventory_actions.py:866 | 5 | 12 | 2 |
| 15 | GuildActions.board_data | scenes/guild_actions.py:133 | 5 | 3 | 2 |
| 16 | GuildActions.on_abandon_quest | scenes/guild_actions.py:521 | 5 | 2 | 1 |
| 17 | WorldScene.place_passage_request | scenes/world.py:4528 | 5 | 1 | 0 |
| 18 | WorldScene.on_move | scenes/world.py:5206 | 5 | 1 | 0 |
| 19 | ArcActions.settle_prisoner | scenes/arc_actions.py:934 | 5 | 1 | 0 |
| 20 | PartyService.dismiss | services/party.py:100 | 5 | 0 | 0 |
| 21 | WorldScene.run_pulse | scenes/world.py:793 | 5 | 0 | 0 |
| 22 | WorldScene.places_data | scenes/world.py:4700 | 5 | 0 | 0 |
| 23 | QuirkActions.persona_details | scenes/quirk_actions.py:62 | 5 | 0 | 0 |
| 24 | OrennaActions.orenna_trail | scenes/orenna_actions.py:160 | 5 | 0 | 0 |
| 25 | DungeonActions.ensure_dungeons | scenes/dungeon_actions.py:17 | 5 | 0 | 0 |
| 26 | ArcActions.give_secret | scenes/arc_actions.py:588 | 5 | 0 | 0 |
| 27 | WorldScene.on_wait | scenes/world.py:6729 | 4 | 14 | 4 |
| 28 | LawActions.settle | scenes/law_actions.py:563 | 4 | 10 | 3 |
| 29 | ShopActions.buy_stock_item | scenes/shop_actions.py:379 | 4 | 9 | 0 |
| 30 | ArcActions.on_hand_over | scenes/arc_actions.py:864 | 4 | 6 | 1 |

## 9. What I did not cover or could not confirm

- Section 1 counts hits per file, not per line, and does not strip comments or strings; a pattern inside a comment is
  counted. ui/ and storage/ have no hit for any of the seven patterns (13 files each).
- Section 3: scope for the top 40 is my reading of declaration plus the lines cited; I did not trace every one of the
  ~1,500 uses. I did not look at attributes assigned in other scene mixin files (scenes/*.py other than world.py); the
  task asked for world.py only. Names set by `setattr(...)` or `self.__dict__[...]` were not searched (actor_of uses
  `scene.__dict__["actor"]`, actor.py:480-486).
- Section 4: what the contents of the kv rows dungeons, arcs, discoveries, invitations, quarry_evidence, deferred hold
  (whether rows name a character) was not read beyond engine/invitations.py's header (an invitation belongs to a host, a
  doorway and faces: c122). action_steps and contract_pages were read only as DDL. The `entities.owner` column's use by
  the engine (who sets it) was not traced beyond core/models.py:336 and doc 45:214-215.
- Section 5: I did not read the whole of turn() or `operation()`; I read where the acting id is derived and bound. I
  did not
  trace `session.begin_turn`/`rollback` for what they save per actor. "No game code gathers inputs of several scenes"
  rests on three greps (`_guests`, `acting_scene`, `attach_scene`), not on reading main.py or ui/ end to end; ui/gui and
  the phone bridge (main.py:201-211, `phone_host`) were not read, so whether a phone seat makes a second scene was not
  checked (GUESSED: no, from the grep that only engine/session.py builds a WorldScene).
- Section 6: `ledger.add` sites were found by line grep; an add call whose keywords come from a variable I did not
  follow (the `receipt`, `stamp` and `beat.sighting` dicts, followed) could hide another `of`. Tools were excluded from
  the writer and reader lists; five tools/sim files mention `visible_to` (COUNTED: `grep -rl "visible_to" tools`):
  deed_history_c175_test.py, interpreter_context_c160_test.py, interview_evidence_c157_test.py,
  route_policy_c186_test.py, shared_road_c198_test.py.
- Section 7: the 103-file union is by marker regex; a test about a second character that uses none of the five markers
  is missed (for example one that builds a second player record by hand). Descriptions are the files' own first
  sentences, not my summary, and I did not open the test bodies.
- Section 8: functions in tools/, llm/, npc/, core/ were not scanned (they hold no `self.player` of the scene kind
  except
  as noted by the section 1 literal counts; GUESSED).
- Did not read: GOALS.md, any other design document, data/ YAML. Doc 45 was read at section 2 only (lines 96-329); every
  doc 45 line number cited above lies inside that range.
