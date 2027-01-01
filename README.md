# Confidence-Aware Stress Support Agent for University Students

DCIT 313 (Introduction to AI) semester project, University of Ghana, 2026/2027.
Team: AI Empire

This is a **wellness prototype, not a medical tool**. It does not diagnose anything.

## What it does
A small agent that reads wrist-sensor features, predicts stress or not stress with a
confidence score, and then chooses one action: suggest a short self-care step, hold
back (abstain), or point to a real person. Every decision is logged.

**Research question:** On WESAD, with each test person left out of training, does letting
the agent hold back when it is unsure reduce wrong confident recommendations compared
with always acting on the model's answer?

## Team and roles
| Role | Name | Main folders |
|---|---|---|
| Problem and ethics lead |Princess Sarah Atafiri | docs/ |
| Data and evaluation lead |Ibrahim Hidayat | src/stress_agent/data_loading.py, features.py, evaluate.py, scripts/ |
| Agent and system lead |Jeffery Anyimah Kwasi | src/stress_agent/models.py, policy.py, context_sim.py, agent.py |
| Software and testing lead | | tests/, README, requirements, repo health |
| Research and reporting lead | | docs/ (logs, related work, report) |

## Folder map
```
data/          WESAD goes here on your own computer (NOT uploaded, see data/README.md)
docs/          pitch, proposal, datasheet, system card, weekly log, decision log, AI-use log
src/stress_agent/   the code: data loading, features, models, policy, simulated context, agent
scripts/       scripts that produce every results table
tests/         automated tests
results/       tables/ and figures/ made by the scripts
notebooks/     exploration only (final results must come from scripts/)
```

## Set up (step by step)
1. Install Python 3.10 or newer.
2. `git clone <repo link>` then `cd` into the folder.
3. Create an environment: `python -m venv .venv`
4. Activate it.
   - Windows (Command Prompt): `.venv\Scripts\activate`
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1` (if it is blocked, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first, then try again)
   - Mac/Linux: `source .venv/bin/activate`
5. `pip install -r requirements.txt`
6. Download WESAD yourself and put it in `data/WESAD/` (see `data/README.md`). Each person must be at `data/WESAD/S2/S2.pkl`, `data/WESAD/S3/S3.pkl`, and so on.
7. Run the tests: `pytest`

## Run the baselines (B1, B2, B3)
Run every command from the repository folder, with the environment active (set-up step 4). Commands are the same on Windows, Mac and Linux.

1. **Make the features** (about 15 people, 3 window lengths, so it takes a while):
   `python scripts/run_preprocessing.py`
   If WESAD is somewhere else, give the folder: `python scripts/run_preprocessing.py --data-dir D:\WESAD`
   (or set `WESAD_DIR` first: Command Prompt `set WESAD_DIR=D:\WESAD`, PowerShell `$env:WESAD_DIR="D:\WESAD"`).
   This writes the feature tables to `data/processed/` (not uploaded) and `docs/window_counts.md`.
2. **Check the frozen test list is unchanged:**
   `python scripts/freeze_test_list.py --check`
   Do not run this script without `--check`. The frozen list in `evaluation/` is already committed and the script refuses to overwrite it.
3. **Run the 15-fold leave-one-subject-out evaluation:**
   `python scripts/run_baselines.py`
   It checks the frozen list first and stops if it changed. It prints the summary table when it finishes.
4. **Run the tests:** `pytest`

What it saves in `results/`:
- `baselines_results.md`: the report (summary, chosen window length per person, per-person table).
- `tables/baselines_summary.csv`, `tables/baselines_per_person.csv`, `tables/baselines_window_length.csv`, `tables/b3_predictions.csv`.
- `run_record.json`: the run record (date, command, Python and library versions, timings). It is machine-specific, so it is expected to differ on another computer. The tables should not.

## Data and terms of use
Dataset: WESAD (Schmidt, Reiss, Duerichen, Marberger, Van Laerhoven, "Introducing WESAD, a
multimodal dataset for Wearable Stress and Affect Detection", ICMI 2018,
https://doi.org/10.1145/3242969.3242985).
The download page allows use for scientific, non-commercial purposes with credit to the
owners. No named licence is given. The dataset is not stored in this repo.
Context data (exam week, free minutes) is **simulated** and always labelled as simulated.
No human participants and no private student data are used.

## Status
See `docs/weekly_log.md`.