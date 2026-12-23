# AI use and contribution log

For every time an AI tool was used: date, who, tool and version, what for, and how it was checked.

|Date|Member|Tool|What it was used for|How we checked it|
|-|-|-|-|-|
|17 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the windowing and feature code, its tests, the preprocessing and counts scripts, and the invalid-window limits, then fixing the review comments (issue #15)|All tests pass, including one for each invalid-window rule; ran on the real WESAD data for all 15 participants; checked window and rejection counts per class; Jeff reproduced the counts and the rejection rates in his review|
|23 Dec 2026|Princess Sarah Atafiri|Claude|Drafting docs/datasheet.md and docs/system_card.md (issue #19) from the handbook fields, docs/window_counts.md, docs/decision_log.md and src/stress_agent/features.py | Compared every count in the datasheet with docs/window_counts.md, checked the invalid-window rules and thresholds against features.py and the decision log, and reviewed both files and rewrote anything I could not explain

