# Reservoir Gauge
How full is the upper lake of Dinorwig, Britain's largest pumped-storage plant? This project estimates it from the plant's public electricity meter and checks the estimate against satellite images of the lake.

**Live page: [fishman2341.github.io/reservoir-gauge](https://fishman2341.github.io/reservoir-gauge/)**

**The result.** On 41 images from 2021 to 2026 that were never used to build the method, the estimated level and the area of the lake had a correlation of **0.90**. The rule and pass marks were pushed to GitHub before the one test run.

**The pass was thin.**
- Eight of the images show one long shutdown, so there are 34 distinct lake states. A stricter count would have missed the pass mark.
- A plain energy balance did slightly better (0.92) than the filter that was tested. The tool uses the plain one, a choice made after seeing the result.
- The method failed at one of two other lakes. At the second it was no better than simple net pumping.
- Winter is untested.
- It gave no usable gain in forecasting output, pumping or price.
- Nobody in the industry has been asked whether it is useful.

- [Asset report on Dinorwig, 2019 to 2026](ASSET_REPORT.md), with a benchmark against the other three British plants
- [Data and images for reuse](site-data/SCHEMA.md)
- [Test result in full](RESULT.md) and [everything explored on the way](RESEARCH_LEDGER.md), with a [log of the later work](report/LOG.md)

## Quick start
Python 3.11 or later. No account or key.

```
git clone https://github.com/FishMan2341/reservoir-gauge
cd reservoir-gauge
pip install .
reservoir-gauge plants
reservoir-gauge level dinorwig --start 2024-01-01 --end 2024-06-01
reservoir-gauge report dinorwig --start 2024-01-01 --end 2025-01-01 --out my-report
```

| Command | What it does |
|---|---|
| `plants` | Lists the four plants and whether the method works at each |
| `fetch PLANT` | Downloads the data and stops. Interrupted downloads resume |
| `level PLANT` | Prints the stored energy, or writes it with `--out level.csv` (`--every day` for one row a day) |
| `report PLANT` | Prints the asset report, or writes Markdown, JSON and one CSV per table with `--out FOLDER` |

The first run downloads from Elexon one month at a time. A one-year report took about two and a half minutes. Later runs use the copy in `~/.cache/reservoir-gauge` (change it with `--cache`). Elexon publishes the meter about a week late.

At Ffestiniog, Cruachan and Foyers `report` gives only what public filings show, and `level` refuses:

```
$ reservoir-gauge level cruachan --start 2024-01-01 --end 2024-06-01
error: No stored-energy level for Cruachan. Failed its test (r 0.12). ...
```

`--unvalidated --storage-mwh N` shows the raw balance anyway. Every row is then marked UNVALIDATED and has no error band.

## Method
1. Take each unit's half-hourly metered energy. Leave out draws under 10 MWh, when machines spin in air without pumping.
2. Walk forward: `level = level + 0.75 × pumping − output`, held between 0 and 9,100 MWh. The limits matter. Each time the lake fills or empties, past error is wiped.
3. Walk backward the same way, and average the two.

This is the plain balance, not the filter that was tested. It is the default because it did better on the same images, has nothing fitted, and can be checked by hand. That choice was made after seeing the test.

**Error band: ±1,200 MWh.** The satellite area is turned into energy with a curve fitted to 23 images from 2019 and 2020. The band is set to hold about 90% of new images: it is the 38th smallest of the 41 unseen misses, rounded up, so it holds 38 of 41. The largest miss was 4,090 MWh, on an image where mountain shadow was counted as water. The band does not cover an error in the published 9.1 GWh, which would stretch every level by the same share.

## Results against simple alternatives
Same 41 unseen images of Dinorwig's upper lake.

| Estimate | Correlation with lake area (95% interval) | Error, hectares |
|---|---|---:|
| **Plain 75% balance, both ways (this tool)** | **0.92** (0.81 to 0.98) | **1.08** |
| Filter, the version that was tested | 0.90 (0.77 to 0.97) | 1.39 |
| Plain 75% balance, one way | 0.89 (0.77 to 0.96) | 1.38 |
| Net pumping less its 30-day average | 0.71 (0.48 to 0.89) | 2.31 |
| Net pumping over 48 hours | 0.52 (0.29 to 0.70) | 2.63 |
| Always the average | | 2.88 |

| Other lake | Images | Correlation | Outcome |
|---|---:|---:|---|
| Ffestiniog | 105 | 0.76 | Met its bar of 0.70, but net pumping did as well (0.78) and the energy scale was wrong |
| Cruachan | 99 | 0.12 | Failed. Rain also fills the lake, which the meter cannot see, and the automatic size rule gave 26 GWh against about 7 published |
| Foyers | 0 | | Not tested |

## Limits
- **34 lake states, not 41.** Eight images show the same 118-day shutdown. Counted once, the lower end of the filter's interval is 0.73, under the bar of 0.75.
- **Winter is untested.** One of the 41 images falls between November and February.
- **History, not live.** The two-way walk uses later data, and the meter arrives about a week late. Rows near the two ends of a window are marked `settled = False`.
- **Rain and seepage are ignored.** During the 2023 shutdown the lake grew slowly while the meter stood still.
- **The energy scale is taken from published figures.** One [secondary source](https://chrisbond.substack.com/p/im-sorry-they-havent-a-clue) gives 10.4 GWh, not 9.1.

## Prior work
Rebuilding stored energy from public output data is not new. It has been done for Australian batteries and checked against published charge ([arXiv 2607.13002](https://arxiv.org/html/2607.13002)), and [NEMPulse](https://nempulse.com.au/glossary/rte) shows inferred charge. Lake area has long stood in for storage ([example](https://doi.org/10.3390/rs14081860)). British pumped-storage capacity has been estimated from schedules ([arXiv 2506.04107](https://arxiv.org/pdf/2506.04107)). About ten searches found no public stored-energy history of a pumped-storage plant built from its meter and checked against its upper lake from space. Private vendors may have one.

## Who did this
AI agents (Claude, by Anthropic) did the research, the coding and the writing, directed by the repository's owner. No hydropower engineer or analyst has reviewed it.

## Rebuild and test
`pip install -e ".[dev]"` then `pytest`. The frozen test that produced the result is in `code/`, with its [rule](CANDIDATE.md), its [output](out/confirm_run_output.txt) and [checks made afterwards](posthoc). It needs `requirements.txt` and raw data, which `code/fetch_*.py` download. The asset report's tables come from `report/build_site_data.py`.

## Credits
- Contains BMRS data © Elexon Limited copyright and database right 2026. [Licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/).
- Contains modified Copernicus Sentinel data 2019 to 2026. [Terms](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice).
- Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) (DUKES 2026).

The MIT licence covers the code only. Data and images stay under the terms above.
