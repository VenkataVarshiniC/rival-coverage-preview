# Rival coverage, preview reading: method

**Author:** Venkata Varshini Chilukamarri · **Status:** frozen protocol, committed before any data was collected · **Version:** 1.2

## 1. Question

Of the promo codes that rival coupon sites list for a merchant, what share does SimplyCodes also list at the same time?

This is a public-data preview of Product.ai mission PRJ-27, "rival coverage". The full mission matches rival codes against Product.ai's private verification file, which confirms which codes *work*. I don't have that file, so this study measures a weaker quantity:

> **Rival coverage (listed):** the share of unique, active, visible rival codes that SimplyCodes also lists, in a snapshot of the same merchant taken within 24 hours.

It does **not** show whether any code works at checkout. A code SimplyCodes leaves out may be one it tested and rejected. So a low share is not automatically bad for SimplyCodes, and the write-up must say this.

## 2. Sources

| Role | Site | `source` value |
|---|---|---|
| Reference | SimplyCodes | `simplycodes` |
| Rival | RetailMeNot | `retailmenot` |
| Rival | Coupons.com | `couponscom` |
| Rival | Slickdeals (not collected in round 1a, see section 8) | `slickdeals` |

Honey is left out because its codes appear mostly inside its browser extension, not on public pages. If the rival set changes, update this table and `RIVALS` in the notebook before collecting.

## 3. Merchant panel

`data/merchant_panel.csv` has 48 well-known US merchants, 8 in each of 6 categories: apparel, beauty, electronics, home, food delivery, and travel and services. Round 1 drew a random 18 of them (`in_round_1 = Y`), and the mini round 1a collects 6 of those, one per category (`in_round_1a = Y`). See section 8.

- This is a **convenience sample**, chosen because these merchants are well known and usually have codes. It is not a random sample of SimplyCodes' 500,000+ merchants. Results describe this panel only.
- Freeze the panel before collecting. If a merchant must be dropped, set `in_panel` to `N` and write the reason in `exclusion_reason`, for example "merchant site down for the whole window". Never drop a merchant because of its result.
- A merchant with **no SimplyCodes page** stays in the panel. Its rival codes count as not listed on SimplyCodes.

## 4. Collection protocol

**Everything is collected by hand from public pages. Use no scripts, scrapers or browser automation**, following PRJ-27's rule, and the sites' terms.

For each merchant:

1. Open the SimplyCodes page and each rival page **in the same sitting**. All must fall within 24 hours. The panel's `*_page_url` columns already hold a link for each site. SimplyCodes links were all confirmed. For the others, `links_note` says which are best guesses. If a link is wrong, find the store page by searching that site and correct the URL in the panel. Only log `no_page` after a search on that site turns up nothing.
2. Log **one row per listing** in `data/codes_log.csv`. Record every listing on the page, not only the ones that look good.
3. If a page has no listings, log one row with `listing_type = none`. If the merchant has no page on that site, log one row with `listing_type = no_page`. This records that you checked.
4. Take a full-page screenshot of every page. Save it as `screenshots/<merchant_id>_<source>_<YYYYMMDD>.png`.
5. **Do not** test codes at checkout and do not buy anything. The question is about listing, not working.

### Log columns

| Column | What to put |
|---|---|
| `obs_id` | Unique id: O0001, O0002, … |
| `merchant_id` | From the panel, e.g. M001 |
| `source` | `simplycodes`, `retailmenot`, `couponscom`, `slickdeals` |
| `collected_at` | When you viewed the page, ISO 8601 with offset, e.g. `2026-12-13T14:05-05:00` |
| `page_url` | The page the listing was on |
| `listing_type` | `code` (code visible), `hidden` (code needs a click-out you didn't do, or it never revealed), `deal` (no code needed), `none`, `no_page` |
| `code_raw` | The code exactly as shown (required when `listing_type = code`) |
| `offer_text` | The offer as shown, e.g. "20% off sitewide" |
| `listing_status` | `active`, `expired` (site marks it expired), `unclear` |
| `code_scope` | `public` (anyone can use it), `restricted` (one shared code, but only for members, app users, new customers, students and so on), `unique` (single-use, referral or personal code generated for one person). See 4.1 |
| `rival_verified_badge` | `Y` or `N` if the rival shows a "verified"/"tested" badge, `NA` for SimplyCodes |
| `notes` | Anything unusual |

### 4.1 Restricted and unique codes

Some listings are codes generated for one person, such as a long random members-only code like `MPVR8R9CZ13N`. These codes cannot appear on another site, so they could never match and would push the share down unfairly.

- **How to tell:** reload the page in a private window, or reveal it again later. If the code changes, or the listing says single-use, referral or "your code", it's `unique`. If everyone sees the same string, it's `public` or `restricted`.
- **Unique codes are logged but not graded.** On rival sites they count on the ungradable line ("single-use or personal code"). On SimplyCodes they are counted separately.
- **Restricted codes are graded** like public ones, because the same string can appear on several sites. The notebook reports how many there were.

Tip: you can import the CSV into Google Sheets to collect, then export it back to CSV. Keep the column names unchanged.

## 5. Grading rules (implemented in `analysis.ipynb`)

1. **Normalise** codes: remove whitespace and convert to upper case. `save20` and `SAVE 20` count as the same code.
2. **Out of scope:** `deal` listings have no code. They are counted, not graded.
3. **Ungradable**, reported on a separate line with the reason:
   - `hidden`: the code was not revealed
   - `code_scope = unique`: single-use or personal code (see 4.1)
   - listed as `expired` by the rival
   - status `unclear`
   - no SimplyCodes snapshot of that merchant within 24 hours
4. **Gradeable:** an active, visible rival code with a SimplyCodes snapshot within 24 hours.
5. **Match:** the gradeable code appears on SimplyCodes for the same merchant, within 24 hours, and is not marked expired there.
6. **Unit:** a unique (merchant, code) pair. A code listed on two rivals counts once in the pooled reading, and once for each rival in the per-rival breakdown.

## 6. Statistics

- **Headline:** pooled share = matched ÷ gradeable unique codes.
- **Error bars:** 95% percentile interval from a **merchant-level cluster bootstrap**: 10,000 resamples of merchants with replacement, seed 20261209. Codes from the same merchant are correlated, so a code-level interval would be too narrow. A Wilson interval is shown only for comparison.
- **Breakdowns:** the same reading by rival and by category. With about 8 merchants per category, these are directional only.
- **Sensitivity:** the same reading using only codes that carry a rival "verified" badge. This is a rough stand-in for "working".

## 7. Reporting rules

- Report the number with its date range and interval, whatever it is. Small or unflattering numbers are reported as they are.
- Report ungradable and out-of-scope counts beside the headline, never folded into it.
- List every excluded merchant and every protocol deviation in section 8.

## 8. Deviations log

| Date | What changed | Why |
|---|---|---|
| 2026-12-09 | Added `code_scope` column and the rule for unique codes (4.1). Prefilled store links in the panel | The first merchant (Old Navy) showed a members-only personal code, before any analysis was run |
| 2026-12-10 | Round 1 (this preview reading) uses 18 of the 48 merchants, 3 per category, drawn at random before any collection with Python `random.Random(20261209).sample(merchants_in_category, 3)`, categories in alphabetical order and merchants in `merchant_id` order. They are marked `in_round_1 = Y` in the panel. The other 30 stay in the panel (`in_panel = Y`) for a later round and are not exclusions. The analysis will restrict to `in_round_1 = Y` | One person collecting by hand. 48 merchants × 4 sites is about 8 hours, so the full panel is split into rounds. The draw is random and recorded before collection, so the subset cannot be fitted to the result |
| 2026-12-16 | Round 1 is cut to a mini round, `1a`: 6 merchants, one per category, before any collection. Each is the **first merchant drawn** in its category in the round-1 draw above (same seed and call), so no new choice was made: M005 Levi's, M014 Dermstore, M021 Samsung, M028 West Elm, M038 Factor, M044 Priceline. They are marked `in_round_1a = Y`. The analysis restricts to them by default. The other 12 round-1 merchants are not exclusions and can be collected later | Not enough collection time for 18 merchants. With only 6 merchant clusters, the bootstrap interval will be wide and the per-category breakdown is one merchant each, so it is reported as descriptive only |
| 2026-12-16 | Slickdeals is dropped as a rival for mini round 1a. Round 1a compares SimplyCodes with RetailMeNot and Coupons.com only. The two Slickdeals rows already logged (Levi's, Dermstore, both `no_page`) stay in the log as an audit trail; Slickdeals was not collected for the other four merchants. No code was graded before this decision | During collection the panel's Slickdeals store-coupon URLs failed, and searching Slickdeals returned community deal posts rather than a store coupon list, so there was no page comparable to the other sites. Decided before any analysis was run on timestamped data |
| 2026-12-16 | Priceline's SimplyCodes page was captured on its Best deals tab only. Its Top codes tab was not captured, and the collector chose not to revisit it. Priceline stays in the analysis; any rival Priceline code that the Top codes tab might have listed is counted as not on SimplyCodes | Collection time. Recorded as a limit: Priceline's 5 gradeable rival codes may undercount SimplyCodes. Without Priceline the reading is 2 of 22 |
| 2026-12-16 | Screenshots (step 4 of collection) are not published in `screenshots/`. They are held privately by the collector and available on request | They show third-party pages. The public record is the log's URL and visit time for each row; visit times are approximate, as each row's notes say |

## 9. How to re-run

1. Put `merchant_panel.csv` and `codes_log.csv` in `data/`.
2. `pip install pandas numpy matplotlib jupyter`
3. Open `analysis.ipynb` and run all cells. It analyses mini round 1a by default; set `ROUND=1` for the 18-merchant round or `ROUND=all` for every merchant with `in_panel = Y`. The notebook stops with a list of errors if the log is malformed.
4. Outputs appear in `outputs/`: `headline.json`, `coverage_by_rival.csv`, `coverage_by_category.csv`, `ungradable_by_reason.csv`, `rival_code_table.csv` and `rival_coverage.png`. The fixed seed makes the reading reproduce exactly.
