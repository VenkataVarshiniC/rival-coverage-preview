"""Share of 16 December codes still listed at the revisit. Rules: method.md."""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

STATUSES = {"listed", "expired", "gone", "unclear"}
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "revisit_log.csv"
rows = list(csv.DictReader(open(path)))
for r in rows:
    r["status_now"] = r["status_now"].strip().lower()

bad = [r["obs_id"] for r in rows if r["status_now"] not in STATUSES or not r["revisited_at"].strip()]
if bad:
    sys.exit(f"{len(bad)} of {len(rows)} rows still need status_now and revisited_at: {', '.join(bad[:8])}")

graded = [r for r in rows if r["status_now"] != "unclear"]
if not graded:
    sys.exit("Every row is unclear, so there is nothing to report.")


def share(group):
    return sum(r["status_now"] == "listed" for r in group) / len(group)


clusters = defaultdict(list)
for r in graded:
    clusters[r["merchant_id"]].append(r)
names, rng = sorted(clusters), random.Random(20261209)
boot = sorted(share([r for m in rng.choices(names, k=len(names)) for r in clusters[m]]) for _ in range(10_000))

print("Status counts:", dict(Counter(r["status_now"] for r in rows)))
print(f"Still listed: {share(graded):.1%} of {len(graded)} codes, "
      f"95% CI {boot[249]:.0%} to {boot[9749]:.0%}, {len(names)} merchants")
for field in ("source", "badge_dec16"):
    print(f"\nBy {field} (description only)")
    groups = defaultdict(list)
    for r in graded:
        groups[r[field] or "not visible"].append(r)
    for name, g in sorted(groups.items()):
        print(f"  {name}: {share(g):.0%} of {len(g)}")
