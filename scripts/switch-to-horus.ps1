# Claude Code: windows-mcp -> horus. Backs up both config files first.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$bak = Join-Path $root ("backup\" + (Get-Date -Format 'yyyy-MM-dd_HHmmss'))
New-Item -ItemType Directory -Force $bak | Out-Null
Copy-Item "$env:USERPROFILE\.claude.json", "$env:USERPROFILE\.claude\settings.json" $bak
claude mcp remove windows-mcp -s user
claude mcp add horus -s user -- "$root\.venv\Scripts\horus.exe" serve
& "$root\.venv\Scripts\python.exe" "$root\scripts\permissions.py" horus
if ($LASTEXITCODE) { throw "izinler guncellenemedi" }
"HORUS etkin. Yedek: $bak. Claude Code'da /mcp ile yeniden baglan."
