# System Card: Confidence-Aware Stress Support Agent (Milestone 3 baselines)

**Status:** Draft for Milestone 3. This card covers the **baselines only**. The hold-back agent is built and evaluated in Milestone 4, and this card will be extended then. Items marked **TODO** depend on results from other issues.

## 1. Intended users

- University of Ghana students during demanding exam and deadline weeks.
- The agent is designed around a wrist device a student could wear every day.
- In this project it is run only on WESAD data by the course team. No real students use it.

## 2. Excluded uses

- Not a medical or diagnostic tool. It makes no diagnosis.
- Must not replace real help from a person.
- Not for decisions about a student's grades, discipline, health care or access to services.
- Not for use on real students without lecturer discussion and University ethics approval.
- No claim that WESAD represents UG students.

## 3. Inputs

- A short fixed-length window of wrist-sensor readings from WESAD: BVP, EDA, TEMP, ACC.
- Simulated context (for example, exam week and 15 free minutes), always labelled as simulated.
- Windows: fixed-length with 50% overlap. Candidate lengths are 30 s, 60 s and 120 s; the final length is chosen using training participants only. **TODO:** record the chosen length.
- Features (11 per window): BVP mean heart rate, SDNN, RMSSD; EDA mean, standard deviation, slope, peak count; TEMP mean and slope; ACC magnitude mean and standard deviation.
- Invalid windows (movement SD above 0.20 g, fewer than 40 usable beat intervals per minute, flat BVP or EDA, missing values) are excluded. See `docs/datasheet.md`.

## 4. Outputs and actions

- **Prediction:** stress or not stress. Logistic regression also gives a confidence score.
- **Planned actions in the full system:** show a short context-fitting suggestion, hold back and say it is not sure, or suggest talking to someone if stress keeps appearing.
- **In Milestone 3:** the baselines only predict, and the logistic regression baseline always acts on its answer. Holding back and referral are **not** part of this milestone.
- Every decision is logged. No private data is stored.

## 5. Baselines (this milestone)

| Baseline | What it does |
|---|---|
| B1 Majority class | Always predicts the most common class in the training data. |
| B2 One-sensor rule | Predicts from a single sensor using a simple rule. Sensor and threshold: **TODO** (from Jeffery's issue). |
| B3 Logistic regression, always acts | Predicts stress or not stress and acts on every prediction, however low the confidence. |

These are reference points for the hold-back comparison in Milestone 4.

## 6. Datasets and licence

- WESAD (Schmidt et al., 2018), 15 usable participants (S2 to S17, excluding S12). S1 and S12 were discarded by the dataset authors for sensor malfunction.
- Downloaded 18 July 2026. The page names no formal licence but allows non-commercial use with credit to the owners. This is a non-commercial course project and the authors are cited.
- The dataset and `.pkl` files are not stored on GitHub. See `docs/datasheet.md` for counts and invalid windows.

## 7. Evaluation design

- Leave-one-subject-out testing, 15 rounds. Each person is the test set once.
- The window length is chosen using training participants only.
- Metrics: F1, confusion matrix, wrong-confident rate, holdback rate, and a cost table for wrong decisions.
- **Hold-back rate** = windows where the agent held back / all valid windows.
- **Milestone 3 status:** only the baselines B1, B2 and B3 are evaluated. None of them holds back, so their hold-back rate is 0 by design. They act on every window, so their wrong-confident rate equals their error rate.
- **Milestone 4:** the proposed confidence-aware agent (P-A, P-B) and the random hold-back control (R) are evaluated later. Their hold-back rate and the number of stress windows held back are not yet measured, and no expected values are claimed here. Design settings that apply later: tau is chosen from the training people only, with a hold-back cap of 40% and cost settings A and B.

| Model | Hold-back rate | Wrong-confident rate | Status |
|---|---|---|---|
| B1 Majority class | 0 (never holds back) | = error rate | Evaluated in Milestone 3 |
| B2 One-sensor rule | 0 (never holds back) | = error rate | Evaluated in Milestone 3 |
| B3 Logistic regression, always act | 0 (never holds back) | = error rate | Evaluated in Milestone 3 |
| P-A, P-B (proposed) | not yet measured | not yet measured | Milestone 4 |
| R Random hold-back | not yet measured | not yet measured | Milestone 4 |

- Frozen list of test windows: **TODO** (file name from Issue 3).
- Leakage checks: see the team's leakage document (Wendy). **TODO:** link it here.

## 8. Known failures

To be filled from the five logged failures (Wendy). **TODO:** list each failure with a short description and a link to its log entry.

Unacceptable failures defined for the prototype:
- Giving a confident suggestion that is wrong.
- Presenting the tool as a diagnosis or as a replacement for real help.
- Storing or exposing private student data.

## 9. Limitations

- Only 15 participants.
- Stress was created in a lab, not in real student life.
- The data is not Ghanaian.
- Simulated context cannot show that the advice helps real students. Results show only whether the method works on WESAD.
- The baselines in this milestone do not hold back, so they show the cost of always acting but not the benefit of holding back.

## 10. Ethical safeguards

- A non-authoritative wellness prototype.
- Makes no diagnosis and never replaces real help.
- Logs every decision and stores no private data.
- No human participants. Any future user feedback would first be discussed with the lecturer and go through the University's ethics approval process.
