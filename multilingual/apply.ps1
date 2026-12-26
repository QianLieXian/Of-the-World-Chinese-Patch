#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Language,
    [string]$Folder
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$manifestPath = Join-Path $PSScriptRoot 'manifest.json'
$sourceHash = 'd8445f1d8bae56300a263c2feaa7778dae49fe43c5732f4f820fb24ecc93c716'
$webHash = '23bd14a66c7621ff409042fcee59556042c3cd5a7823dbcc886a2d4f1f31219d'
$romLength = 2097152
function Get-ByteHash([byte[]]$Bytes) {
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($hasher.ComputeHash($Bytes)).Replace('-', '') }
    finally { $hasher.Dispose() }
}
$tempPath = $null
try {
    $variants = @(Get-Content -Encoding UTF8 -Raw -LiteralPath $manifestPath | ConvertFrom-Json)
    if ($variants.Count -eq 0) { throw 'No patches are listed in the package manifest.' }
    $seen = @{}
    foreach ($now in $variants) {
        if ($now.id -cnotmatch '^[a-z]{2}(?:-[a-z]{2,8})?$' -or $now.sha256 -cnotmatch '^[0-9a-f]{64}$' -or $seen.ContainsKey($now.id)) {
            throw 'Invalid package manifest.'
        }
        $seen.Add($now.id, $now)
    }
    Write-Host 'Of The World | V1.6.6 | Language patches'
    if (-not $Language) {
        for ($i = 0; $i -lt $variants.Count; $i++) {
            Write-Host ('{0}. {1}' -f ($i + 1), $variants[$i].label)
        }
        Write-Host '0. Exit'
        $choice = 0
        do {
            $raw = Read-Host 'Select language'
            $valid = [int]::TryParse($raw, [ref]$choice) -and $choice -ge 0 -and $choice -le $variants.Count
            if (!$valid) { Write-Host 'Enter one of the listed numbers.' }
        } while (!$valid)
        if ($choice -eq 0) { exit 0 }
        $Language = $variants[$choice - 1].id
    }
    if (-not $seen.ContainsKey($Language)) { throw "Unknown language: $Language" }
    $variant = $seen[$Language]
    $originalOnly = ($variant.id -eq 'en') -and ($variant.PSObject.Properties['original']) -and ($variant.original -is [bool]) -and $variant.original
    $patchPath = Join-Path $PSScriptRoot ('patches\{0}.gz' -f $variant.id)
    if (-not $originalOnly -and -not (Test-Path -LiteralPath $patchPath -PathType Leaf)) { throw 'Missing patch data. Extract the whole ZIP.' }

    if (-not $Folder) {
        if ($env:OS -eq 'Windows_NT') {
            Add-Type -AssemblyName System.Windows.Forms
            $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
            try {
                $dialog.Description = 'Select the folder containing the original Of The World V1.6.6 ROM.'
                $dialog.ShowNewFolderButton = $false
                if ($dialog.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { exit 0 }
                $Folder = $dialog.SelectedPath
            } finally { $dialog.Dispose() }
        } else {
            $Folder = Read-Host 'Folder containing the original ROM'
            if (!$Folder) { exit 0 }
        }
    }
    $base = Get-Item -LiteralPath $Folder
    if (-not $base.PSIsContainer -or $base.PSProvider.Name -ne 'FileSystem') { throw 'Select a folder on disk.' }
    $matches = @()
    foreach ($candidate in @(Get-ChildItem -File -LiteralPath $base.FullName)) {
        if ($candidate.Extension -notin '.gbc','.gb' -or $candidate.Length -ne $romLength) { continue }
        $actual = (Get-FileHash -LiteralPath $candidate.FullName -Algorithm SHA256).Hash
        if ($actual -eq $sourceHash -or $actual -eq $webHash) { $matches += @($candidate) }
    }
    if ($matches.Count -eq 0) { throw 'No supported original V1.6.6 ROM found. Check the version and extract the .gbc first.' }
    if ($matches.Count -gt 1) { throw 'More than one supported original found. Put one copy in a separate folder.' }
    if ($originalOnly) {
        Write-Host ('English is already in the original. Open: {0}' -f $matches[0].FullName) -ForegroundColor Green
        exit 0
    }
    $bytes = [IO.File]::ReadAllBytes($matches[0].FullName)
    $actual = Get-ByteHash $bytes
    if ($bytes.Length -eq $romLength -and $actual -eq $webHash) {
        $offsets = 334,335,1114,1115,1116,1117,0x77f1b,0x100ac3,0x10ab02,0x11f31b,0x19281e
        $values = 25,229,251,62,165,190,98,97,97,66,66
        for ($i = 0; $i -lt $offsets.Count; $i++) { $bytes[$offsets[$i]] = $values[$i] }
        $actual = Get-ByteHash $bytes
    }
    if ($bytes.Length -ne $romLength -or $actual -ne $sourceHash) { throw 'The original changed while reading. Try again.' }

    $output = Join-Path $base.FullName ('of-the-world-{0}.gbc' -f $variant.id)
    if (Test-Path -LiteralPath $output) {
        if ((Test-Path -LiteralPath $output -PathType Leaf) -and (Get-FileHash -LiteralPath $output -Algorithm SHA256).Hash -eq $variant.sha256) {
            Write-Host "Already exists: $output"
            exit 0
        }
        throw "Existing file not overwritten: $output"
    }
    $inputStream = [IO.File]::OpenRead($patchPath)
    try {
        $gz = [IO.Compression.GZipStream]::new($inputStream, [IO.Compression.CompressionMode]::Decompress)
        try {
            $buffer = [byte[]]::new(8192)
            $pos = 0
            while (($n = $gz.Read($buffer,0,$buffer.Length)) -gt 0) {
                if ($pos + $n -gt $bytes.Length) { throw 'Patch is too long.' }
                for ($i = 0; $i -lt $n; $i++) {
                    if ($buffer[$i]) { $bytes[$pos + $i] = $bytes[$pos + $i] -bxor $buffer[$i] }
                }
                $pos += $n
            }
        } finally { $gz.Dispose() }
    } finally { $inputStream.Dispose() }
    if ($pos -ne $bytes.Length -or (Get-ByteHash $bytes) -ne $variant.sha256) { throw 'Patch integrity check failed. Download it again.' }

    $tempPath = Join-Path $base.FullName ('.otw-{0}.tmp' -f [Guid]::NewGuid().ToString('N'))
    $outStream = [IO.File]::Open($tempPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try { $outStream.Write($bytes,0,$bytes.Length) } finally { $outStream.Dispose() }
    [IO.File]::Move($tempPath,$output)
    Write-Host "Created: $output" -ForegroundColor Green
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
} finally {
    if ($tempPath -and (Test-Path -LiteralPath $tempPath -PathType Leaf)) { Remove-Item -LiteralPath $tempPath -Force }
}
