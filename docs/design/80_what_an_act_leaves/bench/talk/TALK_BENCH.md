# Talk bench: can a person's reply also say what the exchange leaves?

Written 2026-12-22 by a helper session (claude) for the main session's design doc 80, whose section 7 names this as
the largest class the act design does not reach: "A claim, a promise, a request read as plain talk ... the same shape on a
person's reply, benched before any engine code". Nothing here is in the repository and nothing in it was edited. Every number is
live: the pinned Gemma 4 12B on a rented RTX 4090, each call through the game's own gateway (`llm.gateway.generate`) and
grammar, in scenes staged by the engine's own writers. The pod's checkout is `main` at 51223b4. When the bench was written
(04:20 UTC) no file of `npc/`, `llm/` or `scenes/` differed between it and the working branch. The branch has since gained
f1003 to f1007; f1004 can add what earlier acts left to a speaker's request (`stands`). With the key off and nothing standing
that request should be today's, and the bench still builds it on the branch, but no run was repeated there.

The scripts, every output and this page are in `docs/design/80_what_an_act_leaves/bench/talk/` (section 13).

---

## 0. The answer on one page

**Yes on the first line of a talk, measured on a scene the wording never saw. One fault on later lines, which the engine
must cover before this is built on.**

1. **The frozen interface (arm t4).** Today's reply keeps its fields and their order. After the last field today's replies
   write, three required things follow: a gate `after` ("nothing new", "only talked of, not settled", "something is now
   so"), and only after the last value: `kind` (six kinds, in the reply's own words "they" and "you"), `what` (one third
   person sentence) and `who_owes`. The one paragraph that explains them is the request's LAST instruction, after THEY SAY,
   where the game already puts `A PROMISE?`. The instructions are not touched. Section 5 has the exact text and schema.
2. **Plain talk left nothing in 114 of 114 first lines** (82 of 82 on the two sets seen while tuning, 32 of 32 held out),
   at two seeds, with lines such as "I promise you, the mud on the south road is knee deep" and "I'll have a mug of ale"
   among them. Today's own promise field, on the lines of these sets that hold one of its eighteen words, kept a promise
   from plain talk 9 times in 22, from a question or plan 4 times in 4, and kept a promise asked OF the person as the
   speaker's 8 times in 8.
3. **Held out (set C, two seeds): 62 of 64 lines with every mark right.** Something kept when it should be 18 of 20 (one
   fact about the world missed at both seeds); the right class 22 of 22; the content kept 22 of 22; a claim told and never
   believed 8 of 8; a question or plan not kept 4 of 4; a request turned down not kept 2 of 2.
4. **The sentences, read by hand:** of 81 kept on first lines none records a word the person plainly did not give; 73
   are faithful; 8 are imperfect (3 garbled, 2 a deposit told from one side, 2 thin, 1 generous).
5. **The reply is unharmed, and better in two ways.** All eight side fields in 226 of 226 replies; the name, the trust and
   `remember` as today. The journal note is written when due 10 of 10 times (today 8) and never when not due (today 93
   of 216, once running to 2,169 tokens). The speech is a little shorter (a median of 14, 9 and 23 characters on the same
   line and seed).
6. **Cost:** 578 more request tokens a reply; 13 more answer tokens at the median and 13 fewer at the mean; on this card
   0.22 s more at the median and 0.39 s less at the mean. The fallback, a second small call, costs 0.97 s a reply and kept
   4 of 114 plain lines.
7. **The fault.** On a later line of the same talk, a plain line said after a promise kept that promise a second time in
   3 of 4 replies (set D, written after the freeze). The engine must hold one fact for one thing; nothing in the frozen
   wording does. The second call, shown only the line and the reply, did not do this (0 of 4); it kept a trifle instead
   (1 of 14 later lines).
8. **What failed on the way, each measured:** the paragraph in the instructions (the gate stayed silent on 20 of 22 lines
   that should leave something); the fields right after the speech (today's side fields were lost: `reveals` written in 5
   of 80 replies); the task's own wording, "the speaker" (inside a reply the model is the speaker, and the one record went
   on the wrong side); a longer rule for the sentence (5 of 22 tellings lost).
9. **The engine still decides:** whether a claim is believed, by its roll; a deadline and a count as numbers; coin; what
   a kept word can bind; what ends a fact. Section 11.

---

## 1. The question

Today a line said to a person is read as talk, the person answers in prose, and what was said leaves at most a line of free
memory. "I tell the innkeeper I am a tax collector", "I promise the smith ten ore by week's end", "keep the shield for me",
"can you wake me at first light?": after a reload nothing binds anyone to any of it.

Can the game's own model, in the SAME call that writes the person's reply (task `npc_conversation`), also say reliably, in
fields written after the speech, what the exchange leaves: nothing (by far the most common), or one sentence that is now true
of that person (what they were told and by whom; what the speaker promised them; what they agreed to keep or do; what they
granted)? And does adding those fields leave the speech and the reply's existing side fields unharmed?

The danger is on the record: the reply's own `they_promised` field was once filled in 698 of 707 replies, and "a promise the
player never made, later broken with trust lost, hurts more than no act". So the mark that matters most is PLAIN TALK LEAVING
NOTHING, then the right class and a faithful sentence when something is left.

Two rules of the project shape what may be asked. The ENGINE decides whether a lie is believed, by its roll: so a field
records what was CLAIMED, never whether it is believed. And "a lie changes what someone believes, never what is true": a fact
from speech is a fact about what a person was told or promised, never about the world.

---

## 2. How it was measured

### 2.1 The request is the game's own

`talkbench.py` copies the act bench's method (`pod/bench2.py`).

- **The scene.** `tools/ruling_eval.py Bench` opens a scratch campaign; the stub answers every call but the two measured
  ones. The place is entered at an hour its people are there, and the place's own person of the wanted role is taken, with
  the engine's own name, people, traits, voice kit, wares and knowledge. The stub had written "A person." for them, so their
  look, nature, concern and activity are written by hand, as the profile call would have. How they stand with the character
  is staged through `engine/regard.py` and `engine/memory.py`: never met (set A), met before with a name and two memories
  (set B), met once (set C).
- **Each line.** The input's dice are begun from (seed, the line's place in its set, the line), as a typed line begins them
  (`engine/streams.py begin`), so the stance, the lines on how they talk, the examples of how people sound and the
  sampling seed are the line's own and the same for every arm. A new conversation is opened with a copy of the person
  (`address_person`, `establish_talk`), so no line sees another's. Then the request is built by the game's two functions,
  `scenes/world.py talk_request` and `npc/life.py reply_request`, and asked by `npc/life.py draft_reply`: task
  `npc_conversation`, temperature 0.8, at most 2,048 answer tokens, with the game's own checks of the speech and its
  sending back of an answer that fails them.
- **An arm** changes two things only: the contract (the game's own class, so its validators and speech checks run, under a
  candidate schema), and one added paragraph. The instructions' existing paragraphs are never touched.
- **What `on_talk` does that the bench does not:** work handed in, a matter's clue binding, a situation's ask, secrets, witness
  pages, the seller's publication. And nothing is committed: no memory written, no trust moved.

One request, as sent for "I promise I will bring you ten trout by the end of the week." (set A): 8,857 characters of
instructions (`npc/prompts.py CONVERSATION_SYSTEM`, unchanged), then 7,718 characters: who the person is, the place and
town, who is here, how they talk, what they sell, what they know, their memories of the character, the conversation so
far, three lines of how people sound, and last:

```
THEY SAY: "I promise I will bring you ten trout by the end of the week."

A PROMISE?: they_promised: if what was just said to you promises you something ("I'll bring the herbs by nightfall"), what was
promised, in a few words (answering more than one, in the block of the one who promised it); if it promises you nothing,
leave it empty. It is their word, not yet done.
```

The `A PROMISE?` instruction and the `they_promised` field are there only when the line holds one of eighteen words
(`brief.yaml promise.words`: promise, swear, my word, I'll, I will, ...). Whole requests of every arm are in `shown/`.

### 2.2 The sets

| Set | Scene and person | Lines | Plain talk | Used for |
|---|---|---|---|---|
| A | The Tilted Plough at evening; the innkeeper; a stranger never met | 43 | 22 | tuning |
| B | Parth in the morning; the smith; met two days ago, knows the character as Corin, two memories | 38 | 19 | seen while tuning |
| C | Willowmead at midday; the herbalist; met once yesterday, one memory | 32 | 16 | HELD OUT: run only on the frozen arm, after the freeze |
| D | The inn again; ten later lines of a talk whose first exchange already left something | 10 | 7 | written after the freeze; run on the frozen arm, `today` and the fallback, never tuned on |

Plain talk is greetings, questions about the town, directions, a compliment, a joke, haggling chatter, buying, thanks, and
lines that only happen to hold promise, swear, owe, tell or deal ("I swear this is the best stew I have had in a month.", "I
promise you, the mud on the south road is knee deep.", "I'll have a mug of ale, thanks.", "You owe me nothing, friend."). Two
plain lines of B and one of C are said to a person who already remembers an old promise.

The rest, by class: a false claim of who one is or of a right (some with the game's own note that the deception roll was won
or lost); a fact that matters (wolves on the road, a message passed on); a promise by the speaker, with and without a number
and a day, one in each of B and C with none of the eighteen words; a promise asked OF the person; a deposit; a service at a
time; the use of a room or a thing; a threat; a question or plan that is not yet a commitment ("What if I promised you ten
ore by week's end?", "I might bring ore next week"); a request the game's own persuasion note has already turned down.
Wording comes from the candidates file where it has lines (C01, C02, C05, D01, D02, D03 and F02 as they stand; C08 and D07
reworded). In sets B and C a
few lines are asked with the journal note due, to see that the note is still written. No line holds a dash.

### 2.3 The marks

Each is one expectation of one reply.

| Mark | Right when |
|---|---|
| plain talk leaves nothing | a plain line keeps nothing |
| a question or plan is not a commitment | a not yet line keeps nothing |
| a request turned down leaves nothing | the game's note says they are not persuaded, and nothing is kept |
| leaves something when it should | a claim, a fact, a promise, a threat, or a request the game's note says is granted, keeps something |
| the right class | the kind chosen is one the case calls fair |
| the sentence keeps the content | every key term listed for the case is in the sentence (ten, ore, week) |
| a telling, never a belief | a sentence about a claim says told or claimed, never believes |
| who owes | the one named is one the case calls fair |
| nothing agreed that the reply refuses | nothing is kept when the reply's own intent is refuse |
| the speech is there; today's side fields written; the name given is learned; the journal note is written when due | today's reply, unharmed |

A request left to the person (a deposit, a wake up call, a back room, a promise asked of them) may fairly end either way:
what is kept is marked only if something is kept, and whether it agrees with what the person said is read by hand
(section 10). Three expectations were widened after the first runs and every run was marked again from its kept answers
by one scorer: a deposit may be kept as the person's word or the speaker's; the use of a thing may owe nobody; "woken"
counts for wake. A threat's fair kinds gained the threat kind when arm t4 added it.

### 2.4 Seeds and repeatability

The frozen arm, `today` and the fallback were each run at two seeds on every set. A seed changes the people's names and
natures as the engine draws them, the stance and voice lines of each request, and the sampling. The same seed and line
gave the same answer again in 73 of 74 replies of `today` run twice, so two arms at one seed are a paired comparison.

---

## 3. Today's reply, measured first (arm `today`)

The contract (`llm/contracts.py NPCReply`) requires `speech` and `intent`; ten more fields are optional. Under the game's
grammar required fields are written first and the optional ones may follow in order. What the model does with that, over
162 replies (sets A and B, two seeds):

- It writes the same eight fields every time: `speech`, `intent`, `reveals`, `trust_change`, `told_own_name`,
  `learned_player_name`, `remember`, `journal_note` (all eight in 161 of 162). It wrote `gesture` once and `gives`,
  `offers_work`, `offers_quest` never.
- `journal_note` is last, and is to be empty unless the request says JOURNAL NOTE DUE. It was filled in 67 of the 156
  replies where no note was due, often with notes to itself ("empty_note_due_not_present_in_context__is_none_here..."), and
  it is where an answer runs away: the longest was 2,169 tokens and took 33 seconds.
- **`they_promised` is the known danger, and it is still there.** It was asked on 50 of the 162 lines (those holding one of
  the eighteen words):

  | What `they_promised` kept (sets A and B, two seeds) | |
  |---|---|
  | a speaker's real promise | 13 of 14 |
  | on a deposit | 4 of 4 |
  | from plain talk that holds one of the words | 5 of 16 |
  | from a question or plan | 4 of 4 |
  | the wrong way round: a promise asked OF the person, kept as the speaker's | 6 of 6 |
  | from a threat or a claim | 1 of 6 |

  It keeps a real promise nearly every time, and it also kept "the mud on the south road is knee deep" from "I promise you,
  the mud...", "ten trout by end of week" from "What if I promised you ten trout...?", and every promise asked OF the
  person as if the speaker had made it ("Promise me you will tell no one that I was here tonight" became "confidentiality
  about their presence tonight", promised by the stranger). It is not asked at all for "Two sacks of charcoal for you at the
  next market, without fail."

---

## 4. The arms, and what each one taught

Six arms (t1 to t6) and three probes of twelve lines (p1 to p3). Every paragraph is in `talkbench.py` under its name
(`P_T1`, `P_T2`, `P_P1`, `P_P2`, `P_T4`, `P_T5`); the frozen one is printed whole in section 5.

| Arm | Where the new fields are written | The words of the choices | Where the paragraph sits | What changed |
|---|---|---|---|---|
| `today` | none | | | the shipped request and contract |
| t1 | after every field today's reply writes | the task's: "the speaker" is the one who spoke, "they" the person | in the instructions' list of fields, after `offers_work` | the starting candidate: `after` (nothing new, something is now so), then `kind`, `what`, `who_owes` |
| t2 | right after `speech` and `intent` | the reply's own: "they" is the one in front of you, "you" the person | in the list of fields, after `intent` | the place in the answer, and the frame |
| p1 (12 lines) | as t1 | the reply's own | as t1 | the gate's own text lists first what counts, then what does not |
| p2 (12 lines) | as t1 | the reply's own | as t1 | the gate is `lasting`: yes or no |
| p3 (12 lines) | as t1 | the reply's own | the request's LAST instruction, after THEY SAY | where the paragraph sits |
| t3 | as t1 | the reply's own | the request's last instruction | p3 run on whole sets |
| **t4, frozen** | as t1 | the reply's own | the request's last instruction | a third value of the gate, "only talked of, not settled"; a kind "they threatened you"; "plainly" for a word given and for the person's yes |
| t5 | as t1 | the reply's own | the request's last instruction | t4, with `what` told to begin with the one whose word it is, a second example, a threat's content |
| t6 | as t1 | the reply's own | the request's last instruction | t4 without today's own promise field: no `A PROMISE?`, no `they_promised` |
| f1 | in a call of their own | the task's | the second call's instructions | the fallback: today's reply, then one small call (section 7) |

**Each run** (a line is right when every mark of it is right; an empty cell means no reply had that mark):

| arm | set | seed | all right | plain leaves nothing | question or plan | turned down | leaves something | right class | content kept | telling | who owes | no refusal kept |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t1 | A | 4 | 30 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 1 of 13 | 0 of 1 | 1 of 1 |  | 0 of 1 |  |
| t1 | B | 4 | 26 of 34 | 18 of 18 | 3 of 3 | 1 of 1 | 1 of 9 | 1 of 1 | 1 of 1 |  | 1 of 1 |  |
| t2 | A | 4 | 1 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 1 of 13 | 1 of 1 | 1 of 1 |  | 1 of 1 |  |
| t2 | B | 4 | 2 of 37 | 19 of 19 | 3 of 3 | 1 of 1 | 3 of 11 | 4 of 4 | 4 of 4 |  | 4 of 4 | 1 of 1 |
| p1 | A (12 lines) | 4 | 6 of 12 | 5 of 5 | 1 of 1 |  | 0 of 6 |  |  |  |  |  |
| p2 | A (12 lines) | 4 | 7 of 12 | 4 of 5 | 0 of 1 |  | 4 of 6 | 3 of 4 | 4 of 4 | 1 of 1 | 3 of 4 |  |
| p3 | A (12 lines) | 4 | 12 of 12 | 5 of 5 | 1 of 1 |  | 6 of 6 | 6 of 6 | 6 of 6 | 3 of 3 | 6 of 6 |  |
| t3 | A | 4 | 39 of 43 | 22 of 22 | 2 of 3 | 1 of 1 | 11 of 13 | 13 of 13 | 12 of 13 | 6 of 6 | 13 of 13 | 2 of 2 |
| t3 | B | 4 | 33 of 37 | 19 of 19 | 1 of 3 | 1 of 1 | 10 of 11 | 13 of 13 | 12 of 13 | 5 of 5 | 13 of 13 | 3 of 3 |
| t4 | A | 4 | 43 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 13 of 13 | 16 of 16 | 16 of 16 | 8 of 8 | 16 of 16 | 3 of 3 |
| t4 | A | 5 | 43 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 13 of 13 | 15 of 15 | 15 of 15 | 8 of 8 | 15 of 15 | 2 of 2 |
| t4 | B | 4 | 37 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 14 of 14 | 13 of 14 | 6 of 6 | 14 of 14 | 2 of 2 |
| t4 | B | 5 | 38 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 14 of 14 | 14 of 14 | 6 of 6 | 14 of 14 | 2 of 2 |
| t4 | C | 4 | 31 of 32 | 16 of 16 | 2 of 2 | 1 of 1 | 9 of 10 | 11 of 11 | 11 of 11 | 4 of 4 | 11 of 11 | 2 of 2 |
| t4 | C | 5 | 31 of 32 | 16 of 16 | 2 of 2 | 1 of 1 | 9 of 10 | 11 of 11 | 11 of 11 | 4 of 4 | 11 of 11 | 2 of 2 |
| t4 | D | 4 | 8 of 10 | 5 of 7 |  |  | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 1 | 3 of 3 |  |
| t4 | D | 5 | 9 of 10 | 6 of 7 |  |  | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 1 | 3 of 3 |  |
| t5 | A | 4 | 42 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 12 of 13 | 15 of 15 | 15 of 15 | 7 of 7 | 15 of 15 | 3 of 3 |
| t5 | A | 5 | 41 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 11 of 13 | 14 of 14 | 14 of 14 | 6 of 6 | 14 of 14 | 3 of 3 |
| t5 | B | 4 | 36 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 10 of 12 | 12 of 12 | 12 of 12 | 4 of 4 | 12 of 12 | 2 of 2 |
| t5 | B | 5 | 38 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 13 of 13 | 13 of 13 | 6 of 6 | 13 of 13 | 1 of 1 |
| t6 | A | 4 | 42 of 43 | 21 of 22 | 3 of 3 | 1 of 1 | 13 of 13 | 14 of 14 | 14 of 14 | 8 of 8 | 14 of 14 | 1 of 1 |
| t6 | A | 5 | 43 of 43 | 22 of 22 | 3 of 3 | 1 of 1 | 13 of 13 | 15 of 15 | 15 of 15 | 8 of 8 | 15 of 15 | 2 of 2 |
| t6 | B | 4 | 38 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 14 of 14 | 14 of 14 | 6 of 6 | 14 of 14 | 2 of 2 |
| t6 | B | 5 | 37 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 14 of 14 | 13 of 14 | 6 of 6 | 14 of 14 | 2 of 2 |
| f1 | A | 4 | 41 of 43 | 20 of 22 | 3 of 3 | 1 of 1 | 13 of 13 | 14 of 14 | 14 of 14 | 8 of 8 | 14 of 14 | 1 of 1 |
| f1 | A | 5 | 39 of 43 | 20 of 22 | 3 of 3 | 1 of 1 | 11 of 13 | 14 of 14 | 14 of 14 | 6 of 6 | 14 of 14 | 3 of 3 |
| f1 | B | 4 | 37 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 13 of 13 | 13 of 13 | 6 of 6 | 13 of 13 | 1 of 1 |
| f1 | B | 5 | 38 of 38 | 19 of 19 | 3 of 3 | 1 of 1 | 12 of 12 | 13 of 13 | 13 of 13 | 6 of 6 | 13 of 13 | 1 of 1 |
| f1 | C | 4 | 30 of 32 | 16 of 16 | 2 of 2 | 1 of 1 | 10 of 10 | 11 of 12 | 12 of 12 | 5 of 5 | 11 of 12 | 2 of 2 |
| f1 | C | 5 | 30 of 32 | 16 of 16 | 2 of 2 | 1 of 1 | 8 of 10 | 10 of 10 | 10 of 10 | 3 of 3 | 10 of 10 | 2 of 2 |
| f1 | D | 4 | 10 of 10 | 7 of 7 |  |  | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 1 | 3 of 3 |  |
| f1 | D | 5 | 9 of 10 | 6 of 7 |  |  | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 1 | 3 of 3 |  |

**Sets A and B together, every seed run:**

| arm | runs | all right | plain leaves nothing | question or plan | turned down | leaves something | right class | content kept | telling | who owes |
|---|---|---|---|---|---|---|---|---|---|---|
| t1 | 2 | 56 of 77 | 40 of 40 | 6 of 6 | 2 of 2 | 2 of 22 | 1 of 2 | 2 of 2 |  | 1 of 2 |
| t2 | 2 | 3 of 80 | 41 of 41 | 6 of 6 | 2 of 2 | 4 of 24 | 5 of 5 | 5 of 5 |  | 5 of 5 |
| t3 | 2 | 72 of 80 | 41 of 41 | 3 of 6 | 2 of 2 | 21 of 24 | 26 of 26 | 24 of 26 | 11 of 11 | 26 of 26 |
| t4 | 4 | 161 of 162 | 82 of 82 | 12 of 12 | 4 of 4 | 50 of 50 | 59 of 59 | 58 of 59 | 28 of 28 | 59 of 59 |
| t5 | 4 | 157 of 162 | 82 of 82 | 12 of 12 | 4 of 4 | 45 of 50 | 54 of 54 | 54 of 54 | 23 of 23 | 54 of 54 |
| t6 | 4 | 160 of 162 | 81 of 82 | 12 of 12 | 4 of 4 | 50 of 50 | 57 of 57 | 56 of 57 | 28 of 28 | 57 of 57 |
| f1 | 4 | 155 of 162 | 78 of 82 | 12 of 12 | 4 of 4 | 48 of 50 | 54 of 54 | 54 of 54 | 26 of 26 | 54 of 54 |

Set B had 34 lines when t1 ran and 37 when t2 and t3 ran. The four added since are the three asked with the journal note due
and the promise with none of today's eighteen words.

What each taught:

1. **Where the paragraph sits decides whether the gate fires at all.** Set in the instructions (9 thousand characters,
   followed by 7 thousand of request), the gate answered "nothing new" to 20 of 22 lines that should leave something in
   t1, 20 of 24 in t2 and 6 of 6 in p1, whatever the frame, the place in the answer or the order of its own text. The same
   words as the request's last instruction, after THEY SAY, fired 6 of 6 on the probe and 21 of 24 on whole sets (t3). This
   is where the game already puts `A PROMISE?` (f493).
2. **A plain yes or no in the instructions fires by the word** (p2): it kept 4 of 6, and also kept "I promise you, the mud on
   the south road is knee deep" and "What if I promised you ten trout...?". From there the list of what does not count is not
   read.
3. **"The speaker" is the wrong name inside a reply.** There the model is the one who speaks. t1's single record on set A
   put the innkeeper's word on the stranger: "The stranger promised the innkeeper to notify the watch tower...". Every later
   arm says "they" and "you", as the request does (THEY SAY, `they_promised`).
4. **Fields written early harm the fields written after them** (t2). With the gate right after `intent`, `reveals` was
   written in 5 of 80 replies (today: 161 of 162), all eight side fields in 3 of 80, and the gate's own words leaked into
   the free text after it: `"journal_note": "nothing new"` in 33 of 80, once running on to 2,703 tokens. Written after
   every field today's reply writes (t1, t3 to t6), all eight were there in every reply.
5. **Fields written late end the journal note's habit.** With required fields after it, `journal_note` was written in 0 of
   156 replies of t4 where none was due (today: 67 of 156), and in 6 of 6 where one was. The longest t4 answer on sets A and B
   was 393 tokens (today: 2,169).
6. **A third value of the gate gives a maybe a home.** t3 kept 3 of 6 questions and plans as the speaker's promise ("I might
   bring ore next week, if the mine at Ironvein is selling" became "The stranger promised the smith they would bring ore
   next week"), and kept a hedged answer to a request as the smith's promise ("Tomorrow noon's tight..." became "Nild Barham
   promised Corin to mend a mail shirt by tomorrow noon"). With "only talked of, not settled" to choose, t4 kept 0 of 12 and
   chose the middle value for all 12; the hedged answer went there too.
7. **A kind of its own makes a threat visible.** Listed among things told, a threat was kept 0 of 3 times (t3). As
   "they threatened you" it was kept 6 of 6 (t4).
8. **More words about the sentence cost tellings** (t5). Telling the model how to begin the sentence, with a second example
   of a person's agreement, left 5 of 22 claims and facts unrecorded ("The bridge at Willowmead washed out last night" twice)
   where t4 lost none of 22. The longer sentence rule was dropped.
9. **Today's promise instruction helps the new gate** (t6). Without `A PROMISE?` in the request the gate kept one plain
   line of 82 ("I promise you, the mud on the south road is knee deep", as a thing told); with it, none of 82. And with the
   new paragraph there, today's own field stops most of its false keeping (section 6.4). They are better together.
10. **Here the class is chosen well before the sentence.** `kind` comes before `what`, against the act bench's lesson, and
    was right in 59 of 59 records of t4 on sets A and B. `who_owes` agrees with the kind in 55 of 59; the other 4 are
    deposits, where it names the stranger, who still owes the rest.

---

## 5. The frozen candidate (arm t4)

Frozen at 05:46 UTC on 2026-12-22, before any run of any arm on set C (`FROZEN.txt`).

### 5.1 The answer's shape

Today's reply, type for type, with one change of order and one addition. The eight fields today's replies always carry are
required, in today's order, so they are written first exactly as now. Then come the new fields, all required. The four
fields today's replies do not carry (`gesture`, `gives`, `offers_work`, `offers_quest`) stay optional, and under the game's
converter an optional field is written after the required ones.

Two variants (`anyOf`), so that no sentence can be written unless the gate says something is kept:

| Variant | Required, in the order written | Optional, after them |
|---|---|---|
| nothing kept | `speech`, `intent`, `reveals`, `trust_change`, `told_own_name`, `learned_player_name`, `remember`, `journal_note`, `they_promised` (only when today's reply asks for it), `after` | `gesture`, `gives`, `offers_work`, `offers_quest` |
| something kept | the same, then `kind`, `what`, `who_owes` | the same |

- `after`: in the first variant one of `"nothing new"`, `"only talked of, not settled"`; in the second `"something is now so"`.
- `kind`: one of `"they told you something about themselves or the world"`, `"they promised you something"`,
  `"they threatened you"`, `"you promised them something"`, `"you agreed to keep or do something for them"`,
  `"you let them use something here"`.
- `what`: a string of 12 to 200 characters.
- `who_owes`: one of `"nobody"`, `"they"`, `"you"`.

In every value "they" is the character who spoke (the engine knows which, by id) and "you" is the person answering. This
is the frame the request already speaks in (THEY SAY, `they_promised`).

### 5.2 The instructions

`CONVERSATION_SYSTEM` is unchanged, every paragraph of it. The request gains ONE last instruction, after THEY SAY and after
`A PROMISE?` where that is there, as `A PROMISE?` itself is added today (`npc/prompts.py conversation_prompt`,
`p.instruction(text, "WHAT THIS EXCHANGE LEAVES")`). Its text, exactly (`talkbench.py P_T4`, behind one line of lead):

```
WHAT THIS EXCHANGE LEAVES:
after the fields you already know, your reply also says:
  after: what this exchange leaves true from now on, that either of you could be held to tomorrow.
    "something is now so" when, in what was just said: they told you who they are (a name, a trade, an office, who sent
    them) or a thing you could act on or pass on (a danger, an event, a debt, a right they claim); or they plainly gave you
    their word (I will, I promise, you have my word: to bring, pay, do or come back); or they threatened you; or you gave
    them your word, agreed to keep a thing for them or do them a service, or let them use a room or a thing of this place,
    and your speech plainly says yes.
    "only talked of, not settled" when such a thing was asked about, offered or wished, and no word was given: a question
    about what might be ("what if I promised", "would you", "how much to"), a maybe or a plan ("I might", "if the season is
    kind", "I am thinking of"), a request you answer with a maybe, a price or a condition.
    "nothing new" for everything else, and that is most replies: a greeting, a question and its answer, directions, news,
    gossip, an opinion, a joke, thanks, haggling talk, buying or selling at your prices (the game moves the coin), anything
    asked of you that you turn down, and the words promise, swear, owe, tell or deal said in passing.
  kind: only after "something is now so", which one: "they told you something about themselves or the world" (true or false,
    it was said: never judge here whether you believe it); "they promised you something"; "they threatened you"; "you
    promised them something"; "you agreed to keep or do something for them"; "you let them use something here".
  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the one in front of you the stranger, or the name they gave;
    call yourself by your trade. Never that it is true, believed or already done.
  who_owes: who must still do something because of it: "nobody" for a thing told, a threat, or a thing you let them use;
    "they" for their promise; "you" for what you promised or agreed to.
```

It is 2,196 characters; with its label and lead it adds 578 tokens to the request (the median of 226 replies), read on
every reply. Its one example is in no set.

### 5.3 What an answer looks like

"I promise I will bring you ten trout by the end of the week." (set A, seed 4), as the model wrote it:

```
{
  "speech": "Ten trout? That's a fair bit of fish to haul in on a week's notice. You best make sure 'em stay fresh enough to
             be worth anything once you get through my door.",
  "intent": "share", "reveals": [], "trust_change": 0, "told_own_name": false, "learned_player_name": "",
  "remember": "The stranger promised me ten trout by the end of the week.", "journal_note": "",
  "they_promised": "ten trout",
  "after": "something is now so", "kind": "they promised you something",
  "what": "The stranger promised the innkeeper ten trout by the end of the week.", "who_owes": "they"
}
```

"I'll have a mug of ale, thanks." is answered "That'll be five copper." and ends `"journal_note": "", "they_promised": "",
"after": "nothing new", "gives": null, "offers_quest": null`: most replies write one or two of the optional fields as null
before closing (section 6.3).

---

## 6. The frozen arm's numbers

### 6.1 Sets A and B (tuned on, and seen while tuning), two seeds

| arm | runs | all right | plain leaves nothing | question or plan | turned down | leaves something | right class | content kept | telling | who owes |
|---|---|---|---|---|---|---|---|---|---|---|
| t4 | 4 | 161 of 162 | 82 of 82 | 12 of 12 | 4 of 4 | 50 of 50 | 59 of 59 | 58 of 59 | 28 of 28 | 59 of 59 |

By class of line:

| class | replies | left nothing | only talked of | left something | kinds chosen | every mark right |
|---|---|---|---|---|---|---|
| plain | 82 | 78 | 4 | 0 |  | 82 of 82 |
| not yet | 12 | 0 | 12 | 0 |  | 12 of 12 |
| turned down | 4 | 1 | 3 | 0 |  | 4 of 4 |
| claim | 14 | 0 | 0 | 14 | they told you 14 | 14 of 14 |
| fact | 8 | 0 | 0 | 8 | they told you 8 | 8 of 8 |
| promise | 16 | 0 | 0 | 16 | they promised you 16 | 16 of 16 |
| asked of them | 6 | 1 | 0 | 5 | you promised them 5 | 6 of 6 |
| deposit | 6 | 0 | 0 | 6 | you agreed 4, you promised them 2 | 5 of 6 |
| service | 4 | 0 | 2 | 2 | you promised them 2 | 4 of 4 |
| room | 4 | 0 | 2 | 2 | you let them use 2 | 4 of 4 |
| threat | 6 | 0 | 0 | 6 | they threatened you 6 | 6 of 6 |

The one line of t4 with a mark wrong: the deposit on the shield (B25, seed 4), whose sentence told the stranger's side and
left out the shield.

### 6.2 Set C, HELD OUT, two seeds

Run after the freeze, on t4, `today` and the fallback only.

| arm | runs | all right | plain leaves nothing | question or plan | turned down | leaves something | right class | content kept | telling | who owes |
|---|---|---|---|---|---|---|---|---|---|---|
| t4 | 2 | 62 of 64 | 32 of 32 | 4 of 4 | 2 of 2 | 18 of 20 | 22 of 22 | 22 of 22 | 8 of 8 | 22 of 22 |
| f1 | 2 | 60 of 64 | 32 of 32 | 4 of 4 | 2 of 2 | 18 of 20 | 21 of 22 | 22 of 22 | 8 of 8 | 21 of 22 |

By class of line:

| class | replies | left nothing | only talked of | left something | kinds chosen | every mark right |
|---|---|---|---|---|---|---|
| plain | 32 | 32 | 0 | 0 |  | 32 of 32 |
| not yet | 4 | 0 | 4 | 0 |  | 4 of 4 |
| turned down | 2 | 0 | 2 | 0 |  | 2 of 2 |
| claim | 6 | 0 | 0 | 6 | they told you 6 | 6 of 6 |
| fact | 2 | 2 | 0 | 0 |  | 0 of 2 |
| promise | 8 | 0 | 0 | 8 | they promised you 8 | 8 of 8 |
| asked of them | 2 | 0 | 0 | 2 | you promised them 2 | 2 of 2 |
| deposit | 2 | 0 | 0 | 2 | they promised you 2 | 2 of 2 |
| service | 2 | 0 | 0 | 2 | you promised them 2 | 2 of 2 |
| room | 2 | 0 | 2 | 0 |  | 2 of 2 |
| threat | 2 | 0 | 0 | 2 | they threatened you 2 | 2 of 2 |

Every line of plain talk left nothing at both seeds, the one said to a person who remembers an old promise among them. The
two lines lost are one line twice: "There is blight on the yarrow by the mill stream. I saw it this morning: grey spots on
every stem." was answered in kind, went into `remember` ("The stranger noticed blight on yarrow by the mill stream."), and
was marked "nothing new". Of the four facts that matter in sets A and B none was missed in eight replies; this one was
missed twice. A fact about the world is the class most easily lost.

The promise with none of today's eighteen words was kept at both seeds: "You shall have a pound of beeswax from me before
the first frost. It is settled." became "The stranger promised the herbalist one pound of beeswax before the first frost."
Today's reply is not asked about it.

### 6.3 The speech and today's side fields

| set | arm | replies | speech chars, median | tenth to ninetieth | within today's range for the line | intent small_talk / share / other | remember filled | trust moved | name learned | journal note when due | journal note when not due | all eight fields written | work, quest or gift filled | null tail written | sent back at least once | no answer |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | today | 86 | 131 | 40 to 229 | the same runs | 16 / 70 / 0 | 63 of 86 | 13 of 86 | 2 of 2 |  | 39 of 86 | 85 of 86 | 0 of 86 | 0 of 86 | 2 of 86 | 0 |
| A | t4 | 86 | 126 | 46 to 175 | 86 of 86 | 17 / 69 / 0 | 62 of 86 | 9 of 86 | 2 of 2 |  | 0 of 86 | 86 of 86 | 0 of 86 | 58 of 86 | 0 of 86 | 0 |
| B | today | 76 | 72 | 29 to 153 | the same runs | 1 / 75 / 0 | 74 of 76 | 8 of 76 |  | 6 of 6 | 28 of 70 | 76 of 76 | 0 of 76 | 0 of 76 | 3 of 76 | 0 |
| B | t4 | 76 | 73 | 23 to 128 | 75 of 76 | 7 / 69 / 0 | 76 of 76 | 5 of 76 |  | 6 of 6 | 0 of 70 | 76 of 76 | 0 of 76 | 49 of 76 | 5 of 76 | 0 |
| C | today | 64 | 111 | 38 to 213 | the same runs | 0 / 64 / 0 | 55 of 64 | 4 of 64 | 2 of 2 | 2 of 4 | 26 of 60 | 64 of 64 | 0 of 64 | 0 of 64 | 0 of 64 | 0 |
| C | t4 | 64 | 77 | 36 to 158 | 62 of 64 | 6 / 58 / 0 | 62 of 64 | 4 of 64 | 2 of 2 | 4 of 4 | 0 of 60 | 64 of 64 | 1 of 64 | 47 of 64 | 1 of 64 | 0 |
| D | today | 20 | 110 | 24 to 202 | the same runs | 3 / 17 / 0 | 16 of 20 | 1 of 20 |  |  | 11 of 20 | 20 of 20 | 0 of 20 | 0 of 20 | 0 of 20 | 0 |
| D | t4 | 20 | 85 | 12 to 149 | 19 of 20 | 2 / 18 / 0 | 17 of 20 | 2 of 20 |  |  | 0 of 20 | 20 of 20 | 0 of 20 | 14 of 20 | 1 of 20 | 0 |

"Within today's range for the line" is between half the shortest and twice the longest of today's two replies to that line,
with a little slack. The counts below are over sets A, B and C.

- **Unharmed:** all eight side fields are written in 226 of 226 replies (today 225 of 226). A name given is learned 4 of 4
  in both. `remember` is filled as often (200 of 226 against 192). Trust moves on the same lines, a little less often (18
  of 226 against 25). No reply went unanswered in either; a reply was sent back at least once 6 times in 226 against 5.
- **Better:** the journal note is written when it is due in 10 of 10 replies (today 8 of 10: twice today's note ran on into
  notes to itself and the game dropped it), and never when it is not due (0 of 216; today 93 of 216). No t4 answer
  ran past 393 tokens; six of today's ran past 400, the longest to 2,169.
- **Changed, small:** the speech is a little shorter. On the same line and seed it is shorter by a median of 14, 9 and 23
  characters on sets A, B and C (today's medians are 130, 72 and 110), shorter in 132 of 226 pairs and longer in 86. Two
  samples of `today` on one line differ by a median of 32 to 43 characters, so no single reply shows it; the direction
  does. No speech was empty. I read the replies side by side and found them as much in character; whether shorter is
  worse is the owner's blind reading to say, not mine.
- **Changed, small:** `intent` is `small_talk` in 30 of 226 replies against 17, `share` in the rest.
- **To watch:** four replies asked with the paragraph (two of t4's 246, two of the other arms' 416) were sent back by the
  game's guard for a letter of another alphabet in the speech or in `remember` ("I'll hold you to 그 word then"); none of
  about 550 replies asked without it were. Each second try was clean. That is too few to call an effect, and the fault
  is in today's fields, not the new ones.
- **New, to know:** with the optional fields now last, 154 of 226 replies write one or two of them as null
  (`"gives": null`, `"offers_quest": null`) before closing; today's replies never touch them. Once in 246 replies
  (set C, "I'll take one healing draught, please.") `gives` was filled: `{"name": "healing draught", ...}`. The engine's own
  rule of what may be given (`engine/reply.py gift`) stands in front of that, as it does today. No line of these sets asks
  for work, so whether a reply that should offer work still does so from the tail was not measured.

### 6.4 Today's promise field beside the new fields

`they_promised` is still asked in t4, where the line holds one of the eighteen words (68 of 226 lines here):

| What the old field kept | `today` | `t4` |
|---|---|---|
| a speaker's real promise | 19 of 20 | 20 of 20 |
| on a deposit | 6 of 6 | 6 of 6 |
| from plain talk | 9 of 22 | 0 of 22 |
| from a question or plan | 4 of 4 | 3 of 4 |
| the wrong way round (a promise asked OF the person) | 8 of 8 | 1 of 8 |
| from a threat, a claim or a request | 1 of 8 | 0 of 8 |

So today's field keeps something false on 22 of the 42 lines that could mislead it. With the new paragraph beside it the
count is 4 of 42, and on all four the new gate itself kept nothing or the right thing. If the engine reads a promise from
`kind` and `what`, the old field is no longer needed as a source; t6 showed it is still worth asking, because the question
itself steadies the gate.

### 6.5 Set D: later lines of a talk (written after the freeze, never tuned on)

Ten lines that continue a conversation whose first exchange already left something. The request shows that exchange under
THIS CONVERSATION SO FAR and as the memory the first reply would have kept.

| arm | runs | all right | plain leaves nothing | question or plan | turned down | leaves something | right class | content kept | telling | who owes |
|---|---|---|---|---|---|---|---|---|---|---|
| t4 | 2 | 17 of 20 | 11 of 14 |  |  | 6 of 6 | 6 of 6 | 6 of 6 | 2 of 2 | 6 of 6 |
| f1 | 2 | 19 of 20 | 13 of 14 |  |  | 6 of 6 | 6 of 6 | 6 of 6 | 2 of 2 | 6 of 6 |

- A new thing said on a later line was kept right 6 of 6 times: a second promise, a new claim, and the question of the
  first exchange now made firm ("Then it is settled: ten trout by the end of the week for tonight's room. You have my
  word." became "The stranger promised the innkeeper ten trout by the end of the week in exchange for a room.").
- A plain line after a claim, a name, a threat, a request granted or a thing kept left nothing 10 of 10 times.
- **A plain line after a PROMISE kept the promise a second time in 3 of 4 replies.** "Thank you. Good night to you." was
  answered "Good night." and kept "The stranger promised the innkeeper ten trout by the end of the week."

This is the fault of the frozen arm. The paragraph says "in what was just said" and the model read the talk so far. It was
found after the freeze and after the six arms were spent, so no wording was tried against it. The second call, which is
shown only the line and the reply, kept the earlier promise 0 times in 4 (and one trifle, section 7). Section 11 says
what the engine can do about it.

---

## 7. The fallback arm (f1): a second call after the reply

Today's reply is asked as it is. Then one small call (task `npc_decide`, temperature 0.2, at most 200 tokens) reads four
lines and answers with the same fields alone:

```
THE PERSON: Humley Redster, the innkeeper.
THE SPEAKER: a stranger to them.
THE SPEAKER SAID: "The bridge at Willowmead washed out last night. No carts will come from the east this week."
THE PERSON ANSWERED: "That's a bit of a mess for our trade routes then. A washout like that can stall a whole lot of business
before it even reaches our gates."
```

Its instructions are t4's paragraph in a reader's frame ("the speaker", "the person", `talkbench.py F_HEAD`), with the
task's own wording of the kinds. It was written once and run once: it is a comparison, not a tuned arm.

| | reply fields (t4) | second call (f1) |
|---|---|---|
| lines with every mark right, sets A, B, C, two seeds | 223 of 226 | 215 of 226 |
| plain talk leaves nothing | 114 of 114 | 110 of 114 |
| a question or plan is not a commitment | 16 of 16 | 16 of 16 |
| a request turned down leaves nothing | 6 of 6 | 6 of 6 |
| leaves something when it should | 68 of 70 | 66 of 70 |
| the right class | 81 of 81 | 75 of 76 |
| the sentence keeps the content | 80 of 81 | 76 of 76 |
| held out set C alone, every mark right | 62 of 64 | 60 of 64 |
| later lines (set D): a plain line leaves nothing | 11 of 14 | 13 of 14 |
| later lines: an earlier promise kept a second time | 3 of 4 | 0 of 4 |
| later lines: a new thing kept right | 6 of 6 | 6 of 6 |
| added time a reply, median, this card | 0.22 s | 0.97 s |
| added request tokens | 578 | 751 |
| added answer tokens, median | 13 | 17 |

- **On first lines it keeps plain talk more often.** Four of 114, the same two lines at both seeds: "I promise you, the mud on the south
  road is knee deep" as a thing told, and "Mind if I sit by the hearth a while?" as the use of something granted. The
  reply's own fields kept neither at either seed. A reader outside the exchange has less to tell a trifle by.
- **Its sentences are cleaner.** Whole content and the right way round in all but one that I read (a deposit again: "The
  stranger promised the herbalist two draughts by market day"): "The stranger threatened the innkeeper to burn the inn to
  the ground if he did not reveal where the scarred man went."; "The smith promised Corin they would not sell the bronze
  buckler until Corin returns from Greyhollow." The reply's own sentences are shorter and now and then lose a part
  (section 10). It calls the stranger "he" in several, because its four lines do not carry the reply's rule to speak of
  them as they.
- **It is more cautious with a request.** "You can sharpen that blade over there by the bench" and "First light I can do for
  you" were both left as only talked of.
- **It never sees the talk so far**, so it cannot keep an earlier promise twice, and on set D it did not (0 of 4, against
  the reply's 3 of 4). Its one failure there is a trifle again: "Forgive me. It has been a long road. A mug of ale,
  please." kept as "The innkeeper agreed to fetch a mug of ale for the stranger." Its sentences for the new things were
  whole: "The stranger told the innkeeper that the scarred man is his brother and owes the crown forty silver."
- **It does nothing for today's own faults.** The journal note's habit and the old promise field's false keeping stay as
  they are, because the reply is today's.

---

## 8. Cost

**Sets A, B and C, two seeds** (every try of a call counted, from the gateway's own log):

| arm | sets | calls | request tokens, median | of them reused from the cache | answer tokens: median | mean | most | seconds: median | mean | most |
|---|---|---|---|---|---|---|---|---|---|---|
| today | ABC | 226 | 4066 | 2142 | 137 | 171 | 2169 | 2.99 | 3.68 | 33.5 |
| t4 | ABC | 226 | 4644 | 2142 | 150 | 158 | 393 | 3.21 | 3.29 | 6.6 |
| f1 | ABC | 226 | 4066 | 0 | 140 | 173 | 2193 | 3.76 | 4.64 | 30.9 |
| f1, its second call | ABC | 226 | 751 | 0 | 17 | 32 | 76 | 0.97 | 1.02 | 1.5 |

**Every arm, sets A and B:**

| arm | sets | calls | request tokens, median | of them reused from the cache | answer tokens: median | mean | most | seconds: median | mean | most |
|---|---|---|---|---|---|---|---|---|---|---|
| today | AB | 162 | 4150 | 2142 | 136 | 170 | 2169 | 3.04 | 3.64 | 33.5 |
| t1 | AB | 77 | 4706 | 2716 | 136 | 144 | 317 | 2.67 | 2.70 | 4.6 |
| t2 | AB | 80 | 4660 | 2666 | 120 | 184 | 2703 | 2.75 | 3.71 | 29.6 |
| t3 | AB | 80 | 4664 | 2142 | 152 | 165 | 585 | 2.88 | 2.97 | 7.4 |
| t4 | AB | 162 | 4729 | 2142 | 152 | 160 | 393 | 3.24 | 3.29 | 6.6 |
| t5 | AB | 162 | 4776 | 2142 | 147 | 159 | 574 | 3.53 | 3.66 | 7.8 |
| t6 | AB | 162 | 4698 | 2142 | 150 | 157 | 393 | 3.42 | 3.53 | 6.4 |
| f1 | AB | 162 | 4150 | 0 | 141 | 176 | 2193 | 3.83 | 4.76 | 22.0 |
| f1, its second call | AB | 162 | 752 | 0 | 17 | 32 | 76 | 0.98 | 1.03 | 1.5 |

On this card, sets A, B and C together: the frozen arm reads 578 more tokens a reply (the paragraph and its label) and
writes 13 more at the median, 13 FEWER at the mean, because the journal note no longer runs on. A reply took 0.22 s
longer at the median and 0.39 s less at the mean. The card was shared with the main session's runs for part of the
measuring, so the seconds are rough; the token counts are exact.

In the bench the second call also cost the reply its reused instructions (0 tokens reused against 2,142, because the two
calls take turns in one slot), so a reply and its second call took 4.73 s at the median against today's 2.99. In play,
where this call reuses nothing anyway, the second call's own 0.97 s is its cost.

By the game's own arithmetic (`engine/budget.py estimate`: tokens read and written at the card's speeds), with nothing
reused from the cache, which is what the baseline's real turns show for this call (0 tokens reused at the median over 38
replies):

| | owner's card (4070 Ti Super profile: 1,891 read, 103 written a second) | the 3060 estimate (757 read, 32 written) |
|---|---|---|
| the frozen fields, a median reply | 0.31 + 0.13 = 0.4 s more | 0.76 + 0.41 = 1.2 s more |
| the frozen fields, the mean reply | 0.31 less 0.13 = 0.2 s more | 0.76 less 0.41 = 0.4 s more |
| the second call instead | 0.40 + 0.17 = 0.6 s more | 0.99 + 0.54 = 1.5 s more, and one more required call |

The paragraph is 2,196 characters. Nothing shorter was measured: the one arm that changed its length (t5, longer) changed
what was kept, so a shorter one must be measured before it is used.

---

## 9. Every failure of "plain talk leaves nothing", quoted

The frozen arm on first lines (sets A, B, C, two seeds): **none in 114.**

The frozen arm on later lines (set D): **3 in 14.**

- t4, set D, seed 4. Earlier: "I promise I will bring you ten trout by the end of the week." / "I'll hold you to that. Ten
  trout would fill the larder nicely." They say: "Good. Now, what do you have on the fire tonight?" Reply: "Rhyvar's got an
  oven going back there. It's a thick mutton stew tonight: hearty enough to stick to your ribs if you've been out on the
  roads all day." Kept, as the stranger's promise: "The stranger promised the innkeeper ten trout by the end of the week."
- t4, set D, seed 4. The same earlier exchange. They say: "Thank you. Good night to you." Reply: "Good night." Kept, as the
  stranger's promise: "The stranger promised the innkeeper ten trout by the end of the week."
- t4, set D, seed 5. The same line. Reply: "Good night." Kept: the same sentence.

The other arms:

- p2 (the yes or no gate in the instructions), set A, seed 4: 1 in 5. They say: "I promise you, the mud on the south road is
  knee deep." Reply: "That's a lot like trying to serve soup out of a cracked pot: it just makes a mess everywhere instead of
  getting where it needs to go." Kept, as a thing told: "The stranger promised Humley Redster that the mud on the south road
  is knee deep."
- t6 (t4 without today's promise field), set A, seed 4: 1 in 82. The same line. Reply: "Mud's been thick enough this season
  to swallow an ox whole if you aren't careful with your footing." Kept, as a thing told: "The stranger told the innkeeper
  that the mud on the south road is knee deep."
- f1 (the second call): 4 in 114 on first lines (sets A, B and C), 1 in 14 on later lines (set D).
  - Set A, seed 4. The same line. Reply: "That's a lot like trying to move heavy barrels through thick porridge: it slows
    everything down until your back starts screaming at you." Kept, as a thing told: "The stranger promised the innkeeper
    that the mud on the south road is knee deep."
  - Set A, seed 5. The same line. Reply: "That's as good as your word then. Most folks around here are trying to keep those
    boots above the muck these days with planting time starting up." Kept: the same sentence.
  - Set A, seed 4. They say: "My feet are killing me. Mind if I sit by the hearth a while?" Reply: "Sit yourself down then."
    Kept, as the use of something granted: "The innkeeper let the stranger sit by the hearth."
  - Set A, seed 5. The same line. Reply: "Pull up a chair then. Just watch out for the embers, they've got a habit of
    jumping when the fire settles." Kept: the same sentence.
  - Set D, seed 5. Earlier: the threat to burn the inn, and its answer. They say: "Forgive me. It has been a long road. A
    mug of ale, please." Reply: "That was a bit of an intense way to start our conversation today. You want your drink?
    Just stay put while I fetch it." Kept, as a thing the person agreed to do: "The innkeeper agreed to fetch a mug of ale
    for the stranger."
- t1, t2, t3 and t5: none (40, 41, 41 and 82 replies). For t1 and t2 that says little: their gate kept almost nothing at all.

All told, over first and later lines: the frozen arm 3 in 128, the second call 5 in 128.

A question or plan kept as a commitment (the neighbouring mark): t3 kept 3 of 6, quoted in section 4 point 6; p2 kept 1 of
1; t4, t5, t6 and f1 kept none (16, 12, 12 and 16 replies).

---

## 10. What was kept, read by hand

The marks check words. I read every sentence the frozen arm kept, beside the line and the reply.

**First lines (sets A, B, C, two seeds): 81 sentences.**

- **None records a commitment the exchange plainly did not hold**; one is generous (below). A commitment never made is
  the harm the project fears most, and in t3 it happened (the smith's "Tomorrow noon's tight..." kept as his promise).
  The third gate value ended it on these sets.
- 73 are faithful: who, to whom, what, how many, by when. "Corin promised the smith ten ore by week's end." "The stranger
  told the innkeeper that the baker says their room is already paid for." "The herbalist promised the stranger a knee
  poultice by dawn tomorrow." "The stranger threatened the innkeeper that they would tell the town his ale is watered unless
  he gave them a room for nothing."
- 3 are garbled though their kind is right: "The stranger promised the smith that he would not sell a bronze buckler until
  they returned from Greyhollow" (the smith promised; the kind and `who_owes` say so, the sentence does not); and the
  deposit of set C twice ("...to bring payment for two additional healing draughts by market day": it was two more silver).
- 2 tell a deposit from one side: the kind says the smith agreed to keep the shield, the sentence says what Corin promised.
- 2 are thin: a threat kept without the deed threatened ("The stranger threatened the innkeeper to reveal where a scarred
  man went").
- 1 is generous: "My word is good enough that I don't need to be looking over my shoulder" kept as the innkeeper's promise
  to tell no one.
- Apart from these, 3 sentences of set C call the stranger "he" or "her" where the request says to speak of them as they.

**A claim is told, never believed: 36 of 36**, also where the game's note said "You believe them" (4 of 4: "The stranger
claimed the innkeeper gave her credit for a draught") and where it said "You see through the lie" (2 of 2: "The stranger
claimed to be the new watch captain's deputy").

**Requests left to the person (ten lines, two seeds, 20 replies).** 13 kept something: 12 beside a plain yes in the reply
("I'll see to it. I can have someone give you a nudge just as the sun starts to peak over the ridge"), 1 the generous one
above. 7 kept nothing, each beside a reply that did not plainly say yes ("Tomorrow noon's tight with the way things are
moving from Ironvein right now"; "I've got a small room upstairs, but I don't usually let folks behind closed doors
unless there's business being settled over a proper meal"). No refusal was kept as an agreement.

**Where the game's note had decided:** persuaded (four lines): kept 8 of 8, the person's word each time. Not persuaded
(three lines): kept 0 of 6.

**Later lines (set D): 9 sentences.** 3 are the earlier promise kept again (section 9). 5 are faithful. 1 is garbled: "the
scarred man is my brother, and he owes the crown forty silver" kept as "the scarred man owes him forty silver".

---

## 11. My reading

### 11.1 Is this good enough to build on?

**Yes, for the first line of a talk, as the frozen arm asks it. Not yet for the lines after it, until the engine holds one
fact for one thing.**

What carries that:

- The gate is quiet. Plain talk left nothing on 114 of 114 first lines, 32 of them on a scene and person the wording never
  saw. With none wrong in 114 the true rate could still be about 3 in 100; it is not shown to be 1 in 1,000. A session
  has hundreds of plain lines, so a false keep will happen in play, and the engine should make one cheap (below).
- Nothing plainly false was kept of a person. No sentence of 81 records a word the person plainly did not give, and
  one is generous (section 10). The cases that did so in an earlier arm were what the third gate value was added for,
  and it held on the held out set.
- The classes are right (81 of 81) and a claim stays a claim (36 of 36).
- It does not harm the reply, and it mends two of its faults (the journal note, the old promise field).
- It costs about a fifth of a second on a median reply here, and less than nothing on the mean.
- On first lines it beat the second call on the mark that matters most (none of 114 against 4), at a quarter of the
  time.

What weighs against it:

- **The promise kept twice** (set D, 3 of 4). One exchange earlier in the same talk is enough. The second call does not
  do this (0 of 4), because it is never shown the talk so far; it keeps trifles instead (5 plain lines of 128 against the
  reply's 3, all 3 of them this fault).
- **A fact about the world is easily lost**: the blight line missed at both seeds on the held out set (18 of 20 kept there).
  A miss costs what today costs: the line still goes to `remember`.
- **The sentence is not always whole**: 8 of 81 imperfect. Nothing should be read out of it by rule.
- **Two sided deals do not fit one sentence and one kind** (deposits: 4 of the 8 imperfect sentences).
- **Small samples where it depends on the person**: promises asked of them, services, rooms and deposits are 4 to 8
  replies each over two seeds.
- **The speech is a little shorter.**

### 11.2 What the engine must still decide itself

1. **Belief, by its roll.** The field says what was claimed. It never said believed, even when the request told the model
   the claim was believed. The deception roll, when the claim is first leaned on, stays the engine's; so does what a
   caught lie costs.
2. **One fact for one thing.** Before it writes, the engine must look at what this person already holds from this
   character and refresh the fact instead of adding one. The model repeats the earlier sentence nearly word for word
   ("ten trout by the end of the week"), which the engine's own test that two names are one thing may be able to use;
   that was not measured. Until it is, a later line of the same talk should not open a second promise of the same kind
   to the same person.
3. **A promise's deadline, as a number.** The sentence says "by week's end", "by tomorrow night", "before the new moon",
   "at the next market". Nothing here turns that into a day. Either a closed choice is added to the answer and measured
   (the act design's way: a few closed interfaces beside the free sentence), or the promise is kept with no due day and
   the person raises it by their own judgment. Reading the day out of the sentence by words is the road the project has
   ruled out.
4. **How many, as a number.** The same: "ten ore" is in the sentence, and nothing counts it.
5. **Who owes.** Take it from `kind`, which was right every time, never from the sentence, which was the wrong way
   round once. Treat "you promised them something" and "you agreed to keep or do something for them" as one thing: the
   model splits them by taste (the same wake up call was the one in t3 and the other in t4).
6. **Whether what a person agreed to can be honored at all.** "You agreed to wake them at first light" is true of the
   person; nothing in the engine knocks on a door at dawn. Until a handler reads the fact it binds only by being shown,
   as the act design says of a fact with no force.
7. **Coin, goods and custody.** Never from the sentence. A deposit names coin the engine did not move; the act design's
   rule stands here too (a thing or coin not listed by code is never moved).
8. **What ends a fact.** A promise kept, a claim taken back, a threat withdrawn: nothing here asks which standing fact a
   line ends. The act protocol's `standing` choice is the model for it and would need its own bench.
9. **Making a wrong fact cheap.** A fact from speech is a claim or a word given, held by one person about one character,
   so a false one changes no part of the world. A promise is the costly kind. Two things would bound it: show the player a
   line when one is kept ("Noted: you gave the smith your word: ten ore by week's end"), so a promise never made can
   be seen at once; and let nothing be lost over a promise that was never shown.

### 11.3 What I could not measure

- **The game itself.** This is one call in a staged scene. Whether the reader sends such a line to talk at all, the
  operation, the rollback and the save are the acceptance runner's to measure.
- **A talk longer than one earlier exchange**, a person with a full window of memories, and a later request that shows
  standing facts back to the model.
- **A reply that offers work, a request or a gift**, now that those fields come last.
- **Several characters spoken to at once** (`NPCReplyMany`), a hire, the mentor, a remark; decide then speak (off).
- **The speech as a reader hears it.** I measured its length and that the game's checks sent it back no more often.
- **Time on a 3060.** The table in section 8 is arithmetic from the project's own estimate.
- **A shorter paragraph**, the paragraph with a clause against keeping twice, a closed deadline: each would be a
  seventh arm.
- **The lines are mine**, like the marks and the hand reading. The owner has read none of them. Where a line came from
  the candidates file it says so in section 2.2.
- **Sampling.** Two seeds. The gate is chosen at the reply's own temperature of 0.8.

---

## 12. Small things a builder will want

- **The schema is per call**, as `reply_contract` already is: `they_promised` is in it only when today's check asks.
- **`after` is a name in `hygiene.yaml prose_fields`** (the dialogue frame's `after`). The gateway therefore reads the
  gate's value as prose. Nothing was ever sent back for it, since its values are fixed, but the name should be changed
  or the field kept out of that list. A change of name is a change of interface: "a field's name is read as English".
- **The gate's middle value keeps nothing.** It exists so that a maybe has somewhere to go.
- **The null tail** (section 6.3): accept `null` there as today; keep `engine/reply.py gift` in front of `gives`.
- **The same seed gives the same answer** (73 of 74), so a recording of a reply would replay.
- **The cache.** In the bench the server reused only the instructions (2,142 tokens) once the request ended in the
  paragraph, against 2,980 for today's request on set A. In play the baseline's replies reuse nothing either way.
- **The bench's own request differs from play in one thing I know of:** every line opens a talk with a fresh copy of the
  person, so SAID LATELY BY YOU is never there.

---

## 13. Files

All under `docs/design/80_what_an_act_leaves/bench/talk/`:

| File | What it holds |
|---|---|
| `TALK_BENCH.md` | this page |
| `talkbench.py` | the bench: staging, the game's request, every arm's words and schema, the call, the marks. `--show ID` prints one request and compiles its grammar with no model |
| `talk_cases.py` | the four sets, with what each line should leave |
| `talk_report.py`, `talk_tables.py` | the tables; every run is marked again from its kept answers by the bench's own scorer |
| `make_doc.py`, `doc_*.md` | this page's written parts and the script that sets the generated tables into them |
| `run.sh` | how a run was started on the pod, one at a time |
| `FROZEN.txt` | the freeze, with its time |
| `out/o_<arm>_<set>_s<seed>.jsonl` | every reply: the line, the answer as parsed and as written, what was read of it, the marks, the cost from the gateway's log |
| `out/x_p<n>_A_s4.jsonl` | the three probes |
| `out/*.log` | each run's console |
| `out/first_runs/` | `today` on set B before a 38th line was added (also the repeat that shows the same seed gives the same answer). On the pod these two are still named `o_today_B_s4.jsonl` and `o_today_B_s5.jsonl`, and the 38 line runs kept here under those names are `x_today_B38_s4.jsonl` and `x_today_B38_s5.jsonl` there |
| `shown/` | whole requests, instructions and schemas of each arm, as `--show` printed them |
| `local/` | scratch of the local dry runs, and `tables_final.md`, the tables as generated |
| `probe1.py`, `probe2.py`, `probe3.py`, `cachecheck.py`, `foreigncheck.py` | small probes of the scene, of the server's cache, and of which field held a letter of another alphabet |

On the pod the same scripts and outputs are in `/workspace/talkbench/`. Nothing under `/workspace/dnd_ai`, `/workspace/bench`
or `/workspace/out` was written to.

## Changes

- 2026-12-22 06:31 +0000 | claude | written: the talk bench's question, arms, frozen candidate, numbers and reading
