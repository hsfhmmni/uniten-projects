# Electricity and the economy, explained

Start with a factory receiving more orders. Its machines may run longer. At the same time a change in weather could increase air conditioning at home and at work. Seeing production and electricity move together leaves several possible explanations.

[Study map](methodology.svg) · [Dashboard](output/dashboard.html) · [Questions for discussion](QUESTIONS.md)

## 1. What is growing?

Gross domestic product (GDP) measures output across the economy. Real GDP accounts for price changes. Manufacturing production is a monthly index of one part of the economy. A 5% increase in the index means more production relative to the comparison period. It does not mean factories account for 5% of GDP.

A kilowatt is a rate of using power. A kilowatt-hour measures energy used. A gigawatt-hour is a million kilowatt-hours. Annual energy accounts use tonnes of oil equivalent to put different fuels on a common scale.

The monthly calculation compares the same month across years. If electricity goes from 100 to 110, growth is 10%. This helps with regular seasonal patterns. Annual regressions use 100 times the natural logarithm of the ratio, about 9.53 in this example. Log changes add across years.

## 2. How closely do two series move together?

Imagine one dot per month, with manufacturing growth along the bottom and electricity growth up the side. Pearson correlation describes how closely the dots follow an upward or downward straight line. It ranges from −1 to +1. A value near zero can hide a curved relationship. Spearman correlation repeats the calculation using ranks, which reduces the influence of extreme sizes.

The main question compares the commercial correlation (+0.766) with the domestic correlation (−0.476). Subtract the second from the first using the same dates. With unrounded inputs the difference is 1.243. A difference between correlations can exceed one. A positive gap alone does not guarantee a positive commercial correlation.

A regression line estimates how much the vertical value changes on average as the horizontal value rises by one unit. Its slope has units. Correlation does not. R² describes how much of the outcome’s variation the fitted line accounts for within the sample. It says little by itself about future forecasts.

## 3. Why does the pandemic filter remove three years?

April 2022 growth compares April 2022 with April 2021. To remove any comparison involving 2020 or 2021, remove the target years 2020, 2021 and 2022. That leaves 36 months and a correlation gap of 0.049. Dropping a single extreme month gives a very different check from dropping a period of disruption.

A rolling window calculates the same result for three years, moves ahead one month and repeats. Adjacent windows share 35 months. All 37 windows contain pandemic comparisons. They cannot count as 37 independent confirmations.

## 4. How uncertain is the answer?

A moving-block bootstrap draws consecutive groups of months, keeping the three variables together. It builds many alternative samples and recalculates the gap. The middle 95% of gaps for the main block length ran from 1.000 to 1.437. That describes uncertainty under the resampling assumptions. It cannot promise the same result in another economic setting.

A control is another measured influence. We fit each growth series to temperature differences, working days and the share of Ramadan. The remainder is a residual. Correlating the residuals checks whether the relationship remains after these measured effects are removed. Unmeasured influences can remain.

A trend can make two unrelated series appear close. Detrending removes an estimated pattern over time. A unit-root test checks whether a persistent random trend can be ruled out. An inconclusive test leaves uncertainty. When errors follow one another, ordinary standard errors may be too small. The Ljung–Box diagnostic looks for that pattern. The audit also reports uncertainty estimates that allow nearby errors to be related.

A variance inflation factor measures overlap among predictors. Two manufacturing readings only months apart can contain much the same information. It then becomes hard to tell which deserves credit.

## 5. Can output rise while energy use falls?

Energy intensity is energy used for a unit of output. If output grows 10% and energy use grows 3%, intensity falls even though use rises. That is relative decoupling. If output rises while energy use falls, it is absolute decoupling. A contraction in output is recorded separately.

The accounting identity multiplies population by output per person and energy per unit of output. The middle quantities cancel, leaving energy. The logarithmic mean Divisia method divides each annual change among the three factors using weights based on the energy levels at both ends. Contributions add back to the observed change. A negative contribution offsets growth. It cannot prove an efficiency policy worked.

For international comparisons, purchasing power adjustment allows for differences in what money buys. Primary energy counts energy before conversion, while final energy is delivered to end users. Energy per person and energy per unit of output answer different questions.

## 6. What counts as a fair forecast?

At each forecast date, hide later records, fit using eligible earlier examples and predict the target. Then move the forecast date forward and repeat. This is walk-forward testing. Using future information is called leakage. The audit replaces unavailable values with extreme numbers to check whether they enter the model.

For a three-month forecast with a two-month publication delay, the newest electricity and manufacturing readings are five months before the target. Temperature has its own delay. Annual forecasts use actual future GDP only in an explicit what-if scenario. The historical simulation uses the previous autumn’s published expectation.

* **Seasonal rule.** Reuse the latest available reading for the matching calendar month.
* **Growth rule.** Multiply that reading by the latest observed annual growth factor. For example, 100 times 1.06 gives 106.
* **Ridge regression.** Fit a weighted combination of inputs while discouraging very large weights. Scale the inputs using training data alone.
* **Random forest.** Average many trees that divide earlier examples into groups. Repeating with different random seeds checks how much randomness changes the result.
* **Artificial indicators.** Add random steps together to make a series that drifts over time. Compare 20 such series with manufacturing. A low count of artificial indicators doing as well is interesting, but it is not a formal probability.

## 7. Which forecast should we choose?

Mean absolute error averages the size of each miss. Root mean squared error gives extra weight to large misses. Mean absolute percentage error divides by the actual value and becomes unstable near zero. Mean absolute scaled error compares each miss with a historical baseline scale available at that time. Smaller is better for all four.

The forest missed by 882.63 gigawatt-hours without manufacturing and 796.96 with it. That is a 9.71% improvement. The simple growth rule missed by 545.75. Ask both whether an input helped and whether the resulting forecast was the best available.

The Diebold–Mariano comparison uses differences in losses on the same dates. A p-value measures how unusual the evidence would be under the test’s null assumptions. It is not the probability that a model is right. Holm adjustment makes it harder to declare a win simply because many comparisons were tried. Twelve-month forecasts overlapped too much for the registered sample-size rule.

## Try it in the dashboard

Choose manufacturing and commercial growth, switch the pandemic exclusion on and compare the number of months. Next change the national start year from 1980 to 1997. Finally choose three months ahead, a two-month delay and random forest. Explain why the forest improved and why the growth rule still deserves attention.

[Technical record](DETAILS.md) · [Data card](DATA_CARD.md) · [Research background](LITERATURE_REVIEW.md)
