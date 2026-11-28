# Masked Cavalier in play

Mira Fen wore a hood and acted as Grey Heron. Three witnessed thefts put a 2,250-copper fine on Grey Heron in the town. Mira took the hood off in front of Ada and said nothing. We saved there and reopened separate copies of the same campaign for each encounter.

| Guard | What they saw | What happened on meeting Mira in plain clothes |
|---|---|---|
| Ada | The thefts and the hood coming off | Recognized Mira and stopped her for Grey Heron's case. |
| Bran | The thefts | Let Mira pass. Thirty game days later he still let her pass. When she put the hood back on in private, he stopped Grey Heron for the original fine. |
| Sera | Neither event | Let Mira pass. Her conversation had no eyewitness account of the thefts. |

On one branch Mira paid Ada in plain clothes. On a second branch Grey Heron paid Bran while masked. In each, the payment closed the case under both appearances. Reopening the campaign and retrying a settled demand could not collect a second payment. A separate temple trial reversed the incentive. Mira donated one gold as Grey Heron. The temple credited the alias, the news named Grey Heron and Mira's own temple standing stayed neutral. [Playable trial](../../../tools/sim/masked_cavalier_play_c122_test.py)

## What the player chooses

Masked Cavalier is the catalogue name for a creation-only perk. The engine draws the mechanic from tagged offer pools and the naming pass supplies its display name. The trial selected it on a seeded Threshold screen with fifteen perk offers, kept three and reopened the resulting character. The class interpretation and unrelated active choices were supplied as fixtures. Guards, valuables, a wearable hood and the theft rolls were also set up so each witness could see exactly the intended events. The tests used the real gear, theft resolution, law, money, reputation and save paths with Meravia's stub model. [Creation rules](../../../data/rules/passive_mechanics.yaml) · [Pool and trainer checks](../../../tools/sim/public_identity_c122_test.py)

To try it on a character who selected the perk, equip headwear or body clothing in **Gear**, enter an alias beside the worn item and choose **Use as disguise**. Removing that appearance returns the character to plain clothes. Wearing it again resumes the alias. The character has one alias and one chosen appearance. A replacement piece of the same base type works. A witness who sees the change can recognize both faces thereafter. [Gear controls](../../../scenes/gear_actions.py)

The normal waking kit gives the character a weapon and purse. In a separate run at 08:00 in Parth, seed 17, the Swashbuckler woke with hand wraps and 1,000 copper. Mira spoke to the hunter Brynka Barunrim, bought a boar hide cap from her generated stock for 264 copper, and kept 736. She equipped the cap, chose the name River Fox, removed it and later wore it again. Each identity survived a fresh load. This used the normal opening with the tutorial skipped. Stock, gear and coins all came from the game. [Starting kit](../../../character/kit.py) · [Shop purchases](../../../scenes/shop_actions.py)

An independent reader initially tried natural-language commands in a text driver and failed to activate the disguise. With the game's normal pane names available, the reader found the instructions under Character, equipped the hood from Inventory, and verified both identities in Gear across separate launches. The stub supplied a placeholder display name. Headless Edge exercised the actual Gear control with game-generated data, including a narrow pane. These checks cover discovery and switching. A human playthrough with the live narrator would be a separate test of how recognition sounds in conversation.

### How often the engine considers it

Across random seeds 0 through 127, the perk appeared among the eighteen candidates 98 times for a Masked Swashbuckler, 73 for a locksmith Rogue, 72 for a shield Fighter and 42 for a book Wizard. Each profile had one family, with themes matching the description. Meravia allows creation to draw world perks from other families. These counts measure eligibility and weighting before the naming pass selects the fifteen cards the player sees. They do not estimate live-model offer rates. [Creation draw](../../../character/creation.py)

## What persists

- The alias keeps its own town standing, fine and rumors. A second character choosing the same name inherits none of them. A rumor can reach a different town without changing which character and appearance receive the standing. Correcting a false rumor under the wrong identity is refused. [Public accounts](../../../tools/sim/public_accounts_c122_test.py)
- An eyewitness retains a personal identification after nineteen intervening contacts and two database reopens. A guard who looked away or was elsewhere learns no link. [Witness retention](../../../tools/sim/public_identification_c122_test.py) · [Clothing changes](../../../tools/sim/disguise_controls_c122_test.py)
- Thirty days after the disguise came off, the watch was still visibly searching the original town. Another visitor could encounter the search and pass through unhindered. The search ended when the case was settled. [Town search](../../../tools/sim/public_accounts_c122_test.py)
- Conversations respect who witnessed the theft, who saw both faces and which face received a private offer. A guard can recognize a returning hood without attributing that theft to the wearer in plain clothes. [Dialogue](../../../tools/sim/cavalier_dialogue_c122_test.py) · [Witnessed thefts](../../../tools/sim/masked_cavalier_play_c122_test.py)

Here, a bounty uses the town watch's existing fine and arrest system. The trial covers guard encounters and the town's existing search activity. Hunter payouts and independent NPC pursuit routes are outside this implementation.

## Repeat the tests

The final full run passed all 658 tests in 367 seconds. To repeat the six focused tests from the c122 worktree, run `python tools/run_suite.py --only c122`. The runner uses temporary campaign and log folders and the stub model. The end-to-end witness scenario can also be run on its own with `python tools/sim/masked_cavalier_play_c122_test.py`.

The additional creation perk changes the rules fingerprint. Across the three reference recordings, all 76 inputs, 241 model requests, displayed words and outcomes matched. The twelve recording bodies remained byte-identical. All 93 reference fights and 33 character sheets matched, with only the rules hash changing in the decompressed fight and sheet fixtures.

[Original card](identity-01.md#pick-001) · [Before implementation](prebuild_checks.md) · [Implementation plan](../49_top_200_starting_gifts.md)
