## 4. Data, Preparation and Evaluation Protocol

**Data.** We use WESAD (Schmidt et al., 2018), downloaded in November 2026 from the dataset's own page (https://uni-siegen.sciebo.de/s/HGdUkoNlW1Ub0Gx). The page names no formal licence. It allows scientific, non-commercial use with credit to the owners, which fits this coursework. The dataset is not stored in the repository. Seventeen people took part. The authors discarded S1 and S12 for sensor malfunction, so we use 15 (S2 to S17), all downloaded. We use the wrist device only (BVP 64 Hz, EDA 4 Hz, TEMP 4 Hz, ACC 32 Hz, as stated in the dataset readme). Labels: stress (2) against not stress (1, 3, 4); labels 0 and 5 to 7 are dropped.

**Data access check.** We loaded subject S2 from the downloaded files. The four wrist signals and the labels each cover 6,079 seconds (about 101 minutes), which matches the sampling rates in the dataset readme. In S2, stress covers 615 s and not stress (labels 1, 3 and 4) covers 2,274 s, so stress is about 21% of the labelled time. Labels 0, 6 and 7 are dropped, and S2 has no label 5. These counts are for one person; the counts for all 15 will be reported after preprocessing.

**Preparation.** Each recording is cut into fixed windows with 50% overlap (30, 60 or 120 s). A window keeps a label only if at least 90% of its samples share one retained label. Windows with too much movement or too few detectable pulse peaks are marked invalid by a rule fixed before any test result is seen; the same rule applies to every model, and the number removed is reported. Features are fixed in advance: heart rate, SDNN and RMSSD (BVP); mean, standard deviation, slope and peak count (EDA); mean and slope (TEMP); mean and standard deviation of movement magnitude (ACC). Features are standardised with a scaler fitted on training people only. No per-person normalisation uses the test person's own data.

**Leave-one-subject-out testing.** There are 15 folds. In each fold one person is the test person and the other 14 are training people. The window length, the scaler, the model and the confidence threshold (tau) are all chosen from the 14 training people only, using an inner leave-one-subject-out loop. The test person is used once, for final scoring. The split is by person, never by window. Seeds are fixed and recorded.

**Models compared** (same frozen test windows for all):

| Model | How it decides | Holds back? |
|---|---|---|
| B1 Majority class | Always "not stress" | No |
| B2 One-sensor rule | Stress if mean EDA is above a threshold learned on training people | No |
| B3 Logistic regression, always act | More probable class | No |
| P Logistic regression + hold back | As B3, but holds back if top probability is below tau | Yes |
| R Random hold-back (control) | As B3, but holds back random windows at the same rate as P on that test fold | Yes |

Holding back always lowers the wrong-confident rate, so P must also beat R to show that the confidence score is informative. R is repeated 100 times with fixed seeds.

**Metrics** (chosen before results are seen). N is the number of valid test windows.
- F1 of the stress class, and the confusion matrix (2x2 for B1 to B3; with a "held back" column for P and R).
- **Wrong-confident rate** = acted windows that were wrong / N. Also the error rate among acted windows only.
- **Hold-back rate** = held-back windows / N, and the number of real stress windows that were held back.
- Expected cost per window under a cost table (confident false alarm, confident miss, hold back, correct). The cost values are a team judgement, fixed before test results are seen: setting A (hold back 1, confident false alarm 2, confident miss 3) and setting B (hold back 1, false alarm 4, miss 6). Tau is chosen separately for each setting, from 0.50 to 0.95 in steps of 0.05, as the lowest expected cost with a hold-back cap of 40%, giving P-A and P-B.
- Mean and standard deviation over the 15 people, plus a per-person table. No significance claim is made beyond what 15 people support.

| Model / variant | Test cases | Main metric (stress F1) | Failure metric (wrong-confident rate) | Hold-back rate | Runtime |
|---|---|---|---|---|---|
| B1, B2, B3 | n = pending | pending | pending | 0 | pending |
| P-A and P-B (proposed) | n = pending | pending | pending | pending | pending |
| R (control) | n = pending | pending | pending | pending | pending |

Removing the hold-back rule from P gives B3, which serves as the ablation. The list of test windows (person ID, window start, window length, true label) is saved as a frozen file, with a checksum, before any model is trained. After the runs, we will analyse at least five real failures (case ID, true label, agent output, likely reason).

**Limitations.** Only 15 people. Stress was created in a lab protocol (details in Schmidt et al., 2018). The data are not from Ghanaian students. The context inputs are simulated, so the results show whether the method works on WESAD, not whether it helps real students. Wrist signals are sensitive to movement. Class counts per person will be reported once preprocessing has run. No private student data is collected or stored.
