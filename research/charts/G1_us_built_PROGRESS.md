# G1_us_built PROGRESS (TASK_366 research)

Order: strike/attack -> fighters -> MPA/helicopters. Output: research/charts/G1_us_built.json

## Done
- A-4 family (14 sheets): usn_a-4e (full, A-4F SAC chart), usn_a-4f (same_as), idf_a-4h, idn_a-4e, ran_a-4g, rnzaf_a-4k (copies), ran_a-4g_new, ran_a-4au_new, rnzaf_a-4gk, rnzaf_a-4_kahu (same_as); ara_a-4p, ara_a-4q, arg_a-4p_new, arg_a-4q_new (A-4C SAC chart, 3 stations).

## Group notes
- Sheets that are not US-built but sit in this list: fr_sa-319, fr_sa-321, fr_sa-321g (Aerospatiale), *_a400m_airdroop-para (Airbus), rnn_ah-12a (Agusta-Bell 204B), mm_sh-3/_91 (Agusta-built SH-3D, US design). Only in G1's list, so handled here last (low priority).
- usn_a-6e and usn_ea-6b share the A-4 station signature in the sheet, but are different airframes: researched separately.

- A-6E (SAC chart), EA-6B (SAC capacity), A-7E (SAC capacities + secondary counts), A-3B (SAC)
- F-4: usn_f-4j (SAC chart), usaf_f-4e (Heatblur secondary + F-4J SAC), usaf_f-4d/iriaf_f-4d/gre_f-4e/rok_f4e/spa_f-4c (same_as), iriaf_f-4e (copy), iaf_f-4e_kurnass (remapped), jasdf_f-4ej (tanks only)
- F-111C (+AUP same_as), B-52D (NMUSAF), B-52G (SAC 1990), usaf_c-130 (TC-68 reuse)
- AV-8A (+spa_av-8a), AV-8B: usmc_av-8b+, mm_av-8b_plus, spa_av-8b, spa_av-8b_plus (AV-8B SAC 1986 chart)

- F/A-18 legacy (usn_fa-18a, usn_fa-18d, usn_fa-18c(n), spa_f-18a, rcaf_cf-18, rcaf_ef-188b + same_as raaf_fa-18a/_2011, usn_fa-18a+, spa_f-18m)
- Super Hornet (usn_fa-18e, raaf_fa-18f + same_as usn_fa-18f/_blk3/_blk3c, usn_fa-18e_blk3), EA-18G (usn_ea-18g, raaf_ea-18g + same_as)
- F-35 (raaf_f-35a, usmc_f-35b, usn_f-35c, rok_f35a + same_as blk4 / jasdf / ran)
- F-14A (+F-14B same_as, iriaf_f-14a), F-15C (+F-15A), rok_f15k, F-16 (ch_f-16, ch_f-16_mlu, rok_kf16)

- F-5E (+rok_f5e, ch_f-5e, usaf_f-5a same_as), F-104G (am, spa), F-104S (+ASA), F-84F (gre)
- Scripts/scratch moved to ~/g1_w366 (shared VM $HOME).

- MPA: usn_p-3c (P-3C SAC chart) + same_as ch_p-3a/ch_p-3ach/raaf_ap-3c/rok_p-3c/spa_p-3a, ara_p-3b (copy); rcaf_cp-140_late/_early, rcaf_ep-140b (P-3 chart mapped); usn_s-3a/s-3b (S-3A SAC); usn_s-2e (+mm_s-2f same_as, S-2D/E SAC); usn_p-2h (SAC); usn_p-8a (+raaf_p8, rnzaf_p8); A400M x7 (no weapon stations, empty entries)
- Helicopters: usn_sh-60b, ran_s-70b-2 (SH-60B SAC); usn_mh-60r (+rok_mh60, jmsdf_sh-60k, ran_mh-60r same_as); usn_sh-60b_late, usn_mh-60r_p2 (rail-level); usn_mh-60s; usn_hh-60h; spa_sh-60b_block1 (+bv1); usmc_ah-1t, iriaf_ah-1j (AH-1T/J SAC + TOW); usmc_ah-1w (+late); adf_ah-64e; mm_sh-3 (+_91), ara_s-61d-4 (SH-3H SAC)

## Status (2026-12-06, end of pass)
- 132 of 137 sheets written (84 own entries, 48 same_as). All items carry status "sourced" (opened page); 0 user_ai, 0 ai_lead.
- NOT written: fr_sa-319, fr_sa-321, fr_sa-321g, rnn_ah-12a (French/Agusta helicopters, not US-built; search tool rate-limited before research), usn_v-19a (no real-world type found to research).
- Validation: every station id exists in its sheet; same_as targets exist and are not chained (~/g1_w366/val.py).

## Source quality (all "sourced", but secondary where noted in each item's note)
- Primary charts read from images: A-4F/A-4C, A-6E TRAM, F-4J, F-14A, AV-8A, AV-8B, A-3B, B-52G, P-3C, S-3A, S-2D/E, P-2H, SH-60B, SH-3H, AH-1J/T SACs; F/A-18E/F NFM-200 store table; Lockheed F-35 station ratings (NDIA).
- Secondary: usaf_f-4e family (Heatblur F-4E manual table), A-7E counts (RAZBAM manual, ordnanceman forum posts; capacities are SAC), legacy F/A-18 counts (DCS-derived Open Flight School table + FAS Mk 82 x10), F-111C rack counts (forum quoting F-111F -1), F-104 station figures (key.aero forum list), F-16 per-aircraft maxima (airwingmedia), F-5E centerline MER (rack_research reuse).
- Heaviest loads for tanks computed from sourced gallons x JP density (shell mass not sourced) where noted.

## Open questions for the lead
1. Secondary sources are recorded as "sourced" with a note; downgrade them if the generator should not let them drive counts.
2. Chart stations that are tank-only or empty on the sheet (A-6E centerline, F-4E outboard, F-14 tunnel, F-15/F-16 wings, Super Hornet Mk 82/83 CVER) need geometry checks before the generator offers bombs there.
3. Dual AIM-120 / Hellfire rail counts recorded per sheet station; rule 5 applies.
4. EP-140B, EF-188B are fictional/what-if fits: airframe chart only.
