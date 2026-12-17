## 3. Agent Design and Decision Policy

### 3.1 PEAS description

| | Description |
|---|---|
| **Performance measure** | Main measure: the wrong-confident rate (windows where the agent acted and was wrong, divided by all valid windows), lower than the always-act baseline B3 and better than the random hold-back control R. Also reported: stress F1, error rate among acted windows, hold-back rate, number of stress windows held back, and expected cost under cost settings A and B. Safety measure: no diagnostic wording, and no suggestion on invalid, failed or unsure input (zero tolerance in the tests). |
| **Environment** | A simulated student-wellness setting: WESAD wrist recordings of 15 people, replayed window by window, plus simulated context. It is partially observable (stress is inferred from noisy wrist signals), stochastic, static (recorded data), single-agent, with discrete actions. Each window is one decision, with a short memory for repeated stress. |
| **Actuators** | A fixed-template message (a suggestion, "not sure", no action, or a referral to a person), a log record, and a printed trace in the demo. The agent takes no action in the real world. |
| **Sensors** | Wrist BVP (64 Hz), EDA (4 Hz), TEMP (4 Hz) and ACC (32 Hz), cut into windows. Simulated context (period of term, free minutes, simulated flag). An optional help request. Simulated feedback. |

### 3.2 Agent type and architecture

The agent is a model-based agent with a learned perception step and an explicit rule-based policy. Its internal state is small: the recent decisions (for the repeated-stress rule), the settings (tau, k, n, window length), and simulated feedback that can change only which suggestion is picked. We do not use search (BFS, A*) because the agent never plans a sequence of steps: choosing a suggestion is a filter on a fixed library by free minutes. We do not use reinforcement learning because we have no real feedback data.

Figure 1 shows the components. `agent.py` calls them in a fixed order: validation, features, model, policy, suggestions and templates, logger. The model is separate from the policy, so changing the model cannot change the safety rules. The policy is a pure function (no files, no randomness, no state), so the same input always gives the same decision. Every path, including a rejection, ends in the logger. The evaluation harness runs outside the agent.

![Figure 1. Architecture of the agent](figures/fig_architecture.png)

### 3.3 Confidence-aware decision policy

The model gives p, the probability of stress. The confidence is c = max(p, 1 - p). The agent acts only if c is at or above the threshold tau. Below tau the only possible action is to hold back (abstain). A window at exactly tau acts, and this boundary is tested.

**How tau is determined.** Tau is not set by hand and is never tuned on the test person. In each fold, an inner leave-one-subject-out loop over the 14 training people gives out-of-fold probabilities. For each candidate tau from 0.50 to 0.95 in steps of 0.05, we compute the hold-back rate and the expected cost under each cost setting. We keep the candidates with a hold-back rate of at most 40% and choose the one with the lowest expected cost (ties go to the lower hold-back rate). The same procedure is run for cost setting A and for setting B, so the proposed agent has two versions, P-A and P-B (tau is chosen separately for each).

**Why tau should be above 0.5.** Suppose the probabilities are well calibrated. Let h be the cost of holding back, a the cost of a confident false alarm and m the cost of a confident miss. Acting on a stress prediction is worth it when a(1 - p) is at most h, so p is at least 1 - h/a. Acting on a not-stress prediction is worth it when m times p is at most h, so p is at most h/m.

| Cost setting | h | a | m | Act on "stress" if p is at least | Act on "not stress" if p is at most |
|---|---|---|---|---|---|
| A (balanced) | 1 | 2 | 3 | 0.50 | 0.33 |
| B (cautious) | 1 | 4 | 6 | 0.75 | 0.17 |

So whenever a wrong decision costs more than holding back, the agent should hold back in a middle band, and we expect tau to fall roughly between 0.5 and 0.85. These numbers are a reference and a sanity check. They are not used to set tau, because logistic regression probabilities may not be calibrated (we check this with a reliability curve). One symmetric tau is also a simplification of the cost-optimal rule, which has one threshold for each side. We keep one parameter so that the comparison changes one thing: hold-back on or off.

### 3.4 When the agent acts, holds back or refers

The rules are checked in this order (Figure 2). Each one is a testable condition with a reason code.

| Outcome | Conditions | Reason code |
|---|---|---|
| **Refer to a person** | The user asked for help (always checked first, even if the sensor data is bad), or confident stress occurred in at least k of the last n windows of a session. k = 3 and n = 5 (see below). Held-back and rejected windows do not count. | USER_REQUEST, PERSISTENT_STRESS |
| **Reject input** | The input is incomplete, malformed, out of range, not flagged simulated, or poor quality (flat signal or heavy movement). The model is not called and no decision is made. | the rejection reason, for example MISSING_FIELD or POOR_QUALITY |
| **Hold back (abstain)** | The model failed or gave an invalid probability, or the confidence is below tau. The message says the system is not sure. No suggestion, and no claim about stress. | MODEL_FAILURE, LOW_CONFIDENCE |
| **No action** | The input is valid, the confidence is at or above tau, and the prediction is not stress. | CONFIDENT_NOT_STRESS |
| **Self-care suggestion** | The input is valid, no help was requested, the model output is valid, the confidence is at or above tau, the prediction is stress, and the repeated-stress rule is not triggered. One suggestion is picked from a fixed library that fits the free minutes. | CONFIDENT_STRESS |

![Figure 2. Decision flow of the agent](figures/fig_decision_flow.png)

**Choice of k and n.** The repeated-stress rule is a design decision. It is not tuned on the data, and it is switched off in the evaluation. We use k = 3 and n = 5 for four reasons. (1) One confident window can never trigger a referral. (2) Windows overlap by 50%, so five windows cover three window lengths of time: 3 minutes with 60 s windows (90 seconds with 30 s windows, 6 minutes with 120 s windows). That is long enough to mean that stress keeps appearing, and short enough to be recent. (3) Up to two of the five windows may be calm, held back or rejected without cancelling the pattern. (4) Small numbers are easy to test at the boundary (k windows and k minus 1 windows). Neighbouring windows overlap and are correlated, so three windows show that the signal stayed high for a while, not three separate pieces of evidence. The Problem and Ethics Lead confirms the values.

Uncertainty always leads to holding back, never to a forced suggestion. The agent never diagnoses, uses only fixed reviewed messages with a wellness-not-medical note, and never shows the confidence as a percentage.

### 3.5 How the proposed agent differs from the baseline

| Model | What it is | Holds back? |
|---|---|---|
| B1 Majority class | Always predicts "not stress" | No |
| B2 One-sensor rule | Predicts stress if mean EDA is above a threshold learned on training people | No |
| B3 Logistic regression, always act | The same model, features, windows and scaler as P. Acts on every window (tau = 0.5, so c is never below it). | No |
| **P Proposed agent** (run as P-A and P-B, one for each cost setting) | **Identical to B3 except for one rule: it holds back when c is below tau** | **Yes** |
| R Random hold-back (control) | Identical to B3, but holds back random windows at the same rate as P on that test fold | Yes (random) |

P and B3 differ in exactly one thing: the hold-back rule. The repeated-stress referral is switched off in the evaluation, so it cannot change the comparison. Holding back always lowers the wrong-confident rate, so P must also beat R to show that the confidence score carries information. The extra parts of the demo (input validation, templates, referral) are the same for every model and are outside the measured comparison.
