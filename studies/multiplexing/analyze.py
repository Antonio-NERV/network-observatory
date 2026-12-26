"""Summarize two archived loopback experiments. Standard library, offline."""
import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
MODES = {
    "trusttunnel_h2": "tcp", "anytls": "tcp", "vless": "tcp",
    "trusttunnel_h3": "udp_port", "hy2": "udp_port", "tuic5": "udp_port",
}
STAGES = ("seed", "warm", "pooled", "delayed")
DELAY_MODES = ("trusttunnel_h2", "anytls", "ss2022")


def read(name, columns):
    with (HERE / name).open(encoding="ascii", newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != columns.split():
            raise ValueError(f"Unexpected columns in {name}")
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"Malformed row in {name}")
            yield row


def reuse_summary():
    totals, misses = defaultdict(list), defaultdict(list)
    seen = set()
    for row in read("reuse.csv", "trial mode unit serial8 batch1_new batch2_new cumulative missed_of_12"):
        key = mode, trial = row["mode"], int(row["trial"])
        if key in seen or MODES.get(mode) != row["unit"]:
            raise ValueError("Duplicate trial or invalid mode/unit combination")
        seen.add(key)
        counts = [int(row[k]) for k in ("serial8", "batch1_new", "batch2_new")]
        if min(counts) < 0 or sum(counts) != int(row["cumulative"]):
            raise ValueError("Inconsistent transport counts")
        totals[mode].append(sum(counts))
        if row["unit"] == "tcp":
            n = int(row["missed_of_12"])
            if not 0 <= n <= 12:
                raise ValueError("Unexpected number of missed rechecks")
            misses[mode].append(n)
        elif row["missed_of_12"]:
            raise ValueError("UDP modes did not have a TCP closure test")
    if seen != {(mode, t) for mode in MODES for t in range(1, 6)}:
        raise ValueError("Expected all 30 reuse trials")
    return {
        mode: {
            "trials": len(totals[mode]),
            "unit": MODES[mode],
            "cumulative_range": [min(totals[mode]), max(totals[mode])],
            "missed_of_12_range": [min(misses[mode]), max(misses[mode])] if misses[mode] else None,
        } for mode in MODES
    }


def delay_summary():
    latency_keys = ("flow1_ms", "flow2_ms", "flow3_ms", "flow4_ms")
    batches = defaultdict(list)
    seen = set()
    for row in read("delay.csv", "trial mode stage new_tcp " + " ".join(latency_keys)):
        key = mode, stage, trial = row["mode"], row["stage"], int(row["trial"])
        if key in seen:
            raise ValueError("Repeated batch")
        seen.add(key)
        n = 1 if stage == "seed" else 4
        values = [Decimal(row[k]) for k in latency_keys[:n]]
        opened = int(row["new_tcp"])
        if (opened < 0 or any(not x.is_finite() or x <= 0 for x in values)
                or any(row[k] for k in latency_keys[n:])):
            raise ValueError("Invalid batch values")
        batches[mode, stage].append((values, opened))
    if seen != {(m, s, t) for m in DELAY_MODES for s in STAGES for t in range(1, 7)}:
        raise ValueError("Expected four stages for every delay trial")

    def stage_summary(items):
        # Compare batch maxima. The four flows in one batch share conditions.
        maxima = [max(vals) for vals, _ in items]
        slow = [sum(v > 500 for v in vals) for vals, _ in items]
        return {
            "batches": len(items),
            "flows": sum(len(vals) for vals, _ in items),
            "over_500_ms": sum(slow),
            "batches_with_any_over_500_ms": sum(n > 0 for n in slow),
            "median_batch_max_ms": float(median(maxima)),
            "median_new_tcp": median(count for _, count in items),
        }

    return {mode: {s: stage_summary(batches[mode, s]) for s in STAGES} for mode in DELAY_MODES}


if __name__ == "__main__":
    print(json.dumps({"reuse": reuse_summary(), "delay": delay_summary()}, indent=2, allow_nan=False))
