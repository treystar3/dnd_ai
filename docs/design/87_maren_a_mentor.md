# 87. Maren, a mentor worth missing (f1054 to f1059)

The owner, 2026-12-26: "I also want a large effort to be put into fixing Maren. She often barely works and when she does she's
annoying, confusing, or completely forgettable. ... making Maren an interesting character that's a good mentor for the player as the
initial person to act as the games tutorial. The player should both learn about the game and ideally create some lasting affection for
Maren before she leaves."

This finishes what docs/design/48 began, goes back on some of it (each place is named here), and adds what it did not have: a voice of her
own, things she notices about the player, and a reason to remember her. It is being built on the branch claude/project-thread-0mgz12
while the owner reads. Nothing of it is on main until the owner names it in typed words.

## What the owner decides

1. **She is given things to tell.** Doc 48 (lines 48 to 59) took her lists of points away, because they were "the script under another
   name", and said what it cost: "She may meet a newcomer and never mention the guild hall." It cost more than that. Handed the fact and
   nothing else, she had nothing to say: in about half of fifteen plays her first words were "Maren Holt." and no more. Now each moment
   names one to four things to tell, and the model finds the words, in her voice. If it leaves one out it is asked once more, and its
   second answer stands whatever it says (GOALS.md:166). *If no:* the things to tell go, and the game's own notes teach alone, as now.
2. **Sentences you approved change.** Every one is below, as you approved it and as it becomes.
3. **The names are mine:** Dov and Linnet, her late party; Wilf, her brother; Ansa Pike, who had her sword before her. *If no:* say
   others. They stand in one data file.
4. **How long she stays.** Five days from the hand-in, as doc 48 proposed, and ten from the day she first speaks to you if you never take
   the hunt. She goes at six in the morning, never while she stands beside you.
5. **Her healing draught comes before the fight,** not at the first blood.
6. **She catches you in any fight in the wood while she is along.** Today only in the first: a second pack there can kill you with her
   standing beside you.
7. **She leaves a letter,** and a draught standing on it. It says only where she went, and promises nothing, so your later quest line is
   free.

## What is wrong with her today

Fifteen openings were played on the real model on 2026-12-26 (main 78dedfb, five temperaments, eleven classes) and read by hand.

1. **Half of her never got rebuilt.** Up to the taking of the hunt she is a person of the world (doc 48, M1 to M9). From the taking on,
   the old scripted flow runs: her record is taken out of the world (scenes/mentor_actions.py:501), a party row stands in for her (220),
   and three old speech tasks write her lines.
2. **She is a different person every campaign.** Her traits are rolled like a townsperson's: she came out lazy, cowardly, envious. She
   made up a past to fit ("Lots of years spent hauling timber", "family back in Parth").
3. **Her first words are often nothing** (decision 1).
4. **She lectures.** Walls of text that name commands and panels, beside a game note that says the same (f847's first-time notes do
   this now). In the fight she tells the player what to type.
5. **She teaches from a script, not from what the player did.** The same lines whoever fights and however it goes.
6. **The lesson can break or be lost.** After the wolves, "attack the wolf" starts a second pack with no floor under the player, who can
   die. "Skin the wolves" read as a search means the troll never comes. In the troll fight the order she asks for does nothing until
   the player also acts.
7. **She leaves before the end.** Every play got back after 18:00, when the clerk has gone home. She said goodbye at the edge of town and
   was gone, so nobody was there when the contract was handed in. Asked "Will I see you again?", the game answered "The words fall into
   the thick mist without meeting an ear."

## What a player meets instead

The lines quoted here were written by the game's own model (Gemma 4 12B) from the rows of this plan, not by me.

- **She comes over by mistake.** "I thought you were with Dov and Linnet. They're days late. I've looked at every cart that's come
  through that turn, and it was just turnips every time." She stops and lets her hand drop to her side. "I'm Maren Holt. If you're looking
  for a job, the guild house is at the old granary off the square. They sign anyone up."
- **She got to A rank by being bad at this for years,** and says so. "My first contract was rats in a cellar. The rats won."
- **She gives you a healing draught as you take the hunt:** "It's for drinking, not for saving."
- **Under the first trees,** cutting at a bit of kindling, she teaches tracking in a line, and asks what the first thing is you will buy
  when you are paid. She remembers the answer. (On the walk itself she says nothing unless you speak to her.)
- **In the fight she says only words, few of them, and only about what you are doing.** "Stay on one till it drops. I did that same thing
  on my first three. All three bit me." "Use Brutal Strike, Rook. I kept my own best stroke back a whole year for a moment that never came."
- **After it she tells you what you did best and what nearly cost you,** taken from the fight's own record, and stands upwind while you
  skin the wolves, because she grew up on the tanners' street.
- **The troll is hers to hold and yours to decide.** Her pouch tears and her draught rolls to your feet: give it to her, keep it or drink
  it, and she remembers which. "I have it. Say when you're clear, Rook." One word from you, and she ends it.
- **Then she sits down, because her hands are shaking,** and asks for an hour by a fire. There she tells you whose sword it was: Ansa
  Pike's, who was found with a full draught on her belt. "She'd been saving it. That's why you had yours before the wolves, and not after."
  If you will not stop, she tells you in the hall instead, that evening or another day.
- **In the evening, at the hall,** she is writing to her brother, who thinks she keeps the guild's books. "What do I tell Wilf I did today?"
- **At the hand-in she gives you the bit of kindling.** It is an animal now, and which one depends on what you did: a hare if you went down
  and got up, a hedgehog if you guarded, an otter if hardly anything touched you. It is yours to keep.
- **She stays five days** at the table by the door, asks whether you ever bought what you said you would, and tells you the evening before that no cart
  is going to bring her people, so she is going to look for them.
- **Then she is gone, and there is a letter,** three to six lines, each about something you did or said.

What the player learns on the way: where paid work is, the badge, the board, that a contract is walked to and its quarry looked for,
abilities, guarding, keeping to one foe, drinking a draught in time, skinning, giving an ally an item and an order, resting, the clerk's
hours, and that the people here remember them. The commands stay in the game's own first-time notes. She never names a command or a panel.

## What stays as the owner decided it

One Maren. She does not fight the wolves; she enters for the troll. The player cannot run and cannot lose the first hunt. She never stops
the player on arriving anywhere, and never holds a question that eats the next line. Bare commands go through. She joins no party. The
hand-in is no goodbye and asks no favour. The troll is not explained. Nothing is said at the town wall. She says a written line only when
no call answers. The skip at character creation, the board that holds one posting, her journal lines, S1, T1, W1 and W2 stand.

## The sentences you approved, and what they become

K1 to K5, L1 to L5 and E1 to E13 were set on 2026-11-25 (doc 48). They spoke to the model as "you", with the player as "they". Every new
one is told of her as "she", and "you" is the player all through: told in the old form, the model took the two for each other in some lines,
and in the lines run from the new rows I found none that did. {who} is what the player knows her as. "To tell" is decision 1.

**What she knows**

- **K1.** *Was:* "Your party is out of the capital and was due in Parth days ago. They have not come and have sent no word. You are staying
  some days yet, in case they do." *Becomes:* "She is waiting in Parth for her own party, Dov and Linnet, who were due days ago. They have
  not come and have sent no word. She is staying some days yet, in case they do." The names are new, and "out of the capital" is said of her.
- **K2.** *Was:* "Trolls keep to the hills and the old deep woods, far to the north. One in the Greywood is wrong." *Becomes:* the first
  sentence, told when trolls are asked about; and once the troll has come, "A troll in the Greywood is wrong, and she does not know why it
  was there." Told before it came, it gave the troll away.
- **K3.** *Was:* "You have seen more go wrong on the roads these last seasons than you used to, and it is part of why the capital sent you
  south." *Becomes:* the same of "she", told when the roads, news or why she is here are asked about.
- **K4.** *Was:* "You will not join anyone's party while you wait for your own." *Becomes:* the same of "she", told when joining or hiring is
  asked about. Handed always, she brought it up whatever was asked.
- **K5.** *Was:* "MOTIVATION (yours, private): you have seen too many newcomers hurt or killed over things nobody bothered to show them, and
  helping the capable ones has become a habit you do not make a sentimental thing of. If asked why you help, put it your own way, and wave
  off thanks." *Becomes:* "She has seen too many newcomers hurt or killed over things nobody bothered to show them. If she is asked why she
  helps, she puts it her own way, and waves off thanks." The habit goes: Ansa Pike is the reason now, and she tells it once.

**Where the lesson stands**

- **L1.** *Was:* "You watch who comes into Parth. An armed stranger with no guild badge gets taken for a bandit here." *Becomes:* "She has not
  met you before." The bandit goes to what she says when asked what to do.
- **L2.** *Was:* "You have spoken to this one once. They carry no badge yet." *Becomes:* "She has met you, and you carry no badge yet."
- **L3.** *Was:* "This one has joined the guild. There is a wolf hunt on the board you would start anyone on, and you mean to go along if they
  take it." *Becomes:* the same, of "she" and "you".
- **L4.** *Was:* "You are along on this one's first contract, a wolf hunt in the Greywood. It is theirs to do. You do not fight their wolves.
  You will not let a blow kill them." *Becomes:* the same, of "she" and "you".
- **L5.** *Was:* "You saw this one through their first contract." *Becomes:* two: until the pay, "The wolves of your first contract are dead,
  and she is with you until it is paid."; after it, "She saw you through your first contract."
- New beside each: one line of what comes next, told only when the player asks. "What should I do first?" got no answer in the plays.

**What has happened, in the order it can**

- **E1, her first words.** *Was:* "You have crossed over to an armed stranger who has just come into Parth. You have not met." *Becomes:* "{who}
  has come across the street to you. She took you for one of her own party, and was halfway over with her hand up before she saw that she
  was wrong. You have never met." *To tell:* that; her party are days late, and she has looked at every cart that came in, and it was
  turnips; her name; where somebody with that weapon finds paid work. (Said in a room or in the hall, the door stands for the cart; to one
  with a badge, the hunt for the guild house.) A reason to cross the street, a joke at her own expense, and what she is waiting for.
- **E2, signed in.** *Was:* "They have just paid {fee} and signed the guild's register. They wear the badge now." *Becomes:* "You have just
  paid {fee} and signed the guild's register, and the tin badge is yours." *To tell:* three wolves in the Greywood is the right first job;
  she will walk out there with you.
- **E3, the hunt taken.** *Was:* "They have taken the wolf hunt from the board. You are going with them to the Greywood." *Becomes:* "You have
  taken the wolf hunt off the board, and {who} is coming along. She has just put a healing draught in your hand, a small green flask off her
  own belt." *To tell:* the wolves are yours, and she will be right there; the draught is for the first time you are badly hurt, for
  drinking and not for saving.
- **E4, under the trees.** *Was:* "You have reached the Greywood with them. There are no wolves on the path." *Becomes:* "You and {who} have
  walked half an hour and come in under the first trees of the Greywood. There are no wolves to be seen." *To tell:* wolves have to be looked
  for: tracks where the ground is soft, fur caught on bark. *She asks:* what you will buy first with the pay.
- **E5, the wolves.** *Was:* "Three wolves have found you both and are coming in." *Becomes:* "Three wolves have found the two of you and are
  coming in. The fight is yours. {who} has stepped back a pace." *To tell:* she is right behind you; take the closest one first.
- **E6, first blood.** *Was:* "A wolf has hurt them. You have thrown them a healing draught from your belt." *Becomes:* nothing: you have it
  already. In the plays it came at the first scratch, and she asked for it back in the next fight. When you are badly hurt and it is still
  in your pack, she tells you to drink it.
- **E7, a blow held.** *Was:* "A blow that would have killed them landed, and you caught them before they fell. They are on their feet with
  almost nothing left." *Becomes:* "A blow that would have killed you has landed, and {who} has got a hand in your collar and hauled you out
  from under it. You are on your feet with almost nothing left, and they are still coming." *To tell:* she has you; drink the draught, now
  (she hands you one if you have none).
- **E8, the wolves dead.** *Was:* "The last of the three wolves is dead. They killed all three." and how often she caught them. *Becomes:* "The
  wolves are dead, all three. You did it yourself, and {who} never drew." *To tell:* what you did best; what to do better; the hides are
  worth coin. Both are chosen by the engine from the fight's record. One wolf spared has a row of its own.
- **E9, the troll.** *Was:* "A troll has come out of the trees and is going for them. You are moving to put yourself between." *Becomes:* "A troll
  has come out of the trees at you. There should be no trolls in the Greywood. {who} is already stepping in front of you, drawing her
  sword." *To tell:* get behind her.
- **E10, she is hurt.** *Was:* "The troll's blow landed on you and not on them. You are hurt. They are carrying a healing draught." *Becomes:*
  "The troll's blow has landed on {who}, and not on you. She has its arm locked against her sword, and both her hands are full. She is hurt.
  The strap of her pouch has torn, her healing draught has rolled to your feet, and you have it in your hand." *To tell:* give it to her.
- **E11, she holds it.** *Was:* "You have the troll's blows on your guard. They lead here, and you are waiting on their word. If it does not
  come, you will strike anyway." *Becomes:* "{who} has the troll held against the flat of her sword. She cannot swing while you are standing
  this close. One word from you that you are clear, and she will." *To tell:* she has it; say when you are clear. A reason to wait for you.
- **E12, the troll dead.** *Was:* "The troll is dead. You killed it, with them beside you." and whether they gave her a draught. *Becomes:* "The
  troll is dead: {who} killed it, with one stroke." and what became of the draught (given, kept or drunk), and "Now it is over. She has sat
  down against a tree, and her hands are shaking." *To tell:* thank you, or keep it; an hour by a fire would do you both good.
- **E13, the hand-in.** *Was:* "They have handed in the wolf hunt and been paid. It is their first contract." *Becomes:* "You have handed in the
  wolf hunt and been paid. It is your first contract, done. {who} has finished the bit of kindling: it is a small wooden hare, and she has
  just put it in your hand, to keep." *To tell:* why it is a hare; she is not going anywhere yet: she will be here, at the table by the door.

**New, not in doc 48:** her past (the tanners' street, the rank test failed twice, rats in a cellar), the cooper she did not marry, her brother,
Ansa Pike, the fire, the evening, the keepsake, the two questions she asks and remembers, what she notices in a fight, the visits after,
and the letter. All of it is in /mnt/project-files/maren-mentor/maren_day.yaml, which becomes data/world/mentor.yaml.

## How it is built

Lines are of main at cd315f95. Her day is data: `day` (what she says unasked), `knows` and `stands` (what an answer of hers is told),
`saw` (what she can notice), `keepsakes`, `letter`, `stays`, in data/world/mentor.yaml. The code knows how a row is chosen, asked for,
checked and shown, for anyone written in data. Each feature's test has a person who is not her.

### f1054. What someone says unasked is written as a passage, from what they are to tell

Before, `remark_due` (scenes/world.py:6064) noted one fact, and npc/life.py:493 `remark` asked for a line about it with a reply's whole
request (npc/prompts.py:172 REMARK_SYSTEM). Now it is a moment, written by the call that writes a townsperson's reply (`npc_voice`, f1033).

```
npc/unasked.py (new)
  Tell   = {tell, says: [words, any one of which shows it was said], line}
  Moment = {id, happened, around, know, tells, asks: {id, what, keeps, line} | None, mood, shape, hands: what passes from hand to hand}
  pick(rows, now, said)      -> the first row not said yet whose `when` is true of `now`; a word `now` does not hold is not true
  moment(row, slots)         -> the Moment, its slots filled; a slot nothing fills raises, and the start-up check finds it first
  passage(npc, moment, voice, context):
      for each of two tries:
          text  = generate("npc_voice", the system, WHO / AROUND / KNOW / FOR (what to tell, what to ask) / SHAPE / WHAT HAS HAPPENED,
                           earlier turns = the person's own exchanges)
          wrong = what it left out, by name + a name nobody has, a thing handed over that is not in `hands` + stock words
          nothing wrong: return text
      the second stands as it is. Only what is done in it can be dropped, when it hands over what the engine did not
scenes/world.py  remark_due(speaker, moment, of=who): noted while the turn runs, asked for at its end, before its transaction (f470)
                 remark(): what was said is kept on the speaker's own regard for that character, Regard.told (npc/models.py:42), and only
                 once it is on the page: a moment the turn dropped is still to be said
                 no call answered: the row's written lines, as doc 48's F lines
npc/authored.py  voice_of(id): the block's `own`; make(): the block's traits and concern, so neither is rolled
npc/passing.py   what is only near, looked at or touched is not handed over ("stops short of you", "taps your badge"): in the runs this
                 check threw away good gestures, and it does for every townsperson
```

Test: tools/sim/unasked_1054_test.py.

### f1055. People written in data answer in their own voice, and what they asked you is kept

```
scenes/world.py:5938  voice_for: a person with a voice of their own is no longer left out (5944 to 5946)
                      voice.know = npc/authored.py:35 known_lines(block, line, now): the rows with `about` that bear on the line, the rows
                                   whose `when` is true now, and what they were answered
                      voice.talk = the talk so far, and before it the last thing they said unasked, so "What did you mean?" has an answer
npc/voiced.py:393     passage(): with a voice of their own, the words are found again unless the reply decided something (a gift, work, a
                      bargain, a leaving, a check, a secret) or answered about the place: those keep their words, as a townsperson's do.
                      Found again: unasked.passage of Moment(said = the line, know = voice.know), so there is one writer for both
                      In a fight: words only
npc/life.py:511       converse: the first call is told whose rows they are ("she" is the speaker), so it decides from the same knowledge
npc/models.py:42      Regard.asked = {id, what, keeps, minute}: the one question of theirs that is open, for an hour, or until the next
                      Regard.answers = {id: {words, minute}}
llm/contracts.py:2479 reply_contract(promised, noted, asked): a field `they_answered`, there only while a question is open: the first call
                      says in a few words what the answer was, or nothing. The engine reads no typed word for it
                      And for anyone standing by a fight, `says_they_will`: whether the line says they will do something in it. One that
                      does is asked for once more, and the second stands (doc 48's M13, GOALS.md:151)
```

Test: tools/sim/own_voice_1055_test.py, with a ferryman of the test's own.

### f1056. She goes along as herself, and her day is a table

```
scenes/mentor_actions.py
  lesson(who) -> the words of this moment, read and never stored: stage, place, armed, badge, draught, low, troll, desk, owed, days,
                 last_day, answered
  mentor_event(event, who, **facts):          the one door of everything she says unasked
      she is not where `who` is, or is down: nothing. The row waits for the next event it fits
      row = unasked.pick(M["day"], {**lesson(who), event, **facts}, Regard.told)
      gives: the engine hands it over first (to_pack, the row's note on the page), whatever is said after
      remark_due("maren", unasked.moment(row, slots), of=who)
```

| Event | Raised by |
|---|---|
| approach, signed | mentor_comes_over 535, mentor_signing 575 (built with f1054). Only the approach waits for a talk to end; the others end the clerk's |
| taken | mentor_taken 635 |
| arrived | mentor_step 403, the tick after an arrival; after a move by the pane as well, where the remarks are said too (scenes/world.py:3080) |
| fight, round, won | mentor_wolves 668, mentor_round 695 (from scenes/combat_scene.py:1130), mentor_fight_over 750 |
| refused | scenes/combat_scene.py:1138 `barred` |
| rested | scenes/world.py:6849 on_wait, an hour or more |
| hall | mentor_step, in the guild house with her there, once a visit |
| paid | ContractDone for her hunt (scenes/guild_actions.py:841) |

```
engine/noticing.py (new, pure: any fight, any fighter, from the fight's facts)
  notices(fight, me) -> held, low, first_down, split, unused, open: true this round, with their figures
  review(fights, me) -> drank, killed_with, guards, downs, touched, split, stayed, used, unused, spared
going along      mentor_taken: begin_going_along(who, "maren", [parth, greywood], the guild house) (scenes/arc_actions.py:858) in place of
                 the party row (220) and of taking her out of the world (501). Outside the range she waits at the guild house, and goes
                 on with the character when they are back in Parth. It ends at the guild house, at the first arrival there after the
                 troll is dead or at the hand-in, whichever is first
the floor        engine/damage.py:442 holds for whoever has a floor_holder (f863), not for `mentor`; scenes/combat_scene.py:304 begin: a
                 fight in the hunt's place while she is along has her for it. Barring the ways out stays with her two set fights
nothing else     scenes/world.py:583 maybe_encounter: no chance meeting in the hunt's place from the taking until the troll is dead, and a
                 search or an attack on a wolf there finds the lesson's own next thing: the pack, the wolf still owed, or the troll
the game's words P1 before the first blow, P2 and P3 where they are refused, D1 for handing the posting back (doc 48), in place of
                 mentor_refuse 734 and guild_actions.py:574. The hire list is open during the first contract (M10b)
her memory       what a character did is written to her record when they did it, naming them (M16)
goes             the lines for her alone in scenes/combat_scene.py (903 to 1012, 1077 to 1092): she is one of `present`
```

Test: tools/sim/day_1056_test.py (the picker on a table of the test's own; each event says its row once), tools/sim/noticing_1056_test.py
(bandits, two characters, a hire).

### f1057. The troll

```
engine/combat.py:3327 mentor_script
  first round   its blow lands on her. The engine puts her draught in the character's pack and says so
  then          she holds it (mentor_phase 2) and waits for the word
  the word      an order to her to attack, as the reader hears orders today; or a line said to her whose answer says so: while she waits,
                the reply's contract has a field `they_are_clear`, there only then (llm/contracts.py:2479). No typed word is matched.
                It costs no turn: the round is played ("wait"), and she strikes before the troll acts (mentor_strikes 3359)
  no word       after two rounds held she strikes all the same (today three)
the coming      at the end of the skinning (790); or, when the wolves are left as they lie, on setting out (scenes/world.py:5399
                travel_route: met before a step is taken, with T1), on resting there, or on searching again. The walk is met, not
                refused (GOALS.md:215)
the draught     given to her, kept or drunk: read from the fight's facts when it ends
```

Test: tools/sim/troll_1057_test.py.

### f1058. After: the fire, the hall, the keepsake, the days, the letter

```
data/rules/notes.yaml  `resting`, the first time a character is hurt and out of a fight: how to rest, in the game's voice
paid                   review -> keepsakes: the first whose `when` is true -> KeyItem "a small wooden hare" (core/models.py:214), its
                       description saying why
npc.stays_until        the approach: ten days on. The hand-in: five. At six in the morning
engine/pulse.py        whoever's stays_until has passed leaves for good, with their block's `gone` and `news` (W1, W2; engine/mentor.py:583
                       does it today), unless a character is beside them or they go along with one: then the next morning
the letter             at the first coming into the guild house after that, for a character she saw through: a KeyItem with its words, and a
                       draught. One call, its own contract (llm/contracts.py NPCLetter), from the lines of `letter.says` that are true;
                       a line left out is asked for once more; no call answers: the lines as they are written
```

Test: tools/sim/after_1058_test.py, with a made-up buyer who leaves by the same rule (M24, M25).

### f1059. What the old flow leaves is deleted

The three tasks that wrote her speech (`mentor_speech`, `mentor_voice`, `mentor_chat`: contracts, budget, sampling, audit rows); mentor_say,
speak, voice, show, talk, narrate, seed, line and the intercepts that took lines said to her ahead of the reader (scenes/mentor_actions.py:58 to
390, 597 to 634); what they read in data/world/mentor.yaml and engine/mentor.py; her closed join command (scenes/party_actions.py:139 to 164).
163 test files name her, and 21 of them call the old flow's own functions. Those that pin its words are rewritten to pin the rule they
were for, each named in the build log. Rows M18 and M19 of doc 48.

## Two characters, and older saves

- **Two together take the hunt together:** she goes along with the one who took it, and what she says is about whoever it happened to. The
  floor holds for both. A draught, a word, an answer and a keepsake are each character's own, by id.
- **One apart** while she is out finds the ordinary board, and can take ordinary work. She comes back, and will still go with them.
- **She has left, and the hunt was never taken:** the board is the ordinary board. Her posting taken already is an ordinary hunt.
- **A save made in the old flow** is put right as it is opened, once (storage/migrations.py, a step of its own): the party row goes, she
  stands beside the character and goes along, inside a fight too. A save that finished the lesson keeps her gone.

## What becomes of doc 48's rows

Built here: M13 (f1055), M10a, M10b, M10c, M12a, M12b, M16, M21 and M22 (f1056), M14b (f1056, by noticing), M15 and M23 (f1057), M17, M24 and
M25 (f1058), M18 and M19 (f1059). **Not built:** M14a (a hire's held blow names who held it), M20 (the guild's people explain the board and a
fight) and M26 (who has come looking for you says why). They are no part of her lesson, and stay on doc 48's list.

## How it will be judged

The same fifteen openings, played again on the real model by the same five temperaments, scored blind against today's by a reader who
does not know which is which:

| Counted in both sets, the same way | To pass |
|---|---|
| Plays whose lesson reaches the hand-in with her there (today none) | every play |
| Lines of hers that name a command or a panel (today in every play) | none |
| Lines that say she will fight the wolves | none |
| People, places or a past she makes up | none that contradicts her rows |
| "What should I do?" answered with the next step | every time |
| Lines that could only have been said to this player | at least five a play |
| How sorry the reader would be to see her go, 1 to 5 | 4 or more, and at least 2 above today's |

The rows' written lines and the game's notes are read blind twice before the owner reads them (GOALS.md:152). Then the full suite, the
goldens re-stamped because data changes, and the owner's own play.

## What a fresh reader found in the first draft (2026-12-26), and where it is answered

1 the reversal of doc 48 said openly, and no written line added to an answer: decision 1, f1054. 2 a sentence given as the owner's that was
doc 47's: struck. 3 words of a `when` that never came true, 5 rows that clash, 6 things she was written to hand over, 13 rows untrue in some
plays, 14 slots nothing fills, 16 the saved draught told too often: her rows, all put right. 4 who hears an event, and when: f1056. 7 two
characters, 12 older saves: their section. 8 when a stay begins: f1058. 9 what counts as the word in the troll fight: f1057. 10 P1 to P3, D1
and the rows of doc 48: f1056 and the list above. 11 what is said after a move by the pane: f1056. 15 both sides of each changed sentence
quoted: above. 17 marked as said only once shown: f1054. 18 which quoted lines are the model's, the silent walk, the letter's length, how
many tests name her, decisions first: above.
