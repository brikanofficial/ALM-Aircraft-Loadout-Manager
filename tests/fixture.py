"""A small game tree in a temp folder: base game, two mods, a disabled mod."""
import os
import tempfile

AIRCRAFT = """
[General]
UnitType=Aircraft
GroundPivot=0,-0.03,0
[WeaponSystems]
NumberOfWeaponSystems=3
AvailableLoadouts=Strike,AirToAir,Recon
DateBased_Winder=0,t_aim_a|1977,t_aim_b|1990,None
LoadoutDate_Strike=1972
[WeaponSystem1] #Hardpoint
Type=Hardpoint
NumberOfStations=6
Station1=-0.05,-0.01,0     //Left outer
Station2=0.05,-0.01,0      //Right outer
Station3=-0.03,-0.012,0    //Left inner
Station4=0.03,-0.012,0     //Right inner
Station5=0,-0.015,0        //Center
Station6=-0.03,-0.013,0.002 //Left inner tank point
Station1Rotation=0,0,-90
TwinPositions=-0.003,0,0|0.003,0,0
TwinRotations=0,0,10
TwinOffset=0,-0.001,0
[WeaponSystem2] #Bay
Type=Hardpoint
HideWeaponsInsideSystem=True
OpenSystemAnimation=Bay_Open
NumberOfStations=1
Station1=0,-0.005,0.02
SixPositions=0,0,0|0,0,0.01|0,0,0.02|0,0,0.03|0,0,0.04|0,0,0.05
[WeaponSystem3]
Type=CIWS
SystemName=Gun
[WeaponSystem1Empty]
SubModelsToHide=Pylons,Tank_Pylon
[WeaponSystem1Default]
Station1=DateBased_Winder
Station2=DateBased_Winder
SubModelsToHide=Tank_Pylon
[WeaponSystem1Strike]
Station1=DateBased_Winder
Station2=DateBased_Winder
Station3=t_bomb|Twin
Station3=t_tank
Station4=t_bomb|Twin
Station5=t_pod
SalvoFireAmount=t_bomb,2
SubModelsToHide=Tank_Pylon
[WeaponSystem2Strike]
Station1=t_bomb|Six
[WeaponSystem1Recon]
Station1=t_missing
Station2=t_aim_a
SubModelsToHide=Pylons,Tank_Pylon
[WeaponSystem1AirToAir]
Station4=t_aim_b
Station5=t_bomb|NoSuchGroup
Station6=t_tank
SubModelsToHide=Pylons
[Models]
ResourcesFolder=aircraft/t/
ResourcesRoot=t
ResourcesMesh=t
[Submodels]
SubModel1=Pylons
SubModel2=Tank_Pylon
[Pylons]
Mesh=t_pylons
[Tank_Pylon]
Mesh=t_tank_pylon
"""

AMMO = {
    "t_aim_a": "[General]\nType=Missile\nTargetType=AAW\nMass=80\nFOCDate=1965\n[Guidance]\nGuidanceType=1\n",
    "t_aim_b": "[General]\nType=Missile\nTargetType=AAW\nMass=85\nIOCDate=1978\nFOCDate=1982\n[Guidance]\nGuidanceType=1\n",
    "t_bomb": "[General]\nType=Bomb\nMass=227\n",
    "t_tank": "[General]\nType=Fueltank\nMass=100\nFuel=900\n",
    "t_pod": "[General]\nType=Container\nMass=120.9\n[Ammunition]\nAmmunition=t_rocket\nNumberOfAttachments=7\n",
    "t_rocket": "[General]\nType=AerialRocket\nMass=4\nFOCDate=1960\n",
}


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def make():
    """-> temp dir; sets up <tmp>/game/Sea Power_Data/StreamingAssets/... and usersettings.ini"""
    tmp = tempfile.mkdtemp(prefix="alm2test_")
    sa = os.path.join(tmp, "game", "Sea Power_Data", "StreamingAssets")
    base = os.path.join(sa, "original")
    write(base, "aircraft/t_plane.ini", AIRCRAFT)
    write(base, "aircraft/t_plane_squadrons.ini", "[Squadron1]\n")
    for n, t in AMMO.items():
        write(base, "ammunition/%s.ini" % n, t)
    write(base, "ammunition/t_shared.ini", "[General]\nType=Bomb\nMass=1\nFOCDate=1950\n")
    # ModA (first in the list = highest priority): replaces a file, extends another
    a = os.path.join(sa, "ModA")
    write(a, "_info.ini", "[Language_en]\nName=Mod A\n")
    write(a, "ammunition/t_shared.ini", "[General]\nType=Bomb\nMass=2\n")
    write(a, "patches/x.ini", "#!extend ammunition/t_bomb.ini\n[General]\nMass=250\n")
    write(a, "patches/y.ini", "#!prepend ammunition/t_bomb.ini\n[General]\nMass=999\nFOCDate=1955\n")
    write(a, "ammunition/t_copy.ini", "#!copy ammunition/t_tank.ini\n[General]\nMass=50\n")
    # ModB: lower priority, same file as ModA; workshop layout
    b = os.path.join(tmp, "workshop", "111")
    write(b, "ammunition/t_shared.ini", "[General]\nType=Bomb\nMass=3\n")
    write(b, "aircraft/t_modplane.ini", AIRCRAFT.replace("Strike,AirToAir,Recon", "Strike"))
    # disabled mod and the excluded ALM 1 folder
    write(os.path.join(sa, "ModOff"), "ammunition/t_shared.ini", "[General]\nMass=4\n")
    write(os.path.join(sa, "Aircraft Loadout Manager"), "ammunition/t_shared.ini", "[General]\nMass=5\n")
    us = os.path.join(tmp, "usersettings.ini")
    with open(us, "w") as fh:
        fh.write("[LoadOrder]\nMod1Directory=ModA,True,0\nMod2Directory=Aircraft Loadout Manager,True,0\n"
                 "Mod3Directory=111,True,111\nMod4Directory=ModOff,False,0\nMod5Directory=Gone,True,222\nNumberOfModFiles=5\n")
    return tmp


def configure(tmp):
    """Point alm2.config at the fixture tree; returns a function that restores it."""
    from alm2 import config
    old = {k: getattr(config, k) for k in ("GAME", "DATA", "SA", "WORKSHOP", "MNT", "USERSETTINGS", "BUILD", "CACHE", "PART_STORE_INFO",
                                           "ADDED_OPTIONS", "ADDITIONS")}
    config.GAME = os.path.join(tmp, "game")
    config.DATA = os.path.join(config.GAME, "Sea Power_Data")
    config.SA = os.path.join(config.DATA, "StreamingAssets")
    config.WORKSHOP = os.path.join(tmp, "workshop")
    config.MNT = os.path.join(tmp, "mnt")
    config.USERSETTINGS = os.path.join(tmp, "usersettings.ini")
    config.BUILD = os.path.join(tmp, "build")
    config.CACHE = os.path.join(config.BUILD, "cache")
    config.PART_STORE_INFO = os.path.join(tmp, "part_store_info.json")      # 3.7.20b: the fixture's own table (none)
    config.ADDED_OPTIONS = os.path.join(tmp, "added_options.json")          # 3.7.20c: the fixture's own table (none)
    config.ADDITIONS = os.path.join(tmp, "additions")                       # 2.0.3: the fixture's own ALM files (none)

    def restore():
        for k, v in old.items():
            setattr(config, k, v)
    return restore
