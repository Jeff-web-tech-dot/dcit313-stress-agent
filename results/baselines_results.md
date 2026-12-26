# Baseline results (leave-one-subject-out, 15 folds)

Stress is the positive class. Every model answers for every window, so the error rate is also the wrong-confident rate. Mean ± sample SD over the 15 held-out people. Window length is chosen inside each fold from the 14 training people only (best mean B3 stress F1, ties go to the shorter window) and used for all three models.

Each person is scored at one window length (60 s for 6 people, 120 s for 9 people), so 913 of the 4801 frozen windows are scored and the pooled confusion matrices mix window lengths. B2's learned EDA threshold is in the `eda_threshold` column of the per-person table. Timings are in `results/run_record.json`.

## Summary

| model | Stress F1 | Error rate | test_windows | Pooled TN / FP / FN / TP |
|---|---|---|---|---|
| B1 majority class | 0.000 ± 0.000 | 0.215 ± 0.029 | 913 | 716 / 0 / 197 / 0 |
| B2 one-sensor rule | 0.544 ± 0.354 | 0.350 ± 0.345 | 913 | 436 / 280 / 33 / 164 |
| B3 logistic regression | 0.729 ± 0.198 | 0.105 ± 0.079 | 913 | 681 / 35 / 47 / 150 |

## Chosen window length per held-out person

| subject | chosen_length_s | inner_f1_30s | inner_f1_60s | inner_f1_120s |
|---|---|---|---|---|
| 2 | 120 | 0.7015 | 0.7254 | 0.7414 |
| 3 | 60 | 0.6877 | 0.7473 | 0.7429 |
| 4 | 60 | 0.6631 | 0.7227 | 0.7047 |
| 5 | 120 | 0.6958 | 0.7494 | 0.7682 |
| 6 | 120 | 0.6808 | 0.7638 | 0.7779 |
| 7 | 60 | 0.6684 | 0.7343 | 0.7295 |
| 8 | 60 | 0.7025 | 0.7556 | 0.7359 |
| 9 | 120 | 0.6909 | 0.7353 | 0.7453 |
| 10 | 60 | 0.6577 | 0.7277 | 0.7188 |
| 11 | 120 | 0.6975 | 0.738 | 0.7548 |
| 13 | 120 | 0.7056 | 0.7843 | 0.8066 |
| 14 | 120 | 0.6586 | 0.7374 | 0.7601 |
| 15 | 120 | 0.6948 | 0.7449 | 0.7723 |
| 16 | 120 | 0.6737 | 0.7223 | 0.7237 |
| 17 | 60 | 0.6616 | 0.7238 | 0.708 |

## Per person

| model | subject | chosen_length_s | eda_threshold | n_windows | tn | fp | fn | tp | f1_stress | error_rate |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 majority class | 2 | 120 |  | 41 | 32 | 0 | 9 | 0 | 0.0 | 0.2195 |
| B2 one-sensor rule | 2 | 120 | 1.0061 | 41 | 31 | 1 | 6 | 3 | 0.4615 | 0.1707 |
| B3 logistic regression | 2 | 120 |  | 41 | 32 | 0 | 5 | 4 | 0.6154 | 0.122 |
| B1 majority class | 3 | 60 |  | 89 | 69 | 0 | 20 | 0 | 0.0 | 0.2247 |
| B2 one-sensor rule | 3 | 60 | 0.9777 | 89 | 50 | 19 | 2 | 18 | 0.6316 | 0.236 |
| B3 logistic regression | 3 | 60 |  | 89 | 68 | 1 | 11 | 9 | 0.6 | 0.1348 |
| B1 majority class | 4 | 60 |  | 90 | 71 | 0 | 19 | 0 | 0.0 | 0.2111 |
| B2 one-sensor rule | 4 | 60 | 0.9777 | 90 | 71 | 0 | 0 | 19 | 1.0 | 0.0 |
| B3 logistic regression | 4 | 60 |  | 90 | 71 | 0 | 2 | 17 | 0.9444 | 0.0222 |
| B1 majority class | 5 | 120 |  | 42 | 33 | 0 | 9 | 0 | 0.0 | 0.2143 |
| B2 one-sensor rule | 5 | 120 | 0.6342 | 42 | 0 | 33 | 0 | 9 | 0.3529 | 0.7857 |
| B3 logistic regression | 5 | 120 |  | 42 | 30 | 3 | 0 | 9 | 0.8571 | 0.0714 |
| B1 majority class | 6 | 120 |  | 40 | 31 | 0 | 9 | 0 | 0.0 | 0.225 |
| B2 one-sensor rule | 6 | 120 | 0.9603 | 40 | 15 | 16 | 0 | 9 | 0.5294 | 0.4 |
| B3 logistic regression | 6 | 120 |  | 40 | 31 | 0 | 7 | 2 | 0.3636 | 0.175 |
| B1 majority class | 7 | 60 |  | 92 | 73 | 0 | 19 | 0 | 0.0 | 0.2065 |
| B2 one-sensor rule | 7 | 60 | 0.9777 | 92 | 0 | 73 | 0 | 19 | 0.3423 | 0.7935 |
| B3 logistic regression | 7 | 60 |  | 92 | 67 | 6 | 0 | 19 | 0.8636 | 0.0652 |
| B1 majority class | 8 | 60 |  | 84 | 70 | 0 | 14 | 0 | 0.0 | 0.1667 |
| B2 one-sensor rule | 8 | 60 | 0.9777 | 84 | 70 | 0 | 14 | 0 | 0.0 | 0.1667 |
| B3 logistic regression | 8 | 60 |  | 84 | 70 | 0 | 9 | 5 | 0.5263 | 0.1071 |
| B1 majority class | 9 | 120 |  | 41 | 32 | 0 | 9 | 0 | 0.0 | 0.2195 |
| B2 one-sensor rule | 9 | 120 | 0.9916 | 41 | 32 | 0 | 1 | 8 | 0.9412 | 0.0244 |
| B3 logistic regression | 9 | 120 |  | 41 | 32 | 0 | 5 | 4 | 0.6154 | 0.122 |
| B1 majority class | 10 | 60 |  | 95 | 73 | 0 | 22 | 0 | 0.0 | 0.2316 |
| B2 one-sensor rule | 10 | 60 | 0.9629 | 95 | 69 | 4 | 0 | 22 | 0.9167 | 0.0421 |
| B3 logistic regression | 10 | 60 |  | 95 | 72 | 1 | 1 | 21 | 0.9545 | 0.0211 |
| B1 majority class | 11 | 120 |  | 37 | 32 | 0 | 5 | 0 | 0.0 | 0.1351 |
| B2 one-sensor rule | 11 | 120 | 0.9603 | 37 | 0 | 32 | 0 | 5 | 0.2381 | 0.8649 |
| B3 logistic regression | 11 | 120 |  | 37 | 26 | 6 | 0 | 5 | 0.625 | 0.1622 |
| B1 majority class | 13 | 120 |  | 42 | 33 | 0 | 9 | 0 | 0.0 | 0.2143 |
| B2 one-sensor rule | 13 | 120 | 0.9603 | 42 | 0 | 33 | 0 | 9 | 0.3529 | 0.7857 |
| B3 logistic regression | 13 | 120 |  | 42 | 22 | 11 | 0 | 9 | 0.6207 | 0.2619 |
| B1 majority class | 14 | 120 |  | 43 | 33 | 0 | 10 | 0 | 0.0 | 0.2326 |
| B2 one-sensor rule | 14 | 120 | 0.9603 | 43 | 33 | 0 | 10 | 0 | 0.0 | 0.2326 |
| B3 logistic regression | 14 | 120 |  | 43 | 33 | 0 | 3 | 7 | 0.8235 | 0.0698 |
| B1 majority class | 15 | 120 |  | 43 | 33 | 0 | 10 | 0 | 0.0 | 0.2326 |
| B2 one-sensor rule | 15 | 120 | 0.9603 | 43 | 33 | 0 | 0 | 10 | 1.0 | 0.0 |
| B3 logistic regression | 15 | 120 |  | 43 | 27 | 6 | 4 | 6 | 0.5455 | 0.2326 |
| B1 majority class | 16 | 120 |  | 42 | 32 | 0 | 10 | 0 | 0.0 | 0.2381 |
| B2 one-sensor rule | 16 | 120 | 0.9603 | 42 | 32 | 0 | 0 | 10 | 1.0 | 0.0 |
| B3 logistic regression | 16 | 120 |  | 42 | 32 | 0 | 0 | 10 | 1.0 | 0.0 |
| B1 majority class | 17 | 60 |  | 92 | 69 | 0 | 23 | 0 | 0.0 | 0.25 |
| B2 one-sensor rule | 17 | 60 | 0.7933 | 92 | 0 | 69 | 0 | 23 | 0.4 | 0.75 |
| B3 logistic regression | 17 | 60 |  | 92 | 68 | 1 | 0 | 23 | 0.9787 | 0.0109 |
