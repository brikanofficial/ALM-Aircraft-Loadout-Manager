# REPORT_364: user answers to TASK_363 (Canada racks, Mirage / Dagger ratings, rack meshes)

State: done. Nothing installed. `plugin/dist`, `~/alm2build`, the installed mod and the project's `build/` were not touched. No plugin (C#) change.

**Outputs**
- Sheets: `~/alm364/build/stations` (456, revision 11). Manifest `1eefdb605047020f239120d21139c2c8642a453639cce18c312694be541f1833`. The baseline is the ~/alm363 build, which equals the installed sheets and the project's build/ (manifest c6664081...).
- Against that baseline: **7 sheets changed, +39 offered options, -0, 1 carriage change**. Stock options, presets, `stations_hash` and revision are unchanged, and every stock count is still offered (checked).
- `~/alm364/CHANGES.txt`, `~/alm364/diff364.json`.
- Research: `research/rack_research.json` (script `~/alm364/scripts/update364.py`, re-runnable from `~/alm364/orig`) and `research/RACK_RESEARCH.md` (TASK_364 section; tables regenerated, with user_ai caps marked "(user_ai)").
- Code:
  - `alm2/counts.py`: the TASK_363 tweak is generalised and limited to pylons whose racks come from the nation's inventory (`basis` inventory). There, a stock option of the family keeps its rack at its stock count (CF-18 MER x3), or else the station's own 'other' rack comes first when it holds the count (BRU-33 x2).
  - Docs: rackrules.py and FORMAT.md 3e.
- Logs: `~/alm364/notes/log.md` (rack meshes), `~/alm364/notes/changed364.json`. Fresh recomputes of usn_fa-18a / a+ / c(n) / d, raaf_fa-18a / _2011, spa_f-18a / m and usaf_b-52g under the new code are byte-identical to TASK_363.

## 1. Canada TER / MER (restored, user_ai)
- Canada's inventory now holds US_TER (BRU-42 ITER) and US_MER (BRU-41 IMER), status **user_ai**. The evidence is the user's AI answer in `research/user_ai_cf18_racks_20261206.txt`.
- The opened public sources confirm the hardware but not Canada's own use, so the status stays user_ai:
  - The NATOPS A1-F18AC-NFM-000 (2008, public copy) lists "VERS, MERS, TERS" among F/A-18A-D suspension equipment in its asymmetry rules, and puts BRU-32A parent racks on stations 2 / 3 / 5 / 7 / 8.
  - NAVEDTRA 14313 ch. 10: the BRU-32/A uses 14 in hooks, and the IMER / ITER take 14 in or 30 in lugs.
  - STO-EN-SCI-277 is open access, but the parts I read say nothing on Hornet TER / MER.
  - CFTO C-12-188-000/MB-001 is not public.
- **rcaf_cf-18:** +8.
  - Outboard pylons W1S1 / W1S2: Mk 82 x4 / x5 on the MER, BL755 x3 on a TER. x2 stays on the BRU-33, x3 and x6 on the stock MER.
  - Inboard W1S6: GBU-12 x3 TER, x4 MER.
  - W1S3 / W1S4 sit at the same position as W1S1 / W1S2 (the stock MER's rear trio as a second game station), so they get no racks; otherwise one pylon could carry two racks.
- **rcaf_cp-140_late:** +26 on 8 wing pylons: Mk 83 x2, GBU-12 x2 (x3 was stock), Mk 54 x2-3, all on a TER within the 907 kg rating.
- **rcaf_ep-140b:** +4: BL755 x2 on 4 pylons.

## 2. Hornet live bombs on TER / MER
Kept, no change.

## 3. TER parts for French / Israeli carriers
Noted as accepted (user decision 2026-12-06) on the fr_f1a / c / e inner wings, the fr_mirage_iii wings and centre, the Chilean Mirage wings and centre, and the Dagger centre. No part for those racks exists (see 5).

## 4. Mirage III / 5 / 50 / Dagger ratings (user_ai; replace the 773 kg stock cap)
Each cap is the lower bound of the user's AI range, with the 5 % tolerance (`max_kg_status` user_ai). Official per-station limits were never published, especially for the Nesher / Dagger.

| sheets | outboard | inboard | shoulders | centre | total external (recorded only) |
|---|---|---|---|---|---|
| fr_mirage_iii, spa_mirage_iii (Mirage III) | 100 | 1,300 | - | 1,100 | 4,000 |
| ch_mirage_v_pantera, ch_mirage_vc, ch_mirage_vfc (Mirage 5 / 50: Nesher figures, since the Mirage III set has no shoulder stations) | 100 | 1,300 | 250 (no multiple rack) | 1,100 | 4,200 |
| ara_dagger | 100 | 1,300 | 250 (no multiple rack) | 1,100 | 4,200 |

- The installed set has no Nesher, Finger, Argentine Mirage III or other Mirage 5 sheets. Kfir is excluded. New pylon entries: 20 outboard / shoulder stations (racks `[]`, status user_ai).
- **Options:** the only new one is spa_mirage_iii centre BR-500 x2 on the TER (cap 1,100, within the rack's tolerance). On the same pylon, Mk 82 x2 moves back from the TER to the model's twin group (the TASK_362 behaviour; this is the 1 carriage change).
- No option was removed. Stock loads over a cap stay offered with a note:
  - ara_dagger: centre stock MER x6 (1,546 kg against 1,100); shoulder 1,000 lb bombs (460 against 250).
  - ch_mirage_v_pantera / vfc: shoulder SAMP T21 / Mk 83 (345 / 459 against 250); Python 3 (115 against 100, outboard).

## 5. Rack meshes (report only, nothing used)
- **Base game** (StreamingAssets/original/ammunition):
  - Standalone rack meshes are only `usn_ter` (usn_ter_gbu12 / _mk82_3 / _mk82_snakeye_3 / _mk83_3.ini) and `usn_mer` (usn_mer_mk82_6 / _mk82_snakeye_6 / _rockeye_6.ini).
  - Soviet: `wp_ua.ini`, a container "BDZ-UMK2-B (БД3-УМК2-Б) adaptor", 60 kg, mesh `wp_universal_pod_adapter` in weapons/wp_adapters/. It is a single-store pod adapter (no attachments), used as Station10 on wp_mig-23a / mld / ms.
  - Soviet MBD3 / twin racks exist only as sub-models inside aircraft models (e.g. wp_su-24m: MBD3LeftWing / MBD3RightWing, TwinRack*). They can be shown or hidden on that aircraft only, not placed on another.
  - No French (RPK / Alkan / CLB4 / AUF-2) or Chinese rack mesh.
- **Euromod Main Pack** (Workshop 3629144864, 1,606 files): no rack containers and no rack / beam / carrier mesh. Its meshes are missiles, guns and sensors.
- **Outside the asked scope:** the PLAAF Aircraft Pack (Workshop 3812111085) has `mbd_pyl_ofab-100.ini` (6 x OFAB-100, 85 kg) with its own mesh `assets/models/ammunition/UB-32-57/mbd2.obj`. Its Chinese TER / MER containers reuse `usn_ter` / `usn_mer`. Using it would create a dependency on another mod.

## Status counts
- Pylon entries 316 -> 336 (+20 Mirage / Dagger outboard and shoulder stations): sourced 298 -> 276, **user_ai 2 -> 44**, assumed 16.
  - The 22 Canada entries moved from sourced to user_ai (CF-18 4, CP-140 12, EP-140B 6).
  - The 20 new Mirage / Dagger entries are user_ai.
  - J-16 inner twin 2.
- `max_kg_status` user_ai: 38 pylons (the six Mirage / Dagger sheets).

## Tests
- **Generator: 207 OK** (24 modules, `ALM2_BUILD=~/alm364/build`).
  - New: `test_rack_research_364` (6).
  - Adapted: test_rack_research_363 (Canada restored; inventory status may be user_ai), test_rack_research_362 (TASK_364 user_ai entries exempt from the J-16-only user_ai check), test_rack_counts_359 (CF-18 MER x3-6 offered).
  - golden.json unchanged.
- **Plugin: 247 OK** three ways: no sheets, `~/alm364/build/stations`, and the installed sheets.

## Open questions
1. The Chilean Mirage 5 / 50 use the Nesher / Dagger figures (they include shoulder stations). OK, or should their wings and centre use the Mirage III figures? The lower bounds are the same, so only the recorded total external differs (4,200 vs 4,000).
2. Some stock loads exceed the user_ai caps (Dagger centre MER x6 at 1,546 kg against 1,100; shoulder 1,000 lb bombs and Mk 83 / SAMP T21 against 250). They stay offered as stock. Is that fine, or should the stock configuration be questioned?
3. CF-18 W1S3 / W1S4 (the MER's rear-trio game stations) got no racks. Confirm.
4. Rack meshes: the only non-US rack mesh nearby is the PLAAF pack's MBD2 (another mod). Base-game Soviet racks are aircraft sub-models. Should a later task look at drawing nation-specific racks, which would need the user's own assets or a base-game source?
