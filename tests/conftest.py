import datetime as dt
import json
import urllib.request

import numpy as np
import pandas as pd
import pytest

from reservoir_gauge import elexon


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("a test tried to use the network")
    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    monkeypatch.setattr(elexon, "PAUSE", 0)


def lake(days=200, seed=0, capacity=9100.0, efficiency=0.75):
    """A made-up plant whose true level is known: pumps at night, generates in the day, obeys its limits."""
    r = np.random.default_rng(seed)
    idx = pd.date_range("2023-01-01 00:30", periods=48 * days, freq="30min", name="time_end_utc")
    level, pump, gen, true = 3000.0, np.zeros(len(idx)), np.zeros(len(idx)), np.zeros(len(idx))
    for i, t in enumerate(idx):
        if t.hour < 6 and r.random() < .8:
            pump[i] = min(r.choice([288, 576, 864]), (capacity - level) / efficiency)
        elif 16 <= t.hour < 20 or (8 <= t.hour < 11 and r.random() < .4):
            gen[i] = min(r.uniform(100, 750), level)
        level += efficiency * pump[i] - gen[i]
        true[i] = level
    s = lambda v: pd.Series(v, index=idx)
    return s(pump), s(gen), s(true)


@pytest.fixture
def fake_elexon(monkeypatch):
    """Answers like Elexon for any plant: 200 MWh out in the evening, 250 in at night, 280 MW declared per unit."""
    calls = []

    def get_json(path, params, tries=5):
        calls.append((path, params))
        out = []
        if "B1610" in path:
            t, end = pd.Timestamp(params["settlementDateFrom"]), pd.Timestamp(params["settlementDateTo"]) + pd.Timedelta(days=1)
            while t < end:
                t += pd.Timedelta("30min")
                q = 200.0 if 16 <= t.hour < 20 else -250.0 if t.hour < 4 else 0.0
                out += [{"bmUnit": u, "halfHourEndTime": f"{t:%Y-%m-%dT%H:%M:%S}", "quantity": q, "settlementRunType": "RF"} for u in params["bmUnit"]]
        elif path == "remit/list/by-event/stream":
            out = [{"id": 1}, {"id": 2}]
        elif path == "remit":
            n = dict(eventType="Production unavailability", eventStatus="Active", unavailabilityType="Planned", availableCapacity=0.0, eventStartTime="2023-02-01T00:00:00Z",
                     eventEndTime="2023-03-01T00:00:00Z", publishTime="2023-01-01T00:00:00Z", cause="Overhaul\r\n", mrid="x")
            out = {"data": [{**n, "assetId": "T_DINO-1"}, {**n, "assetId": "T_SOMEONE-ELSE", "mrid": "y"}]}
        else:
            a, b = params["from"][:10], params["to"][:10]
            out = [{"bmUnit": u, "timeFrom": f"{a}T00:00:00Z", "timeTo": f"{b}T00:00:00Z", "levelFrom": 280, "levelTo": 280,
                    "notificationTime": f"{a}T00:00:00Z", "notificationSequence": 1} for u in params["bmUnit"]]
        return json.loads(json.dumps(out))
    monkeypatch.setattr(elexon, "get_json", get_json)
    return calls


START, END = dt.date(2023, 1, 1), dt.date(2023, 5, 1)
