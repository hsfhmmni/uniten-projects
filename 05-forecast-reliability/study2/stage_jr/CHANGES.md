# Replacement candidate r2 | Dated disclosure

24 December 2026. Written before any Study 2 historical scoring. No measured result was used or seen.

## Why this exists

The JR12 AI re-audit placed the first candidate on HOLD. Hasif chose to fix it. The changes were written by the same AI that performed the audit, so **this version needs a check by someone else** before acceptance.

## Lineage

- The first candidate, `715b456ed7d5e467d157a5ffde8d6cfa8d45a8a7`, stays unchanged on `project-5-study-2-a3`. It is superseded and must not be run.
- This candidate is on `project-5-study-2-a3-r2`. Its direct parent is still Amendment A3, `76f815a3d615b8ef5f25f95ddc53924812db207d`.
- A3 names the first branch. This note discloses the different branch name. Everything else in A3 stands.
- Any further correction needs its own branch from A3 and a new note here.

## What changed

| Finding | Change |
|---|---|
| N-01 | The Malaysian and dated US releases no longer include leave-out block means or per-month revision rows. They keep the block count, minimum, maximum and positive share that H12 asks for. Revisions keep both summaries, the changed count, and missing dates and count. Full detail stays in memory for matching the two runs. |
| N-02 | On any failure, unreleased scores are deleted, or emptied if the file cannot be deleted. `HOLD.json` records whether that worked. This includes interruption by the operator. |
| N-03 | The branch name in the runner is updated, and the replacement route is stated above. |
| N-12 | The revised US warning now states the 2025 edition break, the affected targets and the maximum gap. |

The forecasts, CE, calendars, scoring arithmetic, thresholds and `live_a3.py` are unchanged.

## What remains

- Two monthly gains per arm can still be worked out from summaries the protocol requires: December 2017 and December 2018 for the dated US, December 2022 and January 2023 for Malaysia. They follow from calendar-year means and the registered subsets. The first candidate exposed 35 and 15 months. Public inputs also allow full reconstruction.
- N-04 (little detail in `HOLD.json`), N-10 (limits of CE) and N-11 (one pooled Malaysian CE cell) are unchanged.
- **Live collection stays on HOLD.** N-05 to N-09 are not fixed here.
- `REVIEW.md` describes the first candidate. This note takes precedence where they differ.
