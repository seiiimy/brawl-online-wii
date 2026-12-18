param([string]$v)
$env:Path="C:\msys64\usr\bin;$env:Path"
$env:PYTHON='C:/Users/Chandler/AppData/Local/Programs/Python/Python312/python.exe'
$a=@('/c/BrawlLab/build-variant.sh',$v,'WII_NATIVE=1','WII_STAGING=1','WII_PREDICT_TEST=1','WII_SPARSE_AUDIT=1','WII_CORRECTION_TEST=1')
if($v -eq 'training'){$a+='WII_TRAINING_TEST=1'} elseif($v -eq 'hand'){$a+='WII_HAND_TEST=1'} else {$a=@('/c/BrawlLab/build-variant.sh',$v,'WII_NATIVE=1','WII_PLAYER=1','WII_STAGING=0')}
$p=Start-Process -FilePath C:\msys64\usr\bin\bash.exe -ArgumentList $a -RedirectStandardOutput "C:\BrawlLab\build-$v.log" -RedirectStandardError "C:\BrawlLab\build-$v.err" -NoNewWindow -PassThru
$p | Wait-Process
