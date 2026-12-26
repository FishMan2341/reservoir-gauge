# Cruachan: asset report, 2019-02-01 to 2026-12-01

Stored-energy method at this plant: **failed**. Failed its test (r 0.12). Rain also fills the upper lake, which the meter cannot see.

Measures that need the inferred level are left out.

## Energy, efficiency and use
*Source: public filings.* Output and pumping are metered at the grid connection. Pumping leaves out draws under 10 MWh per unit per half hour (machines spinning in air); the `all_draw` efficiency counts them. Output over pumping is NOT an efficiency here: rain also fills the upper lake. Load factor is output over 440 MW held through every half hour covered. A start is one unit going from not generating (or not pumping) to doing so between half hours.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| days covered | 334 | 366 | 365 | 365 | 365 | 366 | 365 | 334 |
| output GWh | 218 | 269 | 241 | 325 | 429 | 479 | 370 | 280 |
| pumping GWh | 210 | 256 | 267 | 348 | 485 | 550 | 407 | 305 |
| output over pumping | 103.8% | 105.0% | 90.0% | 93.6% | 88.5% | 87.1% | 90.7% | 91.9% |
| load factor | 6.2% | 7.0% | 6.2% | 8.4% | 11.1% | 12.4% | 9.6% | 7.9% |
| highest output MW | 441 | 440 | 440 | 453 | 439 | 440 | 440 | 249 |
| share of time generating | 23.6% | 23.6% | 23.3% | 27.8% | 32.6% | 29.1% | 26.0% | 23.3% |
| share of time pumping | 12.3% | 12.1% | 14.7% | 18.1% | 21.3% | 22.8% | 21.4% | 19.5% |
| generating starts per unit per year | 526 | 465 | 463 | 524 | 598 | 546 | 383 | 291 |
| pumping starts per unit per year | 136 | 120 | 145 | 183 | 249 | 290 | 224 | 153 |
| half hours with missing readings | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |

## Declared power
*Source: public filings.* The sum over units of the maximum output each declared it could deliver (Elexon MELS), latest submission in force, averaged over all half hours and at 16:00 UTC. The share is of 440 MW.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| declared MW mean | 397 | 418 | 405 | 411 | 368 | 383 | 267 | 218 |
| declared MW mean 1600 | 403 | 422 | 408 | 416 | 370 | 388 | 272 | 220 |
| declared MW highest | 440 | 440 | 440 | 440 | 440 | 440 | 440 | 240 |
| declared share of rating | 90.1% | 95.0% | 92.0% | 93.5% | 83.6% | 86.9% | 60.7% | 49.6% |
| units at zero mean | 0.4 | 0.2 | 0.3 | 0.3 | 0.7 | 0.6 | 1.6 | 2.2 |
| share of time all units at zero | 0.2% | 0.8% | 1.6% | 0.5% | 1.6% | 2.8% | 7.0% | 6.8% |

## Time each unit was available
*Source: public filings.* Share of half hours in which the unit declared a maximum output above zero, at any size. This is the definition used in Arup's 2026 note for Ofgem. It is not Ofgem's licence measure, which counts partial output and pumping too.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| share available CRUA-1 | 93.4% | 95.7% | 90.2% | 92.4% | 92.4% | 94.8% | 60.9% | 90.9% |
| share available CRUA-2 | 93.6% | 96.7% | 90.8% | 92.3% | 90.3% | 94.7% | 61.0% | 90.9% |
| share available CRUA-3 | 74.7% | 95.6% | 94.9% | 94.9% | 92.5% | 84.5% | 64.3% | 0.0% |
| share available CRUA-4 | 97.5% | 91.3% | 92.7% | 94.9% | 56.0% | 70.8% | 56.3% | 0.0% |
| share available mean of units | 89.8% | 94.8% | 92.1% | 93.6% | 82.8% | 86.2% | 60.6% | 45.5% |

## Station standstills of three days or more
*Source: public filings.* No unit pumped or generated. Readings Elexon does not hold count as no flow and are counted in the last column.

| start UTC | end UTC | days | half hours without readings |
|---:|---:|---:|---:|
| 2021-08-22 13:30 | 2021-08-29 10:00 | 6.9 | 0 |
| 2023-06-04 21:30 | 2023-06-10 15:30 | 5.8 | 0 |
| 2024-08-20 21:30 | 2024-08-30 05:30 | 9.3 | 0 |
| 2025-08-14 23:00 | 2025-09-02 18:00 | 18.8 | 0 |
| 2025-12-30 17:00 | 2026-01-20 07:30 | 20.6 | 0 |
| 2026-11-17 04:00 | 2026-11-30 00:00 | 12.8 | 0 |

## Units declared at zero for 14 days or more
*Source: public filings.* Unbroken spells in which a unit declared a maximum output of zero. The cause is the operator's own wording in its outage notices (REMIT).

| unit | start UTC | end UTC | days | operator stated cause |
|---|---:|---:|---:|---|
| CRUA-3 | 2019-02-01 00:00 | 2019-04-03 15:30 | 61.6 | Planned Outage/Restriction (unplanned) |
| CRUA-1 | 2019-08-04 22:30 | 2019-08-22 15:30 | 17.7 | Planned Outage (unplanned) |
| CRUA-2 | 2019-08-11 22:30 | 2019-08-28 15:30 | 16.7 | Planned Outage (unplanned) |
| CRUA-4 | 2020-08-17 02:30 | 2020-09-10 16:30 | 24.6 | Planned Outage/Restriction (unplanned) |
| CRUA-1 | 2022-07-24 22:30 | 2022-08-08 07:30 | 14.4 | Planned Outage/Restriction (unplanned) |
| CRUA-2 | 2023-05-30 20:30 | 2023-06-19 15:00 | 19.8 | Planned Outage/Restriction (unplanned) |
| CRUA-4 | 2023-08-08 02:30 | 2024-02-19 10:30 | 195.3 | no matching notice |
| CRUA-4 | 2024-02-22 12:30 | 2024-03-28 15:30 | 35.1 | no matching notice |
| CRUA-3 | 2024-03-01 04:00 | 2024-03-28 12:30 | 27.4 | no matching notice |
| CRUA-3 | 2025-05-05 06:30 | 2025-06-30 12:00 | 56.2 | Planned Outage/Restriction (unplanned) |
| CRUA-4 | 2025-05-05 06:30 | 2025-06-30 12:00 | 56.2 | Planned Outage/Restriction (unplanned) |
| CRUA-3 | 2025-06-30 20:00 | 2025-09-03 06:00 | 64.4 | Planned Outage/Restriction (unplanned) |
| CRUA-4 | 2025-06-30 20:00 | 2025-09-04 16:30 | 65.9 | Planned Outage/Restriction (unplanned) |
| CRUA-2 | 2025-08-14 16:30 | 2025-12-30 11:30 | 137.8 | Planned outage (planned) |
| CRUA-1 | 2025-08-14 22:30 | 2026-01-23 09:30 | 161.5 | Planned outage (planned) |
| CRUA-4 | 2025-11-10 03:30 | 2025-11-27 08:30 | 17.2 | Under investigation / Testing (unplanned); Planned Outage/Restriction (unplanned) |
| CRUA-2 | 2025-12-30 17:30 | 2026-01-20 09:30 | 20.7 | Trip Under Investigation (unplanned) |
| CRUA-3 | 2025-12-30 17:30 | 2026-12-01 00:00 | 335.3 | Planned outage (planned) |
| CRUA-4 | 2025-12-30 17:30 | 2026-12-01 00:00 | 335.3 | Trip Under Investigation (unplanned) |

Contains BMRS data © Elexon Limited copyright and database right 2026. Licence: https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/
