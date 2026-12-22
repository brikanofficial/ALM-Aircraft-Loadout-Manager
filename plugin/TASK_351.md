# TASK_351 - hover preview: hatch the loaded stations a pick would clear

Owner: plugin UI (Core/Editor.cs, Core/Picking.cs if needed, Game/LoadoutView.cs, tests). Do NOT touch Sheet.cs,
PalletSplit.cs or the alm2 generator (TASK_350 works there at the same time). Do not install into the game folder
and do not write to plugin/dist: the lead integrates. Build into your OWN folder (e.g.
-p:BaseIntermediateOutputPath=$HOME/alm351/obj/ -p:OutputPath=$HOME/alm351/bin/), never ~/alm2build; run the tests
the same way (tests/Alm.Tests.csproj). .NET 8 at ~/.dotnet/dotnet. rm is not permitted. Read PROGRESS.md,
TASK_343.md / TASK_344.md (close-up, hover, status bar) and TASK_348.md first.

User request: "add a crosshatch highlight to a currently equipped weapon/equipment station if the weapon selection
the mouse is currently hovering over will remove it due to blocking rules."

1. While the mouse is over a control that would load a store into a station (the version buttons of the store page;
   any other pick control in the close-up or the internal stores window that loads a store on click), compute
   the stations that the click would empty (or change) as a SIDE EFFECT: blocking clears (Picking.Clears / the
   editor's own pick path, including stock-pair exemptions), stations sharing a game station (merged squares such
   as F-14 L2/3), and the side effects of the mirror pick when Mirror is ticked. Not counted: the target station
   itself and the mirror target (their store is simply replaced). Use a dry run of the real pick path on a copy of
   the editor state and diff, so the preview can never disagree with what the click does.
2. Draw each such loaded square with a crosshatch overlay - a red diagonal hatch over the square (icon still
   visible), clearly different from the grey hatch of blocked empty squares - in the station row and in the
   close-up's station / side-slot squares. Remove it on mouse leave, after the click, and on any rebuild.
3. The status bar line for the hovered button adds which stations it would clear, e.g. "... - clears Left 3,
   Left 5".
4. xUnit tests for the dry-run (Core): a clear by conflict, a merged-square clear, a mirror side effect, a stock
   pair that does not clear, an empty result. Keep every existing test passing.
5. REPORT_351.md in plugin/: what changed, how it was tested, anything to check in game.
