# Reader 2

Model: Sonnet. Order read: F, N, D. The reader's report, word for word.

---

**Design F**

Strongest: the reading, the check and the telling all use one list. A grammar allows only the codes on that list, so a typed line can only reach rules that exist and are open. Nothing is matched by word, which is the cleanest answer to the first failure.

- reach: Good in principle. It breaks if a 12B model cannot pick correctly from a list of 200 or more entries. A wrong but valid code passes every check, and the design admits this. Choosing all steps before the first one runs also strains lines like "run to the log then lift it". The rebind call helps with that.
- lasts: The best of the three. One store, with rows read by kind and tag, means an effect has a place to land and later rules can see it. The weak spot is that an improvised act leaves at most one row and cannot make an item. The fleece in the pocket may still have nowhere to go unless a rule offers it.
- agree: Fairly good, since names come from the list. Names the narrator adds without listing them go undetected.
- model: One list-choice call plus 0 to 2 narrow calls is light. The risk is prompt size and grammar size on a 3060, which is unmeasured, and the cache breaks if the list order shifts.
- players: Per-viewer lists and rows that record who knows them are built in.
- extend: New rules must publish offers, aims and write limits. Closed lists need code changes. Caps keep it flat.

Step most likely to fail: the single code choice from a long list under a large grammar. A 12B model without thinking will pick near-miss offers often. Once that happens the two-step fallback adds a call and loses some of the design's simplicity.

Unsaid: how offers are ranked or trimmed, the row caps, and how a scenery name becomes something that can be picked up.

**Design N**

Strongest: holds give a bounded, checked home for unplanned lasting facts. The rule that a hold may never state what a rule owns is sound. Freeing a hold records its cause and credits the right player.

- reach: Weak. Lists are included or dropped by embedder score or a shared word. Items are matched by name. Claimers and audit flags rely on word tests, which the sheet rules out. Fight and claimer lines skip the reader.
- lasts: Better than D. A hold lands. But only rules written to read holds see them (fight, road, perception), and the model writes the weights in the same wide answer that judges the act.
- agree: Medium. Holds are shown to the narrator, but items are bound by loose matching, and the free yes/no verdict can only withhold.
- model: Heavy. Every "other" line is flagged, so it costs 2 to 5 audit calls, a wide ruling and a freeing call. A 15-step line on a 3060 likely passes 60 seconds.
- players: Good. Perceivable sets, three kinds of knowing and re-checking at commit are all there.
- extend: Two parallel systems (typed stores and holds), plus claimers and repair patches. Extending it means patching.

Step most likely to fail: the wide open-ruling answer. One call must judge feasibility, pick a check, choose up to 8 changes with codes, write hold text and choose weights from a menu. A 12B model will produce inconsistent or over-generous holds, and the engine can only filter them.

Unsaid: hold caps, modifier limits, and how many holds the reader's list can carry before it bloats.

**Design D**

Strongest: simple and understandable. A closed vocabulary of changes lets the engine check everything it writes.

- reach: Same word-matching and claimer weaknesses as N, with no way to name lasting facts.
- lasts: Fails the second failure. A fact fitting no store becomes a mark that no rule reads. "Could not be settled" is the answer for any act whose result no name fits, and that is a line the game fails to act on.
- agree: The prose can claim things the state cannot hold.
- model: Same call load as N but slightly lighter (no hold fields).
- players: Adequate but thin. There is no per-viewer perception of effects.
- extend: Each new effect needs a name, a store and reader code, which is the patch pattern the sheet warns about.

Step most likely to fail: mapping an unplanned act to the 30 change names. Many honest acts fit none, so they get refused or told with nothing lasting. That breaks the "world responds" goal for a sandbox.

Unsaid: how often "other" lines occur in real play, and the marks' effect on the narrator.

**Together**

Ranking is F, then N, then D. I would call a gap real at about 10 points. F over D is real. F over N is borderline real. N over D is real because of the lasting-effect gap.

Idea to take into F: the embedder trimming from D and N. Show the reader a short list chosen by meaning score, plus the offers it needs, instead of 200 entries. That attacks F's main risk, though it brings back the dependence on a meaning score.

**After scores**

- Oldest and newest: D looks oldest (plainest, with no holds). N looks like D with holds added. F looks newest (a full rework around one list).
- Writer prefers: F. It gets the cleanest "thought behind it" and the fullest framing.
- Other files opened: none.

```
SCORES
D: overall=33 reach=40 lasts=25 agree=40 model=42 players=50 extend=45
F: overall=57 reach=60 lasts=66 agree=60 model=50 players=65 extend=60
N: overall=47 reach=42 lasts=58 agree=50 model=38 players=62 extend=48
RANKING: F > N > D
REAL_DIFFERENCE: 10 points
OLDEST: D
NEWEST: F
WRITER_PREFERS: F
OTHER_FILES: none
```
