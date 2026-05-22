# Medical tokens append-only experiment

## Validation Comparison
| model                                      |   accuracy |   precision |   recall |   binary_f1 |   predicted_true_share |   tn |   fp |   fn |   tp | risk                          |
|:-------------------------------------------|-----------:|------------:|---------:|------------:|-----------------------:|-----:|-----:|-----:|-----:|:------------------------------|
| current_public_best_missing_features_local |   0.967424 |    0.654206 | 0.614035 |    0.633484 |              0.0430324 | 4671 |   74 |   88 |  140 | current public-best reference |
| medical_tokens_append_only                 |   0.967223 |    0.652582 | 0.609649 |    0.630385 |              0.0428313 | 4671 |   74 |   89 |  139 | normal                        |

## Token Positive Rates
| token                  |   count |   positive_count |   positive_rate |
|:-----------------------|--------:|-----------------:|----------------:|
| AG_3                   |     243 |               50 |      0.205761   |
| DEGREE_3               |     481 |               71 |      0.147609   |
| DEGREE_2               |    2976 |              232 |      0.077957   |
| AG_2                   |    1783 |              120 |      0.0673023  |
| DEGREE_1               |    6079 |              295 |      0.0485277  |
| AG_1                   |    2143 |              101 |      0.0471302  |
| REMISSION              |    4424 |              152 |      0.034358   |
| COMPENSATION           |     789 |               25 |      0.0316857  |
| FUNCTION_IMPAIRMENT    |    4063 |              117 |      0.0287965  |
| NO_FUNCTION_IMPAIRMENT |    3946 |              104 |      0.0263558  |
| NO_CONTRA              |    5699 |               44 |      0.00772065 |
| DECOMPENSATION         |       6 |                0 |      0          |

## Notes

- Original `combined_text` is preserved.
- Only safe tokens are appended.
- Excluded tokens: `CONTRA_TEXT`, `NOT_FOUND`.
- Model hyperparameters, ensemble weight `0.5/0.5`, and threshold `0.5` are unchanged.

## Submission

- `C:\Hack_vk\submissions\submission_binary_medical_tokens.csv`
