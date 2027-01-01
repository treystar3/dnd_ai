# 87. Maren, a mentor worth missing (f1054 to f1059)

**Can she teach someone to play and leave them sorry to lose her?** All eight bot players in the final trial were paid with Maren
there and kept her carving and letter. Readers remembered lessons and gave the goodbyes 4.56 out of 5. The gain over the earlier
game was 1.77 points, short of the two required. One player got fewer than five personal lines on average. Three farewells lost a
gesture that the game mistook for an item changing hands.

The owner asked for this work on 26 December 2026. “She often barely works and when she does she's annoying, confusing, or
completely forgettable. ... The player should both learn about the game and ideally create some lasting affection for Maren before
she leaves.”

**Status.** Built as f1054 to f1059 and merged into main with the owner's yes of 27 December 2026 (section 4). Claude built it on
claude/project-thread-0mgz12, Codex checked it on Windows and scored it on codex/maren-mentor (c1122 corrected two tests), and
Claude then gave her words of her own (section 5, "Her own words"). The owner is playing it and will come back with feedback.

**What the figures are of.** The eight games and the readings of section 2 are of her voice before those words. After them two
whole games were played on the real model and read by Claude alone: both paid with her there, the hug at the goodbye, the letter.
No blind reading of the newest voice has been made. The recordings were stamped again at the merge, each difference explained in
the commit.

Sections 1 to 4 describe the experience and choices. Sections 5 to 7 cover implementation, tests and limitations. The original
agreement is in [doc 48](48_maren_refined.md). This work continues it. Doc 48's hire list proposal depends on choice 5. Two other
features remain open, listed in section 5.

## 1. A player's first days with her

Maren has her hand up before she sees her mistake. She thought you were one of two friends who should have arrived days ago. She
tells you about paid work in the old granary. You can keep walking. You can also skip the lesson at character creation.

**At the guild house** you sign for a badge and take the wolf hunt. She gives you a healing draught. Use it when you need it, she
tells you. She asks what you will buy with your first pay.

**In the wood** she watches you fight and stays out of it unless a blow would kill you. She can notice a switch of targets, a
useful ability you left unused or a moment when you needed to guard. When the last wolf falls, her advice draws on what you
actually did. Skin the wolves, rest, search again or start back and the troll finds you.

**At the troll** she takes a blow. Her own draught rolls to you. You can hand it back, use it yourself or keep it. When she pins
the troll at the end of round two, she strikes immediately if everyone is clear. Otherwise you can signal that you are clear or
step back. If you stay in her way through rounds three and four, she pushes you clear and strikes in round five. Ordinary
conversation leaves the round waiting. Afterwards her hands shake. Nothing is set from there (section 8): whose sword she carries,
and why she cares so much about drinking a draught in time, she tells when she is asked, or when something you do gives her cause.

**Back in Parth** a closed desk can mean an evening with her while she writes to her brother. When the clerk pays, she gives you
the animal she has been carving since you met. Which of seven animals you get depends on the fight. On later visits she can ask
about your first purchase or offer Dov's cold mug. On her last day she pours a hot one for you. The cold mug can still turn up
afterwards. When she leaves to look for her friends, a draught weighs down the letter she left for you.

The game explains controls in separate notes. Maren can teach a player where to find work, when to guard, how to help an ally and
when to come back for pay. There are 98 facts she can draw on. Seven describe an active fight when their conditions hold. The
others depend on both circumstances and the question. The model can still leave out a fact or put it in the wrong person's mouth.

## 2. What the games show

### The archived comparison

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

A normal spoken turn can require three calls. The game interprets the player's line, decides an answer and writes its words. The
old script could take a line on the hunt before that first read. An unsolicited remark usually needs one writing call and can be
tried once more.

### Eight games after the final corrections

On 26 December Codex replayed the eight specified routes on Windows through the game window's bridge with local Gemma 4 12B. Seven
players got a badger, one a fox. All eight were paid with Maren there, found her letter, read it again and finished with no
deaths. All six attempts to give Maren her draught worked. Both players who withheld a signal survived the troll. Reopening
independent copies of the eight saves confirmed the gifts, the recorded answers and the exact words of each letter, allowing for
whitespace.

Three new AI readers rated anonymous games with no targets or end states. Two read each of the eight and each of the same twelve
earlier games. We used the same questions and weighting as before. All 544 quotes checked against their turns.

| What the new readers saw | Earlier, 12 games | Final code, 8 games | Target |
|---|---:|---:|---|
| Personal lines per game, mean | 2.75 | 11.81 | 5 or more in each game |
| Sorry to see her go, mean out of 5 | 2.79 | 4.56 | 4 or more, up by at least 2 |

The gain was **1.77** using the same readers for both sets, or **1.92** for the six matched class and temperament pairs. Comparing
4.56 to the previous readers' 2.46 would change the judges halfway through. Both readers gave at least four in seven games. The
ranger averaged 3.5 despite 11.5 personal lines. Both readers found five personal lines in seven games. The silent player got
counts of five and four.

One reader wanted to come back wearing the bard's hat just to see Maren's face. The priest said only “food” and she asked about it
days later. Both warm players told her they would miss her. The replies about the weather and the road left readers unsure she had
heard them. Readers could explain how to search, guard and help a wounded ally. They had also seen the game's notes and the bot's
commands.

**What the last changes did and missed**

- Both direct questions about Wilf got a living brother. Both questions about what to do first got the badge and granary. The
  draft and the supplied facts named the guild house in both cases. Neither final reply did.
- All seven arrivals the morning after pay triggered a scene, even before the previous day's payment time. Six players heard a
  question about what they wanted to buy. Only the silent visitor got Dov's cold mug then. The ranger slept in the guild house and
  was already there. The table puts several other events ahead of the mug. It also allows the cold mug after the farewell, which
  happened to the ranger and monk.
- All eight saw the last-day scene. No answer sent the player to meet her at the gate. The ranger, priest and one warrior lost a
  gesture of affection. Both drafts of each goodbye had Maren adjust a strap. The game took the gesture for an unauthorised
  transfer and cut it. “Good luck out there” got just “Keep the door barred.”
- “Morning. Any carts?” reached Maren. The request put the carving in her description. She still told the player “You're carving
  that wood fine.” At pay, four passages moved the start of the carving to a later point or invented a shared trip from the
  capital. The correct fact was in all four requests.
- Five of seven tellings of Ansa's story used “she” for the advice about drinking the draught. The handoff leaves the speaker
  ambiguous. A warrior and the priest heard “we found her” although Maren was absent. The warrior then heard that Ansa stood a
  head taller than Maren. The second request explicitly put Ansa at Maren's shoulder.
- The mage's answer for Wilf went to a dwarf despite Maren being the current listener. She never remembered it. The bard's boast
  about the hunt was read as talk. The phrase “a wager” in the generated summary triggered a repair to an immediate game of
  chance. The engine took 3 silver 50 copper. The narrator was given that amount and described five silver changing hands.

**Time on the owner's RTX 4070 Ti SUPER.** Of 677 inputs, the median took 6.0 seconds, the 95th percentile 15.3 and the longest
33.4. The 101 inputs with a direct reply from Maren had a median of 7.3. Of her 249 passages including letters, 191 came from a
first attempt and 58 from a second. One attempted rewrite failed and the first answer stood. There were no written substitutes.
The separate gateway can retry a rejected draft before a passage counts as a first attempt.

## 3. What the owner has decided

On 26 December the owner said “Yes, give her points to tell.” This amends the November decision in doc 48. The engine supplies
what happened and up to four points or a question. The model chooses the words. When a point is missing, the game asks once more.
The second answer can still omit it. If no call answers, the game has written lines to use.

The player may skip the tutorial. The tutorial hunt prevents defeat and escape. Trying to flee before Maren pins the troll is
refused. Once she has it pinned, trying to flee becomes a step back within the fight, which can let her strike. Maren stands back
at the wolves and fights only the troll. She cannot hold a player at an arrival. Her question can stay open for an hour of game
time. The game still interprets the next input normally and can remember a voluntary answer. She joins no party. The troll remains
unexplained. The hand-in is no farewell and she asks no favour there. Characters together at acceptance share the lesson and
receive their own carvings. Only the contract holder gets the money and experience. The approved game notes S1, T1, W1, W2, P1 to
P3, D1, C1, C2 and J1 to J3 remain in force.

On 29 December, of the fire after the troll: "I think this shouldn't be a forced scene but ideally something that naturally emerges
if it makes sense to. She shouldn't always be programmed to stop and start a fire if the player isn't playing in a way that would
make sense to do. The interaction with her should feel engaging and natural not robotic and forced." They also want, ideally, no
supplied wording for her. Section 8 is what was built on that.

## 4. Seven choices, and the owner's answer

**The owner's answer, 27 December 2026.** Of eight samples of the newest voice from the game: "these are much better. Push to main
and i'll play with this maren then come back with feedback". Then, on a card that named three changes to earlier rulings, "Push
all of it". The three were the ordinary interpreter for lines to her (choice 6), the replaced sentences of November (choice 1) and
her teacher's name (choice 2). The later item notes (choice 4) were named beside them. Choices 3, 5 and 7 and the rest of 4 went
in as built and were not put to the owner one by one, so each is still open to question. The choices as they were written follow.

These seven choices describe one build. You can accept or question individual parts. The branch would need changes and another
check before a partial approval could be merged. An answer about the design alone gives no permission to stamp or merge. Asking
the player for an extra favour is outside all seven choices.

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
  lines are removed. When asked to fight the wolves she answers in her own words. You can retain individual originals. Read [the
  November sentences beside the proposed
  wording](https://github.com/treystar3/dnd_ai/blob/d1c73f0eeb8603f57cec9b50d7f78fd0c526229f/docs/handoff_maren/doc/sentences.md).

**2. Approve her history, including the teacher's name?** Dov cannot read his own map. Linnet is never late. Wilf, Maren's younger
brother, believes she does the guild's accounts. The three travellers were looking into trouble on the roads. Maren failed the D
test twice. Her stories include the goat, the cooper, the bucket and the rats. Ansa Pike died with a full draught on her belt.
This gives the drinking lesson a reason. The previous plan saved the teacher's name for a possible quest. You can still reserve it
and have Maren refer to her teacher without naming her.

**3. Keep five days after pay, ten after meeting without a hunt, and the letter?** She leaves at six in the morning. She stays
while travelling with you and gets extra time for days lost to death. If you completed the hunt with her, her letter and a draught
wait on the table. In a shared hunt, a character can receive the letter without receiving the contract pay. You can set different
intervals or leave word with the town alone. Asking every visitor to pass on her route was discussed. It is unbuilt and would need
a separate decision.

**4. Keep the four combat changes?** In a new campaign she gives a draught at acceptance and a replacement if she catches you with
none left. An older save from before the first wound can mark a draught as delivered even if you never received it. Across the
game, the item notes wait until you reach half health or an ally reaches 70 percent. This choice covers when to teach. Choice 7
covers who receives an item and where the notes appear. Her protection extends beyond the two set fights to other fights in the
hunt's wood while she is with you on the job. Random encounters there are suppressed during that lesson. She holds the troll for
two additional rounds instead of the three proposed in doc 48. If everyone is already clear she strikes in round two. If you give
the signal, even as an order, you spend the round guarding and she strikes. Other talk costs no round. If you keep playing rounds
and stay in her way without signalling, she strikes in round five.

**5. Keep hiring closed until the wolves are dead?** Both main and this branch hide the list from sign-up until the last required
wolf falls. The restriction ends before the troll and before pay. Hiring still requires a guild hall, and the troll intercepts the
return trip. The proposed line “The guild hires nobody out until your first hunt is done” could sound as if the restriction lasts
until pay. This keeps the first assessment focused on the player's own fighting. Doc 48 proposed earlier access to hired help.
Maren already has a different assessment when somebody fought beside you.

**6. Let the ordinary action interpreter handle lines to her?** This reverses the December instruction to keep her special word
rules (doc 77, line 821). It costs an extra read for a line addressed to her on the hunt. It lets a departure such as “Thanks
Maren, off to the north gate” reach the interpreter as a departure. This choice also includes the shared check on promises to
fight. It uses phrases and each speaker's combat role to request one rewrite of an unsupported promise. Doc 48 proposed asking the
model to declare those promises itself.

The six cases below in `data/replay/interp_cases.yaml` show how the tests changed. They check what the game does with supplied
interpretations. The live model can still misread the words.

| Player's words | Earlier expectation | Proposed expectation |
|---|---|---|
| you saved my ass back there, maren, thank you | A rule for Maren catches her name | Interpret it as talk to Maren |
| "Maren, tell me about yourself" | A rule for quoted speech to Maren | Interpret it as talk to Maren |
| Thanks Maren! | A second rule catches her name after thanks | Interpret it as talk to Maren |
| "Thanks Maren!" | A second rule catches quoted thanks | Interpret it as talk to Maren |
| I flip Maren a copper coin. 'For luck on the hunt. Keep it.' | Give the coin to her party slot | Give it directly to Maren beside you |
| Thanks Maren, off to the north gate | Tested at the board because the hunt could swallow the walk | Test leaving during the hunt, including thanks followed by movement |

**7. Keep the other shared changes?** These affect the whole game. You can identify any part to hold back.

- If a line names nobody and there is no current listener, the game can look back to the last person the acting character spoke
  with who is present and is not travelling along. If that fails it can still select the first person present.
- The combat interpreter chooses who receives an item. In Claude's trials, giving to an ally improved from 135 of 144 to 144 of
  144. Using an item yourself fell from 86 of 88 to 82 of 88. One miss was “I drink Maren's draught.”
- A passage that puts an absent person in the scene gets another try.
- A kept item shows its own words when examined. This lets players read the same letter again.
- A closed desk gives the clerk's hours.
- Teaching notes come last. The health thresholds are in choice 4.

Adopting the changes would require updating the November decisions in GOALS.md lines 151 and 153 about the points to tell, two
fallback pairs and the extra read. Lines 154 and 230 still use the old questions as examples. None of those decisions has been
edited.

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

### How the data describes Maren

`data/world/mentor.yaml` contains her events, dialogue facts and the rules for choosing among them. The shared selection and
writing code has tests with other characters.

| Key | What it holds |
|---|---|
| `npc` | Identity, fixed traits and concerns, 14 sample exchanges, four passage shapes and 98 facts |
| `day` | 38 rows for 27 moments. A row describes when it applies, what happened, the setting, relevant facts, up to four points, an optional question and written fallbacks |
| `gives` | Items each character can receive once, including the initial draught, a replacement, Maren's own draught and the carving |
| `saw`, `keepsakes` | Six strengths, five things to improve and seven animals. The first matching entry in each list wins |
| `stands`, `stays`, `letter` | Relationship at each stage, how long she stays and what her letter may say |
| `troll`, `troll_combat` | How the encounter starts, round rules and text |

engine/mentor.py:73 `now` reads the current stage, location, desk hours, draught, trust, days since pay and saved answers.
engine/mentor.py:87 `true_of` adds event-specific facts. At startup engine/mentor.py:443 `problems` checks conditions,
placeholders and punctuation in the data.

engine/noticing.py:25 `notices` reads the fight record each round. engine/noticing.py:48 `review` assesses the result when the
fight ends. Both work for any watcher and fighter.

### How the engine selects a moment

The same code runs for a click and a typed action. Each of eleven events (engine/mentor.py:52 `EVENTS`) starts at the action that
causes it. Apart from the initial approach and the letter, Maren's unsolicited actions and words pass through
scenes/mentor_actions.py:81 `mentor_event`.

1. Check that she is with the acting character. If she is absent, a later event can still qualify.
2. For each character, give the first eligible item they have yet to receive and show its note on their page.
3. Find the first eligible row in `day` that she has yet to say to this character. npc/unasked.py:64 `pick` and npc/unasked.py:71
`holds` check the conditions in table order. engine/mentor.py:93 `moment_of` fills the row with the current facts.
4. Queue the remark at scenes/world.py:6152 `remark_due`. A later remark can replace it during the same input.
5. At the end of the input, outside the transaction, scenes/world.py:6182 `say_remarks` requests the passage, shows it and records
that she said it. Game notes come last.

### How the words are written

npc/unasked.py:209 `passage` uses the same `npc_voice` call as a townsperson's reply. It supplies sample exchanges, recent
conversation, the speaker, surroundings, relevant facts, points to convey and the shape of the passage.

If a point is missing, a name is new, a gift never changed hands or the speaker promised to fight beyond their role, the game asks
again. The last answer that arrived stands. When an action in the passage fails the checks, the game can keep just the spoken
words (npc/unasked.py:265 `_tried`). If the initial call fails even after a gateway retry, an unsolicited remark falls back to the
written lines in its row.

### Her own words

The owner's blind choices (two sets, 26 December) went against the first new voice, and jokes left to the model were liked least.
The owner then described her: "a mix of brienne of Tarth from game of thrones and Kelsier from mistborn", with teasing that has
"to come across as genuine and from a good place". What holds the two together is that she does not save things for later, because
her teacher died with a full draught on her belt.

(Changed by f1133, section 8: the call is handed what a row knows, and no longer its words.) So a row of `npc.knows` may say in the person's own words what it holds (`says`). The first call still picks what bears on the
line. npc/unasked.py:223 `answer` hands the second call those words for the nearest row, or for one row a question, and the call
fits them to what was said and adds what she does. Once a character has been told, they get the fact without the words, so nothing
is recited twice. A row marked `brings` is a story she tells of her own accord when a line asks for nothing and comes near it
(config.SIM_BRINGS), and nearer to it than to anything else she knows (f1098). `own.manner` is how one person talks, in place of the rule for everybody. The written lines of a day's moment
are handed over as nearly what she says. All of it is for anyone written in data. The tests use a ferryman.

A line for which nothing is written is still the model's own, and plainer.

### How she answers

Once the ordinary action interpreter has selected Maren as the listener, two more calls produce her answer.

1. npc/authored.py:64 `known_lines` filters her facts to those true now and ranks them by relevance to the player's words. The
first call, `npc_conversation`, decides how to answer, drafts a plain reply and selects relevant facts by ID.
2. scenes/world.py:5981 `voice_for` and npc/unasked.py:223 `answer` supply the second call, `npc_voice`, with those facts and any
near matches to the questions attached to a row. They also supply her relationship with the speaker and her role in a fight. When
the player gives the signal to strike, that new situation takes precedence.
3. Usually the second call gets only sentences from the draft with a name or number missing from the supplied facts. When the
player asks about a place and none of her rows apply, it gets the whole draft. A reply fixed by the game, a real transfer or a
failed writing call can leave the plain reply on the page.

Claude found that supplying the entire draft could produce a flat repetition, while relying on the first call alone could select
the wrong fact. The current approach can still omit a needed fact.

A question she actually asked stays open for an hour of game time. The first call identifies the answer. The game keeps it if the
player's line contains all its words or at least half its significant word stems (npc/unasked.py:318 `answered`, npc/life.py:691
`apply_answer`). A table of roles and promises in `data/rules/reply.yaml` applies to anyone beside a fight, both in replies and in
unsolicited remarks (engine/reply.py:287 `oversteps`).

### The hunt and protection from a fatal blow

Accepting the contract triggers scenes/mentor_actions.py:302 `mentor_taking`. Maren follows the hunter through `engine/along.py`
without taking a party slot. A search in the wood during the hunt finds as many wolves as the contract still requires
(scenes/mentor_actions.py:385 `mentor_search`). A wolf left alive can mean another search. Characters together at acceptance share
the lesson. Each receives their own messages and gifts. When the holder hands in the contract, the lesson ends for everyone.

The fight's `floor_holder` determines who can catch a fatal blow (engine/combat.py:3905 `floor_by`). `Combat.mentor` controls
whether anyone can flee. Separating those checks lets Maren protect the player in a fight they can leave.
scenes/mentor_actions.py:66 `catches` selects her for fights in the wood during the lesson. If she is down or has left the fight,
she cannot catch a blow. engine/damage.py:322 `held_line` names both people.

### The troll's rounds

Skinning, leaving, resting or searching can trigger scenes/mentor_actions.py:415 `mentor_troll_comes`. The troll can intercept
someone who starts walking away (GOALS.md line 215).

1. The troll's first blow costs Maren 40 percent of her health. Her draught lands in the player's hand.
2. At the end of round two she holds the troll. She strikes immediately if everyone is clear. Otherwise the troll waits without
acting.
3. A question or ordinary talk costs no round. If she understands speech, including an order, as the signal that you are clear,
the game plays a round with you guarding and she strikes. A line recognised as all questions cannot be the signal
(npc/unasked.py:312 `all_questions`).
4. Before the hold the game refuses flight. During the hold it converts flight to a backwards move within the fight. Moving out of
reach can let her strike in that round.
5. If the player remains in the way without signalling through rounds three and four, she pushes them clear and strikes in round
five. Conversation alone can leave the fight waiting.

The combat logic lives in engine/combat.py:3338 `mentor_script`, engine/combat.py:3377 `clear_to_strike` and engine/combat.py:3389
`mentor_strikes`. The scene handles speech in scenes/combat_scene.py:997 `heard_by` and scenes/combat_scene.py:1012 `stand_clear`.
The interpreter distinguishes a waiting fighter from an observer using scenes/combat_prompts.py:48 `WAITS` and
scenes/combat_prompts.py:51 `HEARS`. The earlier version acknowledged the order but waited for a round that the order did not
start.

### The stay and the letter

A visitor's record holds the date they plan to leave. engine/pulse.py:1062 `stay_for` sets it, engine/pulse.py:1069 `days_lost`
adjusts it and engine/pulse.py:1078 `end_stays` ends the stay and informs the town. Maren gets one date when you meet and another
when you receive your pay. She has no deadline while travelling with you.

A character who completed the lesson finds the letter at the guild house after she leaves (scenes/mentor_actions.py:353
`mentor_letter`). It uses the facts from the morning of her departure, however late the player finds it (engine/mentor.py:135
`letter_to`). npc/letters.py:88 `write` checks the requested points and can ask once more. If no answer arrives the written lines
become the letter. Key Items keeps the displayed text for later reading.

### Older saves

Migration 23 (storage/migrations.py:418 `_v23_maren_goes_along`) moves Maren from a party slot to a companion role, even during a
fight. It records earlier gifts so they will not be handed over twice. A character separated from her by death can find her at the
guild house. Characters who knew her name still know it. She remembers the first four things they told her during an unfinished
lesson.

The migration sets her traits, concern and departure date. It creates a missing record only if someone has met her. If she already
left, it removes obsolete rows. One limitation remains. A save from before the first blood counts the draught as already
delivered.

### What f1059 removed

The commit removed 4,486 lines and added 1,366 across 132 files. The deletions include the following.

- Three model tasks specific to Maren, with their contracts, prompts and rows.
- Her scripted lessons and topics, party membership and flags, word rules ahead of the reader, and dedicated rows for quirks,
  memory and truth.
- The bracketed slot system in `engine/slots.py` and `data/rules/slots.yaml`. A startup check guards against leaving an unfilled
  slot on the page.
- Three tests of retired behaviour. `docs/design/48_build_log.md` lists the rewritten tests and the rules they still cover.
  `gone_937_test` checks for reintroduced dependencies.

This implements M10a, M10c, M12a, M12b, M13 to M19 and M21 to M25 from doc 48. M10b depends on question 5. M20 would have guild
staff explain the board and combat. M26 would have people who came looking for you say why. Both remain open.

### Changes shared with the rest of the game

| What | Where |
|---|---|
| Authored voices in unsolicited speech and replies | npc/authored.py:41 `own_of`, scenes/world.py:6010 `voice_of` |
| A fallback for unnamed speech looks for a previous listener present, excluding people walking along | scenes/world.py:4908 `last_talked` |
| Choosing the recipient of an item in combat | scenes/combat_scene.py:1448 `handed_to`, and `buff_for` in scenes/combat_prompts.py |
| Detecting people described in the wrong location | engine/phantoms.py:119 `elsewhere` |
| Reading the saved description of a keepsake | scenes/inventory_actions.py:711 `look_over` |
| Health thresholds and display order for teaching notes | data/rules/notes.yaml `health_share`, scenes/world.py:2070 `show_last_notes` |
| Giving opening hours at a closed desk | scenes/guild_actions.py:715 `desk_opens` |
| Checking promises to act in a fight | npc/life.py:501 `in_their_part` |

## 6. How it is tested

The scripts in `tools/sim` exercise the common rules with other characters as well as Maren.

| Test | Behaviour covered |
|---|---|
| unasked_1054_test | Row eligibility, duplicate prevention, retries for omissions and calls outside the transaction |
| own_voice_1055_test | Consistent voice, saved answers and restrictions on promises to fight |
| day_1056_test | Typed actions through the lesson, gifts, messages and missing data |
| day_more_1056_test | Clicks, multiple characters, different order, older saves and skipping the tutorial |
| floor_1056_test | Catching a fatal blow in an escapable fight, unavailable protectors and names on the page |
| noticing_1056_test | Agreement between observations and combat records |
| troll_1057_test | Responding to a signal, round costs, time to strike without a signal and the troll's inaction |
| handed_1057_test | Intended recipient of a draught when several people are named |
| notes_1058_test | Timing, display order and rollback of teaching notes |
| stay_1058_test | Departure date, duplicate departures, travelling companions and news in town |
| letter_1058_test | Required points, invented names and fallback text |
| after_1058_test | Time lost to death, finding the letter once and using facts from departure day |
| brackets_836_test, gone_937_test | Unfilled text fields and deleted dependencies |

**Measurements reported by Claude.** These figures came from the earlier model trials. The raw trial logs are absent from the
handoff.

- The town interpreter got 279 of 349 cases right before and 280 after.
- The combat interpreter got 28 of 32 right both times, across four runs of eight cases.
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

Of the newest voice: a thank-you is now and then read as "I didn't need you"; "What do we do now?" after the troll can miss what comes
next; and an answer to her own question ("What's the first thing you'll buy?") has no words written for it.

The live cases are in section 2. Claude also reported the following during development.

- "Run, Maren!" while she holds the troll can be taken as the word to strike.
- "Can I hold it?" (her sword) can lose her answer to the game's own line that nothing changes hands.
- Maren can say you still have her draught if you drank it and have another in your pack.
- When two players take the hunt together, only the contract holder gets the coin and experience. Both get the lesson and a
  carving.
- Her brother's answer comes three days after you told her what to say. The capital is 34 hours away by the game's own roads, so
  that is just possible.
- Each saved fight includes four lines about the troll, even in fights without Maren.

Other findings include a boast read as a paid bet, a narrator placing Maren at the inn while she was at the hall, and a clerk
shown at a shut desk. Help omits stamina, mana and healing. In an ordinary fight “Here, Maren, take it!” can become an attack
order when the item is unnamed.

## 8. After the troll, nothing is set (f1090 to f1149)

**Status.** The owner said yes to building this on 29 December 2026, on a branch of its own (claude/project-thread-xj5ios). Merged into main with their yes of 30 December 2026.
Six test players have played it on the real model; her words after the troll have still to be read by the owner in whole playthroughs. The goals reviewer and Codex
each read the first build (f1090 to f1100) and said to hold it, and said so again of the second (f1101 to f1115); f1116 to f1129 answer what they
found after that (meravia-evidence/2026-12-29_maren_one_plan/stage2: the reviews, and an answer to each finding).
f1130 to f1149 answer what the test players showed. f1152 to f1157 answer Codex's reading of eight whole days.

She is not sat down, no fire is lit and no hour is named. She has been through the troll with you, and Ansa is on her mind. What comes of that
goes by what you do.

| You | She |
|---|---|
| Ask about the sword, her teacher, the draught | answers then, one thing at a time, whenever it is |
| Sit with her and say nothing | is quiet too. After a first quiet stretch, now and then (four times in ten) she says one thing out of what you have both been through, once in a sitting. One of her own only if you have asked about her before, and only with nobody else there to hear it |
| Joke, thank her, say you drank it | answers that, as somebody who was there |
| Skin the wolves and go home | comes along |
| Ask to be left alone | leaves you be until you speak to her, wherever you go |

| Feature | What the engine does |
|---|---|
| f1090 | A question to somebody beside you in a fight reaches them |
| f1091 | What is around her is what is there: the dead, the hour, what she is doing, in place of a draw from a list. It is what the records hold, and no more: trees, weather and light are the place's own text |
| f1092 | Keeping somebody company is a deed (`engine/company.py`, `data/rules/company.yaml`): "I sit with Maren" is time spent with her, and so is saying yes when anybody asks you to sit or stay a while. Walking on together is a move like any other, and ends it |
| f1093, f1110 | What can get you killed in a fight is also said by the game, under her words: read once your line has done all it does, so that it is true, and once to a character |
| f1094, f1104 | `lately` tells her what the two of you did, for as long as it is `fresh`. What she knows of Ansa is six facts, each told only once her words hold it (`shown`: the words that must all be there, in one of the ways listed) |
| f1095, f1111 | The event `beside`, raised when a quiet stretch with her ends |
| f1096, f1113 | What a person written in data says is drafted three times, unasked or in answer, unless they are given their own words for it. The one that misses least is shown, then the one least like what they said before, and what is asked for again is taken only when it is no worse |
| f1097, f1105 | "She" and "he" in a question are whoever was last named in the talk (`people_of`), and what is known of that one comes first. Somebody else spoken of in the line itself ("my mother") is nobody of theirs |
| f1098 | A line nearer to anything else she knows does not set off a story of hers |
| f1099 | The lines written for what she is asked after the troll are gone; the facts stay |
| f1100, f1106 | A thing held up, or over your hand, is not a gift until it leaves their hand, or they tell you to take it |
| f1101 to f1103 | A yes answers the sentence that asked, and the one who asked it. The length is theirs, or the one you name |
| f1107 | Two characters: whose draught it was and whether she had one are told apart, she holds the troll until each of them is clear, and what one is told the other has heard |
| f1108 | Quiet asked of one person is kept by that person |
| f1109 | A body that is not your kill says so |
| f1112 | While she waits on a word, a question to somebody else in the fight is theirs |
| f1114, f1118, f1121, f1128 | Where a contract's quarry is still to be found, a look for its signs is the search for it, in its time and once. A sign is the quarry's when nothing calls it another's, it is of a foot the quarry has, and it is looked for on the ground of the place (`creatures.yaml` signs) |
| f1115 | A long talk is kept to the same last lines in play as in the save, so that opening the game again does not change whom "she" is |
| f1116, f1120 | An invitation is the clause that asks, taken once, by a word or by sitting down. A question of hers that a wait answers is one however she puts it. A line that sits down and does or says more keeps every step of it. A day of your own is refused as any wait of a day is |
| f1126 | Only the question she was to ask stands open, told by its own words (`asks` says), and a bare yes is to the last thing asked. "Leave me alone" ends the sitting: who sits down after it sits by themselves. "I keep sitting with her" is one more stretch with her |
| f1127 | "Be quiet, I'm trying to think" asks for quiet; "Keep quiet, there's something in the trees" is a warning, and changes nothing. Every row she has for the guild house says whether it is for somebody who asked her for quiet: to them she gives the carving, says what it is, and no more |
| f1117, f1125 | "Take it easy" gives nothing, nor does a last drop let fall; and somebody else leaning over the fire does not make a ring held out to you their own |
| f1119, f1124, f1129 | "Like a mother to you" is nobody else; "a woman at the gate" is. A line asked in the very words of something she knows is about that, and with no helper model every word of it counts |
| f1130 | With the troll in somebody's hands, "I'm clear" is the word to her once she waits on it, and before that it is stepping out of the way, however the fight's reader took it. One test player's line was read as running away and refused forty times, with no round between |
| f1131 | In a fight, a line that only asks strikes nobody, and one that speaks of a foe that cannot be talked to ("that's not a wolf") is for whoever is beside the character |
| f1132 | A draught that only heals stays in the pack while the one it is for is not hurt |
| f1133 | Her written answers are never handed to the call that finds her words: she is given what she knows, and three drafts are made of it as of anything else. Asked "were you scared?" she had given, whole, the answer written for another question. The written words are kept, only to know that a thing has been told |
| f1134 | A draft that makes a he of her teacher, or a she of Dov, or calls the character a boy when nobody has said so, loses to one that does not |
| f1135, f1136 | "You owe me one" is not "I owe you one"; getting up, and stretching, are acts that need no ruling |
| f1137 | Asked if something is there, or where it is, she says that she has not seen it when nothing she knows holds it. Two test players in three got tracks and a creek that were not there |
| f1138 | "Ok let's go back and get paid", said to somebody who goes along, is going: to the one place it names, or the town by them. One reading in four of that line was words alone, and she agreed and nobody moved |
| f1139 | Told "that was my drink" when she drank none, she says whose it was and that you have it still, or that it is gone. She had nothing to go on, and talked of being hungry. What she cuts at is a bit of wood and no more "kindling", for which the model lit fires that were not there (in four plays of fifteen), and nobody is "a man of your word" who has not said they are a man |
| f1140 | Told that you drank yours, she says that it was for drinking |
| f1141 | Told to stop following, she leaves you to yourself and says how: she gave her word to see you there and back, so she walks the same way a good stretch behind, and is seen well off from you until you speak to her. She had said she would stay behind, and then stood beside the player in town |
| f1142 | In a fight, a line to her that says you are clear, or that asks for a hand, is heard as that and never as an order she cannot take: one player said it three times and the troll fight never moved on |
| f1143 | A sum of money that nobody told her is not hers to name, and asked how much, how far or whether you have to, with nothing of hers on it, she says that she does not know |
| f1144 | She knows what a draught costs, that the skins are yours, that the troll is on no contract, that the board pays by the job, and that once the hunt is paid she is not coming out again with you |
| f1145 | She keeps the last twelve things you said to her, and is told of them when a line points back at one ("that thing I asked you for") |
| f1146 | A question in the second half of a longer line is heard as one: each sentence is read by itself too. She says that she is walking back with you when asked |
| f1147 | A word or two ("ah. trousers") no longer sets her off on an old story, and asked where the troll hit her she says that it hurts, and nothing of the lesson on wounds |
| f1148 | From the third review: a blow typed beside an order to her is struck; "get out of the way!" and "nearly clear" are not "I'm clear"; "let's go back and look for the tracks" goes nowhere, and a place is gone to only when it is; told to be quiet she stays where she was, and keeps away only when asked to; what is thought and not said is not remembered as said; told to say what she does not know, she is told as well that what is her own she says as herself; fifty silver is not fifty copper; and four things she knows are held to the time and place where they are so |
| f1149 | You are nobody's "he" or "she" to her by the back door either ("someone who faced a troll and kept his head"), until you have said which you are |
| f1152 | Hurt by the troll, she asks to stop a while only of somebody who has asked about her on the way. Of anyone else she asks nothing. How often she caught you is no tally past a few ("again and again"), and her hands do not go on shaking for hours |
| f1153 | A second reading of a line may change what is done, and never the words said: she hears what you typed, as anyone does |
| f1154 | A small thing that comes to nothing does not end a sitting. "Can we just stay here a bit", asked of anyone, begins one when they do not turn it down; "sit down" by itself asks nobody |
| f1155 | Of drafts as good, the one that says what she was asked is hers. When the same words tell two things of hers, the one you asked about is the one she has told |
| f1156 | What you said before, once it is pointed at, is with her for the next two lines as well |
| f1157 | "I am clear" is as good as "I'm clear" |
| f1158 | Whether you are out of her way is hers to hear, however it is said, from the troll's first blow on; and said once, it is not asked for again unless you go back in |
| f1159 | When the telling of a round leaves out that a foe fell, the game says it in its own line |
| f1160 | In a fight where nobody is a he, "he" and "his" in the telling are made hers in a sentence that names her and no beast, or that names neither and follows one that does. Where it could be anybody else's, or a man is told of at all, it is left as it was told, so some wrong ones stay |
| f1161 | "dont", "im" and the like are read as "don't" and "I'm" wherever somebody is asked for company or to be left alone |
| f1162 | What you have just done in front of her is told her, in the words you typed, so that she can read what you wrote in the dirt: only what the game took as done, and nothing hidden or only thought |
| f1163 | What somebody does beside their words never shows a blow landing on a foe: who strikes whom is the game's to decide and to tell |
| f1164 | Asked to keep away, she stays away while you walk on, unless you say something to her or ask her along; and Ansa was already dead when they found her, said so plainly, since she told a player that Ansa was still breathing |
| f1165 | Her name in a line only calls to her. "Goodbye, Maren." is among what may be asked of her, so any line with her name in it was near to it, and she was handed that she is in Parth some days yet |
| f1166 | What Codex found in eight whole days: "I am not clear" takes "I am clear" back and a step that came to nothing does not; what is done while she keeps away she did not see; a letter of a guessing game is no name; only what a player asks for counts as asked; a fall of yours is not told for the troll's; wiping your mouth does not make her colder; and beside her words you do nothing you have not typed |
| f1167 | What she makes of a line reaches her words: the reply's own note of it ("You want to learn how to write a word") is told with what the passage is for. Of her drafts with as little wrong with them the model itself reads which is said, by what is true and what was meant, and not the freshest. Asked to show how, she is not told to say she has not seen it; and she knows that nothing of the wolves has to be brought back |
| f1168 | Asked to be left alone, what she does about it is settled before she speaks, and her words are found from that however it was asked: "dont come with me please" is answered as "Stop following me" is. And nobody written in data speaks of a mother, a husband or a child of theirs that nothing written of them holds |
| f1169 | What a character does to their own body or what is worn on it, and to nothing else, is done, in the words typed: letting their hair down, wiping their mouth, a few long breaths. The game had answered that it could not be settled, so nobody had seen it |
| f1170 | "I run for the roots and shout to her that I'm clear" tells her so as "I'm clear" does, whatever they did to get there, unless it was a blow or put them close to it |
| f1171 | She tells of nobody that nothing handed to her holds: told of your apprentice, she makes up none of her own, and asked whom she first took out she tells no tale; nobody sends her out with beginners, and the guild asks for no proof of the wolves, and she knows both |
| f1172 | A mark on your own body can be shown to somebody ("I show her the crescent above my wrist"), and more of what is done to nothing but oneself is done |
| f1173 | With the beast in her hands, a climb to higher ground that this place has not is getting out of her way ("i jump the brambles and land clear on the far side"): it was refused every round, and she could not strike. Words put to the beast ("Back off, you brute") are not taken as said to her |
| f1180 | "Tell her to wait until I'm clear" is not "I'm clear", and the word is heard with a full stop or quotes in it. What you do to yourself is done by a list of verbs, so getting free, treating a hurt and throwing gear stay with the ruling. A mark on you is shown however the line puts it, and so is a thing lying here ("i turn the stone round to show her the fluff"); a thing you do not have is not |
| f1181 | Asked to stay on her side, over there or out of earshot, she keeps away, and does not hear what you say to yourself or to somebody else ("kit will you marry me"). The page says so, and that her name calls her back |
| f1182 | To run from the troll is to get clear of it, from the first moment: she has just told you to. A thing you only show her stays yours: a draft in which she keeps it is a wrong one. What she is at (the bit of wood) is left out of what her words are found from while one of her last two replies showed it: over the same lines, wood in 7 replies of 10 without this and in 1 of 10 with it |
| f1183 | What her first reading kept of a line says "their" of the player ("checking their gear", "their daughter"), and was handed on as hers: "You are checking her gear". So a haircut she was shown became a dent in her own armour. It is the player's now, and "my" and "me" there are hers |
| f1184 | Codex's fifth read. A shout at the troll, or "I'm clear! Wait, don't swing!", is no leave to swing, whatever her answer made of it; "Clear! Are you hurt?" and "Drink the draught. Clear!" are. Asked to keep away, she is not the one the game's own question is put by. Somebody else named in her note of a line stays that person. "I kick the chest open with my boot" is the ruling's to settle. The clerk pays on your word, and she knows it |
| f1185 | What a character did right before a line, with nothing said between, is told right beside the line, to the call that reads it and to the one that finds her words, and not among what she knows. What she is at is left out by the whole passages on the page: f1182 looked for it in her words alone, where it never is. A question of hers left unanswered is told once and let go |
| f1186 | What the word that you are clear is, is settled by the fight's own reading before her words are found for it, so what she says and what she does agree. "I'm clear! Don't swing, okay?" takes it back, "I drink the draught. Clear!" gives it, "I dodged it! Swing now!" is a word to her. What was just done is told as done or tried, and no longer once something was shown or somewhere gone. Who you taught keeps their own wrist |
| f1187 | What she knows of the pay says whose it is and when it is paid, and what she knows of the hunt says that you can set out at once. Asked by a player with rent due, she had it split between them and the leaving at dawn, with mules |
| f1188 | Asked to keep away, somebody comes when they are called for without their name too: "i call out for her", "I wave at him" |
| f1189 | The first time somebody is told of who is known only by sight, a passage says "an armored woman" and not "the armored woman", whoever they are (the owner, 2026-12-30). The storyteller was told "an" and wrote "The" in nine passages of ten |
| f1122 | What you used out of your pack is not called a draught when it was none. Who fell back is out of her way however long she holds the troll |
| f1123 | What you asked her about is kept apart from what you only heard (`Regard.drew`), and only that opens more of it unasked |

With no call to answer, a quiet stretch stays quiet. The written lines of the moments after the troll are kept for that case alone and do not reach the
call that writes her words. On the last day she stays, whatever a character she is fond of says to her brings her goodbye, as since f1055: that is for
the owner to read and rule on. The older facts that carry words for them (`says`) no longer hand those
to the call either (f1133): the words only show whether a thing has been told.
