"""Offline, chronological replay of route recommendations. Python 3.9+."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import NamedTuple, Optional


class Sample(NamedTuple):
    segment: int
    round: int
    route: int
    entry: int
    a_ms: Optional[int]
    b_ms: Optional[int]
    prior_milli: int
    support: int
    age_h: int

    @property
    def ok(self):
        return self.a_ms is not None and self.b_ms is not None


def read_segments(path):
    """Group samples by segment and round, checking the fixed roster."""
    table = defaultdict(dict)
    with Path(path).open(encoding="ascii", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader) != list(Sample._fields):
            raise ValueError("Unexpected schema")
        for row in reader:
            x = Sample(*(int(v) if v else None for v in row))
            if min(x.segment, x.round, x.route, x.entry) < 1:
                raise ValueError("Expected positive integer labels")
            if any(v is not None and v < 1 for v in (x.a_ms, x.b_ms)):
                raise ValueError("Missing times must be empty")
            if not (0 <= x.support <= 10 and 0 <= x.prior_milli <= 1000 and x.age_h >= 0):
                raise ValueError("Invalid prior")
            group = table[x.segment, x.round]
            if x.route in group:
                raise ValueError("Duplicate route within a round")
            group[x.route] = x
    if not table:
        raise ValueError("Empty trace")
    roster = set(next(iter(table.values())))
    blocks = defaultdict(list)
    for (segment, number), rows in sorted(table.items()):
        if number != len(blocks[segment]) + 1 or set(rows) != roster:
            raise ValueError("Missing round or route")
        blocks[segment].append(rows)
    return list(blocks.values())


def p95(times):
    return sorted(times)[math.ceil(len(times) * 0.95) - 1] if times else None


def troubled_entries(rows):
    buckets = defaultdict(list)
    for r in rows.values():
        buckets[r.entry].append(r.ok)
    return {k for k, flags in buckets.items()
            if len(flags) >= 3 and sum(flags) <= 0.20 * len(flags)}


def ranking(history, use_prior=True):
    """Compute eligible candidates using at most twenty observed rounds."""
    history = history[-20:]
    recent_risks = set().union(*(troubled_entries(h) for h in history[-3:]))
    n = len(history)
    ranked = {}

    def speed(ms, scale):
        return 1 / (1 + (ms / scale) ** 2)

    for route, now in history[-1].items():
        if not now.ok or now.entry in recent_risks or max(now.a_ms, now.b_ms) >= 2500:
            continue
        rows = [frame[route] for frame in history]
        successes = sum(r.ok for r in rows)
        misses = sum(not r.ok for r in rows[-5:])
        slow = sum(r.ok and max(r.a_ms, r.b_ms) >= 1000 for r in rows)
        if successes / n < 0.85 or misses >= 2 or slow / n > 0.35:
            continue
        times = [r.a_ms for r in rows if r.a_ms is not None]
        mid = round(median(times))
        tail = p95(times) if len(times) == 20 else None
        stable = (0.45 * (successes + 1) / (n + 2)
                  + 0.35 * (len(times) + 1) / (n + 2)
                  + 0.20 * (1 - misses / 5))
        web = (0.45 * speed(mid, 650) + 0.25 * speed(tail or max(times), 1050)
               + 0.20 * speed(now.a_ms, 700) + 0.10 * speed(now.b_ms, 750))
        weight = (0.12 * math.sqrt(now.support / 10) * 2 ** (-now.age_h / 168)
                  if use_prior and now.age_h < 1080 else 0)
        score = 100 * ((1 - weight) * (0.68 * stable + 0.32 * web)
                       + weight * now.prior_milli / 1000) - min(10, slow * 40 / n)
        ranked[route] = (round(score, 1), tail or math.inf, mid)
    if not ranked:
        raise ValueError("No eligible candidate for composite policy")
    return ranked


def composite(ranked, last_ranked, held):
    """An eligible incumbent yields only to a sustained five-point lead."""
    top = min(ranked, key=lambda r: (-ranked[r][0], *ranked[r][1:], r))
    if held not in ranked:
        return top
    for board in (ranked, last_ranked):
        if held not in board or top not in board or board[top][0] < board[held][0] + 5:
            return held
    return top


def summarize(rows):
    times = [sample.a_ms for sample, _ in rows if sample.a_ms is not None]
    return dict(pairs=len(rows), both_passed=sum(sample.ok for sample, _ in rows),
                changes=sum(changed for _, changed in rows), a_observed=len(times),
                a_median_ms=median(times) if times else None, a_p95_ms=p95(times))


def evaluate(blocks):
    """Evaluate prior recommendations at the next round, restarting per block."""
    stats = defaultdict(list)
    profiles = defaultdict(set)
    for block in blocks:
        last, previous, unweighted = {}, {}, {}
        for step, frame in enumerate(block, 1):
            for r in frame.values():
                profiles[r.route].add(r.entry)
            if step < 5:
                continue
            eligible = sorted((r for r in frame.values() if r.ok),
                              key=lambda r: (r.a_ms, r.b_ms, r.route))
            if not eligible or (not last and len(eligible) < 10):
                raise ValueError("Insufficient passing routes")
            observed = block[max(step - 20, 0):step]
            board = ranking(observed)
            web_board = ranking(observed, use_prior=False)
            fastest = eligible[0].route
            picks = {"fastest": fastest,
                     "composite": composite(board, previous, last.get("composite")),
                     "composite_no_prior": composite(web_board, unweighted,
                                                     last.get("composite_no_prior"))}
            for rank in range(1, 11):
                name = "hold_" + str(rank)
                if name not in last:
                    picks[name] = eligible[rank - 1].route
                else:
                    old = last[name]
                    picks[name] = old if frame[old].ok else fastest
            # A change means two successive recommendations differ. The last
            # recommendation counts here even though it has no subsequent test.
            for name, old in last.items():
                stats[name].append((frame[old], picks[name] != old))
            last, previous, unweighted = picks, board, web_board

    return dict(segment_rounds=[len(s) for s in blocks], routes=len(profiles),
                routes_with_multiple_entries=sum(len(v) > 1 for v in profiles.values()),
                rows=sum(len(frame) for s in blocks for frame in s),
                policies={k: summarize(v) for k, v in stats.items()})


def main():
    path = Path(__file__).resolve().with_name("measurements.csv")
    print(json.dumps(evaluate(read_segments(path)), indent=2))


if __name__ == "__main__":
    main()
