"""Leakage checks (see docs/leakage_checks.md). Each test proves that the held-out person cannot influence training."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import numpy as np  # arrays
import pandas as pd  # tables

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # make the scripts importable

from freeze_test_list import freeze  # noqa: E402  creates the frozen list
from run_baselines import run  # noqa: E402  the leave-one-subject-out run
from stress_agent.data_loading import SUBJECT_IDS, loso_splits  # noqa: E402  the 15 people and the split rule
from stress_agent.features import WINDOW_LENGTHS  # noqa: E402  30, 60, 120
from stress_agent.models import FEATURE_COLUMNS, EdaThreshold, LogisticAlwaysAct  # noqa: E402  the baselines
from test_run_baselines import make_inputs  # noqa: E402  fake feature tables


def two_groups(seed=0):
    """Return fake training and test tables. The test table is shifted far away on purpose."""
    rng = np.random.default_rng(seed)  # fixed seed
    def table(n, shift):  # build one table
        X = pd.DataFrame(rng.normal(size=(n, len(FEATURE_COLUMNS))), columns=FEATURE_COLUMNS)  # noise features
        y = np.arange(n) % 2  # alternating labels
        X["eda_mean"] += 2 * y + shift  # stress has higher EDA
        return X, y
    return table(60, 0.0), table(30, 50.0)  # (train), (test with a huge shift)


def test_every_person_is_tested_once_and_never_in_training():
    tested = []  # held-out people seen so far
    for train_ids, test_id in loso_splits(SUBJECT_IDS):  # all 15 outer folds
        assert test_id not in train_ids  # the test person is not in training
        assert len(train_ids) == 14 and set(train_ids) | {test_id} == set(SUBJECT_IDS)  # the other 14 train
        tested.append(test_id)  # remember who was tested
    assert sorted(tested) == sorted(SUBJECT_IDS)  # each person was tested exactly once


def test_scaler_is_fitted_on_training_windows_only():
    (X_train, y_train), (X_test, _) = two_groups()  # train, and a very different test group
    model = LogisticAlwaysAct().fit(X_train, y_train)  # fit on training only
    scaler_mean = model.pipeline_.named_steps["scaler"].mean_  # what the scaler learned
    assert np.allclose(scaler_mean, X_train[FEATURE_COLUMNS].mean().to_numpy())  # equals the training mean
    model.predict_proba(X_test)  # use the model on the test windows
    assert np.allclose(model.pipeline_.named_steps["scaler"].mean_, scaler_mean)  # prediction changed nothing


def test_eda_threshold_is_learned_on_training_windows_only():
    (X_train, y_train), (X_test, _) = two_groups()  # train, and a very different test group
    model = EdaThreshold().fit(X_train, y_train)  # fit on training only
    threshold = model.threshold_  # what it learned
    assert X_train["eda_mean"].min() <= threshold <= X_train["eda_mean"].max() + 1.0  # comes from training values
    model.predict_proba(X_test)  # use it on the test windows
    assert model.threshold_ == threshold  # prediction changed nothing


def test_window_length_choice_ignores_the_held_out_person(tmp_path):
    make_inputs(tmp_path)  # fake tables
    evaluation = tmp_path / "evaluation"  # frozen list location
    freeze(tmp_path, evaluation)  # freeze the list
    _, _, before = run(tmp_path, evaluation, tmp_path / "results_a")  # first run
    rng = np.random.default_rng(5)  # fixed seed
    for n in WINDOW_LENGTHS:  # destroy S17's features at every length (the frozen keys stay the same)
        path = tmp_path / f"features_{n}s.csv"  # one table per length
        table = pd.read_csv(path)  # read it
        rows = table["subject"] == 17  # S17's windows
        table.loc[rows, FEATURE_COLUMNS] = rng.normal(0, 10, size=(int(rows.sum()), len(FEATURE_COLUMNS)))  # scramble
        table.to_csv(path, index=False)  # save it
    _, _, after = run(tmp_path, evaluation, tmp_path / "results_b")  # second run
    columns = [c for c in before.columns if c.startswith(("chosen", "inner_f1"))]  # the decision and its evidence
    same = before.set_index("subject").loc[17, columns].equals(after.set_index("subject").loc[17, columns])
    assert same  # S17's fold decided exactly the same without S17's data
    differs = not before.set_index("subject").loc[2, columns].equals(after.set_index("subject").loc[2, columns])
    assert differs  # sanity check: S2's fold does use S17 for training, so it must react
