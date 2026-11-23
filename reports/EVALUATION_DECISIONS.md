# Evaluation Decisions: Cost Matrix, Baseline and Threshold

This file records the evidence and sources for the evaluation decisions in `notebooks/Project_Analysis.ipynb` (Sections a and e).
The data preparation decisions are in `data/PREPARATION_DECISIONS.md`.

- **Recorded:** 2026-11-23.
- **Authorship:** Claude Code gathered the research and the numbers below (see `AI_USE_LOG.md`). The team makes the decisions. The project rules do not allow AI to set the `COST_MATRIX` values or to write the findings.
- **Rule:** if a decision changes, update the notebook and this file together, and add a line to the change history.

## Decisions (team)

| Decision | Value | Status |
|---|---|---|
| Baseline for "unnecessary dispatches" | Inspect every pump | Decided 2026-11-23 |
| `BASELINE_FP` | Number of working pumps in the test set (every one is an unnecessary visit under the baseline) | Set in code: 5,358 |
| `CHOSEN_THRESHOLD` | 0.25 | Decided 2026-11-23; confirm with the expected-cost column after `COST_MATRIX` is set |
| `COST_MATRIX` values | — | Open (team, no AI) |
| Currency | — | Open (see "Currency" below) |

## Evidence for the cost matrix

No source gives a per-visit crew cost for Tanzania. The figures below are anchors. Replace them with figures from a district water office or RUWASA when the team can get them.

| Cell | Meaning | Evidence | Source |
|---|---|---|---|
| FP | A crew visits a pump that works: transport and a technician's day | A service-contract model budgets inspection visits and preventive maintenance at about USD 11 per pump per year. No per-visit figure was found. | [1] |
| TP | A crew visits a pump that needs it: the visit plus the repair, less the value of restored water | Average handpump repair: USD 62 per repair. Annual repair cost: USD 54 to 649 per pump. Multi-country, not Tanzania only. | [2] |
| FN | A broken pump is missed: people are without water until someone reports it | Downtime per breakdown in rural Kenya: about 13 days (pay-as-you-fetch), 35 days (flat fee), 36 days (ad hoc fees). | [3] |
| FN | People affected | Median population served in this data: 150 (rows with population > 0, `Project_Analysis.ipynb` Section b). | This project |
| FN | Value of an idle pump | One study values a non-functional water point at its installation cost, about USD 7,463 (5 million CFA francs). | [4] |
| TN | A working pump is left alone | No cost: 0. | — |

**Conclusion from the evidence:** a missed broken pump costs much more than a wasted visit. A miss leaves about 150 people without water for 2 to 5 weeks. A wasted visit costs one crew trip. The team must choose a value for one person-day without water and state that assumption.

**Context that supports the business case:**
- Tanzanian water authorities inspect mostly on an ad hoc basis, and they have no maintenance schedules for key components. [5]
- No budget line for operation and maintenance is ring-fenced at the Government, Ministry of Water or RUWASA level. [6]
- About 1 in 4 handpumps in sub-Saharan Africa is non-functional at any time. [7]

## Currency

- Only the ratio between the costs changes the best threshold. The currency does not change the decision.
- The audience is the Tanzanian government, which plans its budgets in Tanzanian shillings (TZS).
- **Option 1:** keep USD, because the sources use USD. State that the figures are not Tanzania-specific.
- **Option 2:** convert to TZS at the Bank of Tanzania rate on a stated date. Write the rate and the date next to the matrix.
- Do not apply a second adjustment for price levels (PPP) on top of the conversion. The sources are already a mix of countries, and a second adjustment adds false precision. Local cost figures from a district water office are the better fix.

## Baseline: inspect every pump

Under the baseline, a crew visits every pump. Every working pump is an unnecessary visit, and no broken pump is missed.

| | Test set (9,701 pumps) |
|---|---|
| Working pumps (baseline unnecessary visits, `BASELINE_FP`) | 5,358 |
| Pumps that need a crew | 4,343 |
| Baseline cost (when `COST_MATRIX` is set) | 4,343 × TP + 5,358 × FP |

## Threshold 0.25

A crew is sent when P(needs crew) ≥ 0.25. Test-set results:

| Model | Visits | Recall | Precision | Unnecessary visits | Reduction vs. inspect-every-pump (5,358) | Broken pumps missed |
|---|---|---|---|---|---|---|
| All features (`exclude_visit_only = False`) | 6,621 (68%) | 0.9475 | 0.6215 | 2,506 | 53% | 228 |
| No visit-only features (`exclude_visit_only = True`) | 6,868 (71%) | 0.9378 | 0.5930 | 2,795 | 48% | 270 |

**Reasons that support 0.25:**
- Recall is above the 0.85 criterion with both feature sets. 0.35 gives only 0.857 without the visit-only features.
- Unnecessary visits fall by about 50% against the baseline. The criterion is at least 25%.
- If the probabilities were calibrated, a threshold of 0.25 would be the best choice when a missed pump costs 3 times a wasted visit: t = FP / (FP + FN) → 0.25 = 1 / (1 + 3). The evidence above suggests that the true ratio is 3 or more.

**Limits of this choice:**
- Random forest probabilities are not fully calibrated. When `COST_MATRIX` is set, check that 0.25 has the lowest expected cost in the sweep, or close to it.
- The threshold was chosen on the test set, so the test results are slightly optimistic. For the government version, choose the threshold on cross-validation predictions.
- At 0.25, crews still visit about 70% of pumps. The gain is fewer wasted visits, not far fewer visits.

## Sources

1. RWSN (2019). *Lifecycle: the 2019 RWSN directory of rural water supply services, tariffs, management models and lifecycle costs.* https://www.waterpointdata.org/wp-content/uploads/2020/11/RWSN-Directory_2019.pdf
2. *Pump-priming payments for sustainable water services in rural Africa.* https://www.researchgate.net/publication/279314042_Pump-Priming_Payments_for_Sustainable_Water_Services_in_Rural_Africa
3. Foster, T. et al. (2017). Evaluating waterpoint sustainability and access implications of revenue collection approaches in rural Kenya. *Water Resources Research.* https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2016WR019634
4. Functionality of water supply handpumps in Cameroon (Central Africa) (2024). *Journal of Water, Sanitation and Hygiene for Development.* https://doi.org/10.2166/washdev.2024.085
5. National Audit Office of Tanzania. *Performance audit report on operations and maintenance of water supply schemes in Tanzania* (covers 2019/20 to 2021/22). https://www.nao.go.tz/uploads/Performance_Audit_Report_on_Operations_and_Maintenance_of_Water_Supply_Schemes_In_Tanzania.pdf
6. World Bank. Tanzania rural water project document. https://documents1.worldbank.org/curated/en/099005110182212258/pdf/P1771280b11003010b8370f2e093951da8.pdf
7. Foster, T. et al. *Functionality of handpump water supplies: a review of data from sub-Saharan Africa and the Asia-Pacific region.* https://www.waterpointdata.org/wp-content/uploads/2020/11/Functionality-of-handpump-water-supplies.pdf

Note: sources 1, 2 and 5–7 were found through search summaries. Sources 3 and 5 could not be opened in full (access blocked or file too large). Check each figure in the original document before the presentation.

## Change history

- 2026-11-23: first record. Baseline (inspect every pump) and threshold (0.25) decided by the team. Evidence and sources added.
