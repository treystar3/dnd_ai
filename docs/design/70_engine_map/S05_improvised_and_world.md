# S05: the improvised act, and how the world answers what no data file answers

Worktree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (branch codex/trial-62, confirmed by `git
  branch`).
All paths below are relative to that root. Marks: READ = I read the lines; COUNTED = a search count (pattern given);
GUESSED = inferred, not read. I did not run anything. I did not read docs/.
Claims dropped for lack of confirmation: 0 (anything I could not confirm is marked GUESSED or listed in "Not covered").

Files in the START list that are NOT about this subject (READ their headers/bodies, so you can skip them):
- engine/facts.py (268 lines): the FIGHT's typed outcome records (kind blow, harm, heal...), not world facts.
  facts.py:1-14.
- engine/ways.py (249 lines): a fighter's move between battlefield zones (Way, Leaving). ways.py:1-9. READ.
- engine/questions.py (502 lines): yes/no questions the WORLD asks the PLAYER mid-turn (ask_next), word lists.
  questions.py:1-17. READ.
- engine/observation_answers.py (371 lines): trail/quarry sighting answers for a hunt. Shipped mode "off"
  (data/rules/voice.yaml:7-8). It has one model call, `generate("narrate", ...)` at observation_answers.py:65, only in
    mode
  "composed". READ.
- scenes/investigation.py (586 lines): witness interviews and who a spoken line is addressed to; its two model calls are
  `audit_compare` reads of delivery (investigation.py:252, 282). READ the calls; not an existence question.

---------------------------------------------------------------------------------------------------------------------------
## 1. The path of an improvised act

### 1a. How a line becomes an act (READ)
1. The interpreter's action kind `other` is "anything else: narrated as an attempt" (engine/actions.py:186).
2. scenes/world.py:3861 dispatches `getattr(self, f"on_{intent.kind}")`. `on_other` is scenes/world.py:7029. Before
   the act it
   handles three things without it: make camp (7032), a rest line of 12 words or fewer (7038), and clue-reading at the
   player's spot via `search_part(... reading=True)` when the line holds a CLUE_WORD (7041-7044). Otherwise
   `act.act(self, self.acting, intent.summary or text, text)` at world.py:7046.
3. Every caller of `act.act` (COUNTED: grep `act\.act(` in engine scenes llm = 3):
   - scenes/world.py:3857 when the step carries `road_option` (a road need was read from the line);
   - scenes/world.py:5467 in `forced_talk` (a talk that lays hands on someone, force=True);
   - scenes/world.py:7046 in `on_other`.
   And the waiting-act path: scenes/world.py:739 runs `act.take_up` inside operation "act:waiting" (see 1e).
4. A fourth entrance does NOT go through act.act: scenes/contract_ruling.py (c209) calls `act.kept` (95, 118),
   `act.keep` (102),
   `act.ask(..., scoped=True)` (120) and `act.validate` (47, 51) for one native object change. It is gated on
   `store.contract_pilot` (contract_ruling.py:103-104 `candidates`), which storage/campaign.py:388 sets only when
   `config.ACTION_CONTRACT_PILOT` (env DND_ACTION_CONTRACT_PILOT == "1", config.py:2) opened a fresh campaign.

### 1b. act.act, step by step (engine/act.py, all READ)
S1. act.py:762-770. Marks the step `_improv_outcome_checked`. Builds the target list `T = targets.targets_for(ws,
    actor_id)`
    (engine/targets.py:66). Codes: p1.. people here, c1.. companions, f1.. parts of the place the character can see,
    o1.. things within reach or carried, r1.. roads out, s1 and s1.2 situations near and their parts (targets.py:1-15,
      66-123).
S2. act.py:771-786. Road-need handling (c210): if `ws.step.road_option`, the need is the pending road aid; else
    `present_need`
    may offer one. A need with a relieving condition first asks `road_relief.allowed` (a separate model task
      `relief_check`,
    engine/road_relief.py:105); if that cannot be asked the act waits (`wait`, 782).
S3. act.py:787-789. `key = ruled_key(...)` then `r = kept(...)` (the reuse rule, section 2). No call when a kept
    ruling matches.
S4. act.py:790-795. Else `ask(...)` (act.py:288):
    - task `act_ruling` (act.py:316); budget answer_tokens 260 (data/rules/budget.yaml:67), max_tokens=700,
      temperature 0.3.
    - contract class: `ActRuling` (llm/contracts.py:1987), but the class passed is `Shaped`, a subclass built per call
      by
      `act.shape` (act.py:166-258) whose JSON schema is rewritten for the scene (targets only by code, change words
        only for the
      kinds they land on, `who` enum = people here, roles enum = `ws.world.invented_roles()`, text lengths from
        act.yaml `grammar`).
      With a road relief condition the parent is `OvercomeRuling` (contracts.py:2068) and an extra `remove_condition`
        arm is added
      (act.py:240-248).
    - with `config.IMPROVISED_EFFECT_CHOICES` (env, default off) and RULING_PROTOCOL 2 (act.py:25) the schema gains an
      optional
      `place_effect` (`PlaceEffect`, contracts.py:1979) and the system text gains a paragraph (act.py:295-301). Off:
        it is absent.
    - the system text is `SYSTEM` (act.py:28-59). The model is asked for: sense (yes/cost/no), why, uses (codes),
      needs (at most 2:
      feature/person/thing/way with name, what, where, role), requires (CAPABILITIES names), stakes (check, hard),
        changes (at most
      8, each on a code from CHANGES), fail (one of act.yaml `fails`), works (success text), answer and instead (for a
        no).
    - the request holds: PLACE, TARGETS, THE CHARACTER, what they can do beyond the ordinary, CAPABILITIES, CHECKS,
      CHANGES, BECOMES,
      FAIL, ROLES, the last narration passage, the earlier refused/failed steps of the line, then the words
        (act.py:73-97).
    - `outside=True` only when scoped (act.py:315). Otherwise the call is "asked outside" because `act_ruling` is in
      data/rules/budget.yaml:38 `asked_outside`: the gateway raises NeedAnswer, the operation rolls back, the call is
        made with no
      transaction open, the operation reruns with the answer (engine/asked.py:1-16, READ).
    - the contract's own checks are in llm/contracts.py:2013-2065 (requires from the list, at most 2 needs, uses and
      change codes
      must exist in T, at most `most` (8) changes, `fail` forced to a listed value, a no has its changes emptied).
S5. act.py:792-795. No ruling (LLMError, act.py:318) -> `wait()`: the act is stored as pending and never rolled
    (section 2).
S6. `decide` (act.py:799-912), in order:
    a. relief-condition guards (805-807).
    b. `markers.reading(text)` (808): a "place X beside Y" reading. It returns None unless
       `objects.O["marker_relations"]`
       (engine/markers.py:8-10), which data/rules/objects.yaml ships as `false` (READ). So in the shipped game `put`
         is None.
    c. `place_effect` is dropped unless IMPROVISED_EFFECT_CHOICES (809-810).
    d. A wholly personal line (`act_outcome.private_action(..., self_only=True)`, engine/act_outcome.py:8) that came
       back with
       changes, needs or a break or health cost has them all stripped and becomes a plain yes with fail "time_lost"
         (819-823).
    e. `validate` (act.py:463-493), reads only, in this order: `ruling.standing` (a capability the character lacks:
       no, or a
       stand-in cost, engine/ruling.py:185-199); a no stands (471); `stakes.hard == "beyond"` is a no with act.yaml
         `beyond` words
       (472-474); `body.judge` (480) which in play is always "none" because `body.reading` returns `Feat()` and no
         call is made
       (engine/body.py:49-52; the only generate calls for feats are body.py:247, 255 in `attempt`, which no engine or
         scenes file
       calls: COUNTED grep `body\.attempt` engine scenes = 0); `ruling.verdict` for needs (ruling.py:235-262, see
         section 3);
       `_chain` for the changes (act.py:565-673).
    f. `_chain` drops a change with a reason when: no such target; the change does not land on that kind
       (`targets.lands_on`);
       an object change the player's own words do not bind (`act_object_scope`); it needs a dropped change; a state
         not in
       features.yaml becomes; access not open/closed; target is a companion (`c...`); target is a person outside a
         situation and the
       change is not in act.yaml `outside_situation` (believes, doubts, warmer, colder, afraid, angry, grateful); an
         object change
       not allowed by the lifecycle `moves` (data/rules/lifecycles.yaml via entities.L); "moved" needs a lying thing
         and a part
       as destination; a person takes only one change per layer group (act.yaml one_a_person); situation parts go
         through
       `situation_parts.ruled` (act.py:649). Under `LODGING_AGREEMENTS` (env) extra object rules apply (act.py:616-620).
    g. If the fail is `object_breaks` and the ruling is a cost or has a check, `act_object_scope.load_bearing` must
       find the
       thing that bears the load or the act is "unsupported" (act.py:828-832).
    h. Two flag-gated material checks, each a further model call `audit_compare`, both with `outside=True`:
       `config.OWNED_ACT_SEMANTIC` -> `improv_material.check` (engine/improv_material.py:97) and, if only
       `config.OWNED_ACT_AUTHORITY` -> `owned_act.check` (engine/owned_act.py). Both env, default off (config.py:19-20).
       `registered_opening.selection` (engine/registered_opening.py:77, `audit_compare`) runs only if
         `REGISTERED_OPENING` and
       `OWNED_ACT_SEMANTIC` (act.py:838) or `REGISTERED_OPENING` alone at 905-908.
    i. act.py:866-869: the ruling is KEPT (fresh) or its `used` stamp refreshed, BEFORE a refusal is told. So a no is
       kept.
    j. Not ok -> `ruling.refuse` (ruling.py:348-357): `ws.advance(1)`, ledger "refused", `refusals.note`, narrates the
       answer.
    k. A deadly drop -> `warn` (first time, stores `fall_warned`) or `died` (second time at the same place)
       (act.py:873-878).
    l. `good_lacking` (act.py:879-883, 939-948): a need that is a kit good (act.yaml carried_goods: rope, torch,
       candles, bandage,
       lamp_oil) the character does not hold and the place does not have is refused ("lacks_good"), never conjured.
    m. `not_got` (884-888): a thing or person the same line already tried for and did not get is refused.
    n. `make_needs` -> `ruling.make_room` (act.py:911, 1090-1095; ruling.py:276): see 1d.
    o. `resolve` (act.py:912).
S7. `resolve` (act.py:1104-1273):
    - no change, no need, no place_effect and no private "moment" -> `act_outcome.unsupported` (1138-1139): "Your
      action could not
      be settled. Nothing was spent or moved." (act.yaml:24), no roll.
    - rolled = not (sense "yes" and no stakes.check) (1140). A plain yes is a "success" with no die (1141-1143).
    - THE DIE: `odds = ruling.odds(ws, actor_id, "attempt", {"check": stakes.check, "hard": stakes.hard})` (1144) then
      `checks.roll(odds, ws.rng, c=c)` (1145).
        engine/ruling.py:360-373: if check is one of the 8 skills (checks.py:18) base = `checks.chance(c, check,
          triggers)`
        (checks.py:41-82: base 50 + (attribute - 15) * 1.5 + passives + gear + hunger/fatigue + training, clamped 5..95,
        data/rules/checks.yaml:7-10); if check is one of the 6 attributes base = improv.yaml base_odds 50 + (attr -
          15) * 1.5;
        if empty, `world_improv.odds_for(c, "attempt")` = 50 + (best of dex/int/str - 15) * 1.5 - 5 (improv.yaml:61;
          checks.py:85-87).
        Then `+ HARD` (easy +20, fair 0, hard -20, ruling.py:31) and clamp to improv.yaml min 10, max 90
          (improv.yaml:66-68).
        engine/checks.py:90-102: r = randint(1,100) on `ws.rng`; margin = odds - r; degree is the first of strong
          success (margin
        >= 30), success (>= 0), partial (>= -15), failure (checks.yaml:11-16). Then `world_perks.gamble(c, degree)`
          may change it
        (checks.py:99-101).
    - "strong success" is cut to "success" unless a real thing enabled it (`v.enabled`, act.py:492, 1146-1147).
    - Success or strong success: `ws.advance(5)` (act.yaml success_minutes, act.py:1234-1235). Partial: `ws.advance(10)`
      (act.yaml partial). Failure: `fail()` (act.py:1276): minutes by the chosen fail (act.yaml:76-82), `health_pct` 6
        for "hurt"
      (never below 1 health), the first used object broken for "object_breaks".
    - Partial keeps only changes with `becomes == "state"` whose needs held (1188-1197).
    - The deed is recorded: `ws.notice(Acted(...))` (1220-1222) carrying `heat` from the fail row on a failure (noise
      1, noticed 1).
    - The narrator is told: "THE GAME HAS DECIDED ... WORKS / half works / FAILS", what is different, what the game
      refused
      (act.py:1226-1272). `act_outcome.tell` buffers the passage (act_outcome.py:112-121).
    - A drop that hurts is made even on failure (`fell`, act.py:547-562).

### 1c. Every kind of change the act can write to the world (READ)
Through `apply` (act.py:1302-1345), `make_room` (ruling.py:276-313), `fail`, `fell`, and the flagged paths.
 1. A PART's state: `features.change` (engine/features.py:205-241) writes `e.data["now"]`, saves the entity, adds
    ledger "changed".
    Words from data/rules/features.yaml:108-118: lit, dark, blocked, barred, opened, cleared, flooded, collapsed,
      fouled, marked.
    Change word "state" gives that state; "access" open -> opened, closed -> barred (act.py:1299). Hours:
      features.yaml `hours`.
 2. A THING moved to a part of this place: `objects.displace`, `e.data["part"]`, `touched`, `save_entity`
    (act.py:1326-1331).
 3. A THING's state: broken, mended -> here, found -> here, hidden_here -> hidden, destroyed, via `objects.change`
    only if the
    lifecycle allows the move (act.py:1333-1338; engine/objects.py:275).
 4. A PERSON outside a situation, believes/doubts: `situation_parts.keep_belief` (a memory) (act.py:1357).
 5. A PERSON, afraid/angry/grateful: `circumstance.set_mood` (act.py:1359).
 6. A PERSON, warmer/colder: `regard.step` trust +-10 (situations.yaml:317 trust) (act.py:1361). All three save the
    npc and call
    `operation.touched` (1362-1364).
 7. A SITUATION's parts: `situation_parts.keep_changes` then `follow`, `events.read_end`, `save_world_state`
    (act.py:1368-1386).
    Words (data/rules/situations.yaml:318-345): believes doubts warmer colder afraid angry grateful open wary hostile
      refusing
    terrified committed flees surrenders joins warns safe lifted moved given_up lost broken mended tested found
      destroyed.
 8. Made for the act (`make_room`, ruling.py:276-313): a PART (kind feature or way) via `features.adopt` (origin
    "ruled"; a
    "way" becomes kind "tunnel" when its words name no kind, ruling.py:291); a PERSON via `ruling.appear`
      (ruling.py:316-345);
    a THING via `ws.add_mark` plus `objects.make` plus ledger "made" (ruling.py:303-312). See sections 3 and 4.
 9. Time: `ws.advance` with 5, 10, the fail's minutes, 1 on a refusal, 5 on a waiting act (act.py:971).
10. Health: `fail` hurt 6 percent (act.py:1283-1286); `fell` for a drop (act.py:547-562); death `ws.dies` after a
    warned deadly drop (act.py:544).
11. A thing broken as the cost of a failure (act.py:1287-1294).
12. Heat and talk: `Acted(... heat=...)` through `ws.notice` (act.py:1220-1222); what reactions do with it is in
    engine/reactions.py
    (GUESSED: not read).
13. Records: `act_rulings`, `act_pending`, `fall_warned` rows (storage/campaign.py:601-620); ledger rows "refused",
    "made", "changed",
    "hurt"; `refusals.note` (logs/refusals.jsonl).
14. Flag-gated, default off:
    - `IMPROVISED_EFFECT_CHOICES`: the act only OFFERS an effect and asks the player y/n (`world_improv.offer_effect`,
      world_improv.py:264-298,
      `ws.ask_next("clarify", ...)`); on yes `answer_effect` -> `land` (world_improv.py:308-335, 170-194) writes a
        place mark
      (`ws.add_mark`), and improv.yaml effect `changes`: closed (way barred 90 minutes via `features.change(...,
        "blocked")`),
      danger (`worldstate.add_effect`), news (`pulse.add_news`), vantage (`ws.hear(pid)` of up to 3 places, 480
        minutes walk).
    - `markers.place_marker` (engine/markers.py:190-208) makes or moves an object next to an anchor (objects.yaml
      marker_relations false).
    - `registered_opening.finish` -> `features.change(..., "opened")` on a registered passage
      (registered_opening.py:126-145).
    - a road need: `road_rescue.remove` of the condition when rolled a success (act.py:1152); only when a road stop
      holds a need.

### 1d. make_room, the part of the path that invents (READ)
`act.make_needs` (act.py:1090) first drops needs already lying here or already in the pack (`_to_make`, 1055-1066),
  and needs the
line already failed to get (`denied`, 1069-1082, uses `objects.same_thing`). Then `ruling.make_room` (ruling.py:276):
- `_person_needs` first, before anything is made (ruling.py:120-141): each person need is classed by `_person_status`
  (65-117) as
  "here" (reuse), "gone" (answer "X is gone from the world."), "unavailable" (name matches someone known elsewhere or
    two people:
  "Nobody comes."), or "new". More than `APPEAR_PER_DAY = 2` new people for the place in the day -> "Nobody comes."
    (ruling.py:33, 139).
- feature or way: skipped if `features.find` already has it; else `features.adopt(ws, here, name, kind, "ruled")`
  (features.py:413), which
  returns None when `features.room` is false (section 4); `what` from the ruling is stored on the entity
    (ruling.py:295-297).
- person: `appear` (ruling.py:316): the engine picks the role (`n.role` if it is in the invented roles, else the first
  invented role whose
  name occurs in "name what", else "wanderer", ruling.py:326-327), people by weighted choice of the place's peoples
    (329), name and
  gender by `names.pick` (330) with an rng seeded `"{seed}:appear:{place}:{minutes}:{name}"` (324); epithet "the
    <label>"; description from
  the model's `what`; `assign_traits`, `life.inner_life`, `save_npc`, appended to the place's `residents`,
    `ws.present`, ledger "made".
- thing: `ws.add_mark("<name>: <what>")`, `features.spot_of(ws)`, `objects.make(store, here, name, what, "ruled",
  minutes, part=..., mark=...)`,
  ledger "made" with where it came from (ruling.py:303-312).

### 1e. The waiting path (act.py:951-1052, READ)
No ruling (model down, timeout, turn budget) -> `wait`: stores {words, text, place, minute, tries 0} per character in
  kv `act_pending`,
spends 5 minutes (act.yaml pending.minutes), tells the narrator only the beginning (act.py:972). At the next input
`WorldScene.take_up_acts` (world.py:733-745) runs `act.take_up` in an `asked_operation("act:waiting", ...)`: the
  oldest waiting act is
asked again, then `decide(..., fresh=True, continuing=...)`. Lapses: left the place, or older than 12 hours (act.yaml
  pending.lapse_hours);
3 tries then "comes to nothing" (`missed`, `_end`).

### 1f. What the act can never change (READ unless marked)
- Coins, pack items, experience, attributes, quests: no change word touches them. changes.yaml lists 31 `lands_on`
  entries and none names
  those (changes.yaml:12-45). A thing the ruling "needs" is a loose object, not an item: `objects.make`
    (objects.py:101), with `Need.kind`
  limited to feature, person, thing, way (llm/contracts.py:532). The prompt says "never treasure, magic items or
    creatures to fight"
  (act.py:41); that wording is prompt only. The code-side block on conjuring is `good_lacking` for the five kit goods
    (act.py:939).
- A road: no change word lands on kind `road` (COUNTED: grep `lands_on: \[[^]]*road` data/rules/changes.yaml = 0).
- A whole situation, or whether one is over: prompt says "Whether a situation is over is never yours to say"
  (act.py:53); code: only
  parts are changed (targets.py:15) and the end is read by `events.read_end` after the write (act.py:1379).
- A companion: dropped (act.py:606-607). A person outside a situation: only the 7 words of act.yaml outside_situation
  (act.py:608-609).
- A no changes nothing (contracts.py:2063-2064).
- A change the lifecycle does not allow, a thing already in that state (only under LODGING_AGREEMENTS), a gone thing.
- A feat of the body past the limit: the table exists (data/rules/body.yaml) but is never consulted in play, since no
  call reads a feat
  (body.py:49-52). So today no ruling is refused for body size.
- Violence: a situation change claiming force is "force" only on a roll of strength, dexterity, constitution or
  intimidation
  (act.yaml:18, act.py:676-683), and the act's `acted` record passes `force_by_change` True (act.py:645).

---------------------------------------------------------------------------------------------------------------------------
## 2. Kept rulings

What is kept: the model's `ActRuling` (or `OvercomeRuling`), including a no, per character, with what it read. READ
  act.py:403-444.

Where saved: the save's kv row `act_rulings`, JSON, shape {character_id: [row, ...]} (storage/campaign.py:601-606,
  READ).
Row fields (act.py:441-442): key, place, means, scene, read, minute, used, ruling.

Key, exactly (act.py:325-341):
- `words_key(text)`: `" ".join(w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in filler)`, filler from
  act.yaml:72
  [i the a an my to and then try trying tries attempt attempts].
- plus, when the request told earlier steps of the same line that were refused or failed, `"|" + sha1(that block as
  UTF-8).hexdigest()[:12]`
  (`earlier_block`, act.py:132-145); none told leaves the key as the words alone.
- plus, for a selected road need: `"|" + sha256(json.dumps([text, road], sort_keys=True)).hexdigest()` (full).
- or, for a need only offered: `"|here|" + sha256(json.dumps([text, offered], sort_keys=True)).hexdigest()`.
A match needs (act.py:408-414): key, `place` (player's location), `means` and `scene` all equal, and every entry of
  `read` equal to the target's
state now (`ref -> state` from the current T).
- `means` = `sha1("|".join(sorted(ruling.means_of(...)))).hexdigest()[:12]` (act.py:344-345): the character's
  beyond-ordinary capabilities.
- `scene` = `sha1(f"{clock.period(minutes)}|{'|'.join(sorted('ref=state' of object rows not 'carried by
  you'))}").hexdigest()[:12]`
  (act.py:396-400): time-of-day PERIOD plus things lying here with their state.
- `read` = `{ref: state}` for every code the ruling names (uses, each change's target/who/about/to, place_effect
  target) (act.py:348-355, 438).
- The ruling is stored with codes turned to `"@" + ref` (`_to_refs`, 358-368) and read back by `_from_refs` against
  today's list; a missing
  ref or a failed validation gives None (371-393) and the act is asked again.
- Search order: newest first (`reversed(rows)`, act.py:410).
Limits (data/rules/act.yaml:8-10, READ): `per_character: 64` (`data[actor_id] = rows[-64:]`, act.py:443); `days: 60`:
  at `keep` time rows whose
`used` is 60 days or more old are dropped (act.py:439-440). `kept()` itself checks no age (act.py:403-418). A new row
  for the same key and place
replaces the old (439). `use()` sets `used` = now for rows with the same key and place (421-429).
Who reads: `act.kept`, from `act.act` (act.py:788) and from scenes/contract_ruling.py (95, 118);
  tools/road_rescue_live.py:367 and
tools/sim tests read the row directly (COUNTED: grep `load_act_rulings` outside storage = 3 engine/act.py sites for
  the three functions,
2 tools sites, plus tests).
Other keys for the same store: the contract path uses key `"contract209 " + sha256(json of (1, actor, spot, period,
  item ref, incarnation,
place, part, physical_item, tags, body, LODGING_AGREEMENTS, RULING_PROTOCOL, IMPROVISED_EFFECT_CHOICES,
  success_minutes, normalized source,
the scoped request text))` (scenes/contract_ruling.py:72-80, READ).
Related but separate stores:
- `act_pending` (kv, storage/campaign.py:608-613): at most 3 per character, 3 tries, 12 h, same words at same place
  replace (act.yaml:105-110).
- `fall_warned` (kv, campaign.py:615-620): {character: {place, feet}}, cleared on leaving or on the drop
  (act.py:515-520).
- Situation rulings keep their own window: data/rules/situations.yaml:312-316 `rulings.kept: 24`, `window: 40`,
  `waiting: 4` (READ the
  yaml; I did not read that code).
- The old `engine/ruling.py` `ask` keeps nothing (ruling.py:221-232).

---------------------------------------------------------------------------------------------------------------------------
## 3. Every place the model is asked what exists or is true in the world

Format: task | where asked | contract | what the engine does with the answer | kept? where.
"Inside" means the call is made inside the operation (named in tools/sim/prepared_470_test.py:29-32 RECORDED);
  "outside" means named in
budget.yaml `asked_outside` (budget.yaml:30-45).

A. act_ruling `needs` ("is there a back door", "a rope", "a hermit") | engine/act.py:316 | ActRuling.needs: Need(kind,
   name, what, where,
   role) (contracts.py:530-536) | engine: persons by `_person_status` (name and role matching, no model); feature/way
         by `features.find`, a
   gone part refuses ("X is gone."), `features.room` false refuses ("the place holds all it can") (ruling.py:249-258);
     made by `make_room`
   (1d). Outside the transaction (budget.yaml:38). Kept: the made part/person/thing is a saved entity or npc; the
     ruling itself in
   `act_rulings` (section 2).
B. ruling (older ask) | scenes/road_actions.py:775 `get_past` (pressing past a hazard on a road stop) | Ruling
   (contracts.py:556) with
   Need and Change lists | `ruling.settled` then `push_past` use only sense/stakes (road_actions.py:777-779, 796-806);
     needs and changes
   are not written on this path (READ: `get_past` and `push_past` never call `make_room` or `verdict`). Inside
     (RECORDED has "ruling").
   Kept: nothing.
C. plausible_object ("could this be found here") | scenes/law_actions.py:106 `judge_object` | ObjectVerdict
   (contracts.py:499) | `create_object`
   (law_actions.py:259-301): refused if a plain story object already exists for that holder ("nothing else of the
     kind"), if the
   name fails `story_object` (inventory_actions.py:157: no food, drink, gear, remedies, money, nor a named good), or
     the player
   already has a key item of that name; builds a record {name, description, worth, taken}; a lock is made by
     `lock_for` (max 3 per
   place, law.yaml:58) and keys by `is_key`. Inside (RECORDED). Kept: `NPC.hidden` (npc/models.py:145) or the place's
   `PlaceState.hidden` (storage/campaign.py:76), saved by `loot["save"]()` (law_actions.py:300). If the model call
     raises, a
   "nothing turns up" verdict stands (law_actions.py:268-271).
D. discovery ("is there somewhere to find") | scenes/explore_actions.py:118 `invent_discovery` | DiscoveryProposal
   (contracts.py:2162) |
   the engine first rolls `explore_chance` (explore.yaml base 0.12 + 0.40 x best of perception/lore odds, passives,
     0.05..0.60) and
   `discovery.room` (explore.yaml caps) BEFORE asking (explore_actions.py:63-72); then `discovery.make_place` or
     `make_track` check
   type, name unique, walking minutes by rng (engine/discovery.py:62-99). Inside (RECORDED). Kept: kv `discoveries`
   {places, tracks, leads} (campaign.py:629-635), reapplied to the world each load by `discovery.apply_all`
     (discovery.py:21-31).
E. road_event ("what is on the road") | scenes/road_actions.py:452 | RoadEvent or RoadAidEvent | effects
   fact/mark/lead/danger
   (road_actions.py:814-835 `road_effects`), a stop place (`roads.make_stop`), `keep_landmark`
     (road_actions.py:536-556). Inside (RECORDED).
   Kept: world_state news, a place's `marks` (last 12), discovery leads, world_state `landmarks` (last
     `landmarks_kept` 12,
   road.yaml:43), the player's road stop.
F. populate_place and npc_profile ("who lives here") | npc/life.py:128 and npc/life.py:263 | residents batch; profile
   | slots come from
   data (the place's residents) and from `_plan`; the model names and describes (npc/life.py:186-215). Arrival creates
     `FIRST_BATCH = 4`
   (life.py:46) then backfills. Called at world.py:955, engine/starts.py:92, engine/events.py:957. Kept: npc records,
     place
   `populated`/`residents`. Asked in the budget list as `populate_place` answer_tokens 1500 (budget.yaml:53). Not in
     `asked_outside`.
G. situation_parts | engine/situations.py:590 | SituationParts | outside (budget.yaml:36); checked and written by
   `situation_parts.register` (people made at most `new_per_town_day: 2` a day in a town, situations.yaml:200). Kept:
     world_state threads.
   (Read only the header of situation_parts.py and the call sites.)
H. event_judge | engine/situation_parts.py:1412 | judge parts | outside (budget.yaml:37). Rules a situation's own
   changes by the situation
   ruling words (see 1c.7). Kept: situation record `th["changes"]`.
I. pulse_thread, pulse_motive, pulse_cataclysm, thread_telling, moment, arc_story, board_stakes | engine/pulse.py:389,
   734;
   engine/events.py:1065; engine/threads.py:532; engine/moments.py:151; scenes/arc_actions.py:182; engine/stakes.py:93
     | world events,
   not answers to a player line. Listed so the set of "model invents world content" calls is complete (COUNTED: grep of
   `generate("` task names in engine scenes llm npc = 45 distinct, listed at the end of this section). Not read beyond
     their call lines.
J. feat_reading and feat_size ("how big is this feat") | engine/body.py:247, 255 | Feat, FeatSize | never called in
   play (see 1b e).
K. audit_compare reads over an act (not existence, but "what is this thing the line means"):
   - engine/improv_material.py:97, MaterialRoles, menu of the actor's held things and things lying here; the model
     picks a menu key and
     copies words from the line; engine checks the words occur in the player's text (improv_material.py:101-178).
       Flag-gated.
   - engine/registered_opening.py:77, OpeningIntent, which registered passage. Flag-gated.
   - scenes/object_inspection.py:125, 202, 278 (task `canon_check` reused): which visible object an answer or line
     means; matches
     must quote the object's public name or appearance (object_inspection.py:132-141). Outside.
L. canon_extract and canon_check ("what did a speaker claim, does it contradict") | engine/canon.py:120, 573 |
   CanonCheck, Extracted |
   section 5. Outside (budget.yaml:32).
M. NOT model: `check_actions.lore` (scenes/check_actions.py:219-239) answers "what do I know about this" from
   data/world/lore.yaml by
   counting words of the line in each fact's text, adds the fact id to `c.knowledge`; none found -> "they know nothing
     more". `perception`
   (209-218) tells the narrator to use only what is in the scene and "Never invent hidden objects or secrets" (prompt
     text).
N. NOT model: "who is this person" for an act is `ruling._person_status` (ruling.py:65-117): by proper name, first
   name, id as given
   or spaced, epithet, role; statuses here/gone/unavailable/new. The interpreter's own target choice
     (`interpret_action`, 16 call sites
   by COUNTED grep) was not read.

All distinct `generate("<task>"` names COUNTED in engine scenes llm npc ui storage services core (grep -o):
  canon_check, audit_compare,
interpret_action, narrate, npc_remark, hire_chat, generate_lessons, work_offer_read, work_barter_decide,
  thread_telling, spell_rank,
situation_parts, situation_agree, ruling, relief_check, read_trade_passage, pulse_motive, pulse_cataclysm,
  plausible_object, persona_details,
party_intent, pair_dynamic, overheard, npc_parting, npc_decide, npc_conversation, named_spell, moment, mentor_voice,
  mentor_speech,
mentor_chat, loot_name, lesson_want, goddess_line, feat_size, feat_reading, exchange, event_judge, combat_interpret,
  classify_field,
clarify, canon_extract, camp_intent, board_stakes, audit_meaning, arc_story, act_ruling. Tasks called by a variable
  name (for example
"discovery", "road_event", "populate_place", "npc_profile", "pulse_thread") are not in that grep; I found them by
  `grep '"<task>"'`.

---------------------------------------------------------------------------------------------------------------------------
## 4. How the world grows during play

Table: invented thing | function | store | caps. All READ unless marked.

| Thing | Function (path:line) | Lands in | Caps |
|---|---|---|---|
| Part of a place, from the act's need | features.adopt via make_room (ruling.py:286-298; features.py:413) | entity ref `feature:<place>:<slug>` (features.py:54, register 303) | features.yaml budget most 9 parts per place, per_hour 3 (features.py:381-388; yaml:91-96) |
| Part named by the narrator | `adopt_from_passage` (part_actions.py:1085-1102), called at world.py:4688 | same | adopt_per_passage 2 per passage; kind must be in `kinds_here(place)` |
| Part the player walks to | `part_move(dest, text, adopt=True)` (world.py:5255; part_actions.py explore_parts 852) | same | same budget |
| Parts grown by going deeper / first visit | features.grow (features.py:390), ensure (339) | same | first_visit 3, same most and per_hour; rolled by engine rng seeded by campaign seed |
| Thing for an act | objects.make (objects.py:101), via ruling.py:308 and markers.place_marker | entity `object:<place>:<slug>[:n]` | objects.yaml per_place 6 unowned non-authored things (oldest untouched go: `trim` objects.py:307); fade_days 30; carried_most 4 (objects.py:244) |
| Place mark ("remembered here") | world.add_mark (world.py:4221-4226) | PlaceState.marks (campaign.py:71) | last 12 |
| Person for an act | ruling.appear (ruling.py:316) | npc record, place residents, ws.present | APPEAR_PER_DAY 2 per place per day; the day count is `ws.__dict__["_appeared"]`, an attribute of the scene object, not in the store (ruling.py:273, 343) |
| Place off the map | discovery.make_place via invent_discovery (explore_actions.py:149-161) | kv `discoveries`.places, put on the map by apply_all (discovery.py:21) | explore.yaml caps total 40, per_place 3; types safe_types and wild_types; minutes 20..150; residents at most 2 roles from invented roles |
| Shorter way (track) | discovery.make_track (discovery.py:83) | kv `discoveries`.tracks, world.add_road + link | same total 40; must save 15 percent or more and 45 minutes or more; `to` from REACHABLE |
| Rumour lead | discovery.add_lead (discovery.py:127), from road events | kv `discoveries`.leads | leads 12, leads_per_place 2, stale after 60 days |
| Hidden story object (theft) | law_actions.create_object (259) | NPC.hidden or PlaceState.hidden | one plain record per holder (the `plain` test, law_actions.py:264-267); keys extra; locks max 3 per place |
| Lock | law_actions.lock_for (244) | PlaceState.locks | law.yaml:58 max_per_place 3 |
| Residents of a place | npc.life.populate_place (186) | npc store | by data residents; FIRST_BATCH 4 at arrival |
| Road stop place and its people | roads.make_stop via road_actions.py:475, ensure_road_place (36) | player.road, place for the stop | not read for caps (GUESSED) |
| Road landmark | road_actions.keep_landmark (536) | world_state landmarks | landmarks_kept 12 |
| News | pulse.add_news from discovery and road events (explore_actions.py:166-168; road_actions.py:814+) | world_state | not read |
| Situation people and parts | situation_parts.register | npc store, world_state threads | new_per_town_day 2 (situations.yaml:200) |
| Chalk door (a fight or ability, outside this subject) | features.yaml:124-136 | not read | cap 48 minutes 15 (yaml) |

Roles are not invented in play: `World.invented_roles()` returns data roles written without `invented: false`
(world/loader.py:345-347). Models name roles only from that list (act.py:96, 216; discovery.py:74;
  contracts.py:2034-2037).
Entity lifecycles: every saved entity is begun with `entities.begin` and moved with `entities.move/transition` under the
moves of data/rules/lifecycles.yaml (entities.py:178-209, READ). The entity store is the save's `entities` table
  (entities.py:11-13).

---------------------------------------------------------------------------------------------------------------------------
## 5. "Truth", "canon" and "facts"

TRUTH (engine/truth.py, 706 lines, READ). One assembly per turn of "what is true at this moment", read by every
  speaker and checker
(truth.py:1-15). A `Fact` is a line plus who may know it (`known` set: all, player, party, narrator, `npc:<id>`,
  `groups:<g>`) (truth.py:37-47).
`Viewer.sees` applies the tags (71-83). `Scene` builds facets lazily and caches per turn key (96-132, 253-260); facets
  are `here`,
`present`, `town`, `board`, `happenings`, `news`, `fallen`, `lately`, `player` (truth.py:376-630) and each profile
  (townsfolk, hire, maren,
banter, narrator) names which it reads (data/rules/truth.yaml:36-41). `present_people` is the single list of who is
  here for the narrator,
interpreter and audit (truth.py:136-143, 308-359). It also holds the speech check: `coined` finds a proper name the
  speaker was not given
and `absent_here` a building the town lacks (truth.py:663-706), called from llm/gateway.py:378 and
  llm/contracts.py:870. It is built from
the engine's own records and has no save call (COUNTED: grep -c `store.save|save_` engine/truth.py = 0).
Call sites:
`truth.scene_of` appears in 20 lines across scenes and engine (COUNTED grep `truth\.scene_of(` = 20).

CANON (engine/canon.py, 685 lines, READ). What a COMPANION or MENTOR (a dict member, not a townsperson npc) has said
  about themselves, kept
so later answers agree (canon.py:1-10). `extract` is one model call, task `canon_extract`, returning typed claims
  (canon.py:563-596);
`route` decides which bucket (609-626); `vet` embeds and compares with known facts, and one `canon_check` call judges
same/contradicts/new when similarity is at least `SIM_CANON` 0.62 (config.py:110; canon.py:103-162). A claim that
  cannot be checked
waits in `unsettled` (cap 12, 2 rechecked per keep, truth.yaml:93-96; canon.py:411-443). Buckets and caps
  (canon.py:168-177):
backstory 60 (permanent), trait 20 (permanent), possession 8 (10 days), intention 6 (30), commitment 6 (until ended),
  moment 6 (1 day),
situation 6 (14), opinion 16. Claims about the world are kept only as that person's `beliefs` (max 30), "theirs, never
  the world's"
(canon.py:398-404). Held on the member dict. Used by banter_actions.py:765, party_actions.py:874, quirk_actions.py:307,
mentor_actions.py:308 (engine/mentor.py:434), camp_actions.py:482.

FACTS (three different things in this tree).
(a) engine/facts.py: the fight's typed outcome records (`Fact` pydantic: n, round, kind, by, on, result...), written
  by `facts.write`,
    trimmed to `combat.yaml facts_keep` (facts.py:1-14, 53-70, 244-263). Nothing to do with the world's truth.
(b) world/loader.py:129: `Fact(id, text, known_by, found_at)` from data/world/lore.yaml; `facts_known_by` and
  `facts_found_at`
    (loader.py:349-353). The only code I read that answers a lore question from them is `check_actions.lore` (M above).
(c) truth.Fact (above) and ledger rows ("the turn's record", engine/ledger.py: `add`, `told`, `this_turn`), which the
  narrator is told as plain
    facts (ledger.py:132-143 docstring). `facts.py` in the START list is (a), not these.
How they differ: truth = viewer-tagged lines rebuilt every turn from engine state; canon = a speaker's own claims,
  kept per speaker with
cap and check; facts = three unrelated record types as above; lore (b) is authored data.
Also in the START list: engine/entities.py is "the registry": `identity(ws, ref)` answers "who is this" (name,
  pronoun, people, kind)
for player, Maren, hire, companion, captive or npc (entities.py:55-87) and keeps lifecycle states for entities with no
  record of their
own (hire fallen, captive, feature, object) in the `entities` table (entities.py:1-13, 178-209).

---------------------------------------------------------------------------------------------------------------------------
## 6. Settings that switch these paths on or off

All of these are environment variables read once in config.py, "default" = what the shipped game runs with when unset
  (READ config.py).
| Key | File | Shipped | Gates |
|---|---|---|---|
| IMPROVISED_EFFECT_CHOICES (env DND_IMPROVISED_EFFECT_CHOICES=1) | config.py:17 | off | place_effect in the act schema and prompt (act.py:233, 295); `offer_effect`/`answer_effect`/`land` (world_improv.py:264-335); the whole improv.yaml effects `changes` path; cache key of contract rulings |
| REGISTERED_OPENING | config.py:18 | off | `registered_opening.selection` and `.finish` (act.py:838, 905-910) |
| OWNED_ACT_SEMANTIC | config.py:20 | off | `improv_material.check` (act.py:842-851) |
| OWNED_ACT_AUTHORITY | config.py:19 | off | `owned_act.check` when SEMANTIC is off (act.py:852-861) |
| LODGING_AGREEMENTS | config.py:16 | off | extra object rules in `_chain` (act.py:592, 616-620), the no-contradicting-rumour note (1200), `objects.change` evidence (objects.py:~300) |
| ACTION_CONTRACT_PILOT | config.py:2 | off (unset) | sets `store.contract_pilot` for NEW campaigns (campaign.py:388), which opens scenes/contract_ruling.py and the physical object paths in features.register/objects.make |
| ACTION_CONTRACT_DISCOVERY | config.py:3 | on (anything but "0") | not read where it is used (GUESSED: reader comparing direct offers) |
| PHYSICAL_PLACEMENT | config.py:5 | off | world.py:1154 (opening steps); not read further |
| INVESTIGATION_EVIDENCE, OBSERVATION_PAGE_TRIAL, PERCEPTION_SUBJECT_AUTHORITY | config.py:23,24,15 | off | witness evidence (investigation.py:329) and perception scoping (check_actions.py:109); not read further |
| DECLARATION_READING | config.py:6 | "" | world.py declaration play (world.py:5442-5444 region); not read further |
| marker_relations | data/rules/objects.yaml (`marker_relations: false`) | false | `markers.enabled()` (markers.py:8) so `markers.reading` returns None and the "place X beside Y" path is dead |
| observation_answers.mode | data/rules/voice.yaml:7-8 | "off" | observation_answers.capture/for_step (observation_answers.py:187-190, 361-363) |
| EMBED_ENABLED | config.py:101 | True | canon `_sims` uses embeddings, else word overlap (canon.py:96-100, 66-71) |
| SIM_CANON, SIM_RESTATE, SIM_TOPIC | config.py:105-110 | 0.62, 0.80, 0.60 | canon thresholds |
| RULING_PROTOCOL | engine/act.py:25 | 2 | code constant, not yaml: with 2 and the flag the place_effect addendum is added |
| act.yaml kept.per_character 64, kept.days 60, most_changes 8, pending.* | data/rules/act.yaml | as listed | sizes (no on/off switch) |
| budget.yaml asked_outside includes act_ruling, canon_extract, canon_check | data/rules/budget.yaml:30-45 | listed | where the call is made (outside the transaction), not whether |
No data/rules yaml key I found switches the improvised act as a whole on or off. The old path was retired:
  tools/sim/act_switch_603_test.py
header says "every improvised line outside a fight goes to the act's one ruling ... The old path, ruling.run and
  world_improv.resolve, is retired".

---------------------------------------------------------------------------------------------------------------------------
## 7. Tests in tools/sim that pin these (names and the first-line claim, READ the docstring line)
Act path:
- act_ruling_594_test.py: ruling asked and kept, codes checked, reuse rule, `read` rows.
- act_595_test.py: act() as the one ruling outside combat; targets, kept ruling, check, needs made once, roll, writers.
- act_switch_603_test.py: every improvised line outside a fight goes to the act's one ruling; old path retired.
- act_grammar_606_test.py: the grammar built for the call.
- act_bounded_609_test.py: a success never goes past what was ruled (`works`).
- act_beyond_613_test.py: "beyond" is a no; two other fixes.
- act_done_703_test.py: an improvised act always ends in a readable outcome.
- act_moves_situation_600_test.py: an act moves a situation in one call; force rules.
- act_needs_823_test.py: change dependencies through partial results and situations.
- act_waits_596_test.py: an act that could not be ruled waits and is never rolled unruled.
- ruling_test.py: the old ruling engine/ruling.py (means, consistency, kind, budget).
- rulings_421_test.py: improvisation fixes from the f395 night.
- ruling_bounded_610_test.py, ruling_claims_616_test.py, ruling_either_611_test.py, ruling_moves_607_test.py,
  ruling_eval_paths_601_test.py: corpus measures of fair rulings, old vs new path.
- rulings_after_684_test.py: a situation's ruling never spends the time the player's own line needs.
- ruling_recording_c181_test.py, ruling_source_c201_test.py: recordings keep the contract; checks against the player's
  actual line.
- person_need_c100_test.py: an act reuses a person here, cannot summon someone known elsewhere, can introduce a
  stranger.
- objects_592_test.py: things in the world are saved entities.
- body_feats_623_test.py: feats of the body (patched reading), warned drop and death.
- targets_593_test.py: targets by code and the closed change list.
- improv_material_c187_test.py, owned_act_c187_test.py, improv_outcome_c201_test.py, improvised_effect_c181_test.py,
  contract_ruling_c209_test.py, contract_physical_c209_test.py: the flagged trials (material roles, owned acts, place
    effect choices, contract rulings).
- act_ruling and road: road_relief_waiting_c210_test.py, road_rescue_c210_test.py (read key shapes from act_rulings;
  line refs earlier).
Combat improvisation (not this path, share the word): improv_test.py, improv_data_567_test.py, improv_odds_568_test.py,
  improv_contest_569_test.py, improv_ground_570_test.py, improv_dice_repro_test.py.
World invention: features_test.py (parts, adoption, growth, search), known_part_812_test.py,
  narrated_landmarks_c109_test.py,
  vantage_704_test.py (climb for a view shows real places), map_reopen_754_test.py (a found place keeps its map spot),
  fresh_world_434_test.py (a fresh world per campaign), locks_test.py and law_test.py (plausibility call for hidden
    and locked things),
  visiting_role_856_test.py (roles written only in data are never invented).
Truth and canon: truth_test.py (one scene per turn, view by viewer, town facet), plain_world_test.py,
  world_facts_test.py (what exists in
  Meravia at creation), canon_closed_435_test.py (canon check fails closed), canon_route_test.py (where a claim goes),
    identity_test.py (registry).
The tree-wide pin of the f470 ratchet is prepared_470_test.py (RECORDED set at :29-32 names discovery, ruling,
  plausible_object, road_event,
  classify_field among tasks still asked inside an operation).
I found no sim test named for discovery or explore invention by file name (COUNTED: `ls tools/sim | grep -i
  "disc\|explor"` = 0 files);
  the files that mention explore are listed in my grep: claims_482, known_part_812, line_patterns_648, map_reopen_754,
    open_twice_733,
  quarry_intent_c108, reopen_declared_751, rollback_455, told_661, vantage_704 (not read for what they pin).

---------------------------------------------------------------------------------------------------------------------------
## 8. Same job in more than one place

(a) Ruling an improvised attempt:
| | engine/act.py | engine/ruling.py |
|---|---|---|
| Task and contract | act_ruling, ActRuling (contracts.py:1987) | ruling, Ruling (contracts.py:556) |
| Asked | outside the transaction (budget.yaml:38) | inside (prepared_470_test RECORDED) |
| Callers | world.py:3857, 5467, 7046, take_up | scenes/road_actions.py:775 only (`get_past`) |
| Changes | up to 8, by target code, from changes.yaml | up to 2, by part name from features.yaml becomes (contracts.py:602) |
| Kept | act_rulings, per character, 64 | nothing |
| Needs made | act.make_needs -> ruling.make_room | not made on that path |
| Odds | calls ruling.odds | defines ruling.odds; road_actions.py:796 and engine/road_rescue.py:175 and engine/shared_support.py:320 also call it |
ruling.py's `verdict`, `make_room`, `appear`, `refuse`, `odds`, `standing`, `means_of` are used by act.py (act.py:469,
  486, 871, 1095, 1144);
so ruling.py is both the old path's file and the shared helper file for the new one.
(b) Odds from an attribute and a skill: `checks.chance` (checks.py:41), `checks.improv_odds` (checks.py:85),
  `ruling.odds`
(ruling.py:360, which re-derives `base_odds + (attr - center) * weight` by hand at 370 instead of calling
  improv_odds), `world_improv.odds_for`
(world_improv.py:58). Combat has its own (combat_improv, improv_odds_568_test.py header: one formula).
(c) Making a person for a line: `ruling.appear` (ruling.py:316), `npc.life.populate_place` (life.py:186),
  situation_parts.register (new
people, situations.yaml:200), road stop people (roads.make_stop, not read), `discovery.make_place` residents (roles
  only, discovery.py:74).
Their per-day caps differ: 2 per place per day in-memory (ruling.py:33), 2 per town per day (situations.yaml:200).
(d) Making a part of a place: `features.adopt` (named by ruling, narrator or player move), `features.grow` (going
  deeper),
`features.ensure` (first visit), `features.register` (the one writer all three use, features.py:303).
(e) Making a thing: `objects.make` from `ruling.make_room` (ruling.py:308) and `markers.place_marker` (markers.py:196);
hidden story objects are a separate store, dict records on NPC.hidden / PlaceState.hidden (law_actions.py:278), not
  entities.
(f) Place marks: `world.add_mark` (world.py:4221, cap 12) and seven other direct writers of `PlaceState.marks`:
  events.py:699, events.py:1238, objects.py:154, pulse.py:885 (cap `marks_keep`), stakes.py:185, town_memory.py:63
  (cap `cap`), road_actions.py:820 (cap 12). COUNTED: grep `\.marks = ` in engine scenes = 8 lines.
(g) Answering "what is known about this": `check_actions.lore` (data lore by word overlap), `truth.py` facets (engine
  state by viewer),
`canon.py` buckets (speaker claims), `entities.identity` (who someone is). None calls another.
(h) Deciding which listed object a line means: `world_improv._subject_ref` (world_improv.py:218), `act_object_scope`
  (act_object_scope.py),
`improv_material._read` (menu keys), `scenes/object_inspection._described_choice` (canon_check on public names),
  `objects.same_thing`
(objects.py:60) used by act.denied and others. Four readers each with their own matching rules.
(i) Refusing in the world's words: `ruling.refuse` (ruling.py:348), `act_outcome.unsupported` (act_outcome.py:112),
  `ws.refuse_for`
(world.py:2858), `ws.refuse` (world.py:2851), `told.say("lacks_good")` (act.py:882).

---------------------------------------------------------------------------------------------------------------------------
## Not covered
- engine/reactions.py (what `Acted` heat does), engine/situation_parts.py beyond its header and `keep_changes`,
  engine/situations.py,
  engine/events.py, engine/pulse.py bodies; npc/life.py beyond lines 180-265; scenes/investigation.py and
    object_inspection.py beyond
  the model calls; engine/registered_opening.py, owned_act.py, act_object_scope.py bodies (flag-gated);
    engine/road_rescue.py and
  road_relief.py bodies; the interpreter's own target resolution (llm/, engine/candidates.py).
- Who reads `PlaceState.marks` and `hidden` beyond world.py:499, 525, 4529 (listed by grep, not read).
- Caps for road stops, news, and what engine/roads.make_stop makes.
- I did not read any test body; section 7 gives docstring first lines only.
