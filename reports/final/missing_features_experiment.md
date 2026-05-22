# Missing features experiment

## Validation Comparison
| model                                        |   accuracy |   precision |   recall |   binary_f1 |   predicted_true_share |   tn |   fp |   fn |   tp | risk                         |
|:---------------------------------------------|-----------:|------------:|---------:|------------:|-----------------------:|-----:|-----:|-----:|-----:|:-----------------------------|
| public_best_ensemble_local                   |   0.967625 |    0.658768 | 0.609649 |    0.633257 |              0.0424291 | 4673 |   72 |   89 |  139 | frozen public-best reference |
| public_best_ensemble_plus_missing_indicators |   0.967424 |    0.654206 | 0.614035 |    0.633484 |              0.0430324 | 4671 |   74 |   88 |  140 | normal                       |

## Interpretation

- Local F1 improved with missing indicators.
- Risk label: `normal`.
- The experiment keeps the same ensemble weight `0.5/0.5` and threshold `0.5`; only missing indicators are added.
- Frozen public-best artifacts and `submission_binary_ensemble.csv` were not overwritten.

## Submission

- `C:\Hack_vk\submissions\submission_binary_missing_features.csv`
