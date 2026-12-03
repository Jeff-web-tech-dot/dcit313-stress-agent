# Integration plan: Milestone 2 report

The report is **3 to 5 pages plus the repository link**. The full documents stay in the repo as supporting files. The report uses the short versions.

## Where each part comes from

| # | Handbook item | File | Owner | Target size | Status |
|---|---|---|---|---|---|
| 1 | Problem statement, research question, hypothesis, objectives | `docs/proposal/01_problem_and_ethics.md` (sections 1 to 3) | Problem and Ethics Lead | 0.5 page | Draft, pull request open |
| 2 | 3 to 5 related works and novelty matrix | `docs/proposal/02_related_work.md` | Research and Reporting Lead | 0.8 page | Merged, verify Schmidt page numbers |
| 3 | PEAS, architecture, baseline and proposed method | `docs/proposal/03_agent_design.md` and `figures/` | Agent and System Lead | 1.2 pages | This draft |
| 4 | Dataset and ethics pathway | `01_problem_and_ethics.md` (section 4) and the data paragraph in `04_evaluation_protocol.md` | Problem and Ethics Lead | 0.4 page | Draft |
| 5 | Evaluation protocol | `docs/proposal/04_evaluation_protocol.md` | Data and Evaluation Lead | 0.8 page | Full document: pull request open. The short version is ready but not yet in the repo. |
| 6 | Test plan and key risks | `docs/proposal/05_software_testing_and_risks.md` | Software and Testing Lead | 0.9 page | Branch `software-testing-docs` pushed. Open the pull request. |
| 7 | Sprint plan with assigned roles | `docs/proposal/06_sprint_plan.md` (from `tasks.md`) | Research and Reporting Lead | 0.4 page | **Not written** |
| 8 | Proof that the dataset can be opened | Screenshot of the output for S2 | Data and Evaluation Lead | a few lines | **Not done** |
| 9 | References | One merged list | Research and Reporting Lead | 0.3 page | Merge the lists |

Together these come to more than 5 pages, so each section must be trimmed when assembled. Cut tables to the essentials, shrink the figures, and keep the long versions in the repo.

## Steps

1. **Freeze the sections.** Each lead says "final" in the group chat. After that, only the assembler edits.
2. **Assemble in Word.** The Research and Reporting Lead pastes the sections in the handbook order, renumbers the headings, and puts in the two figures.
3. **Trim to fit.** Check the page count. If it is over 5 pages, cut the longest tables first.
4. **Make the names and numbers agree** using the checklist below.
5. **Read-through.** Every member reads the whole report and ticks their own part.
6. **Submit** the report, with the repo link, following the file name and format on Sakai and in the handbook (the pitch pattern was `G##_M1_Problem_Pitch`).

## Consistency checklist

- The models are called B1, B2, B3, P and R everywhere.
- One name for each action in the report: suggest, hold back, no action, refer, reject.
- Cost settings A and B, hold-back cap 40%. The proposed agent appears as P-A and P-B.
- Repeated-stress rule: k = 3 of the last n = 5 windows, switched off in the evaluation.
- 15 people (S2 to S17, except S12), wrist device only, window lengths 30, 60 and 120 s.
- Download: November 2026, with the page and terms (scientific, non-commercial, credit to the owners).
- Every number comes from a source we checked. No result is stated as a finding before the experiments are run.
- Tau is described as chosen from data (never "0.7").
- Every contribution states what is simulated and that results apply to WESAD only.
- Every AI-tool use is in `ai_use_log.md`, and each member can explain their own section.
