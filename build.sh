#!/usr/bin/env bash
# Builds the plugin and runs the unit tests. Intermediate files go to ~/alm2build (never into the game folder).
# Usage: ./build.sh [plugin|test|check|all]   (default all; check = the game build 261116 check of an already built plugin). Needs the .NET 8 SDK in ~/.dotnet and the game references in ~/clm/refs.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
out="${ALM_OUT:-$HOME/alm2build}"   # ALM_OUT: build somewhere else (then dist/ is left alone)
dn="$HOME/.dotnet/dotnet"
what="${1:-all}"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
if [ "$what" = plugin ] || [ "$what" = all ]; then
  # 3.7.11: the game-independent library first (own obj folder), then the plugin against it
  "$dn" build "$here/AlmCore.csproj" -c Release -nologo -v q \
     -p:BaseIntermediateOutputPath="$out/cobj/" -p:MSBuildProjectExtensionsPath="$out/cobj/" -p:OutputPath="$out/bin/"
  "$dn" build "$here/Alm.csproj" -c Release -nologo -v q \
     -p:BaseIntermediateOutputPath="$out/obj/" -p:MSBuildProjectExtensionsPath="$out/obj/" -p:OutputPath="$out/bin/" \
     -p:CoreDll="$out/bin/AircraftLoadoutManager.Core.dll"
  check=yes
fi
if [ "$what" = check ] || [ -n "$check" ]; then
  # 2026-12-12 (Brikan: one ALM for game builds 261116 and 261204): the plugin must not name a member that game build 261116 (the
  # Default Public Version of Nov 16) lacks, outside its guarded code - Mono fails the whole method on that build (tools/GameRefCheck).
  # Before dist/ is touched, so a plugin that fails it never gets there.
  if [ -d "$here/game_refs/261116" ]; then
    "$dn" build "$here/tools/GameRefCheck/GameRefCheck.csproj" -c Release -nologo -v q -o "$out/grc" \
       -p:BaseIntermediateOutputPath="$out/grcobj/" -p:MSBuildProjectExtensionsPath="$out/grcobj/" >/dev/null
    if ! "$dn" "$out/grc/GameRefCheck.dll" "$out/bin/AircraftLoadoutManager.dll" "$here/game_refs/261116" \
         --search "$HOME/clm/refs" --allow Alm.GameBeta --allow Alm.PylonTank > "$out/gamerefcheck.txt"; then
      cat "$out/gamerefcheck.txt"; echo "FAILED: the plugin names game members that build 261116 lacks (above)"; exit 1
    fi
    echo "game build 261116: $(tail -n 1 "$out/gamerefcheck.txt")"
  fi
fi
if [ -n "$check" ]; then
  if [ -z "$ALM_OUT" ]; then
    cp "$out/bin/AircraftLoadoutManager.dll" "$out/bin/AircraftLoadoutManager.Core.dll" "$here/dist/"
    echo "plugin -> $here/dist/AircraftLoadoutManager.dll + AircraftLoadoutManager.Core.dll"
  else
    echo "plugin -> $out/bin/AircraftLoadoutManager.dll + AircraftLoadoutManager.Core.dll"
  fi
fi
if [ "$what" = test ] || [ "$what" = all ]; then
  "$dn" test "$here/tests/Alm.Tests.csproj" -nologo -v q \
     -p:BaseIntermediateOutputPath="$out/tobj/" -p:MSBuildProjectExtensionsPath="$out/tobj/" -p:OutputPath="$out/tbin/"
fi
