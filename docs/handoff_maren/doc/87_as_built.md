# 87. Maren, a mentor worth missing (f1054 to f1059)

The owner, 2026-12-26: "I also want a large effort to be put into fixing Maren. She often barely works and when she does she's
annoying, confusing, or completely forgettable. ... The player should both learn about the game and ideally create some lasting
affection for Maren before she leaves."

**Where it stands.** All of it is built, on the branch claude/project-thread-0mgz12, cut from main at cd315f95. None of it is on
main, and none of it goes there until the owner names it in their own typed words. "Doc 48" is the earlier design for her,
docs/design/48_maren_refined.md, which the owner approved on 2026-11-25; this one finishes it. Sections 1 to 4 are for the owner;
5 to 7 are for whoever builds on it or checks it. What she says stands in one place, data/world/mentor.yaml, and is quoted here
only where the owner has to decide.

| Part | What it is |
|---|---|
| f1054 | What somebody says when nobody has spoken to them is written as a passage of words and movement, from what they are to tell |
| f1055 | Somebody written in data answers in their own voice, from what they know; what they asked, and what was answered, is kept |
| f1056 | She goes along as herself, her days are played from a table, and she catches a character in any fight in the hunt's wood |
| f1057 | The troll's fight waits for one word; whom a carried thing is for in a fight is read, and no longer guessed from a name in the line |
| f1058 | After the pay: the carving, the days she stays, the letter; older saves come into her new days; the game's notes come last |
| f1059 | Her old script is deleted, and the older tests hold their rules by the new flow |

## 1. A player's first days with her

**She comes over by mistake.** She takes you for one of her own late party, Dov and Linnet, and is halfway across with her hand up
before she sees it. She says who she is and that there is paid work at the guild house. Six rows cover the street, a room, the
guild house, empty hands and a badge already worn.

**The hunt.** You sign, she names the wolf hunt on the board, you take it, and she puts a healing draught in your hand: it is for
drinking, not for saving. Under the first trees she tells you how a pack is looked for and asks what you will buy with the pay. In
the fight she never draws. She speaks when there is something to see: the first one down, going from one to another, an ability
left unused, never guarding, trying to run, being badly hurt with the draught still in the pack. If a blow would kill you she
catches you. Afterwards she says what you did best and what to do better, both read from the fight.

**The troll.** It comes when the skinning is done, or when you set out, rest or search on with the wolves left lying. Its blow
lands on her, and her own draught rolls to you. She gets it held and needs one word that you are clear. With none she shoves you
clear and ends it. Then she sits down, because her hands are shaking. If you rest an hour there, she tells you whose sword she
carries.

**After.** If the clerk has gone home by then, there is an evening: she is writing to her brother and asks what she should tell
him. When you are paid she gives you the bit of kindling she has been cutting at since you met. It is an animal now, one of seven,
and which one depends on how you fought. She stays five days, and comes back to what you told her. On her last day she says that
she is going to look for her party. When she has gone there is a letter, with a draught standing on it.

**What the player learns on the way,** each thing when it is needed: where paid work is, the badge, the board, that a quarry has
to be looked for, staying on one foe, guarding, using what you have, drinking in time, handing something to a friend in a fight,
skinning, resting, the clerk's hours, and that people here remember what you did. She never names a command or a panel. How a
thing is typed stays in the game's own notes, and a note now comes after her words.

**What she can be asked** is a second table of 98 rows. Each is given to the model only while it is true, and all but seven only
when your line asks for something like it: who she is, her party, the sword, the scar, how you are doing in this fight, what to do
now.

## 2. What was wrong, and what the plays say

On 2026-12-26 the game as it is on main was played on the real model: twelve new games and five taken up from a save (Library,
maren-mentor, plays; its counts.py finds the figures). The causes were three. Her first words had nothing to tell. Her character
was rolled like any townsperson's, so she was somebody else in every game and made up a past to fit. And from the taking of the
hunt on, an older script still ran her beside the newer Maren of the town.

| Counted the same way in both sets | Today, 12 new games | Now, {{the same 12, class, temper and seed}} | To pass |
|---|---|---|---|
| Games that reach the pay with her there | 0 | {{}} | 12 |
| Games whose first words from her are her name and no more | 3 | {{}} | 0 |
| Games in which her first words say why she came over, or where paid work is | 0 | {{}} | 12 |
| "What should I do first?" answered with the guild house | 1 of the 4 asked | {{}} | every one |
| Games in which she names something to type | 12 | {{}} | 0 |
| Games in which she makes up a past against her own record | 6 | {{}} | 0 |
| Games that end in a death beside her, or a lesson that stops | 0 (of the five from a save, one of each) | {{}} | 0 |
| Lines of hers in the wolf hunt that say she will fight | {{}} | {{}} | 0 (doc 48:611) |
| Things she says in a game that could only be said to this player | {{}} | {{}} | 5 or more |
| How sorry a blind reader is to see her go, 1 to 5 | {{}} | {{}} | 4 or more, and 2 above today |
| Typed lines that she took from the player | {{}} | {{}} | 0 (doc 48:610) |
| Places where she stopped the one player who ignores her | not played | {{}} | 0 (doc 48:613) |

Reported beside them, with no bar: lines that took over 60 seconds {{}}; how often a written line stood in {{}}; how many passages
were asked for twice {{}}.

**What it costs in waiting.** A line said to her takes three calls to the model: the line is read, the answer is decided, the
words are written. A townsperson's already does. On the hunt it was one, because her old script took such a line before the
reader. What she says of her own accord is one call, asked again once when something is left out. Measured {{seconds, median,
machine}}. Nobody has measured it on an RTX 3060, where it will be longer.

## 3. What the owner has decided

**She may be given points to tell** (2026-12-26, 19:21Z, "Yes, give her points to tell"). It amends doc 48's reading of "from the
engine not the script" (doc 48:48 to 60), which left lists of points out. Each moment tells her what has happened and gives her up
to four things to tell, or a question. No phrase is fixed. If she leaves one out she is asked once more, and her second answer
stands. A written line is shown only when the model does not answer.

**Kept as decided before:** she does not fight the wolves and the game says so before the first blow; she fights the troll and
nothing else; the first hunt can be neither lost nor run from; she never stops you when you arrive somewhere and holds no question
that swallows your next line; she joins no party; the troll is not explained; the hand-in is no goodbye and she asks no favour at
it; the first contract can be skipped when the character is made; characters who stand together take the lesson together. The
sentences approved for the game's own voice (S1, T1, W1, W2, P1 to P3, D1, C1, C2, J1 to J3) stand word for word.

## 4. What the owner has to decide

Seven things. Each is built the way I recommend and can be answered by itself. If all of it is as you want it, one line that says
so and names the merge is enough.

**1. May the sentences you approved for her change?** There are 23 (doc 48:285 to 325): five things she knows (K1 to K5), five on
where the two of you stand (L1 to L5), thirteen on what has happened (E1 to E13), and with them the lines for when no call answers
(doc 48:335 to 354). Why: the old ones call Maren "you" and the player "they", and the model mixed the two up. In all ten games
that came home from the hunt she gave her own late party to the player. In the new ones "she" is always Maren and "you" is always
the player. What she knows you set "as written", because these "bind her return" (doc 48:282; K1 to K3 in 632), so they need your
eye most. K1, K3, K4 and K5 stand as you wrote them, with "she" for "you". What is not the same:
- *K1, her party,* has their names now. On her last day she has another: they never came, and she is going back along the capital
  road at first light, to look for them.
- *K2, trolls.* "One in the Greywood is wrong" is told only once the troll has come, with "and she does not know why it was there"
  after it. Told before, it gave the troll away.
- *K4, joining you,* is not told on her last day, when she has another answer: somebody in Parth has to be able to say which way
  she went.
- *Your two pairs of 2026-11-25,* kept on as what she says when the model does not answer (GOALS.md:151, doc 48:356): "This one's
  yours. I step in if you're dying." is that line when the wolves come. The other three are gone. Asked to fight the wolves, she
  answers as she answers anything, knowing that they are yours.

*I recommend yes.* If no, name the ones to keep and they go back word for word. The old and the new stand side by side in the
owner's document.

**2. Is her story right?** The names are mine: **Dov** and **Linnet**, her late party; **Wilf**, her brother; **Ansa Pike**, the
woman who taught her and whose sword she carries. The brother and the woman were in the game already without names, and of the
woman it said "She does not say the woman's name" and that a later quest may tell more (data/rules/quirks.yaml:305 to 309 at
cd315f95). Now Maren tells it once, by the fire or later when she trusts you: Ansa was found dead with a full healing draught on
her belt, because she had been saving it. That is why she says that yours is for drinking. Mine too: the two failed tests for D
rank, the goat, the cooper, the bucket and the rats; that Dov cannot read his own map and Linnet has never been late; that the
three were to look into the trouble on the roads.

*I recommend yes.* The sword's story is what I most want a player to remember of her. If no, give me other names, or keep Ansa's
for your later quest: Maren then says "the woman who taught me".

**3. How does she leave?** Five days after you are paid, as doc 48:511 proposed, or ten days after her first words if you never
take the hunt. She goes at six in the morning, never from beside you, and days that you lose by dying are added. If she saw you
through to the end she leaves a letter on her table with a healing draught on it: where she went, and what she remembers of you.
It promises nothing, so a later quest with her stays free. The letter is new; no earlier design has it.

*I recommend five, ten and the letter.* If no, tell me the days, or that she is simply gone and only the town says so.

One thing is not built, because it comes near your answer that no favour is asked at the parting (doc 48:36 to 37). A reader who
had never seen her said that what was missing at the end was something she trusts you with. So, on her last day and not at the
pay: "If they come in behind me, tell them which way I went." It is no quest and nothing hangs on it. She says it already, but
only to a player who asks to come along. *I recommend adding it.*

**4. May she do this much in the fights?** Four things, each against a line of doc 48:
- *She hands you a draught when you take the hunt,* and a second only when she has had to catch you and you have nothing left. Doc
  48:128 to 129 has her do "nothing but speak and catch a blow that would kill", and 48:812 leaves the draughts to you. On main
  she throws one at the first scratch.
- *The game's two notes on using a draught wait* until you are at half your health, or an ally at 70 in 100, and do not come at
  the first scratch.
- *She catches you in every fight in the hunt's wood* from the taking until you leave it with the troll dead, and nothing else
  finds you there by chance. Doc 48 has only the two set fights. In one of today's games a player who attacked more wolves after
  the hunt died beside her.
- *She waits two rounds for your word in the troll's fight, not three* (doc 48:193). By then you have been told three times.

*I recommend yes to all four.* It teaches the one habit that keeps a new player alive, and it is what her story is about.

**5. Nobody for hire until the hunt's wolves are dead?** Doc 48:388, 436 and 483 have the hire list open during the first
contract; building that was kept for you to settle. It is shut today as well, with a sentence that is not true ("Nobody else,
while Maren is showing you the ropes."). I kept it shut and put a true sentence there: "The guild hires nobody out until your
first hunt is done."

*I recommend shut,* against doc 48: what she tells you after the wolves is about what you did, and a hired sword would do half of
it. If no, the list is open from the start; she already says something else when somebody fought beside you.

**6. May a line to her be read like a line to anyone?** On 2026-12-06 you said "Keep Maren's rows" (doc 77:821): word rules that
took a line to her before the reader, so that no model read is added while she is beside you (GOALS.md:151 and 153). f1059 deletes
them, because the old script behind them is gone. She is one of the people here, and the reader decides whom a line is for.
- *Gained:* "Thanks Maren, off to the north gate" now leaves, where you had accepted that the leaving is lost.
- *Paid:* one more read for a line to her on the hunt.
- *Doc 48:441 to 442 asks that you read the changed expectations first.* There are six (data/replay/interp_cases.yaml). In four
  the reader decides where a word rule did: thanks_to_maren_called_by_name, quoted_line_said_to_maren,
  maren_thanked_without_a_comma_is_the_readers, maren_thanked_in_quotes_without_a_comma_is_the_readers. In
  a_copper_flipped_to_one_who_goes_along_goes_to_her the copper now goes to her and not to a hire. The sixth is "Thanks Maren, off
  to the north gate", maren_thanked_on_the_way_out_is_the_leaving.
- *A promise to fight* that the game did not decide is sent back once, as you decided (GOALS.md:151). It is found by a table of
  phrases and not by the model's own declaration (doc 48:412 to 422), which adds a field to every such reply and trusts the model
  to report itself. Doc 48:611 already names a read as what replaces it.

*I recommend yes.* If no, her word rules can come back in front of the reader, without the old script.

**7. What changes for everyone, not only for her?** These came up because of her and are built for the whole game:
- A line that names nobody goes to whoever in the room you last talked with, but not to somebody who goes along with you.
- In any fight, whom a draught or another carried thing is for is what the fight's reader reads. "I toss him the draught" now goes
  to him, and "I drink the draught Bram gave me" is yours. A line that named an ally cost no read before and costs one now.
- A passage that shows somebody who is elsewhere is sent back once.
- A thing kept in Key Items, used or read, shows its own words and is never taken for something in the pack.
- Handing work in at a shut desk says when the clerk is in.
- The game's notes are the last thing on the page.

*I recommend yes.*

**If yes, these lines of GOALS.md need new words,** which I have not changed: 151 ("from the fact of what happened and from her
own record" becomes "from what has happened, what she has to tell of it, and her own record"; that the two pairs stay on as lines
for when no call answers; that no model read is added beside her), and 153 (whom a line is for beside her). Lines 154 and 230 name
her old questions as examples; she has held none since f859.

## 5. How it works

Every file and line here is of the branch.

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
event adds. A start-up check refuses a row that asks for a word no event brings, names a slot nothing fills, or holds a dash
(engine/mentor.py:441 `problems`).

**What she sees of a fight** is engine/noticing.py:25 `notices`, round by round, and engine/noticing.py:48 `review` at the end,
read from the fight's own record. It knows nobody: the same reading serves any watcher and any fighter.

### The picker, and the one door

Everything she does and says of her own accord goes through scenes/mentor_actions.py:81 `mentor_event`, but for her first coming
over and her letter. That is why nothing can come twice, or from where she is not.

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
(scenes/combat_prompts.py:48 `WAITS`, scenes/combat_prompts.py:51 `HEARS`). A line that only asks is never the word
(npc/unasked.py:298 `all_questions`).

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
| A line that names nobody is for whoever in the room you last talked with | scenes/world.py:4908 `last_talked` |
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
| letter_1058_test | A letter says what is not true, leaves a line out, or names somebody nobody gave |
| after_1058_test | Days lost to a death are not added; the letter is not found, found twice, or tells of a later day than the one she left on |
| brackets_836_test, gone_937_test | A bracket in a written line reaches the page; something deleted comes back |

**Measured on the real model:**
- *The reader in town,* 349 cases: 279 right before, 280 after.
- *The reader in a fight,* the 8 fight cases it plays, four times each: 28 of 32 before, 28 of 32 after, the same one missed.
- *Whom a draught is for in a fight:* handed to an ally 144 of 144, against 135 before; one's own 82 of 88, against 86; other
  lines 48 of 48 both times. The line that is still misread is "I drink Maren's draught".
- *The recordings,* main against the branch: the game with a party plays with no difference, the fight asks the same 62 requests,
  and the short one differs in one request on purpose (whom you last spoke to). {{repeat on the final tree}} They have to be
  stamped again, since the data changed; until then the tests that read the stamp fail.
- *The full suite:* {{final tree}}.

**Lines read blind.** Every line of hers was read by a reader who had not seen them, mended, and read again {{second reading}}
(GOALS.md:152).

## 7. Known, and left as it is

About her:
- "Run, Maren!" while she holds the troll can be taken as the word to strike.
- "Can I hold it?" (her sword) can lose her answer to the game's own line that nothing changes hands.
- What she says of a draught kept goes by any healing draught in the pack. One who drank hers and carries another is told that it
  is still there.
- Of two who take the hunt together, only the one who holds the contract gets the coin and the experience. Both are told, given a
  carving and moved on.
- Her brother's answer comes three days after you told her what to say. The capital is 34 hours away by the game's own roads, so
  that is just possible.
- Her four sentences of the troll's fight are copied onto each saved fight, since the same fight can be anybody's.

About the whole game, seen on the way and not touched: a bet is read as dice and paid at once; the clerk is shown at a desk that
is shut; the help says nothing of stamina, mana or healing; "Here, Maren, take it!", with no draught named, is still an order to
attack in an ordinary fight.
