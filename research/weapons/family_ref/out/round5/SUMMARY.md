# Round 5: edits for the live sheets

Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, each on the latest revision; each file name gives the revision its first update goes on.

Base: the live state after round 4 (master rev 235; workbooks 01=27, 02=29, 03=24, 04=8, 05=12, 06=4, 07=13, 08=24, 09=6, 10=5). `famref.round5.live_after_round4` rebuilds the round-4 model from round 4's inputs on the live state after round 3 (itself checked against out/round3), checks that its edit files equal out/round4 as sent (commit 21cffc5), and replays the sent master edits. Every edit below is a diff from that state.

Inputs: results `research/round5/results/r5_01.tsv`, `research/round5/results/r5_02.tsv`, `research/round5/applied_lines.tsv`; corrections `research/round5/corrections.tsv`; drops `research/round5/drop.tsv`; ruling tags `research/round5/decisions.tsv`.

Built with: `python3 -m famref.round5 build research/round5/results/r5_01.tsv research/round5/results/r5_02.tsv research/round5/applied_lines.tsv`

| File | Target | Send on revision | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `master.base235.json` | master list (category tabs) | 235 | 1 | 9 | 9 | 12 | 0 | 0 |
| `01.base27.json` | workbook 01 Air-to-air missiles | 27 | 1 | 9 | 18 | 25 | 2 | 1 |
| `02.base29.json` | workbook 02 Air-to-surface missiles | 29 | 1 | 8 | 14 | 6 | 2 | 0 |
| `03.base24.json` | workbook 03 Bombs | 24 | 1 | 1 | 1 | 10 | 0 | 0 |
| `05.base12.json` | workbook 05 Torpedoes | 12 | 1 | 5 | 11 | 15 | 1 | 1 |
| `08.base24.json` | workbook 08 Pods and racks | 24 | 1 | 4 | 11 | 30 | 2 | 0 |

Workbooks 04, 06, 07, 09, 10 do not change. The master file sends its cell writes first; a last update re-sorts the touched guidance blocks, if any. The master Glossary file also goes to the master list (its Glossary tab): send it after the master file, on the revision that one ends on. In each workbook file the page edits come first (each sheet bottom-up), then the Glossary writes.

## Step 1: split_own and move_designer (before the results)

These corrections run first, so that own-use result lines find their own rows (ruling 1) and designer lines find the designer's row (ruling 25).

- Air-to-air missiles / AIM-9: removed before row 154: AIM-9P-4 / USA / IOC 1986
- Air-to-air missiles / AIM-9: added, after row 154: AIM-9P-4 / (United States) / IOC 1986 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Air-to-air missiles / AIM-9: added, after row 157: AIM-9P-4 / USA / IOC - (own-use dates: research pending)

## By ruling

Each line below is one applied result or correction line; its changes are listed with the row numbers just before and after that line (the live row numbers are under "Live sheet changes").

### Ruling 1: SIPRI duplicate pairs: the researched row takes the SIPRI-only row's source line; the SIPRI-only row goes

- correction line 2: delete_row 01 / AIM-26 / AIM-26B / SWE|sources~SIPRI Arms Transfers Database: deleted SWE 1965 (SIPRI Arms Transfers Database: AIM-26B Falcon from United St)
  - Air-to-air missiles / AIM-26: removed before row 7: AIM-26B / SWE / IOC 1965
- correction line 3: set 01 / AIM-26 / AIM-26B / SWE|master add_source = 'SIPRI Arms Transfers Database: AIM-26B Falcon from United States': add_source 'SIPRI Arms Transfers Database: AIM-26B Falcon from United States': added (page only)
  - Air-to-air missiles / AIM-26 row 6 (AIM-26B / SWE / IOC 1965): Sources / notes 'https://robotmuseum.se/robotar/jaktrobo…' -> 'https://robotmuseum.se/robotar/jaktrobot-rb27-och-rb28-falc…'
- correction line 4: delete_row 01 / AIM-4 / AIM-4C / SWE|sources~SIPRI Arms Transfers Database: deleted SWE 1961 (SIPRI Arms Transfers Database: AIM-4C Falcon from United Sta)
  - Air-to-air missiles / AIM-4: removed before row 10: AIM-4C / SWE / IOC 1961
- correction line 5: set 01 / AIM-4 / AIM-4C / SWE|master add_source = 'SIPRI Arms Transfers Database: AIM-4C Falcon from United States': add_source 'SIPRI Arms Transfers Database: AIM-4C Falcon from United States': added (page only)
  - Air-to-air missiles / AIM-4 row 9 (AIM-4C / SWE / IOC 1961): Sources / notes 'https://robotmuseum.se/robotar/jaktrobo…' -> 'https://robotmuseum.se/robotar/jaktrobot-rb27-och-rb28-falc…'
- correction line 6: delete_row 02 / AGM-158 / AGM-158A / AUS|sources~SIPRI Arms Transfers Database: deleted AUS 2009 (SIPRI Arms Transfers Database: AGM-158A JASSM from United St)
  - Air-to-surface missiles / AGM-158: removed before row 5: AGM-158A / AUS / IOC 2009
- correction line 7: set 02 / AGM-158 / AGM-158A / AUS|master add_source = 'SIPRI Arms Transfers Database: AGM-158A JASSM from United States': add_source 'SIPRI Arms Transfers Database: AGM-158A JASSM from United States': added (page only)
  - Air-to-surface missiles / AGM-158 row 4 (AGM-158A / AUS / IOC 2009): Sources / notes 'https://www.minister.defence.gov.au/med…' -> 'https://www.minister.defence.gov.au/media-releases/2014-05-…'
- correction line 8: delete_row 02 / Penguin / Penguin Mk 2 Mod 7 / ESP|sources~SIPRI Arms Transfers Database: deleted ESP 2004 (SIPRI Arms Transfers Database: Penguin-2 from Norway)
  - Air-to-surface missiles / Penguin: removed before row 9: Penguin Mk 2 Mod 7 / ESP / IOC 2004
- correction line 9: set 02 / Penguin / Penguin Mk 2 Mod 7 / ESP|master add_source = 'SIPRI Arms Transfers Database: Penguin-2 from Norway': add_source 'SIPRI Arms Transfers Database: Penguin-2 from Norway': added (page only)
  - Air-to-surface missiles / Penguin row 8 (Penguin Mk 2 Mod 7 / ESP / IOC 2004): Sources / notes 'https://armstransfers.sipri.org/ArmsTra…' -> 'https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…'

### Ruling 2: BRU-61/A: the three identical SWE rows become one (stores and sources kept; every master link kept)

- correction line 10: merge 08 / BRU-61 / BRU-61/A / SWE = 'keep=2016': kept IOC 2016; deleted SWE 2016 (hidden sheet, from Pods and racks row 121; https://www.saab.); SWE 2016 (hidden sheet, from Pods and racks row 121; https://www.saab.)
  - Pods and racks / BRU-61: removed before row 7: BRU-61/A / SWE / IOC 2016
  - Pods and racks / BRU-61: removed before row 8: BRU-61/A / SWE / IOC 2016

### Ruling 3: US TER Snakeye row: the other US TER row's 1967/1969, Low, A-4E basis and sources; FOC 1966 dropped

- result applied_lines.tsv: designer_dates TER (United States) / TER USA: designer row under TER on Pods and racks / TER (United States) (None/1966 -> 1967/1969, code USA); master rows usn_ter_mk82_snakeye_3
  - Pods and racks / TER (United States): removed before row 4: TER / (United States) / IOC -
  - Pods and racks / TER (United States): added, after row 4: TER / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
  - master Pods and racks row 97 (usn_ter_mk82_snakeye_3): date_sources 'https://skyhawk.org/article/mcbr-fitch ; http://w…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'

### Ruling 4: A.244/S: a Nigeria row 1982/1984, High, from the SIPRI register's A244S record

- result applied_lines.tsv: operators A.244 / A.244/S NGA: new row under A.244/S on Torpedoes / A.244
  - Torpedoes / A.244: added, after row 8: A.244/S / NGA / IOC 1982 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
  - master Torpedoes row 22 (mm_a244s_air, it_a-244s_air): operators 'ARG, CHN' -> 'ARG, CHN, NGA'

### Ruling 5: AIM-9P-4: split; the designer row keeps 1986/1988 with no code; the USA own row 1994/1996, Low

- correction line 12: split_own 01 / AIM-9 / AIM-9P-4 / USA = 'pending': USA moves from the designer row to a new own row under AIM-9P-4 (research pending); the designer row keeps 1986/1988 with no code
  - Air-to-air missiles / AIM-9: removed before row 154: AIM-9P-4 / USA / IOC 1986
  - Air-to-air missiles / AIM-9: added, after row 154: AIM-9P-4 / (United States) / IOC 1986 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
  - Air-to-air missiles / AIM-9: added, after row 157: AIM-9P-4 / USA / IOC - (own-use dates: research pending)
- result applied_lines.tsv: operators AIM-9 / AIM-9P-4 USA: own row USA under AIM-9P-4 on Air-to-air missiles / AIM-9 (research pending -> 1994/1996, Low); the designer row is not changed
  - Air-to-air missiles / AIM-9 row 157 (AIM-9P-4 / USA / IOC 1994): IOC blank -> 1994; FOC blank -> 1996; Date basis blank -> 'in service by 1994 (upper bound): Kopp, Australian Aviation…'; Sources / notes 'own-use dates: research pending' -> 'https://www.ausairpower.net/TE-Sidewinder-94.html ; http://…'
- correction line 13: set 01 / AIM-9 / AIM-9P-4 / USA|designer date_basis = 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4…': date_basis 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 and AIM-9P4 ordered …' -> 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4…'; master usaf_aim-9p-4
  - Air-to-air missiles / AIM-9 row 154 (AIM-9P-4 / (United States) / IOC 1986): Date basis 'first delivery 1986 (SIPRI: Egypt, 5,00…' -> 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 an…'
  - master Air-to-air missiles row 46 (usaf_aim-9p-4): date_basis 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 …' -> 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4 (deliveri…'

### Ruling 6: Derby: ISR 2002/2004 stays (code kept); the basis notes that IAF use is not confirmed

- correction line 14: set 01 / Derby / Derby / ISR|designer date_basis = 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre…': date_basis 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre…' -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre…'; master is_derby
  - Air-to-air missiles / Derby row 3 (Derby / ISR / IOC 2002): Date basis 'first delivery to anyone = Chile 2002 (…' -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for …'
  - master Air-to-air missiles row 82 (is_derby): date_basis 'first delivery to anyone = Chile 2002 (SIPRI: 60 …' -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre III deliv…'
- correction line 15: set 01 / Derby / Derby / ISR|designer sources = 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…': sources 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…'; master is_derby
  - Air-to-air missiles / Derby row 3 (Derby / ISR / IOC 2002): Sources / notes 'SIPRI Arms Transfers register (local fi…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
  - master Air-to-air missiles row 82 (is_derby): date_sources 'SIPRI Arms Transfers register (local file c27b6a5…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'

### Ruling 7: A.244 and A.244/S M1: the ITA rows stay; their bases note the conflicting Italian sources

- correction line 16: set 05 / A.244 / A.244 / ITA|designer date_basis = 'first delivery (series production began 1975; Italian Navy adopted 19…': date_basis 'first delivery (series production began 1975; Italian Navy adopted 19…' -> 'first delivery (series production began 1975; Italian Navy adopted 19…'; master mm_a244_air
  - Torpedoes / A.244 row 3 (A.244 / ITA / IOC 1975): Date basis 'first delivery (series production began…' -> 'first delivery (series production began 1975; Italian Navy …'
  - master Torpedoes row 21 (mm_a244_air): date_basis 'first delivery (series production began 1975; Ita…' -> 'first delivery (series production began 1975; Italian Navy adopted 1971) 1975; …'
- correction line 17: set 05 / A.244 / A.244 / ITA|designer add_source = 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-da…': add_source 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-dal-1875-ai.html': added; master mm_a244_air
  - Torpedoes / A.244 row 3 (A.244 / ITA / IOC 1975): Sources / notes 'https://weaponsystems.net/system/1189-A…' -> 'https://weaponsystems.net/system/1189-A244 [ioc] http://www…'
  - master Torpedoes row 21 (mm_a244_air): date_sources 'https://weaponsystems.net/system/1189-A244 [ioc] …' -> 'https://weaponsystems.net/system/1189-A244 [ioc] http://www.airwar.ru/weapon/at…'
- correction line 18: set 05 / A.244 / A.244 / ITA|designer add_source = 'http://www.airwar.ru/weapon/at/a244.html': add_source 'http://www.airwar.ru/weapon/at/a244.html': already in the sources; master mm_a244_air
  - (no sheet change)
- correction line 19: set 05 / A.244 / A.244/S M1 / ITA|designer date_basis = 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; dat…': date_basis 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; dat…' -> 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; dat…'; master mm_a244s_mod1_air
  - Torpedoes / A.244 row 10 (A.244/S M1 / ITA / IOC 1987): Date basis 'first delivery 1987; FOC = IOC + 2; Ita…' -> 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconf…'
  - master Torpedoes row 23 (mm_a244s_mod1_air): date_basis 'first delivery 1987; FOC = IOC + 2; Italian Navy …' -> 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; date is produ…'
- correction line 20: set 05 / A.244 / A.244/S M1 / ITA|designer add_source = 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-da…': add_source 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-dal-1875-ai.html': added; master mm_a244s_mod1_air
  - Torpedoes / A.244 row 10 (A.244/S M1 / ITA / IOC 1987): Sources / notes 'https://weaponsystems.net/system/1189-A…' -> 'https://weaponsystems.net/system/1189-A244 [ioc] https://en…'
  - master Torpedoes row 23 (mm_a244s_mod1_air): date_sources 'https://weaponsystems.net/system/1189-A244 [ioc] …' -> 'https://weaponsystems.net/system/1189-A244 [ioc] https://en.wikipedia.org/wiki/…'
- correction line 21: set 05 / A.244 / A.244/S M1 / ITA|designer add_source = 'http://www.airwar.ru/weapon/at/a244.html': add_source 'http://www.airwar.ru/weapon/at/a244.html': added; master mm_a244s_mod1_air
  - Torpedoes / A.244 row 10 (A.244/S M1 / ITA / IOC 1987): Sources / notes 'https://weaponsystems.net/system/1189-A…' -> 'https://weaponsystems.net/system/1189-A244 [ioc] https://en…'
  - master Torpedoes row 23 (mm_a244s_mod1_air): date_sources 'https://weaponsystems.net/system/1189-A244 [ioc] …' -> 'https://weaponsystems.net/system/1189-A244 [ioc] https://en.wikipedia.org/wiki/…'

### Ruling 8: No lines for HQS-7/8/9, SKF, SSQ-955B, KSB-2 or JSM USA; SKF/KSB-2, JSM (Japan) and Derby queued

- No line is tagged with this number; see its title.

### Ruling 9: Alternate names in column D of the designer rows (r5_02); YJ-98's AKF98A dropped

- result r5_02.tsv: check BRM-90 / BRM-90A CHN: Local designation (D) of the designer row under BRM-90A on Air-to-surface missiles / BRM-90: 'blank' -> 'FS90A / BRM-1' (page only)
  - Air-to-surface missiles / BRM-90 row 3 (BRM-90A / (China) / IOC 2012): Local designation blank -> 'FS90A / BRM-1'
- result r5_02.tsv: check KD-63 / KD-63C CHN: Local designation (D) of the designer row under KD-63C on Air-to-surface missiles / KD-63: 'blank' -> 'K/AKF063C' (page only)
  - Air-to-surface missiles / KD-63 row 7 (KD-63C / CHN / IOC 2024): Local designation blank -> 'K/AKF063C'
- result r5_02.tsv: check CJ-20 / CJ-20 CHN: Local designation (D) of the designer row under CJ-20 on Air-to-surface missiles / CJ-20: 'CJ-20 (also K/AKD-20, KD-20)' -> 'K/AKD-20 / KD-20' (page only)
  - Air-to-surface missiles / CJ-20 row 3 (CJ-20 / CHN / IOC 2012): Local designation 'CJ-20 (also K/AKD-20, KD-20)' -> 'K/AKD-20 / KD-20'
- result r5_02.tsv: check YJ-1 / YJ-1 CHN: Local designation (D) of the designer row under YJ-1 on Air-to-surface missiles / YJ-1: 'blank' -> 'C-101' (page only)
  - Air-to-surface missiles / YJ-1 row 3 (YJ-1 / (China) / IOC 1983): Local designation blank -> 'C-101'
- result r5_02.tsv: check R-37 / R-37 SUN: Local designation (D) of the designer row under R-37 on Air-to-air missiles / R-37: 'blank' -> 'K-37 / izdelie 610' (page only)
  - Air-to-air missiles / R-37 row 3 (R-37 / (Soviet Union / Russia) / IOC 1988): Local designation blank -> 'K-37 / izdelie 610'

### Ruling 10: Nigeria: the row under A.244 (variant not stated) goes; the variant is stated (A244S), so it is the A.244/S row

- correction line 11: delete_row 05 / A.244 / A.244 (variant not stated) / NGA: deleted NGA 1982 (SIPRI Arms Transfers Database: A244 from Italy)
  - Torpedoes / A.244: removed before row 19: A.244 (variant not stated) / NGA / IOC 1982

### Ruling 11: Derby: designer use not established (the ISR code stays)

- No line is tagged with this number; see its title.

### Ruling 12: Round 3's lines again for Type 500-3 and the US MER rows, filling each store's own page row

- result applied_lines.tsv: designer_dates Type 500 / Type 500-3 CHN: designer row under Type 500-3 on Bombs / Type 500 (None/1992 -> 1993/1995, code CHN); master rows pla_type-3-500
  - Bombs / Type 500: removed before row 6: Type 500-3 / (China) / IOC -
  - Bombs / Type 500: added, after row 6: Type 500-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
  - master Bombs row 10 (pla_type-3-500): date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'
- result applied_lines.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (None/1957 -> 1965/1967, code USA); master rows usn_mer_mk82_6; first test 1959 kept (the line gives none)
  - Pods and racks / MER (United States): removed before row 4: MER / (United States) / IOC -
  - Pods and racks / MER (United States): added, after row 4: MER / USA / IOC 1965 (https://skyhawk.org/article/mcbr-fitch ; https://ia600105.u…)
  - master Pods and racks row 92 (usn_mer_mk82_6): date_sources 'https://skyhawk.org/article/mcbr-fitch ; https://…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'
- result applied_lines.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (None/1966 -> 1965/1967, code USA); master rows usn_mer_mk82_snakeye_6; first test 1959 kept (the line gives none)
  - Pods and racks / MER (United States): removed before row 5: MER / (United States) / IOC -
  - Pods and racks / MER (United States): added, after row 5: MER / USA / IOC 1965 (https://skyhawk.org/article/mcbr-fitch ; https://ia600105.u…)
  - master Pods and racks row 93 (usn_mer_mk82_snakeye_6): date_sources 'https://skyhawk.org/article/mcbr-fitch ; https://…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'

### Result lines applied as researched (no ruling)

- correction line 22: merge_pairs 01 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 23: merge_pairs 02 /  /  / : 0 merged into their designer rows. Left (2): AGM-114 / AGM-114K USA: different stores ('usa_agm-114k'; the designer row 'usa_agm-114k_hh'); AGM-114 / AGM-114K USA: different stores ('uav_agm-114k'; the designer row 'usa_agm-114k_hh')
  - (no sheet change)
- correction line 24: merge_pairs 03 /  /  / : 0 merged into their designer rows. Left (1): GBU-12 / GBU-12D USA: different stores ('uav_gbu-12d'; the designer row 'usn_gbu-12d')
  - (no sheet change)
- correction line 25: merge_pairs 04 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 26: merge_pairs 05 /  /  / : 0 merged into their designer rows. Left (1): MU90 / MU90 FRA: different stores ('fr_mu_90_air, fr_mu90_air'; the designer row 'eu_mu_90_air')
  - (no sheet change)
- correction line 27: merge_pairs 06 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 28: merge_pairs 07 /  /  / : 0 merged into their designer rows. Left (29): RGB-1 / RGB-1 SUN: different stores ('wp_rgb-1'; the designer row 'alm_rgb-1'); RGB-15 / RGB-15 SUN: different stores ('wp_rgb-15_sonobuoy'; the designer row 'alm_rgb-15'); RGB-2 / RGB-2 SUN: different stores ('wp_rgb-2'; the designer row 'alm_rgb-2'); RGB-25 / RGB-25 SUN: different stores ('wp_rgb-25_sonobuoy'; the designer row 'alm_rgb-25'); RGB-3 / RGB-3 SUN: different stores ('wp_rgb-3'; the designer row 'alm_rgb-3'); RGB-55 / RGB-55A SUN: different stores ('wp_rgb-55_sonobuoy'; the designer row 'alm_rgb-55a'); RGB-75 / RGB-75 SUN: different stores ('wp_rgb-75_sonobuoy'; the designer row 'alm_rgb-75'); RGB-N / RGB-NM-1 SUN: different stores ('wp_rgb-nm1'; the designer row 'alm_rgb-nm-1'); SSQ-101 / AN/SSQ-101A USA: different stores ('usn_ssq-101'; the designer row 'alm_ssq-101a'); SSQ-41 / AN/SSQ-41B USA: different stores ('usn_ssq-41b'; the designer row 'alm_ssq-41b'); SSQ-41 / AN/SSQ-41 USA: different stores ('usn_ssq-41'; the designer row 'alm_ssq-41'); SSQ-53 / AN/SSQ-53H USA: different stores ('usn_ssq-53h'; the designer row 'alm_ssq-53h'); SSQ-53 / AN/SSQ-53G USA: different stores ('usn_ssq-53g'; the designer row 'alm_ssq-53g'); SSQ-53 / AN/SSQ-53F USA: different stores ('usn_ssq-53f'; the designer row 'alm_ssq-53f'); SSQ-53 / AN/SSQ-53D USA: different stores ('usn_ssq-53d'; the designer row 'alm_ssq-53d'); SSQ-53 / AN/SSQ-53B USA: different stores ('usn_ssq-53b'; the designer row 'alm_ssq-53b'); SSQ-53 / AN/SSQ-53 USA: different stores ('usn_ssq-53'; the designer row 'alm_ssq-53'); SSQ-62 / AN/SSQ-62G USA: different stores ('usn_ssq-62g'; the designer row 'alm_ssq-62g'); SSQ-62 / AN/SSQ-62F USA: different stores ('usn_ssq-62f'; the designer row 'alm_ssq-62f'); SSQ-62 / AN/SSQ-62E USA: different stores ('usn_ssq-62e'; the designer row 'alm_ssq-62e'); SSQ-62 / AN/SSQ-62D USA: different stores ('usn_ssq-62d'; the designer row 'alm_ssq-62d'); SSQ-62 / AN/SSQ-62C USA: different stores ('usn_ssq-62c'; the designer row 'alm_ssq-62c'); SSQ-62 / AN/SSQ-62B USA: different stores ('usn_ssq-62b'; the designer row 'alm_ssq-62b'); SSQ-62 / AN/SSQ-62 USA: different stores ('usn_ssq-62'; the designer row 'alm_ssq-62'); SSQ-77 / AN/SSQ-77C USA: different stores ('usn_ssq-77c'; the designer row 'alm_ssq-77c'); SSQ-77 / AN/SSQ-77B USA: different stores ('usn_ssq-77b'; the designer row 'alm_ssq-77b'); SSQ-77 / AN/SSQ-77 USA: different stores ('usn_ssq-77'; the designer row 'alm_ssq-77'); SSQ-801 / SSQ-801A Barra AUS: different stores ('ran_ssq-801'; the designer row 'alm_ssq-801'); SSQ-955 / SSQ-955 GBR: different stores ('rn_ssq-955'; the designer row 'alm_ssq-955a')
  - (no sheet change)
- correction line 29: merge_pairs 08 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 30: merge_pairs 09 /  /  / : 0 merged into their designer rows
  - (no sheet change)

## Step 2: round-5 research results

Designer lines follow round 2's rule (the designer gets an Operators code only when the line says "designer used: yes"). An operators line for the designer's own code fills or updates the heading's own row, never the designer row. A check line with a local designation writes column D of the designer row; other check lines are answers for the controller.

Round 4 adds three rules. A designer line whose FOC is blank or only derived ("FOC = IOC + 2") fills the IOC of a row that had a sourced FOC and no IOC, and that FOC stays, with its source and a basis that says where it comes from (ruling 10). "Designer use not established" leaves the designer row's code as it stands (ruling 21). A designer line keeps the master note (a combined entry) that the page showed under the row's sources.

Applied (11):

- r5_02.tsv: check BRM-90 / BRM-90A CHN: Local designation (D) of the designer row under BRM-90A on Air-to-surface missiles / BRM-90: 'blank' -> 'FS90A / BRM-1' (page only)
- r5_02.tsv: check KD-63 / KD-63C CHN: Local designation (D) of the designer row under KD-63C on Air-to-surface missiles / KD-63: 'blank' -> 'K/AKF063C' (page only)
- r5_02.tsv: check CJ-20 / CJ-20 CHN: Local designation (D) of the designer row under CJ-20 on Air-to-surface missiles / CJ-20: 'CJ-20 (also K/AKD-20, KD-20)' -> 'K/AKD-20 / KD-20' (page only)
- r5_02.tsv: check YJ-1 / YJ-1 CHN: Local designation (D) of the designer row under YJ-1 on Air-to-surface missiles / YJ-1: 'blank' -> 'C-101' (page only)
- r5_02.tsv: check R-37 / R-37 SUN: Local designation (D) of the designer row under R-37 on Air-to-air missiles / R-37: 'blank' -> 'K-37 / izdelie 610' (page only)
- applied_lines.tsv: designer_dates TER (United States) / TER USA: designer row under TER on Pods and racks / TER (United States) (None/1966 -> 1967/1969, code USA); master rows usn_ter_mk82_snakeye_3
- applied_lines.tsv: operators A.244 / A.244/S NGA: new row under A.244/S on Torpedoes / A.244
- applied_lines.tsv: operators AIM-9 / AIM-9P-4 USA: own row USA under AIM-9P-4 on Air-to-air missiles / AIM-9 (research pending -> 1994/1996, Low); the designer row is not changed
- applied_lines.tsv: designer_dates Type 500 / Type 500-3 CHN: designer row under Type 500-3 on Bombs / Type 500 (None/1992 -> 1993/1995, code CHN); master rows pla_type-3-500
- applied_lines.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (None/1957 -> 1965/1967, code USA); master rows usn_mer_mk82_6; first test 1959 kept (the line gives none)
- applied_lines.tsv: designer_dates MER (United States) / MER USA: designer row under MER on Pods and racks / MER (United States) (None/1966 -> 1965/1967, code USA); master rows usn_mer_mk82_snakeye_6; first test 1959 kept (the line gives none)

Not applied (0):

- none

Dropped by research/round5/drop.tsv (3):

- r5_01.tsv: designer_dates Derby / Derby ISR: ruling 6: applied by corrections (the designer row keeps ISR 2002/2004; its basis gains the IAF note; r5_01's sources plus the old ones)
- r5_01.tsv: operators AIM-9 / AIM-9P-4 USA: rewritten in applied_lines.tsv (ruling 5): the ruled basis; the local designation repeats the row's name
- r5_02.tsv: check YJ-98 / YJ-98 CHN: ruling 9: AKF98A would assert an identity with the AKF-98A that round 4 calls speculative

## Step 3: corrections (research/round5/corrections.tsv)

- applied: line 12: split_own 01 / AIM-9 / AIM-9P-4 / USA = 'pending': USA moves from the designer row to a new own row under AIM-9P-4 (research pending); the designer row keeps 1986/1988 with no code
- applied: line 2: delete_row 01 / AIM-26 / AIM-26B / SWE|sources~SIPRI Arms Transfers Database: deleted SWE 1965 (SIPRI Arms Transfers Database: AIM-26B Falcon from United St)
- applied: line 3: set 01 / AIM-26 / AIM-26B / SWE|master add_source = 'SIPRI Arms Transfers Database: AIM-26B Falcon from United States': add_source 'SIPRI Arms Transfers Database: AIM-26B Falcon from United States': added (page only)
- applied: line 4: delete_row 01 / AIM-4 / AIM-4C / SWE|sources~SIPRI Arms Transfers Database: deleted SWE 1961 (SIPRI Arms Transfers Database: AIM-4C Falcon from United Sta)
- applied: line 5: set 01 / AIM-4 / AIM-4C / SWE|master add_source = 'SIPRI Arms Transfers Database: AIM-4C Falcon from United States': add_source 'SIPRI Arms Transfers Database: AIM-4C Falcon from United States': added (page only)
- applied: line 6: delete_row 02 / AGM-158 / AGM-158A / AUS|sources~SIPRI Arms Transfers Database: deleted AUS 2009 (SIPRI Arms Transfers Database: AGM-158A JASSM from United St)
- applied: line 7: set 02 / AGM-158 / AGM-158A / AUS|master add_source = 'SIPRI Arms Transfers Database: AGM-158A JASSM from United States': add_source 'SIPRI Arms Transfers Database: AGM-158A JASSM from United States': added (page only)
- applied: line 8: delete_row 02 / Penguin / Penguin Mk 2 Mod 7 / ESP|sources~SIPRI Arms Transfers Database: deleted ESP 2004 (SIPRI Arms Transfers Database: Penguin-2 from Norway)
- applied: line 9: set 02 / Penguin / Penguin Mk 2 Mod 7 / ESP|master add_source = 'SIPRI Arms Transfers Database: Penguin-2 from Norway': add_source 'SIPRI Arms Transfers Database: Penguin-2 from Norway': added (page only)
- applied: line 10: merge 08 / BRU-61 / BRU-61/A / SWE = 'keep=2016': kept IOC 2016; deleted SWE 2016 (hidden sheet, from Pods and racks row 121; https://www.saab.); SWE 2016 (hidden sheet, from Pods and racks row 121; https://www.saab.)
- applied: line 11: delete_row 05 / A.244 / A.244 (variant not stated) / NGA: deleted NGA 1982 (SIPRI Arms Transfers Database: A244 from Italy)
- applied: line 13: set 01 / AIM-9 / AIM-9P-4 / USA|designer date_basis = 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4…': date_basis 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 and AIM-9P4 ordered …' -> 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4…'; master usaf_aim-9p-4
- applied: line 14: set 01 / Derby / Derby / ISR|designer date_basis = 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre…': date_basis 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre…' -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre…'; master is_derby
- applied: line 15: set 01 / Derby / Derby / ISR|designer sources = 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…': sources 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…'; master is_derby
- applied: line 16: set 05 / A.244 / A.244 / ITA|designer date_basis = 'first delivery (series production began 1975; Italian Navy adopted 19…': date_basis 'first delivery (series production began 1975; Italian Navy adopted 19…' -> 'first delivery (series production began 1975; Italian Navy adopted 19…'; master mm_a244_air
- applied: line 17: set 05 / A.244 / A.244 / ITA|designer add_source = 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-da…': add_source 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-dal-1875-ai.html': added; master mm_a244_air
- applied: line 18: set 05 / A.244 / A.244 / ITA|designer add_source = 'http://www.airwar.ru/weapon/at/a244.html': add_source 'http://www.airwar.ru/weapon/at/a244.html': already in the sources; master mm_a244_air
- applied: line 19: set 05 / A.244 / A.244/S M1 / ITA|designer date_basis = 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; dat…': date_basis 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; dat…' -> 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; dat…'; master mm_a244s_mod1_air
- applied: line 20: set 05 / A.244 / A.244/S M1 / ITA|designer add_source = 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-da…': add_source 'https://svppbellum.blogspot.com/2019/04/da-whitehead-wass-leonardo-dal-1875-ai.html': added; master mm_a244s_mod1_air
- applied: line 21: set 05 / A.244 / A.244/S M1 / ITA|designer add_source = 'http://www.airwar.ru/weapon/at/a244.html': add_source 'http://www.airwar.ru/weapon/at/a244.html': added; master mm_a244s_mod1_air
- applied: line 22: merge_pairs 01 /  /  / : 0 merged into their designer rows
- applied: line 23: merge_pairs 02 /  /  / : 0 merged into their designer rows. Left (2): AGM-114 / AGM-114K USA: different stores ('usa_agm-114k'; the designer row 'usa_agm-114k_hh'); AGM-114 / AGM-114K USA: different stores ('uav_agm-114k'; the designer row 'usa_agm-114k_hh')
- applied: line 24: merge_pairs 03 /  /  / : 0 merged into their designer rows. Left (1): GBU-12 / GBU-12D USA: different stores ('uav_gbu-12d'; the designer row 'usn_gbu-12d')
- applied: line 25: merge_pairs 04 /  /  / : 0 merged into their designer rows
- applied: line 26: merge_pairs 05 /  /  / : 0 merged into their designer rows. Left (1): MU90 / MU90 FRA: different stores ('fr_mu_90_air, fr_mu90_air'; the designer row 'eu_mu_90_air')
- applied: line 27: merge_pairs 06 /  /  / : 0 merged into their designer rows
- applied: line 28: merge_pairs 07 /  /  / : 0 merged into their designer rows. Left (29): RGB-1 / RGB-1 SUN: different stores ('wp_rgb-1'; the designer row 'alm_rgb-1'); RGB-15 / RGB-15 SUN: different stores ('wp_rgb-15_sonobuoy'; the designer row 'alm_rgb-15'); RGB-2 / RGB-2 SUN: different stores ('wp_rgb-2'; the designer row 'alm_rgb-2'); RGB-25 / RGB-25 SUN: different stores ('wp_rgb-25_sonobuoy'; the designer row 'alm_rgb-25'); RGB-3 / RGB-3 SUN: different stores ('wp_rgb-3'; the designer row 'alm_rgb-3'); RGB-55 / RGB-55A SUN: different stores ('wp_rgb-55_sonobuoy'; the designer row 'alm_rgb-55a'); RGB-75 / RGB-75 SUN: different stores ('wp_rgb-75_sonobuoy'; the designer row 'alm_rgb-75'); RGB-N / RGB-NM-1 SUN: different stores ('wp_rgb-nm1'; the designer row 'alm_rgb-nm-1'); SSQ-101 / AN/SSQ-101A USA: different stores ('usn_ssq-101'; the designer row 'alm_ssq-101a'); SSQ-41 / AN/SSQ-41B USA: different stores ('usn_ssq-41b'; the designer row 'alm_ssq-41b'); SSQ-41 / AN/SSQ-41 USA: different stores ('usn_ssq-41'; the designer row 'alm_ssq-41'); SSQ-53 / AN/SSQ-53H USA: different stores ('usn_ssq-53h'; the designer row 'alm_ssq-53h'); SSQ-53 / AN/SSQ-53G USA: different stores ('usn_ssq-53g'; the designer row 'alm_ssq-53g'); SSQ-53 / AN/SSQ-53F USA: different stores ('usn_ssq-53f'; the designer row 'alm_ssq-53f'); SSQ-53 / AN/SSQ-53D USA: different stores ('usn_ssq-53d'; the designer row 'alm_ssq-53d'); SSQ-53 / AN/SSQ-53B USA: different stores ('usn_ssq-53b'; the designer row 'alm_ssq-53b'); SSQ-53 / AN/SSQ-53 USA: different stores ('usn_ssq-53'; the designer row 'alm_ssq-53'); SSQ-62 / AN/SSQ-62G USA: different stores ('usn_ssq-62g'; the designer row 'alm_ssq-62g'); SSQ-62 / AN/SSQ-62F USA: different stores ('usn_ssq-62f'; the designer row 'alm_ssq-62f'); SSQ-62 / AN/SSQ-62E USA: different stores ('usn_ssq-62e'; the designer row 'alm_ssq-62e'); SSQ-62 / AN/SSQ-62D USA: different stores ('usn_ssq-62d'; the designer row 'alm_ssq-62d'); SSQ-62 / AN/SSQ-62C USA: different stores ('usn_ssq-62c'; the designer row 'alm_ssq-62c'); SSQ-62 / AN/SSQ-62B USA: different stores ('usn_ssq-62b'; the designer row 'alm_ssq-62b'); SSQ-62 / AN/SSQ-62 USA: different stores ('usn_ssq-62'; the designer row 'alm_ssq-62'); SSQ-77 / AN/SSQ-77C USA: different stores ('usn_ssq-77c'; the designer row 'alm_ssq-77c'); SSQ-77 / AN/SSQ-77B USA: different stores ('usn_ssq-77b'; the designer row 'alm_ssq-77b'); SSQ-77 / AN/SSQ-77 USA: different stores ('usn_ssq-77'; the designer row 'alm_ssq-77'); SSQ-801 / SSQ-801A Barra AUS: different stores ('ran_ssq-801'; the designer row 'alm_ssq-801'); SSQ-955 / SSQ-955 GBR: different stores ('rn_ssq-955'; the designer row 'alm_ssq-955a')
- applied: line 29: merge_pairs 08 /  /  / : 0 merged into their designer rows
- applied: line 30: merge_pairs 09 /  /  / : 0 merged into their designer rows

## Master Operators (G) codes that follow moved or deleted rows

- none
- (the 7 changes of earlier rounds carry over and stay in effect)

## Page rows against their live master rows

Every page row backed by a master row (the row a master row is, in that row's country) is compared with the master row's IOC, FOC and first test after this round's edits (as page / master).

- none: every such page row matches its master row

## Live sheet changes (all steps)

Live rows are the rows as they are now (after round 4); new rows are after this round's edits.

- Air-to-air missiles / AIM-26: removed live row 6: AIM-26B / SWE / IOC 1965
- Air-to-air missiles / AIM-26: removed live row 7: AIM-26B / SWE / IOC 1965
- Air-to-air missiles / AIM-26: added, new row 6: AIM-26B / SWE / IOC 1965 (https://robotmuseum.se/robotar/jaktrobot-rb27-och-rb28-falc…)
- Air-to-air missiles / AIM-4: removed live row 9: AIM-4C / SWE / IOC 1961
- Air-to-air missiles / AIM-4: removed live row 10: AIM-4C / SWE / IOC 1961
- Air-to-air missiles / AIM-4: added, new row 9: AIM-4C / SWE / IOC 1961 (https://robotmuseum.se/robotar/jaktrobot-rb27-och-rb28-falc…)
- Air-to-air missiles / AIM-9: removed live row 154: AIM-9P-4 / USA / IOC 1986
- Air-to-air missiles / AIM-9: added, new row 154: AIM-9P-4 / (United States) / IOC 1986 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Air-to-air missiles / AIM-9: added, new row 157: AIM-9P-4 / USA / IOC 1994 (https://www.ausairpower.net/TE-Sidewinder-94.html ; http://…)
- Air-to-air missiles / Derby row 3 (Derby / ISR / IOC 2002): Date basis 'first delivery to anyone = Chile 2002 (…' -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for …'; Sources / notes 'SIPRI Arms Transfers register (local fi…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
- Air-to-air missiles / R-37 row 3 (R-37 / (Soviet Union / Russia) / IOC 1988): Local designation blank -> 'K-37 / izdelie 610'
- Air-to-surface missiles / AGM-158: removed live row 4: AGM-158A / AUS / IOC 2009
- Air-to-surface missiles / AGM-158: removed live row 5: AGM-158A / AUS / IOC 2009
- Air-to-surface missiles / AGM-158: added, new row 4: AGM-158A / AUS / IOC 2009 (https://www.minister.defence.gov.au/media-releases/2014-05-…)
- Air-to-surface missiles / BRM-90 row 3 (BRM-90A / (China) / IOC 2012): Local designation blank -> 'FS90A / BRM-1'
- Air-to-surface missiles / CJ-20 row 3 (CJ-20 / CHN / IOC 2012): Local designation 'CJ-20 (also K/AKD-20, KD-20)' -> 'K/AKD-20 / KD-20'
- Air-to-surface missiles / KD-63 row 7 (KD-63C / CHN / IOC 2024): Local designation blank -> 'K/AKF063C'
- Air-to-surface missiles / Penguin: removed live row 8: Penguin Mk 2 Mod 7 / ESP / IOC 2004
- Air-to-surface missiles / Penguin: removed live row 9: Penguin Mk 2 Mod 7 / ESP / IOC 2004
- Air-to-surface missiles / Penguin: added, new row 8: Penguin Mk 2 Mod 7 / ESP / IOC 2004 (https://armstransfers.sipri.org/ArmsTransfer/TransferRegist…)
- Air-to-surface missiles / YJ-1 row 3 (YJ-1 / (China) / IOC 1983): Local designation blank -> 'C-101'
- Bombs / Type 500: removed live row 6: Type 500-3 / (China) / IOC -
- Bombs / Type 500: added, new row 6: Type 500-3 / CHN / IOC 1993 (http://globalmil.com/military/air_force/china/systems/ungui…)
- Torpedoes / A.244 row 3 (A.244 / ITA / IOC 1975): Date basis 'first delivery (series production began…' -> 'first delivery (series production began 1975; Italian Navy …'; Sources / notes 'https://weaponsystems.net/system/1189-A…' -> 'https://weaponsystems.net/system/1189-A244 [ioc] http://www…'
- Torpedoes / A.244: added, new row 8: A.244/S / NGA / IOC 1982 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Torpedoes / A.244 row 9 (A.244/S M1 / ITA / IOC 1987): Date basis 'first delivery 1987; FOC = IOC + 2; Ita…' -> 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconf…'; Sources / notes 'https://weaponsystems.net/system/1189-A…' -> 'https://weaponsystems.net/system/1189-A244 [ioc] https://en…'
- Torpedoes / A.244: removed live row 18: A.244 (variant not stated) / NGA / IOC 1982
- Pods and racks / BRU-61: removed live row 7: BRU-61/A / SWE / IOC 2016
- Pods and racks / BRU-61: removed live row 8: BRU-61/A / SWE / IOC 2016
- Pods and racks / MER (United States): removed live row 4: MER / (United States) / IOC -
- Pods and racks / MER (United States): removed live row 5: MER / (United States) / IOC -
- Pods and racks / MER (United States): added, new row 4: MER / USA / IOC 1965 (https://skyhawk.org/article/mcbr-fitch ; https://ia600105.u…)
- Pods and racks / MER (United States): added, new row 5: MER / USA / IOC 1965 (https://skyhawk.org/article/mcbr-fitch ; https://ia600105.u…)
- Pods and racks / TER (United States): removed live row 4: TER / (United States) / IOC -
- Pods and racks / TER (United States): added, new row 4: TER / USA / IOC 1967 (https://skyhawk.org/article/mcbr-fitch ; http://www.general…)
- master Air-to-air missiles row 46 (usaf_aim-9p-4): date_basis 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 …' -> 'first delivery to anyone: Egypt, SIPRI order of AIM-9P-3 and AIM-9P-4 (deliveri…'
- master Air-to-air missiles row 82 (is_derby): date_sources 'SIPRI Arms Transfers register (local file c27b6a5…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'; date_basis 'first delivery to anyone = Chile 2002 (SIPRI: 60 …' -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre III deliv…'
- master Bombs row 10 (pla_type-3-500): date_sources 'http://globalmil.com/military/air_force/china/sys…' -> 'http://globalmil.com/military/air_force/china/systems/unguided/2017/0115/379.ht…'
- master Torpedoes row 21 (mm_a244_air): date_sources 'https://weaponsystems.net/system/1189-A244 [ioc] …' -> 'https://weaponsystems.net/system/1189-A244 [ioc] http://www.airwar.ru/weapon/at…'; date_basis 'first delivery (series production began 1975; Ita…' -> 'first delivery (series production began 1975; Italian Navy adopted 1971) 1975; …'
- master Torpedoes row 22 (mm_a244s_air, it_a-244s_air): operators 'ARG, CHN' -> 'ARG, CHN, NGA'
- master Torpedoes row 23 (mm_a244s_mod1_air): date_sources 'https://weaponsystems.net/system/1189-A244 [ioc] …' -> 'https://weaponsystems.net/system/1189-A244 [ioc] https://en.wikipedia.org/wiki/…'; date_basis 'first delivery 1987; FOC = IOC + 2; Italian Navy …' -> 'first delivery 1987; FOC = IOC + 2; Italian Navy use unconfirmed; date is produ…'
- master Pods and racks row 92 (usn_mer_mk82_6): date_sources 'https://skyhawk.org/article/mcbr-fitch ; https://…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'
- master Pods and racks row 93 (usn_mer_mk82_snakeye_6): date_sources 'https://skyhawk.org/article/mcbr-fitch ; https://…' -> 'https://skyhawk.org/article/mcbr-fitch ; https://ia600105.us.archive.org/1/item…'
- master Pods and racks row 97 (usn_ter_mk82_snakeye_3): date_sources 'https://skyhawk.org/article/mcbr-fitch ; http://w…' -> 'https://skyhawk.org/article/mcbr-fitch ; http://www.generalstaff.org/CDA/Air/A-…'

## Counts

- Page row lines: 16 removed, 11 added, 8 rewritten.
- Master rows with changed cells: 9; block sorts: 0.
- Glossary rows changed: 0.
- Results: 11 applied, 0 not applied, 3 dropped. Corrections: 29 applied, 0 rejected.

