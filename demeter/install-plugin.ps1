param([string]$DemeterCodexHome)
$ErrorActionPreference = 'Stop'
$installer = Join-Path $PSScriptRoot 'scripts/setup.py'
if ($DemeterCodexHome) {
    & python $installer --codex-home $DemeterCodexHome
} else {
    & python $installer
}
if ($LASTEXITCODE -ne 0) { throw 'Demeter installation failed.' }
