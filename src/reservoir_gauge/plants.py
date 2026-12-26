"""The four British pumped-storage plants, and what is known about the method at each."""
from __future__ import annotations

from dataclasses import dataclass, field

from .errors import GaugeError

VALIDATED = "validated"
NO_ADVANTAGE = "unvalidated: no better than net pumping"
FAILED = "failed"
UNTESTED = "untested"


@dataclass(frozen=True)
class Plant:
    key: str
    name: str
    units: tuple[str, ...]
    rated_mw: float                 # published output rating
    storage_mwh: float | None       # published energy capacity. None where published figures disagree
    status: str
    status_note: str
    natural_inflow: bool     # True: output / pumping is not an efficiency
    aliases: tuple[str, ...] = field(default=())

    @property
    def level_allowed(self) -> bool:
        return self.status == VALIDATED


def _units(code, n):
    return tuple(f"T_{code}-{i}" for i in range(1, n + 1))


PLANTS = {p.key: p for p in (
    Plant("dinorwig", "Dinorwig", _units("DINO", 6), 1728, 9100, VALIDATED,
          "Matched the upper lake's area in 41 unseen Sentinel-2 images, 2021 to 2026. A thin pass: eight show one shutdown, "
          "and counting the 34 distinct lake states instead would miss the test's bar. Winter is untested.", False, ("dino",)),
    Plant("ffestiniog", "Ffestiniog", _units("FFES", 4), 360, None, NO_ADVANTAGE,
          "Met its correlation bar (r 0.76), but plain net pumping did as well (0.78) and the energy scale was wrong.",
          False, ("ffes",)),
    Plant("cruachan", "Cruachan", _units("CRUA", 4), 440, None, FAILED,
          "Failed its test (r 0.12). Rain also fills the upper lake, which the meter cannot see.", True, ("crua",)),
    Plant("foyers", "Foyers", _units("FOYE", 2), 300, None, UNTESTED,
          "Never tested. The upper lake is a natural loch with its own inflow.", True, ("foye",)),
)}


def get_plant(name: str) -> Plant:
    k = name.strip().lower()
    for p in PLANTS.values():
        if k == p.key or k in p.aliases:
            return p
    raise GaugeError(f"Unknown plant '{name}'. Choose one of: {', '.join(PLANTS)}.")
