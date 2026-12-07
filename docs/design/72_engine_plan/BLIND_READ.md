# Doc 72, read blind: the first read, 2026-12-03

**What this is.** The findings of a fresh reader who was given `72_engine_plan.md` (its third draft, as first
assembled) and the code, with no history, no earlier drafts and no reviews. A `Plan`-type helper on Opus. It was
told to open no other file under `docs/`, to run nothing, to trace four scenarios, and to list every choice it had
to guess. Sections G, C, U and V below are the reader's own words, shortened only where a line ran long. The
answers and traces before them are summarized by the author of doc 72. The second read, of the parts changed
after this one, follows at the end of this file.

**What the reader was asked.** Four short questions (where to start; what is ready; whether B1 to B4 change what
a player sees; in which stage `pick_up` is moved). Then four scenarios. One: a pack of venison x2 from a wolf and
venison x4 from a boar, and "I drop five venison", after B1 to B5. Two: a pick-up from a corridor with nothing
shut, and a doorway with a coal chute barred from within, for four standing places. Three: what a second character
is sent after a reload when they only look, outside and inside. Four: "I move the ivory plaque to the door" ruled
as the slate slab, then the slide, the lean, and the crate and the lamp.

## The answers and the traces, in short

- **Where to start:** the trial branch, B1 first, nothing approved yet. The reader found three things unclear:
  five failing files in one place and seven in another; which decisions gate a build; and where B6 stands.
- **What is ready:** as the document says, with one finding of the reader's own: stage 4a was not buildable as
  written (below).
- **B1 to B4:** B1, B2 and B4 change nothing; B3 changes the cap for loose things, through four callers, and D4 is
  open. As the document says.
- **`pick_up`:** stage 4a, and no part of the document says otherwise.
- **Scenario 1** came out as the rules give it: lot A is bound because it is listed first; the mover takes two of
  A and three of B; the ground holds A x2 (wolf) and a new entry x3 (boar); two rows; two "Left here" lines; the
  narration "The player sets down venison x2 and venison x3 and leaves it here."; and, with the passage lost, the
  two lines alone or with "You get it done." by D2. The reader noted that a player sees two lines for what looks
  like one good, and never the reason.
- **Scenario 2:** the corridor pick-up succeeds by `with_it`, which is not settled (D15). For the coal chute map
  the reader worked every cell from the rules and found every cell of the document's table right.
- **Scenario 3:** the reader's table of the narrator's request matched the document's, and it marked the page as
  a guess about a model.
- **Scenario 4:** caught by C2 in `placing.check`, before any roll; the plaque stays; today's refusal line. The
  other three lines came out as the document says. The reader added that the crate and the lamp is rolled.

## G. Choices the reader had to guess, where players would see different things

1. **How `pick_up` binds (8.7 against 4.5 and D10).** 8.7 calls `resolve` and has no hand-on. 4.5 says the
   hand-on "lands with `pick_up`". The recommended form ("`bind` gains one parameter, `only`") is not run and does
   not say how `only` interacts with the ordering of what the line just moved. Player: "drop the torch, then pick
   it up". As written, "it" is a small word, so nothing resolves and the last branch narrates picking up "it" as
   scenery with nothing kept. With the hand-on: "Now in the pack: torch".
2. **The expected baseline.** 0.1 says five failing files; 11.1 says seven were explained. A builder who sees six
   or seven failures either stops or proceeds.
3. **Which rulings gate a build.** 0.2 omits D30 (every build), D9 and D2 for B5, and D9 and D10 for 4a. A builder
   starts or waits.
4. **Pick-up narration.** 8.7 narrates "The player picks up {name}." with `ref.name`, so no count ("torch", where
   today it is the label, "torch x4"). It says the same on a part delivery. 8.12 does not list this, so a builder
   may keep the label or use the name.
5. **Article and capitals in the new lines.** "{What} keeps it so" is to use "the name with its article", and
   `told_of` uses "{what, with its article}". No function adds an article. The runs show "Left at the doors: ash
   quarterstaff." but "Now at the slate slab: the ivory plaque." Players could read "The ash quarterstaff keeps
   it so.", "Ash quarterstaff keeps it so." or "An ash ...".
6. **D15 option two** has no specification. If the owner picks it, the builder invents what "the parts just
   beyond it" means: one level deep, either face, an open place with several entries.
7. **A stopped walk that "comes up to" the part (D18).** `reach_part` writes a `moved` row, changes the spot, and
   runs the part's sign, which can trigger a hazard check on a first walk in, all inside a refused walk. The
   document does not say whether the hazard and sign run, or whether anything is narrated.
8. **The ground-to-pack branch for gear (D19)** is prose only. The `gained` row's `item`, `lots` and `quantities`
   for appended gear, and how the ground entry is removed, are guessed.
9. **A partial roll on a ruling that both moves and changes state without `held_by`** (the crate and the lamp,
   4b). "A state with `held_by` is refused with the moves" can be read two ways. The crate is either moved or not.
10. **The minutes spent by a no-roll placing** (4b) are not stated.
11. **A shared scene in scenario 3.** In one scene serving two characters the request would mix two people: the
    place, the spot and the gear come from the scene's own player; `told_of` and the ground filter use the acting
    character. The document does not address this.

## C. Contradictions

1. 0.1: "Five test files fail on the branch as it stands". 11.1: "941 of 948 passed and the seven were explained".
2. 0.2, row 4a: "It reaches no player's typed line". 0.3: "Stage 4a changes what picking a thing up shows (8.12)".
3. Which rulings gate which build: 0.1 says to check the build's row of 0.2, but D30 says "Blocks: Every build"
   and no row names it; 0.2 gives B5 "D1, D11 to D14" where 4.6 says "D11 to D14, with D9 and D2"; 0.2 gives 4a
   "D1, D15 to D24" where D10 says "Blocks: B4 (its scope); 4a" and 8.12 P6 says "Waits on D9".
4. Section 7: "Stages 0 and 1 do not gate builds B1 to B5 or stage 4a." 11.3 places D36 under "Before any build".
5. 8.3: "Under both rules for reach this table is the same." The same section's second rule refuses the corridor
   row's "yes, yes".
6. 8.7: "It follows the handler shape of 4.5", then gives `on_pick_up(self, intent, text)` with `resolve`. The
   shape of 4.5 is `on_<kind>(self, intent, text, *, chosen=none)` with `holding.bind`.
7. D10 option two says the hand-on "still cannot fire until `pick_up` is moved". 8.7 says the rule is not in the
   handler as run, so it never fires even after the move.
8. Self-sufficiency. The header says this file and the repository are enough, and section 4 says a builder needs
   "this section and the repository, and nothing else". But 5.2 points to doc 70's survey S04, 6.3 to its survey
   S02, 6.1 to doc 71, and appendix A to doc 45. Section 12 still held two unfilled placeholders.

## U. Terms, records or functions not defined well enough to build

- `merged` (4.4): "pieces that cannot stay apart, in order" is garbled.
- `bind(..., only)`: not specified (8.7).
- "With its article", `{Shows}`, `{What}`: no rule for capitals or for adding an article. The endings a model's
  list is given are not in the `held` block, so where their words live is unstated.
- The startup check for the `held` key and block of `features.yaml`: the document says it "must learn" them and
  nowhere says what it checks or where.
- "The two requests that list the ground" (8.9): not named. The filtered `ground_here` has more callers that are
  not addressed.
- Commitment 5's fence: "Holds outside a fight written by two functions only" does not say which two.
- "The reason `check` gave ... is kept in the record" (9.4): which row and which field is not said.
- "The act's own note leaves out what a receipt has already said" (9.1): no rule is given.
- D19's gear branch of ground to pack: prose only.
- Depth 2 in the maps: authored parts get depth 0 or 1 only. A corridor at depth 2 exists only for grown parts,
  which the document does not mention.

## V. Verdicts

- **B1: Yes.** The small extras are the test numbers at build time and the test of two owners' lots, which the
  document itself asks for.
- **B2: Yes, with small questions.** D2 and D3 must be ruled.
- **B3: Yes, with small questions.** The `merged` wording; the exempt list is sized from the first scan, and the
  count with `.pack` has not been run; D4 to D8 must be ruled.
- **B4: Yes, with one question.** D10 picks between the two given forms. But D10 "yes" pushes unspecified work
  into 4a.
- **B5: Yes, with small questions.** It also needs D9 and D2 ruled, which its row in 0.2 omits. The narration
  "...venison x2 and venison x3 and leaves it here." is clumsy but specified.
- **Stage 4a: No.** `on_pick_up` is specified two incompatible ways, and the recommended form is unspecified and
  was not run. There is no rule for articles and capitals in the new lines. The `features.yaml` startup check is
  unspecified. The ground-to-pack gear branch is prose only. The side effects of a stopped walk that comes up to a
  part are undecided. D15 option two cannot be built if the owner chooses it. The gating list in 0.2 omits D9 and
  D10.

## What was done with each finding

| Finding | What changed in doc 72 |
|---|---|
| G1, C6, C7, U `bind(only)` | 8.7 is one handler now: `bind` with `only`, the hand-on, and `chosen`. It was typed into the scratch copy and run: "drop two torches, then pick it up" takes the two back (RUN.md, `s4a_1` part 7) |
| G2, C1 | 0.1 says why the scratch run failed seven and the branch is expected to fail five |
| G3, C3, C4 | 0.2's rows are the whole list for each build: D2 and D9 added to B5, D9 and D10 to 4a. D30 and D36 hold no build and say so |
| G4 | 8.7: the narration names what went in by its label, as today's does. Run |
| G5, U articles | 8.8, "How a thing and a part are named in the new lines" |
| G6, C5 | 8.3 says the other rule is not specified here and must be written out and run if chosen; the false sentence about the second table is corrected |
| G7 | 8.3: coming up to the part is an arrival like any other, then the refusal follows |
| G8, U gear branch | 8.5 gives the branch as pseudocode |
| G9, G10 | 9.1: what a partial refuses, that the crate and the lamp keeps its roll, and that an act's time is today's |
| G11 | 8.9, "One scene, one character" |
| C2 | 0.2's row for 4a says what it does change |
| C8 | 0.5 names the two lists pointed to and not repeated; the placeholders are filled |
| U `merged` | 4.4's wording mended |
| U startup check | 8.2 says what it checks; still not run |
| U the two requests | 8.9 names them, and lists the other callers of `ground_here` |
| U commitment 5's fence | Section 2 names the two functions |
| U the reason kept; the act's note | 9.4 and 9.1 say where and how |
| U depth 2 | 8.3 says how the maps were made |

# The second read: stage 4a again, after the first read's findings were mended

**What this is.** A second fresh reader, of the same kind and with the same rule (this document and the code, no
other file under `docs/`), given the text as corrected after the first read. It was asked three short questions
and four scenarios, all on stage 4a, none of them the first reader's: a torch dropped inside a barred cellar; the
walks and the pick-ups of both characters, with a free pack and a full one; "drop two torches, then pick it up",
with and without a step between; two placings that must fail; and the list of every file and function it would
write, with the two data files typed out. Sections G, C, U and V are the reader's own words, shortened only
where a line ran long.

## The answers and the traces, in short

Every trace came out as the document intends: the placing's records, rows and lines; the torch lying at the
cellar and shown to the one who dropped it only; the first character refused the torch and the second taking it;
the second character stopped where they stand and the first brought up to the doors with five minutes gone; the
staff taken back under its own id with "No longer barred: the doors."; the full pack's note and nothing changed;
the two torches handed on to "it"; nothing handed on past a look; the pole refused at a part beyond the bar; the
error for a state no thing may keep. The two data files it typed out are the ones section 8.2 gives.

It found the list of decisions that gate 4a different in three places, and it found that stage 4a changes three
lists a model is sent, where the document had said one row and, in one place, none.

## G. Choices the reader had to guess that a player would notice

1. **Broken loose things.** `position("lying")` requires state "here", but `objects.here` lists things that lie
   "here" or "broken". Read literally, the pick-up drops every broken thing as out of view and then refuses
   "Nothing of that kind is within your reach here.", even in the open place with nothing shut; today they can be
   picked up. The other reading lets "broken" count as having a position; then a broken pole would still keep a
   bar wherever `released` is not called.
2. **Act paths that miss `released`.** `engine/act.py` also breaks a thing an act used ("gave way"), and 8.6 does
   not name it, so its cause stays as a dead record. If mending a thing leaves its part, face and placing as they
   were, the cause stands again, against 8.4's "cannot come back to life".
3. **A stopped walk that moves the walker.** `reach_part`'s return (the part's sign) is discarded, a talk is not
   ended, and no arrival is narrated. Read literally the player sees only the refusal and is silently at the
   doors with five minutes gone. The other reading narrates the arrival, then the refusal.
4. **The `closed` row's `ref`.** "As today" means the part walked to; the part that stops the walk is the other
   reading. It changes what the narrator and the recent turns are given.
5. **`features.lines`.** "Lists a plain state's word only when the state is in effective" may or may not keep
   today's rule of states that do not shut only. Under one reading plain barred doors still read only "Closed
   now: ..."; under the other they also read "Now barred."
6. **Where "(at {part})" goes in `lying_unmarked`:** after the name or after the description; whether a marker and
   a pilot's thing get it; what happens with no viewer.
7. **`targets_for`:** where "at {part}" goes among a thing's words. The state signature now includes the part,
   face and placing, and the reader could not tell what the signature is used for.
8. **`released` with two shutting causes of different states:** in "{What} is free. Still {its shows}: {part}."
   the `{What}` could be the freed thing or the other cause's thing.
9. **A cause's `what`:** the item's name without its title, or its label.
10. **A position on every drop.** Read literally a position, and a number from the save's counter, is written on
    every drop, even in the open place. The other reading writes it only when there is a part.

## C. Contradictions

1. 0.2 ("D1, D9, D10, D15 to D24") against 7 and 8 ("D15 to D24") against the Blocks column of 11.3 (D9 blocks only
   "B4"; D16 blocks "Nothing").
2. Section 8: "No contract, grammar or instruction of any request to a model changes in 4a". D24 option one: "no
   request to a model changes". 8.12: "Row P10 is the one place 4a changes the facts in a request to a model."
   None of these allows for 8.9 changing the list of things an act may name.
3. 0.3 item 4: stage 4a changes "nothing else in play" against 8.12 P10 and the dropped thing's position of 8.5.
4. 4.1 lists the values of `Transfer.why`; 8.5 returns "out_of_reach", which is not among them.
5. 8.11 (holding.py: "`bind` gains `only`") against 4.5 and 8.7 (if D10 is yes, `earlier`, `previous_step` and the
   handed-on branch are written in 4a).
6. Two signatures written loosely: `features.change(part, "opened")`, and `within_reach` given a viewer.
7. 8.1 says the pack gives a new id to whatever it is credited with, in the same sentence as `unequip`, which
   appends without `add`.

## U. Not defined well enough to build

- The `Transfer`, the row fields and the `operation.transfer` calls of the three new pairs. 8.5 says the fields are
  those of the pair's branch in 4.4, and 4.4 has no branch for these pairs.
- The test "no cause fails `stands` after every operation": where it hooks in.
- What a target's state signature is used for.
- `lying_unmarked` and `within_reach` with no viewer.
- The other places an act breaks or hides a thing.
- Whether `released` reads its lines from the data file or from literals.

## V. Verdict

"Yes, with these questions. G1 is a real fault, not a small question: as written, a broken thing can no longer be
picked up anywhere. G2 to G7 change pages or model requests and need one-line answers. The decision list (C1)
must be made consistent before anyone can say 4a may start." On sections 0, 3 and 4: "nothing I read would stop
me building them."

## What was done with each finding

| Finding | What changed |
|---|---|
| G1 | A fault in the design, and in the scratch code. A thing lying broken has a position again, so it is seen and taken as today; and a cause stands only while its thing lies whole. Typed in and run (RUN.md, `s4a_1` part 8). Doc 72, 8.4 |
| G2 | `released` is called at both places where the act changes a loose thing's state, and `objects.change` takes the placing's number off a thing that stops lying whole, so mending brings nothing back. Run (part 8). Doc 72, 8.4 and 8.6 |
| G3, G4 | 8.3 says what the page shows (the refusal alone), that no passage is asked for, that a talk is not ended, and that the `closed` row's `ref` is the part walked to. D18 says the same to the owner |
| G5 | 8.9 says it: today's rule of states that do not shut stays, with one condition more |
| G6, G7, U | 8.9 gives the place of each suffix, what happens with no viewer, and what the signature is for |
| G8, G9, U | 8.6 and 8.8: `{What}` is the thing freed; a cause's `what` is the item's name; the lines are the data file's |
| G10 | 8.5 says a position is written on every thing set down, and each draws a number |
| C1 | 0.2 gives each build its own decisions and names the ones it rests on through earlier builds; 11.3 says the same; D16 holds nothing, everywhere |
| C2, C3 | Section 8, 8.12, 0.3 and D24 now say one thing: no contract, grammar or instruction changes; three lists gain where a thing lies |
| C4, C5, C6, C7 | 4.1 notes the new value; 8.11 names what D10 moves; the two signatures and the sentence of 8.1 are corrected |
| U the three pairs | 8.5 gives the three branches as they ran |
| U the test of causes | 8.13 says it is a helper the tests call after each operation they play; still not run |

# The third read: stage 4a once more, after the second read's findings were mended

**What this is.** A third fresh reader, of the same kind and with the same rule, given sections 0, 4.1, 4.4, 4.5,
8, 11.3 and appendix A of the text as corrected after the second read. Its scenarios were again its own: a loose
pole that keeps the doors barred and is then broken silently, broken by an act, and mended; a walk that is
stopped in the middle of a talk, and what the three lists say afterwards; a staff placed and then moved without
being lifted, and its age; and two questions on the lists of decisions and on what a model is sent. Sections G, C,
U and V are the reader's own words, shortened only where a line ran long.

## The traces, in short

Every trace came out as the document intends: the pair, the `Transfer`, the rows and the two lines of the placing;
the doors open at once when the pole is broken; the broken pole seen and taken ("Now in hand: the boat pole.");
"No longer barred: the doors." when an act breaks it; the bar not coming back when it is mended; the stopped walk's
rows in order, five minutes, no passage and the talk not ended; the two placings of the staff with their
`Transfer` and `say`; the staff gone after three days when it keeps nothing and still there when it keeps the
bar.

## G. Choices the reader had to guess

1. **What a "raw write" that breaks a thing is** (8.4, 8.13). Only `objects.change` takes the placing's number and
   `holds_until` off. If the break goes through it, picking the pole up later shows no "No longer barred", the dead
   record stays, and mending brings nothing back. If it is a direct write of the state, picking the pole up shows
   "No longer barred: the doors." though the doors were open already, mending silently bars the doors again, and
   the broken pole never fades though it keeps nothing. 8.4 says "by any code".
2. **`keeps` against `stands`.** Ageing and the cap read `holds_until`; being shut, seen and taken read `stands`.
   They disagree after any writer that moves or breaks a thing without clearing `holds_until`.
3. **The act's "moved" change.** Today's act code writes `data["part"]` itself and is live in play. 8.6 and 8.11
   allow `released` at two places "and nothing else". If an act moves the pole that keeps the doors barred, the
   doors open, the cause stays as a dead record, and no line is shown. A builder could add a third call or not.
4. **A pick-up where nothing fits.** No narration is asked at all, and a `failed` row is written. Today the game
   narrates the picking up and then the note. Not in 8.12.
5. **Arriving at the stopped part.** `reach_part` "runs as it does today", yet "the page shows the refusal alone".
   A hazard met on a first arrival prints its own line and hurts the walker.
6. **Where the freed line stands in an act:** before or after the act's own note and its passage.
7. **A broken thing in an act's list:** shown "at the doors" or not.
8. **Separators.** Appendix A says ", at {part}"; 8.9 shows "(long, iron shod; at the doors)".
9. **`Transfer.things` for a loose thing:** the record with the new position, or the copy from before.

## C. Contradictions

1. Two lists or three: 0.3 and the opening of 8.12 say two; rule 2 of section 8 and row P10 say three.
2. The separator in an act's list: appendix A against 8.9.
3. "Cannot disagree" (8.6): seen and taken read `stands` and `with_it`, while ageing reads `keeps`.
4. The next passage. 8.3 and D18 say the walker's `moved` row is told to the next passage. The turn's rows live
   one turn and are cleared. The next passage learns where the walker stands only from "(where the player stands)"
   in the list of parts.
5. The lists of decisions that gate 4a, in 0.1, 0.2, 7, 8 and 11.3. By 0.1's own rule the list is every decision
   of B1 to B5 as well; the row of 0.2 and section 8 name only D5, D9 and D10 of those.
6. "The only change" to what a model is sent (8.12), against three other effects: kept rulings asked afresh, the
   pick-up's narration naming what went in, and no narration at all when nothing fits.
7. 4.2 says a mover never changes `Ref.thing`; a branch of 8.5 changes and saves `held.thing`. Harmless.

## U. Not defined well enough to build

- "Raw write": which function.
- "Lying whole".
- `if was`: `position` returns a tuple, and the pseudocode writes `was.part` and `was.placed`.
- The operation and the transaction a test must open for `place`; `source.kind` is "act" even for a test.
- Where the freed line of `released` stands in the act's output.
- What makes an attempt to open kept doors end as "Your action could not be settled...": claimed as run, with no
  path given.

## V. Verdict

"Yes, with these questions. The pseudocode, together with the code, determines every trace above except G1 to G4
and G6 to G8. ... None of these needs a redesign. G1 to G3 do change what a player would see once 4b reaches
play."

## What was done with each finding

| Finding | What changed |
|---|---|
| G1, G2, C3, U "raw write" | 8.4 says what was run (a break through `objects.change` with no call of `released`) and names the limit plainly: a writer that changed a thing's state by another road would leave the placing behind, and only the fence of 4.4 prevents that. 8.6 no longer says the two cannot disagree |
| G3 | A real gap. The act's own move of a lying thing now clears the thing's face, placing and `holds_until` and calls `released`. Typed into the scratch copy of 4a and run: "No longer barred: the doors." then today's note (RUN.md, `s4a_1` part 9). Doc 72, 8.6 and 8.11 |
| G4, C6 | 8.12 gains row P12, and the sentence after the table names the two rows that change when or with what a model is asked |
| G5 | 8.3 says a hazard met on arrival prints and hurts as on any arrival |
| G6, U | 8.6: the freed line is a receipt and stands ahead of the act's passage; the act's note keeps its place |
| G7, G8, C2 | 8.9 and appendix A now say the same: "at {part}" last among a thing's words, for a thing lying whole |
| G9, C7, U `was` | 8.5 says what `things` holds, whose record `held.thing` is, and that `position` returns a tuple |
| C1 | No place counts the lists any more: "the lists of what lies in the place" |
| C4 | 8.3 and D18 say how a later passage learns where the walker stands |
| C5 | 0.1, 0.2, 7, 8 and 11.3 give one rule: a row lists only what its build adds, and a build needs the builds before it built, with every decision in their rows |
| U the test's operation | 8.8 says how a test calls `place` |
| U the attempt to open | 8.4 says the outcome is what ran and that the path was not traced |

# The fourth read: stage 4a, on the committed text

**What this is.** A fourth fresh reader, asked for by the owner, of the same kind and with the same rule, given
sections 0, 3, 4.1, 4.3, 4.4, 4.5, 8, 11.3 and appendix A of the text of commit `e2f7ec5`. Its scenarios were its
own again: a lantern that keeps a dark tunnel lit, looked at, taken after three hours, and left for nine hours and
for four days; doors barred by two things and blocked in themselves; live play in stage 4a with no test involved
(an act of today's kind that moves a pole, a pick-up from another part, a stack that fits in part and not at
all); and the builder's own checklist of tests, decisions and what a model is sent. Sections G, C, U and V are the
reader's own words, shortened only where a line ran long.

## The traces, in short

"Every scenario traced to a single outcome from the pseudocode, and the lines came from the document's own data
blocks, apart from the blockage reason, which comes from today's code." The lantern's placing, the list that
shows lit and hides dark, "No longer lit: the old tunnel. Dark again: the old tunnel.", the tunnel dark after
eight hours and the lantern gone three days after that; the two bars and their two endings; "The boat pole is
free. Still barred: the doors."; the act of today's kind unchanged on the page; the stack of five torches of
which two fit, and none.

## G. Choices the reader had to guess, or that the document settled against its own rules

1. **Must fix. A plain state written while a kept state hides it** (8.4 guarded only "opened"). A ruling or
   existing code writes "dark" on the lit tunnel: `features.change` writes the plain "dark" and tells "The old
   tunnel is dark now.", but the cause still hides it. The page says dark while every list says lit.
2. **Must fix. A walk stopped at a part that is itself shut.** `walk_to_part` brings the walker up to the part
   that stops them without asking whether that part is open. While a thing bars the doors and they are also
   plainly blocked, "go to the cellar" puts the walker at the blocked doors, where a walk to the doors themselves
   is refused.
3. **Must fix. Which changes are refused while a thing holds a way shut.** 8.4 and 8.11 say only "opened"; a row
   of 8.12 says "nothing is opened or cleared".
4. Small. On a pick-up the narrator is told the freed line twice: in the handler's event, and as the row's `say`.
5. Small. Two causes of one state give two identical endings ("Barred from the other side." twice).
6. Small. A second placing that keeps a state the part already has still says "Barred: the doors. ...".
7. Small. A cause that runs out by its own hours stays on the part for ever, and nobody is told. The helper "every
   cause passes `stands`" would then fail on a record that no writer forgot.
8. Small. `Placing` has no count, so a placing moves one unit of a stack.
9. Small. For a ground entry whose recorded part is gone, the words "(at {part})" are undefined.

## C. Contradictions

1. D22 against 4.3. D22 says the note for what did not fit still shows after the passage while "Now in the pack"
   shows before it. By 4.3, in a single action the note is shown before the passage too.
2. 8.4 against 8.12: "opened" alone, or "opened or cleared".
3. 0.3 and section 8 against 8.12 on what a model is sent: "nothing else in play" and "one fact", against "two
   rows change when a model is asked".
4. D22 lists P11; 8.12 says P11 waits on D10.
5. Minor. Ground rule 5 names only `features.yaml` as 4a's data edit; 8.2 also edits `moves.yaml`. The row of 8.11
   for `engine/targets.py` omits the state signature that 8.9 specifies.

## U. Not defined well enough to build

- Which store the lantern of the earlier run was in: the game's data has no lantern.
- Which narrator request the act's own telling uses after it has moved a thing.
- The exact form of the new state signature.
- `standing_face` uses `parts`, which it is not given.
- Whether `move` may draw from the save's counter outside a transaction: it raises there, and every drop now
  draws a number.
- Whether `line_patterns_648` must change for 4a.

The reader also noted what the document had not flagged: many rows of 8.13 were run through the act's path, and
not in the form 4a requires; and 4a gives no search-made list of the tests that play a pick-up.

## V. Verdict

"No, though the problems are narrow. ... Before building, the author must settle G1 to G3. The pseudocode as
written gives behaviour that contradicts the document's own rules in these three, and 4a's tests would pin it.
None of the three can be reached in live play during 4a, because nothing creates a cause until 4b. The rest are
small questions."

## What was done with each finding

| Finding | What changed |
|---|---|
| G1, G3, C2 | One rule in place of the guard on "opened": a ruling's change is refused while a thing keeps the part in a state that would hide it, or that a word which only undoes would have to undo. Typed into the scratch copy and run: a ruling of "dark" under a kept "lit" is refused, and the tunnel's line still says lit (RUN.md, `s4a_1` part 10). Doc 72, 8.4; the row of 8.12 now says what stays and what can still be cleared |
| G2 | The walker comes up to the part that stops them only if that part is open in itself. Run: with the doors barred and blocked, the walker stays in the open place and no time passes (`s4a_1` part 11). Doc 72, 8.3 |
| G5 | The same ending is not said twice. Run (part 11). Doc 72, 8.9 |
| G4, G6, G7, G8 | Said plainly in 8.6 as what the code does; the helper of 8.13 now leaves out a cause that has run out |
| G9 | 8.9: a part that is gone gives no such words |
| C1, C4 | D22 says where the note stands and leaves P11 to D10 |
| C3 | 0.3, section 8, ground rule 7 and 8.12 now name the same four changes in when a model is asked |
| C5 | Ground rule 5 and the row of 8.11 corrected |
| U | 8.13 says the lantern is a loose thing the test makes, which rows ran only through the act's path, and what the builder finds by search; 8.9 gives the signature; 8.3 gives `standing_face` its `parts`; the rest is listed as not traced |
