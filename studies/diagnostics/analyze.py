"""Summarize one or both local diagnostic count tables without network access."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PERIODS = {"before", "route_second", "subscription_second", "initial", "retry"}
CATEGORIES = {"connect", "broken_pipe", "no_relay_match", "interrupted", "post_eof"}
OUTCOMES = {"complete", "unknown", "api_error", "not_200"}
PAIRED = {"same", "lt10", "10to30", "ge30"}
UNPAIRED = {"invalid_first", "no_text_timing"}


def read_counts(path, columns):
    """Validate grouped counts. Repeated categories are additive."""
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        if next(reader, None) != columns.split():
            raise ValueError("Unexpected CSV columns or column order")
        for line, row in enumerate(reader, 2):
            if len(row) != len(columns.split()) or not re.fullmatch(r"[0-9]+", row[-1]):
                raise ValueError(f"Invalid count or row width at row {line}")
            yield (*row[:-1], int(row[-1]))


def incidents(path):
    groups = defaultdict(lambda: {"period": Counter(), "category": Counter(),
                                  "upstream_status": Counter()})
    for key, period, category, status, n in read_counts(
            path, "incident period category upstream_status count"):
        if not re.fullmatch(r"[A-Z]{1,3}", key):
            raise ValueError("Use short anonymous incident codes consisting of 1 to 3 uppercase letters")
        if period not in PERIODS or category not in CATEGORIES:
            raise ValueError("Unsupported incident category or period")
        if status != "unknown" and not re.fullmatch(r"[1-5][0-9]{2}", status):
            raise ValueError("Expected a three-digit HTTP status or unknown")
        groups[key]["period"][period] += n
        groups[key]["category"][category] += n
        groups[key]["upstream_status"][status] += n
    return {key: {"local_502_attempts": sum(group["category"].values()), **group}
            for key, group in groups.items()}


def daily(path):
    by_outcome, gaps = Counter(), Counter()
    for outcome, gap, n in read_counts(path, "outcome gap count"):
        allowed = PAIRED | UNPAIRED if outcome == "complete" else {"excluded"}
        if outcome not in OUTCOMES or gap not in allowed:
            raise ValueError("Unexpected outcome or inconsistent timing bucket")
        by_outcome[outcome] += n
        if outcome == "complete":
            gaps[gap] += n
    count = sum(by_outcome.values())
    complete = by_outcome["complete"]
    paired = sum(gaps[k] for k in PAIRED)
    return {
        "regular_calls": count,
        "http_200": count - by_outcome["not_200"],
        "outcome": by_outcome,
        "completed_with_valid_first": complete - gaps["invalid_first"],
        "completed_gap_bins": gaps,
        "paired": paired,
        "gap_ge_10s": gaps["10to30"] + gaps["ge30"],
        "gap_ge_30s": gaps["ge30"],
    }


def analyze(errors=None, day=None):
    if errors is None and day is None:
        errors, day = ROOT / "errors.csv", ROOT / "day.csv"
    result = {}
    if errors is not None:
        result["incidents"] = incidents(errors)
    if day is not None:
        result["day"] = daily(day)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--errors", type=Path, help="Custom incident count table")
    parser.add_argument("--day", type=Path, help="Custom observation window count table")
    args = parser.parse_args()
    print(json.dumps(analyze(args.errors, args.day), indent=2, sort_keys=True))
