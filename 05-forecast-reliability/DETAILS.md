# Project 5 technical record

[Effective v1.1](METHOD_V1_1.md) limits the prospective comparison to descriptive reporting. Run `python 05-forecast-reliability/review/check_policy.py` from the repository root with full history to check the override and synthetic examples.

[Supplementary review, simulated test performance and independent verification plan](review/REVIEW.md)

**Original Phase 04 commit** [`40c32cba9f4376d8bd70c5ec4a38bee1c32ee526`](https://github.com/hsfhmmni/uniten-projects/commit/40c32cba9f4376d8bd70c5ec4a38bee1c32ee526)

[Method](PREREGISTRATION.md) · [Machine-readable settings](settings.json) · [Amendments](AMENDMENTS.md) · [Original audit scope](SCOPE.md)

This Git commit is the timestamped study record on the Project 5 branch. It is separate from an institutional registry, supervisor approval and any future prospective launch. Evidence was already available through December 2024. The registration precedes implementation of the proposed comparisons. No claim of blind development is made.

## Check the record

From the repository root with the registration commit in local Git history, run `python 05-forecast-reliability/check_registration.py`. It compares both registered files with the original commit, checks calendar arithmetic and weight bounds on synthetic limits, counts screening decisions and validates relative documentation links. It reads no electricity or manufacturing measurements. The version guard intentionally rejects silent edits. Any future approved amendment should preserve the original files and add a versioned successor with its own checks.

## Research trail

[Scope committed first](https://github.com/hsfhmmni/uniten-projects/commit/249bc5d4bafeadca14e32d4903e2e6bdc2bd9aab) · [Historical findings and resampling diagnostics](https://github.com/hsfhmmni/uniten-projects/blob/4bfee3a5417940504e095fc45c3b2d09b3682018/readiness/REPORT.md) · [Source comparison and limitations](DATA_FEASIBILITY.md) · [Screening register](screening.tsv)

The initial audit used the 2018–24 observations before this project was proposed. The manufacturing signal, three-month horizon and historical split are exploratory. Phase 01 sets out the problem. Phase 02 screens prior work. Phase 03 checks feasibility. These three phases are exploratory. Phase 04 registers the subsequent evaluation.

Additional exploratory work after seeing the two publications disagree included comparing consumption and generation components, substituting 2023–24 observations temporarily, checking the weak correlation outside pandemic comparisons and restricting comparisons to dates with all electricity inputs in the overlap. These checks cannot identify which series is correct. Earlier published findings are unchanged.

From the repository root, install pandas, pyarrow, numpy and PyMuPDF in a Python environment with curl available, then run `python 05-forecast-reliability/feasibility.py`. The [workflow](../.github/workflows/p5-foundations.yml) uses the archived data to calculate results. It reports whether current Parquet downloads differ, and rejects an unexpected bulletin fingerprint. If later sources change, reconcile them separately. No forecasts beyond 2024 are computed.

The [Phase 02 synthesis](LITERATURE.md) explains screening. DOI links can be opened by appending the identifier in the second column of screening.tsv to https://doi.org/. No full-text screening of all 348 records is claimed. The proposed method is documented only. No implementation of the new forecasts, private paper or dashboard is included.

## Stage A records

| Phase | Output | Boundary |
|---|---|---|
| 01 | [Problem and objectives](FOUNDATIONS.md) | No claim of supervisor approval |
| 02 | [Final evidence synthesis](review/CLOSEOUT.md) | Targeted screening, no claim of exhaustive coverage |
| 03 | [Source comparison](DATA_FEASIBILITY.md) | [DOSM enquiry](SOURCE_REQUEST.md) remains unsent |
| 04 | [Effective decision rules](METHOD_V1_1.md) | No scoring of reserved dates or prospective launch |

The remaining decisions for the supervisor are whether this question is useful, what scale of error reduction would matter and whether the source discrepancy can be clarified. Nothing here changes the evidence previously reported in Projects 1–4. Phase 05 was pending at that checkpoint.

## Formal inference follow-up

[Full simulation tables and recommendation](review/INFERENCE.md) · [Finite-sample argument](review/BOUND.md) · [Pre-simulation plan](review/INFERENCE_PLAN.md). Research methods only. No change to v1.1.

[Daily demand and historical operational forecasts](review/DEMAND.md) records the archive checks, missing dates, comparability limits and draft data request.

## Stage A closed · 22 December 2026

[Final literature synthesis](review/CLOSEOUT.md) and [screening ledger](review/public_ledger.tsv). Run `python 05-forecast-reliability/review/check_flow.py` from the repository root. Version 1.1 remains in force. Phase 05 was pending at that checkpoint.


## Document maintenance

[Workplan](WORKPLAN.md) · [Proposal source](PROPOSAL.md) · [Word](Proposal.docx) · [PDF](Proposal.pdf)

The 22 December proposal replaces the earlier draft. The main text and ten numbered sources match the editable Page at this revision. The Page is a separate copy. For later edits, reconcile the text before exporting the Word and PDF versions. With PyMuPDF installed, run `python 05-forecast-reliability/review/check_documents.py` from the repository root. The check compares the committed files and local links. It cannot inspect live Page edits.

## Stage B · Phases 05–07

The [preparation report](stage_b/REPORT.md) records the source differences, calendar assumptions and reproduction steps. The [verification script](stage_b/verify.py) checks the [11 frozen files](stage_b/output_hashes.json) and tests for leakage. Electricity bulletin dates cover 99 of 300 scenarios. The remaining 201 rely on assumed delays. The reserved comparisons were still locked at that checkpoint.

The [follow-up audit](LIMITS.md) separates 60 scenarios with scheduled dates among the 201 scenarios without verified dates. These are repeated scenarios. The original calendar remains frozen.

## R1 · Registered before Stage C

[R1 registration 337c8b3b](https://github.com/hsfhmmni/uniten-projects/commit/337c8b3b238c85e4f549d4b695705209ffed44e4) · [Protocol](supplement/R1.md) · [Fixed settings](supplement/r1.json). The 280 planned cells include repeated controls. The breakdown for 2022 is nested. [R1 results](results_c/REPORT.md) are reported separately. The registration is a Git record on the research branch.

With full Git history run `python 05-forecast-reliability/supplement/check_r1.py` from the repository root. This checks the frozen files, source fingerprints against the earlier manifest, coverage arithmetic and planned comparisons without reading observations. Run the separate [historical source check](evidence/public.py) to verify actual PDFs.

## Stage C · Historical development only

[Report and table guide](results_c/REPORT.md) · [Scores](results_c/score.csv) · [Correlations](results_c/corr.csv) · [Block resampling](results_c/block.csv) · [Original grid](results_c/grid.csv) · [R1 ranges](results_c/R1.csv) · [Issue comparisons](results_c/edition.csv).

The [first historical run](https://github.com/hsfhmmni/uniten-projects/actions/runs/51005759471) passed both calculations. The 36 common targets reuse development observations. Results are descriptive. See [file fingerprints](results_c/digests.json) and the report for artifact retention, scope and the additional inside-overlap diagnostics. Stage C scored no reserved observations.

## Stage D · Phases 12–15

[Audit and lock](stage_d/LOCK.md) · [Results and limitations](results_d/REPORT.md) · [Monthly observations and predictions](results_d/monthly.csv) · [All comparison tables](results_d/scores.csv) · [Recorded hashes](results_d/SHA256SUMS).

[Lock 9b8f6306](https://github.com/hsfhmmni/uniten-projects/commit/9b8f630643fcaf755819eb2de9046fd154027dd7) preceded the [single scoring run](https://github.com/hsfhmmni/uniten-projects/actions/runs/51007724840). A pre-opening date lookup failure is documented in the lock. The original evaluation files remain unchanged. Verify them from results_d with `sha256sum -c SHA256SUMS`. The first-quarter share in the report is labelled as a post-scoring description. No methodological amendment or inferential decision was made.

## Stage E · Post-scoring explanation

[Report, figure and sources](stage_e/REPORT.md) · [Monthly decomposition](stage_e/months.csv) · [All delays](stage_e/summary.csv). Derived from existing Stage D outputs. The interval bound uses realised demand and cannot be deployed. The manuscript and supervisor briefing are private. No new evaluation or amendment.

## E1–E4 · Before supervisor discussion

[Computational checks, closest precedents and economic context](refinement/REVIEW.md). The additional analysis uses post-scoring observations. No forecast settings changed. The rehearsal guide is private.

## E5 · Private manuscript revision

The revised author-review draft incorporates the E1–E4 checks, separates registered findings from exploratory explanations, and preserves the original draft. Seven editable tables were checked against the prepared values. Both Word and PDF exports succeeded. No paper, private document links or evaluation changes are included here. Author declarations, supervisor feedback, independent review and venue-specific formatting remain pending. E6 subsequently integrated eight figures into the private LaTeX draft. E7 reviewed venues without submitting anything.

## Stage F · Dashboard and audit

[Final audit](FINAL_AUDIT.md) · [Dashboard](output/dashboard.html) · [Viewer guide](EXPLAINED.md)

From this directory run `python site/build.py`, then `python site/audit.py` and `node stage_e/diagnose.mjs`. Run `python review/check_documents.py` with PyMuPDF installed to verify local links and the earlier proposal. The build reads the saved tables, shared texture and Project 1 Public Sans font. The HTML embeds the font, source licences and charts. Open it directly. No server is required.

Browser checks use Node.js with Playwright 1.66.1 and axe-core 4.14.1. Install them outside the project and point NODE_PATH at that node_modules directory. Run `node site/check.cjs` here with Chrome installed. Set CHANNEL to msedge to repeat with Edge. Set SNAP to an existing directory for screenshots.

### Download columns

The selected comma-separated values (CSV) file preserves the [monthly record](results_d/monthly.csv) and adds the selected period. b and d are input delays in months for electricity and manufacturing. target is the consumption month, origin is the simulated decision time, and last_y and last_m are the final eligible observations. bulletin and ipi identify publication dates. The Industrial Production Index provides the manufacturing series.

S repeats last year, G applies full growth, A averages them and P weights them by recent performance. E adds the electricity signal, M shares it with manufacturing and N halves it without using manufacturing. N is a diagnostic. actual and all forecasts use gigawatt-hours. loss_ is absolute error. Two-letter columns subtract the second error from the first. weight_ gives the fraction on growth. abs_y and abs_m are absolute annual movements, Ls and Lg are past loss sums, B compares these sums and Zy and Zi are rank signals. See the [registered formulas](PREREGISTRATION.md) and [amendment](METHOD_V1_1.md).

Charts round only for display. Axis limits change with the selected data. The historical panel follows the delay selector only. No data are fetched on page load. External evidence links point to the preserved source version.
