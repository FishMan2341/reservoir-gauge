# Reservoir Gauge: candidate for one confirmation run

Status: accuracy survives discovery. **Usefulness for traders failed on discovery and is not claimed.** Holdout unopened.

## Claim (one sentence)
The energy stored in Dinorwig's upper lake can be reconstructed from the station's public half-hourly meter alone, closely enough that it tracks the lake's area seen by Sentinel-2 in years never used to build it.

## Mechanism
Pumping raises the lake, generating lowers it. Round-trip efficiency is total output divided by total pumping, because over a year the lake neither fills nor empties. The lake cannot go below empty or above full, and each contact with a limit removes accumulated error. A grid filter carries the full probability distribution. The hindsight version also runs the filter backwards from the future.
Motors spinning in air (draw up to 10 MWh per half hour per unit) are not counted as pumping.

## Discovery evidence (Dinorwig, Feb 2019 to Dec 2020)
| Estimate | r with lake area, 23 images | Error, GWh |
|---|---:|---:|
| Gauge, hindsight | 0.96 | 0.37 |
| Gauge, live (meter 7 days late, then schedules) | 0.91 | 0.60 |
| Fixed 75% efficiency with clipping, meter to now | 0.89 | 0.66 |
| Net pumping, best of 24/48/120/168 h | 0.77 | 0.89 |
| Constant | - | 1.42 |

Error is against a level read from the image through a curve fitted on these same images, so it is in-sample. The curve was fitted to the gauge itself, so errors in GWh are not fully independent. The correlation is.
A two-way version of the simple clipped balance reaches 0.96 too. The filter is not the contribution.

## Buyer and decision
Possible users: market monitors, analysts of storage adequacy, modellers who need historical state of energy. In 2019 to 2020 Dinorwig declared 1,500 MW available whether the lake was full or low, and never declared a deliverable volume. At 16:00 the inferred level covered less than 4 hours at that power on 75% of days.
**Not shown:** that this improves any trading decision. The level did not improve forecasts of evening output, overnight pumping or evening price once the last 24 hours of flows were known. No usefulness test is frozen, because none is justified.

## Frozen test
Command, run once: `venv/Scripts/python -W ignore code/confirm.py --unseal`
- Data: Elexon B1610, PN and BOALF; Sentinel-2 collection-1 L2A cloud-optimised files (Earth Search catalogue). Dinorwig 2021-01-01 to 2026-11-30.
- Water rule: near-infrared reflectance below (median of lake core + 0.08), 10 m pixels, frozen masks `data/dino_masks.npz`.
- Image selection, automatic: lake core NIR median <0.05, sd <0.02, 98th percentile minus median <0.04 in NIR and in SWIR. A shoreline sector counts if cloud share <=3%, land at least 0.08 brighter than water, blue <0.16. Keep images with at least 12 of 16 sectors; fill the rest from discovery-fitted lines. No image may be dropped by hand.
- Gauge: capacity 9,000 MWh; efficiency from a centred 365-day balance (hindsight) or trailing 180-day (live); noise 0.04 hindsight, 0.16 causal, 0.24 on schedule hours.
- Area-to-level curve and all baseline scalings: fitted on discovery only.

**Primary, both needed:**
- A1: Pearson r >=0.85, lower end of the 95% month-bootstrap interval >=0.75, and circular whole-day-shift p <0.01.
- A2: error at least 40% below the best simple baseline (constant, net flow 24/48/120/168 h, best chosen on holdout in the baseline's favour), lower end of the interval >20%. This is the minimum useful effect. Fixed 75% with clipping is deliberately not in this list: it is the same water balance in its plainest form, and it is reported separately below.
- Fewer than 40 images: inconclusive, not a pass.

**Secondary, reported whatever happens:**
- A3 live: r >=0.75 and error at least 25% below the best simple baseline, interval above 0. It missed this bar in discovery (33%, interval -4% to 57%).
- Against fixed 75% with clipping: difference and interval. The hindsight gauge also sees later meter data, so a win here is not evidence of a better model.
- B other lakes: Ffestiniog and Cruachan, 2019-02 to 2026-11, automatic mask and capacity, r >=0.70 and shift p <0.01 at each. "Works at other sites" may be said only for sites that pass.

**Failure:** A1 or A2 missed. Then say the discovery result did not hold. No rerun with changed settings.

## Holdout size and power
851 catalogue scenes at Dinorwig from 2021 (only 11 in 2022). Discovery kept 23 of 255, so expect about 75. Simulated power for A1 and A2 together: about 100% if the true error is 0.57 GWh, 90% at 0.75, 50% at 0.90, 7% at 1.10.

## Ways it can still be false or empty
- Units being rebuilt, an inspection drawdown (2023 press headline) or new operating limits could break the 9,000 MWh range or shift the curve.
- Images are almost all April to September, about 11:30 UTC. Winter is untested: on 6 winter images r was 0.83 with two misses of 1.2 and 1.8 GWh.
- The 12-sector rule and the thin-cloud rule were set after seeing the gauge comparison. Without them, r was 0.94 on 28 images, and 0.92 on the first 21 with the cloudy scene left in.
- Image processing baselines change after 2021, which may change cloud flags.
- Cruachan has natural inflow, which the gauge does not model.
- Stored energy may simply be uninteresting to traders, as the discovery tests suggest.

## What is new, exactly
Not new: energy balance with efficiency and clipping (arXiv 2607.13002 does this for Australian batteries); area as a storage proxy (Sentinel-2 reservoir studies); estimating GB pumped-storage energy capacity from schedules (arXiv 2506.04107).
Apparently new: a stored-energy history for a pumped-storage plant from its public meter, checked against its upper lake from space. Searches found no paper, product or repository doing this. That is not proof, and vendors may do it privately.

## Data terms
- Elexon: worldwide, perpetual, commercial use and publishing allowed. State "Contains BMRS data © Elexon Limited copyright and database right [year]" and link the licence.
- Sentinel-2: reproduction, distribution and adaptation allowed. State "Contains modified Copernicus Sentinel data [year]". Read from public AWS buckets, no account.

## Code
`code/confirm.py` (frozen run), `gauge.py`, `live.py`, `schedule.py`, `water.py`, `partial.py`, `fetch_*.py`, `sites.py`. Tests: `code/test_all.py --rehearse`. Hashes: `frozen.sha256`. Versions: `requirements.txt`.
