# Project 5 · Study 2 · J-R4 historical candidate

24 December 2026 · HOLD for a fresh audit. [A5](../registration-v2.4.0/A5.md) was registered on GitHub as 4ecd52c5e2cfda518ac287663cd0c890d8941335 before implementation. This is a prospective Git record after synthetic exploration. It is not an external registry deposit. Earlier reports and launch dates are archival. The user approved the recommended changes but has neither accepted this implementation nor authorised scoring.

## 01–02 | Research review

The question is whether the size of a manufacturing change helps this particular forecasting rule. The sign is discarded. A null result cannot establish that manufacturing does not help electricity forecasting.

One Codex agent reran all eleven reviewer scripts with synthetic observations or metadata. The following results describe the reviewer's generators. Rerunning a script checks reproducibility. It does not make the simulation independent evidence. The earlier summary mentions 28 settings. The script and full report specify 30 combinations (12 + 6 + 6 + 6), with two lengths per combination.

|Constructed example|Observation|Implication|
|---|---|---|
|Manufacturing reproduces smoothed electricity, 586 targets|57% beat C0 and CE, versus 3% for the shared transient shock model|Passing those two checks cannot identify manufacturing information.|
|Directional lead, 45 targets|Median gain versus C0 was −1.98%|A useful signed relationship can elude the size rule.|
|Eight noisy electricity transformations, 45 / 107 / 586 targets|Wins fell from 42–79 / 52–94 / 48–100% to 3–27 / 1–19 / 0–3% after both new controls|Results depend on the artificial processes and control selection.|
|Artificial oracle chooses the helpful direction with 70% probability|30 / 17 / 3% beat all four controls|The extra comparisons can also screen out helpful signals. This oracle uses truth to construct a simulation and is never a predictor.|
|Unrelated predictor, 45 targets|22% beat C0 and CE in the review's particular design|A favourable comparison can occur without new information.|

Controls were selected after artificial experiments. We retain C0 versus C1 as primary and the other comparisons as descriptive context. No post hoc choice among benchmarks, placebo test, directional learner, significance calculation, new geography or result-conditioned termination. The fixed seasonal benchmark is a transparent implementation choice, not a tuned frontier.

### Targeted literature update

- [Lindas, Goude and Ciais, preprint](https://arxiv.org/pdf/2609.31806). Examined full-text methods and discussion. French multi-resolution load, 1–48 months, 2015–25 assessment. The roughly 20% improvement is specific to model and setting. The authors acknowledge realised economic inputs. That estimate is not a reference effect size for our release-delayed manufacturing rank.
- [Kim, Byun, Lee and Jang, preprint](https://arxiv.org/pdf/2609.29096). Online combinations use matured losses and distinguish provisional from settled targets in day-ahead European load. This precedes our work on delayed correction. Our contribution is the specific transparent rank comparison with fixed feedback under explicit clocks.
- [US Energy Information Administration retail module](https://www.eia.gov/analysis/handbook/pdf/STEO_Electricity_Consumption.pdf). Industrial production already appears in official modelling. Never present the official comparator as electricity-only. Use it solely on the pre-outlook clock.
- [Hyndman and Athanasopoulos](https://otexts.com/fpp3/holt-winters.html) give the additive seasonal recurrence. The 36-month window, initialisation, coefficients and zero floor are our choices.

This was a targeted update. The two papers are preprints. No claim of priority, exhaustive screening or operational impact. Human review, authenticated database searches, rights checks and a planner interview remain open.

## 03–05 | Design and preregistration

Read results in order of revised US, dated US, Malaysia and panel. The revised US arm provides historical breadth, the dated clocks address information timing, and Malaysia supplies local context. Samples overlap. The panel includes US. Later data revisions and the 2025 edition break remain important. Malaysia includes 27 development, 12 exposed and 6 provisional months. Prior raw comparisons have been seen. This is not an untouched Malaysian holdout.

The original 37 values are insufficient for a 12-month trailing mean of the oldest rank input. Each common-shift cell now binds 48 dated values to a separate digest, including one additional month beyond the original Malaysia 2/6 history. The eligibility test uses each current issue's sales deadline. This extension never changes past F0 corrections. Full data integrity can be checked without scoring. The actual ability of every real issue to supply these levels will be enforced at execution. No real histories have been replayed for J-R4.

## 06 | Implementation map

- [Controls](controls.py) implements CM3 and CM12, electricity-only substitutes for the manufacturing rank. Both share the C0 correction. HW uses fixed additive Holt–Winters. Backward indexing, signed counts and an independent innovation recurrence check the additional forecasts.
- [Analysis](analysis_a3.py) retains its earlier import name. [Reporting](report_a5.py) compares six models on each common set. A positive gain means lower mean absolute error for C1. The separate-shift sensitivity has only the original nine. All previous forecast fields matched across the J-R3 and J-R4 artificial calendar.
- The two primary clock sensitivities reconstruct all electricity levels including feedback per calendar day, then rescale using target days. A leap February adds 1/28 or 3.57% at identical daily consumption. This arithmetic touches four Malaysian and eight dated US main targets under the flat daily example. In the artificial day-length exercise, the gain sign changed in about 11% of runs for each main clock.
- The March 2020–December 2021 definition overlaps 32 of 45 direct Malaysian rank windows, leaving 13 without direct overlap. A narrower definition ending June 2021 gives 26 of 45. The 13 still share historical information and may reflect other disruptions. No months are removed.

## 07 | Output and custody

The root mean squared error and signed means from nested samples reveal pairs of errors through their sum and sum of squares, up to ordering. Synthetic reconstruction identified October 2022–January 2023 pairs in Malaysia and December 2017 in the US via the single-month difference. Five monthly gains were also exposed in previous reporting. No confidentiality is claimed.

[Bootstrap](bootstrap.py) is the exclusive candidate entry. It requires isolated Python, a clean cache, pinned files and explicit mode. The only pre-evaluation mode is preflight, which requires full archive access and is unavailable in the handover kit. A later authorised evaluation needs a newly verified private folder, owner-only permissions, accepted pin and separate permission. Permission tokens are procedural safeguards, not authentication. Never run the archived entry or call workers on real files directly.

The [runner](runner.py) compares two predictions before any scoring, then compares both full reports including the export in memory. MATCHED.json commits the aggregate. monthly.csv follows, one row per cell and date with Y, clock, dates, predictions and applicable official values. daily_ columns are monthly totals recovered from per-day inputs. Blanks mean not applicable. COMPLETE.json fingerprints the two files. Reject partial, contradictory or altered directories. An interrupted export after the aggregate commit is quarantined. Never resume from it. Verify the digests independently and store external copies before release. Local hashes cannot prevent a privileged person replacing both output and manifest. No publishing is automatic. Release the historical table with the paper regardless of direction after the agreed reviews and explicit permission.

## 08 | Prospective status

The original January 2027 launch is postponed. The [electricity catalogue](https://data.gov.my/data-catalogue/electricity_consumption) showed June 2026 data on 24 December, while the planned January issue needs November. This gap is an observation at review time, not proof of a future miss. Keep the old live module solely for audit and synthetic regression. It is not approved to issue forecasts or calculate interim results. New prospective registration must address receipt verification, gap propagation, independent time gating, checksums, redundant retries, interpretation, unit warnings, infrastructure failures, storage and operator roles. The existing limited metadata task is unchanged.

## 09–10 | Developer evidence and independent review

Run python -B -m unittest -v test_a3 test_a4 test_a5 and python -B synthetic.py from this directory with the three calendar files in the review kit. PyArrow is needed for both archived parser tests. The adapted JR3 attack script changes its Git stub for A5, recognises the reading field and treats linear recovery only as exposure documentation. J-R4 updates earlier tests for the new parent, daily reference calls and quarantine of a committed aggregate without its CSV.

The synthetic checks covered all 3,163 base rows, 3,011 new control sets, 152 separate corrections, 152 daily repeats, 105 official comparisons and 2,749 earlier rows under future perturbation. All are artificial. Independent review of A5, full implementation acceptance and explicit authorisation remain separate gates.
