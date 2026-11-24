# AI Use Log

One entry per Claude Code session. Add new entries at the end.

## 2026-11-02 — jeskjongstra (@jeskjongstra)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Milestone 1 repository setup (Step 2 and Step 4 of the team repository guide).

**What I asked:**

1. Clone `yxf9tv/comm4259-project-team5` into my project folder and show me the files.
2. Read the team repository guide PDF, check what I still had to do, and do it.
3. Add this entry to the AI use log.

**What Claude Code did:**

- Downloaded the repository into the existing project folder and listed the files.
- Compared the repository with the guide and found that my remaining step was Step 4.
- Added my line under `## Team` in `README.md`, committed only that file, and pushed it to `main` (commit `334d31a`).
- Listed open items for the team: analyticsli is missing from the collaborators, two members still need their Team lines, and the Step 3 folders (`data/prepared`, `dashboard`, `ai_sessions`) are missing.
- Created this log file.

**What I checked or decided myself:** I chose my role (dashboard) and the name for my README line. I left the Step 3 folder fixes to the teammate who did Step 3.

## 2026-11-02 (same session, continued) — jeskjongstra (@jeskjongstra)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Part 2 of the team repository guide (Steps 6, 7, and 8).

**What I asked:**

1. Push the AI use log to `main`.
2. Create my branch for Part 2.
3. Do Step 7 and add the Git rules to `CLAUDE.md`.
4. Update my branch.
5. Add this entry to the AI use log.

**What Claude Code did:**

- Pushed the AI use log to `main` (commit `2d77a9a`).
- Created my branch `jeskjongstra` from the latest `main` and pushed it to GitHub (Step 6).
- Created `CLAUDE.md` with the Git rules from the guide, committed only that file on my branch (commit `ddfce8a`), and opened pull request #1 into `main` (Step 7).
- Updated my branch from `main` (Step 8). Nothing was new, because pull request #1 has not been merged yet.
- Added this entry on my branch, so it reaches `main` through pull request #1.

**What I checked or decided myself:** I asked for the log to be pushed and for each Part 2 step. Claude Code named my branch after my GitHub username. Pull request #1 still needs a review and merge from a teammate.

## 2026-11-02 (same session, continued) — jeskjongstra (@jeskjongstra)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Update our roles in the README team list.

**What I asked:**

1. Add the dashboard walkthrough video to my line and to Angela's line in `README.md`.
2. Add this entry to the AI use log.

**What Claude Code did:**

- Added "walkthrough video of the dashboard" to my line and Angela's line under `## Team` in `README.md`.
- Found that my editor had re-spaced the Folders table in `README.md`, and undid that so the commit changed only the Team lines.
- Committed `README.md` on my branch (commit `0b259af`) and pushed it, which added it to pull request #1.
- Added this entry on my branch.

**What I checked or decided myself:** I chose the new roles and chose to commit only the Team lines. I still need to tell Angela that her line changed.

## 2026-11-23 — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Evidence and code for the Section c data preparation decisions in `notebooks/Project_Analysis.ipynb`.

**What I asked:**

1. What dropping rows with missing data would cost (rows, class mix, regions).
2. Options for `construction_year`, latitude/longitude, `amount_tsh`, and the other table rows.
3. What a 2-class target would change.
4. Code changes to match the team's table, a test with and without `lga`, and a separate record of the decisions.

**What Claude Code did:**

- Computed evidence: rows lost per drop option, class mix, regions affected, and missing-data overlap. It found that `construction_year` = 0 covers all rows of 4 regions, and that placeholder coordinates occur only in Shinyanga and Mwanza.
- Did not write the decision table. The team wrote it.
- Changed `PREP_OPTIONS` and `prepare()`: 2-class target (`functional` / `needs crew`), dropped rows with placeholder coordinates or missing `public_meeting` / `permit` / `scheme_management` before the split, set `population` = 0 and `gps_height` = 0 to missing with a flag, and added a `use_lga` option.
- Ran the notebook with and without `lga` (random forest CV macro F1 0.8212 vs 0.8206).
- Created `data/PREPARATION_DECISIONS.md`. It holds the team's table word for word, the code settings, the results, and the open items.

**What I checked or decided myself:** The team wrote every row of the decision table and chose the 2-class target and the row drops. The `lga` decision, the threshold, the cost matrix, and the redundant-columns row are still open for the team.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Test the model without features that are known only after an inspector's visit.

**What I asked:**

1. Run the model without the visit-only features.
2. Add an option for them to the notebook and commit.

**What Claude Code did:**

- Ran two copies of the notebook. Without `quantity`, the random forest CV macro F1 was 0.7888. Without `quantity`, `water_quality` and `payment_type`, it was 0.7802. With all features, it was 0.8212.
- Added `exclude_visit_only` (default `False`) and `VISIT_ONLY_FEATURES` to Section c, and checked that both settings reproduce the test results.
- Added the results to `data/PREPARATION_DECISIONS.md`.

**What I checked or decided myself:** The team still decides which features count as visit-only and whether to turn the option on.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Research for the cost matrix, the baseline and the threshold.

**What I asked:**

1. Research values for `COST_MATRIX` and `BASELINE_FP`.
2. Whether the threshold should be 0.35, and how to justify 0.25.
3. Store the sources and the decisions in the repository and in a markdown cell under the cost matrix.

**What Claude Code did:**

- Searched the web for repair costs, downtime and inspection practice. It found no per-visit crew cost for Tanzania, and it listed multi-country anchors with sources.
- Created `reports/EVALUATION_DECISIONS.md` with the evidence, the sources, the threshold results and the limits.
- Added a markdown cell "Evidence for the cost matrix" under `COST_MATRIX` in Section a.
- Set `CHOSEN_THRESHOLD = 0.25` and `BASELINE_FP` (inspect every pump: 5,358 working pumps in the test set), and added a baseline cost to the expected-cost check. Re-ran the notebook: recall 0.9475, unnecessary visits 2,506 vs 5,358.
- Did not set the `COST_MATRIX` values or write the findings section.

**What I checked or decided myself:** The team chose the baseline (inspect every pump) and the threshold (0.25). The team still sets the `COST_MATRIX` values and the currency, and writes the findings.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Draft the "Findings and business translation" section (Section e).

**Policy change:** The professor changed the course rule. AI may now be used anywhere in the project if the team is fully transparent about it. Before this change, the findings cell was marked "team, no AI", and Claude Code declined to write it.

**What I asked:**

1. Write the findings and business translation, and present the team as consultants.
2. Give the text as markdown with the tables intact.

**What Claude Code did:**

- Drafted the findings section from the notebook results: macro F1 0.82, recall 0.9475 at threshold 0.25, 2,506 vs 5,358 unnecessary visits (53% fewer), the version without visit-only features, the limits and the next steps.
- Removed the old TODO placeholder cell after I pasted the text into a new cell.

**What I checked or decided myself:** I pasted the draft into the notebook. The cell is labeled "Drafted with Claude Code and reviewed by Team 5". The expected-cost row stays "Pending" until the team sets `COST_MATRIX`.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Set the cost matrix and the final threshold.

**What I asked:**

1. What numbers to use for the cost matrix.
2. Go with the recommendation (threshold 0.15) and commit.

**What Claude Code did:**

- Proposed `COST_MATRIX` in USD: `TP` 82, `FP` 20, `FN` 307, `TN` 0. `FP` (USD 20 per trip) and the value of a person-day without water (USD 0.05) are its assumptions. The repair cost (USD 62) and the downtime (about 30 days, 150 people) come from the sources and the data.
- Ran an expected-cost sweep for several person-day values. With the chosen costs, 0.15 had the lowest expected cost.
- Found and corrected its own earlier error: it had said 0.25 is best when a miss costs "at least" 3 times a wasted visit. 0.25 is best only at exactly 3 times.
- Fixed `TP` and `FP` in the notebook, which I had entered in swapped order (`TP` 20, `FP` 82).
- Set `CHOSEN_THRESHOLD = 0.15`, updated the findings cell, the evidence cell and `reports/EVALUATION_DECISIONS.md` (with a sensitivity table), and re-ran the notebook. Result at 0.15: recall 0.9841, 3,651 vs 5,358 unnecessary visits (32% fewer), expected cost USD 444,671 vs 463,286. All four criteria met.

**What I checked or decided myself:** I approved the cost values and the threshold 0.15. The team should replace the two assumptions with Ministry or RUWASA figures.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Update the Business Understanding section (Section a) to match the team's decisions.

**What I asked:** Update the business write-up.

**What Claude Code did:**

- Rewrote Section a: the client (Ministry of Water / RUWASA), the 2-class objective, the change from the proposal, the success criteria adapted to 2 classes, the baseline (inspect every pump), the dispatch rule with threshold 0.15, and pointers to the cost evidence. It removed the outdated "TODO (team, no AI)" note in that section.
- Put back the line "Drafted with Claude Code and reviewed by Team 5" at the top of the findings cell. The line was missing from the committed version.

**What I checked or decided myself:** I approved the update. The professor must still approve the change from 3 classes to 2.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Add the budget view and reframe the business result.

**What I asked:**

1. Why the saving is only about USD 18,600, and how a higher threshold changes things.
2. Add the budget table, add it to the business write-up, and push.
3. Remove the "with Claude Code" labels from the notebook cells. This log stays the full record of AI use.

**What Claude Code did:**

- Explained that repairs are most of the cost and that a perfect model could save only USD 107,160. Showed that higher thresholds raise the expected cost (0.25: USD 457,546; 0.50: USD 611,771).
- Added a budget view cell to Section e: rank pumps by P(needs crew), visit the top 25%, 40% or 50%, and compare with a random choice. At 40%, the model finds 1,525 more broken pumps (about 6.9 million person-days restored).
- Added the budget question to Section a and made it the main result in the findings. Added the limit that random choice is an upper-bound stand-in for the ad hoc process.
- Removed the four "Claude Code" labels from the notebook cells (Section a, the cost matrix comment, the evidence cell and the findings cell).
- Updated `reports/EVALUATION_DECISIONS.md` and re-ran the notebook with no errors.

**What I checked or decided myself:** I chose the budget framing as the main result and asked for the labels to be removed from the notebook.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5), with one Claude Code research subagent

**Purpose:** Build the trip cost from real parts, and run the budget view on all modelled pumps.

**What I asked:**

1. Whether scaling to all pumps changes the 80/20 split (it does not).
2. Factor gas, wages and equipment into the trip cost, instead of the assumed USD 20.
3. Do both and push.

**What Claude Code did:**

- A research subagent searched for Tanzanian fuel prices (EWURA), public wages and per diems, vehicle type, toolkit prices, the exchange rate and cross-checks (SNV and Whave, Uganda). It built a trip cost of USD 7 (low), 39 (central) and 268 (high), and marked which inputs were read on the source and which are assumptions. Distance (70 km) is the weakest input.
- Explained that repair parts belong in `TP` and `FN` only, not in the trip cost.
- Set `COST_MATRIX` to `TP` 101, `FP` 39, `FN` 326, `TN` 0. The expected-cost sweep then chose threshold 0.25 (saving USD 59,928, 9.3%, against inspecting every pump).
- Added out-of-fold predictions for all 48,504 modelled pumps to the budget view. At a 40% budget, the model finds 7,681 more broken pumps than a random choice. The 80/20 split and the test metrics did not change.
- Updated Section a, the evidence cell (trip cost table and sources 8–12), the findings and `reports/EVALUATION_DECISIONS.md` (sensitivity table, sources 8–15). Re-ran the notebook with no errors.

**What I checked or decided myself:** I approved the researched trip cost and the threshold that follows from it. The team should replace the distance and technician pay with RUWASA figures if possible, and check sources 8–15 in the originals before the presentation.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Make sure every decision and assumption is recorded.

**What I asked:** Make sure all of the decisions and assumptions are recorded.

**What Claude Code did:**

- Checked the notebook code (`PREP_OPTIONS`, `DROP_COLUMNS`, the model grids and the best settings, the cost matrix, the threshold, the budget view) and the decision files.
- Created `DECISIONS_AND_ASSUMPTIONS.md`: one register with 53 items in business framing, data preparation, modelling, and costs and threshold. Each item is marked as a decision, an assumption, sourced or open, with its basis and the file that holds the detail. It also lists which results depend on which assumptions, and the open items.
- Recorded items that were only in the code before: the model settings, the split and seed, the missing-value handling, the budget levels, the 30-day downtime choice, and the unsourced USD 0.05 value per person-day.
- Stated the rule for the 18.3% of pumps the model cannot score in `data/PREPARATION_DECISIONS.md`, and linked the register from `README.md`.

**What I checked or decided myself:** I asked for the record. The open items in the register still need team decisions.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Split the open items into two phases.

**What I asked:** The team will contact Tanzania only after the class presentation and the professor's approval, so most of the remaining to-do items can wait.

**What Claude Code did:** Split the open items in `DECISIONS_AND_ASSUMPTIONS.md` and the next steps in the findings cell into "before the class presentation" and "before contacting the Ministry". It did not delete any item. The Ministry-dependent assumptions stay in the limits of the findings.

**What I checked or decided myself:** I decided the timing: no contact with the Ministry before the professor's approval.

## 2026-11-23 (same session, continued) — Braden Cruz (@yxf9tv)

**Tool:** Claude Code (Claude Opus 5.5)

**Purpose:** Record the professor's approval of the 2-class target.

**What I asked:** I reported that the professor already approved collapsing the target to 2 classes.

**What Claude Code did:** Marked the approval as done in `DECISIONS_AND_ASSUMPTIONS.md` (item B3), `data/PREPARATION_DECISIONS.md` and Section a. At my request, it removed the "Next steps" section from the findings cell. The open items stay in `DECISIONS_AND_ASSUMPTIONS.md`, section 6.

**What I checked or decided myself:** The approval came from the professor. I reported it.


## 2026-11-23 — Angela (@ang25x)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code

**Purpose:** Adapt the course dashboard template (Streamlit) to our project data, and review my teammate's latest changes.

**What I asked:**

1. Read `notebooks/Project_Analysis.ipynb`, `notebooks/analysis.ipynb` and `data/prepared/water_pumps_prepared.csv`, and tell me how to adjust the dashboard template code to our project.
2. Explain each suggested change, and give the complete code to write and the reason for it.
3. Help me fix the errors VS Code showed in `dashboard/app.py`, and get the app running locally.
4. Explain how to make my own branch and push to it.
5. After I pulled the latest `main`, tell me what changed, and read the updated decision files.
6. Draft this entry.

**What Claude Code did:**

- Read both notebooks, the prepared CSV, `data/PREPARATION_DECISIONS.md` and `reports/EVALUATION_DECISIONS.md`. Listed the changes the template needs, in its ADAPT order: data file and seed (42), target `status_group` with positive class `needs crew`, EDA, data preparation steps that match the team's decisions, models and threshold that match the notebook, and the cost-benefit tab.
- Explained each change line by line. Found that the template's default target would have been `pump_age` (the last column), and that its default missing-value rule would have dropped about a third of the rows.
- Read the VS Code error list for `dashboard/app.py` (only with my approval). Found an unclosed parenthesis on line 155 that caused both errors. I fixed the line myself.
- Explained that the app must be a `.py` file run with `streamlit run`, not a notebook, and where to save it (`dashboard/app.py`).
- Explained branches, and that a pushed branch is visible to teammates. Ran `git switch main` with my approval. I stopped the rest of the branch steps, so nothing was committed or pushed.
- After my pull, listed the 13 new commits and the changed files, and read the notebook and decision-file changes (cost matrix TP 101 / FP 39 / FN 326 / TN 0, threshold 0.25, budget view, professor approval of 2 classes). Found that the template's cost tab would reject the team's TP value of +101, because the template only allows 0 or a negative number for TP.
- Created two memory files without asking me first. Deleted them when I asked.

**What I checked or decided myself:** I made all the code changes in `dashboard/app.py` myself (ADAPT 1–3), and ran and checked the app. I decided to keep the dashboard local for now, without committing or pushing, because a teammate was still changing the notebooks. I asked Claude Code to ask for approval before every action and to show complete code without shorthand. The remaining ADAPT steps (4–7) are not done yet. 


## 2026-11-23 (same session, continued) — Angela (@ang25x)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code

**Purpose:** Finish adapting the dashboard (ADAPT 4–7), add a budget view and a priority list, update `requirements.txt`, and open a pull request.

**What I asked:**

1. Check that my ADAPT 1–3 changes were complete, then give ADAPT 4–7 as complete code with the reason for each line.
2. Explain why the scatter plot looked the same when I swapped the axes, and whether small differences from the notebook's random forest are acceptable.
3. Add the team's budget view to Tab 5.
4. Delete the template's recommendation section and rename Tab 5 to "Cost-Benefit and Budget View".
5. Explain how the budget view ranks pumps, add a priority list of pumps in visit order, and state its limits clearly.
6. Say whether the dashboard meets the rubric line for the dashboard.
7. Add the missing packages to `requirements.txt`, and walk me through creating my branch and the pull request.

**What Claude Code did:**

- Read `dashboard/app.py` (only with my approval) and confirmed that ADAPT 1–3 were complete.
- ADAPT 4 (EDA): removed `id` from the plot choices, drew the scatter plot on a sample of 5,000 pumps, and added a chart of the share of pumps that need a crew by category.
- ADAPT 5 (Preparation): added the team's missing-value rule (median + missing flag, fit on the training data only) as the default, dropped `id` by default, added checkboxes for the open decisions `lga` (D11) and visit-only features (D12), added notes on what the notebook already did, and moved the median fill into the model pipeline (`SimpleImputer`).
- ADAPT 6 (Model Playground): put the team's four models first with the notebook's settings, set seed 42 and the 80/20 stratified split, made GridSearchCV select by macro F1 with stratified folds, added a threshold slider (default 0.25), and added macro F1 to the results.
- Compared my random forest run with the notebook. Same 9,701 test pumps. TP 4,108 / FP 2,514 / FN 235 / TN 2,844 vs the notebook's 4,115 / 2,506 / 228 / 2,852. Explained that the small gap comes from a different column order (get_dummies vs OneHotEncoder), not from run-to-run randomness.
- ADAPT 7 (Cost-Benefit): set the team's cost matrix as the default (TP 101, FP 39, FN 326, TN 0), removed the template check that rejected a positive TP, renamed the baselines, and added recall, wasted-visit reduction and saving columns.
- Added the budget view (the notebook's `budget_table` logic, on the test pumps) and a priority list of test pumps ranked by risk, with a warning box stating its two limits: only the test pumps are ranked, and it is a demonstration, not a list for real crews (D18).
- Gave the code to delete the recommendation section and rename Tab 5.
- Proposed formatting all table numbers with commas. I decided not to do it.
- Assessed the rubric line. It is met, provided the app is in the repo and `requirements.txt` lists the packages. 
- Read `requirements.txt` and gave the three lines to add (`streamlit==1.58.0`, `altair==6.0.0`, `seaborn==0.13.2`, my installed versions). Noted that the file pins pandas 2.2.3, while the notebook and my computer use pandas 3.x.
- Explained each git step before I ran it, and drafted the commit message and the pull request description.

**What I checked or decided myself:** I made every code change in `dashboard/app.py` and `requirements.txt` myself, and ran each git command myself (`git status`, `git pull`, `git switch -c angela`, `git add dashboard/app.py requirements.txt`, `git commit`, `git push -u origin angela`). I chose to add the budget view and the priority list, to delete the recommendation section (Task B5 belongs to the homework, not to this project), and not to add comma formatting. I opened the pull request into `main`. A teammate reviews and merges it.
