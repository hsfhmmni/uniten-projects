# Phase 09 | Forecast extension rules

This is a separately specified, post-hoc extension after seeing Phases 06–08. It does not change [the registration](../settings.json), [the original forecasts](../FORECASTS.md) or their eight-test family. The input revision is 3e4f24a613cc53143ccf89e967fbc2016a88aef4. Fix these choices before the first extension run. No Phase 10 tests here.

## Calendar and comparisons

Use local Malaysian electricity in gigawatt-hours from the verified Phase 05 monthly series. Keep all 24 targets in 2023–2024 and the Phase 07 expanding training calendar. Refit each month for horizons 1, 3, 6 and 12. At origin o = target minus horizon months, electricity and manufacturing end at c = o minus 2 months, repeated at 3 months. These are delay assumptions. Temperature ends at o minus 1. Use exact calendar dates from January 2018 and all eligible training targets through c with complete lags, minimum 18. No tuning or later observations. Withheld future rows must leave fit inputs unchanged.

- A uses local electricity at c and 1, 2 and 11 months before c.
- B adds temperature and target month sine and cosine to A.
- C adds manufacturing production at c and c minus 2 to A.
- D adds the same manufacturing inputs to B. B and D bridge directly to Phase 07. Check every overlapping forecast within 0.000001 GWh.
- E adds a synthetic indicator at the same two dates to A. Use 20 independent Gaussian random walks starting in January 2018, cumulative standard normal increments from NumPy default_rng(99), shape (20,84), common across comparisons. These persistent but unrelated controls are generated independently of the outcome. Score each separately, then average scores, never the 20 predictions. Show the distribution of errors and number matching or beating C. This is a descriptive negative control, not a permutation p-value.

Fit both ridge regression and random forest to all five sets using the exact settings in Phase 07. Use training-only standardisation for ridge. Forest forecasts average five seeds before scoring. No indicator selection. Benchmarks are the latest available same calendar month and that level multiplied by the latest available annual growth factor (local[c] / local[c-12]), applied once. This adapts Project 2 to the delay, including at 12 months when the seasonal value is two years old.

## Measures and stability

Report overall and yearly mean absolute error (MAE), root mean squared error (RMSE), mean absolute percentage error (MAPE, absolute actual denominator) and mean absolute scaled error (MASE). Each month scale by the mean absolute seasonal difference 12 months apart in observed history through c. Report annual MAPE range and population standard deviation of individual seed MAPEs divided by seasonal benchmark MAPE for the same horizon and delay. Also report both years' economic gains. Zero denominators make the affected measure unavailable. All gains equal comparator MAE minus candidate MAE. No weighted winner.

Retain the 20 frozen annual log-growth predictions, known output scenario, previous autumn International Monetary Fund forecast and zero growth benchmark. Verify original file hashes. Add MAPE on growth (sensitive near zero and not a level error), MASE scaled by absolute first differences in observed annual log growth from 1981 through target minus 2, and equal ten-year block scores for 2005–14 and 2015–24. No annual retuning, new annual significance tests or claims of real-time replication.

## Exploratory diagnostics

Use the existing framework.significance functions on paired absolute errors with actual horizon, two-sided threshold 0.05 and one separate 14-slot Holm family at delay two only. Test C against A and D against the growth-adjusted benchmark for both algorithms at 1, 3 and 6 months, plus D against B at 6 months. Keep the original D versus B tests for 1 and 3 months untouched. No tests for the alternative delay, fake series or 12 months. Require at least max(20, 3 × horizon) complete consecutive targets. Keep missing or undefined slots at 1 internally, show unavailable. Small samples, overlapping errors and nested fits limit inference. Describe horizon dependence using the paired gains and the per-year and delay checks. Do not infer a trend test.
