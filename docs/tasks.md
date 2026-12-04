# Task plan by person and deadline (Team AI Empire)

Official dates are from the DCIT 313 handbook for Milestones 3, 4 and the final. Our own dates are earlier, so there is time to review before we submit. For Milestone 2, confirm the official date and the file name on Sakai.
Tick **Done** (change `[ ]` to `[x]`) in a pull request, and add a line to `docs/weekly_log.md`.

| Role | Member |
|---|---|
| R1 Problem and Ethics Lead | Princess Sarah Atafiri |
| R2 Data and Evaluation Lead | Ibrahim Hidayat |
| R3 Agent and System Lead | Jeffery Anyimah Kwasi |
| R4 Software and Testing Lead | Shamoon Nyarko Asare |
| R5 Research and Reporting Lead | Wendy Addai |

## Every week
- One short team meeting (15 to 20 minutes). Day and time: ____________
- Every decision goes in `docs/decision_log.md`. Every AI-tool use goes in `docs/ai_use_log.md`.
- Never push to `main`. Use a branch and a pull request, and a different member reviews. Take turns as reviewer.

---

## Milestone 2: Proposal and design
Sections are drafted. Target dates below are the team's own. Confirm the official due date on Sakai.

| Our date | Role | Name | Task | Done |
|---|---|---|---|---|
| Done | R3 | Jeffery | Agent design, two diagrams and the integration plan, merged | [x] |
| Fri 4 Dec | R3 | Jeffery | Add the short evaluation section (`04_evaluation_protocol.md`) and the S2 data-access screenshot to the repo | [ ] |
| Fri 4 Dec | R1 | Princess | Finish the problem and ethics section and get it merged. Confirm k = 3 and n = 5 for the repeated-stress rule | [ ] |
| Fri 4 Dec | R2 | Ibrahim | Finish the dataset and evaluation document and get it merged | [ ] |
| Fri 4 Dec | R4 | Shamoon | Confirm the software documents are merged, `pytest` passes, and the README setup works from a fresh clone | [ ] |
| Fri 4 Dec | R5 | Wendy | Check Schmidt's page numbers (400 to 408) on the DOI page. Merge the reference lists into one | [ ] |
| Fri 4 Dec | All | Everyone | Say "final" in the group chat for your own section. After that, only Wendy edits it | [ ] |
| Mon 7 Dec | R5 | Wendy | Assemble the 3 to 5 page report from the short versions, with the two figures and the screenshot | [ ] |
| Tue 8 Dec | All | Everyone | Read the whole report and check your own part | [ ] |
| Wed 9 Dec | All | Everyone | Submit, with the repository link (or earlier if Sakai asks) | [ ] |

## Milestone 3: Baseline and test set. Official deadline: Thu 17 Dec 2026

| Our date | Role | Name | Task | Done |
|---|---|---|---|---|
| Mon 7 Dec | R2 | Ibrahim | Load all 15 people. Cut the wrist signals into windows and label each window stress or not stress. Report the counts per person | [ ] |
| Mon 7 Dec | R3 | Jeffery | Update `policy.py` and `context_sim.py` to the action names and fields in the documents. Remove the 0.7 default | [ ] |
| Wed 9 Dec | R3 | Jeffery | Build the three baselines (majority class, one-sensor rule, logistic regression). Each one must give a probability of stress | [ ] |
| Fri 11 Dec | R2 | Ibrahim | Run leave-one-subject-out. Freeze the test list (person IDs and window IDs). Write down the leakage checks | [ ] |
| Fri 11 Dec | R4 | Shamoon | Make one command run the baselines and write the results table. Add tests for the split and the labels | [ ] |
| Fri 11 Dec | R1 | Princess | Update the datasheet (source, terms, limits) and start the system card | [ ] |
| Fri 11 Dec | R1 | Princess | Ask the lecturer to approve a classroom or expert review for Milestone 4. Record the answer in `docs/decision_log.md` | [ ] |
| Mon 14 Dec | R5 | Wendy | Collect at least five logged failures with Ibrahim. Check that the weekly log is up to date | [ ] |
| Mon 14 Dec | All | Everyone | Team review of everything. Run it once on a second person's computer | [ ] |
| Thu 17 Dec | All | Everyone | Submit | [ ] |

## Milestone 4: Working prototype. Official deadline: Fri 8 Jan 2027 (upload online)
No in-person session on Thu 7 Jan (Constitution Day).

| Our date | Role | Name | Task | Done |
|---|---|---|---|---|
| Mon 28 Dec | R3 | Jeffery | Finish the full agent loop: observe, predict, decide, act, log. Add the confidence threshold and the simulated context | [ ] |
| Mon 4 Jan | R2 | Ibrahim | Run P-A and P-B against B3 and the random control R on the same test people. Produce the tables and the cost table | [ ] |
| Mon 4 Jan | R1 | Princess | Prepare the safety demo (hold back and refer cases) and the list of unresolved problems. Get the university support contact details for the referral text | [ ] |
| Mon 4 Jan | R5 | Wendy | Write the improvement log and the review log from the lecturer-approved classroom or expert review (approved procedures only; the agent's own simulated feedback is not a substitute) | [ ] |
| Tue 5 Jan | R4 | Shamoon | Write at least five unit and edge-case tests. Trace three cases (normal, unclear, failure). Record the 3 to 5 minute demo | [ ] |
| Wed 6 Jan | All | Everyone | Team review online. Fix problems | [ ] |
| Fri 8 Jan | All | Everyone | Upload | [ ] |

## Final: demonstration, report and viva. Official deadline: Thu 14 Jan 2027 (viva by Fri 15 Jan)

| Our date | Role | Name | Task | Done |
|---|---|---|---|---|
| Mon 11 Jan | R5 | Wendy | Draft the report (10 to 14 pages). Include the reference list and the contribution statement | [ ] |
| Mon 11 Jan | R2 | Ibrahim | Final result tables and error analysis | [ ] |
| Mon 11 Jan | R3 | Jeffery | Final architecture figure and three traced cases | [ ] |
| Mon 11 Jan | R1 | Princess | Final system card and datasheet. Check that the ethics and limits are stated honestly | [ ] |
| Tue 12 Jan | R4 | Shamoon | Clean repository snapshot (zip). Check that every results table comes from a script. Record the 5 to 8 minute demo | [ ] |
| Tue 12 and Wed 13 Jan | All | Everyone | Viva practice. Each person explains the problem, their own part, and one real result or failure | [ ] |
| Wed 13 Jan | R5 | Wendy | Final report check | [ ] |
| Thu 14 Jan | All | Everyone | Submit and demo | [ ] |
