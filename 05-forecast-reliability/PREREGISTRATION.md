# Phase 04 • Research registration v1.0

**Can manufacturing indicators improve the reliability of electricity consumption forecasts in Malaysia?**

This is a versioned GitHub registration before implementing the proposed forecasts or scoring the reserved months. [Settings](settings.json) fix the numerical choices. The text specifies how to apply them. A disagreement stops execution until a dated amendment resolves it. See [the technical record](DETAILS.md) for the commit and checks.

## 1. What we knew and what we can claim

The [earlier audit](https://github.com/hsfhmmni/uniten-projects/tree/4bfee3a5417940504e095fc45c3b2d09b3682018/readiness) and [Phase 03](DATA_FEASIBILITY.md) informed the horizon, signal direction, 2022 split and delay grid. The original seasonal and growth forecasts, their relative errors and the source conflict were already examined. The raw archives already contained later observations. Some appeared while inspecting a bulletin. No proposed model comparison on the later months preceded this registration. The 2025 exercise is a retrospective pilot. An independent claim requires predictions recorded in advance. No supervisor approval or external registry endorsement is implied.

The target is national monthly **local electricity consumption** in gigawatt-hours (GWh), including commercial and domestic use as defined in [the data report](DATA_FEASIBILITY.md). The decision is how much recent growth to carry into a three-month forecast. It does not address peak capacity, costs, causal effects or utility performance. Here reliability means smaller absolute errors, with large misses and stability reported separately.

## 2. Questions, contrasts and decision rules

| Question | Registered comparison | Status |
|---|---|---|
| 1. When does growth help? | Seasonal versus growth errors across 2020–22 and 2023–24 | Descriptive replication of a known pattern |
| 2. Do large factory-output changes warn of losses? | Correlation between the magnitude of available manufacturing growth and seasonal minus growth absolute error | Exploratory. Expect a negative association |
| 3. Does the manufacturing forecast compete with simple alternatives? | M against S, G, equal average A and past-error blend P | Secondary |
| 4. Does manufacturing add information beyond electricity history and past performance? | **M against matched electricity-only E** | **Sole primary comparison** |
| 5. Does the conclusion change with publication timing or source? | Same comparisons in the prespecified scenarios below | Sensitivity only |

Question 4 isolates the requested economic contribution more closely than a comparison against a single fixed rule. It takes priority over the earlier broad question about beating benchmarks. The directional expectation is positive mean savings. The prospective null is zero expected paired saving, with a two-sided alternative so deterioration is visible. Evaluate the specific weighting rule only. Failure cannot establish that all manufacturing information is useless.

## 3. Information available on each date

Let t denote a target calendar month. Issue the forecast at the end of month o = t − 3, using Malaysian time. Subtract months by calendar date. For a delay pair (b, d), the most recent electricity month is e = o − b and manufacturing month is m = o − d. The primary pair (2, 2) continues Project 4 for comparison. It is an assumed scenario. A publication date overrides assumptions only in the separate real-time exercise.

Use the archived local series Y and the unadjusted manufacturing Industrial Production Index I, section C, absolute series. The [settings](settings.json) reference earlier fingerprints so a change is detectable. Phase 05 must verify files and record the manifest separately. Do not change raw data. Stop for missing, duplicate, nonpositive, misaligned or nonfinite required observations. No interpolation, backward filling, use of future revisions as if contemporaneous, or substituting later dates for missing months. Archived values simulate delays with a fixed data version.

**Example.** For January 2025, issue at October 2024 month-end. At delay (2, 2), both cutoffs are August 2024. The seasonal anchor is January 2024. Growth compares August 2024 with August 2023. The most recent eligible error is for August 2024. No September–December 2024 outcomes enter this calculation.

## 4. Six forecasts, no fitted coefficients

All methods use the same two starting forecasts. S = Y[t−12]. G = S × Y[e] / Y[e−12]. Each final prediction is S + w × (G − S). Do not round inputs, forecasts or weights before scoring.

**Past performance.** For each of the 12 target months j from e−11 through e, replay S and G at j's original forecast origin with the same delay pair. Use only errors whose target was observable by o. Let Ls and Lg be the sums of their absolute errors. Define B = (Ls − Lg)/(Ls + Lg), or zero if the denominator is zero. Positive B favours growth. Recreate past forecasts using their own cutoffs, never today's latest growth ratio.

**Size of the movement.** For each series X at its cutoff k, define u[k] = |X[k]/X[k−12] − 1|. Compare this with the 24 annual magnitudes from k−24 through k−1 on that series alone. R is the count strictly smaller plus half the count tied, divided by 24. Use unrounded values and exact ties. Define Z = 1 − 2R. An unusually large movement lowers Z. Compute Zy for electricity at e and Zi for manufacturing at m. There is no fitted threshold.

| Code | Growth weight w | What it tests |
|---|---|---|
| S | 0 | Same month last year |
| G | 1 | Carry forward the latest growth rate |
| A | 0.5 | Simple average |
| P | 0.5 + 0.25 B | Past errors alone |
| E | P's weight + 0.25 Zy | Past errors and electricity fluctuations |
| M | P's weight + 0.25 (Zy + Zi)/2 | Share the fluctuation weight equally with manufacturing |

The two adaptive terms each have a maximum influence of 25 percentage points. That keeps w between zero and one without optimisation. M and E have identical weight limits. They coincide when the two ranks agree. M differs from E by at most 25 percentage points. Adding manufacturing also halves the electricity rank's influence. To distinguish information from simple shrinkage, report a **diagnostic** weight equal to P's weight + 0.125 Zy (neutral manufacturing rank). This diagnostic is outside the six-method ranking and test family. If M fails to beat it, explicitly flag that shrinking the electricity signal could explain a gain over E.

These are transparent design choices fixed without optimising their coefficients on historical errors. Keep them unchanged even if development results are poor. No machine learning selection, threshold search, other economic features or fuzzy ranking will determine the primary result.

## 5. Evaluation calendar and protection against leakage

| Target months | Count | Allowed use |
|---|---:|---|
| January 2020–December 2024 | 60 | Existing S/G comparison and signal description only |
| January 2022–December 2024 | 36 | Common complete-history exploration for all methods |
| January–December 2025 | 12 | Sole primary retrospective pilot |
| April–December 2025 | 9 | Nested check restricting origins to after December 2024 |
| January–June 2026 | 6 | Provisional report, separate from 2025 |

The two 2025 rows overlap. Never add their counts, pool the provisional months to rescue a weak result, or count alternate delays as additional observations. The first three 2025 targets have origins in 2024. Their rule design benefited from later knowledge even though individual inputs are date-restricted. The April subset still is not prospective.

Before Phase 13, lock code, data versions, input checks, comparison list and output format in a dated commit. Rebuild inputs after masking everything later than each cutoff. Require identical predictions and store the latest contributing dates. Historical implementation tests may use synthetic data and 2018–24 only. For validation, advance one calendar month at a time. Newly eligible past errors may update the fixed rule automatically. No manual adjustments or selection after seeing intermediate losses. Score each reserved period once in its designated phase. Retain all forecasts, raw paired losses, exceptions and failures. An implementation defect requires a recorded correction, the initial output and a separately labelled rerun.

## 6. Scores and uncertainty

For each month compute absolute error |Y[t] − forecast|. Primary saving D[t] is E's error minus M's error. Report the arithmetic mean of D in GWh, and 100 times that mean divided by E's mean absolute error (MAE). If the denominator is zero report the percentage as unavailable. Use the same sign for each secondary comparator. Positive means M has smaller average error. A zero difference is a tie.

Show per-method MAE, root mean squared error, median absolute error, mean signed error (forecast minus observed), maximum absolute error and mean of the largest ceiling(n/4) absolute errors. Show paired monthly differences, win/tie/loss counts and the range of mean savings after omitting each single month. Flag higher tail error even with lower MAE. Do not call a smaller MAE a reduction in large misses without separate evidence. No operational value threshold has been supplied. Label only the direction and size of a pilot difference, never a statistically established improvement or cost saving.

For question 2 report Pearson and average-rank Spearman correlations over the 60 development targets and the two historical periods. Report the partial Pearson correlation by removing an intercept and absolute electricity growth at e from each variable via least squares. Use the same paired dates. Undefined variance or rank deficiency means unavailable. These are historical diagnostics.

For the 36-month development series only, report descriptive middle 95% ranges of resampled mean D. Use 10,000 draws for each block length 6 and 12 with moving and circular blocks. For each combination, restart NumPy Generator(PCG64(4317)), draw independent uniform starts with replacement in a draws-by-blocks matrix, take contiguous blocks, and use linear 0.025 and 0.975 quantiles. Ordinary starts run from 0 to n−length inclusive. Circular starts run from 0 to n−1 and wrap. Use complete paired months. No formal inference or resampling for the 12, nine or six-month subsets. Never treat these ranges as proof of a break.

## 7. Data uncertainty and source sensitivity

Use the entire predeclared grid. Report every result, including adverse ones. Never select the best source or delay. For every scenario recompute all affected inputs, annual ratios, ranks, past errors and predictions from the prescribed input path. Use identical target months and units.

1. **Timing.** Repeat the archived analysis with (3, 2), (4, 2), (3, 3), (4, 4). The first number applies to both electricity inputs and error availability. Report how E versus M and S versus G change. If the primary contrast changes sign, describe it as delay-sensitive. Record available publication dates separately. A version's modification date cannot establish when each observation first appeared.
2. **Source grid, historical only.** Cross all five delays with four paths on the 36 common months and the 24-month 2023–24 subset. (a) Archived OpenDOSM inputs and target throughout. (b) Substitute January 2023–December 2024 local totals from Table 5.5 of the January 2026 bulletin for both input and scoring. (c) Substitute those observations only for inputs, including previous error updates, while scoring against archived local totals. (d) Keep archived inputs and error updates and substitute only the scoring target. Use no post-2024 bulletin outcomes. Use S/G on the longer historical span for replication. The mixed paths separate a changed target from changed information. They do not represent internally consistent official histories.
3. **Boundary and exceptions.** Do not backfill earlier months. For S/G separately identify months whose seasonal anchor, target and both electricity ratio dates fall inside the overlap. The full adaptive rule needs pre-overlap history. No fully bulletin-only adaptive evaluation is possible here. Also report historical results omitting January 2023 and January 2024 from scoring only. Keep the input timeline intact. Compare leave-one-year-out means for the 36 months. Repeat question 2 with manufacturing magnitudes at least 0.20 omitted from the correlation only. No missing or extreme month may be deleted from the primary score.
4. **Reconciliation.** Verify the [bulletin](https://www.dosm.gov.my/uploads/release-content/file_20260329212420.pdf#page=106) version, month order, units, 24 local observations and component sums within 0.11 GWh of reported local totals. Compare private generation and commercial differences alongside domestic and public values. Flag generation component differences over 0.2 GWh. Report the observed discrepancies without repairing either release. Require the two decimal-place annual aggregates of differences to match the [audit](DATA_FEASIBILITY.md) within 0.01 GWh. If the bulletin is unavailable or its version differs, mark that scenario blocked and withhold source-robust claims.
5. **Revision tracking.** Historical pilot scores refer to the identified archive. Keep dated snapshots, first release and revision status separate. Once a later version covering the same months is available, rescore unchanged archived predictions against the updated target and separately replay inputs using the updated version. Label these descriptive revisions. A clarification from DOSM, incompatible definition or proposed backfill requires an amendment before use. Never overwrite an earlier score.
6. **Interpretation.** Report the range and all signs of savings. A loss or tie in any historical source scenario prevents the claim of improvement across all tested sources. No historical sensitivity result certifies robustness on later months. Keep forecasting evidence separate from explanations of the economy.

## 8. Prospective follow-up

This is a future design, not an activated forecast service. After a dated launch declaration and an implementation lock, use the next 48 consecutive calendar month-end origins, starting with the first complete month following the declaration. Record predictions before each deadline with timestamp, code version and archived public inputs. Score the first published OpenDOSM local consumption figure for each target. No peeking-based stopping, horizon changes, restarts or backdating. This fixed observation budget is a design choice with no power guarantee.

Use the latest month of each series actually published at the origin and its then-available history. Require the seasonal anchor to be available. Use the most recent 12 consecutive observable target errors of S and G, with first-release outcomes and forecasts logged at their own origins. Collect a warm-up record before declaring launch if those original forecasts and source snapshots do not exist. Never reconstruct missing live predictions from revised history. Log delays, missing forecasts and failures. If any of the 48 paired observations cannot be obtained, report incomplete coverage descriptively and withhold the formal decision. Revisions cannot replace first-release primary scores.

Only after all first releases arrive, import diebold_mariano and holm from framework/significance.py. The sole primary test is two-sided at 0.05 on chronological absolute losses (E first, M second), horizon 3. Report the difference, statistic and p-value. The shared procedure handles dependence through lag two. Longer dependence is possible. Also show both paired block ranges from section 6 on the 48 observations. A positive mean and primary p below 0.05 permit evidence of lower average error for this rule under this test. If the block ranges include zero or conflict, describe the result as sensitive to dependence assumptions. A negative significant result favours E. Otherwise report insufficient evidence. Undefined statistics cannot support superiority.

For secondary comparisons against S, G, A and P, put each control first. Use the same two-sided test and Holm adjustment across four slots at family level 0.05. Supply 1 for undefined slots to preserve family size, then label those slots unavailable. These comparisons cannot rescue the primary test. Do not infer economic significance, causality or general superiority from a rejection.

## 9. Change control

This text and settings are the original v1.0 record. Keep the commit accessible. Log the date, author, original rule, change, reason, data seen, affected outputs and new commit in [the amendment register](AMENDMENTS.md). Identify all results informed by prior outcomes as exploratory. Report unexpected costs, data access failures and negative findings. No tuning against the reserved outcomes, replacement primary target or silent changes. The next activity, if authorised, is Phase 05 data versioning and access separation.
