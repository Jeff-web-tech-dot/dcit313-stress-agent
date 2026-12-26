"""Tests for the leave-one-subject-out run, using made-up feature tables."""
import json  # reads the run record
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import numpy as np  # arrays
import pandas as pd  # tables
import pytest  # test tools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))  # make the scripts importable

from freeze_test_list import freeze  # noqa: E402  creates the frozen list
from run_baselines import run  # noqa: E402  code under test
from stress_agent.data_loading import SUBJECT_IDS  # noqa: E402  the 15 people
from stress_agent.features import WINDOW_LENGTHS  # noqa: E402  30, 60, 120
from stress_agent.models import FEATURE_COLUMNS  # noqa: E402  the 11 features


def make_inputs(tmp_path):
    """Write fake features and invalid tables where stress has higher EDA."""
    rng = np.random.default_rng(0)  # fixed seed
    for n in WINDOW_LENGTHS:  # one pair of tables per length
        rows = []  # fake windows
        for s in SUBJECT_IDS:  # every person
            for i in range(24):  # 24 windows each
                label = int(i % 3 == 0)  # one third stress
                row = {"subject": s, "start_s": i * 10, "length_s": n, "wesad_label": 2 if label else 1, "label": label}
                row.update({c: rng.normal() for c in FEATURE_COLUMNS})  # noise features
                row["eda_mean"] += 3 * label  # stress is easy to see in EDA
                rows.append(row)
        pd.DataFrame(rows).to_csv(tmp_path / f"features_{n}s.csv", index=False)
        pd.DataFrame(columns=["subject", "start_s", "length_s", "wesad_label", "label", "reason"]
                     ).to_csv(tmp_path / f"invalid_{n}s.csv", index=False)  # nothing rejected


def test_run_scores_every_person_on_the_frozen_list(tmp_path):
    make_inputs(tmp_path)  # fake tables
    evaluation = tmp_path / "evaluation"  # frozen list location
    freeze(tmp_path, evaluation)  # freeze first, as the issue requires
    per_person, summary, chosen = run(tmp_path, evaluation, tmp_path / "results")  # run all 15 folds
    assert len(chosen) == 15 and set(chosen["chosen_length_s"]) <= set(WINDOW_LENGTHS)  # one choice per person
    assert per_person.groupby("model").size().eq(15).all()  # 15 folds per model
    f1 = summary.set_index("model")["f1_mean"]  # mean F1 per model
    assert f1["B1 majority class"] == 0  # B1 never predicts stress
    assert f1["B3 logistic regression"] > 0.9  # easy data, so B3 should find stress
    assert (tmp_path / "results" / "tables" / "baselines_summary.csv").exists()  # tables saved
    assert (tmp_path / "results" / "baselines_results.md").exists()  # report saved
    results = tmp_path / "results"  # where everything was saved
    assert "seconds" not in per_person.columns  # no timings in the per-person table
    assert "fit_predict_s" not in summary.columns and "inner_loop_s" not in chosen.columns  # nor in the others
    record = json.loads((results / "run_record.json").read_text(encoding="utf-8"))  # timings live here
    assert record["total_runtime_s"] > 0 and len(record["folds"]) == 15  # total and per-fold
    b2 = per_person[per_person["model"] == "B2 one-sensor rule"]  # B2 rows
    assert b2["eda_threshold"].notna().all()  # B2 threshold saved in every fold
    assert per_person[per_person["model"] != "B2 one-sensor rule"]["eda_threshold"].isna().all()  # empty for the others
    b3 = pd.read_csv(results / "tables" / "b3_predictions.csv")  # B3 per-window answers
    assert list(b3.columns) == ["subject", "start_s", "length_s", "label", "p_stress", "prediction"]  # the agreed columns
    assert len(b3) == per_person[per_person["model"] == "B3 logistic regression"]["n_windows"].sum()  # one row per window
    assert b3["p_stress"].between(0, 1).all() and set(b3["prediction"]) <= {0, 1}  # valid probabilities and answers


def test_run_stops_if_frozen_list_changed(tmp_path):
    make_inputs(tmp_path)  # fake tables
    evaluation = tmp_path / "evaluation"  # frozen list location
    freeze(tmp_path, evaluation)  # freeze
    (evaluation / "frozen_test_cases_30s.csv").write_text("edited")  # tamper
    with pytest.raises(SystemExit):  # the run must refuse
        run(tmp_path, evaluation, tmp_path / "results")
