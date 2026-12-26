# 87. Maren, a mentor worth missing (f1054 to f1059)

The owner, 2026-12-26: "I also want a large effort to be put into fixing Maren. She often barely works and when she does she's
annoying, confusing, or completely forgettable. ... making Maren an interesting character that's a good mentor for the player as the
initial person to act as the games tutorial. The player should both learn about the game and ideally create some lasting affection for
Maren before she leaves."

This finishes what docs/design/48 began, changes some of its sentences (listed below, old against new), and adds what it did not have:
a voice of her own, things she notices about the player, and a reason to remember her.

Lines are of main at cd315f95. Nothing here is on main until the owner names it.

## What is wrong with her today

Fifteen openings were played on the real model on 2026-12-26 (main 78dedfb, five temperaments, eleven classes) and read by hand.

1. **Half of her never got rebuilt.** Up to the taking of the hunt she is a person of the world (doc 48, M1 to M9). From the taking on,
   the old scripted flow runs: her record is taken out of the world (scenes/mentor_actions.py:441 `mentor_place`), a party row stands in
   for her, and three old speech tasks write her lines.
2. **She is a different person every campaign.** Her traits are rolled like a townsperson's: she came out lazy, cowardly, envious. She
   made up a past to fit ("Lots of years spent hauling timber", "family back in Parth").
3. **Her first words are often nothing.** The one remark at her approach is asked for with no idea what it is for: in about half the
   plays it was "Maren Holt." and no more.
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

Every line quoted here was written by the game's own model (Gemma 4 12B) from the rows of this plan, not by me.

- **She comes over by mistake.** She has taken you for one of her own party, who are days late, and is halfway across the street with
  her hand up before she sees she is wrong. "I took you for one of my own. I'm Maren Holt. ... Dov and Linnet were due in Parth days ago.
  I've looked at every cart on the road, and all I've seen is turnips."
- **She got to A rank by being bad at this for years,** and says so. "My first contract was rats in a cellar. The rats won."
- **She gives you a healing draught at the taking of the hunt:** "It's for drinking, not for saving."
- **On the walk she cuts at a bit of kindling,** teaches tracking in a line, and asks what the first thing is you will buy when you are
  paid. She remembers the answer.
- **In the fight she says only words, few of them, and only about what you are doing.** "Stay on one till it drops. I did that same thing
  on my first three. All three bit me." "Use Brutal Strike. I saved my best stroke for a whole first year, for a moment that never came."
- **After it she tells you what you did best and what nearly cost you,** taken from the fight's own record, and stands upwind while you skin
  the wolves, because she grew up on the tanners' street.
- **The troll is hers to hold and yours to decide.** Her pouch tears and her draught rolls to your feet: give it to her or keep it. "I have
  it. Say when you're clear, Rook." One word from you, and she ends it.
- **Then she sits down, because her hands are shaking.** By the fire she tells you whose sword it was: Ansa Pike's, who was found with a full
  draught on her belt. "She'd been saving it. That's why you had yours before the wolves, and not after."
- **In the evening, at the hall,** she is writing to her brother, who thinks she keeps the guild's books. "What do I tell Wilf I did today?"
- **At the hand-in she gives you the bit of kindling.** It is an animal now, and which one depends on what you did: a hare if you went down
  and got up, a badger if you never guarded, an otter if nothing touched you. It is yours to keep.
- **She stays five days,** asks whether you ever bought the boots, and tells you the evening before that no cart is going to bring her people,
  so she is going to look for them.
- **Then she is gone, and there is a letter,** with a healing draught standing on it. "The draught on this letter is yours. It is for
  drinking, not for saving."

What the player learns on the way: where paid work is, the badge, the board, that a contract is walked to and its quarry looked for,
focus, abilities, guarding, using an item in time, skinning, giving an ally an item and an order, resting, the clerk's hours, and that
the people here remember them. The commands themselves stay in the game's own first-time notes. She never names a command or a panel.

## What stays as the owner decided it

One Maren. She does not fight the wolves; she enters for the troll. The player cannot run and cannot lose the first hunt. She never stops
the player on arriving anywhere, and never holds a question that eats the next line. Bare commands go through. She joins no party. The
hand-in is no goodbye and asks no favour. The troll is not explained. Nothing is said at the town wall. She gives up a line of her own
only when no call answers. The skip at character creation, the board that holds one posting, her journal lines, W1 and W2 stand.

## What changes of the owner's own sentences

The sentences she was handed (K1 to K5, L1 to L5, E1 to E13, set 2026-11-25) told the model what had happened and left it to find
something to say. The model had nothing of hers to say it with. The new rows say what has happened, what she is to tell, what she knows
that touches it, and give her twelve exchanges in her own voice to follow. They are written about her in the third person, because
"you" has to mean the player all through: told in the old form, the model took the two for each other in some lines, and in the 120
lines run from the new rows I found none that did.

| | The owner's sentence | What it becomes | Why |
|---|---|---|---|
| E1 | You have crossed over to an armed stranger who has just come into Parth. You have not met. | She took you for one of her own party, and was halfway over with her hand up before she saw that she was wrong. You have never met. To tell: that, her name, and that the guild house is where you want to go. | A reason to cross the street, a joke at her own expense, and her late party in the first line. |
| E2 | They have just paid {fee} and signed the guild's register. They wear the badge now. | The same, and to tell: three wolves in the Greywood is the right first job, and she will walk out with you. | It said nothing of what to do next. |
| E3 | They have taken the wolf hunt from the board. You are going with them to the Greywood. | The same, and she has just put a healing draught in your hand. | The draught comes before the fight now, not at the first blood (E6). It is what the fire and the letter are about. |
| E4 | You have reached the Greywood with them. There are no wolves on the path. | The same, and to tell: how wolves are looked for. She asks what you will buy first. | |
| E5 | Three wolves have found you both and are coming in. | The same. To tell: she is right behind you, take the closest first. | |
| E6 | A wolf has hurt them. You have thrown them a healing draught from your belt. | Gone. She has given it already. When you are badly hurt and it is still in your pack, she tells you to drink it. | In play it came at the first scratch, and she asked for it back in the next fight. |
| E7 | A blow that would have killed them landed, and you caught them before they fell... | The same, with her hand in your collar. | |
| E8 | The last of the three wolves is dead. They killed all three. (and how often she caught them) | All three are dead. To tell: what you did best, what nearly cost you, and the hides. | Both are chosen by the engine from the fight's record. |
| E9 to E11 | The troll: she puts herself between; she is hurt and you hold a draught; she waits on your word. | The same beats. The draught is hers, and has rolled to your feet. Your word is any word to her, not only an order. | |
| E12 | The troll is dead. You killed it, with them beside you. (and whether they gave you a draught) | The same, and her hands are shaking. She will sit an hour by a fire. | Teaches resting, and shows her once without the joke. |
| E13 | They have handed in the wolf hunt and been paid. It is their first contract. | The same, and she puts the wooden animal in your hand. She is not going anywhere yet. | |
| K1 | Your party is out of the capital and was due in Parth days ago. They have not come and have sent no word. You are staying some days yet, in case they do. | The same in the third person, and they have names: Dov, who has the map and cannot read it, and Linnet, who can and will not say so. | |
| K2, K3, K4 | (trolls; the roads; she joins nobody) | The same in the third person, handed only to an answer they bear on. | Handed always, she brought them up whatever was asked. |
| K5 | MOTIVATION (yours, private): you have seen too many newcomers hurt or killed over things nobody bothered to show them... | The same in the third person. And one she lost: Ansa Pike. | The owner's words in doc 47: attachment comes from her wanting something of her own. |
| L1 to L5 | Where the lesson stands. | The same in the third person, with one more line each for what comes next, handed when the player asks what to do. | "What should I do first?" got no answer. |

New, not in doc 48: her past (the tanners' street, the rank test failed twice), her brother, Ansa Pike, the fire, the evening, the keepsake,
the questions she asks and remembers, the things she notices in a fight, and the letter. The floor holds in any fight in the wood while
she is along, not only in the first pack.

## How it is built

The whole of her day is data: `voice`, `knows`, `stands`, `day`, `saw`, `keepsakes`, `letter` and `activities` in
data/world/mentor.yaml. The draft, complete, is in /mnt/project-files/maren-mentor/maren_day.yaml; it was run on the real model row by row.
The code knows how a row is chosen, asked for, checked and shown, for anyone written in data.

### f1054. What someone says unasked is written as a passage, from what they are to tell

Today `remark_due` (scenes/world.py:6064) notes one fact, and npc/life.py:493 `remark` asks for a line about it with a reply's whole
request (REMARK_SYSTEM, npc/prompts.py:172). It becomes a moment, written by the same second call as a townsperson's reply (`npc_voice`,
npc/voiced.py), from the person's own exchanges.

```
npc/unasked.py (new, about 150 lines)

  Tell   = {tell, says: [words, any one of which shows it was said], line}
  Moment = {id, happened, around, know: [..], tells: [Tell], asks: {id, what, keeps, line} | None, mood, shape}

  written(moment)            -> the tells' and the question's lines, joined: what is said when no call answers
  left_out(moment, passage)  -> the tells whose words are in none of what is said aloud; the question, when nothing is asked
  turns(voice, moment, dice) -> the person's own exchanges (npc/authored.py), else voiced.yaml's `unasked` samples; those of this mood last
  request(voice, moment, dice):
      WHO: voice.who()       AROUND: moment.around   KNOW: moment.know or nothing
      FOR: "{They} tell you all of this, in {their} own words: a; b; c. Then, last, {they} ask you {what}."
      SHAPE: the row's, or one of the person's, dealt      WHAT HAS HAPPENED: moment.happened
  passage(npc, moment, voice, context):
      for each of two tries:
          text = generate("npc_voice", V["unasked"]["system"], request or what was wrong, NPCVoice, turns=...)
          text = voiced.unslurred(voiced.loosen(text)); a moment of words only keeps nothing but the words
          wrong = left_out(...) + voiced.misses(...) (a name nobody has, a thing handed over) + voiced.faults(...) (stock words)
          nothing wrong: return it
      the second stands; a tell still missing has its own line added to the last thing said, so nothing taught is lost

scenes/world.py:6064  remark_due(speaker, moment, *, of, gives_name=False, also=())       # the fact and the fallback are the moment's
scenes/world.py:6101  remark(r, op): asks unasked.passage where it asked life.remark; LLMError -> unasked.written(moment);
                      then commits as it does today, and shows it by show_passage (6230), the speech card of f1051
npc/authored.py       voice_of(npc_id) -> the block's `voice`; make() takes the block's traits and concern, so neither is rolled
data/rules/voiced.yaml  `unasked`: system, the FOR sentence, the shape `words`, four samples of nobody's for a person without their own
goes: life.remark, REMARK_SYSTEM and conversation_prompt's remark branch. NPCRemark and its task stay for scenes/camp_actions.py:479.
```

Test: tools/sim/unasked_1054_test.py, on a townsperson the test makes and one written in the test's own data: every tell asked for and
checked, one re-ask, the line added when it is still missing, words only when the moment says so, the written lines when no call
answers, the name learned only when said, a remark's commit as today, a second character's untouched.

### f1055. People written in data answer in their own voice, and what they asked you is kept

```
scenes/world.py:5938  voice_for: authored people are no longer left out (5944 to 5946), nor is a line answered beside a fight.
                      voice.own = authored.voice_of(npc.id); voice.know = their rows that bear on the line, and what is true now
npc/voiced.py:393     passage(): with voice.own, the words are free unless the reply decided something (a gift, work, a bargain, a
                      leaving, a check, a secret), revealed a fact, or answered a question about the place; those keep their words
                      as a townsperson's do. Free: the person's exchanges, KNOW from voice.know, "Answer it." In a fight: words only
npc/authored.py:35    known_lines(block, line, moment): rows with `about` by relevance as today, and rows with `when` while true
npc/models.py:42      Regard.asked = {id, what, keeps, minute}, Regard.answers = {id: words}; both left out of a saved row when empty
llm/contracts.py:2479 reply_contract(promised, noted, asked): a field `they_answered`, only while a question of theirs is open
npc/life.py:511       converse: the line "You asked them {what}. If they have answered, put {keeps} in they_answered, in a few words";
                      kept in Regard.answers and as a memory. No reading of the player's words by the engine
```

Test: tools/sim/own_voice_1055_test.py, with a ferryman written in the test's data: his exchanges are sent and not a townsperson's, a
decided reply keeps its words, a question of his is open until answered and not after, the answer is in the next moment's KNOW, two
characters' answers are apart.

### f1056. She goes along as herself, and her day is a table

```
npc/unasked.py        pick(rows, moment, said) -> the first row not said whose `when` holds. `when`: a word is equal; a list holds it;
                      0 is none; a number is at least that many; told/answered look in what was said and answered
engine/noticing.py (new, pure, any fight and any fighter; reads Combat.facts, engine/facts.py:53)
                      notices(fight, me) -> {held, low, first_down, split, unused, open} true this round, each with its figures
                      review(fights, me) -> {drank, killed_with, guards, downs, touched, split, used, spared}
scenes/mentor_actions.py
  mentor_event(event, who, **facts):          the one door of all she says unasked
      row = unasked.pick(M["day"], {**lesson(who), event, **facts}, said by her to this character)
      nothing when no row, when she is not beside them, or when they are in the middle of a talk with somebody else
      gives: the engine hands it over first (to_pack, a note); then remark_due(...)
  events and where they are raised:
      approach  mentor_comes_over (535)                 signed    mentor_signing (575)
      taken     mentor_taken (635)                      arrived   mentor_step (403), the tick after an arrival
      fight     mentor_wolves (668), mentor_troll (797) round     scenes/combat_scene.py:1130, no more than every other round
      refused   scenes/combat_scene.py:1146             won       mentor_fight_over (750)
      rested    scenes/world.py:6849 on_wait, 30 minutes or more
      paid      ContractDone for her hunt (scenes/guild_actions.py:836)
      hall      mentor_step, any line's end in the guild house with her there
  mentor_taken: begin_going_along(who, "maren", [parth, greywood], the hall) (scenes/arc_actions.py:853) in place of the party row and
      of taking her record out of the world (441, 501). A save made in the middle of the old flow is put right the same way, once,
      at its first tick: her record beside the character, the going-along begun, the party row gone
engine/damage.py:442  the floor holds for a fight with a floor_holder (f863), not for `mentor`. scenes/combat_scene.py begin: a fight in
                      the hunt's place while she is along has her for its floor_holder
scenes/world.py:587   no chance meeting in the hunt's place while her lesson runs there: from the taking until the troll is dead
scenes/combat_scene.py:902 to 1012, 1079 to 1092   she is one of `present` like anyone: the lines for her alone go
```

Test: tools/sim/day_1056_test.py (the picker on a table of the test's own; every event raises its row once; an old save at each stage),
tools/sim/noticing_1056_test.py (a fight with no Maren in it: bandits, two characters, a hire).

### f1057. The troll

```
engine/combat.py:3327 mentor_script
  round one:  its blow lands on her (as today). Her draught goes to the player's pack: "Maren's healing draught has rolled to your feet."
  round two:  she holds it (`mentor_phase` 2). `held` is said
  the word:   an order to attack, or any line said to her that is no question (engine/questions.py) -> it is their turn's act, the
              round is played (service.play "wait") and mentor_strikes (3359) runs before the troll acts
  no word:    after two rounds held she strikes all the same (today three)
  gave_draught: kept from the fight's facts (an item given to her) before the fight ends
the coming:   at the end of the skinning (790), or when the character sets out of the wood, rests there or searches again:
              scenes/world.py:5399 travel_route, where the walk would begin: met before a step is taken, with T1's text; the walk is not
              refused, it is met (GOALS.md:212)
```

Test: tools/sim/troll_1057_test.py, and mentor_test's troll checks moved to it: the order alone ends it, "I'm clear" ends it, "why are you
waiting?" does not, no word ends it after two rounds, each way she can be met, the draught given and kept.

### f1058. After: the fire, the hall, the keepsake, the days, the letter

```
data/rules/notes.yaml    `resting`, for the first time anyone is hurt and out of a fight: A hurt body mends while it rests: "rest for an
                         hour", or a night in a bed, which mends the most.
ContractDone, her hunt   review -> keepsakes: the first whose `when` holds -> a KeyItem "a small wooden hare" whose description says why;
                         end_going_along at the hall; stage done; npc.stays_until = five days on, at six in the morning
engine/pulse.py          anyone whose stays_until has passed, and who stands beside no character and goes along with none, leaves for
                         good: their block's `gone` and `news` (W1, W2), as engine/mentor.py:573 moved_on writes today
coming into the hall     when she has left and the lesson was run: the letter (a KeyItem holding its words) and a healing draught.
                         Written by one call from `letter.says`, each line only where true; the lines themselves when no call answers
```

Test: tools/sim/after_1058_test.py: each animal from a fight that earns it, the day she goes with a character beside her and with none, the
town's news, the letter once, its lines true, a made-up buyer who leaves by the same rule (M24, M25).

### f1059. What the old flow leaves is deleted

The three tasks that wrote her speech (`mentor_speech`, `mentor_voice`, `mentor_chat`: their contracts, budget, sampling and audit rows),
`mentor_say/speak/voice/show/talk/narrate` and the four intercepts that took lines said to her ahead of the reader
(scenes/mentor_actions.py:20 to 26, 58 to 176, 275 to 390, 597 to 634), `lessons`, `chat`, `board_step`, `return` and the rest of
data/world/mentor.yaml they read, engine/mentor.py:352 to 536 and 647 to 841 but for what ui/help_reference.py prints. Forty-one tests
name her; those that pin the old flow's words are rewritten to pin the rule they were for (the list is in the build log). Row M18, M19.

## How it will be judged

The same fifteen openings, played again on the real model by the same five temperaments, scored blind against today's by a reader who
does not know which is which:

| Counted in both sets, the same way | To pass |
|---|---|
| Plays whose lesson reaches the hand-in with her there (today: none, she has left) | every play |
| Lines of hers that name a command or a panel (today: in every play) | none |
| People, places or a past she makes up | none that contradicts her rows |
| "What should I do?" answered with the next step | every time |
| Lines that could only have been said to this player | at least five a play |
| How sorry the reader would be to see her go, 1 to 5 | 4 or more, and at least 2 above today's |

Then the full suite, the goldens re-stamped (data changes), and the owner's own play.

## Left for the owner

1. **The names** Dov, Linnet, Wilf, Ansa Pike. "Hollowmourn", her sword's placeholder name, goes unused.
2. **Five days** of staying (doc 48 proposed the same).
3. **The floor in any fight in the wood** while she is along. Today it holds in the first pack only, and a second pack can kill.
4. **The letter.** It promises nothing and says only where she went, so the later quest line is free.
