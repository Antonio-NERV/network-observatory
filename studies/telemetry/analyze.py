"""Summarize two de-identified monitoring reports offline. No system calls for telemetry."""

import csv
import json
from pathlib import Path


def summarize(path):
    groups = {"coverage": {}, "validation": {}}
    with Path(path).open(encoding="ascii", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != ["series", "metric", "count"]:
            raise ValueError("unexpected header")
        for series, metric, count in rows:
            if series not in groups or metric in groups[series] or not count.isdigit():
                raise ValueError("invalid or duplicate metric")
            groups[series][metric] = int(count)

    c, v = groups["coverage"], groups["validation"]
    rounds = c["regular_rounds"] + c["alert_rounds"]
    # Four sequential path checks per round, one DNS result per round.
    if (c["log_connected"] > c["snapshots"]
            or c["fd_missing"] > c["process_samples"]
            or c["dns_passes"] > rounds or c["path_passes"] > 4 * rounds):
        raise ValueError("count exceeds denominator")
    flags = [c["reconnect_extra_check"], c["status499_extra_check"]]
    if any(flag not in (0, 1) for flag in flags):
        raise ValueError("expected binary extra-check flags")

    return {
        "source": "two_historical_summaries",
        "coverage": {
            **c,
            "snapshots_without_connected_flag": c["snapshots"] - c["log_connected"],
            "fd_observed": c["process_samples"] - c["fd_missing"],
            "rounds": rounds,
            "path_checks": 4 * rounds,
            "selected_events": len(flags),
            "extra_checks_triggered": sum(flags),
        },
        "validation": {
            **v,
            "paired_count_difference": v["reader_fd"] - v["reference_fd"],
        },
    }


if __name__ == "__main__":
    print(json.dumps(summarize(Path(__file__).with_name("checks.csv")), indent=2))
