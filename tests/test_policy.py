"""Tests for the decision rule and the repeated-stress memory (test IDs from the software document)."""
import itertools  # all combinations for the exhaustive test
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import pytest  # test tools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # make stress_agent importable

from stress_agent.policy import (ALWAYS_ACT_TAU, CONFIDENT_NOT_STRESS, CONFIDENT_STRESS, HOLD_BACK,  # noqa: E402
                                 LOW_CONFIDENCE, MODEL_FAILURE, NO_ACTION, PERSISTENT_STRESS, REFER_TO_PERSON,
                                 REJECT_INPUT, SUGGEST, USER_REQUEST, decide)
from stress_agent.session import Session  # noqa: E402


def test_u1_unsure_holds_back():  # TC-U1
    d = decide(0.55, tau=0.80)
    assert (d.action, d.reason) == (HOLD_BACK, LOW_CONFIDENCE)


def test_u2_coin_flip_holds_back():  # TC-U2
    assert decide(0.50, tau=0.80).action == HOLD_BACK


def test_u3_u4_boundary_at_tau():  # TC-U3 and TC-U4
    assert decide(0.80, tau=0.80).action == SUGGEST  # exactly tau acts
    assert decide(0.20, tau=0.80).action == NO_ACTION  # same confidence on the not-stress side
    assert decide(0.799, tau=0.80).action == HOLD_BACK  # just below tau holds back
    assert decide(0.201, tau=0.80).action == HOLD_BACK


@pytest.mark.parametrize("bad", [float("nan"), None, -0.1, 1.5, "0.9", True])
def test_u5_invalid_probability_is_a_model_failure(bad):  # TC-U5
    d = decide(bad, tau=0.70)
    assert (d.action, d.reason) == (HOLD_BACK, MODEL_FAILURE)  # never a suggestion


def test_n2_confident_not_stress():  # TC-N2
    d = decide(0.04, tau=0.70)
    assert (d.action, d.reason) == (NO_ACTION, CONFIDENT_STRESS.replace("STRESS", "NOT_STRESS"))
    assert d.reason == CONFIDENT_NOT_STRESS


def test_h1_confident_stress_suggests():  # TC-H1
    d = decide(0.97, tau=0.70)
    assert (d.action, d.reason) == (SUGGEST, CONFIDENT_STRESS)
    assert d.confidence == pytest.approx(0.97)


def test_r1_r2_persistence_boundary():  # TC-R1 and TC-R2
    assert decide(0.95, tau=0.7, prior_confident_stress=1).action == SUGGEST  # this is the 2nd, k - 1
    d = decide(0.95, tau=0.7, prior_confident_stress=2)  # this is the 3rd
    assert (d.action, d.reason) == (REFER_TO_PERSON, PERSISTENT_STRESS)


def test_r6_help_request_overrides_the_model():  # TC-R6
    d = decide(0.01, tau=0.70, help_requested=True)  # the model says "not stress" at 0.99
    assert (d.action, d.reason) == (REFER_TO_PERSON, USER_REQUEST)


def test_r7_help_request_is_not_turned_away_by_bad_data():  # TC-R7
    d = decide(None, tau=0.70, reject_reasons=["MISSING_FIELD"], help_requested=True)
    assert (d.action, d.reason) == (REFER_TO_PERSON, USER_REQUEST)


def test_invalid_input_is_rejected_even_when_the_model_is_confident():
    d = decide(0.99, tau=0.70, reject_reasons=["POOR_QUALITY", "BAD_CONTEXT"])
    assert d.action == REJECT_INPUT and d.reason == "BAD_CONTEXT,POOR_QUALITY"  # sorted, no duplicates


def test_tau_has_no_default_and_bad_values_are_refused():
    with pytest.raises(TypeError):
        decide(0.9)  # no hidden default
    for bad in (0.4, 1.1, None, "0.7"):
        with pytest.raises(ValueError):
            decide(0.9, tau=bad)


def test_always_act_tau_never_holds_back():  # the baseline B3 setting
    for i in range(101):
        assert decide(i / 100, tau=ALWAYS_ACT_TAU).action != HOLD_BACK


def test_u7_raising_tau_never_makes_the_agent_act_more():  # TC-U7
    predictions = [i / 20 for i in range(21)]  # 0.00, 0.05 ... 1.00
    acted_before = None
    for tau in [0.5 + i * 0.05 for i in range(11)]:  # 0.50 ... 1.00
        acted = sum(decide(p, tau=min(tau, 1.0)).action != HOLD_BACK for p in predictions)
        if acted_before is not None:
            assert acted <= acted_before  # the acted set only shrinks
        acted_before = acted


def test_s3_a_suggestion_appears_only_in_the_one_allowed_situation():  # TC-S3
    for help_asked, rejected, valid_p, confident, stress, prior in itertools.product(
            [False, True], [False, True], [False, True], [False, True], [False, True], [0, 1, 2]):
        p = {(True, True): 0.95, (True, False): 0.05, (False, True): 0.60, (False, False): 0.40}[(confident, stress)]
        d = decide(p if valid_p else float("nan"), tau=0.80,
                   reject_reasons=["BAD_TYPE"] if rejected else (), help_requested=help_asked,
                   prior_confident_stress=prior)
        allowed = (not help_asked and not rejected and valid_p and confident and stress and prior + 1 < 3)
        assert (d.action == SUGGEST) == allowed


def confident_stress_decision():
    return decide(0.95, tau=0.7)


def test_session_counts_only_confident_stress_windows_u8_r3_r4_r5():  # TC-U8, TC-R3, TC-R4, TC-R5
    s = Session(n=5)
    for _ in range(3):  # three uncertain windows in a row
        s.record(decide(0.55, tau=0.8))
    assert s.prior_confident_stress == 0  # none counted
    s = Session(n=5)
    s.record(confident_stress_decision())  # confident stress
    s.record(decide(0.55, tau=0.8))  # unsure
    s.record(decide(None, tau=0.8, reject_reasons=["BAD_TYPE"]))  # rejected
    s.record(confident_stress_decision())  # confident stress
    assert s.prior_confident_stress == 2  # only the two confident-stress windows count
    assert decide(0.95, tau=0.7, prior_confident_stress=s.prior_confident_stress).action == REFER_TO_PERSON  # the 3rd in the last 5
    s = Session(n=5)
    s.record(confident_stress_decision())
    s.record(confident_stress_decision())
    s.record(decide(0.02, tau=0.8))  # a calm window in between does not reset the count (TC-R4)
    assert s.prior_confident_stress == 2


def test_session_forgets_windows_older_than_n():
    s = Session(n=5)
    s.record(confident_stress_decision())
    s.record(confident_stress_decision())
    for _ in range(4):
        s.record(decide(0.02, tau=0.8))  # four calm windows push both stress windows out
    assert s.prior_confident_stress == 0


def test_a_run_of_stress_reaches_a_referral_on_the_third_window():
    s = Session(n=5)
    actions = []
    for _ in range(4):
        d = decide(0.95, tau=0.7, prior_confident_stress=s.prior_confident_stress)
        s.record(d)
        actions.append(d.action)
    assert actions == [SUGGEST, SUGGEST, REFER_TO_PERSON, REFER_TO_PERSON]  # stays referred while stress continues
