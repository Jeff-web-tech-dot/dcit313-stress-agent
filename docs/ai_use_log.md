# AI use and contribution log

For every time an AI tool was used: date, who, tool and version, what for, and how it was checked.

|Date|Member|Tool|What it was used for|How we checked it|
|-|-|-|-|-|
|17 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the windowing and feature code, its tests, the preprocessing and counts scripts, and the invalid-window limits, then fixing the review comments (issue #15)|All tests pass, including one for each invalid-window rule; ran on the real WESAD data for all 15 participants; checked window and rejection counts per class; Jeff reproduced the counts and the rejection rates in his review|
|23 Dec 2026|Ibrahim Hidayat|Claude (Claude Sonnet 5.5)|Writing the script that freezes the test list and its test (issue #17)|Test passes; list counts match window_counts.md; Jeff checked the counts and ran --check on his computer|



