# TASK_372 (ALM 3.7.2 data) - ALM rack geometry checked against official / real data

User rule (2026-12-07): the same-rack store check verifies our digitally remade rack models. Where official or real data says
X stores fit on rack Y, our model is wrong: fix the attachment layout (spacing, stagger, roll; ejector / lug units moved with it)
within the real rack's documented dimensions. Where no such data exists and the geometry clashes, the load stays rejected.
Every dimension below: source and method - **stated** (a document gives the number), **scaled** (measured off a photo / drawing
with a known reference), **estimated** (modeller's estimate, TASK_370), **fit** (derived here: the smallest change that clears the
stores, with ~1 cm left).

Measurements: exact triangle test (geo.tri_contacts, as counts.Solver.alm_rack_extra), interpenetration by bisection of the
attachment spacing in 0.5 mm steps (~/alm373/scripts/bisect1.py), gaps by a 3 mm resample (~/alm373/scripts/rk.py).

## Changed in 3.7.2

### CLB 4 (alm_rk_clb4; Mirage F1A / F1C / F1E centerline W1S3 / W1S5)
| dimension | value | method / source |
|---|---|---|
| beam length | 3.90 m | estimated (TASK_370; no dimension found) |
| beam section | 0.22 x 0.17 m | estimated from the SAAF photos (TASK_370 REFERENCES #7) |
| front / rear pair spacing | 2.30 m | estimated (TASK_370) |
| side-by-side store axes | **0.432 m apart (was 0.382 m)** | **fit** (TASK_372): the 3.7.1 layout crossed the SAMP T25 inner fins (3.75 cm interpenetration, 6 / 6 triangles per pair); +25 mm per side leaves 1.2 cm. Ejector / sway-brace units (racktool2.py widen) moved with them; the beam is unchanged. |
| ejector cant | 30 deg out, rear pair 1.5 deg nose-down | estimated from photos (TASK_370 REFERENCES #2 / #7) |
| capacity | 4 x 250-450 kg | **stated**: SAAF *Mirage F1 Volume 5* load table, "CLB4 with 4 x Mk.81/82 bombs", "CLB4 with 4 x 450kg bombs", "CLB4 - 4 bomb carrier carried on the Mirage F1 fuselage station" (https://www.saairforce.co.za/pdf/Mirage%20F1%20Volume%205.pdf); dstorm Mirage F1 loadouts, Qatar F1EDA "4 x Mk.82 on CLB4 pylon" (https://www.dstorm.eu/pages/loadout/miragef1.html) |

Four 450 kg bombs side by side in pairs need more than 0.382 m between axes; the 0.432 m layout is still the smallest change that
clears the game's SAMP T25 (fin-tip circle 0.434 m). Result: SAMP T25 x3 / x4 offered again on F1A / F1C / F1E (12 entries).

## Changed in 3.7.2 - item 1, option B (TASK_372b, user decision 2026-12-07)

The ini attachments (payload/ammunition/alm_rk_*.ini) and the meshes (payload/weapons/alm_racks/*.obj, every LOD object alike,
`~/alm373/scripts/racktool2.py`; per-LOD check ~/alm373/scripts372b/lodcheck.py: LOD0 / LOD1 / LOD2 shifted by the same amount)
changed together; the meshes are byte-identical to the item-1 preview meshes (~/alm373/meshwork/auf2_w15.obj, nafgan_s40.obj).
Measured on the final payload (exact triangle test + 3 mm resample, review/fix372b): AUF 2 GBU-12D x2 clear 1.1 cm, GBU-12 x2
4.2 cm; Nafgan Mk 82 LD x2 clear 1.4 cm, Snakeye x2 4.8 cm. Generator: Mirage 2000D / 2000D RMV W1S5 and W1S3 / W1S4 GBU-12 x2 on
the AUF 2 offered (both versions; airframe gap 0.9 cm, ground 0.53 / 0.71 m); Dagger W1S5 Mk 82 x2 on the Nafgan (both versions;
airframe gap 0.8 cm, ground 0.56 m), x3-x6 stay on the base-game MER.

### AUF 2 (alm_rk_auf2; Mirage 2000C / 2000D / 2000D RMV, Mirage F1)
| dimension | value | method / source |
|---|---|---|
| length / beam width / mass | 1,563 mm / 512 mm / 80 kg (unchanged) | **stated**: Aresia AUF 2 sheet (06/2022) |
| loads | 2 x GBU-12, 2 x GBU-49, 2 x JDAM, 2 x AASM (500 lb class) | **stated**: same sheet |
| store axes | **0.398 m apart (was 0.368 m)**: AttachmentPosition x = +/-0.002963 game units (was +/-0.00274) | **fit** (TASK_372b): the game's GBU-12D fins crossed by 1.9 cm; the lug / sway-brace units (52 mesh islands over the three LODs) 15 mm further out each side leaves 1.1 cm. Beam unchanged; width over the outer sway-brace pads 558 -> 588 mm (LOD1 / LOD2 512 -> 526 mm). |
| roll | 6 deg out (unchanged) | estimated (TASK_370) |

### Nafgan (alm_rk_nafgan; Dagger centerline W1S5)
| dimension | value | method / source |
|---|---|---|
| length | 3.80 m (unchanged; beam ends, fairings and suspension lugs not moved) | estimated (TASK_370); Britmodeller: a BR-250 is about the length of the rack's forward portion - scaled, qualitative |
| release units | **2.23 m apart (was 2.15 m)**: AttachmentPosition z = +/-0.016595 game units (was +/-0.016) | **fit** (TASK_372b): Mk 82 LD 6.1 cm / Snakeye 3.2 cm axial interpenetration; the release units and their sway braces (52 islands over the three LODs) 40 mm further fore / aft leaves 1.4 / 4.8 cm |
| loads | 2 x 250 kg (BR-250 / BRP-250), 4 x 125 kg (Exocor) | **stated** (secondary, Spanish-language): Zona Militar forum; Museo Nacional de Aeronautica note on C-432; Poder Aereo caption |

The source model archives (models/racks/auf2.zip, nafgan.zip, clb4.zip) were refreshed in place for ALM 3.7.4 (TASK_374, 2026-12-07): their export/ folder now holds the shipped payload mesh, .mtl, _mat.ini and the container ini alm_rk_<rack>.ini with the corrected attachment points (FORMAT_NOTES.md section 'Shipped layout'); the .glb, layout.json and renders in them still show the TASK_370 layout.

## Store limits from research (TASK_372b, not geometry)

| aircraft / stations | limit | source | how |
|---|---|---|---|
| Su-24 / Su-24M / Su-24KM fuselage holders W1S2, W1S3 (side) and W1S5, W1S6 (centerline) | FAB-250 (the game's store is the M-62) **x2** per holder; the center-section holders W1S1 / W1S4 keep **x3** | ru.wikipedia Su-24: "14 бомб ФАБ-250М-62 на многозамковых держателях МБДЗ-У6-68 (по 3 на каждом под центропланом и по 2 на подфюзеляжных)" = 14 FAB-250M-62 on MBD3-U6-68 (3 on each center-section holder, 2 on each fuselage holder); 8 hardpoints = 4 fuselage, 2 center section, 2 swivelling wing | research/rack_research.json `store_limits` (rackrules.store_limit, counts.Solver._store_limit): x3 on those stations not offered (status `store_limit`), the `~1983` alias families too. The airwar.ru Su-24M chart in research/charts reads 1 M-62 per centerline point; the user chose the ru.wikipedia figure. |
| Su-24 / Su-24M / Su-24KM - TASK_374 (ALM 3.7.4, user decision 2026-12-07; supersedes the W1S5 / W1S6 x2 above) | FAB-250M-62 **x1** per centerline point (W1S5, W1S6); side points W1S2 / W1S3 stay **x2**; Su-24M / Su-24KM outer swivelling pylons W1S7 / W1S8 **x2** (MBD3-U6-68, chart family fab-250~1983); MBD3-U2T(-1) removed from the Su-24 pylons (FAB-500 / RBK-500 single on the side points) | airwar.ru loading chart (A. Mikheev, su24m-2.gif): row 'ФАБ-250 М-62 16', per column 2, 3, 2, 1 + 1, 2, 3, 2 = 16; ru.wikipedia Su-24 data table '16 х 250 кг (ФАБ-250М-62, РБК-250)'; Aviapanorama 2003 '16 (16) ФАБ-250М-62'; MBD3-U2T(-1): maker / dealer data list MiG-23, MiG-29, Su-25, Su-34 only | research/rack_research.json `store_limits` (x2 on W1S5 / W1S6 not offered, status `store_limit`, the `~1983` alias too) and pylon `racks` = [SU_MBD3_U6_68]; research/su24_fuselage_373.md |
| MiG-27 centerline W1S5 (point 7) | MBD3-U2T-1 removed from the station's racks (MBD2-67U stays) | no evidence it was carried there. Russian-language check 2026-12-07: airwar.ru MiG-27: "Еще один держатель БДЗ-УМК мог монтироваться вместо центрального подфюзеляжного топливного пилона" (one more single BD3-UMK holder in place of the central fuel-tank pylon) and "подкрыльевых многозамковых держателей МБДЗ-У2Т-1" (the MBD3-U2T-1 = the underwing / glove holders); airwar.ru loading chart: MBD3-U2T-1 on points 3, 4 only; ru.wikipedia MiG-27: the centerline point usually carries the drop tank; 16va.be / military.wikireading: MBD3-2UT-1 under hardpoints 3 and 4 | research/rack_inventory_370.json wp_mig-27 W1S5 racks = [SU_MBD2_67U]. Only rejected entries existed there (FAB-500 / RBK-250 x2 failed the ground check), so nothing offered changes. The under-intake points W1S3 / W1S4 (points 1, 2) keep the rack in the inventory (same evidence, entries rejected: ground / max_kg) - left for the user. |

## Checked, not changed (the documented loads already match, or no source documents more)

| group (3.7.1 rejections) | game store vs real | official / real data | verdict |
|---|---|---|---|
| MBD3-U6-68 FAB-250 x4-x6 (276) | wp_fab-250 = FAB-250 **M-62** (its ini: "#FAB-250-M62"; 1.917 m long vs 1.92 m real, 0.269 m body) | Voenmeh-info (MBD3-U6-68 description, ru): "Авиационные бомбы типа 250М-62 подвешиваются по одной (замки 1, 4, 6) на каждой станции"; ru.wikipedia Su-24: "14 бомб ФАБ-250М-62 на ... МБДЗ-У6-68 (по 3 на каждом под центропланом и по 2 на подфюзеляжных) или 28 менее длинных ФАБ-250М-54"; also "16 x 250 kg (ФАБ-250М-62, РБК-250) или 28 x 250 kg ФАБ-250М-54"; airwar.ru Su-27: MBD3-U "до 4 бомб калибра 250 и 100 кг"; the game's own Su-24 stock: 3 per wing MBD3 (FAB250MBD3Wing) | M-62: 3 per rack (one per station: left, right, bottom) - rejections correct. Our tandem rows are 1.84 m apart; the M-62 pairs overlap 2.3-3.4 cm. 6 per rack is the shorter M-54 (1.59 m), which the game does not have. |
| CN 6-bomb rack GB-250 x4-x6 (10) | plaaf_gb-250 = 250 kg **laser-guided** bomb (mod's ammunition_names: "250kg free-fall laser-guided bomb"), 2.71 m, wing / canard tips 0.68 m across | the mod's own J-16 stock: GB-250 x3 on a TER; Sina military (2026-08-28): "以使用三联挂架为例，一般情况下，只能挂载3枚精确制导炸弹，不能挂载太大的弹种" (a triple rack generally carries only 3 precision-guided bombs); the user's photo (J-16 '1601', watermark <email removed> - looks like an edited image) shows **unguided green bombs**, front and rear triplets per rack (6 per rack) = the type-3-250 x6 already offered | GB-250 x4-x6 stay rejected; type-3-250 x6 confirmed by the photo |
| BRU-33 GBU-16 x2 (6, RAAF F/A-18F) | usn_gbu-16 450 kg, fin tips 0.67 m across, 2.1 cm overlap on the CVER | ICAS 2012 (Drobik & Tutty, DSTO/RAAF): CVER wind-tunnel stores GBU-32, GBU-38, Mk 82, Mk 83 - no GBU-16; DCS F/A-18C stores reference (secondary): BRU-33 Mk 82/83, CBU-99/100, rocket launchers | no source puts two GBU-16 on a BRU-33 - stays rejected |
| MBD3-U2T KAB-500 x2 (4, Su-27KU) | wp_kab-500l 2.91 m (real KAB-500L 3.05 m, stabiliser span 0.75 m - redstar.gr) | Voenmeh-info: MBD3-U2T-1 for "двух грузов калибра 50, 100, 250, 500 кг" (unguided calibers); no source for KAB-500L on it | stays rejected; the real (longer) bomb would not fit the 2.74 m tandem pitch either |
| CF-18 inboard MER GBU-12 x4 / x5 (2) | base-game usn_mer (not an ALM model); GBU-12 2.73 m on its 2.24 m tandem pitch (8.2 cm overlap) | GBU-12 doubles on the BRU-33 (research), no MER GBU-12 tandem load found | stays rejected (and not our model) |
| MiG-27 RBK-250 x2 (1, ground) | RBK-250 hangs 0.09 m above the ground plane (stock single 0.62 m) | 16va.be: "MBD3-2UT-1 bomb racks could carry two 250 or 500 kg bombs under hardpoints n°3 and 4" (the glove pylons); military.wikireading (МиГ-23Б): MBD3-U2T-1 on the underwing nodes, the fuselage nodes on single BD3-60-23F1 holders | the twin rack is documented for the glove pylons, not the centerline - stays rejected. Research note: rack_inventory_370 gives the MiG-27 centerline (W1S5) the MBD3-U2T; the sources above suggest it should not. |
