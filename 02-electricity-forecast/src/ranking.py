"""
ranking.py  -  STEP 10: rank every method on several criteria at once.

Run from the 02-electricity-forecast folder with:   python src/ranking.py
(report.py and removal.py must be run first)

The method (2TLFFDOSM) is explained in framework/fuzzy_ranking.py. Every rule
and weight is in section 10 of settings.py, fixed before this was first run.

The opinions are rule-based opinions defined by the author, not expert opinions.
To use real experts later, save one CSV (comma-separated values) file per expert
in data/raw/expert_opinions/<table>/<sector>/ and run this file again. <table> is
all_methods or ml_models, and <sector> is total, commercial or domestic. Their
ranking is then saved separately, in expert_ranking.csv.

It makes   output/tables/ranking_opinions.csv      every value, distance and opinion
           output/tables/ranking.csv               the main ranking
           output/tables/ranking_sensitivity.csv   the ranking under other settings
           output/tables/ranking_summary.csv       how often each method is first
           The same four files ending in _original, for the design without the
           new drivers.
"""

import sys                         # lets us point Python at the framework folder

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py
from models import MODELS

# The shared tools live at the top of the repository, for every project to use.
sys.path.insert(0, str(s.ROOT.parent / "framework"))
import fuzzy_ranking as fr

NAMES = [name for name, _, _ in s.OPINIONS]                    # the five phrases
GRADES = {name: (good, bad) for name, good, bad in s.OPINIONS}   # and their grades


def criteria_values(target, ending):
    """One row per method, one column per criterion, for one sector."""
    summary = pd.read_csv(s.TABLES / f"summary{ending}.csv").set_index(["target", "method"]).loc[target]
    useful = (pd.read_csv(s.TABLES / f"removal{ending}.csv")
              .set_index(["target", "model"]).loc[target, "usefulness"])
    return pd.DataFrame({
        "accuracy": summary["mape_pct"],                       # average miss, in %
        "seed_stability": summary["mape_sd_seeds"],            # spread across seeds
        "year_stability": summary["mape_range_years"],         # worst - best year
        "explanation_stability": summary["top3_shared_across_years"],   # 0 to 3
        "top_feature_usefulness": useful,                   # extra harm, in points
    }).loc[summary.index]                                      # keep the usual order


def weight_sets(table):
    """Every weight setting: the named ones, then each criterion doubled."""
    sets = dict(s.RANKING_WEIGHTS[table])                      # the three named ones
    if s.DOUBLE_ONE_CRITERION:
        names = s.RANKING_TABLES[table]
        for name, weights in zip(names, fr.double_one(len(names))):
            sets[f"double_{name}"] = weights
    return sets


def rank_design(ending):
    """Rank one design: opinions, main ranking and sensitivity checks."""
    opinions, rankings, experts = [], [], []                   # collect results
    for table, names in s.RANKING_TABLES.items():              # two tables
        rules = {name: s.CRITERIA[name] for name in names}     # the rules it needs
        for target in s.TARGETS:                               # three sectors
            values = criteria_values(target, ending)
            reference = values.loc[s.STABILITY_REFERENCE, "accuracy"]   # naive's MAPE
            if table == "ml_models":                           # only the ML rows
                values = values.loc[MODELS]
            values = values[names]
            for bands, scale in s.BAND_SCALES.items():         # three band widths
                far, phrases = fr.rule_based_opinions(
                    values, rules, s.BAND_LIMITS, NAMES, reference, scale)
                # Write down every step, so that each opinion can be checked.
                for method in values.index:
                    for name in names:
                        opinions.append({"table": table, "target": target, "bands": bands,
                                         "method": method, "criterion": name,
                                         "value": values.loc[method, name],
                                         "distance_pct": 100 * far.loc[method, name],
                                         "opinion": phrases.loc[method, name],
                                         "source": s.OPINION_LABEL})
                for setting, weights in weight_sets(table).items():
                    result = fr.rank([phrases], weights, GRADES, s.TOP_GRADE)
                    rankings.append(result.reset_index().assign(
                        table=table, target=target, bands=bands, weights=setting))
            # Real expert opinions, if anybody has saved some.
            folder = s.RAW / "expert_opinions" / table / target
            if folder.exists():
                people = fr.expert_opinions(folder, values.index, names, NAMES)
                result = fr.rank(list(people.values()), s.RANKING_WEIGHTS[table]["equal"],
                                 GRADES, s.TOP_GRADE)
                experts.append(result.reset_index().assign(
                    table=table, target=target, experts=len(people)))

    pd.DataFrame(opinions).round(5).to_csv(s.TABLES / f"ranking_opinions{ending}.csv", index=False)
    everything = pd.concat(rankings)[["table", "target", "bands", "weights", "method",
                                      "good", "bad", "score", "rank"]]
    everything.round(5).to_csv(s.TABLES / f"ranking_sensitivity{ending}.csv", index=False)
    main_one = everything[(everything["bands"] == "main") & (everything["weights"] == "equal")]
    main_one = main_one.drop(columns=["bands", "weights"])
    main_one.round(5).to_csv(s.TABLES / f"ranking{ending}.csv", index=False)
    if experts:
        pd.concat(experts).round(5).to_csv(s.TABLES / f"expert_ranking{ending}.csv", index=False)

    # Over all settings: how often is each method first, and what ranks does it get?
    summary = (everything.groupby(["table", "target", "method"], sort=False)["rank"]
               .agg(settings="count", times_first=lambda r: (r == 1).sum(),
                    best_rank="min", worst_rank="max").reset_index())
    summary.to_csv(s.TABLES / f"ranking_summary{ending}.csv", index=False)
    print(main_one.round(3).to_string(index=False))


def main():
    """Run step 10 from start to finish."""
    for design, ending in s.RANKED_DESIGNS.items():            # main, then the check
        print(f"\nDesign: {design}")
        rank_design(ending)


if __name__ == "__main__":     # true only when this file is run directly
    main()
