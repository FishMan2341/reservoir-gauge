# Foyers: asset report, 2019-02-01 to 2026-12-01

Stored-energy method at this plant: **untested**. Never tested. The upper lake is a natural loch with its own inflow.

Measures that need the inferred level are left out.

## Energy, efficiency and use
*Source: public filings.* Output and pumping are metered at the grid connection. Pumping leaves out draws under 10 MWh per unit per half hour (machines spinning in air); the `all_draw` efficiency counts them. Output over pumping is NOT an efficiency here: rain also fills the upper lake. Load factor is output over 300 MW held through every half hour covered. A start is one unit going from not generating (or not pumping) to doing so between half hours.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| days covered | 334 | 366 | 365 | 365 | 365 | 366 | 365 | 334 |
| output GWh | 181 | 166 | 234 | 291 | 349 | 354 | 300 | 249 |
| pumping GWh | 214 | 194 | 244 | 336 | 394 | 387 | 350 | 299 |
| output over pumping | 84.3% | 85.4% | 95.8% | 86.7% | 88.7% | 91.3% | 85.8% | 83.1% |
| load factor | 7.5% | 6.3% | 8.9% | 11.1% | 13.3% | 13.4% | 11.4% | 10.3% |
| highest output MW | 297 | 298 | 304 | 297 | 297 | 297 | 297 | 299 |
| share of time generating | 16.9% | 16.0% | 21.2% | 22.9% | 27.6% | 24.6% | 21.0% | 18.4% |
| share of time pumping | 14.7% | 12.3% | 17.0% | 21.3% | 23.8% | 22.0% | 21.6% | 19.7% |
| generating starts per unit per year | 546 | 465 | 641 | 573 | 615 | 509 | 371 | 330 |
| pumping starts per unit per year | 191 | 150 | 235 | 287 | 314 | 248 | 206 | 189 |
| half hours with missing readings | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |

## Declared power
*Source: public filings.* The sum over units of the maximum output each declared it could deliver (Elexon MELS), latest submission in force, averaged over all half hours and at 16:00 UTC. The share is of 300 MW.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| declared MW mean | 231 | 152 | 266 | 281 | 256 | 266 | 242 | 241 |
| declared MW mean 1600 | 231 | 154 | 265 | 282 | 258 | 267 | 244 | 242 |
| declared MW highest | 300 | 300 | 306 | 300 | 300 | 300 | 300 | 300 |
| declared share of rating | 77.1% | 50.7% | 88.6% | 93.7% | 85.4% | 88.8% | 80.6% | 80.4% |
| units at zero mean | 0.5 | 1.0 | 0.2 | 0.1 | 0.3 | 0.2 | 0.4 | 0.4 |
| share of time all units at zero | 22.5% | 32.6% | 2.7% | 2.4% | 4.1% | 6.6% | 8.2% | 12.1% |

## Time each unit was available
*Source: public filings.* Share of half hours in which the unit declared a maximum output above zero, at any size. This is the definition used in Arup's 2026 note for Ofgem. It is not Ofgem's licence measure, which counts partial output and pumping too.

| Measure | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| share available FOYE-1 | 77.3% | 34.8% | 89.2% | 94.4% | 91.3% | 86.8% | 85.8% | 83.6% |
| share available FOYE-2 | 76.9% | 66.6% | 88.0% | 93.1% | 79.5% | 90.8% | 75.5% | 77.2% |
| share available mean of units | 77.1% | 50.7% | 88.6% | 93.8% | 85.4% | 88.8% | 80.6% | 80.4% |

## Station standstills of three days or more
*Source: public filings.* No unit pumped or generated. Readings Elexon does not hold count as no flow and are counted in the last column.

| start UTC | end UTC | days | half hours without readings |
|---:|---:|---:|---:|
| 2019-10-31 20:30 | 2020-04-20 12:30 | 171.7 | 48 |
| 2021-08-22 09:30 | 2021-08-30 15:00 | 8.2 | 0 |
| 2022-08-26 05:00 | 2022-09-02 14:30 | 7.4 | 0 |
| 2023-08-25 04:30 | 2023-09-01 17:30 | 7.5 | 0 |
| 2023-10-03 19:30 | 2023-10-08 14:00 | 4.8 | 0 |
| 2024-08-22 23:00 | 2024-09-03 14:00 | 11.6 | 0 |
| 2024-09-06 11:00 | 2024-09-12 12:30 | 6.1 | 0 |
| 2025-04-22 08:30 | 2025-05-01 15:00 | 9.3 | 0 |
| 2025-05-01 16:00 | 2025-05-04 16:30 | 3.0 | 0 |
| 2025-05-05 07:00 | 2025-05-13 08:30 | 8.1 | 0 |
| 2025-08-25 17:00 | 2025-09-02 12:30 | 7.8 | 0 |
| 2026-01-01 02:30 | 2026-01-05 10:30 | 4.3 | 0 |
| 2026-01-24 09:00 | 2026-01-28 11:00 | 4.1 | 0 |
| 2026-08-16 19:00 | 2026-09-21 14:30 | 35.8 | 0 |
| 2026-10-08 10:30 | 2026-10-11 21:00 | 3.4 | 0 |

## Units declared at zero for 14 days or more
*Source: public filings.* Unbroken spells in which a unit declared a maximum output of zero. The cause is the operator's own wording in its outage notices (REMIT).

| unit | start UTC | end UTC | days | operator stated cause |
|---|---:|---:|---:|---|
| FOYE-2 | 2019-10-31 12:00 | 2020-04-17 13:30 | 169.1 | B19 (planned) |
| FOYE-1 | 2019-10-31 20:00 | 2020-08-11 11:00 | 284.6 | B19 (planned) |
| FOYE-1 | 2021-07-26 07:00 | 2021-08-30 15:00 | 35.3 | B19 (planned) |
| FOYE-2 | 2021-08-22 10:30 | 2021-09-30 11:30 | 39.0 | B19 (planned) |
| FOYE-1 | 2022-08-15 06:30 | 2022-09-02 15:30 | 18.4 | B19 (planned) |
| FOYE-2 | 2022-08-25 22:30 | 2022-09-14 14:00 | 19.6 | B19 (planned) |
| FOYE-1 | 2023-08-14 06:30 | 2023-09-01 17:30 | 18.5 | B19 (planned) |
| FOYE-2 | 2023-08-25 06:30 | 2023-09-27 17:00 | 33.4 | B19 (planned) |
| FOYE-2 | 2023-09-27 22:30 | 2023-11-03 08:30 | 36.4 | B19 (planned) |
| FOYE-1 | 2024-08-12 06:30 | 2024-09-03 14:00 | 22.3 | B19 (planned) |
| FOYE-2 | 2024-08-22 23:00 | 2024-09-17 15:30 | 25.7 | B19 (planned) |
| FOYE-2 | 2025-04-22 16:30 | 2025-05-13 09:00 | 20.7 | B20 (unplanned) |
| FOYE-2 | 2025-05-13 09:30 | 2025-05-29 09:00 | 16.0 | B18 (planned) |
| FOYE-2 | 2025-06-02 10:30 | 2025-06-16 15:30 | 14.2 | B19 (planned) |
| FOYE-1 | 2025-08-11 04:30 | 2025-09-02 10:30 | 22.2 | B19 (planned) |
| FOYE-2 | 2025-08-26 04:30 | 2025-09-15 13:30 | 20.4 | B19 (planned) |
| FOYE-2 | 2026-07-16 10:00 | 2026-09-21 18:30 | 67.4 | B19 (planned); B18 (unplanned) |
| FOYE-1 | 2026-08-16 18:30 | 2026-09-28 10:30 | 42.7 | B19 (planned) |

Contains BMRS data © Elexon Limited copyright and database right 2026. Licence: https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/
