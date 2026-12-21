# Window counts per person

Valid windows and rejected (invalid) windows, split by class. Stress is WESAD label 2.
The rejection rule is in `src/stress_agent/features.py` and `docs/decision_log.md`.

## 30 s windows

| Subject | Stress | Not stress | Invalid stress | Invalid not stress |
|---|---|---|---|---|
| S2 | 39 | 144 | 0 | 0 |
| S3 | 41 | 146 | 0 | 0 |
| S4 | 41 | 151 | 0 | 0 |
| S5 | 42 | 151 | 0 | 1 |
| S6 | 42 | 148 | 0 | 1 |
| S7 | 38 | 149 | 3 | 0 |
| S8 | 28 | 149 | 15 | 0 |
| S9 | 42 | 150 | 0 | 0 |
| S10 | 47 | 151 | 0 | 0 |
| S11 | 24 | 150 | 20 | 0 |
| S13 | 42 | 151 | 0 | 0 |
| S14 | 44 | 149 | 0 | 0 |
| S15 | 42 | 144 | 2 | 4 |
| S16 | 43 | 147 | 0 | 2 |
| S17 | 47 | 147 | 0 | 1 |
| **Total** | **602** | **2227** | **40** | **9** |

Share rejected: stress 6.2%, not stress 0.4%.
Most rejections: S11 (20), S8 (15), together 35 of 49 rejected windows.

## 60 s windows

| Subject | Stress | Not stress | Invalid stress | Invalid not stress |
|---|---|---|---|---|
| S2 | 19 | 68 | 0 | 0 |
| S3 | 20 | 69 | 0 | 0 |
| S4 | 19 | 71 | 0 | 0 |
| S5 | 20 | 71 | 0 | 1 |
| S6 | 20 | 71 | 0 | 1 |
| S7 | 19 | 73 | 0 | 0 |
| S8 | 14 | 70 | 7 | 0 |
| S9 | 20 | 71 | 0 | 0 |
| S10 | 22 | 73 | 0 | 0 |
| S11 | 11 | 72 | 10 | 0 |
| S13 | 21 | 72 | 0 | 0 |
| S14 | 21 | 73 | 0 | 0 |
| S15 | 21 | 72 | 0 | 0 |
| S16 | 20 | 71 | 0 | 1 |
| S17 | 23 | 69 | 0 | 1 |
| **Total** | **290** | **1066** | **17** | **4** |

Share rejected: stress 5.5%, not stress 0.4%.
Most rejections: S11 (10), S8 (7), together 17 of 21 rejected windows.

## 120 s windows

| Subject | Stress | Not stress | Invalid stress | Invalid not stress |
|---|---|---|---|---|
| S2 | 9 | 32 | 0 | 0 |
| S3 | 9 | 32 | 0 | 0 |
| S4 | 9 | 32 | 0 | 0 |
| S5 | 9 | 33 | 0 | 0 |
| S6 | 9 | 31 | 0 | 1 |
| S7 | 9 | 33 | 0 | 0 |
| S8 | 6 | 33 | 4 | 0 |
| S9 | 9 | 32 | 0 | 0 |
| S10 | 10 | 32 | 0 | 0 |
| S11 | 5 | 32 | 5 | 0 |
| S13 | 9 | 33 | 0 | 0 |
| S14 | 10 | 33 | 0 | 0 |
| S15 | 10 | 33 | 0 | 0 |
| S16 | 10 | 32 | 0 | 1 |
| S17 | 10 | 30 | 0 | 2 |
| **Total** | **133** | **483** | **9** | **4** |

Share rejected: stress 6.3%, not stress 0.8%.
Most rejections: S11 (5), S8 (4), together 9 of 13 rejected windows.
