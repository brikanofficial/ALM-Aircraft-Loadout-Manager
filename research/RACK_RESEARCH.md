# RACK_RESEARCH (TASK_360, updated TASK_361 to TASK_365) - bomb racks per operator, single-store carriage, pylon limits, F-4 adapters

Research only (2026-12-05). Machine-readable result: `research/rack_research.json` (schema TASK_360 D, sheet station ids). Inventory: 104 installed sheets have bomb-rack pylons (count entries with a TER / MER / other bomb rack); 8 of them are not bomb racks (MW-1 dispenser, helicopter missile launchers) and are excluded. Every URL below was opened. "assumed" = no source gives it.

**Using the caps:** they should limit generated rack loads only, never remove stock options (stock singles above a cap: Taurus 1,230 kg on Spanish EF-18 inner pylons vs the 2,600 lb Hornet figure, GBU-24 950 kg on CP-140 BRU-15 2,000 lb). Game masses exceed nominal classes (Mk 82 241 kg, Mk 83 459 kg): 2 x Mk 83 = 918 kg fails the 907 kg AV-8B pylon unless a tolerance or nominal weights are used. Stock arrangements over a cap: Pucara wing TER 3 x Mk 82 (cap allows 2), AV-8B ITER 2-3 x Mk 83, CF-18 outer MER 6 x Mk 82 (cap allows 4).

**max_kg** is the stores limit per pylon (store mass x count). **single**: direct = on the pylon's own parent rack (Su-27 / J-11 family: on the BD3-USK single holder, field `single_holder`); rack = one store on the multiple rack. **draw as** (TASK_361): the rack part of the game model that draws the researched rack on that pylon. **status** (TASK_362 field): sourced / assumed (no source gives a value of the entry; '(AI lead)': a Google AI answer, kept in `ai_lead`, says something no opened page backs) / user_ai (backed only by a Google AI answer the user supplied; applied, kept apart); '(inventory)': TASK_363 basis = the nation had the rack and it physically fits. **lang**: language of the non-English sources relied on (translations in the JSON `translation` fields and in the TASK_361 / TASK_362 sections). Racks: `US_TER` TER (cap 3, 454 kg/store); `US_MER` MER (cap 6, 454 kg/store); `US_MER5E` MER-5E (cap 5, 340 kg/store); `US_BRU33` BRU-33/A VER / BRU-33A/A CVER twin ejector rack on the F/A-18 BRU-32 parent rack, 2 x 1,000 lb, 2,000 lb total (cap 2, 454 kg/store); `US_BRU55` BRU-55/A smart twin rack (cap 2, 454 kg/store); `US_BRU3A` BRU-3A/A (cap 6, 340 kg/store); `US_B52_MER` B-52 AGM-28 pylon I-beam adapter with front and rear MER (cap 6, 340 kg/store); `US_HSAB` B-52 Heavy Stores Adapter Beam (cap 9, 907 kg/store); `FR_AT730` Rafaut AT-730 'tribombes' ejector (cap 3, 500 kg/store); `FR_CLB4` CLB4 4-bomb centerline carrier (cap 4, 250 kg/store); `FR_AUF2` Rafaut AUF-1 / AUF-2 twin bomb carrier (cap 2, 250 kg/store); `FR_CL4_250` Mirage 5 'launcher for four 250 kg bombs' (cap 4, 250 kg/store); `FR_PM3` PM-3 centerline bomb beam (cap 2, 454 kg/store); `IL_NAFGAN` 'Nafgan' Israeli centerline twin bomb rack (cap 2, 250 kg/store); `SU_MBD3_U6_68` MBD3-U6-68 multiple bomb beam (cap 6, 250 kg/store); `SU_MBD3_U2T` MBD3-U2T (cap 2, 500 kg/store); `CN_MER6` Chinese multiple bomb rack for 250 kg-class bombs, drawn as a MER (cap 6, 250 kg/store); `CN_TWIN250` Chinese twin 250 kg bomb rack (cap 2, 250 kg/store); `CN_TWIN500` Chinese domestic tandem twin bomb rack (cap 2, 500 kg/store); `SE_M71_QUAD` Swedish quadruple bomb mount for 120 kg m/71 bombs (cap 4, 120 kg/store); `SE_BALK_A_ROW` Lansen 'Balk A' light pylons, up to 120 kg each, on the 12 wing hardpoints; the mod groups several as one 4-store container (cap 4, 120 kg/store); `JP_FER` FER four-store ejector rack (cap 4, 250 kg/store, mk-82 only); `JP_DER` DER dual ejector rack (cap 2, 250 kg/store, mk-82 only); `IL_BZ_RPK` BZ / RPK (cap 2, 250 kg/store); `FR_RPK4` RPK 'reservoir pendulaire kangourou' (cap 4, 250 kg/store); `SU_BD3_USK` BD3-USK single beam holder (cap 1, 500 kg/store); `SU_MBD2_67U` MBD2-67U light multi-lock beam holder (cap 4, 120 kg/store); `AU_RPK10` RPK-10 bomb carrier / fuel tank (cap 4, 250 kg/store); `CA_F104_TWIN` CF-104 twin bomb ejector rack carrier (cap 2, 454 kg/store).

## TASK_365 update (2026-12-06) - Mirage III / 5 / 50 / Dagger station caps

**User reading (2026-12-06).** The AI's per-station figures are probably the total external limit spread over a "full" load on every station, kept under MTOW. They are not structural station ratings. The totals (Mirage III 4,000 kg; Mirage 5 / 50 and Dagger 4,200 kg) are recorded in `total_external_kg` only, not enforced; MTOW still applies.

**New cap per station** = the highest of three values, with the 5 % tolerance. The components are kept in `max_kg_basis`, and `max_kg_status` says which one decided (user_ai / stock / documented).
- the upper bound of the user's range (user_ai);
- the heaviest stock load on the station or its mirror;
- the heaviest documented store.

| station | Mirage III (fr / spa) | Mirage 5 / 50 (ch x3) | Dagger (ara) |
|---|---|---|---|
| outboard (missiles only, no rack) | 250 (upper bound) | 250 (upper bound) | 250 (upper bound) |
| inboard | 1,500 (upper bound; a full 1,700 L tank is about 1,450) | 1,500 | 1,500 |
| fuselage shoulders (single store, no rack) | - | 500 (upper bound; stock Mk 83 459 / T21 345) | 500 (upper bound; stock 1,000 lb bomb 460) |
| centerline | 1,300 (upper bound) | 1,150 (documented: full 1,300 L tank) | 1,546 (stock MER x6) |

**Search for real ratings (fr / es / he).** None found; the formula stands.
- French: fr.wikipedia Mirage 5 and CAEA give 4,000 kg external. traditions-air.fr (3e Escadre fiche) gives the Mirage IIIE "Masse d'emport maximale 1,2 t" (weapons), MTOW 13.7 t and 6,600 L maximum fuel. escadrilles.org lists 500 / 1,300 / 1,700 L tanks on the inner wing points, AS-30 / AS-37 / bomb beam / AN52 on the ventral point and AAMs outboard, without ratings. 1000aircraftphotos / aviastar (en) give the Mirage IIIE 4,400 kg on five hardpoints.
- Spanish: es.wikipedia Nesher gives 3,150 kg in total on 7 points; amilarg gives the Dagger up to 4,200 kg.
- Hebrew: Google AI (he, lead only) says the open literature gives no official per-station limit.
- MiGFlug (en) calls 4,200 kg "a paper maximum", says the outboard pair carried light stores and missiles only, and that no Nesher / Dagger / Finger weapons manual has been published.

## TASK_364 update (2026-12-06) - user answers to TASK_363

**1. Canada TER / MER (user decision 2026-12-06: restore).**
- The user's Google AI answer is saved at research/user_ai_cf18_racks_20261206.txt. It says the CF-18 carried the BRU-32 parent rack, the BRU-33A/A CVER and the BRU-41 / 42 IMER / ITER; the F/A-18A/B was cleared for the BRU-42 with 3 Mk 82 or Mk 20 Rockeye; combat loads were mostly on the CVER, and the IMER mostly carried BDU-33 practice bombs. It cites CFTO C-12-188-000/MB-001, which is not public.
- Canada inventory: US_TER (BRU-42 ITER) and US_MER (BRU-41 IMER), status user_ai.
- Opened public sources confirm the hardware, but not Canada's own use:
  - NATOPS A1-F18AC-NFM-000 (15 Sep 2008, public copy, https://info.publicintelligence.net/F18-ABCD-000.pdf), 4.1.5 lateral asymmetry: "Dissimilar loading except VERS, MERS, TERS, pylons, FLIR, LDT ...". It also places BRU-32A parent racks on stations 2, 3, 5, 7 and 8, and puts the inboard station 7.3 ft and the outboard 11.2 ft from the centerline.
  - NAVEDTRA 14313 ch. 10 (https://www.globalsecurity.org/military/library/policy/navy/nrtc/14313_ch10.pdf): the BRU-32/A on the F/A-18 carries single stores, the BRU-33/A VER and LAU launchers "by using a 14-inch suspension hook". The IMER / ITER adapter assembly gives "14-inch or 30-inch spacing of the suspension lugs, which allows installation on the various types of aircraft".
  - NATO STO-EN-SCI-277 (*Store Separation and Trajectory Prediction*, 2016, open access, https://www.sto.nato.int/document/store-separation-and-trajectory-prediction): general store-separation lectures. The excerpts read do not address Hornet TER / MER clearance, so nothing was taken from it.
  - CFTO C-12-188-000/MB-001: not public.
- **rcaf_cf-18:** the outboard pylons W1S1 / W1S2 (where the stock MER hangs) and the inboard pylons W1S5 / W1S6 get US_TER / US_MER (2,600 lb), status user_ai. W1S3 / W1S4 sit at the same position as W1S1 / W1S2: they are the second game station of the outboard pylons (the stock MER's rear trio), so they get no racks. The centerline (no rating) keeps the BRU-33.
- **rcaf_cp-140_late / rcaf_ep-140b:** every researched wing pylon (stock TER, 907 kg sourced) gets US_TER, status user_ai.

**2. Hornet TER / MER with live bombs:** the user keeps them (no change).

**3. French / Israeli carriers drawn by TER parts:** accepted by the user wherever no part exists for that nation's rack. No French, Israeli or Chinese carrier mesh exists in the base game or the Euromod Main Pack (see REPORT_364).

**4. Mirage III / 5 / 50 / Dagger pylon ratings (user_ai).**
- These come from the user's pasted Google AI answer. Official per-station limits were never published, especially for the Nesher / Dagger. The cap is the lower bound of each range, with the 5 % tolerance.
- Mirage III (fr_mirage_iii, spa_mirage_iii): outboard 100 kg (100-250, IR AAMs only); inboard 1,300 kg (1,300-1,500); centerline 1,100 kg (1,100-1,300). Total external 4,000 kg (recorded only).
- Mirage 5 / 50 (ch_mirage_v_pantera, ch_mirage_vc, ch_mirage_vfc) take the Nesher / Dagger figures, because the Nesher / Dagger is the IAI-built Mirage 5 and the Mirage III figures have no fuselage shoulder stations. The same applies to ara_dagger.
- Dagger / Nesher figures: outboard 100 kg (AAMs only); inboard 1,300 kg; fuselage shoulders 250 kg (250-500, dry, single 250 kg / Mk 82 or 400 kg bombs; no multiple rack); centerline 1,100 kg. Total external 4,200 kg (recorded only).
- These replace the TASK_363 stock-maximum cap (773 kg). There are no Finger, Nesher, Argentine Mirage III or Kfir sheets; Kfir would be excluded anyway.

**5. The 165 single-store sheets:** not touched. The user wants each nation's own racks, not US stand-ins.

## TASK_363 update (2026-12-06) - "what the nation could muster", F-1 external load, H-6N

**Rule (user decision 2026-12-05 23:40).** Stock loadouts are a baseline, not the limit. A pylon may carry any rack or adapter the operating nation had (domestic or imported, for any aircraft) that physically fits that pylon: the pylon / station rating (5 % tolerance), the suspension standard (or an adapter the nation had), the model geometry / clash / gear checks, and the rack's own store limits. Documented use on that pylon is not required. Kept as decided: Argentine A-4 wing TER, Kurnass outboard MER, Chile / ROK F-5E MER.

**Inventory** (JSON `inventory`, 18 nations): every rack on a sourced pylon entry of a nation's aircraft is in that nation's inventory, plus opened sources:
- Australia: BRU-33 CVER - Drobik & Tutty, *A recent history of the evolution of Australia's aerodynamics store separation capability*, ICAS 2012 (DSTO / RAAF; https://icas.org/icas_archive/ICAS2012/PAPERS/418.PDF): wind-tunnel data for "GBU-32, GBU-38, MK-82 and MK-83 stores on 'Canted Vertical Ejection Rack' configurations" of the RAAF / RCAF F/A-18A/B. BRU-55 - RAAF Air Force Capability Guidebook (https://raafsca.org/wp-content/uploads/2012/10/airforce_capabilityguidebook.pdf): "Fitment of the BRU-55 weapon rack will double the maximum carriage capability of the Hornet to eight 500 pound or 1000 pound JDAM". RPK-10 (Mirage IIIO, 4 x Mk 82) - *The RAAF Mirage Story* (https://fsb.raafansw.org.au/docPDF/the_raaf_mirage_story_opt_1.pdf). TER / MER - RAN A-4G (sourced entries).
- Canada: BRU-33 (CF-18, sourced); CF-104 "twin bomb ejector rack carriers" from 1972 (Canadian Starfighter Association, http://canadianstarfighterassociation.org/story.htm). **No TER / MER source found** (CF-5, CF-104, CF-18, CP-140; en / fr; RCAF centennial history https://publications.gc.ca/collections/collection_2024/mdn-dnd/D2-657-2024-eng.pdf, canada.ca, museum pages). Google AI lead only (cites Reddit): CF-5 TERs, CF-18 MER / TER for practice bombs.
- Argentina: TER (FAA A-4C centerline, official FAA history, es), MER (C-130 TC-68, es). Spain: TER (AV-8B+ BRU-42 / BRU-70, defensa.com, es), MER (F-4C, Gaceta Aeronáutica, es), BRU-33 (EF-18 C-VER, es). France: RPK (Mirage 5F, escadrilles.org, fr), AUF-2, CLB4 (Mirage F1). China: CN_MER6 (J-8II en, H-6K zh), CN_TWIN250, MBD3-U6-68 / MBD3-U2T (PLAAF J-11 / J-11A, ru); CN_TWIN500 user_ai only. Chile / ROK: MER-5E and the RPK unproven (assumed).

**Rule changes (options; stock options, presets, stations_hash unchanged; 15 sheets, +75 offered, -0):**
- ara_dagger W1S3 / W1S4 (inner wing): US TER (Argentina had TERs; stock TER x3 on this pylon = the physical baseline, cap 773 kg = heaviest stock load). +Mk 82 x2.
- fr_mirage_iii W1S2 / W1S4: French RPK (Mirage 5F inboard wing; the Mirage 5 is derived from the Mirage III, en.wikipedia), drawn by the model's TER as on the Chilean Mirage 5. +Mk 82 x2.
- spa_mirage_iii W1S2 / W1S4: US TER (Spain). +Mk 82 x2, BR-125 / BR-250 / BME-330 x2-3. W1S3: + US TER: +BR-250 x3; Mk 82 x2 moves from the twin group to the stock TER.
- fr_f1a / c / e W1S3 / W1S5 (inner wing, 1,300 kg, Spanish F1 data, Gaceta Aeronáutica es): AUF-2 / CLB4 (France), base-game TER stand-in. +SAMP T25 x2-3 on fr_f1a; on fr_f1c / fr_f1e the base TER floats (not offered). Outer pylons (550 kg) stay single.
- usn_a-7e W1S3 / W1S6 (inboard, 2,500 lb, globalsecurity): US TER / MER. +Mk 82 / Rockeye x2-5 (x5 only for the lighter Snakeye / Rockeye under the 5 % tolerance).
- F/A-18 wing stations (2,600 lb): US TER / MER for the USA, Australia and Spain (inventory). BRU-32 parent rack 14 in hooks; IMER / ITER hardware adapter kits (NAVAIR TRAMAN ch. 10, https://www.globalsecurity.org/military/library/policy/navy/nrtc/14313_ch10.pdf); Hornet-family NATOPS A1-F18EA-NFM-200 lists BRU-41 IMER / BRU-42 ITER on the wing pylons (practice stores; https://info.publicintelligence.net/F18-EF-200.pdf). Live Mk 82 on an IMER is not documented on the Hornet; separation clearance is outside the rule's physical checks. The stock BRU-33 keeps x2 (code: stock 'other' rack first at its stock count). +Mk 82 x3 TER / x4-5 MER on usn_fa-18a, raaf_fa-18a, raaf_fa-18a_2011; +Rockeye x3-5 on usn_fa-18a, spa_f-18a / m. On usn_fa-18a+, c(n), d the base TER / MER float (nothing offered). Centerlines: no rating, BRU-33 only.
- Unchanged after re-evaluation: rcaf_cf-18 MER, rcaf_cp-140_late / ep-140b TER (no Canadian TER / MER evidence); jasdf_f-1 (base TER / MER float on the model); ara_a-4p / q wing (1,000 lb bombs, wing rating unsourced); A-4 outboard (1,000 lb rating: 2 bombs + rack exceed it); USAF F-5E wings (T.O.: single stores only); Su-24 / J-10 / J-8 / J-11B single-store points (the nation's racks are 'other' parts the models do not draw there, or no rating); Kurnass SWA (no Israeli SWA source; IAF practice: 2 on the TER with AIM-9).

**Status (pylon entries):** entries 308 -> 316 (fr_f1 inner wings, A-7E inboard); sourced 244 -> 298, assumed 50 -> 16, user_ai 14 -> 2. By inventory + physical fit: Spanish F-4C and USAF F-4D inboard TER, Kurnass outboard MER, Argentine A-4 wing / center racks, J-11B family inner twin (MBD3-U2T, PLAAF J-11), J-16 MER, J-15T MER, SH-5 MER, RAAF BRU-33 (ICAS 2012); H-6N by its own sources (below). Still assumed: Chile Mirage RPK / launcher (9), Chile / ROK F-5E MER-5E (2), Spanish F1 twin 500 kg (2), Spanish Mirage center PM-3 (1), Taifun (2, fictional); user_ai: J-16 inner domestic twin (2).

**H-6N (C).** Same wing hardpoints and racks as the H-6K; differences: nose refueling probe and a recessed belly with the bomb bay removed (air-launched ballistic missile / WZ-8).
- Sina Military 2019-08-31 (zh, https://mil.sina.cn/sd/2019-08-31/detail-iicezzrq2410844.d.html): "目前服役的轰6N相当于轰6K最新批次的空中加油改进型" = the H-6N in service is an aerial-refueling version of the latest H-6K batch; "机翼下面挂载的还是KD-63B和KD-20A，其武器配置和作战对象与轰6K没有什么区别" = the wings still carry KD-63B and KD-20A; weapons fit no different from the H-6K.
- 思考香港 thinkhk 2019-10-15 (zh-Hant, https://www.thinkhk.com/article/2019-10/15/37096.html): "與轟-6K一樣，轟-6N的機翼可以掛載6枚鷹擊-12反艦導彈，或者長劍-20巡航導彈" = like the H-6K, the H-6N's wings carry six YJ-12 or CJ-20; "轟-6N機腹呈向內半凹形狀，取消了內置彈艙" = the belly is recessed, the internal bay removed.
- zh.wikipedia 轰-6: H-6N = air-refuelable variant (2019 parade). => H-6K wing rule (six CN_MER6 wing racks, Sina 2016) applied as sourced; the H-6N sheet has no bay station.

**F-1 external load (B, report only).** 2,720 kg / 6,000 lb is the published maximum, not a documented hard limit.
- ja.wikipedia F-1 (航空機) (ja; spec box after Taylor 1982 = *Jane's All the World's Aircraft 1982-83* pp. 152-153, and 赤塚 2006, *世界の傑作機 No.117*): "ハードポイント: 7ヶ所（翼端含む）最大搭載量2,720 kg" = 7 hardpoints incl. tips, maximum load 2,720 kg; "Mk.82 500ポンド爆弾であれば計12発を搭載可能であった。ただし実際には、増槽を搭載するため、全てのハードポイントに兵装を搭載することはなかった" = up to 12 Mk 82 could be carried, but in practice drop tanks were carried so not every hardpoint was armed. MTOW 13,674 kg, empty 6,358 kg, internal fuel 3,891 L.
- ss957123.stars.ne.jp F-1 page (ja): MTOW 13,700 kg; 12 Mk 82 / 5 JM117 / 5 CBU-87 / 2 ASM-1 / 4 AIM-9; no external-load figure.
- en.wikipedia Mitsubishi F-1: "a capacity of 6,000 lb (2,700 kg) of ordnance".
- 2,720 kg is exactly 12 x 500 lb, the largest bomb load, and comes from Jane's. No Japanese source opened calls it a structural or flight-manual (T.O.) limit; the T.O. (non-public) limits by configuration (Google AI lead, ja: MTOW, G limits, per-station clearances). With full internal fuel the MTOW leaves about 3,900 kg. All documented loads (12 x Mk 82; 2 ASM-1 + tank + 2 AIM-9; 2 JM117 + 2 tanks; 3 tanks) stay at or under 2,720 kg. No cap implemented (the sheet has none; only MTOW applies).

## TASK_362 update (2026-12-06) - Google AI pass on the assumed entries, J-11 single FAB-500

Method: every entry still `assumed` after TASK_361 (89 on 30 aircraft) was searched with Google AI (AI Mode / AI Overview) in the built-in browser, in the operator's language (Chinese, Russian, Italian, Spanish, Korean, Hebrew) and in English. A Google AI answer is a lead only: the pages it cites (or plain Google results) were opened, and only opened pages are cited. Where only the AI answered, the answer is kept in the pylon's `ai_lead` and the status stays `assumed`. New per-pylon field `status`: `sourced` / `assumed` / `user_ai` (`user_ai` = backed only by a Google AI answer the user pasted himself; the rules it supports are applied but kept apart from `sourced`).

Result: assumed 89 -> 50; confirmed (assumed -> sourced) 25; user_ai 14; rule changes 2 entries (J-16 inner-wing twin listed; it changes no option); sheets changed 0 (manifest unchanged).

**J-11 single FAB-500 (TASK_362 item 3).**
- Hardpoints: the sheet's W1S1 / W1S2 are the Su-27SK center tandem points 1 / 2, W1S3 / W1S4 the intake points 9 / 10, W1S5 / W1S6 the inner-wing points 3 / 4 (W1S7 / W1S8 outer wing 5 / 6, W1S9 / W1S10 wingtips). MILAVIA's armament table (en, after A. Fomin, *Su-27 Flanker Story*; https://www.milavia.net/aircraft/su-27/su-27_weapons.htm) lists FAB-500M62 / RBK-500 / ZB-500 on the center, intake and inner-wing points and none on the outer-wing points.
- Direct carriage: none. The user (2026-12-05) states that Su-27 / J-11 pylons and fuselage hardpoints have no hooks or ejectors of their own. Every single bomb (100-500 kg, FAB-500 included) hangs on a BD3-USK single beam holder bolted under the pylon. For R-27 / R-73 the holder is swapped for a launch rail. The FAB-500M-62's two lugs, 250 mm apart, lock into the holder's jaws.
  - airwar.ru Su-27 (ru, https://www.airwar.ru/enc/fighter/su27.html): "Авиабомбы подвешиваются на самолете на универсальных балочных держателях серии БДЗ-У (по одной бомбе калибра до 500 кг на каждом держателе) ... или многозамковых балочных держателях серии МБДЗ-У (по две бомбы калибра 500 кг и до 4 бомб калибра 250 и 100 кг)" = bombs hang on BD3-U series universal beam holders, one bomb of up to 500 kg each, or on MBD3-U series multi-lock holders, two 500 kg bombs or up to four 250 / 100 kg. The same page: "На самолетах Су-27СК и Су-27УБК ... 16 бомб ФАБ-500М54, или 10 бомб ФАБ-500М62 ... (на однозамковых и многозамковых балочных держателях)" = Su-27SK / UBK: 16 FAB-500M54 or 10 FAB-500M62, on single- and multi-lock holders.
  - navy-korabel LiveJournal, Su-33 (ru, https://navy-korabel.livejournal.com/116642.html): "Для подвески авиабомб используются штатные балочные держатели: однозамковые БД3-УСК-Б и многозамковые («шестиместные») МБД3-У6-68, которые в свою очередь крепятся к подкрыльевым пилонам" = bombs hang on the standard single-lock BD3-USK-B and the six-place MBD3-U6-68, which attach to the underwing pylons.
- Model: stock draws its singles at W1S3 / W1S4 with the model's own single holder (part `bomb_down`) and at W1S1 / W1S2 on the R-27 rail meshes. At W1S5 / W1S6 the model has only the twin holder (`bomb_up`, FAB-500CH / S-8) and the R-27 rail (`r27_rail_mid`). Its single holder exists only at the intake stations, and the plugin can only show or hide parts. **So x1 stays on the twin** as the closest thing the model can draw. The user accepted this (decision 2026-12-05) and the research records it. The pylon field `single_holder: SU_BD3_USK` documents the holder on all J-11 / J-11A / J-11B family / J-16 / J-15T pylons (no rule).
- Twin: the **MBD3-U2T(-1)** is the 500 kg twin, confirmed. airwar.ru names the MBD3-U series for two 500 kg bombs.
  - military.wikireading.ru (ru, book *Истребитель-бомбардировщик МиГ-27*, chapter "МиГ-23Б"; https://military.wikireading.ru/h1sLZVkwo7): "держатели МБД3-У2Т-1 для бомб калибра 250–500 кг и МБД2-67У — для бомб калибра 100 кг" = MBD3-U2T-1 for 250-500 kg bombs, MBD2-67U for 100 kg bombs. With the MBD2-67U a holder "мог нести до четырёх «соток»" = could carry up to four 100 kg bombs.
  - pg-fregat.ru (ru, parts dealer; https://pg-fregat.ru/pribor/mnogozamkovyy-balkovyy-derzhatel-mbdz-u2t-1-mbd3-u2t-1m): MBD3-U2T-1 on the MiG-23, MiG-29, Su-25 and Su-34, stores of 50-500 kg, two DZU-1A locks.
  - The user withdrew his flight-sim note: the MBD2-67U is not a 500 kg twin. No rack, group or sheet maps to the MBD2-67U. It is added as `SU_MBD2_67U` (4 x 100 kg class, `max_store_kg` 120, used by no pylon), so nothing generated changes.
- Twin geometry: the user's AI answer describes the MBD3-U2T as a tandem beam. The base-game J-11 model draws the FAB-500CH twin **side by side**: positions -0.0042 / +0.0042 model units laterally, same height and fore-aft (about 0.57 m apart at the model's scale). Stock geometry is unchanged.
- Rack masses (MBD3-U2T 140 kg / 4,470 mm, MBD3-U6-68 170-185 kg / 3,600 mm) come from the AI only. A Google snippet of Sazonov & Lukin, *Установки ракетно-бомбардировочного вооружения, ч. 1* (Samara, 2003, Scribd), gives "Масса держателя ... 55 кг" for the MBD3-U2T-1, but that page is not in the Scribd preview. So the masses are `ai_lead`, not used in weight math.

**Confirmed (assumed -> sourced, 25).**
- H-6K early / late, H-6J (18, zh). Sina Military 2016-12-29 (http://mil.news.sina.com.cn/jssd/2016-12-29/doc-ifxzczfc6623550.shtml):
  - "它携带了六个翼下复合挂架，一共外挂36枚炸弹" = an H-6K with six underwing composite racks, 36 bombs.
  - "这次展示配备六个六联炸弹挂架" = six six-bomb racks.
  - "这些炸弹很可能是250公斤低阻航空炸弹" = probably 250 kg low-drag bombs.
  - The H-6J is a "Modified H-6K for use by the PLANAF" (Wikipedia, en).
  - The H-6N, a reshaped nuclear variant, stays assumed.
- Italian AV-8B+ (4, it). Marina Militare (https://www.marina.difesa.it/noi-siamo-la-marina/pilastro-operativo/mezzi/forze-aeree/Pagine/av8b.aspx): "9 punti di attacco subalari per un massimo di 5000 Kg di carico bellico 16 bombe Mk.82 o 12 bombe Mk.20" = 9 points, 5,000 kg, 16 Mk 82 or 12 Mk 20. Sixteen bombs on the seven bomb points need up to three per inner / intermediate pylon (triple racks). The rack is not named (BRU-42 from the program).
- Spanish Mirage IIIEE inner wing (2, es). Asociación AIRE (https://www.aire.org/mirage-3-3a/): "bombas ... BR-250 y BRP-250 ... cohetes de origen canadiense y depósitos externos porta bombas para mejor aprovechamiento de los cinco soportes" = BR-250 / BRP-250 bombs, Canadian rockets and bomb-carrying tanks. These tanks are the mod's own RPK10 groups on this sheet. No TER (rule unchanged).
- USAF F-5E centerline (1). The MER-5E was already sourced by the T.O.; the "assumed" text concerned ROKAF / Chile only (reworded).

**user_ai (14).** The user's pasted Google AI answer (2026-12-05) covers two groups. No Chinese or Russian page was found for either (zh / en searches; Sina 2019, https://mil.sina.cn/sd/2019-06-22/detail-ihytcerk8575790.d.html, gives six-250 kg racks only for the JH-7A and says the J-16 mostly flies air-combat loads).
- J-11B / BG / BH / BGH inner wing `CN_TWIN500` (8): domestic tandem twin, MBD3-U2T equivalent, 2 x 500-3 / 500-4 or 2 x 250 kg.
- J-16 `CN_MER6` on W1S5 / 6 / 7 / 8 / 11 / 12 (6): domestic 6-bomb MER for 250-3 and 250 kg cluster bombs. W1S7 / W1S8 also list the domestic twin `CN_TWIN500` (drawn as MER). It changes no option, for two reasons:
  - the LS-6-500 stocked there is a missile-type store in the game, and the rack rules cover bombs only;
  - the GB-500 is stocked on the center stations only.
- Not possible from that answer: the J-16 4-station smart rack (no GB100 / LS-6-100 / CM-506KG in stock) and twin PL-15 / PL-12 rails (stock PL-12 / PL-15 are single; no model part; the rack rules cover bombs only). There is no JH-7A sheet.

**Still assumed (50)**, with the Google AI answer kept as `ai_lead` where one was given (42):
- J-15T 4 (zh, en: "capable", not shown).
- RAAF Hornet BRU-33 10 (en: generic US Hornet).
- Chilean Mirage 5 / 50 RPK stand-in 9 (es: generic; user decision 2026-12-05 keeps it).
- Chilean / ROKAF F-5E MER-5E 2 (es / ko: the AI says the MER was rarely used, against the T.O.).
- Argentine A-4 wing TERs 4 (es: the AI says the FAA flew one bomb per pylon, against a wing TER).
- A-4Q centerline TER 2 (user decision 2026-12-05 keeps it listed).
- Spanish Mirage IIIEE centerline tandem 1, Spanish F-4C inboard TER 2, Spanish F1 twin 500 kg 2 (es: generic).
- Kurnass outboard MER 2 (he: the AI says it was very rare).
- USAF F-4D SWA 2 (en: generic; user decision stands).
- SH-5 inner wing 2 (zh: zh.wikipedia, https://zh.wikipedia.org/wiki/%E6%B0%B4%E8%BD%9F-5, says "翼下有掛架，可掛上6,000公斤各類魚雷和炸彈" = wing pylons carry torpedoes and bombs; no multiple rack).

Without an AI lead (8): H-6N 6 (analogy with the H-6K), Taifun 2 (fictional aircraft, not searched). A Zona Militar forum thread (Chile) sat behind a Cloudflare check and was not opened.

**JASDF F-1 (addendum, ai_lead only).** A user-pasted Google AI answer gives centerline / inboard TERs and outboard twins. It conflicts with ja.wikipedia (FER x4 under the fuselage, DER x2 on every wing hardpoint, 12 Mk 82). The Japanese page wins, so there is no rule change. Its non-conflicting points agree with stock: 830 L tanks only on the centerline and inboard pylons, ASM-1 inboard only, no MER. The sheet has no external-store cap: only the takeoff weight of 13,700 kg, which leaves 4,342 kg for stores over empty mass plus full fuel. So it does not enforce the AI's 6,000 lb (2,721 kg). The largest generated bomb load, 12 x Mk 82, is 6,000 lb nominal. The AI's "estimated" pylon limits are not used.

## TASK_361 update (2026-12-06) - re-research in the operators' languages

Native-language sources replaced or backed the "assumed" entries; every URL below was opened. `assumed` pylon entries: 141 on 48 aircraft (TASK_360 file) -> 89 on 30 aircraft. New JSON fields: per entry `language` + `translation` (the passage relied on, with an English translation); per pylon `draw_as` {rack: TER | MER | other} = the rack part the game model draws for the researched rack there; per rack `kind`, `game_part`, and `families` (stores the rack takes). Rules the research needed (documented in FORMAT.md 3e): a rack drawn as a TER / MER part holds at most 3 / 6; racks of one kind count per store mass (a 500 kg bomb only on the 2-store MBD3-U2T, not the 6-store MBD3-U6-68) and per `families`.

**Japan - Mitsubishi F-1 (ja), resolved.** ja.wikipedia F-1 (citing Sekai no Kessakuki No. 117), note 7: 「500ポンド爆弾の場合、胴体下のハードポイントには4発用のFER、主翼下のハードポイントには2発用のDERといったアダプターを介して搭載することができた」 = "500 lb bombs were carried through adapters: a four-store FER on the fuselage hardpoint, a two-store DER on the underwing hardpoints"; weblio (same text): 「Mk.82 500ポンド爆弾を胴体下に4発、両翼下に各4発ずつ、合計12発」 = "12 Mk 82: 4 under the fuselage, 4 under each wing"; 「JM117 750ポンド爆弾 または CBU-87/B ... であれば5発」 = "JM117 or CBU-87/B: 5" (one per hardpoint). New racks `JP_FER` (4) and `JP_DER` (2), 500 lb bombs only; they are the model's own `Mk82_Center` / `Mk82_Wing` groups (kind other). Result: center Mk 82 x2 / x3 on the FER; wing pairs stay; JM117 / CBU single. The TASK_359 floating TER / MER attempts are gone. Sources: https://ja.wikipedia.org/wiki/F-1_(%E8%88%AA%E7%A9%BA%E6%A9%9F) , https://www.weblio.jp/content/F-1%E6%94%AF%E6%8F%B4%E6%88%A6%E9%97%98%E6%A9%9F

**Argentina (es).** A-4B/C: official FAA history "La Fuerza Aérea en Malvinas" (2023): "en configuración de combate, con un soporte portabombas triple o TER, y bombas en la estación central" = "combat configuration with a triple bomb carrier or TER and bombs on the central station". C-130H TC-68 "Hércules bombardero": argentina.gob.ar: "se instalaron dos sistemas MER (Multiple Ejector Racks) que pertenecían a los A-4 Skyhawk" = "two MERs belonging to the A-4 Skyhawks were installed [under the wings, in place of the external tanks]"; zona-militar: "dos afustes subalares de tipo múltiple MER, para seis bombas de 250 kilogramos cada una" = "two underwing MERs, six 250 kg bombs each". The base-game C-130 is this aircraft (its ini: "Argentinian C-130 used bombsight from Pucara"; Strike loadout = MER with 6 x Mk 82 per wing station), so the C-130 wing MER is restored (x1-6 on the MER). A-4Q (Navy): pucara.org (M. Sciaroni): "si bien el avión A-4Q podía cargar seis, ... solamente cuatro, que se cargaban en la estación central de armas" = "the A-4Q could carry six [Mk 82], four were planned, on the central station"; Boletín del Centro Naval (Castro Fox): "el intervalómetro instalado en el lanzador múltiple" = "the intervalometer of the multiple launcher". A-4P/Q centerline racks now `US_TER, US_MER` (FAA owned A-4 MERs; Navy used one); wing TERs still assumed. Dagger: pucara.org (G. Posadas): "poner un portabombas, colocar las bombas ... poner las bombas en las estaciones 3 y 5" = "fit a bomb carrier [in place of the ventral tank] ... bombs on stations 3 and 5" - the Nafgan twin, drawn by the model's centerline TER (draw_as TER, 2). Pucará: defensa.com (Revista Defensa 1981, FMA data): "tres pilones eyectores, con una capacidad máxima total de 1.500 kg ... desde 12 bombas de 125 kg" = "three ejector pylons, 1,500 kg ... up to 12 x 125 kg bombs"; amilarg: "6 bombas de 50 kg en el soporte ventral" = "six 50 kg bombs on the ventral pylon": six on the centerline, three per wing (racks unchanged, now sourced). Sources: https://www.argentina.gob.ar/sites/default/files/2023/10/la-fuerza-aerea-en-malvinas-cap0-11.pdf , https://www.argentina.gob.ar/noticias/malvinas-44-anos-el-hercules-bombardero , https://www.zona-militar.com/2020/11/21/50-anos-del-avion-canberra-en-la-fuerza-aerea-argentina-parte-3-malvinas-y-sus-ultimos-anos , https://www.pucara.org/post/una-aproximaci%C3%B3n-a-las-t%C3%A1cticas-antibuque-del-comando-de-aviaci%C3%B3n-naval-en-malvinas , https://www.centronaval.org.ar/web-cn/boletin/BCN817/817castrofox.pdf , https://www.pucara.org/post/para-que-los-dagger-puedan-combatir , https://www.defensa.com/reportajes/donde-nacen-los-pucara , https://amilarg.com.ar/pucara.html

**France / Chile Mirages (fr, es), resolved where the facts allow.** Mirage 5F: escadrilles.org: "deux RPK (réservoirs pendulaires kangourou) chacun équipé de 4 bombes de 250 kg" = "two RPK drop tanks each fitted with four 250 kg bombs" - the French RPK is a 4-bomb carrier (TASK_360's `FR_RPK` was the Israeli 2-bomb BZ, now `IL_BZ_RPK`; new `FR_RPK4`). Chile: museoaeronautico.dgac.gob.cl: "Chile recibió 8 Mirage 50FC, antiguos Mirage 5 del Armee de L'Air" = "8 Mirage 50FC, former French Air Force Mirage 5s"; infodefensa: "ocho Mirage 5F usados de la Fuerza Aérea de Francia" = "eight used French Mirage 5F". The Chilean models' own TER stands in for the RPK (inner wing) and the 4 x 250 kg centerline launcher (draw_as TER, at most 3): Mk 82 / BME-330 x2 come back; a Chile-specific photo of the carrier was not found (still marked assumed for Chile). Mirage III: Bonnet (3AF): "1 bombe de 400 kg sous le fuselage, voire 2 en tandem ... 2 lance-roquettes JL100 ... sous voilure" = "one 400 kg bomb under the fuselage, or two in tandem; two JL100 rocket launchers under the wings": PM-3 drawn by the French model's centerline TER (x2); wings single. Spanish Mirage IIIEE: no Spanish source (assumed). Rafale: omnirole-rafale.com: "L'éjecteur tribombes AT-730 ... 3 munitions de 250 kg, ou 2 munitions de 500 kg" = "the AT-730 carries three 250 kg or two 500 kg munitions"; export use: Defense Studies (Indonesian): "Rak peluncur ini memungkinkan satu titik gantung Rafale membawa hingga tiga amunisi kelas 250 kg" = "this rack lets one Rafale hardpoint carry three 250 kg-class munitions" (Indonesian Air Force, 2026). Spanish F1: Gaceta Aeronáutica: "un pilón ventral con capacidad de 2100 kg ... hasta 14 bombas de 250 kg" = "ventral pylon 2,100 kg ... up to 14 x 250 kg" = CLB4 center + two 4-bomb wing carriers + singles (SAAF F1 Vol. 1 shows the CLB4). Sources: https://www.escadrilles.org/histoire-et-histoires/le-mirage-5f-en-service , https://museoaeronautico.dgac.gob.cl/2026/05/29/dassault-mirage-50dcm-pantera , https://www.infodefensa.com/texto-diario/mostrar/3077956/chile-pone-venta-aviones-combate-mirage-m5m-elkan-m50-pantera , https://www.3af.fr/global/gene/link.php?doc_id=4098 , https://omnirole-rafale.com/armement/9-5-t-demports , http://defense-studies.blogspot.com/2026/09/rafale-tni-au-kini-dilengkapi-at730.html , https://www.gacetaeronautica.com/gaceta/wp-101/el-mirage-f1-en-el-ejercito-del-aire-espaol , https://www.saairforce.co.za/pdf/Mirage%20F1%20Volume%201.pdf

**Spain (es), Italy (it), Canada.** Spanish Navy AV-8B+: defensa.com: "El BRU-70/A es un soporte ... o 'rack' triple ... a diferencia del anterior rack, el BRU-42" = "the BRU-70/A is a triple rack ... unlike the previous rack, the BRU-42" (20 bought) - TER confirmed; USMC: NAVAIR (BRU-70/A DITER replaces the BRU-42). Italian AV-8B+: Aviation Report lists "GP BOMBS: Mk-82 ... e Mk-83" but no rack (assumed). Spanish EF-18: defensa.com: "las bombas GBU-12 en el soporte C-VER (Canted-Vertical Ejector Rack) para que cada aeronave pueda llevar el doble" = "GBU-12 on the C-VER so each aircraft carries twice as many" - BRU-33 confirmed. Spanish F-4C: Gaceta Aeronáutica: "soportes múltiples para diversas bombas" / "del pylon al MER ... El pylon lleva incorporado otro eyector de la familia de los MAU" = "multiple racks ... from the pylon to the MER; the pylon has its own MAU ejector" - MER confirmed, inboard TER still assumed. CF-18: Bergen, "Scattering Chaff" (Univ. of Calgary Press): crews "had to install vertical ejection racks on the CF-18s' wing pylons ... to load two dumb bombs" - BRU-33 confirmed; stock MER/TER still unsourced. Sources: https://www.defensa.com/espana/harrier-armada-espanola-recibiran-nuevos-soportes-para-emplear-6 , https://www.navair.navy.mil/node/22046 , https://www.aviation-report.com/harrier-force-gli-av-8bii-del-gruppo-aerei-imbarcati-della-marina-militare/ , https://www.defensa.com/espana/mejoras-capacidad-combate-ef-18-hornet-ejercito-aire-espanol , http://www.gacetaeronautica.com/gaceta/articulos/2010/021f4esp/index.htm , https://ucp.manifoldapp.org/system/resource/b/c/e/bce5dec6-fe8b-49af-863a-a3518ba1b337/attachment/05a1670546509557add86d3f3af6aeed.pdf

**Russia (ru).** Maker text (quoted on CombatACE): «Многозамковый балочный держатель МБД3-У6-68 предназначен для подвески ... шести авиабомб ... калибра до 250 кг с самолетов Су-24(М), Су-27, Су-30МКИ, Су-30МКК» = "the MBD3-U6-68 carries six bombs up to 250 kg on the Su-24(M), Su-27, Su-30MKI, Su-30MKK". ru.wikipedia Su-24: «10 бомб ФАБ-500М-62 на 2 балочных держателях БД3-УСК-Б и 4 многозамковых МБДЗ-У2» = "10 FAB-500 on 2 single holders and 4 twin MBD3-U2"; «по 3 на каждом под центропланом и по 2 на подфюзеляжных» = "[FAB-250M-62] 3 per centre-section, 2 per fuselage holder" - Su-24 FAB-500 x3 per pylon removed (per-mass rule). Su-27SK (J-11 parent), airwar.ru: «16 бомб ФАБ-500М54 ... 38 бомб ОФАБ-100-120» on 10 points = twin 500 kg holders and MBD3-U6-68; dvmuseum.ru: «лицензионный выпуск Су-27СК под обозначением F/J-11» = "licence production of the Su-27SK as the F/J-11": J-11 / J-11A now sourced, MBD3-U2T added on L4 / R2 (FAB-500 x1 on the twin holder now offered). Sources: https://combatace.com/forums/topic/78465-mbd-soviet-bomb-racks , https://ru.wikipedia.org/wiki/%D0%A1%D1%83-24 , https://www.airwar.ru/enc/fighter/su27sk.html , https://dvmuseum.ru/su-27

**China (zh).** No Chinese source names a multiple bomb rack for the H-6K, J-16, J-15T or the J-11B twin: Sina's H-6 entry gives 「250公斤炸弹36枚」 = "36 x 250 kg bombs" (no rack); a 2014 Sina article only projects 「每个重载挂架像'葡萄串'一样挂上6颗100多公斤的小直径炸弹」 = "six 100-odd kg bombs per heavy pylon like a bunch of grapes". These stay assumed (J-16: the PLAAF Su-30MKK's MBD3-U6-68 is the nearest documented rack). J-8II: China Defence Today (English): centerline "GDJ-4 pylon integrated dispenser system ... up to six 250-kg" bombs - sourced. SH-5 (GlobalSecurity): outer pylons "three homing torpedoes" each; bombs in the weapon bay (inner-pylon bomb racks still assumed). Sources: http://mil.news.sina.com.cn/kongjun/172/14.shtml , http://mil.news.sina.com.cn/2014-02-18/1136764779.html , https://sinodefence.wordpress.com/2016/11/28/shenyang-j8 , https://www.globalsecurity.org/military/world/china/sh-5.htm

**Israel (he).** IAF site (Hebrew) gives only the total: «חימוש אוויר-קרקע במשקל של 7,257 ק"ג» = "air-to-ground armament of 7,257 kg"; the Kurnass outboard MER stays assumed. Source: https://www.iaf.org.il/184-he/IAF.aspx

**Still assumed (89 pylon entries):** H-6 family (24), J-16 / J-15T (10), J-11B family (8), RAAF Hornets (10), Chilean Mirage carriers (9, Chile-specific), Argentine A-4 wing TERs (4) and the A-4Q TER (2), Italian AV-8B+ (4), Spanish Mirage IIIEE (3), Spanish F-4C inboard TER (2) and F1 twin 500 kg (2), F-5E MER-5E for Chile / ROK and USAF (3), Kurnass outboard MER (2), SH-5 inner bomb racks (2), Taifun (2, fictional), USAF F-4D SWA (2). Searches that found nothing usable: Korean (ROKAF F-5E / F-4E racks), Chilean F-5E racks, Hebrew Kurnass / Nafgan racks, Chinese H-6K / J-16 / J-15T / J-11B racks.

## F-4D/E with USAF-type MAU-12 pylons (USAF, IRIAF, ROKAF, HAF)

- Inboard (L4/R4): single store direct on the pylon MAU-12; TER direct on the MAU-12 (with spacer when AIM-9 rails are fitted); never a MER.
- Special Weapons Adapter: USAF F-4E, mid-1980s, 3rd TFW only; the only TO case of TER x3 + AIM-9 on one pylon (late TO). With AIM-9s and no SWA the 1990 -1 allows TER doubles only.
- Centerline (C2): MER (not TER) on the Aero 27A rack; outboard: single or MER.
- Export F-4s used US racks: IRIAF 12 x Mk 82 / 6 x M117 / 6 x 1,000 lb, 6 x BL-755 (TER/MER loads), ROKAF up to 24 x Mk 82 (3 MER + 2 TER), HAF 12 x Mk 82. No source shows the SWA outside the 3rd TFW; IRIAF got its F-4s before the 1979 embargo, years before the SWA existed.
- No per-station weight limits found; the -1 limits by store count ("Maximum Load").

Sources: https://phantomphacts.blogspot.com/2018/10/the-f-4-inboard-pylons.html , https://forum.dcs.world/topic/314475-ground-attack-loadouts-discussion/page/5 , https://www.dstorm.eu/pages/en/usa/f-4e.html , http://www.modellversium.de/galerie/8-flugzeuge-modern/12090-mcdonnell-douglas-f-4e-phantom-ii-revell.html , https://www.tapatalk.com/groups/hyperscale/f-4-phantom-pylon-attachment-weapons-load-t483974.html , https://tailspintopics.blogspot.com/2016/01/f-4-phantom-outboard-pylon-and-mer.html , https://f4.manuals.heatblur.se/stores/overview.html , https://archive.org/stream/f-4e-1-flight-manual/1979%20F-4E-1%20Flight%20Manual_djvu.txt , https://www.cybermodeler.com/aircraft/f-4/f-4e_loads.shtml , http://www.iiaf.net/f4 , https://hushkit.net/2020/09/11/flying-fighting-the-f-4-phantom-ii-in-the-iran-iraq-war-interview-with-iranian-air-force-brig-general-rtd-alireza-namaki , https://www.twz.com/air/f-4-phantom-vanishes-into-retirement-after-after-55-years-of-south-korean-service , https://theaviationist.com/2014/10/11/photo-shows-greek-f-4-phantom-drop-12-bombs-in-vietnam-style-attack-during-parmenion-drills

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usaf_f-4e | L4 (W1S3) | direct | US_TER |  | yes |  | sourced |  |
|  | C2 (W1S5) | rack | US_MER |  |  |  | sourced |  |
|  | R4 (W1S4) | direct | US_TER |  | yes |  | sourced |  |
| usaf_f-4d | L4 (W1S3) | direct | US_TER |  | yes |  | sourced (inventory) |  |
|  | C2 (W1S5) | rack | US_MER |  |  |  | sourced |  |
|  | R4 (W1S4) | direct | US_TER |  | yes |  | sourced (inventory) |  |
| rok_f4e, gre_f-4e, iriaf_f-4d | L4 (W1S3) | direct | US_TER |  | no |  | sourced |  |
|  | C2 (W1S5) | rack | US_MER |  |  |  | sourced |  |
|  | R4 (W1S4) | direct | US_TER |  | no |  | sourced |  |
| iriaf_f-4e | L6 (W1S15) | direct | US_MER |  |  |  | sourced |  |
|  | L4 (W1S3) | direct | US_TER |  | no |  | sourced |  |
|  | C2 (W1S5) | rack | US_MER |  |  |  | sourced |  |
|  | R4 (W1S4) | direct | US_TER |  | no |  | sourced |  |
|  | R6 (W1S16) | direct | US_MER |  |  |  | sourced |  |

## F-4E Kurnass (Israel)

- USAF-type MAU-12 inboard pylons: single bombs direct, TERs; no Special Weapons Adapter.
- With AIM-9s the IAF used specially spaced LAU-7 rails and two bombs on the TER (the shoulder under the missile empty).
- MERs on the centerline (5 x M117), Mk 82 / M117 / CBU loads; the model has no separate adapter position, so singles stay direct.

Sources: http://acig.org/artman/publish/article_363.shtml , https://forum.dcs.world/topic/356274-request-additional-bomb-ter-configurations , https://phantomphacts.blogspot.com/2018/10/the-f-4-inboard-pylons.html , https://www.tapatalk.com/groups/hyperscale/f-4-phantom-pylon-attachment-weapons-load-t483974.html

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| iaf_f-4e_kurnass | L6 (W1S6) | direct | US_MER |  |  |  | sourced (inventory) | he |
|  | L4 (W1S5) | direct | US_TER |  | no |  | sourced |  |
|  | R4 (W1S7) | direct | US_TER |  | no |  | sourced |  |
|  | R6 (W1S8) | direct | US_MER |  |  |  | sourced (inventory) | he |

## F-4C (Spain, Ejercito del Aire)

- Spanish F-4Cs used MERs (armourer photo: MER on a pylon whose own MAU ejector can jettison the whole MER) and Spanish ALD/BR bombs.
- Inboard single direct and TER are assumed from the USAF F-4C; no Spanish source for TERs or for direct carriage. No adapter.

Sources: https://www.gacetaeronautica.com/gaceta/wp-101/mcdonnell-douglas-f-4c-el-phantom-ii-en-el-ejercito-del-aire , https://phantomphacts.blogspot.com/2018/10/the-f-4-inboard-pylons.html

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| spa_f-4c | L4 (W1S3) | direct | US_TER |  | no |  | sourced (inventory) | es |
|  | C2 (W1S5) | rack | US_MER |  |  |  | sourced | es |
|  | R4 (W1S4) | direct | US_TER |  | no |  | sourced (inventory) | es |

## F-4J/S (US Navy / USMC)

- Inboard: LAU-17/A pylon with the multiple weapons adapter: single store or TER, AIM-9s together with a TER authorized; no MER inboard.
- Outboard and centerline: MER or TER on the multiple weapons adapter.
- This revises TASK_352 (one bomb on a TER inboard): the NATOPS chart has single stores on the adapter (item 17). User decision.

Sources: https://www.vmfa251.org/pdffiles/NATOPS_F4J_manual.pdf , https://phantomphacts.blogspot.com/2018/10/the-f-4-inboard-pylons.html , https://tailspintopics.blogspot.com/2016/01/f-4-phantom-outboard-pylon-and-mer.html , https://www.tapatalk.com/groups/hyperscale/f-4-phantom-pylon-attachment-weapons-load-t483974.html

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usn_f-4j | L7 (W1S1) | rack | US_MER,US_TER |  |  |  | sourced |  |
|  | L4 (W1S3) | direct | US_TER |  | no |  | sourced |  |
|  | C2 (W1S5) | rack | US_MER,US_TER |  |  |  | sourced |  |
|  | R4 (W1S4) | direct | US_TER |  | no |  | sourced |  |
|  | R7 (W1S2) | rack | US_MER,US_TER |  |  |  | sourced |  |

## A-4 Skyhawk (USN, Israel, Indonesia, Australia, New Zealand, Argentina)

- Single stores hang directly on the Aero 7A (centerline) / Aero 20A (wing) rack-pylons; MER-7 and TER-7 on centerline and inboard wing stations.
- Station limits (A-4F SAC): centerline 3,575 lb, inboard 2,240 lb with roll restriction (1,750 lb without), outboard 570 lb; skyhawk.org: 3,500 / 2,200 / 1,000 lb. The station limit, not the rack, sets the load (a full wing MER of Mk 82s is over the limit).
- RNZAF A-4K: MER and TER photos. Argentina 1982: TER with 3 x BR-250 on the centerline (FAA); TASK_361: FAA owned A-4 MERs (fitted to the C-130 TC-68) and the Navy A-4Q carried four Mk 82 on a centerline multiple rack (Spanish sources). Israel, Indonesia, Australia: no operator-specific rack source; US racks assumed.

Sources: https://www.generalstaff.org/CDA/Air/A-4/A-4F_Skyhawk_SAC-JUN-1971.pdf , https://www.generalstaff.org/CDA/Air/A-4/A-4E_Skyhawk_SAC_1-JUL-1967.pdf , http://www.skyhawk.org/article/-technical-data , https://skyhawk.org/article/skyhawk-ordnance , https://www.aereo.jor.br/2017/05/02/malvinas-35-anos-por-que-as-bombas-nao-explodiram-2/

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usn_a-4e, usn_a-4f, idf_a-4h, idn_a-4e, ran_a-4au_new, ran_a-4g, ran_a-4g_new, rnzaf_a-4_kahu, rnzaf_a-4gk, rnzaf_a-4k | L1 (W1S2) | direct | US_MER,US_TER | 1016 |  |  | sourced |  |
|  | C (W1S3) | direct | US_MER,US_TER | 1622 |  |  | sourced |  |
|  | R1 (W1S4) | direct | US_MER,US_TER | 1016 |  |  | sourced |  |
| ara_a-4p | C (W1S3) | direct | US_TER,US_MER | 1588 |  |  | sourced | es |
| ara_a-4q | C (W1S3) | direct | US_MER,US_TER | 1588 |  |  | sourced (inventory) | es |
| arg_a-4p_new | L1 (W1S1) | direct | US_TER | 998 |  |  | sourced (inventory) |  |
|  | C (W1S2) | direct | US_TER,US_MER | 1588 |  |  | sourced | es |
|  | R1 (W1S3) | direct | US_TER | 998 |  |  | sourced (inventory) |  |
| arg_a-4q_new | L1 (W1S1) | direct | US_TER | 998 |  |  | sourced (inventory) |  |
|  | C (W1S2) | direct | US_MER,US_TER | 1588 |  |  | sourced (inventory) | es |
|  | R1 (W1S3) | direct | US_TER | 998 |  |  | sourced (inventory) |  |

## A-6E Intruder and A-7E Corsair II (US Navy)

- A-6E: 3,600 lb per pylon, singles on the Aero 7A parent rack, MER/TER.
- A-7E: outer wing stations 3,500 lb, inboard 2,500 lb; single, MER or TER.

Sources: https://www.generalstaff.org/CDA/Air/A-6/A-6E_Intruder_TRAM_SAC_NOV-1979.pdf , http://www.airvectors.net/ava6.html , https://www.globalsecurity.org/military/systems/aircraft/a-7.htm , https://man.fas.org/dod-101/sys/ac/a-7.htm

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usn_a-6e | L2 (W1S1) | direct | US_MER,US_TER | 1633 |  |  | sourced |  |
|  | L1 (W1S2) | direct | US_MER,US_TER | 1633 |  |  | sourced |  |
|  | R1 (W1S4) | direct | US_MER,US_TER | 1633 |  |  | sourced |  |
|  | R2 (W1S5) | direct | US_MER,US_TER | 1633 |  |  | sourced |  |
| usn_a-7e | L4 (W1S5) | direct | US_MER,US_TER | 1588 |  |  | sourced |  |
|  | L3 (W1S4) | direct | US_MER,US_TER | 1588 |  |  | sourced |  |
|  | R3 (W1S7) | direct | US_MER,US_TER | 1588 |  |  | sourced |  |
|  | R4 (W1S8) | direct | US_MER,US_TER | 1588 |  |  | sourced |  |
|  | inner wing L (W1S3) | direct | US_MER,US_TER | 1134 |  |  | sourced (inventory) |  |
|  | inboard R (W1S6) | direct | US_MER,US_TER | 1134 |  |  | sourced (inventory) |  |

## AV-8B Harrier II (USMC, Italy, Spain)

- BRU-36 single on every station, BRU-42 ITER for 2-3 (OPNAVINST 8000.16 planning factors).
- Inboard and center wing pylons 2,000 lb (weak source). spa_av-8b has no rack pylon in the sheets; the same rule would apply.

Sources: https://man.fas.org/dod-101/sys/ac/equip/docs/7_5_1.pdf , https://forum.warthunder.com/t/mcdonnell-douglas-av-8b-na-harrier-ii-a-truly-american-harrier/9603

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usmc_av-8b+ | L2 (W1S25) | direct | US_TER | 907 |  |  | sourced |  |
|  | L1 (W1S5) | direct | US_TER | 907 |  |  | sourced |  |
|  | R1 (W1S6) | direct | US_TER | 907 |  |  | sourced |  |
|  | R2 (W1S4) | direct | US_TER | 907 |  |  | sourced |  |
| mm_av-8b_plus | L2 (W1S25) | direct | US_TER | 907 |  |  | sourced | it |
|  | L1 (W1S5) | direct | US_TER | 907 |  |  | sourced | it |
|  | R1 (W1S6) | direct | US_TER | 907 |  |  | sourced | it |
|  | R2 (W1S4) | direct | US_TER | 907 |  |  | sourced | it |
| spa_av-8b_plus | L2 (W1S2) | direct | US_TER | 907 |  |  | sourced | es |
|  | L1 (W1S3) | direct | US_TER | 907 |  |  | sourced | es |
|  | R1 (W1S5) | direct | US_TER | 907 |  |  | sourced | es |
|  | R2 (W1S6) | direct | US_TER | 907 |  |  | sourced | es |

## F/A-18 Hornet (USN, RAAF, RCAF, Spain)

- BRU-32 single on every station; BRU-33 VER/CVER twin; BRU-55 smart twin (USN). Legacy Hornet wing stations 2,600 lb each; centerline limit not found.
- CF-18: no Canadian source for MER/TER (stock mod has them); Canada dropped Mk 82 in 1991 and GBU-12/-24 in 1999. User decision.
- RAAF and Spain: no operator-specific rack source; BRU-33 assumed (Spain listed BR-250/500, BME-330, Mk 82).

Sources: https://www.globalsecurity.org/military/library/policy/navy/nrtc/14313_ch10.pdf , https://man.fas.org/dod-101/sys/ac/equip/bru-32.htm , https://www.navalgazing.net/Hornet-Part-2 , https://aeronavesmilitaresespanolas.com/f-18-ejercito-del-aire

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usn_fa-18a | L3 (W1S3) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | L2 (W1S1) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | C (W1S5) | direct | US_BRU33 |  |  |  | sourced |  |
|  | R2 (W1S2) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | R3 (W1S4) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
| raaf_fa-18a, raaf_fa-18a_2011 | L3 (W1S3) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | L2 (W1S1) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | C (W1S5) | direct | US_BRU33 |  |  |  | sourced (inventory) |  |
|  | R2 (W1S2) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | R3 (W1S4) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
| usn_fa-18a+ | L4 (W1S3) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | R4 (W1S4) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
| usn_fa-18c(n) | L3 (W1S3) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | R3 (W1S4) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
| usn_fa-18d | L4 (W1S3) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | L2 (W1S15) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | R2 (W1S16) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
|  | R4 (W1S4) | direct | US_BRU33,US_BRU55,US_TER,US_MER | 1179 |  |  | sourced (inventory) |  |
| spa_f-18a, spa_f-18m | L3 (W1S3) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) | es |
|  | L2 (W1S5) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) | es |
|  | R2 (W1S6) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) | es |
|  | R3 (W1S4) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | sourced (inventory) | es |
| rcaf_cf-18 | L4 (W1S2) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | user_ai (inventory) |  |
|  | L5 (W1S4) | direct | US_BRU33 | 1179 |  |  | sourced |  |
|  | L2 (W1S6) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | user_ai (inventory) |  |
|  | C1 (W1S9) | direct | US_BRU33 |  |  |  | sourced |  |
|  | C2 (W1S10) | direct | US_BRU33 |  |  |  | sourced |  |
|  | R2 (W1S5) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | user_ai (inventory) |  |
|  | R4 (W1S1) | direct | US_BRU33,US_TER,US_MER | 1179 |  |  | user_ai (inventory) |  |
|  | R5 (W1S3) | direct | US_BRU33 | 1179 |  |  | sourced |  |

## F-5E Tiger II (USAF, ROKAF, Chile)

- Centerline MER-5E (5 x Mk 82) only; wing pylons single only.

Sources: https://forum.dcs.world/topic/140466-weapons-regarding-f5e-tiger-ii/page/5

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usaf_f-5e | C (W1S7) | direct | US_MER5E |  |  |  | sourced |  |
| rok_f5e, ch_f-5e | C (W1S7) | direct | US_MER5E |  |  |  | assumed (AI lead) |  |

## S-3 Viking, CP-140/EP-140 Aurora, B-52, C-130, F-111C

- S-3: BRU-11A/A single or TER, 2,850 lb authorized per wing station.
- P-3/CP-140: BRU-15/A single stores up to 2,000 lb; no multiple racks found.
- B-52D: 12 x 750 lb per wing pylon on two MERs; B-52G: I-beam + 2 MERs (12) or HSAB (9).
- C-130: TASK_361 correction - the Argentine C-130H TC-68 carried one A-4 MER (six 250 kg bombs) under each wing in 1982 (Spanish sources); the base-game C-130 models that aircraft.
- F-111C: MAU-12C/A single up to 5,000 lb per pylon; BRU-3A/A six-store MER.

Sources: https://www.globalsecurity.org/military/library/policy/navy/nrtc/14313_ch10.pdf , https://man.fas.org/dod-101/sys/ac/equip/bru-15.htm , https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/195838/the-big-belly-bomber , http://www.faqs.org/docs/air/avb52_2.html , https://www.dstorm.eu/pages/loadout/b-52g.html , https://nuke.fas.org/guide/usa/bomber/b-52.htm , https://ia800505.us.archive.org/33/items/general-dynamics-f-111-aardvark/General%20Dynamics%20F-111%20Aardvark.pdf , https://raafdocumentary.com/a8-general-dynamics-f-111 , https://ausairpower.net/82WG-Ops-1983.html

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| usn_s-3a, usn_s-3b | L1 (W2S1) | direct | US_TER | 1293 |  |  | sourced |  |
|  | R1 (W2S2) | direct | US_TER | 1293 |  |  | sourced |  |
| rcaf_cp-140_late | L5 (W2S6) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L6 (W2S8) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L3 (W2S10) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L4 (W2S12) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L1 (W2S14) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L2 (W2S16) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R1 (W2S13) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R2 (W2S15) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R3 (W2S9) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R4 (W2S11) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R5 (W2S5) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R6 (W2S7) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
| rcaf_ep-140b | L3 (W2S10) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L1 (W2S14) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | L2 (W2S16) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R1 (W2S13) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R2 (W2S15) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
|  | R3 (W2S9) | direct | US_TER | 907 |  |  | user_ai (inventory) |  |
| usaf_b-52d | L1 (W2S1) | rack | US_B52_MER |  |  |  | sourced |  |
|  | L2 (W2S2) | rack | US_B52_MER |  |  |  | sourced |  |
|  | R1 (W2S3) | rack | US_B52_MER |  |  |  | sourced |  |
|  | R2 (W2S4) | rack | US_B52_MER |  |  |  | sourced |  |
| usaf_b-52g | L1 (W2S1) | rack | US_HSAB,US_B52_MER |  |  |  | sourced |  |
|  | R1 (W2S2) | rack | US_HSAB,US_B52_MER |  |  |  | sourced |  |
| usaf_c-130 | L1 (W1S1) | rack | US_MER |  |  |  | sourced | es |
|  | R1 (W1S2) | rack | US_MER |  |  |  | sourced | es |
| raaf_f-111c, raaf_f-111c_aup | L2 (W2S3) | direct | US_BRU3A | 2268 |  |  | sourced |  |
|  | R2 (W2S4) | direct | US_BRU3A | 2268 |  |  | sourced |  |

## Mirage III / 5 / Dagger, Mirage F1, Rafale (France, Spain, Argentina, Chile)

- No source shows US TERs or MERs on French-built Mirages; French/Israeli carriers: PM-3 centerline tandem beam (2), Mirage 5 centerline launcher for four 250 kg, RPK tank with 2 tandem bombs, Israeli Nafgan centerline twin (Dagger, 2 x BR-250).
- Mirage F1: centerline 2,100 kg, inner wing 1,300 kg, outer 550 kg; CLB4 (4) and AUF-1/2 (2) carriers.
- Rafale: AT-730 tribombes (3 x 250 kg or 2 x 500 kg) on the heavy inner pylons.
- Chile and the Spanish-mod Mirage III: no operator-specific source; French options assumed.

Sources: https://www.saairforce.co.za/pdf/Mirage%20III%20in%20SAAF%20Service%20-%20Part%203.pdf , https://dn760001.eu.archive.org/0/items/mirage_202108/Mirage_text.pdf , https://www.aereo.jor.br/2017/05/02/malvinas-35-anos-por-que-as-bombas-nao-explodiram-2/ , https://vdoc.pub/documents/sea-harrier-frs-1-vs-mirage-iii-dagger-south-atlantic-1982-3h25p9da8ecg , https://www.gacetaeronautica.com/gaceta/wp-101/el-mirage-f1-en-el-ejercito-del-aire-espaol , https://www.dstorm.eu/pages/loadout/miragef1.html , https://omnirole-rafale.com/armement/9-5-t-demports , https://aresia.com/wp-content/uploads/2023/10/Pylons-EN-ARESIA.pdf

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| fr_mirage_iii | L1 (W1S2) | direct | FR_RPK4 | 1500 (user_ai) |  | FR_RPK4=TER | sourced (inventory) | fr |
|  | C (W1S3) | direct | FR_PM3 | 1300 (user_ai) |  | FR_PM3=TER | sourced | fr |
|  | R1 (W1S4) | direct | FR_RPK4 | 1500 (user_ai) |  | FR_RPK4=TER | sourced (inventory) | fr |
|  | outboard L (W1S1) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
|  | outboard R (W1S5) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
| spa_mirage_iii | L1 (W1S2) | direct | US_TER | 1500 (user_ai) |  |  | sourced (inventory) | es |
|  | C (W1S3) | direct | FR_PM3,US_TER | 1300 (user_ai) |  |  | assumed (AI lead) (inventory) |  |
|  | R1 (W1S4) | direct | US_TER | 1500 (user_ai) |  |  | sourced (inventory) | es |
|  | outboard L (W1S1) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
|  | outboard R (W1S5) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
| ch_mirage_v_pantera, ch_mirage_vc, ch_mirage_vfc | L2 (W1S3) | direct | FR_RPK4 | 1500 (user_ai) |  | FR_RPK4=TER | assumed (AI lead) | es, fr |
|  | C (W1S5) | direct | FR_CL4_250 | 1150 (documented) |  | FR_CL4_250=TER | assumed (AI lead) | es |
|  | R2 (W1S4) | direct | FR_RPK4 | 1500 (user_ai) |  | FR_RPK4=TER | assumed (AI lead) | es, fr |
|  | outboard L (W1S1) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
|  | outboard R (W1S2) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
|  | shoulder L (W1S6) | direct | - | 500 (user_ai) |  |  | user_ai (inventory) |  |
|  | shoulder R (W1S7) | direct | - | 500 (user_ai) |  |  | user_ai (inventory) |  |
| ara_dagger | L2 (W1S3) | direct | US_TER | 1500 (user_ai) |  |  | sourced (inventory) |  |
|  | C (W1S5) | direct | IL_NAFGAN | 1546 (stock) |  | IL_NAFGAN=TER | sourced | es |
|  | R2 (W1S4) | direct | US_TER | 1500 (user_ai) |  |  | sourced (inventory) |  |
|  | outboard L (W1S1) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
|  | outboard R (W1S2) | direct | - | 250 (user_ai) |  |  | user_ai (inventory) |  |
|  | shoulder L (W1S6) | direct | - | 500 (user_ai) |  |  | user_ai (inventory) |  |
|  | shoulder R (W1S7) | direct | - | 500 (user_ai) |  |  | user_ai (inventory) |  |
| fr_f1a, fr_f1c, fr_f1e | C (W1S4) | direct | FR_CLB4,FR_AUF2 | 2100 |  |  | sourced |  |
|  | inner wing L (W1S3) | direct | FR_AUF2,FR_CLB4 | 1300 |  | FR_AUF2=TER,FR_CLB4=TER | sourced (inventory) | es |
|  | inner wing R (W1S5) | direct | FR_AUF2,FR_CLB4 | 1300 |  | FR_AUF2=TER,FR_CLB4=TER | sourced (inventory) | es |
| spa_f1c, spa_f1e | C (W1S4) | direct | FR_CLB4,FR_AUF2 | 2100 |  |  | assumed (AI lead) | es |
| fr_rafale_b, fr_rafale_c, fr_rafale_m | L3 (W1S5) | direct | FR_AT730 |  |  |  | sourced | fr |
|  | R3 (W1S6) | direct | FR_AT730 |  |  |  | sourced | fr |
| exp_rafale_b, exp_rafale_b_l, exp_rafale_c, exp_rafale_c_l, exp_rafale_m, exp_rafale_m_l | L3 (W1S5) | direct | FR_AT730 |  |  |  | sourced | fr, id |
|  | R3 (W1S6) | direct | FR_AT730 |  |  |  | sourced | fr, id |

## Su-24, Taifun, J-11 / J-11B / J-16 / J-15T / J-10 / J-8, H-6, SH-5

- Soviet MBD3-U6-68: six bombs up to 250 kg caliber (Su-24, Su-27, Su-30; any Su-24 hardpoint); MBD3-U2T: two 250/500 kg bombs.
- Chinese racks: H-6K carries 36 x 250 kg on wing pylons; J-10 six 250 kg. Designations, capacities and limits of Chinese racks were not found: everything else is assumed from stock.
- US TERs on Chinese / Soviet types are not plausible and are not offered.

Sources: https://combatace.com/forums/topic/78465-mbd-soviet-bomb-racks , https://ourairports.biz/?p=6534 , https://www.globalsecurity.org/military/world/russia/su-24-specs.htm , https://16va.be/3.3_appui_tactique_part6_eng.html , https://16va.be/3.3_appui_tactique_part4_eng.html , https://thediplomat.com/2020/11/how-the-descendants-of-a-1950s-bomber-transformed-chinas-strike-reach , https://aerospaceweb.org/aircraft/fighter/j10/index.shtml

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| wp_su-24a, wp_su-24m, wp_su-24km | L2 (W1S1) | direct | SU_MBD3_U6_68,SU_MBD3_U2T |  |  |  | sourced | ru |
|  | L1 (W1S2) | direct | SU_MBD3_U6_68,SU_MBD3_U2T |  |  |  | sourced | ru |
|  | R1 (W1S3) | direct | SU_MBD3_U6_68,SU_MBD3_U2T |  |  |  | sourced | ru |
|  | R2 (W1S4) | direct | SU_MBD3_U6_68,SU_MBD3_U2T |  |  |  | sourced | ru |
| wp_taifun | L1 (W2S5) | direct | SU_MBD3_U2T,SU_MBD3_U6_68 |  |  |  | assumed |  |
|  | R1 (W2S6) | direct | SU_MBD3_U2T,SU_MBD3_U6_68 |  |  |  | assumed |  |
| plaaf_j-11, plaaf_j-11a | L4 (W1S6) | direct | SU_MBD3_U6_68,SU_MBD3_U2T |  |  |  | sourced | ru |
|  | L3 (W1S4) | direct | SU_MBD3_U6_68 |  |  |  | sourced | ru |
|  | L1 (W1S1) | direct | SU_MBD3_U6_68 |  |  |  | sourced | ru |
|  | L2 (W1S2) | direct | SU_MBD3_U6_68 |  |  |  | sourced | ru |
|  | R1 (W1S3) | direct | SU_MBD3_U6_68 |  |  |  | sourced | ru |
|  | R2 (W1S5) | direct | SU_MBD3_U6_68,SU_MBD3_U2T |  |  |  | sourced | ru |
| plaaf_j-11b, plaaf_j-11bg, plaaf_j-11bgh, plaaf_j-11bh | L4 (W1S6) | direct | SU_MBD3_U2T,CN_TWIN500 |  |  |  | sourced (inventory) | ru |
|  | R2 (W1S5) | direct | SU_MBD3_U2T,CN_TWIN500 |  |  |  | sourced (inventory) | ru |
| plaaf_j-16 | L3 (W1S5) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | L2 (W1S7) | direct | CN_MER6,CN_TWIN500 |  |  | CN_TWIN500=MER | user_ai | zh |
|  | C1 (W1S11) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | C2 (W1S12) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | R2 (W1S8) | direct | CN_MER6,CN_TWIN500 |  |  | CN_TWIN500=MER | user_ai | zh |
|  | R3 (W1S6) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
| plan_j-15t | L2 (W1S7) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | C1 (W1S11) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | C2 (W1S12) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | R2 (W1S8) | direct | CN_MER6 |  |  |  | sourced (inventory) | zh |
| plaaf_j-10a, plaaf_j-10c | L4 (W1S3) | direct | CN_TWIN250 |  |  |  | sourced |  |
|  | C (W1S7) | direct | CN_TWIN250 |  |  |  | sourced |  |
|  | R4 (W1S4) | direct | CN_TWIN250 |  |  |  | sourced |  |
| plaaf_j-8b, plaaf_j-8e, plaaf_j-8f | C (W1S7) | direct | CN_MER6 |  |  |  | sourced |  |
| plaaf_h-6j, plaaf_h-6k_early, plaaf_h-6k_late, plaaf_h-6n | L3 (W1S5) | rack | CN_MER6 |  |  |  | sourced | zh |
|  | L2 (W1S3) | rack | CN_MER6 |  |  |  | sourced | zh |
|  | L1 (W1S1) | rack | CN_MER6 |  |  |  | sourced | zh |
|  | R1 (W1S2) | rack | CN_MER6 |  |  |  | sourced | zh |
|  | R2 (W1S4) | rack | CN_MER6 |  |  |  | sourced | zh |
|  | R3 (W1S6) | rack | CN_MER6 |  |  |  | sourced | zh |
| plan_sh-5 | L2 (W3S2) | rack | CN_MER6 |  |  |  | sourced (inventory) | zh |
|  | L1 (W3S1) | rack | CN_MER6 |  |  |  | sourced |  |
|  | R1 (W3S3) | rack | CN_MER6 |  |  |  | sourced |  |
|  | R2 (W3S4) | rack | CN_MER6 |  |  |  | sourced (inventory) | zh |

## Viggen, Lansen (Sweden), Mitsubishi F-1 (Japan), IA-58 Pucara (Argentina)

- Viggen: quadruple mounts for 120 kg bombs. Lansen: no multiple racks; Balk B 600 kg heavy pylons and Balk A 120 kg light pylons.
- F-1: bombs Mk 82 / M117. TASK_361 (Japanese sources): FER four-store rack on the centerline, DER two-store racks on the four wing hardpoints, 500 lb bombs only; JM117 / CBU one per hardpoint. Pucara: centerline 1,000 kg (up to six bombs), wings 500 kg.

Sources: https://archive.org/stream/saab-aircraf/Saab%20Aircraf_djvu.txt , https://www.flying-tigers.co.uk/2017/saab-37-viggen-and-aviation-72-latest-arrivals/ , http://www.ipmsstockholm.se/home/bevapningsalternativ-for-a32a-lansen , https://en.wikipedia.org/wiki/Mitsubishi_F-1 , https://en.wikipedia.org/wiki/FMA_IA_58_Pucar%C3%A1

| aircraft | pylon (station id) | single | racks | max kg | adapter w/ AIM-9 | draw as | status | lang |
|---|---|---|---|---|---|---|---|---|
| mr_viggen_aj37, mr_viggen_ajs37 | L2 (W1S2) | direct | SE_M71_QUAD |  |  |  | sourced |  |
|  | L1 (W1S3) | direct | SE_M71_QUAD |  |  |  | sourced |  |
|  | R1 (W1S4) | direct | SE_M71_QUAD |  |  |  | sourced |  |
|  | R2 (W1S5) | direct | SE_M71_QUAD |  |  |  | sourced |  |
| swe_a32a | L5 (W1S5) | direct | - | 600 |  |  | sourced |  |
|  | L4 (W1S4) | direct | SE_BALK_A_ROW |  |  |  | sourced |  |
|  | L2 (W1S2) | direct | - | 600 |  |  | sourced |  |
|  | L1 (W1S1) | direct | SE_BALK_A_ROW |  |  |  | sourced |  |
| jasdf_f-1 | L2 (W1S2) | direct | JP_DER |  |  |  | sourced | ja |
|  | L1 (W1S3) | direct | JP_DER |  |  |  | sourced | ja |
|  | C (W1S4) | direct | JP_FER |  |  |  | sourced | ja |
|  | R1 (W1S5) | direct | JP_DER |  |  |  | sourced | ja |
|  | R2 (W1S6) | direct | JP_DER |  |  |  | sourced | ja |
| ara_pucara | L1 (W1S1) | direct | US_TER | 500 |  |  | sourced | es |
|  | C (W1S2) | direct | US_MER | 1000 |  |  | sourced | es |
|  | R1 (W1S3) | direct | US_TER | 500 |  |  | sourced | es |

## Decisions for the user

1. USN F-4J inboard: the NATOPS attachment chart hangs single stores on the LAU-17/A multiple weapons adapter (item 17), so research says single = direct; TASK_352 implemented one bomb on a TER.
2. SWA (adapter_with_aim9): true for usaf_f-4e (sourced) and usaf_f-4d (assumed, no F-4D source); false for rok_f4e, gre_f-4e, iriaf_f-4e/d (no source; IRIAF predates the SWA), Kurnass, spa_f-4c, usn_f-4j. TASK_352 gave the adapter to all six USAF-type models.
3. Kurnass with an AIM-9 on the pylon: Israeli practice was 2 bombs on the TER; the schema has no field for this (notes only).
4. Racks without a source for that operator (not listed in racks, so not generated under rule 4): MER/TER on CF-18 (BRU-33 VER now sourced, Canadian), TER/MER on CP-140/EP-140, US TER on Chinese/Soviet types, TER/MER on the Spanish-mod Mirage III wings and the Dagger wings. TASK_361 removed from this list: MER on Argentine A-4s (centerline MER sourced in Spanish), bombs on C-130 wing pylons (Argentine TC-68 MERs, Spanish sources; the base game models that aircraft), TER on French / Chilean Mirage and Dagger centerlines (drawn as the model's TER for the PM-3 / RPK / 4-bomb launcher / Nafgan carriers).
5. Chinese racks: J-8II centerline (GDJ-4, six 250 kg) sourced in English; H-6K / H-6J six-bomb wing racks sourced in Chinese (Sina 2016, TASK_362); H-6N = H-6K wing racks (Sina 2019, thinkhk 2019, TASK_363); J-11B twin, J-16 / J-15T / SH-5 MER sourced by the nation's inventory (TASK_363); J-16 inner domestic twin user_ai; J-11 / J-11A sourced through the Su-27SK (Russian), single bombs on the BD3-USK holder.
6. Caps: apply to generated rack loads only, with a tolerance for game masses above nominal (see top).

## Excluded (not bomb racks)

- am_tornado_ids: MW-1 dispenser sub-munition positions (KB-44 / STABO), not bomb racks
- am_tornado_ids_95: MW-1 dispenser sub-munition positions, not bomb racks
- jmsdf_sh-60k: helicopter Hellfire launcher (TER-like group), not a bomb rack
- ran_mh-60r: helicopter Hellfire launcher, not a bomb rack
- rok_mh60: helicopter Hellfire launcher, not a bomb rack
- usn_hh-60h: helicopter Hellfire launcher, not a bomb rack
- usn_mh-60r: helicopter Hellfire launcher, not a bomb rack
- plan_z-20f: helicopter YJ-9 launcher, not a bomb rack

## Appendix A - inventory of bomb-rack pylons (installed sheets, what each pylon carries now)

Per pylon: stores family x max offered count, count-1 carriage, racks (`rack:` = other rack group). Sheets with identical pylon sets share a row.

| sheets | layer | pylons: stores |
|---|---|---|
| am_tornado_ids, am_tornado_ids_95 | Italian Navy mod | 56 bay-like C stations: kb-44 / am_stabo x4 on KB44 groups |
| ara_a-4p, ara_a-4q | Base Game | C (W1S3): mk-82 x3 c1=pylon TER; usn_tank_300_a-6_c x1 c1=pylon ; mk-13:bomb x1 c1=pylon  |
| ara_dagger | Base Game | L2 (W1S3): mk-82 x3 c1=TER TER; usn_tank_300_a-6 x1 c1=pylon  / C (W1S5): mk-82 x6 c1=TER MER,TER; usn_tank_300_a-6 x1 c1=pylon  / R2 (W1S4): mk-82 x3 c1=TER TER; usn_tank_300_a-6 x1 c1=pylon  |
| ara_pucara | Base Game | L1 (W1S1): usn_lau-68 x1 c1=pylon ; mk-82 x3 c1=TER TER / C (W1S2): usn_lau-68 x1 c1=pylon ; mk-82 x3 c1=TER TER; mk-13:torpedo x1 c1=pylon  / R1 (W1S3): usn_lau-68 x1 c1=pylon ; mk-82 x3 c1=TER TER |
| arg_a-4p_new | Skyhawk Emporium - A-4s "R" Us | L1 (W1S1): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  / C (W1S2): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=pylon MER; mk-83 x1 c1=pylon  / R1 (W1S3): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  |
| arg_a-4q_new | Skyhawk Emporium - A-4s "R" Us | L1 (W1S1): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  / C (W1S2): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=pylon MER; mk-83 x1 c1=pylon  / R1 (W1S3): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  |
| ch_f-5e | Euromod - Modern Armada de Chile | C (W1S7): usaf_tank_370_f-5 x1 c1=pylon ; mk-82 x5 c1=MER MER |
| ch_mirage_v_pantera | Euromod - Cold War Armada de Chile | L2 (W1S3): fr_type155_sneb x1 c1=pylon ; mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; python-3 x1 c1=pylon ; mk-83 x1 c1=pylon  / C (W1S5): mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; mk-83 x1 c1=pylon ; bme-330 x3 c1=pylon TER / R2 (W1S4): fr_type155_sneb x1 c1=pylon ; mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; python-3 x1 c1=pylon ; mk-83 x1 c1=pylon  |
| ch_mirage_vc | Euromod - Cold War Armada de Chile | L2 (W1S3): fr_type155_sneb x1 c1=pylon ; mk-82 x3 c1=TER TER; fr_tank_1170_f1 x1 c1=pylon  / C (W1S5): mk-82 x3 c1=TER TER; fr_tank_1170_f1 x1 c1=pylon ; bme-330 x3 c1=TER TER / R2 (W1S4): fr_type155_sneb x1 c1=pylon ; mk-82 x3 c1=TER TER; fr_tank_1170_f1 x1 c1=pylon  |
| ch_mirage_vfc | Euromod - Cold War Armada de Chile | L2 (W1S3): fr_type155_sneb x1 c1=pylon ; mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; fr_samp_t21 x1 c1=pylon  / C (W1S5): mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; fr_samp_t21 x1 c1=pylon ; bme-330 x3 c1=pylon TER / R2 (W1S4): fr_type155_sneb x1 c1=pylon ; mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; fr_samp_t21 x1 c1=pylon  |
| exp_rafale_b, exp_rafale_c, fr_rafale_b, fr_rafale_c | French Air Force | L3 (W1S5): am-39 x1 c1=pylon ; fr_mica-em x1 c1=pylon ; fr_samp_t25 x3 c1=pylon rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM; fr_scalp-eg x1 c1=pylon  / R3 (W1S6): am-39 x1 c1=pylon ; fr_mica-em x1 c1=pylon ; fr_samp_t25 x3 c1=pylon rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM; fr_scalp-eg x1 c1=pylon  |
| exp_rafale_b_l, exp_rafale_c_l | French Air Force | L3 (W1S5): am-39 x1 c1=pylon ; fr_meteor x1 c1=pylon ; fr_mica-em x1 c1=pylon ; fr_mica-ng-em x1 c1=pylon ; fr_samp_t25 x3 c1=pylon rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM; fr_scalp-eg x1 c1=pylon  / R3 (W1S6): am-39 x1 c1=pylon ; fr_meteor x1 c1=pylon ; fr_mica-em x1 c1=pylon ; fr_mica-ng-em x1 c1=pylon ; fr_samp_t25 x3 c1=pylon rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM; fr_scalp-eg x1 c1=pylon  |
| exp_rafale_m, fr_rafale_m | French Air Force | L3 (W1S5): fr_mica-em x1 c1=pylon ; fr_samp_t25 x3 c1=rack rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM / R3 (W1S6): fr_mica-em x1 c1=pylon ; fr_samp_t25 x3 c1=rack rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM |
| exp_rafale_m_l | French Air Force | L3 (W1S5): fr_meteor x1 c1=pylon ; fr_mica-em x1 c1=pylon ; fr_mica-ng-em x1 c1=pylon ; fr_samp_t25 x3 c1=pylon rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM / R3 (W1S6): fr_meteor x1 c1=pylon ; fr_mica-em x1 c1=pylon ; fr_mica-ng-em x1 c1=pylon ; fr_samp_t25 x3 c1=pylon rack:AASM; sbu-38 x3 c1=- rack:AASM; sbu-54 x3 c1=- rack:AASM; sbu-64 x3 c1=- rack:AASM |
| fr_f1a | Base Game | C (W1S4): fr_tank_1170_f1 x1 c1=pylon ; fr_samp_t21 x4 c1=pylon rack:4BR; fr_samp_t25 x4 c1=pylon rack:4BR |
| fr_f1c, fr_f1e | Base Game | C (W1S4): fr_tank_1170_f1 x1 c1=pylon ; am-39 x1 c1=pylon ; fr_samp_t21 x4 c1=pylon rack:4BR; fr_samp_t25 x4 c1=pylon rack:4BR |
| fr_mirage_iii | Base Game | L1 (W1S2): mk-82 x3 c1=TER TER; fr_tank_1170_f1 x1 c1=pylon  / C (W1S3): mk-82 x3 c1=TER TER; fr_tank_1170_f1 x1 c1=pylon ; r-530 x1 c1=pylon  / R1 (W1S4): mk-82 x3 c1=TER TER; fr_tank_1170_f1 x1 c1=pylon  |
| gre_f-4e | Euromod-Hellenic Navy | L4 (W1S3): agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Left; gbu-10 x1 c1=pylon ; mk-82 x3 c1=pylon TER / C2 (W1S5): mk-82 x6 c1=MER MER,TER / R4 (W1S4): agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Right; gbu-10 x1 c1=pylon ; mk-82 x3 c1=pylon TER |
| iaf_f-4e_kurnass | Base Game | L6 (W1S6): is_gabriel_3as x1 c1=pylon ; agm-45 x1 c1=pylon ; mk-82 x6 c1=pylon MER,TER; walleye-2 x1 c1=pylon  / L4 (W1S5): agm-78 x1 c1=pylon ; mk-82 x3 c1=pylon TER; bme-330 x3 c1=pylon TER / R4 (W1S7): agm-78 x1 c1=pylon ; mk-82 x3 c1=pylon TER; bme-330 x3 c1=pylon TER / R6 (W1S8): is_gabriel_3as x1 c1=pylon ; agm-45 x1 c1=pylon ; mk-82 x6 c1=pylon MER,TER; walleye-2 x1 c1=pylon  |
| idf_a-4h | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-45 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon ; usn_walleye x1 c1=pylon  / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=TER MER,TER; mk-83 x3 c1=TER TER / R1 (W1S4): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-45 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon ; usn_walleye x1 c1=pylon  |
| idn_a-4e | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=TER MER,TER; mk-83 x3 c1=TER TER / R1 (W1S4): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  |
| iriaf_f-4d | Base Game | L4 (W1S3): bl-755 x2 c1=pylon TER; gbu-2 x1 c1=pylon ; m-117 x2 c1=pylon TER; agm-45 x1 c1=pylon  / C2 (W1S5): m-117 x4 c1=MER MER,TER / R4 (W1S4): bl-755 x2 c1=pylon TER; gbu-2 x1 c1=pylon ; m-117 x2 c1=pylon TER; agm-45 x1 c1=pylon  |
| iriaf_f-4e | Base Game | L6 (W1S15): iriaf_tank_370_f-4e x1 c1=pylon ; usaf_tank_370_f-4e x1 c1=pylon ; bl-755 x2 c1=TER TER; agm-45 x1 c1=pylon  / L4 (W1S3): bl-755 x2 c1=pylon TER; gbu-2 x1 c1=pylon ; agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Left; agm-78 x1 c1=pylon ; mk-82 x3 c1=pylon TER / C2 (W1S5): mk-82 x6 c1=MER MER,TER / R4 (W1S4): bl-755 x2 c1=pylon TER; gbu-2 x1 c1=pylon ; agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Right; agm-78 x1 c1=pylon ; mk-82 x3 c1=pylon TER / R6 (W1S16): iriaf_tank_370_f-4e x1 c1=pylon ; usaf_tank_370_f-4e x1 c1=pylon ; bl-755 x2 c1=TER TER; agm-45 x1 c1=pylon  |
| jasdf_f-1 | Base Game | L2 (W1S2): usn_lau-3a x1 c1=pylon ; aim-9 x1 c1=pylon ; m-117 x1 c1=pylon ; mk-82 x2 c1=pylon rack:Mk82_Wing / L1 (W1S3): jasdf_tank_830_f-1 x1 c1=pylon ; asm-1 x1 c1=pylon ; cbu-24 x1 c1=pylon ; m-117 x1 c1=pylon ; mk-82 x2 c1=pylon rack:Mk82_Wing / C (W1S4): jasdf_tank_830_f-1 x1 c1=pylon ; cbu-24 x1 c1=pylon ; m-117 x1 c1=pylon ; mk-82 x4 c1=pylon rack:Mk82_Center / R1 (W1S5): jasdf_tank_830_f-1 x1 c1=pylon ; asm-1 x1 c1=pylon ; cbu-24 x1 c1=pylon ; m-117 x1 c1=pylon ; mk-82 x2 c1=pylon rack:Mk82_Wing / R2 (W1S6): usn_lau-3a x1 c1=pylon ; aim-9 x1 c1=pylon ; m-117 x1 c1=pylon ; mk-82 x2 c1=pylon rack:Mk82_Wing |
| jmsdf_sh-60k | Euromod-(Japan)JMSDF Modern navy | L2 (W1S12): agm-114 x2 c1=- TER / L3 (W1S10): agm-114 x2 c1=- TER / R2 (W1S13): agm-114 x2 c1=- TER / R3 (W1S11): agm-114 x2 c1=- TER |
| mm_av-8b_plus | Italian Navy mod | L2 (W1S25): usn_lau-10a x2 c1=- TER; usmc_tank_230_av-8b x1 c1=pylon ; gbu-12 x2 c1=pylon TER; mk-82 x2 c1=pylon TER; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; agm-122 x1 c1=pylon ; aim-9 x1 c1=pylon ; gbu-16 x1 c1=pylon  / L1 (W1S5): mk-82 x3 c1=pylon TER; mk-83 x3 c1=pylon TER; bme-330 x3 c1=pylon TER; usmc_tank_230_av-8b x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; gbu-16 x1 c1=pylon  / R1 (W1S6): mk-82 x3 c1=pylon TER; mk-83 x3 c1=pylon TER; bme-330 x3 c1=pylon TER; usaf_aaq-28_litening x1 c1=pylon ; usmc_tank_230_av-8b x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; gbu-16 x1 c1=pylon  / R2 (W1S4): gbu-12 x2 c1=pylon TER; mk-82 x2 c1=pylon TER; usn_lau-10a x2 c1=- TER; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; agm-122 x1 c1=pylon ; aim-9 x1 c1=pylon ; gbu-16 x1 c1=pylon ; usmc_tank_230_av-8b x1 c1=pylon  |
| mr_viggen_aj37 | Swedish Armed Forces | L2 (W1S2): mr_viggen_akan55 x1 c1=pylon ; mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_rb04e x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  / L1 (W1S3): mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_rb05a x1 c1=pylon ; mr_viggen_rb24j x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  / R1 (W1S4): mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_rb05a x1 c1=pylon ; mr_viggen_rb24j x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  / R2 (W1S5): mr_viggen_akan55 x1 c1=pylon ; mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_rb04e x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  |
| mr_viggen_ajs37 | Swedish Armed Forces | L2 (W1S2): mr_viggen_akan55 x1 c1=pylon ; mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_bk90 x1 c1=pylon ; mr_viggen_rb04e x1 c1=pylon ; mr_viggen_rb15f x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  / L1 (W1S3): mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_bk90 x1 c1=pylon ; mr_viggen_rb05a x1 c1=pylon ; mr_viggen_rb24j x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  / R1 (W1S4): mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_bk90 x1 c1=pylon ; mr_viggen_rb05a x1 c1=pylon ; mr_viggen_rb24j x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  / R2 (W1S5): mr_viggen_akan55 x1 c1=pylon ; mr_viggen_m70_pod x1 c1=pylon ; mr_viggen_m71 x4 c1=pylon rack:mr_viggen_m71_rack4; mr_viggen_bk90 x1 c1=pylon ; mr_viggen_rb04e x1 c1=pylon ; mr_viggen_rb15f x1 c1=pylon ; mr_viggen_rb75t x1 c1=pylon  |
| plaaf_h-6j, plaaf_h-6k_late, plaaf_h-6n | PLAAF Aircraft Pack | L3 (W1S5): ls-6-250 x6 c1=- MER; type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-88 x1 c1=pylon  / L2 (W1S3): ls-6-250 x6 c1=- MER; ls-6-500 x4 c1=- MER; type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; kd-88 x1 c1=pylon ; yj-12 x1 c1=pylon ; yj-21 x1 c1=pylon  / L1 (W1S1): ls-6-250 x6 c1=- MER; ls-6-500 x4 c1=- MER; type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; yj-12 x1 c1=pylon ; yj-21 x1 c1=pylon  / R1 (W1S2): ls-6-250 x6 c1=- MER; ls-6-500 x4 c1=- MER; type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; yj-12 x1 c1=pylon ; yj-21 x1 c1=pylon  / R2 (W1S4): ls-6-250 x6 c1=- MER; ls-6-500 x4 c1=- MER; type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; kd-88 x1 c1=pylon ; yj-12 x1 c1=pylon ; yj-21 x1 c1=pylon  / R3 (W1S6): ls-6-250 x6 c1=- MER; type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-88 x1 c1=pylon  |
| plaaf_h-6k_early | PLAAF Aircraft Pack | L3 (W1S5): type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-88 x1 c1=pylon  / L2 (W1S3): type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; kd-88 x1 c1=pylon ; yj-12 x1 c1=pylon  / L1 (W1S1): type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; yj-12 x1 c1=pylon  / R1 (W1S2): type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; yj-12 x1 c1=pylon  / R2 (W1S4): type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-63 x1 c1=pylon ; kd-88 x1 c1=pylon ; yj-12 x1 c1=pylon  / R3 (W1S6): type-3-250 x6 c1=MER MER,TER; cj-20 x1 c1=pylon ; kd-88 x1 c1=pylon  |
| plaaf_j-10a | PLAAF Aircraft Pack | L4 (W1S3): plaaf_hf-14 x1 c1=pylon ; plaaf_hf-6 x1 c1=pylon ; type-3-250 x2 c1=pylon rack:plaaf_j-10_bombx2_pyl; type-3-500 x1 c1=pylon ; gb-250 x1 c1=pylon ; kd-88 x1 c1=pylon ; ls-6-250 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x2 c1=pylon rack:PL-12x2; pl-8 x1 c1=pylon ; yj-91 x1 c1=pylon  / C (W1S7): type-3-250 x2 c1=pylon rack:plaaf_j-10_bombx2_pyl; plaaf_800l_fueltank_j-10 x1 c1=pylon ; type-3-500 x1 c1=pylon  / R4 (W1S4): plaaf_hf-14 x1 c1=pylon ; plaaf_hf-6 x1 c1=pylon ; type-3-250 x2 c1=pylon rack:plaaf_j-10_bombx2_pyl; type-3-500 x1 c1=pylon ; gb-250 x1 c1=pylon ; kd-88 x1 c1=pylon ; ls-6-250 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x2 c1=pylon rack:PL-12x2; pl-8 x1 c1=pylon ; yj-91 x1 c1=pylon  |
| plaaf_j-10c | PLAAF Aircraft Pack | L4 (W1S3): plaaf_hf-14 x1 c1=pylon ; plaaf_hf-6 x1 c1=pylon ; type-3-250 x2 c1=pylon rack:plaaf_j-10_bombx2_pyl; plaaf_j-10c_gb-3_3 x1 c1=pylon ; type-3-500 x1 c1=pylon ; gb-500 x1 c1=pylon ; kd-88 x1 c1=pylon ; ls-6-250 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-15 x2 c1=pylon rack:PL-15x2; yj-91 x1 c1=pylon  / C (W1S7): type-3-250 x2 c1=pylon rack:plaaf_j-10_bombx2_pyl; plaaf_800l_fueltank_j-10 x1 c1=pylon ; type-3-500 x1 c1=pylon  / R4 (W1S4): plaaf_hf-14 x1 c1=pylon ; plaaf_hf-6 x1 c1=pylon ; type-3-250 x2 c1=pylon rack:plaaf_j-10_bombx2_pyl; plaaf_j-10c_gb-3_3 x1 c1=pylon ; type-3-500 x1 c1=pylon ; gb-500 x1 c1=pylon ; kd-88 x1 c1=pylon ; ls-6-250 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-15 x2 c1=pylon rack:PL-15x2; yj-91 x1 c1=pylon  |
| plaaf_j-11 | PLAAF Aircraft Pack | L4 (W1S6): fab-100 x6 c1=rack TER,rack:FAB-500CH,rack:mbd_pyl_ofab-100; wp_b8m-1 x2 c1=- rack:S-8; aa-10 x1 c1=pylon ; fab-500 x2 c1=rack rack:FAB-500CH / L3 (W1S4): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; fab-500 x1 c1=pylon  / L1 (W1S1): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; fab-500 x1 c1=pylon  / L2 (W1S2): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; fab-500 x1 c1=pylon  / R1 (W1S3): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; fab-500 x1 c1=pylon  / R2 (W1S5): fab-100 x6 c1=rack TER,rack:FAB-500CH,rack:mbd_pyl_ofab-100; wp_b8m-1 x2 c1=- rack:S-8; aa-10 x1 c1=pylon ; fab-500 x2 c1=rack rack:FAB-500CH |
| plaaf_j-11a | PLAAF Aircraft Pack | L4 (W1S6): fab-100 x6 c1=pylon TER,rack:FAB-500CH,rack:mbd_pyl_ofab-100; wp_b8m-1 x2 c1=- rack:S-8; aa-10 x1 c1=pylon ; aa-12 x1 c1=pylon ; fab-500 x2 c1=pylon rack:FAB-500CH / L3 (W1S4): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; aa-12 x1 c1=pylon ; fab-500 x1 c1=pylon  / L1 (W1S1): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; aa-12 x1 c1=pylon ; fab-500 x1 c1=pylon  / L2 (W1S2): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; aa-12 x1 c1=pylon ; fab-500 x1 c1=pylon  / R1 (W1S3): fab-100 x6 c1=pylon rack:mbd_pyl_ofab-100; aa-10 x1 c1=pylon ; aa-12 x1 c1=pylon ; fab-500 x1 c1=pylon  / R2 (W1S5): fab-100 x6 c1=pylon TER,rack:FAB-500CH,rack:mbd_pyl_ofab-100; wp_b8m-1 x2 c1=- rack:S-8; aa-10 x1 c1=pylon ; aa-12 x1 c1=pylon ; fab-500 x2 c1=pylon rack:FAB-500CH |
| plaaf_j-11b, plaaf_j-11bh | PLAAF Aircraft Pack | L4 (W1S6): wp_b8m-1 x2 c1=- rack:S-8; plaaf_500-ⅲ x2 c1=rack rack:500-3CH; pl-12 x1 c1=pylon  / R2 (W1S5): wp_b8m-1 x2 c1=- rack:S-8; plaaf_500-ⅲ x2 c1=rack rack:500-3CH; pl-12 x1 c1=pylon  |
| plaaf_j-11bg, plaaf_j-11bgh | PLAAF Aircraft Pack | L4 (W1S6): wp_b8m-1 x2 c1=- rack:S-8; plaaf_500-ⅲ x2 c1=pylon rack:500-3CH; ls-6-500 x2 c1=- rack:LS-6CH; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon  / R2 (W1S5): plaaf_rkl-700a x1 c1=pylon ; wp_b8m-1 x2 c1=- rack:S-8; plaaf_500-ⅲ x2 c1=pylon rack:500-3CH; ls-6-500 x2 c1=- rack:LS-6CH; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon  |
| plaaf_j-16 | PLAAF Aircraft Pack | L3 (W1S5): plaaf_hf-20_hs-90 x2 c1=- rack:HF-20; plaaf_hf-20 x2 c1=- rack:HF-20; type-3-250 x6 c1=MER MER,TER; akf-98 x1 c1=pylon ; kd-88 x1 c1=pylon ; kh-29 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; pl-17 x1 c1=pylon ; yj-91 x1 c1=pylon ; yj-98 x1 c1=pylon ; yj-83 x1 c1=pylon  / L2 (W1S7): type-3-250 x6 c1=pylon MER,TER; gb-250 x3 c1=pylon TER; gb-3 x3 c1=- TER; akf-98 x1 c1=pylon ; gb-1000 x1 c1=pylon ; kab-1500 x1 c1=pylon ; kd-88 x1 c1=pylon ; kh-29 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; pl-17 x1 c1=pylon ; yj-91 x1 c1=pylon ; yj-98 x1 c1=pylon ; yj-15 x1 c1=pylon ; yj-83 x1 c1=pylon  / C1 (W1S11): plaaf_4xgj x1 c1=pylon ; type-3-250 x6 c1=pylon MER,TER; gb-500 x1 c1=pylon ; kab-1500 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon  / C2 (W1S12): plaaf_4xgj x1 c1=pylon ; type-3-250 x6 c1=pylon MER,TER; gb-500 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon  / R2 (W1S8): type-3-250 x6 c1=pylon MER,TER; gb-250 x3 c1=pylon TER; gb-3 x3 c1=- TER; akf-98 x1 c1=pylon ; gb-1000 x1 c1=pylon ; kab-1500 x1 c1=pylon ; kd-88 x1 c1=pylon ; kh-29 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; pl-17 x1 c1=pylon ; yj-91 x1 c1=pylon ; yj-98 x1 c1=pylon ; yj-15 x1 c1=pylon ; yj-83 x1 c1=pylon  / R3 (W1S6): plaaf_hf-20_hs-90 x2 c1=- rack:HF-20; plaaf_hf-20 x2 c1=- rack:HF-20; type-3-250 x6 c1=MER MER,TER; akf-98 x1 c1=pylon ; kd-88 x1 c1=pylon ; kh-29 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; pl-17 x1 c1=pylon ; yj-91 x1 c1=pylon ; yj-98 x1 c1=pylon ; yj-83 x1 c1=pylon  |
| plaaf_j-8b, plaaf_j-8e | PLAAF Aircraft Pack | C (W1S7): type-3-250 x6 c1=MER MER,TER; plaaf_1400l_fueltank x1 c1=pylon  |
| plaaf_j-8f | PLAAF Aircraft Pack | C (W1S7): type-3-250 x6 c1=MER MER,TER; plaaf_1400l_fueltank_new x1 c1=pylon ; ls-6-500 x1 c1=pylon  |
| plan_j-15t | PLAN Pack | L2 (W1S7): type-3-250 x6 c1=pylon MER,TER; gb-250 x3 c1=pylon TER; gb-3 x3 c1=- TER; akf-98 x1 c1=pylon ; gb-1000 x1 c1=pylon ; kd-88 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; pl-17 x1 c1=pylon ; yj-91 x1 c1=pylon ; yj-98 x1 c1=pylon ; yj-15 x1 c1=pylon ; yj-83 x1 c1=pylon  / C1 (W1S11): plaaf_4xgj x1 c1=pylon ; type-3-250 x6 c1=pylon MER,TER; akf-98 x1 c1=pylon ; gb-500 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; yj-98 x1 c1=pylon  / C2 (W1S12): plaaf_4xgj x1 c1=pylon ; type-3-250 x6 c1=pylon MER,TER; akf-98 x1 c1=pylon ; gb-500 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; yj-98 x1 c1=pylon  / R2 (W1S8): type-3-250 x6 c1=pylon MER,TER; gb-250 x3 c1=pylon TER; gb-3 x3 c1=- TER; akf-98 x1 c1=pylon ; gb-1000 x1 c1=pylon ; kd-88 x1 c1=pylon ; ls-6-500 x1 c1=pylon ; pl-12 x1 c1=pylon ; pl-15 x1 c1=pylon ; pl-17 x1 c1=pylon ; yj-91 x1 c1=pylon ; yj-98 x1 c1=pylon ; yj-15 x1 c1=pylon ; yj-83 x1 c1=pylon  |
| plan_sh-5 | Base Game | L2 (W3S2): type-3-250 x6 c1=MER MER,TER; yj-1 x1 c1=pylon  / L1 (W3S1): a-244 x3 c1=- MER / R1 (W3S3): a-244 x3 c1=- MER / R2 (W3S4): type-3-250 x6 c1=MER MER,TER; yj-1 x1 c1=pylon  |
| plan_z-20f | PLAN Pack | L2 (W1S7): yj-9 x2 c1=- TER / R2 (W1S8): yj-9 x2 c1=- TER |
| raaf_f-111c | Base Game | L2 (W2S3): mk-82 x6 c1=pylon MER,TER; gbu-15 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; mk-84 x1 c1=pylon  / R2 (W2S4): mk-82 x6 c1=pylon MER,TER; gbu-15 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; mk-84 x1 c1=pylon  |
| raaf_f-111c_aup | Euromod - Modern Royal Australian Navy Mod | L2 (W2S3): mk-82 x6 c1=pylon MER,TER; agm-142 x1 c1=pylon ; gbu-15 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-24 x1 c1=pylon ; mk-84 x1 c1=pylon  / R2 (W2S4): mk-82 x6 c1=pylon MER,TER; agm-142 x1 c1=pylon ; gbu-15 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-24 x1 c1=pylon ; mk-84 x1 c1=pylon  |
| raaf_fa-18a | Euromod - Modern Royal Australian Navy Mod | L3 (W1S3): usn_lau-10a x2 c1=- rack:TwinMk83; aim-132 x2 c1=- rack:AIM9Twin; aim-120 x2 c1=pylon rack:AIM9Twin; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-16 x2 c1=pylon rack:TwinMk83; mk-82 x2 c1=pylon rack:TwinMk82; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / L2 (W1S1): usn_fa-18_tank_330 x1 c1=pylon ; aim-120 x2 c1=- rack:AIM9Twin; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / C (W1S5): usn_fa-18_tank_330 x1 c1=pylon ; mk-82 x2 c1=pylon rack:TwinMk82 / R2 (W1S2): usn_fa-18_tank_330 x1 c1=pylon ; aim-120 x2 c1=- rack:AIM9Twin; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / R3 (W1S4): usn_lau-10a x2 c1=- rack:TwinMk83; aim-132 x2 c1=- rack:AIM9Twin; aim-120 x2 c1=pylon rack:AIM9Twin; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-16 x2 c1=pylon rack:TwinMk83; mk-82 x2 c1=pylon rack:TwinMk82; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  |
| raaf_fa-18a_2011 | Euromod - Modern Royal Australian Navy Mod | L3 (W1S3): usn_lau-10a x2 c1=- rack:TwinMk83; aim-132 x2 c1=- rack:AIM9Twin; aim-120 x2 c1=pylon rack:AIM9Twin; agm-158 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-16 x2 c1=pylon rack:TwinMk83; gbu-31 x1 c1=pylon ; gbu-32 x2 c1=- rack:TwinMk83; mk-82 x2 c1=pylon rack:TwinMk82; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / L2 (W1S1): usn_fa-18_tank_330 x1 c1=pylon ; aim-120 x2 c1=- rack:AIM9Twin; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-31 x1 c1=pylon ; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / C (W1S5): usn_fa-18_tank_330 x1 c1=pylon ; mk-82 x2 c1=pylon rack:TwinMk82 / R2 (W1S2): usn_fa-18_tank_330 x1 c1=pylon ; aim-120 x2 c1=- rack:AIM9Twin; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-31 x1 c1=pylon ; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / R3 (W1S4): usn_lau-10a x2 c1=- rack:TwinMk83; aim-132 x2 c1=- rack:AIM9Twin; aim-120 x2 c1=pylon rack:AIM9Twin; agm-158 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-10 x1 c1=pylon ; gbu-16 x2 c1=pylon rack:TwinMk83; gbu-31 x1 c1=pylon ; gbu-32 x2 c1=- rack:TwinMk83; mk-82 x2 c1=pylon rack:TwinMk82; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  |
| ran_a-4au_new | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-7 x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-82 x3 c1=pylon TER / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-82 x6 c1=MER MER / R1 (W1S4): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-7 x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-82 x3 c1=pylon TER |
| ran_a-4g | Base Game | L1 (W1S2): usn_lau-10a x1 c1=pylon ; mk-82 x3 c1=pylon TER; usn_tank_300_a-6 x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-83 x1 c1=pylon  / C (W1S3): mk-82 x6 c1=pylon MER,TER; usn_tank_300_a-6_c x1 c1=pylon ; usn_tank_300_a-6 x1 c1=pylon ; mk-83 x1 c1=pylon  / R1 (W1S4): usn_lau-10a x1 c1=pylon ; mk-82 x3 c1=pylon TER; usn_tank_300_a-6 x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-83 x1 c1=pylon  |
| ran_a-4g_new | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): rnzaf_lau-5003 x1 c1=pylon ; usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=pylon MER; mk-83 x1 c1=pylon  / R1 (W1S4): rnzaf_lau-5003 x1 c1=pylon ; usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  |
| ran_mh-60r | Euromod - Modern Royal Australian Navy Mod | L2 (W1S12): agm-114 x2 c1=- TER / L3 (W1S10): agm-114 x2 c1=- TER / R2 (W1S13): agm-114 x2 c1=- TER / R3 (W1S11): agm-114 x2 c1=- TER |
| rcaf_cf-18 | Canadian Armed Forces | L4 (W1S2): mk-83 x2 c1=pylon rack:BRU_Mk83; gbu-24 x1 c1=pylon ; agm-123 x1 c1=pylon ; aim-9 x2 c1=- rack:AIM9Twin; aim-7 x1 c1=pylon ; bl-755 x1 c1=pylon ; agm-45 x1 c1=pylon ; agm-65 x1 c1=pylon ; mk-82 x6 c1=pylon MER,TER / L5 (W1S4): bl-755 x1 c1=pylon ; mk-82 x3 c1=pylon TER / L2 (W1S6): rcn_pod_crv7_ap x1 c1=pylon ; rcaf_cf-18_tank_1820 x1 c1=pylon ; mk-83 x2 c1=pylon rack:BRU_Mk83; gbu-24 x1 c1=pylon ; aim-7 x1 c1=pylon ; agm-65 x1 c1=pylon ; gbu-12 x2 c1=pylon rack:BRU_GBU12 / C1 (W1S9): rcaf_cf-18_tank_1820 x1 c1=pylon ; bl-755 x2 c1=MER MER,rack:BRU_CRV7; mk-82 x6 c1=MER MER,TER / C2 (W1S10): mk-82 x3 c1=MER MER,TER / R2 (W1S5): rcn_pod_crv7_ap x1 c1=pylon ; rcaf_cf-18_tank_1820 x1 c1=pylon ; mk-83 x2 c1=pylon rack:BRU_Mk83; gbu-24 x1 c1=pylon ; aim-7 x1 c1=pylon ; agm-65 x1 c1=pylon  / R4 (W1S1): mk-83 x2 c1=pylon rack:BRU_Mk83; gbu-24 x1 c1=pylon ; agm-123 x1 c1=pylon ; aim-9 x2 c1=- rack:AIM9Twin; aim-7 x1 c1=pylon ; bl-755 x1 c1=pylon ; agm-45 x1 c1=pylon ; agm-65 x1 c1=pylon ; mk-82 x6 c1=pylon MER,TER / R5 (W1S3): bl-755 x1 c1=pylon ; mk-82 x3 c1=pylon TER |
| rcaf_cp-140_late | Canadian Armed Forces | L5 (W2S6): mk-83 x1 c1=pylon ; gbu-12 x3 c1=pylon TER; agm-123 x1 c1=TER TER; agm-65 x1 c1=pylon ; mk-54:airdepthcharge x1 c1=pylon  / L6 (W2S8): agm-123 x1 c1=TER TER / L3 (W2S10): mk-83 x1 c1=TER TER; gbu-12 x3 c1=pylon TER; gbu-24 x1 c1=pylon ; agm-65 x1 c1=pylon ; mk-54:airdepthcharge x1 c1=pylon  / L4 (W2S12): mk-83 x1 c1=TER TER / L1 (W2S14): rcn_pod_crv7_ap x1 c1=TER TER; rcn_pod_crv7_he x1 c1=TER TER; mk-83 x1 c1=pylon ; gbu-12 x3 c1=pylon TER; gbu-24 x1 c1=pylon ; agm-65 x1 c1=pylon ; mk-54:airdepthcharge x1 c1=pylon  / L2 (W2S16): rcn_pod_crv7_ap x1 c1=TER TER / R1 (W2S13): rcn_pod_crv7_ap x1 c1=TER TER; rcn_pod_crv7_he x1 c1=TER TER; mk-83 x1 c1=pylon ; gbu-12 x3 c1=pylon TER; gbu-24 x1 c1=pylon ; agm-65 x1 c1=pylon ; mk-54:airdepthcharge x1 c1=pylon  / R2 (W2S15): rcn_pod_crv7_ap x1 c1=TER TER / R3 (W2S9): mk-83 x1 c1=TER TER; gbu-12 x3 c1=pylon TER; gbu-24 x1 c1=pylon ; agm-65 x1 c1=pylon ; mk-54:airdepthcharge x1 c1=pylon  / R4 (W2S11): mk-83 x1 c1=TER TER / R5 (W2S5): mk-83 x1 c1=pylon ; gbu-12 x3 c1=pylon TER; agm-123 x1 c1=TER TER; agm-65 x1 c1=pylon ; mk-54:airdepthcharge x1 c1=pylon  / R6 (W2S7): agm-123 x1 c1=TER TER |
| rcaf_ep-140b | Canadian Armed Forces | L3 (W2S10): usn_alq-99 x1 c1=pylon ; bl-755 x3 c1=TER TER; agm-45 x1 c1=pylon  / L1 (W2S14): usn_alq-99 x1 c1=pylon ; rcn_pod_crv7_he x1 c1=TER TER; bl-755 x3 c1=TER TER; agm-45 x1 c1=pylon  / L2 (W2S16): rcn_pod_crv7_ap x1 c1=TER TER / R1 (W2S13): usn_alq-99 x1 c1=pylon ; rcn_pod_crv7_he x1 c1=TER TER; bl-755 x3 c1=TER TER; agm-45 x1 c1=pylon  / R2 (W2S15): rcn_pod_crv7_ap x1 c1=TER TER / R3 (W2S9): usn_alq-99 x1 c1=pylon ; bl-755 x3 c1=TER TER; agm-45 x1 c1=pylon  |
| rnzaf_a-4_kahu | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): rnzaf_lau-5003 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-9 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-82 x3 c1=pylon TER / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=pylon MER; mk-83 x1 c1=pylon  / R1 (W1S4): rnzaf_lau-5003 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-9 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-82 x3 c1=pylon TER |
| rnzaf_a-4gk | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): rnzaf_lau-5003 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=pylon MER; mk-83 x1 c1=pylon  / R1 (W1S4): rnzaf_lau-5003 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  |
| rnzaf_a-4k | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): usn_lau-3a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  / C (W1S3): usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=pylon MER; mk-83 x1 c1=pylon  / R1 (W1S4): usn_lau-3a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon  |
| rok_f4e | Euromod-South Korea Navy | L4 (W1S3): bl-755 x2 c1=pylon TER; agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Left; gbu-10 x1 c1=pylon ; mk-82 x3 c1=pylon TER / C2 (W1S5): mk-82 x6 c1=MER MER,TER / R4 (W1S4): bl-755 x2 c1=pylon TER; agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Right; gbu-10 x1 c1=pylon ; mk-82 x3 c1=pylon TER |
| rok_f5e | Euromod-South Korea Navy | C (W1S7): usaf_tank_370_f-5 x1 c1=pylon ; mk-82 x5 c1=MER MER |
| rok_mh60 | Euromod-South Korea Navy | L2 (W1S12): agm-114 x2 c1=- TER; agm-119 x1 c1=pylon  / L3 (W1S10): agm-114 x2 c1=- TER / R2 (W1S13): agm-114 x2 c1=- TER / R3 (W1S11): agm-114 x2 c1=- TER |
| spa_av-8b_plus | Spanish Navy Mod (Modern) | L2 (W1S2): spa_av-8b_tank_left x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; aim-9 x1 c1=pylon ; gbu-12 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon ; bme-330 x1 c1=pylon  / L1 (W1S3): spa_av-8b_tank_left x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; gbu-12 x2 c1=pylon TER; mk-82 x3 c1=pylon TER; mk-83 x2 c1=pylon TER; bme-330 x2 c1=pylon TER / R1 (W1S5): spa_av-8b_tank_right x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; gbu-12 x2 c1=pylon TER; mk-82 x3 c1=pylon TER; mk-83 x2 c1=pylon TER; bme-330 x2 c1=pylon TER / R2 (W1S6): spa_av-8b_tank_right x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; aim-9 x1 c1=pylon ; gbu-12 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-83 x1 c1=pylon ; bme-330 x1 c1=pylon  |
| spa_f-18a | Spanish Navy Mod (Modern) | L3 (W1S3): br-500 x2 c1=pylon rack:BRU-33; aim-120 x1 c1=pylon ; bme-330 x2 c1=pylon rack:BRU-33Racimo; aim-9 x2 c1=pylon rack:LAU115; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-16 x1 c1=pylon  / L2 (W1S5): spa_f-18a_fueltank x1 c1=pylon ; br-500 x2 c1=pylon rack:BRU-33; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-84 x1 c1=pylon  / R2 (W1S6): spa_f-18a_fueltank x1 c1=pylon ; br-500 x2 c1=pylon rack:BRU-33; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-84 x1 c1=pylon  / R3 (W1S4): br-500 x2 c1=pylon rack:BRU-33; aim-120 x1 c1=pylon ; bme-330 x2 c1=pylon rack:BRU-33Racimo; aim-9 x2 c1=pylon rack:LAU115; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon  |
| spa_f-18m | Spanish Navy Mod (Modern) | L3 (W1S3): br-500 x2 c1=pylon rack:BRU-33; aim-120 x1 c1=pylon ; bme-330 x2 c1=pylon rack:BRU-33Racimo; aim-9 x2 c1=pylon rack:LAU115; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; gbu-16 x1 c1=pylon  / L2 (W1S5): spa_f-18a_fueltank x1 c1=pylon ; br-500 x2 c1=pylon rack:BRU-33; agm-65 x1 c1=pylon ; kepd-350 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-84 x1 c1=pylon  / R2 (W1S6): spa_f-18a_fueltank x1 c1=pylon ; br-500 x2 c1=pylon rack:BRU-33; agm-65 x1 c1=pylon ; kepd-350 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon ; mk-84 x1 c1=pylon  / R3 (W1S4): br-500 x2 c1=pylon rack:BRU-33; aim-120 x1 c1=pylon ; bme-330 x2 c1=pylon rack:BRU-33Racimo; aim-9 x2 c1=pylon rack:LAU115; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-16 x1 c1=pylon  |
| spa_f-4c | Spanish Navy Mod (Cold War) | L4 (W1S3): usn_lau-3a x3 c1=- TER; br-250 x3 c1=pylon TER; br-500 x2 c1=pylon TER; bme-330 x3 c1=pylon TER / C2 (W1S5): br-250 x6 c1=MER MER,TER / R4 (W1S4): usn_lau-3a x3 c1=- TER; br-250 x3 c1=pylon TER; br-500 x2 c1=pylon TER; bme-330 x3 c1=pylon TER |
| spa_f1c | Spanish Navy Mod (Cold War) | C (W1S4): fr_tank_1170_f1 x1 c1=pylon ; br-250 x4 c1=pylon rack:4BR250; br-500 x1 c1=pylon ; bme-330 x4 c1=pylon rack:4BRRacimo |
| spa_f1e | Spanish Navy Mod (Cold War) | C (W1S4): fr_tank_1170_f1 x1 c1=pylon ; br-250 x4 c1=pylon rack:4BR250; br-500 x2 c1=pylon rack:2BR500; bme-330 x4 c1=pylon rack:4BRRacimo |
| spa_mirage_iii | Spanish Navy Mod (Cold War) | L1 (W1S2): mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; spa_miii_fueltank_1300 x1 c1=pylon ; bme-330 x1 c1=pylon ; br-125 x1 c1=pylon ; br-250 x1 c1=pylon  / C (W1S3): mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; spa_miii_fueltank_1300 x1 c1=pylon ; br-250 x2 c1=pylon rack:BR250C; br-500 x1 c1=pylon ; r-530 x1 c1=pylon  / R1 (W1S4): mk-82 x3 c1=pylon TER; fr_tank_1170_f1 x1 c1=pylon ; spa_miii_fueltank_1300 x1 c1=pylon ; bme-330 x1 c1=pylon ; br-125 x1 c1=pylon ; br-250 x1 c1=pylon  |
| swe_a32a | Swedish Armed Forces | L5 (W1S5): swe_ls_bomb250 x2 c1=pylon rack:swe_lp_a_strike_3 / L4 (W1S4): swe_lp_rb04c x1 c1=pylon ; swe_lp_a_antishipheavy_3 x1 c1=pylon ; swe_lp_a_cas_3 x1 c1=pylon ; swe_lp_a_casr_3 x1 c1=pylon ; swe_ls_bomb100 x4 c1=pylon rack:swe_lp_a_strikelight100_3; swe_sb61 x4 c1=pylon rack:swe_lp_a_strikelight_3; swe_sb47 x1 c1=pylon  / L2 (W1S2): swe_ls_bomb250 x2 c1=pylon rack:swe_lp_a_strike_1; swe_ls_bomb500 x1 c1=pylon ; swe_ls_bomb600 x1 c1=pylon  / L1 (W1S1): swe_lp_a_antishipheavy_1 x1 c1=pylon ; swe_lp_a_cas_1 x1 c1=pylon ; swe_lp_a_casr_1 x1 c1=pylon ; swe_ls_bomb100 x4 c1=pylon rack:swe_lp_a_strikelight100_1; swe_sb61 x4 c1=pylon rack:swe_lp_a_strikelight_1; swe_sb47 x1 c1=pylon  |
| usaf_b-52d | Base Game | L1 (W2S1): m-117 x4 c1=MER MER,TER; mk-82 x6 c1=MER MER,TER / L2 (W2S2): m-117 x4 c1=MER MER,TER; mk-82 x6 c1=MER MER,TER / R1 (W2S3): m-117 x4 c1=MER MER,TER; mk-82 x6 c1=MER MER,TER / R2 (W2S4): m-117 x4 c1=MER MER,TER; mk-82 x6 c1=MER MER,TER |
| usaf_b-52g | Base Game | L1 (W2S1): agm-84 x6 c1=- rack:AGM84_Pylon; agm-86 x6 c1=- rack:AGM86_Pylon; m-117 x9 c1=pylon rack:M117_Pylon / R1 (W2S2): agm-84 x6 c1=- rack:AGM84_Pylon; agm-86 x6 c1=- rack:AGM86_Pylon; m-117 x9 c1=pylon rack:M117_Pylon |
| usaf_c-130 | Base Game | L1 (W1S1): mk-82 x6 c1=MER MER,TER / R1 (W1S2): mk-82 x6 c1=MER MER,TER |
| usaf_f-4d | Base Game | L4 (W1S3): cbu-24 x3 c1=pylon TER; gbu-2 x1 c1=pylon ; m-117 x2 c1=pylon TER; agm-78 x1 c1=pylon  / C2 (W1S5): m-117 x4 c1=MER MER,TER / R4 (W1S4): cbu-24 x3 c1=pylon TER; gbu-2 x1 c1=pylon ; m-117 x2 c1=pylon TER; agm-78 x1 c1=pylon  |
| usaf_f-4e | Base Game | L4 (W1S3): agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Left; gbu-10 x1 c1=pylon ; mk-82 x3 c1=pylon TER; bme-330 x2 c1=pylon TER / C2 (W1S5): mk-82 x6 c1=MER MER,TER / R4 (W1S4): agm-45 x1 c1=pylon ; agm-65 x2 c1=- rack:LAU-88_Right; gbu-10 x1 c1=pylon ; mk-82 x3 c1=pylon TER; bme-330 x2 c1=pylon TER |
| usaf_f-5e | Base Game | C (W1S7): usaf_tank_370_f-5 x1 c1=pylon ; mk-82 x5 c1=MER MER |
| usmc_av-8b+ | US Naval Aviation | L2 (W1S25): usmc_tank_230_av-8b x1 c1=pylon ; gbu-12 x2 c1=pylon TER; mk-82 x3 c1=pylon TER; usn_lau-10a x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; aim-9 x1 c1=pylon ; bme-330 x1 c1=pylon  / L1 (W1S5): gbu-12 x3 c1=pylon TER; mk-82 x3 c1=pylon TER; mk-83 x3 c1=pylon TER; usn_aaq-28_litening x1 c1=pylon ; usn_lau-10a x1 c1=pylon ; usmc_tank_230_av-8b x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; bme-330 x1 c1=pylon  / R1 (W1S6): gbu-12 x3 c1=pylon TER; mk-82 x3 c1=pylon TER; mk-83 x3 c1=pylon TER; usn_lau-10a x1 c1=pylon ; usmc_tank_230_av-8b x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; bme-330 x1 c1=pylon  / R2 (W1S4): gbu-12 x2 c1=pylon TER; mk-82 x3 c1=pylon TER; usn_lau-10a x1 c1=pylon ; agm-65 x1 c1=pylon ; aim-120 x1 c1=pylon ; aim-9 x1 c1=pylon ; bme-330 x1 c1=pylon ; usmc_tank_230_av-8b x1 c1=pylon  |
| usn_a-4e | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-12 x1 c1=pylon ; agm-45 x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=TER TER / C (W1S3): usn_lau-10a x3 c1=- TER; usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=TER MER,TER; mk-83 x3 c1=TER TER / R1 (W1S4): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-12 x1 c1=pylon ; agm-45 x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=TER TER |
| usn_a-4f | Skyhawk Emporium - A-4s "R" Us | L1 (W1S2): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-45 x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; usn_walleye x1 c1=pylon  / C (W1S3): usn_lau-10a x3 c1=- TER; usn_d-704 x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; mk-82 x6 c1=TER MER,TER; mk-83 x3 c1=TER TER / R1 (W1S4): usn_lau-10a x1 c1=pylon ; usn_tank_aero1d x1 c1=pylon ; agm-45 x1 c1=pylon ; aim-9 x1 c1=pylon ; mk-82 x3 c1=pylon TER; usn_walleye x1 c1=pylon  |
| usn_a-6e | Base Game | L2 (W1S1): usn_tank_300_a-6 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-24 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-123 x1 c1=pylon ; agm-45 x1 c1=pylon ; mk-82 x6 c1=pylon MER,TER; mk-83 x3 c1=pylon TER / L1 (W1S2): usn_tank_300_a-6 x1 c1=pylon ; gbu-24 x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-82 x4 c1=pylon MER,TER; mk-83 x2 c1=pylon TER; bme-330 x3 c1=pylon TER / R1 (W1S4): usn_tank_300_a-6 x1 c1=pylon ; gbu-24 x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-82 x4 c1=pylon MER,TER; mk-83 x2 c1=pylon TER; bme-330 x3 c1=pylon TER / R2 (W1S5): usn_tank_300_a-6 x1 c1=pylon ; agm-88 x1 c1=pylon ; gbu-24 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-123 x1 c1=pylon ; agm-45 x1 c1=pylon ; gbu-12 x1 c1=pylon ; mk-82 x6 c1=pylon MER,TER; mk-83 x3 c1=pylon TER |
| usn_a-7e | Base Game | L4 (W1S5): usn_lau-10a x2 c1=- TER; usn_tank_300_a-6 x1 c1=pylon ; mk-82 x3 c1=pylon TER; bme-330 x2 c1=pylon TER / L3 (W1S4): agm-45 x1 c1=pylon ; agm-88 x1 c1=pylon ; mk-82 x2 c1=pylon TER; bme-330 x1 c1=pylon ; walleye-2 x1 c1=pylon  / R3 (W1S7): agm-45 x1 c1=pylon ; agm-88 x1 c1=pylon ; mk-82 x2 c1=pylon TER; bme-330 x1 c1=pylon ; walleye-2 x1 c1=pylon  / R4 (W1S8): usn_pod_aww-9 x1 c1=pylon ; usn_lau-10a x2 c1=- TER; usn_tank_300_a-6 x1 c1=pylon ; mk-82 x3 c1=pylon TER; bme-330 x2 c1=pylon TER |
| usn_f-4j | Base Game | L7 (W1S1): bme-330 x6 c1=MER MER,TER; mk-82 x6 c1=MER MER,TER / L4 (W1S3): aim-7 x1 c1=pylon ; mk-82 x3 c1=TER TER; mk-83 x1 c1=TER TER / C2 (W1S5): mk-82 x6 c1=MER MER,TER / R4 (W1S4): aim-7 x1 c1=pylon ; mk-82 x3 c1=TER TER; mk-83 x1 c1=TER TER / R7 (W1S2): bme-330 x6 c1=MER MER,TER; mk-82 x6 c1=MER MER,TER |
| usn_fa-18a+ | US Naval Aviation | L4 (W1S3): usn_lau-10a x2 c1=- rack:BRU-55; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; aim-7 x1 c1=pylon ; mk-83 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  / R4 (W1S4): usn_lau-10a x2 c1=- rack:BRU-55; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; aim-7 x1 c1=pylon ; mk-83 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon ; walleye-2 x1 c1=pylon  |
| usn_fa-18a | Base Game | L3 (W1S3): usn_lau-10a x2 c1=- rack:TwinMk83; agm-84 x1 c1=pylon ; aim-9 x2 c1=- rack:AIM9Twin; aim-7 x1 c1=pylon ; agm-88 x1 c1=pylon ; mk-82 x2 c1=pylon rack:TwinMk82; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon ; bme-330 x2 c1=pylon rack:TwinMk82; walleye-2 x1 c1=pylon  / L2 (W1S1): usn_fa-18_tank_330 x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / C (W1S5): usn_pod_aww-9 x1 c1=pylon ; usn_fa-18_tank_330 x1 c1=pylon ; mk-82 x2 c1=pylon rack:TwinMk82; bme-330 x2 c1=pylon rack:TwinMk82 / R2 (W1S2): usn_fa-18_tank_330 x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon  / R3 (W1S4): usn_lau-10a x2 c1=- rack:TwinMk83; agm-84 x1 c1=pylon ; aim-9 x2 c1=- rack:AIM9Twin; aim-7 x1 c1=pylon ; agm-88 x1 c1=pylon ; mk-82 x2 c1=pylon rack:TwinMk82; mk-83 x2 c1=pylon rack:TwinMk83; mk-84 x1 c1=pylon ; bme-330 x2 c1=pylon rack:TwinMk82; walleye-2 x1 c1=pylon  |
| usn_fa-18c(n) | US Naval Aviation | L3 (W1S3): agm-62 x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; aim-120 x1 c1=pylon ; aim-7 x1 c1=pylon ; bsu-49 x2 c1=pylon rack:BRU-55; mk-82 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  / R3 (W1S4): agm-62 x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; agm-88 x1 c1=pylon ; aim-120 x1 c1=pylon ; aim-7 x1 c1=pylon ; bsu-49 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  |
| usn_fa-18d | US Naval Aviation | L4 (W1S3): usn_lau-10a x1 c1=pylon ; agm-88 x1 c1=pylon ; aim-7 x1 c1=pylon ; mk-83 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  / L2 (W1S15): usn_tank_370_f-18 x1 c1=pylon ; agm-88 x1 c1=pylon ; mk-82 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  / R2 (W1S16): usn_tank_370_f-18 x1 c1=pylon ; agm-88 x1 c1=pylon ; mk-82 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  / R4 (W1S4): usn_lau-10a x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-88 x1 c1=pylon ; aim-7 x1 c1=pylon ; mk-83 x2 c1=pylon rack:BRU-55; mk-84 x1 c1=pylon  |
| usn_hh-60h | US Naval Aviation | L2 (W1S4): agm-114 x2 c1=- TER / L3 (W1S2): agm-114 x2 c1=- TER / R1 (W1S5): agm-114 x2 c1=- TER / R2 (W1S3): agm-114 x2 c1=- TER |
| usn_mh-60r | US Naval Aviation | L2 (W1S12): agm-114 x2 c1=- TER; agm-119 x1 c1=pylon  / L3 (W1S10): agm-114 x2 c1=- TER / R2 (W1S13): agm-114 x2 c1=- TER / R3 (W1S11): agm-114 x2 c1=- TER |
| usn_s-3a | Base Game | L1 (W2S1): usn_lau-10a x2 c1=- TER; usn_d-704 x1 c1=pylon ; usn_tank_300_a-6 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-84 x1 c1=pylon  / R1 (W2S2): usn_lau-10a x2 c1=- TER; usn_tank_300_a-6 x1 c1=pylon ; mk-82 x3 c1=pylon TER; mk-84 x1 c1=pylon ; bme-330 x3 c1=pylon TER |
| usn_s-3b | Albert's S-3B | L1 (W2S1): usn_lau-10a x2 c1=- TER; usn_tank_300_a-6 x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-82 x3 c1=TER TER; bme-330 x3 c1=TER TER / R1 (W2S2): usn_d-704 x1 c1=pylon ; agm-65 x1 c1=pylon ; agm-84 x1 c1=pylon ; mk-82 x3 c1=TER TER; bme-330 x3 c1=TER TER |
| wp_su-24a | Base Game | L2 (W1S1): wp_b8m-1 x2 c1=- rack:BM8InnerTwin; wp_s-25_pod x2 c1=- rack:S25TwinWing; wp_fueltank3000_w x1 c1=pylon ; as-11 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-250 x3 c1=pylon rack:FAB250MBD3Wing; fab-500 x2 c1=pylon rack:FAB500TwinWing / L1 (W1S2): fab-250 x2 c1=pylon rack:FAB250Twin; fab-500 x1 c1=pylon ; rbk-250 x1 c1=pylon  / R1 (W1S3): fab-250 x2 c1=pylon rack:FAB250Twin; fab-500 x1 c1=pylon ; rbk-250 x1 c1=pylon  / R2 (W1S4): wp_pod_tangazh_elint x1 c1=pylon ; wp_b8m-1 x2 c1=- rack:BM8InnerTwin; wp_s-25_pod x2 c1=- rack:S25TwinWing; wp_fueltank3000_w x1 c1=pylon ; as-11 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-250 x3 c1=pylon rack:FAB250MBD3Wing; fab-500 x2 c1=pylon rack:FAB500TwinWing |
| wp_su-24km | Ulyanovsk | L2 (W1S1): wp_b8m-1 x2 c1=- rack:BM8InnerTwin; wp_s-25_pod x2 c1=- rack:S25TwinWing; wp_fueltank3000_w x1 c1=pylon ; as-11 x1 c1=pylon ; as-13 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-1500 x1 c1=pylon ; fab-250 x3 c1=pylon rack:FAB250MBD3Wing; fab-500 x2 c1=pylon rack:FAB500TwinWing / L1 (W1S2): wp_apk-9 x1 c1=pylon ; fab-250 x2 c1=pylon rack:FAB250Twin; fab-500 x1 c1=pylon ; kab-500 x1 c1=pylon ; rbk-250 x1 c1=pylon ; rbk-500 x1 c1=pylon  / R1 (W1S3): fab-250 x2 c1=pylon rack:FAB250Twin; fab-500 x1 c1=pylon ; kab-500 x1 c1=pylon ; rbk-250 x1 c1=pylon ; rbk-500 x1 c1=pylon  / R2 (W1S4): wp_b8m-1 x2 c1=- rack:BM8InnerTwin; wp_s-25_pod x2 c1=- rack:S25TwinWing; wp_fueltank3000_w x1 c1=pylon ; as-11 x1 c1=pylon ; as-13 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-1500 x1 c1=pylon ; fab-250 x3 c1=pylon rack:FAB250MBD3Wing; fab-500 x2 c1=pylon rack:FAB500TwinWing |
| wp_su-24m | Base Game | L2 (W1S1): wp_b8m-1 x2 c1=- rack:BM8InnerTwin; wp_s-25_pod x2 c1=- rack:S25TwinWing; wp_fueltank3000_w x1 c1=pylon ; as-11 x1 c1=pylon ; as-13 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-1500 x1 c1=pylon ; fab-250 x3 c1=pylon rack:FAB250MBD3Wing; fab-500 x2 c1=pylon rack:FAB500TwinWing / L1 (W1S2): fab-250 x2 c1=pylon rack:FAB250Twin; fab-500 x1 c1=pylon ; kab-500 x1 c1=pylon ; rbk-250 x1 c1=pylon ; rbk-500 x1 c1=pylon  / R1 (W1S3): fab-250 x2 c1=pylon rack:FAB250Twin; fab-500 x1 c1=pylon ; kab-500 x1 c1=pylon ; rbk-250 x1 c1=pylon ; rbk-500 x1 c1=pylon  / R2 (W1S4): wp_b8m-1 x2 c1=- rack:BM8InnerTwin; wp_s-25_pod x2 c1=- rack:S25TwinWing; wp_fueltank3000_w x1 c1=pylon ; as-11 x1 c1=pylon ; as-13 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-1500 x1 c1=pylon ; fab-250 x3 c1=pylon rack:FAB250MBD3Wing; fab-500 x2 c1=pylon rack:FAB500TwinWing |
| wp_taifun | Base Game | L1 (W2S5): wp_b8m-1 x1 c1=pylon ; wp_tank_800_ko-45 x1 c1=pylon ; as-11 x1 c1=pylon ; as-12 x1 c1=pylon ; as-13 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-500 x2 c1=pylon rack:FAB500Twin / R1 (W2S6): wp_b8m-1 x1 c1=pylon ; wp_tank_800_ko-45 x1 c1=pylon ; as-11 x1 c1=pylon ; as-12 x1 c1=pylon ; as-13 x1 c1=pylon ; as-14 x1 c1=pylon ; fab-500 x2 c1=pylon rack:FAB500Twin |





