# Aircraft Loadout Manager (ALM) - source

Everything the Sea Power mod "Aircraft Loadout Manager" is made from: the plugin's code, the tools that write the
mod's data files, ALM's own models, and the research behind the data.

The `main` branch is the released version (each release has a tag, `v2.0.7`, ...). Work on the next version is on a
`next-*` branch.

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

The build uses [Krafs.Publicizer](https://github.com/krafs/Publicizer) to reach non-public members of the game's
script assembly at compile time, as BepInEx plugins commonly do.

## The data the mod ships

The mod's aircraft sheets (one JSON file per aircraft: stations, weapons, counts, racks) are written by the Python
package `alm2/` from the installed game and the installed aircraft mods. `FORMAT.md` describes the sheet format,
`DESIGN.md` the approach.

| Folder | What it is |
|---|---|
| `alm2/` | the sheet generator (`python -m alm2 ...`) and its own data tables (`alm2/data`) |
| `tools/` | build, release and maintenance scripts |
| `tests/` | the generator's tests |
| `storecheck/`, `storecheck_tests/` | the store check: does each load hang on its rack and leave the aircraft cleanly |
| `payload/`, `additions/`, `overlays/` | files the mod ships as they are: ALM's own racks, pylons, bombs and their config |
| `models/` | how ALM's own 3D models were made: scripts, notes and Blender sources |
| `research/` | the research behind weapons, racks, dates and operators, with its source lists |
| `docs/`, `notes/`, `*.md` | design notes and task reports |

## What is not here

- The game's files and assemblies, and files of other mods. The generator reads them from your own installation.
- The generated aircraft sheets. They are in the released mod and are rebuilt by `python -m alm2 build`.
- Packaged model zips, exported previews and work textures (the shipped models and textures are in `payload/`).
- Pages, photos and documents that belong to others. [research/SOURCES.md](research/SOURCES.md) links every source; copies are
  included only where the work is in the public domain or its license allows it.

## License

ALM is open for noncommercial use: you may use, study, change and share it, but not sell it or use it commercially
without the author's written permission. The code is under the PolyForm Noncommercial License 1.0.0; the models,
textures, data, research and documentation are under Creative Commons BY-NC 4.0. See [LICENSE.md](LICENSE.md).
