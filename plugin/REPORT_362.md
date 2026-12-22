# REPORT_362: Google AI pass on the still-assumed racks + J-11 single FAB-500 check

State: done. Nothing installed. `plugin/dist`, `~/alm2build`, the installed mod and the project's `build/` were not touched. Plugin code unchanged; version not bumped.

**Outputs**
- Sheets: `~/alm362/build/stations` (link `~/alm362/stations`), 456 sheets, revision 11. Manifest `46cc621f438c3634c020e84bb618ead15c96119beee5c4f5e46082cd0172417a`, identical to REPORT_361: **0 sheets changed**.
- `~/alm362/CHANGES.txt` (why nothing changed) and `~/alm362/diff362.json` (empty).
- Research:
  - `research/rack_research.json`, with new fields per pylon `status` / `ai_lead` / `single_holder` and new racks `SU_BD3_USK` / `SU_MBD2_67U`.
  - `research/RACK_RESEARCH.md`, with a new TASK_362 section (every source, language and translation) and all tables regenerated with status `sourced` / `assumed (AI lead)` / `assumed` / `user_ai`.
  - `FORMAT.md` (one TASK_362 line on the research fields).
- Baselines `~/alm362/orig/`; scripts `~/alm362/scripts/` (update362*.py, md362.py, diff362.py, gentests.sh, plugtests.sh); search log `~/alm362/notes/log.md`.

## J-11 single FAB-500 (item 3)
- **Hardpoints.**
  - W1S1 / W1S2 = Su-27SK centre tandem points 1 / 2.
  - W1S3 / W1S4 = intake points 9 / 10.
  - **W1S5 / W1S6 = inner-wing points 3 / 4.**
  - Stock carries a single FAB-500 on W1S1-W1S4.
  - MILAVIA's table (en, after Fomin; milavia.net/aircraft/su-27/su-27_weapons.htm) puts FAB-500M62 on the centre, intake and inner-wing points, and none on the outer wing.
- **Direct carriage: no.**
  - User 2026-12-05 (en): the pylons and fuselage points have no hooks. Every single 100-500 kg bomb hangs on a **BD3-USK** single beam holder, swapped for a launch rail for R-27 / R-73.
  - airwar.ru Su-27 (ru) backs it: "универсальных балочных держателях серии БДЗ-У (по одной бомбе калибра до 500 кг на каждом держателе) ... или многозамковых ... МБДЗ-У (по две бомбы калибра 500 кг ...)" = BD3-U universal holders take one bomb up to 500 kg each; MBD3-U multi-lock holders take two 500 kg bombs.
  - The same page: Su-27SK / UBK 16 FAB-500M54 or 10 FAB-500M62 "на однозамковых и многозамковых балочных держателях" (on single- and multi-lock holders).
  - navy-korabel LJ (ru, Su-33): "однозамковые БД3-УСК-Б и многозамковые («шестиместные») МБД3-У6-68, которые ... крепятся к подкрыльевым пилонам" = single-lock BD3-USK-B and six-place MBD3-U6-68, attached to the underwing pylons.
  - The FAB-500 suspension is compatible with the BD3-USK and with the MBD3-U2T twin (both 250-500 kg locks).
- **Model.**
  - The J-11's own single holder (part `bomb_down`) exists only at W1S3 / W1S4.
  - At W1S5 / W1S6 the model has only the twin holder `bomb_up` and the R-27 rail `r27_rail_mid`, and the plugin can only show or hide parts. A direct single there has no holder to hang on (REPORT_361: it floats), so **x1 stays on the twin**. This is recorded with the user decision (2026-12-05) in the notes.
- **Twin = MBD3-U2T(-1), confirmed.**
  - wikireading (ru, MiG-27 book): "МБД3-У2Т-1 для бомб калибра 250–500 кг и МБД2-67У — для бомб калибра 100 кг"; with the MBD2-67U a holder "мог нести до четырёх «соток»" (up to four 100 kg bombs).
  - pg-fregat.ru (ru): MBD3-U2T-1 takes 50-500 kg stores on two DZU-1A locks.
- **Base-game twin geometry: side by side.** FAB-500CH positions are ±0.0042 model units laterally, at the same height and fore-aft, about 0.57 m apart. The real MBD3-U2T is a tandem beam. Stock geometry is unchanged.
- **MBD2-67U.**
  - No rack, group, container or rack_label named MBD2 / 67U exists in the research, the code or any of the 456 sheets.
  - No generated Soviet light twin carries 250 / 500 kg. The Su-24 FAB-250 x2 sits on an MBD3 group; the Taifun twin is the MBD3-U2T; the J-11 6-pack (MBD3-U6-68) carries the FAB-100 family only.
  - Added `SU_MBD2_67U` (4 x 100 kg class, `max_store_kg` 120, used by no pylon). Nothing generated changed.
- **Rack masses.** MBD3-U2T 140 kg / 4,470 mm and MBD3-U6-68 170-185 kg / 3,600 mm come from the AI only. A Google snippet of Sazonov & Lukin (2003) gives 55 kg for the U2T-1, but that page is not in the Scribd preview. Both stay `ai_lead`; no rack mass enters the weight math.

## Research counts (89 assumed entries on 30 aircraft)
| result | entries |
|---|---|
| confirmed (assumed -> sourced) | **25**: H-6K early / late + H-6J 18 (zh, Sina 2016: six six-bomb wing racks, 36 x 250 kg; H-6J = modified H-6K, Wikipedia); Italian AV-8B+ 4 (it, Marina Militare: 16 Mk 82 on 9 points -> triple racks); Spanish Mirage IIIEE inner wing 2 (es, Asociación AIRE: bomb-carrying tanks = the stock RPK10 groups, no TER); USAF F-5E 1 (wording: the T.O. already sourced it) |
| changed (rule) | **2** entries: J-16 W1S7 / W1S8 also list the domestic twin `CN_TWIN500` (drawn as MER) - it changes no option (LS-6-500 is a missile-type store, GB-500 is centre-only) |
| user_ai (user's pasted Google AI answer, applied, kept apart) | **14**: J-11B / BG / BH / BGH inner-wing twin 8, J-16 MER 6 |
| ai_lead only (still assumed, AI answer kept) | **42**: J-15T 4, RAAF BRU-33 10, Chile Mirage RPK stand-in 9, Chile / ROK F-5E MER 2, Argentine A-4 wing TER 4, A-4Q centre TER 2, Spanish Mirage centre 1, Spanish F-4C 2, Spanish F1 2, Kurnass outboard MER 2, USAF F-4D SWA 2, SH-5 2 |
| still assumed, no lead | **8**: H-6N 6 (analogy), Taifun 2 (fictional, not searched) |
Total still `assumed`: **50** (89 -> 50). By language of the new sources: zh 18 (+ zh.wikipedia note on the SH-5), it 4, es 2, en 1; Russian for the J-11 notes.

User decisions recorded in the notes ("User decision 2026-12-05"), with no rule change: Chilean Mirage 50 keeps the French RPK stand-in; the A-4Q keeps the centreline TER listed; J-11 FAB-500 x1 on the twin is accepted.

## ai_lead answers for the user to decide (no opened page backs them)
- **Against current rules:**
  - es: FAA A-4B / C flew one bomb per wing pylon, not a loaded wing TER.
  - he: Kurnass outboard MERs were "very rare".
  - ko: F-5E centreline MER rarely used (this contradicts the T.O.).
- **For current rules, but generic:** RAAF BRU-33 (US Hornet practice); Spanish C.12 TER / MER inboard; F1 twin 500 kg "needs adapters"; Chilean Mirage multiple racks "MER or double / triple adapters"; J-15T twin / tandem beams and 250 kg racks; J-11B "BD3-USK series or domestic copies".
- **JASDF F-1** (user-pasted, ai_lead only):
  - The answer's TERs and twins conflict with ja.wikipedia (FER x4 / DER x2, 12 Mk 82), so no rule change.
  - Its other points agree with stock: 830 L tanks only on the centre and inboard pylons, ASM-1 inboard only, no MER.
  - The sheet has **no** external-store cap. Only the take-off weight of 13,700 kg applies, which leaves 4,342 kg over empty mass plus full fuel. So it does not enforce the 2,721 kg (6,000 lb). The largest generated bomb load, 12 x Mk 82, is 6,000 lb nominal (2,892 kg at the game's Mk 82 mass).
  - The AI's "estimated" pylon limits are not used.

## J-16 extras from the user's note (not possible)
- **4-station smart rack:** no GB100 / LS-6-100 / CM-506KG in the J-16's stock.
- **Twin PL-15 / PL-12 rails:** stock PL-12 / PL-15 are single, the model has no twin-rail part, and the rack rules cover bombs only.
- There is no JH-7A sheet.

## Proposal (plugin change needed, not made): name the BD3-USK in the close-up
Today the plugin shows the holder name only in the station hover / status text (" on <rack_label>", LoadoutView.StationState). The close-up shows nothing for x1-only stations (no stepper). Where a stepper exists, `CloseUp.CarriageText("pylon", label)` always says "on the pylon".

Proposal:
1. **Plugin.** `CarriageText("pylon", label)` returns `"on the " + label` when label is set. The close-up "Loaded:" line shows `CarriageText(r.Carriage, r.RackLabel)` for single-count stations too.
2. **Sheets.** Write `rack_label: "BD3-USK"` on the pylon-carriage bomb count entries of the Su-27 / J-11 family:
   - plaaf_j-11 / j-11a / j-11b / bg / bh / bgh, j-16 / j-16d, plan_j-15t / j-15dt;
   - wp_su-27 / 27k / 27km / 27sm / 30m / 30mkk / 30sm / 33 / 35s, yns_su-33 (if wanted).
   Stock options' rack_label would stay "" unless the lead allows a display-only change to stock options. The plugin resolves stock picks from the option (`op.RackLabel`), so without that the label shows only for count-code picks.

Research field `single_holder: SU_BD3_USK` already marks the researched Flanker pylons.

## Tests
- **Generator: 193 OK** (22 modules, `ALM2_BUILD=~/alm362/build`). New: `tests/test_rack_research_362.py` (6) covers the status / ai_lead / single_holder fields, the MBD2-67U 120 kg cap, J-11 x1 on the twin and the J-16 twin changing no option.
- **Plugin: 247 OK** three ways: no sheets, `ALM2_STATIONS=~/alm362/build/stations`, and the installed sheets. Test DLL in `~/alm362/tbin`.
- Build fixpoint: counts and contacts are not stale; no sheet has a `*_stale` note. The count signature includes the research pylon entries, so the 96 researched aircraft were recomputed, with identical results.

## Open questions
1. BD3-USK labelling: approve the plugin proposal above, and whether stock options may carry the display label?
2. The ai_lead answers that argue against current rules: A-4 wing TER, Kurnass outboard MER, Chile / ROK F-5E MER. Keep the racks?
3. JASDF F-1: add an aircraft-level external-store cap (6,000 lb)? This needs a new sheet field and plugin support.
4. J-16 / J-11B racks rest on user_ai. A Chinese manual or defence-press page would make them `sourced`.
5. H-6N: treat as H-6K (sourced by analogy) or keep assumed?
