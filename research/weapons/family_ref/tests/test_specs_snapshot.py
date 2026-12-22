"""famref.specs_snapshot: game/mod/ALM snapshot to committed JSON."""
import json
from pathlib import Path

from famref import specs_snapshot as ss

FX = Path(__file__).parent / "fixtures" / "specs"


def _read(p):
    return (FX / p).read_text(encoding="utf-8")


def _groups(text):
    return {name: dict(kv) for name, kv in ss.parse_ini(text)}


def test_two_load_order_lists_are_kept_apart():
    lists = ss.load_order(FX / "usersettings.ini")
    assert len(lists) == 2
    assert lists[0] == [{"position": 1, "id": "111", "enabled": True},
                        {"position": 2, "id": "222", "enabled": False}]
    assert [e["position"] for e in lists[1]] == [1, 2, 3]
    assert lists[1][2] == {"position": 3, "id": "my local mod", "enabled": False}


def test_ini_groups_split_guidance_at_flight_profile_and_seeker():
    g = _groups(_read("mk46_air.ini"))
    assert list(g) == ["General", "Sensor data", "Physics", "Warhead", "Guidance",
                       "Flight profile", "Seeker"]
    assert "GuidanceType" in g["Guidance"] and "MaxVelocity" not in g["Guidance"]
    assert "MaxVelocity" in g["Flight profile"]
    assert "SeekerFOV" in g["Seeker"]
    assert "WarheadType" in g["Warhead"]
    assert "Type" in g["General"] and "IRSignature" in g["Sensor data"]
    assert "ParachuteSlowDown" in g["Physics"]


def test_excluded_keys_are_dropped_by_store_files():
    snap = FX / "snap"
    entry = ss.store_files(snap)["usn_mk46_mod0_air"][0]
    keys = {k for _, kv in entry["groups"] for k, _ in kv}
    for bad in ("DefaultCameraDistance", "MinCameraDistanceForeAft", "CameraPivotHeight",
                "DecalClass", "FrontalArea", "SideArea", "BottomArea", "Volume"):
        assert bad not in keys
    assert "Mass" in keys
    # parse_ini itself keeps everything
    assert "Volume" in _groups(_read("mk46_air.ini"))["General"]


def test_values_keep_text_and_drop_comments():
    g = _groups(_read("mk46_air.ini"))
    assert g["Flight profile"]["MaxVelocity"] == "45.0"
    assert g["Seeker"]["AntiCountermeasuresBonus"] == "0.10"
    assert g["Seeker"]["SpiralSearchParams"] == "65,900"


def test_store_defined_in_three_mods_has_three_entries():
    entries = ss.store_files(FX / "snap")["usn_mk54_air"]
    assert sorted((e["source_id"], e["source_name"]) for e in entries) == [
        ("111", "Mod One"), ("333", "Mod Three"), ("my local mod", "Local Mod")]
    assert [e["source_id"] for e in ss.store_files(FX / "snap")["usn_mk46_mod0_air"]] == ["base"]


def test_alm_usage_counts_station_files_not_mentions():
    assert ss.alm_usage(FX / "stations") == {"usn_mk46_mod0_air": 2, "usn_mk54_air": 1}


def test_write_data_round_trips(tmp_path):
    snap = tmp_path / "snap"
    import shutil
    shutil.copytree(FX / "snap", snap)
    shutil.copy(FX / "usersettings.ini", snap / "usersettings.ini")
    shutil.copytree(FX / "stations", snap / "alm" / "copyA" / "stations")
    out = tmp_path / "out"
    ss.write_data(snap, out)
    assert json.loads((out / "alm_usage.json").read_text(encoding="utf-8"))["copyA"]["usn_mk54_air"] == 1
    assert len(json.loads((out / "load_order.json").read_text(encoding="utf-8"))) == 2
    cfg = json.loads((out / "configs.json").read_text(encoding="utf-8"))
    assert len(cfg["usn_mk54_air"]) == 3


def test_alias_only_file_records_its_target(tmp_path):
    (tmp_path / "base" / "ammunition").mkdir(parents=True)
    (tmp_path / "base" / "ammunition" / "Foo.ini").write_bytes(b"#!alias ammunition/Bar_1.ini\r\n")
    e = ss.store_files(tmp_path)["foo"][0]
    assert e["groups"] == [] and e["alias"] == "bar_1"
    assert "alias" not in ss.store_files(FX / "snap")["usn_mk46_mod0_air"][0]


def test_comments_are_stripped_wherever_they_start():
    g = _groups("[General]\nA=Ku-Band// note\nB=2 // note\nC=3\n//D=4\nE=\n")
    assert g["General"] == {"A": "Ku-Band", "B": "2", "C": "3", "E": ""}   # a // line is a comment, not a key


def test_load_order_lists_are_picked_by_section_name():
    text = ("[LoadOrder]\nMod1Directory=1,True,x\nMod2Directory=2,False,y\n"
            "[Other]\nFoo=1\n[LoadOrderProfile_Main]\nMod1Directory=3,True,z\n")
    path = FX.parent / "_lo_tmp.ini"
    path.write_text(text, encoding="utf-8")
    try:
        lists = ss.load_order(path)
    finally:
        path.unlink()
    assert [[e["id"] for e in l] for l in lists] == [["1", "2"], ["3"]]
    path = FX.parent / "_lo_tmp2.ini"
    path.write_text("[LoadOrderProfile_Main]\nMod1Directory=3,True,z\n[LoadOrder]\nMod1Directory=1,True,x\n", encoding="utf-8")
    try:
        assert [[e["id"] for e in l] for l in ss.load_order(path)] == [["1"], ["3"]]
    finally:
        path.unlink()


D704 = """[General]
#US 300 gallon external buddy store refueling pod / fuel tank
Type=Fueltank                       // can be Projectile, Missile
Fuel=908

[Guidance]
CircularErrorRadius=2000                // Circular error radius in meters

[BuddyRefueling]
# Buddy store: carrier offloads onboard fuel above the reserve
System=ProbeAndDrogue
FuelLoadSpeed=23
SupplyRange=5
RecoveryFuelReserveFraction=0.25

[Models]
ResourcesFolder=weapons/usn_d-704_refueling_pod/

[Drogue]
Type=None
Mesh=usn_d-704_pod_refueling_drogue
"""


def test_buddy_refueling_is_a_gameplay_group_after_the_others():
    """Brikan 2026-12-15: the D-704's [BuddyRefueling] settings go on its page; the group comes last,
    so the columns already on the workbooks' pages keep their positions."""
    groups = ss._gameplay(D704)
    assert [g for g, _ in groups] == ["General", "Guidance", "Buddy refueling"]
    assert dict(groups)["Buddy refueling"] == [["System", "ProbeAndDrogue"], ["FuelLoadSpeed", "23"],
                                               ["SupplyRange", "5"], ["RecoveryFuelReserveFraction", "0.25"]]
    assert ss.GAMEPLAY_GROUPS[-1] == "Buddy refueling"
