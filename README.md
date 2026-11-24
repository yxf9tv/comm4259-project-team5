# Progress Memo: Which Tanzanian Water Pumps Need a Repair Crew?

**To:** Professor Jingjing Li
**From:** Team 5
**Date:** November 23, 2026

We recommend dispatching repair crews to the highest-risk waterpoints first and, wherever the budget allows, visiting every pump with a predicted risk of 25% or higher. Using our random forest model (macro F1 of 0.82; AUC of 0.91), this strategy finds 94.75% of broken pumps while cutting wasted visits by 53% and lowering expected costs by 9.3% compared to inspecting every pump. Even under a budget that covers only 40% of waterpoints, our risk ranking identifies 75% of broken pumps, compared to 40% under a random choice (our stand-in for the current ad hoc process). This approach addresses a major operational gap: in our 2011–2013 data, around 45% of the recorded waterpoints need a repair crew, yet the Ministry of Water and RUWASA currently inspect sites ad hoc without knowing which pumps are broken. The following sections outline the business problem, our dataset, key modeling decisions, validation checks, and next steps before the final presentation.

## The business problem and success criteria

Our model meets all five success criteria while directly answering the client's core business question: with a fixed number of crew visits, which pumps should crews visit? Our client is the Tanzanian Ministry of Water and its rural water agency, RUWASA. Inspections are currently ad hoc, with no formal maintenance schedule and no ring-fenced operations and maintenance budget. Because the Ministry cannot afford to inspect every pump, broken waterpoints often go unnoticed—leaving around 150 people (the median in our data) without water for weeks. We use inspecting every pump as our baseline.

To align the model directly with field operations, we merged `non functional` and `functional needs repair` into a single `needs crew` class rather than predicting three classes as originally proposed. Both broken categories lead to the exact same action, and you approved this change.

| Success criterion                                         | Target | Result                 |
| --------------------------------------------------------- | ------ | ---------------------- |
| More broken pumps found than a random choice, same visits | More   | +7,681 at a 40% budget |
| Recall on pumps that need a crew                          | > 85%  | 94.75%                 |
| Macro F1                                                  | > 0.75 | 0.82                   |
| Fewer unnecessary dispatches than the baseline            | ≥ 25% | 53%                    |
| Expected cost below the baseline                          | Lower  | USD 587,677 vs 647,605 |

Missing a broken pump incurs USD 326 in total cost (including USD 225 in downtime), compared to USD 39 for a wasted trip, so our evaluation relies on the following cost structure.

Cost matrix (USD per pump):

|                   | Crew sent                      | No crew sent                                        |
| ----------------- | ------------------------------ | --------------------------------------------------- |
| Pump needs a crew | TP = 101 (trip 39 + repair 62) | FN = 326 (later trip and repair 101 + downtime 225) |
| Pump works        | FP = 39 (wasted trip)          | TN = 0                                              |

We calculated the trip cost using Tanzanian fuel prices and public wages for a motorcycle, two technicians, one day of travel, and tools. Downtime is calculated as 150 people × 30 days × USD 0.05 per person-day; the USD 0.05 rate is our own assumption rather than a sourced figure. Full details are documented in `reports/EVALUATION_DECISIONS.md`.

## The data

Our dataset provides broad national coverage, though widespread placeholder zeros and missing fields required targeted cleaning before modeling. The data comes from the Driven Data "Pump it Up" competition (Taarifa and the Tanzanian Ministry of Water) and covers 59,400 waterpoints with 39 features, recorded mostly in 2011–2013. The target, `status_group`, is split into `functional` (54.3%), `non functional` (38.4%), and `functional needs repair` (7.3%).

The main data quality issues fall into three areas:

* **Placeholder zeros:** `construction_year` is 0 for 34.9% of pumps, `population` for 36.0%, `gps_height` for 34.4%, and `amount_tsh` for 70.1%.
* **Missing or invalid records:** 1,812 pumps have placeholder coordinates (all in Shinyanga and Mwanza), and 5–7% lack `public_meeting`, `permit`, or `scheme_management`.
* **Repeated columns:** Several columns duplicate existing information—for example, `quantity_group` equals `quantity`, and `recorded_by` is constant.

Further exploration is available in notebook Section b, `notebooks/analysis.ipynb`, and dashboard Tab 1.

## Key decisions and results

Three core modeling decisions—merging broken classes, handling missing values without leakage, and setting a cost-driven 0.25 threshold—enabled our random forest to outperform alternative models and deliver strong operational gains.

1. **Two classes instead of three.** Since both broken classes lead to a crew visit, merging them aligns the model with the actual dispatch decision. Macro F1 rises from 0.69 (3 classes, all rows) to 0.82 (2 classes, after the row drops in decision 2). Part of this gain comes from the merge and the drops themselves, so the score measures the dispatch decision rather than a diagnosis of the fault (notebook Section c).
2. **Zeros become missing values with a flag, and untrustworthy rows are dropped.** Dropping pumps where `construction_year = 0` would remove entire regions, as Mbeya, Dodoma, Kagera, and Tabora are 100% zero. Instead, we learn the median and a missing flag strictly on the training folds to avoid leakage. On the other hand, we drop pumps with placeholder coordinates or missing `permit`, `public_meeting`, or `scheme_management` records, reducing the dataset from 59,400 to 48,504 pumps (18.3%). The model does not score these excluded pumps, so they remain under the current process (notebook Section c; dashboard Tab 3).
3. **The dispatch threshold comes from the cost matrix.** A crew is sent whenever P(needs crew) ≥ 0.25, which achieved the lowest expected cost across a sweep from 0.10 to 0.90. Raising the threshold to 0.50 pushes expected costs up to USD 706,087, because each extra missed pump costs more than the wasted trips it saves (notebook Section e; dashboard Tabs 4 and 5).

**Best model.** We compared logistic regression, a decision tree, a random forest, and gradient boosting using 5-fold stratified cross-validation. The random forest performed best and proved stable, scoring a cross-validation macro F1 of 0.821 and 0.820 on the held-out test set (notebook Section d; `reports/model_comparison.csv`; dashboard Tab 4).

On the 9,701-pump test set, deploying the model at the 0.25 threshold cuts visits by nearly a third while still catching 94.75% of broken pumps:

| Test set: 9,701 pumps | Inspect every pump | Model at 0.25            |
| --------------------- | ------------------ | ------------------------ |
| Visits                | 9,701              | 6,621 (68%)              |
| Wasted visits         | 5,358              | 2,506 (53% fewer)        |
| Broken pumps found    | 4,343              | 4,115 (94.75%)           |
| Expected cost         | USD 647,605        | USD 587,677 (9.3% lower) |

The main business result comes from the budget view across all 48,504 modeled pumps (out-of-fold predictions). Visiting the 40% of pumps ranked highest by our model finds 16,367 broken pumps, compared to 8,686 for a random choice. This translates into 7,681 more repairs and roughly 34.6 million person-days of water restored (notebook Section e; dashboard Tab 5, budget view and priority list).

Two cautions apply to these numbers. First, random choice stands in for the ad hoc process, so the reported gain is an upper bound. Second, expected cost savings depend heavily on the trip cost, ranging from 0.5% at USD 7 per trip to 36.2% at USD 268. Finally, even if water quantity, water quality, and payment fields are only known after a visit, the model trained without them still meets every criterion, achieving a macro F1 of 0.78 (at threshold 0.50), and recall of 93.8% with expected costs 6.1% below the baseline (at threshold 0.25) (notebook Section e and `data/PREPARATION_DECISIONS.md`; the option to drop these fields is in dashboard Tab 3).

## What the team checked

All model metrics, data summaries, and dashboard outputs have been cross-checked for reproducibility and documented transparently. We re-audited the Milestone 1 data summary (`notebooks/analysis.ipynb`) so it now covers all columns and separates real missing values from placeholder zeros and "unknown" categories. In addition, the dashboard independently retrains the random forest on the same 9,701 test pumps. Its results are close to the notebook but not identical (4,108 vs. 4,115 true positives and 2,514 vs. 2,506 wasted visits in one run), because the dashboard encodes the text columns differently, and the exact numbers change with the scikit-learn version. Cross-validation and test scores closely agree (0.821 vs. 0.820), and the budget view produces the same shares of broken pumps found on both the test set and all pumps (54%, 75%, and 84–85%). Every decision and assumption is listed in `DECISIONS_AND_ASSUMPTIONS.md`. We used Claude Code for research, code, and drafts, logged each session in `AI_USE_LOG.md`, and ensured the team made or approved every decision.

## Next steps before the final presentation

To finalize our model and deliverables before presenting, we will complete four remaining tasks:

1. **Finalize feature scope:** Decide whether to keep `lga`, and confirm whether the main version should exclude features known only after a visit.
2. **Verify documentation and sources:** Complete the decision table covering redundant columns and `gps_height`, and check sources 8–15 in the original documents.
3. **Eliminate threshold optimism:** Choose the dispatch threshold on cross-validation predictions instead of the test set so that test results are not optimistic.
4. **Ship the dashboard package:** Align package versions in `requirements.txt` and record the dashboard walkthrough video.
