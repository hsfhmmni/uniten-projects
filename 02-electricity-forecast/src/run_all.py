"""
run_all.py  -  runs the whole project in the right order with one command.

Run from the 02-electricity-forecast folder with:   python src/run_all.py
"""

import subprocess                  # lets one program start another
import sys                         # tells us which Python is running
from pathlib import Path           # handles folder paths

ROOT = Path(__file__).resolve().parent.parent  # the 02-electricity-forecast folder

STEPS = [
    "src/load_clean.py",           # step 1: read and check the data
    "tests/test_shared_data.py",   # check the electricity data matches project 1
    "src/drivers.py",              # step 2: temperature, working days, Ramadan
    "../framework/tests/test_fuzzy_ranking.py",   # check the shared ranking tool
    "../framework/tests/test_significance.py",    # check the shared luck test
    "tests/test_leakage.py",       # steps 3-4: check that nothing sees the future
    "src/walk_forward.py",         # step 5: train and test every method
    "src/explain.py",              # step 6: SHAP explanations
    "src/removal.py",              # step 7: do the top features really help?
    "src/report.py",               # step 8: tables and charts
    "src/compare.py",              # step 9: horizons, drivers and significance
    "src/ranking.py",              # step 10: rank every method
    "src/build_page.py",           # step 11: the web page
]

for step in STEPS:                             # one after another
    print(f"\n===== {step}", flush=True)       # show which step is running
    # check=True stops everything if a step fails, so errors cannot hide.
    subprocess.run([sys.executable, str(ROOT / step)], check=True, cwd=ROOT)
