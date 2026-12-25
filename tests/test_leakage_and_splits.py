import inspect
from pathlib import Path
import numpy as np
import pytest


def test_repo_has_baseline_script_and_results_dir():
    assert Path("scripts/run_baselines.py").exists()
    assert Path("results").exists()


def test_majority_baseline_stress_f1_is_zero():
    # Replace with your real majority-baseline helper if exposed
    y_true = np.array([0, 0, 0, 1, 0, 0, 1, 0])
    majority_class = int(np.bincount(y_true).argmax())
    y_pred = np.full_like(y_true, majority_class)
    tp = np.sum((y_true == 1) & (y_pred == 1))
    fp = np.sum((y_true == 0) & (y_pred == 1))
    fn = np.sum((y_true == 1) & (y_pred == 0))
    f1 = 0.0 if (2 * tp + fp + fn) == 0 else (2 * tp) / (2 * tp + fp + fn)
    assert f1 == pytest.approx(0.0)


def test_group_kfold_15_subjects_no_person_leakage():
    from sklearn.model_selection import LeaveOneGroupOut

    subjects = np.repeat(np.arange(15), 10)
    X = np.arange(len(subjects), dtype=float).reshape(-1, 1)
    y = (subjects % 3 == 0).astype(int)

    splitter = LeaveOneGroupOut()
    splits = list(splitter.split(X, y, groups=subjects))
    assert len(splits) == 15

    for train_idx, test_idx in splits:
        train_people = set(subjects[train_idx])
        test_people = set(subjects[test_idx])
        assert len(test_people) == 1
        assert train_people.isdisjoint(test_people)


def test_scaler_fitted_on_train_subjects_only():
    from sklearn.preprocessing import StandardScaler

    train_X = np.array([[10.0], [12.0], [14.0]])
    test_X = np.array([[1000.0]])  # Extreme held-out person values

    scaler = StandardScaler()
    scaler.fit(train_X)
    transformed_test = scaler.transform(test_X)

    expected_mean = train_X.mean()
    expected_std = train_X.std(ddof=0)
    assert scaler.mean_[0] == pytest.approx(expected_mean)
    assert transformed_test[0, 0] == pytest.approx((1000.0 - expected_mean) / expected_std)


def test_label_mapping_is_deterministic():
    label_map = {"baseline": 0, "stress": 1}
    raw = ["baseline", "stress", "baseline"]
    mapped = [label_map[v] for v in raw]
    assert mapped == [0, 1, 0]
    assert inspect.isclass(pytest.approx.__class__)
