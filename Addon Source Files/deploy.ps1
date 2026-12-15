# Bedrock Seer - deploy helper
#   .\deploy.ps1          copy the pack into Minecraft's development_resource_packs folder
#   .\deploy.ps1 -Log     also copy the newest Content Log into .\logs\latest-content-log.txt
# If PowerShell says "running scripts is disabled", run this once first:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
param([switch]$Log)
$ErrorActionPreference = "Stop"

# Current (GDK) Minecraft installs live under Roaming\Minecraft Bedrock; the old Store (UWP) install is under Local\Packages.
$roaming = Join-Path $env:APPDATA "Minecraft Bedrock"
$candidates = @(
    @{ Name = "Minecraft Bedrock (current)"; Mojang = (Join-Path $roaming "Users\Shared\games\com.mojang"); Logs = (Join-Path $roaming "logs") },
    @{ Name = "Minecraft Bedrock Preview";   Mojang = (Join-Path $env:APPDATA "Minecraft Bedrock Preview\Users\Shared\games\com.mojang"); Logs = (Join-Path $env:APPDATA "Minecraft Bedrock Preview\logs") },
    @{ Name = "Minecraft (old Store/UWP)";   Mojang = (Join-Path $env:LOCALAPPDATA "Packages\Microsoft.MinecraftUWP_8wekyb3d8bbwe\LocalState\games\com.mojang"); Logs = (Join-Path $env:LOCALAPPDATA "Packages\Microsoft.MinecraftUWP_8wekyb3d8bbwe\LocalState\logs") }
)
$target = $candidates | Where-Object { Test-Path $_.Mojang } | Select-Object -First 1
if (-not $target) {
    Write-Host "Could not find a Minecraft data folder. Looked in:"
    $candidates | ForEach-Object { Write-Host "  $($_.Mojang)" }
    throw "Open Minecraft once, then try again, or tell Claude where your com.mojang folder is."
}
Write-Host "Using: $($target.Name)"

$dev = Join-Path $target.Mojang "development_resource_packs\BedrockSeer_RP"
$src = Join-Path $PSScriptRoot "BedrockSeer_RP"
if (-not (Test-Path $src)) { throw "Pack folder not found: $src" }
# The pack was called ArmorStandMarkers_RP before v1.1.8. It has the same UUID, so remove the old copy.
$old = Join-Path $target.Mojang "development_resource_packs\ArmorStandMarkers_RP"
if (Test-Path $old) { Remove-Item $old -Recurse -Force; Write-Host "Removed old copy: $old" }
robocopy $src $dev /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
Write-Host "Pack copied to $dev"

if ($Log) {
    $logDir = $target.Logs
    if (Test-Path $logDir) {
        $newest = Get-ChildItem $logDir -File -Filter "ContentLog*.txt" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($newest) {
            $out = Join-Path $PSScriptRoot "logs"
            New-Item -ItemType Directory -Force -Path $out | Out-Null
            Copy-Item $newest.FullName (Join-Path $out "latest-content-log.txt") -Force
            Write-Host "Copied log: $($newest.Name)"
        } else { Write-Host "No log files found in $logDir" }
    } else { Write-Host "Log folder not found: $logDir (turn on Content Log File in Settings > Creator)" }
}
