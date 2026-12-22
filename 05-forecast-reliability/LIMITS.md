# Stage B follow-up · limits on interpretation

**Phase 08 remains paused.** This evidence supplement does not amend [version 1.1](METHOD_V1_1.md), replace release dates or change any analytical inputs. No models were fit and no reserved comparisons were run.

## Timing

The [offline audit](https://github.com/hsfhmmni/uniten-projects/actions/runs/51003274409/job/157461673894) groups the latest electricity month allowed at each issue date. Different target dates and delays can reuse the same month.

| Evidence | Distinct electricity months | Scenarios |
|---|---:|---:|
| Posted bulletin dates, Nov 2022–Jul 2024 | 21 | 99 |
| Advance calendar, Nov 2021–Oct 2022 | 12 | 60 |
| No verified schedule or posting in this review, Jun 2019–Oct 2021 | 29 | 141 |

The [June 2022 bulletin, PDF page 5](https://www.dosm.gov.my/uploads/publications/20221005144617.pdf#page=5) gives the planned releases. The Malay December label and surrounding sequence resolve an inconsistent English year. [Timing checks](stage_b/timing.py) confirm all scheduled dates fall by their simulated cutoffs. Actual posting dates remain unknown for 201 scenarios. Even a posted issue cannot establish when the same figure appeared in the downloadable series. Keep the five registered delay scenarios.

## Earlier historical figures

[Seven bulletin files](evidence/public.py) were pinned by SHA-256 and checked against Project 2's copy of the development series, already reconciled to Project 1. Source: Department of Statistics, Malaysia. See Table 5.5 in [November 2021](https://www.dosm.gov.my/uploads/publications/20221020154043.pdf#page=71), [December 2021](https://www.dosm.gov.my/uploads/publications/20221019165137.pdf#page=71), [January](https://www.dosm.gov.my/uploads/publications/20221018172104.pdf#page=73), [March](https://www.dosm.gov.my/uploads/publications/20221007100138.pdf#page=73), [April](https://www.dosm.gov.my/uploads/publications/20221006110801.pdf#page=73), [June](https://www.dosm.gov.my/uploads/publications/20221005144617.pdf#page=73) and [July 2022](https://www.dosm.gov.my/uploads/publications/20221005145018.pdf#page=73).

[Reproduction log](https://github.com/hsfhmmni/uniten-projects/actions/runs/51003957571) covers 176 issue-month rows across 31 different months. We compared local totals and both consumption components, allowing 0.050001 gigawatt-hours (GWh) for rounding. Repeated months are useful for detecting revisions. They are not independent observations.

| Reference period | Printed totals compared | Outside rounding | Largest absolute difference (GWh) |
|---|---:|---:|---:|
| 2020 | 72 | 0 | 0.0484 |
| 2021 | 83 | 83 | 72.14 |
| Jan–Jul 2022 | 21 | 21 | 388.38 |

In March 2022 the bulletin reported February local consumption of 12,189.6 GWh. The archive gives 11,801.22 GWh. All component sums were consistent within 0.1 GWh. Eight distinct reference months had different printed totals across issues. These discrepancies predate the [2023–24 differences](SUPPLEMENT.md). Their causes may differ. Dates on covers identify issues, not the day the figures became public.

Together the two checks cover 55 distinct reference months with at least one older observation. Aug–Dec 2022 remains a gap between them. Never splice these selected issues into a supposed first-release series. The registered source sensitivity analysis only tests the 2023–24 substitution. Report this limitation alongside any results. The separate [R1 protocol](supplement/R1.md) now covers the earlier issues. It was registered after these differences were known and has now been [evaluated separately](results_c/REPORT.md).

## Independent evidence

The [Energy Commission 2021 report](https://www.st.gov.my/contents/files/download/87/ST_Annual_Report_2021_Compressed1.pdf#page=124) gives quarterly Peninsular figures. Its [2019 statistics](https://myenergystats.st.gov.my/documents/d/guest/performance-and-statistical-information-on-the-malaysian-electricity-supply-industry-2019#page=17) give annual state consumption. Neither supplies a matched monthly national validation series. The [operator archive](review/COVERAGE.md) also lacks verified original issue times. Keep these separate. Obtain matching geography, consumption definition, units, issue times and revision history before accepting a comparator.

## Protection and interpretation

The calendar job drops privileges inside a separate Linux network namespace and verifies that only loopback exists. The archive job still needs the original files and network. This protects the replay from accidental downloads. The public archives remain accessible elsewhere. The isolated run reproduced all 11 file hashes and passed 2,400 future-data tests.

Keep the [descriptive inference limits](review/INFERENCE.md). Reusing observations across scenarios does not increase the 36 common comparison months. No superiority or deployment claim is warranted. A future confirmatory study needs independent review, agreed practical thresholds and new observations. The [publisher enquiry](SOURCE_REQUEST.md) and [operator request](review/DEMAND.md) remain unsent.
