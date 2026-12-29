# ALM's own values, file by file

Only what ALM changed or added, with ALM's value. Everything else in these files comes from the original named above each block and is not shown.
Fields that ALM left out are not listed. These blocks are not complete weapon files. Overview, mods and authors: [README.md](README.md).

## alm_2-75in-ffar-m151

Started from `usn_hydra.ini` of Sea Power (the base game).

```ini
[General]
IOCDate=1965    ; added
FOCDate=1967    ; added
SecondaryTargetType=AAW    ; added
Mass=10
AmmoPoints=11.6

[WarheadData]
WarheadType=0
Power=3.1

[Guidance]
MaxVelocity=1250
```

## alm_9m14-malyutka

Started from `wp_9m14.ini` of [Cold war - Argentine Navy (euromod)](https://steamcommunity.com/sharedfiles/filedetails/?id=3544262397).

```ini
[General]
Mass=11    ; added
AmmoPoints=22    ; added
IOCDate=1975    ; added
FOCDate=1977    ; added

[Guidance]
MaxVelocity=233
MinLaunchRange=0.27
MaxLaunchRange=1.62
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=9m14-malyutka.obj
ResourcesMesh=9m14-malyutka
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=9m14-malyutka_mat.ini
NumberOfSubModels=0    ; added
```

## alm_9m17p

Started from `sov_mi8tv_9m17p.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
IOCDate=1972    ; added
FOCDate=1973    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=9m17p.obj
ResourcesMeshForLaunch=9m17p_carried
ResourcesMesh=9m17p
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=9m17p_mat.ini
NumberOfSubModels=0    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0086
```

## alm_238-l-tank-pol-mi2urn-tank-l

Started from `pol_mi2urn_tank_l.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
IOCDate=1967    ; added
FOCDate=1969    ; added

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=238-l-tank-pol-mi2urn-tank-l.obj
ResourcesMesh=238-l-tank-pol-mi2urn-tank-l
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=238-l-tank-pol-mi2urn-tank-l_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_238-l-tank-pol-mi2urn-tank-r

Started from `pol_mi2urn_tank_r.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
IOCDate=1967    ; added
FOCDate=1969    ; added

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=238-l-tank-pol-mi2urn-tank-r.obj
ResourcesMesh=238-l-tank-pol-mi2urn-tank-r
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=238-l-tank-pol-mi2urn-tank-r_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_250-kg-bomb

Started from `swe_ls_bomb250.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Volume=0.1024    ; added
FOCDate=1950    ; added
Mass=270
AmmoPoints=270
FrontalArea=0.1102
SideArea=0.5197
BottomArea=0.5197

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=swe_250kg_m50.obj
ResourcesMesh=swe_250kg_m50
ResourcesMaterialFolder=weapons/alm_bombs/
ResourcesMaterial=swe_250kg_m50_mat.ini
```

## alm_260-gal-overwing-tank_left

Started from `lgt_tank_260.ini` of [English Electric Lightning pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851695146).

```ini
[General]
Mass=100.0    ; added
IOCDate=1966    ; added
FOCDate=1968    ; added
FrontalArea=0.395
SideArea=3.08
BottomArea=3.08

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=260-gal-overwing-tank.obj
ResourcesMesh=260-gal-overwing-tank_left
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=260-gal-overwing-tank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_260-gal-overwing-tank_right

Started from `lgt_tank_260.ini` of [English Electric Lightning pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851695146).

```ini
[General]
Mass=100.0    ; added
IOCDate=1966    ; added
FOCDate=1968    ; added
FrontalArea=0.395
SideArea=3.08
BottomArea=3.08

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=260-gal-overwing-tank.obj
ResourcesMesh=260-gal-overwing-tank_right
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=260-gal-overwing-tank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_455-l-droptank-hun-tank-100

Started from `hun_tank_100.ini` of [Hawker Hunter pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3850089912).

```ini
[General]
Mass=69    ; added
IOCDate=1955    ; added
FOCDate=1957    ; added
FrontalArea=0.203
SideArea=1.39
BottomArea=1.39

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=455-l-droptank-hun-tank-100.obj
ResourcesMesh=455-l-droptank-hun-tank-100
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=455-l-droptank-hun-tank-100_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_500-kg-bomb

Started from `swe_ls_bomb500.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Volume=0.2198    ; added
FOCDate=1956    ; added
Mass=505
AmmoPoints=505
FrontalArea=0.1432
SideArea=0.8164
BottomArea=0.8163

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=swe_500kg_m56.obj
ResourcesMesh=swe_500kg_m56
ResourcesMaterialFolder=weapons/alm_bombs/
ResourcesMaterial=swe_500kg_m56_mat.ini
```

## alm_600-kg-bomb

Started from `swe_ls_bomb600.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Volume=0.2269    ; added
FOCDate=1950    ; added
Mass=610
AmmoPoints=610
FrontalArea=0.1634
SideArea=0.8207
BottomArea=0.8207

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=swe_600kg_m50.obj
ResourcesMesh=swe_600kg_m50
ResourcesMaterialFolder=weapons/alm_bombs/
ResourcesMaterial=swe_600kg_m50_mat.ini
```

## alm_645-l-droptank

Started from `spa_tank_170_f-104g.ini` of [Spanish Navy Mod (Cold War)](https://steamcommunity.com/sharedfiles/filedetails/?id=3630495619).

```ini
[General]
Mass=210    ; added
IOCDate=1965    ; added
FOCDate=1965    ; added
FrontalArea=0.41    ; added
SideArea=2.3    ; added
BottomArea=4.6    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1500-l-droptank.obj
ResourcesMesh=1500-l-droptank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1500-l-droptank_mat.ini
NumberOfSubModels=0    ; added
```

## alm_740-l-droptank

Started from `spa_tank_195_f-104g.ini` of [Spanish Navy Mod (Cold War)](https://steamcommunity.com/sharedfiles/filedetails/?id=3630495619).

```ini
[General]
Mass=162    ; added
IOCDate=1965    ; added
FOCDate=1965    ; added
FrontalArea=0.42    ; added
SideArea=2.2    ; added
BottomArea=4.6    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=740-l-droptank.obj
ResourcesMesh=740-l-droptank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=740-l-droptank_mat.ini
NumberOfSubModels=0    ; added
```

## alm_750-l-droptank

Started from `usn_sh60_tank.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=64.0    ; added
Fuel=371
IOCDate=1984    ; added
FOCDate=1986    ; added
FrontalArea=0.21    ; added
SideArea=1.27    ; added
BottomArea=1.3    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=seahawk-tank-120.obj
ResourcesMesh=seahawk-tank-120
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=seahawk-tank-120_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_800-l-droptank-j-8f-finish

Started from `plaaf_800l_fueltank_new.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=68.0    ; added
Fuel=639
IOCDate=1981    ; added
FOCDate=1983    ; added
FrontalArea=.28    ; added
SideArea=2.4    ; added
BottomArea=2.4    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=800-l-droptank-j-8.obj
ResourcesMesh=800-l-droptank-j-8
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=800-l-droptank-j-8_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_800-l-droptank-j-8i-finish

Started from `plaaf_800l_fueltank.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=68.0    ; added
Fuel=639
IOCDate=1981    ; added
FOCDate=1983    ; added
FrontalArea=.28    ; added
SideArea=2.4    ; added
BottomArea=2.4    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=800-l-droptank-j-8.obj
ResourcesMesh=800-l-droptank-j-8
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=800-l-droptank-j-8_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_800-l-droptank-plaaf-800l-fueltank-j-10

Started from `plaaf_800l_fueltank_j-10.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=68.0
Fuel=639
IOCDate=2003    ; added
FOCDate=2005    ; added
FrontalArea=0.28    ; added
SideArea=2.3    ; added
BottomArea=2.3    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=800-l-droptank-plaaf.obj
ResourcesMesh=800-l-droptank-plaaf
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=800-l-droptank-plaaf_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_851l

Started from `gre_tank_225.ini` of [Euromod-Greek Navy](https://steamcommunity.com/sharedfiles/filedetails/?id=3410241885).

```ini
[General]
Mass=58.0    ; added
Fuel=664
IOCDate=1956    ; added
FOCDate=1958    ; added
FrontalArea=.28    ; added
SideArea=2.3    ; added
BottomArea=2.3    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=f-84f-tank-230.obj
ResourcesMesh=f-84f-tank-230
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=f-84f-tank-230_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_871-l-droptank_left

Started from `usmc_tank_230_av-8b.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=90.0    ; added
Fuel=926
IOCDate=1983    ; added
FOCDate=1985    ; added
FrontalArea=0.36    ; added
SideArea=2.92    ; added
BottomArea=3.0    ; added

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aero-1d-av8b.obj
ResourcesMesh=aero-1d-av8b_left
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aero-1d-av8b_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_871-l-droptank_right

Started from `usmc_tank_230_av-8b.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=90.0    ; added
Fuel=926
IOCDate=1983    ; added
FOCDate=1985    ; added
FrontalArea=0.36    ; added
SideArea=2.92    ; added
BottomArea=3.0    ; added

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aero-1d-av8b.obj
ResourcesMesh=aero-1d-av8b_right
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aero-1d-av8b_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1045-l-droptank_left

Started from `hun_tank_230.ini` of [Hawker Hunter pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3850089912).

```ini
[General]
Mass=125.0    ; added
IOCDate=1960    ; added
FOCDate=1962    ; added
FrontalArea=0.32
SideArea=2.85
BottomArea=2.85

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1045-l-droptank.obj
ResourcesMesh=1045-l-droptank_left
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1045-l-droptank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1045-l-droptank_right

Started from `hun_tank_230.ini` of [Hawker Hunter pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3850089912).

```ini
[General]
Mass=125.0    ; added
IOCDate=1960    ; added
FOCDate=1962    ; added
FrontalArea=0.32
SideArea=2.85
BottomArea=2.85

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1045-l-droptank.obj
ResourcesMesh=1045-l-droptank_right
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1045-l-droptank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
HitShipExplosionClass=SmallShipHitExplosion    ; added
HitGroundExplosionClass=SmallGroundHitExplosions    ; added
HitDefaultExplosionClass=SmallGroundHitExplosions    ; added
HitWaterSplashClass=SmallWaterSplashes    ; added
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1100-l-droptank

Started from `mr_gripen_tank1100.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1996    ; added
FOCDate=1997    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1100-l-droptank.obj
ResourcesMesh=1100-l-droptank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1100-l-droptank_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1100l

Started from `gre_tank_300.ini` of [Euromod-Greek Navy](https://steamcommunity.com/sharedfiles/filedetails/?id=3410241885).

```ini
[General]
Mass=90.0    ; added
Fuel=926
IOCDate=1975    ; added
FOCDate=1977    ; added
FrontalArea=0.32    ; added
SideArea=2.90    ; added
BottomArea=2.90    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=hu16-tank-300.obj
ResourcesMesh=hu16-tank-300
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=hu16-tank-300_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1135-l-droptank-spa-av-8b-tank-left

Started from `spa_av-8b_tank_left.ini` of [Spanish Navy Mod (Modern)](https://steamcommunity.com/sharedfiles/filedetails/?id=3731208477).

```ini
[General]
Mass=90.0    ; added
IOCDate=1987    ; added
FOCDate=1988    ; added
FrontalArea=0.36    ; added
SideArea=2.92    ; added
BottomArea=3.0    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aero-1d-av8b.obj
ResourcesMesh=aero-1d-av8b_left
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aero-1d-av8b_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1135-l-droptank-spa-av-8b-tank-right

Started from `spa_av-8b_tank_right.ini` of [Spanish Navy Mod (Modern)](https://steamcommunity.com/sharedfiles/filedetails/?id=3731208477).

```ini
[General]
Mass=90.0    ; added
IOCDate=1987    ; added
FOCDate=1988    ; added
FrontalArea=0.36    ; added
SideArea=2.92    ; added
BottomArea=3.0    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aero-1d-av8b.obj
ResourcesMesh=aero-1d-av8b_right
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aero-1d-av8b_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1249-l-droptank

Started from `spa_f-18a_fueltank.ini` of [Spanish Navy Mod (Modern)](https://steamcommunity.com/sharedfiles/filedetails/?id=3731208477).

```ini
[General]
Mass=100    ; added
Fuel=1018
IOCDate=1986    ; added
FOCDate=1988    ; added
FrontalArea=0.4
SideArea=2.73
BottomArea=2.73

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=fpu-8a.obj
ResourcesMesh=fpu-8a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=fpu-8a_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1250-l-droptank

Started from `usn_fa-18_tank_330.ini` of Sea Power (the base game).

```ini
[General]
Mass=100    ; added
Fuel=1018
IOCDate=1980    ; added
FOCDate=1983    ; added
FrontalArea=0.4    ; added
SideArea=2.73    ; added
BottomArea=2.73    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=fpu-8a.obj
ResourcesMesh=fpu-8a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=fpu-8a_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1400l-fuel-tank

Started from `plaaf_1400l_fueltank.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=104.0    ; added
Fuel=1120
IOCDate=1995    ; added
FOCDate=1997    ; added
FrontalArea=.41    ; added
SideArea=3.5    ; added
BottomArea=3.5    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1400l-fuel-tank.obj
ResourcesMesh=1400l-fuel-tank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1400l-fuel-tank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1400l-fuel-tank_j-8f

Started from `plaaf_1400l_fueltank_new.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=104.0    ; added
Fuel=1120
IOCDate=1995    ; added
FOCDate=1997    ; added
FrontalArea=.41    ; added
SideArea=3.5    ; added
BottomArea=3.5    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1400l-fuel-tank.obj
ResourcesMesh=1400l-fuel-tank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1400l-fuel-tank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1500-l-droptank

Started from `am_f104_tank.ini` of [Italian Navy mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3505420313).

```ini
[General]
Mass=210    ; added
Fuel=1035
IOCDate=1963    ; added
FOCDate=1965    ; added
FrontalArea=0.41    ; added
SideArea=2.3    ; added
BottomArea=4.6    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1500-l-droptank.obj
ResourcesMesh=1500-l-droptank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=1500-l-droptank_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1600-l-droptank

Started from `plaaf_1600l_fueltank_j-10.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=130.0
Fuel=1360
IOCDate=2003    ; added
FOCDate=2005    ; added
FrontalArea=0.37    ; added
SideArea=3.5    ; added
BottomArea=3.5    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=1600-l-droptank.obj
ResourcesMesh=1600-l-droptank
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=1600-l-droptank_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1700l

Started from `gre_tank_450.ini` of [Euromod-Greek Navy](https://steamcommunity.com/sharedfiles/filedetails/?id=3410241885).

```ini
[General]
Mass=110
Fuel=1327
IOCDate=1957    ; added
FOCDate=1959    ; added
FrontalArea=.39    ; added
SideArea=4.0    ; added
BottomArea=4.0    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=f-84f-tank-450.obj
ResourcesMesh=f-84f-tank-450
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=f-84f-tank-450_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_1800-l-droptank

Started from `am_tornado_ids_tank.ini` of [Italian Navy mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3505420313).

```ini
[General]
Fuel=1200
IOCDate=1981    ; added
FOCDate=1983    ; added
FrontalArea=0.42    ; added
SideArea=3.4    ; added
BottomArea=3.6    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=tornado-tank-1500.obj
ResourcesMesh=1500-l-droptank
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=tornado-tank-1500_mat.ini
NumberOfSubModels=0    ; added
```

## alm_1817-l-droptank

Started from `rcaf_cf-18_tank_1820.ini` of [Euromod-Canadian Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3764140910).

```ini
[General]
Mass=141.0    ; added
Fuel=1481
IOCDate=1990    ; added
FOCDate=1992    ; added
FrontalArea=0.52
SideArea=3.47
BottomArea=3.47

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=fpu-12a.obj
ResourcesMesh=fpu-12a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=fpu-12a_mat.ini
NumberOfSubModels=0    ; added
```

## alm_2250-l-droptank

Started from `am_tornado_adv_tank.ini` of [Italian Navy mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3505420313).

```ini
[General]
Mass=200.0    ; added
IOCDate=1995    ; added
FOCDate=1997    ; added
FrontalArea=0.54    ; added
SideArea=4.5    ; added
BottomArea=4.5    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=tornado-tank-2250.obj
ResourcesMesh=tornado-tank-2250
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=tornado-tank-2250_mat.ini
NumberOfSubModels=0    ; added
```

## alm_adm-160b

Started from `usn_adm-160b.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=114
IOCDate=2009    ; added
FOCDate=2010    ; added
AmmoPoints=340

[Guidance]
MaxVelocity=602
MaxLaunchRange=500
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=adm-160b.obj
ResourcesMeshForLaunch=adm-160b_folded
ResourcesMesh=adm-160b
ResourcesMeshSwitchTime=1
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=adm-160b_mat.ini

[Particles]
BoosterEffectPosition=0,-0.00071,-0.0175
InFlightEffectPosition=0,-0.00071,-0.0175

[col_main]
Position=0,0,0.0035
```

## alm_aero-1d

Started from `usn_tank_aero1d.ini` of [Skyhawk Emporium - A-4s "R" Us](https://steamcommunity.com/sharedfiles/filedetails/?id=3802137932).

```ini
[General]
Mass=90.0    ; added
Fuel=926
IOCDate=1956    ; added
FOCDate=1958    ; added
FrontalArea=0.36    ; added
SideArea=2.92    ; added
BottomArea=3.1    ; added

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aero-1d.obj
ResourcesMesh=aero-1d
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aero-1d_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_aero-1d-centerline

Started from `usn_tank_aero1d.ini` of [Skyhawk Emporium - A-4s "R" Us](https://steamcommunity.com/sharedfiles/filedetails/?id=3802137932).

```ini
[General]
Mass=84    ; added
Fuel=926
IOCDate=1956    ; added
FOCDate=1958    ; added
FrontalArea=0.36    ; added
SideArea=2.92    ; added
BottomArea=2.92    ; added

[Guidance]
CircularErrorRadius=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aero-1d.obj
ResourcesMesh=aero-1d_centerline
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aero-1d_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_agm-114a

Started from `usa_agm-114b_zz.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=1986    ; added

[Guidance]
MaxVelocity=860
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114a_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114b

Started from `usa_agm-114b_zz.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=1986    ; added

[Guidance]
MaxVelocity=860
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114a_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114c

Started from `usa_agm-114b_zz.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=1988    ; added

[Guidance]
MaxVelocity=860
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114a_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114f

Started from `usa_agm-114b_zz.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=49
AmmoPoints=125
FOCDate=1990    ; added

[WarheadData]
Power=9

[Guidance]
MaxVelocity=860
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-114f.obj
ResourcesMesh=agm-114f
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114f_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114f_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114f_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114k

Started from `usa_agm-114k_hh.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=1994    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114k_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114k-2

Started from `usa_agm-114k_hh.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=2002    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114k_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114k-2a

Started from `usa_agm-114k_hh.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=2007    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114k_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114l

Started from `usa_agm-114l_mm.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
FOCDate=1998    ; added

[Guidance]
MaxVelocity=860
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-114l.obj
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114m

Started from `usa_agm-114m_bf.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=49
FOCDate=2000    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114n_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114m_spa

Started from `spa_agm-114m.ini` of [Spanish Navy Mod (Modern)](https://steamcommunity.com/sharedfiles/filedetails/?id=3731208477).

```ini
[Guidance]
MaxLaunchRange=4.32

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-114_spa.obj
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-114n_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,-0.0013,-0.0147
SustainerEffectPosition=0,-0.0013,-0.0147
InFlightEffectPosition=0,-0.0013,-0.0147
```

## alm_agm-114n

Started from `usa_agm-114m_bf.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=49
FOCDate=2005    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114n_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114n-5

Started from `usa_agm-114m_bf.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=49
FOCDate=2008    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114n_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114p

Started from `usa_agm-114k_hh.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=46
FOCDate=2007    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
MaxLaunchAltitude=25000
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114k_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114r

Started from `usa_agm-114r_mp.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=50
FOCDate=2012    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114r_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-114r2

Started from `usa_agm-114r2_hob.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=50
FOCDate=2015    ; added

[Guidance]
MaxVelocity=860
MaxLaunchRange=4.32
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=agm-114
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-114r_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=agm-114_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=agm-114_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0099
InFlightEffectPosition=0,0,-0.0099
```

## alm_agm-142e

Started from `raaf_agm-142e.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
IOCDate=2004    ; added
FOCDate=2008    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-142e.obj
ResourcesMesh=agm-142e
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=agm-142e_mat.ini
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0.00222,-0.02786
InFlightEffectPosition=0,0.00222,-0.02786
SustainerEffectPosition=0,0.00222,-0.02786

[col_main]
Position=0,0,0.00516
Scale=0.005,0.005,0.0719
```

## alm_agm-154a

Started from `usn_agm-154c.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
LandAttackCapability=All
Mass=484
AmmoPoints=950
FOCDate=1999

[WarheadData]
WarheadType=4
Power=16
ImpactSize=115
Penetration=Minor
BombletsEjectAltitude=300    ; added

[Guidance]
GuidanceType=0
InertialGuidance=False
TerminalApproachDist=0.5
MaxLaunchRange=65
CircularErrorRadius=15    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm_154a_low_states.obj
ResourcesMesh=agm_154a
ResourcesMeshForLaunch=agm_154a_folded
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm_154a_mat.ini
```

## alm_agm-154b

Started from `usn_agm-154c.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
LandAttackCapability=All
Mass=484
AmmoPoints=1600
FOCDate=2002

[WarheadData]
WarheadType=4
Power=20
ImpactSize=125
Penetration=Minor
BombletsEjectAltitude=300    ; added

[Guidance]
GuidanceType=0
InertialGuidance=False
TerminalApproachDist=0.5
MaxLaunchRange=65
CircularErrorRadius=15    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm_154a_low_states.obj
ResourcesMesh=agm_154a
ResourcesMeshForLaunch=agm_154a_folded
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm_154a_mat.ini
```

## alm_agm-154c

Started from `usn_agm-154c.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=484
IOCDate=2005    ; added
FOCDate=2007

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm_154c_low_states.obj
ResourcesMesh=agm_154c
ResourcesMeshForLaunch=agm_154c_folded
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm_154c_mat.ini
```

## alm_agm-154c-1

Started from `usn_agm-154c-1.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=484

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm_154c_low_states.obj
ResourcesMesh=agm_154c
ResourcesMeshForLaunch=agm_154c_folded
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm_154c_mat.ini
```

## alm_agm-158a

Started from `raaf_agm-158a.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=1021
FOCDate=2003    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-158.obj
ResourcesMesh=agm-158
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-158_mat.ini
ResourcesMeshForLaunch=agm-158_folded
ResourcesMeshCanister=agm-158_folded    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0335
```

## alm_agm-158b

Started from `usn_agm-158b-2.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=1112
FOCDate=2014    ; added

[Guidance]
MaxLaunchRange=539.96
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-158.obj
ResourcesMesh=agm-158
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-158_mat.ini
ResourcesMeshForLaunch=agm-158_folded
ResourcesMeshCanister=agm-158_folded    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0335
```

## alm_agm-158b-2

Started from `usn_agm-158b-2.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=1112
FOCDate=2024    ; added

[Guidance]
MaxLaunchRange=539.96
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-158.obj
ResourcesMesh=agm-158
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-158_mat.ini
ResourcesMeshForLaunch=agm-158_folded
ResourcesMeshCanister=agm-158_folded    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0335
```

## alm_agm-158c

Started from `usn_agm-158c-3.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=1200
FOCDate=2018    ; added

[Guidance]
MaxLaunchRange=200
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-158c.obj
ResourcesMesh=agm-158c
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-158c_mat.ini
ResourcesMeshForLaunch=agm-158c_folded
ResourcesMeshCanister=agm-158c_folded    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0335
```

## alm_agm-158c-1

Started from `usn_agm-158c-3.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=1200
FOCDate=2023    ; added

[Guidance]
MaxLaunchRange=200
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-158c.obj
ResourcesMesh=agm-158c
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-158c_mat.ini
ResourcesMeshForLaunch=agm-158c_folded
ResourcesMeshCanister=agm-158c_folded    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0335
```

## alm_agm-158c-3

Started from `usn_agm-158c-3.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=1200
FOCDate=2027    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=agm-158c.obj
ResourcesMesh=agm-158c
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=agm-158c_mat.ini
ResourcesMeshForLaunch=agm-158c_folded
ResourcesMeshCanister=agm-158c_folded    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0335
```

## alm_aim-4c

Started from `swe_rb28.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=62
IOCDate=1957
FOCDate=1959

[Guidance]
MaxVelocity=1984.5
MaxLaunchRange=5.24

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim-4c.obj
ResourcesMesh=aim-4c
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim-4c_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=aim-4c_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=aim-4c_dome_mat.ini    ; added

[col_main]
Scale=0.0024,0.0024,0.0299
```

## alm_aim-4c_f-101b

Started from `usaf_aim-4c.ini` of [Cold War US Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3853562906).

```ini
[General]
Mass=62
IOCDate=1957

[Guidance]
MaxVelocity=1984.5
MaxLaunchRange=5.24

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim-4c.obj
ResourcesMesh=aim-4c
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim-4c_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=aim-4c_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=aim-4c_dome_mat.ini    ; added

[col_main]
Scale=0.0024,0.0024,0.0299
```

## alm_aim-26b

Started from `swe_rb27.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=117
IOCDate=1962
FOCDate=1964

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim-26b.obj
ResourcesMesh=aim-26b
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim-26b_mat.ini

[col_main]
Scale=0.0043,0.0043,0.0323
```

## alm_aim-92

Started from `usa_aim-92.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
FOCDate=1990    ; added
IOCDate=1987    ; added
Mass=11

[WarheadData]
Power=12.5

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=aim-92_flight
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aim-92_mat.ini
ResourcesMeshForLaunch=aim-92_carried
NumberOfSubModels=1    ; added
SubModel1=Glass    ; added

[Glass]
Mesh=aim-92_glass    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=aim-92_glass_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.009598
InFlightEffectPosition=0,0,-0.009598
```

## alm_aim-120a

Started from `usn_aim-120a.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=158
FOCDate=1991    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_120ab.obj
ResourcesMesh=aim_120ab
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aim_120a_mat.ini
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,0,-0.018
InFlightEffectPosition=0,0,-0.018
```

## alm_aim-120b

Started from `usn_aim-120b.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=158
FOCDate=1994    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_120ab.obj
ResourcesMesh=aim_120ab
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim_120b_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.018
InFlightEffectPosition=0,0,-0.018
SustainerEffectPosition=0,0,-0.018
```

## alm_aim-120c7

Started from `usn_aim-120c7.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=162
FOCDate=2006    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_120c.obj
ResourcesMesh=aim_120c
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim_120c7_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.018
InFlightEffectPosition=0,0,-0.018
```

## alm_aim-120c-5

Started from `usn_aim-120c5.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
Mass=162
FOCDate=2000    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_120c.obj
ResourcesMesh=aim_120c
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aim_120c5_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.018
InFlightEffectPosition=0,0,-0.018
SustainerEffectPosition=0,0,-0.018
```

## alm_aim-120d

Started from `usn_aim-120d.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=163
FOCDate=2015    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_120d.obj
ResourcesMesh=aim_120d
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim_120d_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.018
InFlightEffectPosition=0,0,-0.018
```

## alm_aim-120d3

Started from `usn_aim-120d3.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=163
FOCDate=2024    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_120d.obj
ResourcesMesh=aim_120d
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=aim_120d3_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.018
SustainerEffectPosition=0,0,-0.018
InFlightEffectPosition=0,0,-0.018
```

## alm_aim-132

Started from `raf_aim-132.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
IOCDate=2002    ; added
FOCDate=2004    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=aim-132_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=aim-132_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0214
InFlightEffectPosition=0,0,-0.0214
```

## alm_aim-174b

Started from `usn_aim-174b.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
FOCDate=2024    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aim_174b_low.obj
ResourcesMesh=aim_174b
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aim_174b_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0325
InFlightEffectPosition=0,0,-0.0325
SustainerEffectPosition=0,0,-0.0325

[col_main]
Position=0,0,0.0053
Scale=0.005,0.005,0.075
```

## alm_aj-168

Started from `tsr_martel_aj168.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
IOCDate=1972    ; added
FOCDate=1974

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=aj-168.obj
ResourcesMeshForLaunch=aj-168_carried
ResourcesMeshSwitchTime=0.5
ResourcesMesh=aj-168
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=aj-168_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=aj-168_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=aj-168_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0209
InFlightEffectPosition=0,0,-0.0209
SustainerEffectPosition=0,0,-0.0209

[col_main]
Position=0,0,0.0071
Scale=0.006,0.006,0.0584
```

## alm_akan-m-55

Started from `mr_viggen_akan55.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1970    ; added
FOCDate=1972    ; added

[WeaponSystem1]
MountPosition=0,0.000744,0.029167

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=akan-m-55.obj
ResourcesMesh=akan-m-55
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=akan-m-55_mat.ini
```

## alm_akf-98a

Started from `plaaf_akf-98a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2022    ; added
FOCDate=2024    ; added

[Guidance]
LaunchReliability=0.99

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=akf-98a.obj
ResourcesMeshForLaunch=akf-98a_carried
ResourcesMesh=akf-98a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=akf-98a_mat.ini
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,-0.0004,-0.0267
InFlightEffectPosition=0,-0.0004,-0.0267
```

## alm_an-ale-38-an-ale-41

Started from `swe_lp_pod_box3.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=93
IOCDate=1972    ; added
FOCDate=1974    ; added

[WeaponSystem1]
MountPosition=0,0.000000,-0.024926    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=an-ale-38.obj
ResourcesMesh=an-ale-38
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=an-ale-38_mat.ini
```

## alm_an-ale-43

Started from `swe_lp_pod_box3.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=0
FrontalArea=0.18
SideArea=1.43
BottomArea=1.42
IOCDate=1971    ; added
FOCDate=1973    ; added

[WeaponSystem1]
MountPosition=0,-0.003333,-0.024315    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ale43_pod.obj
ResourcesMesh=ale43_pod
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ale43_pod_mat.ini
```

## alm_an-alq-131

Started from `usaf_alq-131v2+.ini` of [Euromod - Modern Royal Australian Navy Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3820759806).

```ini
[General]
IOCDate=1986    ; added
FOCDate=1988    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=an-alq-131.obj
ResourcesMesh=an-alq-131
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=an-alq-131_mat.ini
```

## alm_as-37

Started from `tsr_martel_as37.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
IOCDate=1972
FOCDate=1974

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=as-37.obj
ResourcesMeshForLaunch=as-37_carried
ResourcesMeshSwitchTime=0.05
ResourcesMesh=as-37
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=as-37_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0209
InFlightEffectPosition=0,0,-0.0209
SustainerEffectPosition=0,0,-0.0209

[col_main]
Position=0,0,0.0091
Scale=0.006,0.006,0.0625
```

## alm_b-13l

Started from `sov_il102_b13l.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
IOCDate=1983    ; added
FOCDate=1985    ; added

[Ammunition]
AttachmentPosition1=-0.001055,0.001452,0.001771
AttachmentPosition2=0.001055,0.001452,0.001771
AttachmentPosition3=-0.001708,-0.000555,0.001771
AttachmentPosition4=0.001708,-0.000555,0.001771
AttachmentPosition5=0.000000,-0.001796,0.001771

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=b-13l.obj
ResourcesMesh=b-13l
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=b-13l_mat.ini
```

## alm_bk-90

Started from `mr_viggen_bk90.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=605
IOCDate=1997    ; added
FOCDate=1999

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=bk-90.obj
ResourcesMesh=bk-90
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=bk-90_mat.ini

[col_main]
Position=0,0,0.0018
Scale=0.0097,0.0045,0.0521
```

## alm_bk-90_gripen

Started from `mr_gripen_bk90.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=605
IOCDate=1997    ; added
FOCDate=1999    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=bk-90.obj
ResourcesMesh=bk-90
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=bk-90_gripen_mat.ini

[col_main]
Position=0,0,0.0018
Scale=0.0097,0.0045,0.0521
```

## alm_box-3_left

Started from `swe_lp_pod_box3.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1966    ; added
FOCDate=1968    ; added

[WeaponSystem1]
MountPosition=0,-0.007932,-0.019226    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=box-3.obj
ResourcesMesh=box-3_left
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=box-3_mat.ini
```

## alm_box-3_right

Started from `swe_lp_pod_box3.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1966    ; added
FOCDate=1968    ; added

[WeaponSystem1]
MountPosition=0,-0.007932,-0.019226    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=box-3.obj
ResourcesMesh=box-3_right
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=box-3_mat.ini
```

## alm_boz-chaff-pod_left

Started from `am_boz.ini` of [Italian Navy mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3505420313).

```ini
[General]
IOCDate=1982    ; added
FOCDate=1984    ; added

[WeaponSystem1]
MountPosition=-0.000417,0.000789,-0.026190    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=boz-102.obj
ResourcesMesh=boz-102_left
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=boz-102_mat.ini
```

## alm_boz-chaff-pod_right

Started from `am_boz.ini` of [Italian Navy mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3505420313).

```ini
[General]
IOCDate=1982    ; added
FOCDate=1984    ; added

[WeaponSystem1]
MountPosition=0.000417,0.000789,-0.026190    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=boz-102.obj
ResourcesMesh=boz-102_right
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=boz-102_mat.ini
```

## alm_brimstone

Started from `mr_gripen_brimstone.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=49
FOCDate=2005    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=brimstone.obj
ResourcesMaterialFolder=weapons/alm_missiles/

[Particles]
BoosterEffectPosition=0,0,-0.0134
SustainerEffectPosition=0,0,-0.0134

[col_main]
Scale=0.0026,0.0026,0.0268
```

## alm_cal_7-62mm

Started from `usn_cal_05in.ini` of Sea Power (the base game).

```ini
[General]
Mass=0.025
AmmoPoints=0.025

[Physics]
MuzzleVelocity=838
MaxRange=1000

[WarheadData]
Power=0.03
```

## alm_cj-20

Started from `plaaf_cj-20.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2014    ; added
IOCDate=2012    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=cj-20_flight
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=cj-20_mat.ini
ResourcesMeshForLaunch=cj-20_carried
NumberOfSubModels=0    ; added

[Particles]
InFlightEffectPosition=0,0,-0.050268

[col_main]
Scale=0.0089,0.0089,0.1087
```

## alm_cldp-variant-not-stated

Started from `am_cldp.ini` of [Italian Navy mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3505420313).

```ini
[General]
Mass=298
IOCDate=1993    ; added
FOCDate=1995    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=cldp
ResourcesMaterialFolder=weapons/alm_missiles/
```

## alm_derby

Started from `is_derby.ini` of [Euromod - Modern Armada de Chile](https://steamcommunity.com/sharedfiles/filedetails/?id=3776730617).

```ini
[General]
FOCDate=2001    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=derby_low.obj
ResourcesMesh=derby
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=derby_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0171
InFlightEffectPosition=0,0,-0.0171

[col_main]
Position=0,0,0.0022
Scale=0.005,0.005,0.054
```

## alm_f-18-fuel-tanks

Started from `usn_tank_370_f-18.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=100    ; added
Fuel=1018
IOCDate=1980    ; added
FOCDate=1983    ; added
FrontalArea=0.4    ; added
SideArea=2.73    ; added
BottomArea=2.73    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=fpu-8a.obj
ResourcesMesh=fpu-8a
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=fpu-8a_mat.ini
NumberOfSubModels=0    ; added

[Particles]
ExplosionOverwaterSplashClass=SmallWaterSplashes    ; added
```

## alm_f-a-18e-f-center-mount-tank

Started from `usn_tank_1200_f-18.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=173    ; added
Fuel=1481
IOCDate=1999    ; added
FOCDate=2001    ; added
FrontalArea=0.52
SideArea=3.47
BottomArea=3.47

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=fpu-12a.obj
ResourcesMesh=fpu-12a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=fpu-12a_mat.ini
NumberOfSubModels=0    ; added
```

## alm_f-a-18e-f-fuel-tank

Started from `usn_tank_610_f-18.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=173    ; added
Fuel=1481
IOCDate=1999    ; added
FOCDate=2001    ; added
FrontalArea=0.52    ; added
SideArea=3.47    ; added
BottomArea=3.47    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=fpu-12a.obj
ResourcesMesh=fpu-12a
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=fpu-12a_mat.ini
NumberOfSubModels=0    ; added
```

## alm_firestreak

Started from `lgt_firestreak.ini` of [English Electric Lightning pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851695146).

```ini
[General]
FOCDate=1960

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=firestreak.obj
ResourcesMeshForLaunch=firestreak    ; added
ResourcesMesh=firestreak_open
ResourcesMeshSwitchTime=0.1    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=firestreak_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=firestreak_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=firestreak_dome_mat.ini    ; added

[col_main]
Scale=0.0035,0.0035,0.0475
```

## alm_gau-12-u

Started from `usmc_25mm_gunpod.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
IOCDate=1985    ; added
FOCDate=1987    ; added

[WeaponSystem1]
MountPosition=-0.008363,-0.001161,0.019033

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gau-12.obj
ResourcesMesh=gau-12
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gau-12_mat.ini
NumberOfSubModels=0    ; added
```

## alm_gau-22-a

Started from `usn_f-35_gun_pod.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
IOCDate=2018    ; added
FOCDate=2020    ; added

[WeaponSystem1]
MountPosition=0,-0.006399,-0.001949

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gau-22.obj
ResourcesMesh=gau-22
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gau-22_mat.ini
NumberOfSubModels=0    ; added
```

## alm_gbu-31-v-1

Started from `usn_gbu-31v1.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=926
IOCDate=1998    ; added
FOCDate=2001    ; added

[WarheadData]
Power=62.1

[Guidance]
MaxLaunchRange=13.03
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-31_mk84.obj
ResourcesMesh=gbu-31v1
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gbu-31v1_mat.ini

[col_main]
Scale=0.005,0.005,0.0577
```

## alm_gbu-31-v-2-b

Started from `usn_gbu-31v1.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=926
IOCDate=1999    ; added
FOCDate=2001    ; added

[WarheadData]
Power=62.1

[Guidance]
MaxLaunchRange=13.03
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-31_mk84.obj
ResourcesMesh=gbu-31v2
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gbu-31v2_mat.ini

[col_main]
Scale=0.005,0.005,0.0577
```

## alm_gbu-31-v-3-b

Started from `usn_gbu-31v4.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=962
IOCDate=1999    ; added
FOCDate=2001    ; added

[WarheadData]
Power=46.7

[Guidance]
MaxLaunchRange=13.03
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-31_blu109.obj
ResourcesMesh=gbu-31v3
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=gbu-31v3_mat.ini
NumberOfSubModels=0    ; added

[col_main]
Scale=0.005,0.005,0.0562
```

## alm_gbu-31-v-4

Started from `usn_gbu-31v4.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=962
IOCDate=1999    ; added
FOCDate=2001    ; added

[WarheadData]
Power=46.7

[Guidance]
MaxLaunchRange=13.03
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-31_blu109.obj
ResourcesMesh=gbu-31v4
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=gbu-31v4_mat.ini
NumberOfSubModels=0    ; added

[col_main]
Scale=0.005,0.005,0.0562
```

## alm_gbu-32-v-2

Started from `usn_gbu-32v2.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=461
IOCDate=2002    ; added
FOCDate=2004    ; added

[WarheadData]
Power=42.6

[Guidance]
MaxLaunchRange=13.03
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=gbu-32
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=gbu-32_mat.ini
NumberOfSubModels=0    ; added

[col_main]
Scale=0.005,0.005,0.0442
```

## alm_gbu-39

Started from `usn_gbu-39.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=129
IOCDate=2006    ; added
FOCDate=2008    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-39.obj
ResourcesMeshForLaunch=gbu-39_folded
ResourcesMesh=gbu-39
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gbu-39_mat.ini

[col_main]
Position=0,0,-0.0007
Scale=0.0028,0.0028,0.0267
```

## alm_gbu-39_swe

Started from `usn_gbu-39.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=129
IOCDate=2016    ; added
FOCDate=2018    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-39.obj
ResourcesMeshForLaunch=gbu-39_folded
ResourcesMesh=gbu-39
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gbu-39_mat.ini

[col_main]
Position=0,0,-0.0007
Scale=0.0028,0.0028,0.0267
```

## alm_gbu-49

Started from `mr_gripen_gbu49.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=2007    ; added
FOCDate=2009    ; added

[Guidance]
LaunchReliability=0.97    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=gbu-49.obj
ResourcesMeshForLaunch=gbu-49_folded
ResourcesMesh=gbu-49
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=gbu-49_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=gbu-49_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=gbu-49_dome_mat.ini    ; added
```

## alm_gbu-53

Started from `usn_gbu-53.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=95
IOCDate=2020    ; added
FOCDate=2022    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMeshForLaunch=gbu-53_folded
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=gbu-53_mat.ini
SubModel1=Dome

[Dome]
Mesh=gbu-53_dome    ; added
Type=afterburner    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=gbu-53_dome_mat.ini    ; added

[col_main]
Scale=0.003,0.003,0.0262
```

## alm_hvar_m34

Started from `gre_hvar.ini` of [Euromod-Greek Navy](https://steamcommunity.com/sharedfiles/filedetails/?id=3410241885).

```ini
[General]
Mass=63
IOCDate=1952    ; added
FOCDate=1953    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_rockets/
ResourcesRoot=hvar_m34.obj
ResourcesMesh=hvar_m34_lower
AlmUpperMesh=hvar_m34_upper    ; added
ResourcesMaterialFolder=weapons/alm_rockets/
ResourcesMaterial=hvar_m34_mat.ini
```

## alm_iris-t

Started from `spa_iris-t.ini` of [Spanish Navy Mod (Modern)](https://steamcommunity.com/sharedfiles/filedetails/?id=3731208477).

```ini
[General]
Mass=88

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=iris-t.obj
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=iris-t_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=iris-t_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=iris-t_dome_mat.ini    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0218
SustainerEffectPosition=0,0,-0.0212

[col_main]
Scale=0.005,0.005,0.0437
```

## alm_iris-t_rb98

Started from `spa_iris-t.ini` of [Spanish Navy Mod (Modern)](https://steamcommunity.com/sharedfiles/filedetails/?id=3731208477).

```ini
[General]
Mass=88
IOCDate=2009
FOCDate=2011

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=iris-t.obj
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=iris-t_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=iris-t_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=iris-t_dome_mat.ini    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0218
SustainerEffectPosition=0,0,-0.0212

[col_main]
Scale=0.005,0.005,0.0437
```

## alm_jsm

Started from `usn_jsm.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
IOCDate=2025    ; added
FOCDate=2027    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMeshForLaunch=jsm_folded
ResourcesMaterialFolder=weapons/alm_missiles/    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0307
InFlightEffectPosition=0,0,-0.0307

[col_main]
Position=0,0,0.006
```

## alm_jsm-land

Started from `usn_jsm_land.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
IOCDate=2025    ; added
FOCDate=2027    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMeshForLaunch=jsm_folded
ResourcesMaterialFolder=weapons/alm_missiles/    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0307
InFlightEffectPosition=0,0,-0.0307

[col_main]
Position=0,0,0.006
```

## alm_kab-1500kr

Started from `su_kab-1500kr.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
IOCDate=1996    ; added
FOCDate=1998

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kab-1500kr.obj
ResourcesMeshForLaunch=kab-1500kr_folded
ResourcesMesh=kab-1500kr
ResourcesMeshSwitchTime=0.5
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kab-1500kr_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=kab-1500kr_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=kab-1500kr_dome_mat.ini    ; added
```

## alm_kd-63

Started from `plaaf_kd-63.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2004    ; added
FOCDate=2006    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=1
SubModel1=Window    ; added

[Window]
Mesh=kd-63_window    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=kd-63_window_mat.ini    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0552
```

## alm_kd-63b

Started from `plaaf_kd-63b.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2013    ; added
FOCDate=2015    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0552
```

## alm_kd-63c

Started from `plaaf_kd-63c.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2024    ; added
FOCDate=2026    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kd-63_mat.ini

[Particles]
InFlightEffectPosition=0,0,-0.0552
```

## alm_kd-88

Started from `plaaf_kd-88.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2006    ; added
FOCDate=2008    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=kd-88_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=kd-88_dome_mat.ini    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0302

[col_main]
Position=0,0,0.0048
Scale=0.0054,0.0054,0.0699
```

## alm_kd-88-data-link-pod

Started from `plaaf_kd-88_pod.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2006    ; added
FOCDate=2008    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kd-88-data-link-pod.obj
ResourcesMesh=kd-88-data-link-pod
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=kd-88-data-link-pod_mat.ini
```

## alm_kd-88a

Started from `plaaf_kd-88a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2017    ; added
FOCDate=2019    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=kd-88a
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kd-88_mat.ini

[Particles]
InFlightEffectPosition=0,0,-0.0302

[col_main]
Position=0,0,0.0048
Scale=0.0054,0.0054,0.0699
```

## alm_kepd-350

Started from `mr_gripen_kepd350.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=2005    ; added
FOCDate=2007    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kepd-350.obj
ResourcesMeshForLaunch=kepd-350_folded
ResourcesMesh=kepd-350
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=kepd-350_mat.ini
NumberOfSubModels=0    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0364
```

## alm_kh-31a

Started from `su_as-17.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
FOCDate=1989

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-31a.obj
ResourcesMesh=kh-31a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=kh-31a_mat.ini
ResourcesMeshForLaunch=kh-31a_carried    ; added
ResourcesMeshCanister=kh-31a_carried    ; added
ResourcesMeshSwitchTime=3    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0352
InFlightEffectPosition=0,0,-0.0352
```

## alm_kh-31m

Started from `su_as-17.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
Mass=715
IOCDate=2015    ; added
FOCDate=2017

[WarheadData]
Power=28

[Guidance]
MaxLaunchRange=86

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-31m.obj
ResourcesMesh=kh-31m
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=kh-31m_mat.ini
ResourcesMeshForLaunch=kh-31m_carried    ; added
ResourcesMeshCanister=kh-31m_carried    ; added
ResourcesMeshSwitchTime=3    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0407
InFlightEffectPosition=0,0,-0.0347
```

## alm_kh-31p

Started from `su_as-17a.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
FOCDate=1988

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-31p.obj
ResourcesMesh=kh-31p
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=kh-31p_mat.ini
ResourcesMeshForLaunch=kh-31p_carried    ; added
ResourcesMeshCanister=kh-31p_carried    ; added
ResourcesMeshSwitchTime=3    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0352
InFlightEffectPosition=0,0,-0.0352
```

## alm_kh-35

Started from `su_as-20.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-35_bay.obj
ResourcesMesh=kh-35
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kh-35_mat.ini
ResourcesMeshForLaunch=kh-35_folded
ResourcesMeshCanister=kh-35_folded

[Particles]
BoosterEffectPosition=0,0.0003,-0.0322
InFlightEffectPosition=0,0.0003,-0.0322
```

## alm_kh-35_low

Started from `su_as-20.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-35_low.obj
ResourcesMesh=kh-35
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kh-35_mat.ini
ResourcesMeshForLaunch=kh-35_folded
ResourcesMeshCanister=kh-35_folded

[Particles]
BoosterEffectPosition=0,-0.0008,-0.0322
InFlightEffectPosition=0,-0.0008,-0.0322
```

## alm_kh-35u

Started from `su_kh-35.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
Mass=550

[Guidance]
MaxLaunchRange=140.0

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-35u_low.obj
ResourcesMesh=kh-35u
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kh-35u_mat.ini
ResourcesMeshForLaunch=kh-35u_folded
ResourcesMeshCanister=kh-35u_folded

[Particles]
BoosterEffectPosition=0,-0.0009,-0.0322
InFlightEffectPosition=0,-0.0009,-0.0322
```

## alm_kh-38ma

Started from `su_kh-38.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
IOCDate=2020    ; added
FOCDate=2022

[Guidance]
MinLaunchRange=1.6
MaxLaunchRange=37.8
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-38.obj
ResourcesMeshForLaunch=kh-38ma_carried
ResourcesMeshSwitchTime=0.05
ResourcesMesh=kh-38ma
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kh-38_mat.ini
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0199
InFlightEffectPosition=0,0,-0.0199

[col_main]
Position=0,0,0.0112
Scale=0.005,0.005,0.0622
```

## alm_kh-38ml

Started from `su_kh-38.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
IOCDate=2015    ; added
FOCDate=2017

[Guidance]
GuidanceType=5
MinLaunchRange=1.6
MaxLaunchRange=37.8
LaunchReliability=0.95
SeekerGain=0
SeekerFOV=30
SeekerActiveRange=0
SeekerPassiveRange=5.5

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-38.obj
ResourcesMeshForLaunch=kh-38ml_carried
ResourcesMeshSwitchTime=0.05
ResourcesMesh=kh-38ml
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kh-38_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=kh-38ml_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=kh-38ml_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0199
InFlightEffectPosition=0,0,-0.0199

[col_main]
Position=0,0,0.0109
Scale=0.005,0.005,0.0615
```

## alm_kh-41

Started from `wp_as-27.ini` of [Ulyanovsk](https://steamcommunity.com/sharedfiles/filedetails/?id=3835497237).

```ini
[General]
FOCDate=1994    ; added
IOCDate=1992    ; added

[Guidance]
LaunchReliability=0.96

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=kh-41.obj
ResourcesMesh=kh-41_flight
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=kh-41_mat.ini
ResourcesMeshForLaunch=kh-41_carried
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0,-0.068229
InFlightEffectPosition=0,0,-0.068229
```

## alm_ks-1-komet

Started from `sov_tu4ks_ks1.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ks-1-komet.obj
ResourcesMesh=ks-1-komet
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ks-1-komet_mat.ini
NumberOfSubModels=0    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0603

[col_main]
Position=0,0,-0.0122
Scale=0.017857,0.017857,0.1242
```

## alm_ld-8a

Started from `plaaf_ld-8a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2026    ; added
IOCDate=2024    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ld-8a.obj
ResourcesMesh=ld-8a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ld-8a_mat.ini
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,0,-0.016845
InFlightEffectPosition=0,0,-0.016845
```

## alm_lp_rb04c_left

Started from `swe_lp_rb04c.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[Ammunition]
Ammunition=alm_rb-04c
AttachmentPosition1=0,-0.0081250,0.0155804

[Models]
ResourcesFolder=weapons/alm_launchers/
ResourcesRoot=balk_g_left.obj
ResourcesMesh=balk_g_left
ResourcesMaterialFolder=weapons/alm_launchers/
ResourcesMaterial=balk_g_left_mat.ini
```

## alm_lp_rb04c_right

Started from `swe_lp_rb04c.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[Ammunition]
Ammunition=alm_rb-04c
AttachmentPosition1=0,-0.0081250,0.0155804

[Models]
ResourcesFolder=weapons/alm_launchers/
ResourcesRoot=balk_g_right.obj
ResourcesMesh=balk_g_right
ResourcesMaterialFolder=weapons/alm_launchers/
ResourcesMaterial=balk_g_right_mat.ini
```

## alm_lp_rb04d_left

Started from `swe_lp_rb04d.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[Ammunition]
Ammunition=alm_rb-04d
AttachmentPosition1=0,-0.0081250,0.0155804

[Models]
ResourcesFolder=weapons/alm_launchers/
ResourcesRoot=balk_g_left.obj
ResourcesMesh=balk_g_left
ResourcesMaterialFolder=weapons/alm_launchers/
ResourcesMaterial=balk_g_left_mat.ini
```

## alm_lp_rb04d_right

Started from `swe_lp_rb04d.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[Ammunition]
Ammunition=alm_rb-04d
AttachmentPosition1=0,-0.0081250,0.0155804

[Models]
ResourcesFolder=weapons/alm_launchers/
ResourcesRoot=balk_g_right.obj
ResourcesMesh=balk_g_right
ResourcesMaterialFolder=weapons/alm_launchers/
ResourcesMaterial=balk_g_right_mat.ini
```

## alm_ls-6-250

Started from `plaaf_ls-6_250.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2019    ; added
FOCDate=2021    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ls-6-250.obj
ResourcesMeshForLaunch=ls-6-250_folded
ResourcesMesh=ls-6-250
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=ls-6-250_mat.ini
```

## alm_ls-6-500

Started from `plaaf_ls-6_500.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2010    ; added
FOCDate=2012    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMeshForLaunch=ls-6-500_folded
ResourcesMesh=ls-6-500
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ls-6-500_mat.ini
```

## alm_ls-6-500kg-er

Started from `plaaf_ls-6_500_zc.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2016    ; added
IOCDate=2014    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ls-6-500kg-er.obj
ResourcesMesh=ls-6-500kg-er
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=ls-6-500kg-er_mat.ini
ResourcesMeshForLaunch=ls-6-500kg-er_folded

[Particles]
InFlightEffect=FALSE    ; added

[col_main]
Scale=0.005,0.005,0.0486
```

## alm_m70_viggen

Started from `mr_viggen_m70.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=47

[Models]
ResourcesFolder=assets/mr_gripen_stores/m70/
ResourcesRoot=mr_gripen_m70.obj
ResourcesMaterialFolder=assets/mr_gripen_stores/m70/
ResourcesMaterial=m70_mat.ini
```

## alm_m-71

Started from `mr_viggen_m71.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
Mass=121
FOCDate=1971
FrontalArea=0.0382
SideArea=0.2939
BottomArea=0.2939
Volume=0.0392    ; added

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=swe_120kg_m71.obj
ResourcesMesh=swe_120kg_m71
ResourcesMaterialFolder=weapons/alm_bombs/
ResourcesMaterial=swe_120kg_m71_mat.ini
```

## alm_negrilla-50

Started from `spa_negrilla_50.ini` of [Spanish Navy Mod (Cold War)](https://steamcommunity.com/sharedfiles/filedetails/?id=3630495619).

```ini
[General]
FOCDate=1947

[WarheadData]
Power=13.4

[Guidance]
LaunchReliability=0.97    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=negrilla-50.obj
ResourcesMesh=negrilla-50
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=negrilla-50_mat.ini
```

## alm_ofab-250-270

Started from `sov_il102_fab250.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
Mass=268
AmmoPoints=268
IOCDate=1959    ; added
FOCDate=1961    ; added

[Guidance]
MaxLaunchAltitude=40000
CircularErrorRadius=73

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=ofab_250_270.obj
ResourcesMesh=ofab_250_270
ResourcesMaterialFolder=weapons/alm_bombs/
ResourcesMaterial=ofab_250_270_mat.ini
```

## alm_pl-8

Started from `plaaf_pl-8.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=1986    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=pl-8_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=pl-8_dome_mat.ini    ; added
```

## alm_pl-8b

Started from `plaaf_pl-8b.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2000    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=pl-8b.obj
ResourcesMesh=pl-8b
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=pl-8b_mat.ini
```

## alm_pl-10

Started from `plaaf_pl-10.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=105
FOCDate=2015    ; added

[Guidance]
LaunchReliability=0.98

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=pl-10_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=pl-10_dome_mat.ini    ; added
```

## alm_pl-10_low

Started from `plaaf_pl-10.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=105
FOCDate=2015    ; added

[Guidance]
LaunchReliability=0.98

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=pl-10_low.obj
ResourcesMaterialFolder=weapons/alm_missiles/
NumberOfSubModels=1    ; added
SubModel1=Dome    ; added

[Dome]
Mesh=pl-10_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=pl-10_dome_mat.ini    ; added
```

## alm_pl-12

Started from `plaaf_pl-12.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2005    ; added
FOCDate=2007    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=pl_12.obj
ResourcesMesh=pl_12
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=pl_12_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0293
InFlightEffectPosition=0,0,-0.0293
SustainerEffectPosition=0,0,-0.0293

[col_main]
Scale=0.005,0.005,0.0585
```

## alm_pl-12a

Started from `plaaf_pl-12a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2010    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=pl_12.obj
ResourcesMesh=pl_12
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=pl_12_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0293
InFlightEffectPosition=0,0,-0.0293
SustainerEffectPosition=0,0,-0.0293

[col_main]
Scale=0.005,0.005,0.0585
```

## alm_pl-15

Started from `plaaf_pl-15.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=210
FOCDate=2017    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=pl_15.obj
ResourcesMesh=pl_15
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=pl_15_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0241
InFlightEffectPosition=0,0,-0.0241
SustainerEffectPosition=0,0,-0.0241
```

## alm_python-3

Started from `is_python3.ini` of [Euromod - Cold War Armada de Chile](https://steamcommunity.com/sharedfiles/filedetails/?id=3725853220).

```ini
[General]
Mass=120
FOCDate=1978    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=python-3.obj
ResourcesMesh=python-3
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=python-3_mat.ini
SubModel1=Dome

[Dome]
Mesh=python-3_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=python-3_dome_mat.ini    ; added
```

## alm_python-4

Started from `is_python4.ini` of [Euromod - Modern Armada de Chile](https://steamcommunity.com/sharedfiles/filedetails/?id=3776730617).

```ini
[General]
FOCDate=1993    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=python-4_low.obj
ResourcesMesh=python-4
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=python-4_mat.ini
SubModel1=Dome

[Dome]
Mesh=python-4_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=python-4_dome_mat.ini    ; added
```

## alm_python-4_left

Started from `is_python4.ini` of [Euromod - Modern Armada de Chile](https://steamcommunity.com/sharedfiles/filedetails/?id=3776730617).

```ini
[General]
FOCDate=1993    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=python-4_left.obj
ResourcesMesh=python-4
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=python-4_mat.ini
SubModel1=Dome

[Dome]
Mesh=python-4_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=python-4_dome_mat.ini    ; added
```

## alm_python-4_right

Started from `is_python4.ini` of [Euromod - Modern Armada de Chile](https://steamcommunity.com/sharedfiles/filedetails/?id=3776730617).

```ini
[General]
FOCDate=1993    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=python-4_right.obj
ResourcesMesh=python-4
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=python-4_mat.ini
SubModel1=Dome

[Dome]
Mesh=python-4_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=python-4_dome_mat.ini    ; added
```

## alm_r-23r

Started from `wp_aa-7a.ini` of [More MiGs](https://steamcommunity.com/sharedfiles/filedetails/?id=3681679632).

```ini
[General]
Mass=223
FOCDate=1974    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r-23r.obj
ResourcesMesh=r-23r
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r-23r_mat.ini
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0305
InFlightEffectPosition=0,0,-0.0305
```

## alm_r-23t

Started from `wp_aa-7b.ini` of [More MiGs](https://steamcommunity.com/sharedfiles/filedetails/?id=3681679632).

```ini
[General]
Mass=217
FOCDate=1974    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r-23t.obj
ResourcesMesh=r-23t
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r-23t_mat.ini
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0305
InFlightEffectPosition=0,0,-0.0305
```

## alm_r-37

Started from `wp_aa-13.ini` of [Ulyanovsk](https://steamcommunity.com/sharedfiles/filedetails/?id=3835497237).

```ini
[General]
FOCDate=2014    ; added

[Guidance]
LaunchReliability=0.95

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_37_bay_states.obj
ResourcesMesh=r_37
ResourcesMeshForLaunch=r_37_bay
ResourcesMeshCanister=r_37_bay
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_37_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0026,-0.0311
InFlightEffectPosition=0,-0.0026,-0.0311
SustainerEffectPosition=0,-0.0026,-0.0311
```

## alm_r-37m

Started from `su_aa-13.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[General]
FOCDate=2014

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_37m.obj
ResourcesMesh=r_37m
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_37m_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0026,-0.0288
InFlightEffectPosition=0,-0.0026,-0.0288
SustainerEffectPosition=0,-0.0026,-0.0288
```

## alm_r-37m_folded

Started from `su_aa-13_folding_fin.ini` of [Su-47K](https://steamcommunity.com/sharedfiles/filedetails/?id=3684517008).

```ini
[General]
FOCDate=2014

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_37m_states.obj
ResourcesMesh=r_37m
ResourcesMeshForLaunch=r_37m_folded
ResourcesMeshCanister=r_37m_folded
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_37m_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0026,-0.0288
InFlightEffectPosition=0,-0.0026,-0.0288
SustainerEffectPosition=0,-0.0026,-0.0288
```

## alm_r-77

Started from `su_aa-12.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_77.obj
ResourcesMesh=r_77
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_77_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0224
InFlightEffectPosition=0,0,-0.0224
SustainerEffectPosition=0,0,-0.0224
```

## alm_r-77-1

Started from `su_aa-12_1.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_77_1_low.obj
ResourcesMesh=r_77_1
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_77_1_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0014,-0.0224
InFlightEffectPosition=0,-0.0014,-0.0224
SustainerEffectPosition=0,-0.0014,-0.0224
```

## alm_r-77-1_folded

Started from `su_aa-12_1.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_77_1_low_states.obj
ResourcesMesh=r_77_1
ResourcesMeshForLaunch=r_77_1_folded    ; added
ResourcesMeshCanister=r_77_1_folded    ; added
ResourcesMeshSwitchTime=1    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_77_1_states_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0014,-0.0224
InFlightEffectPosition=0,-0.0014,-0.0224
SustainerEffectPosition=0,-0.0014,-0.0224
```

## alm_r-77_folded

Started from `su_aa-12.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_77_states.obj
ResourcesMesh=r_77
ResourcesMeshForLaunch=r_77_folded    ; added
ResourcesMeshCanister=r_77_folded    ; added
ResourcesMeshSwitchTime=1    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_77_states_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0224
InFlightEffectPosition=0,0,-0.0224
SustainerEffectPosition=0,0,-0.0224
```

## alm_r-77_low

Started from `su_aa-12.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_77_low.obj
ResourcesMesh=r_77
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_77_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0014,-0.0224
InFlightEffectPosition=0,-0.0014,-0.0224
SustainerEffectPosition=0,-0.0014,-0.0224
```

## alm_r-77_low_folded

Started from `su_aa-12.ini` of [Sukhoi Su-27](https://steamcommunity.com/sharedfiles/filedetails/?id=3434072450).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=r_77_low_states.obj
ResourcesMesh=r_77
ResourcesMeshForLaunch=r_77_folded    ; added
ResourcesMeshCanister=r_77_folded    ; added
ResourcesMeshSwitchTime=1    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=r_77_states_mat.ini

[Particles]
BoosterEffectPosition=0,-0.0014,-0.0224
InFlightEffectPosition=0,-0.0014,-0.0224
SustainerEffectPosition=0,-0.0014,-0.0224
```

## alm_rb-04c

Started from `swe_rb04c.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1961    ; added
FOCDate=1963

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=rb-04c-d.obj
ResourcesMesh=rb-04c-d
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=rb-04c-d_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0333
SustainerEffectPosition=0,0,-0.0333
```

## alm_rb-04d

Started from `swe_rb04d.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1969    ; added
FOCDate=1971

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=rb-04c-d.obj
ResourcesMesh=rb-04c-d
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=rb-04c-d_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0333
SustainerEffectPosition=0,0,-0.0333
```

## alm_rb-04e

Started from `mr_viggen_rb04e.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1975    ; added
FOCDate=1977

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=rb-04e.obj
ResourcesMesh=rb-04e
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=rb-04e_mat.ini

[Particles]
BoosterEffectPosition=0,0,-0.0333
SustainerEffectPosition=0,0,-0.0333
```

## alm_rb-15f

Started from `mr_gripen_rb15f.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
IOCDate=1989    ; added
FOCDate=1991    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=rb-15f.obj
ResourcesMeshForLaunch=rb-15f_folded    ; added
ResourcesMesh=rb-15f
ResourcesMeshSwitchTime=0.2    ; added
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=rb-15f_mat.ini
NumberOfSubModels=0    ; added

[Particles]
InFlightEffectPosition=0,0,-0.0290
```

## alm_red-beard

Started from `tsr_red_beard.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
IOCDate=1961    ; added
FOCDate=1963

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=red-beard.obj
ResourcesMesh=red-beard
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=red-beard_mat.ini

[col_main]
Position=0,0,-0.00826
```

## alm_red-top

Started from `lgt_red_top.ini` of [English Electric Lightning pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851695146).

```ini
[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=red-top.obj
ResourcesMeshForLaunch=red-top    ; added
ResourcesMesh=red-top_open
ResourcesMeshSwitchTime=0.1    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=red-top_mat.ini
NumberOfSubModels=1
SubModel1=Dome    ; added

[Dome]
Mesh=red-top_dome    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=red-top_dome_mat.ini    ; added

[Particles]
BoosterEffectPosition=0,0,-0.0247
InFlightEffectPosition=0,0,-0.0247

[col_main]
Scale=0.0035,0.0035,0.0494
```

## alm_rk_bru61a_gbu53

Started from `usn_gbu-53_quad.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=148

[Ammunition]
AttachmentPosition1=0.0015923,-0.0038580,0.0124405
AttachmentPosition2=-0.0015923,-0.0038580,0.0124405
AttachmentPosition3=0.0015923,-0.0038580,-0.0148214
AttachmentPosition4=-0.0015923,-0.0038580,-0.0148214

[Models]
ResourcesFolder=weapons/alm_racks/
ResourcesRoot=bru61a.obj
ResourcesMesh=bru61a
ResourcesMaterialFolder=weapons/alm_racks/    ; added
ResourcesMaterial=bru61a_mat.ini
```

## alm_rkl-700a-ew-pod

Started from `plaaf_rkl-700a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FrontalArea=0.12    ; added
SideArea=1.05    ; added
BottomArea=1.05    ; added
Volume=0.30    ; added
IOCDate=2013    ; added
FOCDate=2015    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=rkl-700a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=rkl-700a_mat.ini
```

## alm_sb-m-47

Started from `swe_sb47.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
FrontalArea=0.0207
SideArea=0.1546
BottomArea=0.1645
Volume=0.0131

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=swe_50kg_m47.obj
ResourcesMesh=swe_50kg_m47
ResourcesMaterialFolder=weapons/alm_bombs/    ; added
ResourcesMaterial=swe_50kg_m47_mat.ini
```

## alm_sb-m-61

Started from `swe_sb61.ini` of [Swedish Armed Forces](https://steamcommunity.com/sharedfiles/filedetails/?id=3836992660).

```ini
[General]
FrontalArea=0.0372
SideArea=0.3056
BottomArea=0.3056
Volume=0.0452

[Models]
ResourcesFolder=weapons/alm_bombs/
ResourcesRoot=swe_120kg_m61.obj
ResourcesMesh=swe_120kg_m61
ResourcesMaterialFolder=weapons/alm_bombs/    ; added
ResourcesMaterial=swe_120kg_m61_mat.ini
```

## alm_sea-eagle

Started from `tsr_sea_eagle.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
IOCDate=1985
FOCDate=1987

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=sea-eagle.obj
ResourcesMeshForLaunch=sea-eagle_carried
ResourcesMesh=sea-eagle
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=sea-eagle_mat.ini

[Particles]
InFlightEffectPosition=0,0,-0.0307
```

## alm_tarps-pod

Started from `usn_pod_tarps_late.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=567
IOCDate=1996    ; added
FOCDate=1998    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=tarps_pod.obj
ResourcesMesh=tarps_pod
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=tarps_pod_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Glass    ; added

[Glass]
Mesh=tarps_pod_glass    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=tarps_pod_glass_mat.ini    ; added
```

## alm_tarps-pod_f-14b

Started from `usn_pod_tarps_late.ini` of [US Naval Aviation](https://steamcommunity.com/sharedfiles/filedetails/?id=3737267013).

```ini
[General]
Mass=567
IOCDate=1996    ; added
FOCDate=1998    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=tarps_pod.obj
ResourcesMesh=tarps_pod
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=tarps_pod_mat.ini
NumberOfSubModels=1    ; added
SubModel1=Glass    ; added

[Glass]
Mesh=tarps_pod_glass    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=tarps_pod_glass_mat.ini    ; added
```

## alm_ub-32

Started from `sov_mi24d_ub32.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
FrontalArea=0.18
Volume=0.37
IOCDate=1968    ; added
FOCDate=1970    ; added

[Ammunition]
AttachmentPosition1=0.000000,0.000875,0.009945
AttachmentPosition2=0.000832,0.000271,0.009945
AttachmentPosition3=0.000515,-0.000708,0.009945
AttachmentPosition4=-0.000515,-0.000708,0.009945
AttachmentPosition5=-0.000832,0.000271,0.009945
AttachmentPosition6=0.000838,0.001717,0.004961
AttachmentPosition7=0.001598,0.001046,0.004961
AttachmentPosition8=0.001909,0.000080,0.004961
AttachmentPosition9=0.001680,-0.000909,0.004961
AttachmentPosition10=0.000978,-0.001641,0.004961
AttachmentPosition11=0.000000,-0.001911,0.004961
AttachmentPosition12=-0.000978,-0.001641,0.004961
AttachmentPosition13=-0.001680,-0.000909,0.004961
AttachmentPosition14=-0.001909,0.000080,0.004961
AttachmentPosition15=-0.001598,0.001046,0.004961
AttachmentPosition16=-0.000838,0.001717,0.004961
AttachmentPosition17=0.001580,0.002504,0.001470
AttachmentPosition18=0.002332,0.001826,0.001470
AttachmentPosition19=0.002811,0.000932,0.001470
AttachmentPosition20=0.002960,-0.000070,0.001470
AttachmentPosition21=0.002763,-0.001064,0.001470
AttachmentPosition22=0.002244,-0.001933,0.001470
AttachmentPosition23=0.001460,-0.002576,0.001470
AttachmentPosition24=0.000506,-0.002918,0.001470
AttachmentPosition25=-0.000506,-0.002918,0.001470
AttachmentPosition26=-0.001460,-0.002576,0.001470
AttachmentPosition27=-0.002244,-0.001933,0.001470
AttachmentPosition28=-0.002763,-0.001064,0.001470
AttachmentPosition29=-0.002960,-0.000070,0.001470
AttachmentPosition30=-0.002811,0.000932,0.001470
AttachmentPosition31=-0.002332,0.001826,0.001470
AttachmentPosition32=-0.001580,0.002504,0.001470

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ub-32.obj
ResourcesMesh=ub-32_heli
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ub-32_mat.ini
```

## alm_ub-32-sov-mi8tv-ub32

Started from `sov_mi8tv_ub32.ini` of [Warsaw Pact Air Power](https://steamcommunity.com/sharedfiles/filedetails/?id=3844882150).

```ini
[General]
FrontalArea=0.18
Volume=0.37
IOCDate=1968    ; added
FOCDate=1970    ; added

[Ammunition]
AttachmentPosition1=0.000000,0.000875,0.009945
AttachmentPosition2=0.000832,0.000271,0.009945
AttachmentPosition3=0.000515,-0.000708,0.009945
AttachmentPosition4=-0.000515,-0.000708,0.009945
AttachmentPosition5=-0.000832,0.000271,0.009945
AttachmentPosition6=0.000838,0.001717,0.004961
AttachmentPosition7=0.001598,0.001046,0.004961
AttachmentPosition8=0.001909,0.000080,0.004961
AttachmentPosition9=0.001680,-0.000909,0.004961
AttachmentPosition10=0.000978,-0.001641,0.004961
AttachmentPosition11=0.000000,-0.001911,0.004961
AttachmentPosition12=-0.000978,-0.001641,0.004961
AttachmentPosition13=-0.001680,-0.000909,0.004961
AttachmentPosition14=-0.001909,0.000080,0.004961
AttachmentPosition15=-0.001598,0.001046,0.004961
AttachmentPosition16=-0.000838,0.001717,0.004961
AttachmentPosition17=0.001580,0.002504,0.001470
AttachmentPosition18=0.002332,0.001826,0.001470
AttachmentPosition19=0.002811,0.000932,0.001470
AttachmentPosition20=0.002960,-0.000070,0.001470
AttachmentPosition21=0.002763,-0.001064,0.001470
AttachmentPosition22=0.002244,-0.001933,0.001470
AttachmentPosition23=0.001460,-0.002576,0.001470
AttachmentPosition24=0.000506,-0.002918,0.001470
AttachmentPosition25=-0.000506,-0.002918,0.001470
AttachmentPosition26=-0.001460,-0.002576,0.001470
AttachmentPosition27=-0.002244,-0.001933,0.001470
AttachmentPosition28=-0.002763,-0.001064,0.001470
AttachmentPosition29=-0.002960,-0.000070,0.001470
AttachmentPosition30=-0.002811,0.000932,0.001470
AttachmentPosition31=-0.002332,0.001826,0.001470
AttachmentPosition32=-0.001580,0.002504,0.001470

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ub-32.obj
ResourcesMesh=ub-32_heli
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ub-32_mat.ini
```

## alm_ub-32-wp-ub-32

Started from `wp_ub-32.ini` of [Ulyanovsk](https://steamcommunity.com/sharedfiles/filedetails/?id=3835497237).

```ini
[General]
Mass=103
FrontalArea=0.18    ; added
SideArea=1.00    ; added
BottomArea=1.00    ; added
Volume=0.37    ; added
IOCDate=1968    ; added
FOCDate=1970    ; added

[Ammunition]
AttachmentPosition1=0.000000,0.000875,0.008244
AttachmentPosition2=0.000832,0.000271,0.008244
AttachmentPosition3=0.000515,-0.000708,0.008244
AttachmentPosition4=-0.000515,-0.000708,0.008244
AttachmentPosition5=-0.000832,0.000271,0.008244
AttachmentPosition6=0.000838,0.001717,0.003260
AttachmentPosition7=0.001598,0.001046,0.003260
AttachmentPosition8=0.001909,0.000080,0.003260
AttachmentPosition9=0.001680,-0.000909,0.003260
AttachmentPosition10=0.000978,-0.001641,0.003260
AttachmentPosition11=0.000000,-0.001911,0.003260
AttachmentPosition12=-0.000978,-0.001641,0.003260
AttachmentPosition13=-0.001680,-0.000909,0.003260
AttachmentPosition14=-0.001909,0.000080,0.003260
AttachmentPosition15=-0.001598,0.001046,0.003260
AttachmentPosition16=-0.000838,0.001717,0.003260
AttachmentPosition17=0.001580,0.002504,-0.000231
AttachmentPosition18=0.002332,0.001826,-0.000231
AttachmentPosition19=0.002811,0.000932,-0.000231
AttachmentPosition20=0.002960,-0.000070,-0.000231
AttachmentPosition21=0.002763,-0.001064,-0.000231
AttachmentPosition22=0.002244,-0.001933,-0.000231
AttachmentPosition23=0.001460,-0.002576,-0.000231
AttachmentPosition24=0.000506,-0.002918,-0.000231
AttachmentPosition25=-0.000506,-0.002918,-0.000231
AttachmentPosition26=-0.001460,-0.002576,-0.000231
AttachmentPosition27=-0.002244,-0.001933,-0.000231
AttachmentPosition28=-0.002763,-0.001064,-0.000231
AttachmentPosition29=-0.002960,-0.000070,-0.000231
AttachmentPosition30=-0.002811,0.000932,-0.000231
AttachmentPosition31=-0.002332,0.001826,-0.000231
AttachmentPosition32=-0.001580,0.002504,-0.000231

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ub-32.obj
ResourcesMesh=ub-32
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ub-32_mat.ini
```

## alm_ub-32-wp-ub-32-57

Started from `wp_ub-32-57.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
Mass=103
FrontalArea=0.18    ; added
SideArea=1.00    ; added
BottomArea=1.00    ; added
Volume=0.37    ; added
IOCDate=1968    ; added
FOCDate=1970    ; added

[Ammunition]
AttachmentPosition1=0.000000,0.000875,0.008244
AttachmentPosition2=0.000832,0.000271,0.008244
AttachmentPosition3=0.000515,-0.000708,0.008244
AttachmentPosition4=-0.000515,-0.000708,0.008244
AttachmentPosition5=-0.000832,0.000271,0.008244
AttachmentPosition6=0.000838,0.001717,0.003260
AttachmentPosition7=0.001598,0.001046,0.003260
AttachmentPosition8=0.001909,0.000080,0.003260
AttachmentPosition9=0.001680,-0.000909,0.003260
AttachmentPosition10=0.000978,-0.001641,0.003260
AttachmentPosition11=0.000000,-0.001911,0.003260
AttachmentPosition12=-0.000978,-0.001641,0.003260
AttachmentPosition13=-0.001680,-0.000909,0.003260
AttachmentPosition14=-0.001909,0.000080,0.003260
AttachmentPosition15=-0.001598,0.001046,0.003260
AttachmentPosition16=-0.000838,0.001717,0.003260
AttachmentPosition17=0.001580,0.002504,-0.000231
AttachmentPosition18=0.002332,0.001826,-0.000231
AttachmentPosition19=0.002811,0.000932,-0.000231
AttachmentPosition20=0.002960,-0.000070,-0.000231
AttachmentPosition21=0.002763,-0.001064,-0.000231
AttachmentPosition22=0.002244,-0.001933,-0.000231
AttachmentPosition23=0.001460,-0.002576,-0.000231
AttachmentPosition24=0.000506,-0.002918,-0.000231
AttachmentPosition25=-0.000506,-0.002918,-0.000231
AttachmentPosition26=-0.001460,-0.002576,-0.000231
AttachmentPosition27=-0.002244,-0.001933,-0.000231
AttachmentPosition28=-0.002763,-0.001064,-0.000231
AttachmentPosition29=-0.002960,-0.000070,-0.000231
AttachmentPosition30=-0.002811,0.000932,-0.000231
AttachmentPosition31=-0.002332,0.001826,-0.000231
AttachmentPosition32=-0.001580,0.002504,-0.000231

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=ub-32.obj
ResourcesMesh=ub-32
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=ub-32_mat.ini
```

## alm_we-177a

Started from `tsr_we177a.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
IOCDate=1969    ; added
FOCDate=1971

[WarheadData]
Power=9486.8

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=we-177.obj
ResourcesMesh=we-177a
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=we-177a_mat.ini

[Particles]
ParachuteEffectPosition=0,0,-0.02635

[col_main]
Position=0,0,-0.00519
Scale=0.0066,0.0066,0.0425
```

## alm_we-177b

Started from `tsr_we177b.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
Mass=457
IOCDate=1966    ; added
FOCDate=1968

[WarheadData]
Power=63639.6

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=we-177.obj
ResourcesMesh=we-177b
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=we-177b_mat.ini

[Particles]
ParachuteEffectPosition=0,0,-0.03204

[col_main]
Position=0,0,-0.0069
Scale=0.0066,0.0066,0.0504
```

## alm_we-177c

Started from `tsr_we177c.ini` of [BAC TSR-2 what-if pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3851056329).

```ini
[General]
Mass=457
IOCDate=1973    ; added
FOCDate=1977

[WarheadData]
Power=41352.1

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=we-177.obj
ResourcesMesh=we-177b
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=we-177b_mat.ini

[Particles]
ParachuteEffectPosition=0,0,-0.03204

[col_main]
Position=0,0,-0.0069
Scale=0.0066,0.0066,0.0504
```

## alm_wz-8-recon-drone

Started from `plaaf_wz-8.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2021    ; added
IOCDate=2019    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=0

[Particles]
InFlightEffectPosition=0,0.001071,-0.077470
SustainerEffectPosition=0,0.001071,-0.077470
```

## alm_yings-iii

Started from `plaaf_yings-iii.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2023    ; added
FOCDate=2025    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=yings-iii
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=1    ; added
SubModel1=Glass    ; added

[Glass]
Mesh=yings-iii_glass    ; added
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
Material=yings-iii_glass_mat.ini    ; added
```

## alm_yj-9

Started from `plan_yj-9.ini` of [PLAN Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3775128499).

```ini
[General]
IOCDate=2016
FOCDate=2018

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added

[Particles]
BoosterEffectPosition=0,0,-0.019732
InFlightEffectPosition=0,0,-0.019732
```

## alm_yj-12

Started from `plaaf_yj-12.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2013    ; added
FOCDate=2015    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=yj-12.obj
ResourcesMesh=yj-12
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=yj-12_mat.ini
ResourcesMeshForLaunch=yj-12_carried
ResourcesMeshCanister=yj-12_carried
ResourcesMeshSwitchTime=3

[Particles]
BoosterEffectPosition=0,0,-0.0185
InFlightEffectPosition=0,0,-0.0624
SustainerEffectPosition=0,0,-0.0624

[col_main]
Position=0,0,-0.0045
Scale=0.008,0.008,0.1164
```

## alm_yj-15

Started from `plan_yj-15.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2027    ; added
IOCDate=2025    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,-0.000268,-0.037679
InFlightEffectPosition=0,-0.000268,-0.037679

[col_main]
Scale=0.005,0.005,0.0833
```

## alm_yj-83kh

Started from `plan_yj-83kh.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2017    ; added
FOCDate=2019    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=yj-83kh.obj
ResourcesMesh=yj-83kh
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMaterial=yj-83kh_mat.ini

[Particles]
InFlightEffectPosition=0,0,-0.0390
```

## alm_yj-91-l-111

Started from `plaaf_yj-91_l111.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2007    ; added
FOCDate=2009    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=yj-91
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMeshForLaunch=yj-91_carried
ResourcesMeshCanister=yj-91_carried
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0,-0.0357
InFlightEffectPosition=0,0,-0.0352
```

## alm_yj-91-l-112

Started from `plaaf_yj-91_l112.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2007    ; added
FOCDate=2009    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=yj-91
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMeshForLaunch=yj-91_carried
ResourcesMeshCanister=yj-91_carried
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0,-0.0357
InFlightEffectPosition=0,0,-0.0352
```

## alm_yj-91-l-113

Started from `plaaf_yj-91_l113.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2007    ; added
FOCDate=2009    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=yj-91
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMeshForLaunch=yj-91_carried
ResourcesMeshCanister=yj-91_carried
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0,-0.0357
InFlightEffectPosition=0,0,-0.0352
```

## alm_yj-91a

Started from `plaaf_yj-91a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2007    ; added
FOCDate=2009    ; added

[Guidance]
LaunchReliability=0.97

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=yj-91
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMeshForLaunch=yj-91_carried
ResourcesMeshCanister=yj-91_carried
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0,-0.0357
InFlightEffectPosition=0,0,-0.0352
```

## alm_yj-91a-antiship

Started from `plaaf_yj-91a.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
IOCDate=2007    ; added
FOCDate=2009    ; added

[Guidance]
GuidanceType=3
MaxLoftAngle=30
MaxLoftAlt=66
SeaSkimmingAlt=66    ; added
SeaSkimmingMaxDescentAngle=30.0    ; added
SeaSkimmingNoseUp=1.0    ; added
SeaSkimmingStartDistToTarget=1000    ; added
TerminalAlt=23    ; added
MaxVelocity=1654
MaxLaunchRange=27
LaunchReliability=0.97
SeekerGain=40.0
SeekerFOV=45,10
SeekerActiveRange=20
SeekerPassiveRange=0
Frequency=Ku-Band    ; added
PeakPower=35    ; added
AntiCountermeasuresBonus=0.5    ; added
AntiJammerBonus=0.65    ; added
SelfDestructDelay=5    ; added

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesMesh=yj-91
ResourcesMaterialFolder=weapons/alm_missiles/    ; added
ResourcesMeshForLaunch=yj-91_carried
ResourcesMeshCanister=yj-91_carried
NumberOfSubModels=0

[Particles]
BoosterEffectPosition=0,0,-0.0357
InFlightEffectPosition=0,0,-0.0352
```

## alm_yj-98

Started from `plaaf_yj-98.ini` of [PLAAF Aircraft Pack](https://steamcommunity.com/sharedfiles/filedetails/?id=3812111085).

```ini
[General]
FOCDate=2024    ; added
IOCDate=2022    ; added

[Guidance]
LaunchReliability=0.99

[Models]
ResourcesFolder=weapons/alm_missiles/
ResourcesRoot=akf-98a.obj
ResourcesMesh=akf-98a
ResourcesMaterialFolder=weapons/alm_missiles/
ResourcesMaterial=akf-98a_mat.ini
ResourcesMeshForLaunch=akf-98a_carried
NumberOfSubModels=0    ; added

[Particles]
BoosterEffectPosition=0,-0.0004,-0.0267
InFlightEffectPosition=0,-0.0004,-0.0267
```
