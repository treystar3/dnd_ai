# 85. Fourteen changes from the review of Codex's two versions

**Status (2026-12-25): built as f986 to f999 and f1029, one commit each but f992, which has two, and merged into main that day.** The owner,
2026-12-25 13:59: "Go ahead and bring all the recommended changes from expedition and traveler as one branch." And at 22:24, asked for the merge with
half of the journal switch on and the roads shown to the model for a line with a road in quotes: "yes merge the branch."

The review read Codex's Expedition (c968 to c995) and its phone game Traveler (c993) and brought neither over. It proposed fourteen small changes
instead, written new in main's own code: ten ideas Codex had first, and four faults that both of its versions have too. The whole review, with the
reason and the code for everything left with Codex, is outside git in
`meravia-evidence/2026-12-24_codex_review_for_main/RECOMMENDATION.md`, its rehearsals and readers' reports beside it. The runs with the real model for
this branch are in `meravia-evidence/2026-12-25_codex_changes_build/`.

Marks: `[owner]` the owner's words, `[mine]` my choice where the owner had not chosen, `[measured]` counted in a run, `[open]` left for later.

## 1. What was decided

- One branch, all fourteen `[owner]`. The merge into main was a question of its own, and the owner said yes to it `[owner]`.
- **The journal switch** (`note_when_due` in `data/rules/reply.yaml`, f808, row 1b of doc 42). The rule the owner approved: it is played off and on, and
  goes on if the runaway notes stop and a judge who doesn't know which is which finds the replies no worse; otherwise it stays off and both sides go
  to the owner. Played, it met doc 42's bar and the notes stopped, but the judges leaned to it off, 17 lines to 14. Of its two halves the prompt's
  line can change any speech, and the note's place leaves the speech of a first try as it was. So the place goes for every player, the line stays,
  and the key is taken out (f1029) `[mine]`. That half passes the rule: two judges put it level with the key off, 6 lines to 7, with 29 of 46 answers
  word for word the same. The rule spoke of the whole key, so the owner was asked for the half by name, and the merge has it
  `[owner]`.
- **Where the guild explains itself:** the first time a character stands in a guild hall, in the words Codex wrote for it `[mine]`. The review's reason:
  on main the board opens from anywhere in town, so "the first board you can reach" would again be the first walk into town.
- **The cook's phrase** (f999) is the last of the fourteen, so that it can be dropped alone if the accents go. On 2026-12-25 the owner approved new voices
  with no written accent for one townsperson's answer to one character (f1032 on, cut from main after this branch). It stays all the same `[mine]`:
  companions, goodbyes, remarks, purchases and two people speaking at once keep their accents, and the call that settles prices and gifts still reads one.

## 2. The fourteen

"The acting character" is `self.acting` in all of them. Nothing here keeps a count, a note or a question for "the player".

### f986. A journal note is kept (`scenes/world.py`, `on_talk`)

A person was saved at the end of their reply, and the note was written after that, on the copy in memory. No save ever held it, so the journal never
showed it and every later reply was asked for it again.

```
when a note was asked for and the reply brings one:
    kept = the person as the reply saved them
    write the note, the trust and the number of memories they hold now, for the acting character, on `kept` and on the copy in memory
    save `kept`
```

A note that stays has to be the one line asked for: only its first line is kept, because about one note in eight had the reply's other fields, a second try
or the ask itself written under it `[measured]`. Maren is asked for none and shows none: her journal lines are written for her (doc 48). Test:
`note_kept_986`. `note_when_due_808` now reads the save.

### f987. The guild explains itself in the hall (`engine/notes.py`, `data/rules/notes.yaml`)

`hall_unjoined` is true only while the acting character has no rank and stands in a place of type `guild`. The row keeps its id, so nobody who has seen
the old words is told again. Test: `guild_note_987`; `first_time_notes_854` holds the new words, and that the street and the inn give none.

### f988. The shop the reader picked is the shop you reach (`scenes/world.py`, `nearest_alike`)

`nearest_alike` turns a bare "the guildhall" that was read as another town's into this town's own. It also swapped a pick in this town for the nearest
place of the same type, and curio dealers, herbalists and stores are all of type `shop`. A pick in this town now stands. 20 of the 107 town buildings
went astray before, none now `[measured]`. Test: `shop_picked_988`.

### f989. Where a thing lies does not make it heavy (`engine/objects.py`, `tags_for`)

```
itself(text) = the words before the first one that says where or how it lies (by, on, from, under, "." and so on)
               and, after "of": nothing when an article follows ("a splinter of the door"),
               else every plural and the last word ("a row of barrels")
heavy, cover  are read from itself(name) and itself(what it is)
every other tag is read from all the words, as before
```

Of 102 light things named for the review, 67 were too heavy to pick up and 15 still are. Of 56 heavy ones, 2 were called light and 3 are `[measured]`.
A barricade is cover and heavy by its own name. A thing's tags are written when it is made, so what already lies about in a save keeps its old ones.
Test: `where_it_lies_989`.

### f990. Only a plain yes takes something for good (`engine/questions.py`, `take_line` in `scenes/world.py`)

Four questions take what can't be got back: a quest item thrown away, a contract's goods given up, an enchantment that may fail, a new level's points.

```
plain yes = opens on a yes, and nothing beside it but other yeses, courtesies and the words of the question itself, and no question mark
at those four kinds (questions.yaml plain_yes_only):
    a yes that is not plain is asked again, up to `tries` lines in all; then the question is let go, the thing kept, the line read as new
    (the line that says so is one of `dropped_open`: never "That wasn't a yes or a no")
```

A phone's curly apostrophe is read as a straight one at every question, "Confirm." is a yes and "Of course not." a no. Test: `plain_yes_990`.

### f991. Companions hear what the party just said (`scenes/party_actions.py`, `hearers` and `overheard`)

What a companion said unasked was shown on the page and kept in nobody's short log, so "What do you mean by that?" reached someone who was not told they
had said it. After each of the places that show such a line, its words, never the gesture, go into the log of every companion here and awake who could
hear it:

| The line | Who hears |
|---|---|
| the companions' talk | all who were there |
| a cry in a fight | those on their feet |
| a view on a deed, a small request, and the player's yes or no to the request | all here and awake |
| someone joins in | its audience and the one spoken to |
| a secret | the one who told it |

A log over its window of eight lines is cut to its last four, as before, but never to less than what was just said: three speakers may exchange six
lines. Test: `companions_hear_991`. In the recorded game `stub_party` the stand-in gave all three hires one sentence. Two of them now have words of
their own, because main's rule against repeating what another just said (f382) refuses the second telling. That rule took the player's words to one
companion for something another companion had said; it no longer does.

### f992. Directions you quote to someone are not your own steps (`scenes/exit_actions.py`, `way_in_quotes`)

`I tell the baker "we leave by the north gate at dawn".` walked the player out of town, because the shortcut that reads a way out of a line read the
quoted words too.

```
a line that would name another way out of here, or none, once its quoted words are taken out:
    the shortcut leaves it to the reader, which says whose step it is
    the reader is shown the ways out of here by road and direction (f881's list), for such a line and no other
    a way it then chooses is walked: no plan repair takes it for a step inside the place,
        or, if the shortcut walked out by this line before, drops it for a word said after it
any other line: as before
at a fork the shortcut takes a road only when the player's own words and the whole line name the same one; otherwise the fork is asked about
```

All of it has a key of its own, `quoted_ways_to_reader` in `data/rules/interpret.yaml`, and ships on `[owner]`; off, the shortcut takes the quoted words
for the player's own, as it did. At a road's stop and at a dungeon's mouth the shortcut leaves such a line too, but no way out is shown to the reader
there, so a way named in quotes and meant is refused, at no cost in time.

The first commit did not show the reader the ways, and did not keep the repairs off, on the belief that a road the player names in quotes and takes
themself would still be taken by the reader. Played, it was not: `I set off down the "King's Road".` came back as a walk to Parth, standing in Parth, and
`I take "the King's Road" south.` as one to the South Fields, since the reader had no way out to choose. f881's own key stays off for every other line;
whether it goes on is still the owner's to say (doc 77). The repair that drops a walk before a word to somebody (`move_to_present`) is as it was for
every line it saw before: the owner gave it to Codex to measure alone (doc 77, Q15). It spares only a line the shortcut took whole, which never reached
it.

The real reader was asked 87 such lines and its answers were put through the game. The right end of 35 of them was written down before it was asked
`[measured]`:

| the line | lines | main | the first commit | as built |
|---|---|---|---|---|
| only speaks of a way, or looks at one: the player stays in town | 37 | 3 | 37 | 26 |
| takes the way, or walks to a place: the player goes there | 50 | 48 | 17 | 50 |

The shortcut now leaves 75 of the 87, 34 and 41 of the two kinds; of those main gets 0 and 39 right, the first commit 34 and 8, this 23 and 41. The
other 12 end as they did on main: the shortcut takes four of them and the reader eight.

On the other eleven the shortcut walks the player out on main. The first commit kept them in town; shown the ways, the reader chooses one. Five of them
say a road and then walk on or off, as `I tell the baker "take the King's Road" and walk on.` does. Three are recorded in the reader's corpus and none is
mended, as the owner decided for misreadings on 2026-11-17. One, `"I leave by the north gate."` with nobody by, can be meant either way, and is not
ruled `[open]`. Two rules that match words after the reader were tried on the same answers. One, on the answers it gave without the ways, kept the player
in town on 36 of the 37 and lost seven or four of the 50, by how narrowly it matched. The other, beside the ways, that a way also said aloud in the line
is not walked, kept them on 32 and lost one. Both read the words again, against the one reader decision, so neither is built `[open]`.

The review asked for lines nobody had tried, so 19 more were asked, the right end again written down first `[measured]`:

- A way taken with a table, a bar or a goodbye beside it, or in a wild place: all eight right, as on main.
- A line typed wholly in quotes to somebody who is there, as `"Go out by the east gate and keep to the river."`: main walks the player out on six of
  seven, this on four `[open]`.
- A way carved into bark, muttered at a table, or pointed at on a map: the player stays on all three, on main on two.
- `"I leave by the north gate."` once more, with a baker by: the reader has the player leave here too `[open]`.

Two things are left as they are. At a fork, `I ride east on the "Red Road".` is now asked which road, where main takes it at once: the player's own words
name only the direction `[open]`. After the game has asked a question about a line with a way in quotes, the answer is first read without the ways, as
every answer is `[open]`.

Test: `quoted_directions_992`, which holds the real reader's answers, and sixteen cases in the reader's corpus.

### f993. Somebody you helped is not marked as set against you (`data/rules/situations.yaml`, `llm/contracts.py`, `engine/pulse_prompts.py`)

The judge's word `committed` meant set against the player, and the model read it as loyal. It is `firmly_opposed` wherever the model or the rules read
it, and the judge is told which way it and `open` point. Nothing is translated: somebody marked in an older save can be moved again, but what was done for
them up to the mark still doesn't count, and the old word shows until their stance changes. Test: `firmly_opposed_993`.

### f994. A place under the open sky is not a room (`engine/stay.py`, `indoors`)

A place may be marked `open_air`. Eight on the map are, and a player's house while it lies in ruins; the house otherwise counts as a room. The weather,
who comes and goes, and the narrator's examples ask one function. The same field and the same eight marks are in the narrator change (f964), so they
are taken once. When both are on main, its `shown_world.inside` should end in `stay.indoors(place)`. Test: `open_air_994`.

### f995. Inside a building, the narrator is told so (`engine/stay.py`, `inside`)

The events that show a place say it when the place is a room of a town or the player's own house: "arrives at the Tilted Plough and goes inside", "is
inside the Tilted Plough and looks closely", and the same for waking after a death and for a save opened with no page to show again. At a part of the
building (its yard, its cellar) nothing is said: the part is told.

The proposal put it on the place line. That line speaks for a whole passage, and one passage may tell several things, some of which happen elsewhere: the
fork of a road just taken out of the inn, a mount bought in the street. An event is true of its own moment `[mine]`. Test: `inside_told_995`.

Played, it does what it is for: of 24 arrivals in buildings, two readers found the player left inside in 22, against 14 and 16 on main `[measured]`. So it
stays.

### f996. What someone has only just learned is "just now" (`engine/clock.py`, `ago_day`)

It was headed "earlier today", like the morning. The proposal asked for the same minute only. A line of talk takes two, so what a person was told one
line ago would still have been "earlier today": anything of the last ten minutes is just now (`just_now` in `data/rules/time_words.yaml`) `[mine]`.
Test: `just_now_996`. The companions' own memories (`engine/party.py`) keep only a day, and still say "earlier today" `[open]`.

### f997. One shared word is not telling (`npc/life.py`, `carries`)

A fact counts as told when the speech shares two of its words of five letters or more: one when it has only one, three when it has twelve or more. The
reply to several people asks the same function. Of 564 replies of a real model that claimed to tell something, 77 counted before and 62 do now; of the 15,
14 had not told their fact and one had told half of it `[measured]`. The cost is a short fact told wholly in other words: 16 of the 103 clue lines have
only two such words, and both have to be said. A clue missed that way is told again when asked. Test: `shared_word_997`.

### f998. Nobody is busy with someone who isn't there (`engine/doings.py`, `data/world/doings.yaml` `partners`)

```
partners: 45 doings, each with the trade it needs, `other` for anybody, `nobody` for someone the game has no person for (a child, a carter)
draw a doing as before; when it needs somebody who is not here, draw again among those that don't
a caller that doesn't know who is in the room keeps the first draw
```

Four of the guard's nine doings needed nobody the game has. Without them two were left by day, and where two guards stand together one was always
sharpening a spear, which is the fault that the file of doings was written to cure. Those four are reworded so that a guard can do them alone: reading
the day's orders, walking up and down, leaning on a spear, filling a lantern with oil `[mine]`. By day a lone priest still goes from four doings to
two, the instructor and the elder from five to three `[open]`. Test: `absent_partner_998`; `doings_test` holds how often a guard sharpens.

### f999. An accent does not give a temper (`data/rules/quirks.yaml`, `voice_problems` in `engine/data_check.py`)

The southern accent said its speaker "is warm and courteous", in every reply of theirs, whatever their traits. The phrase is out of the accent, and no
tongue's manner may hold a word of `temper_words`. The southern culture's own line in `data/rules/speech.yaml`, "Courteous and warm, with careful
greetings and thanks.", one of several a speaker may be given, still brings it in about one reply in eight. That is a line of the owner's, so it is left
and put to them `[open]`. Test: `accent_temper_999`.

### f1029. A reply has a place for a journal note only when one is due (`npc/life.py`, `converse`)

With f986 a person's note is kept, so it is due less often: at 4 of 22 replies in the played talks, where main asked at 10. But every reply had a place
for one, and where none was due the model filled it in most of them, sometimes at length: four such answers past 350 tokens in one run and three in the
other, one in each at the ceiling of 2,048.

```
the answer's form has a place for the note   only when the scene says that one is due
the prompt's standing line about the note    stays, due or not
```

A turn with speech then takes 4.4 and 4.5 s on average, against 7.1 and 7.4 on this branch without it and 5.0 and 4.9 on main `[measured]`. The other
figures, the reason for the second line, and what the change does move are in doc 42, under "Measured changes". Tests: `note_when_due_808`, `note_kept_986`.

## 3. What was measured with the real model `[measured]`

The same scenes were played on a copy of main and on the branch, at two seeds, on the owner's card, and read by judges who didn't know which was which.
The scenes, the tools and the counts are outside git, in `meravia-evidence/2026-12-25_codex_changes_build/live`. Two figures in a cell are the two seeds,
or the two judges where it says so.

| What was played | Main | The branch |
|---|---|---|
| 24 arrivals in buildings, two judges: the player is left inside (f995) | 14, 16 | 22, 22 |
| ... how the passages read, 1 to 5 | 2.9, 3.0 | 3.0, 3.2 |
| 8 arrivals under the open sky, two judges: how the passages read (f994, f998) | 3.4, 3.4 | 2.6, 3.0 |
| 72 replies, main's request and the branch's asked at the same moment with the same seed, two judges: which is better | 25, 27 | 23, 24 |
| Six whole talks, 46 lines, two judges: whose answer is better | 18, 17 | 14, 12 |
| ... which talk is better as a whole | 4, 4 | 1, 1 |
| A turn with speech, on average | 5.0, 4.9 s | 4.4, 4.5 s |
| Notes about themselves: asked for, of 22 replies (f986, f1029) | 10, 10 | 4, 4 |
| ... written though not asked for | 10, 10 | none, none |
| 11 lines with two companions: companions' replies; sent back for repeating what was said (f991) | 11; none | 9; 1 |
| 37 lines that only speak of a way in quotes, or look at one: the player walks out of town (f992) | 34 | 11 |
| 50 lines in which the player takes a way named in quotes, or walks to a place named so: they get there | 48 | 50 |
| The judge asked ten times whether a gift sets a smith against you who was helped (f993) | 8 say so | none |
| ... and whether being won over by words does | 10 say so | none |

Two things in it speak against the branch, and neither is settled. Under the open sky its passages were liked less. At the places looked at, the requests
differ in what the priest is doing, in what was told before, and in the examples the narrator is shown (f994 gives a place in the open the general ones);
eight passages are too few to say which. And the judges leaned to main's whole talks. Asked at the same moment, the two forms were level; whole talks run
apart after the first different word, and six are few. So it may be chance, and it is no proof that nothing was lost.

Both versions share what the judges found worst in the talks: grave news is met with a stock phrase, and hardly anybody asks the player something back.

## 4. Found on the way, and not built `[open]`

- A shop picked in another town still ends at a local shop of another trade (`local_building`, `scenes/world.py`, goes by type alone).
- A thing carried off keeps the words of where it lay: "hanging from one of the market stalls", in the pack (`engine/objects.py`, `ui/console.py`).
- The companions' own memories say "earlier today" for what they learned a minute ago (`engine/party.py`).
- What a companion says of a quirk or a grudge is kept nowhere but on the page (`scenes/quirk_actions.py`, `engine/party.py`).
- The companions' short logs have no times. A plain "No." is sent back when another companion's "No." is among the last lines, however old (f382).
- When something fails between a companion's request and the player's answer, the coin is paid, but the answer, the bond and the memory are written on a
  copy that is no longer the party's: `_errand` in `scenes/quirk_actions.py` holds the person and not their id. As on main.
- Storms have their outdoor rules inside a building too (`conditions()` in `scenes/world.py`), against what GOALS.md says of them.
- At a fork in the road the narrator's request still lists the lines and the people of the inn the player set out from.
- A look typed before a walk is told after it: "I look around the square, then go back into the Tilted Plough" shows the narrator the inn, because
  `run_journey` tells what was held back only once the player has moved (`scenes/road_actions.py`). As on main.
- After "I step out into the yard" the next look still says "inside" (f995): `within_place` keeps no part of the building.
- Without quotes too, the exit shortcut goes by words: "I walk to the east side of the square.", "I walk about the square looking for the Red Road
  inn." and "I walk to the smith, past the King's Road sign." walk the player out of town, as on main. More lines of the class that doc 77's fault 4 and
  f884 are about, whose key is off until it is measured.
- A drink bought for a secret can pass with nobody saying a word, and the page can take the wrong one of two people for the speaker. As on main.
- `tools/page_measures.py` and `data/rules/quirks.yaml` keep lists of their own of which places are buildings.
- Two characters who each own a house in one town share one place for it.

## Changes

2026-12-25 14:58 -0800 | claude opus 5.6 | the approved proposal as a design document, before the first of its commits
2026-12-25 20:56 -0800 | claude opus 5.6 | brought up to what was built, after the reviews and the scenes played
