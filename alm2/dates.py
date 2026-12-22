"""Service years of stores, by the IOC rules adopted 2026-11-30 (IOC_DEFINITION.md):

D1  a base-game ammunition file that carries IOCDate / FOCDate / ServiceEntryDate
    always keeps the game's own year (IOC if > 0, else FOC, else ServiceEntryDate);
D2  any other store: a high-confidence research year (data/service_years.json
    "_overrides_ini") beats the mod file's own date; otherwise the file's own
    date; otherwise the researched year (top level of service_years.json);
    a container without a year takes the year of its rounds;
    last resort: the stock evidence of the aircraft (DateBased year, LoadoutDate_).
0 = no year known = always available.
"""
import ast
import json
import os

from . import config, ini as I


def entry_year(ioc, foc, service_entry=0):
    """UnitMetadataProvider.ReadAmmoServiceDates: IOCDate if > 0, else FOCDate, else ServiceEntryDate."""
    return ioc if ioc > 0 else (foc if foc > 0 else max(service_entry, 0))


class Dates:
    def __init__(self, layers=None, stores=None, research_file=None):
        self.stores = stores or {}
        self.base_dir = os.path.join(config.SA, "original", "ammunition")
        self._base = {}
        p = research_file or os.path.join(config.PKG, "data", "service_years.json")
        with open(p, encoding="utf-8") as fh:
            raw = json.load(fh)
        ov = raw.get("_overrides_ini", {})
        if isinstance(ov, str):
            ov = ast.literal_eval(ov)
        self.overrides = {k.lower(): int(v) for k, v in ov.items()}
        self.research = {k.lower(): int(v) for k, v in raw.items() if not k.startswith("_") and isinstance(v, int)}
        self.projected = {k.lower() for k in raw.get("_projected", [])}

    def base_year(self, name):
        """Year from the base game's own file of that name (ignoring every mod), or 0."""
        low = name.lower()
        if low not in self._base:
            y = 0
            p = os.path.join(self.base_dir, low + ".ini")
            if os.path.isfile(p):
                a = I.parse_file(p)
                y = entry_year(a.get_int("General", "IOCDate", 0), a.get_int("General", "FOCDate", 0),
                               a.get_int("General", "ServiceEntryDate", 0))
            self._base[low] = y
        return self._base[low]

    def year(self, name, _depth=0):
        """-> (year, source) with source in base | research-override | file | research | round | none."""
        low = name.lower()
        y = self.base_year(low)
        if y > 0:
            return y, "base"
        s = self.stores.get(low)
        if low in self.overrides:
            return self.overrides[low], "research-override"
        if s:
            y = entry_year(s["ioc"], s["foc"], s["service_entry"])
            if y > 0:
                return y, "file"
        if low in self.research:
            return self.research[low], "research"
        if s and s.get("round") and _depth < 3:
            y, src = self.year(s["round"], _depth + 1)
            if y > 0:
                return y, "round"
        return 0, "none"
