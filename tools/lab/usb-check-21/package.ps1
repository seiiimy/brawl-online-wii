param([Parameter(Mandatory)][string]$Extracted)
$ErrorActionPreference='Stop'
node.exe verify.cjs $Extracted
if($LASTEXITCODE){throw 'Receipt verification failed'}
$stage=Join-Path $PWD ('addon-'+[guid]::NewGuid().ToString('N'))
$app=Join-Path $stage 'apps\brawl-wii-check'
New-Item -ItemType Directory -Path $app | Out-Null
foreach($name in 'boot.dol','game.bwg','game.ver','icon.png','meta.xml'){
 Copy-Item -LiteralPath (Join-Path $Extracted "APPS\brawl-wii-check\$name") -Destination (Join-Path $app $name)
}
Compress-Archive -LiteralPath "$stage\apps" -DestinationPath "$stage.zip"
Get-FileHash "$stage.zip"
