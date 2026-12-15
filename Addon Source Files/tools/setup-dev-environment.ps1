# Bedrock add-on dev environment setup (safe to run more than once)
#   .\tools\setup-dev-environment.ps1
#   .\tools\setup-dev-environment.ps1 -ReferenceRoot "D:\Reference"
#
# What it does:
#   1. Checks Git, Node.js and VS Code are installed.
#   2. Installs the VS Code extensions (any that fail are listed at the end, nothing stops).
#   3. Clones (or updates) read-only reference repos into the Reference folder, OUTSIDE this repo.
#   4. Writes .vscode\settings.json so VS Code checks this pack's JSON against Mojang's schemas.
# If PowerShell says "running scripts is disabled", run once:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
param(
    [string]$ReferenceRoot = (Join-Path $env:USERPROFILE "Documents\GitHub\Reference")
)
$ErrorActionPreference = "Continue"
$project = Split-Path $PSScriptRoot -Parent
$problems = New-Object System.Collections.Generic.List[string]
function Step($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Step "1. Checking tools"
foreach ($t in @(
    @{ Cmd = "git";  Fix = "Install Git:  winget install Git.Git" },
    @{ Cmd = "node"; Fix = "Install Node.js LTS:  winget install OpenJS.NodeJS.LTS   (then open a NEW terminal)" },
    @{ Cmd = "code"; Fix = "VS Code's 'code' command is missing. In VS Code press Ctrl+Shift+P and run: Shell Command: Install 'code' command in PATH" })) {
    if (Have $t.Cmd) { Write-Host "  ok: $($t.Cmd)" } else { Write-Host "  MISSING: $($t.Cmd)" -ForegroundColor Yellow; Write-Host "    $($t.Fix)"; $problems.Add("missing $($t.Cmd): $($t.Fix)") }
}

Step "2. VS Code extensions"
if (Have "code") {
    $exts = @(
        @{ Id = "mojang-studios.minecraft-debugger"; Name = "Minecraft Bedrock Edition Debugger (official)" },
        @{ Id = "BlockceptionLtd.blockceptionvscodeminecraftbedrockdevelopmentextension"; Name = "Blockception's Minecraft Bedrock Development" },
        @{ Id = "destruc7i0n.vscode-bedrock-definitions"; Name = "Bedrock Definitions" }
    )
    foreach ($e in $exts) {
        Write-Host "  installing $($e.Name)"
        & code --install-extension $e.Id --force 2>&1 | ForEach-Object { Write-Host "    $_" }
        if ($LASTEXITCODE -ne 0) { $problems.Add("extension not installed: $($e.Name) ($($e.Id)) - search for its name in the VS Code Extensions panel instead") }
    }
} else { Write-Host "  skipped (no 'code' command)" }

Step "3. Reference repos (read-only copies) in $ReferenceRoot"
if (Have "git") {
    New-Item -ItemType Directory -Force -Path $ReferenceRoot | Out-Null
    $repos = @(
        @{ Name = "bedrock-samples";                 Url = "https://github.com/Mojang/bedrock-samples.git";                 Shallow = $true  },
        @{ Name = "bedrock-schemas";                 Url = "https://github.com/Mojang/bedrock-schemas.git";                 Shallow = $true  },
        @{ Name = "minecraft-scripting-libraries";   Url = "https://github.com/Mojang/minecraft-scripting-libraries.git";   Shallow = $true  },
        @{ Name = "minecraft-debugger";              Url = "https://github.com/Mojang/minecraft-debugger.git";              Shallow = $true  },
        @{ Name = "minecraft-creator-tools";         Url = "https://github.com/Mojang/minecraft-creator-tools.git";         Shallow = $true  },
        @{ Name = "minecraft-editor";                Url = "https://github.com/Mojang/minecraft-editor.git";                Shallow = $true  },
        @{ Name = "minecraft-editor-extension-starter-kit"; Url = "https://github.com/Mojang/minecraft-editor-extension-starter-kit.git"; Shallow = $true },
        @{ Name = "minecraft-editor-extension-samples";     Url = "https://github.com/Mojang/minecraft-editor-extension-samples.git";     Shallow = $true },
        @{ Name = "EducationContent";                Url = "https://github.com/Mojang/EducationContent.git";                Shallow = $true  },
        @{ Name = "minecraft-samples";               Url = "https://github.com/RicME85/minecraft-samples.git";              Shallow = $true  },
        @{ Name = "minecraft-scripting-samples";     Url = "https://github.com/RicME85/minecraft-scripting-samples.git";    Shallow = $true  }
    )
    foreach ($r in $repos) {
        $dest = Join-Path $ReferenceRoot $r.Name
        if (Test-Path (Join-Path $dest ".git")) {
            Write-Host "  updating $($r.Name)"
            & git -C $dest pull --ff-only 2>&1 | ForEach-Object { Write-Host "    $_" }
        } else {
            Write-Host "  cloning  $($r.Name)"
            if ($r.Shallow) { & git clone --depth 1 $r.Url $dest 2>&1 | ForEach-Object { Write-Host "    $_" } }
            else            { & git clone $r.Url $dest 2>&1 | ForEach-Object { Write-Host "    $_" } }
        }
        if ($LASTEXITCODE -ne 0) { $problems.Add("repo failed: $($r.Name) ($($r.Url))") }
    }
} else { Write-Host "  skipped (no git)" }

Step "4. JSON schemas for autocomplete (this project's .vscode\settings.json)"
$schemaRepo = Join-Path $ReferenceRoot "bedrock-schemas"
$template   = Join-Path $schemaRepo "settings-template.json"
if (Test-Path $template) {
    $prefix = "./node_modules/@minecraft/bedrock-schemas/"
    $base   = ([System.Uri]((Resolve-Path $schemaRepo).Path + "\")).AbsoluteUri
    $text   = (Get-Content $template -Raw).Replace($prefix, $base)
    $vs     = Join-Path $project ".vscode"
    New-Item -ItemType Directory -Force -Path $vs | Out-Null
    $settings = Join-Path $vs "settings.json"
    if (Test-Path $settings) {
        $alt = Join-Path $vs "settings.bedrock-schemas.json"
        Set-Content -Path $alt -Value $text -Encoding UTF8
        Write-Host "  You already have .vscode\settings.json, so I did not touch it."
        Write-Host "  Merge the 'json.schemas' list from .vscode\settings.bedrock-schemas.json into it yourself."
    } else {
        Set-Content -Path $settings -Value $text -Encoding UTF8
        Write-Host "  wrote $settings"
    }
    if (-not ($text -match "file:///")) { $problems.Add("schema paths were not rewritten - check the template format") }
} else { Write-Host "  skipped: bedrock-schemas not cloned"; $problems.Add("schemas not set up (bedrock-schemas missing)") }

Step "Done"
if ($problems.Count -eq 0) { Write-Host "Everything finished with no problems." -ForegroundColor Green }
else { Write-Host "These need attention:" -ForegroundColor Yellow; $problems | ForEach-Object { Write-Host "  - $_" } }
Write-Host ""
Write-Host "Reference repos: $ReferenceRoot"
Write-Host "Restart VS Code, then open any entity .json in BedrockSeer_RP to see the schema checks."
