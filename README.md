# Rival coverage: a public-data preview

**Question:** Of the promo codes that rival coupon sites list for a merchant, what share does [SimplyCodes](https://simplycodes.com) also list at the same time?

This is a small, independent version of Product.ai's open mission [PRJ-27, "Measure how SimplyCodes stacks up against rival sites"](https://product.ai/join/missions/PRJ-27-simplycodes-working-code-rate-lift/). The PRJ-27 mission page says Product.ai has already measured two of its three coverage numbers, but not *rival coverage*. This project collects that number from public pages only, using a protocol written down before any data was collected.

> **Status:** mini round 1a (6 merchants, one per category, from a random draw committed before collection) is collected and analysed, and its codes were revisited about a week later. Rivals: RetailMeNot and Coupons.com. Slickdeals was dropped because its store coupon pages no longer load (see the deviations log in [method.md](method.md)).

## Results at a glance

| Question | Result | Date |
|---|---|---|
| Does SimplyCodes list the codes its rivals list? | **2 of 27** (7.4%, 95% CI 0% to 17%) | 16 Dec 2026 |
| Are the same codes still listed a week later? | **36 of 43** (84%, 95% CI 75% to 92%) | 23 to 24 Dec 2026 |

Both are small pilots on 6 merchants, and both measure what is *listed*, not what works at checkout.

## Claim tested

| | |
|---|---|
| **Claim** | Coupon sites largely list the same codes, so a shopper on SimplyCodes sees most of what rival sites show. |
| **Test** | For 6 randomly drawn merchants, log every code on RetailMeNot and Coupons.com, then check whether SimplyCodes listed the same code within 24 hours. Rules were written in [method.md](method.md) before collection. |
| **Evidence** | SimplyCodes listed **2 of 27** active rival codes, **7.4%** (95% CI 0% to 17%, merchant-clustered bootstrap), across 5 merchants with gradeable codes. Collected 16 Dec 2026. Source: [outputs/headline.json](outputs/headline.json), from [data/codes_log.csv](data/codes_log.csv). |
| **Limit** | 6 merchants, so the interval is wide. "Listed" is not "works": codes were not tested at checkout. Priceline's SimplyCodes "Top codes" tab was not captured. Page screenshots are held privately, not in this repo (see below). |

The claim is **not supported** at these merchants: the sites mostly list *different* codes. Whether that is a gap or SimplyCodes rejecting codes that don't work needs Product.ai's verification file.

## Result details

- By rival, 1 of 17 RetailMeNot codes matched and 1 of 13 Coupons.com codes matched (a code on both rivals counts once in the pooled 27). The only matches were Samsung `199OFF` and West Elm `LDFH32W`.
- At Factor and Priceline, SimplyCodes showed only deals and no codes in what was captured. Without those two merchants the share is 2 of 18 (11%).
- Using only codes a rival marked "verified", the share was 1 of 12 (8%), close to the headline.
- Counted separately: 8 rival codes could not be graded (3 not revealed, 3 with unclear status, 2 personal or referral codes), and 23 listings were deals with no code.
- Full write-up: [writeup.md](writeup.md).

## Evidence held outside the repo

Each row of `data/codes_log.csv` records the page URL and visit time. The page screenshots taken during collection are **not published here**, because they capture third-party pages. They are held privately and are available on request. Until they are shared, the log is the public record, and visit times are noted in the log as approximate.

## What this measures, and what it doesn't

| | This preview | Full PRJ-27 |
|---|---|---|
| Codes | Hand-collected from public rival pages | Hand-collected from public rival pages |
| "SimplyCodes serves it" | Listed on SimplyCodes' public page within 24 hours | Matched against Product.ai's verdict file |
| "Working" | **Not measured.** Rival "verified" badges are used only as a sensitivity check | Confirmed by the verification file |
| Panel | 48 well-known US merchants (convenience sample); mini round 1a = 6, one per category | About 500 merchants, panel frozen by Product.ai |

A low share is **not automatically bad for SimplyCodes**. A missing code may be one it tested and rejected. That is why the full study needs the verification file. This preview gives a first, transparent reading and a method that can be re-run.

## One week later: are the same codes still listed?

I revisited the 47 codes that the three sites listed as active on 16 December, overnight on 23 to 24 December. **36 of the 43 codes I could determine (84%) were still listed** (95% CI 75% to 92%, merchant-clustered bootstrap).

| Site | Codes followed | Still listed | Gone | Not determined |
|---|---|---|---|---|
| SimplyCodes | 17 | 12 | 3 | 2 |
| RetailMeNot | 17 | 15 | 2 | 0 |
| Coupons.com | 13 | 9 | 2 | 2 |
| **Total** | **47** | **36** | **7** | **4** |

- **Range:** counting the 4 undetermined codes either way gives 77% to 85% of all 47.
- **Limit:** "listed" is not "works", and 6 merchants is too few to rank the sites. All 7 "gone" answers are my own report without a screenshot. 33 of the 36 "still listed" answers were checked against screenshots.
- **See the data:** [Excel workbook](lifespan/revisit/revisit_results.xlsx) with a summary and every code, or the [CSV](lifespan/revisit/revisit_log.csv). The rules and what changed are in [lifespan/revisit/method.md](lifespan/revisit/method.md).

## Next question: how long does a working code keep working?

The closest public figure I found, a median of about 7 days, counts only codes that failed. If 20% of codes had not failed yet, the median could be past 14 days. [lifespan/](lifespan/) has that check, two patterns from the revisit worth testing, and a design for the full study.

## How to review this in 5 minutes

1. **[method.md](method.md):** the question, sources, collection rules, grading rules, statistics and reporting rules. It was written before collection, so the analysis can't be fitted to the result afterwards.
2. **[analysis.ipynb](analysis.ipynb):** checks the log for errors, then grades each rival code, matches it against SimplyCodes and computes the reading with merchant-level bootstrap error bars.
3. **[outputs/rival_coverage.png](outputs/rival_coverage.png):** the result chart, made from the real round 1a log.
4. **[lifespan/revisit/revisit_results.xlsx](lifespan/revisit/revisit_results.xlsx):** the one-week revisit, code by code.

![Share of rival codes also listed on SimplyCodes, round 1a](outputs/rival_coverage.png)

## Reproduce

```bash
pip install -r requirements.txt

# Demo on fake data (works now)
python demo/make_synthetic_data.py
DATA_DIR=demo/data OUT_DIR=demo/outputs jupyter nbconvert --to notebook --execute analysis.ipynb --output demo/outputs/analysis_demo.ipynb

# Real data (mini round 1a)
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb   # outputs/ holds headline.json, CSVs and the chart
```

The bootstrap seed is fixed, so the same files always give the same reading.

## Key design decisions

- **Hand collection only.** No scrapers or automation, following PRJ-27's rule and the sites' terms. Every listing is logged with its URL and visit time. Screenshots were taken but are held privately (see above).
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
screenshots/              empty here; captures held privately, available on request
lifespan/                 follow-up: how long codes last, the one-week revisit and its Excel workbook
writeup.md                one-page write-up of mini round 1a
outputs/                  headline.json, tables and chart from the notebook
writeup_template.md       blank template for later rounds
demo/                     synthetic data generator (for testing the notebook)
```

## About

By Venkata Varshini Chilukamarri ([@VenkataVarshiniC](https://github.com/VenkataVarshiniC)), a business and data analyst. This is an independent project and is not affiliated with Product.ai or SimplyCodes. It uses only publicly visible information.
