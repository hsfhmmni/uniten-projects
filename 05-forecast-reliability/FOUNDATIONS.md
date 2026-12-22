# Phase 01 • Research brief

[Stage A is closed](WORKPLAN.md). The original research brief below records the question before registration. The [final review](review/CLOSEOUT.md) narrows the gap to a specific test under reporting delays and revisions.

## Problem statement for supervisor review

Someone forecasting how much electricity Malaysia will use three months from now has a choice. They can carry forward the same month last year, or adjust it for the most recently reported annual growth in electricity use. On the public series these methods each won 30 of 60 months. The relative size of their errors changed substantially over time. A few large misses can outweigh many small wins.

Manufacturing figures could help identify when the growth adjustment becomes unreliable. Large changes in manufacturing were associated with worse relative performance of the adjustment in the historical sample. Recent electricity growth, a pandemic rebound, reporting delays and conflicting official figures offer competing explanations. It remains uncertain whether manufacturing adds information beyond what is already known from electricity data.

## Decision and scope

The intended reader is an analyst using public data for national monthly energy planning. The target is electricity consumed locally in Malaysia. The units measure energy over a month. They cannot indicate the hour of peak demand, a particular factory's needs, actual system costs or how well a utility forecasts. There is no evidence here of a failure by Tenaga Nasional Berhad.

**Working question.** When forecasting national consumption three months ahead, can manufacturing information available at the time help judge whether adjusting for recent growth reduces the size of the error, beyond electricity history and earlier errors?

## Objectives and evidence needed

1. Establish whether the historical change in performance survives a change of publication, period and assumed delay. Phase 03 shows only partial stability.
2. Distinguish changes in the size of manufacturing growth from its direction. A contraction and rebound can both be unusually large. The earlier signal was identified after examining results.
3. Assess the potential additional contribution of manufacturing relative to electricity-only information. In the prior audit, accounting for electricity growth magnitude reduced the earlier-period correlation to −0.060. Manufacturing could be redundant.
4. Identify what would make a future test persuasive. A simple average and an alternative using only past electricity errors can distinguish the benefit of combining forecasts from the benefit of economic information. No weights or experimental rules have been chosen.

## How this follows the earlier projects

[Project 1](../01-energy-dashboard/README.md) supplies the checked series. [Project 2](../02-electricity-forecast/README.md) supplies manufacturing inputs and experience with baseline forecasts. [Project 3](../03-ringgit-forecast/README.md) motivates checking stability as well as averages. [Project 4](../04-energy-economy/FORECASTS.md) found that adding manufacturing reduced one random forest's three-month error by 9.71%. The [later comparison](../04-energy-economy/extension/RESULTS.md) still favoured a simple growth rule at that horizon. The improvement within a model and the question of which method to trust are different comparisons.

## Decision for the supervisor

The Dean asked for a measurable economic problem with a possible solution. This brief is a proposal, with no supervisor approval assumed. The decisions for discussion are whether a study conditional on one named data version is worthwhile, what size of forecasting improvement would matter, and whether the department can help clarify historical figures. [Phase 04](PREREGISTRATION.md) records the working choices for review. No minimum worthwhile gain has been supplied. Later changes must be logged before they are used.
