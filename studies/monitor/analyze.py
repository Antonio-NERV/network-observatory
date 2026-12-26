"""Compare two recorded application footprints at nearby times offline."""
import csv
import json
from decimal import Decimal
from pathlib import Path

TABLE = Path(__file__).resolve().with_name("footprint.csv")


def read_samples(path):
    data = {"old": {}, "new": {}}
    with path.open(encoding="ascii", newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != ["build", "elapsed_s", "total_mib"]:
            raise ValueError("Expected build, elapsed_s and total_mib")
        for r in rows:
            if None in r or None in r.values() or r["build"] not in data:
                raise ValueError("Invalid sample")
            series = data[r["build"]]
            t = int(r["elapsed_s"])
            size = Decimal(r["total_mib"])
            if t < 0 or t in series or not size.is_finite() or size <= 0:
                raise ValueError("Invalid time or footprint")
            series[t] = size
    if not all(0 in series for series in data.values()):
        raise ValueError("Missing initial observations")
    return data


def compare(series, target_s, tolerance_s=3):
    """Use the closest observation per build. Prefer the earlier one for ties."""
    times = {k: min(rows, key=lambda t: (abs(t - target_s), t)) for k, rows in series.items()}
    if any(abs(t - target_s) > tolerance_s for t in times.values()):
        return None
    old = series["old"][times["old"]]
    new = series["new"][times["new"]]
    return {
        "target_s": target_s,
        "old_s": times["old"], "new_s": times["new"],
        "old_mib": float(old), "new_mib": float(new),
        "old_minus_new_mib": float(old - new),
        "reduction_pct": float(round((old - new) * 100 / old, 2)),
    }


if __name__ == "__main__":
    samples = read_samples(TABLE)
    print(json.dumps({
        "samples": {k: len(v) for k, v in samples.items()},
        "comparisons": [compare(samples, t) for t in (0, 30, 65, 100, 130)],
    }, indent=2, allow_nan=False))
