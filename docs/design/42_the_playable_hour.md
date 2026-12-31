# 42. The playable hour

A plan, **approved by the owner on 2026-11-23** after Codex's cold review and the revision that followed it. It replaces
doc 35 (play first), an untracked draft that was never approved. Written against play/faults at a4b37a7 (the highest feature
built is f806). The owner's answers are under "Approved". **From that approval the scope is frozen: anything new goes to the
owner at a gate, not into the running plan.** Four decisions the owner made before the plan was written are recorded first.

Every claim about the code was read in the code. A file and line with no mark I read myself; one marked *(h)* was read by a
read-only helper and not read again by me. Where the code did not match what this plan was asked to assume, it says so under
"What the code says that the brief did not".

**Revised 2026-11-23 after Codex's cold review.** Its findings were checked against the code and nearly all stood, several of
them against claims this plan had made wrongly. What changed, finding by finding, is under "Changes after the cold review" at
the end. Codex's suggested answers to the five blocking questions are set beside mine in the questions, as recommendations:
the answers are still the owner's.

## In a line

One hour on one route (the south fields, Parth, the Greywood) that is fun by the owner's definition: "immersive gameplay with a
feeling that my decisions matter", where "creativity is the only boundary to what is possible" and the game rewards creative
solutions. The work is whatever stops that hour being true today, in this order: two small fixes, the fight's ground made
readable, a baseline on the owner's card, then the three things the blind plays showed doing visible harm (a line misread into a
trade or a kill, a price spoken that the engine ignores, an outcome told that never happened), then the things a passage
mentions, then play and tuning.

## Decided (the owner, recorded 2026-11-23; GOALS.md's row)

1. **The playable hour is the next milestone.** One starter route (Parth and the road toward the Greywood), tested by the owner
   and by repeatable AI runs. The AI runs count misreads, results the prose contradicts, stand-ins and turn times; the owner
   judges whether it is fun. Work outside the hour waits, and tuning the starter route is allowed.
2. **For trades, items, kills and refusals, the engine states the result before the prose, and the prose may not contradict
   it.** This replaces "the second answer stands" for those claims. The owner reads the result lines before they ship.
3. **Spoken bargaining binds a price through an engine quote:** who, what item, how many, the price, then an explicit
   acceptance. It replaces f798's narrower fix (f798 was never built: it is in docs 37, 40 and 41 and in no code or test).
4. **Decide then speak is closed** (already GOALS.md's row of 2026-11-22).

## Approved (the owner, 2026-11-23; GOALS.md's row)

The mechanics and the order of work are approved, with these answers to the questions at the end.

- **Questions 1, 2, 3, 6 and 7: as recommended.**
  - *1, the reader's slice:* approved as the last thing built in step 4, an experiment nothing else waits on.
  - *2, a protected passage that fails twice:* the engine's lines alone. The share of such turns that is acceptable is named, on
    the owner's card, when 4d's count gives it and before the rule goes on. *Changed 2026-11-23, the owner (GOALS.md, f811):*
    not for the 3060; the 3060's estimate is shown beside it and decides nothing until the owner says the game is fun.
  - *3, bargaining:* it moves the price. The buying tiers that exist, a table of its own for selling, one counter per
    character, trader, item and game day, kept across a load.
  - *6, a move that names its zone:* yes, with the one rule drawn out first and a live comparison.
  - *7, the scene's things:* decided after the owner's play that follows step 4; first use as a bounded trial; the change to
    Stage 5's timing held for a decision of its own.
- **Question 4:** buying at a listed price commits in one line; selling always quotes first; and the quote's line says so
  plainly.
- **Question 11:** the owner raised the ordinary-play cap to fifteen on 2026-11-27, superseding the November 23 limit of three. [Owner decisions](../../GOALS.md#owners-decisions)
- **Question 16:** the decide path is removed inside the hour, once 1b is kept.
- **Question 17:** the additions to the timeline and the key for every measured change are accepted, with one amendment:
  **every key gets its keep bar written in this doc before it is measured,** so a card session's decisions are mechanical and
  only borderline results come to the owner.
- **The scope is frozen from this approval.** Anything new goes to the owner at a gate, not into the running plan.
- **Phase 0 is done when the commit that records this lands.**

**Still open, and none of it holds phase 1.**
- Question 5 (flanking): **Ground is in the plan and is a section of the fight pane (the owner, at the start of phase 1,
  2026-11-23).** It shows what exists, as recommended; only a positional rule would be new scope and so a gate's.
- **Multiplayer is a way off, and what is built now keeps it in mind (the owner, the same day):** every feature of this plan
  takes a character id and never assumes the one player; Ground, the recap, a quote and a counter are each some character's.
- Question 7's last line: whether 5p is built whatever becomes of step 5. Asked again when phase 4 opens.
- The selling table's numbers (4h), and the share named for question 2: each the owner's, each at its gate.
- The keep bars under "Measured changes": confirmed by the owner on 2026-11-24, item 3 of Phase 1's gate report ("confirm";
  GOALS.md's owner's decisions, the row "Doc 42's Phase 1 gate"), except R6's, which another session's row proposed and
  which stays to be confirmed. Whether the owner's "confirm" covers R6's bar has been asked of the owner and is not answered.
- Questions 8, 9, the rest of 10, 12, the dates of 13, and 14 and 15.

## The hour's test

Beyond correctness, the hour passes when the owner can do this, more than once, without opening a side pane to find out what
really happened:

1. try a creative solution;
2. see what it changed, stated by the engine and told by the prose in agreement;
3. decide the next move from that result.

A refusal passes the test when it says why in the world's terms and leaves a next move. A success that changes nothing a later
rule reads does not pass it. The AI runs cannot judge this; they count what would break it.

**Where the test is judged (the owner's concern, 2026-11-23).** In a fight this plan cannot pass it: a song, thrown sand or a lit
torch is still one of eight generic effects until combat moves onto the act's ruling. So:
- **The creative test is judged outside fights first:** a bargain, a theft, a bribe, a thing the scene holds or a passage
  mentioned.
- **A fight is judged on what this plan gives it:** the ground can be read, a position can be chosen, a wind-up can be stepped
  out of, and every action of the round is accounted for.
- **The combat plan is written while step 3 waits for the card** (the owner: "I'd do that"; question 10). A plan on paper
  changes no fight. Whether its build is inside the hour or the milestone after it is decided when the plan is read.

## What the code says that the brief did not

These change the plan, so they come before the designs.

| The brief assumed | The code | What the plan does |
|---|---|---|
| A slice of the one reader "behind its existing switch" | No switch exists and nothing of doc 39 is built: no reader key in data/rules, no typed slots, no grammar built for a line. engine/actions.py holds `fills` (field names), `verbs` and `words` only *(h)*. | The slice has to build the smallest framework first (4f). That is the largest and least certain piece of the plan. |
| "The flanking condition under each enemy" | There is no positional flanking. Two things carry the name: a blow from an ally stamps the foe `flanked` for a round (engine/combat.py:1883) and a move of the Flanking shape then hits harder (combat.py:2312); and a foe's own `flank` behaviour multiplies its blow when two or more foes stand *(h, engine/behaviors.py:207)*. | Ground shows what is real, and only when it bears on this character. A positional rule would be a new mechanic (question 5). |
| Neighbouring zones "with how to get there" | A fighter cannot choose a zone. The fight's reading holds `move: closer, back, high_ground` (llm/contracts.py CombatIntent), and act_move (combat.py:2847) picks the zone itself. "Fallen timber (cover)" is a real forest side zone (data/rules/battlefields.yaml) that no typed line can ask for. | Listing zones the player cannot go to would be a facade. Step 2 adds a move that names its zone (2c). |
| The narrator told the ground "at the opening and when it changes" is to be built | Built since f571: THE GROUND at the opening, THE GROUND NOW each round when it differs from what was told (engine/battlefield.py:343 to 411; scenes/combat_scene.py:301, 882 *(h)*). | Not built again. Only the check against invented terrain is new (4e). |
| "The live gate can run the fixed route" | The gate's script starts at `start: green`, which is level 13 and past the tutorial (data/rules/starts.yaml), with a party of two, and its course is country, fight, camp, then Parth. It is not the starter route. tools/nightrun.py makes its own scratch save from a seed and has no option to start from a save. | Step 3 adds a level 1 start, the hour's script in short segments, and a start from a kept save (3b). |
| "The reading test alone stubs everything downstream" | True, and narrower than that: tools/interp_eval.py --live sends on to the model only a call whose answer is an ActionPlan (interp_eval.py:65) and keeps every other call on the stand-in. It measures the reading of a line outside a fight and which handlers ran. It does not measure a fight's reading, nor what the player was shown. | Reading outside a fight is measured there. A fight's reading needs the tool taught to send that call on too (3b). Contradictions and times are measured only through the real turn. |
| "The road toward Greywood" | Parth to the Greywood is a 30 minute walk *(h, data/world/places.yaml:32)*. A road event needs a trip of 3 hours and a stretch of 120 minutes (data/rules/road.yaml:4 and 5), and the roll is never made on a walk's last leg (scenes/road_actions.py:83). No chance event can happen on that road today. A road a situation has shut still stops the walk at its barrier (f541, road_actions.py:69). | A tuning question, not a build (question 8). |
| "The player's own cart or mount" as an anchor | A mount is a field of the character (storage/campaign.py *(h)*) and is in no scene or fight as a thing. No cart exists in the game except as a word in objects.yaml's tags. | The mount is an anchor where the character has one. No cart is built. |
| "The world's ruling, per my decision on plausible requests" | The ruling that exists is the act's (engine/act.py, engine/ruling.py): yes, yes at a cost, or no, kept so asking again does not roll again. "Not here but somewhere else" is not one of its answers *(h, ruling.py:35 to 57)*. | Step 5 uses the ruling that exists. The fourth answer is named as owed, not built in the hour. |

## What the code does today, by subject

**Trade.**
- **A sale can change buyer silently.** scenes/inventory_actions.py:1124 to 1126: the named person is the buyer only if their
  role buys that kind of thing; otherwise the code takes whoever present pays best. The only sign is the purse line naming the
  real buyer. That is "I hand the smith the chain shirt" sold to the merchant.
- **A question sells.** There is no kind of action for asking a price. scenes/plan_repairs.py:107 turns a `give` whose line
  holds "how much" or "what would you give" into a `sell` (f429), and on_sell has no guard for a question. That is "What would
  you give me for them?" sold at once. The one guard that exists (`only_asks`, f660, scenes/pastime_actions.py:87) is word
  matching and is called from on_haggle alone.
- **A haggle buys at once.** on_haggle (pastime_actions.py:96) rolls persuasion, and on a success buys at 75%, 85% or 95% of
  the price (data/rules/pastimes.yaml:18) in the same turn. There is no haggle for selling. The price won lives in
  `haggle_factor` for that one purchase and nowhere else.
- **No quote exists.** A seller is told their wares and prices (npc/prompts.py:328, "quote them exactly"). They are not told
  what they buy or what they would pay for anything the player carries, so every buying price a person speaks is invented.
- **Nothing checks a price or coin in speech.** The coin check (engine/purse.py found, f797) runs on the narrator's tasks only
  *(h)*; engine/truth.py check_speech looks for a coined name and a building the town lacks *(h)*.
- **The coin check asks only whether any coin moved.** `found` returns clean as soon as the turn moved any coin at all
  (purse.py:88). Five copper paid and fifty silver told passes it. It holds no sum, count, item or direction to the row.
- **A sale writes no row for the goods.** finish_sale writes the coin's row through purse.move and nothing for the item that
  left *(h, scenes/shop_actions.py:266)*. A gain has a row (`gained`); a loss has none.
- **The result comes first only where the handler happens to print it first.** When an operation commits, release()
  (scenes/world.py:1502) shows at once what it said before its first marker (a passage asked for); what it said after the marker
  waits behind that passage. "Paid", "Sold ... to ... for", "Gave", "Harvested", "Gathered" and "Found" are printed before the
  passage is asked for *(h)*, so they lead. Nothing holds a handler to that order, and no test lists the ones that print after.
- **Not every refusal has a line or a row.** `self.refuse` (world.py:2172) prints why and keeps what did not happen. A purchase
  the purse cannot cover does not go through it: it asks the narrator to "show the awkward moment" and halts
  (scenes/shop_actions.py:176 to 181), so that refusal is prose alone. How many more there are has not been counted.
- **The only ending without a passage is the stand-in.** A telling that did not commit prints a plain line for each row not yet
  told and is marked `stand_in` (world.py:1585 to 1593). There is no ending that leaves the result lines to stand by themselves.

**An attack outside a fight.** on_attack (scenes/world.py:4566) starts a fight only for a creature in view (`self.wildlife`), a
prisoner, or a creature of the place's roster that it then goes looking for. A dungeon chamber's occupant the player fled from
is none of those, so "I attack the ochre jelly" was not read, the game asked back, and the answer went to the act's ruling, whose
passage told a kill. Nothing stops a passage outside a fight telling a creature dead *(h: no such check in engine/phantoms.py,
voice_rules or the gateway)*.

**The fact checks.** llm/gateway.py sends a passage back for a creature not there, for coin (only when no coin moved) and for
stiff speech, each with its own flag, the first reason only *(h, gateway.py:254 to 256)*. Doc 40's one fact pass and "the prompt
said back" are not built. `contradicts_nothing` and its fixed line ATTEMPT_ONLY still stand (engine/voice_rules.py:184, 193 *(h)*).

**The fight.**
- **The pane already holds** each fighter's zone, row, who they are engaged with and whether they stand elevated
  (scenes/combat_scene.py:376 to 416). It holds no list of zones, no tags, no ways between zones and no wind-up.
- **A wind-up is stored:** `Fighter.winding = {target, round}`, landing on that foe's next turn (combat.py:3303
  resolve_telegraph). It finds air when the target is down or gone; or when the target moved in that round or after, the foe no
  longer holds them engaged, and their pace is not slow; or when the foe cannot reach them. An ally covering the target in the
  same zone takes the blow instead (combat.py:3296). Leaving the zone is neither needed nor enough. Only elites and huge foes
  wind up.
- **A death has one step, and it is not the published event.** Every fall ends in `fall_step` (engine/damage.py:534, f768),
  which holds the fighter, the cause and how. A foe that yields or runs leaves through `leave` (combat.py:1097, called from
  engine/behaviors.py:72). The event the bus carries, CreatureKilled, is published later, at victory, by `record_kills`
  (scenes/guild_actions.py:497, called from scenes/combat_scene.py:1155 and for a yielded foe put to death from
  scenes/arc_actions.py:97), and holds the creature's kind, level and rank: no fighter and no round
  (engine/domain_events.py:224). Fled is the player's own flight (combat_scene.py:1064).
- **Leaving is priced:** everyone engaged with you gets a parting blow, unless an ally who can hold stands in your zone or you
  are sure-footed (combat.py:2807). A climb, a jump or hard going costs the whole action *(h, battlefield.py:65)*.
- **The round is recorded three ways, and the window shows one.** `combat.log` (strings, 165 writes in 22 files) is shown only in
  the terminal; `combat.story` (315 writes) is the narrator's EVENTS; `combat.hits` (blows and heals) is the only one the window's
  log draws (ui/gui/web/app.js:1290).
- **Found when 2a was planned (f809):** the bare log writes are 161 in 16 files, not 165 in 22. The log is not append-only (a blow's line is inserted, a flurry rewrites its slice) and its length feeds a wording choice (engine/combat_improv.py:83), so it cannot become a view of anything. A fourth record exists, `combat.told`, the player's notes (f661). And not every death ends in `fall_step`: an unmade summon or pact body, a yielded foe put to death after the fight, and the yielding at a fight's end are outside it.
- **What a player in the window never sees today:** a control resisted (logged and told, no hit record); a status refused after
  the mana was spent, which some paths log and tell (Unyielding, engine/effects.py:315) and at least one does not *(h,
  combat.py:2690)*; a move between zones (the zone is named only for closing and falling back); a guard set; an improvised act
  that failed; a turn lost. This list is mine, from reading, and is not complete: 2a's first test makes the list.
- **"Won, in N rounds" is the window's reading of the engine's next round.** `finish_round` adds one to `combat.round` after it
  has set the fight over (combat.py:3519 to 3522), and it is not called when the player's own action ends the fight
  (services/fight.py:465). The window prints `d.round` as it finds it (ui/gui/web/app.js:1257), so the figure is one too many
  whenever the fight ends inside `finish_round`.

**The two small fixes.**
- `fresh()` (scenes/voice.py:90 to 135) has no guard round its rewrite call. A draft that passed its contract and the
  gateway's checks is lost when the rewrite, asked only for stale phrasing, worn words or words put in someone's mouth, fails.
- The reply a townsperson gives today (NPCReply, its `journal_note` at llm/contracts.py:1112) always asks for the note, and so
  does the answer of one speaker among several (NPCAnswer, contracts.py:1083). The switched-off decide path asks for it only
  when a note is due (contracts.py:2303, f726). Removing that path as decided would remove the only conditional form.

**Things.**
- Objects are saved entities, at most 6 in a place, 4 carried, fading after 30 days *(h, data/rules/objects.yaml)*. The trim
  takes only what nobody owns and nobody authored (engine/objects.py:154).
- A thing's tags come from the words of its name and of its description, through data's word lists (objects.py:28
  `tags_for(name, what)`); the description is the model's.
- **What an act can name already has one home.** `targets.targets_for` (engine/targets.py:65) lists the people present, the
  character's companions, the known parts of the place, the objects lying here and carried, the roads out, and each live
  situation here with its parts, each with a code. The act's ruling reads it (engine/act.py:587, 705). It holds no creature and
  no mount. What the narrator is told is here has its own home too: `truth.scene_of` (engine/truth.py:234), the turn's scene
  built once.
- Parts of a wild place the narrator names are read back by pattern and adopted as soon as the passage is shown (f394,
  scenes/part_actions.py:214 `adopt_from_passage`); in a town, on a road and in a dungeon nothing is. No code records an object
  or a person a passage introduces, and none makes a narrated person real.
- The narrator is already told the real parts of a place and to name no other (scenes/world_prompts.py:187).
- **Two things step 5 would lean on do not survive a save.** The day's count of people ruled into a place starts again at a
  close (`_appeared`, listed as owed, RELOAD-12, engine/actor.py:233; read at engine/ruling.py:197). The passages kept across a
  save are the last six with no place or scene beside them (scenes/world.py:368, storage/campaign.py:769).

**The measures.**
- The gate's last whole run (2026-11-17, data/measured/live_gate.yaml) read 217 of 252 corpus lines right (86.1%).
- **A turn's row keeps `first_word`, and it is the first prose, not the first result.** It is stamped when a passage or a line
  of speech is shown (tools/nightrun.py:137 `seen`), not when a note or a ledger line is (`noted`), and the runner throws the
  fight's pane away (nightrun.py:129). Nothing today times when the player first learns what happened.
- Each model call's seed is a hash of the campaign's seed, the count of inputs, the task, the call's place and the try *(h,
  llm/gateway.py:82)*, so two runs from one start with one script ask with the same seeds until their states part.
- The gate's floors are all unset (data/replay/gate.yaml).

## The designs

### 1. Two small fixes

- **1a. A checked draft is never lost to a failed rewrite.** Doc 33's GATE-2, as written there: the rewrite's failure is
  caught in `fresh()`, the draft stands, and the failed rewrite is not counted as a written fallback. **GATE-2 is covered.**
- **1b. A townsperson's reply is asked for a journal note only when one is due.** f726's conditional field is carried onto
  NPCReply before the decide path is removed, and the system prompt's line about the note goes, the request's JOURNAL NOTE DUE
  line carrying the ask. This is the first part of doc 33's CONTRACTS-1, marked covered in doc 33, as GATE-2 is by
  1a, in the commit that builds it. **The rest of CONTRACTS-1 stays open:** the note's bound, `reveals` as a closed list of the ids shown, NPCAnswer and the reply of several speakers, the
  decide path's unbounded note (moot once that path is removed), and the question of what the pinned grammar test guards. It
  re-records stub_party and stub_short (their request's shape moves, no word of an answer may). It changes what the model is
  asked on every reply, so it ships behind a key in data, off, and is kept by its own pair in session 1 (see "Measured changes").
  *Decided 2026-12-25 (f1029), and confirmed by the owner that day:* the place for the note is there only when one is due, for every
  player; the system prompt's line about it stays; the key is gone. The run and the reason are under "Measured changes".
- **1c. The decide path removed (doc 28's A6, decided closed 2026-11-22).** Once 1b has carried the conditional note across and
  been kept, the switched-off path, its contracts and `decide_then_speak` in data/rules/reply.yaml go. It is scheduled here, and
  not left as "decided", because 4h changes the speech requests next and would otherwise carry a dead path through another
  re-record. **The owner, 2026-11-23: removed inside the hour, once 1b is kept.**

### 2. Ground, and the round's recap

Text in the fight pane, not a drawn map. It is built on the fight's own state and adds no second description of the ground:
the words are f571's.

```
GROUND
Here: a small clearing
  With you: Fenette.  On you: worg 1.  Fenette and worg 2 are tied up.
  Leaving: worg 1 strikes as you go.
Near:
  a rocky rise      Climb, uses action      High ground
  fallen timber     A step                  Cover
  a game run        A step                  Narrow
Coming:
  worg 1 winds up a great blow at you. It lands on its next turn.
  It misses if you move this round and break from it. Fenette, covering you, would take it.

ENEMIES
  worg 1 (lv 3)  38/50   on you
     struck by Fenette this round: Feinting Strike hits it harder
  worg 2 (lv 2)  44/44   tied up with Fenette

THIS ROUND
  You cast Befuddling Note at worg 2: resisted (8 mana spent).
  Fenette strikes worg 2: 11.
  worg 1 bites you: 16.
  You climb to a rocky rise.
```

- **Here:** the zone, who is in it, who is engaged with whom, and what leaving costs (the parting blow, or that an ally holds
  the line so it is free).
- **Near:** each zone joined to this one, how to get there, and what it gives (a short label per tag, in data beside f571's
  `tag_words`). The numbers stay on hover, as the log's are.
- **Coming:** each stored wind-up, its target, when it lands, and what makes it miss. This is a decision the player can
  already make and cannot see.
- **Ground says only what the rules would do, by asking the rules.** "How to get there", "what leaving costs" and "what makes
  it miss" are not worded from this plan's reading of the code, which got the wind-up wrong in its first draft. Each is read
  from the one function the round itself uses (2c): the pane cannot promise a miss the resolution would not give.
- **Under each enemy:** the flanked mark, shown only when this character has a move that reads it; and the pack's own bonus
  when a foe with that behaviour has company. Nothing is shown that changes nothing for this character.
- **This round:** one line for every outcome of the round, in order, blows with their figures as now. The player's own action
  always has a line, a turn that came to nothing included, with why.
- **f790's order is kept:** the round's committed state (Ground and the recap with it) shows as soon as the round is decided
  and before its telling; a fight's opening is told before the pane shows the foes; the pane's close waits for the last blow's
  telling.

**One record of the round.** Every outcome of a round is written through one writer as a typed fact (who, what kind, on whom,
the result, the figures where there are any). The terminal's log line, the window's recap and the check on the round's passage
all read those facts. The narrator's EVENTS stay as they are: they are wording for the model, and doc 40 keeps them until combat
moves onto the ruling.

- **The list of what is missing is made by a test, not by this plan (2a's first step).** A fight is played through the stub
  with every kind of action, and every change of a fighter's state between two rounds (health, mana, zone, a status, a guard,
  a wind-up, alive, gone) must be answered by a fact. What I found by reading, as a start: a move with the zones it left and
  entered; a guard set; a control resisted; a status refused, with what was spent; a wind-up begun, landed, missed or taken by
  another; an improvised act's result; a turn lost and why; a fall, a flight, a yielding.
- **A fall, a flight and a yielding are written where they happen, not where they are published.** The fact of a fall is
  written in `fall_step`, the one step every death ends in, with the fighter, the cause, how, and the round. A foe's yielding
  or running is written in `leave`; the player's own flight where the fight is set over as fled. Those three facts are what the
  recap shows, what the round's passage is checked against, and what the turn's row is made from (4c).
- **The deeds published at victory stay where they are.** CreatureKilled and Fled are deeds for the guild's count, the
  contract and the chronicle, by kind of creature. They are not the record of who fell in which round and are not made to be.
  The first draft of this plan had the round's fact, the check and the row all read off that event; it carries neither a
  fighter nor a round and arrives after the last passage of the fight is told, so that could not work. A test holds the two in
  step: every creature a victory's deed counts has a fall or a yielding among the fight's facts.
- **The 165 bare log writes** move to the writer behind a guard test whose count may only fall, as the purse's guard and
  line_patterns_648 do. 2a moves the kinds the recap needs; the rest follow as a mechanical sweep that changes no words.
- **When combat moves onto the act's ruling (doc 28 Part B),** its changes are written as facts through the same writer. The
  record is what Part B writes to, so neither is built over the other.

**One rule for a move, then a move names its zone (2c).**
- **The rule first.** One function answers, for a fighter and a zone: may they go there now, by which way, what it costs
  (a step, the whole action), who strikes as they leave, and whether an ally holding the line makes it free. It is drawn out of
  what `act_move` and `retreat` do today, changing no outcome, and four things read it: the round's own resolution, the check
  on the round's intent before the round is played (a zone the fighter cannot reach is refused there, with the reason, and
  costs no turn), the list of zones the reading may choose from, and Ground's "Near" and "Leaving". The wind-up's rule
  (`resolve_telegraph`'s test of a miss, and who would take the blow) is drawn out the same way for "Coming".
- **Then the choice.** The fight's reading gains the zone to go to, chosen from the zones that rule allows this fighter now, a
  closed list in the answer's grammar as a weapon's or a reveal's ids are. "High ground" stays as the short form. This is the
  first slot of doc 39's fights group, built in today's contract so the group inherits it.
- **It changes what the model is asked each round,** so the zone is offered behind a key in data, off, and kept by a live
  comparison of the fight's reading (see "Measured changes"). With the key off, Ground still shows Near, marked as where "closer",
  "back" and "high ground" would take the fighter, so the pane never lists a place the player cannot ask for.

**The rounds fought are counted by the engine (2b).** The fight keeps the number of rounds played to their end, set when the
fight is set over, and the pane carries that figure. The window prints it and does no sum of its own.

### 3. The baseline, on the owner's card

Needs the owner's machine with nothing else running, at a time the owner names. Before the session, with no card time:

- **3a.** The blind plays' lines the game read wrongly become cases of the reading corpus, not marked owed (the owner, 2026-11-23,
  GOALS.md's row on how a reader's misread is marked, which amends the owed mark the owner chose on 2026-11-17): a misread is the
  reader's, so a case keeps the right reading as its offline plan, and `misread` holds what the model returned, only where the
  record shows it (the logged reading, or a play's own words that the model returned it). The corpus gains the mark on the two
  playtest cases (their logged readings), and the live run counts the marked cases still misread and now read right, on what the
  model returned before the plan's repairs. 21 lines of the blind plays, 11 of them a fight's, are written as cases (f818); one of them carries a mark, the
  others a note of what the play shows and whose cause it was (the engine's, or not on record). Doc 39's step 0. A fight's lines
  are the part the corpus lacked (a move to a named place, a guard, an act with a thing): none among its 252 cases then. *Done
  2026-11-24 (f834):* the owner read the 21 at Phase 1's gate and approved them, and they are in the corpus (267 cases became 288,
  the fight's 11 among them); `--also` stays the way to stage later lines.
- **3b.** The hour's runner: a level 1 start that plays the tutorial; the hour's script (see "How the AI runs are set up"); a
  start from a kept save; each scripted line's expected reading beside it; a run thrown out, and said to be, when it did not
  begin from the expected state or left the script's route. tools/interp_eval.py --live is taught to send a fight's reading on
  to the model as it does a line's, so 2c has something to be measured by.
- **3c.** The counts, in the tools: contradictions caught by reason and by how they ended, the sheet a judge fills for
  contradictions that reached the page, and beside every median and 90th percentile the number of turns over the 60 seconds.
- **3e. When the player first learns what happened, stamped by the turn.** The console cannot tell a result line from any other
  note, and the runner sees no pane, so a tool cannot time this by itself. release() marks the first thing an operation of
  the line shows (its result line or the pane's new state), and the runner reads the mark. `first_word` stays what it is, the
  first prose. This touches the turn, so it is not tools work.

**The instruments are fixed before anything is measured with them:** 3b, 3c and 3e are built and tried on the stub before
session 1, and no figure from a tool this section says is wrong today (the first result, a fight's reading) is reported until
then.

In the session: the reading corpus live, by kind (the reader's baseline); the hour's script with every new switch off, in clean
alternating runs; 1b (*decided since, f1029*) and 2c each off against on; and the owner's own hour, with a mark for fun, so that "more fun" later has a
before.

### 4. The outcome, reader and quote slice

The letters are the first draft's and are kept so the reviews still point at the right thing. **The order built is 4i, 4a to
4e, 4h, and only then 4f and 4g:** the reader's slice is last and nothing waits on it.

**4a. What an act can name, in the home it already has.** No new function. `targets.targets_for` is the list of what a
character here can name, and it is given the two kinds it lacks: a creature the scene holds (one in view, a dungeon chamber's
occupant, a hunt's quarry, a prisoner) and the character's mount. `truth.scene_of` stays what the narrator is told is here.
- **The two are held in step by a test,** not merged: every kind of thing in one is in the other, or the test names why not
  (the narrator is told the weather; no act names it).
- **Three readers, none with a list of its own:** the handlers that look for a target today, the reader's candidates (4f),
  and step 5 when the player names something not offered.
- **A fight's zones and fighters are the fight's own state** and are not copied into it: in a fight the choices come from the
  fight (2c).
- **The first use needs no switch:** an attack on any creature the list holds starts the fight, which is the engine half of
  the jelly. A handler's own search (on_attack's three cases) is replaced by the list, and a guard keeps a second search from
  being written.

**4b. One fact pass (doc 40 step 1), with what happens after the one send-back set per check.** Every check runs in one pass,
the passage goes back once naming every mismatch together, under `budget.room_for_passage()`. Then, by a field in data for
each check:
- **`second_stands`:** the second answer is shown, logged. Doc 37's rule, kept for every check that is not protected (a
  creature not there, stiff speech, terrain, and later hour, sky and presence).
- **`result_stands`:** if the second answer still contradicts, or the turn has no room for a second, the passage is not shown
  and the engine's result lines stand alone. The four protected kinds only.
- Counts are kept by reason inside the pass (doc 41's condition, so doc 36's measure can still read the shape check apart).

**4c. The rows the protected kinds need (doc 40 step 3, whole, with one change to where a fight's rows come from).**
- **A fight's falls, flights and yieldings become rows from the fight's own facts (2a),** each with its fighter and round, as
  the round ends. Doc 40 had every such row made by one subscriber on the bus; for a fight that cannot hold, because the bus's
  kill arrives at victory with no fighter (see "A death has one step"). The one subscriber still makes the rows the bus is the
  only source of: a sparing, a fight begun and ended, a yielded foe put to death outside a fight.
- **An item that left the pack gets a row** (sold, used, given, dropped), with its count and where it went; a lock gets its
  row; the aftermath's heads are built from the rows.
- **Every step that halts or is refused writes its row and prints its line.** A guard test plays every kind of action into a
  refusal and fails for a step that stopped with no row. The purchase the purse cannot cover is the one known today; it is
  given `self.refuse` like the two cases above it, and its passage, if it keeps one, is told from that row.
- A refused or dropped step is one row told once, which settles doc 37's lost part ("a change the engine dropped is not told
  as a thing that did not happen" unless the player could see it).
- Each new kind of row needs a result line and stand-in lines, which the owner reads first.

**4d. The four protected outcomes.** Decision 2 is larger than the first draft said. It called "the result first" today's
order, to be pinned by a test. It is today's order only where a handler happens to print first; one refusal has no line at
all; and the only ending without a passage prints a stand-in. So three things are built before any check can protect a step.

- **What a protected step has, each held by a guard test:**
  1. *A committed result:* a row of the turn's record, written inside the operation that made the change, and a line printed
     from it (4c).
  2. *The line ahead of the passage:* printed before the step asks for its passage, so release() shows it first. Handlers of a
     protected kind that print after are moved. In a fight f790's order is kept as it is: the round's result in the pane
     before its telling, the opening told before the pane shows the foes, the pane's close after the last blow is told.
  3. *An ending of its own:* `result_alone`, a third mark beside `shown` and `stand_in`. Nothing more is printed, the rows are
     marked told by their result lines, and it is counted apart. Today's stand-in would say the result a second time in other
     words; it stays for what it was built for, a passage that could not be written at all.
- **The checks hold a passage to the step's own rows, not to "something moved".** In two ranks, by how sure a check with no
  model can be:
  - *Exact, and the only rank that may take a passage off the page:* every sum of coin the passage states is one the step's
    rows moved, the purse's balance, or a price among the scene's facts (a listed price, an open quote); every count stated
    beside an item the rows name is the row's count; a creature told dead, fled or taken is one the fight's facts or the
    turn's rows say that of, by fighter; an item told gained or lost is one a row moved; a step the record holds as refused or
    not done is not told as done. Number words are read through a list in data.
  - *Likely, and counted only:* which way it went (sold told as bought), who the other party was, and where the goods ended
    (the pack, or left on the ground). These read verbs, where such a check aims worst. Each is logged by reason and may only
    send back, under `second_stands`, until its own numbers say more.
- **A speaker's price is held to an open quote or a listed price** in the same pass (4h); with no quote and no listed price
  there is nothing to hold it to, and it is counted, not cut.
- **The rewrite goes through the pass too.** `fresh()`'s rewrite runs after the draft has passed. Its answer is checked by the
  same pass with no send-back: a rewrite that fails it is a failed rewrite and the checked draft stands, which is 1a's rule.
- **Tests named now, so the build cannot skip them:**
  - a line of two steps, one protected and one not, under its one passage: when that passage is dropped, each step's own
    line stands, and a step with no line of its own gets today's plain line for its row, once;
  - an operation rolled back: it has no committed result, its line is never shown, and no check reads its rows;
  - no room in the turn for a second passage: `result_alone`, logged as "no room", with no retry asked;
  - the model down, or the telling failing for any cause that is not a contradiction: today's stand-in, unchanged;
  - a fight's opening and its close: f790's own test still passes.
- **Counted before it cuts.** `result_stands` ships in three positions in data: off, count (the pass logs what it would have
  dropped and shows the second answer as now), on. It goes on only after a paired run shows what it catches and what it
  catches wrongly. A check that drops more good passages than bad ones is taken out, as doc 37 says of any check.
- **The count says how often a turn would end with no prose, on each card.** For every caught passage the count keeps how it
  would have ended: mended by the second answer, the result alone because the second still contradicted, or the result alone
  because there was no room for a second. The last is taken twice: as it fell on the owner's card, the share that counts, and as
  an estimate for the 3060, each call of the turn priced again at the 3060's tokens a second, scaled from the owner's card
  through data/tools/cards.yaml (tools/card_profile.py's --measured-on), against the 60 seconds. The rule goes on only with the
  owner's card's share in front of the owner. *Changed 2026-11-23, the owner (GOALS.md, f811):* the 3060's share is shown beside
  it and decides nothing until the owner says the game is fun; data/measured/card_profile.yaml now holds the owner's card, not
  the 3060.
- **`contradicts_nothing` and ATTEMPT_ONLY are retired here,** when the coin and item checks stand. That settles doc 40's two
  statements of when (doc 41, medium).

**4e. Terrain a fight's passage invents.** A check in the same pass, `second_stands`: a passage that names a kind of ground
from the battlefield data's own zone names (a ledge, a ridge, a rise, a gully, plus a short list of drops: cliff, precipice,
ravine) that this fight's field does not hold is sent back once with the ground it does hold. No new description of ground is
written: the vocabulary is battlefields.yaml's. Incidental detail (a stump, leaf mould) is not ground and is left alone. Like
every check here it ships counting only, and sends back after its count is read.

**4f. The reader's smallest framework (doc 39), behind a new switch in data, off as shipped.** Built last in this step. It
changes how a line is read and nothing else: quotes, the named buyer and the attack's target all work on today's reading
before it exists, so it is an experiment the hour can lose without losing anything else. Typed slots in the catalog for
the kinds of this slice only; the answer's grammar built for each line from the kinds offered here and 4a's candidates; each
step naming the words it stands for; the dispatcher handing slots to the handler. Kinds outside the slice keep `fills` and
today's path untouched. The cap of three steps moves from a literal in llm/contracts.py:657 to data at the same value, so the
grammar is not built on a number in code (doc 41, medium). GOALS.md's row says fifteen ("15 works for now", review Q31) and
the code says three, so a grammar built on three needed the owner's word first (question 11). **Given 2026-11-23: three for
the hour, fifteen still the aim.** The owner advanced the fifteen-step limit to the current build on 2026-11-27 (c159).

**4g. The slice's slots: the lines that did visible harm.**
- **Trade:** the kinds 4h already added to the catalog (asks a price, names a price, accepts, deals outright) and the ones it
  had (gives as a gift, stakes on a game), now with typed slots: with whom (the people here), what (that person's wares, or
  the pack), how many, the coin named if any, and for an acceptance the open quote it accepts, by id. With the switch on, the
  trade handlers take slots, and `give_for_coin`, SELLING and `only_asks` are not consulted.
- **Attack:** the target, from the creatures 4a's list holds. With none, the kind is not offered, and the line is an act or is
  asked about; it is never a fight with no foe or a kill with no fight.
- **Kept by doc 39's bar:** the live pass rate of the corpus improves and no kind falls by more than two cases, off against
  on, on the owner's card.

**4h. The quote, on today's reading.** The first draft made the reader's slice the quote's main road and "two lines" its
fallback, and left the fallback thin enough to settle a wrong deal. It is now the one design, and the reader's slice changes
only how the line is read.

- **What it is:** the engine's offer, kept as state: from whom, to which character, which way (they sell or they buy), the
  item, how many, the price each and in all. It is a new family in engine/obligations.py's store of offers, so there is no
  new store. Its rules for ending are new code: `lapse` (obligations.py:105) holds rules for a bribe, an errand and work, each
  written for its family, and a quote gets its own.
- **Two kinds join today's catalog:** asking a price and accepting. engine/actions.py is the one catalog, so 4g later gives
  the same kinds typed slots and nothing is built twice. The repair that turns a `give` with "how much" in its line into a
  sale (scenes/plan_repairs.py:107) turns it into asking a price.
- **How one is made:** by asking a price, or by naming one. The engine sets the price: the listed price, moved by a counter if
  the player bargained. Today's haggle roll and its discounts (pastimes.yaml) become that counter for buying and give a quote
  where they gave a purchase. Selling gets a table of its own in data, with the owner's numbers, not a mirror worked out in
  code. **One counter per character, trader, item and game day, saved,** so neither asking again nor loading a save rolls
  again.
- **An inquiry moves neither goods nor coin.** It makes or shows a quote.
- **An acceptance names exactly one quote, or commits nothing:**
  - the open quote of the person addressed; with no one addressed, the only quote open here; with more than one open and no
    one addressed, the game asks which;
  - an acceptance that names another item, count or price than the quote's is not an acceptance: it is a new ask;
  - a condition ("I'll take it if you throw in the rope") is a new ask and never commits;
  - a line the turn takes whole before it is read (an answer the game asked for, a fight's round, an intercept:
    scenes/world.py:2570 to 2600) accepts nothing. Accepting is a kind the reading returns, never a word matched on the way
    in, so "yes" to another question stays that question's answer. A test: a quote open, the game asks something, "yes"
    answers it and no goods move.
- **One settlement, for a quote and for a deal stated outright (4i's function).** It checks, in this order and before anything
  moves: the person is here and is the one named; they trade that kind of thing; the stock, or the pack, holds the whole
  count; the purse covers the whole price. Then, in one operation: the coin through purse.move, the goods, both rows, and the
  quote closed. Short on any check: refused with the reason, nothing moves, and the quote stays open or is replaced by a new
  one. `inventory.take` removes "up to" a count (engine/inventory.py:246), so the count is checked first and a test holds that
  a sale never settles for fewer than agreed.
- **What ends a quote, each a cause** (the owner's rule for offers, 2026-11-03: a cause, never an hour count): accepted;
  replaced by a newer one for the same item and person; the listed price changed; the stock or the pack no longer holds the
  count; the character left the place; the person left, or their working day ended. The counter outlives the quote until the
  game day turns.
- **Across a save:** the quote and the counter are saved with the store. An acceptance after a load settles the same quote at
  the same price, or is refused for one of the causes above. A test saves with a quote open, loads, and accepts.
- **Buying at a listed price commits in one line; selling always quotes first (the owner, 2026-11-23).** "Two ales" goes
  through the settlement at the listed price when who, what and how many are plain. A line that sells, however it is
  worded, makes a quote and moves nothing, and **the quote's line says so plainly:** what is offered, for how many, by whom,
  and that nothing has changed hands until the player accepts. A question misread as a sale is then harmless. That line is
  among those the owner reads first.
- **The speaker is told the open quotes and what they buy** as facts, beside what they sell. A price a person says that is no
  open quote's and no listed price is caught in the pass; a retry, then the quote's own line stands in place of the reply.
  This is where f798's two halves go, and doc 37's lost "money check on a person's speech".
- **Behind a key in data, off,** kept by a paired run on the market segment (see "Measured changes"). With the key off, trade
  is today's, with 4i's rule.

**4i. A sale never changes buyer, as the settlement's first rule.** Built first in this step, on today's reading. One function
settles a sale, and its first check is who: the person addressed is the buyer or the sale is refused, naming who here does buy
that kind of thing. With no one named and one buyer here, that one; with more than one, asked. `on_sell`'s fallback to
whoever pays best (scenes/inventory_actions.py:1124 to 1126) goes. 4h adds the quote to this same function, so there is one
place a sale can settle, with or without a quote, with either reader.

### 5. The scene's things

**The rule for the narrator.** Atmosphere and incidental detail are free. Anything a passage presents as something to act on
(a person to talk to, a way to go, a thing to use) must have an engine path to follow through.

**One path, for a person, a place and a thing alike, taken when the player acts on it.** This is the reconciliation doc 41
asked for (its high finding 5) between the rebuild plan's Stage 5 (registered before the passage is shown), doc 36 (no fields
to register from), doc 05 section 5.3 (read back after it is shown) and doc 40 step 6 (a person made real at once):

**No second resolver.** The path below is `targets.targets_for` and the act's ruling, which read it already, taken one step
further when the list does not hold what the player named. It is not a new lookup beside them.

1. **Offered first.** What the player names is looked for in 4a's list. Found: the handler acts on it.
2. **Mentioned.** Not found: it is looked for in what the passages told at this place said. The player's words for it come
   from wherever the reading left them: today's free field of the step on today's reading, the reader's "named but not
   offered" field where a kind has slots. So this step does not wait on the reader. A passage that mentioned it means the
   game presented it.
3. **Plausible here, by data.** A kind of thing the place could hold is given its kind and properties from data, never from the
   model's description, and made real within the stores and caps that exist (an object, a part of the place, a person through
   the ruling's `appear`, at most two a day). Then the handler acts on it.
4. **Big or convenient.** A thing that would settle the matter by being there goes to the world's ruling first (yes, at a
   cost, or no), kept so it is not asked twice. The owner's fourth answer, "not here but somewhere else", is owed by the
   ruling and not built here.
5. **Neither mentioned nor plausible:** refused in the world's words, with what is here.

- **Nothing is extracted when a passage is written.** No model call, no pattern pass over every passage, no store that grows
  with what was merely said. What was mentioned stays text until someone acts on it. This drops doc 05 section 5.3. Against
  Stage 5's "registered before shown" it is a trial of the other timing, not a replacement of it (see "What this
  supersedes"). **It is less than the brief asked for** ("what the narrator
  mentions is recorded, so it stays consistent"): the record here is the passages already kept, and a thing is held to only
  once it is real. Recording every mention as it is written needs either a model call a turn or word patterns over prose,
  and I would want the count of faults it would prevent before paying for either (question 7).
- **Consistency after first use:** a thing made real is in `targets_for`'s list and in the narrator's scene from then on, so
  the narrator is given it and the checks hold
  the prose to it. Before first use the narrator can still contradict its own detail. If the paired runs show that reaching
  the player often, extraction is designed then, with the count in hand.
- **A real person told present while the roster says absent** (the clerk at her desk at 3:53 AM) is a different fault: a check
  of the pass against who is here, `second_stands`. A person the passage invents is made real when spoken to, where the place
  could have one, and refused where it could not. Doc 40 step 6 becomes this, for every kind of thing.
- **How things persist** is today's stores and their caps and fading (objects.yaml, the parts of places, the people the ruling
  makes). A short design note settles kinds in data and what a town may grow before any of step 5 is built.
- **Two things are mended first, or the caps and the "mentioned" test are not real (5p):**
  - *The day's count of people ruled into a place is saved.* It starts again at a close today (RELOAD-12), so two a day is two
    a load. Step 5 leans on that cap, so it is closed before 5a.
  - *A kept passage carries the place it was told at.* The six kept across a save have none, so "mentioned here" would read a
    passage from the last town. With the place beside each, the test reads only this place's, and reads the same after a load.
- **f394's adoption is the other policy, and the two do not both stay.** `adopt_from_passage` makes a part of a wild place
  real as soon as the passage naming it is shown; this step makes a thing real when the player acts on it. They are one key
  in data with two positions, never both on, and whichever the paired run does not keep is removed with the key.
- **A bounded trial** (Codex's word, and right): the key ships off, the trial is the hour's route and nowhere else, and it is
  kept by a count of what it made real, what it refused, and what the hand sample says of each.
- **In fights this step does nothing.** A fight's improvised act still goes through engine/combat_improv.py's eight effects.
  Acting on a new thing in a fight waits for combat on the act's ruling (doc 28 Part B), which needs a plan of its own.

### 6. Play and tune

The owner plays the hour. The blind AI hour of 2026-11-22 is played again as the end check docs 37 and 40 already name. Tuning
the route is allowed and expected: each change is numbers in data, tried, measured with the paired runs, and landed as one
feature. What the blind plays already point at, for the owner to weigh after playing: three level 1 wolves against a new
character while a level 110 companion watches, the same rescue paragraph six rounds running, the first troll as a spectacle,
contracts that send a level 2 to a level 10 griffon, the empty road, Maren pressing after an answer (f801, written on state as
doc 41 advises).

## Timeline: phases and gates

**No later phase starts before its gate passes, unless the owner says so.** The dates are the owner's to fill.

| Phase | What | Gate | Started | Gate passed |
|---|---|---|---|---|
| 0 | Codex's cold review of this plan; the owner's answers to the five blocking questions (1, 2, 3, 6 and 7); this doc and GOALS.md's row committed | All three done | | |
| 1, no card | 1a, 1b, 2a to 2f, 3a to 3c, 4i, and the combat plan (3d). *Added after the review:* 3e; 1c once 1b is kept | The suite green; the hour's runner works from a level 1 save. *Added:* 3e's stamp and the fight's reading tried on the stub | | |
| 1h, the first hour | *Added by the owner on 2026-11-24, after six blind plays (doc 46):* H10, H1, H5, H6, H7, H8, H9, H3, H3b, H4, H2, H11, in that order | The suite green; each fault's own typed line and one other of its kind held by a test; the opening and the first hunt played blind again by two testers, their claims checked against the records; the owner's read of the new lines | 2026-11-24 | |
| 1m, Maren refined | *Added by the owner on 2026-11-25, after ten blind plays (docs/play/2026-11-25_blind_five; docs 47 and 48):* M1 to M19 of doc 48 | The suite green; each row's test on a case that is not hers; the written lines read blind twice and by the owner; the opening and the first job played blind by two testers and by one told to ignore her, their claims checked against the records, against the bars of doc 48 | | |
| Card session 1 | The reading baseline; two prose baselines; the hour's script with every switch off; the owner's own first hour. *Added:* 1b and 2c, each off against on (*1b decided since, f1029*) | The owner's notes. *Added:* 1b and 2c kept or not | | |
| 1m, the rest | *Added by the owner on 2026-11-25:* M20 to M26 of doc 48 | The suite green; each row's test on a case that is not hers | | |
| 2 | 4a to 4e, with 4d counting only | A paired run with the share on the owner's card. *Changed 2026-11-23, the owner (GOALS.md, f811):* the 3060's estimate beside it, deciding nothing | | |
| 3 | 4f to 4h. *Order changed after the review:* 4h first, then 4f and 4g | Doc 39's bar: the corpus's live pass rate improves and no kind falls by more than two cases. *That bar is the reader's alone;* 4h's is its own paired run | | |
| Card session 2 | Paired runs; 4d on or not; the reader kept or not. *Added:* quotes kept or not; the terrain check kept or not | The owner's decisions, one for each | | |
| 4 | The owner plays once, then step 5 is approved or not; the step 5 design note, 5a, 5b; 6a, 6b. *Added:* 5p before 5a | None named | | |
| Card session 3 | The blind hour again and the owner's hour. *Added before them:* the first-use trial and the presence check, each kept or not; each tuning change against the values before it | The owner's verdict on fun | | |

The phases and gates are the owner's, as given on 2026-11-23. What the cold review made me add is in italics; the owner
accepted the additions on 2026-11-23.

**Phase 1's gate, 2026-11-24:** the gate was reported on 2026-11-24, and the owner answered the report's seven items that day,
one by one (GOALS.md's owner's decisions, the row "Doc 42's Phase 1 gate"). The owner has not said the gate is passed, or that
phase 2 may start: the "Gate passed" cell stays empty until the owner says so.

**The first hour, 2026-11-24:** before the gate was called the owner asked for blind testers, and six played the build
(docs/design/46_blind_play_faults.md). The owner on their faults: "I agree with the first hour fixes coming first but don't let
Maren fight the wolves she only enters for the troll", and on where the step sits: "Go ahead with the recommended placement". So
a step of its own, 1h, is built before card session 1 and before phase 2, and phase 2 stays as it is written. The step is new
scope, added by the owner. The owner has not said phase 1's gate is passed.

**Maren refined, 2026-11-25:** ten blind plays, five with her and five without, found that she is what makes a first job
winnable and that her cost is the player's typed lines. The owner: "Okay we will keep one maren and refine her", and "Let's
move the maren design to the top". So a step of its own, 1m, is built after 1h's rows. Rows M1 to M19 of doc 48 come before
card session 1, whose baseline and whose first hour would otherwise be taken on a first hour about to be replaced, and 1m's
gate is taken on that build. Rows M20 to M26 follow the session, with a gate of their own. The owner's own hour can reach two
of them: M20, if she is asked how the board or a hunt is worked, and M23, if the Greywood is left without skinning. The
session's notes say whether it did. The two blind plays of 1h's gate are played on the build that has M1 to M19. The step is
new scope, added by the owner. It ships with no key and no control, by the owner's waiver for this step only, against the bars
written in doc 48. The owner has not said phase 1's gate is passed.

### Measured changes: a control and a keep decision for each

The first draft held 4d back until it was counted and let everything else go live as it was built. That left the baseline of
session 1 taken on a build that had already changed what the model is asked (1b, 2c), and several later changes with nothing
to be compared against. The rule now, for every change that alters what the model is asked or what a check does to a passage:
**it ships behind a key in data, off; its control is the same build with the key off; it goes on only by a decision recorded
here; and the key, with the path that lost, is removed in the feature that records the decision.** No key outlives its
decision, which is how decide then speak came to sit switched off for weeks.

| Change | Its key's positions | Control | Measured by | Decided in |
|---|---|---|---|---|
| 1b, the note asked only when due | reply.yaml `note_when_due`: false (off), true (on) | key off | replies' time and tokens; notes written when due and only then | session 1; *decided 2026-12-25 in a run of its own (f1029)* |
| 2c, a zone offered to the fight's reading | combat.yaml `move_names_zone`: false (off), true (on) | key off | the fight's reading on the corpus's fight lines, live (3b) | session 1 |
| 4d, each protected check | off, count, on | count | caught, caught wrongly, how each ended, the share on the owner's card. *Changed 2026-11-23, the owner (GOALS.md, f811):* the 3060's estimate beside it, deciding nothing | session 2 |
| 4e, terrain | off, count, on | count | the same columns | session 2 |
| 4h, quotes | off, on | key off | the market segment: wrong deals, turns per trade, prices spoken that match | session 2 |
| 4f and 4g, the reader's slice | off, on | key off | doc 39's bar | session 2 |
| 5a, first use (against f394's adoption) | adopt, first use | adopt | made real, refused, the hand sample | session 3 |
| 5b, who is told present | off, count, on | count | caught and caught wrongly | session 3 |
| 6b, each tuning change | the values in data | the values before | the paired run of the segment it touches | session 3 |
| R3, an assault needs an applied effect *(added by the owner, 2026-11-23; ships on, the owner's exception)* | law.yaml `assault.needs_effect`: false (off), true (on) | key off | the corpus's contact lines, live: willing help, resisted contact, overt coercion, force on a thing while talking, plain speech | session 1 |
| R6, recall says who told what *(added by the owner, 2026-11-23)* | memory.yaml `recall.attributed`: false (off), true (on) | key off | R5's counting tool on the same saved memories in both arms | the session after R5 |
| H7, the audit shown the plan whole *(added 2026-11-25: the owner approved the row and was not asked whether this part ships on, so it shipped off in f843. On since f849 by the owner's decision of 2026-11-25, "Yes turn that one on now", before its measurement, on the records' own evidence: 11 of the audit's 31 "no"s in six blind plays said the plan "cuts off mid-sentence", and since f845 such a "no" asks a purchase back. The key stays, off is still the control, and session 1 still measures it. With the key on, the second reading's hint and the turn log's `described` are whole too, not only the compare call's view. What bounds the description is not the reader's 700 tokens (2800 characters) alone: the world's repairs run before the audit and two of them (fishing, a climb) fill an empty summary with the whole typed line, so three steps can each carry the 2000-character line the window accepts. The worst case, built through the real repair (tools/sim/whole_plan_849_test.py), is about 8700 characters described, a compare prompt of about 11700 characters (2.1 s by budget.estimate) and a second reading's request of about 27500 characters (4.8 s), against the budget's floor of 8 s. Every other pair of session 1 now runs with the whole plan shown, so its baseline is taken on that build, as the warning on baselines in this section requires)* | interpret.yaml `audit_sees_whole_plan`: false (off), true (on) | key off | tools/hour_run.py over the gate script's lines, both arms. Not the corpus: tools/interp_eval.py turns the audit off in its bench, live as well as offline, so no corpus case reaches either arm (found when f843 was built) | session 1 |

**Every key's keep bar is written here before the key is measured (the owner's amendment, 2026-11-23),** so a session's
decisions are mechanical and only a borderline result comes to the owner.
- **The bars below are mine, proposed on 2026-11-23.** The owner confirms or amends each at the gate before its session. A key
  whose bar is not confirmed is not measured. *2026-11-24:* the owner confirmed the bars this plan proposed ("confirm", item 3
  of Phase 1's gate report; GOALS.md's row "Doc 42's Phase 1 gate"). R6's bar was proposed by another session's row and is
  confirmed separately: whether the owner's answer covers it has been asked and is not answered.
- **Borderline** means one of two things: the on arm differs from its control by less than two control arms of the same
  segment differ from each other, or the parts of a bar disagree. A borderline result goes to the owner with both arms' figures;
  anything else is decided by the bar and recorded here with its run.

| Key | Kept when | Otherwise |
|---|---|---|
| 1b | Every note that was due was written, none was written that was not due, and the replies' median time and tokens are not above the control's | The key and the conditional form go; the reply asks for the note as today. *Decided 2026-12-25 (f1029), below* |
| 2c | On the corpus's fight lines, live: the lines that name no zone are read right as often as with the key off, with no kind down by more than two cases; and the lines that name a zone are read to that zone at least as often as the other fight lines are read right | The choice goes; the rule drawn out for it and Ground stay |
| 4d, each check by itself | The hand sample finds more of what it caught right than wrong; and the share of turns ending as the result alone, on the owner's card, is at or under the share the owner names. *Changed 2026-11-23, the owner (GOALS.md, f811):* not as estimated for the 3060, whose estimate is shown beside and decides nothing until the game is fun | A check that catches more wrongly than rightly is taken out (doc 37's rule); one over the share stays at count |
| 4e | More caught rightly than wrongly in the hand sample | Taken out |
| 4h | On the market segment: no deal settles with another person, item, count or price than the line and the quote say; every scripted trade that should complete does; a purchase at a listed price still takes one line | Trade stays today's with 4i's rule, and the fault found is brought to the owner |
| 4f, 4g | Doc 39's bar: the corpus's live pass rate improves and no kind falls by more than two cases | The slice and its switch are removed |
| 5a | By the hand sample, first use ends wrongly (made real what the place could not hold, or refused what a passage plainly presented) less often than adoption does (adopted what was only scenery, or left a presented thing unusable) | Adoption stays and first use goes |
| 5b | More caught rightly than wrongly in the hand sample | Taken out |
| 6b, each change | The figure the change was made to move moves that way in its segment's paired run, and none of decision 1's four counts is worse by more than borderline | The values before stand |
| R3 *(added 2026-11-23)* | No line of willing help records an assault; no step that was refused or did not happen records one; and overt coercion records one at least as often as the share the owner names when the count is read | The key goes off and the result comes to the owner: a missed assault is the rule's known cost, and how much of it is the owner's call |
| R6 *(added 2026-11-23)* | Fewer claims recalled as seen first hand than the control; right attribution and right first hand recall not lower by more than borderline; the replies' median time within borderline of the control's | The key and the wording go; recall reads as today |
| H7 *(added 2026-11-25; the bar is mine, for the owner to confirm before its session)* | Fewer second readings are asked for by an audit that calls the plan cut off; the corpus's live pass rate is not lower by more than borderline; and the turn's median time is not above the control's. *Amended 2026-11-25 when f843 was built, before any measuring, mine, for the owner to confirm with the rest:* the corpus cannot reach the key (interp_eval turns the audit off), so the middle clause is counted on the gate script's lines instead: no line whose plan differs between the arms reads worse in the on arm, each such line read by hand. The first clause is counted by a word match on the turn row's verdict (`cuts? off`, any case) over the rows where the compare said no; over the six blind games that match finds 12 of 31 | The key goes; the audit is shown the plan as today |

**1b, decided on 2026-12-25 (f1029): one half of it is kept.** A reply has a place for the note only when one is due; the prompt
keeps its standing line about the note; the key is gone. The owner had approved the comparison with a rule: the key goes on if
the runaway notes stop and a judge who doesn't know which is which finds the replies no worse, and otherwise it stays off and
comes back to them with both sides. The whole key did not pass the second part; the half kept passes both. Keeping a half was mine
all the same and not what the rule says, so the owner was asked for it by name, and said yes to the merge with it.

Played with the real model on the owner's card, 26 typed lines to three people at each of two seeds, 22 of them answered
(outside git, `meravia-evidence/2026-12-25_codex_changes_build/live`; the runs are in its `results`). Main is the build before
f986 kept the note, which is why more were due there.

| | main | key off | key on | as kept (f1029) |
|---|---|---|---|---|
| notes due, and written | 10 of 10, 10 of 10 | 4 of 4, 4 of 4 | 4 of 4, 4 of 4 | 4 of 4, 4 of 4 |
| notes written with none due, second tries counted | 10 of 12 answers, 10 of 12 | 19 of 22, 17 of 19 | none, none | none, none |
| answers over 350 tokens | none, 1 | 4, 4 | none, none | 1, 1 |
| a reply at the median | 130 and 131 tokens, 2.8 and 3.0 s | 138 and 149 tokens, 3.2 and 3.1 s | 110 and 110 tokens, 2.7 and 2.3 s | 118 and 107 tokens, 2.7 and 2.6 s |
| a turn with speech, on average | 5.0 and 4.9 s | 7.1 and 7.4 s | 4.7 and 4.0 s | 4.4 and 4.5 s |

The bar is met by the key on and by the form kept. The form kept still has long answers where a note is due (398 and 415 tokens;
main's one had 358): the place can't help there.

The key moved two things: the note's place in the answer, and the prompt's standing line about it. The line stands before the
reply and can change what is said. Two judges who didn't know which talk was which both preferred the one with the key off in 17
lines and the one with it on in 14, and found broken answers only with it on. That proves nothing against the line's leaving, but
the median reply is nearly as quick without that half, so only the place goes. Two more such judges compared the form kept with the
key off, over the same 46 lines. 29 answers are word for word the same (with the whole key on, 2 are). Of the other 17 both
preferred the key off in 7 and the form kept in 6; of the six talks as a whole, the key off in one and the form kept in two.

The place comes after the speech, so on a first try the speech is what it would have been. Asked from the same moment with the same
seed, the prompt already read, the form with the place and the one without said the same in 26 of 28 answers, and one form asked
twice did in 27. (With the prompt, or only its end, read afresh, one form says the same as itself in 13 of 28: the card's reckoning
is not exact. So a run's bare count of like answers says little: of the 60 pairs below 29 said the same, all 24 whose prompt was read
before both and 5 of the 36 whose first form still had its last 15 to 26 tokens to read.)
Two things do change with it:
- With no note due, no note can spoil an answer. With the key off one ran to the ceiling of 2,048 tokens in each run, the answer was
  asked for again, and the player read the second one. A note that is due can still do that. A second try asked for another reason also
  reads the first draft, its note with it.
- With no place for a note the model writes out `gives` and `offers_quest`, which it otherwise skips on its way to the note. All 33
  such answers in the talks left both empty. Ten lines that invite a gift or an offer were put to 60 moments of the talks, 14 of them
  lines that ask for a thing, and each was answered in both forms. Nothing was handed over in either. One request for help was filled
  in, without the place; with it the same person asked aloud for the same logs, and nothing was filled in.

Against main, two judges read 72 pairs of replies to the same moment, whose requests differ only in the note asked for (28 pairs, f986),
in "just now" for "earlier today" (46, f996) and in the note's place: both preferred main's in 23 and the branch's in 21. Of six whole
talks, played with every change of doc 85 in the branch, both preferred main's in 16 lines and the branch's in 12, with main ahead in
four talks. Neither figure can tell this change from the others.

**One bar is finished late by the owner's own answer.** 4d's share on the owner's card is named after its count is read
(question 2), so that figure is written here between the counting run and the decision, and it always comes to the owner.
*Changed 2026-11-23, the owner (GOALS.md, f811):* the share on the owner's card, not the 3060's.

**Not measured, and why:** 1a, 2a, 2b, 2f, 4a, 4c and 4i are engine rules and records with no model in them; the suite is
their test and the owner's reading of their lines is their approval. 2d and 2e are the pane; the owner's hour judges them.

**A pair that cannot be trusted is thrown out, not averaged in.** Each segment of the script records the state it began from
and, for each line, whether the step it was written for happened (the fight began, the trader was there). An arm that began
from another state, or left the route for a cause that is not the change under test, is reported as rejected with the line it
left at, and the pair is run again or the segment is repaired.

**Three places where the phases and the card do not line up, for the owner to settle.**
- **The gates of phases 2 and 3 are both measured on the card,** and the first session after them is session 2. Read strictly,
  phase 3 cannot start until phase 2's paired run has been played. Either that run is a short one of its own (an arm of the
  script takes minutes, not a session), or the owner says phase 3 may be built while it waits. Building 4f to 4h does not
  depend on what the run shows, so I recommend the second; nothing of either phase is switched on before session 2.
- **Phase 1 is no card, and two of its features change what the model is asked:** 1b and 2c. Both are built with their keys
  off and held by the suite in phase 1; their pairs are taken in session 1, after the baseline, so the baseline is today's
  build in every respect the model can see. *2026-12-25: a reply's form changed before session 1 all the same (f1029), so a
  baseline taken from now on has it.*
- **Phase 4 has no gate, and 5a and 5b want a paired run.** The only session after them is session 3, so their run is taken
  there, before the blind hour.
- **1c waits on 1b's decision,** so it is built after session 1, though it is listed with phase 1's work. It needs no card.
  *1b is decided since 2026-12-25 (f1029); once the owner has confirmed it, 1c waits on nothing.*

## The order of work

Feature numbers are taken at build time from f807, in the order built, so this plan claims none (doc 41 found six plans
claiming spent numbers). `builder` and `complex-builder` are CLAUDE.md's. A feature marked `builder` that turns out to need a
golden made again goes to `complex-builder`. Every build is reviewed by `goals-reviewer` before commit.

**Status** is one of: planned, building, built with its commit. It is updated in the same commit that changes it, at every commit of
this plan's work, so the table is never behind the branch. A commit cannot hold its own hash, so "built" names the feature
number, which begins the commit's subject (`git log --grep fNNN`).

| | Feature | Who | Card | Status |
|---|---|---|---|---|
| 1a | A checked draft is never lost to a failed rewrite (GATE-2) | `builder` (scenes/voice.py alone; `complex-builder` if the quiet path in llm/gateway.py must change) | no | built, f807 |
| 1b | A reply's journal note asked only when due (first part of CONTRACTS-1), behind its key | `complex-builder` (the recordings' data hash only, while the key is off) | its pair, session 1 | built, f808; decided and its key taken out, f1029 |
| 1c | The decide path removed (A6), once 1b is kept; NPCDecision's skipped note and decision_contract's noted branch go with it | `complex-builder` (the speech contracts and their requests) | no | planned |
| 2a | The round's facts: the list made by test; one writer; a fall written in `fall_step`, a leaving in `leave`; the guard count | `complex-builder` (the saved fight; five modules) | no | built, f809 and f810 (a stance or buff gained or lost and a changed health maximum write no fact yet: for the gate) |
| 2b | The rounds fought, counted by the engine and carried by the pane | `builder` | no | built, f813 |
| 2c | One rule for a move and one for a wind-up's miss, drawn out with no outcome changed; then a move names its zone, behind its key | `complex-builder` (the fight's resolution and reading; stub_fight's requests) | its pair, session 1 | built, f814 and f828 (key off) |
| 2d | The pane's ground data, read from 2c's rules: here, near, coming, flanked; labels in data for the owner's reading | `builder` | no | built, f815 |
| 2e | The window and the terminal draw Ground and the recap; f790's order held by its test | `builder` | no | built, f816 (*2026-11-24 (f835):* the owner approved the pane's new wording, with a blind read asked for, and the two readers' marks are with the owner, not yet in the tree: both flagged 13 of the pane's lines; of the lines of the pane and the sale, thirteen in all were reworded by f835 (4ba0de0), read blind again, and chosen by the owner ("The proposed lines are much better let's switch to those"); the pane's line for a gathered spell or a wound-up technique (cannot_move.charged) was held out of f835 because the approved wording was false of a warrior's technique, and stays as it was with the owner, as does the ask's note for a leave an ally covers (note_held), whose new form the owner has not read. The recap shows every outcome the game words on a fact; outcomes never worded, such as a status gained or worn off, a heal, a guard spent, have no line yet; the window's browser test not run here: no node) |
| 2f | The remaining bare log writes moved to the writer (no word changes) | `complex-builder` (22 files; a sweep, and still more than two modules) | no | built, f817 (every line of a fight's log is a fact's line; two bare writes exempt, each no outcome: a load's stale-tie note, and a leaving refused) |
| 3a | The blind plays' misreads as corpus cases; a fight's lines among them | `builder` | no | built, f818 (the mark, the live tally of known misreads and the staging of a fight's line are built; the 21 lines taken from the blind plays, a fight's 11 among them, are in the corpus since f834, the owner having read them on 2026-11-24; a fight's line is sent to the model with --live since f819; an act with a thing is not covered: a fight's round keeps no item on a blow) |
| 3b | The hour's runner: level 1 start, segments, start from a kept save, expected readings, a pair thrown out when it misses its start or its route; interp_eval sends a fight's reading on | `builder` (tools) | no | built, f819 (tools/hour_run.py: a level 1 start with the tutorial, segments from a seed or a kept save, each line's expected reading judged by the corpus's own grammar and counted by kind (misreads, lines the model failed and lines the turn left no row for are counted apart), a run thrown out and said to be when its start differs from what the script names, its save was never kept, it leaves its route, it leaves a question the script does not answer, or it stops with lines unplayed; pairs off, on, off, on with a data key flipped in memory, a pair rejected when an arm is thrown out or the arms began from different states; one record file per arm for 3c; each line's and each answer's record carries 3e's first result (f821: `first_result` and `first_result_by`, read from the night's row by turnlog's names), and the summary and the report give it by arm, what was seen apart from a handed pane counted as drawn; tried on the stand-in model only; (f830) from the command line the stand-in answers each scripted line with that line's own expected reading, so a run walks, enters a fight and plays a move to a zone, a guard and an attack; each record says where its reading came from by what took the line (the script's reading where a reader was asked for the reading the script gave it, the stand-in's own where the script gave the reader none, intercept or answer where no reader was asked), the summary and the report say misreads are not counted in such a run (it measures nothing about the reader) and print apart (the counts that were made print, zeros among them; no misread count prints) the lines the game took or changed otherwise than the script said, a pair on it says nothing there measures the switch, and a judge's sheet made from it says it was the stand-in's; --only runs the named segments and needs only their saves; a line whose expect states no reading, or one the reader's own contract (extra fields refused) refuses, is named and its arm thrown out as unanswerable, and a fight move's zone, which only the key's variant of the contract has, is given with the key on and with it off is left out and said so, never counted as the game's doing; a judge's sheet says whether the run was the stand-in's, or that it is not known. *2026-11-24 (f833, GOALS.md's first owner's decisions row):* built at the owner's "let's fix" for the fault the gate found, that Maren's lecture and her wait took every line as her answer: a line opening on "I" or "we" and doing something she does not claim now lets her question go and is read as a new line the same turn, and a bare command ("go north") is still taken as her answer. So the script's tutorial lines and the count of her answers are to be tried again against that behaviour, on the stand-in and then on the real model. Not there: the hour's script (a draft the owner has not read, outside the repository), the kept saves for the later segments (made in session 1; a save made by hand gets its sidecar from --stamp), a fight played from a kept mid-fight save, the real model's count of Maren's questions and of the lecture's go-ons (the stand-in's are what the script was tried against), and whether a pair that leaves its route is run again (the runner only reports it). interp_eval --live now sends a fight's reading to the model, the zone variant with --zone-key on; with the key off the fight cases that name a zone are reported as not offered and left out of the pass rate; tried on the stand-in) |
| 3c | The counts, in the tools: caught by reason and ending, the judge's sheet, turns over 60 seconds beside every percentile | `builder` (tools) | no | built, f820 (tools/turn_counts.py: today's send-backs counted per call by the check's own name in code, grouped as about the world's state (a creature not there, coin the purse did not show moving, words put in a mouth) or about the wording (stiff speech, stale phrasing, worn words, the output gate, the content guard), and by how each ended, from fields only (a retry that passed; a stand-in told for the very task that gave up; the turn rolled back with that call the only one to give up; a written fallback; a rewrite shown; a draft kept; a draft kept after a failed rewrite; else not joined); a refused try is named by the words data gave as its reason, never by reading prose, and a gate's fallback wording is counted as not known to the tool; speech naming what the speaker was not told, instructions copied into a reply, and malformed or cut off answers are listed in the table's output as sent back and not counted by reason, and shown only as a count of calls with a refused try no check names; rows with no record of send-backs are said so, never read as nought; the results pass (4b, 4d) is not built, so "a result the prose contradicts, caught", its endings and "caught wrongly" have no count yet, and the table is extended when 4b adds its log; an answer to a question is a turn, with its own row, time and (when it shows words) card, tried on a question the game really asks; the gateway's own counts are the authority for how many, a disagreement with the call log is printed with both numbers, and the night bot's own gateway task is left out of the evidence; the hour's time table is by the turn's shape and by segment, per arm, with the turns over the bar beside the median and 90th percentile, and the same count beside the medians of latency, the live gate (p95 kept) and approaches; tools/judge_sheet.py: the sheet a reader fills for what reached the page, cards in a seeded order with no arm named, facts uncut or marked cut, marks C, K and U, read back per reader and arm with an unfinished sheet said to be and the readers' agreement, a command line to make a pack from a run's folder and to score reads files, both refusing the repository's saves, logs and data/measured and the folders MERAVIA_SAVES and MERAVIA_LOGS name, no judge built; the sheet's and the scores' wording is approved by the owner as of 2026-11-24 (item 4 of Phase 1's gate report), with the sheet's three sentences that both blind readers flagged left unchanged and with the owner; tried on the stand-in model only) |
| 3e | The first result shown, stamped by release() | `complex-builder` (the turn) | no | built, f821: the first thing a committed operation of the player's line hands to the page before any prose (a result line, a refusal's note, a question, a mentor's note, the fight pane's state) stamps the input once. A pane is marked pane_drawn when the channel drew it and pane_handed when it was only handed: a headless runner's handed pane stands for the moment the window would draw it, but in a real terminal the panel comes after the telling, so a terminal round's pane_handed is not something the player saw then; and since the handed pane takes the stamp, a terminal's later numbers or panel line does not stamp (for the owner to weigh at the gate). tools/latency.py gives the first result over what was seen and, beside it, with a handed pane counted as drawn, with the counts drawn, handed, none and failed (a turn that failed is counted apart, never as one with no result). The stamp is in the harness's rows: nightrun's turns, and the hour's runner (tools/hour_run.py), which reads it from them into each line's and each answer's record and gives it by arm; a hand-played session's turn log has none (its zero would have to be taken at console.ask in run()). Empty today: turns only told, talk, a fight's opening, a line not taken though its failure note shows, results that wait behind a passage, and a failed naming passage, which has no stand-in |
| 3 | **The session:** reading baseline, the hour's script with switches off, 1b (*decided since, f1029*) and 2c off against on, the owner's own hour | the owner's card | yes | planned |
| 3d | Paper, while the session waits: the combat plan (doc 28 Part B as doc 39's fights group), for the owner's approval | the main session | no | written: docs/design/43_combat_on_the_ruling.md, not yet read by the owner |
| 4i | One function settles a sale, and the person named is the buyer or it is refused | `builder` (`complex-builder` if the sale's operation has to change) | no | built, f822 (*2026-11-24 (f835):* both blind readers flagged 5 of the sale's refusals; f835 (4ba0de0) reworded lines of the sale and the pane, read blind again and chosen by the owner, and a sale answers a person gone from the story as no such person; the marks are with the owner, not yet in the tree) (only an empty target, or the seller's own id, means no one named: any other target that is not a buyer here is refused, never sold to another; people shown by the same words are one choice, the best payer; a lot of gear is one settlement of pieces the same in everything but the uid; the answer to who is a short line that is one name, never a deed or a negation; the buyer's purse is not checked because none exists, 4h decides; the pane still shows only the best buyer for each item; goods sold do not enter the buyer's stock, as before; the pack property and the purse note in finish_sale still read the one player) |
| 4a | `targets_for` gains a creature the scene holds and the mount; held in step with `truth.scene_of` by a test; an attack on a creature it holds starts the fight | `complex-builder` | no | planned |
| 4b | One fact pass, with what stands after the send-back set per check | `complex-builder` (the gateway) | no | counting built, f1190 to f1226 (one read of each passage and reply for five kinds, and since f1227 a second for things the player is told to have on them, by the game's own model, engine/story_reader.py, its sums fitted by tools/story_check_fit.py and scored by tools/story_check_score.py on kept cases; it runs once the player has the passage, stops when they type, and writes to logs/story_check.jsonl only, engine/story_count.py); joining the send-backs, and what stands after one, planned |
| 4c | A fight's rows from its facts; the bus's other events to rows; an item lost; a lock; every step that halts writes its row and line; the aftermath's heads; lines for the owner's reading | `complex-builder` (the turn's record; stub_fight) | no | planned (the count of f1197 reads the fight, the pack and the transfers as they stand and writes no row) |
| 4d | A protected step's line ahead of its passage; `result_alone`; the exact checks and the counted ones; the rewrite through the pass; off, count, on; `contradicts_nothing` retired | `complex-builder` (the turn, the gateway) | a paired run before "on" | the exact checks count (coin, item, item count, creature dead or fled, a step not done; f1190 to f1226; on the held-out set 109 of 122 false claims caught, every kind 83% or more, and 6 of 352 true passages flagged, 31 December; f1227 counts a sixth, a thing the player is told to have on them and does not); the rest planned |
| 4e | Terrain a fight's passage invents, counting first | `builder` (a check registered in the pass) | counted in 4d's run | planned |
| 4h | The quote on today's reading: two kinds in the catalog; the counter, saved; one settlement; the quote's rules in `lapse`; the speaker told quotes and what they buy; the price check on speech; behind its key | `complex-builder` (operations, the purse, saves, speech requests re-recorded) | a paired run | planned |
| 4f | The reader's smallest framework, its switch, the step cap in data (after question 11 is answered) | `complex-builder` (the one reader) | no | planned |
| 4g | Trade slots and the attack's target | `complex-builder` | off against on, the corpus and the script | planned |
| 5 | A design note: kinds in data, what a town may grow | the main session, for the owner | no | planned |
| 5p | The day's count of people ruled in is saved (RELOAD-12); a kept passage carries its place | `complex-builder` (saves) | no | planned |
| 5a | A thing named and not offered: `targets_for` and the act's ruling taken one step further; one key against f394's adoption | `complex-builder` | a paired run | planned |
| 5b | A person the passage invents, made real when spoken to; who is told present against who is here, counting first | `complex-builder` | in 5a's run | planned |
| 6a | tools/balance.py repaired (it passes `band`, which engine/combat.py's fighter_from_creature does not take *(h)*) | `builder` | no | planned |
| 6b | Tuning, one feature per settled change; f801 on state | `builder` | paired runs | planned |
| 6 | **The owner plays; the blind hour again** | | yes | planned |

**Added by the owner on 2026-11-23, after Codex's improvisation review (GOALS.md's row).** Built beside phase 1, in this order,
by the session that verified the review; none waits on a card but R6, and R3's controls are counted at session 1. R7 was added
by the owner on 2026-11-24 as a count first; the count said not to build it.

| | Feature | Who | Card | Status |
|---|---|---|---|---|
| R1 | A known part of the place the character is in is reached, or refuses with its reason, before any search; roads and dungeons keep their own rules | `complex-builder` (the turn's move) | no | built, f812 |
| R2 | The act's dependencies: a partial result keeps only what its needs still allow; needs held across a situation; a situation ruling's dependencies checked as an act's are | `complex-builder` (the act, the ruling's contract) | no | built, f823 |
| R3 | An assault needs the reader's mark and an effect a standing ruling applied to that person: none from the mark alone, none for a step that did not happen, no guessed victim; what was said is decided once for the turn. Its key ships on (the owner's exception) | `complex-builder` (the turn, the law, the act) | its controls counted, session 1 | built, f824, key on |
| R4 | A line in which nothing was said leaves no claim in a person's memory: told, promised, a name given | `complex-builder` (the reply's commit) | no | built, f825 |
| R5 | The counting tool: two approaches to one situation, and what witnesses recall after a load | `builder` (tools) | no | built, f826 |
| R6 | Recall says who told what, behind its key, off | `complex-builder` (the reply's request) | its pair, the session after R5 | built, f827, off; the gate's two writers fixed (f831, f832) |
| R7 *(added by the owner, 2026-11-24)* | The reader's `speech` as the only source of what was said: the count first, then the build | the main session (a count on the corpus) | yes (the owner's card, 2026-11-24) | counted, not built, f829 |

**Added by the owner on 2026-11-24, after six blind plays (docs/design/46_blind_play_faults.md).** Built in this order. Doc 45's
eight rules bind each. Every new line the player reads is reviewed blind, revised and read blind again, and then goes to the
owner, before it ships (the owner, 2026-11-24: "Have a blind reviewer go over these and then revise them to be more human
then try again with a blind reader"). H5, H6 and H10
change what the narrator is asked and ship on, with no key and no paired run: the owner's exception to the rule for measured
changes, 2026-11-24 ("that's fine to ship them on"), for these three rows only. The baseline of session 1 is taken after them.

| | Feature | Who | Card | Status |
|---|---|---|---|---|
| H10 | The leaks: the "[ability]" slot filled from the character's own abilities, and a check at startup that no shipped line holds a bare "[...]"; a lone backslash stripped; a written "\n" mended and the passage kept | `builder` began the slot and its check and `complex-builder` finished them (the fill asks the fight's own rule, taken out of `act_ability`: that was never `builder`'s work, and I routed it wrongly at first); `complex-builder` (the escapes: the mend sits in the gateway) | no | the escapes built, f837 (an escape the model wrote is mended in the gateway before any check reads the answer and the passage is kept; any backslash left in a prose field is refused; at the screen the story's lines keep none and a note keeps a file's path); the slot built, f836 (data/rules/slots.yaml declares each slot, what fills it and where it is read; engine/slots.py fills a line from the acting character's own record with an ability the fight would take from them at a first round, and a line nothing fills drops; a startup check refuses a bracket that is no declared slot and a slot where no reader fills it). Left: the lines of Maren's that changed wait on the owner's read (doc 46, "Still for the owner"). *Since f1059:* no written line of hers holds a slot, so slots.yaml and engine/slots.py are gone; the startup check stays, and refuses any bracket in a shipped line and any command in one that names an ability (engine/data_check.py bracket_problems) |
| H1 | The floor honest: a blow a floor holds lands 0 in the line, the recap and the hover, and one line says who turned it; every floor, not the mentor's alone | `complex-builder` (the fight's recordings) | no | built, f842: one read-back of the floor's own fact (engine/damage.py shown) gives every reader of a harm's figure the health it took: the line, the recap, the hover's working, the figure after the narration, the saved fight, a flurry's sum, a rebound, a torn wound, the side harms and a guard's share. No health, fall, outcome or die moves and no request to a model changes: the narrator is still told the blow by its force. The mentor's floor says who turned it in the owner's two lines, by what the struck fighter's character knows her as; every other floor keeps its own line. For the owner (doc 46, "Still for the owner" 12): the sentence said again for each held bite of a round with the wolf's number gone, and an attacker's heal from a held blow shown beside 0 damage |
| H5 | No narration of a round in which nothing happened: a refused move costs no round and shows its reason; a free round with no events asks the model for nothing | `complex-builder` (the fight's round) | no | built, f838: a round whose story holds no event asks the model for nothing, by any kind of outcome, and a plain interpose with no ally in reach is refused before the round in the words Shield Ally already had. Every other refusal in a fight was read: all but one kind already cost no round and show their reason. That kind stays as it is, by the owner's word of 2026-11-25 ("let's keep it as an attack for now but leave room to change this in the future"): an ability, a taming, a binding or a whole-turn movement refused is said with "You attack instead." and the attack is the round, as doc 33 keeps it |
| H6 | A ruling never makes the thing the same line's refused step was after; the refusal's reason is told once, without the wish beside it | `complex-builder` (the ruling, operations) | no | built, f839: a step that tried for a thing and did not get it marks the turn's ledger (`failed`, beside `refused`), each row with what the step was after and whose step it was; the ruling of a later step in the same line is told what the line's earlier steps did not get, and whatever it answers the engine never makes a need that is one thing with it (engine/objects.py same_thing: every word of the shorter name among the longer's); a theft's brief gives the game's reason and never the model's. Left, in doc 46's "Found on the way": a scenery pick_up of a thing the law would refuse, and a thread's title spoken as a clause |
| H7 | The repair keeps the deed, as the owner approved it on 2026-11-25 after it was run over the six games' records (doc 46, "H7 against the records"): the audit is shown the plan whole, behind a key, off; a repair, the audit's or the world's own, that leaves a lone `look` where the first reading held none is a failed repair and the player is asked to put it another way; the verb test is not run again on a repair; the audit's "no" on a repeated plan stands only where the plan takes the player's coin or another's goods (H9) | `complex-builder` (the one reader) | its key, session 1 | built in part, f843. Built: the key (interpret.yaml `audit_sees_whole_plan`, off in f843, on since f849 by the owner's decision), which shows the audit each step's speech and summary uncut; the audit's road of the lone look (a second reading that ends at a lone `look`, where neither the first reading nor the plan the audit was shown held one, is a failed reading: nothing runs, no minute passes, and the player is asked to put it another way on the audit's own road); and a test that the verb test is not run on a second reading. Not built: the world's own road (run over the corpus the rule as worded stops six right readings and no lost deed; doc 46, "Still for the owner"). The repeated plan that takes coin or goods was built with H9 (f845) |
| H8 | The reader's numbers bounded from data, each once: out of bounds is asked or refused, never clamped; a length the line never gave is the engine's own; a wait of six hours or more asks sleep or wait | `complex-builder` (the reader's contracts) | no | built, f844: a length of time the reader returns stands only when the line's own words back one, by kind and never by value (engine/clock.py backs; the words in time_words.yaml); a wait with no length stated is the engine's default; "until" something that is no length asks "How many hours?"; a wait past the longest is refused with nothing passing; a wait of six hours or more that does not say sleep asks "Sleep or wait?"; the wait's, a job's, a purchase's and a request's bounds are in data, each once. Both questions take their plain answers and let a real deed through. Not built, for the owner (doc 46, "Still for the owner"; the whole list in docs/play/2026-11-24_blind_six/h8_counts.md): a job's length over its longest is still held to it without a word, counts are still cut silently to what is held, and a question asked in a line of several steps drops the later steps |
| H9 | Goods and coin move only on the line's own words: coin for nothing refused unless the line gives it; a key item shown, not given, unless the line gives it; the haggle and the sale take one counterpart | `builder` (`complex-builder` if the sale's operation changes) | no | built, f845, by a `complex-builder` (the purchase's road crosses more than two modules): coin handed over with nothing to book it against is asked about once and moves only when the answer gives it whole or a ware, fee or bribe takes it; a key item goes only to the one it is meant for and is otherwise shown and kept; the haggle's roll and the purchase take one seller (seller_of), a ware someone here sells going before a mount or a house read from the line; and, with it, the audit's no stands on a plan that takes coin or goods. For the owner (doc 46, "Still for the owner"): a stated purpose cannot be paid by the answer until a line is read, deposits, a key item given for good, decision B |
| H3 | Maren takes a line ahead of the reader only when engine/addressing.py answers her; any other line goes to the reader and the person it names stands; her tests of a quoted line, of her name anywhere and of a talk that names no one go; her reminder said once a place and never in the guild hall, in the acting character's record | `complex-builder` (the turn; her intercepts' recordings) | no | built, f840: her own tests of words are gone and engine/addressing.py decides (scenes/mentor_actions.py mentor_addressed); a line is hers only when every clause it says to anyone is said to her alone, and the person the reader names stands; a talk that names no one is hers when the player's last talk was to her, or when she spoke on the line just before and no talk with another is open, and otherwise goes on as any talk does (my rule in place of the test that went: doc 46, "Still for the owner"); her reminder waits a count of lines kept in data, is said once a place and never in the guild hall, in the acting character's record. Until H3b lands, a name with no comma reaches her only when the reader names her. *Since f1056:* she takes no line ahead of the reader and has no reminder; a line typed beside her is read as any line is, and answered as any person's is |
| H3b | Addressing's three missed forms, for every caller: a name with no comma, a role's head word, a line that is a name and nothing more | `complex-builder` (the fight, the party, hiring, the leaving) | no | built, f841: the line is read as typed first, and only a line that so speaks to no one is read by the three forms: a greeting or thanks and then a name set off after it ("Thanks Maren", "Hey Maren, what now?"), a role's last word where a comma sets it off ("Clerk, two rooms"), and a line that is a name and nothing more. Of every line that spoke to someone before, none reads otherwise but lines opening "now I", which are now the player's own. A line read only by the forms orders a companion or a hire only where the order's own word opens what is said to them, and is never taken from a rule that took it before (the leaving, the farewell, her hunt): the leaving reads such a line whole, and the ones who answer it (Maren, a hire) take it in late entries of the intercept table, after every other rule and before the reader. This ends what f840 left worse ("thanks maren" answered by the tinker). For the owner (doc 46, "Still for the owner"): the lines the forms still read wrongly |
| H4 | What lets each of Maren's questions go, in data: a bare command at every stage; any deed of the player's own from her third stage on; a deed of going at her first two, after which she stays a stranger and does not stop the player again (the owner, 2026-11-24: "Don't have maren stop the player again"); one list of command words in data; a "?" in an answer a question back only when the whole line is one | `complex-builder` (the turn's question rule) | no | built, f846: each question's row in data says what lets it go (command, deed, going); a bare command goes through at every stage when what it names is here; from her third stage on any deed of the player's own lets her go; at her first two a going is let through to the turn and she lets the player by only when they then stand somewhere else, or said they passed her, and otherwise asks her question again; a habit ("I mend things", "I head to the inn most nights") is her answer; all six of the row's founding lines are met. For the owner (doc 46, "Still for the owner"): the walk-off against "the tutorial should be forced", the anchor rule for bare commands, the habit test's known error, the known misses and one known leak |
| H2 | The first hunt says its rules before the first blow: Maren says she stands back; flee and parley refused before the attempt, costing no round, the reason shown; in any fight a line addressed to someone present who is not fighting is theirs and costs no round | `complex-builder` (the fight's reading) | no | built, f847: as the hunt begins Maren says one of two approved lines, shown as written; a flight or words at the foes in her fights (the hunt and the troll) are refused before they are tried, free, by one rule the pane, the scene and the service all read (engine/combat.py way_barred), and the pane says "You can't run from this one." from its first showing; in any fight a line whose every clause is said to one person present who is not fighting is theirs and costs no round; asked to fight, she refuses in one of two approved lines. For the owner (doc 46, "Still for the owner"): which lines count as asking her to fight, whose a talk said to no one is, what a mid-fight answer can still move, the troll's unread line |
| H11 *(added by the owner, 2026-11-24: "Yes add one small row for the record keeping correctly")* | The turn's record keeps the words as the page was given them, after the screen's gate and not before it; the three ways onto the page that skip that gate (a legendary item's description, the journal, the data of a panel or a fight's pane) pass through it | `complex-builder` (the turn's record; the recordings' shown words) | no | built, f848: the gate stands at the console's door, so the page, the turn's record, an operation's held lines, the save's untold lines and the recordings are handed the same words; a window's data is gated but for the handles each page declares; the views that lay out a record's words gate what they read; a scan (tools/sim/page_words_848_test.py) holds every way onto the page it can see and lists what it cannot. With it, because the record showed it: what a person does inside a spoken block is shown again, apart from what they say, and a spoken paragraph wholly in brackets is sent back to the model. For the owner (doc 46, "Still for the owner"): what a player now sees that they did not, and what the refusal costs |

**Added by the owner on 2026-11-25: step 1m, Maren refined (docs/design/48_maren_refined.md).** Each row's clause, class,
builder and tests are doc 48's and are not repeated here: this table holds the rows' status alone, kept as the tables above
are. Built in doc 48's order; its build log is docs/design/48_build_log.md. M20 to M26 follow card session 1.

| | Feature | Who | Card | Status |
|---|---|---|---|---|
| M1 | doc 48, row M1 | doc 48 | no | built, f850 |
| M2a | doc 48, row M2a | doc 48 | no | built, f851 |
| M2b | doc 48, row M2b | doc 48 | no | built, f854 |
| M3 | doc 48, row M3 | doc 48 | no | built, f852 |
| M4 | doc 48, row M4 | doc 48 | no | built, f853 |
| M5 | doc 48, row M5 | doc 48 | no | built, f855 |
| M6a | doc 48, row M6a | doc 48 | no | built, f856 |
| M6b | doc 48, row M6b | doc 48 | no | built, f857 |
| M7 | doc 48, row M7 | doc 48 | no | built, f859 and f860 |
| M8 | doc 48, row M8 | doc 48 | no | built, f861 |
| M9 | doc 48, row M9 | doc 48 | no | built, f862 |
| M10a | doc 48, row M10a | doc 48 | no | planned |
| M10b | doc 48, row M10b | doc 48 | no | planned |
| M10c | doc 48, row M10c | doc 48 | no | planned |
| M11 | doc 48, row M11 | doc 48 | no | built, f863 |
| M12a | doc 48, row M12a | doc 48 | no | planned |
| M12b | doc 48, row M12b | doc 48 | no | planned |
| M13 | doc 48, row M13 | doc 48 | no | planned |
| M14a | doc 48, row M14a | doc 48 | no | planned |
| M14b | doc 48, row M14b | doc 48 | no | planned |
| M15 | doc 48, row M15 | doc 48 | no | planned |
| M16 | doc 48, row M16 | doc 48 | no | planned |
| M17 | doc 48, row M17 | doc 48 | no | planned |
| M18 | doc 48, row M18 | doc 48 | no | planned |
| M19 | doc 48, row M19 | doc 48 | no | planned |

**R1, known and left (f812's review).** Three edges the feature does not close, recorded so that none is found twice:
- On a road and in a dungeon the reader is offered no part, but the scene's lines (engine/features.py's lines) and the targets
  (engine/targets.py) still list a part a ruling made there; a move to one by name is answered "nothing here goes by that name".
  Roads and dungeons keep their own moves, so the fix is to stop listing such a part there, or to let those moves reach it.
- In a town that holds parts, a line naming both a trail and a part's kind word goes to the part, not along the trail.
- A search step whose `seek` holds a part's id searches where the character stands. The reader's mistake, so it becomes a case
  of the corpus with R3's lines, not a repair of its own.

**R2, known and left (f823's review).** Four edges the feature does not close, recorded so that none is found twice:
- Inside a situation's rule (engine/situation_parts.py ruled()), what a change counted for is not ruled again when a later pass
  drops it: a world gain that moved someone, one reached after a warning, evidence found, a stance taken, the count of changes
  kept. This happens with one situation after f613's last pass (one stance a person may hold at once), and with two situations
  in one act. The fix is to rule again until nothing more drops. It is older than f823.
- The deed an act leaves (Acted) is noticed before the act's changes are written, and the writing may skip a change without a
  word, so the deed can list a change that was not written.
- How often a situation's ruling is sent back for its needs, and what that costs a turn, is not measured. It is counted at the
  next live session on the owner's card.
- An act on a talk check can change a part of the place, since the act's chain never checks what a part's change of state rests
  on. A situation change resting on such a state is refused as words while the state itself is written. It is older than f823.

**R3, known and left (f824's review).** What the feature does not close, recorded so that none is found twice:
- Missed by the rule, its known cost: an act that waits for its ruling and is taken up on a later line; a deed a situation rules
  later; a step marked force of a kind other than talk or an improvised deed (move, give, take, show and the rest) with no social
  check, which keeps its handler and records no assault (one that carries a social check and has someone here is turned into a
  talk, as before f824, and so is ruled as a forced talk); a target who flees still answers.
- A forced talk to a hire or to Maren: the deed is ruled by the act first, and the words are then answered through the hire's or
  Maren's own talk, which is not given the frame of the words said alone.
- The victim is only ever the one the reader named: every step that runs keeps its target as read, before any repair, prepare or
  handler fills one in (a partner, the one spoken with last, the only one here, a payer, a seller), the audit's own steps too, and
  the law reads that. The law resolves that name against who is present when it judges.
- A repair that moves a step onto the person the line itself names (to the named) is not followed by the law, which keeps the
  reader's own target: with the key on it can miss an assault and never invents one; with the key off, the control, the reader's
  own target is judged on the mark.
- A step asked back is still written into the line's record of what was done (f644's check). The fix is to read whether the step
  stood, as its own feature.
- With the key off, the control: an act left waiting and a deadly warning leave no trace, so the mark alone still convicts there.
- The list of effects stands in for the deed: no change says a person was held or hurt. The owner decides the list
  (data/rules/law.yaml), narrowed after the review to afraid, angry, hostile, terrified, flees and surrenders.
- An unforced line with markup that the reader left without speech now tells the person its quoted or plain words only; the
  gesture in asterisks is no longer shown to them. No golden covers it.
- A forced talk whose person is not here is not handled by the forced talk itself (the audit asks first today); a forced buy
  carries its mark into its haggle question.
- The act's telling is given the whole line, quoted words included, so the narrator may voice an answer before the person's own
  reply. To watch at session 1.
- The keep bar counts assaults recorded; the corpus offline checks only the reader's mark. Session 1 needs a count by turn (R5's
  tool or the live gate).
- R1's corpus case (a search step whose `seek` holds a part's id) still waits for a line the owner has read.
- The two playtest lines among R3's fifteen (the pull to cover, the bench wedged across the passage) are not marked owed. The
  corpus's owed mark names a fix of the plan and its count is pinned at none (tools/sim/line_patterns_648_test.py); a misread is
  the reader's and is never repaired in the plan. Offline each carries the right reading; since 3a (f818) each carries 3a's
  `misread` mark, the model's logged reading from the playtest's turn rows, and the misread itself is counted live on what the
  model returned, before the plan's repairs.
- A "no" from the act drops the words said with it.

**R4, known and left (f825).** What the feature does not close, recorded so that none is found twice:
- The conversation's own record keeps the line as typed, since the person saw it and answered it: the scene's talk (and its row in
  the save), the person's record of what they heard (partings), a hire's talk and the other hires' record of it, the questions a hire
  or Maren was asked, and Maren's talk, where a line that said nothing is kept under a label of its own and never as what the player
  told her. The person is still asked to answer the line, and its reading is given it whole.
- So the reply and the record can disagree: a person given a line that is all deed may answer a name or a promise written inside
  it ("Sefa, is it?"), while the engine keeps neither. The fix is not in the reply's commit: a talk that said nothing is a deed,
  and a deed belongs to the act, as a forced one has since f824. Brought to the owner, not built.
- What a line said is the reader's speech first, and the markup only when the reader gave none. Speech told inside asterisks ("I
  tell her my name is Sefa") therefore counts as said when the reader lifts the words out and as nothing said when it does not,
  while the same sentence with no asterisks always counts. The rule is f824's (scenes/markup.py spoken); how often the reader
  leaves such a line without speech is for R5's tool to count.
- With nothing said, what the model would have the person or the hire keep of the line (`remember`) is dropped, not kept as seen.
  A deed inside a talk was never ruled by the engine, so a row of it at first hand would record what the game did not decide;
  until f825 it was kept under the wrong kind, as told. A first hand memory of a ruled deed is the larger change the owner left
  out on 2026-11-23.
- Only Maren's record marks a line that said nothing, and the mark ("Player (no words)") is shown to the model in her talk's
  history. A hire's own talk and the other hires' record of it keep the plain label.
- Give, show, pay and a hand in add the game's own note in brackets to what was said, so a show with no words counts as words: the
  model's `remember` may still be kept as a told row of what it saw, a name only when the note holds it (the thing's own name), and a
  promise is asked only when the note holds a promise word.
- An act's ruling wrote told rows from a change to what someone believes or doubts (engine/act.py, engine/situation_parts.py) whether
  or not anything was said. R4 is the reply's commit; the ruling is not touched. Fixed by f832: such a row is now the person's own
  experience and no claim (R6's paragraph, "(b) is fixed by f832").
- When something was said, what a person or a hire keeps (`remember`, a promise) is the model's reading of the words; only a name is
  checked against them. A hire's promise field is still asked of a line that said nothing; only its keeping is guarded.
- A line to a hire or to Maren by their own intercepts (a hire named, Maren named, a talk in a fight) goes to them whole, as before:
  only what they keep of it is guarded. on_talk's own path hands the words said alone since f824, so the two differ in whether a
  gesture beside words is shown, and with the whole line given a hire's `remember` may still be read from the gesture.
- Maren's answers to her own questions in the meeting are read by her stages as typed (a yes, a question, going words); only her
  record marks one that said nothing. An answer with a deed and words is kept whole, deed included, among what they told her.
- The yes or no to a hire's errand is read from the line whatever its markup, and the hire keeps that they were given leave or refused
  it: a deed, not a claim of the player's words.
- The words said live on the step's operation (engine/operation.py `unsaid`). A hire's or Maren's talk run with no operation open (a
  test, a tool) reads as said. converse_many, on no live path, takes no words said: each character's line is read as their words.
- A situation's told mark, an audience asked for, a prisoner's deal and Orenna's name are read from the words said; the trust a
  situation waits on and the "heard" deed that looks at its ways again still follow a talk that said nothing.

**R5, known and left (f826).** What the tool does not do, recorded so that none is found twice:
- The script (data/replay/approaches.yaml) holds one situation, the granary's, with the owner's three lines, no follow up
  (`after_load: []`) and nothing the witness holds before play (`holds: []`). The format carries all three: any number of situations;
  after_load lines, each with an `expect_after` (refused, moved, stood, changed or said, true or false); and for each staged person
  `holds`, rows of {kind, text, source, subject, about, days_ago or minute, importance} made by engine/memory.py keep inside the
  staging operation, checked on load (a kind the engine knows, first hand only from themselves, a claim from someone staged, the town,
  the guild or the character, no more rows of a kind than a townsperson keeps). R6's attribution counts need those rows: while the
  witness holds nothing told by anyone, no reply can be marked as rightly or wrongly attributed.
- The staging text was written for this tool and the owner has not read it yet; it waits for the owner's reading as the follow up
  lines do: the witness's epithet, description, concern, personality and traits; the features' and the object's descriptions; the
  thread's title, stage and fallout; the condition's label and who it is by; the characters' names. The witness it writes is "slow to
  trust a stranger" and cautious, which may push every reply, in every arm alike, toward recalling nothing.
- Staging goes through the engine for the people (the store's save_npc), what they hold (memory keep), the place's parts (features
  register), its things (objects make) and the situation's parts (situations check, situation_parts register). The thread's own record
  in the world's state and the place's residents are set by hand: the staged place holds only the staged people, each protected and
  each known to the character by name, and a place's whole population comes at once (npc/life.py FIRST_BATCH set to none, as the
  suite's stand-in sets it). Who is present therefore differs from the game.
- First hand recall can only be of what was done to the witness, or seen by them. Willing help, a barricade and a pull to cover write
  no row of any kind about the character in the witness's memory (the larger change the owner left out on 2026-11-23); an assault is
  the one deed that does: `experienced` for the person laid hands on and `witnessed` for those who saw it. So a witness asked what
  the character did for them recalls from nothing but what the script has them hold.
- Said aloud is the game's own answer or none. A step is `yes` or `no` only when an operation of the line decided it (scenes/world.py
  said_aloud keeps the answer as the operation's `unsaid`; the tool watches engine/operation.py spoke being called), and `undecided`
  otherwise: the game decides what was said only for a talk, so an improvised act, a forced talk with nothing quoted (forced_talk
  returns before said_aloud) and the farewell's intercept are undecided. What scenes/markup.py spoken would say of an undecided step,
  read on the text the game hands its steps (the scene's line_text: an answer joined to its question), is kept in the row as
  `rule_says` and counted nowhere. A turn is `all`, `none` or `mixed` among its decided steps, `undecided` when steps ran and none was
  decided, and `nothing_ran` when no step began; the turn's state is information about the turn only.
- Claim rows are rows of engine/memory.py CLAIMS written in the turn, counted by row: by anyone; told by the character (the acting id
  as source); and of those, each by the write that made it, never by its turn. The tool watches engine/memory.py keep, the one way a
  memory is made, and for each claim row notes the operation open when it was made, what that operation had decided about speech at
  that moment, and whether it was made inside engine/act.py _person or engine/situation_parts.py keep_changes, the engine's two
  writers of what a ruling changes in a person (since f832 their one claim is a warning, told by the one who warned, and a change
  of belief is the person's own experience, no claim; the engine has no constant that marks such a row, so
  the tool names the two functions once, at its top). Classes: from words the game decided were said; from a talk the game decided
  said nothing (R4's count); written by a ruling (R4's recorded leak until f832; since then never the character's), whatever shares its turn; written while the game had decided
  nothing and no ruling was writing; unattributed, a row made with no operation open or whose write was not seen. A stored row is
  matched to its write by holder, kind, source and words (a row counted up again, by its `about`).
- On a played line of a talk and a deed the game keeps no talk that said nothing: on a marked line scenes/world.py scrub_markup
  drops a wordless talk when the plan holds another step; on a plain line an unforced talk is decided as said (scenes/markup.py
  spoken reads the whole line; a forced talk stays undecided, as said above), and wordless_talk drops a wordless talk that restates
  the deed, is aimed at the one the deed is for, or goes to someone the line already talks to. On
  the stub a line of two talks kept only the one with words. So a talk the game decided said nothing with a ruling's row in one
  operation, and a `mixed` turn, are pinned in the test on writes and operations of its own, not on a played line.
- One played turn of the real game can pair them all the same, and the tool cannot stage it. After every talk, with words or
  without, the person's open ways are looked at again (engine/situation_parts.py heard, then the situation's ruling, whose
  keep_changes wrote told rows with the character as their source until f832, and since then only a warning, told by the one who
  warned): the case R4's paragraph names. The tool registers its
  situation with no ways (ways=False, the thread's paths empty), so no script reaches that path, and no played turn or check
  exercises it. The watch wraps keep_changes wherever it is called, so such a row should count under rulings and leave R4's count
  at 0; that is read from the code, not seen. A script that wants the case needs staging with ways first.
- A row holds the reader's steps as read and the plan after the audit (the turn log's final steps), each with whether it began. The
  reading is judged against the script's expectation by tools/interp_eval.py judge on that plan and the intercept (`reading_met`).
- The diff of memory rows cannot see a row written and trimmed by its cap within one save; a row counted up again (its `times`) is
  counted as written.
- A step's fate, and the operation whose answer says what it said, are matched to the line's action operations by kind in order; a
  step the audit rewrote after its operation began, or a prepared step (a walk, a hand in) with an operation of its own, may be
  matched to the wrong one. An act left waiting for its ruling stands as a step and is noted in the row's `act` list as waited (R3
  left it so).
- Assaults are read from the world's record of offenses (the deeds of the world's state), before and after each turn, each with
  whether the victim kept a first hand row about the character in that turn.
- Which sentence of a reply is recalled as seen and which is said to be told no rule can tell: the pack is for a hand reading, a
  file a reader. `--score` counts each reader's marks per arm (F, W, I, A, M, N; R6's false first hand is W, its right attribution
  A, its right first hand F) and lists the sentences on which the readers differ. On the stub every reply is the same fixed
  sentence, so a stub run measures the tool and nothing of recall.
- Arms: the tool's table of arms names the arms the command line accepts, each with what it is and the keys it sets: `control`, which
  sets none, and `attributed` (R6, f827), which sets memory.yaml `recall.attributed` on for its own recall alone, on that arm's copy,
  through the key's accessor (engine/memory.py override), put back on every way out. main() passes each arm's keys; the command runs
  the control alone unless `--arms` names more; run() given no keys switches nothing, and its before_recall hook can still switch
  anything for a test's arm of its own. Each arm runs on its own copy of the saved campaign, their order turned by one each card (kept in the row and in key.json). The tool
  checks that each arm's witness rows before the recall are equal (`rows_equal`), that what a count reads is the same as each arm's
  recall begins (`carried_equal`), and that each card is the same in every arm but for its reply. A recall in which an arm's reply
  stood in, or an arm's card differs, is left out of the pack whole, every arm's card of it, so no arm loses alone; the summary says
  each of these.
- What carries from arm to arm in the process, and what the tool does about it: the stand-in's dice are seeded the same before every
  recall; pulselog.LOG and the gateway's FALLBACKS are emptied before every turn, as tools/live_check.py does; the embedder's off
  switch is put back (llm/embed.py reset). Not reset: the embedder's cache of vectors (llm/embed.py: nothing outside llm/ writes it;
  it changes how long a call takes, never its answer) and the server's own prompt cache, which only the turning order answers.
- A recall reply is the witness's when its request's head names them ("YOU ARE: <name>,"); ids are not in a request, so two people
  of one name could not be told apart. Its seconds are every such call summed (the reading and the words on the decide then speak
  path, the one call otherwise, retries included); with no call it has no time, is left out of the median and counted. The card
  shows what the player read of the reply (the turn log's shown speech, after the contracts); the model's raw text is in the row, and
  `reply_changed` says when the two differ. A reply whose call gave up, whose reading gave up, with no call of the witness's, or of
  which nothing was shown, is a stand-in: flagged in the row and counted in the summary, and its recall is left out of the pack.
- The rows on a card are those the witness held before the reply that its path can show: on the whole reply's path every row of the
  person's window but their own life's; on the decide then speak path the rows about the character in front of them (the reading's
  and the words' "YOUR MEMORIES OF THEM") and the rows of their own days (the words' "YOUR OWN DAYS LATELY", engine/memory.py
  lived); each request shows the latest of these up to its own count. The card gives each row's kind and whom it came from, and
  nothing that depends on the arm: which rows this reply's requests showed is in the row and in key.json. The requests' lines are
  matched to those rows from the newest line to the newest row whose rendered words the line carries, case and runs of whitespace
  folded, each row once a request. The matching depends on R6's lead being put before the words without rewriting them. A row written
  earlier in the same turn, before the reply's request, is not on the card and its line is counted unmatched.
- The load compares the live game before the save (the thread's record whole, its effects, the world's deeds, the place's parts and
  things as stored, who is present, each present or staged person's regard for the character and memory rows, those not yet saved
  among them, the character's place and the acting character's own record whole as the store dumps it) with the game opened again.
  On the test's four loads no field of the character's record was set anew by the opening, so none is left out. A row the live
  window holds with an id is read from the store, since a saved row is never written again from the window. The snapshot does not
  hold the hires and their rows, the other threads, the conversation and a pending question, the scene's own state, people's fields
  beyond regard and memory; and it is taken after the reopened game's opening has run, so what that opening changes is read as kept.
- `--live` takes the game's own model server through the developer tools' one way to it (tools/runtime_cli.py load): started as the
  game starts it, its files checked against data/runtime/server.yaml, its logs and run files under `--out`/server, and refused in plain
  words when the game is open or the files are not in place; or with `--live --attach` the open game's own. For an attached server,
  whose model and build runtime_cli says it did not check, the tool checks before any turn from its /props that it runs the game's chat
  model file, gives each slot the game's context, has as many slots as the requests are pinned to, and that its embedder runs the
  game's embedding model; a /props refused for the key is said so. meta.json keeps the server's report whole (runtime_cli's report: the
  build, the device, the machine's class, the model's sha, the slots, its warnings), and the summary's head prints each warning: what
  still differs from the game is what that report says. `--live` was run once against the game's own server, a smoke run on the
  owner's card on 2026-11-24 (both arms, never a measure; below); `--live --attach` has not been run against a server, and in the
  test only the stub's path and a stand-in for the game's runtime are played. A run in which a call
  gave up says so in the summary; a run whose every recall reply stood in ends with a failing exit; an `--only` that names no situation
  stops before anything is made.
- The run's own saves and logs are set under `--out` before a campaign or a server opens, and the run refuses to start otherwise; what
  it sets in the game's modules (the audit and refusals logs, the first batch, the stale world check, the ledger's binding, the saves
  folder) and the model's source are put back on every way out, a refusal and an interruption in a turn included. run() asserts nothing
  about other folders: main() lists the repo's saves/, logs/, recordings/, data/measured and run/ before and after and fails its exit
  when anything there changed. With a started `--live` run, runtime_cli's look whether the game is open may make run/game.lock: the
  listing names that file as the tool's own, never another process's. For anything else it cannot say whose write a change was: with
  a suite running or a game being played beside it, the tool ends with that warning and a failing exit though its results stand.
- The smoke run of 2026-11-24 (f829): the tool started the game's server and stopped it, played the script's two approaches and
  four recalls with no call given up and no reply standing in, the cards the same in both arms; a write to saves/.suite_running
  while it ran tripped the warning above. What it showed of the game, on one read of each line, so a lead and not a count:
  (i) No memory row was written for anyone in either approach's turn. The barricade's ruling kept the passage blocked; the cover's
  kept only Eda's willingness toward the character (wary). Asked after the load, with nothing held of the character, the witness
  said after the barricade "I haven't seen much like your kind around here lately, let alone during any mess." and after the cover
  "I haven't seen you before today." An act writes no first hand row for those it is done to or before: `acted` in
  data/rules/reactions.yaml has no `memory` entry (engine/reactions.py), and a ruling's own rows were then the told rows of a changed
  belief and of a warning (engine/act.py _person; engine/situation_parts.py keep_changes; since f832 a changed belief is kept as
  the person's own first hand row). This is the change the owner did not take
  on 2026-11-23 (GOALS.md: "Not taken: witnesses remembering an act first hand from its applied effects"); the run is put to the
  owner as evidence for it, and on this script R6 has nothing to attribute until the witness holds rows.
  (ii) The run reproduced the two misreads the corpus already records from the 2026-11-23 playtest (data/replay/interp_cases.yaml):
  the script's two approach lines marked as force, and the pull into cover read as a talk.
  (iii) The witness's journal note came back as several sentences in both replies read. llm/contracts.py _clean_note drops a note
  holding "I", "my" or a bracket, so the cover's note (the model's remarks to itself) was dropped and the journal kept nothing of
  it; the barricade's passes that check ("My apologies" is not matched, the check minding case), so its first 240 characters, the
  request's example person among them, are what the journal would keep (scenes/world.py, where the reply is committed). Nothing
  checks the "one plain sentence, under 28 words" the request asks for. Put to the owner, not fixed here.
- Run: `python tools/approaches.py --stub --out DIR` (or `--live`, `--live --attach`); it writes results.jsonl, summary.md, meta.json,
  key.json and pack/pack_1.md under DIR with its scratch saves and logs (and the started server's under DIR/server). After a hand
  reading: `--score DIR --reads r1.txt r2.txt` (a file a reader; one line a sentence: card, sentence, mark).

**R6, known and left (f827).** What the trial does not do, recorded so that none is found twice:
- The key, data/rules/memory.yaml `recall.attributed`, ships off, and with it off every request is byte for byte as before. The test
  pins the three request paths against the parent's own memories(), and today's social_circle() against the parent's, both kept in
  the test word for word; the requests themselves were set beside those the parent made only once, by hand, before the build; and
  the three goldens replay every input with the change in the tree. With the
  key on, each remembered line reads `  - <when> (<lead>): <words>`: the lead before the words, the words untouched, so R5's
  matching of shown lines to rows holds.
- The ways are read from the row alone and the character in front of them (engine/memory.py held): first hand (a first hand kind, or
  knows and revision while their certainty is the first hand kinds' and the row is kept from themselves); told them by the one in
  front of them, by another person they can name, or by one they cannot; heard said (a heard row whose source is a person, never told
  to them) by the one in front of them, by another they can name, or by one they cannot; heard said by someone unnamed when the row
  is kept from the engine's mark for words overheard (source `heard`, engine/memory.py OVERHEARD: a clue overheard on the road); and
  with no person kept, hearsay apart from the rest. The leads are in data (`recall.leads`); the owner approved the first hand
  lead's new words on 2026-11-24 (f829) and has not said they read the other eight. No pair is run until the owner has read them,
  the gate below is met and the owner has confirmed R6's keep bar.
- Names: a character by the name the holder knows them by (their view's knows_as), never a name only heard of; a townsperson only when
  they are among the people the holder knows by name (npc/life.py circle_names, the rule PEOPLE YOU KNOW is listed by). A name that
  would break the line (a colon, a bracket: knows_as is words the model wrote) is not given, and the row reads as from someone. A
  character the holder keeps no view of (one dropped past the cap of characters a view holds) is read as no person kept, and the line
  says only that they were told, or for a heard row that it went round.
- **A gate on measuring the pair.** Two kinds of row are led falsely because their writer records them falsely, and no wording of a
  lead fixes them. (a) A clue held from evidence at `they say` or `hearsay` certainty is kept from the holder themselves
  (engine/situation_parts.py, about line 390, through engine/matters.py hold's default source), so it reads "(you know this first
  hand): Rumour has it...". (b) A ruling's belief rows (engine/act.py, about line 940; engine/situation_parts.py, about line
  1257) were kept as told by the actor whether or not anything was said, so a person a deed alone had moved to believe read "(they
  told you this themselves)". (The examples first written here, a pull to cover or a barricade, were a guess: in f829's one live
  run neither approach's ruling wrote a belief row, and the pull to cover changed only her willingness.) The pair's scoring key is
  built from kind and source, so it would score a reply that follows a false lead as right (F for a, A for b). The pair is not
  measured until the two writers are fixed, each as its own feature, or those rows are left out
  of R6's counts by name. The owner's call, 2026-11-24: the two writers are fixed first, each as its own feature (f831, the
  clue's, and f832, the ruling's belief rows; both built). With them this gate is met. The pair still waits on the other two:
  the owner reading the other eight leads, and the owner confirming R6's keep bar.
- **(a) is fixed by f831.** engine/matters.py hold(), given no source, keeps the row from the holder themselves only when the clue
  has no certainty or one a first hand memory carries (today: sure), else with the engine's mark for words overheard, so a clue
  held at `they say` or `hearsay` reads "(you heard someone say this)" with the key on. Left, and known: a clue at `they say`
  ("I was told of...") reads as overheard, not as told, since no person is kept for it; rows already in a save keep the holder
  as their source (hold() writes once; storage/migrations.py is where a mend would go, and none is built: the owner's call); and
  the part the engine makes for a thread's own clue (engine/situation_parts.py, where a clue with no certainty becomes a part at
  `they say`) disagrees with that clue's row, which stays the holder's own, as before f831. The counting tool's key names such a
  row's source "overheard, from no one kept".
- **(b) is fixed by f832.** One writer for both sites (engine/situation_parts.py keep_belief) keeps a ruled change of belief as the
  person's own experience (kind experienced, from themselves, about the acting character by id), so with the key on it reads
  "(you know this first hand)". The owner's answers, 2026-11-24: that kind, not a claim; two lines of the pool that said speech
  happened reworded ("I believe {name} now", "{name} has the right of it, I think"); and the character written as the slot, read
  "the stranger" until the person knows a name, in these rows and in the warning's ("... warned me about the stranger"). This
  reverses f547's "kept as a claim (a told memory)": the row never held what is believed, which stays in the part's own record.
  The counting tool's "written by a ruling" class now holds only a warning, which is told by the one who warned, so the count of
  the character's claims written by a ruling is always 0; a belief row shows among the turn's memory rows. Left, and known: rows
  already in a save stay told, with a name (no mend built: the owner's call); the store counts a row up on a person's row of the
  same kind and about whoever it is about (storage/campaign.py _keep_row), and an act's belief row is about `act:<the person>`,
  so a second character moving the same person, or the same character moving them to doubt after belief, counts up on the first
  row and keeps the first's subject and words, as the told rows did before f832 (pinned in belief_row_832_test as the store's
  fault; a fix is its own feature, put to the owner); the doubts pool's "I doubt what I was told, after {name}" keeps "told", of
  what they had heard before; and other writers still store a character's real name whoever reads it, among them engine/events.py
  situation_name(), finish() and after_deed() into the town's memory and holders' heard rows, a found clue's finder
  (keep_changes; engine/matters.py _find_lying) and the news of an ally's death (engine/events.py fallen_allies); after_deed,
  _find_lying and fallen_allies take that name from the one player, not from a character's id.
- Mild, and left: the guild's word (a notice) reads as talk going round; a warning from someone outside the holder's circle reads
  "someone told you this" while its words give the warner's name.
- On the whole reply's path a person's every row is shown, rows about other characters included (npc/prompts.py _knowledge calls
  memories() with no keep, as before f827). With the key on, a row character A told of themselves reads "someone told you this", or
  A's name, while B is in front of the holder: a multiplayer concern older than R6, which the lead makes read more surely.
- The nine leads are fixed phrases in every request with the key on, and may be echoed in speech the player sees. To watch in the
  owner's reading and in the live pair.
- With the key on, every remembered line of the three paths carries a lead: the whole reply's (every row but their own life's), the
  reading's rows of the character, and the words' rows of the character and of their own days. Their own life is never among those
  rows: it is given apart, with who they are (scenes/world.py), and the key does not touch it, since all of it is their own.
- Not covered: a hire's recall (engine/party.py pick_memories) and Maren's log keep their own lines; a name heard of before meeting
  (the view's heard_of, npc/life.py note_mentions) is the character's view of a person, not a remembered row, and is not touched.
- The counting tool's table of arms gains `attributed`. The switch lives in engine/memory.py (override), fenced to the one key it
  names (SETTABLE: `recall.attributed`); the tool sets it for that arm's recall alone, on that arm's copy; main() passes each arm's
  keys, run() given none switches nothing as f826's did, and pinned() puts the keys back on every way out. The command, like run(),
  runs the control alone unless `--arms` names more: `--arms control,attributed` runs the pair.
- Nothing is measured: on the stub every reply is the same sentence. The pair runs live on the owner's card, the session after R5.

**R7, counted and not built (f829).** The owner asked on 2026-11-24 whether the reader could say what a line means and whether it
is speech, and approved a row: the reader's `speech` as the only source of what was said (scenes/markup.py spoken would no longer
fall back to the typed line), the count first, then the build. The count said not to build it, and the owner took that recommendation (2026-11-24).
- The count: the real model (gemma4-12b-bb722270, llama.cpp b11963, the owner's card, class minimum, 2 slots of 16384), the corpus
  data/replay/interp_cases.yaml at 39b2355 (267 cases), one read a line through tools/interp_eval.py's bench, the bars written before
  each run. Three prompts: today's; A, the `speech:` line reworded (described speaking becomes the words; a deed is never talk); B,
  today's wording with a field `aloud` (words, described or nothing) before `speech`. The variants ran from a scratch export; no
  file of the repo changed.

  | | today | A: reworded | B: the aloud field |
  |---|---|---|---|
  | wrong by the corpus, of 267 | 47 | 48 | 47 |
  | the model gave no reading | 1 | 0 | 1 |
  | talk steps read, and run | 135, 78 | 127, 82 | 116, 75 |
  | a talk read with its speech empty | 1 | 5 | 23 |
  | a talk ran where the corpus expects none | 19 | 22 | 16 |
  | 22 reported lines (2 of them really deeds): real words written | 6 | 18 | not tallied |
  | the same lines: the narration copied as the speech | 13 | 2 | not tallied |
  | nine pure deeds: a talk read with words in its speech | 6 | 5 | 0 |
  | 61 real talks marked `aloud: nothing` | | | 40 |

- What it showed. The fallback almost never fires: the reader fills `speech` (empty on 1 talk step of 135), so dropping it changes
  one talk step in 135 under today's prompt, on one read. The reader fills it with the player's narration: on reported speech ("I ask the guard who he serves" as the words said)
  and on deeds done to a person ("I shove the guard out of my way." ran as a forced talk with that sentence as its speech). A fixes
  reported speech and invents words for deeds; B's mark is wrong on 40 of 61 real talks. Under every prompt the root is the
  reader's `kind`: a deed done to a person comes back as a talk, and neither wording moved it on nine lines, one read each.
- A hole in R3 that the count found (f824). spoken() returns the reader's `speech` first when it is not empty, so a forced deed the
  reader narrates into `speech` is answered as words said after the deed, and R4's guard (f825) does not fire for it; f824's tests
  gave deeds an empty speech, as the stand-in does. And a pure deed read as a plain talk ("I kneel beside Raerei and bind her
  wound.") is never ruled by the act: it becomes a conversation. Neither is fixed here; R3 shipped switched on, so both are put to the owner
  with this commit and belong at R3's gate (its controls are counted at session 1).
- The force mark was wrong on 6 lines the corpus marks as no force, under today's prompt (R3's bar counts assaults recorded, which
  also need an effect).
- The next step, not approved to build: more deed lines in the reading corpus (rows 3a and 3b), the owner reading each first, so the
  reader's `kind` on a deed done to a person is counted on more than nine lines before any change to it is tried. B's field with "a
  talk with no words is ruled as a deed" is a lead, not evidence.

**Changes to the order as proposed, and why.**
- **Step 2 gains 2c.** Without it Ground lists places the player cannot ask to go.
- **4i, 4a, 4b, 4c and steps 3a to 3e need no card,** so they can be built while the session waits. Nothing is switched on
  before the baseline.
- **The outcome work (4b to 4d) comes before the reader (4f, 4g).** It needs neither the reader nor a new framework, it meets
  the blind plays' worst problem, and doc 40 already made it independent of the reader's switch.
- **After the cold review, the quote (4h) comes before the reader too,** on today's reading, and the reader's slice is last.
  Nothing in the hour then depends on the least certain piece of the plan. This moves 4h ahead of 4f inside the owner's
  phase 3 (confirmed 2026-11-23).
- **1c and 3e are new,** 2f and (if the sale's operation changes) 4i move to `complex-builder`, and 3c is split: its counts
  stay tools work and its one stamp inside the turn is 3e.
- **The scene's things are their own step, 5,** which the proposed order did not place. I recommend the owner play once after
  step 4 before step 5 is approved to build (question 7).
- **Two re-records of speech requests** (1b, then 4h) where doc 41 asked for one. Holding 1b back to save one is not worth
  what it saves on every reply in between.

## What this supersedes

**Doc 35 (the draft), whole.**
- Its freeze becomes decision 1, narrower: one route, tuning allowed, no new checklist item.
- Its first-hour measures (deaths before level 3 and the rest) are replaced by the four counts of decision 1 and the owner's
  judgment. Its own warning stands: a band on deaths is met most cheaply by a toothless first area.
- Its tuning lane is taken for step 6 only, as "one feature per settled change".
- Not taken, each the owner's to revive (question 12): the new text for pillars 6 and 7, checklist item 9, the changes to the
  reviewer and the feature skill, the weekly play notes and its "now" list of open problems, the review every ten features.
- "An AI's play never closes a problem a person found" is kept in decision 1's form: the AI counts, the owner judges.

**Doc 37.**
- Its question 3 and GOALS.md's row ("sent back once, then the second answer stands") no longer hold for trades, items, kills
  and refusals (decision 2, 4b). They hold for every other check.
- f798 is not built as planned. What a person buys in their prompt, and the check on what they offer, are built inside 4h
  against quotes.
- f800: its first part was already doc 40 step 3's, now 4c; its lost second part (a dropped change not told) is 4c's; barring
  fitted to the ways stays a small fix outside the hour.
- f801 is a candidate of step 6.
- Its end check, the same blind hour played again, is step 6's.

**Doc 39.**
- Its order (the framework for every kind, then people, trade, movement, things, the world's acts, fights) is changed for the
  hour: the framework for the slice's kinds only, then trade and the attack's target. The other groups wait.
- Its people group is no longer first.
- Its candidates come from `targets.targets_for`, as extended by 4a.
- The trade kinds its slots describe (asks a price, accepts) are added to the catalog by 4h, ahead of the slice, and the
  slice types them.
- 2c builds the first slot of its fights group ahead of the group, in today's contract.
- Its step 0 is step 3 here. Its bar for keeping a step is unchanged. Its dungeon master arm is untouched and still waits.

**Doc 40.**
- Step 1 is 4b, with one change: what stands after the send-back is set per check, and for the four protected kinds it is the
  engine's result, not the second answer.
- Step 3 is 4c, whole, with one change: a fight's falls, flights and yieldings become rows from the fight's own facts and not
  from the bus, whose kill carries no fighter and comes at victory. Step 4's item and foe checks are 4d; its other checks (the
  opening's foe, hour and sky, town talk where there is no town) wait.
- "The round's checks are built after Part B" is changed for one check: a kill told in a round's passage is checked now,
  against the round's facts (2a). The rest of the round's checks still wait for Part B.
- Step 6 becomes step 5 here, for every kind of thing, at first use.
- Step 2 (the prompt said back) and step 5 (the briefs to data) wait outside the hour.
- Its two statements on `contradicts_nothing` are settled: retired with the coin and item checks, in 4d.

**Also touched, so nothing is planned twice.**
- **Doc 41:** its order G0 to G10 is replaced for now by this plan; its decisions table loses "doc 35's freeze" (decision 1)
  and A6 (recorded); its finding that combat has no plan still stands (question 10).
- **Doc 33:** GATE-2 covered by 1a; CONTRACTS-1 covered in its first part by 1b and open in the rest. Its features that build
  what doc 40 builds (TASK_FAILURE-1, -3, -6, -7, GATE-8, GATE-24) stay unapproved and are struck or re-keyed before any is.
- **Doc 05:** section 5.3 is dropped; section 5.5's resolver is not built as a thing of its own: step 5 is `targets.targets_for`
  and the act's ruling taken one step further, fed by offered codes, not words.
- **The rebuild plan's Stage 5 is not superseded by this plan.** The first draft changed two of its rules here: "prose that
  contradicts the engine is a hard failure" to `result_stands` for the four protected kinds and a count for the rest, and
  "registered before shown" to registered at first use. The first follows from decision 2. The second is a change of timing
  to the owner's own plan that the hour does not need decided: step 5 runs as a bounded trial behind its key, and whether
  Stage 5 changes is held for a decision of its own once the trial's count is in (question 7).
- **f394:** `adopt_from_passage` is kept or removed by 5a's key, not left beside it.
- **RELOAD-12** is closed by 5p.

## Built once

| The thing | Its one home | What reads it, and what it retires |
|---|---|---|
| What an act can name | `targets.targets_for`, which exists, given a creature and the mount (4a) | The handlers' searches, the reader's candidates, step 5, the attack's target. No handler keeps its own search and no new resolver is written. |
| What the narrator is told is here | `truth.scene_of`, which exists | Held in step with the list above by a test. |
| A round's outcomes | 2a's writer | The terminal's log, the window's recap, the kill check on the round's passage, a fight's rows of the turn, Part B's changes later. |
| A fall, a leaving | The fact written in `fall_step` and in `leave` | The recap, the check and the row. The deeds published at victory stay deeds, held in step by a test. |
| A move's legality and cost; a wind-up's miss | 2c's two functions, drawn from today's code | The round, the check on the round's intent, the zones offered to the reading, Ground. |
| The rounds fought | The engine's count (2b) | The pane and the window, which do no sum. |
| The checks on a passage | 4b's one pass | Every check that sends back, each with its policy in data, the rewrite's answer too. The three separate flags and `contradicts_nothing` go. |
| A sale settling | 4i's one function | A deal stated outright and an accepted quote, on either reader. `on_sell`'s fallback buyer goes. |
| A price agreed | 4h's quote, in the obligations store | Replaces `haggle_factor`, f798's check, and with the reader on, `only_asks`, `give_for_coin` and SELLING for trade lines. |
| A thing made real from prose | One key: f394's adoption or step 5's first use | Never both. The loser is removed with the key. |
| When the player first learns the result | 3e's stamp in release() | The runner and tools/latency.py. `first_word` stays the first prose. |
| The ground's words | f571's, in battlefields.yaml | The narrator's block as now, Ground's labels, the terrain check's vocabulary. |
| A zone as a choice | 2c, in the fight's contract | Doc 39's fights group inherits it. |
| The result lines | The handlers' own lines, as printed today | Decision 2 adds no second set. New lines are only for rows that have none. |
| The runs | tools/nightrun.py and tools/live_gate.py, extended | No second runner. The counts join tools/latency.py's tables. |

## How the AI runs are set up

**Two kinds of run, for two jobs.**
- **Scripted, paired, repeatable:** typed lines played through the real turn on the real model, the same build with a switch
  off and then on. These count. They are what "repeatable AI runs" means.
- **Blind, free:** an AI player given only the page, as on 2026-11-22. Not repeatable, and a hint, not a verdict. Played at
  the start (already done) and at the end.

**The scripted run.**
- **Segments, each from its own start.** A script that changes what a trade or a fight does parts from its other arm within a
  few lines, and the gate's script already holds its course at one seed only. So the hour is five or six short segments (the
  fields and Maren; the guild and the inn; the market, with an inquiry, a bargain, an acceptance and a sale to a named
  buyer; the Greywood's first fight, with a move to a zone, a guard, a wind-up; a creative act outside a fight; a second
  contract with a hire). The first starts from the seed at level 1. Each later one starts from a kept save copied to scratch
  (data/replay keeps saves this way already), so a pair begins from the same state and asks with the same seeds.
- **Each line carries what it should be read as** (kinds, who, what, how many), as a corpus case does. A misread is a line
  whose plan differed. That is the misread count, and it needs no judge.
- **Clean pairs:** off, on, off, on, nothing else running on the machine; more pairs come from other classes that hold the
  course, not from repeats, because the sampler is seeded and a repeat says nearly the same words. Timing between two clean
  runs of the same words varies by about a quarter, so one pair settles no time question.
- **The lines are the owner's to read first.** They are a player's lines and must not read as written by a machine. The gate's
  own script (data/replay/gate_script.yaml) still waits for that reading and is still untracked.

**What is counted.**
- **Misreads:** by kind, from the lines' expected readings; and the corpus's live pass rate by kind, the reader off and on.
- **Results the prose contradicts, in two columns that are never added together:**
  - *caught:* from the pass's own log, by check, and how each ended (mended by the second answer; the result stood alone; no
    room for a second), the last also as the 3060's estimate (4d). *Changed 2026-11-23, the owner (GOALS.md, f811):* that
    estimate is shown beside and decides nothing;
  - *reached the player:* a reader goes through what the page showed, turn by turn, against that turn's rows and result
    lines, without knowing which arm it is. An AI does this for every turn; the owner or I check a sample by hand, and the
    report gives both and how often they agreed. A count from an AI judge alone is not reported as a result.
  - *caught wrongly:* of the passages sent back or dropped, those the hand sample finds did not contradict anything.
- **Stand-ins:** the lines shown where a passage could not be written, and under decision 2 the turns shown as result alone,
  counted apart (`stand_in` and `result_alone` are two marks).
- **Times, three per turn:** the first result shown (3e's stamp: the engine's line or the pane's state, where the player first
  learns what happened), the first prose (`first_word`, as today) and the turn finished. Medians and 90th percentiles by the
  turn's shape, and beside them, always, the number of turns over the 60 seconds: a percentile can look well while one turn in
  twelve breaks the limit. On the owner's 4070 Ti Super, with the 3060 as an estimate scaled from the owner's card through
  data/tools/cards.yaml (tools/card_profile.py's --measured-on), named as an estimate. *Changed 2026-11-23, the owner (GOALS.md,
  f811):* the 3060's times decide nothing until the owner says the game is fun; data/measured/card_profile.yaml now holds the
  owner's card.
- **Rejected pairs:** how many, and where each left the route (see "Measured changes").

**What the runs cannot say.** Whether the hour is fun, whether a refusal felt fair, whether the Ground section is read or
skipped. Those are the owner's hour.

## What I think, plainly

- **The first draft was wrong in places a build would have found late.** It called "the result first" today's order; it hung
  the kill's record, check and row on an event that has no fighter and comes at victory; it proposed a function for what the
  scene holds where two exist; it worded the wind-up's miss from a rule the code does not have. Codex found these cold and
  the code agrees with Codex. The plan is better for it, and it is a reason to have each feature's brief checked against the
  code again when it is written, not trusted from this page.
- **This is a large plan for one hour, and the review made it larger.** About thirty features now, most of them for
  `complex-builder`, with three sessions on the owner's card and nine keep decisions. Decision 2 alone grew from "pin today's
  order" to a guard on every protected handler, a row and a line for every refusal, a new ending, and checks in two ranks. If
  the plan has to be cut, the cut is still the reader slice (4f, 4g) and step 5: the outcome work, the quote and Ground remove
  the three things that made the blind players stop trusting the page, and after this revision none of them depends on the
  reader at all.
- **The reader slice is the least certain piece.** Nothing of it exists, today's reading is right 86% of the time on the
  corpus, and the approach review said plainly it could not promise a model reads better. Two harms do not prove a framework.
  It is in the plan because the owner decided the reader regardless; it should be kept or dropped by its measure alone, and
  the plan is built so nothing else falls with it.
- **Decision 2 is only as good as the checks' aim.** They read prose with no model. "He goes down" may be a stumble. Under the
  old rule a wrong catch cost one retry; under the new one, a wrong catch whose retry also fails takes a good passage off the
  page and leaves a bare line. That is why 4d counts before it cuts, and why only the exact checks (a sum, a count, a named
  creature, a named item) may cut at all. **What that leaves uncaught:** a sale told as a purchase, the wrong person paid,
  goods left on the ground told as pocketed. Those are counted, and may never be good enough to cut on. Decision 2 as built
  will hold the numbers and the names, not every sentence.
- **Every key is a path kept alive until its decision.** Nine keys is nine places for a switched-off path to linger, which is
  the fault doc 41 found. The rule that a key dies with its decision only works if the decisions are made; a session that ends
  without them leaves the plan worse than no keys would.
- **On the minimum card the retry will often not fit.** A second passage inside the 60 seconds is likely on the owner's card and
  unlikely on a 3060. There, most caught contradictions will end as the result alone. That is honest, and it is also a turn with
  no prose. It should be seen in numbers before the rule is called good (question 2). *Changed 2026-11-23, the owner (GOALS.md,
  f811):* until the owner says the game is fun, the numbers the rule is judged by are the owner's card's; the 3060's are shown
  beside them and decide nothing, so this cost is seen and not yet paid.
- **The hour's fights will be readable, not yet inventive.** Ground rewards position: a zone, a guard, a wind-up stepped out
  of. A song, sand in the eyes or a lit torch still become one of eight effects, whatever the creature. By the owner's own
  definition that is the part of fun this plan does not reach, and it waits on a combat plan nobody has written.
- **What a new player feels first is last in the order.** The lethal first fight, the rescue that repeats, the troll watched
  from behind a tree: all tuning, all step 6. The order is right for building, since tuning on top of prose that lies would be
  tuning blind, but the owner's own hour at step 3 is there so these are seen early.
- **An AI is still judging an AI's prose.** The plan narrows where that matters (misreads and times need no judge; the
  reached-the-player count is checked by hand in a sample), and it does not remove it.

## Questions only the owner can answer

**Answered by the owner on 2026-11-23, in full under "Approved":** 1, 2, 3, 6 and 7 as recommended; 4 (buying at a listed price
in one line, selling always quotes first, the quote's line saying so plainly); 11 (three for the hour, fifteen still the aim);
16 (the decide path removed inside the hour once 1b is kept); 17 (accepted, with the keep bar written before each key is
measured). Earlier: 10, and 13 in part. **Still open:** 5, the last line of 7, 8, 9, the rest of 10, 12, the dates of 13, 14
and 15. The questions are left below as they were asked.

Before anything is built. For the five blocking questions (1, 2, 3, 6 and 7) Codex's suggested answer is given beside mine. Both
are recommendations; neither is an answer.

1. **The reader slice.** No switch or framework exists, so the slice builds the smallest one (4f) for trade and the attack's
   target only, kept by doc 39's bar. Approve it in that form, or leave the reader out of the hour?
   - *Codex:* off the critical path.
   - *Mine, changed to agree:* approve it as the last thing built in step 4, an experiment nothing else waits on. The plan is
     now ordered that way whichever you answer, so "leave it out" costs nothing but 4f and 4g.
2. **What the player sees when a protected passage fails twice.** The engine's lines alone and no passage (as proposed), or
   the passage with the contradicting sentences cut?
   - *Codex:* the engine's result alone, with the share of result-only turns you will accept set after the 3060 estimate.
   - *Mine, the same:* the lines alone; cutting sentences leaves prose that reads broken. Name the acceptable share when 4d's
     count gives it for each card, before the rule goes on. I would add: name it for the 3060, since that is the card where it
     will hurt.
3. **Does bargaining move the price in the hour?**
   - *Codex:* yes, with the buying tiers that exist and an explicit table for selling; one counter per character, trader, item
     and game day, kept across a load.
   - *Mine, changed to agree:* yes. The first draft said "the mirror of it for selling" and "per item, person and day"; an
     explicit table and a key that names the character and survives a load are both better, and 4h is written that way. The
     selling numbers are yours to set.
4. **How far a deal stated outright reaches.** It goes through the same settlement as a quote, at the listed price, when who,
   what and how many are plain. Three choices: (a) buying and selling both commit in one line; (b) buying at a listed price
   commits in one line and **selling always quotes first**; (c) every trade is a quote and then an acceptance. Recommended,
   changed after the review: (b). A wrong purchase of "two ales" is cheap and a listed price exists; no listed price exists for
   what the player sells, and both of the blind plays' wrong deals were sales. (c) is the only one that makes a misread
   question harmless everywhere, at the cost of doubling ordinary shopping.
5. **Flanking.** There is no positional rule. Show what exists, only where it bears on this character (recommended), or do you
   want a positional rule, which is a new mechanic with its own approval and belongs with the combat plan?
6. **A move that names its zone (2c).** It is a new choice in a fight, priced by rules that exist.
   - *Codex:* yes, with one rule for a move's legality and cost, and a live comparison.
   - *Mine, the same:* yes; Ground is a facade without it. 2c now draws that one rule out first and ships the choice behind a
     key, compared live in session 1. That comparison needs fight lines in the corpus and the tool taught to send a fight's
     reading on (3a, 3b), neither of which exists today.
7. **The scene's things.** In the hour as step 5, at first use, with nothing extracted when a passage is written, on today's
   stores and caps?
   - *Codex:* decide after your play that follows step 4; first-use registration as a bounded trial; the change to Stage 5's
     timing held for a decision of its own.
   - *Mine, changed to agree:* the same. The first draft asked you to confirm the change to Stage 5 now. It does not need
     deciding now, and the trial's count is the thing to decide it on. What I need before step 4 ends is only this: may 5p
     (the saved count and the passage's place) be built regardless? Both are faults today whether step 5 happens or not.
8. **The road to the Greywood is empty by rule** (a 30 minute walk; events need 3 hours). Leave it, or tune the starter leg so
   something can be met on it? Recommended: decide after your first hour.
9. **The route's edges.** A rank F board sent a level 2 to a griffon in the foothills and a dungeon twelve hours off. For the
   hour, should the first contracts offered stay on the route? Recommended: yes, as tuning in step 6.
10. ~~**Combat's plan** (doc 28 Part B as doc 39's fights group): written while step 3 waits for the card?~~ **Answered
    2026-11-23:** "I'd do that". It is 3d, and the creative test is judged outside fights until it is built ("The hour's
    test"). **Still open:** whether building it is inside the hour or the milestone after. Recommended: decide when the plan
    is read, with its size in front of you.
11. **The step cap. This one needs your word, not my recommendation, before 4f.** The code caps a line at three steps;
    GOALS.md records your decision as fifteen ("15 works for now", review Q31). Moving the literal to data at three keeps the
    code as it is and builds the reader's grammar on a number your recorded decision contradicts. Fifteen deeds in one turn
    cannot fit 60 seconds on a 3060. Either say "three for the hour, fifteen still the aim" and I record it in GOALS.md's
    row, or name the number. Recommended: the first.
12. **Doc 35's other parts.** Do you want your two sentences on fun at the head of GOALS.md's pillar 6 now (recommended: yes,
    they are the milestone's test and are yours), and checklist item 9, the play notes and the step-back review dropped
    (recommended) or kept for later? And is the untracked draft deleted or kept with a line saying doc 42 replaced it?
13. **The card sessions.** ~~Whether doc 41's other owed measures ride along with the first.~~ **Answered 2026-11-23, by the
    timeline:** the two prose baselines are in session 1; B3 off against on and the gate's floors are not, and wait outside
    the hour. **Still open:** the dates, and the three notes under the timeline.

To read before each ships (none blocks approval):

14. **Lines.** The hour's script; the gate's script that still waits; Ground's labels, the wind-up's line among them; the
    result lines as a set (those that exist, and the new ones for rows and refusals that have none); the stand-ins for 4c's
    new rows; the quote's lines.
15. **The judge.** An AI reader blind to the arm, with a hand-checked sample reported beside it: enough, or do you want to
    read the sample yourself each time?

Added after the cold review, and both are answered before anything is built:

16. **The decide path's removal (1c).** Decided closed on 2026-11-22 and scheduled nowhere until this revision. In the hour,
    after 1b is kept (recommended: 4h re-records the speech requests next and should not carry a dead path), or deferred by
    name to after the hour?
17. **The additions to your timeline.** The italics in the phases table, the order inside phase 3 (4h before 4f and 4g), and
    the rule that every measured change ships behind a key that dies with its decision. Confirm, or strike what you do not
    want.

## Changes after the cold review

Codex read the first draft cold on 2026-11-23 and advised revising it before the build is approved. It ran no suite and no
live model; I read each finding against the code. All six high findings stood.

| Codex's finding | What the code says | What changed here |
|---|---|---|
| High 1. 4d can pass the wrong price or count | Confirmed. The coin check returns clean once any coin moved (engine/purse.py:88). | 4d's checks hold a passage to the step's own rows: sums, counts, named creatures and items exactly; direction, party and where the goods went counted only. |
| High 2. 4d changes the release order and the fallback, and called it today's | Confirmed. A result leads only where its handler prints before asking for the passage (scenes/world.py:1502); one refusal is prose alone (scenes/shop_actions.py:176); the only other ending is the stand-in (world.py:1585). | Three things built and guarded first: a row and a line for every protected step, the line ahead of the passage, and `result_alone` as its own ending. The rewrite's answer goes through the pass. Five tests named. |
| High 3. 4h's two-line fallback can settle the wrong deal | Confirmed: `inventory.take` takes "up to" a count; `lapse` has no rule a quote could use; a line can be taken whole before it is read. | 4h is one design on today's reading: how an acceptance names one quote, one settlement with 4i's rule inside it, what ends a quote, the counter saved, a load in the middle, a condition never committing. |
| High 4. 2a and 4c cannot share the kill event | Confirmed. CreatureKilled is published at victory with no fighter and no round (scenes/guild_actions.py:497, engine/domain_events.py:224). | The fact is written in `fall_step` and `leave`; the recap, the check and the row read it; the victory deeds stay deeds, held in step by a test. |
| High 5. 4a and 5 risk a second scene resolver | Confirmed. `targets.targets_for` and `truth.scene_of` exist. | 4a extends `targets_for`; step 5 is that path one step further; f394's adoption and first use share one key; RELOAD-12 and the passage's place are mended first (5p). |
| High 6. The timeline does not hold activation until measurement | Confirmed against my own table: 1b and 2c changed the model's requests before the baseline, and several changes had no control. | "Measured changes": a key, a control and a recorded decision for each; pairs that miss their start or route thrown out; the instruments fixed first (3b, 3c, 3e). |
| Medium. One movement rule; 2b at the engine's edge | Confirmed. The wind-up's miss is not "out of the zone" (engine/combat.py:3303); `finish_round` adds a round after setting the fight over. | 2c draws out the two rules first and Ground reads them; 2b is the engine's count. The mock's line is corrected. |
| Medium. 2f and 3c mis-assigned; A6 unscheduled; the cap of three undecided | Confirmed. | 2f to `complex-builder`; 3c split, its stamp in the turn is 3e; 1c added or deferred by name (question 16); the cap needs the owner's word (question 11). |
| Low. The road, refused statuses, object tags, the contracts' lines | Confirmed, each. | Corrected under "What the code does today". |

**Where I did not simply follow the review.**
- Codex's answers to the five blocking questions are set beside mine, not written in as decisions. I now agree with all five.
- "Selling always quotes first" (question 4) is mine, from the same finding. It is a choice between speed and safety and is
  the owner's.
- Keys for every measured change answer high 6, and they have a cost the review did not weigh: nine switched-off paths until
  nine decisions are made ("What I think, plainly").
