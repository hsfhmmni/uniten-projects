# Technical record

[Scope committed first](https://github.com/hsfhmmni/uniten-projects/commit/249bc5d4bafeadca14e32d4903e2e6bdc2bd9aab) · [Historical findings and resampling diagnostics](https://github.com/hsfhmmni/uniten-projects/blob/4bfee3a5417940504e095fc45c3b2d09b3682018/readiness/REPORT.md) · [Source comparison and limitations](DATA_FEASIBILITY.md) · [Screening register](screening.tsv)

The initial audit used the 2018–24 observations before this project was proposed. The manufacturing signal, three-month horizon and historical split are exploratory. Phase 01 sets out the problem. Phase 02 screens prior work. Phase 03 checks feasibility. None constitutes a registered experiment.

Additional exploratory work after seeing the two publications disagree included comparing consumption and generation components, substituting 2023–24 observations temporarily, checking the weak correlation outside pandemic comparisons and restricting comparisons to dates with all electricity inputs in the overlap. These checks cannot identify which series is correct. Earlier published findings are unchanged.

From the repository root, install pandas, pyarrow, numpy and PyMuPDF in a Python environment with curl available, then run `python 05-forecast-reliability/feasibility.py`. The [workflow](../.github/workflows/p5-foundations.yml) uses the archived data to calculate results. It reports whether current Parquet downloads differ, and rejects an unexpected bulletin fingerprint. If later sources change, reconcile them separately. No forecasts beyond 2024 are computed.

The [Phase 02 synthesis](LITERATURE.md) explains screening. DOI links can be opened by appending the identifier in the second column of screening.tsv to https://doi.org/. No full-text screening of all 348 records is claimed. No proposed solution, private paper or dashboard is included.
