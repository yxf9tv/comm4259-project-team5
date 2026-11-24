# Data Preparation Decisions

This file is a permanent record of the team's data preparation decisions (CRISP-DM phase c).

- **Source:** the decision table in `notebooks/Project_Analysis.ipynb`, Section c.
- **Recorded:** 2026-11-23.
- **Authorship:** the team wrote the first version of the decision table without AI, under the earlier project rules. On 2026-11-23, Claude Code wrote the redundant-columns, `gps_height` and visit-only rows and the `lga` change from the team's decisions (see `AI_USE_LOG.md`). The table below is copied word for word from the notebook.
- **Rule:** if a decision changes, update the notebook table and this file together. Add a line to the change history at the end of this file.

## Target

The team collapsed the target to 2 classes:

- `functional`
- needs a crew: `functional needs repair` + `non functional`

## Decision table (copied from the notebook)

| Issue | Your decision | Alternative you rejected | Reason and evidence |
|---|---|---|---|
| `construction_year` is 0 for 34.86% of rows | Keep and add a helper flagging column | drop | dropping would leave out entire regions |
| `longitude` = 0 / `latitude` ≈ 0 placeholder coordinates (1,812 rows) | Drop all missing | Keep and use median filler value | We're collapsing to 2 target classes so there is less of the target classes lost and we can afford to drop missing coordinates |
| `amount_tsh` is 0 for 70.10% of rows | Keep and don't modify | Drop all 0s | It's an unclear measurement bc it's like a well in the ground and we have to take it with a grain of salt. It's also highly correlated to the targets |
| `population` is 0 for 35.99% of rows | Use flag for rows with 0 | keep | Logistic regression won't read the 0s if they're flagged, we'll treat it the same as construction_year |
| `public_meeting`, `permit`, `scheme_management` have missing values | Drop missing rows | Flag missing | Only 16% are missing |
| Redundant columns (`quantity_group`, `extraction_type`, `payment`, ...) and constant `recorded_by` | Drop `quantity_group`, `payment`, `quality_group`, `waterpoint_type_group`, `extraction_type`, `extraction_type_class`, `management_group`, `source_type`, `source_class`, `region_code`, `district_code`, `num_private` and `recorded_by` | Keep all of them | Each one repeats another column we keep: `quantity_group` = `quantity` and `payment` = `payment_type` one to one, and the others are coarser or finer copies of `water_quality`, `waterpoint_type`, `extraction_type_group`, `management`, `source` and `region`. `recorded_by` has only 1 value, and `num_private` is 0 for 98.7% of rows |
| `gps_height` is 0 for 34.41% of rows | Set to missing and add a flag, the same as `construction_year` | Keep the 0s | The 0s are placeholders, not real heights: 96.3% of them are also rows with `construction_year` = 0, and most are in inland regions (Shinyanga, Mbeya, Kagera) |
| High-cardinality text columns (`installer`, `funder`, `wpt_name`, ...) | Drop `wpt_name`, `scheme_name`, `subvillage`, `ward`, `funder` and `installer`. Keep `lga` | drop everything | Some of it is correlated, some it is just repeated identifiers. We first planned to drop `lga`, but a test (`../data/PREPARATION_DECISIONS.md`) showed almost no difference (CV macro F1 0.8212 with `lga`, 0.8206 without), so we keep it and no result changes. The `installer` and `funder` tests are left for later |
| `date_recorded` and `construction_year` as raw values | date_recorded into year + month, calculate pump_age as the date minus construction_year | leave as is | Most obvious thing to do |
| Categorical columns need numbers for the models | One-hot encode | leave | Need to |
| Features known only after a visit (`quantity`, `water_quality`, `payment_type`) | Keep them in the main version, and report the version without them as the cautious option | Remove them from the main version | The Ministry has not confirmed how these fields are collected. Without them, macro F1 is 0.78 and every success criterion is still met (Section e) |
| Class imbalance (`needs repair` = 7.27%) | Since we collapsed to 2 target classes, it's 54% to 45ish % so somewhat balanced. We'll keep the stratified split | Do some other kind of weighted splitting method | Already pretty even classes |

## How the code carries out each decision

The settings are in `PREP_OPTIONS` (notebook Section c). The rows are dropped before the train/test split.

| Decision | Setting |
|---|---|
| 2-class target | `'target_mode': 'binary'` (labels `functional`, `needs crew`) |
| `construction_year` = 0 → missing + flag | `'construction_year_zero': 'missing'` |
| Drop placeholder coordinates | `'coordinates_zero': 'drop'` (1,812 rows) |
| Keep `amount_tsh` zeros | `'amount_tsh_zero': 'keep'` |
| `population` = 0 → missing + flag | `'population_zero': 'missing'` |
| `gps_height` = 0 → missing + flag | `'gps_height_zero': 'missing'` |
| Drop rows with missing `public_meeting`, `permit`, `scheme_management` | `'drop_missing_rows': [...]` |
| Keep `lga` | `'use_lga': True` (decided 2026-11-23; see the test below) |
| Main version keeps the features known only after a visit | `'exclude_visit_only': False` (decided 2026-11-23). `True` removes `VISIT_ONLY_FEATURES` (`quantity`, `water_quality`, `payment_type`) and gives the cautious version |

The flags come from `SimpleImputer(add_indicator=True)` in the model pipeline. The pipeline fits the median and the flags on the training folds only.

**Effect of the drops:** 59,400 → 48,504 rows (10,896 dropped, 18.3%). Class mix after the drops: 55.2% `functional`, 44.8% `needs crew`.

## Results with these settings (run on 2026-11-23)

5-fold CV on the training set (38,803 rows). The test set has 9,701 rows.

| `lga` | Best model | CV macro F1 | Test macro F1 | Test recall, `needs crew` (threshold 0.50) |
|---|---|---|---|---|
| Kept | Random forest | 0.8212 | 0.8204 | 0.7511 |
| Dropped | Random forest | 0.8206 | 0.8199 | 0.7534 |

- For the random forest, the difference from `lga` is less than 0.001 in CV macro F1. Logistic regression drops from 0.7668 to 0.7487 without `lga`.
- Success criterion "macro F1 > 0.75" is met (0.8204). Part of the gain comes from merging the classes. With 3 classes and no row drops, the macro F1 was 0.6916.
- Success criterion "recall > 0.85" is not met at threshold 0.50 (0.7511). The threshold sweep reaches 0.8853 at threshold 0.35, with 1,565 unnecessary dispatches instead of 621. The team chooses the threshold.

## Test: features known only after a visit (run on 2026-11-23)

Some features come from the inspector's visit. If an inspector has already visited, the status is already known, so these features cannot help choose which pumps to visit. The test removes them and keeps every other setting the same. `lga` is kept.

| Variant | Features removed | Best model | CV macro F1 | Test macro F1 | Recall at 0.50 | Threshold for recall ≥ 0.85 | Unnecessary dispatches there |
|---|---|---|---|---|---|---|---|
| A (current) | none | Random forest | 0.8212 | 0.8204 | 0.7511 | 0.35 (recall 0.8853) | 1,565 |
| B | `quantity` | Random forest | 0.7888 | 0.7843 | 0.7244 | 0.35 (recall 0.8775) | 1,971 |
| C | `quantity`, `water_quality`, `payment_type` | Random forest | 0.7802 | 0.7808 | 0.6820 | 0.35 (recall 0.8570) | 1,802 |

- Variant C still meets "macro F1 > 0.75" (0.7808). Recall ≥ 0.85 needs a threshold of 0.35 or lower.
- The team decides which features are known before a visit. `amount_tsh`, `population` and `management` may also come from the visit. Confirm with the Ministry how each field is collected.

## Limits to report

- The model was not trained on pumps with placeholder coordinates or with missing `public_meeting`, `permit` or `scheme_management`. These are 18.3% of the pumps. Rule (decided 2026-11-23): do not score these pumps with the model. Inspect them under the current process.
- The placeholder-coordinate rows come only from Shinyanga and Mwanza.

## Open items (2026-11-23)

- ~~The row for redundant columns is still TODO.~~ Done 2026-11-23.
- ~~The `lga` decision.~~ Done 2026-11-23: keep `lga` (the test above shows less than 0.001 difference).
- ~~Add a row for `gps_height` = 0 to the table.~~ Done 2026-11-23.
- ~~Decide `exclude_visit_only`.~~ Done 2026-11-23: the main version keeps the features; the version without them is the cautious option. Still open: confirm with the Ministry which fields are collected during a visit.
- The `installer` and `funder` tests are not run yet.
- ~~Choose `CHOSEN_THRESHOLD`, `BASELINE_FP` and `COST_MATRIX`.~~ Done 2026-11-23: see `reports/EVALUATION_DECISIONS.md`.
- ~~The proposal names 3 classes. Confirm the change to 2 classes with the professor.~~ Done: the professor approved 2 classes (recorded 2026-11-23).

## Change history

- 2026-11-23: first record of the team's table.
- 2026-11-23: code updated to match the table (2-class target, row drops, `population` and `gps_height` zero rules, `use_lga` option). Notebook run again; results above.
- 2026-11-23: added the test of features known only after a visit (variants B and C). The notebook settings did not change.
- 2026-11-23: added the `exclude_visit_only` option (default `False`). Checked: `True` gives CV macro F1 0.7802 (same as variant C), and `False` gives 0.8212 (same as variant A).
- 2026-11-23: stated the rule for the 18.3% of pumps the model cannot score. All decisions and assumptions are now also listed in `../DECISIONS_AND_ASSUMPTIONS.md`.
- 2026-11-23: closed the open table items: filled the redundant-columns row, added the `gps_height` and visit-only rows, and recorded the decision to keep `lga`. The code settings did not change, so no result changed.
