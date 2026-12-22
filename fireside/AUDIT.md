# What holds Meravia back

22 December 2026, on main at 27668ff.

You asked for every past decision to be open. This is what I found, what I would turn round, and why. The side version in this folder is the
other half of the answer: it is built on the opposite of the first decision below.

**How it was done.** Nine AI readers went through the code, the design docs and the recorded plays. Others then tried to prove each finding
wrong, by reading further, counting again and running the game with the tests' stand-in for the model. A good many first claims fell, and are
gone or cut down to what could be shown. Two of Codex's reports of December came in as well, its review of the project and its trials of the
model. Both lie on branches, and no page on main names either. A last reader then checked this page against its sources.

**What it cannot tell you.** Nearly every recorded play is by an AI, on builds of 11 to 26 November. Nobody has put a mark for fun on the game
as it stands. I can show where the game breaks its own promises. I cannot show how much better it would feel if it kept them. And every figure
for fireside comes from another packing of the same model, on a processor and not on your card.

## The short answer

The rules, the dice and the records are good. What holds the goal back is the idea they serve: **nothing lasts unless the engine has a name for
it.** The model may only describe what the engine has already decided.

For coin, dice, wounds and saves that is right. Applied to everything, it builds the stage you said you did not want. What the player does off
the script gets a handsome line, and tomorrow little of it is left.

Four things I would do, in this order.

1. **Make the game do what was typed.** Attack a priest while a prisoner walks with you, and it is the prisoner who dies. Codex's review of
   18 December lists that among 40 numbered findings (`codex/project-review-2026-12-18`). At least two have been mended since. I ran three of the
   rest again on today's main, and handed the game the right reading of each line. All three still happen. They head the table below.
2. **Merge your own twelve fixes**, and the other small ones in the table.
3. **Play one evening of each**, Meravia and fireside, and say which one you wanted to go on with.
4. **Hold the engine plan (doc 72) until you have.** On 3 December you called the choice of branch final, and you have approved the plan's builds
   B1 to B6 one by one since. I am asking you to look at the plan itself once more. It has laid good ground: names, moves and results that hold.
   But a player sees the first new kind of deed at stage 4b, which is marked "Not ready", and the general case is stage 6, "Not designed".
   Fireside tries that general case now. If its ledger can be trusted, a ledger beside your engine could do much of stage 6's work: keep a fact
   that no rule owns. It would not read what was typed, which 4b and 7 still need, and the engine's rules would have to be taught to look at it.
   If it cannot be trusted, the plan stands, and you have lost an evening.

## Worth taking into the main game now

Most are small. Each waits for your yes.

| What | Where |
|---|---|
| Never put one person in another's place. Attack a priest, and your prisoner is put to the sword. Let the priest go, and your prisoner walks free | `scenes/arc_actions.py:505` |
| Never sell what was only asked about. "What can you teach me about stealth?" costs a silver and three hours | `scenes/training_actions.py:60` |
| Take as many as were asked for. "I pick up one torch" takes all four | `scenes/inventory_actions.py:972` |
| Merge the twelve fixes from your play of 10 December. Main has moved on, and eleven files clash by now: two of code, the start page, and recordings to make again. One question is yours: how the game tells that an animal has an owner | `claude/phone-trial-fixes` |
| Tell the narrator, and the person it was done to, what the player did when an idea works | `engine/act.py:1289`, `engine/act_outcome.py:110` |
| Let a yes with no named change happen, and tell it. About three lines, and 7 of the 60 nearest tests then need a look | `engine/act.py:1167`, `:1241` |
| Hand the narrator what the player lately did, and who they are | `scenes/world.py:4818` |
| Say the engine's result before the prose. You ruled it on 23 November, and most of it is still planned | `docs/design/42_the_playable_hour.md:729-731` |
| Give the contract board to the narrator | `data/rules/truth.yaml:41` |
| Let a fire spell be cast when nobody is hostile | `scenes/world.py:6646` |
| Let the model point at things by name with the code behind it, `a lamp (i2)`, and not by a bare code. In fireside four rulings by bare code, all at one moment of one story, pointed at a wrong thing four times, and the same four by name never did. Not measured in Meravia, whose ruling picks `p1` or `o2` | `engine/act.py:88` |
| Measure the cure for people who are not there before it is deleted with stage 0. It is built, and off | `engine/arrival_people.py` |
| Cut goods for work loose from the typed market trial before stage 0 deletes both. It is the bargain testers struck three times and never got | `data/rules/inventory.yaml:13` |
| Stop townspeople writing a note the game throws away: 41% of what they write, 0.7 s a reply on your card and 2.4 s on a 3060. Built, and off | `data/rules/reply.yaml:20` |
| Keep the strip of results on the page. It is wiped at the next line, against your own pillar 7 (`GOALS.md:99`) | `ui/gui/web/app.js:931` |
| Mend `tools/balance.py`. It has crashed since 21 October over one wrong name | `tools/balance.py:49` |

## Four decisions I would reverse

### 1. Nothing lasts unless the engine has a name for it

**Why it was made.** The model tells of things that did not happen. In five blind plays of 24 November that was 15 of about 220 typed lines,
and you met it yourself on 10 December. Each cure since has been a list for the model to choose from, or a check on what it wrote.

**What it costs.**

- Your goal says that anything the narration names, "a cave mouth, a glowing pool, a back room", can be gone into, "or the game says plainly why
  not" (`GOALS.md:24`). By itself a named thing becomes real only when it is one of about 80 listed words and you are in the wild
  (`data/rules/features.yaml:9`). Of those three, only the pool can.
- An idea of the player's own can bring in a person or a thing, and change the world in 30 fixed words, such as `afraid` or `broken`
  (`data/rules/changes.yaml`). It cannot leave a fact such as "the staff holds this door shut".
- When such an idea works, nobody is told what it was. Put a sword under the baker's chin, and the narrator hears "the attempt was resolved.
  Show only what is established and nothing beyond it", and that the baker is afraid now. The baker is told that they have been frightened lately,
  and not why. When the same idea fails, the narrator is told exactly what you tried. Until the merge of 7 December it was told both
  times (`engine/act.py:1289`).
- Since that same merge a yes that names no change from the list, and nothing new for the world to make, is thrown away before the dice, unless
  the line fits a short set of sentences. The player reads "Your action could not be settled. Nothing was spent or moved."
  (`engine/act.py:1167`). The prompt tells the model to leave the list empty when nothing lasting changes, so it is refused for doing as it was
  told. Two of the project's own 18 sample rulings for fair acts fall to it. How often a player meets it, nobody knows. All thirteen rulings I
  could read from today's prompt named something, even for a hand held up to feel for a draught, so it may be rare. It is worth counting.
- When somebody says yes to you, no rule knows it, outside a short list of built acts. The project says so itself: "No check stops a speaker
  promising a deed the engine never does" (`docs/design/48_maren_refined.md:67`).
- Tell the baker that the miller's scales are crooked, and they remember that you said so. Outside a trouble already running, no rule ever reads
  it. That one is deliberate (`data/rules/memory.yaml:24`).
- You ruled on 3 December that such a change is kept, and gave the case: a staff pushed through two door handles. It is stage 4 of the engine
  plan.

**What fireside does.** The model tells what happens, then writes down what its telling made true, in a form a grammar holds it to. "The staff
holds this door shut" is a fact like any other, and it ends when somebody takes the staff away.

**I would be wrong if** the model wrote down the wrong things so often that a player stopped trusting the table. Most of the work went into this.
Asked for a list of what had changed, the 12B had the turn right in one line, and then left out of the list what the player had just snatched. So
now it is asked about you, the place, each person and each thing in turn. The engine looks for the names it left out, and a secret can come out only
when the passage has words for it. On eight passages, with 52 checks written down before any of them ran, that got 43 right at its first try.

It still lost the very case above. A gate tied shut with a bootlace was in its one line, and the place was "as before". The place came last, after
eight answers of "as before", and the model went on as it had begun. So the place now comes second and has a question of its own. On eight more
passages about things that ought to last, seven of them mine in its voice, 29 of 33 checks came out right. It was 25 before I mended checks that were
themselves wrong, and a later round still lost a debt and a price. It then lost a lie: in the one line Merith believed it, and in her own row nothing
was new, because the row before hers had said so. Now whoever the turn is about is asked after first. On the same turn she believes it, trusts the
liar as a witness, and wants to confront the thief.

Then I played a whole evening, in one try with nothing replayed ([PLAYED.md](PLAYED.md)). On the second turn the ferryman's man was paid with a lie
instead of silver, and the ledger wrote down that he believed it. Three turns later a stranger on the pass said of him: "He doesn't trust your
hands, but he seems to trust your tongue." That is the whole idea, working once. The same ledger also wrote down that he knew it for a lie, took the
words Slush and Nearby for places, and paid the landlord's silver to a man who had stayed on the pass. By my count 18 of the 30 things it wrote down
were right, 9 were wrong and 3 were guesses. Eight of the nine are of kinds mended since.

**The nearer risk** is the ruling. Your own bench says of this model that "it does not judge the method" (`docs/design/64_rebuild_handoff.md:580`),
and the author of that hand-off concludes: "A design that depends on one big call proposing a correct structured effect is betting against every
measurement here" (`:882`). Fireside asks for one answer of thirteen parts. So every part that points at something is chosen from what is there, the
page shows the stakes before the dice, and a fact, a thing or a person on the table can be struck out. On 14 lines I had not tuned it on, all at one
moment of one story, 13 were ruled as I had written down beforehand. The miss was a stone picked up off the ground, which it refused. That is mended,
and of eight more lines on things that are on no list, the stone among them, seven were right: it found her a stone and a branch, and gave her no
pistol. The miss: it let her pour a sleeping draught she never had.

### 2. People wait for the player

**Why it was made.** Each step a person took was a call to the model, and those were rationed, so somebody you knew moved about once in three
hours of play (`engine/motives.py:1`). The cure took the model out of it and put fixed lines in.

**What it costs.**

- When you first meet somebody, the chance that they have a goal of their own starts at one in four (`data/rules/pulse.yaml:64`). What they want
  is one sentence. Three fixed lines tell how it goes, and a coin flip ends it (`engine/motives.py`, `engine/drift.py`). The player can neither
  help nor hinder it.
- About 1,300 lines decide how a person sounds, and about 350 what they do about what they want.
- Somebody of a town may come looking for you, but they arrive "without a word" (`docs/design/48_maren_refined.md:111`). Hardly anybody but Maren
  and those you hire speaks first.
- Somebody who travels with you can complain and go cold. They can never say no, and never leave.
- Troubles do start without you: a roll every eight hours of game time, a second one near you, and one for certain after a quiet day. Half of the
  ordinary ones end without you (`data/rules/pulse.yaml:4`, `:13`, `:28`). But what was really behind one is written down and never told; only the
  quest chains tell. The stranger a town quarrels over does not exist (`data/rules/threads.yaml:927`).
- While the player reads, the graphics card makes the people a new place still lacks (`npc/backfill.py`). After that it has nothing to do.

That idle card is the way out. A step made while the player reads costs them no wait.

**What fireside does.** While you read, people you cannot see take the next step in what they want, and each step leaves something that can be
noticed. Your next line breaks it off at once. It is slower than it sounds: a person acts again only after about four hours of the story's own time,
and no new trouble starts while two are running.

**I would be wrong if** those steps were dull or made no sense. In that evening they made sense, and they were a little dull. The first thing the
world did by itself was to fill in Slush, which is no place, with a man in it who wants a way through the pass she had just shut. Then came a ridge
with a woman on it who plans to flee. By the end both had taken a step of their own: she hid wood and cut a mark, he drew the boundary in charcoal,
and the next village talks of having seen them. But two people who hide and watch are no story yet, and neither had met the player when the evening
ended. The people with real quarrels had walked off by the fourth turn, and until I mended it whoever walked off stopped living. Now they go on: in a
later try the four bearers dragged their bundle up the ridge, left furrows in the earth, and the next village grumbled about the mess.

### 3. A fight is another game

**Why it was made.** So that a build means something: "an ability is a promise; an improvisation is a gamble" (`engine/combat_improv.py:5`), and by
your own ruling "an ability stays the reliable route" (`GOALS.md:202`).

**What it costs.**

- Whatever the player thinks of becomes one of eight small acts. They look at the ground, and a shove or a tangle at how well the foe resists, but
  never at what kind of creature it is, or at what is used. Lamp oil, rope and a torch do nothing of their own, and a dropped log does less than a
  plain blow of your sword. Words are the exception: talk is free, and strong.
- Alone, it never pays. In 145 simulated comparisons, opening with such an act in place of the best attack never left the character better off.
  Beside hired fighters, shoving one strong foe did, a little.
- For a character alone, with the foe right beside them, cover and slipping away change nothing, and nor does half a success at a shove or a tangle.
  Each is told as working.
- You cannot give up or be taken. With few exceptions a lost fight costs the same whoever won it: death, three days and half your coin.

The cure is on paper: `docs/design/43`, of 23 November, marked "not yet read by the owner". It puts a ceiling on what an idea may be worth. It needs
a floor as well: something real in the scene, well used, should beat a plain blow.

**What fireside does.** There is no fight mode. A troll and a stubborn clerk are each somebody who would have to give way. Whatever would really
do it wears them down, and a good idea counts for as much as a good blow.

**I would be wrong if** a fight went flat without abilities and health bars. Nobody has played enough of fireside to say.

### 4. The narrator is directed shot by shot

**Why it was made.** So that each moment could be staged exactly, and nothing in it be left to the model.

**What it costs.**

- About 140 hand-written briefs tell it what to put where. Every arrival asks for "one person doing one thing" (`engine/arrival_people.py:9`), even
  where nobody is. In one AI's plays of 11 November, 61 of 122 arrivals at an empty place showed somebody who cannot be spoken to. In 46 of those
  the request itself had mentioned a watchman or some locals.
- All 21 recorded road ambushes were told twice in a row, and 18 were set in a lane, a market or a street.
- The contract board is in the game and never shown to the narrator, so it makes contracts up.

**What fireside does.** About 2,000 words of guidance, the same for every turn, and two sample passages to catch the sound from. The model is told
what is there and what was settled, and is left to tell it.

**I would be wrong if** it fell back on the same few pictures here too. Too little has been played to see that.

## Three faults nobody decided on

### The game does something else than was typed

In the plays of 24 November, 12 lines went to Maren that were meant for somebody else (`docs/design/46_blind_play_faults.md:50`), and 17 more were
swallowed, or taken for talk when they were deeds: 29 of about 220. Nearly all were Maren's script. It was rebuilt the next day, and in that day's
plays she still took one to seven lines a play (`docs/design/47_maren_refined_brief.md:29`). Nobody has counted since.

Some of it is the reading. On 13 December Codex gave the reader of that day's main 63 typed lines with a key made beforehand. It had the meaning of 35
right, and a trained reader 45. Three days earlier it had been 38 and 42 (`codex/gemma-tuning-trials`). The trained one is built, and in the engine
plan it waits for stage 7 of 8.

The rest is what comes before and after the reading. Fourteen checks can take a line before the model reads it. Others change what it read: I handed
the game the question about stealth as a question, and a list of words made it an order (`scenes/plan_repairs.py:241`). The cure you approved on 22
November, one reader (`GOALS.md:162`), is that same stage 7, and is not designed.

In fireside nothing comes before the model. The whole line goes to it, with the whole scene.

### The story does not know who it is about

- Outside a fight the narrator is told what you look like, wear and hold, and mostly what you typed. It is not told your calling, what you want,
  or that you are bleeding, and your name reaches it only when the town is talking about you.
- The engine gathers what the player lately did in a place, for the narrator to use, and the request never passes it on
  (`data/rules/truth.yaml:41`, `scenes/world.py:4818`).
- The page never lists who is here, or what can be used.

In fireside the character is the first thing the model reads on your turn, in words that began as yours. There are no spells and no classes, and
all that you said about yourself counts everywhere.

### Progress is measured on paper

- On 23 November you made fun the gate: one playable hour, and you judge it. More than half of its rows are built. Your own sitting is still marked
  planned. Of the 67 commits since 3 December that name a pillar, 53 name the first and three name fun.
- You played on 10 December. Twelve fixes for what you found were built by 15 December. None is on main.
- No number from the real model has to hold before a merge. The tests run against a stand-in that answers what the test tells it to. A gate for
  the real one was built on 17 November. It has one whole run on record, and its floors are blank (`data/replay/gate.yaml`).
- Pillars 6 and 7, fun and comfort, are the only two with no "How we check".

## What I would keep

The numbers, the dice and the receipts. Turns that happen whole or not at all. Codes and a grammar, so that the model can only name what is
there: fireside is built on that. Memory, regard and news that travels. Fight morale, and foes that yield. A calling in the player's own words that
becomes a class. Maren as a person. The look of the page. And the habit of writing down what was measured.

## What you may be missing

- **Some of this is your own ruling.** The first hunt that cannot be lost, left or talked out of (`GOALS.md:151`, `:181`). No new people in common
  situations (`:209`), which is why the stranger does not exist. Every blow stays in the prose (`:245`). A witness of an improvised act who does not
  remember what they saw (`:159`). An ability as the reliable route (`:202`). Each was sensible alone. I would look at them again together.
- **A new player's only contract, on every board in the world, is that first hunt**, however many days they leave it, unless they tick a box that says
  it is for those who have played before.
- **"No two runs alike" cannot be checked** until somebody says what a run is, where it starts and when it is over. Today every one starts in the same
  field, on the same map, with nothing wrong anywhere until four in the afternoon.
- **Nobody but you and AIs plays.** One other person, one hour a week, and one question at the end: did you want another turn? That would tell you
  more than any number in this document.

## Fireside: what is shown and what is not

**Shown.** One evening on the game's own 12B, from another packer and on a processor, with its counts. Without a model: 163 tests, 12 worlds of
random play held for 40 steps each, a story of 3,000 turns, and 500 turns in one crowded room. Another AI tried twice to break the ledger. Of the
29 cases it found the first time, 28 come out right now. The second time it found more of the same kinds: most are mended, and the rest are among
the gaps below.

**Estimated, not measured.** On your card a turn would take about 9 to 12 seconds, where Meravia's median is 6.6 (`data/measured/card_profile.yaml`).
The stakes would be there after 2 to 5 seconds. The words begin as soon as you roll, and stream. The last 3 to 6 seconds are the ledger, while you
read.

**Not shown.** It has never run on your card, or on Windows. Nobody has played it for an hour, so nobody can say that it is fun. The numbers are not
balanced by play. How the ledger holds up after a hundred turns on the real model is unknown.

**Known gaps.**

- It is for one player, and much of it assumes that. Your rule 8 (`GOALS.md`) would not pass it.
- Whoever is in the room knows what was whispered there, or promised in private, and whoever comes later knows what you hid there with nobody
  looking. A stranger may know more than they could.
- Two things of one name in the same hands count as one. A new name that only ever opens a sentence is not asked after in that passage. Somebody
  without a name is found by 130 words for people and trades (`words.py:31`), so a wolf or a troll is kept only when the model lists it by itself.
- A secret told in wholly other words is not marked as found out. What a passage only hints at can be missed.
- What somebody means to do about a person who is on no list is pinned on one who is: asked twice, the 12B took a boy in the shop for the miller.
- Nothing checks that a passage keeps to what the dice settled. The model is only told to.
- You can strike out a fact, a thing or a person. A place, a plan, silver and the hour you cannot, so there the only cure is to take the turn back.
- Troubles run out by the clock, and the page says "Running out" (`page.html:178`). You took that out of Meravia ("let's get rid of quest time
  restrictions", f491). Here it is how the world moves without you, so I put it back, and you may well take it out again.

**What would settle it** is an evening of yours. Every cross you make on the table is kept in the save, so one evening counts by itself how often the
facts, things and people it wrote down were wrong.
