# Rival coverage: a public-data preview

**Question:** Of the promo codes that rival coupon sites list for a merchant, what share does [SimplyCodes](https://simplycodes.com) also list at the same time?

This is a small, independent version of Product.ai's open mission [PRJ-27, "Measure how SimplyCodes stacks up against rival sites"](https://product.ai/join/missions/PRJ-27-simplycodes-working-code-rate-lift/). Product.ai says it has already measured two of its three coverage numbers, but not *rival coverage*. This project collects that number from public pages only, using a protocol written down before any data was collected.

> **Status:** mini round 1a is collected and analysed (result below). Mini round 1a (6 merchants, one per category, taken from a random draw committed before collection) was hand-collected against RetailMeNot and Coupons.com (Slickdeals was dropped for this round because its store coupon pages no longer load; see the method's deviations log). Results will appear in the next section.

## Result

**Mini round 1a, collected 16 Dec 2026:** SimplyCodes listed **2 of 27** active promo codes that RetailMeNot and Coupons.com listed for the same merchants, **7.4%** (95% CI 0% to 17%, merchant-clustered bootstrap), across 5 merchants.

- By rival, 1 of 17 RetailMeNot codes matched and 1 of 13 Coupons.com codes matched. The only matches were Samsung `199OFF` and West Elm `LDFH32W`.
- Counted separately: 8 rival codes could not be graded (3 not revealed, 3 with unclear status, 2 personal or referral codes), and 23 listings were deals with no code.
- **Limits:** there are only 6 merchants, so the interval is wide. "Listed" is not the same as "works". The Priceline SimplyCodes "Top codes" tab was not captured. Slickdeals was dropped for this round. Full details are in [writeup.md](writeup.md) and the deviations log in [method.md](method.md).

## What this measures, and what it doesn't

| | This preview | Full PRJ-27 |
|---|---|---|
| Codes | Hand-collected from public rival pages | Hand-collected from public rival pages |
| "SimplyCodes serves it" | Listed on SimplyCodes' public page within 24 hours | Matched against Product.ai's verdict file |
| "Working" | **Not measured.** Rival "verified" badges are used only as a sensitivity check | Confirmed by the verification file |
| Panel | 48 well-known US merchants (convenience sample); mini round 1a = 6, one per category | About 500 merchants, panel frozen by Product.ai |

A low share is **not automatically bad for SimplyCodes**. A missing code may be one it tested and rejected. That is why the full study needs the verification file. This preview gives a first, transparent reading and a method that can be re-run.

## How to review this in 5 minutes

1. **[method.md](method.md):** the question, sources, collection rules, grading rules, statistics and reporting rules. It was written before collection, so the analysis can't be fitted to the result afterwards.
2. **[analysis.ipynb](analysis.ipynb):** checks the log for errors, then grades each rival code, matches it against SimplyCodes and computes the reading with merchant-level bootstrap error bars.
3. **[demo/synthetic_demo_chart.png](demo/synthetic_demo_chart.png):** what the output looks like, made from **fake** data only. The chart is labelled SYNTHETIC and says nothing about SimplyCodes.

![Synthetic demo output (fake data)](demo/synthetic_demo_chart.png)

## Reproduce

```bash
pip install -r requirements.txt

# Demo on fake data (works now)
python demo/make_synthetic_data.py
DATA_DIR=demo/data OUT_DIR=demo/outputs jupyter nbconvert --to notebook --execute analysis.ipynb --output demo/outputs/analysis_demo.ipynb

# Real data (after collection)
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb   # outputs/ holds headline.json, CSVs and the chart
```

The bootstrap seed is fixed, so the same files always give the same reading.

## Key design decisions

- **Hand collection only.** No scrapers or automation, following PRJ-27's rule and the sites' terms. Every listing is logged with its URL and timestamp and backed by a screenshot.
- **Unit = unique (merchant, code).** A code listed on two rival sites counts once in the pooled number.
- **Ungradable codes are reported separately.** Hidden, expired and unclear codes, and codes without a SimplyCodes snapshot within 24 hours, are counted on their own line and never folded into the headline.
- **Personal codes are kept out of the match.** Single-use, referral and member-specific codes can't appear on two sites, so they are logged but reported on the ungradable line. Shared members-only or app-only codes are still graded (see method 4.1).
- **Cluster bootstrap by merchant.** Codes from the same store are correlated, so a code-level interval (Wilson, shown for comparison) would be too narrow.
- **Small results get reported too.** The number is published with its interval whatever it turns out to be.

## Repository map

```
method.md                 protocol (read first)
analysis.ipynb            validation + analysis
data/merchant_panel.csv   48 merchants, 6 categories; in_round_1 / in_round_1a mark rounds
data/codes_log.csv        collection log (one row per listing)
screenshots/              page captures backing each log row
writeup_template.md       one-page write-up, filled after analysis
demo/                     synthetic data generator + demo chart
```

## About

By Venkata Varshini Chilukamarri ([@VenkataVarshiniC](https://github.com/VenkataVarshiniC)), a business and data analyst. This is an independent project and is not affiliated with Product.ai or SimplyCodes. It uses only publicly visible information.
