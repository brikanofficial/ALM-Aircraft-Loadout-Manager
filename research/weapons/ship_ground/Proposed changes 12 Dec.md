# Proposed changes, Dec 12, 2026 (waiting for your yes)

Nothing below has been written yet. Years: Year used (S), IOC (Q), FOC (R), First test (P). "–" is a blank cell. Each changed row is written as one block of cells, named in the "Cells" column; cells in that block that do not change are rewritten with their current value.

## 1. Ship and ground weapon master list (Claude Sheet)

From the low-confidence pass (L01-L10 and fixes). Cells: P:X of each row (First test to "Date leans on a platform?"); changed cells are shaded, as in the platform pass. Also added: a new tab "Low-confidence pass 12 Dec" (one line per changed row) and one README line after the last one. The .xlsx copy on your PC gets the same changes.

| Tab | Cells | Store | Year used | IOC | FOC | First test | Confidence | Why |
|---|---|---|---|---|---|---|---|---|
| Countermeasures | P28:X28 | usn_mk216_chaff | – → **1991** | – | – → **1993** | – | low | Mk 216 chaff: GAO shows fleet use in FY1991, so in service by 1991 (upper bound). Low. |
| Guns and shells | P20:X20 | ger_cal_762 | 1959 | 1959 | 1961 | 1958 | low → medium | 7.62 mm (Germany): 1959 stays; confidence up (H&K: first 7.62 NATO weapon, the G3, delivered to the Bundeswehr 1959). |
| Guns and shells | P57:X57 | wp_cal_100mm_d10 | 1975 → **1978** | – → **1978** | 1977 → **1980** | – | low → medium | 3BK17M (100 mm D-10): Shirokorad's D-10 ammunition table gives 1978. |
| Guns and shells | P62:X62 | wp_cal_76mm_d56 | 1955 | 1955 | 1957 | – | low → medium | BK-354M (76 mm D-56T): 1955 stays; confidence up (second source: production from 1955). |
| Guns and shells | P87:X87 | usn_cal_30mm_abm | 2021 → **2020** | 2021 → **2020** | 2023 → **2022** | – → **2010** | low → medium | Mk 310 PABM-T: Army service rounds in war stock by Nov 2020; naval qualification began 2010 (first test). |
| Guns and shells | P88:X88 | usn_cal_35mm | 2002 | – | 2004 | 2002 | low → medium | 35 mm Millennium (what-if): 2002 test year stays; confidence up (FBE-J live fire 2002 confirmed). |
| Guns and shells | P91:X91 | usn_cal_406mm_icm | 1980 → **1984** | – | 1982 → **1986** | 1968 | low | 16-inch ICM Mk 144: NavWeaps gives "about 1984" (the Mk 19 bodies were reconditioned after a 1981 inventory). Still approximate. |
| Guns and shells | P97:X97 | usn_cal_155mm | 1959 → **1942** | 1959 → **1942** | 1961 → **1944** | – | low → medium | 155 mm M107: the Dec 1942 Ordnance manual already lists it as Standard; Wikipedia's 1958/59 is wrong. |
| Guns and shells | P98:X98 | usn_cal_105mm | 1980 → **1984** | 1980 → **1984** | 1982 → **1986** | – | low → medium | 105 mm: dated as the M456A2 HEAT of the row name (Army materiel release Mar 1984). The game file comment says M774 APFSDS-T (about 1981). **Decision 2.** |
| Surface-to-air missiles | P16:X16 | ger_idas | 2029 | 2029 | 2031 | 2008 | low → medium | IDAS: 2029 stays (projected); confidence up: Bundestag approved development Dec 2024, procurement list says delivery from 2029. |
| Surface-to-air missiles | P17:X17 | ger_iris-t_slx | 2029 → **–** | 2029 → **–** | 2031 → **–** | – | low | IRIS-T SLX: no German plan. The German Navy ordered IRIS-T SLM for the F125 (Oct 2026); 2029 is only Diehl's production plan. **Decision 1.** |
| Surface-to-air missiles | P106:X106 | usn_rim-72c | 1970 → **1972** | – | 1972 → **1974** | 1970 → **1972** | low | Sea Chaparral: the "early 1970s" evaluation is now its documented first installation, USS Floyd B. Parks, 1972 (test; the USN never adopted it, only Taiwan bought the RIM-72C). |
| Surface-to-air missiles | P140:X140 | usn_rim-67c | 1986 | 1986 | 1988 | 1982 | low → medium | SM-2ER Block II: 1986 stays; confidence up (DOT&E: full production approved Dec 1986). |
| Surface-to-air missiles | P162:X162 | usn_rim-66n | 2021 | 2021 | 2023 | 2020 → **–** | low | SM-2 Block IIIAZ: first test 2020 cleared; that Zumwalt firing used Block IIIA. |
| Surface-to-surface missiles | P9:X9 | plan_hy-4 | 1985 | – → **1985** | 1987 | – | low → medium | HY-4: 1985 stays, now a service entry (CRS 2000: coastal HY-4 in service since 1985); confidence up. |
| Surface-to-surface missiles | P13:X13 | fr_mm-39 | 1981 | 1981 | 1983 | – | low → medium | MM.39 (what-if store): 1981 stays (MM40 Block 1 basis); confidence up. |
| Surface-to-surface missiles | P16:X16 | fr_sm39 | 1990 → **1985** | – → **1985** | 1992 → **1987** | – | low → medium | SM39 base store had the Block 2 year; its own service entry on French submarines is 1985. |
| Surface-to-surface missiles | P29:X29 | is_gabriel_3 | 1982 | 1982 | 1984 | – | low → medium | Gabriel Mk 3: 1982 stays; confidence up (Hebrew Wikipedia, Jane's, USNI 1983). |
| Surface-to-surface missiles | P65:X65 | swe_rbs15_mk4 | 2024 → **2028** | 2024 → **2028** | 2026 → **2030** | – | low | RBS 15 Mk4: the mid-2020s projection passed unfielded (Försvarsmakten, Dec 2025: "kommande"). New projection 2028 = end year of the anti-ship missile procurement in the Armed Forces' 2025 annual report (the row does not name the Mk4). **Decision 4.** |
| Surface-to-surface missiles | P78:X78 | usn_ugm-84g | 1999 → **–** | 1999 → **–** | 2001 → **–** | 1996 | low | UGM-84G: the USN withdrew submarine Harpoons in 1997, before Block 1G existed (1999). Never received. **Decision 1.** |
| Surface-to-surface missiles | P79:X79 | usn_rgm-84l | 2002 → **–** | 2002 → **–** | 2004 → **–** | 2001 | low → medium | RGM-84L Block II: the USN never bought Block II (export only; designation-systems, Boeing). **Decision 1.** |
| Surface-to-surface missiles | P83:X83 | usn_rgm-109m | 2025 | 2025 | 2027 | – | low → medium | Maritime Strike Tomahawk (surface): 2025 stays; confidence up (SAR: early operational capability Q4 FY2025; Naval News). |
| Surface-to-surface missiles | P84:X84 | usn_rgm-84q | 2018 → **–** | 2018 → **–** | 2020 → **–** | 2017 → **–** | low → medium | RGM-84Q-4 Block II+ ER: no USN surface buy; the 2018 deliveries were air-launched AGM-84N, and the USN chose NSM. Finland bought the RGM-84Q-4. **Decision 1.** |
| Surface-to-surface missiles | P85:X85 | usn_ugm-109e5a | 2025 | 2025 | 2027 | – | low → medium | Maritime Strike Tomahawk (submarine store): 2025 stays (same round); confidence up. |
| Torpedoes | P11:X11 | fr_f17p | 1985 → **1988** | 1985 → **1988** | 1987 → **1990** | 1981 → **1986** | low → medium | F17P: 1985 was the export Mod 1 (Pakistan); the French Navy's F17P Mod 2 entered service 1988 (Mer et Marine, fr.wikipedia, two tables). First test 1986. |
| Torpedoes | P37:X37 | mm_a244s_ship | – → **1984** | – → **1984** | – → **1986** | 1975 | low | A.244/S: maker's in-service year 1984; Italian Navy use documented (Artigliere class). Low. |

Every row above also gets its Date basis (T) rewritten or extended with the new evidence, and new links added to Date sources (V).

## 2. ALM master weapon and equipment list (Claude Sheet)

From the platform re-check of the 22 airframe-carried items and the three open items (A01-A03). Cells: P:V of each row (First test to Date sources; Game IOC / FOC is rewritten unchanged). No shading (the ALM Sheet has none).

| Tab | Cells | Store | Year used | IOC | FOC | First test | Why |
|---|---|---|---|---|---|---|---|
| Air-to-air missiles | P19:V19 | mbda_meteor_mod | 2016 → **2030** | 2016 → **2030** | 2018 → **2032** | – → **2025** | Never in service: projected year (early 2030s) and first test 2025, no longer the base Meteor's 2016. |
| Air-to-surface missiles | P91:V91 | sov_mi24d_9m17p, sov_mi8tv_9m17p | 1969 → **1972** | 1969 → **1972** | 1973 | – → **1970** | Adoption May 1972 after 1970 state trials (1969 was development); FOC 1973 is now the missile's own series production. |
| Air-to-surface missiles | P95:V95 | spa_agm-114m | 2002 → **2015** | 2002 → **–** | 2004 → **2017** | – | The 2002 date was the helicopter's; the missiles came after a 2003 order. 2015 is an upper bound (approximate), so the IOC cell is cleared. |
| Rockets | P8:V8 | gre_hvar | 1952 → **1949** | 1952 → **1949** | 1954 → **1951** | – | Rockets were fired in combat in Aug 1949 (type inferred); 1952 was the F-84G's date. |
| Pods and racks | P39:V39 | gre_hvar_rack | 1952 → **1949** | 1949 → **–** | 1954 → **1951** | – | Follows its contents (gre_hvar, now 1949); the carrier's Helldiver proxy in the IOC cell is cleared. |
| Pods and racks | P38:V38 | fr_gun_pod | 2022 → **2025** | 2022 → **2025** | 2025 → **2026** | 2018 | Dated from the pod's own first operational use (Mar 2025) instead of the aircraft's 2022 arrival; FOC = fleet complete Jun 2026. |
| Pods and racks | P76:V76 | mr_viggen_m70_pod, mr_gripen_m70_pod | 1971 → **1970** | 1971 → **1970** | 1973 → **1972** | – | No own record found; dated like its m/70 rocket (designation year) instead of the AJ 37's 1971 delivery. |
| Air-to-surface missiles | P39:V39 | fr_am-39_blk2_mod1 | 1992 | 1992 | 1994 | – | No Mod 1 record of its own; Mod 1 is the baseline Block 2 (built since 1992). Confidence down to low. |
| Pods and racks | P112:V112 | usn_alq-99 | 1971 | 1971 | 1973 | 1968 | Same years; now sourced to the jamming system's own IOC declaration, not the aircraft. |
| Pods and racks | P70:V70 | spa_av-8b_gau12 | 1987 | 1987 | 1988 | – | Still the aircraft's date (no own record); confidence down to low. |
| Pods and racks | P78:V78 | mr_viggen_m71_rack4 | 1971 | 1971 | 1973 | – | Same year (its contents agree); no own record; confidence down to low. |
| Pods and racks | P29:V29 | fr_tv-ct_cldp | 1993 | 1993 | 1995 | 1988 | Same year; pod and aircraft dates coincide, no own record; confidence down to low. |
| Rockets | P2:V2 | adf_fz90 | 2004 | 2004 | 2006 | 2004 | Still the helicopter's date (no own record); confidence down to low. |

The ALM rows of the other airframe-carried items keep their dates: no record of the weapon itself was found, and their Date basis already names the aircraft as a proxy or fallback. Those rows are: Rockets 20 (2-inch RP, Sea Vixen), Torpedoes 2-3 (Mk 43, Mk 30, Canada), Pods and racks 12-13 (QJK-99, Z-9WZ), 35 (CC420, Mirage F1B), 41 (BOZ-102, Tornado), 51 (MBD2-67U, MiG-21M), 67 (UB-16-57KV, Mi-4AV), and AAM 38 (Sky Flash, Italy), which SIPRI already dates from the missiles' own deliveries.

## 3. Your decisions

1. **Never received, so no year** (your rule): ship/ground RGM-84L, RGM-84Q-4 and UGM-84G (US) and IRIS-T SLX (Germany) go blank, like SST-4 (Germany) already is. Say if you would rather keep a year on any.
2. **US 105 mm row**: dated as the M456A2 HEAT of its name (1984). If the store is really the M774 APFSDS-T of the file comment, about 1981 fits better.
3. **Spanish Navy Hellfire (ALM)**: 2015 is only an upper bound (missiles seen in 2015; ordered 2003). Spain shows AGM-114K/R, never the AGM-114M of the store's label, so a strict reading of the exact-variant rule would leave it blank. The SIPRI register could pin the delivery year (it blocks bots; see 4 below).
4. **RBS 15 Mk4**: projected 2028 rests on an annual-report line that does not name the Mk4.
5. **Meteor with cropped fins**: "early 2030s" read as 2030.
6. **Rocket pod m/70**: 1970 from its designation (as its rocket); the research itself found no record and would have kept the AJ 37's 1971.
7. **m/49B rockets (ALM Rockets 16 and 19)**: not changed. They keep 1955, the Lansen upper bound. The research found the m/49 family in use on the A 29B from 1953 but nothing for the B; 1953 is possible (their two load-package rows, Pods and racks 74 and 86, would follow).
8. **AM39 Block 2 Mod 1**: de.wikipedia calls Mod 1 the baseline Block 2, built since 1992, so ALM row 40 (your assumed Mod 0) may be the same missile.

## 4. Not done, or blocked

- **Batch L11 (9 torpedo rows) was stopped by an API safeguard** and not re-run: Italy G6e (mm_g6e) and S.I. 270 (mm_si270_tipo_i), TEST-71M-NK, and US Mk 14, Mk 16, Mk 37E, Mk 46 Mod 1, Mk 54 Mod 2, Mk 58. They stay as they are.
- Pages the research could not open (bot blocks); I can open them in the built-in browser pane if you say so: SIPRI arms-transfer register (Spanish Hellfire, Italian Sky Flash), US Navy RAM fact file and FY2025 Navy weapons budget book (RAM Block 2B), Italian Navy NAVARM pages (Vulcano BER), two Chinese forum/blog pages (Yu-1G).
