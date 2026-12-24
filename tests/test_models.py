"""Tests for the baselines, using small made-up tables (no WESAD data needed)."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import numpy as np  # arrays
import pandas as pd  # tables
import pytest  # test tools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # make stress_agent importable

from stress_agent.models import (EdaThreshold, FEATURE_COLUMNS, LogisticAlwaysAct,  # noqa: E402  code under test
                                 MajorityClass, new_baselines)


def fake_table(n=200, stress_share=0.25, seed=0, shift=0.0):
    """Made-up windows: stress windows have higher skin conductance and heart rate."""
    rng = np.random.default_rng(seed)  # fixed seed
    y = (rng.random(n) < stress_share).astype(int)  # 1 = stress
    X = pd.DataFrame({c: rng.normal(0, 1, n) for c in FEATURE_COLUMNS})  # noise in every feature
    X["eda_mean"] = 2.0 + 1.5 * y + rng.normal(0, 0.3, n) + shift  # clearly higher under stress
    X["bvp_mean_hr"] = 70 + 15 * y + rng.normal(0, 3, n)  # faster pulse under stress
    return X, y


MODELS = [MajorityClass, EdaThreshold, LogisticAlwaysAct]  # B1, B2, B3


@pytest.mark.parametrize("model_class", MODELS)
def test_same_interface_and_valid_probabilities(model_class):
    X, y = fake_table()
    model = model_class()
    assert model.fit(X, y) is model  # fit returns the model itself
    proba = model.predict_proba(X)
    assert proba.shape == (len(X), 2)  # one row per window, two columns
    assert np.isfinite(proba).all() and ((proba >= 0) & (proba <= 1)).all()  # real probabilities
    assert np.allclose(proba.sum(axis=1), 1.0)  # each row adds up to 1
    assert set(model.predict(X)) <= {0, 1}  # always answers with a class


@pytest.mark.parametrize("model_class", MODELS)
def test_predict_before_fit_fails(model_class):
    X, _ = fake_table(10)
    with pytest.raises(RuntimeError):
        model_class().predict_proba(X)  # no silent guesses before training


def test_b1_always_not_stress_when_stress_is_the_minority():
    X, y = fake_table(stress_share=0.2)
    model = MajorityClass().fit(X, y)
    assert (model.predict_proba(X)[:, 1] == 0).all()  # probability of stress is 0 for every window
    assert (model.predict(X) == 0).all()  # so it never predicts stress
    assert model.majority_ == 0


def test_b2_threshold_comes_from_training_only():
    X_train, y_train = fake_table(seed=1)
    X_test, _ = fake_table(seed=2, shift=5.0)  # the test table has very different values
    model = EdaThreshold().fit(X_train, y_train)
    threshold = model.threshold_  # learned from the training table
    model.predict_proba(X_test)  # using the test table must not change it
    assert model.threshold_ == threshold
    assert EdaThreshold().fit(X_train, y_train).threshold_ == threshold  # and it is repeatable
    assert 2.0 < threshold < 3.5  # between the two groups (stress is about 3.5, calm about 2.0)


def test_b2_separates_clear_data_and_gives_hard_probabilities():
    X, y = fake_table(seed=3)
    model = EdaThreshold().fit(X, y)
    p = model.predict_proba(X)[:, 1]
    assert set(np.unique(p)) <= {0.0, 1.0}  # a rule, so 0 or 1
    assert (model.predict(X) == y).mean() > 0.95  # the two groups are far apart
    assert (p[X["eda_mean"] > model.threshold_] == 1).all()  # above the threshold means stress


def test_b2_never_predicts_stress_if_training_has_none():
    X, _ = fake_table(seed=4)
    model = EdaThreshold().fit(X, np.zeros(len(X), dtype=int))
    assert (model.predict(X) == 0).all()


def test_b2_needs_the_eda_column():
    X, y = fake_table()
    with pytest.raises(ValueError):
        EdaThreshold().fit(X.drop(columns=["eda_mean"]), y)  # clear message, not a crash deep inside


def test_b3_gives_graded_probabilities_that_follow_the_labels():
    X, y = fake_table(seed=5)
    p = LogisticAlwaysAct().fit(X, y).predict_proba(X)[:, 1]
    assert len(np.unique(p.round(3))) > 10  # many different values, not just 0 and 1
    assert p[y == 1].mean() > 0.8 > 0.2 > p[y == 0].mean()  # high for stress, low for calm


def test_b3_scaler_is_fitted_on_training_data_only():
    X_train, y_train = fake_table(seed=6)
    X_test, _ = fake_table(seed=7, shift=10.0)  # test data with a very different mean
    model = LogisticAlwaysAct().fit(X_train, y_train)
    scaler = model.pipeline_.named_steps["scaler"]
    assert np.allclose(scaler.mean_, X_train[FEATURE_COLUMNS].mean().to_numpy())  # the training mean, nothing else
    mean_before = scaler.mean_.copy()
    model.predict_proba(X_test)  # predicting must not refit anything
    assert np.array_equal(scaler.mean_, mean_before)


def test_b3_is_repeatable_and_always_acts():
    X, y = fake_table(seed=8)
    first = LogisticAlwaysAct().fit(X, y).predict_proba(X)
    second = LogisticAlwaysAct().fit(X, y).predict_proba(X)
    assert np.array_equal(first, second)  # same data, same answer
    assert len(LogisticAlwaysAct().fit(X, y).predict(X)) == len(X)  # an answer for every window


def test_b3_needs_both_classes():
    X, _ = fake_table(seed=9)
    with pytest.raises(ValueError):
        LogisticAlwaysAct().fit(X, np.zeros(len(X), dtype=int))


def test_new_baselines_gives_fresh_models():
    first, second = new_baselines(), new_baselines()
    assert list(first) == ["B1 majority class", "B2 one-sensor rule", "B3 logistic regression"]
    assert first["B1 majority class"] is not second["B1 majority class"]  # a new set for every fold


def test_feature_names_match_features_py():
    source = (Path(__file__).resolve().parents[1] / "src" / "stress_agent" / "features.py").read_text(encoding="utf-8")
    for name in FEATURE_COLUMNS:  # every name must be a column that features.py produces
        assert f'"{name}"' in source, f"{name} is not produced by features.py"
