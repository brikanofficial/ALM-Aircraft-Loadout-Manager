# REPORT_363: "what the nation could muster" rack rule + F-1 limit + H-6N + more sources

State: done. Nothing installed. `plugin/dist`, `~/alm2build`, the installed mod and the project's `build/` were not touched. No plugin (C#) change; version not bumped.

**Outputs**
- Sheets: `~/alm363/build/stations` (link `~/alm363/stations`), 456 sheets, revision 11. Manifest `c66640811bebaeb7382ca34769fd57afacb073d8c5bc209f4c4dad5e1c053c30`. Against REPORT_362: **15 sheets changed, +75 offered options, -0**. In every changed sheet the stock options, presets, `stations_hash` and revision are unchanged, and every stock count is still offered (checked).
- `~/alm363/CHANGES.txt` (every option added), `~/alm363/diff363.json`.
- Research: `research/rack_research.json` (new `inventory`; per pylon `basis` / `fit`), `research/RACK_RESEARCH.md` (TASK_363 section with every source, language and translation; tables regenerated, status marks "(inventory)").
- Code: `alm2/counts.py` - at a count where the station has a stock option on an 'other' rack that the research allows, that rack comes first, so the Hornet BRU-33 twin keeps x2 when TER / MER are added for 3+. `alm2/rackrules.py` doc, `FORMAT.md` 3e (one line).
- Scripts / notes: `~/alm363/scripts/` (update363.py = all research edits, re-runnable from `~/alm363/orig`; md363.py; narrow.py; cycle / test scripts), search log `~/alm363/notes/log.md`, `~/alm363/notes/changed363.json`.

## A. The rule applied
User rule (2026-12-05 23:40): stock loadouts are a baseline; a pylon may carry any rack the operating nation had (domestic or imported, any aircraft) that physically fits: the pylon rating (5 % tolerance), the suspension standard or an adapter, the model's geometry / clash / gear checks, and the rack's store limits. Documented use on that pylon is not required.

**Inventory** (`inventory`, 18 nations): every rack on a sourced pylon entry of a nation's aircraft, plus opened sources. New evidence:
- **Australia:** BRU-33 CVER from the DSTO / RAAF ICAS 2012 paper (RAAF F/A-18A/B Mk 82 / Mk 83 / GBU-38 CVER configurations); BRU-55 from the RAAF Capability Guidebook; RPK-10 from *The RAAF Mirage Story*; TER / MER from the RAN A-4G (already sourced).
- **Canada:** BRU-33 (CF-18) and the CF-104 "twin bomb ejector rack carriers" only. **No TER / MER source** was found (CF-5, CF-104, CF-18, CP-140; en / fr; DND centennial history, canada.ca, museum pages). A Google AI lead (cites Reddit) says the CF-5 used TERs and the CF-18 used MER / TER for practice bombs.
- **Argentina / Spain / France / China:** see RACK_RESEARCH.md. China's MBD3-U2T comes from the PLAAF J-11 (licence Su-27SK, Russian sources).

### Rule changes per aircraft (options added; nothing removed)
| aircraft | pylons | nation rack (inventory) | physical check | added |
|---|---|---|---|---|
| ara_dagger | W1S3 / W1S4 inner wing | US TER (Argentina: FAA A-4C TER, es) | stock TER x3 on this pylon; cap 773 kg = heaviest stock load | Mk 82 x2 |
| fr_mirage_iii | W1S2 / W1S4 | French RPK (Mirage 5F inboard wing, fr) | same airframe and pylon (the Mirage 5 is derived from the Mirage III); model's TER draws it, as for Chile; cap 773 kg | Mk 82 x2 |
| spa_mirage_iii | W1S2 / W1S4; W1S3 | US TER (Spain: AV-8B+ BRU-42 / BRU-70, F-4C, es) | stock TER on these pylons; cap 773 kg | wings: Mk 82 x2, BR-125 / BR-250 / BME-330 x2-3; centre: BR-250 x3 (Mk 82 x2 moves from the twin group to the stock TER) |
| fr_f1a (fr_f1c / f1e: none) | W1S3 / W1S5 inner wing | AUF-2 / CLB4 (France, Mirage F1) | 1,300 kg inner pylon (Spanish F1 data, es); 250 kg stores only; base-game TER stand-in; floats on the f1c / f1e models | SAMP T25 x2-3 |
| usn_a-7e | W1S3 / W1S6 inboard | US TER / MER | 2,500 lb inboard station (globalsecurity) | Mk 82 / Rockeye x2-5 (x5 only for the lighter Snakeye / Rockeye under the tolerance) |
| usn_fa-18a, raaf_fa-18a, raaf_fa-18a_2011, spa_f-18a / m (usn_fa-18a+ / c(n) / d: none) | inboard wing W1S3 / W1S4 (outboard: nothing new; 3 x Mk 83 exceed 2,600 lb) | US TER / MER (USA; Australia via the RAN A-4G; Spain) | 2,600 lb wing station; BRU-32 14 in hooks + IMER / ITER adapter kits (NAVAIR TRAMAN ch. 10); the Hornet-family NATOPS lists BRU-41 IMER / BRU-42 ITER on the wing pylons (practice stores); base TER / MER float on the a+ / c(n) / d models | Mk 82 x3 TER, x4-5 MER (USN / RAAF); Rockeye x3-5 (USN, Spain). x2 stays on the stock BRU-33 |

**Re-evaluated, unchanged:** CF-18 MER and CP-140 / EP-140B TER (no Canadian TER / MER evidence); JASDF F-1 (base TER / MER float on the model); ARA A-4P / Q wing pylons (1,000 lb bombs, wing rating not sourced); A-4 outboard pylons (1,000 lb rating: two stores plus a rack exceed it); USAF F-5E wings (T.O.: single stores only); Su-24 / J-10 / J-8 / J-11B single-store points (the nation's racks are 'other' parts the models do not draw there, or no rating found); Kurnass SWA (no Israeli SWA source; the IAF carried 2 on the TER with an AIM-9). C-130 wing MER was already restored in TASK_361. Kept as the user decided: Argentine A-4 wing TER, Kurnass outboard MER, Chile / ROK F-5E MER.

**Verification:** the code change was checked with a fresh recompute of usaf_b-52g (the only unchanged aircraft with an 'other' + MER research mix): byte-identical. Build fixpoint: counts and contacts are not stale, and no sheet has a `*_stale` note.

## B. F-1 external load
**Answer: No. 2,721 kg (6,000 lb) is a published typical maximum, not a documented hard limit.**
- ja.wikipedia F-1 (ja; spec box after Taylor 1982 = *Jane's All the World's Aircraft 1982-83*, and 赤塚 2006, *世界の傑作機 No.117*) gives "最大搭載量2,720 kg" (maximum load 2,720 kg). It also says 12 Mk 82 could be carried, but in practice drop tanks were carried, so never every hardpoint was armed. MTOW is 13,674 kg.
- A Japanese hobby page (ss957123) gives MTOW 13,700 kg and the store counts, with no external-load figure.
- en.wikipedia gives "6,000 lb (2,700 kg) of ordnance".
- 2,720 kg is exactly 12 x 500 lb, the largest bomb load, and comes from Jane's. No Japanese source calls it a structural or T.O. limit. MTOW minus empty mass and full internal fuel leaves about 3,900 kg. The T.O. (not public) limits loads by configuration (MTOW, G limits, station clearances; Google AI lead).
- All documented loads stay at or under 2,720 kg. No cap implemented.

## C. H-6N
**The wing hardpoints and racks are the same as the H-6K's.** Sina Military 2019-08-31 (zh): the H-6N is an aerial-refuelling version of the latest H-6K batch, and its wings carry the same KD-63B / KD-20A. thinkhk 2019-10-15 (zh-Hant): like the H-6K, its wings carry six YJ-12 or CJ-20. The differences are the nose refuelling probe and a recessed belly with the internal bay removed (ballistic missile / WZ-8). The H-6K wing rule (six CN_MER6 racks) is now sourced for the H-6N. Options are unchanged: they were already the H-6K's.

## D. Sources and status
- Pylon entries 308 -> 316 (new fr_f1 inner wings and A-7E inboard stations): **sourced 244 -> 298, assumed 50 -> 16, user_ai 14 -> 2**. Basis: inventory 75, documented 6, earlier entries 235.
- Became sourced through inventory plus physical fit:
  - Spanish F-4C and USAF F-4D inboard TER;
  - Kurnass outboard MER;
  - Argentine A-4 wing and centre racks;
  - J-11B family inner twin (MBD3-U2T, PLAAF J-11);
  - J-16, J-15T and SH-5 MER;
  - RAAF BRU-33 (ICAS 2012), 10 entries.
- H-6N became sourced through its own sources (6 entries).
- Still assumed (16): Chile Mirage RPK / launcher 9, Chile / ROK F-5E MER-5E 2, Spanish F1 twin 500 kg 2, Spanish Mirage centre PM-3 1, Taifun 2 (fictional). user_ai (2): J-16 inner domestic twin.
- New sources opened: ja 2, zh 2 (+ zh.wikipedia), zh-Hant 1, en 9 (ICAS 2012, RAAF guidebook, RAAF Mirage Story, Canadian Starfighter Association, NATOPS A1-F18EA-NFM-200, NAVAIR TRAMAN, en.wikipedia F-1 / Mirage 5, DND centennial history), es 2 (Chile: Infodefensa, museoaeronautico). Google AI leads: ja 2 (F-1), zh 1 (H-6N), en 1 (Canada).
- Chile re-searched (es): nothing new, so it stays assumed under the user's decision.

## Tests
- **Generator: 201 OK** (23 modules, `ALM2_BUILD=~/alm363/build`).
  - New: `tests/test_rack_research_363.py` (8). It covers the inventory evidence, that every sourced inventory-basis rack is in the nation's inventory, the re-evaluated pylons, H-6N = H-6K, the Hornet rating cap (x5 passes, x6 fails), x2 staying on the BRU-33 with TER x3 / MER x4-5, the Dagger / Spanish Mirage / A-7E / F1 wing racks, and Canada unchanged.
  - Adapted: `test_rack_research_361` (the fr_mirage_iii wing x2 is now offered) and `test_rack_research_362` (user_ai is now only the J-16 inner twin; the ai_lead example is now ch_f-5e).
  - `tests/golden.json`: only the usn_fa-18a entry was regenerated (wing bomb-family caps 2 -> 6; offered counts are gated by the rating). The old file is in `~/alm363/orig/golden.json`.
- **Plugin: 247 OK** three ways: no sheets, `ALM2_STATIONS=~/alm363/build/stations`, and the installed sheets. Test DLL in `~/alm363/tbin`.
- Note: the test runs left in the background were killed when the device call ended, so all tests were re-run in the foreground in chunks.

## Open questions
1. **Canada:** no source shows Canadian TERs or MERs, so the CF-18 MER x4 / x5 and the CP-140 / EP-140B TER stay off. Their stock loads still load. Does the user accept the AI lead (practice-bomb MER / TER on the CF-18; CF-5 TERs) as inventory evidence?
2. **Hornet MER / TER:** applied by the rule (inventory, weight, suspension). Live Mk 82 on an IMER is not documented for the Hornet; the NATOPS shows IMER / ITER with practice stores only. Keep it, or count stores clearance as a physical limit?
3. **Base-game TER stand-ins:** the French AUF-2 / CLB4 on the fr_f1a wing and the RPK on the fr_mirage_iii wing are drawn by TER parts. Acceptable as for Chile?
4. **Stock baseline cap:** 773 kg (the heaviest stock load) on the Dagger and Mirage III wing pylons, where no rating was found. Keep?
5. **Scope:** the rule was applied to the 96 researched (rack-pylon) aircraft. 165 more sheets carry bombs only on single-store pylons (674 stations: MiG-21 / 23 / 27, Su-27 family, Mirage 2000, Hunters, Harriers, P-3s ...). Applying the rule there needs pylon ratings and, for Soviet / French racks, parts the models do not have (or base-game US TER / MER stand-ins). Should that be next?
6. **F-1:** no cap was implemented, as asked. Since the 2,720 kg is not a documented hard limit, should it stay that way?
