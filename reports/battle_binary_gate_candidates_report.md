# Battle binary gate candidates report

Base public-best: `submission_battle_binary_gate.csv`, public score `0.55385`.

## Public leaderboard results

| file | public_score | conclusion |
|:--|--:|:--|
| `submission_battle_binary_gate.csv` | 0.55385 | current battle public-best |
| `submission_battle_binary_gate_top2_cleanup.csv` | 0.54774 | worse than public-best; top-2 cleanup removes useful factors |

## Candidate stats
| candidate      | file                                                                          |   rows_with_factors |   positive_share |   avg_factors_per_positive_row |   changed_rows_vs_public_best |   became_zero_rows |   rows_with_added_factor | top_predicted_factors                                                                                                                                          |
|:---------------|:------------------------------------------------------------------------------|--------------------:|-----------------:|-------------------------------:|------------------------------:|-------------------:|-------------------------:|:---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| top1_rescue    | C:\Hack_vk\submissions\final\submission_battle_binary_gate_top1_rescue.csv    |                 254 |        0.0408689 |                        2.19291 |                            36 |                  0 |                       36 | 6.1:148; 17:58; 5.1:36; 4.4:33; 13:28; 14:21; 12:19; 9:17; 1.3:15; 4.3.2:14; 1.1:14; 1.17:11; 6:9; 6.2:9; 4.3.1:7; 1.8.1.1:7; 18.1:6; 4.9:6; 1.36.1:5; 3.1.2:5 |
| soft_threshold | C:\Hack_vk\submissions\final\submission_battle_binary_gate_soft_threshold.csv |                 227 |        0.0365245 |                        2.61674 |                            55 |                  0 |                       55 | 6.1:153; 17:57; 5.1:48; 4.4:36; 13:35; 9:22; 14:19; 12:19; 4.3.2:12; 1.1:12; 1.3:12; 1.17:11; 6:9; 6.2:9; 4.9:8; 1.8.1.1:8; 4.3.1:7; 15:7; 1.36.1:6; 18.1:6    |
| top2_cleanup   | C:\Hack_vk\submissions\final\submission_battle_binary_gate_top2_cleanup.csv   |                 218 |        0.0350764 |                        1.4633  |                            57 |                  0 |                        0 | 6.1:114; 17:54; 14:18; 4.4:18; 5.1:16; 9:12; 1.17:9; 4.3.2:9; 1.1:8; 1.3:6; 6:6; 6.2:6; 18.1:4; 13:4; 15:4; 18.2:3; 1.8.1.1:3; 4.9:3; 1.8.1:3; 4.3.1:2         |
| top1_only      | C:\Hack_vk\submissions\final\submission_battle_binary_gate_top1_only.csv      |                 218 |        0.0350764 |                        1       |                           101 |                  0 |                        0 | 6.1:87; 17:44; 14:18; 4.4:11; 1.17:9; 5.1:6; 1.3:5; 6.2:4; 9:3; 18.1:3; 4.3.2:3; 1.1:3; 15:3; 6:3; 1.8.1:3; 4.3.1:2; 1.14.2:2; 1.14.1:2; 1.8.1.1:1; 2.4.3:1    |

## Validation
| candidate      | file                                                                          |   row_count | row_count_ok   | columns_ok   | order_ok   |   nan_values | no_nan_ok   |   empty_factors | no_empty_factors_ok   |   spaces_after_semicolon | no_spaces_ok   | only_semicolon_separator_ok   | subset_assigned_ok   | valid   |
|:---------------|:------------------------------------------------------------------------------|------------:|:---------------|:-------------|:-----------|-------------:|:------------|----------------:|:----------------------|-------------------------:|:---------------|:------------------------------|:---------------------|:--------|
| top1_rescue    | C:\Hack_vk\submissions\final\submission_battle_binary_gate_top1_rescue.csv    |        6215 | True           | True         | True       |            0 | True        |               0 | True                  |                        0 | True           | True                          | True                 | True    |
| soft_threshold | C:\Hack_vk\submissions\final\submission_battle_binary_gate_soft_threshold.csv |        6215 | True           | True         | True       |            0 | True        |               0 | True                  |                        0 | True           | True                          | True                 | True    |
| top2_cleanup   | C:\Hack_vk\submissions\final\submission_battle_binary_gate_top2_cleanup.csv   |        6215 | True           | True         | True       |            0 | True        |               0 | True                  |                        0 | True           | True                          | True                 | True    |
| top1_only      | C:\Hack_vk\submissions\final\submission_battle_binary_gate_top1_only.csv      |        6215 | True           | True         | True       |            0 | True        |               0 | True                  |                        0 | True           | True                          | True                 | True    |

## Upload recommendation

1. `submission_battle_binary_gate_soft_threshold.csv` next: top-2 cleanup worsened public score, so careful within-gate recall is now the best remaining low-risk hypothesis.
2. `submission_battle_binary_gate_top1_rescue.csv` after that: it fixes 36 binary-positive/factor-empty rows, but increases positive rows from 218 to 254.
3. Keep `submission_battle_binary_gate.csv` as frozen public-best unless a candidate beats `0.55385`.
4. Do not prioritize `submission_battle_binary_gate_top1_only.csv`: top-2 cleanup already suggests aggressive factor removal is harmful.
