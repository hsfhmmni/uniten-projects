# Why can a good forecast go wrong?

**Where we are.** We [checked the data and dates](stage_b/REPORT.md). For example, imagine forecasting December 2024 on 30 September. With a two-month reporting delay, the latest figures we allow are from July. We have now [checked the reserved months](results_d/REPORT.md). The [review](review/CLOSEOUT.md) found studies using economic data and studies combining forecasts. [Our historical test](results_c/REPORT.md) found smaller errors on average with manufacturing. It was closer in 21 of 36 months, tied once and did worse in 14. The advantage came from 2023 and 2024. [See the workplan](WORKPLAN.md).

In 2025, using manufacturing reduced the average miss from 515.37 to 502.61 gigawatt-hours compared with using electricity alone. Simply using the same month last year did better than either. In the first six months of 2026, the manufacturing rule was further from actual use every month than the electricity-only rule. Those six figures may still be revised.

Suppose a country used 100 units of electricity last July. A forecast based on last July gives 100. If the latest published annual growth rate is 10%, a growth-adjusted forecast gives 110.

If actual use is 108, the first forecast misses by 8 and the second by 2. Applying growth saves 6 units of error. If actual use is 99, it costs 10 extra units of error. These are invented examples.

We want to know whether a published change in factory output helps us tell these situations apart before July. This is difficult because statistics arrive late, and a rebound can look very large when last year's starting point was unusually low.

There is another complication. Two official releases give different historical electricity figures. An apparent economic change could partly reflect how the numbers were counted. That is why the first step is to check the data.

## How can we tell whether factory output helps?

Imagine combining the forecasts of 100 and 110. Giving each half the weight predicts 105. If recent growth has led to large mistakes, we might give it less weight. The question is whether information about factories can improve that decision.

Both main forecasts consider recent mistakes. One judges how unusual the latest electricity movement is. The other shares that judgement between electricity and manufacturing. A third check simply reduces the influence of electricity fluctuations. If that does just as well, the manufacturing figures may add little.

## Why does the calendar matter?

Imagine issuing a January forecast at the end of October. If figures arrive two months late, August is the latest month we can use. A September reading would give the forecast information that nobody had at the time.

The 2025 figures already existed when the question was chosen. We can replay the decisions on paper. Only predictions saved before actual outcomes arrive can show how the method works in a live test.

A few unusual months could make one forecast look better. After a complete live study we will check what happens when we leave out each possible six-month or twelve-month stretch. Even a small statistical p-value will not prove which rule works better in general.

## What if the published numbers change?

An older bulletin can give a different figure for the same month. That can change both the forecast we would make and the number we judge it against. The [R1 supplement](supplement/R1.md) changed one side at a time, then both together. None of the seven earlier issues reversed the average result, although one separate test with later revisions did. We cannot tell from these copies alone what a forecaster actually saw.

[Read the rules](METHOD_V1_1.md) · [See the data limitations](DATA_FEASIBILITY.md)

## What if both starting forecasts miss?

If the two starting estimates are 100 and 110, any blend between them gives at most 110. If demand reaches 120, even a perfect choice between those limits misses by at least 10. That happened in three of the six provisional months at the main delay. [See the monthly picture](stage_e/REPORT.md).

## Try it yourself

1. Open the [dashboard](output/dashboard.html). Leave both reporting delays at two months. The first number is the electricity delay and the second is the manufacturing delay.
2. Compare the 2025 bars. The manufacturing rule beats electricity alone, but repeating the same month last year gives a shorter bar. The percentages measure forecast error, not changes in consumption.
3. Select April–December to remove the first three targets. These nine months already belong to the pilot.
4. Select provisional 2026. Tap January, then March. January's actual use was above both starting forecasts. March's actual use was between them. A better weight could have reached March in hindsight. A planner would have had to choose it in advance.
5. Set both delays to four months. In the historical panel compare growth in the archive with the earlier inputs and targets. The sign changes. That is why someone repeating the study needs to know which edition was used.

Use the Tab and Enter keys to explore months without a mouse. Download the selected records to check the figures. The [column guide](DETAILS.md) explains the file.
