# Doc 46: what six blind plays found, why, and how to fix it

**Status: the faults and causes are findings; the owner answered on 2026-11-24 (the section "What the owner decided") and
approved the rows of "The first hour", their order and their place ahead of card session 1. What is built is in doc 42's table,
not here.** Written 2026-11-24 on
play/faults at db7fd88, the code the six blind testers played. Each cause below was found in that code and in the games' own
records (turns, model calls, saves). Doc 42's scope is frozen: everything here is new work unless a line names the doc 42 row it
already belongs to.

## How it was played

Six Sonnet players saw only the game's page, the real model on the owner's card, saves and logs in scratch folders. The first
played freely as an impatient newcomer. The other five took the same first character and the same three situations (something
they cannot afford, someone who refuses them, the first wolf job), each by one assigned way: force, honest talk, trickery,
stealth, the surroundings. About 45 inputs each. Their claims were then checked against each game's record: about a dozen were
not borne out and are left out below. Each tester's notes, the two checks against the records, the five reports of causes, the
testers' brief and the two scripts that started each game are in docs/play/2026-11-24_blind_six/. The games' own logs and saves
(about 3 MB a game) were kept in a scratch folder only.

**The answer to the owner's question, can a player be creative:** the game understands creative lines and describes them, but
rarely makes them count. Of 18 situation attempts by an assigned way, about four ended with something real changed by that way
(a threat that got a sale, an appeal that opened the watchtower, a bleat that lured the wolves, high ground in the fight). Most
of the rest were told as done and not done, or refused. The classes below are why.

## The faults, by cause

### A. The story says it happened; the engine says it did not (15 lines, the largest class)

- **No common result reaches the narrator.** Each handler writes its own brief (scenes/world.py:3273, 3304-3340); the request
  ends with the player's whole typed line, including the parts the engine did not do. The only guard is one sentence in the
  system prompt. Theft and unlock write no ledger row; the fight writes none for a refused move.
- **Nothing checks the prose against the turn's facts.** No check compares an item claimed held or worn, a foe told dead, or a
  refused step told as done with what the engine recorded. The planned check is doc 40 part 5 and doc 42 rows 4b, 4c, 4d: all
  planned, none built, no key in data.
- **Two engine faults feed it.** (1) Two deciders contradicted each other in one turn: the theft of the breastplate was refused,
  and the act ruling for the same line made a breastplate object and wrote "the breastplate is here" (engine/ruling.py:224-231).
  The narrator got both and chose the player's wish. (2) A refused move in a fight ran an empty "free" round, and the narrator,
  given no events and the player's words, wrote a whole round of bites (services/fight.py:483, scenes/combat_scene.py:794-799).
- **A repair can drop the deed.** The reading of "ease the shutter open ... take a shortsword" was repaired to a bare `look`
  and passed, because the repair is not re-tested for the line's verbs (engine/intent_audit.py:84-96). The mentor's intercept
  also hands the narrator the whole deed it set aside (t5's knife).

**Fix.** In this order: (1) the two engine faults: no narration of a free round with no events; a ruling never makes a thing the
same line's refused step was after. (2) The repair re-tests the line's verbs, and a plan collapsed to `look` is a failed repair.
(3) Doc 42 4c: one typed result row per step, written where it is decided (done, refused, failed, not done), and the narrator
reads results only from those rows; a step with no row is told as not done. (4) Doc 42 4b and 4d: the no-model fact pass,
counted first behind its key, the 15 lines its first cases. Steps 3 and 4 are already in doc 42's plan; this asks to bring them
forward.

### B. Lines go to Maren that were meant for someone else (12 lines, four of six testers)

- **She takes the line before anyone decides who it is for, and again after.** In the turn (scenes/world.py:2587-2627) the
  mentor's intercepts run before the reader: any line wholly in quotes goes to her (scenes/mentor_actions.py:663-675), any line
  holding "maren" and a "?" goes to her (677-685; engine/mentor.py:284 is a bare substring test, so "I turn away from Maren and
  ask the smith ...?" is hers), and after the reader names the clerk or baker, a talk that names no one by name or role is turned
  back to her (331-341). The person addressed was present each time. engine/addressing.py already decides who a line speaks to,
  and combat, the party and hiring use it. Her handlers do not.
- **Her questions keep any line, and loop.** Her first four stages take every line as her answer (data/rules/questions.yaml:33-39);
  f833 lets go only "I ..." deeds at her lecture and wait, so "check my pack" and "go to the market" stayed hers, and "go" is
  claimed as going to her hall (mentor_actions.py:590). A trailing "?" in an answer counts as a question back, so "Where did you
  learn to fight?" was asked three times (452-470). Her "The hunt first. It's on the board. I'll wait." is a timer anywhere in
  town, from a pool of two lines (365-372).

**Fix** (the owner, 2026-11-24: her handlers use the game's own addressing, no model read is added, a bare command goes
through). engine/addressing.py was run over sixteen recorded lines, the twelve above and four more of the sixth tester's
(docs/play/2026-11-24_blind_six/rc_addressing.md). It is a
test of words alone, it answers nobody when no one is named, and it answers Maren for none of the sixteen. It names the right
person on four and is silent on ten. So the rule: Maren takes a line ahead of the reader only when addressing answers her; every
other line goes on to the reader, and the person the reader names stands (today her handler overrides it, mentor_actions.py:
340-341). That frees all sixteen. *Corrected 2026-11-25 (f840):* the record holds the reader's answer for five of the sixteen (t1 #8
and #10, t3 #11, t6 #13 and #15); for the other eleven no reading was recorded, because she took the line first. This doc
first said five. The eleven are in the corpus as of f840, each with the people who stood there. Addressing misses three forms for
every caller, not hers alone: a name with no comma ("Thanks Maren", "Maren help me"), a role's head word ("Clerk," for the guild
clerk), and a line that is a name and nothing more. They are mended in addressing, for the fight, the party, hiring and the
leaving alike. A person meant by a description ("you with the dented kettle") stays the reader's to find.

At her questions each stage says in data what lets it go. At her lecture, her wait and the two stages after she has given her name
(know, sure): a bare command, or any deed of the player's own. At her first two (first, proof), which ask what the player does: a
bare command or a deed of going, because "I mend things" there is the answer and no test of words tells it from a deed. Run over
the 32 lines typed at her questions in the six games, today's game is right on 22 and this rule on 27. Four of the five it leaves
with her are words to her and a deed in one line, and each says the player is going to her hall, which is where she takes them.
The fifth, "check my pack", needs "check" among the command words. Walking off at her first two stages needs an ending of its own:
today's would leave her "An armored woman" for the whole run while the engine's own lines call her Maren Holt (her name is given
only at mentor_actions.py:484). The owner, 2026-11-24: she stays a stranger and does not stop the player again, so that ending
makes no promise to come along and gives no name. A "?" in an answer is a question back only when the whole line is a question.
"go" means her hall only by the test f833 already has. Her reminder is said once a place, kept in the acting character's own
record. complex-builder; the goldens through her intercepts re-blessed with reasons.

### C. The first wolf fight reads as broken (every tester; two would quit over it)

- **Damage prints that does not land.** The floor that keeps a first hunt from killing (engine/damage.py:402-409) runs after the
  blow's figure is set and never resets it, so the pane and recap print "11 damage" at 1 health, ten rounds running, with no line
  saying the blow was turned (damage.py:275, 293-301; combat.py:1994-1999).
- **Maren stands by and the game never says so.** The troll fight enters her as a fighter (mentor_actions.py:878-885); the wolf
  fight does not (765-783). That is as the owner means it (2026-11-24: "don't let Maren fight the wolves she only enters for the
  troll"). The fault is what follows from it unsaid: "Maren, attack the wolves!" is read as the player's own attack and spends
  the turn, and nothing before the first blow tells the player the hunt is theirs alone.
- **Flee and parley are refused only after trying** (scenes/combat_scene.py:754-763).
- **Cover only works against ranged blows** (battlefield.py:313-319). Wolves bite, so "fallen timber, Cover" promised nothing.
  "Crouch behind the timber" is read as defend; choosing a zone by name is off (f828's key, for card session 1).
- **Ground prepared before a fight is not carried in.** A fight's ground is drawn from the place's family, the clock and a seed
  (battlefield_builder.py:108-115). t6's wedged log was in the place's record (an object with cover, the gap blocked) and the
  fight began on a fresh "deep wood".

**Fix.** (1) The floor honest: a held blow shows what would have landed and that she caught it, and lands 0 in the line, recap
and hover; the same for every floor. Small. (2) Maren stays out of the wolf fight, and the hunt says so before the first blow: a
line addressed to someone present who is not a fighter is that person's to answer and spends no turn, and she answers that this
one is the player's. Small to medium. (3) Flee and parley in the first hunt either allowed or refused before the attempt, the
reason shown. Small. (4) Cover says what it covers against, or gains a melee effect in data. Small. (5) A fight's ground reads
the place's objects and features. Large; a design note first; nearest plans are doc 42 5a and doc 43 section 4.

### D. The reader moves things nobody chose

- **A number out of all bounds is clamped silently.** The mender gave a rate and no length; the model answered 6000000000000000
  minutes, clamped to the job's 480 (scenes/work_actions.py:42-44): "work for an hour" became nine. Every wait of six hours or
  more becomes a sleep (world.py:4692); "wait until the lantern swings away" was read as night.
- **The audit's "no" is lost when the repair repeats the plan** (engine/intent_audit.py:284-285): the credit con bought two
  draughts though the audit said it was no purchase; "borrow his wrench" stood as theft.
- **Coin with no ware becomes a gift** (scenes/inventory_actions.py:480): the 7 silver "deposit" was booked as a gift. Nothing in
  the engine holds a deposit or credit. "Here is my guild badge" gave the key item away; the catalog has `show`.
- **The haggle and the sale choose their counterparts apart** (scenes/pastime_actions.py:96-127): the woodsman came down 5% on a
  sale booked with the smith.

**Fix.** (1) Every number the reader returns has its bounds declared once from data; out of bounds is a misread, asked or
refused, never clamped; a length the line never gives is left to the engine's default. (2) A long wait asks "sleep or wait?". (3)
The audit's no stands: an identical repair drops the step or asks. (4) A step that moves the player's goods or coin carries the
words of the line it stands for, or it is dropped; a key item is given only on a line that gives it, else shown. (5) Coin for
nothing is refused in the world's words unless the line gives it. A real deposit is a new rule beside doc 42 4h's quote, for the
owner. (6) The haggle and the sale take one counterpart.

### E. The prose itself

- **Pronouns.** The narrator gets a person's pronoun only inside a label, "(she, dwarf)", and the model copied it: "the baker:
  she, dwarf leans against his oven door". Who is who lists only the party (scenes/entities.py:87-100). The one pronoun mend
  covers party members only. Fix: every present person in who is who, the moment prompt given pronouns, one counted check.
- **Damage tags mid sentence.** The model places the figure's marker; 13 of 168 were mid sentence, 4 on a sentence saying the blow
  did no harm while the figure showed damage. Fix: a marker only last before its sentence's stop, and a counted hit/miss check
  (doc 42 4d covers part).
- **Out of place words.** A sentry's manner "salt" was given with no home, so a landlocked guard spoke of hulls; "floorboards" in a
  forest. Fix: tell the speaker where they live; a per-place list of words that do not belong.
- **Leaks.** A literal "[ability]" from an authored mentor line no code fills (data/world/mentor.yaml:122) shown twice; a narration
  with a written "\n" was thrown away for "You get it done." *Corrected 2026-11-24 (f837's review):* this doc first said a lone
  backslash had passed both gates and been read by a tester. It was never on the page. The screen's gate had removed it; the
  turn's record keeps the words as they were before that gate (engine/turnlog.py:241-245, scenes/world.py:1476-1479), and the
  check of the testers' claims read the record. So the record is not "the words as the player read them" for any rule the
  screen applies, and three ways onto the page skip the screen's gate altogether: a legendary item's description
  (ui/console.py:692), the journal (console.py:703 and the window's journal panel, scenes/world.py:2457-2461), and the data of
  a panel or a fight's pane (ui/gui/bridge.py:155-200). Not mended by f837; for the owner.
  Fix: fill the slot from the character's abilities, a data check that no shipped line holds a bare "[...]", mend "\n" instead of
  discarding the passage.
- **Prices nobody listed.** The narrator is never given the stall's wares; a chandler said thirty silver for a 6 copper candle.
  Fix: the stall's facts in the prompt, every stated sum held to a listed price (doc 42 4d, 4h; f798 never built).

## Not faults, or not as the testers said

- The step back's warning exists in the pane ("a blow from ... as you go"); the floor hid what it cost.
- "My attacks did 0 damage" were misses and a disarm with nothing to disarm.
- "Attempt: success" is the roll for the deed, not for the aim.
- A theft attempt recorded as a crime is the attempt being seen, which is right.
- Each failed act costing 30 minutes is a rule (act.yaml), and may be worth the owner's look.

## What the owner decided (2026-11-24)

1. "I agree with the first hour fixes coming first": the fixes of the first hour are built before doc 42's Phase 2, and Phase 2
   stays as it is written.
2. "don't let Maren fight the wolves she only enters for the troll": this doc's first proposal, Maren a fighter in the hunt, is
   withdrawn. She is a fighter in the troll fight only.
3. "you can leave it out for now": no model read is added to every line typed while Maren is with the player. Who a line is for
   is decided by the code's own tests. *This is my reading of the words:* they answered the question whether a model read should
   run on every such line (about a second on the 3060) or a word rule only.
4. "bare commands should go through": a bare command typed at Maren's question ("go to the market", "check my pack") is a deed
   and lets her question go. This changes the GOALS.md row of f833, which left a bare command uncovered.
5. "maren should use the same system to see if she's being addressed as the rest of the game": her handlers read the answer of
   engine/addressing.py, as the fight, the party, hiring and the leaving do. Her own tests go.
6. "Go ahead with the recommended placement": the step sits before card session 1. *My reading:* the yes covers the rows and
   their order too, which were put to the owner as one item with the placement.
7. "that's fine to ship them on": H5, H6 and H10 ship on, with no key and no paired run, though they change what the narrator is
   asked. An exception to doc 42's rule for measured changes, for these three rows only.
8. "she will stay a stranger": a player who walks off at Maren's first two questions is not given her name. She stays "An armored
   woman". *Changed by item 10:* this item first ended "and stops the player again later".
9. "agreed she shouldn't repeat herself in the guildhall": her reminder of the hunt is not said inside the guild hall.
10. "Don't have maren stop the player again they arrive somewhere, but she eventually will be used for another quest line later
    down the line": the stranger who was walked away from does not stop the player a second time. Nothing is built now for
    the later quest line; when it is planned it is a row of its own. *Not said by the owner:* whether that player can still
    meet her by their own choice ("Still for the owner", item 9).
11. "Yes add one small row for the record keeping correctly": row H11. *My reading:* the question put was one row for two
    things, the turn's record keeping what the page was given, and the three ways onto the page that skip the screen's gate
    going through it. The yes names the record, so the record is the row. The three ways are in the row as my reading and
    come out of it if the owner meant the record alone.
12. "Have a blind reviewer go over these and then revise them to be more human then try again with a blind reader": a batch
    of new lines is reviewed blind, revised, and read blind again by readers who have seen none of it, and only then goes to
    the owner. Done for this step's lines: docs/measure/2026-11-24_blind_read_first_hour_lines.md.

The owner, 2026-11-25, on the list put to them after f839, one answer to each item in its order:

13. "These new readings are good": the lines of docs/measure/2026-11-24_blind_read_first_hour_lines.md that both fresh readers
    marked human are approved, for H1, H2, H4, H8 and H9. *My reading:* the two messages that file lists as not settled are not
    approved. H1 keeps every other floor's own line as it is, and H8 says the approved limit line for a job's hours too.
14. "that's fine": row H11 holds the three ways onto the page as well as the record.
15. "yes eventually but that's outside the scope of today we're just focusing on the first hour": a player who walked off from
    Maren may meet her again one day. Nothing is built for it in this step; H4 builds the walking off only.
16. "yes approved": H7 is built to the narrower wording below. *Not asked, so not answered:* whether its first part, which
    changes what the audit is asked, ships on. By doc 42's rule it ships behind a key, off, with its keep bar written there.
17. "let's keep it as an attack for now but leave room to change this in the future": a refused ability, taming, binding or
    whole-turn movement still attacks in the player's name. H5 is whole as f838 built it. The choice is made in one place in
    the fight's round, so it can be changed there.
18. "this is going to need a larger pass on how stealing gear works": a failed theft named as done in a line that stood in part
    is not mended with two words now. It waits for that pass, which is not in doc 42.
19. "okay": the two rows drafted for GOALS.md are in it, entered 2026-11-25.
20. "the health floor is so the tutorial isn't failable": the floor stays and holds what it holds. H1 makes it honest.
21. "no the tutorial should be forced to go through the motions (think like a pokemon tutorial where you can't run)": the first
    hunt cannot be fled or talked out of. H2 refuses both before the attempt.

## The first hour: the rows

A step of its own in doc 42 (1h), ahead of card session 1 and Phase 2. One feature a row, built in the order below, each tested on
its own typed line and on one other case of its kind. Doc 45's eight rules bind each: a row that hands a character's id to a
function owes a case run with a second character's id. Every new line the player reads is reviewed blind, revised and read
blind again, and then goes to the owner, before it ships.

| | What | The class it covers | Who | Beside doc 42 |
|---|---|---|---|---|
| H10 | The leaks: the "[ability]" slot filled from the character's own abilities, and a check at startup that no shipped line holds a bare "[...]"; a lone backslash stripped; a written "\n" mended, the passage kept | Any authored slot no code fills; any stray escape in a passage | `builder` (the slot and its check); `complex-builder` (the escapes: the mend sits in the gateway) | none |
| H1 | The floor honest: a blow a floor holds lands 0 in the line, the recap and the hover, and one line says who turned it | Every floor in engine/damage.py, not the mentor's alone | `complex-builder` (the fight's recordings) | none |
| H5 | No narration of a round in which nothing happened: a refused move costs no round and shows its reason, and a free round with no events asks the model for nothing | Every refused step in a fight | `complex-builder` (the fight's round) | 4c, 4d give the general check; this removes one cause |
| H6 | A ruling never makes the thing the same line's refused step was after; the refusal's reason is told once, not the wish beside it | Every line that holds a refused step and an act the ruling reads | `complex-builder` (the ruling, operations) | 4c, 5a; this removes one cause |
| H7 | The repair keeps the deed, as narrowed by the six games' records (the owner, 2026-11-25): the audit is shown the plan whole (behind a key, off); a repair, the audit's or the world's own, that leaves a lone `look` where the first reading held none is a failed repair, and the player is asked to put it another way in words the game already has; the verb test is not run again on a repair; the audit's "no" on a repeated plan stands only where the plan takes the player's coin or another's goods, which is H9's rule | Every repaired reading, the audit's and the world's own | `complex-builder` (the one reader) | 4f rebuilds the reader later; this is its audit, kept |
| H8 | The reader's numbers bounded from data, each once: out of bounds is asked or refused, never clamped; a length the line never gave is the engine's own; a wait of six hours or more asks sleep or wait | Every number the reader returns (minutes, hours, counts, coin) | `complex-builder` (the reader's contracts) | none |
| H9 | Goods and coin move only on the line's own words: coin for nothing is refused unless the line gives it; a key item is shown, not given, unless the line gives it; the haggle and the sale take one counterpart | Every step that moves the player's goods or coin | `builder` (`complex-builder` if the sale's operation changes) | 4h builds the quote; a deposit is not built here |
| H3 | Maren takes a line ahead of the reader only when engine/addressing.py answers her; any other line goes to the reader, and the person it names stands. Her tests of a quoted line, of her name anywhere and of a talk that names no one go. Her reminder is said once a place and never in the guild hall, kept in the acting character's record. The lines addressing is silent on go in the corpus | Every line typed while she is beside the player; every intercept that asks who is spoken to | `complex-builder` (the turn; her intercepts' recordings) | 4f, 4g: the reader will feed the same one answer |
| H3b | Addressing's three missed forms, mended for every caller: a name with no comma, a role's head word, a line that is a name and nothing more. Held by every line of the six games and the corpus: none gains a wrong addressee | The fight, the party, hiring and the leaving, as well as Maren | `complex-builder` (four callers) | none |
| H4 | What lets each of Maren's questions go, said in data: a bare command at every stage; any deed of the player's own from her third stage on; a deed of going at her first two, after which she stays a stranger and does not stop the player again. One list of command words in data, the hire's test reading the same list, "check" among them. A "?" in an answer is a question back only when the whole line is one. "go" means her hall by f833's test alone | Every stage of her questions; the same test serves the sale's question | `complex-builder` (the turn's question rule) | none; changes f833's row |
| H2 | The first hunt says its rules before the first blow: Maren says she stands back; flee and parley are refused before the attempt and cost no round, the reason shown. In any fight a line addressed to someone present who is not fighting is theirs to answer and costs no round | Every fight with a bystander; every fight that forbids a way out | `complex-builder` (the fight's reading) | none |
| H11 | The turn's record keeps the words as the page was given them, after the screen's gate and not before it. The three ways onto the page that skip that gate (a legendary item's description, the journal, the data of a panel or a fight's pane) pass through it | Every passage the page shows, by every way onto it | `complex-builder` (the turn's record; the recordings' shown words) | none; every check of a play against its records rests on it |

**Order:** H10, H1, H5, H6, H7, H8, H9, then H3, H3b, H4, H2, then H11. The first seven stand alone. H2's "a line addressed to
a bystander" reads addressing as H3 and H3b leave it ("Maren help me" has no comma), so it comes last of its chain. H11
stands alone too. It is built before the step's blind play, whose claims are checked against the record.

**What the word rule will get wrong, known beforehand.** A deed told as a habit after her third stage ("I hunt beasts for coin"
typed at her lecture) lets her question go. A command whose verb is in no list stays her answer until the verb is added. A line
that is words to her and a deed of going to her hall stays hers, and she takes the player there. These are the cost of no model
read, and each can be counted from the records once built.

**H7 against the records, before it is built (2026-11-24).** Each of the row's three parts was run over the six games' own
records (docs/play/2026-11-24_blind_six/h7_counts.md): 140 lines read by the reader, 99 of them audited, 31 where the audit said
the plan did not match the line, 7 where a step could not happen. Whether stopping a line would have served the player better
than what ran is one reader's judgment of each case, listed there with the line and what the player was shown.
- *A repaired plan tested for the line's verbs again:* it would have stopped 12 lines, rightly 2. The test reads words, and
  ten of the twelve were a noun or a word inside the player's own speech ("a hand on his chest", "the rest", "the forge",
  "what gear do you sell").
- *A plan fallen to `look` is a failed repair:* 2 lines, rightly 1. "I look for the other mender" is a look. Worded as "a
  repair that puts a lone `look` where the first reading held none", it stops the one it should (the shutter and the
  shortsword) and leaves the other.
- *The audit's "no" stands when the repair repeats the plan:* 16 lines where the second reading was the first again (5 the
  record calls unchanged; 11 it calls changed though every field it shows is the same, which is not yet explained), rightly 3.
  The three are the three whose plan held a purchase or a theft the line did not ask for: "borrow his brass wrench" read as
  theft, "I take the gauntlets" and "he pays on delivery" read as buying. In the other thirteen the plan was a talk, a move
  or a wait, and it did what the line meant.
- *Found on the way.* Eleven of the audit's 31 "no"s say the plan "cuts off mid-sentence". The plan does not: the description
  the audit is shown cuts the player's speech at 80 characters (engine/intent_audit.py:243). Each cost a second reading for
  nothing. And three deeds fell to a lone `look` by the world's own plan rules with the audit never run ("I walk over to the
  quartermaster and ask what he has for sale" lost its talk): the same class by another road, which the row as worded does
  not reach.

**H7 as the owner approved it on 2026-11-25 ("yes approved"), in place of the row's first wording.** (1) The
audit is shown the plan whole. (2) A repair, the audit's or the world's own, that leaves a lone `look` where the first reading
held none is a failed repair, and the player is asked to put it another way in the words the game already has. (3) The audit's
"no" stands on a repeated plan only where the plan takes the player's coin or another's goods, which is H9's own rule and is
built there. (4) The verb test is not run again on a repair. Part 1 changes what the audit is asked. The owner was not asked
whether it ships on, so it ships behind a key, off, with its keep bar in doc 42.

**Gate proposed:** the suite green; each fault's own typed line and one other of its kind held by a test; the opening and the
first hunt played blind again by two testers, their claims checked against the records; the owner's read of the new lines.

## What stays where doc 42 has it

- **The general cure for class A** (4c's result rows, 4b's fact pass, 4d's protected step) is Phase 2, unchanged. H5 and H6
  remove two engine faults that feed the class; they are not the check.
- **The reader's framework and trade slots** (4f, 4g) are Phase 3. H3 puts "who is this line for" in one place, so 4f changes
  what feeds that place and not each handler again.
- **The quote** (4h) is Phase 3. H9 only refuses coin for nothing.
- **Not in the first hour:** a fight's ground read from the place (C5; doc 42 5a, doc 43 section 4); pronouns and words out of
  place (E); the damage marker's place in a sentence (4d covers part); prices nobody listed (4d, 4h); what cover does against a
  bite (C4).

## Still for the owner

1. *Answered 2026-11-25:* the floor is there so the tutorial cannot be failed ("What the owner decided", item 20).
2. *Answered 2026-11-25:* no. The first hunt goes through its motions (item 21).
3. Whether a deposit or credit is a rule the game should have. Not answered. H9 builds none.
4. *Answered 2026-11-24:* she does not stop the player again (item 10).
5. *Answered 2026-11-24:* yes, row H11 (item 11), and the three ways onto the page are in it (item 14).
6. *Answered 2026-11-25:* H7's narrower wording is approved (item 16).
7. The owner's read of Maren's lines that f836 changed (data/world/mentor.yaml). No sentence of hers is new; a name is now put
   where a bracket or a fixed spell stood. The caster's first lesson line: 'cast fireball at the nearest wolf' is now 'cast
   [spell] at the nearest wolf', filled with the character's own spell. The support's first lesson line: its two "[ability]"
   are now one ability aimed at a foe and one aimed at oneself. A caster with no spell to aim at a foe hears the fighter's
   lesson lines. And one sentence the model is given as a fact when asked about commands, which she then says in her own
   words: "In a fight the player can also use an ability by name, for example 'use [ability]'."
   Not answered.
8. *Answered 2026-11-25:* "You attack instead." stays for now (item 17).
9. *Answered 2026-11-25:* the stranger can be met again eventually, not in this step (item 15).
10. Three tests write into the checkout's own saves folder ("Found on the way", below). Whether to mend them now as a
    small feature of its own. Not answered.
11. A talk that names no one, while Maren is with the player (f840). The owner's words take away her test that turned such a
    talk back to her; they do not say whose it then is. Built, as my rule: it is hers when the player's last talk was to
    her; else it is the open talk's partner's; else hers when she spoke on the line just before; else it goes on as any talk
    does. What it costs: a question plainly meant for her, two or more lines after her own remark and with no talk to her
    before it, is answered by whoever the talk's own rule finds (in the review's play the tinker answered "Where would I
    find wolves?"). Whether the live reader names her for such lines is not measured, and no corpus case holds one. For
    the owner to keep or change.
12. The floor's lines as they really print (f842). Neither line was reworded; each of these is the owner's to keep or change.
    - `{attacker}` is the plain name, so the wolf's number is gone, and each held bite of a round says the sentence again. A
      round late in a hunt that is going badly reads "Maren Holt knocks the wolf's bite aside." three times running. Before,
      each line named its wolf, with a figure the health bar contradicted. The blind readers read the line once, alone.
      Keep it, say it once a round, or name the wolf.
    - The partial line is added to the recap's own, so it reads "wolf 1 attacks (bite) Ironbound Vanguard: 8 damage, 12
      absorbed. Maren Holt blocks the rest." The readers saw it without "(bite)" and "absorbed". The aside form names
      neither the one struck nor a graze, a critical or what was absorbed.
    - A heal an attacker takes from a blow (Vampiric's "drinks 24 health from the wound") still reads the blow's force, so
      it can stand beside "0 damage" where a floor held the blow: a boss's last stand, a trial of rank's deciding blow, a
      Deathless or Deathward foe; never in the first hunt. Changing it changes health, which item 20 of "What the owner
      decided" rules out for this step.
    - A blow held whole that is not its weapon's own (an ability's) keeps its own line with 0 and no sentence: no line was
      approved for it. No attacker her floor meets today strikes so.
13. H7 as it was built (f843), and what it leaves. Each is the owner's to keep or change.
    - *The world's own road is not built.* Run over the corpus, "a repair, the audit's or the world's own" stops six right
      readings and no lost deed: each is a move within a place that the world reads as a look ("I go upstairs to my room",
      "I sit by the fire", "I turn in for the night."). What is built is the audit's road, which over the six games and
      the corpus stops the shutter and the shortsword (5.16) and nothing else. To drop "or the world's own" from the
      approved wording, or to keep it and say how a move within a place is told from a lost deed.
    - *Three lines the rule does not reach, because their first reading held a look.* 4.9 "I walk over to the quartermaster
      and ask what he has for sale" lost its talk to the world's rule for a line that opens on walking (move_to_present);
      6.11 lost one the same way where the look was what the line meant; 5.22 "I creep to the corner of the alley ... and
      listen" became two looks and then one. Not this row's; no row holds them.
    - *A first reading of `other` said in looking words* ("I press my ear to the door and listen"), called wrong by the audit
      and read again as a lone look, is now asked back where the look would have been right. No recorded line does it
      (six of the 140 read lines held an `other`; none was re-read to a lone look). Whether such a first reading counts as
      holding a look.
    - *A deed the reader keeps misreading.* 5.16's reader read "the door" both times. Typed again after the question, the
      line meets the question, then "Still not sure what you mean. Try it in different words.", then the question again,
      for as long as the reader misreads it. The player is no longer told a shortsword is in the hand; they are also not
      let through.
    - *The key's keep bar* (doc 42) was written against the corpus, and the corpus cannot reach the key: the bench turns the
      audit off. The bar is amended there to what the gate script's lines can count. To confirm before its session.
14. H8 as it was built (f844), and what the reader's numbers still do. The whole list, with a line for each, is in
    docs/play/2026-11-24_blind_six/h8_counts.md, "Left, for the owner". The ones that want a decision:
    - *A job's length is not refused.* My reading in item 13, that H8 says the approved limit line for a job's hours too, is
      not built. A job's length comes from the villager's own line, so there is no line of the player's to refuse, and the
      approved line says "wait". "Nine hours of hauling" still runs eight without a word, and a job under its shortest is
      raised the same way. The player is still shown neither the pay nor the length before agreeing.
    - *Counts are still cut silently* to what is held (drop, store, take out, give, hand over), a purchase of 0 is read as
      one, and a request's count is cut after the speaker was told the uncut one. The row says "never clamped"; for
      these counts that is not yet so.
    - *A question in a line of several steps drops the rest.* "I wait six hours and then walk to the guild house" asks
      sleep or wait and the walk never happens; "I wait three hours, then walk to the guild house", typed as the answer,
      waits and drops the walk. The question rule holds one line's question, not the steps after it.
    - *The same typed line read two ways.* Read as a rest of its own (f656), "sleep until morning" by day is cut to the
      longest wait and slept; read as a wait step it is refused as too long. A bare rest by day is an hour on the first road
      and a question on the second. Which the player meets depends on what the reader returned.
    - *A room and a wait in one line.* The room is paid for before the wait's length is checked, so by day the player pays
      and is then asked how long, or refused.
    - *While "How many hours?" is open:* a deed with a sleep word in it is asked again and never runs ("I go to the inn and
      sleep"), and speech that opens on "wait" is an answer ("Wait for me, Maren, I'll be an hour" waits an hour).
    - *Six to sixteen hours awake by "wait"* heal at the rest rate; before, every span that long was a sleep.
    - *The second character's case* in the test is a pin, not doc 45 rule 8's form (the turn takes no other character's
      line yet), and the scene still holds one question slot, so the first character's line lets the second's question go.
15. H3b as it was built (f841): what the three forms still read wrongly. Each is known, counted in
    docs/play/2026-11-24_blind_six/h3b_counts.md, and left for the owner to accept or send back.
    - "Thanks Raerei, heal received" gives a heal order: the order's word opens what is said, and nothing in the words
      tells it from "heal me". So do "Thanks Raerei, healing me was great" and "Ok Raerei, heal received, now take wolf
      1": one class, an order word opening the words but used as a noun or a gerund. Every other thanks or apology that
      only mentions what a companion did gives none.
    - The hire's talk is asked about the hire alone, so "Thanks Bram, Odly, let's go" is talk with Bram, where before it
      was the reader's. And a deed in a line said to a hire is talk, as its typed-comma twin always was: "Sorry Bram, give
      me the rope", "Thanks Bram, here is your share".
    - "Hey Maren, clerk, listen" goes to the clerk alone. "Hey Maren what now", with nothing setting her name off, is not
      said to her: the reader reads it.
    - "Please guard!" is said to a guard standing there. "Stay on your toes, guard." is said to a royal guard when no
      plain guard is present. A name that is also a word speaks to a person so named when one is there ("Will.",
      "Thanks frank", "Oh grace!"). "Maren Holt." beside someone known only as "Holt" speaks to both.
    - She is reached by her name by a character she never gave it to, as f840 reads her name ("Thanks Maren" from a
      player who walked off).
    - An order to a hire that opens on a word of the list and is not one of the party's own phrases is talk with the
      hire, and no hold is made: "Okay Bram, wait here" and "Okay Bram, you stay here" are taken as talk with Bram, as
      "Bram, wait here" always was. "Hey Bram, hold back here" is the party's order still. A hire's full name alone
      ("Bram Voss.") is talk with him, where before it was the reader's.
16. H11 as it was built (f848): what a player now sees that they did not, and what it costs. Each is the owner's to
    keep or change.
    - *Gestures inside spoken blocks show again.* Since f449 the page deleted what a person does when it came inside a
      spoken block (an exchange's lines, a companion's line shown unframed, Maren's unframed fallback), while the record
      said it was shown. They are shown now, said of what the block's header calls the person: "Bram drops his sword.",
      "The guild clerk leans on the counter.", "An armored woman taps the hilt of her sword."
    - *"{name} says nothing."* (data/rules/severity.yaml silent_shown) is shown for someone silent in a spoken block who
      makes no gesture; before, a bare "Name:" with nothing under it. It is one fixed line and will repeat. It reaches a
      player for the first time, so it is the owner's to read.
    - *A spoken paragraph wholly in brackets is sent back to the model* with the reason, for every contract that writes
      someone's speech, Maren's quoted scene lines and a hire's secrets. It also refuses an honest aside written as a
      paragraph of its own ("We leave at dawn." then "(If the rain lets up.)"), at the cost of a retry; before, a
      capitalised one was silently deleted and a lowercase one shown as narration with no name. When every try is refused
      the caller's own failure path stands (nothing shown, a written fallback, "a reply did not come"). Two costs to
      weigh: a whole thread or cataclysm proposal is written again over one bracketed line, and a hire whose details are
      refused on every try keeps no details for good (as a secret too long or holding a digit already does). A night run
      counts these refusals (run.json "checked", key "bracketed").
    - *The credits read as written.* The window's home page showed one of their lines reworded by the gate ("reads what the
      player types" as "reads what you type"); the credits file is now shown as it is, in the window and the terminal.
    - *Not built:* a second character's untold lines, recovered at a load, are shown on the scene's page (a scene has one
      actor today; doc 45 section 2.3). Ids and classes the page links through `dataset` or builds into a class name are
      not seen by the handle check (every place type is one word today).
    - *Measures.* tools/page_measures.py MACHINERY reads the record's shown words, which are now the gated words: nights
      before and after f848 cannot be compared on it. The night's tally of mends no longer counts an entry recovered at a
      load.
    - *What the scan cannot see* is listed in its docstring (an output reached by a name made at run time, a channel
      handed on or kept under another name, words the page builds in JavaScript, logging). A new way onto the page of one
      of those kinds would pass unseen. Nor does the handle check see an engine id the window's data carries and the page
      never reads, or reads only to test it: the gate mended two such (the fight ground's "withdraw_step" to "withdraw step",
      the places' "ironvein_guild" to "ironvein guild"), nothing a player saw, and two older tests caught it at the first
      full suite. Those fields are declared by hand (console.HANDLES_OF); a new one would be mended unseen until a test or
      the page read it.
17. H2 as it was built (f847): the first hunt's rules, and who a line in a fight is said to. Each is the owner's to
    keep or change.
    - *Asked to fight, she refuses in any fight she stands by* at the hunt and harvest stages, in one of the two approved
      lines, "Maren, heal me" included, though she tosses draughts.
    - *Which lines count as asking her to fight.* One of the fight's order words opening what is said to her, or after a
      "you", unless the line itself shows otherwise: its object is hers ("guard your tongue"), it is a question, or its
      object is a thing the character carries ("take this draught"). No list of foe words. Known misses, all free either
      way. Refused though no ask: "Maren, take my thanks", "take a breath, I've got this", "hit me with some advice",
      "take a look at my leg", "grab a seat", "kill time with me after this", "cover for me at the guild later",
      "you shoot like my uncle", and "take this draught" with none carried. Her talk though an ask: "get the big one",
      "finish it off", "smash that one" (their verbs, or their order, are in no list).
    - *Whose a talk said to no one is, in a fight:* the rule of item 11, in the fight as outside it. In her fights a talk
      that rule gives to no one of hers, and no hire's name takes, is words at the foes and gets her line about them not
      listening, free. So "What now?" is answered by her in the hunt, where nobody else stands; said after a word to a
      townsperson standing by, it gets the line about the wolves. Never a parley: before f847 such a line in the troll
      fight rolled one, and a success would have sent the troll from the fight.
    - *Someone standing by answers and nothing changes hands:* no goods, coin or key item, no work handed in, no secret
      given up, no round and no time. What any talk moves still moves: facts and names said are learned and overheard, a
      clue goes in the journal, a situation's terms are heard, an offer is recorded, a request left without a yes is let
      go, regard and memory move, the open talk becomes theirs (so the next talk said to no one is theirs, not hers), and
      a person told to go goes. Whether the whole talk road (hand-ins, gifts, secrets) should run mid-fight is the owner's.
    - *The troll's flight shows the pane's line.* Her own line for it (data/world/mentor.yaml troll_combat.no_run) has
      never reached a player and waits to be read; troll_combat.run_fail and act_flee_blocked stay in data and code,
      reached by no road now.
    - *Her older refusals* (no_run, no_talk, the troll's no_talk) are still put in her words by the model as she says
      them; only the two new pools are shown exactly as written.
    - *Left as they were:* in "Maren, cover me while I go for the big one" the player's deed runs and her part is dropped
      without a word; "Hey Maren take the left wolf" (no comma, item 15) is the fight's reader's and spends the round; a
      parley the reader returns as an improvised act ("I throw down my sword and beg") is played as a round.
18. H9 as it was built (f845): what a player now meets, and what is not built. Each is the owner's to keep or change.
    - *Coin handed over with nothing to book it against is asked about once* (two approved wordings, "What's the 2
      silver for?"). It moves when the answer gives it whole ("Keep it.", "It's a gift.", "No, it's yours.",
      "Nothing, take it.") or a ware, a fee or a bribe takes it by its own road. Any other answer lets the question go
      and nothing moves: a no, a question back, a take-back, a hesitation, and an honest purpose too ("For the
      directions.", "He looks hungry.", "The toll."). A give typed again is asked again. Held on 145 lines that must
      not move coin: none does, and none rolls a die.
    - *A stated purpose cannot be paid by the answer.* The honest way to take one without a reader is to say it back as
      a yes or no question ("Pay the farmer 2 silver for the directions?"), which needs a line of the owner's. Until
      then it is paid by saying it is given.
    - *Deposits and credit* (item 3) are still unanswered. A deposit is asked about, then booked as given coin when the
      answer gives it, else let go; the game holds no deposit.
    - *A first line that says it gives skips the question* only on: as a gift, it's a gift, as a tip, as alms, as
      charity, as a donation, as thanks, in thanks. "Two silver for your trouble, keep it" is now asked.
    - *A key item goes only to the one it is meant for:* a job's recipient, the person the item names, or the one person
      of the named trade here when exactly one is here. To anyone else it is shown and kept, whatever the verb. Giving
      one away for good needs a yes or no line, as discard has. A guild delivery by trade needs exactly one person of
      that trade standing there.
    - *One seller for the haggle's roll and the purchase.* A person the reader names who sells other things is told
      what they sell, before any roll (decision B, mine); a person the line only mentions is not taken as the seller.
      A ware someone here sells goes before a mount or a house read from the line ("a meal for me and my pony" buys a
      meal). Lines needed: a truer refusal for a haggle over something no person sells (a mount's names the first
      seller's wares); a landed house haggle still says the agent came down while the house costs its full price.
    - *The audit's no stands on a plan that takes* (buy, commission, join_guild, train, gamble and haggle take coin,
      steal takes goods, declared on the action table). The first plan never runs. A second reading runs as changed
      when the engine can see what the no was about: the taking itself changed and the reading says why, or the taking
      is kept and the reading only adds a step the line's own words ask for ("I take a room and sleep till morning",
      the sleep missed at first). Otherwise the line is asked to be put another way: a reading that repeats the plan,
      one that corrects a step that takes nothing on the model's word alone, one that adds only what the line never
      asks for. Of the six plays' 38 audited lines five are asked back (2.15, 3.18, 4.15, 4.19, 6.21); 3.18 is an
      honest purchase on terms the game cannot book (half in labour).
    - *A coin question ends a line of several steps:* the steps after it are not done, the player is not told, and the
      turn's row does not say which ran (item 14's class). It needs a line.
    - *Word lists this adds,* against the one-reader decision, as debt for 4f: gift_words, answer_gives, answer_fillers,
      negations, no_price_words, and the bribe words' known misses ("as thanks for letting me through" is a gift).
19. H4 as it was built (f846): what a player now meets at Maren's questions. Each is the owner's to keep or change.
    - *A walk-off against "the tutorial should be forced to go through the motions"* (the owner, 2026-11-25, of the
      first hunt). H4 was approved the day before with "she will stay a stranger" and "Don't have maren stop the player
      again", and is built so. A player who walks off at her first two questions has the town, the guild (joined
      alone), the board as any member sees it (no hunt guaranteed) and its fights; they lack her lesson, her hunt, her
      draughts and the first hunt's floor, so their first fight can kill them, and they never learn her name. Two yeses
      at her third and fourth questions already skip the tutorial; the walk-off is a second way out. Whether the
      meeting too is forced is the owner's to settle; nothing is built against either answer.
    - *What a walk-off needs.* The player truly left (after the line they stand somewhere else) or said so of her ("I
      shoulder past her toward the middle of town": let by on the words, though the move then fails). A leaving with
      nowhere to go ("I leave.", "I keep walking", "I walk away") is taken on its words. A going that was refused,
      failed or rolled back leaves her question standing, asked again.
    - *A going told now walks the player off if they truly leave, an answer of that shape included:* "I go to the
      inn.", "I walk to the temple.", "I walk the north road". With anything after the way it is her answer ("I head
      to the inn most nights", "I go to the market and sell furs", "I ride south come winter"): the way is compared
      whole against the roads and places the engine knows, and no list says what may follow.
    - *Known misses on the safe side* (her question is asked again, nothing is lost): a plain going that names a second
      place or thing ("I go to the market and the temple", "I walk to the market and the notice board") is her
      answer; typed as a leaving ("I walk on to the market and the stalls") it goes. *Known leak:* a leaving with a way
      whose second thing carries a time in its two words ("I head out to the market and the stalls daily") walks the
      player off if they truly leave.
    - *A bare command goes through at her first two only when what it names is here* (a way out, a place, someone or
      something present, something carried, "my pack"), my reading of "bare commands should go through" beside the
      GOALS row's "I mend things" being her answer. "Sell swords, mostly" and "Hunt beasts for coin" are answers.
      After a command that ran and left the player where she stands she asks her question again, in her own words.
    - *The habit test is a new rule with a known error:* a deed told with a bare object ("I buy rations") is read as a
      habit and kept as her answer, one line.
    - *From her third stage on the rule is generous,* since a wrong let-go there only means she waits: any deed of the
      player's own, a gesture her list does not know included ("I scratch my head", "I look away"), and f833's "I
      listen". Whether a gesture is a deed there is the owner's.
    - *A lone gesture beside a going is let through at her first two* ("I nod and walk on toward the market"), whole
      only; a clause that does more than gesture ("and bow to the gods every morning") is her answer.
    - *"sell my hide" at her first question runs,* the sale's question replaces hers, and she approaches again once,
      from the start.
    - *Still missed of the six plays' lines:* the four that are words to her and then a going to her hall (t2#7, t2#9,
      t4#4, t4#7); she takes those players to the hall.
    - *The coin question's row* (item 18) is written in this form too: a bare command anchored here or a deed of the
      player's own lets it go, as at the sale's and the wait's questions.
    - *Word lists this adds,* against the one-reader decision, as debt for 4f: the command words (one list now, the
      hire's 61 and seven more), the habit markers and determiners, the prepositions, the going words and their pasts.

## Found on the way, not this step's

- engine/truth.py lets Maren's name pass every speech check, so a narrator or a townsperson naming her to a player who
  walked off from her (to whom she is a stranger) would not be caught. Nothing the engine writes names her to them; what the
  model writes is unchecked. A row of its own.
- data/rules/truth.yaml building_words had no word for a town's square, so "go to the market" named no place the engine
  knew. f846 adds the row (market, marketplace, market square, square), which the reader's repair reads too: a move to "the
  market" with no town named now goes to this town's square. Parth's is the world's only square, so no plan moves today.
- The tests' stand-in for the model answers "no" to every plan the audit shows it; the honest default is "matches". Six
  tests set it to agree where f845's rule would otherwise ask their line back. Moving the default re-records the goldens'
  audited lines, because layers_517 and rebless_keeps_732 re-record goldens through the stand-in. A row of its own.
- A purchase from stock buys the nearest thing when nothing matches (engine/inventory.py find is loose): "I buy the rawhide
  boots from the smith.", with no such boots in town, bought the hunter's rawhide sling for 12 copper before f845 and buys
  the smith's copper sabatons for 1320 copper with it, the named seller's stock now being searched first. A wrong thing
  either way; older than f845. A row of its own: a purchase refused when nothing in stock is the thing asked.
- Outside Maren's fights, a talk the reader aims at a person present, in a line that names no one, is turned on the closest
  foe as a parley ("Keep your head down." meant for Odo, in a plain fight in town: "Wolf 1 cannot be reasoned with"). With a
  foe that speaks it would roll. Older than f847, which closes it in her fights only (probed on 05708b8 with and without it).
- tools/sim/mentor_test.py's check of a plea to the wolf held only while her line of refusal fell on the first of her two;
  the pool rotates. f847 lets it take either.
- A test that stands in for a scene's world by a bare object goes on working only while the fight asks it nothing new:
  f847's builder first reached two of the world's readings through getattr for such stand-ins' sake; both now call the world
  directly, and the ten tests with stand-ins pass.
- A request to a model carried a broken stage direction for a speaker shown by a label: the clerk exchange's frame read
  "(the leans on the counter.)" for a clerk with no name. f848 says a gesture of a label whole, so the request now reads "(The
  guild clerk leans on the counter.)" (f848).
- Two edges of the bracket rule, known and left: a paragraph of two bracketed groups ("(laughs) (sighs)") is neither read as
  a gesture nor refused, and shows as spoken words with its brackets, as before; the refusal's reason names the gesture field
  when the contract's schema holds one anywhere, which no contract has only in an unrelated nested model today (f848).
- tools/sim/mentor_test.py fails when the folder its saves are put in has "mentor" in its path, and passes otherwise: a test
  that reads its own path (f848's third round met it).
- The game's code writes to stderr in one place, the line said when the window cannot open (ui/gui/__init__.py). In the
  terminal stderr is the page; the scan declares that one write and fails on a new one (f848).
- An order is read from an order word anywhere in what is said to a companion, where the name is set off by a typed comma:
  "Thanks, Kennard, you guarded me well" gives a guard order and "Sorry, Kennard, for not covering you" orders an attack. So
  it was before f841, which keeps its own forms from doing the same and leaves the typed comma as it was. The opening-word
  rule f841 uses could be the fight's for every addressed line; that changes lines read today and is a row of its own (f841).
- The count of where the typed line is searched (tools/line_census.py) cannot follow a reading held in a variable, so two
  callers ask addressing twice to stay counted (the fight's orders, the leaving). The census following the reading would let
  each ask once (f841).
- Words in quotes that tell someone the player is going walk the player out: '"Thanks Maren, I head out the north gate"' is
  the leaving's, as it was before f841. Whether a quoted announcement is the deed or only talk about it is not settled (f841).
- The intercept table's check at start-up (scenes/intercepts.py problems) does not check an entry's keyword arguments
  (`kw`, f841) against its method, so a misspelt one fails only at the first line that reaches it. One line against the
  method's signature would catch it at start-up (f841's fifth review).
- tools/sim/gui_test.py failed in three of the last six full runs of the suite (f836's, f840's, f842's) and passed each time
  run again alone. Each time it is the same request, not a failing check: the oversize body sent to /prefs ("an oversize body
  is 413") dies with an aborted connection (WinError 10053) while the reply's status is being read. Most likely the window's
  server refuses the body and closes before the test has finished sending it, which a loaded machine turns into an abort.
  f840's commit put it down to another worktree running the same test. That was my guess and the traceback does not bear it
  out. A small fix of its own; until then a full run cannot be trusted to come back green on the first try.
- The audit's second reading never passes the world's repairs: it is the reader's raw answer. In eleven of the six games' lines
  the second reading repeated the first, so what ran was the first reading with its repairs undone (a quoted line's trimmed
  stop back, the deal put after the word again). H9 (f845) builds the seam that sends a second reading through them (f843).
- With the key on, the audit is still not shown a step's `seek`, `wait_until`, `wait_minutes`, `count`, `checks` or `mark`. Two
  recorded "no"s had a seek the audit could not see (5.21: a search for the official, described to the audit as a bare
  "search" and called unasked). What the audit is shown of a step is a row of its own (f843).
- tools/interp_eval.py turns the audit off, live as well as offline, so no corpus case tells anything about the audit. A bench
  arm with the audit on would be a tool change of its own (f843).
- A held flurry's strikes are folded into one line (engine/martial.py, facts.fold), and the fold drops the sentence that says
  who held them. No attacker the mentor's floor meets has a flurry (f842).
- The fight's recap is one record for everyone in the fight (doc 45 section 2, rule 6), and a held blow's line now carries what
  the struck fighter's character calls Maren. A second player who knows her by name would read "An armored woman" on another's
  line. Debt for doc 45's scenes for several (f842).
- Nothing checks the narrator's prose against the figure placed after it. A held blow is still told to the narrator by its force
  ("a solid hit"), the floor's own event tells the catch, and the figure after the passage says 0 (f842; section E counts such
  mismatches and nothing enforces them).
- The check that keeps a new printer of a harm's figure honest (tools/sim/floor_figures_842_test.py) is a tripwire: it runs
  thirteen paths under a floor and flags a figure worked out inside a side harm's words, but a figure computed on the line
  before and passed in by name is not seen.
- Her setting out for the hunt takes a line whole: "I use Lightfoot Trek and then head for the Greywood" (t5 #27) became one
  move, because the test of setting out (scenes/mentor_actions.py mentor_sets_out) reads the line for a going word and the
  wood's name and nothing in it sees another step in the same line. The ability was never read.
- None of the three goldens reaches Maren: her name and "An armored woman" are in none of their replays. Her intercepts rest
  on their own tests and the corpus, and "every golden input matched" says nothing of her. A recording through the first hour
  would be a new golden.
- "The next line only" is now kept in two places: the hire who spoke last (f291) and Maren's own remark (f840). She is in no
  party while she waits in town, so the hire's register could not carry her. One register for both would be a row of its own.
- A failed theft, pick_up or unlock is still named as done in a line that stood in part ("You took the breastplate, but you
  never got to ..."): the step's done clause is said whatever came of the step. Since f839 the turn's record marks such a
  step, so it could be named truly. The owner, 2026-11-25: "this is going to need a larger pass on how stealing gear works".
  With that pass, not before.
- A scenery pick_up of a thing the law's check would refuse (armor lifted off a rack) leaves no mark for H6's guard, because a
  place may supply a small thing (a stone to throw, by the owner's Q34) and the pick_up cannot tell the two apart. Two rules
  decide what a place supplies, the theft's (plausible_object) and the act ruling's needs. They should be one rule.
- A thread's title is kept as a closure's text when its effect gives none (engine/pulse.py), and is then spoken as a clause
  on the road (scenes/road_actions.py) and in the closed road's refusal. Mending it touches the world's tick and the test of
  whether a way is closed.
- An improvisation whose effect does not take (a "disable" the foe's ward or resistance refuses, engine/combat_improv.py)
  costs the round and tells no line for the player's own step, so the narrator is handed the player's words with no result
  of theirs. It belongs to doc 42's row 4c, the result rows.
- A poison or bleed tick that does not kill is told in no round: engine/damage.py writes the harm with an empty line, so it
  is neither in the story nor in the log, and the player meets it only as a number in the pane. Telling it needs a new line.
- Three tests write into the checkout's own saves folder whatever folder they are told to use: card_profile_443_test,
  failure_kinds_516_test and layers_517_test hold paths that begin "saves/". A suite run in the owner's folder leaves their
  folders in the owner's saves. A small fix of its own.
