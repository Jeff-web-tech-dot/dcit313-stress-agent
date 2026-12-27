# Datasheet: WESAD subset for the Confidence-Aware Stress Support Agent

Milestone 3 (baselines and test set). Counts come from `docs/window_counts.md`, produced by `scripts/run_preprocessing.py` (issue #15). Items marked **TODO** are not yet decided or not yet produced.

## 1. Source and terms

- **Dataset:** WESAD, Wearable Stress and Affect Detection.
- **Citation:** Schmidt, P., Reiss, A., Dürichen, R., Marberger, C., & Van Laerhoven, K. (2018). Introducing WESAD, a multimodal dataset for wearable stress and affect detection. *Proceedings of the 20th ACM International Conference on Multimodal Interaction (ICMI '18)*, 400-408. https://doi.org/10.1145/3242969.3242985
- **Downloaded:** November 2026, from the dataset's own page.
- **Terms:** The page names no formal licence but allows non-commercial use with credit to the owners. This is a non-commercial course project and the authors are credited above.
- **Storage rule:** The dataset and any `.pkl` files are never committed to GitHub. Processed tables are written to `data/processed/`, which Git ignores.

## 2. Participants used

- **15 usable participants:** S2 to S17, excluding S12.
- **Who they are:** 12 male and 3 female, mean age 27.5.
- **Excluded:** S1 and S12 were discarded by the dataset authors for sensor malfunction.
- **Human subjects:** None are recruited by our team. No private University of Ghana student data is used.

Invalid windows: the rejection rule removes stress windows more often than not-stress windows (stress 6.2%, 5.5% and 6.3% at 30, 60 and 120 s; not stress 0.4%, 0.4% and 0.8%), which is between 8 and 15 times as often depending on window length. S8 and S11 account for most rejections (35 of 49 at 30 s). Results therefore cover windows with a usable signal, and they under-represent stress with heavy wrist movement.Rejection reasons: only two reasons occurred on WESAD, too much movement and too few pulse peaks. The flat-line and missing-value rules never fired.
## 3. What is used from the data

- **Device and signals:** Wrist device only: BVP, EDA, TEMP, ACC.
- **Labels:** Stress = WESAD label 2. Not stress = labels 1, 3 and 4. Labels 0 and 5 to 7 are dropped.
- **Windowing:** Each person's recording is cut into fixed-length windows with 50% overlap. A window is kept only if one label covers at least 90% of it. Windows with no dominant label, or whose label is 0 or 5 to 7, are skipped and are **not** counted as invalid (they are not signal-quality failures).
- **Candidate window lengths:** 30 s, 60 s and 120 s. The final length is chosen using training participants only. **TODO:** record the chosen length once it is decided.
- **Features (11 per valid window):** BVP mean heart rate, SDNN, RMSSD; EDA mean, standard deviation, slope, number of peaks; TEMP mean and slope; ACC magnitude mean and standard deviation.
- **Simulated context** (for example, exam week, free minutes) is added by the team, is labelled as simulated, and is never presented as real user feedback.

## 4. Counts per person

Valid windows per class, and invalid windows, for each candidate length. Windows overlap by 50%, so neighbouring windows from the same person are not independent.

### 30 s windows

| Participant | Stress | Not stress | Invalid |
|---|---|---|---|
| S2 | 39 | 144 | 0 |
| S3 | 41 | 146 | 0 |
| S4 | 41 | 151 | 0 |
| S5 | 42 | 151 | 1 |
| S6 | 42 | 148 | 1 |
| S7 | 38 | 149 | 3 |
| S8 | 28 | 149 | 15 |
| S9 | 42 | 150 | 0 |
| S10 | 47 | 151 | 0 |
| S11 | 24 | 150 | 20 |
| S13 | 42 | 151 | 0 |
| S14 | 44 | 149 | 0 |
| S15 | 42 | 144 | 6 |
| S16 | 43 | 147 | 2 |
| S17 | 47 | 147 | 1 |
| **Total** | 602 | 2227 | 49 |

Stress share of valid windows: 602/2829 = 21.3%

### 60 s windows

| Participant | Stress | Not stress | Invalid |
|---|---|---|---|
| S2 | 19 | 68 | 0 |
| S3 | 20 | 69 | 0 |
| S4 | 19 | 71 | 0 |
| S5 | 20 | 71 | 1 |
| S6 | 20 | 71 | 1 |
| S7 | 19 | 73 | 0 |
| S8 | 14 | 70 | 7 |
| S9 | 20 | 71 | 0 |
| S10 | 22 | 73 | 0 |
| S11 | 11 | 72 | 10 |
| S13 | 21 | 72 | 0 |
| S14 | 21 | 73 | 0 |
| S15 | 21 | 72 | 0 |
| S16 | 20 | 71 | 1 |
| S17 | 23 | 69 | 1 |
| **Total** | 290 | 1066 | 21 |

Stress share of valid windows: 290/1356 = 21.4%

### 120 s windows

| Participant | Stress | Not stress | Invalid |
|---|---|---|---|
| S2 | 9 | 32 | 0 |
| S3 | 9 | 32 | 0 |
| S4 | 9 | 32 | 0 |
| S5 | 9 | 33 | 0 |
| S6 | 9 | 31 | 1 |
| S7 | 9 | 33 | 0 |
| S8 | 6 | 33 | 4 |
| S9 | 9 | 32 | 0 |
| S10 | 10 | 32 | 0 |
| S11 | 5 | 32 | 5 |
| S13 | 9 | 33 | 0 |
| S14 | 10 | 33 | 0 |
| S15 | 10 | 33 | 0 |
| S16 | 10 | 32 | 1 |
| S17 | 10 | 30 | 2 |
| **Total** | 133 | 483 | 13 |

Stress share of valid windows: 133/616 = 21.6%

## 5. Invalid windows

A window with a usable label is invalid if any of these hold (decided 2026-12-17, fixed before any model was trained):

- **Too much movement:** the standard deviation of ACC magnitude is above 0.20 g.
- **Too few pulse peaks:** fewer than 40 usable beat intervals per minute (a plausible interval is 0.33 to 1.5 s), or too few to compute RMSSD.
- **Flat line:** the BVP or EDA signal never changes.
- **Missing values:** any missing or non-finite value in BVP, EDA, TEMP or ACC.

Why: movement and weak pulse signals make features unreliable. Per the decision log, the rule rejected 5.5% to 6.3% of stress windows and under 1% of not-stress windows. Only the movement and pulse-peak rules ever fired on WESAD. Rejected windows are not silently deleted: the `invalid_<length>s.csv` files are kept locally (they are not on GitHub) and are listed with their reasons in `evaluation/excluded_windows.csv` once Ibrahim's pull request is merged.

Invalid windows are very uneven across people. S11 has 20 invalid windows and S8 has 15 at 30 s, while most people have 0 to 3.

## 6. Limits

- Only 15 participants.
- Stress was created in a lab, not in real student life.
- The data is not Ghanaian. We do not claim it represents University of Ghana students.
- Simulated context cannot show that the advice helps real students. Results show only whether the method works on WESAD.
- Stress windows are rejected 8 to 15 times as often as not-stress windows (5.5% to 6.3% versus under 1%), mostly for S8 and S11.
- Stress is the minority class (about 21 to 22% of valid windows at every length), so a model that always predicts not stress looks accurate.
- S11 and S8 lose the most stress windows to the invalid rule (S11 keeps 24 stress windows at 30 s, against about 40 to 47 for most people).
- Overlapping windows from the same person are correlated, so the number of windows overstates how much independent data there is.

## 7. Evaluation use

- Evaluation is leave-one-subject-out (15 rounds): each person is held out once as the test set.
- The hold-back rate is 0 by design for the Milestone 3 baselines, because none of them holds back.
- The frozen list of test windows is produced in issue #17. **TODO:** link its file name here.
