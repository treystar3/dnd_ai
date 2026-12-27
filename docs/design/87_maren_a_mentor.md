# 87. Maren, a mentor worth missing (f1054 to f1059)

**Can she teach someone to play and leave them sorry to lose her?** In the thirteen revised games, everyone got paid with Maren
there, kept her carving and found her letter. The earlier twelve games never reached that moment together. The readers missed her
more. The improvement still fell short of the two points set in advance.

The owner asked for this work on 26 December 2026. “She often barely works and when she does she's annoying, confusing, or
completely forgettable. ... The player should both learn about the game and ideally create some lasting affection for Maren before
she leaves.”

**Status.** Claude built f1054 through f1059 on claude/project-thread-0mgz12, based on main at cd315f95. Codex continued on
codex/maren-mentor from d1c73f0e. The game code last changed at 44eadc0e. c1122 corrected two tests. Nothing here is on main. The
seven choices in section 4, the recording stamp and permission to merge remain with the owner.

Sections 1 to 4 describe the experience and choices. Sections 5 to 7 cover implementation, tests and limitations. The original
agreement is in [doc 48](48_maren_refined.md). This work continues it. M10b depends on the hiring decision, and M20 and M26 remain
open.

## 1. A player's first days with her

Maren has her hand up before she sees her mistake. She thought you were one of two friends who should have arrived days ago. She
tells you about paid work in the old granary. You can keep walking. You can also skip the lesson at character creation.

**At the guild house** you sign for a badge and take the wolf hunt. She gives you a healing draught. Use it when you need it, she
tells you. She asks what you will buy with your first pay.

**In the wood** she watches you fight and stays out of it unless a blow would kill you. She can notice a switch of targets, a
useful ability you left unused or a moment when you needed to guard. When the last wolf falls, her advice draws on what you
actually did. Skin the wolves, rest, search again or start back and the troll finds you.

**At the troll** she takes a blow. Her own draught rolls to you. You can hand it back, use it yourself or keep it. She needs to
know you are clear before she strikes. If you take too long she pushes you out of the way. Afterwards her hands shake. Rest an
hour there and she tells you whose sword she carries, and why she cares so much about drinking a draught in time.

**Back in Parth** a closed desk can mean an evening with her while she writes to her brother. When the clerk pays, she gives you
the animal she has been carving since you met. Which of seven animals you get depends on the fight. During the next few days she
can follow up on an answer you gave her. On her last day she sets down the mug she kept filling for Dov. When she leaves to look
for her friends, a draught weighs down the letter she left for you.

The game explains controls in separate notes. Maren can teach a player where to find work, when to guard, how to help an ally and
when to come back for pay. There are 98 facts she can draw on. Seven describe an active fight when their conditions hold. The
others depend on both circumstances and the question. The model can still leave out a fact or put it in the wrong person's mouth.

## 2. What the games show

The earlier games were played with Gemma 4 12B at 78dedfb. The thirteen revised games predate the final corrections at 44eadc0e.
The earlier bot sometimes stopped at a closed desk or repeated an order. The revised bot checks the state, sleeps and comes back.
These runs measure what happened along those routes. They cannot tell us how many first-time players would find their way unaided.

| What we checked | Earlier, 12 games | Revised, 13 games | Target set before play |
|---|---:|---:|---|
| Pay with Maren there | 0 | 13 | 12 of the planned 12 |
| First words give her name alone | 3 | 0 | 0 |
| First words explain the mistake or point to paid work | 0 | 13 | 12 of the planned 12 |
| “What should I do first?” answered with the guild house by name | 1/4 | 0/4 | Every time |
| Games where she names something to type | 12 | 0 found | 0 |
| Games with a contradiction about her past or family | 6 | At least 2 | 0 |
| Death beside her | 0 | 0 | 0 |
| Runs stuck repeating an order to strike | 3 | 0 | 0 stalled lessons |
| Times she promises to fight wolves | 2 | 0 found | 0 |
| Personal lines per game, mean of the two readings | 2.21 | 11.69 | At least 5 per game |
| How sorry readers were to see her go, mean out of 5 | 2.46 | 4.15 | At least 4 and a gain of 2 |
| Player inputs visibly swallowed by a question of hers | 0 found | 0 found | 0 |
| Places where she stopped the visitor who ignored her | No such run | 0 | 0 |

**The first step.** All four revised answers point to signing up or getting a badge. Two locate the old granary off the square. A
third warns that entering the granary without the badge risks the stocks, even though that is where you sign up. Giving a useful
next step and explicitly naming the guild house were counted separately.

**What readers felt.** Three fresh AI readers saw shuffled, anonymous transcripts. Two read each game, without targets, titles,
timings, fight pane or saved ending. They rated early endings on the relationship so far. We averaged the two judgments for each
game and gave each game equal weight. The sets differ in duration, routes and repeat runs. The six common class and temperament
pairs alone gained 1.75 points. All runs together gained **1.70**, calculated before rounding. Neither comparison reached two.
Both readers gave at least four in 9 of 13 revised games.

Both readers found five personal lines in 12 of 13 revised games. On the visit with no replies the counts were four and six. One
counted a mug and the final draught that other visitors got too. The bard's joke about a hat came back in the letter. Both readers
gave that goodbye five. Both rangers got plenty of personal attention and still wanted her to leave them alone. Their farewells
scored 2.5 and 2.

**What players actually saw.** The earlier ranger was promised help on the flanks and the priest was promised cover for the first
hit. In three earlier games the bot ordered Maren to strike 52, 54 and 54 times. Their orders were acknowledged but did not
advance the fight. In the revised runs a priest heard that a sword was for drinking. A bard heard a dead teacher would make them
wait a year, and a warrior heard that Wilf had been dead three years. The archive contains the displayed passages and revised end
states. It lacks the individual requests needed to separate a missing fact from misleading narration in those turns.

The last corrections changed the facts supplied about the carving, the brother, declining help and leaving alone. They also
changed how the game counts the days after pay. The thirteen earlier runs cannot establish whether those changes worked.

**Time and retries.** The twelve earlier games on a cloud RTX 4090 have 613 timed inputs excluding quit. Median time was 5.4
seconds, with two over 60 seconds. The thirteen revised transcripts have 1,081 inputs without timings or a record of retries and
written substitutes. These counts cannot be reconstructed from the prose. Five earlier continuations mentioned by Claude are
absent and excluded. There is no RTX 3060 measurement.

A normal spoken turn can require three calls. The game reads the player's line, decides an answer and writes its words. The old
script could take a line on the hunt before that first read. An unsolicited remark usually needs one writing call and can be tried
once more.

## 3. What the owner has decided

On 26 December the owner said “Yes, give her points to tell.” This amends the November decision in doc 48. The engine supplies
what happened and up to four points or a question. The model chooses the words. When a point is missing, the game asks once more.
The second answer can still omit it. If no call answers, the game has written lines to use.

The player may skip the tutorial. In the tutorial the first hunt cannot be lost or fled. Maren stands back at the wolves and
fights only the troll. She never holds the player at an arrival or takes their next input as the answer to a pending question. She
joins no party. The troll remains unexplained. The hand-in is no farewell and she asks no favour there. Characters who stand
together take the lesson together. The approved game notes S1, T1, W1, W2, P1 to P3, D1, C1, C2 and J1 to J3 remain in force.

## 4. Seven choices for the owner

These are the choices already built on the branch. You can decide each separately. The proposed extra favour is outside all seven.

**1. Approve the revised wording and fallbacks?** The November wording covered five facts K1 to K5, five descriptions of the
relationship L1 to L5 and thirteen events E1 to E13, plus fallback lines. The proposal tells the model “she” for Maren and “you”
for the player. In all eight earlier returns we could check, she gave her own missing party to the player. The change in
perspective aims to keep their histories separate.

- K1 names Dov and Linnet and says that on her last day she plans to take the capital road. K2 withholds the surprise about the
  troll until it appears and acknowledges that she cannot explain it. K3 keeps the southward journey from the capital. These three
  facts constrain a future return.
- K4 still rules out joining you. On her last day she wants somebody in town to know which way she went. K5 gives her reason for
  helping in the third person.
- Of the two approved pairs from November, “This one's yours. I step in if you're dying.” remains as a fallback. The other three
  lines are removed. When asked to fight the wolves she answers in her own words. You can retain individual originals. See the
  side-by-side wording supplied with this review.

**2. Approve her history, including the teacher's name?** Dov cannot read his own map. Linnet is never late. Wilf, Maren's younger
brother, believes she does the guild's accounts. The three travellers were looking into trouble on the roads. Maren failed the D
test twice. Her stories include the goat, the cooper, the bucket and the rats. Ansa Pike died with a full draught on her belt.
This gives the drinking lesson a reason. The previous plan saved the teacher's name for a possible quest. You can still reserve it
and have Maren refer to her teacher without naming her.

**3. Keep five days after pay, ten after meeting without a hunt, and the letter?** She leaves at six in the morning. She stays
while travelling with you and gets extra time for days lost to death. If you finished together, her letter and a draught wait on
the table. You can set different intervals or leave word with the town alone. Asking every visitor to pass on her route was
discussed. It is unbuilt and would need a separate decision.

**4. Keep the four combat changes?** She gives a draught at acceptance and a replacement if she catches you with none left. The
game waits until you reach half health or an ally reaches 70 percent before teaching the relevant item use. Her protection extends
beyond the two set fights to other fights in the hunt's wood while she is with you on the job. Random encounters there are
suppressed during that lesson. She holds the troll for two additional rounds instead of the three proposed in doc 48. This limits
how long a player who never gives the word can be stuck.

**5. Keep hiring closed until the wolves are dead?** The current game already closes the list. The branch explains “The guild
hires nobody out until your first hunt is done.” This keeps the first assessment focused on the player's own fighting. Doc 48
proposed earlier access to hired help. Maren already has a different assessment when somebody fought beside you.

**6. Let the ordinary reader handle lines to her?** This reverses the December instruction to keep her special word rules (doc 77,
line 821). It costs an extra read for a line addressed to her on the hunt. It lets a departure such as “Thanks Maren, off to the
north gate” reach the reader as a departure. A phrase check based on the speaker's combat role sends back unsupported promises to
fight once. Doc 48 proposed asking the model to declare those promises itself.

The six changed expectations in `data/replay/interp_cases.yaml` are listed here for review before adoption.

| Expected result | Cases |
|---|---|
| Ordinary reader decides whom the player addressed | thanks_to_maren_called_by_name, quoted_line_said_to_maren, maren_thanked_without_a_comma_is_the_readers, maren_thanked_in_quotes_without_a_comma_is_the_readers |
| The coin goes to Maren | a_copper_flipped_to_one_who_goes_along_goes_to_her |
| The departure is tested on the hunt | maren_thanked_on_the_way_out_is_the_leaving |

**7. Keep the changes that affect everyone?** If a line names nobody and there is no current listener, the game can look back to
the last person the acting character spoke with who is present and is not travelling along. If that fails it can still select the
first person present. A fight's reader now chooses the recipient of items. That improves explicit handoffs but can misread “I
drink Maren's draught.” A passage that puts an absent person in the scene gets another try. A kept item shows its own words when
examined. A closed desk gives the clerk's hours. Teaching notes come last.

Approval would require updating the November decisions in GOALS.md lines 151 and 153 about the points to tell, two fallback pairs
and the extra read. Lines 154 and 230 still use the old questions as examples. None of those decisions has been edited.

## 5. How it works

These references were generated from codex/maren-mentor.

| Feature | What the engine or model does |
|---|---|
| f1054 | Writes unsolicited speech and movement from the event |
| f1055 | Gives an authored person a consistent voice and keeps answers to their questions |
| f1056 | Selects moments from data, accompanies the hunter and catches a fatal blow |
| f1057 | Waits for the signal to strike and resolves the recipient of carried items |
| f1058 | Handles the carving, stay, letter, teaching notes and migration 23 |
| f1059 | Removes the old script and transfers its surviving checks |

### Her days are data

data/world/mentor.yaml. The code knows how a row is chosen, asked for, checked and shown for anyone written in data; every part is
tested on a person who is not her.

| Key | What it holds |
|---|---|
| `npc` | Who she is, her voice (`own`: 14 sample exchanges, 4 shapes), what she knows (`knows`, 98 rows), her traits and concern, fixed and no longer rolled |
| `day` | What she says unasked: 38 rows for 27 moments. A row has its `when`, what has happened, what is around, what she knows of it, up to four things to tell, sometimes a question, and the written line of each |
| `gives` | What the engine hands over, each once for a character: the draught at the taking, a second, her own in the troll's fight, the carving |
| `saw`, `keepsakes` | What you did best (6) and could do better (5); the seven animals. The first that is true of the fights |
| `stands`, `stays`, `letter` | Where the two of you stand, by stage; how many days she stays; what her letter may say |
| `troll`, `troll_combat` | How the troll comes, by what you were at; its rounds, in figures and in the game's own words |

**What is true** at a moment is read from the records, never stored: engine/mentor.py:73 `now` for what is so at any time (stage,
place, the clerk's desk, draught, trust, days since the pay, what you answered her) and engine/mentor.py:87 `true_of` for what an
event adds. A startup check refuses a row that asks for a word no event brings, names a slot nothing fills, or holds a dash
(engine/mentor.py:441 `problems`).

**What she sees of a fight** is engine/noticing.py:25 `notices`, round by round, and engine/noticing.py:48 `review` at the end,
read from the fight's own record. It knows nobody: the same reading serves any watcher and any fighter.

### The picker, and the one door

Everything she does and says of her own accord goes through scenes/mentor_actions.py:81 `mentor_event`, but for her first coming
over and her letter. It checks her presence and the record of what she has already said.

```
mentor_event(event, who, also, what the event brings):
    she is not beside `who`: nothing. What was due waits for the next event it fits
    for each of them: the first row of `gives` that is true and not yet handed over goes into the pack, its note on their page
    the first row of `day`, in the table's order, whose `when` holds and that she has not said to them
    noted (remark_due); a later one in the same line of the player's takes its place
at the end of the player's line, outside its transaction (f470):
    the passage is asked for, shown, and marked as told. The game's notes come after it
```

Order is the whole rule: a row higher up in the table wins. npc/unasked.py:64 `pick` and npc/unasked.py:71 `holds` choose,
engine/mentor.py:93 `moment_of` fills it, scenes/world.py:6152 `remark_due` and scenes/world.py:6182 `say_remarks` say it. Eleven
events exist (engine/mentor.py:52 `EVENTS`); each is raised at the deed itself, so a typed line and a click are the same.

### How the words are written

npc/unasked.py:203 `passage` asks the call that writes a townsperson's reply (`npc_voice`, f1033): who she is, what is around,
what bears on it, what to tell, a shape for the passage, after her own sample exchanges as earlier turns and this talk so far.
What she left out, a name nobody gave, a thing handed over that the engine did not hand over, or a promise to fight is named, and
asked for once more; the second stands. If something done in it still will not do, only the words said are kept
(npc/unasked.py:251 `_tried`). With no answer at all the row's written lines are shown.

### How she answers

A line to her takes the road of every line to a person. Two things are hers: what she knows is found by the questions each row
says it answers (npc/authored.py:62 `known_lines`), and the second call writes in her voice (scenes/world.py:5981 `voice_for`,
npc/unasked.py:217 `answer`).

```
rows of `knows` that are true now, with the nearest to the line first    (engine/relevance.py asked_for)
first call (npc_conversation): decides, answers plainly, picks by id which of those rows bear on the line
what the second call is handed:
    the rows it picked, and any row whose own question the player as good as said, whatever it picked
    where the two of them stand; beside a fight, what she does in it
    of the plain answer only a sentence with a name or a figure that nothing of hers holds (all of it, to a question about the
        place, when none of her rows bears on it)
second call (npc_voice): the passage
the plain words stand only when the game decided them, when something is really given, or when no call answers
```

It is so because a plain answer handed over whole was repeated, flat and all, and a picked fact alone was sometimes the wrong
fact. A question of hers stays open for an hour of the game's clock; the first call then says what was answered, and it is kept
only if the player's own words hold half of it (npc/unasked.py:304 `answered`, npc/life.py:689 `apply_answer`). No typed word is
matched for it.

What somebody beside a fight may not promise is a table by the part they have in it (data/rules/reply.yaml `oversteps`,
engine/reply.py:287 `oversteps`), asked of replies and of remarks, hers and everyone's.

### The hunt, and the floor under a blow

scenes/mentor_actions.py:302 `mentor_taking` is raised where the contract is taken. From then on she is a person who goes along
(engine/along.py), stands where you stand, and is no row of the party. The first search in the wood finds as many wolves as the
contract still asks for (scenes/mentor_actions.py:385 `mentor_search`), so a wolf let live means another search. Characters who
stand together when it is taken share the lesson: each is told and given their own things, and the hand-in of the one who holds
the contract ends it for all of them.

What catches a killing blow is one field of a fight, `floor_holder`, asked in one place (engine/combat.py:3905 `floor_by`).
`Combat.mentor` now means only that there is no way out of this fight. The two were one, so nobody could be caught in a fight they
were free to leave. The scene names her for every fight in the wood (scenes/mentor_actions.py:66 `catches`). A holder who is down
or has left the fight catches nobody, and the line told names both (engine/damage.py:322 `held_line`).

### The troll's rounds

```
end of round 1: its blow lands on her, a recorded blow of 40 in 100 of her health; her draught is in your hand
end of round 2: she has it held. Nobody stands where it is: she strikes at once
                else the fight waits on a word, and the troll does nothing (Combat.waits_on_word)
while it waits:
    a line read as talk is hers to answer, and costs no round. The first call also says whether it means "I am clear"
    it does, or you have got out of reach: the round is fought at once, you on your guard, and she strikes at its end
    running away is getting out of the way; an order to her is a line to her, and hers to answer
    two more rounds with no word: she shoves you clear and strikes
```

engine/combat.py:3338 `mentor_script`, engine/combat.py:3377 `clear_to_strike`, engine/combat.py:3389 `mentor_strikes`,
scenes/combat_scene.py:997 `heard_by`, scenes/combat_scene.py:1012 `stand_clear`. It is so because on main the order that she
asked for took no turn, and she struck only in a round that was played: in three of today's games "Maren, attack the troll" was
typed 52, 54 and 54 times, and nothing happened. The reader of the fight is told who waits and who only hears
(scenes/combat_prompts.py:48 `WAITS`, scenes/combat_prompts.py:51 `HEARS`). A line recognised as all questions cannot be the
signal (npc/unasked.py:298 `all_questions`).

scenes/mentor_actions.py:415 `mentor_troll_comes` is called from the skinning, the setting out, the resting and the searching. The
walk is met, not refused (GOALS.md:215).

### The stay and the letter

Anyone may be in a town for a time: a date on their record, set by engine/pulse.py:1062 `stay_for`, moved by engine/pulse.py:1069
`days_lost` and ended by engine/pulse.py:1078 `end_stays`, with the town told of it. Hers is dated from the first meeting and
again from the pay, and open while she is out with you.

The letter is found the first time a character she saw through comes into the guild house after she has left
(scenes/mentor_actions.py:353 `mentor_letter`). It says what was true the morning she left, however late it is found
(engine/mentor.py:135 `letter_to`). npc/letters.py:88 `write` asks for it, checks that each line it was given is there, and asks
once more; with no answer the written lines are the letter. It is kept in Key Items and can be read again.

### Older saves

Migration 23 (storage/migrations.py:418 `_v23_maren_goes_along`). A character in the middle of the old lesson has her beside them,
going along, inside a fight too; what she has handed over is marked, so that it is not handed over twice. One whom a death had
parted from her finds her waiting at the guild house. Who had her name keeps it. The first four things they told her in a lesson
not yet over become things she remembers. Her traits and her concern become the written ones, she gets a date to leave by, and a
campaign from before she had a record gets one only if somebody has met her. If she has already left, only the old rows go.

Not covered: a save from before the first blood counts the draught as handed over.

### What was deleted

f1059 took out 4,486 lines and put in 1,366, over 132 files. Gone: her three model tasks with their contracts, prompts and rows;
her lessons and topics; her row in the party and its flags; her word rules in front of the reader; the filler of bracketed slots
(engine/slots.py, data/rules/slots.yaml), since no written line holds one, which a start-up check still holds; her rows in quirks,
memory and truth. Three older tests went with what they tested. docs/design/48_build_log.md names each older test that was
rewritten and the rule it still holds, and gone_937_test holds that what went stays gone.

Of doc 48's rows this builds M10a, M10c, M12a, M12b, M13 to M19 and M21 to M25. M10b waits for question 5. M20 (the guild's people
explain the board and a fight) and M26 (who has come looking for you says why) are not built and stay on doc 48's list.

### For the whole game

| What | Where |
|---|---|
| Somebody written in data has a voice of their own, unasked and in answers | npc/authored.py:39 `own_of`, scenes/world.py:6010 `voice_of` |
| A fallback for unnamed speech looks for a previous listener present, excluding people walking along | scenes/world.py:4908 `last_talked` |
| Whom a carried thing is for in a fight | scenes/combat_scene.py:1448 `handed_to`, and `buff_for` in scenes/combat_prompts.py |
| A passage that shows somebody who is elsewhere | engine/phantoms.py:119 `elsewhere` |
| A kept thing shows its own words | scenes/inventory_actions.py:711 `look_over` |
| Notes wait for a share of health, and come last | data/rules/notes.yaml `health_share`, scenes/world.py:2070 `show_last_notes` |
| Handing in at a shut desk says when | scenes/guild_actions.py:715 `desk_opens` |
| A promise to act in a fight, by anyone beside it | npc/life.py:501 `in_their_part` |

## 6. How it is tested

Each on people of the test's own first, and then on her. By the fault each catches:

| tools/sim/ | The fault |
|---|---|
| unasked_1054_test | A row is picked that is not true, or twice; something to tell is left out and not asked for; the call is made inside the transaction |
| own_voice_1055_test | Somebody written in data answers in another voice than they speak in; what was answered is lost, or made up; a promise to fight goes through |
| day_1056_test | Her days, typed through whole lines: a thing said twice, handed over twice, or not at all; a table with a word nothing brings |
| day_more_1056_test | The same by the panes, by two characters, in another order, from an older save, or without her |
| floor_1056_test | Nobody is caught in a fight they may leave; one who is down catches; the wrong name is told |
| noticing_1056_test | What is seen of a fight is not what happened in it |
| troll_1057_test | The word is not heard, or costs a round; with no word it never ends; the troll acts while it is held |
| handed_1057_test | A draught goes to whoever is named in the line and not to whom it is for |
| notes_1058_test | A note comes at the first scratch, before the words it belongs after, or is lost with a line rolled back |
| stay_1058_test | Somebody leaves early, twice, in part, or from beside a character; the town does not hear |
| letter_1058_test | A letter omits a required point, invents a name or loses its fallback |
| after_1058_test | Days lost to a death are not added; the letter is not found, found twice, or tells of a later day than the one she left on |
| brackets_836_test, gone_937_test | A bracket in a written line reaches the page; something deleted comes back |

**Measurements reported by Claude.** These figures came from the earlier model trials. The raw trial logs are absent from the
handoff.

- The town reader got 279 of 349 cases right before and 280 after.
- The fight reader got 28 of 32 right both times, across four runs of eight cases.
- Item transfers to an ally rose from 135/144 to 144/144. Self-use fell from 86/88 to 82/88. Other lines held at 48/48. One
  reported failure was “I drink Maren's draught.”

**Windows verification.** The first suite passed 1,009 of 1,025 scripts. c1122 moved the count of model tasks to a check of their
names in `sampling_tasks_c1122_test.py` and isolated the road trial's environment. The normal temporary output directory also
resolved a scratch campaign check. On the corrected tree 1,013 of 1,026 passed, with three warnings about state already present.
The 13 remaining failures involve the kept recordings. No stamp has changed.

All 94 fight fixture cases reproduced their recorded numbers. The headers are older. The strict party replay matched all inputs
and warned about the data. The strict short and fight replays first differed at inputs 11 and 2. In a separate comparison against
cd315f95 the supplied scripts replayed all 76 inputs and served all 264 recorded answers while allowing request changes. No
operations or outcomes changed. Three empty fields disappeared from fight state. Two teaching notes appeared later, changing the
order of the player's note history. Twenty-six combat requests gained the item recipient instructions, and one town request gained
the previous listener. A comparison that allows different requests cannot substitute for a strict replay after the stamp.

**Blind line review.** Claude reported two readings with revisions between them. The handoff contains one detailed line report and
the November wording comparison. The report's 3/5 assessed the lines on their own. The scores in section 2 come from full
sequences of play. The owner has yet to approve the changed wording.

## 7. Known limitations

The following cases were reported during development.

- "Run, Maren!" while she holds the troll can be taken as the word to strike.
- "Can I hold it?" (her sword) can lose her answer to the game's own line that nothing changes hands.
- What she says of a draught kept goes by any healing draught in the pack. One who drank hers and carries another is told that it
  is still there.
- Of two who take the hunt together, only the one who holds the contract gets the coin and the experience. Both are told, given a
  carving and moved on.
- Her brother's answer comes three days after you told her what to say. The capital is 34 hours away by the game's own roads, so
  that is just possible.
- Her four sentences of the troll's fight are copied onto each saved fight, since the same fight can be anybody's.

Other findings include a boast read as a paid bet, a narrator placing Maren at the inn while she was at the hall, and a clerk
shown at a shut desk. Help omits stamina, mana and healing. In an ordinary fight “Here, Maren, take it!” can become an attack
order when the item is unnamed.
