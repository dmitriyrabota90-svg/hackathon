# Medical preprocessing experiment

## Validation Comparison
| model                                      |   accuracy |   precision |   recall |   binary_f1 |   predicted_true_share |   tn |   fp |   fn |   tp | risk                          |
|:-------------------------------------------|-----------:|------------:|---------:|------------:|-----------------------:|-----:|-----:|-----:|-----:|:------------------------------|
| current_public_best_missing_features_local |   0.967424 |    0.654206 | 0.614035 |    0.633484 |              0.0430324 | 4671 |   74 |   88 |  140 | current public-best reference |
| medical_preprocessing                      |   0.962598 |    0.705882 | 0.315789 |    0.436364 |              0.0205108 | 4715 |   30 |  156 |   72 | HIGH PUBLIC RISK              |

## What Changed

- Original text is preserved.
- Additional normalized medical tokens are appended: `AG_1/2/3`, `DEGREE_1/2/3`, `NO_CONTRA`, `REMISSION`, `COMPENSATION`, `DECOMPENSATION`, `FUNCTION_IMPAIRMENT`, `NO_FUNCTION_IMPAIRMENT`.
- Added numeric features: `has_degree`, `degree_value`, `has_remission`, `has_compensation`, `has_decompensation`, `has_function_impairment`, `has_no_function_impairment`, `count_mkb`, `count_diagnosis`, `count_specialists`, `len_text`.
- The model family, hyperparameters, ensemble weight, and threshold are unchanged.

## Submission

- `C:\Hack_vk\submissions\submission_binary_medical_preprocessing.csv`

## Conclusion

- Do not submit this candidate.
- Local F1 dropped from `0.633484` to `0.436364`.
- `predicted_true_share` dropped from `0.043032` to `0.020511`, so the experiment is marked `HIGH PUBLIC RISK`.
- Main issue: normalization tokens are too broad. In particular, `CONTRA_TEXT` is frequent in phrases like `противопоказаний не выявлено`, so the tokenization mixes negative and positive contraindication contexts.
- Useful signal exists in structured tokens such as `NO_CONTRA`, `DEGREE_1/2/3`, `AG_1/2/3`, `REMISSION`, and function-impairment markers, but adding them directly to the existing model without retuning shifts the decision distribution too much.
