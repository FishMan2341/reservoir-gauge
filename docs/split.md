# Split, written 2026-12-26 before any new meter or image data were opened

## Discovery (may be viewed, plotted, tuned)
- Dinorwig (Marchlyn Mawr upper lake): meter, schedules and images, every date up to and including 2020-12-31.
  2020 was already burned by slate-c. Earlier years are new but are treated as discovery.
- GB prices, demand, wind and imbalance data up to 2020-12-31.

## Holdout A - later time, same lake (SEALED)
- Dinorwig, scenes and meter from 2021-01-01 onwards.

## Holdout B - other lakes (SEALED, all years)
- Cruachan (Cruachan Reservoir) and Ffestiniog (Llyn Stwlan). Foyers (Loch Mhor) is kept as a stress case only:
  it is a natural-inflow lake and is not part of any pass/fail test.
- Ffestiniog 2020 *meter* data were burned by slate-c (round trip and swing only). No images were seen.

## What is allowed on holdout before the frozen run
- Catalogue metadata: scene IDs, dates, tile-level cloud percentage, sun angle. To estimate sample size only.
- Existence/row counts of meter data. No values, no pixels, no thumbnails, no levels.

## Known leakage, stated up front
- Slate-c confirmed that data exist at Dinorwig 2023 and 2026 and Cruachan 2024, no values seen.
- GB market index prices June 2019 to May 2023 were seen by slate-c in aggregate.
- A 2023 press headline says Marchlyn Mawr was drawn down for inspection. Found by a web search tonight while looking
  up dam data. It is not used for tuning, and any frozen exclusion must be rule-based, not chosen from this knowledge.
- The three water measures of slate-c (0.84, 0.67, 0.40) are known. 2020 images cannot confirm anything.

## Rules
- The gauge never reads satellite data. The water rule is never chosen by its correlation with the gauge.
- Every variant goes in log.md.
