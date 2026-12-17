"""Tests for windowing, using made-up signals (no WESAD data needed)."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import numpy as np  # arrays

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # make stress_agent importable

from stress_agent.features import make_windows, window_label  # noqa: E402  code under test


def fake_data(seconds=120, label=2, acc_noise=0.0):
    """Build a tiny recording with a 75 bpm pulse."""
    rng = np.random.default_rng(0)  # fixed seed
    t = np.arange(seconds * 64) / 64  # BVP time axis
    acc = np.tile([0.0, 0.0, 64.0], (seconds * 32, 1)) + rng.normal(0, acc_noise, (seconds * 32, 3))  # 1 g plus noise
    wrist = {"BVP": np.sin(2 * np.pi * 1.25 * t)[:, None],  # 1.25 beats per second
             "EDA": np.linspace(1, 2, seconds * 4)[:, None],  # slowly rising
             "TEMP": np.full((seconds * 4, 1), 33.0),  # steady
             "ACC": acc}  # movement
    return {"signal": {"wrist": wrist}, "label": np.full(seconds * 700, label)}  # same shape as WESAD


def test_label_needs_90_percent():
    assert window_label(np.array([2] * 9 + [1])) == 2  # exactly 90% is kept
    assert window_label(np.array([2] * 8 + [1] * 2)) is None  # 80% is mixed
    assert window_label(np.array([0] * 10)) is None  # label 0 is dropped


def test_overlap_and_features():
    valid, invalid = make_windows(fake_data(), 2, 60)  # 120 s, 60 s windows
    assert [r["start_s"] for r in valid] == [0, 30, 60]  # 50% overlap
    assert invalid == []  # nothing rejected
    assert abs(valid[0]["bvp_mean_hr"] - 75) < 2  # pulse rate recovered
    assert valid[0]["label"] == 1  # WESAD 2 becomes stress


def test_movement_marks_invalid():
    valid, invalid = make_windows(fake_data(acc_noise=40), 2, 60)  # heavy shaking
    assert valid == []  # nothing usable
    assert {r["reason"] for r in invalid} == {"too much movement"}  # right reason
