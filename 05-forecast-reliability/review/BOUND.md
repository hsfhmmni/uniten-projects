# A finite-sample alternative for a different research question

**Investigation only.** [Method v1.1](../METHOD_V1_1.md) still governs the study. This derivation applies to one primary comparison at a fixed end date. It builds on [sequential forecaster comparisons](https://arxiv.org/abs/2110.00115) and [conditional Hoeffding bounds](https://chihaozhang.com/teaching/SP2023/notes/lec7.pdf#page=8). The specific argument below needs independent review.

## Quantity being estimated

At month-end t let Fₜ represent all information then available, including both forecasts Eₜ and Mₜ. For the first-release target Yₜ three months ahead define

- Dₜ = |Yₜ − Eₜ| − |Yₜ − Mₜ|, the observed saving in gigawatt-hours.
- gₜ = |Eₜ − Mₜ|, known at issue time. By the reverse triangle inequality, −gₜ ≤ Dₜ ≤ gₜ for every possible outcome.
- μₜ = E[Dₜ given Fₜ]. The target is the average of these 48 conditional expectations along the realised information history. It may itself be random. It concerns those decisions and says nothing directly about future regimes or a constant population mean.

Suppose the information sets are nested and Dₜ is always known by Fₜ₊ₖ for a **fixed, guaranteed** K. A three-month target with exactly two additional months of reporting delay suggests K = 5. Check actual release cutoffs including time of day. An observed maximum or a typical delay cannot establish this assumption.

## Argument

Let Xₜ = Dₜ − μₜ. Its conditional mean is zero and its conditional range has width at most 2gₜ. For any fixed positive λ in inverse gigawatt-hours, conditional Hoeffding gives

    E[exp(λXₜ − λ²gₜ²/2) given Fₜ] ≤ 1.

Split origins into K groups by their remainder modulo K. Within a group, earlier factors are known at the next issue time. Iterated conditioning bounds the expectation of each group product by one. Hölder's inequality with K equal exponents therefore bounds the expected geometric mean of all K products by one, allowing arbitrary dependence between groups. With V = Σgₜ² this gives

    E exp((λΣXₜ − λ²V/2)/K) ≤ 1.

Apply Markov's inequality in each direction with tail probability 0.025, then the union bound. A fixed-end 95% interval for the average μₜ is the observed average Dₜ plus or minus

    h = [K log(40)/λ + λV/2] / 48.

Intersect with [−average gₜ, +average gₜ]. If every gap is zero the target is exactly zero. Coverage is over repeated histories, without conditioning on the final sequence of gaps. No independence, stationarity or Gaussian assumption is required. Multiple comparisons, interim decisions and tuning λ after observing gaps are outside the guarantee.

## What would be required

Choose a positive reference scale s in advance using separate development information. Set λ = √(2K log(40)/48) / s. With constant gap g and s = g, the half-width is g√(2K log(40)/48). A factor-of-two error in either direction multiplies this width by 1.25. Variable gaps can increase width relative to the average gap. The best possible width within this formula uses the root mean square gap, which is unknown in advance. Even this optimistic width cannot exclude zero if K ≥ 7 at 48 origins, since the absolute mean saving cannot exceed the average gap.

For a concrete scale, if all gaps were 100 gigawatt-hours and K = 5, even ideal tuning would require an observed mean saving above 87.67 gigawatt-hours to exclude zero in favour of M. This is an illustration, independent of project measurements.

A defensible upper bound on reporting delay is unverified. Simply suppressing late observations or selecting K after follow-up would not justify the proof. An alternative future study could define a deadline-specific outcome in advance, assigning a fixed value to late reports, but that changes the estimand and requires explicit scientific justification. Do not apply this shortcut here.

A publication would need to state the estimand, information set, deterministic feedback guarantee, tuning source, missingness treatment, planned sample size and external mathematical review. Do not use this interval as a second chance after seeing an unfavourable result.
