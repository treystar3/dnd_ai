# The talk path, mapped for the slice "what a talk leaves" (not built)

Read from the tree at f1015 (branch `claude/trusting-albattani-ihr2uf`). Every line number is of that tree. This is the
material a brief for the slice needs; the bench of its interface is `bench/talk/TALK_BENCH.md` (frozen arm t4).

## Read first: three things that shape the slice

- **An owner's decision stands in the way** (GOALS.md, 2026-11-03): "A promise made in words is remembered as a claim by the
  one it was made to; the engine judges only the obligations it makes." A standing fact is "a sentence that is true"
  (`engine/lasting.py`). A promise kept as a fact must be squared with that decision by the owner before it is built.
- A bare fact that is not secret ages out after `fade_days` (60) and is the first to go at the cap (`lasting.py` fade and
  `_cap`). A promise kept as a fact would lapse by age unless its kind is spared, as a fact that holds a thing is.
- `npc/life.py apply_answer` has no world scene in hand, so it cannot call `lasting.leave`; the write belongs in
  `scenes/world.py on_talk`, where `journal_note`, the offers and `gives` are applied today.

## 1. The reply's contract

- `llm/contracts.py class NPCReply` (about line 1246). Required: `speech`, `intent`. Declared order: speech, gesture, intent,
  reveals, trust_change, told_own_name, learned_player_name, remember, gives, offers_work, offers_quest, journal_note,
  they_promised (hidden from the schema unless asked).
- `NPCReplyPromised(NPCReply)` (about 2540) shows `they_promised`; `reply_contract(promised, noted)` (about 2549) picks the
  class and can hide `journal_note`. The schema sent is the class's JSON schema (`llm/backend.py`), properties in declaration
  order; a field added by `create_model` comes last. The grammar converter writes required properties before optional ones:
  a new required field would be written right after `speech` and `intent` unless the fields before it are required too
  (the bench made today's eight always-written fields required, in today's order, for exactly this reason).
- The promise test of today: `engine/brief.py promised(*lines)`, 18 phrases in `data/rules/brief.yaml`; used in
  `npc/life.py reply_request` (about 452 to 482).
- Other routes: `data/rules/reply.yaml decide_then_speak: false`, `note_when_due: false`. With the first on the path is
  `NPCDecision` plus `NPCSpeech`, and `NPCReply` is not asked.
- The startup list of contracts: `engine/data_check.py` (about 484).
- `data/rules/hygiene.yaml prose_fields` lists `after` (the dialogue frame's field). A string in a field so named, at any
  depth, is checked as text the player reads. The gate of arm t4 is named `after`: rename it or it is read as prose.

## 2. The request

- `npc/prompts.py conversation_prompt(..., promised=False, ..., stands="")` (about 308) ends with `p.fact(stands)`,
  `p.fact('THEY SAY: ...')` and, when asked, `p.instruction(PROMISE_ASK, "A PROMISE?")`. One more last instruction goes
  after it. A remark returns before it. The decide path's twin is in `decide_request`.
- **A fact standing on the person is already shown to them** when they speak: `scenes/world.py` passes
  `stands=lasting.told_person(self, npc, who)` (`engine/lasting.py told_person`): facts on them ("you"), on others present
  and on the place; a secret only if they saw it made. The narrator and the reader get `lasting.told(ws, viewer, to)`.

## 3. The call and its transaction

- `scenes/world.py on_talk` to `talk_request` to `converse` (`npc/life.py`), task `npc_conversation`. It runs inside
  `action:talk`, with the model call outside the transaction by the asked-outside rule (`data/rules/budget.yaml
  asked_outside`; `llm/gateway.py`, `engine/asked.py`): the operation is rolled back, the model asked, the body rerun. So
  `tools/sim/prepared_470_test.py RECORDED` does not list it, and nothing here adds to that list.
- Applied inside the operation by `life.py apply_answer(npc, store, ans, who, words, intent, told_own_name, speech, said,
  face=)`: `trust_change`, `learned_player_name` (only if in the words said), `they_promised` (a memory row of kind
  `promise_heard`, importance 2), `remember` (kind `told`). In `on_talk`, also inside: `journal_note`, the offers, `gives`.
- After `converse` the reply can still be voided (`raise _Void()` in `on_talk`).
- Paths that clear reply fields and that a new field must pass through: `scenes/witness_publication.py`,
  `scenes/typed_market.py`, `scenes/custody_return.py`; a second caller of `NPCReply` and `apply_answer` is
  `scenes/contract_dialogue.py`.

## 4. Promises today

- A townsperson: one memory row "{them} promised me: ..." (`promise_heard`), in `memory.CLAIMS`, capped at 8, shown back
  to that person as "their word". No table, no due day, no debt, no journal entry. Only the cap drops it.
- A hire: the player's promise is a memory of the hire (`scenes/party_actions.py`); the hire's own are the obligation
  family "commitment" (`data/rules/obligations.yaml`, `engine/canon.py keep_commitments`, cap 6, no due day).
- A person's spoken promise to pay becomes a work offer (`engine/wages.py promises_pay`).
- A claim: a roll before the reply only (`scenes/check_actions.py social_outcome`); a caught lie costs trust. No believed
  claim is stored.

## 5. Several people, several players

- `NPCReplyMany` is several characters speaking to one person; `converse_many` is not called by the game today.
  Several listeners: `on_talk` once per listener. The id used is `self.acting`; `self.player` still appears at three
  places in `on_talk`.
- A remark (`NPCRemark`), a hire's talk (`CompanionReply`, applied inline) and the mentor's (`MentorReply`) are three
  other contracts and apply paths.

## 6. Writing a fact on a person

- `lasting.leave(ws, actor_id, *, on, at, what, things=(), coin=0, shuts=False, secret=False, called="", rough=False,
  source=None)`. For a person `on="npc:<id>"`, who must be present. Needs the actor's bound operation. It declares a
  `changed` row whose sentence reaches the narrator, and runs the caps (6 on a person).
- No function finds the facts one character left on one person; the store can
  (`store.find_entities(kind="fact", state="standing", owner=who, place="npc:<id>")`).
- No "same thing" test exists for two sentences of facts. For names there is `engine/objects.py same_thing`; for
  memory sentences `engine/party.py _same_memory` (an embedding, else word overlap of 0.6).

## 7. The stub and tests to copy

- `simlib.py` answers by schema title: `a_NPCReply` gives `speech`, `intent` and `stub.reply_extra`. A new required field
  needs its empty value there.
- Patterns: `tools/sim/promise_493_test.py`, `tools/sim/unsaid_825_test.py`, `tools/sim/leaves_told_1004_test.py`.

## Changes

2026-12-22 10:20 +0000 | claude (cloud session) | written from a read-only survey of the tree at f1015, for the next slice's brief
