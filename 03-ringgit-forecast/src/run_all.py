"""
run_all.py  -  runs the whole project in the right order with one command.

Run from the 03-ringgit-forecast folder with:   python src/run_all.py
"""

import subprocess                  # lets one program start another
import sys                         # tells us which Python is running
from pathlib import Path           # handles folder paths

ROOT = Path(__file__).resolve().parent.parent  # the 03-ringgit-forecast folder

STEPS = [
    "src/download.py",             # step 1: save BNM's raw answers (if missing)
    "src/load_clean.py",           # step 2: check and line up the data
    "../framework/tests/test_fuzzy_ranking.py",   # check the shared ranking tool
    "tests/test_leakage.py",       # steps 3-4: check that nothing sees the future
    "src/walk_forward.py",         # step 5: train and test every method
    "src/explain.py",              # step 6: SHAP explanations
    "src/report.py",               # step 7: tables and charts
    "src/removal.py",              # step 8: do the top features really help?
    "src/ranking.py",              # step 9: rank every method
    "src/build_page.py",           # step 10: the web page
]

for step in STEPS:                             # one after another
    print(f"\n===== {step}", flush=True)       # show which step is running
    # check=True stops everything if a step fails, so errors cannot hide.
    subprocess.run([sys.executable, str(ROOT / step)], check=True, cwd=ROOT)
