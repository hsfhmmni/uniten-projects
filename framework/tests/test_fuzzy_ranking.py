"""
test_fuzzy_ranking.py  -  checks the ranking against the published paper.

Run from the repository's main folder with:
    python framework/tests/test_fuzzy_ranking.py

The strongest check possible: take the three experts' opinions printed in
Table 6 of Shayea et al. (2024), run our code, and compare the answers with the
scores printed in Tables 7 and 8 of the same paper.
https://doi.org/10.1007/s44196-024-00543-3
"""

import sys                         # lets us point Python at the framework folder
import tempfile                    # makes a folder that deletes itself
from pathlib import Path           # handles folder paths

import pandas as pd                # the main library for working with tables

# Let Python find fuzzy_ranking.py.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fuzzy_ranking as fr         # the file being tested

# The five phrases, shortened as in the paper, with their grades (Table 3).
GRADES = {"N.D": (5, 1), "M.Dif": (4, 2), "M.Dis": (3, 3), "SV": (2, 4), "CS": (1, 5)}
MODELS = ["kNN", "DT", "SVM", "SGD", "RF", "NN", "NB", "LR"]

# Table 6: one line per model, 18 opinions each (9 criteria, two conditions).
TABLE_6 = [
    """
    N.D N.D M.Dif CS CS CS CS SV SV N.D M.Dif CS CS CS M.Dis CS M.Dis M.Dif
    M.Dif N.D M.Dis SV SV SV SV SV M.Dis M.Dif N.D CS CS CS SV CS SV SV
    M.Dif M.Dif N.D N.D N.D N.D N.D N.D N.D M.Dif M.Dif CS CS CS SV SV N.D SV
    N.D N.D CS CS CS CS CS CS SV N.D N.D CS CS CS SV SV CS CS
    N.D M.Dif N.D M.Dif M.Dif M.Dif M.Dif M.Dif M.Dif N.D M.Dif CS SV SV M.Dis M.Dif N.D SV
    CS M.Dif N.D SV M.Dis M.Dis M.Dif N.D M.Dif CS N.D SV M.Dis M.Dis M.Dif M.Dis N.D M.Dis
    N.D N.D M.Dif CS CS CS CS M.Dis SV N.D M.Dif N.D M.Dis M.Dis M.Dis M.Dis N.D SV
    N.D N.D N.D SV M.Dis M.Dis M.Dis M.Dif M.Dis M.Dif M.Dif M.Dif N.D N.D N.D N.D N.D N.D
    """,
    """
    M.Dif M.Dis M.Dis CS SV SV SV M.Dif M.Dif M.Dif SV SV CS CS M.Dis CS M.Dif N.D
    M.Dis N.D M.Dif M.Dis M.Dis M.Dis M.Dis M.Dis M.Dif SV N.D M.Dis SV SV SV SV M.Dis SV
    M.Dis M.Dif N.D N.D N.D N.D N.D N.D N.D SV M.Dis CS M.Dis M.Dis SV SV N.D M.Dis
    M.Dif N.D SV CS SV SV SV CS M.Dif M.Dif M.Dif SV SV SV SV SV SV CS
    M.Dif M.Dif N.D N.D N.D M.Dif M.Dif N.D N.D M.Dif SV SV M.Dis M.Dis M.Dis M.Dis M.Dif M.Dis
    SV M.Dif N.D M.Dif M.Dif M.Dif M.Dif N.D N.D CS M.Dif M.Dis M.Dif M.Dif M.Dis M.Dis M.Dif M.Dis
    N.D N.D M.Dif CS SV SV SV M.Dif M.Dis N.D SV N.D M.Dif M.Dif M.Dis M.Dis M.Dif M.Dis
    M.Dif N.D N.D M.Dif M.Dif M.Dis SV N.D M.Dif M.Dis M.Dis M.Dif N.D N.D N.D N.D M.Dif M.Dif
    """,
    """
    SV M.Dis SV CS CS CS CS M.Dif N.D M.Dif SV M.Dif M.Dis CS SV SV M.Dis M.Dis
    N.D M.Dis M.Dis SV SV SV M.Dis M.Dis CS M.Dis M.Dif M.Dis M.Dis M.Dis M.Dis M.Dis M.Dif M.Dif
    M.Dif M.Dif SV M.Dis M.Dis M.Dis M.Dis M.Dif CS M.Dis M.Dis N.D N.D M.Dif N.D N.D N.D M.Dif
    SV M.Dif SV M.Dis M.Dis M.Dis M.Dis SV CS M.Dif M.Dif SV SV M.Dis SV SV M.Dis M.Dis
    SV M.Dis M.Dis M.Dif M.Dif M.Dif N.D M.Dif CS N.D N.D M.Dif M.Dif N.D M.Dif M.Dif M.Dis N.D
    CS N.D M.Dif N.D N.D N.D M.Dif N.D SV CS M.Dis M.Dif M.Dif M.Dif M.Dif M.Dif M.Dis M.Dif
    SV M.Dis M.Dif M.Dif M.Dif M.Dif M.Dif M.Dif CS M.Dif M.Dif M.Dis SV CS SV SV M.Dif M.Dis
    M.Dis M.Dif N.D M.Dif M.Dif M.Dif M.Dif M.Dif M.Dis M.Dif M.Dif M.Dif M.Dis M.Dif M.Dis M.Dis M.Dif M.Dif
    """,
]
# Table 7: the published score of each model, for each expert.
TABLE_7 = [
    [1.0723, 0.9982, 1.3417, 1.0052, 1.2762, 1.2136, 1.2073, 1.3992],
    [1.0316, 1.0860, 1.3267, 0.9718, 1.2920, 1.2517, 1.2231, 1.3691],
    [0.9723, 1.0640, 1.2785, 0.9624, 1.3103, 1.3026, 1.0891, 1.2271],
]
# Table 8: the published score and rank after merging the three experts.
TABLE_8 = [1.0267, 1.0519, 1.3162, 0.9805, 1.2930, 1.2575, 1.1763, 1.3370]
TABLE_8_RANKS = [7, 6, 2, 8, 3, 4, 5, 1]


def opinions(text):
    """Turn one block of Table 6 into a table."""
    return pd.DataFrame([line.split() for line in text.strip().splitlines()], index=MODELS)


def test_published_scores():
    """Our scores must match all 24 expert scores, to the printed 4 decimals."""
    for text, published in zip(TABLE_6, TABLE_7):
        ours = fr.rank([opinions(text)], [1 / 18] * 18, GRADES, top=6)["score"]
        for model, a, b in zip(MODELS, ours, published):
            assert abs(a - b) < 0.0001, (model, a, b)


def test_published_group():
    """Merging the three experts must give the 8 published scores and ranks."""
    result = fr.rank([opinions(t) for t in TABLE_6], [1 / 18] * 18, GRADES, top=6)
    for model, a, b in zip(MODELS, result["score"], TABLE_8):
        assert abs(a - b) < 0.0001, (model, a, b)
    assert result["rank"].tolist() == TABLE_8_RANKS


LIMITS, NAMES = [0.05, 0.10, 0.20, 0.40], list(GRADES)   # the widening bands


def test_worked_example():
    """The example in EXPLAINED.md: three models and three criteria."""
    table = pd.DataFrame({"accuracy": [4.0, 4.3, 5.0], "seeds": [0.20, 0.06, 0.03],
                          "top3": [2.5, 2.3, 1.8]}, index=list("ABC"))
    rules = {"accuracy": {"distance": "above_lowest"},
             "seeds": {"distance": "share_of_naive"},
             "top3": {"distance": "below_ceiling", "ceiling": 3}}
    _, phrases = fr.rule_based_opinions(table, rules, LIMITS, NAMES, reference=4.0)
    assert phrases.loc["A"].tolist() == ["N.D", "N.D", "M.Dis"]
    assert phrases.loc["B"].tolist() == ["M.Dif", "N.D", "SV"]
    assert phrases.loc["C"].tolist() == ["SV", "N.D", "SV"]   # 40% is on the limit
    result = fr.rank([phrases], [1 / 3] * 3, GRADES, top=6)
    assert result["score"].round(3).tolist() == [1.449, 1.305, 1.195]
    assert result["rank"].tolist() == [1, 2, 3]


def test_borders_and_special_cases():
    """Limits, ties, the "nobody scores above 0" rule and the doubled weights."""
    assert fr.to_opinion(0.05, LIMITS, NAMES) == "N.D"        # exactly on a limit
    assert fr.to_opinion(0.0501, LIMITS, NAMES) == "M.Dif"    # just above it
    assert fr.to_opinion(0.08, LIMITS, NAMES, scale=2) == "N.D"    # wider bands
    assert fr.to_opinion(0.41, LIMITS, NAMES) == "CS"         # past every limit
    # If no model scores above 0, every model is as far away as possible.
    far = fr.distances(pd.Series([-1.0, 0.0]), {"distance": "below_highest"})
    assert all(fr.to_opinion(d, LIMITS, NAMES) == "CS" for d in far)
    # A method exactly at chance (edge 0) is 100% away, and below it even more.
    far = fr.distances(pd.Series([4.0, 0.0, -2.0]), {"distance": "below_highest"})
    assert far.tolist() == [0.0, 1.0, 1.5]
    # Both "share of" rules divide by the number they are given.
    assert fr.distances(pd.Series([5.0]), {"distance": "share_of_chance"}, 50).iloc[0] == 0.1
    # Identical opinions must share a rank.
    same = pd.DataFrame([["N.D"], ["SV"], ["SV"], ["CS"]], index=list("ABCD"))
    assert fr.rank([same], [1.0], GRADES, top=6)["rank"].tolist() == [1, 2, 2, 4]
    for weights in fr.double_one(5):                          # they still add to 1
        assert abs(sum(weights) - 1) < 1e-12 and max(weights) == 2 * min(weights)


def test_expert_files():
    """Real expert files can be read, and a spelling mistake is caught."""
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "expert_1.csv").write_text("method,speed\nB,SV\nA,N.D\n")
        read = fr.expert_opinions(folder, ["A", "B"], ["speed"], NAMES)
        assert read["expert_1"]["speed"].tolist() == ["N.D", "SV"]   # reordered
        (folder / "expert_2.csv").write_text("method,speed\nA,Good\nB,SV\n")
        try:
            fr.expert_opinions(folder, ["A", "B"], ["speed"], NAMES)
        except ValueError:                                    # this is what we want
            return
        raise AssertionError("a misspelt opinion was not noticed")


if __name__ == "__main__":     # true only when this file is run directly
    for test in (test_published_scores, test_published_group, test_worked_example,
                 test_borders_and_special_cases, test_expert_files):
        test()                                     # stops with an error if it fails
        print(f"passed: {test.__name__}")
