# recheck_G2 progress (user instructions 2026-12-06)

Scope: the 70 keys of recheck_81.json that belong to clearance_G2_european_other.json.
Groups: A = weak never (ai_lead) 24; B = year with ai_lead 17; C = no entry 29.
Scratch: ~/recheck_g2 (apply.py = read-modify-write; backup of the JSON taken before the write).
Status: DONE. 55 entries changed or added, none outside the 70 keys.

## A (24): all set to never, status user_ai, note "user decision 2026-12-06"
- 13 non-laser: 2000BM/DP/EM/H/P/TH fr_mica-ir; F1A am-39 and super-530; Typhoon C.16 agm-88;
  Hunter FGA.71 agm-65; T-2 asm-1; SA321 and SA321G Super Frelon mk-54.
- 11 laser pairs checked for buddy-lasing / ground designation / GPS-only GBU-49 first. All negative:
  - Ukraine 2000-5F gbu-12/49: only AASM (GPS/INS seen) and SCALP on the -5F (TWZ 2026); RUSI 2026 lists GBU-39, GBU-62, AASM; no Paveway or GBU-49 supplied.
  - Egypt 2000BM/EM gbu-49: ATLIS II + AS-30L bought; Al Tariq GNSS/laser kits since 2021; EAF has GBU-12/16/24 but no GBU-49.
  - Peru 2000P/DP gbu-12/49: ATLIS II; FAP laser stores AS-30L, BGL 250/400, Lizard 4; no Paveway or GBU-49.
  - Chile Mirage 5 / 50 Pantera / 50FC as-30: no AS-30(L) ever bought; LGBs were Israeli Griffin (1995).

## B (17): all set to user_ai, no year changed (none contradicted)
- F1CE/F1EE am-39 1999; F1CE r-550 1977-1987; F1EE r-550 1980-1987; Rafale B/C export (+late) gbu-12 2015;
  Rafale M export gbu-12, (late) fr_mica-ir, (late) gbu-12 2028; Typhoon C.16 mk-82 2016; T-2 m-117/mk-82 1975;
  Gripen C gbu-16 2004 (confirmed); Gripen E gbu-16/mk-82 2022 (caveat: Saab 2023 says A/G integration still continuing).

## C (29): 12 years sourced, 2 never sourced, 15 left out
- 2014 (DDTC 14-055, Paveway II + Enhanced Paveway II on UAE Mirage 2000): 2000-9 gbu-49, 2000-9DAD gbu-49,
  2000DAD gbu-12/49, 2000EAD gbu-49, 2000RAD gbu-12/49.
- Mirage 5 (Chile = Elkan) aim-9 1995 (defensa.com 1995, wired for AIM-9L); Mirage 50 Pantera aim-9 1988 (FACh CEEA).
- Tornado IDS (A-200A, 1990s / MLU) agm-88 1993 (IDS-HARM, theaviationist 2022); IT-ECR gbu-16 2013 (Leonardo, RET8; medium confidence).
- Wasp HAS.1 mk-46 1972 (Hansard 17 Feb 1972 purchase).
- never: 2000-5DDA and 2000-5EDA fr_mica-ir (Qatar: MICA-EM 1994, MICA-IR only 2015 for Rafale).
- Left out (nothing found): Qatar 2000-5DDA/5EDA (+late) gbu-49 (4); Egypt 2000BM/EM gbu-12 (2; ATLIS II + EAF GBU-12 stock, no Mirage use shown);
  India 2000H/TH/I/TI gbu-49 and mk-82 (8; IAF Mirage stores found: Paveway II on 1000 lb, BGL 1000, Spanish 250 kg, Spice, Crystal Maze, Hammer, MICA);
  Mirage 50FC (Chile) aim-9 (1; only xairforces "AIM-9E for F-5E and Mirage-50").

## Flags for the main session
- New IDS-MLU agm-88 = 1993 conflicts with existing never on "Panavia Tornado IDS (A-200A)|agm-88" (not in this recheck).
- UAE 2014 years on EAD/RAD/DAD apply to airframes already at -9 standard by then.
