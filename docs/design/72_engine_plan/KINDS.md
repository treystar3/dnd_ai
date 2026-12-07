# Every kind of action, sized by its handler's own body

Made by scratchpad/plan/kinds.py (read-only). It counts inside the body of `on_<kind>` only: what a handler does through
the helpers it calls is not counted, so every figure is a floor. Tests = test files that call `.on_<kind>(` directly.

| kind | handler | lines | finds | moves | rows | notes | results | ledger_lines | refusals | prose | saves | player | acting | switches | calls_on | tests |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| talk | scenes/world.py:5532 | 363 | 0 | 0 | 1 | 4 | 0 | 1 | 7 | 3 | 1 | 7 | 39 | 7 | 1 | 14 |
| wait | scenes/world.py:6729 | 180 | 0 | 0 | 1 | 5 | 0 | 0 | 3 | 1 | 0 | 4 | 14 | 0 | 0 | 8 |
| ability | scenes/world.py:6282 | 123 | 0 | 0 | 0 | 2 | 0 | 0 | 5 | 3 | 2 | 1 | 4 | 0 | 4 | 9 |
| search | scenes/world.py:6510 | 101 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 5 | 0 | 1 | 7 | 0 | 1 | 7 |
| give | scenes/inventory_actions.py:866 | 96 | 5 | 0 | 1 | 0 | 0 | 1 | 3 | 0 | 1 | 5 | 12 | 1 | 4 | 8 |
| delve | scenes/dungeon_actions.py:100 | 94 | 0 | 2 | 0 | 7 | 0 | 1 | 2 | 4 | 0 | 4 | 1 | 0 | 0 | 4 |
| move | scenes/world.py:5206 | 88 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 5 | 1 | 0 | 3 | 12 |
| accept_quest | scenes/guild_actions.py:453 | 67 | 0 | 0 | 1 | 0 | 0 | 0 | 6 | 0 | 3 | 7 | 1 | 0 | 0 | 9 |
| unlock | scenes/law_actions.py:362 | 58 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 3 | 2 | 4 | 2 | 0 | 0 | 1 |
| harvest | scenes/work_actions.py:330 | 57 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 3 | 4 | 0 | 0 | 0 | 2 |
| steal | scenes/law_actions.py:110 | 56 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 2 | 1 | 3 | 6 | 0 | 0 | 4 |
| forage | scenes/inventory_actions.py:1131 | 55 | 0 | 2 | 0 | 0 | 0 | 2 | 0 | 4 | 1 | 1 | 0 | 0 | 0 | 0 |
| explore | scenes/explore_actions.py:56 | 48 | 0 | 0 | 0 | 3 | 0 | 0 | 1 | 4 | 1 | 1 | 0 | 0 | 0 | 1 |
| commission | scenes/inventory_actions.py:1284 | 45 | 0 | 1 | 0 | 0 | 0 | 1 | 2 | 1 | 2 | 3 | 6 | 0 | 0 | 0 |
| use | scenes/inventory_actions.py:292 | 42 | 2 | 2 | 0 | 0 | 2 | 0 | 2 | 1 | 1 | 0 | 2 | 0 | 0 | 3 |
| learn_ability | scenes/training_actions.py:164 | 41 | 0 | 0 | 0 | 1 | 0 | 0 | 3 | 1 | 1 | 3 | 2 | 0 | 0 | 2 |
| craft | scenes/inventory_actions.py:1187 | 38 | 0 | 1 | 0 | 0 | 0 | 2 | 2 | 1 | 1 | 2 | 0 | 0 | 0 | 0 |
| haggle | scenes/pastime_actions.py:145 | 37 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | 1 | 0 | 0 | 4 | 0 | 2 | 3 |
| hand_over | scenes/arc_actions.py:864 | 29 | 0 | 1 | 0 | 1 | 0 | 0 | 2 | 1 | 1 | 4 | 6 | 0 | 0 | 2 |
| work | scenes/work_actions.py:256 | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 6 | 0 | 1 | 3 |
| buy | scenes/world.py:6253 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 3 | 1 | 0 | 9 |
| join_guild | scenes/guild_actions.py:398 | 25 | 0 | 1 | 0 | 0 | 2 | 0 | 2 | 1 | 1 | 4 | 4 | 0 | 0 | 1 |
| look | scenes/world.py:5429 | 24 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | 2 | 0 | 0 |
| pick_up | scenes/inventory_actions.py:475 | 24 | 0 | 1 | 0 | 0 | 0 | 0 | 2 | 2 | 2 | 3 | 0 | 0 | 0 | 3 |
| drop | scenes/inventory_actions.py:451 | 23 | 2 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 2 | 2 | 1 | 0 | 0 | 0 |
| abandon_quest | scenes/guild_actions.py:521 | 23 | 0 | 0 | 0 | 0 | 2 | 1 | 1 | 0 | 1 | 5 | 2 | 0 | 0 | 2 |
| train | scenes/training_actions.py:48 | 22 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| attack | scenes/world.py:6642 | 21 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 5 |
| pray | scenes/pastime_actions.py:40 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 3 | 2 | 0 | 0 | 1 |
| gamble | scenes/pastime_actions.py:83 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 2 | 1 | 0 | 2 |
| other | scenes/world.py:7029 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 21 |
| leave_conversation | scenes/world.py:6231 | 17 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 3 | 0 | 1 | 0 |
| store | scenes/inventory_actions.py:1085 | 16 | 1 | 2 | 0 | 1 | 0 | 1 | 2 | 0 | 1 | 3 | 0 | 0 | 0 | 0 |
| retrieve | scenes/inventory_actions.py:1102 | 15 | 3 | 1 | 0 | 1 | 0 | 1 | 2 | 0 | 1 | 3 | 0 | 0 | 0 | 1 |
| release | scenes/arc_actions.py:915 | 15 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 2 | 1 | 0 | 0 | 1 |
| show | scenes/inventory_actions.py:275 | 14 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| discard | scenes/inventory_actions.py:239 | 12 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| leave_dungeon | scenes/dungeon_actions.py:292 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 1 | 1 | 3 | 0 | 0 | 0 | 1 |
| sell | scenes/inventory_actions.py:1416 | 9 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 5 |
| equip | scenes/inventory_actions.py:1118 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| board | scenes/guild_actions.py:545 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all 41** | | 1999 | 22 | 16 | 6 | 37 | 6 | 13 | 68 | 46 | 32 | 88 | 137 | 12 | 19 | 109 |

Kinds with no handler found: none
