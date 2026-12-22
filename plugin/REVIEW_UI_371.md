# ALM 3.7.1 - review list for the user (UI agent; NOT installed)

- Install folder: ~/alm_ui/install/Aircraft Loadout Manager (213.9 MB) - DLL 3.7.1 sha1 83d2d40702aaf2bd2b8cfe738b6569c5316b25bc,
  456 sheets from ~/alm372/build/stations (origin on 455), overlays (Hunter FGA.74S), payload 25 ammunition inis (22 alm_rk_*, new
  alm_rk_b52_ibeam_f / _a, updated alm_rk_cn_mer6) + weapons/alm_racks (new b52_ibeam_f / _a.obj, updated cn_mer6.obj), _info.ini [3.7.1],
  changelog 3.7.1 line above the 3.7.0 line. Assembled by ~/alm_ui/scripts/assemble371.py (like ~/alm370/scripts/assemble370.py).
- Install: `bash ~/alm_ui/install371.sh` (NOT run; pins the DLL sha1, backs up into <game>/_mod_backups/ALM_before_371_<stamp>, moves
  obsolete files there - none today -, copies, verifies). Against the installed 3.7.0: 456 sheets + DLL + changelog + _info.ini +
  alm_rk_cn_mer6.ini + cn_mer6.obj changed, 4 files added.
- Tests: 285 / 285 in all three setups against the install folder (no sheets; its sheets; its sheets + payload + Hunter ini).
- config.ini: new key ShowOtherNationWeapons=false (written only into a NEW config.ini; existing ones use the default).

## UI items (plugin)
1. Flag in the aircraft selector: each entry (and the closed box) shows the flag of the design's country of origin (sheet `origin`;
   hover: "Country of origin: US"); the game's own flags (ui/bottom/flag_*), none shipped by ALM. An Italian AV-8B+ shows the US flag,
   an Argentine A-4Q the US flag, J-11B China, Su-27 Soviet. The one sheet without origin (profile_, a stray file of the J-16 mod) shows
   the squadron's flag ("Operator: ..."). If the closed box shows the name without a flag, say so (Noesis item template).
2. Bay / Buoys squares: rounded amber edge, warm fill, "›" chevron, hover = lighter fill + white edge and the game's "select object"
   pointer (the game has no hand pointer); drawn selected (white edge) while their editor is open. The odd box glyph is gone.
3. Bay editor right-click: Add-list rows (dimmed ones too), In-the-bay rows, loaded slot cells, sonobuoy rows / chute cells open the
   reference sheet.
4. Slot counting (S-2E: MK 44 x1 + Mk-81 x2): "Bomb bay · 4 of 4 slots", toggle "Bomb bay 4/4", row square "MK 44 ×1 +1 / 4/4 Bay";
   MK 44 spans 2 cells in the diagram; Mk-81 x1 -> 3/4 and "+1 fit".
5. Sonobuoys start full: S-2E "CAS" (no buoys in stock) -> 32/32; stock "Empty" stays empty (say if it should fill); new "Full" button.
6. Highest valid count by default: a bomb version click loads the highest count that is allowed and clears nothing (empty F/A-18D R2
   MK 82 -> x2, also beside the Sparrows now - see data item C); take-off weight never lowers it.
7. "Fuel tank": F/A-18D close-up Other row reads "Fuel tank", the tank "F-18 Fuel Tanks" (typo is in Workshop 3737267013's language file).
8. Mirror blockers: with Mirror on a pick blocks / clears both sides and names its own side first ("Blocked by Right 1 (…), Left 1 (…)").
   The F/A-18D case no longer blocks at all with the 3.7.1 data (C); the symmetric logic still applies wherever a sheet blocks one side
   only (unit-tested on a test sheet).
9. Doubled entries: one button per weapon; counts from a later clearance show greyed in the stepper ("×4 from 1993") and in the button
   tooltip ("×1-3 · ×4-6 from 1993"). With the 3.7.1 data the AV-8B+ / F-14 doubles are gone at the source (B, D); the display merge stays
   for the remaining mixed families (36 squares in 3,275, e.g. MiG-21 aa-2 / aa-2-2).
10. Other nations' stores hidden: US S-2E bay Add list without A.244/S and Mark XI; Argentine squadron: both there. "from 1993" entries
   still greyed. ShowOtherNationWeapons=true in config.ini brings the greyed "Argentina only" rows back.
11. Footer (option A): blue fuel bar "Fuel 50%", caption "<fuel> / <max> kg fuel"; line under it "Take-off 12,126 / 13,222 kg max
   take-off · 1,096 kg spare" - white, amber within 2 %, red "… kg over". Mouse wheel on bar / % steps 5 %.
12. Bay editor in the close-up (option B; floating window removed): Bay / Buoys open it in the close-up area; "‹ Back" / × return;
   header + toggles, presets, slot diagram | Add list | In the bay, footer "Bay … · sonobuoys …". Try 540 px wide and big bays (B-52,
   Tu-95, CP-107, Tornado IDS).

## Data items (TASK_371, ~/alm372/DELTA_vs_370.txt) to check in game
A. S-2E: limit 13,222 kg (was 11,135): US Default at 100 % fuel with 32 buoys = 12,126 kg, white line.
   Italian S-2F (Italian Navy mod): limit 11,860 kg, take-off from empty 8,308 kg / fuel 1,415 kg (the mod's file says
   18,234 / 5,700; the game's flight model keeps those) - Default about 11,324 kg, 536 kg spare.
B. AV-8B+ (USMC and Italian) L1 / L2 / R1 / R2: MK 82, GBU-12, MK 83 once each; nothing lost. Same for Su-24M / KM FAB-250, Yak-38 /
   Yak-38M1 FAB-100, Mirage 2000D RMV GBU-12, Spanish Mirage III, A-4Q, Su-33.
C. F/A-18D (and others): the mirror image of a stock pair is exempt too - Mirror on, R2 / L2 MK 82 x2 beside the L1 / R1 Sparrows.
D. F-14A / F-14B / IRIAF F-14A: AIM-7 only in the four fuselage Sparrow wells (L3 / R3 / C1 / C2 squares) + glove pylons; the pallets (L2/3,
   R2/3 squares' L2/R2 halves, L1 / R1) take Phoenix / bombs, no Sparrow; each tunnel station one load (a Phoenix on L1 blocks the Sparrow
   in C1 and the other way). At most 6 AIM-7.
E. B-52D: the I-beam per MER half - L1 x6 + L2 x6 together, 12 M117 / Mk 82 per pylon, 24 external (new rack models b52_ibeam_f / _a).
F. J-16 / J-15T: GB-250 x4-x6 gone from the Chinese 6-bomb rack (bombs too long); type-3-250 x2-x6 on the stretched rack - check spacing.
   SH-5 / H-6 type-3-250 subsets re-drawn.
G. Same-rack check: Su-24 / Su-27 / Su-30 / Su-33 / Su-35 / J-11 MBD3-U6-68 FAB-250 at most x3 (staggered locks 1, 4, 6); Mirage F1 CLB 4
   SAMP T25 at most x2; Mirage 2000D AUF 2 GBU-12 x1; MiG-27 centreline KAB-500 / RBK-250 x1 (ground); CF-18 inboard GBU-12 at most x3.
