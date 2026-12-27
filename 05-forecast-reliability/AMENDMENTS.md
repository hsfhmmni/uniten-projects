# Method changes

Version 1.0 is the original Phase 04 registration. No amendments at registration. See [the technical record](DETAILS.md) for the permanent reference. Keep earlier versions accessible.

For each revision record the date, author, original wording, proposed change, reason, outcomes already seen, affected outputs, commit and whether the results are exploratory. Distinguish editorial changes from changes to the experiment.


## 1.1 · 21 December 2026 UTC · Adopted on the Project 5 branch

Drafted by an AI coding agent at the repository owner’s request. Academic review pending. [Effective text](METHOD_V1_1.md) · [Original section 8](PREREGISTRATION.md#8-prospective-follow-up)

Original wording included “A positive mean and primary p below 0.05 permit evidence of lower average error for this rule under this test.” and “A negative significant result favours E.” The four secondary comparisons used Holm at 0.05.

Withdraw both directions of formal inference and all secondary decisions. Retain original diagnostics for transparency. Add fixed consecutive-period omission summaries for the complete live comparison. This affects the prospective report, tables, interpretation and future reporting code only.

Reason: excessive synthetic false positives and poor performance of the follow-up cutoff. This is a post-simulation change before reserved scoring. Development evidence from 2018–24, historical revisions, incidental later bulletin exposure and synthetic experiments were known. No reserved E versus M scores or prospective results informed this change. Diagnostic inferences are exploratory. No model or target changed. The amendment commit is recorded in the subsequent verification entry.

[Amendment commit aff41f16](https://github.com/hsfhmmni/uniten-projects/commit/aff41f168959d7868dfc17ba80ad898bd38e0280). [Version guard and synthetic reporting checks](review/check_policy.py) compare cumulative sums against direct calendar exclusions. Both were written by the same assistant. This is a computational cross-check only.

## R1 · Separate exploratory supplement · 22 December 2026 UTC

Drafted by an AI coding agent at the repository owner’s request. [R1 registration 337c8b3b](https://github.com/hsfhmmni/uniten-projects/commit/337c8b3b238c85e4f549d4b695705209ffed44e4) · [Protocol](supplement/R1.md) · [Settings](supplement/r1.json).

Section 7 originally specifies “Substitute January 2023–December 2024 local totals from Table 5.5 of the January 2026 bulletin for both input and scoring.” That grid and version 1.1 remain unchanged. R1 adds separate historical tables and monthly records for seven earlier issues because differences were also found in 2021–22. No new primary comparison, tuning or change to reserved scoring.

Known before registration were the earlier development patterns, Stage A simulations, incidental later bulletin exposure and [the issue comparisons](LIMITS.md), including the February 2022 gap of 388.38 gigawatt-hours. This is a post-inspection decision before Stage C. No R1 forecast comparisons or reserved scores informed it. Academic review remains pending.
