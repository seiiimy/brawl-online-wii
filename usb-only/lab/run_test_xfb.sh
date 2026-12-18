#!/bin/bash
# run_test.sh NAME USB_IMAGE DOL SECONDS [extra Dolphin.ini Core lines]
# Hidden, muted Dolphin (usbonly build), SD card removed, Brawl disc as the default ISO.
set -e
NAME=$1; IMG=$2; DOL=$3; SECS=${4:-90}
T=/c/BrawlLab/usbonly/test/$NAME
rm -rf "$T"; mkdir -p "$T/user/Config" "$T/shots"
W=$(cygpath -w "$T")
printf "[Hacks]\nXFBToTextureEnable = False\nImmediateXFBEnable = True\nEFBToTextureEnable = False\n" > "$T/user/Config/GFX.ini"
cat > "$T/user/Config/Dolphin.ini" <<INI
[Core]
DefaultISO = ${DISC-C:\\Games\\Super Smash Bros. Brawl (USA) (Rev 2).iso}
MMU = True
SlotB = ${SLOTB:-255}
WiiSDCard = ${SDON:-False}
WiiSDCardAllowWrites = ${SDWRITE:-False}
WiiSDCardEnableFolderSync = False
CPUThread = False
GFXBackend = D3D
[General]
WiiSDCardPath = ${SDRAW:-}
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
INI
printf "[Options]\nWriteToFile = True\nVerbosity = 4\n[Logs]\nOSREPORT = True\nOSREPORT_HLE = True\nMASTER = True\nIOS = True\nIOS_USB = True\nIOS_FS = True\nIOS_ES = True\nIOS_DI = True\nBOOT = True\nPOWERPC = ${PPCLOG:-False}\n" > "$T/user/Config/Logger.ini"
cp "$DOL" "$T/user/boot.dol"
if [ -n "${NANDEXTRA:-}" ]; then mkdir -p "$T/user/Wii"; cp -r "$NANDEXTRA"/. "$T/user/Wii/"; fi
export DOLPHIN_STOCK_LAUNCHER=1
if [ "$IMG" != none ]; then export DOLPHIN_USB_STORAGE_IMAGE=$(cygpath -wa "$IMG"); fi
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\\BrawlLab\\native\\game-code\\PPOnline\\tests\\scene_hidden.ps1" \
  -Exe "${EXE:-C:\\BrawlLab\\usbonly\\dolphin\\build\\release\\x64\\Binaries\\Dolphin.exe}" \
  -Args "-b -u \"$W\\user\" -e \"$W\\user\\boot.dol\"" -Seconds $SECS -ShotDir "$W\\shots" -ShotEvery ${SHOTEVERY:-15} > "$T/runner.log" 2>&1 || true
tail -3 "$T/runner.log"
