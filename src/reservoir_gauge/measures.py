"""Asset measures. Each function says where its numbers come from: public filings, or the inferred level."""
from __future__ import annotations

import numpy as np
import pandas as pd

HALF_HOURS_PER_YEAR = 48 * 365.25


def year_of(index) -> np.ndarray:
    """Stamps mark the end of a half hour, so midnight on 1 January belongs to the old year."""
    return (index - pd.Timedelta("1min")).year


def operation(meter: pd.DataFrame, flow: pd.DataFrame, rated_mw: float, storage_mwh: float | None, natural_inflow: bool) -> pd.DataFrame:
    """Filings only (B1610 meter)."""
    y = year_of(flow.index)
    g = flow.groupby(y)
    n = g.size()
    running = meter.fillna(0) > 1
    pumping = meter.fillna(0) < -10
    t = pd.DataFrame({
        "days_covered": n / 48,
        "output_gwh": g.output.sum() / 1e3,
        "pumping_gwh": g.pumping.sum() / 1e3,
    })
    ratio = t.output_gwh / t.pumping_gwh
    all_in = t.output_gwh / (g.all_draw.sum() / 1e3)
    if natural_inflow:
        t["output_over_pumping"] = ratio
    else:
        t["round_trip_efficiency"] = ratio
        t["round_trip_efficiency_all_draw"] = all_in
        if storage_mwh:
            t["efficiency_unknown_store_change"] = storage_mwh / 1e3 / t.pumping_gwh
    if storage_mwh:
        t["full_cycles_per_year"] = t.output_gwh * 1e3 / storage_mwh * HALF_HOURS_PER_YEAR / n
    t["load_factor"] = t.output_gwh * 1e3 / (rated_mw * n / 2)
    t["highest_output_mw"] = g.output.max() * 2
    t["share_of_time_generating"] = (flow.output > 0).groupby(y).mean()
    t["share_of_time_pumping"] = (flow.pumping > 0).groupby(y).mean()
    starts = lambda on: (on & ~on.shift(1, fill_value=False)).sum(axis=1).groupby(y).sum() / on.shape[1] * HALF_HOURS_PER_YEAR / n
    t["generating_starts_per_unit_per_year"] = starts(running)
    t["pumping_starts_per_unit_per_year"] = starts(pumping)
    t["half_hours_with_missing_readings"] = (flow.units_missing > 0).groupby(y).sum()
    t.index.name = "year"
    return t


def declared(limits: pd.DataFrame, rated_mw: float) -> pd.DataFrame:
    """Filings only (MELS)."""
    y, total = year_of(limits.index), limits.sum(axis=1, min_count=limits.shape[1])
    at16 = _at_16(limits.index)
    t = pd.DataFrame({
        "declared_mw_mean": total.groupby(y).mean(),
        "declared_mw_mean_1600": total[at16].groupby(limits.index[at16].year).mean(),
        "declared_mw_highest": total.groupby(y).max(),
    })
    t["declared_share_of_rating"] = t.declared_mw_mean / rated_mw
    t["units_at_zero_mean"] = (limits <= 0).sum(axis=1).groupby(y).mean()
    t["share_of_time_all_units_at_zero"] = (limits <= 0).all(axis=1).groupby(y).mean()
    t.index.name = "year"
    return t


def unit_availability(limits: pd.DataFrame) -> pd.DataFrame:
    """Filings only (MELS). Share of half hours in which each unit declared any output at all."""
    t = (limits > 0).where(limits.notna()).astype(float).groupby(year_of(limits.index)).mean()
    t.columns = [f"share_available_{u.split('_')[-1]}" for u in limits]
    t["share_available_mean_of_units"] = t.mean(axis=1)
    t.index.name = "year"
    return t


def _at_16(index):
    return np.asarray((index.hour == 16) & (index.minute == 0))


def backed_hours(level: pd.Series, limits: pd.DataFrame, band_mwh: float, storage_mwh: float, rated_mw: float) -> pd.DataFrame:
    """Needs the inferred level. Stored energy at 16:00 UTC divided by the output declared for that moment."""
    k = _at_16(level.index)
    lv, mw = level[k], limits.sum(axis=1, min_count=limits.shape[1])[k]
    lv, mw = lv[mw > 0], mw[mw > 0]
    y = lv.index.year
    low, high = (lv - band_mwh).clip(lower=0), (lv + band_mwh).clip(upper=storage_mwh)
    t = pd.DataFrame({"days_with_output_declared": lv.groupby(y).size(), "median_hours": (lv / mw).groupby(y).median()})
    t["median_hours_low"], t["median_hours_high"] = (low / mw).groupby(y).median(), (high / mw).groupby(y).median()
    for h in (2, 4):
        t[f"share_of_days_under_{h}h"] = (lv / mw < h).groupby(y).mean()
        t[f"share_of_days_under_{h}h_low"] = (high / mw < h).groupby(y).mean()
        t[f"share_of_days_under_{h}h_high"] = (low / mw < h).groupby(y).mean()
    t["median_hours_if_full_rating"] = (lv / rated_mw).groupby(y).median()
    t.index.name = "year"
    return t


def time_at_level(level: pd.Series, band_mwh: float, storage_mwh: float) -> pd.DataFrame:
    """Needs the inferred level. Share of half hours in each fifth of the range."""
    y, f = year_of(level.index), level / storage_mwh
    t = pd.DataFrame({
        f"share_{a}_to_{a + 20}": ((f >= a / 100) & ((f < (a + 20) / 100) | (a == 80))).groupby(y).mean() for a in range(0, 100, 20)
    })
    b = band_mwh / storage_mwh
    t["share_under_20_low"], t["share_under_20_high"] = (f + b < .2).groupby(y).mean(), (f - b < .2).groupby(y).mean()
    t["share_over_80_low"], t["share_over_80_high"] = (f - b >= .8).groupby(y).mean(), (f + b >= .8).groupby(y).mean()
    day = level.groupby((level.index - pd.Timedelta("1min")).normalize())
    swing = day.max() - day.min()
    t["median_daily_swing_mwh"] = swing.groupby(swing.index.year).median()
    t.index.name = "year"
    return t


def runs(on: pd.Series, at_least_days: float) -> pd.DataFrame:
    """Unbroken spells where `on` is true. Stamps mark the end of each half hour."""
    on = on.fillna(False).astype(bool)
    block = (on != on.shift()).cumsum()[on]
    s = pd.DataFrame({"start_utc": block.index, "b": block.values}).groupby("b").start_utc.agg(["min", "max"]).reset_index(drop=True)
    out = pd.DataFrame({"start_utc": s["min"] - pd.Timedelta("30min"), "end_utc": s["max"]})
    out["days"] = (out.end_utc - out.start_utc) / pd.Timedelta(days=1)
    return out[out.days >= at_least_days].reset_index(drop=True)


def standstills(flow: pd.DataFrame, at_least_days: float = 3) -> pd.DataFrame:
    """Filings only (meter). Spells with no pumping and no output from any unit. Missing readings count as no flow and are counted beside each spell."""
    out = runs(flow.pumping + flow.output == 0, at_least_days)
    out["half_hours_without_readings"] = [int((flow.units_missing[(flow.index > a) & (flow.index <= b)] > 0).sum()) for a, b in zip(out.start_utc, out.end_utc)]
    return out


def unit_outages(limits: pd.DataFrame, at_least_days: float = 14) -> pd.DataFrame:
    """Filings only (MELS). Spells in which one unit declared that it could deliver nothing.
    Limits are instantaneous, so a spell is read from half-hourly samples and is good to half an hour."""
    parts = [runs(limits[u] <= 0, at_least_days).assign(unit=u) for u in limits]
    out = pd.concat(parts, ignore_index=True)
    return out[["unit", "start_utc", "end_utc", "days"]].sort_values(["start_utc", "unit"], ignore_index=True)


def with_causes(outages: pd.DataFrame, notices: pd.DataFrame) -> pd.DataFrame:
    """Adds the operator's stated cause: full-outage notices for the same unit covering a tenth or more of the spell, longest overlap first."""
    n = notices[(notices.available_mw == 0) & notices.event.str.startswith("Production", na=False)]
    causes = []
    for o in outages.itertuples():
        x = n[n.unit == o.unit]
        lap = (x.to_utc.clip(upper=o.end_utc) - x.from_utc.clip(lower=o.start_utc)) / pd.Timedelta(days=1)
        x = x.assign(lap=lap)[lap >= max(1, o.days / 10)].sort_values("lap", ascending=False)
        said = dict.fromkeys(f"{c or 'no cause given'} ({str(p).lower()})" for c, p in zip(x.cause.fillna(""), x.planned))
        causes.append("; ".join(said) or "no matching notice")
    return outages.assign(operator_stated_cause=causes)
