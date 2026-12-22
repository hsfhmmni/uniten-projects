# Stage D · Reserved electricity forecasts

22 December 2026 UTC · [Lock](../stage_d/LOCK.md) · [Monthly records](monthly.csv) · [Full scores](scores.csv) · [Checksums](SHA256SUMS)

**The manufacturing rule reduced average absolute error by 2.47% in 2025.** Its advantage narrowed to 0.40% for forecasts issued after December 2024. It increased error by 3.80% during provisional January–June 2026. The direction changed across periods for all five delay pairs. No primary sign reversal occurred across delays within any one period.

## 12 · Audit and lock

The [initial audit](https://github.com/hsfhmmni/uniten-projects/actions/runs/51007344494) stopped on a historical bulletin date absent from the register. We preserved that gap and required both publication proxies at every reserved cutoff. [The corrected audit](https://github.com/hsfhmmni/uniten-projects/actions/runs/51007500522) reproduced 180 historical forecasts and verified 90 synthetic cases, including the boundary between periods, before scoring.

The [locked tree](https://github.com/hsfhmmni/uniten-projects/commit/9b8f630643fcaf755819eb2de9046fd154027dd7) contains the [evaluation code](../stage_d/evaluate.py), [comparison plan](../stage_d/plan.json), [formulas](../stage_c/methods.py), [data versions](../stage_b/sources.json) and output contract. The [opening commit](https://github.com/hsfhmmni/uniten-projects/commit/eaebb0ed135d0c10c931653f5113594b95c9ca6e) added only the lock identifier. The [single run](https://github.com/hsfhmmni/uniten-projects/actions/runs/51007724840) verified 90 unique target and delay combinations with 180 future-data checks and saved 105 summaries. The [preservation check](https://github.com/hsfhmmni/uniten-projects/actions/runs/51007952163) matched both files to the original run without scoring again. There were no failed evaluation cells.

All periods use the same fixed three-month horizon and Malaysian month-end origins. The main tables assume two months of publication lag for each series. Dates in the monthly file are timing evidence. They cannot prove the archived values were the first figures released. This retrospective pilot uses existing public records with some earlier exposure. It is separate from the proposed prospective study.

## How to read the tables

Errors and differences are in gigawatt-hours (GWh). Each pair shows the first method's mean absolute error minus the second's. A positive number favours the second rule. Percentages divide by the first method's mean absolute error. Wins are for the second method. Bias means forecast minus observed consumption. The worst quarter averages the largest three, three and two misses respectively. Omit-one columns give the range after leaving each month out in turn. Values are rounded only for display.

- S uses the same month last year. G applies recent growth. A averages them. P adjusts the mix using past errors.
- E also considers electricity movements. M shares that influence with manufacturing. EM is the sole primary comparison. N halves the electricity signal without adding manufacturing and is a separate diagnostic.
- Higher tail error means the second rule had larger misses on average in its worst quarter. This flag is independent of the overall average.

## 13 · Primary retrospective pilot, January–December 2025

M reduced mean absolute error by 12.75 GWh, winning seven months. Its advantage remained positive after removing any one month. The three largest errors averaged 898.62 GWh for M against 918.21 for E, although M's largest miss was slightly higher. M beat N by 8.23 GWh. Halving the electricity influence alone did not match M in this pilot.

S recorded the lowest mean absolute error, 444.02 GWh. M made larger errors on average than both S and A. A was closer in ten months. E and M overpredicted the first three months and underpredicted all nine remaining months.

| Rule | Mean absolute | Root mean square | Median absolute | Bias | Largest miss | Worst quarter |
|---|---|---|---|---|---|---|
| S | 444.02 | 580.75 | 295.53 | -302.49 | 1279.56 | 1039.67 |
| G | 536.04 | 636.91 | 531.72 | -161.80 | 1182.03 | 1000.90 |
| A | 490.03 | 580.50 | 495.94 | -232.14 | 1164.51 | 885.29 |
| P | 506.32 | 600.90 | 506.15 | -226.37 | 1179.37 | 933.07 |
| E | 515.37 | 604.80 | 542.74 | -219.99 | 1141.02 | 918.21 |
| M | 502.61 | 591.38 | 521.76 | -229.84 | 1153.00 | 898.62 |
| N | 510.84 | 602.63 | 524.45 | -223.18 | 1160.19 | 925.64 |

| Pair | Mean saving | Percent | Wins / ties / losses | Omit one, low | Omit one, high | Higher tail error? |
|---|---|---|---|---|---|---|
| EM | 12.75 | 2.47 | 7 / 0 / 5 | 5.16 | 16.38 | False |
| SM | -58.59 | -13.19 | 5 / 0 / 7 | -82.32 | -20.31 | False |
| GM | 33.43 | 6.24 | 7 / 0 / 5 | -3.92 | 58.06 | False |
| AM | -12.58 | -2.57 | 2 / 0 / 10 | -14.77 | -10.38 | True |
| PM | 3.70 | 0.73 | 4 / 2 / 6 | -2.96 | 5.65 | False |
| NM | 8.23 | 1.61 | 7 / 2 / 3 | 1.10 | 10.21 | False |
| SG | -92.02 | -20.72 | 5 / 0 / 7 | -139.58 | -16.39 | False |

## 14 · April–December 2025 nested check

These nine forecasts had origins after December 2024. We reused the pilot rows. They are not additional observations. The average EM difference fell to 1.94 GWh, and removing a single month could reverse the sign. **M had higher worst-quarter error despite its lower overall mean error.** G had the lowest mean absolute error, 465.23 GWh.

In a descriptive follow-up after scoring, the first three months accounted for 88.61% of the pilot's net paired difference, computed from the saved monthly EM column. Their origins were in 2024, a period already known during rule design. The later-origin check is still retrospective.

| Rule | Mean absolute | Root mean square | Median absolute | Bias | Largest miss | Worst quarter |
|---|---|---|---|---|---|---|
| S | 497.68 | 650.26 | 434.71 | -497.68 | 1279.56 | 1039.67 |
| G | 465.23 | 568.14 | 433.23 | -465.23 | 1049.46 | 842.04 |
| A | 481.45 | 594.71 | 576.35 | -481.45 | 1164.51 | 861.54 |
| P | 488.46 | 605.07 | 577.80 | -488.46 | 1179.37 | 886.61 |
| E | 490.24 | 601.26 | 615.45 | -490.24 | 1141.02 | 856.35 |
| M | 488.30 | 600.78 | 591.25 | -488.30 | 1153.00 | 873.33 |
| N | 489.35 | 602.95 | 596.63 | -489.35 | 1160.19 | 871.48 |

| Pair | Mean saving | Percent | Wins / ties / losses | Omit one, low | Omit one, high | Higher tail error? |
|---|---|---|---|---|---|---|
| EM | 1.94 | 0.40 | 4 / 0 / 5 | -3.08 | 5.57 | True |
| SM | 9.37 | 1.88 | 5 / 0 / 4 | -14.77 | 31.77 | False |
| GM | -23.08 | -4.96 | 4 / 0 / 5 | -46.80 | 3.73 | True |
| AM | -6.85 | -1.42 | 2 / 0 / 7 | -9.15 | -3.49 | True |
| PM | 0.16 | 0.03 | 3 / 2 / 4 | -3.12 | 2.01 | False |
| NM | 1.05 | 0.21 | 5 / 1 / 3 | -1.01 | 2.87 | True |
| SG | 32.45 | 6.52 | 5 / 0 / 4 | -17.40 | 78.57 | False |

## 15 · Provisional January–June 2026

M was less accurate than E each month, increasing mean absolute error by 28.42 GWh. Both underpredicted all six months. M also lost to N by 71.70 GWh, so the manufacturing signal did not improve on simply weakening the electricity signal here. G recorded the smallest average error, 449.03 GWh. The outcome series is provisional. Keep this snapshot separate if revisions arrive.

| Rule | Mean absolute | Root mean square | Median absolute | Bias | Largest miss | Worst quarter |
|---|---|---|---|---|---|---|
| S | 1016.95 | 1034.47 | 1061.88 | -1016.95 | 1243.33 | 1214.01 |
| G | 449.03 | 568.80 | 424.10 | -242.71 | 1019.61 | 869.84 |
| A | 629.83 | 696.49 | 664.38 | -629.83 | 1084.29 | 936.86 |
| P | 661.64 | 717.06 | 667.76 | -661.64 | 1098.54 | 967.10 |
| E | 748.21 | 777.22 | 762.07 | -748.21 | 1074.29 | 983.34 |
| M | 776.63 | 800.84 | 785.97 | -776.63 | 1081.02 | 991.44 |
| N | 704.93 | 745.18 | 714.91 | -704.93 | 1086.41 | 975.22 |

| Pair | Mean saving | Percent | Wins / ties / losses | Omit one, low | Omit one, high | Higher tail error? |
|---|---|---|---|---|---|---|
| EM | -28.42 | -3.80 | 0 / 0 / 6 | -32.75 | -20.85 | True |
| SM | 240.32 | 23.63 | 6 / 0 / 0 | 215.77 | 283.65 | False |
| GM | -327.60 | -72.96 | 1 / 0 / 5 | -403.93 | -233.04 | True |
| AM | -146.80 | -23.31 | 1 / 0 / 5 | -176.81 | -110.77 | True |
| PM | -114.99 | -17.38 | 2 / 0 / 4 | -141.49 | -90.25 | True |
| NM | -71.70 | -10.17 | 1 / 0 / 5 | -87.12 | -58.41 | True |
| SG | 567.92 | 55.85 | 6 / 0 / 0 | 448.81 | 670.72 | False |

## Timing sensitivity

| Electricity, manufacturing delay | 2025 EM | Apr–Dec EM | 2026 EM | 2025 SG | Apr–Dec SG | 2026 SG |
|---|---|---|---|---|---|---|
| 2, 2 | 12.75 | 1.94 | -28.42 | -92.02 | 32.45 | 567.92 |
| 3, 2 | 17.53 | 10.31 | -22.19 | -203.64 | -31.20 | 629.64 |
| 4, 2 | 11.10 | 3.50 | -34.19 | -247.60 | -50.12 | 423.84 |
| 3, 3 | 22.00 | 7.25 | -26.07 | -203.64 | -31.20 | 629.64 |
| 4, 4 | 26.80 | 5.69 | -17.98 | -247.60 | -50.12 | 423.84 |

The 2025 EM range was +11.10 to +26.80 GWh. The nested range was +1.94 to +10.31 GWh. The provisional range was −34.19 to −17.98 GWh. The nested seasonal versus growth comparison changed sign when electricity arrived later. At delays of four months for electricity and two for manufacturing, M also trailed N by 0.16 GWh in that subset, so reduced electricity influence could explain its small advantage there.

## Reference monthly forecasts

| Target | Issue month | Latest inputs | Actual | E | M | EM saving |
|---|---|---|---|---|---|---|
| 2025-01 | 2024-10 | 2024-08 | 14252.97 | 15087.01 | 14990.78 | 96.24 |
| 2025-02 | 2024-11 | 2024-09 | 13708.16 | 14178.18 | 14160.42 | 17.76 |
| 2025-03 | 2024-12 | 2024-10 | 14818.79 | 15286.94 | 15265.34 | 21.60 |
| 2025-04 | 2025-01 | 2024-11 | 14693.48 | 14588.51 | 14601.10 | 12.59 |
| 2025-05 | 2025-02 | 2024-12 | 15555.66 | 15412.46 | 15385.34 | -27.12 |
| 2025-06 | 2025-03 | 2025-01 | 14959.40 | 14343.95 | 14368.15 | 24.20 |
| 2025-07 | 2025-04 | 2025-02 | 15701.27 | 15054.69 | 15096.75 | 42.06 |
| 2025-08 | 2025-05 | 2025-03 | 15194.65 | 14887.34 | 14913.72 | 26.37 |
| 2025-09 | 2025-06 | 2025-04 | 14358.41 | 14332.83 | 14323.07 | -9.75 |
| 2025-10 | 2025-07 | 2025-05 | 15994.88 | 14853.86 | 14841.88 | -11.98 |
| 2025-11 | 2025-08 | 2025-06 | 14856.75 | 14208.28 | 14194.80 | -13.48 |
| 2025-12 | 2025-09 | 2025-07 | 15285.07 | 14505.49 | 14480.03 | -25.47 |
| 2026-01 | 2025-10 | 2025-08 | 15401.94 | 14327.65 | 14320.92 | -6.74 |
| 2026-02 | 2025-11 | 2025-09 | 14482.16 | 13741.96 | 13731.85 | -10.11 |
| 2026-03 | 2025-12 | 2025-10 | 15594.70 | 15176.39 | 15136.12 | -40.27 |
| 2026-04 | 2026-01 | 2025-11 | 15936.81 | 15044.42 | 15034.96 | -9.46 |
| 2026-05 | 2026-02 | 2025-12 | 16530.46 | 15950.32 | 15884.07 | -66.24 |
| 2026-06 | 2026-03 | 2026-01 | 16144.08 | 15360.14 | 15322.46 | -37.68 |

## Scope

The delay scenarios reuse observations. No periods were pooled, no rules were retuned, and no tests or resampling were applied to these short periods. The original bulletin substitutions and R1 remain historical checks. The figures describe forecast error, with no established causal effect, statistical superiority or financial benefit. No prospective collection has started. Stage E is pending.
