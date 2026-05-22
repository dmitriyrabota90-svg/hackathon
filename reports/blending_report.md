# Blending Report

- mode: `battle`
- preset: `default_battle_blends`
- strategy: `preset`
- weights: `equal`
- threshold: `0.5`
- output file: `C:\Hack_vk\submissions\final`

## Input files

- `C:\Hack_vk\submissions\final\submission_battle_public_best.csv`
- `C:\Hack_vk\submissions\final\submission_battle_binary_gate_soft_threshold.csv`
- `C:\Hack_vk\submissions\final\submission_battle_binary_gate_top1_rescue.csv`
- `C:\Hack_vk\submissions\final\submission_battle_factors_only.csv`

## Warnings

No warnings.

## Stats

| output_file | rows | changed_rows_vs_first | positive_rows | positive_share | avg_factors_per_positive_row | top_predicted_factors | removed_invalid_factors | rows_with_gt1_factor | rows_with_gt2_factor | preset | strategy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C:\Hack_vk\submissions\final\submission_battle_blend_conservative.csv | 6215 | 4 | 222 | 0.03572003218020917 | 2.364864864864865 | 6.1:146; 17:55; 5.1:35; 13:28; 4.4:27; 14:19; 12:19; 9:17; 1.3:12; 1.1:11; 4.3.2:10; 6:9; 1.17:9; 6.2:9; 1.8.1.1:7; 4.9:6; 1.36.1:5; 18.1:5; 4.3.1:5; 15:5 | 0 | 101 | 57 | conservative | factor_majority |
| C:\Hack_vk\submissions\final\submission_battle_blend_balanced.csv | 6215 | 4 | 222 | 0.03572003218020917 | 2.364864864864865 | 6.1:146; 17:55; 5.1:35; 13:28; 4.4:27; 14:19; 12:19; 9:17; 1.3:12; 1.1:11; 4.3.2:10; 6:9; 1.17:9; 6.2:9; 1.8.1.1:7; 4.9:6; 1.36.1:5; 18.1:5; 4.3.1:5; 15:5 | 0 | 101 | 57 | balanced | factor_weighted |
| C:\Hack_vk\submissions\final\submission_battle_blend_aggressive.csv | 6215 | 256 | 428 | 0.06886564762670958 | 2.02803738317757 | 6.1:229; 17:105; 5.1:59; 4.4:51; 13:38; 14:37; 9:29; 12:23; 1.3:20; 6.2:20; 18.1:19; 4.3.2:18; 1.1:18; 4.9:16; 1.17:15; 6:13; 1.8.1.1:11; 4.3.1:10; 15:10; 1.36.1:6 | 0 | 170 | 84 | aggressive | factor_union |

## Recommendation

- Most safe blend: conservative / factor_majority, because it requires agreement between submissions.
- Risky blend: aggressive / factor_union, because it can add false positive factors and new positive rows.
- Avoid sending aggressive first unless there are extra leaderboard attempts.
- Current battle-best positive_share: `3.5076%`.
- `submission_battle_blend_conservative.csv` positive_share diff vs battle-best: `+0.0644%`.
- `submission_battle_blend_balanced.csv` positive_share diff vs battle-best: `+0.0644%`.
- `submission_battle_blend_aggressive.csv` positive_share diff vs battle-best: `+3.3789%`.
