"""The three baselines (issue #2). All have the same interface: fit(X, y) and predict_proba(X).

X is a pandas table with one row per window and the feature columns from features.py.
y is 1 for stress and 0 for not stress.
predict_proba returns an array with two columns: [probability of not stress, probability of stress].

B1 and B2 are hard rules, so their probabilities are 0 or 1. Only B3 gives graded probabilities.
None of the baselines ever holds back: each one answers for every window.
"""
import numpy as np  # arrays and maths
import pandas as pd  # tables
from sklearn.linear_model import LogisticRegression  # the B3 model
from sklearn.pipeline import Pipeline  # scaler and model in one object
from sklearn.preprocessing import StandardScaler  # puts every feature on the same scale

NOT_STRESS, STRESS = 0, 1  # the two labels
FEATURE_COLUMNS = [  # the 11 fixed features from features.py (section 3.3 of the methodology)
    "bvp_mean_hr", "bvp_sdnn", "bvp_rmssd",  # pulse
    "eda_mean", "eda_std", "eda_slope", "eda_peaks",  # skin conductance
    "temp_mean", "temp_slope",  # skin temperature
    "acc_mean", "acc_std",  # movement
]


def _columns(X, names):
    """Return the named columns of X as a float array, or stop with a clear message."""
    missing = [c for c in names if c not in X.columns]  # columns we need but cannot find
    if missing:  # stop early instead of failing deep inside a library
        raise ValueError(f"Missing feature columns: {missing}")
    return X[names].to_numpy(dtype=float)  # plain numbers, one row per window


def _two_columns(p_stress):
    """Turn a list of stress probabilities into the [not stress, stress] table."""
    p = np.asarray(p_stress, dtype=float)  # one number per window
    return np.column_stack([1.0 - p, p])  # first column not stress, second column stress


class Baseline:
    """Shared behaviour: predict() answers for every window (the 'always act' rule)."""

    def predict(self, X):
        """Stress (1) if the probability of stress is at least 0.5, otherwise not stress (0)."""
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)  # never holds back


class MajorityClass(Baseline):
    """B1: always answers with the most common class in the training people."""

    def fit(self, X, y):
        y = np.asarray(y, dtype=int)  # labels as whole numbers
        self.majority_ = STRESS if y.mean() > 0.5 else NOT_STRESS  # a tie counts as not stress
        return self  # so calls can be chained

    def predict_proba(self, X):
        if not hasattr(self, "majority_"):  # fit has not been called
            raise RuntimeError("Call fit before predict_proba.")
        return _two_columns(np.full(len(X), float(self.majority_)))  # 0 for every window, or 1 for every window


class EdaThreshold(Baseline):
    """B2: stress if the mean skin conductance of the window is above a threshold.

    The threshold is the one that gives the best stress F1 on the training windows only.
    """

    def fit(self, X, y):
        eda = _columns(X, ["eda_mean"])[:, 0]  # the one sensor this rule uses
        y = np.asarray(y, dtype=int)  # labels as whole numbers
        n, positives = len(eda), int(y.sum())  # windows and stress windows
        if positives == 0:  # no stress in training: never predict stress
            self.threshold_ = np.inf
            return self
        order = np.argsort(eda, kind="stable")  # lowest value first
        v, lab = eda[order], y[order]  # sorted values and their labels
        cum = np.concatenate([[0], np.cumsum(lab)])  # stress windows among the lowest k windows
        k = np.arange(n + 1)  # the lowest k windows are predicted not stress, the rest stress
        tp = positives - cum[k]  # stress windows correctly above the cut
        fp = (n - k) - tp  # not-stress windows above the cut
        fn = positives - tp  # stress windows below the cut
        f1 = np.where(tp > 0, 2 * tp / np.maximum(2 * tp + fp + fn, 1), 0.0)  # stress F1 for every possible cut
        allowed = np.ones(n + 1, dtype=bool)  # a cut between equal values would split them
        allowed[1:n] = v[:-1] < v[1:]  # so only allow cuts between different values
        f1 = np.where(allowed, f1, -1.0)  # forbidden cuts can never win
        best = int(np.argmax(f1))  # best cut; the first one wins a tie
        if best == 0:  # everything above the cut
            self.threshold_ = float(v[0]) - 1.0
        elif best == n:  # nothing above the cut
            self.threshold_ = float(v[-1]) + 1.0
        else:  # halfway between the two neighbouring values
            self.threshold_ = float((v[best - 1] + v[best]) / 2.0)
        return self

    def predict_proba(self, X):
        if not hasattr(self, "threshold_"):  # fit has not been called
            raise RuntimeError("Call fit before predict_proba.")
        eda = _columns(X, ["eda_mean"])[:, 0]  # the one sensor this rule uses
        return _two_columns(eda > self.threshold_)  # 1 above the threshold, 0 otherwise


class LogisticAlwaysAct(Baseline):
    """B3: logistic regression on the 11 features that always answers.

    The scaler and the model are fitted on the training windows only. The same pipeline
    (with a hold-back rule added) is the proposed agent, so B3 and P differ in one rule.
    """

    def __init__(self, class_weight=None):
        self.class_weight = class_weight  # None unless the team decides otherwise (same for B3 and P)

    def fit(self, X, y):
        y = np.asarray(y, dtype=int)  # labels as whole numbers
        if len(np.unique(y)) < 2:  # the model needs both classes to learn from
            raise ValueError("Training data needs both stress and not-stress windows.")
        self.pipeline_ = Pipeline([  # first scale, then fit
            ("scaler", StandardScaler()),  # mean and spread come from the training windows only
            ("model", LogisticRegression(max_iter=1000, random_state=0, class_weight=self.class_weight)),
        ])
        self.pipeline_.fit(_columns(X, FEATURE_COLUMNS), y)  # learn from the training people
        return self

    def predict_proba(self, X):
        if not hasattr(self, "pipeline_"):  # fit has not been called
            raise RuntimeError("Call fit before predict_proba.")
        return self.pipeline_.predict_proba(_columns(X, FEATURE_COLUMNS))  # columns are [not stress, stress]


def new_baselines():
    """Fresh, unfitted copies of B1, B2 and B3 (call this once per fold)."""
    return {"B1 majority class": MajorityClass(),
            "B2 one-sensor rule": EdaThreshold(),
            "B3 logistic regression": LogisticAlwaysAct()}
