# Why the manufacturing adjustment changed direction

22 December 2026 · [Registered comparisons](../results_d/REPORT.md) · [Monthly diagnostics](months.csv) · [Period summaries](summary.csv)

**Interpretation after scoring.** At the reference two-month delay, using manufacturing lowered the weight on recent electricity growth in all 18 reserved months. In early 2025, that pulled an excessive forecast closer to demand. In January–June 2026, it pushed an already low estimate further down every month. This explains the model's arithmetic. The data cannot identify why national consumption changed.

![Demand relative to the two starting forecasts, and the change in absolute forecast error](diagnostics.svg)

## Phase 16 · What could the rule have changed?

S is consumption a year earlier, G adjusts S for recent growth, E uses electricity information, and M adds manufacturing. N halves the electricity signal without adding manufacturing. From the [registered weights](../PREREGISTRATION.md), the change in the prediction is

`M − E = (G − S) × (Zi − Zy) / 8 = (N − E) + (M − N)`.

Zi and Zy measure how unusual the absolute manufacturing and electricity movements were compared with each series' own history. When G is below S, reducing the weight on G moves the forecast up. The sign of the change in absolute error also depends on where actual use falls.

| Observed period | E growth weight | M growth weight | Actual below / inside / above S–G | E error minus M error, GWh |
|---|---:|---:|---:|---:|
| 2025 pilot | 64.83% | 53.81% | 3 / 0 / 9 | +12.75 |
| First three months | 69.89% | 60.86% | 3 / 0 / 0 | +45.20 |
| Later nine months | 63.15% | 51.46% | 0 / 0 / 9 | +1.94 |
| Provisional first half of 2026 | 42.88% | 36.63% | 0 / 3 / 3 | −28.42 |

The first two subperiods partition 2025. The first quarter is an additional post-scoring description. The later nine months were registered. GWh means gigawatt-hours.

In April and June–August 2025, G was below S, and the reduced weight helped. In May and September–December, G was higher and the adjustment hurt. In provisional 2026, G exceeded S in all six months. Reducing the electricity influence alone lifted N by 43.29 GWh relative to E on average. The manufacturing term lowered M by 71.70 GWh relative to N. Using unrounded values gives a net reduction of 28.42 GWh in a period when E always underestimated demand.

### How much error could no blend avoid?

Any weighted average with weight between zero and one must lie between S and G. The smallest possible absolute error after observing actual consumption Y is `max(0, min(S,G) − Y, Y − max(S,G))`. This is a hindsight bound. It cannot be used as a competing forecast.

| Period | Mean bound | M error above bound | M mean absolute error |
|---|---:|---:|---:|
| 2025 | 340.40 | 162.22 | 502.61 |
| April–December 2025 | 359.50 | 128.80 | 488.30 |
| January–June 2026 | 345.87 | 430.76 | 776.63 |

All values in GWh. Components may differ by 0.01 after rounding. Excess over the bound is not an achievable saving. In January, February and April 2026, even the higher starting forecast fell short. In March, May and June, actual consumption was inside the range. In June, G was about 16,165 GWh against 16,144 observed, while M predicted 15,322.

At longer electricity delays, five of six provisional months exceeded both starting forecasts. The reference case's pattern of 18 lower weights does not hold for every delay pair. The original direction of the period comparisons holds across the five delays.

## Phase 17 · Research contribution and limits

This targeted search followed inspection of results. It supplements the [original review](../review/CLOSEOUT.md) without changing its screening counts. Searches on 22 December covered forecast combinations and equal weighting, breaks and forecast failure, historical data vintages, Malaysian output, commercial sales and electricity growth. The sources below were used for interpretation, without adding forecast predictors.

- [Wang and colleagues](https://doi.org/10.1016/j.ijforecast.2022.11.005) discuss forecast combinations. [Malaysian and Thai work](https://doi.org/10.11591/ijece.v15i6.pp5854-5862) precedes this use of weights. The comparison with N helps separate the manufacturing term from reducing the electricity influence.
- [Clements and Hendry](https://www.economics.ox.ac.uk/publication/295330/scopus) discuss forecasting under change. Fifteen consecutive underpredictions by E and M from April 2025 through June 2026 warrant attention. They cannot by themselves establish a structural break.
- [Croushore and Stark](https://www.philadelphiafed.org/the-economy/macroeconomics/a-real-time-data-set-for-macroeconomists-does-data-vintage-matter-for-forecasting) motivate checking data editions. The [original revision experiment and R1](../results_c/REPORT.md) quantify how both inputs and scoring values affect rankings.
- [Malaysia's 2025 economic accounts](https://www.dosm.gov.my/portal-main/release-content/gross-domestic-product-2025) show expansion in a broader economy. [Tenaga Nasional Berhad's briefing, slide 8](https://www.tnb.com.my/assets/quarterly_results/Analyst_Briefing_-_4QFY2025.pdf#page=8) discusses commercial growth and data centres. Utility sales and national local electricity consumption have different coverage. The [June 2026 production release](https://www.dosm.gov.my/portal-main/release-content/index-of-industrial-production-june-2026) reports manufacturing growth but was unavailable at the simulated March origin. None identifies the share of misses caused by data centres, weather, industry or other demand.

The contribution is a Malaysian comparison that isolates one weighting choice and traces its error to the starting forecasts, adjustment and source edition. The study cannot claim a first algorithm, general superiority, causal attribution or cost reduction. For a planning discussion, show both component forecasts and signed misses. A persistent miss beyond both endpoints raises a question about the components themselves.

### Questions for the supervisor

1. Which decision uses a national three-month estimate, and how costly is underprediction relative to overprediction?
2. Is the main contribution the limit of the component forecasts, or the sensitivity of rankings to data revisions?
3. Can first-release national consumption and genuinely issued forecasts be obtained on matching terms?

## Phase 18 · Review record

Private draft and briefing prepared separately. Supervisor comments, independent screening, statistical review, original-release records and practical thresholds remain outstanding. No message was sent. The manuscript is outside this repository.

[Verification](https://github.com/hsfhmmni/uniten-projects/actions/runs/51021531748) checked the original Stage D files and [diagnostic script](diagnose.mjs). Run `node 05-forecast-reliability/stage_e/diagnose.mjs` to verify the two tables from the saved records. No forecast or score generation job is invoked. In the tables, floor is the hindsight bound, excess is M loss above it, pp is the weight change in percentage points, shift is M minus E, shrink is N minus E and signal is M minus N. The group named first is the first quarter. No new model has been selected or tuned.
