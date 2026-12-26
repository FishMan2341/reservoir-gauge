# Result: PASS on the frozen rule, by a thin margin (single run, 2026-12-26)
Frozen at tag `test-freeze` (GitHub release 09:24:59 UTC), run from 09:25:03 UTC. Full output: `out/confirm_run_output.txt`.

Dinorwig, 2021 to 2026, **41 images** in 24 calendar months. The minimum was 40.

| Condition | Needed | Got |
|---|---|---|
| A1 correlation with lake area | 0.85, interval from 0.75 | **0.902**, 0.771 to 0.974, shift p 0.0005 |
| A2 error in GWh below best simple baseline (net pumping, 48 h) | 40%, interval from 20% | **48%**, 28% to 70% (0.87 against 1.68 GWh) |
| A2b same in hectares | 40%, interval from 20% | **47%**, 27% to 70% (1.39 against 2.63 ha) |
| A4 error below best centred baseline (30 days) | interval above 0 | **40%**, 23% to 61% |

## Beside the plain versions
| Estimate | r (95% interval) | Error, ha |
|---|---|---:|
| **Plain 75% balance, run both ways** | **0.922** (0.806 to 0.982) | **1.08** |
| Gauge, hindsight (the tested one) | 0.902 (0.771 to 0.974) | 1.39 |
| Plain 75% balance, one way | 0.886 (0.774 to 0.959) | 1.38 |
| Gauge, meter up to now | 0.874 (0.739 to 0.956) | 1.54 |
| Gauge, live (meter 7 days late, then schedules) | 0.857 (0.711 to 0.946) | 1.75 |
| Best centred net pumping, 30 days | 0.714 (0.484 to 0.890) | 2.31 |
| Best net pumping, 48 h | 0.519 (0.294 to 0.696) | 2.63 |
| Constant | | 2.88 |

**The filter lost to the plain two-way balance.** Its error was 28% larger (interval 18% to 55%). Against the one-way version there was no difference. Anyone using this should use the plain balance. The live version met its secondary bar (34% below baseline, 13% to 53%), which it had missed on discovery.

## Second lakes
| Lake | Images | r | Bar of 0.70 | Note |
|---|---:|---|---|---|
| Ffestiniog | 105 | 0.759 (0.661 to 0.843) | Met | Simple centred net pumping did as well (0.779). The range rule gave 4.4 GWh against about 1.4 published, so the level in GWh is wrong there |
| Cruachan | 99 | 0.125 (-0.148 to 0.390) | **Failed** | Output exceeded pumping in 2019 and 2020: natural inflow, which the gauge ignores. The range rule gave 26 GWh against about 7 published |

So the capacity rule does not carry over, and the method is shown for Dinorwig only.

# After the fact (not part of the test)
**The biggest caveat, missed in the review.** The station stood still for 118 days from 16 May 2023. Eight of the 41 images show that one motionless lake. Counting each lake state once leaves **34 images**, r 0.902, interval 0.727 to 0.988. That is under the 40-image minimum and under the 0.75 floor, so a stricter count would have read **inconclusive**. Without 2023: 32 images, r 0.904.

- **Independent code** (`posthoc/independent_check.py`), written without the original: same 41 images, r 0.910 (0.779 to 0.978), error 1.31 ha, 50% below the best simple baseline. It also puts the two-way plain balance ahead.
- **Largest error, 5 October 2024 (-6.5 ha): the image reading is wrong.** The picture shows a low lake with a wide bare rim, as the gauge said. The dark shaded slope beyond the rim was counted as water. Without it r is 0.958. The headline keeps it, because no image may be dropped by hand.
- **Next seven errors: all from the 2023 standstill.** The gauge said 8.1 GWh, the lake area implies 6.5 to 7.1. The gauge was already about 1.5 GWh too high at the first image, and I cannot say why. The gap then narrowed as the area crept up with the meter flat, probably natural inflow, which the gauge cannot see.
- **Helpful scenes were thrown away.** During a second standstill (136 days from 31 March 2025) the gauge read 0.55 GWh, almost empty. Eleven clear scenes from that spell were dropped by the lake rule, although the lake itself is clear. They show the smallest lake in any image used here, 15.8 to 16.1 ha, where the gauge line predicts 16.2. That supports the gauge, but it is one lake state and was read after the test.
- **By year:** 2021 r 0.98 (5 images), 2023 -0.46 (9, eight of them one standstill), 2024 0.66 (7, includes the misread image), 2025 0.99 (5), 2026 0.995 (15). No usable image in 2022.
- **By season:** March to May 0.94 (13), June to August 0.98 (19), September to November 0.69 (8), winter 1 image. **Winter is untested.**
- **Looser image rule** (6 sectors): 59 images, r 0.856 (0.751 to 0.929). Images at least 7 days apart: 28, r 0.880.

## Descriptive measures named before the test
From `code/industry.py`. Dinorwig:

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Round-trip efficiency | 74.8% | 74.9% | 75.0% | 74.4% | 75.0% | 75.1% | 75.6% | 75.0% |
| Same, counting power drawn while spinning | 72.1% | 71.4% | 72.7% | 72.4% | 72.3% | 72.5% | 72.7% | 72.4% |
| Full cycles, yearly rate | 134 | 111 | 144 | 141 | 94 | 124 | 80 | 111 |
| Declared power at 16:00, MW | 1,595 | 1,474 | 1,267 | 1,126 | 708 | 1,004 | 626 | 878 |
| Same, share of 1,728 MW | 92% | 85% | 73% | 65% | 41% | 58% | 36% | 51% |
| Median hours of stored energy at declared power | 3.1 | 3.4 | 4.1 | 4.8 | 5.4 | 5.2 | 5.9 | 6.7 |
| Days under 4 hours | 82% | 66% | 49% | 30% | 17% | 27% | 13% | 17% |
| Days under 2 hours | 7% | 13% | 2% | 2% | 1% | 1% | 1% | 1% |
| Time under 20% full | 6% | 9% | 9% | 9% | 5% | 8% | 43% | 11% |
| Time over 80% full | 6% | 7% | 13% | 13% | 45% | 15% | 11% | 15% |
| Median daily swing, GWh | 3.7 | 3.1 | 3.8 | 3.6 | 2.7 | 3.3 | 2.0 | 3.2 |

2019 starts in February, 2026 ends in November. The 2023 and 2025 range figures reflect the two standstills. Hours of storage rose because declared power fell, not because the lake grew. Units were out of service, mostly for planned work. This is not a measure of the plant's condition. Over all 2,602 days with any declared power, stored energy covered under 4 hours on 41% and under 2 hours on 4%. Efficiency, cycles and declared power come straight from Elexon data. Only the storage-hours, range and swing rows need the gauge.

Ffestiniog's yearly efficiency rose from 68% to 77% (2019 to 2025, 76% in 2026). Its other rows and all of Cruachan's are not usable, because the capacity rule failed there.

## Wording that is safe to use
"I reconstructed how much energy is stored in Britain's largest pumped-storage plant from its public electricity meter, then checked it against satellite images of its lake. On 41 images from 2021 to 2026 that were never used to build it, the correlation was 0.90. Eight of those images show one long shutdown, so there were 34 distinct lake states. A plain energy balance did slightly better than my more complex filter, and the method failed at one of two other lakes."

Not to be said: that it works at other plants, that it helps trading, that it works in winter, or that satellites measured the energy in GWh.
