# Ffestiniog: asset report, 2019-02-01 to 2026-12-01

Stored-energy method at this plant: **unvalidated: no better than net pumping**. Met its correlation bar (r 0.76), but plain net pumping did as well (0.78) and the energy scale was wrong.

Measures that need the inferred level are left out.

## Energy, efficiency and use
*Source: public filings.* Output and pumping are metered at the grid connection. Pumping leaves out draws under 10 MWh per unit per half hour (machines spinning in air); the `all_draw` efficiency counts them. Round-trip efficiency is output divided by pumping. The stored energy at the two year ends can differ, which moves it by at most `efficiency_unknown_store_change`. Load factor is output over 360 MW held through every half hour covered. A start is one unit going from not generating (or not pumping) to doing so between half hours.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| days covered | 334 | 366 | 365 | 365 | 365 | 366 | 365 | 334 |
| output GWh | 56 | 111 | 110 | 157 | 184 | 129 | 66 | 146 |
| pumping GWh | 82 | 159 | 154 | 208 | 246 | 168 | 86 | 193 |
| round trip efficiency | 68.2% | 69.8% | 71.5% | 75.3% | 74.6% | 76.6% | 77.2% | 76.0% |
| round trip efficiency all draw | 57.3% | 65.9% | 67.0% | 72.9% | 71.4% | 74.4% | 74.9% | 74.0% |
| load factor | 1.9% | 3.5% | 3.5% | 5.0% | 5.8% | 4.1% | 2.1% | 5.1% |
| highest output MW | 179 | 179 | 271 | 346 | 359 | 181 | 181 | 271 |
| share of time generating | 21.6% | 26.6% | 21.9% | 21.2% | 26.4% | 19.0% | 11.6% | 18.5% |
| share of time pumping | 10.7% | 15.7% | 18.8% | 20.2% | 21.0% | 17.9% | 13.0% | 19.0% |
| generating starts per unit per year | 698 | 688 | 500 | 417 | 577 | 254 | 136 | 266 |
| pumping starts per unit per year | 112 | 150 | 134 | 188 | 208 | 128 | 63 | 180 |
| half hours with missing readings | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |

## Declared power
*Source: public filings.* The sum over units of the maximum output each declared it could deliver (Elexon MELS), latest submission in force, averaged over all half hours and at 16:00 UTC. The share is of 360 MW.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| declared MW mean | 178 | 166 | 163 | 220 | 274 | 129 | 70 | 175 |
| declared MW mean 1600 | 179 | 166 | 168 | 221 | 278 | 131 | 70 | 179 |
| declared MW highest | 360 | 180 | 360 | 360 | 360 | 360 | 195 | 270 |
| declared share of rating | 49.5% | 46.0% | 45.3% | 61.1% | 76.2% | 35.7% | 19.3% | 48.6% |
| units at zero mean | 2.0 | 2.2 | 2.2 | 1.6 | 1.0 | 2.6 | 3.2 | 2.1 |
| share of time all units at zero | 0.4% | 5.8% | 0.8% | 5.7% | 2.0% | 18.4% | 31.7% | 12.7% |

## Time each unit was available
*Source: public filings.* Share of half hours in which the unit declared a maximum output above zero, at any size. This is the definition used in Arup's 2026 note for Ofgem. It is not Ofgem's licence measure, which counts partial output and pumping too.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| share available FFES-1 | 1.0% | 0.0% | 16.1% | 87.6% | 92.1% | 64.5% | 9.1% | 72.5% |
| share available FFES-2 | 1.0% | 0.0% | 14.8% | 89.6% | 75.9% | 77.6% | 68.3% | 67.3% |
| share available FFES-3 | 97.5% | 90.8% | 51.6% | 42.2% | 43.2% | 0.0% | 0.0% | 43.0% |
| share available FFES-4 | 98.7% | 93.3% | 98.9% | 25.1% | 93.4% | 0.8% | 0.1% | 11.9% |
| share available mean of units | 49.5% | 46.0% | 45.3% | 61.1% | 76.2% | 35.7% | 19.4% | 48.7% |

## Station standstills of three days or more
*Source: public filings.* No unit pumped or generated. Readings Elexon does not hold count as no flow and are counted in the last column.

| start UTC | end UTC | days | half hours without readings |
|---:|---:|---:|---:|
| 2020-08-07 18:30 | 2020-08-20 16:00 | 12.9 | 0 |
| 2022-09-12 03:00 | 2022-09-16 13:00 | 4.4 | 0 |
| 2022-09-16 13:30 | 2022-09-30 03:00 | 13.6 | 0 |
| 2023-09-24 06:30 | 2023-09-30 08:30 | 6.1 | 0 |
| 2024-08-23 23:30 | 2024-09-17 18:00 | 24.8 | 0 |
| 2024-10-11 04:00 | 2024-11-21 16:00 | 41.5 | 0 |
| 2025-02-06 10:00 | 2025-02-19 02:00 | 12.7 | 0 |
| 2025-03-13 19:00 | 2025-03-18 00:00 | 4.2 | 0 |
| 2025-03-22 08:00 | 2025-03-25 17:00 | 3.4 | 0 |
| 2025-08-17 11:30 | 2025-11-22 16:00 | 97.2 | 0 |
| 2026-05-05 06:30 | 2026-05-08 11:00 | 3.2 | 0 |
| 2026-05-08 15:00 | 2026-05-14 09:00 | 5.8 | 0 |
| 2026-05-19 09:30 | 2026-05-22 10:00 | 3.0 | 0 |
| 2026-06-03 11:00 | 2026-06-13 08:00 | 9.9 | 0 |

## Units declared at zero for 14 days or more
*Source: public filings.* Unbroken spells in which a unit declared a maximum output of zero. The cause is the operator's own wording in its outage notices (REMIT).

| unit | start UTC | end UTC | days | operator stated cause |
|---|---:|---:|---:|---|
| FFES-1 | 2019-02-04 07:30 | 2021-04-05 12:30 | 791.2 | Overhaul (planned) |
| FFES-2 | 2019-02-04 07:30 | 2021-06-19 08:30 | 866.0 | Overhaul (planned) |
| FFES-1 | 2021-04-21 16:30 | 2021-05-26 08:30 | 34.7 | Overhaul (planned) |
| FFES-3 | 2021-05-04 07:30 | 2021-05-18 13:30 | 14.2 | Mechanical (planned) |
| FFES-3 | 2021-05-18 14:30 | 2021-08-06 12:00 | 79.9 | Mechanical (planned) |
| FFES-1 | 2021-05-27 15:30 | 2021-06-14 08:30 | 17.7 | Overhaul (planned) |
| FFES-1 | 2021-06-16 09:30 | 2021-08-24 11:30 | 69.1 | Overhaul (planned) |
| FFES-2 | 2021-06-25 09:00 | 2021-08-25 10:30 | 61.1 | Overhaul (planned) |
| FFES-2 | 2021-09-21 12:00 | 2021-10-29 08:30 | 37.9 | Overhaul (planned) |
| FFES-1 | 2021-09-27 15:00 | 2021-10-28 08:30 | 30.7 | Overhaul (planned) |
| FFES-3 | 2021-10-21 06:30 | 2022-03-14 13:00 | 144.3 | Overhaul (planned) |
| FFES-4 | 2022-03-18 07:30 | 2022-12-15 13:00 | 272.2 | Overhaul (planned) |
| FFES-3 | 2022-04-06 09:00 | 2022-05-07 15:30 | 31.3 | Mechanical (planned) |
| FFES-3 | 2022-08-22 13:00 | 2022-09-16 12:30 | 25.0 | Mechanical (planned) |
| FFES-1 | 2022-09-11 16:30 | 2022-10-12 09:30 | 30.7 | Mechanical (planned) |
| FFES-2 | 2022-09-12 02:30 | 2022-09-29 17:30 | 17.6 | no matching notice |
| FFES-3 | 2022-09-19 20:30 | 2022-10-17 14:30 | 27.8 | Mechanical (planned) |
| FFES-3 | 2022-11-17 20:30 | 2023-01-03 15:30 | 46.8 | Mechanical issue. We will endeavour to make the unit available In a stress event (planned) |
| FFES-3 | 2023-06-12 15:00 | 2023-10-11 08:30 | 120.7 | Mechanical issue. We will endeavour to make the unit available to deliver our CM obligations. (unplanned) |
| FFES-1 | 2023-09-17 06:30 | 2023-10-03 15:30 | 16.4 | Mechanical (planned) |
| FFES-3 | 2023-10-13 09:30 | 2024-01-02 09:00 | 81.0 | Mechanical issue. We will endeavour to make the unit available to deliver our CM obligations. (unplanned) |
| FFES-2 | 2023-10-14 16:30 | 2023-11-30 15:30 | 47.0 | Electrical (planned) |
| FFES-4 | 2024-01-03 21:30 | 2025-12-15 10:00 | 711.5 | Refurbishment (planned) |
| FFES-3 | 2024-01-04 09:00 | 2026-05-18 08:00 | 865.0 | Refurbishment (planned) |
| FFES-1 | 2024-08-15 07:00 | 2024-09-20 15:30 | 36.4 | Mechanical (unplanned) |
| FFES-2 | 2024-08-24 02:30 | 2024-09-16 14:00 | 23.5 | Mechanical (planned) |
| FFES-2 | 2024-10-01 06:30 | 2024-11-21 15:30 | 51.4 | Overhaul (planned) |
| FFES-1 | 2024-10-11 09:30 | 2025-11-27 13:30 | 412.2 | Mechanical (planned) |
| FFES-2 | 2025-08-17 11:30 | 2025-11-22 16:30 | 97.2 | Mechanical (unplanned) |
| FFES-4 | 2025-12-15 17:00 | 2026-01-08 08:30 | 23.6 | Refurbishment (planned) |
| FFES-4 | 2026-01-20 15:30 | 2026-02-18 10:00 | 28.8 | Refurbishment (planned) |
| FFES-4 | 2026-03-28 07:30 | 2026-04-20 14:30 | 23.3 | Mechanical (planned) |
| FFES-4 | 2026-05-02 17:00 | 2026-12-01 00:00 | 212.3 | Mechanical (unplanned) |
| FFES-1 | 2026-05-18 10:00 | 2026-06-28 16:30 | 41.3 | Mechanical (planned) |
| FFES-2 | 2026-05-18 10:00 | 2026-08-25 12:30 | 99.1 | Mechanical (planned) |
| FFES-1 | 2026-08-07 06:30 | 2026-08-28 15:00 | 21.4 | Mechanical (planned) |
| FFES-3 | 2026-09-05 06:30 | 2026-09-22 12:30 | 17.2 | Mechanical (planned) |

Contains BMRS data © Elexon Limited copyright and database right 2026. Licence: https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/
