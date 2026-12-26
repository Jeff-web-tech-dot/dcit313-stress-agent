# AI use and contribution log

For every time an AI tool was used: date, who, tool and version, what for, and how it was checked.

|Date|Member|Tool|What it was used for|How we checked it|
|-|-|-|-|-|
|17 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the windowing and feature code, its tests, the preprocessing and counts scripts, and the invalid-window limits, then fixing the review comments (issue #15)|All tests pass, including one for each invalid-window rule; ran on the real WESAD data for all 15 participants; checked window and rejection counts per class; Jeff reproduced the counts and the rejection rates in his review|
|25 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the leave-one-subject-out run script and its tests, the leakage checks document and tests, the evaluation README, and the results text for the report; adding the B3 per-window file, the B2 threshold and the run record after review (issue #17)|Tests pass; reran on the real WESAD data; Jeff recomputed the summary from the per-person rows and reproduced the run on his computer|



