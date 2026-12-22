# Phase 02 • What has already been studied?

[Final open-access synthesis and screening flow](review/CLOSEOUT.md) · [Decision ledger](review/public_ledger.tsv). The counts below describe the initial searches only.

## Finding

Forecast choice can depend on economic conditions. That principle is established. The narrower question is whether the size of the latest published manufacturing change helps assess the relative error of two simple Malaysian electricity forecasts, beyond what electricity history already tells us. We found no direct match in the sources reviewed. The claim is bounded by the search below.

## Search and selection

The [Crossref query script](https://github.com/hsfhmmni/uniten-projects/blob/4bfee3a5417940504e095fc45c3b2d09b3682018/readiness/search.py) and [21 December 2026 search log](https://github.com/hsfhmmni/uniten-projects/actions/runs/50719295740) preserve four ranked searches with 100 records apiece. The themes were Malaysian manufacturing and monthly demand, adaptive forecasting in Malaysia, economic predictors of combined demand forecasts, and seasonal benchmarks in Malaysia. The search returned 348 distinct digital object identifiers (DOIs). Title filters flagged eight local and 32 related records. Different versions can have different identifiers. The 308 records outside the filters did not receive manual review.

[Screening register](screening.tsv) records one reason per flagged identifier. Nine were examined further for direct or adjacent comparisons, thirteen retained as background and eighteen excluded at title screening. "Targeted" means a retrieved abstract, paper section or full article, with access varying by source. The other dispositions are based on title only. No quantitative pooling was appropriate across different targets and horizons.

Supplementary searches included Malaysian journal and university sites, official publications, reference articles and publisher pages. Search combinations included "Malaysia electricity consumption monthly manufacturing industrial production forecast combination", "model selection relative forecast errors", "adaptive load forecasting concept drift", "conditional predictive ability", "publication delays" and "seasonal naive". Supplementary sources are outside the Crossref counts. A relevant paper need not mention Malaysia or the inputs in its title. This is a focused, single-reviewer narrative synthesis. Institutional Scopus and Web of Science searches and duplicate independent screening remain unverified. Do not claim a world first.

## Closest work and what it changes

| Evidence | Research decision |
|---|---|
| [Malaysian sector consumption forecasts](https://periodical.uthm.edu.my/index.php/ekst/article/view/22275) compare Holt–Winters, seasonal time-series models and Prophet on 78 observations per sector, January 2018–June 2024. | Closest public-data overlap. Comparing forecasting algorithms on Malaysian monthly figures is already covered. Check what each study means by total. |
| [Malaysian grey models](https://doi.org/10.3389/fams.2026.1869492) train through 2020 and evaluate 2021. | A different period and model family. All 48 overlapping published observations differ from our local series. [Earlier audit](https://github.com/hsfhmmni/uniten-projects/blob/4bfee3a5417940504e095fc45c3b2d09b3682018/readiness/REPORT.md). |
| [Box–Jenkins](https://journals.utm.my/jurnalteknologi/article/view/21867) and [seasonality with volatility](https://matematika.utm.my/index.php/matematika/article/view/1512) study Malaysian weekly maximum load. | Peak power in megawatts and monthly energy in gigawatt-hours answer different planning questions. Their accuracy scores cannot be imported here. |
| [Malaysian transfer learning under concept drift](https://www.sciencedirect.com/science/article/pii/S2352484724006176) adapts to changes in the data relationship. [French lockdown research](https://ieeexplore.ieee.org/abstract/document/9382417) adapts short-term load forecasts. | Adaptation is established. A single disruption does not demonstrate portability to a new one. |
| [Electricity and Malaysian manufacturing](https://doi.org/10.3389/fenrg.2015.00018) and [economic growth and electricity in Malaysia](https://www.sciencedirect.com/science/article/pii/S030142150900740X) examine economic links. | Same-period association and reverse predictive direction do not establish that a delayed manufacturing figure anticipates a forecast error. |
| [South African manufacturing](https://sbia.org.br/wp-content/uploads/2016/03/bricsccicbic2013_submission_269.pdf) and [monthly industrial consumption](https://doi.org/10.2478/amns-2024-3142) examine electricity used by manufacturers. [Rajshahi](https://doi.org/10.38032/jea.2023.03.002) examines city demand and environmental inputs. | Distinguish manufacturing as the predictor of reliability from factory consumption as the outcome. |
| [Online combination](https://doi.org/10.1016/j.epsr.2017.03.016) addresses unusual demand. [Monthly adaptive combination in China](https://doi.org/10.3390/su11051272) adjusts forecast weights. | Neither dynamic weighting nor the monthly horizon alone is a novelty claim. |
| [Conditional predictive ability](https://economia.uc3m.es/jgonzalo/teaching/PhdTimeSeries/GiacominiWhite.pdf) studies when relative errors are predictable. [Feature-based forecast averaging](https://www.monash.edu/business/ebs/research/publications/ebs/wp19-2018.pdf) uses features to weight predictions across a reference set. | The first gives the closest conceptual framework. One short national series limits what can safely be learned from the second. |
| [Forecast combinations review](https://www.sciencedirect.com/science/article/pii/S0169207022001480) and [hourly demand in Poland](https://www.mdpi.com/1996-1073/19/24/6048) address the challenge of beating simple averages. | A gain over one weak method does not establish incremental value. Compare equal weighting and electricity-only adaptation. |
| [Forecast evaluation pitfalls](https://link.springer.com/article/10.1007/s10618-022-00894-5) and [rolling forecast origins](https://otexts.com/fpp3/tscv.html) address information timing. | Use publication dates for inputs and past errors. Later revisions and overlapping annual changes create dependence. |
| [Energy Commission industry outlook](https://www.st.gov.my/sites/default/files/2026-03/Peninsular_Malaysia_Electricity_Supply_Industry_Outlook_2019_compressed.pdf#page=36) documents hybrid forecasting and economic drivers. | Planning relevance is plausible. Public national monthly data cannot diagnose the performance of a utility's internal forecast. |

## Research gap for discussion

We found no study in the reviewed set demonstrating whether manufacturing growth known at the forecast date helps choose between seasonal and growth-adjusted forecasts for Malaysian local electricity use three months ahead, once delayed electricity history and previous forecast errors are available. Testing this would be an empirical contribution. A finding of no added value would also answer the question.

Source definitions are a competing explanation. If the value of an indicator depends on which official series was used, report that dependence before interpreting the pattern as economic. See [Phase 03](DATA_FEASIBILITY.md).

## Follow-up

[Additional OpenAlex screening and scope limits](SUPPLEMENT.md) are recorded separately from the original Crossref counts.
