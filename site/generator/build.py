"""Build site/index.html, site/data.json and site/images from site-data. Needs Pillow.

    python site/generator/build.py

Every number on the page comes from site-data through this script. Edit index.template.html, not index.html.
share.html is the source of share.png (1200 x 627, screenshot it from a local server, see the note in that file).

AVAILABILITY_EXHIBIT holds back the comparison with the regulator's availability evidence. Set it to True once that
comparison is verified: Exhibit 4 then appears in the asset report, built from crosscheck_arup_2024.csv.
"""
import csv
import datetime as dt
import html
import json
import math
import re
import statistics
from pathlib import Path

from PIL import Image

AVAILABILITY_EXHIBIT = False

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
DATA = SITE.parent / "site-data"
YEARS = [str(y) for y in range(2019, 2027)]
WORDS = {7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}
RAYS = 120  # directions from the middle of the lake in which the shore is measured
SHARE = ("2026-08-24", "2026-07-09", "2025-07-12")  # the images on share.png
STRIP = ("2026-07-09", "2026-07-10", "2026-07-12")  # the images inside the half-hourly file


def rows(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def by_year(name):
    return {r["year"]: {k: float(v) for k, v in r.items() if v not in ("", "True", "False") and k != "plant"} for r in rows(name)}


def when(text):
    return dt.datetime.fromisoformat(text.replace("Z", "+00:00")).replace(tzinfo=dt.timezone.utc)


def day(d, year=True):
    return f"{d.day} {d:%B}" + (f" {d.year}" if year else "")


def n(x, places=0):
    return f"{x:,.{places}f}".replace("-", "\u2212")


def pct(x, places=0):
    return n(100 * x, places) + "%"


def table(caption, head, body, cls=""):
    """An accessible table: the first cell of each row is its header."""
    out = [f'<div class="scroll" tabindex="0" role="region" aria-label="{html.escape(caption)}"><table class="{cls}"><caption><span>{caption}</span></caption><thead><tr>']
    out += [f'<th scope="col">{h}</th>' for h in head] + ["</tr></thead><tbody>"]
    for r in body:
        if isinstance(r, str):  # a heading over the rows that follow
            out.append(f'<tr class="group"><th scope="colgroup" colspan="{len(head)}">{r}</th></tr>')
            continue
        out.append(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
    return "".join(out) + "</tbody></table></div>"


def shores(images):
    """How far the shore lies from one fixed point, in RAYS directions, as a straight line in the water's area.

    Fitted over the images' own water outlines. The page uses it to draw the shore for the area that the meter implies.
    """
    masks = []
    for im in images:
        m = Image.open(DATA / im["water_overlay"]).convert("RGBA").getchannel("A")
        masks.append((im["area_ha"], m))
    small = min(masks, key=lambda t: t[0])[1]
    px = small.load()
    pts = [(x, y) for y in range(0, 880, 4) for x in range(0, 880, 4) if px[x, y]]
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    reach = []
    for area, m in masks:
        px, rr = m.load(), []
        for k in range(RAYS):
            a, r = 2 * math.pi * k / RAYS, 0
            while 0 <= cx + (r + 1) * math.cos(a) < 880 and 0 <= cy + (r + 1) * math.sin(a) < 880 and px[int(cx + r * math.cos(a)), int(cy + r * math.sin(a))]:
                r += 1
            rr.append(r)
        reach.append((area, rr))
    fits = [statistics.linear_regression([a for a, _ in reach], [rr[k] for _, rr in reach]) for k in range(RAYS)]
    # A light smoothing round the lake removes the 10 m pixel steps.
    def smooth(v):
        return [(v[k - 1] + 2 * v[k] + v[(k + 1) % RAYS]) / 4 for k in range(RAYS)]
    return {"cx": round(cx, 1), "cy": round(cy, 1), "slope": [round(v, 2) for v in smooth([f.slope for f in fits])],
            "base": [round(v, 1) for v in smooth([f.intercept for f in fits])]}, reach


def outline(cx, cy, reach):
    pts = [(cx + r * math.cos(2 * math.pi * k / RAYS), cy + r * math.sin(2 * math.pi * k / RAYS)) for k, r in enumerate(reach)]
    return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"


def main():
    summary = json.loads((DATA / "test_summary.json").read_text(encoding="utf-8"))
    manifest = json.loads((DATA / "images" / "manifest.json").read_text(encoding="utf-8"))
    images = manifest["images"]
    op, dec = by_year("dinorwig/operation.csv"), by_year("dinorwig/declared.csv")
    backed, avail = by_year("dinorwig/backed_hours.csv"), by_year("dinorwig/unit_availability.csv")
    outages, still = rows("dinorwig/unit_outages.csv"), rows("dinorwig/standstills.csv")
    bench, half, daily = rows("benchmark.csv"), rows("level_halfhourly_2026-07.csv"), rows("level_daily.csv")
    seen = [r for r in rows("satellite_observations.csv") if r["used"] == "True" and r["period"] == "unseen"]
    test, methods = summary["test"], {m["key"]: m for m in summary["methods"]}
    others = {o["plant"]: o for o in summary["other_lakes"]}
    band = summary["band"]
    full = 9100
    assert len(seen) == test["images"] and len({r["lake_state"] for r in seen}) == test["distinct_lake_states"]

    v = {"full_gwh": n(full / 1000, 1), "full_mwh": n(full)}
    # --- images: the source pixels are 10 m, so 640 px across loses nothing
    (SITE / "images").mkdir(exist_ok=True)
    for im in images:
        d = im["time_utc"][:10]
        src = Image.open(DATA / im["file"]).convert("RGB")
        if d in STRIP:
            src.resize((640, 640), Image.LANCZOS).save(SITE / "images" / f"{d}.webp", quality=80, method=6)
        src.resize((240, 240), Image.LANCZOS).save(SITE / "images" / f"{d}-s.webp", quality=78, method=6)
    # The image the method misread, in infrared, from the figure made after the test (left: as seen, right: as counted)
    errors = Image.open(SITE.parent / "posthoc" / "largest_errors.png").convert("RGB")
    for name, y in (("a", 0), ("b", 300)):
        errors.crop((78, y + 78, 238, y + 238)).resize((340, 340), Image.NEAREST).save(SITE / "images" / f"misread-{name}.webp", quality=85, method=6)
    fit, reach = shores(images)

    # --- the test in words
    r2 = lambda x: f"{x:.2f}"
    v.update(images=test["images"], states=test["distinct_lake_states"],
             years_test=test["years"], r=r2(test["r"]), r_lo=r2(test["r_interval_95"][0]), r_hi=r2(test["r_interval_95"][1]),
             r_state_lo=r2(test["r_interval_95_one_image_per_lake_state"][0]), bar=r2(test["bar"]["r"]), bar_lo=r2(test["bar"]["lower_end"]),
             r_plain=r2(methods["clip75_twoway"]["r"]), band=n(band["half_width_mwh"] / 1000, 1), band_mwh=n(band["half_width_mwh"]),
             inside=band["images_inside"], miss=n(band["largest_miss_mwh"] / 1000, 1),
             ff_images=others["Ffestiniog"]["images"], ff_r=r2(others["Ffestiniog"]["r"]), ff_net=r2(others["Ffestiniog"]["r_net_pumping"]),
             cr_images=others["Cruachan"]["images"], cr_r=r2(others["Cruachan"]["r"]))
    v["winter_images"] = {0: "None", 1: "One", 2: "Two"}[sum(when(r["time_utc"]).month in (11, 12, 1, 2) for r in seen)]
    small, big = min(float(r["area_ha"]) for r in seen), max(float(r["area_ha"]) for r in seen)
    v.update(small=n(small), big=n(big))
    misread = next(r for r in seen if r["note"].startswith("Image misread"))
    v.update(misread_day=day(when(misread["time_utc"])), misread_photo=n(float(misread["level_from_area_mwh"]) / 1000, 1),
             misread_meter=n(float(misread["inferred_mwh"]) / 1000, 1))
    shut = [r for r in seen if r["note"].startswith("Station standing")]
    assert len(shut) == test["images"] - test["distinct_lake_states"] + 1
    v["repeats"] = WORDS[len(shut)]
    v["photo_count"], v["photo_count_low"] = WORDS[len(images)], WORDS[len(images)].lower()
    v.update(shut_meter=n(float(shut[0]["inferred_mwh"]) / 1000, 1), shut_lo=n(min(float(r["level_from_area_mwh"]) for r in shut) / 1000, 1),
             shut_hi=n(max(float(r["level_from_area_mwh"]) for r in shut) / 1000, 1))

    kind = lambda r: "Shutdown" if r in shut else "Misread photo" if r is misread else ""
    v["test_table"] = table("Every test image. GWh by photo turns the lake's area into energy with the curve set on 2019 and 2020.",
                            ["Date", "Lake, hectares", "GWh by meter", "GWh by photo", "Note"],
                            [[day(when(r["time_utc"])), n(float(r["area_ha"]), 1), n(float(r["inferred_mwh"]) / 1000, 1), n(float(r["level_from_area_mwh"]) / 1000, 1), kind(r)] for r in seen], "text")

    # --- methods, a table that carries its own chart: r from 0 to 1
    names = {"clip75_twoway": "Plain energy balance, run both ways", "gauge_hindsight": "The filter this test was written for",
             "clip75": "Plain energy balance, run one way", "detrend30d": "Net pumping, less its 30-day average", "net48": "Net pumping over 48 hours"}
    notes = {"clip75_twoway": "What the tool uses", "gauge_hindsight": "Tested version"}
    body = []
    for k, name in names.items():
        m = methods[k]
        lo, hi = m["r_interval_95"]
        note = f'<small>{notes[k]}</small>' if k in notes else ""
        body.append(f'<tr><th scope="row">{name}{note}</th><td class="num"><b>{r2(m["r"])}</b></td><td class="plot" aria-hidden="true"><i class="ci" style="left:{100 * lo:.1f}%;width:{100 * (hi - lo):.1f}%"></i>'
                    f'<i class="dot{" own" if k == "clip75_twoway" else ""}" style="left:{100 * m["r"]:.1f}%"></i></td>'
                    f'<td class="num">{r2(lo)} to {r2(hi)}</td><td class="num">{n(m["error_ha"], 1)}</td></tr>')
    v["methods_rows"] = "".join(body)
    v["err_constant"] = n(methods["constant"]["error_ha"], 1)

    # --- the ledger for one day
    i0 = next(i for i, r in enumerate(half) if r["time_end_utc"] == "2026-07-09T00:00:00Z")
    book, run = half[i0 + 1:i0 + 49], []
    opening = float(half[i0]["level_mwh"])
    for r in book:
        p, g, end = float(r["pumping_mwh"]), float(r["output_mwh"]), when(r["time_end_utc"])
        kind = "in" if p > 0 else "out" if g > 0 else ""
        if not kind:
            continue
        if run and run[-1]["kind"] == kind and (end - run[-1]["end"]).total_seconds() <= 7200:
            run[-1].update(end=end, mwh=run[-1]["mwh"] + p + g, level=float(r["level_mwh"]))
        else:
            run.append({"kind": kind, "start": end - dt.timedelta(minutes=30), "end": end, "mwh": p + g, "level": float(r["level_mwh"])})
    lines, level = [f'<tr><th scope="row">Start of day</th><td></td><td></td><td class="num">{n(opening)}</td></tr>'], opening
    for x in run:
        level += 0.75 * x["mwh"] if x["kind"] == "in" else -x["mwh"]
        assert abs(level - x["level"]) < 1, (level, x)
        span = f'<small>{x["start"]:%H:%M} to {x["end"]:%H:%M}</small>'
        if x["kind"] == "in":
            lines.append(f'<tr><th scope="row">Pumped {n(x["mwh"])}, of which 75% is kept{span}</th><td class="num in">+{n(.75 * x["mwh"])}</td><td></td><td class="num">{n(level)}</td></tr>')
        else:
            lines.append(f'<tr><th scope="row">Generated{span}</th><td></td><td class="num out">\u2212{n(x["mwh"])}</td><td class="num">{n(level)}</td></tr>')
    lines.append(f'<tr class="total"><th scope="row">End of day</th><td></td><td></td><td class="num">{n(level)}<small>{pct(level / full)} full</small></td></tr>')
    v["ledger_rows"] = "".join(lines)

    # --- photographs
    v["photos"] = "".join(
        f'<li><img src="images/{im["time_utc"][:10]}-s.webp" width="240" height="240" loading="lazy" decoding="async" alt="The lake from above on {day(when(im["time_utc"]))}, {n(im["area_ha"], 1)} hectares of water.">'
        f'<p><b>{pct(im["share_full"])}</b> <span>{when(im["time_utc"]).day} {when(im["time_utc"]):%b %Y}</span></p></li>' for im in images)
    v["contours"] = "".join(f'<path d="{outline(fit["cx"], fit["cy"], rr)}"/>' for _, rr in reach)
    v["photo_max"], v["photo_min"] = pct(images[0]["share_full"]), pct(images[-1]["share_full"])
    v["jumps"] = "".join(
        f'<button type="button" data-t="{im["time_utc"]}"><img src="images/{im["time_utc"][:10]}-s.webp" width="240" height="240" alt=""><span>{day(when(im["time_utc"]), False)}<b>{pct(im["share_full"])} full</b></span></button>'
        for im in sorted((im for im in images if im["time_utc"][:10] in STRIP), key=lambda im: im["time_utc"]))
    first = next(im for im in images if im["time_utc"].startswith(STRIP[0]))
    v["first_src"], v["first_pct"], v["first_gwh"] = f"images/{STRIP[0]}.webp", pct(first["share_full"]), n(first["inferred_gwh"], 1)

    # --- asset report
    eff = [op[y]["round_trip_efficiency"] for y in YEARS]
    v.update(eff_all=n(100 * report_eff(op), 0), eff_lo=pct(min(eff), 1), eff_hi=pct(max(eff), 1),
             dec19=pct(dec["2019"]["declared_share_of_rating"]), dec25=pct(dec["2025"]["declared_share_of_rating"]), dec26=pct(dec["2026"]["declared_share_of_rating"]),
             dec19_mw=n(dec["2019"]["declared_mw_mean"]), dec25_mw=n(dec["2025"]["declared_mw_mean"]))
    each = [dec[y]["declared_mw_mean"] / (6 - dec[y]["units_at_zero_mean"]) for y in YEARS]  # MW declared by a unit that was available
    v.update(each_lo=n(min(each)), each_hi=n(max(each)), rated=n(int(bench[0]["rated_mw"])))
    longest = max(outages, key=lambda r: float(r["days"]))
    planned = sum("(planned)" in r["operator_stated_cause"] for r in outages)
    v.update(n_out=len(outages), n_planned=planned, long_days=n(float(longest["days"])), long_unit=longest["unit"].replace("T_DINO-", "Unit "),
             long_from=f'{when(longest["start_utc"]):%B %Y}', long_to=f'{when(longest["end_utc"]):%B %Y}')
    v.update(still1=n(float(still[0]["days"])), still1_year=still[0]["start_utc"][:4], still2=n(float(still[1]["days"])), still2_year=still[1]["start_utc"][:4])
    lv = {r["date_utc"]: float(r["level_1600_mwh"]) for r in daily if r["settled"] == "True"}
    v.update(still1_full=pct(lv["2023-07-01"] / full), still2_full=pct(lv["2025-06-01"] / full))
    rated = [backed[y]["median_hours_if_full_rating"] for y in YEARS]
    v.update(h_lo=n(min(rated), 1), h_hi=n(max(rated), 1), h19=n(backed["2019"]["median_hours"], 1), h26=n(backed["2026"]["median_hours"], 1))
    head = ["Measure", *YEARS]
    line = lambda label, src, key, f: [label, *(f(src[y][key]) for y in YEARS)]
    v["year_table"] = table("Dinorwig by year. 2019 starts on 1 February and 2026 ends on 30 November.", head, [
        '<small class="kind measured">Measured</small>',
        line("Output, GWh", op, "output_gwh", n),
        line("Pumping, GWh", op, "pumping_gwh", n),
        line("Round-trip efficiency", op, "round_trip_efficiency", lambda x: pct(x, 1)),
        line("Declared power, average MW", dec, "declared_mw_mean", n),
        line("Declared power, share of rating", dec, "declared_share_of_rating", pct),
        line("Units at zero, average of six", dec, "units_at_zero_mean", lambda x: n(x, 1)),
        line("Full cycles, yearly rate", op, "full_cycles_per_year", n),
        line("Load factor", op, "load_factor", lambda x: pct(x, 1)),
        line("Generating starts per unit, yearly rate", op, "generating_starts_per_unit_per_year", n),
        f'<small class="kind inferred">Inferred</small> <span>from the level, ±{v["band"]} GWh</span>',
        line("Hours of stored energy at declared power, median", backed, "median_hours", lambda x: n(x, 1)),
        line("The same at full rating, median", backed, "median_hours_if_full_rating", lambda x: n(x, 1)),
    ], "wide")
    v["outage_table"] = table("Every spell of 14 days or more at zero, with the operator's own wording of the cause.", ["Unit", "From", "To", "Days", "Cause given"],
                              [[r["unit"].replace("T_DINO-", "Unit "), day(when(r["start_utc"])), "Still out on 30 November 2026" if r["end_utc"].startswith("2026-12-01") else day(when(r["end_utc"])),
                                n(float(r["days"])), html.escape(r["operator_stated_cause"])] for r in outages], "text")
    v["still_out"] = sum(r["end_utc"].startswith("2026-12-01") for r in outages)
    v["hours_table"] = table("Median hours of stored energy at 16:00 UTC, with the range when the level moves by the error band.", ["Year", "At declared power", "Range", "At full rating"],
                             [[y, n(backed[y]["median_hours"], 1), f'{n(backed[y]["median_hours_low"], 1)} to {n(backed[y]["median_hours_high"], 1)}', n(backed[y]["median_hours_if_full_rating"], 1)] for y in YEARS])

    # --- the other plants
    plants = {}
    for r in bench:
        plants.setdefault(r["plant"], {"mw": int(r["rated_mw"]), "share": {}, "lf": {}})
        plants[r["plant"]]["share"][r["year"]] = float(r["declared_share_of_rating"])
        plants[r["plant"]]["lf"][r["year"]] = float(r["load_factor"])
    v["plants_table"] = table("Declared power as a share of rating.", ["Plant", *YEARS], [[p, *(pct(d["share"][y]) for y in YEARS)] for p, d in plants.items()], "wide")
    v["load_table"] = table("Load factor: output as a share of running at full rating all year.", ["Plant", *YEARS], [[p, *(pct(d["lf"][y], 1) for y in YEARS)] for p, d in plants.items()], "wide")
    low = {p: min(d["share"], key=d["share"].get) for p, d in plants.items()}
    for p, k in (("Ffestiniog", "ff"), ("Cruachan", "cr"), ("Foyers", "fo")):
        v[f"{k}_low"], v[f"{k}_low_year"], v[f"{k}_mw"] = pct(plants[p]["share"][low[p]]), low[p], plants[p]["mw"]

    # --- the held-back exhibit
    units = rows("crosscheck_arup_2024.csv")
    v["availability_exhibit"], v["plants_no"] = "", 5 if AVAILABILITY_EXHIBIT else 4
    if AVAILABILITY_EXHIBIT:
        share = lambda some: statistics.mean(float(u["share_of_time_available"]) for u in some)
        sampled = [u for u in units if u["arup_hours_at_zero"]]
        v["availability_exhibit"] = fill((HERE / "availability.fragment.html").read_text(encoding="utf-8"), {
            "a_sampled": len(sampled), "a_units": len(units), "a_sampled_share": pct(share(sampled)), "a_all_share": pct(share(units)),
            "a_rows": "".join(f'<tr><th scope="row">{u["plant"]} {u["unit"][-1]}</th><td class="plot"><i class="fill" style="width:{100 * float(u["share_of_time_available"]):.1f}%"></i></td>'
                              f'<td class="num">{pct(float(u["share_of_time_available"]))}</td><td>{"In the sample" if u in sampled else ""}</td></tr>' for u in units)})

    # --- everything the charts need
    base = when("2019-01-01T00:00:00Z").date()
    data = {
        "full": full, "band": band["half_width_mwh"], "curve": band["curve_mwh_from_ha"], "shore": fit,
        "half": {"start": when(half[0]["time_end_utc"]).timestamp(), "level": [round(float(r["level_mwh"])) for r in half],
                 "net": [round(float(r["pumping_mwh"]) - float(r["output_mwh"])) for r in half]},
        "photos": sorted([{"t": im["time_utc"], "gwh": im["inferred_gwh"], "ha": im["area_ha"]} for im in images], key=lambda p: p["t"]),
        "daily": {"start": (dt.date.fromisoformat(daily[0]["date_utc"]) - base).days,
                  "v": [[round(float(r[c]) / 10) for c in ("level_min_mwh", "level_mean_mwh", "level_max_mwh")] if r["settled"] == "True" else None for r in daily]},
        "test": [[r["time_utc"], float(r["area_ha"]), round(float(r["inferred_mwh"])), round(float(r["level_from_area_mwh"])), 1 if r in shut else 2 if r is misread else 0] for r in seen],
        "years": YEARS,
        "eff": [round(x, 4) for x in eff], "dec": [round(dec[y]["declared_share_of_rating"], 4) for y in YEARS],
        "hours": [[round(backed[y][k], 4) for k in ("median_hours", "median_hours_low", "median_hours_high", "median_hours_if_full_rating")] for y in YEARS],
        "outages": [[int(r["unit"][-1]), r["start_utc"][:16], r["end_utc"][:16], round(float(r["days"])), r["operator_stated_cause"], int("unplanned" in r["operator_stated_cause"])] for r in outages],
        "avail": [[round(avail[y][f"share_available_DINO-{u}"], 3) for y in YEARS] for u in range(1, 7)],
        "still": [[r["start_utc"][:10], r["end_utc"][:10]] for r in still],
        "plants": [{"name": p, "mw": d["mw"], "share": [round(d["share"][y], 4) for y in YEARS]} for p, d in plants.items()],
    }
    (SITE / "data.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8", newline="\n")

    # --- the share image
    picked = [i for i in images if i["time_utc"][:10] in SHARE]
    assert len(picked) == len(SHARE)
    v["share_story"] = ", ".join(f'{pct(i["share_full"])} full on {day(when(i["time_utc"]))}' for i in picked)
    for i in picked:
        Image.open(DATA / i["file"]).convert("RGB").crop((130, 100, 810, 780)).resize((560, 560), Image.LANCZOS).save(HERE / f'share-{i["time_utc"][:10]}.webp', quality=80, method=6)
    v["share_panels"] = "".join(
        f'<figure><div><img src="share-{im["time_utc"][:10]}.webp" alt="">{board(im["inferred_gwh"])}</div><figcaption>{when(im["time_utc"]).day} {when(im["time_utc"]):%b %Y}<b>{pct(im["share_full"])} full</b></figcaption></figure>'
        for im in picked)

    page = fill((HERE / "index.template.html").read_text(encoding="utf-8"), v)
    (SITE / "index.html").write_text(page, encoding="utf-8", newline="\n")
    share_page = fill((HERE / "share.template.html").read_text(encoding="utf-8"), v)
    (HERE / "share.html").write_text(share_page, encoding="utf-8", newline="\n")
    print("wrote", SITE / "index.html")


def board(gwh, w=46, h=314):
    """A still gauge board for the share image."""
    y = lambda g: h - 8 - g / 9.1 * (h - 16)
    ticks = "".join(f'<rect x="0" y="{y(i / 5) - 1.6:.1f}" width="{20 if i % 5 == 0 else 11}" height="3.2"/>' for i in range(46))
    ticks += "".join(f'<text x="24" y="{y(g) + 8:.1f}">{g}</text>' for g in range(1, 9))
    return (f'<svg width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/><g fill="#1d262b">{ticks}</g><clipPath id="c{gwh}"><rect y="{y(gwh):.1f}" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#c{gwh})"><rect width="{w}" height="{h}" fill="#00719a"/><g fill="#fff">{ticks}</g></g></svg>')


def report_eff(op):
    """Whole-period efficiency: all output over all pumping."""
    return sum(o["output_gwh"] for o in op.values()) / sum(o["pumping_gwh"] for o in op.values())


def fill(text, values):
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: str(values[m[1]]), text)
    assert "{{" not in out
    return out


if __name__ == "__main__":
    main()
