# Aircraft Loadout Manager (ALM) - plugin source

Source of the two DLLs the Sea Power mod "Aircraft Loadout Manager" ships:

- `AircraftLoadoutManager.Core.dll` (`AlmCore.csproj`, `src/Core`): the game-independent part - reading ALM's aircraft
  sheets, the loadout rules and the editor logic. It references nothing but .NET.
- `AircraftLoadoutManager.dll` (`Alm.csproj`, `src/Game`): the part that talks to the game - the loadout window and
  applying a custom loadout to an aircraft.

Each tag (`v2.0.7`, ...) is the source of the release with that version number.

## What the plugin does and does not do

- It reads and writes only its own files: ALM's data shipped with the mod, and the player's saved loadouts and settings.
- It makes no network connections and starts no other programs.
- It contains no game code. The game's own assemblies are referenced at build time from your installed copy of the
  game and are not part of this repository.

## Building

Needs Windows, the .NET 8 SDK, an installed copy of Sea Power with BepInEx, and two Workshop items the mod depends on:
R.A.T.S. Keel (3835527459, provides Anchor Chain) and Controls & Settings (3839698527).

    .\build.ps1 plugin

The script finds the game in the usual Steam folders, or set `ALM2_GAME` to the game folder and `ALM2_WORKSHOP` to
`steamapps\workshop\content\1286220`. It copies the reference assemblies to `%USERPROFILE%\alm2build\refs` (set
`ALM_OUT` for another folder), builds both projects and puts the two DLLs in `dist_test`. Nothing is written to the
game folder.

`.\build.ps1 test` runs the unit tests of `src/Core` (`tests/`); they need no game.

The build uses [Krafs.Publicizer](https://github.com/krafs/Publicizer) to reach non-public members of the game's
script assembly at compile time, as BepInEx plugins commonly do.

## License

ALM is open for noncommercial use: you may use, study, change and share it, but not sell it or use it commercially
without the author's written permission. The code is under the PolyForm Noncommercial License 1.0.0; the models,
textures, data, research and documentation are under Creative Commons BY-NC 4.0. See [LICENSE.md](LICENSE.md).
