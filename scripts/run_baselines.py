"""Leave-one-subject-out run of B1, B2 and B3 on the frozen test list (issue #17).

Every number in the report comes from this script. Results are saved in results/.
Timings go to results/run_record.json only, because they differ from machine to machine.
"""
import json  # writes the run record
import platform  # reports the Python version and the system
import sys  # lets us extend the import path and stop with a message
import time  # measures runtime
from pathlib import Path  # file paths

import numpy as np  # maths
import pandas as pd  # tables
import sklearn  # only for its version number

ROOT = Path(__file__).resolve().parents[1]  # the repository folder
sys.path.insert(0, str(ROOT / "src"))  # make stress_agent importable
sys.path.insert(0, str(ROOT / "scripts"))  # make freeze_test_list importable

from stress_agent.data_loading import SUBJECT_IDS, loso_splits  # noqa: E402  the 15 people and the split rule
from stress_agent.features import WINDOW_LENGTHS  # noqa: E402  30, 60, 120
from stress_agent.models import FEATURE_COLUMNS, LogisticAlwaysAct, new_baselines  # noqa: E402  the baselines
from freeze_test_list import check  # noqa: E402  verifies the frozen list is unchanged

KEY = ["subject", "start_s", "length_s", "label"]  # columns that identify a test case in the frozen list
B3 = "B3 logistic regression"  # the baseline whose per-window answers are saved
B2 = "B2 one-sensor rule"  # the baseline that learns an EDA threshold


def scores(y_true, y_pred):
    """Confusion counts, stress F1 and error rate. Stress is the positive class."""
    tp = int(((y_true == 1) & (y_pred == 1)).sum())  # stress predicted as stress
    fp = int(((y_true == 0) & (y_pred == 1)).sum())  # not stress predicted as stress
    fn = int(((y_true == 1) & (y_pred == 0)).sum())  # stress predicted as not stress
    tn = int(((y_true == 0) & (y_pred == 0)).sum())  # not stress predicted as not stress
    n = tp + fp + fn + tn  # number of test windows
    denominator = 2 * tp + fp + fn  # F1 = 2tp / (2tp + fp + fn)
    return {"n_windows": n, "tn": tn, "fp": fp, "fn": fn, "tp": tp,  # counts
            "f1_stress": 2 * tp / denominator if denominator else 0.0,  # 0 when nothing is predicted or present
            "error_rate": (fp + fn) / n}  # share of wrong answers (every window is answered)


def choose_window_length(tables, train_ids):
    """Pick the window length with the best mean stress F1 of B3 in an inner loop over the training people."""
    mean_f1 = {}  # window length -> mean F1
    for n, table in tables.items():  # 30, 60, 120
        data = table[table["subject"].isin(train_ids)]  # training people only
        f1s = []  # one F1 per inner held-out person
        for inner_train, held in loso_splits(train_ids):  # inner leave-one-subject-out
            fit = data[data["subject"].isin(inner_train)]  # inner training windows
            test = data[data["subject"] == held]  # inner held-out windows
            model = LogisticAlwaysAct().fit(fit[FEATURE_COLUMNS], fit["label"])  # fit on inner training only
            f1s.append(scores(test["label"].to_numpy(), model.predict(test[FEATURE_COLUMNS]))["f1_stress"])  # score
        mean_f1[n] = float(np.mean(f1s))  # average over the inner people
    best = max(sorted(mean_f1), key=lambda n: (mean_f1[n], -n))  # highest F1; a tie goes to the shorter window
    return best, mean_f1  # the choice and the evidence


def markdown_table(df):
    """Turn a table into Markdown text."""
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]  # header and underline
    for row in df.itertuples(index=False):  # one line per row
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def run(processed_dir, evaluation_dir, results_dir):
    """Run all 15 folds and save the tables."""
    if not check(evaluation_dir):  # the list must be exactly as frozen
        sys.exit("The frozen test list has changed. Stop and tell the team.")
    run_began = time.perf_counter()  # start the total clock
    tables = {n: pd.read_csv(processed_dir / f"features_{n}s.csv") for n in WINDOW_LENGTHS}  # features per length
    frozen = {n: pd.read_csv(evaluation_dir / f"frozen_test_cases_{n}s.csv") for n in WINDOW_LENGTHS}  # frozen lists
    rows, chosen, b3_windows, fold_times = [], [], [], []  # results collected during the folds
    for train_ids, test_id in loso_splits(SUBJECT_IDS):  # 15 outer folds
        began = time.perf_counter()  # start timing the inner loop
        n, mean_f1 = choose_window_length(tables, train_ids)  # decided by the 14 training people only
        fold_time = {"subject": test_id, "inner_loop_s": round(time.perf_counter() - began, 2), "fit_predict_s": {}}  # timings
        chosen.append({"subject": test_id, "chosen_length_s": n,  # remember the choice
                       **{f"inner_f1_{m}s": round(v, 4) for m, v in mean_f1.items()}})  # and the evidence
        table = tables[n]  # features at the chosen length
        train = table[table["subject"].isin(train_ids)]  # the 14 training people
        listed = frozen[n][frozen[n]["subject"] == test_id]  # frozen test cases for the held-out person
        test = table[table["subject"] == test_id].merge(listed, on=KEY)  # features of exactly those cases
        if len(test) != len(listed):  # a frozen case has no matching window
            sys.exit(f"S{test_id}: test windows do not match the frozen list.")
        for name, model in new_baselines().items():  # B1, B2, B3 on the same windows
            began = time.perf_counter()  # start timing this model
            model.fit(train[FEATURE_COLUMNS], train["label"])  # learn from training people only
            pred = model.predict(test[FEATURE_COLUMNS])  # answer for every test window
            fold_time["fit_predict_s"][name] = round(time.perf_counter() - began, 3)  # fit and predict time
            threshold = float(model.threshold_) if name == B2 else np.nan  # the EDA cut learned in this fold
            rows.append({"model": name, "subject": test_id, "chosen_length_s": n,  # who and which length
                         "eda_threshold": threshold,  # empty for B1 and B3
                         **scores(test["label"].to_numpy(), pred)})  # results
            if name == B3:  # save B3's answer for every window, for the failure analysis
                p_stress = model.predict_proba(test[FEATURE_COLUMNS])[:, 1]  # probability of stress
                b3_windows.append(test[KEY].assign(p_stress=np.round(p_stress, 6), prediction=pred))  # one row per window
        fold_times.append(fold_time)  # keep this fold's timings
        print(f"S{test_id}: window length {n} s, {len(test)} test windows", flush=True)  # progress

    per_person = pd.DataFrame(rows)  # one row per model and person
    summary = []  # one row per model
    for name, g in per_person.groupby("model", sort=False):  # B1, B2, B3
        summary.append({"model": name,
                        "f1_mean": g["f1_stress"].mean(), "f1_sd": g["f1_stress"].std(ddof=1),  # mean and SD over people
                        "error_mean": g["error_rate"].mean(), "error_sd": g["error_rate"].std(ddof=1),
                        "test_windows": int(g["n_windows"].sum()),  # total number of test cases
                        "tn": int(g["tn"].sum()), "fp": int(g["fp"].sum()),  # pooled confusion matrix
                        "fn": int(g["fn"].sum()), "tp": int(g["tp"].sum())})
    summary = pd.DataFrame(summary).round(4)  # tidy numbers
    chosen = pd.DataFrame(chosen)  # window length per held-out person
    tables_dir = results_dir / "tables"  # where the CSVs go
    tables_dir.mkdir(parents=True, exist_ok=True)  # create results/tables/
    per_person.round(4).to_csv(tables_dir / "baselines_per_person.csv", index=False)  # per-person table
    summary.to_csv(tables_dir / "baselines_summary.csv", index=False)  # mean and SD table
    chosen.to_csv(tables_dir / "baselines_window_length.csv", index=False)  # window choices
    pd.concat(b3_windows).to_csv(tables_dir / "b3_predictions.csv", index=False)  # B3 answer for every test window
    shown = summary.assign(  # a readable version for the report
        **{"Stress F1": summary["f1_mean"].map("{:.3f}".format) + " ± " + summary["f1_sd"].map("{:.3f}".format),
           "Error rate": summary["error_mean"].map("{:.3f}".format) + " ± " + summary["error_sd"].map("{:.3f}".format),
           "Pooled TN / FP / FN / TP": summary[["tn", "fp", "fn", "tp"]].astype(str).agg(" / ".join, axis=1)}
    )[["model", "Stress F1", "Error rate", "test_windows", "Pooled TN / FP / FN / TP"]]
    people = per_person.round(4).copy()  # the per-person table for the report
    people["eda_threshold"] = people["eda_threshold"].map(lambda v: "" if pd.isna(v) else v)  # blank for B1 and B3
    scored = int(summary["test_windows"].iloc[0])  # windows scored per model
    frozen_total = sum(len(f) for f in frozen.values())  # windows in the frozen list
    counts = chosen["chosen_length_s"].value_counts().sort_index()  # how often each length was chosen
    used = ", ".join(f"{n} s for {c} people" for n, c in counts.items())  # for example "60 s for 6 people, 120 s for 9 people"
    text = ["# Baseline results (leave-one-subject-out, 15 folds)", "",
            "Stress is the positive class. Every model answers for every window, so the error rate is also the "
            "wrong-confident rate. Mean ± sample SD over the 15 held-out people. Window length is chosen inside "
            "each fold from the 14 training people only (best mean B3 stress F1, ties go to the shorter window) "
            "and used for all three models.", "",
            f"Each person is scored at one window length ({used}), so {scored} of the {frozen_total} frozen windows "
            "are scored and the pooled confusion matrices mix window lengths. B2's learned EDA threshold is in the "
            "`eda_threshold` column of the per-person table. Timings are in `results/run_record.json`.", "",
            "## Summary", "", markdown_table(shown), "",
            "## Chosen window length per held-out person", "", markdown_table(chosen), "",
            "## Per person", "", markdown_table(people)]
    (results_dir / "baselines_results.md").write_text("\n".join(text) + "\n", encoding="utf-8")  # report file
    record = {"note": "Machine-specific. This file is expected to differ when the script is run on another computer.",
              "total_runtime_s": round(time.perf_counter() - run_began, 2),  # whole run
              "python": platform.python_version(), "platform": platform.platform(),  # where it ran
              "numpy": np.__version__, "pandas": pd.__version__, "scikit-learn": sklearn.__version__,  # library versions
              "folds": fold_times}  # per-fold timings
    (results_dir / "run_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")  # save it
    print(shown.to_string(index=False))  # show the summary
    print(f"Total runtime: {record['total_runtime_s']} s (saved in results/run_record.json)")  # report it
    return per_person, summary, chosen  # for tests


if __name__ == "__main__":  # run only when called directly
    run(ROOT / "data" / "processed", ROOT / "evaluation", ROOT / "results")  # the real run
