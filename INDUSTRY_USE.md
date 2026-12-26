# Which decisions could this serve? Written before the test
The level did **not** help forecast evening output, overnight pumping or evening price, in about 100 comparisons. So no trading claim. These slower questions are descriptive. Each gets a few plain measures from `code/industry.py`, by year, with no forecast and no test.

| Decision | Who | Measures |
|---|---|---|
| Storage asset due diligence | Infrastructure investor, lender | Yearly output, yearly pumping, equivalent full cycles per year |
| Efficiency benchmark | Investor, owner of a rival design | Yearly round-trip efficiency, with and without the power drawn while spinning in air |
| How much declared power is backed by stored energy | Capacity-market and adequacy analyst | At 16:00 UTC: median hours of stored energy at declared power, share of days under 4 h and under 2 h |
| Derating and availability | Investor, adequacy analyst | Declared power as a share of 1,728 MW, share of days with a unit declared at zero |
| How the range is used | Developer sizing a new plant | Share of time under 20% and over 80% full, median daily swing |

**Limits.** Efficiency, output, cycles and declared power come straight from Elexon data and do not need the gauge. Only the stored-hours and range rows do. Those rows use the hindsight gauge, so they describe history. The lake and energy scale rests on 9,000 MWh, a figure from the meter and the published 9.1 GWh, not on a satellite measurement. Nobody in the industry has been asked whether this is useful.
