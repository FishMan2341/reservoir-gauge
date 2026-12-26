"""Builds the asset report: a dictionary of tables with definitions, and a Markdown rendering."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from . import measures as m
from .balance import flows, two_way_level
from .band import dinorwig_band
from .elexon import read_limits, read_meter, read_notices
from .errors import GaugeError, NotValidated
from .plants import Plant

FILINGS = "public filings"
INFERRED = "inferred level"
CREDIT = ("Contains BMRS data © Elexon Limited copyright and database right {year}. "
          "Licence: https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/")


@dataclass
class Table:
    key: str
    title: str
    source: str
    definition: str
    data: pd.DataFrame


def infer_level(plant: Plant, meter: pd.DataFrame, storage_mwh: float | None = None, allow_unvalidated: bool = False) -> pd.DataFrame:
    """Half-hourly level with its band. Refuses plants where the method failed, was no better than simple, or is untested."""
    if not plant.level_allowed and not allow_unvalidated:
        raise NotValidated(f"No stored-energy level for {plant.name}. {plant.status_note} "
                           "To see the raw balance anyway, marked as unvalidated, add --unvalidated and --storage-mwh.")
    if plant.level_allowed and storage_mwh not in (None, plant.storage_mwh):
        raise GaugeError(f"The check at {plant.name} used {plant.storage_mwh:,} MWh. Another capacity has no validated band.")
    capacity = storage_mwh or plant.storage_mwh
    if not capacity or capacity <= 0:
        raise GaugeError(f"Published storage figures for {plant.name} disagree, so give one with --storage-mwh.")
    f = flows(meter)
    lv = two_way_level(f.pumping, f.output, capacity)
    out = lv[["level_mwh"]].copy()
    if plant.level_allowed:
        half = dinorwig_band()["half_width_mwh"]
        out["low_mwh"], out["high_mwh"] = (lv.level_mwh - half).clip(lower=0), (lv.level_mwh + half).clip(upper=capacity)
    out["share_full"] = lv.level_mwh / capacity
    out["settled"] = lv.settled
    out["units_missing"] = f.units_missing
    out["status"] = "inferred, checked by satellite" if plant.level_allowed else "UNVALIDATED"
    return out


def build(plant: Plant, start: dt.date, end: dt.date, cache=None) -> dict:
    meter = read_meter(plant, start, end, cache)
    limits, notices = read_limits(plant, meter.index, cache), read_notices(plant, start, end, cache)
    if meter.isna().all(axis=None):
        raise GaugeError(f"Elexon returned no meter readings for {plant.name} between {start} and {end}.")
    f = flows(meter)
    T = [Table("operation", "Energy, efficiency and use", FILINGS,
               "Output and pumping are metered at the grid connection. Pumping leaves out draws under 10 MWh per unit per half hour (machines spinning in air); "
               "the `all_draw` efficiency counts them. "
               + ("Output over pumping is NOT an efficiency here: rain also fills the upper lake. " if plant.natural_inflow else
                  "Round-trip efficiency is output divided by pumping. The stored energy at the two year ends can differ, which moves it by at most `efficiency_unknown_store_change`. ")
               + (f"A full cycle is {plant.storage_mwh:,.0f} MWh of output (published capacity), scaled to a 365.25-day year. " if plant.storage_mwh else "")
               + f"Load factor is output over {plant.rated_mw:,.0f} MW held through every half hour covered. A start is one unit going from not generating (or not pumping) to doing so between half hours.",
               m.operation(meter, f, plant.rated_mw, plant.storage_mwh, plant.natural_inflow)),
         Table("declared", "Declared power", FILINGS,
               "The sum over units of the maximum output each declared it could deliver (Elexon MELS), latest submission in force, averaged over all half hours and at 16:00 UTC. "
               f"The share is of {plant.rated_mw:,.0f} MW.", m.declared(limits, plant.rated_mw)),
         Table("unit_availability", "Time each unit was available", FILINGS,
               "Share of half hours in which the unit declared a maximum output above zero, at any size. This is the definition used in Arup's 2026 note for Ofgem. It is not Ofgem's licence measure, which counts partial output and pumping too.",
               m.unit_availability(limits)),
         Table("standstills", "Station standstills of three days or more", FILINGS,
               "No unit pumped or generated. Readings Elexon does not hold count as no flow and are counted in the last column.", m.standstills(f)),
         Table("unit_outages", "Units declared at zero for 14 days or more", FILINGS,
               "Unbroken spells in which a unit declared a maximum output of zero. The cause is the operator's own wording in its outage notices (REMIT).",
               m.with_causes(m.unit_outages(limits), notices))]
    band = level = None
    if plant.level_allowed:
        band, level = dinorwig_band(), infer_level(plant, meter)
        half, ok = band["half_width_mwh"], level[level.settled]
        T += [Table("backed_hours", "Hours of declared power backed by stored energy", INFERRED,
                    "Inferred stored energy at 16:00 UTC divided by the declared output at that moment. `low` and `high` move the level by the band. "
                    f"`if_full_rating` divides by {plant.rated_mw:,.0f} MW instead, to separate the lake from the machines.",
                    m.backed_hours(ok.level_mwh, limits.loc[ok.index], half, plant.storage_mwh, plant.rated_mw)),
              Table("time_at_level", "Time spent at each level", INFERRED,
                    "Share of half hours in each fifth of the published range. `low` and `high` move the level by the band. Daily swing is the day's highest level less its lowest.",
                    m.time_at_level(ok.level_mwh, half, plant.storage_mwh))]
    return {"plant": plant, "start": start, "end": end, "tables": T, "band": band, "level": level, "notices": notices, "meter": meter, "limits": limits, "flows": f}


def _cell(name, v):
    if isinstance(v, pd.Timestamp):
        return f"{v:%Y-%m-%d %H:%M}"
    if isinstance(v, str):
        return v.removeprefix("T_") if name == "unit" else v
    if pd.isna(v):
        return ""
    if name.startswith(("share_", "round_trip", "load_factor", "efficiency_", "declared_share", "output_over")):
        return f"{100 * v:.1f}%"
    if name.startswith(("median_hours", "units_at_zero", "days")) and v != int(v):
        return f"{v:.1f}"
    return f"{v:,.0f}"


def _label(name: str) -> str:
    units = {"mw": "MW", "mwh": "MWh", "gwh": "GWh", "utc": "UTC"}
    return " ".join(units.get(w, w) for w in name.split("_"))


def table_markdown(d: pd.DataFrame) -> str:
    """Years run across, measures run down. Event tables stay as they are."""
    if d.index.name == "year":
        head = ["Measure", *map(str, d.index)]
        rows = [[_label(c), *(_cell(c, v) for v in d[c])] for c in d]
    else:
        head = [_label(c) for c in d]
        rows = [[_cell(c, v) for c, v in r.items()] for r in d.to_dict("records")]
    if not rows:
        return "None.\n"
    line = lambda r: "| " + " | ".join(r) + " |"
    text = [d.index.name != "year" and all(isinstance(v, str) for v in d[c]) for c in d]
    align = ["---", *(["---:"] * len(d))] if d.index.name == "year" else ["---" if t else "---:" for t in text]
    return "\n".join([line(head), "|" + "|".join(align) + "|", *map(line, rows)]) + "\n"


def to_markdown(r: dict) -> str:
    p, b = r["plant"], r["band"]
    out = [f"# {p.name}: asset report, {r['start']} to {r['end']}", "",
           f"Stored-energy method at this plant: **{p.status}**. {p.status_note}", ""]
    if b:
        out += [f"Error band on the inferred level: ±{b['half_width_mwh']:,.0f} MWh. It holds {b['images_inside']} of {b['images']} unseen satellite images "
                f"({b['lake_states_inside']} of {b['lake_states']} distinct lake states). {b['covers']} {b['leaves_out']}", ""]
    else:
        out += ["Measures that need the inferred level are left out.", ""]
    for t in r["tables"]:
        out += [f"## {t.title}", f"*Source: {t.source}.* {t.definition}", "", table_markdown(t.data)]
    out += [CREDIT.format(year=dt.date.today().year), ""]
    return "\n".join(out)


def to_json(r: dict) -> dict:
    def records(d):
        d = d.reset_index() if d.index.name == "year" else d
        d = d.assign(**{c: d[c].dt.strftime("%Y-%m-%dT%H:%M:%SZ") for c in d if str(d[c].dtype).startswith("datetime")})
        return [{k: (None if pd.isna(v) else round(v, 5) if isinstance(v, float) else v) for k, v in row.items()} for row in d.to_dict("records")]
    p = r["plant"]
    return {"plant": p.name, "status": p.status, "status_note": p.status_note, "start": str(r["start"]), "end": str(r["end"]),
            "rated_mw": p.rated_mw, "storage_mwh": p.storage_mwh, "band": r["band"],
            "tables": {t.key: {"title": t.title, "source": t.source, "definition": t.definition, "rows": records(t.data)} for t in r["tables"]}}


def write(r: dict, folder: Path) -> list[Path]:
    import json
    folder.mkdir(parents=True, exist_ok=True)
    made = [folder / "report.md", folder / "report.json"]
    made[0].write_text(to_markdown(r), encoding="utf-8", newline="\n")
    made[1].write_text(json.dumps(to_json(r), indent=1, default=lambda o: o.item()), encoding="utf-8", newline="\n")
    for t in r["tables"]:
        f = folder / f"{t.key}.csv"
        t.data.to_csv(f, index=t.data.index.name == "year", float_format="%.5g", lineterminator="\n")
        made.append(f)
    return made
