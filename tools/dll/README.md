# Tools that read DLLs

Made for this project, to see what a new build of the game changes for the plugin and to check ALM's own DLLs. They only read a
DLL and never run it. No output is included here: what they print about the game or another mod belongs to its authors.

The Python tools need Python 3 and no packages. Run them from this folder, or keep them together in one folder.

| Tool | What it does | How to run it |
|---|---|---|
| `il_summary.py` | summary of a DLL: types, fields, a hash per method, the texts it uses and the INI values it reads | `python il_summary.py <dll> <out.json.gz> [--listing <new folder>]` |
| `il_diff.py` | compares two summaries: what was added, removed or changed | `python il_diff.py <old.json.gz> <new.json.gz> <out folder> [<old listing> <new listing>]` |
| `il_diff_via_older.py` | the same per method, when the old DLL is gone but an even older listing was kept | `python il_diff_via_older.py <older.json.gz> <old.json.gz> <new.json.gz> <older listing> <new listing> <out folder>` |
| `il_dump.py` | prints the instructions (IL) of one method | `python il_dump.py <dll> "Namespace.Type::Method"` |
| `il_signatures.py` | parameters and return types of all methods, and what differs between two builds | `python il_signatures.py make <dll> <out.json.gz>`, then `python il_signatures.py diff <old.json.gz> <new.json.gz>` |
| `il_enums.py` | enum members with their values, and what differs between two builds | `python il_enums.py make <dll> <out.json.gz>`, then `python il_enums.py diff <old.json.gz> <new.json.gz>` |
| `find_strings.ps1` | lists the methods that use a given text | `.\find_strings.ps1 -Dll <dll> -Text <text> -Cecil <Mono.Cecil.dll>` |

Three more are part of the plugin's source and need the .NET 8 SDK:

| Tool | What it does | How to run it |
|---|---|---|
| [`GameRefCheck`](../../plugin/tools/GameRefCheck/Program.cs) | lists what a plugin DLL uses that a given game build doesn't have; also finds the methods that use a given member | `dotnet run --project plugin/tools/GameRefCheck -- <plugin.dll> <folder with the game's DLLs>` or `... -- find <dll> <text>` |
| [`MemberList`](../../plugin/tools/MemberList/Program.cs) | lists the members of the named types in a DLL | `dotnet run --project plugin/tools/MemberList -- <dll> <TypeName>` |
| [`PeInspect.cs`](../../plugin/tests/PeInspect.cs) | the unit tests use it to check ALM's built DLL | runs with the plugin's tests |

To read a DLL as C#, use [ILSpy](https://github.com/icsharpcode/ILSpy), a separate program that is not included here. `find_strings.ps1`
and `GameRefCheck` use [Mono.Cecil](https://github.com/jbevain/cecil), which is not included either.
