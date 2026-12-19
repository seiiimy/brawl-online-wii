param([switch]$Initialize,[int]$Version=10,[string]$Game)
$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$name="BrawlOnlineWii.Check.Release.1"
if ($Initialize -and ![Security.Cryptography.CngKey]::Exists($name)) {
    $opts=[Security.Cryptography.CngKeyCreationParameters]::new()
    $opts.ExportPolicy=[Security.Cryptography.CngExportPolicies]::None
    $opts.KeyUsage=[Security.Cryptography.CngKeyUsages]::Signing
    $k=[Security.Cryptography.CngKey]::Create([Security.Cryptography.CngAlgorithm]::ECDsaP256,$name,$opts)
} else {
    $k=[Security.Cryptography.CngKey]::Open($name)
}
try {
    $public=$k.Export([Security.Cryptography.CngKeyBlobFormat]::EccPublicBlob)
    if ($public.Length -ne 72){ throw "Expected P-256" }
    $text="static const unsigned char CheckPublic[65]={4,"+($public[8..71] -join ",")+"};"
    if ($Initialize -and !(Test-Path release_key.h)) {
        [IO.File]::WriteAllText("$PSScriptRoot\release_key.h",$text+"$([char]10)")
    }
    if ((Get-Content -Raw release_key.h).Trim() -ne $text){ throw "Signing key mismatch" }
    if (!$Initialize) {
        $signer=[Security.Cryptography.ECDsaCng]::new($k)
        $signer.HashAlgorithm=[Security.Cryptography.CngAlgorithm]::Sha256
        if ($Version -lt 1) { throw "Invalid build" }
        $product="BWC1"
        $file="$PSScriptRoot\build\boot.dol"
        if ($Game) {
            $file=(Resolve-Path -LiteralPath $Game).Path
            $product="BWG1"
            if (![IO.Path]::IsPathRooted($Game) -or !($file.EndsWith(".rel"))) {throw "Provide an absolute REL path"}
        }
        $bytes=[IO.File]::ReadAllBytes($file)
        if ($bytes.Length -lt 256 -or $bytes.Length -gt (4MB - 64)) {throw "Invalid build size"}
        if ($Game -and [Text.Encoding]::ASCII.GetString($bytes).Contains("missing loopback fixture")) {throw "Staging REL forbidden"}
        [byte[]]$data=[Text.Encoding]::ASCII.GetBytes($product)+[BitConverter]::GetBytes([Net.IPAddress]::HostToNetworkOrder($Version))+$bytes
        $signature=$signer.SignData($data)
        if ($signature.Length -ne 64 -or !$signer.VerifyData($data,$signature)){ throw "Signature error" }
        if ($Game) {
            [IO.File]::WriteAllBytes("$file.bwg",[byte[]]($data[0..7]+$signature+$bytes))
        } else {
            [IO.File]::WriteAllBytes("$PSScriptRoot\build\boot.sig",$signature)
        }
        $signer.Dispose()
    }
} finally { $k.Dispose() }
