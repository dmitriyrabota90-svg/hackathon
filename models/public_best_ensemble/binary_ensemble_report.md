# Binary ensemble report

- Best weight for tuned TF-IDF: `0.5`
- Best threshold: `0.50`

## Validation comparison
| model                        |   accuracy |   precision |   recall |   binary_f1 |   predicted_true_share |   tn |   fp |   fn |   tp |   ensemble_weight |   ensemble_threshold |
|:-----------------------------|-----------:|------------:|---------:|------------:|-----------------------:|-----:|-----:|-----:|-----:|------------------:|---------------------:|
| public_best_tfidf_linear_svc |   0.937663 |    0.401914 | 0.736842 |    0.520124 |              0.0840539 | 4495 |  250 |   60 |  168 |                   |                      |
| tuned_tfidf                  |   0.963    |    0.602804 | 0.565789 |    0.58371  |              0.0430324 | 4660 |   85 |   99 |  129 |                   |                      |
| catboost                     |   0.963805 |    0.607143 | 0.596491 |    0.60177  |              0.0450432 | 4657 |   88 |   92 |  136 |                   |                      |
| ensemble                     |   0.967625 |    0.658768 | 0.609649 |    0.633257 |              0.0424291 | 4673 |   72 |   89 |  139 |               0.5 |                  0.5 |
