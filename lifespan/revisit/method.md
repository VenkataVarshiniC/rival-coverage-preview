# Revisit: are the December 16 codes still listed?

**Status:** collected on 23 to 24 December 2026 (Eastern time). The rules below were written before the revisit. What changed is under Deviations.

## Question

Of the codes that SimplyCodes, RetailMeNot and Coupons.com listed as active on 16 December 2026, what share does the same page still list as active at the revisit?

"Listed" is not "works". A page can keep a dead code or drop a live one. This pilot measures how fast *listings* turn over. Whether a code still *works* needs checkout test records.

## Baseline

All 47 rows in `data/codes_log.csv` that are a visible code, marked active and not personal: 17 on SimplyCodes, 17 on RetailMeNot and 13 on Coupons.com, across 13 store pages and 6 merchants. A code on two sites is two rows, because each site decides for itself when to drop it.

## Collection, by hand

1. Open each of the 13 pages in `revisit_log.csv` in desktop Chrome, logged out. Do all of them within 24 hours. No scripts.
2. Look through the whole page, including other tabs and any expired section. Reveal codes the same way as on 16 December.
3. For each code, write the visit time in `revisit_time` and one word in `still_listed`:
   - `yes`: the same code is there and not marked expired
   - `no`: the whole page was checked and the code is missing, or it is marked expired (write "expired" in `notes`)
   - `unclear`: the page did not load, or the code could not be revealed
4. Screenshot every page.
5. Don't test codes at checkout.
6. Codes that were not in the 16 December log can be added as extra rows with no `obs_id`. They are left out of the main number. The first capture may have missed some codes, so an extra row is not proof that a code is new.

## Analysis, fixed now

- **Main number:** `yes` ÷ (`yes` + `no`), all sites together.
- **Interval:** 95% percentile bootstrap over merchants, 10,000 resamples, seed 20261209.
- **Shown for description only:** the same share by site, and by whether the rival page showed a "verified" badge on 16 December.
- `unclear` rows are counted beside the result and never folded into it.
- The result is reported whatever it is.

## Limits known in advance

- Six merchants, so the interval will be wide.
- The 16 December pages may not have been captured completely. That doesn't bias this question, because it only follows codes that were seen.
- Codes seen on 16 December were already some unknown number of days old. This is how long listed codes *stay* listed, not their full life.
- The window covers Christmas, when offers change faster than usual.

## Deviations

| Date | What changed | Why |
|---|---|---|
| 2026-12-24 | 14 of 47 codes stay `unclear` and were not rechecked | The screenshots show only part of each page, so a code that isn't visible can't be called gone. The Factor page on Coupons.com has no visit time or screenshot |
| 2026-12-24 | The result is reported as a lower bound, `yes` ÷ all 47, instead of `yes` ÷ (`yes` + `no`) | With partial pages, a code could be confirmed as listed but not as missing. The planned number would be 33 of 33, or 100%, which would look like a finding when it only reflects how the pages were captured |
| 2026-12-24 | The split by "verified" badge is not reported | With no confirmed `no`, it would compare which codes were captured, not which codes lasted |

Every `yes` was checked against the 19 screenshots. They are held privately, because they show third-party pages and one shows what look like personal referral codes.
