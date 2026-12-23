# Stage C · Did manufacturing improve the three-month forecast?

22 December 2026 · [Original protocol](../PREREGISTRATION.md) · [Effective amendment](../METHOD_V1_1.md) · [Separate R1 protocol](../supplement/R1.md) · [Run and full tables](https://github.com/hsfhmmni/uniten-projects/actions/runs/51005759471)

**On the 36 development months, the manufacturing rule reduced average absolute error by 46.58 gigawatt-hours (GWh), or 7.47%, against the matched electricity-only forecast.** The benefit came from 2023–24. It reversed in 2022 and in one source-and-delay test. This is a historical comparison using revised data. The 2025 pilot and 2026 provisional periods remain unscored.

## 08 · Implementation

At each Malaysian month-end we simulated a forecast three months ahead. The reference scenario allows two months for each publication. For December 2024, that means a September issue and inputs through July. Each prediction blends last year's corresponding consumption and a growth adjustment. The [implementation](../stage_c/methods.py) replays the 12 eligible past errors at their own issue dates. It ranks absolute annual movements against the preceding 24 movements with half credit for ties. The manufacturing variable is the unadjusted manufacturing Industrial Production Index.

The [offline run](https://github.com/hsfhmmni/uniten-projects/actions/runs/51005759471/job/157470576848) reproduced 11 Stage B file fingerprints and passed 2,400 input masking checks. We recomputed forecasts after deleting later values from each series. A [second calculation](../stage_c/crosscheck.py) directly indexed calendar months and checked forecasts, losses and paired differences for 1,200 original and 8,400 R1 monthly records. The same assistant wrote both calculations. These repeated replays are computational checks, not independent data or external review.

## 09 · Growth and the economy

Carrying forward growth **increased** mean absolute error by 365.30 GWh in 2020–22 and **reduced** it by 281.56 GWh in 2023–24. Across all 60 months it increased error by 106.56 GWh. These periods were already known when the question was chosen.

The table relates the magnitude of manufacturing growth available at the forecast date to the seasonal rule's absolute error minus the growth rule's absolute error. A negative number means growth adjustment tended to do worse relative to the seasonal rule when factory output moved unusually far in either direction.

| Months | Count | Pearson | Spearman rank | Pearson after adjusting for electricity movement |
|---|---:|---:|---:|---:|
| 2020–24 | 60 | −0.704 | −0.479 | −0.535 |
| 2020–22 | 36 | −0.737 | −0.325 | −0.060 |
| 2023–24 | 24 | −0.593 | −0.543 | −0.597 |
| 2020–24 excluding movements of 20% or more | 56 | −0.596 | −0.371 | −0.543 |

[All reference correlations](corr.csv). Dropping four extreme movements from this diagnostic changed the early adjusted association to +0.088. The early relationship largely overlaps with electricity's own movement. The later association persisted after adjustment. No dates were dropped from primary scoring. These associations do not establish that manufacturing caused electricity errors.

## 10 · Same 36 target months, January 2022–December 2024

All errors below are in GWh. Bias means forecast minus actual, so negative values indicate underprediction. The last column averages the nine largest absolute misses for each rule.

| Rule | Mean absolute | Root mean square | Median absolute | Bias | Largest | Worst quarter |
|---|---:|---:|---:|---:|---:|---:|
| S · Same month last year | 774.75 | 934.68 | 739.25 | −770.62 | 2,075.11 | 1,471.21 |
| G · Full growth | 667.46 | 860.41 | 520.70 | +26.14 | 2,248.46 | 1,471.39 |
| A · Equal blend | 608.95 | 746.97 | 467.31 | −372.24 | 1,743.51 | 1,221.87 |
| P · Recent errors | 620.46 | 752.94 | 496.23 | −369.22 | 1,780.90 | 1,207.95 |
| E · Electricity only | 623.65 | 761.91 | 477.69 | −457.29 | 1,849.99 | 1,248.80 |
| M · Electricity and manufacturing | 577.07 | 720.87 | 412.27 | −411.05 | 1,843.08 | 1,193.76 |
| N · Reduced electricity influence, diagnostic only | 620.05 | 752.89 | 527.37 | −413.25 | 1,815.45 | 1,222.78 |

[Paired reference scores](score.csv). Positive savings mean the second rule in each pair made smaller absolute errors on average. The win counts are for that second rule.

| Comparator against M | Mean saving | Percent | M wins / ties / losses |
|---|---:|---:|---:|
| E · Main comparison | 46.58 | 7.47% | 21 / 1 / 14 |
| S | 197.68 | 25.52% | 27 / 0 / 9 |
| G | 90.39 | 13.54% | 15 / 0 / 21 |
| A | 31.88 | 5.23% | 15 / 0 / 21 |
| P | 43.39 | 6.99% | 24 / 1 / 11 |
| N · Diagnostic | 42.98 | 6.93% | 23 / 1 / 12 |

Halving the electricity signal alone reduced E's error by only 3.60 GWh. Manufacturing improved further on that diagnostic. M still underpredicted by 411.05 GWh on average. The equal blend was closer in 21 months and had a smaller maximum miss. M had the lower average of the worst nine errors. Full growth slightly raised worst-quarter error against S despite reducing average error on these 36 months.

**Stability.** Omitting any one month left the main saving between 40.57 and 53.02 GWh. Omitting 2022, 2023 or 2024 left 77.82, 43.48 or 18.44 GWh respectively. Excluding January 2023 and January 2024 from scoring alone left 45.95 GWh. The saving was −15.90 GWh during 2022 and +77.82 GWh over 2023–24.

| Block length | Moving middle 95% | Circular middle 95% |
|---|---:|---:|
| 6 months | 4.10 to 103.21 | 3.31 to 96.57 |
| 12 months | −4.57 to 114.87 | −3.47 to 104.90 |

[Resampling results](block.csv). Each combination used 10,000 draws and restarted the registered generator at seed 4317. Both year-long block ranges include zero. These descriptive ranges cannot establish statistical superiority.

## 11 · Original source and timing checks

Mean E minus M absolute error in GWh over 2022–24. Delays show electricity first and manufacturing second. Only the January 2026 bulletin values for 2023–24 enter the substitutions. Input changes include past error updates.

| Delays | Archive | Both changed | Inputs only | Scoring only |
|---|---:|---:|---:|---:|
| 2, 2 | 46.58 | 30.40 | 39.14 | 23.65 |
| 3, 2 | 57.51 | 40.61 | 39.37 | 21.79 |
| 4, 2 | 60.38 | 26.06 | 40.88 | 14.34 |
| 3, 3 | 40.60 | 30.41 | 29.58 | 9.38 |
| 4, 4 | 22.48 | 15.80 | 16.94 | −1.09 |

[Original grid](grid.csv). All five archived comparisons favoured M. Changing scoring values alone at four months' delay for both series reversed the sign. This mixed path isolates sensitivity to the target definition. It precludes a claim of improvement across all scenarios. The 2023–24 E versus M subset stayed positive from 6.56 to 92.71 GWh. M also outperformed N on average across the 20 common-window scenarios, by 4.26 to 44.68 GWh.

For S versus G in 2023–24, changing both inputs and scoring reduced the two-month saving from 281.56 to 161.05 GWh. At a four-month electricity delay it flipped from +91.19 to −86.90 GWh. Only seven, six and five targets respectively at electricity delays two, three and four have all seasonal and growth dates inside the overlap. On the seven two-month targets, growth lost by 230.79 GWh on the archive and 242.85 GWh with both changed. No adaptive comparison has complete bulletin history. See [source reconciliation](../SUPPLEMENT.md) and [timing limits](../LIMITS.md).

## Separate R1 results · earlier electricity revisions

We tested seven issues separately, with all five delays and four source paths. The 280 planned cells include repeated archive controls. The extra 140 rows for 2022 are nested breakdowns. All files matched their fingerprints. All 176 printed rows passed the coverage and component checks for 31 distinct months, January 2020–July 2022. The remaining months retain archived data. We never combined editions or mixed R1 with the original substitution.

| Delay | Growth saving 2020–22 | M saving 2022–24 | M saving in 2022 alone |
|---|---:|---:|---:|
| 2, 2 | −370.37 to −319.81 | 41.91 to 46.58 | −18.95 to −15.90 |
| 3, 2 | −287.77 to −250.94 | 51.53 to 57.51 | −17.23 to −12.90 |
| 4, 2 | −206.32 to −189.94 | 42.89 to 60.38 | −12.19 to −1.80 |
| 3, 3 | −287.77 to −250.94 | 35.71 to 40.60 | −16.28 to −12.42 |
| 4, 4 | −206.32 to −189.94 | 20.61 to 22.48 | −22.13 to −16.04 |

[Ranges by delay](R1.csv) · [All editions and paths at the reference delay](edition.csv). Growth lost to the seasonal rule in every early comparison. M beat E in every common-window R1 comparison and lost in every 2022 breakdown. No R1 sign changed versus its matched control. The largest absolute change to the common-window saving was 17.49 GWh. Average absolute changes to M predictions reached 64.99 GWh. In the two-month case changing only the scoring values left the common-window saving at 46.58 GWh across all editions. The July 2022 issue reduced it to 41.91 GWh when inputs changed.

The R1 results leave the original four-month exception intact. R1 was registered after seeing earlier source discrepancies. These are exploratory substitutions of published values, sometimes from issues released after the simulated forecast. No full first-release history, independent national validation or operational value threshold was available.

## Reproduction and file guide

[Analysis commit](https://github.com/hsfhmmni/uniten-projects/commit/8e996a44a01dbb0716a42565b014565b599b7174) · [Workflow](../../.github/workflows/p5-stage-c.yml) · [Output fingerprints](digests.json). Run the historical workflow on the research branch with full history. It checks the registration, rebuilds the development files, checks the bulletin versions and transfers only development data and scripts to a clean runner. The forecast process runs without external network access. PDF retrieval needs the network in the first job.

Download [stage-c-historical](https://github.com/hsfhmmni/uniten-projects/actions/runs/51005759471/artifacts/17523074912) while retained by GitHub through 22 March 2027. The six full-precision files can be rebuilt with the workflow while the pinned sources remain accessible. The linked compact tables in this folder retain the logged results rounded to six decimals.

- `monthly.csv` and `r1_monthly.csv` contain origins, latest input dates, annual movements, weights, predictions, actuals, absolute losses and paired differences. The first 24 targets have only S and G. Each R1 monthly series carries the full replay timeline. Use the prespecified scoring windows.
- `scores.csv` contains the original 1,180 comparison rows including omissions. The inside-overlap restriction applies to S versus G. Automatically generated adaptive rows on that subset are extra diagnostics and do not establish full adaptive coverage.
- `correlations.csv` and `ranges.csv` give all scenarios. The full period is 2020–24, early is 2020–22, late is 2023–24 and common is 2022–24.
- `r1_scores.csv` records each comparison, covered targets, changed inputs and targets, forecast differences, changes in savings and sign switches. The nested rows are 2022 alone.

No registered rule was changed. No Stage D implementation lock, pilot scoring, prospective launch or publication decision was made.
