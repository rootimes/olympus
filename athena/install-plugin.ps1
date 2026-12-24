# Install/refresh the Athena plugin and its dedicated CLI profile.
param([string]$AthenaCodexHome)
$ErrorActionPreference = 'Stop'
$installer = Join-Path $PSScriptRoot 'scripts/install_plugin.py'
if ($AthenaCodexHome) {
    & python $installer --codex-home $AthenaCodexHome
} else {
    & python $installer
}
if ($LASTEXITCODE -ne 0) { throw 'Athena plugin installation failed.' }
