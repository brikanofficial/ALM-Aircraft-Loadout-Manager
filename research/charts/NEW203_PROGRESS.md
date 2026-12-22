
## b.json (20261211_065739)

### Searched
- About 15 web searches (English, Spanish, French) on armament of the Peruvian Navy AB-212ASW and ASH-3D, and on FAP Mirage 5P/5P4 missiles, bombs, racks, upgrade, weights and store masses.
- About 35 pages opened: Revista Defensa (2009, 2011, 2020), Infodefensa (2023), Pucará (2022, 2023), El Peruano (2018), the Río Negro legislature's Malvinas observatory, the Argentine Air Force news site, ACIG, Dassault, MBDA, US Navy, the EU NAVFOR data sheet, Wikipedia, and a razonyfuerza forum page quoting Tincopa (2016) and Chenel/Liébert/Moreau (2014).

### Not found
- Any Peru, Agusta or Dassault pylon load rating, so max_kg is null.
- Agusta ASH-3D-specific MTOW and empty weight; Spanish and Sikorsky SH-3D figures used instead.
- Mirage 5P centerline and fuselage-station loads: no Peruvian use of US TER/MER, French CLB4/PM3 or the British 1000 lb Mk 13 bomb. The stock items on W1S5 and W1S6 remain unverified.
- Station, rack and count for the Mk 82 Snakeye and 500 lb bombs Peru used on the Mirage 5P (kept as ai_lead).
- A Peru-specific station for the AS-30 (centerline taken from a general Mirage III/5 description).
- Masses of the JL-100, the RPK-10 and the empty 1,700 L tank; the 1,700 L heaviest counts fuel only (~0.8 kg/L).
- Peru's acquisition years for the Mk 44, Mk 46 and A244/S (cleared_from null).
- Any source putting the Mk 46 on Peru's AB-212ASW.

### Caveats
- The Tincopa and Chenel books were read only as quotes on a forum page; check against the books if possible.
- Sources conflict: Wikipedia and MiGFlug say the 5P4 used Magic, while ACIG and the books say Magic was only tested and never bought for the Mirage 5. ACIG says 5P4s flew about a dozen strike sorties in 1995; El Peruano (a retired FAP colonel writing in the official gazette) says they only stood alert.
- Three quotes are French or Portuguese (language fr/pt).
- Per-station splits were inferred from totals: one Mk 44 or LAU-68A per AB-212 side, and four torpedoes on the ASH-3D's four weapon stations, so the AM39 stations also take one.

Merge report:
- chart mgp_ab212 W1S1: 'Mk 44 torpedo' -> mk-44 (not on the station: CHART_NEW_FAMILY)
- chart mgp_ab212 W1S1: 'LAU-68A rocket launcher' matches no family
- chart mgp_ab212 W1S1: 'Mk 46 torpedo' -> mk-46 (not on the station: CHART_NEW_FAMILY)
- chart mgp_ash-3d W1S1: 'Mk 44 torpedo' -> mk-44 (not on the station: CHART_NEW_FAMILY)
- chart mgp_ash-3d W1S1: 'Mk 46 torpedo' -> mk-46 (not on the station: CHART_NEW_FAMILY)
- chart mgp_ash-3d W1S8: 'Mk 44 torpedo' -> mk-44 (not on the station: CHART_NEW_FAMILY)
- chart mgp_ash-3d W1S8: 'Mk 46 torpedo' -> mk-46 (not on the station: CHART_NEW_FAMILY)
- chart mgp_ash-3d W1S8: 'A244/S torpedo' -> a-244 (not on the station: CHART_NEW_FAMILY)
- chart mgp_mirage_5p W1S1: 'R-3S (AA-2 Atoll)' matches no family
- chart mgp_mirage_5p W1S1: 'R-13M (AA-2 Advanced Atoll)' matches no family
- chart mgp_mirage_5p W1S3: 'JL-100' matches no family
- chart mgp_mirage_5p W1S3: 'RPK-10' matches no family
- chart mgp_mirage_5p W1S3: '1,700 L drop tank' matches no family
- chart mgp_mirage_5p W1S5: 'AS-30' -> as-30 (not on the station: CHART_NEW_FAMILY)
- chart mgp_mirage_5p4 W1S1: 'R-3S (AA-2 Atoll)' matches no family
- chart mgp_mirage_5p4 W1S1: 'R-13M (AA-2 Advanced Atoll)' matches no family
- chart mgp_mirage_5p4 W1S3: '1,700 L drop tank' matches no family
- chart mgp_mirage_5p4 W1S3: 'JL-100' matches no family
- chart mgp_mirage_5p4 W1S3: 'RPK-10' matches no family
- chart mgp_mirage_5p4 W1S5: 'AS-30' -> as-30 (not on the station: CHART_NEW_FAMILY)
- G2_european_other: +4 sheet entries
- clearance mgp_ab212|LAU-68A rocket launcher: store matches no family - kept under its text
- clearance mgp_mirage_5p|R-3S (AA-2 Atoll): store matches no family - kept under its text
- clearance mgp_mirage_5p|R-13M (AA-2 Advanced Atoll): store matches no family - kept under its text
- clearance mgp_mirage_5p|JL-100: store matches no family - kept under its text
- clearance mgp_mirage_5p|RPK-10: store matches no family - kept under its text
- clearance mgp_mirage_5p|1,700 L drop tank: store matches no family - kept under its text
- clearance mgp_mirage_5p4|R-3S (AA-2 Atoll): store matches no family - kept under its text
- clearance mgp_mirage_5p4|R-13M (AA-2 Advanced Atoll): store matches no family - kept under its text
- clearance mgp_mirage_5p4|1,700 L drop tank: store matches no family - kept under its text
- clearance mgp_mirage_5p4|JL-100: store matches no family - kept under its text
- clearance mgp_mirage_5p4|RPK-10: store matches no family - kept under its text
- clearance_G2_european_other: +20 keys
- rack_research.json: +2 aircraft
- limits.csv: +4 rows

## a.json (20261211_070506)

**Searched (main sources):** BAC Pilot's Notes Part 2 for the F.53K (Kuwait, A.L.5 Mar 1975) and F.53 (BAC 53-(SA)-6, Dec 1983); the RSAF F.53/T.55 Operating Data Manual; Flight International 5 Sep 1968; the RAF Lightning F.3/T.5/F.6 Aircrew Manual (AP 101B-1003,5&6-15A, limitations and fuel chapters); Lightning Association, Thunder & Lightnings, airfighters and Wikipedia; Navy SAC charts for the F4D-1 (1954, and the Jul 1957 Sidewinder supplement) on aahs-online; the Ginter Skyray book on archive.org; NHHC; USAF SAC charts for the B-29A and B-47E-II/IV on generalstaff.org.

**Findings:** F.53/F.53K underwing pylons are cleared for one 1,000 lb bomb or one Matra launcher each; Kuwait also cleared a 540 lb retarded bomb. Kuwait's clearance names the Mk 10 1,000 lb bomb only; Saudi Arabia's names Mk 10 or Mk 13-19. Neither Pilot's Notes lists any overwing store among cleared take-off configurations, and the 42,000 lb MTOW is lower than the F.6's 45,750 lb. In the real aircraft the 2-in rocket pack (W6S1) and missile pack (W1S1) share one bay and cannot be fitted together. The F.2A was Firestreak-only (or a 2-gun ADEN pack instead of missiles), with no overwing tanks and no rocket pack.

**Not found:** empty mass of the 260 gal overwing tank (only its fuel, 2,080 lb); mass of the 2-in rocket pack; numeric pylon ratings for any type; the F.2A Aircrew Manual (AP 101B-1007-15) and its official weights; an F4D-1 NATOPS manual (I used the SAC charts instead); any F4D-1 bomb clearance (Wikipedia's 2 x 2,000 lb is unverified); the B-47E-IV empty weight (I used the E-II estimate). The eelightningsig.uk F.2A page could not be fetched, and a second fetch of the F.53 ODM failed.

Merge report:
- chart kaf_lightning_f53k W5S1: '540 lb retarded bomb' matches no family
- chart kaf_lightning_f53k W2S1: '1,000 lb MC bomb (overwing, cartridge-ejected)' -> mk-13:bomb (not on the station: CHART_NEW_FAMILY)
- chart kaf_lightning_f53k W2S1: 'Matra JL-100 SNEB rocket/fuel pod (18 x 68 mm + 50 imp gal)' matches no family
- chart raf_lightning_f2a W1S1: 'ADEN 30 mm gun pack (2 guns, replaces missile pack)' matches no family
- chart rsaf_lightning_f53 W2S1: '1,000 lb MC bomb (overwing, cartridge-ejected)' -> mk-13:bomb (not on the station: CHART_NEW_FAMILY)
- chart rsaf_lightning_f53 W2S1: 'Matra JL-100 SNEB rocket/fuel pod (18 x 68 mm + 50 imp gal)' matches no family
- chart rsaf_lightning_f53 W1S1: 'Reconnaissance pack (5 x Vinten Type 360 70 mm cameras)' matches no family
- chart usn_f4d-1 W1S2: 'Aero 1A 150 US gal drop tank' matches no family
- chart usn_f4d-1 W1S2: 'Aero 6 7-tube 2.75 in FFAR package' matches no family
- chart usn_f4d-1 W1S2: '2,000 lb GP bomb' matches no family
- chart usn_f4d-1 W1S3: 'Aero 6 7-tube 2.75 in FFAR package' matches no family
- chart usn_f4d-1 W1S4: 'Aero 6 7-tube 2.75 in FFAR package' matches no family
- chart usn_f4d-1 W1S4: 'AAM-N-3 Sparrow II' matches no family
- G2_european_other: +5 sheet entries
- G1_us_built: +1 sheet entries
- clearance kaf_lightning_f53k|540 lb retarded bomb: store matches no family - kept under its text
- clearance kaf_lightning_f53k|Matra JL-100 SNEB rocket/fuel pod (18 x 68 mm + 50 imp gal): store matches no family - kept under its text
- clearance kaf_lightning_f53k|1,000 lb MC bomb (overwing, cartridge-ejected): store matches no family - kept under its text
- clearance rsaf_lightning_f53|Reconnaissance pack (5 x Vinten Type 360 70 mm cameras): store matches no family - kept under its text
- clearance rsaf_lightning_f53|Matra JL-100 SNEB rocket/fuel pod (18 x 68 mm + 50 imp gal): store matches no family - kept under its text
- clearance rsaf_lightning_f53|1,000 lb MC bomb (overwing, cartridge-ejected): store matches no family - kept under its text
- clearance raf_lightning_f2a|ADEN 30 mm gun pack (2 guns, replaces missile pack): store matches no family - kept under its text
- clearance usn_f4d-1|Aero 1A 150 US gal drop tank: store matches no family - kept under its text
- clearance usn_f4d-1|Aero 6 7-tube 2.75 in FFAR package: store matches no family - kept under its text
- clearance usn_f4d-1|AAM-N-3 Sparrow II: store matches no family - kept under its text
- clearance usn_f4d-1|2,000 lb GP bomb: store matches no family - kept under its text
- clearance_G2_european_other: +7 keys
- clearance_G1_us_built: +4 keys
- limits.csv: +8 rows

## c.json (20261211_072458)

**Searched (about 30 searches and fetches):** Wikipedia TSR-2; AEROplane Sept 2018 (Gibson); RAF Hist. Soc. *TSR2 with Hindsight*; Thunder & Lightnings (Burke); Kopp's profile; a Nov 1962 spec and cutaway PDF; a War Thunder forum post summarizing Burke 2010, the BAC brochure and the RAAF evaluation; Wikipedia and RAF Museum pages for UK service years; RAAF, RSAF, Iranian and RN sources.
**Not found:** an official per-pylon rating (BAC stores tables); the 450 gal tank's empty mass; Burke's book text, seen only paraphrased in the forum; the RAAF evaluation text, seen only via the forum and RAF Hist. Soc.; the outer tandem pair (unconfirmed); Tychon, Bullpup and SNEB pod masses; Iranian and Saudi purchase years (SIPRI not reachable); dates for RN Bullpup, UK 2-in RP and Project E.
**Stock with no support:** SNEB for RAAF and Iran; mk-13 for Iran (use Mk 83); mk-13 for RAAF after 1967; Martel AS.37 for RSAF; AGM-84 for RSAF (no air-launched Harpoon in the period); 450 gal tank on the outer pylon (ai_lead). AGM-84 for the RN counts only by UK nation (RAF Nimrod 1982).
**Missing from stock:** WE.177A for the RN (from 1969); AS.30, Bullpup and 2-in RP pods for the RAF (planned).

Bay loads (recorded only):
- raf_tsr2_gr1: Planned: 6 x 1,000 lb GP; 2 x WE.177A in tandem or 2 x WE.177B/C side by side; 1 Red Beard (initial); 1 B43 (or B28) under Project E; 570 imp gal bay tank (Wikipedia) or 600 imp gal ferry tank (Nov 1962 spec); recce pack; AJ.168 datalink pod. A triple 1,000 lb fit was mock-up tested. Bay rated 6,000 lb. Sources: faaaa AEROplane PDF, en.wikipedia.org/wiki/BAC_TSR-2, cloudfront Nov 1962 spec PDF, warthunder forum. BL755 in the bay is what-if.
- raf_tsr2_gr2: as raf_tsr2_gr1
- rn_tsr2_s1: RAF bay design with UK stores: 6 x 1,000 lb, 2 x WE.177A (RN from 1969), Red Beard (in service until 1971, airsciences); BL755 is what-if.
- raaf_tsr2_gr52: RAF bay. Per the forum, the 1963 RAAF evaluation listed 6 x 1,000 lb internal; its report gave up to 16,000 lb of bombs (RAF Hist. Soc. PDF). RAAF stores: M117 and Mk 82 are what-if; British 1,000 lb only to 1967.
- rsaf_tsr2_gr51: RAF bay with Saudi 1,000 lb bombs (Lightning, Tornado); BL755 is what-if.
- iiaf_tsr2_gr50: RAF bay with Iranian Mk 83, M117 and Mk 82 (what-if).
- iriaf_tsr2_gr50: as iiaf_tsr2_gr50

Merge report:
- chart raf_tsr2_gr1 W2S1: 'AS.30' -> as-30 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S1: 'AGM-12B Bullpup' -> agm-12 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S1: '2-in RP rocket pod (36-tube)' matches no family
- chart raf_tsr2_gr1 W2S1: 'Martel AJ.168' matches no family
- chart raf_tsr2_gr1 W2S1: 'Tychon' matches no family
- chart raf_tsr2_gr1 W2S1: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S1: 'ALARM' matches no family
- chart raf_tsr2_gr1 W2S1: 'Paveway II (1,000 lb LGB)' -> gbu-16 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S1: 'Sea Eagle' matches no family
- chart raf_tsr2_gr1 W2S2: 'B43 (Project E)' matches no family
- chart raf_tsr2_gr1 W2S2: 'AS.30' -> as-30 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S2: 'AGM-12B Bullpup' -> agm-12 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S2: 'Tychon' matches no family
- chart raf_tsr2_gr1 W2S2: 'Martel AJ.168' matches no family
- chart raf_tsr2_gr1 W2S2: '2-in RP rocket pod (36-tube)' matches no family
- chart raf_tsr2_gr1 W2S2: 'Sea Eagle' matches no family
- chart raf_tsr2_gr1 W2S2: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S2: 'Paveway II (1,000 lb LGB)' -> gbu-16 (not on the station: CHART_NEW_FAMILY)
- chart raf_tsr2_gr1 W2S2: 'ALARM' matches no family
- chart raaf_tsr2_gr52 W2S1: 'Mk 82 (500 lb)' -> mk-82 (not on the station: CHART_NEW_FAMILY)
- chart raaf_tsr2_gr52 W2S1: 'M117 (750 lb)' -> m-117 (not on the station: CHART_NEW_FAMILY)
- chart raaf_tsr2_gr52 W2S2: 'Mk 82 (500 lb)' -> mk-82 (not on the station: CHART_NEW_FAMILY)
- chart raaf_tsr2_gr52 W2S2: 'Mk 84 (2,000 lb)' -> mk-84 (not on the station: CHART_NEW_FAMILY)
- chart raaf_tsr2_gr52 W2S2: 'Martel AJ.168' matches no family
- chart raaf_tsr2_gr52 W2S2: 'GBU-10/GBU-12 Paveway II' -> gbu-10 (not on the station: CHART_NEW_FAMILY)
- chart raaf_tsr2_gr52 W2S2: 'AS.30' -> as-30 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S1: 'AGM-65A/B Maverick' -> agm-65 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S1: 'AGM-45 Shrike' -> agm-45 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S1: 'ALARM' matches no family
- chart rsaf_tsr2_gr51 W2S1: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S2: 'Sea Eagle' matches no family
- chart rsaf_tsr2_gr51 W2S2: 'AGM-65A/B Maverick' -> agm-65 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S2: 'AGM-45 Shrike' -> agm-45 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S2: 'GBU-10/12 / Paveway II' -> gbu-10 (not on the station: CHART_NEW_FAMILY)
- chart rsaf_tsr2_gr51 W2S2: 'ALARM' matches no family
- chart rsaf_tsr2_gr51 W2S2: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S1: 'Mk 83 (1,000 lb)' -> mk-83 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S1: 'M117 (750 lb)' -> m-117 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S1: 'Mk 82 (500 lb)' -> mk-82 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S1: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S1: 'AGM-45 Shrike' -> agm-45 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S2: 'Mk 83 (1,000 lb)' -> mk-83 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S2: 'M117 (750 lb)' -> m-117 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S2: 'Mk 82 (500 lb)' -> mk-82 (not on the station: CHART_NEW_FAMILY)
- chart iiaf_tsr2_gr50 W2S2: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- G2_european_other: +6 sheet entries
- clearance raf_tsr2_gr1|2-in RP rocket pod (36-tube): store matches no family - kept under its text
- clearance raf_tsr2_gr1|Tychon: store matches no family - kept under its text
- clearance raf_tsr2_gr1|Martel AJ.168: store matches no family - kept under its text
- clearance raf_tsr2_gr1|B43 (Project E): store matches no family - kept under its text
- clearance raf_tsr2_gr1|Sea Eagle: store matches no family - kept under its text
- clearance raf_tsr2_gr1|ALARM: store matches no family - kept under its text
- clearance raf_tsr2_gr2|(all): store matches no family - kept under its text
- clearance raaf_tsr2_gr52|1,000 lb GP Mk I (British): store matches no family - kept under its text
- clearance raaf_tsr2_gr52|Martel AJ.168: store matches no family - kept under its text
- clearance rsaf_tsr2_gr51|Sea Eagle: store matches no family - kept under its text
- clearance rsaf_tsr2_gr51|ALARM: store matches no family - kept under its text
- clearance iriaf_tsr2_gr50|(all): store matches no family - kept under its text
- clearance_G2_european_other: +31 keys
- racks raf_tsr2_gr1 W2S2: not in the rack table: ["tandem twin carrier, 2 x 1,000 lb ('NATO twin suspension', planned)", 'multiple carrier, 4 x 1,000 lb (structural study, not designed)']
- racks raf_tsr2_gr1 W2S1: not in the rack table: ['tandem twin carrier (ai_lead)']
- racks rsaf_tsr2_gr51 W2S2: not in the rack table: ['RSAF Lightning F.53 side-by-side twin adapter (2 x 1,000 lb or 2 x Matra 155)']
- racks rsaf_tsr2_gr51 W2S1: not in the rack table: ['same twin adapter for 2 x Matra 155 (ai_lead)']
- rack_research.json: +5 aircraft
- limits.csv: +7 rows

## c_rn.json (20261211_072953)

**Searched (2 searches, 2 fetches):** Wikipedia (Buccaneer, Sea Vixen, Sea Harrier, Scimitar, 2-inch RP); Sea Harrier dates for Sea Eagle, BL755 and AIM-9; RN dates for Bullpup and Martel. Verification fetch of Goebel (Buccaneer), Dunsfold (Sea Harrier), radfanhunters (FAA), T&L Sea Vixen and IWM.
**Not found:** an RN date for AS.37 alone; the RN Sidewinder adoption year (Scimitar era); an RN BL755 date before 1982; masses for Bullpup and the 2-in pod; RN dates for Red Beard.
**Stock flags:** drop AGM-84 for the RN (never air-launched by the RN). SNEB is doubtful for the RN; use the RN's own 2-in RP pod instead. Add WE.177A, Bullpup, 2-in RP, AJ.168, BL755, Sea Eagle and AIM-9. The Buccaneer triple and double ejector racks are the RN's own multiple carriers.

Bay loads (recorded only):
- rn_tsr2_s1: RAF bay design (6,000 lb) with RN stores: 6 x 1,000 lb; 2 x WE.177A (RN from 1969); Red Beard (the bay was sized for it; RN Buccaneers carried it internally from 1965). BL755 in the bay is what-if.

Merge report:
- chart rn_tsr2_s1 W2S1: '500 lb MC bomb' matches no family
- chart rn_tsr2_s1 W2S1: '2-in RP rocket pod (36-tube)' matches no family
- chart rn_tsr2_s1 W2S1: 'AGM-12B Bullpup' -> agm-12 (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S1: 'Martel AJ.168' matches no family
- chart rn_tsr2_s1 W2S1: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S1: 'AIM-9G/L Sidewinder' -> aim-9 (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S1: 'Sea Eagle' matches no family
- chart rn_tsr2_s1 W2S2: '500 lb MC bomb' matches no family
- chart rn_tsr2_s1 W2S2: 'WE.177A' -> we-177 (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S2: 'Red Beard' -> tsr_red_beard (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S2: '2-in RP rocket pod (36-tube)' matches no family
- chart rn_tsr2_s1 W2S2: 'AGM-12B Bullpup' -> agm-12 (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S2: 'Martel AJ.168' matches no family
- chart rn_tsr2_s1 W2S2: 'BL755' -> bl-755 (not on the station: CHART_NEW_FAMILY)
- chart rn_tsr2_s1 W2S2: 'Sea Eagle' matches no family
- G2_european_other: +1 sheet entries
- clearance rn_tsr2_s1|500 lb MC bomb: store matches no family - kept under its text
- clearance rn_tsr2_s1|2-in RP rocket pod (36-tube): store matches no family - kept under its text
- clearance rn_tsr2_s1|Martel AJ.168: store matches no family - kept under its text
- clearance rn_tsr2_s1|Martel AS.37: store matches no family - kept under its text
- clearance rn_tsr2_s1|Sea Eagle: store matches no family - kept under its text
- clearance rn_tsr2_s1|Matra 155 SNEB pod: store matches no family - kept under its text
- clearance_G2_european_other: +12 keys
- racks rn_tsr2_s1 W2S2: not in the rack table: ['Buccaneer triple ejector rack (3 x 1,000 lb; came with the Martel pylons, never used in practice)', 'Buccaneer double ejector rack (2 x 500 lb; used occasionally)']
- racks rn_tsr2_s1 W2S1: not in the rack table: ['Buccaneer double ejector rack (2 x 500 lb)']
- rack_research.json: +1 aircraft

## Follow-up fixes (2026-12-11, after the merges)
- rack_research.json: status added to the 13 new pylons (sourced, or assumed where max_kg is assumed).
- clearance: raf_tsr2_gr2 and iriaf_tsr2_gr50 got their twin's keys (the "(all)" placeholder did nothing). RAF TSR-2 agm-12 and as-30 -> never (requirement went Bullpup, then AS.30 in 1962, then Martel; forum post citing TSR2 Britain's Lost Bomber, Wikipedia BAC TSR-2). raaf gbu-10 1985 (ADF-Serials, Pave Tack). rsaf agm-45 / agm-65 / gbu-10 1974 (aircraftinformation.info, Saudi F-5E/F page). iiaf / iriaf m-117 / mk-82 / mk-83 1968 (iiaf.net, first F-4D).
