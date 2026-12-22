# recheck G1/G3 PROGRESS (11 pairs from recheck_81.json)

Started and finished 2026-12-06. Scratch: ~/recheck_g13 (batch_g1.json, batch_g3.json, put.py, backups G1.bak.json / G3.bak.json).
Written into clearance_G1_us_built.json (+7 keys) and clearance_G3_eastern.json (+3 keys). Schema unchanged.

## Written
| key | result | status | main source |
|---|---|---|---|
| F-4D Phantom II\|agm-45 | 1970 (USAF) | sourced | T.O. 1F-4C-34-1-1 (15 Mar 1970) F-4D chapter: AGM-45 weapon system, WRCS AGM-45 mode (archive.org) |
| F-4E Phantom II\|gbu-10 | 1972 (USAF) | sourced | Air Power History, Summer 2020: 334th/335th TFS F-4Es at Ubon also dropped LGBs (buddy-lased by Pave Knife F-4Ds) |
| gre_f-4e\|gbu-10 | 2002 | sourced | Joe Baugher f4_45 (Peace Icarus 2000: Paveway I/II/III); mirrors gre_f-4e\|gbu-12 |
| rok_f4e\|gbu-10 | 1987 | sourced | Wikipedia Pave Tack: ROKAF pods ordered 1984 for delivery 1987 |
| F/A-18A (AF-18A) Hornet\|agm-88 | never | sourced | ADM May 2009: RAAF had not ordered AGM-88; Air 5398 gave only AGM-142; ALARM dropped |
| F/A-18A HUG Hornet\|agm-88 | never | sourced | Wikipedia RAAF weapons list: AGM-88 carried by EA-18G and F/A-18F only |
| SH-3D (Agusta)\|mk-54:airdepthcharge | 1969 | user_ai | milavia (first MM SH-3D Dec 1968); Mk 54 type only from Google AI |
| J-5 (Chinese MiG-17F)\|type-3-250 | never | sourced | Sina 2006 (Guoji Zhanwang): type-3 low-drag bombs for Q-5/J-6/J-7/J-8/JH-7, deployed mainly after the 1980s |
| F-5 (export J-5 / MiG-17F)\|type-3-250 | never | sourced | same as J-5 |
| MiG-17AS\|fab-250 | 1954 (CORRECTION from 1962) | sourced | globalsecurity: MiG-17AS production decree 11 May 1954; airwar.ru mig17: 250 kg bombs on D-4-50 holders |

## Left out (nothing found that holds up)
- F/A-18A (AF-18A) Hornet|agm-65 and F/A-18A HUG Hornet|agm-65: Wikipedia RAAF weapons list says Maverick was "carried by the F/A-18 Hornet" (now obsolete), with no date; RAAF Hornet article, ADM and Defence pages give no Maverick; Defense's 2003 Iraq report says RAAF Hornets used only GBU-10/GBU-12; navalofficer.com.au names the AP-3C as the RAAF Maverick carrier. Google AI claimed AGM-65G on Hornets in 2003, which the Defense report contradicts. SIPRI web search was inconclusive (direct SIPRI API call was blocked; not retried).
- S-2F Tracker|mk-46 (Italy): AM page gives Tracker service 1957 to the 1970s (reduced from 1972); no Italian source on torpedo types. Google AI contradicted itself (leading query: Mk 44 and Mk 46; neutral query: Mk 34/41/43/44, Mk 46 standard only with the Atlantic). No year, no reliable never.

## Notes for the coordinator
- MiG-17AS: the 1954 MiG-17AS is the S-21 rocket fit (AS-21). The game's MiG-17AS (More MiGs: UB-16, AA-2 from 1962) is the later multirole fit; keep 1962 if the year should follow that fit.
- J-5/F-5 never-entries are absence-based (moderate confidence), like gre_f-4e|agm-62.
- F-4D|agm-45: 1970 is the manual date; the capability may be as early as 1967.
- iriaf_f-4e|gbu-10 not overridden: IRIAF LGB use is documented only for F-4Ds (Sept 1981 buddy-lasing with AVQ-9).
