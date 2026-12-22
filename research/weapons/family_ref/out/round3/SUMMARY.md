# Round 3: edits for the live sheets

Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, each on the latest revision; each file name gives the revision its first update goes on.

Base: the live state after round 2 (master rev 228; workbooks 01=25, 02=25, 03=21, 04=7, 05=11, 06=4, 07=12, 08=21, 09=5, 10=5). `famref.round3.live_after_round2` rebuilds the round-2 model from round 2's inputs, checks that its edit files equal out/round2 as sent (commit 93816c9), and replays the sent master edits (writes, then the block sorts). Every edit below is a diff from that state.

Inputs: results `research/round3/results/r3_01.tsv`, `research/round3/results/r3_02.tsv`, `research/round3/results/r3_03.tsv`, `research/round3/results/r3_04.tsv`, `research/round3/results/r3_05.tsv`, `research/round3/results/r3_06.tsv`, `research/round3/applied_lines.tsv`; corrections `research/round3/corrections.tsv`; drops `research/round3/drop.tsv`; ruling tags `research/round3/decisions.tsv`.

Built with: `python3 -m famref.round3 build research/round3/results/r3_01.tsv research/round3/results/r3_02.tsv research/round3/results/r3_03.tsv research/round3/results/r3_04.tsv research/round3/results/r3_05.tsv research/round3/results/r3_06.tsv research/round3/applied_lines.tsv`

| File | Target | Send on revision | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `master.base228.json` | master list (category tabs) | 228 | 2 | 109 | 109 | 242 | 0 | 0 |
| `glossary_master.base230.json` | master list, Glossary tab | 230 | 1 | 10 | 10 | 11 | 0 | 0 |
| `01.base25.json` | workbook 01 Air-to-air missiles | 25 | 1 | 18 | 33 | 78 | 2 | 3 |
| `02.base25.json` | workbook 02 Air-to-surface missiles | 25 | 2 | 15 | 117 | 144 | 15 | 12 |
| `03.base21.json` | workbook 03 Bombs | 21 | 2 | 49 | 94 | 264 | 13 | 2 |
| `08.base21.json` | workbook 08 Pods and racks | 21 | 2 | 41 | 83 | 212 | 14 | 0 |

Workbooks 04, 05, 06, 07, 09, 10 do not change. The master file sends its cell writes first; a last update re-sorts the touched guidance blocks, if any. The master Glossary file also goes to the master list (its Glossary tab): send it after the master file, on the revision that one ends on. In each workbook file the page edits come first (each sheet bottom-up), then the Glossary writes.

## Step 1: split_own and move_designer (before the results)

These corrections run first, so that own-use result lines find their own rows (ruling 1) and designer lines find the designer's row (ruling 25).

- Air-to-air missiles / AIM-9: removed before row 148: AIM-9P-3 / USA / IOC 1983
- Air-to-air missiles / AIM-9: added, after row 148: AIM-9P-3 / (United States) / IOC 1983 (https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…)
- Air-to-air missiles / AIM-9: added, after row 151: AIM-9P-3 / USA / IOC 1983 (https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…)
- Air-to-air missiles / Meteor: removed before row 3: Meteor / GBR / IOC 2016
- Air-to-air missiles / Meteor: added, after row 3: Meteor / (United Kingdom) / IOC 2016 (https://www.saab.com/newsroom/press-releases/2016/gripen-le…)
- Air-to-air missiles / Meteor: added, after row 6: Meteor / GBR / IOC 2016 (https://www.saab.com/newsroom/press-releases/2016/gripen-le…)
- Bombs / GBU-49: removed before row 3: GBU-49 / USA / IOC 2007
- Bombs / GBU-49: added, after row 3: GBU-49 / (United States) / IOC 2007 (https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…)
- Bombs / GBU-49: added, after row 6: GBU-49 / USA / IOC - (own-use dates: research pending)
- Bombs / KB 44: removed before row 3: KB 44 / (Italy) / IOC -
- Bombs / KB 44: added, after row 3: KB 44 / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Bombs / STABO: removed before row 3: STABO / (Italy) / IOC -
- Bombs / STABO: added, after row 3: STABO / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- master Bombs row 14 (am_kb44): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- master Bombs row 15 (am_stabo): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- workbook 03 Glossary row 42 (KB 44): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- workbook 03 Glossary row 60 (STABO): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)

## By ruling

Each line below is one applied result or correction line; its changes are listed with the row numbers just before and after that line (the live row numbers are under "Live sheet changes").

### Ruling 1: Designer's-own rows: the designer row keeps the first delivery anywhere with no code, an own row carries the code (split_own: AIM-9P-3, Meteor, GBU-49)

- correction line 2: split_own 01 / AIM-9 / AIM-9P-3 / USA: USA moves from the designer row to a new own row under AIM-9P-3 (1983/1985); the designer row keeps 1983/1985 with no code
  - Air-to-air missiles / AIM-9: removed before row 148: AIM-9P-3 / USA / IOC 1983
  - Air-to-air missiles / AIM-9: added, after row 148: AIM-9P-3 / (United States) / IOC 1983 (https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…)
  - Air-to-air missiles / AIM-9: added, after row 151: AIM-9P-3 / USA / IOC 1983 (https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…)
- correction line 4: split_own 03 / GBU-49 / GBU-49 / USA = 'pending': USA moves from the designer row to a new own row under GBU-49 (research pending); the designer row keeps 2007/2009 with no code
  - Bombs / GBU-49: removed before row 3: GBU-49 / USA / IOC 2007
  - Bombs / GBU-49: added, after row 3: GBU-49 / (United States) / IOC 2007 (https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…)
  - Bombs / GBU-49: added, after row 6: GBU-49 / USA / IOC - (own-use dates: research pending)
- correction line 7: set 01 / AIM-9 / AIM-9P-3 / USA|designer ioc = '1977': ioc 1983 -> 1977; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
  - Air-to-air missiles / AIM-9 row 148 (AIM-9P-3 / (United States) / IOC 1977): IOC 1983 -> 1977
  - master Air-to-air missiles row 45 (usaf_aim-9p-3): ioc 1983 -> 1977
  - master Air-to-air missiles row 52 (swe_rb24j, mr_viggen_rb24j): ioc 1983 -> 1977
- correction line 8: set 01 / AIM-9 / AIM-9P-3 / USA|designer foc = '1979': foc 1985 -> 1979; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
  - Air-to-air missiles / AIM-9 row 148 (AIM-9P-3 / (United States) / IOC 1977): FOC 1985 -> 1979
  - master Air-to-air missiles row 45 (usaf_aim-9p-3): foc 1985 -> 1979
  - master Air-to-air missiles row 52 (swe_rb24j, mr_viggen_rb24j): foc 1985 -> 1979
- correction line 9: set 01 / AIM-9 / AIM-9P-3 / USA|designer confidence = 'High': confidence 'Medium' -> 'High' (page only)
  - Air-to-air missiles / AIM-9 row 148 (AIM-9P-3 / (United States) / IOC 1977): Confidence 'Medium' -> 'High'
- correction line 10: set 01 / AIM-9 / AIM-9P-3 / USA|designer date_basis = 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at fi…': date_basis 'first delivery 1983 (SIPRI register: earliest deliveries named as the…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at fi…'; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
  - Air-to-air missiles / AIM-9 row 148 (AIM-9P-3 / (United States) / IOC 1977): Date basis 'first delivery 1983 (SIPRI register: ea…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export m…'
  - master Air-to-air missiles row 45 (usaf_aim-9p-3): date_basis 'first delivery 1983 (SIPRI register: earliest del…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at first; US fo…'
  - master Air-to-air missiles row 52 (swe_rb24j, mr_viggen_rb24j): date_basis 'first delivery 1983 (SIPRI register: earliest del…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at first; US fo…'
- correction line 11: set 01 / AIM-9 / AIM-9P-3 / USA|designer sources = 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://…': sources 'https://armstransfers.sipri.org/ArmsTransfer/TransferRegister [ioc] h…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://…'; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
  - Air-to-air missiles / AIM-9 row 148 (AIM-9P-3 / (United States) / IOC 1977): Sources / notes 'https://armstransfers.sipri.org/ArmsTra…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] …'
  - master Air-to-air missiles row 45 (usaf_aim-9p-3): date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://sv.wikiped…'
  - master Air-to-air missiles row 52 (swe_rb24j, mr_viggen_rb24j): date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://sv.wikiped…'

### Ruling 2: Meteor: the designer row (MBDA UK) and the UK master row move to 2014, Spain's first delivery (2014–2020); the RAF's dates go on the GBR own row

- correction line 3: split_own 01 / Meteor / Meteor / GBR: GBR moves from the designer row to a new own row under Meteor (2016/2018); the designer row keeps 2016/2018 with no code
  - Air-to-air missiles / Meteor: removed before row 3: Meteor / GBR / IOC 2016
  - Air-to-air missiles / Meteor: added, after row 3: Meteor / (United Kingdom) / IOC 2016 (https://www.saab.com/newsroom/press-releases/2016/gripen-le…)
  - Air-to-air missiles / Meteor: added, after row 6: Meteor / GBR / IOC 2016 (https://www.saab.com/newsroom/press-releases/2016/gripen-le…)
- correction line 15: set 01 / Meteor / Meteor / GBR|designer ioc = '2014': ioc 2016 -> 2014; master mbda_meteor, eu_meteor
  - Air-to-air missiles / Meteor row 3 (Meteor / (United Kingdom) / IOC 2014): IOC 2016 -> 2014
  - master Air-to-air missiles row 88 (mbda_meteor, eu_meteor): ioc 2016 -> 2014
- correction line 16: set 01 / Meteor / Meteor / GBR|designer foc = '2020': foc 2018 -> 2020; master mbda_meteor, eu_meteor
  - Air-to-air missiles / Meteor row 3 (Meteor / (United Kingdom) / IOC 2014): FOC 2018 -> 2020
  - master Air-to-air missiles row 88 (mbda_meteor, eu_meteor): foc 2018 -> 2020
- correction line 17: set 01 / Meteor / Meteor / GBR|designer sources = 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…': sources 'https://www.saab.com/newsroom/press-releases/2016/gripen-leads-the-wo…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…'; master mbda_meteor, eu_meteor
  - Air-to-air missiles / Meteor row 3 (Meteor / (United Kingdom) / IOC 2014): Sources / notes 'https://www.saab.com/newsroom/press-rel…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor …'
  - master Air-to-air missiles row 88 (mbda_meteor, eu_meteor): date_sources 'https://www.saab.com/newsroom/press-releases/2016…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://as.com/act…'
- correction line 18: set 01 / Meteor / Meteor / GBR|designer date_basis = 'first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries …': date_basis 'service entry 2016; FOC = IOC + 2; Europe (MBDA) store: first service…' -> 'first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries …'; master mbda_meteor, eu_meteor
  - Air-to-air missiles / Meteor row 3 (Meteor / (United Kingdom) / IOC 2014): Date basis 'service entry 2016; FOC = IOC + 2; Euro…' -> 'first delivery to anyone: Spain (Ejército del Aire) 2014; d…'
  - master Air-to-air missiles row 88 (mbda_meteor, eu_meteor): date_basis 'service entry 2016; FOC = IOC + 2; Europe (MBDA) …' -> 'first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries 2014–2020'

### Ruling 3: The SIPRI five are researched first (r3_01); a designer row moves only where the earlier delivery is confirmed for that exact variant

- No line is tagged with this number; see its title.

### Ruling 4: Alternate names: verified ones go in the Local designation column (page column D) of the designer rows; the master's Native column stays empty

- No line is tagged with this number; see its title.

### Ruling 5: Generic mod-built racks stay undated, with no research (undated_skipped.tsv)

- No line is tagged with this number; see its title.

### Ruling 6: Door-gun mounts (2 × M2HB, 4 × M2HB) stay undated; their basis gets the owner's note

- correction line 19: out_of_scope 08 / 2 × M2HB / 2 × M2HB / GBR = 'guns are out of scope (owner, Dec 2026); no date researched': Date basis 'n/a; Royal Navy Wessex (HAS.1/HAS.3/HU.5) door guns documented only a…' -> 'guns are out of scope (owner, Dec 2026); no date researched; Royal Na…'; master rn_wessex_2xm2hb
  - Pods and racks / 2 × M2HB row 3 (2 × M2HB / (United Kingdom) / IOC -): Date basis 'n/a; Royal Navy Wessex (HAS.1/HAS.3/HU.…' -> 'guns are out of scope (owner, Dec 2026); no date researched…'
  - master Pods and racks row 74 (rn_wessex_2xm2hb): date_basis 'n/a; Royal Navy Wessex (HAS.1/HAS.3/HU.5) door gu…' -> 'guns are out of scope (owner, Dec 2026); no date researched; Royal Navy Wessex …'
- correction line 20: out_of_scope 08 / 4 × M2HB / 4 × M2HB / FRA = 'guns are out of scope (owner, Dec 2026); no date researched': Date basis 'fictional / what-if store; n/a; No French service record of a four-gu…' -> 'fictional / what-if store; guns are out of scope (owner, Dec 2026); n…'; master fr_alouette_4xm2hb, fr_alouette_iii_4xm2hb
  - Pods and racks / 4 × M2HB row 3 (4 × M2HB / (France) / IOC -): Date basis 'fictional / what-if store; n/a; No Fren…' -> 'fictional / what-if store; guns are out of scope (owner, De…'
  - master Pods and racks row 24 (fr_alouette_4xm2hb, fr_alouette_iii_4xm2hb): date_basis 'fictional / what-if store; n/a; No French service…' -> 'fictional / what-if store; guns are out of scope (owner, Dec 2026); no date res…'

### Ruling 7: Upper bounds allowed: "in service by <year>" as IOC, Low, where no delivery date exists

- No line is tagged with this number; see its title.

### Ruling 8: AIM-26B: Canada's row removed (CAN leaves the Operators where the page no longer has it); the US designer row takes r3_01's 1962/1964 Medium

- result applied_lines.tsv: designer_dates AIM-26 / AIM-26B USA: designer row under AIM-26B on Air-to-air missiles / AIM-26 (1962/1964 -> 1962/1964, code USA); master rows swe_rb27
  - Air-to-air missiles / AIM-26 row 3 (AIM-26B / USA / IOC 1962): Date basis 'GAR-11A entered USAF F-102 service abou…' -> 'designer used: yes; GAR-11A (AIM-26B) entered USAF F-102 se…'; Sources / notes 'http://ausairpower.net/Falcon-Evolution…' -> 'https://www.ausairpower.net/Falcon-Evolution.html ; https:/…'
  - master Air-to-air missiles row 76 (swe_rb27): date_sources 'http://ausairpower.net/Falcon-Evolution.html' -> 'https://www.ausairpower.net/Falcon-Evolution.html ; https://www.designation-sys…'; date_basis 'GAR-11A entered USAF F-102 service about Sep-Oct …' -> 'designer used: yes; GAR-11A (AIM-26B) entered USAF F-102 service about Sep 1962…'; notes: …'ausairpower.net.' -> …'ausairpower.net; designation-systems.net; twz.com; SIPRI Arms Transfers register.'
- correction line 21: delete_row 01 / AIM-26 / AIM-26B / CAN: deleted CAN 1961 (SIPRI Arms Transfers Database: AIM-26B Falcon from United St); CAN out of master G of swe_rb27
  - Air-to-air missiles / AIM-26: removed before row 4: AIM-26B / CAN / IOC 1961
  - master Air-to-air missiles row 76 (swe_rb27): operators 'CAN, CHE, GRC, SWE, TUR, USA' -> 'CHE, GRC, SWE, TUR, USA'
  - workbook 01 Glossary row 5 (AIM-26): Operators (E) removes CAN (master Glossary: the same in D)

### Ruling 9: AIM-9E: France's row moves to the AIM-9B heading (1966/1968 Low, r3_01's France line); the AIM-9E designer row takes 1967/1969 Medium

- result applied_lines.tsv: designer_dates AIM-9 / AIM-9E USA: designer row under AIM-9E on Air-to-air missiles / AIM-9 (1967/1969 -> 1967/1969, code USA); master rows usaf_aim-9e
  - Air-to-air missiles / AIM-9 row 42 (AIM-9E / USA / IOC 1967): Confidence 'Low' -> 'Medium'; Date basis 'service entry (reference works, no deli…' -> 'designer used: yes; USAF introduced the AIM-9E in 1967 (MAP…'; Sources / notes 'https://mapsairmuseum.org/wp-content/up…' -> 'https://mapsairmuseum.org/wp-content/uploads/2024/02/AIM-9-…'
  - master Air-to-air missiles row 38 (usaf_aim-9e): date_sources 'https://mapsairmuseum.org/wp-content/uploads/2024…' -> 'https://mapsairmuseum.org/wp-content/uploads/2024/02/AIM-9-Sidewinder.pdf ; htt…'; date_basis 'service entry (reference works, no delivery recor…' -> 'designer used: yes; USAF introduced the AIM-9E in 1967 (MAPS Air Museum; NASM d…'
- correction line 22: move_row 01 / AIM-9 / AIM-9E / FRA = 'AIM-9B': row moved to 'AIM-9B'; FRA out of master G of usaf_aim-9e, into master G of usn_aim-9b; Store(s) 'usaf_aim-9e' -> 'usn_aim-9b'
  - Air-to-air missiles / AIM-9: added, after row 13: AIM-9B / FRA / IOC 1966 (SIPRI Arms Transfers Database: AIM-9E Sidewinder from Unite…)
  - Air-to-air missiles / AIM-9: removed before row 46: AIM-9E / FRA / IOC 1966
  - master Air-to-air missiles row 36 (usn_aim-9b): operators 'ARG, AUS, BEL, BRA, CAN, CHE, DEU, DNK, ETH, GBR,…' -> 'ARG, AUS, BEL, BRA, CAN, CHE, DEU, DNK, ETH, FRA, GBR, GRC, IRN, ITA, JPN, KOR,…'
  - master Air-to-air missiles row 38 (usaf_aim-9e): operators 'CHL, EGY, FIN, FRA, IRN, JPN, PRT, THA, USA, YEM' -> 'CHL, EGY, FIN, IRN, JPN, PRT, THA, USA, YEM'
- correction line 23: set 01 / AIM-9 / AIM-9B / FRA foc = '1968': foc None -> 1968 (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1966): FOC blank -> 1968
- correction line 24: set 01 / AIM-9 / AIM-9B / FRA confidence = 'Low': confidence 'High' -> 'Low' (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1966): Confidence 'High' -> 'Low'
- correction line 25: set 01 / AIM-9 / AIM-9B / FRA date_basis = "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-9E: Aerona…": date_basis 'SIPRI first delivery year' -> "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-9E: Aerona…" (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1966): Date basis 'SIPRI first delivery year' -> "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-…"
- correction line 26: set 01 / AIM-9 / AIM-9B / FRA sources = 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; https://en.wi…': sources 'SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States' -> 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; https://en.wi…' (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1966): Sources / notes 'SIPRI Arms Transfers Database: AIM-9E S…' -> 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; htt…'

### Ruling 10: AIM-9J: the designer row stays 1972 (r3_01's 1972/1974 Medium); Iran's row 1973/1975 Low (SIPRI's 1971 cannot be a J)

- result applied_lines.tsv: designer_dates AIM-9 / AIM-9J USA: designer row under AIM-9J on Air-to-air missiles / AIM-9 (1972/1974 -> 1972/1974, code USA); master rows usaf_aim-9j; first test 1968 kept (the line gives none)
  - Air-to-air missiles / AIM-9 row 57 (AIM-9J / USA / IOC 1972): Date basis 'first combat use 1972; FOC = IOC + 2; U…' -> 'designer used: yes; first AIM-9J missiles delivered to the …'; Sources / notes 'https://en.wikipedia.org/wiki/AIM-9_Sid…' -> 'https://media.defense.gov/2025/Feb/18/2003648128/-1/-1/0/FL…'
  - master Air-to-air missiles row 41 (usaf_aim-9j): date_sources 'https://en.wikipedia.org/wiki/AIM-9_Sidewinder [i…' -> 'https://media.defense.gov/2025/Feb/18/2003648128/-1/-1/0/FLASHBACK%20Missile%20…'; date_basis 'first combat use 1972; FOC = IOC + 2; USAF; conve…' -> 'designer used: yes; first AIM-9J missiles delivered to the USAF in Southeast As…'
- correction line 27: set 01 / AIM-9 / AIM-9J / IRN ioc = '1973': ioc 1971 -> 1973 (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): IOC 1971 -> 1973
- correction line 28: set 01 / AIM-9 / AIM-9J / IRN foc = '1975': foc None -> 1975 (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): FOC blank -> 1975
- correction line 29: set 01 / AIM-9 / AIM-9J / IRN confidence = 'Low': confidence 'High' -> 'Low' (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): Confidence 'High' -> 'Low'
- correction line 30: set 01 / AIM-9 / AIM-9J / IRN date_basis = 'SIPRI shows the 1970 order (700, delivered 1971-77, F-4E) and 1972 or…': date_basis 'SIPRI first delivery year' -> 'SIPRI shows the 1970 order (700, delivered 1971-77, F-4E) and 1972 or…' (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): Date basis 'SIPRI first delivery year' -> 'SIPRI shows the 1970 order (700, delivered 1971-77, F-4E) a…'
- correction line 31: set 01 / AIM-9 / AIM-9J / IRN add_source = 'https://jangaavaran.ir/7872-2': add_source 'https://jangaavaran.ir/7872-2': added (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): Sources / notes 'SIPRI Arms Transfers Database: AIM-9J S…' -> 'SIPRI Arms Transfers Database: AIM-9J Sidewinder from Unite…'
- correction line 32: set 01 / AIM-9 / AIM-9J / IRN add_source = 'http://www.iiaf.net/f4': add_source 'http://www.iiaf.net/f4': added (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): Sources / notes 'SIPRI Arms Transfers Database: AIM-9J S…' -> 'SIPRI Arms Transfers Database: AIM-9J Sidewinder from Unite…'
- correction line 33: set 01 / AIM-9 / AIM-9J / IRN add_source = 'https://www.xairforces.net/airforces.asp?id=50': add_source 'https://www.xairforces.net/airforces.asp?id=50': added (page only)
  - Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): Sources / notes 'SIPRI Arms Transfers Database: AIM-9J S…' -> 'SIPRI Arms Transfers Database: AIM-9J Sidewinder from Unite…'

### Ruling 11: Aspide Mk. 1A: the designer row does not move; the Italian own-use line (1988/1990 Medium) is the designer line; China's row stays 1987, Low

- result applied_lines.tsv: designer_dates Aspide / Aspide Mk. 1A ITA: designer row under Aspide Mk. 1A on Air-to-air missiles / Aspide (1988/1990 -> 1988/1990, code ITA); master rows am_aspide_1_air
  - Air-to-air missiles / Aspide row 3 (Aspide Mk. 1A / ITA / IOC 1988): Confidence 'Low' -> 'Medium'; Date basis 'service entry (air-launched; missile fa…' -> 'designer used: yes; Italian Air Force own use: Aspide 1A en…'; Sources / notes 'https://www.aircraftinformation.info/JB…' -> 'https://www.aircraftinformation.info/JB_AIF/usaf_fighters/f…'
  - master Air-to-air missiles row 57 (am_aspide_1_air): date_sources 'https://www.aircraftinformation.info/JB_AIF/usaf_…' -> 'https://www.aircraftinformation.info/JB_AIF/usaf_fighters/f104_33.html ; https:…'; date_basis 'service entry (air-launched; missile family enter…' -> 'designer used: yes; Italian Air Force own use: Aspide 1A entered service with t…'
- correction line 34: set 01 / Aspide / Aspide Mk. 1A / CHN confidence = 'Low': confidence 'Medium' -> 'Low' (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Confidence 'Medium' -> 'Low'
- correction line 35: set 01 / Aspide / Aspide Mk. 1A / CHN date_basis = 'China got air-launched semi-active Aspide Mk 1 (the 1A version; Chine…': date_basis 'first delivery 1987; FOC = IOC + 2; imported from Italy (90 ordered 1…' -> 'China got air-launched semi-active Aspide Mk 1 (the 1A version; Chine…' (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Date basis 'first delivery 1987; FOC = IOC + 2; imp…' -> 'China got air-launched semi-active Aspide Mk 1 (the 1A vers…'
- correction line 36: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'https://en.wikipedia.org/wiki/Selenia_Aspide': add_source 'https://en.wikipedia.org/wiki/Selenia_Aspide': added (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'hidden sheet, from Air-to-air missiles row 104; https://en.…'
- correction line 37: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'https://www.aereimilitari.org/Armamenti/Aspide.htm': add_source 'https://www.aereimilitari.org/Armamenti/Aspide.htm': added (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'hidden sheet, from Air-to-air missiles row 104; https://en.…'
- correction line 38: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'https://seesaawiki.jp/w/namacha2/d/PL-11%B6%F5%C2%D0%B6%F5%A5%DF%A5%B…': add_source 'https://seesaawiki.jp/w/namacha2/d/PL-11%B6%F5%C2%D0%B6%F5%A5%DF%A5%B5%A5%A4%A5%EB': added (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'hidden sheet, from Air-to-air missiles row 104; https://en.…'
- correction line 39: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'http://www.mdc.idv.tw/mdc/navy/euronavy/aspite.htm': add_source 'http://www.mdc.idv.tw/mdc/navy/euronavy/aspite.htm': added (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'hidden sheet, from Air-to-air missiles row 104; https://en.…'

### Ruling 12: AGM-65F: the designer row does not move; the US Navy line (1991/1993 High) is the designer line; Spain's row moves to AGM-65G at 1990, Low

- result applied_lines.tsv: designer_dates AGM-65 / AGM-65F USA: designer row under AGM-65F on Air-to-surface missiles / AGM-65 (1991/1993 -> 1991/1993, code USA); master rows usn_agm-65f; first test 1989 kept (the line gives none)
  - Air-to-surface missiles / AGM-65 row 15 (AGM-65F / USA / IOC 1991): Confidence 'Medium' -> 'High'; Date basis 'service entry 1991; FOC = IOC + 2; US N…' -> 'designer used: yes; US Navy/USMC IIR Maverick (AGM-65F) IOC…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.globalsecurity.org/military/library/policy/navy…'
  - master Air-to-surface missiles row 40 (usn_agm-65f): date_sources 'https://www.globalsecurity.org/military/library/p…' -> 'https://www.globalsecurity.org/military/library/policy/navy/ntsp/AGM-65F.htm ; …'; date_basis 'service entry 1991; FOC = IOC + 2; US Navy; first…' -> 'designer used: yes; US Navy/USMC IIR Maverick (AGM-65F) IOC Jan 1991, fleet int…'
- correction line 40: move_row 02 / AGM-65 / AGM-65F / ESP = 'AGM-65G': row moved to 'AGM-65G'; ESP out of master G of usn_agm-65f, into master G of usaf_agm-65g
  - Air-to-surface missiles / AGM-65: removed before row 16: AGM-65F / ESP / IOC 1990
  - Air-to-surface missiles / AGM-65: added, after row 18: AGM-65G / ESP / IOC 1990 (hidden sheet, from Air-to-surface missiles row 109; https:/…)
  - master Air-to-surface missiles row 40 (usn_agm-65f): operators 'ESP, USA' -> 'USA'
  - master Air-to-surface missiles row 41 (usaf_agm-65g): operators 'USA' -> 'ESP, USA'
- correction line 41: set 02 / AGM-65 / AGM-65G / ESP confidence = 'Low': confidence 'Medium' -> 'Low' (page only)
  - Air-to-surface missiles / AGM-65 row 18 (AGM-65G / ESP / IOC 1990): Confidence 'Medium' -> 'Low'
- correction line 42: set 02 / AGM-65 / AGM-65G / ESP date_basis = 'SIPRI lists AGM-65F and AGM-65G together; Spanish Hornet sources name…': date_basis 'first delivery 1990; FOC = IOC + 2; SIPRI register: 250 AGM-65 (F and…' -> 'SIPRI lists AGM-65F and AGM-65G together; Spanish Hornet sources name…' (page only)
  - Air-to-surface missiles / AGM-65 row 18 (AGM-65G / ESP / IOC 1990): Date basis 'first delivery 1990; FOC = IOC + 2; SIP…' -> 'SIPRI lists AGM-65F and AGM-65G together; Spanish Hornet so…'

### Ruling 13: AIM-9P-3: the USA own row keeps 1983/1985; r3_01's finding and its two sources are added to it

- correction line 12: set 01 / AIM-9 / AIM-9P-3 / USA|own date_basis = 'first delivery 1983 (SIPRI register: earliest deliveries named as the…': date_basis 'first delivery 1983 (SIPRI register: earliest deliveries named as the…' -> 'first delivery 1983 (SIPRI register: earliest deliveries named as the…' (page only)
  - Air-to-air missiles / AIM-9 row 151 (AIM-9P-3 / USA / IOC 1983): Date basis 'first delivery 1983 (SIPRI register: ea…' -> 'first delivery 1983 (SIPRI register: earliest deliveries na…'
- correction line 13: set 01 / AIM-9 / AIM-9P-3 / USA|own add_source = 'https://www.airandspaceforces.com/app/uploads/1985/05/May1985_72.pdf': add_source 'https://www.airandspaceforces.com/app/uploads/1985/05/May1985_72.pdf': added (page only)
  - Air-to-air missiles / AIM-9 row 151 (AIM-9P-3 / USA / IOC 1983): Sources / notes 'https://armstransfers.sipri.org/ArmsTra…' -> 'https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…'
- correction line 14: set 01 / AIM-9 / AIM-9P-3 / USA|own add_source = 'https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1981_11.p…': add_source 'https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1981_11.pdf': added (page only)
  - Air-to-air missiles / AIM-9 row 151 (AIM-9P-3 / USA / IOC 1983): Sources / notes 'https://armstransfers.sipri.org/ArmsTra…' -> 'https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…'

### Ruling 14: As researched: the GBU-49 USA own row 2018/2020 Medium; the Meteor GBR own row 2018/2019 High

- result r3_01.tsv: operators GBU-49 / GBU-49 USA: own row USA under GBU-49 on Bombs / GBU-49 (research pending -> 2018/2020, Medium); the designer row is not changed
  - Bombs / GBU-49 row 6 (GBU-49 / USA / IOC 2018): IOC blank -> 2018; FOC blank -> 2020; Confidence 'Low' -> 'Medium'; Date basis blank -> 'first 400 GBU-49 guidance kits due to USAF by end of Jan 20…'; Sources / notes 'own-use dates: research pending' -> 'https://www.military.com/dodbuzz/2017/12/01/air-force-taps-…'
- result r3_01.tsv: operators Meteor / Meteor GBR: own row GBR under Meteor on Air-to-air missiles / Meteor (2016/2018 -> 2018/2019, High); the designer row is not changed
  - Air-to-air missiles / Meteor row 6 (Meteor / GBR / IOC 2018): IOC 2016 -> 2018; FOC 2018 -> 2019; First test 2012 -> blank; Confidence 'Medium' -> 'High'; Date basis 'service entry 2016; FOC = IOC + 2; Euro…' -> 'RAF own use: Typhoons armed with Meteor on QRA from Lossiem…'; Sources / notes 'https://www.saab.com/newsroom/press-rel…' -> 'https://www.raf.mod.uk/news/articles/royal-air-force-typhoo…'

### Ruling 15: Plain LAU-68: the USA designer row 1969/1971 Low (in service by 1969: Australia's RAAF Iroquois gunships), over r3_02's 1972

- result applied_lines.tsv: designer_dates LAU-68 / LAU-68 USA: designer row under LAU-68 on Pods and racks / LAU-68 (pending -> 1969/1971, code USA); master rows none
  - Pods and racks / LAU-68 row 3 (LAU-68 / USA / IOC 1969): IOC blank -> 1969; FOC blank -> 1971; Date basis blank -> "in service by 1969 (upper bound): Australia's RAAF Iroquois…"; Sources / notes 'designer dates: research pending' -> 'https://cuttersguide.com/pdf/Vietnam/pdf/Aviation_History_W…'

### Ruling 16: Kh-31A1: SIPRI's label for the Kh-31A and Kh-31P; its nine operator rows go to "Kh-31 (variant not stated)" and the heading goes

- correction line 43: move_row 02 / Kh-31 / Kh-31A1 / CHN = 'Kh-31 (variant not stated)': row moved to new heading 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / CHN / IOC 2001
  - Air-to-surface missiles / Kh-31: added, after row 19: heading **Kh-31 (variant not stated)**
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / CHN / IOC 2001 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 44: move_row 02 / Kh-31 / Kh-31A1 / IDN = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / IDN / IOC 2011
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / IDN / IOC 2011 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 45: move_row 02 / Kh-31 / Kh-31A1 / IND = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / IND / IOC 2000
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / IND / IOC 2000 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 46: move_row 02 / Kh-31 / Kh-31A1 / MYS = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / MYS / IOC 2007
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / MYS / IOC 2007 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 47: move_row 02 / Kh-31 / Kh-31A1 / SYR = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / SYR / IOC 2009
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / SYR / IOC 2009 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 48: move_row 02 / Kh-31 / Kh-31A1 / UGA = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / UGA / IOC 2011
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / UGA / IOC 2011 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 49: move_row 02 / Kh-31 / Kh-31A1 / VEN = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / VEN / IOC 2008
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / VEN / IOC 2008 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 50: move_row 02 / Kh-31 / Kh-31A1 / VNM = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / VNM / IOC 2004
  - Air-to-surface missiles / Kh-31: added, after row 20: Kh-31 (variant not stated) / VNM / IOC 2004 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- correction line 51: move_row 02 / Kh-31 / Kh-31A1 / YEM = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'; heading 'Kh-31A1' removed (no rows left)
  - Air-to-surface missiles / Kh-31: removed before row 4: heading **Kh-31A1**
  - Air-to-surface missiles / Kh-31: removed before row 5: Kh-31A1 / SUN / IOC -
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31A1 / YEM / IOC 2003
  - Air-to-surface missiles / Kh-31: added, after row 18: Kh-31 (variant not stated) / YEM / IOC 2003 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)

### Ruling 17: Kh-58A: SIPRI's label for the base Kh-58; the CSK row goes to the Kh-58 heading and the Kh-58A heading goes

- correction line 52: move_row 02 / Kh-58 / Kh-58A / CSK = 'Kh-58': row moved to 'Kh-58'; heading 'Kh-58A' removed (no rows left)
  - Air-to-surface missiles / Kh-58: removed before row 6: heading **Kh-58A**
  - Air-to-surface missiles / Kh-58: removed before row 7: Kh-58A / SUN / IOC -
  - Air-to-surface missiles / Kh-58: removed before row 8: Kh-58A / CSK / IOC 1987
  - Air-to-surface missiles / Kh-58: added, after row 6: Kh-58 / CSK / IOC 1987 (SIPRI Arms Transfers Database: Kh-58A from Soviet Union)

### Ruling 18: Penguin Mk 2 Mod 7: first test 1990 (11 Jan 1990, Wallops Island, FFI) on the designer row and master spa_agm-119b

- correction line 53: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR|designer first_test = '1990': first_test None -> 1990; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): First test blank -> 1990
  - master Air-to-surface missiles row 30 (spa_agm-119b): first_test blank -> 1990
- correction line 54: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR|designer date_basis = 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…': date_basis 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…'; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): Date basis 'first delivery 1991 (SIPRI: 64 ordered …' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991…'
  - master Air-to-surface missiles row 30 (spa_agm-119b): date_basis 'first delivery 1991 (SIPRI: 64 ordered 1989, deli…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US Navy IOC …'
- correction line 55: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR|designer add_source = 'https://www.ffi.no/en/news/the-norwegian-penguin-can-fly': add_source 'https://www.ffi.no/en/news/the-norwegian-penguin-can-fly': added; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): Sources / notes 'SIPRI Arms Transfers Database (USA from…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 M…'
  - master Air-to-surface missiles row 30 (spa_agm-119b): date_sources 'SIPRI Arms Transfers Database (USA from Norway, P…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B) ; ht…'; notes: …'designation-systems.net.' -> …'designation-systems.net; ffi.no.'

### Ruling 19: Alternate names in column D: AAM-N-6 (AIM-7C), ASM-N-10 (AGM-45A), Kh-31AD (Kh-31M), Marte Mk 1 (Marte-1)

- result r3_02.tsv: check AIM-7 / AIM-7C USA: Local designation (D) of the designer row under AIM-7C on Air-to-air missiles / AIM-7: 'blank' -> 'AAM-N-6' (page only)
  - Air-to-air missiles / AIM-7 row 3 (AIM-7C / USA / IOC 1958): Local designation blank -> 'AAM-N-6'
- result r3_02.tsv: check AGM-45 / AGM-45A USA: Local designation (D) of the designer row under AGM-45A on Air-to-surface missiles / AGM-45: 'blank' -> 'ASM-N-10' (page only)
  - Air-to-surface missiles / AGM-45 row 3 (AGM-45A / USA / IOC 1964): Local designation blank -> 'ASM-N-10'
- result r3_02.tsv: check Kh-31 / Kh-31M RUS: Local designation (D) of the designer row under Kh-31M on Air-to-surface missiles / Kh-31: 'blank' -> 'Kh-31AD' (page only)
  - Air-to-surface missiles / Kh-31 row 16 (Kh-31M / RUS / IOC 2007): Local designation blank -> 'Kh-31AD'
- result r3_02.tsv: check Marte / Marte-1 ITA: Local designation (D) of the designer row under Marte-1 on Air-to-surface missiles / Marte: 'blank' -> 'Marte Mk 1' (page only)
  - Air-to-surface missiles / Marte row 5 (Marte-1 / ITA / IOC 1977): Local designation blank -> 'Marte Mk 1'

### Ruling 20: The Swedish ready-loaded missile packages (RB 04C, RB 04D, RB 24) stay undated; the US MER and TER rows keep their rack-type dates

- result r3_04.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (1965/1970 -> 1965/1967, code USA); master rows usn_mer_mk82_6, usn_mer_rockeye_6; first test 1959 kept (the line gives none)
  - Pods and racks / MER (United States) row 3 (MER / USA / IOC 1965): FOC 1970 -> 1967; Date basis 'first combat use 1965; FOC = IOC + 2; U…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units…'; Sources / notes 'https://www.skyhawk.org/article/mcbr-fi…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.u…'
  - master Pods and racks row 92 (usn_mer_mk82_6): ioc blank -> 1965; foc 1957 -> 1967; date_sources 'https://www.skyhawk.org/sites/default/files/sajou…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'; date_basis 'n/a; US Navy/USMC; MCBR prototype flew 30 Sep 195…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units of the Vietnam War …'
  - master Pods and racks row 94 (usn_mer_rockeye_6): foc 1970 -> 1967; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [ioc] …' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'; date_basis 'first combat use 1965; FOC = IOC + 2; US Navy/USM…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units of the Vietnam War …'
- result r3_04.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (1965/1967 -> 1965/1967, code USA); master rows usn_mer_mk82_snakeye_6, usn_mer_rockeye_6; first test 1959 kept (the line gives none)
  - master Pods and racks row 93 (usn_mer_mk82_snakeye_6): ioc blank -> 1965; foc 1966 -> 1967; date_sources 'https://www.skyhawk.org/sites/default/files/sajou…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'; date_basis 'n/a; US Navy/USMC; MCBR prototype flew 30 Sep 195…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units of the Vietnam War …'
- result r3_04.tsv: designer_dates TER (United States) / TER USA: designer row under TER on Pods and racks / TER (United States) (None/1957 -> 1967/1969, code USA); master rows usn_ter_mk82_3
  - Pods and racks / TER (United States): removed before row 3: TER / (United States) / IOC -
  - Pods and racks / TER (United States): added, after row 3: TER / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
  - master Pods and racks row 96 (usn_ter_mk82_3): ioc blank -> 1967; foc 1957 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy/USMC; TER cut from the MER for the F…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- result r3_04.tsv: designer_dates TER (United States) / TER USA: designer row under TER on Pods and racks / TER (United States) (1967/1969 -> 1967/1969, code USA); master rows usn_ter_mk82_snakeye_3, usn_ter_mk82_3
  - master Pods and racks row 97 (usn_ter_mk82_snakeye_3): ioc blank -> 1967; foc 1966 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy/USMC; TER cut from the MER for the F…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- result r3_04.tsv: designer_dates TER (United States) / usn_ter_gbu12 USA: designer row under usn_ter_gbu12 on Pods and racks / TER (United States) (None/1978 -> 1967/1969, code USA); master rows usn_ter_gbu12
  - Pods and racks / TER (United States): removed before row 7: usn_ter_gbu12 / (United States) / IOC -
  - Pods and racks / TER (United States): added, after row 7: usn_ter_gbu12 / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
  - master Pods and racks row 105 (usn_ter_gbu12): ioc blank -> 1967; foc 1978 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy rack, Douglas-built TER (cut-down ME…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- result r3_04.tsv: designer_dates TER (United States) / usn_ter_mk83_3 USA: designer row under usn_ter_mk83_3 on Pods and racks / TER (United States) (None/1957 -> 1967/1969, code USA); master rows usn_ter_mk83_3
  - Pods and racks / TER (United States): removed before row 10: usn_ter_mk83_3 / (United States) / IOC -
  - Pods and racks / TER (United States): added, after row 10: usn_ter_mk83_3 / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
  - master Pods and racks row 101 (usn_ter_mk83_3): ioc blank -> 1967; foc 1957 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy rack, Douglas-built; same TER as W06…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'

### Ruling 21: SPS-141: Low, the basis starts "in service by 1969 (approximate: end of the 1960s)"

- result applied_lines.tsv: designer_dates SPS-141 / SPS-141 SUN: designer row under SPS-141 on Pods and racks / SPS-141 (None/1969 -> 1969/1971, code SUN); master rows wp_pod_siren_jammer_f, wp_pod_siren_jammer_w
  - Pods and racks / SPS-141: removed before row 3: SPS-141 / (Soviet Union / Russia) / IOC -
  - Pods and racks / SPS-141: added, after row 3: SPS-141 / SUN / IOC 1969 (https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tac…)
  - master Pods and racks row 43 (wp_pod_siren_jammer_f, wp_pod_siren_jammer_w): ioc blank -> 1969; foc 1969 -> 1971; date_sources 'https://rusdarpa.ru/?p=1197 [ioc] https://aviaros…' -> 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tactique_part2_eng.html…'; date_basis "approximate (source: 'Они были приняты на вооруже…" -> "in service by 1969 (approximate: end of the 1960s): Siren-F SPS-141/142/143 'pr…"

### Ruling 22: KB 44: its line held for the designer question (replaced by ruling 25)

- No line is tagged with this number; see its title.

### Ruling 23: LS-6 500kg (ER): only first test 2005 is written; its IOC stays pending

- correction line 56: set 03 / LS-6 / LS-6 500kg (ER) / CHN|designer first_test = '2005': first_test 2006 -> 2005; master plaaf_ls-6_500_zc
  - Bombs / LS-6 row 3 (LS-6 500kg (ER) / (China) / IOC -): First test 2006 -> 2005
  - master Bombs row 3 (plaaf_ls-6_500_zc): first_test 2006 -> 2005
- correction line 57: set 03 / LS-6 / LS-6 500kg (ER) / CHN|designer date_basis = 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoya…': date_basis 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoya…' -> 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoya…'; master plaaf_ls-6_500_zc
  - Bombs / LS-6 row 3 (LS-6 500kg (ER) / (China) / IOC -): Date basis 'announcement 2006; FOC = announcement +…' -> 'announcement 2006; FOC = announcement + 2; Export-oriented …'
  - master Bombs row 3 (plaaf_ls-6_500_zc): date_basis 'announcement 2006; FOC = announcement + 2; Export…' -> 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoyang kit; PL…'
- correction line 58: set 03 / LS-6 / LS-6 500kg (ER) / CHN|designer add_source = 'https://mil.sina.cn/sd/2017-05-08/detail-ifyeychk7134730.d.html?vt=4 …': add_source 'https://mil.sina.cn/sd/2017-05-08/detail-ifyeychk7134730.d.html?vt=4 [first_test]': added; master plaaf_ls-6_500_zc
  - Bombs / LS-6 row 3 (LS-6 500kg (ER) / (China) / IOC -): Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.globalsecurity.org/military/world/china/ls-6.ht…'
  - master Bombs row 3 (plaaf_ls-6_500_zc): date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://www.globalsecurity.org/military/world/china/ls-6.htm [ioc] https://thed…'

### Ruling 24: BRPS-500: no source shows it exists (queue_next.tsv)

- No line is tagged with this number; see its title.

### Ruling 25: KB 44 and STABO move to Germany as designer: KB 44 1984/1986 Medium; STABO 1987/1989 Medium and an ITA row 1989/1991 Low

- correction line 5: move_designer 03 / KB 44 / KB 44 / ITA|designer = 'Germany': designer Italy -> Germany: master am_kb44 (column B), the designer row and the Glossary designer of KB 44
  - Bombs / KB 44: removed before row 3: KB 44 / (Italy) / IOC -
  - Bombs / KB 44: added, after row 3: KB 44 / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Bombs row 14 (am_kb44): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
  - workbook 03 Glossary row 42 (KB 44): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- correction line 6: move_designer 03 / STABO / STABO / ITA|designer = 'Germany': designer Italy -> Germany: master am_stabo (column B), the designer row and the Glossary designer of STABO
  - Bombs / STABO: removed before row 3: STABO / (Italy) / IOC -
  - Bombs / STABO: added, after row 3: STABO / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Bombs row 15 (am_stabo): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
  - workbook 03 Glossary row 60 (STABO): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- result r3_06.tsv: designer_dates STABO / STABO DEU: designer row under STABO on Bombs / STABO (None/None -> 1987/1989, code DEU); master rows am_stabo; first test 1978 kept (the line gives none)
  - Bombs / STABO: removed before row 3: STABO / (Germany) / IOC -
  - Bombs / STABO: added, after row 3: STABO / DEU / IOC 1987 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Bombs row 15 (am_stabo): operators blank -> 'DEU'; ioc blank -> 1987; foc blank -> 1989; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1507 ; ht…'; date_basis 'n/a (Italian delivery year not found); Imported f…' -> 'designer corrected: Germany (MBB/Raketen Technik GmbH, funded by the FRG BWB), …'
  - workbook 03 Glossary row 60 (STABO): Operators (E) adds DEU (master Glossary: the same in D)
- result applied_lines.tsv: designer_dates KB 44 / KB 44 DEU: designer row under KB 44 on Bombs / KB 44 (None/None -> 1984/1986, code DEU); master rows am_kb44; first test 1978 kept (the line gives none)
  - Bombs / KB 44: removed before row 3: KB 44 / (Germany) / IOC -
  - Bombs / KB 44: added, after row 3: KB 44 / DEU / IOC 1984 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Bombs row 14 (am_kb44): ioc blank -> 1984; foc blank -> 1986; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1468 ; ht…'; date_basis 'n/a; German-made. Italy bought 100 MW-1 (agreemen…' -> 'first production deliveries Nov 1984 (serial production Dec 1983, IOC early 198…'
- result applied_lines.tsv: operators STABO / STABO ITA: new row under STABO on Bombs / STABO
  - Bombs / STABO: added, after row 4: STABO / ITA / IOC 1989 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Bombs row 15 (am_stabo): operators 'DEU' -> 'DEU, ITA'
  - workbook 03 Glossary row 60 (STABO): Operators (E) adds ITA (master Glossary: the same in D)

### Ruling 26: The other r3_06 lines as researched (OFAB-100-120's basis says 1989 is only the end of the Afghan war)

- result r3_06.tsv: designer_dates M117 / M117 USA: designer row under M117 on Bombs / M117 (None/1957 -> 1955/1957, code USA); master rows usaf_m117
  - Bombs / M117: removed before row 3: M117 / (United States) / IOC -
  - Bombs / M117: added, after row 3: M117 / USA / IOC 1955 (https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https:/…)
  - master Bombs row 51 (usaf_m117): ioc blank -> 1955; date_sources 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https://www.bocn.co.uk/thre…'; date_basis 'approximate (documented in current use by 30 Aug …' -> 'in service by 1955 (upper bound): Navy OP 1280 (First Revision) of 30 Aug 1955 …'
- result r3_06.tsv: designer_dates M118 / M118 USA: designer row under M118 on Bombs / M118 (None/1957 -> 1955/1957, code USA); master rows usaf_m118
  - Bombs / M118: removed before row 3: M118 / (United States) / IOC -
  - Bombs / M118: added, after row 3: M118 / USA / IOC 1955 (https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https:/…)
  - master Bombs row 52 (usaf_m118): ioc blank -> 1955; date_sources 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https://www.globalsecurity.…'; date_basis 'approximate (documented in current use by 30 Aug …' -> 'in service by 1955 (upper bound): Navy OP 1280 (First Revision) of 30 Aug 1955 …'
- result r3_06.tsv: designer_dates OFAB-250 / OFAB-250-270 SUN: designer row under OFAB-250-270 on Bombs / OFAB-250 (None/None -> 1959/1961, code SUN); master rows sov_il102_fab250
  - Bombs / OFAB-250: removed before row 3: OFAB-250-270 / (Soviet Union / Russia) / IOC -
  - Bombs / OFAB-250: added, after row 3: OFAB-250-270 / SUN / IOC 1959 (https://de.wikipedia.org/wiki/OFAB-250 ; http://nasledie-vv…)
  - master Bombs row 23 (sov_il102_fab250): operators 'RUS, SYR' -> 'RUS, SUN, SYR'; ioc blank -> 1959; foc blank -> 1961; date_sources 'http://tinlib.ru/transport_i_aviacija/yencikloped…' -> 'https://de.wikipedia.org/wiki/OFAB-250 ; http://nasledie-vvia.ru/fileadmin/user…'; date_basis 'n/a; Store sov_il102_fab250 (Il-102 loadout) uses…' -> "in service by 1959 (upper bound): de.wikipedia (citing Jane's Air-Launched Weap…"
  - workbook 03 Glossary row 52 (OFAB-250): Operators (E) adds SUN (master Glossary: the same in D)
- result r3_06.tsv: designer_dates RBK-250 / RBK-250 SUN: designer row under RBK-250 on Bombs / RBK-250 (None/1982 -> 1960/1962, code SUN); master rows wp_rbk-250; first test 1970 dropped (later than the new IOC)
  - Bombs / RBK-250: removed before row 3: RBK-250 / (Soviet Union / Russia) / IOC -
  - Bombs / RBK-250: added, after row 3: RBK-250 / SUN / IOC 1960 (http://mass-destruction-weapon.blogspot.com/2021/05/250-275…)
  - master Bombs row 24 (wp_rbk-250): operators 'BGR, CUB, ETH, HRV, HUN, LBY, MDA, MOZ, PER, SVK,…' -> 'BGR, CUB, ETH, HRV, HUN, LBY, MDA, MOZ, PER, SUN, SVK, SYR, UKR'; first_test 1970 -> blank; ioc blank -> 1960; foc 1982 -> 1962; date_sources 'https://commi.narod.ru/txt/shirad/411.htm [ioc] h…' -> 'http://mass-destruction-weapon.blogspot.com/2021/05/250-275-1.html ; https://de…'; date_basis "approximate (source: 'На вооружении отечественных…" -> 'in service by 1960 (upper bound): Russian blog citing russianarms.ru states RBK…'
  - workbook 03 Glossary row 53 (RBK-250): Operators (E) adds SUN (master Glossary: the same in D)
- result r3_06.tsv: designer_dates SAMP Type 21 / SAMP Type 21 FRA: designer row under SAMP Type 21 on Bombs / SAMP Type 21 (None/None -> 1970/1972, code FRA); master rows fr_samp_t21
  - Bombs / SAMP Type 21: removed before row 3: SAMP Type 21 / (France) / IOC -
  - Bombs / SAMP Type 21: added, after row 3: SAMP Type 21 / FRA / IOC 1970 (https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; …)
  - master Bombs row 11 (fr_samp_t21): ioc blank -> 1970; foc blank -> 1972; date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; https://www.irsem.fr…'; date_basis 'n/a; French domestic (SAMP for STAé); development…' -> 'in service by 1970 (upper bound): Tugaye (COMAERO/CHEAr 2006) says STAe launche…'
- result r3_06.tsv: designer_dates SAMP Type 25 / SAMP Type 25 FRA: designer row under SAMP Type 25 on Bombs / SAMP Type 25 (None/None -> 1970/1972, code FRA); master rows fr_samp_t25
  - Bombs / SAMP Type 25: removed before row 3: SAMP Type 25 / (France) / IOC -
  - Bombs / SAMP Type 25: added, after row 3: SAMP Type 25 / FRA / IOC 1970 (https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; …)
  - master Bombs row 12 (fr_samp_t25): ioc blank -> 1970; foc blank -> 1972; date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; https://www.irsem.fr…'; date_basis 'n/a; French domestic (SAMP for STAé); development…' -> 'in service by 1970 (upper bound): Tugaye (COMAERO/CHEAr 2006) says STAe launche…'
- result r3_06.tsv: designer_dates Type 100 / Type 100-2 CHN: designer row under Type 100-2 on Bombs / Type 100 (None/None -> 1979/1981, code CHN); master rows pla_type-2; first test 1967 kept (the line gives none)
  - Bombs / Type 100: removed before row 3: Type 100-2 / (China) / IOC -
  - Bombs / Type 100: added, after row 3: Type 100-2 / CHN / IOC 1979 (http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; …)
  - master Bombs row 6 (pla_type-2): ioc blank -> 1979; foc blank -> 1981; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; https://baike.baidu.…'; date_basis 'n/a; Sea Power/PLA store; Chinese 2nd-generation …' -> 'in service by 1979 (upper bound): Sina/Guoji Zhanwang 2006 says before the 1980…'
- result r3_06.tsv: designer_dates Type 250 / Type 250-3 CHN: designer row under Type 250-3 on Bombs / Type 250 (None/1992 -> 1993/1995, code CHN); master rows pla_type-3-250
  - Bombs / Type 250: removed before row 3: Type 250-3 / (China) / IOC -
  - Bombs / Type 250: added, after row 3: Type 250-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
  - master Bombs row 7 (pla_type-3-250): ioc blank -> 1993; foc 1992 -> 1995; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'; date_basis "approximate (source: 'In the early 1990s a new se…" -> 'in service by 1993 (upper bound): GlobalMil says the 250-3/500-3/1000-3 low-dra…'
- result r3_06.tsv: designer_dates Type 500 / Type 500-2 CHN: designer row under Type 500-2 on Bombs / Type 500 (None/None -> 1979/1981, code CHN); master rows plaaf_500-ⅱ; first test 1967 kept (the line gives none)
  - Bombs / Type 500: removed before row 3: Type 500-2 / (China) / IOC -
  - Bombs / Type 500: added, after row 3: Type 500-2 / CHN / IOC 1979 (http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; …)
  - master Bombs row 8 (plaaf_500-ⅱ): ioc blank -> 1979; foc blank -> 1981; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; http://globalmil.com…'; date_basis 'n/a; PLAAF store; Chinese copy of Soviet FAB-500M…' -> 'in service by 1979 (upper bound): Sina/Guoji Zhanwang 2006 says before the 1980…'
- result r3_06.tsv: designer_dates Type 500 / Type 500-3 CHN: designer row under Type 500-3 on Bombs / Type 500 (None/1992 -> 1993/1995, code CHN); master rows plaaf_500-ⅲ, pla_type-3-500
  - Bombs / Type 500: removed before row 6: Type 500-3 / (China) / IOC -
  - Bombs / Type 500: added, after row 6: Type 500-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
  - master Bombs row 9 (plaaf_500-ⅲ): ioc blank -> 1993; foc 1992 -> 1995; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'; date_basis "approximate (source: 'In the early 1990s a new se…" -> 'in service by 1993 (upper bound): GlobalMil says the 250-3/500-3/1000-3 low-dra…'
  - master Bombs row 10 (pla_type-3-500): ioc blank -> 1993; foc 1992 -> 1995; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'; date_basis "approximate (source: 'In the early 1990s a new se…" -> 'in service by 1993 (upper bound): GlobalMil says the 250-3/500-3/1000-3 low-dra…'
- result r3_06.tsv: designer_dates Type 500 / Type 500-3 CHN: designer row under Type 500-3 on Bombs / Type 500 (1993/1995 -> 1993/1995, code CHN); master rows pla_type-3-500, plaaf_500-ⅲ
  - (no sheet change)
- result applied_lines.tsv: designer_dates OFAB-100 / OFAB-100-120 SUN: designer row under OFAB-100-120 on Bombs / OFAB-100 (None/None -> 1989/1991, code SUN); master rows wp_fab-100
  - Bombs / OFAB-100: removed before row 3: OFAB-100-120 / (Soviet Union / Russia) / IOC -
  - Bombs / OFAB-100: added, after row 3: OFAB-100-120 / SUN / IOC 1989 (http://lib.ru/MEMUARY/AFGAN/nebo.txt ; https://pk-king.xyz/…)
  - master Bombs row 22 (wp_fab-100): operators 'RUS' -> 'RUS, SUN'; ioc blank -> 1989; foc blank -> 1991; date_sources 'https://retrovtap.ru/wp-content/uploads/2020/06/A…' -> 'http://lib.ru/MEMUARY/AFGAN/nebo.txt ; https://pk-king.xyz/mil/2022/VVS_afh/VVS…'; date_basis 'n/a; Soviet domestic (GSKB-47/Basalt). Distinct f…' -> 'in service by 1989 (upper bound; 1989 is only the end of the Afghan war, not an…'
  - workbook 03 Glossary row 51 (OFAB-100): Operators (E) adds SUN (master Glossary: the same in D)

### Ruling 27: A blank first test in a result line means unknown: the designer row and its master rows keep their first test unless it is later than the new IOC (RBK-250's 1970 is dropped); round 2 cleared none

- No line is tagged with this number; see its title.

### Ruling 28: Sources: France's AIM-9B row keeps SIPRI's record, marked (SIPRI labels it AIM-9E); Spain's AGM-65G row gets r3_01's Spanish Hornet source

- correction line 59: set 01 / AIM-9 / AIM-9B / FRA add_source = 'SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States (…': add_source 'SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States (SIPRI labels it AIM-9E)': added (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1966): Sources / notes 'http://www.ffaa.net/aircraft/crusader/c…' -> 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; htt…'
- correction line 60: set 02 / AGM-65 / AGM-65G / ESP add_source = 'https://en.aviation-report.com/spanish-f-18-hornets-of-ala-15-in-zara…': add_source 'https://en.aviation-report.com/spanish-f-18-hornets-of-ala-15-in-zaragoza': added (page only)
  - Air-to-surface missiles / AGM-65 row 18 (AGM-65G / ESP / IOC 1990): Sources / notes 'hidden sheet, from Air-to-surface missi…' -> 'hidden sheet, from Air-to-surface missiles row 109; https:/…'

### Ruling 29: No workflow notes in live text: LAU-3/A's "round 1" becomes "earlier research notes"; four "no … operators line" notes become plain statements

- result applied_lines.tsv: designer_dates LAU-3 / LAU-3/A USA: designer row under LAU-3/A on Pods and racks / LAU-3 (None/1988 -> 1966/1968, code USA); master rows usn_lau-3a, usn_lau-3a_apache, usa_lau-3a_apache
  - Pods and racks / LAU-3: removed before row 3: LAU-3/A / (United States) / IOC -
  - Pods and racks / LAU-3: added, after row 3: LAU-3/A / USA / IOC 1966 (NAVAIR 11-85-5 July 1966 (earlier research notes) ; https:/…)
  - master Pods and racks row 88 (usn_lau-3a, usn_lau-3a_apache, usa_lau-3a_apache): ioc blank -> 1966; foc 1988 -> 1968; date_sources 'https://www.nationalmuseum.af.mil/Visit/Museum-Ex…' -> 'NAVAIR 11-85-5 July 1966 (earlier research notes) ; https://www.nationalmuseum.…'; date_basis 'n/a; US; in service by 1965-66 at the latest (Wil…' -> 'in service by 1966 (upper bound): NAVAIR 11-85-5 (July 1966) and an Army test r…'
- result applied_lines.tsv: designer_dates 1000 lb MC Mk 13 / 1000 lb MC Mk 13 GBR: designer row under 1000 lb MC Mk 13 on Bombs / 1000 lb MC Mk 13 (None/None -> 1970/1972, code GBR); master rows rn_mk13_1000lb
  - Bombs / 1000 lb MC Mk 13: removed before row 3: 1000 lb MC Mk 13 / (United Kingdom) / IOC -
  - Bombs / 1000 lb MC Mk 13: added, after row 3: 1000 lb MC Mk 13 / GBR / IOC 1970 (https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…)
  - master Bombs row 42 (rn_mk13_1000lb): ioc blank -> 1970; foc blank -> 1972; date_sources 'https://stephentaylorhistorian.com/wp-content/upl…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis 'n/a; Post-war British 1000 lb MC; absent from TM …' -> 'in service by 1970 (upper bound): Argentina took 454 kg (1000 lb) bombs, which …'
- result applied_lines.tsv: designer_dates BR-250 / BR-250 ESP: designer row under BR-250 on Bombs / BR-250 (None/None -> 1978/1980, code ESP); master rows spa_br-250
  - Bombs / BR-250: removed before row 3: BR-250 / (Spain) / IOC -
  - Bombs / BR-250: added, after row 3: BR-250 / ESP / IOC 1978 (https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…)
  - master Bombs row 29 (spa_br-250): ioc blank -> 1978; foc blank -> 1980; date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis 'n/a; confidence low' -> 'in service by 1978 (upper bound): Argentine Air Force acquired Expal 250 kg BR …'
- result applied_lines.tsv: designer_export LS-6 / LS-6/500 CHN: designer row under LS-6/500 on Bombs / LS-6 (None/2008 -> 2010/2012, code none); master rows plaaf_ls-6_500; first test 2006 kept (the line gives none)
  - Bombs / LS-6 row 10 (LS-6/500 / (China) / IOC 2010): IOC blank -> 2010; FOC 2008 -> 2012; Confidence 'Low' -> 'Medium'; Date basis 'announcement 2006; FOC = announcement +…' -> 'first delivery to anyone = Pakistan 2010 (SIPRI first deliv…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
  - master Bombs row 5 (plaaf_ls-6_500): ioc blank -> 2010; foc 2008 -> 2012; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv)'; date_basis 'announcement 2006; FOC = announcement + 2; Export…' -> 'first delivery to anyone = Pakistan 2010 (SIPRI first delivery year; order 2008…'
- result applied_lines.tsv: designer_export HMP-250 / bel_hmp-250 BEL: designer row under bel_hmp-250 on Pods and racks / HMP-250 (None/None -> 1985/1987, code none); master rows bel_hmp-250
  - Pods and racks / HMP-250 row 3 (bel_hmp-250 / (Belgium) / IOC 1985): IOC blank -> 1985; FOC blank -> 1987; Date basis 'n/a; Belgian operator use not documente…' -> 'approximate: weaponsystems.net gives development late 1970s…'; Sources / notes 'https://weaponsystems.net/system/1050-F…' -> 'https://weaponsystems.net/system/1050-FN+HMP'
  - master Pods and racks row 4 (bel_hmp-250): ioc blank -> 1985; foc blank -> 1987; date_sources 'https://weaponsystems.net/system/1050-FN+HMP [pro…' -> 'https://weaponsystems.net/system/1050-FN+HMP'; date_basis 'n/a; Belgian operator use not documented: A109BA …' -> 'approximate: weaponsystems.net gives development late 1970s, production from 19…'

### Ruling 30: KB 44: the two DEU rows merged; the designer row keeps its values and takes the old evidence row's sources

- correction line 61: merge 03 / KB 44 / KB 44 / DEU = 'keep=1984': kept IOC 1984; it takes the deleted rows' sources; deleted DEU, no IOC (https://kudos.dfo.no/dokument/2195684e-cb42-4681-8290-1d090e); master am_kb44 takes the sources too
  - Bombs / KB 44: removed before row 3: KB 44 / DEU / IOC 1984
  - Bombs / KB 44: removed before row 4: KB 44 / DEU / IOC -
  - Bombs / KB 44: added, after row 3: KB 44 / DEU / IOC 1984 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Bombs row 14 (am_kb44): date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1468 ; ht…'

### Ruling 31: The own-use candidates (AIM-9P-4, AIM-9S, Aspide Mk. 1A, JSM, JSM LAND, Kh-31M) go to queue_next.tsv for a later round; no split now

- No line is tagged with this number; see its title.

### Ruling 32: Under every heading of the round-3 workbooks, an operator row with the designer row's code (stores blank or the same, IOC blank or no earlier) merges into the designer row; other pairs are left and listed

- correction line 62: merge_pairs 01 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 63: merge_pairs 02 /  /  / : 0 merged into their designer rows. Left (2): AGM-114 / AGM-114K USA: different stores ('usa_agm-114k'; the designer row 'usa_agm-114k_hh'); AGM-114 / AGM-114K USA: different stores ('uav_agm-114k'; the designer row 'usa_agm-114k_hh')
  - (no sheet change)
- correction line 64: merge_pairs 03 /  /  / : 12 merged into their designer rows: 1000 lb MC Mk 13 / 1000 lb MC Mk 13 GBR; BR-250 / BR-250 ESP; BR-500 / BR-500 ESP; BRPS-250 / BRPS-250 ESP; M117 / M117 USA; M118 / M118 USA; SAMP Type 21 / SAMP Type 21 FRA; SAMP Type 25 / SAMP Type 25 FRA; Type 100 / Type 100-2 CHN; Type 250 / Type 250-3 CHN; Type 500 / Type 500-3 CHN; Type 500 / Type 500-2 CHN. Left (1): GBU-12 / GBU-12D USA: different stores ('uav_gbu-12d'; the designer row 'usn_gbu-12d')
  - Bombs / 1000 lb MC Mk 13 row 3 (1000 lb MC Mk 13 / GBR / IOC 1970): Sources / notes 'https://argentinaatwar.blogspot.com/202…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…'
  - Bombs / 1000 lb MC Mk 13: removed before row 5: 1000 lb MC Mk 13 / GBR / IOC -
  - Bombs / BR-250 row 3 (BR-250 / ESP / IOC 1978): Sources / notes 'https://argentinaatwar.blogspot.com/202…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…'
  - Bombs / BR-250: removed before row 5: BR-250 / ESP / IOC -
  - Bombs / BR-500 row 3 (BR-500 / ESP / IOC 1982): Sources / notes 'https://mna.ar/notas/1Mayo-Aniv-Bautism…' -> 'https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego.html ; ht…'
  - Bombs / BR-500: removed before row 5: BR-500 / ESP / IOC -
  - Bombs / BRPS-250: removed before row 3: BRPS-250 / ESP / IOC 2000
  - Bombs / BRPS-250: removed before row 4: BRPS-250 / ESP / IOC -
  - Bombs / BRPS-250: added, after row 3: BRPS-250 / ESP / IOC 2000 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-2000-177006 …)
  - Bombs / M117 row 3 (M117 / USA / IOC 1955): Sources / notes 'https://www.bulletpicker.com/pdf/OP-128…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https:/…'
  - Bombs / M117: removed before row 8: M117 / USA / IOC -
  - Bombs / M118: removed before row 3: M118 / USA / IOC 1955
  - Bombs / M118: removed before row 4: M118 / USA / IOC -
  - Bombs / M118: added, after row 3: M118 / USA / IOC 1955 (https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https:/…)
  - Bombs / SAMP Type 21: removed before row 4: SAMP Type 21 / FRA / IOC -
  - Bombs / SAMP Type 25: removed before row 3: SAMP Type 25 / FRA / IOC 1970
  - Bombs / SAMP Type 25: removed before row 4: SAMP Type 25 / FRA / IOC -
  - Bombs / SAMP Type 25: added, after row 3: SAMP Type 25 / FRA / IOC 1970 (https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; …)
  - Bombs / Type 100: removed before row 3: Type 100-2 / CHN / IOC 1979
  - Bombs / Type 100: removed before row 4: Type 100-2 / CHN / IOC -
  - Bombs / Type 100: added, after row 3: Type 100-2 / CHN / IOC 1979 (http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; …)
  - Bombs / Type 250: removed before row 3: Type 250-3 / CHN / IOC 1993
  - Bombs / Type 250: removed before row 4: Type 250-3 / CHN / IOC -
  - Bombs / Type 250: added, after row 3: Type 250-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
  - Bombs / Type 500: removed before row 3: Type 500-2 / CHN / IOC 1979
  - Bombs / Type 500: removed before row 4: Type 500-2 / CHN / IOC -
  - Bombs / Type 500: added, after row 3: Type 500-2 / CHN / IOC 1979 (http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; …)
  - Bombs / Type 500 row 6 (Type 500-3 / CHN / IOC 1993): Local designation blank -> '航炸500-3'
  - Bombs / Type 500: removed before row 8: Type 500-3 / CHN / IOC -
  - master Bombs row 7 (pla_type-3-250): date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'
  - master Bombs row 12 (fr_samp_t25): date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; https://www.irsem.fr…'
  - master Bombs row 29 (spa_br-250): date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'
  - master Bombs row 30 (spa_br-500): date_sources 'https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego…' -> 'https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego.html ; https://argentinaatwar…'
  - master Bombs row 32 (spa_brps-250): date_sources 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-20…' -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-2000-177006 ; https://aeronavesm…'
  - master Bombs row 42 (rn_mk13_1000lb): date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'
  - master Bombs row 51 (usaf_m117): date_sources 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https://www.bocn.co.uk/thre…'
  - master Bombs row 52 (usaf_m118): date_sources 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https://www.globalsecurity.…'
- correction line 65: merge_pairs 08 /  /  / : 14 merged into their designer rows: ALQ-164 / usmc_alq-164 USA; ALQ-167 / AN/ALQ-167 USA; HF-14 / HF-14 CHN; HF-20 / plaaf_hf-20 CHN; HF-20 / HF-20 (HS-90) CHN; KKR recon pod / KKR recon pod SUN; LAU-3 / LAU-3/A USA; M260 / M260 USA; Matra Type 155 / Matra Type 155 FRA; RKL-700 / RKL-700A EW Pod CHN; SPS-141 / SPS-141 SUN; TER (United States) / usn_ter_mk83_3 USA; TER (United States) / usn_ter_gbu12 USA; TER (United States) / TER USA
  - Pods and racks / ALQ-164 row 3 (usmc_alq-164 / USA / IOC 1991): Local designation blank -> 'AN/ALQ-164(V)'
  - Pods and racks / ALQ-164: removed before row 5: usmc_alq-164 / USA / IOC -
  - Pods and racks / ALQ-167 row 3 (AN/ALQ-167 / USA / IOC 1980): Local designation blank -> 'AN/ALQ-167(V)'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.globalsecurity.org/military/library/budget/fy20…'
  - Pods and racks / ALQ-167: removed before row 5: AN/ALQ-167 / USA / IOC -
  - Pods and racks / HF-14: removed before row 4: HF-14 / CHN / IOC -
  - Pods and racks / HF-20: removed before row 4: HF-20 (HS-90) / CHN / IOC -
  - Pods and racks / HF-20: removed before row 7: plaaf_hf-20 / CHN / IOC -
  - Pods and racks / KKR recon pod row 3 (KKR recon pod / SUN / IOC 1977): Local designation blank -> 'ККР'; Sources / notes 'https://warfor.me/konteyner-kompleksnoy…' -> 'https://warfor.me/konteyner-kompleksnoy-razvedki ; https://…'
  - Pods and racks / KKR recon pod: removed before row 10: KKR recon pod / SUN / IOC 1977
  - Pods and racks / LAU-3 row 3 (LAU-3/A / USA / IOC 1966): Sources / notes 'NAVAIR 11-85-5 July 1966 (earlier resea…' -> 'NAVAIR 11-85-5 July 1966 (earlier research notes) ; https:/…'
  - Pods and racks / LAU-3: removed before row 5: LAU-3/A / USA / IOC -
  - Pods and racks / M260: removed before row 3: M260 / USA / IOC 1989
  - Pods and racks / M260: removed before row 4: M260 / USA / IOC -
  - Pods and racks / M260: added, after row 3: M260 / USA / IOC 1989 (https://www.army.mil/article/42080/more_hydra_70_rockets_on…)
  - Pods and racks / Matra Type 155 row 3 (Matra Type 155 / FRA / IOC 1966): Sources / notes 'https://www.rafmuseum.org.uk/documents/…' -> 'https://www.rafmuseum.org.uk/documents/collections/1990-069…'
  - Pods and racks / Matra Type 155: removed before row 5: Matra Type 155 / FRA / IOC -
  - Pods and racks / RKL-700: removed before row 3: RKL-700A EW Pod / CHN / IOC 2013
  - Pods and racks / RKL-700: removed before row 4: RKL-700A EW Pod / CHN / IOC -
  - Pods and racks / RKL-700: added, after row 3: RKL-700A EW Pod / CHN / IOC 2013 (https://news.qq.com/rain/a/20250717A08ZUE00 ; http://mil.ne…)
  - Pods and racks / SPS-141 row 3 (SPS-141 / SUN / IOC 1969): Local designation blank -> 'SPS-141 Siren-F (Sirena)'; Sources / notes 'https://rusdarpa.ru/?p=1197 ; https://1…' -> 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tac…'
  - Pods and racks / SPS-141: removed before row 7: SPS-141 / SUN / IOC -
  - Pods and racks / TER (United States) row 3 (TER / USA / IOC 1967): Sources / notes 'https://skyhawk.org/article/mcbr-fitch …' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.general…'
  - Pods and racks / TER (United States): removed before row 5: TER / USA / IOC -
  - Pods and racks / TER (United States): removed before row 7: usn_ter_gbu12 / USA / IOC 1967
  - Pods and racks / TER (United States): removed before row 8: usn_ter_gbu12 / USA / IOC -
  - Pods and racks / TER (United States): added, after row 6: usn_ter_gbu12 / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
  - Pods and racks / TER (United States): removed before row 10: usn_ter_mk83_3 / USA / IOC 1967
  - Pods and racks / TER (United States): removed before row 11: usn_ter_mk83_3 / USA / IOC -
  - Pods and racks / TER (United States): added, after row 8: usn_ter_mk83_3 / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
  - master Pods and racks row 19 (plaaf_rkl-700a): date_sources 'https://news.qq.com/rain/a/20250717A08ZUE00 ; htt…' -> 'https://news.qq.com/rain/a/20250717A08ZUE00 ; http://mil.news.sina.com.cn/jssd/…'
  - master Pods and racks row 26 (fr_type155_sneb): date_sources 'https://www.rafmuseum.org.uk/documents/collection…' -> 'https://www.rafmuseum.org.uk/documents/collections/1990-0698-A_Hunter_FGA9_XG15…'
  - master Pods and racks row 39 (wp_pod_kkrm_vrecon): date_sources 'https://warfor.me/konteyner-kompleksnoy-razvedki …' -> 'https://warfor.me/konteyner-kompleksnoy-razvedki ; https://www.secretprojects.c…'
  - master Pods and racks row 43 (wp_pod_siren_jammer_f, wp_pod_siren_jammer_w): date_sources 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3…' -> 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tactique_part2_eng.html…'
  - master Pods and racks row 80 (usn_alq-167): date_sources 'https://www.globalsecurity.org/military/library/b…' -> 'https://www.globalsecurity.org/military/library/budget/fy2011/navy/fy11-apn-vol…'
  - master Pods and racks row 88 (usn_lau-3a, usn_lau-3a_apache, usa_lau-3a_apache): date_sources 'NAVAIR 11-85-5 July 1966 (earlier research notes)…' -> 'NAVAIR 11-85-5 July 1966 (earlier research notes) ; https://www.nationalmuseum.…'
  - master Pods and racks row 89 (usn_pod_m260): date_sources 'https://www.army.mil/article/42080/more_hydra_70_…' -> 'https://www.army.mil/article/42080/more_hydra_70_rockets_on_way ; https://www.g…'
  - master Pods and racks row 96 (usn_ter_mk82_3): date_sources 'https://skyhawk.org/article/mcbr-fitch ; http://w…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'
  - master Pods and racks row 97 (usn_ter_mk82_snakeye_3): date_sources 'https://skyhawk.org/article/mcbr-fitch ; http://w…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'
  - master Pods and racks row 101 (usn_ter_mk83_3): date_sources 'https://skyhawk.org/article/mcbr-fitch ; http://w…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'
  - master Pods and racks row 105 (usn_ter_gbu12): date_sources 'https://skyhawk.org/article/mcbr-fitch ; http://w…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'

### Result lines applied as researched (no ruling)

- result r3_03.tsv: designer_dates Aero 6A rocket pod / Aero 6A rocket pod (7) USA: designer row under Aero 6A rocket pod (7) on Pods and racks / Aero 6A rocket pod (None/1956 -> 1954/1956, code USA); master rows f4d_aero6a
  - Pods and racks / Aero 6A rocket pod: removed before row 3: Aero 6A rocket pod (7) / (United States) / IOC -
  - Pods and racks / Aero 6A rocket pod: added, after row 3: Aero 6A rocket pod (7) / USA / IOC 1954 (https://archive.org/stream/authorized2.75inrocketsforaircra…)
  - master Pods and racks row 77 (f4d_aero6a): operators blank -> 'USA'; ioc blank -> 1954; date_sources 'https://www.bulletpicker.com/pdf/OP-1793.pdf [ioc…' -> 'https://archive.org/stream/authorized2.75inrocketsforaircraft/Authorized%202.75…'; date_basis 'approximate (source: OP 1793 of 14 Sep 1954 names…' -> 'in service by 1954 (upper bound): OP 1793 of 14 Sep 1954 lists the Aero 6A-2 la…'
  - workbook 08 Glossary row 14 (Aero 6A rocket pod): Operators (E) adds USA (master Glossary: the same in D)
- result r3_03.tsv: designer_dates ALQ-164 / usmc_alq-164 USA: designer row under usmc_alq-164 on Pods and racks / ALQ-164 (None/None -> 1991/1993, code USA); master rows usmc_alq-164
  - Pods and racks / ALQ-164: removed before row 3: usmc_alq-164 / (United States) / IOC -
  - Pods and racks / ALQ-164: added, after row 3: usmc_alq-164 / USA / IOC 1991 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Pods and racks row 106 (usmc_alq-164): ioc blank -> 1991; foc blank -> 1993; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=634 ; htt…'; date_basis 'n/a; USMC AV-8B pod; ALQ-126B timeline: productio…' -> 'in service by 1991 (upper bound): Forecast International ALQ-126B timeline show…'
- result r3_03.tsv: designer_dates ALQ-167 / AN/ALQ-167 USA: designer row under AN/ALQ-167 on Pods and racks / ALQ-167 (None/None -> 1980/1982, code USA); master rows usn_alq-167
  - Pods and racks / ALQ-167: removed before row 3: AN/ALQ-167 / (United States) / IOC -
  - Pods and racks / ALQ-167: added, after row 3: AN/ALQ-167 / USA / IOC 1980 (https://www.globalsecurity.org/military/library/budget/fy20…)
  - master Pods and racks row 80 (usn_alq-167): ioc blank -> 1980; foc blank -> 1982; date_sources 'http://man.fas.org/dod-101/sys/ac/equip/an-alq-16…' -> 'https://www.globalsecurity.org/military/library/budget/fy2011/navy/fy11-apn-vol…'; date_basis 'n/a; US Navy; Rodale/Sanders pod from DLQ-3B line…' -> 'first delivery 1980: US Navy FY2011 APN-5 budget item says original variants of…'
- result r3_03.tsv: designer_dates HF-14 / HF-14 CHN: designer row under HF-14 on Pods and racks / HF-14 (None/None -> 2019/2021, code CHN); master rows plaaf_hf-14
  - Pods and racks / HF-14: removed before row 3: HF-14 / (China) / IOC -
  - Pods and racks / HF-14: added, after row 3: HF-14 / CHN / IOC 2019 (https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.…)
  - master Pods and racks row 10 (plaaf_hf-14): ioc blank -> 2019; foc blank -> 2021; date_sources 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka…' -> 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.html ; https://www.1…'; date_basis 'n/a; PLAAF; 130 mm rocket developed for improved …' -> 'in service by 2019 (upper bound): Sina Military 22 Feb 2019 shows JH-7A with 13…'
- result r3_03.tsv: designer_dates HF-20 / HF-20 (HS-90) CHN: designer row under HF-20 (HS-90) on Pods and racks / HF-20 (None/None -> 2019/2021, code CHN); master rows plaaf_hf-20_hs-90
  - Pods and racks / HF-20: removed before row 3: HF-20 (HS-90) / (China) / IOC -
  - Pods and racks / HF-20: added, after row 3: HF-20 (HS-90) / CHN / IOC 2019 (https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.…)
  - master Pods and racks row 11 (plaaf_hf-20_hs-90): ioc blank -> 2019; foc blank -> 2021; date_sources blank -> 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.html'; date_basis 'contents; confidence low' -> 'in service by 2019 (upper bound): Sina Military 22 Feb 2019 names the HF-20 16-…'
- result r3_03.tsv: designer_dates HF-20 / plaaf_hf-20 CHN: designer row under plaaf_hf-20 on Pods and racks / HF-20 (None/None -> 2019/2021, code CHN); master rows plaaf_hf-20
  - Pods and racks / HF-20: removed before row 6: plaaf_hf-20 / (China) / IOC -
  - Pods and racks / HF-20: added, after row 6: plaaf_hf-20 / CHN / IOC 2019 (https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.…)
  - master Pods and racks row 22 (plaaf_hf-20): ioc blank -> 2019; foc blank -> 2021; date_sources 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka…' -> 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.html'; date_basis 'n/a; Developed for J-11B; also on J-15, J-16; yea…' -> 'in service by 2019 (upper bound): Sina Military 22 Feb 2019 names the HF-20 16-…'
- result r3_03.tsv: designer_dates KKR recon pod / KKR recon pod SUN: designer row under KKR recon pod on Pods and racks / KKR recon pod (None/None -> 1977/1979, code SUN); master rows wp_pod_kkrm_vrecon
  - Pods and racks / KKR recon pod: removed before row 3: KKR recon pod / (Soviet Union / Russia) / IOC -
  - Pods and racks / KKR recon pod: added, after row 3: KKR recon pod / SUN / IOC 1977 (https://warfor.me/konteyner-kompleksnoy-razvedki ; https://…)
  - master Pods and racks row 39 (wp_pod_kkrm_vrecon): ioc blank -> 1977; foc blank -> 1979; date_sources 'https://warfor.me/konteyner-kompleksnoy-razvedki …' -> 'https://warfor.me/konteyner-kompleksnoy-razvedki ; https://www.secretprojects.c…'; date_basis 'n/a; Soviet VVS, Su-17M3R/M4R; appeared after the…' -> 'first delivery about 1977, inferred: KKR pod testing began 1975 (Su-20) and 197…'
- result r3_03.tsv: designer_dates M260 / M260 USA: designer row under M260 on Pods and racks / M260 (None/1988 -> 1989/1991, code USA); master rows usn_pod_m260; first test 1980 kept (the line gives none)
  - Pods and racks / M260: removed before row 3: M260 / (United States) / IOC -
  - Pods and racks / M260: added, after row 3: M260 / USA / IOC 1989 (https://www.army.mil/article/42080/more_hydra_70_rockets_on…)
  - master Pods and racks row 89 (usn_pod_m260): ioc blank -> 1989; foc 1988 -> 1991; date_sources 'https://apps.dtic.mil/sti/pdfs/ADA101461.pdf [fir…' -> 'https://www.army.mil/article/42080/more_hydra_70_rockets_on_way ; https://www.g…'; date_basis 'n/a; Army launcher (OH-58D, AH-1F; USMC AH-1W lat…' -> 'in service by 1989 (upper bound): Army.mil 2010 says the Hydra-70 rocket system…'
- result r3_03.tsv: designer_dates M260 / M260 (APKWS II) USA: designer row under M260 (APKWS II) on Pods and racks / M260 (None/2012 -> 2012/2014, code USA); master rows usn_agr-20b_apache
  - Pods and racks / M260: removed before row 6: M260 (APKWS II) / (United States) / IOC -
  - Pods and racks / M260: added, after row 6: M260 (APKWS II) / USA / IOC 2012 (http://www.navair.navy.mil/product/APKWS ; https://www.nava…)
  - master Pods and racks row 90 (usn_agr-20b_apache): operators blank -> 'USA'; ioc blank -> 2012; foc 2012 -> 2014; date_sources 'https://www.navair.navy.mil/node/18941 [contents]…' -> 'http://www.navair.navy.mil/product/APKWS ; https://www.navair.navy.mil/node/189…'; date_basis 'contents; Package of a rocket launcher plus APKWS…' -> 'first delivery 2012: contents row, dated by APKWS II; NAVAIR says production be…'
- result r3_03.tsv: designer_dates M261 / M261 (APKWS II) USA: designer row under M261 (APKWS II) on Pods and racks / M261 (None/2012 -> 2012/2014, code USA); master rows usn_lau-3a_apkws
  - Pods and racks / M261: removed before row 3: M261 (APKWS II) / (United States) / IOC -
  - Pods and racks / M261: added, after row 3: M261 (APKWS II) / USA / IOC 2012 (http://www.navair.navy.mil/product/APKWS ; https://www.nava…)
  - master Pods and racks row 91 (usn_lau-3a_apkws): operators blank -> 'USA'; ioc blank -> 2012; foc 2012 -> 2014; date_sources 'https://www.navair.navy.mil/node/18941 [contents]…' -> 'http://www.navair.navy.mil/product/APKWS ; https://www.navair.navy.mil/node/189…'; date_basis 'contents; Package of a rocket launcher plus APKWS…' -> 'first delivery 2012: contents row, dated by APKWS II; NAVAIR says production be…'
  - workbook 08 Glossary row 55 (M261): Operators (E) adds USA (master Glossary: the same in D)
- result r3_04.tsv: designer_dates Matra Type 155 / Matra Type 155 FRA: designer row under Matra Type 155 on Pods and racks / Matra Type 155 (None/1957 -> 1966/1968, code FRA); master rows fr_type155_sneb; first test 1954 kept (the line gives none)
  - Pods and racks / Matra Type 155: removed before row 3: Matra Type 155 / (France) / IOC -
  - Pods and racks / Matra Type 155: added, after row 3: Matra Type 155 / FRA / IOC 1966 (https://www.rafmuseum.org.uk/documents/collections/1990-069…)
  - master Pods and racks row 26 (fr_type155_sneb): ioc blank -> 1966; foc 1957 -> 1968; date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.rafmuseum.org.uk/documents/collections/1990-0698-A_Hunter_FGA9_XG15…'; date_basis 'n/a (no sourced service/delivery year for the lau…' -> 'in service by 1966 (upper bound): RAF Museum record of Hunter FGA.9 XG154 says …'
- result r3_04.tsv: designer_export plaaf_yings-iii / plaaf_yings-iii CHN: designer row under plaaf_yings-iii on Pods and racks / plaaf_yings-iii (None/2018 -> 2016/2018, code none); master rows plaaf_yings-iii
  - Pods and racks / plaaf_yings-iii row 3 (plaaf_yings-iii / (China) / IOC 2016): IOC blank -> 2016; Date basis 'announcement 2016; FOC = announcement +…' -> 'announcement 2016 (third-best date, no delivery record): fi…'; Sources / notes 'https://mil.sina.cn/sd/2017-12-29/detai…' -> 'https://mil.sina.cn/sd/2017-12-29/detail-ifypyuve2689042.d.…'
  - master Pods and racks row 23 (plaaf_yings-iii): ioc blank -> 2016; date_sources 'https://mil.sina.cn/sd/2017-12-29/detail-ifypyuve…' -> 'https://mil.sina.cn/sd/2017-12-29/detail-ifypyuve2689042.d.html?vt=4 ; https://…'; date_basis 'announcement 2016; FOC = announcement + 2; Domest…' -> 'announcement 2016 (third-best date, no delivery record): first shown at Zhuhai …'
- result r3_04.tsv: designer_dates RKL-600 / RKL-600 ESM Pod CHN: designer row under RKL-600 ESM Pod on Pods and racks / RKL-600 (None/2020 -> 2018/2020, code CHN); master rows plaaf_h-6j_esm_pod
  - Pods and racks / RKL-600: removed before row 3: RKL-600 ESM Pod / (China) / IOC -
  - Pods and racks / RKL-600: added, after row 3: RKL-600 ESM Pod / CHN / IOC 2018 (https://thediplomat.com/2018/10/chinas-navy-deploys-new-h-6…)
  - master Pods and racks row 18 (plaaf_h-6j_esm_pod): operators blank -> 'CHN'; ioc blank -> 2018; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://thediplomat.com/2018/10/chinas-navy-deploys-new-h-6j-anti-ship-cruise-m…'; date_basis "approximate (source: 'four H-6Js were first spott…" -> "in service by 2018 (upper bound): Jane's via The Diplomat 12 Oct 2018 - first f…"
  - workbook 08 Glossary row 71 (RKL-600): Operators (E) adds CHN (master Glossary: the same in D)
- result r3_04.tsv: designer_dates RKL-700 / RKL-700A EW Pod CHN: designer row under RKL-700A EW Pod on Pods and racks / RKL-700 (None/2016 -> 2013/2015, code CHN); master rows plaaf_rkl-700a
  - Pods and racks / RKL-700: removed before row 3: RKL-700A EW Pod / (China) / IOC -
  - Pods and racks / RKL-700: added, after row 3: RKL-700A EW Pod / CHN / IOC 2013 (https://news.qq.com/rain/a/20250717A08ZUE00 ; http://mil.ne…)
  - master Pods and racks row 19 (plaaf_rkl-700a): ioc blank -> 2013; foc 2016 -> 2015; date_sources 'http://chinese-military-aviation.blogspot.com/p/a…' -> 'https://news.qq.com/rain/a/20250717A08ZUE00 ; http://mil.news.sina.com.cn/jssd/…'; date_basis 'announcement 2014; FOC = announcement + 2; KG600 …' -> 'in service by 2013 (upper bound): Chinese press (qq.com 2025) says earliest exp…'
- result r3_05.tsv: designer_export BBM2 / BBM2 CHN: designer row under BBM2 on Bombs / BBM2 (None/None -> 2016/2018, code none); master rows plaaf_bbm2
  - Bombs / BBM2 row 3 (BBM2 / (China) / IOC 2016): IOC blank -> 2016; FOC blank -> 2018; Date basis 'n/a; confidence low' -> 'announcement 2016 (third tier, nothing else found): CS/BBM2…'; Sources / notes blank -> 'https://news.sohu.com/20161102/n472070972.shtml ; https://w…'
  - master Bombs row 60 (plaaf_bbm2): ioc blank -> 2016; foc blank -> 2018; date_sources blank -> 'https://news.sohu.com/20161102/n472070972.shtml ; https://www.hk01.com/%E5%8D%B…'; date_basis 'n/a; confidence low' -> 'announcement 2016 (third tier, nothing else found): CS/BBM2 100 kg glide bomb s…'
- result r3_05.tsv: designer_export BR-125 / BR-125 ESP: designer row under BR-125 on Bombs / BR-125 (None/None -> 1978/1980, code none); master rows spa_br-125
  - Bombs / BR-125 row 3 (BR-125 / (Spain) / IOC 1978): IOC blank -> 1978; FOC blank -> 1980; Date basis 'n/a; confidence low' -> 'in service by 1978 (upper bound): Argentine Air Force acqui…'; Sources / notes 'https://argentinaatwar.blogspot.com/202…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…'
  - master Bombs row 28 (spa_br-125): ioc blank -> 1978; foc blank -> 1980; date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis 'n/a; confidence low' -> 'in service by 1978 (upper bound): Argentine Air Force acquired Expal 125 kg and…'
- result r3_05.tsv: designer_dates BR-500 / BR-500 ESP: designer row under BR-500 on Bombs / BR-500 (None/None -> 1982/1984, code ESP); master rows spa_br-500
  - Bombs / BR-500: removed before row 3: BR-500 / (Spain) / IOC -
  - Bombs / BR-500: added, after row 3: BR-500 / ESP / IOC 1982 (https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego.html ; ht…)
  - master Bombs row 30 (spa_br-500): ioc blank -> 1982; foc blank -> 1984; date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego.html ; https://argentinaatwar…'; date_basis 'n/a; confidence low' -> 'in service by 1982 (upper bound): Expal BR 500 listed among Argentine Dagger we…'
- result r3_05.tsv: designer_dates BRPS-250 / BRPS-250 ESP: designer row under BRPS-250 on Bombs / BRPS-250 (None/None -> 2000/2002, code ESP); master rows spa_brps-250
  - Bombs / BRPS-250: removed before row 3: BRPS-250 / (Spain) / IOC -
  - Bombs / BRPS-250: added, after row 3: BRPS-250 / ESP / IOC 2000 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-2000-177006 …)
  - master Bombs row 32 (spa_brps-250): ioc blank -> 2000; foc blank -> 2002; date_sources 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-20…' -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-2000-177006 ; https://aeronavesm…'; date_basis 'n/a; confidence low' -> 'in service by 2000 (upper bound): BOE 25 Jul 2000 (Ejercito del Aire) awards re…'
- result r3_05.tsv: designer_export GB-1000 / GB-1000 CHN: designer row under GB-1000 on Bombs / GB-1000 (None/2014 -> 2012/2014, code none); master rows plaaf_gb-1000
  - Bombs / GB-1000 row 3 (GB-1000 / (China) / IOC 2012): IOC blank -> 2012; Date basis 'announcement 2012; FOC = announcement +…' -> 'announcement 2012 (third tier, nothing else found): TG1000 …'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ;…'
  - master Bombs row 64 (plaaf_gb-1000): ioc blank -> 2012; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ; https://www.globals…'; date_basis 'announcement 2012; FOC = announcement + 2; Norinc…' -> 'announcement 2012 (third tier, nothing else found): TG1000 (later GB1000/GB5) s…'
- result r3_05.tsv: designer_export GB-250 / GB-250 CHN: designer row under GB-250 on Bombs / GB-250 (None/2014 -> 2012/2014, code none); master rows plaaf_gb-250
  - Bombs / GB-250 row 3 (GB-250 / (China) / IOC 2012): IOC blank -> 2012; Date basis 'announcement 2012; FOC = announcement +…' -> 'announcement 2012 (third tier, nothing else found): TG250 (…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ;…'
  - master Bombs row 65 (plaaf_gb-250): ioc blank -> 2012; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ; https://www.globals…'; date_basis 'announcement 2012; FOC = announcement + 2; Norinc…' -> 'announcement 2012 (third tier, nothing else found): TG250 (later GB250/GB3) sho…'
- result r3_05.tsv: designer_export GB-3 / GB-3 CHN: designer row under GB-3 on Bombs / GB-3 (None/2014 -> 2012/2014, code none); master rows plaaf_gb-3
  - Bombs / GB-3 row 3 (GB-3 / (China) / IOC 2012): IOC blank -> 2012; Date basis 'announcement 2012; FOC = announcement +…' -> 'announcement 2012 (third tier, nothing else found): GB3 = G…'; Sources / notes 'https://en.wikipedia.org/wiki/TG_PGB [i…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ;…'
  - master Bombs row 66 (plaaf_gb-3): ioc blank -> 2012; date_sources 'https://en.wikipedia.org/wiki/TG_PGB [ioc] http:/…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ; https://www.globals…'; date_basis 'announcement 2012; FOC = announcement + 2; PLAAF …' -> 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG250, shown …'
- result applied_lines.tsv: designer_dates BRP-250 / BRP-250 ESP: designer row under BRP-250 on Bombs / BRP-250 (None/1972 -> 1978/1980, code ESP); master rows spa_brp-250
  - Bombs / BRP-250: removed before row 3: BRP-250 / (Spain) / IOC -
  - Bombs / BRP-250: added, after row 3: BRP-250 / ESP / IOC 1978 (https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…)
  - master Bombs row 31 (spa_brp-250): operators 'ARG' -> 'ARG, ESP'; ioc blank -> 1978; foc 1972 -> 1980; date_sources 'https://weaponsparade.com/weapon/expal-brp-250-ge…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis "approximate (source: 'Entered service 1970s') 197…" -> 'in service by 1978 (upper bound): Argentina acquired Expal 250 kg bombs with sm…'
  - workbook 03 Glossary row 17 (BRP-250): Operators (E) adds ESP (master Glossary: the same in D)
- result applied_lines.tsv: designer_export LS-6 / LS-6/250 CHN: designer row under LS-6/250 on Bombs / LS-6 (None/2008 -> 2019/2021, code none); master rows plaaf_ls-6_250; first test 2006 kept (the line gives none)
  - Bombs / LS-6 row 7 (LS-6/250 / (China) / IOC 2019): IOC blank -> 2019; FOC 2008 -> 2021; Date basis 'announcement 2006; FOC = announcement +…' -> 'in service by 2019 (upper bound): Bangladesh Air Force F-7B…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'http://imil.ifeng.com/60586666/news.shtml ; https://tenderi…'
  - master Bombs row 4 (plaaf_ls-6_250): ioc blank -> 2019; foc 2008 -> 2021; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'http://imil.ifeng.com/60586666/news.shtml ; https://tenderimpulse.com/governmen…'; date_basis 'announcement 2006; FOC = announcement + 2; Export…' -> 'in service by 2019 (upper bound): Bangladesh Air Force F-7BGI photographed with…'

## Step 2: round-3 research results

Designer lines follow round 2's rule (the designer gets an Operators code only when the line says "designer used: yes"). An operators line for the designer's own code fills or updates the heading's own row, never the designer row. A check line with a local designation writes column D of the designer row; other check lines are answers for the controller.

Applied (62):

- r3_01.tsv: operators GBU-49 / GBU-49 USA: own row USA under GBU-49 on Bombs / GBU-49 (research pending -> 2018/2020, Medium); the designer row is not changed
- r3_01.tsv: operators Meteor / Meteor GBR: own row GBR under Meteor on Air-to-air missiles / Meteor (2016/2018 -> 2018/2019, High); the designer row is not changed
- r3_02.tsv: check AIM-7 / AIM-7C USA: Local designation (D) of the designer row under AIM-7C on Air-to-air missiles / AIM-7: 'blank' -> 'AAM-N-6' (page only)
- r3_02.tsv: check AGM-45 / AGM-45A USA: Local designation (D) of the designer row under AGM-45A on Air-to-surface missiles / AGM-45: 'blank' -> 'ASM-N-10' (page only)
- r3_02.tsv: check Kh-31 / Kh-31M RUS: Local designation (D) of the designer row under Kh-31M on Air-to-surface missiles / Kh-31: 'blank' -> 'Kh-31AD' (page only)
- r3_02.tsv: check Marte / Marte-1 ITA: Local designation (D) of the designer row under Marte-1 on Air-to-surface missiles / Marte: 'blank' -> 'Marte Mk 1' (page only)
- r3_03.tsv: designer_dates Aero 6A rocket pod / Aero 6A rocket pod (7) USA: designer row under Aero 6A rocket pod (7) on Pods and racks / Aero 6A rocket pod (None/1956 -> 1954/1956, code USA); master rows f4d_aero6a
- r3_03.tsv: designer_dates ALQ-164 / usmc_alq-164 USA: designer row under usmc_alq-164 on Pods and racks / ALQ-164 (None/None -> 1991/1993, code USA); master rows usmc_alq-164
- r3_03.tsv: designer_dates ALQ-167 / AN/ALQ-167 USA: designer row under AN/ALQ-167 on Pods and racks / ALQ-167 (None/None -> 1980/1982, code USA); master rows usn_alq-167
- r3_03.tsv: designer_dates HF-14 / HF-14 CHN: designer row under HF-14 on Pods and racks / HF-14 (None/None -> 2019/2021, code CHN); master rows plaaf_hf-14
- r3_03.tsv: designer_dates HF-20 / HF-20 (HS-90) CHN: designer row under HF-20 (HS-90) on Pods and racks / HF-20 (None/None -> 2019/2021, code CHN); master rows plaaf_hf-20_hs-90
- r3_03.tsv: designer_dates HF-20 / plaaf_hf-20 CHN: designer row under plaaf_hf-20 on Pods and racks / HF-20 (None/None -> 2019/2021, code CHN); master rows plaaf_hf-20
- r3_03.tsv: designer_dates KKR recon pod / KKR recon pod SUN: designer row under KKR recon pod on Pods and racks / KKR recon pod (None/None -> 1977/1979, code SUN); master rows wp_pod_kkrm_vrecon
- r3_03.tsv: designer_dates M260 / M260 USA: designer row under M260 on Pods and racks / M260 (None/1988 -> 1989/1991, code USA); master rows usn_pod_m260; first test 1980 kept (the line gives none)
- r3_03.tsv: designer_dates M260 / M260 (APKWS II) USA: designer row under M260 (APKWS II) on Pods and racks / M260 (None/2012 -> 2012/2014, code USA); master rows usn_agr-20b_apache
- r3_03.tsv: designer_dates M261 / M261 (APKWS II) USA: designer row under M261 (APKWS II) on Pods and racks / M261 (None/2012 -> 2012/2014, code USA); master rows usn_lau-3a_apkws
- r3_04.tsv: designer_dates Matra Type 155 / Matra Type 155 FRA: designer row under Matra Type 155 on Pods and racks / Matra Type 155 (None/1957 -> 1966/1968, code FRA); master rows fr_type155_sneb; first test 1954 kept (the line gives none)
- r3_04.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (1965/1970 -> 1965/1967, code USA); master rows usn_mer_mk82_6, usn_mer_rockeye_6; first test 1959 kept (the line gives none)
- r3_04.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (1965/1967 -> 1965/1967, code USA); master rows usn_mer_mk82_snakeye_6, usn_mer_rockeye_6; first test 1959 kept (the line gives none)
- r3_04.tsv: designer_export plaaf_yings-iii / plaaf_yings-iii CHN: designer row under plaaf_yings-iii on Pods and racks / plaaf_yings-iii (None/2018 -> 2016/2018, code none); master rows plaaf_yings-iii
- r3_04.tsv: designer_dates RKL-600 / RKL-600 ESM Pod CHN: designer row under RKL-600 ESM Pod on Pods and racks / RKL-600 (None/2020 -> 2018/2020, code CHN); master rows plaaf_h-6j_esm_pod
- r3_04.tsv: designer_dates RKL-700 / RKL-700A EW Pod CHN: designer row under RKL-700A EW Pod on Pods and racks / RKL-700 (None/2016 -> 2013/2015, code CHN); master rows plaaf_rkl-700a
- r3_04.tsv: designer_dates TER (United States) / TER USA: designer row under TER on Pods and racks / TER (United States) (None/1957 -> 1967/1969, code USA); master rows usn_ter_mk82_3
- r3_04.tsv: designer_dates TER (United States) / TER USA: designer row under TER on Pods and racks / TER (United States) (1967/1969 -> 1967/1969, code USA); master rows usn_ter_mk82_snakeye_3, usn_ter_mk82_3
- r3_04.tsv: designer_dates TER (United States) / usn_ter_gbu12 USA: designer row under usn_ter_gbu12 on Pods and racks / TER (United States) (None/1978 -> 1967/1969, code USA); master rows usn_ter_gbu12
- r3_04.tsv: designer_dates TER (United States) / usn_ter_mk83_3 USA: designer row under usn_ter_mk83_3 on Pods and racks / TER (United States) (None/1957 -> 1967/1969, code USA); master rows usn_ter_mk83_3
- r3_05.tsv: designer_export BBM2 / BBM2 CHN: designer row under BBM2 on Bombs / BBM2 (None/None -> 2016/2018, code none); master rows plaaf_bbm2
- r3_05.tsv: designer_export BR-125 / BR-125 ESP: designer row under BR-125 on Bombs / BR-125 (None/None -> 1978/1980, code none); master rows spa_br-125
- r3_05.tsv: designer_dates BR-500 / BR-500 ESP: designer row under BR-500 on Bombs / BR-500 (None/None -> 1982/1984, code ESP); master rows spa_br-500
- r3_05.tsv: designer_dates BRPS-250 / BRPS-250 ESP: designer row under BRPS-250 on Bombs / BRPS-250 (None/None -> 2000/2002, code ESP); master rows spa_brps-250
- r3_05.tsv: designer_export GB-1000 / GB-1000 CHN: designer row under GB-1000 on Bombs / GB-1000 (None/2014 -> 2012/2014, code none); master rows plaaf_gb-1000
- r3_05.tsv: designer_export GB-250 / GB-250 CHN: designer row under GB-250 on Bombs / GB-250 (None/2014 -> 2012/2014, code none); master rows plaaf_gb-250
- r3_05.tsv: designer_export GB-3 / GB-3 CHN: designer row under GB-3 on Bombs / GB-3 (None/2014 -> 2012/2014, code none); master rows plaaf_gb-3
- r3_06.tsv: designer_dates M117 / M117 USA: designer row under M117 on Bombs / M117 (None/1957 -> 1955/1957, code USA); master rows usaf_m117
- r3_06.tsv: designer_dates M118 / M118 USA: designer row under M118 on Bombs / M118 (None/1957 -> 1955/1957, code USA); master rows usaf_m118
- r3_06.tsv: designer_dates OFAB-250 / OFAB-250-270 SUN: designer row under OFAB-250-270 on Bombs / OFAB-250 (None/None -> 1959/1961, code SUN); master rows sov_il102_fab250
- r3_06.tsv: designer_dates RBK-250 / RBK-250 SUN: designer row under RBK-250 on Bombs / RBK-250 (None/1982 -> 1960/1962, code SUN); master rows wp_rbk-250; first test 1970 dropped (later than the new IOC)
- r3_06.tsv: designer_dates SAMP Type 21 / SAMP Type 21 FRA: designer row under SAMP Type 21 on Bombs / SAMP Type 21 (None/None -> 1970/1972, code FRA); master rows fr_samp_t21
- r3_06.tsv: designer_dates SAMP Type 25 / SAMP Type 25 FRA: designer row under SAMP Type 25 on Bombs / SAMP Type 25 (None/None -> 1970/1972, code FRA); master rows fr_samp_t25
- r3_06.tsv: designer_dates STABO / STABO DEU: designer row under STABO on Bombs / STABO (None/None -> 1987/1989, code DEU); master rows am_stabo; first test 1978 kept (the line gives none)
- r3_06.tsv: designer_dates Type 100 / Type 100-2 CHN: designer row under Type 100-2 on Bombs / Type 100 (None/None -> 1979/1981, code CHN); master rows pla_type-2; first test 1967 kept (the line gives none)
- r3_06.tsv: designer_dates Type 250 / Type 250-3 CHN: designer row under Type 250-3 on Bombs / Type 250 (None/1992 -> 1993/1995, code CHN); master rows pla_type-3-250
- r3_06.tsv: designer_dates Type 500 / Type 500-2 CHN: designer row under Type 500-2 on Bombs / Type 500 (None/None -> 1979/1981, code CHN); master rows plaaf_500-ⅱ; first test 1967 kept (the line gives none)
- r3_06.tsv: designer_dates Type 500 / Type 500-3 CHN: designer row under Type 500-3 on Bombs / Type 500 (None/1992 -> 1993/1995, code CHN); master rows plaaf_500-ⅲ, pla_type-3-500
- r3_06.tsv: designer_dates Type 500 / Type 500-3 CHN: designer row under Type 500-3 on Bombs / Type 500 (1993/1995 -> 1993/1995, code CHN); master rows pla_type-3-500, plaaf_500-ⅲ
- applied_lines.tsv: designer_dates AIM-26 / AIM-26B USA: designer row under AIM-26B on Air-to-air missiles / AIM-26 (1962/1964 -> 1962/1964, code USA); master rows swe_rb27
- applied_lines.tsv: designer_dates AIM-9 / AIM-9E USA: designer row under AIM-9E on Air-to-air missiles / AIM-9 (1967/1969 -> 1967/1969, code USA); master rows usaf_aim-9e
- applied_lines.tsv: designer_dates AIM-9 / AIM-9J USA: designer row under AIM-9J on Air-to-air missiles / AIM-9 (1972/1974 -> 1972/1974, code USA); master rows usaf_aim-9j; first test 1968 kept (the line gives none)
- applied_lines.tsv: designer_dates Aspide / Aspide Mk. 1A ITA: designer row under Aspide Mk. 1A on Air-to-air missiles / Aspide (1988/1990 -> 1988/1990, code ITA); master rows am_aspide_1_air
- applied_lines.tsv: designer_dates AGM-65 / AGM-65F USA: designer row under AGM-65F on Air-to-surface missiles / AGM-65 (1991/1993 -> 1991/1993, code USA); master rows usn_agm-65f; first test 1989 kept (the line gives none)
- applied_lines.tsv: designer_dates LAU-68 / LAU-68 USA: designer row under LAU-68 on Pods and racks / LAU-68 (pending -> 1969/1971, code USA); master rows none
- applied_lines.tsv: designer_dates SPS-141 / SPS-141 SUN: designer row under SPS-141 on Pods and racks / SPS-141 (None/1969 -> 1969/1971, code SUN); master rows wp_pod_siren_jammer_f, wp_pod_siren_jammer_w
- applied_lines.tsv: designer_dates BRP-250 / BRP-250 ESP: designer row under BRP-250 on Bombs / BRP-250 (None/1972 -> 1978/1980, code ESP); master rows spa_brp-250
- applied_lines.tsv: designer_dates KB 44 / KB 44 DEU: designer row under KB 44 on Bombs / KB 44 (None/None -> 1984/1986, code DEU); master rows am_kb44; first test 1978 kept (the line gives none)
- applied_lines.tsv: operators STABO / STABO ITA: new row under STABO on Bombs / STABO
- applied_lines.tsv: designer_export LS-6 / LS-6/250 CHN: designer row under LS-6/250 on Bombs / LS-6 (None/2008 -> 2019/2021, code none); master rows plaaf_ls-6_250; first test 2006 kept (the line gives none)
- applied_lines.tsv: designer_dates OFAB-100 / OFAB-100-120 SUN: designer row under OFAB-100-120 on Bombs / OFAB-100 (None/None -> 1989/1991, code SUN); master rows wp_fab-100
- applied_lines.tsv: designer_dates LAU-3 / LAU-3/A USA: designer row under LAU-3/A on Pods and racks / LAU-3 (None/1988 -> 1966/1968, code USA); master rows usn_lau-3a, usn_lau-3a_apache, usa_lau-3a_apache
- applied_lines.tsv: designer_dates 1000 lb MC Mk 13 / 1000 lb MC Mk 13 GBR: designer row under 1000 lb MC Mk 13 on Bombs / 1000 lb MC Mk 13 (None/None -> 1970/1972, code GBR); master rows rn_mk13_1000lb
- applied_lines.tsv: designer_dates BR-250 / BR-250 ESP: designer row under BR-250 on Bombs / BR-250 (None/None -> 1978/1980, code ESP); master rows spa_br-250
- applied_lines.tsv: designer_export LS-6 / LS-6/500 CHN: designer row under LS-6/500 on Bombs / LS-6 (None/2008 -> 2010/2012, code none); master rows plaaf_ls-6_500; first test 2006 kept (the line gives none)
- applied_lines.tsv: designer_export HMP-250 / bel_hmp-250 BEL: designer row under bel_hmp-250 on Pods and racks / HMP-250 (None/None -> 1985/1987, code none); master rows bel_hmp-250

Not applied (0):

- none

Dropped by research/round3/drop.tsv (32):

- r3_01.tsv: check AIM-26 / AIM-26B USA: rewritten in applied_lines.tsv (ruling 8): the check line as the designer line, without its note to the controller
- r3_01.tsv: check AIM-9 / AIM-9E USA: rewritten in applied_lines.tsv (ruling 9): the check line as the designer line
- r3_01.tsv: check AIM-9 / AIM-9B FRA: ruling 9: applied by corrections (France's AIM-9E row moves to AIM-9B with this line's values, in US spelling)
- r3_01.tsv: check AIM-9 / AIM-9J USA: rewritten in applied_lines.tsv (ruling 10): the check line as the designer line
- r3_01.tsv: check AIM-9 / AIM-9J IRN: ruling 10: applied by corrections (Iran's row 1973/1975 Low, without the line's note about what to research)
- r3_01.tsv: check Aspide / Aspide Mk. 1A ITA (IOC 1987): ruling 11: the designer row does not move (China's 1987 rests on SIPRI alone, against a conflicting Japanese source)
- r3_01.tsv: check Aspide / Aspide Mk. 1A ITA (IOC 1988): rewritten in applied_lines.tsv (ruling 11): the Italian own-use line as the designer line, designer used: yes
- r3_01.tsv: check Aspide / Aspide Mk. 1A CHN: ruling 11: applied by corrections (China's row stays 1987, Low)
- r3_01.tsv: check AGM-65 / AGM-65F USA (IOC 1990): ruling 12: the designer row does not move
- r3_01.tsv: check AGM-65 / AGM-65F ESP: ruling 12: Spain's row moves to the AGM-65G heading (corrections)
- r3_01.tsv: check AGM-65 / AGM-65F USA (IOC 1991): rewritten in applied_lines.tsv (ruling 12): the US Navy own-use line as the designer line, designer used: yes
- r3_01.tsv: operators AIM-9 / AIM-9P-3 USA: ruling 13: the USA own row keeps 1983/1985 (the owner's statement); this line's finding and two sources go on it by corrections
- r3_02.tsv: designer_dates LAU-68 / LAU-68 USA: ruling 15: its 1972 upper bound is later than Australia's 1969 row; applied_lines.tsv holds the ruled line
- r3_02.tsv: designer_dates Kh-31 / Kh-31A1 RUS: ruling 16: SIPRI's Kh-31A1 covers the Kh-31A and the Kh-31P; the KH-31A designer row keeps 1989/1991 High
- r3_02.tsv: designer_dates Kh-58 / Kh-58A SUN: ruling 17: SIPRI's Kh-58A is the base Kh-58; the Kh-58 designer row keeps 1980/1982
- r3_02.tsv: check AVQ-23 / AVQ-23E USA: ruling 19: AN/AVQ-23E is the same designation
- r3_02.tsv: check Penguin / Penguin Mk 2 Mod 7 ESP: ruling 18: applied by corrections
- r3_02.tsv: check Penguin / Penguin Mk 2 Mod 7 USA: ruling 18: applied by corrections
- r3_03.tsv: designer_dates HMP-250 / bel_hmp-250 BEL: rewritten in applied_lines.tsv (ruling 29): a plain statement for its note on operators lines
- r3_03.tsv: designer_dates LAU-3 / LAU-3/A USA: rewritten in applied_lines.tsv (ruling 29): "round 1" becomes "earlier research notes"
- r3_04.tsv: designer_dates RB 04 / RB 04C SWE: ruling 20: the Swedish ready-loaded missile packages stay undated (research/round3/undated_skipped.tsv)
- r3_04.tsv: designer_dates RB 04 / RB 04D SWE: ruling 20: the Swedish ready-loaded missile packages stay undated (research/round3/undated_skipped.tsv)
- r3_04.tsv: designer_dates RB 24 / RB 24 SWE: ruling 20: the Swedish ready-loaded missile packages stay undated (research/round3/undated_skipped.tsv)
- r3_04.tsv: designer_dates SPS-141 / SPS-141 SUN: rewritten in applied_lines.tsv (ruling 21): Low, and the basis starts with the upper bound
- r3_05.tsv: designer_dates 1000 lb MC Mk 13 / 1000 lb MC Mk 13 GBR: rewritten in applied_lines.tsv (ruling 29): a plain statement for its note on operators lines
- r3_05.tsv: designer_dates BR-250 / BR-250 ESP: rewritten in applied_lines.tsv (ruling 29): a plain statement for its note on operators lines
- r3_05.tsv: designer_dates BRP-250 / BRP-250 ESP: rewritten in applied_lines.tsv: US spelling (modeling)
- r3_05.tsv: designer_dates KB 44 / KB 44 DEU: rewritten in applied_lines.tsv (rulings 22 and 25): without its note on the old row country
- r3_05.tsv: designer_dates LS-6 / LS-6 500kg (ER) CHN: ruling 23: its 2010/2012 is the plain LS-6/500's SIPRI record (Pakistan); only first test 2005 is written, by corrections
- r3_05.tsv: designer_dates LS-6 / LS-6/250 CHN: rewritten in applied_lines.tsv: US spelling (defense)
- r3_06.tsv: designer_dates LS-6 / LS-6/500 CHN: rewritten in applied_lines.tsv (ruling 29): a plain statement for its note on operators lines
- r3_06.tsv: designer_dates OFAB-100 / OFAB-100-120 SUN: rewritten in applied_lines.tsv (ruling 26): the basis says 1989 is only the end of the Afghan war

## Step 3: corrections (research/round3/corrections.tsv)

- applied: line 2: split_own 01 / AIM-9 / AIM-9P-3 / USA: USA moves from the designer row to a new own row under AIM-9P-3 (1983/1985); the designer row keeps 1983/1985 with no code
- applied: line 3: split_own 01 / Meteor / Meteor / GBR: GBR moves from the designer row to a new own row under Meteor (2016/2018); the designer row keeps 2016/2018 with no code
- applied: line 4: split_own 03 / GBU-49 / GBU-49 / USA = 'pending': USA moves from the designer row to a new own row under GBU-49 (research pending); the designer row keeps 2007/2009 with no code
- applied: line 5: move_designer 03 / KB 44 / KB 44 / ITA|designer = 'Germany': designer Italy -> Germany: master am_kb44 (column B), the designer row and the Glossary designer of KB 44
- applied: line 6: move_designer 03 / STABO / STABO / ITA|designer = 'Germany': designer Italy -> Germany: master am_stabo (column B), the designer row and the Glossary designer of STABO
- applied: line 7: set 01 / AIM-9 / AIM-9P-3 / USA|designer ioc = '1977': ioc 1983 -> 1977; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
- applied: line 8: set 01 / AIM-9 / AIM-9P-3 / USA|designer foc = '1979': foc 1985 -> 1979; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
- applied: line 9: set 01 / AIM-9 / AIM-9P-3 / USA|designer confidence = 'High': confidence 'Medium' -> 'High' (page only)
- applied: line 10: set 01 / AIM-9 / AIM-9P-3 / USA|designer date_basis = 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at fi…': date_basis 'first delivery 1983 (SIPRI register: earliest deliveries named as the…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at fi…'; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
- applied: line 11: set 01 / AIM-9 / AIM-9P-3 / USA|designer sources = 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://…': sources 'https://armstransfers.sipri.org/ArmsTransfer/TransferRegister [ioc] h…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://…'; master usaf_aim-9p-3, swe_rb24j, mr_viggen_rb24j
- applied: line 12: set 01 / AIM-9 / AIM-9P-3 / USA|own date_basis = 'first delivery 1983 (SIPRI register: earliest deliveries named as the…': date_basis 'first delivery 1983 (SIPRI register: earliest deliveries named as the…' -> 'first delivery 1983 (SIPRI register: earliest deliveries named as the…' (page only)
- applied: line 13: set 01 / AIM-9 / AIM-9P-3 / USA|own add_source = 'https://www.airandspaceforces.com/app/uploads/1985/05/May1985_72.pdf': add_source 'https://www.airandspaceforces.com/app/uploads/1985/05/May1985_72.pdf': added (page only)
- applied: line 14: set 01 / AIM-9 / AIM-9P-3 / USA|own add_source = 'https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1981_11.p…': add_source 'https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1981_11.pdf': added (page only)
- applied: line 15: set 01 / Meteor / Meteor / GBR|designer ioc = '2014': ioc 2016 -> 2014; master mbda_meteor, eu_meteor
- applied: line 16: set 01 / Meteor / Meteor / GBR|designer foc = '2020': foc 2018 -> 2020; master mbda_meteor, eu_meteor
- applied: line 17: set 01 / Meteor / Meteor / GBR|designer sources = 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…': sources 'https://www.saab.com/newsroom/press-releases/2016/gripen-leads-the-wo…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…'; master mbda_meteor, eu_meteor
- applied: line 18: set 01 / Meteor / Meteor / GBR|designer date_basis = 'first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries …': date_basis 'service entry 2016; FOC = IOC + 2; Europe (MBDA) store: first service…' -> 'first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries …'; master mbda_meteor, eu_meteor
- applied: line 19: out_of_scope 08 / 2 × M2HB / 2 × M2HB / GBR = 'guns are out of scope (owner, Dec 2026); no date researched': Date basis 'n/a; Royal Navy Wessex (HAS.1/HAS.3/HU.5) door guns documented only a…' -> 'guns are out of scope (owner, Dec 2026); no date researched; Royal Na…'; master rn_wessex_2xm2hb
- applied: line 20: out_of_scope 08 / 4 × M2HB / 4 × M2HB / FRA = 'guns are out of scope (owner, Dec 2026); no date researched': Date basis 'fictional / what-if store; n/a; No French service record of a four-gu…' -> 'fictional / what-if store; guns are out of scope (owner, Dec 2026); n…'; master fr_alouette_4xm2hb, fr_alouette_iii_4xm2hb
- applied: line 21: delete_row 01 / AIM-26 / AIM-26B / CAN: deleted CAN 1961 (SIPRI Arms Transfers Database: AIM-26B Falcon from United St); CAN out of master G of swe_rb27
- applied: line 22: move_row 01 / AIM-9 / AIM-9E / FRA = 'AIM-9B': row moved to 'AIM-9B'; FRA out of master G of usaf_aim-9e, into master G of usn_aim-9b; Store(s) 'usaf_aim-9e' -> 'usn_aim-9b'
- applied: line 23: set 01 / AIM-9 / AIM-9B / FRA foc = '1968': foc None -> 1968 (page only)
- applied: line 24: set 01 / AIM-9 / AIM-9B / FRA confidence = 'Low': confidence 'High' -> 'Low' (page only)
- applied: line 25: set 01 / AIM-9 / AIM-9B / FRA date_basis = "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-9E: Aerona…": date_basis 'SIPRI first delivery year' -> "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-9E: Aerona…" (page only)
- applied: line 26: set 01 / AIM-9 / AIM-9B / FRA sources = 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; https://en.wi…': sources 'SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States' -> 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; https://en.wi…' (page only)
- applied: line 27: set 01 / AIM-9 / AIM-9J / IRN ioc = '1973': ioc 1971 -> 1973 (page only)
- applied: line 28: set 01 / AIM-9 / AIM-9J / IRN foc = '1975': foc None -> 1975 (page only)
- applied: line 29: set 01 / AIM-9 / AIM-9J / IRN confidence = 'Low': confidence 'High' -> 'Low' (page only)
- applied: line 30: set 01 / AIM-9 / AIM-9J / IRN date_basis = 'SIPRI shows the 1970 order (700, delivered 1971-77, F-4E) and 1972 or…': date_basis 'SIPRI first delivery year' -> 'SIPRI shows the 1970 order (700, delivered 1971-77, F-4E) and 1972 or…' (page only)
- applied: line 31: set 01 / AIM-9 / AIM-9J / IRN add_source = 'https://jangaavaran.ir/7872-2': add_source 'https://jangaavaran.ir/7872-2': added (page only)
- applied: line 32: set 01 / AIM-9 / AIM-9J / IRN add_source = 'http://www.iiaf.net/f4': add_source 'http://www.iiaf.net/f4': added (page only)
- applied: line 33: set 01 / AIM-9 / AIM-9J / IRN add_source = 'https://www.xairforces.net/airforces.asp?id=50': add_source 'https://www.xairforces.net/airforces.asp?id=50': added (page only)
- applied: line 34: set 01 / Aspide / Aspide Mk. 1A / CHN confidence = 'Low': confidence 'Medium' -> 'Low' (page only)
- applied: line 35: set 01 / Aspide / Aspide Mk. 1A / CHN date_basis = 'China got air-launched semi-active Aspide Mk 1 (the 1A version; Chine…': date_basis 'first delivery 1987; FOC = IOC + 2; imported from Italy (90 ordered 1…' -> 'China got air-launched semi-active Aspide Mk 1 (the 1A version; Chine…' (page only)
- applied: line 36: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'https://en.wikipedia.org/wiki/Selenia_Aspide': add_source 'https://en.wikipedia.org/wiki/Selenia_Aspide': added (page only)
- applied: line 37: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'https://www.aereimilitari.org/Armamenti/Aspide.htm': add_source 'https://www.aereimilitari.org/Armamenti/Aspide.htm': added (page only)
- applied: line 38: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'https://seesaawiki.jp/w/namacha2/d/PL-11%B6%F5%C2%D0%B6%F5%A5%DF%A5%B…': add_source 'https://seesaawiki.jp/w/namacha2/d/PL-11%B6%F5%C2%D0%B6%F5%A5%DF%A5%B5%A5%A4%A5%EB': added (page only)
- applied: line 39: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'http://www.mdc.idv.tw/mdc/navy/euronavy/aspite.htm': add_source 'http://www.mdc.idv.tw/mdc/navy/euronavy/aspite.htm': added (page only)
- applied: line 40: move_row 02 / AGM-65 / AGM-65F / ESP = 'AGM-65G': row moved to 'AGM-65G'; ESP out of master G of usn_agm-65f, into master G of usaf_agm-65g
- applied: line 41: set 02 / AGM-65 / AGM-65G / ESP confidence = 'Low': confidence 'Medium' -> 'Low' (page only)
- applied: line 42: set 02 / AGM-65 / AGM-65G / ESP date_basis = 'SIPRI lists AGM-65F and AGM-65G together; Spanish Hornet sources name…': date_basis 'first delivery 1990; FOC = IOC + 2; SIPRI register: 250 AGM-65 (F and…' -> 'SIPRI lists AGM-65F and AGM-65G together; Spanish Hornet sources name…' (page only)
- applied: line 43: move_row 02 / Kh-31 / Kh-31A1 / CHN = 'Kh-31 (variant not stated)': row moved to new heading 'Kh-31 (variant not stated)'
- applied: line 44: move_row 02 / Kh-31 / Kh-31A1 / IDN = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 45: move_row 02 / Kh-31 / Kh-31A1 / IND = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 46: move_row 02 / Kh-31 / Kh-31A1 / MYS = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 47: move_row 02 / Kh-31 / Kh-31A1 / SYR = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 48: move_row 02 / Kh-31 / Kh-31A1 / UGA = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 49: move_row 02 / Kh-31 / Kh-31A1 / VEN = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 50: move_row 02 / Kh-31 / Kh-31A1 / VNM = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 51: move_row 02 / Kh-31 / Kh-31A1 / YEM = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'; heading 'Kh-31A1' removed (no rows left)
- applied: line 52: move_row 02 / Kh-58 / Kh-58A / CSK = 'Kh-58': row moved to 'Kh-58'; heading 'Kh-58A' removed (no rows left)
- applied: line 53: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR|designer first_test = '1990': first_test None -> 1990; master spa_agm-119b
- applied: line 54: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR|designer date_basis = 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…': date_basis 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…'; master spa_agm-119b
- applied: line 55: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR|designer add_source = 'https://www.ffi.no/en/news/the-norwegian-penguin-can-fly': add_source 'https://www.ffi.no/en/news/the-norwegian-penguin-can-fly': added; master spa_agm-119b
- applied: line 56: set 03 / LS-6 / LS-6 500kg (ER) / CHN|designer first_test = '2005': first_test 2006 -> 2005; master plaaf_ls-6_500_zc
- applied: line 57: set 03 / LS-6 / LS-6 500kg (ER) / CHN|designer date_basis = 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoya…': date_basis 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoya…' -> 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoya…'; master plaaf_ls-6_500_zc
- applied: line 58: set 03 / LS-6 / LS-6 500kg (ER) / CHN|designer add_source = 'https://mil.sina.cn/sd/2017-05-08/detail-ifyeychk7134730.d.html?vt=4 …': add_source 'https://mil.sina.cn/sd/2017-05-08/detail-ifyeychk7134730.d.html?vt=4 [first_test]': added; master plaaf_ls-6_500_zc
- applied: line 59: set 01 / AIM-9 / AIM-9B / FRA add_source = 'SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States (…': add_source 'SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States (SIPRI labels it AIM-9E)': added (page only)
- applied: line 60: set 02 / AGM-65 / AGM-65G / ESP add_source = 'https://en.aviation-report.com/spanish-f-18-hornets-of-ala-15-in-zara…': add_source 'https://en.aviation-report.com/spanish-f-18-hornets-of-ala-15-in-zaragoza': added (page only)
- applied: line 61: merge 03 / KB 44 / KB 44 / DEU = 'keep=1984': kept IOC 1984; it takes the deleted rows' sources; deleted DEU, no IOC (https://kudos.dfo.no/dokument/2195684e-cb42-4681-8290-1d090e); master am_kb44 takes the sources too
- applied: line 62: merge_pairs 01 /  /  / : 0 merged into their designer rows
- applied: line 63: merge_pairs 02 /  /  / : 0 merged into their designer rows. Left (2): AGM-114 / AGM-114K USA: different stores ('usa_agm-114k'; the designer row 'usa_agm-114k_hh'); AGM-114 / AGM-114K USA: different stores ('uav_agm-114k'; the designer row 'usa_agm-114k_hh')
- applied: line 64: merge_pairs 03 /  /  / : 12 merged into their designer rows: 1000 lb MC Mk 13 / 1000 lb MC Mk 13 GBR; BR-250 / BR-250 ESP; BR-500 / BR-500 ESP; BRPS-250 / BRPS-250 ESP; M117 / M117 USA; M118 / M118 USA; SAMP Type 21 / SAMP Type 21 FRA; SAMP Type 25 / SAMP Type 25 FRA; Type 100 / Type 100-2 CHN; Type 250 / Type 250-3 CHN; Type 500 / Type 500-3 CHN; Type 500 / Type 500-2 CHN. Left (1): GBU-12 / GBU-12D USA: different stores ('uav_gbu-12d'; the designer row 'usn_gbu-12d')
- applied: line 65: merge_pairs 08 /  /  / : 14 merged into their designer rows: ALQ-164 / usmc_alq-164 USA; ALQ-167 / AN/ALQ-167 USA; HF-14 / HF-14 CHN; HF-20 / plaaf_hf-20 CHN; HF-20 / HF-20 (HS-90) CHN; KKR recon pod / KKR recon pod SUN; LAU-3 / LAU-3/A USA; M260 / M260 USA; Matra Type 155 / Matra Type 155 FRA; RKL-700 / RKL-700A EW Pod CHN; SPS-141 / SPS-141 SUN; TER (United States) / usn_ter_mk83_3 USA; TER (United States) / usn_ter_gbu12 USA; TER (United States) / TER USA

## Master Operators (G) codes that follow moved or deleted rows

- CAN out of the G of swe_rb27 (corrections.tsv line 21)
- FRA out of the G of usaf_aim-9e (corrections.tsv line 22)
- FRA into the G of usn_aim-9b (corrections.tsv line 22)
- ESP out of the G of usn_agm-65f (corrections.tsv line 40)
- ESP into the G of usaf_agm-65g (corrections.tsv line 40)

## Live sheet changes (all steps)

Live rows are the rows as they are now (after round 2); new rows are after this round's edits.

- Air-to-air missiles / AIM-26: removed live row 3: AIM-26B / USA / IOC 1962
- Air-to-air missiles / AIM-26: removed live row 4: AIM-26B / CAN / IOC 1961
- Air-to-air missiles / AIM-26: added, new row 3: AIM-26B / USA / IOC 1962 (https://www.ausairpower.net/Falcon-Evolution.html ; https:/…)
- Air-to-air missiles / AIM-7 row 3 (AIM-7C / USA / IOC 1958): Local designation blank -> 'AAM-N-6'
- Air-to-air missiles / AIM-9: added, new row 13: AIM-9B / FRA / IOC 1966 (http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; htt…)
- Air-to-air missiles / AIM-9 row 42 (AIM-9E / USA / IOC 1967): Confidence 'Low' -> 'Medium'; Date basis 'service entry (reference works, no deli…' -> 'designer used: yes; USAF introduced the AIM-9E in 1967 (MAP…'; Sources / notes 'https://mapsairmuseum.org/wp-content/up…' -> 'https://mapsairmuseum.org/wp-content/uploads/2024/02/AIM-9-…'
- Air-to-air missiles / AIM-9: removed live row 46: AIM-9E / FRA / IOC 1966
- Air-to-air missiles / AIM-9 row 57 (AIM-9J / USA / IOC 1972): Date basis 'first combat use 1972; FOC = IOC + 2; U…' -> 'designer used: yes; first AIM-9J missiles delivered to the …'; Sources / notes 'https://en.wikipedia.org/wiki/AIM-9_Sid…' -> 'https://media.defense.gov/2025/Feb/18/2003648128/-1/-1/0/FL…'
- Air-to-air missiles / AIM-9 row 65 (AIM-9J / IRN / IOC 1973): IOC 1971 -> 1973; FOC blank -> 1975; Confidence 'High' -> 'Low'; Date basis 'SIPRI first delivery year' -> 'SIPRI shows the 1970 order (700, delivered 1971-77, F-4E) a…'; Sources / notes 'SIPRI Arms Transfers Database: AIM-9J S…' -> 'SIPRI Arms Transfers Database: AIM-9J Sidewinder from Unite…'
- Air-to-air missiles / AIM-9: removed live row 148: AIM-9P-3 / USA / IOC 1983
- Air-to-air missiles / AIM-9: added, new row 148: AIM-9P-3 / (United States) / IOC 1977 (https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] …)
- Air-to-air missiles / AIM-9: added, new row 151: AIM-9P-3 / USA / IOC 1983 (https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…)
- Air-to-air missiles / Aspide row 3 (Aspide Mk. 1A / ITA / IOC 1988): Confidence 'Low' -> 'Medium'; Date basis 'service entry (air-launched; missile fa…' -> 'designer used: yes; Italian Air Force own use: Aspide 1A en…'; Sources / notes 'https://www.aircraftinformation.info/JB…' -> 'https://www.aircraftinformation.info/JB_AIF/usaf_fighters/f…'
- Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1987): Confidence 'Medium' -> 'Low'; Date basis 'first delivery 1987; FOC = IOC + 2; imp…' -> 'China got air-launched semi-active Aspide Mk 1 (the 1A vers…'; Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'hidden sheet, from Air-to-air missiles row 104; https://en.…'
- Air-to-air missiles / Meteor: removed live row 3: Meteor / GBR / IOC 2016
- Air-to-air missiles / Meteor: added, new row 3: Meteor / (United Kingdom) / IOC 2014 (https://fly-news.es/defensa-industria/espana-ensena-meteor …)
- Air-to-air missiles / Meteor: added, new row 6: Meteor / GBR / IOC 2018 (https://www.raf.mod.uk/news/articles/royal-air-force-typhoo…)
- Air-to-surface missiles / AGM-45 row 3 (AGM-45A / USA / IOC 1964): Local designation blank -> 'ASM-N-10'
- Air-to-surface missiles / AGM-65: removed live row 15: AGM-65F / USA / IOC 1991
- Air-to-surface missiles / AGM-65: removed live row 16: AGM-65F / ESP / IOC 1990
- Air-to-surface missiles / AGM-65: added, new row 15: AGM-65F / USA / IOC 1991 (https://www.globalsecurity.org/military/library/policy/navy…)
- Air-to-surface missiles / AGM-65: added, new row 18: AGM-65G / ESP / IOC 1990 (hidden sheet, from Air-to-surface missiles row 109; https:/…)
- Air-to-surface missiles / Kh-31: removed live row 4: heading **Kh-31A1**
- Air-to-surface missiles / Kh-31: removed live row 5: Kh-31A1 / SUN / IOC -
- Air-to-surface missiles / Kh-31: removed live row 6: Kh-31A1 / CHN / IOC 2001
- Air-to-surface missiles / Kh-31: removed live row 7: Kh-31A1 / IDN / IOC 2011
- Air-to-surface missiles / Kh-31: removed live row 8: Kh-31A1 / IND / IOC 2000
- Air-to-surface missiles / Kh-31: removed live row 9: Kh-31A1 / MYS / IOC 2007
- Air-to-surface missiles / Kh-31: removed live row 10: Kh-31A1 / SYR / IOC 2009
- Air-to-surface missiles / Kh-31: removed live row 11: Kh-31A1 / UGA / IOC 2011
- Air-to-surface missiles / Kh-31: removed live row 12: Kh-31A1 / VEN / IOC 2008
- Air-to-surface missiles / Kh-31: removed live row 13: Kh-31A1 / VNM / IOC 2004
- Air-to-surface missiles / Kh-31: removed live row 14: Kh-31A1 / YEM / IOC 2003
- Air-to-surface missiles / Kh-31 row 16 (Kh-31M / RUS / IOC 2007): Local designation blank -> 'Kh-31AD'
- Air-to-surface missiles / Kh-31: added, new row 9: heading **Kh-31 (variant not stated)**
- Air-to-surface missiles / Kh-31: added, new row 10: Kh-31 (variant not stated) / CHN / IOC 2001 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 11: Kh-31 (variant not stated) / IDN / IOC 2011 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 12: Kh-31 (variant not stated) / IND / IOC 2000 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 13: Kh-31 (variant not stated) / MYS / IOC 2007 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 14: Kh-31 (variant not stated) / SYR / IOC 2009 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 15: Kh-31 (variant not stated) / UGA / IOC 2011 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 16: Kh-31 (variant not stated) / VEN / IOC 2008 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 17: Kh-31 (variant not stated) / VNM / IOC 2004 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-31: added, new row 18: Kh-31 (variant not stated) / YEM / IOC 2003 (SIPRI Arms Transfers Database: Kh-31A1 from Russia)
- Air-to-surface missiles / Kh-58: removed live row 6: heading **Kh-58A**
- Air-to-surface missiles / Kh-58: removed live row 7: Kh-58A / SUN / IOC -
- Air-to-surface missiles / Kh-58: removed live row 8: Kh-58A / CSK / IOC 1987
- Air-to-surface missiles / Kh-58: added, new row 6: Kh-58 / CSK / IOC 1987 (SIPRI Arms Transfers Database: Kh-58A from Soviet Union)
- Air-to-surface missiles / Marte row 5 (Marte-1 / ITA / IOC 1977): Local designation blank -> 'Marte Mk 1'
- Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): First test blank -> 1990; Date basis 'first delivery 1991 (SIPRI: 64 ordered …' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991…'; Sources / notes 'SIPRI Arms Transfers Database (USA from…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 M…'
- Bombs / 1000 lb MC Mk 13: removed live row 3: 1000 lb MC Mk 13 / (United Kingdom) / IOC -
- Bombs / 1000 lb MC Mk 13: added, new row 3: 1000 lb MC Mk 13 / GBR / IOC 1970 (https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…)
- Bombs / 1000 lb MC Mk 13: removed live row 5: 1000 lb MC Mk 13 / GBR / IOC -
- Bombs / BBM2 row 3 (BBM2 / (China) / IOC 2016): IOC blank -> 2016; FOC blank -> 2018; Date basis 'n/a; confidence low' -> 'announcement 2016 (third tier, nothing else found): CS/BBM2…'; Sources / notes blank -> 'https://news.sohu.com/20161102/n472070972.shtml ; https://w…'
- Bombs / BR-125 row 3 (BR-125 / (Spain) / IOC 1978): IOC blank -> 1978; FOC blank -> 1980; Date basis 'n/a; confidence low' -> 'in service by 1978 (upper bound): Argentine Air Force acqui…'; Sources / notes 'https://argentinaatwar.blogspot.com/202…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…'
- Bombs / BR-250: removed live row 3: BR-250 / (Spain) / IOC -
- Bombs / BR-250: added, new row 3: BR-250 / ESP / IOC 1978 (https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…)
- Bombs / BR-250: removed live row 5: BR-250 / ESP / IOC -
- Bombs / BR-500: removed live row 3: BR-500 / (Spain) / IOC -
- Bombs / BR-500: added, new row 3: BR-500 / ESP / IOC 1982 (https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego.html ; ht…)
- Bombs / BR-500: removed live row 5: BR-500 / ESP / IOC -
- Bombs / BRP-250: removed live row 3: BRP-250 / (Spain) / IOC -
- Bombs / BRP-250: added, new row 3: BRP-250 / ESP / IOC 1978 (https://argentinaatwar.blogspot.com/2024/10/malvinas-why-di…)
- Bombs / BRPS-250: removed live row 3: BRPS-250 / (Spain) / IOC -
- Bombs / BRPS-250: removed live row 4: BRPS-250 / ESP / IOC -
- Bombs / BRPS-250: added, new row 3: BRPS-250 / ESP / IOC 2000 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-2000-177006 …)
- Bombs / GB-1000 row 3 (GB-1000 / (China) / IOC 2012): IOC blank -> 2012; Date basis 'announcement 2012; FOC = announcement +…' -> 'announcement 2012 (third tier, nothing else found): TG1000 …'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ;…'
- Bombs / GB-250 row 3 (GB-250 / (China) / IOC 2012): IOC blank -> 2012; Date basis 'announcement 2012; FOC = announcement +…' -> 'announcement 2012 (third tier, nothing else found): TG250 (…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ;…'
- Bombs / GB-3 row 3 (GB-3 / (China) / IOC 2012): IOC blank -> 2012; Date basis 'announcement 2012; FOC = announcement +…' -> 'announcement 2012 (third tier, nothing else found): GB3 = G…'; Sources / notes 'https://en.wikipedia.org/wiki/TG_PGB [i…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ;…'
- Bombs / GBU-49: removed live row 3: GBU-49 / USA / IOC 2007
- Bombs / GBU-49: added, new row 3: GBU-49 / (United States) / IOC 2007 (https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…)
- Bombs / GBU-49: added, new row 6: GBU-49 / USA / IOC 2018 (https://www.military.com/dodbuzz/2017/12/01/air-force-taps-…)
- Bombs / KB 44: removed live row 3: KB 44 / (Italy) / IOC -
- Bombs / KB 44: removed live row 4: KB 44 / DEU / IOC -
- Bombs / KB 44: added, new row 3: KB 44 / DEU / IOC 1984 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Bombs / LS-6 row 3 (LS-6 500kg (ER) / (China) / IOC -): First test 2006 -> 2005; Date basis 'announcement 2006; FOC = announcement +…' -> 'announcement 2006; FOC = announcement + 2; Export-oriented …'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.globalsecurity.org/military/world/china/ls-6.ht…'
- Bombs / LS-6 row 7 (LS-6/250 / (China) / IOC 2019): IOC blank -> 2019; FOC 2008 -> 2021; Date basis 'announcement 2006; FOC = announcement +…' -> 'in service by 2019 (upper bound): Bangladesh Air Force F-7B…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'http://imil.ifeng.com/60586666/news.shtml ; https://tenderi…'
- Bombs / LS-6 row 10 (LS-6/500 / (China) / IOC 2010): IOC blank -> 2010; FOC 2008 -> 2012; Confidence 'Low' -> 'Medium'; Date basis 'announcement 2006; FOC = announcement +…' -> 'first delivery to anyone = Pakistan 2010 (SIPRI first deliv…'; Sources / notes 'https://www.globalsecurity.org/military…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
- Bombs / M117: removed live row 3: M117 / (United States) / IOC -
- Bombs / M117: added, new row 3: M117 / USA / IOC 1955 (https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https:/…)
- Bombs / M117: removed live row 8: M117 / USA / IOC -
- Bombs / M118: removed live row 3: M118 / (United States) / IOC -
- Bombs / M118: removed live row 4: M118 / USA / IOC -
- Bombs / M118: added, new row 3: M118 / USA / IOC 1955 (https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https:/…)
- Bombs / OFAB-100: removed live row 3: OFAB-100-120 / (Soviet Union / Russia) / IOC -
- Bombs / OFAB-100: added, new row 3: OFAB-100-120 / SUN / IOC 1989 (http://lib.ru/MEMUARY/AFGAN/nebo.txt ; https://pk-king.xyz/…)
- Bombs / OFAB-250: removed live row 3: OFAB-250-270 / (Soviet Union / Russia) / IOC -
- Bombs / OFAB-250: added, new row 3: OFAB-250-270 / SUN / IOC 1959 (https://de.wikipedia.org/wiki/OFAB-250 ; http://nasledie-vv…)
- Bombs / RBK-250: removed live row 3: RBK-250 / (Soviet Union / Russia) / IOC -
- Bombs / RBK-250: added, new row 3: RBK-250 / SUN / IOC 1960 (http://mass-destruction-weapon.blogspot.com/2021/05/250-275…)
- Bombs / SAMP Type 21: removed live row 3: SAMP Type 21 / (France) / IOC -
- Bombs / SAMP Type 21: removed live row 4: SAMP Type 21 / FRA / IOC -
- Bombs / SAMP Type 21: added, new row 3: SAMP Type 21 / FRA / IOC 1970 (https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; …)
- Bombs / SAMP Type 25: removed live row 3: SAMP Type 25 / (France) / IOC -
- Bombs / SAMP Type 25: removed live row 4: SAMP Type 25 / FRA / IOC -
- Bombs / SAMP Type 25: added, new row 3: SAMP Type 25 / FRA / IOC 1970 (https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; …)
- Bombs / STABO: removed live row 3: STABO / (Italy) / IOC -
- Bombs / STABO: added, new row 3: STABO / DEU / IOC 1987 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Bombs / STABO: added, new row 4: STABO / ITA / IOC 1989 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Bombs / Type 100: removed live row 3: Type 100-2 / (China) / IOC -
- Bombs / Type 100: removed live row 4: Type 100-2 / CHN / IOC -
- Bombs / Type 100: added, new row 3: Type 100-2 / CHN / IOC 1979 (http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; …)
- Bombs / Type 250: removed live row 3: Type 250-3 / (China) / IOC -
- Bombs / Type 250: removed live row 4: Type 250-3 / CHN / IOC -
- Bombs / Type 250: added, new row 3: Type 250-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
- Bombs / Type 500: removed live row 3: Type 500-2 / (China) / IOC -
- Bombs / Type 500: removed live row 4: Type 500-2 / CHN / IOC -
- Bombs / Type 500: added, new row 3: Type 500-2 / CHN / IOC 1979 (http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; …)
- Bombs / Type 500: removed live row 6: Type 500-3 / (China) / IOC -
- Bombs / Type 500: added, new row 5: Type 500-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
- Bombs / Type 500: removed live row 8: Type 500-3 / CHN / IOC -
- Pods and racks / 2 × M2HB row 3 (2 × M2HB / (United Kingdom) / IOC -): Date basis 'n/a; Royal Navy Wessex (HAS.1/HAS.3/HU.…' -> 'guns are out of scope (owner, Dec 2026); no date researched…'
- Pods and racks / 4 × M2HB row 3 (4 × M2HB / (France) / IOC -): Date basis 'fictional / what-if store; n/a; No Fren…' -> 'fictional / what-if store; guns are out of scope (owner, De…'
- Pods and racks / Aero 6A rocket pod: removed live row 3: Aero 6A rocket pod (7) / (United States) / IOC -
- Pods and racks / Aero 6A rocket pod: added, new row 3: Aero 6A rocket pod (7) / USA / IOC 1954 (https://archive.org/stream/authorized2.75inrocketsforaircra…)
- Pods and racks / ALQ-164: removed live row 3: usmc_alq-164 / (United States) / IOC -
- Pods and racks / ALQ-164: added, new row 3: usmc_alq-164 / USA / IOC 1991 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Pods and racks / ALQ-164: removed live row 5: usmc_alq-164 / USA / IOC -
- Pods and racks / ALQ-167: removed live row 3: AN/ALQ-167 / (United States) / IOC -
- Pods and racks / ALQ-167: added, new row 3: AN/ALQ-167 / USA / IOC 1980 (https://www.globalsecurity.org/military/library/budget/fy20…)
- Pods and racks / ALQ-167: removed live row 5: AN/ALQ-167 / USA / IOC -
- Pods and racks / HF-14: removed live row 3: HF-14 / (China) / IOC -
- Pods and racks / HF-14: removed live row 4: HF-14 / CHN / IOC -
- Pods and racks / HF-14: added, new row 3: HF-14 / CHN / IOC 2019 (https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.…)
- Pods and racks / HF-20: removed live row 3: HF-20 (HS-90) / (China) / IOC -
- Pods and racks / HF-20: removed live row 4: HF-20 (HS-90) / CHN / IOC -
- Pods and racks / HF-20: added, new row 3: HF-20 (HS-90) / CHN / IOC 2019 (https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.…)
- Pods and racks / HF-20: removed live row 6: plaaf_hf-20 / (China) / IOC -
- Pods and racks / HF-20: removed live row 7: plaaf_hf-20 / CHN / IOC -
- Pods and racks / HF-20: added, new row 5: plaaf_hf-20 / CHN / IOC 2019 (https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.…)
- Pods and racks / HMP-250 row 3 (bel_hmp-250 / (Belgium) / IOC 1985): IOC blank -> 1985; FOC blank -> 1987; Date basis 'n/a; Belgian operator use not documente…' -> 'approximate: weaponsystems.net gives development late 1970s…'; Sources / notes 'https://weaponsystems.net/system/1050-F…' -> 'https://weaponsystems.net/system/1050-FN+HMP'
- Pods and racks / KKR recon pod: removed live row 3: KKR recon pod / (Soviet Union / Russia) / IOC -
- Pods and racks / KKR recon pod: added, new row 3: KKR recon pod / SUN / IOC 1977 (https://warfor.me/konteyner-kompleksnoy-razvedki ; https://…)
- Pods and racks / KKR recon pod: removed live row 10: KKR recon pod / SUN / IOC 1977
- Pods and racks / LAU-3: removed live row 3: LAU-3/A / (United States) / IOC -
- Pods and racks / LAU-3: added, new row 3: LAU-3/A / USA / IOC 1966 (NAVAIR 11-85-5 July 1966 (earlier research notes) ; https:/…)
- Pods and racks / LAU-3: removed live row 5: LAU-3/A / USA / IOC -
- Pods and racks / LAU-68 row 3 (LAU-68 / USA / IOC 1969): IOC blank -> 1969; FOC blank -> 1971; Date basis blank -> "in service by 1969 (upper bound): Australia's RAAF Iroquois…"; Sources / notes 'designer dates: research pending' -> 'https://cuttersguide.com/pdf/Vietnam/pdf/Aviation_History_W…'
- Pods and racks / M260: removed live row 3: M260 / (United States) / IOC -
- Pods and racks / M260: removed live row 4: M260 / USA / IOC -
- Pods and racks / M260: added, new row 3: M260 / USA / IOC 1989 (https://www.army.mil/article/42080/more_hydra_70_rockets_on…)
- Pods and racks / M260: removed live row 6: M260 (APKWS II) / (United States) / IOC -
- Pods and racks / M260: added, new row 5: M260 (APKWS II) / USA / IOC 2012 (http://www.navair.navy.mil/product/APKWS ; https://www.nava…)
- Pods and racks / M261: removed live row 3: M261 (APKWS II) / (United States) / IOC -
- Pods and racks / M261: added, new row 3: M261 (APKWS II) / USA / IOC 2012 (http://www.navair.navy.mil/product/APKWS ; https://www.nava…)
- Pods and racks / Matra Type 155: removed live row 3: Matra Type 155 / (France) / IOC -
- Pods and racks / Matra Type 155: added, new row 3: Matra Type 155 / FRA / IOC 1966 (https://www.rafmuseum.org.uk/documents/collections/1990-069…)
- Pods and racks / Matra Type 155: removed live row 5: Matra Type 155 / FRA / IOC -
- Pods and racks / MER (United States) row 3 (MER / USA / IOC 1965): FOC 1970 -> 1967; Date basis 'first combat use 1965; FOC = IOC + 2; U…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units…'; Sources / notes 'https://www.skyhawk.org/article/mcbr-fi…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.u…'
- Pods and racks / plaaf_yings-iii row 3 (plaaf_yings-iii / (China) / IOC 2016): IOC blank -> 2016; Date basis 'announcement 2016; FOC = announcement +…' -> 'announcement 2016 (third-best date, no delivery record): fi…'; Sources / notes 'https://mil.sina.cn/sd/2017-12-29/detai…' -> 'https://mil.sina.cn/sd/2017-12-29/detail-ifypyuve2689042.d.…'
- Pods and racks / RKL-600: removed live row 3: RKL-600 ESM Pod / (China) / IOC -
- Pods and racks / RKL-600: added, new row 3: RKL-600 ESM Pod / CHN / IOC 2018 (https://thediplomat.com/2018/10/chinas-navy-deploys-new-h-6…)
- Pods and racks / RKL-700: removed live row 3: RKL-700A EW Pod / (China) / IOC -
- Pods and racks / RKL-700: removed live row 4: RKL-700A EW Pod / CHN / IOC -
- Pods and racks / RKL-700: added, new row 3: RKL-700A EW Pod / CHN / IOC 2013 (https://news.qq.com/rain/a/20250717A08ZUE00 ; http://mil.ne…)
- Pods and racks / SPS-141: removed live row 3: SPS-141 / (Soviet Union / Russia) / IOC -
- Pods and racks / SPS-141: added, new row 3: SPS-141 / SUN / IOC 1969 (https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tac…)
- Pods and racks / SPS-141: removed live row 7: SPS-141 / SUN / IOC -
- Pods and racks / TER (United States): removed live row 3: TER / (United States) / IOC -
- Pods and racks / TER (United States): added, new row 3: TER / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
- Pods and racks / TER (United States): removed live row 5: TER / USA / IOC -
- Pods and racks / TER (United States): removed live row 7: usn_ter_gbu12 / (United States) / IOC -
- Pods and racks / TER (United States): removed live row 8: usn_ter_gbu12 / USA / IOC -
- Pods and racks / TER (United States): added, new row 6: usn_ter_gbu12 / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
- Pods and racks / TER (United States): removed live row 10: usn_ter_mk83_3 / (United States) / IOC -
- Pods and racks / TER (United States): removed live row 11: usn_ter_mk83_3 / USA / IOC -
- Pods and racks / TER (United States): added, new row 8: usn_ter_mk83_3 / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
- master Air-to-air missiles row 36 (usn_aim-9b): operators 'ARG, AUS, BEL, BRA, CAN, CHE, DEU, DNK, ETH, GBR,…' -> 'ARG, AUS, BEL, BRA, CAN, CHE, DEU, DNK, ETH, FRA, GBR, GRC, IRN, ITA, JPN, KOR,…'
- master Air-to-air missiles row 38 (usaf_aim-9e): operators 'CHL, EGY, FIN, FRA, IRN, JPN, PRT, THA, USA, YEM' -> 'CHL, EGY, FIN, IRN, JPN, PRT, THA, USA, YEM'; date_sources 'https://mapsairmuseum.org/wp-content/uploads/2024…' -> 'https://mapsairmuseum.org/wp-content/uploads/2024/02/AIM-9-Sidewinder.pdf ; htt…'; date_basis 'service entry (reference works, no delivery recor…' -> 'designer used: yes; USAF introduced the AIM-9E in 1967 (MAPS Air Museum; NASM d…'
- master Air-to-air missiles row 41 (usaf_aim-9j): date_sources 'https://en.wikipedia.org/wiki/AIM-9_Sidewinder [i…' -> 'https://media.defense.gov/2025/Feb/18/2003648128/-1/-1/0/FLASHBACK%20Missile%20…'; date_basis 'first combat use 1972; FOC = IOC + 2; USAF; conve…' -> 'designer used: yes; first AIM-9J missiles delivered to the USAF in Southeast As…'
- master Air-to-air missiles row 45 (usaf_aim-9p-3): ioc 1983 -> 1977; foc 1985 -> 1979; date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://sv.wikiped…'; date_basis 'first delivery 1983 (SIPRI register: earliest del…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at first; US fo…'
- master Air-to-air missiles row 52 (swe_rb24j, mr_viggen_rb24j): ioc 1983 -> 1977; foc 1985 -> 1979; date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] ; https://sv.wikiped…'; date_basis 'first delivery 1983 (SIPRI register: earliest del…' -> 'first delivery to anyone: Sweden (Rb 24J) 1977, an export model at first; US fo…'
- master Air-to-air missiles row 57 (am_aspide_1_air): date_sources 'https://www.aircraftinformation.info/JB_AIF/usaf_…' -> 'https://www.aircraftinformation.info/JB_AIF/usaf_fighters/f104_33.html ; https:…'; date_basis 'service entry (air-launched; missile family enter…' -> 'designer used: yes; Italian Air Force own use: Aspide 1A entered service with t…'
- master Air-to-air missiles row 76 (swe_rb27): operators 'CAN, CHE, GRC, SWE, TUR, USA' -> 'CHE, GRC, SWE, TUR, USA'; date_sources 'http://ausairpower.net/Falcon-Evolution.html' -> 'https://www.ausairpower.net/Falcon-Evolution.html ; https://www.designation-sys…'; date_basis 'GAR-11A entered USAF F-102 service about Sep-Oct …' -> 'designer used: yes; GAR-11A (AIM-26B) entered USAF F-102 service about Sep 1962…'; notes: …'ausairpower.net.' -> …'ausairpower.net; designation-systems.net; twz.com; SIPRI Arms Transfers register.'
- master Air-to-air missiles row 88 (mbda_meteor, eu_meteor): ioc 2016 -> 2014; foc 2018 -> 2020; date_sources 'https://www.saab.com/newsroom/press-releases/2016…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://as.com/act…'; date_basis 'service entry 2016; FOC = IOC + 2; Europe (MBDA) …' -> 'first delivery to anyone: Spain (Ejército del Aire) 2014; deliveries 2014–2020'
- master Air-to-surface missiles row 30 (spa_agm-119b): first_test blank -> 1990; date_sources 'SIPRI Arms Transfers Database (USA from Norway, P…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B) ; ht…'; date_basis 'first delivery 1991 (SIPRI: 64 ordered 1989, deli…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US Navy IOC …'; notes: …'designation-systems.net.' -> …'designation-systems.net; ffi.no.'
- master Air-to-surface missiles row 40 (usn_agm-65f): operators 'ESP, USA' -> 'USA'; date_sources 'https://www.globalsecurity.org/military/library/p…' -> 'https://www.globalsecurity.org/military/library/policy/navy/ntsp/AGM-65F.htm ; …'; date_basis 'service entry 1991; FOC = IOC + 2; US Navy; first…' -> 'designer used: yes; US Navy/USMC IIR Maverick (AGM-65F) IOC Jan 1991, fleet int…'
- master Air-to-surface missiles row 41 (usaf_agm-65g): operators 'USA' -> 'ESP, USA'
- master Bombs row 3 (plaaf_ls-6_500_zc): first_test 2006 -> 2005; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://www.globalsecurity.org/military/world/china/ls-6.htm [ioc] https://thed…'; date_basis 'announcement 2006; FOC = announcement + 2; Export…' -> 'announcement 2006; FOC = announcement + 2; Export-oriented CASC/Luoyang kit; PL…'
- master Bombs row 4 (plaaf_ls-6_250): ioc blank -> 2019; foc 2008 -> 2021; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'http://imil.ifeng.com/60586666/news.shtml ; https://tenderimpulse.com/governmen…'; date_basis 'announcement 2006; FOC = announcement + 2; Export…' -> 'in service by 2019 (upper bound): Bangladesh Air Force F-7BGI photographed with…'
- master Bombs row 5 (plaaf_ls-6_500): ioc blank -> 2010; foc 2008 -> 2012; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv)'; date_basis 'announcement 2006; FOC = announcement + 2; Export…' -> 'first delivery to anyone = Pakistan 2010 (SIPRI first delivery year; order 2008…'
- master Bombs row 6 (pla_type-2): ioc blank -> 1979; foc blank -> 1981; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; https://baike.baidu.…'; date_basis 'n/a; Sea Power/PLA store; Chinese 2nd-generation …' -> 'in service by 1979 (upper bound): Sina/Guoji Zhanwang 2006 says before the 1980…'
- master Bombs row 7 (pla_type-3-250): ioc blank -> 1993; foc 1992 -> 1995; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'; date_basis "approximate (source: 'In the early 1990s a new se…" -> 'in service by 1993 (upper bound): GlobalMil says the 250-3/500-3/1000-3 low-dra…'
- master Bombs row 8 (plaaf_500-ⅱ): ioc blank -> 1979; foc blank -> 1981; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://mil.news.sina.com.cn/p/2006-04-25/0724366098.html ; http://globalmil.com…'; date_basis 'n/a; PLAAF store; Chinese copy of Soviet FAB-500M…' -> 'in service by 1979 (upper bound): Sina/Guoji Zhanwang 2006 says before the 1980…'
- master Bombs row 9 (plaaf_500-ⅲ): ioc blank -> 1993; foc 1992 -> 1995; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'; date_basis "approximate (source: 'In the early 1990s a new se…" -> 'in service by 1993 (upper bound): GlobalMil says the 250-3/500-3/1000-3 low-dra…'
- master Bombs row 10 (pla_type-3-500): ioc blank -> 1993; foc 1992 -> 1995; date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'; date_basis "approximate (source: 'In the early 1990s a new se…" -> 'in service by 1993 (upper bound): GlobalMil says the 250-3/500-3/1000-3 low-dra…'
- master Bombs row 11 (fr_samp_t21): ioc blank -> 1970; foc blank -> 1972; date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; https://www.irsem.fr…'; date_basis 'n/a; French domestic (SAMP for STAé); development…' -> 'in service by 1970 (upper bound): Tugaye (COMAERO/CHEAr 2006) says STAe launche…'
- master Bombs row 12 (fr_samp_t25): ioc blank -> 1970; foc blank -> 1972; date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.3af.fr/global/gene/link.php?doc_id=4095&fg=1 ; https://www.irsem.fr…'; date_basis 'n/a; French domestic (SAMP for STAé); development…' -> 'in service by 1970 (upper bound): Tugaye (COMAERO/CHEAr 2006) says STAe launche…'
- master Bombs row 14 (am_kb44): country 'Italy' -> 'Germany'; ioc blank -> 1984; foc blank -> 1986; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1468 ; ht…'; date_basis 'n/a; German-made. Italy bought 100 MW-1 (agreemen…' -> 'first production deliveries Nov 1984 (serial production Dec 1983, IOC early 198…'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- master Bombs row 15 (am_stabo): country 'Italy' -> 'Germany'; operators blank -> 'DEU, ITA'; ioc blank -> 1987; foc blank -> 1989; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1507 ; ht…'; date_basis 'n/a (Italian delivery year not found); Imported f…' -> 'designer corrected: Germany (MBB/Raketen Technik GmbH, funded by the FRG BWB), …'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- master Bombs row 22 (wp_fab-100): operators 'RUS' -> 'RUS, SUN'; ioc blank -> 1989; foc blank -> 1991; date_sources 'https://retrovtap.ru/wp-content/uploads/2020/06/A…' -> 'http://lib.ru/MEMUARY/AFGAN/nebo.txt ; https://pk-king.xyz/mil/2022/VVS_afh/VVS…'; date_basis 'n/a; Soviet domestic (GSKB-47/Basalt). Distinct f…' -> 'in service by 1989 (upper bound; 1989 is only the end of the Afghan war, not an…'
- master Bombs row 23 (sov_il102_fab250): operators 'RUS, SYR' -> 'RUS, SUN, SYR'; ioc blank -> 1959; foc blank -> 1961; date_sources 'http://tinlib.ru/transport_i_aviacija/yencikloped…' -> 'https://de.wikipedia.org/wiki/OFAB-250 ; http://nasledie-vvia.ru/fileadmin/user…'; date_basis 'n/a; Store sov_il102_fab250 (Il-102 loadout) uses…' -> "in service by 1959 (upper bound): de.wikipedia (citing Jane's Air-Launched Weap…"
- master Bombs row 24 (wp_rbk-250): operators 'BGR, CUB, ETH, HRV, HUN, LBY, MDA, MOZ, PER, SVK,…' -> 'BGR, CUB, ETH, HRV, HUN, LBY, MDA, MOZ, PER, SUN, SVK, SYR, UKR'; first_test 1970 -> blank; ioc blank -> 1960; foc 1982 -> 1962; date_sources 'https://commi.narod.ru/txt/shirad/411.htm [ioc] h…' -> 'http://mass-destruction-weapon.blogspot.com/2021/05/250-275-1.html ; https://de…'; date_basis "approximate (source: 'На вооружении отечественных…" -> 'in service by 1960 (upper bound): Russian blog citing russianarms.ru states RBK…'
- master Bombs row 28 (spa_br-125): ioc blank -> 1978; foc blank -> 1980; date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis 'n/a; confidence low' -> 'in service by 1978 (upper bound): Argentine Air Force acquired Expal 125 kg and…'
- master Bombs row 29 (spa_br-250): ioc blank -> 1978; foc blank -> 1980; date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis 'n/a; confidence low' -> 'in service by 1978 (upper bound): Argentine Air Force acquired Expal 250 kg BR …'
- master Bombs row 30 (spa_br-500): ioc blank -> 1982; foc blank -> 1984; date_sources 'https://argentinaatwar.blogspot.com/2024/10/malvi…' -> 'https://mna.ar/notas/1Mayo-Aniv-Bautismo-de-Fuego.html ; https://argentinaatwar…'; date_basis 'n/a; confidence low' -> 'in service by 1982 (upper bound): Expal BR 500 listed among Argentine Dagger we…'
- master Bombs row 31 (spa_brp-250): operators 'ARG' -> 'ARG, ESP'; ioc blank -> 1978; foc 1972 -> 1980; date_sources 'https://weaponsparade.com/weapon/expal-brp-250-ge…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis "approximate (source: 'Entered service 1970s') 197…" -> 'in service by 1978 (upper bound): Argentina acquired Expal 250 kg bombs with sm…'
- master Bombs row 32 (spa_brps-250): ioc blank -> 2000; foc blank -> 2002; date_sources 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-20…' -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-2000-177006 ; https://aeronavesm…'; date_basis 'n/a; confidence low' -> 'in service by 2000 (upper bound): BOE 25 Jul 2000 (Ejercito del Aire) awards re…'
- master Bombs row 42 (rn_mk13_1000lb): ioc blank -> 1970; foc blank -> 1972; date_sources 'https://stephentaylorhistorian.com/wp-content/upl…' -> 'https://argentinaatwar.blogspot.com/2024/10/malvinas-why-didnt-bombs-explode-28…'; date_basis 'n/a; Post-war British 1000 lb MC; absent from TM …' -> 'in service by 1970 (upper bound): Argentina took 454 kg (1000 lb) bombs, which …'
- master Bombs row 51 (usaf_m117): ioc blank -> 1955; date_sources 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https://www.bocn.co.uk/thre…'; date_basis 'approximate (documented in current use by 30 Aug …' -> 'in service by 1955 (upper bound): Navy OP 1280 (First Revision) of 30 Aug 1955 …'
- master Bombs row 52 (usaf_m118): ioc blank -> 1955; date_sources 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf…' -> 'https://www.bulletpicker.com/pdf/OP-1280-1955.pdf ; https://www.globalsecurity.…'; date_basis 'approximate (documented in current use by 30 Aug …' -> 'in service by 1955 (upper bound): Navy OP 1280 (First Revision) of 30 Aug 1955 …'
- master Bombs row 60 (plaaf_bbm2): ioc blank -> 2016; foc blank -> 2018; date_sources blank -> 'https://news.sohu.com/20161102/n472070972.shtml ; https://www.hk01.com/%E5%8D%B…'; date_basis 'n/a; confidence low' -> 'announcement 2016 (third tier, nothing else found): CS/BBM2 100 kg glide bomb s…'
- master Bombs row 64 (plaaf_gb-1000): ioc blank -> 2012; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ; https://www.globals…'; date_basis 'announcement 2012; FOC = announcement + 2; Norinc…' -> 'announcement 2012 (third tier, nothing else found): TG1000 (later GB1000/GB5) s…'
- master Bombs row 65 (plaaf_gb-250): ioc blank -> 2012; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ; https://www.globals…'; date_basis 'announcement 2012; FOC = announcement + 2; Norinc…' -> 'announcement 2012 (third tier, nothing else found): TG250 (later GB250/GB3) sho…'
- master Bombs row 66 (plaaf_gb-3): ioc blank -> 2012; date_sources 'https://en.wikipedia.org/wiki/TG_PGB [ioc] http:/…' -> 'https://www.chinanews.com.cn/mil/2012/11-14/4327308.shtml ; https://www.globals…'; date_basis 'announcement 2012; FOC = announcement + 2; PLAAF …' -> 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG250, shown …'
- master Pods and racks row 4 (bel_hmp-250): ioc blank -> 1985; foc blank -> 1987; date_sources 'https://weaponsystems.net/system/1050-FN+HMP [pro…' -> 'https://weaponsystems.net/system/1050-FN+HMP'; date_basis 'n/a; Belgian operator use not documented: A109BA …' -> 'approximate: weaponsystems.net gives development late 1970s, production from 19…'
- master Pods and racks row 10 (plaaf_hf-14): ioc blank -> 2019; foc blank -> 2021; date_sources 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka…' -> 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.html ; https://www.1…'; date_basis 'n/a; PLAAF; 130 mm rocket developed for improved …' -> 'in service by 2019 (upper bound): Sina Military 22 Feb 2019 shows JH-7A with 13…'
- master Pods and racks row 11 (plaaf_hf-20_hs-90): ioc blank -> 2019; foc blank -> 2021; date_sources blank -> 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.html'; date_basis 'contents; confidence low' -> 'in service by 2019 (upper bound): Sina Military 22 Feb 2019 names the HF-20 16-…'
- master Pods and racks row 18 (plaaf_h-6j_esm_pod): operators blank -> 'CHN'; ioc blank -> 2018; date_sources 'https://www.globalsecurity.org/military/world/chi…' -> 'https://thediplomat.com/2018/10/chinas-navy-deploys-new-h-6j-anti-ship-cruise-m…'; date_basis "approximate (source: 'four H-6Js were first spott…" -> "in service by 2018 (upper bound): Jane's via The Diplomat 12 Oct 2018 - first f…"
- master Pods and racks row 19 (plaaf_rkl-700a): ioc blank -> 2013; foc 2016 -> 2015; date_sources 'http://chinese-military-aviation.blogspot.com/p/a…' -> 'https://news.qq.com/rain/a/20250717A08ZUE00 ; http://mil.news.sina.com.cn/jssd/…'; date_basis 'announcement 2014; FOC = announcement + 2; KG600 …' -> 'in service by 2013 (upper bound): Chinese press (qq.com 2025) says earliest exp…'
- master Pods and racks row 22 (plaaf_hf-20): ioc blank -> 2019; foc blank -> 2021; date_sources 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka…' -> 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka8060893.d.html'; date_basis 'n/a; Developed for J-11B; also on J-15, J-16; yea…' -> 'in service by 2019 (upper bound): Sina Military 22 Feb 2019 names the HF-20 16-…'
- master Pods and racks row 23 (plaaf_yings-iii): ioc blank -> 2016; date_sources 'https://mil.sina.cn/sd/2017-12-29/detail-ifypyuve…' -> 'https://mil.sina.cn/sd/2017-12-29/detail-ifypyuve2689042.d.html?vt=4 ; https://…'; date_basis 'announcement 2016; FOC = announcement + 2; Domest…' -> 'announcement 2016 (third-best date, no delivery record): first shown at Zhuhai …'
- master Pods and racks row 24 (fr_alouette_4xm2hb, fr_alouette_iii_4xm2hb): date_basis 'fictional / what-if store; n/a; No French service…' -> 'fictional / what-if store; guns are out of scope (owner, Dec 2026); no date res…'
- master Pods and racks row 26 (fr_type155_sneb): ioc blank -> 1966; foc 1957 -> 1968; date_sources 'https://www.3af.fr/global/gene/link.php?doc_id=40…' -> 'https://www.rafmuseum.org.uk/documents/collections/1990-0698-A_Hunter_FGA9_XG15…'; date_basis 'n/a (no sourced service/delivery year for the lau…' -> 'in service by 1966 (upper bound): RAF Museum record of Hunter FGA.9 XG154 says …'
- master Pods and racks row 39 (wp_pod_kkrm_vrecon): ioc blank -> 1977; foc blank -> 1979; date_sources 'https://warfor.me/konteyner-kompleksnoy-razvedki …' -> 'https://warfor.me/konteyner-kompleksnoy-razvedki ; https://www.secretprojects.c…'; date_basis 'n/a; Soviet VVS, Su-17M3R/M4R; appeared after the…' -> 'first delivery about 1977, inferred: KKR pod testing began 1975 (Su-20) and 197…'
- master Pods and racks row 43 (wp_pod_siren_jammer_f, wp_pod_siren_jammer_w): ioc blank -> 1969; foc 1969 -> 1971; date_sources 'https://rusdarpa.ru/?p=1197 [ioc] https://aviaros…' -> 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tactique_part2_eng.html…'; date_basis "approximate (source: 'Они были приняты на вооруже…" -> "in service by 1969 (approximate: end of the 1960s): Siren-F SPS-141/142/143 'pr…"
- master Pods and racks row 74 (rn_wessex_2xm2hb): date_basis 'n/a; Royal Navy Wessex (HAS.1/HAS.3/HU.5) door gu…' -> 'guns are out of scope (owner, Dec 2026); no date researched; Royal Navy Wessex …'
- master Pods and racks row 77 (f4d_aero6a): operators blank -> 'USA'; ioc blank -> 1954; date_sources 'https://www.bulletpicker.com/pdf/OP-1793.pdf [ioc…' -> 'https://archive.org/stream/authorized2.75inrocketsforaircraft/Authorized%202.75…'; date_basis 'approximate (source: OP 1793 of 14 Sep 1954 names…' -> 'in service by 1954 (upper bound): OP 1793 of 14 Sep 1954 lists the Aero 6A-2 la…'
- master Pods and racks row 80 (usn_alq-167): ioc blank -> 1980; foc blank -> 1982; date_sources 'http://man.fas.org/dod-101/sys/ac/equip/an-alq-16…' -> 'https://www.globalsecurity.org/military/library/budget/fy2011/navy/fy11-apn-vol…'; date_basis 'n/a; US Navy; Rodale/Sanders pod from DLQ-3B line…' -> 'first delivery 1980: US Navy FY2011 APN-5 budget item says original variants of…'
- master Pods and racks row 88 (usn_lau-3a, usn_lau-3a_apache, usa_lau-3a_apache): ioc blank -> 1966; foc 1988 -> 1968; date_sources 'https://www.nationalmuseum.af.mil/Visit/Museum-Ex…' -> 'NAVAIR 11-85-5 July 1966 (earlier research notes) ; https://www.nationalmuseum.…'; date_basis 'n/a; US; in service by 1965-66 at the latest (Wil…' -> 'in service by 1966 (upper bound): NAVAIR 11-85-5 (July 1966) and an Army test r…'
- master Pods and racks row 89 (usn_pod_m260): ioc blank -> 1989; foc 1988 -> 1991; date_sources 'https://apps.dtic.mil/sti/pdfs/ADA101461.pdf [fir…' -> 'https://www.army.mil/article/42080/more_hydra_70_rockets_on_way ; https://www.g…'; date_basis 'n/a; Army launcher (OH-58D, AH-1F; USMC AH-1W lat…' -> 'in service by 1989 (upper bound): Army.mil 2010 says the Hydra-70 rocket system…'
- master Pods and racks row 90 (usn_agr-20b_apache): operators blank -> 'USA'; ioc blank -> 2012; foc 2012 -> 2014; date_sources 'https://www.navair.navy.mil/node/18941 [contents]…' -> 'http://www.navair.navy.mil/product/APKWS ; https://www.navair.navy.mil/node/189…'; date_basis 'contents; Package of a rocket launcher plus APKWS…' -> 'first delivery 2012: contents row, dated by APKWS II; NAVAIR says production be…'
- master Pods and racks row 91 (usn_lau-3a_apkws): operators blank -> 'USA'; ioc blank -> 2012; foc 2012 -> 2014; date_sources 'https://www.navair.navy.mil/node/18941 [contents]…' -> 'http://www.navair.navy.mil/product/APKWS ; https://www.navair.navy.mil/node/189…'; date_basis 'contents; Package of a rocket launcher plus APKWS…' -> 'first delivery 2012: contents row, dated by APKWS II; NAVAIR says production be…'
- master Pods and racks row 92 (usn_mer_mk82_6): ioc blank -> 1965; foc 1957 -> 1967; date_sources 'https://www.skyhawk.org/sites/default/files/sajou…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'; date_basis 'n/a; US Navy/USMC; MCBR prototype flew 30 Sep 195…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units of the Vietnam War …'
- master Pods and racks row 93 (usn_mer_mk82_snakeye_6): ioc blank -> 1965; foc 1966 -> 1967; date_sources 'https://www.skyhawk.org/sites/default/files/sajou…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'; date_basis 'n/a; US Navy/USMC; MCBR prototype flew 30 Sep 195…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units of the Vietnam War …'
- master Pods and racks row 94 (usn_mer_rockeye_6): foc 1970 -> 1967; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [ioc] …' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'; date_basis 'first combat use 1965; FOC = IOC + 2; US Navy/USM…' -> 'in service by 1965 (upper bound): Osprey A-6 Intruder Units of the Vietnam War …'
- master Pods and racks row 96 (usn_ter_mk82_3): ioc blank -> 1967; foc 1957 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy/USMC; TER cut from the MER for the F…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- master Pods and racks row 97 (usn_ter_mk82_snakeye_3): ioc blank -> 1967; foc 1966 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy/USMC; TER cut from the MER for the F…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- master Pods and racks row 101 (usn_ter_mk83_3): ioc blank -> 1967; foc 1957 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy rack, Douglas-built; same TER as W06…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- master Pods and racks row 105 (usn_ter_gbu12): ioc blank -> 1967; foc 1978 -> 1969; date_sources 'https://www.skyhawk.org/article/mcbr-fitch [conte…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'; date_basis 'n/a; US Navy rack, Douglas-built TER (cut-down ME…' -> 'in service by 1967 (upper bound): TER listed in Douglas A-4E Standard Aircraft …'
- master Pods and racks row 106 (usmc_alq-164): ioc blank -> 1991; foc blank -> 1993; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=634 ; htt…'; date_basis 'n/a; USMC AV-8B pod; ALQ-126B timeline: productio…' -> 'in service by 1991 (upper bound): Forecast International ALQ-126B timeline show…'
- workbook 01 Glossary row 5 (AIM-26): Operators (E) removes CAN (master Glossary: the same in D)
- workbook 03 Glossary row 17 (BRP-250): Operators (E) adds ESP (master Glossary: the same in D)
- workbook 03 Glossary row 42 (KB 44): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- workbook 03 Glossary row 51 (OFAB-100): Operators (E) adds SUN (master Glossary: the same in D)
- workbook 03 Glossary row 52 (OFAB-250): Operators (E) adds SUN (master Glossary: the same in D)
- workbook 03 Glossary row 53 (RBK-250): Operators (E) adds SUN (master Glossary: the same in D)
- workbook 03 Glossary row 60 (STABO): Designer country (B) 'Italy' -> 'Germany'; Operators (E) adds DEU, ITA (master Glossary: the same in C / D)
- workbook 08 Glossary row 14 (Aero 6A rocket pod): Operators (E) adds USA (master Glossary: the same in D)
- workbook 08 Glossary row 55 (M261): Operators (E) adds USA (master Glossary: the same in D)
- workbook 08 Glossary row 71 (RKL-600): Operators (E) adds CHN (master Glossary: the same in D)

## Counts

- Page row lines: 85 removed, 58 added, 24 rewritten.
- Master rows with changed cells: 64; block sorts: 0.
- Glossary rows changed: 10.
- Results: 62 applied, 0 not applied, 32 dropped. Corrections: 64 applied, 0 rejected.

