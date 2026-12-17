"""
test_shared_data.py  -  checks that projects 1 and 2 use the same electricity data.

Run from the 02-electricity-forecast folder with:   python tests/test_shared_data.py

Project 1 owns the electricity data. This project's results were made from the
table data/clean/monthly.csv. If project 1's data is ever revised, this test
fails, which means: these results are out of date, so run src/run_all.py again.
"""

import sys                         # lets us point Python at the src folder
from pathlib import Path           # handles folder paths

# Let Python find the files in src/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pandas as pd                             # tables

import settings as s                            # our choices
from load_clean import read_electricity         # reads project 1's file

# This project's column name -> project 1's category name.
PAIRS = {"total": "local", "commercial": "local_commercial",
         "domestic": "local_domestic"}


def test_same_numbers():
    """Every monthly value must be exactly the same in both projects."""
    ours = pd.read_csv(s.CLEAN / "monthly.csv", index_col="date",
                       parse_dates=True, float_precision="round_trip")
    theirs = read_electricity().pivot(index="date", columns="category", values="value")
    assert list(ours.index) == list(theirs.index), "the months are different"
    for mine, name in PAIRS.items():            # one column at a time
        different = ours.index[ours[mine] != theirs[name]]
        assert different.empty, (
            f"{mine}: {len(different)} month(s) differ from project 1, starting with "
            f"{different[0]:%B %Y}. Project 2's results are out of date: run "
            "src/run_all.py and compare the new results with the old ones.")


def test_no_second_copy():
    """There must be no private copy of the electricity file in this project."""
    copies = list(s.RAW.glob("electricity*"))
    assert not copies, f"delete the second copy: {copies}"


if __name__ == "__main__":     # true only when this file is run directly
    for test in (test_same_numbers, test_no_second_copy):
        test()                                  # stops with an error if it fails
        print(f"passed: {test.__name__}", flush=True)
