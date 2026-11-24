# Decisions and Assumptions Register

This file lists every decision and assumption behind the model and its results in one place.
Each row points to the file that holds the evidence.

- **Recorded:** 2026-11-23. Checked against the code in `notebooks/Project_Analysis.ipynb` on this date.
- **Detail files:** `data/PREPARATION_DECISIONS.md` (data preparation), `reports/EVALUATION_DECISIONS.md` (costs, threshold, budget view), `data/DATA_DICTIONARY.md` (columns), `AI_USE_LOG.md` (AI use).
- **Authorship:** the team made or approved each decision. Claude Code proposed many of them and did the research and the calculations (see `AI_USE_LOG.md`). The professor allows AI use in the project if the team is fully transparent about it.
- **Rule:** when a decision or an assumption changes, update the notebook, the detail file and this register together.

**Types:**
- **Decision:** the team chose this option over another one.
- **Assumption:** a value or a belief that no source fully supports. The results depend on it.
- **Open:** not decided yet.

## 1. Business framing

| ID | Type | Item | Value | Basis | Detail |
|---|---|---|---|---|---|
| B1 | Decision | Client | Tanzanian Ministry of Water and RUWASA | The team plans to present the project to the Tanzanian government | Notebook Section a |
| B2 | Decision | Target | 2 classes: `functional` vs `needs crew` (= `functional needs repair` + `non functional`) | Both non-functional classes lead to the same action: send a crew | `PREPARATION_DECISIONS.md` |
| B3 | Decision | Professor approval of the change to 2 classes | Approved (recorded 2026-11-23, as reported by Braden Cruz) | The proposal (2026-10-16) named 3 classes | Section a |
| B4 | Decision | Positive class | A pump that needs a crew | Dispatch view | Section a |
| B5 | Decision | Main business measure | Budget view: extra broken pumps found compared with a random choice, for the same number of visits | The Ministry cannot afford to inspect every pump | `EVALUATION_DECISIONS.md` |
| B6 | Decision | Baseline for the cost and the "unnecessary dispatches" criteria | Inspect every pump | Simple and measurable. No data on the current process was available. | `EVALUATION_DECISIONS.md` |
| B7 | Assumption | A random choice stands in for the current ad hoc process | Random selection of the same number of pumps | No Ministry inspection records available. The real process is probably better than random, so the gains are an upper bound. | `EVALUATION_DECISIONS.md` |
| B8 | Decision | Success criteria | Recall > 85%, macro F1 > 0.75, ≥ 25% fewer unnecessary dispatches, expected cost below the baseline, more broken pumps found than a random choice | From the proposal, adapted to 2 classes. The last one was added by the team. | Section a |
| B9 | Decision | Budget levels shown | 25%, 40% and 50% of pumps | Illustrative. The Ministry's real budget is not known. | `BUDGET_SHARES` in Section e |

## 2. Data preparation

| ID | Type | Item | Value | Basis | Detail |
|---|---|---|---|---|---|
| D1 | Decision | `construction_year` = 0 | Set to missing, with a missing flag | Dropping would remove whole regions (100% zero in Mbeya, Dodoma, Kagera, Tabora) | `PREPARATION_DECISIONS.md` |
| D2 | Decision | Placeholder coordinates (`longitude` = 0) | Drop the rows (1,812) | Under 2 classes, the loss of needing-crew pumps is small (3.5%) | `PREPARATION_DECISIONS.md` |
| D3 | Decision | `amount_tsh` = 0 | Keep as 0 | Strong link with the target (52.7% needs crew vs 29.3%) | `PREPARATION_DECISIONS.md` |
| D4 | Decision | `population` = 0 | Set to missing, with a flag | Same treatment as `construction_year` | `PREPARATION_DECISIONS.md` |
| D5 | Decision | `gps_height` = 0 | Set to missing, with a flag | Zero is a placeholder value: 96.3% of these rows also have `construction_year` = 0 | `PREPARATION_DECISIONS.md`; notebook decision table |
| D6 | Decision | Missing `public_meeting`, `permit`, `scheme_management` | Drop the rows | Team decision table | `PREPARATION_DECISIONS.md` |
| D7 | Decision | Effect of D2 + D6 | 59,400 → 48,504 rows (18.3% dropped) | — | `PREPARATION_DECISIONS.md` |
| D8 | Decision | Pumps the model cannot score | The 18.3% dropped in D7. Inspect them under the current process. | The model did not train on them | Findings, limits |
| D9 | Decision | Dropped columns | `recorded_by`, `quantity_group`, `extraction_type`, `extraction_type_class`, `management_group`, `payment`, `quality_group`, `source_type`, `source_class`, `waterpoint_type_group`, `region_code`, `district_code`, `funder`, `installer`, `wpt_name`, `subvillage`, `ward`, `scheme_name`, `num_private` | Duplicates, identifiers or a constant | `DATA_DICTIONARY.md`; `DROP_COLUMNS` in Section c |
| D10 | Decision | Notebook decision-table row for redundant columns | Filled (2026-11-23): drop the columns in D9 that repeat another column, plus `recorded_by` and `num_private` | `quantity_group` = `quantity` and `payment` = `payment_type` one to one; the others are coarser or finer copies; `recorded_by` is constant; `num_private` is 0 for 98.7% of rows | Notebook Section c |
| D11 | Decision | `lga` | Keep (`use_lga = True`; decided 2026-11-23). The table now says keep. | Test: CV macro F1 0.8212 kept vs 0.8206 dropped | `PREPARATION_DECISIONS.md` |
| D12 | Decision | Visit-only features (`quantity`, `water_quality`, `payment_type`) | Keep them in the main version (`exclude_visit_only = False`; decided 2026-11-23). The version without them is the cautious option. | They may be known only after a visit. Both versions are reported. Confirm with the Ministry (Phase 2). | `PREPARATION_DECISIONS.md` |
| D13 | Decision | `installer` and `funder` | Not used (`use_installer = False`; both in D9) | `DATA_DICTIONARY.md` drops them. The proposal named `installer`. The team planned tests of both; they are not run yet. | Section c |
| D14 | Decision | Missing categorical values | Own level `missing` | Missingness can carry signal | `PREP_OPTIONS['categorical_missing']` |
| D15 | Decision | Missing numeric values | Median fill + missing flag, fitted on training folds only | Avoids leakage from the test set | Section d pipeline |
| D16 | Decision | Date features | `recorded_year`, `recorded_month`, `pump_age` = recorded year − construction year (negative ages set to missing) | Team decision table | Section c |
| D17 | Decision | Categorical encoding | One-hot, unknown levels ignored | Team decision table | Section d |
| D18 | Assumption | The data still describes today's pumps | Records from 2011–2013 (31 rows from 2002–2004) | Not tested. Retrain on current Ministry records before use. | Findings, limits |

## 3. Modelling

| ID | Type | Item | Value | Basis | Detail |
|---|---|---|---|---|---|
| M1 | Decision | Train/test split | 80/20, stratified on the target, seed 42 | Keeps the class mix | Section d |
| M2 | Decision | Validation | 5-fold stratified CV on the training set | Proposal | Section d |
| M3 | Decision | Models compared | Logistic regression, decision tree, random forest, gradient boosting, each with a small grid | Course scope | Section d |
| M4 | Decision | Selection metric | Best CV macro F1 (refit on macro F1) | Proposal criterion | Section d |
| M5 | Decision | Final model | Random forest: 200 trees, `max_depth` 20, `min_samples_leaf` 1, `class_weight` `balanced_subsample` | Best CV macro F1 (0.8212) | `reports/model_comparison.csv` |
| M6 | Assumption | The model's probabilities are good enough to rank pumps | AUC 0.91. The probabilities are not calibrated. | The threshold is chosen from the expected cost, not from the probability formula | `EVALUATION_DECISIONS.md` |
| M7 | Decision | Budget view on all pumps | Out-of-fold predictions: the M5 settings refit in 5-fold CV on all 48,504 rows | Real counts for every pump without changing M1 | `EVALUATION_DECISIONS.md` |

## 4. Costs and threshold

| ID | Type | Item | Value | Basis | Detail |
|---|---|---|---|---|---|
| C1 | Decision | Currency | USD in the notebook. For the government version, convert at 2,640.44 TZS/USD (week to 6 Nov 2026). | Sources use USD. The Ministry budgets in TZS. | `EVALUATION_DECISIONS.md` |
| C2 | Decision | Cost matrix | `TP` 101, `FP` 39, `FN` 326, `TN` 0 (USD) | Built from C3–C6 | Notebook `COST_MATRIX` |
| C3 | Decision | Trip cost | USD 39 (central; range 7–268) | Built from fuel, vehicle, wages and tools | `EVALUATION_DECISIONS.md`, trip cost table |
| C3a | Sourced | Fuel price | 4,172 TZS/L petrol (Dodoma) | EWURA, Nov 2026 | Source [8] |
| C3b | Assumption | Fuel use | 3.5 L/100 km (motorcycle on rough roads) | Manufacturer figure is about 1.5 L/100 km on good roads | — |
| C3c | Assumption | Vehicle running cost | 150 TZS/km (motorcycle) | No source found | — |
| C3d | Assumption | Round-trip distance | 70 km | From the average district size. **The weakest input.** | — |
| C3e | Assumption | Crew and pay | 2 technicians, 1 day, 0.9 M TZS/month, 22 working days | Public minimum wage is 0.5 M TZS/month [9]. Technician grades are from a forum post. | Source [9] |
| C3f | Assumption | Tools | About TZS 1,320 per trip | Toolkit price from a search summary; working life assumed | Source [14] |
| C3g | Decision | Count the technicians' time in the trip cost | Yes. Cash-only cost would be about USD 8. | A crew day spent on a working pump is not spent on a broken one | `EVALUATION_DECISIONS.md` |
| C4 | Sourced | Repair cost | USD 62 per repair | Multi-country average, not Tanzania only | Source [2] |
| C5 | Decision | Repair cost only in `TP` and `FN` | Not in `FP` | A working pump needs no parts. Adding it to `FP` counts it twice. | `EVALUATION_DECISIONS.md` |
| C6 | Assumption | Downtime cost of a missed pump | USD 225 = 150 people × 30 days × USD 0.05 | See C6a–C6c | `EVALUATION_DECISIONS.md` |
| C6a | Assumption | People per pump | 150 | Median `population` in this data (rows > 0). 36% of rows have 0. | Notebook Section b |
| C6b | Assumption | Extra days without water for a missed pump | 30 | Kenya: 13 days (pay-as-you-fetch) to 35–36 days (flat or ad hoc fees) [3]. 30 is a round value near the ad hoc case. Not Tanzania data. | Source [3] |
| C6c | Assumption | Value of one person-day without water | USD 0.05 | **No source.** A team judgment. The results depend on it: see the sensitivity table. | `EVALUATION_DECISIONS.md` |
| C7 | Decision | Threshold | 0.25 (send a crew when P(needs crew) ≥ 0.25) | Lowest expected cost in the sweep (0.10–0.90, steps of 0.05) | `CHOSEN_THRESHOLD`; `EVALUATION_DECISIONS.md` |
| C8 | Assumption | Threshold chosen on the test set | Test results are slightly optimistic | For the government version, choose it on CV predictions | `EVALUATION_DECISIONS.md` |
| C9 | Assumption | Person-days restored in the budget view | Extra broken pumps found × 150 × 30 | Uses C6a and C6b. Treats each extra pump found as 30 days of water restored. | `EVALUATION_DECISIONS.md` |

## 5. Results that depend on assumptions

| Result | Depends on | How much it moves |
|---|---|---|
| Saving vs inspecting every pump (USD 59,928, 9.3%) | C3 trip cost, C6c value per person-day | Trip USD 7 → 0.5%; trip USD 268 → 36.2% |
| Best threshold (0.25) | C3, C6c | Range 0.10 to 0.90 across the sensitivity cases |
| Extra broken pumps found (+7,681 at 40%) | B7 random baseline | Smaller if the real ad hoc process beats random |
| Person-days restored (34.6 million at 40%) | B7, C6a, C6b | Scales directly with people per pump and days |
| Criteria with visit-only features removed | D12 | Still all met at 0.25 (recall 93.8%, cost 6.1% below the baseline) |

## 6. Open items (2026-11-23)

The team will contact the Tanzanian government only after the class presentation and the professor's approval.
The open items are in two phases.

### Phase 1: before the class presentation

1. ~~Decide `lga` (D11) and the main version (D12).~~ Done 2026-11-23: keep `lga`; the main version keeps the visit-only features.
2. ~~Fill in the redundant-columns row and add a `gps_height` row to the notebook decision table (D5, D10).~~ Done 2026-11-23.
3. ~~Check sources 8–15 in the originals.~~ Done: a team member checked them (reported by Braden Cruz, 2026-11-23).
4. ~~The top cell of the notebook still says that the project rules do not allow AI.~~ Done 2026-11-23: it now points to `AI_USE_LOG.md`.

### Phase 2: before contacting the Ministry (after the professor's approval)

These items need Ministry or RUWASA data, or more work. Until they are done, the related assumptions stay in the limits of the findings.

1. Confirm with the Ministry which fields are collected before a visit (D12).
2. Replace the weakest assumptions with RUWASA or Ministry figures: distance (C3d), technician pay (C3e), value of a person-day without water (C6c).
3. Compare the ranking with real inspection records instead of a random choice (B7).
4. Retrain and test on current Ministry records (D18).
5. Choose the threshold on CV predictions (C8).
6. Run the planned `installer` and `funder` tests (D13).
