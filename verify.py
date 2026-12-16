"""Recalculate the pilot summary from the distributed records, entirely offline."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"

def load(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8-sig"))

def check(condition, description):
    if not condition:
        raise ValueError(description)

def verify():
    with (ROOT / "data/manifest.csv").open(encoding="utf-8") as stream:
        pairs = list(csv.DictReader(stream))
    expected = {Path(row["query"]).name for row in pairs}
    check(len(expected) == len(pairs) == 9, "Expected nine unique queries")
    local = load("hasil-pilot-lokal.json")["results"]
    check({row["query"] for row in local} == expected and len(local)==9, "Local query mismatch")
    passed = sum(r["top"]["points"] >= 12 and r["top"]["spread"] >= 8 for r in local)
    same = sum(r["top"]["file"] == r["query"].replace("post_", "pre_") for r in local)
    print(f"Local: {same}/9 matching IDs at rank one, {passed}/9 passed both thresholds.")
    rows = {}
    for suffix in ["", "-ulang"]:
        data = load(f"hasil-pilot-daring{suffix}-ringkas.json")
        check(data["start"] <= data["frozen"] <= data["end"], "Invalid timestamp order")
        check((data["min_points"], data["min_spread"]) == (12,8), "Threshold mismatch")
        for row in data["queries"]:
            if suffix:
                original = rows[row["query"]]
                check(original["errors"] and original["phrase"] == row["phrase"], "Unexpected retry")
            rows[row["query"]] = row
    check(set(rows) == expected, "Catalogue query mismatch")
    matched = found = examined = 0
    for q, row in rows.items():
        check(len(row["results"]) == row["checked"] <= row["found"], q)
        found += row["found"]
        examined += row["checked"]
        hits = sum(c["vs_pre"]["points"] >= 12 and c["vs_pre"]["spread"] >= 8 for c in row["results"])
        check(hits == row["matches_pre"], q)
        matched += int(hits > 0)
    print(f"Catalogue: {found} returned, {examined} checked, {matched}/9 queries with a visual match.")
    check((same, passed, found, examined, matched)==(9,5,69,64,0), "Unexpected pilot results")
    lens = load("lens-terhenti.json")
    check(not lens["queries"] and lens["blocked"]["query"] == "post_1.jpg", "Unexpected Lens result")
    print("Lens stopped at the first query. No accuracy score is available.")

if __name__ == "__main__":
    verify()
