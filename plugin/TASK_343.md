# TASK 3.4.3: station editor close-up (types first), loadout icons, game names, hover, right-click reference, resizable layout

Base: the 3.4.2 source (built, NOT installed). Build 3.4.3 on top. Do NOT install and do NOT touch StreamingAssets.
Visual reference (approved by the user, F/A-18E): cloud files /mnt/user-data/outputs/artifacts/f4750ecf/project/
F18CloseUp.dc.html (types page, resizable), F18CloseUpType.dc.html (store page after Left 6 -> Guided Bomb), F18SideSlots.dc.html
(side slots loaded). Read their markup and renderVals() for exact sizes and behaviour. Their weapon data is mock data; use real data.

## 1. Loadout icons (restore)
- The 3.x install dropped <mod>/ui/loadout_icons. Source: _mod_backups/alm1_installed_20261202/installed_alm1.tar ->
  "Aircraft Loadout Manager/ui/loadout_icons/*.png" (243 files, 100x100). Ship them in the build output at ui/loadout_icons/
  (the user asked for the old editor's icons to be carried over). Do not edit them.
- Icon per store = the sheet's per-version "icon" name; missing file -> type fallback (alm2/icons.py logic) -> text label.
- Load through the game's texture loader, like the strips.

## 2. Station row
- Squares: store icon 32 px, station number small in the top-left corner, count plate "xN" bottom-right when N > 1.
  Empty: dash. Blocked: x on hatched background. Loaded: red border; selected: white border.
- Side slots: 18 px icon only. Row keeps a fixed width and is centred in the window.

## 3. Close-up (opens below the row when a station is clicked; x closes)
- Left column ~140 px: "Close-up · <group>"; MAIN station box on top, its two side slots BELOW it side by side.
  Each box 62x72: 40 px icon, game Name (if <= 11 chars, else the designation), station id, count plate. Click = select.
- Right side header: "‹ Back" (store page only, and only if the station has more than one type), title
  "<id> · <station name> — weapon type" or "<id> · <type>", then "Empty" and "x" on the right.
- Page 1, weapon types: the game's own Type string per store VERSION (ammunition_names: ref=Name,Nickname,Type,Description,
  via the game's localisation for the current language). Only types the station can carry. One row per group with a
  60 px label: Air-to-air (types ending "AAM"), Air-surface (ASM, ARM, Land Attack, ASuW...), Bombs (contains "Bomb"),
  Rockets (FFAR, Rocket), Underwater (Torpedo, Sonobuoy, ASW, DC), Other (rest, incl. fuel tanks, pods).
  Order in a group: IR AAM, SARH AAM, AR AAM, AAM, ARM, ASM, Land Attack, Guided Bomb, Bomb, Cluster Bomb, then A-Z.
  Type buttons 104x25, LEFT-aligned: 18 px icon (loaded store if of that type, else the store the type would load) + label.
  Outlined when the loaded store is of that type; dimmed and inert when nothing in it exists in the mission year.
- A station with only one type skips page 1 (store page directly, no Back).
- Page 2, stores of the type: one row per family (family = base designation, regex ^[A-Za-z]+-\d+ on the game Name;
  else the store's own name). Family button 156 px: 18 px icon + designation + nickname of the version it would load
  + "xN" for rack counts; click loads the LATEST version available in the mission year within that type.
  Version buttons (only when the family has > 1 version in that type): full game Name; click loads that version;
  versions after the mission year dimmed and inert. A pick goes back to page 1 (single-type stations stay).
  Back = page 1, nothing changed.
- Bottom line: "Loaded: <Name> <Nickname> xN · <kg> · mirror -> <id>" or "Empty · mirror -> <id>".
- Mirror, clear/block rules, year gating, presets, stacked bays, bay/buoy pop-up: unchanged from 3.4.2.

## 4. Names
- Everywhere: the game's own Name / Nickname / Type (the same resolver the game uses, e.g.
  WeaponReportViewModel.ResolveAmmoDisplayName). Find how Euromod/mod weapons resolve (no ammunition_names in mod folders
  was found); fall back to the sheet label. No invented short forms.

## 5. Hover
- Noesis ToolTip following the mouse: full name + count ("GBU-53 StormBreaker x4"), "Empty", "Blocked by L7, L5",
  types "Guided Bomb: GBU-24 Paveway III, ...", unavailable "... — from 2026". Also on dimmed items.
- Status bar line at the same time: station, full name, weight, "right-click: reference sheet".

## 6. Right-click = game reference sheet
- On a family button, version button, station square or close-up box: open the game's weapon reference window for that
  exact version (station: the loaded store; rack: the weapon, not the rack), as WeaponReportAmmoRow.OpenReference does:
  EncyclopedicDataManager.Instance.WeaponMuseumEntries.FirstOrDefault(x => x.IniRef == ammoRef) ->
  WindowHostCommands.OpenWindowCommand.Execute(new ObjectWeaponInformationViewModel(uiElement, entry), uiElement).
- No entry: status line "No reference sheet for <name>". Empty station: nothing. Right-click never changes the loadout.

## 7. Resizable window
- Unit Status is resizable (min 540x340, default 980x660). Station row fixed and centred; close-up takes the remaining
  height; type and store lists = WrapPanel inside a vertical ScrollViewer (wrap to the width, scroll when taller).

## 8. Data check (report only, fix if it is a generator bug)
- F/A-18E: AIM-120 on Left 4 blocks Left 2, but Right 4 does not block Right 2. Check the sheet/geometry; mirrored stations
  should block symmetrically unless the geometry really differs.

## 9. Deliver
- Version 3.4.3 (no suffix). Tests for: type grouping/order, family split, latest-in-year pick, single-type skip,
  icon lookup + fallback, name resolution fallback, reference lookup (entry / no entry / rack). Update TESTPLAN.md.
- Report: what changed, tests, sha256 of the DLL, the icon count shipped, anything the game data didn't support. Do NOT install.
