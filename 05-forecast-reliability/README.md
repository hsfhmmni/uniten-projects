# Can manufacturing help us judge an electricity forecast?

By Hasif Hammani Mohd Alizam

[Explore the dashboard](https://hsfhmmni.github.io/uniten-projects/05-forecast-reliability/) · [Offline dashboard](output/dashboard.html) · [Read the final audit](FINAL_AUDIT.md)

[Study 2: Try the forecast method with invented inputs](study2/README.md). This example contains no Study 2 results.

Download the HTML file and open it in a browser. The figures and controls work without internet access.

Suppose we expect Malaysia to use as much electricity as it did in the same month last year. When should we adjust that forecast for recent growth?

**The answer changed over time.** At three months ahead, adjusting for growth added 365 gigawatt-hours to the average absolute error in 2020–22 and saved 282 in 2023–24. These figures assume a two-month reporting delay. Using an earlier bulletin cut the later saving to 161. At four months’ delay the winner changed with the data version. [The revised bulletin matches OpenDOSM](SUPPLEMENT.md).

**Manufacturing helped in the historical comparison.** Over 2022–24, average absolute error fell from 623.65 to 577.07 gigawatt-hours, a 7.47% reduction. The rule did worse in 2022 and one of 20 source and timing scenarios. [Development results](results_c/REPORT.md)

**The advantage shrank in the reserved pilot.** Manufacturing reduced error against the electricity-only rule by 2.47% in 2025 and 0.40% in the April–December subset. It increased error by 3.80% in provisional January–June 2026. The simple same-month-last-year forecast had the lowest average absolute error in 2025. [Reserved results](results_d/REPORT.md)

[Read the plain-language guide](EXPLAINED.md) · [See the evidence](DATA_FEASIBILITY.md) · [Read the effective method v1.1](METHOD_V1_1.md)

[Stage A review and questions for discussion](review/REVIEW.md)

[Editable Word proposal](Proposal.docx) · [PDF with references](Proposal.pdf) · [Read on mobile](PROPOSAL.md)

### Research record

[Final open-access review and screening flow](review/CLOSEOUT.md) · [Workplan and outstanding decisions](WORKPLAN.md). [Stage B](stage_b/REPORT.md) verified 84 months of data and checked what each forecast could use. The [R1 supplement](supplement/R1.md) tested seven earlier issues. [Why the adjustment changed direction](stage_e/REPORT.md). Supervisor review is pending.

[01 Research brief](FOUNDATIONS.md) · [02 Literature review](LITERATURE.md) · [03 Data feasibility](DATA_FEASIBILITY.md) · [04 Original registration](PREREGISTRATION.md)

[Technical record](DETAILS.md) · [Registration v1.0](https://github.com/hsfhmmni/uniten-projects/commit/40c32cba9f4376d8bd70c5ec4a38bee1c32ee526) · [Change log](AMENDMENTS.md)

I built this project with help from AI coding tools. Every number here comes from the project code or its cited data sources.
