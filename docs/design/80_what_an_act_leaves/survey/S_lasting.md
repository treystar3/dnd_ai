# Lasting facts and memory: how the world remembers a deed

Reader: `lasting`. Checkout: `/home/user/dnd_ai`, HEAD `51223b4` (main lineage). Read-only in the repository: nothing there was
edited, created or deleted, and the suite was not run.

**How claims are marked.** `[code]` read at the line given. `[data]` read in a YAML file (switches are quoted from data, never
from a doc). `[probe]` observed by playing the real turn on the suite's stub model in a scratch copy of the tree made under
`session-scratch/survey/_lasting_work/` (the copy was deleted afterwards; the four probe scripts are kept
there, section 12 says how to run them). `[doc]` a document's statement, with its line; documents go stale, so a `[doc]` claim that
matters is paired with `[code]` or `[probe]`. `[owner]` a dated ruling in GOALS.md.

The working words UNINTENDED INPUT, HONOR and REMEMBER are used as the task defines them.

---

## 0. The answer on one page

1. **There are two paths, and they remember differently.** An unintended input read as a deed goes to the one ruling
   (`engine/act.py act`, called from `scenes/world.py:7356`). An unintended input read as words to a person goes to the reply
   (`scenes/world.py on_talk:5832` to `npc/life.py converse:505`). Neither has a general "this happened, and here is who knows
   it" step.
2. **The deed path writes things, not memories.** A standing act can change a part of a place, a loose thing, a person's mood,
   trust or willingness, or a situation's parts, from a closed list of 30 change words (`data/rules/changes.yaml:10-45`). It then
   publishes one `Acted` deed with **no witnesses and no target** (`engine/act.py:1249-1251`), whose reaction row is
   `ledger: true, heat: {event: true}` and nothing else (`data/rules/reactions.yaml:86-88`). So no person present keeps a row,
   the town's "what the stranger did here lately" never lists it, and it never becomes news. `[probe]` confirms: a rope tied
   across an alley in front of four people left zero memory rows, zero lately lines, zero news; an assault in the same room left
   an `experienced` row, a `witnessed` row and a lately line.
3. **The talk path writes words, not facts.** What a person keeps of what the player said is three optional fields of the
   model's reply (`learned_player_name`, `they_promised`, `remember`), written as CLAIM rows (`npc/life.py:689-710`). A fence
   test forbids any rule from reading a claim (`tools/sim/claims_482_test.py:95-114`). A promise, a lie, a claimed identity
   therefore have no mechanical force at all: they are text offered back to the same person's later reply.
4. **Recall into a later prompt is "the last twelve rows", not retrieval.** `npc/prompts.py:422-423` takes the newest 12
   non-own-life rows of a 24-row window. `[probe]`: a defining memory ("Caught the stranger taking a silver cup from me",
   importance 3) and a promise both drop out of the reply's request after 12 newer rows, while still in the table. Only hires
   recall by meaning (`engine/party.py:402-419`).
5. **A fact with no change word is refused with a system line.** A ruling of yes that carries no change of the closed list, makes
   nothing, and is not one of a few regex-recognised private gestures ends in `act_outcome.unsupported`
   (`engine/act.py:1167-1168`), which prints "Your action could not be settled. Nothing was spent or moved."
   (`data/rules/act.yaml:24`). `[probe]`: "I carve my initials into the oak table." with a yes ruling got exactly that line.
6. **The one mechanically testable memory family already exists and is the pattern to copy:** a `knows` row keyed by
   `about = thread:<id>:<n>` with a `state` (held, then `told:<character>`), read by key, never by its words
   (`engine/matters.py:112-129, 165-185, 228`; `storage/campaign.py:1306-1313`).
7. **The most important thing for a designer:** the engine already has every store a remembered deed needs (typed, capped,
   per-character, saved, rolled back with the operation). What is missing is the *bridge*: nothing turns "what this operation
   actually changed" into (a) rows for the people who perceived it, (b) a line in the town's view, (c) a keyed fact a later rule
   can test. One narrow bridge of exactly that shape is shipped and on: an assault is derived from the changes a ruling applied to
   a person (`engine/operation.py:202-206`, `engine/law.py:307-310`, `data/rules/law.yaml:67-70`, f824). The owner declined the
   general form on 2026-11-23 (GOALS.md:159) and it must be challenged with evidence; sections 6 and 7 hold that evidence.

---

## 1. What happens today to an unintended input (the memory side)

### 1.1 Typed as a deed ("I tie a rope across the alley")

| Step | Where | What |
|---|---|---|
| Read | `scenes/world_prompts.py:53-55` | The reader's `ActionIntent` has a `mark` field: "if this action leaves a lasting physical change in the place ... a short third-person note of it" (`llm/contracts.py:481`). |
| Dispatch | `scenes/world.py:4110-4129`, `7339-7356` | Kind `other` goes to `on_other`, which calls `act.act(self, self.acting, intent.summary or text, text)`. |
| Ruling | `engine/act.py:766-804` | Targets listed; a kept ruling for the same words here is reused, else `act_ruling` is asked outside the transaction; with no ruling the act waits (`wait`, `:977`). The step is flagged `_improv_outcome_checked` (`:774`). |
| Check and keep | `engine/act.py:821-936` | The ruling is validated, **kept** per character (`keep`, `:434-448`: 64 a character, 60 days, `data/rules/act.yaml:8-10`), keyed by the act's words with filler removed, the place, the character's means and the scene's loose things (`:330-343, 398-402`). A no is told and ends here (`:894-896`). What it needs is made (`make_needs`, `:1119-1124`). |
| Gate | `engine/act.py:1167-1168` | If the ruling has no road relief, placement, opening, `place_effect`, recognised "moment", lacked power, thing made or change: `act_outcome.unsupported` (`engine/act_outcome.py:113-121`), the line of `act.yaml:24`. |
| Roll and apply | `engine/act.py:1169-1176, 1238, 1331-1374` | The engine's die; then each change through the game's own writers: a part's state (`features.change`, `engine/features.py:205-241`), a loose thing moved, broken, mended, found, hidden or destroyed (`objects.change`), a person (`_person`, `:1377-1394`), a situation (`_situation`, `:1397-1415`). |
| Deed | `engine/act.py:1249-1251` | `ws.notice(Acted(minute, place, what=deed, degree, by=actor_id, changes=..., heat=..., considered=...))`. **No `witnesses`, no `npc`.** The other five `Acted(` sites pass none either (`engine/act.py:1190, 1211`; `engine/registered_opening.py:134, 141`; `engine/world_improv.py:330`). |
| Reactions | `engine/reactions.py:34-45` | Six subscribers run on every `Deed`. For `acted` (`reactions.yaml:86-88`): `ledger` writes a deeds row and calls `events.after_deed` (`:138-154`); `heat` adds the failure's noise (`:238-263`); `memories` returns at once (no `memory` entry, `:158-161`); `standing`, `reputation`, `hires` have no entry. |
| Journal | `engine/domain_events.py:859-870`, `scenes/world.py:172, 1763` | Every bus event is an `event_log` row: kind `acted`, text `acted (<what>) - <degree>` (`domain_events.py:600-601`), data with `witnesses: []`. |
| Situations | `engine/events.py:378-430, 465-472` | The deed may be ruled against a live situation's parts (`event_judge`), unless the act's own ruling already weighed it (`considered`). |
| Telling | `engine/act.py:1255-1297` | The narrator is told "THE GAME HAS DECIDED: the attempt ... WORKS / was resolved", what the world now holds, what is different now, what did not happen. |
| The reader's mark | `scenes/world.py:4138-4139` | `intent.mark` is written to the place only when the step did **not** enter `act.act`. For an act it is dropped. |

What the act can make true, exhaustively `[code: engine/act.py:1331-1394; data: changes.yaml:10-45, features.yaml:108-118,
situations.yaml:318-345]`:

- on a part of a place: one of ten states (`lit dark blocked barred opened cleared flooded collapsed fouled marked`), kept in
  `Entity.data["now"]` as state to end-minute, 0 meaning until undone;
- on a loose thing: `moved` (to a part), `broken`, `mended`, `found`, `hidden_here`, `destroyed`;
- on a person outside a situation: `believes`/`doubts` (a memory row with no content, section 4), `afraid`/`angry`/`grateful` (a mood
  with a clock), `warmer`/`colder` (trust by `situations.yaml rulings.trust: 10`); one change from each group a person
  (`act.yaml:69`);
- on a situation's parts: the ruling's 27 words through `situation_parts.keep_changes` (`engine/situation_parts.py:1241-1333`);
- a thing, a part or a person the act needs, made real (`engine/ruling.py:276-313`): a thing becomes an `object` entity and its
  words become a mark of the place (`:303-312`).

It never touches coin or a pack `[doc: docs/design/70_engine_map.md:340-341]`.

### 1.2 Typed as words to a person ("I promise the smith ten ore by week's end")

| Step | Where | What |
|---|---|---|
| What was said | `scenes/world.py:5754-5758, 5886-5887` | `said_aloud` decides once what was spoken (`markup.spoken`); kept on the operation. A line that said nothing leaves no claim (f825, `npc/life.py:688, 701-702`; `scenes/party_actions.py:880-884`). |
| Social check | `scenes/check_actions.py:110-122, 153-179` | A reader-marked `deception`, `persuasion` or `intimidation` is rolled; the result is one bracketed line for this reply only: "[THE GAME HAS DECIDED: they are trying to deceive you. You believe them. Act on this.]" (`:179`). A caught lie publishes `LieCaught` (`:177-178`), a persuasion `Persuaded` (`:175-176`). The win itself sits in `self.last_social` on the scene (`:116`), declared lost at a reload (`engine/actor.py:247`). |
| Request | `scenes/world.py:6204-6267`, `npc/life.py:421-442`, `npc/prompts.py:307-350, 486-499` | The person is given: who they are, the truth view (`townsfolk` profile, `data/rules/truth.yaml:37`), `_them()` (met or stranger, the name they were told, trust in words, `npc/prompts.py:447-469`), WHAT YOU KNOW, and `YOUR MEMORIES OF THEM` (`memories()`, `:414-427`). |
| Promise asked | `engine/brief.py:89-93`, `data/rules/brief.yaml:46-47`, `npc/prompts.py:302-304, 348-349` | Only when the line holds a word of a list (`promise, swear, vow, my word, i'll, i will, ...`) does the reply's contract carry `they_promised`. A word test, not the reader. |
| Commit | `npc/life.py:669-711` | `apply_answer`, the one commit path: trust by the engine (`engine/trust.py:18-33`), `met`, then three optional claims: a name (`:689-694`: `Regard.knows_as` plus a `told` row about `name:<id>`), a promise (`:703-706`: `promise_heard`, importance 2, no `about`), `remember` (`:707-710`: `told`, importance 1, no `about`). |
| Bystanders | `scenes/world.py:6117-6123`, `engine/presence.py:163-196` | Others present keep only the name the player gave (a `heard` row and `heard_of`) and world lore the speaker revealed. Nothing else the player said. |
| Offers | `scenes/world.py:6136-6145` | A person's own offer of work or a request becomes an obligation row. The player's promise does not. |

Decide-then-speak is off `[data: data/rules/reply.yaml:8 decide_then_speak: false]`, so `converse` runs the one-call path; the
`speak`/`decide` code (`npc/life.py:580-666`) is still in the tree.

### 1.3 What the probes showed `[probe]`

Played through `ws.turn(...)` at `parth_temple` (a settled place), two added townsfolk `w1`, `w2` and two residents present, the
dice fixed to success, default switches.

| Input (stub reading) | Stub ruling or reply | Shown to the player | Rows afterwards |
|---|---|---|---|
| "I carve my initials into the oak table." (kind `other`; the table an authored object here) | `sense: yes`, `works` set, no needs, no changes | "Your action could not be settled. Nothing was spent or moved." | No memory row, no journal row, no deed, no mark. The ruling **is** kept (`act_rulings` holds `carve initials into oak table`). |
| "I tie a rope across the alley mouth." | `sense: yes`, one need: thing "the trip rope" | "Remembered here: the trip rope: ..." then the passage | Object `object:parth_temple:trip_rope` (`here`, made_by `ruled`); place mark; journal `('acted', 'acted (the trip rope: ...) - success', witnesses [])`; deeds row `acted`. Memory rows of all four people present: **none**. `lately` for `w1`: **[]**. News: **[]**. |
| "I show Wenna a forged tax warrant and tell her I am the king's tax collector." (kind `other`) | `cost` on deception, change `believes` on `w1` | the passage | One row on `w1`: `experienced`, about `act:w1`, text `{them} has the right of it, I think`. Nothing of what is believed. `w1` holds no `regard` entry for the player. Deeds row `what`: "the farmer is believes now." |
| 'I tell the innkeeper, "I am the king\'s tax collector. Show me your ledger."' (kind `talk`, checks `[deception]`) | reply with `remember` | the reply | Request held "[THE GAME HAS DECIDED: they are trying to deceive you. You believe them. Act on this.]". Afterwards one `told` row: "The stranger says they are the king's tax collector." Bystander: no row. No deed. Next day's request shows that line under YOUR MEMORIES OF THEM with nothing saying it was believed. |
| 'I say to Bors Hale, "I promise you ten ore by week\'s end."' | reply with `they_promised` | the reply | One `promise_heard` row (importance 2, about ""), one `told` row. No obligation or offer entity. |
| 'I ask Bors Hale, "What did I promise you again?"' | reply with `they_promised: "ten ore every week for life"` | the reply | A **second** `promise_heard` row with the new terms. |
| 13 routine rows added to `w2`, then the request built | | | Table 16 rows, record window 16, prompt block 12 lines; the promise is **not** in the block. |
| A defining row (importance 3 theft) then 13, then 43 routine rows | | | In the 24-row window both times; **not** in the 12-line block either time. |
| Control: `PersonHarmed` with both as witnesses | | | `experienced` on the victim, `witnessed` on the other, both importance 3; `lately` for the witness: "today: the stranger laid hands on Wenna Tull". |
| Close and open the save | | | Memory rows, marks, objects, deeds and kept rulings all there. |
| "I scratch a tally into the altar rail." (kind `other`, reader's `mark` set) | | a prayer's passage, "Remembered here: a tally scratched into the altar rail" | A plan repair made the step a prayer (`scenes/plan_repairs.py:247-250`, a word test); not being an act, the step wrote the reader's mark with no ruling (`scenes/world.py:4138-4139`). The same step worded to reach `act.act` and ruled no wrote no mark. |

---

## 2. Every store that can hold "the player did or said X"

All of it lives in one SQLite file per campaign (`storage/campaign.py:1-16`); every write inside an operation commits or rolls
back with it. "Mechanical" means a rule branches on it; "words" means it only ever reaches a model as text.

| # | Store and schema | Written by | Read by | Cap or window | Reaches a later prompt by | Mechanical or words |
|---|---|---|---|---|---|---|
| A | `npc_memory` rows: `npc_id, day, turn, kind, importance, text, subject, source, about, minute, times, state, forgotten` (`storage/campaign.py:215-220, 1336-1344`; `npc/models.py:17-33`). Holder a townsperson id or `hire:<id>`. Ten kinds (`engine/memory.py:14`). | `memory.keep` (`engine/memory.py:97-109`), rows inserted at `save_npc` (`campaign.py:1280-1297`). Writers that matter here: deeds (`engine/reactions.py:183-193`), the reply (`npc/life.py:693, 705, 709`), a remark (`scenes/world.py:6360`), bystanders (`engine/presence.py:175, 191`), a ruling's belief and warning (`engine/situation_parts.py:1238, 1295`), an obligation's end (`engine/obligations.py:117`), a moment's end (`engine/moments.py:286-292`). Nine sites append `Memory(...)` directly and skip `keep` (`engine/matters.py:584`, `motives.py:42`, `stakes.py:162, 176`, `pulse.py:630, 748`, `events.py:1297`, `scenes/inventory_actions.py:495, 1810`). | The reply's request (`npc/prompts.py:414-427`), `_them` (`:447-469`), a return's greeting (`engine/recognition.py:38-45`), a clue held (`engine/matters.py:165-185`), a persona's view (`engine/public_identity.py:86-103`). | Per holder and kind: townsfolk `experienced 40, witnessed 20, noticed 10, heard 16, told 16, own_life 12, promise_heard 8, said 8, knows 12, revision 8` (150); hire `experienced 60, told 20` (`data/rules/memory.yaml:16-18`). Past a cap the lowest importance, then the oldest, is deleted (`campaign.py:1346-1355`). Record window 24: every importance 3 row, then the newest (`campaign.py:211, 1363-1379`). | **Recency only**: the last 12 non-own-life rows of the window (`npc/prompts.py:422-423`). No embedding. | Words, with one exception: `knows` rows keyed `thread:<id>:<n>` with `state` are read by key. Claims (`told, heard, said, promise_heard`) may be read by no rule (`engine/memory.py:15`; the fence). |
| B | `NPC.regard[character id]`: `trust, met, first_met, last_talk_day, last_talk_at, knows_as, knows_as_source, name_known, heard_of, journal_note, moves[], ...` (`npc/models.py:42-63`). | `regard.step` the one writer of trust (`engine/regard.py:61-70`), `meet`, `own`; the reply's commit; reactions' `trust`. | Prices, first meetings, refusals, situations' "trusted", the request's trust words. | 16 characters a person, 12 trust moves kept with cause (`data/rules/regard.yaml`; `regard.py:43-47, 69`). | Keys. | **Mechanical.** |
| C | `NPC.said`, `NPC.heard`: the person's last replies and the player's lines that drew them (`npc/models.py:154-155`). | `partings.remember` (`engine/partings.py:115-118`). | The repeat guard (`npc/life.py:417`). | Last 8 each. | Not shown as memory. | Words. |
| D | `event_log` (the journal): `seq, minute, kind, actor, target, text, data, action` (`campaign.py:221-226`). Every bus event is a row (`engine/domain_events.py:859-870`), plus trust moves (`npc/life.py:683`), `npc_gone`, hire rows. | `store.journal` (`campaign.py:1392-1398`). | `lately` (`engine/truth.py:551-586`); who died (`engine/towns.py:66`, `scenes/world.py:444`); `#events` (`scenes/world.py:4510`). | 6,000 rows, trimmed every 500 inserts (`campaign.py:209-210, 1400-1406`). `lately` reads the newest 150 rows of every kind, 10 days, 8 lines (`data/rules/truth.yaml:48-52`). | Keys: place, actor, `witnesses`, a public-kinds list. | Words to speakers and the narrator; the filter is mechanical. |
| E | Deeds ledger, table `deeds`: `seq, minute, kind, actor, place, json` (`storage/worldtables.py:31-36`). | `deeds.add` (`engine/deeds.py:25-32`) from `reactions.ledger` (`engine/reactions.py:138-154`) for 13 kinds. | Ways that end a situation (`engine/events.py:345-373`), conditions of help (`engine/situation_parts.py:1504, 1519`), four consequence rules (`data/rules/consequences.yaml:17-37`, `engine/consequences.py:38-60`), the situation ruling, the pulse writer's context (`engine/pulse.py:1065-1069`). | 300 (`data/rules/events.yaml:35`). | Keys; for the writer, `deeds.describe` text. | **Mechanical** for `kill, persuade, dungeon_cleared, quest_done, found, gift, bribe, deliver, offense, settled`. An `acted` row is read by no path rule; to the writer it reads "acted at <place id>" (`engine/deeds.py:54-75`). |
| F | News, table `news`: `text, origin, minute, groups, certainty, source, thread, times, deed{id, kind, weight, twisted, true, who, actor, subject}` (`engine/pulse.py:1003-1034`, `engine/standing.py:148-152`). | `standing.report` for a seen deed (`:112-159`); 32 `add_news` sites for the world's own events. | The news facet (`engine/truth.py:510-517`, a window of 8, `pulse.py:165-185`); `standing.arrivals` (`:172-213`). | 300 rows, 45 days; plain gossip goes first (`data/rules/pulse.yaml:82-85`; `pulse.py:985-1000`). | Keys: reach by travel delay, the viewer's circles. | **Mechanical**: standing moves where a deed's tale arrives. |
| G | `PlayerState`: `standing[town][group]`, `standing_seen`, `reputation[town]`, `heat[town]`, `outlaw_rep`, `confronted` (`campaign.py:104-133`). | `standing.add`, `law.add_heat`, `ws.reputation_change`. | Prices, the watch, first-meeting trust, door summons. | By town and group. | Words derived ("how people around here regard the stranger", `scenes/world.py:6759`). | **Mechanical.** |
| H | `PlaceState.marks` (strings) and `PlaceState.memory` (typed rows `kind, subjects, minute, keep_until, text, mark`) (`campaign.py:71, 80`). | Marks: `ws.add_mark` (`scenes/world.py:4490-4495`) from a thing a ruling made (`engine/ruling.py:306`), from the reader's `mark` on a non-act step (`scenes/world.py:4138-4139`), from a job done (`engine/stakes.py:185`), from the pulse (`engine/pulse.py:883-886`). Town memory: `town_memory.file` only (`engine/town_memory.py:68-85`), for a matter ended, a job done, a moment, a town note. | Marks: three narrator requests (`scenes/world.py:507, 537, 4814`, "LASTING MARKS ON THIS PLACE", `scenes/world_prompts.py:224-225`). Town memory: every speaker's `town` facet as "lately: ..." (`engine/truth.py:436-437`) and the pulse writer. | Marks 12. Town memory per kind: `settled 30 days/12, ignored 30/6, note 30/12, job 30/12` (`data/rules/doors.yaml:56-61`), `moment 3 days/12` (`data/rules/moments.yaml:24-26`). | Whole list. | **Words.** A mark is not a target an act can name, and townsfolk are never shown marks (no facet in `truth.yaml:37`). |
| I | The registry, table `entities`: `ref, kind, state, since, deadline, place, owner, tags, links, data, history` (`core/models.py:321-340`). Kinds with lifecycles: `hire, feature, captive, goes_along, stock, offer, obligation, object` (`data/rules/lifecycles.yaml`). | `entities.begin/move`; `features.change`; `objects.make/change`; `obligations.open_/close`. | Many rules (walks, targets, offers, the `fallen` facet `engine/truth.py:520-548`). | Objects: 12 unowned a place, gone after 30 days untouched (`data/rules/objects.yaml:18, 20`; `engine/objects.py:202-204, 306-318`). Final obligations deleted after 30 days (`data/rules/obligations.yaml:81`). `history`: 12 rows (`engine/entities.py:28, 208`). | Keys. | **Mechanical.** `Entity.tags` ("a condition and the minute it ends") and `Entity.deadline` are declared and read by nothing found by search (`core/models.py:334, 337`); `deadline` is only cleared on a final state (`engine/entities.py:207`) and saved to its column (`storage/campaign.py:539-540`). |
| J | A situation's record inside its thread: `parts[].beliefs[character]`, `willing[character]`, `now`, `changes` (window 40), `ruled` (24), `waiting` (4) (`engine/situation_parts.py:1264-1329`; `data/rules/situations.yaml:311-316`). | `keep_changes`, `events._remember`, `events._wait`. | The reading of a situation's end; the next ruling. | As given; gone when the thread is trimmed. | Keys and the ruling's request. | **Mechanical**, inside one situation only. |
| K | A hire's record (a dict in `PlayerState.party`): `memories` (window 8, rows under `hire:<id>`), `talk`, `impression`, `bond`, `quirks.deeds_seen`, and what they said of themselves (canon buckets, `engine/canon.py:168-177`). | `party.remember` (`engine/party.py:352-380`); the hire's reply (`scenes/party_actions.py:879-884`: `remember` and "The one who hired me promised: ..."); deed reactions (`engine/quirks.py:353-374`). | The hire's request. | Window 8; rows 60 and 20. | **By meaning**: `relevance.pick` over the window (`engine/party.py:402-419`). | Words, plus bond. |
| L | kv rows: `act_rulings` (per character: `key, place, means, scene, read, minute, used, ruling`, `engine/act.py:434-448`), `talk` (the conversation under way, 60 lines, `data/rules/voice.yaml:165`), `story` (6 passages, `scenes/world.py:395`), the operations record with each step's intent and fate (`engine/deed_history.py:4-48`; 200 operations, `data/rules/budget.yaml:19`). | The act; the talk; the telling; the executor. | The same act typed again; the next reply; the narrator (last 3 passages); the reader's recent turns. | 64 rulings a character, 60 days unused. | Exact words key. | A kept ruling is **mechanical** (reused, a no included), but only for the same words, place, means and loose things. |
| M | `PlayerState.public_persona` (one name and one disguise item), `NPC.recognized_personas` (`campaign.py:92`; `npc/models.py:159`). | `public_identity.bind` (`engine/public_identity.py:20-35`), `observe_change` (`:106-116`). | Memories, standing, heat and offers are booked under `persona:<id>` (`:48-52`; `engine/standing.py:23-30`; `engine/reactions.py:166-167`). | One persona a character. | Keys. | **Mechanical**, only for a character who owns the gift `set-rogue-swashbuckler.02` (`public_identity.py:9, 22`; `data/rules/passive_mechanics.yaml:164`). |

What survives a load: all of A to M (they are rows). `[probe]` confirmed A, E, H, I, L across `Game.reopen()`. What does not:
scene-only names declared in `engine/actor.py:183-250`. Those that bear on memory: `last_social` ("a persuasion won over
someone; after a close their secret is shut again", `:247`, owed), `_appeared` (the day's count of people ruled into a place,
`:241`, owed), `_happenings_seen _news_seen _crowd_told` (told-once sets, forgotten by design, `:229-230`).

---

## 3. How witnesses, news and rumour carry a deed

This machinery exists, is data-driven, and works; it is fed only by purpose-built deeds.

- **A deed** is a frozen event with `place, witnesses, npc, name, by, public_subject` (`engine/domain_events.py:183-229`),
  published once by the scene that saw it happen (`scenes/world.py:245-260`). There are 36 deed classes and 36 rows in
  `data/rules/reactions.yaml`.
- **Who saw it** is the publishing scene's call. The law's rule is the reusable one: `watchers(owner)` = everyone present not
  bribed to look away (`scenes/law_actions.py:58-60`), each then rolled with `law.notices(degree, role, ...)`
  (`engine/law.py:127-128`, on the shared `checks` stream).
- **Who remembers** `[code: engine/reactions.py:158-181]`: the target as `experienced`, other witnesses as `witnessed`, an unseen
  victim as `noticed`; the words are the event's own (`victim_line`, `witness_line`, `unseen_line`), with `{them}` for the doer;
  the row's `about` is `deed:<kind>:<item or lock or target>` so the same deed again counts up. Importance and a trust step come
  from data. `[data, counted]`: **21 kinds leave a memory with the one it was done to; only 3 leave one with a bystander
  (`theft`, `break_in`, `assault`)**; `acted` leaves none.
- **What the town sees** `[code: engine/truth.py:551-586]`: a journal row whose kind is in the public list
  (`contract_done, tithe, joined_guild, defend, worked, gift, contract_dropped`) is known to all; any other is known to its
  `witnesses` and the narrator; a row with no witnesses is skipped (`:575-578`).
- **News and rumour** `[code: engine/standing.py:112-159]`: 8 reaction kinds map to a standing deed; only then does
  `standing.report` write a news row with the deed's tale, the groups that carry it (the witnesses' circles; everyone if a
  non-guard saw, `:99-109`), a 20% chance of a twisted telling marked `rumour` (`data/rules/standing.yaml:24-32`), and move
  standing here at once. The tale reaches another town after `travel_delay` (1.5 hours a walking hour, `engine/pulse.py:197-205`)
  and moves standing there, halved every 6 days of travel (`standing.py:162-213`). `#correct` sets a twisted tale straight
  (`:231-257`).
- **Companions**: a closed list of deeds they have a view on (`reactions.yaml` `hire:` entries; `engine/quirks.py:353-374`):
  "I have seen them {act} {n} times now".
- **A moment** (the engine's own happening) is the one place where "everyone present keeps it" is built: the ids present are
  recorded when it starts (`engine/moments.py:196`) and at its end each keeps "I was there for {memory}" and the town files a
  row (`:262-292`). GOALS.md:224: "People present at a moment keep it as their own memory."

For an unintended input none of the four carriers fires: no witness rows, not in `lately`, no news, no companion view. Only the
deeds row and, on a failure, heat.

---

## 4. Kinds of fact with no home today

| Fact | What exists | Why it is not a home |
|---|---|---|
| **A lie told, and that it was believed** | In talk: this reply's bracketed verdict (`scenes/check_actions.py:179`); afterwards a `told` row in the model's words. By an act: a `believes` change. | The verdict is not stored. The `told` row is a claim no rule may read and says nothing of belief `[probe]`. The belief row "never ... what they now believe" by design (`engine/situation_parts.py:1232-1238`, f832); its pool of four lines is `data/rules/situations.yaml:365-367`. Inside a situation a belief is about a numbered part (`:1265`) and lives in the thread. |
| **A claimed identity or role** ("I am a tax collector") | Nothing. | As above. |
| **A false name** | `Regard.knows_as` per hearer plus a `told` row; bystanders `heard_of` (`npc/life.py:689-694`; `engine/presence.py:163-179`). | Partly a home: the hearer's request and the speech check use it. But news of the first character's deeds names the real character (`engine/standing.py:139-140`), and so does the town's memory (`engine/events.py:399`; `[doc]` 42:1097-1101). |
| **A worn disguise** | `public_persona` (2, row M). | Only with one creation gift; one persona; a look bound to one item base. |
| **A promise by the player, with or without a day** | A `promise_heard` row (cap 8), the model's paraphrase. | A claim; no deadline field; nothing checks it kept or broken; asking about it can add a second, different promise `[probe]`, `[doc]` 59:80. No obligation family is the player's word to a person (`data/rules/obligations.yaml:9-80`: `agreement_offer, agreement, shop_quote, deal, work, request, contract, commitment, bribe, errand`; `commitment` is a hire's own). `[owner]` GOALS.md:225. |
| **A mark carved, a message written, a thing altered without being broken** | For a part: the state `marked` (no content). For the place: `PlaceState.marks` text. | No change word marks or alters a loose thing (`data/rules/changes.yaml:36-45`), so the act is refused as unsettled `[probe]`. A place mark is narrator-only text, not a target, capped at 12. |
| **A name given to an animal, an adoption** | `Companion.name` (`core/models.py:226-248`), a rename command (`scenes/world.py:4569`). | Only for a companion the engine already gave (a gift, a taming). No change word makes a creature of the place one's own. |
| **A thing put somewhere on purpose** (a purse under a board, a staff through handles) | `hidden_here`, `moved` to a part, `barred` on a part. | A pack item is not a loose thing and the act cannot move it (1.1). The bar is not tied to the staff (doc 72 stage 4a designs that tie; `engine/holding.py` has no `sustain`/`released` yet). A hidden ruled thing is under the 12-a-place cap (`engine/objects.py:306-318` counts `hidden`). The things reader has the detail. |
| **A light put out, a sound made, a room's state** in a town | `lit`/`dark` on a part. | Towns grow no parts (`data/rules/features.yaml:31-32`), so a town room has no part to carry it. |
| **Who saw an improvised deed** | `act.acted()` builds `witnesses` for a situation's rule only (`engine/act.py:1426-1429`); `events._wait` stamps `witnesses_at` on a waiting deed (`engine/events.py:582`). | Neither reaches the `Acted` event, the journal or any memory. |
| **A fact a person learned by watching** (not being told) | `witnessed` rows for three crimes. | No writer for anything else. |

---

## 5. HONOR gaps in this area

1. **A ruled yes with nothing in the closed list is answered with a system line.** `engine/act.py:1167-1168` to
   `act_outcome.unsupported` (`engine/act_outcome.py:113-121`) prints `act.yaml:24`. `[probe]`. The ruling is kept first
   (`engine/act.py:890-893`), so the same words here, at the same period of day and with the same loose things, are answered
   from that ruling again for up to 60 days (`:405-420`). This is the "never a parser error" half of
   HONOR failing exactly where a fact has no home (section 4). The ruling's own prompt tells the model "Most acts change nothing that lasts;
   leave it empty then" (`engine/act.py:52`), so an empty change list is the expected answer, and the gate then has only a
   regex-recognised gesture or a thing made to stand on. How often this happens live is not counted anywhere I found.
   `[doc: docs/design/71_two_trees/T5.md:42]` dates the line to c201 ("an unmatched effect is refused with 'Your action could not
   be settled'"), and `[doc: docs/design/73_first_unfamiliar_action/FC_DRAFT.md:36]` records the owner's own example (the staff
   through the doors' handles) getting it in a scratch run.
2. **The ruling's own description of success is discarded.** The contract requires `works` on a yes or a cost
   (`engine/act.py:229-230`), and no code hands it to the narrator: the only reads blank or replace it
   (`engine/act.py:873, 883`; `engine/improv_material.py:72-178`; `engine/owned_act.py:88`). The narrator is told "the attempt
   WORKS / was resolved. Show only what is established" (`:1289-1296`). GOALS.md:186 (f609) says the narrator is told that
   success: the code no longer does.
3. **A lie's success is honoured for one reply and then gone.** `scenes/check_actions.py:153-179` `[probe]`.
4. **A belief moved by an act is told wrongly and holds nothing.** `_person` returns `f"{label} is {w} now."`
   (`engine/act.py:1394`), which for `believes` reads "the farmer is believes now." `[probe]`; that string is the deed's `what`
   and the narrator's "WHAT IS DIFFERENT NOW".
5. **A promise is detected by a word list, kept as the model's paraphrase, and can be re-made by asking about it.**
   `engine/brief.py:89-93`; `npc/life.py:703-706` (no `about`, so `_keep_row` always inserts, `storage/campaign.py:1321`).
   `[probe]`; live in two campaigns `[doc: docs/design/59_deeds_and_earned_rewards.md:80]`: "asking the priest to repeat the
   earlier oath created a second durable promise attributed to the player. One retelling added a lifetime term."
6. **The reader's `mark` is state written with no ruling, or thrown away.** For a non-act step it is written straight to the
   place (`scenes/world.py:4138-4139`) `[probe: a step a word repair made a prayer wrote "a tally scratched into the altar
   rail"]`. For an act it is dropped (`engine/act.py:774`), though the reader's prompt still asks for it
   (`scenes/world_prompts.py:53-55`).
7. **A talk line that is all deed.** `[doc: 42:871-873]`, known and left: "a person given a line that is all deed may answer a
   name or a promise written inside it ('Sefa, is it?'), while the engine keeps neither."
8. **Lasting effects an act's words read as were made opt-in.** Since c181 a ruling's `place_effect` is nulled unless
   `DND_IMPROVISED_EFFECT_CHOICES=1` (`engine/act.py:832-833`; `config.py:17`), and then lands only after a y/n
   (`engine/world_improv.py:264-335`). `[doc: 59:174]`: "Ordinary play therefore also loses some formerly automatic legitimate
   consequences, including improvised alarm news and a snare's effect on local danger."
9. **An act that ends unsettled leaves no event.** `[probe]`: no journal row, no deed. `[owner]` GOALS.md:213: "Every
   consequential act persists as an event, including those awaiting interpretation." (The operations record does keep the
   refused step, for 200 operations.)

## 6. REMEMBER gaps in this area

1. **Nobody who watched an improvised deed remembers it.** `[code]` `reactions.yaml:86-88`; `domain_events.py:590-604` (`Acted`
   defines no `victim_line` or `witness_line`); `act.py:1249-1251`. `[probe]`. `[doc: 42:1022-1033]`, the live run of
   2026-11-24: "No memory row was written for anyone in either approach's turn ... the witness said after the barricade 'I
   haven't seen much like your kind around here lately, let alone during any mess.' and after the cover 'I haven't seen you
   before today.'" `[doc: 64:345-346]`: "after a reload the witness remembered nothing of it".
2. **The town's view never lists it, and it never becomes news.** `engine/truth.py:575-578`; `engine/reactions.py:197-219`
   with no `standing` entry. `[probe]`.
3. **Recall is the last 12 rows.** `npc/prompts.py:422-423`. `[probe]`. The window comment "a defining memory is never pushed
   out of the window by routine ones" (`storage/campaign.py:1364-1365`) is true of the 24-row record and not of what the model
   is shown. Every reply whose `remember` is filled adds a row with no `about` (`npc/life.py:709-710`), so a twelve-reply talk
   is enough.
4. **A claim has no force.** The fence (`tools/sim/claims_482_test.py:95-114`) and `[owner]` GOALS.md:225: "the engine judges
   only the obligations it makes."
5. **What is believed is kept nowhere outside a situation** (section 4).
6. **`lately` is the newest 150 journal rows of every kind** (`data/rules/truth.yaml:50`; `engine/truth.py:567`). The journal
   takes a row for every bus event (every entity move among them) and every trust step, so on a busy day a seen deed leaves
   `lately` before its 10 days. `[code]`, not measured.
7. **A social win is lost at a reload.** `engine/actor.py:247` (owed).
8. **The world's own writer is told "acted at <place id>".** `engine/deeds.py:75`; `engine/pulse.py:1065-1069`.
9. **Same key, different act: the first words stand.** `_keep_row` matches on holder, kind and `about` and only counts up
   (`storage/campaign.py:1328-1334`), without the subject, so a second character moving the same person counts up on the first
   one's row `[doc: 42:1093-1097]`, pinned in `tools/sim/belief_row_832_test.py`. Any general writer that keys every act with
   one `about` would lose every act after the first.
10. **A made thing fades.** A thing a ruling made is unowned: gone after 30 untouched days, or when a thirteenth is made at the
    place (`engine/objects.py:202-204, 306-318`). GOALS.md:233 allows fading of what is never visited; it does not fit a thing
    the player placed for a purpose.

---

## 7. Prior attempts in this area

| What | Where | Outcome and switch | Lesson |
|---|---|---|---|
| Bundle D: memory typed by kind, claims with source and certainty, caps, obligations that end only for a reason, a view of each character kept apart | f476 to f490; `engine/memory.py`, `engine/regard.py`, `engine/obligations.py`, `engine/town_memory.py` | Kept, in force, no switch. | The stores are sound and capped. They were built for what the engine already decides, and nothing new feeds them. |
| What a hire or Maren says of themselves becomes true: one extraction call types each claim (subject, kind, how long it lasts, weight), the engine routes it to a bucket with its own life and cap, and a claim near something already true is checked once for a contradiction | `engine/canon.py:168-177` (buckets), `:563-596` (extract), `:599-625` (route), `:130-162` (vet), `:446-473` (a draft's claims kept only if the line stands); callers `scenes/party_actions.py:874`, `scenes/quirk_actions.py:307`, `scenes/banter_actions.py:765-766`, `engine/mentor.py:433` | Kept, in force, for hires and Maren only. Asked only when the moment is about the speaker (`worth_reading`, `:504-509`). Tasks `canon_extract`, `canon_check`, both priced as required (`data/rules/budget.yaml`). | The one place the engine already turns free speech into typed, lasting, checked facts. It reads the speaker's own reply, never the player's line, and never a townsperson. A claim the check could not be asked about is never kept as true (`:411-443`). |
| "A promise made in words is remembered as a claim ... the engine judges only the obligations it makes" | GOALS.md:225 (2026-11-03) | In force. | It is the reason a promise has no force. A design that binds a promise must bring it to the owner. |
| R4: a line that said nothing leaves no claim | f825; `npc/life.py:688, 701-702` | Kept. Known and left: doc 42:866-902. | A deed inside a talk "was never ruled by the engine, so a row of it at first hand would record what the game did not decide" (42:879-881). |
| R5: the counting tool, two approaches and what witnesses recall after a load | f826; `tools/approaches.py`, `data/replay/approaches.yaml` | Kept. One live smoke run, 2026-11-24. | It measured gap 6.1 directly (42:1022-1033). It is the instrument for any new design. |
| R6: recall says who told what | f827; `engine/memory.py:132-190`; `data/rules/memory.yaml:46-57` | Built, **off** (`recall.attributed: false`, `memory.yaml:47`). Its pair was never measured: it waits on the owner reading eight leads and confirming the bar (42:1058-1059, 1075-1076). | With the key off every request is byte for byte as before: the pattern for adding to a prompt without moving the goldens. |
| The two false writers found by R6's gate | f831 (`engine/matters.py:112-129`), f832 (`engine/situation_parts.py:1232-1238`) | Built. | "The row never held what is believed" (42:1090). |
| "Witnesses remembering an act first hand from its applied effects" | GOALS.md:159 (2026-11-23) | **Not taken** by the owner. | Standing. Challengeable with evidence (doc 64:668-671: "Either can be challenged with evidence; neither is free"). |
| An assault only from the reader's mark **and** an effect a ruling applied | f824; `engine/law.py:302-311`; `data/rules/law.yaml:67-70` | Built, key **on** (`needs_effect: true`), the owner's exception. | A remembered deed derived from applied effects, in one case. The operation already records who a ruling changed (`engine/operation.py:202-206`). |
| The old path's effects kept beside the act's (a way barred a while, a snare, a signal talked of, the place's mark) | f603, GOALS.md:185; `data/rules/improv.yaml`; `engine/world_improv.py` | Moved behind `DND_IMPROVISED_EFFECT_CHOICES` (env, default **off**, `config.py:17`) with a y/n question (c181). | "Counting dents in a bell could publish alarm news": the engine "treated a loose match between the player's words and a kind of effect as permission to write to the world" (59:170). Deriving a lasting effect from word similarity writes false state. |
| A success goes no further than its ruling: the ruling says what it comes to (`works`) and the narrator is told that and no more | f609, GOALS.md:186; `engine/act.py:55, 229-230` | The field is still required of the model. At this checkout nothing passes it to the narrator (5.2); the telling is built from the engine's own lines and a regex-recognised "moment" (`engine/act_outcome.py:1-111`, marked c201; `engine/act.py:1271` "(c181) A ruling's success prose can already assert its unconfirmed consequence"). The checkout's history is squashed, so the commit is not named here. | Free text from the ruling was the only channel for an outcome nobody listed, and it was closed because prose then claimed what the engine had not committed. A general mechanism has to commit the outcome first and tell second. |
| Decide, then speak | f724 to f726; `npc/life.py:580-666` | **Off** (`reply.yaml:8`), closed as failed: preferred in 6 of 18 pairs against a bar of 60% (GOALS.md:164). | "What a person does with a line is chosen by the engine as a slot ... not by a second model call." |
| Public persona | c122; `engine/public_identity.py` | In the tree, live only for the owning gift. | Shows the cost of a second identity done properly: every store keyed by subject. |
| Witness records, bystander witness, keeper accounts | c157, c158, c162, c164; `scenes/witness_confidence.py`, `scenes/witness_publication.py` | Env `DND_INVESTIGATION_EVIDENCE`, default **off** (`config.py:23`); needs authored `confidence` data. | "Witness" there is a record's keeper granting access, not a witness to a deed. It carries no deed. |
| An utterance kept with each listener it carried to | c170; `scenes/compound_turn.py:204-209` | Env `DND_COMPOUND_ROUTING`, default **off** (`config.py:124`). | The only writer that keeps the player's words verbatim with bystanders. |
| Chalk marks on an enrolled surface | c204; `engine/deed_marks.py` | Env `DND_DEED_FIRST_TRIAL`, default **off** (`config.py:25`); needs authored `deed_surface`. | A mark with shape, placement and direction that a later actor reads: honest, and enrolled per surface. |
| Shared consequences (a support's load class) | c198; doc 60 | Env `DND_SHARED_CONSEQUENCES`, default **off** (`config.py:7`). | One physical family; transfer was never run. |
| The road need as a condition | c210; `data/rules/road.yaml:10` | `condition_needs: false`. | The condition sits in one player's record (doc 70:355-356). |
| "What holds on a person or thing", as a tool first; causes on a part | doc 72 sections 5.2 and 8 | **Not built**: no `tools/holds_report.py`; `engine/holding.py` has reach, resolve, bind and move only. | The plan in force treats a lasting fact as a registry matter. It does not cover what people remember. |
| `Entity.tags`, `Entity.deadline` | f392; `core/models.py:334, 337` | Declared, never read. | A column for "ends at" and "due at" is already in the save. |
| The duplicated oath | doc 59:80 | Found live, not fixed `[probe]`. | "Make the original audible utterance an immutable event with speaker, audience and turn. A claim about the player's commitment must reference the originating event." |

---

## 8. Hard constraints that live in this area

1. **No rule reads a claim.** The fence scans every game file for a comparison of `.kind` with `told, heard, said,
   promise_heard` (`tools/sim/claims_482_test.py:95-114`). A design that gives a promise or a lie force must do it through a
   store of its own, or have the fence and the ruling behind it changed by the owner.
2. **Every store has a cap or a window, in data, checked at startup** (GOALS.md:119-120): `memory.problems`
   (`engine/memory.py:193-229`), `reactions.problems` (`engine/reactions.py:279-321`), `town_memory.problems`,
   `obligations.problems`, `regard.problems`.
3. **One writer a store.** `memory.keep`; `regard.step`; `town_memory.file`; `circumstance.set_mood`; `identity.revise`;
   `entities.move` (checked against the lifecycle, published as `StateChanged`).
4. **By character id** (doc 45, 2.1, rules 3, 4 and 8): a row says whose it is (`Memory.subject`, `source`; `Regard` by id;
   a deed's `by`; an obligation's `with`), and the feature's test runs for a second character (`simlib.two_characters`).
5. **The doer is a slot.** A remembered line names the doer as `{them}`, read "the stranger" until a name is known
   (`engine/memory.py:123-129`); never the real name.
6. **Nothing an NPC or the page is told may carry a dash** (`npc/models.py:35-39`; `engine/truth.py:44-46`).
7. **Model calls before the transaction** (`data/rules/budget.yaml:28-41`; `tools/sim/prepared_470_test.py`), inside the
   60-second turn. `canon_extract` and `canon_check` are priced as required; `npc_remark` is optional and dropped
   (`data/rules/budget.yaml:89`), 2 a turn (`data/rules/reply.yaml:14`).
8. **The bus runs inside a restartable operation.** A subscriber can run more than once for one deed that stands
   (`engine/asked.py:1-13`; doc 59:241). A new subscriber must write only what rolls back with the operation.
9. **Dice.** A draw on a shared stream moves every later roll of the turn and so the recordings (`law.notices` draws from
   `streams.get("checks")`, `engine/law.py:128`). New draws take a keyed stream.
10. **The recordings.** A change to any recorded request stops the three goldens (`data/replay/sessions`: `stub_fight`,
    `stub_party`, `stub_short`) until re-stamped by the `rebless` skill. A measured change ships behind a key in data with a
    control (GOALS.md:161).
11. **Scene names are declared.** A new name on the scene needs a row for a failed operation and for a reload
    (`engine/actor.py:136-250`; `rollback_declared_720_test`, the reopen test). New state belongs in rows.
12. **Standing rulings to respect or challenge:** a view of each character kept apart (GOALS.md:226); "A lie changes what
    someone believes, never what is true" and "Belief, feeling, willingness, and action remain distinct" (GOALS.md:213);
    time told from now, never a day number (GOALS.md:225); a ruling kept, a no included (GOALS.md:233).

---

## 9. Seams: where a general mechanism attaches with the least rewriting

1. **`engine/act.py:1238-1251` (resolve) with `apply` (`:1331-1374`).** The one place every standing improvised act becomes a
   deed. `apply` already returns the engine's own sentence for each change and fills `applied`. To change: hand the deed who
   perceived it (the law's `watchers`, `scenes/law_actions.py:58-60`) and what was done to whom, by reference.
2. **`data/rules/reactions.yaml:86-88` with `engine/reactions.py:158-193` and `engine/domain_events.py:590-604`.** Giving
   `acted` a `memory:` entry, and `Acted` a `witness_line`/`victim_line`, sends rows through the existing writer, caps and trust
   step. To change: a key per deed for `about` (gap 6.9), and wording that is a plain sentence with `{them}`.
3. **`engine/truth.py:551-586` with `data/rules/truth.yaml:48-52`.** An `acted` journal row that carries witnesses is listed
   with no further change. To change: `Acted.text()` (`domain_events.py:600-601`) reads "acted (...) - success", which is not
   words for a speaker; and the 150-row read would be better as a query by kind and place.
4. **`engine/operation.py:202-206` (`touched`, `op.changed`) with `engine/law.py:307-310`.** The shipped precedent for a
   consequence derived from applied effects. To change: record every applied change (part, thing, person), not only persons.
5. **The keyed, stated memory row: `Memory.about` and `Memory.state` (`npc/models.py:29, 32`), `set_memory_state`
   (`storage/campaign.py:1306-1313`), read as `engine/matters.py:165-185` does.** A fact a person holds that a rule may test
   without reading words. First-hand kinds are outside the claims fence.
6. **`engine/obligations.py:32-46` with `data/rules/obligations.yaml` and `Entity.deadline` (`core/models.py:334`).** A new
   family gives a promise a row with a holder, a character, terms, reasons to end, a memory left at its end
   (`obligations.py:101-121`) and a 30-day tail. Needs the owner (constraint 1 and GOALS.md:225).
7. **`npc/prompts.py:414-427` (`memories`).** The whole recall rule is two lines. Selection by subject, importance and meaning
   (`engine/relevance.py:28-43`, as `engine/party.py:402-419` does for hires) changes one function. Cost: an embed call a
   reply, and every recorded request with memories in it.
8. **`scenes/world.py:6269-6281, 6308-6363` (`remark_due`, `remark`).** A person present says something of what just happened
   and keeps "I said to {them}: ..." first hand. Used only for Maren (`scenes/mentor_actions.py:552, 587`).

Also usable: `engine/canon.py:563-625` (extract and route: typed claims from free speech, with the engine deciding the
bucket; today for a hire's own words); `engine/moments.py:196, 262-292` (present ids each keep it, the town files a row; a
deed kind would need a row in `doors.yaml memory.kinds`); `engine/situation_parts.py:1232-1238` (the one writer of a belief); `tools/approaches.py` (the
measure).

---

## 10. Where a document and the code disagree (the code is trusted)

- GOALS.md:185 (f603): the old path's effects and the place's mark are "kept, beside the act's own changes". Code: opt-in
  behind an env switch and a y/n (`engine/act.py:832-833`; `config.py:17`).
- GOALS.md:186 (f609): the narrator "is told that success and nothing beyond it". Code: `works` reaches no prompt (5.2).
- GOALS.md:224: "A bystander keeps the names and facts said aloud." Code: the name the character gave and world lore the
  speaker revealed (`engine/presence.py:163-196`).
- GOALS.md:213: "Every consequential act persists as an event". Code: an unsettled act leaves none (5.9).
- `engine/deeds.py:3`: "It lives in world_state.json under 'deeds'". It is a table (`storage/worldtables.py:31-36`).
- `engine/memory.py:3-5`: "keep() is the one way a memory is made". Nine sites construct `Memory` directly (section 2, A).
- `docs/design/70_engine_map/S04_lasting_facts.md` describes the trial branch on 2026-12-03 and has no section on what people
  remember; its homes list still holds.

---

## 11. Open questions

1. Will the owner reopen "witnesses remembering an act first hand from its applied effects" (GOALS.md:159) on the evidence of
   42:1022-1033 and the probes here?
2. May a promise in the player's words bind (a row with a day and an end), against GOALS.md:225?
3. What is a lie's home: a per-person keyed belief about the character (what, since when, how sure), given that "a lie changes
   what someone believes, never what is true"?
4. Should recall be by meaning for townsfolk as it is for hires, and what does one embed call a reply cost on the owner's card?
5. How often does the real model return a yes with no change, need or moment (the unsettled line)? No count exists.
   `tools/approaches.py --live` or the ruling corpus could give one.
6. Is a remembered deed the witness's words (a row a rule cannot read) or a keyed fact with words beside it (seam 5)? The
   second is what REMEMBER asks for.
7. Does a thing or state the player made on purpose keep the 30-day, 12-a-place fade?

---

## 12. The probes and how to run them again

Scripts: `session-scratch/survey/_lasting_work/lasting_check_test.py` (section 1.3, rows 1 to 3, 5 to
7 and the controls), `lie_probe_test.py` (the lie in talk), `window_probe_test.py` (the 12-row block), `mark3_probe_test.py`
(the reader's mark on an act ruled no). Each is a plain script in the suite's style on `simlib.Stub`. To run: copy the tree
without `.git`, `docs`, `saves` and `logs` to a folder outside the repository, and from the copy's root run
`MERAVIA_SAVES=<dir> MERAVIA_LOGS=<dir> MERAVIA_NO_SERVER=1 python <script>` (the script's name must end in `_test.py`).
They are evidence for this report, not tests of the project: the rulings and replies are planted, so they show what the engine
does with a given ruling or reply, never what the real model returns.

---

## Not read

- `engine/threads.py` beyond lines 1-140 and its function list (the engine's own thread builder; it holds no player deed).
- `engine/events.py` outside lines 1-40 and 327-655 (spawns, camps, cataclysms, grand rewards, allies).
- `engine/effects.py` beyond lines 1-110 (a fight's effect rows; fight-only, as S04 says).
- `engine/facts.py` was read whole; it is the fight's record and holds nothing outside a fight.
- `engine/asked.py`, `engine/told.py`, `engine/notes.py`, `engine/doings.py` were read whole; none stores a player deed
  (restartable calls, fixed lines, first-time notes, what people are doing).
- `npc/backfill.py`, `npc/land.py`, `npc/names.py`, `npc/traits.py`: headers and function lists only.
- `scenes/witness_confidence.py` and `scenes/witness_publication.py` were read whole but their callers in
  `scenes/investigation.py` and `scenes/part_actions.py` were not.
- `engine/situation_parts.py` outside lines 1232-1365 and the greps cited; `engine/features.py` outside 195-250;
  `engine/objects.py` outside 1-60, 195-215, 300-325; `engine/entities.py` (one grep); `engine/markers.py`,
  `engine/registered_opening.py`, `engine/improv_material.py`, `engine/owned_act.py` (greps only).
- `engine/ledger.py` beyond its kinds and function list; `engine/operation.py` beyond `touched`; `engine/deed_history.py` was
  read whole, its callers only by grep.
- `engine/consequences.py` beyond lines 36-60; `engine/quirks.py` beyond 318-375; `engine/party.py` beyond 340-430;
  `engine/context.py`, `engine/brief.py` (two functions), `engine/reply.py`, `engine/partings.py` (one function),
  `engine/drift.py`, `engine/circumstance.py` beyond 1-70, `engine/stakes.py` beyond 150-192, `engine/moments.py` beyond
  262-292.
- `scenes/world.py` outside the ranges cited (about 1,100 of 7,371 lines read); `scenes/party_actions.py` outside 801-910;
  `scenes/check_actions.py` outside 100-215; `scenes/law_actions.py` outside 40-80 and 425-482; `scenes/gear_actions.py`,
  `scenes/compound_turn.py`, `scenes/contract_dialogue.py`, `scenes/custody_return.py` (greps and short ranges).
- `storage/campaign.py` outside 1-300, 820-880, 1250-1450; `storage/worldtables.py` beyond 1-80; `storage/migrations.py`.
- Data: `data/rules/told.yaml`, `truth.yaml`, `memory.yaml`, `obligations.yaml`, `recognition.yaml`, `regard.yaml`,
  `trust.yaml`, `reactions.yaml`, `standing.yaml`, `changes.yaml`, `consequences.yaml` read whole; `notes.yaml` 1-45;
  `situations.yaml` 311-371; `features.yaml` 1-136; `doors.yaml` 48-68; `act.yaml`, `improv.yaml`, `brief.yaml`, `reply.yaml`,
  `law.yaml`, `pulse.yaml`, `objects.yaml`, `lifecycles.yaml`, `budget.yaml` in part.
- Docs: S04 read whole; doc 59 read whole; doc 60 and its review read whole; doc 42 only 735-763, 860-940, 1014-1118; doc 45
  only 144-330; doc 64 only 322-365 and 655-714; doc 70 only 329-364; doc 72 only 1566-1617, 2359-2436, 2711-2830; GOALS.md
  and 00_start_here read whole. Docs 62, 65, 66 and 67 not opened; of docs 71 and 73 only the one line each that is cited (`71_two_trees/T5.md:42`, `73_first_unfamiliar_action/FC_DRAFT.md:36`).
- Tests: `claims_482_test.py` read whole; `belief_row_832_test.py` 1-170; `promise_493_test.py` 1-30. No other test in
  `tools/sim` was opened (`memory_rows_478_test`, `town_memory_484_test`, `recall_827_test`, `regard_480_test`,
  `obligations_481_test`, `reactions_test`, `truth_test`, `remark_850_test` are named from their file names only).
- Nothing was measured on a real model. Every `[probe]` is the stub.
- The evidence folder and the thought log that CLAUDE.md names (`meravia-evidence`, `meravia-log`) are not on this machine
  (`/home/user` holds only `dnd_ai`), so no entry of either was read.
