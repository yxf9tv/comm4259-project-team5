# Evaluation Decisions: Cost Matrix, Baseline and Threshold

This file records the evidence and sources for the evaluation decisions in `notebooks/Project_Analysis.ipynb` (Sections a and e).
The data preparation decisions are in `data/PREPARATION_DECISIONS.md`.

- **Recorded:** 2026-11-23.
- **Authorship:** Claude Code gathered the research, proposed the cost values and the threshold, and computed the numbers below (see `AI_USE_LOG.md`). The team approved the decisions. The professor allows AI use in the project if the team is fully transparent about it.
- **Rule:** if a decision changes, update the notebook and this file together, and add a line to the change history.

## Decisions (team)

| Decision | Value | Status |
|---|---|---|
| Main business measure | Budget view: extra broken pumps found vs a random choice, for the same number of visits | Decided 2026-11-23 |
| Baseline for "unnecessary dispatches" and expected cost | Inspect every pump | Decided 2026-11-23 |
| `BASELINE_FP` | Number of working pumps in the test set (every one is an unnecessary visit under the baseline) | Set in code: 5,358 |
| `COST_MATRIX` values (USD) | `TP` 101, `FP` 39, `FN` 326, `TN` 0 | Decided 2026-11-23 (replaces 82 / 20 / 307 / 0) |
| `CHOSEN_THRESHOLD` | 0.25 | Decided 2026-11-23 (replaces 0.15): lowest expected cost with the researched trip cost |
| Currency | USD | Decided 2026-11-23; convert to TZS at a stated Bank of Tanzania rate for the government version (2,640.44 TZS/USD, week to 6 Nov 2026 [12]) |

## Chosen cost matrix (USD per pump)

| Cell | Value | How it is built | Basis |
|---|---|---|---|
| `FP` | 39 | One crew trip (see the trip cost below) | Built from sources [8]–[12] and stated assumptions |
| `TP` | 101 | Trip (39) + average handpump repair (62) | Repair cost: source [2] |
| `FN` | 326 | Later trip and repair (101) + downtime (225) | Downtime = 150 people × 30 extra days × USD 0.05 per person-day. People: this project's data. Days: source [3]. USD 0.05: assumption. |
| `TN` | 0 | No action | — |

Repair parts and repair work are only in `TP` and `FN`. A working pump needs no parts, so `FP` is the trip only. Adding the repair to `FP` would count it twice.

With calibrated probabilities, the best threshold would be (FP − TN) / ((FP − TN) + (FN − TP)) = 39 / 264 ≈ 0.15. The random forest probabilities are not calibrated, so the team chose the threshold from the expected cost on the test set (below).

### Trip cost, built from its parts

No published per-visit cost for Tanzania was found. The trip cost is built bottom-up. Exchange rate: 2,640.44 TZS/USD [12].

| Part | Low: motorcycle, 1 person, half a day, 30 km | Central (chosen): motorcycle, 2 people, 1 day, 70 km | High: pickup, 3 people, 150 km, overnight |
|---|---|---|---|
| Fuel | 30 × 0.03 L × 4,172 = 3,755 | 70 × 0.035 L × 4,172 = 10,221 | 150 × 0.12 L × 4,355 = 78,390 |
| Vehicle running cost | 30 × 100 = 3,000 | 70 × 150 = 10,500 | 150 × 800 = 120,000 |
| Wages | 1 × 0.5 day × 22,727 = 11,364 | 2 × 1 day × 40,909 = 81,818 | 3 × 1 day × 68,182 = 204,545 |
| Per diem | 0 | 0 | 3 × 100,000 = 300,000 |
| Tools | 132 | 1,320 | 3,961 |
| **Total (TZS)** | **18,250** | **103,860** | **706,896** |
| **Total (USD)** | **6.91** | **39.33** | **267.72** |

| Input | Value | Basis | Checked |
|---|---|---|---|
| Fuel price | Petrol 4,172 TZS/L (Dodoma); diesel 4,355 TZS/L (Kigoma, highest) | EWURA cap prices, 4 Nov 2026 [8] | Read on the source |
| Fuel use | Motorcycle 3–3.5 L/100 km on rough roads; pickup 12 L/100 km | Assumption (manufacturer lab figure about 1.5 L/100 km) | — |
| Vehicle | RUWASA buys motorcycles | World Bank procurement listing [13] | Search summary only |
| Running cost | 100–150 TZS/km motorcycle; 800 TZS/km pickup | Assumption | — |
| Distance | 70 km round trip (30 low, 150 high) | Proxy: average district area (about 4,800 km²) → about 26 km straight line × 1.35 road factor × 2 | Assumption; the weakest input |
| Wages | 0.9 M TZS/month (central), 1.5 M (high), 22 working days | Public-service minimum 0.5 M TZS/month from July 2025 [9]; technician grades about 0.45–1.2 M (forum post) | Minimum wage read on the source; grades from a search summary |
| Per diem | 100,000 TZS per night (high case only) | Civil-service allowance rates, 2022 [10] | Read on the source |
| Tools | Afridev toolkit about USD 24; fishing tools USD 105–130; spread over several years | UNICEF Supply Catalogue [14] | Source unreachable; search summary only |

**Cross-checks:**
- Preventive maintenance in Northern Uganda costs about UGX 300,000 (EUR 69) per borehole per year, on monthly to quarterly cycles. That is about EUR 6–17 per visit [11]. This matches the low and central cases.
- Whave (Uganda) reports a full economic cost of USD 325 per handpump per year, including technicians, parts and management [15]. That pays for about 8 central-case trips.
- If you count only the cash cost (salaries are paid anyway), the central trip drops to about USD 8. The team counts the technicians' time, because a crew day spent on a working pump is not spent on a broken one.

### Sensitivity

Expected cost on the test set (9,701 pumps), all features, thresholds 0.10 to 0.90 in steps of 0.05:

| Trip cost | Value per person-day | `FN` | Best threshold | Cost at the best threshold | Cost at 0.25 | Inspect every pump | Best saving |
|---|---|---|---|---|---|---|---|
| USD 7 (low) | USD 0.05 | 294 | 0.10 | 335,629 | 368,509 (above the baseline) | 337,173 | 0.5% |
| **USD 39 (central, chosen)** | **USD 0.05** | **326** | **0.25** | **587,677** | **587,677** | **647,605** | **9.3%** |
| USD 268 (high) | USD 0.05 | 555 | 0.55 | 1,829,895 | 2,156,098 | 2,869,134 | 36.2% |
| USD 39 | USD 0 (money costs only) | 101 | 0.90 | 438,994 | 536,377 | 647,605 | 32.2% |
| USD 39 | USD 0.10 | 551 | 0.15 | 612,082 | 638,977 | 647,605 | 5.5% |

The result depends most on the trip cost. At the low trip cost, the model saves almost nothing against inspecting every pump. The budget view (below) does not depend on any cost.

## Evidence for the cost matrix

| Cell | Meaning | Evidence | Source |
|---|---|---|---|
| FP | A crew visits a pump that works: transport, technicians' time, tools | Built bottom-up: about USD 39 (range 7–268). A service-contract model budgets inspection visits and preventive maintenance at about USD 11 per pump per year. | [1], [8]–[12] |
| TP | A crew visits a pump that needs it: the trip plus the repair | Average handpump repair: USD 62 per repair. Annual repair cost: USD 54 to 649 per pump. Multi-country, not Tanzania only. | [2] |
| FN | A broken pump is missed: people are without water until someone reports it | Downtime per breakdown in rural Kenya: about 13 days (pay-as-you-fetch), 35 days (flat fee), 36 days (ad hoc fees). | [3] |
| FN | People affected | Median population served in this data: 150 (rows with population > 0, `Project_Analysis.ipynb` Section b). | This project |
| FN | Value of an idle pump | One study values a non-functional water point at its installation cost, about USD 7,463 (5 million CFA francs). | [4] |
| TN | A working pump is left alone | No cost: 0. | — |

**Context that supports the business case:**
- Tanzanian water authorities inspect mostly on an ad hoc basis, and they have no maintenance schedules for key components. [5]
- No budget line for operation and maintenance is ring-fenced at the Government, Ministry of Water or RUWASA level. [6]
- About 1 in 4 handpumps in sub-Saharan Africa is non-functional at any time. [7]

## Currency

- Only the ratio between the costs changes the best threshold. The currency does not change the decision.
- The notebook uses USD. For the government version, convert to TZS at the Bank of Tanzania rate (2,640.44 TZS/USD, week to 6 Nov 2026 [12]) and state the rate and the date next to the matrix. The trip cost was built in TZS, so the central trip is TZS 103,860.
- Do not apply a second adjustment for price levels (PPP) on top of the conversion.

## Baseline: inspect every pump

| | Test set (9,701 pumps) |
|---|---|
| Working pumps (baseline unnecessary visits, `BASELINE_FP`) | 5,358 |
| Pumps that need a crew | 4,343 |
| Baseline cost | 4,343 × 101 + 5,358 × 39 = USD 647,605 |
| Largest possible saving (a perfect model skips every working pump) | 5,358 × 39 = USD 208,962 |

## Threshold 0.25

A crew is sent when P(needs crew) ≥ 0.25. Test-set results:

| Model | Visits | Recall | Unnecessary visits | Reduction vs. inspect-every-pump (5,358) | Broken pumps missed | Expected cost (USD) |
|---|---|---|---|---|---|---|
| All features (`exclude_visit_only = False`) | 6,621 (68%) | 0.9475 | 2,506 | 53% | 228 | 587,677 (9.3% below the baseline) |
| No visit-only features (`exclude_visit_only = True`) | 6,868 (71%) | 0.9378 | 2,795 | 48% | 270 | 608,398 (6.1% below the baseline) |

**Reasons for 0.25:**
- 0.25 has the lowest expected cost in the sweep with the researched trip cost (all features). Without the visit-only features, 0.20 is slightly lower (601,246), and 0.25 is still 6.1% below the baseline.
- All success criteria are met with both feature sets.
- The model saves 29% of the largest possible saving (59,928 of 208,962).

**Threshold history:**
- 0.25 was first chosen with the wrong reasoning ("best when a miss costs at least 3 times a wasted visit"). A threshold is best when the cost ratio matches it, not when the ratio is larger.
- 0.15 was then chosen with an assumed trip cost of USD 20.
- 0.25 is chosen again with the researched trip cost of USD 39. The reason is now the expected-cost sweep.

**Limits of this choice:**
- The best threshold depends most on the trip cost. See the sensitivity table. The round-trip distance and technician pay are the weakest inputs. Replace them with RUWASA figures.
- The threshold was chosen on the test set, so the test results are slightly optimistic. For the government version, choose the threshold on cross-validation predictions.

## Budget view (main business result)

The Ministry cannot afford to inspect every pump, so inspect-every-pump is a weak baseline. The budget view asks: with a fixed number of visits, how many broken pumps do crews find? The model visits the pumps with the highest P(needs crew). The comparison is a random choice of the same size, which stands in for the current ad hoc process. This view does not use the cost matrix.

**All modelled pumps (48,504; 21,716 need a crew), out-of-fold predictions.** The best random forest settings (chosen on the training set) are refit in 5-fold stratified CV on all prepared rows. Each pump is scored by the fold model that did not train on it. The 80/20 split and the test metrics do not change. AUC = 0.9052.

| Budget (share of pumps) | Visits | Broken found: model | Broken found: random (expected) | Extra broken found | Person-days restored |
|---|---|---|---|---|---|
| 25% | 12,126 | 11,632 (54%) | 5,429 | +6,203 | 27,913,500 |
| 40% | 19,401 | 16,367 (75%) | 8,686 | +7,681 | 34,562,700 |
| 50% | 24,252 | 18,371 (85%) | 10,858 | +7,513 | 33,808,500 |

**Test set only (9,701 pumps; 4,343 need a crew), final model.** AUC = 0.9056.

| Budget (share of pumps) | Visits | Broken found: model | Broken found: random (expected) | Extra broken found | Person-days restored |
|---|---|---|---|---|---|
| 25% | 2,425 | 2,344 (54%) | 1,086 | +1,258 | 5,662,125 |
| 40% | 3,880 | 3,262 (75%) | 1,737 | +1,525 | 6,861,600 |
| 50% | 4,850 | 3,664 (84%) | 2,172 | +1,492 | 6,716,250 |

- The two views agree (54% / 75% / 84–85% of broken pumps found), so the result holds on pumps the final model never saw.
- Person-days restored = extra broken found × 150 people × 30 days. Both numbers are assumptions (median population in the data; downtime from source [3]).
- **Limit:** the current ad hoc process probably does better than random. The extra pumps found are an upper bound. A fair comparison needs the Ministry's real inspection records.
- **Limit:** the out-of-fold models train on 80% of all rows each, and the model settings were chosen on the training set. The test rows were not used to choose the settings.

## Sources

1. RWSN (2019). *Lifecycle: the 2019 RWSN directory of rural water supply services, tariffs, management models and lifecycle costs.* https://www.waterpointdata.org/wp-content/uploads/2020/11/RWSN-Directory_2019.pdf
2. *Pump-priming payments for sustainable water services in rural Africa.* https://www.researchgate.net/publication/279314042_Pump-Priming_Payments_for_Sustainable_Water_Services_in_Rural_Africa
3. Foster, T. et al. (2017). Evaluating waterpoint sustainability and access implications of revenue collection approaches in rural Kenya. *Water Resources Research.* https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2016WR019634
4. Functionality of water supply handpumps in Cameroon (Central Africa) (2024). *Journal of Water, Sanitation and Hygiene for Development.* https://doi.org/10.2166/washdev.2024.085
5. National Audit Office of Tanzania. *Performance audit report on operations and maintenance of water supply schemes in Tanzania* (covers 2019/20 to 2021/22). https://www.nao.go.tz/uploads/Performance_Audit_Report_on_Operations_and_Maintenance_of_Water_Supply_Schemes_In_Tanzania.pdf
6. World Bank. Tanzania rural water project document. https://documents1.worldbank.org/curated/en/099005110182212258/pdf/P1771280b11003010b8370f2e093951da8.pdf
7. Foster, T. et al. *Functionality of handpump water supplies: a review of data from sub-Saharan Africa and the Asia-Pacific region.* https://www.waterpointdata.org/wp-content/uploads/2020/11/Functionality-of-handpump-water-supplies.pdf
8. EWURA (2026). *Public notice on cap prices for petroleum products, effective 4 November 2026.* https://www.ewura.go.tz/uploads/documents/en-1793740364-Cap%20Prices%20for%20the%20Month%20of%20November%202026.pdf
9. TanzaniaInvest (2025). *Tanzania raises minimum wage for public servants by 35.1% to TZS 500,000.* https://www.tanzaniainvest.com/economy/minimum-wage-increase-2025-public-servants
10. The Citizen (2022). *Tanzania government increases civil servants allowances.* https://thecitizen.co.tz/tanzania/news/national/tanzania-government-increases-civil-servants-allowances-3829396
11. SNV (2021). *Preventive maintenance: prerequisite for sustainable safe water supply.* https://www.snv.org/update/preventive-maintenance-prerequisite-sustainable-safe-water-supply
12. TanzaniaInvest (2026). *Shilling steady at TZS 2,640.44/USD* (from the Bank of Tanzania weekly report). https://www.tanzaniainvest.com/?p=35404
13. World Bank. Procurement listing for project P163732 (RUWASA motorcycles). https://projects.worldbank.org/en/projects-operations/project-procurement/P163732
14. UNICEF Supply Catalogue. Afridev tool kit, S0009328. https://supply.unicef.org/s0009328.html
15. Whave (2021). *Donors' guide to rural water service delivery.* https://static1.squarespace.com/static/5a38d07ab1ffb6da0220fb2f/t/61ebbd8373890c72a6bb5475/1642839433500/Donors+Guide+to+Rural+Water+Service-Whave-220112.pdf

Notes:
- Sources 1, 2 and 5–7 were found through search summaries. Sources 3 and 5 could not be opened in full.
- Sources 8–12 and 15 were read on the source page. Sources 13 and 14 come from search summaries only (14 was unreachable).
- Check each figure in the original document before the presentation. The Bank of Tanzania rate [12] comes from a news report of the weekly report, not from the Bank of Tanzania PDF itself.

## Change history

- 2026-11-23: first record. Baseline (inspect every pump) and threshold (0.25) decided by the team. Evidence and sources added.
- 2026-11-23: `COST_MATRIX` set (USD: `TP` 82, `FP` 20, `FN` 307, `TN` 0). Threshold changed from 0.25 to 0.15 (lowest expected cost). Corrected the 0.25 reasoning. Added the sensitivity table. Notebook run again: all four criteria met.
- 2026-11-23: added the budget view as the main business result (notebook Section e, Section a and the findings).
- 2026-11-23: replaced the assumed USD 20 trip with a researched trip cost of USD 39 (fuel, vehicle, wages, tools; sources 8–15). `COST_MATRIX` is now `TP` 101, `FP` 39, `FN` 326, `TN` 0. Threshold changed from 0.15 to 0.25 (lowest expected cost). Added the budget view on all 48,504 pumps with out-of-fold predictions. Notebook run again: all criteria met.
