"""Share of 16 December codes still listed at the revisit. Rules: method.md."""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

STATUSES = {"yes", "no", "unclear"}
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "revisit_log.csv"
everything = list(csv.DictReader(open(path)))
rows = [r for r in everything if r["obs_id"].strip()]   # rows without an obs_id are later additions
for r in rows:
    r["still_listed"] = r["still_listed"].strip().lower()

bad = [r["obs_id"] for r in rows if r["still_listed"] not in STATUSES
       or (r["still_listed"] != "unclear" and not r["revisit_time"].strip())]
if bad:
    sys.exit(f"{len(bad)} of {len(rows)} rows still need still_listed and revisit_time: {', '.join(bad[:8])}")


def lowest(group):
    """Share confirmed still listed, counting every unclear code as if it were gone."""
    return sum(r["still_listed"] == "yes" for r in group) / len(group)


def highest(group):
    """Share still listed if every unclear code turned out to be listed."""
    return sum(r["still_listed"] != "no" for r in group) / len(group)


clusters = defaultdict(list)
for r in rows:
    clusters[r["merchant_id"]].append(r)
names, rng = sorted(clusters), random.Random(20261209)
boot = sorted(lowest([r for m in rng.choices(names, k=len(names)) for r in clusters[m]]) for _ in range(10_000))

print("Codes added at the revisit, not counted:", len(everything) - len(rows))
print("Answers:", dict(Counter(r["still_listed"] for r in rows)))
print(f"Confirmed still listed: at least {lowest(rows):.1%} of {len(rows)} codes "
      f"(at most {highest(rows):.0%}), {len(names)} merchants")
print(f"95% bootstrap interval on the lower bound: {boot[249]:.0%} to {boot[9749]:.0%}")
for field in ("source", "merchant"):
    print(f"\nBy {field} (description only)")
    groups = defaultdict(list)
    for r in rows:
        groups[r[field]].append(r)
    for name, g in groups.items():
        print(f"  {name}: at least {sum(r['still_listed'] == 'yes' for r in g)} of {len(g)}")
