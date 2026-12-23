# Project 5 final audit · Publication review

**Ready for pull request review.** The dashboard uses preserved results. Deployment requires a separate merge decision. No new forecasting run or manuscript submission is part of this release.

## What the dashboard shows

Malaysia’s national electricity consumption is forecast three months ahead. The main comparison assumes two months of publication delay for electricity and manufacturing. Figures below are mean absolute errors in gigawatt-hours (GWh). A smaller error is better.

| Window | Electricity only | With manufacturing | Change with manufacturing | Lowest error of six rules |
|---|---:|---:|---|---|
| Development, 2022–24 | 623.65 | 577.07 | 7.47% lower | Manufacturing, 577.07 |
| Retrospective 2025 pilot | 515.37 | 502.61 | 2.47% lower | Seasonal, 444.02 |
| Apr–Dec 2025, within pilot | 490.24 | 488.30 | 0.40% lower | Growth, 465.23 |
| Jan–Jun 2026, provisional | 748.21 | 776.63 | 3.80% higher | Growth, 449.03 |

The manufacturing adjustment helped in seven of twelve pilot months, four of the nine later months and none of the six provisional months. It lowered forecasts when electricity alone already underestimated all six provisional observations. January, February and April 2026 exceeded both starting forecasts. The hindsight error floor measures what even a perfect choice of weight would have missed. It cannot be used at the forecast date.

The direction of the comparison held under all five delay pairs within each reserved period. The later nine months reuse pilot observations. They cannot count as independent replication. The 2025 advantage of 12.75 GWh uses unrounded errors. Subtracting the displayed rounded errors gives 12.76.

### Data revisions

Manufacturing helped in 19 of the 20 historical delay and edition combinations. At four-month delays for both series, replacing only scoring targets left a 1.09 GWh loss. For the 2023–24 growth comparison at those delays, replacing inputs and targets changed a 91.19 GWh saving into an 86.90 GWh loss. Mixed editions are diagnostics. The separate seven-issue R1 summaries showed no sign switches. These edition checks cover selected observations and do not reconstruct every first release.

## Evidence and verification

The dashboard uses the study records at commit `b81187ce7e062ccd2d5626e258e7862080a4b6d9`. The [evaluation record](results_d/REPORT.md), [historical comparisons](results_c/REPORT.md), [interpretation](stage_e/REPORT.md) and [independent computational checks](refinement/REVIEW.md) remain separate. The one-time evaluation stays closed.

- Verified the two preserved Stage D checksums. Matched all embedded data to the repository tables. Checked the 90 target and delay combinations, 630 absolute errors, 105 comparison summaries, timing cutoffs, 20 historical cases, 15 supplementary summaries and seven development comparisons. The additional checks compare existing records and never fit a rule.
- The Stage E diagnostic verified 90 records, 20 summaries and component identities. The document check covers local Markdown links and consistency of the three proposal formats. The reproducible build uses only standard-library Python and existing shared assets.
- Chrome 159 and Edge 159 ran offline at widths 320, 360, 390, 768, 1024 and 1440 pixels. Each browser tested 15 filter combinations at each width, 90 monthly keyboard selections, a 375-pixel touch simulation, the project redirect, the default CSV download and direct offline loading.
- Automated axe-core scans at 320 and 1440 pixels with disclosures open reported zero violations on the tested states. Fixed a script comment that broke embedding, pointer interference with keyboard navigation, a duplicate landmark and small month targets. Automated scans cannot certify full accessibility. Physical devices, screen reader sessions, Safari, Firefox and a deployed Pages URL remain untested.
- No changes to forecasts, registrations, shared framework or prior project files. The private manuscript, venue analysis, briefing and browser dependencies stay outside the project tree. The public proposal is separate from the manuscript.

## What still needs a decision

The pilot is retrospective with prior exposure. Sensitivity to longer blocks, source revisions, possible reporting changes and a small provisional sample limits inference. No evidence establishes operating savings, a causal effect of manufacturing or suitability for regional dispatch. Independent human review, a planning threshold, genuine operational forecasts and supervisor feedback remain outstanding.

Review the [dashboard](output/dashboard.html) and [reader guide](EXPLAINED.md) before deciding whether to publish. Before merging, open the standalone HTML from the branch locally. The Pages links in the READMEs point to the intended address after deployment. Verify the live redirect and download once deployed. The manuscript and any prospective study require separate decisions.
