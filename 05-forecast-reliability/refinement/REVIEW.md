# Project 5 · Pre-discussion review

22 December 2026 · Exploratory E1–E4 follow-up. The original study, reserved records and private manuscript are unchanged.

## E1 · Computational audit

[Separate checker](check.py) · [Successful execution](https://github.com/hsfhmmni/uniten-projects/actions/runs/51068562065/job/157682910822) · [Original result files](../results_d/REPORT.md)

A separately written implementation reconstructed values from pinned archives, without importing production forecast code. It used truncated dictionaries before computing ratios or past errors, the equivalent performance weight (3Ls + Lg) / (4(Ls + Lg)), and counts above minus counts below to handle ties. It compared results against the original files without invoking the scoring workflow. This was a same-assistant implementation check. Independent human review remains open.

| Check | Result |
|---|---|
| Saved results | Both SHA-256 digests matched |
| Reserved origins | All 90 target and delay rows matched the month-end horizon and cutoffs |
| Predictions | All 630 values, including diagnostic N, matched to 0.0000001 GWh |
| Summaries | 105 matched, including bias, tail, leave-one-out ranges, ties and percentages |
| Historical archive | 180 adaptive comparisons and 300 growth comparisons reproduced |
| Historical sensitivity | Reproduced the 20-path summary grid, correlations, block summaries and R1 ranges and sign counts to the precision of the compact tables |
| Briefing and draft | Headline values, method table, paired signs, timing examples and revision reversal agreed with the saved evidence |

The initial extension of this verifier [stopped](https://github.com/hsfhmmni/uniten-projects/actions/runs/51068357243) because it expected a column named trim. The published heading is remove_extremes. The correction affected only this checker.

**Mathematical check.** Each weight lies between zero and one by construction. The forecast is therefore between the two endpoints. The point in the interval closest to actual consumption is the observation itself if inside and the nearer endpoint otherwise. This proves the distance formula in [Stage E](../stage_e/REPORT.md). Its use of the realised observation makes it unsuitable as a predictive benchmark. The identity for M minus E follows by subtracting weights. The earlier diagnostic code checks the identity on all 90 rows.

**Interpretation and corrections to carry into editorial review.** Keep the two-month assumption attached to the 15-of-18 result. The label “commercial” includes industry and mining, and “domestic” includes public lighting. “Household” in the briefing is shorthand. A lower weight on growth can increase a forecast when growth is negative. The reported 12.75 GWh uses full precision, although subtraction of the rounded 515.37 and 502.61 gives 12.76. The difference between editions is conditional on the selected interval and delay. Verify full author and title entries for references 2 and 3 in the private draft before submission.

The calendar guards do not reconstruct first-release data. Earlier development used revised values and the 2025 origins overlap the design era. All periods are retrospective. No new independent targets, peer review, tests of superiority, monetary benefit or evidence of causal effects were obtained. The check verifies the calculations and selected published claims rather than external source authenticity or every bibliographic field.

## E2 · Where the contribution stands

Targeted public search, 22 December 2026. Searches combined Malaysia, monthly load, industrial production, forecast weighting, artificial bee colony, negative weights, convex combinations, real-time demand, vintages and revisions. We compared accessible papers, abstracts and the [prior screening ledger](../review/public_ledger.tsv). This is a supplementary search with no change to the original screening counts. It does not replace full institutional database searches or independent screening.

| Closest precedent | What it removes from a novelty claim | What we can still investigate |
|---|---|---|
| [Shabri and Samsudin, 2025](https://ijece.iaescore.com/index.php/IJECE/article/view/40444) | Weighted forecasts of Malaysian and Thai electricity load already exist. | Fixed error and rank weights with an explicit reduced-electricity comparator. |
| [Monthly Load Forecasting Based on Economic Data by Decomposition Integration Theory](https://www.mdpi.com/2071-1050/10/9/3282) | Monthly load with lagged economic information has precedent in China. | Use manufacturing magnitude to change reliance on recent electricity growth. |
| [Malaysian seasonal models](https://doi.org/10.3389/fams.2026.1869492) and [monthly Malaysian data](https://doi.org/10.30880/ekst.2026.06.01.061) | Neither seasonality nor this national series is new. | Identify when the seasonal anchor and growth estimate both miss on the same side. |
| [Forecast combinations review](https://doi.org/10.1016/j.ijforecast.2022.11.005) and [negative weights](https://www.sciencedirect.com/science/article/pii/S0169207021001242) | Combining estimates and the constraints of convex weights are established territory. | Decompose actual Malaysian misses using a hindsight bound. The bound itself is elementary. |
| [Estimated versus equal weights in hourly electricity](https://www.mdpi.com/1996-1073/19/24/6048) | Comparisons with equal weights have precedent. | Explicitly report the failure to beat the equal blend in the reserved year. |
| [Croushore and Stark on revisions](https://www.philadelphiafed.org/the-economy/macroeconomics/a-real-time-data-set-for-macroeconomists-does-data-vintage-matter-for-forecasting) | The effect of data edition on rankings is a known forecasting problem. | Trace a specific Malaysian ranking reversal under input and target substitutions. |

**Proposed positioning.** An applied Malaysian case study of when a manufacturing adjustment helps and when both component forecasts fail, with data-edition sensitivity as a second contribution. No exact match was identified in the examined set. No claim of a new theorem, first algorithm or worldwide priority. Among the 65 reports originally sought, 40 were unresolved. Some supplementary evidence is abstract-level.

## E3 · What changed in the economy?

This section describes contemporaneous outcomes after scoring. It never feeds later information back into forecasts. Percentages compare each interval with the same months a year earlier, using totals for electricity and ratios of average manufacturing indices. The starting dates follow the earlier exploratory interpretation. Different window lengths and seasonal composition preclude treating these as equal independent samples.

| Window | National local | Broad commercial | Domestic | Manufacturing output |
|---|---:|---:|---:|---:|
| Jan–Mar 2025 | −1.95% | −0.76% | −5.40% | +4.16% |
| Apr–Dec 2025 | +3.39% | +3.37% | +3.44% | +4.67% |
| Jan–Jun 2026 provisional | +6.93% | +6.91% | +7.01% | +6.52% |

National consumption fell 849.22 gigawatt-hours (GWh) in the first quarter of 2025. Domestic consumption accounted for 601.35 GWh of that decline. In provisional first-half 2026, consumption rose 6,101.70 GWh. Commercial contributed 4,549.55 GWh (74.56%) and domestic 1,552.15 GWh. Their similar growth rates matter. The larger commercial contribution reflects a larger starting level. Commercial includes industrial and mining, and domestic includes public lighting.

**Timing and mechanism.** For January and February 2026 the latest electricity growth rates at the main cutoff were 0.91% and 0.39%, compared with realised growth of 8.06% and 5.65%. Full growth itself was too low. In June, available growth was 8.06% versus realised growth of 7.92%. Full growth came close, but the adaptive forecast used only about 30% of it. These are two distinct sources of error. The rise in the manufacturing index cannot rescue a rule that discounts growth when the magnitude of change is unusual. The comparison does not establish economic decoupling.

### Competing explanations

- [Tenaga Nasional Berhad quarterly sales, slide 26](https://www.tnb.com.my/assets/quarterly_results/Analyst_Briefing_-_3QFY2026.pdf#page=26). Summing the first two quarters gives commercial sales of 27,516 versus 24,192 GWh (+13.74%) and industrial sales of 19,792 versus 19,817 GWh (−0.13%), using restated 2025 figures. The nine-month commentary mentions data centres, retail and business services. It cannot isolate first-half national data-centre load. The utility separates classes that the national series groups together.
- [DOSM June production](https://www.dosm.gov.my/portal-main/release-content/index-of-industrial-production-june-2026). Computer, electronic and optical production rose 14.9% year on year in June. Output indices and metered power have different units and sector weights. A production shift may change electricity intensity. Subsector meter data would be needed to measure it.
- [DOSM second-quarter accounts](https://www.dosm.gov.my/portal-main/release-content/gross-domestic-product-q22026) report 6.0% gross domestic product growth led by services. [Population estimates](https://www.dosm.gov.my/site/downloadrelease?admin_view=&id=current-population-estimates-2026&lang=English#page=1) report 0.5% annual growth. Neither series measures monthly electricity demand. [Investment approvals](https://www.mida.gov.my/media-release/malaysia-secures-rm218-5-billion-in-approved-investments-in-1h-2026-with-domestic-investment-in-manufacturing-up-23/) require commissioning dates and actual load before they can explain usage.
- [Peninsular tariff restructuring](https://www.st.gov.my/jadual-elektrik-baharu-lebih-236-juta-pengguna-domestik-semenanjung-nikmati-kadar-lebih-adil) began July 2025. Underprediction began in April. It cannot explain the onset. Later effects would require tariff exposure, appropriate regional controls and customer response data.
- [Weather and cooling](https://www.met.gov.my/en/pendidikan/iklim-malaysia/) and [solar self-consumption](https://st.gov.my/sites/default/files/2026-02/27032025-FULL-GUIDELINES-FOR-SOLAR-PHOTOVOLTAIC-INSTALLATION-FOR-SELCO_FINAL_0.pdf) remain unresolved. Climate descriptions and installation rules do not supply matched monthly cooling demand, behind-the-meter generation or the corresponding accounting treatment. No temperature regression or causal attribution was attempted.

## E4 · Meeting preparation

A private rehearsal guide covers the research decision, weighting example, lag calendar, diagnostics, limitations and authorship. The questions for the supervisor concern the actual planning use, the relative cost of shortfalls, the most defensible contribution and access to dated releases. No message has been sent. No paper edits or model changes were made.
