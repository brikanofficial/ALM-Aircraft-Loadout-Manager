# clearance_G3_eastern PROGRESS (TASK_366 phase 4, G3 clearance years)

Output: research/charts/clearance_G3_eastern.json (written via ~/clr_g3/put.py read-modify-write; batch scripts b1..b8.py in ~/clr_g3).
G3 pairs: 214 (148 cleared_from_unknown, 9 document, 57 aircraft_stock).

## Status (2026-12-06): DONE for this pass
- Entries written: 194 = 169 dated ("sourced") + 25 {"never": true}.
- Convention (coordinator): never-cleared pairs = {"never": true, source, status, ...} without cleared_from; put.py converts 9999 in batch files; "until" supported (none used).
- Clusters done: MiG-21 family (Finland = never), MiG-23 family (MS: R-23/Kh-23/R-60 never), MiG-17/17F, Lim-6bis, MiG-25BM, MiG-27, Su-15TM, Su-24/24M/24KM (early Su-24: Kh-25ML/KAB/Kh-29 never), Tu-16K-10-26, Tu-22M2, Yak-38/38M1, Su-27/27SM/27K/33/27KU/27KUB/30M/30MKK/30SM/35S, Q-5/Q-5I, H-6K/J/N, J-10A/C, J-11 family (J-11B line R-73/R-27 never), J-7II, J-8B/E/F, J-16, J-15T, Z-9F, Ka-28 (Kh-35 never), Ka-27PL.

## Left out (20 pairs)
- Unknown year: F-5 (export J-5)|type-3-250, J-5|type-3-250 (J-5 had 250 kg bombs from 1956, but the -3 low-drag type's introduction year is unsourced: Q-5 era per globalsecurity vs early 1990s per SAC-M/globalmil); MiG-17AS|fab-250 (AS conversion year not found; MiG-17F had 250 kg from 1953); Su-30SM|as-20 and Su-35S|as-20 (Kh-35U integration year not found); J-8E|type-3-250 (no source for bombs on the J-8E; 2016 document default kept).
- Spot-check only, stock default left: H-6J/K(early)/K(late)/N|kd-88 (KD-88 on H-6K not verified), J-10A|pl-12, J-7E|pl-5, J-8B|pl-8, SH-5|a-244, SH-5|yj-1, MiG-21bis Lazur-M (1982)|aa-2, MiG-21SM|aa-2, Su-27 (S/P)|aa-11, Su-27K|aa-11, Su-33|aa-11.

## Open questions
- Fictional/project airframes given base-type years: MiG-23 (sheet wp_mig-23a, carrier, = MLD 1982), Su-24KM (= Su-24M), Yak-38M1 (= Yak-38M 1985), Su-27KU/KUB (= 1999 first flight; could be never).
- Su-30M assumed to be the Su-30M2 (2010).
- Su-33/Su-27K bombs set to 2016 (SVP-24 upgrade, Syria); airwar says no strike role at first stage, Western refs list unguided AG - 1998 if accepted.
- Tu-16K-10-26 fab-500 = 1973 (Tu-16K-10-26B, "early 1970s").
- Kh-31 on Su-24M cleared 1988 but line units never modified.
- J-16 bombs moved to 2020 (public strike role); GB3 on J-10A (2012) PLAAF service unconfirmed; H-6J/N bomb carriage not specifically confirmed.
