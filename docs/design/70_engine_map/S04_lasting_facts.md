# S04 Lasting facts about a person or a thing, and how fights keep their state

Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (branch codex/trial-62, HEAD 7a91655). All paths
  below
are relative to it. Nothing was run and nothing was changed. Marks: READ (lines read), COUNTED (a search count, pattern
given), GUESSED (inferred, not read). Unless a claim says otherwise it is READ.

Claims dropped for lack of confirmation: 3 (a writer of the party-dict flags "down"/"fallen" that presence.py:33 reads;
whether a stop's `road` dict is also tidied away other than by `leaving_stop`; any reader of `Entity.tags`, which is a
negative finding and is kept below as COUNTED, so 2 real drops plus 1 turned into a negative finding).

Short orientation. There is no single "lasting fact" type. Lasting facts live in about eleven different homes
(section 1). Each home has its own data class, its own end rule and its own readers. A fight keeps its own state in a
separate saved row, and only a small set of things leave it (section 3).

----------------------------------------------------------------------------------------------------------------------
## 1. Every kind of lasting fact: what, data class and field, holder and its id, where saved, how it ends
----------------------------------------------------------------------------------------------------------------------

Where things are saved (all one SQLite campaign file, storage/campaign.py):
- players table: one row per character, json of PlayerState (storage/playerstable.py:1-14, 26). READ.
- npcs table: json of NPC plus index columns (storage/campaign.py:241-247). READ.
- places table: json of PlaceState (storage/campaign.py:240). READ.
- entities table: json of Entity plus columns ref, kind, state, place, owner, deadline (storage/campaign.py:229-238).
  READ.
- world tables threads, deeds, news, effects (storage/worldtables.py:41-45); effects columns kind, place, until, thread.
- kv rows: "combat" (campaign.py:1070-1077), "quarry_evidence" (campaign.py:646-650). READ.

### 1.A Facts of a person (NPC record, npc/models.py NPC, npcs table, holder id = NPC.id)

| Fact | Data class.field | Ends |
|---|---|---|
| gone from the story | NPC.gone (str: how) npc/models.py | never (a reason string); pulse.remove_npc writes it |
| away for a while | NPC.away_until (game minute, -1 none) | time |
| bribed to see nothing | NPC.looks_away_until (minute) | time (law.N look_away_minutes, inventory_actions.py:714) |
| mood | NPC.mood, mood_source, mood_until | time (mood_until); drift fades it, engine/drift.py:126-129 |
| concern | NPC.concern, concern_from, concern_state | cause ending (circumstance.release_concern, circumstance.py:39) |
| motive | NPC.motive, motive_since, motive_done_at, motive_step | achieved or given up |
| protected | NPC.protected (bool) | never |
| hidden objects on them | NPC.hidden (list of dict) | taken |
| held private goods | NPC.possessions, possession_givers | until returned |
| doing | NPC.activity (str) | reassigned by doings.assign; skipped for held ids (doings.py:80-82) |
| regard per character | NPC.regard[character id] -> Regard (trust, met, knows_as, moves) | never; trust moves by step |
| relations to others | NPC.relations[npc id] | never |

All READ in npc/models.py:100-175. Note NPC.activity is also where the c210 road need is written (section 4).

### 1.B Facts of a thing or a person kept in the entity registry (core/models.py:200-215 Entity, entities table)

Entity fields: ref, kind, state, since, deadline, place, owner, tags, links, data, history (core/models.py Entity).
Ref forms: 'hire:<id>', 'captive:<npc id>', 'companion:<id>', 'corpse:<n>' (Entity docstring), plus obl:<id>,
feature:<place>:<slug> (features.py:1-10), goes_along:<npc id> (along.py:25-26), support:..., support_bank:<place>.
State machines are in data/rules/lifecycles.yaml; every move is checked against `moves` (entities.py:199-208 transition)
and published as StateChanged (entities.py:225-227).

| Kind (lifecycles.yaml) | States | Final | Ends by |
|---|---|---|---|
| hire | with, dead, departed | dead, departed | an event (death, dismissal) |
| feature (part of a place) | unseen known explored changed gone | gone | an action |
| captive | escorted held handed_over released escaped ransomed executed dead | all but the first two | action, or a daily chance to escape (lifecycles.yaml captive.escape) |
| goes_along | along waiting parted | parted | an action |
| stock | held sold_out lost released | all but held | sale, theft, situation end |
| offer | offered taken released withdrawn | all but offered | taken, refused, withdrawn |
| obligation | active fulfilled broken released | all but active | kept, broken, let go |
| object | here carried hidden broken destroyed gone | destroyed, gone | an action |

READ lifecycles.yaml:15-80. Also Entity kinds written by code but not in lifecycles.yaml: shared_support, support_bank,
support_carrier (engine/shared_support.py:102-124, 135-139). GUESSED whether entities.problems() covers them (not read).

Obligation families (data/rules/obligations.yaml:8-78): agreement_offer, agreement, shop_quote, work, request, contract,
commitment, bribe, errand. Holder in Entity.links (npc or hire), the character in data.with and in owner while open
(obligations.py:1-10, 38-46). The row ends only with a reason (obligations.close, obligations.py:99-117); a final row
is deleted after keep_days 30 (obligations.trim, obligations.py:163-179; obligations.yaml:78). Entity.deadline exists
as a column but obligations.py never sets it (COUNTED: grep "deadline" engine/obligations.py = 0).

Entity.tags ("a condition and the minute it ends", core/models.py Entity.tags): COUNTED: grep -rnE "\.tags\b" over
engine scenes services storage ui llm returned no reader of Entity.tags (hits were battlefield zones and edges,
  abilities,
items). It is a declared field with no reader found.

### 1.C Facts of a hire or companion (not entities, dicts and models on PlayerState and Character)

| Fact | Where | Ends |
|---|---|---|
| hire wounds hp_frac, hp_at | PlayerState.party[i] dict (core party dicts; engine/party.py:271-281) | mends with time: health_now adds minutes/heal_minutes (party.py:271-273); also healed by items (inventory_actions.py:799-804) and a priest (techniques.py:288-290) |
| hire mana_frac, mana_at | same dict (services/fight.py:1027) | regenerates by hour (party.py:331) |
| hire hungover_until | same dict (quirk_actions.py:328) | time |
| hire commitments (promises) | member["commitments"] list of {text, state, ended, why} (canon.py:173, 215-253) | kept, released (hire_left, hire_died); never by age |
| hire canon buckets possession 10 days, intention 30, moment 1, situation 14 | member[key] (canon.py:170-179) | age in days (BUCKETS "days") |
| hire bond, warned, mood, quirks.deeds_seen | same dict (party.py:188, 209, 281-298) | moves by deeds |
| hire stationed, held_at, down, fallen, active | same dict (presence.py:31-40) | action |
| Companion.fallen, recover_at, dead | core/models.py:226-248 Companion, in Character.companions | fallen ends at recover_at (services/fight.py:331-332); dead ends only by revival (field_actions.py:1043-1049) |
| Character.bound_summon, bound_broken | core/models.py:272-273 | cast again (summons.py:275-292) |

Companion.active = not (fallen or dead) (core/models.py:246-248).

### 1.D Facts of a character (Character and PlayerState, players table, holder id = Character.id, default "player")

| Fact | Field | Ends |
|---|---|---|
| hunger, fatigue | Character.hunger, fatigue (0-100) core/models.py | eat, sleep; shipped OFF: data/rules/needs.yaml:9 `enabled: false` |
| health, stamina, mana | Character.health, stamina, mana (None until first use) | rest, food, healing; written from the fight by FightService.sync (fight.py:951-964) |
| deaths, coins lost | Character.deaths | never (engine/death.py:1-20) |
| gift from a meal | Character.gift dict | cleared in sleep (passive_hooks.py:304-306) |
| named spell cooldown | Character.spell_days[ability id] = minute cast | days (spells.py:403-417) |
| phoenix item cooldown | Character.phoenix_day | days (fight.py:1256-1258) |
| Orenna blessing | Character.orenna_breath (bool) | spent in a fight (fight.py:959-960) |
| tutoring bonus | Character.trained | never found to end (GUESSED) |
| rented room | PlayerState.room, room_until | time (shop_actions.py:351) |
| audience at a door | PlayerState.audiences[place] = minute it shuts | time (court.py:46, 83) |
| free room owed | PlayerState.free_room_day | the day |
| heat (wanted) | PlayerState.heat[town or persona/town] = {heat, day, case, open, assessed, issued} | decays decay_per_day 4 (law.yaml:36; law.py:133-139); a case closes (law.close_case, law.py:238) |
| standing | PlayerState.standing[town][group] = [value, day] | no decay in code read (standing.py:33-45 `value` ignores `day`); a news correction (standing.correct, standing.py:231) |
| outlaw regard | PlayerState.outlaw_rep -100..100 | by deeds |
| reputation | PlayerState.reputation[town] | by deeds |
| confronted | PlayerState.confronted[town] = day guards stopped you | the day (law.py:262) |
| prisoners held | PlayerState.prisoners[npc id] dict | released/handed over (arc_actions.py:776, 900) |
| party mode | PlayerState.party_mode "with" or "hold", party_hold_at | an order |
| quests | PlayerState.quests list | hand in, abandon |
| trial of rank | PlayerState.trial dict | the trial |
| field powers | PlayerState.field dict: camp, haste, edge, shadow, traceless, lit, tether, bless, box, swift, snare, calm, lucky, barter, cd | each has "until" minute (field_actions.py:358, 407, 419, 426, 466, 485, 507) |
| hunt (a trail or sighting) | PlayerState.hunt dict with "foes": Fighter dumps | until found, lost, or fight (hunt_actions.py:6-31) |
| delve | PlayerState.delve dict | leave the dungeon |
| road stop | PlayerState.road dict {id, from, to, aid, hazard, scouted...} | leave the stop (road_actions.py:728-761) |

### 1.E Facts of a place (PlaceState, places table, holder id = place id)
- locks: PlaceState.locks list of {id, name, quality, owner, state, jam, change_day, ward} (campaign.py:81;
  locks.py:22-31).
  Ends: state "open" (law_actions.py:309-413); key stops fitting at change_day (locks.py:50-52). jam rises
  (locks.py:59-61).
- marks, ground items, carcasses, bodies, chalk_doors, moment (until), board (campaign.py:63-83). GUESSED ends per
  field.

### 1.F Facts of the world (world state, effects table; holder = a place or town id, not a person)
- world effect rows {kind, place, value, until, cause, thread, good}: kinds prices, danger, closed, mark
  (pulse.py:866-889).
  Ends: time (`until`), read as live only when until > now (worldstate.effects_at, worldstate.py:10-12;
  worldstate.py:32).
- improvised ones: cause "improvised" (world_improv.py:90-92), only when env DND_IMPROVISED_EFFECT_CHOICES=1
  (config.py:17).
  A closed effect with cause "improvised" is ignored by closed_reason and closed_until (pulse.py:102, 108).
- feature "now" states on a part (Entity.data["now"] = {state: until minute, 0 means until undone})
  (features.py:195-198, 205-241).
  Ends: time or an undoing change (features.py:225-232 spec "undoes"); "shuts" blocks the way (features.py:250-262).
- tide: features.tide(minutes) computed, not stored (features.py:171, 260-262).

### 1.G Facts of a fighter inside a fight (Fighter, Combat; see section 3 for how kept)
Effects are rows (engine/effects.py ActiveEffect, effects.py:49-60): id slot:key, kind, family, slot, source, target,
  until,
left, charges, value, data. Slots: status, buff, curse, ground (effects.py:104).
- Fighter statuses: Fighter.carried.effects rows with slot "status", 33 kinds (data/rules/active_effects.yaml:11-43,
  COUNTED by eye 31 lines of kind slow...hexed; the file header says 33). Ends: `left` ticks down at the fighter's turn
  start (combat.py:3542), removed at 0 (effects.lose), or expiry "fight" for hexed (active_effects.yaml:42); a poisoned
  fighter with fixed stacks keeps them (combat.py:3543-3547).
- Strength fields: burning (value), bleeding (value), poisoned (data.stacks, data.fixed) (effects.py:105, 179-194).
- Buffs: slot "buff" (envenom, acidcoat, precision, blur, enlarge, frostarmor, stoneform, thorns, arcaneward,
  attunement,
  bladeward, manashield, guard, press, hold, distract, rouse, stance, relic_buff, renew, bolster) expiry "rounds".
- Curses: slot "curse" (active_effects.yaml curse, stacking stack).
- Ground effects: slot "ground" rows on Combat.effects keyed by zone (frozen_ground, ball_lightning, burning_ground,
  snowdrift, earthen_barricade, sealed ...) (effects.py:135-155; spellcraft.py:412-898).
- Fight marks on Combat.effects: quarry (one a fight), withering:<fighter id>, last_heal (combat_perks.py:131, 441;
  healing.py:147). List capped at combat.yaml effects_keep 64 (combat.yaml:5; effects.py:63-87).
- Position facts: Fighter.position.position_tags, engaged_with, covering, fled (combat.py:153-164).
- Fighter.behaviour.surrendered, unconscious_round, talked, boss{}, order, order_target (combat.py:222-234).
- Fighter.turn scratch: counters, relic_uses, charging, winding, counter_move, shadow, sundered, corroded,
  deathward_used, etc.
  (combat.py:185-220).
- Fighter.carried.cooldowns[ability] = rounds left (combat.py:166-171; ticked combat.py:3550-3553).
- Summons: Fighter.summon.* (summon_until round, bound) (combat.py:236-247).
- Combat flags: conditions (triggers true for the whole fight), duel, mentor, no_rewards, bound_fell, felled_by,
  known_as,
  floor_holder, purpose, facts (capped facts_keep 240), tamed, shown (combat.py:393-480).

### 1.H Other lasting facts with their own home
- Quarry evidence kv row: animals[ref] with fighter resources (hp), dead, recovering; unconscious[ref] with `until`;
  signs, pins (quarry_evidence.py:8-20, 377-398; mercy.py:8-35).
- c198 shared support (gated by env DND_SHARED_CONSEQUENCES, config.py:7, default off): Entity kind shared_support,
  data.capacity in closed, light, laden, raised only by apply_work/_reinforce (shared_support.py:102-124, 306-338). No
  time
  end found in the code read. support_carrier entity = a driver's cart (shared_support.py:135-139).
- c154 lodging agreements (env DND_LODGING_AGREEMENTS, config.py:16): obligation rows plus object "condition"
  (objects.py:196-200 reads condition only when that flag is on).
- c122 public persona and warrants (PlayerState.public_persona, heat rows "issued", "open") (playerstable.py:27-28;
  law.py:143-168).

----------------------------------------------------------------------------------------------------------------------
## 2. Who reads each fact to allow, block or change an action
----------------------------------------------------------------------------------------------------------------------
Lists are exhaustive only where a count is given. Otherwise they are the readers my searches found.

NPC.gone: COUNTED 130 hits of `\.gone\b` in engine scenes services storage llm npc. Not listed one by one (see Not
  covered).

NPC.away_until (COUNTED 23 hits incl. writers). Readers that gate presence or an act: engine/presence.py:63, 88;
engine/invitations.py:26, 56; engine/routines.py:98; engine/mentor.py:59; scenes/lodging_agreement.py:30.

NPC.looks_away_until (COUNTED 5): scenes/law_actions.py:60 (who counts as a witness), law_actions.py:493 (a guard who
confronts); writers scenes/inventory_actions.py:714, law_actions.py:615.

Hire present/usable: engine/presence.py:31-40 hire_here reads member active, fallen, down, station, held_at, party_mode;
readers of hire_here go through presence.hires (presence.py:43-45) and engine/targets.py:79-82.
hire wounds: party.health_now readers (COUNTED 8 call sites): engine/party.py:319 (fighter hp at fight start),
techniques.py:288, banter_actions.py:265, 277, party_actions.py:193, 201, 638, 678, 1184.
hire hungover: party.py:315, quirks.py:393.
Companion fallen/dead: services/fight.py:331 (who takes the field), party_actions.py:220-221, field_actions.py:883,
  1043;
Companion.active read in services/fight.py:314, entities.py:99, scenes/inventory_actions.py:1124, passive_hooks.py:36.
Hire dead entity: engine/truth.py:528 (the narrator's `fallen` facet), scenes/combat_scene.py:1772.
Hire commitments: engine/canon.py:188-253 (prompt facts only).

Captive: engine/entities.py:98 (cast lines), scenes/arc_actions.py:773, services/fight.py:1204 (escorted ones fight
  beside).
PlayerState.prisoners readers: engine/invitations.py:25, 57; engine/matters.py:345; engine/mercy.py:80-108;
engine/presence.py:92; scenes/arc_actions.py:498-936; scenes/world.py:5754.
goes_along: engine/pulse.py:829 (a move or leave effect does not move someone who is along), pulse.py:831 (one waiting
  is
found where they wait).

Obligations (COUNTED 71 call sites of open_/current/presented/addressed/open_ones/find/for_state/close outside
obligations.py). By purpose:
- work offer: engine/truth.py:316; scenes/work_actions.py:49, 239-258; scenes/work_barter.py:234, 345, 383, 453;
  scenes/audit_actions.py:37; scenes/spoken_commitment.py:22; scenes/world.py:5841.
- request: engine/situation_parts.py:1655-1749; scenes/guild_actions.py:173, 276, 795-822; scenes/world.py:5667.
- contract: scenes/guild_actions.py:506, 534, 740; scenes/mentor_actions.py:675; scenes/dungeon_actions.py:212;
  engine/pulse.py:974.
- shop_quote: engine/purchase_writes.py:104; scenes/typed_market.py:53, 66, 136, 515; scenes/shop_actions.py:716;
  scenes/inference_frame.py:8.
- bribe: scenes/inventory_actions.py:716 (opens); closed by obligations.lapse (obligations.py:128-131).
- errand: scenes/party_actions.py:670; scenes/quirk_actions.py:412, 425.
- agreements (c154): scenes/lodging_agreement.py:191, 256.
- all open ones of a holder: engine/pulse.py:955.
Obligations.lapse (the world's own operation) withdraws work offers when the person is gone, left town, or the working
  day
ended (obligations.py:119-160). Whether any code BLOCKS an act because an obligation is open: GUESSED from the list
  above
(they mostly build or select the offer); not traced.

Heat: scenes/law_actions.py:48 heat_here (prices, first-meeting trust via law_actions.py:51-54), :539-656 (charges,
  fines,
relief, close case), :145; scenes/world.py:6077 (tier); engine/ambient.py:50, engine/moments.py:84 (a trigger by
town_search_heat); engine/reactions.py:262 (writer). law.py:183, 212 add standing.heat_shift.
Standing: scenes/standing_actions.py:27-99 (price_factor line 47, trust_shift line 50, words line 55-68);
  engine/court.py:73
(nobility gate on an audience); engine/starts.py:86 (writer). Standing reaches law via heat_shift (law.py:183, 212).
Audiences: engine/court.py:46 (door open), 115.
Rooms: scenes/shop_actions.py:243, scenes/agreement_reader.py:229, scenes/lodging_agreement.py:56, 204, 305, 365,
scenes/typed_market.py:853-871.
free_room_day: scenes/shop_actions.py:149-153; scenes/check_actions.py:251 (writer).
Locks: scenes/law_actions.py:237-413 (find, make, open, key_fits, jam); engine/outcome_prose.py:125-163;
engine/magic_sense.py:56 (a warded lock reads as a source of magic).
Feature now/closed: engine/features.py:250-272 (obstruction, open_now); callers (COUNTED 23 lines):
  engine/crossings.py:96,
deed_marks.py:40, 144, registered_opening.py:119, 136, world_improv.py:180, 282, battlefield_builder.py:127,
  targets.py:89;
scenes/part_actions.py:452, 766, 834, 839, 881, 973, 996; scenes/party_actions.py:1024; scenes/encounter_watch.py:227;
scenes/material_declaration.py:137; scenes/contract_physical.py:112, 192; engine/road_rescue.py:107.
Objects: engine/objects.py:210, 223, 310; engine/markers.py:169, 183.
World effects: price_factor readers scenes/shop_actions.py:60; danger_factor readers scenes/road_actions.py:348-349 and
scenes/world.py:581; closed_reason readers engine/crossings.py:99, scenes/world.py:5385-5387; closed_until
scenes/world.py:5393. Those are COUNTED by grep for the four function names; effects_at is read only in pulse.py:92-108
and worldstate.py:10-12.
Field powers: scenes/field_actions.py:397, 435, 496, 514, 552; engine/magic_sense.py:20-47.
Needs (shipped off): engine/checks.py:62, engine/combat.py:803, engine/pools.py:126, 176 read needs.penalties;
scenes/world.py:653-655, 2938-2942, 6883.
Quarry evidence / unconscious: engine/mercy.py:5-8 (sleepers), mercy.here; engine/truth.py:358 region (the
  present-people
list adds "lying unconscious" people); engine/quarry_evidence.py.
Heat/standing/needs do not read each other except heat_shift (above) and law price (law_actions.py:51).

Fighter statuses and effects (COUNTED 107 occurrences of `.statuses`, `status_row(`, `statuses_of(`, `status_from` in
engine scenes services excluding effects.py and data_check). All inside a fight except: scenes/combat_scene.py:472, 580,
597-598, 938 (panels and prompts); services/fight.py:926 (cure by an item). They allow, block or change:
battlefield.py:248 (stunned or prone cannot hold), 293, 320 (illuminated), behaviors.py:133, 151 (frightened, grappled,
frostwelded stop fleeing), bosses.py:205 (stunned or prone stops a boss action), movement.py:104 (grappled),
quarry.py:68-134 (blinded), damage.py:100 (petrified is untouchable), healing.py:80, combat.py:3535 (stunned,
petrified, prone skip the turn), combat.py:1290 status_mod (stat deltas from combat.yaml statuses).
Mutation is fenced to engine/effects.py by tools/purity.py effect_writes and pinned by raw_statuses_810_test (section
  6).

----------------------------------------------------------------------------------------------------------------------
## 3. Fights
----------------------------------------------------------------------------------------------------------------------

### 3.1 Representation (READ)
- In memory: scene object `ws.combat` (CombatScene) holding `.fight` = engine/combat.py Combat (pydantic). Fighters are
  Fighter models built of nine parts: identity, stats, resources, position, carried, kit, turn, behaviour, summon
  (combat.py:290-300, 366-380). Flat names are properties over parts (combat.py:~370-380).
- Saved: one kv row "combat" = JSON from FightService.row (services/fight.py:404-440), written by store.save_combat
  (campaign.py:1070-1075). Row shape version SHAPE = 1 (combat.py:381); resume refuses another shape and lets the
  fight go (fight.py:474-482); a damaged row is let go with a crash-log line (combat_scene.py:421-433).
- Memory and row are kept equal at each operation commit: world.py:1796 save_fight, world.py:2358-2367 (compares the
  stored row to the fresh one), fight_out_of_step (world.py:2369+). Pinned by fight_row_commit_760_test.
- Fighter -> Character is one path: FightService.sync (fight.py:951-964). Character -> Fighter is one path:
  combat.rebuild
  via FightService.refresh (fight.py:944-949); combat.py GIVEN/FIGHT_OWNS sets say who owns each field
  (combat.py:249-268).

### 3.2 Ids of fighters and whether they are the world's ids (READ)
| Fighter | Fighter id | Id the world uses for the same one | Same? |
|---|---|---|---|
| first player character | "player" (services/fight.py:357) | Character.id, default "player" (core/models.py:257) | same only when the id is "player" |
| further player characters | ch.id (fight.py:357) | Character.id | same |
| hired companion | "ally_<member id>" (engine/party.py:309) | party dict id; entity ref "hire:<id>" (entities.py:73-78) | no: prefix "ally_" vs "hire:" |
| animal companion | "ally_<comp.id>" (fight.py:317; party_actions.py:217) | Companion.id; ref "companion:<id>" (entities.py:79-83) | no |
| realm-ally NPC | "ally_npc_<npc id>" (party dict id "npc_<npc id>", events.py:869; matched by combat.fighter_for, combat.py:3884-3890) | NPC.id | no: prefix; found back by prefix or by name |
| Maren | "maren" (combat.py:3869 MENTOR) | "maren" (entities.py:68) | same |
| enemies | "e1".."eN" (encounters.py:186; dungeon_actions.py:141; guild_actions.py:621; orenna_actions.py:195-265) | none: not NPCs | no world id |
| a fighter carried between fights | Identity.story_id (combat.py:112, "lasting identity when wounds carry between fights", c104) and Identity.quarry_ref (combat.py:109) | quarry_evidence animal ref | the stable cross-fight ids |
story_id is made by streams.new_id when a hunt keeps the foes (hunt_actions.py:9-10) or "<serial>:<fighter id>" when
  one escapes
(hunt_actions.py:113). A fight's ally_ test uses the prefix: services/fight.py:988 (`a.id.startswith("ally_")`).
Note the hire's party dict is found from the fighter id by stripping "ally_" (services/fight.py:1007 `fid =
  f"ally_{m['id']}"`).

### 3.3 How effects inside a fight are kept (READ)
- Per fighter: Fighter.carried.effects list of ActiveEffect rows (combat.py:166-171). Per fight: Combat.effects list for
  marks and ground rows (combat.py:~450). Read-only views over the rows keep the old names: Fighter.statuses,
  status_from,
  ignite, poison, poison_fixed, bleed, buffs, curses, Combat.zone_effects (combat.py:321-362, 497-498).
- Writers are only in engine/effects.py: put_status, end_status, tick_status, set_strength, clear, put_buff, end_buff,
  put_curse, keep_curses, put_ground, drop_ground (effects.py:7-13, 136-170; header text). A status lands through the
  stage list stages.yaml status_eligibility, 15 stages, in order (stages.yaml:62-63; effects.py:325-350).
- Kinds and how they end are data: data/rules/active_effects.yaml (families, expiry: fight, rounds, turns_of_target,
  turns_of_source, charges, while_status; stacking: replace, refresh, stack, strongest, bigger) read at import
  (effects.py:40-46). EffectDef is frozen. Whether `expiry` is read by code or only declared: GUESSED (the tick
  code at combat.py:3540-3553 does not read KINDS[..].expiry; checked only effects.py:154 which reads expiry ==
  "fight").
- Facts: every outcome is also a typed Fact in Combat.facts (engine/facts.py, kept to facts_keep 240).

### 3.4 What carries to the world when the fight ends (READ, services/fight.py and scenes/combat_scene.py:1496-1560)
Order in CombatScene.finish (combat_scene.py:1496-1555): svc.close, mercy.remember, quarry_evidence.after_fight,
ws.advance_quiet(minutes), ws.escape_trail, events.fallen_allies, ws.party_after_fight (-> FightService.end), outcome
branch (victory, fled, phoenix, defeat), tend_after_fight, events.release_allies, store.save_player.
- close(): needs.fight(c) (hunger and fatigue add), store.save_combat(None) drops the row and with it every status,
  buff, curse, ground row, mark, fact (fight.py:967-991; effects.py:1-6 "goes with the row when the fight ends").
- sync(): Character.health, stamina, mana; spell_days; orenna_breath (fight.py:951-964). It is the only Fighter ->
  Character
  writer. No status is copied to Character (core/models.py Character has no status field, COUNTED by reading its
  fields).
- end(): per hire: fate (decide_down, bury, kill), hp_frac/hp_at, mana_frac/mana_at, fights_total,
  PlayerState.party_last_fight
  (fight.py:993-1041); party.after_fight sets bond and mood (party.py:276-300).
- companions_after(): Companion.fallen, recover_at (fight.py:1043-1069), dead by chance, bound summon after-fight
  (summons.after_fight, fight.py:1049-1052 -> Character.bound_summon, bound_broken).
- events.fallen_allies: a realm-ally NPC who went down may die (pulse.remove_npc) or get mood "badly wounded"
  (events.py:877-895);
  release_allies dismisses them (events.py:898-907).
- mercy.remember: quarry_evidence["unconscious"][quarry_ref] with `until` (mercy.py:8-35).
- quarry_evidence.after_fight: a surviving animal row gets resources (hp) saved, dead rows marked
  (quarry_evidence.py:377-398).
- escape_trail: an escaped foe becomes PlayerState.hunt with hp kept, statuses not (hunt_actions.py:106-120).
- A defeat runs death rules (engine/death.py:8; combat_scene.py:1544 defeat()), Phoenix check (fight.py:1247-1258).
- A duel (trial of rank) restores everyone to 1 hp at least and writes pools back; nobody dies (fight.py:972-984).
- The world write inside fight setup: FightService.allies clears Companion.fallen when recover_at has passed
  (fight.py:329-333), so a world fact changes while a fight is being built.

### 3.5 Fight state, saved state and rollback (READ)
- The fight row is a kv row inside the same SQLite transaction as everything else (campaign.py:450-474 `transaction`),
  so a rolled-back operation takes the row back with the database.
- After a rollback the scene reloads the fight from the row: reload_after_rollback (world.py:2901-2909) and give_back
  (world.py:2429-2456) call CombatScene.resume. give_back then restores `shown`, `tamed`, `ground_told` from `fight0`
  (fight_memory taken at world.py:1748, restored 2453-2456) because those are shown-to-the-player memory, not game
  state.
- WorldScene.ROLLED and actor.ATTRS declare which scene attributes a failed operation puts back (engine/actor.py:13-25;
  pinned by rollback_declared_720_test, rollback_fields_579_test).
- marks_499_test pins: "a rolled-back round's marks go with the row" (section 6).
- Dice: a fight draws a serial once (combat.fight_key, fight.py:364) and danger odds are kept across a restart by
  asked.compute (fight.py:393-394).

----------------------------------------------------------------------------------------------------------------------
## 4. c210: the "condition" and the "need"
----------------------------------------------------------------------------------------------------------------------

### 4.1 Switch and shipped value
- data/rules/road.yaml:10 `condition_needs: false` (READ). Loaded as engine/roads.py:12 R. Type-checked at startup by
  engine/data_check.py:842. Companion switch road.yaml:11 `condition_default_check: true` (the "frozen gate"; false is a
  measuring variant).
- Only one code line reads condition_needs: engine/road_rescue.py:10 (COUNTED: grep -rn condition_needs engine scenes
  services llm = road_rescue.py:10 and data_check.py:842; other hits are tools and tests that patch it).
- With the switch off a road need still exists as aid {who, name, need, tier} on PlayerState.road
  (road_actions.py:650-657);
  only the `condition` dict is not attached.
- Other c210 switches: none in config.py. It is data-driven via the road.yaml key, not an env var (COUNTED: grep c210
  config.py = 0).

### 4.2 What is stored and on what
Three writes happen at a stop when the road event kind is "aid" (scenes/road_actions.py:650-657):
1. PlayerState.road["aid"] = {"who": NPC id, "name": label, "need": text, "tier": tier} (road_actions.py:654). Saved
   with
   the player row (road_actions.py:658 store.save_player). Present regardless of the switch.
2. With the switch on and the checks in road_rescue.establish (road_rescue.py:6-22): aid["condition"] =
   {id "need:<road id>:<npc id>", holder npc id, incarnation road id, text, weight "need", perceptible "present",
   lasts "until_removed", source {kind "road_event", stop, operation id, actor}}. It lives inside the player row's
   road dict.
   It is not an Entity row (road_rescue.py has no save_entity; COUNTED: grep save_entity engine/road_rescue.py = 0).
   The text must equal aid["need"] and the model field `aid_condition` (llm/contracts.py:2159) must be non-empty,
   event.effects empty, holder is a new NPC at the stop, no saved player text for them.
3. NPC.activity = "the one in need here: {need}" (road.yaml:18 aid_doing; road_rescue.py:25-52 hold_doing), saved with
   store.save_npc (road_rescue.py:52). doings.assign skips ids in `held` (doings.py:80-82), so the pulse does not
   overwrite it.
   road_rescue.held_doings (road_rescue.py:29-46) rebuilds the holder map from PlayerState.road of this character and,
   on shared travel (scenes/shared_road.py active), every character.

### 4.3 How it is freed
- Removal: road_rescue.remove (road_rescue.py:112-131): needs the open operation's actor, a yes of the relief check
  (road_relief.granted, road_relief.py:140-150) for the same condition id and the same words, and option() still
  current.
  It sets condition["removed"] = {kind "attempt", actor, operation} and calls ws.settle_road_aid.
- settle_road_aid (road_actions.py:721-731): aid["helped"] = True, release_doing (restores an ordinary activity unless
  another
  pending need holds the same person, road_rescue.py:55-67), the road outcome (reward, reputation),
  need_deed("road_help").
- Left behind: leaving_stop pops road["aid"]; if not helped, release_doing, a ledger "departed" line,
  need_deed("pass_by")
  (road_actions.py:749-761).
- The condition has no clock: lasts "until_removed" (road_rescue.py:19). Without a condition (switch off) the need is
  settled
  in stop_step by a give, use or ability aimed at the holder (road_actions.py:737-742) or by names_road_aid text match
  (road_actions.py:693-696).
- The relief verdict is on Operation.relief, never saved (operation.py:78; road_relief.py:6-8).
- Writes are checked at commit by engine/road_aid_writes.py: Permissions (creation, removal, settlement, attempted)
  and verify (road_aid_writes.py:30-40, 80-246), called from scenes/world.py:1750-1767, 1835 for road operations.

### 4.4 Every reader of the aid / condition (COUNTED by grep "road_rescue\.|road_aid_writes\.|road_relief\." outside the
three engine files, plus grep for ["aid"] and get("aid"))
- engine/act.py:264, 275 (holder label, present_need), 280-285 (need_floor reads aid weights), 774-805 (road option
  offered to
  the ruling; relief check verdict decides what the ruling is shown), 864, 890-895, 965, 1000-1009, 1116-1118,
  1152-1164.
- engine/targets.py:75, 89-91 (held_doings adds "; right now: <need>" to the holder's TARGETS row).
- scenes/world.py:730 (held doings passed to doings.assign), 1750-1767 and 1835 (write watch), 3722 (authorize_attempt),
  4919-4921 (road_reading instructions for the interpreter).
- scenes/road_actions.py:650-657, 667-697, 726-729, 737-742, 759.
- scenes/road_reading.py:28-30, 94, 109-118.
- engine/road_relief.py:93 (label) and the whole file (the relief check model call).
- tools and tests patch roads.R condition_needs: tools/relief_game_check.py:145, tools/road_rescue_live.py:641,
  tools/sim/relief_game_check_c210_test.py:209, road_holder_c210_test.py:322, road_rescue_c210_test.py:213,
  road_rescue_live_cases_c210_test.py:251, road_rescue_live_drafts_c210_test.py:141,
  road_rescue_live_inputs_c210_test.py:269, 294.

----------------------------------------------------------------------------------------------------------------------
## 5. Is there one function that answers "what lasting facts hold on this person or thing now"?
----------------------------------------------------------------------------------------------------------------------
Found none (COUNTED: no function in engine/ named for it; searched def names for condition, status, facts_of, lasting,
holds, state_of). The nearest, with what each leaves out:

| Function | What it gives | What it leaves out |
|---|---|---|
| engine/entities.identity(ws, ref) (entities.py:55-87) | name, pronoun, people, kind, a short note for player, Maren, hire, companion, entity, NPC | every state, effect, wound, obligation, standing |
| engine/truth.py _present_people (truth.py:308-362) | per present person: pronoun and people, doing, mood, work offer text, hires, companions, wildlife, unconscious | heat, obligations other than work, hire wounds, captive state beyond identity, locks, statuses |
| engine/targets.targets_for (targets.py:66-110) | rows of people, parts, objects with a state column joined with "|" (feature now_of, operable position, held doing) | person-level facts except the c210 held doing |
| engine/obligations.open_ones(store, fam, holder, who) (obligations.py:81-86) | every open offer and obligation of a holder | everything not an entity (hire commitments in member dict, c210 condition) |
| engine/obligations.for_state (obligations.py:181-195) | open work and request rows plus quests, for a character | other families |
| engine/entities.walking(store) (entities.py:215-222) | everyone walking with a character by lifecycle state | no facts, only who |
| engine/road_rescue.held_doings (road_rescue.py:29-46) | holders of pending road needs at a place | everything else |
| engine/magic_sense.active_effects (magic_sense.py:20-47) | the character's own timed field powers that count as magic | non-magic field powers, all else |
| engine/pulse.active_effects (pulse.py:41-45) and worldstate.effects_at | world effects at a place by kind | person facts |
| engine/features.now_of (features.py:195-198) | what an attempt made of one part that still holds | other things |
| engine/effects.statuses_of / rows (effects.py:65, 108) | a fighter's statuses in a fight | anything outside a fight |
| engine/combat.condition(f) (combat.py:570-583) | one word from hp fraction or unconscious | statuses |
| engine/statsheet.sheet(fighter) (statsheet.py:19) | fighter figures | not read in detail |
| law.assessed_heat / current_heat, standing.value, locks.is_open | single homes | per own home only |
engine/truth.py facets (_fallen, _lately, _player etc., truth.py:521-633) assemble prompts but are built per audience.
GUESSED: statsheet.sheet content (header read only).

----------------------------------------------------------------------------------------------------------------------
## 6. Tests in tools/sim that pin these (names, one line each; first docstring line read)
----------------------------------------------------------------------------------------------------------------------
tools/sim/ holds 971 files (COUNTED: ls tools/sim | wc -l = 971).
Fight state and effects:
- status_507_test: statuses, strengths, buffs, curses, ground as rows; views refuse writes; shapes refused.
- raw_statuses_810_test: a write to a fighter's statuses outside engine/effects.py is caught.
- marks_499_test: fight marks live in the saved row, survive reopen, go back with a rolled-back round.
- tables_504_test: active-effect kinds and stage tables as data with both-way allow lists.
- stacking_506_test: stacking recipes in one calculation.
- hp_writes_505_test: the health bar is written in few places.
- fight_row_commit_760_test: the fight's row is written with every operation's commit.
- fight_one_fighter_643_test: a fight read from its row has one fighter for each person.
- fighter_rebuild_752_test: one Character-to-Fighter step keeps what the fight took.
- leaves_fight_766_test: a fighter leaves a fight one way.
- fight_service_503_test, fight_service_fence_test, fight_purpose_765_test, fight_rerun_496_test,
  fight_fixtures_494(a-d)_test,
  round_facts_809(b)_test, round_facts_saved_809_test, round_facts_scene_810_test, round_facts_sites_810_test,
  log_is_facts_817_test.
- after_fight_waits_758_test: what waits after a fight is in the save.
- rollback_455_test, scene_rollback_465_test, rollback_declared_720_test, rollback_fields_579_test: what a failed
  operation puts back.
- companion_death_test, companion_test, companions_412_test: a companion who goes down sits out and may die.
- hunted_quarry_c104_test, mercy_*_c114_test (camp, combat, controls, dungeon, first_hunt, play, survivors): quarry
  identity across fights.
Registry and lifecycles: lifecycle_test (f392), identity_test, captive_test, captive_names_746_test,
  captive_work_604_test,
  goes_along_852_test, objects_592_test, features_test.
Obligations: obligations_481_test, obligations_481b_test, standing_by_863_test (a person standing by a fight).
Law, standing, locks, needs: law_test, locks_test, standing_test, standing_target_763_test, needs_test,
  act_needs_823_test,
  public_identity_c122_test.
World effects: pulse_v2_test, improvised_effect_c181_test (lasting scenery effects), material_condition_c162_test.
c210: road_rescue_c210_test (controlled beam rescue from one save, both arms), road_holder_c210_test,
  road_offer_c210_test,
  road_brief_c210_test, road_relief_c210_test, road_relief_plain_c210_test, road_relief_routes_c210_test,
  road_relief_waiting_c210_test, road_relief_write_c210_test (a removal with no yes is refused at the write),
  road_default_check_c210_test, road_default_told_c210_test, road_quoted_c210_test, road_ticker_c210_test,
  relief_game_check_c210_test, road_rescue_faults (writes injected after the receipt, before commit),
  road_rescue_live_*_c210_test (inputs, cases, drafts, relief, report, cli); road_inputs pin:
  road_rescue_live_inputs_c210_test:294
  asserts condition_default_check is True and condition_needs is False as shipped.
Related c-tests: shared_road_c198_test, road_aid_c201_test, road_stops_426_test, road_stops_427_test, road_stop_test.

----------------------------------------------------------------------------------------------------------------------
## 7. Same job in more than one place
----------------------------------------------------------------------------------------------------------------------
Listed side by side. No judgement.

1. A person being "in need / held" at a road stop
   - PlayerState.road["aid"] (who, need, tier, helped) saved on the player row (road_actions.py:654).
   - aid["condition"] (c210, only with the switch) inside the same dict (road_rescue.py:16-23).
   - NPC.activity text "the one in need here: ..." saved on the NPC row (road_rescue.py:49-52).
   - road_rescue.held_doings recomputes the holder from the road dict (road_rescue.py:29-46); doings.assign reads it
     as `held`.

2. Captives
   - Entity kind captive with lifecycle states (lifecycles.yaml:36-48; entities.py:98).
   - PlayerState.prisoners[npc id] dict with deal, arc, node, tip, asked (campaign.py PlayerState.prisoners;
     arc_actions.py:456).
   - Both are read in different places (listed in section 2). Both written in scenes/arc_actions.py (COUNTED 4
     load_entity("captive")).

3. Hires
   - Party dict on PlayerState.party (hp_frac, commitments, bond, quirks) (party.py:188, 209).
   - Entity kind hire with states with, dead, departed (lifecycles.yaml:15-19).
   - Fighter "ally_<id>" during a fight (party.py:309).
   - Obligations: errands as Entity rows (quirk_actions.py:412) but commitments as member["commitments"]
     (canon.py:215-253), though
     obligations.yaml:48-57 declares family "commitment" as an obligation.

4. Companions (animals)
   - Companion model in Character.companions with fallen/recover_at/dead (core/models.py:226-248).
   - Fighter "ally_<comp.id>" (fight.py:317).
   - Entity ref "companion:<id>" only as an identity name (entities.py:79-83); lifecycles.yaml has no "companion" kind
     (COUNTED: grep companion lifecycles.yaml shows only the comment text, no kind).

5. A time-limited effect on a character or place, six representations
   - PlayerState.field[key] = {..., until} (field_actions.py).
   - Entity.data["now"][state] = until (features.py:195-241).
   - world effect rows with until (pulse.py:866-889).
   - NPC.mood_until / looks_away_until / away_until.
   - PlayerState.room_until / audiences[place] = minute.
   - Entity.deadline column and Entity.tags (declared; no reader found).
   - Fighter-level: ActiveEffect.until and left in rounds (effects.py:49-60).

6. Wounds
   - Fight: Fighter.resources.hp and the bleeding status row (effects.py:105).
   - Hire: party dict hp_frac/hp_at healing by time (party.py:271-273).
   - Player: Character.health.
   - Escaped quarry: PlayerState.hunt foes dumps and quarry_evidence animals[ref].fighter.resources
     (hunt_actions.py:106-120,
     quarry_evidence.py:394).
   - NPC ally: NPC.mood "badly wounded, but alive" (events.py:894), no hp.

7. Closed ways
   - world effect kind "closed" on a place or road (pulse.py:872-881).
   - Feature "now" with spec shuts, and operable position (features.py:250-272).
   - tide (features.py:171, 260-262).
   - Locks on PlaceState (locks.py).
   - road stop hazard dict road["hazard"] (road_actions.py:644-647).
   All answered by different functions: pulse.closed_reason, features.open_now/obstruction, locks.is_open.

8. Offers, requests, promises
   - obligations Entity rows (families work, request, contract, bribe, errand, shop_quote, agreement).
   - hire commitments dicts (canon.py).
   - NPC.concern, concern_state (circumstance.py) and the board (PlaceState.board) and PlayerState.quests (contracts
     in hand
     are both a quest dict and an obligation row: guild_actions.py:506 opens one, quests holds the dict).

9. A fight's leftover facts reaching the world
   - FightService.sync / end / companions_after (services/fight.py)
   - scenes/combat_scene.py finish path (mercy.remember, quarry_evidence.after_fight, escape_trail,
     events.fallen_allies)
   - scenes/party_actions.py:1144 party_after_fight (a wrapper)
   Three places write after-fight state; the service end() docstring says it is "the one writer" of the party record
   (fight.py:993-999).

10. Whether a needs/hunger system exists: engine/needs.py is built and read at four sites, shipped disabled
    (needs.yaml:9). needs.on() is also read at world.py:6883.

----------------------------------------------------------------------------------------------------------------------
## Facts that surprised me
----------------------------------------------------------------------------------------------------------------------
1. condition_needs ships false (road.yaml:10) and reads at exactly one line (road_rescue.py:10). The road need itself
   (PlayerState.road["aid"]) exists with the switch off; only the `condition` dict is gated.
2. The c210 "condition" is not a registry row. It is a dict inside the player's saved road dict, and its holder's
   "doing" is
   a string copy in NPC.activity.
3. Fighter statuses never carry to the world: the Character model has no status field, and the fight row is dropped at
   close.
   What returns is health, stamina, mana, hire hp_frac, companion fallen/recover_at, and quarry rows.
4. Fighter ids for the same person differ by prefix: "ally_<id>" in a fight, "hire:<id>" / "companion:<id>" as
   registry refs,
   "ally_npc_<npc id>" for a realm ally, enemies "e1".."eN" with no world id.
5. Entity.tags and Entity.deadline are declared, and no reader of tags was found (deadline column is indexed;
   obligations
   never set it).
6. Many c-features (shared support c198, lodging agreements c154, improvised effects c181) create lasting facts only
   under env
   flags that default off (config.py:7, 16, 17); needs (hunger, fatigue) ships off too (needs.yaml:9).

## Not covered
- A full reader list for NPC.gone (130 hits), PlaceState fields other than locks, and every use of Entity states for
  feature
  and object (only the main function callers were listed).
- Whether anything BLOCKS an act because an obligation is open (readers listed, effect on acts not traced).
- Where the party-dict flags "down" and "fallen" (presence.py:33) are written.
- Contents of engine/quirks.py (766 lines: only its header and two lines read), engine/ability_traits.py (header only),
  engine/reactions.py (header only), engine/stakes.py (header only: guild posting issuers, concerns, results),
  engine/body.py
  (read: it holds no lasting fact; it is a feat table and fall rule), engine/damage.py (header only), engine/combat.py
  beyond the
  lines cited (4329 lines).
- The Operation/commit verification of players rows beyond road_aid_writes (world.py:1750-1840 only skimmed).
- storage/migrations handling of these shapes; statsheet.sheet content; engine/partings.py, engine/party_director.py.
- Rest of data/rules/*.yaml (law.yaml, standing.yaml, combat.yaml read only at the cited keys).
