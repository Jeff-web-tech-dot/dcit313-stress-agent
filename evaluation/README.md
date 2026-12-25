\# Frozen test list



Created by `scripts/freeze\_test\_list.py` from the tables made by `scripts/run\_preprocessing.py`, before any model was trained. Do not edit these files. The lists hold identifiers and the true label only, no features.



\## Files



| File | What it holds |

|---|---|

| frozen\_test\_cases.csv | All test windows at the three window lengths (4801 rows) |

| frozen\_test\_cases\_30s.csv | The 30 s windows (2829 rows) |

| frozen\_test\_cases\_60s.csv | The 60 s windows (1356 rows) |

| frozen\_test\_cases\_120s.csv | The 120 s windows (616 rows) |

| excluded\_windows.csv | The 83 windows rejected for poor signal, with the reason |

| checksums.sha256 | The SHA-256 fingerprint of each file above |

| .gitattributes | Stops Git changing line endings, which would change the checksums |



\## Columns



\- `frozen\_test\_cases\*.csv`: `subject` (WESAD person number, for example 2 for S2), `start\_s` (window start in seconds from the start of the recording), `length\_s` (window length in seconds), `label` (1 = stress, 0 = not stress).

\- `excluded\_windows.csv`: the same columns plus `wesad\_label` (the original WESAD label, 1 to 4) and `reason` (too much movement or too few pulse peaks).



\## How to check



Run `python scripts/freeze\_test\_list.py --check`. It prints OK for every file that matches its checksum and CHANGED for any file that differs. The script refuses to overwrite an existing list.



\## Which file each fold uses



In each leave-one-subject-out fold, the window length is chosen from the 14 training people only. The held-out person is then tested on that person's rows in the per-length file for the chosen length. The choices are saved in `results/tables/baselines\_window\_length.csv` by `scripts/run\_baselines.py`. The combined file is for counting and reference.

