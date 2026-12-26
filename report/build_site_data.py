"""Runs the tool on all four plants and writes the small derived files in site-data/, then refreshes the tables in ASSET_REPORT.md.

  reservoir-gauge fetch PLANT --start 2019-02-01 --end 2026-12-01      (once for each plant)
  python report/build_site_data.py [CACHE_FOLDER]
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from reservoir_gauge.band import dinorwig_band, satellite_check
from reservoir_gauge.measures import runs
from reservoir_gauge.plants import PLANTS
from reservoir_gauge.report import build, table_markdown, write

OUT, START, END = Path("site-data"), dt.date(2019, 2, 1), dt.date(2026, 12, 1)
cache = sys.argv[1] if len(sys.argv) > 1 else None
csv = lambda d, name, **k: d.to_csv(OUT / name, lineterminator="\n", **k)
R = {k: build(p, START, END, cache) for k, p in PLANTS.items()}
for k, r in R.items():
    write(r, OUT / k)
T = {k: {t.key: t.data for t in r["tables"]} for k, r in R.items()}

# ---- benchmark: only what the meters and declarations say, the same way at every plant
rows = []
for k, p in PLANTS.items():
    t = T[k]["operation"].join(T[k]["declared"])
    ratio = t["output_over_pumping"] if p.natural_inflow else t["round_trip_efficiency"]
    rows.append(pd.DataFrame({
        "plant": p.name, "rated_mw": p.rated_mw, "days_covered": t.days_covered, "declared_share_of_rating": t.declared_share_of_rating,
        "output_gwh": t.output_gwh, "pumping_gwh": t.pumping_gwh, "load_factor": t.load_factor, "output_over_pumping": ratio,
        "ratio_is_an_efficiency": not p.natural_inflow, "share_of_time_generating": t.share_of_time_generating,
        "generating_starts_per_unit_per_year": t.generating_starts_per_unit_per_year, "pumping_starts_per_unit_per_year": t.pumping_starts_per_unit_per_year,
        "highest_output_mw": t.highest_output_mw, "share_of_time_all_units_at_zero": t.share_of_time_all_units_at_zero}).reset_index())
B = pd.concat(rows, ignore_index=True)
csv(B, "benchmark.csv", index=False, float_format="%.5g")

# ---- level by day, and one fortnight by half hour
r = R["dinorwig"]
lv, f, mw = r["level"], r["flows"], r["limits"].sum(axis=1, min_count=6)
day = (lv.index - pd.Timedelta("1min")).normalize()
g = lv.groupby(day)
at16 = lv.index.hour * 60 + lv.index.minute == 16 * 60
D = pd.DataFrame({
    "level_mean_mwh": g.level_mwh.mean(), "level_min_mwh": g.level_mwh.min(), "level_max_mwh": g.level_mwh.max(), "level_1600_mwh": lv.level_mwh[at16].set_axis(day[at16]),
    "level_1600_low_mwh": lv.low_mwh[at16].set_axis(day[at16]), "level_1600_high_mwh": lv.high_mwh[at16].set_axis(day[at16]), "declared_1600_mw": mw[at16].set_axis(day[at16]),
    "output_mwh": f.output.groupby(day).sum(), "pumping_mwh": f.pumping.groupby(day).sum(), "settled": g.settled.all(), "half_hours_with_missing_readings": (f.units_missing > 0).groupby(day).sum()})
D.index = D.index.strftime("%Y-%m-%d")
D.index.name = "date_utc"
csv(D.round(0), "level_daily.csv", float_format="%.0f")
w = lv.join(f[["output", "pumping"]])["2026-07-06 00:30":"2026-07-20 00:00"]
w = w[["level_mwh", "low_mwh", "high_mwh", "output", "pumping"]].rename(columns={"output": "output_mwh", "pumping": "pumping_mwh"})
csv(w, "level_halfhourly_2026-07.csv", float_format="%.1f", date_format="%Y-%m-%dT%H:%M:%SZ")

# ---- cross-check with government statistics: DUKES 2026 table 5.16, pumped storage, GWh
DUKES = pd.DataFrame({"dukes_output_gwh": [1567.1325, 1893.4905, 1990.8831, 1823.3406, 2059.8794, 1437.3549],
                      "dukes_input_gwh": [2068.353094, 2512.150396, 2600.17578, 2365.1093704, 2708.2292093, 1766.821225808]}, index=pd.RangeIndex(2020, 2026, name="year"))
four = B.groupby("year")[["output_gwh", "pumping_gwh"]].sum()
draw = sum(r["flows"].all_draw.groupby((r["flows"].index - pd.Timedelta("1min")).year).sum() for r in R.values()) / 1e3
X = DUKES.join(four).join(draw.rename("all_draw_gwh"))
X["output_difference"] = X.output_gwh / X.dukes_output_gwh - 1
X["input_difference"] = X.all_draw_gwh / X.dukes_input_gwh - 1
X["dukes_output_over_input"], X["meter_output_over_all_draw"] = X.dukes_output_gwh / X.dukes_input_gwh, X.output_gwh / X.all_draw_gwh
csv(X, "crosscheck_dukes.csv", float_format="%.5g")

# ---- cross-check with Arup's note for Ofgem (P02, 27 November 2026, tables 5 and 6): hours at zero in 2024 for six units it sampled; then the same count for every unit
ARUP = {"CRUA-1": (458, 301), "CRUA-2": (461, 402), "DINO-1": (1942, 499.5), "DINO-3": (346, 80), "FOYE-1": (1153.5, 335.5), "FOYE-2": (802.5, 336.5)}
rows = []
for k, r_ in R.items():
    L = r_["limits"]["2024-01-01 00:30":"2025-01-01 00:00"]
    for u in L:
        spells, name = runs(L[u] <= 0, 0), u.split("_")[-1]
        rows.append({"plant": PLANTS[k].name, "unit": name, "hours_at_zero_2024": (L[u] <= 0).sum() / 2, "longest_spell_hours": spells.days.max() * 24 if len(spells) else 0,
                     "arup_hours_at_zero": ARUP.get(name, (np.nan,))[0], "arup_longest_spell_hours": ARUP.get(name, (0, np.nan))[1], "share_of_time_available": (L[u] > 0).sum() / L[u].notna().sum()})
A = pd.DataFrame(rows)
csv(A, "crosscheck_arup_2024.csv", index=False, float_format="%.5g")

# ---- test summary, copied from the frozen output so the page cannot drift from it
c, b = json.load(open("out/confirm_result.json")), dinorwig_band()
d, names = c["dino"], {"clip75_twoway": "Plain 75% balance, both ways (used by this tool)", "gauge_hindsight": "Filter, the version tested", "clip75": "Plain 75% balance, one way",
                       "detrend30d": "Net pumping less its 30-day average", "net48": "Net pumping over 48 hours"}
rank = lambda v: float(f"{v:.4g}")
json.dump({
    "claim": "The level rebuilt from the public meter tracks the upper lake's area in satellite images from years never used to build it.",
    "test": {"date": "2026-12-26", "runs": 1, "images": d["n"], "distinct_lake_states": b["lake_states"], "minimum_images": 40, "years": "2021 to 2026", "r": rank(d["r"]), "r_interval_95": [rank(v) for v in d["r_ci"]],
             "r_interval_95_one_image_per_lake_state": [0.727, 0.988], "bar": {"r": .85, "lower_end": .75}, "passed": True, "passes_if_each_lake_state_counts_once": False},
    "methods": [{"key": k, "name": v, "r": rank(d["r_all"][k]), "r_interval_95": [rank(x) for x in d["r_ci_all"][k]], "error_ha": rank(d["rmse_ha"][k])} for k, v in names.items()] + [{"key": "constant", "name": "Always the average", "r": None, "r_interval_95": None, "error_ha": rank(d["rmse_ha"]["constant"])}],
    "other_lakes": [{"plant": "Ffestiniog", "images": c["ffes_auto"]["n"], "r": rank(c["ffes_auto"]["r"]), "r_net_pumping": rank(c["ffes_auto"]["r_all"]["detrend30d"]), "verdict": "met its bar of 0.70, but simple net pumping did as well and the energy scale was wrong"},
                    {"plant": "Cruachan", "images": c["crua_auto"]["n"], "r": rank(c["crua_auto"]["r"]), "verdict": "failed"}, {"plant": "Foyers", "images": 0, "r": None, "verdict": "not tested"}],
    "band": b,
    "caveats": ["Eight of the 41 images show one 118-day shutdown, so there are 34 distinct lake states. Counted that way the interval's lower end, 0.73, misses the 0.75 bar.",
                "A plain two-way 75% balance did slightly better (0.92) than the filter that was tested (0.90).",
                "It met its bar at Ffestiniog, but simple net pumping did as well. It failed at Cruachan.", "Winter is untested by satellite.",
                "The level did not improve forecasts of output, pumping or price."]}, open(OUT / "test_summary.json", "w", encoding="utf-8", newline="\n"), indent=1)

# ---- refresh the tables inside the written report
keep = {"operation": ["output_gwh", "pumping_gwh", "round_trip_efficiency", "round_trip_efficiency_all_draw", "full_cycles_per_year", "load_factor", "highest_output_mw", "generating_starts_per_unit_per_year"],
        "declared": ["declared_mw_mean", "declared_mw_mean_1600", "declared_mw_highest", "declared_share_of_rating", "units_at_zero_mean", "share_of_time_all_units_at_zero"]}
blocks = {k: table_markdown(v[keep[k]] if k in keep else v) for k, v in T["dinorwig"].items()}
for col in ("declared_share_of_rating", "load_factor", "generating_starts_per_unit_per_year", "output_over_pumping"):
    p = B.pivot(index="year", columns="plant", values=col)[[p.name for p in PLANTS.values()]]
    fmt = (lambda v: f"{v:,.0f}") if "starts" in col else (lambda v: f"{100 * v:.0f}%")
    blocks["bench_" + col] = "\n".join(["| Plant | " + " | ".join(map(str, p.index)) + " |", "|---|" + "---:|" * len(p), *("| " + " | ".join([n, *map(fmt, p[n])]) + " |" for n in p)]) + "\n"
pct = lambda v: f"{100 * v:+.1f}%"
blocks["dukes"] = "\n".join(["| Year | Output, DUKES | Output, meters | Gap | Input, DUKES | Input, meters | Gap |", "|---|---:|---:|---:|---:|---:|---:|",
    *(f"| {y} | {v.dukes_output_gwh:,.0f} | {v.output_gwh:,.0f} | {pct(v.output_difference)} | {v.dukes_input_gwh:,.0f} | {v.all_draw_gwh:,.0f} | {pct(v.input_difference)} |" for y, v in X.iterrows())]) + "\n"
num = lambda v: "not in the sample" if pd.isna(v) else f"{v:,.1f}".removesuffix(".0")
blocks["arup"] = "\n".join(["| Unit | Hours at zero in 2024, Arup | Same, this tool | Longest spell, Arup | Same, this tool | Time available |", "|---|---:|---:|---:|---:|---:|",
    *(f"| {v.unit} | {num(v.arup_hours_at_zero)} | {num(v.hours_at_zero_2024)} | {num(v.arup_longest_spell_hours)} | {num(v.longest_spell_hours)} | {100 * v.share_of_time_available:.0f}% |" for v in A.itertuples())]) + "\n"
doc = Path("ASSET_REPORT.md")
if doc.exists():
    s = doc.read_text(encoding="utf-8")
    for k, v in blocks.items():
        s = re.sub(rf"(<!-- {k} -->\n).*?(<!-- end -->)", lambda m: m[1] + v + m[2], s, flags=re.S)
    doc.write_text(s, encoding="utf-8", newline="\n")
if "--show" in sys.argv:
    for k, v in blocks.items():
        print("##", k), print(v)
ok = lv.settled
print("settled", lv.index[ok][0], lv.index[ok][-1], "satellite rows", len(satellite_check()))
