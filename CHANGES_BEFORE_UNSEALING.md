# Referee changes made before any holdout value was read (2026-12-26)
The discovery numbers were reproduced exactly from the original code: r 0.964 on 23 images, 0.937 on all 28 usable. None of the changes below alters them.

| # | Problem found | Change |
|---|---|---|
| 1 | **The error in GWh leans on the gauge.** Lake area is turned into energy by a curve fitted to the gauge itself, so the scoring scale was built from one of the contestants. The correlation is not affected. | New gate **A2b**: every method predicts lake area in hectares through a straight line fitted on discovery. The target is then purely what the satellite saw. The same 40% and 20% bars apply. The original GWh gate stays |
| 2 | **The baselines could not see the future, the gauge could.** The hindsight gauge uses later meter data, the net-flow baselines do not. | New gate **A4**: the gauge must also beat the best of three simple baselines that do see the future (cumulative net pumping minus its centred 7, 14 or 30-day average), interval above zero |
| 3 | The plain clipped balance run both ways was only in the log. It reaches 0.959 against 0.964, so the filter adds almost nothing. | Now computed and reported beside the gauge, with the one-way version (0.892) and a causal gauge (0.918) |
| 4 | **Same-day image pairs.** 60 of 839 holdout scenes are second looks on a date already covered, 28 seconds to 10 minutes apart. Discovery had none. | One image per date: the earliest usable one. All lakes |
| 5 | A failed download silently dropped an image, so the network could decide the sample. | Five rounds of retries, failures listed |
| 6 | Missing meter data are treated as zero flow without a word. Elexon has no Dinorwig data for 4 March 2020, one day before a discovery image. | Treatment kept (it can only hurt the gauge), now counted, with a check that leaves out images within 3 days after a gap |
| 7 | The lake-quality rule needs the always-wet core to stay dark. A lake lower than ever seen in discovery would be thrown out as if cloudy, hiding just the days that test the gauge most. | Rule kept. Dropped scenes that the cloud flag calls clear are counted, with the gauge level on those days |
| 8 | The 12-of-16 sector rule was set after seeing the comparison. | Rule kept for the pass test, since it is automatic. The looser rule (6 sectors) is reported too, and a version with images at least 7 days apart |
| 9 | A crash at a second lake would have lost the primary result. | Caught and reported as a crash |

**Pass rule now:** A1, A2, A2b, A4 and at least 40 images. Every original condition is still there, so it is stricter.

## Checked and fine
- **Leakage from satellite to gauge:** none. The gauge reads the meter only. Its 9,000 MWh range came from the meter and the published 9.1 GWh.
- **Time:** meter stamps are half-hour ends in UTC, checked across the March 2020 clock change. Image times are UTC. Moving the gauge by half an hour either way does not improve the match (0.964 at zero, 0.888 at +2 h).
- **Units:** the Elexon register lists six Dinorwig units, four at Ffestiniog, four at Cruachan. The separate Cruachan station-load unit is left out. Negative readings are pumping. Draws under 10 MWh per half hour are motors spinning in air (4% of draw) and are not counted as pumping.
- **Images:** all scenes carry the same published scaling. One tile, one catalogue. Processing versions rise from 5.00 to 5.13 in the holdout, and Sentinel-2C joins in 2024.
- **Dependence:** intervals resample whole calendar months. The shift test moves the whole gauge by whole days.
- **Discovery meter file:** it holds one half hour of 2021 (ending 00:30 on 1 January). No effect.
- **After 2020:** units are being refurbished and press headlines report drawdowns for inspections in 2023. No date is excluded and no setting changed. If this breaks the gauge, it fails.

## Seen before the test
Catalogue metadata for the holdout (scene names, times, cloud percentages), and headlines that lake levels at the site were changed for inspection in 2023. No meter value and no pixel.
