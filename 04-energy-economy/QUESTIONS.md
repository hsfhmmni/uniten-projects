# Questions Dr. Hazli may ask

## What did this add to the earlier projects?

Project 1 supplied checked electricity data. Project 2 supplied weather, manufacturing and a simple rule worth testing. This project asks how use moves with output, how that relationship differs by customer group and whether delayed information improves a forecast. It shares the statistical testing code with earlier projects.

## Why focus on manufacturing?

It is measured monthly and can be matched to electricity use. Gross domestic product (GDP) measures broader output at a different frequency. Interpolating annual GDP would manufacture monthly observations. Manufacturing cannot represent services or the entire economy.

## How can a correlation be 1.243?

It cannot. The number is a difference between two correlations measured on the same dates. Subtracting a negative correlation makes the gap larger. The gap can range from −2 to 2.

## Are these household and factory meters?

No. The commercial category includes industry and mining. Domestic includes public lighting. We cannot isolate individual industries or households from these totals.

## Why remove 2022 when studying 2020 and 2021?

A change in May 2022 uses May 2021 as its starting point. The exclusion checks both dates. It leaves 2019, 2023 and 2024. A gap of 0.049 in that smaller sample cannot establish a zero relationship.

## Could the gap come from trends or one extreme month?

The gap stayed positive after detrending and after every single-month deletion. No circular shift matched its absolute magnitude. An entire period of shared disruption still matters. Even the last rolling window contains growth comparisons touching 2021.

## What explains the opposite intensity trends?

The series starts at different levels in 1980 and 1997. Both comparisons end in 2024. The accounting method also weights each annual change by the energy used at that time, so cumulative intensity contributions need not have the same sign as a simple endpoint comparison.

## Does Malaysia’s ranking mean that its factories are inefficient?

No. The ranking is among six selected countries. It mixes economic structure, energy conversion, climate and technology. Primary energy per unit of output differs from both energy per person and engineering efficiency.

## Why does the machine learning model improve and still lose?

Adding manufacturing saved 85.67 gigawatt-hours against the same forest without it. The later growth rule still missed by 251.21 fewer gigawatt-hours than the improved forest. These answer different comparisons.

## Did the model see future data?

Training stopped at the assumed publication cutoff. Corrupting later data left eligible inputs unchanged. The annual scenario using actual future GDP is explicitly hypothetical. Revisions in historical files prevent a fully real-time claim.

## Why withhold the twelve-month test?

The rule requires at least 36 errors for that horizon. There are 24. Forecasts overlap, so treating them as independent would overstate precision.

## What prevents cherry-picking?

Earlier exploration was disclosed. The registered settings fixed one primary monthly contrast, omissions and an eight-slot forecast family. Later comparisons have separate plans and labels. The same dates were reused, so fresh evidence is still needed.

## Would you deploy this forecast?

I would start a prospective comparison with the growth rule. Save each publication as it arrives, fix forecast dates and costs before evaluation, record failures and assess both average misses and costly extremes. No operational saving has been established.

## What would make the study stronger?

Longer consistent monthly histories, separate industry meters, archived release vintages and new test months. A causal question would also need a defensible external source of variation.

[Data definitions](DATA_CARD.md) · [Research record](PREREGISTRATION.md) · [Audit](ROBUSTNESS.md)
