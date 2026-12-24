# Stage J | Forecast calculations

The [base protocol](../../registration/PROTOCOL.md) fixes the formulas in H3–H6. [A1](../../registration-v2.1.0/A1.md) and [A2](../../registration-v2.1.0/A2.md) govern their scope. No fitted machine learning, additional model or parameter search is registered.

## Inputs

Call `models.predict(blocks, lag, separate=False)` once per eligible issue. A block contains electricity and manufacturing arrays of exactly 37 positive finite monthly levels each, oldest first. The caller checks timestamps, missing dates, editions, arm eligibility and history fingerprints. Overlapping electricity levels must agree. Dated manufacturing editions can revise earlier levels.

For issue o and lag d, let e = o−d. The first w blocks correspond to feedback targets e−w+1 through e. Their raw issue months are each target minus three. The final block belongs to o. For d = 2 and w = 12 the earlier issue months run from o−16 through o−5. The last historical block ends at o−7 and the current block ends at o−2. The current electricity history supplies matured feedback. Live feedback uses the single current capture restricted to each earlier cutoff.

## Outputs

- S uses the target month last year. G carries recent annual electricity growth forward. A averages them.
- P weights the anchors by their prior 12 monthly absolute errors. E also uses the rank of recent electricity movement. F0 halves that rank's influence. F1 adds the manufacturing rank to F0's weight.
- C0 and C1 add the same median signed F0 error to their respective raw inputs, then floor negative forecasts at zero.
- The no-correction diagnostic uses F0 and F1. For the separate-correction diagnostic, `separate=True` replaces C1's shift with its own median signed F1 error. C0 stays fixed. Run this only on the two historical main clocks with twelve feedback errors. Restrict six- and twenty-four-error variants to their main lags.

`models.details` returns the predictions under `forecast`, plus B (past performance), Zy and Zi (rank signals), p (past performance weight), shift0 and shift1 (corrections), and floor0 and floor1 (strictly negative before flooring). Binary64 calculations use exact ties, multiply-then-divide growth and math.fsum for both loss totals. No display rounding occurs.

Run `python -B -m unittest -v models.test_models` from stage_j. The fixtures use artificial inputs only. With 100 throughout both histories except a final electricity level of 200, S is 100 and G is 200. The rank adjustment yields F0 = F1 = 137.5. Changing the last manufacturing level to 300 lowers F1 to 125 and leaves F0 unchanged.
