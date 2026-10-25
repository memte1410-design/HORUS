# Claude Code: horus -> original windows-mcp (E:\MCP\windows-mcp). Undo of switch-to-horus.ps1.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
claude mcp remove horus -s user
claude mcp add windows-mcp -s user -e ANONYMIZED_TELEMETRY=false -e POSTHOG_API_KEY= -- E:\MCP\windows-mcp\.venv\Scripts\windows-mcp.exe serve
& "$root\.venv\Scripts\python.exe" "$root\scripts\permissions.py" windows-mcp
if ($LASTEXITCODE) { throw "izinler guncellenemedi" }
"windows-mcp geri yuklendi. Claude Code'da /mcp ile yeniden baglan."
