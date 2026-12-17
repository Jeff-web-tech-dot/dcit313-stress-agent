# Dataset Preparation and Evaluation Methodology

**Project:** Confidence-Aware Stress Support Agent for University Students (Team AI Empire, DCIT 313)

> This is a wellness prototype, not a medical tool. Nothing in this document describes a diagnosis.

---

## 1. Dataset Acquisition and Preparation Procedure

### 1.1 Source and licence

| Item | Detail |
|---|---|
| Dataset | WESAD (Wearable Stress and Affect Detection) |
| Reference | Schmidt, P., Reiss, A., Duerichen, R., Marberger, C., and Van Laerhoven, K. (2018). *Introducing WESAD, a Multimodal Dataset for Wearable Stress and Affect Detection.* ICMI 2018. |
| Obtained from | The dataset's own public file share: https://uni-siegen.sciebo.de/s/HGdUkoNlW1Ub0Gx (also listed on the UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/465/wesad) |
| Date downloaded | November 2026 (also recorded in `docs/datasheet.md`) |
| Licence | The page names no formal licence. It allows use for specific non-commercial purposes if credit is given to the owners. |
| Our use | Non-commercial university coursework. The dataset is cited in every report and README. |

### 1.2 Acquisition steps

1. Download the WESAD archive from the dataset page above.
2. Unzip it so the layout is as described in `data/README.md`:
   ```
   data/WESAD/S2/S2.pkl
   data/WESAD/S3/S3.pkl
   ...
   data/WESAD/S17/S17.pkl
   ```
3. Record the page URL and the download date in `docs/datasheet.md`.
4. Do **not** commit raw data to GitHub (size and terms of use). The dataset is not uploaded; each member downloads it separately. The repository's `.gitignore` ignores everything in `data/` except `data/README.md`, and also ignores all `*.pkl` files.
5. Run the preprocessing script (`scripts/`) to produce the processed feature file. Processed outputs are kept under `data/`, so Git ignores them too, and each teammate regenerates them locally from the raw data.

### 1.3 Participants used

WESAD recorded 17 people. The dataset authors discarded **S1** and **S12** because of sensor malfunction. We therefore use **15 participants (S2 to S17, excluding S12)**, as stated in the Milestone 1 pitch. According to Schmidt et al., 3 of the 15 are female.

---

## 2. Selected Participants, Sensors and Labels

### 2.1 Sensors

Only the **wrist device (Empatica E4)** is used, because a student could realistically wear it every day. The chest device (RespiBAN) is not used. Sampling rates are as stated in the WESAD readme (also given on the UCI dataset page).

| Signal | Meaning | Sampling rate |
|---|---|---|
| BVP | Blood volume pulse (heart-related signal) | 64 Hz |
| EDA | Electrodermal activity (skin conductance) | 4 Hz |
| TEMP | Skin temperature | 4 Hz |
| ACC | 3-axis acceleration (movement) | 32 Hz |

### 2.2 Labels

WESAD labels are stored at 700 Hz alongside the chest data. They are aligned to the wrist signals by time (see 3.2).

| WESAD label | Condition | Our use |
|---|---|---|
| 0 | Not defined / transient | **Dropped** |
| 1 | Baseline | **Not stress** |
| 2 | Stress | **Stress** |
| 3 | Amusement | **Not stress** |
| 4 | Meditation | **Not stress** |
| 5, 6, 7 | Ignored in the WESAD protocol | **Dropped** |

This gives a binary task: **stress (label 2) versus not stress (labels 1, 3, 4)**.

**Class counts:** the number of valid windows per class and per participant will be computed from the data and reported in the table below. No claim about class balance is made until then.

| Subject | Stress windows | Not-stress windows | Invalid windows dropped |
|---|---|---|---|
| (to be filled from the data) | | | |

---

## 3. Preprocessing and Feature-Extraction Plan

### 3.1 Cleaning

- Load each `S<N>.pkl` and read only the wrist signals and the label array.
- Drop all samples whose label is not in {1, 2, 3, 4}.
- Check for missing values and flat-line signals. Log how many windows are removed per subject and why.
- Windows with too much movement (very high ACC variance) or too few detectable BVP pulse peaks are marked **invalid** and excluded from training and testing. The count is reported. This matches the "invalid input" case in the agent loop (Figure 1 of the pitch).

### 3.2 Windowing

- Each recording is cut into **fixed-length windows** with 50% overlap.
- Candidate window lengths: **30 s, 60 s and 120 s**.
- The final window length is **chosen using training participants only** (see 4.3). The length chosen in a fold is used for every model in that fold, so all models are scored on the same windows.
- A window receives a label only if **at least 90% of its samples share one retained label**. Windows that straddle a condition change, or that contain dropped labels, are discarded.
- Label timestamps (700 Hz) are matched to wrist timestamps by elapsed time from recording start.

> Overlap is safe here because every window from one person always goes into the same side of the split (train or test). Windows from the same person are never separated across folds.

### 3.3 Feature extraction

Features are computed **per window, using only that window's samples**. No cross-window or cross-person statistics are used at this stage. The feature set is fixed by the team before any experiment is run, so it is not tuned on results.

| Sensor | Features |
|---|---|
| BVP | Mean heart rate, SDNN, RMSSD (from detected pulse peaks) |
| EDA | Mean, standard deviation, slope, number of skin-conductance peaks |
| TEMP | Mean, slope |
| ACC | Mean and standard deviation of the magnitude of the 3 axes |

### 3.4 Scaling and feature selection (leakage-sensitive)

- Features are standardised with a **scaler fitted on the training participants only**, then applied unchanged to the held-out participant.
- **No per-person normalisation that uses the test person's own data** (for example, z-scoring each person by their own mean) is used, because it would use information from the held-out participant.
- Because the feature set is fixed in advance, there is no data-driven feature selection. If any is added later, it must be done **inside each fold, on training participants only**.

---

## 4. Leave-One-Subject-Out (LOSO) Evaluation

### 4.1 Procedure

There are **15 outer folds**. In each fold:

1. One participant is held out as the **test person**.
2. The other 14 are the **training people**.
3. Window length, scaler, model and confidence threshold are all decided using the 14 training people only (4.3).
4. The final model is trained on the 14 and evaluated on the held-out person.
5. Results are stored per fold.

After 15 folds, every participant has been the test person exactly once.

### 4.2 Reference implementation of the loop

```python
for test_subject in subjects:                                  # visit each of the 15 people once as the held-out test person
    train_subjects = [s for s in subjects if s != test_subject]  # the other 14 people become the training set
    X_train, y_train = get_data(train_subjects)                # collect features and labels from training people only
    X_test, y_test = get_data([test_subject])                  # collect features and labels from the held-out person

    scaler = StandardScaler().fit(X_train)                     # learn the mean and std from TRAINING data only
    X_train_s = scaler.transform(X_train)                      # scale the training data with those values
    X_test_s = scaler.transform(X_test)                        # scale the test data with the SAME training values (no refit)

    tau = pick_threshold(train_subjects)                       # choose the confidence threshold using an inner loop on training people only
    model = LogisticRegression().fit(X_train_s, y_train)       # train the classifier on the 14 training people
    proba = model.predict_proba(X_test_s)                      # get the probability of each class for each test window
    store_results(test_subject, proba, y_test, tau)            # save outputs so metrics are computed per fold
```

### 4.3 How data leakage is prevented

Anything that is *learned from data* is learned inside the fold, from training people only.

| Decision | Where it is made |
|---|---|
| Scaler (mean and std) | Fitted on the 14 training people |
| Window length | Chosen by an **inner LOSO loop over the 14 training people** (best average F1) |
| Feature set | Fixed in advance (no data-driven selection) |
| Model weights | Trained on the 14 training people |
| **Confidence threshold (tau)** | Chosen by an inner LOSO loop over the 14 training people (see 4.4) |
| Baseline thresholds (one-sensor rule) | Learned on the 14 training people |

Further rules:

- The split is **by person, never by window**. A random window split would put near-identical neighbouring windows from the same person in both train and test and would give falsely high scores.
- The held-out person's labels and signals are **never** used for scaling, threshold choice, window choice or model tuning.
- The test person is touched only once per fold, for final evaluation.
- Random seeds are fixed (see section 7.3).

### 4.4 Choosing the confidence threshold (training people only)

1. Within the 14 training people, run an inner leave-one-subject-out loop to get out-of-fold probabilities for every training window.
2. For each candidate threshold from 0.50 to 0.95 in steps of 0.05, compute the hold-back rate and the expected cost (using the cost table in 6.5) on those inner-loop predictions.
3. Keep only the candidates whose hold-back rate is at or below the hold-back cap (40% of windows).
4. Choose the candidate with the **lowest expected cost**. If two candidates tie, choose the one with the lower hold-back rate.
5. Apply that threshold to the held-out person. No information from the held-out person is used in steps 1 to 4.

The cap and the cost values are fixed by the team before any experiment is run and are stated in the final report.

---

## 5. Baseline Models and Comparison

The pitch states that **the only thing we change is holding back on or off**. So the proposed method uses the same model as baseline B3, with a hold-back rule added.

| # | Model | How it decides | Holds back? | Purpose |
|---|---|---|---|---|
| B1 | Majority class | Always predicts "not stress" | No | Floor. Shows how a model that learns nothing performs on imbalanced data. |
| B2 | One-sensor rule | Predicts stress if mean EDA is above a threshold learned on training people | No | Shows whether a simple single-sensor rule is enough. |
| B3 | Logistic regression (always act) | Predicts the more probable class and always acts | No | **Ablation:** identical to P with hold-back switched off. |
| **P** | **Logistic regression + hold back (proposed)** | Same model as B3, but holds back when the top class probability is below tau | **Yes** | Tests the research question. |
| R | Logistic regression + random hold-back (control) | Same model as B3, but holds back each window at random, at the same rate as P on that test fold | Yes (random) | Control: separates "the confidence score is informative" from "acting on fewer windows is safer". |

**How R works:** in each fold, P's hold-back rate on the held-out person is measured (this uses P's outputs only, not the labels, and is not used to choose anything). R then holds back each test window with that probability. The random draw is repeated 100 times with fixed seeds and the metrics are averaged.

**Comparison table to be filled with LOSO results** (mean and standard deviation over 15 folds). *Pending: results will be added after the dataset is available and the experiments are run.*

| Model | Stress F1 | Wrong-confident rate | Error rate among acted windows | Hold-back rate | Stress windows held back |
|---|---|---|---|---|---|
| B1 Majority class | | | | 0 | 0 |
| B2 One-sensor rule | | | | 0 | 0 |
| B3 Logistic regression, always act (ablation) | | | | 0 | 0 |
| P-A Logistic regression + hold back (Setting A, balanced) | | | | | |
| P-B Logistic regression + hold back (Setting B, cautious) | | | | | |
| R-A Random hold-back control (matched to P-A) | | | | | |
| R-B Random hold-back control (matched to P-B) | | | | | |

**Hypothesis (not a result):** P should show a lower wrong-confident rate than B3, at the price of a higher hold-back rate. P should also beat R at the same hold-back rate. If it does not, the confidence score is not adding information.

---

## 6. Evaluation Metrics

"Positive" means **stress**. For one held-out person, let *N* = number of valid test windows.

### 6.1 F1-score

F1 of the stress class = 2 x precision x recall / (precision + recall), where precision = TP / (TP + FP) and recall = TP / (TP + FN).

- For always-act models (B1 to B3), computed on all *N* windows.
- For P and R, computed on the windows where the agent **acted**. Held-back windows are reported separately through the hold-back rate. To make the comparison fair, we also report F1 for P when held-back windows are counted as missed (treated as "not stress"), so readers can see both views.

### 6.2 Confusion matrix

- B1 to B3: 2x2 (true stress / not stress against predicted stress / not stress).
- P and R: 2x3, with an extra **"held back"** column.
- Matrices are summed over the 15 folds for one pooled matrix, and also reported per person.

### 6.3 Wrong-confident rate

A **wrong-confident decision** is a window where the agent **acted** (confidence at or above tau) and its prediction was **wrong**.

```
wrong-confident rate = (number of acted windows that were wrong) / N
```

We also report this split into confident false alarms (predicted stress, actually not stress) and confident misses (predicted not stress, actually stress). For always-act models, every window counts as acted, so this equals the error rate. This is the **primary metric** for the research question.

### 6.4 Error rate among acted windows, hold-back rate, and stress windows held back

```
error rate among acted windows = (acted windows that were wrong) / (acted windows)
hold-back rate                 = (windows where the agent held back) / N
coverage                       = 1 - hold-back rate
stress windows held back       = number of windows with true label stress where the agent held back
                                 (also reported as a fraction of all stress windows)
```

- The error rate among acted windows shows how reliable the agent is *when it does act*. It can fall simply because the agent acts less, so it is read together with the hold-back rate.
- Stress windows held back shows how many real stress windows the agent left without a suggestion. A method that lowers wrong-confident decisions only by holding back most stress windows is not useful, and this number makes that visible.
- For B1 to B3 the hold-back rate and stress windows held back are 0 by definition.

### 6.5 Cost table

Each outcome gets a cost, and the expected cost per window is reported. The values below are a team design judgement, agreed before any experiment is run. They are not measured facts. Results are reported under both settings, and the threshold tau is chosen separately for each, so P has two versions (P-A and P-B).

| Outcome | Setting A (balanced) | Setting B (cautious) |
|---|---|---|
| Correct action (right suggestion, or rightly no action) | 0 | 0 |
| Hold back | 1 | 1 |
| Confident false alarm | 2 | 4 |
| Confident miss | 3 | 6 |

The hold-back cap is 40% of windows. These values are fixed now and are not changed after test results are seen.

### 6.6 Aggregation

- Metrics are computed **per held-out person**, then reported as **mean ± standard deviation across the 15 people**.
- Per-person results are shown in a supplementary table, because with only 15 people one unusual person can shift the average.
- No statistical significance claim is made beyond what 15 people can support. Differences are described as observed on WESAD.

---

## 7. Limitations, Ethics and Reproducibility

### 7.1 Dataset limitations

- **Small sample:** only 15 people (12 male and 3 female, mean age 27.5 ± 2.4 years, per Schmidt et al. 2018), so results may not carry over to other ages or groups. Results can change a lot depending on who is in the test set.
- **Lab-induced stress:** stress was induced in a laboratory using the authors' version of the Trier Social Stress Test (Schmidt et al. 2018, Section 3.3), not by real exam or deadline pressure.
- **Not Ghanaian:** we do **not** claim the data represents University of Ghana students.
- **Scripted protocol:** the stress task lasted about ten minutes (a public speech and a mental arithmetic task), which is unlike everyday life. The amusement and stress conditions were interchanged between participants to avoid order effects (Schmidt et al. 2018, Section 3.3). The order for each person is recorded in that person's S<N>_quest.csv.
- **Made-up context:** the context inputs (for example, exam week, free minutes) are simulated. Results show whether the method works on WESAD. They do **not** show that suggestions help real students.
- **Movement and sensor noise:** wrist signals are sensitive to motion. Some windows will be invalid and excluded. In addition, about half of the participants stood and half sat during the baseline, amusement and stress conditions (Schmidt et al. 2018, Section 3.3), so movement features may differ between conditions for reasons other than stress.
### 7.2 Ethical considerations

- **No private student data** is collected, stored or used. WESAD is a published research dataset and all context data is simulated and labelled as such.
- The agent **never diagnoses**. Output is a wellness suggestion, a hold-back message, or a pointer to a real person.
- The agent is not a replacement for professional or human support.
- Acting when unsure is treated as an unacceptable failure. This is why the hold-back mechanism exists.
- Every decision is logged, with no personal identifiers.
- WESAD is credited to its authors (Schmidt et al., 2018), and the non-commercial terms are respected.

### 7.3 Reproducibility

- All code, the feature list, the LOSO loop and the candidate window lengths and thresholds are in this repository.
- Dependencies are pinned in `requirements.txt`.
- Random seeds are fixed in one place and recorded in the results files.
- The raw data is not in the repository. The download source and date are recorded in `docs/datasheet.md`, and the folder layout is documented in section 1 and `data/README.md`.
- Per-fold results (predictions, probabilities, chosen window length and tau) are saved in `results/`, so every number in the report can be traced back.
- The scripts run end to end from raw files to the final comparison table.

---

## 8. Test Set, Runtime and Failure Analysis Plan

### 8.1 Number of test cases (n)

A test case is one valid test window from a held-out person. We report **n per fold** and **n in total** (summed over the 15 folds), together with the number of windows excluded as invalid. The counts are filled in from the data once preprocessing has run.

### 8.2 Frozen test-case list

Before any model is trained or any metric is computed, we generate a list of every test case (subject ID, window start time, window length, true label) and save it as `evaluation/frozen_test_cases.csv`. We generate one list per candidate window length, and record a SHA-256 checksum of each list in the report. After freezing, no windows are added or removed, and every model (B1, B2, B3, P, R) is scored on exactly the same list. Windows excluded as invalid are listed separately with the reason.

### 8.3 Ablation

B3 is the ablation. It uses the same features, the same scaler and the same model as P, with hold-back switched off. Any difference between B3 and P is therefore due to the hold-back rule alone. R is an additional control (see section 5).

### 8.4 Runtime

We report, with the hardware used stated:

- total wall-clock time for the full 15-fold run (including the inner loops),
- time per fold,
- time from a finished window of features to a decision (per-window latency).

### 8.5 Failure analysis plan

We will write up **at least five failure analyses**. To avoid cherry-picking, the cases are chosen by rules fixed in advance:

1. The highest-confidence confident miss (stress predicted as not stress).
2. The highest-confidence confident false alarm (not stress predicted as stress).
3. The held-out person with the lowest F1.
4. A stress window that P held back, with its confidence value.
5. A window with high movement (ACC), to check whether motion caused the error.

Each analysis gives the subject ID, the window time and condition, the predicted probability, the key feature values, the true and predicted label, the likely cause, and a proposed fix. If fewer than five confident errors exist, the remaining cases are taken from the next most confident errors.

---

## References

Schmidt, P., Reiss, A., Duerichen, R., Marberger, C., and Van Laerhoven, K. (2018). Introducing WESAD, a Multimodal Dataset for Wearable Stress and Affect Detection. *Proceedings of the 20th ACM International Conference on Multimodal Interaction (ICMI)*.

Schmidt, P. and Reiss, A. (2018). WESAD (Wearable Stress and Affect Detection) [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57K5T

WESAD readme file, included in the dataset download (sensor specifications, label encoding, file structure).
