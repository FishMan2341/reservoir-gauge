"""Every satellite scene, used or not, and a set of web images. Needs the raw image windows (data/ and holdout/, not in git).

  python report/build_satellite.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path[:0] = ["code", "src"]
from partial import estimate, table  # noqa: E402  (frozen code)
from water import component, refl  # noqa: E402
from reservoir_gauge.band import dinorwig_band, satellite_check  # noqa: E402

OUT = Path("site-data")
MASKS = dict(np.load("data/dino_masks.npz"))
CREDIT = "Contains modified Copernicus Sentinel data {year}"

# ---- every scene -----------------------------------------------------------------------------------------------
used = satellite_check().set_index("scene_id")
low = {}                                                    # areas read after the test for clear scenes the lake rule dropped
for line in Path("posthoc/others_output.txt").read_text(encoding="utf-8").splitlines():
    if k := re.match(r"(S2\w+_L2A) whole-lake area ha ([\d.]+)", line):
        low[k[1]] = float(k[2])
bands, parts = {}, []
for period, folder in (("calibration", "data"), ("unseen", "holdout")):
    bands[period] = np.load(f"{folder}/dino_bands.npz")
    parts.append(table(bands[period], MASKS).assign(period=period))
t = pd.concat(parts, ignore_index=True)
area, _, sectors, _ = estimate(t, MASKS["core"].sum(), cal=(t.period == "calibration").to_numpy())
lake_ok = np.asarray((t.core < .05) & (t.sd < .02) & (t.n98 < .04) & (t.s98 < .04))
measured = {i: (a, s, ok) for i, a, s, ok in zip(t.id, area, sectors, lake_ok)}
rows, seen = [], set(used.time_utc.dt.date)
for period, folder in (("calibration", "data"), ("unseen", "holdout")):
    for it in json.load(open(f"{folder}/dino_items.json")):
        k, when = it["id"], pd.to_datetime(it["id"].split("_")[2], format="%Y%m%dT%H%M%S")
        a, s, ok = measured.get(k, (np.nan, 0, False))
        if k in used.index:
            why = "used"
        elif k not in measured:
            why = "mostly cloud or no data over the lake"
        elif not ok:
            why = "lake surface not evenly dark: cloud, glint, shade or a very low lake"
        elif s < 12:
            why = "fewer than 12 of 16 shoreline sectors clear"
        elif when.date() in seen:
            why = "second image of the same day"
        else:
            why = "unexplained"
        rows.append(dict(scene_id=k, time_utc=when, period=period, used=k in used.index, reason=why,
                         area_ha=used.area_ha[k] if k in used.index else a, sectors_visible=s or None, area_ha_after_test=low.get(k)))
s = pd.DataFrame(rows).sort_values(["time_utc", "scene_id"], ignore_index=True)
s = s.join(used[["inferred_mwh", "lake_state", "note"]], on="scene_id")
curve = dinorwig_band()["curve_mwh_from_ha"]
s["level_from_area_mwh"] = np.polyval(curve, s.area_ha.where(s.used)).round(0)
assert not (s.reason == "unexplained").any() and s.used.sum() == 64, s.reason.value_counts()
s["lake_state"] = s.lake_state.astype("Int64")
s["sectors_visible"] = s.sectors_visible.astype("Int64")
s.to_csv(OUT / "satellite_observations.csv", index=False, date_format="%Y-%m-%dT%H:%M:%SZ", float_format="%.4g", lineterminator="\n")
print(s.groupby(["period", "reason"]).size())

# ---- web images: same crop, same colours, no hand retouching ----------------------------------------------------
PICK = ["2025-07-12", "2026-03-21", "2026-07-10", "2024-08-31", "2026-07-09", "2026-08-08", "2026-07-12", "2021-08-30", "2026-08-11", "2026-08-24", "2025-03-09"]
Y0, X0, N, UP = 28, 28, 110, 8                              # 110 pixels of 10 m, enlarged eight times
(OUT / "images").mkdir(exist_ok=True)
cut = lambda a: a[Y0:Y0 + N, X0:X0 + N]
made = []
for day in PICK:
    r = used[used.time_utc.dt.strftime("%Y-%m-%d") == day].iloc[0]
    img = refl(bands[r.period][r.name])
    rgb = np.clip(img[[2, 1, 0]] / .22, 0, 1) ** .6
    pic = Image.fromarray(np.stack([(cut(c) * 255).astype("uint8") for c in rgb], 2)).resize((N * UP, N * UP), Image.LANCZOS)
    pic.save(OUT / "images" / f"lake-{day}.jpg", quality=82, optimize=True, progressive=True)
    # water as the test defines it: near-infrared under the lake core's median + 0.08, joined to the core
    limit = np.median(img[3][MASKS["core"]]) + .08
    wet = component((img[3] < limit) & (MASKS["zone"] | MASKS["core"] | MASKS["ever"]), tuple(np.argwhere(MASKS["core"])[len(np.argwhere(MASKS["core"])) // 2]))
    soft = Image.fromarray((cut(wet) * 255).astype("uint8")).resize((N * UP, N * UP), Image.BICUBIC).point(lambda v: 110 if v > 127 else 0)
    over = Image.new("RGBA", soft.size, (64, 170, 255, 0))
    over.putalpha(soft)
    over.quantize(8).save(OUT / "images" / f"water-{day}.png", optimize=True)
    made.append(dict(file=f"images/lake-{day}.jpg", water_overlay=f"images/water-{day}.png", scene_id=r.name, time_utc=f"{r.time_utc:%Y-%m-%dT%H:%M:%SZ}",
                     area_ha=round(float(r.area_ha), 1), inferred_gwh=round(r.inferred_mwh / 1e3, 2), share_full=round(r.inferred_mwh / 9100, 2),
                     period=r.period, credit=CREDIT.format(year=day[:4])))
made.sort(key=lambda m: -m["inferred_gwh"])
info = dict(width=N * UP, height=N * UP, metres_across=N * 10, north="up", bands="red, green, blue (B04, B03, B02), one fixed stretch for all",
            processing="Cropped, enlarged eight times by interpolation, brightened. Pixels on the ground are 10 m.",
            selection="Picked by eye for clear skies and an even spread of levels. This is an illustration, not the test: the test used all 41 images.", images=made)
(OUT / "images" / "manifest.json").write_text(json.dumps(info, indent=1), encoding="utf-8", newline="\n")
