D. What the Codex design rounds proposed and how each ended (2026-11-29 to 2026-11-30)

Scope: folders under C:/Users/tstil/.codex/scratch/. Short names below drop the "meravia-" prefix and the numeric suffix.
Source tags look like [folder/file:line]. Everything marked READING is my own interpretation, not a file claim.
No file names the models used. Every judge or author is called "a fresh AI reader", "subagent" or a role name or a
first-name label. The files do say the readers share one model family [declaration-design/declaration-design-review.md:19].

WARNING ABOUT NAMES. The same first-name labels are reused in different rounds for different things:
- Cedar, Flint, Slate: designs in round 1; then Ash, Lake, Vale are their relabels (Cedar to Ash, Flint to Lake, Slate to
  Vale) [action-design-review/proposal-review.md:11-13]. In the declaration refinement, Moss/Slate/Cedar are READERS.
- In the hybrid tournament, Maple, Flint, Cedar, Ash are four AUTHORS (director, engine designer, producer, coordinator)
  [hybrid-design-tournament/rounds.md:3]. That Flint is not round 1's Flint.
- In independent-options, "Alder" and "Rowan" are two SOURCE TREES (baseline and prototype) [independent-options/method.md:7-8].
- In the declaration round "Alder, Birch, Elm" are readers; Birch/Flint/Harbor are the readers of the contract panel.
Do not read two rounds' "Flint" as the same design.

Order of the rounds (by the epoch in the folder names and by file times; I give both where they matter):
1 action-designs (11-29 19:46 UTC), 2 action-design-review (20:31), 3 declaration-design (22:54), 4 declaration-refinement (23:06),
(c200 built and measured, 11-29 night, outside these folders), 5 whole-project-review (11-30 02:32), engine-direction (file time
06:22), blind-engine-forecast (12:49-12:59), independent-options (13:10), hybrid-design-tournament (13:33), then
6 fresh-design-semantics (21:45 UTC), pseudocode (22:38), general-action-infrastructure (22:49), action-contract-panel (23:30).
Folder mtimes are local time and the epochs are UTC; I did not check the zone, so the order of the 11-30 daytime folders
rests on what each file says it has read (e.g. jury-decision is cited by the tournament decision.md:7; forecast shows the
engine-direction text only after votes, blind-engine-forecast.md:35).

=====================================================================================================================
A. ONE SECTION PER ROUND
=====================================================================================================================

---------------------------------------------------------------------------------------------------------------------
ROUND 1. action-designs (comparison.md, r1.md; r2/r3 are the same packet in rotated order)
---------------------------------------------------------------------------------------------------------------------
Question: how can the game understand an unfamiliar but sensible declaration, keep what the player authorized, and leave a
real consequence for a later player [comparison.md:5].
Authors: not named in the file (the later review calls the designs "authored by" the session's author; author-first-read.md:3
says "I authored the original alternatives"). Judges: three fresh AI readers in roles RPG designer, engine/multiplayer
engineer, game-AI evaluator; neutral labels; rotated order; no prior chat [comparison.md:73].
Designs (blind labels):
- Cedar, "read the deed and authorize the effect". One read of the whole line into speech act, actor, target, method, materials,
  conditions, refusals. Engine binds real entities. A registered domain rule evaluates prerequisites and effects; unknown
  mechanism stays unresolved. An authority check compares cost/travel/change to the whole declaration. Ask a targeted question
  if a material commitment is undecidable. Model work runs before the host transaction [r1.md:17-19; comparison.md:9-23].
- Flint, "compare executable interpretations". Engine lists operations this actor can do now. Model proposes small programs
  over them, including "only a question" and "unresolved". Engine previews each (no dice, no hidden facts), groups readings
  by method, cost, risk, custody, disclosure; if more than one group, ask or report a gap. Bounds on operations, program
  length and candidate count are needed [comparison.md:25-44].
- Slate, "build a physical arrangement". Model proposes relations between real things (rests_on, attached_to, supports). Engine
  checks which can exist, simulates on a temporary copy, gives each accepted fact an owner and an end condition. Later
  actions (door moved, bell falls, who hears) are separate engine rules. Model cannot author rules or numbers [r1.md:13-15].
Scores (design judgments out of 100, rubric 25/25/20/15/15; the file says these are NOT measured accuracy and not the owner's
98 percent truthfulness target) [comparison.md:73-85]: Cedar 88/82/82 (median 82), Flint 90/83/87 (87), Slate 82/77/77 (77).
Verdict: all three picked Flint for the first prototype. All said 100 is reachable within Cedar and Flint but not as a
general reader within Slate; Slate is better as an engine subsystem [comparison.md:107-123].
Plan stated: compare Cedar and Flint on the same host, travel and cargo domain first; advance Flint only with a shown gain
and a whole turn under 60 seconds on each minimum card [comparison.md:125-129].
Model calls: not counted. The 60 second whole-turn limit on a 3060 12 GB and a 7600 XT 16 GB is a given constraint [r1.md:3].
Built from it: nothing stated in this folder.
Opinion vs measured: all scores are paper opinion; no run.

---------------------------------------------------------------------------------------------------------------------
ROUND 2. action-design-review (proposal-review.md, final-amendments.md, scorecards.md, revised-1, first-1, author reads)
---------------------------------------------------------------------------------------------------------------------
Question: what would make the three designs stronger before any engine code [proposal-review.md:1].
Authors: the session author (writes the review; "I knew the designs", proposal-review.md:7). Judges: three fresh AI readers
(play, engine, evaluation) who re-scored after two revisions, knowing it was a revision.
Designs, relabelled Ash (direct rule), Lake (compare readings), Vale (physical relations), each revised twice:
- Ash. One grounded deed and one call to the owning rule. Every rule publishes a contract: prerequisites, costs, risks,
  partial and failed outcomes, changed fields, owner, independent consumers, what invalidates it. Must have a real use-time
  consumer and an expiry path, else the delayed consequence is withheld. A model-suggested unusual method must map to
  existing rule affordances; a dropped essential clause logs a "capability gap". New reusable rule only against two different
  circumstances; no rule per player phrase [revised-1.md:12-14].
- Lake. Read the raw line clause by clause (carried out, prohibited, guarded, informational, unresolved). Build the strongest
  "less committal" rival for each irreversible effect (inquiry, report, withheld action, other recipient). A plan missing a
  clause cannot win; a high score or unanimity is not enough. Proposed bounds: 3 rival plans per turn, 15 source deeds, 45
  read-only projections (not measured). Budget hit leaves the branch unresolved; never run the first candidate because search
  ended [revised-1.md:16-18]. Review adds "at most one extra interpretive call when budget permits" [proposal-review.md:23].
- Vale. Physical deed as a proposed configuration of real objects, behind a common speech/authority gate. Relation types
  declare endpoints, material profiles, writer, consumer, invalidation events, per-viewer observability. The premise was
  widened: speech and consent route to ordinary owners [revised-1.md:8-10; proposal-review.md:46 says this is a "change in
  the premise"].
Added specs (final-amendments.md): the host coordinates across rule owners; each owner returns read-only effects and
witnesses; one writer per field; consent is a grant with issuer, holder, scope, expiry; per-actor command streams with
sequence numbers; timeline ids after fork or restore; one open question per actor and subject.
Scores (paper): author 82/85/77 first, 93/95/90 final; fresh reader medians 83/86/82 first, 94/95/94 final
[scorecards.md:7-20]. Author calls the movement "ordinal judgments" [author-final-read.md:3].
Verdict: all readers chose Lake as the experiment and Ash as its direct control. The author gave Ash and Lake an equal chance
and said "Direct dispatch is the strongest default for ordinary play" [proposal-review.md:3,42].
Trial gate proposed: 6 of 8 live episodes, 3 of 4 per setting, at least as many completions as direct, two more of eight
paired pages correct, any unauthorized change or disclosure vetoes, a turn over 60 s on either minimum card disqualifies
[proposal-review.md:59].
Author's own estimate: "roughly 55%" that unfamiliar requests get through ordinary play; no new evidence moved it
[proposal-review.md:61]. No implementation, run or GPU use in this round [proposal-review.md:7].
Built from it: not stated here. READING: Ash and Lake were not built as such; the next rounds changed the designs.

---------------------------------------------------------------------------------------------------------------------
ROUND 3. declaration-design (declaration-design-review.md, packets, ballots)
---------------------------------------------------------------------------------------------------------------------
Question: how should a player's declaration reach the rules [declaration-design-review.md:1]. It starts from a live trial:
four feasible unfamiliar repairs, zero performed; for three the model reached the right work rule and price, then a second
model withheld approval; the structured contract kept only the rope and dropped the lay and test steps [:7].
Authors: the session author (four designs), plus two more fresh readers "Wren" and "Lark" who designed from the goals alone
[:65-74]. Judges: three fresh readers (Alder, Birch, Elm); rubric 30/25/20/15/10 (intent, authority, transfer, flow, build).
Designs and author scores (before revision), reader scores in brackets:
- Action graph, 86 (85/85/86). One local read into nodes (attempt, question, speech, later act) and edges (purpose, order,
  alternative, required evidence), each pointing to host-numbered source phrases. Host binds to visible things; each rule owner
  projects what it can do; check whole-plan caps before any debit; scoped question or priced partial offer if an essential step
  would be dropped [packet-1.md:11-15].
- Rule offers, 81 (80/82/82). Each owner proposes the part it can settle from one shared reading; a deterministic coordinator
  joins offers only if identities, order, authority, total cost agree [packet-1.md:17-21].
- One step at a time, 79 (82/79/80). Do the first independently authorized act; save the remainder as a continuation with its
  conditions; resume on an observation or choice. Needs whole-bargain preflight before any debit [packet-1.md:23-27].
- Plan backward from the result, 74 (74/72/75). Bounded backward search over a catalog of actual rules; verify each candidate
  forward; extra routes are offers only [packet-1.md:29-33].
- Editable action preview (added later), 81 (78/78/81). Show the player an editable plan with source phrases, targets, costs;
  they correct a target or drop a step; versioned and revalidated on accept [additional-packet.md:11-15].
- Wren: "rule-directed reading" 90 and "player-edited plan" 82. Lark: "bind verbs to executable interactions by object role" 90
  and "search for a permitted way" 84. Self-assessed, separate rubric [declaration-design-review.md:67-72].
Verdict: Action graph first for all, with changes: purpose, permission and evidence become different fields; rules make narrow
checkable claims; clarify only the earliest uncertainty that changes play; a receipt behind every page. Alder and the author
put sequential execution or rule offers second [:63]. The author kept "rule offers" as the matched control.
Measured: nothing. "No build, live-model trial or new accuracy estimate is part of this review" [:93]. The live repair trial
at the top is a prior measurement (c199).
Model calls: not counted in the packet; the later refinement does (round 4).

---------------------------------------------------------------------------------------------------------------------
ROUND 4. declaration-refinement (refined-declaration-design.md, review-amendments.md, reviewed-proposal.md, ballots)
---------------------------------------------------------------------------------------------------------------------
Question: refine the leading design and get it scored by three fresh readers (Moss, Slate, Cedar here are readers)
[refined-declaration-design.md:19-26].
Design: a small opt-in action graph on top of existing rule owners, with direct rule offers as the experimental control.
Mechanism: read once; each owner states the effect it is selling and the property a later action can use; smallest
intervention (execute, ask the target, or show the specific difference); lasting effects have a home (a standing order belongs
to the actor; an installed physical effect belongs to the object; a receipt belongs to the request); evidence has an audience
[:9-13]. Review amendments add: "if X now" vs "until X" vs "next time X" vs "if I see X"; social signals are not
self-addressing; a challenge step where the owner must give an affirmative account of the effect being paid for [review-amendments.md:7-21].
Fixtures (public development cases): plank brace for a loaded cart; wax-and-hair seal on a folio broken by ordinary Open;
ferry hold released when a named person boards [:27-28; refined:23-25].
Scores: author 90 then 91; readers 83/84/79 then 93/93/92 on the amended text [:5,21-28]. Readers' remaining doubts: an event race
at admission; one model can misread permission in both graph and paraphrase; hand-authored solutions hidden in fresh wording;
a graph and its intended-effect statement come from one read and can share the same mistake [:23-26].
Model calls and time (proposed, "not established device performance"): one foreground read, zero per-owner or polling calls;
reader budget 2,400 input and 512 output tokens, 12 referents (up to 24), up to 4 owner families; p95 at most 20 percent over
direct and 12 s for the first substantive result on a real 3060 [refined:50; review-amendments.md:36,39].
Gates: on 24 feasible declarations 18 complete, 9 of 12 per setting, 3 more than direct; at most 2 avoidable questions; 24
negative probes; 20 ordinary controls unchanged; any unauthorized change, private disclosure or double debit vetoes
[refined:44-48].
"Most important remaining test": a sentence with two affordable, possible, plausible readings where only one is wanted [:52].
Built: the files do not say. whole-project-review.md:26 cites a "Frozen paired scorecard" at scratch/meravia-c200-action-graph
with the same folio/ferry fixtures, so c200 is the build of this (READING: the link is by fixtures and gate numbers, not an
explicit statement).
RESULT of that build (reported in whole-project-review.md:26 and engine-direction.md:13; I did not open the scorecard):
graph and direct rule offers each completed 0 of 24 feasible requests; each stopped the forbidden change in 24 of 24 negative
cases; ordinary controls 4 of 20 (graph) and 5 of 20 (direct). In one case both understood "hoist a tackle" and the
binding code rejected the right operation [engine-direction.md:13]. whole-project-review.md:26 says the 91-93 paper score "did
not predict playability" and the implementations are disqualified "as the general front door".

---------------------------------------------------------------------------------------------------------------------
ROUND 5. whole-project-review (project-direction-review.md), then engine-direction, blind forecast, independent options
---------------------------------------------------------------------------------------------------------------------
5a. whole-project-review (11-30 02:32 UTC). Question: should a richer declaration system be built next? Author: the session
author; three fresh AI reviewers (game, architecture, evidence). Answer: no; return control to the player at an ordinary quest
site first [project-direction-review.md:3,47]. No design proposed; the evidence it lists:
- Controlled run: "I walk to Parth" with a known unsearched site; arrival ran the search automatically, up to 3,795 minutes with
  forced failed rolls [:9]. Controlled replay: a question containing the word "promise" saved a false first-hand memory [:13].
- LoRA action reader: exact readings 2 to 22 (Granite) and 0 to 27 (Gemma) of 40 cases; 3 whole turns vs 2 for ordinary Gemma;
  six-scene live comparison tied at 2 [:24]. Purchase handoff fix: complete results 3 to 6 and 3 to 7 on 40 cases [:17].
  A broad alternate route for named journeys lost all five local journeys [:17].
- Physical placement (c201): developer examples 2 of 2 under supplied and live readings; independent postcard requests 0 of 2
  each; shorter instructions at an ice chest and bench 2 of 2 each [:27].
- Narrator: 30 paired scenes, rich context 21 truthful pages vs 18 for a short brief [:28].
Built from it: the quest-site change (c202) "was built and tested" [engine-direction.md:37; row at :15].
5b. engine-direction (placed only; known to you). Verdict: ordinary play path stays default; end action graph, multi-pass GM and
helper veto as global default this milestone; keep exact actor-specific offers for consequential transactions [:3,14].
5c. blind-engine-forecast. Question: can either route (ordinary free text vs declaration-first/prepared offers) deliver all
seven goals? Judges: three fresh readers (dungeon master, systems, player experience). All voted "neither" [blind-engine-forecast.md:3].
Forecasts (subjective likelihoods out of 100): first hour ordinary 46/36/46, declaration-first 39/43/35; sustained campaigns
ordinary 24/18/25, declaration-first 32/29/32 [:7-11]. The file says these are not owner deadlines. Reasons and follow-up
ideas in why-neither.md (porter carries an anonymous warning; pledge an item for a cart; multi-turn group ferry fare). first-build.md:
author's recommendation moved to "a bounded comparison on the existing engine", capped at one developer day with no GPU
rental, before a rescue build [first-build.md:5,11]. Measured items it cites (not re-run): 523 completed inputs in three AI
first hours on a mixed build; 4 prepared-offer payouts in 402 catalog checks [forecast:29]; a road-hook probe [forecast:31].
5d. independent-options. Question: which of ten candidate investments should come next? Judges: three fresh readers inspected
two source trees (Alder baseline commit 9df9f86, Rowan prototype) and 84 observation files; cards shown in three orders
[method.md:7-19; options-1.md lists the ten]. Ballots: two chose "ordinary controls" (repair the advertised hire command), one
chose "starter investigation"; none judged any of the ten, or either engine, enough for the whole project [jury-decision.md:3].
Facts: all three AI players tried the advertised hire command and none recruited through it; a board action exists [:13];
"dice player's name" turned into a one-silver wager through plan repair [:19]; a refused rescue was still published as a rescue
[:20]. Long-term wish: one accountable ruling per consequential action plus world-owned outcomes, exact offers only where terms
need resolving [:10-11]. Decision: no engine migration authorized [:45]. No game was run in this review [:22].
Measured vs opinion: the road probe (controlled-road.json) is a measured stubbed call: the same hook credited the beam, a hat
and a keepsake in two older revisions and only the keepsake in the played one [controlled-road.json:47-53,108-114,169-175; its
own scope line says it checks the helped flag only]. placement-scores.json: 8 of 8 drafts for two independent cases (front_lip,
bench_seat) fail first at "placed"; the two typed variants and the two drawer cases pass in both supplied and live reading (8 passes
in the file counted by "full": true). Ballots and forecasts are opinion.

---------------------------------------------------------------------------------------------------------------------
ROUND 6. hybrid-design-tournament (decision.md, rounds.md, rubric.md, coordinator-log.md, 61 md files)
---------------------------------------------------------------------------------------------------------------------
Question: which hybrid should Meravia try [decision.md:1]. Authors: four, each wrote independent pseudocode: RPG director
(Maple), engine designer (Flint), developer-producer (Cedar) and the coordinator (Ash). The three non-coordinator authors were
the same readers as in independent-options [coordinator-log.md:3]. Judges: the authors graded each other over six rotations,
no self-grades, then three non-authors graded the frozen winner [rounds.md:3,21]. 26 drafts and 30 critiques [decision.md:64].
The coordinator's log says the numeric stopping target (first 98) was withheld from peer graders [coordinator-log.md:3,12].
Rubric 25/25/20/15/15 and "a high score means the design is ready for its proposed implementation experiment... not a prediction"
[rubric.md:5].
Designs:
- Maple (director). Physical consequences attach to the affected world objects. A mallet wedged in a mill door becomes a
  support relation with a lifetime; ordinary movement, pickup or removal check it; the next player passes or not; two independent
  supports; per-clause source spans; ordered branches with explicit "otherwise"; branch-specific stale checks [r7-maple.md:5-60;
  maple-implementation-note.md:1-20; decision.md:28-41].
- Flint (engine designer). A ruling must be tested by a later ordinary action (a braced ferry another actor boards). Distinct
  durable keys for registering a future instruction and for firing it; separates event-time facts from present permission
  [r1-flint.md:3-40; rounds.md:17].
- Cedar (producer). Same native writer for a board button and a typed hire; hall and weekly slot claimed atomically; persistent
  recruit id; custody terms for a pledged shield (owner, holder, redeemer) [r1-cedar.md; r6-cedar.md; rounds.md:18].
- Ash (coordinator). Each consequential ruling names the ordinary later consumer; the actual database writes are verified;
  protected identity so a specimen does not merge into an anonymous stack [r1-ash.md:3-32; rounds.md:19].
Scores (paper): round scores 82-87 in R1 up to 95-98 by R5-R6 [rounds.md:7-12]. Maple's draft got 98 from the coordinator in
round 6; two others scored the same bytes 98 and 96; after two more revisions the same panel gave the door design 98/98/97
[rounds.md:21-28; final-maple-systems.md:3; r7-maple-systems.md:3]. Other finals: Ash 97, Flint 96, Cedar 95 [decision.md:45-50].
Verdict: build the director's door-support experiment first "if the decision is which engine infrastructure merits a trial"
[decision.md:3]; the hiring pilot has "the strongest option for immediate opening-hour value" [:11]. The scores say only
readiness for the experiment [:3].
Plan: one developer week for the door family, a frozen second family sealed by an independent author, owner judges the opening,
learning (helper/LoRA) only if a supplied reading works and live reading fails [:56-60]. Model calls: not stated per turn;
r1-flint.md:27 proposes an extra independent local reading only for consequential conditionals when bindings disagree.
Built: nothing in this folder. Design only; "no campaign run or training launched" [decision.md:64].
Reading limits: I read decision, rounds, rubric, log and heads of about 22 other files; 35 files (mostly R2 to R5 drafts
and reviews) I did not open.

---------------------------------------------------------------------------------------------------------------------
ROUND 7. fresh-design-semantics (review.md, method.md, packet/J-M, ballots) 
---------------------------------------------------------------------------------------------------------------------
Question: how well can an implementer derive the permitted action, its effects and what players know, from each tournament
design's pseudocode, when words are unfamiliar [method.md:5]. Judges: four fresh AI readers, each choosing own declaration
first; coordinator did not vote. Packets J = Ash, K = Cedar, L = Maple plus its correction note, M = Flint [method.md:17-22].
Rubric 25/25/20/15/15 (words and authority; composition and time; usable consequences; atomicity; knowledge) and "proposed tests,
implementation time and future measurements earned zero points" [review.md:12].
Scores (mean): L (director, support and passage) 89.5, J (coordinator, specimen) 86.25, M (engine designer, ferry and future
instructions) 81.25, K (producer, hiring and custody) 77.75. All four ranked L first [review.md:3-10]. "No design scored higher
than 90" [review.md:3]. Reader 4 saw ratings of an older prototype by accident and said so; omitting that ballot leaves the order
[review.md:37]. Reader 4's second note withdrew one point-deduction after the owner's private "#help" rule was pointed out
[ballots/reader-4-help-reassessment.md:1-12].
Gaps the readers found (all traced on paper, none run): giving someone an instruction does not make them accept it; a fact true
at an earlier time (Mara aboard at docking) versus now; "which of my two keys" with a twin and a changed lock; an everyday
improvised use ("spear as a walking stick") has no positive route [review.md:25-29].
Author's reading: keep the director's design as base; take item identity and rollback from the coordinator's, event-time
evidence from the engine designer's [:35]. The "strongest simpler alternative" is to keep known ordinary actions and honestly
withhold broader effects [:35].
Contrast: the same designs scored 95 to 98 in round 6 under a different rubric and reviewers; review.md:39 says the earlier 98
"rated the readiness of a bounded experiment" while this panel rated how much of an unfamiliar intention can be settled from text.

---------------------------------------------------------------------------------------------------------------------
ROUND 8. unfamiliar-action-pseudocode (review.md; reader-1..4 not read)
---------------------------------------------------------------------------------------------------------------------
Question: what would raise confidence in judging unfamiliar actions; each of the four readers proposes an implementation at the
existing function it would change [review.md:3]. The session author's answer: make a few ordinary actions accept the player's
actual method, then let the reader bind to those actions [:5]. Four proposals:
- Reader 1: compare the intended effect with what the game can actually produce (a tally in a shutter can leave a sign, not hold
  the shutter shut).
- Reader 2: pass the same actor-bound list of travelers, tools, cargo and exclusions through load, movement and the receipt.
- Reader 3: bind the exact chosen instance (which key) before acting; a follow-up depends on the event the actor observed.
- Reader 4: attach a chosen method (planted spear) to the ordinary rule it could affect with a limited lifetime and audience.
[review.md:9-14; infra previous-suggestions.md:5-10]. The author sketches a try-key writer with per-occurrence receipts and says
to start with the unlock action [:22-82]. Scores: none. Measured: none; "no new numerical reliability estimate" [:86].
Built: not stated.

---------------------------------------------------------------------------------------------------------------------
ROUND 9. general-action-infrastructure (design.md, round-brief.md, previous-suggestions.md, reader-1..4 first 3.5k chars)
---------------------------------------------------------------------------------------------------------------------
Question: the owner asked for pseudocode for game-wide infrastructure for ANY declaration; design the mechanism, not a scenario
[round-brief.md:3; previous-suggestions.md:3]. Authors: the same four readers, independent; the session author synthesizes
[design.md:3]. No scores, no run [round-brief.md:5; design.md:3].
Four proposals [design.md:9-14]:
- Reader 1, compare meanings and outcomes: enumerate plausible readings using role relations; compare material differences
  before discarding any as infeasible; evaluate each rule's possible outcomes read-only. Typed Clause, Reference, Capability,
  Effect, Evidence shapes [reader-1.md:7-25].
- Reader 2, work backward from required effects: bounded search joins a needed predicate to producers; each extra voluntary act
  needs its own authority [reader-2.md:7-27].
- Reader 3, work forward from chosen acts: compile each authorized act to a native writer with typed results later clauses can
  consume ("I heard her agree" differs from "she agreed") [reader-3.md:1-30].
- Reader 4, constraint solving on the chosen method: bind source roles to registered method signatures, eliminate candidates
  that break cost, privacy, timing, authority or stated means [reader-4.md:1-30].
Synthesis: a "common action contract" at the boundary between interpretation and native execution: record what the player
authorized (source words, actor, method, recipients, cost, order, exclusions, conditions) and have each rule publish typed
roles, prerequisites, outcomes, result types, observers, writer and ordinary consumers; the game matches the two before any act.
Forward pass is the execution authority; bounded backward search may nominate a candidate but cannot authorize an extra
voluntary act; search exhaustion means "unresolved", not "impossible" [design.md:5,16,18-60]. Novel methods say yes by
composition of existing rules or by a content rule that instantiates a persistent object or person [:107-111]. A new principle
needs a contract, writer and consumer under the domain; the dispatcher stays unchanged [:111].
Author's stated limits: chief risk is "premature certainty about the source"; two readers can agree on the wrong reading
[:113]. Reader 2's own text prefers ordinary handlers for stable prices and named abilities, and names the deepest limit as
"choosing which distinctions the world represents" [reader-2.md:157]. Model calls per turn: not stated in design.md.
Built: this round shows no build. READING: the next folder's c208 plan has the same shape (typed contracts, forward compile,
bounded backward discovery); the files do not state that design.md fed it.

---------------------------------------------------------------------------------------------------------------------
ROUND 10. action-contract-panel (panel-review.md, brief.md, plan.md read in part, birch/flint/harbor heads)
---------------------------------------------------------------------------------------------------------------------
Question: grade the "action contract build plan" (c208) for the whole game [brief.md:1; panel-review.md:1]. Authors of the plan:
not named in the files; plan.md:9 says "Work separately from Claude" and reserves c208. Judges: three fresh readers Harbor,
Birch, Flint; one score each before knowing the follow-up question.
The plan (plan.md): one route from declaration to the owning rule; one semantic read, no extra meaning reader [:70]; typed
Occurrence and Rule records; register domain rules with branches and consumers; forward compile plus bounded backward
discovery (depth 3, 48 producer bindings, 15 occurrences, 4 example choices) [:123]; offers are seat-bound and revalidated;
commit and per-viewer pages together [:155-211]. Build order A to E: A wager plus speech pilot with two different authorities;
B several acts; C one unexpected method across physical and social rules (the door, the dropped item, an inspection and a
conditional speech by another character); D deferred authority and four-seat recovery; E migrate the playable hour and decide
the default [:213-280]. Stop rule: "If C cannot earn its cost, keep A/B's direct authority and delivery improvements and stop
expanding the solver" [:280]. Price the turn on the owner's 4070 Ti Super and show the 3060 estimate separately [:278].
Scores: 83, 83, 84 (mean 83.3); "about 94, about 94, 95" after the readers' own suggested changes; these are hypothetical, no one
rescored a revision [panel-review.md:5-13]. All three would build pilot A and withhold endorsement of whole-game rollout [:5].
Changes asked: native systems describe their consequences once (avoid duplicating rules in adapters); one public passage for the
party plus private additions; a pending-page limit of 128 per character can stall a party; specify how ordinary words become a
typed effect query (the milestone hands the compiler the effect) [:17-27]. The author keeps direct native offers where they give
the same outcome [:33]. Status: "This is an implementation specification. The work described below is pending" [plan.md:3].
I read plan.md lines 1 to 140 and 213 to 285 only; birch/flint/harbor only their first 2,000 or so characters.

=====================================================================================================================
B. THE DISTINCT ENGINE DESIGNS, MERGED
=====================================================================================================================
Format: mechanism. Rounds. Strongest argument for. Strongest against. Where it ended.

B1. Direct dispatch to the owning rule, with a published rule contract (Cedar R1, Ash R2, "Rule offers" R3, "direct control" R4/R10).
- Mechanism: one grounded deed goes to the rule that owns it; the rule publishes prerequisites, costs, outcomes, consumers.
- Rounds: 1, 2, 3 (as rule offers), 4 (control), 9 (simpler alternative), 10 (direct native offers).
- For: lowest burden; clear commands stay one step; every round keeps it as the control; "the strongest default for ordinary play"
  [proposal-review.md:42].
- Against: first plausible mapping can silently drop the player's method [proposal-review.md:42]; two sound rule offers can spend
  one unit twice [declaration-design-review.md:33].
- Ended: measured as "direct rule offers" in c200: 0 of 24 feasible, 5 of 20 ordinary controls [whole-project-review.md:26].
  Also the base of every later recommendation (engine-direction, c208 stop rule). Built (as c200 control); not adopted as the answer
  to unfamiliar actions.

B2. Executable or prepared offers shown to the player (R3 "editable action preview", independent-options card "Executable offers",
c205 prepared offers).
- Mechanism: rules supply executable choices with actual target, terms, cost; reader selects, asks or passes through; player
  confirms; terms rechecked at commit [options-1.md:35-37; engine-direction.md:14].
- Rounds: 3, 5c, 5d, 10 (as the comparison).
- For: all three desired material changes completed after confirmation where deed-first got none; a later actor used a saved arrow
  after reopening [engine-direction.md:14]; wrong terms never spent goods.
- Against: ordinary rank question intercepted; a double-pay condition produced ordinary-rate offers and the player had to decline
  [engine-direction.md:14; why-neither.md:9]; asks players to re-select what they already said (author, declaration review:63).
- Ended: built (c205). Four payouts in 402 catalog checks in mixed play; no denominator of missed chances [forecast:29]. Kept for
  consequential transactions only [engine-direction.md:14].

B3. Compare executable interpretations (Flint R1, Lake R2).
- Mechanism: model proposes small programs over engine operations, including "just a question"; engine groups previews and asks only
  where groups differ in method, cost, risk, custody or disclosure; rivals built from the original words.
- Rounds: 1, 2. Its "challenger" idea returns inside tournament Flint (independent local reading when bindings disagree) and in
  infra Reader 1.
- For: catches "same endpoint, different cost" (tying a bell on a door spends cord) [comparison.md:46]; all fresh readers chose it.
- Against: if every candidate omits the same clause, nothing dissents; operations offered can bias the reader away from the
  conditional reading; a limit of three rivals can interrupt an obvious request [comparison.md:111-115; proposal-review.md:44].
- Ended: never built as written. Not run.

B4. Physical arrangement relations (Slate R1, Vale R2; Maple door support R6; c201 physical placement).
- Mechanism: engine-owned relations (rests_on, attached_to, supports) with owner, lifetime, invalidation; ordinary actions read them
  at use time (movement checks a door support; opening a drawer drops a pinched item).
- Rounds: 1, 2, 5a, 6, 7 (L best), 8, 10 (plan stage C).
- For: gives the next player something to discover and take apart; best account of "someone later removes the support"
  [proposal-review.md:46]. Door support scored highest in R6 and R7.
- Against: cannot read speech, refusals or consent by itself; breadth depends on how many interaction families can be authored
  [comparison.md:123; proposal-review.md:46]; in c201 independent cases failed at the whole-command guard before the engine judged
  placement [project-direction-review.md:27].
- Ended: built as an opt-in prototype (c201 placement, per whole-project-review.md:27; physical_placement.py is cited as
  existing prototype code in plan.md:9,268). Developer cases passed; independent cases 0 of 2 then; kept as a reusable
  relation [project-direction-review.md:27,41]. The door-family trial proposed in R6 was not built in these files.

B5. Action graph (R3, R4).
- Mechanism: one read into acts and relations with source phrase ids; owners project effects; whole-bargain checks; standing orders
  and entity-owned effects for later use.
- For: directly attacks the live failure where the contract kept only "rope" [declaration-design-review.md:7]; best paper score
  (93, 93, 92) [refined:5].
- Against: graph and intended-effect statement come from one read and can agree on the same mistake [refined:26]; authoring cost
  of owner contracts was underpriced [refined:26].
- Ended: built and measured (c200): 0 of 24 feasible, 4 of 20 controls; "disqualify these implementations as the general front
  door" [whole-project-review.md:26]. The standing-order and entity-effect ideas survive in R6 Flint and in c208 plan D.

B6. One step at a time (R3).
- Mechanism: execute the first independently authorized act; store the rest as a continuation; resume on an observation or choice.
- For: fits "look at it, then tell me what I can do". Against: dangerous for bargains; exclusive holds before the whole price is known
  [declaration-design-review.md:35-39]. Ended: never built as a general design; the continuation idea reappears in R6 Flint and c208 D.

B7. Plan backward from the result (R3, R9 reader 2, c208 section 3 "discover").
- Mechanism: bounded backward search over rule contracts from a wanted effect; forward verification before running.
- For: best at "how could this work" questions and at discovering unfamiliar combinations [design.md:12,16].
- Against: can optimize away the point of the turn (open the lock instead of trying the key); never authorizes extra voluntary acts;
  author graded authority 17 of 25 vs readers 21-22 [declaration-design-review.md:41-45,63].
- Ended: never built. c208 plan C is the planned test and has a stop rule [plan.md:266,280].

B8. Editable action preview and player-edited plan (R3 Wren).
- For: the player's correction is a first-class input. Against: extra turn on clear declarations; a correct-looking screen can hide a lost
  condition [declaration-design-review.md:47-51]. Ended: never built (the executable offers of B2 are the nearest built thing; the
  files do not say they descend from it).

B9. Rule-directed reading, and verb binding by object role (Wren, Lark, R3).
- Mechanism: concrete rules help interpret language early; the same strap acts on a buckler or a shutter by object role.
- Ended: self-scored 90 each, never built; Lark's shutter test (reopen and have another character meet the strap) was adopted as a
  development case [declaration-design-review.md:74].

B10. "A ruling backed by the next action" family (R6 Ash, Flint, Cedar, Maple).
- Mechanism: every consequential ruling names a later ordinary action that reads its result; verify the actual writes; protect item
  identity; durable keys for registering and firing a future instruction; one native writer for button and typed command.
- For: stops inert prose and reward to the wrong helper [r1-ash-review.md]; lets a second player test whether the first action
  mattered [decision.md:11].
- Against: making an item identifiable can disable a legitimate native use [decision.md:48]; a defective instruction can stay
  eligible to fire forever [decision.md:49]; hiring pilot teaches little about unfamiliar methods [first-build.md:7].
- Ended: design only. 98 means "ready for an experiment".

B11. Common action contract plus forward compile plus bounded backward discovery (R9 synthesis; c208 plan; R10).
- Mechanism: two descriptions (what the player authorized; what the rule can do) matched before any act; typed results later
  clauses consume.
- For: composes existing rules for an unanticipated combination; adding a rule extends an index and needs no dispatcher change
  [reader-2.md:151-153 area; design.md:5,111]. All three panelists would build pilot A [panel-review.md:5].
- Against: the hardest step, words to a typed effect, is handed to the compiler as an input in the milestone [panel-review.md:25];
  duplicated rule descriptions in adapters; page queues can stall a party [panel-review.md:17-23]; no round measured authoring cost.
- Ended: pending specification only (plan.md:3); no build and no measurement in these files.

B12. Ordinary free-text path plus improvisation, improved in place (the "ordinary route"; independent-options "ordinary controls";
engine-direction).
- Mechanism: keep the ordinary reader and native rules; fix consent and the post-action settlement; allow an unexpected method to
  reach the existing improvised ruling [engine-direction.md:37].
- For: it is what players actually enjoyed in the mixed hours (hunting, cooking, gifting) and what already works [jury:17; forecast:29].
- Against: it spent goods on enquiries in one stock comparison; a probe showed the road hook credited a keepsake and lost the
  beam lift [engine-direction.md:14,26-31]; two of three forecasters gave it under 50 percent for even the first hour and under 25 for
  sustained play [forecast:7-11].
- Ended: chosen as the default development line on 11-30 (engine-direction.md:3). Not a rebuilt engine.

Earlier experiments the rounds cite but did not design: a second-model veto (withheld all 3 valid crossing repairs and 2 wrong ones),
extra GM call, deed-first (c204), LoRA reader, helper models [whole-project-review.md:23-25; engine-direction.md:12,16].
Not listed as designs: project options such as "starter investigation", "observe ordinary play", "roadside relief".

=====================================================================================================================
C. WHAT THE ROUNDS AGREED ON, AND WHAT STAYED IN DISPUTE
=====================================================================================================================
Agreed (source in brackets):
1. The engine owns checks, costs, custody, state; the model reads, proposes and narrates [r1.md:3; plan.md:3; design.md:20].
2. A request to know something never authorizes spending, movement or disclosure; a hoped-for result never supplies consent
   [r1.md:3; design.md:83]. In the c200-era readers every design kept this.
3. Every lasting effect needs an ordinary later consumer and an end condition (rounds 2, 4, 6, 9, 10) [revised-1.md:14;
   refined:9-12; rounds.md:16-19; plan.md:68]. Whole-project-review.md:43 warns this must not be demanded of fleeting gestures.
4. Knowledge is per viewer; a bystander must not learn a secret from a page, a prompt or a menu [final-amendments.md:11;
   review-amendments.md:15; decision.md:20].
5. Keep a cheap direct path for clear commands; keep exact offers or direct control as the comparison [proposal-review.md:19;
   plan.md:15,280].
6. Paper scores do not predict play. whole-project-review.md:26: a 91 to 93 design review "did not predict playability";
   review.md:39 shows the same designs at 98 and then 89.5 under another rubric. Every file says its scores are design judgments.
7. No round found a design that has "demonstrated enough to carry the full project" [jury-decision.md:3; blind-engine-forecast.md:3].
8. Freeze a second family chosen by someone else before tuning; supply a correct reading to separate recognition faults from rule
   faults [comparison.md:129; jury-decision.md:45; decision.md:56; blind-engine-forecast.md:37].
9. Failures sit at several stages (read, repair, rule, narrator rewrite), so a better reader alone does not fix play
   [jury-decision.md:19-20; decision.md:9].
10. Second-model approval is not enough authority to spend [whole-project-review.md:23,25].

In dispute or open:
1. Order of work: better ordinary game first (whole-project-review.md:3; engine-direction.md:3; two of three in jury-decision.md:3)
   against an architecture test first (the director's first choice, jury-decision.md:9; the tournament's door experiment,
   decision.md:3). jury-decision.md:45 records both.
2. Whether to confirm with an exact offer or execute directly on a clear free-text deed: B2 versus B1/B5; the contract panel and
   forecasters worry about prompts in ordinary play [blind-engine-forecast.md:23; panel-review.md:33].
3. Which direction to search: forward (R9 author), backward (reader 2), or both [design.md:16].
4. Whether a wide declaration format is worth it: whole-project-review.md:43 "set aside the proposal to turn it into a universal
   declaration format now"; R9 and R10 propose a game-wide contract anyway (later in time).
5. Whether the engine rebuild should start from the ordinary path or from the declaration-first path: forecasts split by horizon
   (ordinary better for the first hour for two of three; declaration-first better for sustained play for all three)
   [blind-engine-forecast.md:3].
6. How much to trust the paper scores: the files themselves disagree (see E).
7. Whether physical relations are an engine core (Vale) or a subsystem under a common reader [comparison.md:123; proposal-review.md:46].

=====================================================================================================================
D. WHAT NONE OF THE ROUNDS CONSIDERED (MY READING, from the files I read)
=====================================================================================================================
This part is my reading only. A grep of all md files in the listed folders for named outside systems (Inform 7, planners such as
STRIPS/PDDL/HTN/GOAP, rules systems such as GURPS or published tabletop rules, other games' engines, entity-component designs,
Prolog or datalog) found no mention. Hits were only the generic words "rules engine" and "affordance". The one planning-like idea,
bounded backward search over typed effects (B7), is described without any reference to prior work.
- Outside designs: none looked at. (READING) The rounds are internal: authors and judges saw only the Meravia goals, packets and code.
- Model calls and time: partly counted. Proposed bounds exist (Lake 3 rivals and one extra call; refinement one read, 2,400 and 512
  tokens, p95 +20 percent, 12 s; c208 one read) but all are labeled proposals, not measured. No round measured seconds per
  turn on the owner's card or the 3060 for a new design. Mixed-hour call counts exist only in a measurements file I did not open
  [forecast:29]. design.md (R9) states no per-turn call count at all.
- Owner's card: only c208 mentions pricing the turn on the 4070 Ti Super with the 3060 estimate separate [plan.md:278]; the earlier
  rounds use the 3060 / 7600 XT 60 s limit only as a constraint.
- Multiplayer: considered in nearly every round on paper (four seats, per-actor streams, per-viewer pages, offline queues)
  [final-amendments.md:21; plan.md:272; panel-review.md:21-23]. No round tested simultaneous clients; whole-project-review.md:37 says
  those still need measuring.
- Authoring cost: named as a risk (refined:26; panel-review.md:19) but no hours or counts were collected.
- (READING) No round compared a design against having the model keep and revise a free world description that the engine only
  audits; the model is always a reader or narrator and "cannot author a new rule or numeric bonus" (r1.md:15). R9 allows a content
  rule to instantiate a persistent object or person [design.md:109] but that is the nearest.
- (READING) Nobody counted how often real players type unanticipated actions; every case is chosen by an AI reader or the author.
  The files call the AI cases unrepresentative [review.md:37; blind-engine-forecast.md:43].
- Human players: none in these rounds; the "players" are AI agents (jury-decision.md:47; why-neither.md:3). The owner's own blind
  reading is cited from an older document [project-direction-review.md:28].

=====================================================================================================================
E. WRONG, STALE OR CONTRADICTORY; AND CLAIMS DROPPED
=====================================================================================================================
Inconsistencies and cautions:
1. Label reuse (top of this file): the same names mean different things in different rounds.
2. One probe row is described two ways. controlled-road.json:12-17 names the first case "unrelated present" and marks the expected
   result false; engine-direction.md:26 and blind-engine-forecast.md:31 describe the same row as "give the pinned traveler a
   keepsake" (engine-direction) or "an unrelated keepsake" (forecast). Both say all three revisions credited it. Which it
   is changes how to read the probe.
3. Placement results are named differently. whole-project-review.md:27 says "postcard" requests passed 0 of 2 and "ice chest and
   bench" 2 of 2; placement-scores.json uses case names front_lip, bench_seat, typed_gap, typed_bench, drawer-pinched, drawer-fixed
   and shows front_lip and bench_seat failing 8 of 8 at "placed". I could not map postcard or ice chest to those names.
4. Score meaning shifts. R1 and R2 scores are paper judgments; R3 and R4 "design grades"; R6 98 is "ready for an experiment";
   R7 scores the same four designs 77.75 to 89.5 and says "no design scored higher than 90" [review.md:3]; R10 gives 83. These are
   not comparable. The file says only that they are design judgments [decision.md:3; review.md:39].
5. R6 stopping rule: the coordinator log says the first independent score of 98 is recorded when it occurs and the target was
   withheld from graders [coordinator-log.md:12]. The winner was then chosen by 98, 98, 97 from three of the same agents. (READING)
   The process was set to stop at 98; the number partly reflects the stopping rule.
6. R6 authors judged each other, and the coordinator "knew authorship"; blinding limited by shared history [decision.md:64].
7. Declared independence versus shared family: judges are fresh contexts of one model family, so "independent" means separate
   contexts [declaration-design-review.md:19].
8. Direction flips within one day: whole-project-review.md:47 (quest agency first, hold the general graph) and engine-direction.md:3
   (retire graph as default) precede R6 to R10 which design a general contract, after the owner asked for it
   [previous-suggestions.md:3]. The files do not record the owner's wording or when it came.
9. Stale code anchors: nearly every code link points at the Codex worktree codex/commission-design (base 9df9f86, with
   "uncommitted prototype work", decision.md:64; plan.md:9) or at C:/Users/tstil/Projects/dnd_ai at commit 61b06eb
   [project-direction-review.md:55]. Line numbers will not match the current main repo. I did not check any code reference.
10. Plan items marked pending: c208 (plan.md:3). Do not treat B11 as built.
11. The c200 identification of the refined declaration design is by fixture match, not stated (see round 4).
12. Reader copies in rotated order are byte-different but line-identical (I checked with sorted lines): r1-r3, first-1..3,
    revised-1..3, packet-1..3, options-1..3. brief-one and brief-two differ only by swapped labels Cobalt/Linen.

Claims dropped because I could not find them in a file (6):
- That Vale (round 2) is what c201 built: not stated, so I only wrote "physical placement (c201)" as a related build.
- That design.md (round 9) became the c208 plan: not stated.
- That the c205 prepared offers descend from round 3 "rule offers" or "editable preview": not stated.
- Which exact models were the authors and readers: no file says.
- Any call count per turn for the tournament designs, the R7 designs and the R9 designs: not stated in what I read.
- Any measured result for the c208 plan: it has none.

=====================================================================================================================
FILE COUNT
=====================================================================================================================
Files in scope: 134 .md files in the 12 listed folders plus 2 .json (controlled-road, placement-scores) = 136.
- Read in full or nearly full: about 41.
- Read in part (heads, selected line ranges, or grep): about 41. This includes 22 tournament files (the four authors' first drafts
  and some finals, and 12 reviews from rounds 1, 3, 5 by first 900 characters), the four packets J/K/L/M of fresh-design (first
  1,200 characters), the four infra readers (first 3,500 characters), plan.md (lines 1-140 and 213-285 of 285), and birch/flint/harbor
  (about 2,000 characters each).
- Not read at all: about 43. They are 35 tournament files (r2 to r6 drafts and reviews not listed above), 4 fresh-design ballots
  (reader-1 to reader-4), and 4 pseudocode-round readers (reader-1 to reader-4). I relied on review.md and design.md summaries for them.
- Skipped as duplicates (11): r2.md, r3.md; first-2, first-3, revised-2, revised-3; packet-2, packet-3; options-2, options-3; brief-two.
- Large non-md files skipped: jsonl, db and py files under whole-project-review and independent-options/observations.
The counts are approximate because I counted by folder listing; the unread list above is exact in kind, not in each filename.
