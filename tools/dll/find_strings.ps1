# Lists every method of a .NET DLL that uses one of the given texts, for example the name of an INI key.
# usage: .\find_strings.ps1 -Dll <assembly.dll> -Text <text>[,<text>...] [-Cecil <path of Mono.Cecil.dll>]
# The texts must match in full (upper and lower case count as the same). Mono.Cecil.dll comes with BepInEx; without -Cecil the script takes the
# one in the game folder named by the environment variable ALM2_GAME. The DLL is only read, never run.
param([Parameter(Mandatory)][string]$Dll, [Parameter(Mandatory)][string[]]$Text, [string]$Cecil)
if (-not $Cecil) { if (-not $env:ALM2_GAME) { throw 'Give -Cecil, or set ALM2_GAME to the game folder.' }; $Cecil = Join-Path $env:ALM2_GAME 'BepInEx\core\Mono.Cecil.dll' }
Add-Type -Path (Resolve-Path $Cecil).Path
$module = [Mono.Cecil.ModuleDefinition]::ReadModule((Resolve-Path $Dll).Path)
$found = foreach ($type in $module.GetTypes()) { foreach ($method in $type.Methods) { if (-not $method.HasBody) { continue }
  foreach ($i in $method.Body.Instructions) { if ($i.OpCode.Name -eq 'ldstr' -and $Text -contains $i.Operand) { "$($type.FullName)::$($method.Name) <- $($i.Operand)" } } } }
$module.Dispose()
$found | Select-Object -Unique
