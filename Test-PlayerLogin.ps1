param([Parameter(Mandatory)][string]$Source, [switch]$BuildPlayerOnly)
$ErrorActionPreference = 'Stop'
$native = (Resolve-Path -LiteralPath $Source).Path
$pin = '9e3d7a67426a1a33a576bf0405b7124010f249d7'
$dir = Join-Path $env:TEMP ('bo-login-' + [guid]::NewGuid().ToString('N'))
$env:BO_COMPANION_DIR = Join-Path $PSScriptRoot 'companion'
$env:PYTHONPATH = Join-Path $native 'run/deps'
foreach ($file in @($env:BO_STOCK_DOLPHIN,$env:BO_WII_DISC_IMAGE,$env:PPHARNESS_ISO)) {
    if (!$BuildPlayerOnly -and (!$file -or !(Test-Path -LiteralPath $file -PathType Leaf))) { throw 'Set the three file paths in SEIMY-LOCAL-TESTS.md first.' }
}
function Check-NativeExit {
    if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE). Isolated build directory $dir" }
}
New-Item -ItemType Directory -Path $dir | Out-Null
Write-Output "Temporary build directory $dir"
git -C $native archive -o "$dir/source.tar" $pin game-code
Check-NativeExit
tar.exe -xf "$dir/source.tar" -C $dir
Check-NativeExit
foreach ($part in @('game-code/lib/BrawlHeaders','tools/gamecode','dolphin/Externals/enet/enet','dolphin/Externals/xxhash/xxHash','toolchains')) {
    robocopy "$native/$part" "$dir/$part" /E /XD .git /NFL /NDL /NJH /NJS | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Unable to copy $part" }
}
git -C $dir apply --include='game-code/*' "$PSScriptRoot/wii-native.patch"
Check-NativeExit
if (!$BuildPlayerOnly) {
    py -3.12 "$PSScriptRoot/companion/local_player_build.py" $dir
    Check-NativeExit
}
$python = py -3.12 -c "import sys; from pathlib import Path; print(Path(sys.executable).parent)"
Check-NativeExit
$env:Path = "C:/msys64/usr/bin;$python;" + $env:Path
$env:WII_NATIVE='1'
$env:WII_PLAYER='1'
$env:WII_STAGING='0'
$env:MAKEFLAGS='-j2'
Push-Location $dir
try {
    & C:/msys64/usr/bin/bash.exe game-code/build.sh
    Check-NativeExit
} finally { Pop-Location }
$env:PPHARNESS_PLUGIN = "$dir/game-code/PPOnline/PPOnline.rel"
if ($BuildPlayerOnly) {
    Write-Output "Unsigned development build only. No gameplay tests run."
    Get-FileHash -LiteralPath $env:PPHARNESS_PLUGIN | Format-List Path,Hash
    exit 0
}
Push-Location "$native/game-code/PPOnline"
try {
    py -3.12 tests/test_wii_staging.py --player-login
    Check-NativeExit
} finally { Pop-Location }
