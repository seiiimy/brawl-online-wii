param([Parameter(Mandatory=$true)][int]$Version)
$ErrorActionPreference="Stop"
if($Version -lt 16){throw "Invalid version"}
$key=[Security.Cryptography.CngKey]::Open("BrawlOnlineWii.Check.Release.1")
try {
    $signer=[Security.Cryptography.ECDsaCng]::new($key)
    $signer.HashAlgorithm=[Security.Cryptography.CngAlgorithm]::Sha256
    [byte[]]$prefix=[Text.Encoding]::ASCII.GetBytes("BWP2")+[BitConverter]::GetBytes([Net.IPAddress]::HostToNetworkOrder($Version))
    $code=[IO.File]::ReadAllBytes("$PSScriptRoot/brawl_sd.py")
    if($code.Length -gt 524216){throw "Too large"}
    $proof=$signer.SignData([byte[]]($prefix+$code))
    [IO.File]::WriteAllBytes("$PSScriptRoot/../worker/prep.bin",[byte[]]($prefix+$proof+$code))
} finally {
    if($signer){$signer.Dispose()}
    $key.Dispose()
}
