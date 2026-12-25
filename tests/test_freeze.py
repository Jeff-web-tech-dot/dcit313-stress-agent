"""Tests for the frozen test list, using made-up tables."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import pandas as pd  # tables
import pytest  # test tools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # make the script importable

from freeze_test_list import check, freeze  # noqa: E402  code under test


def test_freeze_is_stable_and_detects_changes(tmp_path):
    for n in (30, 60, 120):  # build small fake inputs
        row = {"subject": 2, "start_s": 0, "length_s": n, "label": 1}  # one window
        pd.DataFrame([{**row, "eda_mean": 1.0}]).to_csv(tmp_path / f"features_{n}s.csv", index=False)
        pd.DataFrame([{**row, "reason": "flat line"}]).to_csv(tmp_path / f"invalid_{n}s.csv", index=False)
    out = tmp_path / "evaluation"  # temporary output folder
    freeze(tmp_path, out)  # create the lists
    saved = pd.read_csv(out / "frozen_test_cases.csv")  # read them back
    assert list(saved.columns) == ["subject", "start_s", "length_s", "label"]  # no features leaked in
    assert len(saved) == 3  # one window per length
    assert check(out)  # untouched files pass
    with pytest.raises(SystemExit):  # a second freeze must be refused
        freeze(tmp_path, out)
    (out / "frozen_test_cases.csv").write_text("edited")  # tamper with a file
    assert not check(out)  # the change is detected
