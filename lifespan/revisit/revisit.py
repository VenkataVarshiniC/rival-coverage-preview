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


def count(group, answer):
    return sum(r["still_listed"] == answer for r in group)


def share(group):
    """Main number: yes / (yes + no)."""
    return count(group, "yes") / (count(group, "yes") + count(group, "no"))


settled = [r for r in rows if r["still_listed"] != "unclear"]
if not settled:
    sys.exit("Every row is unclear, so there is nothing to report.")
clusters = defaultdict(list)
for r in settled:
    clusters[r["merchant_id"]].append(r)
names, rng = sorted(clusters), random.Random(20261209)
boot = sorted(share([r for m in rng.choices(names, k=len(names)) for r in clusters[m]]) for _ in range(10_000))

yes, unclear = count(rows, "yes"), count(rows, "unclear")
print("Codes added at the revisit, not counted:", len(everything) - len(rows))
print("Answers:", dict(Counter(r["still_listed"] for r in rows)))
print(f"Still listed: {yes} of {len(settled)} determined codes, {share(settled):.1%} "
      f"(95% CI {boot[249]:.0%} to {boot[9749]:.0%}, {len(names)} merchants)")
print(f"Counting the {unclear} undetermined codes either way: "
      f"{yes / len(rows):.0%} to {(yes + unclear) / len(rows):.0%} of {len(rows)}")
for field in ("source", "merchant", "badge_dec16"):
    print(f"\nBy {field} (description only)")
    groups = defaultdict(list)
    for r in rows:
        groups[r[field] or "not visible"].append(r)
    for name, g in groups.items():
        print(f"  {name}: {count(g, 'yes')} yes, {count(g, 'no')} no, {count(g, 'unclear')} unclear")
