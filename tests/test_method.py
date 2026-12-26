"""The balance, its band, and their link to the frozen test."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from conftest import lake

from reservoir_gauge.balance import flows, two_way_level
from reservoir_gauge.band import dinorwig_band, satellite_check

ROOT = Path(__file__).parents[1]


def test_recovers_a_known_level():
    pump, gen, true = lake()
    r = two_way_level(pump, gen, 9100)
    ok = r.settled
    assert ok.mean() > .5
    assert np.abs(r.level_mwh - true)[ok].max() < 100


def test_level_stays_between_empty_and_full():
    pump, gen, _ = lake(seed=3)
    r = two_way_level(pump * 1.1, gen, 9100)
    assert r.level_mwh.between(0, 9100).all()


def test_touching_a_limit_removes_past_error():
    pump, gen, _ = lake(seed=1)
    wrong = pump.copy()
    wrong.iloc[:200] = 0                                   # lose the first days of pumping
    a, b = two_way_level(pump, gen, 9100).level_mwh, two_way_level(wrong, gen, 9100).level_mwh
    assert np.allclose(a.iloc[48 * 100:], b.iloc[48 * 100:])


def test_too_short_a_window_is_never_settled():
    pump, gen, _ = lake()
    assert not two_way_level(pump.iloc[:48], gen.iloc[:48], 9100).settled.any()


def test_flows_leave_out_machines_spinning_in_air_and_count_gaps():
    m = pd.DataFrame({"a": [-5.0, -140.0, np.nan], "b": [100.0, 0.5, 50.0]}, index=pd.date_range("2023-01-01", periods=3, freq="30min"))
    f = flows(m)
    assert f.pumping.tolist() == [0, 140, 0] and f.output.tolist() == [100, 0, 50]
    assert f.all_draw.tolist() == [5, 140, 0] and f.units_missing.tolist() == [0, 0, 1]


def test_same_as_the_balance_in_the_frozen_test():
    sys.path.insert(0, str(ROOT / "code"))
    try:
        from gauge import clipwalk
    finally:
        sys.path.pop(0)
    P, G, _ = lake(seed=2)
    N, cap = 0 * P, 9100.0                                 # the next three lines are the frozen recipe in code/confirm.py
    w, *_ = clipwalk(P, G, N, .75, 0, cap)
    b, *_ = clipwalk(G[::-1], P[::-1] * .75, 0 * N[::-1], 1., 0, cap)
    b = np.r_[b[::-1][1:], cap / 2]
    assert np.allclose(two_way_level(P, G, cap).level_mwh, (w + b) / 2)


def test_satellite_table_is_the_frozen_test_output():
    d, frozen = satellite_check(), pd.read_csv(ROOT / "out" / "confirm_images.csv")
    new = d[d.period == "unseen"]
    assert new.scene_id.tolist() == frozen.id.tolist()
    assert np.allclose(new.area_ha, frozen.area_ha) and np.allclose(new.inferred_mwh, frozen.clip75_twoway)
    assert round(np.corrcoef(new.inferred_mwh, new.area_ha)[0, 1], 3) == 0.922


def test_band_counts_every_image():
    b = dinorwig_band()
    assert (b["images"], b["lake_states"]) == (41, 34)
    assert b["half_width_mwh"] == 1200
    assert b["images_inside"] / b["images"] >= .9 and b["lake_states_inside"] / b["lake_states"] >= .9
    assert b["largest_miss_mwh"] > 4000                    # the misread image is still in there


@pytest.mark.skipif(not (ROOT / "holdout" / "dino_meter.csv.gz").exists(), reason="raw meter files are not in git")
def test_reproduces_all_64_levels_from_the_raw_meter():
    d = pd.concat([pd.read_csv(ROOT / f / "dino_meter.csv.gz", parse_dates=["t"]) for f in ("data", "holdout")]).drop_duplicates(["u", "t"], keep="last")
    m = d.pivot_table(index="t", columns="u", values="q")
    m = m.reindex(pd.date_range(m.index[0], m.index[-1], freq="30min"))
    f = flows(m)
    lv, s = two_way_level(f.pumping, f.output, 9100).level_mwh, satellite_check()
    got = np.interp(s.time_utc.dt.tz_localize(None).astype("datetime64[ns]").astype("int64"), lv.index.astype("datetime64[ns]").astype("int64"), lv)
    assert np.abs(got - s.inferred_mwh).max() < .06        # the stored values are rounded to 0.1
