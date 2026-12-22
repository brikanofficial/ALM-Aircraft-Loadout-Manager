# Layout V3 migration

Built with: `python3 -m famref.migrate_v3 build`

Each file holds one workbook's updates, in the order they are sent. The first update of each file uses the base revision in its name; update k uses base + k - 1. The Glossary sheets and the master list get no edit. The Specifications label and option-name rows are written once per page and copied (copyCells) for every other block of the workbook, across sheets. Rows that were just inserted are blank, so only their values are written. Row numbers below are rows of the live sheet as it is today (layout V2).

Total: 10 files, 583 updates, 1675056 characters of JSON (1.7 MB), 9937 edits, 16813 null cells written.

## 01 Air-to-air missiles

- File: `01.base43.json`: 101 updates, 1469 edits, 289248 characters of JSON, base revision 43, expected final revision 144
- Pages: 42 (42 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 118; option columns: 92
- Store rows: 126
- copyCells edits: 117; null cells written: 4699
- Stores not found in any source (0): none
- Stores with several source files (8): usn_aim-9l (2 copies, copy unconfirmed); usn_aim-9m (2 copies, copy unconfirmed); spa_meteor (2 copies, copy unconfirmed); fr_meteor (2 copies, copy unconfirmed); mr_gripen_meteor (2 copies, copy unconfirmed); is_python3 (2 copies, copy unconfirmed); wp_aa-12 (2 copies, copy unconfirmed); fr_r550-2 (2 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (9): AIM-424 row 4 (AIM-424); AIM-9 row 102 (AIM-9JULI); AIM-9 row 173 (AIM-9P-3); AIM-9 row 181 (AIM-9P-4); AIM-9 row 192 (AIM-9S); ATASK row 4 (ATASK); Meteor row 4 (Meteor); PL-15 row 8 (PL-15E); R-37 row 4 (R-37)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 02 Air-to-surface missiles

- File: `02.base49.json`: 142 updates, 2560 edits, 443539 characters of JSON, base revision 49, expected final revision 191
- Pages: 72 (72 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 158; option columns: 153
- Store rows: 154
- copyCells edits: 157; null cells written: 6997
- Stores not found in any source (0): none
- Stores with several source files (10): usa_agm-114m_bf (2 copies, copy unconfirmed); usa_agm-114r_mp (2 copies, copy unconfirmed); usn_agm-65d (2 copies, copy unconfirmed); usn_agm-65f (2 copies, copy unconfirmed); usn_agm-88e (2 copies, copy unconfirmed); fr_as11 (2 copies, copy unconfirmed); fr_as12 (2 copies, copy unconfirmed); usa_bgm-71a (2 copies, copy unconfirmed); it_marte_mk2 (2 copies, copy unconfirmed); rn_sea_skua (3 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (15): AKF-98 row 4 (AKF-98); AKF-98 row 9 (AKF-98A); AS.37 row 4 (AS.37); BRM-90 row 4 (BRM-90A); GBU-75 row 4 (GBU-75); Kh-29 row 12 (Kh-29TE); Kh-41 row 4 (Kh-41); Kh-59 row 14 (Kh-59ME); Kh-59 row 21 (Kh-59MK); LD-8 row 4 (LD-8A); Marte row 13 (MBDA Marte ER); Penguin row 9 (Penguin Mk 2 Mod 7); YJ-1 row 4 (YJ-1); YJ-9 row 8 (YJ-9E); YJ-98 row 4 (YJ-98)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 03 Bombs

- File: `03.base34.json`: 79 updates, 1593 edits, 241318 characters of JSON, base revision 34, expected final revision 113
- Pages: 64 (64 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 79; option columns: 85
- Store rows: 88
- copyCells edits: 78; null cells written: 1733
- Stores not found in any source (0): none
- Stores with several source files (5): usn_gbu-12d (2 copies, copy unconfirmed); usn_gbu-24 (2 copies, copy unconfirmed); usn_mk-82 (2 copies, copy unconfirmed); usn_mk-83 (2 copies, copy unconfirmed); usn_mk-84 (2 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (11): 100 kg bomb row 4 (100 kg bomb); BBM2 row 4 (BBM2); BR-125 row 4 (BR-125); BRPS-500 row 4 (BRPS-500); GB-1000 row 4 (GB-1000); GB-250 row 4 (GB-250); GB-3 row 4 (GB-3); GBU-49 row 4 (GBU-49); LS-6 row 4 (LS-6 500kg (ER)); LS-6 row 10 (LS-6/250); LS-6 row 15 (LS-6/500)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 04 Rockets

- File: `04.base11.json`: 21 updates, 382 edits, 63808 characters of JSON, base revision 11, expected final revision 32
- Pages: 19 (19 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 21; option columns: 33
- Store rows: 27
- copyCells edits: 20; null cells written: 367
- Stores not found in any source (0): none
- Stores with several source files (2): adf_fz90 (2 copies, no ALM marker); fr_sneb (2 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (3): 130-2 FFAR row 4 (130-2 FFAR); hpsrak m-49B row 4 (hpsrak m/49B); psrak m-49B row 4 (psrak m/49B)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 05 Torpedoes

- File: `05.base18.json`: 38 updates, 606 edits, 113178 characters of JSON, base revision 18, expected final revision 56
- Pages: 23 (23 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 42; option columns: 79
- Store rows: 51
- copyCells edits: 41; null cells written: 1272
- Stores not found in any source (0): none
- Stores with several source files (5): fr_f17_mod1 (2 copies, no ALM marker); fr_l3 (2 copies, copy unconfirmed); usn_mk50_air (2 copies, copy unconfirmed); usn_mk54_air (3 copies, copy unconfirmed); fr_mu_90_air (3 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (3): A.244 row 8 (A.244/S); MK 54 row 12 (MK 54 M2); Yu-7 row 4 (Y-7C)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 06 ASW missiles, rockets, charges

- File: `06.base5.json`: 6 updates, 123 edits, 20349 characters of JSON, base revision 5, expected final revision 11
- Pages: 6 (6 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 6; option columns: 66
- Store rows: 7
- copyCells edits: 5; null cells written: 169
- Stores not found in any source (0): none
- Stores with several source files (1): usn_haawc_p8 (2 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (1): KSB-2 row 4 (KSB-2)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 07 Sonobuoys

- File: `07.base24.json`: 92 updates, 1368 edits, 215454 characters of JSON, base revision 24, expected final revision 116
- Pages: 52 (52 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 97; option columns: 24
- Store rows: 134
- copyCells edits: 96; null cells written: 792
- Stores not found in any source (0): none
- Stores with several source files (5): usn_ssq-101 (2 copies, copy unconfirmed); usn_ssq-53d (2 copies, copy unconfirmed); usn_ssq-53f (2 copies, copy unconfirmed); usn_ssq-62c (2 copies, copy unconfirmed); usn_ssq-62e (2 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (22): HQS-7 row 4 (HQS-7); HQS-8 row 4 (HQS-8); HQS-9 row 4 (HQS-9); SKF-1 row 4 (SKF-1); SKF-12 row 4 (SKF-12); SKF-14 row 4 (SKF-14); SKF-15 row 4 (SKF-15); SKF-16 row 4 (SKF-16); SKF-18 row 4 (SKF-18); SKF-2 row 4 (SKF-2); SKF-20 row 4 (SKF-20); SSQ-50 row 4 (AN/SSQ-50A); SSQ-530 row 4 (AN/SSQ-530); SSQ-75 row 4 (AN/SSQ-75); SSQ-904 row 4 (SSQ-904); SSQ-906 row 4 (SSQ-906G); SSQ-954 row 4 (SSQ-954); SSQ-955 row 9 (SSQ-955B); SSQ-963 row 4 (SSQ-963A); SSQ-963 row 8 (SSQ-963B); SSQ-963 row 12 (SSQ-963C); SSQ-963 row 16 (SSQ-963D)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 08 Pods and racks

- File: `08.base35.json`: 96 updates, 1696 edits, 265083 characters of JSON, base revision 35, expected final revision 131
- Pages: 82 (82 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 97; option columns: 11
- Store rows: 153
- copyCells edits: 96; null cells written: 717
- Stores not found in any source (0): none
- Stores with several source files (4): usmc_alq-164 (2 copies, copy unconfirmed); usmc_25mm_gunpod (2 copies, copy unconfirmed); usn_lau-33 (2 copies, no ALM marker); adf_lau-68 (2 copies, copy unconfirmed)
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (21): 2 in rocket pack row 4 (2 in rocket pack (22)); 2 × M2HB row 4 (2 × M2HB); 2-bomb rack (China) row 4 (2-bomb rack); 2-bomb rack (Sweden) row 4 (2-bomb rack); 3-bomb rack (China) row 4 (3-bomb rack); 4 × M2HB row 4 (4 × M2HB); 4-bomb rack (China) row 4 (4-bomb rack); AVQ-23 row 8 (AVQ-23E); BD3-UMK2B row 4 (BD3-UMK2B); Bomb rack (Sweden) row 4 (Bomb rack); HF-6 row 4 (HF-6); HMP-250 row 4 (bel_hmp-250); HVAR rails row 4 (HVAR rails); Litening row 11 (Litening-5); MER (China) row 4 (MER); plaaf_yings-iii row 4 (plaaf_yings-iii); RB 04 row 4 (RB 04C); RB 04 row 9 (RB 04D); RB 24 row 4 (RB 24); Rocket rails (Sweden) row 4 (Rocket rails); TER (China) row 4 (TER)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 09 Countermeasures

- File: `09.base7.json`: 3 updates, 52 edits, 8426 characters of JSON, base revision 7, expected final revision 10
- Pages: 3 (3 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 3; option columns: 6
- Store rows: 4
- copyCells edits: 2; null cells written: 30
- Stores not found in any source (0): none
- Stores with several source files (0): none
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (1): Chaff (Soviet Union - Russia) row 4 (Chaff)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none

## 10 Other

- File: `10.base6.json`: 5 updates, 88 edits, 14653 characters of JSON, base revision 6, expected final revision 11
- Pages: 5 (5 converted, 0 rewritten in full, 0 left alone)
- Variant blocks: 5; option columns: 0
- Store rows: 5
- copyCells edits: 4; null cells written: 37
- Stores not found in any source (0): none
- Stores with several source files (0): none
- Each block's first designer row, when it has no operator code, moves into the heading and is deleted (country to B, local designation to D, dates to E-G, confidence to H, basis to J, sources to K, stores to the store rows) (2): MER (United States) row 4 (usn_mer); TER (United States) row 4 (usn_ter)
- Rewritten in full: none
- Left alone (live page differs from its V2 rendering, or left by hand): none
