"""Describe co-failure across endpoint groups and protocols. No network access."""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTOCOLS = ("anytls", "hy2", "vless")


def records(name, columns):
    with (HERE / name).open(encoding="ascii", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != columns.split():
            raise ValueError(f"Unexpected columns in {name}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed row in {name}")
            yield row


def flag(value):
    if value not in ("0", "1"):
        raise ValueError("Expected a zero or one")
    return int(value)


def entry_summary():
    rounds = defaultdict(list)
    for r in records("entry.csv", "round offset_s provider entry web_a_ok web_b_ok"):
        if not re.fullmatch(r"P[0-9]{2}", r["provider"]) or not re.fullmatch(r"G[0-9]{2}", r["entry"]):
            raise ValueError("Invalid group code")
        offset = int(r["offset_s"])
        if offset < 0:
            raise ValueError("Unexpected negative offset")
        outcomes = flag(r["web_a_ok"]) + flag(r["web_b_ok"])
        rounds[int(r["round"])].append((r["provider"], r["entry"], offset, outcomes))

    if sorted(rounds) != list(range(1, 8)) or any(len(rows) != 97 for rows in rounds.values()):
        raise ValueError("Expected seven rounds with 97 observations each")
    # The comparison concerns the two largest groups in the final round.
    largest = Counter((p, e) for p, e, _, _ in rounds[7]).most_common(2)
    (p1, e1), (p2, e2) = [key for key, _ in largest]
    if p1 != p2 or e1 == e2:
        raise ValueError("Expected two different entries at the same provider")

    def group_history(key):
        result = []
        for t in sorted(rounds):
            scores = [n for p, e, _, n in rounds[t] if (p, e) == key]
            result.append({"round": t, "n": len(scores), "both": scores.count(2),
                           "neither": scores.count(0)})
        return {
            "provider": key[0], "entry": key[1], "rounds": result,
            "first_six_both": sum(r["both"] for r in result[:6]),
            "first_six_n": sum(r["n"] for r in result[:6]),
        }

    misses = [s for p, e, s, n in rounds[7] if (p, e) == (p1, e1) and n == 0]
    hits = [(p, s) for p, e, s, n in rounds[7] if e != e1 and n == 2]

    def matched(window, same_provider=False):
        # Successes can match multiple failures. The unit is a failed observation.
        return sum(any(abs(s - t) <= window and (not same_provider or p == p1)
                       for p, t in hits) for s in misses)

    return {
        "observations": sum(map(len, rounds.values())),
        "both_by_round": [sum(n == 2 for _, _, _, n in rounds[t]) for t in sorted(rounds)],
        "largest": group_history((p1, e1)), "runner_up": group_history((p2, e2)),
        "last_round_largest_neither": len(misses),
        "nearby_both_other_entry": {
            f"within_{w}_s": {"any_provider": matched(w), "same_provider": matched(w, True)}
            for w in (1, 5, 10)
        },
    }


def protocol_summary():
    data = {}
    for r in records("protocol.csv", "round main_route anytls_ok hy2_ok vless_ok"):
        i = int(r["round"])
        if i in data:
            raise ValueError("Duplicate round")
        data[i] = (flag(r["main_route"]), tuple(flag(r[k + "_ok"]) for k in PROTOCOLS))
    if sorted(data) != list(range(1, 1068)):
        raise ValueError("Expected all 1,067 rounds")

    def summarize(rows):
        vectors = Counter("".join(str(v) for v in obs) for obs in rows)
        return {
            "n": len(rows), "success_patterns": dict(sorted(vectors.items())),
            "when_one_fails": {
                name: {"failed": sum(not v[j] for v in rows),
                       "another_ok": sum(not v[j] and any(v) for v in rows)}
                for j, name in enumerate(PROTOCOLS)
            },
        }

    return {
        "pattern_order": PROTOCOLS,
        "main_route": summarize([v for keep, v in data.values() if keep]),
        "other_route": summarize([v for keep, v in data.values() if not keep]),
        "all_routes": summarize([v for _, v in data.values()]),
    }


if __name__ == "__main__":
    print(json.dumps({"entries": entry_summary(), "protocols": protocol_summary()}, indent=2))
