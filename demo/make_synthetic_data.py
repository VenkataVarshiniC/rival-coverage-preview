"""Generates FAKE data so reviewers can run the notebook before real collection.
Nothing here reflects any real site. Usage: python demo/make_synthetic_data.py"""
import csv, random, datetime as dt
from pathlib import Path

random.seed(1)
root = Path(__file__).resolve().parent
panel = list(csv.DictReader(open(root.parent / "data" / "merchant_panel.csv")))
(root / "data").mkdir(exist_ok=True)
(root / "data" / "merchant_panel.csv").write_text((root.parent / "data" / "merchant_panel.csv").read_text())
rows, tz = [], dt.timezone(dt.timedelta(hours=-5))

def add(m, src, ts, lt, code="", st="active", badge="NA", scope=""):
    if lt == "code" and not scope:
        scope = random.choice(["public"] * 8 + ["restricted", "unique"])
    rows.append(dict(obs_id=f"O{len(rows)+1:04d}", merchant_id=m, source=src,
                     collected_at=ts.isoformat(timespec="minutes"), page_url=f"https://example.invalid/{src}/{m}",
                     listing_type=lt, code_raw=code, offer_text="synthetic", listing_status=st,
                     rival_verified_badge=badge, code_scope=scope, notes="SYNTHETIC"))

for p in panel:
    m = p["merchant_id"]
    base = dt.datetime(2026, 12, 13, 10, tzinfo=tz) + dt.timedelta(hours=random.randint(0, 72))
    pool = [f"FAKE{random.randint(10, 99)}{m}" for _ in range(6)]
    listed = [c for c in pool if random.random() < 0.6]
    if not listed:
        add(m, "simplycodes", base, "none")
    for c in listed:
        add(m, "simplycodes", base, "code", c, random.choice(["active", "active", "expired"]))
    for r in ["retailmenot", "couponscom", "slickdeals"]:
        t = base + dt.timedelta(hours=1)
        for c in random.sample(pool, 3):
            add(m, r, t, random.choice(["code"] * 8 + ["hidden"]), c,
                random.choice(["active"] * 6 + ["unclear", "expired"]), random.choice("YN"))
        add(m, r, t, "deal")

with open(root / "data" / "codes_log.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"wrote {len(rows)} synthetic rows to demo/data/")
