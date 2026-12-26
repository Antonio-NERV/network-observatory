"""Offline consistency check for a six-step summarized routing scenario."""
import csv
import json
from pathlib import Path

TABLE = Path(__file__).resolve().with_name("scenarios.csv")
COLUMNS = "step selection preferred target first_error attempts client_status completion_marker first_still_open"
# Step inputs form the fixed test contract. Outputs are checked separately.
PLAN = [
    ("A", "group", ""),
    ("B", "group", ""),
    ("B", "group", ""),
    ("B", "A", ""),
    ("A", "group", ""),
    ("A", "group", "502"),
]


def check_scenario(path):
    """Check an exported summary against this contract. Never contact a gateway."""
    with path.open(encoding="ascii", newline="") as f:
        table = csv.DictReader(f)
        if table.fieldnames != COLUMNS.split():
            raise ValueError("Unexpected scenario columns")
        rows = list(table)
    if len(rows) != len(PLAN):
        raise ValueError("Expected six steps")

    issues = []
    for i, (r, inputs) in enumerate(zip(rows, PLAN), 1):
        if None in r or None in r.values() or r["step"] != str(i):
            raise ValueError("Each step must occur once, in launch order")
        if (r["preferred"], r["target"], r["first_error"]) != inputs:
            raise ValueError(f"Unexpected setup at step {i}")
        if r["selection"] != ("order" if i == 6 else rows[0]["selection"]):
            raise ValueError(f"Unexpected selection mode at step {i}")
        if r["selection"] not in ("pick", "order", "either"):
            raise ValueError("Only pick, order or either may be used")

        first = r["preferred"] if r["target"] == "group" else r["target"]
        expected = [first]
        if r["first_error"] == "502":
            expected.append("B" if first == "A" else "A")
        if r["attempts"].split(">") != expected:
            issues.append({"step": i, "field": "attempts"})
        if r["client_status"] != "200":
            issues.append({"step": i, "field": "client_status"})
        if r["completion_marker"] != "1":
            issues.append({"step": i, "field": "completion_marker"})
        if r["first_still_open"] != ("1" if i == 2 else ""):
            issues.append({"step": i, "field": "first_still_open"})
    return {
        "source": "scenario_summary",
        "steps": len(rows),
        "consistent": not issues,
        "mismatches": issues,
    }


if __name__ == "__main__":
    result = check_scenario(TABLE)
    print(json.dumps(result, indent=2))
    if not result["consistent"]:
        raise SystemExit(1)
