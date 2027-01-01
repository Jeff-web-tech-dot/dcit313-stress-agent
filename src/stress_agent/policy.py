"""The decision rule: what the agent does with the model's answer (software document, section 4.4).

This is a pure function: it reads no files, uses no randomness and keeps no state, so the same input
always gives the same decision. The rules run in a fixed order, so a high confidence can never
override an earlier rule:
  1 help requested        -> REFER_TO_PERSON  (USER_REQUEST)
  2 invalid input         -> REJECT_INPUT     (the rejection reasons)
  3 model failure         -> HOLD_BACK        (MODEL_FAILURE)
  4 confidence below tau  -> HOLD_BACK        (LOW_CONFIDENCE)
  5 predicted not stress  -> NO_ACTION        (CONFIDENT_NOT_STRESS)
  6 repeated stress       -> REFER_TO_PERSON  (PERSISTENT_STRESS)
  7 otherwise             -> SUGGEST          (CONFIDENT_STRESS)
Tau has no default. It comes from the inner loop on the training people (methodology 4.4).
"""
import math  # checks that a probability is a real number
from dataclasses import dataclass  # a small read-only record for the decision
from typing import Optional  # works on Python 3.9 as well

# Actions
SUGGEST = "SUGGEST"
HOLD_BACK = "HOLD_BACK"
NO_ACTION = "NO_ACTION"
REFER_TO_PERSON = "REFER_TO_PERSON"
REJECT_INPUT = "REJECT_INPUT"

# Reason codes (the closed list from the software document)
USER_REQUEST = "USER_REQUEST"
MODEL_FAILURE = "MODEL_FAILURE"
LOW_CONFIDENCE = "LOW_CONFIDENCE"
CONFIDENT_NOT_STRESS = "CONFIDENT_NOT_STRESS"
PERSISTENT_STRESS = "PERSISTENT_STRESS"
CONFIDENT_STRESS = "CONFIDENT_STRESS"

# Repeated-stress rule: a referral needs confident stress in at least K of the last N windows
# (this window and the N - 1 before it). Design values, not tuned on data. Princess confirms them.
PERSISTENCE_K = 3
PERSISTENCE_N = 5

ALWAYS_ACT_TAU = 0.5  # tau of the always-act baseline B3: confidence is never below 0.5, so it never holds back


@dataclass(frozen=True)
class Decision:
    """What the agent decided and why."""
    action: str  # one of the five actions above
    reason: str  # a reason code (for REJECT_INPUT, the rejection reasons joined with commas)
    confidence: Optional[float] = None  # max(p, 1 - p) when the model was consulted


def valid_probability(p):
    """True only for a real number between 0 and 1 (not None, not NaN, not a bool)."""
    return (isinstance(p, (int, float)) and not isinstance(p, bool)
            and math.isfinite(p) and 0.0 <= p <= 1.0)


def decide(p_stress, tau, *, reject_reasons=(), help_requested=False, prior_confident_stress=0, k=PERSISTENCE_K):
    """Return the Decision for one window.

    p_stress: the model's probability of stress.
    tau: the confidence threshold. Required, between 0.5 and 1.
    reject_reasons: reasons the input is invalid (empty if it is fine).
    help_requested: the user asked for human support.
    prior_confident_stress: confident-stress windows among the previous N - 1 windows (from Session).
    k: confident-stress windows needed for a referral.
    """
    if not (isinstance(tau, (int, float)) and 0.5 <= tau <= 1.0):  # a bad setting must not pass silently
        raise ValueError("tau must be a number between 0.5 and 1.")
    if help_requested:  # rule 1: a person who asks for help always gets it, even with bad sensor data
        return Decision(REFER_TO_PERSON, USER_REQUEST)
    if reject_reasons:  # rule 2: the model is never called on invalid input
        return Decision(REJECT_INPUT, ",".join(sorted(set(reject_reasons))))
    if not valid_probability(p_stress):  # rule 3: no reliable prediction
        return Decision(HOLD_BACK, MODEL_FAILURE)
    confidence = max(p_stress, 1.0 - p_stress)  # how sure the model is, whichever way it leans
    if confidence < tau:  # rule 4: not sure enough; exactly tau counts as sure enough
        return Decision(HOLD_BACK, LOW_CONFIDENCE, confidence)
    if p_stress < 0.5:  # rule 5: confident that this is not stress
        return Decision(NO_ACTION, CONFIDENT_NOT_STRESS, confidence)
    if prior_confident_stress + 1 >= k:  # rule 6: this window and the earlier ones show stress k times
        return Decision(REFER_TO_PERSON, PERSISTENT_STRESS, confidence)
    return Decision(SUGGEST, CONFIDENT_STRESS, confidence)  # rule 7
