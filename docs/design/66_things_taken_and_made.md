# 66. Things taken and made: closing the hole the blind reading found

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner.** The blind reading of three engine designs
(`docs/measure/65_engines_blind_read/report.md`) found a hole in my proposal: an improvised act could not take or make a
thing, so the fleece example had no path. The owner said "Yes, work it out". This file is that work.

It is a proposal. Nothing in it is approved, built or measured. No code was changed and nothing was run.

**Marks.** `[measured]` read by me in the code or a record, with the file. `[checker]` found by a helper that read the code
or the records; I did not open those lines myself. `[owner]` the owner's own words. `[mine]` my judgment.

**This is the third draft, and it is two things of unequal strength.** The engine half (one way of holding, a real
trifle) is small and I am fairly sure of it. The judging half (what a named thing is, and the edge of the game's own
goods) was broken twice by critics, and this draft answers them on paper only. Section 12 has the detail.

---

## 1. The short version

1. **The fleece did not fail for want of a new idea. It failed on a branch written to keep nothing.** The reader read the
   line correctly as a pick-up. The engine found no such thing and told the narrator to describe the picking up, with the
   words "Either way nothing goes into their pack" `[measured: scenes/inventory_actions.py 491 to 494,
   scenes/world_prompts.py 128 to 131]`.
2. **This kind of failure is common in the records.** A helper tabled 33 recorded cases around taking, picking up and
   making things. 20 failed, 5 worked and the rest were partial; five of the 33 are near the subject and not of it
   `[checker]`. That is far more evidence than there is for any kind of hold.
3. **You have already ruled on the principle.** "this should be possible to create a real item for improvised acts".
   "catalogued goods must be carried and trifles can be supplied by the place". "What is made is real (it works with the
   game's mechanics and stays), never a facade" `[owner: GOALS.md, review Q33, review Q34, the Stage 4 row]`.
4. **The fix for the fleece is small and has no new idea in it:** a trifle becomes an ordinary thing the game keeps.
   In the present engine that is one new kind of item with no numbers, made by the branch that today keeps nothing.
5. **The hard part is the edge of the game's own goods:** a branch that is nearly a club, reed cord that is nearly rope, a
   candle the page showed and the engine does not stock. My answer is one principle: **what is plainly there can always be
   held; what it can do is the engine's to say.** It needs one model judgment, which is not measured.
6. **I would build the small half before any second kind of hold,** on whichever engine carries the rewrite. I would not
   build the judging half until it has been measured (section 10).

---

## 2. What happens today

### 2.1 The fleece, step by step

From campaign B of Codex's live hours of 2026-11-30 `[checker: GPU hours B, turns.jsonl lines 25, 26, 30]`:

1. The player looked for fleece. The page said tufts of white fleece hung in the thorns. **No thing was made.** The
   narrator invented them.
2. The player typed "Pocket a tuft of the white fleece for the shepherd." The reader chose pick-up, with the item "tuft of
   white fleece". That reading is right.
3. The pick-up rule looked on the ground and among the things lying here. It found nothing, so it took its last branch:
   the narrator is told to describe the player picking up "an ordinary, worthless bit of the place", and that nothing goes
   into the pack `[measured]`. The page said "tucking it away". The pack stayed empty.
4. Back in town: "Show Corwyn the tuft of fleece". The show rule looks only at key items and the pack `[measured:
   scenes/inventory_actions.py 275 to 281]`. It answered "You don't have that to show." The talk step ran anyway, and
   Corwyn said: "It looks like a bit of wool from a thick coat" `[checker]`. She was speaking of a thing she was not shown.

So the words reached the right rule. The rule chose to keep nothing. That branch has no feature number; it dates from a
commit of 2026-10-21 `[checker: commit c24183c]`.

### 2.2 Three ways of holding a thing, each with its own verbs

| | Items | Loose things | Key items |
|---|---|---|---|
| What | Gear and goods from the data | What a ruling makes ("a loose rock") | Story tokens, keys, badges |
| Held in | The pack, 20 slots | The hand, 4 at most | No slot |
| Shown or given | yes | **no** | yes; given only to whom it is meant for |
| Used or equipped | yes | **no**, except as the means of an improvised act | keys open locks |
| Dropped | yes | yes | no; thrown away after a yes |
| Made by | Tables in data: loot, craft, forage | The open ruling's `needs` | Story gifts, the guild, a successful theft |

`[checker: core/models.py, engine/objects.py, scenes/inventory_actions.py; the 4 and the show rule measured by me]`

- A thing a ruling makes lands on the ground, never in the hand. Where it came from is not written on the thing
  `[checker: engine/ruling.py 303 to 311]`.
- A loose thing gets its tags from lists of words. A plank named "fence plank" is too heavy to lift, because "fence" is on
  the list of heavy words `[measured: data/rules/objects.yaml]`. That is a word list deciding meaning.
- The data already has the idea and the word: "A trifle of a good ('a scrap of cloth', 'a length of rope') is a trifle:
  a keepsake a person may hand over, never the good the market sells" `[measured: data/rules/inventory.yaml 66 to 69]`.

### 2.3 What the records hold

Among the 33 tabled cases `[checker]`, these are the kinds this note is about:

| Kind | Examples from play | What happened |
|---|---|---|
| The page named a thing; the engine held nothing | The fleece. A satchel of coins, rune stones and a parchment. A shirt in a scrap bin | Narrated as taken with an empty pack, or refused |
| Held one way, wanted another | A breastplate from the smith's rack was carried as a loose thing; "equip" then could not see it | "You aren't carrying anything matching 'breastplate'." |
| Made by a method no recipe covers | A charcoal rubbing of an inscription, twice. A wind-up toy | Nothing kept; or "You don't know how to make that" |
| A trifle the act needed | Charcoal for the rubbing | The ruling named no need, and the page conjured the charcoal |

What worked was mostly native: cooking a meal from a recipe and giving it away, forging gear at a forge, gifts from the
pack.

**Limits of this evidence.** Every player in these records was an AI. I read the fleece's code path myself; the other
rows stand on the helper's citations. About a quarter of the 33 are faults of pilot readers or of ownership, which this
note does not cover.

---

## 3. What you have already decided

| Your ruling | What I take from it |
|---|---|
| "this should be possible to create a real item for improvised acts" (GOALS.md, review Q33) | An improvised act may end in a real thing |
| "catalogued goods must be carried and trifles can be supplied by the place" (review Q34). The kit an act leans on "is carried or the act is refused, never conjured; any other small thing is the place's to supply" (the f706 row) | The game's goods are never conjured. Trifles are the place's to supply, named by the page or not |
| "What is made is real (it works with the game's mechanics and stays), never a facade. The player's skill, time and coin decide how they find out, never what is there. It is bounded, and what is never visited fades." (the Stage 4 row) | A made thing is kept. What is there is the engine's to decide. There are caps and fading |
| "Prose and game state agree. If the story says something was taken, killed, paid or found, the game says so too" (pillar 1) | The branch that narrates a taking and keeps nothing breaks this |
| Doc 42, which you approved, designs "the scene's things" as its step 5: a thing the page presented is made real when the player acts on it, its kind and properties "from data, never from the model's description". The step is a bounded trial that waits on your play after step 4 | The nearest thing to a standing design. Not built, and not yet decided by you |
| "this is going to need a larger pass on how stealing gear works" (2026-11-25, doc 46) | Taking what belongs to someone is not settled here |

---

## 4. The design

### 4.1 The small half: a trifle is a thing the game keeps

**Rule 1. One way of holding things.** Everything a character can hold is held one way, with one set of verbs: take,
drop, give, show, put on or in, store. A thing is in exactly one place: with a character, in a place, on a part of a
place, with a person, or inside another thing. A thing's class says which other rules apply (a trifle cannot be equipped;
a key item cannot be sold). No thing is ever "carried, but not there to show".

**Rule 2. A trifle is real.** A trifle has a name and a size, and no numbers: no price, no stats. It is saved, it can be
taken, dropped, given, shown, put somewhere and left, and it is told to the narrator. Nobody buys it. An improvised act
may lean on it as its means, as it may lean on anything real in the scene.

**Rule 3. It keeps where it first came from.** The engine writes on a new thing: found at, a piece of, made from, or a
copy of; the ids and names of its sources; who took or made it; and when. Giving it away does not change this. A person
who is shown or given the thing is told its name and where it came from. Two limits, plainly: the source is whichever
code the step chose, right or wrong; and most sources will be a place, because most things the page names have no id of
their own.

**Rule 4. Bounds.** Trifles lying in a place are capped and the oldest fade; today's numbers for loose things are 6 a
place and 30 days `[measured: data/rules/objects.yaml]`. A character carries at most 8 trifles (my number; yours to set),
counting those inside things they carry; a ninth is refused with that reason. Pieces from one source: 2 a day.

**Rule 5. The narrator is told, and never invents a taking.** It is given what was taken, made or used up, and what was
not. The instruction to describe a picking up while keeping nothing goes.

None of these five has a model in it.

### 4.2 The judging half: what is plainly there can be held; what it can do is the engine's

**Rule 6. Three kinds of thing, set by the data.**

- **The game's own goods:** whatever the data lists. They have numbers. They come only from the engine's own tables: a
  keeper's stock, a find the engine rolled, a body's loot, what grows here, a listed yield, a recipe.
- **Crude goods:** a poor version of one family of goods, made or taken by an improvised act from real things. A branch
  as a club, a bottle's neck as a blade, braided reeds as poor cord. The data gives each family that allows one a single
  crude grade, with numbers the engine sets. The player's words are its name. This is my reading of "a real item for
  improvised acts"; whether kit may have a crude grade is your question 3.
- **Trifles:** everything else.

**Rule 7. "What is it?", asked once about a thing the engine does not hold, and kept.**

```
answer = MODEL.narrow(the player's words for the thing, what it would come from, the kind of place)
         # one short call; both parts are choices from closed lists
         #   family     one family of the game's goods, read from the data (each kit good by name, coin,
         #              food and drink, herbs, ore and materials, weapons, armour and clothing ...), or none
         #   taking it  freely | with effort (and which kind of attempt) | cannot: fixed or too big |
         #              cannot: nothing like it is here
```

The engine itself knows the rest: whether the source is a person, a body or a keeper's place. Those go to the rules for
loot, asking and theft before anything else.

**Rule 8. Taking.**

```
take(actor, the thing):
    the engine holds it                          -> the rule for it, as now
    it is on a person or a body, or a keeper's   -> the rules for loot, asking and theft
    it cannot be taken (rule 7)                  -> refused, with that reason
    family is none                               -> a trifle
    family is one of the game's goods:
        the data's own rule can supply it here   -> that rule decides (forage, a find, a yield, stock)
        it cannot, and it is a piece taken from something real, and the family has a crude grade
                                                 -> a crude good
        it cannot, and the family is coin        -> "none here"
        otherwise                                -> a trifle, and the narrator is told it is no use as that good
                                                    (a spent arrow, a burnt stub, boots worn through)
    with effort                                  -> rolled first, as any attempt
```

- **A single thing moves:** it is that thing, now with the actor, and it is gone from the place. **A piece, or one of
  many, is a new thing**; its source stays.
- **A piece of one's own thing** (a strip torn from my cloak) is allowed; the engine writes on the source that a piece
  was taken.
- **A piece that would hurt someone or break what is not theirs** is not a taking. It goes to the rules for harm,
  breaking or theft.

**Rule 9. What an improvised act leaves.** In my proposal an improvised act ends with one narrow question, "what lasts
from this?" Its answers become four:

```
nothing            and anything picked up for the act was used up in it (sand thrown, a nail bent in a lock)
a lasting effect   as before
a mark             words on a thing or a place, which cannot be carried: initials cut in a table, a map in the dirt
a thing            made from: up to 3 codes, each used up | kept
                   family: as in rule 7      ends up: in hand | here | on or in a code      size      name
```

A made thing follows rule 8's last lines: a recipe if the character has one; else a crude good where the family has a
crude grade; else a trifle. A thing may also carry words: the player's own words for a note or a sign, or its source's
words for a copy where the engine holds them. If the player gave none, the game asks. The narrator never fills them.

**A change this needs in my proposal's reader:** a later step of the same line must be able to point at "the thing step 1
leaves" ("tear a strip and tie it to the branch"). Doc 65's reader allows only codes that are on the list.

### 4.3 What I have left open on purpose

**When "what is it?" is asked of a thing the narrator invented.** Two timings, neither measured:

- **At first use** (doc 42's way). No cost until the player reaches for the thing. But a sword the page showed and the
  engine cannot back is then answered with a trifle "no use as a weapon", or "none here". The page has already said
  otherwise.
- **As the passage is written.** One batched call after any passage that names new things, before it is shown: about
  half a second on your card. Goods the tables cannot back are caught before the player reads of them.

In my first two drafts the narrator classed its own names. A critic pointed out that it can then pass the check by
calling a sword a loose trifle. I dropped that. The count that would choose between the two timings is how often the
narrator presents goods the engine cannot back; in the records it is at least five times in 33 cases `[checker]`.

---

## 5. Lines walked through

On paper only, and by me. Two critics showed that my walk-throughs of the earlier drafts were wrong in about half the
lines. **Read this table as claims to be tested, not as results.**

| Ends as | Lines |
|---|---|
| **A trifle, kept** | The fleece ("Pocket a tuft of the white fleece"); then "Show Corwyn" works, and she is told what it is and where it was found. "I pick up a few pebbles". "then take my sack of offal". "I scrape some of the green slime into a jar" (a trifle inside the jar). "I pluck three feathers from the dead crow" (one trifle, "three feathers"). "I keep the arrow that hit me" (a trifle, no use as an arrow). "I give the tuft of fleece to Nell" (it is hers now; where it came from is unchanged). "I leave the pebbles in a line pointing north" (they lie there until they fade) |
| **A trifle after a roll for effort** | "I snap a dead branch off the oak" (a crude club instead, if weapons have a crude grade). "I pull a loose brick out of the wall"; what is behind it is the search rule's to say |
| **A crude good** | "I break the bottle on the bar and keep the jagged neck" (my own bottle; the bar's is the theft pass). "I braid the reeds into a length of cord", if you allow kit a crude grade; else refused by the craft rule |
| **A trifle that carries words** | The charcoal rubbings (a copy of the inscription). "I write a note and leave it under the innkeeper's door"; the game asks what it says |
| **A mark, not a thing** | "I carve my initials into the tavern table". "I draw a rough map of the cave in the dirt" |
| **Nothing kept: used up in the act** | "I pick the lock with a bent nail I find on the floor". "I grab a handful of sand to throw in his eyes" |
| **The data's own rule** | "I pick some of the blue flowers", if they are a listed herb; else a trifle. "I gather an armful of firewood", if firewood is a good. "I take the dead bandit's boots": the body's loot; if it rolled none, a trifle, worn through |
| **A real good, or none** | A satchel of coins the page invented: coin is never a trifle, so "none here", and the page stands contradicted unless the passage was checked as it was written (4.3) |
| **Someone's: waits on the stealing pass** | The breastplate on the smith's rack. "I take one of the candles from the shrine". "I take the map off the wall of the guild hall". "I unhook the lantern" at an abandoned mill is no one's: the engine's find if it rolled one, else a trifle, no use as a light |
| **Two players, one thing** | A single thing moves to the first taker; the second sees it in the first one's hand |

**What these rules do not solve.**

- **A gift promised in speech.** A tinker offered a wand; the engine held no wand.
- **Words on a thing the engine did not write.** "I take the letter off the dead courier": the engine has no letter and
  no text. That is a request put to the world, for the ruling of your Stage 4 row, not for this note.
- **Taking or borrowing what is someone's.** Your larger pass on stealing.
- **What a substance does.** Slime and glowing water are names to the engine.
- **What the world does with a thing left for someone.**
- **A thing knocked away in a fight** (the dagger). That is the foe's own weapon moving: a native matter.

---

## 6. What it costs

All `[mine]`, on the basis of doc 65 section 4: a narrow question is about 0.4 s on your card and about 1 s on a 3060.

| When | Model calls | Your card | A 3060, by estimate |
|---|---|---|---|
| Rules 1 to 5: holding, showing, giving, keeping a trifle | none | 0 | 0 |
| "What is it?" for a thing the engine does not hold | 1 narrow call, once per thing | about 0.4 s | about 1 s |
| An improvised act that leaves a thing | none added: the same last question, with a longer answer | about +0.2 s | about +0.4 to 0.7 s |
| If names are classed as a passage is written (4.3) | 1 call on a passage that names new things | about 0.5 s | about 1.2 s |

---

## 7. The smallest change, and what does not depend on my proposal

Nothing of my proposal is approved, and the rewrite under way is the method of holds. So this matters.

**The smallest change that fixes the fleece in the present engine** `[mine, from the helper's reading of the code]`:

1. One new base in the items data: a trifle, with no numbers. An item needs only an id, a base and a name, and it has a
   `source` field, used today for gear the player crafted `[measured: core/models.py 185 to 192]`.
2. The pick-up rule's last branch makes one and puts it in the pack, in place of telling the narrator to keep nothing.
3. Rule 7's question is asked before that branch, so that coin and gear are not made into trifles by a careless line.

Show, give, store and drop then work with no change, because a trifle is an ordinary item. Three places in the item code
would treat such an item oddly and need a look: its price is floored at 1, its category falls to "armor", and it does not
stack `[checker: engine/items.py 376 to 381, engine/inventory.py 176 to 206]`.

| | In the present engine, or under holds | In my proposal |
|---|---|---|
| Rules 1 to 5 | The change above, plus a made thing landing in the hand | Already so: everything has an id and one custody |
| Rule 6, crude goods | A crude base for each family that allows one, in the items data | The same |
| Rules 7 and 8 | Asked at first use, as doc 42's step 5 has it | One general offer, "take or gather", aimed at a code |
| Rule 9 | The open ruling's `needs` already makes a thing | The last narrow question gains answers |

Codex reached the same view of the fleece after its live hours ("The named pickup should be the first engine change that
a player can verify end to end"), and the trial's own review moved the fleece out of the cases for holds, as "Native
custody and Show" `[checker: Codex's reply of 2026-12-01; docs/measure/62_trial/c0-review.md 25]`.

---

## 8. Other ways I weighed

| Way | Verdict |
|---|---|
| **Leave it to the open ruling's `needs`,** and have the made thing land in the hand | Part of the answer for making. It does nothing for the commonest case, a pick-up, which never reaches the ruling. In the one live case on record the ruling did not name the charcoal it needed `[checker: docs/play, 2026-11-16]`. No rate has been measured |
| **A hold in place of a thing** ("has a tuft of fleece" as a lasting effect on the player) | No. It cannot be dropped, given or stolen, and where a thing is belongs to a native rule. Doc 62's own division rule forbids it |
| **Ask the model whether the thing has worth** (my first draft) | No. A small model will judge "worth" differently each time: a branch for a walking stick, a candle, an armful of firewood |
| **Refuse whatever the tables cannot back** (my second draft) | No. It refuses the arrow that has just hit the player and the boots on a body that is plainly shod |
| **The narrator classes its own names** (both drafts) | No. It can pass the check by calling a sword a trifle |
| **Tables in data of what each creature and part yields** | Right wherever the data exists, and it wins there (rule 8). It cannot be the base, because players reach for what no table lists |
| **The model writes the item,** numbers and all | No. The engine decides every number, and the outside evidence on models writing state is poor (doc 65 section 3, F6) |

---

## 9. Where this is weak

1. **Rule 7 is one model judgment, and it is not measured.** The likeliest slips: a stick called a staff or a staff
   called a stick; a part that can come away called fixed; and a wrong family from a long list, which sends the thing to
   the wrong table.
2. **"A trifle, no use as that good" is a small facade, told plainly.** The player holds a "lantern" that gives no light.
   I chose it over refusing a thing the page showed. You may weigh that the other way.
3. **Crude goods are new numbers.** One grade a family is small. It is still a balance question, and for kit it touches
   your ruling that kit is never conjured.
4. **A trifle does little.** It can be held, shown, given, left, read, and leaned on by another attempt. I think prose
   and state agreeing is worth that on its own. I cannot show that players will.
5. **"Where it came from" is thin.** Most sources will be a place. And it records the reader's choice, right or wrong.
6. **The narrator's inventions are not solved here** (4.3). A satchel of coins the page invents is still a broken promise
   unless passages are checked as they are written.
7. **Every player in the records was an AI.** How often a person reaches for a trifle is not known.
8. **Two drafts of the judging half failed review.** This one has not been reviewed. Section 12.

---

## 10. The cheapest honest way to measure it

Nothing here is proposed for building yet. In order of cost:

1. **No card.** Rules 1 to 5 have no model in them. A plain test can show that a trifle is made, is in the pack, survives
   a save and a reopening, and reaches show and give.
2. **A few minutes on the card: rule 7's question.** About 80 named things, each with what it comes from and the kind of
   place. Half from the recorded cases and the two critics' lines, half written by a session that has not seen this file,
   with a good share at the edge of the game's goods. Labelled blind by two readers. Bars written first. This can ride in
   the reader bench's window.
3. **A few minutes more: rule 9's answer,** on about 40 lines that make, mark or use up a thing.
4. **A count from kept passages:** how often the narrator presents one of the game's goods that the engine cannot back.
   That count chooses between the two timings of 4.3, and it needs no card if recorded passages are used.

What this cannot show: whether a person finds a pocketed tuft of fleece worth having.

---

## 11. Questions that are yours

I have not assumed answers to any of these.

1. **Was "keep nothing" ever your decision?** The pick-up rule's last branch narrates a taking and keeps nothing. I found
   no ruling of yours for it, and it pulls against pillar 1. If it was yours, rule 2 challenges it, with the fleece as the
   evidence.
2. **How many trifles may a character carry?** I propose 8. Today a loose thing takes no pack slot and the limit is 4.
3. **May an improvised act make a crude version of one of the game's goods,** with numbers the engine sets: a branch as a
   poor club, reed cord as poor rope? For kit, your ruling says "carried or the act is refused, never conjured". Reed
   cord is made from real reeds, not conjured, but it is your reading that counts.
4. **When the page shows a good the engine cannot back, which is worse:** a trifle told plainly as no use (a lantern that
   gives no light), or "none here"?
5. **Is a loose trifle indoors free to take** (a nail from the smith's floor), or the keeper's?
6. **Doc 42's step 5 waits on your play after step 4.** Has that play happened, and should this note fold into that step
   or stand beside it?
7. **Should the small half come before a second kind of hold?** I think so, on the count of cases. It is your order to set.

---

## 12. How this note was checked

- **The facts.** A helper checked 63 statements of the first draft against the code and the records: 43 right, 17 partly
  right, 1 wrong, 2 it could not check `[checker]`. The wrong one: I had called doc 42's step 5 approved; the doc is, and
  the step waits on your play. All are corrected here.
- **The first critic** was given the goals, my proposal, the first draft and sixteen ordinary lines. About half ended
  wrongly refused, wrongly paid or as a facade. The model was being asked about "worth"; trifles the page had not named
  were refused; two players could take the same coin.
- **The second critic,** a fresh one, was given the second draft, the same sixteen lines and eight new ones. It found my
  own walk-through right on about six of the sixteen. A piece of a fixed thing had no rule; goods the tables could not
  back were refused though plainly there; carvings and drawings had no home; the narrator was classing its own names.
- **What changed for this draft:** the question is about the thing itself and whether it can come away (rule 7); a thing
  plainly there can always be held (rule 8); crude goods (rule 6); marks, and things used up in the act (rule 9); the
  narrator no longer classes its own names (4.3); and the walk-through makes no count.
- **This draft has not been reviewed by a critic.** Rules 1 to 5 were not faulted by either critic except for their size:
  one called a full merging of the three ways of holding a large change, which is why section 7 gives the small form.
