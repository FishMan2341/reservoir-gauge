# Reservoir Gauge
How full is Britain's largest pumped-storage plant? This reconstructs the energy in Dinorwig's upper lake from its public electricity meter, then checks it against the lake's area in Sentinel-2 images.

**Result: passed its one frozen test, by a thin margin.** On 41 satellite images from 2021 to 2026, never used to build it, the reconstructed level matched lake area at r 0.90 (95% interval 0.77 to 0.97), with error 47% below the best simple baseline.

Read this too: eight images show one long shutdown, so there are 34 distinct lake states, under the test's own minimum of 40. A plain clipped energy balance did better (r 0.92) than the filter tested here. The method failed at Cruachan. Winter is untested. No trading value was found.

- [Result in full](RESULT.md)
- [Frozen test and pass rule](CANDIDATE.md)
- [Changes made in review, before the test](CHANGES_BEFORE_UNSEALING.md)
- [Everything explored](RESEARCH_LEDGER.md)
- [Which decisions it could serve](INDUSTRY_USE.md)

## Prior work
Not new: rebuilding stored energy from public output data with efficiency and clipping, done for Australian batteries and checked against published charge ([arXiv 2607.13002](https://arxiv.org/html/2607.13002)) and shown as inferred charge by [NEMPulse](https://nempulse.com.au/glossary/rte). Using lake area as a stand-in for storage ([example](https://doi.org/10.3390/rs14081860)). Estimating GB pumped-storage capacity from schedules ([arXiv 2506.04107](https://arxiv.org/pdf/2506.04107)).
Not found in about ten searches: a stored-energy history of a pumped-storage plant from its public meter, checked against its upper lake from space. Private vendors may have one.

## Rebuild
Python 3.11, `pip install -r requirements.txt`. Raw data are not included. `code/fetch_meter.py`, `fetch_sched.py`, `fetch_mel.py`, `fetch_scl.py` and `fetch_bands.py` download them without an account. `data/INPUT_SHA256.txt` lists the hashes of the discovery inputs. `code/discovery/` holds exploratory scripts, kept as a record. Tests: `code/test_all.py --rehearse`.

## Data
Contains BMRS data © Elexon Limited copyright and database right 2026 ([licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/)). Contains modified Copernicus Sentinel data 2019 to 2026. Code: MIT.
