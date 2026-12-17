"""
compare.py  -  STEP 9: horizons, the value of the new drivers, and the
Diebold-Mariano significance test.

Run from the 02-electricity-forecast folder with:   python src/compare.py
(report.py must be run first)

It makes   output/tables/horizons.csv          the error 1, 3 and 12 months ahead
           output/tables/diebold_mariano.csv   is each difference more than luck?
           output/tables/drivers_value.csv     the error with and without the drivers
           output/tables/driver_verdicts.csv   each driver alone, against shuffled copies

The significance test itself is explained in framework/significance.py.
"""

import sys                         # lets us point Python at the framework folder

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py
from models import BASELINES, MODELS
from report import METHODS, compare, load_errors

# The shared tools live at the top of the repository, for every project to use.
sys.path.insert(0, str(s.ROOT.parent / "framework"))
from significance import diebold_mariano, holm


def load_horizons():
    """Read the 1, 3 and 12 month forecasts and work out every miss."""
    table = pd.read_csv(s.TABLES / "horizon_forecasts.csv", parse_dates=["date"])
    table["miss"] = (table["forecast"] - table["actual"]).abs()      # in MKWh
    table["miss_pct"] = 100 * table["miss"] / table["actual"]        # in %
    return table


def make_horizons(table):
    """One row per sector, method and horizon. MAPE is the average miss in %."""
    keys = ["target", "horizon", "method"]
    by_year = (table.groupby([*keys, table["date"].dt.year])["miss_pct"].mean()
               .unstack().add_prefix("mape_"))                 # one column per year
    result = by_year.assign(mape_pct=by_year.mean(axis=1),     # the three-year average
                            mae_mkwh=table.groupby(keys)["miss"].mean())
    order = pd.MultiIndex.from_product([s.TARGETS, s.HORIZONS, METHODS], names=keys)
    return result.reindex(order).reset_index()                 # simple ones first


def make_significance(table):
    """The Diebold-Mariano test for every pair, sector and horizon."""
    # One miss per month: the average over the five seeds.
    miss = table.groupby(["target", "horizon", "method", "date"])["miss"].mean()
    rows = []                                                  # collects results
    for horizon in s.HORIZONS:
        family = []                                            # tests of one horizon
        for target in s.TARGETS:
            for method in METHODS:
                for against in s.SIGNIFICANCE_AGAINST:
                    if method == against:                      # itself? skip it
                        continue
                    result = diebold_mariano(miss[target, horizon, method],
                                             miss[target, horizon, against], horizon)
                    family.append({"target": target, "horizon": horizon, "method": method,
                                   "against": against, "mae_difference": result.difference,
                                   "statistic": result.statistic, "p_value": result.p_value})
        family = pd.DataFrame(family)
        # Many tests give many chances for luck, so also show the stricter value.
        family["p_holm"] = holm(family["p_value"])
        rows.append(family)
    table = pd.concat(rows)
    better = table["mae_difference"] < 0                       # smaller misses
    table["verdict"] = "no clear difference"
    clear = table["p_holm"] < s.SIGNIFICANCE_LEVEL
    table.loc[clear & better, "verdict"] = "significantly better"
    table.loc[clear & ~better, "verdict"] = "significantly worse"
    table.loc[table["p_value"].isna(), "verdict"] = "cannot be calculated"
    return table


def make_drivers_value(errors):
    """Each model WITH the new drivers against the same model WITHOUT them."""
    fakes = pd.read_csv(s.TABLES / "driver_placebos.csv")      # shuffled drivers
    pairs = [("main", "original"), ("predict_change", "original_predict_change"),
             # Not a real forecast: how much would perfect weather add to "main"?
             ("perfect_weather", "main")]
    rows = []                                                  # collects results
    for with_it, without_it in pairs:
        for target in s.TARGETS:
            for model in MODELS:
                # Label the two versions as two "methods", then reuse compare().
                part = errors[(errors["target"] == target) & (errors["method"] == model)
                              & errors["variant"].isin([with_it, without_it])]
                part = part.assign(method=part["variant"])
                result = compare(part, target, with_it, without_it)
                mae = part.groupby("variant")["miss"].mean()   # MAE of both versions
                row = {"with": with_it, "without": without_it, "target": target,
                       "model": model, "mae_with": mae[with_it], "mae_without": mae[without_it],
                       "saving_pct": result["saving_pct"], "saving_low_mkwh": result["low"],
                       "saving_high_mkwh": result["high"], "years_better": result["years_better"],
                       "meaningful": result["meaningful"]}
                tries = fakes[(fakes["design"] == with_it) & (fakes["target"] == target)
                              & (fakes["model"] == model)].groupby("copy")["mae"].mean()
                if len(tries):                                 # none for perfect weather
                    row["mae_shuffled"] = tries.median()       # the middle try
                    row["shuffled_as_good"] = int((tries <= mae[with_it]).sum())
                rows.append(row)
    return pd.DataFrame(rows)


def make_driver_verdicts():
    """Each driver added alone: did it help more than its shuffled copies?"""
    tests = pd.read_csv(s.TABLES / "driver_tests.csv")
    keys = ["design", "target", "model"]
    without = tests[tests["added"] == "nothing"].set_index([*keys, "test_year"])["mae"]
    tests = tests[tests["added"] != "nothing"].set_index([*keys, "test_year"])
    # Percentage change in the error. Below zero means the driver helped.
    tests["change"] = 100 * (tests["mae"] / without.reindex(tests.index) - 1)
    wide = tests.reset_index().pivot_table(index=[*keys, "added", "copy"],
                                           columns="test_year", values="change")
    rows = []                                                  # collects results
    for key, part in wide.groupby(level=[*keys, "added"]):
        part = part.droplevel([*keys, "added"])                # one row per copy
        real, fake = part.loc[0], part.drop(index=0).mean(axis=1)   # copy 0 is real
        as_good = int((fake <= real.mean()).sum())             # fakes that matched it
        rows.append({**dict(zip([*keys, "added"], key)),
                     **{f"change_{year}": real[year] for year in s.TEST_YEARS},
                     "change_mean": real.mean(), "years_helped": int((real < 0).sum()),
                     "shuffled_as_good": as_good,
                     # The same rule as for the economic indicators: it must help
                     # every year, and at most 5% of the fakes may match it.
                     "genuine_help": bool((real < 0).all() and as_good / len(fake) <= 0.05)})
    return pd.DataFrame(rows)


def main():
    """Run step 9 from start to finish."""
    horizons = load_horizons()                                 # every miss
    make_horizons(horizons).round(5).to_csv(s.TABLES / "horizons.csv", index=False)
    tests = make_significance(horizons)
    tests.round(5).to_csv(s.TABLES / "diebold_mariano.csv", index=False)
    value = make_drivers_value(load_errors())
    value.round(3).to_csv(s.TABLES / "drivers_value.csv", index=False)
    verdicts = make_driver_verdicts()
    verdicts.round(3).to_csv(s.TABLES / "driver_verdicts.csv", index=False)
    print(tests["verdict"].groupby([tests["horizon"], tests["against"]]).value_counts().to_string())
    print(f"Drivers that genuinely helped: {verdicts['genuine_help'].sum()} of {len(verdicts)} tests")


if __name__ == "__main__":     # true only when this file is run directly
    main()
