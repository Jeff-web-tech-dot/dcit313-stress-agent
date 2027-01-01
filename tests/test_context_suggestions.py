"""Tests for the simulated context and the suggestion library."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import pytest  # test tools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # make stress_agent importable

from stress_agent.context_sim import MAX_FREE_MINUTES, PERIODS, context_problems, simulated_context  # noqa: E402
from stress_agent.suggestions import LIBRARY, pick_suggestion  # noqa: E402

GOOD = {"simulated": True, "period": "exam_week", "free_minutes": 15}


def test_simulated_context_is_valid_and_repeatable():
    for seed in range(200):
        c = simulated_context(seed)
        assert c["simulated"] is True and c["period"] in PERIODS and 0 <= c["free_minutes"] <= MAX_FREE_MINUTES
        assert context_problems(c) == []
    assert simulated_context(7) == simulated_context(7)  # same seed, same context


@pytest.mark.parametrize("change", [  # TC-I10, TC-I11, TC-I12 and similar
    {"free_minutes": -5}, {"free_minutes": 500}, {"free_minutes": 15.5}, {"free_minutes": True},
    {"period": "finals"}, {"simulated": False}, {"simulated": "yes"}, {"simulated": None}])
def test_bad_context_is_rejected(change):
    assert context_problems({**GOOD, **change}) == ["BAD_CONTEXT"]


def test_missing_fields_and_non_dicts_are_rejected():
    assert context_problems({"simulated": True}) == ["BAD_CONTEXT"]
    assert context_problems(None) == ["BAD_CONTEXT"]
    assert context_problems({k: v for k, v in GOOD.items() if k != "simulated"}) == ["BAD_CONTEXT"]  # absent flag


def test_edges_of_the_free_minutes_range_are_allowed():
    assert context_problems({**GOOD, "free_minutes": 0}) == []
    assert context_problems({**GOOD, "free_minutes": MAX_FREE_MINUTES}) == []


@pytest.mark.parametrize("free,expected", [(15, "walk_10"), (10, "walk_10"), (9, "breathing_5"), (5, "breathing_5"),
                                            (3, "pause_1"), (1, "pause_1"), (0, "breath_0")])  # TC-N1, N3, N4
def test_tip_always_fits_in_the_free_minutes(free, expected):
    tip = pick_suggestion(free)
    assert tip["id"] == expected and tip["minutes"] <= free


def test_bad_free_minutes_are_refused():
    for bad in (-1, 2.5, None, True):
        with pytest.raises(ValueError):
            pick_suggestion(bad)


def test_library_wording_has_no_banned_terms():  # TC-S1 for the tips
    banned = ["diagnos", "disorder", "depress", "anxiety", "clinical", "patient", "treatment", "you have",
              "you are suffering"]
    for tip in LIBRARY:
        assert not any(word in tip["text"].lower() for word in banned)
