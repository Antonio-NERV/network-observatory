"""Describe the released historical samples with the Python standard library."""
import csv
import json
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
METRICS = ("web_ms", "write_ms", "event_ms", "text_ms")


def read(file_name):
    with (ROOT / file_name).open(encoding="ascii", newline="") as source:
        return [{k: v if k == "workload" else int(v) if v else None
                 for k, v in row.items()} for row in csv.DictReader(source)]


def ranks(values):
    """Return average ranks for ties."""
    positions = defaultdict(list)
    for i, value in enumerate(sorted(values), 1):
        positions[value].append(i)
    return [median(positions[v]) for v in values]


def spearman(values, targets):
    xs, ys = ranks(values), ranks(targets)
    midpoint = (len(xs) + 1) / 2
    numerator = sum((x - midpoint) * (y - midpoint) for x, y in zip(xs, ys))
    denominator = sqrt(sum((x - midpoint) ** 2 for x in xs) *
                       sum((y - midpoint) ** 2 for y in ys))
    return round(numerator / denominator, 4) if denominator else None


def median_by_config(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["config"]].append(row)
    return {key: {metric: median(r[metric] for r in group) for metric in METRICS}
            for key, group in groups.items()}


def stream(rows):
    return {
        "n": len(rows),
        "event_within_2s": sum(r["event_ms"] <= 2000 for r in rows),
        "text_within_2s": sum(r["text_ms"] <= 2000 for r in rows),
        "median_text_minus_event_ms": median(r["text_ms"] - r["event_ms"] for r in rows),
    }


def describe(rows, medians):
    def values(k):
        return [m[k] for m in medians.values()]

    def leaders(k):
        cutoff = sorted(values(k))[9]
        return {i for i, m in medians.items() if m[k] <= cutoff}

    counts = defaultdict(int)
    for r in rows:
        counts[r["config"]] += 1
    web, text = leaders("web_ms"), leaders("text_ms")
    return {
        **stream(rows),
        "configs": len(medians),
        "one_observation_configs": sum(n == 1 for n in counts.values()),
        "spearman_web_text": spearman(values("web_ms"), values("text_ms")),
        "spearman_write_text": spearman(values("write_ms"), values("text_ms")),
        "web_leaders_including_ties": len(web),
        "text_leaders_including_ties": len(text),
        "top_10_overlap_including_ties": len(web & text),
    }


def changes(small, medium, keys):
    def differences(k):
        return [medium[i][k] - small[i][k] for i in keys]

    return {
        "paired_configs": len(keys),
        "slower_text_on_M": sum(x > 0 for x in differences("text_ms")),
        "median_M_minus_S": {k: median(differences(k)) for k in METRICS},
    }


def capped(pairs):
    def difference(row, k):
        return row["a_" + k] - row["b_" + k]

    return {
        "pairs": len(pairs),
        "parallel_pairs": sum(r["parallel"] for r in pairs),
        "B_faster_text": sum(difference(r, "text_ms") > 0 for r in pairs),
        "median_A_minus_B": {k: median(difference(r, k) for r in pairs)
                             for k in ("text_ms", "write_ms")},
    }


def analyze():
    rows = read("observations.csv")
    pairs = read("capped_pairs.csv")
    if any(r["workload"] not in ("S", "M", "U") for r in rows):
        raise ValueError("Unknown workload")
    quality, clean = {}, []
    paths = defaultdict(set)
    for key in ("S", "M", "U"):
        batch = [r for r in rows if r["workload"] == key]
        kept = [r for r in batch if r["success"] and not r["flagged"]]
        quality[key] = {
            "rows": len(batch),
            "model_submissions": sum(r["submitted"] for r in batch),
            "successes": sum(r["success"] for r in batch),
            "flagged_successes": sum(r["flagged"] * r["success"] for r in batch),
            "unflagged_successes": len(kept),
        }
        if key != "U":
            clean.extend(kept)
    for r in clean:
        if (r["submitted"] != 1 or not r["path_class"] or
                any(r[k] is None or r[k] < 0 for k in METRICS) or r["event_ms"] > r["text_ms"]):
            raise ValueError("Incomplete or inconsistent timing")
        paths[r["config"]].add(r["path_class"])
    samples = {k: [r for r in clean if r["workload"] == k] for k in ("S", "M")}
    medians = {k: median_by_config(v) for k, v in samples.items()}
    small, medium = medians["S"], medians["M"]
    common = small.keys() & medium.keys()
    stable = {i for i in common if len(paths[i]) == 1}
    return {
        "rows": len(rows),
        "candidate_configs": len({r["config"] for r in rows}),
        "coverage": quality,
        "uncapped_model": stream(clean),
        "by_workload": {k: describe(samples[k], medians[k]) for k in samples},
        "all_pairs": changes(small, medium, common),
        "constant_observed_path": changes(small, medium, stable),
        "separate_capped_experiment": capped(pairs),
    }


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
