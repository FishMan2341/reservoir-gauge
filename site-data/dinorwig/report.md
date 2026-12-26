# Dinorwig: asset report, 2019-02-01 to 2026-12-01

Stored-energy method at this plant: **validated**. Matched the upper lake's area in 41 unseen Sentinel-2 images, 2021 to 2026. A thin pass: eight show one shutdown, and counting the 34 distinct lake states instead would miss the test's bar. Winter is untested.

Error band on the inferred level: ±1,200 MWh. It holds 38 of 41 unseen satellite images (32 of 34 distinct lake states). All but one of the 41 images fall between March and October, late morning. Winter is untested. Any error in the published 9.1 GWh itself, which would stretch every level by the same share.

## Energy, efficiency and use
*Source: public filings.* Output and pumping are metered at the grid connection. Pumping leaves out draws under 10 MWh per unit per half hour (machines spinning in air); the `all_draw` efficiency counts them. Round-trip efficiency is output divided by pumping. The stored energy at the two year ends can differ, which moves it by at most `efficiency_unknown_store_change`. A full cycle is 9,100 MWh of output (published capacity), scaled to a 365.25-day year. Load factor is output over 1,728 MW held through every half hour covered. A start is one unit going from not generating (or not pumping) to doing so between half hours.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| days covered | 334 | 366 | 365 | 365 | 365 | 366 | 365 | 334 |
| output GWh | 1,111 | 1,008 | 1,305 | 1,280 | 856 | 1,134 | 727 | 922 |
| pumping GWh | 1,486 | 1,346 | 1,741 | 1,720 | 1,141 | 1,511 | 962 | 1,229 |
| round trip efficiency | 74.8% | 74.9% | 75.0% | 74.4% | 75.0% | 75.1% | 75.6% | 75.0% |
| round trip efficiency all draw | 72.1% | 71.4% | 72.7% | 72.4% | 72.3% | 72.5% | 72.7% | 72.4% |
| efficiency unknown store change | 0.6% | 0.7% | 0.5% | 0.5% | 0.8% | 0.6% | 0.9% | 0.7% |
| full cycles per year | 134 | 111 | 144 | 141 | 94 | 124 | 80 | 111 |
| load factor | 8.0% | 6.6% | 8.6% | 8.5% | 5.7% | 7.5% | 4.8% | 6.7% |
| highest output MW | 1,463 | 1,591 | 1,500 | 1,500 | 1,500 | 1,556 | 1,645 | 1,359 |
| share of time generating | 43.2% | 33.8% | 40.9% | 44.8% | 29.5% | 38.2% | 21.0% | 32.0% |
| share of time pumping | 25.0% | 26.6% | 27.8% | 31.3% | 21.1% | 28.7% | 17.8% | 27.7% |
| generating starts per unit per year | 530 | 520 | 593 | 573 | 362 | 491 | 250 | 367 |
| pumping starts per unit per year | 318 | 322 | 297 | 282 | 175 | 233 | 142 | 215 |
| half hours with missing readings | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |

## Declared power
*Source: public filings.* The sum over units of the maximum output each declared it could deliver (Elexon MELS), latest submission in force, averaged over all half hours and at 16:00 UTC. The share is of 1,728 MW.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| declared MW mean | 1,589 | 1,459 | 1,247 | 1,110 | 703 | 991 | 617 | 869 |
| declared MW mean 1600 | 1,595 | 1,474 | 1,267 | 1,126 | 708 | 1,004 | 626 | 878 |
| declared MW highest | 1,800 | 1,800 | 1,500 | 1,500 | 1,500 | 1,800 | 1,800 | 1,500 |
| declared share of rating | 92.0% | 84.4% | 72.2% | 64.3% | 40.7% | 57.4% | 35.7% | 50.3% |
| units at zero mean | 0.7 | 1.1 | 1.8 | 2.3 | 3.7 | 2.7 | 3.9 | 3.1 |
| share of time all units at zero | 0.1% | 0.1% | 0.3% | 0.6% | 32.5% | 0.0% | 37.5% | 0.4% |

## Time each unit was available
*Source: public filings.* Share of half hours in which the unit declared a maximum output above zero, at any size. This is the definition used in Arup's 2026 note for Ofgem. It is not Ofgem's licence measure, which counts partial output and pumping too.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| share available DINO-1 | 97.2% | 66.9% | 0.0% | 0.0% | 0.0% | 77.9% | 57.9% | 24.8% |
| share available DINO-2 | 99.6% | 86.0% | 52.9% | 81.0% | 38.4% | 17.1% | 54.5% | 24.0% |
| share available DINO-3 | 75.3% | 96.4% | 95.2% | 52.2% | 64.9% | 96.0% | 22.7% | 72.0% |
| share available DINO-4 | 69.2% | 97.2% | 95.6% | 44.0% | 45.6% | 94.6% | 21.0% | 70.4% |
| share available DINO-5 | 91.9% | 59.7% | 80.4% | 95.4% | 35.4% | 23.9% | 25.4% | 81.3% |
| share available DINO-6 | 98.0% | 80.5% | 91.4% | 97.5% | 49.9% | 24.1% | 25.1% | 17.1% |
| share available mean of units | 88.5% | 81.1% | 69.3% | 61.7% | 39.1% | 55.6% | 34.4% | 48.3% |

## Station standstills of three days or more
*Source: public filings.* No unit pumped or generated. Readings Elexon does not hold count as no flow and are counted in the last column.

| start UTC | end UTC | days | half hours without readings |
|---:|---:|---:|---:|
| 2023-05-16 05:00 | 2023-09-11 15:00 | 118.4 | 0 |
| 2025-03-31 19:30 | 2025-08-14 18:00 | 135.9 | 0 |

## Units declared at zero for 14 days or more
*Source: public filings.* Unbroken spells in which a unit declared a maximum output of zero. The cause is the operator's own wording in its outage notices (REMIT).

| unit | start UTC | end UTC | days | operator stated cause |
|---|---:|---:|---:|---|
| DINO-3 | 2019-04-05 18:00 | 2019-06-07 08:00 | 62.6 | Mechanical (planned) |
| DINO-4 | 2019-05-11 16:00 | 2019-08-16 17:30 | 97.1 | Mechanical (planned) |
| DINO-6 | 2020-05-26 19:00 | 2020-07-25 09:30 | 59.6 | Overhaul (planned) |
| DINO-5 | 2020-08-14 19:30 | 2021-03-01 16:00 | 198.9 | Overhaul (planned) |
| DINO-1 | 2020-09-13 18:30 | 2024-01-26 16:30 | 1229.9 | Mechanical (unplanned) |
| DINO-2 | 2020-09-23 18:00 | 2020-10-16 09:00 | 22.6 | Mechanical (planned) |
| DINO-2 | 2021-05-08 06:30 | 2021-10-18 11:30 | 163.2 | Overhaul (planned) |
| DINO-3 | 2022-05-09 02:30 | 2022-10-19 10:00 | 163.3 | Overhaul (planned) |
| DINO-4 | 2022-06-12 21:00 | 2023-03-13 19:00 | 273.9 | Overhaul (planned) |
| DINO-2 | 2022-10-26 09:30 | 2022-12-21 13:00 | 56.1 | Electrical (unplanned) |
| DINO-5 | 2023-04-11 22:00 | 2023-04-27 21:30 | 16.0 | Mechanical (planned) |
| DINO-6 | 2023-04-17 20:30 | 2023-10-07 17:30 | 172.9 | To facilitate work on Dino-1 and Dino-2 + Overhaul (planned) |
| DINO-2 | 2023-05-16 03:00 | 2023-12-10 16:30 | 208.6 | Mechanical (planned) |
| DINO-3 | 2023-05-16 04:30 | 2023-09-11 14:30 | 118.4 | To facilitate work on Dino-1 and Dino-2 (planned) |
| DINO-4 | 2023-05-16 04:30 | 2023-09-11 14:30 | 118.4 | To facilitate work on Dino-1 and Dino-2 (planned) |
| DINO-5 | 2023-05-16 04:30 | 2023-12-14 12:00 | 212.3 | Overhaul (planned); To facilitate work on Dino-1 and Dino-2 and routine maintenance outage work (planned) |
| DINO-1 | 2024-03-02 07:30 | 2024-04-13 11:30 | 42.2 | Mechanical (planned) |
| DINO-2 | 2024-03-11 00:30 | 2025-01-17 17:30 | 312.7 | Overhaul (planned) |
| DINO-5 | 2024-03-30 07:30 | 2025-01-30 11:30 | 306.2 | Electrical (planned) |
| DINO-6 | 2024-03-30 07:30 | 2025-01-29 14:30 | 305.3 | Electrical (planned) |
| DINO-6 | 2025-02-16 05:30 | 2025-10-13 13:30 | 239.3 | Mechanical (planned) |
| DINO-5 | 2025-03-02 05:30 | 2025-10-24 10:30 | 236.2 | Mechanical (planned) |
| DINO-3 | 2025-03-26 22:30 | 2026-03-20 15:00 | 358.7 | Mechanical (planned) |
| DINO-1 | 2025-03-31 19:00 | 2025-08-14 16:30 | 135.9 | Mechanical (planned) |
| DINO-2 | 2025-03-31 19:00 | 2025-08-15 19:00 | 137 | Mechanical (planned) |
| DINO-4 | 2025-03-31 19:00 | 2026-03-10 11:00 | 343.7 | Mechanical (planned) |
| DINO-5 | 2026-01-07 18:30 | 2026-02-19 22:30 | 43.2 | Mechanical (planned) |
| DINO-6 | 2026-03-02 07:30 | 2026-11-24 15:30 | 267.3 | Overhaul (planned) |
| DINO-1 | 2026-03-31 06:30 | 2026-10-23 16:30 | 206.4 | Electrical (planned) |
| DINO-2 | 2026-03-31 06:30 | 2026-12-01 00:00 | 244.7 | Electrical (planned) |
| DINO-1 | 2026-10-23 17:30 | 2026-12-01 00:00 | 38.3 | Electrical (planned) |

## Hours of declared power backed by stored energy
*Source: inferred level.* Inferred stored energy at 16:00 UTC divided by the declared output at that moment. `low` and `high` move the level by the band. `if_full_rating` divides by 1,728 MW instead, to separate the lake from the machines.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| days with output declared | 310 | 365 | 364 | 364 | 246 | 366 | 229 | 299 |
| median hours | 3.1 | 3.5 | 4.0 | 4.9 | 5.5 | 5.3 | 6.1 | 6.9 |
| median hours low | 2.4 | 2.6 | 3.1 | 3.8 | 4.4 | 4.2 | 4.9 | 5.5 |
| median hours high | 3.9 | 4.3 | 5.0 | 6.0 | 6.7 | 6.5 | 7.3 | 8.2 |
| share of days under 2h | 4.2% | 15.1% | 2.5% | 1.6% | 2.0% | 1.4% | 2.2% | 1.3% |
| share of days under 2h low | 0.6% | 4.1% | 0.0% | 0.3% | 0.0% | 0.0% | 0.4% | 0.7% |
| share of days under 2h high | 30.0% | 32.3% | 17.6% | 9.6% | 8.9% | 10.4% | 11.4% | 11.4% |
| share of days under 4h | 81.6% | 63.0% | 49.2% | 30.8% | 23.2% | 25.4% | 21.0% | 15.7% |
| share of days under 4h low | 54.2% | 43.0% | 21.4% | 11.8% | 8.1% | 6.6% | 8.7% | 6.7% |
| share of days under 4h high | 93.2% | 85.5% | 70.6% | 54.4% | 42.7% | 47.0% | 35.8% | 29.8% |
| median hours if full rating | 3.0 | 2.9 | 3.0 | 3.2 | 3.3 | 3.2 | 3.5 | 3.5 |

## Time spent at each level
*Source: inferred level.* Share of half hours in each fifth of the published range. `low` and `high` move the level by the band. Daily swing is the day's highest level less its lowest.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| share 0 to 20 | 5.9% | 9.7% | 9.3% | 8.2% | 4.9% | 7.7% | 42.5% | 11.7% |
| share 20 to 40 | 23.1% | 26.4% | 23.2% | 20.3% | 11.3% | 21.7% | 11.6% | 20.3% |
| share 40 to 60 | 38.4% | 33.3% | 33.5% | 31.4% | 19.2% | 30.5% | 18.2% | 28.9% |
| share 60 to 80 | 27.7% | 23.1% | 20.8% | 27.1% | 18.9% | 24.6% | 16.9% | 25.5% |
| share 80 to 100 | 4.9% | 7.5% | 13.2% | 13.0% | 45.7% | 15.5% | 10.8% | 13.6% |
| share under 20 low | 0.4% | 1.7% | 2.2% | 1.1% | 1.0% | 1.9% | 2.0% | 3.1% |
| share under 20 high | 18.6% | 25.8% | 23.0% | 19.9% | 10.8% | 20.7% | 48.6% | 22.9% |
| share over 80 low | 0.7% | 1.4% | 3.9% | 2.8% | 2.2% | 4.7% | 2.9% | 3.8% |
| share over 80 high | 21.4% | 20.8% | 24.7% | 28.5% | 57.1% | 29.8% | 21.9% | 29.3% |
| median daily swing MWh | 3,622 | 3,139 | 3,772 | 3,641 | 2,663 | 3,219 | 2,018 | 3,206 |

Contains BMRS data © Elexon Limited copyright and database right 2026. Licence: https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/
