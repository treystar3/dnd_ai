# 86. The townspeople's voices, in the game (f1032 on)

**State: approved by the owner on 2026-12-25, 18:57 PT ("Yes I approve"),** in answer to: "Do you approve changing the three rules for
townspeople (no written accents, the word repetition setting off, and a second model step at about a second and a half per reply),
building the new voices and fuller arrivals into the game switched on, and merging and pushing that to main once the tests pass?"
Numbers: f1032 the verdict check, f1033 the voices, f1034 how a passage is shown, f1035 the arrivals.

What the owner read was a trial outside the game (`meravia-evidence/2026-12-25_voice_trial/README.md`, script `voice_trial11.py`), so it
is built first. Lines cited are main at 47cada31.

## 1. What the player gets

Today a townsperson's reply is the words, a separate gesture in brackets, and now and then a frame by the narrator. After this, it is
one short passage in which words and movement answer what was said:

> "Oh." Sela pulls out a stool and moves a jar of mint to make space for you. "What was she like?"

Since f1051 it is drawn in the speech card, as Maren's lines are (the owner, 2026-12-26: "I like the visuals of how marens is done
let's use that for everyone"): the name, the words in amber, what is done in brackets, in the order written. The passage itself, its
record and the requests are unchanged.

In scope: one townsperson answering one character's words (`converse`, npc/life.py:505). Out of scope, and unchanged: companions,
Maren, banter, remarks (`npc_remark`), partings, two or more speakers at once (`converse_many`), witness and keeper replies
(`page_review`, out since f1150), and purchases under review (`seller_publication`).

## 2. The rules the owner changed

| Ruling today | Where | Change, for townspeople's replies only |
|---|---|---|
| An accent is in every line a speaker says | GOALS.md f410 row, line 66, the approach review row | no accent or habit of speech is ordered in the passage |
| Sampling stays as it is (speech: repeat penalty 1.12 over 192) | GOALS.md, review Q37 | the new task runs with no repeat penalty; `npc_conversation` keeps its own |
| What a person does with a line is not chosen by a second model call | GOALS.md, doc 28 A6 row | today's call still decides, and reads the line's kind in the same answer; a second call writes the words. An ordinary reply goes from one call to two |

## 3. How: the words are decided once, then the movement is written around them

Third form of this section (2026-12-25). The first two let the second call reword a decided reply and checked what came back against
lists of names, ways, figures and reversals. Two reviews each found new ways through ("You may pass." shown as "You may not pass."). So
the words are no longer reworded where they tell or decide anything.

```
on_talk: in_scope = switch on, one speaker, a townsperson (not authored, not a companion), not answer_only, private, combat,
                    a prisoner, a page review or a seller's page

first call (npc_conversation), in scope:
    no accent, habit or word lists of the speech kit; `heard_as` (what kind of line it was) and `need` are read first
    `speech` is asked for plainly, by the kind of line: V.kinds[heard_as].speech   # "answer with the true thing, then one small
                                                                                   #  thing more about that same thing"
    everything it decides (intent, reveals, offers, gifts, trust, note) as today, checked as today

words(reply):
    decided  = an intent of V.decides (withhold, lie, bargain, help, refuse, threaten, leave), a check, a secret, a clue, an offer,
               a gift, a request, a fact revealed, a name told
    free     = heard_as is one of V.free (greeting, loss, quarrel, trouble, good_news, danger, kindness, leaving)
               and not decided and tells_nothing(reply.speech)
    otherwise KEPT

tells_nothing(speech): every sentence is a greeting, a plain word, a seat or drink offered, or a question that opens in one of the
               ways of V.plain.open and puts nothing to the listener they could accept, act on or go to; no name, figure or ware

second call (npc_voice), samples as earlier turns:
    KEPT: "They say exactly: ..." -> the quoted words must be those words, in order, nothing more; it writes the movement
    FREE: it writes words and movement; the draft is not sent. Judging sentences are cut (engine/verdicts.py)
    both: a thing that passes between them and "you" must be on V.on_the_spot (a stool, water, a light), or be the gift
    both: a way or a figure shown by hand must be in the words (V.shown); what they do is dealt by the kind of line (V.moved_by)
    FREE only: nothing they sell, no work, nothing "yours" or free of charge is spoken of
    a miss: asked once more with the reason; then the draft is shown as today
the passage names the speaker when its movement opens with a bare He or She of their gender (f1034)
```

**The samples** go as real earlier turns: `generate` (llm/gateway.py:184) gains `turns`, a list of (what was asked, the passage), sent
between the system message and the request; without it nothing changes. Settled by a run on 2026-12-25 (100 replies each, one seed):
written into the one user message instead, the label "PASSAGE:" came back in the text, objects of the samples turned up in other
people's hands, the funny one shouted nonsense, and 1.78 tries were needed against 1.39.

**What the note keeps.** The contract is built from `contracts.reply_contract(promised, noted)` and only gains `heard_as`: a place for
`journal_note` exists only when a note is due (f986, f1029), or the runaway notes return.

Why this way:
- A fact, a price, a way, a refusal or a lie is written once, by the call that holds every fact and is checked today. Nothing after it
  can change it, so no list of words has to catch a change.
- The trial's gain was mostly in three things: no accent, an answer fitted to the kind of line, movement. The first two now shape the
  first call, the third is the second call's. Where people confide something, the trial's own way of writing stands whole.
- A failure costs style, never a turn. When a passage is shown the narrator's frame is not asked.
- **The cost**, played on this PC (4070 Ti Super) on 2026-12-25, one game of the same 17 lines on and off: the second call takes 1.55
  seconds (median of 15). The wait for a reply grew by more, from 4.0 to 6.5 seconds in the median and from 5.1 to 6.9 on average (13 spoken replies), since the first call's prompt is
  longer (some 600 tokens) and the two calls share one slot, so neither finds its prompt kept (0 tokens against 2,142 in half of the
  replies without voices). A third slot, or a prompt kept beside the reader's, would win back part of it: not built.
- The repeat penalty is off by `repeat_last_n: 0` (REPEAT_ADD made a plain 1.0 into 1.1). Without it the model opened an empty
  thought at 7 of 19 second askings played again, and wrote nothing or ran on for 12 s: a plain answer may hold no "<" (prose.yaml
  `grammar`), and all 19 then answered. A movement made in one of their last four passages costs a second asking (`style.within`):
  a smith had folded his arms in most of his replies. That and the stock words
  sent 8 of 43 replies back in the last three games; a second asking takes about as long as the first.
- On the RTX 3060 it is not measured. Reading and writing there are slower, so the wait grows by more than 2.5 seconds.

## 4. What has to change, by place

| Place | Change |
|---|---|
| llm/contracts.py `NPCReply` | `NPCReplyHeard` (a subclass, `heard_as`); `passage` on `NPCReply`, never in the schema; the one-field contract `NPCVoice` with `PLAIN` |
| npc/voiced.py (new) | whether a reply's words are kept or free, the request, the shape, the second asking; kept words are put back letter for letter as the reply had them, free words are held to what they may be (`telling`); f1034's naming. Writes nothing |
| npc/passing.py (new) | what an action puts with the player or takes from them, held to the table's list of things used on the spot, or the gift that was settled |
| engine/verdicts.py (new) | the check for judging sentences: the shape rule, the two banks, the cut; uses llm/embed.py |
| data/rules/voiced.yaml (new) | the switch; the kinds, what the first call's words are to do for each and what a free passage is for; `plain`, what free words may be; `passing`, what may pass; the shapes, the samples, the stock words |
| data/rules/verdicts.yaml (new) | the judging sentences: the patterns, the word lists, the two banks |
| npc/prompts.py `plainly` | the first call's system prompt in scope: no way of talking, no length, and none of the shared lines that say against the words asked for by kind |
| npc/life.py `converse`, `reply_request` | the passage asked for once the reply is decided; no kit of habits told or checked |
| scenes/markup.py `told_deed` | a typed deed goes to them as what the player does; in doubt it is speech |
| data/rules/prose.yaml | `npc_voice` may be plain and is; its shape rule must allow a passage of quoted words only, which today's refuses |
| data/rules/budget.yaml | `npc_voice` under `asked_outside` (f470: asked before the transaction), optional, dropped when time is short |
| data/rules/sampling.yaml, audit_log.yaml | its row: temperature 0.8, no repeat penalty; its name in the log |
| scenes/world.py `on_talk`, `voice_for`, `voice_decided`, `voice_gift`, `show_passage` | what is handed over, and whether the game decided the reply; a gift already held is not handed over again; a passage is shown as one block; `_framed_here`, `_back` and the frame's reasons kept up as `narrate_dialogue` does; `unnamed` on the text (a person not yet introduced is not named); `shown["speech"]` kept for the worn-word watch; `#dialogue` off shows the words alone |
| ui/console.py and seven registers of shown items (BLIND_READ.md, D) | a new output `passage`, kind `speech`, stored with `text` so an old reader still shows it |
| data/rules/hygiene.yaml | the passage's field under `prose_fields`; the narrator's checks (first person, a creature not here, coin that never moved) on its action |
| engine/owned.py | the banks' vectors declared (owned_state_633) |
| engine/data_check.py | the new table is checked at startup, and opened there once (data_check_once_776); the task's rows (budget, audit_log) |
| from f964 | the arrival half only. Its two commits mix both halves, so it is taken over by hand, not by a cherry-pick |

## 5. Order

1. The verdict check and its data, with tests, used by nothing.
2. `heard_as`, the task, the request and the musts, switched off.
3. Showing a passage on the console, the page and the phone; saves and replays.
4. f964's arrivals brought onto the new main.
5. Live conversations in the game, on and off, with the same lines: a buyer, a job, a clue, a gift, a secret kept back, a loss, an insult, leaving in anger. (A plain goodbye
   never reaches `converse`: `farewell_intercept` answers it, unchanged.)
6. The switch on, goldens and fight fixtures stamped for the data change, reviewer, full suite on the merged tree, merge.

## 6. What must hold before it is switched on

- In the live runs: every price, job, clue and gift the draft settled is said in the passage or the draft was shown.
- No fact is told that the person did not hold.
- The wait for a reply, measured on and off, on this PC, and worked out for the RTX 3060.
- The owner's faults in the trial looked for by name: hands always on a work thing, an action that does not fit, reciting facts.

## 7. Not settled

- Q1. The sample exchanges are lines written in advance; the owner reads new ones first. They have read the outputs, not the samples.
- Q2. A few are funny: which residents, and is it a trait drawn when they are made?
- Q3. How often the second call is dropped for time on a slower card (budget.yaml reserve).
- Q4. The time on a 3060 is not known. Win back part of the wait with a slot of its own for the second call?
- Q5. The trial never saw prices, offers or gifts. In the game's live runs of 2026-12-25 (round 3, 35 passages) prices, ways and facts came through exactly, since they are
  kept words. No gift, offer of work, request or opened secret has come up in a live run yet: only the tests hold those.
