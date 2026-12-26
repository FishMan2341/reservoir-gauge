"""Error band for the inferred level, taken from the satellite comparison.

`data/satellite_check.csv` holds every image used: 23 from 2019 to 2020 that set the area-to-energy curve, and 41 from
2021 to 2026 that the method had never seen. The band is the split-conformal 90% rank of the 41 absolute misses,
rounded up to 0.1 GWh. It counts the satellite's own mistakes against the gauge, including one misread image.
"""
from __future__ import annotations

import math
from functools import lru_cache
from importlib.resources import files

import numpy as np
import pandas as pd

COVERAGE = 0.90


@lru_cache(maxsize=1)
def satellite_check() -> pd.DataFrame:
    with (files("reservoir_gauge") / "data" / "satellite_check.csv").open(encoding="utf-8") as f:
        return pd.read_csv(f, parse_dates=["time_utc"])


@lru_cache(maxsize=1)
def dinorwig_band() -> dict:
    d = satellite_check()
    fit, new = d[d.period == "calibration"], d[d.period == "unseen"]
    curve = np.polyfit(fit.area_ha, fit.inferred_mwh, 2)
    miss = (new.inferred_mwh - np.polyval(curve, new.area_ha)).abs()
    rank = math.ceil((len(miss) + 1) * COVERAGE)
    half = math.ceil(np.sort(miss.to_numpy())[rank - 1] / 100) * 100
    states = miss.groupby(new.lake_state).first()
    return {
        "half_width_mwh": float(half),
        "target_coverage": COVERAGE,
        "images": int(len(miss)),
        "images_inside": int((miss <= half).sum()),
        "lake_states": int(len(states)),
        "lake_states_inside": int((states <= half).sum()),
        "largest_miss_mwh": round(float(miss.max())),
        "curve_mwh_from_ha": [float(c) for c in curve],
        "covers": "All but one of the 41 images fall between March and October, late morning. Winter is untested.",
        "leaves_out": "Any error in the published 9.1 GWh itself, which would stretch every level by the same share.",
    }
