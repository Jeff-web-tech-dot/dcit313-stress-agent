# Decision log

Write every team decision here with the date and the reason.

|Date|Decision|Reason|Decided by|
|-|-|-|-|
||Stress (label 2) vs not stress (labels 1, 3, 4); labels 0 and 5-7 dropped|Simple two-class problem||
||Wrist device only (BVP, EDA, TEMP, ACC)|A student could wear it every day||
||Leave-one-subject-out testing|Test person is never seen in training||
|2026-12-17|A window is invalid if ACC magnitude SD is above 0.20 g, there are fewer than 40 usable beat intervals per minute, BVP or EDA is flat, or values are missing|Movement and weak pulse signals make features unreliable. Fixed before any model was trained. It rejected 5.5% to 6.3% of stress windows and under 1% of not-stress windows||



