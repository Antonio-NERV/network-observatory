"""Paired elapsed times. Use integer microseconds until computing medians."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median
import csv
import json


def summarize(rows):
    def us(s):
        return int(Decimal(s)*1000)
    gaps = [us(r["doh_path_ms"])-us(r["proxy_ms"]) for r in rows]
    residuals = [g-us(r["resolver_ms"]) for g, r in zip(gaps, rows)]
    return dict(n=len(gaps), proxy_earlier=sum(g > 0 for g in gaps),
                paired_delta_ms=median(gaps)/1000, residual_ms=median(residuals)/1000)


def report():
    with Path(__file__).with_name("pairs.csv").open(encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    result = dict(pooled=summarize(rows), http_counts=dict(Counter(r["http"] for r in rows)))
    for key in ("target", "doh_first", "new_doh"):
        result[key] = {x: summarize([r for r in rows if r[key] == x]) for x in sorted({r[key] for r in rows})}
    with Path(__file__).with_name("followup.csv").open(encoding="ascii", newline="") as f:
        followup = list(csv.DictReader(f))
    if {(r["target"], r["block"]) for r in followup} != {
        ("T"+str(i), str(j)) for i in range(1, 6) for j in range(1, 5)
    } or len(followup) != 20:
        raise ValueError("Expected five targets in each of four follow-up blocks")
    result["followup"] = dict(
        pooled=summarize(followup),
        http_counts=dict(Counter(r["http"] for r in followup)),
        target={k: summarize([r for r in followup if r["target"] == k])
                for k in sorted({r["target"] for r in followup})})
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
