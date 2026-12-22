# REPORT_351 - hover preview: red crosshatch on the loaded stations a pick would clear

Built and tested only (own folders `~/alm351/obj`, `~/alm351/bin`, `~/alm351/tobj`, `~/alm351/tbin`). Nothing installed, `plugin/dist`
untouched, csproj version unchanged (the lead integrates). Sheet.cs, PalletSplit.cs, Picking.cs and the alm2 generator are untouched.
Plugin DLL (for reference only): `~/alm351/bin/AircraftLoadoutManager.dll`, sha256
`62b7e6da3b3081645f250ef67e4f104ed0786d746385d3eb83c2026d15e0e710`.

## Files

| File | Change |
|---|---|
| `src/Core/Editor.cs` | `PickResult.Targets`; `Editor.Copy()`; `Editor.SideClears(Func<Editor, PickResult>)`; `Pick`/`Fill` fill `Targets`; `PickStore` merges both steps' targets and is now atomic (see "Bug fixed") |
| `src/Game/LoadoutView.cs` | preview wiring (`Hook`/`Tile` take an optional `dry` pick), overlays, status suffix, pod choice list; unused `ClearsPreview` removed |
| `tests/HoverPreviewTests.cs` | new, 9 tests |

## How the preview is computed (Core)

- `Editor.SideClears(click)` copies the editor (`Copy()`: picks, bay lines, buoys, Mirror / year / nation / every switch), runs the
  click's own pick on the copy, and diffs: every station that was loaded (pick not `empty`) and whose pick differs afterwards, in
  sheet order, except `PickResult.Targets`.
- `Targets` is filled by `Editor.Pick` itself: the station picked and the mirror station only when it actually took the mirrored
  pick (when the mirror cannot carry it, nothing is excluded, so a clear of it would be counted). `PickStore` (two steps) merges both
  steps' targets; `SetPod` collects the tubes of both pods.
- So everything the click does comes out as the click does it: blocking clears through `Picking.Clears` (enforced conflicts and count
  entry clears, both directions; unenforced stock pairs do not clear), merged squares (F-14 L2/3 via `Layout.MergeSet`), and the
  mirror pick's own clears and merges. A refused pick changes nothing, so it previews nothing.
- In the view the click and the dry run are the same delegate (`Func<Editor, PickResult> act`; click = `Report(act(_ed))`, preview =
  `_ed.SideClears(act)`), so they cannot drift apart.

## Which controls preview

- Store page version buttons (`PickStore`), the stock-option tiles of old sheets without families (`Pick`), and the rocket pod
  close-up's choice list (`SetPod`; the "Empty" entry is not a load).
- Not: type buttons (they only open the store page), the close-up's Empty / x / Back, station squares and close-up boxes (they
  select). The internal stores window is left unchanged on purpose: its add / version / count / preset controls go through
  `SetBayLines` / `LoadBayPreset` / the buoy steppers, which only re-deal the bay's own positions and never apply blocking clears, so
  a dry run there can never list a station.

## How it looks (LoadoutView)

- Each station square gets a hidden overlay when drawn: a red diagonal crosshatch (both diagonals, 1 px lines 7 px apart, ARGB
  225/240/70/55) plus a 2 px red edge, over the whole square; the icon, station id and count plate stay visible between the lines.
  The grey hatch of blocked empty squares is unchanged (it is the square's background, grey, one diagonal, dashed border), so the
  two never look alike. A preview mock-up rendered from the same geometry was checked before choosing 1 px lines.
- Overlays exist on: row squares (a merged square answers for all its stations, a rocket pod square for its tubes, the Bay square
  for the bay positions) and the close-up's main box and side-slot boxes.
- Shown while the mouse is over a pick control (computed once per hover, on the first mouse move); removed on mouse leave, on the
  click (and not shown again for that control until the mouse leaves it, so a refused click does not bring it back), on any rebuild
  of the row or the close-up, and when the pod choice list closes.
- Status line: the hovered button's line gets " — clears Left 3, Left 5" (station names; a pod's tubes as "rocket pod LP"),
  inserted before " · right-click: reference sheet" so a narrow window does not trim it away, and the line turns the warning colour
  while it names stations. The hover tag near the mouse is unchanged.

## Bug fixed on the way (Editor.PickStore)

The new all-sheets test found that a store-page pick whose version step is refused left the family step applied: the stock version
stayed loaded and its clears were done, while the status line only said the pick was refused. `PickStore` now restores picks and bay
lines when `SetVersion` refuses (as `Pick` already promises: a refused pick changes nothing). Seen only in the generator's current
output (TASK_350 work in progress, `ALM2/build/stations`, not the installed sheets): `usn_fa-18d` stations 11 / 12 (L3/L5, R3/R5
AIM-9 rails, mirror-completed) list AIM-9 versions but have an EMPTY count table, so AIM-9X is refused with "x1 not offered here";
L2 / R2 Mk-82 Snakeye likewise "x2 not offered here". Before the fix those clicks loaded AIM-9M / Mk-82 and cleared R4 / L1's
AIM-7M silently. This is a sheet issue for TASK_350 to look at (the plugin now just refuses cleanly).

## Tests

New (`tests/HoverPreviewTests.cs`), each fixture test also checks that the dry run left the editor unchanged and that the preview
equals both the real click's diff and its own `Cleared` report:
- `A_conflict_clear_is_previewed` (TER on Left 1 vs centre recce pod, both directions)
- `A_merged_square_clear_is_previewed` (merged Left 2+1 / Right 2+1; Mirror off: [Left 1], on: [Left 1, Right 1])
- `The_mirror_picks_side_effect_is_previewed` (TER on Right 1 clears the centre pod only through the mirrored TER; Mirror off: nothing;
  the picked station and the mirror target are not listed)
- `A_stock_pair_does_not_clear` (unenforced big tank / tank pair: empty; the same pair enforced: clears)
- `Nothing_to_clear_gives_an_empty_list` (empty aircraft, replacing a store on station + mirror, refused picks, null)
- `A_store_page_pick_refused_at_the_version_step_changes_nothing` (the PickStore fix)
- `The_copy_is_independent`
- `Generated_f14_store_page_pick_previews_the_merged_station` (F-14B: Sparrow on L3 over a Phoenix on L2 -> L2; with Mirror L2, R2)
- `Generated_previews_match_the_click` (every sheet: each row station's families at the latest version from the first stock loadout,
  Mirror on and off, plus every rocket pod choice: preview = click diff = click report; dry run never changes the editor)

Results (`dotnet test tests/Alm.Tests.csproj`, own output folders):
- no sheets: 192 / 192 passed (183 existing + 9 new)
- installed sheets (StreamingAssets, revision 10, 433): 192 / 192; generated check 13,682 store-page picks, 1,227 with side clears,
  0 mismatches; 2 pod choices
- generator output `ALM2/build/stations` (TASK_350 in progress, read only): 192 / 192 after the PickStore fix (9 mismatches before it,
  all `usn_fa-18d`, see above)

## To check in game

1. F/A-18E (or any jet with a blocking pair, e.g. AIM-120 on Left 4 vs the Left 2 group): load a store on the blocked station's
   neighbour, open the other station's close-up, hover a version button that blocks it: the loaded square gets the red crosshatch in
   the row (and in the close-up when it is in the same group), the status line reads "... — clears Left 2 · right-click: reference
   sheet". Move off: gone. Click: loaded, cleared, no hatch left.
2. Mirror ticked: hover a store whose MIRRORED copy blocks something on the other wing: that square is hatched; untick Mirror: not.
3. F-14A/B: Phoenix on L2, open L2/3, hover a Sparrow (L3): the L2/3 square (row and close-up box) is hatched, status "clears Left 2"
   (+ "Right 2" with Mirror).
4. A stock loadout: hovering the stores it already carries hatches nothing (stock pairs never clear).
5. Gazelle: rocket pod close-up, open the choice list, hover a choice: hatch / status if a loaded neighbour would be cleared.
6. Look: the red crosshatch must read clearly differently from the grey hatched "blocked" squares and the icon must stay recognisable
   at 980 x 660 and at the 540 x 340 minimum; the status suffix must not be cut off at 540 px for short names.
7. Hover several buttons quickly / scroll the store list / resize the window while hovering: no stale hatch, no errors in the log
   ("Clear preview" is the log tag if the dry run ever throws).

## Notes for the lead

- TESTPLAN.md / PROGRESS.md were not edited (other agents work in this folder); the checklist above can go into TESTPLAN.
- TASK_352 (store + count controls): any new control that loads stores should pass its pick as `dry` to `Hook` / `Tile` (or call
  `WithClears` like the pod list) to get the preview for free.
