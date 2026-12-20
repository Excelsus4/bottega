<#
.SYNOPSIS
  Bottega installer for Windows (Windows PowerShell 5.1+ / PowerShell 7).

.DESCRIPTION
  Installs skill\bottega from a LOCAL checkout into supported agents:
    claude -> ~\.claude\skills\bottega  (+ ~\.claude\commands\bottega.md, btg.md)
    codex  -> ~\.codex\skills\bottega
    agy    -> plugin mode (default): ~\.gemini\config\plugins\bottega\skills\bottega
                                     + generated ~\.gemini\config\plugins\bottega\plugin.json
              skill mode:            ~\.gemini\config\skills\bottega
  -Target auto (default) installs for every agent whose config dir exists,
  falling back to claude.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File tools\install.ps1 -Target all
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File tools\install.ps1 -Target all -DryRun
#>
[CmdletBinding()]
param(
    [ValidateSet('claude', 'agy', 'codex', 'all', 'auto')]
    [string]$Target = 'auto',
    [switch]$DryRun,
    [string]$HomeDir = '',
    [string]$Source = '',
    [ValidateSet('plugin', 'skill')]
    [string]$AgyMode = 'plugin'
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

# --- product metadata ---
$SkillName = 'bottega'
$DisplayName = 'Bottega'
$PluginVersion = '0.3.0'
$PluginDescription = 'Intent-preserving delegation toolkit: dual discovery, active-tool blind audit, Protect List, and self-distilled Intent.md.'
$SuggestedPrompts = @(
    'Run Bottega to derive domain standards and self-distill an Intent.md before building',
    'Start a Bottega workshop from my Intent.md with active-tool audit and a Protect List',
    'Audit this work with Bottega using blind audience and domain connoisseur lenses'
)
$RequiredSkillFiles = @(
    'SKILL.md',
    'references\roles\enthusiast.md',
    'references\roles\guild.md',
    'references\roles\scout.md',
    'references\roles\blind_critic.md',
    'references\roles\connoisseur.md',
    'references\roles\verifier.md',
    'references\roles\protect_guard.md',
    'references\roles\role_forger.md'
)
$CommandFileNames = @('bottega.md', 'btg.md')

if ($PSBoundParameters.ContainsKey('HomeDir')) {
    if ([string]::IsNullOrWhiteSpace($HomeDir)) {
        throw 'HomeDir cannot be empty or whitespace.'
    }
}
else {
    $HomeDir = $env:USERPROFILE
    if (-not $HomeDir) { $HomeDir = $HOME }
}
if ([string]::IsNullOrWhiteSpace($HomeDir)) { throw 'Cannot determine home directory; pass -HomeDir.' }
$HomeDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($HomeDir)

if ($PSBoundParameters.ContainsKey('Source')) {
    if ([string]::IsNullOrWhiteSpace($Source)) {
        throw 'Source cannot be empty or whitespace.'
    }
    $Source = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Source)
}

function Write-Step([string]$Message) { Write-Host $Message }

function Test-NonEmptyFile([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    $resolved = Resolve-CanonicalPath $Path
    $item = Get-Item -LiteralPath $resolved -Force -ErrorAction SilentlyContinue
    return ($null -ne $item -and -not $item.PSIsContainer -and $item.Length -gt 0)
}

function Get-MissingSourceFile([string]$Dir) {
    if (-not $Dir) { return 'SKILL.md' }
    foreach ($rel in $RequiredSkillFiles) {
        if (-not (Test-NonEmptyFile (Join-Path $Dir "skill\$SkillName\$rel"))) {
            return $rel
        }
    }
    foreach ($cmdName in $CommandFileNames) {
        if (-not (Test-NonEmptyFile (Join-Path $Dir "commands\$cmdName"))) {
            return "commands\$cmdName"
        }
    }
    if (Test-Path -LiteralPath (Join-Path $Dir "skill\$SkillName\references\master_templates.md")) {
        return 'incompatible legacy layout (references\master_templates.md)'
    }
    if (-not (Test-NonEmptyFile (Join-Path $Dir 'LICENSE'))) {
        return 'LICENSE'
    }
    return $null
}

function Test-SkillRoot([string]$Dir) {
    return ($null -eq (Get-MissingSourceFile $Dir))
}

function Resolve-CanonicalPath([string]$Path) {
    # Resolve symlinks and junctions on both the path and any existing parent ancestors.
    $current = [IO.Path]::GetFullPath($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path))
    $maxHops = 40
    for ($hop = 0; $hop -lt $maxHops; $hop++) {
        $root = [IO.Path]::GetPathRoot($current)
        $rest = $current.Substring($root.Length)
        $parts = @($rest -split '[\\/]+' | Where-Object { $_ -ne '' })
        if ($root -match '^[A-Za-z]:\\?$') { $prefix = $root.Substring(0, 2) + '\' }
        elseif ($root -eq '\') { $prefix = '\' }
        else { $prefix = $root }

        $expanded = $false
        for ($i = 0; $i -lt $parts.Count; $i++) {
            $next = if ($prefix.EndsWith('\') -or $prefix.EndsWith('/')) { $prefix + $parts[$i] } else { $prefix + '\' + $parts[$i] }
            $item = Get-Item -LiteralPath $next -Force -ErrorAction SilentlyContinue
            if (-not $item) {
                $prefix = $next
                for ($j = $i + 1; $j -lt $parts.Count; $j++) {
                    $prefix = $prefix + '\' + $parts[$j]
                }
                break
            }
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                $rawTarget = $null
                if ($item.PSObject.Properties['Target'] -and $item.Target) {
                    $rawTarget = @($item.Target)[0]
                }
                if ($rawTarget) {
                    if ($rawTarget.StartsWith('\\?\UNC\', [StringComparison]::OrdinalIgnoreCase)) {
                        $rawTarget = '\\' + $rawTarget.Substring(8)
                    }
                    elseif ($rawTarget.StartsWith('\\?\') -or $rawTarget.StartsWith('\??\')) {
                        $rawTarget = $rawTarget.Substring(4)
                    }
                    if (-not [IO.Path]::IsPathRooted($rawTarget)) {
                        $rawTarget = [IO.Path]::GetFullPath((Join-Path (Split-Path -Parent $next) $rawTarget))
                    }
                    else {
                        $rawTarget = [IO.Path]::GetFullPath($rawTarget)
                    }
                    $tail = if ($i + 1 -lt $parts.Count) { ($parts[($i + 1)..($parts.Count - 1)] -join '\') } else { '' }
                    $current = if ($tail) { [IO.Path]::GetFullPath((Join-Path $rawTarget $tail)) } else { $rawTarget }
                    $expanded = $true
                    break
                }
            }
            $prefix = $next
        }
        if (-not $expanded) {
            return $prefix.TrimEnd('\', '/')
        }
    }
    throw "Refusing to resolve cyclic symlink or junction path: $Path"
}

function Test-PathsOverlap([string]$PathA, [string]$PathB) {
    $a = $PathA.TrimEnd('\', '/')
    $b = $PathB.TrimEnd('\', '/')
    if ($a.Equals($b, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    $sep = [IO.Path]::DirectorySeparatorChar
    if ($a.StartsWith($b + $sep, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    if ($b.StartsWith($a + $sep, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    return $false
}

function Assert-ParentNotFile([string]$Path) {
    $cur = Split-Path -Parent ([IO.Path]::GetFullPath($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)))
    while ($cur) {
        $item = Get-Item -LiteralPath $cur -Force -ErrorAction SilentlyContinue
        if ($item) {
            if (-not $item.PSIsContainer) {
                throw "Refusing to overwrite non-directory ancestor: $cur"
            }
            break
        }
        $next = Split-Path -Parent $cur
        if (-not $next -or $next -eq $cur) { break }
        $cur = $next
    }
}

function Assert-SafeSkillDest([string]$Path) {
    if ($SkillName -ne 'bottega') { throw "Refusing to modify: unexpected SkillName '$SkillName'." }
    if ((Split-Path -Leaf $Path) -ne $SkillName) { throw "Refusing to modify unexpected path: $Path" }
    $destReal = Resolve-CanonicalPath $Path
    if ((Test-PathsOverlap $destReal $script:SourceReal) -or (Test-PathsOverlap $destReal $script:SourceSkillReal)) {
        throw "Refusing to modify destination overlapping source checkout: $Path"
    }
    Assert-ParentNotFile $Path
    $existing = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($existing -and -not $existing.PSIsContainer -and -not ($existing.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "Refusing to overwrite non-directory path: $Path"
    }
}

function Clear-ReadOnly([IO.FileSystemInfo]$Item) {
    if ($Item.Attributes -band [IO.FileAttributes]::ReadOnly) {
        $Item.Attributes = $Item.Attributes -band (-bnot [IO.FileAttributes]::ReadOnly)
    }
}

function Remove-Tree([string]$Path) {
    # Manual walk: junctions/symlinks anywhere in the tree are unlinked, never followed.
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $item) { return }
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        if ($item.PSIsContainer) { [IO.Directory]::Delete($Path) } else { Clear-ReadOnly $item; [IO.File]::Delete($Path) }
        return
    }
    if (-not $item.PSIsContainer) {
        Clear-ReadOnly $item
        [IO.File]::Delete($Path)
        return
    }
    foreach ($child in @(Get-ChildItem -LiteralPath $Path -Force)) { Remove-Tree $child.FullName }
    Clear-ReadOnly $item
    [IO.Directory]::Delete($Path)
}

function Set-TreeWritable([string]$Path) {
    # Copies from a read-only checkout keep the ReadOnly attribute; strip it so reinstalls work.
    Clear-ReadOnly (Get-Item -LiteralPath $Path -Force)
    Get-ChildItem -LiteralPath $Path -Recurse -Force | ForEach-Object { Clear-ReadOnly $_ }
}

function Copy-SkillPayload([string]$SrcDir, [string]$DestDir) {
    New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
    foreach ($rel in $RequiredSkillFiles) {
        $srcFile = Join-Path $SrcDir $rel
        if (-not (Test-NonEmptyFile $srcFile)) {
            throw "Missing or empty required skill file: $srcFile"
        }
        $dstFile = Join-Path $DestDir $rel
        $dstParent = Split-Path -Parent $dstFile
        New-Item -ItemType Directory -Path $dstParent -Force | Out-Null
        Copy-Item -LiteralPath $srcFile -Destination $dstFile -Force
        Clear-ReadOnly (Get-Item -LiteralPath $dstFile -Force)
    }
    $licenseSrc = Join-Path $Source 'LICENSE'
    if (-not (Test-NonEmptyFile $licenseSrc)) {
        throw "Missing or empty required LICENSE file: $licenseSrc"
    }
    $licenseDst = Join-Path $DestDir 'LICENSE'
    Copy-Item -LiteralPath $licenseSrc -Destination $licenseDst -Force
    Clear-ReadOnly (Get-Item -LiteralPath $licenseDst -Force)
    Set-TreeWritable $DestDir
}

function Swap-StagedDir([string]$StageDir, [string]$Dest) {
    $backup = $StageDir + '.old'
    $movedOld = $false
    $oldWasDir = $false
    $existing = Get-Item -LiteralPath $Dest -Force -ErrorAction SilentlyContinue
    try {
        if ($existing) {
            $oldWasDir = $existing.PSIsContainer
            if ($oldWasDir) { [IO.Directory]::Move($Dest, $backup) }
            else { [IO.File]::Move($Dest, $backup) }
            $movedOld = $true
        }
        [IO.Directory]::Move($StageDir, $Dest)
    }
    catch {
        if ($movedOld -and -not (Get-Item -LiteralPath $Dest -Force -ErrorAction SilentlyContinue)) {
            try {
                if ($oldWasDir) { [IO.Directory]::Move($backup, $Dest) }
                else { [IO.File]::Move($backup, $Dest) }
            }
            catch { }
        }
        if (Get-Item -LiteralPath $StageDir -Force -ErrorAction SilentlyContinue) { Remove-Tree $StageDir }
        throw
    }
    if ($movedOld -and (Get-Item -LiteralPath $backup -Force -ErrorAction SilentlyContinue)) {
        Remove-Tree $backup
    }
}

function Install-SkillDir([string]$Label, [string]$Dest) {
    $srcDir = Join-Path $Source "skill\$SkillName"
    Write-Step "[$Label] skill -> $Dest"
    if ($DryRun) {
        if (Get-Item -LiteralPath $Dest -Force -ErrorAction SilentlyContinue) {
            Write-Step "[dry-run] would replace existing $Dest"
        }
        Write-Step "[dry-run] would copy manifest skill files + LICENSE from $Source -> $Dest"
        return
    }
    Assert-SafeSkillDest $Dest
    $parent = Split-Path -Parent $Dest
    New-Item -ItemType Directory -Path $parent -Force | Out-Null
    $stage = Join-Path $parent (".$SkillName.stage." + [guid]::NewGuid().ToString('N'))
    try {
        Copy-SkillPayload $srcDir $stage
        Swap-StagedDir $stage $Dest
    }
    catch {
        if (Get-Item -LiteralPath $stage -Force -ErrorAction SilentlyContinue) { Remove-Tree $stage }
        throw
    }
}

function Install-CommandFile([IO.FileInfo]$SourceFile, [string]$CmdDest) {
    $cmdDir = Split-Path -Parent $CmdDest
    New-Item -ItemType Directory -Path $cmdDir -Force | Out-Null
    $stage = Join-Path $cmdDir ('.' + $SourceFile.Name + '.stage.' + [guid]::NewGuid().ToString('N'))
    $backup = $stage + '.old'
    $movedOld = $false
    try {
        Copy-Item -LiteralPath $SourceFile.FullName -Destination $stage -Force
        Clear-ReadOnly (Get-Item -LiteralPath $stage -Force)
        $existing = Get-Item -LiteralPath $CmdDest -Force -ErrorAction SilentlyContinue
        if ($existing) {
            if ($existing.PSIsContainer) { throw "Refusing to overwrite directory: $CmdDest" }
            [IO.File]::Move($CmdDest, $backup)
            $movedOld = $true
        }
        [IO.File]::Move($stage, $CmdDest)
    }
    catch {
        if ($movedOld -and -not (Get-Item -LiteralPath $CmdDest -Force -ErrorAction SilentlyContinue)) {
            try { [IO.File]::Move($backup, $CmdDest) } catch { }
        }
        if (Get-Item -LiteralPath $stage -Force -ErrorAction SilentlyContinue) { Remove-Tree $stage }
        throw
    }
    if ($movedOld -and (Get-Item -LiteralPath $backup -Force -ErrorAction SilentlyContinue)) {
        Remove-Tree $backup
    }
}

function Get-PluginJson {
    $manifest = [ordered]@{
        name             = $SkillName
        displayName      = $DisplayName
        version          = $PluginVersion
        description      = $PluginDescription
        suggestedPrompts = @($SuggestedPrompts)
    }
    return (ConvertTo-Json -InputObject $manifest -Depth 4)
}

function Get-ProductCommandFiles {
    $cmdSrcDir = Join-Path $Source 'commands'
    $files = @()
    foreach ($name in $CommandFileNames) {
        $cand = Join-Path $cmdSrcDir $name
        if (-not (Test-NonEmptyFile $cand)) {
            throw "Missing or empty required command file: $cand"
        }
        $files += (Get-Item -LiteralPath $cand -Force)
    }
    return ,$files
}

function Test-AllTargets([string[]]$SelectedTargets) {
    foreach ($t in $SelectedTargets) {
        switch ($t) {
            'claude' {
                Assert-SafeSkillDest (Join-Path $HomeDir ".claude\skills\$SkillName")
                $cmdDir = Join-Path $HomeDir '.claude\commands'
                $cmdFiles = Get-ProductCommandFiles
                Assert-ParentNotFile $cmdDir
                $cmdDirItem = Get-Item -LiteralPath $cmdDir -Force -ErrorAction SilentlyContinue
                if ($cmdDirItem -and -not $cmdDirItem.PSIsContainer) {
                    throw "Refusing to overwrite non-directory path: $cmdDir"
                }
                foreach ($f in $cmdFiles) {
                    $cmdDest = Join-Path $cmdDir $f.Name
                    $old = Get-Item -LiteralPath $cmdDest -Force -ErrorAction SilentlyContinue
                    if ($old -and $old.PSIsContainer) {
                        throw "Refusing to overwrite directory: $cmdDest"
                    }
                    $destReal = Resolve-CanonicalPath $cmdDest
                    $srcReal = Resolve-CanonicalPath $f.FullName
                    if ($destReal.Equals($srcReal, [StringComparison]::OrdinalIgnoreCase)) {
                        throw "Refusing to overwrite source command file in place: $cmdDest"
                    }
                    if ((Test-PathsOverlap $destReal $script:SourceReal) -or (Test-PathsOverlap $destReal $script:SourceSkillReal)) {
                        throw "Refusing to modify destination overlapping source checkout: $cmdDest"
                    }
                    if (Test-Path -LiteralPath $cmdDest -PathType Leaf) {
                        $existingText = [IO.File]::ReadAllText($cmdDest)
                        if ($existingText -notmatch '(?i)bottega') {
                            throw "Refusing to overwrite unrelated command file: $cmdDest"
                        }
                    }
                }
            }
            'codex' {
                Assert-SafeSkillDest (Join-Path $HomeDir ".codex\skills\$SkillName")
            }
            'agy' {
                if ($AgyMode -eq 'skill') {
                    Assert-SafeSkillDest (Join-Path $HomeDir ".gemini\config\skills\$SkillName")
                }
                else {
                    $pluginRoot = Join-Path $HomeDir ".gemini\config\plugins\$SkillName"
                    Assert-SafeSkillDest $pluginRoot
                    Assert-SafeSkillDest (Join-Path $pluginRoot "skills\$SkillName")
                }
            }
        }
    }
}

# --- locate source (local checkout only) -----------------------------------
if (-not $Source) {
    $scriptDir = $null
    if ($PSCommandPath) { $scriptDir = Split-Path -Parent $PSCommandPath }
    elseif ($MyInvocation.MyCommand.Path) { $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path }
    if ($scriptDir) {
        foreach ($cand in @($scriptDir, (Split-Path -Parent $scriptDir))) {
            if ($cand -and (Test-SkillRoot $cand)) { $Source = (Resolve-Path -LiteralPath $cand).Path; break }
        }
    }
    if (-not $Source) {
        Write-Error ("Local $DisplayName checkout not found (expected skill\$SkillName\SKILL.md, all role cards, commands\bottega.md, commands\btg.md, and LICENSE next to or above this script). " +
            'Clone https://github.com/Excelsus4/bottega and run tools\install.ps1 from the checkout, or pass -Source <repo root>.') -ErrorAction Continue
        exit 1
    }
}
else {
    $missingFile = Get-MissingSourceFile $Source
    if ($null -ne $missingFile) {
        Write-Error "skill\$SkillName\SKILL.md not found or incomplete under '$Source' (missing $missingFile). Pass -Source <repo root> of a $DisplayName checkout." -ErrorAction Continue
        exit 1
    }
    $Source = (Resolve-Path -LiteralPath $Source).Path
}
$script:SourceReal = Resolve-CanonicalPath $Source
$script:SourceSkillReal = Resolve-CanonicalPath (Join-Path $Source "skill\$SkillName")
Write-Step "Source: $Source"

# --- resolve targets -------------------------------------------------------
$targets = @()
switch ($Target) {
    'all' { $targets = @('claude', 'agy', 'codex') }
    'auto' {
        if (Test-Path -LiteralPath (Join-Path $HomeDir '.claude') -PathType Container) { $targets += 'claude' }
        if (Test-Path -LiteralPath (Join-Path $HomeDir '.gemini') -PathType Container) { $targets += 'agy' }
        if (Test-Path -LiteralPath (Join-Path $HomeDir '.codex') -PathType Container) { $targets += 'codex' }
        if ($targets.Count -eq 0) {
            Write-Step 'No agent config dirs detected; defaulting to claude'
            $targets = @('claude')
        }
    }
    default { $targets = @($Target) }
}

# Validate all targets upfront before mutating any destination.
Test-AllTargets $targets

foreach ($t in $targets) {
    switch ($t) {
        'claude' {
            Install-SkillDir 'claude' (Join-Path $HomeDir ".claude\skills\$SkillName")
            $cmdDir = Join-Path $HomeDir '.claude\commands'
            $cmdFiles = Get-ProductCommandFiles
            foreach ($f in $cmdFiles) {
                $cmdDest = Join-Path $cmdDir $f.Name
                Write-Step "[claude] command -> $cmdDest"
                if ($DryRun) { Write-Step "[dry-run] would copy $($f.FullName) -> $cmdDest"; continue }
                Install-CommandFile $f $cmdDest
            }
        }
        'codex' {
            Install-SkillDir 'codex' (Join-Path $HomeDir ".codex\skills\$SkillName")
        }
        'agy' {
            $pluginRoot = Join-Path $HomeDir ".gemini\config\plugins\$SkillName"
            $skillModeDir = Join-Path $HomeDir ".gemini\config\skills\$SkillName"
            if ($AgyMode -eq 'skill') {
                if (Get-Item -LiteralPath $pluginRoot -Force -ErrorAction SilentlyContinue) {
                    Write-Step "[agy] warning: plugin-mode install also exists at $pluginRoot (remove it to avoid a duplicate skill)"
                }
                Install-SkillDir 'agy' $skillModeDir
            }
            else {
                if (Get-Item -LiteralPath $skillModeDir -Force -ErrorAction SilentlyContinue) {
                    Write-Step "[agy] warning: skill-mode install also exists at $skillModeDir (remove it to avoid a duplicate skill)"
                }
                $srcDir = Join-Path $Source "skill\$SkillName"
                $pluginSkillDest = Join-Path $pluginRoot "skills\$SkillName"
                $manifestPath = Join-Path $pluginRoot 'plugin.json'
                $json = Get-PluginJson
                Write-Step "[agy] plugin -> $pluginRoot"
                if ($DryRun) {
                    if (Get-Item -LiteralPath $pluginRoot -Force -ErrorAction SilentlyContinue) {
                        Write-Step "[dry-run] would replace existing $pluginRoot"
                    }
                    Write-Step "[agy] skill -> $pluginSkillDest"
                    Write-Step "[dry-run] would copy manifest skill files + LICENSE from $Source -> $pluginSkillDest"
                    Write-Step "[agy] manifest -> $manifestPath"
                    Write-Step "[dry-run] would write $manifestPath :"
                    Write-Step $json
                }
                else {
                    Assert-SafeSkillDest $pluginRoot
                    $parent = Split-Path -Parent $pluginRoot
                    New-Item -ItemType Directory -Path $parent -Force | Out-Null
                    $stage = Join-Path $parent (".$SkillName.stage." + [guid]::NewGuid().ToString('N'))
                    try {
                        Write-Step "[agy] skill -> $pluginSkillDest"
                        Copy-SkillPayload $srcDir (Join-Path $stage "skills\$SkillName")
                        Write-Step "[agy] manifest -> $manifestPath"
                        # UTF-8 without BOM on both Windows PowerShell 5.1 and PowerShell 7.
                        [IO.File]::WriteAllText((Join-Path $stage 'plugin.json'), $json + "`n", (New-Object System.Text.UTF8Encoding($false)))
                        Swap-StagedDir $stage $pluginRoot
                    }
                    catch {
                        if (Get-Item -LiteralPath $stage -Force -ErrorAction SilentlyContinue) { Remove-Tree $stage }
                        throw
                    }
                }
            }
        }
    }
}

if ($DryRun) {
    Write-Step 'Dry run complete. No files were changed.'
}
else {
    Write-Step ("$DisplayName installed for: " + ($targets -join ', '))
    $hasClaude = $targets -contains 'claude'
    $hasAgy = $targets -contains 'agy'
    $hasCodex = $targets -contains 'codex'
    if ($hasCodex -and -not $hasClaude -and -not $hasAgy) {
        Write-Step "Start a new Codex CLI session and invoke the $SkillName skill."
    }
    elseif ($hasClaude -and $hasCodex) {
        Write-Step "Start a new agent session and run /$SkillName (or /btg in Claude Code), or invoke the $SkillName skill in Codex CLI."
    }
    elseif ($hasClaude) {
        Write-Step "Start a new agent session and run /$SkillName (or /btg in Claude Code)."
    }
    elseif ($hasCodex) {
        Write-Step "Start a new agent session and run /$SkillName (or invoke the $SkillName skill in Codex CLI)."
    }
    else {
        Write-Step "Start a new agent session and run /$SkillName."
    }
}
