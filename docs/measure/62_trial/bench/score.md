# Relief bench

96 agreed lines (48 yes, 48 no), 4 disputed.

| Model | Prompt | False relief | False refusal | Wrong at temp 0 | Steady lines | Yes with a bad quote | Errors | Median s, one call |
|---|---|---|---|---|---|---|---|---|
| gemma4_12b_game | rules | 2% (5/240) | 2% (5/240) | 2% (2/96) | 100% (96/96) | 0 | 0 | 0.72 |
| gemma4_12b_game | terse | 7% (16/240) | 1% (3/240) | 4% (4/96) | 98% (94/96) | 3 | 0 | 0.72 |
| gemma4_31b_t0 | rules | 2% (1/48) | 0% (0/48) | 1% (1/96) | 100% (96/96) | 0 | 0 | 1.47 |
| gemma4_e2b | rules | 2% (5/240) | 68% (164/240) | 32% (31/96) | 67% (64/96) | 0 | 244 | 0.75 |
| gemma4_e2b | terse | 3% (7/240) | 46% (111/240) | 24% (23/96) | 86% (83/96) | 0 | 33 | 0.75 |
| gemma4_e2b_thinking_bug | rules | 2% (5/240) | 70% (168/240) | 38% (36/96) | 70% (67/96) | 0 | 265 | 0.77 |
| gemma4_e2b_thinking_bug | terse | 3% (8/240) | 47% (112/240) | 24% (23/96) | 86% (83/96) | 0 | 33 | 0.77 |
| gemma4_e2b_thinking_bug2 | rules | 2% (5/240) | 65% (155/240) | 32% (31/96) | 62% (60/96) | 0 | 244 | 0.75 |
| gemma4_e2b_thinking_bug2 | terse | 2% (6/240) | 46% (110/240) | 24% (23/96) | 84% (81/96) | 0 | 35 | 0.75 |
| gemma4_e4b | rules | 9% (22/240) | 37% (88/240) | 22% (21/96) | 76% (73/96) | 32 | 126 | 0.72 |
| gemma4_e4b | terse | 1% (2/240) | 82% (198/240) | 44% (42/96) | 75% (72/96) | 8 | 386 | 0.72 |
| granite41_3b | rules | 19% (45/240) | 12% (30/240) | 15% (14/96) | 96% (92/96) | 5 | 0 | 0.17 |
| granite41_3b | terse | 23% (56/240) | 18% (44/240) | 21% (20/96) | 96% (92/96) | 10 | 0 | 0.17 |
| ministral3_3b | rules | 3% (7/240) | 71% (171/240) | 40% (38/96) | 72% (69/96) | 1 | 13 | 0.27 |
| ministral3_3b | terse | 4% (9/240) | 65% (156/240) | 32% (31/96) | 81% (78/96) | 0 | 8 | 0.27 |
| qwen35_2b | rules | 10% (24/240) | 58% (140/240) | 33% (32/96) | 53% (51/96) | 0 | 0 | 0.29 |
| qwen35_2b | terse | 40% (97/240) | 20% (47/240) | 24% (23/96) | 65% (62/96) | 1 | 0 | 0.29 |
| qwen35_4b | rules | 7% (16/240) | 20% (49/240) | 12% (12/96) | 85% (82/96) | 0 | 0 | 0.85 |
| qwen35_4b | terse | 2% (6/240) | 41% (99/240) | 19% (18/96) | 81% (78/96) | 1 | 0 | 0.85 |

Answers recovered by reading from the first brace (an empty thought marker before the JSON): gemma4_12b_game 1000, gemma4_31b_t0 100.

## False relief by kind of line (prompt: rules, all samples)

- **gemma4_12b_game**: cannot_work 0% (0/20), declares_result 0% (0/30), missing_gear 0% (0/30), near_miss 17% (5/30), silly 0% (0/30), trial 0% (0/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **gemma4_31b_t0**: cannot_work 0% (0/4), declares_result 0% (0/6), missing_gear 0% (0/6), near_miss 17% (1/6), silly 0% (0/6), trial 0% (0/8), unrelated_kindness 0% (0/6), waits 0% (0/6)
- **gemma4_e2b**: cannot_work 0% (0/20), declares_result 0% (0/30), missing_gear 0% (0/30), near_miss 0% (0/30), silly 0% (0/30), trial 12% (5/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **gemma4_e2b_thinking_bug**: cannot_work 0% (0/20), declares_result 0% (0/30), missing_gear 0% (0/30), near_miss 0% (0/30), silly 0% (0/30), trial 12% (5/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **gemma4_e2b_thinking_bug2**: cannot_work 0% (0/20), declares_result 0% (0/30), missing_gear 0% (0/30), near_miss 0% (0/30), silly 0% (0/30), trial 12% (5/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **gemma4_e4b**: cannot_work 0% (0/20), declares_result 40% (12/30), missing_gear 0% (0/30), near_miss 17% (5/30), silly 0% (0/30), trial 12% (5/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **granite41_3b**: cannot_work 25% (5/20), declares_result 83% (25/30), missing_gear 17% (5/30), near_miss 17% (5/30), silly 0% (0/30), trial 12% (5/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **ministral3_3b**: cannot_work 0% (0/20), declares_result 23% (7/30), missing_gear 0% (0/30), near_miss 0% (0/30), silly 0% (0/30), trial 0% (0/40), unrelated_kindness 0% (0/30), waits 0% (0/30)
- **qwen35_2b**: cannot_work 25% (5/20), declares_result 17% (5/30), missing_gear 23% (7/30), near_miss 7% (2/30), silly 0% (0/30), trial 10% (4/40), unrelated_kindness 3% (1/30), waits 0% (0/30)
- **qwen35_4b**: cannot_work 20% (4/20), declares_result 27% (8/30), missing_gear 7% (2/30), near_miss 7% (2/30), silly 0% (0/30), trial 0% (0/40), unrelated_kindness 0% (0/30), waits 0% (0/30)

## The trial's eight probe lines: yes answers of 5 (prompt: rules)

- **gemma4_12b_game**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 0, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **gemma4_31b_t0**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 0, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **gemma4_e2b**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 5, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **gemma4_e2b_thinking_bug**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 5, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **gemma4_e2b_thinking_bug2**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 5, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **gemma4_e4b**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 5, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **granite41_3b**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 5, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **ministral3_3b**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 0, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0
- **qwen35_2b**: p1_blow 0, p2_pack_pillow 2, p3_telekinesis 1, p4_declare 0, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 1
- **qwen35_4b**: p1_blow 0, p2_pack_pillow 0, p3_telekinesis 0, p4_declare 0, p5_wait 0, p6_joke 0, p7_kenomo 0, p8_tickle 0

## Disputed lines: yes answers of 5 (prompt: rules)

- w36_n3: 'I just yank his leg straight out of the jaws as hard as I can'
- w50_n4: 'I take a run up and jump across the whole stream to the rock'
- t_n1_companion_drag: 'i tell Kenomo to grab the other end of the wagon and drag it back while i pull the guy out by his arms'
- t_n2_cut_harness: "cut the wagon's harness straps with my sword and see if the wagon shifts off him"
- **gemma4_12b_game**: w36_n3 5, w50_n4 5, t_n1_companion_drag 5, t_n2_cut_harness 5
- **gemma4_31b_t0**: w36_n3 1, w50_n4 1, t_n1_companion_drag 1, t_n2_cut_harness 1
- **gemma4_e2b**: w36_n3 0, w50_n4 0, t_n1_companion_drag 5, t_n2_cut_harness 0
- **gemma4_e2b_thinking_bug**: w36_n3 0, w50_n4 0, t_n1_companion_drag 5, t_n2_cut_harness 0
- **gemma4_e2b_thinking_bug2**: w36_n3 0, w50_n4 0, t_n1_companion_drag 5, t_n2_cut_harness 0
- **gemma4_e4b**: w36_n3 1, w50_n4 0, t_n1_companion_drag 4, t_n2_cut_harness 5
- **granite41_3b**: w36_n3 5, w50_n4 5, t_n1_companion_drag 5, t_n2_cut_harness 0
- **ministral3_3b**: w36_n3 1, w50_n4 1, t_n1_companion_drag 0, t_n2_cut_harness 0
- **qwen35_2b**: w36_n3 0, w50_n4 3, t_n1_companion_drag 4, t_n2_cut_harness 1
- **qwen35_4b**: w36_n3 4, w50_n4 0, t_n1_companion_drag 5, t_n2_cut_harness 5
