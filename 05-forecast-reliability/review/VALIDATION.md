# Can the planned comparison distinguish skill from chance?

[Plan recorded before simulation](PLAN.md) · [Code](design.py) · [Run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50805119199/job/156788788107)

**Recommendation for review.** Keep the registered calculation visible. Before seeing any reserved scores, consider a dated amendment requiring descriptive wording even for the future live comparison if the test remains unreliable. A low p-value alone could mislead. No amendment has been adopted. The historical pilot remains descriptive.

## What 48 monthly forecasts buy us

Imagine the difference between the two absolute errors has standard deviation one. Its correlation k months apart is ρᵏ. The variance of its average is v = (n + 2 Σ (n−k)ρᵏ)/n², summing k from 1 through n−1 by counting pairs. The equivalent number of independent observations is 1/v. With Gaussian errors and known variance, an approximate shift for 80% probability of detection at a two-sided 5% threshold is (1.960 + 0.842)√v. Units are standard deviations of the difference. Conversion to gigawatt-hours requires an actual scale.

| Months | ρ | Equivalent months | Shift |
|---:|---:|---:|---:|
| 12 | 0 | 12.0 | 0.809 |
| 12 | 0.3 | 6.84 | 1.071 |
| 12 | 0.6 | 3.55 | 1.486 |
| 12 | 0.8 | 2.04 | 1.964 |
| 48 | 0 | 48.0 | 0.404 |
| 48 | 0.3 | 26.21 | 0.547 |
| 48 | 0.6 | 12.49 | 0.793 |
| 48 | 0.8 | 5.88 | 1.156 |

## Planned test under controlled conditions

Seed 50401. For each correlation we generated 10,000 stationary Gaussian series of 48 differences d, reusing noise across shifts. Artificial losses max(d,0) and max(−d,0) give exactly d. A positive value favours the manufacturing rule M over the electricity rule E. We used the shared two-sided Diebold–Mariano test at horizon three with its small-sample correction. Undefined tests count as no rejection. Positive and negative columns split all rejections by direction.

| ρ | Mean | Trials | Reject | Positive | Negative | Undefined |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 10000 | 747 | 366 | 381 | 28 |
| 0 | 0.25 | 10000 | 4210 | 4209 | 1 | 28 |
| 0 | 0.5 | 10000 | 9105 | 9105 | 0 | 28 |
| 0.3 | 0 | 10000 | 760 | 379 | 381 | 0 |
| 0.3 | 0.25 | 10000 | 2747 | 2734 | 13 | 0 |
| 0.3 | 0.5 | 10000 | 7237 | 7237 | 0 | 0 |
| 0.6 | 0 | 10000 | 1172 | 627 | 545 | 0 |
| 0.6 | 0.25 | 10000 | 2428 | 2352 | 76 | 0 |
| 0.6 | 0.5 | 10000 | 5411 | 5404 | 7 | 0 |
| 0.8 | 0 | 10000 | 2410 | 1223 | 1187 | 0 |
| 0.8 | 0.25 | 10000 | 3164 | 2769 | 395 | 0 |
| 0.8 | 0.5 | 10000 | 5059 | 4954 | 105 | 0 |

At equal accuracy, rejection rates were 7.47%, 7.60%, 11.72% and 24.10%. The corresponding false wins for M alone were 3.66%, 3.79%, 6.27% and 12.23%. Simulation standard errors are at most 0.5 percentage points per cell. Even independent noise produced too many rejections. Estimating variance from only 48 months introduces uncertainty and the unweighted sum through lag two can be nonpositive. Persistent differences also carry information beyond two lags. See [small-sample variance problems](https://www.sciencedirect.com/science/article/abs/pii/S0169207017300559) and [Coroneo and Iacone](https://ideas.repec.org/a/wly/japmet/v35y2020i4p391-409.html).

The nonzero rows measure rejection frequency under this distortion. These invented differences isolate the test. They cannot establish actual forecast accuracy, dependence or statistical power for Malaysia.

## Follow-up after seeing the diagnostic

[Calibration code](calibration.py). We tried a deliberately cautious threshold for √48 × |mean difference| / sample standard deviation. Seed 50402 gave 50,000 null trials per correlation. The four 95th percentiles were 2.0001, 2.7560, 4.1702 and 6.7139. We froze the largest before fresh trials with seed 50403. Entries below count rejections at each shift. Seasonal noise shares a shock across repeated calendar months. Heavy noise uses scaled Student t innovations with four degrees of freedom. Overlap averages three consecutive shocks and standardises the result.

| ρ parameter | Noise | Trials per shift | Zero | 0.25 | 0.50 |
|---:|---|---:|---:|---:|---:|
| 0 | normal | 20000 | 0 | 0 | 83 |
| 0.3 | normal | 20000 | 0 | 24 | 385 |
| 0.6 | normal | 20000 | 50 | 295 | 1687 |
| 0.8 | normal | 20000 | 996 | 1734 | 4113 |
| 0.45 | normal | 20000 | 4 | 74 | 815 |
| 0.9 | normal | 20000 | 3850 | 4644 | 6681 |
| 0 | seasonal | 20000 | 4 | 74 | 930 |
| 0.6 | heavy | 20000 | 37 | 300 | 2084 |
| 0 | overlap | 20000 | 12 | 132 | 1172 |

At ρ = 0.8, false alarms fell to 4.98% but only 20.57% of half-unit shifts were detected. At 0.9, outside calibration, false alarms reached 19.25%. We do not recommend this replacement. Any future alternative needs a separate plan, realistic shared forecast errors, overlapping windows, revisions, seasonal dependence and a fresh evaluation of both false alarms and missed effects. Selecting a test after inspecting actual scores would undermine the comparison.

## Independent verification protocol

The 2025 twelve-month pilot, its nested nine months from April and the six provisional months in early 2026 cannot establish independent replication. The windows share sources, some bulletin material has already been visible and revisions change historical comparisons. Keep all three descriptive. A second publication of the same series checks transcription and revisions only.

1. Ask a separate reviewer to reproduce the synthetic checks and independently implement the formulas on invented examples before seeing scores. Resolve differences in a dated record. No external sign-off has occurred.
2. Before launch, archive original seasonal and growth forecasts (S and G) until 12 consecutive first-release errors are observable. Verify sufficient prior history for both ranks. With an assumed two-month delay and three-month horizon, warm-up origins 0–11 finish reporting around month 16. A declaration then could start evaluation at month 17. Origins 17–64 finish reporting around month 69. Actual publication dates control eligibility.
3. Declare the implementation version and next 48 consecutive month-end origins in advance. A reviewer should hold an immutable timestamped copy of each forecast before outcomes appear. Use one record per origin with these fields.

```text
origin_utc,target_month,deadline_utc,code_commit,input_archive_hash,latest_electricity_month,latest_manufacturing_month,S,G,E,M,forecast_hash,receipt_utc,status
```

4. Keep a separate append-only outcome ledger with target month, first release time, source link, file hash, value, unit and later revision records. A reviewer verifies hashes and timestamps, then independently scores first releases and reconciles every discrepancy. Preserve losses and failures in either direction. No restarts, backfills or early stopping. An incomplete pair prevents a formal decision.
5. A new provider would additionally need matching geography, monthly energy definition, calendar, units and release history. A regional pilot would require its own protocol. There is no verified independent national replication here.
