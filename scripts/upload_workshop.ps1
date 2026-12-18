<#
.SYNOPSIS
    Upload SoulvizierClassic to Steam Workshop using SteamCMD.
.DESCRIPTION
    Creates a workshop VDF manifest and calls SteamCMD to upload.
    On first upload, creates a new Workshop item.
    On subsequent uploads, updates the existing item using the saved ID.

    Requires: SteamCMD installed, Steam account credentials, and
    package_workshop.ps1 to have been run first.

    Three phases (BL-b97-DEBT-1):
      PHASE A  validation, no side effects: the change note (and the same-note guard),
               the publishedId / -Update resolution, the description, the preview.
      PHASE B  push gates 1/6 .. 6/6 against what will ACTUALLY be uploaded.
      PHASE C  the VDF, built from the same variables, then SteamCMD (or, with
               -GatesOnly, the VDF goes to local\workshop_gatesonly.vdf and the script
               stops before SteamCMD).

    ROLLBACK: a rollback upload carries its own change note, for example
    -ChangeNote 'Rollback to build107' (no double quotes, no backslashes), so it differs
    from local\workshop_last_note.md5 and the same-note guard passes. Pass -AllowSameNote
    only for a deliberate re-upload of an identical note.
.PARAMETER SteamUser
    Your Steam username. Required for an upload; not needed with -GatesOnly or -SeedLastNote.
.PARAMETER Update
    If set, updates an existing Workshop item (reads ID from local/workshop_item_id.txt).
.PARAMETER GatesOnly
    Runs every check that does not need SteamCMD (phases A, B and C) and writes the VDF
    ONLY to local\workshop_gatesonly.vdf (never dist\workshop\workshop.vdf), then exits 0
    with 'GATES-ONLY: all checks PASS, nothing uploaded'. Requires -Update (so the
    new-item Read-Host prompt is never reached).
.PARAMETER SeedLastNote
    Resolves and checks the change note exactly as phase A does, writes the md5 of its
    UTF-8 bytes (no BOM) to local\workshop_last_note.md5 and exits before the gates and
    before the publishedId resolution. Does NOT require -Update (it never reaches the
    Read-Host prompt) and needs no -SteamUser.
.PARAMETER AllowSameNote
    Lets an upload (or -GatesOnly run) proceed with a change note whose md5 equals
    local\workshop_last_note.md5.
#>
[CmdletBinding()]
param(
    [string]$SteamUser,
    [switch]$Update,
    # Steam Workshop visibility: 0=public, 1=friends-only, 2=hidden, 3=unlisted.
    # First upload defaults to friends-only so the item can be verified (and
    # coop-tested by a friend) before flipping public with -Update -Visibility 0.
    [ValidateSet('0','1','2','3')]
    [string]$Visibility = '1',
    # Steam Change Notes entry for THIS update. Defaults to docs/WORKSHOP_CHANGENOTE.bbcode.
    # Upload FAILS if neither is supplied - a silent empty change log is not acceptable.
    [string]$ChangeNote,
    # Workshop COVER IMAGE (the thumbnail shown in browse/subscribed lists). Defaults to
    # assets/workshop_preview.jpg if present. Will 2026-07-27: "right now our mod shows up on
    # steam without any cover image" - the VDF never carried a previewfile key, so the item has
    # had no thumbnail since launch. Steam: JPG/PNG, under 1 MB, square-ish (600x600+ ideal).
    [string]$PreviewFile,
    # BL-b97-DEBT-1: run every non-SteamCMD check, write the VDF to local\workshop_gatesonly.vdf.
    [switch]$GatesOnly,
    # BL-b97-DEBT-1: record the md5 of the resolved change note as the last uploaded note.
    [switch]$SeedLastNote,
    # BL-b97-DEBT-1: allow a note identical to local\workshop_last_note.md5.
    [switch]$AllowSameNote
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. "$PSScriptRoot\_common.ps1"

$steamcmd = Require-Config 'STEAMCMD_EXE'
$distDir = Join-Path $RepoRoot 'dist\workshop'
# contentDir = the vdf contentfolder SteamCMD uploads. It must contain EXACTLY one child,
# the SoulvizierClassic wrapper folder, so the Workshop item root = a single
# SoulvizierClassic folder (database\ + resources\ inside it). Pointing contentfolder at
# the wrapper folder itself would upload database\/resources\ to the item root, which TQAE
# reads as two broken mods "database" and "resources" (the 2026-07-08 "two mods" bug).
$contentDir = Join-Path $distDir 'content'
$wrapperDir = Join-Path $contentDir 'SoulvizierClassic'
$vdfPath = Join-Path $distDir 'workshop.vdf'
$idFile = Join-Path $RepoRoot 'local\workshop_item_id.txt'
# BL-b97-DEBT-1: the md5 of the last uploaded change note, and the -GatesOnly VDF. Both are
# fixed paths under local\ (per checkout); no parameter can move them.
$lastNoteFile = Join-Path $RepoRoot 'local\workshop_last_note.md5'
$gatesOnlyVdf = Join-Path $RepoRoot 'local\workshop_gatesonly.vdf'

# md5 of the UTF-8 bytes (no BOM) of the exact note string the VDF interpolates.
function Get-NoteMd5([string]$text) {
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($text)
    $hasher = [System.Security.Cryptography.MD5]::Create()
    try {
        return (($hasher.ComputeHash($bytes) | ForEach-Object { $_.ToString('x2') }) -join '')
    } finally {
        $hasher.Dispose()
    }
}

# ======================================================================================
# PHASE A: validation, no side effects (BL-b97-DEBT-1). Everything here runs BEFORE push
# gate 1/6, so a bad note, description or preview fails in seconds, not after the gates.
# ======================================================================================

# A0: mode checks.
if ($GatesOnly -and $SeedLastNote) {
    Write-Host 'ERROR: -GatesOnly and -SeedLastNote are separate modes; pass one of them.' -ForegroundColor Red
    exit 1
}
if ($GatesOnly -and -not $Update) {
    Write-Host 'ERROR: -GatesOnly requires -Update (a gates-only run never creates a new Workshop item, and the new-item prompt is never reached).' -ForegroundColor Red
    exit 1
}
if (-not $SteamUser -and -not $GatesOnly -and -not $SeedLastNote) {
    Write-Host 'ERROR: -SteamUser is required for an upload (it may be omitted only with -GatesOnly or -SeedLastNote).' -ForegroundColor Red
    exit 1
}

# Verify SteamCMD exists (configured on this machine; checked in every mode)
if (-not (Test-Path $steamcmd)) {
    Write-Host "ERROR: SteamCMD not found at $steamcmd" -ForegroundColor Red
    Write-Host 'Install SteamCMD to C:\steamcmd\ and re-run doctor.ps1' -ForegroundColor Yellow
    exit 1
}

# A1: CHANGE NOTE (Will 2026-07-27: "are we updating the change notes on steam as we go?" - we
# were NOT; every update before build51 posted with an empty change log). Source of truth is
# docs/WORKSHOP_CHANGENOTE.bbcode: write the note for THIS update there before uploading, or
# pass -ChangeNote to override. Same VDF-safety rules as the description (no double-quotes,
# no backslashes - KeyValues treats them as escapes). The note read from the file is
# TrimEnd()'d; a -ChangeNote string is used as is. $ChangeNote is the ONE variable the VDF
# interpolates and the same-note md5 is computed from.
if (-not $ChangeNote) {
    $noteFile = Join-Path $RepoRoot 'docs\WORKSHOP_CHANGENOTE.bbcode'
    if (Test-Path $noteFile) { $ChangeNote = (Get-Content $noteFile -Raw).TrimEnd() }
}
if (-not $ChangeNote) {
    Write-Host 'ERROR: no change note. Write docs/WORKSHOP_CHANGENOTE.bbcode or pass -ChangeNote "..."' -ForegroundColor Red
    Write-Host '       (subscribers see this in the Change Notes tab; shipping blind is how we lost the log for builds 27-50.)' -ForegroundColor Red
    exit 1
}
if ($ChangeNote.Contains('"') -or $ChangeNote.Contains('\')) {
    Write-Host 'ERROR: change note contains a double-quote or backslash (VDF-unsafe). Use single quotes and forward slashes.' -ForegroundColor Red
    exit 1
}
if ($ChangeNote.Length -gt 8000) {
    Write-Host "ERROR: change note length $($ChangeNote.Length) exceeds the 8000-char Steam cap." -ForegroundColor Red
    exit 1
}
$noteMd5 = Get-NoteMd5 $ChangeNote
Write-Host "Change note ($($ChangeNote.Length) chars, md5 $noteMd5):" -ForegroundColor Cyan
Write-Host $ChangeNote

# -SeedLastNote: record this note as the last uploaded one and stop (no gates, no
# publishedId resolution, so no Read-Host prompt is reachable).
if ($SeedLastNote) {
    Set-Content -Path $lastNoteFile -Value $noteMd5 -Encoding ASCII
    Write-Host "SEED-LAST-NOTE: wrote $noteMd5 to $lastNoteFile (nothing checked beyond the note, nothing uploaded)." -ForegroundColor Green
    exit 0
}

# A2: SAME-NOTE GUARD (BL-b97-DEBT-1). A note identical to the last uploaded one means the
# note for THIS update was never written; refuse unless -AllowSameNote.
if (Test-Path $lastNoteFile) {
    $lastMd5 = (Get-Content $lastNoteFile -Raw).Trim().ToLower()
    if ($lastMd5 -eq $noteMd5) {
        if ($AllowSameNote) {
            Write-Host "WARNING: change note md5 $noteMd5 equals the last uploaded note; proceeding because -AllowSameNote was given." -ForegroundColor Yellow
        } else {
            Write-Host "ERROR: SAME-NOTE GUARD: the change note (md5 $noteMd5) is identical to the last uploaded note ($lastNoteFile)." -ForegroundColor Red
            Write-Host '       Write the note for THIS update in docs/WORKSHOP_CHANGENOTE.bbcode (or pass -ChangeNote), or pass -AllowSameNote for a deliberate re-upload.' -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "Same-note guard OK: md5 $noteMd5 differs from the last uploaded note $lastMd5." -ForegroundColor DarkGray
    }
} else {
    Write-Host "WARNING: no $lastNoteFile yet, so the same-note guard has nothing to compare against. Seed it with -SeedLastNote (the note of the build now on Steam)." -ForegroundColor Yellow
}

# A3: Determine published file ID
$publishedId = '0'
if ($Update) {
    if (Test-Path $idFile) {
        $publishedId = (Get-Content $idFile -Raw).Trim()
        Write-Host "Updating existing Workshop item: $publishedId"
    } else {
        Write-Host 'ERROR: No workshop_item_id.txt found. Run without -Update for first upload.' -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host 'Creating NEW Workshop item'
    if (Test-Path $idFile) {
        $existingId = (Get-Content $idFile -Raw).Trim()
        Write-Host "WARNING: workshop_item_id.txt already exists (ID: $existingId)" -ForegroundColor Yellow
        Write-Host 'Use -Update to update the existing item, or delete local/workshop_item_id.txt to create a new one.' -ForegroundColor Yellow
        $confirm = Read-Host 'Continue creating a NEW item? (y/N)'
        if ($confirm -ne 'y') {
            Write-Host 'Aborted.' -ForegroundColor Yellow
            exit 0
        }
    }
}

# A4: the VDF title and description
$title = 'Soulvizier Classic (AE Port)'
# The description lives in docs/WORKSHOP_DESCRIPTION.bbcode - the single source of truth,
# shared with scripts/update_workshop_description.ps1 (metadata-only pushes). Every content
# upload re-sends it, so edits to the live description MUST go into that file.
# NOTE: the VDF description must contain REAL newlines (KeyValues quoted strings accept
# them); never escape them into literal '\n' - Steam renders that as text. Double-quote
# characters are FORBIDDEN in the description (SteamCMD's KeyValues parser can terminate
# the string early); we fail loud instead of trusting escape handling.
$descFile = Join-Path $RepoRoot 'docs\WORKSHOP_DESCRIPTION.bbcode'
if (-not (Test-Path $descFile)) {
    Write-Host "ERROR: description file not found: $descFile" -ForegroundColor Red
    exit 1
}
$description = (Get-Content $descFile -Raw).TrimEnd()
if ($description.Contains('"')) {
    Write-Host "ERROR: docs/WORKSHOP_DESCRIPTION.bbcode contains a double-quote character; use single quotes instead (VDF-unsafe)." -ForegroundColor Red
    exit 1
}
if ($description.Contains('\')) {
    Write-Host 'ERROR: docs/WORKSHOP_DESCRIPTION.bbcode contains a backslash; VDF treats it as an escape character (VDF-unsafe). Use forward slashes.' -ForegroundColor Red
    exit 1
}
if ($description.Length -lt 100 -or $description.Length -gt 8000) {
    Write-Host "ERROR: description length $($description.Length) chars is outside the sane range (100..8000; Steam caps at 8000)." -ForegroundColor Red
    exit 1
}

# A5: PREVIEW / COVER IMAGE.
# NOT attempted by default. PROVEN 2026-08-06: this Workshop item (3759792705) lives on Steam's
#    LEGACY UGC cloud storage (`k_EPublishedFileStorageSystemLegacyCloud`), and the preview upload
#    ALWAYS fails there with `UGC Upload Limit exceeded` (steamcmd cloud_log.txt). Worse, bundling the
#    failing preview into the same run made two earlier sessions misread the whole upload as failed
#    ("Reverting to previous content ... Limit exceeded") when the CONTENT depot actually committed
#    fine. So the previewfile key is OMITTED unless you explicitly pass -PreviewFile, isolating the
#    content upload from the broken cover path. The cover must be set another way (in-game/website).
$previewLine = ''
if ($PreviewFile) {
    if (-not (Test-Path $PreviewFile)) {
        Write-Host "ERROR: preview file not found: $PreviewFile" -ForegroundColor Red
        exit 1
    }
    $previewFull = (Resolve-Path $PreviewFile).Path
    $previewSize = (Get-Item $previewFull).Length
    if ($previewSize -gt 1MB) {
        Write-Host "ERROR: preview image is $([math]::Round($previewSize/1MB,2)) MB; Steam caps the preview at 1 MB. Recompress it." -ForegroundColor Red
        exit 1
    }
    if ($previewFull -notmatch '\.(jpg|jpeg|png)$') {
        Write-Host "ERROR: preview must be .jpg/.jpeg/.png (got $previewFull)" -ForegroundColor Red
        exit 1
    }
    $previewLine = "`n  `"previewfile`"     `"$($previewFull -replace '\\', '\\')`""
    Write-Host "Preview image: $previewFull ($([math]::Round($previewSize/1KB)) KB)" -ForegroundColor Cyan
} else {
    Write-Host 'WARNING: no preview image - the Workshop item will show a BLANK tile.' -ForegroundColor Yellow
    Write-Host '         Put one at assets/workshop_preview.jpg or pass -PreviewFile.' -ForegroundColor Yellow
}

# A6: Verify package exists (inside the SoulvizierClassic wrapper) and has the required
# single-wrapper layout, so we never upload the "two mods" layout.
if (-not (Test-Path (Join-Path $wrapperDir 'database\SoulvizierClassic.arz'))) {
    Write-Host 'ERROR: Workshop package not found. Run package_workshop.ps1 first.' -ForegroundColor Red
    exit 1
}
$rootChildren = @(Get-ChildItem $contentDir -Force)
if ($rootChildren.Count -ne 1 -or $rootChildren[0].Name -ne 'SoulvizierClassic' -or -not ($rootChildren[0] -is [System.IO.DirectoryInfo])) {
    $names = ($rootChildren | ForEach-Object { $_.Name }) -join ', '
    Write-Host "ERROR: contentfolder $contentDir must contain exactly one folder 'SoulvizierClassic'." -ForegroundColor Red
    Write-Host "Found: $names" -ForegroundColor Red
    Write-Host 'Re-run package_workshop.ps1 (it rebuilds the correct single-wrapper layout).' -ForegroundColor Red
    exit 1
}
Write-Host 'Phase A (validation) PASS.' -ForegroundColor Green

# ======================================================================================
# PHASE B: push gates (build30 F7 + F9, Will's standing "protection from push").
# Fail-loud stages, all against what will ACTUALLY be uploaded:
#   (1) F9 dist==work coupling (the stale-dist ship-through hole the delta vet
#       found): SteamCMD uploads dist/workshop/content, populated only by a
#       prior package_workshop.ps1 run - nothing else keeps it in sync with
#       work/. tools/check_dist_coupling.py md5-compares EVERY packaged file
#       dist vs work by package_workshop's own copy rule (BL-R266-SHIP-2: the
#       arz, every top-level Resources arc, every file under every Resources
#       subfolder, Maps when present), and names any missing or extra file;
#       ANY offender aborts with "run package_workshop first".
#   (2) F7 contract suite against the DIST payload itself (per-artifact
#       overrides), not the work/ copy. run_contracts exits 0 = clean;
#       1 = non-whitelisted P0/P1 or module crash; 2 = setup/artifact error.
#   (3) R-263 Rune Golem render chain against the DIST pair (dist arz + dist
#       resources + the game dir): the golem's node picture and its pet mesh /
#       skins / spawn anim must resolve from the arcs we actually upload
#       (_DRX_Meshes.arc + _DRX_Textures.arc), never from SVAERA's.
#   (4) build107 mastery behaviour gate against the DIST pair (R-265/R-266): Frost
#       Nova's _DRX_Effects.arc, Dream Image's run clips in _DRX_Meshes.arc and the
#       other behaviour arms must hold on what we actually upload, not only on work/.
#   (5) build109 R-268 gates against the DIST pair (tools/gate_r268.py): the three
#       recharges (A), the mastery growth ladders to 72 (C) and the Darklings link
#       attack K1..K5 (B), K5 resolving the link assets from the arcs we upload.
#   (6) build110 gates against the DIST arz (tools/gate_b110.py): the five Dream
#       skills out of Spirit (D, R-269), the NAT-1 enemy aura split (N, R-270) and
#       the Storm Wisp resist passive (W, R-270). RED on the build109 arz, so a
#       missed or wrong staging cannot upload build109 bytes under a build110 note.
# ======================================================================================
$pyExe = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
if (-not (Test-Path $pyExe)) { $pyExe = 'py' }
$env:PYTHONIOENCODING = 'utf-8'

Write-Host '=== Push-gate 1/6: dist == work for EVERY packaged file (F9, BL-R266-SHIP-2) ===' -ForegroundColor Cyan
$workMod = Join-Path $RepoRoot 'work\SoulvizierClassic'
& $pyExe (Join-Path $RepoRoot 'tools\check_dist_coupling.py') --work $workMod --dist $wrapperDir
if ($LASTEXITCODE -ne 0) {
    Write-Host 'ABORT: dist/workshop is STALE (dist != work). Run package_workshop.ps1 first, then re-run this upload.' -ForegroundColor Red
    exit 1
}

Write-Host '=== Push-gate 2/6: contract suite against the DIST payload (F7) ===' -ForegroundColor Cyan
& $pyExe (Join-Path $RepoRoot 'tools\contracts\run_contracts.py') `
    --arz (Join-Path $wrapperDir 'database\SoulvizierClassic.arz') `
    --text-arc (Join-Path $wrapperDir 'resources\Text.arc') `
    --levels-arc (Join-Path $wrapperDir 'resources\Levels.arc') `
    --quests-arc (Join-Path $wrapperDir 'resources\Quests.arc') `
    --resource-arc-dir (Join-Path $wrapperDir 'resources')
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: contract suite FAILED against dist (exit $LASTEXITCODE) - upload ABORTED." -ForegroundColor Red
    Write-Host 'Fix the payload (or add a JUSTIFIED whitelist entry) and re-run. NEVER bypass this gate.' -ForegroundColor Yellow
    exit 1
}

Write-Host '=== Push-gate 3/6: Rune Golem render chain against the DIST pair (R-263) ===' -ForegroundColor Cyan
$gameRoot = Require-Config 'TQAE_ROOT'
& $pyExe (Join-Path $RepoRoot 'tools\validate_render_chain_golem.py') `
    (Join-Path $wrapperDir 'database\SoulvizierClassic.arz') `
    (Join-Path $wrapperDir 'resources') `
    $gameRoot
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Rune Golem render chain FAILED against dist (exit $LASTEXITCODE) - upload ABORTED." -ForegroundColor Red
    Write-Host 'The dist payload is missing golem art (_DRX_Meshes.arc / _DRX_Textures.arc). Re-run package_workshop.ps1.' -ForegroundColor Yellow
    exit 1
}

Write-Host '=== Push-gate 4/6: mastery behaviour gate against the DIST pair (build107) ===' -ForegroundColor Cyan
& $pyExe (Join-Path $RepoRoot 'tools\gate_mastery_behaviour.py') `
    (Join-Path $wrapperDir 'database\SoulvizierClassic.arz') `
    (Join-Path $wrapperDir 'resources') `
    $gameRoot
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: mastery behaviour gate FAILED against dist (exit $LASTEXITCODE) - upload ABORTED." -ForegroundColor Red
    Write-Host 'The dist payload is missing behaviour art (_DRX_Effects.arc / _DRX_Meshes.arc) or a gate arm regressed. Re-run package_workshop.ps1.' -ForegroundColor Yellow
    exit 1
}
Write-Host '=== Push-gate 5/6: R-268 gates against the DIST pair (build109) ===' -ForegroundColor Cyan
& $pyExe (Join-Path $RepoRoot 'tools\gate_r268.py') `
    (Join-Path $wrapperDir 'database\SoulvizierClassic.arz') `
    (Join-Path $wrapperDir 'resources') `
    $gameRoot
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: R-268 gates FAILED against dist (exit $LASTEXITCODE), upload ABORTED." -ForegroundColor Red
    Write-Host 'A recharge, growth or Darklings link arm regressed, or a link asset is missing from the dist arcs. Re-run package_workshop.ps1.' -ForegroundColor Yellow
    exit 1
}
Write-Host '=== Push-gate 6/6: build110 gates against the DIST arz (build110) ===' -ForegroundColor Cyan
& $pyExe (Join-Path $RepoRoot 'tools\gate_b110.py') `
    (Join-Path $wrapperDir 'database\SoulvizierClassic.arz') `
    $gameRoot
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: build110 gates FAILED against dist (exit $LASTEXITCODE), upload ABORTED." -ForegroundColor Red
    Write-Host 'The dist arz is not the build110 arz (Dream out of Spirit, NAT-1 aura split, Storm Wisp passive), or an arm regressed. Stage the vetted build110 arz and re-run package_workshop.ps1.' -ForegroundColor Yellow
    exit 1
}
Write-Host 'Push-gates PASS (dist == work, contracts clean on dist, golem renders from dist, behaviour gate clean on dist, R-268 gates clean on dist, build110 gates clean on dist).' -ForegroundColor Green

# ======================================================================================
# PHASE C: the VDF manifest, built from the variables phase A resolved.
# ======================================================================================
$contentFullPath = (Resolve-Path $contentDir).Path

$vdfContent = @"
"workshopitem"
{
  "appid"           "475150"
  "publishedfileid" "$publishedId"
  "contentfolder"   "$($contentFullPath -replace '\\', '\\')"
  "title"           "$title"
  "description"     "$description"
  "changenote"      "$ChangeNote"$previewLine
  "visibility"      "$Visibility"
}
"@

# -GatesOnly: the VDF goes ONLY to the fixed local\workshop_gatesonly.vdf (never $vdfPath,
# never $idFile), and the script stops here, before any SteamCMD call.
if ($GatesOnly) {
    Set-Content -Path $gatesOnlyVdf -Value $vdfContent -Encoding UTF8
    Write-Host "Gates-only VDF: $gatesOnlyVdf"
    Write-Host 'GATES-ONLY: all checks PASS, nothing uploaded' -ForegroundColor Green
    exit 0
}

Write-Host '=== Upload to Steam Workshop ===' -ForegroundColor Cyan
Set-Content -Path $vdfPath -Value $vdfContent -Encoding UTF8
Write-Host "VDF manifest: $vdfPath"
Write-Host "Content folder: $contentFullPath"
Write-Host ''

# Call SteamCMD
Write-Host 'Launching SteamCMD...' -ForegroundColor Yellow
Write-Host '  You will be prompted for your Steam password and possibly Steam Guard code.' -ForegroundColor Yellow
Write-Host ''

$vdfFullPath = (Resolve-Path $vdfPath).Path
& $steamcmd +login $SteamUser +workshop_build_item $vdfFullPath +quit

if ($LASTEXITCODE -ne 0) {
    Write-Host ''
    Write-Host "SteamCMD exited with code $LASTEXITCODE" -ForegroundColor Red
    Write-Host 'Check the output above for errors.' -ForegroundColor Yellow
    exit $LASTEXITCODE
}

# The upload went out: record this note as the last uploaded one (BL-b97-DEBT-1).
Set-Content -Path $lastNoteFile -Value $noteMd5 -Encoding ASCII
Write-Host "Last uploaded note recorded: $noteMd5 -> $lastNoteFile"

# Try to extract the Workshop item ID from SteamCMD output
# SteamCMD prints: "Successfully created/updated Workshop item <ID>"
# We parse the log to find it
$logDir = Join-Path (Split-Path $steamcmd) 'logs'
$workshopLog = Join-Path $logDir 'workshop_log.txt'

if (Test-Path $workshopLog) {
    $logContent = Get-Content $workshopLog -Raw
    if ($logContent -match 'PublishedFileId\s*[=:]\s*(\d+)' -or
        $logContent -match 'item\s+(\d{5,})') {
        $newId = $Matches[1]
        if ($newId -ne '0') {
            Set-Content -Path $idFile -Value $newId
            Write-Host ''
            Write-Host "Workshop item ID: $newId" -ForegroundColor Green
            Write-Host "Saved to: $idFile"
        }
    }
}

Write-Host ''
Write-Host 'Upload complete!' -ForegroundColor Green
if ($publishedId -eq '0') {
    Write-Host 'Check your Steam Workshop items to find the new item and set visibility.' -ForegroundColor Yellow
    Write-Host 'IMPORTANT: Save the Workshop item ID to local/workshop_item_id.txt for future updates.' -ForegroundColor Yellow
} else {
    Write-Host "Updated Workshop item: $publishedId"
}
Write-Host ''
Write-Host 'Your friends can subscribe to the mod on Steam Workshop to download it.' -ForegroundColor Green
