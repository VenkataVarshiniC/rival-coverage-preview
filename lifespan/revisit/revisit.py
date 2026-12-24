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

bad = [r["obs_id"] for r in rows if r["still_listed"] not in STATUSES or not r["revisit_time"].strip()]
if bad:
    sys.exit(f"{len(bad)} of {len(rows)} rows still need still_listed and revisit_time: {', '.join(bad[:8])}")

graded = [r for r in rows if r["still_listed"] != "unclear"]
if not graded:
    sys.exit("Every row is unclear, so there is nothing to report.")


def share(group):
    return sum(r["still_listed"] == "yes" for r in group) / len(group)


clusters = defaultdict(list)
for r in graded:
    clusters[r["merchant_id"]].append(r)
names, rng = sorted(clusters), random.Random(20261209)
boot = sorted(share([r for m in rng.choices(names, k=len(names)) for r in clusters[m]]) for _ in range(10_000))

print("Codes added at the revisit, not in the main number:", len(everything) - len(rows))
print("Answers:", dict(Counter(r["still_listed"] for r in rows)))
print(f"Still listed: {share(graded):.1%} of {len(graded)} codes, "
      f"95% CI {boot[249]:.0%} to {boot[9749]:.0%}, {len(names)} merchants")
for field in ("source", "badge_dec16"):
    print(f"\nBy {field} (description only)")
    groups = defaultdict(list)
    for r in graded:
        groups[r[field] or "not visible"].append(r)
    for name, g in sorted(groups.items()):
        print(f"  {name}: {share(g):.0%} of {len(g)}")
