# Run in a fresh Windows PowerShell process. All accounts are isolated.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Source,
    [ValidateSet('Check','Unit','Pairs','PC','Direct','Invite','Training','TrainingGuarded')][string]$Mode='Check',
    [string]$Plugin=$env:PPHARNESS_PLUGIN,
    [string]$DesktopPlugin=$env:BO_DESKTOP_TEST_REL,
    [ValidateRange(1,200)][int]$Pairs=10
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $Source).Path
$env:BO_COMPANION_DIR=Join-Path $PSScriptRoot 'companion'
$env:PYTHONUTF8='1'
$env:PYTHONPATH="$root/run/deps;$env:PYTHONPATH"
$env:Path="C:/msys64/mingw64/bin;$env:Path"
$env:BO_SLOW_EMULATION='1'
$env:BO_TRAINING_TEST='0'
$env:BO_HAND_TEST='0'
$env:BO_INVITE_TEST='0'
$need=@('game-code/PPOnline/tests/test_wii_ticket.py','dolphin/Externals/enet/enet/host.c')
if ($Mode -ne 'Unit') {
    $need+=@('server/target/debug/accounts.exe','server/target/debug/mm.exe','server/target/debug/mmclient.exe',
        'run/postgres-portable/pgsql/bin/pg_ctl.exe','run/postgres-portable/pgsql/bin/initdb.exe')
}
$missing=@(foreach($f in $need){if(!(Test-Path -LiteralPath "$root/$f" -PathType Leaf)){$f}})
if(!(Test-Path "$root/toolchains/kuribo-llvm-*/bin/clang.exe")){$missing+='kuribo clang.exe'}
if ($Mode -in @('Check','Direct','Invite','Training','TrainingGuarded','PC')) {
    $card="$env:APPDATA/Brawl Online/netplay/User/Wii/sd.raw"
    if(!(Test-Path -LiteralPath $card)){$card="$env:APPDATA/Brawl Online/netplay/pponline-sd/sd.raw"}
    foreach($file in @($env:BO_STOCK_DOLPHIN,$env:PPHARNESS_ISO,$env:BO_WII_DISC_IMAGE,
        "$env:APPDATA/Brawl Online/netplay/Dolphin.exe",$card)) {
        if(!$file){$missing+='Unset Dolphin, ISO or clean card path'}
        elseif(!(Test-Path -LiteralPath $file -PathType Leaf)){$missing+=$file}
    }
}
if($missing){throw ("Missing prerequisites under $root or configured paths. " + ($missing -join ', '))}
Push-Location "$root/game-code/PPOnline"
try {
    py -3.12 -c 'import enet'
    if($LASTEXITCODE){throw 'Install the CPython 3.12 pyenet module.'}
    if($Mode -eq 'Check'){Write-Output 'Paths and ENet import passed. No accounts or emulators started.'; return}
    $out=Join-Path $root ("run/lab-$Mode-"+(Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
    if($Mode -in @('Direct','Invite','Training','TrainingGuarded','PC')) {
        if(!$Plugin -or !(Test-Path -LiteralPath $Plugin -PathType Leaf)){throw 'Set -Plugin to the absolute test REL path.'}
        $env:PPHARNESS_PLUGIN=(Resolve-Path -LiteralPath $Plugin).Path
    }
    $flags=@('tests/test_wii_ticket.py')
    if($Mode -eq 'Pairs'){$flags=@('tests/test_wii_staging.py','--menu-matrix',"$Pairs")}
    if($Mode -eq 'PC'){
        $flags=@('tests/test_wii_staging.py','--desktop-control','--desktop','--desktop-menu',
            '--new-accounts','--stock','--stream','--full-set','--both-pads','--check-companion','--unranked')
    }
    if($Mode -in @('Direct','Invite','Training','TrainingGuarded')){
        $flags=@('tests/mixed_matrix.py',$out,'--predict-test','--full-set','--check-companion',
            '--approach','--stop-on-native-fault','--jitter','--wii-delay=-2','--private-bridge','--wii-disc')
        if($Mode -in @('Training','TrainingGuarded')){
            $env:BO_TRAINING_TEST='1'
            $flags+=@('--stages','45')
            if($Mode -eq 'TrainingGuarded'){
                if(!$DesktopPlugin){throw 'TrainingGuarded requires -DesktopPlugin. Use Training for the installed desktop control.'}
                $flags+=@('--desktop-test-rel',(Resolve-Path -LiteralPath $DesktopPlugin).Path)
            }
        } elseif($Mode -eq 'Invite'){
            $env:BO_INVITE_TEST='1'
            $flags+=@('--stages','1','--desktop-host','--friends')
            if($DesktopPlugin){$flags+=@('--desktop-test-rel',(Resolve-Path -LiteralPath $DesktopPlugin).Path)}
        } else {
            if(!$DesktopPlugin){throw 'Set -DesktopPlugin to the absolute desktop test REL path.'}
            $env:BO_HAND_TEST='1'
            $flags+=@('--desktop-test-rel',(Resolve-Path -LiteralPath $DesktopPlugin).Path,
                '--classic','--stages','1','--desktop-host','--friends','--lose-sync','--rematch')
        }
    }
    Write-Output "Private evidence prefix $out"
    py -3.12 -u @flags | Tee-Object -FilePath "$out.log"
    if($LASTEXITCODE){throw "Trial failed. Inspect $out.log"}
    if($Mode -in @('Direct','Invite','Training','TrainingGuarded')){
        $rows=(Get-Content -Raw -LiteralPath "$out/matrix.json" | ConvertFrom-Json).results
        if(!$rows -or @($rows | Where-Object { $_.passed -ne $true }).Count){throw "Strict checks failed. Inspect $out/matrix.json"}
    }
} finally {Pop-Location}
