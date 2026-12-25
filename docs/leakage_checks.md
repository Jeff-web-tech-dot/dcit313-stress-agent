# Leakage checks

Leakage means information from the held-out person reaching the training, a threshold or a choice of setting. The rule from section 4.3 of `dataset_and_evaluation_methodology.md` is: anything learned from data is learned from the 14 training people only. This page lists every place where something is learned, and how we checked it.

Run the automatic checks with `python -m pytest tests/test_leakage.py tests/test_run_baselines.py tests/test_freeze.py -q`.

## Checks

| # | What could leak | Where it happens | How it is checked |
|---|---|---|---|
| 1 | Splitting by window instead of by person | `loso_splits` in `data_loading.py`, used by `run_baselines.py` | Automatic: `test_every_person_is_tested_once_and_never_in_training` (the test person is never in the 14 training people, and each person is tested exactly once) |
| 2 | Scaler mean and spread (B3) | `LogisticAlwaysAct.fit` in `models.py` | Automatic: `test_scaler_is_fitted_on_training_windows_only` (the scaler equals the training mean, and predicting on very different test windows does not change it) |
| 3 | EDA threshold (B2) | `EdaThreshold.fit` in `models.py` | Automatic: `test_eda_threshold_is_learned_on_training_windows_only` (the threshold comes from training values and does not change after predicting) |
| 4 | Model weights (B3) | `fit` is called only with the 14 training people's windows in `run_baselines.py` | Code review, plus checks 2 and 5 |
| 5 | Window length chosen with the test person's data | `choose_window_length` in `run_baselines.py`, called with the 14 training people only | Automatic: `test_window_length_choice_ignores_the_held_out_person` (destroying S17's features leaves S17's fold decision unchanged, while S2's fold, which trains on S17, changes) |
| 6 | Test windows changed after seeing results | `evaluation/` and `freeze_test_list.py --check`, run at the start of every `run_baselines.py` run | Automatic: `test_run_stops_if_frozen_list_changed` and `test_freeze_is_stable_and_detects_changes` |
| 7 | Features using other windows or other people | `window_features` in `features.py` receives only the samples of one window | Code review: no statistic is computed across windows or across people |
| 8 | Per-person normalisation using the test person's own data | None is used | Code review of `features.py` and `models.py` |
| 9 | Features and invalid-window rules tuned on results | Fixed in `features.py` | Decision log, 17 Dec 2026 row: the limits were set before any window counts or model results were seen |
| 10 | Overlapping windows from one person on both sides of a split | Windows overlap by 50% | By construction: all windows of a person are on the same side (check 1) |

Checks 4, 7, 8 and 9 are done by reading the code and documents, not by an automatic test.

## Limits of these checks

- B1 to B3 results were first seen on 25 Dec 2026. After that date, any change to the features, the invalid-window rules or the window-length rule must be recorded in `decision_log.md` with the reason, and the frozen list changes only through a new, documented freeze.
- The window length is chosen using B3's F1. The methodology does not name a model, so this is a team choice recorded in `decision_log.md`.
- The proposed model P and its confidence threshold (tau) do not exist yet. When they are written, tau must be chosen with the inner loop on the training people only (methodology 4.4), and a matching test must be added here.
