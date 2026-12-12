# Read-only support snapshot. No network calls, media access or pairing key reads.
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
$base=Join-Path $env:LOCALAPPDATA 'BrawlWii\check'
$report=[ordered]@{
    schema=1
    collectedUtc=[DateTime]::UtcNow.ToString("o")
    pairingFilePresent=Test-Path -LiteralPath (Join-Path $base 'pair.key') -PathType Leaf
    experimentalGameOptIn=Test-Path -LiteralPath (Join-Path $base 'enable-game-321') -PathType Leaf
    githubCliInstalled=Test-Path -LiteralPath (Join-Path $env:ProgramFiles 'GitHub CLI\gh.exe') -PathType Leaf
    companionRunning=[bool](Get-Process -Name BrawlWiiSetupCheck -ErrorAction SilentlyContinue)
    tcp43281Listening=$null
    timingStatus='missing'
    checkerTiming=$null
    pcApplicationEvents=$null
}
try {
    $listeners=[Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
    $report.tcp43281Listening=[bool]($listeners | Where-Object { $_.Port -eq 43281 })
} catch {}
$path=Join-Path $base 'latest.json'
if(Test-Path -LiteralPath $path -PathType Leaf) {
    try {
        $file=Get-Item -LiteralPath $path -Force
        if($file.Length -gt 1024 -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Invalid file'}
        $data=Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
        $timing=[ordered]@{receivedUtc=$file.LastWriteTimeUtc.ToString("o")}
        foreach($name in 'build','count','saveTicks','restoreTicks','failures'){
            $value=$data.$name
            if(($value -isnot [int] -and $value -isnot [long]) -or $value -lt 0 -or $value -gt 4294967295){throw 'Invalid value'}
            $timing[$name]=$value
        }
        if($timing.build -lt 1 -or $timing.build -gt 2147483647 -or $timing.count -gt 120 -or $timing.failures -gt 1){throw 'Bad metrics'}
        $report.checkerTiming=$timing
        $report.timingStatus='available'
    } catch { $report.timingStatus='unreadable' }
}
try {
    $events=@()
    $filter=@{LogName='Application';Id=1000,1002;StartTime=(Get-Date).AddDays(-7)}
    try { $rows=Get-WinEvent -FilterHashtable $filter -MaxEvents 500 -ErrorAction Stop }
    catch {
        if($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*'){throw}
        $rows=@()
    }
    foreach($row in $rows){
        if($row.Properties.Count -lt 1 -or $row.Properties[0].Value -ne 'BrawlWiiSetupCheck.exe'){continue}
        $events+=[ordered]@{id=[int]$row.Id;utc=$row.TimeCreated.ToUniversalTime().ToString("o")}
        if($events.Count -ge 10){break}
    }
    $report.pcApplicationEvents=$events
} catch {}
[pscustomobject]$report | ConvertTo-Json -Depth 4
