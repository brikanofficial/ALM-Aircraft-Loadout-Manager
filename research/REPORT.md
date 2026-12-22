# limits.csv report

Rows: 518 (428 for the 429 files in build/stations; `profile_` is not an aircraft; 90 extra rows for scan-only aircraft that had no sheet at research time, flagged in the note). 210+ distinct real type/variants.

Counts by confidence, station-sheet files only (428): high 44, medium 208, low 166, blank (no figure) 10.
All rows incl. extras (518): high 44, medium 261, low 203, blank 10.

## What the confidence values mean here
- high (44 files, ~20 variants): figure read this session on a fact sheet / museum page (navy.mil fact files, af.mil, NNAM, USAF museum, Boeing, FAS, Air Vanguard text, Patriots Point, Museum of Flight). F-14B is from anft.net (non-official).
- medium: Wikipedia specification section opened this session (cited source not opened), OR a standard reference value recalled from memory without opening a page. The note column says which ("Wikipedia specs section opened" vs "Recalled standard reference value; page not opened"). The recalled ones deserve a spot check before being treated as authoritative.
- low: estimate from a sibling variant (note names the sibling) or a recalled figure I am not sure of.

## Without a figure (blank, note explains)
fr_h700 (fictional armed bizjet), ms_p1154 (never built, no design figure found), sov_il102, usn_qh-50c / qh-50d (DASH drones), usn_v-19a (mod/fictional), wp_mig-28 (fictional), wp_p-42 (record Su-27, stripped weight only), wp_taifun / wp_taifun_ew (not identifiable).
Not researched (civil, transport or AEW with no sheet): civ_* airliners, ara_b-707, usaf_vc-137c, usn_e-2c/e-2d, raf_sc-7, plan_kj-600, wp_yak-44, fr_vsr700, fr_camcopters.

## Known weaknesses
- Many Mirage 2000 export variants, MiG-23 first generation, J-7/J-8/J-11B/J-15 variants, Saab Draken/Lansen/Tunnan/Viggen, Soviet bombers (Tu-22, M-4, Yak-28) and several helicopters are low: family or recalled figures, not variant-specific.
- Where sources disagree the note says so (F-4J, MiG-21bis, Su-24M vs MK, Merlin HM1 14,600 vs 15,600, F-35A, F-15A, P-3B).
- Fictional or proposed aircraft (rcaf_ef-188b, plan_j-35, wp_su-47k, wp_su-27km/kub) carry a sibling or design figure and the note says so.
- max_external_load_kg and empty_weight_kg are filled only where the same source gave them.
