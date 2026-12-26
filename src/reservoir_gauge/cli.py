"""reservoir-gauge: command line."""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

from . import __version__
from .elexon import default_cache, fetch, read_meter
from .errors import GaugeError
from .plants import PLANTS, get_plant
from .report import CREDIT, build, infer_level, to_markdown, write


def _date(s):
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{s}' is not a date like 2024-01-31") from None


def parser():
    p = argparse.ArgumentParser(prog="reservoir-gauge", description="Stored energy and asset measures for British pumped-storage plants, from public Elexon data.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plants", help="list plants and whether the stored-energy method works at each")
    for name, text in (("fetch", "download meter and declared-power data"), ("level", "rebuild stored energy over time"), ("report", "print or export an asset report")):
        c = sub.add_parser(name, help=text)
        c.add_argument("plant")
        c.add_argument("--start", type=_date, required=True, help="first day, UTC")
        c.add_argument("--end", type=_date, required=True, help="day after the last day, UTC")
        c.add_argument("--cache", type=Path, default=None, help=f"data folder (default {Path('~') / '.cache' / 'reservoir-gauge'}, or RESERVOIR_GAUGE_CACHE)")
        if name != "fetch":
            c.add_argument("--offline", action="store_true", help="use cached data only")
        if name == "level":
            c.add_argument("--out", type=Path, help="write CSV here instead of a summary")
            c.add_argument("--every", choices=("halfhour", "day"), default="halfhour")
            c.add_argument("--unvalidated", action="store_true", help="show the raw balance where the method is not validated. No error band")
            c.add_argument("--storage-mwh", type=float, default=None)
        if name == "report":
            c.add_argument("--out", type=Path, help="folder for report.md, report.json and one CSV per table")
    return p


def _say(s):
    print(s, file=sys.stderr, flush=True)


def _level(a, plant):
    # Refuse before downloading anything.
    if not plant.level_allowed and not a.unvalidated:
        infer_level(plant, None)
    if not a.offline:
        fetch(plant, a.start, a.end, ("meter",), a.cache, _say)
    lv = infer_level(plant, read_meter(plant, a.start, a.end, a.cache), a.storage_mwh, a.unvalidated)
    if not lv.settled.any():
        raise GaugeError("The store never settled in this window: it is too short to forget the assumed half-full start. Use a longer window, a few months at least.")
    if not plant.level_allowed:
        _say(f"UNVALIDATED at {plant.name}. {plant.status_note} No error band can be given.")
    if a.every == "day":
        lv = lv[lv.index.hour * 60 + lv.index.minute == 0]
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        lv.to_csv(a.out, float_format="%.4f", lineterminator="\n")
        print(f"Wrote {len(lv):,} rows to {a.out}")
    else:
        s = lv[lv.settled]
        last = s.iloc[-1]
        band = f" ({last.low_mwh:,.0f} to {last.high_mwh:,.0f})" if "low_mwh" in s else ""
        print(f"{plant.name}, {a.start} to {a.end} [{last.status}]")
        print(f"  Last settled reading {s.index[-1]:%Y-%m-%d %H:%M} UTC: {last.level_mwh:,.0f} MWh{band}, {last.share_full:.0%} full")
        print(f"  Median {s.level_mwh.median():,.0f} MWh, lowest {s.level_mwh.min():,.0f}, highest {s.level_mwh.max():,.0f}")
        print(f"  {len(lv) - len(s):,} of {len(lv):,} rows near the ends are not settled and were left out")
    print(CREDIT.format(year=dt.date.today().year))


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = parser().parse_args(argv)
    try:
        if a.cmd == "plants":
            for p in PLANTS.values():
                print(f"{p.key:11s} {p.rated_mw:5,.0f} MW  stored-energy method: {p.status}\n{'':13s}{p.status_note}")
            return 0
        plant = get_plant(a.plant)
        if a.start >= a.end:
            raise GaugeError(f"The start date ({a.start}) must be before the end date ({a.end}).")
        if a.end > dt.datetime.now(dt.timezone.utc).date():
            raise GaugeError(f"The end date ({a.end}) is in the future.")
        if a.cmd == "fetch":
            fetch(plant, a.start, a.end, cache=a.cache, say=_say)
            print(f"{plant.name}: data ready in {a.cache or default_cache()}")
        elif a.cmd == "level":
            _level(a, plant)
        else:
            if not a.offline:
                fetch(plant, a.start, a.end, cache=a.cache, say=_say)
            r = build(plant, a.start, a.end, a.cache)
            if a.out:
                print("Wrote " + ", ".join(f.name for f in write(r, a.out)) + f" to {a.out}")
            else:
                print(to_markdown(r))
        return 0
    except GaugeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
