# Frozen test list

Created by `scripts/freeze_test_list.py` from the tables made by `scripts/run_preprocessing.py`, before any model was trained. Do not edit these files. The lists hold identifiers and the true label only, no features.

## Files

| File | What it holds |
|---|---|
| frozen_test_cases.csv | All test windows at the three window lengths (4801 rows) |
| frozen_test_cases_30s.csv | The 30 s windows (2829 rows) |
| frozen_test_cases_60s.csv | The 60 s windows (1356 rows) |
| frozen_test_cases_120s.csv | The 120 s windows (616 rows) |
| excluded_windows.csv | The 83 windows rejected for poor signal, with the reason |
| checksums.sha256 | The SHA-256 fingerprint of each file above |
| .gitattributes | Stops Git changing line endings, which would change the checksums |

## Columns

- `frozen_test_cases*.csv`: `subject` (WESAD person number, for example 2 for S2), `start_s` (window start in seconds from the start of the recording), `length_s` (window length in seconds), `label` (1 = stress, 0 = not stress).
- `excluded_windows.csv`: the same columns plus `wesad_label` (the original WESAD label, 1 to 4) and `reason` (too much movement or too few pulse peaks).

## How to check

Run `python scripts/freeze_test_list.py --check`. It prints OK for every file that matches its checksum and CHANGED for any file that differs. The script refuses to overwrite an existing list.

## Which file each fold uses

In each leave-one-subject-out fold, the window length is chosen from the 14 training people only. The held-out person is then tested on that person's rows in the per-length file for the chosen length. The choices are saved in `results/tables/baselines_window_length.csv` by `scripts/run_baselines.py`. The combined file is for counting and reference.
