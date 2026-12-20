"""Build docs/window_counts.md from the saved tables, without reprocessing the raw data."""
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import pandas as pd  # tables

ROOT = Path(__file__).resolve().parents[1]  # the repository folder
sys.path.insert(0, str(ROOT / "src"))  # make stress_agent importable

from stress_agent.data_loading import SUBJECT_IDS  # noqa: E402  the 15 people
from stress_agent.features import WINDOW_LENGTHS  # noqa: E402  30, 60, 120


def write_counts(processed_dir, out_path):
    """Read features_*.csv and invalid_*.csv and write the counts report."""
    lines = ["# Window counts per person", "",  # start of the report
             "Valid windows and rejected (invalid) windows, split by class. Stress is WESAD label 2.",
             "The rejection rule is in `src/stress_agent/features.py` and `docs/decision_log.md`."]
    for n in WINDOW_LENGTHS:  # one section per window length
        valid = pd.read_csv(processed_dir / f"features_{n}s.csv", usecols=["subject", "label"])  # usable windows
        bad = pd.read_csv(processed_dir / f"invalid_{n}s.csv", usecols=["subject", "label"])  # rejected windows
        lines += ["", f"## {n} s windows", "",  # heading
                  "| Subject | Stress | Not stress | Invalid stress | Invalid not stress |",  # table header
                  "|---|---|---|---|---|"]  # header underline
        totals = [0, 0, 0, 0]  # running sums for the last row
        for subject in SUBJECT_IDS:  # one row per person
            row = [int(((t["subject"] == subject) & (t["label"] == c)).sum())  # count rows for this person and class
                   for t, c in ((valid, 1), (valid, 0), (bad, 1), (bad, 0))]  # stress, calm, bad stress, bad calm
            lines.append(f"| S{subject} | " + " | ".join(map(str, row)) + " |")  # write the row
            totals = [a + b for a, b in zip(totals, row)]  # add to the sums
        lines.append("| **Total** | " + " | ".join(f"**{v}**" for v in totals) + " |")  # final row
        stress_share = 100 * totals[2] / (totals[0] + totals[2])  # percent of stress windows rejected
        calm_share = 100 * totals[3] / (totals[1] + totals[3])  # percent of not-stress windows rejected
        worst = bad["subject"].value_counts().head(2)  # two people with the most rejections
        names = ", ".join(f"S{s} ({c})" for s, c in worst.items())  # for example "S11 (20), S8 (15)"
        lines += ["", f"Share rejected: stress {stress_share:.1f}%, not stress {calm_share:.1f}%.",  # summary line
                  f"Most rejections: {names}, together {int(worst.sum())} of {len(bad)} rejected windows."]  # who and how many
    out_path.parent.mkdir(exist_ok=True)  # make sure docs/ exists
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")  # save the report


if __name__ == "__main__":  # run only when called directly
    write_counts(ROOT / "data" / "processed", ROOT / "docs" / "window_counts.md")  # build from saved tables
    print("Wrote docs/window_counts.md")  # finished
