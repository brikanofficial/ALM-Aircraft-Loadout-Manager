# Round 2: edits for the live sheets

Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, each on the latest revision.

Base: the live state after the fix wave. `famref.replay.replay_fixwave` rebuilds it (the fix wave's model from its frozen data, data/as_fixwave; tests: it reproduces every out/fixwave file cell for cell, and the sent files applied to the state before give the same pages, Glossaries and master). Every edit below is a diff from that state.

Inputs: results `research/round2/results/r2_01.tsv`, `research/round2/results/r2_02.tsv`, `research/round2/results/r2_03.tsv`, `research/round2/results/r2_04.tsv`, `research/round2/results/r2_05.tsv`, `research/round2/results/r2_06_juli.tsv`, `research/round2/phase_b_results.tsv`; corrections `research/round2/corrections.tsv`; drops `research/round2/drop.tsv`; decision tags `research/round2/decisions.tsv`.

Built with: `python3 -m famref.round2 build research/round2/results/r2_01.tsv research/round2/results/r2_02.tsv research/round2/results/r2_03.tsv research/round2/results/r2_04.tsv research/round2/results/r2_05.tsv research/round2/results/r2_06_juli.tsv research/round2/phase_b_results.tsv`

| File | Target | Send on revision | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `master.json` | master list (category tabs) | 225 | 2 | 39 | 55 | 81 | 0 | 0 |
| `glossary_master.json` | master list, Glossary tab | 225 | 1 | 7 | 7 | 8 | 0 | 0 |
| `01.json` | workbook 01 Air-to-air missiles | 24 | 1 | 12 | 18 | 63 | 2 | 0 |
| `02.json` | workbook 02 Air-to-surface missiles | 24 | 1 | 27 | 42 | 162 | 3 | 2 |
| `03.json` | workbook 03 Bombs | 20 | 1 | 4 | 7 | 15 | 1 | 0 |
| `08.json` | workbook 08 Pods and racks | 20 | 1 | 20 | 33 | 100 | 0 | 4 |

Workbooks 04, 05, 06, 07, 09, 10 do not change. `master.json` sends its cell writes first; its last update re-sorts the touched guidance blocks (read the writes back before it). `glossary_master.json` also goes to the master list (its Glossary tab): send it after `master.json`, on the revision that one ends on. In each workbook file the page edits come first (each sheet bottom-up), then the Glossary writes (B Designer country, E Operators). New heading rows take row 2's heading format with copyCells.

## Step 1: the owner's decisions (phase A) (decision 11 of PHASE-B.md)

Data changed since the fix wave (data/as_fixwave -> data/):

- `data/designers.tsv` + AS.11 | France
- `data/designers.tsv` + AS.12 | France
- `data/designers.tsv` + CLDP | France
- `data/designation_designers.tsv` + AIM-9L/I | Germany
- `data/designer_moves.tsv` + Air-to-surface missiles | gre_as11 | Greece | France | fr_as11 | Nord Aviation | 2026-12-14 | Brikan (card, Dec 14): AS.11 is French; the hidden sheet's French…
- `data/designer_moves.tsv` + Air-to-surface missiles | gre_as12 | Greece | France | fr_as12 | Nord Aviation | 2026-12-14 | Brikan (card, Dec 14): AS.12 is French; the hidden sheet's French…
- `data/designer_moves.tsv` + Pods and racks | am_cldp | Italy | France | fr_tv-ct_cldp | Thomson-CSF | 2026-12-14 | Brikan (card, Dec 14): the CLDP is French (Thomson-CSF); the hidden shee…
- `data/family_overrides.tsv` + fr_tv-ct_cldp | CLDP | # round 2 (Brikan, Dec 14): the unnamed French hidden-sheet pod is the Thomson-CSF CLDP (PDL-CT), on the CLDP page as its designer row
- `data/designation_aliases.tsv` + CLDP | fr_tv-ct_cldp | CLDP | variant | round 2 (Brikan, Dec 14): the unnamed French hidden-sheet row is the master's CLDP
- `data/hidden_no_page.tsv` - fr_tv-ct_cldp | unnamed French row; probably the Thomson-CSF CLDP, whose master row (am_cldp) is filed under Italy: left for the controller to decide

Designer moves (data/designer_moves.tsv):

- Air-to-surface missiles row 18 (gre_as11): Greece -> France; dates 1956/1956/1958 (first test/IOC/FOC) from the designer row fr_as11 on Air-to-surface missiles / AS.11; Greece's row stays an operator row (1969). Brikan (card, Dec 14): AS.11 is French; the hidden sheet's French row is its designer row
- Air-to-surface missiles row 19 (gre_as12): Greece -> France; dates 1957/1960/1962 (first test/IOC/FOC) from the designer row fr_as12 on Air-to-surface missiles / AS.12; Greece's row stays an operator row (1975). Brikan (card, Dec 14): AS.12 is French; the hidden sheet's French row is its designer row
- Pods and racks row 31 (am_cldp): Italy -> France; dates 1988/1993/1995 (first test/IOC/FOC) from the designer row fr_tv-ct_cldp on Pods and racks / CLDP; Italy's row stays an operator row (1992). Brikan (card, Dec 14): the CLDP is French (Thomson-CSF); the hidden sheet's French row is its designer row

Changes (row numbers before and after this step):

- Air-to-air missiles / AIM-9: removed before row 120: AIM-9L/I / USA / IOC -
- Air-to-air missiles / AIM-9: added, after row 120: AIM-9L/I / (Germany) / IOC - (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Air-to-air missiles / AIM-9: removed before row 125: AIM-9L/I / (Germany) / IOC -
- Air-to-surface missiles / AS.11: added, after row 3: AS.11 / FRA / IOC 1956 (hidden sheet, from Air-to-surface missiles row 17; https://…)
- Air-to-surface missiles / AS.11: removed before row 4: AS.11 / FRA / IOC 1956
- Air-to-surface missiles / AS.12: added, after row 3: AS.12 / FRA / IOC 1960 (hidden sheet, from Air-to-surface missiles row 18; https://…)
- Air-to-surface missiles / AS.12: removed before row 4: AS.12 / FRA / IOC 1960
- Pods and racks / CLDP: added, after row 3: CLDP / FRA / IOC 1993 (hidden sheet, from Pods and racks row 36; https://eurosae.c…)
- master Air-to-surface missiles row 18 (gre_as11): country 'Greece' -> 'France'; first_test blank -> 1956; ioc 1969 -> 1956; foc 1971 -> 1958; date_sources 'https://www.sipri.org/sites/default/files/SIPRI%2…' -> 'https://en.wikipedia.org/wiki/SS.11 [ioc] https://eurosae.com/wp-content/upload…'; date_basis 'first delivery 1969; FOC = IOC + 2; Imported from…' -> 'service entry 1956; FOC = IOC + 2; Domestic; French Army/Air Force 1956 (first …'; notes: appends "Moved to France 2026-12-14 (designer: Nord Aviation); Greece's dates are on its operator row."
- master Air-to-surface missiles row 19 (gre_as12): country 'Greece' -> 'France'; first_test blank -> 1957; ioc 1975 -> 1960; foc 1977 -> 1962; date_sources 'https://www.sipri.org/sites/default/files/SIPRI%2…' -> 'https://encyclopedie-des-armes.com/index.php/aviation/air-mer/1357-aerospatiale…'; date_basis 'first delivery 1975; FOC = IOC + 2; SIPRI registe…' -> 'service entry 1960; FOC = IOC + 2; Domestic; French Navy (Aeronavale) air-to-su…'; notes: appends "Moved to France 2026-12-14 (designer: Nord Aviation); Greece's dates are on its operator row."
- master Pods and racks row 31 (am_cldp): country 'Italy' -> 'France'; operators 'ITA' -> 'FRA, ITA'; first_test blank -> 1988; ioc 1992 -> 1993; foc 1994 -> 1995; date_sources 'http://sistemasdearmas.com.br/ca/pdl04seggeneurop…' -> 'https://eurosae.com/wp-content/uploads/2025/05/Bonnet_Avions_militaires_II.pdf …'; date_basis 'service entry 1992; FOC = IOC + 2; Italian Air Fo…' -> 'first delivery 1993; Delivered with the first six Mirage 2000D R1N1L (29 Jul 19…'; notes: appends "Moved to France 2026-12-14 (designer: Thomson-CSF); Italy's dates are on its operator row."
- workbook 02 Glossary row 22 (AS.11): Designer country (B) 'Greece' -> 'France' (master Glossary: the same in C)
- workbook 02 Glossary row 23 (AS.12): Designer country (B) 'Greece' -> 'France' (master Glossary: the same in C)
- workbook 08 Glossary row 34 (CLDP): Designer country (B) 'Italy' -> 'France'; Operators (E) adds FRA (master Glossary: the same in C / D)

## Phase B, by decision

Each line below is one applied result or correction line; its changes are listed with the row numbers just before and after that line (the live row numbers are under "Live sheet changes").

### Decision 1: RB24J stays AIM-9P-3 with Sweden 1977: no change

- No line is tagged with this number; see its title.

### Decision 2: LAU-68: the US row becomes LAU-68D/A (its own heading, 1985/1987, r2_03 sources); Australia's 1969 row under plain LAU-68 (no master Name change: decision 16)

- correction line 2: move_row 08 / LAU-68 / usn_lau-68 / USA = 'LAU-68D/A': row moved to new heading 'LAU-68D/A'; research-pending designer row (USA) added under 'usn_lau-68'
  - Pods and racks / LAU-68: added, after row 2: heading **LAU-68D/A**
  - Pods and racks / LAU-68: added, after row 3: LAU-68D/A / USA / IOC 1985 (https://www.globalsecurity.org/military/library/policy/navy…)
  - Pods and racks / LAU-68 row 3 (usn_lau-68 / USA / IOC -): IOC 1985 -> blank; FOC 1988 -> blank; Store(s) in game 'usn_lau-68' -> blank; Date basis 'first delivery 1985; FOC = IOC + 2; US …' -> blank; Sources / notes 'https://www.globalsecurity.org/military…' -> 'designer dates: research pending'
- correction line 3: move_row 08 / LAU-68 / usn_lau-68 / AUS = 'LAU-68': row moved to new heading 'LAU-68'; heading 'usn_lau-68' removed (no rows left); research-pending designer row (USA) added under 'LAU-68'
  - Pods and racks / LAU-68: added, after row 2: heading **LAU-68**
  - Pods and racks / LAU-68: added, after row 3: LAU-68 / USA / IOC - (designer dates: research pending)
  - Pods and racks / LAU-68: added, after row 4: LAU-68 / AUS / IOC 1969 (hidden sheet, from Pods and racks row 118; https://fsb.raaf…)
  - Pods and racks / LAU-68: removed before row 4: heading **usn_lau-68**
  - Pods and racks / LAU-68: removed before row 5: usn_lau-68 / USA / IOC -
  - Pods and racks / LAU-68: removed before row 6: usn_lau-68 / AUS / IOC 1969
- correction line 4: set 08 / LAU-68 / LAU-68D/A / USA foc = '1987': foc 1988 -> 1987; master usn_lau-68
  - Pods and racks / LAU-68 row 6 (LAU-68D/A / USA / IOC 1985): FOC 1988 -> 1987
  - master Pods and racks row 107 (usn_lau-68): foc 1988 -> 1987
- correction line 5: set 08 / LAU-68 / LAU-68D/A / USA sources = 'https://www.globalsecurity.org/military/systems/aircraft/systems/lau-…': sources 'https://www.globalsecurity.org/military/library/policy/navy/ntsp/rock…' -> 'https://www.globalsecurity.org/military/systems/aircraft/systems/lau-…'; master usn_lau-68
  - Pods and racks / LAU-68 row 6 (LAU-68D/A / USA / IOC 1985): Sources / notes 'https://www.globalsecurity.org/military…' -> 'https://www.globalsecurity.org/military/systems/aircraft/sy…'
  - master Pods and racks row 107 (usn_lau-68): date_sources 'https://www.globalsecurity.org/military/library/p…' -> 'https://www.globalsecurity.org/military/systems/aircraft/systems/lau-hydra-19.h…'
- correction line 6: set 08 / LAU-68 / LAU-68D/A / USA date_basis = 'Only dated delivery evidence found is for the thermally protected LAU…': date_basis 'first delivery 1985; FOC = IOC + 2; US Navy; NTSP: full production of…' -> 'Only dated delivery evidence found is for the thermally protected LAU…'; master usn_lau-68
  - Pods and racks / LAU-68 row 6 (LAU-68D/A / USA / IOC 1985): Date basis 'first delivery 1985; FOC = IOC + 2; US …' -> 'Only dated delivery evidence found is for the thermally pro…'
  - master Pods and racks row 107 (usn_lau-68): date_basis 'first delivery 1985; FOC = IOC + 2; US Navy; NTSP…' -> 'Only dated delivery evidence found is for the thermally protected LAU-68D/A: fu…'

### Decision 3: Penguin Mk 2 Mod 7: the two USA rows merged (their dates, basis and sources: decision 14)

- correction line 8: merge 02 / Penguin / Penguin Mk 2 Mod 7 / USA = 'keep=1991;hidden sheet': kept IOC 1991; it takes the deleted rows' sources; deleted USA 1991 (SIPRI Arms Transfers Database: Penguin-2 from Norway)
  - Air-to-surface missiles / Penguin: removed before row 13: Penguin Mk 2 Mod 7 / USA / IOC 1991
  - Air-to-surface missiles / Penguin: removed before row 14: Penguin Mk 2 Mod 7 / USA / IOC 1991
  - Air-to-surface missiles / Penguin: added, after row 13: Penguin Mk 2 Mod 7 / USA / IOC 1991 (hidden sheet, from Air-to-surface missiles row 101; https:/…)

### Decision 4: GBU-49: one France row 2007/2009 (French Navy first; Air Force 2009); the US designer row 2007/2009, first delivery anywhere, and its master row mr_gripen_gbu49

- correction line 17: merge 03 / GBU-49 / GBU-49 / FRA = 'keep=2009': kept IOC 2009; it takes the deleted rows' sources; deleted FRA 2005 (hidden sheet, from Bombs row 27; https://raytheon.mediaroom.)
  - Bombs / GBU-49: removed before row 4: GBU-49 / FRA / IOC 2005
  - Bombs / GBU-49: removed before row 5: GBU-49 / FRA / IOC 2009
  - Bombs / GBU-49: added, after row 4: GBU-49 / FRA / IOC 2009 (hidden sheet, from Bombs row 32; https://ottawacitizen.com/…)
- correction line 18: set 03 / GBU-49 / GBU-49 / FRA ioc = '2007': ioc 2009 -> 2007 (page only)
  - Bombs / GBU-49 row 4 (GBU-49 / FRA / IOC 2007): IOC 2009 -> 2007
- correction line 19: set 03 / GBU-49 / GBU-49 / FRA foc = '2009': foc 2011 -> 2009 (page only)
  - Bombs / GBU-49 row 4 (GBU-49 / FRA / IOC 2007): FOC 2011 -> 2009
- correction line 20: set 03 / GBU-49 / GBU-49 / FRA date_basis = 'first delivery 2007: French Navy Super Etendard Modernise (EP2 IOC 20…': date_basis 'first delivery 2009; FOC = IOC + 2; Row is the French Air Force mod: …' -> 'first delivery 2007: French Navy Super Etendard Modernise (EP2 IOC 20…' (page only)
  - Bombs / GBU-49 row 4 (GBU-49 / FRA / IOC 2007): Date basis 'first delivery 2009; FOC = IOC + 2; Row…' -> 'first delivery 2007: French Navy Super Etendard Modernise (…'
- correction line 21: set 03 / GBU-49 / GBU-49 / FRA sources = 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…': sources 'hidden sheet, from Bombs row 32; https://ottawacitizen.com/news/natio…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…' (page only)
  - Bombs / GBU-49 row 4 (GBU-49 / FRA / IOC 2007): Sources / notes 'hidden sheet, from Bombs row 32; https:…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…'
- correction line 22: set 03 / GBU-49 / GBU-49 / USA ioc = '2007': ioc 2018 -> 2007; master mr_gripen_gbu49
  - Bombs / GBU-49 row 3 (GBU-49 / USA / IOC 2007): IOC 2018 -> 2007
  - master Bombs row 76 (mr_gripen_gbu49): ioc 2018 -> 2007
- correction line 23: set 03 / GBU-49 / GBU-49 / USA foc = '2009': foc 2020 -> 2009; master mr_gripen_gbu49
  - Bombs / GBU-49 row 3 (GBU-49 / USA / IOC 2007): FOC 2020 -> 2009
  - master Bombs row 76 (mr_gripen_gbu49): foc 2020 -> 2009
- correction line 24: set 03 / GBU-49 / GBU-49 / USA date_basis = 'first delivery to anyone: French Navy Super Etendard Modernise, EP2 I…': date_basis 'first guidance kits delivered to USAF Jan 2018 for F-35A (400 kits); …' -> 'first delivery to anyone: French Navy Super Etendard Modernise, EP2 I…'; master mr_gripen_gbu49
  - Bombs / GBU-49 row 3 (GBU-49 / USA / IOC 2007): Date basis 'first guidance kits delivered to USAF J…' -> 'first delivery to anyone: French Navy Super Etendard Modern…'
  - master Bombs row 76 (mr_gripen_gbu49): date_basis 'first guidance kits delivered to USAF Jan 2018 fo…' -> 'first delivery to anyone: French Navy Super Etendard Modernise, EP2 IOC 2007 (R…'
- correction line 25: set 03 / GBU-49 / GBU-49 / USA sources = 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…': sources 'https://www.military.com/dodbuzz/2017/12/01/air-force-taps-raytheon-b…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…'; master mr_gripen_gbu49
  - Bombs / GBU-49 row 3 (GBU-49 / USA / IOC 2007): Sources / notes 'https://www.military.com/dodbuzz/2017/1…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…'
  - master Bombs row 76 (mr_gripen_gbu49): date_sources 'https://www.military.com/dodbuzz/2017/12/01/air-f…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.prnewswire…'; notes: …'military.com; af.mil.' -> …'raytheon.mediaroom.com; prnewswire.com; webarchive.nationalarchives.gov.uk; strategypage.com; airforce-technology.com; fr.wikipedia.org.'

### Decision 5: Meteor Spain: IOC 2014 kept, FOC 2020, operational on Eurofighter Jan 2022

- correction line 26: set 01 / Meteor / Meteor / ESP foc = '2020': foc 2022 -> 2020 (page only)
  - Air-to-air missiles / Meteor row 4 (Meteor / ESP / IOC 2014): FOC 2022 -> 2020
- correction line 27: set 01 / Meteor / Meteor / ESP date_basis = 'first delivery 2014 (100 Meteor delivered 2014-2020, production missi…': date_basis 'first delivery 2014; Spain: 100 missiles delivered 2014-2020; declare…' -> 'first delivery 2014 (100 Meteor delivered 2014-2020, production missi…' (page only)
  - Air-to-air missiles / Meteor row 4 (Meteor / ESP / IOC 2014): Date basis 'first delivery 2014; Spain: 100 missile…' -> 'first delivery 2014 (100 Meteor delivered 2014-2020, produc…'
- correction line 28: set 01 / Meteor / Meteor / ESP sources = 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…': sources 'hidden sheet, from Air-to-air missiles row 106; https://fly-news.es/d…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…' (page only)
  - Air-to-air missiles / Meteor row 4 (Meteor / ESP / IOC 2014): Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor …'

### Decision 6: Marte ER: the designer row Italy, designer used: no (ITA out of G); the Qatar row. Its dates are ruling 17's, so its lines are under decision 17

- No line is tagged with this number; see its title.

### Decision 7: AIM-9L/I 1989/1991 Low (designer used: yes, DEU in G); the AIM-9JULI part is dropped (ruling 21)

- result phase_b_results.tsv: designer_dates AIM-9 / AIM-9L/I DEU: designer row under AIM-9L/I on Air-to-air missiles / AIM-9 (None/1989 -> 1989/1991, code DEU); master rows ger_aim-9l-i
  - Air-to-air missiles / AIM-9: removed before row 120: AIM-9L/I / (Germany) / IOC -
  - Air-to-air missiles / AIM-9: added, after row 120: AIM-9L/I / DEU / IOC 1989 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
  - master Air-to-air missiles row 12 (ger_aim-9l-i): operators 'EGY, KOR, PHL, UKR' -> 'DEU, EGY, KOR, PHL, UKR'; ioc blank -> 1989; foc 1989 -> 1991; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=370 ; For…'; date_basis "approximate (source: 'supplied by BGT since the l…" -> 'in Luftwaffe service since the late 1980s (Forecast International 1996); 1997 p…'

### Decision 8: Litening (Israel designer) 1994/1996 Medium from r2_05 (r2_02's 1995 line dropped)

- result r2_05.tsv: designer_dates Litening / AN/AAQ-28 Litening ISR: filled the pending designer row under Litening; master rows usaf_aaq-28_litening, usn_aaq-28_litening; also the pending moved rows mr_gripen_litening, spa_litening
  - Pods and racks / Litening row 3 (Litening / ISR / IOC 1994): IOC blank -> 1994; FOC blank -> 1996; Confidence 'Low' -> 'Medium'; Date basis blank -> 'designer used: yes; Rafael history says Litening began flyi…'; Sources / notes 'designer dates: research pending' -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7…'
  - master Pods and racks row 27 (usaf_aaq-28_litening, usn_aaq-28_litening): operators 'USA' -> 'ISR, USA'; ioc blank -> 1994; foc blank -> 1996; date_sources blank -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7%A0%D7%99%D7%A0%D7%9…'; date_basis blank -> 'designer used: yes; Rafael history says Litening began flying in the IAF at the…'; notes: …'research pending.' -> …'he.rafael.co.il; aviationweek.com; af.mil.'
  - master Pods and racks row 28 (mr_gripen_litening): operators 'SWE' -> 'ISR, SWE'; ioc blank -> 1994; foc blank -> 1996; date_sources blank -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7%A0%D7%99%D7%A0%D7%9…'; date_basis blank -> 'designer used: yes; Rafael history says Litening began flying in the IAF at the…'; notes: …'research pending.' -> …'he.rafael.co.il; aviationweek.com; af.mil.'
  - master Pods and racks row 29 (spa_litening): operators 'ESP' -> 'ESP, ISR'; ioc blank -> 1994; foc blank -> 1996; date_sources blank -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7%A0%D7%99%D7%A0%D7%9…'; date_basis blank -> 'designer used: yes; Rafael history says Litening began flying in the IAF at the…'; notes: …'research pending.' -> …'he.rafael.co.il; aviationweek.com; af.mil.'
  - workbook 08 Glossary row 53 (Litening): Operators (E) adds ISR (master Glossary: the same in D)
  - Pending moved rows this line also filled (decision 19: kept as built; G takes the designer's own code when designer used: yes): Pods and racks row 28 (mr_gripen_litening): G 'SWE' -> 'ISR, SWE', O/P blank/blank -> 1994/1996; Pods and racks row 29 (spa_litening): G 'ESP' -> 'ESP, ISR', O/P blank/blank -> 1994/1996

### Decision 9: HMP-250: KOR operator row (Medium, no dates) from r2_05

- result r2_05.tsv: operators HMP-250 / bel_hmp-250 KOR: new row under bel_hmp-250 on Pods and racks / HMP-250
  - Pods and racks / HMP-250: added, after row 4: bel_hmp-250 / KOR / IOC - (https://www.dtaq.re.kr/out/file/20101224/airforce-04.pdf ; …)
  - master Pods and racks row 4 (bel_hmp-250): operators blank -> 'KOR'
  - workbook 08 Glossary row 43 (HMP-250): Operators (E) adds KOR (master Glossary: the same in D)

### Decision 10: LS-6/500: PAK operator row 2010 High (SIPRI, LS-6-500 for JF-17)

- correction line 42: set 03 / LS-6 / LS-6/500 / PAK sources = 'SIPRI Arms Transfers Database: LS-6-500 from China (ordered 2008, del…': sources 'SIPRI Arms Transfers Database: LS-6-500 from China' -> 'SIPRI Arms Transfers Database: LS-6-500 from China (ordered 2008, del…' (page only)
  - Bombs / LS-6 row 11 (LS-6/500 / PAK / IOC 2010): Sources / notes 'SIPRI Arms Transfers Database: LS-6-500…' -> 'SIPRI Arms Transfers Database: LS-6-500 from China (ordered…'

### Decision 11: Phase-A decisions as built (AS.11/AS.12 and CLDP to France, AIM-9L/I designer Germany)

- No line is tagged with this number: see step 1 above.

### Decision 12: CLDP: Italy's operator row 1997/1998 High from the SIPRI delivery record; France's designer row keeps 1993

- correction line 43: set 08 / CLDP / CLDP / ITA ioc = '1997': ioc 1992 -> 1997 (page only)
  - Pods and racks / CLDP row 4 (CLDP / ITA / IOC 1997): IOC 1992 -> 1997
- correction line 44: set 08 / CLDP / CLDP / ITA foc = '1998': foc 1994 -> 1998 (page only)
  - Pods and racks / CLDP row 4 (CLDP / ITA / IOC 1997): FOC 1994 -> 1998
- correction line 45: set 08 / CLDP / CLDP / ITA confidence = 'High': confidence 'Medium' -> 'High' (page only)
  - Pods and racks / CLDP row 4 (CLDP / ITA / IOC 1997): Confidence 'Medium' -> 'High'
- correction line 46: set 08 / CLDP / CLDP / ITA sources = 'SIPRI Arms Transfers Database: 10 CLDP from France, ordered 1996, del…': sources 'http://sistemasdearmas.com.br/ca/pdl04seggeneuropa.html [ioc] https:/…' -> 'SIPRI Arms Transfers Database: 10 CLDP from France, ordered 1996, del…' (page only)
  - Pods and racks / CLDP row 4 (CLDP / ITA / IOC 1997): Sources / notes 'http://sistemasdearmas.com.br/ca/pdl04s…' -> 'SIPRI Arms Transfers Database: 10 CLDP from France, ordered…'
- correction line 47: set 08 / CLDP / CLDP / ITA date_basis = 'SIPRI delivery record: 10 CLDP from France, ordered 1996, delivered 1…': date_basis 'service entry 1992; FOC = IOC + 2; Italian Air Force Tornado IDS; 12 …' -> 'SIPRI delivery record: 10 CLDP from France, ordered 1996, delivered 1…' (page only)
  - Pods and racks / CLDP row 4 (CLDP / ITA / IOC 1997): Date basis 'service entry 1992; FOC = IOC + 2; Ital…' -> 'SIPRI delivery record: 10 CLDP from France, ordered 1996, d…'

### Decision 13: lgt_rocket_pack: GBR out of master G and the page (the UK designer never fielded it; the UK stays the designer)

- correction line 48: set 08 / 2 in rocket pack / 2 in rocket pack (22) / GBR designer_used = 'no': designer row code 'GBR' -> blank; designer code out of master G of lgt_rocket_pack
  - Pods and racks / 2 in rocket pack: removed before row 3: 2 in rocket pack (22) / GBR / IOC 1968
  - Pods and racks / 2 in rocket pack: added, after row 3: 2 in rocket pack (22) / (United Kingdom) / IOC 1968 (http://www.aeroflight.co.uk/aircraft/types/type-details/eng…)
  - master Pods and racks row 75 (lgt_rocket_pack): operators 'GBR' -> blank
  - workbook 08 Glossary row 2 (2 in rocket pack): Operators (E) removes GBR (master Glossary: the same in D)
- G codes out (designer used: no): lgt_rocket_pack GBR

### Decision 14: Penguin Mk 2 Mod 7: the earlier date stands, 1991/1993 Medium (SIPRI 64 delivered 1991-1993), on the USA row, the designer row (Norway, designer used: no) and master spa_agm-119b

- correction line 9: set 02 / Penguin / Penguin Mk 2 Mod 7 / USA confidence = 'Medium': confidence 'Medium' -> 'Medium' (page only)
  - (no sheet change)
- correction line 10: set 02 / Penguin / Penguin Mk 2 Mod 7 / USA date_basis = 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…': date_basis 'first delivery 1991; FOC = IOC + 2; SIPRI register: 64 Penguin-2 Mod-…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…' (page only)
  - Air-to-surface missiles / Penguin row 13 (Penguin Mk 2 Mod 7 / USA / IOC 1991): Date basis 'first delivery 1991; FOC = IOC + 2; SIP…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991…'
- correction line 11: set 02 / Penguin / Penguin Mk 2 Mod 7 / USA sources = 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…': sources 'hidden sheet, from Air-to-surface missiles row 101; https://www.globa…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…' (page only)
  - Air-to-surface missiles / Penguin row 13 (Penguin Mk 2 Mod 7 / USA / IOC 1991): Sources / notes 'hidden sheet, from Air-to-surface missi…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 M…'
- correction line 12: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR ioc = '1991': ioc 1994 -> 1991; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): IOC 1994 -> 1991
  - master Air-to-surface missiles row 30 (spa_agm-119b): ioc 1994 -> 1991
- correction line 13: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR foc = '1993': foc 1996 -> 1993; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): FOC 1996 -> 1993
  - master Air-to-surface missiles row 30 (spa_agm-119b): foc 1996 -> 1993
- correction line 14: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR confidence = 'Medium': confidence 'Low' -> 'Medium' (page only)
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): Confidence 'Low' -> 'Medium'
- correction line 15: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR date_basis = 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…': date_basis 'first Mk 2 Mod 7 (AGM-119B) deliveries 1994 to US Navy; no Norwegian-…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…'; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): Date basis 'first Mk 2 Mod 7 (AGM-119B) deliveries …' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991…'
  - master Air-to-surface missiles row 30 (spa_agm-119b): date_basis 'first Mk 2 Mod 7 (AGM-119B) deliveries 1994 to US…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US Navy IOC …'
- correction line 16: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR sources = 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…': sources 'https://designation-systems.net/dusrm/m-119.html ; https://missilery.…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…'; master spa_agm-119b
  - Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): Sources / notes 'https://designation-systems.net/dusrm/m…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 M…'
  - master Air-to-surface missiles row 30 (spa_agm-119b): date_sources 'https://designation-systems.net/dusrm/m-119.html …' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B) ; ht…'; notes: …'designation-systems.net; missilery.info; ffi.no; snl.no.' -> …'SIPRI Arms Transfers Database; globalsecurity.org; designation-systems.net.'

### Decision 15: RB 75T (High) and Kh-29TE (Low): r2_04's confidence, date basis and sources; IOC and FOC stay

- correction line 49: set 02 / AGM-65 / RB 75T / SWE confidence = 'High': confidence 'Medium' -> 'High' (page only)
  - Air-to-surface missiles / AGM-65 row 22 (RB 75T / SWE / IOC 1989): Confidence 'Medium' -> 'High'
- correction line 50: set 02 / AGM-65 / RB 75T / SWE date_basis = 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); only user …': date_basis "service entry (FMV text: 'Robot 75T kom till 1989-90'; range start us…" -> 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); only user …'; master mr_viggen_rb75t
  - Air-to-surface missiles / AGM-65 row 22 (RB 75T / SWE / IOC 1989): Date basis "service entry (FMV text: 'Robot 75T kom…" -> 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); …'
  - master Air-to-surface missiles row 132 (mr_viggen_rb75t): date_basis "service entry (FMV text: 'Robot 75T kom till 1989…" -> 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); only user is Sweden …'
- correction line 51: set 02 / AGM-65 / RB 75T / SWE sources = 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf ; h…': sources 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf [io…' -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf ; h…'; master mr_viggen_rb75t
  - Air-to-surface missiles / AGM-65 row 22 (RB 75T / SWE / IOC 1989): Sources / notes 'https://robotmuseum.se/wp-content/uploa…' -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robot…'
  - master Air-to-surface missiles row 132 (mr_viggen_rb75t): date_sources 'https://robotmuseum.se/wp-content/uploads/Flygvap…' -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf ; https://sv.…'
- correction line 52: set 02 / Kh-29 / Kh-29TE / RUS confidence = 'Low': confidence 'Medium' -> 'Low' (page only)
  - Air-to-surface missiles / Kh-29 row 7 (Kh-29TE / (Russia) / IOC 1997): Confidence 'Medium' -> 'Low'
- correction line 53: set 02 / Kh-29 / Kh-29TE / RUS date_basis = 'no delivery record found; 1997 = year of adoption and first export co…': date_basis 'export variant: 1997 is its first delivery to anyone, not to Russian …' -> 'no delivery record found; 1997 = year of adoption and first export co…'; master plaaf_kh-29te
  - Air-to-surface missiles / Kh-29 row 7 (Kh-29TE / (Russia) / IOC 1997): Date basis 'export variant: 1997 is its first deliv…' -> 'no delivery record found; 1997 = year of adoption and first…'
  - master Air-to-surface missiles row 129 (plaaf_kh-29te): date_basis 'export variant: 1997 is its first delivery to any…' -> 'no delivery record found; 1997 = year of adoption and first export contracts (M…'
- correction line 54: set 02 / Kh-29 / Kh-29TE / RUS sources = 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; https://ru.…': sources 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e' -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; https://ru.…'; master plaaf_kh-29te
  - Air-to-surface missiles / Kh-29 row 7 (Kh-29TE / (Russia) / IOC 1997): Sources / notes 'https://bigenc.ru/c/aviatsionnaia-raket…' -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; h…'
  - master Air-to-surface missiles row 129 (plaaf_kh-29te): date_sources 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-…' -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; https://ru.wikipedia.…'; notes: …'bigenc.ru.' -> …'bigenc.ru; ru.wikipedia.org; nvo.ng.ru.'

### Decision 16: LAU-68: no master Name change (C is ALM's display name); the master Date basis starts "Dates are the LAU-68D/A's (the only dated variant)"; AUS stays in G

- correction line 55: set 08 / LAU-68 / LAU-68D/A / USA master_date_basis = "Dates are the LAU-68D/A's (the only dated variant). Only dated delive…": master date_basis -> "Dates are the LAU-68D/A's (the only dated variant). Only dated delive…" on usn_lau-68 (master only)
  - master Pods and racks row 107 (usn_lau-68): date_basis 'Only dated delivery evidence found is for the the…' -> "Dates are the LAU-68D/A's (the only dated variant). Only dated delivery evidenc…"

### Decision 17: Marte ER by aircraft use only (replaces decision 6's dates); its dates are ruling 23's, so its lines are under decision 23

- No line is tagged with this number; see its title.

### Decision 18: move_row keeps a designer row on every heading: plain LAU-68 gets a USA research-pending designer row above the AUS row (shown under decision 2's move lines)

- No line is tagged with this number; see its title.

### Decision 19: Kept as built: a designer line fills every pending moved row under its heading, and G takes the designer's own code when designer used: yes (master Pods rows 28 and 29 under decision 8)

- No line is tagged with this number; see its title.

### Decision 20: LAU-68D/A: the US row's confidence Medium, from r2_03

- correction line 7: set 08 / LAU-68 / LAU-68D/A / USA confidence = 'Medium': confidence 'Low' -> 'Medium' (page only)
  - Pods and racks / LAU-68 row 6 (LAU-68D/A / USA / IOC 1985): Confidence 'Low' -> 'Medium'

### Decision 21: AIM-9JULI held for the owner (replaced by ruling 22)

- No line is tagged with this number; see its title.

### Decision 22: AIM-9JULI 1996/1998 Low, an estimate (owner's card): the designer row (no code), master row 11 (spa_aim-9juli) and Spain's own row, over r2_06's 1998/2000 lines

- result r2_06_juli.tsv: designer_export AIM-9 / AIM-9JULI DEU: designer row under AIM-9JULI on Air-to-air missiles / AIM-9 (pending -> 1998/2000, code none); master rows spa_aim-9juli
  - Air-to-air missiles / AIM-9: removed before row 87: AIM-9JULI / DEU / IOC -
  - Air-to-air missiles / AIM-9: added, after row 87: AIM-9JULI / (Germany) / IOC 1998 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ;…)
  - master Air-to-air missiles row 11 (spa_aim-9juli): ioc blank -> 1998; foc blank -> 2000; date_sources blank -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ; https://www.defensa…'; date_basis blank -> 'no delivery date could be sourced, so 1998 is an upper bound only (Low): the Sp…'; notes: …'research pending.' -> …'boe.es; defensa.com; desarrolloydefensa.blogspot.com; forecastinternational.com.'
  - Pending moved rows this line also filled (decision 19: kept as built; G takes the designer's own code when designer used: yes): Air-to-air missiles row 11 (spa_aim-9juli): G 'ESP' -> 'ESP', O/P blank/blank -> 1998/2000
- correction line 34: set 01 / AIM-9 / AIM-9JULI / DEU ioc = '1996': ioc 1998 -> 1996; master spa_aim-9juli
  - Air-to-air missiles / AIM-9 row 87 (AIM-9JULI / (Germany) / IOC 1996): IOC 1998 -> 1996
  - master Air-to-air missiles row 11 (spa_aim-9juli): ioc 1998 -> 1996
- correction line 35: set 01 / AIM-9 / AIM-9JULI / DEU foc = '1998': foc 2000 -> 1998; master spa_aim-9juli
  - Air-to-air missiles / AIM-9 row 87 (AIM-9JULI / (Germany) / IOC 1996): FOC 2000 -> 1998
  - master Air-to-air missiles row 11 (spa_aim-9juli): foc 2000 -> 1998
- correction line 36: set 01 / AIM-9 / AIM-9JULI / DEU date_basis = "estimate (owner's choice): midpoint between a 1994 defensa.com articl…": date_basis 'no delivery date could be sourced, so 1998 is an upper bound only (Lo…' -> "estimate (owner's choice): midpoint between a 1994 defensa.com articl…"; master spa_aim-9juli
  - Air-to-air missiles / AIM-9 row 87 (AIM-9JULI / (Germany) / IOC 1996): Date basis 'no delivery date could be sourced, so 1…' -> "estimate (owner's choice): midpoint between a 1994 defensa.…"
  - master Air-to-air missiles row 11 (spa_aim-9juli): date_basis 'no delivery date could be sourced, so 1998 is an …' -> "estimate (owner's choice): midpoint between a 1994 defensa.com article that sti…"
- correction line 37: set 01 / AIM-9 / AIM-9JULI / ESP|master ioc = '1996': ioc None -> 1996 (page only)
  - Air-to-air missiles / AIM-9 row 88 (AIM-9JULI / (Spain) / IOC 1996): IOC blank -> 1996
- correction line 38: set 01 / AIM-9 / AIM-9JULI / ESP|master foc = '1998': foc 1992 -> 1998 (page only)
  - Air-to-air missiles / AIM-9 row 88 (AIM-9JULI / (Spain) / IOC 1996): FOC 1992 -> 1998
- correction line 39: set 01 / AIM-9 / AIM-9JULI / ESP|master local_designation = 'AIM-9JULI': local_designation '' -> 'AIM-9JULI' (page only)
  - Air-to-air missiles / AIM-9 row 88 (AIM-9JULI / (Spain) / IOC 1996): Local designation blank -> 'AIM-9JULI'
- correction line 40: set 01 / AIM-9 / AIM-9JULI / ESP|master date_basis = 'Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 46), Mirage…': date_basis "approximate (source: 'A principios de los noventa se modernizaron en …" -> 'Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 46), Mirage…' (page only)
  - Air-to-air missiles / AIM-9 row 88 (AIM-9JULI / (Spain) / IOC 1996): Date basis "approximate (source: 'A principios de l…" -> 'Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 4…'
- correction line 41: set 01 / AIM-9 / AIM-9JULI / ESP|master sources = 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ; https://w…': sources 'https://www.defensa.com/espana/guardia-civil-hace-cargo-misil-sidewin…' -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ; https://w…' (page only)
  - Air-to-air missiles / AIM-9 row 88 (AIM-9JULI / (Spain) / IOC 1996): Sources / notes 'https://www.defensa.com/espana/guardia-…' -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ;…'

### Decision 23: Marte ER from SIPRI's NH-90 NFH record (amends ruling 17): the Qatar row 2023/2025 High and the Italy designer row 2023/2025 (first test 2018); master it_marte_mk2 N/O/P 2018/2023/2025

- result phase_b_results.tsv: designer_export Marte / MBDA Marte ER ITA: designer row under MBDA Marte ER on Air-to-surface missiles / Marte (1987/1989 -> 2023/2025, code none); master rows it_marte_mk2
  - Air-to-surface missiles / Marte: removed before row 8: MBDA Marte ER / ITA / IOC 1987
  - Air-to-surface missiles / Marte: added, after row 8: MBDA Marte ER / (Italy) / IOC 2023 (SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER f…)
  - master Air-to-surface missiles row 67 (it_marte_mk2): operators 'ITA, QAT' -> 'QAT'; first_test 1984 -> 2018; ioc 1987 -> 2023; foc 1989 -> 2025; date_sources 'https://en.wikipedia.org/wiki/Sea_Killer_/_Marte …' -> 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 NFH) ; http…'; date_basis 'first delivery / service entry (Italian Navy, SH-…' -> 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 NFH, ordere…'
- correction line 29: set 02 / Marte / MBDA Marte ER / QAT ioc = '2023': ioc 2023 -> 2023 (page only)
  - (no sheet change)
- correction line 30: set 02 / Marte / MBDA Marte ER / QAT foc = '2025': foc None -> 2025 (page only)
  - Air-to-surface missiles / Marte row 9 (MBDA Marte ER / QAT / IOC 2023): FOC blank -> 2025
- correction line 31: set 02 / Marte / MBDA Marte ER / QAT confidence = 'High': confidence 'High' -> 'High' (page only)
  - (no sheet change)
- correction line 32: set 02 / Marte / MBDA Marte ER / QAT date_basis = 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 N…': date_basis 'SIPRI first delivery year' -> 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 N…' (page only)
  - Air-to-surface missiles / Marte row 9 (MBDA Marte ER / QAT / IOC 2023): Date basis 'SIPRI first delivery year' -> 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER f…'
- correction line 33: set 02 / Marte / MBDA Marte ER / QAT sources = 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 N…': sources 'SIPRI Arms Transfers Database: Marte-ER from Italy' -> 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 N…' (page only)
  - Air-to-surface missiles / Marte row 9 (MBDA Marte ER / QAT / IOC 2023): Sources / notes 'SIPRI Arms Transfers Database: Marte-ER…' -> 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER f…'
- G codes out (designer used: no): it_marte_mk2 ITA

### Decision 24: AIM-9B, AIM-9L and AIM-9M notes from a page of the 1987 DoD milestone data base (owner's card; replaced by ruling 26)

- No line is tagged with this number; see its title.

### Decision 25: AIM-9JULI: Spain's two rows merged (re-review item 3): the master-backed row (1996/1998, Low, AIM-9JULI) takes code ESP and the round-1 ESP row's sources; the ESP row is deleted

- correction line 56: merge 01 / AIM-9 / AIM-9JULI / ESP = 'keep=1996': kept IOC 1996; it takes code ESP and the deleted rows' sources; deleted ESP, no IOC (https://www.defensa.com/espana/guardia-civil-hace-cargo-misi)
  - Air-to-air missiles / AIM-9: removed before row 88: AIM-9JULI / (Spain) / IOC 1996
  - Air-to-air missiles / AIM-9: removed before row 89: AIM-9JULI / ESP / IOC -
  - Air-to-air missiles / AIM-9: added, after row 88: AIM-9JULI / ESP / IOC 1996 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ;…)

### Decision 26: AIM-9B, AIM-9L and AIM-9M Date basis, the final text (replaces ruling 24's text and undoes its add_source lines; Date sources stay live): master AAM rows 36 and 51, 42 and 53, and 43, and the USA designer rows on workbook 01's AIM-9 sheet; dates unchanged

- correction line 57: set 01 / AIM-9 / AIM-9B / USA|master date_basis = 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force…': date_basis 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force…'; master usn_aim-9b, swe_rb24
  - Air-to-air missiles / AIM-9 row 3 (AIM-9B / USA / IOC 1956): Date basis 'service entry 1956 (USAF fact sheet: th…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the…'
  - master Air-to-air missiles row 36 (usn_aim-9b): date_basis 'service entry 1956 (USAF fact sheet: the AIM-9B e…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force inventory…'
  - master Air-to-air missiles row 51 (swe_rb24): date_basis 'service entry 1956 (USAF fact sheet: the AIM-9B e…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force inventory…'
- correction line 58: set 01 / AIM-9 / AIM-9L / USA|master date_basis = 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon …': date_basis 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; full production 1…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon …'; master usn_aim-9l, swe_rb24l, mr_viggen_rb74, mr_gripen_rb74
  - Air-to-air missiles / AIM-9 row 90 (AIM-9L / USA / IOC 1977): Date basis 'first delivery 1977; FOC = IOC + 2; USN…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospa…'
  - master Air-to-air missiles row 42 (usn_aim-9l): date_basis 'first delivery 1977; FOC = IOC + 2; USN/USAF join…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon System Acq…'
  - master Air-to-air missiles row 53 (swe_rb24l, mr_viggen_rb74, mr_gripen_rb74): date_basis 'first delivery 1977; FOC = IOC + 2; USN/USAF join…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon System Acq…'
- correction line 59: set 01 / AIM-9 / AIM-9M / USA|master date_basis = 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the US…': date_basis 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the US…' -> 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the US…'; master usn_aim-9m
  - Air-to-air missiles / AIM-9 row 125 (AIM-9M / USA / IOC 1983): Date basis 'first delivery 1983; FOC = IOC + 2; USN…' -> 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repe…'
  - master Air-to-air missiles row 43 (usn_aim-9m): date_basis 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-1…' -> 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the USAF fact sh…'

### Other result lines (PHASE-B: apply all other designer_dates / operators lines)

- result r2_01.tsv: designer_dates AIM-7 / AIM-7C USA: designer row under AIM-7C on Air-to-air missiles / AIM-7 (pending -> 1958/1960, code USA); master rows none
  - Air-to-air missiles / AIM-7 row 3 (AIM-7C / USA / IOC 1958): IOC blank -> 1958; FOC blank -> 1960; Confidence 'Low' -> 'High'; Date basis blank -> 'first delivery 1958 (US Navy production Jan/Sep 1957, enter…'; Sources / notes 'designer dates: research pending' -> 'http://www.designation-systems.net/dusrm/m-7.html ; https:/…'
- result r2_01.tsv: designer_export PL-15 / PL-15E CHN: designer row under PL-15E on Air-to-air missiles / PL-15 (pending -> 2021/2023, code none); master rows none
  - Air-to-air missiles / PL-15: removed before row 5: PL-15E / CHN / IOC -
  - Air-to-air missiles / PL-15: added, after row 5: PL-15E / (China) / IOC 2021 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- result r2_01.tsv: designer_dates PL-5 / PL-5E CHN: designer row under PL-5E on Air-to-air missiles / PL-5 (pending -> 1997/1999, code CHN); master rows none
  - Air-to-air missiles / PL-5 row 8 (PL-5E / CHN / IOC 1997): IOC blank -> 1997; FOC blank -> 1999; Date basis blank -> 'PLAAF IOC 1997 per PLA AAM chronology (forum compilation; J…'; Sources / notes 'designer dates: research pending' -> 'https://www.key.aero/forum/modern-military-aviation/2716-a-…'
- result r2_01.tsv: designer_dates AGM-45 / AGM-45A USA: designer row under AGM-45A on Air-to-surface missiles / AGM-45 (pending -> 1964/1966, code USA); master rows none
  - Air-to-surface missiles / AGM-45 row 3 (AGM-45A / USA / IOC 1964): IOC blank -> 1964; FOC blank -> 1966; First test blank -> 1962; Confidence 'Low' -> 'Medium'; Date basis blank -> 'initial deliveries to US Navy 1964 (Navy service 1965, USAF…'; Sources / notes 'designer dates: research pending' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.…'
- result r2_01.tsv: designer_dates AGM-84 / AGM-84H USA: designer row under AGM-84H on Air-to-surface missiles / AGM-84 (pending -> 1998/2000, code USA); master rows none
  - Air-to-surface missiles / AGM-84 row 9 (AGM-84H / USA / IOC 1998): IOC blank -> 1998; FOC blank -> 2000; First test blank -> 1997; Confidence 'Low' -> 'High'; Date basis blank -> 'first production missiles delivered to US Navy April 1998; …'; Sources / notes 'designer dates: research pending' -> 'http://designation-systems.net/dusrm/m-84.html ; http://man…'
- result r2_01.tsv: designer_dates AGM-88 / AGM-88F USA: designer row under AGM-88F on Air-to-surface missiles / AGM-88 (pending -> 2013/2015, code USA); master rows none
  - Air-to-surface missiles / AGM-88 row 29 (AGM-88F / USA / IOC 2013): IOC blank -> 2013; FOC blank -> 2015; First test blank -> 2012; Confidence 'Low' -> 'Medium'; Date basis blank -> 'USAF HCSM full-rate production Jan 2013 with first unit del…'; Sources / notes 'designer dates: research pending' -> 'https://www.airforce-technology.com/news/newsusaf-hcsm-miss…'
- result r2_01.tsv: designer_dates Brimstone / Brimstone-2 GBR: designer row under Brimstone-2 on Air-to-surface missiles / Brimstone (pending -> 2016/2018, code GBR); master rows none
  - Air-to-surface missiles / Brimstone row 9 (Brimstone-2 / GBR / IOC 2016): IOC blank -> 2016; FOC blank -> 2018; First test blank -> 2013; Confidence 'Low' -> 'High'; Date basis blank -> 'entered RAF service on Tornado GR4 13 July 2016 (first deli…'; Sources / notes 'designer dates: research pending' -> 'http://www.gov.uk/government/news/improved-brimstone-missil…'
- result r2_02.tsv: designer_dates Kh-31 / Kh-31M RUS: designer row under Kh-31M on Air-to-surface missiles / Kh-31 (pending -> 2007/2009, code RUS); master rows none
  - Air-to-surface missiles / Kh-31: removed before row 16: Kh-31M / SUN / IOC -
  - Air-to-surface missiles / Kh-31: added, after row 16: Kh-31M / RUS / IOC 2007 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
  - workbook 02 Glossary row 46 (Kh-31): Operators (E) adds RUS (master Glossary: the same in D)
- result r2_02.tsv: designer_dates Kh-58 / Kh-58U SUN: designer row under Kh-58U on Air-to-surface missiles / Kh-58 (pending -> 1991/1993, code SUN); master rows none
  - Air-to-surface missiles / Kh-58: removed before row 10: Kh-58U / SUN / IOC -
  - Air-to-surface missiles / Kh-58: added, after row 10: Kh-58U / SUN / IOC 1991 (https://en.wikipedia.org/wiki/Kh-58 ; http://xn--80aafy5bs.…)
- result r2_02.tsv: designer_export Kh-59 / Kh-59ME RUS: designer row under Kh-59ME on Air-to-surface missiles / Kh-59 (pending -> 2001/2003, code none); master rows none
  - Air-to-surface missiles / Kh-59: removed before row 9: Kh-59ME / SUN / IOC -
  - Air-to-surface missiles / Kh-59: added, after row 9: Kh-59ME / (Russia) / IOC 2001 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- result r2_02.tsv: designer_export Kh-59 / Kh-59MK RUS: designer row under Kh-59MK on Air-to-surface missiles / Kh-59 (pending -> 2008/2010, code none); master rows none
  - Air-to-surface missiles / Kh-59: removed before row 14: Kh-59MK / SUN / IOC -
  - Air-to-surface missiles / Kh-59: added, after row 14: Kh-59MK / (Russia) / IOC 2008 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- result r2_02.tsv: designer_dates Marte / Marte-1 ITA: designer row under Marte-1 on Air-to-surface missiles / Marte (pending -> 1977/1979, code ITA); master rows none
  - Air-to-surface missiles / Marte row 5 (Marte-1 / ITA / IOC 1977): IOC blank -> 1977; FOC blank -> 1979; Confidence 'Low' -> 'Medium'; Date basis blank -> 'first delivery 1977 (Italian Navy, 450 Marte Mk 1 delivered…'; Sources / notes 'designer dates: research pending' -> 'https://en.wikipedia.org/wiki/Sea_Killer_/_Marte ; https://…'
- result r2_02.tsv: designer_export YJ-9 / YJ-9E CHN: designer row under YJ-9E on Air-to-surface missiles / YJ-9 (pending -> 2016/2018, code none); master rows none
  - Air-to-surface missiles / YJ-9: removed before row 5: YJ-9E / CHN / IOC -
  - Air-to-surface missiles / YJ-9: added, after row 5: YJ-9E / (China) / IOC 2016 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- result r2_02.tsv: designer_export AVQ-23 / AVQ-23E USA: designer row under AVQ-23E on Pods and racks / AVQ-23 (pending -> 1978/1980, code none); master rows none
  - Pods and racks / AVQ-23: removed before row 5: AVQ-23E / USA / IOC -
  - Pods and racks / AVQ-23: added, after row 5: AVQ-23E / (United States) / IOC 1978 (https://web.archive.org/web/20110606203517/http://www.raf.m…)
- result r2_02.tsv: designer_export Litening / Litening-5 ISR: designer row under Litening-5 on Pods and racks / Litening (pending -> 2021/2023, code none); master rows none
  - Pods and racks / Litening: removed before row 8: Litening-5 / ISR / IOC -
  - Pods and racks / Litening: added, after row 8: Litening-5 / (Israel) / IOC 2021 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)

## Step 2: round-2 research results

Designer lines follow round 2's rule: the designer gets an Operators code only when the line says "designer used: yes" (otherwise the row is filled as an export, with no code). A designer line also fills every pending moved row under its heading. Check lines are answers for the controller.

Applied (20):

- r2_01.tsv: designer_dates AIM-7 / AIM-7C USA: designer row under AIM-7C on Air-to-air missiles / AIM-7 (pending -> 1958/1960, code USA); master rows none
- r2_01.tsv: designer_export PL-15 / PL-15E CHN: designer row under PL-15E on Air-to-air missiles / PL-15 (pending -> 2021/2023, code none); master rows none
- r2_01.tsv: designer_dates PL-5 / PL-5E CHN: designer row under PL-5E on Air-to-air missiles / PL-5 (pending -> 1997/1999, code CHN); master rows none
- r2_01.tsv: designer_dates AGM-45 / AGM-45A USA: designer row under AGM-45A on Air-to-surface missiles / AGM-45 (pending -> 1964/1966, code USA); master rows none
- r2_01.tsv: designer_dates AGM-84 / AGM-84H USA: designer row under AGM-84H on Air-to-surface missiles / AGM-84 (pending -> 1998/2000, code USA); master rows none
- r2_01.tsv: designer_dates AGM-88 / AGM-88F USA: designer row under AGM-88F on Air-to-surface missiles / AGM-88 (pending -> 2013/2015, code USA); master rows none
- r2_01.tsv: designer_dates Brimstone / Brimstone-2 GBR: designer row under Brimstone-2 on Air-to-surface missiles / Brimstone (pending -> 2016/2018, code GBR); master rows none
- r2_02.tsv: designer_dates Kh-31 / Kh-31M RUS: designer row under Kh-31M on Air-to-surface missiles / Kh-31 (pending -> 2007/2009, code RUS); master rows none
- r2_02.tsv: designer_dates Kh-58 / Kh-58U SUN: designer row under Kh-58U on Air-to-surface missiles / Kh-58 (pending -> 1991/1993, code SUN); master rows none
- r2_02.tsv: designer_export Kh-59 / Kh-59ME RUS: designer row under Kh-59ME on Air-to-surface missiles / Kh-59 (pending -> 2001/2003, code none); master rows none
- r2_02.tsv: designer_export Kh-59 / Kh-59MK RUS: designer row under Kh-59MK on Air-to-surface missiles / Kh-59 (pending -> 2008/2010, code none); master rows none
- r2_02.tsv: designer_dates Marte / Marte-1 ITA: designer row under Marte-1 on Air-to-surface missiles / Marte (pending -> 1977/1979, code ITA); master rows none
- r2_02.tsv: designer_export YJ-9 / YJ-9E CHN: designer row under YJ-9E on Air-to-surface missiles / YJ-9 (pending -> 2016/2018, code none); master rows none
- r2_02.tsv: designer_export AVQ-23 / AVQ-23E USA: designer row under AVQ-23E on Pods and racks / AVQ-23 (pending -> 1978/1980, code none); master rows none
- r2_02.tsv: designer_export Litening / Litening-5 ISR: designer row under Litening-5 on Pods and racks / Litening (pending -> 2021/2023, code none); master rows none
- r2_05.tsv: designer_dates Litening / AN/AAQ-28 Litening ISR: filled the pending designer row under Litening; master rows usaf_aaq-28_litening, usn_aaq-28_litening; also the pending moved rows mr_gripen_litening, spa_litening
- r2_05.tsv: operators HMP-250 / bel_hmp-250 KOR: new row under bel_hmp-250 on Pods and racks / HMP-250
- r2_06_juli.tsv: designer_export AIM-9 / AIM-9JULI DEU: designer row under AIM-9JULI on Air-to-air missiles / AIM-9 (pending -> 1998/2000, code none); master rows spa_aim-9juli
- phase_b_results.tsv: designer_export Marte / MBDA Marte ER ITA: designer row under MBDA Marte ER on Air-to-surface missiles / Marte (1987/1989 -> 2023/2025, code none); master rows it_marte_mk2
- phase_b_results.tsv: designer_dates AIM-9 / AIM-9L/I DEU: designer row under AIM-9L/I on Air-to-air missiles / AIM-9 (None/1989 -> 1989/1991, code DEU); master rows ger_aim-9l-i

Not applied (9):

- r2_03.tsv: check AIM-9 / AIM-9P-3 SWE: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check LAU-68 / LAU-68D/A USA: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check Penguin / Penguin Mk 2 Mod 7 USA: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check GBU-49 / GBU-49 FRA: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check GBU-49 / GBU-49 FRA: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check Meteor / Meteor ESP: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check Marte / MBDA Marte ER ITA: a check answer: the controller turns it into corrections.tsv lines
- r2_03.tsv: check Marte / MBDA Marte ER QAT: a check answer: the controller turns it into corrections.tsv lines
- r2_06_juli.tsv: operators AIM-9 / AIM-9JULI ESP: no stores: an operators line names the master rows it adds its code to (write its values as corrections)

Local designations in the applied designer lines, not written (12; a designer row's column D is not written this round):

- AIM-7 / AIM-7C: 'AAM-N-6 Sparrow III'
- AGM-45 / AGM-45A: 'ASM-N-10 Shrike'
- AGM-84 / AGM-84H: 'SLAM-ER'
- AGM-88 / AGM-88F: 'HARM Control Section Modification (HCSM)'
- Kh-31 / Kh-31M: 'Kh-31AD / Kh-31M'
- Kh-58 / Kh-58U: 'Kh-58U'
- Kh-59 / Kh-59ME: 'Kh-59ME Ovod-ME'
- Kh-59 / Kh-59MK: 'Kh-59MK'
- Marte / Marte-1: 'Marte Mk 1'
- YJ-9 / YJ-9E: 'YJ-9'
- AVQ-23 / AVQ-23E: 'AN/AVQ-23E Pave Spike'
- Litening / Litening-5: 'Litening 5'

Dropped by research/round2/drop.tsv (3):

- r2_01.tsv: designer_dates Kh-31 / Kh-31A1 RUS: PHASE-B: hold (Kh-31A1 is a SIPRI label only)
- r2_02.tsv: designer_dates Kh-58 / Kh-58A SUN: PHASE-B: hold (SIPRI label, likely the base Kh-58)
- r2_02.tsv: designer_dates Litening / Litening ISR: PHASE-B: superseded by r2_05's Litening ISR 1994 (decision 8)

Compared with the live designer row, not applied (3):

- r2_04.tsv: Penguin / Penguin Mk 2 Mod 7 (US designation AGM-119B): first test None -> 1990; confidence 'Low' -> 'High'; date basis differ; sources differ (compare only: decision 14 sets the dates (1991/1993, not this line's 1994/1996))
- r2_04.tsv: AGM-65 / AGM-65A Maverick with Maverick Alternate Warhead (Swedish conversion): confidence 'Medium' -> 'High'; date basis differ; sources differ (compare only: decision 15 applies its confidence, basis and sources by corrections)
- r2_04.tsv: Kh-29 / Kh-29TE: confidence 'Medium' -> 'Low'; date basis differ; sources differ (compare only: decision 15 applies its confidence, basis and sources by corrections)

## Step 3: corrections (research/round2/corrections.tsv)

- applied: line 2: move_row 08 / LAU-68 / usn_lau-68 / USA = 'LAU-68D/A': row moved to new heading 'LAU-68D/A'; research-pending designer row (USA) added under 'usn_lau-68'
- applied: line 3: move_row 08 / LAU-68 / usn_lau-68 / AUS = 'LAU-68': row moved to new heading 'LAU-68'; heading 'usn_lau-68' removed (no rows left); research-pending designer row (USA) added under 'LAU-68'
- applied: line 4: set 08 / LAU-68 / LAU-68D/A / USA foc = '1987': foc 1988 -> 1987; master usn_lau-68
- applied: line 5: set 08 / LAU-68 / LAU-68D/A / USA sources = 'https://www.globalsecurity.org/military/systems/aircraft/systems/lau-…': sources 'https://www.globalsecurity.org/military/library/policy/navy/ntsp/rock…' -> 'https://www.globalsecurity.org/military/systems/aircraft/systems/lau-…'; master usn_lau-68
- applied: line 6: set 08 / LAU-68 / LAU-68D/A / USA date_basis = 'Only dated delivery evidence found is for the thermally protected LAU…': date_basis 'first delivery 1985; FOC = IOC + 2; US Navy; NTSP: full production of…' -> 'Only dated delivery evidence found is for the thermally protected LAU…'; master usn_lau-68
- applied: line 7: set 08 / LAU-68 / LAU-68D/A / USA confidence = 'Medium': confidence 'Low' -> 'Medium' (page only)
- applied: line 8: merge 02 / Penguin / Penguin Mk 2 Mod 7 / USA = 'keep=1991;hidden sheet': kept IOC 1991; it takes the deleted rows' sources; deleted USA 1991 (SIPRI Arms Transfers Database: Penguin-2 from Norway)
- applied: line 9: set 02 / Penguin / Penguin Mk 2 Mod 7 / USA confidence = 'Medium': confidence 'Medium' -> 'Medium' (page only)
- applied: line 10: set 02 / Penguin / Penguin Mk 2 Mod 7 / USA date_basis = 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…': date_basis 'first delivery 1991; FOC = IOC + 2; SIPRI register: 64 Penguin-2 Mod-…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…' (page only)
- applied: line 11: set 02 / Penguin / Penguin Mk 2 Mod 7 / USA sources = 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…': sources 'hidden sheet, from Air-to-surface missiles row 101; https://www.globa…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…' (page only)
- applied: line 12: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR ioc = '1991': ioc 1994 -> 1991; master spa_agm-119b
- applied: line 13: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR foc = '1993': foc 1996 -> 1993; master spa_agm-119b
- applied: line 14: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR confidence = 'Medium': confidence 'Low' -> 'Medium' (page only)
- applied: line 15: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR date_basis = 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…': date_basis 'first Mk 2 Mod 7 (AGM-119B) deliveries 1994 to US Navy; no Norwegian-…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US…'; master spa_agm-119b
- applied: line 16: set 02 / Penguin / Penguin Mk 2 Mod 7 / NOR sources = 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…': sources 'https://designation-systems.net/dusrm/m-119.html ; https://missilery.…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-…'; master spa_agm-119b
- applied: line 17: merge 03 / GBU-49 / GBU-49 / FRA = 'keep=2009': kept IOC 2009; it takes the deleted rows' sources; deleted FRA 2005 (hidden sheet, from Bombs row 27; https://raytheon.mediaroom.)
- applied: line 18: set 03 / GBU-49 / GBU-49 / FRA ioc = '2007': ioc 2009 -> 2007 (page only)
- applied: line 19: set 03 / GBU-49 / GBU-49 / FRA foc = '2009': foc 2011 -> 2009 (page only)
- applied: line 20: set 03 / GBU-49 / GBU-49 / FRA date_basis = 'first delivery 2007: French Navy Super Etendard Modernise (EP2 IOC 20…': date_basis 'first delivery 2009; FOC = IOC + 2; Row is the French Air Force mod: …' -> 'first delivery 2007: French Navy Super Etendard Modernise (EP2 IOC 20…' (page only)
- applied: line 21: set 03 / GBU-49 / GBU-49 / FRA sources = 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…': sources 'hidden sheet, from Bombs row 32; https://ottawacitizen.com/news/natio…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…' (page only)
- applied: line 22: set 03 / GBU-49 / GBU-49 / USA ioc = '2007': ioc 2018 -> 2007; master mr_gripen_gbu49
- applied: line 23: set 03 / GBU-49 / GBU-49 / USA foc = '2009': foc 2020 -> 2009; master mr_gripen_gbu49
- applied: line 24: set 03 / GBU-49 / GBU-49 / USA date_basis = 'first delivery to anyone: French Navy Super Etendard Modernise, EP2 I…': date_basis 'first guidance kits delivered to USAF Jan 2018 for F-35A (400 kits); …' -> 'first delivery to anyone: French Navy Super Etendard Modernise, EP2 I…'; master mr_gripen_gbu49
- applied: line 25: set 03 / GBU-49 / GBU-49 / USA sources = 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…': sources 'https://www.military.com/dodbuzz/2017/12/01/air-force-taps-raytheon-b…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.…'; master mr_gripen_gbu49
- applied: line 26: set 01 / Meteor / Meteor / ESP foc = '2020': foc 2022 -> 2020 (page only)
- applied: line 27: set 01 / Meteor / Meteor / ESP date_basis = 'first delivery 2014 (100 Meteor delivered 2014-2020, production missi…': date_basis 'first delivery 2014; Spain: 100 missiles delivered 2014-2020; declare…' -> 'first delivery 2014 (100 Meteor delivered 2014-2020, production missi…' (page only)
- applied: line 28: set 01 / Meteor / Meteor / ESP sources = 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…': sources 'hidden sheet, from Air-to-air missiles row 106; https://fly-news.es/d…' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor ; https://…' (page only)
- applied: line 29: set 02 / Marte / MBDA Marte ER / QAT ioc = '2023': ioc 2023 -> 2023 (page only)
- applied: line 30: set 02 / Marte / MBDA Marte ER / QAT foc = '2025': foc None -> 2025 (page only)
- applied: line 31: set 02 / Marte / MBDA Marte ER / QAT confidence = 'High': confidence 'High' -> 'High' (page only)
- applied: line 32: set 02 / Marte / MBDA Marte ER / QAT date_basis = 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 N…': date_basis 'SIPRI first delivery year' -> 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 N…' (page only)
- applied: line 33: set 02 / Marte / MBDA Marte ER / QAT sources = 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 N…': sources 'SIPRI Arms Transfers Database: Marte-ER from Italy' -> 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 N…' (page only)
- applied: line 34: set 01 / AIM-9 / AIM-9JULI / DEU ioc = '1996': ioc 1998 -> 1996; master spa_aim-9juli
- applied: line 35: set 01 / AIM-9 / AIM-9JULI / DEU foc = '1998': foc 2000 -> 1998; master spa_aim-9juli
- applied: line 36: set 01 / AIM-9 / AIM-9JULI / DEU date_basis = "estimate (owner's choice): midpoint between a 1994 defensa.com articl…": date_basis 'no delivery date could be sourced, so 1998 is an upper bound only (Lo…' -> "estimate (owner's choice): midpoint between a 1994 defensa.com articl…"; master spa_aim-9juli
- applied: line 37: set 01 / AIM-9 / AIM-9JULI / ESP|master ioc = '1996': ioc None -> 1996 (page only)
- applied: line 38: set 01 / AIM-9 / AIM-9JULI / ESP|master foc = '1998': foc 1992 -> 1998 (page only)
- applied: line 39: set 01 / AIM-9 / AIM-9JULI / ESP|master local_designation = 'AIM-9JULI': local_designation '' -> 'AIM-9JULI' (page only)
- applied: line 40: set 01 / AIM-9 / AIM-9JULI / ESP|master date_basis = 'Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 46), Mirage…': date_basis "approximate (source: 'A principios de los noventa se modernizaron en …" -> 'Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 46), Mirage…' (page only)
- applied: line 41: set 01 / AIM-9 / AIM-9JULI / ESP|master sources = 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ; https://w…': sources 'https://www.defensa.com/espana/guardia-civil-hace-cargo-misil-sidewin…' -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ; https://w…' (page only)
- applied: line 42: set 03 / LS-6 / LS-6/500 / PAK sources = 'SIPRI Arms Transfers Database: LS-6-500 from China (ordered 2008, del…': sources 'SIPRI Arms Transfers Database: LS-6-500 from China' -> 'SIPRI Arms Transfers Database: LS-6-500 from China (ordered 2008, del…' (page only)
- applied: line 43: set 08 / CLDP / CLDP / ITA ioc = '1997': ioc 1992 -> 1997 (page only)
- applied: line 44: set 08 / CLDP / CLDP / ITA foc = '1998': foc 1994 -> 1998 (page only)
- applied: line 45: set 08 / CLDP / CLDP / ITA confidence = 'High': confidence 'Medium' -> 'High' (page only)
- applied: line 46: set 08 / CLDP / CLDP / ITA sources = 'SIPRI Arms Transfers Database: 10 CLDP from France, ordered 1996, del…': sources 'http://sistemasdearmas.com.br/ca/pdl04seggeneuropa.html [ioc] https:/…' -> 'SIPRI Arms Transfers Database: 10 CLDP from France, ordered 1996, del…' (page only)
- applied: line 47: set 08 / CLDP / CLDP / ITA date_basis = 'SIPRI delivery record: 10 CLDP from France, ordered 1996, delivered 1…': date_basis 'service entry 1992; FOC = IOC + 2; Italian Air Force Tornado IDS; 12 …' -> 'SIPRI delivery record: 10 CLDP from France, ordered 1996, delivered 1…' (page only)
- applied: line 48: set 08 / 2 in rocket pack / 2 in rocket pack (22) / GBR designer_used = 'no': designer row code 'GBR' -> blank; designer code out of master G of lgt_rocket_pack
- applied: line 49: set 02 / AGM-65 / RB 75T / SWE confidence = 'High': confidence 'Medium' -> 'High' (page only)
- applied: line 50: set 02 / AGM-65 / RB 75T / SWE date_basis = 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); only user …': date_basis "service entry (FMV text: 'Robot 75T kom till 1989-90'; range start us…" -> 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); only user …'; master mr_viggen_rb75t
- applied: line 51: set 02 / AGM-65 / RB 75T / SWE sources = 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf ; h…': sources 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf [io…' -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf ; h…'; master mr_viggen_rb75t
- applied: line 52: set 02 / Kh-29 / Kh-29TE / RUS confidence = 'Low': confidence 'Medium' -> 'Low' (page only)
- applied: line 53: set 02 / Kh-29 / Kh-29TE / RUS date_basis = 'no delivery record found; 1997 = year of adoption and first export co…': date_basis 'export variant: 1997 is its first delivery to anyone, not to Russian …' -> 'no delivery record found; 1997 = year of adoption and first export co…'; master plaaf_kh-29te
- applied: line 54: set 02 / Kh-29 / Kh-29TE / RUS sources = 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; https://ru.…': sources 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e' -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; https://ru.…'; master plaaf_kh-29te
- applied: line 55: set 08 / LAU-68 / LAU-68D/A / USA master_date_basis = "Dates are the LAU-68D/A's (the only dated variant). Only dated delive…": master date_basis -> "Dates are the LAU-68D/A's (the only dated variant). Only dated delive…" on usn_lau-68 (master only)
- applied: line 56: merge 01 / AIM-9 / AIM-9JULI / ESP = 'keep=1996': kept IOC 1996; it takes code ESP and the deleted rows' sources; deleted ESP, no IOC (https://www.defensa.com/espana/guardia-civil-hace-cargo-misi)
- applied: line 57: set 01 / AIM-9 / AIM-9B / USA|master date_basis = 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force…': date_basis 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force…'; master usn_aim-9b, swe_rb24
- applied: line 58: set 01 / AIM-9 / AIM-9L / USA|master date_basis = 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon …': date_basis 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; full production 1…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon …'; master usn_aim-9l, swe_rb24l, mr_viggen_rb74, mr_gripen_rb74
- applied: line 59: set 01 / AIM-9 / AIM-9M / USA|master date_basis = 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the US…': date_basis 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the US…' -> 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the US…'; master usn_aim-9m

## "designer used: no": codes taken out

- master G of it_marte_mk2: ITA out (Marte / MBDA Marte ER, decision 23)
- master G of lgt_rocket_pack: GBR out (2 in rocket pack / 2 in rocket pack (22), decision 13)
- PL-15 / PL-15E: Glossary Operators lose nothing (other rows on the page keep CHN)
- Kh-59 / Kh-59ME: Glossary Operators lose nothing (other rows on the page keep RUS, SUN)
- Kh-59 / Kh-59MK: Glossary Operators lose nothing (other rows on the page keep RUS, SUN)
- YJ-9 / YJ-9E: Glossary Operators lose nothing (other rows on the page keep CHN)
- AVQ-23 / AVQ-23E: Glossary Operators lose nothing (other rows on the page keep USA)
- Litening / Litening-5: Glossary Operators lose nothing (other rows on the page keep ISR)
- AIM-9 / AIM-9JULI: Glossary Operators lose nothing (other rows on the page keep DEU)
- Marte / MBDA Marte ER: Glossary Operators lose nothing (other rows on the page keep ITA)
- 2 in rocket pack / 2 in rocket pack (22): Glossary Operators lose GBR

## Left as live

- Penguin Mk 2 Mod 7: the USA row and the Spain row keep first test 1990 (the Techeval/Opeval figure that decision 14 says is not a first test); the owner has not ruled (review M6).
- AIM-9JULI: its designer row ("research pending") and its master row spa_aim-9juli (dates, G) stay as they are live: researched again first, sent later in a batch of their own (ruling 21; the line is dropped above).

## Master block sorts (the last update of `master.json`)

Each block is sorted by C, then by B, after the writes (as Task 8 and the fix wave did): Air-to-surface missiles rows 18:24; Pods and racks rows 3:108.

Expected moves: Matra Type 155 (fr_type155_sneb) 25 -> 26; HVAR rails (gre_hvar_rack) 26 -> 27; AN/AAQ-28 (usaf_aaq-28_litening, usn_aaq-28_litening) 27 -> 28; Litening III (mr_gripen_litening) 28 -> 29; spa_litening (spa_litening) 29 -> 30; BOZ chaff pod (am_boz) 30 -> 31; CLDP (am_cldp) 31 -> 25.

## Live sheet changes (all steps)

Live rows are the rows as they are now (after the fix wave); new rows are after this round's edits.

- Air-to-air missiles / AIM-7 row 3 (AIM-7C / USA / IOC 1958): IOC blank -> 1958; FOC blank -> 1960; Confidence 'Low' -> 'High'; Date basis blank -> 'first delivery 1958 (US Navy production Jan/Sep 1957, enter…'; Sources / notes 'designer dates: research pending' -> 'http://www.designation-systems.net/dusrm/m-7.html ; https:/…'
- Air-to-air missiles / AIM-9 row 3 (AIM-9B / USA / IOC 1956): Date basis 'service entry 1956 (USAF fact sheet: th…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the…'
- Air-to-air missiles / AIM-9: removed live row 87: AIM-9JULI / DEU / IOC -
- Air-to-air missiles / AIM-9: removed live row 88: AIM-9JULI / (Spain) / IOC -
- Air-to-air missiles / AIM-9: removed live row 89: AIM-9JULI / ESP / IOC -
- Air-to-air missiles / AIM-9: added, new row 87: AIM-9JULI / (Germany) / IOC 1996 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ;…)
- Air-to-air missiles / AIM-9: added, new row 88: AIM-9JULI / ESP / IOC 1996 (https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ;…)
- Air-to-air missiles / AIM-9 row 91 (AIM-9L / USA / IOC 1977): Date basis 'first delivery 1977; FOC = IOC + 2; USN…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospa…'
- Air-to-air missiles / AIM-9: removed live row 120: AIM-9L/I / USA / IOC -
- Air-to-air missiles / AIM-9: added, new row 119: AIM-9L/I / DEU / IOC 1989 (https://www.forecastinternational.com/archive/disp_old_pdf.…)
- Air-to-air missiles / AIM-9: removed live row 125: AIM-9L/I / (Germany) / IOC -
- Air-to-air missiles / AIM-9 row 127 (AIM-9M / USA / IOC 1983): Date basis 'first delivery 1983; FOC = IOC + 2; USN…' -> 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repe…'
- Air-to-air missiles / Meteor row 4 (Meteor / ESP / IOC 2014): FOC 2022 -> 2020; Date basis 'first delivery 2014; Spain: 100 missile…' -> 'first delivery 2014 (100 Meteor delivered 2014-2020, produc…'; Sources / notes 'hidden sheet, from Air-to-air missiles …' -> 'https://fly-news.es/defensa-industria/espana-ensena-meteor …'
- Air-to-air missiles / PL-15: removed live row 5: PL-15E / CHN / IOC -
- Air-to-air missiles / PL-15: added, new row 5: PL-15E / (China) / IOC 2021 (SIPRI Arms Transfers register (local file c27b6a5c-trade-re…)
- Air-to-air missiles / PL-5 row 8 (PL-5E / CHN / IOC 1997): IOC blank -> 1997; FOC blank -> 1999; Date basis blank -> 'PLAAF IOC 1997 per PLA AAM chronology (forum compilation; J…'; Sources / notes 'designer dates: research pending' -> 'https://www.key.aero/forum/modern-military-aviation/2716-a-…'
- Air-to-surface missiles / AGM-45 row 3 (AGM-45A / USA / IOC 1964): IOC blank -> 1964; FOC blank -> 1966; First test blank -> 1962; Confidence 'Low' -> 'Medium'; Date basis blank -> 'initial deliveries to US Navy 1964 (Navy service 1965, USAF…'; Sources / notes 'designer dates: research pending' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.…'
- Air-to-surface missiles / AGM-65 row 22 (RB 75T / SWE / IOC 1989): Confidence 'Medium' -> 'High'; Date basis "service entry (FMV text: 'Robot 75T kom…" -> 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); …'; Sources / notes 'https://robotmuseum.se/wp-content/uploa…' -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robot…'
- Air-to-surface missiles / AGM-84 row 9 (AGM-84H / USA / IOC 1998): IOC blank -> 1998; FOC blank -> 2000; First test blank -> 1997; Confidence 'Low' -> 'High'; Date basis blank -> 'first production missiles delivered to US Navy April 1998; …'; Sources / notes 'designer dates: research pending' -> 'http://designation-systems.net/dusrm/m-84.html ; http://man…'
- Air-to-surface missiles / AGM-88 row 29 (AGM-88F / USA / IOC 2013): IOC blank -> 2013; FOC blank -> 2015; First test blank -> 2012; Confidence 'Low' -> 'Medium'; Date basis blank -> 'USAF HCSM full-rate production Jan 2013 with first unit del…'; Sources / notes 'designer dates: research pending' -> 'https://www.airforce-technology.com/news/newsusaf-hcsm-miss…'
- Air-to-surface missiles / AS.11: added, new row 3: AS.11 / FRA / IOC 1956 (hidden sheet, from Air-to-surface missiles row 17; https://…)
- Air-to-surface missiles / AS.11: removed live row 4: AS.11 / FRA / IOC 1956
- Air-to-surface missiles / AS.12: added, new row 3: AS.12 / FRA / IOC 1960 (hidden sheet, from Air-to-surface missiles row 18; https://…)
- Air-to-surface missiles / AS.12: removed live row 4: AS.12 / FRA / IOC 1960
- Air-to-surface missiles / Brimstone row 9 (Brimstone-2 / GBR / IOC 2016): IOC blank -> 2016; FOC blank -> 2018; First test blank -> 2013; Confidence 'Low' -> 'High'; Date basis blank -> 'entered RAF service on Tornado GR4 13 July 2016 (first deli…'; Sources / notes 'designer dates: research pending' -> 'http://www.gov.uk/government/news/improved-brimstone-missil…'
- Air-to-surface missiles / Kh-29 row 7 (Kh-29TE / (Russia) / IOC 1997): Confidence 'Medium' -> 'Low'; Date basis 'export variant: 1997 is its first deliv…' -> 'no delivery record found; 1997 = year of adoption and first…'; Sources / notes 'https://bigenc.ru/c/aviatsionnaia-raket…' -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; h…'
- Air-to-surface missiles / Kh-31: removed live row 16: Kh-31M / SUN / IOC -
- Air-to-surface missiles / Kh-31: added, new row 16: Kh-31M / RUS / IOC 2007 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- Air-to-surface missiles / Kh-58: removed live row 10: Kh-58U / SUN / IOC -
- Air-to-surface missiles / Kh-58: added, new row 10: Kh-58U / SUN / IOC 1991 (https://en.wikipedia.org/wiki/Kh-58 ; http://xn--80aafy5bs.…)
- Air-to-surface missiles / Kh-59: removed live row 9: Kh-59ME / SUN / IOC -
- Air-to-surface missiles / Kh-59: added, new row 9: Kh-59ME / (Russia) / IOC 2001 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- Air-to-surface missiles / Kh-59: removed live row 14: Kh-59MK / SUN / IOC -
- Air-to-surface missiles / Kh-59: added, new row 14: Kh-59MK / (Russia) / IOC 2008 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- Air-to-surface missiles / Marte row 5 (Marte-1 / ITA / IOC 1977): IOC blank -> 1977; FOC blank -> 1979; Confidence 'Low' -> 'Medium'; Date basis blank -> 'first delivery 1977 (Italian Navy, 450 Marte Mk 1 delivered…'; Sources / notes 'designer dates: research pending' -> 'https://en.wikipedia.org/wiki/Sea_Killer_/_Marte ; https://…'
- Air-to-surface missiles / Marte: removed live row 8: MBDA Marte ER / ITA / IOC 1987
- Air-to-surface missiles / Marte: removed live row 9: MBDA Marte ER / QAT / IOC 2023
- Air-to-surface missiles / Marte: added, new row 8: MBDA Marte ER / (Italy) / IOC 2023 (SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER f…)
- Air-to-surface missiles / Marte: added, new row 9: MBDA Marte ER / QAT / IOC 2023 (SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER f…)
- Air-to-surface missiles / Penguin row 6 (Penguin Mk 2 Mod 7 / (Norway) / IOC 1991): IOC 1994 -> 1991; FOC 1996 -> 1993; Confidence 'Low' -> 'Medium'; Date basis 'first Mk 2 Mod 7 (AGM-119B) deliveries …' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991…'; Sources / notes 'https://designation-systems.net/dusrm/m…' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 M…'
- Air-to-surface missiles / Penguin: removed live row 13: Penguin Mk 2 Mod 7 / USA / IOC 1991
- Air-to-surface missiles / Penguin: removed live row 14: Penguin Mk 2 Mod 7 / USA / IOC 1991
- Air-to-surface missiles / Penguin: added, new row 13: Penguin Mk 2 Mod 7 / USA / IOC 1991 (SIPRI Arms Transfers Database (USA from Norway, Penguin-2 M…)
- Air-to-surface missiles / YJ-9: removed live row 5: YJ-9E / CHN / IOC -
- Air-to-surface missiles / YJ-9: added, new row 5: YJ-9E / (China) / IOC 2016 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- Bombs / GBU-49: removed live row 3: GBU-49 / USA / IOC 2018
- Bombs / GBU-49: removed live row 4: GBU-49 / FRA / IOC 2005
- Bombs / GBU-49: removed live row 5: GBU-49 / FRA / IOC 2009
- Bombs / GBU-49: added, new row 3: GBU-49 / USA / IOC 2007 (https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…)
- Bombs / GBU-49: added, new row 4: GBU-49 / FRA / IOC 2007 (https://raytheon.mediaroom.com/index.php?item=910&s=43 ; ht…)
- Bombs / LS-6 row 11 (LS-6/500 / PAK / IOC 2010): Sources / notes 'SIPRI Arms Transfers Database: LS-6-500…' -> 'SIPRI Arms Transfers Database: LS-6-500 from China (ordered…'
- Pods and racks / 2 in rocket pack: removed live row 3: 2 in rocket pack (22) / GBR / IOC 1968
- Pods and racks / 2 in rocket pack: added, new row 3: 2 in rocket pack (22) / (United Kingdom) / IOC 1968 (http://www.aeroflight.co.uk/aircraft/types/type-details/eng…)
- Pods and racks / AVQ-23: removed live row 5: AVQ-23E / USA / IOC -
- Pods and racks / AVQ-23: added, new row 5: AVQ-23E / (United States) / IOC 1978 (https://web.archive.org/web/20110606203517/http://www.raf.m…)
- Pods and racks / CLDP: removed live row 3: CLDP / ITA / IOC 1992
- Pods and racks / CLDP: added, new row 3: CLDP / FRA / IOC 1993 (hidden sheet, from Pods and racks row 36; https://eurosae.c…)
- Pods and racks / CLDP: added, new row 4: CLDP / ITA / IOC 1997 (SIPRI Arms Transfers Database: 10 CLDP from France, ordered…)
- Pods and racks / HMP-250: added, new row 4: bel_hmp-250 / KOR / IOC - (https://www.dtaq.re.kr/out/file/20101224/airforce-04.pdf ; …)
- Pods and racks / LAU-68: removed live row 2: heading **usn_lau-68**
- Pods and racks / LAU-68: removed live row 3: usn_lau-68 / USA / IOC 1985
- Pods and racks / LAU-68: removed live row 4: usn_lau-68 / AUS / IOC 1969
- Pods and racks / LAU-68: added, new row 2: heading **LAU-68**
- Pods and racks / LAU-68: added, new row 3: LAU-68 / USA / IOC - (designer dates: research pending)
- Pods and racks / LAU-68: added, new row 4: LAU-68 / AUS / IOC 1969 (hidden sheet, from Pods and racks row 118; https://fsb.raaf…)
- Pods and racks / LAU-68: added, new row 5: heading **LAU-68D/A**
- Pods and racks / LAU-68: added, new row 6: LAU-68D/A / USA / IOC 1985 (https://www.globalsecurity.org/military/systems/aircraft/sy…)
- Pods and racks / Litening row 3 (Litening / ISR / IOC 1994): IOC blank -> 1994; FOC blank -> 1996; Confidence 'Low' -> 'Medium'; Date basis blank -> 'designer used: yes; Rafael history says Litening began flyi…'; Sources / notes 'designer dates: research pending' -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7…'
- Pods and racks / Litening: removed live row 8: Litening-5 / ISR / IOC -
- Pods and racks / Litening: added, new row 8: Litening-5 / (Israel) / IOC 2021 (SIPRI trade register (local file c27b6a5c-trade-register.cs…)
- master Air-to-air missiles row 11 (spa_aim-9juli): ioc blank -> 1996; foc blank -> 1998; date_sources blank -> 'https://www.boe.es/diario_boe/txt.php?id=BOE-B-1998-42335 ; https://www.defensa…'; date_basis blank -> "estimate (owner's choice): midpoint between a 1994 defensa.com article that sti…"; notes: …'research pending.' -> …'boe.es; defensa.com; desarrolloydefensa.blogspot.com; forecastinternational.com.'
- master Air-to-air missiles row 12 (ger_aim-9l-i): operators 'EGY, KOR, PHL, UKR' -> 'DEU, EGY, KOR, PHL, UKR'; ioc blank -> 1989; foc 1989 -> 1991; date_sources 'https://www.forecastinternational.com/archive/dis…' -> 'https://www.forecastinternational.com/archive/disp_old_pdf.cfm?ARC_ID=370 ; For…'; date_basis "approximate (source: 'supplied by BGT since the l…" -> 'in Luftwaffe service since the late 1980s (Forecast International 1996); 1997 p…'
- master Air-to-air missiles row 36 (usn_aim-9b): date_basis 'service entry 1956 (USAF fact sheet: the AIM-9B e…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force inventory…'
- master Air-to-air missiles row 42 (usn_aim-9l): date_basis 'first delivery 1977; FOC = IOC + 2; USN/USAF join…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon System Acq…'
- master Air-to-air missiles row 43 (usn_aim-9m): date_basis 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-1…' -> 'first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the USAF fact sh…'
- master Air-to-air missiles row 51 (swe_rb24): date_basis 'service entry 1956 (USAF fact sheet: the AIM-9B e…' -> 'service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force inventory…'
- master Air-to-air missiles row 53 (swe_rb24l, mr_viggen_rb74, mr_gripen_rb74): date_basis 'first delivery 1977; FOC = IOC + 2; USN/USAF join…' -> 'first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon System Acq…'
- master Air-to-surface missiles row 18 (gre_as11): country 'Greece' -> 'France'; first_test blank -> 1956; ioc 1969 -> 1956; foc 1971 -> 1958; date_sources 'https://www.sipri.org/sites/default/files/SIPRI%2…' -> 'https://en.wikipedia.org/wiki/SS.11 [ioc] https://eurosae.com/wp-content/upload…'; date_basis 'first delivery 1969; FOC = IOC + 2; Imported from…' -> 'service entry 1956; FOC = IOC + 2; Domestic; French Army/Air Force 1956 (first …'; notes: appends "Moved to France 2026-12-14 (designer: Nord Aviation); Greece's dates are on its operator row."
- master Air-to-surface missiles row 19 (gre_as12): country 'Greece' -> 'France'; first_test blank -> 1957; ioc 1975 -> 1960; foc 1977 -> 1962; date_sources 'https://www.sipri.org/sites/default/files/SIPRI%2…' -> 'https://encyclopedie-des-armes.com/index.php/aviation/air-mer/1357-aerospatiale…'; date_basis 'first delivery 1975; FOC = IOC + 2; SIPRI registe…' -> 'service entry 1960; FOC = IOC + 2; Domestic; French Navy (Aeronavale) air-to-su…'; notes: appends "Moved to France 2026-12-14 (designer: Nord Aviation); Greece's dates are on its operator row."
- master Air-to-surface missiles row 30 (spa_agm-119b): ioc 1994 -> 1991; foc 1996 -> 1993; date_sources 'https://designation-systems.net/dusrm/m-119.html …' -> 'SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B) ; ht…'; date_basis 'first Mk 2 Mod 7 (AGM-119B) deliveries 1994 to US…' -> 'first delivery 1991 (SIPRI: 64 ordered 1989, delivered 1991–1993); US Navy IOC …'; notes: …'designation-systems.net; missilery.info; ffi.no; snl.no.' -> …'SIPRI Arms Transfers Database; globalsecurity.org; designation-systems.net.'
- master Air-to-surface missiles row 67 (it_marte_mk2): operators 'ITA, QAT' -> 'QAT'; first_test 1984 -> 2018; ioc 1987 -> 2023; foc 1989 -> 2025; date_sources 'https://en.wikipedia.org/wiki/Sea_Killer_/_Marte …' -> 'SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 NFH) ; http…'; date_basis 'first delivery / service entry (Italian Navy, SH-…' -> 'first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 NFH, ordere…'
- master Air-to-surface missiles row 129 (plaaf_kh-29te): date_sources 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-…' -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e ; https://ru.wikipedia.…'; date_basis 'export variant: 1997 is its first delivery to any…' -> 'no delivery record found; 1997 = year of adoption and first export contracts (M…'; notes: …'bigenc.ru.' -> …'bigenc.ru; ru.wikipedia.org; nvo.ng.ru.'
- master Air-to-surface missiles row 132 (mr_viggen_rb75t): date_sources 'https://robotmuseum.se/wp-content/uploads/Flygvap…' -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf ; https://sv.…'; date_basis "service entry (FMV text: 'Robot 75T kom till 1989…" -> 'Rb 75T procured 1989-90 (AGM-65A fitted with MAW warhead); only user is Sweden …'
- master Bombs row 76 (mr_gripen_gbu49): ioc 2018 -> 2007; foc 2020 -> 2009; date_sources 'https://www.military.com/dodbuzz/2017/12/01/air-f…' -> 'https://raytheon.mediaroom.com/index.php?item=910&s=43 ; https://www.prnewswire…'; date_basis 'first guidance kits delivered to USAF Jan 2018 fo…' -> 'first delivery to anyone: French Navy Super Etendard Modernise, EP2 IOC 2007 (R…'; notes: …'military.com; af.mil.' -> …'raytheon.mediaroom.com; prnewswire.com; webarchive.nationalarchives.gov.uk; strategypage.com; airforce-technology.com; fr.wikipedia.org.'
- master Pods and racks row 4 (bel_hmp-250): operators blank -> 'KOR'
- master Pods and racks row 27 (usaf_aaq-28_litening, usn_aaq-28_litening): operators 'USA' -> 'ISR, USA'; ioc blank -> 1994; foc blank -> 1996; date_sources blank -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7%A0%D7%99%D7%A0%D7%9…'; date_basis blank -> 'designer used: yes; Rafael history says Litening began flying in the IAF at the…'; notes: …'research pending.' -> …'he.rafael.co.il; aviationweek.com; af.mil.'
- master Pods and racks row 28 (mr_gripen_litening): operators 'SWE' -> 'ISR, SWE'; ioc blank -> 1994; foc blank -> 1996; date_sources blank -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7%A0%D7%99%D7%A0%D7%9…'; date_basis blank -> 'designer used: yes; Rafael history says Litening began flying in the IAF at the…'; notes: …'research pending.' -> …'he.rafael.co.il; aviationweek.com; af.mil.'
- master Pods and racks row 29 (spa_litening): operators 'ESP' -> 'ESP, ISR'; ioc blank -> 1994; foc blank -> 1996; date_sources blank -> 'https://he.rafael.co.il/history/%D7%9C%D7%99%D7%99%D7%98%D7%A0%D7%99%D7%A0%D7%9…'; date_basis blank -> 'designer used: yes; Rafael history says Litening began flying in the IAF at the…'; notes: …'research pending.' -> …'he.rafael.co.il; aviationweek.com; af.mil.'
- master Pods and racks row 31 (am_cldp): country 'Italy' -> 'France'; operators 'ITA' -> 'FRA, ITA'; first_test blank -> 1988; ioc 1992 -> 1993; foc 1994 -> 1995; date_sources 'http://sistemasdearmas.com.br/ca/pdl04seggeneurop…' -> 'https://eurosae.com/wp-content/uploads/2025/05/Bonnet_Avions_militaires_II.pdf …'; date_basis 'service entry 1992; FOC = IOC + 2; Italian Air Fo…' -> 'first delivery 1993; Delivered with the first six Mirage 2000D R1N1L (29 Jul 19…'; notes: appends "Moved to France 2026-12-14 (designer: Thomson-CSF); Italy's dates are on its operator row."
- master Pods and racks row 75 (lgt_rocket_pack): operators 'GBR' -> blank
- master Pods and racks row 107 (usn_lau-68): foc 1988 -> 1987; date_sources 'https://www.globalsecurity.org/military/library/p…' -> 'https://www.globalsecurity.org/military/systems/aircraft/systems/lau-hydra-19.h…'; date_basis 'first delivery 1985; FOC = IOC + 2; US Navy; NTSP…' -> "Dates are the LAU-68D/A's (the only dated variant). Only dated delivery evidenc…"
- workbook 02 Glossary row 22 (AS.11): Designer country (B) 'Greece' -> 'France' (master Glossary: the same in C)
- workbook 02 Glossary row 23 (AS.12): Designer country (B) 'Greece' -> 'France' (master Glossary: the same in C)
- workbook 02 Glossary row 46 (Kh-31): Operators (E) adds RUS (master Glossary: the same in D)
- workbook 08 Glossary row 2 (2 in rocket pack): Operators (E) removes GBR (master Glossary: the same in D)
- workbook 08 Glossary row 34 (CLDP): Designer country (B) 'Italy' -> 'France'; Operators (E) adds FRA (master Glossary: the same in C / D)
- workbook 08 Glossary row 43 (HMP-250): Operators (E) adds KOR (master Glossary: the same in D)
- workbook 08 Glossary row 53 (Litening): Operators (E) adds ISR (master Glossary: the same in D)

## Counts

- Page row lines: 27 removed, 27 added, 16 rewritten.
- Master rows with changed cells: 21; block sorts: 2.
- Glossary rows changed: 7 (in the workbooks; Designer country and Operators also in the master Glossary).
- Results: 20 applied, 9 not applied. Corrections: 58 applied, 0 rejected.

