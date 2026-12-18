param([string]$Plugin='C:\BrawlLab\rel\training-diag.rel',[string]$Stages='1 5 45',[string]$Tag='sets')
$root='C:\BrawlLab\native'
$env:APPDATA='C:\BrawlLab\appdata248'
$env:BO_STOCK_DOLPHIN='C:\Games\wii-dolphin-test\2609b\Dolphin-x64\Dolphin.exe'
$env:PPHARNESS_ISO='C:\Games\Super Smash Bros. Brawl (USA) (Rev 2).iso'
$env:BO_WII_DISC_IMAGE='C:\BrawlLab\lite321.raw'
$env:BO_COMPANION_DIR='C:\Users\Chandler\NEW project\bo-integ-1214\companion'
$env:PYTHONUTF8='1'; $env:PYTHONPATH="$root/run/deps"; $env:Path="C:/msys64/mingw64/bin;$env:Path"
$env:BO_SLOW_EMULATION='1'; $env:BO_TRAINING_TEST='0'; $env:BO_HAND_TEST='0'; $env:BO_INVITE_TEST='1'; $env:BO_SSS_WANDER='1'
$env:PPHARNESS_PLUGIN=$Plugin; $env:BO_DESKTOP_TEST_REL=''
$out=Join-Path $root ("run/lab-$Tag-"+(Get-Date -Format 'yyyyMMdd-HHmmss'))
Push-Location "$root/game-code/PPOnline"
$args=@('tests/mixed_matrix.py',$out,'--predict-test','--full-set','--rematch','--check-companion','--approach','--jitter','--wii-delay=-2','--private-bridge','--wii-disc','--desktop-host','--friends','--stages')+$Stages.Split(' ')
py -3.12 -u @args *> "$out.log"
Pop-Location
"OUT $out"
