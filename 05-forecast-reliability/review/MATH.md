# Why these weights, and what would disprove the idea?

[Original definitions](../PREREGISTRATION.md) · [Numerical checks](design.py) · [Verification log](https://github.com/hsfhmmni/uniten-projects/actions/runs/50804877311/job/156787974495)

This explains the existing rule after registration. It adds no new forecasts, tuning or statistical comparisons.

## 1. Start with the decision

S repeats last year's month. G carries recent annual growth forward. A weight of zero gives S and one gives G. Write the combined forecast as F(w) = S + w(G − S). The aim is a smaller absolute miss.

If the two starting forecasts disagree by 100 gigawatt-hours (GWh), a 0.1 change in weight moves the forecast by 10 GWh. If they agree, learning a better weight cannot help. This makes the size of the disagreement important when assessing usefulness.

## 2. What the past-error term means

Let Ls and Lg be the sums of the absolute misses of S and G over the latest 12 observable target months. For a positive total define q = Ls/(Ls + Lg). When both losses are positive, q is the share given to G by normalising inverse absolute losses. If only one loss is zero, the formula gives all weight to the error-free method. Set q = 0.5 when both vanish.

Since B = 2q − 1, the registered past-error weight simplifies to

**wP = 0.5 + 0.25B = 0.5 × 0.5 + 0.5 × q.**

This takes half a step from equal weighting towards the observed inverse-loss share. Even a perfect recent run leaves at least a quarter of the weight on the other method. This guards against an extreme reaction to a short history. It does not optimise future loss.

## 3. Bounds, symmetry and a real limitation

For each annual movement magnitude compare it with its previous 24 values. Half credit for ties gives a rank R between zero and one. The signed score Z = 1 − 2R is bounded by −1 and +1. Under exchangeability the expected rank is one half by symmetry, including ties. Serial dependence and unusual periods can violate exchangeability. A rank neutralises units and limits the effect of a record movement. It also treats a mild record and an unprecedented shock alike.

Let ZY and ZI denote electricity and manufacturing scores. The electricity-only rule E adds 0.25 ZY to wP. The manufacturing rule M adds 0.125(ZY + ZI). Both remain in [0,1]. For the general symmetric rule 0.5 + aB + bZ with nonnegative coefficients, the worst-case bound requires a + b ≤ 0.5. Equal influence and use of the entire range imply a = b = 0.25. Equal influence and use of the entire range are assumptions. Many less responsive rules are possible.

The exact change is **wM − wE = (ZI − ZY)/8 = (RY − RI)/4**. One untied rank step in manufacturing changes the weight by 1/96. A large manufacturing movement reduces the growth share relative to E only when it ranks higher than the electricity movement. Their difference can be zero in a severe common contraction. A raw correlation of −0.704 between manufacturing magnitude and the historical advantage of G is therefore inadequate evidence for M. It says nothing directly about the two ranks' difference.

## 4. A ceiling on what can be gained

For observed use y, define L(w) = |y − F(w)|. By the reverse triangle inequality,

**|L(wE) − L(wM)| ≤ |G − S| × |RY − RI| / 4 ≤ |G − S| / 4.**

The mean of the first bound is an upper limit on average improvement. For example, with a 100 GWh spread and a rank gap of 0.20, the largest possible benefit or harm is 5 GWh. If an analyst needs a 10 GWh change to reconsider that month, this rule cannot produce it. These figures are illustrative. No measured industry tolerance is available.

M improves the result precisely when y lies on M's side of the midpoint of the two distinct predictions. A tie occurs at the midpoint or when the predictions coincide. Absolute loss targets a conditional median. If that median were known, its projection onto the interval between S and G would minimise conditional absolute loss within that interval. The registered rule neither estimates the median nor guarantees the optimum. See [research on combining forecasts under absolute loss](https://crawford.anu.edu.au/cama/content-centre/research/optimal-forecast-combination-mean-absolute-error-loss).

## 5. Separate a weaker response from new information

Let N be the registered neutral-manufacturing diagnostic with weight wP + 0.125 ZY. For every month,

**L(E) − L(M) = [L(E) − L(N)] + [L(N) − L(M)].**

The first term measures the gain from halving the electricity adjustment alone. The second measures the additional change from the signed manufacturing rank. If all improvement comes from the first term, there is no positive incremental gain from this manufacturing adjustment. Even a positive second term is evidence about this rule, not causation. N remains a diagnostic outside the test family.

## 6. Why the windows are provisional judgement calls

- Twelve errors give each calendar month one appearance. They can react sooner than a multi-year window but are vulnerable to one large miss.
- Twenty-four annual movements cover two cycles, trading rank resolution against the loss of earlier evaluation dates. They require 36 months of preceding levels. Overlapping changes are dependent.
- Three months reflects the original exploratory result and a planning timescale. The forecast deadline differs from the industry example in [the decision brief](INDUSTRY.md).
- The direction was learned during exploration. Strong, persistent industrial expansion could make the growth forecast more useful exactly when M suppresses it. Sudden household or weather shocks could affect electricity alone.

The checks enumerate 117,649 combinations of balance and ranks on a half-rank grid, then 27 invented triples of S, G and y per combination. They verify bounds, equal-rank identity, loss ceiling and decomposition in 3,176,523 cases. The algebra supplies the general argument. No grid was used to choose a coefficient.
