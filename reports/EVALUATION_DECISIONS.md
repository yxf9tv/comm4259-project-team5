# Evaluation Decisions: Cost Matrix, Baseline and Threshold

This file records the evidence and sources for the evaluation decisions in `notebooks/Project_Analysis.ipynb` (Sections a and e).
The data preparation decisions are in `data/PREPARATION_DECISIONS.md`.

- **Recorded:** 2026-11-23.
- **Authorship:** Claude Code gathered the research, proposed the cost values and the threshold, and computed the numbers below (see `AI_USE_LOG.md`). The team approved the decisions. The professor allows AI use in the project if the team is fully transparent about it.
- **Rule:** if a decision changes, update the notebook and this file together, and add a line to the change history.

## Decisions (team)

| Decision | Value | Status |
|---|---|---|
| Baseline for "unnecessary dispatches" | Inspect every pump | Decided 2026-11-23 |
| `BASELINE_FP` | Number of working pumps in the test set (every one is an unnecessary visit under the baseline) | Set in code: 5,358 |
| `CHOSEN_THRESHOLD` | 0.15 | Decided 2026-11-23 (replaces 0.25): lowest expected cost in the sweep |
| `COST_MATRIX` values (USD) | `TP` 82, `FP` 20, `FN` 307, `TN` 0 | Decided 2026-11-23; `FP` and the downtime value are assumptions |
| Currency | USD | Decided 2026-11-23; convert to TZS at a stated Bank of Tanzania rate for the government version |

## Chosen cost matrix (USD per pump)

| Cell | Value | How it is built | Basis |
|---|---|---|---|
| `FP` | 20 | One crew trip: a technician's day and transport | Assumption. No per-visit cost for Tanzania was found. |
| `TP` | 82 | Trip (20) + average handpump repair (62) | Repair cost: source [2] |
| `FN` | 307 | Later trip and repair (82) + downtime (225) | Downtime = 150 people × 30 extra days × USD 0.05 per person-day. People: this project's data. Days: source [3]. USD 0.05: assumption. |
| `TN` | 0 | No action | — |

A threshold rule sends a crew when P(needs crew) ≥ t. With calibrated probabilities, the best t is (FP − TN) / ((FP − TN) + (FN − TP)) = 20 / 245 ≈ 0.08. The random forest probabilities are not calibrated, so the team chose the threshold from the expected cost on the test set (below).

### Sensitivity to the value of one person-day without water

`FP` = 20 and `TP` = 82 stay fixed. `FN` = 82 + 150 × 30 × value. Expected cost on the test set (9,701 pumps), all features:

| Value per person-day | `FN` | Best threshold in the sweep | Cost at the best threshold | Cost at 0.25 | Inspect every pump |
|---|---|---|---|---|---|
| USD 0 (money costs only) | 82 | 0.50 | 368,546 | 406,246 | 463,286 |
| USD 0.013 | 140 | 0.30 | 416,462 | 419,584 | 463,286 |
| **USD 0.05 (chosen)** | **307** | **0.15** | **444,671** | 457,546 | 463,286 |
| USD 0.10 | 532 | 0.10 | 452,896 | 508,846 (above the baseline) | 463,286 |

Thresholds tested: 0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.50.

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
| Baseline cost | 4,343 × 82 + 5,358 × 20 = USD 463,286 |

## Threshold 0.15

A crew is sent when P(needs crew) ≥ 0.15. Test-set results:

| Model | Visits | Recall | Unnecessary visits | Reduction vs. inspect-every-pump (5,358) | Broken pumps missed | Expected cost (USD) |
|---|---|---|---|---|---|---|
| All features (`exclude_visit_only = False`) | 7,925 (82%) | 0.9841 | 3,651 | 32% | 69 | 444,671 (4.0% below the baseline) |
| No visit-only features (`exclude_visit_only = True`) | 8,118 (84%) | 0.9800 | 3,862 | 28% | 87 | 452,941 (2.2% below the baseline) |

**Reasons for 0.15:**
- 0.15 has the lowest expected cost in the sweep with the chosen cost matrix.
- All four success criteria are met with both feature sets: recall > 0.85, macro F1 > 0.75, at least 25% fewer unnecessary visits, and expected cost below the baseline.

**Why 0.25 was replaced:** an earlier version of this file said that 0.25 is best "when a missed pump costs 3 times a wasted visit, and the true ratio is 3 or more". That reasoning was wrong. A threshold of 0.25 is best only when the ratio is exactly 3. A higher ratio makes a lower threshold best. With the chosen costs, 0.25 is almost no better than inspecting every pump (457,546 vs 463,286). Without the visit-only features, 0.25 costs more than the baseline (472,776).

**Limits of this choice:**
- The best threshold depends strongly on two assumptions: USD 20 per wasted trip and USD 0.05 per person-day without water. See the sensitivity table. Replace them with Ministry or RUWASA figures.
- The cost saving against inspecting every pump is small (2–4%). The model's main value is the ranking of pumps when crews cannot reach every pump.
- The threshold was chosen on the test set, so the test results are slightly optimistic. For the government version, choose the threshold on cross-validation predictions.
- At 0.15, the passing margin on "25% fewer unnecessary visits" is small without the visit-only features (28%).

## Budget view (main business result)

The Ministry cannot afford to inspect every pump, so inspect-every-pump is a weak baseline. Against it, the cost saving is small (USD 18,615), because repairs are most of the cost and every option pays for them. Even a perfect model could save only the wasted trips (5,358 × 20 = USD 107,160).

The budget view asks: with a fixed number of visits, how many broken pumps do crews find? The model visits the pumps with the highest P(needs crew). The comparison is a random choice of the same size, which stands in for the current ad hoc process. Test set, all features (notebook Section e, budget view cell):

| Budget (share of pumps) | Visits | Broken found: model | Broken found: random (expected) | Extra broken found | Person-days restored |
|---|---|---|---|---|---|
| 25% | 2,425 | 2,344 (54%) | 1,086 | +1,258 | 5,662,125 |
| 40% | 3,880 | 3,262 (75%) | 1,737 | +1,525 | 6,861,600 |
| 50% | 4,850 | 3,664 (84%) | 2,172 | +1,492 | 6,716,250 |

- Person-days restored = extra broken found × 150 people × 30 days. Both numbers are assumptions (median population in the data; downtime from source [3]).
- Ranking quality: AUC 0.91. Of the pumps scored below 0.15, 3.9% need a crew (45% of all pumps do).
- **Limit:** the current ad hoc process probably does better than random. The extra pumps found are an upper bound. A fair comparison needs the Ministry's real inspection records.

### Earlier threshold candidates (test set, all features)

| Threshold | Visits | Recall | Unnecessary visits | Missed | Expected cost (USD) |
|---|---|---|---|---|---|
| 0.10 | 8,453 | 0.9929 | 4,141 | 31 | 452,896 |
| 0.15 | 7,925 | 0.9841 | 3,651 | 69 | 444,671 |
| 0.20 | 7,319 | 0.9691 | 3,110 | 134 | 448,476 |
| 0.25 | 6,621 | 0.9475 | 2,506 | 228 | 457,546 |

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
- 2026-11-23: `COST_MATRIX` set (USD: `TP` 82, `FP` 20, `FN` 307, `TN` 0). Threshold changed from 0.25 to 0.15 (lowest expected cost). Corrected the 0.25 reasoning. Added the sensitivity table. Notebook run again: all four criteria met.
- 2026-11-23: added the budget view as the main business result (notebook Section e, Section a and the findings).
