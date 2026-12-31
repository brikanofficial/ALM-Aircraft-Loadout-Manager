# Aircraft Loadout Manager (ALM) - source

Everything the Sea Power mod "Aircraft Loadout Manager" is made from: the plugin's code, the tools that write the
mod's data files, ALM's own models, and the research behind the data.

The mod, its plugin source and the research are those of **version 2.0.8** (December 28, 2026). The generator, the tools, the tests
and the model sources are still those of 2.0.7; the table below says which is which.

## The plugin (the two DLLs)

`plugin/` holds the C# source of the two DLLs the mod ships:

- `AircraftLoadoutManager.Core.dll` (`plugin/AlmCore.csproj`, `plugin/src/Core`): the game-independent part - reading
  ALM's aircraft sheets, the loadout rules and the editor logic. It references nothing but .NET.
- `AircraftLoadoutManager.dll` (`plugin/Alm.csproj`, `plugin/src/Game`): the part that talks to the game - the loadout
  window and applying a custom loadout to an aircraft.

What the plugin does and does not do:

- It reads and writes only its own files: ALM's data shipped with the mod, and the player's saved loadouts and settings.
- It makes no network connections and starts no other programs.
- It contains no game code. The game's own assemblies are referenced at build time from your installed copy of the
  game and are not part of this repository.

Building needs Windows, the .NET 8 SDK, an installed copy of Sea Power with BepInEx, and two Workshop items the mod
depends on: R.A.T.S. Keel (3835527459, provides Anchor Chain) and Controls & Settings (3839698527).

    cd plugin
    .\build.ps1 plugin

The script finds the game in the usual Steam folders, or set `ALM2_GAME` to the game folder and `ALM2_WORKSHOP` to
`steamapps\workshop\content\1286220`. It copies the reference assemblies to `%USERPROFILE%\alm2build\refs` (set
`ALM_OUT` for another folder), builds both projects and puts the two DLLs in `plugin\dist_test`. Nothing is written to
the game folder. `.\build.ps1 test` runs the unit tests of `src/Core`; they need no game.

The two DLLs as the mod ships them are in `mod/Aircraft Loadout Manager/`, so they can be inspected without building or installing
anything. They are built from exactly this source: on December 29, 2026 a build from this repository gave the same two files, byte
for byte. To repeat that, set the build stamp first (.NET SDK 11.0.101 and game build 0.9.3-261216b were used):

    $env:SourceRevisionId = "1af0defb681874df5a2df64b63707e987055cbb4"
    .\build.ps1 plugin

The build uses [Krafs.Publicizer](https://github.com/krafs/Publicizer) to reach non-public members of the game's
script assembly at compile time, as BepInEx plugins commonly do.

## The data the mod ships

The mod's aircraft sheets (one JSON file per aircraft: stations, weapons, counts, racks) are written by the Python
package `alm2/` from the installed game and the installed aircraft mods. `FORMAT.md` describes the sheet format.

| Folder | What it is | Version |
|---|---|---|
| `mod/Aircraft Loadout Manager/` | the mod as it is installed: the two DLLs, aircraft sheets, ALM's own models and textures, their config files, icons | 2.0.8 |
| `mod/based-on-other-mods/` | the 200 weapon files that are not in `mod/`: where each one comes from and what ALM changed | 2.0.8 |
| `plugin/` | the source of the two DLLs | 2.0.8 |
| `FORMAT.md` | the format of the aircraft sheets | 2.0.8 |
| `research/` | the research behind weapons, racks, dates and operators, with its source lists; the newest weapon reference workbooks are in `research/weapons/reference/2026-12-28/` | 2.0.8 |
| `alm2/` | the sheet generator (`python -m alm2 ...`) and its own data tables (`alm2/data`) | 2.0.7 |
| `tools/`, `tests/` | build, release and maintenance scripts; the generator's tests | 2.0.7 |
| `tools/dll/` | the tools used to read DLLs, for example to see what a new game build changes; [its README](tools/dll/README.md) says what each one does and how to run it | December 31, 2026 |
| `payload/`, `additions/`, `overlays/` | the parts of the mod the generator and the release tool put together; `mod/` holds the current ones | 2.0.7 |
| `models/` | how ALM's own 3D models were made: scripts, notes and Blender sources | 2.0.7 |

## What is not here

- The game's files and assemblies, and files of other mods. The generator reads them from your own installation.
- 200 weapon INI files of the installed mod (`ammunition/`), so `mod/` alone is not complete. ALM made them from weapon files of
  other mods or of the base game, and what ALM did not change in them is still the original authors' work. So they are not published
  here under ALM's license. [mod/based-on-other-mods/](mod/based-on-other-mods/README.md) lists each file with its original mod and
  authors, and shows ALM's own values.
- Packaged model zips, exported previews and work textures (the shipped models and textures are in `mod/`).
- Pages, photos and documents that belong to others. [research/SOURCES.md](research/SOURCES.md) links every source; copies are
  included only where the work is in the public domain or its license allows it.

## License

ALM is open for noncommercial use: you may use, study, change and share it, but not sell it or use it commercially
without the author's written permission. The code is under the PolyForm Noncommercial License 1.0.0; the models,
textures, data, research and documentation are under Creative Commons BY-NC 4.0. See [LICENSE.md](LICENSE.md).
