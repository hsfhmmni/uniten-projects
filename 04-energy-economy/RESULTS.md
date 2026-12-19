# Malaysia’s economy and energy use | Phase 06

**Manufacturing growth tracked commercial electricity growth over 2019–2024. The positive association disappeared when comparisons touching 2020 or 2021 were excluded.** This distinction matters for anyone considering manufacturing as a demand indicator. The forecasting question remains open.

[Registered rules](settings.json) · [Input sources, units and credits](PREPARATION.md) · [Analysis code](src/analyse.py) · [Verified run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464794663) · [Full precision CSV archive](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464794663/artifacts/17300870216)

## 06A–C · Manufacturing and electricity

### The two customer groups moved in opposite directions

From 2019 to 2024, manufacturing growth was positively correlated with commercial electricity growth (+0.766) and negatively correlated with domestic growth (−0.476). The registered difference D was +1.243. A difference between two correlations can range from −2 to +2. It is neither a percentage nor a single correlation.

The 95% interval for D was +1.000 to +1.437 using 12-month blocks. Six-month blocks gave +0.874 to +1.445 and 18-month blocks gave +0.999 to +1.456. All 10,000 draws per length were valid. This supports the registered direction in the full sample. With only six 12-month blocks of data, the interval is approximate.

Monthly growth averaged 4.37% for manufacturing, 2.92% for commercial electricity and 5.92% for domestic electricity. Their standard deviations were 10.76, 9.32 and 6.65 percentage points. Manufacturing growth was strongly right-skewed (2.14). April 2020 and April 2021 illustrate the extremes, −37.17% and +67.98%. Commercial use changed −27.80% and +33.10% in those months. The rebound used the depressed April 2020 as its base.

## 06D · Pandemic comparisons

### The gap nearly disappears when pandemic comparisons are removed

Across 2020, mean monthly year-on-year commercial growth was −6.66% while domestic growth was +8.91%. Manufacturing averaged −2.74%. These are means of monthly growth rates, not changes in annual totals.

Removing comparisons with either endpoint in 2020 or 2021 also removes 2022. In the 36 remaining months (2019, 2023 and 2024), both correlations were negative, −0.145 commercial and −0.195 domestic. D fell by 1.194 to +0.049. The order survived but the positive commercial association did not. This smaller, discontinuous sample cannot identify a lockdown effect.

## 06E–F · Stability and adjustments

### Every rolling window still included pandemic-related comparisons

All 37 overlapping 36-month windows had positive D. It ranged from +0.976 for September 2021–August 2024 to +1.435 for May 2019–April 2022. Even the last window includes 2022, when growth was measured against 2021. The windows are not 37 independent confirmations.

Omitting 2023 to check the possible recording change gave D = +1.320. Dropping one calendar year at a time gave +1.124 to +1.320. No registered check reversed the sign of D. The rank-based difference was smaller at +0.926. Adjusting for temperature, working days and Ramadan exposure gave +1.230. These checks do not remove the sensitivity to joint pandemic exclusions.

## 06G · Malaysia over 45 years

### The answer on energy intensity depends on the starting year

Final energy use rose from 6,385 to 67,860 thousand tonnes of oil equivalent (ktoe). That is +962.80%, compared with +912.50% for real gross domestic product (GDP). Energy per million ringgit of 2015 output rose 4.97% between 1980 and 2024, from 39.17 to 41.12 tonnes of oil equivalent. From 1997 to 2024 it fell 15.03%, even as energy use rose 159.33% and GDP rose 205.22%. Both published series agree at all three endpoints.

Of 44 annual changes, GDP fell four times. In the other 40, energy fell only in 2015. It rose more slowly than GDP in 19 years using commodity totals and 20 using sector totals. The remaining 20 and 19 years respectively had no decoupling. Only 1990 changed classification. Excluding changes touching disputed years leaves 32 transitions. Both series then show one absolute, 14 relative, 13 with no decoupling and four with falling GDP.

A one-percentage-point increase in annual real GDP log growth was associated with 0.685 percentage points more electricity log growth. The fit accounted for 40.7% of variation. The later-minus-earlier slope difference was +0.130 overall but −0.357 excluding 2020–2022. The later slope then fell to 0.175 with only 2.8% of variation explained. There is no stable evidence here of a stronger relationship in the later period.

## 06H · National decomposition

### Rising output per person made the largest positive contribution

The increase of 61,475 ktoe is accounted for by +24,909 from population, +44,333 from output per person and −7,767 from energy intensity using the commodity series. The sector series gives +24,673, +43,765 and −6,963 respectively. Every annual and cumulative reconciliation passed. The largest absolute residual was below 0.000000001 ktoe.

How can the intensity contribution be negative when endpoint intensity rose? The registered decomposition adds annual changes weighted by the amount of energy used each year. Reductions when consumption was higher carry more weight. The endpoint comparison uses only the starting and ending ratios. Neither calculation identifies technology savings or industry-level efficiency.

## 06I · Six Southeast Asian economies

### Malaysia’s primary energy intensity fell less than the peer median

From 1990 to 2023 Malaysia’s primary energy intensity fell 5.38%, compared with a 26.88% median decline across the other five countries. The difference was +21.50 percentage points. Electricity intensity rose 66.03%, close to the peer median of +65.75%, a gap of +0.28 percentage points.

These World Bank ratios use output at purchasing power parity. The national analysis uses final energy and real GDP in ringgit over a different period. Keep those measures separate. Each regional slope uses 33 annual growth observations for total electricity and real GDP at constant US dollars.

## Interpretation and replication

Commercial includes industry and mining. Domestic includes public lighting. Earlier exploratory correlations were known when the protocol was registered. The main comparison uses paired moving blocks without wrapping and retains the same months for all three growth series. Historical series include non-energy uses. The 2012 fishery reporting change and the 2024 commodity discrepancy remain flagged. Source files and all 14 prepared tables matched their registered fingerprints in the successful run. The first attempt stopped before analysis when the regenerated annual changes file differed. The reason was not established. No research rules changed.

The primary measure subtracts the domestic Pearson correlation from the commercial correlation using identical months. For uncertainty, sample overlapping contiguous runs of the three growth series together with replacement, truncate to 72 months and take the 2.5th and 97.5th percentiles. The alternative block lengths are checks. Rank, adjusted and omission comparisons are descriptive. Manufacturing uses section C of the Industrial Production Index. All growth comparisons are associations. None identifies an effect of policy or manufacturing on demand.

From the repository root with the [prepared input directory](PREPARATION.md), run `python 04-energy-economy/src/analyse.py build results`. The output directory must be new. A hash mismatch stops the analysis. The [initial attempt](https://github.com/hsfhmmni/uniten-projects/actions/runs/50464630227) produced no estimates. The successful runner matched all hashes on its first build without the alternative processor settings. No post-registration statistical changes. Tables below are rounded for reading. The source code and archive preserve unrounded estimates. The hosted ZIP expires on 19 March 2027.

## Detailed tables

<details>
<summary>06A · Monthly levels</summary>

Electricity in million kilowatt-hours. M is manufacturing production, 2015 = 100. Temperature in °C.

| series | count | mean | std | min | 25% | 50% | 75% | max | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| local | 84 | 12934.214146 | 1050.927668 | 10349.141635 | 12240.87471 | 12740.270761 | 13645.860522 | 15316.161071 | 0.390884 |
| local_commercial | 84 | 9813.027577 | 834.336203 | 7209.28272 | 9393.965055 | 9823.269687 | 10234.695881 | 11471.285602 | -0.434548 |
| local_domestic | 84 | 3121.186569 | 367.785297 | 2455.81945 | 2832.127458 | 3070.80506 | 3379.87374 | 3947.557468 | 0.306887 |
| M | 84 | 129.249476 | 13.896247 | 73.121 | 120.35025 | 127.4195 | 141.85 | 153.006 | -0.776578 |
| temperature | 84 | 27.77882 | 0.514855 | 26.585269 | 27.400601 | 27.81606 | 28.138211 | 28.909852 | -0.031534 |
| working_days | 84 | 20.785714 | 1.465025 | 17 | 20 | 21 | 22 | 23 | -0.559929 |
| ramadan_share | 84 | 0.080786 | 0.210917 | 0 | 0 | 0 | 0 | 0.933333 | 2.682479 |

</details>

<details>
<summary>06A · Monthly changes</summary>

Year-on-year growth in percent. Calendar and temperature controls are differences in original units.

| series | count | mean | std | min | 25% | 50% | 75% | max | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M | 72 | 4.370625 | 10.757882 | -37.166157 | 2.125783 | 4.049122 | 5.349028 | 67.981838 | 2.139251 |
| local_commercial | 72 | 2.921038 | 9.315783 | -27.797227 | -0.526755 | 2.886551 | 6.916824 | 33.102459 | -0.045301 |
| local_domestic | 72 | 5.91728 | 6.648394 | -13.049887 | 2.546751 | 6.074746 | 8.267182 | 39.410793 | 1.563352 |
| local | 72 | 3.434215 | 6.364298 | -20.045609 | 0.310479 | 3.750059 | 6.997359 | 22.890744 | -0.27217 |
| temperature | 72 | 0.097601 | 0.535936 | -1.451211 | -0.211067 | 0.08821 | 0.43494 | 1.304704 | 0.000024 |
| working_days | 72 | 0.041667 | 1.388458 | -4 | -1 | 0 | 1 | 3 | 0.21587 |
| ramadan_share | 72 | -0.000075 | 0.132243 | -0.4 | 0 | 0 | 0 | 0.366667 | 0.042186 |

</details>

<details>
<summary>06A · Annual levels</summary>

Y is real GDP in millions of 2015 ringgit. P is population. E, S and X are measured in thousand tonnes of oil equivalent (ktoe).

| series | count | mean | std | min | 25% | 50% | 75% | max | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Y | 45 | 723228.144057 | 449220.102899 | 162992.753887 | 319094.864381 | 613097.263759 | 1056461.393988 | 1650305.405 | 0.500359 |
| P | 45 | 24277468.888889 | 6377583.260631 | 13879300 | 18547200 | 24542500 | 30213700 | 34052100 | -0.078868 |
| E | 45 | 33559.333333 | 19904.412337 | 6385 | 14537 | 33288 | 51583 | 67860 | 0.197959 |
| S | 45 | 33357 | 20046.272032 | 6385 | 13541 | 33290 | 51584 | 67860 | 0.203443 |
| X | 45 | 6591.266667 | 4787.819538 | 747 | 1925 | 5922 | 10590 | 16271 | 0.408994 |

</details>

<details>
<summary>06A · Annual growth</summary>

100 × natural log of this year divided by last year.

| series | count | mean | std | min | 25% | 50% | 75% | max | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dY | 44 | 5.261386 | 3.711349 | -7.644286 | 4.668312 | 5.66715 | 7.728524 | 9.533473 | -1.711558 |
| dX | 44 | 7.002442 | 3.985999 | -4.090749 | 4.411919 | 6.624166 | 8.676417 | 17.959676 | 0.31839 |
| dE | 44 | 5.37158 | 5.19357 | -15.093448 | 2.522113 | 6.134067 | 8.96542 | 13.685979 | -1.397054 |
| dS | 44 | 5.37158 | 5.401602 | -15.094952 | 2.520103 | 5.707184 | 8.717714 | 17.204852 | -1.018842 |

</details>

<details>
<summary>06B / D / F · Monthly comparisons</summary>

D is the commercial coefficient minus the domestic coefficient. Changes are measured relative to the first row.

| check | n | commercial | domestic | D | change_from_primary |
| --- | --- | --- | --- | --- | --- |
| primary | 72 | 0.766245 | -0.476379 | 1.242624 | 0 |
| pandemic_free | 36 | -0.14544 | -0.194536 | 0.049096 | -1.193528 |
| omit_2023 | 60 | 0.829562 | -0.490247 | 1.319809 | 0.077184 |
| spearman | 72 | 0.440253 | -0.485433 | 0.925687 | -0.316938 |
| adjusted | 72 | 0.815272 | -0.41518 | 1.230452 | -0.012172 |
| drop_2019 | 60 | 0.76814 | -0.48753 | 1.25567 | 0.013046 |
| drop_2020 | 60 | 0.682509 | -0.441386 | 1.123895 | -0.118729 |
| drop_2021 | 60 | 0.770392 | -0.492132 | 1.262524 | 0.019899 |
| drop_2022 | 60 | 0.773124 | -0.458447 | 1.231571 | -0.011053 |
| drop_2023 | 60 | 0.829562 | -0.490247 | 1.319809 | 0.077184 |
| drop_2024 | 60 | 0.780173 | -0.504239 | 1.284412 | 0.041788 |

</details>

<details>
<summary>06C · Paired confidence intervals</summary>

95% percentile intervals for D. The first row is the registered primary estimate.

| months | valid | undefined | low | high |
| --- | --- | --- | --- | --- |
| 12 | 10000 | 0 | 1.000092 | 1.436615 |
| 6 | 10000 | 0 | 0.873647 | 1.44475 |
| 18 | 10000 | 0 | 0.998585 | 1.456341 |

</details>

<details>
<summary>06D · Monthly levels and changes</summary>

Growth starts after the first 12 months. M is the manufacturing index. Local excludes exports.

| date | local | M | local_commercial | local_domestic | local_growth | M_growth | local_commercial_growth | local_domestic_growth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018-01 | 11845.90025 | 115.72 | 9390.080801 | 2455.81945 | — | — | — | — |
| 2018-02 | 11091.957006 | 104.429 | 8561.415143 | 2530.541863 | — | — | — | — |
| 2018-03 | 12244.089947 | 114.009 | 9659.320215 | 2584.769732 | — | — | — | — |
| 2018-04 | 12018.584577 | 111.562 | 9340.784017 | 2677.80056 | — | — | — | — |
| 2018-05 | 12267.99839 | 115.14 | 9525.937602 | 2742.060788 | — | — | — | — |
| 2018-06 | 11718.327748 | 116.875 | 9090.549881 | 2627.777866 | — | — | — | — |
| 2018-07 | 12549.891139 | 118.999 | 9804.79035 | 2745.100789 | — | — | — | — |
| 2018-08 | 12523.89761 | 117.79 | 9839.948203 | 2683.949408 | — | — | — | — |
| 2018-09 | 11959.078381 | 119.123 | 9395.259806 | 2563.818575 | — | — | — | — |
| 2018-10 | 12524.42786 | 121.674 | 9939.990991 | 2584.436869 | — | — | — | — |
| 2018-11 | 12068.574754 | 118.075 | 9530.094916 | 2538.479838 | — | — | — | — |
| 2018-12 | 12375.386215 | 118.676 | 9695.1312 | 2680.255015 | — | — | — | — |
| 2019-01 | 12551.019665 | 120.55 | 9806.591171 | 2744.428494 | 5.952434 | 4.173868 | 4.435642 | 11.752047 |
| 2019-02 | 11566.876329 | 108.308 | 8762.477741 | 2804.398587 | 4.281655 | 3.714485 | 2.348474 | 10.822059 |
| 2019-03 | 12750.440433 | 118.705 | 10001.938714 | 2748.501719 | 4.135469 | 4.118973 | 3.547025 | 6.33449 |
| 2019-04 | 12943.806407 | 116.372 | 9984.772573 | 2959.033834 | 7.69826 | 4.311504 | 6.894374 | 10.502398 |
| 2019-05 | 12786.932298 | 119.926 | 9955.331262 | 2831.601036 | 4.22998 | 4.156679 | 4.507626 | 3.265436 |
| 2019-06 | 12157.910355 | 121.354 | 9325.607423 | 2832.302932 | 3.75124 | 3.832299 | 2.585735 | 7.783195 |
| 2019-07 | 12766.752171 | 123.776 | 9924.751647 | 2842.000525 | 1.727991 | 4.014319 | 1.223497 | 3.529915 |
| 2019-08 | 12730.101089 | 121.981 | 9885.678437 | 2844.422652 | 1.64648 | 3.558027 | 0.464741 | 5.978997 |
| 2019-09 | 12359.448877 | 122.083 | 9624.753384 | 2734.695492 | 3.347837 | 2.484827 | 2.442653 | 6.664938 |
| 2019-10 | 12544.542872 | 124.509 | 9867.04497 | 2677.497902 | 0.160606 | 2.329997 | -0.733864 | 3.600824 |
| 2019-11 | 12220.807381 | 121.262 | 9579.053582 | 2641.753799 | 1.261397 | 2.699132 | 0.513727 | 4.068339 |
| 2019-12 | 12375.776498 | 122.716 | 9650.754813 | 2725.021685 | 0.003154 | 3.404227 | -0.457718 | 1.670239 |
| 2020-01 | 12663.716738 | 123.15 | 9794.372473 | 2869.344265 | 0.897912 | 2.156781 | -0.124597 | 4.551613 |
| 2020-02 | 12249.906878 | 115.001 | 9381.811342 | 2868.095536 | 5.905056 | 6.179599 | 7.068019 | 2.271323 |
| 2020-03 | 11699.290989 | 113.805 | 8809.560865 | 2889.730125 | -8.244025 | -4.12788 | -11.921467 | 5.138378 |
| 2020-04 | 10349.141635 | 73.121 | 7209.28272 | 3139.858915 | -20.045609 | -37.166157 | -27.797227 | 6.11095 |
| 2020-05 | 11570.619049 | 92.795 | 7623.061581 | 3947.557468 | -9.512158 | -22.623118 | -23.427344 | 39.410793 |
| 2020-06 | 11751.316875 | 127.097 | 8733.469808 | 3017.847066 | -3.344271 | 4.732436 | -6.349588 | 6.550999 |
| 2020-07 | 12381.463346 | 127.397 | 9376.721616 | 3004.74173 | -3.017908 | 2.925446 | -5.521851 | 5.72629 |
| 2020-08 | 12543.160059 | 124.684 | 9553.317406 | 2989.842653 | -1.468496 | 2.215919 | -3.362046 | 5.112461 |
| 2020-09 | 12436.148407 | 127.298 | 9534.584706 | 2901.563701 | 0.620574 | 4.271684 | -0.936841 | 6.101894 |
| 2020-10 | 12758.63719 | 127.442 | 9784.699069 | 2973.938122 | 1.706673 | 2.355653 | -0.834555 | 11.071539 |
| 2020-11 | 12122.769498 | 123.727 | 9179.293058 | 2943.47644 | -0.802221 | 2.032789 | -4.173278 | 11.421301 |
| 2020-12 | 12231.228998 | 127.771 | 9410.638187 | 2820.590811 | -1.167987 | 4.119267 | -2.488061 | 3.507096 |
| 2021-01 | 12157.209477 | 127.512 | 9118.324106 | 3038.885371 | -3.999673 | 3.542022 | -6.902416 | 5.908706 |
| 2021-02 | 11595.539692 | 120.126 | 8500.055353 | 3095.484339 | -5.341814 | 4.456483 | -9.398569 | 7.928216 |
| 2021-03 | 12960.8104 | 128.285 | 9885.082042 | 3075.728358 | 10.782871 | 12.723518 | 12.208567 | 6.436526 |
| 2021-04 | 12718.137119 | 122.83 | 9595.732563 | 3122.404555 | 22.890744 | 67.981838 | 33.102459 | -0.555896 |
| 2021-05 | 12675.561425 | 120.425 | 9243.155745 | 3432.405679 | 9.549553 | 29.775311 | 21.252539 | -13.049887 |
| 2021-06 | 11100.331582 | 126.881 | 7802.305209 | 3298.026373 | -5.53968 | -0.169949 | -10.662023 | 9.284079 |
| 2021-07 | 11590.082115 | 119.112 | 8173.249013 | 3416.833102 | -6.391662 | -6.503293 | -12.834684 | 13.714702 |
| 2021-08 | 12011.964067 | 125.42 | 8739.395241 | 3272.568826 | -4.234945 | 0.590292 | -8.519786 | 9.456222 |
| 2021-09 | 12446.85335 | 132.329 | 9205.928583 | 3240.924768 | 0.086079 | 3.952144 | -3.446989 | 11.695799 |
| 2021-10 | 13086.443119 | 137.62 | 9907.90741 | 3178.535709 | 2.569286 | 7.986378 | 1.259194 | 6.879685 |
| 2021-11 | 12708.140604 | 137.72 | 9700.692957 | 3007.447648 | 4.828691 | 11.309577 | 5.680175 | 2.173322 |
| 2021-12 | 12956.134257 | 138.457 | 9922.392809 | 3033.741448 | 5.926676 | 8.3634 | 5.438044 | 7.55695 |
| 2022-01 | 12883.549638 | 136.142 | 9732.407496 | 3151.142142 | 5.974563 | 6.76799 | 6.734608 | 3.694011 |
| 2022-02 | 11801.220593 | 126.386 | 8738.568175 | 3062.652418 | 1.773793 | 5.211195 | 2.806015 | -1.060639 |
| 2022-03 | 13248.439351 | 137.172 | 9958.958767 | 3289.480584 | 2.21922 | 6.927544 | 0.747356 | 6.949646 |
| 2022-04 | 13065.712447 | 130.431 | 9749.817668 | 3315.894779 | 2.732911 | 6.188228 | 1.605767 | 6.196834 |
| 2022-05 | 13212.125177 | 128.772 | 9840.55193 | 3371.573247 | 4.233057 | 6.931285 | 6.463119 | -1.772297 |
| 2022-06 | 13175.440711 | 145.197 | 9896.172694 | 3279.268017 | 18.694118 | 14.435573 | 26.836524 | -0.568775 |
| 2022-07 | 13316.529849 | 136.878 | 10032.91783 | 3283.612019 | 14.895906 | 14.915374 | 22.753116 | -3.898964 |
| 2022-08 | 13404.533676 | 144.496 | 10199.038526 | 3205.495151 | 11.593188 | 15.209695 | 16.70188 | -2.049573 |
| 2022-09 | 13008.514106 | 146.11 | 9895.053304 | 3113.460802 | 4.512472 | 10.414195 | 7.485662 | -3.93295 |
| 2022-10 | 13133.611505 | 143.414 | 10035.723731 | 3097.887775 | 0.360437 | 4.210144 | 1.290044 | -2.537267 |
| 2022-11 | 12835.360263 | 144.382 | 9800.1378 | 3035.222462 | 1.001088 | 4.837351 | 1.025131 | 0.923534 |
| 2022-12 | 12954.392406 | 142.636 | 9915.115712 | 3039.276694 | -0.013444 | 3.018266 | -0.07334 | 0.182456 |
| 2023-01 | 13054.926241 | 137.94 | 10021.783251 | 3033.14299 | 1.330197 | 1.32068 | 2.973321 | -3.744647 |
| 2023-02 | 12636.451039 | 132.436 | 9570.569278 | 3065.881761 | 7.077492 | 4.786923 | 9.521023 | 0.105443 |
| 2023-03 | 13916.852063 | 142.774 | 10552.455988 | 3364.396075 | 5.045218 | 4.083924 | 5.95943 | 2.277426 |
| 2023-04 | 13555.530008 | 126.484 | 10039.103215 | 3516.426793 | 3.748878 | -3.026121 | 2.967087 | 6.047599 |
| 2023-05 | 14624.168641 | 135.359 | 10913.360992 | 3710.807649 | 10.687482 | 5.115242 | 10.90192 | 10.061606 |
| 2023-06 | 13979.217353 | 142.823 | 10465.052544 | 3514.164809 | 6.100567 | -1.63502 | 5.748483 | 7.163086 |
| 2023-07 | 14244.778304 | 136.619 | 10722.413361 | 3522.364943 | 6.970648 | -0.18922 | 6.872333 | 7.271045 |
| 2023-08 | 14156.68642 | 143.611 | 10714.831901 | 3441.854519 | 5.611182 | -0.612474 | 5.057275 | 7.373568 |
| 2023-09 | 14087.95106 | 146.664 | 10595.489482 | 3492.461578 | 8.297927 | 0.379166 | 7.07865 | 12.172974 |
| 2023-10 | 14466.939147 | 144.746 | 11062.163929 | 3404.775218 | 10.152026 | 0.92878 | 10.227864 | 9.906345 |
| 2023-11 | 14064.805495 | 144.304 | 10799.486454 | 3265.31904 | 9.57858 | -0.054023 | 10.197292 | 7.58088 |
| 2023-12 | 14189.484445 | 140.598 | 10850.390636 | 3339.093809 | 9.534156 | -1.428812 | 9.432819 | 9.864752 |
| 2024-01 | 14511.137759 | 143.064 | 10959.700084 | 3551.437675 | 11.154498 | 3.714659 | 9.358782 | 17.08771 |
| 2024-02 | 14017.123105 | 134.084 | 10341.667945 | 3675.45516 | 10.926106 | 1.244375 | 8.056978 | 19.882482 |
| 2024-03 | 15100.874313 | 144.632 | 11193.025537 | 3907.848776 | 8.507831 | 1.301357 | 6.070336 | 16.153054 |
| 2024-04 | 14647.821223 | 132.718 | 10787.414808 | 3860.406415 | 8.057901 | 4.928687 | 7.453969 | 9.782078 |
| 2024-05 | 15316.161071 | 141.588 | 11468.877546 | 3847.283525 | 4.731841 | 4.601837 | 5.090243 | 3.677794 |
| 2024-06 | 14512.145494 | 150.207 | 10875.718484 | 3636.42701 | 3.812289 | 5.170036 | 3.924165 | 3.479125 |
| 2024-07 | 15266.563327 | 147.191 | 11471.285602 | 3795.277725 | 7.17305 | 7.738309 | 6.984176 | 7.747998 |
| 2024-08 | 15057.986166 | 153.006 | 11436.779587 | 3621.206579 | 6.366601 | 6.541978 | 6.737835 | 5.210913 |
| 2024-09 | 14302.150243 | 151.303 | 10755.820886 | 3546.329357 | 1.520442 | 3.163012 | 1.513204 | 1.542401 |
| 2024-10 | 14715.31513 | 149.475 | 11066.681987 | 3648.633143 | 1.716852 | 3.267102 | 0.040842 | 7.162233 |
| 2024-11 | 13992.286127 | 150.995 | 10625.74725 | 3366.538877 | -0.515609 | 4.636739 | -1.608773 | 3.099845 |
| 2024-12 | 14310.069277 | 148.7 | 10882.939408 | 3427.129869 | 0.849818 | 5.762529 | 0.299978 | 2.636526 |

</details>

<details>
<summary>06D · Mean monthly growth by year</summary>

Arithmetic mean of monthly changes from the same month one year earlier, in percent.

| year | local | M | local_commercial | local_domestic |
| --- | --- | --- | --- | --- |
| 2019 | 3.183042 | 3.566528 | 2.314326 | 6.331073 |
| 2020 | -3.206038 | -2.743965 | -6.655736 | 8.914553 |
| 2021 | 2.593844 | 12.000643 | 2.264709 | 5.619035 |
| 2022 | 5.664776 | 8.25557 | 7.864657 | 0.177168 |
| 2023 | 7.011196 | 0.805754 | 7.244791 | 6.340006 |
| 2024 | 5.358468 | 4.339218 | 4.493478 | 8.121847 |

</details>

<details>
<summary>06E · Rolling comparisons</summary>

Each window covers 36 consecutive monthly growth observations.

| start | end | n | commercial | domestic | D |
| --- | --- | --- | --- | --- | --- |
| 2019-01 | 2021-12 | 36 | 0.902866 | -0.522299 | 1.425165 |
| 2019-02 | 2022-01 | 36 | 0.902697 | -0.526038 | 1.428735 |
| 2019-03 | 2022-02 | 36 | 0.903227 | -0.521289 | 1.424517 |
| 2019-04 | 2022-03 | 36 | 0.905501 | -0.520683 | 1.426184 |
| 2019-05 | 2022-04 | 36 | 0.912387 | -0.522883 | 1.43527 |
| 2019-06 | 2022-05 | 36 | 0.912762 | -0.520337 | 1.433099 |
| 2019-07 | 2022-06 | 36 | 0.877806 | -0.52793 | 1.405736 |
| 2019-08 | 2022-07 | 36 | 0.863924 | -0.53775 | 1.401674 |
| 2019-09 | 2022-08 | 36 | 0.862407 | -0.545458 | 1.407865 |
| 2019-10 | 2022-09 | 36 | 0.863959 | -0.544034 | 1.407993 |
| 2019-11 | 2022-10 | 36 | 0.863734 | -0.535815 | 1.399549 |
| 2019-12 | 2022-11 | 36 | 0.863966 | -0.533965 | 1.397931 |
| 2020-01 | 2022-12 | 36 | 0.863869 | -0.531183 | 1.395052 |
| 2020-02 | 2023-01 | 36 | 0.861433 | -0.513769 | 1.375202 |
| 2020-03 | 2023-02 | 36 | 0.857109 | -0.510813 | 1.367922 |
| 2020-04 | 2023-03 | 36 | 0.853251 | -0.511152 | 1.364402 |
| 2020-05 | 2023-04 | 36 | 0.813031 | -0.569298 | 1.382329 |
| 2020-06 | 2023-05 | 36 | 0.768552 | -0.451963 | 1.220514 |
| 2020-07 | 2023-06 | 36 | 0.761898 | -0.457585 | 1.219483 |
| 2020-08 | 2023-07 | 36 | 0.752904 | -0.461608 | 1.214512 |
| 2020-09 | 2023-08 | 36 | 0.745899 | -0.466656 | 1.212555 |
| 2020-10 | 2023-09 | 36 | 0.7379 | -0.472705 | 1.210605 |
| 2020-11 | 2023-10 | 36 | 0.722995 | -0.476035 | 1.19903 |
| 2020-12 | 2023-11 | 36 | 0.708189 | -0.47863 | 1.186819 |
| 2021-01 | 2023-12 | 36 | 0.696004 | -0.48925 | 1.185255 |
| 2021-02 | 2024-01 | 36 | 0.699034 | -0.472559 | 1.171593 |
| 2021-03 | 2024-02 | 36 | 0.713288 | -0.463932 | 1.17722 |
| 2021-04 | 2024-03 | 36 | 0.709822 | -0.470381 | 1.180203 |
| 2021-05 | 2024-04 | 36 | 0.635584 | -0.673779 | 1.309363 |
| 2021-06 | 2024-05 | 36 | 0.589045 | -0.561452 | 1.150497 |
| 2021-07 | 2024-06 | 36 | 0.578122 | -0.556199 | 1.134321 |
| 2021-08 | 2024-07 | 36 | 0.492978 | -0.510112 | 1.00309 |
| 2021-09 | 2024-08 | 36 | 0.475413 | -0.500767 | 0.97618 |
| 2021-10 | 2024-09 | 36 | 0.490584 | -0.493374 | 0.983958 |
| 2021-11 | 2024-10 | 36 | 0.521532 | -0.505777 | 1.02731 |
| 2021-12 | 2024-11 | 36 | 0.530893 | -0.502469 | 1.033362 |
| 2022-01 | 2024-12 | 36 | 0.524043 | -0.522203 | 1.046246 |

</details>

<details>
<summary>06E · Direction checks</summary>

The range and counts cover the rolling windows. The reversal flag includes other registered checks.

| minimum | maximum | positive | negative | zero | reversed |
| --- | --- | --- | --- | --- | --- |
| 0.97618 | 1.43527 | 37 | 0 | 0 | false |

</details>

<details>
<summary>06G · National annual series</summary>

E is final energy by commodity, S by sector, X electricity. Ratios in ktoe per million 2015 ringgit. Flags identify source issues.

| year | Y | X | P | E | S | S_minus_E | disputed | fishery_change | rounding | GDP_pct | omit_transition | E_intensity | E_pct | E_intensity_pct | E_class | S_intensity | S_pct | S_intensity_pct | S_class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1980 | 162992.753887 | 747 | 13879300 | 6385 | 6385 | 0 | false | false | false | — | — | 0.039174 | — | — | — | 0.039174 | — | — | — |
| 1981 | 174307.880699 | 800 | 14256900 | 6979 | 6979 | 0 | false | false | false | 6.942104 | false | 0.040038 | 9.303054 | 2.20769 | none | 0.040038 | 9.303054 | 2.20769 | none |
| 1982 | 184667.263789 | 866 | 14651100 | 7233 | 7233 | 0 | false | false | false | 5.943152 | false | 0.039168 | 3.63949 | -2.174433 | relative | 0.039168 | 3.63949 | -2.174433 | relative |
| 1983 | 196213.087361 | 935 | 15048200 | 7850 | 7850 | 0 | false | false | false | 6.252231 | false | 0.040008 | 8.530347 | 2.144064 | none | 0.040008 | 8.530347 | 2.144064 | none |
| 1984 | 211442.73539 | 1019 | 15450400 | 8045 | 8045 | 0 | false | false | false | 7.76179 | false | 0.038048 | 2.484076 | -4.897574 | relative | 0.038048 | 2.484076 | -4.897574 | relative |
| 1985 | 209274.918214 | 1079 | 15882700 | 8612 | 8612 | 0 | false | false | false | -1.02525 | false | 0.041152 | 7.047856 | 8.156733 | falling GDP | 0.041152 | 7.047856 | 8.156733 | falling GDP |
| 1986 | 211871.17223 | 1164 | 16329400 | 9368 | 9368 | 0 | false | false | false | 1.240595 | false | 0.044216 | 8.778449 | 7.445485 | none | 0.044216 | 8.778449 | 7.445485 | none |
| 1987 | 222871.379655 | 1253 | 16773500 | 9983 | 9983 | 0 | false | false | false | 5.191932 | false | 0.044793 | 6.564902 | 1.305204 | none | 0.044793 | 6.564902 | 1.305204 | none |
| 1988 | 245019.712605 | 1393 | 17219100 | 10456 | 10456 | 0 | false | false | false | 9.93772 | false | 0.042674 | 4.738055 | -4.729646 | relative | 0.042674 | 4.738055 | -4.729646 | relative |
| 1989 | 267217.52061 | 1548 | 17662100 | 11848 | 11848 | 0 | false | false | false | 9.059601 | false | 0.044338 | 13.31293 | 3.900005 | none | 0.044338 | 13.31293 | 3.900005 | none |
| 1990 | 291289.883477 | 1715 | 18102400 | 13120 | 12229 | -891 | true | false | false | 9.008527 | true | 0.045041 | 10.735989 | 1.584704 | none | 0.041982 | 3.215733 | -5.314075 | relative |
| 1991 | 319094.864381 | 1925 | 18547200 | 14537 | 13541 | -996 | true | false | false | 9.545467 | true | 0.045557 | 10.800305 | 1.145495 | none | 0.042436 | 10.728596 | 1.080034 | none |
| 1992 | 347446.819504 | 2218 | 19067500 | 16161 | 15072 | -1089 | true | false | false | 8.885118 | true | 0.046514 | 11.171493 | 2.099805 | none | 0.043379 | 11.306403 | 2.223706 | none |
| 1993 | 381826.485493 | 2450 | 19601500 | 17714 | 16559 | -1155 | true | false | false | 9.894943 | true | 0.046393 | 9.609554 | -0.259693 | relative | 0.043368 | 9.865977 | -0.026359 | relative |
| 1994 | 417000.500976 | 2932 | 20141700 | 19084 | 17711 | -1373 | true | false | false | 9.212042 | true | 0.045765 | 7.733996 | -1.353373 | relative | 0.042472 | 6.956942 | -2.064882 | relative |
| 1995 | 457987.83542 | 3375 | 20681800 | 21883 | 20326 | -1557 | true | false | false | 9.829085 | true | 0.047781 | 14.666737 | 4.404709 | none | 0.044381 | 14.764835 | 4.494028 | none |
| 1996 | 503798.987726 | 3777 | 21222600 | 23786 | 22031 | -1755 | true | false | false | 10.002701 | true | 0.047213 | 8.696248 | -1.187655 | relative | 0.04373 | 8.388271 | -1.467627 | relative |
| 1997 | 540690.887063 | 4384 | 21769300 | 26167 | 26167 | 0 | false | false | false | 7.322742 | true | 0.048395 | 10.01009 | 2.503988 | none | 0.048395 | 18.773546 | 10.669504 | none |
| 1998 | 500899.199781 | 4577 | 22333500 | 25558 | 25557 | -1 | false | false | false | -7.359415 | false | 0.051024 | -2.327359 | 5.431805 | falling GDP | 0.051022 | -2.33118 | 5.42768 | falling GDP |
| 1999 | 531642.449228 | 4815 | 22909500 | 27228 | 27228 | 0 | false | false | false | 6.137612 | false | 0.051215 | 6.534158 | 0.373615 | none | 0.051215 | 6.538326 | 0.377542 | none |
| 2000 | 578739.952963 | 5263 | 23494900 | 29697 | 29699 | 2 | false | false | false | 8.858868 | false | 0.051313 | 9.067871 | 0.191995 | none | 0.051317 | 9.075217 | 0.198742 | none |
| 2001 | 581735.946839 | 5594 | 24030500 | 31514 | 31513 | -1 | false | false | false | 0.517675 | false | 0.054172 | 6.118463 | 5.571943 | none | 0.054171 | 6.10795 | 5.561484 | none |
| 2002 | 613097.263759 | 5922 | 24542500 | 33288 | 33290 | 2 | false | false | false | 5.390988 | false | 0.054295 | 5.629244 | 0.226069 | none | 0.054298 | 5.638943 | 0.235271 | none |
| 2003 | 648586.394463 | 6313 | 25038100 | 34587 | 34585 | -2 | false | false | false | 5.788499 | false | 0.053327 | 3.902307 | -1.782984 | relative | 0.053324 | 3.890057 | -1.794564 | relative |
| 2004 | 692582.848697 | 6642 | 25541500 | 37322 | 37323 | 1 | false | false | false | 6.783438 | false | 0.053888 | 7.907595 | 1.052745 | none | 0.05389 | 7.916727 | 1.061297 | none |
| 2005 | 729512.329844 | 6944 | 26045500 | 38284 | 38284 | 0 | false | false | false | 5.332139 | false | 0.052479 | 2.577568 | -2.615129 | relative | 0.052479 | 2.57482 | -2.617738 | relative |
| 2006 | 772180.478935 | 7272 | 26549900 | 38560 | 38569 | 9 | false | false | false | 5.848859 | false | 0.049937 | 0.720928 | -4.844579 | relative | 0.049948 | 0.744436 | -4.822369 | relative |
| 2007 | 822219.260113 | 7683 | 27058400 | 41605 | 41607 | 2 | false | false | false | 6.480192 | false | 0.050601 | 7.896784 | 1.330381 | none | 0.050603 | 7.876792 | 1.311605 | none |
| 2008 | 861746.89313 | 7986 | 27567600 | 41969 | 41968 | -1 | false | false | false | 4.807432 | false | 0.048702 | 0.874895 | -3.752155 | relative | 0.048701 | 0.867642 | -3.759075 | relative |
| 2009 | 847648.671544 | 8286 | 28081500 | 40847 | 40846 | -1 | false | false | false | -1.636005 | false | 0.048189 | -2.673402 | -1.054651 | falling GDP | 0.048187 | -2.673465 | -1.054716 | falling GDP |
| 2010 | 908628.919786 | 8993 | 28588600 | 41475 | 41477 | 2 | false | false | false | 7.194048 | false | 0.045646 | 1.537445 | -5.276975 | relative | 0.045648 | 1.544827 | -5.270088 | relative |
| 2011 | 956730.94284 | 9236 | 29062000 | 43394 | 43456 | 62 | true | false | false | 5.293913 | true | 0.045357 | 4.626884 | -0.633493 | relative | 0.045421 | 4.771319 | -0.496319 | relative |
| 2012 | 1009097.17274 | 10011 | 29510000 | 49293 | 49291 | -2 | false | true | false | 5.473454 | true | 0.048849 | 13.594045 | 7.69918 | none | 0.048847 | 13.427375 | 7.541159 | none |
| 2013 | 1056461.393988 | 10590 | 30213700 | 51583 | 51584 | 1 | false | false | false | 4.693723 | false | 0.048826 | 4.64569 | -0.045879 | relative | 0.048827 | 4.651965 | -0.039886 | relative |
| 2014 | 1119920.092433 | 11042 | 30708500 | 52208 | 52209 | 1 | false | false | false | 6.006722 | false | 0.046618 | 1.211639 | -4.523376 | relative | 0.046619 | 1.211616 | -4.523398 | relative |
| 2015 | 1176941 | 11397 | 31186100 | 51830 | 51829 | -1 | false | false | false | 5.091516 | false | 0.044038 | -0.724027 | -5.533789 | absolute | 0.044037 | -0.727844 | -5.537421 | absolute |
| 2016 | 1229312 | 12394 | 31633500 | 57222 | 57218 | -4 | false | false | false | 4.449756 | false | 0.046548 | 10.403241 | 5.699856 | none | 0.046545 | 10.397654 | 5.694506 | none |
| 2017 | 1300769 | 12607 | 32022600 | 62849 | 62488 | -361 | true | false | false | 5.812764 | true | 0.048317 | 9.83363 | 3.799983 | none | 0.048039 | 9.210388 | 3.210978 | none |
| 2018 | 1363766 | 13153 | 32382300 | 64658 | 64658 | 0 | false | false | false | 4.843058 | true | 0.047411 | 2.878327 | -1.873973 | relative | 0.047411 | 3.472667 | -1.307088 | relative |
| 2019 | 1423952 | 13647 | 32523000 | 66483 | 66484 | 1 | false | false | false | 4.41322 | false | 0.046689 | 2.822543 | -1.523444 | relative | 0.04669 | 2.82409 | -1.521963 | relative |
| 2020 | 1346249 | 13100 | 32447400 | 57169 | 57169 | 0 | false | false | false | -5.456855 | false | 0.042465 | -14.009596 | -9.04639 | falling GDP | 0.042465 | -14.01089 | -9.047758 | falling GDP |
| 2021 | 1390882 | 13311 | 32576300 | 57249 | 57250 | 1 | false | false | false | 3.31536 | false | 0.04116 | 0.139936 | -3.073526 | relative | 0.041161 | 0.141685 | -3.071832 | relative |
| 2022 | 1516502.754 | 14465 | 32698100 | 60018 | 60019 | 1 | false | false | false | 9.031733 | false | 0.039577 | 4.836766 | -3.847474 | relative | 0.039577 | 4.836681 | -3.847552 | relative |
| 2023 | 1570142.424 | 15513 | 33401800 | 67209 | 67209 | 0 | false | false | false | 3.537064 | false | 0.042804 | 11.981406 | 8.155864 | none | 0.042804 | 11.97954 | 8.154062 | none |
| 2024 | 1650305.405 | 16271 | 34052100 | 67860 | 67860 | 0 | false | false | true | 5.105459 | false | 0.04112 | 0.96862 | -3.935893 | relative | 0.04112 | 0.96862 | -3.935893 | relative |

</details>

<details>
<summary>06G · Retained annual changes</summary>

Changes touching 1990–96, 2011 or 2017 excluded. Each retains its original prior year.

| year | Y | X | P | E | S | S_minus_E | disputed | fishery_change | rounding | GDP_pct | omit_transition | E_intensity | E_pct | E_intensity_pct | E_class | S_intensity | S_pct | S_intensity_pct | S_class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1981 | 174307.880699 | 800 | 14256900 | 6979 | 6979 | 0 | false | false | false | 6.942104 | false | 0.040038 | 9.303054 | 2.20769 | none | 0.040038 | 9.303054 | 2.20769 | none |
| 1982 | 184667.263789 | 866 | 14651100 | 7233 | 7233 | 0 | false | false | false | 5.943152 | false | 0.039168 | 3.63949 | -2.174433 | relative | 0.039168 | 3.63949 | -2.174433 | relative |
| 1983 | 196213.087361 | 935 | 15048200 | 7850 | 7850 | 0 | false | false | false | 6.252231 | false | 0.040008 | 8.530347 | 2.144064 | none | 0.040008 | 8.530347 | 2.144064 | none |
| 1984 | 211442.73539 | 1019 | 15450400 | 8045 | 8045 | 0 | false | false | false | 7.76179 | false | 0.038048 | 2.484076 | -4.897574 | relative | 0.038048 | 2.484076 | -4.897574 | relative |
| 1985 | 209274.918214 | 1079 | 15882700 | 8612 | 8612 | 0 | false | false | false | -1.02525 | false | 0.041152 | 7.047856 | 8.156733 | falling GDP | 0.041152 | 7.047856 | 8.156733 | falling GDP |
| 1986 | 211871.17223 | 1164 | 16329400 | 9368 | 9368 | 0 | false | false | false | 1.240595 | false | 0.044216 | 8.778449 | 7.445485 | none | 0.044216 | 8.778449 | 7.445485 | none |
| 1987 | 222871.379655 | 1253 | 16773500 | 9983 | 9983 | 0 | false | false | false | 5.191932 | false | 0.044793 | 6.564902 | 1.305204 | none | 0.044793 | 6.564902 | 1.305204 | none |
| 1988 | 245019.712605 | 1393 | 17219100 | 10456 | 10456 | 0 | false | false | false | 9.93772 | false | 0.042674 | 4.738055 | -4.729646 | relative | 0.042674 | 4.738055 | -4.729646 | relative |
| 1989 | 267217.52061 | 1548 | 17662100 | 11848 | 11848 | 0 | false | false | false | 9.059601 | false | 0.044338 | 13.31293 | 3.900005 | none | 0.044338 | 13.31293 | 3.900005 | none |
| 1998 | 500899.199781 | 4577 | 22333500 | 25558 | 25557 | -1 | false | false | false | -7.359415 | false | 0.051024 | -2.327359 | 5.431805 | falling GDP | 0.051022 | -2.33118 | 5.42768 | falling GDP |
| 1999 | 531642.449228 | 4815 | 22909500 | 27228 | 27228 | 0 | false | false | false | 6.137612 | false | 0.051215 | 6.534158 | 0.373615 | none | 0.051215 | 6.538326 | 0.377542 | none |
| 2000 | 578739.952963 | 5263 | 23494900 | 29697 | 29699 | 2 | false | false | false | 8.858868 | false | 0.051313 | 9.067871 | 0.191995 | none | 0.051317 | 9.075217 | 0.198742 | none |
| 2001 | 581735.946839 | 5594 | 24030500 | 31514 | 31513 | -1 | false | false | false | 0.517675 | false | 0.054172 | 6.118463 | 5.571943 | none | 0.054171 | 6.10795 | 5.561484 | none |
| 2002 | 613097.263759 | 5922 | 24542500 | 33288 | 33290 | 2 | false | false | false | 5.390988 | false | 0.054295 | 5.629244 | 0.226069 | none | 0.054298 | 5.638943 | 0.235271 | none |
| 2003 | 648586.394463 | 6313 | 25038100 | 34587 | 34585 | -2 | false | false | false | 5.788499 | false | 0.053327 | 3.902307 | -1.782984 | relative | 0.053324 | 3.890057 | -1.794564 | relative |
| 2004 | 692582.848697 | 6642 | 25541500 | 37322 | 37323 | 1 | false | false | false | 6.783438 | false | 0.053888 | 7.907595 | 1.052745 | none | 0.05389 | 7.916727 | 1.061297 | none |
| 2005 | 729512.329844 | 6944 | 26045500 | 38284 | 38284 | 0 | false | false | false | 5.332139 | false | 0.052479 | 2.577568 | -2.615129 | relative | 0.052479 | 2.57482 | -2.617738 | relative |
| 2006 | 772180.478935 | 7272 | 26549900 | 38560 | 38569 | 9 | false | false | false | 5.848859 | false | 0.049937 | 0.720928 | -4.844579 | relative | 0.049948 | 0.744436 | -4.822369 | relative |
| 2007 | 822219.260113 | 7683 | 27058400 | 41605 | 41607 | 2 | false | false | false | 6.480192 | false | 0.050601 | 7.896784 | 1.330381 | none | 0.050603 | 7.876792 | 1.311605 | none |
| 2008 | 861746.89313 | 7986 | 27567600 | 41969 | 41968 | -1 | false | false | false | 4.807432 | false | 0.048702 | 0.874895 | -3.752155 | relative | 0.048701 | 0.867642 | -3.759075 | relative |
| 2009 | 847648.671544 | 8286 | 28081500 | 40847 | 40846 | -1 | false | false | false | -1.636005 | false | 0.048189 | -2.673402 | -1.054651 | falling GDP | 0.048187 | -2.673465 | -1.054716 | falling GDP |
| 2010 | 908628.919786 | 8993 | 28588600 | 41475 | 41477 | 2 | false | false | false | 7.194048 | false | 0.045646 | 1.537445 | -5.276975 | relative | 0.045648 | 1.544827 | -5.270088 | relative |
| 2013 | 1056461.393988 | 10590 | 30213700 | 51583 | 51584 | 1 | false | false | false | 4.693723 | false | 0.048826 | 4.64569 | -0.045879 | relative | 0.048827 | 4.651965 | -0.039886 | relative |
| 2014 | 1119920.092433 | 11042 | 30708500 | 52208 | 52209 | 1 | false | false | false | 6.006722 | false | 0.046618 | 1.211639 | -4.523376 | relative | 0.046619 | 1.211616 | -4.523398 | relative |
| 2015 | 1176941 | 11397 | 31186100 | 51830 | 51829 | -1 | false | false | false | 5.091516 | false | 0.044038 | -0.724027 | -5.533789 | absolute | 0.044037 | -0.727844 | -5.537421 | absolute |
| 2016 | 1229312 | 12394 | 31633500 | 57222 | 57218 | -4 | false | false | false | 4.449756 | false | 0.046548 | 10.403241 | 5.699856 | none | 0.046545 | 10.397654 | 5.694506 | none |
| 2019 | 1423952 | 13647 | 32523000 | 66483 | 66484 | 1 | false | false | false | 4.41322 | false | 0.046689 | 2.822543 | -1.523444 | relative | 0.04669 | 2.82409 | -1.521963 | relative |
| 2020 | 1346249 | 13100 | 32447400 | 57169 | 57169 | 0 | false | false | false | -5.456855 | false | 0.042465 | -14.009596 | -9.04639 | falling GDP | 0.042465 | -14.01089 | -9.047758 | falling GDP |
| 2021 | 1390882 | 13311 | 32576300 | 57249 | 57250 | 1 | false | false | false | 3.31536 | false | 0.04116 | 0.139936 | -3.073526 | relative | 0.041161 | 0.141685 | -3.071832 | relative |
| 2022 | 1516502.754 | 14465 | 32698100 | 60018 | 60019 | 1 | false | false | false | 9.031733 | false | 0.039577 | 4.836766 | -3.847474 | relative | 0.039577 | 4.836681 | -3.847552 | relative |
| 2023 | 1570142.424 | 15513 | 33401800 | 67209 | 67209 | 0 | false | false | false | 3.537064 | false | 0.042804 | 11.981406 | 8.155864 | none | 0.042804 | 11.97954 | 8.154062 | none |
| 2024 | 1650305.405 | 16271 | 34052100 | 67860 | 67860 | 0 | false | false | true | 5.105459 | false | 0.04112 | 0.96862 | -3.935893 | relative | 0.04112 | 0.96862 | -3.935893 | relative |

</details>

<details>
<summary>06G · Endpoint comparisons</summary>

Changes are percentages from the starting level.

| source | first | last | start_ratio | end_ratio | energy_pct | GDP_pct | ratio_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E | 1980 | 2024 | 0.039174 | 0.04112 | 962.803446 | 912.502314 | 4.968002 |
| E | 1997 | 2024 | 0.048395 | 0.04112 | 159.334276 | 205.221605 | -15.034103 |
| S | 1980 | 2024 | 0.039174 | 0.04112 | 962.803446 | 912.502314 | 4.968002 |
| S | 1997 | 2024 | 0.048395 | 0.04112 | 159.334276 | 205.221605 | -15.034103 |

</details>

<details>
<summary>06G · Decoupling counts</summary>

Absolute means rising output with falling energy. Relative means both increased with output growing faster. None means energy rose at least as fast.

| source | sample | n | absolute | relative | none | flat_energy | flat_GDP | falling_GDP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E | full | 44 | 1 | 19 | 20 | 0 | 0 | 4 |
| E | omit_disputed | 32 | 1 | 14 | 13 | 0 | 0 | 4 |
| S | full | 44 | 1 | 20 | 19 | 0 | 0 | 4 |
| S | omit_disputed | 32 | 1 | 14 | 13 | 0 | 0 | 4 |

</details>

<details>
<summary>06G · Electricity growth regressions</summary>

Annual percentage log changes. R2 is the share of variation accounted for by the fitted line.

| sample | first | last | n | intercept | slope | R2 |
| --- | --- | --- | --- | --- | --- | --- |
| all | 1981 | 2024 | 44 | 3.397325 | 0.685203 | 0.407031 |
| all | 1981 | 2002 | 22 | 6.206192 | 0.53215 | 0.415663 |
| all | 2003 | 2024 | 22 | 1.612724 | 0.662408 | 0.481101 |
| exclude_2020_22 | 1981 | 2024 | 41 | 4.16608 | 0.583813 | 0.297115 |
| exclude_2020_22 | 1981 | 2002 | 22 | 6.206192 | 0.53215 | 0.415663 |
| exclude_2020_22 | 2003 | 2024 | 19 | 4.15914 | 0.174997 | 0.027645 |

</details>

<details>
<summary>06G · Change in slope</summary>

Later period minus earlier period.

| sample | later_minus_earlier |
| --- | --- |
| all | 0.130257 |
| exclude_2020_22 | -0.357153 |

</details>

<details>
<summary>06H · Cumulative contributions</summary>

Additive logarithmic mean Divisia index in ktoe. Residual = sum of contributions minus observed change.

| source | observed | population | output_per_person | intensity | residual | max_abs_step_error |
| --- | --- | --- | --- | --- | --- | --- |
| E | 61475 | 24908.587345 | 44332.956451 | -7766.543796 | 3.6380e-11 | 1.5461e-11 |
| S | 61475 | 24673.096792 | 43764.954989 | -6963.051781 | 1.4552e-11 | 1.5461e-11 |

</details>

<details>
<summary>06H · All annual contributions</summary>

Each row is a change from the preceding year, in ktoe.

| source | year | observed | population | output_per_person | intensity | residual |
| --- | --- | --- | --- | --- | --- | --- |
| E | 1981 | 594 | 179.243263 | 268.939841 | 145.816896 | 2.0464e-12 |
| E | 1982 | 254 | 193.791376 | 216.411848 | -156.203225 | -8.8107e-13 |
| E | 1983 | 617 | 201.569521 | 255.534177 | 159.896301 | -5.6843e-13 |
| E | 1984 | 195 | 209.616798 | 384.45253 | -399.069328 | -5.6843e-14 |
| E | 1985 | 567 | 229.740939 | -315.536481 | 652.795542 | -1.4779e-12 |
| E | 1986 | 756 | 249.205896 | -138.427909 | 645.222013 | -4.5475e-13 |
| E | 1987 | 615 | 259.536185 | 230.038059 | 125.425756 | 1.3642e-12 |
| E | 1988 | 473 | 267.896952 | 700.164795 | -495.061747 | 2.5580e-12 |
| E | 1989 | 1392 | 282.913451 | 682.979424 | 426.107124 | 4.5475e-13 |
| E | 1990 | 1272 | 307.132714 | 768.753996 | 196.11329 | -2.0464e-12 |
| E | 1991 | 1417 | 335.383346 | 924.250229 | 157.366425 | 2.2737e-12 |
| E | 1992 | 1624 | 424.256363 | 881.079494 | 318.664143 | -6.8212e-13 |
| E | 1993 | 1553 | 467.499004 | 1129.51284 | -44.011844 | 2.7285e-12 |
| E | 1994 | 1370 | 499.967681 | 1120.623864 | -250.591545 | -6.8212e-13 |
| E | 1995 | 2799 | 541.185685 | 1376.256991 | 881.557324 | 4.5475e-13 |
| E | 1996 | 1903 | 589.075718 | 1586.584658 | -272.660376 | -7.0486e-12 |
| E | 1997 | 2381 | 634.772642 | 1128.988755 | 617.238603 | 2.2737e-12 |
| E | 1998 | -609 | 661.715097 | -2638.627194 | 1367.912098 | 2.2737e-12 |
| E | 1999 | 1670 | 671.843854 | 899.764647 | 98.391499 | -7.0486e-12 |
| E | 2000 | 2469 | 717.706833 | 1696.733351 | 54.559816 | 3.6380e-12 |
| E | 2001 | 1817 | 689.660005 | -531.677998 | 1659.017993 | -9.5497e-12 |
| E | 2002 | 1774 | 682.921841 | 1017.930655 | 73.147503 | 9.5497e-12 |
| E | 2003 | 1299 | 678.407743 | 1231.077354 | -610.485097 | 2.7285e-12 |
| E | 2004 | 2735 | 715.361993 | 1643.288834 | 376.349174 | 7.7307e-12 |
| E | 2005 | 962 | 738.646945 | 1225.052498 | -1001.699443 | 7.1623e-12 |
| E | 2006 | 276 | 736.968162 | 1447.007081 | -1907.975243 | 5.4570e-12 |
| E | 2007 | 3045 | 760.059773 | 1755.461283 | 529.478944 | -2.7285e-12 |
| E | 2008 | 364 | 779.058403 | 1183.016915 | -1598.075318 | 7.2760e-12 |
| E | 2009 | -1122 | 764.751777 | -1447.749543 | -439.002234 | -5.4570e-12 |
| E | 2010 | 628 | 736.645791 | 2122.775399 | -2231.42119 | -9.0949e-13 |
| E | 2011 | 1919 | 696.801759 | 1491.826794 | -269.628553 | 1.3642e-12 |
| E | 2012 | 5899 | 707.991167 | 1758.274924 | 3432.733909 | -1.8190e-12 |
| E | 2013 | 2290 | 1188.431563 | 1124.710235 | -23.141798 | 3.6380e-12 |
| E | 2014 | 625 | 842.981627 | 2184.166733 | -2402.148361 | -2.7285e-12 |
| E | 2015 | -378 | 802.805356 | 1780.517711 | -2961.323067 | 9.0949e-13 |
| E | 2016 | 5392 | 776.046069 | 1595.860151 | 3020.09378 | 1.5461e-11 |
| E | 2017 | 5627 | 733.409448 | 2656.169515 | 2237.421036 | 7.2760e-12 |
| E | 2018 | 1809 | 712.083511 | 2302.89531 | -1205.978821 | 2.7285e-12 |
| E | 2019 | 1825 | 284.266099 | 2547.286185 | -1006.552284 | -1.2278e-11 |
| E | 2020 | -9314 | -143.609844 | -3319.11674 | -5851.273416 | -3.6380e-12 |
| E | 2021 | 80 | 226.817255 | 1639.10384 | -1785.921094 | -2.9559e-12 |
| E | 2022 | 2769 | 218.776154 | 4850.248987 | -2300.025141 | -2.2737e-12 |
| E | 2023 | 7191 | 1353.067094 | 855.747629 | 4982.185277 | 9.0949e-13 |
| E | 2024 | 651 | 1302.184335 | 2060.604785 | -2711.789119 | 1.5461e-11 |
| S | 1981 | 594 | 179.243263 | 268.939841 | 145.816896 | 2.0464e-12 |
| S | 1982 | 254 | 193.791376 | 216.411848 | -156.203225 | -8.8107e-13 |
| S | 1983 | 617 | 201.569521 | 255.534177 | 159.896301 | -5.6843e-13 |
| S | 1984 | 195 | 209.616798 | 384.45253 | -399.069328 | -5.6843e-14 |
| S | 1985 | 567 | 229.740939 | -315.536481 | 652.795542 | -1.4779e-12 |
| S | 1986 | 756 | 249.205896 | -138.427909 | 645.222013 | -4.5475e-13 |
| S | 1987 | 615 | 259.536185 | 230.038059 | 125.425756 | 1.3642e-12 |
| S | 1988 | 473 | 267.896952 | 700.164795 | -495.061747 | 2.5580e-12 |
| S | 1989 | 1392 | 282.913451 | 682.979424 | 426.107124 | 4.5475e-13 |
| S | 1990 | 381 | 296.404361 | 741.900899 | -657.30526 | -3.0695e-12 |
| S | 1991 | 1312 | 312.504033 | 861.199365 | 138.296602 | -6.8212e-13 |
| S | 1992 | 1531 | 395.432482 | 821.219152 | 314.348367 | -4.5475e-13 |
| S | 1993 | 1487 | 436.514433 | 1054.65178 | -4.166213 | 4.0927e-12 |
| S | 1994 | 1152 | 465.660002 | 1043.726885 | -357.386887 | -3.1832e-12 |
| S | 1995 | 2615 | 502.469744 | 1277.800794 | 834.729462 | 9.0949e-13 |
| S | 1996 | 1705 | 546.376024 | 1471.579613 | -312.955636 | -3.1832e-12 |
| S | 1997 | 4136 | 611.428143 | 1087.468884 | 2437.102973 | -1.8190e-12 |
| S | 1998 | -610 | 661.702202 | -2638.575776 | 1366.873574 | 4.5475e-13 |
| S | 1999 | 1671 | 671.830849 | 899.74723 | 99.421921 | -5.0022e-12 |
| S | 2000 | 2471 | 717.73135 | 1696.791312 | 56.477338 | -4.0927e-12 |
| S | 2001 | 1814 | 689.671947 | -531.687205 | 1656.015257 | -9.7771e-12 |
| S | 2002 | 1777 | 682.931807 | 1017.94551 | 76.122683 | 0 |
| S | 2003 | 1295 | 678.408253 | 1231.078279 | -614.486531 | 3.6380e-12 |
| S | 2004 | 2738 | 715.351277 | 1643.264218 | 379.384505 | 0 |
| S | 2005 | 961 | 738.656798 | 1225.06884 | -1002.725638 | 2.5011e-12 |
| S | 2006 | 285 | 737.054267 | 1447.176144 | -1899.230411 | 5.6843e-12 |
| S | 2007 | 3038 | 760.165847 | 1755.706275 | 522.127878 | 2.7285e-12 |
| S | 2008 | 361 | 779.067806 | 1183.031193 | -1601.098999 | 3.4106e-12 |
| S | 2009 | -1122 | 764.733306 | -1447.714576 | -439.01873 | -3.6380e-12 |
| S | 2010 | 631 | 736.654603 | 2122.800792 | -2228.455395 | -2.2737e-12 |
| S | 2011 | 1979 | 697.319859 | 1492.936027 | -211.255886 | 6.8212e-12 |
| S | 2012 | 5835 | 708.471408 | 1759.467589 | 3367.061003 | 1.8190e-12 |
| S | 2013 | 2293 | 1188.419242 | 1124.698575 | -20.117817 | -1.3642e-12 |
| S | 2014 | 625 | 842.997872 | 2184.208822 | -2402.206694 | 1.8190e-12 |
| S | 2015 | -380 | 802.805318 | 1780.517628 | -2963.322947 | 6.8212e-12 |
| S | 2016 | 5389 | 776.011134 | 1595.788312 | 3017.200554 | 3.6380e-12 |
| S | 2017 | 5270 | 731.242994 | 2648.323327 | 1890.433679 | 0 |
| S | 2018 | 2170 | 710.046142 | 2296.306409 | -836.352552 | 2.7285e-12 |
| S | 2019 | 1826 | 284.268246 | 2547.305431 | -1005.573678 | -6.3665e-12 |
| S | 2020 | -9315 | -143.610951 | -3319.14233 | -5852.246719 | -1.2733e-11 |
| S | 2021 | 81 | 226.819236 | 1639.118159 | -1784.937395 | 1.3642e-12 |
| S | 2022 | 2769 | 218.779887 | 4850.331739 | -2300.111626 | 5.0022e-12 |
| S | 2023 | 7190 | 1353.078154 | 855.754623 | 4981.167223 | 9.0949e-13 |
| S | 2024 | 651 | 1302.184335 | 2060.604785 | -2711.789119 | 1.5461e-11 |

</details>

<details>
<summary>06I · Annual regional intensities</summary>

Kilograms of oil equivalent and kilowatt-hours per 1,000 constant 2021 international dollars.

| country | year | energy | electricity |
| --- | --- | --- | --- |
| MYS | 1990 | 98.982072 | 97.399061 |
| MYS | 1991 | 112.043765 | 99.922136 |
| MYS | 1992 | 113.716777 | 105.531122 |
| MYS | 1993 | 112.221062 | 106.412546 |
| MYS | 1994 | 102.258674 | 116.275783 |
| MYS | 1995 | 100.899615 | 121.921512 |
| MYS | 1996 | 101.680038 | 124.09938 |
| MYS | 1997 | 110.467462 | 134.031372 |
| MYS | 1998 | 113.276525 | 151.58969 |
| MYS | 1999 | 108.176623 | 153.470226 |
| MYS | 2000 | 113.56407 | 149.687383 |
| MYS | 2001 | 117.580571 | 152.847634 |
| MYS | 2002 | 115.291361 | 151.422583 |
| MYS | 2003 | 116.750112 | 150.910154 |
| MYS | 2004 | 117.68752 | 147.583971 |
| MYS | 2005 | 121.220767 | 137.596891 |
| MYS | 2006 | 115.385789 | 141.785315 |
| MYS | 2007 | 115.981736 | 145.221973 |
| MYS | 2008 | 117.084373 | 141.771109 |
| MYS | 2009 | 112.451122 | 175.8504 |
| MYS | 2010 | 108.618516 | 175.079512 |
| MYS | 2011 | 107.534113 | 167.14007 |
| MYS | 2012 | 103.546459 | 170.020091 |
| MYS | 2013 | 111.583672 | 171.55833 |
| MYS | 2014 | 107.505746 | 163.637462 |
| MYS | 2015 | 97.786978 | 161.570964 |
| MYS | 2016 | 97.125628 | 160.680173 |
| MYS | 2017 | 88.639755 | 159.013253 |
| MYS | 2018 | 93.273818 | 156.88797 |
| MYS | 2019 | 92.007914 | 157.066778 |
| MYS | 2020 | 93.129826 | 162.26612 |
| MYS | 2021 | 93.306131 | 162.980431 |
| MYS | 2022 | 94.532641 | 163.214859 |
| MYS | 2023 | 93.65217 | 161.714642 |
| IDN | 1990 | 94.700114 | 32.970976 |
| IDN | 1991 | 93.198722 | 34.359171 |
| IDN | 1992 | 91.417805 | 35.833138 |
| IDN | 1993 | 95.261243 | 37.464561 |
| IDN | 1994 | 88.34954 | 39.919993 |
| IDN | 1995 | 91.044376 | 41.140989 |
| IDN | 1996 | 87.704677 | 43.657047 |
| IDN | 1997 | 86.325589 | 47.163177 |
| IDN | 1998 | 96.237386 | 54.993471 |
| IDN | 1999 | 100.253933 | 59.595962 |
| IDN | 2000 | 96.722185 | 63.103216 |
| IDN | 2001 | 95.488745 | 65.050548 |
| IDN | 2002 | 95.005813 | 64.024775 |
| IDN | 2003 | 90.508758 | 63.61875 |
| IDN | 2004 | 92.751965 | 67.905623 |
| IDN | 2005 | 89.251189 | 68.719256 |
| IDN | 2006 | 86.57283 | 68.036147 |
| IDN | 2007 | 80.564359 | 68.613307 |
| IDN | 2008 | 77.465071 | 68.454139 |
| IDN | 2009 | 80.006886 | 69.078788 |
| IDN | 2010 | 76.250202 | 74.119302 |
| IDN | 2011 | 72.300664 | 75.406676 |
| IDN | 2012 | 70.640307 | 77.410828 |
| IDN | 2013 | 69.183131 | 78.572691 |
| IDN | 2014 | 67.531837 | 79.768375 |
| IDN | 2015 | 64.593313 | 78.890162 |
| IDN | 2016 | 63.945341 | 80.343027 |
| IDN | 2017 | 64.623057 | 80.931361 |
| IDN | 2018 | 67.917263 | 87.012254 |
| IDN | 2019 | 66.628338 | 86.914737 |
| IDN | 2020 | 69.096368 | 90.510179 |
| IDN | 2021 | 70.897435 | 95.351157 |
| IDN | 2022 | 72.730806 | 101.465027 |
| IDN | 2023 | 71.401052 | 106.608626 |
| THA | 1990 | 88.992728 | 84.241186 |
| THA | 1991 | 88.808636 | 87.658912 |
| THA | 1992 | 87.551235 | 92.399106 |
| THA | 1993 | 85.306345 | 97.235048 |
| THA | 1994 | 87.307434 | 99.677324 |
| THA | 1995 | 88.018482 | 105.017139 |
| THA | 1996 | 93.161805 | 111.167956 |
| THA | 1997 | 97.605929 | 118.197746 |
| THA | 1998 | 99.079883 | 124.831774 |
| THA | 1999 | 101.189585 | 120.691476 |
| THA | 2000 | 99.197058 | 124.469297 |
| THA | 2001 | 98.650859 | 126.200022 |
| THA | 2002 | 102.780173 | 128.868317 |
| THA | 2003 | 103.793957 | 128.320017 |
| THA | 2004 | 105.53863 | 129.620023 |
| THA | 2005 | 104.329077 | 131.216164 |
| THA | 2006 | 101.319166 | 131.704545 |
| THA | 2007 | 99.710109 | 130.561297 |
| THA | 2008 | 100.470475 | 130.262279 |
| THA | 2009 | 100.76595 | 131.587903 |
| THA | 2010 | 102.713482 | 135.08945 |
| THA | 2011 | 101.670215 | 132.988281 |
| THA | 2012 | 101.73651 | 132.433453 |
| THA | 2013 | 106.548984 | 132.674641 |
| THA | 2014 | 105.105438 | 131.973388 |
| THA | 2015 | 102.725083 | 132.21868 |
| THA | 2016 | 102.463983 | 140.087686 |
| THA | 2017 | 98.927781 | 133.868602 |
| THA | 2018 | 93.469959 | 129.305347 |
| THA | 2019 | 93.505558 | 130.357023 |
| THA | 2020 | 94.452325 | 133.98607 |
| THA | 2021 | 91.321122 | 134.506401 |
| THA | 2022 | 89.918457 | 136.194391 |
| THA | 2023 | 87.14317 | 139.629583 |
| PHL | 1990 | 94.821055 | 78.929392 |
| PHL | 1991 | 98.758287 | 79.722323 |
| PHL | 1992 | 103.668658 | 77.009712 |
| PHL | 1993 | 96.904846 | 77.239171 |
| PHL | 1994 | 102.008503 | 85.211742 |
| PHL | 1995 | 102.633195 | 88.074294 |
| PHL | 1996 | 100.047215 | 91.452928 |
| PHL | 1997 | 100.575915 | 95.988043 |
| PHL | 1998 | 104.615775 | 102.162785 |
| PHL | 1999 | 104.052603 | 98.66385 |
| PHL | 2000 | 102.818075 | 103.176683 |
| PHL | 2001 | 95.078633 | 106.296403 |
| PHL | 2002 | 92.923818 | 105.34078 |
| PHL | 2003 | 88.453913 | 108.811077 |
| PHL | 2004 | 82.241094 | 107.860673 |
| PHL | 2005 | 80.654329 | 104.929945 |
| PHL | 2006 | 75.889674 | 99.929441 |
| PHL | 2007 | 72.880149 | 97.771088 |
| PHL | 2008 | 73.338753 | 95.75076 |
| PHL | 2009 | 70.527304 | 96.607461 |
| PHL | 2010 | 68.780168 | 99.188094 |
| PHL | 2011 | 67.04897 | 97.979286 |
| PHL | 2012 | 65.317319 | 96.225976 |
| PHL | 2013 | 63.174985 | 94.279355 |
| PHL | 2014 | 63.433644 | 91.64773 |
| PHL | 2015 | 64.975645 | 92.505017 |
| PHL | 2016 | 64.168443 | 95.062398 |
| PHL | 2017 | 63.565752 | 92.779535 |
| PHL | 2018 | 61.6087 | 91.960207 |
| PHL | 2019 | 58.568893 | 91.711678 |
| PHL | 2020 | 61.57746 | 97.106819 |
| PHL | 2021 | 60.288117 | 95.982886 |
| PHL | 2022 | 58.533913 | 93.568904 |
| PHL | 2023 | 58.87854 | 93.414461 |
| VNM | 1990 | 110.528429 | 40.058661 |
| VNM | 1991 | 105.726426 | 40.041007 |
| VNM | 1992 | 101.571933 | 38.788885 |
| VNM | 1993 | 101.973787 | 40.281568 |
| VNM | 1994 | 93.758457 | 43.505989 |
| VNM | 1995 | 91.357845 | 47.827819 |
| VNM | 1996 | 88.15792 | 52.174943 |
| VNM | 1997 | 87.837464 | 55.189357 |
| VNM | 1998 | 88.505265 | 60.677113 |
| VNM | 1999 | 86.931479 | 63.710867 |
| VNM | 2000 | 85.644423 | 68.256042 |
| VNM | 2001 | 86.008433 | 73.988136 |
| VNM | 2002 | 88.275647 | 81.253306 |
| VNM | 2003 | 86.700661 | 88.031514 |
| VNM | 2004 | 89.545106 | 92.300022 |
| VNM | 2005 | 88.160166 | 102.009939 |
| VNM | 2006 | 84.462833 | 108.956662 |
| VNM | 2007 | 84.861221 | 115.857826 |
| VNM | 2008 | 85.911982 | 122.029885 |
| VNM | 2009 | 88.966159 | 132.012667 |
| VNM | 2010 | 92.114449 | 141.369346 |
| VNM | 2011 | 86.712071 | 144.765037 |
| VNM | 2012 | 83.252917 | 151.661633 |
| VNM | 2013 | 81.050223 | 147.7581 |
| VNM | 2014 | 85.196928 | 158.195309 |
| VNM | 2015 | 73.549857 | 174.68484 |
| VNM | 2016 | 75.835498 | 183.586844 |
| VNM | 2017 | 73.60929 | 186.403567 |
| VNM | 2018 | 80.977914 | 193.414517 |
| VNM | 2019 | 84.900185 | 196.951083 |
| VNM | 2020 | 83.937946 | 195.103925 |
| VNM | 2021 | 80.750983 | 199.381021 |
| VNM | 2022 | 79.664529 | 191.905225 |
| VNM | 2023 | 80.816672 | 188.411263 |
| SGP | 1990 | 82.302665 | 108.418874 |
| SGP | 1991 | 87.440568 | 107.110007 |
| SGP | 1992 | 93.043468 | 106.177179 |
| SGP | 1993 | 102.385819 | 102.614371 |
| SGP | 1994 | 111.95529 | 101.245517 |
| SGP | 1995 | 89.120908 | 101.158701 |
| SGP | 1996 | 86.567328 | 101.963047 |
| SGP | 1997 | 89.727121 | 105.314422 |
| SGP | 1998 | 82.916756 | 113.62128 |
| SGP | 1999 | 71.35023 | 111.789225 |
| SGP | 2000 | 67.264674 | 109.941685 |
| SGP | 2001 | 77.55624 | 113.276958 |
| SGP | 2002 | 74.14423 | 113.514417 |
| SGP | 2003 | 85.755056 | 111.914839 |
| SGP | 2004 | 93.644906 | 105.628987 |
| SGP | 2005 | 59.671808 | 105.12941 |
| SGP | 2006 | 58.804103 | 99.988732 |
| SGP | 2007 | 49.75339 | 95.468811 |
| SGP | 2008 | 56.292888 | 95.378539 |
| SGP | 2009 | 62.179797 | 94.879442 |
| SGP | 2010 | 50.445039 | 90.237514 |
| SGP | 2011 | 40.800538 | 86.384754 |
| SGP | 2012 | 46.903494 | 84.986301 |
| SGP | 2013 | 50.102302 | 82.468475 |
| SGP | 2014 | 46.173596 | 81.902163 |
| SGP | 2015 | 47.706412 | 81.430138 |
| SGP | 2016 | 48.344769 | 80.199015 |
| SGP | 2017 | 49.35951 | 78.456141 |
| SGP | 2018 | 47.175918 | 77.28691 |
| SGP | 2019 | 46.121733 | 78.322266 |
| SGP | 2020 | 47.462565 | 79.75806 |
| SGP | 2021 | 44.53218 | 76.27774 |
| SGP | 2022 | 42.90241 | 75.232714 |
| SGP | 2023 | 39.881412 | 74.832937 |

</details>

<details>
<summary>06I · Country comparisons</summary>

E is primary energy intensity. X is electricity intensity. Slope relates total electricity growth to constant-dollar output growth.

| country | E1990 | E2023 | E_pct | X1990 | X2023 | X_pct | n | intercept | slope | R2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MYS | 98.982072 | 93.65217 | -5.384715 | 97.399061 | 161.714642 | 66.033061 | 33 | 4.123948 | 0.493071 | 0.13356 |
| IDN | 94.700114 | 71.401052 | -24.602993 | 32.970976 | 106.608626 | 223.34083 | 33 | 5.878184 | 0.480236 | 0.275964 |
| THA | 88.992728 | 87.14317 | -2.078324 | 84.241186 | 139.629583 | 65.749783 | 33 | 1.66473 | 0.962104 | 0.63565 |
| PHL | 94.821055 | 58.87854 | -37.905627 | 78.929392 | 93.414461 | 18.351934 | 33 | 1.951204 | 0.6581 | 0.319898 |
| VNM | 110.528429 | 80.816672 | -26.881552 | 40.058661 | 188.411263 | 370.338389 | 33 | 0.705412 | 1.618057 | 0.273847 |
| SGP | 82.302665 | 39.881412 | -51.542988 | 108.418874 | 74.832937 | -30.977943 | 33 | 1.290589 | 0.532971 | 0.520753 |

</details>

<details>
<summary>06I · Malaysia and the five-peer median</summary>

Percentage changes over 1990–2023 and Malaysia minus the unweighted peer median in percentage points.

| measure | Malaysia | peer_median | gap_points |
| --- | --- | --- | --- |
| E_pct | -5.384715 | -26.881552 | 21.496837 |
| X_pct | 66.033061 | 65.749783 | 0.283279 |

</details>
