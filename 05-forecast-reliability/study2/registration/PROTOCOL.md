# Project 5 · Study 2 | Does manufacturing improve a corrected electricity forecast?

Stage H · Protocol 2.0.0 · 23 December 2026 · Repository preregistration

## H1. The problem

Malaysia's monthly electricity forecasts sometimes miss in the same direction for many months. In [Study 1](../../results_d/REPORT.md), adding factory output looked helpful in one period and harmful in another. It also weakened the electricity signal. Can a planner do just as well by correcting recent errors using electricity alone?

This protocol fixes the experiment before Study 2 reconstruction, implementation and scoring. Study 1, the earlier revision supplement, Stage G archive inspection, calendar counts and synthetic interval experiments influenced this design. Malaysia through June 2026 is exposed. US workbooks and outcomes have been inspected for alignment. Neither history is a blind test. Study 1's descriptive policy stays in force for Study 1. No claim of invention, institutional approval or independent peer review is made.

## H2. Questions and decision order

1. Primary. In 48 future Malaysian issue months, does adding manufacturing to a matched, corrected forecast reduce expected absolute error? Compare C0 minus C1 loss. The null is an average conditional gain at or below zero. The directional alternative is positive.
2. Secondary. Does correcting the electricity rule help relative to leaving it alone? Does C1 outperform seasonal, full electricity and simple growth alternatives?
3. Transfer. Does the same incremental comparison improve in the US under both registered clocks? Does it survive changes in editions and reporting delays?

Only question 1 has a formal decision. Report every comparison regardless of direction. No historical win can replace the future test. This investigates prediction, not the causal effect of industrial activity.

## H3. Target and clock

Use calendar months. Issue o predicts t = o + 3. For lag d, the last allowed month e = o − d applies to both inputs and feedback. Y is national monthly local consumption in Malaysia or all-sector US retail sales, in gigawatt-hours (GWh). I is unadjusted manufacturing production. Require unique, finite positive source levels with no gaps in the required span. No interpolation, substitution of generation, or extension past the cutoff. Store unrounded binary64 calculations and score before display rounding.

## H4. Reference forecasts

For target t use S = Y[t−12] and G = S × Y[e]/Y[e−12]. For j = e−11 through e reconstruct S and G at origin j−3 using its own lag. Let Ls and Lg sum their respective absolute errors against eligible Y[j]. Set B = (Ls−Lg)/(Ls+Lg), zero for a zero denominator. For X in Y,I compute u[k] = abs(X[k]/X[k−12]−1). Rank u[e] against u[e−24] through u[e−1] on the same series. R = (number smaller + half the number exactly tied)/24. Z = 1−2R. Require 37 monthly levels ending at e for each series used.

Write F(w) = S + w(G−S), p = 0.5 + 0.25B. Report S, G, F(0.5), F(p), the original E = F(p + 0.25 Zy), and the following two raw forecasts. These reproduce the [Study 1 rules](../../PREREGISTRATION.md) and its neutral control.

## H5. Electricity-only correction

Set F0 = F(p + 0.125 Zy). Use the median of the 12 signed errors Y[j]−F0[j] ending at e. For a window of length w use j = e−w+1 through e. Each F0[j] is the raw forecast at j−3, with its own 37-level check. Never train recursively on corrected errors. For even counts average the middle two. Let c be this median and C0 = max(0,F0+c). The median minimises absolute loss on the window. It can still fail after a reversal. The one-year window covers each calendar month once. No estimated cap or decay.

## H6. Isolate the manufacturing signal

F1 = F(p + 0.125 Zy + 0.125 Zi). C1 = max(0,F1+c) with the identical electricity-only shift. The only new input is the factory rank. Before flooring, C1−C0 = 0.125 Zi(G−S). For common support also require all earlier raw F1 forecasts in the window so the separate-correction diagnostic is possible. Do not feed their errors into C0. Report floor counts and F0 versus F1. No fitted machine learning, tuning, model search or fuzzy ranking enters this study's registered comparisons. New learners would require a separate exploratory extension.

## H7. Editions, publication and missingness

- Malaysia history. Use [Study 1 frozen files and hashes](../../stage_b/sources.json), electricity sector local (million kilowatt-hours), Industrial Production Index section C, series abs, field index. Fixed levels from January 2018 through June 2026. Reconstruct as if released with d = 2. This is a revised-data simulation, not a record of actual availability. Latest six electricity targets are provisional.
- United States. Use the locked archive inventory in sources.tsv. From Electric Power Monthly table 5.1 take only the latest all-sector month of its month+2 issue as first archived print. Million kilowatt-hours and thousand megawatt-hours both equal GWh. Require issue month and workbook member timestamp month no later than o. Zip timestamps are proxies. Use the latest Federal Reserve G.17 edition by month-end, series B00004 unadjusted. Use historical index values within that edition. No later factory edition for earlier raw predictions. Earlier S and G use first prints with original cutoffs. Check all sales inputs needed for those component forecasts against their own clocks.
- US external comparator. Short-Term Energy Outlook table 7a, month t in issue o. Through July 2019 multiply EXTCPUS by target days and 1,000. Subsequently multiply ELTCTWH by 1,000. Never score against outlook history cells. For the pre-outlook run require both sales file months strictly before o and factory release strictly before the archived outlook date. No same-day exceptions. Official comparisons only on this clock. Archive dates cannot establish internal agency deadlines.
- In both historical replays use the prescribed electricity edition for feedback and scoring. Freeze raw forecasts by original origin before calculating any correction. Missing required data invalidate that pair and each dependent window. List every affected date and reason. No replacement month. Hash mismatch, ambiguous units or conflicting dates affecting eligibility stop that arm for review. No selecting an edition by results.

## H8. Calendar and separation

| Arm | Lag | First raw origin | Scored origins inclusive | Capacity |
|---|---:|---|---|---:|
| Malaysia historical | 2 | Mar 2021 | Jul 2022 – Mar 2026 | 45 |
| US month-end | 3 | Apr 2016 | Sep 2017 – Jul 2026 | 107 |
| US pre-outlook | 4 | May 2016 | Nov 2017 – Jul 2026 | 105 |

Counts are upper limits from Stage G. Twelve errors require earlier origins o−d−14 through o−d−3. Match capacities or reconcile every difference before scoring. Malaysia targets October 2022 through December 2024 are implementation development, 2025 and January–June 2026 are separate exposed replications. Also report the combined 45. No coefficients are learnt on these splits. Restrict development to synthetic cases and Malaysian development targets. Lock code, environment, source manifest and tests in a pushed commit before any remaining scores. Run US evaluations once with the locked methods, reporting both overlapping clocks separately. Their calendars are dependent.

## H9. One prospective interval

For the 48 fixed slots in H11 let D = |Y−C0|−|Y−C1|, g = |C0−C1|, both in GWh. With a missed pair set D = g = 0 by definition of a policy that makes no change that month. This estimates incremental value across scheduled opportunities. It gives no accuracy credit to either forecast. The target is the average of E[D given information at issue] along this sequence, including known issue status. It is not a stationary population expectation.

The triangle inequality gives −g ≤ D ≤ g. Freeze endpoints L = U = D if the scoring observation is captured by the feedback deadline. For a still unresolved pair freeze L = −g and U = g. Retain these bounds even if later resolved. The outcome must eventually be well-defined. If an issued pair has no valid target capture through o+15 or the series is discontinued without a comparable target, withdraw formal inference.

Use a two-sided 95% fixed-endpoint interval, natural logarithms, n = 48, K = 9, fixed λ = 0.005 per GWh. This reciprocal 200 GWh scale is a design choice without empirical optimisation. No replacement after viewing forecast gaps.

    r = K log(40)/(n λ) + λ sum(g²)/(2n)
    interval = [mean(L) − r, mean(U) + r]

Justification follows the bounded-score approach of [Choe and Ramdas](https://arxiv.org/abs/2110.00115). For m = E[D given issue information], conditional Hoeffding bounds the expected exponential of λ(L−m)−λ²g²/2 by one because E[L given issue information] ≤ m and the conditional range is at most 2g. Use m−U for the other tail. Group by origin modulo K. Each previous factor is known before the next group issue, so each group product has expectation at most one by iteration. Hölder bounds the expectation of their geometric mean by one. Markov at 40 gives 0.025 per tail. This allows shared shocks and selective delays under the stated timing and information assumptions. No independence assumption across months.

Support a positive effect only if the lower endpoint exceeds zero and at least 44 slots have issued pairs resolved by deadline. An upper endpoint below zero indicates harm. Otherwise report uncertainty, never equivalence. No interim testing, early stopping, alternative interval selection, pooled countries or significance tests for secondary outcomes. Even before the gap term the radius is about 138.33 GWh. Small effects may remain unresolved. Stage G normalised simulations are not power estimates for this interval. Require independent methods and timing review before presenting the bound as validated for publication. If assumptions fail, release descriptive results only.

## H10. Practical relevance

Report mean absolute error (MAE), root mean squared error, mean signed residual (actual minus forecast), nearest-rank 90th percentile absolute error (sorted rank ceiling of 0.9n), and wins, exact ties and losses. Show paired dates and denominators. Relative gain is 1−MAE(C1)/MAE(C0), undefined at zero control error. For completed pairs use identical months across methods. Separate scheduled gain bounds from completed-pair summaries.

Provisional research screen only. Require at least 44 of 48 live pairs issued and resolved by deadline, at least 2% relative MAE reduction, C1 tail error at most 1.05 times C0's, and C1 MAE no greater than S and E on those completed dates. A zero control MAE cannot pass. Report each requirement separately. These tolerances are analyst choices, not utility requirements. For transfer require positive mean paired gain on both full US clocks with all expected dates. Missing dates render that label inconclusive. A promising cross-system result requires positive prospective support, the practical screen and transfer together. No deployment or universal guarantee follows.

Report average of a × max(Y−forecast,0) + max(forecast−Y,0) at a = 1, 2, 4. These are relative planning penalties. No conversion to money, peak capacity or energy saved.

## H11. Independent prospective validation

Start the first full Malaysian calendar month after the pushed Stage J implementation lock. Record the resulting schedule before its first issue. No discretionary postponement. Run 48 consecutive monthly slots regardless of availability. No live operation starts at Stage H. All times Asia/Kuala_Lumpur.

1. On each last calendar day capture the official electricity and factory files at 17:00, retry failed retrievals at 17:30. Use the first successful parseable official copy of each by 18:00. Record retrieval time, URL, content hash, release information, code hash and timezone. Preserve both attempts if needed. Never substitute a later download. A missing collection is logged. Use the official Malaysian parquet URLs identified in the Study 1 manifest for live retrieval.
2. For live forecasts only, use the current captured editions, d = 2. Recreate every earlier raw input and error in the window from these same issue-time files with each earlier calendar cutoff. This allows past revisions known now and initialises the correction without invented historical issue logs. Call this reconstructed feedback. Never rewrite a sealed forecast. If either series lacks required levels or a deadline is missed, log joint abstention. Also log whether electricity alone was possible.
3. Before 23:00 obtain a verifiable external timestamp for a digest covering both predictions, benchmarks, inputs and eligibility, or register a miss. Retain the signed or timestamped record and exact underlying files. For an abstention set both endpoints to zero even if a scoring capture is unavailable. No backfill. No private data submission is authorised by this protocol.
4. Score Y using the first valid scheduled monthly electricity capture containing t from o+4 onward, including captures when manufacturing is missing. Continue monthly collection through the final origin plus 15 months. Freeze H9 endpoints at 18:00 on the last day of o+9, before that month's forecast seal. Record subsequent revisions separately. A custodian should withhold aggregate scores until the last endpoint freezes and check timestamp order and hashes. Disclose any lack of independent custody. Unverifiable seals count as misses.
5. Report the scheduled result only after the last deadline. For a revision diagnostic use the o+15 capture for each target if available, keeping forecasts fixed and comparing both outcomes on common dates. Do not promote a later edition to primary. Canada and Europe are excluded from the registered comparisons because measures differ. Any expansion is exploratory.

## H12. Fixed sensitivity menu

Recompute one change at a time, never optimise. Preserve main origin limits, intersect eligible dates with the main run and compare both settings there. Report counts and all exclusions. No eligible dates means unavailable. For all variants start raw histories no earlier than the arm's first raw origin, delaying further until complete. US first-print sales used for scoring come from the designated issue even when posted late. Enforce availability separately for each use as an input or feedback.

- Repeat Malaysian history at equal lags 3 and 4 and US month-end at 2 and 4. Rebuild all dependent forecasts. Keep the pre-outlook arm separate.
- In both countries' historical main clocks replace the correction window with 6 and 24, keeping the 12-month S/G loss window. Also compare no correction, and separately corrected F1 using its own 12 signed errors. Keep C0 as the matched corrected reference for separate correction.
- For each historical main clock remove each contiguous calendar block of 6 and 12 months in turn from the scored period without refitting or wrapping. Report minimum and maximum mean gain over nonempty remainders, plus positive share. Report calendar-year gains and Malaysia excluding provisional January–June 2026. Never treat overlapping summaries as independent.
- US outcome-only revision check uses the latest table 5.1 containing each target through December 2026, holding forecasts fixed. Report edition changes and missing counts. For fixed predictions a scoring revision δ can move paired gain by at most 2|δ|. No historical Malaysian first-release claim. Use H11 for real Malaysian revision evidence.

## H13. Audit gates

Before scoring require calendar, unit, duplicate, rank-tie, zero-loss, feedback maturity, reversal, flooring, missed-slot and late-outcome fixtures. Alter future rows and require earlier predictions to be identical. Validate source hashes, replay each arm twice and compare outputs. Independently recompute first, middle (lower middle) and last eligible dates of each arm. Preserve failures, rejected rows and run logs. A discrepancy stops the affected arm until resolved. The present registration audit covers design consistency only.

## H14. Version control

The registration consists of this protocol, settings.json, sources.tsv, audit.py and CHECKS.md sealed by SHA256SUMS. The first remote commit containing the seal is the registration identifier. Any conflict between settings and prose stops work. Never replace this version. Log amendments with the original hash, rationale, timing, results already known and impact in a new version before use. Changes informed by results are exploratory. Future implementation and reporting must cite the original commit. This is a public repository record, not an independent registry deposit.

This protocol was prepared with assistance from artificial intelligence coding tools. Study decisions and validation status are recorded explicitly for human review.
