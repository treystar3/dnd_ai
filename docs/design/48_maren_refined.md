# 48. Maren refined: the design

Design only. Nothing here is built. **Approved by the owner on 2026-11-25** ("Let's go with your recommendations", to the eight
questions near the end). It follows docs/design/47_maren_refined_brief.md and the owner's answers of 2026-11-25. Doc 42 is frozen:
this is a new step, 1m, added by the owner, placed after 1h and before card session 1. The wording proposed for doc 42 and
GOALS.md is at the end.

**Revised after that approval,** on a second review the owner asked for the same day. What changed is listed in the last
section. The owner approved the corrected wording for doc 42 and GOALS.md that day, and both files carry it.

Line numbers are from commit 349f670. They come from three read-only surveys and one review (`goals-reviewer`, 2026-11-25), which
read the code and did not run it. Where something is "to confirm", the row that depends on it confirms it in its own survey
before it is briefed.

**Pillars:** 2 (the game is a dungeon master: she stops taking the player's lines, and the game teaches its own rules), 4 (people
who feel like people: she is a person of the world, spoken to like one), 5 (her words are written in the scene), 7 (what a new
player must know is said once, plainly), 1 (what she says of her party and the troll is backed by her record).

## In a line

Maren becomes a person of the world. She walks up once, says what she would say, and holds nothing open. Her words are written by
the model from what has just happened and from who she is, by the request every townsperson's reply is built from. What a player
must be told to play is said by the game in its own notes. The world does the forcing. She is still in Parth when the first job
is done.

## What the owner decided (2026-11-25)

"Let's go with your recommendations. As for her dialogue her dialogue should be from the engine not the script when possible. I
disagree with the blind readers and believe in context of the scene she comes off as robotic when following the script."

The ten recommendations, as answered:

1. Addressed, she answers freely, as a real person of the world, by the same path as every townsperson. *Changed by the owner's
   line above:* my recommendation kept authored lines for the first hunt. They go. In the hunt she answers freely too.
2. What she wants for herself is her party, who are late and do not come.
3. The player does one thing for her, the draught in the troll fight, and her record remembers truthfully whether they did. No
   formal choice in the first hour, and no favour asked at the parting.
4. "She will stay a stranger" is retired as a rule about walking off. Kept for one case: a player who skipped sees an armored
   woman at the hall, unnamed until they speak to her. She walks up once per character, ever.
5. She stays in Parth some days after the first job, at the guild hall, an ordinary person to talk to, and does not join a party.
   The parting moves from the town wall to the hall after the hand-in, and it is not a goodbye.
6. The skip is one choice at character creation.
7. *Reversed by the owner.* I recommended her event lines be printed as written. They are written by the model in the scene.
8. The troll is part of the forced motions: on the skinning, or on the way out of the Greywood.
9. No gate on the town. One blind tester is told to ignore her, and what happens to them is the check.
10. The hiring lesson goes. She comes along outside the party until the troll.

**How I read "from the engine not the script", for the owner to correct.** "The script" is both kinds of written speech she has
today: the fixed lines, and the lists of points the model is told to cover with phrases to keep word for word. "From the engine"
is the model writing her speech in the scene. My first draft of this design broke that reading: for each beat it handed her a
paragraph of what she wants and how she feels ("It frightened you and it comes out sharp"). The review called that the script
under another name, and it was right. In this draft a beat hands her one thing, the fact of what just happened, filled from the
engine's own record. What she wants is on her record once, as it is for any person, and is not rewritten per beat. Written text
is left for the game's own notes, for the narration of two set pieces that are written today, and for the line she falls back to
when the model's does not come.

What that costs, plainly: with no points to cover, she may not say the useful thing. She may meet a newcomer and never mention
the guild hall. So nothing the player needs is left to her (the notes below carry all of it), and her beats are there to make her
a person, not to teach.

## What the surveys and the review found that the brief did not have

- **A new character starts in the south fields, not in Parth** (data/world/world.yaml:15). Parth is a 15 minute walk. Her
  approach cannot be part of the opening passage.
- **Townspeople have no way to speak unless spoken to.** The only path for a person of the world is the reply to a line
  (scenes/world.py:4028 `on_talk`, npc/life.py:432 `converse`, the task "npc_conversation").
- **No check stops a speaker promising a deed the engine never does**, for anyone, in or out of a fight.
- **No speaker is told anything about a fight they stand in.** The truth view has no fight facet.
- **She is not a person in the store until the tutorial ends.** Five places read the existence of the record "maren" as "the
  tutorial is over" (scenes/mentor_actions.py:167 and :176, scenes/party_actions.py:136, storage/migrations.py:96 and :106), and
  engine/entities.py:61 knows her by a reference of her own.
- **Her join command would open the day she is a present person.** `companion_join` (scenes/party_actions.py:131 to 160) asks only
  that her record exists, that she is present and not gone, and trust of 50. Her trust starts at 65.
- **The fight reads an order and a handed item by name only** (scenes/combat_scene.py:661 to 663, :1153). An ally the character
  knows only by look cannot be ordered.
- **The floor holds every fighter on the player's side**, hires too (engine/damage.py:443), and counts what it held once for the
  whole fight.
- **The owner already ruled on teaching hints:** "Once per save per kind" (GOALS.md:239). Nothing in the code does it: the
  skinning note is shown on every win.
- **A walk is never refused before it sets out for a barrier it has not met** (the owner's row at GOALS.md:212, scenes/world.py:3928
  to 3945). My first draft said otherwise and built on it.
- **The role `guild_contractor` brings more than hours:** the pulse credits the first contractor with settling threads and can
  leave her "nursing a fresh wound" (engine/pulse.py:635), the role's doings include "boasting about a wolf" and "asleep on a
  bench" (data/world/doings.yaml:170), and a contractor who leaves is replaced (data/rules/events.yaml:113).
- **No golden plays her**, but all three carry the data hash, so every edit to data/world/mentor.yaml or data/rules/questions.yaml
  sends them to the `rebless` skill with the one reason "the data hash moved".
- **`mentor["never"]` is set by 71 tests and every tool.** It has to keep working.

## The machinery, and why each piece is general

The first hour needs things the game does not have. Each is built for every case of its kind and tested on a case that is not
hers.

1. **A remark.** A person who is present says something about what has just happened in front of them. It is built from the
   request the ordinary reply is built from (who they are, how they talk, what they know, what they remember of this character,
   the scene), with the fact of what happened standing where the player's words would. One new model task.
   - *When it is asked:* last in the turn, after every required call and every passage of that turn: after the tail's passages
     and the births that follow them (scenes/world.py:2212 to 2215) and before the turn's record closes (:2217), so its words
     are in the record and pass the page's gate. A fight's round reaches the same point. It is an operation of its own: the
     call is made with no transaction open (a row of `asked_outside` in data/rules/budget.yaml, never a new name in
     RECORDED), and what it writes is committed inside. Asked last, it cannot take time from a required call.
   - *Its class under the budget:* optional, `later: dropped`. It is never put off to a later turn: a remark about a moment that
     has passed is worse than none. Dropped, or failed, its written fallback is shown.
   - *What it changes, and whose each is:* it moves no trust, gives nothing and offers nothing. It does mark that this person
     spoke last to this character (the talk's row, which is one per campaign today and is a debt doc 45 already names at :221),
     it sets `met` and, when they give their name, `name_known` on their regard for that character (by character id), and it
     writes the speaker's memory of having said it, naming the character.
   - *What the engine can decide for it:* that the speaker gives their name. When it has, the line is checked for the name, sent
     back once if it is missing, and the second answer stands, logged, as the owner ruled for every check that reads prose
     (GOALS.md:163). That check is for any speaker the engine told to give a name, not for her.
   - *Its second user in the game* is row M26: a townsperson who has come looking for the character and today arrives "without a
     word".
2. **A first-time note.** A table in data of notes in the game's own voice. Each row names what it hangs on and is shown once to
   each character, the record kept on that character. Some rows hang on an event. Others hang on a state of a fight read for one
   fighter at the end of a round, because the fight's events carry no fighter (engine/domain_events.py:763 to 786). Every
   character gets them, the ones who skipped the first contract too. The skinning note joins the table.
3. **Someone who goes along.** A new kind in data/rules/lifecycles.yaml for a person who walks with a character by their own
   choice: present wherever that character is within a range of places named in data, at any hour, never in the party, set down
   at a named place when the character goes outside the range. The row names the character. Whoever stands in the same place
   sees them, since a scene is shared. In the scene's `present`, they are spoken to like anyone and are already a bystander in a
   fight (scenes/combat_scene.py:736 to 754). To confirm: that they stay present through the fight.
4. **An ally known by look.** Orders and handed items find an ally by whatever the character knows them as, through
   engine/addressing.py, as talk already does. The class is every ally a character has not been given the name of; a townsperson who fights beside them is the case in the
   game today. What each character knows an ally as is kept per fighter for her alone today (`Combat.mentor_known`). The row
   keeps it for every ally.
5. **A stay.** A row in the world's state for a person who is in a town until a time: who, where, until when. The pulse ends it
   beside the camps (engine/events.py:215). The time is read on the place's clock.
6. **What a bystander is told.** Anyone who answers a line in a fight they are not fighting in is told how the fight stands, and what the game has decided they do in it: nothing but speak, or, for one who holds a floor,
   nothing but speak and catch a blow that would kill.
7. **A floor's telling.** The sentence the narrator is handed when a floor holds is built by the fight's helpers, for whichever
   fighter was held, and names the holder as that fighter's character knows them. What a floor held is counted by fighter.

Dropped from my first draft: a table of things that refuse a walk before it starts (it contradicted GOALS.md:212 and had one row),
and a table of reasons to refuse joining a party (it had one row, hers).

## Who she is in the store

One authored person, the record "maren", written in data (the `npc` block of data/world/mentor.yaml, grown to hold what
engine/mentor.py:533 hard-codes), made when a campaign opens. One per campaign. What each character is to her is kept by
character: regard is keyed by character id, and where the lesson stands is on each character's own record (`player.mentor`).

- **Her role.** Today's code would give her `guild_contractor`. She gets a role of her own in data/world/roles.yaml (the owner,
  2026-11-25), a visiting adventurer: the guild's knowledge and the hours 8 to 22, without the contractor's doings, credit and
  replacement. Her party, if they ever come, are the same kind. The row's survey lists every reader of a role before it builds.
- **What the page calls her.** Her epithet is "an armored woman". `NPC.label` (npc/models.py:148) gives her name to a character
  once that character's regard has `name_known`. `player.mentor["introduced"]` goes. The wolf hunt's posting stops naming her.
- **What she wants and knows, on her record once.** Listed in full below (K1 to K5), because they are the nearest thing left to a
  script and because they bind her return.
- **Her join command is closed.** `companion_join` is hers alone and is for her return. "Come with me" reaches her as any line
  does, and K4 is why she says no.
- **The two flags.** She is made unless every character of the campaign carries `never`, which stays the tools' and tests'
  switch: she does not walk up to that character and no lesson runs for them. The creation page's skip sets `skipped`, which is
  written today and read by no game code: she does not walk up, the board is the ordinary board, and no floor holds. She is
  still in Parth for them.
- **What she remembers** is written when it happens and names the character it is of. Today's memories are written once, at the
  end, whatever happened.

## Where the lesson stands, per character

`player.mentor["stage"]`: "" (not met), `met`, `board`, `hunt`, `harvest`, `done`. The six questions are gone, and with them
`invite` and `sign`. Beside the stage: the beats said, `found`, `troll`, `troll_done`, `gave_draught`, `never`, `skipped`.
Everything else in that dict goes (`since`, `chat`, `convo`, `reminded`, `waited`, `walked_off`, `introduced`, `talked_to_her`,
`spoke_at`, `opened`, the gesture counters, her own canon). What she and a character have said to each other is kept where it is
kept for every person.

**One of her, and more than one new character.** The party plays like a table (GOALS.md:67), so characters who stand together
take the lesson together: one approach meets every character present whom she may approach, the taking of the hunt moves the
stage for each one present at `board`, the floor already holds them all, and the hand-in is `done` for each one present. A beat
is said once for the scene and marked for each of them. Characters apart are another matter, because she can be in one place.
That limit is hers (her record's, so the campaign's). She goes with whoever took the hunt. The board holds only her posting for
a character at `met` or `board` while she is in Parth and free. While she is out, such a character reads the ordinary board,
and one who takes other work has started without her and is at `done`.

## Her first interaction, beat by beat

For each beat: what it hangs on, what the engine does, what the game says in its own voice, and the fact she is handed (E1 to
E13, listed in full further down). Every beat is said once per character, after the player's own line is resolved and told, and
none takes a typed line or holds a question. The next line the player types is read as what it says. If it is words to her, it
reaches her as it would reach anyone who had just spoken (scenes/world.py:4044 to 4084).

| | Hangs on | The engine | The game says | She is handed | Removed |
|---|---|---|---|---|---|
| 1. The approach | The end of the first turn that leaves the character in Parth, while she is about (8 to 22), for a character at stage "" she may approach (level 12 or under, no guild contract ever handed in, neither `never` nor `skipped`), and while she is free | She comes to where they are. The narrator tells her coming over from the brief that exists (`look_event`), as one required passage, once per character. Her remark follows the passage. The engine decides she gives her name. Stage `met`, or `board` for a character with a badge. She stays while they stay, then goes to the hall | Nothing here: N0 waits for the guild hall (f987, 2026-12-25) | E1 | The first line typed in Parth being thrown away ("Whatever you meant to do will have to wait") |
| 2. Signed in | `JoinedGuild`, at stage `met`, with her present | The board holds one posting, her wolf hunt, as today. Stage `board` | The join note that exists | E2 | The walk she led to the hall, her talk with the clerk and the trust it gave, the board speech, the hiring lesson |
| 3. The hunt taken | `ContractTaken` for her posting | She goes along (machinery 3) within Parth, its parts and the Greywood. Stage `hunt` | N1 | E3 | Her joining the party, "Signed for the both of us", and "let's go" walking the player to the Greywood for them |
| 4. Under the trees | Arrival in the hunt's place at stage `hunt` | Random encounters there stay off until the wolves are found, as today. The arrival's own passage is handed the fact that she stops at the first trees and reads the ground | N2 | E4 | The fixed paragraph that says so |
| 5. The wolves | The first search that finds them | The fight opens as today: three wolves at the character's level, no flight, the floor | "You can't run from this one." as today, P1 before the first blow, N3 | E5, and what every bystander is told (machinery 6) | The spoken list of commands |
| 6. First blood | The first round the character is hurt with a wolf standing | A healing draught goes into their pack, and the note that exists says so with her label | N4 | E6 | |
| 7. The floor | The first round the floor holds a blow for that character | Health stays at 1 and the recap names who blocked it, as today. The narrator's sentence names her (S1). A second draught if the pack holds none | | E7 | "a hand catches you" with no one's name on it |
| 8. The last wolf | The fight's end in victory | Stage `harvest` | The skinning note, now once per character | E8, with how often she had to catch them | The round-three advice |
| 9. The troll | The end of the skinning, as today. After row M23: or on the road out of the Greywood | The fight that exists. She is a fighter in it, the only fight she is one in | The narrator's paragraph that exists, or T1 on the road | E9 | |
| 10. She is hurt | After the troll's first round, its blow having landed on her | As today. New: whether the character hands her a draught before the fight ends is recorded (`gave_draught`) | N5 | E10 | "give Maren a healing draught" said by her |
| 11. Their word | After the second round | As today: she strikes on the order, or by herself after three rounds without one | N6 | E11 | "Still waiting on you. Say 'Maren, attack the troll'." |
| 12. The troll is dead | The troll fight's end | | | E12, with the truth of the draught | |
| 13. The hand-in | `ContractDone` for her hunt, in the hall, with her there. She has walked back with them; nothing is said at the town wall | The clerk pays and answers as today. Then her remark. Stage `done`. She stops going along and is at the hall. The board fills as any board does | | E13 | "This is where we part", the road out of town, her leaving before the hand-in |

**After.** She is at the guild hall from 8 to 22, a person to talk to, with what she remembers of each character. When the stay
ends (row M24) she leaves, the town hears it (M25), and her record says where she went. She does not leave while she is out with
someone. A character at `met` or `board` when she goes is released: stage `done`, and the ordinary board. Ignored from the
start, she waits at the hall and stops the player nowhere; that character's board holds her posting until she is gone.

## Spoken to

A line said to her is answered as any person's is. Her intercepts for quoted lines and for her name (orders 60, 70, 106, 107),
her own reading of who a talk is for, and her own answering call go. In the scene's `present`, she is found by "the adventurer",
by her look and, once the character knows it, by name.

What she knows when she answers: the guild's rules by her role; her own record (K1 to K5); where the lesson stands with the one
in front of her (L1 to L5, through the lines that already tell the clerk where a stranger stands, scenes/world.py:4548); and,
after row M20, how the board, a hunt and a fight are worked, as lore the guild's people share.

In a fight she is not fighting in, a line to her costs no round, as the owner ruled on 2026-11-24, and she is told what every
bystander is told. In the troll fight an order to her is an order, and any other line is answered.

## Everything written, in full, for the owner to read

These are drafts. Before they ship they are read blind, revised and read blind again, then read by the owner (GOALS.md:149).

### What the game says in its own voice

First-time notes, each shown once to each character. `{...}` is filled from the engine's record. They are written without "you"
where a form without a person reads well, so a group needs no second form of them.

| | Hangs on | The note |
|---|---|---|
| N0 | The first time a character without a badge stands in a guild hall (f987, 2026-12-25) | Anyone can read the board, but the guild keeps its contracts for members. It costs {fee} to join, tin badge included. |
| N1 | The first contract a character takes | {Place} is {walk} from {town} on foot. Contracts held are under Quests. |
| N2 | A character's first arrival at a hunt's place, holding the hunt | What a contract hunts has to be found first. Say "search for {quarry}". |
| N3 | The opening of a character's first fight | A fight is played in plain words: "attack the nearest {foe}", "guard", "step back", or an ability by its name. |
| N4 | The first round a character is hurt in a fight that allows items, carrying something that heals | Using an item does not spend the turn. Say "drink the {item}". |
| N5 | The first round someone fighting beside a character is hurt, the character carrying something that heals | An item can be handed to someone in a fight by naming them: "give {name} a {item}". It counts as an item used, and does not spend the turn. |
| N6 | A character's first fight beside someone who takes orders | One order can be given each turn, and it does not spend the turn: "{name}, attack the {foe}". |

Where the page is not the window, N1's second sentence reads: Type #quests to see the contracts held.

`{name}` in N5 and N6 is what the character knows the ally as, and row M4 makes that work when typed. To confirm in row M2b,
before the owner reads them: that a badge is what opens the board (N0), and that the fight reads "guard" and "step back" (N3).

The fight's pane, and the board:

| | When | The line |
|---|---|---|
| P1 | The first hunt, before the first blow | {Mentor} stands back and will not fight this one. |
| P2 | Words at a foe in a fight that cannot be talked out of | This one can't be talked out of. |
| P3 | A shield, or a step behind someone, aimed at a person present who is not fighting | {Name} is not in this fight. |
| D1 | A character tries to hand back her posting | This contract is not handed back. |

P3 replaces "No ally is near enough to shield." for that case only. D1 replaces a line of hers.

What the narrator is handed when the floor holds, as it reads for the player's own character and for a hire:

- S1: {harm} should have ended you, but {mentor}'s hand is there before the fall
- S1, a hire: {harm} should have ended {name}, but {mentor}'s hand is there before the fall

The narrator's set piece when the troll comes on the road out:

- T1: You have not gone a dozen steps toward the road when the birds in the canopy stop singing, one by one. Then the ground
  shivers: a slow, heavy footfall, and another. Something comes out of the treeline that is taller than the lowest branches,
  grey-green and ropy with muscle, its arms too long, its eyes already fixed on you.

Character creation, the last page:

- C1, the choice: Skip the first contract
- C2, under it: For those who have played before. The guild's board is open from the start, and no one sees you through your
  first fight.

Her record, the town's news and the journal:

- W1, where she went: left Parth to look for the party she was waiting on
- W2, the news: Maren Holt, the A-rank adventurer out of the capital, has left Parth. The party she was waiting on never came.
- J1, the journal while the lesson runs: A-rank adventurer out of the capital, waiting in Parth for a party that is late. She is
  seeing you through your first contract.
- J2, the journal after it: A-rank adventurer out of the capital. She saw you through your first contract and fought a troll
  beside you in the Greywood.
- J3, the journal of a character who knows her and took no lesson: An adventurer out of the capital, waiting in Parth for a party
  that is late.

Removed from the page: "Nobody else, while Maren is showing you the ropes." under the hire list.

### What she is handed (never shown; the model writes her words from these)

On her record, once. **These bind her return.** The owner set them as written on 2026-11-25, in one answer to all eight
questions; the owner may still change any when reading the lines.

- K1: Your party is out of the capital and was due in Parth days ago. They have not come and have sent no word. You are staying some days yet, in case they do.
- K2: Trolls keep to the hills and the old deep woods, far to the north. One in the Greywood is wrong.
- K3: You have seen more go wrong on the roads these last seasons than you used to, and it is part of why the capital sent you
  south. (Cut from what she says today, data/world/mentor.yaml:421 to 423; the wording is checked against it in the row. It is
  her own experience, and nothing in the world's state backs it: the model may build on it. That is as true of the line she
  says today.)
- K4: You will not join anyone's party while you wait for your own.
- K5: Her private reason for helping newcomers, as it is written today (engine/mentor.py:391), told only when asked.

My first draft had her think the troll stood on the road her party was due down. That was my invention, it decides something
about her return, and it is struck. The troll and the late party sit side by side in what she knows, and nothing joins them.

Where the lesson stands with the one in front of her, one line by stage, replacing the rows of `chat.stages`:

- L1, before they have met: You watch who comes into Parth. An armed stranger with no guild badge gets taken for a bandit here.
- L2, `met`: You have spoken to this one once. They carry no badge yet.
- L3, `board`: This one has joined the guild. There is a wolf hunt on the board you would start anyone on, and you mean to go
  along if they take it.
- L4, `hunt`: You are along on this one's first contract, a wolf hunt in the Greywood. It is theirs to do. You do not fight
  their wolves. You will not let a blow kill them.
- L5, `harvest` and `done`: You saw this one through their first contract.

The fact of each beat:

- E1: You have crossed over to an armed stranger who has just come into Parth. You have not met.
- E2: They have just paid {fee} and signed the guild's register. They wear the badge now.
- E3: They have taken the wolf hunt from the board. You are going with them to the Greywood.
- E4: You have reached the Greywood with them. There are no wolves on the path.
- E5: Three wolves have found you both and are coming in.
- E6: A wolf has hurt them. You have thrown them a healing draught from your belt.
- E7: A blow that would have killed them landed, and you caught them before they fell. They are on their feet with almost
  nothing left.
- E8: The last of the three wolves is dead. They killed all three. Then one of: You did not have to catch them. / You had to
  catch them once. / You had to catch them {n} times.
- E9: A troll has come out of the trees and is going for them. You are moving to put yourself between.
- E10: The troll's blow landed on you and not on them. You are hurt. They are carrying a healing draught.
- E11: You have the troll's blows on your guard. They lead here, and you are waiting on their word. If it does
  not come, you will strike anyway.
- E12: The troll is dead. You killed it, with them beside you. Then one of: They gave you a healing draught when you were hurt. /
  They did not give you a draught when you were hurt.
- E13: They have handed in the wolf hunt and been paid. It is their first contract.

Where the turn's own record already holds one of these as a fact (a blow held, an item given, a fight won, a contract taken),
the remark reads it from there and the row above is not written. The survey for row M1 says which.

### What she falls back to

Shown only when the call fails or the budget drops it. A line that fails a check is sent back once and the second answer stands;
a written line never takes its place (GOALS.md:163).

- F1, the approach (new): You carry that like you know how, and there's no badge on you. People here notice that lately. I'm
  Maren Holt. The guild hall's up past the square, and {fee} puts your name in the book. I'm stuck in Parth till my own people
  turn up, so if you want company on a first contract, I'll be at the hall.
- F2, signed in (cut from two lines that exist): Good. That badge is worth a lot more than {fee}. There's a wolf hunt on the
  board. Three of them, at the woodcutters' flocks on the edge of the Greywood. Take it, and I'll come along.
- F3, the hunt taken (new): Good. Head out when you're ready. I'll keep up.
- F4, under the trees (cut from a line that exists): Hold up. They won't be waiting on the path for you. Watch the ground.
  Prints, scat, fur caught on bark. If it's fresh, they're close.
- F5, the wolves (unchanged): "There. That's fresh. Draw!" and its seven fellows, then "This one's yours. I step in if you're
  dying." or "They're yours. Don't look at me."
- F6, first blood (cut from lines that exist): You're bleeding. Here, drink that. / That's blood. Catch.
- F7, the floor (unchanged): the three that exist.
- F8, the last wolf (cut from lines that exist): Nice and clean. Don't leave all that meat and hide lying in the leaves. Go on.
  I'll keep watch. ("Nice and clean." only when the floor never held.)
- The troll comes (unchanged): No. No, that's wrong. That's a troll. They don't come down this far.
- F10, she is hurt (new): Ugh. That one got me. That draught I threw you. Give it here.
- F11, their word (new): I've got it held. Say when.
- The troll is dead (unchanged): "Right. That's that." and the two lines that follow it today.
- F12, the hand-in (new): That's your first one in the book. I'm not going anywhere for a few days yet. My lot still haven't
  shown, and I'd sooner wait here than miss them on the road. You know where the hall is.

The two pairs approved for f847 on 2026-11-25 ("This one's yours. I step in if you're dying." and "No. You fight. I watch.") stop
being what she says and become fallbacks (the owner, 2026-11-25). P1 keeps the promise that the game says the rule before the
first blow, and it does not rest on a call that can be dropped.

## How the tutorial is forced by the world and not by her

| What holds the player to it | Whose rule it is | State |
|---|---|---|
| The board shows one posting, the wolf hunt, from the approach until the hunt is taken or she leaves | The guild's board | Exists |
| The hunt cannot be handed back | The guild's (D1) | Exists; the line was hers |
| The wolves cannot be fled or talked round | The fight's (pane lines) | Exists; P2 is new |
| No blow in the first hunt can kill | The fight's floor, told with her name | Exists; S1 is new |
| The fight can be won | Three wolves at the character's level | Exists |
| The troll comes | The wood's | Exists on the skinning; the road out is row M23 |
| The clerk signs and takes contracts from 8 to 18 only | The hall's hours | Exists |

She forces nothing. She can be ignored at every step, and the steps still stand.

What nothing forces, by the owner's decision: reaching the hall, joining, taking the hunt, and staying in Parth. A character who
walks back into the south fields can meet a fight with no floor.

## What is removed, and what replaces it

| Removed | Replaced by |
|---|---|
| Her intercept on the first line typed in Parth, and the line it threw away | The approach, at the turn's end |
| Six held questions, their rows in data/rules/questions.yaml, `mentor` in `open_questions`, `claims_mentor`, the let-go rows of f846 | Nothing. She holds no question |
| The "are you a bandit" reading (`stranger_read`, her one task still asked inside a transaction) | Nothing. RECORDED shrinks by one |
| The hall claim (`HALL_WORDS`, `mentor_going`) and the walk she led | The player walks. N0 is told in the hall (f987, 2026-12-25) |
| The walk-off, "She lets you by", `walked_off`, `questions.leaves_alone` | Nothing to walk off from |
| Two yeses as the skip | One choice at character creation, built first |
| The lecture on ranks, the board speech, "Does that make sense so far?" | The join note, N0, N1, and her answers when asked |
| The hiring lesson, her row in the hire list, her party row and its `tutorial` flag, the closed roster | She goes along; the roster is open |
| `mentor_speech`, `mentor_voice`, `mentor_chat` and their contracts, with their rows in budget.yaml, audit_log.yaml, sampling.yaml, guard.yaml and data/tools/lora.yaml | The remark and the ordinary reply. Deleted last, in a row of its own, after the troll fight stops using them |
| Her own frame for the narrator | The frame rule every person has |
| Her own addressing (`FORMS`, `mentor_addressed`, four intercepts) and `mentor_with` | She is in `present`. Deleted in the row that makes her go along, not before |
| The goodbye at the town wall; `gone` set as soon as the lesson ends | The parting at the hand-in; the stay |
| `companion_join` as a reachable command | Closed. It is her return's |
| "(with {name})" on the posting | Nothing |
| Sixteen keys of mentor.yaml nothing reads, and `mentor_opening` | Nothing |

Three files under data/measured name things that go (`mentor_chat` in two, `intercept:mentor_named` at live_gate.yaml:82). They
are written by tools and are not edited by hand. If a startup check fails on a measured row for something that no longer exists,
the fix is in the check, or the tool is run again.

## What is lost

- The cold stranger who thaws over four answers. It was most of her character in the first ten minutes.
- Being walked to the hall.
- A way to refuse the tutorial in conversation.
- Certainty about her words, twice over. A generated line can be long, can miss and can promise. And with no points to cover,
  she may say nothing useful at all.

## The risks, plainly

1. **She can still say she will do something and not do it.** That is the fault the plays recorded ("I've got 'em.", "Stay on my
   left side"), and no check in the game catches it for anyone. This step multiplies the places it can happen: from one
   free-answer path to thirteen written beats and every reply, five of them in the fight where the fault was found. Telling her
   what she will not do (L4, machinery 6) lowers it and does not cure it. The review holds that leaving the cure to Phase 2 is
   not consistent with pillar 1, and I agree. Row M13 is a narrow check, general to everyone standing by a fight,
   for replies and remarks alike: the line declares whether it says the speaker will do something in the fight, and where that
   is not what the game decided for them, it is sent back once and the second answer stands. What machinery 6 told the speaker the game decided they do is no
   fault to say, so whoever holds a floor may say they will catch a killing blow. The declaration is asked only of someone standing by a fight, so no other reply
   grows. The line is sent back once, as the owner's row has it, by the rule the gateway's checks about the world follow
   and not the wording check's (llm/gateway.py:397 against :403 to 406); M13's survey confirms how those are paid for. Its weakness is that it trusts the model's own declaration, which nobody has
   measured. The
   owner chose to build it now (2026-11-25).
2. **This is a rebuild of her, not a trim.** Thirty-two rows after two reviews, twenty-five of them before card session 1, most
   for `complex-builder`. One clause each is why the count rose from my first draft's nineteen. A smaller build exists: keep her as the special case she
   is, and point her existing free-answer call at the events. I do not recommend it. It keeps a second dialogue path for one
   character, and her return needs a real record in any case. But it is roughly half the rows.
3. **The step cannot ship behind a key with a control.** Doc 42's rule asks that of every measured change. Keeping it here means
   keeping both Marens in the code until after the session. The owner waived it for this step only (2026-11-25), with the bars
   below in its place.
4. **Each beat is a model call at the turn's end.** About thirteen over the first job, close to what she makes today, and today's
   are required where these are optional. My estimate is five seconds each on the owner's card; no per-task time has been
   measured. The approach adds one required narration, once per character.
5. **Her name is not guaranteed.** One check, one resend, then the second answer stands. A character can go through the hunt
   beside "an armored woman", and row M4 is what makes that playable in the troll fight.
6. **Hours.** She keeps 8 to 22 and the clerk 8 to 18. A character who reaches Parth at night meets no one until morning.
7. **An open roster during the lesson.** A player with coin can hire help for the wolves, and the floor holds hires too.
8. **Until rows M23 and M24 are built**, a character who does not skin meets no troll, and she never leaves Parth, so an ignored
   posting stays the only one on that character's board. No play in the step's gate runs long enough for the second to show, so
   the tester told to ignore her says nothing about her leaving.
9. **The reading corpus.** data/replay/interp_cases.yaml expects her intercepts at lines 49, 718 and 1737. Those doors are
   removed, so the expected door becomes the reader, in the same commit as the engine change, and the owner reads the new
   expectations as at f834. That is the engine's behaviour changed on purpose, not a case changed so a measure passes. Those
   lines then count in the reader's live rate, and the row reports the rate before and after.

## What it leaves open for her return

Kept in mind, not planned.

- She is a record from the first day, with what she truly remembers of each character: what they said to her, whether they gave
  her the draught, that they fought a troll beside her, or that they never took her up.
- Her party did not come, and the town knows she left to look for them.
- A troll was where no troll should be. Nothing has said it has to do with her party.
- A character who skipped knows an armored woman who stood at the hall. A character made by a tool with `never` knows no one.
- No promise was made to the player that the game cannot keep today.
- Her join command exists and is closed. Opening it is her return's.
- The owner's line stands: "Don't have maren stop the player again they arrive somewhere, but she eventually will be used for
  another quest line later down the line".

## The order of features

One clause each. Numbers are taken at build time, after f849. Each row migrates what it changes in saves made before it. Each
row that edits a file under data/ re-blesses the three goldens for the data hash alone, by the `rebless` skill, and says so in
its commit. Each row changes, in its own commit, the lines of the reading corpus and of the hour's script that it breaks. Every
row runs owned_state_633, actor_632, acting_character_630, output_channel_635, prepared_470 and data_check_once_776 beside its
own tests, and a row that deletes code lowers `LEFT` in actor_632 by what it removed.

**Before card session 1:**

| | The clause | Pillar | The class, and the case that is not hers | Who | Tests that reach it |
|---|---|---|---|---|---|
| M1 | A person who is present says something about what has just happened, last in the turn | 4 | Any person, any event. A smith and an event of the test's own; a speaker told to give a name who is not her | `complex-builder` | New. prepared_470, prepared_party_488, budget_data_459, hygiene_test |
| M2a | A note that teaches a rule is shown once to each character, from a table in data | 7 | Every first time. A note of the test's own, and the skinning note | `complex-builder` (the saved character, the turn's end, the fight) | New. line_voice_712, kept_lines_dash_620, page_words_848 |
| M2b | The first-time notes N0 to N6 are in the table | 7 | Every character. Tested with `never` set, so with no lesson. Its survey confirms N0 and N3 against what the board and the fight's reader accept | `complex-builder` (the fight's state, read per fighter) | line_voice_712, kept_lines_dash_620, page_words_848, new |
| M3 | A person goes along with a character by choice, present wherever they are within a range | 1 | Anyone who walks along. A made-up guide | `complex-builder` | New. The captive's tests, stop_people_755, rollback_declared_720, reopen_declared_751 |
| M4 | An ally is ordered, and handed things, by whatever the character knows them as | 7 | Every ally known only by look. A townsperson who fights beside the character and was never named | `complex-builder` (the fight scene, addressing, the fight's map of who knows whom as what) | orders_test, addressing_forms_841, new |
| M5 | The first contract can be skipped by one choice at character creation | 7 | A choice made at the Threshold, after the weapon's. It sets what the two yeses set today, to confirm | `complex-builder` (four files, the save) | creation_page_test, starts_test, saves tests, new |
| M6a | A visiting adventurer is a role in data, with the guild's knowledge | 1 | A role. Hers, and her party's if they come. Tested also on a role of the test's own | `builder` | tables_live_640, the roles' tests, data_check |
| M6b | Maren's record is authored in data and made when a campaign opens, in no place yet | 1 | An authored person. A second authored person of the test's own | `complex-builder` (the opening, saves, the five readers of her record, her join command closed) | mentor_test, know_again_test, old_player_row_747, tables_live_640, truth_test, players_638; the 71 `never` tests must not change |
| M7 | Her meeting is one approach, said at the end of the turn that first finds the character in Parth | 2 | A person who comes over. Its other case is a character with a badge | `complex-builder` (the turn, the questions) | mentor_test (a quarter deleted), tutorial_stages_461 and its fixture (deleted, its fence checks kept), question_lets_go_846 (most deleted), question_deed_833, actions_test:41, line_patterns_648:197, safety_test:49, intercept_test, engine/data_check.py:685, questions.py:472, interp_cases, hour_stub_830 |
| M8 | A line said to her in town is answered as any person's is | 4 | Any person in `present`. The class is tested; this deletes her special case in town | `complex-builder` (the talk step, the intercept table) | mentor_addressed_840, unsaid_825 section 8, prompt_test, context_test, world_facts_test, closing_490, addressing_forms_841:370, misread_818:208, interp_cases |
| M9 | She says something when the character signs the register | 4 | The second beat, on M1. It ends the board speech and the hiring lesson's words | `builder` | mentor_test:122 to 171, board_click_test:132 to 185 |
| M10a | From the taking of the hunt she goes along, outside the party | 2 | The third and fourth beats, on M1, M2b, M3. It ends her party row, her own addressing in the hunt, and the reference of her own at engine/entities.py:61 | `complex-builder` (four modules) | mentor_test:122 to 171, board_click_test, intercept_test:83 to 101, banter_test, hunt_rules_847, the fight services' tests that read `tutorial` rows |
| M10b | The roster is open during the first contract | 6 | The hire list, for every character | `builder` | hire_rows_479, new |
| M10c | The guild refuses to take her posting back, in its own line | 2 | D1. A posting marked in data as one the guild does not take back, the refusal the guild's and not a person's. A posting of the test's own | `builder` | board tests, new |
| M11 | Anyone who answers a line in a fight they are not fighting in is told how it stands and what the game decided they do in it | 1 | Everyone standing by. A townsperson present at a fight the test builds | `complex-builder` (the talk step) | hunt_rules_847, unsaid_825, new |
| M12a | The first hunt says, before the first blow, that she will not fight it | 7 | P1. The owner's rule that the game says so, resting on no call that can be dropped. Its survey settles whether the class is every fight in which someone who holds a floor stands by (a guard of the test's own); if a floor cannot be read so, the row applies the pane to her and says so | `builder` | hunt_rules_847:88, new |
| M12b | Her words in the first hunt are remarks | 4 | The hunt's four beats | `complex-builder` (the fight scene) | slots_836:285 to 320, mentor_test:171 to 295, page_words_848:988, reach_test, hunt_rules_847 |
| M13 | A line from someone standing by a fight that says they will do in it what the game did not decide for them is sent back once | 1 | Replies and remarks of everyone standing by. A townsperson present at a fight the test builds | `complex-builder` (the contract, the gateway) | New. The reply's contract tests |
| M14a | A floor's telling names who held the blow, for whichever fighter was held | 5 | The held fighter's telling. A hire held by her floor | `complex-builder` (the fight's recordings) | floor_shown_842:110, floor_holds_772:217, 511, 595, carrier_773b:152, outright_kill_773:247 |
| M14b | What a floor held is counted by fighter | 1 | Every fighter a floor holds. A hire | `complex-builder` (the fight's state) | floor_figures_842, floor_holds_772, new |
| M15 | Her words in the troll fight are remarks | 4 | The troll's four beats | `complex-builder` | mentor_test:295 to 420, breaks_after_action_770, fight_one_fighter_643, orders_test:69, assault_824:473 |
| M16 | Her record remembers what a character did, when they did it | 1 | Memories written at the deed, naming the character | `complex-builder` (the fight, a person's record in the save) | mentor_test (afterwards), know_again_test, new |
| M17 | The parting is said at the hand-in, in the hall | 4 | The last beat | `complex-builder` (three modules) | mentor_test (afterwards), playthrough1_test:29, small_ones_670:35, playthrough3b:244, leaving_said_664:40 |
| M18 | The three tasks that wrote her speech go | 2 | Deletion, with the closed join command's own lines | `complex-builder` (the contracts, five data files, the startup check) | mentor_voice_test (most deleted), prefs_636, closing_490, data_check's budget and ceiling checks |
| M19 | The hour's script plays the new first hour from its first line | 7 | | `builder` | hour_run_819:251 to 257 and 410 to 418, hour_stub_830:142 to 161 and 243 to 258 |

M6b's survey confirms, before the brief: that a line naming "Maren" cannot resolve to a record that is in no place
(engine/retrieval.py:46 to 60, scenes/world.py:4062 to 4072); that the journal's reader and the old end of the lesson
(scenes/mentor_actions.py:167 and :176) still run while the old flow does; that her regard is not seeded with her name known,
as engine/mentor.py:546 to 553 seeds it today; and whether anything that moves people reads her record once it exists
(engine/pulse.py:716, scenes/world.py:781).

**After card session 1:**

| | The clause | Pillar | The class, and the case that is not hers | Who | Tests that reach it |
|---|---|---|---|---|---|
| M20 | The guild's people can tell a newcomer how the board, a hunt and a fight are worked | 1 | Lore known to a group. The clerk | `builder` | world_facts_test, embed_test, new |
| M21 | A fight that cannot be talked out of says so | 6 | Every fight that bars it. A duel | `complex-builder` | hunt_rules_847, new |
| M22 | A shield aimed at someone who is not fighting says so | 6 | Everyone standing by. A townsperson | `complex-builder` | hunt_rules_847, new |
| M23 | The troll meets a character on their way out of the Greywood if they did not skin | 2 | An event placed for a character, met where their walk begins. Nothing like it exists. It is a world event's own spawn, met as it is, and not a road ambush, whose foes the owner's rule caps (GOALS.md:176). The walk is not refused (GOALS.md:212): it sets out and is met. Tested on an event of the test's own | `complex-builder` | mentor_test:295 to 420, the playthrough tests, new |
| M24 | A person placed in a town for a time leaves by the place's clock | 1 | Any stay. A made-up buyer. The length is `stay.days` in data/world/mentor.yaml, five proposed | `complex-builder` (the world's state, the pulse) | The camp's tests, know_again_test, new |
| M25 | The town hears when someone it knew has left | 1 | Any leaving. The buyer | `complex-builder` (the world's state) | leaving_said_664, new |
| M26 | A townsperson who has come looking for a character says why | 4 | The remark's second user in the game | `complex-builder` | The matter's tests, new |

**Order.** M1 to M6b first; nothing a player sees changes except the skip's place, the notes and the skinning note. M5 comes
before M7, because M7 removes the two yeses and the exception in GOALS.md rests on a skip existing.

From M7 to M10a, each stage of the lesson is carried either by her record or by the old flow, never by both, and while the old
flow carries a stage her record is in no place. M7 moves `met` to her record. It also carries `met` through everything the old
`invite` and `sign` stages did for the engine: the posting made at the signing, the move to `board`, the board that holds one
posting (today those hang on stages M7 removes, scenes/mentor_actions.py:877 to 893, engine/mentor.py:148). M9 moves `board`.
M10a moves `hunt` and all that follows. Each of the three rows' tests plays from the approach to the floor's first hold on its
own build, and counts one of her at every step.

*Added after a third review, in the build session of 2026-11-25. What the rule needs so that it holds at every commit:*

- **Her record leaves its place when a stage the old flow carries begins.** At M7 that is the signing (stage `board`), and at
  M9 the taking of the hunt (stage `hunt`): the old flow then stands her beside that character (scenes/mentor_actions.py:287),
  so her record goes to no place, and it comes back when no character is at such a stage. M7's and M9's tests count one of
  her with two characters stood beside each other at different stages.
- **M8 takes her own answering away only for the stages her record carries** (`met` at M8, `board` from M9). The code itself
  is deleted by M10a, as the table of what is removed says. So M8 keeps its place in the order.
- **M6b rewrites the five readers that take her record's existence to mean the lesson is over** (scenes/mentor_actions.py:167
  and :176, scenes/party_actions.py:136, storage/migrations.py:96 and :106) as readers of the character's stage or `never`.
  The journal's entry and the old end of the lesson must still run from M6b until M17.
- **From M10a to M17 the old goodbye at the town wall still ends the lesson.** Until M17 it also ends her going along, and
  her record goes to no place, as `gone` leaves her today, so the words that say she leaves are backed. M17 replaces it.
- **M10a changes who is present and not where a stage is set.** The stages after `hunt` stay where the old flow sets them,
  on each character's own record, and are hung again by M12b, M15 and M17.
- **M7's survey settles** whether engine/entities.py:61 can give her name to a character who has not been given it, once her
  record is present. If it can, M7 makes that reference read what the viewer knows her as, and M10a deletes what is left.

M11 before M10a, M12b and M13: M10a removes what tells her of the fight today (scenes/combat_scene.py:837 to 840), and M11
is what tells everyone standing by. M12a no later than M12b. M14b before M12b, which reads its count. M15 needs M1, M2b and M4. M17 needs M1
and M3. M18 after every row that still uses her speech path: M7, M8, M9, M10a, M10c, M12b, M15 and M17. M19 last before the
session.

**How it is worked** (the owner, 2026-11-25): a Sonnet survey before each complex brief, to settle that row's "to confirm" items;
the brief reviewed by `goals-reviewer` before the build; a fresh builder after a second round of findings and a new plan after a
third.

## Doc 45 section 2, row by row

New code takes `self.acting` and hands the id on. No row adds state to a module. A new line in a fight goes through `who()`,
`whose()` and `vb()` or names no person.

| Row | What it builds | Whose it is | What the rules ask of it |
|---|---|---|---|
| M1 | The remark | Said about one character's moment, by id. The words are one for the scene; the label on them is each viewer's. `met` and `name_known`: the character's, on the speaker's regard. The memory: the speaker's, naming the character. Who spoke last: the campaign's today, doc 45's debt | `simlib.two_characters`: a remark about the second is built from the second's regard, and the first's regard is as it was |
| M2a | Notes shown | A character's, on their record | `simlib.stood_beside`: shown for the second, kept on the second's record, still owed to the first |
| M2b | Nothing new stored | | A fight given a second character: N3 is owed to each fighter's character apart |
| M3 | Who goes along with whom | The row names the character | `simlib.stood_beside`, the two in different places: the guide is present for the second only |
| M4 | What each character knows an ally as | The fight's, by fighter id, read for the acting character | A fight given a second character who knows the name: one orders by name, the other by look |
| M5 | `skipped` | A character's | `simlib.stood_beside` with `skipped` on the second: the first is approached, the second is not |
| M6a | A role | The world's data | None owed |
| M6b | The record "maren" | The campaign's. Her regard for each character: that character's | `simlib.two_characters`: one reads "Maren Holt", the other "an armored woman" |
| M7 | The stage, the beats said | A character's, on `player.mentor`. That she is free: hers | `simlib.stood_beside`, the first carrying `skipped`: the second's stage moves and the first's does not. Then both new: one approach, and each is at `met` on their own record |
| M8 | Nothing new stored | | `simlib.two_characters`: the second, who has not been given her name, speaks to her by her look and is answered from the second's regard; the first's regard is as it was |
| M9 | Stage `board`, a beat said | A character's | `simlib.stood_beside`: the second signs and is at `board`; the first, who has not signed, is at `met` |
| M10a | Whom she goes with; the stage of each one present | The row names the one who took the hunt. The stage: each character's own | `simlib.stood_beside`, both at `board`: the second takes the hunt and both are at `hunt`. Then the first elsewhere: she goes with the second, and the first reads the ordinary board |
| M10b, M10c | Nothing stored. Each changes what is read for a character (the roster, the contracts held) | A character's | `simlib.stood_beside`, the second at `hunt` and the first at `done`: the roster and the refusal are read for the second. M10c's refusal is told to the one who tried |
| M12a | Nothing stored | The label in the line: each viewer's | A fight given a second character who has not been given her name: P1 names her as each knows her |
| M11 | What someone standing by is told | Built for the fight the speaker stands in | A fight given a second character: they are told that character's fight |
| M12b | Beats said | A character's | A fight given a second character: the remark is about the fighter's own character |
| M13 | Nothing stored | | A fight given a second character: the line sent back is the one said to them |
| M14a | The telling | Built for the held fighter, with the label their character knows | A fight given a hire and a second character who does not know her name: each telling names the right fighter and the right label |
| M14b | What a floor held | The fight's, by fighter id | A fight given a hire and a second character: each has a count of their own |
| M15 | Beats said | A character's | A fight given a second character |
| M16 | `gave_draught`; her memories | The character's; hers, naming the character | A fight given a second character: the draught is the second's, and her memory names the second |
| M17 | Stage `done` | A character's | `simlib.stood_beside`: the second hands in, and each one present is at `done` on their own record |
| M23 | The placed event | The row names the character it waits for | `simlib.stood_beside`, the two in different places: the second's walk is met, the first's is not |
| M24 | The stay; the release of characters she never took out | The stay: the place's, read on the place's clock. The release: each character's own stage | `simlib.stood_beside`, both at `met`: both are released, each on their own record |
| M25 | The news | The place's | None owed by character |

M18 to M22 and M26 store nothing by character beyond what the rows above built.

Not a debt, and said so here because my first draft called it one: her mood and her concern are one per person. Rule 4 is about
what someone knows of a character, and that is kept by character.

## The gates, and the keep bars

Two gates, so that card session 1 starts only after a gate has passed, as doc 42 asks of every later phase.

**1m's gate, on the build that has M1 to M19, before card session 1:**

- The suite green, and each row's test passing on its case that is not hers.
- The written lines above read blind, revised, read blind again, and read by the owner.
- The opening and the first job played blind by two testers and by one told to ignore her, every claim checked against the
  records.

**The gate of M20 to M26, after the session:** the suite green, and each row's test passing on its case that is not hers.

The two blind plays of 1h's gate are played on the M19 build as well.

Bars, written before anything is played. The first two are a checker's reading of the records, as in the plays of 2026-11-25;
no field counts them.

| What is counted, from the records | The bar |
|---|---|
| Typed lines of the player's that she took | None |
| Lines of hers in the wolf hunt, replies and remarks, that say she will fight | None. One or more fails the gate: M13's declaration is replaced by a read, and the plays are repeated |
| Testers who finished the first job, of the two not told to ignore her | Both |
| Places the tester told to ignore her was stopped by her | None. What became of them is reported, with no bar |
| Turns over 60 seconds, and required calls that fell to a stand-in | Reported beside the same counts from the plays of 2026-11-25, with no bar |
| Beats that fell back to a written line | Reported, with no bar. No baseline exists |
| Characters who finished the hunt without having been given her name | Reported, with no bar |
| The reader's live rate before and after the corpus lines changed | Reported, with no bar |
| Things she said she would do outside a fight and did not | Reported, with no bar, and handed to Phase 2 |

## The eight questions, and the owner's answer

The owner, 2026-11-25, to all eight: "Let's go with your recommendations".

1. **The key and the control.** Doc 42's rule (GOALS.md:158) is that every measured change ships behind a key in data with a
   control, waived before for H5, H6 and H10 only. *Answered:* waived for 1m, for this step only, with the bars above in its
   place. Keeping it would have meant carrying both Marens, and every fence that counts her code, until after the session.
2. **Hints once per character.** The owner's earlier answer for the skinning note was "Once per save per kind". *Answered:* every
   teaching note is once per character, the skinning note among them.
3. **The narrow check (M13).** *Answered:* built now, on the model's own declaration, before card session 1.
4. **A sentence of fact per beat** (E1 to E13) and her wants once on her record (K1 to K5, L1 to L5). *Answered:* this is inside
   "from the engine".
5. **K1 to K3 bind her return.** *Answered:* set as written.
6. **The f847 pairs.** *Answered:* they become fallbacks.
7. **Her role.** *Answered:* one of her own.
8. **The cut line.** *Answered:* M20 to M26 after card session 1.

## The wording, made on the owner's yes

The owner, 2026-11-25: first "doc 42 only", and a row and a paragraph went into doc 42. The second review found they
contradicted doc 42's own rule (a session before the step's gate) and stated as fact what was mine to claim ("change nothing
it measures"). The owner then, the same day: "Yes you can make these changes, you can also update the goals.md". Everything
below is now in doc 42 and GOALS.md as written here.

**Doc 42, the 1m row, as proposed now (the "What" cell loses M20 to M26; the gate is as it stands):**

> | 1m, Maren refined | *Added by the owner on 2026-11-25, after ten blind plays (docs/play/2026-11-25_blind_five; docs 47 and 48):* M1 to M19 of doc 48 | The suite green; each row's test on a case that is not hers; the written lines read blind twice and by the owner; the opening and the first job played blind by two testers and by one told to ignore her, their claims checked against the records, against the bars of doc 48 | | |

**Doc 42, a new row after card session 1:**

> | 1m, the rest | *Added by the owner on 2026-11-25:* M20 to M26 of doc 48 | The suite green; each row's test on a case that is not hers | | |

**Doc 42, the paragraph, as proposed now:**

> **Maren refined, 2026-11-25:** ten blind plays, five with her and five without, found that she is what makes a first job
> winnable and that her cost is the player's typed lines. The owner: "Okay we will keep one maren and refine her", and "Let's
> move the maren design to the top". So a step of its own, 1m, is built after 1h's rows. Rows M1 to M19 of doc 48 come before
> card session 1, whose baseline and whose first hour would otherwise be taken on a first hour about to be replaced, and 1m's
> gate is taken on that build. Rows M20 to M26 follow the session, with a gate of their own. The owner's own hour can reach two
> of them: M20, if she is asked how the board or a hunt is worked, and M23, if the Greywood is left without skinning. The
> session's notes say whether it did. The two blind plays of 1h's gate are played on the build that has M1 to M19. The step is
> new scope, added by the owner. It ships with no key and no control, by the owner's waiver for this step only, against the bars
> written in doc 48. The owner has not said phase 1's gate is passed.

**GOALS.md, a row at the head of the owner's decisions:**

> | Maren refined, the owner on 2026-11-25, after ten blind plays: "Okay we will keep one maren and refine her", and to the design's ten questions, "Let's go with your recommendations. As for her dialogue her dialogue should be from the engine not the script when possible. I disagree with the blind readers and believe in context of the scene she comes off as robotic when following the script". To the design's eight further questions: "Let's go with your recommendations". What it changes: one authored Maren, a person of the world from a campaign's first day, who walks up to a new character once and holds no question; a line typed after she speaks is read as what it says. What she says, at her events and when spoken to, is written by the model in the scene by the path every townsperson's reply takes, from the fact of what happened and from her own record; written lines are for the game's own notes and for when the model's line does not come, and the two pairs approved for f847 become such lines. What a player must be told to play is the game's note, shown once to each character, which changes "Once per save per kind" (review Q6) to once per character. The world forces the first job (one posting, no flight, the floor, the troll) and she forces nothing; no gate is put on the town. She wants her party, who do not come; the player may give her a draught in the troll fight, and her record keeps whether they did. The parting is at the hand-in and she stays in Parth some days, joining no party, then leaves by the place's clock. The hiring lesson goes. The tutorial is skipped by one choice at character creation, and a character who skips has no floor; the exception below stands. A line from someone standing by a fight that says they will do in it what the game did not decide for them is sent back once. The step ships with no key and no control, waived for this step only. This replaces, in the row of 2026-11-24 on who a line is for while she is with the player, her stages, what lets each go, "she will stay a stranger" and her reminder, and the parts of f833's row that are about her. These stand: "don't let Maren fight the wolves she only enters for the troll"; that a line addressed to her there is hers to answer and spends no turn; that no model read is added to each line typed while she is beside the player; and "Don't have maren stop the player again they arrive somewhere, but she eventually will be used for another quest line later down the line". | doc 48 |

GOALS.md lines 54 and 287 ("Maren's tutorial may be the same every run, because it can be skipped") stay as they are.

## The review, for the record

`goals-reviewer` read the first draft against GOALS.md and doc 45 section 2 on 2026-11-25 and found four things blocking and ten
to fix. All are answered above. The blocking four: the order would have left the game without a skip, with a reachable join
command, with deleted speech tasks still in use, and with a corpus that failed the suite; three notes told commands the fight
does not accept for an ally known by look; fallbacks were shown where the owner's rule lets the second answer stand; and the
step had no key, no control and no bar. What it changed most: the per-beat paragraphs of what she wants became one sentence of
fact, two tables with one row each were dropped, and nineteen rows became twenty-six with a cut line.

A second review, of the rewritten doc, on 2026-11-25 after the owner's approval, found two more things blocking and nine to
fix. Blocking: the new approach would have landed before anything made the posting, so the first hunt lost its floor until two
rows later, with two of her in the game meanwhile; and card session 1 was set before the step's own gate, against doc 42. Both
are answered above (the order's rule that a stage is carried by her record or by the old flow and never both; two gates). Also
changed: seven rows split so each holds one clause, five rows moved to `complex-builder`, the narrow check widened to her
remarks and taught that catching a blow is hers to say, three lines corrected where they promised what the engine does not do
(K1, E11, D1), and the wording proposed for doc 42 and GOALS.md corrected. 

A third review, of what the second revision changed, was made by `goals-reviewer` at the start of the build session (2026-11-25,
commit 59941af), and found sixteen things. Fixed here, none changing a decision of the owner's: the order left two of her at the
hall from M7 and a line to her unanswered at `board` after M8 (the added list under "Order"); M11 moved before M10a; M13's
resend made unconditional, as the owner's row has it, and its exception worded for whoever holds a floor; M6a, M10c and M12a
given a case that is not hers; M8, M10b, M10c and M12a given the second case rule 8 asks. Not taken: splitting M10a's stage
moves into later rows, because M10a moves no stage (the list says so). Left for the owner, and written in
docs/design/48_build_log.md: doc 42 does not say the owner's yes to building 1m before 1h's gate, or whether phase 2 waits on
the gate of M20 to M26; the gate's "each row's test on a case that is not hers" cannot be met by the rows that only apply
the machinery to her (M2b, M9, M12b, M15, M17, M19); and the bar that would replace M13's declaration with a read may meet
the owner's rule that no model read is added to each line typed while she is beside the player.

## Found while building (the build session of 2026-11-25)

What the surveys and the builds found that this document had wrong about the code, row by row. None changes a
decision of the owner's; where one might, the row was not built and docs/design/48_build_log.md says why. The log
holds the evidence and every decision made for the owner.


**The order, as built.** M4 is built before M2b (N5 and N6 name an ally as the character knows them, which M4 keeps). M7 is
built as two commits: M7a brings the approach in and shuts the old entry points, M7b deletes what M7a left unreachable.
M6a and M9 are built by `complex-builder` (each reaches more than two modules).

**M1 (f850).** "Where the turn's own record already holds one of these as a fact" (above, under the facts of the beats): the
turn has no one record. A blow held is in the fight's facts, an item given is a ledger row, a contract taken is a domain
event. So each beat's caller builds the fact it hands over, and the remark reads none itself. The remark's cap per turn
(two, in data) and the flag that keeps the first meeting's trust for the first typed line after a remark are not in this
document's machinery and are in the build. With no fallback, a dropped or failed remark is given back whole and counts as no
fault. Two cuts to the remark's system prompt are owed by M7a, its first caller: "summarise the lesson of the moment" now
reads as an order, and the rule against making up a shop or a craftsman went with a sentence about answering.

**M2a (f851).** "The record kept on that character" (machinery 2) and "kept on the second's record" (the doc 45 table): what a
character has been shown is kept by their id in one row of the campaign's key/value table, not as a field of the saved
character. Whose it is does not change. A trial's opening is a fight's opening, so a note hung there is shown in a trial
unless its reading turns a trial down. The end of a fight is not read on a win by taming alone or when the foes got away.

**M3 (f852).** Machinery 3 does not say how someone set down rejoins. As built: they wait where their own record stands and
are taken up when the character comes to that place, within the range. Nobody is left at a road stop. A going-along ends
when its person is removed from the world, by whatever removes them. The arrival step takes the character's id. Captives
are untouched; a captive is not held off the pulse's "move" or a town's fall today, which is a fault of its own and not
this row's.

**M4 (f853).** Machinery 4 as built: the fight's map holds what each character in it knows each ally with a person behind
them as, and is written at the fight's start, at each round's door, before an order, before an item is used and when the
fight is saved (not only at the round's door). The pack a hand-over takes from is still the scene's own character's. The
narrator's brief, the reader's list of allies and the fight's facts still carry an ally's name: this row's lines withhold a
name the narrator can still say, and no row of this document rights that.

**M2b (f854).** The notes as shipped differ from the table above in their words: N0 (a badge opens taking a contract, not the
board, which anyone may read), N1 ("on foot" dropped; the terminal says to type #quests), N3, N5 and N6 (plainer sentences),
N4 ("use", not "drink"). N0 and N2 are read at the turn's end, since nothing is published when a character first stands in
a town. `{foe}` is a foe's kind and never a person's name, so N3 is not shown in a trial against a person. An order now
finds a foe by its kind, because N6 teaches that form. N3's "guard" and "step back" and N4's "use the {item}" are read by
the model and are unmeasured. The build log holds the texts.

**M5, built as f855.** The choice is on creation's last page (the attributes): a box in the window, the word `skip` answered
at the confirm in the terminal. It sets what the two yeses set (`mentor["skipped"]`, stage `done`) before the first save, so
M7 removes the two yeses with nothing else to change. Lines C1 to C3 are in data/rules/look.yaml (`skip_first`), drafts. C2's
"no one sees you through your first fight" is to be read again after M14b.

**M6a, built as f856.** Not routine work: every role was offered to the model in ten places, so the row carries a key on a
role (`invented: false`, "held only by people written in data") and one helper those places read. The loader refuses such a
role in a place's `residents`, so M6b and every later row place her through her own record, never through places.yaml or a
town's anchors. A situation cannot cast a holder of such a role.

**M6b, built as f857.** "When a campaign opens" is the scene's opening: a step there makes her record when the save holds
none and some character does not carry `never`, which also serves old saves, so no numbered migration was added. "In no
place" is an empty `location` with an empty `gone`. Two of "the five readers" (storage/migrations.py:96 and :106) are steps
for saves below version 7 and were left alone. The journal's lines by viewer (J1 to J3) moved to M7. A record in no place and
not gone is not found by name (one predicate in npc/authored.py); M7 to M10a rely on it while the old flow carries her. Her
block's `personality` speaks of the first contract as done: M8 must change it before it is read.

**M7a, built as f859** (before it, f858: three sentences of the remark's system prompt that f850's cuts had left damaged,
its own commit). The row is two commits: f859 shuts every way into the old approach and builds the new one; f860 (M7b)
deletes what nothing reaches. What the code needed that this doc did not say:
- The approach is its own step, `bring_over`, not going along (M3) and not the remark alone: it places a record, reads the
  people here again, adds a row to the turn's record, queues the narrator's passage and notes the remark.
- It runs in a typed line's tail only. A remark noted in a pane command's tail waits for the next input (true of any
  remark, f850).
- One of her at every commit needs a rule the "Order" paragraph does not give: the old flow's her stands beside a character
  only while her record stands in no place; her record is taken out while any character is at `board`, `hunt` or `harvest`
  and put back at the hall when none is. Taking a record out of its place ends the scene's talk with it, silently.
- One remark for all standing together: `remark_due` takes the others it is also said to (`also=`).
- E1 says "armed"; f385 says nobody empty-handed is called armed. The fact has a second form without the word, used when
  any of those it is said to is empty-handed, and F1 is not handed to them. F1 is also not handed to a character with a
  badge or in the hall (its words would be false).
- The old `sign` stage carried a desk rule that reads "here's the joining fee" as joining. It is read at `met` now,
  otherwise unchanged; whether it stays is the owner's (the build log, M7a, decision 4).
- "She left alive" is a key in the world's state (`mentor_moved_on`), written by the old end, not her record's `gone`
  words. M17 keeps or replaces it.
- The journal by viewer has a case this doc does not name: a lesson ended without the troll (reads J3).
- Tests rewritten that the row does not name: hour_stub_830 and hour_run_819 (each used her questions as "a question a
  script answers"), intercept_test, mentor_addressed_840, actions_test, authored_person_857, playthrough3b.
- Migration 19 for old saves (an open question of hers cleared, `invite` and `sign` to `met`).

**M7b, built as f860.** The deletion. Two things this doc's table of what is removed did not see: `_past_asker`,
`own_deed_in`, `told_now` and most of the `going:` block are read by the sale's question and the waits, so they stay (only
`leaves`, `away`, `keep`, `verbs` and the "going" way of letting go were hers); and five `approach.topic_*` keys are read by
her old answering call until M18. `mentor_narrate` stays (one test reads it; no row names it). The nine tests that used
`stranger_read` as a cheap task use `canon_check`. Row M7 is done with this commit.

**M8, built as f861, in one commit (no M8b).** What this doc had wrong or left open: (1) "by her look": the engine's forms
of address know a role and a name; the reader's request already lists her by her look with her id for a character not
given her name, and that is what stands (measured on the card, session 1). (2) K cannot go under WHAT YOU KNOW: what is
there can be named as revealed and is then saved on the character. It is handed with the lines about the moment. (3) L1 to
L5 ship word for word and are handed only where true of the listener: L1 not to the empty-handed or the badged; L2 only at
the first reply after her approach ("spoken to this one once" is false after it, and nothing else counts exchanges), so
from the second reply at `met` nothing is handed, which the owner may want reworded; nothing at `met` with the badge; L5 at
`done` only where the lesson ran to its end. (4) A remark is handed the always rows of K and no L line. (5) Her special
case in town is not deleted here: it still serves `board`, `hunt` and `harvest`, and goes with M9 and M10a.

**M9, built as f862.** What this doc had wrong or left open: (1) "`JoinedGuild`, at stage `met`, with her present" is read
as the signing itself (`on_join_guild`, by the character's id), not the end-of-turn poll: a signing by the pane would have
been remarked on a turn late. The poll stays for a badge gained another way and says nothing. (2) The signing moves the
stage only in her town, as the poll always did. Signed in another town's hall, the stage stays `met` and the poll moves
it, with no words, once the character is back in Parth. (3) F2 names her posting, so it is the fallback only while that
posting stands untaken on the character's board; otherwise a failed call shows nothing. (4) This doc lists no migration
for M9. One was needed (20): a save at `board` made under the old lesson holds her party row, and with her record now at
the hall that would be two of her. (5) M9 moves no board: the fall-back for a character at `met` or `board` reading
another town's board is M10a's. (6) Between M9 and M10a she is a person at the hall at `board` and a party member from the
taking; M10a ends that.

**M11, built as f863.** What this doc had wrong or left open: (1) "nothing but speak, or, for one who holds a floor,
nothing but speak and catch a blow that would kill" is not true of her as this doc's own beats 6 and 7 stand: the game
has her throw a healing draught at first blood and give a second after the floor holds. The floor's line as built says
what she does and what she never does (strike, lead away) and does not say "nothing else". **The owner's to settle**
before M13: the draughts stay and the sentence widens, or the draughts go. (2) The floor had no holder on the fight; it
has one now (`floor_holder`, a person's id; an old save's floor is read as hers). (3) The telling is handed in the decided
reply's decision under that request's own header for what else is so, not under the header the other forms use. (4) A
person standing by can step away from the place, so both decided lines say "in the fight". (5) A hire held back from the
fight and a work offer left mid-fight are outside this row and named as owed. (6) Another character in the fight is
named to the listener only as that listener knows them.

**N0, moved to the hall (2026-12-25).** The guild explains itself the first time a character stands in a guild hall, not on
arriving in a town that has one; the words were approved by the owner with the fourteen changes (f987, docs/design/85).
