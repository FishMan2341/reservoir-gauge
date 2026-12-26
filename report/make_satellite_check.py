"""Builds src/reservoir_gauge/data/satellite_check.csv from the frozen test's own output files. Reads only committed files."""
import numpy as np
import pandas as pd

old, new = (pd.read_csv(f"out/{f}_images.csv", parse_dates=["time_utc"]) for f in ("dry", "confirm"))
d = pd.concat([old.assign(period="calibration"), new.assign(period="unseen")], ignore_index=True)
# Eight images fall inside the 2023 standstill (16 May to 11 September) and show one motionless lake: one state.
still = d.time_utc.between("2023-05-16", "2023-09-11")
state = np.where(still, "still", d.index.astype(str))
d["lake_state"] = pd.factorize(state)[0] + 1
d["note"] = ""
d.loc[d.time_utc.dt.strftime("%Y-%m-%d") == "2024-10-05", "note"] = "Image misread: shaded slope beside the lake counted as water. Kept."
d.loc[still, "note"] = "Station standing still, 16 May to 11 September 2023"
d = d.rename(columns={"id": "scene_id", "sectors": "sectors_visible", "clip75_twoway": "inferred_mwh"})
d = d[["scene_id", "time_utc", "area_ha", "sectors_visible", "inferred_mwh", "period", "lake_state", "note"]]
d.to_csv("src/reservoir_gauge/data/satellite_check.csv", index=False, date_format="%Y-%m-%dT%H:%M:%SZ", lineterminator="\n")
print(d.period.value_counts().to_dict(), "unseen lake states", d[d.period == "unseen"].lake_state.nunique())
