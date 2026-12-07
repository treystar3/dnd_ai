# What the project is trying to achieve

Every reader is given this sheet. It is drawn from the project's own goals document. Lines in quotation marks are the
owner's own words.

## The game

A sandbox role-playing game played by typing. A language model that runs on the player's own graphics card narrates it.
The player types a line in plain words. The game works out what the character does, changes the world, and tells what
happened.

## The goal

> "The goal for this project is to be a sandbox rpg where the world feels alive and responsive to the player. No two runs
> through this game should feel the same and the systems should allow the player to play and interact with the world however
> they want in a fun and meaningful way."

> "I want the world to feel alive and like something that can be explored and meaningfully interacted with. Right now they
> feel like stages in a play, there is what you can see but everything behind them is a facade not somewhere you can really
> go and do things at."

> "The game should play to its strengths which is that it is an AI narrated game so it can create things just like a real
> life DND dungeonmaster would. If the Dungeon master hears a player narrate something and it makes sense, they react and
> therefore so does the game. ... For example investigating further into a cave should be accommodated for but not I grow
> wings and fly away."

> "it shouldn't be that anything is possible but that the game responds and feels alive"

## The seven pillars

1. **A world that is real, not a stage set.** Anything the narration names can be gone into, examined and acted on, or the
   game says plainly why not. Nothing is described that the game cannot back up. What the player does leaves marks: people
   remember it, and later scenes show it. Prose and game state agree: if the story says something was taken, killed, paid or
   found, the game says so too, and the other way round.
2. **The game is a dungeon master.** The player can try anything. What makes sense in the fiction is accommodated, and the
   world grows to hold it. What does not is refused in the world's own voice, never with a parser error. Impossible actions
   are refused, and never granted and then forgotten. A line the game fails to act on is a bug.
3. **No two runs alike.** Generated places, people and items; nothing stamped out in the same words each time.
4. **People who feel like people.** Voices that differ and hold; people remember; a party that plays like a table of friends.
5. **Writing a reader wants to keep reading.** No machinery in the story: no ids, notes or broken text reach the page.
6. **Fun, deep, fair play.** Systems with depth and room to grow. Balance is tuned after the architecture is right.
7. **Easy and comfortable to play.**

## The two failures a design has to cover

In the owner's words: "words that never reach a rule, and effects with nowhere to land".

1. **The words never reach a rule that exists.** For example: the page describes a sword lying by the road, the player
   types "I pick up the sword", and nothing is picked up, though a rule for picking things up exists.
2. **The effect has nowhere to land.** For example: the player pockets a tuft of fleece to show a shepherd later. The page
   says it was pocketed. The game kept nothing, and later answers "You don't have that to show".

## How it has to be built

- **The engine decides; the model names, describes and speaks.** "Every number, rule and state change is the engine's. What
  the model writes is checked before the player sees it."
- **Adjudication, not entitlement.** "the player's request should create an opportunity for adjudication, not an automatic
  entitlement". "The engine should prevent impossible outcomes without preventing unexpected ones."
- **A ruling is kept.** Once the game has ruled on an act, a no included, asking again does not get a new ruling.
- **Infrastructure over patches.** "more infrastructure enhancements instead of more rules to give the narrator". A fix
  covers every case of its kind. A special case in code, or a prompt line for one situation, is a patch.
- **No word list or pattern decides what a line means.** The model reads the meaning, once, and the engine does not read
  the words again.
- **Easy to change, and flat over a long game.** "Keep in mind an added goal of infrastructure that this game is built on
  should be scalable and easily modifiable. Nothing should bloat to extreme levels on a long campaign and changes and
  additions made later to systems should be easy." Every store has a cap or a window, and the cost of a turn stays the same
  as the save ages.
- **Several players is a goal.** Friends playing together as one party first; splitting up later. Every stored thing says
  whose it is. What a character knows is kept for that character. Any view of the world is built for one viewer. Each
  player's model calls run on that player's own card.
- **Lines of several actions.** One typed line may hold up to fifteen actions. "lines with multiple steps should be done one
  at a time. If i say 'I run to the log then lift it' I should first run to the log then lift it but if i can't run to the log
  I can't lift it."
- **Success and failure are told through the world.** "The player never sees the game mechanics as a pass fail it is just
  told to them through the world."
- **Honest play is what counts.** "A player gaming the system is fine we can only plan for people authentically playing the
  game." What matters is an honest line wrongly paid or wrongly refused.

## The limits

- **The model** is Gemma 4 12B, run locally on the player's own card. No hosted model. Its thinking mode is off. It has two
  slots of 16,384 tokens of context each.
- **The smallest card supported** is an RTX 3060 with 12 GB. The target: the longest turn takes no more than 60 seconds of
  model time on that card.
- **Speed.** On the reference card (RTX 4070 Ti Super, 16 GB) the model reads about 1,900 tokens a second and writes about
  100. The smallest card has not been measured; estimates put it between a third and a little over half of that.
- **Grammars.** A structured answer can be held to a grammar, so the model cannot write anything outside the allowed shape
  (for example, a code that is not on a list it was given).
- **An embedder.** A second, small model is on hand to score how close two pieces of text are in meaning.

## What all three designs share

The three designs differ in the path from a typed line to its effect and its telling. Below that path they are the same:

- **Operations.** Each action of a line is its own database transaction. It commits whole or leaves nothing behind. A model
  call is never made inside a transaction: when a rule needs a model's answer, the answer is fetched with nothing open and
  the rule then runs from its start with the answer in hand.
- **Dice** are seeded for each typed line, so a line that is rolled back and run again meets the same dice, and a recorded
  session replays exactly.
- **The telling.** One narrator call writes the passage for the whole line, from the engine's record of what happened and
  what did not. The passage is checked and sent back once if it fails; if it fails again a plain stand-in line is shown and
  the facts stand.
- **The rules of the game's own systems**: the fight's arithmetic, coin and trade, travel, the clock, what people remember,
  and the world's own moves between visits.
- **Numbers and content** live in data files that are checked when the game starts.
