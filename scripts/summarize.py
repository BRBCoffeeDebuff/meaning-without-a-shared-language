"""Validate the aggregate snapshot and print its selected contrasts. No dependencies."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

studies = read_csv("studies-160-193.csv")
results = read_csv("result-index.csv")
trans = read_csv("study193-transfer.csv")
assert len(studies) == 34 and len({s["study_id"] for s in studies}) == 34
assert len(results) == 184 and len({r["result_id"] for r in results}) == 184
assert {r["study_id"] for r in results} <= {s["study_id"] for s in studies}
assert len(trans) == 36 and len({r["graph_id"] for r in trans}) == 36
print(f"Snapshot: {len(studies)} studies, {len(results)} linked result nodes, {len(trans)} Study 193 metric rows.")
geo = json.loads((DATA / "study160-161-selected-metrics.json").read_text(encoding="utf-8"))
scores = next(x["metrics"] for x in geo if x["result_id"] == "kg:result:160:transfer")
print("\nStudy 160: weighted average precision (not accuracy)")
for train, test in [("sux+akk","egy"),("egy","sux"),("egy","akk"),("sux","egy")]:
    m = {r["rule"]: r for r in scores if r["train"]==train and r["test"]==test and r["mode"]=="weight"}
    assert set(m) == {"base","family","landscape"}
    prior, family, landscape = [float(m[k]["ap"]) for k in ("base","family","landscape")]
    print(f"{train:8} -> {test:4} n={int(float(m['base']['n'])):5} base={prior:.5f} family={family:.5f} landscape={landscape:.5f} delta={landscape-prior:+.5f}")
print("\nStudy 193: unshared method, aggregate exact-class hits vs majority")
for row in trans:
    n,h,b,c = (int(row[k]) for k in ["n","hits","baseline","calls"])
    assert 0 <= h <= c <= n and 0 <= b <= n
    if row["method"]=="unshared":
        print(f"{row['language']:4} {row['target']:10} {h:2}/{n} ({h/n:.1%}) versus {b:2}/{n} ({b/n:.1%}), delta={(h-b)/n:+.1%}")
print("\nValidation checks passed. This verifies extract arithmetic, not the original experiments.")
