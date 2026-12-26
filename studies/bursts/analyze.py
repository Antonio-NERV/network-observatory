"""Group rolling exceedances, then compare paired pre/post monitoring windows."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / (name + ".csv")).open(encoding="ascii", newline="") as f:
        return [tuple(map(int, r.values())) for r in csv.DictReader(f)]


def evaluate(threshold=300, window=150, gap=10, guard=5):
    if threshold < 250 or not 0 <= guard < window or gap < 1:
        raise ValueError("Outside the released threshold or window range")
    phases, peaks, checks = map(read, ("phases", "peaks", "checks"))
    _, start, cutoff = phases[0]
    hits = [t for t, n in peaks if n >= threshold]
    events = [t for i, t in enumerate(hits) if i == 0 or t - hits[i-1] > gap]
    eligible = [t for t in events if start + window <= t < cutoff - window]
    pairs = []
    for t in eligible:
        before = [bad for s, bad in checks if t-window <= s < t-guard]
        after = [bad for s, bad in checks if t+guard <= s < t+window]
        if before and after:
            pairs.append((any(before), any(after), len(before), len(after)))
    return dict(threshold=threshold, window_s=window, all_clusters=len(events),
                initial_phase_eligible=len(eligible), matched=len(pairs),
                before=sum(x[0] for x in pairs), after=sum(x[1] for x in pairs),
                only_before=sum(b and not a for b, a, _, _ in pairs),
                only_after=sum(a and not b for b, a, _, _ in pairs),
                min_checks_per_side=min((min(b, a) for _, _, b, a in pairs), default=0),
                overlapping_neighbors=sum(t-s < 2*window for s, t in zip(eligible, eligible[1:])))


def summary():
    return dict(seconds=read("phases")[-1][-1], checks=len(read("checks")),
                peak_rows=max(n for t, n in read("peaks")), main=evaluate(),
                sensitivity=[evaluate(t, w) for t in (250, 300, 325, 350) for w in (60, 90, 120, 150, 180)])


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
