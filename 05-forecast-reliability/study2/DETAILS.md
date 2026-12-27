# Forecast method and verification

## Scope

This is a simplified teaching example of one adjustment in [the Study 2 design](https://github.com/hsfhmmni/uniten-projects/tree/9d8b1984de25d585c9705e11a4f58956a7ec60b5/05-forecast-reliability/study2/registration). The page includes no observations, evaluation results or forecasts for a real period.

## Calculation

Let S be the same month last year, set to 100 gigawatt-hours. With growth g entered as a percentage, G = S × (1 + g/100). The starting forecast is B = (S + G)/2.

Let k count the smaller absolute annual changes among the previous 24 months. Assume no ties. The rank score is Z = 1 − 2k/24. The second forecast is B + Z × (G − S)/8. The example assumes equal past losses, a neutral electricity rank and zero common correction. It illustrates the adjustment without estimating those quantities. The input ranges keep both estimates positive.

For each estimate take the absolute difference from invented June use. Report the absolute gap between the two misses and name the direction. Round for display only. The bars share a zero baseline and a maximum of 120. Equal misses can occur even with different forecasts.

## Useful checks

- When g is zero or k is 12, the forecasts coincide.
- Switching the growth sign reverses the adjustment.
- Changing June use affects scoring only.
- A report delayed by two months makes January the latest input for a March issue targeting June.

## Offline build

From this folder run `python site/build.py` and then `python site/check.py` with Python 3. The builder uses the local template, Public Sans from Project 1 and the shared topographic texture from Taste Skill. The font and texture licences are embedded in the generated file. JavaScript is required for interaction.

[Study overview](README.md)

I built this project with help from AI coding tools. Every number here comes from the project code or its cited data sources.
