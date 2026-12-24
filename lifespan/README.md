# How long does a working promo code keep working?

**Short answer:** I could not find a published answer. The closest public figure I found, a median of about 7 days, counts only codes that failed. If one in five codes had not failed yet, that median could be past two weeks.

![Share of codes still working under three assumptions](outputs/sensitivity.png)

## Claim tested

| | |
|---|---|
| **Claim** | "Promo codes last about 7 days" ([SimplyCodes, May 2026](https://simplycodes.com/blog/how-long-do-promo-codes-last)). |
| **Test** | Take the published lifespan table and ask how the median moves if some codes had not failed yet. |
| **Evidence** | The table covers 23,107 codes that each got a success report and a later failure report. The article says codes that never failed are excluded. The median passes 14 days once 20% of all codes are left out, 28 days once 33% are, and 90 days once 44% are. Source: [outputs/sensitivity.csv](outputs/sensitivity.csv). |
| **Limit** | This is a what-if, not a new lifespan estimate. It assumes the left-out codes outlasted the median. The real left-out share is not public. Some left-out codes may have died with nobody reporting it, which would pull the other way. |

## Three published clocks, three different questions

| SimplyCodes study | What it times | Result |
|---|---|---|
| [How long do promo codes last?](https://simplycodes.com/blog/how-long-do-promo-codes-last) | First success report to first failure report, failed codes only | Median about 7 days |
| [Why do promo codes expire?](https://simplycodes.com/blog/live-data/why-do-promo-codes-expire) | First seen to the end date the code declares | 80.9% end within a month |
| [How long do Black Friday codes last?](https://simplycodes.com/blog/live-data/how-long-black-friday-codes-last) | First copy to last copy, working or not | 36.2% of ordinary codes still being copied after 30 days |

A shopper's question is a fourth one: *this code worked today, so will it work next week?* Answering it needs dated checkout tests, with codes that are still working kept in the count.

## How the full study would work

1. Start each code's clock at its first passed checkout test.
2. End it between the last pass and the first confirmed failure, because the exact moment is not seen.
3. Keep codes that are still working, or that stopped being tested, as "at least this long".
4. Estimate the share still working after 1, 7, 14 and 30 days with a survival curve, with intervals grouped by store.
5. Check whether codes that get retested often differ from codes that don't.

## Pilot: the December 16 codes, a week later

**At least 33 of 47 codes (70%) were still listed on the same page about a week later.** The other 14 could not be determined, so the true share is between 70% and 100%.

| Site | Codes followed | Confirmed still listed | Not determined |
|---|---|---|---|
| SimplyCodes | 17 | 12 | 5 |
| RetailMeNot | 17 | 12 | 5 |
| Coupons.com | 13 | 9 | 4 |
| **Total** | **47** | **33** | **14** |

- **What it covers:** codes this repo logged as active on 16 December 2026, revisited overnight on 23 to 24 December, at 6 stores.
- **What it can't say:** whether any code was removed, or how the sites compare. The screenshots show only part of each page, so a missing code could not be confirmed as gone.
- **Listed is not working.** No code was tested at checkout.
- **Small sample:** resampling the 6 stores moves the 70% lower bound anywhere from 45% to 83%.

The rules were written before the revisit, and the changes to them are logged in [revisit/method.md](revisit/method.md). Data: [revisit/revisit_log.csv](revisit/revisit_log.csv).

## Reproduce

```bash
python lifespan/sensitivity.py          # table and chart
python lifespan/revisit/revisit.py      # revisit result
```

Published figures were read in December 2026. The live pages update, so later numbers may differ.
