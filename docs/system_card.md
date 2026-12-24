# System Card: Confidence-Aware Stress Support Agent (Milestone 3 baselines)

| Field | Entry |
|---|---|
| System and version | Baselines B1 to B3 of the Confidence-Aware Stress Support Agent. Version: **TODO** (release tag or commit) |
| Team and contact | Team AI Empire, DCIT 313, University of Ghana. Contact: **TODO** (name and email) |
| Date and update history | 2026-12-23 first draft. 2026-12-24 revised after team review (Template C fields, B2/B3 details, shorter). Milestone 4 adds the hold-back agent. |

## Purpose and use

- **Intended users:** University of Ghana students in exam and deadline weeks, using a wrist device they could wear daily. In this project only the course team runs it, on WESAD data. No real students use it.
- **Included uses:** Course research on whether hold-back reduces wrong confident recommendations, tested on WESAD.
- **Excluded uses:** Medical or diagnostic use. Replacing real help from a person. Decisions about grades, discipline, health care or access to services. Use on real students without written lecturer approval and any University ethics approval required.

## Inputs, outputs and actions

- **Inputs:** Fixed-length windows (50% overlap) of wrist BVP, EDA, TEMP and ACC from WESAD, plus simulated context (for example, exam week), always labelled as simulated. Candidate lengths are 30, 60 and 120 s. Chosen length: **TODO** (chosen on training people only).
- **Outputs and actions in this milestone:** A stress / not-stress prediction for each valid window. The baselines act on every window.
- **Full system (Milestone 4):** show a short suggestion, hold back and say it is not sure, or suggest talking to someone if stress keeps appearing. Every decision is logged in the full system only.

## Baselines

| Baseline | What it does |
|---|---|
| B1 Majority class | Always predicts the most common class in the training data. |
| B2 One-sensor rule | Uses the window's mean EDA. The threshold is learned on training windows only (best stress F1). Outputs 0 or 1. |
| B3 Logistic regression, always acts | Uses the 11 window features (heart rate and variability, EDA, skin temperature, movement; see `docs/datasheet.md`). Scaler fitted on training data only. No class weights. Acts on every window. |

## Data and licence

WESAD (Schmidt et al., 2018), 15 usable people (S2 to S17 except S12). Downloaded **TODO: use the Created date of WESAD.zip, same as the datasheet**. The page names no formal licence but allows non-commercial use with credit. This is a non-commercial course project and the authors are cited. The dataset and `.pkl` files are not on GitHub. Counts and invalid windows: `docs/datasheet.md`.

## Evaluation design

- Leave-one-subject-out testing, 15 rounds.
- Metrics: F1, confusion matrix, wrong-confident rate, hold-back rate, cost table for wrong decisions.
- No baseline holds back (hold-back rate 0 by design), so their wrong-confident rate equals their error rate. P-A, P-B and R are measured in Milestone 4, and no expected values are claimed.
- Frozen test list: **TODO** (file name, issue #17). Leakage checks: **TODO** (link, issue #21).

## Known failures

Five logged baseline failures: **TODO** (list with links, issue #20).

## Limitations and safeguards

- Only 15 people. Stress was lab-induced, not real student life. The data is not Ghanaian, and we do not claim it represents UG students. Simulated context cannot show that advice helps real students.
- **Invalid windows:** Stress windows are rejected 8 to 15 times as often as not-stress windows, mostly for S8 and S11, so the baselines see fewer and less typical stress windows.
- Stress is about 21 to 22% of valid windows, so a majority-class model looks accurate while missing all stress.
- Safeguards: non-authoritative wellness prototype, no diagnosis, never replaces real help, no private data stored, no human participants. Any classroom or expert review or user feedback in Milestone 4 happens only after written lecturer approval (and University ethics approval where required).

## Bias, language and access

Trained and tested on non-Ghanaian lab data, so performance on UG students is unknown. Suggestion language and wording are untested with users (**TODO:** state the language used). Needs a wrist device, so students without one cannot use it. Wrist signals can differ across people and conditions, and movement-heavy windows are excluded.

## Human oversight and deployment requirements

- **Oversight:** Team code changes need a reviewed pull request. The tool refers students to a person and never decides for them. Lecturer approval is required before any contact with people.
- **Deployment:** None. Not deployed and not for deployment. Any pilot would first need lecturer approval, University ethics approval and a safety review.
