param([ValidateSet('control','remount','missing','usb21')][string]$Variant='remount',[string]$Reopen)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$exe=(Resolve-Path 'native\dolphin\build\release\x64\Binaries\Dolphin.exe').Path
$node=(Get-Command node.exe -ErrorAction Stop).Source
$tag=$Variant+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)
Write-Output $tag
if($Reopen){
 if($Variant -ne 'usb21'){throw 'Invalid test'}
 if($Reopen -notmatch '^usb21-[a-f0-9]{8}$'){throw 'Use the original run tag'}
 Copy-Item "$Reopen.raw" "$tag.raw"
}else{
 & $node image.cjs make $tag $Variant
 if($LASTEXITCODE){throw 'FAT32'}
}
$env:DOLPHIN_STOCK_LAUNCHER='1'
$env:DOLPHIN_USB_STORAGE_IMAGE=(Resolve-Path "$tag.raw").Path
$user="$PWD\$tag\user"
$env:APPDATA="$PWD\$tag\isolated"
New-Item -ItemType Directory "$user\Config","$PWD\$tag\shots",$env:APPDATA | Out-Null
@'
[Core]
MMU = True
SlotB = 255
WiiSDCard = False
WiiSDCardAllowWrites = False
WiiSDCardEnableFolderSync = False
CPUThread = False
GFXBackend = D3D
[General]
WiiSDCardPath =
[DSP]
Volume = 0
Muted = True
[Input]
BackgroundInput = False
[Interface]
ConfirmStop = False
UsePanicHandlers = False
[Analytics]
Enabled = False
PermissionAsked = True
'@ | Set-Content "$user\Config\Dolphin.ini" -Encoding ascii
@'
[Options]
WriteToFile = True
Verbosity = 4
[Logs]
OSREPORT = True
OSREPORT_HLE = True
MASTER = True
IOS = True
IOS_USB = True
IOS_FS = True
IOS_ES = True
BOOT = True
'@ | Set-Content "$user\Config\Logger.ini" -Encoding ascii
$build=if($Variant -eq 'missing'){'remount'}else{$Variant}
$dol=if($Variant -eq 'usb21'){'signed/boot.dol'}else{"$build-offline.dol"}
Copy-Item $dol "$user\boot.dol"
& .\scene_hidden.ps1 -Exe $exe -Args "-b -u `"$user`" -e `"$user\boot.dol`"" -Seconds 65 -ShotDir "$PWD\$tag\shots" -ShotEvery 15
$log="$user\Logs\dolphin.log"
if(!(Select-String -Path $log -Pattern 'USB storage: image .*read/write' -Quiet)){throw 'USB image not open for writing'}
$mode=if($Variant -ne 'missing'){'verify'}else{'list'}
& $node image.cjs $mode $tag $Variant
if($LASTEXITCODE){throw 'USB verification failed'}
