# 43. Combat on the ruling

A plan for the owner's approval, 2026-11-23. It is row 3d of doc 42 (docs/design/42_the_playable_hour.md): the combat plan
doc 41 found missing, written as doc 39's fights group and replacing doc 28's Part B outline. **Nothing in it is built, and it
adds nothing to doc 42's frozen scope:** whether any of it is built inside the hour or in the milestone after is the owner's
to decide when this is read (doc 42, question 10).

**Every claim about the code here was read by a read-only helper on 2026-11-23 and not read again by me.** Doc 42's first
draft was wrong in four places a build would have found late, so each feature's brief is checked against the code when it is
written, and this page is not to be trusted over the code.

## In a line

A creative act in a fight is ruled the way one outside a fight is. The model says what in the fight the act uses and what it
would do, from closed lists the engine offers. The engine sets the odds, rolls on the fight's own dice, meets the target's
resistance, and applies changes that are the fight's own statuses and positions. Today's eight effects stop being the box an
act is squeezed into and become the first eight rows of a table an act can reach.

## What the code does today

**An improvised act in a fight (engine/combat_improv.py).**
- **Eight effects,** in data (data/rules/combat.yaml `improv`): read an opening, break away, gain position, make cover,
  distract, force a move, disable, damage. One die on the fight's dice, base 60 moved by the better of dexterity and
  intelligence and by the effect's own shift, between 10 and 90. The whole action is spent.
- **The model does not choose the effect.** The fight's reading (CombatIntent) returns `kind: other`, a target and a summary.
  The scene then picks the effect by embeddings over the eight descriptions, falling back to word matching, falling back to
  "distract" (scenes/combat_scene.py:133 to 144, 721). Whatever the player typed becomes one of the eight.
- **Nothing about the creature matters.** No tag, size, sense or kind is read. Sand in the eyes of a thing with no eyes, fire
  shown to a beast, a net over something huge: all the same roll. The bestiary has no field that could say otherwise: its 577
  entries hold category, family, size and scores, and no tags, senses, immunities or parts.
- **Nothing the character carries or the scene holds matters.** A fight has no list of things. A lit torch is a word.
- **Most of the fight's 30 statuses cannot be reached.** "Blind", "net" and "pin" all read as disable, which is slowed. An
  improvisation can never blind, burn, frighten, tangle or light up a hider, though each status exists and has rules.
- **The ground matters a little:** making cover and bringing the surroundings down want a zone with the right tag, at minus
  20 without it; gaining position looks for high ground.
- **Controls meet resistance** (f569): force a move and disable go through the fight's contest, with diminishing returns.
- **No cap, no cooldown, no cost beyond the action, and no reuse rule.**
- **An improvised round costs no model call of its own** today: the reading and the round's passage, as any round.

**The act's ruling outside a fight (engine/act.py).**
- One call (`act_ruling`), its answer about 260 tokens: sense (yes, at a cost, no), what it uses (codes from the targets
  offered), what check and how hard, up to eight changes each landing on a target, and what a failure costs. A ruling is kept
  per character so asking again does not roll again.
- **It has no target for a fighter, a foe or a zone,** and data/rules/changes.yaml says in its own header that the fight's
  changes "come with the fight (phase 4)". An object's tags are read only as "has any", never by value.
- GOALS.md already holds the law for it (the row of 2026-11-11): an improvised act's strong success may match an ability's
  strength only when something real in the scene enables it, otherwise one tier weaker, and a control still meets the
  target's resistance.

**The round's time.** A round is two calls, the reading (about 60 tokens) and the passage (about 220). Recorded rounds
estimate 13 to 39 seconds on the minimum card's profile, itself scaled from another card. A ruling of 260 tokens is about
8 seconds of answer there before its prompt. The limit is 60.

**Nothing models it.** The automatic player and tools/balance.py never improvise, so no danger figure includes an
improvised act. No recorded fight holds one. No test is named for the fight reading's grammar.

## The design

### 1. One call, not three (doc 41's question, priced)

Doc 02 kept a fight's time by one merged call that reads and rules; doc 39 makes them two, the front door and then the
ruling. Three ways, with the price of each on the minimum card's profile:

| | What a creative round asks | Added to that round | Risk |
|---|---|---|---|
| A third call | the reading, the act's ruling as it is outside a fight, the passage | about 8 to 11 seconds; a round that estimates 39 today passes 47 before any retry | the limit, on the card that matters |
| A small ruling of its own | the reading, a ruling cut to what a fight needs (about 50 tokens), the passage | about 2 to 3 seconds | two contracts to keep |
| **The reading rules (recommended)** | the reading, with four more fields offered only when its kind is "other", then the passage | under 2 seconds of answer, and a longer prompt every round (the things and their tags) | the reading of ordinary lines may fall as its contract widens |

**Recommended: the reading rules.** A fight's ruling is far smaller than the world's: one act, one target, at most two things
used, one thing it would do. The fields are in the answer's grammar only for "other", so a plain attack's answer is as long as
today's. The risk is real and is measured: doc 42's 3a adds a fight's lines to the reading corpus, and this change ships
behind a key and is kept by them.

**The fields, each a closed list the engine builds for this fighter this round:**
- `uses`: up to two codes, from the things this character carries that are of use in a fight, the things lying here, and the
  ground (the zone they stand in and those beside it).
- `on`: one code, a fighter or a zone.
- `does`: one word from the fight's effects (section 2).
- Nothing else. No difficulty and no free text beyond today's summary.

**The engine sets how hard it is, not the model.** Outside a fight the model names easy, fair or hard. In a fight the odds
come from the effect's row, what was used and what the target is. Balance stays in data, and the answer stays short.

### 2. The fight's effects: a table in data, not eight branches in code

One row for each thing an improvised act can do. A row says:
- the status or the position it gives, from the fight's own (the 30 statuses, the position tags, a move between zones), at
  each degree of success;
- whether it meets the target's resistance (every control does);
- its shift to the odds;
- **what enables it at full strength:** a tag of a thing used, a tag of the ground, a state of the target;
- **what a creature's nature does to it:** cannot work, works less, works more.

The eight effects are the first eight rows and behave exactly as today, which a test holds before anything is added. New
rows then reach what no improvisation can reach now. Each is content and numbers for the owner to read:

| A row to add | The status it reaches | Enabled by | Nature |
|---|---|---|---|
| blind it | blinded | sand, dust, ash, a bright light | nothing on a creature without sight |
| set it alight | burning | a light source or flame, and something that burns | more on what fears fire; nothing on what does not burn |
| frighten it | frightened | fire, a great noise, a show of force | nothing on the fearless and the mindless |
| snare it | tangled, or grappled | a net, rope, a cloak, undergrowth | less on the huge; nothing on what has no body to hold |
| show it up | illuminated | a light source | only matters for what hides |
| befuddle it | befuddled | a song, a trick of voice or light | nothing on the mindless |

**The law holds by construction** (GOALS.md's row): with nothing real enabling it, a row gives its weaker tier and a strong
success counts as a success; a control meets the contest and its diminishing returns as today; every status lands through
the one place statuses land, so every floor and every immunity that exists still holds.

**A stun stays out of reach.** The code's own note says an improvisation is "never a stun", and knocking a foe prone, which
force a move can already do, loses it a turn and cancels its wound-up blow. That is the edge of the law today, and it is the
owner's line to move or keep (question 4).

### 3. What a creature is, in data

The table's last column needs something to read, and the bestiary has nothing. Two ways:
- **Traits by kind (recommended):** a small table in data from category, family and size to a handful of traits (sightless,
  mindless, fearless, bodiless, flier, fears fire, does not burn, huge), with an override for a single creature. Forty-eight
  families and a dozen categories, not 577 entries. Some of it exists scattered already: a family's `fearless`, the legendary
  gifts that refuse fear or a knockdown.
- **Tags on every creature** (doc 02's plan, never built): truer, and 577 entries of content before the first act changes.

Traits are checked at startup, shown in the creature's line of the pane where the character would know them, and are the
only new description of a creature this plan writes.

### 4. The things and the ground an act can use

- **The fight offers them as codes,** as the world's targets are offered (`targets.targets_for`, which doc 42's 4a extends):
  what the acting character carries that has a use in a fight, what lies in the place, and the zones. A fight's fighters and
  zones are the fight's own state and are offered from it, not copied into the world's list.
- **Tags are read by value.** The act's ruling today asks only whether a thing has any tag. Here "flammable", "light source",
  "heavy", "sharp" and the zone's tags are what a row's "enabled by" matches.
- **A thing used may be spent.** Sand is thrown, a torch is dropped, a net is left on the foe. The row says which, and the
  item's row of the turn's record (doc 42, 4c) is written.
- **A thing the passage mentioned and the fight does not hold** is doc 42's step 5 and not built here: in a fight it is
  refused in the world's words until that step is kept.

### 5. Odds, dice, and asking again

- **Odds:** the shared formula both paths already use (f568), with the row's shift, plus the shift for being enabled, minus
  what nature takes.
- **Dice:** the fight's own, as now.
- **The same act again is not asked again.** A ruling is kept for the fight per character, keyed by the act's words, what it
  used and what it was aimed at, so a repeat costs no call. This is the world's reuse rule, with a fight's key.
- **Whether a trick wears thin** on a foe that has seen it is a new rule and a question (5), not assumed here.

### 6. What the round records

The act's result is written as facts of the round through doc 42's 2a writer: what was tried, with what, the degree, what
landed and what was refused and why (its nature, its resistance). The recap shows it; the round's passage is told from it and
checked against it. Doc 40's round checks, parked "after Part B", can be planned on this.

### 7. Balance, measured before it is kept

- The automatic player gains an arm that improvises, with and without something enabling it, so tools/balance.py and the
  danger estimate can price an act for the first time.
- **The bar it is kept by** (proposed): over the balance scenarios, an improvised act with nothing enabling it is worth less
  than the best ability the same character has; with something enabling it, no more than that ability. And on the fight's
  corpus lines, the reading with the key on reads ordinary lines as well as with it off, with no kind down by more than two
  cases.

### 8. Multiplayer

Every act, ruling, kept ruling and trait shown is the acting fighter's and keyed by character id. Nothing here assumes one
player in a fight.

## What is not in this plan

Named so they are not thought planned: an aimed attack and a creature's parts (doc 28's B2); removing engine/world_improv.py,
which the act's ruling outside a fight still leans on; the road's hazards on the old ruling; the fight's prose and its
exemplar pool; the round's other checks. Each waits on this plan's first features and wants a note of its own.

## The order of work, if approved

Numbers are taken at build time. Every change to what the model is asked ships behind a key in data, off, with its keep bar
written here before it is measured, as doc 42 requires.

| | Feature | Who | Card |
|---|---|---|---|
| C1 | The eight effects as rows of the fight's effects table; the code reads the rows; no outcome changes | `complex-builder` | no |
| C2 | A creature's traits by category, family and size, with overrides; checked at startup; for the owner's reading | `builder` | no |
| C3 | What a fight offers an act: carried things of use, things here, zones and fighters, as codes, tags by value | `complex-builder` | no |
| C4 | The reading rules: `uses`, `on`, `does` for "other", behind its key; with the key off, today's choice by embeddings | `complex-builder` (the fight's reading; its recorded requests) | off against on |
| C5 | The new rows (blind, alight, frighten, snare, show up, befuddle), each with its numbers and lines for the owner | `builder` | in C4's run |
| C6 | A kept ruling within a fight; the automatic player's improvising arm; tools/balance.py prices an act | `builder` | no |
| C7 | A recorded fight with an improvisation; its round's time on the profile | `complex-builder` | yes |
| C8 | When kept: the choice by embeddings and by words removed, with the key | `complex-builder` | no |

C1 to C3 change nothing a player sees. The smallest thing a player would feel is C1 to C5.

## What I think, plainly

- **This is the part of the owner's definition of fun that doc 42 does not reach,** and it is not small: eight features, five
  of them for `complex-builder`, plus a table of content for 48 families.
- **The recommended shape trades truth for time.** A ruling of three short fields cannot say "yes, but it costs you the
  torch and the wolf is only startled". It can say what was used, on whom, to do what, and the table says the rest. That is
  less free than the world's ruling. It is what fits a round on a 3060.
- **"Creativity is the only boundary" will still have a boundary here:** the rows of the table. An act that fits no row
  falls to the nearest one, as today it falls to distract. The table can grow in data; it is still a table.
- **The reading is the risk.** A fight's reading has no baseline at all today. Widening its contract before that baseline
  exists would be building blind, so nothing here should start before doc 42's session 1.
- **My recommendation on when:** not inside the hour as approved. Doc 42 is about thirty features and frozen. Decide at the
  gate after your own play that follows doc 42's step 4: if fights are what fails the hour's test, C1 to C5 is the slice to
  add; if trade and the scene's things carry it, this is the milestone after.

## Questions only the owner can answer

1. **When.** Inside the hour (a change to doc 42's frozen scope, at a gate), or the milestone after? Recommended: decide after
   your play that follows doc 42's step 4.
2. **One call or more.** The reading rules, with three short fields (recommended), a small ruling of its own, or the world's
   ruling as a third call?
3. **A creature's nature:** traits by category, family and size with overrides (recommended), or tags on every creature?
4. **How far an improvisation may reach.** Which statuses, and at what tier against an ability's. Does knocking a foe prone
   stay within reach, given it loses a turn and cancels a wound-up blow? Recommended: the six rows above, each one tier under
   the ability that does the same unless something real enables it; prone stays as it is; a stun stays out.
5. **Does a trick wear thin** on a foe that has seen it this fight? Recommended: yes, a shift in data for each repeat on the
   same foe, on top of the contest's own diminishing returns.
6. **Who sets how hard it is in a fight:** the engine from the row (recommended), or the model as outside a fight?
7. **Aimed attacks and parts** (doc 28's B2): left out of this plan (recommended), or wanted with it?

## Where the docs and the code disagree, found while reading

Not fixed here; listed so they are not lost.
- Doc 28 cites the improvising branch at scenes/combat_scene.py:679; it is at 721.
- Docs 01 and 02 say improvised controls skip the contest; f569 added it.
- engine/combat_improv.py's own note says "never a stun"; force a move can knock a foe prone.
- Doc 02's action tags file, the bestiary fields it names and its fast path were never built.
- Doc 40 cites the fight's prompts under llm/; the file is scenes/combat_prompts.py.
