"""Downloads, refusals, and the command line. No test touches the network."""
import datetime as dt
import io
import json
import urllib.error
import urllib.request

import pandas as pd
import pytest
from conftest import END, START

from reservoir_gauge import elexon
from reservoir_gauge.cli import main
from reservoir_gauge.errors import GaugeError, NotValidated
from reservoir_gauge.plants import PLANTS, get_plant
from reservoir_gauge.report import infer_level

DINO = PLANTS["dinorwig"]
SPAN = ["--start", str(START), "--end", str(END)]


def test_download_resumes_and_keeps_each_half_hour_once(fake_elexon, tmp_path):
    elexon.fetch(DINO, START, END, cache=tmp_path)
    n = len(fake_elexon)
    elexon.fetch(DINO, START, END, cache=tmp_path)
    assert len(fake_elexon) == n                           # nothing asked for twice
    x = elexon.read_notices(DINO, START, END, tmp_path)
    assert x.unit.tolist() == ["T_DINO-1"] and x.cause.tolist() == ["Overhaul"]      # once, though it touches several months
    q = elexon.read_meter(DINO, START, END, tmp_path)
    assert len(q) == 48 * 120 and not q.isna().any(axis=None)
    assert q.index[0] == pd.Timestamp("2023-01-01 00:30") and q.index[-1] == pd.Timestamp("2023-05-01")


def test_missing_cache_says_what_to_run(tmp_path):
    with pytest.raises(GaugeError, match="reservoir-gauge fetch dinorwig --start 2023-01-01"):
        elexon.read_meter(DINO, START, END, tmp_path)


def test_http_errors(monkeypatch):
    monkeypatch.setattr(elexon.time, "sleep", lambda s: None)
    tried = []

    def answer(code):
        def f(*a, **k):
            tried.append(code)
            raise urllib.error.HTTPError("u", code, "x", {}, io.BytesIO())
        return f
    monkeypatch.setattr(urllib.request, "urlopen", answer(400))
    with pytest.raises(GaugeError, match="HTTP 400"):
        elexon.get_json("x", {})
    assert tried == [400]                                  # a refusal is not retried
    monkeypatch.setattr(urllib.request, "urlopen", answer(503))
    with pytest.raises(GaugeError, match="run again to resume"):
        elexon.get_json("x", {}, tries=3)
    assert tried == [400, 503, 503, 503]


@pytest.mark.parametrize("name", ["ffestiniog", "cruachan", "foyers"])
def test_level_is_refused_before_any_download(name, fake_elexon, tmp_path, capsys):
    assert main(["level", name, *SPAN, "--cache", str(tmp_path)]) == 2
    assert "No stored-energy level" in capsys.readouterr().err
    assert not fake_elexon


def test_unvalidated_level_is_marked_and_has_no_band(fake_elexon, tmp_path, capsys):
    f = tmp_path / "l.csv"
    assert main(["level", "cruachan", *SPAN, "--cache", str(tmp_path), "--unvalidated"]) == 2
    assert "--storage-mwh" in capsys.readouterr().err
    assert main(["level", "cruachan", *SPAN, "--cache", str(tmp_path), "--unvalidated", "--storage-mwh", "1500", "--out", str(f)]) == 0
    d = pd.read_csv(f)
    assert (d.status == "UNVALIDATED").all() and "low_mwh" not in d
    assert "UNVALIDATED" in capsys.readouterr().err


def test_validated_plant_keeps_the_checked_capacity(fake_elexon, tmp_path):
    elexon.fetch(DINO, START, END, ("meter",), tmp_path)
    q = elexon.read_meter(DINO, START, END, tmp_path)
    with pytest.raises(GaugeError, match="no validated band"):
        infer_level(DINO, q, storage_mwh=8000)
    with pytest.raises(NotValidated):
        infer_level(PLANTS["foyers"], q)


def test_report_files(fake_elexon, tmp_path):
    assert main(["report", "dinorwig", *SPAN, "--cache", str(tmp_path), "--out", str(tmp_path / "r")]) == 0
    j = json.loads((tmp_path / "r" / "report.json").read_text(encoding="utf-8"))
    assert {k: t["source"] for k, t in j["tables"].items()} == {
        "operation": "public filings", "declared": "public filings", "unit_availability": "public filings", "standstills": "public filings", "unit_outages": "public filings",
        "backed_hours": "inferred level", "time_at_level": "inferred level"}
    assert j["tables"]["operation"]["rows"][0]["round_trip_efficiency"] == .8 and j["tables"]["declared"]["rows"][0]["declared_mw_mean"] == 1680
    text = (tmp_path / "r" / "report.md").read_text(encoding="utf-8")
    assert "Contains BMRS data © Elexon Limited copyright and database right" in text and "38 of 41 unseen satellite images" in text


def test_report_for_an_unvalidated_plant_leaves_out_inferred_measures(fake_elexon, tmp_path, capsys):
    assert main(["report", "cruachan", *SPAN, "--cache", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "**failed**" in out and "Source: public filings" in out and "Source: inferred level" not in out
    assert "NOT an efficiency" in out


@pytest.mark.parametrize("args, message", [
    (["level", "hoover", *SPAN], "Unknown plant 'hoover'"),
    (["level", "dinorwig", "--start", "2023-05-01", "--end", "2023-01-01"], "must be before"),
    (["report", "dinorwig", "--start", "2023-05-01", "--end", "2999-01-01"], "in the future"),
])
def test_clear_errors(args, message, capsys):
    assert main(args) == 2
    assert message in capsys.readouterr().err


def test_short_window_is_refused(fake_elexon, tmp_path, capsys):
    assert main(["level", "dinorwig", "--start", "2023-01-01", "--end", "2023-01-02", "--cache", str(tmp_path)]) == 2
    assert "too short" in capsys.readouterr().err


def test_plants_and_aliases(capsys):
    assert main(["plants"]) == 0
    assert "failed" in capsys.readouterr().out
    assert get_plant(" Dino ") is DINO


def test_months_cover_the_window():
    assert [str(a) for a, _ in elexon.months(dt.date(2023, 11, 15), dt.date(2024, 2, 1))] == ["2023-11-01", "2023-12-01", "2024-01-01"]
