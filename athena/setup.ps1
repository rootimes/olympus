# From the repository root: .\athena\setup.ps1
# Check an existing installation without changing it: .\athena\setup.ps1 -ValidateOnly
param(
    [string]$AthenaCodexHome = $(if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }),
    [switch]$ValidateOnly
)

$ErrorActionPreference = 'Stop'
$athenaRoot = [IO.Path]::GetFullPath($PSScriptRoot)
$repositoryRoot = [IO.Path]::GetFullPath((Join-Path $athenaRoot '..'))
$projectCodex = Join-Path $repositoryRoot '.codex'
$profileLink = Join-Path $projectCodex 'profiles\athena'
$profileFile = Join-Path $athenaRoot 'athena.config.toml'
$userCodex = [IO.Path]::GetFullPath($AthenaCodexHome)
$userProfileFile = Join-Path $userCodex 'athena.config.toml'
$userConfigFile = Join-Path $userCodex 'config.toml'

$skills = @(
    @{ Name = 'create-dev-ticket'; Source = 'skills\actions\create-dev-ticket' },
    @{ Name = 'work-items'; Source = 'skills\flows\work-items' },
    @{ Name = 'assign-task'; Source = 'skills\actions\assign-task' }
)

function Get-ExistingItem([string]$Path) {
    Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
}

function Assert-DirectoryOrMissing([string]$Path) {
    $item = Get-ExistingItem $Path
    if ($item -and (-not $item.PSIsContainer -or $item.LinkType)) {
        throw "Expected a regular directory or no item at: $Path"
    }
    if ($ValidateOnly -and -not $item) { throw "Missing directory: $Path" }
}

function Assert-JunctionOrMissing([string]$Path, [string]$Target) {
    $item = Get-ExistingItem $Path
    if (-not $item) {
        if ($ValidateOnly) { throw "Missing junction: $Path" }
        return
    }
    $actual = [IO.Path]::GetFullPath([string]$item.Target).TrimEnd('\')
    $expected = [IO.Path]::GetFullPath($Target).TrimEnd('\')
    if ($item.LinkType -ne 'Junction' -or -not [string]::Equals($actual, $expected, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Existing path is not the expected junction: $Path (expected target: $Target)"
    }
}

function Read-SkillOverrides([string]$Content) {
    $blocks = [regex]::Matches($Content, '(?ms)^[ \t]*\[\[skills\.config\]\][ \t]*(?<body>.*?)(?=^[ \t]*\[|\z)')
    foreach ($block in $blocks) {
        $body = $block.Groups['body'].Value
        $pathMatch = [regex]::Match($body, '(?m)^[ \t]*path[ \t]*=[ \t]*(?<quote>["''])(?<value>.*?)\k<quote>[ \t]*(?:#.*)?$')
        $enabledMatch = [regex]::Match($body, '(?m)^[ \t]*enabled[ \t]*=[ \t]*(?<value>true|false)[ \t]*(?:#.*)?$')
        if (-not $pathMatch.Success -or -not $enabledMatch.Success) {
            throw 'An existing [[skills.config]] block has no readable path or enabled value; inspect it before running setup.'
        }
        $pathValue = $pathMatch.Groups['value'].Value
        if ($pathMatch.Groups['quote'].Value -eq '"') { $pathValue = $pathValue.Replace('\\', '\') }
        [pscustomobject]@{ Path = $pathValue; Enabled = ($enabledMatch.Groups['value'].Value -eq 'true') }
    }
}

function Format-TomlPath([string]$Path) {
    '"' + $Path.Replace('\', '\\').Replace('"', '\"') + '"'
}

function Assert-ProfileContent([string]$Path, [object[]]$Expected) {
    $item = Get-ExistingItem $Path
    if (-not $item) {
        if ($ValidateOnly) { throw "Missing profile config: $Path" }
        return
    }
    $overrides = @(Read-SkillOverrides ([IO.File]::ReadAllText($Path)))
    if ($overrides.Count -ne $Expected.Count) { throw "Profile contains unexpected skill overrides: $Path" }
    foreach ($skill in $Expected) {
        $matches = @($overrides | Where-Object { [string]::Equals($_.Path, $skill.ConfigPath, [StringComparison]::OrdinalIgnoreCase) })
        if ($matches.Count -ne 1 -or -not $matches[0].Enabled) {
            throw "Profile does not enable the expected skill path: $($skill.ConfigPath)"
        }
    }
}

# Preflight all existing paths and settings before making changes.
foreach ($dir in @($projectCodex, (Join-Path $projectCodex 'profiles'), (Join-Path $projectCodex 'skills'), $userCodex)) {
    Assert-DirectoryOrMissing $dir
}
Assert-JunctionOrMissing $profileLink $athenaRoot
foreach ($skill in $skills) {
    $source = Join-Path $athenaRoot $skill.Source
    if (-not (Test-Path -LiteralPath (Join-Path $source 'SKILL.md') -PathType Leaf)) {
        throw "Missing skill source: $source"
    }
    $skill.Link = Join-Path $projectCodex ("skills\" + $skill.Name)
    $skill.Target = Join-Path $profileLink $skill.Source
    $skill.ConfigPath = Join-Path $skill.Link 'SKILL.md'
    Assert-JunctionOrMissing $skill.Link $skill.Target
}
Assert-ProfileContent $profileFile $skills
Assert-ProfileContent $userProfileFile $skills

$missingOverrides = @()
$userConfig = if (Test-Path -LiteralPath $userConfigFile -PathType Leaf) { [IO.File]::ReadAllText($userConfigFile) } else { '' }
$existingOverrides = @(Read-SkillOverrides $userConfig)
foreach ($skill in $skills) {
    $matches = @($existingOverrides | Where-Object { [string]::Equals($_.Path, $skill.ConfigPath, [StringComparison]::OrdinalIgnoreCase) })
    if ($matches.Count -gt 1 -or ($matches.Count -eq 1 -and $matches[0].Enabled)) {
        throw "Conflicting user skill setting for $($skill.ConfigPath); no files changed."
    }
    if ($matches.Count -eq 0) { $missingOverrides += $skill }
}
if ($ValidateOnly) {
    if ($missingOverrides.Count) { throw "Missing disabled user skill settings in: $userConfigFile" }
    Write-Host 'Athena links and profile settings are valid.'
    exit 0
}

foreach ($dir in @($projectCodex, (Join-Path $projectCodex 'profiles'), (Join-Path $projectCodex 'skills'), $userCodex)) {
    if (-not (Get-ExistingItem $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
}
if (-not (Get-ExistingItem $profileLink)) { New-Item -ItemType Junction -Path $profileLink -Target $athenaRoot | Out-Null }
foreach ($skill in $skills) {
    if (-not (Get-ExistingItem $skill.Link)) { New-Item -ItemType Junction -Path $skill.Link -Target $skill.Target | Out-Null }
}

if (-not (Get-ExistingItem $profileFile) -and -not (Get-ExistingItem $userProfileFile)) {
    $lines = @('# Generated by athena/setup.ps1 for this checkout; do not commit this machine-specific file.')
    foreach ($skill in $skills) {
        $lines += '', '[[skills.config]]', ('path = ' + (Format-TomlPath $skill.ConfigPath)), 'enabled = true'
    }
    [IO.File]::WriteAllText($profileFile, (($lines -join "`n") + "`n"), [Text.UTF8Encoding]::new($false))
}
if (-not (Get-ExistingItem $profileFile)) { New-Item -ItemType HardLink -Path $profileFile -Target $userProfileFile | Out-Null }
if (-not (Get-ExistingItem $userProfileFile)) { New-Item -ItemType HardLink -Path $userProfileFile -Target $profileFile | Out-Null }

if ($missingOverrides.Count) {
    $addition = if ($userConfig.Length -and -not $userConfig.EndsWith("`n")) { "`n`n" } else { "`n" }
    $addition += '# Athena skills are enabled only when --profile athena is selected.' + "`n"
    foreach ($skill in $missingOverrides) {
        $addition += "[[skills.config]]`npath = $(Format-TomlPath $skill.ConfigPath)`nenabled = false`n`n"
    }
    [IO.File]::AppendAllText($userConfigFile, $addition, [Text.UTF8Encoding]::new($false))
}

Write-Host 'Athena installed. Start Codex in this repository with: codex --profile athena'
