# What has already been done?

[Final review and screening decisions](CLOSEOUT.md). These initial search results overlap the final pool.

[Earlier review](../LITERATURE.md) · [Search code](search.py) · [Search log with titles](https://github.com/hsfhmmni/uniten-projects/actions/runs/50804877311/job/156787975104) · [Screening decisions](screening.tsv)

The extra OpenAlex search took the first 100 results for each of six queries. Deduplicating by work identifier left 552 records. Abstracts were available for 484. The other 68 relied on titles. These counts overlap previous searches and should never be added to them.

The code required electricity (E) and forecasting (F), plus either local terms (L), manufacturing terms (M), or weighting terms (W) alongside monthly timing (T) or release information (D). Of 43 candidates, 21 had a local flag, five also had monthly terms and none had both local and manufacturing flags. These are word matches. The screen can miss a study that calls manufacturing a macroeconomic variable. Ten candidates warranted closer inspection, 21 supplied background and 12 were excluded. Decisions used titles and available abstracts or publisher material. Full texts were not uniformly accessible.

## Ten close comparisons

| Evidence | What it changes about the claim |
|---|---|
| [Weighted forecasts in Malaysia and Thailand](https://ijece.iaescore.com/index.php/IJECE/article/view/40444) | A Malaysian weighted combination already exists. Avoid claiming the first one. |
| [Monthly economic and weather inputs](https://www.mdpi.com/2071-1050/10/9/3282) | Economic predictors already enter demand models. Our question concerns how much to trust a growth adjustment. |
| [Adaptive combinations in China](https://doi.org/10.3390/su11051272) | Adaptive monthly weighting has precedent outside Malaysia. |
| [University demand](https://www.sciencepubco.com/index.php/IJET/article/view/22124) | A campus has a different mix of users from national consumption. |
| [Seven-country study](https://www.mdpi.com/2227-7390/10/8/1329) | Monthly Malaysian benchmarking existed on 2007–16 data. |
| [Monthly grey models](https://doi.org/10.3389/fams.2026.1869492) | Malaysian monthly forecasts also cover an earlier 2011–21 sample. |
| [Peninsular Malaysia and Thailand](https://doi.org/10.17654/0972361726051) | Regional monthly hybrid models weaken any broad novelty claim about combining models. |
| [Sector optimisation and forecasting](https://periodical.uthm.edu.my/index.php/ekst/article/view/22134) | Official monthly series from 2018 overlap our study. Reusing public data is established practice. |
| [Peninsular short-term forecasts](https://compendiumpaperasia.com/index.php/cpa/article/view/1803) | Short-term load prediction addresses a different horizon. |
| [Weekly peaks](https://matematika.utm.my/index.php/matematika/article/view/1512) | Peak power and monthly energy have different targets. |

Also consider [overlapping 2018–24 data](https://periodical.uthm.edu.my/index.php/ekst/article/view/22275), [Malaysian adaptive forecasting](https://www.sciencedirect.com/science/article/pii/S2352484724006176), [conditional weighting](https://www.sciencedirect.com/science/article/pii/S016920702400027X) and [conditional predictive ability](https://economia.uc3m.es/jgonzalo/teaching/PhdTimeSeries/GiacominiWhite.pdf). Forecast encompassing asks whether another forecast contains useful information. This study can only judge the specified combination. A loss for M leaves other uses of manufacturing open.

## Defensible contribution

We found no confirmed direct replication in the material screened. The empirical question is whether Malaysian manufacturing movements improve a three-month national electricity forecast when both rules have access to the same observable past errors, the information available at each deadline is respected and the conclusion is checked against revisions. The [neutral comparison](MATH.md) distinguishes the manufacturing adjustment from reducing the influence of electricity. No new algorithm or causal effect is claimed.

A paper comparing this same decision under realistic release delays would narrow the contribution to replication or source sensitivity. A finding that gains disappear under earlier releases would itself document a limit on practical use.

## Remaining coverage checks

A [second AI title screen and database search worksheet](SECOND_SCREEN.md) is available. Authenticated Scopus and Web of Science searches and independent human screening remain open. Use the following expression inside TITLE-ABS-KEY(...) for Scopus or TS=(...) for Web of Science.

```text
(electric* OR "power demand" OR "load forecasting") AND forecast*
AND (Malaysia* OR Peninsular OR Sabah OR Sarawak)
AND (manufactur* OR "industrial production" OR macroeconomic* OR
"dynamic weights" OR "forecast combination" OR "model selection"
OR "relative accuracy" OR "forecast encompassing" OR ensemble*)
```

Repeat without geography and add ("real time" OR vintage* OR "release lag" OR "publication delay"). Search local repositories for “ramalan permintaan elektrik” and “indeks pengeluaran perindustrian”. Trace references and citing papers for the closest comparisons. Preserve search date, filters, exports and exact counts. Merge by normalised digital object identifier, then check title, authors and year manually. Have a second reader independently code target, horizon, comparator, release timing, revisions and reason for exclusion. Resolve disagreements against the paper and retain inaccessible records as uncertain.

## Public repository follow-up · 21 December 2026

A targeted search of Malaysian university repositories located [Hilmi and colleagues at Universiti Teknologi MARA](https://ir.uitm.edu.my/id/eprint/40645/). The abstract describes daily log sheets and regression with economic, population and climate predictors. It reinforces the precedent for economic inputs. The abstract does not establish the same monthly comparison of weighting rules under release delays. A Malay keyword search also returned official statistical publications, which are data sources. Neither search is included in the OpenAlex counts.
