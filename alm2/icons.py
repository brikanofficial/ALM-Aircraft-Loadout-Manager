"""Icon for a store, chosen from its type (the "type fallback" of ALM 1, kept):
kind of store -> base icon name -> era variant _1 (before 1965), _2 (before 1978), _3 (later);
IR air-to-air missiles take the variant from their seeker aspect instead (Icons.icon).
Icon names are the png base names of the loadout icon set (data/icons.txt)."""
import os
import re

from . import config

# Torpedo role and sonobuoy type -> icon names medium_torpedo_{asw,asuw,dual}_N and sonobuoy_{passive,active}_N.
# A documented real-world role wins over the ini (sources: ALM2/icons/torpedo_sonobuoy_roles.csv); otherwise
# torpedo = [General] TargetType + SecondaryTargetType, sonobuoy = its sonar's IsActiveOnly in systems/sensors.ini.
TORPEDO_ROLE = [
    (r"mk.?4[346](?!\d)|mk.?5[04](?!\d)|mk.?30(?!\d)|a-?244|mu_?90|stingray|yu-7|at-[12](?!\d)|umgt|^fr_l[34](?!\d)", "asw"),
    (r"mk.?48(?!\d)|tigerfish|spearfish|uset-?80", "dual"),        # user-stated; no aircraft offers them today
    (r"53-65k|mk.?13(?!\d)|45-36|rat-?52", "asuw"),
]
SONOBUOY_TYPE = [
    (r"ssq-101", "passive"),      # ADAR: receiver for a separate acoustic source (game: IsActiveOnly)
    (r"ssq-926", "active"),       # ALFEA: coherent active source (game: passive sonar)
    (r"rgb-(3|55)(?!\d)", "active"),   # sonar has ActiveRange but IsActiveOnly=False
]
ROLE_SUFFIX = re.compile(r"_(asw|asuw|dual|passive|active)$")
# Radar homing split by the game's [Guidance] GuidanceType: 2 = semi-active -> _aam_sarh / _agm_sarh, 3 = active ->
# _aam_arh / _agm_arh. A set without those icons falls back to today's _aam_radar / _agm_radar (with_era; plugin: IconPick).
RADAR_SPLIT = re.compile(r"_(aam|agm)_(sarh|arh)$")


def torpedo_role(key, s):
    for pat, role in TORPEDO_ROLE:
        if re.search(pat, key):
            return role
    roles = {s.get("target_type", ""), s.get("target_type2", "")} - {""}
    return "dual" if {"asw", "asuw"} <= roles else ("asuw" if "asuw" in roles else "asw")


def sonar_active(names):
    """store -> True (its sonar is IsActiveOnly) / False; a store without data is left out.  First the reader the buoy roles
    of the sheets use (layout.sonar_active_map: the layered systems/sensors.ini).  A sonar that file lacks - a mod ships the buoy
    and its sonar in its own full sensors.ini, which another mod's file replaces - is read from the sensors.ini of the buoy's own
    layer, then of the other layers (3.7.15: SKF-15, SKF-20 and SSQ-62D are active buoys, not "no data = passive")."""
    from . import layout
    out = dict(layout.sonar_active_map(names))
    left = [n for n in names if n not in out]
    if left:
        try:
            from . import layers as layers_mod
            L = layers_mod.open_layers()
            for n in left:
                a = L.open("ammunition/%s.ini" % n)
                son = a.get("OnBoardSystems", "Sonar", "").split("//")[0].split("#")[0].strip() if a is not None else ""
                if not son:
                    continue
                paths = [ly.full("systems/sensors.ini") for ly in [a.layer] + [ly for ly in L.layers if ly is not a.layer]]
                r = layout._raw_active([p for p in paths if p], son)
                if r is not None:
                    out[n] = r
        except Exception:
            pass
    return out


def _size(v, small, large):
    return "small" if v <= small else ("large" if v >= large else "medium")


def sensor_base(sens):
    """Base icon of a pod from the sensor types it carries (lower case [SensorSystem<n>] Type values), or None when no rule
    names one: the sensor rules of a container in Icons.base, in their order.  3.7.19: also the icon of a part store
    (Icons.part_icon)."""
    if "ecm" in sens:
        return "pod_jamming"
    if "laserdesignator" in sens:
        return "pod_targeting_advanced" if ("visual" in sens or "infrared" in sens) else "pod_targeting_basic"
    if "radar" in sens:
        return "pod_datalink"
    if "esm" in sens:
        return "pod_elint"
    if "visual" in sens or sens.count("infrared") > 1:
        return "pod_recon"
    if "infrared" in sens:
        return "pod_flir"
    return None


def _has(name, *parts):
    return any(p in name for p in parts)


class Icons:
    def __init__(self, stores, names=None):
        self.stores = stores
        if names is None:
            with open(os.path.join(config.PKG, "data", "icons.txt"), encoding="utf-8") as fh:
                names = [l.strip() for l in fh if l.strip()]
        self.names = {n.lower() for n in names}
        self._base = {}
        self._buoy_active = None                   # store -> sonar IsActiveOnly, read on the first sonobuoy

    def base(self, ammo, depth=0):
        """Base icon name (no era suffix) or None."""
        key = ammo.lower()
        if key in self._base:
            return self._base[key]
        s = self.stores.get(key)
        b = None
        if s:
            t, mass, fuel, g = s["type"], s["mass"], s["fuel"], s["guidance"]
            wh = s["warhead"] or 0
            if t == "missile":
                if 7 <= g <= 10:
                    b = "medium_torpedo_" + torpedo_role(key, s)
                elif s["target_type"] == "aaw":
                    b = _size(mass, 120, 400) + ("_aam_ir" if g == 1 else "_aam_sarh" if g == 2 else "_aam_arh" if g == 3
                                                 else "_aam_radar")
                elif g == 4:
                    b = _size(mass, 120, 400) + "_arm"
                else:
                    b = _size(mass, 250, 900) + ("_agm_laser" if g == 5 else "_agm_optical" if g in (1, 6)
                                                 else "_agm_sarh" if g == 2 else "_agm_arh" if g == 3 else "_agm_unguided")
            elif t in ("bomb", "cluster"):
                para = s["parachute"]
                drop = wh < 0 and (s["on_hit_spawn"] or para or mass <= 0)
                # a launch mesh = fins / ballute opening (Snakeye); a store ALM types as a bomb (`game_type`, FORMAT.md 3m: the LS-6
                # glide bombs) unfolds wings instead - no drag device
                ret = para or (bool(s["model"]["ResourcesMeshForLaunch"]) and not s.get("game_type")) or _has(
                    key, "snakeye", "retard", "ballute", "bsu-")
                sz = _size(mass, 300, 700)
                if drop:
                    b = "airdrop"
                else:
                    b = sz + ("_bomb_laser" if g == 5 else "_bomb_optical" if g in (1, 6)
                              else "_cluster" if (wh == 4 or t == "cluster" or s["has_submunition"])
                              else "_bomb_runway" if wh == 5 else "_bomb_flare" if wh == 3
                              else "_bomb_retarded" if ret else "_bomb")
            elif t in ("airdepthcharge", "rbu"):
                b = _size(mass, 120, 300) + "_depth_bomb"
            elif t in ("torpedo", "asroc", "moss"):
                b = "medium_torpedo_" + torpedo_role(key, s)
            elif t == "fueltank":
                b = _size(fuel, 600, 1300) + "_fueltank_2fin"
            elif t == "sonobuoy":
                b = "sonobuoy_" + self.buoy_type(key)
            elif t in ("aerialrocket", "mlrs"):
                b = ("medium" if mass > 60 else "small") + "_rocket_single"
            elif t == "paratrooper":
                b = "airdrop"
            elif t in ("chaff", "noisemaker"):
                b = "pod_countermeasure"
            elif t == "projectile":
                b = "medium_gunpod_single"
            elif t == "container":
                n = len(s["attachments"])
                inner = self.stores.get(s["round"]) if s["round"] else None
                if inner and depth < 3:
                    if inner["type"] == "aerialrocket" and n >= 2:
                        b = ("medium_rocket_launcher_19x" if n >= 16 else "small_rocket_launcher_7x" if n >= 6
                             else "small_rocket_launcher_4x")
                    else:
                        b = self.base(s["round"], depth + 1)
                if b is None:
                    sens, weap = s["container_sensors"], s["container_weapons"]
                    guns = sum(1 for x in weap if x in ("ciws", "gun"))
                    b = sensor_base(sens)
                    if b is not None:
                        pass
                    elif "chaff" in weap or "noisemaker" in weap:
                        b = "pod_countermeasure"
                    elif guns:
                        b = ("medium_gunpod_single" if guns == 1 else "medium_gunpod_twin_horizontal" if guns == 2
                             else "medium_gunpod_sextuple")
                    elif s["supply"]:
                        b = "pod_refueling"
                    elif fuel > 0:
                        b = _size(fuel, 600, 1300) + "_fueltank_2fin"
                    elif _has(key, "alq", "ecm", "jam", "sps-"):
                        b = "pod_jamming"
                    elif _has(key, "chaff", "flare"):
                        b = "pod_countermeasure"
                    elif _has(key, "mine"):
                        b = "medium_mine"
                    else:
                        b = "pod_generic"
        self._base[key] = b
        return b

    def buoy_type(self, key):
        for pat, t in SONOBUOY_TYPE:
            if re.search(pat, key):
                return t
        if self._buoy_active is None:              # one read for every sonobuoy of the scan (each read opens the layers)
            self._buoy_active = sonar_active(sorted(n for n, s in self.stores.items() if s and s.get("type") == "sonobuoy"))
        if key not in self._buoy_active:
            self._buoy_active.update(sonar_active([key]))
        return "active" if self._buoy_active.get(key) else "passive"

    def with_era(self, base, year):
        if not base:
            return ""
        e = 1 if 0 < year < 1965 else 2 if 0 < year < 1978 else 3
        for n in (e, e - 1, e - 2, e + 1, e + 2, 4):
            if n >= 1 and "%s_%d" % (base, n) in self.names:
                return "%s_%d" % (base, n)
        if base in self.names:
            return base
        for s in ("medium_", "small_", "large_"):
            if base.startswith(s):
                for o in ("medium_", "small_", "large_"):
                    if o != s:
                        for n in (e, e - 1, e - 2, e + 1, e + 2):
                            if n >= 1 and "%s%s_%d" % (o, base[len(s):], n) in self.names:
                                return "%s%s_%d" % (o, base[len(s):], n)
        generic = RADAR_SPLIT.sub(r"_\1_radar", ROLE_SUFFIX.sub("", base))
        if generic != base:                        # a role / split-radar icon the set lacks: today's icon of that era
            return self.with_era(generic, year)
        return ""

    def part_icon(self, sensor_types, year=0):
        """3.7.19: icon of a part store (an optional sub-model offered as a station's option, alm2/partstores.py): a pod by the
        sensors mounted on it (sensor_base, the container rule), `pod_generic` when no rule names one (a MAD, no sensor); the era
        variant as for any store (no year = the latest)."""
        return self.with_era(sensor_base([t.lower() for t in sensor_types]) or "pod_generic", year)

    def seeker_store(self, ammo):
        """The record whose [Guidance] is the icon's seeker: the store itself, or the round a container carries (as `base`)."""
        s = self.stores.get(ammo.lower())
        for _ in range(3):
            inner = self.stores.get(s["round"]) if s and s.get("type") == "container" and s.get("round") else None
            if not inner:
                break
            s = inner
        return s

    def icon(self, ammo, year):
        base = self.base(ammo)
        s = self.seeker_store(ammo)                # 3.7.15: a launcher with its missile (swe_lp_rb24) is graded as the missile
        if base and base.endswith("_aam_ir") and s and s.get("rear_aspect_only") is not None:
            # IR seeker aspect ([Guidance] IsRearAspectOnly) instead of the era: all-aspect = 3; rear-aspect only = 1 when
            # in service before 1965, else 2 (the game knows no side-aspect level; later rear-aspect seekers stand in for it)
            gen = 3 if not s["rear_aspect_only"] else (1 if 0 < year < 1965 else 2)
            return self.with_era(base, (1960, 1970, 1990)[gen - 1])
        return self.with_era(base, year)
