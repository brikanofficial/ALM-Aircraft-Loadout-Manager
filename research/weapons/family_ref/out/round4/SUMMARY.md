# Round 4: edits for the live sheets

Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, each on the latest revision; each file name gives the revision its first update goes on.

Base: the live state after round 3 (master rev 231; workbooks 01=26, 02=27, 03=23, 04=7, 05=11, 06=4, 07=12, 08=23, 09=5, 10=5). `famref.round4.live_after_round3` rebuilds the round-3 model from round 3's inputs on the live state after round 2 (itself checked against out/round2), checks that its edit files equal out/round3 as sent (commit c632f7c), and replays the sent master edits. Every edit below is a diff from that state.

Inputs: results `research/round4/results/r4_01.tsv`, `research/round4/results/r4_02.tsv`, `research/round4/results/r4_03.tsv`, `research/round4/results/r4_04.tsv`, `research/round4/results/r4_05.tsv`, `research/round4/results/r4_06.tsv`, `research/round4/results/r4_07.tsv`, `research/round4/results/r4_08.tsv`, `research/round4/applied_lines.tsv`; corrections `research/round4/corrections.tsv`; drops `research/round4/drop.tsv`; ruling tags `research/round4/decisions.tsv`.

Built with: `python3 -m famref.round4 build research/round4/results/r4_01.tsv research/round4/results/r4_02.tsv research/round4/results/r4_03.tsv research/round4/results/r4_04.tsv research/round4/results/r4_05.tsv research/round4/results/r4_06.tsv research/round4/results/r4_07.tsv research/round4/results/r4_08.tsv research/round4/applied_lines.tsv`

| File | Target | Send on revision | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `master.base231.json` | master list (category tabs) | 231 | 3 | 73 | 89 | 154 | 0 | 0 |
| `glossary_master.base234.json` | master list, Glossary tab | 234 | 1 | 5 | 5 | 5 | 0 | 0 |
| `01.base26.json` | workbook 01 Air-to-air missiles | 26 | 1 | 17 | 29 | 92 | 4 | 0 |
| `02.base27.json` | workbook 02 Air-to-surface missiles | 27 | 2 | 40 | 79 | 218 | 11 | 2 |
| `03.base23.json` | workbook 03 Bombs | 23 | 1 | 9 | 9 | 28 | 0 | 0 |
| `04.base7.json` | workbook 04 Rockets | 7 | 1 | 2 | 2 | 11 | 0 | 0 |
| `05.base11.json` | workbook 05 Torpedoes | 11 | 1 | 3 | 6 | 17 | 1 | 0 |
| `07.base12.json` | workbook 07 Sonobuoys | 12 | 1 | 8 | 17 | 41 | 3 | 0 |
| `08.base23.json` | workbook 08 Pods and racks | 23 | 1 | 2 | 2 | 2 | 0 | 0 |
| `09.base5.json` | workbook 09 Countermeasures | 5 | 1 | 4 | 7 | 13 | 1 | 0 |

Workbooks 06, 10 do not change. The master file sends its cell writes first; a last update re-sorts the touched guidance blocks, if any. The master Glossary file also goes to the master list (its Glossary tab): send it after the master file, on the revision that one ends on. In each workbook file the page edits come first (each sheet bottom-up), then the Glossary writes.

## Step 1: split_own and move_designer (before the results)

These corrections run first, so that own-use result lines find their own rows (ruling 1) and designer lines find the designer's row (ruling 25).

- Air-to-surface missiles / AS.34: removed before row 3: AS.34 Kormoran / ITA / IOC 1982
- Air-to-surface missiles / AS.34: added, after row 3: AS.34 Kormoran / (Germany) / IOC 1982 (https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://…)
- Air-to-surface missiles / AS.34: added, after row 4: AS.34 Kormoran / ITA / IOC 1982 (https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://…)
- Air-to-surface missiles / AS.34: removed before row 5: AS.34 Kormoran 2 / (Italy) / IOC -
- Air-to-surface missiles / AS.34: added, after row 6: AS.34 Kormoran 2 / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Air-to-surface missiles / JSM: removed before row 3: JSM / USA / IOC 2026
- Air-to-surface missiles / JSM: added, after row 3: JSM / (Norway) / IOC 2026 (https://www.kongsberg.com/news/news-archive/2024/kongsberg-…)
- Air-to-surface missiles / JSM: removed before row 6: JSM LAND / USA / IOC 2026
- Air-to-surface missiles / JSM: added, after row 6: JSM LAND / (Norway) / IOC 2026 (https://www.kongsberg.com/newsroom/news-archive/2024/kongsb…)
- master Air-to-surface missiles row 45 (usn_jsm): country 'United States' -> 'Norway'; operators 'NOR, USA' -> 'NOR'; notes: appends 'Moved to Norway 2026-12-14: the designer is Norway, not United States (owner, Dec 2026).'
- master Air-to-surface missiles row 46 (usn_jsm_land): country 'United States' -> 'Norway'; operators 'USA' -> blank; notes: appends 'Moved to Norway 2026-12-14: the designer is Norway, not United States (owner, Dec 2026).'
- master Air-to-surface missiles row 64 (am_as34): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- master Air-to-surface missiles row 65 (am_as34_2): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- workbook 02 Glossary row 24 (AS.34): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- workbook 02 Glossary row 36 (JSM): Designer country (B) 'United States' -> 'Norway'; Operators (E) removes USA (master Glossary: the same in C / D)

## By ruling

Each line below is one applied result or correction line; its changes are listed with the row numbers just before and after that line (the live row numbers are under "Live sheet changes").

### Ruling 1: AGM-45B: an upper bound at the end of the early 1970s: 1973/1975, Low

- result applied_lines.tsv: designer_dates AGM-45 / AGM-45B USA: designer row under AGM-45B on Air-to-surface missiles / AGM-45 (None/1972 -> 1973/1975, code USA); master rows usn_agm-45
  - Air-to-surface missiles / AGM-45: removed before row 8: AGM-45B / (United States) / IOC -
  - Air-to-surface missiles / AGM-45: added, after row 8: AGM-45B / USA / IOC 1973 (http://designation-systems.net/dusrm/m-45.html ; https://ww…)
  - master Air-to-surface missiles row 103 (usn_agm-45): ioc blank -> 1973; foc 1972 -> 1975; date_sources 'http://www.designation-systems.info/dusrm/m-45.ht…' -> 'http://designation-systems.net/dusrm/m-45.html ; https://www.forecastinternatio…'; date_basis "approximate (source: 'introduced in the early 197…" -> 'in service by 1973 (upper bound): introduced in the early 1970s (designation-sy…'

### Ruling 2: CJ-20: Low; the link of USCC's 2012 fielding to the CJ-20 is an inference, and the basis says so

- result applied_lines.tsv: designer_dates CJ-20 / CJ-20 CHN: designer row under CJ-20 on Air-to-surface missiles / CJ-20 (None/2016 -> 2012/2014, code CHN); master rows plaaf_cj-20
  - Air-to-surface missiles / CJ-20: removed before row 3: CJ-20 / (China) / IOC -
  - Air-to-surface missiles / CJ-20: added, after row 3: CJ-20 / CHN / IOC 2012 (https://csis-website-prod.s3.amazonaws.com/s3fs-public/publ…)
  - master Air-to-surface missiles row 4 (plaaf_cj-20): ioc blank -> 2012; foc 2016 -> 2014; date_sources 'https://www.uscc.gov/sites/default/files/Lee%20Fu…' -> 'https://csis-website-prod.s3.amazonaws.com/s3fs-public/publication/161013_China…'; date_basis "approximate (source: USAF testimony Jan 2014: 'PL…" -> 'first fielding 2012, an inference: the USCC 2014 Annual Report (quoted in CSIS/…'

### Ruling 3: GBU-75: dated by its first test, 2026 (not yet delivered)

- result applied_lines.tsv: designer_export GBU-75 / GBU-75 USA: designer row under GBU-75 on Air-to-surface missiles / GBU-75 (None/2028 -> 2026/2028, code none); master rows usn_gbu-75_jdam_lr
  - Air-to-surface missiles / GBU-75 row 3 (GBU-75 / (United States) / IOC 2026): IOC blank -> 2026; Confidence 'Medium' -> 'High'; Date basis 'test 2026; FOC = test + 2; US Navy; fir…' -> 'not yet delivered; dated by its first test (1 Apr 2026; sec…'; Sources / notes 'https://theaviationist.com/2026/08/07/g…' -> 'https://www.boeing.com/features/2026/08/jdam-long-range-ent…'
  - master Air-to-surface missiles row 89 (usn_gbu-75_jdam_lr): ioc blank -> 2026; date_sources 'https://theaviationist.com/2026/08/07/gbu-75-jdam…' -> 'https://www.boeing.com/features/2026/08/jdam-long-range-enters-initial-producti…'; date_basis 'test 2026; FOC = test + 2; US Navy; first flight …' -> 'not yet delivered; dated by its first test (1 Apr 2026; second test 3 Apr 2026,…'

### Ruling 4: JL-1: the designer row takes 2024/2026, Medium, CHN, first test 2016; the CHN row merges into it

- result applied_lines.tsv: designer_dates JL-1 / JL-1 CHN: designer row under JL-1 on Air-to-surface missiles / JL-1 (None/2027 -> 2024/2026, code CHN); master rows plaaf_jl-1
  - Air-to-surface missiles / JL-1: removed before row 3: JL-1 / (China) / IOC -
  - Air-to-surface missiles / JL-1: added, after row 3: JL-1 / CHN / IOC 2024 (https://www.iiss.org/online-analysis/military-balance/2025/…)
  - master Air-to-surface missiles row 5 (plaaf_jl-1): first_test blank -> 2016; ioc blank -> 2024; foc 2027 -> 2026; date_sources 'https://www.iiss.org/online-analysis/military-bal…' -> 'https://www.iiss.org/online-analysis/military-balance/2025/09/chinese-triad-a-n…'; date_basis 'announcement 2025; FOC = announcement + 2; PLAAF …' -> 'deployed by Aug 2024 per a DIA assessment; unveiled at the Sept 2025 parade (II…'

### Ruling 5: AS.34 Kormoran and Kormoran 2 move to Germany as designer; Italy's old Kormoran 1 data becomes an ITA row

- correction line 2: split_own 02 / AS.34 / AS.34 Kormoran / ITA: ITA moves from the designer row to a new own row under AS.34 Kormoran (1982/1984); the designer row keeps 1982/1984 with no code
  - Air-to-surface missiles / AS.34: removed before row 3: AS.34 Kormoran / ITA / IOC 1982
  - Air-to-surface missiles / AS.34: added, after row 3: AS.34 Kormoran / (Italy) / IOC 1982 (https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://…)
  - Air-to-surface missiles / AS.34: added, after row 4: AS.34 Kormoran / ITA / IOC 1982 (https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://…)
- correction line 3: move_designer 02 / AS.34 / AS.34 Kormoran / ITA|designer = 'Germany': designer Italy -> Germany: master am_as34 (column B), the designer row and the Glossary designer of AS.34
  - Air-to-surface missiles / AS.34: removed before row 3: AS.34 Kormoran / (Italy) / IOC 1982
  - Air-to-surface missiles / AS.34: added, after row 3: AS.34 Kormoran / (Germany) / IOC 1982 (https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://…)
  - master Air-to-surface missiles row 64 (am_as34): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
  - workbook 02 Glossary row 24 (AS.34): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- correction line 4: move_designer 02 / AS.34 / AS.34 Kormoran 2 / ITA|designer = 'Germany': designer Italy -> Germany: master am_as34_2 (column B), the designer row and the Glossary designer of AS.34
  - Air-to-surface missiles / AS.34: removed before row 6: AS.34 Kormoran 2 / (Italy) / IOC -
  - Air-to-surface missiles / AS.34: added, after row 6: AS.34 Kormoran 2 / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Air-to-surface missiles row 65 (am_as34_2): country 'Italy' -> 'Germany'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- result applied_lines.tsv: designer_dates AS.34 / AS.34 Kormoran 2 DEU: designer row under AS.34 Kormoran 2 on Air-to-surface missiles / AS.34 (None/None -> 1991/1993, code DEU); master rows am_as34_2
  - Air-to-surface missiles / AS.34: removed before row 6: AS.34 Kormoran 2 / (Germany) / IOC -
  - Air-to-surface missiles / AS.34: added, after row 6: AS.34 Kormoran 2 / DEU / IOC 1991 (https://de.wikipedia.org/wiki/AS.34_Kormoran ; https://www.…)
  - master Air-to-surface missiles row 65 (am_as34_2): ioc blank -> 1991; foc blank -> 1993; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://de.wikipedia.org/wiki/AS.34_Kormoran ; https://www.flugzeug-lexikon.de/…'; date_basis 'n/a; Italy never procured Kormoran 2. Italy bough…' -> 'designer is Germany (MBB/Aerospatiale): first of about 140 Kormoran 2 put into …'

### Ruling 6: The rest of r4_01 as researched (AGM-65D-2, AKF-98, AKF-98A, BRM-90A)

- result r4_01.tsv: designer_dates AGM-65 / AGM-65D-2 USA: designer row under AGM-65D-2 on Air-to-surface missiles / AGM-65 (None/None -> 2007/2009, code USA); master rows usaf_agm-65d2
  - Air-to-surface missiles / AGM-65: removed before row 10: AGM-65D-2 / (United States) / IOC -
  - Air-to-surface missiles / AGM-65: added, after row 10: AGM-65D-2 / USA / IOC 2007 (https://ammochiefs.com/wp-content/uploads/2008/04/15th_edit…)
  - master Air-to-surface missiles row 39 (usaf_agm-65d2): ioc blank -> 2007; foc blank -> 2009; date_sources 'http://www.designation-systems.info/dusrm/m-65.ht…' -> 'https://ammochiefs.com/wp-content/uploads/2008/04/15th_edition_dec071.pdf ; htt…'; date_basis 'n/a; US (USAF); D-2 is an upgrade of AGM-65D (fir…' -> 'in service by 2007 (upper bound): AMMO Chiefs Association Dec 2007 newsletter (…'
- result r4_01.tsv: designer_export AKF-98 / AKF-98 CHN: designer row under AKF-98 on Air-to-surface missiles / AKF-98 (None/2024 -> 2022/2024, code none); master rows plaaf_akf-98
  - Air-to-surface missiles / AKF-98 row 3 (AKF-98 / (China) / IOC 2022): IOC blank -> 2022; Date basis 'announcement 2022; FOC = announcement +…' -> 'announcement 2022 (third-tier date; no delivery, service or…'; Sources / notes 'https://www.janes.com/osint-insights/de…' -> 'https://www.defensenews.com/battlefield-tech/2022/11/10/chi…'
  - master Air-to-surface missiles row 3 (plaaf_akf-98): ioc blank -> 2022; date_sources 'https://www.janes.com/osint-insights/defence-news…' -> 'https://www.defensenews.com/battlefield-tech/2022/11/10/china-shows-off-air-lau…'; date_basis 'announcement 2022; FOC = announcement + 2; PLAAF …' -> 'announcement 2022 (third-tier date; no delivery, service or test date published…'
- result r4_01.tsv: designer_export AKF-98 / AKF-98A CHN: designer row under AKF-98A on Air-to-surface missiles / AKF-98 (None/2024 -> 2022/2024, code none); master rows plaaf_akf-98a
  - Air-to-surface missiles / AKF-98 row 6 (AKF-98A / (China) / IOC 2022): IOC blank -> 2022; Date basis 'announcement 2022; FOC = announcement +…' -> 'announcement 2022 (third-tier date; no delivery, service or…'; Sources / notes 'https://www.janes.com/osint-insights/de…' -> 'https://www.janes.com/osint-insights/defence-news/defence/u…'
  - master Air-to-surface missiles row 91 (plaaf_akf-98a): ioc blank -> 2022; date_sources 'https://www.janes.com/osint-insights/defence-news…' -> 'https://www.janes.com/osint-insights/defence-news/defence/update-airshow-china-…'; date_basis 'announcement 2022; FOC = announcement + 2; PLAAF …' -> 'announcement 2022 (third-tier date; no delivery, service or test date published…'
- result r4_01.tsv: designer_export BRM-90 / BRM-90A CHN: designer row under BRM-90A on Air-to-surface missiles / BRM-90 (None/None -> 2012/2014, code none); master rows plaaf_hs-90a
  - Air-to-surface missiles / BRM-90 row 3 (BRM-90A / (China) / IOC 2012): IOC blank -> 2012; FOC blank -> 2014; Date basis 'n/a; confidence low' -> 'announcement 2012 (third-tier date; no delivery or service …'; Sources / notes blank -> 'https://en.wikipedia.org/wiki/Fire_Snake_(rocket) ; https:/…'
  - master Air-to-surface missiles row 112 (plaaf_hs-90a): ioc blank -> 2012; foc blank -> 2014; date_sources blank -> 'https://en.wikipedia.org/wiki/Fire_Snake_(rocket) ; https://news.qq.com/rain/a/…'; date_basis 'n/a; confidence low' -> 'announcement 2012 (third-tier date; no delivery or service date found): the 90 …'

### Ruling 7: Kormoran 1: DEU designer row 1977/1979, first test 1969, local designation Kormoran 1; the ITA row takes r4_02's ITA line

- result r4_02.tsv: designer_dates AS.34 / AS.34 Kormoran DEU: designer row under AS.34 Kormoran on Air-to-surface missiles / AS.34 (1982/1984 -> 1977/1979, code DEU); master rows am_as34
  - Air-to-surface missiles / AS.34: removed before row 3: AS.34 Kormoran / (Germany) / IOC 1982
  - Air-to-surface missiles / AS.34: added, after row 3: AS.34 Kormoran / DEU / IOC 1977 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Air-to-surface missiles row 64 (am_as34): operators 'ITA' -> 'DEU, ITA'; first_test 1970 -> 1969; ioc 1982 -> 1977; foc 1984 -> 1979; date_sources 'https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1081 ; ht…'; date_basis 'first delivery 1982; FOC = IOC + 2; SIPRI registe…' -> 'first delivery 1977: Forecast International says first production rounds delive…'
- correction line 7: set 02 / AS.34 / AS.34 Kormoran / ITA|own first_test: first_test 1970 -> None (page only)
  - Air-to-surface missiles / AS.34 row 4 (AS.34 Kormoran / ITA / IOC 1982): First test 1970 -> blank
- correction line 8: set 02 / AS.34 / AS.34 Kormoran / ITA|own confidence = 'High': confidence 'Medium' -> 'High' (page only)
  - Air-to-surface missiles / AS.34 row 4 (AS.34 Kormoran / ITA / IOC 1982): Confidence 'Medium' -> 'High'
- correction line 9: set 02 / AS.34 / AS.34 Kormoran / ITA|own date_basis = 'first deliveries 1982 (SIPRI: 60 ordered 1980, delivered 1982-83, for…': date_basis 'first delivery 1982; FOC = IOC + 2; SIPRI register: 60 Kormoran-1 ord…' -> 'first deliveries 1982 (SIPRI: 60 ordered 1980, delivered 1982-83, for…' (page only)
  - Air-to-surface missiles / AS.34 row 4 (AS.34 Kormoran / ITA / IOC 1982): Date basis 'first delivery 1982; FOC = IOC + 2; SIP…' -> 'first deliveries 1982 (SIPRI: 60 ordered 1980, delivered 19…'
- correction line 10: set 02 / AS.34 / AS.34 Kormoran / ITA|own sources = 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…': sources 'https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://www.foreca…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…' (page only)
  - Air-to-surface missiles / AS.34 row 4 (AS.34 Kormoran / ITA / IOC 1982): Sources / notes 'https://it.wikipedia.org/wiki/AS.34_Kor…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
- correction line 11: set 02 / AS.34 / AS.34 Kormoran / ITA|own local_designation = 'Kormoran 1': local_designation '' -> 'Kormoran 1' (page only)
  - Air-to-surface missiles / AS.34 row 4 (AS.34 Kormoran / ITA / IOC 1982): Local designation blank -> 'Kormoran 1'
- correction line 12: set 02 / AS.34 / AS.34 Kormoran / DEU|designer local_designation = 'Kormoran 1': local_designation '' -> 'Kormoran 1' (page only)
  - Air-to-surface missiles / AS.34 row 3 (AS.34 Kormoran / DEU / IOC 1977): Local designation blank -> 'Kormoran 1'

### Ruling 8: YJ-1 dated by its first flight (1983); YJ-98 speculative identification; Kh-41 announcement, designer used: no

- result r4_02.tsv: designer_export Kh-41 / Kh-41 RUS: designer row under Kh-41 on Air-to-surface missiles / Kh-41 (None/1994 -> 1992/1994, code none); master rows wp_as-27
  - Air-to-surface missiles / Kh-41 row 3 (Kh-41 / (Soviet Union / Russia) / IOC 1992): IOC blank -> 1992; Confidence 'Medium' -> 'Low'; Date basis 'announcement 1992; FOC = announcement +…' -> 'announcement 1992 (third-tier): air-launched Moskit shown t…'; Sources / notes 'http://oruzhie.info/raketi/266-kh-41-mo…' -> 'https://www.globalsecurity.org/military/world/russia/moskit…'
  - master Air-to-surface missiles row 77 (wp_as-27): ioc blank -> 1992; date_sources 'http://oruzhie.info/raketi/266-kh-41-moskit [ioc,…' -> 'https://www.globalsecurity.org/military/world/russia/moskit.htm ; http://oruzhi…'; date_basis 'announcement 1992; FOC = announcement + 2; Russia…' -> 'announcement 1992 (third-tier): air-launched Moskit shown to CIS leaders Feb 19…'
- result applied_lines.tsv: designer_export YJ-1 / YJ-1 CHN: designer row under YJ-1 on Air-to-surface missiles / YJ-1 (None/1985 -> 1983/1985, code none); master rows pla_yj-1
  - Air-to-surface missiles / YJ-1 row 3 (YJ-1 / (China) / IOC 1983): IOC blank -> 1983; First test 1977 -> 1983; Date basis 'test (never in service) 1983; FOC = tes…' -> 'never fielded; dated by its first test (first flight with t…'; Sources / notes 'https://zh.wikipedia.org/wiki/%E9%B9%B0…' -> 'https://zh.wikipedia.org/wiki/%E9%B9%B0%E5%87%BB%E4%B8%80%E…'
  - master Air-to-surface missiles row 53 (pla_yj-1): first_test 1977 -> 1983; ioc blank -> 1983; date_sources 'https://zh.wikipedia.org/wiki/%E9%B9%B0%E5%87%BB%…' -> 'https://zh.wikipedia.org/wiki/%E9%B9%B0%E5%87%BB%E4%B8%80%E5%8F%B7 (citing 中国飞航…'; date_basis 'test (never in service) 1983; FOC = test + 2; Nev…' -> 'never fielded; dated by its first test (first flight with the CF-08 ramjet, 24 …'
- result applied_lines.tsv: designer_export YJ-98 / YJ-98 CHN: designer row under YJ-98 on Air-to-surface missiles / YJ-98 (None/2024 -> 2022/2024, code none); master rows plaaf_yj-98
  - Air-to-surface missiles / YJ-98 row 3 (YJ-98 / (China) / IOC 2022): IOC blank -> 2022; Date basis 'announcement 2022; FOC = announcement +…' -> 'announcement 2022 (third-tier): the AKF-98A debuted at Airs…'; Sources / notes 'https://www.wikiwand.com/en/articles/AK…' -> 'https://www.janes.com/osint-insights/defence-news/defence/u…'
  - master Air-to-surface missiles row 59 (plaaf_yj-98): ioc blank -> 2022; date_sources 'https://www.wikiwand.com/en/articles/AKF-98 [ioc]…' -> 'https://www.janes.com/osint-insights/defence-news/defence/update-airshow-china-…'; date_basis 'announcement 2022; FOC = announcement + 2; Debute…' -> 'announcement 2022 (third-tier): the AKF-98A debuted at Airshow China (Zhuhai) N…'

### Ruling 9: The rest of r4_02 as researched (KD-63B, KD-63C, LD-8A, Rb 04D, YJ-15, YJ-83KH)

- result r4_02.tsv: designer_dates KD-63 / KD-63B CHN: designer row under KD-63B on Air-to-surface missiles / KD-63 (None/2015 -> 2013/2015, code CHN); master rows plaaf_kd-63b
  - Air-to-surface missiles / KD-63: removed before row 5: KD-63B / (China) / IOC -
  - Air-to-surface missiles / KD-63: added, after row 5: KD-63B / CHN / IOC 2013 (https://chinese-military-aviation.blogspot.com/p/missiles-i…)
  - master Air-to-surface missiles row 51 (plaaf_kd-63b): ioc blank -> 2013; date_sources 'https://chinese-military-aviation.blogspot.com/p/…' -> 'https://chinese-military-aviation.blogspot.com/p/missiles-ii.html ; http://mil.…'; date_basis "approximate (source: 'first observed Feb 2013'; b…" -> "in service by 2013 (upper bound): blog reported Feb 2013 that KD-63B 'has enter…"
- result r4_02.tsv: designer_dates KD-63 / KD-63C CHN: designer row under KD-63C on Air-to-surface missiles / KD-63 (None/2026 -> 2024/2026, code CHN); master rows plaaf_kd-63c
  - Air-to-surface missiles / KD-63: removed before row 8: KD-63C / (China) / IOC -
  - Air-to-surface missiles / KD-63: added, after row 8: KD-63C / CHN / IOC 2024 (https://chinese-military-aviation.blogspot.com/p/missiles-i…)
  - master Air-to-surface missiles row 26 (plaaf_kd-63c): operators blank -> 'CHN'; ioc blank -> 2024; date_sources 'https://chinese-military-aviation.blogspot.com/p/…' -> 'https://chinese-military-aviation.blogspot.com/p/missiles-ii.html'; date_basis 'announcement 2024; FOC = announcement + 2; PLAAF …' -> 'in service by 2024 (upper bound): blog says an April 2024 video suggested the n…'
- result r4_02.tsv: designer_export LD-8 / LD-8A CHN: designer row under LD-8A on Air-to-surface missiles / LD-8 (None/2026 -> 2024/2026, code none); master rows plaaf_ld-8a, plaaf_ld-8a_s; the master note of plaaf_ld-8a, plaaf_ld-8a_s stays under the page sources
  - Air-to-surface missiles / LD-8 row 3 (LD-8A / (China) / IOC 2024): IOC blank -> 2024; Date basis 'announcement 2024; FOC = announcement +…' -> 'announcement 2024 (third-tier): first unveiled at Zhuhai Ai…'; Sources / notes 'https://news.qq.com/rain/a/20241112A00D…' -> 'https://theaviationist.com/2026/03/19/china-j-16d-ew-jet-pl…'
  - master Air-to-surface missiles row 92 (plaaf_ld-8a, plaaf_ld-8a_s): ioc blank -> 2024; date_sources 'https://news.qq.com/rain/a/20241112A00D1U00 [ioc]…' -> 'https://theaviationist.com/2026/03/19/china-j-16d-ew-jet-pl-15-aam ; https://ne…'; date_basis 'announcement 2024; FOC = announcement + 2; Domest…' -> 'announcement 2024 (third-tier): first unveiled at Zhuhai Airshow Nov 2024; Marc…'
- result r4_02.tsv: designer_dates RB 04 / RB 04D SWE: designer row under RB 04D on Air-to-surface missiles / RB 04 (None/1969 -> 1969/1971, code SWE); master rows swe_rb04d
  - Air-to-surface missiles / RB 04: removed before row 5: RB 04D / (Sweden) / IOC -
  - Air-to-surface missiles / RB 04: added, after row 5: RB 04D / SWE / IOC 1969 (https://robotmuseum.se/robotar/rb-04d/ ; https://sv.wikiped…)
  - master Air-to-surface missiles row 79 (swe_rb04d): ioc blank -> 1969; foc 1969 -> 1971; date_sources 'https://robotmuseum.se/robotar/rb-04d/ [ioc] http…' -> 'https://robotmuseum.se/robotar/rb-04d/ ; https://sv.wikipedia.org/wiki/Robot_04…'; date_basis "approximate (source: 'I slutet av 1960-talet infö…" -> 'in service by 1969 (upper bound): Rb 04C missiles upgraded with new KR 16D2 mot…'
- result r4_02.tsv: designer_dates YJ-15 / YJ-15 CHN: designer row under YJ-15 on Air-to-surface missiles / YJ-15 (None/2027 -> 2025/2027, code CHN); master rows plan_yj-15
  - Air-to-surface missiles / YJ-15: removed before row 3: YJ-15 / (China) / IOC -
  - Air-to-surface missiles / YJ-15: added, after row 3: YJ-15 / CHN / IOC 2025 (https://www.globaltimes.cn/page/202509/1342509.shtml ; http…)
  - master Air-to-surface missiles row 55 (plan_yj-15): ioc blank -> 2025; date_sources 'https://www.news.cn/politics/20250903/407e8fafa79…' -> 'https://www.globaltimes.cn/page/202509/1342509.shtml ; https://theaviationist.c…'; date_basis 'announcement 2025; FOC = announcement + 2; PLAN/P…' -> 'in service by 2025 (upper bound): first seen Aug 2025 parade rehearsal and show…'
- result r4_02.tsv: designer_dates YJ-83 / YJ-83KH CHN: designer row under YJ-83KH on Air-to-surface missiles / YJ-83 (None/2012 -> 2017/2019, code CHN); master rows plan_yj-83kh
  - Air-to-surface missiles / YJ-83: removed before row 3: YJ-83KH / (China) / IOC -
  - Air-to-surface missiles / YJ-83: added, after row 3: YJ-83KH / CHN / IOC 2017 (http://chinese-military-aviation.blogspot.com/p/missiles-ii…)
  - master Air-to-surface missiles row 28 (plan_yj-83kh): ioc blank -> 2017; foc 2012 -> 2019; date_sources 'https://www.defensemedianetwork.com/stories/china…' -> 'http://chinese-military-aviation.blogspot.com/p/missiles-iii.html ; http://mil.…'; date_basis 'announcement 2010; FOC = announcement + 2; Domest…' -> 'in service by 2017 (upper bound): blog says an April 2017 image shows YJ-83KH i…'

### Ruling 10: Sonobuoy rows keep their sourced FOC where a line only derives one (SSQ-2B, SSQ-41A)

- result r4_03.tsv: designer_dates SSQ-41 / AN/SSQ-41A USA: designer row under AN/SSQ-41A on Sonobuoys / SSQ-41 (None/1973 -> 1971/1973, code USA); master rows alm_ssq-41a; FOC 1973 kept (sourced; the line only derives one)
  - Sonobuoys / SSQ-41: removed before row 6: AN/SSQ-41A / (United States) / IOC -
  - Sonobuoys / SSQ-41: added, after row 6: AN/SSQ-41A / USA / IOC 1971 (https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20S…)
  - master Sonobuoys row 102 (alm_ssq-41a): ioc blank -> 1971; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20SONOBUOY.pdf ; Milita…'; date_basis 'sonobuoy research: SSQ-41A (research sheet Sonobu…' -> 'in service by 1971 (upper bound): Military Specification Sonobuoy AN/SSQ-41A MI…'
- result applied_lines.tsv: designer_dates SSQ-2 / AN/SSQ-2B USA: designer row under AN/SSQ-2B on Sonobuoys / SSQ-2 (None/1956 -> 1951/1956, code USA); master rows alm_ssq-2; FOC 1956 kept (sourced; the line only derives one)
  - Sonobuoys / SSQ-2: removed before row 3: AN/SSQ-2B / (United States) / IOC -
  - Sonobuoys / SSQ-2: added, after row 3: AN/SSQ-2B / USA / IOC 1951 (http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; https://navair…)
  - master Sonobuoys row 87 (alm_ssq-2): ioc blank -> 1951; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; https://navairdevcen.org/PDF/THE%2…'; date_basis 'sonobuoy research: SSQ-2B (research sheet Sonobuo…' -> 'in service by 1951 (upper bound): Royal Canadian Navy manual for SSQ-2B transmi…'

### Ruling 11: No line for HQS-7/8/9 or the SKF series; both queued

- No line is tagged with this number; see its title.

### Ruling 12: Dropped: IOC upper bounds later than the sourced FOC (SSQ-75, SSQ-904) and family-level SSQ-50A

- No line is tagged with this number; see its title.

### Ruling 13: SSQ-48 and SSQ-926: IOC only; their FOC stays (ruling 10)

- result r4_04.tsv: designer_dates SSQ-48 / AN/SSQ-48 USA: designer row under AN/SSQ-48 on Sonobuoys / SSQ-48 (None/1967 -> 1965/1967, code USA); master rows alm_ssq-48; FOC 1967 kept (sourced; the line gives none)
  - Sonobuoys / SSQ-48: removed before row 3: AN/SSQ-48 / (United States) / IOC -
  - Sonobuoys / SSQ-48: added, after row 3: AN/SSQ-48 / USA / IOC 1965 (https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20S…)
  - master Sonobuoys row 105 (alm_ssq-48): ioc blank -> 1965; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20SONOBUOY.pdf (Holler,…'; date_basis 'sonobuoy research: SSQ-48 (research sheet Sonobuo…' -> 'in service by 1965 (upper bound): US Navy operating handbook NAVWEPS 16-30SSQ25…'
- result r4_04.tsv: designer_dates SSQ-926 / SSQ-926 GBR: designer row under SSQ-926 on Sonobuoys / SSQ-926 (None/2021 -> 2021/2021, code GBR); master rows alm_ssq-926; FOC 2021 kept (sourced; the line gives none)
  - Sonobuoys / SSQ-926: removed before row 3: SSQ-926 / (United Kingdom) / IOC -
  - Sonobuoys / SSQ-926: added, after row 3: SSQ-926 / GBR / IOC 2021 (https://www.cobhamultra.com/media/2566/ul6_9659-sonobuoy-re…)
  - master Sonobuoys row 35 (alm_ssq-926): operators blank -> 'GBR'; ioc blank -> 2021; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'https://www.cobhamultra.com/media/2566/ul6_9659-sonobuoy-ref-card-issue-2021.pd…'; date_basis 'sonobuoy research: SSQ-926 (research sheet Sonobu…' -> 'in service by 2021 (upper bound): Ultra Electronics Sonobuoy Reference Guide is…'
  - workbook 07 Glossary row 50 (SSQ-926): Operators (E) adds GBR (master Glossary: the same in D)

### Ruling 14: psrak m/49B and hpsrak m/49B dropped (airframe-tied bound); they stay undated

- No line is tagged with this number; see its title.

### Ruling 15: R-37, AIM-424 and ATASK dated by their first tests, designer used: no

- result applied_lines.tsv: designer_export AIM-424 / AIM-424 USA: designer row under AIM-424 on Air-to-air missiles / AIM-424 (None/2028 -> 2026/2028, code none); master rows usn_aim-424
  - Air-to-air missiles / AIM-424 row 3 (AIM-424 / (United States) / IOC 2026): IOC blank -> 2026; Confidence 'Low' -> 'Medium'; Date basis 'test (never in service) 2026; FOC = tes…' -> 'not yet in service; dated by its first test (a Navy photo t…'; Sources / notes 'https://warsight.com/2026/09/03/a-look-…' -> 'https://www.navy.mil/Resources/Fact-Files/Display-FactFiles…'
  - master Air-to-air missiles row 97 (usn_aim-424): ioc blank -> 2026; date_sources 'https://warsight.com/2026/09/03/a-look-at-the-aim…' -> 'https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/4580867/aim…'; date_basis 'test (never in service) 2026; FOC = test + 2; US …' -> 'not yet in service; dated by its first test (a Navy photo taken April 2026 show…'
- result applied_lines.tsv: designer_export ATASK / ATASK GBR: designer row under ATASK on Air-to-air missiles / ATASK (None/1999 -> 1998/2000, code none); master rows rn_starstreak_air
  - Air-to-air missiles / ATASK row 3 (ATASK / (United Kingdom) / IOC 1998): IOC blank -> 1998; FOC 1999 -> 2000; First test 1997 -> 1998; Confidence 'Low' -> 'Medium'; Date basis 'test (never in service) 1997; FOC = tes…' -> 'never fielded; dated by its first test (Nov 1998: ATASK pha…'; Sources / notes 'http://ukarmedforcescommentary.blogspot…' -> 'https://www.army-technology.com/projects/starstreak/ ; http…'
  - master Air-to-air missiles row 102 (rn_starstreak_air): first_test 1997 -> 1998; ioc blank -> 1998; foc 1999 -> 2000; date_sources 'http://ukarmedforcescommentary.blogspot.com/2011/…' -> 'https://www.army-technology.com/projects/starstreak/ ; https://www.sae.org/pape…'; date_basis 'test (never in service) 1997; FOC = test + 2; Tes…' -> 'never fielded; dated by its first test (Nov 1998: ATASK phase 1 fired six Stars…'
- result applied_lines.tsv: designer_export R-37 / R-37 SUN: designer row under R-37 on Air-to-air missiles / R-37 (None/1990 -> 1988/1990, code none); master rows wp_aa-13
  - Air-to-air missiles / R-37 row 3 (R-37 / (Soviet Union / Russia) / IOC 1988): IOC blank -> 1988; Date basis 'test (never in service) 1988; FOC = tes…' -> 'never fielded; dated by its first test (K-37 trials began 1…'; Sources / notes 'https://missilery.info/missile/r37 [fir…' -> 'https://www.testpilot.ru/russia/vympel/r/37/r37.htm ; https…'
  - master Air-to-air missiles row 83 (wp_aa-13): ioc blank -> 1988; date_sources 'https://missilery.info/missile/r37 [first_test,io…' -> 'https://www.testpilot.ru/russia/vympel/r/37/r37.htm ; https://missilery.info/mi…'; date_basis 'test (never in service) 1988; FOC = test + 2; USS…' -> 'never fielded; dated by its first test (K-37 trials began 1988 with 10 ballisti…'

### Ruling 16: The rest of r4_05 as researched (AIM-7E-4, AIM-92, Derby, PL-12A, 90-1 FFAR)

- result r4_05.tsv: designer_dates AIM-7 / AIM-7E-4 USA: designer row under AIM-7E-4 on Air-to-air missiles / AIM-7 (None/None -> 1975/1977, code USA); master rows usn_aim-7e4
  - Air-to-air missiles / AIM-7: removed before row 26: AIM-7E-4 / (United States) / IOC -
  - Air-to-air missiles / AIM-7: added, after row 26: AIM-7E-4 / USA / IOC 1975 (https://www.history.navy.mil/content/dam/nhhc/research/arch…)
  - master Air-to-air missiles row 71 (usn_aim-7e4): ioc blank -> 1975; foc blank -> 1977; date_sources 'https://www.history.navy.mil/content/dam/nhhc/res…' -> 'https://www.history.navy.mil/content/dam/nhhc/research/archives/command-operati…'; date_basis 'n/a; US Navy F-14A Sparrow variant for AWG-9; F-1…' -> 'in service by 1975 (upper bound): VF-14 command history for 1975 reports an AIM…'
- result r4_05.tsv: designer_dates AIM-92 / AIM-92 USA: designer row under AIM-92 on Air-to-air missiles / AIM-92 (None/1992 -> 1987/1990, code USA); master rows usa_aim-92; first test 1981 kept (the line gives none)
  - Air-to-air missiles / AIM-92: removed before row 3: AIM-92 / (United States) / IOC -
  - Air-to-air missiles / AIM-92: added, after row 3: AIM-92 / USA / IOC 1987 (https://armyaviationmagazine.com/images/archive/backissues/…)
  - master Air-to-air missiles row 35 (usa_aim-92): ioc blank -> 1987; foc 1992 -> 1990; date_sources 'https://www.globalsecurity.org/military/systems/g…' -> 'https://armyaviationmagazine.com/images/archive/backissues/1990/90_02.pdf ; htt…'; date_basis "approximate (source: '66 OH-58C Army scout helico…" -> 'first fielding Dec 1987: armed OH-58D with ATAS fielded at Ft. Bragg (Operation…'
- result r4_05.tsv: designer_dates PL-12 / PL-12A CHN: designer row under PL-12A on Air-to-air missiles / PL-12 (None/2018 -> 2016/2018, code CHN); master rows plaaf_pl-12a
  - Air-to-air missiles / PL-12: removed before row 5: PL-12A / (China) / IOC -
  - Air-to-air missiles / PL-12: added, after row 5: PL-12A / CHN / IOC 2016 (https://www.iiss.org/globalassets/media-library---content--…)
  - master Air-to-air missiles row 79 (plaaf_pl-12a): ioc blank -> 2016; date_sources 'https://iiss.org/globalassets/media-library---con…' -> 'https://www.iiss.org/globalassets/media-library---content--migration/files/publ…'; date_basis "approximate (source: 'In-service date 2007 (PL-12…" -> 'approximate: IISS says PL-12A (CH-AA-7B) was probably introduced into the inven…'
- result applied_lines.tsv: designer_dates Derby / Derby ISR: designer row under Derby on Air-to-air missiles / Derby (None/1993 -> 2002/2004, code ISR); master rows is_derby
  - Air-to-air missiles / Derby: removed before row 3: Derby / (Israel) / IOC -
  - Air-to-air missiles / Derby: added, after row 3: Derby / ISR / IOC 2002 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
  - master Air-to-air missiles row 82 (is_derby): ioc blank -> 2002; foc 1993 -> 2004; date_sources 'https://www.flightglobal.com/rafael-unveils-open-…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'; date_basis "approximate (source: 'has been in service for 10 …" -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre III deliv…'
- result applied_lines.tsv: designer_dates 90-1 FFAR / 90-1 FFAR CHN: designer row under 90-1 FFAR on Rockets / 90-1 FFAR (None/None -> 2002/2004, code CHN); master rows plaaf_90-ⅰ_rocket
  - Rockets / 90-1 FFAR: removed before row 3: 90-1 FFAR / (China) / IOC -
  - Rockets / 90-1 FFAR: added, after row 3: 90-1 FFAR / CHN / IOC 2002 (http://news.sina.com.cn/c/2002-12-23/1156850247.shtml ; htt…)
  - master Rockets row 7 (plaaf_90-ⅰ_rocket): operators blank -> 'CHN'; ioc blank -> 2002; foc blank -> 2004; date_sources 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka…' -> 'http://news.sina.com.cn/c/2002-12-23/1156850247.shtml ; https://www.xairforces.…'; date_basis "n/a; Chinese-made; the PLA aviation's standard ro…" -> 'in service by 2002 (upper bound, a loose one: probably in use well before 2002;…'
  - workbook 04 Glossary row 7 (90-1 FFAR): Operators (E) adds CHN (master Glossary: the same in D)

### Ruling 17: A.244/S: 1982/1984, Medium, designer used: no (Nigeria's first A244S delivery); no ITA, no NGA row

- result applied_lines.tsv: designer_export A.244 / A.244/S ITA: designer row under A.244/S on Torpedoes / A.244 (None/None -> 1982/1984, code none); master rows mm_a244s_air, it_a-244s_air; first test 1975 kept (the line gives none); the master note of mm_a244s_air, it_a-244s_air stays under the page sources
  - Torpedoes / A.244 row 5 (A.244/S / (Italy) / IOC 1982): IOC blank -> 1982; FOC blank -> 1984; Confidence 'Low' -> 'Medium'; Date basis 'n/a; Italian ship/helicopter lists say …' -> 'first delivery to anyone 1982 (SIPRI: Nigeria A244S version…'; Sources / notes 'http://www.airwar.ru/weapon/at/a244.htm…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
  - master Torpedoes row 22 (mm_a244s_air, it_a-244s_air): ioc blank -> 1982; foc blank -> 1984; date_sources 'http://www.airwar.ru/weapon/at/a244.html [nation_…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; http:/…'; date_basis "n/a; Italian ship/helicopter lists say only 'A244…" -> 'first delivery to anyone 1982 (SIPRI: Nigeria A244S version for Lynx ASW helico…'

### Ruling 18: US chaff: RR-144 1991/1993, Low, and the page heading becomes RR-144; Yu-12: IOC 2026 (its FOC: ruling 27)

- result r4_06.tsv: designer_dates Chaff (United States) / Chaff USA: designer row under Chaff on Countermeasures / Chaff (United States) (None/None -> 1991/1993, code USA); master rows usn_rr144_chaff
  - Countermeasures / Chaff (United States): removed before row 3: Chaff / (United States) / IOC -
  - Countermeasures / Chaff (United States): added, after row 3: Chaff / USA / IOC 1991 (https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.g…)
  - master Countermeasures row 6 (usn_rr144_chaff): ioc blank -> 1991; foc blank -> 1993; date_sources 'https://www.globalsecurity.org/military/library/p…' -> 'https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.globalsecurity.org/mi…'; date_basis 'n/a; US Navy aircraft chaff cartridge for AN/ALE-…' -> 'in service by 1991 (upper bound): GAO NSIAD-98-219 Table II.2 reports 34,593 RR…'
- correction line 13: rename_heading 09 / Chaff (United States) / Chaff /  = 'RR-144': heading 'Chaff' -> 'RR-144' on Countermeasures / Chaff (United States) (3 rows) and in its Glossary Designations; the master keeps its name
  - Countermeasures / Chaff (United States): removed before row 2: heading **Chaff**
  - Countermeasures / Chaff (United States): removed before row 3: Chaff / USA / IOC 1991
  - Countermeasures / Chaff (United States): removed before row 4: Chaff / USA / IOC -
  - Countermeasures / Chaff (United States): added, after row 2: heading **RR-144**
  - Countermeasures / Chaff (United States): added, after row 3: RR-144 / USA / IOC 1991 (https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.g…)
  - Countermeasures / Chaff (United States): added, after row 4: RR-144 / USA / IOC - (https://www.globalsecurity.org/military/library/policy/navy…)
  - workbook 09 Glossary row 4 (Chaff (United States)): Designations (D) 'Chaff' -> 'RR-144'

### Ruling 19: France AIM-9B: 1965/1967, Low (Mirage IIIC of EC 2/2 in 1965)

- correction line 14: set 01 / AIM-9 / AIM-9B / FRA ioc = '1965': ioc 1966 -> 1965 (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1965): IOC 1966 -> 1965
- correction line 15: set 01 / AIM-9 / AIM-9B / FRA foc = '1967': foc 1968 -> 1967 (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1965): FOC 1968 -> 1967
- correction line 16: set 01 / AIM-9 / AIM-9B / FRA date_basis = 'in service by 1965 (upper bound): French Air Force Mirage IIIC (EC 2/…': date_basis "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-9E: Aerona…" -> 'in service by 1965 (upper bound): French Air Force Mirage IIIC (EC 2/…' (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1965): Date basis "France's actual variant is AIM-9B (Side…" -> 'in service by 1965 (upper bound): French Air Force Mirage I…'
- correction line 17: set 01 / AIM-9 / AIM-9B / FRA sources = 'https://www.traditions-air.fr/texte/documents_pdf/ect_2-2_Cote_dor.pd…': sources 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; https://en.wi…' -> 'https://www.traditions-air.fr/texte/documents_pdf/ect_2-2_Cote_dor.pd…' (page only)
  - Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1965): Sources / notes 'http://www.ffaa.net/aircraft/crusader/c…' -> 'https://www.traditions-air.fr/texte/documents_pdf/ect_2-2_C…'

### Ruling 20: LS-6 500kg (ER): Serbia's row 2026/2028, Low (by size class only); the ER designer row stays pending

- correction line 18: set 03 / LS-6 / LS-6 500kg (ER) / SRB ioc = '2026': ioc None -> 2026 (page only)
  - Bombs / LS-6 row 5 (LS-6 500kg (ER) / SRB / IOC 2026): IOC blank -> 2026
- correction line 19: set 03 / LS-6 / LS-6 500kg (ER) / SRB foc = '2028': foc None -> 2028 (page only)
  - Bombs / LS-6 row 5 (LS-6 500kg (ER) / SRB / IOC 2026): FOC blank -> 2028
- correction line 20: set 03 / LS-6 / LS-6 500kg (ER) / SRB date_basis = 'in service by 2026 (upper bound): the LS-6-500 was first photographed…': date_basis 'LS-6 photographed on Serbian MiG-29 March 2026; source says likely 50…' -> 'in service by 2026 (upper bound): the LS-6-500 was first photographed…' (page only)
  - Bombs / LS-6 row 5 (LS-6 500kg (ER) / SRB / IOC 2026): Date basis 'LS-6 photographed on Serbian MiG-29 Mar…' -> 'in service by 2026 (upper bound): the LS-6-500 was first ph…'
- correction line 21: set 03 / LS-6 / LS-6 500kg (ER) / SRB sources = 'https://tangosix.rs/2026/11/03/srpski-mig-ovi-29-prikazali-i-nove-kin…': sources 'https://militarnyi.com/en/news/serbian-mig-29s-chinese-ls-6-guided-bo…' -> 'https://tangosix.rs/2026/11/03/srpski-mig-ovi-29-prikazali-i-nove-kin…' (page only)
  - Bombs / LS-6 row 5 (LS-6 500kg (ER) / SRB / IOC 2026): Sources / notes 'https://militarnyi.com/en/news/serbian-…' -> 'https://tangosix.rs/2026/11/03/srpski-mig-ovi-29-prikazali-…'
- correction line 22: set 03 / LS-6 / LS-6 500kg (ER) / SRB local_designation = 'LS-6-500': local_designation '' -> 'LS-6-500' (page only)
  - Bombs / LS-6 row 5 (LS-6 500kg (ER) / SRB / IOC 2026): Local designation blank -> 'LS-6-500'

### Ruling 21: AIM-9P-4: 1986/1988, Low; designer use not established, so the USA code stays

- result applied_lines.tsv: designer_dates AIM-9 / AIM-9P-4 USA: designer row under AIM-9P-4 on Air-to-air missiles / AIM-9 (1986/1988 -> 1986/1988, code USA); master rows usaf_aim-9p-4
  - Air-to-air missiles / AIM-9 row 154 (AIM-9P-4 / USA / IOC 1986): Confidence 'Medium' -> 'Low'; Date basis 'first delivery 1986 (SIPRI register: Eg…' -> 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 and AIM-9P…'; Sources / notes 'https://armstransfers.sipri.org/ArmsTra…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
  - master Air-to-air missiles row 46 (usaf_aim-9p-4): date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'; date_basis "first delivery 1986 (SIPRI register: Egypt's 5,00…" -> 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 and AIM-9P4 ordered 1984, deli…'

### Ruling 22: AIM-9S: 1993/1995, Medium; export only, designer used: no (USA off the designer row and G)

- result applied_lines.tsv: designer_export AIM-9 / AIM-9S USA: designer row under AIM-9S on Air-to-air missiles / AIM-9 (1993/1995 -> 1993/1995, code none); master rows usn_aim-9s
  - Air-to-air missiles / AIM-9: removed before row 160: AIM-9S / USA / IOC 1993
  - Air-to-air missiles / AIM-9: added, after row 160: AIM-9S / (United States) / IOC 1993 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
  - master Air-to-air missiles row 48 (usn_aim-9s): operators 'ISR, KOR, MYS, SGP, TUR, TWN, USA' -> 'ISR, KOR, MYS, SGP, TUR, TWN'; date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; http:/…'; date_basis "first delivery 1993 (SIPRI register: Turkey's 310…" -> 'first delivery 1993 (SIPRI: Turkey, 310 AIM-9S, sale announced Jan 1990, delive…'

### Ruling 23: Aspide Mk. 1A: ITA 1988/1990; China's row 1990/1992, Medium (clears the last early IOC)

- result applied_lines.tsv: designer_dates Aspide / Aspide Mk. 1A ITA: designer row under Aspide Mk. 1A on Air-to-air missiles / Aspide (1988/1990 -> 1988/1990, code ITA); master rows am_aspide_1_air
  - Air-to-air missiles / Aspide row 3 (Aspide Mk. 1A / ITA / IOC 1988): Date basis 'designer used: yes; Italian Air Force o…' -> "first delivery 1988: the Italian Air Force's Aspide 1A ente…"; Sources / notes 'https://www.aircraftinformation.info/JB…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR1…'
  - master Air-to-air missiles row 57 (am_aspide_1_air): date_sources 'https://www.aircraftinformation.info/JB_AIF/usaf_…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR11.pdf ; https://news…'; date_basis 'designer used: yes; Italian Air Force own use: As…' -> "first delivery 1988: the Italian Air Force's Aspide 1A entered service with the…"
- correction line 23: set 01 / Aspide / Aspide Mk. 1A / CHN ioc = '1990': ioc 1987 -> 1990 (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): IOC 1987 -> 1990
- correction line 24: set 01 / Aspide / Aspide Mk. 1A / CHN foc = '1992': foc 1989 -> 1992 (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): FOC 1989 -> 1992
- correction line 25: set 01 / Aspide / Aspide Mk. 1A / CHN confidence = 'Medium': confidence 'Low' -> 'Medium' (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): Confidence 'Low' -> 'Medium'
- correction line 26: set 01 / Aspide / Aspide Mk. 1A / CHN date_basis = 'agreement Sep 1988; first 25 missiles delivered Aug 1990; SIPRI resea…': date_basis 'China got air-launched semi-active Aspide Mk 1 (the 1A version; Chine…' -> 'agreement Sep 1988; first 25 missiles delivered Aug 1990; SIPRI resea…' (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): Date basis 'China got air-launched semi-active Aspi…' -> 'agreement Sep 1988; first 25 missiles delivered Aug 1990; S…'
- correction line 27: set 01 / Aspide / Aspide Mk. 1A / CHN sources = 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR11.pdf ; ht…': sources 'hidden sheet, from Air-to-air missiles row 104; https://en.wikipedia.…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR11.pdf ; ht…' (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR1…'

### Ruling 24: JSM and JSM LAND move to Norway as designer: NOR 2025/2027, High; USA off until a US delivery is confirmed

- correction line 5: move_designer 02 / JSM / JSM / USA|designer = 'Norway': designer United States -> Norway: master usn_jsm (column B), the designer row and the Glossary designer of JSM; USA out of master G of usn_jsm
  - Air-to-surface missiles / JSM: removed before row 3: JSM / USA / IOC 2026
  - Air-to-surface missiles / JSM: added, after row 3: JSM / (Norway) / IOC 2026 (https://www.kongsberg.com/news/news-archive/2024/kongsberg-…)
  - master Air-to-surface missiles row 45 (usn_jsm): country 'United States' -> 'Norway'; operators 'NOR, USA' -> 'NOR'; notes: appends 'Moved to Norway 2026-12-14: the designer is Norway, not United States (owner, Dec 2026).'
  - workbook 02 Glossary row 36 (JSM): Designer country (B) 'United States' -> 'Norway' (master Glossary: the same in C)
- correction line 6: move_designer 02 / JSM / JSM LAND / USA|designer = 'Norway': designer United States -> Norway: master usn_jsm_land (column B), the designer row and the Glossary designer of JSM; USA out of master G of usn_jsm_land
  - Air-to-surface missiles / JSM: removed before row 6: JSM LAND / USA / IOC 2026
  - Air-to-surface missiles / JSM: added, after row 6: JSM LAND / (Norway) / IOC 2026 (https://www.kongsberg.com/newsroom/news-archive/2024/kongsb…)
  - master Air-to-surface missiles row 46 (usn_jsm_land): country 'United States' -> 'Norway'; operators 'USA' -> blank; notes: appends 'Moved to Norway 2026-12-14: the designer is Norway, not United States (owner, Dec 2026).'
  - workbook 02 Glossary row 36 (JSM): Operators (E) removes USA (master Glossary: the same in D)
- result applied_lines.tsv: designer_dates JSM / JSM NOR: designer row under JSM on Air-to-surface missiles / JSM (2026/2028 -> 2025/2027, code NOR); master rows usn_jsm
  - Air-to-surface missiles / JSM: removed before row 3: JSM / (Norway) / IOC 2026
  - Air-to-surface missiles / JSM: added, after row 3: JSM / NOR / IOC 2025 (https://www.regjeringen.no/no/aktuelt/viste-fram-norges-for…)
  - master Air-to-surface missiles row 45 (usn_jsm): ioc 2026 -> 2025; foc 2028 -> 2027; date_sources 'https://www.kongsberg.com/news/news-archive/2024/…' -> 'https://www.regjeringen.no/no/aktuelt/viste-fram-norges-forste-nye-supermissil-…'; date_basis 'projected 2026; FOC = projected + 2; Imported fro…' -> 'first delivery 28 Apr 2025 (the first JSM handed to the Royal Norwegian Air For…'
- result applied_lines.tsv: designer_dates JSM / JSM LAND NOR: designer row under JSM LAND on Air-to-surface missiles / JSM (2026/2028 -> 2025/2027, code NOR); master rows usn_jsm_land; first test 2011 kept (the line gives none)
  - Air-to-surface missiles / JSM: removed before row 6: JSM LAND / (Norway) / IOC 2026
  - Air-to-surface missiles / JSM: added, after row 6: JSM LAND / NOR / IOC 2025 (https://www.regjeringen.no/no/aktuelt/viste-fram-norges-for…)
  - master Air-to-surface missiles row 46 (usn_jsm_land): operators blank -> 'NOR'; ioc 2026 -> 2025; foc 2028 -> 2027; date_sources 'https://www.kongsberg.com/newsroom/news-archive/2…' -> 'https://www.regjeringen.no/no/aktuelt/viste-fram-norges-forste-nye-supermissil-…'; date_basis 'projected 2026; FOC = projected + 2; US buyer is …' -> 'first delivery 28 Apr 2025 (the first JSM handed to the Royal Norwegian Air For…'

### Ruling 25: Kh-31M = Kh-31AD: RUS 2015/2017, Low; Algeria's 2007 row moves to Kh-31 (variant not stated)

- result applied_lines.tsv: designer_dates Kh-31 / Kh-31M RUS: designer row under Kh-31M on Air-to-surface missiles / Kh-31 (2007/2009 -> 2015/2017, code RUS); master rows none
  - Air-to-surface missiles / Kh-31 row 5 (Kh-31M / RUS / IOC 2015): IOC 2007 -> 2015; FOC 2009 -> 2017; Confidence 'Medium' -> 'Low'; Date basis 'first delivery 2007 (Algeria, SIPRI lis…' -> 'Kh-31M = Kh-31AD: series production from 2013; delivered to…'; Sources / notes 'SIPRI trade register (local file c27b6a…' -> 'https://tass.ru/armiya-i-opk/3849938 ; https://www.interfax…'
- correction line 28: move_row 02 / Kh-31 / Kh-31M / DZA = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
  - Air-to-surface missiles / Kh-31: removed before row 6: Kh-31M / DZA / IOC 2007
  - Air-to-surface missiles / Kh-31: added, after row 10: Kh-31 (variant not stated) / DZA / IOC 2007 (SIPRI Arms Transfers Database: Kh-31M from Russia)

### Ruling 26: Alternate names in column D of the designer rows (r4_08); GB-3 and GB-250 note they are the same bomb

- result r4_08.tsv: check BBM2 / BBM2 CHN: Local designation (D) of the designer row under BBM2 on Bombs / BBM2: 'blank' -> 'CS/BBM2 (YL-14)' (page only)
  - Bombs / BBM2 row 3 (BBM2 / (China) / IOC 2016): Local designation blank -> 'CS/BBM2 (YL-14)'
- result r4_08.tsv: check GB-1000 / GB-1000 CHN: Local designation (D) of the designer row under GB-1000 on Bombs / GB-1000: 'blank' -> 'TG1000 / GB5' (page only)
  - Bombs / GB-1000 row 3 (GB-1000 / (China) / IOC 2012): Local designation blank -> 'TG1000 / GB5'
- result r4_08.tsv: check GB-250 / GB-250 CHN: Local designation (D) of the designer row under GB-250 on Bombs / GB-250: 'blank' -> 'TG250 / GB3' (page only)
  - Bombs / GB-250 row 3 (GB-250 / (China) / IOC 2012): Local designation blank -> 'TG250 / GB3'
- result r4_08.tsv: check GB-3 / GB-3 CHN: Local designation (D) of the designer row under GB-3 on Bombs / GB-3: 'blank' -> 'TG250 / GB250' (page only)
  - Bombs / GB-3 row 3 (GB-3 / (China) / IOC 2012): Local designation blank -> 'TG250 / GB250'
- result r4_08.tsv: check OFAB-250 / OFAB-250-270 SUN: Local designation (D) of the designer row under OFAB-250-270 on Bombs / OFAB-250: 'blank' -> 'ОФАБ-250-270' (page only)
  - Bombs / OFAB-250 row 3 (OFAB-250-270 / SUN / IOC 1959): Local designation blank -> 'ОФАБ-250-270'
- result r4_08.tsv: check RBK-250 / RBK-250 SUN: Local designation (D) of the designer row under RBK-250 on Bombs / RBK-250: 'blank' -> 'РБК-250' (page only)
  - Bombs / RBK-250 row 3 (RBK-250 / SUN / IOC 1960): Local designation blank -> 'РБК-250'
- result r4_08.tsv: check AIM-26 / AIM-26B USA: Local designation (D) of the designer row under AIM-26B on Air-to-air missiles / AIM-26: 'blank' -> 'GAR-11A' (page only)
  - Air-to-air missiles / AIM-26 row 3 (AIM-26B / USA / IOC 1962): Local designation blank -> 'GAR-11A'
- result r4_08.tsv: check OFAB-100 / OFAB-100-120 SUN: Local designation (D) of the designer row under OFAB-100-120 on Bombs / OFAB-100: 'blank' -> 'ОФАБ-100-120' (page only)
  - Bombs / OFAB-100 row 3 (OFAB-100-120 / SUN / IOC 1989): Local designation blank -> 'ОФАБ-100-120'
- result applied_lines.tsv: check STABO / STABO DEU: Local designation (D) of the designer row under STABO on Bombs / STABO: 'blank' -> 'Startbahnbombe' (page only)
  - Bombs / STABO row 3 (STABO / DEU / IOC 1987): Local designation blank -> 'Startbahnbombe'
- correction line 29: set 03 / GB-3 / GB-3 / CHN|designer date_basis = 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG2…': date_basis 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG2…' -> 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG2…'; master plaaf_gb-3
  - Bombs / GB-3 row 3 (GB-3 / (China) / IOC 2012): Date basis 'announcement 2012 (third tier, nothing …' -> 'announcement 2012 (third tier, nothing else found): GB3 = G…'
  - master Bombs row 66 (plaaf_gb-3): date_basis 'announcement 2012 (third tier, nothing else found…' -> 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG250, shown …'
- correction line 30: set 03 / GB-250 / GB-250 / CHN|designer date_basis = 'announcement 2012 (third tier, nothing else found): TG250 (later GB25…': date_basis 'announcement 2012 (third tier, nothing else found): TG250 (later GB25…' -> 'announcement 2012 (third tier, nothing else found): TG250 (later GB25…'; master plaaf_gb-250
  - Bombs / GB-250 row 3 (GB-250 / (China) / IOC 2012): Date basis 'announcement 2012 (third tier, nothing …' -> 'announcement 2012 (third tier, nothing else found): TG250 (…'
  - master Bombs row 65 (plaaf_gb-250): date_basis 'announcement 2012 (third tier, nothing else found…' -> 'announcement 2012 (third tier, nothing else found): TG250 (later GB250/GB3) sho…'

### Ruling 27: Yu-12: IOC 2026, FOC 2028 (FOC = IOC + 2); its 2027 was unsourced (announcement 2025 + 2), like JL-1's

- result r4_06.tsv: designer_dates Yu-12 / Yu-12 CHN: designer row under Yu-12 on Torpedoes / Yu-12 (None/2027 -> 2026/2028, code CHN); master rows plan_yu-12_air, plan_yu-12_ship; the master note of plan_yu-12_air, plan_yu-12_ship stays under the page sources
  - Torpedoes / Yu-12: removed before row 3: Yu-12 / (China) / IOC -
  - Torpedoes / Yu-12: added, after row 3: Yu-12 / CHN / IOC 2026 (https://www.ctdsb.net/c1476_202612/2921131.html ; https://w…)
  - master Torpedoes row 18 (plan_yu-12_air, plan_yu-12_ship): ioc blank -> 2026; foc 2027 -> 2028; date_sources 'https://www.sina.cn/news/detail/5204992443288782.…' -> 'https://www.ctdsb.net/c1476_202612/2921131.html ; https://www.thepaper.cn/newsD…'; date_basis 'announcement (first public showing, 3 Sept 2025 p…' -> 'in service by 2026 (upper bound): PLAN official equipment line-up (Dec 2, 2026,…'

### Ruling 28: LAU-3/A and SPS-141: the combined-entry notes their pages lost in round 3 go back under their sources

- correction line 31: set 08 / LAU-3 / LAU-3/A / USA|designer add_source = "Combined entry: Sea Power's usn_lau-3a and two Euromod copies for the…": add_source "Combined entry: Sea Power's usn_lau-3a and two Euromod copies for the…": the master note is under the sources again (page only)
  - Pods and racks / LAU-3 row 3 (LAU-3/A / USA / IOC 1966): Sources / notes 'NAVAIR 11-85-5 July 1966 (earlier resea…' -> 'NAVAIR 11-85-5 July 1966 (earlier research notes) ; https:/…'
- correction line 32: set 08 / SPS-141 / SPS-141 / SUN|designer add_source = 'Combined entry: Sea Power has a fuselage (_f) and a wing (_w) store o…': add_source 'Combined entry: Sea Power has a fuselage (_f) and a wing (_w) store o…': the master note is under the sources again (page only)
  - Pods and racks / SPS-141 row 3 (SPS-141 / SUN / IOC 1969): Sources / notes 'https://rusdarpa.ru/?p=1197 ; https://1…' -> 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tac…'

### Ruling 29: China's Aspide row: its sources add the SIPRI register record its basis cites

- correction line 33: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, deliv…': add_source 'SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, delivered 1987–1991': added (page only)
  - Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): Sources / notes 'https://www.sipri.org/sites/default/fil…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR1…'

### Ruling 30: Kormoran 1: ruling 7's Feb 1978 sentence is not appended (the basis already gives the timetable date)

- No line is tagged with this number; see its title.

### Result lines applied as researched (no ruling)

- correction line 34: merge_pairs 01 /  /  / : 4 merged into their designer rows: AIM-7 / AIM-7E-4 USA; AIM-92 / AIM-92 USA; Derby / Derby ISR; PL-12 / PL-12A CHN
  - Air-to-air missiles / AIM-7 row 26 (AIM-7E-4 / USA / IOC 1975): Sources / notes 'https://www.history.navy.mil/content/da…' -> 'https://www.history.navy.mil/content/dam/nhhc/research/arch…'
  - Air-to-air missiles / AIM-7: removed before row 28: AIM-7E-4 / USA / IOC -
  - Air-to-air missiles / AIM-92 row 3 (AIM-92 / USA / IOC 1987): Local designation blank -> 'ATAS (Air-to-Air Stinger)'; Sources / notes 'https://armyaviationmagazine.com/images…' -> 'https://armyaviationmagazine.com/images/archive/backissues/…'
  - Air-to-air missiles / AIM-92: removed before row 7: AIM-92 / USA / IOC -
  - Air-to-air missiles / Derby row 3 (Derby / ISR / IOC 2002): Sources / notes 'SIPRI Arms Transfers register (local fi…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
  - Air-to-air missiles / Derby: removed before row 9: Derby / ISR / IOC 2002
  - Air-to-air missiles / PL-12: removed before row 5: PL-12A / CHN / IOC 2016
  - Air-to-air missiles / PL-12: removed before row 6: PL-12A / CHN / IOC -
  - Air-to-air missiles / PL-12: added, after row 5: PL-12A / CHN / IOC 2016 (https://www.iiss.org/globalassets/media-library---content--…)
  - master Air-to-air missiles row 35 (usa_aim-92): date_sources 'https://armyaviationmagazine.com/images/archive/b…' -> 'https://armyaviationmagazine.com/images/archive/backissues/1990/90_02.pdf ; htt…'
  - master Air-to-air missiles row 71 (usn_aim-7e4): date_sources 'https://www.history.navy.mil/content/dam/nhhc/res…' -> 'https://www.history.navy.mil/content/dam/nhhc/research/archives/command-operati…'
  - master Air-to-air missiles row 79 (plaaf_pl-12a): date_sources 'https://www.iiss.org/globalassets/media-library--…' -> 'https://www.iiss.org/globalassets/media-library---content--migration/files/publ…'
  - master Air-to-air missiles row 82 (is_derby): date_sources 'SIPRI Arms Transfers register (local file c27b6a5…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'
- correction line 35: merge_pairs 02 /  /  / : 10 merged into their designer rows: AGM-45 / AGM-45B USA; AGM-65 / AGM-65D-2 USA; AS.34 / AS.34 Kormoran 2 DEU; CJ-20 / CJ-20 CHN; JL-1 / JL-1 CHN; JSM / JSM NOR; KD-63 / KD-63B CHN; RB 04 / RB 04D SWE; YJ-15 / YJ-15 CHN; YJ-83 / YJ-83KH CHN. Left (2): AGM-114 / AGM-114K USA: different stores ('usa_agm-114k'; the designer row 'usa_agm-114k_hh'); AGM-114 / AGM-114K USA: different stores ('uav_agm-114k'; the designer row 'usa_agm-114k_hh')
  - Air-to-surface missiles / AGM-45: removed before row 8: AGM-45B / USA / IOC 1973
  - Air-to-surface missiles / AGM-45: removed before row 9: AGM-45B / USA / IOC -
  - Air-to-surface missiles / AGM-45: added, after row 8: AGM-45B / USA / IOC 1973 (http://designation-systems.net/dusrm/m-45.html ; https://ww…)
  - Air-to-surface missiles / AGM-65: removed before row 10: AGM-65D-2 / USA / IOC 2007
  - Air-to-surface missiles / AGM-65: removed before row 11: AGM-65D-2 / USA / IOC -
  - Air-to-surface missiles / AGM-65: added, after row 10: AGM-65D-2 / USA / IOC 2007 (https://ammochiefs.com/wp-content/uploads/2008/04/15th_edit…)
  - Air-to-surface missiles / AS.34: removed before row 6: AS.34 Kormoran 2 / DEU / IOC 1991
  - Air-to-surface missiles / AS.34: removed before row 7: AS.34 Kormoran 2 / DEU / IOC -
  - Air-to-surface missiles / AS.34: added, after row 6: AS.34 Kormoran 2 / DEU / IOC 1991 (https://de.wikipedia.org/wiki/AS.34_Kormoran ; https://www.…)
  - Air-to-surface missiles / CJ-20: removed before row 3: CJ-20 / CHN / IOC 2012
  - Air-to-surface missiles / CJ-20: removed before row 4: CJ-20 / CHN / IOC -
  - Air-to-surface missiles / CJ-20: added, after row 3: CJ-20 / CHN / IOC 2012 (https://csis-website-prod.s3.amazonaws.com/s3fs-public/publ…)
  - Air-to-surface missiles / JL-1: removed before row 3: JL-1 / CHN / IOC 2024
  - Air-to-surface missiles / JL-1: removed before row 4: JL-1 / CHN / IOC 2024
  - Air-to-surface missiles / JL-1: added, after row 3: JL-1 / CHN / IOC 2024 (https://www.iiss.org/online-analysis/military-balance/2025/…)
  - Air-to-surface missiles / JSM: removed before row 4: JSM / NOR / IOC -
  - Air-to-surface missiles / KD-63: removed before row 5: KD-63B / CHN / IOC 2013
  - Air-to-surface missiles / KD-63: removed before row 6: KD-63B / CHN / IOC 2013
  - Air-to-surface missiles / KD-63: added, after row 5: KD-63B / CHN / IOC 2013 (https://chinese-military-aviation.blogspot.com/p/missiles-i…)
  - Air-to-surface missiles / RB 04: removed before row 5: RB 04D / SWE / IOC 1969
  - Air-to-surface missiles / RB 04: removed before row 6: RB 04D / SWE / IOC -
  - Air-to-surface missiles / RB 04: added, after row 5: RB 04D / SWE / IOC 1969 (https://robotmuseum.se/robotar/rb-04d/ ; https://sv.wikiped…)
  - Air-to-surface missiles / YJ-15: removed before row 3: YJ-15 / CHN / IOC 2025
  - Air-to-surface missiles / YJ-15: removed before row 4: YJ-15 / CHN / IOC 2025
  - Air-to-surface missiles / YJ-15: added, after row 3: YJ-15 / CHN / IOC 2025 (https://www.globaltimes.cn/page/202509/1342509.shtml ; http…)
  - Air-to-surface missiles / YJ-83: removed before row 3: YJ-83KH / CHN / IOC 2017
  - Air-to-surface missiles / YJ-83: removed before row 4: YJ-83KH / CHN / IOC -
  - Air-to-surface missiles / YJ-83: added, after row 3: YJ-83KH / CHN / IOC 2017 (http://chinese-military-aviation.blogspot.com/p/missiles-ii…)
  - master Air-to-surface missiles row 4 (plaaf_cj-20): date_sources 'https://csis-website-prod.s3.amazonaws.com/s3fs-p…' -> 'https://csis-website-prod.s3.amazonaws.com/s3fs-public/publication/161013_China…'
  - master Air-to-surface missiles row 5 (plaaf_jl-1): date_sources 'https://www.iiss.org/online-analysis/military-bal…' -> 'https://www.iiss.org/online-analysis/military-balance/2025/09/chinese-triad-a-n…'
  - master Air-to-surface missiles row 28 (plan_yj-83kh): date_sources 'http://chinese-military-aviation.blogspot.com/p/m…' -> 'http://chinese-military-aviation.blogspot.com/p/missiles-iii.html ; http://mil.…'
  - master Air-to-surface missiles row 39 (usaf_agm-65d2): date_sources 'https://ammochiefs.com/wp-content/uploads/2008/04…' -> 'https://ammochiefs.com/wp-content/uploads/2008/04/15th_edition_dec071.pdf ; htt…'
  - master Air-to-surface missiles row 51 (plaaf_kd-63b): date_sources 'https://chinese-military-aviation.blogspot.com/p/…' -> 'https://chinese-military-aviation.blogspot.com/p/missiles-ii.html ; http://mil.…'
  - master Air-to-surface missiles row 55 (plan_yj-15): date_sources 'https://www.globaltimes.cn/page/202509/1342509.sh…' -> 'https://www.globaltimes.cn/page/202509/1342509.shtml ; https://theaviationist.c…'
  - master Air-to-surface missiles row 65 (am_as34_2): date_sources 'https://de.wikipedia.org/wiki/AS.34_Kormoran ; ht…' -> 'https://de.wikipedia.org/wiki/AS.34_Kormoran ; https://www.flugzeug-lexikon.de/…'
  - master Air-to-surface missiles row 79 (swe_rb04d): date_sources 'https://robotmuseum.se/robotar/rb-04d/ ; https://…' -> 'https://robotmuseum.se/robotar/rb-04d/ ; https://sv.wikipedia.org/wiki/Robot_04…'
  - master Air-to-surface missiles row 103 (usn_agm-45): date_sources 'http://designation-systems.net/dusrm/m-45.html ; …' -> 'http://designation-systems.net/dusrm/m-45.html ; https://www.forecastinternatio…'
- correction line 36: merge_pairs 03 /  /  / : 0 merged into their designer rows. Left (1): GBU-12 / GBU-12D USA: different stores ('uav_gbu-12d'; the designer row 'usn_gbu-12d')
  - (no sheet change)
- correction line 37: merge_pairs 04 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 38: merge_pairs 05 /  /  / : 1 merged into their designer rows: Yu-12 / Yu-12 CHN. Left (1): MU90 / MU90 FRA: different stores ('fr_mu_90_air, fr_mu90_air'; the designer row 'eu_mu_90_air')
  - Torpedoes / Yu-12: removed before row 3: Yu-12 / CHN / IOC 2026
  - Torpedoes / Yu-12: removed before row 4: Yu-12 / CHN / IOC -
  - Torpedoes / Yu-12: added, after row 3: Yu-12 / CHN / IOC 2026 (https://www.ctdsb.net/c1476_202612/2921131.html ; https://w…)
- correction line 39: merge_pairs 06 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 40: merge_pairs 07 /  /  / : 3 merged into their designer rows: SSQ-2 / AN/SSQ-2B USA; SSQ-41 / AN/SSQ-41A USA; SSQ-48 / AN/SSQ-48 USA. Left (29): RGB-1 / RGB-1 SUN: different stores ('wp_rgb-1'; the designer row 'alm_rgb-1'); RGB-15 / RGB-15 SUN: different stores ('wp_rgb-15_sonobuoy'; the designer row 'alm_rgb-15'); RGB-2 / RGB-2 SUN: different stores ('wp_rgb-2'; the designer row 'alm_rgb-2'); RGB-25 / RGB-25 SUN: different stores ('wp_rgb-25_sonobuoy'; the designer row 'alm_rgb-25'); RGB-3 / RGB-3 SUN: different stores ('wp_rgb-3'; the designer row 'alm_rgb-3'); RGB-55 / RGB-55A SUN: different stores ('wp_rgb-55_sonobuoy'; the designer row 'alm_rgb-55a'); RGB-75 / RGB-75 SUN: different stores ('wp_rgb-75_sonobuoy'; the designer row 'alm_rgb-75'); RGB-N / RGB-NM-1 SUN: different stores ('wp_rgb-nm1'; the designer row 'alm_rgb-nm-1'); SSQ-101 / AN/SSQ-101A USA: different stores ('usn_ssq-101'; the designer row 'alm_ssq-101a'); SSQ-41 / AN/SSQ-41B USA: different stores ('usn_ssq-41b'; the designer row 'alm_ssq-41b'); SSQ-41 / AN/SSQ-41 USA: different stores ('usn_ssq-41'; the designer row 'alm_ssq-41'); SSQ-53 / AN/SSQ-53H USA: different stores ('usn_ssq-53h'; the designer row 'alm_ssq-53h'); SSQ-53 / AN/SSQ-53G USA: different stores ('usn_ssq-53g'; the designer row 'alm_ssq-53g'); SSQ-53 / AN/SSQ-53F USA: different stores ('usn_ssq-53f'; the designer row 'alm_ssq-53f'); SSQ-53 / AN/SSQ-53D USA: different stores ('usn_ssq-53d'; the designer row 'alm_ssq-53d'); SSQ-53 / AN/SSQ-53B USA: different stores ('usn_ssq-53b'; the designer row 'alm_ssq-53b'); SSQ-53 / AN/SSQ-53 USA: different stores ('usn_ssq-53'; the designer row 'alm_ssq-53'); SSQ-62 / AN/SSQ-62G USA: different stores ('usn_ssq-62g'; the designer row 'alm_ssq-62g'); SSQ-62 / AN/SSQ-62F USA: different stores ('usn_ssq-62f'; the designer row 'alm_ssq-62f'); SSQ-62 / AN/SSQ-62E USA: different stores ('usn_ssq-62e'; the designer row 'alm_ssq-62e'); SSQ-62 / AN/SSQ-62D USA: different stores ('usn_ssq-62d'; the designer row 'alm_ssq-62d'); SSQ-62 / AN/SSQ-62C USA: different stores ('usn_ssq-62c'; the designer row 'alm_ssq-62c'); SSQ-62 / AN/SSQ-62B USA: different stores ('usn_ssq-62b'; the designer row 'alm_ssq-62b'); SSQ-62 / AN/SSQ-62 USA: different stores ('usn_ssq-62'; the designer row 'alm_ssq-62'); SSQ-77 / AN/SSQ-77C USA: different stores ('usn_ssq-77c'; the designer row 'alm_ssq-77c'); SSQ-77 / AN/SSQ-77B USA: different stores ('usn_ssq-77b'; the designer row 'alm_ssq-77b'); SSQ-77 / AN/SSQ-77 USA: different stores ('usn_ssq-77'; the designer row 'alm_ssq-77'); SSQ-801 / SSQ-801A Barra AUS: different stores ('ran_ssq-801'; the designer row 'alm_ssq-801'); SSQ-955 / SSQ-955 GBR: different stores ('rn_ssq-955'; the designer row 'alm_ssq-955a')
  - Sonobuoys / SSQ-2 row 3 (AN/SSQ-2B / USA / IOC 1951): Sources / notes 'http://jproc.ca/rrp/rrp3/avenger_ssq2.h…' -> 'http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; https://navair…'
  - Sonobuoys / SSQ-2: removed before row 5: AN/SSQ-2B / USA / IOC -
  - Sonobuoys / SSQ-41: removed before row 6: AN/SSQ-41A / USA / IOC 1971
  - Sonobuoys / SSQ-41: removed before row 7: AN/SSQ-41A / USA / IOC -
  - Sonobuoys / SSQ-41: added, after row 6: AN/SSQ-41A / USA / IOC 1971 (https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20S…)
  - Sonobuoys / SSQ-48 row 3 (AN/SSQ-48 / USA / IOC 1965): Sources / notes 'https://navairdevcen.org/PDF/THE%20EVOL…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20S…'
  - Sonobuoys / SSQ-48: removed before row 5: AN/SSQ-48 / USA / IOC -
  - master Sonobuoys row 87 (alm_ssq-2): date_sources 'http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; http…' -> 'http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; https://navairdevcen.org/PDF/THE%2…'
  - master Sonobuoys row 102 (alm_ssq-41a): date_sources 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20SONOBUOY.pdf ; Milita…'
  - master Sonobuoys row 105 (alm_ssq-48): date_sources 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20SONOBUOY.pdf (Holler,…'
- correction line 41: merge_pairs 08 /  /  / : 0 merged into their designer rows
  - (no sheet change)
- correction line 42: merge_pairs 09 /  /  / : 1 merged into their designer rows: Chaff (United States) / RR-144 USA
  - Countermeasures / Chaff (United States): removed before row 3: RR-144 / USA / IOC 1991
  - Countermeasures / Chaff (United States): removed before row 4: RR-144 / USA / IOC -
  - Countermeasures / Chaff (United States): added, after row 3: RR-144 / USA / IOC 1991 (https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.g…)
  - master Countermeasures row 6 (usn_rr144_chaff): date_sources 'https://www.gao.gov/assets/nsiad-98-219.pdf ; htt…' -> 'https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.globalsecurity.org/mi…'

## Step 2: round-4 research results

Designer lines follow round 2's rule (the designer gets an Operators code only when the line says "designer used: yes"). An operators line for the designer's own code fills or updates the heading's own row, never the designer row. A check line with a local designation writes column D of the designer row; other check lines are answers for the controller.

Round 4 adds three rules. A designer line whose FOC is blank or only derived ("FOC = IOC + 2") fills the IOC of a row that had a sourced FOC and no IOC, and that FOC stays, with its source and a basis that says where it comes from (ruling 10). "Designer use not established" leaves the designer row's code as it stands (ruling 21). A designer line keeps the master note (a combined entry) that the page showed under the row's sources.

Applied (49):

- r4_01.tsv: designer_dates AGM-65 / AGM-65D-2 USA: designer row under AGM-65D-2 on Air-to-surface missiles / AGM-65 (None/None -> 2007/2009, code USA); master rows usaf_agm-65d2
- r4_01.tsv: designer_export AKF-98 / AKF-98 CHN: designer row under AKF-98 on Air-to-surface missiles / AKF-98 (None/2024 -> 2022/2024, code none); master rows plaaf_akf-98
- r4_01.tsv: designer_export AKF-98 / AKF-98A CHN: designer row under AKF-98A on Air-to-surface missiles / AKF-98 (None/2024 -> 2022/2024, code none); master rows plaaf_akf-98a
- r4_01.tsv: designer_export BRM-90 / BRM-90A CHN: designer row under BRM-90A on Air-to-surface missiles / BRM-90 (None/None -> 2012/2014, code none); master rows plaaf_hs-90a
- r4_02.tsv: designer_dates KD-63 / KD-63B CHN: designer row under KD-63B on Air-to-surface missiles / KD-63 (None/2015 -> 2013/2015, code CHN); master rows plaaf_kd-63b
- r4_02.tsv: designer_dates KD-63 / KD-63C CHN: designer row under KD-63C on Air-to-surface missiles / KD-63 (None/2026 -> 2024/2026, code CHN); master rows plaaf_kd-63c
- r4_02.tsv: designer_export Kh-41 / Kh-41 RUS: designer row under Kh-41 on Air-to-surface missiles / Kh-41 (None/1994 -> 1992/1994, code none); master rows wp_as-27
- r4_02.tsv: designer_export LD-8 / LD-8A CHN: designer row under LD-8A on Air-to-surface missiles / LD-8 (None/2026 -> 2024/2026, code none); master rows plaaf_ld-8a, plaaf_ld-8a_s; the master note of plaaf_ld-8a, plaaf_ld-8a_s stays under the page sources
- r4_02.tsv: designer_dates RB 04 / RB 04D SWE: designer row under RB 04D on Air-to-surface missiles / RB 04 (None/1969 -> 1969/1971, code SWE); master rows swe_rb04d
- r4_02.tsv: designer_dates YJ-15 / YJ-15 CHN: designer row under YJ-15 on Air-to-surface missiles / YJ-15 (None/2027 -> 2025/2027, code CHN); master rows plan_yj-15
- r4_02.tsv: designer_dates YJ-83 / YJ-83KH CHN: designer row under YJ-83KH on Air-to-surface missiles / YJ-83 (None/2012 -> 2017/2019, code CHN); master rows plan_yj-83kh
- r4_02.tsv: designer_dates AS.34 / AS.34 Kormoran DEU: designer row under AS.34 Kormoran on Air-to-surface missiles / AS.34 (1982/1984 -> 1977/1979, code DEU); master rows am_as34
- r4_03.tsv: designer_dates SSQ-41 / AN/SSQ-41A USA: designer row under AN/SSQ-41A on Sonobuoys / SSQ-41 (None/1973 -> 1971/1973, code USA); master rows alm_ssq-41a; FOC 1973 kept (sourced; the line only derives one)
- r4_04.tsv: designer_dates SSQ-48 / AN/SSQ-48 USA: designer row under AN/SSQ-48 on Sonobuoys / SSQ-48 (None/1967 -> 1965/1967, code USA); master rows alm_ssq-48; FOC 1967 kept (sourced; the line gives none)
- r4_04.tsv: designer_dates SSQ-926 / SSQ-926 GBR: designer row under SSQ-926 on Sonobuoys / SSQ-926 (None/2021 -> 2021/2021, code GBR); master rows alm_ssq-926; FOC 2021 kept (sourced; the line gives none)
- r4_05.tsv: designer_dates AIM-7 / AIM-7E-4 USA: designer row under AIM-7E-4 on Air-to-air missiles / AIM-7 (None/None -> 1975/1977, code USA); master rows usn_aim-7e4
- r4_05.tsv: designer_dates AIM-92 / AIM-92 USA: designer row under AIM-92 on Air-to-air missiles / AIM-92 (None/1992 -> 1987/1990, code USA); master rows usa_aim-92; first test 1981 kept (the line gives none)
- r4_05.tsv: designer_dates PL-12 / PL-12A CHN: designer row under PL-12A on Air-to-air missiles / PL-12 (None/2018 -> 2016/2018, code CHN); master rows plaaf_pl-12a
- r4_06.tsv: designer_dates Yu-12 / Yu-12 CHN: designer row under Yu-12 on Torpedoes / Yu-12 (None/2027 -> 2026/2028, code CHN); master rows plan_yu-12_air, plan_yu-12_ship; the master note of plan_yu-12_air, plan_yu-12_ship stays under the page sources
- r4_06.tsv: designer_dates Chaff (United States) / Chaff USA: designer row under Chaff on Countermeasures / Chaff (United States) (None/None -> 1991/1993, code USA); master rows usn_rr144_chaff
- r4_08.tsv: check BBM2 / BBM2 CHN: Local designation (D) of the designer row under BBM2 on Bombs / BBM2: 'blank' -> 'CS/BBM2 (YL-14)' (page only)
- r4_08.tsv: check GB-1000 / GB-1000 CHN: Local designation (D) of the designer row under GB-1000 on Bombs / GB-1000: 'blank' -> 'TG1000 / GB5' (page only)
- r4_08.tsv: check GB-250 / GB-250 CHN: Local designation (D) of the designer row under GB-250 on Bombs / GB-250: 'blank' -> 'TG250 / GB3' (page only)
- r4_08.tsv: check GB-3 / GB-3 CHN: Local designation (D) of the designer row under GB-3 on Bombs / GB-3: 'blank' -> 'TG250 / GB250' (page only)
- r4_08.tsv: check OFAB-250 / OFAB-250-270 SUN: Local designation (D) of the designer row under OFAB-250-270 on Bombs / OFAB-250: 'blank' -> 'ОФАБ-250-270' (page only)
- r4_08.tsv: check RBK-250 / RBK-250 SUN: Local designation (D) of the designer row under RBK-250 on Bombs / RBK-250: 'blank' -> 'РБК-250' (page only)
- r4_08.tsv: check AIM-26 / AIM-26B USA: Local designation (D) of the designer row under AIM-26B on Air-to-air missiles / AIM-26: 'blank' -> 'GAR-11A' (page only)
- r4_08.tsv: check OFAB-100 / OFAB-100-120 SUN: Local designation (D) of the designer row under OFAB-100-120 on Bombs / OFAB-100: 'blank' -> 'ОФАБ-100-120' (page only)
- applied_lines.tsv: designer_dates AGM-45 / AGM-45B USA: designer row under AGM-45B on Air-to-surface missiles / AGM-45 (None/1972 -> 1973/1975, code USA); master rows usn_agm-45
- applied_lines.tsv: designer_dates AS.34 / AS.34 Kormoran 2 DEU: designer row under AS.34 Kormoran 2 on Air-to-surface missiles / AS.34 (None/None -> 1991/1993, code DEU); master rows am_as34_2
- applied_lines.tsv: designer_dates CJ-20 / CJ-20 CHN: designer row under CJ-20 on Air-to-surface missiles / CJ-20 (None/2016 -> 2012/2014, code CHN); master rows plaaf_cj-20
- applied_lines.tsv: designer_export GBU-75 / GBU-75 USA: designer row under GBU-75 on Air-to-surface missiles / GBU-75 (None/2028 -> 2026/2028, code none); master rows usn_gbu-75_jdam_lr
- applied_lines.tsv: designer_dates JL-1 / JL-1 CHN: designer row under JL-1 on Air-to-surface missiles / JL-1 (None/2027 -> 2024/2026, code CHN); master rows plaaf_jl-1
- applied_lines.tsv: designer_export YJ-1 / YJ-1 CHN: designer row under YJ-1 on Air-to-surface missiles / YJ-1 (None/1985 -> 1983/1985, code none); master rows pla_yj-1
- applied_lines.tsv: designer_export YJ-98 / YJ-98 CHN: designer row under YJ-98 on Air-to-surface missiles / YJ-98 (None/2024 -> 2022/2024, code none); master rows plaaf_yj-98
- applied_lines.tsv: designer_dates SSQ-2 / AN/SSQ-2B USA: designer row under AN/SSQ-2B on Sonobuoys / SSQ-2 (None/1956 -> 1951/1956, code USA); master rows alm_ssq-2; FOC 1956 kept (sourced; the line only derives one)
- applied_lines.tsv: designer_export AIM-424 / AIM-424 USA: designer row under AIM-424 on Air-to-air missiles / AIM-424 (None/2028 -> 2026/2028, code none); master rows usn_aim-424
- applied_lines.tsv: designer_export ATASK / ATASK GBR: designer row under ATASK on Air-to-air missiles / ATASK (None/1999 -> 1998/2000, code none); master rows rn_starstreak_air
- applied_lines.tsv: designer_dates Derby / Derby ISR: designer row under Derby on Air-to-air missiles / Derby (None/1993 -> 2002/2004, code ISR); master rows is_derby
- applied_lines.tsv: designer_export R-37 / R-37 SUN: designer row under R-37 on Air-to-air missiles / R-37 (None/1990 -> 1988/1990, code none); master rows wp_aa-13
- applied_lines.tsv: designer_dates 90-1 FFAR / 90-1 FFAR CHN: designer row under 90-1 FFAR on Rockets / 90-1 FFAR (None/None -> 2002/2004, code CHN); master rows plaaf_90-ⅰ_rocket
- applied_lines.tsv: designer_export A.244 / A.244/S ITA: designer row under A.244/S on Torpedoes / A.244 (None/None -> 1982/1984, code none); master rows mm_a244s_air, it_a-244s_air; first test 1975 kept (the line gives none); the master note of mm_a244s_air, it_a-244s_air stays under the page sources
- applied_lines.tsv: designer_dates AIM-9 / AIM-9P-4 USA: designer row under AIM-9P-4 on Air-to-air missiles / AIM-9 (1986/1988 -> 1986/1988, code USA); master rows usaf_aim-9p-4
- applied_lines.tsv: designer_export AIM-9 / AIM-9S USA: designer row under AIM-9S on Air-to-air missiles / AIM-9 (1993/1995 -> 1993/1995, code none); master rows usn_aim-9s
- applied_lines.tsv: designer_dates Aspide / Aspide Mk. 1A ITA: designer row under Aspide Mk. 1A on Air-to-air missiles / Aspide (1988/1990 -> 1988/1990, code ITA); master rows am_aspide_1_air
- applied_lines.tsv: designer_dates JSM / JSM NOR: designer row under JSM on Air-to-surface missiles / JSM (2026/2028 -> 2025/2027, code NOR); master rows usn_jsm
- applied_lines.tsv: designer_dates JSM / JSM LAND NOR: designer row under JSM LAND on Air-to-surface missiles / JSM (2026/2028 -> 2025/2027, code NOR); master rows usn_jsm_land; first test 2011 kept (the line gives none)
- applied_lines.tsv: designer_dates Kh-31 / Kh-31M RUS: designer row under Kh-31M on Air-to-surface missiles / Kh-31 (2007/2009 -> 2015/2017, code RUS); master rows none
- applied_lines.tsv: check STABO / STABO DEU: Local designation (D) of the designer row under STABO on Bombs / STABO: 'blank' -> 'Startbahnbombe' (page only)

Not applied (0):

- none

Dropped by research/round4/drop.tsv (29):

- r4_01.tsv: designer_dates AGM-45 / AGM-45B USA: rewritten in applied_lines.tsv (ruling 1): an upper bound at the end of the early 1970s, 1973/1975
- r4_01.tsv: designer_dates AS.34 / AS.34 Kormoran 2 DEU: rewritten in applied_lines.tsv (ruling 5): the designer is Germany; the basis notes the 1992 first deliveries
- r4_01.tsv: designer_dates CJ-20 / CJ-20 CHN: rewritten in applied_lines.tsv (ruling 2): Low, and the basis says the link to the CJ-20 is an inference
- r4_01.tsv: designer_dates GBU-75 / GBU-75 USA: rewritten in applied_lines.tsv (ruling 3): dated by its first test; the basis says it is not yet delivered
- r4_01.tsv: designer_dates JL-1 / JL-1 CHN: ruling 4: the 2025/2027 line is dropped; the designer row takes 2024/2026 (applied_lines.tsv)
- r4_02.tsv: designer_dates YJ-1 / YJ-1 CHN: rewritten in applied_lines.tsv (ruling 8): never fielded; dated by its first flight, 24 Jun 1983
- r4_02.tsv: designer_dates YJ-98 / YJ-98 CHN: rewritten in applied_lines.tsv (ruling 8): the basis says the identification with the AKF-98A is speculative
- r4_02.tsv: operators AS.34 / AS.34 Kormoran ITA: ruling 7: applied by corrections (the ITA row split from Italy's old designer data takes this line's values and keeps its old sources)
- r4_03.tsv: designer_dates SSQ-2 / AN/SSQ-2B USA: rewritten in applied_lines.tsv (ruling 10): the 1956 FOC stays; the basis notes the improved SSQ-2 (XN-8) of 1956 (and says catalog)
- r4_04.tsv: designer_dates SSQ-50 / AN/SSQ-50A USA: ruling 12: 1969 is family-level evidence for the SSQ-50 CASS family, which does not bound the A variant (exact variants only)
- r4_04.tsv: designer_dates SSQ-75 / AN/SSQ-75 USA: ruling 12: the 1999 upper bound is later than the row's sourced FOC of 1995
- r4_04.tsv: designer_dates SSQ-904 / SSQ-904 GBR: ruling 12: the 1987 upper bound is later than the row's sourced FOC of 1984 (and the digit was garbled in OCR)
- r4_05.tsv: designer_dates AIM-424 / AIM-424 USA: rewritten in applied_lines.tsv (ruling 15): not yet in service; dated by its first test
- r4_05.tsv: designer_dates ATASK / ATASK GBR: rewritten in applied_lines.tsv (ruling 15): never fielded; dated by its first test
- r4_05.tsv: designer_dates Derby / Derby ISR: rewritten in applied_lines.tsv (ruling 16): the basis notes the Rafael 2001 conflict, with its source
- r4_05.tsv: designer_dates R-37 / R-37 SUN: rewritten in applied_lines.tsv (ruling 15): never fielded; dated by its first test
- r4_05.tsv: designer_dates 90-1 FFAR / 90-1 FFAR CHN: rewritten in applied_lines.tsv (ruling 16): the basis says the bound is loose
- r4_05.tsv: designer_dates psrak m/49B / psrak m/49B SWE: ruling 14: the only basis is a forum comment tying the rockets to the Lansen's service entry (no weapon dates from airframes); the row stays undated
- r4_05.tsv: designer_dates hpsrak m/49B / hpsrak m/49B SWE: ruling 14: the only basis is a forum comment tying the rockets to the Lansen's service entry (no weapon dates from airframes); the row stays undated
- r4_06.tsv: designer_dates A.244 / A.244/S ITA: rewritten in applied_lines.tsv (ruling 17): as researched, without the note to the controller
- r4_07.tsv: check AIM-9 / AIM-9B FRA: ruling 19: applied by corrections (France's AIM-9B row takes 1965/1967 and keeps its sources)
- r4_07.tsv: operators LS-6 / LS-6 500kg (ER) SRB: ruling 20: applied by corrections (Serbia's row; the ER designer row stays pending)
- r4_07.tsv: check AIM-9 / AIM-9P-4 USA: rewritten in applied_lines.tsv (ruling 21): the check line as the designer line; designer use not established, so the designer row keeps its USA code
- r4_07.tsv: check AIM-9 / AIM-9S USA: rewritten in applied_lines.tsv (ruling 22): the check line as the designer line; export only, designer used: no
- r4_07.tsv: check Aspide / Aspide Mk. 1A ITA: rewritten in applied_lines.tsv (ruling 23): the check line as the designer line
- r4_07.tsv: check JSM / JSM NOR: rewritten in applied_lines.tsv (ruling 24): the check line as the designer lines of JSM and JSM LAND (designer Norway)
- r4_07.tsv: check Kh-31 / Kh-31M RUS: rewritten in applied_lines.tsv (ruling 25): the check line as the designer line (Kh-31M = Kh-31AD)
- r4_08.tsv: check STABO / STABO DEU: rewritten in applied_lines.tsv (ruling 26): the local designation Startbahnbombe
- r4_08.tsv: check Aspide / Aspide Mk. 1A ITA: ruling 26: Aspide 1A is the same designation in another form

## Step 3: corrections (research/round4/corrections.tsv)

- applied: line 2: split_own 02 / AS.34 / AS.34 Kormoran / ITA: ITA moves from the designer row to a new own row under AS.34 Kormoran (1982/1984); the designer row keeps 1982/1984 with no code
- applied: line 3: move_designer 02 / AS.34 / AS.34 Kormoran / ITA|designer = 'Germany': designer Italy -> Germany: master am_as34 (column B), the designer row and the Glossary designer of AS.34
- applied: line 4: move_designer 02 / AS.34 / AS.34 Kormoran 2 / ITA|designer = 'Germany': designer Italy -> Germany: master am_as34_2 (column B), the designer row and the Glossary designer of AS.34
- applied: line 5: move_designer 02 / JSM / JSM / USA|designer = 'Norway': designer United States -> Norway: master usn_jsm (column B), the designer row and the Glossary designer of JSM; USA out of master G of usn_jsm
- applied: line 6: move_designer 02 / JSM / JSM LAND / USA|designer = 'Norway': designer United States -> Norway: master usn_jsm_land (column B), the designer row and the Glossary designer of JSM; USA out of master G of usn_jsm_land
- applied: line 7: set 02 / AS.34 / AS.34 Kormoran / ITA|own first_test: first_test 1970 -> None (page only)
- applied: line 8: set 02 / AS.34 / AS.34 Kormoran / ITA|own confidence = 'High': confidence 'Medium' -> 'High' (page only)
- applied: line 9: set 02 / AS.34 / AS.34 Kormoran / ITA|own date_basis = 'first deliveries 1982 (SIPRI: 60 ordered 1980, delivered 1982-83, for…': date_basis 'first delivery 1982; FOC = IOC + 2; SIPRI register: 60 Kormoran-1 ord…' -> 'first deliveries 1982 (SIPRI: 60 ordered 1980, delivered 1982-83, for…' (page only)
- applied: line 10: set 02 / AS.34 / AS.34 Kormoran / ITA|own sources = 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…': sources 'https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc] https://www.foreca…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv…' (page only)
- applied: line 11: set 02 / AS.34 / AS.34 Kormoran / ITA|own local_designation = 'Kormoran 1': local_designation '' -> 'Kormoran 1' (page only)
- applied: line 12: set 02 / AS.34 / AS.34 Kormoran / DEU|designer local_designation = 'Kormoran 1': local_designation '' -> 'Kormoran 1' (page only)
- applied: line 13: rename_heading 09 / Chaff (United States) / Chaff /  = 'RR-144': heading 'Chaff' -> 'RR-144' on Countermeasures / Chaff (United States) (3 rows) and in its Glossary Designations; the master keeps its name
- applied: line 14: set 01 / AIM-9 / AIM-9B / FRA ioc = '1965': ioc 1966 -> 1965 (page only)
- applied: line 15: set 01 / AIM-9 / AIM-9B / FRA foc = '1967': foc 1968 -> 1967 (page only)
- applied: line 16: set 01 / AIM-9 / AIM-9B / FRA date_basis = 'in service by 1965 (upper bound): French Air Force Mirage IIIC (EC 2/…': date_basis "France's actual variant is AIM-9B (Sidewinder 1A), not AIM-9E: Aerona…" -> 'in service by 1965 (upper bound): French Air Force Mirage IIIC (EC 2/…' (page only)
- applied: line 17: set 01 / AIM-9 / AIM-9B / FRA sources = 'https://www.traditions-air.fr/texte/documents_pdf/ect_2-2_Cote_dor.pd…': sources 'http://www.ffaa.net/aircraft/crusader/crusader_fr.htm ; https://en.wi…' -> 'https://www.traditions-air.fr/texte/documents_pdf/ect_2-2_Cote_dor.pd…' (page only)
- applied: line 18: set 03 / LS-6 / LS-6 500kg (ER) / SRB ioc = '2026': ioc None -> 2026 (page only)
- applied: line 19: set 03 / LS-6 / LS-6 500kg (ER) / SRB foc = '2028': foc None -> 2028 (page only)
- applied: line 20: set 03 / LS-6 / LS-6 500kg (ER) / SRB date_basis = 'in service by 2026 (upper bound): the LS-6-500 was first photographed…': date_basis 'LS-6 photographed on Serbian MiG-29 March 2026; source says likely 50…' -> 'in service by 2026 (upper bound): the LS-6-500 was first photographed…' (page only)
- applied: line 21: set 03 / LS-6 / LS-6 500kg (ER) / SRB sources = 'https://tangosix.rs/2026/11/03/srpski-mig-ovi-29-prikazali-i-nove-kin…': sources 'https://militarnyi.com/en/news/serbian-mig-29s-chinese-ls-6-guided-bo…' -> 'https://tangosix.rs/2026/11/03/srpski-mig-ovi-29-prikazali-i-nove-kin…' (page only)
- applied: line 22: set 03 / LS-6 / LS-6 500kg (ER) / SRB local_designation = 'LS-6-500': local_designation '' -> 'LS-6-500' (page only)
- applied: line 23: set 01 / Aspide / Aspide Mk. 1A / CHN ioc = '1990': ioc 1987 -> 1990 (page only)
- applied: line 24: set 01 / Aspide / Aspide Mk. 1A / CHN foc = '1992': foc 1989 -> 1992 (page only)
- applied: line 25: set 01 / Aspide / Aspide Mk. 1A / CHN confidence = 'Medium': confidence 'Low' -> 'Medium' (page only)
- applied: line 26: set 01 / Aspide / Aspide Mk. 1A / CHN date_basis = 'agreement Sep 1988; first 25 missiles delivered Aug 1990; SIPRI resea…': date_basis 'China got air-launched semi-active Aspide Mk 1 (the 1A version; Chine…' -> 'agreement Sep 1988; first 25 missiles delivered Aug 1990; SIPRI resea…' (page only)
- applied: line 27: set 01 / Aspide / Aspide Mk. 1A / CHN sources = 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR11.pdf ; ht…': sources 'hidden sheet, from Air-to-air missiles row 104; https://en.wikipedia.…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR11.pdf ; ht…' (page only)
- applied: line 28: move_row 02 / Kh-31 / Kh-31M / DZA = 'Kh-31 (variant not stated)': row moved to 'Kh-31 (variant not stated)'
- applied: line 29: set 03 / GB-3 / GB-3 / CHN|designer date_basis = 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG2…': date_basis 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG2…' -> 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG2…'; master plaaf_gb-3
- applied: line 30: set 03 / GB-250 / GB-250 / CHN|designer date_basis = 'announcement 2012 (third tier, nothing else found): TG250 (later GB25…': date_basis 'announcement 2012 (third tier, nothing else found): TG250 (later GB25…' -> 'announcement 2012 (third tier, nothing else found): TG250 (later GB25…'; master plaaf_gb-250
- applied: line 31: set 08 / LAU-3 / LAU-3/A / USA|designer add_source = "Combined entry: Sea Power's usn_lau-3a and two Euromod copies for the…": add_source "Combined entry: Sea Power's usn_lau-3a and two Euromod copies for the…": the master note is under the sources again (page only)
- applied: line 32: set 08 / SPS-141 / SPS-141 / SUN|designer add_source = 'Combined entry: Sea Power has a fuselage (_f) and a wing (_w) store o…': add_source 'Combined entry: Sea Power has a fuselage (_f) and a wing (_w) store o…': the master note is under the sources again (page only)
- applied: line 33: set 01 / Aspide / Aspide Mk. 1A / CHN add_source = 'SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, deliv…': add_source 'SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, delivered 1987–1991': added (page only)
- applied: line 34: merge_pairs 01 /  /  / : 4 merged into their designer rows: AIM-7 / AIM-7E-4 USA; AIM-92 / AIM-92 USA; Derby / Derby ISR; PL-12 / PL-12A CHN
- applied: line 35: merge_pairs 02 /  /  / : 10 merged into their designer rows: AGM-45 / AGM-45B USA; AGM-65 / AGM-65D-2 USA; AS.34 / AS.34 Kormoran 2 DEU; CJ-20 / CJ-20 CHN; JL-1 / JL-1 CHN; JSM / JSM NOR; KD-63 / KD-63B CHN; RB 04 / RB 04D SWE; YJ-15 / YJ-15 CHN; YJ-83 / YJ-83KH CHN. Left (2): AGM-114 / AGM-114K USA: different stores ('usa_agm-114k'; the designer row 'usa_agm-114k_hh'); AGM-114 / AGM-114K USA: different stores ('uav_agm-114k'; the designer row 'usa_agm-114k_hh')
- applied: line 36: merge_pairs 03 /  /  / : 0 merged into their designer rows. Left (1): GBU-12 / GBU-12D USA: different stores ('uav_gbu-12d'; the designer row 'usn_gbu-12d')
- applied: line 37: merge_pairs 04 /  /  / : 0 merged into their designer rows
- applied: line 38: merge_pairs 05 /  /  / : 1 merged into their designer rows: Yu-12 / Yu-12 CHN. Left (1): MU90 / MU90 FRA: different stores ('fr_mu_90_air, fr_mu90_air'; the designer row 'eu_mu_90_air')
- applied: line 39: merge_pairs 06 /  /  / : 0 merged into their designer rows
- applied: line 40: merge_pairs 07 /  /  / : 3 merged into their designer rows: SSQ-2 / AN/SSQ-2B USA; SSQ-41 / AN/SSQ-41A USA; SSQ-48 / AN/SSQ-48 USA. Left (29): RGB-1 / RGB-1 SUN: different stores ('wp_rgb-1'; the designer row 'alm_rgb-1'); RGB-15 / RGB-15 SUN: different stores ('wp_rgb-15_sonobuoy'; the designer row 'alm_rgb-15'); RGB-2 / RGB-2 SUN: different stores ('wp_rgb-2'; the designer row 'alm_rgb-2'); RGB-25 / RGB-25 SUN: different stores ('wp_rgb-25_sonobuoy'; the designer row 'alm_rgb-25'); RGB-3 / RGB-3 SUN: different stores ('wp_rgb-3'; the designer row 'alm_rgb-3'); RGB-55 / RGB-55A SUN: different stores ('wp_rgb-55_sonobuoy'; the designer row 'alm_rgb-55a'); RGB-75 / RGB-75 SUN: different stores ('wp_rgb-75_sonobuoy'; the designer row 'alm_rgb-75'); RGB-N / RGB-NM-1 SUN: different stores ('wp_rgb-nm1'; the designer row 'alm_rgb-nm-1'); SSQ-101 / AN/SSQ-101A USA: different stores ('usn_ssq-101'; the designer row 'alm_ssq-101a'); SSQ-41 / AN/SSQ-41B USA: different stores ('usn_ssq-41b'; the designer row 'alm_ssq-41b'); SSQ-41 / AN/SSQ-41 USA: different stores ('usn_ssq-41'; the designer row 'alm_ssq-41'); SSQ-53 / AN/SSQ-53H USA: different stores ('usn_ssq-53h'; the designer row 'alm_ssq-53h'); SSQ-53 / AN/SSQ-53G USA: different stores ('usn_ssq-53g'; the designer row 'alm_ssq-53g'); SSQ-53 / AN/SSQ-53F USA: different stores ('usn_ssq-53f'; the designer row 'alm_ssq-53f'); SSQ-53 / AN/SSQ-53D USA: different stores ('usn_ssq-53d'; the designer row 'alm_ssq-53d'); SSQ-53 / AN/SSQ-53B USA: different stores ('usn_ssq-53b'; the designer row 'alm_ssq-53b'); SSQ-53 / AN/SSQ-53 USA: different stores ('usn_ssq-53'; the designer row 'alm_ssq-53'); SSQ-62 / AN/SSQ-62G USA: different stores ('usn_ssq-62g'; the designer row 'alm_ssq-62g'); SSQ-62 / AN/SSQ-62F USA: different stores ('usn_ssq-62f'; the designer row 'alm_ssq-62f'); SSQ-62 / AN/SSQ-62E USA: different stores ('usn_ssq-62e'; the designer row 'alm_ssq-62e'); SSQ-62 / AN/SSQ-62D USA: different stores ('usn_ssq-62d'; the designer row 'alm_ssq-62d'); SSQ-62 / AN/SSQ-62C USA: different stores ('usn_ssq-62c'; the designer row 'alm_ssq-62c'); SSQ-62 / AN/SSQ-62B USA: different stores ('usn_ssq-62b'; the designer row 'alm_ssq-62b'); SSQ-62 / AN/SSQ-62 USA: different stores ('usn_ssq-62'; the designer row 'alm_ssq-62'); SSQ-77 / AN/SSQ-77C USA: different stores ('usn_ssq-77c'; the designer row 'alm_ssq-77c'); SSQ-77 / AN/SSQ-77B USA: different stores ('usn_ssq-77b'; the designer row 'alm_ssq-77b'); SSQ-77 / AN/SSQ-77 USA: different stores ('usn_ssq-77'; the designer row 'alm_ssq-77'); SSQ-801 / SSQ-801A Barra AUS: different stores ('ran_ssq-801'; the designer row 'alm_ssq-801'); SSQ-955 / SSQ-955 GBR: different stores ('rn_ssq-955'; the designer row 'alm_ssq-955a')
- applied: line 41: merge_pairs 08 /  /  / : 0 merged into their designer rows
- applied: line 42: merge_pairs 09 /  /  / : 1 merged into their designer rows: Chaff (United States) / RR-144 USA

## Master Operators (G) codes that follow moved or deleted rows

- USA out of the G of usn_jsm (corrections.tsv line 5)
- USA out of the G of usn_jsm_land (corrections.tsv line 6)
- (the 5 changes of earlier rounds carry over and stay in effect)

## Master block sorts (the last update of `master.json`)

Each block is sorted by C, then by B, after the writes (as Task 8 and the fix wave did): Air-to-surface missiles rows 26:46; Air-to-surface missiles rows 51:89.

Expected moves: Penguin Mk 2 (knm_penguin_mk2) 31 -> 33; ADM-160B (usn_adm-160b) 32 -> 34; AGM-154C (usn_agm-154c) 33 -> 35; AGM-154C-1 (raaf_agm-154c-1) 34 -> 36; AGM-158A (raaf_agm-158a) 35 -> 37; AGM-158B-2 (usn_agm-158b-2) 36 -> 38; AGM-158C-3 (usn_agm-158c-3) 37 -> 39; AGM-65D (usaf_agm-65d, usn_agm-65d) 38 -> 40; AGM-65D-2 (usaf_agm-65d2) 39 -> 41; AGM-65F (usn_agm-65f) 40 -> 42; AGM-65G (usaf_agm-65g) 41 -> 43; AGM-65G-2 (usaf_agm-65g2) 42 -> 44; GBU-31(V)4 (usn_gbu-31v4) 43 -> 45; GBU-32(V)2 (usn_gbu-32v2) 44 -> 46; JSM (usn_jsm) 45 -> 31; JSM LAND (usn_jsm_land) 46 -> 32; Gabriel 3AS (is_gabriel_3as) 63 -> 65; AS.34 Kormoran (am_as34) 64 -> 63; AS.34 Kormoran 2 (am_as34_2) 65 -> 64.

## Live sheet changes (all steps)

Live rows are the rows as they are now (after round 3); new rows are after this round's edits.

- Air-to-air missiles / AIM-26 row 3 (AIM-26B / USA / IOC 1962): Local designation blank -> 'GAR-11A'
- Air-to-air missiles / AIM-424 row 3 (AIM-424 / (United States) / IOC 2026): IOC blank -> 2026; Confidence 'Low' -> 'Medium'; Date basis 'test (never in service) 2026; FOC = tes…' -> 'not yet in service; dated by its first test (a Navy photo t…'; Sources / notes 'https://warsight.com/2026/09/03/a-look-…' -> 'https://www.navy.mil/Resources/Fact-Files/Display-FactFiles…'
- Air-to-air missiles / AIM-7: removed live row 26: AIM-7E-4 / (United States) / IOC -
- Air-to-air missiles / AIM-7: added, new row 26: AIM-7E-4 / USA / IOC 1975 (https://www.history.navy.mil/content/dam/nhhc/research/arch…)
- Air-to-air missiles / AIM-7: removed live row 28: AIM-7E-4 / USA / IOC -
- Air-to-air missiles / AIM-9 row 13 (AIM-9B / FRA / IOC 1965): IOC 1966 -> 1965; FOC 1968 -> 1967; Date basis "France's actual variant is AIM-9B (Side…" -> 'in service by 1965 (upper bound): French Air Force Mirage I…'; Sources / notes 'http://www.ffaa.net/aircraft/crusader/c…' -> 'https://www.traditions-air.fr/texte/documents_pdf/ect_2-2_C…'
- Air-to-air missiles / AIM-9 row 154 (AIM-9P-4 / USA / IOC 1986): Confidence 'Medium' -> 'Low'; Date basis 'first delivery 1986 (SIPRI register: Eg…' -> 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 and AIM-9P…'; Sources / notes 'https://armstransfers.sipri.org/ArmsTra…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
- Air-to-air missiles / AIM-9: removed live row 160: AIM-9S / USA / IOC 1993
- Air-to-air missiles / AIM-9: added, new row 160: AIM-9S / (United States) / IOC 1993 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Air-to-air missiles / AIM-92: removed live row 3: AIM-92 / (United States) / IOC -
- Air-to-air missiles / AIM-92: added, new row 3: AIM-92 / USA / IOC 1987 (https://armyaviationmagazine.com/images/archive/backissues/…)
- Air-to-air missiles / AIM-92: removed live row 7: AIM-92 / USA / IOC -
- Air-to-air missiles / Aspide row 3 (Aspide Mk. 1A / ITA / IOC 1988): Date basis 'designer used: yes; Italian Air Force o…' -> "first delivery 1988: the Italian Air Force's Aspide 1A ente…"; Sources / notes 'https://www.aircraftinformation.info/JB…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR1…'
- Air-to-air missiles / Aspide row 4 (Aspide Mk. 1A / CHN / IOC 1990): IOC 1987 -> 1990; FOC 1989 -> 1992; Confidence 'Low' -> 'Medium'; Date basis 'China got air-launched semi-active Aspi…' -> 'agreement Sep 1988; first 25 missiles delivered Aug 1990; S…'; Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR1…'
- Air-to-air missiles / ATASK row 3 (ATASK / (United Kingdom) / IOC 1998): IOC blank -> 1998; FOC 1999 -> 2000; First test 1997 -> 1998; Confidence 'Low' -> 'Medium'; Date basis 'test (never in service) 1997; FOC = tes…' -> 'never fielded; dated by its first test (Nov 1998: ATASK pha…'; Sources / notes 'http://ukarmedforcescommentary.blogspot…' -> 'https://www.army-technology.com/projects/starstreak/ ; http…'
- Air-to-air missiles / Derby: removed live row 3: Derby / (Israel) / IOC -
- Air-to-air missiles / Derby: added, new row 3: Derby / ISR / IOC 2002 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Air-to-air missiles / Derby: removed live row 9: Derby / ISR / IOC 2002
- Air-to-air missiles / PL-12: removed live row 5: PL-12A / (China) / IOC -
- Air-to-air missiles / PL-12: removed live row 6: PL-12A / CHN / IOC -
- Air-to-air missiles / PL-12: added, new row 5: PL-12A / CHN / IOC 2016 (https://www.iiss.org/globalassets/media-library---content--…)
- Air-to-air missiles / R-37 row 3 (R-37 / (Soviet Union / Russia) / IOC 1988): IOC blank -> 1988; Date basis 'test (never in service) 1988; FOC = tes…' -> 'never fielded; dated by its first test (K-37 trials began 1…'; Sources / notes 'https://missilery.info/missile/r37 [fir…' -> 'https://www.testpilot.ru/russia/vympel/r/37/r37.htm ; https…'
- Air-to-surface missiles / AGM-45: removed live row 8: AGM-45B / (United States) / IOC -
- Air-to-surface missiles / AGM-45: removed live row 9: AGM-45B / USA / IOC -
- Air-to-surface missiles / AGM-45: added, new row 8: AGM-45B / USA / IOC 1973 (http://designation-systems.net/dusrm/m-45.html ; https://ww…)
- Air-to-surface missiles / AGM-65: removed live row 10: AGM-65D-2 / (United States) / IOC -
- Air-to-surface missiles / AGM-65: removed live row 11: AGM-65D-2 / USA / IOC -
- Air-to-surface missiles / AGM-65: added, new row 10: AGM-65D-2 / USA / IOC 2007 (https://ammochiefs.com/wp-content/uploads/2008/04/15th_edit…)
- Air-to-surface missiles / AKF-98 row 3 (AKF-98 / (China) / IOC 2022): IOC blank -> 2022; Date basis 'announcement 2022; FOC = announcement +…' -> 'announcement 2022 (third-tier date; no delivery, service or…'; Sources / notes 'https://www.janes.com/osint-insights/de…' -> 'https://www.defensenews.com/battlefield-tech/2022/11/10/chi…'
- Air-to-surface missiles / AKF-98 row 6 (AKF-98A / (China) / IOC 2022): IOC blank -> 2022; Date basis 'announcement 2022; FOC = announcement +…' -> 'announcement 2022 (third-tier date; no delivery, service or…'; Sources / notes 'https://www.janes.com/osint-insights/de…' -> 'https://www.janes.com/osint-insights/defence-news/defence/u…'
- Air-to-surface missiles / AS.34: removed live row 3: AS.34 Kormoran / ITA / IOC 1982
- Air-to-surface missiles / AS.34: added, new row 3: AS.34 Kormoran / DEU / IOC 1977 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Air-to-surface missiles / AS.34: added, new row 4: AS.34 Kormoran / ITA / IOC 1982 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Air-to-surface missiles / AS.34: removed live row 5: AS.34 Kormoran 2 / (Italy) / IOC -
- Air-to-surface missiles / AS.34: removed live row 6: AS.34 Kormoran 2 / DEU / IOC -
- Air-to-surface missiles / AS.34: added, new row 6: AS.34 Kormoran 2 / DEU / IOC 1991 (https://de.wikipedia.org/wiki/AS.34_Kormoran ; https://www.…)
- Air-to-surface missiles / BRM-90 row 3 (BRM-90A / (China) / IOC 2012): IOC blank -> 2012; FOC blank -> 2014; Date basis 'n/a; confidence low' -> 'announcement 2012 (third-tier date; no delivery or service …'; Sources / notes blank -> 'https://en.wikipedia.org/wiki/Fire_Snake_(rocket) ; https:/…'
- Air-to-surface missiles / CJ-20: removed live row 3: CJ-20 / (China) / IOC -
- Air-to-surface missiles / CJ-20: removed live row 4: CJ-20 / CHN / IOC -
- Air-to-surface missiles / CJ-20: added, new row 3: CJ-20 / CHN / IOC 2012 (https://csis-website-prod.s3.amazonaws.com/s3fs-public/publ…)
- Air-to-surface missiles / GBU-75 row 3 (GBU-75 / (United States) / IOC 2026): IOC blank -> 2026; Confidence 'Medium' -> 'High'; Date basis 'test 2026; FOC = test + 2; US Navy; fir…' -> 'not yet delivered; dated by its first test (1 Apr 2026; sec…'; Sources / notes 'https://theaviationist.com/2026/08/07/g…' -> 'https://www.boeing.com/features/2026/08/jdam-long-range-ent…'
- Air-to-surface missiles / JL-1: removed live row 3: JL-1 / (China) / IOC -
- Air-to-surface missiles / JL-1: removed live row 4: JL-1 / CHN / IOC 2024
- Air-to-surface missiles / JL-1: added, new row 3: JL-1 / CHN / IOC 2024 (https://www.iiss.org/online-analysis/military-balance/2025/…)
- Air-to-surface missiles / JSM: removed live row 3: JSM / USA / IOC 2026
- Air-to-surface missiles / JSM: removed live row 4: JSM / NOR / IOC -
- Air-to-surface missiles / JSM: added, new row 3: JSM / NOR / IOC 2025 (https://www.regjeringen.no/no/aktuelt/viste-fram-norges-for…)
- Air-to-surface missiles / JSM: removed live row 6: JSM LAND / USA / IOC 2026
- Air-to-surface missiles / JSM: added, new row 5: JSM LAND / NOR / IOC 2025 (https://www.regjeringen.no/no/aktuelt/viste-fram-norges-for…)
- Air-to-surface missiles / KD-63: removed live row 5: KD-63B / (China) / IOC -
- Air-to-surface missiles / KD-63: removed live row 6: KD-63B / CHN / IOC 2013
- Air-to-surface missiles / KD-63: added, new row 5: KD-63B / CHN / IOC 2013 (https://chinese-military-aviation.blogspot.com/p/missiles-i…)
- Air-to-surface missiles / KD-63: removed live row 8: KD-63C / (China) / IOC -
- Air-to-surface missiles / KD-63: added, new row 7: KD-63C / CHN / IOC 2024 (https://chinese-military-aviation.blogspot.com/p/missiles-i…)
- Air-to-surface missiles / Kh-31: removed live row 5: Kh-31M / RUS / IOC 2007
- Air-to-surface missiles / Kh-31: removed live row 6: Kh-31M / DZA / IOC 2007
- Air-to-surface missiles / Kh-31: added, new row 5: Kh-31M / RUS / IOC 2015 (https://tass.ru/armiya-i-opk/3849938 ; https://www.interfax…)
- Air-to-surface missiles / Kh-31: added, new row 10: Kh-31 (variant not stated) / DZA / IOC 2007 (SIPRI Arms Transfers Database: Kh-31M from Russia)
- Air-to-surface missiles / Kh-41 row 3 (Kh-41 / (Soviet Union / Russia) / IOC 1992): IOC blank -> 1992; Confidence 'Medium' -> 'Low'; Date basis 'announcement 1992; FOC = announcement +…' -> 'announcement 1992 (third-tier): air-launched Moskit shown t…'; Sources / notes 'http://oruzhie.info/raketi/266-kh-41-mo…' -> 'https://www.globalsecurity.org/military/world/russia/moskit…'
- Air-to-surface missiles / LD-8 row 3 (LD-8A / (China) / IOC 2024): IOC blank -> 2024; Date basis 'announcement 2024; FOC = announcement +…' -> 'announcement 2024 (third-tier): first unveiled at Zhuhai Ai…'; Sources / notes 'https://news.qq.com/rain/a/20241112A00D…' -> 'https://theaviationist.com/2026/03/19/china-j-16d-ew-jet-pl…'
- Air-to-surface missiles / RB 04: removed live row 5: RB 04D / (Sweden) / IOC -
- Air-to-surface missiles / RB 04: removed live row 6: RB 04D / SWE / IOC -
- Air-to-surface missiles / RB 04: added, new row 5: RB 04D / SWE / IOC 1969 (https://robotmuseum.se/robotar/rb-04d/ ; https://sv.wikiped…)
- Air-to-surface missiles / YJ-1 row 3 (YJ-1 / (China) / IOC 1983): IOC blank -> 1983; First test 1977 -> 1983; Date basis 'test (never in service) 1983; FOC = tes…' -> 'never fielded; dated by its first test (first flight with t…'; Sources / notes 'https://zh.wikipedia.org/wiki/%E9%B9%B0…' -> 'https://zh.wikipedia.org/wiki/%E9%B9%B0%E5%87%BB%E4%B8%80%E…'
- Air-to-surface missiles / YJ-15: removed live row 3: YJ-15 / (China) / IOC -
- Air-to-surface missiles / YJ-15: removed live row 4: YJ-15 / CHN / IOC 2025
- Air-to-surface missiles / YJ-15: added, new row 3: YJ-15 / CHN / IOC 2025 (https://www.globaltimes.cn/page/202509/1342509.shtml ; http…)
- Air-to-surface missiles / YJ-83: removed live row 3: YJ-83KH / (China) / IOC -
- Air-to-surface missiles / YJ-83: removed live row 4: YJ-83KH / CHN / IOC -
- Air-to-surface missiles / YJ-83: added, new row 3: YJ-83KH / CHN / IOC 2017 (http://chinese-military-aviation.blogspot.com/p/missiles-ii…)
- Air-to-surface missiles / YJ-98 row 3 (YJ-98 / (China) / IOC 2022): IOC blank -> 2022; Date basis 'announcement 2022; FOC = announcement +…' -> 'announcement 2022 (third-tier): the AKF-98A debuted at Airs…'; Sources / notes 'https://www.wikiwand.com/en/articles/AK…' -> 'https://www.janes.com/osint-insights/defence-news/defence/u…'
- Bombs / BBM2 row 3 (BBM2 / (China) / IOC 2016): Local designation blank -> 'CS/BBM2 (YL-14)'
- Bombs / GB-1000 row 3 (GB-1000 / (China) / IOC 2012): Local designation blank -> 'TG1000 / GB5'
- Bombs / GB-250 row 3 (GB-250 / (China) / IOC 2012): Local designation blank -> 'TG250 / GB3'; Date basis 'announcement 2012 (third tier, nothing …' -> 'announcement 2012 (third tier, nothing else found): TG250 (…'
- Bombs / GB-3 row 3 (GB-3 / (China) / IOC 2012): Local designation blank -> 'TG250 / GB250'; Date basis 'announcement 2012 (third tier, nothing …' -> 'announcement 2012 (third tier, nothing else found): GB3 = G…'
- Bombs / LS-6 row 5 (LS-6 500kg (ER) / SRB / IOC 2026): Local designation blank -> 'LS-6-500'; IOC blank -> 2026; FOC blank -> 2028; Date basis 'LS-6 photographed on Serbian MiG-29 Mar…' -> 'in service by 2026 (upper bound): the LS-6-500 was first ph…'; Sources / notes 'https://militarnyi.com/en/news/serbian-…' -> 'https://tangosix.rs/2026/11/03/srpski-mig-ovi-29-prikazali-…'
- Bombs / OFAB-100 row 3 (OFAB-100-120 / SUN / IOC 1989): Local designation blank -> 'ОФАБ-100-120'
- Bombs / OFAB-250 row 3 (OFAB-250-270 / SUN / IOC 1959): Local designation blank -> 'ОФАБ-250-270'
- Bombs / RBK-250 row 3 (RBK-250 / SUN / IOC 1960): Local designation blank -> 'РБК-250'
- Bombs / STABO row 3 (STABO / DEU / IOC 1987): Local designation blank -> 'Startbahnbombe'
- Rockets / 90-1 FFAR: removed live row 3: 90-1 FFAR / (China) / IOC -
- Rockets / 90-1 FFAR: added, new row 3: 90-1 FFAR / CHN / IOC 2002 (http://news.sina.com.cn/c/2002-12-23/1156850247.shtml ; htt…)
- Torpedoes / A.244 row 5 (A.244/S / (Italy) / IOC 1982): IOC blank -> 1982; FOC blank -> 1984; Confidence 'Low' -> 'Medium'; Date basis 'n/a; Italian ship/helicopter lists say …' -> 'first delivery to anyone 1982 (SIPRI: Nigeria A244S version…'; Sources / notes 'http://www.airwar.ru/weapon/at/a244.htm…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-re…'
- Torpedoes / Yu-12: removed live row 3: Yu-12 / (China) / IOC -
- Torpedoes / Yu-12: removed live row 4: Yu-12 / CHN / IOC -
- Torpedoes / Yu-12: added, new row 3: Yu-12 / CHN / IOC 2026 (https://www.ctdsb.net/c1476_202612/2921131.html ; https://w…)
- Sonobuoys / SSQ-2: removed live row 3: AN/SSQ-2B / (United States) / IOC -
- Sonobuoys / SSQ-2: added, new row 3: AN/SSQ-2B / USA / IOC 1951 (http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; https://navair…)
- Sonobuoys / SSQ-2: removed live row 5: AN/SSQ-2B / USA / IOC -
- Sonobuoys / SSQ-41: removed live row 6: AN/SSQ-41A / (United States) / IOC -
- Sonobuoys / SSQ-41: removed live row 7: AN/SSQ-41A / USA / IOC -
- Sonobuoys / SSQ-41: added, new row 6: AN/SSQ-41A / USA / IOC 1971 (https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20S…)
- Sonobuoys / SSQ-48: removed live row 3: AN/SSQ-48 / (United States) / IOC -
- Sonobuoys / SSQ-48: added, new row 3: AN/SSQ-48 / USA / IOC 1965 (https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20S…)
- Sonobuoys / SSQ-48: removed live row 5: AN/SSQ-48 / USA / IOC -
- Sonobuoys / SSQ-926: removed live row 3: SSQ-926 / (United Kingdom) / IOC -
- Sonobuoys / SSQ-926: added, new row 3: SSQ-926 / GBR / IOC 2021 (https://www.cobhamultra.com/media/2566/ul6_9659-sonobuoy-re…)
- Pods and racks / LAU-3 row 3 (LAU-3/A / USA / IOC 1966): Sources / notes 'NAVAIR 11-85-5 July 1966 (earlier resea…' -> 'NAVAIR 11-85-5 July 1966 (earlier research notes) ; https:/…'
- Pods and racks / SPS-141 row 3 (SPS-141 / SUN / IOC 1969): Sources / notes 'https://rusdarpa.ru/?p=1197 ; https://1…' -> 'https://rusdarpa.ru/?p=1197 ; https://16va.be/3.3_appui_tac…'
- Countermeasures / Chaff (United States): removed live row 2: heading **Chaff**
- Countermeasures / Chaff (United States): removed live row 3: Chaff / (United States) / IOC -
- Countermeasures / Chaff (United States): removed live row 4: Chaff / USA / IOC -
- Countermeasures / Chaff (United States): added, new row 2: heading **RR-144**
- Countermeasures / Chaff (United States): added, new row 3: RR-144 / USA / IOC 1991 (https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.g…)
- master Air-to-air missiles row 35 (usa_aim-92): ioc blank -> 1987; foc 1992 -> 1990; date_sources 'https://www.globalsecurity.org/military/systems/g…' -> 'https://armyaviationmagazine.com/images/archive/backissues/1990/90_02.pdf ; htt…'; date_basis "approximate (source: '66 OH-58C Army scout helico…" -> 'first fielding Dec 1987: armed OH-58D with ATAS fielded at Ft. Bragg (Operation…'
- master Air-to-air missiles row 46 (usaf_aim-9p-4): date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'; date_basis "first delivery 1986 (SIPRI register: Egypt's 5,00…" -> 'first delivery 1986 (SIPRI: Egypt, 5,000 AIM-9P3 and AIM-9P4 ordered 1984, deli…'
- master Air-to-air missiles row 48 (usn_aim-9s): operators 'ISR, KOR, MYS, SGP, TUR, TWN, USA' -> 'ISR, KOR, MYS, SGP, TUR, TWN'; date_sources 'https://armstransfers.sipri.org/ArmsTransfer/Tran…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; http:/…'; date_basis "first delivery 1993 (SIPRI register: Turkey's 310…" -> 'first delivery 1993 (SIPRI: Turkey, 310 AIM-9S, sale announced Jan 1990, delive…'
- master Air-to-air missiles row 57 (am_aspide_1_air): date_sources 'https://www.aircraftinformation.info/JB_AIF/usaf_…' -> 'https://www.sipri.org/sites/default/files/files/RR/SIPRIRR11.pdf ; https://news…'; date_basis 'designer used: yes; Italian Air Force own use: As…' -> "first delivery 1988: the Italian Air Force's Aspide 1A entered service with the…"
- master Air-to-air missiles row 71 (usn_aim-7e4): ioc blank -> 1975; foc blank -> 1977; date_sources 'https://www.history.navy.mil/content/dam/nhhc/res…' -> 'https://www.history.navy.mil/content/dam/nhhc/research/archives/command-operati…'; date_basis 'n/a; US Navy F-14A Sparrow variant for AWG-9; F-1…' -> 'in service by 1975 (upper bound): VF-14 command history for 1975 reports an AIM…'
- master Air-to-air missiles row 79 (plaaf_pl-12a): ioc blank -> 2016; date_sources 'https://iiss.org/globalassets/media-library---con…' -> 'https://www.iiss.org/globalassets/media-library---content--migration/files/publ…'; date_basis "approximate (source: 'In-service date 2007 (PL-12…" -> 'approximate: IISS says PL-12A (CH-AA-7B) was probably introduced into the inven…'
- master Air-to-air missiles row 82 (is_derby): ioc blank -> 2002; foc 1993 -> 2004; date_sources 'https://www.flightglobal.com/rafael-unveils-open-…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; https:…'; date_basis "approximate (source: 'has been in service for 10 …" -> 'first delivery to anyone = Chile 2002 (SIPRI: 60 Derby for F-5E Tigre III deliv…'
- master Air-to-air missiles row 83 (wp_aa-13): ioc blank -> 1988; date_sources 'https://missilery.info/missile/r37 [first_test,io…' -> 'https://www.testpilot.ru/russia/vympel/r/37/r37.htm ; https://missilery.info/mi…'; date_basis 'test (never in service) 1988; FOC = test + 2; USS…' -> 'never fielded; dated by its first test (K-37 trials began 1988 with 10 ballisti…'
- master Air-to-air missiles row 97 (usn_aim-424): ioc blank -> 2026; date_sources 'https://warsight.com/2026/09/03/a-look-at-the-aim…' -> 'https://www.navy.mil/Resources/Fact-Files/Display-FactFiles/Article/4580867/aim…'; date_basis 'test (never in service) 2026; FOC = test + 2; US …' -> 'not yet in service; dated by its first test (a Navy photo taken April 2026 show…'
- master Air-to-air missiles row 102 (rn_starstreak_air): first_test 1997 -> 1998; ioc blank -> 1998; foc 1999 -> 2000; date_sources 'http://ukarmedforcescommentary.blogspot.com/2011/…' -> 'https://www.army-technology.com/projects/starstreak/ ; https://www.sae.org/pape…'; date_basis 'test (never in service) 1997; FOC = test + 2; Tes…' -> 'never fielded; dated by its first test (Nov 1998: ATASK phase 1 fired six Stars…'
- master Air-to-surface missiles row 3 (plaaf_akf-98): ioc blank -> 2022; date_sources 'https://www.janes.com/osint-insights/defence-news…' -> 'https://www.defensenews.com/battlefield-tech/2022/11/10/china-shows-off-air-lau…'; date_basis 'announcement 2022; FOC = announcement + 2; PLAAF …' -> 'announcement 2022 (third-tier date; no delivery, service or test date published…'
- master Air-to-surface missiles row 4 (plaaf_cj-20): ioc blank -> 2012; foc 2016 -> 2014; date_sources 'https://www.uscc.gov/sites/default/files/Lee%20Fu…' -> 'https://csis-website-prod.s3.amazonaws.com/s3fs-public/publication/161013_China…'; date_basis "approximate (source: USAF testimony Jan 2014: 'PL…" -> 'first fielding 2012, an inference: the USCC 2014 Annual Report (quoted in CSIS/…'
- master Air-to-surface missiles row 5 (plaaf_jl-1): first_test blank -> 2016; ioc blank -> 2024; foc 2027 -> 2026; date_sources 'https://www.iiss.org/online-analysis/military-bal…' -> 'https://www.iiss.org/online-analysis/military-balance/2025/09/chinese-triad-a-n…'; date_basis 'announcement 2025; FOC = announcement + 2; PLAAF …' -> 'deployed by Aug 2024 per a DIA assessment; unveiled at the Sept 2025 parade (II…'
- master Air-to-surface missiles row 26 (plaaf_kd-63c): operators blank -> 'CHN'; ioc blank -> 2024; date_sources 'https://chinese-military-aviation.blogspot.com/p/…' -> 'https://chinese-military-aviation.blogspot.com/p/missiles-ii.html'; date_basis 'announcement 2024; FOC = announcement + 2; PLAAF …' -> 'in service by 2024 (upper bound): blog says an April 2024 video suggested the n…'
- master Air-to-surface missiles row 28 (plan_yj-83kh): ioc blank -> 2017; foc 2012 -> 2019; date_sources 'https://www.defensemedianetwork.com/stories/china…' -> 'http://chinese-military-aviation.blogspot.com/p/missiles-iii.html ; http://mil.…'; date_basis 'announcement 2010; FOC = announcement + 2; Domest…' -> 'in service by 2017 (upper bound): blog says an April 2017 image shows YJ-83KH i…'
- master Air-to-surface missiles row 39 (usaf_agm-65d2): ioc blank -> 2007; foc blank -> 2009; date_sources 'http://www.designation-systems.info/dusrm/m-65.ht…' -> 'https://ammochiefs.com/wp-content/uploads/2008/04/15th_edition_dec071.pdf ; htt…'; date_basis 'n/a; US (USAF); D-2 is an upgrade of AGM-65D (fir…' -> 'in service by 2007 (upper bound): AMMO Chiefs Association Dec 2007 newsletter (…'
- master Air-to-surface missiles row 45 (usn_jsm): country 'United States' -> 'Norway'; operators 'NOR, USA' -> 'NOR'; ioc 2026 -> 2025; foc 2028 -> 2027; date_sources 'https://www.kongsberg.com/news/news-archive/2024/…' -> 'https://www.regjeringen.no/no/aktuelt/viste-fram-norges-forste-nye-supermissil-…'; date_basis 'projected 2026; FOC = projected + 2; Imported fro…' -> 'first delivery 28 Apr 2025 (the first JSM handed to the Royal Norwegian Air For…'; notes: appends 'Moved to Norway 2026-12-14: the designer is Norway, not United States (owner, Dec 2026).'
- master Air-to-surface missiles row 46 (usn_jsm_land): country 'United States' -> 'Norway'; operators 'USA' -> 'NOR'; ioc 2026 -> 2025; foc 2028 -> 2027; date_sources 'https://www.kongsberg.com/newsroom/news-archive/2…' -> 'https://www.regjeringen.no/no/aktuelt/viste-fram-norges-forste-nye-supermissil-…'; date_basis 'projected 2026; FOC = projected + 2; US buyer is …' -> 'first delivery 28 Apr 2025 (the first JSM handed to the Royal Norwegian Air For…'; notes: appends 'Moved to Norway 2026-12-14: the designer is Norway, not United States (owner, Dec 2026).'
- master Air-to-surface missiles row 51 (plaaf_kd-63b): ioc blank -> 2013; date_sources 'https://chinese-military-aviation.blogspot.com/p/…' -> 'https://chinese-military-aviation.blogspot.com/p/missiles-ii.html ; http://mil.…'; date_basis "approximate (source: 'first observed Feb 2013'; b…" -> "in service by 2013 (upper bound): blog reported Feb 2013 that KD-63B 'has enter…"
- master Air-to-surface missiles row 53 (pla_yj-1): first_test 1977 -> 1983; ioc blank -> 1983; date_sources 'https://zh.wikipedia.org/wiki/%E9%B9%B0%E5%87%BB%…' -> 'https://zh.wikipedia.org/wiki/%E9%B9%B0%E5%87%BB%E4%B8%80%E5%8F%B7 (citing 中国飞航…'; date_basis 'test (never in service) 1983; FOC = test + 2; Nev…' -> 'never fielded; dated by its first test (first flight with the CF-08 ramjet, 24 …'
- master Air-to-surface missiles row 55 (plan_yj-15): ioc blank -> 2025; date_sources 'https://www.news.cn/politics/20250903/407e8fafa79…' -> 'https://www.globaltimes.cn/page/202509/1342509.shtml ; https://theaviationist.c…'; date_basis 'announcement 2025; FOC = announcement + 2; PLAN/P…' -> 'in service by 2025 (upper bound): first seen Aug 2025 parade rehearsal and show…'
- master Air-to-surface missiles row 59 (plaaf_yj-98): ioc blank -> 2022; date_sources 'https://www.wikiwand.com/en/articles/AKF-98 [ioc]…' -> 'https://www.janes.com/osint-insights/defence-news/defence/update-airshow-china-…'; date_basis 'announcement 2022; FOC = announcement + 2; Debute…' -> 'announcement 2022 (third-tier): the AKF-98A debuted at Airshow China (Zhuhai) N…'
- master Air-to-surface missiles row 64 (am_as34): country 'Italy' -> 'Germany'; operators 'ITA' -> 'DEU, ITA'; first_test 1970 -> 1969; ioc 1982 -> 1977; foc 1984 -> 1979; date_sources 'https://it.wikipedia.org/wiki/AS.34_Kormoran [ioc…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=1081 ; ht…'; date_basis 'first delivery 1982; FOC = IOC + 2; SIPRI registe…' -> 'first delivery 1977: Forecast International says first production rounds delive…'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- master Air-to-surface missiles row 65 (am_as34_2): country 'Italy' -> 'Germany'; ioc blank -> 1991; foc blank -> 1993; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://de.wikipedia.org/wiki/AS.34_Kormoran ; https://www.flugzeug-lexikon.de/…'; date_basis 'n/a; Italy never procured Kormoran 2. Italy bough…' -> 'designer is Germany (MBB/Aerospatiale): first of about 140 Kormoran 2 put into …'; notes: appends 'Moved to Germany 2026-12-14: the designer is Germany, not Italy (owner, Dec 2026).'
- master Air-to-surface missiles row 77 (wp_as-27): ioc blank -> 1992; date_sources 'http://oruzhie.info/raketi/266-kh-41-moskit [ioc,…' -> 'https://www.globalsecurity.org/military/world/russia/moskit.htm ; http://oruzhi…'; date_basis 'announcement 1992; FOC = announcement + 2; Russia…' -> 'announcement 1992 (third-tier): air-launched Moskit shown to CIS leaders Feb 19…'
- master Air-to-surface missiles row 79 (swe_rb04d): ioc blank -> 1969; foc 1969 -> 1971; date_sources 'https://robotmuseum.se/robotar/rb-04d/ [ioc] http…' -> 'https://robotmuseum.se/robotar/rb-04d/ ; https://sv.wikipedia.org/wiki/Robot_04…'; date_basis "approximate (source: 'I slutet av 1960-talet infö…" -> 'in service by 1969 (upper bound): Rb 04C missiles upgraded with new KR 16D2 mot…'
- master Air-to-surface missiles row 89 (usn_gbu-75_jdam_lr): ioc blank -> 2026; date_sources 'https://theaviationist.com/2026/08/07/gbu-75-jdam…' -> 'https://www.boeing.com/features/2026/08/jdam-long-range-enters-initial-producti…'; date_basis 'test 2026; FOC = test + 2; US Navy; first flight …' -> 'not yet delivered; dated by its first test (1 Apr 2026; second test 3 Apr 2026,…'
- master Air-to-surface missiles row 91 (plaaf_akf-98a): ioc blank -> 2022; date_sources 'https://www.janes.com/osint-insights/defence-news…' -> 'https://www.janes.com/osint-insights/defence-news/defence/update-airshow-china-…'; date_basis 'announcement 2022; FOC = announcement + 2; PLAAF …' -> 'announcement 2022 (third-tier date; no delivery, service or test date published…'
- master Air-to-surface missiles row 92 (plaaf_ld-8a, plaaf_ld-8a_s): ioc blank -> 2024; date_sources 'https://news.qq.com/rain/a/20241112A00D1U00 [ioc]…' -> 'https://theaviationist.com/2026/03/19/china-j-16d-ew-jet-pl-15-aam ; https://ne…'; date_basis 'announcement 2024; FOC = announcement + 2; Domest…' -> 'announcement 2024 (third-tier): first unveiled at Zhuhai Airshow Nov 2024; Marc…'
- master Air-to-surface missiles row 103 (usn_agm-45): ioc blank -> 1973; foc 1972 -> 1975; date_sources 'http://www.designation-systems.info/dusrm/m-45.ht…' -> 'http://designation-systems.net/dusrm/m-45.html ; https://www.forecastinternatio…'; date_basis "approximate (source: 'introduced in the early 197…" -> 'in service by 1973 (upper bound): introduced in the early 1970s (designation-sy…'
- master Air-to-surface missiles row 112 (plaaf_hs-90a): ioc blank -> 2012; foc blank -> 2014; date_sources blank -> 'https://en.wikipedia.org/wiki/Fire_Snake_(rocket) ; https://news.qq.com/rain/a/…'; date_basis 'n/a; confidence low' -> 'announcement 2012 (third-tier date; no delivery or service date found): the 90 …'
- master Bombs row 65 (plaaf_gb-250): date_basis 'announcement 2012 (third tier, nothing else found…' -> 'announcement 2012 (third tier, nothing else found): TG250 (later GB250/GB3) sho…'
- master Bombs row 66 (plaaf_gb-3): date_basis 'announcement 2012 (third tier, nothing else found…' -> 'announcement 2012 (third tier, nothing else found): GB3 = GB250 = TG250, shown …'
- master Rockets row 7 (plaaf_90-ⅰ_rocket): operators blank -> 'CHN'; ioc blank -> 2002; foc blank -> 2004; date_sources 'https://mil.sina.cn/sd/2019-02-22/detail-ihrfqzka…' -> 'http://news.sina.com.cn/c/2002-12-23/1156850247.shtml ; https://www.xairforces.…'; date_basis "n/a; Chinese-made; the PLA aviation's standard ro…" -> 'in service by 2002 (upper bound, a loose one: probably in use well before 2002;…'
- master Torpedoes row 18 (plan_yu-12_air, plan_yu-12_ship): ioc blank -> 2026; foc 2027 -> 2028; date_sources 'https://www.sina.cn/news/detail/5204992443288782.…' -> 'https://www.ctdsb.net/c1476_202612/2921131.html ; https://www.thepaper.cn/newsD…'; date_basis 'announcement (first public showing, 3 Sept 2025 p…' -> 'in service by 2026 (upper bound): PLAN official equipment line-up (Dec 2, 2026,…'
- master Torpedoes row 22 (mm_a244s_air, it_a-244s_air): ioc blank -> 1982; foc blank -> 1984; date_sources 'http://www.airwar.ru/weapon/at/a244.html [nation_…' -> 'SIPRI Arms Transfers register (local file c27b6a5c-trade-register.csv) ; http:/…'; date_basis "n/a; Italian ship/helicopter lists say only 'A244…" -> 'first delivery to anyone 1982 (SIPRI: Nigeria A244S version for Lynx ASW helico…'
- master Sonobuoys row 35 (alm_ssq-926): operators blank -> 'GBR'; ioc blank -> 2021; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'https://www.cobhamultra.com/media/2566/ul6_9659-sonobuoy-ref-card-issue-2021.pd…'; date_basis 'sonobuoy research: SSQ-926 (research sheet Sonobu…' -> 'in service by 2021 (upper bound): Ultra Electronics Sonobuoy Reference Guide is…'
- master Sonobuoys row 87 (alm_ssq-2): ioc blank -> 1951; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'http://jproc.ca/rrp/rrp3/avenger_ssq2.html ; https://navairdevcen.org/PDF/THE%2…'; date_basis 'sonobuoy research: SSQ-2B (research sheet Sonobuo…' -> 'in service by 1951 (upper bound): Royal Canadian Navy manual for SSQ-2B transmi…'
- master Sonobuoys row 102 (alm_ssq-41a): ioc blank -> 1971; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20SONOBUOY.pdf ; Milita…'; date_basis 'sonobuoy research: SSQ-41A (research sheet Sonobu…' -> 'in service by 1971 (upper bound): Military Specification Sonobuoy AN/SSQ-41A MI…'
- master Sonobuoys row 105 (alm_ssq-48): ioc blank -> 1965; date_sources 'Sonobuoy research sheet https://claude.ai/artifac…' -> 'https://navairdevcen.org/PDF/THE%20EVOLUTION%20OF%20THE%20SONOBUOY.pdf (Holler,…'; date_basis 'sonobuoy research: SSQ-48 (research sheet Sonobuo…' -> 'in service by 1965 (upper bound): US Navy operating handbook NAVWEPS 16-30SSQ25…'
- master Countermeasures row 6 (usn_rr144_chaff): ioc blank -> 1991; foc blank -> 1993; date_sources 'https://www.globalsecurity.org/military/library/p…' -> 'https://www.gao.gov/assets/nsiad-98-219.pdf ; https://www.globalsecurity.org/mi…'; date_basis 'n/a; US Navy aircraft chaff cartridge for AN/ALE-…' -> 'in service by 1991 (upper bound): GAO NSIAD-98-219 Table II.2 reports 34,593 RR…'
- workbook 02 Glossary row 24 (AS.34): Designer country (B) 'Italy' -> 'Germany' (master Glossary: the same in C)
- workbook 02 Glossary row 36 (JSM): Designer country (B) 'United States' -> 'Norway'; Operators (E) removes USA (master Glossary: the same in C / D)
- workbook 04 Glossary row 7 (90-1 FFAR): Operators (E) adds CHN (master Glossary: the same in D)
- workbook 07 Glossary row 50 (SSQ-926): Operators (E) adds GBR (master Glossary: the same in D)
- workbook 09 Glossary row 4 (Chaff (United States)): Designations (D) 'Chaff' -> 'RR-144'

## Counts

- Page row lines: 47 removed, 29 added, 28 rewritten.
- Master rows with changed cells: 41; block sorts: 2.
- Glossary rows changed: 5.
- Results: 49 applied, 0 not applied, 29 dropped. Corrections: 41 applied, 0 rejected.

