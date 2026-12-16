"""One command from your filled-in Sheet to the findings.

Collection stays by hand (method.md section 4). This script only automates what
happens after: checking the log, running the analysis and drafting the findings.

Usage (from the repo folder):
    pip install -r requirements.txt
    python run_findings.py path/to/your_sheet_export.csv

What it does:
 1. Cleans the export: trims spaces, fills blank obs_id values (O0001, ...).
 2. Checks every round-1a page was visited and every row is complete, and lists
    missing screenshots. It stops with a clear list if something must be fixed.
 3. Saves the log as data/codes_log.csv and runs analysis.ipynb on it
    (the executed notebook is saved in place, so GitHub shows the results).
 4. Writes outputs/FINDINGS.md: the headline, breakdowns, what wasn't counted,
    a draft README result and a draft resume bullet, for you to check and edit.
"""
import csv, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUND = os.environ.get("ROUND", "1a")
SOURCES = ["simplycodes", "retailmenot", "couponscom", "slickdeals"]
COLS = ["obs_id", "merchant_id", "source", "collected_at", "page_url", "listing_type", "code_raw",
        "offer_text", "listing_status", "rival_verified_badge", "code_scope", "notes"]
ALLOWED = {"listing_type": {"code", "hidden", "deal", "none", "no_page"},
           "listing_status": {"active", "expired", "unclear", ""},
           "code_scope": {"public", "restricted", "unique", ""},
           "rival_verified_badge": {"Y", "N", "NA", ""}}
pct = lambda x: "n/a" if x is None else f"{x:.0%}"


def fail(problems):
    print(f"\nFix these {len(problems)} problem(s) in your Sheet, export again and re-run:")
    for p in problems: print("  -", p)
    sys.exit(1)


def prepare(src):
    panel = list(csv.DictReader(open(ROOT / "data" / "merchant_panel.csv", newline="", encoding="utf-8")))
    col = f"in_round_{ROUND}"
    merchants = {r["merchant_id"]: r["merchant"] for r in panel
                 if r["in_panel"] == "Y" and (ROUND == "all" or r.get(col) == "Y")}
    rows = list(csv.DictReader(open(src, newline="", encoding="utf-8-sig")))
    missing_cols = [c for c in COLS if c not in (rows[0].keys() if rows else [])]
    if missing_cols: fail([f"column '{c}' is missing (keep the header row unchanged)" for c in missing_cols])
    rows = [{c: (r.get(c) or "").strip() for c in COLS} for r in rows]
    rows = [r for r in rows if any(r[c] for c in ("listing_type", "code_raw", "collected_at"))
            or r["merchant_id"] in merchants]  # keep unfilled starter rows so they get flagged

    problems = []
    used = {r["obs_id"] for r in rows if r["obs_id"]}
    n = 0
    for i, r in enumerate(rows, start=2):
        where = f"row {i} ({r['merchant_id']} {r['source']})"
        if not r["obs_id"]:
            n += 1
            while f"O{n:04d}" in used: n += 1
            r["obs_id"] = f"O{n:04d}"; used.add(r["obs_id"])
        if r["source"] == "simplycodes" and not r["rival_verified_badge"]: r["rival_verified_badge"] = "NA"
        if not r["listing_type"]: problems.append(f"{where}: listing_type is empty (page not filled in yet?)"); continue
        for c, ok in ALLOWED.items():
            if r[c] not in ok: problems.append(f"{where}: {c}='{r[c]}' should be one of {sorted(v for v in ok if v)}")
        if not r["collected_at"]: problems.append(f"{where}: collected_at is empty")
        if r["listing_type"] == "code" and not r["code_raw"]: problems.append(f"{where}: listing_type is code but code_raw is empty")
        if r["listing_type"] == "code" and not r["listing_status"]: problems.append(f"{where}: listing_status is empty")
        if r["merchant_id"] not in merchants: problems.append(f"{where}: merchant is not in round {ROUND}")
    seen = {(r["merchant_id"], r["source"]) for r in rows if r["listing_type"]}
    for m, name in merchants.items():
        for s in SOURCES:
            if (m, s) not in seen: problems.append(f"{m} {name}: no row for {s} (log 'none' or 'no_page' if empty)")
    if problems: fail(problems)

    shots = ROOT / "screenshots"
    missing = [f"{m}_{s}" for m, s in sorted(seen) if not any(shots.glob(f"{m}_{s}_*.png"))]
    if missing: print(f"Note: no screenshot found for {len(missing)} page(s), e.g. {missing[:3]}. Add them to screenshots/ before publishing.")

    with open(ROOT / "data" / "codes_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"Checked {len(rows)} rows across {len(merchants)} merchants: no problems. Saved data/codes_log.csv")


def run_notebook():
    env = {**os.environ, "ROUND": ROUND, "DATA_DIR": "data", "OUT_DIR": "outputs"}
    print("Running analysis.ipynb ...")
    subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                    "--inplace", "analysis.ipynb"], cwd=ROOT, env=env, check=True)


def write_findings():
    out = ROOT / "outputs"
    h = json.loads((out / "headline.json").read_text())
    p = h["pooled"]
    rd = lambda f: list(csv.DictReader(open(out / f, encoding="utf-8")))
    num = lambda v: None if v in ("", "nan", None) else float(v)
    rivals, cats, ung = rd("coverage_by_rival.csv"), rd("coverage_by_category.csv"), rd("ungradable_by_reason.csv")
    w0, w1 = h["collection_window"]
    head = (f"SimplyCodes listed {pct(p['share'])} of the {p['codes']} active rival promo codes "
            f"(95% CI {pct(p['ci95_low'])} to {pct(p['ci95_high'])}) across {p['merchants']} merchants, "
            f"collected {w0} to {w1}.")
    L = ["# Findings (draft, check before publishing)", ""]
    if h.get("synthetic_demo_data"): L += ["> **SYNTHETIC DEMO DATA. These are not results.**", ""]
    L += ["## Headline", "", head, "",
          "Listed on both is not the same as working on both. A code SimplyCodes leaves out may be one it tested and rejected.", "",
          "## By rival", "", "| Rival | Share | 95% CI | Codes |", "|---|---|---|---|"]
    L += [f"| {r['rival']} | {pct(num(r['share']))} | {pct(num(r['ci95_low']))} to {pct(num(r['ci95_high']))} | {r['codes']} |" for r in rivals]
    L += ["", "## By category (one or few merchants each, so descriptive only)", "", "| Category | Share | Codes |", "|---|---|---|"]
    L += [f"| {r['category']} | {pct(num(r['share']))} | {r['codes']} |" for r in cats]
    L += ["", "## Not counted in the headline", ""]
    L += [f"- {r['grade'].replace('ungradable: ', '')}: {r['unique_codes']}" for r in ung] or ["- none"]
    L += [f"- Deal-only listings (no code, out of scope): {h['deal_only_out_of_scope']}",
          f"- SimplyCodes single-use or personal codes logged: {h['simplycodes_unique_codes']}", ""]
    s = h.get("verified_badge_sensitivity")
    L += ["## Sensitivity", "", (f"Only codes a rival marked verified: {pct(s['share'])} (95% CI {pct(s['ci95_low'])} to "
          f"{pct(s['ci95_high'])}), n={s['codes']}." if s else "No rival codes carried a verified badge."), ""]
    L += ["## Draft README result (paste into the Result section)", "", head,
          f"{h['ungradable_unique_codes']} rival codes could not be graded and {h['deal_only_out_of_scope']} deal-only listings were out of scope; both are reported separately. "
          f"With {p['merchants']} merchants the interval is wide, so treat this as a first reading, not a market estimate.", "",
          "## Draft resume bullet", "",
          f"Found SimplyCodes listed {pct(p['share'])} of {p['codes']} active rival promo codes (95% CI {pct(p['ci95_low'])}"
          f"--{pct(p['ci95_high'])}, merchant-clustered bootstrap) across {p['merchants']} hand-collected merchants, reporting "
          f"{h['ungradable_unique_codes']} ungradable codes separately.", "",
          "## Before you publish", "",
          "- Write one sentence on what surprised you (it's the line reviewers remember).",
          "- Check outputs/rival_coverage.png and the executed notebook.",
          "- Blur personal codes in screenshots, then commit data/, screenshots/, outputs/ and analysis.ipynb."]
    (out / "FINDINGS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n" + head + "\nFull draft: outputs/FINDINGS.md   Chart: outputs/rival_coverage.png")


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "codes_log.csv"
    prepare(src); run_notebook(); write_findings()
