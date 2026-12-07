# Three tests before building the starting gifts

[Grouped implementation plan](../49_top_200_starting_gifts.md) · [Gift assignments](assignments.md)

**Run on November 26, 2026, at revision `2afd0c3` in the starting-gifts worktree.** All three proposed behaviors failed on this revision. Seven existing simulation scripts passed. The tests used the stub model, private scratch campaigns, production game rules and real save files. Some inputs were given a known interpretation so the tests could reach a particular rule. This measures engine behavior. A live narration or human usability test would answer a different question.

## Masked Cavalier · c122

This section records the original, pre-implementation control. [Results with the playable character-creation perk](masked_cavalier_trial.md)

Two guards heard the alias Grey Heron while the character wore a hood. Both saw the character steal. The player removed the hood and gave the real name, Mira Fen, with only Ada present. A third guard, Sera, was absent throughout. Each guard was then approached from a separate copy of the same reopened campaign, before another encounter could change the result. One witnessed theft left town heat at 15, below the ordinary confrontation threshold. Three witnessed thefts brought it to 45.

| Guard | What survived reload | What the watch did |
|---|---|---|
| Ada | Witnessed the thefts, heard the alias and received the private real name | Demanded 2,250 copper |
| Bran | Witnessed the thefts and heard the alias alone | Demanded 2,250 copper |
| Sera | Had no memory of either the thefts or the names | Demanded 2,250 copper |

Town news attributed the thefts to Mira Fen. The two witnesses’ theft memories both referred to the underlying player. The watch checked town heat before it selected the guard. Memory already distinguishes who heard a name. Public attribution and enforcement need to consult what a particular witness can identify.

**What clears this test.** Select the actual perk, commit a witnessed crime under its alias, and let Ada alone see a silent unmasking. After reload, only Ada should connect the character in plain clothes to the crime. The alias should have its own standing and bounty. Settling the incident should clear it once under either identity. The baseline used ordinary clothing and a spoken disclosure. A posted bounty and its settlement were beyond that trial. [Executable test](../../../tools/sim/prebuild/masked_cavalier_c122_test.py) · [Law check](../../../scenes/law_actions.py#L473) · [Witness memory](../../../engine/reactions.py#L153) · [Gift brief](identity-01.md#pick-001)

## Bank a Beat · c118

A runner crossed a yard, passed through an arch and reached a door in one enemy turn. The player tried to save their action for the arch. The game reported an unknown ability and substituted a staff attack. At both crossings a separate read-only connection to the campaign database still saw the runner in the yard. The next input came in round two with the runner already at the door. Closing and reopening put the runner at the same door.

A control took a normal turn, then cast Flame Tongue. Closing and reopening between turns produced exactly the same combat facts and three hit records as playing straight through. Mana fell from 111 to 102 in both runs. This isolates the risk to yielding and resuming *within* an action.

**What clears this test.** Bank a legitimately granted action. Receive a choice at the arch. Compare an uninterrupted use with quitting and reopening at that choice. The cast must spend mana once before the second crossing, the runner must complete only the remaining step, and turn upkeep, rolls and the following round must agree. Retrying the same submitted answer must also produce only one result when the answer has a durable ID. Keep the project’s rule that the combat pane publishes a completed round. A saved player decision needs its own boundary. [Executable test](../../../tools/sim/prebuild/movement_interrupt_c118_test.py) · [Round execution](../../../engine/combat.py#L3930) · [Fight service](../../../services/fight.py#L433) · [Owner’s round ruling](../../../GOALS.md#L220) · [Gift brief](turns-01.md#pick-009)

## First Domino · c124, with c119 for physical supports

The player asked two questions on separate copies of the same starting save. Which gate would unlock if they turned the iron key? What would fall if they knocked down the mill support? A fixture put the proposed card on the character sheet and let the ordinary field resolver handle it. Both attempts turned into Scout and reported that nobody was about. Each complete turn spent ten game minutes, five of them inside the Scout resolver. The objects stayed in place. Neither resolver consumed a game die. Since the player received no vision, those observations cannot establish that a successful forecast is side-effect free.

The player then performed each action. Turning the key opened only the matching millrace gate, took one minute, and survived reload. Knocking down the support persisted its collapse. The portcullis described as resting entirely on it stayed raised, as did the separate yard barrier. The gate and pole shared a navigation link. The world has no working support relationship in this setup.

**What clears this test.** First forecast the key action using the same rule that actually opens the gate. Compare the predicted target and outcome to a real unlock from the same starting state. Only the real use of the gift should record its half-hour recharge. The imagined action must leave world state, time and random draws alone. Then establish a physical support in ordinary world play and repeat the comparison with the portcullis and an unrelated barrier. The support rule must make the real portcullis fall before the vision can truthfully predict it. [Executable test](../../../tools/sim/prebuild/first_domino_c124_test.py) · [Actual unlock](../../../scenes/law_actions.py#L351) · [Local feature changes](../../../engine/features.py#L102) · [Gift brief](perception-01.md#pick-038)

An independent agent tried the forecast without seeing the gift brief, forecast implementation or expected outcome. With a standard level-one mage in the trading square, it first asked which object would move if pushed. In a separate fresh run it asked whether the guild door would swing open, explicitly leaving it alone. The stub returned only `[scene 2]` to each question and advanced the clock two minutes. This records what an unaided character could discover through the text-turn entry point. The equipped test above isolates what the engine did once directed to use an ability.

## What changes in the build order

Keep Masked Cavalier early. Its hardest part is feeding observer-specific knowledge into both town news and the watch. For combat, demonstrate a saved choice and a single resumed payment before enabling gifts that interrupt other actors. Split First Domino into two proofs under its existing group assignment. The key exercises a prediction of an action the engine already understands. The portcullis waits for c119 to give the actual world a rule for supports. The tests introduce no additional feature numbers.

## Reproduce

From the starting-gifts worktree, run each script separately with the project’s Python 3.12+ environment. Each creates its own temporary saves and logs. A nonzero exit means a requested behavior was unavailable or disagreed with the expectation. The controls and unavailable checks are printed individually.

```powershell
$env:PYTHONUTF8 = '1'
python -B tools/sim/prebuild/masked_cavalier_c122_test.py
python -B tools/sim/prebuild/movement_interrupt_c118_test.py
python -B tools/sim/prebuild/first_domino_c124_test.py
```

For a later playable build, the Masked Cavalier script accepts a closed scratch campaign made through character creation and silent unmasking. Run it with --help for the checkpoint requirements. It tests each guard against an independent copy. Registration alone cannot clear the test. The combat script can likewise take an owned character and its actual move ID.

The seven existing scripts exercised prepared conversations, town standing, completed fight saves, telegraphed attacks, place features, improvised-action odds and the combat Ground preview. Each exited successfully. This was a targeted pre-build run. [Conversation](../../../tools/sim/prepared_talk_485_test.py) · [Standing](../../../tools/sim/standing_test.py) · [Fight saves](../../../tools/sim/round_facts_saved_809_test.py) · [Telegraphs](../../../tools/sim/telegraph_test.py) · [Features](../../../tools/sim/features_test.py) · [Odds](../../../tools/sim/improv_odds_568_test.py) · [Ground preview](../../../tools/sim/ground_815_test.py)
