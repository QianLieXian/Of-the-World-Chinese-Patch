param([string]$Rom)
$ErrorActionPreference = 'Stop'
$sourceHash = 'd8445f1d8bae56300a263c2feaa7778dae49fe43c5732f4f820fb24ecc93c716'
$webHash = '23bd14a66c7621ff409042fcee59556042c3cd5a7823dbcc886a2d4f1f31219d'
$targetHash = '65f236d027693f489f928aa1cc15125c93802e38de5ea57c08b2092db4e4e7a7'
function Get-ByteHash([byte[]]$Bytes) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-', '') }
    finally { $sha.Dispose() }
}
try {
    Write-Host 'Of The World | 简体中文补丁 v1.0.0'
    if (!$Rom) {
        $files = @(Get-ChildItem -LiteralPath $PSScriptRoot -File -Filter '*.gbc' |
            Where-Object { $_.Name -ne 'of-the-world-zh.gbc' })
        if ($files.Count -ne 1) { throw '请把一份原版 .gbc 放在 BAT 旁，或将原版文件拖到 BAT 上。' }
        $Rom = $files[0].FullName
    }
    $inputFile = Get-Item -LiteralPath $Rom
    if ($inputFile.Length -ne 2097152) { throw '文件大小不符，请先解压并使用原版 GBC 文件。' }
    $output = Join-Path $inputFile.DirectoryName 'of-the-world-zh.gbc'
    $bytes = [IO.File]::ReadAllBytes($inputFile.FullName)
    $hash = Get-ByteHash $bytes
    if ($hash -eq $targetHash) { Write-Host '该文件已经汉化。'; exit 0 }
    if ($hash -eq $webHash) {
        # Normalize the web build's checksum, identifier and five keyboard hints.
        $offsets = 334,335,1114,1115,1116,1117,0x77f1b,0x100ac3,0x10ab02,0x11f31b,0x19281e
        $values = 25,229,251,62,165,190,98,97,97,66,66
        for ($i=0; $i -lt $offsets.Count; $i++) { $bytes[$offsets[$i]] = $values[$i] }
        $hash = Get-ByteHash $bytes
    }
    if ($hash -ne $sourceHash) { throw "原版校验失败，未修改文件。SHA-256 = $hash" }
    if (Test-Path -LiteralPath $output) {
        if ((Get-ByteHash ([IO.File]::ReadAllBytes($output))) -eq $targetHash) {
            Write-Host "已存在相同的汉化版 $output"; exit 0
        }
        throw "目标已存在，请先将它改名或移走。$output"
    }
    $file = [IO.File]::OpenRead((Join-Path $PSScriptRoot 'patch\zh.gz'))
    try {
        $gz = [IO.Compression.GZipStream]::new($file,[IO.Compression.CompressionMode]::Decompress)
        try {
            $buf = [byte[]]::new(8192)
            $pos = 0
            while (($n = $gz.Read($buf,0,$buf.Length)) -gt 0) {
                if ($pos + $n -gt $bytes.Length) { throw '补丁过长。' }
                for ($i=0; $i -lt $n; $i++) {
                    if ($buf[$i]) { $bytes[$pos+$i] = $bytes[$pos+$i] -bxor $buf[$i] }
                }
                $pos += $n
            }
        } finally { $gz.Dispose() }
    } finally { $file.Dispose() }
    if ($pos -ne $bytes.Length -or (Get-ByteHash $bytes) -ne $targetHash) { throw '补丁校验失败，请重新下载。' }
    $stream = [IO.File]::Open($output,[IO.FileMode]::CreateNew)
    try { $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
    Write-Host "汉化完成 $output" -ForegroundColor Green
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}



