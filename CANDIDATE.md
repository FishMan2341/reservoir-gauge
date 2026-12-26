# Frozen test
**Claim.** The energy stored in Dinorwig's upper lake can be reconstructed from the station's public half-hourly meter alone, closely enough to track the lake's area in Sentinel-2 images from years never used to build it.

**How.** Pumping raises the lake, generating lowers it. Round-trip efficiency is output divided by pumping over a year. The lake cannot go below empty or above full, and each touch of a limit removes accumulated error. The hindsight version, which is the one tested, also uses later meter data.

**Run once:** `python -W ignore code/confirm.py --unseal`, then `code/industry.py`.
- Elexon B1610, PN, BOALF. Sentinel-2 collection-1 L2A from the Earth Search catalogue. Dinorwig, 2021-01-01 to 2026-11-30.
- Water: near-infrared below the lake core's median + 0.08, 10 m pixels, masks fixed on discovery.
- Images, chosen by rule: core median < 0.05, spread < 0.02, no thin cloud (98th percentile within 0.04 of the median in two bands), at least 12 of 16 shoreline sectors clear, one image per date. None may be dropped by hand.
- Gauge: 9,000 MWh range, efficiency from a centred 365-day balance, noise 0.04. All calibration lines and curves fitted on discovery only.

**Pass needs all of these:**
- **A1:** r with lake area at least 0.85, lower end of the 95% interval (resampling calendar months) at least 0.75, and whole-day shift test p < 0.01.
- **A2:** error in GWh at least 40% below the best simple baseline (constant, net pumping over 24, 48, 120 or 168 h, best picked on the holdout in its favour), lower end above 20%.
- **A2b:** the same in hectares, a scale that owes nothing to the gauge.
- **A4:** error in hectares below the best centred net-pumping baseline (7, 14, 30 days), interval above zero.
- At least 40 images. Fewer is inconclusive.

**Reported whatever happens, not part of the pass:** live version (A3: r at least 0.75, error 25% below baseline, interval above 0; it missed this on discovery), one-way and two-way plain clipped balance, causal gauge, looser image rule, images 7 days apart, meter gaps, scenes dropped by the lake rule.

**Second lakes:** Ffestiniog and Cruachan, Feb 2019 to Nov 2026, automatic mask and range, no tuning. Each passes at r at least 0.70 and p < 0.01. "Works at other sites" may be said only for sites that pass.

**If it fails:** say the discovery result did not hold. No rerun with other settings.

**Never claimed:** that the filter beats a plain clipped balance, that any trading decision improves, that the scale in GWh was measured from space.

**Known weak spots.** Nearly all images are April to September around 11:30 UTC. Cruachan has natural inflow the gauge ignores. 2022 has only 11 scenes in the catalogue. Simulated power for A1 and A2 is about 90% with 75 images if the true error is 0.75 GWh, 50% at 0.90.
