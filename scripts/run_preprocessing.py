"""One command: raw WESAD files -> features tables and counts table."""
import argparse  # reads command-line options
import os  # reads environment variables
import sys  # lets us extend the import path
from pathlib import Path  # file paths

import pandas as pd  # tables

ROOT = Path(__file__).resolve().parents[1]  # the repository folder
sys.path.insert(0, str(ROOT / "src"))  # make stress_agent importable

from stress_agent.data_loading import SUBJECT_IDS, load_subject  # noqa: E402  people and loader
from stress_agent.features import WINDOW_LENGTHS, make_windows  # noqa: E402  windowing
from make_counts import write_counts  # noqa: E402  writes docs/window_counts.md


def main():
    parser = argparse.ArgumentParser(description=__doc__)  # set up the options
    parser.add_argument("--data-dir", default=os.environ.get("WESAD_DIR", ROOT / "data" / "WESAD"))  # raw data folder
    args = parser.parse_args()  # read what was typed
    data_dir = Path(args.data_dir)  # turn it into a path
    missing = [s for s in SUBJECT_IDS if not (data_dir / f"S{s}" / f"S{s}.pkl").exists()]  # check all files
    if missing:  # stop early instead of producing partial tables
        sys.exit(f"Missing .pkl files in {data_dir} for subjects: {missing}")

    valid = {n: [] for n in WINDOW_LENGTHS}  # usable windows per length
    invalid = {n: [] for n in WINDOW_LENGTHS}  # rejected windows per length
    for subject in SUBJECT_IDS:  # one person at a time to save memory
        print(f"Processing S{subject} ...", flush=True)  # progress message
        data = load_subject(data_dir, subject)  # open the pickle
        for n in WINDOW_LENGTHS:  # 30, 60, 120
            good, bad = make_windows(data, subject, n)  # cut and compute
            valid[n] += good  # store usable rows
            invalid[n] += bad  # store rejected rows

    out_dir = ROOT / "data" / "processed"  # inside data/, so Git ignores it
    out_dir.mkdir(parents=True, exist_ok=True)  # create it if needed
    for n in WINDOW_LENGTHS:  # one pair of tables per window length
        pd.DataFrame(valid[n]).to_csv(out_dir / f"features_{n}s.csv", index=False)  # features table
        pd.DataFrame(invalid[n], columns=["subject", "start_s", "length_s", "wesad_label", "label", "reason"]
                     ).to_csv(out_dir / f"invalid_{n}s.csv", index=False)  # rejected windows with reasons
    write_counts(out_dir, ROOT / "docs" / "window_counts.md")  # counts report from the saved tables
    print(f"Done. Tables in {out_dir}; counts in docs/window_counts.md")  # finished


if __name__ == "__main__":  # run only when called directly
    main()
