# Reference sheets vs ALM aircraft sheets

Workbooks: ASW missiles, rockets, charges (14 blocks, 11 stores, 49 operator rows); Air-to-air missiles (94 blocks, 125 stores, 724 operator rows); Air-to-surface missiles (152 blocks, 150 stores, 476 operator rows); Bombs (81 blocks, 93 stores, 432 operator rows); Pods and racks (159 blocks, 230 stores, 426 operator rows); Rockets (22 blocks, 26 stores, 92 operator rows); Sonobuoys (102 blocks, 145 stores, 578 operator rows); Torpedoes (30 blocks, 45 stores, 192 operator rows)

Aircraft sheets read: 516. Stores offered: 630 (+40 that only sit inside containers).

## Store years

- same: 361
- keep base-game date: 98
- review: 69
- rack/rail year: 61
- not on the sheets: 50
- HELD big change: 20
- OVERRIDE mod file date: 5
- UPDATE researched year: 4
- sheet has no year: 2

service_years_patch.json: 4 years to set, 5 mod-file dates to override, 61 rack/rail years, 20 big changes held.

### Big changes applied (5 years or more, High confidence; Brikan's card Dec 15 22:00 UTC)

- am_cldp: 1990 -> 1997 (Pods and racks / CLDP, 2 aircraft)
- fr_meteor: 2016 -> 2021 (Air-to-air missiles / Meteor, 9 aircraft)
- fr_mu_90_air: 1999 -> 2007 (Torpedoes / MU90, 4 aircraft)
- it_marte_mk2: 2017 -> 2007 (Air-to-surface missiles / Marte MK 2/S, 2 aircraft)
- mm_marte: 1990 -> 2007 (Air-to-surface missiles / Marte MK 2/S, 4 aircraft)
- mr_gripen_gbu39: 2006 -> 2016 (Bombs / GBU-39, 2 aircraft)
- spa_aim-120b: 1994 -> 2000 (Air-to-air missiles / AIM-120B, 4 aircraft)
- spa_meteor: 2016 -> 2022 (Air-to-air missiles / Meteor, 1 aircraft)
- usn_agm-65f: 1986 -> 1991 (Air-to-surface missiles / AGM-65F, 7 aircraft)

### Big changes held (5 years or more, Medium or Low confidence; not in the patch)

- mr_gripen_kepd350: 2005 -> 2026 (Medium, Air-to-surface missiles / KEPD 350, 2 aircraft)
- plaaf_kab-1500kr: 1984 -> 2002 (Low, Bombs / KAB-1500Kr, 1 aircraft)
- plaaf_kd-63c: 2015 -> 2024 (Low, Air-to-surface missiles / KD-63C, 3 aircraft)
- plaaf_kd-88a: 2008 -> 2017 (Low, Air-to-surface missiles / KD-88A, 6 aircraft)
- plaaf_kh-29te: 1995 -> 2001 (Low, Air-to-surface missiles / Kh-29TE, 1 aircraft)
- plaaf_ls-6_250: 2008 -> 2019 (Medium, Bombs / LS-6/250, 3 aircraft)
- plaaf_pl-12a: 2010 -> 2016 (Low, Air-to-air missiles / PL-12A, 5 aircraft)
- plaaf_pl-8b: 2000 -> 1994 (Medium, Air-to-air missiles / PL-8B, 6 aircraft)
- plan_yj-83kh: 2008 -> 2017 (Low, Air-to-surface missiles / YJ-83KH, 2 aircraft)
- raaf_aas-38: 1984 -> 1991 (Medium, Pods and racks / AN/AAS-38, 1 aircraft)
- raaf_agm-142e: 2000 -> 2006 (Medium, Air-to-surface missiles / AGM-142E, 3 aircraft)
- raaf_agm-158a: 2003 -> 2009 (Medium, Air-to-surface missiles / AGM-158A, 2 aircraft)
- rnzaf_crv7: 1973 -> 1983 (Low, Rockets / CRV7 (SAP), 3 aircraft)
- usn_agm-158b-2: 2014 -> 2024 (Medium, Air-to-surface missiles / AGM-158B-2, 12 aircraft)
- usn_pod_aww-9: 1967 -> 1975 (Medium, Pods and racks / AN/AWW-9, 3 aircraft)
- wp_aa-13: 2014 -> 1988 (Medium, Air-to-air missiles / R-37, 1 aircraft)
- wp_as-2b: 1961 -> 1979 (Medium, Air-to-surface missiles / K-10SP, 1 aircraft)
- wp_as-4c: 1971 -> 1976 (Medium, Air-to-surface missiles / Kh-22P, 1 aircraft)
- wp_b8m-1: 1975 -> 1982 (Low, Pods and racks / B-8M1, 25 aircraft)
- wp_fantasmagoria: 1990 -> 1982 (Low, Pods and racks / Fantasmagoria, 4 aircraft)

## Per nation

- (aircraft, nation, store) rows where the nation got the store later than the store's own year: 2097 (436 aircraft, 275 stores)
- (store, nation) pairs with no operator row on the sheets: 587, on 260 aircraft
- no-operator-row pairs by workbook: Pods and racks 198, Air-to-surface missiles 186, Air-to-air missiles 121, Rockets 30, Torpedoes 26, ASW missiles, rockets, charges 19, Bombs 7
- nation names without a code (skipped): {'Erusea': 10}
