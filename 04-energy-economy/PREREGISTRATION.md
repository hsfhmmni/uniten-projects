# What was decided before the analysis?

This is a Phase 12 reading guide written after seeing the results. The controlling document is [settings.json at fc3528a1bee2beb3ee01b1f14365e7b29787b948](https://github.com/hsfhmmni/uniten-projects/blob/fc3528a1bee2beb3ee01b1f14365e7b29787b948/04-energy-economy/settings.json). It was pushed before the new analyses on the [input revision](https://github.com/hsfhmmni/uniten-projects/tree/1c4d7ab9c6814951d5184dde1de63e1b14b1a63a). This repository record followed exploratory work. It was never a blind replication.

## The single primary question

Q3 asks whether manufacturing growth correlates more strongly with commercial than domestic electricity growth. Compute each percentage change from exactly twelve months earlier. Use identical target months, January 2019 through December 2024. Define D as the first signed Pearson correlation minus the second. The null is D = 0. The expected direction is D > 0.

Resample all three series together in consecutive 12-month blocks. Uniformly draw starting positions with replacement without wrapping, concatenate enough blocks and trim to 72 months. Reset NumPy’s PCG64 generator to seed 4103 for each of 12, 6 and 18 months. Use 10,000 draws each and linear percentile limits at 2.5% and 97.5%. Retain undefined draws in the count without replacements. Require 95% valid draws and nonconstant observed series. An interval entirely above zero supports the expected ordering. An interval below zero supports the reverse. Otherwise the test is inconclusive. A positive business link additionally requires a positive commercial correlation.

## Other prespecified analyses

| Question | Decision fixed before analysis |
|---|---|
| Q1 | Compare final energy per unit of real gross domestic product (GDP) for both national accounts from 1980 and 1997 to 2024. Classify individual transitions and exclude disputed pairs separately. |
| Q2 | Regress annual electricity log growth on GDP log growth with an intercept. Split at 2002 and repeat without 2020–2022. |
| Q4 | Remove any change with either endpoint in 2020 or 2021. Report the 36 remaining months descriptively. |
| Q5 | Decompose annual national energy changes into population, output per person and intensity in each account. Require reconciliation within the registered tolerance. No industry attribution. |
| Q6A and Q6B | Compare known future GDP and the previous autumn’s International Monetary Fund projections with the same historical growth baseline over 2005–2024. |
| Q7 | Refit ridge regression and random forests with and without manufacturing for one, three and twelve months ahead. Assume two months of reporting delay, check three and keep temperature one month behind. Use January 2023 through December 2024 targets. |
| Q8 | Use all 1,020 World Bank measurements across six economies and 34 years. Compare intensity changes with the five-peer median. Fit country-specific electricity slopes. |
| Q9 | Report all 37 windows of 36 calendar months. Separately exclude changes crossing January 2023. Flag sign reversals. |
| Q10 | Repeat with average ranks, weather and calendar residuals, and six individual year exclusions. |

The original secondary forecast family reserves eight slots, two annual and six monthly. Use two-sided Diebold–Mariano comparisons on absolute losses and Holm correction at 5%. Require at least the larger of 20 and three times the horizon. Missing, insufficient or undefined comparisons reserve one in correction and remain unavailable in reporting. No alternate-delay tests.

## What was already known?

Earlier work had shown individual correlations of approximately +0.766, −0.145, +0.440 and +0.815 under differing specifications. Exact definitions were uncertain. Project 2 forecast results and source discrepancies were visible. The study excludes 2025. Its data must not be described as unseen.

## Changes after results

* Phase 08 added [regional rankings, growth and feasibility checks](ASEAN.md) after seeing Phases 06 and 07. The registered comparison is retained.
* Phase 09 added [six-month forecasts, alternative inputs, growth and artificial benchmarks](extension/PLAN.md) after seeing Phases 06–08. Fourteen additional test slots form a separate family.
* Phase 10 added [diagnostics and independent checks](audit/PLAN.md) after seeing the preceding estimates. Unit-root diagnostics use their own ten-test correction.
* The dashboard permits user-selected comparisons. They carry no new confirmatory status. This guide and the briefing introduce no new hypotheses.

Source download retries and numerical reproduction issues appear in [preparation](PREPARATION.md), [results](RESULTS.md) and [the audit](ROBUSTNESS.md). Keep original outcomes and record future decisions before amended calculations.
