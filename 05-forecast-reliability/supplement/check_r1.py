"""Offline registration checks only. No data, forecasting or scoring."""
import ast
import itertools
import json
from pathlib import Path
import subprocess

if not __debug__:
    raise RuntimeError("Enable assertions")
project = Path(__file__).resolve().parents[1]
registration = "337c8b3b238c85e4f549d4b695705209ffed44e4"

def pinned(commit, name):
    data = subprocess.check_output(["git", "show", f"{commit}:{project.name}/{name}"], cwd=project.parent)
    if name == "supplement/R1.md":
        # Only the public author label differs from the immutable registration.
        prefix = b"Registered on 22 December 2026 UTC by "
        assert data.count(prefix) == 1
        author = data.split(prefix, 1)[1].split(b" at the owner's request", 1)[0]
        data = data.replace(prefix + author, prefix + b"an AI coding agent", 1)
    assert data == (project/name).read_bytes().replace(b"\r\n", b"\n"), name

for name in ["supplement/R1.md", "supplement/r1.json"]:
    pinned(registration, name)
cfg = json.loads((project/"supplement/r1.json").read_text())
for name in ["PREREGISTRATION.md", "settings.json", "METHOD_V1_1.md", "settings_v1_1.json",
             "stage_b/sources.json", "stage_b/output_hashes.json", "evidence/public.py"]:
    pinned(cfg["base"], name)

def month(s):
    y, m = map(int, s.split("-"))
    assert 1 <= m <= 12
    return y*12+m

nodes = ast.parse((project/"evidence/public.py").read_text(encoding="utf8"))
hashes = next(ast.literal_eval(n.value) for n in nodes.body if isinstance(n, ast.Assign)
              and getattr(n.targets[0], "id", None) == "files")
seen = set()
for r in cfg["issues"]:
    assert hashes[Path(r["url"]).stem] == r["sha256"]
    span = range(month(r["first"]), month(r["issue"])+1)
    assert len(span) == r["rows"]
    seen.update(span)
assert len(hashes) == len({r["url"] for r in cfg["issues"]}) == 7
assert sum(r["rows"] for r in cfg["issues"]) == 176
assert seen == set(range(month("2020-01"), month("2022-07")+1))
for w in cfg["windows"]:
    assert month(w["last"])-month(w["first"]) == 35
    assert month(w["last"]) <= month("2024-12")
cells = set(itertools.product([r["issue"] for r in cfg["issues"]], map(tuple,cfg["delays"]),
                              cfg["paths"], [tuple(w["contrast"]) for w in cfg["windows"]]))
assert len(cells) == cfg["expected_cells"] == 280
for name in ["AMENDMENTS.md","DETAILS.md"]:
    assert registration in (project/name).read_text(encoding="utf8")
print("PASS R1 and original pins, 7 issues, 176 rows, 31 months, 280 planned cells")
