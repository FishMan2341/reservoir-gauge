# Data for reuse
Small derived files. No raw data. Times are UTC. Energy is MWh at the grid connection unless a name says otherwise. Shares run from 0 to 1. Empty means not known.

**Measured** columns come straight from public filings. **Inferred** columns need the rebuilt level and carry a band of ±1,200 MWh. Show the band and the caveats in `test_summary.json` wherever you show the level.

## Credits, to show with anything made from these files
- Contains BMRS data © Elexon Limited copyright and database right 2026. Link the [licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/).
- Contains modified Copernicus Sentinel data [year of the image]. For the set: 2019 to 2026.
- For `crosscheck_dukes.csv`: Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- For `crosscheck_arup_2024.csv`: two columns quote tables 5 and 6 of Arup's [note for Ofgem](https://www.ofgem.gov.uk/sites/default/files/2026-12/Technical%20Note%20Availability%20Analysis%20to%20Inform%20Special%20Licence%20Conditions.pdf), P02, 27 November 2026. Arup wrote it for Ofgem and accepts no liability to others.

The MIT licence covers the code, not these files.

## Level over time
**`level_daily.csv`**, one row per UTC day, 1 February 2019 to 30 November 2026.

| Column | Kind | Meaning |
|---|---|---|
| `date_utc` | | Day |
| `level_mean_mwh`, `level_min_mwh`, `level_max_mwh` | inferred | Over the day's 48 half hours |
| `level_1600_mwh` | inferred | At 16:00 |
| `level_1600_low_mwh`, `level_1600_high_mwh` | inferred | Band around the 16:00 level, held between 0 and 9,100 |
| `declared_1600_mw` | measured | Sum of the six units' declared maximum output at 16:00 |
| `output_mwh`, `pumping_mwh` | measured | Metered. Pumping leaves out draws under 10 MWh per unit per half hour |
| `settled` | | **False: do not show the level.** The day is too near either end of the data. Settled from 26 February 2019 to 25 October 2026 |
| `half_hours_with_missing_readings` | | 48 on 4 March 2020 only |

**`level_halfhourly_2026-07.csv`**, 6 to 19 July 2026. `time_end_utc` marks the end of each half hour. `level_mwh`, `low_mwh`, `high_mwh` inferred. `output_mwh`, `pumping_mwh` measured. Three of the images fall in this fortnight.

## Satellite
**`satellite_observations.csv`**, one row for each of 1,094 Sentinel-2 scenes, used or not.

| Column | Meaning |
|---|---|
| `scene_id`, `time_utc` | Sentinel-2 L2A scene |
| `period` | `calibration` (2019 and 2020) or `unseen` (2021 to 2026, never used to build the method) |
| `used`, `reason` | Whether it counted, and why not. 23 calibration and 41 unseen scenes were used |
| `area_ha` | Water area in hectares. Where `used` is False it is only a reading that failed a quality rule |
| `sectors_visible` | Shoreline sectors clear of cloud, out of 16. 12 were needed |
| `area_ha_after_test` | 15 clear scenes the rule dropped, read after the test. Not part of the result |
| `inferred_mwh` | Inferred level at that moment, for used scenes |
| `lake_state` | Scenes with the same number show the same motionless lake. 34 states among the 41 |
| `level_from_area_mwh` | Area turned into energy with the curve fitted on calibration scenes. Compare with `inferred_mwh` |
| `note` | The 2023 shutdown, and the one misread image |

**`images/`**, 11 dates from high to low. `lake-DATE.jpg` is 880 × 880 pixels and 1,100 m across, north up, all on the same grid. `water-DATE.png` is a transparent overlay of the water found, on the same grid. **`images/manifest.json`** lists for each: `file`, `water_overlay`, `scene_id`, `time_utc`, `area_ha`, `inferred_gwh`, `share_full`, `period`, `credit`. They were picked by eye as an illustration and are not the test.

## Report tables
One folder each for `dinorwig/`, `ffestiniog/`, `cruachan/` and `foyers/`, written by `reservoir-gauge report`.

| File | Kind | Rows |
|---|---|---|
| `report.md`, `report.json` | | Everything. The JSON holds each table's title, source and definition |
| `operation.csv` | measured | Year: output, pumping, efficiency, cycles, load factor, starts. Cruachan and Foyers have `output_over_pumping` instead of an efficiency, because rain fills their lakes |
| `declared.csv` | measured | Year: declared output, share of rating, units at zero |
| `unit_availability.csv` | measured | Year: share of half hours each unit declared any output |
| `unit_outages.csv` | measured | Spell of 14 days or more at zero, with the operator's stated cause |
| `standstills.csv` | measured | Spell of 3 days or more with no pumping or output |
| `backed_hours.csv` | inferred | Year: hours of declared output covered by stored energy at 16:00. Dinorwig only |
| `time_at_level.csv` | inferred | Year: share of time in each fifth of the range. Dinorwig only |

2019 starts on 1 February and 2026 ends on 30 November. `_low` and `_high` columns move the level by the band.

## Other tables
- **`benchmark.csv`** (measured): plant and year, the same measures at all four plants. `ratio_is_an_efficiency` is False where rain fills the lake.
- **`crosscheck_dukes.csv`** (measured): the four meters added up beside government totals, in GWh. `all_draw_gwh` includes machines spinning in air and is the like-for-like of `dukes_input_gwh`.
- **`crosscheck_arup_2024.csv`** (measured): hours each of 16 units declared zero in 2024, beside Arup's count for the six it sampled.
- **`operator_storage_notices.csv`**: the seven dates with outage notices that mention the lake or storage, one row a date. `from_utc` and `to_utc` are rounded outward to the half hour. `operator_said` is a quotation, `implies` is this project's reading of its direction, `inferred_mwh_at_start` and `share_full` are inferred, A `share_full` near 0 means at or near empty, since the band is 13 points either way. `share_of_all_time_lower` is the share of all half hours with a lower level. Checked after the test.
- **`test_summary.json`**: the test, every method compared, the other lakes, the band and the caveats to show. Copied from the frozen output by script.
