"""Download public data from Elexon's Insights Solution. No key or account is needed.

Everything is cached as one small file per plant, dataset and month, so an interrupted download resumes.
  meter   B1610: half-hourly metered energy per unit, MWh, + generating, - pumping. Time is the half hour's end, UTC.
  limits  MELS: maximum output each unit declares it can deliver, MW, with every resubmission.
  notices REMIT: the operator's own notices that a unit is unavailable, latest revision, with the stated cause.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from .errors import GaugeError
from .plants import Plant

API = "https://data.elexon.co.uk/bmrs/api/v1"
AGENT = {"User-Agent": "reservoir-gauge", "Accept": "application/json"}
PAUSE = 0.25                                  # seconds between requests: sequential and unhurried
METER = ["unit", "time_end_utc", "mwh", "run"]
LIMITS = ["unit", "from_utc", "to_utc", "mw_from", "mw_to", "notified_utc", "sequence"]
NOTICES = ["unit", "event", "status", "planned", "available_mw", "from_utc", "to_utc", "published_utc", "cause", "notice_id"]


def default_cache() -> Path:
    return Path(os.environ.get("RESERVOIR_GAUGE_CACHE", Path.home() / ".cache" / "reservoir-gauge"))


def get_json(path: str, params, tries: int = 5):
    url = f"{API}/{path}?{urllib.parse.urlencode(params, doseq=True)}"
    wait, last = 3, None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                raise GaugeError(f"Elexon refused the request (HTTP {e.code}): {url}") from e
            last = e
            retry = (e.headers or {}).get("Retry-After", "")
            wait = max(wait, int(retry)) if retry.isdigit() else wait
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e:
            last = e
        time.sleep(wait)
        wait *= 2
    raise GaugeError(f"Elexon could not be reached after {tries} tries ({last}). Finished months are kept: run again to resume.")


def months(start: dt.date, end: dt.date):
    """Whole calendar months touching [start, end)."""
    a = start.replace(day=1)
    while a < end:
        b = (a + dt.timedelta(days=32)).replace(day=1)
        yield a, b
        a = b


def _meter_rows(plant, a, b):
    got = {}
    for r in get_json("datasets/B1610/stream", {"bmUnit": plant.units, "settlementDateFrom": a - dt.timedelta(days=1), "settlementDateTo": b}):
        got[r["bmUnit"], r["halfHourEndTime"]] = (r["quantity"], r["settlementRunType"])
    lo, hi = f"{a}T00:00:00", f"{b}T00:00:00"
    return [[u, t, *v] for (u, t), v in sorted(got.items()) if lo < t <= hi]


def _limit_rows(plant, a, b):
    got, d = set(), a
    while d < b:
        e = min(d + dt.timedelta(days=10), b)
        for r in get_json("datasets/MELS/stream", {"bmUnit": plant.units, "from": f"{d}T00:00Z", "to": f"{e}T00:00Z"}):
            got.add((r["bmUnit"], r["timeFrom"], r["timeTo"], r["levelFrom"], r["levelTo"], r["notificationTime"], r.get("notificationSequence") or 0))
        d = e
        time.sleep(PAUSE)
    return sorted(got)


def notice_row(r):
    cause = " ".join(str(r.get("cause") or "").split())
    return [r["assetId"], r.get("eventType"), r.get("eventStatus"), r.get("unavailabilityType"), r.get("availableCapacity"),
            r.get("eventStartTime"), r.get("eventEndTime"), r["publishTime"], cause, r["mrid"]]


def _notice_rows(plant, a, b):
    ids, d = set(), a
    while d < b:
        e = min(d + dt.timedelta(days=7), b)
        ids |= {r["id"] for r in get_json("remit/list/by-event/stream", {"from": f"{d}T00:00Z", "to": f"{e}T00:00Z", "fuelType": "Hydro Pumped Storage", "latestRevisionOnly": "true"})}
        d = e
        time.sleep(PAUSE)
    ids, rows = sorted(ids), []
    for i in range(0, len(ids), 50):
        rows += [notice_row(r) for r in get_json("remit", {"messageId": ids[i:i + 50]})["data"] if r.get("assetId") in plant.units]
        time.sleep(PAUSE)
    return sorted(rows, key=lambda r: (str(r[5]), r[0], r[-1]))


KINDS = {"meter": (METER, _meter_rows), "limits": (LIMITS, _limit_rows), "notices": (NOTICES, _notice_rows)}


def fetch(plant: Plant, start: dt.date, end: dt.date, kinds=("meter", "limits", "notices"), cache: Path | None = None, say=lambda s: None):
    """Download what is missing. The current month is always fetched again."""
    if start >= end:
        raise GaugeError(f"The start date ({start}) must be before the end date ({end}).")
    cache, today = Path(cache or default_cache()), dt.datetime.now(dt.timezone.utc).date()
    for kind in kinds:
        head, rows_of = KINDS[kind]
        folder = cache / plant.key / kind
        folder.mkdir(parents=True, exist_ok=True)
        for a, b in months(start, min(end, today)):
            f = folder / f"{a:%Y-%m}.csv.gz"
            if f.exists() and b <= today:
                continue
            rows = rows_of(plant, a, b)
            part = f.with_suffix(".part")
            with gzip.open(part, "wt", newline="", encoding="utf-8") as h:
                w = csv.writer(h)
                w.writerow(head)
                w.writerows(rows)
            part.replace(f)
            say(f"{plant.name} {kind} {a:%Y-%m}: {len(rows):,} rows")
            time.sleep(PAUSE)


def _read(plant, kind, start, end, cache):
    folder = Path(cache or default_cache()) / plant.key / kind
    want = [folder / f"{a:%Y-%m}.csv.gz" for a, _ in months(start, end)]
    missing = [f.name[:7] for f in want if not f.exists()]
    if missing:
        raise GaugeError(f"No {kind} data in the cache for {plant.name}, {missing[0]}" + (f" and {len(missing) - 1} other months" if len(missing) > 1 else "")
                         + f". Run: reservoir-gauge fetch {plant.key} --start {start} --end {end}")
    return pd.concat([pd.read_csv(f) for f in want], ignore_index=True)


def read_meter(plant, start, end, cache=None) -> pd.DataFrame:
    """Half-hourly MWh, one column per unit, no missing rows removed or filled: gaps stay NaN."""
    d = _read(plant, "meter", start, end, cache)
    if d.empty:
        raise GaugeError(f"Elexon returned no meter readings for {plant.name} between {start} and {end}.")
    g = d.assign(t=pd.to_datetime(d.time_end_utc)).pivot_table(index="t", columns="unit", values="mwh", aggfunc="last")
    idx = pd.date_range(pd.Timestamp(start) + pd.Timedelta("30min"), pd.Timestamp(end), freq="30min", name="time_end_utc")
    return g.reindex(index=idx, columns=list(plant.units))


def read_limits(plant, index, cache=None) -> pd.DataFrame:
    """Declared maximum output in force at each time in `index`, MW per unit. Later submissions replace earlier ones."""
    d = _read(plant, "limits", index[0].date(), index[-1].ceil("D").date(), cache)
    for c in ("from_utc", "to_utc", "notified_utc"):
        d[c] = pd.to_datetime(d[c]).dt.tz_localize(None)
    return limits_in_force(d, index, plant.units)


def read_notices(plant, start, end, cache=None) -> pd.DataFrame:
    """The operator's outage notices touching the window, one row each, withdrawn ones left out."""
    d = _read(plant, "notices", start, end, cache)
    d = d[d.status != "Dismissed"].drop_duplicates("notice_id", keep="last")
    for c in ("from_utc", "to_utc", "published_utc"):
        d[c] = pd.to_datetime(d[c], errors="coerce", format="ISO8601", utc=True).dt.tz_localize(None)
    return d.sort_values("from_utc", ignore_index=True)


def limits_in_force(d, index, units):
    out = {}
    for u in units:
        x = d[d.unit == u].sort_values(["notified_utc", "sequence"], kind="stable")
        v = pd.Series(float("nan"), index=index).to_numpy(copy=True)
        for i, j, mw in zip(index.searchsorted(x.from_utc.values), index.searchsorted(x.to_utc.values), x.mw_from.values):
            v[i:j] = mw
        out[u] = v
    return pd.DataFrame(out, index=index).ffill()
