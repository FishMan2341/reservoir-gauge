import numpy as np
import pandas as pd
import pytest

from reservoir_gauge import measures as m
from reservoir_gauge.balance import flows
from reservoir_gauge.elexon import limits_in_force


def meter(values, start="2023-06-01 00:30"):
    v = np.asarray(values, float)
    return pd.DataFrame(v, columns=[f"u{i}" for i in range(v.shape[1])], index=pd.date_range(start, periods=len(v), freq="30min"))


def test_efficiency_cycles_and_starts():
    day = [[-100, 0]] * 8 + [[0, 0]] * 8 + [[75, 0]] * 8 + [[0, -5]] * 24
    q = meter(day * 10)
    t = m.operation(q, flows(q), 300, 6000, False).loc[2023]
    assert t.output_gwh == pytest.approx(6) and t.pumping_gwh == pytest.approx(8)
    assert t.round_trip_efficiency == pytest.approx(.75)
    assert t.round_trip_efficiency_all_draw == pytest.approx(6 / 9.2)
    assert t.full_cycles_per_year == pytest.approx(1 / 10 * 365.25)
    assert t.generating_starts_per_unit_per_year == pytest.approx(10 / 2 / 10 * 365.25)
    assert t.highest_output_mw == 150
    assert t.load_factor == pytest.approx(6000 / (300 * 240))


def test_ratio_is_not_called_efficiency_where_rain_fills_the_lake():
    q = meter([[-100], [90]])
    t = m.operation(q, flows(q), 300, None, True)
    assert "output_over_pumping" in t and not [c for c in t if "efficiency" in c or "cycles" in c]


def test_midnight_on_new_year_belongs_to_the_old_year():
    q = meter([[10.0], [20.0]], "2024-01-01 00:00")
    t = m.operation(q, flows(q), 300, None, True)
    assert t.output_gwh.to_dict() == {2023: .01, 2024: .02}


def test_later_declaration_replaces_an_earlier_one():
    idx = pd.date_range("2023-01-01", periods=6, freq="30min")
    T = pd.Timestamp
    d = pd.DataFrame([("a", T("2023-01-01 01:00"), T("2023-01-01 02:00"), 0, 0, T("2022-12-31 12:00"), 2),
                      ("a", T("2023-01-01 00:00"), T("2023-01-01 03:00"), 300, 300, T("2022-12-30"), 1)],
                     columns=["unit", "from_utc", "to_utc", "mw_from", "mw_to", "notified_utc", "sequence"])
    assert limits_in_force(d, idx, ["a"]).a.tolist() == [300, 300, 0, 0, 300, 300]


def test_outage_spells():
    idx = pd.date_range("2023-01-01 00:30", periods=48 * 40, freq="30min")
    lim = pd.DataFrame({"a": 300.0, "b": 300.0}, index=idx)
    lim.loc["2023-01-05 00:30":"2023-01-25 00:00", "b"] = 0
    lim.loc["2023-01-30 00:30":"2023-01-31 00:00", "a"] = 0
    o = m.unit_outages(lim)
    assert o.unit.tolist() == ["b"] and o.days[0] == pytest.approx(20)
    T = pd.Timestamp
    said = pd.DataFrame([("b", "Production unavailability", 0, T("2023-01-04"), T("2023-01-26"), "Overhaul", "Planned"),
                         ("a", "Production unavailability", 0, T("2023-01-04"), T("2023-01-26"), "Other unit", "Planned"),
                         ("b", "Production unavailability", 150, T("2023-01-04"), T("2023-01-26"), "Part load", "Planned")],
                        columns=["unit", "event", "available_mw", "from_utc", "to_utc", "cause", "planned"])
    assert m.with_causes(o, said).operator_stated_cause.tolist() == ["Overhaul (planned)"]
    assert m.with_causes(o, said.iloc[1:]).operator_stated_cause.tolist() == ["no matching notice"]
    assert o.start_utc[0] == pd.Timestamp("2023-01-05") and o.end_utc[0] == pd.Timestamp("2023-01-25")


def test_unit_availability_counts_any_declared_output():
    idx = pd.date_range("2023-01-01 00:30", periods=4, freq="30min")
    lim = pd.DataFrame({"T_A-1": [0, 0, 10.0, 300], "T_A-2": [300.0, 300, 300, np.nan]}, index=idx)
    t = m.unit_availability(lim).loc[2023]
    assert t["share_available_A-1"] == .5 and t["share_available_A-2"] == 1 and t.share_available_mean_of_units == .75


def test_standstill_runs_through_a_gap_and_says_so():
    q = meter([[50.0]] + [[0.0]] * 200 + [[50.0]])
    q.iloc[90:100] = np.nan
    s = m.standstills(flows(q))
    assert len(s) == 1 and s.half_hours_without_readings[0] == 10 and s.days[0] == pytest.approx(200 / 48)


def test_backed_hours_and_band():
    idx = pd.date_range("2023-06-01 00:30", periods=48 * 3, freq="30min")
    level = pd.Series(4000.0, index=idx)
    lim = pd.DataFrame({"a": 500.0, "b": 500.0}, index=idx)
    lim.loc["2023-06-03"] = 0                              # nothing declared: the day is left out, not counted as infinite
    t = m.backed_hours(level, lim, 1200, 9100, 1728).loc[2023]
    assert t.days_with_output_declared == 2
    assert (t.median_hours_low, t.median_hours, t.median_hours_high) == pytest.approx((2.8, 4, 5.2))
    assert t.share_of_days_under_4h == 0 and t.share_of_days_under_4h_high == 1


def test_time_at_level_adds_up():
    idx = pd.date_range("2023-06-01 00:30", periods=101, freq="30min")
    t = m.time_at_level(pd.Series(np.linspace(0, 9100, 101), index=idx), 1200, 9100).loc[2023]
    assert t[[c for c in t.index if "_to_" in c]].sum() == pytest.approx(1)
    assert t.share_under_20_low <= t.share_0_to_20 <= t.share_under_20_high
