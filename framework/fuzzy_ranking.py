"""
fuzzy_ranking.py  -  ranks methods on several criteria at once.

Any project in this repository can use it. It knows nothing about electricity
or the ringgit: it only needs a table of numbers and the rules to judge them.

The method is 2TLFFDOSM, the 2-Tuple Linguistic Fermatean Fuzzy Decision by
Opinion Score Method, from:
    Shayea et al. (2024), International Journal of Computational Intelligence
    Systems 17:151, https://doi.org/10.1007/s44196-024-00543-3
tests/test_fuzzy_ranking.py checks that this file reproduces that paper's
published scores.

The idea in four steps
  1. Distance:  how far is each method from the ideal value of a criterion?
  2. Opinion:   turn the distance into one of five phrases.
  3. Grades:    each phrase stands for two grades out of 6, "good" and "bad".
  4. Score:     combine all the grades into one number. The highest wins.

Words used in this file
  Criterion = one thing we judge, such as accuracy
  Weight    = how much a criterion counts. The weights add up to 1
  Fuzzy     = using "fairly good" instead of only "good" or "bad"
  Fermatean = the grades are cubed (power 3) when they are combined
  2-tuple   = a grade written as the nearest whole number plus what is left
              over, for example 4.49 is (4, +0.49). It is the same number.
"""

import math                        # prod() multiplies a whole list of numbers

import pandas as pd                # the main library for working with tables


# ------------------------------------------------------- 1. FROM NUMBERS TO OPINIONS
def distances(values, rule, reference=None):
    """How far each method is from the ideal value. 0 means ideal.

    values:    one number per method, for one criterion
    rule:      a small dictionary from settings.py, such as
               {"distance": "above_lowest"}
    reference: the number to divide by, only for the two "share_of" rules: the
               simple method's error, or the score of a coin flip
    """
    kind = rule["distance"]                            # which rule to use
    if kind == "above_lowest":                         # lower is better
        return (values - values.min()) / values.min()
    if kind in ("share_of_naive", "share_of_chance"):  # 0 is ideal
        return values / reference
    if kind == "below_ceiling":                        # a known maximum is ideal
        return (rule["ceiling"] - values) / rule["ceiling"]
    if kind == "below_highest":                        # higher is better
        if values.max() <= 0:                          # nobody did well at all
            return values * 0 + math.inf               # so all are far away
        return (values.max() - values) / values.max()
    raise ValueError(f"Unknown distance rule: {kind}")  # catches a typing mistake


def to_opinion(distance, limits, names, scale=1.0):
    """Turn one distance into a phrase. A value on a limit gets the better one."""
    for limit, name in zip(limits, names):             # best phrase first
        # round() stops tiny computer errors from deciding a borderline case:
        # (3 - 1.8) / 3 should be exactly 0.4, but is stored as 0.39999...
        if round(distance, 9) <= round(limit * scale, 9):
            return name
    return names[-1]                                   # further than every limit


def rule_based_opinions(table, criteria, limits, names, reference=None, scale=1.0):
    """Turn a whole table of numbers into phrases, one criterion at a time.

    These are rule-based opinions defined by the author, not expert opinions.
    """
    far = pd.DataFrame({c: distances(table[c], rule, reference)
                        for c, rule in criteria.items()})
    return far, far.map(lambda d: to_opinion(d, limits, names, scale))


def expert_opinions(folder, methods, criteria, names):
    """Read real expert opinions: one CSV (comma-separated values) file each.

    Each file needs a column called "method" and one column per criterion. Each
    cell holds one of the five phrases. Returns {file name: table}.
    """
    opinions = {}                                      # one table per expert
    for path in sorted(folder.glob("*.csv")):
        table = pd.read_csv(path).set_index("method")
        # Stop if a row, a column or a phrase is missing or misspelt.
        missing = [m for m in methods if m not in table.index]
        missing += [c for c in criteria if c not in table.columns]
        if missing:
            raise ValueError(f"{path.name}: missing {missing}")
        table = table.loc[list(methods), list(criteria)]   # same order as ours
        wrong = set(table.to_numpy().ravel()) - set(names)
        if wrong:
            raise ValueError(f"{path.name}: unknown opinions {wrong}")
        opinions[path.stem] = table
    return opinions


# --------------------------------------------------------- 2. FROM OPINIONS TO A SCORE
def combine(grades, weights, top):
    """Merge several (good, bad) grades into one pair. Equation 14 of the paper."""
    if not math.isclose(sum(weights), 1):              # the rule needs this
        raise ValueError("The weights must add up to 1")
    # Good: 1 minus the cube of each grade, multiplied together, then undone.
    left = math.prod((1 - (good / top) ** 3) ** w for (good, _), w in zip(grades, weights))
    # Bad: the grades multiplied together. One small "bad" pulls it down a lot.
    bad = math.prod((bad / top) ** w for (_, bad), w in zip(grades, weights))
    return (1 - left) ** (1 / 3), bad                  # both between 0 and 1


def score(good, bad):
    """One number per method. 2 is perfect, 1 is neutral and 0 is the worst.

    Equation 15 of the paper also multiplies by half of the top grade, but its
    published scores do not, so this follows the published scores. The order
    of the methods is the same either way.
    """
    return 1 + good ** 3 - bad ** 3


def rank(opinion_tables, weights, grades, top):
    """Score and rank every method. Equal scores share a rank.

    opinion_tables: a list with one table per expert (or one rule-based table).
                    Several experts are merged with equal say, as in the paper.
    grades:         {phrase: (good, bad)}
    """
    rows = []                                          # collects the results
    share = 1 / len(opinion_tables)                    # each expert's say
    for method in opinion_tables[0].index:
        every_grade, every_weight = [], []             # for all the experts
        for table in opinion_tables:
            every_grade += [grades[phrase] for phrase in table.loc[method]]
            every_weight += [w * share for w in weights]
        good, bad = combine(every_grade, every_weight, top)
        rows.append({"method": method, "good": good * top, "bad": bad * top,
                     "score": score(good, bad)})
    result = pd.DataFrame(rows).set_index("method")
    # Round before ranking, so that equal scores are treated as equal. "min"
    # gives ties the same, better rank: 1, 2, 2, 4.
    result["rank"] = result["score"].round(9).rank(ascending=False, method="min").astype(int)
    return result


# ------------------------------------------------------------- 3. SENSITIVITY CHECKS
def double_one(count):
    """Weight sets where each criterion in turn counts twice as much.

    This is the check used by Shayea et al. (2025), Mesopotamian Journal of Big
    Data, https://doi.org/10.58496/MJBD/2025/027
    """
    part = 1 / (count + 1)                             # the size of one share
    return [[2 * part if i == chosen else part for i in range(count)]
            for chosen in range(count)]
