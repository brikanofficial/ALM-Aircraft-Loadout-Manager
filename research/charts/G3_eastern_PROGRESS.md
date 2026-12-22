# G3_eastern PROGRESS (TASK_366 research)

Updated by the G3 research agent. Output: research/charts/G3_eastern.json (written by read-modify-write after each family).

- Sheets done: 100 / 100
- Cleared entries by status: {"sourced": 2071, "user_ai": 4}
- Done: fi_mig-21bis, fi_mig-21f, kaloija_yak-38m1, pla_f-5, pla_h-6a, pla_h-6d, pla_j-5, pla_j-7c, pla_q-5, pla_q-5a, plaaf_h-6j, plaaf_h-6k_early, plaaf_h-6k_late, plaaf_h-6n, plaaf_j-10a, plaaf_j-10c, plaaf_j-11, plaaf_j-11a, plaaf_j-11b, plaaf_j-11bg, plaaf_j-11bgh, plaaf_j-11bh, plaaf_j-16, plaaf_j-16d, plaaf_j-7e, plaaf_j-7ii, plaaf_j-7iiia, plaaf_j-8b, plaaf_j-8e, plaaf_j-8f, plaaf_jz-8f, plan_j-15dt, plan_j-15t, plan_j-35, plan_ka-28, plan_sh-5, plan_z-20f, plan_z-9d, plan_z-9f, plan_z-9f_(2020), sov_il102, sov_il28, sov_il28t, sov_m4, sov_mig19s, sov_tu22b, sov_tu22kd, sov_yak28p, wp_ka-25, wp_ka-27, wp_ka-29, wp_lim-6, wp_mi-14, wp_mig-17, wp_mig-17as, wp_mig-17f, wp_mig-21, wp_mig-21bis, wp_mig-21bis_lazur-m, wp_mig-21bis_lazur-m_82, wp_mig-21mf, wp_mig-21pfm, wp_mig-21sm, wp_mig-23a, wp_mig-23m, wp_mig-23mf, wp_mig-23ml, wp_mig-23mla, wp_mig-23mld, wp_mig-23ms, wp_mig-25bm, wp_mig-25p, wp_mig-25pd, wp_mig-25pu, wp_mig-25rb, wp_mig-27, wp_mig-28, wp_su-15, wp_su-24a, wp_su-24km, wp_su-24m, wp_su-27, wp_su-27k, wp_su-27km, wp_su-27ku, wp_su-27kub, wp_su-27sm, wp_su-30m, wp_su-30mkk, wp_su-30sm, wp_su-33, wp_su-35s, wp_su-47k, wp_taifun, wp_taifun_ew, wp_tu-16, wp_tu-16k, wp_tu-22m2, wp_yak-38, yns_su-33
- Still missing: 

## Method / notes
- Masses: nominal class masses (FAB-250 = 250 kg etc.) or the game store mass where the sheet has the store; full tanks use the game's fuel_kg (wp_fueltank800 = 656 kg, wp_fueltank3000_w = 2,470 kg, 450 L = 374 kg); empty tank masses unsourced (not added).
- Rack masses mostly unsourced (null).
- Key primary-style sources: airwar.ru weapon placement charts (Схема размещения / Варианты подвески вооружения), images opened and read: su24m-2.gif, mig27-2/-3.gif, mig21s-1.gif, mig21mf-2.gif.
- Su-24 centerline: the airwar chart has one column for the two tandem centerline points (6 x FAB-250M-54 together) - split 3+3 assumed and noted.
- MiG-23 fighters: no chart image found; airwar text (4 x FAB-500 / 16 x FAB-100 on four points) gives per-point counts by division (noted).
- Early MiG-21 (F-13, PFM): real aircraft had one pylon per wing; sheet outer stations recorded with no cleared stores.
- Later families: MiG-25 (testpilot.ru / airwar / ru.wikipedia), Yak-38 (airwar yak38-1.gif chart, opened), Su-27 / Su-30MK / Su-30SM (airwar charts su27-3.gif, su35-2.gif on the Su-30MK page, su30sm-1.gif - opened, read), Tu-22A bay drawing tu22-3.gif (opened), Tu-16 manual variants via ru.wikipedia, Il-28 ru.wikipedia / airwar, Chinese types via Sina / Tencent / zh.wikipedia / sinodefence / blogspot, helicopters via ru.wikipedia / aviadejavu / airwar / helicopter-database.de / sohu (Z-20F).
- Flanker sheets: stations classified by position (tip 7/8, outer 5/6, inner 3/4, inboard 11/12, intake 9/10, centerline 1 front / 2 rear); the chart chosen per type is named in each summary (Su-27 chart for Su-27/27K/33/J-11/J-11B; Su-30MK chart for Su-30M/MKK/27SM/27KU/27KUB/J-16/J-15T/D; Su-30SM chart for Su-30SM/Su-35S).
- Su-30MKK text (airwar): each pylon up to 1,500 kg - conflicts with the 4 x FAB-500M54 (2,000 kg) per station on the Su-27 / Su-30MK charts; both recorded.
- H-6 bays (H-6A/D/K/J): Tu-16 manual bay variants applied as the airframe baseline (operator_scope USSR); no H-6K bay chart found - see open questions.
- Fictional / project / unsourced sheets recorded with no cleared stores: wp_mig-28, wp_taifun, wp_taifun_ew, wp_su-27km, wp_su-47k, plan_j-35 (no bay source opened).
- Quotes trimmed to 14 words (CJK to 24 characters); one count-0 'limit' entry (Q-5 bay 1,000 kg) moved into the station limits text.
- Group check: no sheet in this list belongs to another group.

## Findings (see findings computed from sheets)
- 102 chart counts above today's options (largest: H-6K/J/N wing pylons 6 x 250 kg vs 1; Su-24 glove 6 x FAB-250M-54 vs 3, side fuselage 4 vs 2, centerline 3 vs 1; Flanker inner wing 4 x FAB-500M54 / 6 x FAB-250M54 vs 1; MiG-27 glove 2 x FAB-500 vs 1; Q-5 bay 4 x 250 kg vs 2; Tu-22 bay 6 x FAB-1500 vs 3; H-6 bays 6 x FAB-1500 vs 4).
- 194 stations where the heaviest sourced load exceeds the heaviest stock load (H-6D bay 9,324 kg vs 5,448; Flanker inner wing / centerline 2,000 kg vs 175-500 kg AAM-only stock; Su-24 glove PTB-3000 2,470 kg; MiG-25 ventral tank 4,370 kg).
- Charts below stock (stock stays offered): Tu-22A bay 18 x FAB-500 (stock 24), Il-28 bay 8 x FAB-250 (stock 12), Lim-6 outer max 250 kg (stock FAB-500), Yak-28P no drop tanks (stock 800 L).

## Open questions
- H-6K/J/N and H-6D internal bay: is the Tu-16 manual baseline acceptable for counts (6 x FAB-1500 / 24 x 250 kg), or should these stay stock-only?
- Su-24 centerline: 6 x FAB-250M-54 drawn for the two tandem points together - split 3+3 assumed.
- Flanker 4 x FAB-500M54 per pylon vs MKK text 1,500 kg per pylon.
- J-11B twin 500 kg remains user_ai (rack research); no new page found.
- J-35 needs a source pass for internal bay counts (rate limit hit at the end).

