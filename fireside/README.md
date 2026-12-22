# Fireside

A side version of Meravia that turns its central rule round. In Meravia the engine works out what is true and the model describes it.
Here the model tells what happens, and what it told is written down and becomes true. The engine keeps only what a story cannot be
trusted with: the dice, the numbers, the coin and the save.

It is another game, not another way into the same one. There is no Parth and no Maren, no callings, levels or spells. Every story makes its
own valley, three places and the people in them, out of who you say you are and what the dice draw. It is for one player.

It runs on your own machine and nothing leaves it. It uses the model and the llama.cpp build the main game already fetched, and no
Python package beyond the standard library. It touches no file of the main game.

## Play

```bash
python -m fireside
```

It opens a page in your browser. `--save another-name` keeps a second story, and `--text` plays in the terminal. The model server is
started for you and stopped when you stop. It should take close to what the main game takes, about 10 GB, so close that one first. If the
model does not start, the end of what it said is shown, and all of it is in `model.log`.

You type who you are. After that you type what you do, in any words. There is no list of commands and no separate mode for a fight.

- **Before the dice fall** you see what hangs on them: what comes of it if it goes badly, what helps you and what stands in your way, a die
  for each, and the odds. Roll, push yourself for one more die at the price of one grit, or do something else. Where nobody minds and nothing
  could come of it, there is nothing to roll for, and it simply happens.
- **Under each passage** stands what is different now. The table on the right shows you, where you are, and who and what is there. The
  cross beside a fact, a thing or a person strikes it out. If the game wrote something down wrong, that is not how it was. A place, a plan,
  silver and the hour have no cross: when one of those is wrong, take the turn back.
- *Tell it again* keeps the dice and changes the words. *Take it back* undoes the turn whole. *Ideas* offers three things to try.
- **You cannot die.** Grit is what you have left, ten when you are whole. With none you go down, and come round hours later with a third of it,
  and whatever the telling says it cost you. A quiet night mends you, or any six hours without a mishap.
- **Time is yours to spend.** Sleep until dawn, or wait until evening to see who comes, and the engine counts the hours.

In the terminal: Enter rolls, `push` rolls with one more die, `undo` takes the last turn back. There is only the story there: no table and no
crosses, no *Tell it again*, no ideas, and no new trait when a trouble has left its mark on you.

## One turn

1. **It rules.** The model reads the scene: every person, thing, place and fact that bears on the moment, each with a code behind its name.
   It says what you are after, what you use for it, and who could do that. If nobody minds and nothing could come of it, it simply happens.
   If not, it says who would have to give way, the worst that could really come of it and what that would cost you, which trait of yours
   tells most, what helps and what hinders, and what it gets you. A grammar built from this scene holds its answer, so whatever it points to
   is there, and for what helps and what hinders it gives the reason before it points. It can say no only by naming what is missing: that
   somebody minds is not enough. If you use something that is not listed, it says how common such a thing is. What few people have, and no passage
   ever showed, you do not have.
2. **The dice fall.** One die for trying, one for each rank of the trait that tells, one for each other thing that helps, one when nobody
   stands in your way, and one less for each thing that hinders. The highest counts: six is well, four or five is well at a cost, less is badly.
3. **It tells.** The passage streams as it is written. The model knows what was settled and is told to keep to it, but nothing checks that it
   did. Anything else such a place would have, it may add.
4. **It writes down what is different.** Again inside a grammar, and asked after one thing at a time, because it forgets what it is not
   asked after. First the whole turn in a line, and what time it is by then. Then who is in the passage and on no list: the engine itself
   finds each new name, and "a tall man" or "the landlord" who has none, and asks who that is. Then how the passage leaves you, the place,
   everybody who is there, and each thing it spoke of: where they are now, what they were told or saw, what they think of you and what they
   want, what anyone who comes to the place tomorrow will find changed, and what is so no longer. Whoever had to give way cannot think of you
   as before. Last the silver, whether it was paid, is owed or was only spoken of, what somebody will do about it later and whom they have to
   find for it, what is settled, and which secret came out, if the passage had the words for one. The engine does each of them, and keeps to
   itself whatever would give away a secret that the passage kept. What a passage only hints at can still be missed.

While you read, the world goes on. People you cannot see take the next step in what they want, wherever they have gone, a trouble nobody
stopped comes about, a new one grows out of what one person wants and another hides, news travels down the roads, and the places you might go
next are filled in. What somebody means to do to you finds you wherever you are. Your next line breaks all that off, and what was not finished
never was. It is slow: somebody acts again only after four hours of the story's own time, and no new trouble starts while two are running.

**What it keeps in mind** is the last four to seven turns whole, the forty before them as one line each, and what is written down about
whoever and whatever is there, is known of elsewhere, or is named in your line. Of a crowd that is eight people, and of a full room or a full
pack a dozen things: whoever walks with you, whoever and whatever you speak of, and then the newest. Whoever you meet again also remembers
the last three turns they shared with you, however long ago. What is older than that and was never written down is lost to it. When more than
ten things are written down about somebody or something, four of them become one line. So the model reads little more after 3,000 turns than
after 30: about 7,300 tokens against 6,200, in a made-up story. The save does grow, by 2 to 3.5 MB for every 1,000 turns.

## The files

| | |
|---|---|
| `world.py` | What is true: a list of events. A save is the list, and taking a turn back is forgetting its end |
| `rules.py` | The numbers of the game: dice, harm, time, how much it takes to overcome somebody |
| `shape.py` | The grammars the answers are held to |
| `scene.py` | What the model is shown, and how much of it |
| `table.py` | A turn, and what the dice come to |
| `ledger.py` | What is told becomes so |
| `making.py` | What nobody has imagined yet: a place, a person, a trouble, a first evening |
| `elsewhere.py` | What goes on while you read |
| `mind.py` | The model |
| `words.py` | Names, and the two files below read by heading |
| `voice.md` | What the model is asked, and the sample passages it learns the sound from |
| `sparks.md` | What the dice draw a new world from |
| `server.py`, `view.py`, `page.html` | The page |
| `__main__.py` | How it starts, and the game in the terminal |

To change how it writes, edit `voice.md`. To change what worlds are like, edit `sparks.md`. No code has to change for either.

## Checking it

```bash
python -m unittest fireside.test_table
```

No model is needed: a scripted one answers, and each of its answers has to be one the real grammar would have let the real model write.
With `FIRESIDE_URL` set to a server that is up, the server is asked whether it takes every shape as well. The main game's suite runs these
tests too, as `fireside_931_test`.

```bash
python -m fireside.trials T01 T08
```

This plays the main game's own unfamiliar cases on the real model, both turns of each, and prints them for you to judge.

`FIRESIDE_URL` uses a server that is already running, and `FIRESIDE_MODEL` another model file.

An evening on the real model, every turn as it came, is in [PLAYED.md](PLAYED.md). Why it is built this way, and what it does not do yet, is
in [AUDIT.md](AUDIT.md).
