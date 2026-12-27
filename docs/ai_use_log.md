# AI use and contribution log

For every time an AI tool was used: date, who, tool and version, what for, and how it was checked.

|Date|Member|Tool|What it was used for|How we checked it|
|-|-|-|-|-|
|17 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the windowing and feature code, its tests, the preprocessing and counts scripts, and the invalid-window limits, then fixing the review comments (issue #15)|All tests pass, including one for each invalid-window rule; ran on the real WESAD data for all 15 participants; checked window and rejection counts per class; Jeff reproduced the counts and the rejection rates in his review|
|25 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the leave-one-subject-out run script and its tests, the leakage checks document and tests, the evaluation README, and the results text for the report; adding the B3 per-window file, the B2 threshold and the run record after review (issue #17)|Tests pass; reran on the real WESAD data; Jeff recomputed the summary from the per-person rows and reproduced the run on his computer|


| 2026-12-23 | princess sarah Atafiri | Claude Sonnet 5.5 (claude-sonnet-5-5), claude.ai chat | Drafting docs/datasheet.md and docs/system_card.md (issue #19) from the handbook fields, docs/window_counts.md, docs/decision_log.md and src/stress_agent/features.py | Compared the per-person and total window counts with docs/window_counts.md, checked the invalid-window rules and thresholds against src/stress_agent/features.py and docs/decision_log.md, and read both files, rewording anything I could not explain.|
| 2026-12-24 | Princess sarah Atafiri| Claude Sonnet 5.5 (claude-sonnet-5-5), claude.ai chat | Revising both files after team review (Template C fields, B2/B3 details, shortening) | Went through each of the reviewer's six comments against the updated files. Checked that B2 and B3 descriptions match the team's baseline details, that "hold-back" is spelled consistently, that the card is within two pages, and that the download date matches in both documents. |

