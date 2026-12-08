# Misreadings and engine faults in one AI-tester play log (open road, 2026-12-06)

**Status: notes for the session fixing the c248 engine faults; nothing approved or built.** Written 2026-12-06 on
claude/trial-62. The owner asked for a review of this log and said "Yes, pass them on" to sending the findings to that
session. Which of these become features, and in what order, is the owner's to rule.

Marks: `[read]` read in the log or turn records, `[measured]` counted from them, `[mine]` my judgment.

## The log and how it was read

- Source, read only: C:/Users/tstil/.codex/scratch/meravia-logstyle-20261206-33879/open-road/ (full-log.txt, the game's
  logs/turns.jsonl, and inputs.jsonl, which records the tester's own intent for every typed line).
- An AI tester (Codex) playing Nella, level 20, on the trial worktree (codex/trial-62 at b69da3c) with the live model
  `[read: play.py]`. 220 turns: 124 read by the reader, 83 combat lines (68 plain "attack X"), 9 # commands
  `[measured]`.
- Method: each typed line set beside the tester's intent and the reader's raw and final plan, repairs, audit and fate,
  then the doubtful ones checked against the game's printed output and purse lines `[read]`.
- Read fine: travel, "buy eight healing draughts" (count right), store, give the mace, accept contracts, choose a lesson
  by number, draughts given mid-fight, "Naelen, guard Cedwick", "Naelen, use Crushing Blow".

## The fifteen cases, worst first

| Typed line | What happened `[read]` | Where it broke `[mine]` |
|---|---|---|
| "Three loaves at twelve copper each, please. One apiece for me, Liasaria, and Cedwick. I pay the baker." | Read as buy trail_ration x3. The audit refused (loaves are not trail rations); the baker asked "You're looking to buy three loaves for your group, or were you asking for something else?" The tester's next line, "go to the guild house", was taken as the answer: the turn record joins the two lines, the game paid 51 copper for three trail rations, left them on the ground (pack full) and walked away. The passage said the baker handed over three loaves for thirty copper. | Reader (wrong ware); then an unrelated next line accepted as yes to a refused purchase; prose and receipt disagree |
| "I give the laborer five silver to pay a wheelwright. I can afford it, and the staff won't bear that cart." | Read as talk plus other. The game printed "five silver coins: (from your coin purse)" and "She accepts the five silver coins", and the laborer "is grateful now". The purse read 2 gold 66 silver 88 copper before and after `[measured: the purse line of every turn from the Grey Mountains road to Ironvein]`. | Reader (give read as an improvised act); prose says coin moved, the purse says not |
| "light my torch and enter floor one of the Deep Lair" | The passage: "The pitch-soaked brand flares to life". audit_fix dropped the delve. "go down to floor 1" and every chamber of all six floors then printed "It's pitch black down here and you carry no light ... (-20)". | Engine: using the torch gives no light (c248 R01-k016 saw the torch consumed with no effect); a repair dropped a requested step |
| "harvest the reef shark for its teeth" | Read as search seek="Reef Shark" with a mark "harvested the reef shark's teeth": "Remembered here: harvested the reef shark's teeth"; no teeth in the pack; the passage invented four armed hunters who then vanish from play. | Reader (harvest read as search); prose invents people |
| "we travel to the guild house in Parth to report the reef sharks" | Read as look wait_until="before dawn" plus move guild_house; the move's fate is not_started. The party stayed in the Tidepool Caves. | Reader (invented step); the travel never ran |
| "Cedwick, focus your healing on Liasaria." (in a fight) | "You tell Cedwick to attack the master of the Deep Lair." | Combat reading (order reversed) |
| "try to tame the saber-toothed tiger" (in a fight) | "You have no gift for binding wild creatures. You attack instead." | Engine: an impossible act becomes a different act instead of a refusal (pillar 2: refused in the world's voice) |
| "search the abandoned nesting ledges for loose griffon down. collect any shed feathers i can actually find" | Read as search seek="Pegasus" (twice, merged). The passage says Nella plucks a handful of plumes; nothing reached the pack. | Reader (wrong thing sought); prose claims a find |
| "I ask the land agent what that house near the water would cost. Is there a place here I could settle with my companions?" | Talk to ista_salhurst, the furs-clad tracker. The audit said it addressed the tracker instead of the land agent; "the compare said no and the second reading repeated the first; it runs". | Reader (wrong person); the audit's objection overridden |
| "i take the E contract to bring four griffon down" | accept_quest "Hunt 5 mummies in the Hollow Barrows"; refused only because the clerk was out. | Reader (wrong contract) |
| "hire Naelen Yorke" | Talk to Liasaria: "If he can hold his ground ... we should take him." No hire; the tester pressed the board's Hire button later. | Reader (hire read as talk to a companion) |
| "use Field Salvage on my old bronze helm" | use item="bronze helm": "bronze helm can't be used like that." | Reader (ability read as use) |
| "I move to the squeeze between pillars and fire my bow at the griffon from there." (in a fight) | "You look for higher ground, but this place offers none." No move, no shot. "a squeeze between pillars" was a listed zone. | Combat reading |
| "travel to the Deep Lair", then "Yes, the Deep Lair beneath the Grey Mountains. We travel to its entrance together." | The game asked "Do you mean to journey toward the Deep Lair beneath the Grey Mountains ...?"; the yes was read as talk to Liasaria plus move to grey_mountains (the region), so the party went by Ironvein. | Reader (an answer read as a new line) |
| "i throw a piece of wolf meat well away from the cart and walk on while the wolves go for it" (in a fight) | The throw was ruled a disable that worked; the fight carried on and the companions killed the wolf; "walk on" was lost. | Combat ruling |

## Patterns `[mine]`

- **The passage says what the game did not do:** loaves for thirty copper, five silver handed over, a lit torch, shark
  teeth, griffon plumes. Pillar 1 (prose and state agree) fails in five of the fifteen.
- **The wrong kind of act**, as c250 step 2 found: harvest read as search, give as talk, hire as talk, an ability as use.
- **Invented talk to a companion or bystander** that nobody addressed: seven lines (the innkeeper, Liasaria four
  times, a guard); the audit removed most; "hunt reef sharks by the lip of the second beach" kept one (Liasaria
  answered an order no one gave).
- **Clock times:** "wait until 9 am" became wait_until "dawn" once and "morning" once.
- **Harmless today:** "go on to the next chamber" carried invented dungeon names (dungeon_hollow_barrows,
  dungeon_sunken_vaults, deep_lair ...) as the delve destination; the engine ignored them. It would bite if delve ever
  honoured a destination.

## For the engine-fault work

- **Overlaps with the c248 notes (engine_faults_c248.md beside this file):** the torch with no effect (fault 6, the
  narrator facts); a repair dropping a requested step (fault 3, the repairs).
- **New, by kind of fault, each to be ruled by the owner:**
  1. An unrelated next line taken as yes to a purchase the audit had refused (the bread). It joins the pending line to
     the new one and runs both.
  2. A coin gift that the passage reports but the purse never makes (the five silver): a give ruled as an improvised
     act moves no coin, yet its facts say it did.
  3. An impossible act swapped for a different act (tame becomes attack) instead of a refusal.
- **A data point for f887 (removing repairs):** in this log the `narrated_talk` repair helped once. On "I use
  Pathfinder's Sight to find a way round the salt slump. I mark the firm path for the next cart." it removed an
  invented talk to Liasaria (before: ability other talk:hire:0-0; after: ability other). On two other lines it fired
  and changed nothing. c250 found it added harm on 8 of the 12 reads it touched with the game's reader; this one case
  does not change that count, but it is a case of its kind worth a test if the rule goes.
- **Limits:** one run; an AI tester's lines with known intents; my reading of each case. The deal card (doc 76) would
  have shown "trail ration x3, 51 copper" before anything was paid in the bread case.
