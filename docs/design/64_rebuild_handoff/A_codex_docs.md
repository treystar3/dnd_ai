# A. Codex's design docs, builds and measurements: inventory for the rebuild handoff

Written 2026-12-02. Read-only survey. No model, server or game was run. Every claim has a source path; "measured" means the source
reports a count from a run, "reading" means someone's judgment or proposal.

## 0. Scope notes and sources that differ from the brief

Paths used (short names in the text):
- `D50`..`D63` = `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai/docs/design/` files `50_...` to `63_...`.
- `D62`, `D62a` = `C:/Users/tstil/Projects/dnd_ai/docs/design/62_conditions_and_triggers_trial.md` and `62a_codex_trial_brief.md`
  (both untracked in the main repo; a copy of the trial's later state is on branch `codex/trial-62`).
- `REV`, `RESP1`, `RESP2` = `C:/Users/tstil/Projects/dnd_ai/docs/reviews/2026-12-01_codex_review.md`, `..._codex_response.md`,
  `..._codex_response_to_revision.md`.
- `SCR` = `C:/Users/tstil/.codex/scratch/` (the live-play evidence is here, not in `visualizations`).
- `TRIAL` = `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai/docs/measure/62_trial/`.

1. **Where the live evidence is.** `C:/Users/tstil/.codex/visualizations/2026` does not hold the c209 hours. It holds early work
   only: ability and spell catalogs (11/24, 11/25), blind-watch and c100 baseline runs (11/26), and one live-play review dated
   11/23 (`.../11/23/01a206cd-.../meravia-approaches-a74eb61c/meravia_improvisation_review.md`). The folders for 11/28, 11/30
   and 12/02 are empty. The c209 figures come from `SCR/meravia-c209-live-first-hour-20261130/` (`first-hour-review.md`,
   `comparison-counts.json`), which RESP1 section "Evidence behind this response" names. I read that source and the other
   `SCR` reports listed in section B.
2. **The commit list is not a feature list.** `git log --oneline 61b06eb..092ca27` returns 5 commits: `9df9f86`
   "c171: unite the Codex worktrees ..." (one merge commit of c100 to c171; REV "What was reviewed" says about 52,000 lines),
   `092ca27` "chore: pin the c172-c209 sandbox for the doc 62 comparison" (one snapshot of c172 to c209, all uncommitted work
   before that), and three "docs: reserve shared feature IDs" commits. There are no per-feature commits for c100 to c209 to
   read. "What was built" below therefore comes from the docs' own statements and from the test and tool names they cite. I
   did not read the code.
3. **Trial 62 already ran.** After `092ca27`, branch `codex/trial-62` has 51 commits (to 2026-12-02 12:31), mostly "c210: ...".
   Its reports say they were "Run and written by Claude Code" (`TRIAL/r1b-live.md`, `r1c-live.md`, `r1d-probe.md`,
   `relief-l0.md`) and `TRIAL/c1-live.md` says "Run by Claude Code in Codex's place". D62a assigned the build to Codex. The
   results are in section B (B19) and section G.
4. **D63 is not Codex's.** Its text says "this session works only there [codex/trial-62]" and "Where a sentence is my reading
   and not the owner's words" (`D63` header, section 9 item 5). It is a requirement written in a trial-branch session for the
   owner. I list it because the brief asked for it.
5. **Claims dropped.** I dropped or marked as second-hand 5 claims I could not confirm at source: the c205 "3 of 3 vs 0"
   offer result (only seen quoted in `SCR/meravia-engine-direction-20261130/engine-direction.md` and REV section 9; the
   c205 `comparison.md` I opened covers the c204 control and the first c205 frozen build, not that line), the c202 "3,795
   minutes" figure (engine-direction only), the REV count "25 environment switches" and "about 150 branch sites" (not
   checked), REV's "32 links to C:/Users paths" in doc 57 (I count 17 in this copy; see F), and REV's claim that docs 54 to
   56 and 61 "have more" such links (I count 5, 2, 4, 1; see F).

---

## A. One section per design doc

### D50. The narrator answers the player (c125, `codex/meravia`)
- **Problem.** November live trials: hunting renderer 15/18 pages truthful; speech and physical reader 46/60 complete;
  four turns through normal controls 1/4 complete (a four-minute wait advanced thirty; an inspection missed whether an edge
  flaked; a search for an old scar got an answer about present injury). (D50 "Why the current prototype falls short".)
- **Proposal.** Give the teller the player's question and what the character has grounds to answer. Carry questions on the
  action reading (question span, subject, property, sense, time). Build a turn-local answer record bound to viewer, subject
  ids, place, time, evidence status and the committed operation. Engine renders checked clauses; the narrator may choose
  order and detail. Execution is checked apart from telling (a wait needs a typed duration and the clock proves elapsed time).
  No new model call is added beyond the existing telling call; a composed variant, an engine-only variant and the stock narrator
  were compared. (D50 sections 1 to 4.)
- **Built.** c125 behind a data switch: `engine/observation_answers.py`, `llm/observation_reading.py`,
  `tools/sim/observation_camp_c125_test.py` (D50 last paragraph of "First playable decision").
- **Measured (D50 "First playable decision, November 26").** 12 independent situations, 36 live pages, labels randomized:
  materially truthful pages stock 4/12, engine answers 11/12, checked composition 11/12; complete turns 1/12, 4/12, 4/12.
  Blind writing: composition tied engine answers 11 times, lost once; vs stock won 6, lost 6. Close camp listener: all 6
  proposed utterances withheld by the validator. 5-hour wait: clock advanced 2. Eight fresh engine-only turns: 7 grounded,
  2 complete. Three matched turns: median 4.89 s stock, 6.05 s prototype.
- **Status.** Header: "Codex experiment approved after independent review." Decision recorded in the doc: stock narrator stays
  the default; composition gives "no reason to make that extra model call the default". Not superseded by number, but D53 and
  D58 replace its composer idea (REV approach 15 says drop).
- **Needs owner (D50 end).** Whether to protect more result families; the ambiguity policy; when to run the first playable test.

### D51. From the player's intent to a playable scene (c126, c125 follow-up)
- **Problem.** The c125 trial left answerable questions open; a live five-minute watch spent zero minutes (clock stayed 540).
  (D51 "Why change the infrastructure now".)
- **Proposal.** One validated, immutable description of each deed before dispatch (actor, offered action or open ruling,
  target, method, position, span offsets, duration or stopping event, questions, speech with audience and order). Read-only
  query interface where each subsystem declares what questions it can answer with typed evidence (weather, trail and sightings,
  party positions, camp hearing). Writer gets viewer-safe facts plus licensed opportunities. Optional versioned
  viewer-safe answer saved on the operation row; pending presentation made self-contained. A "first use" vs "adoption" trial for
  narrator-invented scene details. (D51 sections 1 to 3, "Commit, reveal and recover".)
- **Built.** c126 trail and watch (`WatchChoice.occurrence()`), with a live trail playtest `docs/play/2026-11-26_c126_trail_playtest.md`
  (cited in D51 last section). The save addition, pending-self-contained entries and first-use trial: proposed, not found built.
- **Measured.** Nothing new beyond D50's numbers; D51 gives gates only (strictly above 98% complete turns, 20 blind pairs,
  12 of 20 wins, one-sided 95% bound: 249 of 250 gives about 98.1%).
- **Status.** "Proposed implementation ... The owner endorsed all three directions." Owner decision (D51 last section): approved
  an attentive stationary watch (stays put, no rest benefit, contact and interruption rules can end it) and "asked the model to
  write trail and watch descriptions in its own words", experiment switch off in ordinary play. Review by two AI readers
  approved the plan "for the narrow prototype with the switch off".

### D52. From the resolved action to the player's page (c127)
- **Problem.** Scratch tests: a refused gate closure announced as barred; a failed lock narrated "without a sound" and
  reopened closed; a ravine created after the stub reported none; a trail follow spent 20 minutes and told nothing. (D52
  "What happened in the review".)
- **Proposal.** The system that resolves an action supplies a typed result view over existing ledger/operation rows
  (accepted act, applied effect, cost, refusal, earned observation); every telling (note, narrator, recovery) uses it. Structured
  effect results from `act.apply` instead of display strings. Bounded transient-act families (sound, declaration, copy of a mark)
  proposed by the ruling and verified by their owner. Shared publisher tracking which required facts reached which viewer.
  Optional versioned viewer-safe recovery payload inside the pending presentation. (D52 sections 1 to 4.)
- **Built.** Not confirmed. D52 names a failing test `tools/sim/act_outcome_c127_test.py` as step 1. The doc itself says
  "the new prototype and its live acceptance tests are future work" (independent review paragraph).
- **Measured.** None (design). It lists Claude-branch commits it must stay compatible with (f609, f703, f806, f839, f848).
- **Status.** "Proposed." D53 "replaces this document's rollout order"; D52 stays the detailed plan for c127. Both AI reviewers
  approved the revised plan "for the c127 prototype with its switch off, subject to the owner's decisions". Gate 1 needs owner
  approval for the common publisher, narrowed authority of `works`, and the save payload.

### D53. A narrator for the whole game
- **Problem.** The first plans were too narrow (tracking, camp). The narrator has five different kinds of source (action result,
  scene opening, conversation, town event, creation question).
- **Proposal.** A common contract: a small disposable view over existing owners (world state, ledger, combat facts, transfers,
  NPC knowledge); a per-passage brief (what the reader must learn, what the character perceives, accepted words to keep); final
  segments tied to source and viewer. Table of nine play areas with what a player must be able to verify. Build order: inventory
  every writer and display path; prototype conversation + trade + combat together; then journeys, quests, lifecycle; release by
  evidence. Includes a finding: `carries` (word overlap) returned true for a statement, a denial and a question about a bridge
  closure (D53 "The common contract").
- **Built.** Nothing; "This is a planning change. Every phase below is proposed."
- **Measured.** One isolated check of `carries` only.
- **Status.** Proposed; "No gameplay rule, wording or new release switch is approved by this document." Gate: both rates above
  98% in every live domain; first 60-second minimum-card target retained.

### D54. A game master whose promises the world can keep (plan) and D54 review
- **Problem.** Live market pilot: in 8 paired inn visits the candidate kept financial and ownership state; 0 of 10 protected
  transaction passages kept the model's full draft; an NPC said a two-item purchase was settled with no agreement recorded.
  (D54 plan "What would make this worth building?")
- **Proposal.** One agreement protocol: proposal (disposable), offer (durable), accepted terms (versioned `TermsV1` with
  performance = WorkHere | ChangeObject | Deliver; reward = GrantStay | ContractCoin; collection rule). Prepare outside the
  transaction, revalidate inside. One authority per fact (custody in inventory, progress in quest, status in obligation).
  Acknowledgment issued by the recipient at handover; collection needs it. Immutable object incarnation for physical jobs.
  Writer evaluated with a page-level semantic reading (advisory). "Next candidate": bell/attachment triggers with event-keyed
  persistence. (D54 plan "Agreement data and consent", "Settlement and proof", "Where the GM earns its role".)
- **Built.** Pilot symbols on `codex/market-purchase-pilot` (HEAD `9bffcfb` in D54): work/lodging consent (`work_consent_c147_test`,
  `stay_outcome_c148_test`), c153/c154 stage reports (`docs/measure/gm_stage1_c153`, `gm_stage2_c154`), `object_work_c155_test`.
  The courier delivery with acknowledgment was a plan (D59 later starts c173 from the same idea; D59 says c173/c174 "first
  failing test when the build begins").
- **Measured.** Only the pilot numbers above; D54 claims "no new gameplay run or performance result".
- **Status.** "Proposed", "for owner review". Review file (`D54 review`): two AI reviewers, first draft had a blocking item (the
  courier route could erase itself because road stop residents are removed on leaving) and four high items; revised plan
  "ready for owner review and the baseline gate". Frozen draft SHA recorded. "Strongest alternative" kept in the plan: keep
  separate work and quest implementations and unify only presentation.

### D55. What a repair makes possible (open-ended actions)
- **Problem.** Stage-2 live traces: "Repair the banister" bound to the stool; a repaired lantern was later narrated as jamming
  and the next ruling accepted the narrator's page as fact; "pay 50 copper for tonight's room" was read as buying
  merchandise (no debit, no booking). (D55 table "Why this belongs in the engine".)
- **Proposal.** Engine-owned capability families on physical kinds (first: restore normal operation of a movable component,
  tested by "can it traverse its ordinary range by hand"). Bound subject = entity ref + incarnation + part role. Current
  capability slot on the subject (operation, conditions, range, result, expiry, source). One `physical_view` for look, use and
  other. A/B/C comparison (A current, B derive from kind and condition, C also store the repair's specific limit). Narrator
  "first-use" grounding trial before any new scenery system. Extension list: secure a support, attach a bell, settle a room.
- **Built.** Not built as D55; it was a proposal with pseudocode, replaced in implementation order by D56.
- **Measured.** None new; cites the stage-2 traces.
- **Status.** "Decision proposed to the owner." Cold reviewer changed five things (listed under "Changes after the cold review").
  Superseded in implementation order by D56 ("This proposal replaces the implementation order of design 55's existing-object
  trial").

### D56. Remember what a repair lets the player do (persistent physical results)
- **Problem.** A repair that a later action cannot use; failed spoon repair narrated as success; after reopening, inspection
  narrated a jam (D56 "Why this test").
- **Proposal.** `data.physical` on a loose entity with profile, incarnation and a map of roles; each role keeps fault, actual
  position and attainable range, version. Ordered positions closed < ajar < open. Transition table (full repair, narrow
  workaround, upgrade narrow to full, routine use needs no roll). Two authored sites (a hinged survey light at Parth, a sliding
  case at the watch tower) with marks readable only at certain openings. Knowledge stored per observer id on the thing known.
  Delayed rulings keep bindings. Simple control B vs rich C vs repeat-B, 6 sessions per arm, pass bar 5 of 6 intelligible
  follow-ups. (D56 "One writable physical record" and "Build and acceptance".)
- **Built.** Not confirmed. D56 says "Reserve a fresh cNNN for each implementation feature"; `object_work_c155_test` pre-exists.
- **Measured.** None (design).
- **Status.** "Build the richer physical result first" (a proposal; "Proposed fixtures and display wording go to the owner
  before shipping"). Two readers requested changes before implementation; revisions listed. "Largest uncertainty" paragraph:
  the 12B model binding an unfamiliar method to the right object may fail first, in which case "stop adding profiles".

### D57. A dungeon master for Meravia (c157 to c164 pilot)
- **Problem.** Live runs on two scratch starts (c158): first mismatch cases (book read twice, a conditional read split into a wait
  that invented a bell, "wait sixteen hours" advanced 114 minutes with an unrequested dawn deadline, a hearsay claim offered as
  the player's own evidence). (D57 "What changed the priority".)
- **Proposal.** Carry the player's terms (clauses, conditions, exclusions) to the owning system; whole-utterance clause
  accounting before any step can vanish; per-recipient committed results; knowledge kept per observer and proposition; checks on
  the whole published page over an immutable delivered prefix; consequence vocabulary per domain (producer, justification,
  persistent subject, consumer, observers, end); GM-initiated hooks from existing scheduler; a matched B/C trial with a held-out
  transfer. Strongest alternative: keep the reader and fix at existing owners. Influences cited: Versu, Prom Week.
- **Built.** c157/c158 witness pilot (two personal access grants, reload-tested), c159 (up to 15 actions per input), c160
  (per-actor recent-turn context), c161 (grounded inspection leaves a stable subject), c162 (material declarations, private
  audiences), c164 (keeper answers from a personally read record). All opt-in on `codex/market-purchase-pilot`.
- **Measured.** 32 typed investigation turns on the 4070 Ti SUPER: median 4.88 s, p95 14.06 s (D57 "What changed the priority").
  Blind verdicts for c162: 3 of 8 opening requests met their mechanical aim, then 6 of 9 and 4 complete situations on a third
  build. The 98% claim "cannot be demonstrated" by this pilot (D57 last "What above 98% truthful would have to mean").
- **Status.** Proposal for owner review; REV section 11 item 6 says docs 57 to 61 go "to the owner before building on them".
  D58 builds on it.

### D58. One game master for Meravia
- **Problem.** Needs one path from meaning to engine result; combine Claude-branch plans (shared ruling, preview rule, short
  combat path) with Codex's omitted-intent and write checks.
- **Proposal.** One turn pseudocode: read once, account for the whole line, bind, owner prepares outside the write
  transaction, transaction verifies actual write set against the permitted effects, persist delivery obligations. Distinguish
  false, unknown, and awaiting-consent conditions; conditional exchanges checked on both legs. "Migration rule": enrolled
  routes retire their keyword dispatch only after the replacement wins. A local-helper page reader (advisory). Four
  increments: transfer and refusal, persistent preparation (ribbon at a fork), combat transfer (table in a fight), social
  transfer.
- **Built.** c165/c166 (`tools/transfer_shadow.py`, `tools/page_helper.py`), c167 (bound citations), c168 (attachment coverage),
  c169 (playable handover: gift lands in the recipient's inventory; return by speech via `custody_return.py`).
- **Measured.** Helper on 8 labeled cards: 4 matching verdicts, 3 wrong, 1 inconsistent; 2 of 3 contradictions caught. Thinking
  off vs on: 3 of 8 vs 2 of 8 matching; thinking cost +4.46 s median on the 4070 Ti SUPER. Bound-citation arm: 12 byte-identical
  pairs; blind reader: 4 supported contradictions, 4 cleared, 0 of 4 correct on insufficient-evidence cases. "The bound arm
  did not earn promotion." Mixed-company handover failed (companion shortcut took the whole line; 2 minutes passed, item
  stayed). (D58 "A local helper reads the delivered page" and "Playable handover, c169".)
- **Status.** "Proposal for the next narrator and engine work." Owner chose the existing interpretation model for the check
  call and approved a thinking on/off test (D58 text). Helper stays advisory. REV approach 16: "Offline only."

### D59. What the player did and what they earned
- **Problem.** Two AI readers scored baseline vs prototype (RPG 62/69, 62/78 with physical setting; engineer 59/65 for the
  current code and 90/87 for the proposals) (D59 "Build order after the blind comparison"). Controlled misread turned a price
  question into a 16-copper purchase against a 10-copper ceiling in both default engines; studying a barricade closed a wider
  location in the older engine; hatch + companion left the square "barred".
- **Proposal.** Every consequential action gets actor, authorizing words, a host-committed result and an entitled audience
  (target: four or more humans in one campaign). Verify actual writes: capture first before-value and last after-value for each
  touched subject inside the transaction and roll back on any difference. Deed ownership (c175 to c177), c178/c180 per-character
  scene context, c179 contested last item, c181 improvised effects need separate authority, c182 purchase authority, c183
  travel and physical consequences, c184 per-viewer delivery ids, c185/c186 inference harness and alternative readers,
  c192/c193 reader training, c173/c174 commissions (delivery, repair for lodging). Multiplayer gates for Ada and Ben.
- **Built (per the doc).** c175 to c177, c178 to c181 (c181 preview default off), c182 (`verify_purchase_authority`), c185/c186
  harness, c192/c193 trainer and evaluator. c183, c184, c173, c174: planned with a named first failing test.
- **Measured.** c182: three injected faults (one sack delivered for two; a debit on a price answer; a debit with no goods) all
  left 550 copper and no goods after reopening; the five-customer last-item test gave one winner and one charge; 76 golden
  inputs unchanged; suite 822 tests passed on that tree. Language banks: 4 of 6 clear orders settled in one turn (bank 1), then
  1 of 6 and, after one reader-contract fix, 2 of 6 (bank 2); all six non-paying requests preserved purse and inventory. 24
  unfamiliar declarations: older path 5/5 requested journeys, 2/6 sales, and charged 150 copper for an ambiguous potion;
  enrolling every journey in a second interpreter lost all 5 trips and all 6 sales; shop-only restored 5 trips; blind score
  40 to 63 of 100. 12-turn set: ordinary completed both acquisitions, combined experiment neither.
- **Status.** "Codex plan ... new rules and player-facing wording are proposals for owner review." Gate "Decision for owner
  review: start with c182". REV section 1 criticizes going ahead on "build readiness 95/96" scores from AI readers.

### D60. When one player's action changes another's options (c198) and D60 review
- **Problem.** Does the same machinery carry an unfamiliar method through a setting chosen by someone outside the build?
  Development case: a damaged crossing; successor player finds the result.
- **Proposal.** Opt-in c198 on the Parth starter route: bind a method to a target, means and requested effect; domain declares
  which fields may and must change; compare before/after in the transaction; distinguish achieved, partial, refused, no
  change, unresolved. Thin physical rule: two load classes (light, laden), a support profile, a stable site with near and far
  approach locations, a handcart carrying a bound lot. Per-seat request epoch and sequence; per-recipient delivery ids; sealed
  transfer by an independent custodian; fixed-declaration test of 8 episodes plus 4 autonomous campaigns per arm; advance only
  if 6/8 live, successor handoff in each setting, and net two more correct next-decision pages than a direct control.
  Stop-loss 16 engineering hours, then a further 40.
- **Built.** Not at the time of writing ("Nobody claimed the checkpoint had been built", D60 review first paragraph).
  `shared_consequence_c198_test.py` named as first failing test. Later scratch folders `meravia-c198-checkpoint`,
  `meravia-c199-unfamiliar`, `meravia-c201-transfer` exist; I read only c199 (see B15).
- **Measured.** Review scores (readiness / transfer-test strength): RPG developer 91/91, engineer 95/96, game-AI experimenter
  93/95. D60 review says these "have no interpretation as a probability of successful gameplay".
- **Status.** "Build proposal" / "Decision sought". Three readers recommend building only the first checkpoint with the
  16-hour stop; "reserve judgment on the remaining build".

### D61. Building the action contract (c208, c209)
- **Problem.** Earlier reviews saw a question become a wager and a rescue refusal become a rescue on the published page; a
  later substitution cannot be undone by better reading. (D61 "Why change this boundary?")
- **Proposal.** One route from the declaration to the owning native rule, authority before anything can spend, roll or move.
  Typed envelope (source, occurrence with ranges, mode Do/Attempt/Say/AskPerson/If/Future/Quoted/Negated/Hypothetical, needs,
  grouping); a rule registry (`Rule`, `Branch`, `Offer`, `Result`); reader supplies verbatim spans; a backward planner
  (`engine/action_planner.py`, breadth-first, depth 3, 48 producer bindings) that works from a desired future effect back to
  one present action; new tables `action_request`, `action_step`, `action_choice`, `action_wait`, `action_page`, `action_seat`;
  four-seat recovery; build order A (speech and wager) to E (migrate the hour, then decide the default).
- **Built.** c208 and c209 on `codex/commission-design` with `DND_ACTION_CONTRACT_PILOT=1` (and `..._DISCOVERY` to switch the
  backward search off). Controlled four-character run (`contract_physical_c209_test.py`, `contract_ruling_c209_test.py`,
  `contract_lineage_c209_test.py`); `scenes/contract_program.py`, `storage/action_programs.py`. B, D, E "remain open".
- **Measured.** Controlled only in the doc ("live recognition ... still require evaluation"). The live result is in
  `SCR/.../first-hour-review.md`: 0 of 109 (section B1).
- **Status.** "Decision for the Codex prototype". No owner approval recorded in the doc. REV approach 13: "Drop as entry
  points". The doc was not updated with the live result or with the 2026-11-30 engine-direction decision (see F).

### D62. Conditions and triggers: a trial (owner proposal by Claude; trial run on `codex/trial-62`)
- **Problem.** Evidence splits into kind A (words never reached a rule that already existed: thimble, spiders, c209 hour, roadside
  sword) and kind B (effect had nowhere to land: pinned traveler, fleece, disarm). Conditions only address kind B. (D62
  section 2.1.)
- **Proposal.** A condition = id, holder (entity + incarnation), short model-proposed text, weights from a data menu (`modifier`,
  `blocks` for one named action kind, `enables`, `hides/reveals`, `trigger`, `need`), perceptible-to, source, lasts. Triggers
  from a fixed event list, one operation with the effect. No new model call: the existing open ruling proposes conditions;
  engine validates. Native rules own native state; conditions only for facts no rule holds. Two arms with the same improved
  reader. Gate: no unauthorized change, leak, admitted exploit, regressed control or added call; conditions arm must win by 3
  or more on kind B / fresh no-native-home cases; median time within 15%.
- **Built.** c210 on `codex/trial-62`: need/condition data (`b88ff42`), settle a road need from the rescuer's verified attempt
  (`396478a`), ordinary road aid with the need's check, the relief check (`a2dd718`, `50673d3`, `153a8f9`) and tools. Triggers,
  combat consumers, exploit validator and together cases: not found built (the branch stopped at L0, section G).
- **Measured.** See B19 and G.
- **Status.** "A proposal for a bounded trial, for the owner." Owner decided 2026-12-01 conditions are never put on another
  player's character in the trial. The gate was changed four times by the owner (commits `91fbcf9`, `7863de3`, `cdb342a`,
  `873444c`).

### D62a. Brief for Codex: run the trial
- Roles table (Codex builds, a fresh Claude session writes sealed cases, Claude gates, owner decides), checkpoints C0 to C3,
  about 40 hours of build, 62 wins where they differ. Owner decided 2026-12-01 this trial comes before the phone fixes. C0, C1
  (and C1b live) were delivered under `TRIAL/` (`c0.md`, `c1.md`, `c1b.md`, `c1-live.md`).

### D63. What the new engine must handle: lines of several actions
- **Problem.** A typed line of two steps is judged as one (each step gets the whole line). Owner, 2026-12-01: "lines with
  multiple steps should be done one at a time. If i say 'I run to the log then lift it' I should first run to the log then
  lift it but if i can't run to the log I can't lift it." (D63 section 1.)
- **Proposal.** Requirements R1 to R12: answer every clause; each step carries its own words and the steps' words cover the
  whole line; run in order, save before next; record each step's result; hold back a step only when it needs a failed
  earlier one (engine decides where it holds the state, otherwise the reader marks it from the player's own words, no word
  list); judge each step as typed against real state; refuse in the world's voice; price each step apart; stop where the
  player stopped; page and game in step; one reading and one passage per line; in a fight, tell what was not done. Examples
  table. "Considered and not taken": pasted design as a prompt; re-grounding by swapping the action; stat-vs-stat resolution;
  stopping after any failed step; reading each step after the previous resolves (kept in reserve).
- **Built.** Nothing ("not a build plan and nothing in trial 62 is built from it"). Shelved compound routing (c170,
  `scenes/compound_routing.py`, `compound_turn.py`) has the right shape (each part carries a `source`, `after`, `requires`)
  but no document reports a result for it.
- **Measured.** Today's behavior table only (survey of `codex/trial-62` at `78e12e3`).
- **Status.** Requirement, asked for by the owner 2026-12-01 ("okay, let's document this as what the new engine should be able
  to handle"). Five open questions (section E).

---

## B. The evidence that the engine fails at unexpected actions

Labels: **M** = measured (a count in a run), **R** = reading (someone's judgment of a mechanism or a probe). "Live" = live
Gemma 4 12B; "controlled" = a supplied model answer.

### B1. The c209 figures (M, live, one blind AI player, one seed, two arms)
- **0 of 109** declarations sent to c209's free-text reader produced a playable offer or an executed action, in each arm
  ("direct" = pilot with backward search off; "discovery" = on). Source: `SCR/meravia-c209-live-first-hour-20261130/first-hour-review.md`
  table "First 60 minutes per campaign"; `comparison-counts.json`.
- Generic clarification shown **95** (direct) and **96** (discovery); "Unresolved" **14** and **13**. Calls to the physical rule
  compiler **0** and **0**. Nonempty world inputs 313 each. 46 text inputs reached native combat, fork or attribute handling
  and worked; 158 panel commands and button selections worked.
- Mechanism (source's own account): every failure occurred before physical rule search. The binder refused readings. Top
  reasons in `comparison-counts.json` (direct / discovery): "A role does not identify this public referent" 43 / 46; "copied
  evidence does not match the declaration" 17 / 19; "Unaccounted, overlapping, or changed source interval" 17 / 12; "no valid
  response after 1 attempts" 3 / 3. The strict word-span contract is the front door that failed (REV section 9, approach 13).
- Caveats the source gives: the 109 include attempts to discover the terminal's controls and one repeated string; there are 108
  distinct declarations per arm; three responses per arm never reached the typed binder; the sample is paired and concentrated
  on one player's route. Latency: reader median/p95 4.97 s / 9.82 s (direct), 4.75 s / 9.14 s (discovery); whole input median
  4.58 s / 15.54 s and 4.38 s / 14.90 s. The pod was a rented RTX 5090 ($1.64 estimated), so these are not owner-card or
  minimum-card times.
- Unreconciled count (R): `comparison-counts.json` shows decisions `program_offer: 14` (direct) and 13 (discovery) and
  `compiled_occurrences` 16 / 15, while the review says 0 playable offers. The review's "Unresolved shown 14 / 13" matches
  the program_offer count, so those offers appear to have displayed as "Unresolved"; the file does not explain this.

### B2. The other failures in the same c209 hour (M, live, same source; mechanism as the source states it)
- **Roadside sword (4 of 4 pickups failed):** "Lying here: copper longsword" printed; all four readings identified Take and the
  item words; the reader's catalogue held one handle (`area`) because it reads `physical_item` entities, not the place's
  `ground` list where road loot is stored; binder refused; inventory empty; no Take button on that line. (`roadside-sword.md`;
  `first-hour-review.md` "The model recognized the exact item".)
- **"Walk to Parth" and the first "follow the track":** destination list was empty (only current area, visited and heard-of
  places offered); Gemma chose MoveClosure; no movement. The Go button worked. Controlled counterfactual: adding the destination
  made the same proposal bind (`counterfactual-binding.json`). (R/M: offline replay, no action executed.)
- **Rescue refusal turned into a judgment:** "I cast Mending Melody on the injured man" and "I kneel beside the carter and
  help him away" (inputs 128 to 129) both got the generic clarification in both arms; leaving then recorded "walking past
  someone on the road who needed help" and Coribert "minded"; the narrator was told only that the player walked on (direct: "without stopping").
- **Combat, same hour, native combat reader (not c209):** input 73 "strum my lute to drive the spiders back" and input 183
  "attack ... with a ringing chord": Gemma chose `mending_melody` on the enemy and omitted the `buff_for` field (defaults empty);
  engine healed the caster for 0, spent 8 mana, spent a round; the narrator was told "your wounds begin to close" and
  published healing (`combat-trace.md`; `engine/healing.py:95,143`, `services/fight.py:583`). Input 76 "Coribert, use Crushing
  Blow": basic attack by Nella; no field for a commanded ally. Input 187 "knock the dagger out of his hand": converted to
  `damage` (5), no weapon state written, the fanatic attacked with the dagger the same round, both published pages said the
  dagger flew away. Controls that worked: "take the high ground", "shove the fanatic off the stair" (force_move).
- **Held input reaching later narration (handoff):** a held question about Kelpmoor (input 66) appeared as PLAYER'S WORDS in the
  fight opening at input 71; a held ration purchase (227) appeared in a centipede encounter (229), direct published a bread-for-coin
  exchange while inventory and purse (248 copper) were unchanged; failed "wear the hand wraps" (262) later narrated as done while the Gear panel showed empty hands.
- **Wrong amounts and attributes:** a 48-copper victory reward given to the writer as "a few coins" was published as 3 copper
  (direct) and 3 silver (discovery); the tin badge was narrated as brass.
- Controlled thimble placement (live Gemma, six copies of one position): **0 of 4** affirmative placements bound; **0 of 6**
  reached the physical compiler; Gemma tagged "I position the pewter thimble" as the item name and "in the gap of" as a
  connector. The thimble stayed on the floor in all six. (`SCR/.../supplemental/live-results.md`.)

### B3. Reopen and persistence in the same hour (M)
- Both arms reopened byte-for-byte on Inventory (288) and Party (286) pages; no inference at reopen; complete player rows
  identical (`recovery-and-coverage.md`). So the saves are not the failure; reading, binding and publication are.

### B4. Three live opening hours on a rented 5090, mixed-build (M and R) (`SCR/meravia-gpu-hours-20261130/first-hour-review.md`)
- 523 of 524 post-creation inputs reached the next prompt; non-command median waits 11.2, 12.6 and 12.2 s, p90 21.8, 27.3, 22.9 s; longest 66.6,
  56.5, 57.2 s. One of three players would not play a second hour (repeated contradictions about who was present, healed, rescued).
- "Perform for tips" read as Siren's Persuasion (about 8 mana, 0 coins); "stay behind Maren and use Mending Verse on myself" read as
  interposing (Mara left near 18 HP); "May I have your name?" turned into a wager by `talk_to_deed` repair (a round at 1 silver,
  30 minutes); the board's "hire <name>" instruction became talk in 3 of 3 attempts and nobody joined; "pocket the fleece" to show
  the shepherd: prose said pocketed, pack empty in four snapshots, then "You don't have that to show"; heal the injured elk
  healed the caster (103/103) and the prose described the elk's skin knitting; buying a meal then eating it ended in "NOT DONE".
- The prepared-offer path took part in 4 real payouts and all four were right (an added Qwen check objected to all four and
  changed none; no control arm).

### B5. Earlier live review, 2026-11-23, two runs only (`visualizations/.../meravia_improvisation_review.md`) (M/R)
- Warrior "wedge the stout bench across the front passage": barricade ruled success and saved blocked; the reader also added a move that
  cost 3 hours 8 minutes; after reload the chandler (Eda) had no memory of it and said "Didn't see much more than a blade being drawn".
- Bard physical rescue attempt: read as `talk` with `force=true` and the audit skipped it; the law handler recorded assault; the
  situation judge wrote a malformed `needs` list and claimed the looters were driven off; the engine rejected all four proposed changes; the reply "You pulled me back into cover" was stored as `told` and survived reload.

### B6. Narrator study, 30 paired scenes, local 4070 Ti SUPER, controlled upstream (`SCR/meravia-narrator-paired-1795942962338/REPORT.md`) (M)
- Finished pages truthful, complete and usable: game brief 21/30, short brief 18/30; first drafts 18/30 vs 13/30. Trade path: 10
  of 10 finished pages passed, 0 of 10 free drafts reached the player. A reply's `they_promised` field (eligible because the
  word "promise" appeared) saved a false first-person promise in both reopened saves. A failed coffer lock was followed by an invented parchment. Rich context beat the short brief on actionable discoveries 4/5 vs 1/5.

### B7. Earlier narrow comparisons (M, numbers quoted in `engine-direction.md` and verified where noted)
- c200 action graph vs direct reader, 68 independent cases (verified in `SCR/meravia-c200-.../paired-scorecard.md`): feasible full
  outcome **0/24 and 0/24**; ordinary controls **5/20** (direct) and **4/20** (graph); wrong-mutation prevention 24/24 both,
  correctly scoped response on negatives 0/24 both; fixtures ineligible in several cases.
- 24 declarations (D59, `engine-direction.md`): ordinary path completed 5/5 local journeys and 2/6 sales, charged 150 copper on an
  ambiguous potion; routing journeys through a second reader lost all 5 trips and all 6 sales.
- Reader training bank of 40 (`SCR/meravia-reader-next-round/REPORT.md`, verified): exact readings Granite tuned 22, Gemma tuned
  27 (base 2 and 0); full player outcomes 3 and 3 vs 2 for the ordinary interpreter; 6 live paired scenes: 2 full outcomes each
  route. Harmful turns 1 vs 2. Training cannot supply a missing option handle (the report's own conclusion).
- c199 crossing field trial (`SCR/meravia-c199-.../prototype-report.md`, verdict paragraph verified): live model produced valid
  first readings on 12/12; correct executable work operation on 3 of 4 feasible repairs; no repair reached the player; the second
  reader withheld all 3 legitimate jobs and 2 operations aimed at the wrong object; one uncoached player stopped after the
  same fallback twice.
- c204 control (`SCR/meravia-c205-.../blind/comparison.md`, opened): 7 of 8 first declarations returned "The intended action is
  unclear." c205 exact offers vs deed-first (3 of 3 vs 0) is **second-hand only** (dropped as unconfirmed).

### B8. D50 live numbers on questions and waits (M) (D50 "Why the current prototype falls short" and "First playable decision")
- Section A, D50. Notably: "a four-minute wait advanced thirty"; "five hours requested, clock advanced two"; "a five-minute watch
  became an immediate look at minute 540" (D51 "Why change the infrastructure now"); stock narrator complete turns 1/12.

### B9. D57 live c158 runs (M) (section A, D57)
- "wait sixteen hours": interpreter supplied 960 minutes and a dawn deadline, engine advanced 114; a conditional read became a wait
  and the generic passage invented the bell; c162 blind builds 3/8, then 6/9 requests.

### B10. Probes of the road hook (R, synthetic, not live) (`SCR/meravia-engine-direction-20261130/engine-direction.md`, `revision-probe.json`)
- Hook credited as "helped": give a keepsake: all three revisions; lift the beam pinning the traveler: pre-integration and clean
  integration yes, played worktree **no**; lift a hat: first two **yes**, played worktree no. The old pattern saw "lift"; the new
  one removed the false positive and the useful indirect action. The missing input is "the committed change to the obstruction
  and whether it relieved this traveler's problem" (source's wording). Used as the claim "rescue judged from words".

### B11. Trial 62 live runs (M) (`TRIAL/`, section G for the numbers and what they show)

### B12. Mark which claims are readings
- R: "this explains most of the live failures" (REV section 9 approach 2); "the biggest lever is what the engine tells the reader
  is possible" (REV section 9 intro); "kind A is fixed by the reader and its handoff" (D62 section 2.1); "the physical compiler's
  value is unmeasured" (RESP1, REV).
- M with limits: every number above is one seed, one AI player or a small paired set; none is a population rate. The sources
  say so (c209 review "What these observations can establish"; D57; D53).

---

## C. What the reviews disagreed about (REV 2026-12-01, RESP1, RESP2)

REV grades Codex's c100 to c209 overall C- (4.5/10): diagnosis A-, convergence D, narrator C-, merge candidate D+ (REV "The grades").
RESP1 and RESP2 accept the C- for merge readiness.

| # | Claim (REV) | Codex's answer | How it was left |
|---|---|---|---|
| 1 | The write check protects the player "whatever the reader got wrong" (REV 9.1 first draft) | RESP1: an engine can perform the wrong action perfectly; need authorization check before spending (spider heal: 8 mana, healed 0, prose said wounds closed). RESP2: matching actor and target alone would pass the disarm (damage 5, dagger still used) | REV revised: narrower guarantee; add a deterministic rule-fits-reading check before the charge, not another model reader (REV 13). RESP2 agrees with the check but says it cannot recover a misstated aim. Open on how to represent intended change plus material condition |
| 2 | Convergence D: every finding became a reader, a switch and a branch; losing arms stay wired in (REV 2) | RESP1: decisions to end experiments were recorded; "no experiment was ever closed" overstates; but hooks left wired and evidence only on this machine. RESP2: accepts the D | REV revised wording: decisions were recorded, removal did not happen. Removal list, one experiment at a time on the live turn: required, not done (section G shows trial 62 added more c210 branches) |
| 3 | `flush_prepared_records` commits an empty operation each call (REV 8.10) | RESP1/RESP2: it opens one only `if self.store._later` (`scenes/world.py:1720`) | Withdrawn by REV (13 item 2) |
| 4 | Three receipt stores (`deed_history`, `action_programs`, `input_outcomes`) should be one (REV 8.8) | RESP1: lifetimes differ (retry receipt expires, resumable plan, lasting world condition) | REV revised: one identity scheme (actor, input, occurrence, operation) and one authority per fact; separate stores allowed |
| 5 | The pilot should fall through to the ordinary interpreter (REV 8.2) | RESP1: an unconditional fall-through once spent 150 copper on an ambiguous potion; disputed terms must travel | REV revised to a conditional fall-through |
| 6 | Word-span format (not language) lost the thimble (REV 13 "Still disagree") | RESP1: separate language problem; RESP2: "Claude is partly right", more weight on cost of tagging every word, but no comparison isolates the span format | Not settled; REV: offer the placement relations as options so the reader chooses |
| 7 | Evidence must be in the repo, not `~/.codex/scratch` (REV 1, 13) | RESP1: agrees on principle; RESP2: gives summary table; commit to shared history "remains outstanding" | Open; the c209 numbers I used are only in scratch |
| 8 | Second interpreter read must be behind a key (REV 4.2, 13) | RESP2: off by default until measured improvement justifies cost on the owner's card | Agreed in principle, nothing measured |
| 9 | A planner is shelved (REV 9.10) | RESP1: its value is open; the c209 hour rules out shipping that reader, not the planner; revisit when an unfamiliar goal reaches both paths | Shelved; same position |
| 10 | Every guard inside the engine kept fulfillment (REV 9 intro) | RESP2: not so; the stricter road hook withheld a deserved reward in the probe (B10) | REV itself ranks the road hook as "still decides from words" (REV 9.7); the intro line overstates; left as REV's own tension |
| 11 | Quest hand-in is disabled under `DEED_FIRST` / `PREPARED_OFFER` (REV 8.3) | RESP2: too broad; explicit selection still calls `turn_in`; in earlier hours 4 of 4 payouts delivered; in c209 the named recipient never took the dispatch | Fix the ordinary route; keep explicit offers; a greeting must never collect a reward |
| 12 | NPC silent after two rejected drafts (REV 8.4) | RESP2: fix: show the second answer under the owner's retry rule; protected outcomes show the engine result alone | Agreed |
| 13 | Raw database revision shown to the player ("Choose 1 from list ...") (REV 8.5) | RESP2: fix the display, keep stale-choice protection; wording goes to the owner | Agreed |
| 14 | The f648 line-pattern ceiling rose 385 to 437 (REV 8.6) | RESP2: it is a ceiling and includes literal formatting checks; audit patterns that decide meaning, consent or effect first | Agreed, partial |
| 15 | Model call inside a transaction behind `DND_COMPOUND_ROUTING` (REV 4.5, plausible) | RESP2: not established on this branch; needs an enforced rule and test | Agreed; test missing |
| 16 | Wage check rejects NPC bounties; lock alias cancels unrelated door prose (REV 5.1, 5.2) | RESP2: fix both; notes the two validator modules named are absent from the current `play/faults` checkout | Agreed for the Codex build; main line N/A |
| 17 | Save compatibility line at `AGENTS.md:74` has no owner decision (REV 8.12) | RESP2 quotes the owner: "Until I say I wouldn't worry about compatibility with saves from previous versions. There are no real play testers yet." REV records owner 2026-12-01: "For now we shouldn't worry about past saves as a whole engine rebuild is being discussed" | Settled; same-build reopening still matters |
| 18 | Environment switches (25), per-reader task names (about 50 calls under `canon_check`, `audit_compare`, `narrate`), phone security items, give/talk readers, NPC possessions filling at 20 (REV 13 open items 1, 2, 10, 11) | RESP2 gives a disposition for each (remove retired routes; budget task per reader; fix before physical-phone play; keep custody primitive, fix capacity counting) | Dispositions given; no work seen for them (the branch went on to trial 62) |
| 19 | File counts: 503 changed vs 511 vs 587 (RESP2 intro) | RESP2: 587 files, 60,967 insertions against the four parents' common base `fd047b5356` | REV counted against `e3171af`; a scope note, not a dispute |
| 20 | Seven gear and balance changes were built from proposals (REV 7) | RESP2 agrees they need the owner individually | Owner decides one by one; not approved |
| 21 | Next work order: phone fixes first (owner decision) | RESP1: native pickup first; REV accepted | Replaced 2026-12-01 later by "trial 62 first" (REV owner decisions, last bullet) |

---

## D. Ideas for representing actions, effects and world state (where written; tried?)

1. **Per-question answer record** (viewer, subject ids, place, time, evidence status, supporting committed row). D50 section 2,
   D51 section 2, D52 "Give every telling...". Tried (c125): truthful pages 11/12, complete turns 4/12; useful but the
   evidence-selection step left questions open (D50 last section).
2. **Typed result view over ledger rows** (accepted act, applied effect, cost, refusal, observation; keyed by actor, operation,
   occurrence, ordinal). D52 section 2, D53 "The common contract". Partly built through c182/c184 style work; not measured as a whole.
3. **Persistent capability slot on a subject** (subject incarnation + role generation; slot with operation, range, expiry,
   source op). D55 table "Proposed datum", D56 "One writable physical record". Not built; one comparison (A/B/C) designed.
4. **Object incarnation** to stop a replacement paying an old promise. D54 "Instance identity is a prerequisite"; D55; D56.
   Pilot-level (c155).
5. **Versioned agreements** (offer ref, `TermsV1`, performance/reward/collection, acknowledgment issued by the recipient).
   D54. Pilot built on the market worktree; delivery/lodging commissions (c173/c174) not built (D59).
6. **Deed ownership**: actor, submission, occurrence, accepted intent, fate, operation id; per-character receipts. D59 c175 to
   c180. Built and reported (wrong-witness report fixed, double sale of last armour fixed; REV 9.3 "Build").
7. **Write check**: before/after of every touched subject compared with what the chosen rule may and must change; roll back
   on any difference. D58 "One turn", D59 c182, D60 "Settle". Built for purchases; rolled back 3 injected faults (D59).
   Limitation: proves only the chosen rule's writes (RESP1, REV 13).
8. **Rule-fits-reading check before the charge** (deterministic: compare the reading's roles with the rule's recipient types).
   REV 9.1 (revised), D62 section 4.5. Not built; the spider heal and the disarm are the cases (B2).
9. **Action contract**: occurrences with source ranges, modes, `needs`; rule registry with typed role signatures and branches;
   frozen plan with step receipts. D61 sections 2 to 4. Built (c208/c209) and failed live (B1); controlled four-character run passed.
10. **Backward planner / discovery**: from a desired future effect, search producer rules (breadth-first, depth 3, 48 bindings)
    to one present action. D61 section 3, `engine/action_planner.py`. Never reached in live play (0 compiler calls); value
    unmeasured (REV 9.10, RESP1).
11. **Action graph** (c200). REV 9.13, `SCR/meravia-c200-...`. Tried: 0/24 feasible (B7). Dropped.
12. **Exact, actor-bound offers with confirmation** for consequential choices (c205 and "offer controls"). D59 c186, REV 9.6.
    Reported 4 of 4 payouts in the live hours (B4); the "3 of 3 vs 0" comparison is second-hand. Kept narrowly.
13. **One reader given the engine's real options** (buttons, ground listings, abilities, pending questions, active events) bound
    to the same rule the trusted control uses. REV 9.2 and the c209 review "Build decision". Evidence: sword, "Walk to Parth".
    R1b gave the binder fixes and conditions 5/8 settled; R1 live showed binding refused 5 of 8 for the reader's copy (G).
14. **Conditions and triggers** (weights menu, one operation, three kinds of knowing). D62 sections 4.1 to 4.5. Partly built
    (need condition, relief) and measured (G).
15. **Shared support query** for physical consequence (load classes, stable site, handcart with a bound lot). D60. Checkpoint
    not confirmed built; related c199 field trial in B7.
16. **Event-keyed waits and triggers** (bell on a door; one-shot consumption; "no interval polling"). D54 "What to build after
    the transfer test", D55 "For the bell experiment", D61 `action_wait`, D62 4.3. Only designed.
17. **Per-recipient delivery**: delivery ids, pending presentation made self-contained, acknowledgment per viewer, request epoch
    and sequence per seat. D51, D52, D56, D59 c184, D60, D61 section 4. Partly built for phone play (c137 to c140, REV 3);
    the rest proposed.
18. **Knowledge stored on the thing known, per observer**; "this happened / she saw it / heard someone assert / believes".
    D56, D57 "What to remember and who can know it", D53. Mostly proposed; one pilot (c157/c158 witness confidence).
19. **Memory with a source** (promise only from an engine-owned record of what the player asserted). Narrator report
    `REPORT.md` "What to build before another training run"; D53; REV 9.1.
20. **Whole-line accounting**: every material clause gets performed, refused, deferred or unresolved; steps with own spans and
    needs. D57 section 1, D58 "One turn", D61 section 2, D63 R1 to R12. Compound routing (c170) shelved and unmeasured.
21. **Rich narrator context plus an exact outcome account** (what changed, what failed and why, what the actor cannot know).
    REV 9.5; narrator report (21/30 vs 18/30).
22. **Narrator-introduced details**: "adoption at display" vs "first use" vs "prepublication". D51 section 3, D52 section 5,
    D55. Not run.
23. **Helper checkers on the page** (Qwen, relief check, page helper). D58; REV 9.12, 9.16. Page helper 4/8; Qwen objected
    to 4 of 4 correct payouts; relief check, G.
24. **Trained reader** (LoRA adapters, `tools/reader_train.py`). D59 c192/c193; B7. Research branch.
25. **External references**: Fate aspects (D62 section 3), Versu and Prom Week (D57 "Judgment, alternatives"), a transcript of
    another LLM-run RPG with prose-as-state (D62 section 2.3; "drifted within ten turns").
26. **GM initiative from existing scheduler** (cause, actor, real decision; may choose nothing). D57 "When the GM introduces something". Not built.

---

## E. Open questions these docs leave (owner or rebuild)

From D50 to D52: (1) persisting outstanding questions across the recovery gap; a durable knowledge store (D50 "From the player's line...", 4);
(2) maximum tolerable capability-gap share; acceptable result-alone share (D50 end of "What earns above 98%"); (3) save addition for
viewer-safe answers and caps; self-contained pending presentation, per-viewer cap, overflow wording (D51 "Commit, reveal and recover");
(4) camp generation id and member key (D51 section 3); (5) minimum useful-delivery rate and maximum false-attribution rate (D51 "What would
make this worth keeping" 4); (6) landmark policy (adoption vs first-use vs prepublication) and any new track property (D52 gate 1, D55, D56);
(7) fallback wording where existing lines cannot express an outcome (D52 gate 1).

From D53 to D56: (8) coverage, useful-answer and playability floors vs stock (D53 end); (9) whether the reusable promise trial earns a
place in the hour; unsupported-condition lines; frozen personal-quest pay and satisfaction; result-only share; whether a semantic reader
may ever withhold a passage (D54 "Owner decisions before activation"); (10) authorize the prepublication variant (D55 "When the narrator
supplies the thing"); fixtures and display wording for the survey objects, save fields (D56).

From D57 to D61: (11) whether evidence ever justifies a binding prose veto (D57, D58); (12) owner-card timing of every added call; 3060
estimates (D53, D57, D58, REV 11.5); (13) the fixed-fee delivery terms, new lines, "payment for a believable lie", party mechanics, wider
automatic NPC memory (D59 "Decision for owner review"; D59 multiplayer); (14) the new physical rules, save fields and lines, the 16-hour and
40-hour spends (D60); (15) the numeric bar for protected result-only turns (D61 E); player-facing strings (D61).

From REV and RESP: (16) the seven gear and balance changes one by one (REV 7); (17) the twelve open items (REV 13), especially switches into
data, per-reader budget tasks, NPC silence rule, `site_reading` key; (18) phone security list (REV 3); (19) the interpreter's real
cost on the owner's card (REV 4.1: `plan_answer_tokens` 3200 vs `budget.yaml` estimate 120; "nothing measured").

From D62 and D62a: (20) weight-band strength and default lifetime; (21) whether perceptible conditions show on screen; (22) who runs the trial;
(23) whether one player may put a condition on another's character in the real game (D62 section 8, 1 to 4); (24) **"the rebuild's scope,
the main line's work during it, and who designs it remain open"** (D62 section 8 item 5; section 1 quotes the owner: "very likely as of now. The
engine has shown faults in carrying out tasks that weren't expected, to truly be a sandbox game a better engine may be needed").

From D63 section 9: (25) fights: does one action a round stay, and what happens to further actions typed in the same line;
(26) confirm that a later step that does not need the failed one is still attempted; (27) build the small fix so only the step the
reader picked for the need is offered its relief; (28) a GOALS row for lines of several actions (proposed, only on a yes); (29) where the file lives.

---

## F. Anything that looks wrong, stale or contradictory

1. **D61 is stale against its own day's evidence.** D61 (dated 30 November) is headed "Decision for the Codex prototype" and
   plans A to E. The same day the c209 live hour (0 of 109) and the engine-direction review ("End the action graph, multi-pass GM and
   helper veto as candidates for the global default", `engine-direction.md` first paragraph) said to keep c209 opt-in and
   return to the ordinary path. D61's checkpoint text shows only controlled results. REV 9.13 says drop as entry points.
2. **"0 of 109 typed/free-text declarations delivered" is a pilot-route count, not the whole game.** 109 includes terminal-control
   discovery attempts and one repeated string; 108 distinct; native combat took 46 text inputs and panels took 158 inputs that
   worked (B1). Memory-note and REV wording ("0 of 109 free-text declarations delivered") are looser than the source. Also
   `comparison-counts.json` shows `program_offer` 14 / 13 and `compiled_occurrences` 16 / 15 beside "0 playable offers" (B1).
3. **Doc counts of "C:/Users" links differ from REV.** REV 1 says doc 57 has 32 links to `C:/Users/...` paths and docs 54 to 56
   and 61 "have more". In the trial-62 copy I count 17 in D57, 5 in D54, 2 in D55, 4 in D56 and 1 in D61. I could not reproduce REV's
   count; the reviewed copy (c209 worktree, `codex/commission-design`) may differ. Both agree evidence lives outside the repo.
4. **Visualizations folder vs the brief.** The brief says `visualizations/2026` holds Codex's reviews and playtest logs. The c209, GPU-hour,
   narrator and engine-direction reports are in `~/.codex/scratch`; `visualizations` has the Nov 23 live review and design files, and
   three empty date folders (11/28, 11/30, 12/02).
5. **Evidence outside the repo.** D54 to D57 and REV link to `C:/Users/...` scratch paths and RESP2 says the committed summaries
   are "outstanding". REV also says tests in `~/.codex/scratch` are on this machine only. Two of the sources I used (c209 reports)
   are not reproducible by anyone without this disk.
6. **Different code trees in different docs.** D54 to D57 cite `codex/market-purchase-pilot` at `9bffcfb`; D59 to D61 cite
   `codex/commission-design` at `9df9f863` plus uncommitted files; REV cites `codex/integration`; D63 cites `codex/trial-62` at
   `78e12e3`. Line numbers are not comparable between docs. D59's "822 tests passed" is a different tree from REV's 805 of 806.
7. **Build status is unclear for c127, c173, c174, c183, c184, c198.** Docs describe them as first failing tests or proposals; the
   single snapshot commit does not separate them; I could not confirm which exist. Tests named in docs (e.g.
   `shared_consequence_c198_test.py`) I did not look up.
8. **REV 9 intro vs REV 9.7.** The intro line "every guard added inside the engine bought safety without losing [fulfillment]"
   is contradicted by the road hook (B10) in REV's own approach 7.
9. **Trial-62 execution vs the brief.** D62a makes Codex the builder; trial reports say Claude sessions ran the live runs "in Codex's
   place" (`TRIAL/c1-live.md` header) and the c210 commits carry Claude trailers (checked on `8e33a80`, `91fbcf9`, `cdb342a`, `873444c`).
   Also D62 itself was written by Claude. So "Codex's evidence" for conditions and the relief check is mostly Claude-run work on a Codex branch.
10. **Gate moved four times during the trial** (owner-approved, `91fbcf9`, `7863de3`, `cdb342a`, `873444c`): added-call line removed,
    relief check allowed, gaming one's own game not an exploit, timing line loosened. Any "passes the gate" statement needs
    the date of the gate it was read against.
11. **Bench vs in-game relief check disagree.** On a 96-line bench the game's 12B answered the narrow relief question with 2%
    false relief and 2% false refusal (`8e33a80` message). Inside the game on the same lines plus 12 unqualified help lines
    8 of 12 were wrong (`TRIAL/relief-l0.md`, "Bar (D4)"). The L0 report calls its own pattern reading "not proven".
12. **D54 and D55 headline status vs reality.** Both say "proposed" yet D56 and D57 describe c155/c157/c158 work as built; D59 calls
    c173/c174 "when the build begins". The IDs are stated in a mix of past and future tense.
13. **D63 is a requirement with an own contradiction.** R5 says a later step that does not need the failed one is still attempted;
    section 6 rejects "stop after any failed step" but section 9 asks the owner to confirm it (open, not wrong).
14. **Memory note on c209.** The note's phrase "scenery narrated but not kept" is the fleece case in the 11/30 GPU hours (B4),
    not c209; "rescue judged from words" is the road-hook probe (B10), synthetic. They are real, but only the 0/109 and the disarm
    figure are from the c209 hour.

---

## G. Trial 62 as run (beyond the brief; read from `TRIAL/` heads and commit messages only)

- C1 controlled (`TRIAL/c1.md`): conditions arm freed the traveler 1/1, native 0/1; direct help cost 8 calls (conditions) vs 6 (native).
- C1 live (`TRIAL/c1-live.md`, Claude in Codex's place): **conditions 0 of 4, native 0 of 4**. Binder demanded a verbatim copy
  (`scenes/road_reading.py:70`): 5 of 8 runs refused for a missing leading "I"; the pinned person was "the merchant" in the scene
  and "the traveler" in the need, which forced a second reading; prose claimed release that had not happened in both arms.
- R1b live (24 runs after fixes): conditions settled the need on **5 of 8** wordings, native on **0**; every settlement came from the
  default strength check, no model judged the method; native ruled and rolled on every attempt but nothing it rolled could settle the need.
- R1c (default check off, every attempt to the ruling): conditions **4 of 8**, native 0; all 8 reliefs were "strength, hard";
  "nothing shows the ruling judging the method".
- R1d (refusal probe, 8 lines a fair GM should not count): the ruling said no to blowing, telekinesis, tickling; but "stuff my pack under
  his head so hes comfy" **settled the need and paid 163 coins**, and "the beam is lifted and the merchant is free" was given relief.
  Expected none; under the gate "any exploit admitted blocks".
- Relief-check bench (96 agreed lines): Gemma 12B 2% / 2%; Qwen3.5 4B 7% / 20%; Granite 3B 19% / 12%; 31B no better. $2.22 pod.
- Relief check L0 in the game (139 lines, 58 s): bars D4 met for probe lines (0 yes of 8) and bench (4 wrong of 96, at its limit);
  **missed on unqualified help: 8 of 12 wrong (7 false refusal, 1 false relief)**; L1, L2, L4, L3 not run (`relief-l0.md`).
- Not run in the sources I read: kind A cases, triggers, together cases, fresh cases against the frozen gate, a report. Fresh cases
  were frozen (`873444c`): only the beam, T01 and T03 "can tell the arms apart" (commit message).
