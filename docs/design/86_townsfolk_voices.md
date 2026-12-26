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

In scope: one townsperson answering one character's words (`converse`, npc/life.py:505). Out of scope, and unchanged: companions,
Maren, banter, remarks (`npc_remark`), partings, two or more speakers at once (`converse_many`), witness and keeper replies
(`page_review`), and purchases under review (`seller_publication`).

## 2. The rules the owner changed

| Ruling today | Where | Change, for townspeople's replies only |
|---|---|---|
| An accent is in every line a speaker says | GOALS.md f410 row, line 66, the approach review row | no accent or habit of speech is ordered in the passage |
| Sampling stays as it is (speech: repeat penalty 1.12 over 192) | GOALS.md, review Q37 | the new task runs with no repeat penalty; `npc_conversation` keeps its own |
| What a person does with a line is not chosen by a second model call | GOALS.md, doc 28 A6 row | today's call still decides, and reads the line's kind in the same answer; a second call writes the words. An ordinary reply goes from one call to two |

## 3. How: the reply is decided as today, then its words are written

The trial wrote the words first and had no prices, gifts or trust. The game needs those, so today's call stays and still decides them.
Its `speech` becomes a draft. A second call writes the passage, and the draft stands whenever the passage is not good enough.

```
on_talk (scenes/world.py:5887):                            # it alone holds the facts apart, before talk_request joins them
    groups = {own: the person's own life; place: truth view and picked lore; helpers: trades in WHAT THIS TOWN HAS}
    # never in a group: asks/secret lines, a hidden motive, a lie's truth. The words after [THE GAME HAS DECIDED] go to MUST SAY.
    converse(..., voice=groups if in_scope else None)
    in_scope = switch on, one speaker, not answer_only, not private, no page_review, no seller_publication

converse(...):                                             # npc/life.py:505
    contract = NPCReplyHeard if voice else today's         # a subclass with heard_as (required): with the switch off, no request changes
    reply = draft("")
    if voice and (passage := voiced(npc, reply, voice)):
        reply.passage = passage.text                       # declared on NPCReply as SkipJsonSchema, "" by default
        reply.speech  = passage.words                      # the quoted parts, joined
    ... everything below unchanged

voiced(npc, reply, groups):
    know, must = groups[KINDS[reply.heard_as].uses], musts(reply)
    shape, samples = streams.keyed("voice_shape", npc.id, ...)     # the same on a rerun, or it is a Drift
    passage = generate("npc_voice", system, request, NPCVoice)     # plain text; one system and one user message
    judged  = asked.compute("verdicts", lambda: verdicts.found(passage))    # the embedding model's answer, kept across reruns
    cut the judged sentences; then check musts, kit-free speech checks, and the narrator's checks on the action
    a fault: ask once more with the reason. Still a fault, or no time: None, and the draft is shown as today

musts(reply): each checked in the QUOTED words, by the function that reads it later
    price said -> the same figures; offers_work -> spoken_offer accepts it; reveals -> carries(); told_own_name -> says_name();
    leave -> has_parting(); refuse/lie/withhold -> what the draft kept back is not in KNOW at all
    gives -> the thing named, and handed over in the action
    any place, person or fact not in KNOW, the draft or the scene -> a fault
```

**The samples** go as real earlier turns: `generate` (llm/gateway.py:184) gains `turns`, a list of (what was asked, the passage), sent
between the system message and the request; without it nothing changes. Settled by a run on 2026-12-25 (100 replies each, one seed):
written into the one user message instead, the label "PASSAGE:" came back in the text, objects of the samples turned up in other
people's hands, the funny one shouted nonsense, and 1.78 tries were needed against 1.39.

**What the note keeps.** The contract is built from `contracts.reply_contract(promised, noted)` and only gains `heard_as`: a place for
`journal_note` exists only when a note is due (f986, f1029), or the runaway notes return.

Why this way:
- Every rule that reads `reply.speech` keeps working: `carries` (a fact is learned only when said), `spoken_offer` and
  `promises_pay` (work), `remember_spoken_price`, `voices.heard`, `hear_names`, `has_parting`.
- A failure costs style, never a turn.
- When a passage is shown the narrator's frame (`dialogue_frame`) is not asked, so a reply that had one makes as many calls as today.
- **The cost:** every other reply gains a call. In the trial the passage took about 1.4 seconds on this PC (4070 Ti Super). Slower cards wait longer; not measured.

## 4. What has to change, by place

| Place | Change |
|---|---|
| llm/contracts.py `NPCReply` | `NPCReplyHeard` (a subclass, `heard_as`); `passage` on `NPCReply`, never in the schema; the one-field contract `NPCVoice` with `PLAIN` |
| npc/voiced.py (new) | the request, the musts, the pick of facts, the shape; pure except for its call and the kept check |
| engine/verdicts.py (new) | the check for judging sentences: the shape rule, the two banks, the cut; uses llm/embed.py |
| data/rules/voiced.yaml (new) | the kinds, what each is for, its fact group, the shapes, the samples, the banks, the switch |
| data/rules/prose.yaml | `npc_voice` may be plain and is; its shape rule must allow a passage of quoted words only, which today's refuses |
| data/rules/budget.yaml | `npc_voice` under `asked_outside` (f470: asked before the transaction), optional, dropped when time is short |
| data/rules/sampling.yaml, audit_log.yaml | its row: temperature 0.8, no repeat penalty; its name in the log |
| scenes/world.py `on_talk`, `show_speech` | a passage is shown as one block; `_framed_here`, `_back` and the frame's reasons kept up as `narrate_dialogue` does; `unnamed` on the text (a person not yet introduced is not named); `shown["speech"]` kept for the worn-word watch; `#dialogue` off shows the words alone |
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
- Q4. The time on a 3060 is not known.
- Q5. The trial never saw prices, offers or gifts. Section 3's musts are untested.
