"""ALM 3.7.15: icon names (alm2/icons.py, data/icons.txt) for the original icon set of 294 names -
torpedo roles (asw / asuw / dual) and sonobuoy types (passive / active), radar homing split by GuidanceType (2 semi-active,
3 active), IR air-to-air grade from the seeker aspect ([Guidance] IsRearAspectOnly); a set without the new names falls back to the
generic name of the same era.  Synthetic store records (the fields scan.scan_store writes) and, when the game is installed, the
real files of a few known stores."""
import os
import unittest
from unittest import mock

from alm2 import config
from alm2 import icons as I
from alm2.icons import Icons

HAVE_GAME = os.path.isdir(os.path.join(config.SA, "original", "ammunition")) and os.path.isfile(config.USERSETTINGS)
NEW = I.ROLE_SUFFIX.pattern, I.RADAR_SPLIT.pattern


def rec(type="missile", mass=100.0, guidance=0, target="", target2="", rear=None, round="", fuel=0.0, attachments=()):
    return {"type": type, "mass": mass, "fuel": fuel, "guidance": guidance, "target_type": target, "target_type2": target2,
            "rear_aspect_only": rear, "warhead": 0, "parachute": False, "on_hit_spawn": False, "has_submunition": False,
            "model": {"ResourcesMeshForLaunch": ""}, "round": round, "attachments": list(attachments), "container_sensors": [],
            "container_weapons": [], "supply": False}


def names_file():
    with open(os.path.join(config.PKG, "data", "icons.txt"), encoding="utf-8") as fh:
        return [l.strip() for l in fh if l.strip()]


def old_set():
    """The 243 names of the set before 3.7.15: no role, type or split-radar names."""
    return [n for n in names_file() if not I.ROLE_SUFFIX.search(n.rsplit("_", 1)[0]) and not I.RADAR_SPLIT.search(n.rsplit("_", 1)[0])]


class IconNames3715(unittest.TestCase):
    def test_the_names_file_lists_the_294_icons(self):
        names = names_file()
        self.assertEqual(len(names), 294)
        self.assertEqual(len(set(names)), 294)
        self.assertEqual(len(old_set()), 243)
        for e in "123":
            for n in ("medium_torpedo_asw_", "medium_torpedo_asuw_", "medium_torpedo_dual_", "sonobuoy_passive_", "sonobuoy_active_"):
                self.assertIn(n + e, names)
            for size in ("small", "medium", "large"):
                for k in ("aam_sarh", "aam_arh", "agm_sarh", "agm_arh"):
                    self.assertIn("%s_%s_%s" % (size, k, e), names)

    def test_radar_homing_is_split_by_guidance_type(self):
        ic = Icons({"aim-7m": rec(mass=231.0, guidance=2, target="aaw"), "aim-54a": rec(mass=443.0, guidance=3, target="aaw"),
                    "aim-120": rec(mass=157.0, guidance=3, target="aaw"), "harpoon": rec(mass=520.0, guidance=3, target="asuw"),
                    "as-4": rec(mass=5800.0, guidance=2, target="asuw"), "cmd": rec(mass=300.0, guidance=0, target="aaw"),
                    "rocket": rec(mass=300.0, guidance=0, target="land")})
        self.assertEqual(ic.icon("aim-7m", 1982), "medium_aam_sarh_3")
        self.assertEqual(ic.icon("aim-54a", 1975), "large_aam_arh_2")
        self.assertEqual(ic.icon("aim-120", 1991), "medium_aam_arh_3")
        self.assertEqual(ic.icon("harpoon", 1977), "medium_agm_arh_2")
        self.assertEqual(ic.icon("as-4", 1962), "large_agm_sarh_1")
        self.assertEqual(ic.icon("cmd", 1970), "medium_aam_radar_2")          # neither semi-active nor active: the generic name
        self.assertEqual(ic.icon("rocket", 1970), "medium_agm_unguided_2")

    def test_ir_air_to_air_grade_follows_the_seeker_aspect(self):
        ic = Icons({"aim-9p": rec(mass=81.0, guidance=1, target="aaw", rear=True), "aim-9b": rec(mass=70.0, guidance=1, target="aaw", rear=True),
                    "aim-9l": rec(mass=84.0, guidance=1, target="aaw", rear=False), "old": rec(mass=84.0, guidance=1, target="aaw"),
                    "rail-9b": rec(type="container", mass=20.0, round="aim-9b", attachments=[{}]),
                    "maverick": rec(mass=210.0, guidance=1, target="land", rear=False)})
        self.assertEqual(ic.icon("aim-9p", 1978), "small_aam_ir_2")           # rear aspect only, 1965 or later: grade 2 in any year
        self.assertEqual(ic.icon("aim-9p", 0), "small_aam_ir_2")
        self.assertEqual(ic.icon("aim-9b", 1956), "small_aam_ir_1")           # rear aspect only, before 1965: grade 1
        self.assertEqual(ic.icon("aim-9l", 1960), "small_aam_ir_3")           # all aspect: grade 3 in any year
        self.assertEqual(ic.icon("aim-9l", 1978), "small_aam_ir_3")
        self.assertEqual([ic.icon("old", y) for y in (1960, 1970, 1990)],      # no IsRearAspectOnly key: the era, as before
                         ["small_aam_ir_1", "small_aam_ir_2", "small_aam_ir_3"])
        self.assertEqual(ic.icon("rail-9b", 1990), "small_aam_ir_2")          # a launcher with its missile is graded as the missile
        self.assertEqual(ic.icon("rail-9b", 1960), "small_aam_ir_1")
        self.assertEqual(ic.icon("maverick", 1972), "small_agm_optical_2")     # not an air-to-air missile: the era

    def test_torpedo_roles(self):
        t = lambda **kw: rec(type="torpedo", mass=230.0, guidance=10, **kw)
        ic = Icons({"usn_mk46_air": t(target="asw"), "usn_mk46_mod5_air": t(target="asw", target2="asuw"), "usn_mk-48": t(target="asw"),
                    "wp_53-65k": t(target="asw"), "x_dual": t(target="asuw", target2="asw"), "x_ship": t(target="asuw"), "x_plain": t(),
                    "x_missile_torp": rec(mass=600.0, guidance=8, target="asw"),
                    "x_tube": rec(type="container", mass=50.0, round="x_ship", attachments=[{}])})
        self.assertEqual(ic.icon("usn_mk46_air", 1967), "medium_torpedo_asw_2")
        self.assertEqual(ic.icon("usn_mk46_mod5_air", 1979), "medium_torpedo_asw_3")   # documented role wins over the ini's two target types
        self.assertEqual(ic.base("usn_mk-48"), "medium_torpedo_dual")
        self.assertEqual(ic.base("wp_53-65k"), "medium_torpedo_asuw")
        self.assertEqual(ic.base("x_dual"), "medium_torpedo_dual")                     # TargetType + SecondaryTargetType
        self.assertEqual(ic.base("x_ship"), "medium_torpedo_asuw")
        self.assertEqual(ic.base("x_plain"), "medium_torpedo_asw")
        self.assertEqual(ic.icon("x_missile_torp", 1960), "medium_torpedo_asw_1")      # a missile-type store with torpedo guidance
        self.assertEqual(ic.icon("x_tube", 1990), "medium_torpedo_asuw_3")             # a container takes its round's role

    def test_sonobuoy_types(self):
        b = lambda: rec(type="sonobuoy", mass=9.5)
        stores = {"usn_ssq-53": b(), "usn_ssq-62": b(), "usn_ssq-101": b(), "rn_ssq-926": b(), "wp_rgb-3": b(), "wp_rgb-55_sonobuoy": b(),
                  "wp_rgb-35": b(), "x_nodata": b()}
        active = {"usn_ssq-53": False, "usn_ssq-62": True, "usn_ssq-101": True, "rn_ssq-926": False, "wp_rgb-3": False, "wp_rgb-35": False}
        with mock.patch.object(I, "sonar_active", side_effect=lambda names: {n: active[n] for n in names if n in active}) as m:
            ic = Icons(stores)
            self.assertEqual(ic.icon("usn_ssq-53", 1972), "sonobuoy_passive_2")
            self.assertEqual(ic.icon("usn_ssq-62", 1980), "sonobuoy_active_3")
            self.assertEqual(ic.base("usn_ssq-101"), "sonobuoy_passive")               # documented: a receiver (the ini says active)
            self.assertEqual(ic.base("rn_ssq-926"), "sonobuoy_active")                 # documented: an active source
            self.assertEqual(ic.base("wp_rgb-3"), "sonobuoy_active")
            self.assertEqual(ic.base("wp_rgb-55_sonobuoy"), "sonobuoy_active")
            self.assertEqual(ic.base("wp_rgb-35"), "sonobuoy_passive")                 # "rgb-3" must not match rgb-35
            self.assertEqual(ic.base("x_nodata"), "sonobuoy_passive")                  # no sonar data anywhere: passive
            self.assertEqual(m.call_args_list[0][0][0], sorted(stores))                # the sonars are read once, for every buoy

    def test_a_set_without_the_new_names_gets_the_generic_name_of_the_same_era(self):
        stores = {"aim-7m": rec(mass=231.0, guidance=2, target="aaw"), "harpoon": rec(mass=520.0, guidance=3, target="asuw"),
                  "mk46": rec(type="torpedo", mass=230.0, guidance=10, target="asw"), "buoy": rec(type="sonobuoy", mass=9.5),
                  "aim-9p": rec(mass=81.0, guidance=1, target="aaw", rear=True)}
        with mock.patch.object(I, "sonar_active", return_value={"buoy": True}):
            ic = Icons(stores, names=old_set())
            self.assertEqual(ic.icon("aim-7m", 1982), "medium_aam_radar_3")
            self.assertEqual(ic.icon("harpoon", 1977), "medium_agm_radar_2")
            self.assertEqual(ic.icon("mk46", 1967), "medium_torpedo_2")
            self.assertEqual(ic.icon("buoy", 1980), "sonobuoy_3")
            self.assertEqual(ic.icon("aim-9p", 1978), "small_aam_ir_2")                # the grade needs no new name

    def test_the_sonar_reader_falls_back_to_the_other_layers_files(self):
        """A sonar the layered systems/sensors.ini lacks is read from the buoy's own layer (SKF-15, SKF-20, SSQ-62D)."""
        class Ly:
            def __init__(self, p): self.p = p
            def full(self, rel): return self.p
        class Ammo:
            def __init__(self, ly): self.layer = ly
            def get(self, sec, key, default=""): return "X_Sonar // comment"
        own, other = Ly("/own/sensors.ini"), Ly(None)
        class L:
            layers = [other, own]
            def open(self, rel): return Ammo(own)
        seen = []
        def raw(paths, section):
            seen.append((paths, section)); return True
        with mock.patch("alm2.layout.sonar_active_map", return_value={"a": False}), mock.patch("alm2.layers.open_layers", return_value=L()), \
                mock.patch("alm2.layout._raw_active", side_effect=raw):
            self.assertEqual(I.sonar_active(["a", "b"]), {"a": False, "b": True})
        self.assertEqual(seen, [(["/own/sensors.ini"], "X_Sonar")])


@unittest.skipUnless(HAVE_GAME, "game data not available")
class KnownStores3715(unittest.TestCase):
    """The game's own files (read through the enabled layers)."""
    @classmethod
    def setUpClass(cls):
        from alm2 import layers, scan
        lay = layers.open_layers()
        cls.names = ["usn_aim-7m", "usn_aim-54a", "usaf_aim-9p", "usn_aim-9l", "usn_mk46_air", "usn_mk46_mod5_air", "usn_ssq-53", "usn_ssq-62"]
        cls.stores = {n: scan.scan_store(lay, n) for n in cls.names}
        cls.ic = Icons(cls.stores)

    def test_known_stores(self):
        for n in self.names:
            self.assertIsNotNone(self.stores[n], n)
        self.assertEqual(self.stores["usn_aim-7m"]["guidance"], 2)
        self.assertEqual(self.stores["usn_aim-54a"]["guidance"], 3)
        self.assertIs(self.stores["usaf_aim-9p"]["rear_aspect_only"], True)
        self.assertIs(self.stores["usn_aim-9l"]["rear_aspect_only"], False)
        self.assertEqual(self.stores["usn_mk46_mod5_air"]["target_type2"], "asuw")
        ic = self.ic
        self.assertEqual(ic.icon("usn_aim-7m", 1982), "medium_aam_sarh_3")             # semi-active
        self.assertEqual(ic.icon("usn_aim-54a", 1975), "large_aam_arh_2")              # active
        self.assertEqual(ic.icon("usaf_aim-9p", 1978), "small_aam_ir_2")               # rear aspect only: grade 2
        self.assertEqual(ic.icon("usn_aim-9l", 1978), "small_aam_ir_3")                # all aspect: grade 3
        self.assertEqual(ic.icon("usn_mk46_air", 1967), "medium_torpedo_asw_2")        # anti-submarine
        self.assertEqual(ic.icon("usn_mk46_mod5_air", 1979), "medium_torpedo_asw_3")
        self.assertEqual(ic.icon("usn_ssq-53", 1972), "sonobuoy_passive_2")            # DIFAR: passive
        self.assertEqual(ic.icon("usn_ssq-62", 1980), "sonobuoy_active_3")             # DICASS: active


if __name__ == "__main__":
    unittest.main()
