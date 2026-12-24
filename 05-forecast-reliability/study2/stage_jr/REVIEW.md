# Stage J-R | Candidate for independent re-audit

> This review describes the first candidate, 715b456. Read [CHANGES.md](CHANGES.md) for the replacement.

24 December 2026 · One Codex agent · **HOLD before K**. This is a Git preregistration and an implementation candidate. It is neither a final lock nor an independent sign-off. No reserved forecasts, empirical errors or test results were produced.

## JR1–JR5 | Question and evidence

Can a manufacturing signal reduce three-month-ahead electricity forecast errors after accounting for publication delays and information already in electricity? Read [A3](../registration-v2.2.0/A3.md) over A1/A2. The original nine predictions are untouched. For S seasonal, G growth, p baseline weight, Z ranks and c the F0 correction, the matched electricity control has weight p + Zy/4. C1 has p + (Zy+Zi)/8. Their untruncated difference is (G−S)(Zi−Zy)/8. If both are clipped the difference is zero, and if only one is clipped its magnitude can only fall. A win over C0 alone could reflect the larger total rank coefficient. A win over CE tests this particular replacement of half the electricity signal. It cannot establish a general manufacturing effect.

I reran the two independent auditor scripts with their original seeds on artificial data. Equal ranks gave 60/60 wins over C0 with mean gains of 6.55 and 17.12 gigawatt-hours (GWh) without and with shocks. The corresponding CE gains rounded to 0.000 GWh. Unrelated factory data cleared the 2% screen in 5.3% of 300 synthetic 48-month periods. These are illustrations, never probabilities of real success.

[Coroneo and Iacone](https://eprints.whiterose.ac.uk/155897/15/jae.2756.pdf) use a cube-root bandwidth in their comparison. At 586 months this gives eight frequencies. Treat this as a study choice, not a universal optimum. At a simulated shift of 2.8 long-run standard errors with independent errors, 2,000 draws gave 57.1% power at two frequencies and 75.7% at eight. Null rates were 5.3% and 5.9%. Across the auditor's slow-component simulations, conditional rejection among passing cases was 7.6–10.9% at nominal 5%. This selection illustrates why automated flags cannot certify stability. No bandwidth change or replacement test. A3 disables the diagnostic entirely during K. The private process still computes descriptive paths for matching. Public series and source code prevent any guarantee of statistical blindness.

## JR6–JR8 | Timing and contribution

Recounted the 44 Monthly Statistical Bulletin entries in the Study 1 release ledger. Days before month end 0/1/2/3/4/5 had counts 17/10/9/1/4/3. A bulletin date does not establish the Parquet update time. A first valid stale file blocks a retry. Five lost complete opportunities preclude interpreting the 44-slot screen. Under independent monthly reliability of 99%, all 63 seals succeed with probability 0.99^63 ≈ 53%. Shared outages could invalidate independence. See [operations](OPERATIONS.md).

The [US Energy Information Administration's January 2023 retail sales model](https://www.eia.gov/analysis/handbook/pdf/STEO_Electricity_Consumption.pdf) uses industrial production. The official pre-outlook comparison therefore cannot isolate manufacturing and documentation for one edition cannot establish every vintage. [Liu et al., 2018](https://doi.org/10.3390/su10093282) describe Chinese consumption from July 2009 through November 2017 and national statistics plus a power company. Retire the Shandong attribution in the archived Stage G notes. Their geographic scope and predictor release assumptions should not be inferred from affiliations. The contribution is a preregistered comparison under explicit delays and revisions. Avoid priority claims. Ask a planner for the decision deadline, geographic boundary, unit, meaningful error size and asymmetric costs before claiming practical relevance.

## JR9–JR11 | Audit trail

- Original J ends at 76214b7d3adede3dd2ea36269c09cb930785ecd9. A3 was pushed and remotely checked as 76f815a3d615b8ef5f25f95ddc53924812db207d before adding this code. The separate candidate follows A3 directly.
- From this directory run `python -B -m unittest -v test_a3` and `python -B synthetic.py`. PyArrow is optional for the synthetic adapter test, verified separately with 26.0.1. The historical code uses the original pinned Python environment. Synthetic fixtures rebuild the grid from date metadata alone.
- Two fresh forecast processes and two fresh reporting processes agreed. 3,011 shared-shift predictions and 152 separate corrections were checked in each prediction pass. All 2,749 earlier outputs survived future perturbation. The inherited tests and reference exercise also passed. Synthetic success establishes implementation behaviour only.
- Only runner.controlled_run is the future entry point. The operator must separately document permission and the accepted SHA. A string parameter cannot authenticate a person. Use an isolated clean checkout, restrict access to the data and private working directory, and prohibit direct calls to workers and the archived runner. No reviewer override. Whole-study halt on any failure. A rejected run requires an incident review before any fresh directory is used.
- The release excludes the revised path and inferential fields. It carries the 2025 warning. [Stage I](../stage_i/REPORT.md) documents all twelve differences in the October 2026 edition, up to 3,529.273 GWh. Keep the registered vintages. Stage I remains a local archive and may be absent from a public checkout.

## All 32 audit dispositions

|ID|Action and remaining limit|
|---|---|
|H-01|Stage K inference removed. Restricted release tested in synthetic.py.|
|H-02|CE comparison in analysis_a3.py and live_a3.py. Equal-rank and opposite-sign checks.|
|H-03|Prediction mismatch prevents either scoring call. Score mismatch blocks output.|
|H-04|New branch and direct parent pinned. External acceptance still required.|
|H-05|Global halt registered with incident phase. No selective arm release.|
|H-06|Edition break printed alongside revised result.|
|H-07|Every date checked against independent.reference.|
|H-08|Exact binary ties retained. Near ties can split, including earlier corrections.|
|P-01|Open. No named custodian or activated service. Readiness deadline 24 January 2027.|
|P-02|Open. Proxy calendar counted. Actual file arrivals need monitoring.|
|P-03|Dual route evidence interface and partial reporting tested. Real receipts pending.|
|P-04|Minute windows, 20-minute expiry, missed records and stale rules tested.|
|P-05|Original January 2027 start retained.|
|P-06|Offline byte replay, freeze and seal checks. Real storage and verifier pending.|
|S-01|Drift risk reproduced. No calibration claim.|
|S-02|Power sensitivity reproduced. No bandwidth selection.|
|S-03|No diagnostic or reviewer switch in A3 path.|
|S-04|Original impossible interval remains retired.|
|S-05|Triangle-inequality endpoints retained with authenticated abstentions only.|
|S-06|Delayed-feedback special case remains outside scoring.|
|V-01|Original formulas and independent synthetic reference retained.|
|V-02|Release-clock restrictions and future perturbation verified.|
|V-03|All five calendar sizes reproduced on synthetic inputs.|
|V-04|Inherited reporting tests and new CE checks passed.|
|I-01|Planner validation open. No deployment claim.|
|I-02|Maximum and worst-four retained. Screens descriptive only.|
|O-01|Official comparator precedent cited in emitted clock note.|
|O-02|Limited incremental prediction question stated above.|
|O-03|Publisher PDF checked. Withdraw Shandong description.|
|U-01|All 35 Stage I manifest entries and source archives hash-checked. Independent human data reconstruction outstanding.|
|U-02|Original receipt, runtime, tamper and branch checks repeated. Candidate acceptance remains external.|
|U-03|Human methods review and authenticated library searches outstanding.|
