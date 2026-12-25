"""Freeze the test windows before any model is trained (issue #17).

Run once to create the files. Run with --check to confirm they have not changed.
"""
import argparse  # reads command-line options
import hashlib  # computes SHA-256 checksums
import sys  # lets the script stop with a message
from pathlib import Path  # file paths

import pandas as pd  # tables

ROOT = Path(__file__).resolve().parents[1]  # the repository folder
LENGTHS = (30, 60, 120)  # candidate window lengths in seconds
COLUMNS = ["subject", "start_s", "length_s", "label"]  # what identifies a test case
CHECKSUMS = "checksums.sha256"  # file that stores the fingerprints


def sha256(path):
    """Return the SHA-256 fingerprint of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()  # read all bytes and hash them


def save_csv(table, path):
    """Write a CSV with the same bytes on every computer."""
    path.write_bytes(table.to_csv(index=False, lineterminator="\n").encode("utf-8"))  # fixed line endings


def freeze(processed_dir, out_dir):
    """Create the frozen lists and their checksums. Never overwrite them."""
    if (out_dir / CHECKSUMS).exists():  # already frozen
        sys.exit("The test list is already frozen. Use --check. Nothing was changed.")
    tables, excluded = [], []  # collected per window length
    for n in LENGTHS:  # 30, 60, 120
        source = processed_dir / f"features_{n}s.csv"  # made by run_preprocessing.py
        if not source.exists():  # preprocessing has not been run
            sys.exit(f"Missing {source}. Run scripts/run_preprocessing.py first.")
        table = pd.read_csv(source, usecols=COLUMNS)[COLUMNS]  # keep identifiers and true label only
        tables.append(table.sort_values(["subject", "start_s"]))  # fixed row order
        excluded.append(pd.read_csv(processed_dir / f"invalid_{n}s.csv"))  # rejected windows and reasons
    out_dir.mkdir(parents=True, exist_ok=True)  # create evaluation/
    files = {"frozen_test_cases.csv": pd.concat(tables)}  # the file the issue asks for
    for n, table in zip(LENGTHS, tables):  # one list per length, as the methodology asks
        files[f"frozen_test_cases_{n}s.csv"] = table
    files["excluded_windows.csv"] = pd.concat(excluded)  # listed separately with the reason
    lines = []  # checksum lines
    for name, table in files.items():  # write each file
        save_csv(table, out_dir / name)  # save it
        lines.append(f"{sha256(out_dir / name)}  {name}")  # record its fingerprint
        print(f"{name}: {len(table)} windows")  # show the count
    (out_dir / CHECKSUMS).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))  # save fingerprints
    (out_dir / ".gitattributes").write_bytes(b"* -text\n")  # stop Git changing line endings
    print("\n".join(lines))  # show the fingerprints


def check(out_dir):
    """Return True if every frozen file still matches its checksum."""
    ok = True  # assume fine until a file differs
    for line in (out_dir / CHECKSUMS).read_text(encoding="utf-8").splitlines():  # each recorded file
        expected, name = line.split()  # fingerprint and file name
        same = (out_dir / name).exists() and sha256(out_dir / name) == expected  # compare
        print(f"{'OK     ' if same else 'CHANGED'} {name}")  # report
        ok = ok and same  # remember any failure
    return ok  # overall result


def main():
    parser = argparse.ArgumentParser(description=__doc__)  # set up options
    parser.add_argument("--check", action="store_true", help="verify instead of creating")
    args = parser.parse_args()  # read what was typed
    if args.check:  # verification mode
        sys.exit(0 if check(ROOT / "evaluation") else 1)  # exit code 1 means something changed
    freeze(ROOT / "data" / "processed", ROOT / "evaluation")  # creation mode


if __name__ == "__main__":  # run only when called directly
    main()
