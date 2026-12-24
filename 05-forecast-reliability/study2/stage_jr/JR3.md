# J-R3 | 24 December 2026 | HOLD for independent review

Read [A4](../registration-v2.3.0/A4.md) first. The original REVIEW.md and CHANGES.md describe earlier candidates. Preserve both. The A4 branch starts at the A3 registration and contains the new registration b487eebb421f8d35ff94f25ba53a9bf39885561a followed by this candidate. The implementation was ported from abf6d00a1d9714d866914a40ea1b590a3f655147. Keep that branch unchanged. Only this candidate's runner may be considered after independent review, external SHA acceptance and separate permission. Do not stack a correction on this candidate. Follow A4 for replacements.

## Research assessment

The earlier synthetic script in test_jr12_extra.py used 59+107 observations, then started at origin 59 and stopped before n−3. That yields 104 targets. The corrected simulation uses 169 observations and 107 targets. It also uses shared paths across proxies and a different random sequence, so the difference cannot be attributed solely to length. Run python -B attribution.py to repeat it. Each of 300 paths per condition uses the same three-month horizon and lag-three cutoff, no fitting, a 12-month median correction, seasonal variation and persistent noise. The shock condition gives each month a 15% chance of a shock. Comparisons use a strict 1e−9 margin in mean absolute error.

|Substitute for manufacturing|Wins over both C0 and CE without shocks|With shocks|
|---|---:|---:|
|Identical electricity|0|0|
|Trailing three-month electricity mean|199|31|
|Exponential smoothing with weight 0.5|226|75|
|One-month lag of electricity|126|11|
|Independent noise|28|2|

The smoothed and lagged signals are deterministic functions of the electricity history available by the cutoff. They introduce no independent observation. Their ranks can differ from the electricity rank, changing the forecast by (G−S)(Zproxy−Zy)/8 relative to CE before clipping. The forecast can therefore change, and sometimes improve, with no manufacturing input. These are artificial counterexamples. They do not estimate the benefit of manufacturing in any country. Some transformations use earlier available observations beyond the current 37-month rank block. They are research illustrations only. Adding the best-performing smoother after these trials would change the question. Keep the registered tests of specified rules, with no claim of informational uniqueness. A separate future study could predefine a richer electricity benchmark.

## Dispositions

- R2 historical release restrictions, four recoverable monthly gains under the auditor's linear reconstruction, the 2025 warning and all original model arithmetic remain unchanged. N-10 and N-11 are addressed through explicit limits in the release. The 45-month Malaysian CE comparison remains pooled.
- N-02 and N-04. Fresh transaction directories only. Step, phase and error type are recorded without worker payloads. Atomic rename is the commit point. Before it, cleanup and HOLD apply. After it, the completed file is authoritative even if the operator receives an interrupt. Use runner.classify only for triage. A single apparently valid file still requires verification of identity, provenance and completeness. Quarantine any abandoned directory or contradictory status. No software cleanup is guaranteed after power loss.
- N-05. Failed decoders permit the scheduled retry. A missing dependency remains a setup error. In the prior 400-file mutation fixture, 388 decoder failures reached retry, including 267 operating system errors. Twelve still parsed. Another seed produced 387 failures and 13 parseable copies. These tests cannot detect every altered value. Require trustworthy transport and preserved bytes. Process termination or true resource exhaustion still needs external recovery.
- N-06 and N-07. Explicit predecessor gaps, unavailable endpoints and logged unusable out-of-window requests preserve later collection without reclassifying missing evidence as zero. A missed retry must still be logged. No backfill.
- N-08 and N-09. Byte replay and receipt checks are separate. A failed proof cannot hide a second altered freeze. Route errors are recorded separately and the backup is evaluated independently. Missing evidence withdraws the complete claim.
- N-03. The clean candidate is a direct child of A4. The runtime gate also checks A3 and original J ancestry. Earlier branches remain intact.

## Verification and remaining work

Use python -B -m unittest -v test_a3 test_a4 and python -B synthetic.py here with the three calendar metadata files in the offline review kit. PyArrow 26.0.1 was used for both parser tests. The inherited branch expectation now targets A4. The synthetic harness now creates a fresh output directory. The prior historical attack script was adapted to check the additional ancestor, both valid and invalid lineages and refusal of stacked commits. The older mock initially confused HEAD^^^ with HEAD^^. The live corruption script now actually attempts the retry instead of predicting behaviour from exception type.

One Codex agent ran 17 candidate tests, 21 legacy tests, 480 independent reference cases, 37 adapted historical checks and 39 live checks. Two prediction passes matched on 3,163 synthetic forecasts. Future perturbations preserved 2,749 earlier forecasts. These are developer checks. No reserved evaluation, human review, service activation or claim of independent approval.

The 24 January 2027 readiness review and 31 January first opportunity remain unchanged. The operator, real source timing, independent custody, trusted timestamp integration, clock monitoring, immutable storage, environment and full external rehearsal are outstanding. If readiness fails, stop launch under A3. See OPERATIONS.md. Human methods review, library searches and planner input remain outstanding. No production data or credentials belong in the audit package.
