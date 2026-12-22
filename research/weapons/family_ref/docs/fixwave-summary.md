# Final fix wave: edits for the live sheets

Nothing here has been sent. Each file is a list of updates (each a list of edits, within 64 edit weight and 5,000 cells; insertRows/deleteRows weigh 4 per row). Send the updates of a file in order, each on the latest revision.

Step 0: famref.replay rebuilds the live state (rev-203 import, page_fix_03, the accepted results of batches 01, 02, 03, 07 and final in sent order; master = rev 212 plus the sent writes, i.e. rev 222) and reproduces every file in out/applied cell for cell (tests/test_replay.py). Every edit below is a diff from that state.

| File | Target | Updates | Edits | Weight | Cells | Rows deleted | Rows inserted |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `master.json` | master list (category tabs) | 2 | 28 | 36 | 38 | 0 | 0 |
| `glossary_master.json` | master list, Glossary tab | 1 | 43 | 43 | 67 | 0 | 0 |
| `01.json` | workbook 01 Air-to-air missiles | 12 | 84 | 560 | 797 | 86 | 40 |
| `02.json` | workbook 02 Air-to-surface missiles | 8 | 74 | 389 | 463 | 58 | 27 |
| `03.json` | workbook 03 Bombs | 1 | 19 | 42 | 73 | 5 | 2 |
| `05.json` | workbook 05 Torpedoes | 2 | 27 | 113 | 43 | 24 | 2 |
| `08.json` | workbook 08 Pods and racks | 1 | 8 | 25 | 27 | 4 | 1 |

Workbooks 04, 06, 07, 09, 10 do not change. In each workbook file the page edits come first (each sheet bottom-up), then the Glossary column E writes. New heading rows are inserted below a data row and then take row 2's heading format with copyCells (A2:K2, a heading on every page) before their text is written.

## Fix 1: Group-level SIPRI deliveries no longer credited to a more specific row

Page rows (141 rows, 6 headings):

- Air-to-air missiles / AIM-120: heading added (new row 30): **AIM-120C (variant not stated)**
- Air-to-air missiles / AIM-120 / AIM-120C (variant not stated): 38 row(s) added (new rows 31-68): ARE, AUS, BGR, BHR, CAN, CHE, CHL, CZE, DNK, ESP, FIN, GBR, GRC, HUN, IDN, ISR, ITA, JOR, JPN, KOR, KWT, MAR, MYS, NLD, NOR, OMN, PAK, POL, PRT, QAT, ROU, SAU, SGP, SVK, SWE, THA, TUR, TWN
- Air-to-air missiles / AIM-120 / AIM-120C-5: 38 row(s) removed (live rows 32-40, 42-53, 55-71): ARE, AUS, BGR, BHR, CAN, CHE, CHL, CZE, DNK, ESP, FIN, GBR, GRC, HUN, IDN, ISR, ITA, JOR, JPN, KOR, KWT, MAR, MYS, NLD, NOR, OMN, PAK, POL, PRT, QAT, ROU, SAU, SGP, SVK, SWE, THA, TUR, TWN
- Air-to-surface missiles / AGM-158: heading added (new row 8): **AGM-158B (variant not stated)**
- Air-to-surface missiles / AGM-158 / AGM-158B (variant not stated): 2 row(s) added (new rows 9-10): AUS, POL
- Air-to-surface missiles / AGM-158 / AGM-158B-2: 2 row(s) removed (live rows 10-11): AUS, POL
- Air-to-surface missiles / AGM-158: heading added (new row 13): **AGM-158C (variant not stated)**
- Air-to-surface missiles / AGM-158 / AGM-158C (variant not stated): 1 row(s) added (new rows 14): AUS
- Air-to-surface missiles / AGM-158 / AGM-158C-3: 1 row(s) removed (live rows 14): AUS
- Air-to-surface missiles / AGM-88: heading added (new row 4): **AGM-88B (variant not stated)**
- Air-to-surface missiles / AGM-88 / AGM-88B (variant not stated): 10 row(s) added (new rows 5-14): ARE, DEU, ESP, GRC, ITA, KOR, MAR, SAU, TUR, UKR
- Air-to-surface missiles / AGM-88 / AGM-88B Block II: 10 row(s) removed (live rows 6-15): ARE, DEU, ESP, GRC, ITA, KOR, MAR, SAU, TUR, UKR
- Air-to-surface missiles / AGM-88 / AGM-88B Block IIIA: 10 row(s) removed (live rows 18-27): ARE, DEU, ESP, GRC, ITA, KOR, MAR, SAU, TUR, UKR
- Air-to-surface missiles / Kh-25: heading removed (live row 4): **Kh-25M**
- Air-to-surface missiles / Kh-25 / Kh-25M: 15 row(s) removed (live rows 5-19): AFG, BGR, CSK, DDR, ETH, HUN, IND, IRQ, LBY, PER, POL, ROU, SUN, SYR, VNM
- Air-to-surface missiles / Kh-25: heading added (new row 4): **Kh-25M (variant not stated)**
- Air-to-surface missiles / Kh-25 / Kh-25M (variant not stated): 14 row(s) added (new rows 5-18): AFG, BGR, CSK, DDR, ETH, HUN, IND, IRQ, LBY, PER, POL, ROU, SYR, VNM

Master list:

- Air-to-air missiles row 92 (usn_aim-120c5): G removes ARE, AUS, BGR, BHR, CAN, CHE, CHL, CZE, DNK, FIN, GBR, GRC, HUN, IDN, ISR, ITA, JOR, JPN, KOR, KWT, LTU, MAR, MYS, NLD, NOR, OMN, PAK, POL, PRT, QAT, ROU, SAU, SGP, SVK, SWE, THA, TUR, TWN, UKR
- Air-to-surface missiles row 36 (usn_agm-158b-2): G removes AUS, POL
- Air-to-surface missiles row 37 (usn_agm-158c-3): G removes AUS
- Air-to-surface missiles row 106 (usn_agm-88b): G removes ARE, DEU, ESP, GRC, ITA, KOR, MAR, SAU, TUR, UKR
- Air-to-surface missiles row 107 (usn_agm-88b_blk3a): G removes ARE, DEU, ESP, GRC, ITA, KOR, MAR, SAU, TUR, UKR

## Fix 2: Surface-launched SIPRI deliveries left out (aircraft use only)

Page rows (117 rows, 5 headings):

- Air-to-air missiles / AIM-120 / AIM-120A: 2 row(s) added (new rows 20, 23): NOR, UKR
- Air-to-air missiles / AIM-120 / AIM-120A: 2 row(s) removed (live rows 20, 23): NOR, UKR
- Air-to-air missiles / AIM-120 / AIM-120C-5: 2 row(s) removed (live rows 54, 72): LTU, UKR
- Air-to-air missiles / AIM-120 / AIM-120D: 1 row(s) removed (live rows 79): HUN
- Air-to-air missiles / AIM-132 / AIM-132 (variant not stated): 1 row(s) removed (live rows 9): UKR
- Air-to-air missiles / AIM-7 / AIM-7E: 7 row(s) removed (live rows 12, 14-15, 25-27, 29): BEL, CAN, DNK, MEX, NLD, NOR, UKR
- Air-to-air missiles / AIM-7 / AIM-7F: 1 row(s) removed (live rows 39): COL
- Air-to-air missiles / AIM-7 / AIM-7M: 5 row(s) added (new rows 44-45, 49, 54-55): EGY, GRC, JPN, TWN, UKR
- Air-to-air missiles / AIM-7 / AIM-7M: 14 row(s) removed (live rows 50, 52, 54-59, 63, 66-67, 70-72): ARE, BEL, CHL, DEU, DNK, EGY, ESP, GRC, JPN, NLD, PRT, THA, TWN, UKR
- Air-to-air missiles / AIM-7 / AIM-7P: 4 row(s) removed (live rows 75, 77-79): AUS, KOR, NZL, TUR
- Air-to-air missiles / AIM-9 / AIM-9M: 1 row(s) added (new rows 146): UKR
- Air-to-air missiles / AIM-9 / AIM-9M: 1 row(s) removed (live rows 146): UKR
- Air-to-air missiles / Aspide / Aspide (variant not stated): 18 row(s) removed (live rows 5-6, 8-23): ARG, BRA, CYP, ECU, EGY, ESP, GRC, KWT, LBY, MAR, MYS, NGA, PAK, PER, THA, TUR, UKR, VEN
- Air-to-air missiles / Derby / Derby (variant not stated): 4 row(s) removed (live rows 11, 16-18): ARE, KEN, SGP, VNM
- Air-to-air missiles / IRIS-T / IRIS-T (variant not stated): 1 row(s) added (new rows 12): UKR
- Air-to-air missiles / IRIS-T / IRIS-T (variant not stated): 1 row(s) removed (live rows 12): UKR
- Air-to-surface missiles / AGM-114 / AGM-114 (variant not stated): 2 row(s) removed (live rows 51, 55): SWE, UKR
- Air-to-surface missiles / KS-1 / KS-1 (variant not stated): 6 row(s) removed (live rows 5-8, 11-12): BGR, CHN, CUB, DDR, POL, PRK
- Air-to-surface missiles / Kh-35 / Kh-35 (variant not stated): 2 row(s) added (new rows 5-6): IND, TKM
- Air-to-surface missiles / Kh-35 / Kh-35 (variant not stated): 4 row(s) removed (live rows 5-8): DZA, IND, TKM, VNM
- Air-to-surface missiles / Marte / Marte-1: 1 row(s) removed (live rows 6): IRN
- Air-to-surface missiles / Marte: heading removed (live row 8): **Marte-2**
- Air-to-surface missiles / Marte / Marte-2: 4 row(s) removed (live rows 9-12): ARE, ITA, SEN, TKM
- Air-to-surface missiles / Penguin: heading removed (live row 8): **Penguin-1**
- Air-to-surface missiles / Penguin / Penguin-1: 2 row(s) removed (live rows 9-10): NOR, TUR
- Air-to-surface missiles / Penguin / Penguin-2: 1 row(s) removed (live rows 18): SWE
- Air-to-surface missiles / Sea Skua / Sea Skua (variant not stated): 1 row(s) removed (live rows 8): KWT
- Torpedoes / A.244 / A.244 (variant not stated): 1 row(s) added (new rows 22): SGP
- Torpedoes / A.244 / A.244 (variant not stated): 5 row(s) removed (live rows 13, 15-16, 21, 26): BGD, COL, ECU, MYS, SGP
- Torpedoes / F17: heading removed (live row 4): **F17 (variant not stated)**
- Torpedoes / F17 / F17 (variant not stated): 2 row(s) removed (live rows 5-6): PAK, SAU
- Torpedoes / L3: heading removed (live row 4): **L3 (variant not stated)**
- Torpedoes / L3 / L3 (variant not stated): 2 row(s) removed (live rows 5-6): PAK, PRT
- Torpedoes / MK 43 / MK 43 (variant not stated): 1 row(s) removed (live rows 12): JPN
- Torpedoes / MK 46 / MK 46 (variant not stated): 2 row(s) added (new rows 14, 28): BRA, PRT
- Torpedoes / MK 46 / MK 46 (variant not stated): 5 row(s) removed (live rows 14, 16, 25, 30-31): BRA, CHL, KOR, PRT, SAU
- Torpedoes / MK 54 / MK 54 (variant not stated): 2 row(s) removed (live rows 16, 18): MEX, THA
- Torpedoes / MU90 / MU90 (variant not stated): 5 row(s) removed (live rows 10, 13, 15-17): ARE, DNK, EGY, GRC, MAR
- Torpedoes / Stingray / Stingray (variant not stated): 1 row(s) added (new rows 9): THA
- Torpedoes / Stingray / Stingray (variant not stated): 2 row(s) removed (live rows 9-10): ROU, THA
- Torpedoes / Torped 45: heading removed (live row 4): **Torped 45 (variant not stated)**
- Torpedoes / Torped 45 / Torped 45 (variant not stated): 1 row(s) removed (live rows 5): FIN

Master list:

- Air-to-air missiles row 69 (usn_aim-7e): G removes BEL, CAN, DNK, MEX, NLD, NOR, UKR
- Air-to-air missiles row 72 (usn_aim-7f): G removes COL
- Air-to-air missiles row 73 (usn_aim-7m): G removes ARE, BEL, CHL, DEU, DNK, ESP, NLD, PRT, THA
- Air-to-air missiles row 74 (usn_aim-7p): G removes AUS, KOR, NZL, TUR
- Air-to-air missiles row 94 (usn_aim-120d): G removes HUN

Per family: SIPRI lines left out, page rows removed and codes removed from master G (other rows of a family may only have a later IOC or fewer suppliers listed):

| Family | SIPRI lines left out | Page rows removed | G codes removed |
| --- | ---: | ---: | ---: |
| AIM-7 | 43 | 26 | 21 |
| Aspide | 25 | 18 | 0 |
| AIM-120 | 15 | 5 | 1 |
| MK 46 | 10 | 5 | 0 |
| A.244 | 9 | 5 | 0 |
| Kh-35 | 9 | 4 | 0 |
| KS-1 | 7 | 6 | 0 |
| MU90 | 6 | 5 | 0 |
| Marte | 6 | 5 | 0 |
| Derby | 5 | 4 | 0 |
| AIM-9 | 4 | 1 | 0 |
| F17 | 4 | 2 | 0 |
| AGM-114 | 3 | 2 | 0 |
| L3 | 3 | 2 | 0 |
| Penguin | 3 | 3 | 0 |
| IRIS-T | 2 | 1 | 0 |
| MK 54 | 2 | 2 | 0 |
| Stingray | 2 | 2 | 0 |
| AIM-132 | 1 | 1 | 0 |
| Brimstone | 1 | 0 | 0 |
| MK 43 | 1 | 1 | 0 |
| Sea Skua | 1 | 1 | 0 |
| Torped 45 | 1 | 1 | 0 |
| **Total** | 163 | 102 | 22 |

## Fix 3: Glossary Operators = the union of the page's codes

Workbook Glossary column E (Operators) cells rewritten:

- 01 Air-to-air missiles: 26 rows
  - AIM-120: removes LTU
  - AIM-132: adds AUS, IND, OMN, QAT
  - AIM-7: removes ARE, BEL, CHL, COL, DEU, DNK, MEX, NLD, NOR, NZL, PRT, THA
  - Aspide: adds CHN
  - Firestreak: adds KWT, SAU
  - IRIS-T: adds AUT, NOR, SAU, THA, UKR, ZAF
  - PL-12: adds MMR, PAK
  - PL-15: adds PAK
  - PL-2: adds ALB, BGD, IRN, MMR
  - PL-5: adds LKA, PAK, VEN, ZMB
  - Python 3: adds BRA, CHL, CHN, COL, ECU, SDN, THA, ZAF
  - Python 4: adds BRA, CHL, COL, ECU, IND, SGP, THA, VEN
  - R-23: adds AFG, AGO, BGR, CSK, CUB, DZA, HUN, IND, IRQ, KAZ, LBY, POL, PRK, ROU, SYR
  - R-24: adds BGR
  - R-27: adds AZE, BGD, BGR, BLR, CHN, CSK, CUB, DDR, DZA, ERI, ETH, HUN, IDN, IND, IRN, IRQ, KAZ, MMR, MYS, PER, POL, PRK, ROU, SRB, SVK, SYR, TCD, VEN, VNM, YEM, YUG
  - R-3: adds AFG, AGO, BGD, BGR, COG, CSK, CUB, DDR, DZA, EGY, ETH, FIN, HUN, IDN, IND, IRQ, KHM, LAO, LBY, MNG, NGA, PER, POL, PRK, ROU, SDN, SOM, SYR, UGA, VNM, YEM, YMD, YUG
  - R-40: adds DZA, IRQ, LBY, SYR
  - R-60: adds AFG, AGO, BGR, CSK, CUB, DDR, FIN, HUN, IRN, IRQ, LBY, PER, POL, PRK, ROU, SYR, VNM, YMD, YUG
  - R-73: adds BGD, BGR, CHN, CSK, DDR, DZA, EGY, ERI, ETH, HUN, IDN, IND, IRN, KAZ, MMR, MYS, PER, POL, ROU, SVK, SYR, UGA, UZB, VEN, VNM, YEM, YUG
  - R-77: adds CHN, DZA, EGY, IDN, IND, MYS, PER, SRB, SVK, SYR, VEN, YEM
  - R.530: adds ARG, AUS, BRA, COL, EGY, ISR, JOR, LBN, LBY, MAR, PAK, VEN, ZAF
  - R.550: adds ARE, ARG, AUS, BRA, ECU, EGY, GRC, IND, IRQ, JOR, KWT, LBY, MAR, PAK, PER, QAT, ROU, SAU, TWN, UKR, VEN, ZAF
  - Red Top: adds KWT, SAU
  - Shafrir 2: adds ARG, CHL, COL, ECU, HND, TWN
  - Skyflash: adds SAU
  - Super 530F: adds ECU, ESP, IRQ, JOR, KWT, QAT
- 02 Air-to-surface missiles: 25 rows
  - 9M114: adds BRA, CZE, GEO, HRV, IDN, IND, IRN, IRQ, NGA, POL, UGA
  - AGM-114: adds BHR, CZE, EGY, FRA, GRC, HRV, IDN, ITA, JOR, KOR, LBN, MAR, NLD, NOR, POL, QAT, SAU, SGP, TUN, TUR, TWN
  - AGM-142: adds IND, KOR, TUR, USA
  - AGM-154: adds CAN, FIN, GRC, POL, QAT, SGP, TUR
  - AGM-45: adds GBR, IRN, ISR
  - AGM-65: adds ARE, BEL, BHR, CAN, CHE, CHL, DEU, DNK, EGY, GBR, GRC, HUN, IDN, IRN, IRQ, ISR, ITA, JOR, KEN, KOR, KWT, MAR, MYS, NLD, NZL, OMN, PAK, PER, PHL, POL, PRT, QAT, SAU, SGP, THA, TUR, TWN, YUG
  - AGM-78: adds ISR
  - AGM-84: adds KOR, SAU, TUR
  - AGM-88: adds BHR, QAT, TWN
  - AM-39: adds ARE, ARG, BRA, CHL, EGY, GRC, IRQ, KWT, LBY, PAK, PER, QAT, SAU, VEN
  - JSM: adds JPN
  - KEPD-350: adds KOR
  - Kh-23: adds BGR, DDR, HUN, IND, POL, ROU, VNM
  - Kh-25: adds AFG, BGR, CSK, DDR, ETH, HUN, IND, IRQ, LBY, PER, POL, ROU, SYR, VNM
  - Kh-29: adds BGR, CSK, ETH, IDN, IRN, IRQ, KAZ, LBY, MYS, PER, POL, SRB, VEN, VNM, YEM
  - Kh-31: adds CHN, DZA, IDN, IND, MYS, SYR, UGA, VEN, VNM, YEM
  - Kh-35: adds IND, TKM
  - Kh-58: adds CSK, PER
  - Kh-59: adds CHN, DZA, IND, VEN
  - KS-1: adds EGY, IDN
  - Marte: adds QAT, VEN
  - Penguin: adds AUS, BRA, GRC, NZL, TUR
  - Sea Eagle: adds IND, SAU
  - Sea Skua: adds BRA, DEU, KOR, MYS, TUR
  - YJ-9: adds ZMB
- 03 Bombs: 4 rows
  - GBU-15: adds AUS, ISR
  - GBU-39: adds ARE, AUS, BEL, BGR, DNK, ISR, ITA, JPN, KOR, NLD, NOR, SAU, SGP, SWE, UKR
  - KAB-1500: adds ETH, IND, LBY, MYS, SYR, UGA, VEN, VNM
  - KAB-500: adds ETH, IND, LBY, MYS, SYR, UGA, VEN, VNM
- 05 Torpedoes: 8 rows
  - A.244: adds ARE, GRC, IDN, IND, LBY, NGA, PAK, PER, POL, SGP, SWE, TUR, VEN
  - APR-2: adds IND
  - MK 43: adds FRA
  - MK 44: adds AUS, BRA, CAN, CHL, COL, DEU, ESP, FRA, GBR, GRC, IDN, IND, IRN, ITA, JPN, KOR, NLD, NOR, NZL, PAK, PHL, PRT, THA, TUN, TUR, URY, VEN, ZAF
  - MK 46: adds AUS, BEL, BHR, BRA, CAN, DEU, EGY, ESP, FRA, GBR, ISR, ITA, JPN, NLD, NOR, NZL, PAK, PRT, TUR, TWN
  - MK 54: adds AUS, BEL, DEU, DNK, GBR, IND, KOR, NZL, TUR, TWN
  - MU90: adds AUS, DZA
  - Stingray: adds EGY, NOR, THA
- 08 Pods and racks: 4 rows
  - AVQ-23: adds GBR
  - LAU-5003: adds NZL
  - LAU-68: adds AUS
  - Litening: adds AUS, AUT, BRA, CHL, COL, CZE, DEU, DNK, FIN, GBR, GRC, HUN, IND, ITA, KAZ, NLD, PRT, ROU, SGP, THA, VEN, ZAF

Master Glossary column D: 67 rows rewritten (the same families and values).

## Fix 4: Bogus headings folded into real or group headings; round-2 queue

Page rows (107 rows, 10 headings):

- Air-to-air missiles / R-27: heading removed (live row 8): **R-27R/T**
- Air-to-air missiles / R-27 / R-27R/T: 32 row(s) removed (live rows 9-40): AZE, BGD, BGR, BLR, CHN, CSK, CUB, DDR, DZA, ERI, ETH, HUN, IDN, IND, IRN, IRQ, KAZ, MMR, MYS, PER, POL, PRK, ROU, SRB, SUN, SVK, SYR, TCD, VEN, VNM, YEM, YUG
- Air-to-air missiles / R-27: heading added (new row 8): **R-27R/T (variant not stated)**
- Air-to-air missiles / R-27 / R-27R/T (variant not stated): 31 row(s) added (new rows 9-39): AZE, BGD, BGR, BLR, CHN, CSK, CUB, DDR, DZA, ERI, ETH, HUN, IDN, IND, IRN, IRQ, KAZ, MMR, MYS, PER, POL, PRK, ROU, SRB, SVK, SYR, TCD, VEN, VNM, YEM, YUG
- Air-to-surface missiles / Marte / MBDA Marte ER: 1 row(s) added (new rows 9): QAT
- Air-to-surface missiles / Marte: heading removed (live row 13): **Marte-ER**
- Air-to-surface missiles / Marte / Marte-ER: 2 row(s) removed (live rows 14-15): ITA, QAT
- Air-to-surface missiles / Penguin / Penguin Mk 2: 1 row(s) added (new rows 4): BRA
- Air-to-surface missiles / Penguin / Penguin Mk 2 Mod 7: 6 row(s) added (new rows 7, 9-12, 14): AUS, ESP, GRC, NZL, TUR, USA
- Air-to-surface missiles / Penguin: heading removed (live row 11): **Penguin-2**
- Air-to-surface missiles / Penguin / Penguin-2: 8 row(s) removed (live rows 12-17, 19-20): AUS, BRA, ESP, GRC, NOR, NZL, TUR, USA
- Bombs / GBU-39 / GBU-39: 1 row(s) added (new rows 4): SWE
- Bombs / GBU-39: heading removed (live row 4): **GBU-39/B**
- Bombs / GBU-39 / GBU-39/B: 2 row(s) removed (live rows 5-6): SWE, USA
- Bombs / KAB-500: heading removed (live row 2): **KAB-500/1500**
- Bombs / KAB-500 / KAB-500/1500: 9 row(s) removed (live rows 3-11): ETH, IND, LBY, MYS, SUN, SYR, UGA, VEN, VNM
- Bombs / KAB-500: heading added (new row 2): **KAB-500/1500 (variant not stated)**
- Bombs / KAB-500 / KAB-500/1500 (variant not stated): 8 row(s) added (new rows 3-10): ETH, IND, LBY, MYS, SYR, UGA, VEN, VNM
- Pods and racks / LAU-5003: heading added (new row 6): **LAU-5003 (variant not stated)**
- Pods and racks / LAU-5003 / LAU-5003 (variant not stated): 1 row(s) added (new rows 7): NZL
- Pods and racks / LAU-5003: heading removed (live row 6): **rnzaf_lau-5003**
- Pods and racks / LAU-5003 / rnzaf_lau-5003: 2 row(s) removed (live rows 7-8): CAN, NZL
- Pods and racks / LAU-68: heading removed (live row 2): **adf_lau-68**
- Pods and racks / LAU-68 / adf_lau-68: 2 row(s) removed (live rows 3-4): AUS, USA
- Pods and racks / LAU-68 / usn_lau-68: 1 row(s) added (new rows 4): AUS

Master list:

- Air-to-surface missiles row 30 (spa_agm-119b): G adds AUS, GRC, NZL, TUR
- Air-to-surface missiles row 31 (knm_penguin_mk2): G adds BRA
- Air-to-surface missiles row 67 (it_marte_mk2): G adds QAT
- Bombs row 50 (usn_gbu-39): G adds SWE
- Pods and racks row 107 (usn_lau-68): G adds AUS

research/queue_round2.tsv: 20 designer rows still pending (no research run now):

- Air-to-air missiles / AIM-7 row 3: AIM-7C (United States; SIPRI deliveries only; asked in round 1: no)
- Air-to-air missiles / AIM-9 row 87: AIM-9JULI (Germany; master row, not the designer's; asked in round 1: yes)
- Air-to-air missiles / AIM-9 row 120: AIM-9L/I (United States; master row, not the designer's; asked in round 1: no)
- Air-to-air missiles / PL-15 row 5: PL-15E (China; SIPRI deliveries only; asked in round 1: no)
- Air-to-air missiles / PL-5 row 8: PL-5E (China; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / AGM-45 row 3: AGM-45A (United States; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / AGM-84 row 9: AGM-84H (United States; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / AGM-88 row 29: AGM-88F (United States; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Brimstone row 9: Brimstone-2 (United Kingdom; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Kh-31 row 5: Kh-31A1 (Soviet Union / Russia; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Kh-31 row 16: Kh-31M (Soviet Union / Russia; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Kh-58 row 7: Kh-58A (Soviet Union / Russia; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Kh-58 row 10: Kh-58U (Soviet Union / Russia; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Kh-59 row 9: Kh-59ME (Soviet Union / Russia; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Kh-59 row 14: Kh-59MK (Soviet Union / Russia; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / Marte row 5: Marte-1 (Italy; SIPRI deliveries only; asked in round 1: no)
- Air-to-surface missiles / YJ-9 row 5: YJ-9E (China; SIPRI deliveries only; asked in round 1: no)
- Pods and racks / AVQ-23 row 5: AVQ-23E (United States; SIPRI deliveries only; asked in round 1: no)
- Pods and racks / Litening row 3: Litening (Israel; master row, not the designer's; asked in round 1: yes)
- Pods and racks / Litening row 8: Litening-5 (Israel; SIPRI deliveries only; asked in round 1: no)

## Fix 5: Designer rows: operator code/country on fill, held export cases, GBU-49 France

Page rows (6 rows, 0 headings):

- Air-to-surface missiles / Kh-29 / Kh-29TE: 1 row(s) added (new rows 7): (blank)
- Air-to-surface missiles / Kh-29 / Kh-29TE: 1 row(s) removed (live rows 7): SUN
- Air-to-surface missiles / Penguin / Penguin Mk 2 Mod 7: 1 row(s) added (new rows 6): (blank)
- Air-to-surface missiles / Penguin / Penguin Mk 2 Mod 7: 1 row(s) removed (live rows 5): NOR
- Bombs / GBU-49 / GBU-49: 1 row(s) added (new rows 5): FRA
- Bombs / GBU-49 / GBU-49: 1 row(s) removed (live rows 4): USA

Master list:

- Air-to-surface missiles row 30 (spa_agm-119b): ioc None -> '1994'; foc None -> '1996'; date_sources None -> 'https://designation-systems.net/dusrm/m-119.html ; https://missilery.info/missile/penguin ; https://'; date_basis None -> 'first Mk 2 Mod 7 (AGM-119B) deliveries 1994 to US Navy; no Norwegian-forces delivery record found; n'; notes "Moved 2026-12-14: Spain's research (dates, sources) is on the Penguin page of ALM weapon reference: Air-to-surface missiles. Designer dates: research pending." -> "Moved 2026-12-14: Spain's research (dates, sources) is on the Penguin page of ALM weapon reference: "
- Air-to-surface missiles row 129 (plaaf_kh-29te): ioc None -> '1997'; foc None -> '1999'; date_sources None -> 'https://bigenc.ru/c/aviatsionnaia-raketa-kh-29te-7d327e'; date_basis None -> 'export variant: 1997 is its first delivery to anyone, not to Russian forces (Brikan, Dec 14); adopte'; notes "Moved 2026-12-14: China's research (dates, sources) is on the Kh-29 page of ALM weapon reference: Air-to-surface missiles. Designer dates: research pending." -> "Moved 2026-12-14: China's research (dates, sources) is on the Kh-29 page of ALM weapon reference: Ai"

### Designer rows with an earlier operator row (not changed; for the controller)

| Workbook / sheet | Designation | Designer row | IOC | Operator row | IOC | Its source |
| --- | --- | --- | ---: | --- | ---: | --- |
| 01 / AIM-26 | AIM-26B | USA | 1962 | CAN | 1961 | SIPRI Arms Transfers Database: AIM-26B Falcon from United States |
| 01 / AIM-9 | AIM-9E | USA | 1967 | FRA | 1966 | SIPRI Arms Transfers Database: AIM-9E Sidewinder from United States |
| 01 / AIM-9 | AIM-9J | USA | 1972 | IRN | 1971 | SIPRI Arms Transfers Database: AIM-9J Sidewinder from United States |
| 01 / AIM-9 | AIM-9P-3 | USA | 1983 | SWE | 1977 | https://www.aef.se/Flygvapnet/Notiser/Sidewinder.htm [ioc] |
| 01 / Aspide | Aspide Mk. 1A | ITA | 1988 | CHN | 1987 | hidden sheet, from Air-to-air missiles row 104; https://en.wikipedia.org/wiki/Aspide [ioc] |
| 01 / Meteor | Meteor | GBR | 2016 | ESP | 2014 | hidden sheet, from Air-to-air missiles row 106; https://fly-news.es/defensa-industria/espana-ensena-meteor [ioc,foc] |
| 02 / AGM-65 | AGM-65F | USA | 1991 | ESP | 1990 | hidden sheet, from Air-to-surface missiles row 109; https://www.sipri.org/sites/default/files/08C.%20.pdf [ioc] |
| 02 / AS.11 | AS.11 | GRC | 1969 | FRA | 1956 | hidden sheet, from Air-to-surface missiles row 17; https://en.wikipedia.org/wiki/SS.11 [ioc] |
| 02 / AS.12 | AS.12 | GRC | 1975 | FRA | 1960 | hidden sheet, from Air-to-surface missiles row 18; https://encyclopedie-des-armes.com/index.php/aviation/air-mer/1357-ae |
| 02 / Penguin | Penguin Mk 2 Mod 7 | Norway | 1994 | USA | 1991 | hidden sheet, from Air-to-surface missiles row 101; https://www.globalsecurity.org/military/systems/munitions/agm-119.ht |
| 02 / Penguin | Penguin Mk 2 Mod 7 | Norway | 1994 | USA | 1991 | SIPRI Arms Transfers Database: Penguin-2 from Norway |
| 03 / GBU-49 | GBU-49 | USA | 2018 | FRA | 2005 | hidden sheet, from Bombs row 27; https://raytheon.mediaroom.com/index.php?item=910&s=43 [ioc] |
| 03 / GBU-49 | GBU-49 | USA | 2018 | FRA | 2009 | hidden sheet, from Bombs row 32; https://ottawacitizen.com/news/national/defence-watch/france-to-send-enhanced-paveway-i |
| 03 / GBU-49 | GBU-49 | USA | 2018 | SWE | 2010 | http://czechairforce.com/news/moznosti-dalsi-modernizace-a-provozu-stroju-jas-39c-d-gripen-vzdusnych-sil-acr [ioc] |
| 08 / LAU-68 | usn_lau-68 | USA | 1985 | AUS | 1969 | hidden sheet, from Pods and racks row 118; https://fsb.raafansw.org.au/docPDF/HIST03-Going-Solo-The-Royal-Australian-Air |

## Fix 6: RB 75T back to Sweden

Page rows (2 rows, 1 headings):

- Air-to-surface missiles / AGM-65 / AGM-65A: 1 row(s) removed (live rows 5): SWE
- Air-to-surface missiles / AGM-65: heading added (new row 21): **RB 75T**
- Air-to-surface missiles / AGM-65 / RB 75T: 1 row(s) added (new rows 22): SWE

Master list:

- Air-to-surface missiles row 135 (mr_viggen_rb75t): country 'United States' -> 'Sweden'; ioc None -> '1989'; foc None -> '1991'; date_sources None -> 'https://robotmuseum.se/wp-content/uploads/Flygvapnets_Robotar.pdf [ioc] https://robotmuseum.se/wp-co'; date_basis None -> "service entry (FMV text: 'Robot 75T kom till 1989-90'; range start used) 1989; FOC = IOC + 2; Swedis"; notes "Moved 2026-12-14: Sweden's research (dates, sources) is on the AGM-65 page of ALM weapon reference: Air-to-surface missiles. Designer dates: research pending." -> 'Moved back to Sweden 2026-12-14: Swedish conversion of the AGM-65A, not fielded by the US.'

Then the guidance block is re-sorted (last update of `master.json`): Air-to-surface missiles rows 125:135, by C, then by B. Expected moves: RB 75T 135 -> 132; AJ.168 132 -> 133; AGM-65B 133 -> 134; RB 75 134 -> 135.

## Fix 7: Designer codes in G for the six moves that took a designer row's dates

Master list:

- Air-to-air missiles row 18 (pla_pl-2, plaaf_pl-2): G adds SUN
- Air-to-air missiles row 51 (swe_rb24): G adds USA
- Air-to-air missiles row 52 (swe_rb24j, mr_viggen_rb24j): G adds USA
- Air-to-air missiles row 53 (swe_rb24l, mr_viggen_rb74, mr_gripen_rb74): G adds USA
- Air-to-air missiles row 100 (mr_gripen_rb99): G adds USA
- Sonobuoys row 77 (alm_kan-ssq-53d): G adds USA

## Fix 8: Hidden-sheet rows missed by spelling now on their pages

Page rows (4 rows, 0 headings):

- Air-to-air missiles / Aspide / Aspide Mk. 1A: 1 row(s) added (new rows 4): CHN
- Air-to-surface missiles / AGM-114 / AGM-114K: 1 row(s) added (new rows 6): USA
- Torpedoes / MU90 / MU90: 2 row(s) added (new rows 4, 7): FRA, ITA

Master list:

- Air-to-air missiles row 57 (am_aspide_1_air): G adds CHN

## Fix 9: codes.py comment (no live change)

famref/codes.py: the comment now says North and South Yemen are coded (YEM, YMD).

## Left for the owner (nothing changed)

- The 15 designer rows with an earlier operator row (table under fix 5).
- AIM-9L/I (Air-to-air missiles / AIM-9): the designer row is pending under the family designer, the United States, but the master row is German and the AIM-9L/I may be a German upgrade like the AIM-9JULI (Germany in data/designation_designers.tsv); in research/queue_round2.tsv.
- fr_tv-ct_cldp (hidden sheet, Pods and racks row 36, France, 1993): probably the Thomson-CSF CLDP, whose master row am_cldp is filed under Italy; on no page (data/hidden_no_page.tsv).
- MBDA Marte ER (master row 67, store it_marte_mk2): keeps its own heading and its own row's dates (IOC 1987, which looks like the Marte Mk 2's); SIPRI's Marte-ER (Qatar, 2023) is on that heading; nothing is taken from the Marte MK 2/S row.

