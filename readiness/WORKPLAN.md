# Electricity data readiness review

Scope starts at 67b160340bad46209c90cdf60991124ee3cd2e92. This audit builds no new forecast and selects no weights. Existing 2018–2024 results and the exploratory historical comparisons have already been seen.

1. Verify monthly calendar coverage, units, component identity and consistency with archived electricity and manufacturing series to December 2024. For newer records report only coverage, missingness and structural checks. Never print future measurements, compute future errors or train on new dates. Record source file hashes and download headers.
2. Reproduce the two existing rules three months ahead. Compare 2020–2022 and 2023–2024 absolute errors under delays of two, three and four months. Inspect extreme errors, leave-one-year-out sensitivity and the association of the size of manufacturing growth with loss differences. Check dependence using a descriptive moving-block bootstrap within each period (6 and 12 months, 10000 draws, fixed seed). These checks are exploratory. Do not use them as confirmatory tests.
3. Audit historical data definitions and previous exposure. Separate retrospective extension from genuinely prospective evaluation. Check overlap with adaptive forecasting and economic indicator research before drawing conclusions.
4. Report limitations and stop before designing or fitting a new model. Do not merge this review into main.
