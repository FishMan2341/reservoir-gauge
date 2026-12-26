"""After the test: does the inferred level agree with what the operator itself said about the lake?

Every Dinorwig outage notice from February 2019 to November 2026 whose stated cause mentions the lake, reservoir, stored
energy or storage capacity is used, withdrawn ones included. Nothing is left out by hand. Notices on one day are one event.
A bar on generating should mean a nearly empty upper lake, a bar on pumping a nearly full one.

  python report/operator_notices.py CACHE_FOLDER
"""
import datetime as dt
import sys

import numpy as np
import pandas as pd

from reservoir_gauge.elexon import _read, read_meter
from reservoir_gauge.plants import PLANTS
from reservoir_gauge.report import infer_level

P, START, END = PLANTS["dinorwig"], dt.date(2019, 2, 1), dt.date(2026, 12, 1)
level = infer_level(P, read_meter(P, START, END, sys.argv[1]))
n = _read(P, "notices", START, END, sys.argv[1]).drop_duplicates("notice_id", keep="last")
n = n[n.cause.fillna("").str.contains(r"\blake|reservoir|stored energy|storage capacity", case=False, regex=True)].copy()
for c in ("from_utc", "to_utc"):
    n[c] = pd.to_datetime(n[c]).dt.tz_localize(None)
n["day"] = n.from_utc.dt.date
rows = []
for day, g in n.groupby("day"):
    # Notices that keep the unit at full power say the level MAY be affected, not which way, so they predict nothing.
    says = "no direction stated" if (g.available_mw > 0).all() else "low" if g.event.str.startswith("Production").all() else "high"
    a, b = g.from_utc.min().floor("30min"), g.to_utc.max().ceil("30min")
    w = level[a:b]
    rows.append(dict(day=day, from_utc=a, to_utc=b, units=" ".join(sorted(u[2:] for u in set(g.unit))), operator_said=" / ".join(sorted(set(g.cause))),
                     withdrawn=bool((g.status == "Dismissed").all()), implies=says, inferred_mwh_at_start=round(w.level_mwh.iloc[0]), share_full=round(w.share_full.iloc[0], 3),
                     share_of_all_time_lower=round(float((level.level_mwh < w.level_mwh.iloc[0]).mean()), 3)))
d = pd.DataFrame(rows)
t = d[d.implies != "no direction stated"]
sign, at = np.where(t.implies == "high", 1, -1), level.index.get_indexer(t.from_utc)
rank = level.level_mwh.rank(pct=True).to_numpy()
score = lambda k: float((sign * (rank[(at + 48 * k) % len(rank)] - .5)).mean())
null = np.array([score(k) for k in range(4, len(rank) // 48 - 3)])
print(d.to_string())
print(f"{len(t)} events with a direction. Score {score(0):.3f} (0.5 is perfect, 0 is chance). Whole-day shifts: 95th percentile {np.percentile(null, 95):.3f}, "
      f"highest {null.max():.3f}, p {(1 + (null >= score(0)).sum()) / (1 + len(null)):.5f}")
d.to_csv("site-data/operator_storage_notices.csv", index=False, date_format="%Y-%m-%dT%H:%M:%SZ", lineterminator="\n")
