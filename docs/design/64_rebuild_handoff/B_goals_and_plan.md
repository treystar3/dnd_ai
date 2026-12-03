# Survey B: goals, owner's decisions and the older rebuild plan

Read-only survey, 2026-12-02. Nothing was started. Citations: "GOALS L###" is a line of
C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai/GOALS.md (the trial copy, 303 lines). "plan L###" is a line of the
extracted text of the newer plan, scratchpad/rebuild/plan_new.txt (358 lines). "doc N" is docs/design/N_*.md in the trial worktree.
Dropped claims: 0 stated here were dropped for lack of a source, but several things I looked for were not found; each is marked
"not found".

## 0. The two copies of GOALS.md

Trial copy (codex/trial-62 worktree, 303 lines) against the main folder's copy (C:/Users/tstil/Projects/dnd_ai/GOALS.md, 301
lines, play/faults at 61b06eb). A script diff (scratchpad/rebuild/goals_diff.txt) shows exactly two rows that only the trial copy
holds, both at the top of the decisions table:
- GOALS L149, "Narrator judgment, owner decision": "Inconsequential inventions shouldn't be grounds for the whole thing to be
  denied." Feature c163.
- GOALS L150, "Ordinary play, owner decision of 2026-11-27": "Let's raise the cap to 15 now." One world input may request up to
  15 actions; supersedes the three-step playable-hour limit; the interpreter sees the last few turns. Features c159, c160.
Everything else is identical. Main's line numbers for any later row are the trial's minus 2 (decisions table starts at main L147).
CLAUDE.md, docs/design/ROADMAP.md and README.md are identical in both. docs/design/42 differs in line endings only in effect (every
line shows as changed); docs/design/45 differs: main has extra text on f833 (45 section 2.2, about 45 lines) that the trial lacks.
Both GOALS copies are otherwise one text. The trial copy is a Codex sandbox branch (MEMORY.md: "codex/* is a test box, merged only
after my approval"), so the two 2026-11-27 rows bind only if the owner has accepted them; GOALS itself calls them "owner decision".

## A. The pillars and what they demand of an engine

The goal (GOALS L10-15): "The goal for this project is to be a sandbox rpg where the world feels alive and responsive to the
player. No two runs through this game should feel the same and the systems should allow the player to play and interact with the
world however they want in a fun and meaningful way." And: "Right now they feel like stages in a play, there is what you can see
but everything behind them is a facade not somewhere you can really go and do things at."

Pillars (GOALS L17-102), each with a "How we check" line:
1. A world that is real, not a stage set (L19-31). "What the player is shown is somewhere they can go and something they can use.
   The world reacts to what the player does and keeps moving when they are not looking." Anything narrated can be entered, examined,
   acted on, or the game says why not; "Nothing is described that the game cannot back up." Deeds leave marks. The world changes
   between visits. "Prose and game state agree." Demands: every named thing is an entity the engine holds; prose checked against the
   record; a world that simulates while the player is away. Checked by night-run Consistency counts and blind readings.
2. The game is a dungeon master (L33-46). "If the Dungeon master hears a player narrate something and it makes sense, they react and
   therefore so does the game ... investigating further into a cave should be accommodated for but not I grow wings and fly away."
   Sensible is accommodated and the world grows; the rest "is refused in the world's own voice, never with a parser error";
   "Impossible actions are refused, and never granted and then forgotten"; campaigns open ended; "A line the game fails to act on is a
   bug. It is logged, counted and fixed." Demands: an open-ended interpretation and ruling path with a refusal path; no silent drops.
3. No two runs alike (L48-57). Seeds and generated content; model-written moments not repeated in a playthrough; "A line the game
   prints often is written as many lines, or handed to the narrator ... never stamped out the same way each time." Only Maren's
   tutorial may repeat. Demands: seeded generation (per-run variety) and many-line pools.
4. People who feel like people (L59-71). Distinct voices; "Eccentric, never obnoxious"; a voice holds line to line (accent, name,
   pronoun, people, weapon); the party "plays like a table"; companions remember, dead ones included; "People answer what was said to
   them, and a short exchange stays short." Demands: identity and voice kept by engine; per-person memory.
5. Writing a reader wants to keep reading (L73-87). "No dashes in the story"; "No length limits on the narrator or the speakers";
   nothing stamps the same paragraph shape; "Nothing jarring or sudden. Travel is narrated"; a noteworthy road event stops the walk;
   "No machinery in the story: no JSON, ids, notes, checklists, foreign words or broken text".
6. Fun, deep, fair play (L89-94). Depth and room to grow (spells etc.); what the player sees in a stat makes sense for the build;
   "Balance is tuned after the architecture is right."
7. Easy and comfortable to play (L96-102). "I want readability to be easy."; nothing jumps, flickers or vanishes; last fight's log
   stays; details one hover away; plain menus.

How it is built (GOALS L104-122):
- Quote (L106-107): "infrastructure that this game is built on should be scalable and easily modifiable. Nothing should bloat to
  extreme levels on a long campaign and changes and additions made later to systems should be easy." And (L109): "Let the
  architecture be made in a way that it can be expanded upon easily as the development cycle continues."
- Infrastructure over patches (L111-115): "I'd want to create a robust infrastructure that can handle a sandbox rpg environment";
  "more infrastructure enhancements instead of more rules to give the narrator". A fix names the class; a special case, a prompt
  line for one situation or a corpus entry changed so a measure passes is a patch.
- The engine decides; the model names, describes and speaks (L116-117). "Every number, rule and state change is the engine's. What
  the model writes is checked before the player sees it."
- Data is the source of truth (L118-119): tunable numbers and content in data/ YAML, validated at startup (engine/data_check.py).
- Nothing grows without bound (L119-120): "Every store has a cap or a window, and every cost per turn stays flat as the save ages."
- Every change is tested (L121-122): a test in tools/sim, full suite (tools/run_suite.py) passes before push; night runs and blind
  readings measure what tests cannot.

Checking a change (GOALS L124-141), the 8 items:
1. Which pillar does it serve? Say so in the commit.
2. Does it leave a facade or prose the game state does not back?
3. Does it add a line the player will see over and over in the same words?
4. Is it a rule for the narrator or a fix for one scenario where infrastructure would cover the class? Name the class; test it on a
   case other than the one that found it.
5. Will it bloat on a long campaign? Is it easy to extend, numbers in data?
6. Does it keep identities straight: names, pronouns and voices?
7. Is it tested, and does the full suite pass?
8. Does it assume only one player where a character's id would do? Multiplayer is a goal; a store, prompt or view that can only hold
   one player "will have to be built twice". The rules are docs/design/45 section 2.
Then (L140-141): "If a request seems to pull against a goal here, raise it with the owner before building." CLAUDE.md L9-11 adds
(owner, 2026-11-24): decisions "can be challenged"; a better answer is proposed with evidence, and "The answer stands, and nothing is
built against it, until the owner approves the change."

CLAUDE.md facts that bind a build (CLAUDE.md L3-39): Gemma 4 12B on llama-server, RTX 3060 minimum; the turn is
scenes/world.py turn() -> operations (engine/operation.py); "A new model call goes before its transaction, never inside (f470)";
the RECORDED list in tools/sim/prepared_470_test.py "only shrinks"; new code takes a character id (self.acting); no dash in story
text; no length limits; no golden re-recorded to make a test pass; data/measured written by tools only; comments one "(fNNN)" line.

## B. The owner's decisions that bind an engine design

Dates are the owner's as GOALS gives them. "Rules in/out" is my reading in one line. The table is newest first in GOALS; I group by
theme. Rows that only fix content (a town, a class, one spell) are left out; the review Q rows that constrain design are in 9.

### B1. Who decides what; what the model may and may not do
- GOALS L116 (How it is built): engine owns numbers, rules, state; model names, describes, speaks; output checked. Rules out the
  model setting any state, price, id or number.
- 2026-11-08 Open resolution, L213, quote: "A player should be able to end a quest badly without the game pretending they completed
  it successfully." "The model interprets consequential actions and proposes causally linked changes. The engine validates
  prerequisites, presence, knowledge, authority, resources, and established world facts before committing them. Every consequential
  act persists as an event, including those awaiting interpretation. Repeated actions without materially changed circumstances reuse
  their prior ruling; technical limits must never become fictional restrictions." "Speech ... cannot rewrite facts directly. Belief,
  feeling, willingness, and action remain distinct." In: propose/validate/commit; persisted pending acts; ruling reuse. Out:
  quest-completion by count or prescribed method. Evaluation order named: consistency, causal validity, replay safety, false
  acceptances, false rejections, p95 turn latency on the 3060 ("False rejections are especially important").
- 2026-11-08, L207: "The engine should prevent impossible outcomes without preventing unexpected ones." p95 turn "about 45 s".
- 2026-11-08, L214: "this is a sandbox rpg with an ai running it. We should let the game play to that strength"; a situation's parts are
  the world's facts, never a menu of ways.
- 2026-11-08 Lies, L210: no claim false by percentage; the engine decides from the holder's stake and want; the model that proposes
  or rules "is never told which claims are lies". In: engine-held deception state. Out: model-chosen lies.
- Undated (between 2026-11-02 and 11-01 by position), L233: "Your game needs to accommodate plausible actions beyond authored
  content"; "the player's request should create an opportunity for adjudication, not an automatic entitlement". Engine rules yes /
  yes at a cost / not here but somewhere else / no; the ruling is kept, "a no included, so asking again never re-rolls it"; "The
  model writes the particulars inside the ruling. What is made is real ... never a facade"; bounded; unvisited things fade.
- 2026-11-22, L164, Decide then speak: "okay yes close it" (the old speech path failed 6 of 18 blind pairs, bar 60%). What a person
  does with a line is "chosen by the engine as a slot of doc 39's people group, not by a second model call". Rules out a decide-call
  before each speech.
- 2026-11-22, L166 Prose the engine backs (f796-f801) and 2026-11-23, L161 playable hour: for trades, items, kills and refusals "the
  engine states the result before the prose, and the prose may not contradict it". Other prose checks: "sends it back once, then lets
  the second answer stand, logged, never a fixed line in its place" (L166), kept for everything else. Spoken bargaining binds a
  price "through an engine quote (who, what item, how many, the price, then an explicit acceptance)" (L161).
- 2026-11-22 What the turn did, L163: every outcome one fact; what a step did is its catalog kind, result and rows; "One fact pass:
  every check together, one send-back naming every mismatch under the budget".
- 2026-11-12 f603, L185: "Every improvised line outside a fight goes to the act's one ruling (engine/act.py)"; old path retired.
  2026-11-12 f609 (L186): a success "goes no further than its ruling"; narrator told that success and nothing beyond. 2026-11-13 f613
  (L189): every change says what it rests on (`because`); a person takes one change from each group in act.yaml one_a_person; a
  difficulty past hard is a no told in world's words, never rolled. 2026-11-13 f618 (L191): the model names the power an act needs;
  the engine decides what lacking it means from data/rules/capabilities.yaml.
- 2026-11-11 f597/f598/f600/f601 (L197-L200): a situation is ruled only through its parts; its end is read from the world (threat
  resolved only when nobody who could impose it is able and set on doing so); force counts as force only when rolled on a body test
  (list in data); a captive held away is freed by a hand's work only on a roll of the hand. In: engine-read endings and closed lists.
- 2026-11-07 Stage 4's situations, L215: new people only as the engine makes and names them from the roles list, "none for common
  situations, at most 2 for a rare or campaign one, and at most 2 a day in one town"; closed lists in data and schema (stakes,
  wants, conditions on help, ties, resources, places and roads); evidence false only as the engine decides.
- 2026-11-08 Caps, L209: "no caps for anything but new people": a situation's parts are uncapped; answer has room for 1,400 tokens.
- 2026-11-09 f559, L206: "Keep ask-back for now" when the ruling call fails; never rolled with no ruling; long-term answer keeps
  the act and retries its ruling; "engine/ruling.py ask is now asked only on the road". In since f603: an act waits for its ruling.
- 2026-11-16 f699 (L180): an audit "may add a step the player's own words ask for, never a deed they did not". Same row: "the owner
  asked that no earlier decision be taken as law where it stands in the way, and that changes which would improve the game be
  brought up." (This is the earliest recorded form of the 2026-11-24 "challenge decisions" rule.)
- 2026-11-16 f706 (L178): "the kit an act leans on (carried_goods) is carried or the act is refused, never conjured".

### B2. The one reader (how a typed line is understood)
- 2026-11-22 One reader, L162 (docs/design/39_one_reader.md): "The line is read once by the model, for everything the engine needs,
  chosen from what the engine offers, and the engine stops reading the words again." Quotes: "Changing this system to a reader that
  interprets meaning is something I think we should do regardless of how the second hour of the session goes."; "This should be an
  all encompassing system that can call sub systems like the coin exchange if necessary"; "I like the idea of the complex tasks
  being what the dm style model is for". Built as decided 2026-11-17 behind a switch in data, kept only if the live pass rate of the
  reading corpus improves "and no kind falls by more than two cases". Framework first (slots in the catalog, a grammar from what is
  offered, the words each step stands for, slots to the handlers), then subsystems in groups; bounded tool-calling loop for dependent
  steps (prototype measure later); "a trained reader once the corpus has grown". Rules in: one model read per line. Rules out: a
  second word-matching reader beside it.
- 2026-11-17 approach review, L172: "Fix rounds for misread lines stop"; a misread is a corpus case, never a repair of its own; the
  live pass rate is taken first. 2026-11-23, L158: a misread keeps its right reading in the corpus plus a `misread` field; the live
  run counts misreads that only fall.
- 2026-11-24, L154: one shared rule in the turn, before any question's handler, tells a deed of the player's own from an answer;
  "each question says in data what such a deed means there ... no default"; a question's own claim comes first, "read by the code's
  own word tests, with no model and no embedder". 2026-11-24, L153: engine/addressing.py decides who a line is for; "no model read is
  added to each line typed while she is beside the player".
- 2026-11-27 (trial copy only), L150: up to 15 actions in one world input; earlier: Q31 L267 "15 works for now"; doc 42 had three.
- 2026-12-01 (not in GOALS; doc 63 and MEMORY.md): "lines with multiple steps should be done one at a time"; "it shouldn't be that
  anything is possible but that the game responds and feels alive". Doc 63 states 12 requirements R1-R12 "for the new engine"
  (answer every clause; each step carries the exact run of the typed line; run in order; hold back a step whose earlier need failed;
  price each step apart; stop where the player stopped; one reading and one passage for the whole line; in a fight tell what was not
  done). It is "not a build plan".

### B3. The turn, operations, rollback, saves, replay and goldens
- 2026-11-02 f449, L231: "A turn the game cannot take leaves nothing behind and never ends the game"; rolled back whole then (world
  additions, record, caches); player told in narrator's words; fault to logs/crash.log; same line failing twice told to be left.
- 2026-11-02 Bundle C, L230 (narrows f449 from the turn to the operation): "each action of a typed line is its own operation,
  committed apart (a transfer and its payment together; the world's own work, the pulse and arrivals and the law, apart from the
  player's and able to fail apart; a partly committed line typed again is a new input). A committed action is never undone because
  its narration failed"; a plain line from many lines in data says what stood; "A question asked inside a turn ends the operation;
  its answer is the next typed line"; "Past the budget an optional call is deferred to a later turn, never to a thread, or dropped
  with its fallback; a required call still running is given a deadline from what is left, never an instruction to be brief; a crash
  between commit and display is told once on the next load, from data. What has been shown is not state."; measurements outside the
  data hash; budget tunables in data/rules/budget.yaml; record keeps a capped window.
- 2026-11-04 Bundle E, L221-222: every fight model call "made outside a transaction; loot is named after the win commits"; effect
  instances live on the saved fight; "No fight die is seeded by what was logged"; "A fight saved mid-round is discarded by the
  migration"; pane shows a round only once it stands; fight fixtures recorded before the rewrite; the hash of today's damage order
  "recorded as data"; fighter built of parts; several player fighters "in shape only".
- 2026-11-10 foundations, L204: turn and actor context hold the one dice, output and clock; one migration, one re-record; table
  storage "built and proven unused before it is switched on"; storage proof by a seeded world "played on old and new storage and
  compared step by step". 2026-11-14 phase 3, L182: the groundwork is 14 features; single saved rows keyed by character in
  multiplayer M1's migration.
- 2026-11-10 data hash, L205, quote: "the data hash is game content only (data, model, save schema); the version is kept in each
  recording's meta, and the replay itself catches code changes." A content-free release leaves every golden's hash as it was.
  (MEMORY.md adds that any data/ edit moves the golden hash and the goldens must be re-stamped.)
- 2026-11-17 approach review, L172: five infrastructure changes first: live measures as a gate before a person plays; "rollback of
  the scene's state by declaration"; "one turn driver and one ordered page"; the data hash split into rules and wording; the suite
  loop.
- 2026-11-19 audit phases 1-3, L171: kept recordings plain text behind one reader; "A name the scene holds is kept across a close when
  a check, a prompt or the next line's routing reads it, and declared forgotten when it only spaces out chatter" (f751); "What the
  checks and prompts remember of the telling is kept across a close" (f761); a period's moment rolled on arriving only (f764).
- 2026-11-20 phase 6, L169: every #report kept, "logs/reports is the one log declared open".
- 2026-11-05 Bundle F design, L216: a crash of the model's server mid-turn "rolls the turn back with the narrator's line, the server
  restarts, and the next line waits behind the loading line: the game never ends."
- Pre-alpha (undated; critique L19 says recorded 2026-11-01), L235, quote: "we are in pre alpha so major reconstructions of the game
  should be done now rather than later if it helps serve the game overall". Still "built in tested steps, with the full suite
  passing before each push".
- Saves: Q25 L261 "Whatever is the least work, don't worry about old saves for now"; plan Throughout row: no converters for pre-alpha
  shapes; MEMORY.md "No past-save compatibility" (owner 2026-12-01). In: refuse an old save with a clear line and offer a new game.
- 2026-11-24 doc 42 (L161): "every measured change ships behind a key in data with a control, its keep bar written in doc 42 before
  it is measured ... the key removed with its decision." Scope frozen; new items go to the owner at a gate.

### B4. Model gateway, number and timing of model calls, budget, cards, llama-server
- 2026-11-02/05/06 60 seconds, L229: "The longest turn finishes within 60 seconds of model time on the minimum cards, the RTX 3060 12
  GB through CUDA and the Radeon RX 7600 XT 16 GB through Vulkan": required calls (understanding, outcome, passage, their embeds) from
  line typed to last required line shown; warm-up loads, background work and pane re-runs excluded; "The budget is not raised";
  revisited only after a recorded night re-timed on a real minimum card with the required path alone still over a minute.
- Original wording, L234: "Let's assume a minimum of a gtx 3060 to play this game with a maximum of a 1 minute for the longest turn." Read as the 12 GB card:
  the 8 GB card cannot hold the 12B model with two slots of 16,384 tokens. Below the minimum: same game, slower, time limits lifted.
- 2026-11-23 owner's card, L160: "For now let's just use my card as the baseline and we will tune later after the game is confirmed
  to be fun." "the 3060 estimates shouldn't dictate gameplay for now until we can prove the game is fun." Priced on RTX 4070 Ti Super
  16 GB (data/tools/cards.yaml priced_on; data/measured/card_profile.yaml). Knowingly given up: on a real 3060 a turn can run past 60
  s. Unchanged: minimum cards, slow-machine warning, "the 60 seconds on the minimum cards as the long-term target".
- 2026-11-05 Bundle F design, L216 (quotes "Accept recommendations and continue"): below the minimum "only the time limits are lifted:
  turns are priced as on the minimum card", 30-minute hang guard per call (data); slow warning plain line on load screen once per
  launch; "At the minimum means an NVIDIA card of 12 GB or more through CUDA, or any card of 16 GB or more through Vulkan, with the
  whole model on the card"; "Play slowly on the processor" option; background work may run beside a turn after being put off twice;
  context "two slots of 16,384 tokens, the turn's and the background's"; if the 3060 cannot hold that with the embedder "the embedder
  moves to the processor before the context shrinks"; load screen while model loads; launch settings in data/runtime outside the
  hash; sampling, model and template inside it; sampling tables to data/rules/sampling.yaml.
- 2026-11-05 survey, L217: "accept the recommendations except for 11 let them still play but display a warning that it will be
  slow"; each parallel night run gets its own llama-server; sampling kept (top_k 64, top_p 0.95, min_p 0, repeat penalty 1.0 over
  64 for untuned tasks); the model load "is not counted in the 60 seconds"; turns priced by the player's card with a measured profile
  per minimum card; a second copy of the game refused; measuring nights unrecorded, one run a night recorded; model ships as a public
  GGUF pinned by checksum.
- 2026-11-05, L218: "let's use the RX 7600 XT 16GB as minimum"; AMD announced only after it plays a night inside the limit.
- 2026-11-05, L219-220: "dev nights should move to llama-server too, we should try to move everything over to how the game would
  ship." The old server is dropped. Ships llama-server "in its own folder, started and stopped by the game itself, with the model
  files in a Steam depot"; "The game reaches the model through an interface of its own (chat, embed, load, close ...)". "a hosted
  model stays out". A model inside the game's process, another engine, a hosted model: weighed and set aside.
- 2026-11-08 Thinking, L208: off for every task (measured on a 5090); per-task switch stays as a measuring tool; background slot
  120 s.
- 2026-11-11 prose section A, L203: prose change kept only if measures hold against two baselines; each live call has a seed of its
  own (f585): "a hash, never a draw from the game's dice, of the campaign's seed, its count of inputs, the task, the call's place
  ... and the try"; "t_max_predict_ms is never a writing limit"; exemplar lines "drawn at the end of each request so the system
  prompts stay cached".
- 2026-11-11 L201-202: cost "held by the background slot's time budget, never by a limit in the story"; a birth dropped for the
  budget "waits and spends no try"; L200: a ruling the budget has no room for "waits on its situation and is asked after a later
  line"; L176 f711: a matter's moment fires "only when the turn can still pay for its passage".
- 2026-11-22 B3 plain prose, L167: prose leaves JSON for four narration tasks if measures hold and blind readers prefer it at 60% or
  more; switch ships off until then.
- 2026-11-21 engine's outcome first, L168: the fight pane shows a round's committed state before its telling.
- 2026-11-11 f599, L198: births for every tier "Keep it on"; cost measured on the 3060 decides later whether to narrow reach.
- 2026-11-12 multiplayer plan, L195: "A prompt may go to the machine of a player who is in the game and nowhere else; hosted services
  stay out"; a ruling on a player's act is judged on that player's own card (setting in data); "The host makes every stored
  embedding"; "The trained adapters are off in group scenes until a third-person set is trained".
- 2026-11-03, L228: "Model calls will run on each player's card individually".
- Note on hosted models: ROADMAP "Waiting on the owner": whether a hosted model may act as test player and judge, for testing only.

### B5. Data in YAML, tests, hygiene
- L118: tunables and content in data/, validated at startup. 2026-11-13 f620/f621, L194: "okay let's settle on no more rewording";
  lines the engine keeps and strings data/ tells as true hold no dash and startup refuses a new one (data/rules/hygiene.yaml
  data_words); 48 strings declared "a rule written for a model" and the instructions in llm/prompts.py are left.
- 2026-11-13, L184: "let's make sure in the future we aren't patching specific scenarios but instead building infrastructure that
  is all encompassing". The corpus "is never changed to make a case pass".
- 2026-11-24 (L151, L152, L155) and 2026-11-16 (L176): new lines the player reads are reviewed blind, revised "to be more human", then
  read by the owner first; stand-ins written in a human author's voice. 2026-11-05 L216: the re-bless waits on the owner reading
  every new line a player sees.
- 2026-11-23/24 (L161): keep bars written before any key is measured. Data key moves the golden hash (MEMORY.md).

### B6. Memory, knowledge, time of the world (these bind data models)
- 2026-11-03 Bundle D, L225 (quote "go with your recommendations"): what townsfolk say they remember is "their claim, typed by the
  engine, never as fact"; "Obligations never lapse by age"; a death kept with a state; news carries source and sureness; "Companions
  know the player's deeds only by being there or being told"; "People reckon time from now and by seasons ... never by day numbers";
  a town keeps a month of detail then "a lasting mark"; a promise in words is a claim by the one it was made to; a change in someone's
  nature is something that happened to them; "A name heard in town talk is hearsay". Memory caps "near 150 rows for a townsperson and 80
  for a hire" (L224), tuned from the first night. "Every call uses one context size, with prompt ceilings measured first" (L225).
- 2026-11-03 L226: "Let's keep them separate for now" (a townsperson's regard for each character is separate).
- 2026-11-03 L223 f491: no quest time limits. 2026-11-08 L212 trust, L211 requests.
- 2026-11-12 multiplayer L195: "What is learned of a matter is known to every character in the scene when it is learned, and to no
  one who was elsewhere until told or found."

### B7. Speech and narration rules that constrain a writer
- No dash in story (L78, L275 f413, L281 f403 "No dashes in speech either: every speaker"): the game's own italic notes, lists and
  labels keep theirs. No length limits (L80, L288 f375). Accent in every line (L277 f410; 2026-11-17 L172: the engine decides reply
  by reply whether a slip of grammar shows, "telling the model so in plain words either way"). Stiff uncontracted pairs sent back
  once, never the reply lost (L175 f714). Dialogue "must keep moving toward sounding human" (L278). Companion habits told inside a
  passage, never on a line of their own (L276). Road events: "all road events that something noteworthy happens should be a stop"
  (L238); "it should narrate a scene and let the player pick up items" (L236). "Every blow stays in the prose" (L245 Q9).
- 2026-11-25 Maren, L151: "her dialogue should be from the engine not the script when possible ... she comes off as robotic when
  following the script"; written lines only "for the game's own notes and for when the model's line does not come". MEMORY.md:
  "Speech from the model, not a script". Lines "must not read as AI; owner reads new ones first".
- 2026-11-16 L174: one honest line when a turn stands in part; "the rest" is said not to have happened only of steps that did not.
- 2026-11-20 doc 40 / L163: a narrated person "made real where the place could have them and sent back once where not".

### B8. Multiplayer and acting characters
- 2026-11-03, L228: multiplayer "a goal to build eventually"; "design decisions made now should keep that in mind"; group narration
  "shared third person"; a player alone is told "you". L227: "I think the multiplayer goal shouldn't be capped at 4 players".
- 2026-11-12, L195 (the plan's answers): a prompt goes only to the machine of a player in the game; one character per account per
  campaign; a new player may join a running campaign; knowledge per character; a human who falls is down until the fight ends, death
  only when every human has fallen; cataclysm follows the highest level in play; "Players fighting each other: 'Never, for now. But
  eventually I want to implement this', so nothing built may rule it out"; two players after one thing: first to commit; the
  "meanwhile" feed is off; "A player who goes offline on the road is walked to the nearest safe place"; the place keeps the clock (a
  place has one clock; a character keeps a clock of the time they have lived); nobody moved in time mid-fight; Steam: "I eventually
  want this to be playable through steam so the multiplayer functionality should work through steam's framework", with tests on a
  local stand-in of the same interface; parties share one scene, passage, fight and clock; who comes along: with two players each
  brings one companion, with three one companion of player 1's choice, larger "all players and no npc companions".
- 2026-11-24, L157: "Friends playing together as a party should be the first priority with them being able to split up being the
  focus after." A fallen party: "the party all goes to where they individually slept last not as a party."
- 2026-11-24, L156: the eight rules of doc 45 section 2 bind every feature (see G).
- 2026-11-23 doc 42 (lines 64-65): "every feature of this plan takes a character id and never assumes the one player".
- Owner's Nov 2026 old design notes: Downloads/Meravia_MUD_and_Multiplayer_Design.txt (four players; see E).

### B9. Smaller rows that still constrain design (review Q answers, GOALS L236-L273)
- Q9 (L245) every blow stays in prose; Q10 (L246) damage markers rely on engine alignment for now; Q18 (L254) coined place names are
  walkable aliases; Q26 (L262) improvised people may become real; Q31 (L267) deed cap, "15 works for now"; Q32 (L268) engine knows what each
  summoner may call; Q33 (L269) improvised acts can create a real item; Q34 (L270) catalogued goods carried, trifles supplied;
  Q36 (L272) time notes print after the passage; Q37 (L273) sampling kept as data in data/rules/sampling.yaml; Q19 (L255) a companion
  on an errand stays in the party, the pane shows where; Q24 (L260) townsfolk get histories; Q2 (L236/L238) road stops. Content-only
  rows (L237-L293 minus the above: names, menus, spells, starting weapons) skipped.

## C. The older rebuild plan (Bundles A to F, Stages 0 to 8)

Source: C:/Users/tstil/Downloads/meravia rebuild plan copy.docx (file date 2026-11-10, 223 KB; its header says "Nov 1, 2026"),
text extracted to scratchpad/rebuild/plan_new.txt (358 lines). The other export, "Meravia Rebuild Plan.docx" (2026-10-31, 134 KB,
207 lines in plan_old.txt) is the first version.

How the older one differs (plan_old.txt): it has the same 0 to 8 stage text and Principles, but no "Build order" table or bundles, no
progress log (no per-feature entries), no Bundle decisions, and in the plan_new it adds: the "Build order" table and "What must exist
first" (plan L7-46); Stage 0 "Done" notes (L74-79); the Stage 4 "world answers once" paragraphs (L160-165, ruling ladder, kept once
ruled, finding out separate, bounded, one service) and the first-features list; Stage 5's "A brief for each speaker" and "Each
speaker's own knowledge" (L187-189); "How Gemma is used, within the turn budget" (L235-290: turn budget, one writer per turn, author
ahead, teach the model the game, right model per task, no passage when nothing changed, prompts ordered for reuse, context that fits
12 GB, Gemma as dungeon master, per-task sampling, measured on a real card) with the 1 Nov A4000 table; "Randomness" Throughout row
made "Done first, in Bundle A"; the night-run hard failure "any turn over 60 seconds on the RTX 3060 profile". Same in both: Sources,
Kept-as-is, the open atomicity decision (L335-343 here).

### C1. Principles and the four uncertainty responses (plan L47-71)
Rebuild now, in tested steps (owner pre-alpha quote). One path from proposal to fact: "The model proposes; the engine validates,
commits and records. Prose alone never establishes a game fact." Evolve, don't duplicate (ledger grows into outcome record; the bus
stays). One owner per kind of change: each mutation has one writer. "The test for a structural change: would it make the failure
impossible, easier to detect, or cheaper to fix? If none, it is not the fix." Atomicity rules: a transfer and its payment commit
together; a step whose prerequisite failed does not run; "A committed action is never undone because narration failed"; nothing
uncommitted shown as settled; presentation recoverable, ordered, deduplicated. Four uncertainty responses: clear and covered -> resolve;
clear but needs a creative ruling -> rule and validate effects; genuinely ambiguous -> ask one focused question; a required model call
failed -> "Keep the state, recover, retry; never treat it as an in-world outcome, a refusal or a question". "Unresolved" is internal and
never becomes a question by default.

### C2. Bundles and why that order (plan L6-46)
Order: "Stage 0 is done. Bundles A, B and C run in order: the safety net, one runtime per campaign, then the executor. After that the
game moves one action family at a time, each taking Stage 4 and Stage 7 with it. Bundle D runs alongside, and combat brings Stage 8
with it (Bundle E)." The top paragraph says "bundles A to E"; Bundle F (runtime) is in the log (L357) and GOALS L216-220 but not in the
table.
- A: Stage 1's replay recording, seeded randomness, the real-card timing. Why together: "A turn replays only when its randomness is
  seeded; the timing replays Stage 1's recordings".
- B: Stage 2: event bus, ledger rows, caches, the five world writers. "One job: one campaign's runtime in one place."
- C: Stage 3: prepare then commit, presentation that survives failure, the turn budget. "The budget needs the executor's split
  between required and optional calls."
- D: Stage 5's speaker brief, Stage 6's retrieval, prompts ordered for reuse, context that fits 12 GB. "One rewrite of the same
  prompts, not two."
- E: combat's move onto the executor, then Stage 8. "One rewrite of the fight code."
- F (not in the table): the runtime: llama-server instead of the old server (GOALS L216-220; plan L357).
Dependencies (plan L36-46): Stage 3 needs Stage 1, Stage 2, seeded randomness and the owner's group-size decision; Stage 4 needs Stage 3
("a group commits whole and a stale proposal is caught") and Stage 2's campaign world; Stage 5's narrator side needs Stage 3's
committed outcomes and Stage 4's creation permission; Stage 6 needs Stage 3; situation proposals need Stage 4; "Author ahead" needs
Stage 4's validation, Stage 3's revision check and background priority/abort; "Gemma as dungeon master" needs Stage 3's outcome record
and a hooks ledger beside Stage 6; "One writer per turn" needs Stage 5; "Training the model: last, once Stage 5's contracts stop
changing"; free any time: the startup checks list, per-task sampling, no passage for an unchanged turn.

### C3. Stages
- Stage 0, four fixes (L72-100). A fresh world per campaign (save B inherited save A's finds; main.py:77); canon check fails closed
  (engine/canon.py:95); drift picks people with a cursor (cost grows with the save); the model-outage line is not machinery. Not in
  Stage 0: registering a part before its passage is shown (regex adoption misses phrasings; done in Stage 5). Log: done (commit
  50de451) f434-f437, f433.
- Stage 1, a recording that can replay a turn (L101-107). Holds starting save, every line, every model call with request and answer tied
  to its operation, each stream's random state, a hash of rules and data. Reuse night logs, interp replay, scripted scenes. "No exact
  replay of old nights." Done when a short recorded night replays to the same outcomes and state hash, with golden files "reviewed by
  hand, so they don't lock in today's bugs". Log: Bundle A f438-f446; a 1.5 h live night of 204 inputs and 1,190 model calls replays
  input for input.
- Stage 2, one session and one world per campaign (L108-120). CampaignSession (store, world view, event subscribers, caches, random
  streams), CampaignWorld (authored read-only plus the campaign's own additions), nothing writes world.places directly. Log: Bundle B
  done f450-f458, 2026-11-02.
- Stage 3, the executor and the outcome record (L144-157). Prepare without holding the database, commit briefly with a revision
  re-check, engine-assigned operation ids, ledger grows into a durable per-operation outcome record, a unit of work replaces live
  scene state family by family, authoritative reactions inside the operation and presentation after it, a factual line if narration
  fails, recovery of a crash between commit and display "shown once". The gargoyle bug (summoner killed twice) is the motivating case.
  Log: Bundle C f459-f471 done 2026-11-02.
- Stage 4, entities, relationships, exploration and improvisation (L158-183). World answers once (ruling ladder: yes, yes at a cost or
  complication, not here but elsewhere, no; kept once ruled); reference layer over typed stores with provenance; relationships between
  things (the spear holding the gate: supports, occupied, released); typed creation proposals CreatePerson/CreatePlace/ConnectPlaces/
  CreateObject/ChangeAccess with no permanent ids, prices, stats or "set any field"; temporary refs resolved at commit and groups
  commit whole; permission from the situation (CreationContext enforced in Python); validation including recorded absences; situations
  "proposed around an engine-set core". First features in order: explore an unspecified part of a cave; ask for a specialist who does not
  exist; then the broader improvisation. Log: no completion entry for Stage 4 itself.
- Stage 5, narration from committed outcomes (L184-199). Scene brief from the outcome; a brief per speaker (immediate situation, want,
  relationship, open promises, last lines; voice last and short; "What a speaker must not know is left out, never stated as unknown");
  each speaker's own knowledge in a shared scene; "The narrator proposes; the engine commits; then the passage is shown" (the model lists
  the actionable things it introduces as structured fields; engine validates; accepted become entities; passage revised if refused);
  regex adoption becomes a diagnostic; "No independent authority" for the narrator. Done when no actionable feature without a
  registration and prose contradicting the engine is a hard failure.
- Stage 6, memory, canon and obligations (L200-220). Six kinds of continuity with states (identity, circumstances, obligations
  "active, then fulfilled, broken or released. Never by age", recent talk window, significant experiences, beliefs and rumours as
  claims with source and sureness); three separate records (happened, witnessed, believed); retrieval with a budget per kind. Done
  when a promise survives 24 or more dramatic memories, a lie stays a belief, a broken promise is remembered as broken, and blind
  readers' continuity notes improve.
- Stage 7, the scene object split into services (L221-226). Not a stage of its own: family by family; services take what they need;
  "scenes coordinate services; services use rules and repositories; rules never call the model, print or save; model answers enter as
  proposals; narration gets committed outcomes and the facts it may tell". Standard: "adding a new interaction should not need an
  understanding of the whole scene lifecycle." WorldScene about 775 methods over 36 classes.
- Stage 8, effect pipeline and composed fighter (L227-234). Extensibility, not a balance emergency; "changes no numbers"; record
  behaviour first as fixtures; effect families (stat modifier, damage redirect, triggered reaction, status, movement, summon); explicit
  stacking order (flat, additive, multiplicative, bounds) and damage order; redirected damage carries its cause id; one calculation
  gives value and explanation; "Keep the guarantee that data cannot promise what code can't run"; a composed Fighter with one writer
  per field.
- How Gemma is used within the budget (L235-290): see F for numbers. Requirements, not options: engine-enforced turn budget; optional
  calls (party talk, remarks, ambient) deferred; one writer per turn; author ahead (background, abort the moment a turn starts); LoRA
  (train the interpreter first, "Train only on answers that read well"); smaller model for understanding if the corpus holds;
  "No passage for a turn where nothing changed" ("thirty minutes pass" 116 times in one run); prompts ordered for reuse; context to fit
  12 GB; "Gemma as dungeon master": the engine offers "a short menu of valid next moves", Gemma picks "as an index and a reason", with
  an engine ledger of open hooks; per-task sampling; thinking tried only on the focused adjudication call.

### C4. "Throughout" rows (plan L291-309), all quoted in substance
- Typed state: a hire's fields become typed parts (WHO, TALK, STANDING in engine/party.py:170-173) with explicit operations; "The
  world-state blob splits into small queryable parts instead of one row read whole every turn."
- Retention: "Every new store gets a cap or a window from day one, with one append path and compaction that keeps unresolved
  obligations and consequential facts."
- Randomness: "Done first, in Bundle A": the unseeded scene and combat generators become named streams per operation; world randomness
  keeps its stable string seeds (scenes/world.py:107, scenes/combat_scene.py:151).
- Validators: an explicit list of startup checks in place of one long function (engine/data_check.py:41).
- Saves: "Keep the version framework. An incompatible save is refused with a clear message and the offer of a new game; it is never
  deleted quietly. No converters for pre-alpha save shapes. A few old saves are kept as test fixtures."
Acceptance (L310-334): each change has a test and a full suite; nine named tests (repeat after timeout makes no duplicate; failure
halfway leaves no partial records; save switching leaks nothing; reload rebuilds the same; a stale proposal cannot overwrite newer
state; a proposal cannot get round the economy; creation cannot contradict a recorded absence; a narration failure keeps the committed
outcome; new content works through ordinary movement, talk, trade, save); night runs with fixed settings, hard failures "prose that
contradicts the engine, facades, any state-consistency count, and any turn over 60 seconds on the RTX 3060 profile"; blind readings at
Stages 4 to 6; "Never optimise phrase variety at the cost of readability"; "Approaches open to the player" count; two whole-path
scenarios (cave mouth blocked and companion witness with injected model failures; specialist and workshop).
Kept as is (L335-336): combat numbers, gear, spell ranks, progression, crafting, SQLite, YAML content, startup validation, the model
gateway, evaluation tools. The one open decision (L340-343): each action its own operation (recommended) vs the whole line one group;
the owner chose the former (GOALS L230, 2026-11-02).

### C5. Where the log stops
The last paragraph of the docx (plan L358) is "The prompt cache (f535 to f539, commits 0d3bf63 to 3e987dc, 2026-11-06 to 07)"; the
one before it (L357) is "Bundle F built (f514 to f532 ... 2026-11-05 to 07)", with "f530, one profile per minimum card, waits for a
night on a real card". The log has no entry that closes Bundle D or Bundle E (it stops at "Bundle E's fourteen design questions
decided ... Building starts with f493 and f494", L356); GOALS and git show those built (D). The export contains no Stage 4 or later
tabs, and the tab texts it cites (Bundle B to F survey, design and brief tabs) are not in the docx text. The log is not updated past
2026-11-07, though the file is dated 2026-11-10.

## D. What of that plan is already built (evidence from GOALS, ROADMAP, design docs; git log subjects for feature ids)
I did not read code. For feature ids I used the plan log and, where it was silent, `git log --oneline` subjects (read-only).

| Item | Status | Evidence |
|---|---|---|
| Stage 0 (f434-f437, f433) | built | plan L74-79 (commit 50de451) |
| Bundle A: seeded dice, replay recorder, rerun, real-card timing | built, except the timing on a real 3060 (not found; the card used is the owner's 4070 Ti Super) | plan L28-35 (f438-f443; A4000 scaled f444/f446); GOALS L160 (4070 Ti Super profile 2026-11-23, data/measured/card_profile.yaml); GOALS L229 says revisit "after a recorded night is re-timed on a real minimum card" |
| Bundle B / Stage 2 (CampaignSession, CampaignWorld, bus per session, rollback by snapshot) | built | plan L117-120 (f450-f458, "Bundle B is done", 2026-11-02) |
| Bundle C / Stage 3 executor, budget, deferral, recovery | built; "prepare then commit" only partly: the other families stay inside their operations (RECORDED) | plan L137 and L135 (f459-f471); CLAUDE.md L27-29; doc 45 section 1 item 4 (lines 78-82): "a ratchet still lists eighteen model tasks as asked inside a transaction, where the plan says none is" (doc 17 had said none) |
| Bundle D / Stage 6 memory, speaker brief, obligations | built | GOALS L224-225 (f476-f490); git subjects f475-f490 (f477 time words, f478 typed memories, f481 obligations, f482 claims with source, f483, f484, f485-f489 talk asked outside, f490 "closing, measured against the baseline"). Plan log has no "Bundle D done" entry |
| Prompts ordered for reuse, context fits 12 GB | built in part | plan L357-358 (f535-f539 prompt cache; f536 slot for the understanding); GOALS L300-303 open question on the slots |
| Bundle E / combat onto executor | built | GOALS L221-222 (f493-f510); git subjects f494-f510 ("f510: closing Bundle E") |
| Stage 8 (effect pipeline, composed fighter) | built | git subjects f504-f508 (kinds and stage tables as data; one damage calculation; stacking stages; statuses as rows; composed Fighter "and several player fighters in shape") |
| Bundle F / runtime (llama-server, interface of its own, the old server out) | built; f530 (one profile per minimum card) not built, waits on a real card | plan L357; GOALS L216-220; data/runtime/server.yaml and data/tools/cards.yaml exist |
| Stage 7 (scene split into services) | partly | git subject f503 (services/fight.py); doc 45 section 1 (lines 68-73): "a scene still has one actor"; counts of self.player in doc 45 4.1; ROADMAP phase 3 (f628-f641, doc 45 line 65) built groundwork "declarations and tested parts, not a second character" |
| Stage 4 situations and the ruling | partly | GOALS L213-215 (f540-f549, f546 onward), L185-L207 (f559, f603 act path, f594-f604); typed creation proposals (CreatePerson etc., CreationContext) not found in GOALS or docs except docs/design/41_plan_audit.md; reference layer / provenance not found |
| Stage 4 first features (cave part; specialist) | not found as named features | GOALS L233 states the principle; ROADMAP phase 2 lists doc 01/02/05 steps instead |
| Stage 5 narrator-from-outcomes (structured fields, register before shown, regex adoption as diagnostic) | not built; partly replaced | doc 42 lines 1223-1227: "The rebuild plan's Stage 5 is not superseded by this plan"; doc 42 line 529-550: first use trial 5a, "a decision of its own" on Stage 5's timing; GOALS L167 B3 plain prose removes JSON fields; GOALS L161 engine states results before prose (f806-style facts, doc 40) |
| Stage 5 "one writer per turn" | not found | doc 41 line 108: "carried by no repo doc. Does it stand?" |
| "Author ahead, narrate now" background authoring | partly | GOALS L198 f599 births for every tier; L208 background slot; L216 background beside turn after put off twice |
| LoRA / training | not built | GOALS L162 ("a trained reader once the corpus has grown"), L195 adapters off in group scenes; ROADMAP phase 5 "doc 09 section C (training) once the prompts are stable" |
| "Gemma as dungeon master" menu of moves, hook ledger | not found built | GOALS L164 closes decide-then-speak; docs 57/58 propose a dungeon master on Codex branches (proposals) |
| Smaller model for understanding | not found | plan L258 only |
| "No passage for a turn where nothing changed" | not found | plan L259 only |
| Typed state / retention Throughout rows | partly built | GOALS L182, L204 (players table and four world lists into tables, migration v17 per doc 45 line 66) |
| Randomness Throughout row | built | plan L28-35 f439; doc 45 "Already rules" (dice from bound actor's streams) |
| Validators list | not found | no row says it was done |
| Operation group size decision | decided | GOALS L230 |

## E. The older reviews (Downloads, Oct 31 to Nov 14; all earlier than the 60-second budget decisions of Nov 2-5)

1. Meravia Infrastructure review.md (file 2026-10-31, snapshot code dump, no date inside; 343 lines). Assumes pre-alpha and
   recommends a rewrite of runtime structure, keeping the architecture: typed world state (WorldState, PlaceState, PlayerState,
   Hire), one Effect type, split Fighter, TurnResult, combat/ package, session replay harness, seeds registry, save schema version and
   migration registry, one intent package, data_check as a registry. Defers splitting pulse/events. Later: pre-alpha adopted (GOALS L235);
   typed state, Fighter split, replay, seeds, migration framework all appear in the plan (Throughout rows, Stage 8, Bundle A); the "one
   Effect type" was narrowed by the plan to "effect families, not one generic modifier" (plan L230); a code-level canon.py `del` bug
   claim is unchecked here.
2. Meravia_Infrastructure_Overhaul_Recommendations.txt (file 2026-10-31, snapshot f8543cb, 1,054 lines). The source of the plan: campaign
   state and turn execution together, open-ended actions as proposals of composable effects, unified entities, narration from committed
   outcomes ("no independent authority"), NPC memory by kind, scene object into services, keep simulation and combat numbers, plus
   Addition 1 (typed creation proposals, CreationContext, prepare-and-commit, atomic related creation, operation ids, validation with
   recorded absences) and Addition 2 (executor, outcomes, effect families, named randomness and replay, retention, migrations, eight-stage
   sequence). Plan L345 lists it as Source 1; nearly all of it is adopted into Stages 1 to 8; the migration-extension item the plan
   rejected ("No converters").
3. Meravia Overhaul Critique.md (2026-11-01, code at 1d032ad, 377 lines). A point-by-point answer, verdict table (agree, partial, disagree).
   Agrees with the save leak and executor; disagrees with leaving narration with no authority to create ("The owner wants a narrator who
   can create"), with leaving uncertain proposals unresolved ("The game should rule when it can ... ask back only when the meaning is truly
   ambiguous"), and with keeping prose adoption only as a diagnostic; moves effects and Fighter into the overhaul because of the pre-alpha
   row; adds Stage 0 (two live bugs), says "The interpreter is the gate on however they want"; ends with the one owner decision (group
   size). Adopted: Stage 0, Stage order, the "narrator proposes, engine commits" line (plan L190-195), the group-size decision (GOALS L230).
   The plan chose "diagnostic" only for regex adoption (L197); the 2026-11-23 doc 42 later held Stage 5's timing for a decision of its own.
4. Meravia_Code_Quality_Review.md (2026-11-01, snapshot f8543cb, 259 lines). Ten ranked findings (shared world between saves; rolled-back
   turn leaves success on screen; ruling outage authorizes impossible act; canon fails open; narration promises features before
   registration; memory window starves recent promises; unbounded costs; scene as service container; per-call not per-turn retries; tests
   not proving contracts) and "An architectural rewrite is not justified by this review" (consolidate instead). Recommendation order:
   isolation and turn recovery, ruling and canon failure, explicit affordances, memory, services. Adopted by the plan as Stage 0-3 and 6;
   the "no rewrite" stance was not adopted (GOALS L235). Also notes `PROSE_MAX_TOKENS = 2048` and "Keep every field short" in the retry
   as in tension with "no length limits"; I did not check whether that is still true. 221/221 tests then.
5. gemma implementation meravia.txt (file 2026-10-31, 269 lines). A shorter copy of Addition 1: Gemma proposes CreatePerson, CreatePlace,
   ConnectPlaces, CreateObject, ChangeAccess; engine checks, assigns ids and prices; "Gemma should never announce that the restorer
   exists before this process succeeds". It says "your current infrastructure is not ready to grant it broadly". Adopted in the plan's
   Stage 4 text; the typed proposals themselves are not found in later GOALS rows (see D).
6. meravia_review_2026-11-15.md (2026-11-14 on main 84fc7cd, 318 lines). After Bundles A to F and phase 2. Finds: facades still true in every
   town and building (rec 1, doc 05 steps 3 to 5 have no phase in ROADMAP); an act's side effect read from the player's words (rec 2, a
   "block" effect from "behind the bar"); balance tools broken; refusal service with reason codes (rec 4); swallowed faults (rec 5, later
   f781 per git subject); window tests skipped in CI; night dash count; main attributes; arcs and roadmap stale; long-campaign cap test.
   Says rec 2 and 8 need the owner. Later: the owner's 11-16 and 11-22 rows moved to f603-f619 act effects; a "refusal service" is not
   found in GOALS; GOALS still lists main attributes as an open question (L298); ROADMAP is still the Nov 10 text (see H).
7. Meravia_MUD_and_Multiplayer_Design.txt (2026-11-02, 287 lines). MUD precedents (Discworld, CircleMUD, Achaea, AresMUSH, Stardew) for a
   four-player campaign: "One authoritative campaign; multiple character perspectives and active scenes"; separate campaign membership,
   party membership, following, scene participation, connection status; fact vs observation vs belief vs communicated claim; a
   scheduler; a hybrid of local combat and coordinated time advance; "four active adventurers total"; host-owned campaign. Not in
   Downloads' date range of the plan; later the owner decided no cap of four (GOALS L227), "the place keeps the clock" (L195), parties
   share one scene and clock, and parties come first (L157), which differ from this doc (see H).

## F. Budgets and hardware

| Number | Value | Source |
|---|---|---|
| Longest turn on the minimum card | 60 s of model time, required path only (understanding, outcome, passage, their embeds) | GOALS L229, L234; data/rules/budget.yaml limit_seconds 60 |
| Budget margin / floor / reserve | 5 s / 8 s / 20 s; chars_per_token 4.0 | data/rules/budget.yaml (header) |
| p95 turn target | "about 45 s", p99, timeouts, deferrals recorded | GOALS L207 (2026-11-08) |
| Minimum cards | RTX 3060 12 GB (CUDA) and RX 7600 XT 16 GB (Vulkan) | GOALS L218, L229, L234; data/tools/cards.yaml minimum |
| What "at the minimum" means | NVIDIA 12 GB or more via CUDA, or any 16 GB or more via Vulkan, whole model on the card | GOALS L216; data/runtime/server.yaml machine: minimum_cuda_mib 12000, minimum_vulkan_mib 16000 |
| Card that decides for now | owner's RTX 4070 Ti Super 16 GB; 3060 estimates "shouldn't dictate gameplay"; 60 s on the minimum cards stays the long-term target | GOALS L160; data/tools/cards.yaml priced_on |
| Owner's-card speeds (2026-11-23, 42 turns, 266 calls) | reading 1,891.3 tok/s; writing 102.9 tok/s; embed 0.007 s a text; median turn 6.6 s, p95 14.9 s, longest 27.4 s; fits 8.9 of 16 GB | data/measured/card_profile.yaml |
| Public card specs used for scaling | 3060: 360 GB/s, 12.7 TFLOPS; 7600 XT: 288 GB/s, 22.6; 4070 Ti Super: 672, 44.1; 5090: 1792, 104.8 | data/tools/cards.yaml |
| 3060 estimate from the A4000 night (2026-11-01) | reading 757 tok/s, writing 31.7 tok/s; median turn 23.9 s; 95% under 60.9 s; longest 157.5 s; 12 of 204 turns over 60 s (A4000 measured 1,144 / 39.5; 18.6 s median; 47.3 s p95; 144.5 s longest; 5 of 204 over) | plan L265-283 |
| After the prompt-cache work (2026-11-06/07) | 3060 longest turn est. fell from 142 s to 75-89 s; 5 of 40 turns still over a minute by estimate | plan L357-358 |
| Context | two slots of 16,384 tokens each (the server is started with twice it); one slot for the understanding alone, one for every other call (f536) | GOALS L216, L300-303 (open question); data/runtime/server.yaml server.slots 2, slot_ctx 16384, slot_of |
| Memory fit | the 8 GB card cannot hold the 12B model with two slots; the 32,768 context peaked at 10.0 GB on the A4000 | GOALS L234; plan L284 |
| Model | gemma4-12b GGUF, 7,381,383,680 bytes; llama.cpp b11963; embedder nomic-embed-text (ctx 2048, its own server, may move to the processor) | data/runtime/server.yaml; GOALS L216 |
| Server settings | batch/ubatch 1024; draft_n_max 3 (pod: 75% accepted, 1.55x writing); RAM prompt cache off (0 MiB); kv f16 (q8_0 broke three narrations); ctx_checkpoints 32 | data/runtime/server.yaml; plan L358 |
| Timeouts | hang guard 1,800 s (30 min) for a machine below the minimum; load up to 300 s; background call waits at most 120 s then runs beside the turn; background slot 120 s | data/runtime/server.yaml; GOALS L216; GOALS L208 |
| Model calls per turn | about 4 on average (3,981 turns, 15,769 calls); worst turns chain 13 to 23 | plan L237, L254 |
| Where model time went (f425 night) | narrating 58%, understanding 20%, voicing 16%, authoring under 6% | plan L238-252 (later version L289 gives 41/15/13) |
| Thinking | off for every task | GOALS L208 |
| Sampling | top_k 64, top_p 0.95, min_p 0; repeat penalty 1.0 over 64 for untuned tasks; prose 1.15 over 256, speech 1.12 over 192, dialogue temperature 1.0 | GOALS L217, L273 |
| Output allowances | a situation's parts: answer room 1,400 tokens; no length limit on story; t_max_predict_ms never a writing limit | GOALS L209, L203 |
| Deeds per line | 15 | GOALS L267 (Q31), L150 (trial copy); doc 42 line 53 |
| Memory caps | about 150 rows per townsperson, 80 per hire (tuned from first night); 2 new people per rare or campaign situation, 2 a day in a town | GOALS L224, L215 |
| Budget retention | 200 operations in a save; deferred optional calls wait 3 turns | data/rules/budget.yaml retention |
| Parallelism in the test suite | `-j 4`; 267 tests at the end of Bundle C; 413 of 414 at 2026-11-14 | CLAUDE.md L24; plan L137; review 2026-11-15 line 8 |

## G. Multiplayer: what an engine must do so several players can act (docs/design/45 section 2, 7.3; GOALS L156-157, checklist 8)
1. The brief says whose each thing is: a character (by id), the scene, the turn, a place, a person, a fight, the campaign, the process,
   or one call; "The player's" is not an owner (doc 45 line 157-160).
2. Engine code takes a character or fighter id and hands it on (`ws.player_of(actor_id)`, `fighter_of`, `purse.move(character, ...)`);
   never `store.load_player()`, `ws.player` or `combat.player` to mean the human at the screen; an id given and not resolving is an error
   (lines 164-173).
3. Saved or recorded things say whose: no new row or key that silently means "the player's"; turn-record rows carry `of`; questions,
   offers and quotes are looked up with `who=`, never `find`; a time kept in a row says whose clock (place's or character's) (lines 202-213).
4. What someone knows is a map by character id on the thing known; no bare flag on a world row (lines 226-230).
5. No module state: new state goes in the turn's registers, the actor's caches or the save; a module name is declared in engine/owned.py
   with its true scope; a scene never installs a callback into a module (lines 238-240).
6. A view is built for a viewer's id, found once at the top, and changes nothing it reads (lines 249-251).
7. New words add no "you" debt where a form without a person exists: fight lines through who()/whose()/vb(); result lines drafted verb
   first (lines 260-265).
8. The second case is a second character: tests run the code for a character who is not the scene's own and check the second's
   state, never only the lone character renamed (lines 282-290; harness: simlib.stood_beside, simlib.two_characters, a fight with a
   second character).
9. Already rules: dice from the bound actor's streams, new model calls before the transaction through the gateway, time written only by
   the actor's clock, output through the channel (lines 312-316).
10. Order (owner 2026-11-24; 7.3 proposes stages, none approved by that answer): A1 two characters in one scene proven in the harness on
    the stub; A2 one party plays at the host's one window; B the wire (local transport, reconnect); C a card each; D Steam; E1 parting
    on one clock; E2 place clocks; F simultaneous action (store for several writers, calls moved out of transactions) (lines 1020-1029).
11. Nothing playable before three designs exist: the beat, the words for several readers, the fight for several humans (line 1033).
12. A member whose connection drops needs a rule from stage B; working answer: set aside out of harm and stood beside the party on
    return (line 1042-1049). A fallen party wakes at each member's own last rest (GOALS L157). Not decided: whether members who wake
    apart are one party; whether a waking member waits on a player already there.
13. Do not rule out players fighting each other (a fight's sides stay data) (doc 45 line 167-169; GOALS L195).
14. Knowledge: what is learned of a matter is known to every character in the scene when learned and to no one elsewhere until told or
    found (GOALS L195); joining a running campaign waits for E1 (doc 45 line 1050-1053).
15. Doc 45 section 2.3 lists what the rules do not solve (not read in full here).

## H. Stale or contradictory between the sources
1. The two GOALS copies differ by two rows (section 0). Main lacks the 2026-11-27 cap-15 row and the c163 narrator-judgment row; doc 42
   (trial copy, line 53) already cites the cap-15 row, while main's doc 42 differs by line endings.
2. The plan docx header says "Nov 1, 2026" and the top paragraph says "bundles A to E" and "nine tested stages"; its own log runs to
   2026-11-07 and covers Bundle F, which the "Build order" table omits (plan L3, L7-27, L357).
3. ROADMAP.md (2026-11-10) is stale: it lists phases 2 to 5 as future, lists "waiting on the owner" items (arcs, balance numbers) that later
   rows touched, and says the rebuild plan "lives outside this repo" with "Bundles B to F, Stages 3, 4 and 8" while GOALS shows those built.
   It does mention the party-first order from 2026-11-24. docs/design/README.md is the advisor delivery note (it lists docs 01 to 11 only;
   docs 12 to 63 exist). The 2026-11-14 review already said both were stale; neither changed (both files are identical in main and trial).
4. The plan's Stage 3 "model calls happen before the write transaction ... none inside" against doc 45 section 1 (lines 78-82: eighteen
   tasks still inside) and f470's RECORDED list (CLAUDE.md L27-29).
5. Plan Stage 5 ("narrator proposes structured fields; regex adoption becomes a diagnostic") against GOALS L167 (B3: prose leaves JSON for four
   narration tasks) and doc 42 lines 529-550, 1223-1227 (first use is a bounded trial, Stage 5's timing held for a decision). Not settled.
6. Old plan: "Gemma as dungeon master" picks from a menu of next moves; GOALS L164 closes "decide then speak" and says what a person does is
   engine-chosen, "not by a second model call". Unclear whether the menu idea survives.
7. 60 seconds on the 3060 (GOALS L229, L234) against "the 3060 estimates shouldn't dictate gameplay" (GOALS L160): the long-term target
   stays, but 3060 behaviour is knowingly unmet today. Plan L284 and L358 still quote estimates from the Nov 1 and Nov 6 nights, not the 4070
   Ti Super profile.
8. Slots: GOALS L216 and L220 say "two slots of 16,384 tokens, the turn's and the background's"; GOALS L300-303 (open question) and
   data/runtime/server.yaml say the understanding has slot 0 and every other call slot 1. The decision was never confirmed.
9. Context: plan L261 says NUM_CTX 32,768; the shipped setting is 2 x 16,384 (server.yaml). Plan L35 numbers (A4000 estimate) replaced by
   data/measured/card_profile.yaml.
10. Multiplayer: GOALS L227 (2026-11-03) "each player gets to bring along 1 companion ... until there are 3 humans" is replaced by L195
    (2026-11-12) in the same text; L228 says time is "open until researched", settled at L195 ("the place keeps the clock"). The MUD design
    note (2026-11-02) assumes four players, "four active adventurers", and a hybrid time policy; later rows reject a cap of four and set
    parties on one clock. Doc 45 7.3 is "mine ... no stage is approved by that answer".
11. GOALS L206 (f559) says ruling failure asks the player back "for now"; GOALS L185 says that path was retired for non-fight acts at f603
    except the road. Row text is an interim note, not removed.
12. GOALS L166 says a prose check "lets the second answer stand ... never a fixed line"; GOALS L161 and L163 say the engine states trade, item,
    kill and refusal results before prose which may not contradict them. L161 states which rule wins for those claims.
13. GOALS L161: "a line's cap of deeds is three for the hour, fifteen still the aim"; the trial copy L150 raises it to 15; L267 (Q31)
    said "15 works for now" earlier.
14. The 2026-11-10 rebuild plan versus doc 63 (2026-12-01): the plan keeps one atomic operation per action but does not say each step carries
    its own typed words (doc 63 R2); doc 63 says nothing in trial 62 is built from it.
15. Owner's older reviews: the 2026-11-01 code review says "An architectural rewrite is not justified"; the same-day critique and the owner's
    pre-alpha row (GOALS L235) say rebuild now. The owner's later words (MEMORY.md: "Engine rebuild likely", 2026-12-01) are not in GOALS or
    any design doc I read: not found in the repo sources; they come from the session's memory index only.
16. CLAUDE.md names doc 45 section 2 and f470; GOALS L156 says docs 42's remaining rows follow the eight rules. doc 42 itself is "written
    against play/faults at a4b37a7 (f806)" (line 4) while the code is past f867; counts in docs 42 and 45 are dated.
