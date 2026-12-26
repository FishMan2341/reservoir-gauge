"""Stored energy from a meter: a plain energy balance with a floor and a ceiling, walked both ways through time.

Pumping raises the store by 75% of the energy drawn. Generating lowers it by the energy delivered.
The store cannot fall below empty or rise above full, and each touch of a limit wipes out accumulated error.
One walk runs forwards and one backwards. The estimate is their average, so it uses later data: it describes the
past, it does not forecast.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

ROUND_TRIP = 0.75        # fixed, not fitted. The published average for Dinorwig is 74 to 76%
SPIN_LIMIT = 10.0        # MWh per half hour per unit. Smaller draws are machines spinning in air, not pumping
SETTLED_GAP = 100.0      # MWh, small beside the 1,200 MWh error band
OUTPUT_MIN = 1.0         # MWh per half hour per unit


def flows(meter: pd.DataFrame) -> pd.DataFrame:
    """Station totals per half hour. Missing readings count as zero flow and are reported in `units_missing`."""
    g = meter.fillna(0.0)
    return pd.DataFrame({
        "pumping": (-g).where(g < -SPIN_LIMIT, 0.0).sum(axis=1),
        "output": g.where(g > OUTPUT_MIN, 0.0).sum(axis=1),
        "all_draw": (-g).clip(lower=0).sum(axis=1),
        "units_missing": meter.isna().sum(axis=1),
    })


def walk(steps, capacity: float, start: float) -> np.ndarray:
    """Running total held between 0 and capacity."""
    level, out = start, np.empty(len(steps))
    for i, s in enumerate(steps):
        level = min(max(level + s, 0.0), capacity)
        out[i] = level
    return out


def _settled(steps, capacity) -> np.ndarray:
    """True once a walk that began empty and one that began full agree within SETTLED_GAP: the unknown start no longer matters."""
    return np.abs(walk(steps, capacity, 0.0) - walk(steps, capacity, capacity)) < SETTLED_GAP


def two_way_level(pumping, output, capacity: float, round_trip: float = ROUND_TRIP) -> pd.DataFrame:
    """Stored energy at the end of each half hour, in MWh of electricity the plant can still deliver.

    `settled` is False near either end of the data, where the answer still depends on the assumed half-full start."""
    steps = np.asarray(round_trip * pumping - output, dtype=float)
    back = -steps[::-1]
    fwd = walk(steps, capacity, capacity / 2)
    bwd = np.r_[walk(back, capacity, capacity / 2)[::-1][1:], capacity / 2]
    settled = _settled(steps, capacity) & np.r_[_settled(back, capacity)[::-1][1:], False]
    return pd.DataFrame({"level_mwh": (fwd + bwd) / 2, "forward_mwh": fwd, "backward_mwh": bwd, "settled": settled}, index=pumping.index)
