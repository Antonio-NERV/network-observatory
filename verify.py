"""Verify this release offline. Use --json for the complete study results."""

import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys


STUDIES = Path(__file__).resolve().parent / "studies"

# Counts exclude the header. Rows have different units across studies.
ROWS = {
    "bursts": {"checks": 516, "peaks": 64, "phases": 3},
    "diagnostics": {"day": 9, "errors": 7},
    "dns": {"pairs": 64, "followup": 20},
    "transfer": {"blocks": 8},
    "telemetry": {"checks": 18},
    "failover": {"entry": 679, "protocol": 1067},
    "latency": {"capped_pairs": 10, "observations": 1109},
    "monitor": {"footprint": 12},
    "multiplexing": {"delay": 72, "reuse": 30},
    "routing": {"scenarios": 6},
    "selection": {"measurements": 13806},
}

# Key results reported in the study notes. Dotted keys index the emitted JSON.
EXPECTED = {
    "bursts": {
        "seconds": 15536,
        "checks": 516,
        "peak_rows": 823,
        "main.threshold": 300,
        "main.window_s": 150,
        "main.all_clusters": 23,
        "main.matched": 13,
        "main.before": 1,
        "main.after": 12,
    },
    "diagnostics": {
        "day.regular_calls": 4482,
        "day.http_200": 4260,
        "day.outcome.api_error": 12,
        "day.outcome.complete": 4247,
        "day.paired": 756,
        "day.gap_ge_10s": 144,
        "incidents.A.local_502_attempts": 40,
        "incidents.B.local_502_attempts": 21,
    },
    "transfer": {
        "connections": 8, "pairs": 4,
        "protocols.AnyTLS.last_faster_n": 3, "protocols.Hysteria2.last_faster_n": 4,
    },
    "telemetry": {
        "coverage.fd_missing": 430, "coverage.fd_observed": 0,
        "coverage.extra_checks_triggered": 0, "validation.reader_fd": 380,
        "validation.reference_fd": 380, "validation.valid_samples": 7,
    },
    "dns": {
        "followup.pooled.n": 20, "followup.pooled.proxy_earlier": 19,
        "followup.pooled.paired_delta_ms": 132.225,
        "pooled.n": 64,
        "pooled.proxy_earlier": 58,
        "pooled.paired_delta_ms": 105.085,
        "pooled.residual_ms": -9.15,
    },
    "failover": {
        "entries.observations": 679,
        "entries.largest.first_six_both": 161,
        "entries.largest.first_six_n": 186,
        "entries.last_round_largest_neither": 31,
        "entries.nearby_both_other_entry.within_5_s.any_provider": 30,
        "protocols.pattern_order": ["anytls", "hy2", "vless"],
        "protocols.main_route.n": 1048,
        "protocols.main_route.success_patterns": {"111": 1007, "101": 22, "110": 1, "000": 18},
    },
    "latency": {
        "candidate_configs": 267,
        "uncapped_model.n": 668,
        "uncapped_model.event_within_2s": 233,
        "uncapped_model.text_within_2s": 0,
        "constant_observed_path.paired_configs": 182,
        "constant_observed_path.slower_text_on_M": 144,
        "separate_capped_experiment.B_faster_text": 9,
    },
    "monitor": {
        "samples": {"old": 5, "new": 7},
        "comparisons.4.target_s": 130,
        "comparisons.4.old_minus_new_mib": 177.95,
        "comparisons.4.reduction_pct": 49.0,
    },
    "multiplexing": {
        "reuse.trusttunnel_h2.cumulative_range": [3, 3],
        "reuse.anytls.cumulative_range": [12, 12],
        "reuse.vless.cumulative_range": [32, 32],
        "delay.trusttunnel_h2.delayed.over_500_ms": 24,
        "delay.anytls.delayed.over_500_ms": 6,
        "delay.ss2022.delayed.over_500_ms": 6,
        "delay.trusttunnel_h2.pooled.over_500_ms": 0,
        "delay.anytls.pooled.over_500_ms": 0,
        "delay.ss2022.pooled.over_500_ms": 0,
    },
    "routing": {
        "source": "scenario_summary",
        "steps": 6,
        "consistent": True,
        "mismatches": [],
    },
    "selection": {
        "segment_rounds": [72, 27, 18],
        "routes": 118,
        "policies.fastest.pairs": 102,
        "policies.fastest.changes": 81,
        "policies.fastest.both_passed": 100,
        "policies.hold_1.pairs": 102,
        "policies.hold_1.changes": 1,
        "policies.hold_1.both_passed": 101,
        "policies.composite.pairs": 102,
        "policies.composite.changes": 5,
        "policies.composite.both_passed": 101,
    },
}


def check_tables():
    files = {
        STUDIES / study / (table + ".csv"): count
        for study, tables in ROWS.items()
        for table, count in tables.items()
    }
    if set(STUDIES.rglob("*.csv")) != set(files):
        raise SystemExit("CSV inventory differs from the release.")
    for path, expected in files.items():
        label = path.relative_to(STUDIES).as_posix()
        try:
            with path.open(encoding="utf-8", newline="") as handle:
                reader = csv.reader(handle, strict=True)
                header = next(reader, [])
                if not header or not all(header) or len(set(header)) != len(header):
                    raise SystemExit(f"{label} has an invalid header.")
                count = 0
                for count, row in enumerate(reader, 1):
                    if len(row) != len(header):
                        raise SystemExit(f"{label} has an invalid width at data row {count}.")
        except (OSError, UnicodeError, csv.Error):
            raise SystemExit(f"Cannot read {label}.") from None
        if count != expected:
            raise SystemExit(f"{label} has {count} rows, expected {expected}.")
    return len(files), sum(files.values())


def check_study(study):
    directory = STUDIES / study
    try:
        raw = subprocess.check_output(
            [sys.executable, "-I", "-B", "-S", "analyze.py"],
            cwd=directory,
            stdin=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        result = json.loads(raw)
        json.dumps(result, allow_nan=False)
    except (OSError, subprocess.CalledProcessError, ValueError):
        raise SystemExit(f"{study} failed to produce valid JSON.") from None
    for key, expected in EXPECTED[study].items():
        value = result
        try:
            for field in key.split("."):
                value = value[int(field)] if isinstance(value, list) else value[field]
        except (KeyError, IndexError, TypeError, ValueError):
            raise SystemExit(f"{study} is missing {key}.") from None
        if value != expected or isinstance(value, bool) != isinstance(expected, bool):
            raise SystemExit(f"{study} differs from the release at {key}.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print all eleven analysis results")
    args = parser.parse_args()
    if ROWS.keys() != EXPECTED.keys():
        raise SystemExit("Study lists disagree.")
    files, rows = check_tables()
    results = {name: check_study(name) for name in ROWS}
    if args.json:
        print(json.dumps(results, indent=2, sort_keys=True, allow_nan=False))
    else:
        print(f"Verified {len(results)} studies and {files} CSV files ({rows:,} rows).")


if __name__ == "__main__":
    main()
