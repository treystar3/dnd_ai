# 45. Multiplayer, revised against the code of 2026-11-24

Status: a revision of doc 17 (docs/design/17_multiplayer_survey_and_plan.md), written 2026-11-24 against commit 39b2355 (branch
`play/faults`; the highest feature built at that commit is f828) and reviewed three times that day (section 10). **Committed on
2026-11-24 at the owner's word, as a planning document. Its eleven questions (section 8) are not answered.** Until question 1 is,
doc 17's order is still the plan's. Until question 3 is, the eight rules of section 2 are a proposal, and what binds a build
is what bound it before: CLAUDE.md's line on the character id, checklist item 8 and the fences. It builds nothing. It adds
nothing to the scope or the phases of doc 42 (docs/design/42_the_playable_hour.md): section 2 gives rules for work doc 42
already plans, and nothing in section 7 starts before doc 42's gates.

**Why a new doc and not an edit of doc 17.** Its structure does not hold for this, for four reasons.

- It is the approved record of 2026-11-12, written against a named commit, with the owner's nineteen answers in its section 6.
  GOALS.md's row cites it by path. Docs 06 and 20 and the roadmap cite its sections and milestones, and docs 32 and 33 cite it
  by line number (lines 70, 107, 114, 130, 222 to 232 and 228). Rewritten in place, those citations would point at different
  words.
- 31 of the 66 rows in its seven survey tables no longer describe the code (4.2), and it cites the code by the line numbers of
  a commit that is 279 commits old.
- It has no place for what this revision is mostly made of: what is built, what it got wrong, and rules for features that are not
  multiplayer features.
- The house way is a new doc that replaces an older one in part: doc 17 did that to doc 08, and doc 20 to docs 13 and 17.

**What stands and what is replaced.** The owner's decisions stand as GOALS.md holds them (the rows of 2026-11-03, 2026-11-05,
2026-11-10, 2026-11-12, 2026-11-14, 2026-11-19 and 2026-11-23). Doc 17's sections 3, 4 and 6 stand except where section 5 here
says otherwise. Its sections 1 (the short answer) and 2 (the survey) are replaced by sections 1 and 4 here. Its section 5 (the
order of work) stays the plan's order until the owner answers question 1, and 7.2 brings it up to date. Its section 7 is
history and is left. Where this doc meets one of the owner's decisions and finds trouble, it asks (section 8). It decides none
of them.

**How to read the evidence.** A file and line with no mark I read myself. One marked *(h)* was read by a read-only helper and not
read again by me. Ten helpers stand behind this: eight surveys (storage; the scene and the turn; process-wide state; the world and
time; the model layer and prompts; the screen and the wire; the history since f605, by diff; the design docs) and two
investigations (the contexts; the fight). A count with a pattern beside it (4.1) is one I ran: the pattern's occurrences in
the Python outside tools/, by `git --no-optional-locks grep -o -P '<pattern>' <commit> -- '*.py' ':(exclude)tools' | wc -l`.
That takes in simlib.py and simbot.py at the root, and a definition as well as its calls. f605 is commit 18bc3a3, which doc 17
was written against; f641 is 99697d7, the end of the groundwork.

**"Today" is 39b2355.** Every count and every line number is as of that commit, except where a line says be9f758. Nine commits
landed between the two while this doc was written and reviewed: f817 to f822, f826, f827 and f830, which built doc 42's rows
2f, 3a, 3b, 3c, 3e, 4i, R5 and R6. Of the files cited here by line they changed engine/actor.py, engine/combat.py,
engine/facts.py, engine/memory.py, engine/owned.py, scenes/world.py, services/fight.py and doc 42, so a line cited in one of
those is read with `git show 39b2355:<path>`. At be9f758 the first table of 4.1 stands but for three counts: `self.acting` is
358, `.player_of(` is 118 and the console's calls are 964. `Registers` has a thirteenth field and engine/owned.py one more
name. What the nine built is set against the rules at the end of 2.2.

## 1. The short answer

Five things, in the order they matter.

1. **The groundwork is built.** The roadmap's phase 3 (doc 17's M0) landed as f628 to f641 on 2026-11-14 and 2026-11-15: the
   turn's and the actor's contexts, the registers, caches and preferences, the whole output seam under one channel, who acted on
   every log row, and the players table and the world's four lists in tables at migration v17 (section 3).
2. **It bought declarations and tested parts, not a second character.** Every name the scene holds, every field of a turn and
   every module-level name the game writes now says whose it is, in engine/actor.py and engine/owned.py, and fences in the suite
   fail when one is added without a home. The suite shows two bare actors kept apart, and two characters in a keyed store. But
   a scene still has one actor; the registers, caches and preferences are one set for the process unless a test makes its own;
   `player_of` refuses every id but the scene's own; and the store reads the first character's row. No test plays two
   characters in one scene (section 3).
3. **"Take a character id" held for records and failed for words.** Over the 279 commits since f605, direct reads of the scene's
   player fell and the id forms rose (4.1). What grew, seen by no fence, is the text: 36 lines that tell the narrator "The
   player ..." (10 at f605), 196 more lines of "you" in the data files, a fight in which every fighter on the player's side
   is "you". Two saved rows were added that hold one scene's view, and two modules were given a callback by the scene (4.3).
4. **Doc 17 was wrong where it matters for size** (section 5). The world's simulation is not by place, so the place clocks rest
   on work the plan never listed. Two towns would not "commit freely" on row versions alone, and a ratchet still lists
   eighteen model tasks as asked inside a transaction, where the plan says none is. The engine's own words for one reader are
   far more than the "about 20 places" it counted. And its order was not looked at again after the owner's decision on parties,
   made later the same day. That last is a judgment, not an error, and it is the owner's to make: question 1.
5. **What doc 42 needs from this today is section 2:** eight rules, each a line in a brief, a case in a test or nothing at all,
   with doc 42's remaining rows set against them. Everything else here waits for doc 42's gates.

Doc 17's three numbers, counted again (the patterns are in 4.1; the third row is *(h)*):

| Doc 17 said | At f605, recounted | At f641 | Today |
|---|---|---|---|
| "About 1,340 uses of the scene's one player (`self.player`, `ws.player`) in 54 files" | 1,148 and 266: 1,414 together | 1,153 and 235 | 1,111 in 36 files, and 230 in 20 |
| "About 900 calls that write to the one screen" | 908 in 54 files | 937 | 963 in 64 files |
| "19 module-level bindings a session owns, and about a dozen more nobody resets" | no table existed | 88 names declared in engine/owned.py | 98: the turn's 15, the actor's 11, the campaign's 12, the process's 53, a call's 7 |

## 2. The rules proposed for every feature from now on

The starting point is the owner's line of 2026-11-23, as doc 42 holds it: "every feature of this plan takes a character id
and never assumes the one player; Ground, the recap, a quote and a counter are each some character's." The history since f605
says that line is needed and is not enough. A function can take an id and still write "you", save a row that holds one
scene's view, or leave its state on a module (4.3). These eight rules are that line made checkable.

Each costs a line in a brief, a case in a test the feature was writing anyway, or nothing. None adds a feature, a store, a
helper or a fence. Where a row of doc 42 already does what a rule asks, 2.2 says "as planned". Where keeping multiplayer cheap
would take new infrastructure, it is not a rule: it is a debt in 2.3 and a question for a gate.

### 2.1 The eight rules

In a line each:

1. The brief says whose each thing is.
2. Take the id, and hand it on.
3. What is saved or recorded says whose it is.
4. What someone knows is kept by character id.
5. No state on a module, and the home declared is the true one.
6. A view is built for a viewer's id.
7. New words add nothing to the debt where a form without a person exists.
8. The second case is a second character.

**1. The brief says whose each thing is.** Every feature's brief names the owner of each thing it stores, counts or shows: a
character, the scene (shared by everyone in it), the turn, a place, a person, a fight, the campaign, the process, or one call.
Those are the homes the code already declares (engine/actor.py: TURN, VIEW, SCENE; engine/owned.py: turn, actor, campaign,
process, call). "The player's" is not an owner. It is a character's, by id.
- *Why:* every fault in 4.3 is an owner nobody named.
- *Held by:* the review alone. Checklist item 8 already has `goals-reviewer` ask the question; the brief now answers it first.

**2. Take the id, and hand it on.** Engine code is handed a character id or a fighter id and asks for the record:
`ws.player_of(actor_id)`, `fighter_of(fight, character_id)`, `purse.move(character, ...)`, `regard.of(npc, who)`,
`targets.targets_for(ws, actor_id)`. It never calls `store.load_player()` to find "the" player, never reads `ws.player` in
engine/, and never reads `combat.player` or a fighter's side to mean the human at this screen. The one exception is the
fight's three word helpers, the switch rule 7 relies on. A fight's sides stay data: the owner's answer 11 is that nothing
built may rule out players fighting each other, so no new code means "the humans" by a side. New code in scenes/ follows the
same rule, as CLAUDE.md has it: it reads `self.player_of(self.acting)`, and where it serves anyone else (the one who fell, the
one addressed, the member named) it uses that one's id from its first line to its last. An id taken is handed on to what is
called. Where new code calls a function written for the one player, the brief says which it does: gives that function the id
too, or leaves it and names it in the commit's note on one player. Handlers already written keep `self.player`, the facade
over the actor's record, until a stage of their own converts them. An id that is given and does not resolve is an error. Only
a missing id may fall back to the one player, and only while there is one.
- *Why:* `threshold(summary, actor_id)` takes the fallen character's id and finds their waking place by it (scenes/world.py:295
  to 331). The passage it queues, `goddess_now`, takes no id: it writes her words to `ws.player` and saves `ws.player` (333 to
  344). engine/reactions.py:240 adds heat to `self.ws.player`, not to the character whose deed it was, though a deed carries
  `by`. And `settle_sale`, built on the day this was written, takes the seller's id and pays through a function that has
  none (2.2).
- *Held by:* actor_632 (`LEFT = {"scenes": 1044, "services": 63}`, the count of `self.player`, may only fall) and
  acting_character_630 (per file: `ws.player` in engine/, `combat.player` in engine/, the string "player" used as an id; each
  may only fall; no function that takes an id reads the scene's player; tools/sim/acting_character_630_test.py:133 to 209).
- *Not held:* services/fight.py takes a round's fighter from its intent's actor, and falls back to the first player fighter
  when the intent names none and also when it names one the fight does not hold (lines 411, 493, 507). Nothing sets that actor
  yet *(h)*, so the id is a form with a silent default behind it. Refusing a named fighter the fight does not hold is owed to
  the fight for several humans (7.4), not to doc 42.

**3. What is saved or recorded says whose it is.** No new saved row, and no new key inside a world row, that silently means
"the player's". What belongs to a character holds the character's id, as `fall_warned`, `act_rulings` and `act_pending` do
*(h)*. A question, an offer or a quote says who it is for and is looked up with that character: `open_ones(store, fam,
who=...)` and `current(store, fam, holder, who=...)`, never `find(store, key)`, which returns the first open match whoever it
is with. A new row of the turn's record carries `of`, the character's id, as `purse.move`'s rows do (engine/purse.py:164). A
fight's row carries the fighter ids its fact already has (`by` and `on`, engine/facts.py:48 to 64). A time kept in a row (an
until, a due, a day) sits beside the place or the person it will be judged at, and the brief says whose clock it is read on,
the place's or the character's. Doc 17's T1 gives the principle: each place has one clock, and a character keeps a clock of
their own "for the time they have lived (billing, healing, needs)". Which of the two a given read means is not ruled for
every case (section 5, item 2), so the brief's answer is a note for that design and not a ruling. Today both are the one
clock. New code reads it through the scene (`self.minutes`) and not from `store.meta.minutes`, as 36 older reads still do
(4.1).
- *Why:* the store built by character already holds, and the rule is to use it as built. An obligation stores the character
  it is with (`owner=who` and `data["with"]`) and its readers filter by `who=` (engine/obligations.py:32 to 67). Only `find`
  ignores the character (70 to 72); today it is asked for a quest's id alone, at four call sites. The next family built there
  is doc 42's quote. Two things since f641 went the other way. f759 put the hire who spoke last into the one `talk` row
  (scenes/world.py:1725 to 1738). And `visitors`, rightly declared the scene's with each row holding its place
  (engine/actor.py:139 to 140), is saved as one row for the campaign: a scene's refresh keeps only the rows at its own
  character's place, and its commit saves what is left (scenes/world.py:618 and 1758 to 1763; storage/campaign.py:576 to
  584). A second scene elsewhere would save the first's visitors away. The turn's rows carry no character except coin's
  *(h)*, so a passage told of three characters' acts could not be told who paid.
- *Held by:* rollback_declared_720 and reopen_declared_751 hold that a name on the scene has a declared home and a declared fate
  at a reload. Nothing holds that a saved key names its character or its place.

**4. What someone knows is kept by character id.** What a character knows, saw, found or was told is a map or a list by character
id on the thing known, as `willing`, `answered_seq`, `trust_from` and `met_by` are *(h)*. Never a new bare flag on a world row,
and never a name where an id belongs. What the world itself acts on stays a fact of the world: `reopen` reads a matter's
`answered` to decide whether the town tries another door (engine/matters.py:525 to 527), so "somebody answered" is the world's
and "who knows of it" is by character. A feature that needs both keeps both.
- *Why:* the owner's rule, in GOALS.md's wording, is that what is learned of a matter is "known to every character in the scene
  when it is learned, and to no one who was elsewhere until told or found". A matter still holds `touched`, `answered` and
  `revealed` as one flag each, and a clue's finder as a string: a person's label, the character's name, or fixed words
  (engine/matters.py:61 to 69, 222 to 223, 431). Those are owed to the work that lets players part. The rule is that no
  feature adds to them.
- *Held by:* nothing.

**5. No state on a module, and the home declared is the true one.** New state goes in the turn's registers, the actor's caches
or the save. If a module-level name cannot be avoided it is declared in engine/owned.py with the scope it really has. A scene
never installs a callback into a module.
- *Why:* since f641 two names were declared "campaign" that hold one scene's view, each a function the scene installs:
  `engine.phantoms._source` (f701) and `engine.purse._moved` (f797), set at scenes/world.py:142 to 145 and declared at
  engine/owned.py:143 to 144. A second scene replaces the first's. `llm.gateway._SEEN` is declared the turn's and lives on the
  module (engine/owned.py:111, llm/gateway.py:78): right while inputs take turns, wrong with two in flight.
- *Held by:* owned_state_633 fails on a module-level name that is written and not declared. It holds that the actor's scope
  is exactly the caches and the preferences and that every register is the turn's (tools/sim/owned_state_633_test.py:219 to
  239). It cannot tell whether a name declared the campaign's is in truth one scene's.

**6. A view is built for a viewer's id.** Whatever builds a pane's or a payload's data takes the viewer's character id, finds
that viewer once, at its top, and uses it for every part. It changes nothing it reads. Ground is the pattern:
`ground.ground(fight, by_id)` and `ground.marks(fight, by_id, foe_id)`.
- *Why:* the fight pane's payload is built from two sources at once. Ground and the marks come from
  `fighter_of(f, self.ws.acting)`. `you`, `moves` and `items` come from the first player fighter and from
  `self.ws.player.character.inventory` (scenes/combat_scene.py:405 to 429). The older half was there before f815 and was not
  f815's to change, but one payload now means two things by "mine". The older half also writes while it reads: to judge a
  move's readiness it lowers that fighter's cooldown, asks, and puts it back (386 to 392). That is safe while one thread
  plays, and only then.
- *Held by:* output_channel_635 holds that output goes through the channel. Nothing holds whose view a payload is.

**7. New words add nothing to the debt where a form without a person exists.** Two habits, both free.
- A new line in a fight goes through `who()`, `whose()` and `vb()` (engine/combat.py:529 to 549), never a literal "you".
- A new result line is drafted verb first with no subject, one of the two forms the game already has ("Paid ... for ...",
  "Gave ... to ...", "Sold ... to ...", "Found: ..." beside "You pay ..." and "You buy ..."). That is a default for the draft
  and not a ruling on wording. Doc 42 has the owner read every new result line before it ships, and the owner may change any.

Everything else about a new line stays as doc 42 and the line pass have it: a stand-in or a told line in the data files that
line_voice_712 reads, a handler's own result line beside its handler, a `say` line where its family keeps them.
- *Why:* the perspective is the largest thing a group changes (section 5, item 6). The owner's rule of 2026-11-03 is that a
  group is told in "shared third person narration" and a player alone is still told as "you". So a "you" line is right for
  one player and is no fault. What a group needs is a second form of it, by name, and the debt is every line that has none.
  The fight's three helpers are the one place where a single later change reaches every line that used them. `ride_step`
  shows what going around them costs: it writes its fact by name (`f"{p.name} {story}"`) and tells the narrator "you" in the
  same breath (engine/combat.py:2951 to 2966). A line with no subject names nobody wrongly. It also does not say who, and in
  a group a reader other than the actor will need that. What lets the words be made again is the row beneath them: a
  result's `of`, a fact's `by` and `on` (rule 3). The form of the draft is a convenience. The id on the row is the
  protection.
- *Held by:* nothing.
- *What it does not do:* it does not stop "you" and "The player" lines being added. A new `say` line may still read "The
  player has ...", as data/rules/purse.yaml:60 to 61 do, and a new refusal may still say "you". Stopping that takes the design
  in 2.3, which is not a rule.

**8. The second case is a second character.** A feature that stores or keys anything by character, or that writes or changes
a function taking a character's id, has a case in its test with another character in it. The two are given different state,
one of them acts, and the case asserts what became of both: the actor's changed and the other's did not. A handler that only
reads `self.acting` is not asked for one. The harness has three ways already, and the feature takes the one that fits:
- `simlib.two_characters(ws)`, for a store keyed by character (regard, obligations, memory). The second's id is "second". Six
  tests use it, among them one call that answers two speakers at once (tools/sim/many_addressees_487_test.py:50 to 67).
- `simlib.stood_beside(ws, "vessa", ...)`, for code that is handed an id: it stands a second record behind `player_of`. Five
  tests use it.
- The lone character under another id, `ws.player.character.id = "vessa"`, where neither fits. Three tests do it.
- *Why:* it catches a literal "player", a key that forgot the id and a read of the first row, the three ways a new saved key
  goes wrong, and an id that is taken and not handed on (2.2). It does not catch two characters playing in one scene (2.3).
- *Held by:* the review. It is in the spirit of checklist item 4 (a case other than the one that found it), which does not by
  its words require it.

**Already rules, unchanged.** Dice come from the bound actor's streams and never from the global `random` (story_dice_639 *(h)*).
A new model call is made before its transaction, through the gateway: prepared_470 fails the suite when its own short session
asks a task inside an operation's transaction that its ratchet does not list (section 5, item 3). A call on a path that
session does not play is held by review. Time is written only by the actor's clock (actor_632 holds the one writer). Output
goes through the channel (output_channel_635). Nothing new is asked here. They are listed because a second player depends on
each.

**What a brief's line looks like**, for doc 42's 4h: "Whose: the quote is a person's offer to one character, read with
`who=` and never by `find`. The counter is that character's, by trader, item and game day; the day is read at the trader's
place for now, a note for the clocks' design and not a ruling. Second case: `simlib.two_characters`, two quotes open from one
trader for one item, one to each character. Asked for the second character, the store gives the second's quote and never the
first's, and when the second's is closed the first's is still open." That case is the store's. Settling a sale for a
character who is not the acting one goes through `finish_sale`, which pays the acting character (2.2), and is not asked of 4h.

### 2.2 Doc 42's remaining rows against the rules

Rows built by 39b2355 are left out. Eight more were built between it and be9f758, and they are read against the rules after
the table. "Nothing" means the row stores, shows and words nothing a second player would change. "As planned" means doc 42's
own text already does what the rule asks, and the cell says where.

| Row | What it builds | Whose it is | What the rules ask of it |
|---|---|---|---|
| 1c | The decide path removed | a speaker's contract | Nothing. |
| 3 | The session: the reading's baseline and the hour's script | a measure | Nothing: one character is what it measures. |
| 4a | `targets_for` gains a creature and the mount | the scene's creatures; a character's mount | As planned: `targets_for(ws, actor_id)` already takes the id (engine/targets.py:65), and the mount is that character's. Rule 8, since it changes a function that takes the id: asked for a second character, the mount offered is theirs. |
| 4b | One fact pass in the gateway | the turn's pass; a run's tally | Rule 5: the counts by reason are a run's tally, so a module-level name for them is declared the process's in engine/owned.py, as `CHECKED` is (engine/owned.py:130). Anything the pass keeps for one turn goes with the turn's registers. |
| 4c | Rows from a fight's facts and from the bus; lines for rows that have none | each row a character's or a fighter's act | Rule 3, and this is the row it matters most for. A fight's rows are already planned "each with its fighter and round"; every other new row carries `of`. Rule 7 for the new result lines, which the owner reads first. Rule 8. |
| 4d | The line ahead of the passage; `result_alone`; the exact checks | the turn's | As planned: the checks read "the step's own rows". No filter by character is added. Rows other than coin's carry no `of` today, and a group's one passage will be held to every member's rows. |
| 4e | Terrain a passage invents | the fight's ground | Nothing. |
| 4h | The quote and its counter | from a person, to a character | Rule 3, as planned and by the store as built. Doc 42 already has the quote "from whom, to which character" and its counter "per character, trader, item and game day". `open_` stores the character, so "the only quote open here" is `open_ones(store, "quote", who=...)` among the people here, and no quote is looked up by `find`. The quote's rules in `lapse` ask `player_of` where the character is: the fence allows engine/obligations.py no new `ws.player`. The brief says whose clock the counter's game day is read on. Rule 8, with two quotes from one trader. |
| 4f, 4g | The reader's framework; trade slots and the attack's target | the turn's | Rule 2 for new code only: what 4f builds reads `self.acting`. Today's reading is not converted. Doc 42 keeps "today's path untouched" outside the slice. |
| 5 | A design note: kinds in data, what a town may grow | the place's | Nothing to build. Rule 1: the note says whose a thing made real is. |
| 5p | The day's count of people ruled in, saved; a kept passage carries its place | a place's count; a passage's place | Rule 3: the count is keyed by place and day, as `_appeared` is in memory today *(h)*. The kept passage already says whose turn it was (`actor`, f629 *(h)*). |
| 5a, 5b | A thing or a person made real at first use; who is told present | the place's; the scene's | What is made real is the place's and needs no character. Who asked is the ruling's, already kept by character (`act_rulings` *(h)*). Rule 4 if the row stores that anyone has seen or learned of the thing: that is by character, never a flag on the thing. Rule 8 for 5a, which changes `targets_for`. |
| 6a, 6b, 6 | The balance tool; tuning; the owner's hour | tools and data | Nothing. |

3d, the combat plan (docs/design/43_combat_on_the_ruling.md, written, not yet read by the owner), already says it in its section 8:
"Every act, ruling, kept ruling and trait shown is the acting fighter's and keyed by character id."

**Built between the counts and the commit.** Rows 2f, 3a, 3b, 3c, 3e, 4i, R5 and R6 were built as f817 to f822, f826 and f827
while this doc was written and reviewed. No brief of theirs had these rules, so they are a test of what the rules add, on
three features. 3a, 3b, 3c and R5 are tools (f830 mends one of them), and the rules ask nothing of those four. 2f moved a
fight's last bare log lines to the facts' writer across the fight's modules; I read it by its list of files only and did not
set it against rules 3 and 7. The other three, read at be9f758:

- **3e, the first result shown (f821): rule 5 kept.** The stamp is a register, `first_result` in `Registers`
  (engine/actor.py:321), and a harness reads it through the actor it is given. Its test binds a second actor with registers
  of its own (tools/sim/first_result_821_test.py:316).
- **R6, recall says who told what (f827): rules 3, 4 and 8 kept.** Nothing new is stored. How a row is held is worked out at
  the call from the row's `source` and the id of the character facing the holder (`memory.held(m, facing, name)`). Its test
  puts another character in front of the same person and finds that what the first told is no longer "from them"
  (tools/sim/recall_827_test.py:313 to 325). The one module-level name it adds, `engine.memory._SET`, is a tool's override,
  declared the process's (engine/owned.py:156), which is what it is.
- **4i, one function settles a sale (f822): it found a hole in rule 2 as this doc first worded it.**
  `settle_sale(seller_id, what, count, buyer_id)` reads the pack through `self.player_of(seller_id)`, words every label for
  the seller and asks its question with `actor=seller_id` (scenes/shop_actions.py:275 to 354). It then calls `finish_sale`,
  which was there before it and takes no seller: it pays `self.player_of(self.acting)`, places the trade at
  `self.player.location`, saves `self.player` and prints that purse (356 to 374). All three callers pass `self.acting`, so
  nothing is wrong today. Called for anyone else, the goods would leave one character's pack and the coin would reach
  another's purse. By rule 2 as first worded f822 did nothing wrong: a function already written keeps the one player until a
  stage converts it. So rule 2 now says an id taken is handed on, and rule 8 now asks its case of any function, new or
  changed, that takes a character's id. The commit's own note on one player names the purse line and the pack property and
  not the payment, and its test has no second character. By my reading a second record stood behind `player_of` and named as
  the seller finds it; nobody has run that case. Of its 21 new lines, five say "you" or "your" (data/rules/told.yaml:106 to
  115): a question, a refusal and a decline, each said to the one who typed, which is right for one player and which rule 7
  does not stop. The result line it kept was already the verb-first form ("Sold ... to ... for ...").

Two of the three kept the rules unasked, on little exposure: a register, and a lead worked out at the call. The third shows
what the owner's line of 2026-11-23 and checklist item 8 miss: an id taken at the door and not handed on, seen by no fence,
and by no test that has only one character in it.

### 2.3 What the rules do not solve

- **The words.** The form is decided. The owner's rule, in GOALS.md's row of 2026-11-03: group narration "should be shared
  third person narration", and a player playing alone is still told as "you". So "you" stays right for one player, and what a
  line must become for a group is known. What is not built is the way there. No helper gives the word for the acting
  character. The nearest are the fight's `who()`, which answers by side (engine/combat.py:529 to 531); the `you` slot of
  data/rules/pane.yaml, which Ground fills by fighter id (engine/ground_words.py:103 *(h)*); and a memory's `{them}`, always
  "the stranger" (engine/memory.py:123 to 129). One rewriter does reach the engine's own lines, in one direction: the
  console's gate passes every output, a note included, through `hygiene.clean`, which makes "The player pulls ..." into "You
  pull ..." (ui/console.py:795 to 808; engine/hygiene.py:134 to 149 and 178 to 180). In a group it would say "You" to every
  reader. Nothing goes the other way, from a "you" written in code or in a data file to a name. So rule 7 keeps the fight's
  new lines behind one switch and the new result lines free of a person. It does not make any line ready for a group, and
  lines that say "you" and "The player" will go on being added. How the engine's own lines gain their third person form (a
  subject and its verb, or two forms of each line) is a design owed to the group work, with the owner reading the lines.
  Building it sooner would be new scope for doc 42: question 4.
- **Two characters playing.** `player_of` raises for any id but the scene's own (scenes/world.py:215 to 220). The store's
  `load_player()` takes no id and reads the first row (storage/campaign.py:514 to 521). `save_player` is called 170 times with
  no id and once with one (scenes/world.py:1031). A feature's test can hand its code two characters (rule 8) and cannot play
  two. That is the most a feature can do today.
- **What the fences do not see.** They count `self.player` in scenes/ and services/, `ws.player` and `combat.player` in engine/,
  and undeclared module state. They do not see a literal "you", a saved key without its character, a declared scope that is
  untrue, or a payload's viewer. Rules 1, 4, 6, 7 and 8 are held by review alone, and rules 2, 3 and 5 in part. A fence for
  each is possible and is not proposed here: each would be a feature, and the freeze holds.

## 3. What is done

Doc 17's M0, item by item:

| Doc 17's M0 item | Built as | What it is |
|---|---|---|
| The turn's context and the actor's context, with one actor | f631, f632 | `TurnContext`; `ActorContext` with eight fields (player, dice, out, clock, turn, registers, caches, prefs), engine/actor.py |
| The owned bindings moved onto them | f633, f634 | `Registers` (12 fields) and `Caches` (8). engine/owned.py declares every module-level name the game writes |
| The whole output seam under the channel | f635 | `Channel` in ui/console.py: 36 names, 12 of them the seam *(h)* |
| Preferences off `config` | f636 | `Prefs` (debug, numbers, dialogue) |
| Log rows name the actor; the operation names who acted | f629 | `actor.who()`, 7 call sites; `Operation.actor`; the presentation entry; a recording's input rows *(h)* |
| The players table with one row; the world tables | f637, f638, f640 | `players(character_id, place, json)`; threads, deeds, news and effects; migration v17 and the one re-record |
| Id-taking code reading the acting character through one helper | f630 | `WorldScene.player_of(actor_id)`: 31 calls at f641, 116 today |
| A pane click's dice step (the owner's answer 17) | f639, inside f640's commit | The story's dice count from `meta.story_steps`, which a command does not move *(h)* |
| **The single rows keyed by character** | not built | Moved to M1's migration by the owner (GOALS.md, 2026-11-14) |
| **The literal "player" ids replaced** | in part | f630 replaced many. The fence holds 79 uses of the string in 33 files, each count only to fall: 51 are a character's id written as the word (17 files), 3 are the saved row's key, and 25 are a word and no id (tools/sim/acting_character_630_test.py:176 to 199) |

f628 widened the pins the phase moved things under, and f641 made the narrow reads read one table.

**Built since, and not in doc 17's list.**

- **Rollback and reload by declaration** (f720, f751). Every name the scene holds says how a failure treats it and whether it is
  one character's view or shared by the scene (`ATTRS`), and what a reload does with it (`OPENING`), in engine/actor.py. Together
  they are doc 17's 3.2 written down name by name: of the 41 names a failure rolls back, 9 are the turn's, 19 are one character's
  view and 13 are the scene's.
- `store.characters()` reads every row of the players table (f733, storage/campaign.py:509 to 512), and `save_player` takes an
  id (f736), which one caller gives: an opening that stands a second saved character back on the map (scenes/world.py:1017 to
  1035).
- A fence on `combat.player` in the engine: 41 reads in 9 files, each count may only fall (f748 *(h)*).
- `entities.walking(store)` asks for everyone walking with any character (f755 *(h)*).
- One purse: `purse.move(character, ...)` writes whose purse on the row (f802 to f806, engine/purse.py:129 to 166).
- A round's facts carry fighter ids, `by` and `on` (f809, f810, engine/facts.py).
- Ground is built from the acting character's fighter id (f815, f816).
- A death by something laid earlier (a poison, a burn, a curse) is the kill of whoever laid it, read from `status_from` (f768,
  the owner's answer of 2026-11-19). Doc 33's question 9 had marked it as needed by multiplayer.
- Every line of a fight's log is a fact's line (f817, doc 42's row 2f). A fact keeps its fighters by id and one line of words,
  worded as the log words it.

**What it does not yet do.** This is the difference between a form and a capability.

- One `ActorContext` a scene, and its defaults are the process's one set: `registers = SHARED`, `caches = SHARED_CACHES`,
  `prefs = SHARED_PREFS`, `dice = streams.DEFAULT`, `out = None`. The module's own words: "One actor a scene, one turn's context,
  and one set of registers, of caches and of preferences for the process, while a scene has one character; M1 makes it one for
  each." (engine/actor.py)
- `player_of` refuses any id but the scene's, and `characters()` returns a list of one (scenes/world.py:215 to 220, 1721 to 1723).
- The store reads the first character's row with no id (storage/campaign.py:514 to 521), and every commit writes it *(h)*.
- **No test plays two characters.** None gives a scene two actors with a record each, or two scenes one save. The parts are
  tested apart:
  - four tests bind a bare actor, or two, with registers, caches, preferences or a channel of their own, and find them
    separate from the process's and from each other (registers_633, actor_caches_634, prefs_636, output_channel_635); in the
    first, two operations are open at once, one under each actor;
  - six hand two characters to a keyed store or to one prompt, through `simlib.two_characters` (regard, promises, an
    exchange's cast, one call answering two speakers);
  - five stand a second record behind `player_of`, through `simlib.stood_beside`;
  - one writes a second character's row into the players table and opens the save (tools/sim/off_map_open_736_test.py:50 to
    63).

## 4. What changed since f605

### 4.1 The numbers

Since f605: 279 commits, 218 features, 2026-11-10 to 2026-11-24 *(h)*.

Counted by me, with the command in the status block. Each number is occurrences, then files.

| What | Pattern | f605 | f641 | Today |
|---|---|---|---|---|
| The scene's player, inside a scene | `self\.player\b` | 1,148 in 35 | 1,153 in 36 | 1,111 in 36 |
| The scene's player, from outside | `ws\.player\b` | 266 in 24 | 235 in 21 | 230 in 20 |
| The acting id | `self\.acting\b` | 242 in 20 | 251 in 20 | 351 in 26 |
| An id handed on | `\bactor_id\b` | 83 in 2 | 167 in 6 | 183 in 7 |
| A record asked for by id | `\.player_of\(` | 0 | 31 in 4 | 116 in 26 |
| Calls on the console | `\bconsole\.[a-z_]+\(` | 908 in 54 | 937 in 63 | 963 in 64 |
| The record saved | `save_player\(` | 169 in 39 | 168 in 37 | 172 in 37: one definition, one call with an id, 170 with none |
| The store asked for "the" player, in engine/ and npc/ | `\bload_player\(` and `\bplayer_exists\(` | 22 | 22 | 22 |
| The fight's word helpers | `\bvb\(` and `\bwhose\(` | 240 in 15 | 240 in 15 | 253 in 17 |
| The narrator told "The player ..." | `say=f?"The player` | 10 in 5 | 11 in 6 | 36 in 16: scenes 30, engine 4, services 2 |

The fences count the same things by the syntax tree and stand at 1,044 in scenes/ and 63 in services/ for `self.player`, and at
127 in engine/ for `ws.player`.

The words, counted by line (`git grep -c`), each by a crude pattern that also catches a quoted word in a comment, a person's
speech to whoever they address, and an instruction to a model. Every one of these lines is right for a player alone, by the
owner's rule (2.3). They are a ceiling on what a group needs a second form of, and not its size:

- Lines of YAML under data/ (leaving out data/replay and data/measured) that hold "you", "your", "yours" or "yourself", case
  blind (`-i -P '\byou(r|rs|rself)?\b'`): 1,208 in 71 files at f605, 1,404 in 81 today. data/rules/failures.yaml went from
  129 to 188.
- Lines of Python outside tools/ with a string holding "you" or "your" (`-P`, the pattern `["'][^"']*\b[Yy]ou(r)?\b`): 1,190
  at f605, 1,251 today. Of those, lines with a string that opens "You" or "Your" (`["']You(r)?\b`): 327, then 345.

Counted by a helper *(h)*:

| What | f605 | f641 | Today |
|---|---|---|---|
| names declared in engine/owned.py | no table | 88 | 98 |
| callers of the scene's `advance(` | 81 | 77 | 78 |
| reads of the time | 589 | 595 | 617: 571 through the scene's clock, 36 of `meta.minutes` |
| saved single-row key patterns | eleven, by doc 17's count | | 19, three of them keyed by character |
| priced model tasks | 60 | | 63 |
| call sites into the gateway (`generate(` and `fresh(`) | 78 | | 87 |

- The fence on `self.player` in scenes/ was written at 1,087 and lowered in 17 commits. It was never raised *(h)*.
- 26 commits added a direct read of the player (55 lines, never more than 14 in one). 67 added an id form (286 lines) *(h)*.

### 4.2 Doc 17's survey, table by table

Each of doc 17's 66 rows set against the helpers' surveys *(h)*.

| Doc 17's table | Rows | Still true | Changed | What changed, and what did not |
|---|---|---|---|---|
| 2.1 The record and the save | 9 | 3 | 6 | Changed: the record is a table row; the operation and a recording's inputs name the actor; four lists are tables; the single rows grew to nineteen patterns. Still true: one revision every commit checks, one clock, one character on the save list. |
| 2.2 The scene and the turn | 13 | 7 | 6 | Changed: `player` is a view over the actor; the scene's names are declared; the act, the ruling and the targets read by id and are fenced; the party service is bound to the actor. Still true: one line from one person, one location, one conversation, the first fighter served, death as it was, the companion rule nowhere. |
| 2.3 State for the whole process | 10 | 3 | 7 | Every changed row changed its home and not its sharing: each is a field of a context now, and every context points at the process's one object. |
| 2.4 The world from one place | 11 | 6 | 5 | Changed: the drift returns its changes and no longer saves; old offers close for the acting character; told, trusted and protected no longer overwrite (the first holds and a second is not recorded); the journal's "lately" and a memory take ids; one writer of the clock. Still true: reach, placement, the consequence rule, the cataclysm, the single queues, the bare flags, news by name. |
| 2.5 The model layer | 7 | 5 | 2 | Changed: the budget reads its card from data/measured and has a `priced()` override; the embedder's switch moved to llm/embed.py. |
| 2.6 Prompts and checkers | 8 | 6 | 2 | Changed: the adapters' file moved to data/tools; the check on "the player" is wider than the row said. |
| 2.7 Window, start, harnesses | 8 | 5 | 3 | Changed: a channel exists, one for the process; a pane click no longer moves the story's dice; the harness has `stood_beside`. |
| All | 66 | 35 | 31 | |

Three things the tables could not have held, because they came later:

- **The owner answered the card question and no code follows it yet.** llm/llama.py:486 to 503 still accepts only this machine's
  address, and no setting names a card for a task or a player *(h)*. That is as expected: nothing of the network is built.
- **No trained adapter is on.** Nothing passes `adapters=` to the runtime and the gateway sends no voice *(h)*. The owner's answer
  19 ("a player alone keeps the adapter") describes nothing that runs today.
- **The model's slot is chosen by task** (f536): the understanding on one of two slots, every other call on the other *(h)*. A
  router "per card" has to keep that map for each card. Its file is under data/runtime and could not be read from here.

### 4.3 What features since f605 added that assumes one player

The history sweep read every commit's diff and found 21 additions that are not "the character acting" *(h)*:

| Kind | Found | The plainest cases |
|---|---|---|
| Words: "you" or "the player" fixed in a line | 9 | `say="The player ..."`, 36 lines against 10: the purse writes one for each coin moved (f802 to f806; data/rules/purse.yaml:60 to 61). The line pass (f712) added 142 lines of code holding "you" and removed 127. The data files hold 196 more lines with "you" than at f605 (4.1): failures 59 more, and told, a new file, 30. |
| A saved row, or a read, that means the one player or the one scene | 3 | The hire inside the one `talk` row, and `visitors` as one row for the campaign (f759; rule 3 has the lines); new reads of the fight's first player (f809 to f815), though their total fell. |
| State for the process | 4 | The registers, caches and preferences as one shared set, declared so; `phantoms._source` (f701); `purse._moved` (f797); eight losses at a reload, declared as owed (f751). |
| The world from one place | 2 | Where a line began (f583); a visitor placed at, and kept only for, `self.player.location` (f759). |
| One screen | 3 | The fight pane's payload from two sources (f815, f816); the order of what the window shows (f790); preferences that are "the first player's" (f636). |

**The fight** *(h)*. A fighter's side is "player", "ally" or "enemy", and `is_foe` and `hostile` give two camps. 41 reads of
`combat.player` in the engine decide the round: defeat, a boss's target, a taunt, an ally's orders. Flags that would be each
fighter's are the fight's: `player_acted`, `item_round`, `order_round`, `ordered`, `focus`, `told`. Defeat is declared on the
first player's fall (engine/combat.py:3776 to 3807), which the owner's answer 6 replaces and nothing has built. `who()` names
every fighter whose side is "player" as "you" (engine/combat.py:529 to 531), and `vb(` and `whose(` have 253 uses in 17 files.

**The world's knowledge.** f812 offers the "known" parts of a place by the part's own state (engine/features.py:338): the
world's one flag, the kind doc 17's 2.4 already listed. It added a reader of that flag, not a new flag.

The sweep's own verdict, which I share: the rule held in form and in storage, and not in capability or in the words a person
reads.

## 5. What doc 17 got wrong

Nine items. Items 2 to 7 are errors of fact, of size or of omission, each shown from the code. Item 1 is a judgment doc 17 did
not make again after the parties decision. Item 8 is a claim nobody checked. Item 9 is small. Each gives what the doc said,
what is so, and what follows.

**1. Its order was not looked at again after the parties decision.** This is a judgment, not an error of fact. Doc 17's order
is doc 08's ("Doc 08's milestones hold"). M1 is two characters on one machine taking turns, each in a scene of their own. M2
lets them act at the same time. M3 puts two humans in one scene, and M4 puts them on two machines. The owner has agreed to
that order twice, each time inside something larger. The roadmap, "Agreed with the owner on 2026-11-10", gives its phase 5 as
"Multiplayer: doc 08 M1 to M5 with docs 06 and 07" (docs/design/ROADMAP.md). Doc 17 was approved on 2026-11-12 with the same
order in it. Neither time was the order itself what was asked: none of doc 17's nineteen questions asks it, and no row of
GOALS.md decides it. The first came two days before the parties rule and the second on its day, before it. Later on
2026-11-12 the owner added: "players should be able to party up and share narration/fights/scenes/etc. When they split up and
leave the party is when these time changes should matter." Doc 17 took that into its 3.9, under the words "A party is the unit
of playing together", and left its section 5 as it was.

What the owner's words say, and what they do not. They say when the time rules apply: between a party and those outside it.
They do not say which is built first. The decision of 2026-11-03 stands beside them, in GOALS.md's wording: "Players share
one campaign and can split up and reunite in it." Both ways of playing are wanted, and nothing the owner wrote ranks them.

What the code adds, which is the reason to ask. Before two characters can live at different times in two towns and act when
they like, playing apart needs the pulse cut by place (item 2), a store that is safe for several writers (item 3), the world
seen from every character, and knowledge kept by character. Playing together in one scene does not need the first two. It
needs a part of the other two from the day it is played: a party of two has two levels and two sets of deeds, and two states
of knowledge once anyone joins late or speaks in private. The cataclysm reads the first saved character's level
(engine/events.py:99 to 103), where the owner's rule is the highest level in play. A consequence rule counts every deed at a
town, whoever did it (engine/consequences.py:37 to 58), where the owner's rule is each character's own. A matter's ending is
told to anyone its own flags call met (engine/matters.py:546 to 558). It also needs three designs doc 17 left to M3: the beat,
the words for several readers (item 6) and the fight for several humans. Section 7 sets the two orders side by side with what
each gives and costs. Question 1.

**2. The place clocks rest on a simulation that is not by place.** Doc 17's T1: "Each place has one clock. A place is the unit
the world simulation already catches up: a whole settlement, a dungeon, a stretch of road." The research report
(docs/research/shared_world_time/report.md) gave this as the first of its four reasons for the design: "it is sound at the grain
the engine already works at. The engine holds one version of each place and catches it up lazily, so 'a place has one time' is a
fact about the save file before it is a design choice".

That is half true. The save does hold one version of each place, and the world is caught up lazily. But the unit caught up is
the world, not a place. `pulse.catch_up(store, world, catalog, now)` keeps one `state["last"]` for the world and loops while
`state["last"] + INTERVAL <= now`. Each tick runs every active situation in the world, the camps, what follows from an ending,
the consequence rules, the engine's own new situations "within reach" of the one player, the slot for a campaign or a cataclysm,
and a roll for a new situation or a motive moved. Then the daily drift runs from one `drift_last`, and the whole state is saved
once. Its dice are made once for the call, keyed `f"{seed}:pulse:{state['last']}"`. No argument names a place
(engine/pulse.py:244 to 314). The simulation is lazy in time and whole in space. What is lazy by place is small: the guild's
board, a seller's stock, a place's moment and the "since you were last here" line, each reading the one clock *(h)*. The
report itself lists "catch-up per region" among doc 06's steps still to build, so it says both things.

What stands: the decision as GOALS.md words it does not rest on that sentence. Of the report's other three reasons, two
hold: every cost is visible and, above a small threshold, chosen; and the other candidates are settings of this one. The third
does not hold as written. The report: "nothing in D is a minimum or a vote over all players, so 'no cap on players' costs
nothing". Its own answer 10 puts world-wide situations on "The slowest playing clock", which became T8, and that is a minimum
over every playing character. What the report said against the window it turned down fits it in part: "it lets the slowest
of any number of players throttle everyone, and a returning player who chooses to play on from an old clock would pin it".
T8 holds back the world-wide timers and nobody's play, so it throttles less. A returner on an old clock pins it the same way.

What it costs, put fairly. Part of the cut is in the rows already. A situation carries its place and the minute of each of
its stages (`th["place"]`, `th["times"]`), an effect its place and its `until`, a piece of news its origin and its minute
(engine/pulse.py:564 to 606, 978 to 992). Ticking one place's situations up to that place's clock starts as a filter over
fields that exist, and does not end there. What is new:

- a `last` for each place, where there is one for the world;
- one catch-up's dice, which every tick and every situation in the world draws from in turn, so a key that names the place.
  Whether the kept recordings then have to be recorded again is that design's to find and the owner's to allow;
- the world's one budget of new situations and its one slot for a campaign or a cataclysm, which belong to no place (T8 puts
  world-wide timers on the slowest playing clock);
- when an effect begins. A row holds an end and no beginning: it is live from the moment it is written until its `until`
  (storage/worldrow.py:35 to 39; storage/worldtables.py:257 to 259). By T5 it lands "late, never early", so it needs a
  landing minute, and a rule for whether a late landing keeps its length or its end;
- what is cleared, and by whose minute. Applying an effect drops every effect that ended more than a day before that minute
  (engine/pulse.py:904). By one place's clock that drops an effect another place has not yet lived through;
- what moves between places. A person who moves is written into two places at once (`move_npc`, engine/pulse.py:908 to
  917), and what follows from an ending, a piece of news and a spreading disaster each land somewhere else: each needs its
  where and its when;
- the drift, which runs for the whole world from one mark.

Two cases the rules themselves leave open. Both are for the simulation of 7.3 to play out, and for the owner (question 2).

- **Which minute an action is judged at.** By T2 a character may act in a place while up to an hour behind its clock. T1
  gives the principle: the place's clock for the place, the character's for the time they have lived. No rule yet says which
  one a given read of "now" means: a quote's day, a promise's due, a shop's hours. Rule 3 asks each new record to say.
- **A returner with nobody in reach.** By T7 a returning character is brought level with friends within reach. With none,
  and nobody at their place since, the report has them return "at the old clock". That clock is then the slowest one
  playing, and it can stand below a minute the world-wide timers have already been run to. Nothing moves backward. So those
  timers stall for everyone until the returner catches up, or the returner is carried forward unasked, or does not count
  toward them until level.

Doc 17's M1 lists none of it, and its 4.2 speaks of the world's work running "per region under a region lock" as if the
regions were there. The report called the engineering "moderate" on the same premise. Question 2.

**3. Two towns would not "commit freely" on row versions alone, and not every model call is made before its transaction.**
Doc 17's 3.4: "The one revision becomes a version per row. An
operation records the rows it read and the versions it saw; its commit is refused only if one of those changed. The player row
is written only when the operation changed it. Two towns then commit freely". M2 is sized "Medium" on that. The store as it is:

- **A world save is whole.** `TableWorld.save(state)` reads what the tables hold, compares them with the caller's whole dict,
  and deletes, updates and inserts until the tables equal it; its own words are "the stored world is this dict"
  (storage/worldtables.py). A save made from a copy loaded before another writer's commit puts that writer's rows back as they
  were. The detector for this only adds to a list and saves anyway (174 to 181), and it is off in play *(h)*. The second
  review ran it on the real store: a deed one copy added was gone after an older copy saved, with the detector on.
- **Four rows are written at every commit, whatever changed** *(h)*: the first character's row and the campaign's meta (both in
  `save_player`), the operations row with its revision and its kept records, and the presentation row (both in
  `commit_operation`, storage/campaign.py).
- **An operation records one integer**, `revision_seen`, and nothing of what it read. Nothing catches `StaleOperation` by name
  *(h)*.
- **The store's transaction state** (`_depth`, `_armed`, `_in_operation`, `_exempt`, `_writes`, `_later`) is plain attributes of
  the one store object, shared by every thread behind one lock (storage/campaign.py). The lock puts writes in a row. It does
  not say whose they are: the write fence opens for everyone while any operation is open (`writable`, 683 to 687).
- **The check on staleness does not cover the preparing.** An operation takes its `revision_seen` after its transaction is
  open (scenes/world.py:1403 to 1407), so at its commit the revision can differ only by what was committed inside that same
  transaction. What was prepared before the operation opened (the understanding, an answer asked outside) is checked against
  nothing. With one player nothing else writes in between. With two acting at once, something does.
- **Model tasks are still asked inside an operation's transaction, and a ratchet lists eighteen.** Doc 17's 2.5 has it that
  "every model call is already prepared before its transaction opens (f470), which is exactly what a call to another machine
  needs". f470 moved the understanding out and left a ratchet for the rest: `RECORDED` names the tasks still asked inside,
  eighteen today, and may only shrink (tools/sim/prepared_470_test.py:26 to 35). The list is kept by hand. The test holds
  that its own short session asks nothing inside that the list does not name, and not that each named task is still inside,
  so eighteen is what the list allows and not a count. On it are the narrator's inline uses, the pulse's three, and a
  ruling, the call the owner's answer of 2026-11-12 names for the acting player's own card. I traced one of them.
  `operation()` holds the store's transaction across its whole body, and the world's own operation runs the pulse inside one
  (scenes/world.py:1403 and 2111 to 2112), where a situation the model writes is asked for (engine/pulse.py:388 to 393). So a
  call sent to another machine can be sent with the host's transaction open, and a writer can be held for as long as a model
  takes.

So before a version per row means anything, world writes must be narrow (only the rows an operation changed), the rows every
commit touches must be split or moved, something must say what an operation read, and the calls still inside must come out.
That is a design of its own, and M2 has no size until it exists.

One direction that design should weigh. It is a sketch, mine and the second review's, and is not checked in code. All scenes
on the host share one world in memory, and one owner makes every change to it. An action takes three steps. What it will rely
on is read once, under the lock, into a small view. The model's work is done on that view with the lock let go. Then the lock
is taken again and the view is checked: if what it relied on has not changed the action is applied, and if it has, that one
operation is prepared again. There is then no stale copy to put back. Four things the design has to settle:

- **What a version covers.** A version for each place and each character is the coarse choice. Two towns can touch the same
  one: a person who moves is written into both, a road closed lands on a place from a situation elsewhere, and the news and
  the effects are lists for the whole world. So every write into a place moves that place's version, the pulse's included,
  and a view records what it found missing as well as what it found (no quote open, nobody at the door).
- **What a view costs.** Preparing reads the world wherever its prompt builders look. A view that can be checked means those
  reads go through one reader that notes them, or are gathered first. That is the record of reads the coarse versions were
  meant to spare, in a smaller form.
- **How often an action is prepared again.** Doc 17 has "re-preparing once on a conflict". Preparing is a model call, many
  seconds on the least card. With a version for each place, two players acting in one town can each undo the other's
  prepared answer. The design needs a bound and a rule for the second conflict (the action waits its turn holding what it
  relies on, or is refused), or the slower card never gets its turn.
- **The calls still inside.** Each one holds the writer for as long as a model takes. Before two turns overlap, each moves
  out, or is the world's own work, run where no player waits on it.

The turn's own contract stays: what stood stands, and a later step that did not is told (scenes/world.py:2037 to 2043).

**4. M1 is ten things under one proof, and two things it needs are not in it.** Its row: several player records; the hotseat
harness; the scene split; `characters()` real; the world from every character; knowledge by character; per-actor dice; the place
clocks in four stages; the companion rule; death for one of several. Its proof is five words and "isolation of output". Not in
it: the pulse cut by place (item 2), and a store that reads and writes a character by id (2.3). It also opens with the migration
the owner moved into it (the single rows keyed by character, 2026-11-14) and with the first character's dice key, which the
owner kept as it is "until multiplayer M1" (2026-11-10). Whether changing that key means recording the kept recordings again
is not decided: the one re-record the owner allowed was the groundwork's, and f640 spent it. M1 is labelled "Large", the same
as M3 and M4. Under doc 17's order it has to be split into parts with a proof each before it is built (7.2). The other order
spreads it over stages A1, A2, E1 and E2 (7.3).

**5. The window's protocol covers the output side, not the input side.** (4.3: "it is most of what is needed", and 2.7's
"Ready, and worth more than it looks".) Doc 17 was right about the stream: events with ids, replayed from the last id seen. It
also planned that each event "gains the actor or scene it is for". Of the other direction its 2.7 named the parts, "One
bridge with one inbox, one event log, one prompt state", as work for a design. What it missed is the race. `Bridge.submit`
checks and then sets, with no lock and no prompt id (ui/gui/bridge.py:249 to 254), so nothing ties a line to the question it
answers or to who sent it: a line sent late for one prompt is taken as the answer to the next. A gate for each character, an
id on each prompt, a receipt for each line and a snapshot for a reader who joins late are all new. So are two more things.

- **A lasting answer to "what became of my line".** Doc 44's receipt says the host took a line. It does not say the purchase
  committed, and after a crash or a lost reply the sender cannot tell which. An operation's record keeps no id of the input
  it came from, and the entry that holds its lines is deleted once they are shown (storage/campaign.py:655 to 679).
- **An audience.** The owner allows private conversations inside a group, "as a small scene of its own", so each event needs
  the readers it may reach, set where it is made and not at the window. The same holds for a prompt once calls run on
  players' cards: a player's machine can read whatever is sent to its model. Doc 17's router "picks the card by task" and
  never by what the prompt holds (question 10).

Two smaller things on the output side: the stream has 18 kinds of event, not the ten the doc listed *(h)*, and the replay
comes out of a log capped at 6,000 with no signal when a reader has fallen past the cap (ui/gui/bridge.py:112 to 128). Doc 44
(phone play, a proposal not yet in git) designs the input side, for a second window on one seat.

**6. The perspective is fixed in far more than "about 20 places".** Doc 17's 2.6 counted the prompts and the checkers, and for
those it was near: 29 places today, 14 that instruct a model and 15 that check or mend its answer, four of them new *(h)*. It
missed the bulk, which is not prompts at all:

- **The engine's own lines.** 1,251 lines of code hold a string with "you" in it, and 345 of them a string that opens "You" or
  "Your" (4.1). Of 103 refusals in scenes/, 48 hold "you" *(h)*.
- **Data a person reads.** 1,404 lines in the data files hold "you". data/rules/failures.yaml has 188 of them (129 at f605),
  and six files that did not exist at f605 carry more: told, body, reply, purse, prose, pane.
- **The fight.** `who()` answers "you" for every fighter whose side is "player", and `vb(` and `whose(` have 253 uses in 17
  files, where doc 17 wrote "about 20 sites". A second human fighter is "you" on both screens.
- **What the narrator is told.** 36 `say="The player ..."` lines.

The counts are a ceiling and not the debt. They take in what a person says to whoever they address, which is right for any
number of readers, and instructions that address a model. And every one of these lines is right for a player alone: the
owner's rule is "you" for one player and shared third person for a group (2.3). The debt is the second form a group needs.

Doc 17's 3.8 has one switch feeding "the voice's rules and examples, the road's validator, the fight's 'who', the cast list ...
and the screen's rewriter". The screen's rewriter does reach the engine's own lines, and in one direction only: it makes "The
player ..." into "You ..." on every output (2.3). It has nothing that makes a "you" written in code or in a data file into a
name, and those are the bulk. Two rows of 2.6 were also wrong when written: the road's validator never tested the
person (llm/contracts.py:1932 to 1946, and the same at f605), and the reject of "the player" runs on every task's prose, not
seven tasks' (engine/hygiene.py:107 to 109) *(h)*.

**7. A recording replays one order, and the dice are not all it takes.** (4.6: "Recordings per actor, replaying exactly
whatever order the host interleaved the players in (per-actor dice make that true)".) Two things are wrong in that sentence.

The first is the order. The owner's rule for two players after one thing is that the first to commit has it. Turn two commits
round and the other player has it, with every die the same. So a recording holds the order the host committed in, with each
input's and each operation's id, the model's replies and whatever a beat took by default, and a replay follows that order.
Other orders are for testing what must hold in all of them (one winner, one charge), not for replaying.

The second is the dice. Today the key is `seed:step:said` (engine/streams.py:62 to 67) and the step is the campaign's one
count of story inputs; it held no character at f605 either *(h)*. The claim holds for the dice once the key carries a
character and that character's own count of inputs. Three things hang on the key:

- A model call's seed is a hash of the first two parts of that key, the task, the call's place among its task's calls, and
  the try, and it reads the key by position (llm/gateway.py:82 to 90). A character's id put after the step leaves the seed as
  it was, so two characters would draw alike. Put before the step, it makes the seed `None`. The call needs an identity of
  its own: the character, that character's count of inputs, the task and the place.
- The call's place is counted in one module-level dict, `_SEEN`, which starts again whenever the key changes
  (llm/gateway.py:110 to 120). While whole inputs take turns that is right. Once two characters' calls alternate, as they do
  inside one beat, every change of key starts the count again: the second review ran two bound sets of dice through it, and
  three calls in the order A, B, A were given the places 0, 0, 0.
- The recorder writes one stream and marks calls that overlap, and the replay refuses a recording that has any
  (tools/rerun.py:62 to 84).

The key and the call's identity are owed at the first stage that has two characters, under either order: a beat is enough to
meet them. The third belongs with turns at the same time. Whether any of it means recording the kept recordings again is
not decided (item 4).

**8. The Steam binding is asserted, not checked.** This is not an error found in doc 17. It is a claim nobody has tested, and
M4's size rests on it. 4.3: "the game needs a binding (an existing community wrapper or a small one of its own)", and
"Development before the game has its own Steam app id uses Steam's public test app". Two searches on
2026-11-24 found no source showing that the best-known Python wrapper covers Steam's networking sockets. One small package
covers lobbies and messages. The Rust and Lua wrappers do cover the sockets. Valve's pages tie relayed connections to a
partner's app. None of that settles it either way, and whether the test app carries relayed traffic was not checked at all.
Valve's page on the SDK does describe a flat interface for bindings: plain functions exported by the same library
(`steam_api_flat.h`), a JSON description of them for generating a binding, and a way to fetch callbacks by hand that it
recommends for binding layers. So a Python binding can be written against those exports with no wrapper between, and the
callbacks and the types, Steam's ids among them, are its own work. Both pages were read through a helper that returned the top
of each and a summary of the rest. M4 needs a spike before it has a size: two machines, a lobby, a relayed connection, bytes
both ways, inside a frozen build. Sources are in section 10.

**9. Small things.**

- "Three small pieces ... touch no turn code and could be built at any time", the first being log rows naming the actor. f629
  landed after f632 because it reads who acted from the actor's context: "three of the logs are written where there is no scene
  to ask" (`who()`, engine/actor.py).
- M0's list held "the single rows keyed by character". The owner had decided two days earlier that the one migration holds "the
  players table and the four world lists ... and nothing else" (GOALS.md, 2026-11-10). Doc 20 caught it and the owner confirmed
  on 2026-11-14.
- Three counts could not be reproduced by any command tried *(h)*: "about 1,340 in 54 files" (1,414 at f605 by 4.1's
  patterns); "138 sites" that load or save the whole world (125 at f605, 132 today); "74 call sites" (78 at f605). This doc
  gives its patterns.

**What it got right.**

- The three meanings of "the player" and the facade held. f632 made `player` a view over the actor's record, no handler was
  edited for it, and the fence on `self.player` has only fallen.
- M0 was built nearly as listed, in fourteen features.
- 35 of its 66 survey rows are still true, and the survey since found nothing against one host that owns the save and checks
  everything.
- "Prepare, then commit" is the right shape for a call to another machine, and the understanding has it. The tasks the
  ratchet still lists do not yet (item 3).
- It planned the scope on every event and one transport behind one interface, the local one first. Both are still the right
  shape.
- Its hotseat harness has begun without being named: `simlib.two_characters` and `simlib.stood_beside` are its first two
  pieces.

## 6. Where the owner's decisions meet trouble

Each is put as a question in section 8. None is decided here.

**The order (question 1).** Section 5, item 1, and section 7. The owner agreed to doc 08's order twice, inside the roadmap of
2026-11-10 and inside doc 17's approval of 2026-11-12, and neither asked the order as a question of its own. Later on the
second day the owner added parties, in which players share narration, fights and scenes. Nothing the owner wrote ranks
playing together against playing apart, so this doc asks and does not infer.

**Place clocks (question 2).** Section 5, item 2. The decision was taken on a report whose first reason is half true of the
engine (the world is caught up lazily, but whole and on one clock, not by place) and whose cost was called moderate on that
reason. Its third reason, that nothing is a minimum over all players, is contradicted by its own answer on world-wide timers,
which the owner took as T8. Two reasons stand. Two cases are open in the rules as given: which minute an action is judged at
when its character is behind the place, and a returner with nobody in reach, whose old clock becomes the slowest one playing.
The parties rule, added later the same day, also changes how often the clocks matter. In GOALS.md's wording, "the time rules
apply between a party and those outside it", so they bind between a party and anyone outside it, and never inside one.

**A party's death (question 5).** GOALS.md holds the owner's answer of 2026-11-12 as: "death as it is today comes only when
every human in the fight has fallen". Death as it is today moves the clock three days (`days_pass`, data/rules/combat.yaml:383
*(h)*), disbands the party's companions (`party_disband(None, "you fell")`), and wakes the character at their own last place
of rest, else the town behind, else the start (`threshold`, scenes/world.py:295 to 322; `waking_place`, 324 to 331). For a
party of humans that has all fallen, three things are not settled:

- Each member has a last place of rest of their own, so the party wakes scattered unless it always rested together. If waking
  apart counts as leaving the party, a death also ends the party. That is my reading of the parties rule, not the owner's
  words.
- Three days is past the two-day warning of T6, and T6 asks "before an action". Nobody can be asked before dying.
- By T4, arriving in a place where another player sits on an earlier clock waits on that player's answer. The dead would wait on
  the living.

Today the fall, the days and the waking are one function (`threshold`). For a party the fall is settled once, for the fight,
and the waking is then an arrival for each member. That is where the three questions come from.

**A card for each player (question 6).** The owner, 2026-11-03: "Model calls will run on each player's card individually."
GOALS.md reads that as each player's own card serving that player's calls. The least the game is built for is a 12 GB RTX 3060
or a 16 GB RX 7600 XT, and by the owner's decisions of 2026-11-05 a machine below that, or with no supported card, still
plays, slowly and with a warning. Alone, that slowness is the player's own. In a group it is everyone's wait, and nothing says
whether the host's card may serve such a seat. Any stage that is played on one machine, and not only proven in the harness,
also runs every call on one card. The setting GOALS.md names on 2026-11-12, "the choice of card a setting in data", is for the
card that judges a ruling and covers no other call. Today one profile prices every call and no setting names a card *(h)*.

**The 60 seconds in a group (question 7).** GOALS.md: "The longest turn finishes within 60 seconds of model time on the
minimum cards", counted over "the typed line's required calls", "from the line typed to the last required line shown". In a
beat, each member's line is understood and one passage is written. On a card each, that is about one turn's time. On one card
it is every understanding in a row and then the passage. And between a member's line typed and the passage shown lies the
wait for the other members, which is no model's time. Nothing says what "a turn" is when several people share one. The owner's
"I think
the multiplayer goal shouldn't be capped at 4 players" meets the same limit from the other side: one passage has to be told of
every member's act and checked against every member's rows. That is a risk to measure when the beat exists, not a decision to
reopen. Three spans can be told apart when it is measured: the lines being collected, which is people and not the machine; the
close of the beat to its result committed; and the close to the passage shown.

**`#debug` in a group (question 8).** Doc 20 left it open *(h)*. The three preferences are one shared set today, "the first
player's". Two of them change only what a player sees of their own turn. `#debug` does two things. It shows the engine's
working, which in a group is other players' as well. And it unlocks acts that change the game: enchanting with no enchanter
by, and `levelup` (scenes/world.py:2247 and 3167). So in a group it is less a preference than a permission.

**A prompt's audience (question 10).** Section 5, item 5. Two of the owner's rules meet: calls run on each player's card, and
private conversations inside a group are allowed. A person's reply to one player is asked for with what that person
remembers, and that may hold what another player said in private. Run on the first player's card, the prompt can be read on
the first player's machine. Left out of the prompt, the memory no longer shapes what the person says.

**Doc 42's line on multiplayer (questions 3 and 4).** It is needed and it is not enough (section 2). It is also only in doc 42:
GOALS.md's row for the playable hour does not carry it, so it ends when doc 42 does. One word in it meets the code. The line
has the recap as "some character's". As built it is the fight's own record (`facts.recap(fight)`, each row naming fighters by
id), shared by every fighter in the round. What would be each reader's is how its words read, and today a fact keeps one
line, worded as the log words it. Whether the line is amended is the owner's: question 3.

**The words for a group (question 4).** Decided, and not reopened here: group narration "should be shared third person
narration", and a player playing alone is still told as "you" (GOALS.md, 2026-11-03). What the rule does not say is small and
belongs to the design of 7.4: whether a line said to one member alone, a refusal of their own line or their own purse, is
also in the third person.

## 7. The order of the remaining work

Nothing here starts before doc 42's gates. Doc 17's order is the approved plan's; what this section adds to it, and the order
it sets beside it, are not approved. Sizes are counts, not adjectives.

### 7.1 Owed from the groundwork

Needed whichever order is chosen. It is not small: it holds a migration, and it may mean recording the kept recordings again,
which is not decided.

- **The first migration.** The single saved rows keyed by character or by scene (19 patterns, 3 keyed today *(h)*), `visitors`
  keyed by place among them. The owner put the rows in M1's migration (2026-11-14).
- **The dice key and the call's identity** (section 5, item 7). The owner kept the first character's key as it is "until
  multiplayer M1" (2026-11-10). The design first finds what would differ for a game of one player, and whether the kept
  recordings can replay unchanged. Recording them again is the owner's to allow, not the design's to assume.
- **The store by id.** `load_player(id)`, saving under the acting id, and a check that a row's key is the id inside it *(h)*.
  Doc 20 also left M1 a number: "How many characters a save may hold is M1's number, and the table's cap with it." The
  owner's rule is no fixed cap on players, so that number is the owner's to give: question 11.
- **The default actor made an error for story output**, and the names declared as a character's view moved off the scene. Doc 20
  left both to M1 *(h)*.
- **Doc 05's step 7**, what each character has seen: it "goes with multiplayer M1" (GOALS.md's row of 2026-11-14).
- **State that missed the move.** Three module names declared the turn's and held on a module (`llm.gateway._SEEN`,
  `llm.audit._turn`, `engine.pulselog._tick`, engine/owned.py:111 to 113); the two callbacks of rule 5; two lists declared
  with no cap (`refusals.SESSION`, `weather._CHAIN`, engine/owned.py:136 and 183); and logs with no actor on their rows (the
  pulse log, sessions.jsonl, the report files, the server's logs *(h)*).
- **Still the owner's to confirm, asked twice:** that data/runtime/server.yaml holds nothing this touches. It is refused to
  these sessions, so it cannot be checked from here. The second review could read it and reports the slot map there: the
  understanding on slot 0 and every other task on slot 1.

### 7.2 Doc 17's order, brought up to date

| Milestone | Already there | Still to build | What section 5 adds |
|---|---|---|---|
| M1: two characters, one machine, taking turns | The players table and `characters()` in the store; the split written as `ATTRS`; `player_of` with 116 calls; maps by character for `willing`, `answered_seq` and `trust_from`; two pieces of the hotseat harness in simlib | 7.1; an actor's context each; the 28 names declared one character's view moved off the scene; the world's sites that load "the" player (22 by 4.1's pattern); the bare flags of a matter, a clue and a feature; the clocks in four stages (78 callers of `advance`, 617 reads of the time); the companion rule; death for one of several | Split into parts with a proof each. The first, two characters taking turns on the campaign's one clock, needs no place clock. **The pulse by place**, before any place clock. The dice key and the call's identity (item 7). |
| M2: turns at the same time | One lock around one connection; the operation names its actor; two operations open at once under two actors, in a test | A thread for each actor; re-preparing once on a conflict; the budget and the recording for each actor | **The store's design first, and the calls still inside a transaction moved out** (item 3). The order of commits recorded, and a stream for each actor (item 7). |
| M3: group scenes | `converse_many` answers two speakers in a test and has no caller in the game *(h)*; facts and the recap by fighter id; Ground by id | The beat; several actors in one plan; group fights with a command each (41 reads of `combat.player`, six fight-wide flags); loot and experience for each | **The engine's own lines** (item 6): 1,251 lines of code with a "you" string, 1,404 lines in the data files, 253 uses of the fight's helpers, 36 `say` lines. |
| M4: the network | Events on a stream with ids; a replay from an id; a token | The transport's interface, local first; the router, the remote source, a worker and a price for each card; the hello; joining and leaving | **The gate, prompt ids, receipts, a snapshot, a lasting outcome for each input, an audience on every event and every prompt** (item 5). **The binding's spike** (item 8). The slot map kept for each card. |
| M5: polish | | As doc 17, less the feed the owner turned off | |

### 7.3 The other order: together first

The same work in another order: one party in one scene first, parting later. This order is mine. It is not the owner's and
it is not approved.

| Stage | What people can do when it ends | What it builds | What it leaves out |
|---|---|---|---|
| A1. Two characters, one scene | Nothing to play yet. A proof in the harness, on the stand-in model: two characters with a record each give a line each in one safe scene (a talk, a trade), and one checked passage is told of both | From 7.1, the store by id, and the dice key and the call's identity. Several characters in a scene (28 names declared a character's view to each actor, 21 declared the scene's and shared). The least beat that takes two lines. That scene's words for two readers. A channel for each actor | Fights; all below |
| A2. One party plays | Play one party together at the host's one window, passing the keyboard | The rest of 7.1; the beat whole; the words for several readers; the fight for several humans; the companion rule; a party's death (question 5); the world's reads of "the" player that a party of two makes wrong (the level a cataclysm follows, deeds counted by character) | Place clocks, the pulse by place, the world from several places, the store for several writers; a window each (B) |
| B. The wire | Play that party from two machines on one network | The gate, prompt ids and a lasting outcome for each input; an audience on every event; the local transport, the hello, reconnecting; what becomes of a member whose connection drops (question 1) | Steam; joining a game already begun |
| C. A card each | Each player pays for their own calls | The router, the remote source, a worker and a price for each card; an audience on every prompt (question 10) | |
| D. Steam | Join by invitation | The binding (after its spike), lobbies, identity | |
| E1. Parting, on one clock | A proof in the harness first: two parties in two places taking turns on the campaign's one clock. Then joining a game already begun | Parties that form and part; the world from every party; knowledge by character | Time that differs between parties |
| E2. The place clocks | Leave the party and play elsewhere in the same world, by the owner's T1 to T9 | The pulse by place; the place clocks in the report's four steps; checking out when offline | Acting at the same moment |
| F. At the same time | Two parties act without waiting on each other | The store for several writers; the calls still inside a transaction moved out; the order of commits recorded; a thread for each party | |

What this order costs, plainly:

- **Nothing is playable until the three least mechanical designs exist:** the beat, the words for several readers, and the fight
  for several humans. They come first and they are the hardest to get right. A1 proves the frame beneath them on a scene that
  needs the least of each.
- **The first real test of the place clocks moves later.** They are the design most likely to need rework. A simulation of T1 to
  T9 off the engine (a script over a toy world of a few places and two or three clocks) can test them at any time and costs no
  engine work. It would play the cases section 5, item 2 leaves open, and a party's death. I would do that under either order.
- **A2 and B, played, run every call on the host's card.** A1 runs on the stand-in and uses none. A card for each player is
  not met until C (question 6), and a beat's calls run in a row until then (question 7).
- **A member whose connection drops needs a rule from stage B on.** The owner's rule for it, T7, walks the character to a safe
  place and checks them out, and is written for a world where a character can be somewhere the party is not. Until E2, which
  builds checking out, the choices are that the party waits, that the character is set aside out of harm and stood beside the
  party again on return, or that the party carries them as a silent companion. The last meets the defeat rule (is an absent
  human one of "every human in the fight"?), the shares of loot and experience, and whether a character can die with nobody
  at the keys. It needs the owner's word: question 1.
- **Joining a campaign already running waits for E1.** The owner allows it, and the owner's rule is that what was learned is
  known "to no one who was elsewhere until told or found". By the world's flags a joiner would be told the ending of every
  matter the others had met (`met`, engine/matters.py:546 to 558). Knowledge by character does not depend on parting, and
  can be built any time after A2 if joining late is wanted sooner.
- **If the owner's picture of play is mostly a shared world with friends in different towns,** this order delays the thing
  wanted. Only the owner knows that.

What doc 17's order gives, for the same comparison:

- **A proof at every milestone with no new design of play.** M1 and M2 are proven on the hotseat harness with the stand-in
  model. They need neither the beat, nor the words for several readers, nor the fight for several humans. M1's first part, two
  characters taking turns on the campaign's one clock, needs no place clock either.
- **The place clocks meet real play first.** Doc 17's 3.5: "the first two-character night is its first real test". They are
  the design the research left least tested, so finding their faults early is worth something.
- **The store and the pulse are made safe before group play is built on them.**

And what it costs. Nothing two people would sit down to play together comes before M3. M1's clocks cannot start until the
pulse is cut by place (section 5, item 2), nor M2 until the store has a design and the calls still inside a transaction are
out of it (item 3). Group play and the network inherit every delay in those.

**Recommended: together first,** for three reasons. By the owner's parties rule friends who play together share one scene, so
I read one scene as where most shared play will happen. It puts off the two least certain changes to the engine (the pulse by
place, the store for several writers) until there is something to play. And the three designs it needs first are needed
under either order, and are the ones the owner has to read. The two orders are nearer at their start than at their end: each
can open with two characters taking turns in the harness, and what parts them is which design is written second. The risk is
the last of this order's costs: that the play the owner pictures first is friends in different towns. Doc 17's order stays
the plan's until the owner says otherwise.

B can come before A2 if doc 44 is approved first, since its first stage is the same gate.

### 7.4 Designs owed before any of it is built

Each is a doc for the owner's approval before its stage. None is asked for now.

1. **The first migration, and the dice key and the call's identity:** what is keyed by character and what by scene, what
   would differ for a game of one player, and whether the kept recordings replay unchanged. Needed by either order.
2. **The beat:** how lines are collected, the window, the order they are resolved in, what the passage is told, what each screen
   shows while it waits, and how a beat spends time. Today each action adds its own minutes and `advance` ticks one character's
   needs (scenes/world.py:540 to 560 *(h)*); a beat needs one advance and every member ticked. Doc 08's 3.4 is its start.
3. **The words for several readers:** how the owner's shared third person is built for the engine's own lines (result,
   refusal, stand-in, the fight's log, `say`), the cast list with the humans on it, and the screen's rewriter by scene; and
   whether a line said to one member alone is in the third person too (section 6). The owner reads the lines.
4. **The fight for several humans,** on top of doc 43, which already keys by character.
5. **The gate, a lasting outcome for each input, and the audience of an event and of a prompt,** with doc 44.
6. **The store for several writers** (section 5, item 3): the view, what a version covers, the bound on preparing again, and
   the calls moved out of the transaction.
7. **The pulse by place and the place clocks,** proven first on the simulation above, with the cases section 5, item 2 leaves
   open.
8. **The Steam binding's spike.**

### 7.5 What waits on what

Plans not yet built that rewrite code a stage would touch. A stage that converts code one of these is about to rewrite does the
work twice.

- **Doc 42's 4b, 4c and 4d** (the one fact pass; the rows and their lines) and **doc 40's step 5** (the briefs to data: 147
  `narrate` sites *(h)*). The words for several readers follows them.
- **Doc 42's 4f and doc 39** (the one reader). The beat's reading of several lines follows them.
- **Doc 43** (combat on the ruling, not yet approved). The fight for several humans follows it.
- **Doc 44's stage 1** (not yet approved). The wire shares its gate.
- **Doc 33's phases 4, 5 and 17** *(h)*.

## 8. Questions for the owner

Questions 3 and 4 bear on work in progress. Questions 1 and 2 decide which designs are written first. The rest can wait for
their stage and are asked now so they are not lost.

1. **The order.** The roadmap you agreed on 2026-11-10 and the plan you approved on 2026-11-12 both build playing apart
   first (7.2). Neither asked you the order as a question of its own, and both came before your parties rule. The other
   order builds one party in one scene first (7.3). Which? Nothing you wrote ranks them, so this is asked and not inferred.
   If together first: what becomes of a member whose connection drops while the party plays on, before checking out exists?
   The party waits; or the character is set aside out of harm and stood beside the party again on return; or the party
   carries them as a silent companion, which needs your word on defeat, on shares and on dying while away. *Recommended:*
   together first, opening with the harness proof A1. The character is set aside and stood beside the party on return: it is
   nearest your T7 and adds one thing to it, the standing beside.
2. **Place clocks.** Two of the report's four reasons do not hold as written. The first is half true of the engine: the
   world is caught up lazily, but whole and on one clock, not by place. The third, that nothing is a minimum over all
   players, is contradicted by its own answer on world-wide timers, your T8. Does the decision stand, knowing the pulse must be
   cut by place first? May the clocks be proven on a simulation off the engine before any of them is built? And two cases
   your rules leave open (section 5, item 2): which minute an action is judged at when its character is behind the place;
   and a returner with nobody in reach, whose old clock would become the slowest one playing and hold the world-wide timers
   for everyone. *Recommended:* it stands; under 7.3 it moves late in the order; the simulation is run first under either
   order and plays both cases, which come back to you with what it showed, as does the decision if offers and pending
   arrivals play worse than they read.
3. **The rules of section 2.** Do they bind every feature from your approval, doc 42's remaining rows included? They add no
   feature and no phase; they say how the rows already planned are written. And where do they live? One word of your line of
   2026-11-23 also meets the code: it has the recap as "some character's", and as built the recap is the fight's own record,
   shared by every fighter in it. Is the line amended to say so? *Recommended:* yes to all three; a row in GOALS.md, with
   checklist item 8 and CLAUDE.md's line on ids pointing at section 2.
4. **The words.** Your rule of 2026-11-03 decides the form: a group is told in shared third person, a player alone as "you".
   This asks only when the engine's own lines gain their third person form. Doc 42's 4c, 4d and 4h write new result lines and
   quote lines, and no helper gives the word for the acting character. Leave those lines as rule 7 has them (a fight's lines
   through its helpers; result lines drafted with no subject, yours to change when you read them; everything else as today)
   and give them their second form with the rest when the group work comes? Or design the helper now, which is new scope and
   a gate's? *Recommended:* leave them. Thirty more lines change little beside what is there (4.1 counts at most 1,251 lines
   of code and 1,404 of data that hold "you"), and a helper built before the design for several readers would be built twice.
5. **A party's death.** When every human in a party has fallen: do they wake together, and where; do the three days stand when
   that puts the party more than two days ahead of friends elsewhere; and does a waking party wait on a player already in that
   place? *Recommended:* together, at the place the party last rested as one, else the first member's; the days stand; the party
   is told on waking how far ahead it now is, in place of the warning it could not be given.
6. **A seat served by the host's card.** Your rule is that model calls run on each player's card. By your decisions of
   2026-11-05 a player below the least cards still plays alone, slowly. In a group that slowness is everyone's wait. May the
   host's card serve such a seat, or a seat with no model of its own, as a setting the host chooses? And until a card each is
   built (stage C), a party that is played, and not only proven in the harness, runs every call on the host's card: is that
   allowed for A2 and B? Your setting of 2026-11-12 is for the card that judges a ruling, so it answers neither.
   *Recommended:* yes to both, with the host shown what their card is then paying for.
7. **The 60 seconds in a beat.** Your limit is on a typed line's required calls, "from the line typed to the last required
   line shown". What does it measure when several people share a turn? Three spans can be told apart: the lines being
   collected, the close of the beat to its result committed, and the close to the passage shown. *Recommended:* the limit is
   on the close to the passage shown, on the slowest card that serves the beat, with the close to the committed result
   reported beside it; measured when the beat exists, with the largest party a card can hold shown to the host. That moves
   the start of the count from the line typed to the beat's close, because the time between is other people typing. It is a
   change to your wording and is yours to make.
8. **`#debug` in a group.** It shows the engine's working, and it unlocks acts that change the game (section 6).
   *Recommended:* `#numbers` and `#dialogue` stay each player's own, as the preferences already are in form. `#debug` becomes
   a permission of a seat that the host grants, checked where a command is admitted, and off for every seat but the host's
   until the host says otherwise.
9. **One of doc 33's questions is still open** (docs/design/33_audit_fix_plan.md:1015). Its question 47: build the
   multiplayer counts and moves ahead of M1? *Recommended:* they wait and open whichever stage comes first. That differs from
   doc 33's own recommendation ("Build now since the ratchets only shrink"), and only because doc 42's freeze came after it.
10. **A prompt that holds what its card's owner may not know.** Your rules are that calls run on each player's card and that
    private conversations inside a group are allowed. A person's reply to one player may be asked for with that person's
    memory of what another said in private, and a player's machine can read what is sent to its model. May such a call run
    on the host's card instead? *Recommended:* yes. The host's machine holds the whole save already, so nothing new is shown
    to anyone, and the person still answers with everything they know.
11. **How many characters a save may hold.** Doc 20 left it to M1: "How many characters a save may hold is M1's number, and
    the table's cap with it." Your rule is no fixed cap on players, and checklist item 5 asks that no store grows without a
    bound. Is the bound on the seats in play at one time, set by the host, with a character's row kept while they are away?
    Or on the characters a save keeps? *Recommended:* on the seats in play. The rows are kept, and the first migration's
    design says how an old row is retired.

Not asked again: the cap on what time away may credit, and the length of the window an offer waits. Both are still open in
GOALS.md and neither is needed yet.

## 9. What this replaces, and what would change at the owner's word

Nothing below is done. The owner had this doc committed alone on 2026-11-24, and asked that any change to CLAUDE.md or
GOALS.md be brought to them first. Each item below is a proposal that waits for a yes.

- **Doc 17** gains one line under its title: "Revised on 2026-11-24 by docs/design/45_multiplayer_revised.md: what is built,
  what changed, what this doc got wrong, and the order of what is left. This doc stays as the record of 2026-11-12 and of the
  owner's answers." Nothing else in it changes.
- **Doc 17's sections that no longer stand as written:** 3.4 (row versions alone); the second sentence of T1 in 3.5; 3.7's
  router by task alone (no audience); 3.8's one switch; 4.2's region lock; 4.3's "most of what is needed" (true of the output
  side) and its binding (unchecked); 3.7's recordings and 4.6's replay claim (wrong about the order, incomplete for the dice);
  2.5's sentence that every model call is prepared before its transaction opens; sections 1 and 2 whole; and section 5, which
  7.2 brings up to date.
- **GOALS.md**, if question 3 is answered yes: one decisions row holding the eight rules by name with this doc's path, and
  checklist item 8 pointing at it. The answers to the other questions go in as rows when they are given.
- **CLAUDE.md:** the line "New code takes a character id (`self.acting`), not `self.player`" gains "the rules are
  docs/design/45 section 2". Its line on the turn, "model calls before transactions (f470), never inside", is a rule for new
  calls and reads as a fact: the ratchet still lists eighteen older tasks inside. It could say so. This doc's drafts took it
  for the fact.
- **Doc 44** is not in git, and its own last line says a tracked doc does not cite it until it is approved. This doc names
  it by number in five places, as a proposal, and cites no path of it, which is all the fence on cited files reads. If that
  is more than doc 44's line allows, the five mentions come out. It goes into git on its own approval, not with this doc.
- **Not proposed:** any change to the `feature` skill or to `goals-reviewer`. The main session writes rule 1's line into each
  brief, and checklist item 8 already has the reviewer ask.
- **Noted, not for this commit:** engine/drift.py's own note says the player is never loaded, and the module loads one. Doc 33
  already plans the mend (its LONG_SAVE-16), so nothing is added here. docs/design/ROADMAP.md still gives phase 5 as "doc 08
  M1 to M5" and does not know doc 42.

## 10. Method and limits

**What I read myself.** GOALS.md's pillars, checklist and the decision rows that name multiplayer, parties, companions or time;
doc 17 whole; doc 42; the research report's candidates and recommendation; engine/actor.py whole; storage/worldtables.py whole;
storage/campaign.py for the player's row, the transaction state and the commit; engine/pulse.py's catch-up, its situations'
tick and its news; scenes/world.py for the actor's view, `player_of`, death and waking, the visitors, the talk's row, the
opening and the pulse; engine/combat.py for the first player, `who()`, the steps and the round's end; engine/obligations.py;
engine/facts.py; engine/memory.py's `keep`; engine/purse.py's `move`; the fight pane's payload; the gateway's seed; the
window's `submit`; simlib's two helpers and the tests that use a second character or a second actor; the fences' constants;
the order the groundwork's commits landed in. Every count in 4.1 that has a pattern beside it I ran. For the second review:
`operation()` and `turn()`; prepared_470's ratchet; the pulse's call for a situation; the effects' readers; the store's write
fence and its presentation entry; `move_npc`; the cataclysm's level; the consequence rules; a matter's `reopen` and `met`; the
console's gate and `hygiene.clean`; the dice's key; the replay's refusals; the bridge whole; the fight pane's builder; the
research report's reasons; and the decision rows of 2026-11-05, 2026-11-19 and 2026-11-23. For the third: the roadmap's
opening, the row of 2026-11-03 on group narration, `ATTRS` whole, the ratchet's test and `operation.legacy`, `finish_sale` at
both commits, and what f821, f822 and f827 changed.

**What only a helper read.** Every count without a pattern; the storage, process-state, world, model-layer, screen and docs
surveys beyond the lines above; the sweep of 279 commits.

**Reviewed three times.** `goals-reviewer` read the first draft against the code and the goals and found 22 things, among them one
claim that was false as worded (that no test had run two characters), cells in 2.2 that asked more of doc 42's rows than doc
42 plans, and an account of the order that leaned on words the owner did not write. Each was checked against the source and
mended.

Codex then read the second draft at 39b2355 and ran six probes of the code in isolation. Each of its findings was checked
against the source before it was taken, and nearly all held. Four statements here were false as worded and are mended: that
every model call is made before its transaction, repeated from doc 17 in three places; that a handler in scenes/ may still
say `self.player`, against CLAUDE.md's rule and the fence's count; that no rewriter reaches an engine line; and that the
owner had placed a re-record in M1. It also showed the first stage of 7.3 to be too large, the report's third reason to be
contradicted by T8, the cut by place to need more than a filter, a replay to need the order of commits, and the wire to need
a lasting outcome and an audience. Three of its points are not taken whole:

- The plan is the approved one by the owner's own description, and this doc still calls it that. What it no longer says is
  that the order was approved as a decision of its own.
- T2's two times are not wholly unsettled. T1 gives the principle, and what is missing is the rule for each read.
- Its rule for the minute of an arrival is not taken. It is a candidate for the simulation, and one of its terms, the minute
  the world has been run to, would bring back one clock for the whole world if it meant the furthest place.

`goals-reviewer` then read the third draft against the code at 39b2355 and be9f758 and found 25 things. Each was checked
against the source before it was taken, and all 25 held. Those that changed what the doc says:

- The owner's rule of 2026-11-03, that a group is told in shared third person and a player alone as "you", was nowhere in the
  doc, which treated the form of a group's lines as open. It is cited now, and question 4 asks only when.
- The order was said never to have been put to the owner. The roadmap agreed on 2026-11-10 carries it.
- "Eighteen tasks are still asked inside a transaction" was stronger than its source. The ratchet is a list kept by hand, and
  its test does not check that each task on it is still inside.
- Rule 3 said which clock a trader's day is read on while section 5 gave that to the owner, and a cell of 2.2 asked more of
  row 4b than doc 42 plans or rule 5 needs.
- The reading of f822 blamed it for a function written before it. By rule 2 as first worded it did nothing wrong, so rule 2
  and the trigger of rule 8 were widened, and 2.2 says so.
- Three things were decided that are the owner's: a word of the owner's line called "off", a host's bound on seats, and a
  recommendation on the 60 seconds that moves where the count starts. Each is now a question, or marked as a change.
- The names a failure rolls back (19 and 13) were given as all the names declared a character's view or the scene's (28 and
  21).

Rules 2 and 8 as they now read were worded after that review and have been read by nobody but me.

**What nobody checked.**

- I ran no suite and no game code: another session was building in this folder throughout. The one thing run is the fence on
  cited files (cited_files_787, which imports no game code), once, with this doc staged for its commit. The second review ran
  six probes and reports a stale copy putting rows back, the write fence open across threads, the `_SEEN` count starting
  again, the seed unmoved by a character's id, a late line taken for the next prompt, and the gate's rewrite of a note. I
  read the same lines and did not run them. Never executed by anyone: a second scene replacing a callback, or saving the
  first's visitors away; and the case of 2.2 in which a second character named as the seller is paid into the wrong purse.
- Nothing under data/runtime was read by me; it is refused to these sessions. The slot map by task is there, and 7.1 gives
  it as the second review read it.
- The counts are at 39b2355. Nine commits landed between it and be9f758 and are not in them, but for the three counts the
  status block gives. Of what the nine built, I read three features against the rules (2.2) and the other six by their
  commits' lists of files and their notes on one player.
- Docs 43 and 44 are not approved and may change.
- The Steam findings are two web searches and two of Valve's pages read through a helper, not a build.
- No rule in section 5, item 2, and no sketch in item 3, has been simulated or built.

**Sources for section 5, item 8.**

- Steamworks, ISteamNetworkingSockets: https://partner.steamgames.com/doc/api/ISteamNetworkingSockets
- Steamworks, the SDK's API overview and its flat interface: https://partner.steamgames.com/doc/sdk/api
- Steamworks, steam_api: https://partner.steamgames.com/doc/api/steam_api
- A Python package for lobbies and messages: https://awesome.ecosyste.ms/projects/github.com%2Fheatxd%2Fpy_steam_net
- The Rust wrapper's sockets: https://docs.rs/crate/steamworks/latest/source/src/networking_sockets.rs
- The Lua wrapper's sockets: https://luasteam.readthedocs.io/en/latest/auto/networkingsockets.html
