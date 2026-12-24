"""How much does a 'median promo code lifespan' depend on the codes left out?

Input: the lifespan table SimplyCodes published (published_lifespan.csv). It covers
only codes that eventually got a failure report. This script asks what the median
would be if some share of ALL codes had not failed yet, and those codes outlasted
the median. That is a what-if, not an estimate of the true lifespan.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
SHARES = [0, 0.10, 0.20, 0.33, 0.45]   # what-if share of codes with no failure yet

rows = list(csv.DictReader(open(HERE / "published_lifespan.csv")))
total = sum(int(r["codes"]) for r in rows)
cum, running = [], 0                   # (last day of bucket, share of failed codes dead by then)
for r in rows:
    running += int(r["codes"])
    if r["last_day"]:
        cum.append((int(r["last_day"]), r["bucket"], running / total))


def median_bucket(left_out):
    """Bucket in which half of all codes have failed."""
    for _, bucket, dead in cum:
        if dead * (1 - left_out) >= 0.5:
            return bucket
    return "3+ months" if (1 - left_out) >= 0.5 else "not reached"


def share_needed(day):
    """Smallest left-out share that pushes the median past `day`."""
    dead = next(d for last, _, d in cum if last == day)
    return 1 - 0.5 / dead


def main():
    out = HERE / "outputs"
    out.mkdir(exist_ok=True)
    with open(out / "sensitivity.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["left_out_share", "median_falls_in"] + [f"working_after_day_{d}" for d, _, _ in cum])
        for s in SHARES:
            w.writerow([s, median_bucket(s)] + [round(1 - dead * (1 - s), 4) for _, _, dead in cum])
    print(f"codes in published table: {total:,}")
    for s in SHARES:
        print(f"{s:.0%} left out -> median falls in: {median_bucket(s)}")
    for d in (7, 14, 28, 90):
        print(f"median passes day {d} once {share_needed(d):.1%} of codes are left out")
    draw(out / "sensitivity.png")


def draw(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    ink, muted = "#0b0b0b", "#52514e"
    fig, ax = plt.subplots(figsize=(8.4, 5), dpi=200, facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    x = np.log1p([d for d, _, _ in cum])
    for s, color, label in [(0.33, "#86b6ef", "if 33% had not failed yet"),
                            (0.20, "#3987e5", "if 20% had not failed yet"),
                            (0, "#104281", "published: failed codes only")]:
        y = [100 * (1 - dead * (1 - s)) for _, _, dead in cum]
        ax.plot(x, y, color=color, lw=2, marker="o", ms=6, mec="#fcfcfb", mew=1.5)
        ax.text(x[-1] + 0.08, y[-1], label, color=ink, va="center", fontsize=9)
    ax.axhline(50, color=muted, lw=1, ls=(0, (4, 3)))
    ax.text(0, 51.2, "half of codes still working", color=muted, fontsize=8.5)
    ax.set_xticks(x, ["same\nday", "3 days", "7 days", "14 days", "28 days", "2 mo", "3 mo"])
    ax.set_xlim(-0.1, x[-1] + 1.55)
    ax.set_ylim(0, 100)
    ax.set_yticks(range(0, 101, 25), [f"{v}%" for v in range(0, 101, 25)])
    ax.grid(axis="y", color="#e1e0d9", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=muted, labelsize=9)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.text(0.06, 0.94, "The 7-day code lifespan depends on the codes left out", fontsize=14, weight="bold", color=ink)
    fig.text(0.06, 0.895, "Share of promo codes still working, by days since first confirmed working (log scale)", fontsize=9.5, color=muted)
    fig.text(0.06, 0.02, "Published line: SimplyCodes, 23,107 codes that later failed, Jan 2025 to Apr 2026. Lighter lines are what-if "
             "scenarios,\nnot estimates: they assume the left-out codes were still working at 3 months.", fontsize=8, color=muted)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.18)
    fig.savefig(path)


if __name__ == "__main__":
    main()
