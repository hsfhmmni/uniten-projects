"""
ranking.py  -  STEP 9: rank every method on several criteria at once.

Run from the 03-ringgit-forecast folder with:   python src/ranking.py
(report.py and removal.py must be run first)

The method (2TLFFDOSM) is explained in framework/fuzzy_ranking.py. Every rule
and weight is in section 9 of settings.py, which was committed before this file
existed.

The opinions are rule-based opinions defined by the author, not expert opinions.
To use real experts later, save one CSV (comma-separated values) file per expert
in data/raw/expert_opinions/<table>/ and run this file again. <table> is
all_methods or ml_models. Their ranking is saved separately.

It makes   output/tables/ranking.csv               the main ranking, with the flag
           output/tables/ranking_opinions.csv      every value, distance and opinion
           output/tables/ranking_sensitivity.csv   the ranking under other settings
           output/tables/ranking_summary.csv       how often each method is first
           The same four files ending in _price_only, for the design without
           BNM's market indicators.
           output/tables/reference_lines.csv       the two methods not ranked
"""

import sys                         # lets us point Python at the framework folder

import pandas as pd                # the main library for working with tables

import settings as s               # our own choices, from settings.py
from models import MODELS
from report import load_predictions, shap_stability, yearly

# The shared tools live at the top of the repository, for every project to use.
sys.path.insert(0, str(s.ROOT.parent / "framework"))
import fuzzy_ranking as fr

NAMES = [name for name, _, _ in s.OPINIONS]                    # the five phrases
GRADES = {name: (good, bad) for name, good, bad in s.OPINIONS}   # and their grades


def criteria_values(design):
    """One row per method, one column per criterion."""
    scores = yearly(load_predictions(design))                  # per method, seed, year
    by_seed = scores.groupby(["method", "seed"])["balanced_accuracy"].mean()
    by_year = scores.groupby(["method", "year"])["balanced_accuracy"].mean().unstack()
    shap = pd.read_csv(s.TABLES / f"shap_importance{s.ending(design)}.csv")
    removal = pd.read_csv(s.TABLES / f"removal{s.ending(design)}.csv").set_index("model")
    return pd.DataFrame({
        "edge_over_chance": by_year.mean(axis=1) - s.CHANCE,   # points above a coin flip
        "seed_stability": by_seed.groupby("method").std().fillna(0),   # one seed: no spread
        "year_stability": by_year.max(axis=1) - by_year.min(axis=1),   # best - worst year
        "explanation_stability": shap_stability(shap).set_index("method")[
            "top3_shared_across_years"],                       # 0 to 3
        "top_feature_usefulness": removal["usefulness"],       # extra harm, in points
    })


def weight_sets(table):
    """Every weight setting: the named ones, then each criterion doubled."""
    sets = dict(s.RANKING_WEIGHTS[table])                      # the three named ones
    if s.DOUBLE_ONE_CRITERION:
        names = s.RANKING_TABLES[table]
        for name, weights in zip(names, fr.double_one(len(names))):
            sets[f"double_{name}"] = weights
    return sets


def rank_design(design):
    """Rank one design: opinions, main ranking and sensitivity checks."""
    values = criteria_values(design)
    if design == s.RANKING_DESIGN:                             # the same in both designs
        values.loc[s.NOT_RANKED, s.RANKING_TABLES["all_methods"]].rename_axis("method").round(
            5).to_csv(s.TABLES / "reference_lines.csv")
    ranked = values.drop(index=s.NOT_RANKED)                   # the no-skill methods go
    # The warning flag. It is shown next to the rank, and never changes a score.
    flag = {m: s.NO_SKILL_FLAG if edge <= 0 else ""
            for m, edge in ranked["edge_over_chance"].items()}
    opinions, rankings, experts = [], [], []                   # collect results
    for table, names in s.RANKING_TABLES.items():              # two tables
        rules = {name: s.CRITERIA[name] for name in names}     # the rules it needs
        part = (ranked.loc[MODELS] if table == "ml_models" else ranked)[names]
        for bands, scale in s.BAND_SCALES.items():             # three band widths
            far, phrases = fr.rule_based_opinions(part, rules, s.BAND_LIMITS, NAMES,
                                                  s.CHANCE, scale)
            # Write down every step, so that each opinion can be checked.
            for method in part.index:
                for name in names:
                    opinions.append({"table": table, "bands": bands, "method": method,
                                     "criterion": name, "value": part.loc[method, name],
                                     "distance_pct": 100 * far.loc[method, name],
                                     "opinion": phrases.loc[method, name],
                                     "source": s.OPINION_LABEL})
            for setting, weights in weight_sets(table).items():
                result = fr.rank([phrases], weights, GRADES, s.TOP_GRADE)
                rankings.append(result.reset_index().assign(
                    table=table, bands=bands, weights=setting))
        # Real expert opinions, if anybody has saved some.
        folder = s.RAW / "expert_opinions" / table
        if design == s.RANKING_DESIGN and folder.exists():
            people = fr.expert_opinions(folder, part.index, names, NAMES)
            result = fr.rank(list(people.values()), s.RANKING_WEIGHTS[table]["equal"],
                             GRADES, s.TOP_GRADE)
            experts.append(result.reset_index().assign(table=table, experts=len(people)))

    ending = s.ending(design)                                  # for the file names
    pd.DataFrame(opinions).round(5).to_csv(s.TABLES / f"ranking_opinions{ending}.csv", index=False)
    everything = pd.concat(rankings)
    everything["flag"] = everything["method"].map(flag)
    everything = everything[["table", "bands", "weights", "method", "good", "bad", "score",
                             "rank", "flag"]]
    everything.round(5).to_csv(s.TABLES / f"ranking_sensitivity{ending}.csv", index=False)
    main_one = everything[(everything["bands"] == "main") & (everything["weights"] == "equal")]
    main_one = main_one.drop(columns=["bands", "weights"])
    main_one.round(5).to_csv(s.TABLES / f"ranking{ending}.csv", index=False)
    if experts:
        pd.concat(experts).round(5).to_csv(s.TABLES / "expert_ranking.csv", index=False)

    # Over all settings: how often is each method first, and what ranks does it get?
    summary = (everything.groupby(["table", "method"], sort=False)["rank"]
               .agg(settings="count", times_first=lambda r: (r == 1).sum(),
                    best_rank="min", worst_rank="max").reset_index())
    summary["flag"] = summary["method"].map(flag)
    summary.to_csv(s.TABLES / f"ranking_summary{ending}.csv", index=False)
    print(f"\nDesign: {design}\n{main_one.round(3).to_string(index=False)}")


def main():
    """Run step 9 from start to finish."""
    for design in (s.RANKING_DESIGN, s.RANKING_CHECK_DESIGN):  # main, then the check
        rank_design(design)


if __name__ == "__main__":     # true only when this file is run directly
    main()
