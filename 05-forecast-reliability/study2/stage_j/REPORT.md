# Stage J · Locked implementation and audit

Project 5, Study 2 · 24 December 2026 · [Protocol 2.1.0](../registration-v2.1.0/PROTOCOL.md) · [Original record](../registration/PROTOCOL.md)

**This release implements the comparison. It contains no finding about whether manufacturing improved forecasting.** The lock identifier is the first pushed commit containing this folder's LOCK.sha256 on project-5-study-2. Its parent must be dc25b2d1331419317e8982e24927d7e8c59e5db8. The original registration is 0c136addfc080514653311b32146bd479a349d9d. Stage K requires a separate decision. Neither historical scoring nor live collection runs automatically.

## What changed

| Phase | Implementation |
|---|---|
| J1–J2 | [Model rules](models/MODELS.md) cover seasonal S, growth G, equal blend A, performance blend P, electricity E, matched F0 and economic F1. These reproduce the registered formulas. Historical Study 1 scores were not replayed. |
| J3–J4 | C0 and C1 share the median of eligible raw F0 misses. The only added signal is the rank of absolute annual manufacturing changes. The zero floor and both raw comparisons are retained. |
| J5 | Later application is restricted to registered lags, correction windows and the separate F1 correction diagnostic. Estimates stay at binary64 precision. |
| J6 | H6 explicitly excludes new fitted learners. No machine learning alternative, fitted coefficient or model selection entered the lock. |
| J7 | A1 records realised gain bounds for unresolved slots, abstentions, missing evidence and revision comparisons. These are neither forecasts of a probability range nor population confidence limits. |
| J8 | [Reporting rules](metrics/REPORTING.md) implement the sole exploratory two-frequency historical diagnostic, precision vetoes, historical comparisons, revision sensitivity, omissions, extremes, economic penalties and ten-system panel. The controlled runner supplies no independent assessment, so probability and interval stay withheld. |
| J9–J10 | Synthetic fixtures, independent computation, development-only fingerprints, leakage controls, 63-date rehearsal, evidence recovery and external time checks. |
| J11 | Code, settings references, input manifest, runtime fingerprint, calendar and tests sealed together. Both historical runs must agree before any subsequent release. |

## Evidence and limits

Four AI contributors worked on integration, forecasting, metrics and independent verification. The independent implementation indexes months and ranks separately. This review cannot substitute for a human statistician, an independent operational custodian or a verified industry cost threshold.

- 21 automated tests cover ties, near ties, zero losses, correction sign, maturity, reversal, flooring, malformed histories, embargoes, missing captures, a broken evidence chain, economic crossings and statistical safeguards. The independent program separately exercised 480 synthetic cases and 480 future changes, including 98 floor events. It observed 310 nonzero manufacturing controls and 119 changes under separate correction. Those counts only describe test coverage.
- [Exercise](exercise.py) reads Stage I calendar metadata, including eligibility and edition identifiers. It replaces every source value, truth and third-party prediction with synthetic data. All 3,011 eligible calendar rows and 152 separate-shift cases were exercised. For each calendar, independent checks covered the first, lower middle and last cases. 2,749 earlier simulated predictions stayed identical after altering future records. The panel equivalence gate passed on synthetic values only.
- A separate development adapter consumes the registered Project 2 extract ending December 2024. It uses the 27 authorised main targets only. The Stage I history hashes, independent references and deterministic replay must match. Only fingerprints were kept. No later Malaysian levels or real US and panel observations were supplied to the models. No empirical performance estimates were calculated.
- Timing checks enforce the prior issue when required, earlier component cutoffs, first eligible snapshots, stale data rejection, missed and late slot handling. Calendar logic covers year boundaries and leap days. A secondary copy reconstructed the virtual record chain and frozen +9 evidence. Reordered, altered or incomplete proofs fail. Individual future slots used simulated receipts. Two real external timestamp responses cover the synthetic chain head only. The rehearsal checks both independent timestamp providers against a separate trust bundle and rejects a modified payload. No study values were transmitted.
- The initial HTTPS connection to DigiCert failed. The standard timestamp endpoints returned signed responses over HTTP, verified with OpenSSL against a trusted certificate bundle and the original nonce-bearing requests. Only the public synthetic commitment digest was sent. OpenSSL 3.5.7 was used for this audit. A failed synthetic missing-cause fixture was corrected to include the required reason. No scientific rule changed.

## Prospective clock

The December 2026 implementation lock fixes [63 scheduled dates](schedule.json). First issue 31 January 2027 for April 2027. Last issue 31 December 2030 for March 2031. Final +9 endpoint 30 September 2031. Final +15 close and earliest prospective release 31 March 2032. All dates use Malaysian time. Collection attempts are at 17:00 and, for failed or corrupt responses, 17:30. Freeze earlier endpoints by 18:00. Externally seal the current issue strictly after 18:00 and before 23:00.

No automated service or human custodian is active. Before the first issue, arrange actual custody, immutable independent receipt storage, clock monitoring and fallback. The pure clock functions take parsed, validated snapshots. An operator must preserve the exact response bytes, request and receipt times, source URLs and release labels, eligibility, implementation hash, all forecasts and independently authenticated proof of issue or abstention. Never pass a self-declared proof flag for real work. A missed or unauthenticated record cannot be retroactively relabelled. No backfilling or discretionary postponement.

## Reproduce safely

From stage_j use Python 3.15.3 as pinned in environment.json, assertions enabled. Full verification also requires the original repository history and the Stage I local folder beside this directory. The Stage I archive was deliberately kept separate. No raw measurements are included here. Place the extracted stage_i folder beside the registration folders in the checkout. The standard library is sufficient for model and reporting code.

    python -B verify.py PATH_TO_OPENSSL PATH_TO_TRUSTED_CA_BUNDLE

This runs registration checks, 21 tests, independent comparisons and two separate processes for the synthetic and development runs. The external timestamp replies are rechecked offline only when both arguments are supplied. A changed operating system, Python executable or fingerprint stops the locked run. The test suite alone can also be run from this folder with:

    python -B -m unittest -v models.test_models metrics.test_metrics test_operational
    python -B independent/check.py

The future controlled entry point requires explicit Stage K authorisation, the exact clean pushed commit, the frozen Stage G archives, Stage I release and a new private directory outside the repository. It verifies the source digests, reconstructs issue windows, checks first/middle/last independent references, keeps predictions and labels separate, and retains two isolated copies with logs. A difference prevents a MATCHED marker. Respect that marker and the protocol before reading results. This is a procedural gate, not a security boundary. No real Stage K invocation has taken place. Any subsequent change requires a versioned disclosure before use.

Artificial intelligence coding tools assisted with the implementation, checks and writing.
