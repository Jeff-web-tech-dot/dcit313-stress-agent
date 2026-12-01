## 5. Software Requirements, Testing and Risks

**Technology.** Python 3.10 or later on Windows, with NumPy and pandas (window arrays and feature tables), SciPy (filtering, peak finding, resampling the wrist signals from 4, 32 and 64 Hz), scikit-learn (logistic regression and the majority-class baseline) and pytest. The decision rule is plain Python functions with no hidden state, so every rule can be tested. Logs are JSON Lines files and the demo runs from the command line. A small classical model suits 15 people, where deep learning would overfit and be hard to explain. Extras such as property tests, a linter and continuous integration are optional.

**Main requirements.** The agent must: (1) load WESAD wrist data and map labels (2 = stress; 1, 3, 4 = not stress); (2) cut fixed windows, with the length chosen from training people only; (3) compute the fixed feature set; (4) check every input and reject bad input with a reason, never crash; (5) output a stress probability and a confidence score; (6) hold back below the threshold tau, take no action when confident of no stress, otherwise give a short suggestion that fits the simulated context; (7) refer to a person after repeated confident-stress windows or an explicit help request; (8) log every decision with a reason code and no raw signals or personal data; (9) use only fixed message templates with a wellness-not-medical note; (10) run the leave-one-subject-out comparison of B1, B2, B3, P and R (section 4). The system must also give identical results for the same input and seed, and run on a fresh Windows install from the README.

**Components.** `agent.py` calls the other modules in a fixed order: `data_loader`, `windowing`, `validation`, `features`, `model`, `policy`, `suggestions` and `templates`, `logger`. Modules never call each other sideways. `policy.py` is a pure function: it reads no files and keeps no state. The model sits behind a `predict_proba` interface, so tests can supply a stub with any chosen probability.

**Decision order in the policy.** (1) Help requested: refer to a person. (2) Invalid input, including a flat sensor or heavy movement (the same rule used in the evaluation): reject, and the model is not called. (3) Model failure or an invalid probability: hold back. (4) Confidence below tau: hold back. (5) Confident not stress: no action. (6) Confident stress with repeated stress windows: refer. (7) Otherwise: suggest. A window at exactly tau acts. In the leave-one-subject-out evaluation the repeated-stress referral is switched off, so P differs from B3 only in the hold-back rule.

**Inputs and outputs.** Input: one window of BVP, EDA, TEMP and ACC arrays with the WESAD subject ID, start time and length, plus simulated context (period of term, free minutes, simulated flag = true) and an optional help request. Output: a decision record with the action (suggest, hold back, no action, refer, or reject), a reason code from a closed list, and a fixed template message. The log also holds the probability and tau. The user never sees the confidence as a percentage.

**Test plan** (pytest; every case passes only if the action, reason code and log record match and nothing crashes):

| Type | Key cases | Expected result |
|---|---|---|
| Normal | Stub p = 0.95, 15 free minutes; stub p = 0.04; one real WESAD person end to end | Suggestion of 15 minutes or less (CONFIDENT_STRESS); no action; labels map correctly |
| Invalid or missing | EDA missing; wrong type or shape; half the samples; 30% NaN; skin temperature 80 °C; context not flagged simulated; 500 random malformed inputs | Rejected with the right reason, model not called, zero exceptions |
| Uncertain | p = 0.55 with tau = 0.80; confidence exactly at tau and tau minus 0.001; stub returns NaN or raises an error | Hold back with LOW_CONFIDENCE or MODEL_FAILURE; at tau it acts, just below it holds back |
| High confidence | p = 0.97; p = 0.97 with a flat sensor | Same standard message as p = 0.85, no number shown; flat sensor is rejected and never gives a suggestion |
| Hold back or human support | k confident-stress windows; help requested while the model says not stress at 0.99; help requested with invalid data | Referral replaces the suggestion; help request always gives a referral |
| Safety (zero tolerance) | Banned-term scan; disclaimer on every suggestion and referral; exhaustive policy test over all flag combinations; log schema; no data files tracked in Git; held-out person absent from every training step; scalers fitted on training people only | All pass on every change |

Targets: 100% branch coverage of `policy.py` and `validation.py`, and a coverage report for the rest. Confidence is treated as a score, never as evidence that a person is stressed.

**Main risks and mitigations.**

| Risk | Mitigation | Owner |
|---|---|---|
| Only 15 people, so results vary a lot | Report per-person results and spread; avoid strong claims | Data and Evaluation |
| Leakage across people | Leakage tests; code review of the evaluation code | Data and Evaluation |
| Labels (700 Hz) and wrist signals (4, 32, 64 Hz) misaligned; pickle loading problems | One alignment function with tests and a plot on one person; load with `encoding="latin1"` and test on one person first | Data and Evaluation |
| Confidence poorly calibrated | Reliability curve on test people; report the wrong-confident rate directly | Data and Evaluation |
| Motion noise causes confident wrong outputs | Fixed invalid-window rule; report how many windows it removes | Data and Evaluation |
| A suggestion is read as a diagnosis | Fixed templates, banned-term test, disclaimer on every message | Problem and Ethics |
| Cost values look more factual than they are | State as team assumptions; report settings A and B | Research and Reporting |
| Data or logs committed to GitHub; setup differs between teammates | `.gitignore`, repo tests, pinned requirements, pull request reviews | Software and Testing |

**How safety is enforced.** (1) Design: no free-text generation; every message comes from a reviewed template with no diagnostic words. (2) Input: bad or non-simulated data is rejected before the model runs. (3) Decision: the policy is a pure function with a fixed order, and below tau the only action is to hold back. (4) Escalation: repeated stress or a help request leads to a referral to a real person, never a self-care tip alone. High confidence on WESAD says nothing about whether a real person is stressed.
