# Decision log

Write every team decision here with the date and the reason.


| Date | Decision | Reason | Decided by |
|---|---|---|---|
| | Stress (label 2) vs not stress (labels 1, 3, 4); labels 0 and 5-7 dropped | Simple two-class problem | |
| | Wrist device only (BVP, EDA, TEMP, ACC) | A student could wear it every day | |
| | Leave-one-subject-out testing | Test person is never seen in training | |
| 28 Nov 2026 | Cost settings A (hold back 1, false alarm 2, miss 3) and B (hold back 1, false alarm 4, miss 6); hold-back cap 40%; model is logistic regression | A confident miss costs more than a false alarm; fixed before any results | Jeff; data lead to confirm |
| 17 Dec 2026 | A window is invalid if ACC magnitude SD is above 0.20 g, there are fewer than 40 usable beat intervals per minute, BVP or EDA is flat, or values are missing | 0.20 g is about three times the 0.07 g spread of S2's accelerometer over its whole recording, so only clear movement is rejected. A resting pulse is well above 40 beats per minute, so fewer than 40 usable beat intervals per minute means much of the pulse was not detected. Both limits were set on physical grounds before any window counts were seen, not tuned on results. | Ibrahim Hidayat; accepted by Jeff in the PR #25 review |
| 17 Dec 2026 | Baselines: B1 and B2 give hard 0/1 probabilities; B2 threshold chosen by best stress F1 on training windows; B3 uses no class weights | Rules give no honest graded probability; no weights keeps probabilities usable for the hold-back threshold | Jeffery; reviewer to confirm |
|23 Dec 2026 | Test list frozen before any model was trained: 4801 windows (2829 at 30 s, 1356 at 60 s, 616 at 120 s) and 83 excluded. SHA-256 of evaluation/frozen_test_cases.csv: 6e2c32738a6645a807f04fe40d1e0c58263e6aaf55eb
aeff6432fe40ff84f23b | Every model is scored on exactly the same windows. `scripts/freeze_test_list.py --check` detects any change | Ibrahim Hidayat; approved by Jeff in PR #28 |
| 25 Dec 2026 | The window length is chosen in each fold by B3's mean stress F1 in an inner leave-one-subject-out loop over the 14 training people. A tie goes to the shorter window. The SD across people is the sample SD (n−1) | The methodology says "best average F1" without naming a model. B3 is the only baseline that learns from the features | Ibrahim Hidayat; accepted by Jeff in the review of the #17 PR. |
| 31 Dec 2026 | Repeated-stress rule: referral when confident stress occurs in at least 3 of the last 5 windows, counting the current window. Unsure, rejected, calm and help-request windows take a place but do not count or reset. Tau has no default | Matches test cases TC-R1 to TC-R5 and the design document; tau comes from the inner loop | Jeffery; Princess to confirm k and n |
