# UNITEN projects

By Hasif Hammani Mohd Alizam

## ▶ [Open project 1: the electricity dashboard](https://hsfhmmni.github.io/uniten-projects/01-energy-dashboard/)

## ▶ [Open project 2: the electricity forecast](https://hsfhmmni.github.io/uniten-projects/02-electricity-forecast/)

## ▶ [Open project 3: the ringgit forecast](https://hsfhmmni.github.io/uniten-projects/03-ringgit-forecast/)

## ▶ [Open project 4: electricity and the economy](https://hsfhmmni.github.io/uniten-projects/04-energy-economy/)

## ▶ [Open project 5: electricity forecast reliability](https://hsfhmmni.github.io/uniten-projects/05-forecast-reliability/)

## ▶ [Open project 6: the fish purchasing budget](https://hsfhmmni.github.io/uniten-projects/06-fish-budget/)

They open in your browser, on a phone or a computer. Nothing to download.

## Six projects on energy, economics, forecasting and purchasing

**The forecasting question for Projects 2 and 3** is whether machine learning (ML) can beat simple methods in a fair test.
ML programs learn patterns from past examples. Simple methods are ones anyone could do by hand.

| # | Part | Role | Short answer |
|---|---|---|---|
| 1 | [Malaysia's electricity, 2018-2024](https://hsfhmmni.github.io/uniten-projects/01-energy-dashboard/) | The data foundation | Official sources disagree in places, so every figure is checked and traced |
| 2 | [Can ML forecast Malaysia's electricity use?](https://hsfhmmni.github.io/uniten-projects/02-electricity-forecast/) | Case study 1 | Not better than a one-line formula |
| 3 | [Can ML predict the ringgit?](https://hsfhmmni.github.io/uniten-projects/03-ringgit-forecast/) | Case study 2 | No |
| 4 | [How does electricity use move with Malaysia’s economy?](04-energy-economy/README.md) | Economic relationships and forecasts | Manufacturing improved a three-month forecast, but a simple growth rule still had lower error |
| 5 | [When does manufacturing help?](05-forecast-reliability/README.md) | Forecast reliability | The 2025 gain narrowed in later months and reversed in provisional 2026 |
| 6 | [Will the fish budget last?](06-fish-budget/README.md) | Purchasing budgets | An early bill can exceed available cash even when the quarter balances |

**Projects 2 and 3 share** simple methods to beat, training only on the past, a test that catches
any peek at the future, a rule for winning that was fixed first, and random numbers as a check on
whether the economic data really helps.

**Judging on several criteria.** The [framework](framework) folder holds tools that any project here can use.

- [fuzzy_ranking.py](framework/fuzzy_ranking.py) ranks methods on accuracy, stability and explanations
  together, using the method of [Shayea et al. (2024)](https://doi.org/10.1007/s44196-024-00543-3). Its tests
  reproduce that paper's published scores.
- [significance.py](framework/significance.py) checks whether a difference is more than luck.
- [page](framework/page) holds the topographic background texture used across the six projects. It is drawn in
  code by [Taste Skill](https://github.com/leonxlnx/taste-skill), under the MIT License, which is kept with it.

Both case studies use the ranking. Case study 1 also uses the luck test. In both, a simple method came first. The order of the
ML models was steady for electricity but not for the ringgit, where it changed when one group of inputs was removed. The
ranking's opinions are rule-based and were defined by the author. They are not expert opinions.

These are student projects, not official UNITEN publications.

## 1. The data foundation: Malaysia's electricity, 2018-2024

An interactive dashboard of Malaysia's electricity demand, supply and regional
capacity. It has 11 charts, five findings and 21 references, and it works
without internet. Projects 2 and 4 read their electricity data from here.

[![Top of the dashboard, showing the title panel and the headline numbers. Opens the live dashboard.](01-energy-dashboard/assets/preview-2026-12-18.png)](https://hsfhmmni.github.io/uniten-projects/01-energy-dashboard/)

**To use it without internet:** go to
[dashboard.html](01-energy-dashboard/output/dashboard.html), press the download
button (Download raw file), then double-click the file.

Read the [short version](01-energy-dashboard/README.md), the
[data card](01-energy-dashboard/DATA_CARD.md) with every source, licence and known problem, the
[step-by-step explanation for beginners](01-energy-dashboard/EXPLAINED.md), or
[every detail](01-energy-dashboard/DETAILS.md).

## 2. Case study 1: can machine learning forecast Malaysia's electricity use?

Three machine learning models against simple methods, tested on 2022, 2023 and
2024. The models get past use, five economic indicators, temperature, working
days and Ramadan.

**Short answer:** no. The same month last year, adjusted for the latest yearly
growth, beat every model one month ahead, and also came first when the methods
were ranked on accuracy and stability together.

[![Top of the page, showing the title panel and the answer. Opens the live page.](02-electricity-forecast/assets/preview-2026-12-18.png)](https://hsfhmmni.github.io/uniten-projects/02-electricity-forecast/)

**To use it without internet:** download
[forecast.html](02-electricity-forecast/output/forecast.html), then double-click it.

Read the [short results](02-electricity-forecast/README.md), the
[step-by-step explanation for beginners](02-electricity-forecast/EXPLAINED.md), or
[every table and limitation](02-electricity-forecast/DETAILS.md).

## 3. Case study 2: can machine learning predict the ringgit?

Three machine learning models against four simple methods. Each one answers the
same question for every trading day from 2019 to 2024. Will one US dollar cost
more ringgit in 5 trading days? The data comes from Bank Negara Malaysia (BNM).

**Short answer:** no. The best model scored 51.4%, where a coin flip scores 50%,
and a simple rule scored 53.1%. The simple rule also came first when the methods
were ranked on skill and stability together. BNM's market indicators did not
clearly beat random numbers.

**Robustness:** random data errors changed the models' explanations more than their accuracy, while a white-box stress test did the opposite.

[![Top of the page, showing the title panel and the answer. Opens the live page.](03-ringgit-forecast/assets/preview-2026-12-18.png)](https://hsfhmmni.github.io/uniten-projects/03-ringgit-forecast/)

**To use it without internet:** download
[forecast.html](03-ringgit-forecast/output/forecast.html), then double-click it.

Read the [short results](03-ringgit-forecast/README.md), the
[step-by-step explanation for beginners](03-ringgit-forecast/EXPLAINED.md), or
[every table and limitation](03-ringgit-forecast/DETAILS.md).

## 4. Electricity and Malaysia’s economy

Manufacturing growth tracked commercial electricity growth much more closely than domestic growth during 2019–2024. When we removed year-on-year comparisons involving 2020 or 2021, the gap between the two correlations fell from **1.243 to 0.049**.

Adding manufacturing reduced three-month random forest error by **9.71%** against the same model without manufacturing. A simple growth rule still had lower error in a follow-up comparison. Project 4 uses the shared statistical tests and reports individual errors without a composite ranking.

[![Top of the page, showing the title panel and the headline numbers. Opens the live page.](04-energy-economy/assets/preview-2026-12-19.png)](https://hsfhmmni.github.io/uniten-projects/04-energy-economy/)

[Explore the dashboard](https://hsfhmmni.github.io/uniten-projects/04-energy-economy/) · [Compare six economies](https://hsfhmmni.github.io/uniten-projects/04-energy-economy/output/asean.html) · [One-page summary](04-energy-economy/EXECUTIVE_SUMMARY.md) · [Beginner guide](04-energy-economy/EXPLAINED.md) · [Audit](04-energy-economy/FINAL_AUDIT.md)

**To use it without internet:** download
[dashboard.html](04-energy-economy/output/dashboard.html), then double-click it.

## 5. Reliability of Malaysia’s electricity forecasts

Project 5 follows up the economic relationship in Project 4. It compares six fixed rules at a three-month horizon and checks how reporting delays and historical revisions affect the result.

[![Study 1 dashboard with the electricity forecasting summary](05-forecast-reliability/assets/study1-dashboard.png)](https://hsfhmmni.github.io/uniten-projects/05-forecast-reliability/)

[Explore the dashboard](https://hsfhmmni.github.io/uniten-projects/05-forecast-reliability/) · [Offline dashboard](05-forecast-reliability/output/dashboard.html) · [Beginner guide](05-forecast-reliability/EXPLAINED.md) · [Final audit](05-forecast-reliability/FINAL_AUDIT.md)

[![Study 2 interactive method with invented examples](05-forecast-reliability/assets/study2-method.png)](https://hsfhmmni.github.io/uniten-projects/05-forecast-reliability/study2/)

[Study 2: Try the forecast method with invented inputs](05-forecast-reliability/study2/README.md). This example contains no Study 2 results.

## 6. Will the fish budget last?

Try a keropok lekor maker’s three-month purchasing budget with invented prices. Change the order of the bills to see how much cash the buyer needs up front.

[![Project 6 fish purchasing example](06-fish-budget/assets/preview.png)](https://hsfhmmni.github.io/uniten-projects/06-fish-budget/)

[Interactive example](https://hsfhmmni.github.io/uniten-projects/06-fish-budget/) · [Project overview](06-fish-budget/README.md) · [Calculations](06-fish-budget/DETAILS.md)

## Data credits

Sources include the Department of Statistics Malaysia (DOSM), the Energy
Commission (Suruhanjaya Tenaga), Tenaga Nasional Berhad (TNB) and Bank Negara
Malaysia (BNM). Project 4 also uses the International Monetary Fund, World Bank, International Energy Agency and Open-Meteo. See the [data card and credits](04-energy-economy/DATA_CARD.md) for coverage, transformations and terms.

Assisted by AI coding agents. Every number in these projects comes from the code in each folder or from a listed source, and the project reports document the checks on results and data leakage.
