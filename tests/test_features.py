"""Tests for windowing and the invalid-window rules, using made-up signals (no WESAD data needed)."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import numpy as np  # arrays

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # make stress_agent importable

from stress_agent.features import make_windows, window_label  # noqa: E402  code under test


def fake_data(seconds=120, label=2, acc_noise=0.0, bvp=None, eda=None):
    """Build a tiny recording with a 75 bpm pulse. bvp and eda can be replaced to break a rule."""
    rng = np.random.default_rng(0)  # fixed seed
    t = np.arange(seconds * 64) / 64  # BVP time axis
    acc = np.tile([0.0, 0.0, 64.0], (seconds * 32, 1)) + rng.normal(0, acc_noise, (seconds * 32, 3))  # 1 g plus noise
    wrist = {"BVP": (np.sin(2 * np.pi * 1.25 * t) if bvp is None else bvp)[:, None],  # 1.25 beats per second
             "EDA": (np.linspace(1, 2, seconds * 4) if eda is None else eda)[:, None],  # slowly rising
             "TEMP": np.full((seconds * 4, 1), 33.0),  # steady
             "ACC": acc}  # movement
    return {"signal": {"wrist": wrist}, "label": np.full(seconds * 700, label)}  # same shape as WESAD


def reasons(data, length=60):
    """Return the set of rejection reasons for a recording."""
    valid, invalid = make_windows(data, 2, length)  # cut the windows
    assert valid == []  # every window must have been rejected
    return {r["reason"] for r in invalid}  # why they were rejected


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
    assert reasons(fake_data(acc_noise=40)) == {"too much movement"}  # heavy shaking


def test_flat_line_marks_invalid():
    assert reasons(fake_data(eda=np.full(120 * 4, 1.5))) == {"flat line"}  # EDA never changes


def test_missing_values_mark_invalid():
    eda = np.linspace(1, 2, 120 * 4)  # normal signal
    eda[10] = np.nan  # one missing value, inside the first window only
    valid, invalid = make_windows(fake_data(eda=eda), 2, 60)  # cut the windows
    assert [r["reason"] for r in invalid][0] == "missing values"  # the first window is rejected
    assert all(r["start_s"] != 0 for r in valid)  # and not kept


def test_few_pulse_peaks_mark_invalid():
    t = np.arange(120 * 64) / 64  # time axis
    bvp = np.sin(2 * np.pi * 1.25 * t) * (t < 10)  # a pulse for the first 10 s, then nothing
    bvp = bvp + np.random.default_rng(1).normal(0, 1e-4, len(t))  # tiny noise so the signal is not flat
    valid, invalid = make_windows(fake_data(bvp=bvp), 2, 60)  # cut the windows
    first = [r for r in invalid if r["start_s"] == 0]  # the window that holds only 10 s of pulse
    assert [r["reason"] for r in first] == ["too few pulse peaks"]  # it is rejected for a weak pulse
    assert all(r["start_s"] != 0 for r in valid)  # and is not kept
