# Can 48 monthly forecasts support formal inference?

**Decision on 21 December 2026** — Retain [v1.1](../METHOD_V1_1.md). No tested method justifies a confirmatory claim about long-run average accuracy under the range of dependencies considered. A [finite-sample argument](BOUND.md) supports a narrower question under an unverified delay assumption. This review changes no study rules.

[Plan frozen before simulation](https://github.com/hsfhmmni/uniten-projects/commit/002d00ed953c4a88159c3e47c9a47eeedaf565c2) · [Code](inference.py) · [Run](https://github.com/hsfhmmni/uniten-projects/actions/runs/50807598508/job/156797214249)

## What went wrong?

If 48 months all shared one random shock of +1 or −1 with equal chances, the unconditional expected difference would be zero. Every observed history would nevertheless look like an uninterrupted win for one method. A deterministic test rejecting either constant history would falsely reject at least half the time under that null. More observations of the same shock cannot substitute for assumptions about how dependence decays.

We investigated two published approaches beyond the [earlier diagnostic](VALIDATION.md).

- **F1, F3, F6** implement fixed-frequency Student comparisons motivated by [Coroneo and Iacone](https://ideas.repec.org/a/wly/japmet/v35y2020i4p391-409.html). Average the squared magnitudes of the first m nonzero discrete Fourier coefficients divided by 48. Divide the mean by the square root of that estimate divided by 48. Use 2m degrees of freedom. Low frequencies estimate slow variation. Strong persistence can make variation at frequency zero larger still.
- **G4** applies a Student test to four consecutive 12-month means, using their sample standard deviation divided by two and three degrees of freedom. [Ibragimov and Müller](https://www.princeton.edu/~umueller/tstat.pdf) explain the need for approximately independent, approximately normal group estimates. Adjacent years may share shocks.

These are our implementations and scenarios. They do not reproduce the studies' datasets. Under independent Gaussian noise, orthogonal Fourier components or independent groups justify the reference distributions. Twelve-month blocks alone offer no guarantee under dependence.

| Test | Independent Gaussian | Correlation 0.8 | Repeated calendar shock | Largest null rejection |
|---|---:|---:|---:|---:|
| F1 | 5.22% | 6.39% | 19.49% | 19.49% |
| F3 | 5.10% | 13.66% | 31.40% | 31.40% |
| F6 | 4.96% | 25.19% | 24.43% | 42.50% |
| G4 | 5.03% | 8.80% | 25.13% | 25.13% |

Each exceeds the predeclared 6% screen, even excluding repeated calendar shocks. The seasonal construction includes persistent random month effects with no decay across years. It intentionally challenges assumptions of short dependence. The Gaussian 0.9 case alone gives 9.00%, 26.37%, 42.50% and 15.11%. None of these scenarios estimates actual Malaysian dependence.

## Full simulation record

Seed 52101. Each row uses 20,000 paths of length 48, shared across tests and shifts. Entries at 0, +0.25 and +0.5 standard deviations count two-sided rejections at 5%. Divide by 200 for percentages. Undefined standard errors (at most 10⁻¹² or nonfinite) count as nonrejections for all shifts. Last two columns are pointwise Wilson 95% limits in percent for simulated null rejection only. Nonzero counts cannot establish useful power for a miscalibrated test.

AR denotes a first-order autoregression with unit marginal variance. MA averages overlapping independent shocks and rescales to unit variance. Season mixes equal-variance independent noise and one repeated shock per calendar month. Heavy uses scaled Student innovations with four degrees of freedom at correlation 0.6, including a scaled initial draw. SignAR takes signs at correlation 0.8. Sign5 repeats independent signs for five months with a shorter last block. Differences are invented. No actual forecasts enter this exercise.

| Scenario | Test | 0 | +0.25 | +0.5 | Undefined | Low % | High % |
|---|---|---:|---:|---:|---:|---:|---:|
| AR0 | F1 | 1044 | 3644 | 9499 | 0 | 4.92 | 5.537 |
| AR0 | F3 | 1020 | 6189 | 16450 | 0 | 4.804 | 5.414 |
| AR0 | F6 | 991 | 7148 | 17803 | 0 | 4.663 | 5.265 |
| AR0 | G4 | 1006 | 4600 | 12800 | 0 | 4.736 | 5.342 |
| AR0.3 | F1 | 1021 | 2508 | 6319 | 0 | 4.808 | 5.419 |
| AR0.3 | F3 | 997 | 4053 | 11650 | 0 | 4.692 | 5.295 |
| AR0.3 | F6 | 1204 | 4981 | 13895 | 0 | 5.699 | 6.358 |
| AR0.3 | G4 | 1059 | 3202 | 8893 | 0 | 4.993 | 5.614 |
| AR0.6 | F1 | 1075 | 1797 | 3746 | 0 | 5.071 | 5.696 |
| AR0.6 | F3 | 1404 | 2978 | 7703 | 0 | 6.674 | 7.382 |
| AR0.6 | F6 | 2287 | 4659 | 10691 | 0 | 11.001 | 11.883 |
| AR0.6 | G4 | 1251 | 2337 | 5516 | 0 | 5.928 | 6.599 |
| AR0.8 | F1 | 1277 | 1620 | 2793 | 0 | 6.054 | 6.732 |
| AR0.8 | F3 | 2732 | 3875 | 6939 | 0 | 13.191 | 14.143 |
| AR0.8 | F6 | 5038 | 6570 | 10269 | 0 | 24.593 | 25.796 |
| AR0.8 | G4 | 1760 | 2424 | 4400 | 0 | 8.415 | 9.201 |
| AR0.9 | F1 | 1800 | 2063 | 3056 | 0 | 8.611 | 9.405 |
| AR0.9 | F3 | 5273 | 6086 | 8242 | 0 | 25.759 | 26.98 |
| AR0.9 | F6 | 8499 | 9343 | 11386 | 0 | 41.811 | 43.181 |
| AR0.9 | G4 | 3021 | 3546 | 5100 | 0 | 14.615 | 15.608 |
| MA3 | F1 | 978 | 1946 | 4491 | 0 | 4.6 | 5.198 |
| MA3 | F3 | 1115 | 2909 | 8303 | 0 | 5.265 | 5.902 |
| MA3 | F6 | 1398 | 3905 | 10436 | 0 | 6.645 | 7.352 |
| MA3 | G4 | 1102 | 2397 | 6236 | 0 | 5.202 | 5.835 |
| MA5 | F1 | 1038 | 1643 | 3259 | 0 | 4.891 | 5.506 |
| MA5 | F3 | 1308 | 2596 | 6237 | 0 | 6.206 | 6.891 |
| MA5 | F6 | 2285 | 4205 | 9170 | 0 | 10.992 | 11.873 |
| MA5 | G4 | 1198 | 2109 | 4683 | 0 | 5.669 | 6.327 |
| season | F1 | 3897 | 6993 | 13129 | 0 | 18.942 | 20.04 |
| season | F3 | 6280 | 10840 | 17371 | 0 | 30.76 | 32.047 |
| season | F6 | 4885 | 9431 | 16609 | 0 | 23.835 | 25.025 |
| season | G4 | 5025 | 8939 | 15709 | 0 | 24.529 | 25.731 |
| heavy | F1 | 995 | 1839 | 3939 | 0 | 4.682 | 5.285 |
| heavy | F3 | 1317 | 3190 | 8214 | 0 | 6.25 | 6.937 |
| heavy | F6 | 2314 | 4965 | 11286 | 0 | 11.134 | 12.021 |
| heavy | G4 | 1197 | 2355 | 5847 | 0 | 5.665 | 6.322 |
| signAR | F1 | 1608 | 1985 | 3061 | 14 | 7.671 | 8.425 |
| signAR | F3 | 2819 | 3739 | 6695 | 13 | 13.62 | 14.584 |
| signAR | F6 | 4387 | 5938 | 10095 | 13 | 21.367 | 22.514 |
| signAR | G4 | 2094 | 2754 | 4382 | 29 | 10.053 | 10.902 |
| sign5 | F1 | 844 | 1752 | 2954 | 47 | 3.95 | 4.508 |
| sign5 | F3 | 1221 | 2366 | 5350 | 47 | 5.782 | 6.445 |
| sign5 | F6 | 2185 | 3687 | 7525 | 47 | 10.5 | 11.365 |
| sign5 | G4 | 1128 | 1976 | 4366 | 189 | 5.329 | 5.968 |

## A different question with a mathematical guarantee

See the [derivation and assumptions](BOUND.md). We also enumerated all possible counts for independent blocks of K identical signs. The final partial block has its own sign. Each sign has probability (1+μ)/2 of being positive and stays hidden until its first release, K months after its first issuance. All forecast gaps equal one. Thus conditional expected saving is μ at every origin. Observed +1 or −1 corresponds to one or the other forecast being exactly right. These are stylised examples, with different dependence for each K.

| K | Half-width at half scale | Correct scale | Double scale |
|---:|---:|---:|---:|
| 1 | 0.490063 | 0.39205 | 0.490063 |
| 5 | 1.095813 | 0.876651 | 1.095813 |
| 6 | 1.200403 | 0.960323 | 1.200403 |

| K | True mean | Excludes zero % | Misses true mean % |
|---:|---:|---:|---:|
| 1 | 0 | 0.55152 | 0.55152 |
| 1 | 0.25 | 14.802612 | 0.415684 |
| 1 | 0.5 | 80.011342 | 0.151946 |
| 1 | 0.75 | 99.946982 | 0.015118 |
| 1 | 1 | 100.0 | 0.0 |
| 5 | 0 | 0.195312 | 0.195312 |
| 5 | 0.25 | 0.914994 | 0.23464 |
| 5 | 0.5 | 5.631447 | 0.134277 |
| 5 | 0.75 | 26.307558 | 0.051004 |
| 5 | 1 | 100.0 | 0.0 |
| 6 | 0 | 0.78125 | 0.78125 |
| 6 | 0.25 | 2.367413 | 0.560528 |
| 6 | 0.5 | 10.012817 | 0.422668 |
| 6 | 0.75 | 34.360898 | 0.123006 |
| 6 | 1 | 100.0 | 0.0 |

At K = 5, the correctly tuned interval excludes zero in just 5.63% of examples with a true saving of half the forecast gap. Excluding zero is different from missing the true mean. The bound can cover the truth reliably while being too wide to inform a decision. The K = 1 example assumes feedback by the next origin and is inapplicable to a three-month target.

## Publication decision

Report observed differences and their sensitivity under v1.1. State all limitations and include negative findings. The simulations can support a methods appendix. They establish neither superiority nor the impossibility of publishing a descriptive study. A narrower formal study would first need a justified target and verified information deadlines. For a target effect equal to one quarter of a constant gap, K = 5 and ideal tuning, 2K log(40)/0.25² = 590.22. At least 591 observations would make this particular half-width smaller than that target. This is a width calculation, not a power requirement for other methods.

Before any new confirmatory protocol, seek an independent statistical review of the proof and implementation, define a practically worthwhile effect, reproduce realistic feedback and revision mechanisms in fresh simulations and select a sample size on those grounds. Do not retrofit a new test to these 48 outcomes. No external peer review, real-data inference or Phase 05 work occurred.
