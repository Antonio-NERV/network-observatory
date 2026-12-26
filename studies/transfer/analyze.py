"""Summarize sequential block downloads on each historical connection."""

import csv
from decimal import Decimal
import json
from pathlib import Path
from statistics import median


STAGES = {"first": 1, "next": 1, "train": 4, "last": 1}
PROTOCOLS = ("Hysteria2", "AnyTLS")


def validate(rows):
    if not rows or len(rows) % 2:
        raise ValueError("Expected complete pairs")
    for i, row in enumerate(rows):
        pair, order = i // 2 + 1, i % 2 + 1
        expected = PROTOCOLS if pair % 2 else PROTOCOLS[::-1]
        if (row["pair"], row["order"], row["protocol"]) != (
                str(pair), str(order), expected[order - 1]):
            raise ValueError("Unexpected pair, order or protocol")
        for stage, blocks in STAGES.items():
            first_byte = Decimal(row[stage + "_ttfb_ms"])
            elapsed = Decimal(row[stage + "_ms"])
            rate = Decimal(row[stage + "_Mbps"])
            if not (0 < first_byte <= elapsed + Decimal("0.055") and
                    elapsed > Decimal("0.005") and rate > 0):
                raise ValueError("Invalid elapsed time or rate")
            # A rate and a duration rounded separately must admit a common payload.
            kbits = Decimal(262144 * 8 * blocks) / 1000
            low = (rate - Decimal("0.0005")) * (elapsed - Decimal("0.005"))
            high = (rate + Decimal("0.0005")) * (elapsed + Decimal("0.005"))
            if not low <= kbits <= high:
                raise ValueError("Payload, rate and duration disagree")


def describe(rows):
    def values(field):
        return [Decimal(row[field]) for row in rows]

    changes = [last - first for last, first in
               zip(values("last_Mbps"), values("first_Mbps"))]
    result = {"connections": len(rows)}
    for metric in ("Mbps", "ttfb_ms", "ms"):
        result["median_" + metric] = {
            stage: float(median(values(stage + "_" + metric))) for stage in STAGES}
    result["last_faster_n"] = sum(delta > 0 for delta in changes)
    result["median_last_minus_first_Mbps"] = float(median(changes))
    return result


def summarize(path=Path(__file__).with_name("blocks.csv")):
    with Path(path).open(encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    validate(rows)
    return {"connections": len(rows), "pairs": len(rows) // 2,
            "protocols": {p: describe([r for r in rows if r["protocol"] == p])
                          for p in PROTOCOLS}}


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2, allow_nan=False))
