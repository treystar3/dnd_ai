# The goals to score

Every reader is given this sheet. It is drawn from the project's own goals document. Lines in quotation marks are the
owner's own words.

## The game

A sandbox role-playing game played by typing. A language model that runs on the player's own graphics card narrates it.
The player types a line in plain words. The game works out what the character does, changes the world, and tells what
happened.

> "The goal for this project is to be a sandbox rpg where the world feels alive and responsive to the player. No two runs
> through this game should feel the same and the systems should allow the player to play and interact with the world however
> they want in a fun and meaningful way."

> "it shouldn't be that anything is possible but that the game responds and feels alive"

## The twelve goals

**G1. A world that is real, not a stage set.**
"I want the world to feel alive and like something that can be explored and meaningfully interacted with. Right now they
feel like stages in a play, there is what you can see but everything behind them is a facade not somewhere you can really
go and do things at." Anything the narration names can be gone into, examined and acted on, or the game says plainly why
not. Nothing is described that the game cannot back up. What the player does leaves marks: people remember it, and later
scenes show it. Prose and game state agree: if the story says something was taken, killed, paid or found, the game says so
too, and the other way round.

**G2. The game is a dungeon master: creativity is honoured.**
"The game should play to its strengths which is that it is an AI narrated game so it can create things just like a real
life DND dungeonmaster would. If the Dungeon master hears a player narrate something and it makes sense, they react and
therefore so does the game. ... For example investigating further into a cave should be accommodated for but not I grow
wings and fly away." The player can try anything. What makes sense in the fiction is accommodated, and the world grows to
hold it. What does not is refused in the world's own voice, never with a parser error. "The player should be constrained
by the logic of the fictional world, not by the limitations of the quest system." "The goal should be that the player can
tackle this however they want." A line the game fails to act on is a bug.

**G3. Decisions matter, and creative solutions are rewarded.**
The owner's definition of fun: "immersive gameplay with a feeling that my decisions matter", where "creativity is the only
boundary to what is possible" and the game rewards creative solutions. A ruling of the owner's on how: "An improvised
act's strong success may match an ability's strength only when something real in the scene enables it (an object with the
right tag, the ground, a state); otherwise it lands a tier weaker". Systems have depth and room to grow. Success and
failure are told through the world: "The player never sees the game mechanics as a pass fail".

**G4. No two runs alike.**
Generated places, people, threads and items make each run different. Moments the model writes are not repeated. Nothing
is stamped out in the same words each time.

**G5. People who feel like people.**
Everyone sounds like themselves, and a voice holds from line to line. People remember what happened and answer what was
said to them. Speech comes from the model in the scene, not from a script.

**G6. Writing a reader wants to keep reading.**
Prose judged "through the lens of an expert writer". No length limits on the narrator. No machinery in the story: no ids,
notes or broken text reach the page. Nothing jarring or sudden.

**G7. The engine decides; the model names, describes and speaks.**
"Every number, rule and state change is the engine's. What the model writes is checked before the player sees it."
"the player's request should create an opportunity for adjudication, not an automatic entitlement". "The engine should
prevent impossible outcomes without preventing unexpected ones." A ruling is kept, a no included, so asking again never
gets a new ruling. No word list or pattern decides what a line means.

**G8. Infrastructure, not patches; easy to build on.**
"more infrastructure enhancements instead of more rules to give the narrator". A fix covers every case of its kind; a
special case in code, or a prompt line for one situation, is a patch. "Keep in mind an added goal of infrastructure that
this game is built on should be scalable and easily modifiable. ... changes and additions made later to systems should be
easy." "Let the architecture be made in a way that it can be expanded upon easily as the development cycle continues."

**G9. Flat over a long campaign.**
"Nothing should bloat to extreme levels on a long campaign". Every store has a cap or a window, and the cost of a turn
stays the same as the save ages.

**G10. Several players.**
"multiplayer should be a goal to eventually implement and design decisions made now should keep that in mind for the
future." Friends playing together as one party first; splitting up and reuniting later. The party plays like a table:
"similar to how a dnd campaign would feel in person where the party is all doing the same thing together." Group
narration is "shared third person narration". "Model calls will run on each player's card individually". Every stored
thing says whose it is. What a character knows is kept for that character. Any view of the world is built for one viewer.
Players fighting each other is "Never, for now. But eventually", so nothing built may rule it out.

**G11. Fits the model, the card and the clock.**
The model is Gemma 4 12B, run locally on the player's own card, with its thinking mode off and two slots of 16,384 tokens
of context. The smallest card supported is an RTX 3060 with 12 GB. The longest turn takes no more than 60 seconds of model
time on that card. On the reference card (RTX 4070 Ti Super) the model reads about 1,900 tokens a second and writes about
100; the smallest card is put at a third to a little over half of that. A structured answer can be held to a grammar. A
small embedder is on hand to score how close two pieces of text are in meaning.

**G12. Lines of several actions.**
One typed line may hold up to fifteen actions. "lines with multiple steps should be done one at a time. If i say 'I run to
the log then lift it' I should first run to the log then lift it but if i can't run to the log I can't lift it." Every part
of the line is answered; a step that needs a failed one is not tried; the page and the game stay in step.

## What is fixed underneath, and not part of the design

- **Operations.** Each action of a line is its own database transaction. It commits whole or leaves nothing. A model call
  is never made inside a transaction.
- **Dice** are seeded for each typed line, and a recorded session replays exactly.
- **The telling.** One narrator call writes the passage for the whole line, from the engine's record of what happened and
  what did not. It is checked and sent back once if it fails; then a plain stand-in line is shown and the facts stand.
- **The game's own systems:** the fight's arithmetic, coin and trade, travel, the clock, what people remember, and the
  world's own moves between visits.
- **Numbers and content** live in data files checked when the game starts.
