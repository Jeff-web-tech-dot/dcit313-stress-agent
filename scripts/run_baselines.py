"""Leave-one-subject-out run of B1, B2 and B3 on the frozen test list (issue #17).

Every number in the report comes from this script. Results are saved in results/.
"""
import sys  # lets us extend the import path and stop with a message
import time  # measures runtime
from pathlib import Path  # file paths

import numpy as np  # maths
import pandas as pd  # tables

ROOT = Path(__file__).resolve().parents[1]  # the repository folder
sys.path.insert(0, str(ROOT / "src"))  # make stress_agent importable
sys.path.insert(0, str(ROOT / "scripts"))  # make freeze_test_list importable

from stress_agent.data_loading import SUBJECT_IDS, loso_splits  # noqa: E402  the 15 people and the split rule
from stress_agent.features import WINDOW_LENGTHS  # noqa: E402  30, 60, 120
from stress_agent.models import FEATURE_COLUMNS, LogisticAlwaysAct, new_baselines  # noqa: E402  Jeff's baselines
from freeze_test_list import check  # noqa: E402  verifies the frozen list is unchanged

KEY = ["subject", "start_s", "length_s", "label"]  # columns that identify a test case in the frozen list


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
    tables = {n: pd.read_csv(processed_dir / f"features_{n}s.csv") for n in WINDOW_LENGTHS}  # features per length
    frozen = {n: pd.read_csv(evaluation_dir / f"frozen_test_cases_{n}s.csv") for n in WINDOW_LENGTHS}  # frozen lists
    rows, chosen = [], []  # per-person results and window-length choices
    for train_ids, test_id in loso_splits(SUBJECT_IDS):  # 15 outer folds
        began = time.perf_counter()  # start timing the inner loop
        n, mean_f1 = choose_window_length(tables, train_ids)  # decided by the 14 training people only
        chosen.append({"subject": test_id, "chosen_length_s": n,  # remember the choice
                       **{f"inner_f1_{m}s": round(v, 4) for m, v in mean_f1.items()},  # and the evidence
                       "inner_loop_s": round(time.perf_counter() - began, 2)})  # and how long it took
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
            seconds = time.perf_counter() - began  # fit and predict time
            rows.append({"model": name, "subject": test_id, "chosen_length_s": n,  # who and which length
                         **scores(test["label"].to_numpy(), pred), "seconds": round(seconds, 3)})  # results
        print(f"S{test_id}: window length {n} s, {len(test)} test windows", flush=True)  # progress

    per_person = pd.DataFrame(rows)  # one row per model and person
    summary = []  # one row per model
    for name, g in per_person.groupby("model", sort=False):  # B1, B2, B3
        summary.append({"model": name,
                        "f1_mean": g["f1_stress"].mean(), "f1_sd": g["f1_stress"].std(ddof=1),  # mean and SD over people
                        "error_mean": g["error_rate"].mean(), "error_sd": g["error_rate"].std(ddof=1),
                        "test_windows": int(g["n_windows"].sum()),  # total number of test cases
                        "tn": int(g["tn"].sum()), "fp": int(g["fp"].sum()),  # pooled confusion matrix
                        "fn": int(g["fn"].sum()), "tp": int(g["tp"].sum()),
                        "fit_predict_s": round(g["seconds"].sum(), 2)})  # runtime of this model over 15 folds
    summary = pd.DataFrame(summary).round(4)  # tidy numbers
    chosen = pd.DataFrame(chosen)  # window length per held-out person
    tables_dir = results_dir / "tables"  # where the CSVs go
    tables_dir.mkdir(parents=True, exist_ok=True)  # create results/tables/
    per_person.round(4).to_csv(tables_dir / "baselines_per_person.csv", index=False)  # per-person table
    summary.to_csv(tables_dir / "baselines_summary.csv", index=False)  # mean and SD table
    chosen.to_csv(tables_dir / "baselines_window_length.csv", index=False)  # window choices
    shown = summary.assign(  # a readable version for the report
        **{"Stress F1": summary["f1_mean"].map("{:.3f}".format) + " ± " + summary["f1_sd"].map("{:.3f}".format),
           "Error rate": summary["error_mean"].map("{:.3f}".format) + " ± " + summary["error_sd"].map("{:.3f}".format),
           "Pooled TN / FP / FN / TP": summary[["tn", "fp", "fn", "tp"]].astype(str).agg(" / ".join, axis=1)}
    )[["model", "Stress F1", "Error rate", "test_windows", "Pooled TN / FP / FN / TP", "fit_predict_s"]]
    text = ["# Baseline results (leave-one-subject-out, 15 folds)", "",
            "Stress is the positive class. Every model answers for every window, so the error rate is also the "
            "wrong-confident rate. Mean ± sample SD over the 15 held-out people. Window length is chosen inside "
            "each fold from the 14 training people only (best mean B3 stress F1, ties go to the shorter window) "
            "and used for all three models.", "",
            "## Summary", "", markdown_table(shown), "",
            "## Chosen window length per held-out person", "", markdown_table(chosen), "",
            "## Per person", "", markdown_table(per_person.round(4))]
    (results_dir / "baselines_results.md").write_text("\n".join(text) + "\n", encoding="utf-8")  # report file
    print(shown.to_string(index=False))  # show the summary
    return per_person, summary, chosen  # for tests


if __name__ == "__main__":  # run only when called directly
    began = time.perf_counter()  # total wall-clock time
    run(ROOT / "data" / "processed", ROOT / "evaluation", ROOT / "results")  # the real run
    print(f"Total runtime: {time.perf_counter() - began:.1f} s")  # report it
