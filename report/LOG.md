# What was tried for the tool and asset report
All of this came after the frozen test, on 26 December 2026. It adds to the [research ledger](../RESEARCH_LEDGER.md) and changes no verdict.

- **Method.** The plain two-way 75% balance was chosen because the test had already shown it doing better than the filter. No new method, efficiency or capacity was tried. The capacity moved from the filter's 9,000 MWh to the published 9,100 that the frozen plain balance used.
- **Settled flag.** The gap allowed between a walk that starts empty and one that starts full was first 1 MWh, which left too much unsettled. It is now 100 MWh.
- **Error band.** One rule, one try: the 90% rank of the 41 unseen misses, rounded up to the next 100 MWh. Coverage is 38 of 41 on the images that set it, so it is a description and not a second test.
- **Operator notices.** One check, in `operator_notices.py`. Three of the notices had been seen before the rule was written. Six of six agreed. Score 0.427 out of 0.5, highest among whole-day shifts 0.423.
- **Deliverable energy filings.** Looked up for all 16 pumped-storage units from 29 June to 26 December 2026. None found, against tens of thousands for batteries.
- **Arup comparison.** One try per unit. Total hours matched within 6. The longest spells matched for two units of six.
- **DUKES comparison.** One try. Three gaps above 2% are unexplained.
- **Images.** Eleven dates picked by eye from the clear ones.

## Checked again from primary sources, 26 December 2026
Second download, separate code, documents read in full. Every number in the measured tables was reproduced. These points were corrected:
- **Availability comparison.** The figures hold: 90% for Arup's six units, 62% for all sixteen, same definition. The framing did not. The report now says that Ofgem lowered its target to 90%, that a separate engineering estimate gives 92.1%, that five units in long outages make most of the gap (the other eleven averaged 85%), and that an old fleet under repair is a poor guide to new plants. It is no longer set against the regulator's target in the main findings.
- **Why declared power fell.** Added what the first version missed: National Grid's replacement of the station's cables and substation, two generators at a time, in 2024, 2025 and 2026. The dates match three pairs of long outages. The link is a reading of dates and is labelled so.
- **Deliverable energy filings.** Still none for the 16 units, checked again. The report now says that this is not a failing: the Grid Code leaves pumped storage out of the term the change was written around, unless an owner declares it. The start date was corrected from 30 to 25 June, and "in volume" replaced by a count.
- **Notices.** Six of six stands, and no notice that disagrees was found. The report now gives the band beside "0.4% full", the times, and the withdrawn notice. "Seven notices" became "seven dates" (21 notices).
- **Shutdown levels.** The satellite range for 2023 was misquoted as 6.5 to 7.1 GWh. The data file gives 6.7 to 7.3. "Eleven" images in 2025 are 15, of which the test's rule had dropped 14.
- **Smaller points.** Ofgem will decide by the end of 2027 whether to open another window; it has not said it will. The 100 MW minimum is for established technology, 50 MW for newer. The Cruachan outage is given as Drax's account, with its upgrade of the same units. The efficiency headline now carries the 72% figure too. The README described the band as the smallest that would hold 90% (that would be 1,100 MWh); it is the 38th of 41 misses, rounded up.
- **What was not settled.** Why Arup's longest spells differ from this count for four units. The DUKES gaps in 2022 and 2025. How much of Dinorwig's fall is grid work.

## Audit before release, 26 December 2026
A third set of code, written from the frozen rule, gave r 0.902 for the filter, 0.922 for the plain two-way balance and 0.886 one way, on the same 41 images and 34 lake states. GitHub's push record shows the frozen commit at 09:24:57 UTC and the result at 11:10:05 UTC, and the frozen files match their hashes. The record shows the order of the pushes. It cannot show what was done on the computer before them.

Changed:
- **Headline.** The README led with 0.92, from a version picked after the test. It now leads with 0.90, the version that was tested.
- **Declared power.** Reworded so that it does not read as a fault in the plant.
- **Cruachan.** The failure was put down to rain alone. The automatic size rule (26 GWh against about 7 published) was part of it. The correlation is 0.12 everywhere, not 0.13. The grid fault is given as its owner's account.
- **Filter.** The site said that it weighed "other evidence". It reads only the meter.
- **10.4 GWh.** This was credited to the British Hydropower Association. No primary source was found, so it is now called a secondary figure.
- **Regulator comparison.** Taken off the site. The full context is in the asset report.
- **19 February 2026.** Given as at or near empty (0 to 14%).
