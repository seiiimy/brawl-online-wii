#!/bin/bash
# run.sh NAME SECONDS : rebuild the lab Start build, put it on a fresh copy of the test SD, run Dolphin hidden.
set -e
N=$1; SECS=${2:-120}
wsl -e bash -lc 'cd "/mnt/c/Users/Chandler/NEW project/bo-check22" && export CHECK_BUILD="31 -DSTART_TEST=1" DEVKITPRO=~/bosdk BO_SOURCE=~/bosdk BEARSSL_SRC=~/bosdk/libs/bearssl BEARSSL_WII=~/bosdk/build/wii/libbearssl.a && bash console/build.sh 2>&1 | grep -E "error|boot.dol"'
cp "/c/Users/Chandler/NEW project/bo-check22/console/build/boot.dol" /c/BrawlLab/start23/boot_test.dol
cp /c/BrawlLab/check_sd.raw /c/BrawlLab/start23/sd.raw
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
fs=fat32.open_image('C:/BrawlLab/start23/sd.raw',writable=True)
fs.write_file('/apps/brawl-wii-check/boot.dol',open('C:/BrawlLab/start23/boot_test.dol','rb').read()); fs.flush()"
cd /c/BrawlLab
SDON=True SDWRITE=True SDRAW='C:\BrawlLab\start23\sd.raw' SHOTEVERY=600 PPCLOG=${PPCLOG:-False} bash run_test_xfb.sh $N none /c/BrawlLab/start23/boot_test.dol $SECS
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
fs=fat32.open_image('C:/BrawlLab/start23/sd.raw')
try: print(fs.read_file('/apps/brawl-wii-check/start-test.txt').decode())
except Exception as e: print('no start-test.txt',e)"
