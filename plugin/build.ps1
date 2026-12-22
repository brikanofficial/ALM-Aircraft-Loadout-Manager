# Windows counterpart of build.sh (2026-12-15: builds moved from the cloud VM to Brikan's PC).
# Builds the plugin and runs the unit tests. Intermediate files go to $env:ALM_OUT (default C:\Users\<you>\alm2build), never into
# the game folder or the synced folder.
# Usage: .\build.ps1 [plugin|test|check|all]   (default all; check = the game build 261116 check of an already built plugin)
# The game references are assembled from the installed game (read-only) into $out\refs: Sea Power_Data\Managed without the .NET
# framework assemblies, plus BepInEx's core (0Harmony, BepInEx). The game folder is found as alm2\config.py finds it ($env:ALM2_GAME
# first). Controls & Settings comes from the Workshop folder ($env:ALM2_WORKSHOP). The two DLLs end up in plugin\dist_test.
param([ValidateSet("plugin", "test", "check", "all")][string]$What = "all")
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$out = if ($env:ALM_OUT) { $env:ALM_OUT } else { Join-Path $env:USERPROFILE "alm2build" }
$dn = (Get-Command dotnet -ErrorAction SilentlyContinue).Source
if (-not $dn) { $dn = "C:\Program Files\dotnet\dotnet.exe" }
$env:DOTNET_CLI_TELEMETRY_OPTOUT = "1"; $env:DOTNET_NOLOGO = "1"

function Find-Game {
    if ($env:ALM2_GAME) { return $env:ALM2_GAME }
    foreach ($g in "D:\SteamLibrary\steamapps\common\Sea Power", "C:\Program Files (x86)\Steam\steamapps\common\Sea Power") { if (Test-Path -LiteralPath $g) { return $g } }
    throw "Sea Power not found: set ALM2_GAME to the game folder"
}
function Find-Workshop {
    if ($env:ALM2_WORKSHOP) { return $env:ALM2_WORKSHOP }
    return Join-Path (Split-Path (Split-Path (Find-Game) -Parent) -Parent) "workshop\content\1286220"
}
function Invoke-Dotnet { & $dn @args; if ($LASTEXITCODE -ne 0) { throw "dotnet $($args[0]) failed (exit $LASTEXITCODE)" } }

# the game's assemblies, without the .NET framework ones the SDK brings itself
function Update-Refs {
    $game = Find-Game
    $refs = Join-Path $out "refs"
    New-Item -ItemType Directory -Force $refs | Out-Null
    $skip = '^(mscorlib|netstandard|System(\..*)?|Microsoft\..*|Mono\.Security|Sentry\.System\..*)\.dll$'
    $src = @(Get-ChildItem -LiteralPath (Join-Path $game "Sea Power_Data\Managed") -Filter *.dll | Where-Object { $_.Name -notmatch $skip })
    $src += Get-ChildItem -LiteralPath (Join-Path $game "BepInEx\core") -Filter *.dll | Where-Object { $_.Name -in "0Harmony.dll", "BepInEx.dll" }
    # Anchor Chain (AnchorChain 1.1.0.0) as R.A.T.S. Keel (Workshop 3835527459) ships it: lib\AnchorChain.keel.bin
    $ac = Join-Path (Find-Workshop) "3835527459\lib\AnchorChain.keel.bin"
    if (-not (Test-Path -LiteralPath $ac)) { throw "Anchor Chain not found: $ac (is R.A.T.S. Keel subscribed?)" }
    $src += Get-Item -LiteralPath $ac
    foreach ($f in $src) {
        $dst = Join-Path $refs ($(if ($f.Name -eq "AnchorChain.keel.bin") { "AnchorChain.dll" } else { $f.Name }))
        if (-not (Test-Path -LiteralPath $dst) -or (Get-Item -LiteralPath $dst).Length -ne $f.Length -or (Get-Item -LiteralPath $dst).LastWriteTimeUtc -ne $f.LastWriteTimeUtc) {
            Copy-Item -LiteralPath $f.FullName -Destination $dst
        }
    }
    return $refs
}

$check = $false
if ($What -in "plugin", "all") {
    $refs = Update-Refs
    $controls = Join-Path (Find-Workshop) "3839698527\Controls.dll"
    # the game-independent library first (own obj folder), then the plugin against it
    Invoke-Dotnet build "$here\AlmCore.csproj" -c Release -nologo -v q "-p:BaseIntermediateOutputPath=$out\cobj\" "-p:MSBuildProjectExtensionsPath=$out\cobj\" "-p:OutputPath=$out\bin\"
    Invoke-Dotnet build "$here\Alm.csproj" -c Release -nologo -v q "-p:BaseIntermediateOutputPath=$out\obj\" "-p:MSBuildProjectExtensionsPath=$out\obj\" "-p:OutputPath=$out\bin\" `
        "-p:CoreDll=$out\bin\AircraftLoadoutManager.Core.dll" "-p:RefsDir=$refs" "-p:ControlsDll=$controls"
    $check = $true
}
if ($What -eq "check" -or $check) {
    # one ALM for game builds 261116 and 261204: the plugin must not name a member build 261116 lacks outside its guarded code
    # (tools/GameRefCheck). Before dist_test is touched, so a plugin that fails it never gets there.
    if (Test-Path -LiteralPath "$here\game_refs\261116") {
        Invoke-Dotnet build "$here\tools\GameRefCheck\GameRefCheck.csproj" -c Release -nologo -v q -o "$out\grc" "-p:BaseIntermediateOutputPath=$out\grcobj\" "-p:MSBuildProjectExtensionsPath=$out\grcobj\" | Out-Null
        & $dn "$out\grc\GameRefCheck.dll" "$out\bin\AircraftLoadoutManager.dll" "$here\game_refs\261116" --search (Join-Path $out "refs") --allow Alm.GameBeta --allow Alm.PylonTank > "$out\gamerefcheck.txt"
        if ($LASTEXITCODE -ne 0) { Get-Content "$out\gamerefcheck.txt"; throw "FAILED: the plugin names game members that build 261116 lacks (above)" }
        "game build 261116: " + (Get-Content "$out\gamerefcheck.txt" -Tail 1)
    }
    $dist = Join-Path $here "dist_test"
    New-Item -ItemType Directory -Force $dist | Out-Null
    Copy-Item -LiteralPath "$out\bin\AircraftLoadoutManager.dll", "$out\bin\AircraftLoadoutManager.Core.dll" -Destination $dist
    "plugin -> $dist\AircraftLoadoutManager.dll + AircraftLoadoutManager.Core.dll"
}
if ($What -in "test", "all") {
    Invoke-Dotnet test "$here\tests\Alm.Tests.csproj" -nologo -v q "-p:BaseIntermediateOutputPath=$out\tobj\" "-p:MSBuildProjectExtensionsPath=$out\tobj\" "-p:OutputPath=$out\tbin\"
}
